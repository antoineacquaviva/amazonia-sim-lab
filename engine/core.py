"""Moteur en 5 etapes, 8 verbes du Coeur + 2 verbes tuiles, hooks modulaires et Double Horizon."""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass, field
from typing import Any, Protocol

from engine.assises import (
    FAMILLE_CROISSANCE,
    FAMILLE_GARDIEN,
    FAMILLE_REVE,
    PEUPLE_TO_ID,
    SYNERGY_META,
    TRIG_ENTRAIDE,
    TRIG_FURTIVITE,
    TRIG_PARADE,
)
from engine.rng import SRC_BOT_TIEBREAK, SRC_DICE, rand_below, roll_d6
from engine.state import (
    CARD_NONE,
    CARD_PATRON,
    CARD_TILE_G1,
    CARD_TILE_G8,
    CAUSE_EVEIL_FORET,
    CAUSE_SOMMEIL_AND_EVEIL,
    CAUSE_SOMMEIL_PATRON,
    CAUSE_TOUR_7,
    MACHINE_ABATTEUSE,
    MACHINE_BULLDOZER,
    STATUS_A_CONSTRUIRE,
    STATUS_ACTIVE,
    STATUS_REPOUSSE,
    TAC_AU_LOIN,
    TAC_DEVANT,
    TAC_SUR_PLACE,
    TRACK_LEN,
    CoreState,
    GameOver,
    PlayerObs,
    is_saboteur_card,
    machine_card_code,
    saboteur_card_code,
    unpack_machine_card,
    unpack_saboteur_card,
)
from engine.tiles import (
    WINDOW_GARDIEN,
    WINDOW_NID_ECLOSION,
    WINDOW_REVE_ETOUFFE,
    WINDOW_REVE_GLISSE,
    TileContext,
    dispatch_tile_window,
    get_tile_effect,
    query_continuous_defense_bonus,
    query_continuous_seuil_delta,
    resolve_tile_choice,
)


class CoreAgent(Protocol):
    open_paravents: bool
    blind_all_paravents: bool
    silo_wave_snapshot: bool

    def seat_wave_priority(
        self, obs: PlayerObs, *, is_wave1: bool
    ) -> tuple[int, float]: ...
    def choose_wave_target(
        self, obs: PlayerObs, legal: tuple[tuple[Any, ...], ...], *, is_wave1: bool
    ) -> tuple[Any, ...]: ...
    def choose_duel(self, obs: PlayerObs, r: int, p: int) -> bool: ...
    def choose_tambour(self, obs: PlayerObs, r_num: int) -> bool: ...
    def choose_construction_order(
        self, obs: PlayerObs, pairs: tuple[tuple[int, int], ...]
    ) -> tuple[int, int]: ...
    def choose_gardien_bandeau(
        self, obs: PlayerObs, slot_idx: int, triggers: tuple[int, ...]
    ) -> int: ...
    def choose_nid_parcel(
        self, obs: PlayerObs, slot_idx: int, cells: tuple[tuple[int, int], ...]
    ) -> tuple[int, int]: ...
    # AUDIT [DEAD-13 | CODE-MORT | MINEUR] : méthode du protocole jamais appelée par le moteur, qui passe
    # toujours par choose_tile_effect ; seuls les bots s'en servent en interne. Piste : la retirer de CoreAgent
    # et de RandomCoreAgent.
    def choose_gardien_effect(
        self, obs: PlayerObs, tile_id: str, options: tuple[tuple[Any, ...], ...]
    ) -> tuple[Any, ...]: ...
    def choose_tile_effect(
        self,
        obs: PlayerObs,
        tile_id: str,
        window: str,
        options: tuple[tuple[Any, ...], ...],
    ) -> tuple[Any, ...]: ...
    def choose_oiseau_die(
        self, obs: PlayerObs, card: int, dice: tuple[int, int]
    ) -> int: ...
    def choose_saboteur_target(
        self, obs: PlayerObs, targets: tuple[tuple[int, int], ...]
    ) -> tuple[int, int]: ...
    def choose_eclosion_cell(
        self, obs: PlayerObs, m_num: int, cells: tuple[tuple[int, int], ...]
    ) -> tuple[int, int]: ...
    def choose_reve_etouffer(
        self, obs: PlayerObs, col_1_6: int, machines: tuple[tuple[int, int], ...]
    ) -> tuple[int, int]: ...
    def choose_patron_dismantle(
        self, obs: PlayerObs, ray: int, slots: tuple[int, ...]
    ) -> int: ...
    def choose_accalmie(
        self, obs: PlayerObs, options: tuple[tuple[Any, ...], ...]
    ) -> tuple[Any, ...]: ...


def make_obs(st: CoreState, seat: int, agent: CoreAgent) -> PlayerObs:
    return PlayerObs(st, seat, agent.open_paravents, agent.blind_all_paravents)


def _ops(st: CoreState, count: int = 1, *, track: bool = True) -> None:
    if track and count > 0:
        st.metrics.add_ops(min(5, max(1, st.etape)), count)


def _active_reves_with_effect(st: CoreState, eff_kind: str) -> list[tuple[int, int]]:
    out: list[tuple[int, int]] = []
    for rn in st.reve_by_col:
        if rn > 0 and st.effective_reve_effect(rn) == eff_kind:
            sl = st.slot_of_tile(f"R{rn}")
            if sl is not None:
                out.append((rn, sl))
    return out


def _has_active_m1_verrou(st: CoreState, r: int, p: int) -> bool:
    if st.nids[r][p - 1] != 1:
        return False
    sl = st.slot_of_tile("M1")
    return (
        sl is not None
        and st.slot_status[sl] == STATUS_ACTIVE
        and st.cfg.tile_spec("M1").effect_kind == "M1_A_LE_VERROU_D_ARGILE"
    )


def _release_chamane_captive(
    st: CoreState, crm: int, cmt: int, *, track: bool = True
) -> None:
    if st.mach_retired[crm][cmt]:
        return
    dst_p: int | None = None
    for p in range(1, st.cfg.p_max + 1):
        if st.est_boisee_pour_machine(crm, p):
            dst_p = p
            break
    if dst_p is not None:
        st.mach_pos[crm][cmt] = dst_p
        _ops(st, 1, track=track)
        return
    if st.mach_alt[crm][cmt] > 0:
        st.alt_reserve += st.mach_alt[crm][cmt]
        _ops(st, st.mach_alt[crm][cmt], track=track)
        st.mach_alt[crm][cmt] = 0
    if st.mach_col[crm][cmt] > 0:
        st.mach_col[crm][cmt] = 0
        st.mach_boxed[crm][cmt] = True
        _ops(st, 1, track=track)
    st.mach_retired[crm][cmt] = True
    st.mach_pos[crm][cmt] = 0


def _check_matamata_sole_parcel(
    st: CoreState, r: int, *, track: bool = True
) -> None:
    if st.matamata_pos is None or st.matamata_pos[0] != r:
        return
    mp = st.matamata_pos[1]
    if not any(
        p2 != mp and st.est_boisee(r, p2) for p2 in range(1, st.cfg.p_max + 1)
    ):
        sl10 = st.slot_of_tile("G10")
        if sl10 is not None:
            verb_demonter(st, sl10, track=track)


def _trigger_r1c_resonance(
    st: CoreState, agent: CoreAgent, *, track: bool = True
) -> None:
    r1c_list = _active_reves_with_effect(st, "R1_C_RESONANCE_TROIS_ANNEAUX")
    if not r1c_list or st.alt_reserve <= 0:
        return
    sh = st.cfg.seat_of("H")
    se = st.cfg.seat_of("E")
    rays_he = sorted(
        (r for r in (sh, se) if r is not None),
        key=lambda r_i: st.cfg.peuple_prio(st.cfg.peuples[r_i]),
    )
    for rn_c, sl_c in r1c_list:
        if st.alt_reserve <= 0:
            break
        if st.reve_col(rn_c) is None:
            continue
        tid_c = st.cfg.frontier_slots[sl_c]
        s_gov_c = st.cfg.seat_of(SYNERGY_META[tid_c][1])
        assert s_gov_c is not None
        opts = tuple(
            ("ALTERER", rm, mt)
            for rm in rays_he
            for mt in (MACHINE_ABATTEUSE, MACHINE_BULLDOZER)
            if st.is_machine_in_forest(rm, mt)
        )
        ch = resolve_tile_choice(
            st, agent, s_gov_c, tid_c, WINDOW_REVE_GLISSE, opts, allow_pass=False, track=track
        )
        if ch is not None:
            verb_alterer(st, int(ch[1]), int(ch[2]), track=track)


def check_and_trigger_mycelium_on_entry(
    st: CoreState, r_num: int, col_1_6: int, *, track: bool = True
) -> None:
    if (
        1 <= col_1_6 <= TRACK_LEN
        and st.track_mycelium[col_1_6 - 1] > 0
        and st.reve_col(r_num) == col_1_6
    ):
        st.track_mycelium[col_1_6 - 1] -= 1
        st.essaim_reserve += 1
        _ops(st, 1, track=track)
        verb_glisser_saut(st, r_num, 1, track=track)


# AUDIT [FACT-01 | DUPLICATION | MAJEUR] : règle d'arrêt (verrou M1:A, barrages R4:B et R2:B) réécrite deux fois
# dans bots/agents.py (_landing_raw_pos_ctx et _landing_on_tactic). Aucun désaccord mesuré sur 14 464
# activations, mais chaque retouche doit être recopiée à la main. Piste : une fonction pure trajectoire(lecteur,
# r, p, mt, case) dans engine/regles.py, appelée par le moteur et les bots.
def verb_avancer(
    st: CoreState, rm: int, mt: int, steps: int, *, track: bool = True
) -> int:
    cur = st.mach_pos[rm][mt]
    if cur <= 0 or _has_active_m1_verrou(st, rm, cur):
        return cur
    r4b_rays: set[int] = set()
    for _rn, sl_r4 in _active_reves_with_effect(st, "R4_B_LA_CHAINE_HUMAINE"):
        r4b_rays.update(st.cfg.frontier_rays(sl_r4))
    r2b_active = bool(_active_reves_with_effect(st, "R2_B_CARCASSES_ENVOUTEES"))
    other_mt = MACHINE_BULLDOZER if mt == MACHINE_ABATTEUSE else MACHINE_ABATTEUSE
    moved = False
    for _ in range(steps):
        nxt = st.next_machine_vers_coeur(rm, cur)
        if nxt is None:
            break
        if rm in r4b_rays and st.defenders_on_cell(rm, nxt):
            break
        # AUDIT [FID-04 | FIDELITE | MINEUR] : R2:B ne teste que la parcelle suivante (mach_pos == nxt). Quand
        # la machine Altérée est sur la même parcelle que l'autre, celle-ci repart et la dépasse (Bulldozer
        # 2 -> 4 reproduit), alors que le texte dit « ni la dépasser ». Piste : tester aussi mach_pos == cur
        # avant la boucle, ou préciser le texte.
        if (
            r2b_active
            and not st.mach_retired[rm][other_mt]
            and st.mach_pos[rm][other_mt] == nxt
            and st.mach_alt[rm][other_mt] > 0
        ):
            break
        cur = nxt
        moved = True
        if _has_active_m1_verrou(st, rm, cur):
            break
    if moved:
        st.mach_pos[rm][mt] = cur
        _ops(st, 1, track=track)
    return cur


def _reverse_pas2_r7a(
    st: CoreState, rm: int, mt: int, steps: int, *, track: bool = True
) -> tuple[int, bool]:
    cur = st.mach_pos[rm][mt]
    # AUDIT [FID-05 | FIDELITE | MINEUR] : M1:A (« aucune machine ne peut quitter sa parcelle ») bloque ici le
    # recul de R7:A, mais pas verb_reculer (Piège, Gardien, infiltré). Deux lectures du même verbe : arbitrer,
    # puis appliquer la même règle aux deux fonctions.
    if cur <= 0 or _has_active_m1_verrou(st, rm, cur):
        return cur, False
    moved = False
    for _ in range(steps):
        nxt = st.next_machine_vers_bordure(rm, cur)
        if nxt is None:
            break
        cur = nxt
        moved = True
        if _has_active_m1_verrou(st, rm, cur):
            break
    if moved:
        st.mach_pos[rm][mt] = cur
        _ops(st, 1, track=track)
    return cur, moved


def verb_reculer(
    st: CoreState,
    agent: CoreAgent,
    rm: int,
    mt: int,
    *,
    from_gardien: bool = False,
    track: bool = True,
) -> bool:
    if st.mach_retired[rm][mt] or st.mach_pos[rm][mt] <= 0:
        return False
    orig_p = st.mach_pos[rm][mt]
    dst = st.next_machine_vers_bordure(rm, orig_p)
    if dst is None:
        return False
    st.mach_pos[rm][mt] = dst
    _ops(st, 1, track=track)
    if not from_gardien:
        fire_trigger(
            st,
            agent,
            TRIG_FURTIVITE,
            target_ray=rm,
            trigger_machine=(rm, mt),
            trigger_origin_parcel=orig_p,
            track=track,
        )
    return True


def verb_etouffer(st: CoreState, rm: int, mt: int, *, track: bool = True) -> bool:
    if st.mach_col[rm][mt] <= 0:
        return False
    if st.mach_trapped_anaconda[rm][mt] > 0:
        st.r_trap_reserve += st.mach_trapped_anaconda[rm][mt]
        st.mach_trapped_anaconda[rm][mt] = 0
        st.anaconda_host_slot[rm][mt] = -1
    st.mach_col[rm][mt] = 0
    st.return_to_bag((machine_card_code(rm, mt),))
    _ops(st, 1, track=track)
    return True


def verb_alterer(st: CoreState, rm: int, mt: int, *, track: bool = True) -> bool:
    if st.alt_reserve <= 0 or st.mach_retired[rm][mt]:
        return False
    if track and st.mach_alt[rm][mt] >= 1:
        st.metrics.alt_stacked += 1
    st.mach_alt[rm][mt] += 1
    st.alt_reserve -= 1
    if track:
        st.metrics.alt_placed += 1
    _ops(st, 1, track=track)
    return True


def verb_demonter(
    st: CoreState,
    slot_idx: int,
    *,
    _for_enraciner: bool = False,
    track: bool = True,
) -> None:
    tid = st.cfg.frontier_slots[slot_idx]
    fam, _gov, num = SYNERGY_META[tid]
    extra = 0
    if fam == FAMILLE_GARDIEN:
        for gl in st.gardiens_by_trig:
            if num in gl:
                gl.remove(num)
        if st.gardien_pollen[num] > 0:
            st.essaim_reserve += st.gardien_pollen[num]
            extra += st.gardien_pollen[num]
            st.gardien_pollen[num] = 0
        if not _for_enraciner and st.tapir_stumps_by_slot[slot_idx] > 0:
            st.tapir_stumps_by_slot[slot_idx] = 0
        if tid == "G4":
            st.harpie_die = 0
        if tid == "G5":
            for sf, df in st.defenders_on_frontier(slot_idx):
                st.def_loc[sf][df] = ("MAIN", 0, 0)
                extra += 1
        if tid in ("G7", "G11"):
            r0, r1 = st.cfg.frontier_rays(slot_idx)
            keep_rays: set[int] = set()
            if tid == "G11":
                sl_g7 = st.slot_of_tile("G7")
                if (
                    sl_g7 is not None
                    and st.slot_status[sl_g7] == STATUS_ACTIVE
                    and st.cfg.tile_spec("G7").effect_kind == "G7_B_COUCHE_SUR_LA_SOUCHE"
                ):
                    keep_rays.update(st.cfg.frontier_rays(sl_g7))
            for s_idx in range(st.cfg.n_players):
                for d_i in (0, 1):
                    loc = st.def_loc[s_idx][d_i]
                    if (
                        loc[0] == "SOUCHE_TAPIR"
                        and loc[1] in (r0, r1)
                        and loc[1] not in keep_rays
                    ):
                        st.def_loc[s_idx][d_i] = ("MAIN", 0, 0)
                        extra += 1
        if tid == "G10" and st.matamata_pos is not None:
            st.matamata_pos = None
        if tid == "G14" and st.teju_under_nid > 0:
            st.teju_under_nid = 0
    elif fam == FAMILLE_REVE:
        for ci in range(TRACK_LEN):
            if st.reve_by_col[ci] == num:
                st.reve_by_col[ci] = 0
        defs_r = st.defenders_on_reve_tile(num)
        for s, d_i in defs_r:
            st.def_loc[s][d_i] = ("MAIN", 0, 0)
        extra += len(defs_r)
        if st.reve_trap_defs[num] > 0:
            st.r_trap_reserve += st.reve_trap_defs[num]
            extra += st.reve_trap_defs[num]
            st.reve_trap_defs[num] = 0
        if st.reve_insect_defs[num] > 0:
            st.essaim_reserve += st.reve_insect_defs[num]
            extra += st.reve_insect_defs[num]
            st.reve_insect_defs[num] = 0
        if st.duel_on_reve == num:
            st.duel_on_reve = 0
            extra += 1
        if st.tambour_reve == num:
            st.tambour_reve = 0
            extra += 1
        if num == 2:
            st.aieule_memory_reve = 0
    else:
        for r in range(st.cfg.n_players):
            for pi in range(st.cfg.p_max):
                if st.nids[r][pi] == num:
                    st.nids[r][pi] = 0
        if st.teju_under_nid == num:
            st.teju_under_nid = 0
            sl_g14 = st.slot_of_tile("G14")
            if sl_g14 is not None:
                if _for_enraciner:
                    verb_enraciner(st, sl_g14, track=track)
                else:
                    verb_demonter(st, sl_g14, _for_enraciner=False, track=track)

    if st.duel_guard_slot == slot_idx:
        st.duel_guard_slot = None
        extra += 1
    if st.duel_bridged_slot == slot_idx:
        st.duel_bridged = None
        st.duel_bridged_slot = None
        extra += 1
    for r in range(st.cfg.n_players):
        for pi in range(st.cfg.p_max):
            if (
                st.ground_alt[r][pi] > 0
                and st.ground_alt_host_slot[r][pi] == slot_idx
            ):
                st.alt_reserve += st.ground_alt[r][pi]
                extra += st.ground_alt[r][pi]
                st.ground_alt[r][pi] = 0
                st.ground_alt_host_slot[r][pi] = -1
        for mt in (MACHINE_ABATTEUSE, MACHINE_BULLDOZER):
            if (
                st.mach_trapped_anaconda[r][mt] > 0
                and st.anaconda_host_slot[r][mt] == slot_idx
            ):
                st.r_trap_reserve += st.mach_trapped_anaconda[r][mt]
                extra += st.mach_trapped_anaconda[r][mt]
                st.mach_trapped_anaconda[r][mt] = 0
                st.anaconda_host_slot[r][mt] = -1
    if slot_idx in st.caiman_prisoner_by_slot:
        prm, pmt = st.caiman_prisoner_by_slot.pop(slot_idx)
        if st.mach_retired[prm][pmt] or st.is_ray_empty(prm):
            st.mach_boxed[prm][pmt] = True
        else:
            st.return_to_bag((machine_card_code(prm, pmt),))
        extra += 1
    if slot_idx in st.captive_by_slot:
        crm, cmt = st.captive_by_slot.pop(slot_idx)
        _release_chamane_captive(st, crm, cmt, track=track)
        extra += 1

    st.slot_status[slot_idx] = STATUS_A_CONSTRUIRE
    _ops(st, 1 + extra, track=track)


def verb_enraciner(st: CoreState, slot_idx: int, *, track: bool = True) -> None:
    verb_demonter(st, slot_idx, _for_enraciner=True, track=track)
    st.slot_status[slot_idx] = STATUS_REPOUSSE


def verb_glisser(st: CoreState, r_num: int, *, track: bool = True) -> bool:
    col_c = st.reve_col(r_num)
    if col_c is None:
        return False
    if col_c == 1:
        sl = st.slot_of_tile(f"R{r_num}")
        assert sl is not None
        verb_enraciner(st, sl, track=track)
        return True
    if st.reve_by_col[col_c - 2] == 0:
        st.reve_by_col[col_c - 1] = 0
        st.reve_by_col[col_c - 2] = r_num
        _ops(st, 1, track=track)
        check_and_trigger_mycelium_on_entry(st, r_num, col_c - 1, track=track)
        return True
    return False


# AUDIT [BUG-02 | BOGUE | CRITIQUE] : glisser un Rêve défendu hors de sa propre résolution peut le placer sur
# une case déjà traversée par l'Assaut : sa Clôture n'a plus lieu et ses Défenseurs (Tambour et Duel compris)
# restent dessus au tour suivant. Mesuré : 26 parties sur 200 avec G12:C (54 pions bloqués), 28 sur 200 avec
# R3:A + G12:C. Piste : clôturer aussitôt un Rêve défendu déplacé sur une case déjà passée, ou rendre ses pions
# au Ménage (choix d'auteur).
def verb_glisser_saut(
    st: CoreState, r_num: int, steps: int = 1, *, track: bool = True
) -> bool:
    moved = False
    for _ in range(steps):
        col_c = st.reve_col(r_num)
        if col_c is None:
            break
        dst_col = next(
            (c_i for c_i in range(col_c - 1, 0, -1) if st.reve_by_col[c_i - 1] == 0),
            None,
        )
        if dst_col is None:
            sl = st.slot_of_tile(f"R{r_num}")
            assert sl is not None
            verb_enraciner(st, sl, track=track)
            return True
        st.reve_by_col[col_c - 1] = 0
        st.reve_by_col[dst_col - 1] = r_num
        _ops(st, 1, track=track)
        moved = True
        check_and_trigger_mycelium_on_entry(st, r_num, dst_col, track=track)
    return moved


def verb_pondre(
    st: CoreState, r: int, p: int, count: int = 1, *, track: bool = True
) -> int:
    if count <= 0 or st.essaim_reserve <= 0 or not st.est_boisee(r, p):
        return 0
    k = min(count, st.essaim_reserve)
    st.essaim_reserve -= k
    st.insectes[r][p - 1] += k
    _ops(st, k, track=track)
    return k


def verb_regenerer(
    st: CoreState, r: int, p: int, count: int = 1, *, track: bool = True
) -> int:
    if count <= 0 or not st.est_boisee(r, p) or st.souches[r][p - 1] <= 0:
        return 0
    k = min(count, st.souches[r][p - 1])
    st.souches[r][p - 1] -= k
    st.arbres[r][p - 1] += k
    _ops(st, k, track=track)
    excess = st.protected_souches_count(r, p) - st.souches[r][p - 1]
    if excess > 0:
        for s in st.cfg.ordered_seats():
            for d_i in (0, 1):
                if excess <= 0:
                    break
                if st.def_loc[s][d_i] == ("SOUCHE_TAPIR", r, p):
                    st.def_loc[s][d_i] = ("MAIN", 0, 0)
                    _ops(st, 1, track=track)
                    excess -= 1
    return k


def verb_pieger(st: CoreState, r: int, p: int, *, track: bool = True) -> bool:
    if st.r_trap_reserve <= 0 or not st.est_boisee(r, p):
        return False
    st.r_trap_reserve -= 1
    st.pieges[r][p - 1] += 1
    _ops(st, 1, track=track)
    return True


def own_frontier_slots(seat: int, n_players: int) -> tuple[int, int, int, int]:
    left_e, right_e = (seat - 1) % n_players, seat
    return (left_e * 2, left_e * 2 + 1, right_e * 2, right_e * 2 + 1)


def list_nid_parcels(st: CoreState, slot_idx: int) -> tuple[tuple[int, int], ...]:
    if "I" not in st.cfg.peuples:
        return ()
    r0, r1 = st.cfg.frontier_rays(slot_idx)
    return tuple(
        (r, p)
        for r in (r0, r1)
        for p in range(1, st.cfg.p_max + 1)
        if st.est_boisee(r, p) and st.nids[r][p - 1] == 0
    )


def list_legal_wave_targets(
    st: CoreState, seat: int, *, is_wave1: bool
) -> tuple[tuple[Any, ...], ...]:
    cfg = st.cfg
    n = cfg.n_players
    peuple = cfg.peuples[seat]
    allowed_rays = (
        tuple(cfg.ordered_seats())
        if (not is_wave1 or st.is_ray_empty(seat))
        else (seat,)
    )
    raw_slots = (
        tuple(range(2 * n))
        if (not is_wave1 or peuple == "O")
        else own_frontier_slots(seat, n)
    )
    allowed_slots = tuple(sorted(raw_slots, key=lambda sl_i: cfg.frontier_slots[sl_i]))
    out: list[tuple[Any, ...]] = [
        ("FORET", r, p)
        for r in allowed_rays
        for p in range(1, cfg.p_max + 1)
        if st.est_boisee(r, p)
    ]
    for sl in allowed_slots:
        if (
            st.slot_status[sl] == STATUS_A_CONSTRUIRE
            and len(st.defenders_on_frontier(sl)) < 2
        ) or (
            st.is_active_perchoir_slot(sl)
            and len(st.defenders_on_frontier(sl)) < 1
        ):
            out.append(("FRONTIERE", sl))
    for r_num in sorted(rn for rn in st.reve_by_col if rn > 0):
        if st.reve_can_accept_peuple(r_num, peuple):
            out.append(("REVE", r_num))
    return tuple(out)


def list_accalmie_options(st: CoreState, seat: int) -> tuple[tuple[Any, ...], ...]:
    if st.tour >= 7 or all(st.col_flipped):
        return (("PASSER",),)
    cfg = st.cfg
    peuple = cfg.peuples[seat]
    n = cfg.n_players
    seats_ord = cfg.ordered_seats()
    opts: list[tuple[Any, ...]] = [("PASSER",)]

    if not any(
        st.def_loc[seat][i][0] in ("SAC", "PARAVENT", "ANNONCE") for i in (0, 1)
    ):
        seen: set[tuple[int, int]] = set()
        inf_list: list[tuple[int, int, int, int]] = []
        for d_i in (0, 1):
            loc = st.def_loc[seat][d_i]
            if loc[0] == "FORET" and (loc[1], loc[2]) not in seen:
                seen.add((loc[1], loc[2]))
                inf_list.append(
                    (cfg.peuple_prio(cfg.peuples[loc[1]]), loc[2], loc[1], d_i)
                )
        inf_list.sort()
        for _pr, p_i, r_i, d_i in inf_list:
            opts.append(("INFILTRER_SABOTAGE", r_i, p_i, d_i))

    if peuple == "R":
        dests = [
            (r, p)
            for r in seats_ord
            for p in range(1, cfg.p_max + 1)
            if st.est_boisee(r, p) and len(st.defenders_on_cell(r, p)) >= 1
        ]
        if st.r_trap_reserve >= 1:
            for dr, dp in dests:
                opts.append(("POSER_PIEGE_R", dr, dp))
        sources = [
            (sr, sp)
            for sr in seats_ord
            for sp in range(1, cfg.p_max + 1)
            if st.pieges[sr][sp - 1] >= 1
        ]
        for sr, sp in sources:
            for dr, dp in dests:
                if (sr, sp) != (dr, dp):
                    opts.append(("DEPLACER_PIEGE_R", sr, sp, dr, dp))

    if peuple in ("M", "R", "O", "I"):
        target_fam = FAMILLE_CROISSANCE if peuple == "I" else FAMILLE_GARDIEN
        for sl in sorted(range(2 * n), key=lambda sl_i: cfg.frontier_slots[sl_i]):
            tid = cfg.frontier_slots[sl]
            if st.slot_status[sl] != STATUS_ACTIVE:
                continue
            if tid in st.tile_in_bag_cycle:
                continue
            if tid == "G14" and st.teju_under_nid > 0:
                continue
            fam, gov, _num = SYNERGY_META[tid]
            if fam != target_fam or gov != peuple:
                continue
            for r in sorted(
                cfg.frontier_rays(sl), key=lambda ry: cfg.peuple_prio(cfg.peuples[ry])
            ):
                for p in range(1, cfg.p_max + 1):
                    if st.est_boisee(r, p) and len(st.defenders_on_cell(r, p)) >= 1:
                        kind = "ENRACINER_NID" if peuple == "I" else "ENRACINER_GARDIEN"
                        opts.append((kind, sl, r, p))
    return tuple(opts)


def list_ultimate_accalmie_options(
    st: CoreState, seat: int
) -> tuple[tuple[Any, ...], ...]:
    cfg = st.cfg
    peuple = cfg.peuples[seat]
    n = cfg.n_players
    opts: list[tuple[Any, ...]] = [("PASSER",)]
    for sl in sorted(range(2 * n), key=lambda sl_i: cfg.frontier_slots[sl_i]):
        tid = cfg.frontier_slots[sl]
        if st.slot_status[sl] != STATUS_ACTIVE:
            continue
        if tid in st.tile_in_bag_cycle:
            continue
        if tid == "G14" and st.teju_under_nid > 0:
            continue
        _fam, gov, _num = SYNERGY_META[tid]
        if gov != peuple:
            continue
        for r in sorted(
            cfg.frontier_rays(sl), key=lambda ry: cfg.peuple_prio(cfg.peuples[ry])
        ):
            for p in range(1, cfg.p_max + 1):
                if st.est_boisee(r, p) and len(st.defenders_on_cell(r, p)) >= 1:
                    opts.append(("ENRACINER_T7", sl, r, p))
    return tuple(opts)


def _vider_parcelle(st: CoreState, r: int, p: int, *, track: bool = True) -> None:
    _check_matamata_sole_parcel(st, r, track=track)
    m_num = st.nids[r][p - 1]
    if m_num > 0:
        sl = st.slot_of_tile(f"M{m_num}")
        assert sl is not None
        verb_demonter(st, sl, track=track)
    # AUDIT [DEAD-09 | CODE-MORT | MINEUR] : cinq blocs jamais atteints (Défenseurs, Souches couchées, Pièges,
    # anneaux au sol, Duel simple) : le combat a déjà renvoyé ces pièces avant la Percée. Piste : les remplacer
    # par un assert, pour qu'une régression se voie au lieu d'être réparée en silence.
    for s, d_i in st.defenders_on_cell(r, p):
        st.def_loc[s][d_i] = ("MAIN", 0, 0)
        _ops(st, 1, track=track)
    for s in range(st.cfg.n_players):
        for d_i in (0, 1):
            if st.def_loc[s][d_i] == ("SOUCHE_TAPIR", r, p):
                st.def_loc[s][d_i] = ("MAIN", 0, 0)
                _ops(st, 1, track=track)
    tr = st.pieges[r][p - 1]
    if tr > 0:
        st.pieges[r][p - 1] = 0
        st.r_trap_reserve += tr
        _ops(st, tr, track=track)
    ga = st.ground_alt[r][p - 1]
    if ga > 0:
        st.ground_alt[r][p - 1] = 0
        st.ground_alt_host_slot[r][p - 1] = -1
        st.alt_reserve += ga
        _ops(st, ga, track=track)
    if st.duel_pos == (r, p):
        st.duel_pos = None
        _ops(st, 1, track=track)
    if st.duel_bridged is not None:
        br0, br1, bp = st.duel_bridged
        if p == bp and r in (br0, br1):
            st.duel_bridged = None
            st.duel_bridged_slot = None
            _ops(st, 1, track=track)
    ins = st.insectes[r][p - 1]
    if ins > 0:
        st.insectes[r][p - 1] = 0
        st.essaim_reserve += ins
        _ops(st, ins, track=track)
    if st.is_ray_empty(r):
        for mt in (MACHINE_ABATTEUSE, MACHINE_BULLDOZER):
            if st.mach_trapped_anaconda[r][mt] > 0:
                st.r_trap_reserve += st.mach_trapped_anaconda[r][mt]
                st.mach_trapped_anaconda[r][mt] = 0
                st.anaconda_host_slot[r][mt] = -1
            for sl_p, pr in list(st.caiman_prisoner_by_slot.items()):
                if pr == (r, mt):
                    st.caiman_prisoner_by_slot.pop(sl_p, None)
                    st.mach_boxed[r][mt] = True
                    _ops(st, 1, track=track)
            for sl_c, cap in list(st.captive_by_slot.items()):
                if cap == (r, mt):
                    st.captive_by_slot.pop(sl_c, None)
                    _release_chamane_captive(st, r, mt, track=track)
            if not st.mach_retired[r][mt]:
                if st.mach_alt[r][mt] > 0:
                    st.alt_reserve += st.mach_alt[r][mt]
                    _ops(st, st.mach_alt[r][mt], track=track)
                    st.mach_alt[r][mt] = 0
                if st.mach_col[r][mt] != 0:
                    st.mach_col[r][mt] = 0
                    st.mach_boxed[r][mt] = True
                    _ops(st, 1, track=track)
                st.mach_retired[r][mt] = True
                st.mach_pos[r][mt] = 0
                _ops(st, 1, track=track)
    else:
        dst = st.next_machine_vers_bordure(r, p) or st.next_machine_vers_coeur(r, p)
        assert dst is not None
        for mt in (MACHINE_ABATTEUSE, MACHINE_BULLDOZER):
            if not st.mach_retired[r][mt] and st.mach_pos[r][mt] == p:
                st.mach_pos[r][mt] = dst
                _ops(st, 1, track=track)


def _pop_defender(st: CoreState, r: int, p: int) -> None:
    ordered = sorted(
        range(st.cfg.n_players),
        key=lambda s: (0 if s == r else 1, st.cfg.peuple_prio(st.cfg.peuples[s])),
    )
    for s in ordered:
        for d_i in (1, 0):
            if st.def_loc[s][d_i] == ("FORET", r, p):
                st.def_loc[s][d_i] = ("MAIN", 0, 0)
                return
    raise AssertionError(f"Aucun Defenseur en ({r},{p})")


def fire_trigger(
    st: CoreState,
    agent: CoreAgent,
    trig_code: int,
    *,
    target_ray: int | None = None,
    involved_seats: set[int] | None = None,
    trigger_machine: tuple[int, int] | None = None,
    trigger_origin_parcel: int = 0,
    parade_excess: int = 0,
    track: bool = True,
) -> None:
    cfg = st.cfg
    if cfg.nb_animaux <= 0:
        return
    if track:
        st.metrics.trigger_events_by_type[trig_code - 1] += 1
    matches: list[tuple[int, int, int, int, int]] = []
    for idx_g, g_num in enumerate(st.gardiens_by_trig[trig_code - 1]):
        tid = f"G{g_num}"
        sl = st.slot_of_tile(tid)
        if sl is None:
            continue
        r_gov, r_part = cfg.frontier_rays(sl)
        ok_pf = trig_code in (TRIG_PARADE, TRIG_FURTIVITE) and target_ray in (
            r_gov,
            r_part,
        )
        ok_en = (
            trig_code == TRIG_ENTRAIDE
            and involved_seats is not None
            and r_gov in involved_seats
        )
        if ok_pf or ok_en:
            matches.append(
                (cfg.peuple_prio(cfg.peuples[r_gov]), idx_g, g_num, r_gov, sl)
            )
    if trig_code == TRIG_FURTIVITE and target_ray is not None:
        sl12 = st.slot_of_tile("G12")
        if (
            sl12 is not None
            and st.slot_status[sl12] == STATUS_REPOUSSE
            and cfg.tile_spec("G12").effect_kind == "G12_B_L_OEIL_ENTROUVERT"
            and 12 not in st.gardiens_by_trig[trig_code - 1]
        ):
            r_gov12, r_part12 = cfg.frontier_rays(sl12)
            if target_ray in (r_gov12, r_part12):
                matches.append(
                    (cfg.peuple_prio(cfg.peuples[r_gov12]), 99, 12, r_gov12, sl12)
                )
    # AUDIT [FID-13 | FIDELITE | MINEUR] : contrat §1 : un même joueur ordonne librement ses propres effets
    # simultanés. Ici deux Gardiens d'un même Gouverneur s'activent dans l'ordre de pose, et les Nids (Étape
    # 4.A.3) dans l'ordre M1..M5. Piste : proposer l'ordre quand les effets interagissent, ou écrire « ordre de
    # la piste » dans le livret des tuiles.
    matches.sort()
    for _pr, _ig, g_num, r_gov, sl in matches:
        if track:
            st.metrics.gardien_acts += 1
            st.metrics.gardien_acts_by_trig[trig_code - 1] += 1
        ctx = TileContext(
            slot_idx=sl,
            tile_id=f"G{g_num}",
            gouverneur_seat=r_gov,
            window=WINDOW_GARDIEN,
            trigger_code=trig_code,
            trigger_machine=trigger_machine,
            trigger_origin_parcel=trigger_origin_parcel,
            parade_excess=parade_excess,
        )
        dispatch_tile_window(st, agent, ctx, track=track)


def apply_final_repousse(st: CoreState, *, cause: str = CAUSE_TOUR_7) -> GameOver:
    cfg = st.cfg
    if not st.repousse_applied:
        st.etape = 5
        sl_r6 = st.slot_of_tile("R6")
        if (
            sl_r6 is not None
            and st.slot_status[sl_r6] == STATUS_REPOUSSE
            and cfg.tile_spec("R6").effect_kind == "R6_A_LES_PETITES_MAINS"
        ):
            for r in cfg.ordered_seats():
                for p in range(cfg.p_max, 0, -1):
                    ins_p = st.insectes[r][p - 1]
                    if ins_p > 0 and st.souches[r][p - 1] > 0:
                        verb_regenerer(st, r, p, ins_p, track=True)
        # AUDIT [FACT-03 | DUPLICATION | MINEUR] : quotas de Repousse calculés trois fois (ici, choose_accalmie
        # / ENRACINER_T7 et evaluate_post_turn_state). Piste : une méthode unique CoreState.quotas_repousse().
        quotas = [0] * cfg.n_players
        for sl, st_code in enumerate(st.slot_status):
            if st_code == STATUS_REPOUSSE:
                motif = cfg.tile_spec(cfg.frontier_slots[sl]).repousse_motif
                r_o, r_v = cfg.frontier_rays(sl)
                quotas[r_o] += 2 if motif == "[2]" else 1
                if motif == "[1+1]":
                    quotas[r_v] += 1
        for r in range(cfg.n_players):
            rem = quotas[r]
            for p in range(cfg.p_max, 0, -1):
                if rem <= 0:
                    break
                rem -= verb_regenerer(st, r, p, rem, track=True)
        st.repousse_applied = True
    tot = st.total_arbres() + st.active_or_rooted_tapir_stumps()
    return GameOver(st.tour, cause, tot, tot / float(cfg.total_init_trees))


def place_wave_pawn(
    st: CoreState,
    seat: int,
    tgt: tuple[Any, ...],
    agent: CoreAgent,
    *,
    is_wave1: bool = False,
    track: bool = True,
) -> None:
    d_i = next((i for i in (0, 1) if st.def_loc[seat][i][0] == "MAIN"), None)
    if d_i is None or tgt[0] == "PASSER_IMPASSE":
        return
    peuple = st.cfg.peuples[seat]
    if tgt[0] == "FORET":
        rf, pf = int(tgt[1]), int(tgt[2])
        st.def_loc[seat][d_i] = ("FORET", rf, pf)
        _ops(st, 1, track=track)
        if (
            peuple == "M"
            and not st.has_duel_deployed()
            and agent.choose_duel(make_obs(st, seat, agent), rf, pf)
        ):
            st.duel_pos = (rf, pf)
            _ops(st, 1, track=track)
    elif tgt[0] == "FRONTIERE":
        sl = int(tgt[1])
        if (
            track
            and is_wave1
            and peuple == "O"
            and sl not in own_frontier_slots(seat, st.cfg.n_players)
        ):
            st.metrics.envol_uses += 1
        st.def_loc[seat][d_i] = ("FRONTIERE", sl, 0)
        _ops(st, 1, track=track)
    elif tgt[0] == "REVE":
        rn = int(tgt[1])
        st.def_loc[seat][d_i] = ("REVE", rn, 0)
        _ops(st, 1, track=track)
        if (
            peuple == "M"
            and not st.has_duel_deployed()
            and st.effective_reve_effect(rn) == "R3_A_ELLE_FAIT_FACE"
            and agent.choose_duel(make_obs(st, seat, agent), seat, 0)
        ):
            st.duel_on_reve = rn
            _ops(st, 1, track=track)
        elif (
            peuple == "H"
            and st.tambour_reve == 0
            and agent.choose_tambour(make_obs(st, seat, agent), rn)
        ):
            st.tambour_reve = rn
            _ops(st, 1, track=track)


def close_silence_and_open_paravents(
    st: CoreState, agent: CoreAgent, *, track: bool = True
) -> None:
    if st.paravents_ouverts:
        st._step2_cache_active = False
        st._step2_threat_cache.clear()
        return
    so = st.cfg.seat_of("O")
    if so is not None:
        co, d1o, d2o = st.hand_card[so], st.hand_d1[so], st.hand_d2[so]
        if (1 <= co <= 12 or co == CARD_TILE_G8) and d1o > 0 and d2o > 0:
            if d1o != d2o:
                d_lo, d_hi = min(d1o, d2o), max(d1o, d2o)
                if track:
                    st.metrics.oiseau_2dice_choices += 1
                    if st.active_col_tactic(d_lo) != st.active_col_tactic(d_hi):
                        st.metrics.oiseau_2dice_diff_tactic += 1
                ch = agent.choose_oiseau_die(make_obs(st, so, agent), co, (d_lo, d_hi))
                discarded_d = d_hi if ch == d_lo else d_lo
                st.hand_d1[so], st.hand_d2[so] = ch, 0
            else:
                discarded_d = d2o
                st.hand_d2[so] = 0
            sl_g4 = st.slot_of_tile("G4")
            if (
                sl_g4 is not None
                and st.slot_status[sl_g4] == STATUS_ACTIVE
                and st.cfg.tile_spec("G4").effect_kind == "G4_A_SERRE_DU_SECOND_DE"
            ):
                st.harpie_die = discarded_d
                _ops(st, 1, track=track)
    st.paravents_ouverts = True
    st._step2_cache_active = False
    st._step2_threat_cache.clear()


def construct_single_slot(
    st: CoreState,
    agent: CoreAgent,
    sl: int,
    b_seats: set[int],
    *,
    clear_frontier_builders: bool = True,
    track: bool = True,
) -> bool:
    cfg = st.cfg
    tid = cfg.frontier_slots[sl]
    if st.slot_status[sl] != STATUS_A_CONSTRUIRE:
        return False
    fam, gov, num = SYNERGY_META[tid]
    s_gov = cfg.seat_of(gov)
    if s_gov is None:
        return False
    # AUDIT [BUG-03 | BOGUE | MAJEUR] : avec clear_frontier_builders=False (R5:B copié par G11:A pendant l'Étape
    # 3), la tuile se bâtit alors que 2 bâtisseurs attendent dessus et ne sont pas rendus. Sur l'Iguane G5:A, 2
    # pions restent au perchoir : AssertionError « Defenseur sur frontiere apres Etape 3 » et symétrie chirale
    # rompue (2 paires sur 18 912, jusqu'à 4,55 pt). Piste : rendre les bâtisseurs présents quel que soit le
    # mode de construction.
    builders = st.defenders_on_frontier(sl) if clear_frontier_builders else []
    entered = False
    if fam == FAMILLE_GARDIEN and cfg.nb_animaux >= 1:
        avail = tuple(
            t
            for t in cfg.allowed_triggers(tid)
            if len(st.gardiens_by_trig[t - 1]) < 2
        )
        if avail:
            if len(avail) == 1:
                tr_ch = avail[0]
            else:
                tr_ch = agent.choose_gardien_bandeau(
                    make_obs(st, s_gov, agent), sl, avail
                )
                if track:
                    st.metrics.record_pause(s_gov, len(avail))
            st.gardiens_by_trig[tr_ch - 1].append(num)
            entered = True
    elif fam == FAMILLE_REVE and st.reve_by_col[TRACK_LEN - 1] == 0:
        st.reve_by_col[TRACK_LEN - 1] = num
        entered = True
    elif fam == FAMILLE_CROISSANCE:
        ncells = list_nid_parcels(st, sl)
        if ncells:
            if len(ncells) == 1:
                nr, np = ncells[0]
            else:
                nr, np = agent.choose_nid_parcel(
                    make_obs(st, s_gov, agent), sl, ncells
                )
                if track:
                    st.metrics.record_pause(s_gov, len(ncells))
            st.nids[nr][np - 1] = num
            entered = True
    if entered:
        st.slot_status[sl] = STATUS_ACTIVE
        for sb, db in builders:
            st.def_loc[sb][db] = ("MAIN", 0, 0)
        _ops(st, 1 + len(builders), track=track)
        if track:
            st.metrics.tiles_total += 1
            st.metrics.tile_built_by_id[tid] = (
                st.metrics.tile_built_by_id.get(tid, 0) + 1
            )
            if st.tour <= 3:
                st.metrics.tiles_t1_t3 += 1
        if fam == FAMILLE_REVE:
            check_and_trigger_mycelium_on_entry(st, num, TRACK_LEN, track=track)
        if len(b_seats) >= 2:
            fire_trigger(
                st, agent, TRIG_ENTRAIDE, involved_seats=b_seats, track=track
            )
    return entered


def run_step3_constructions(
    st: CoreState, agent: CoreAgent, *, track: bool = True
) -> None:
    cfg = st.cfg
    n = cfg.n_players
    st.etape = 3
    if track:
        st.metrics.reset_chain()
    for s_gov in cfg.ordered_seats():
        p_gov = cfg.peuples[s_gov]
        comp = sorted(
            [
                sl
                for sl, tid in enumerate(cfg.frontier_slots)
                if SYNERGY_META[tid][1] == p_gov
                and st.slot_status[sl] == STATUS_A_CONSTRUIRE
                and len(st.defenders_on_frontier(sl)) == 2
            ],
            key=lambda sl_i: cfg.frontier_slots[sl_i],
        )
        # AUDIT [STAT-10 | STATISTIQUE | MINEUR] : le contrat (§4, Étape 3.1) décrit ici un vrai choix du
        # Gouverneur, mais aucun record_pause ne le compte ; même oubli pour le Duel joint par R3:B. Les pauses
        # BGA sont donc sous-estimées d'environ 0,16 par tour. Piste : record_pause(s_gov, 2) quand les deux
        # tuiles partagent un accueil ou que le bandeau Entraide est occupé.
        if len(comp) == 2:
            s0, s1 = agent.choose_construction_order(
                make_obs(st, s_gov, agent), ((comp[0], comp[1]), (comp[1], comp[0]))
            )
            comp = [s0, s1]
        for sl in comp:
            builders = st.defenders_on_frontier(sl)
            b_seats = {sb for sb, _ in builders}
            construct_single_slot(
                st, agent, sl, b_seats, clear_frontier_builders=True, track=track
            )
    # AUDIT [BUG-03 | BOGUE | MAJEUR] : second verrou manquant : le perchoir est exempté de nettoyage même s'il
    # porte 2 pions. Piste : garder un seul guetteur (le premier selon l'ordre universel) et rendre l'autre.
    for sl in range(2 * n):
        if st.is_active_perchoir_slot(sl):
            continue
        for sb, db in st.defenders_on_frontier(sl):
            st.def_loc[sb][db] = ("MAIN", 0, 0)
            _ops(st, 1, track=track)


def _resolve_g1b_ambush(
    st: CoreState, agent: CoreAgent, picker_seat: int, *, track: bool = True
) -> None:
    cfg = st.cfg
    n = cfg.n_players
    sm = cfg.seat_of("M")
    assert sm is not None
    adj = tuple(
        sorted(
            dict.fromkeys((picker_seat, (picker_seat - 1) % n, (picker_seat + 1) % n)),
            key=lambda rm_i: cfg.peuple_prio(cfg.peuples[rm_i]),
        )
    )
    et_opts = tuple(
        ("ETOUFFER", rm, mt)
        for rm in adj
        for mt in (MACHINE_ABATTEUSE, MACHINE_BULLDOZER)
        if st.mach_col[rm][mt] > 0 and not st.mach_retired[rm][mt]
    )
    ch_et = resolve_tile_choice(
        st, agent, sm, "G1", WINDOW_GARDIEN, et_opts, allow_pass=False, track=track
    )
    if ch_et is not None:
        verb_etouffer(st, int(ch_et[1]), int(ch_et[2]), track=track)
    st.tile_in_bag_cycle.discard("G1")
    sl_g1 = st.slot_of_tile("G1")
    b_idx = st.g1_last_bandeau or 1
    st.g1_last_bandeau = 0
    if sl_g1 is not None:
        if len(st.gardiens_by_trig[b_idx - 1]) < 2:
            ret_opts = (("RETOUR_G1_ACTIF", b_idx), ("RETOUR_G1_REPOUSSE", sl_g1))
            ch_r = resolve_tile_choice(
                st,
                agent,
                sm,
                "G1",
                WINDOW_GARDIEN,
                ret_opts,
                allow_pass=False,
                track=track,
            )
            if ch_r is not None and ch_r[0] == "RETOUR_G1_ACTIF":
                st.gardiens_by_trig[b_idx - 1].append(1)
                _ops(st, 1, track=track)
            else:
                verb_enraciner(st, sl_g1, track=track)
        else:
            verb_enraciner(st, sl_g1, track=track)


def _resolve_g8b_boto(st: CoreState, agent: CoreAgent, *, track: bool = True) -> None:
    cfg = st.cfg
    seats_ord = cfg.ordered_seats()
    sm = cfg.seat_of("M")
    assert sm is not None
    st.boto_track_col = 0
    st.tile_in_bag_cycle.discard("G8")
    if st.alt_reserve > 0:
        alt_opts = tuple(
            ("ALTERER", rm, mt)
            for rm in seats_ord
            for mt in (MACHINE_ABATTEUSE, MACHINE_BULLDOZER)
            if st.is_machine_in_forest(rm, mt)
        )
        ch_a = resolve_tile_choice(
            st, agent, sm, "G8", WINDOW_GARDIEN, alt_opts, allow_pass=False, track=track
        )
        if ch_a is not None:
            verb_alterer(st, int(ch_a[1]), int(ch_a[2]), track=track)
    sl_g8 = st.slot_of_tile("G8")
    if sl_g8 is not None:
        avail_b = tuple(
            t for t in cfg.allowed_triggers("G8") if len(st.gardiens_by_trig[t - 1]) < 2
        )
        if not avail_b:
            verb_demonter(st, sl_g8, track=track)
        elif len(avail_b) == 1:
            st.gardiens_by_trig[avail_b[0] - 1].append(8)
            _ops(st, 1, track=track)
        else:
            tr_ch = agent.choose_gardien_bandeau(
                make_obs(st, sm, agent), sl_g8, avail_b
            )
            if track:
                st.metrics.record_pause(sm, len(avail_b))
            st.gardiens_by_trig[tr_ch - 1].append(8)
            _ops(st, 1, track=track)


def _resolve_reve_action_and_close(
    st: CoreState,
    agent: CoreAgent,
    col_c: int,
    r_num: int,
    seats_ord: list[int],
    se: int | None,
    *,
    is_deferred_r3a: bool = False,
    track: bool = True,
) -> None:
    cfg = st.cfg
    tot_occ = st.reve_total_occupants(r_num)
    # AUDIT [BUG-02 | BOGUE | CRITIQUE] : sortie anticipée sans Clôture : si le Rêve a quitté col_c (G12:C,
    # G11:A, ou R3:A différé), Défenseurs, Piège, Insecte, Duel et Tambour restent posés sur lui. Piste :
    # exécuter la Clôture systématique (contrat §4.B.1) même sans action.
    if tot_occ <= 0 or st.reve_col(r_num) != col_c:
        return
    tid_r = f"R{r_num}"
    sl_r = st.slot_of_tile(tid_r)
    assert sl_r is not None
    s_gov = cfg.seat_of(SYNERGY_META[tid_r][1])
    assert s_gov is not None

    # AUDIT [DEAD-02 | CODE-MORT | MINEUR] : variable calculée puis jetée par « _ = real_defs_r » en fin de
    # fonction. Piste : supprimer les deux lignes.
    real_defs_r = list(st.defenders_on_reve_tile(r_num))
    r_seats = set(st.reve_all_occupant_seats(r_num))
    has_tamb = st.tambour_reve == r_num
    eff_r = st.effective_reve_effect(r_num)

    st.reve_resolved_this_turn.add(r_num)
    any_token_left = any(
        st.mach_col[rm][mt] == col_c and not st.mach_retired[rm][mt]
        for rm in seats_ord
        for mt in (MACHINE_ABATTEUSE, MACHINE_BULLDOZER)
    )
    if is_deferred_r3a and any_token_left:
        # R3:A ne s'active ni ne glisse s'il reste un jeton (ex. etreint par G9:A)
        if st.tambour_reve == r_num:
            st.tambour_reve = 0
            _ops(st, 1, track=track)
    elif eff_r == "R5_A_LE_GRAND_CONSEIL":
        if track:
            st.metrics.reve_gliss += 1
        for _ in range(tot_occ):
            if st.reve_col(r_num) is None:
                break
            verb_glisser(st, r_num, track=track)
        if has_tamb and st.reve_col(r_num) is not None:
            if track:
                st.metrics.tambour_uses += 1
            if st.tambour_reve == r_num:
                st.tambour_reve = 0
                _ops(st, 1, track=track)
            if _active_reves_with_effect(st, "R2_C_DOUBLE_ECHO_DU_TAMBOUR"):
                gl = verb_glisser_saut(st, r_num, 2, track=track)
            else:
                gl = verb_glisser(st, r_num, track=track)
            if gl:
                _trigger_r1c_resonance(st, agent, track=track)
    else:
        act_m = [
            (rm, mt)
            for rm in seats_ord
            for mt in (MACHINE_ABATTEUSE, MACHINE_BULLDOZER)
            if st.mach_col[rm][mt] == col_c and not st.mach_retired[rm][mt]
        ]
        should_etouffer = (
            not is_deferred_r3a
            and bool(act_m)
            and (tot_occ >= 2 or eff_r == "R9_C_BRUME_HAUTES_BRANCHES")
        )
        if should_etouffer:
            if track:
                st.metrics.reve_etouff += 1
            if len(act_m) == 1:
                rm, mt = act_m[0]
            else:
                rm, mt = agent.choose_reve_etouffer(
                    make_obs(st, s_gov, agent), col_c, tuple(act_m)
                )
                if track:
                    st.metrics.record_pause(s_gov, len(act_m))
            verb_etouffer(st, rm, mt, track=track)
            so = cfg.seat_of("O")
            # AUDIT [FID-10 | FIDELITE | MINEUR] : R9:C n'annonce l'Altération que pour son Défenseur unique
            # (« si ce Défenseur appartient aux Entités ou aux Oiseaux ») ; ici un Oiseau altère aussi quand 2
            # Défenseurs étouffent. Piste : exiger tot_occ == 1 pour la branche O, ou élargir le texte.
            alter_by_occ = (se is not None and se in r_seats) or (
                eff_r == "R9_C_BRUME_HAUTES_BRANCHES"
                and so is not None
                and so in r_seats
            )
            if alter_by_occ:
                verb_alterer(st, rm, mt, track=track)
            dispatch_tile_window(
                st,
                agent,
                TileContext(
                    slot_idx=sl_r,
                    tile_id=tid_r,
                    gouverneur_seat=s_gov,
                    window=WINDOW_REVE_ETOUFFE,
                    reve_col=col_c,
                    stifled_machine=(rm, mt),
                ),
                track=track,
            )
        else:
            if track:
                st.metrics.reve_gliss += 1
            dispatch_tile_window(
                st,
                agent,
                TileContext(
                    slot_idx=sl_r,
                    tile_id=tid_r,
                    gouverneur_seat=s_gov,
                    window=WINDOW_REVE_GLISSE,
                    reve_col=col_c,
                ),
                track=track,
            )
            verb_glisser(st, r_num, track=track)

        if has_tamb:
            if eff_r == "R1_A_LA_TRANSE":
                # Le Tambour reste sur R1:A (s'il est encore actif) jusqu'apres la case 6
                pass
            else:
                if track:
                    st.metrics.tambour_uses += 1
                if st.tambour_reve == r_num:
                    st.tambour_reve = 0
                    _ops(st, 1, track=track)
                if _active_reves_with_effect(st, "R2_C_DOUBLE_ECHO_DU_TAMBOUR"):
                    gl = verb_glisser_saut(st, r_num, 2, track=track)
                else:
                    gl = verb_glisser(st, r_num, track=track)
                # AUDIT [FID-08 | FIDELITE | MINEUR] : R1:C (« ce Rêve ou un autre ») ne résonne pas quand le
                # Tambour fait sortir R1 lui-même : la liste des Rêves actifs est lue après son Enracinement.
                # Piste : calculer la résonance avant le Glissement.
                if gl:
                    _trigger_r1c_resonance(st, agent, track=track)

    if st.reve_col(r_num) == col_c and st.track_mycelium[col_c - 1] > 0:
        check_and_trigger_mycelium_on_entry(st, r_num, col_c, track=track)

    # Cloture systematique
    # AUDIT [FID-07 | FIDELITE | MINEUR] : R3:B promet un déploiement « à sa Clôture », mais si R3 vient de
    # s'Enraciner (case 1 ou Tambour) verb_demonter a déjà renvoyé ses Défenseurs en main : rem_defs est vide.
    # Piste : mémoriser les Défenseurs avant le Glissement.
    rem_defs = st.defenders_on_reve_tile(r_num)
    if eff_r == "R3_B_LA_CHARGE_APRES_LE_SONGE" and rem_defs:
        r0, r1 = cfg.frontier_rays(sl_r)
        dep_cells = [
            (dr, dp)
            for dr in sorted((r0, r1), key=lambda ry: cfg.peuple_prio(cfg.peuples[ry]))
            for dp in range(1, cfg.p_max + 1)
            if st.est_boisee(dr, dp)
        ]
        for sr, dr_i in sorted(
            rem_defs, key=lambda it: cfg.peuple_prio(cfg.peuples[it[0]])
        ):
            if dep_cells:
                opts_dep = tuple(("R3B_DEPLOYER", dr, dp) for dr, dp in dep_cells)
                ch_d = resolve_tile_choice(
                    st,
                    agent,
                    s_gov,
                    tid_r,
                    WINDOW_REVE_GLISSE,
                    opts_dep,
                    allow_pass=False,
                    track=track,
                )
                assert ch_d is not None
                dr_t, dp_t = int(ch_d[1]), int(ch_d[2])
                st.def_loc[sr][dr_i] = ("FORET", dr_t, dp_t)
                _ops(st, 1, track=track)
                if (
                    cfg.peuples[sr] == "M"
                    and not st.has_duel_deployed()
                    and agent.choose_duel(make_obs(st, sr, agent), dr_t, dp_t)
                ):
                    st.duel_pos = (dr_t, dp_t)
                    _ops(st, 1, track=track)
            else:
                st.def_loc[sr][dr_i] = ("MAIN", 0, 0)
                _ops(st, 1, track=track)
    else:
        for sr, dr_i in rem_defs:
            st.def_loc[sr][dr_i] = ("MAIN", 0, 0)
        _ops(st, len(rem_defs), track=track)

    if st.reve_trap_defs[r_num] > 0:
        st.r_trap_reserve += st.reve_trap_defs[r_num]
        _ops(st, st.reve_trap_defs[r_num], track=track)
        st.reve_trap_defs[r_num] = 0
    if st.reve_insect_defs[r_num] > 0:
        st.essaim_reserve += st.reve_insect_defs[r_num]
        _ops(st, st.reve_insect_defs[r_num], track=track)
        st.reve_insect_defs[r_num] = 0
    if st.duel_on_reve == r_num:
        st.duel_on_reve = 0
        _ops(st, 1, track=track)

    _ = real_defs_r
    # AUDIT [FID-14 | FIDELITE | MINEUR] : quand R3:A différé n'a pas agi (jeton étreint par G9:A encore sur sa
    # case), la Clôture déclenche tout de même Entraide. Piste : confirmer que la Clôture sans action allume le
    # bandeau, sinon conditionner l'appel.
    if tot_occ >= 2 and len(r_seats) >= 2:
        fire_trigger(st, agent, TRIG_ENTRAIDE, involved_seats=r_seats, track=track)


def _m1_active_pos(st: CoreState) -> tuple[int, int, str] | None:
    sl1 = st.slot_of_tile("M1")
    if sl1 is None or st.slot_status[sl1] != STATUS_ACTIVE:
        return None
    eff1 = st.cfg.tile_spec("M1").effect_kind
    if eff1 not in ("M1_B_LA_TOUR_DE_GUET", "M1_C_REMPART_D_ARGILE_ROUGE"):
        return None
    for r in range(st.cfg.n_players):
        for pi in range(st.cfg.p_max):
            if st.nids[r][pi] == 1:
                return r, pi + 1, eff1
    return None


def _is_m1b_neighbor(st: CoreState, m1_r: int, m1_p: int, rm: int, p_cur: int) -> bool:
    if (rm, p_cur) == (m1_r, m1_p):
        return False
    n = st.cfg.n_players
    if rm == m1_r:
        return p_cur in (
            st.next_boisee_vers_coeur(m1_r, m1_p),
            st.next_boisee_vers_bordure(m1_r, m1_p),
        )
    return p_cur == m1_p and rm in ((m1_r - 1) % n, (m1_r + 1) % n)


def _find_r8a_trap_mirror(st: CoreState, rm: int, p_cur: int) -> tuple[int, int] | None:
    for _rn8, sl8 in _active_reves_with_effect(st, "R8_A_LE_REFLET_DES_PIEGES"):
        r0, r1 = st.cfg.frontier_rays(sl8)
        if rm in (r0, r1):
            r_oth = r1 if rm == r0 else r0
            if st.est_boisee(r_oth, p_cur) and st.pieges[r_oth][p_cur - 1] > 0:
                return r_oth, p_cur
    return None


def _is_m2a_fosse(st: CoreState, rm: int, p_cur: int) -> bool:
    sl2 = st.slot_of_tile("M2")
    if (
        sl2 is None
        or st.slot_status[sl2] != STATUS_ACTIVE
        or st.cfg.tile_spec("M2").effect_kind != "M2_A_LA_FOSSE_GROUILLANTE"
    ):
        return False
    return rm in st.cfg.frontier_rays(sl2) and st.insectes[rm][p_cur - 1] >= 2


def run_step4_assaut(st: CoreState, agent: CoreAgent, *, track: bool = True) -> None:
    cfg = st.cfg
    n = cfg.n_players
    seats_ord = cfg.ordered_seats()
    st.etape = 4
    st.current_assaut_col = 0
    st.mach_activated_this_turn = [[False, False] for _ in range(n)]
    st.reve_resolved_this_turn.clear()
    if track:
        st.metrics.reset_chain()
    _ops(st, n, track=track)

    # 4.A.1 Jetons Machine + Faux Jeton G8:B
    for s in seats_ord:
        c = st.hand_card[s]
        if 1 <= c <= 12:
            mr, mt = unpack_machine_card(c)
            if not st.mach_retired[mr][mt]:
                st.mach_col[mr][mt] = st.hand_d1[s]
            else:
                st.mach_boxed[mr][mt] = True
            _ops(st, 1, track=track)
            st.hand_card[s] = CARD_NONE
            st.hand_d1[s] = st.hand_d2[s] = 0
            st.hand_card_public[s] = False
        elif c == CARD_TILE_G8:
            st.boto_track_col = st.hand_d1[s]
            _ops(st, 1, track=track)
            st.hand_card[s] = CARD_NONE
            st.hand_d1[s] = st.hand_d2[s] = 0
            st.hand_card_public[s] = False

    # 4.A.1b G1:B Rodeur invisible dans les fourrets
    for s in seats_ord:
        if st.hand_card[s] == CARD_TILE_G1:
            st.hand_card[s] = CARD_NONE
            st.hand_d1[s] = st.hand_d2[s] = 0
            st.hand_card_public[s] = False
            _ops(st, 1, track=track)
            _resolve_g1b_ambush(st, agent, s, track=track)

    # 4.A.2 Defenseurs infiltres
    for s in seats_ord:
        c = st.hand_card[s]
        if is_saboteur_card(c):
            os_i, od_i = unpack_saboteur_card(c)
            adj = tuple(
                sorted(
                    dict.fromkeys((s, (s - 1) % n, (s + 1) % n)),
                    key=lambda rm_i: cfg.peuple_prio(cfg.peuples[rm_i]),
                )
            )
            rec_l = [
                (rm, mt)
                for rm in adj
                for mt in (MACHINE_ABATTEUSE, MACHINE_BULLDOZER)
                if st.is_machine_in_forest(rm, mt)
                and st.next_machine_vers_bordure(rm, st.mach_pos[rm][mt]) is not None
            ]
            chosen: tuple[int, int] | None = None
            if len(rec_l) == 1:
                chosen = rec_l[0]
            elif len(rec_l) >= 2:
                chosen = agent.choose_saboteur_target(
                    make_obs(st, s, agent), tuple(rec_l)
                )
                if track:
                    st.metrics.record_pause(s, len(rec_l))
            st.hand_card[s] = CARD_NONE
            st.hand_card_public[s] = False
            st.def_loc[os_i][od_i] = ("MAIN", 0, 0)
            _ops(st, 1, track=track)
            if track:
                st.metrics.saboteurs_resolved += 1
            if chosen is not None:
                verb_reculer(
                    st, agent, chosen[0], chosen[1], from_gardien=False, track=track
                )

    # 4.A.3 Eclosion des Nids actifs
    si = cfg.seat_of("I")
    if si is not None:
        active_nids = [
            (m_num, r, p)
            for m_num in range(1, 6)
            for r in range(n)
            for p in range(1, cfg.p_max + 1)
            if st.nids[r][p - 1] == m_num
        ]
        for m_num, nr, np in active_nids:
            tid_m = f"M{m_num}"
            sl_m = st.slot_of_tile(tid_m)
            assert sl_m is not None
            defn_m = get_tile_effect(cfg.tile_spec(tid_m).effect_kind)
            # AUDIT [FACT-06 | DUPLICATION | MINEUR] : les 3 cases d'Éclosion (Nid, vers la bordure, vers le
            # cœur) sont recalculées cinq fois (ici, engine/tiles.py et M2:B, M4:A, M5:B dans
            # engine/effects_v9.py). Piste : une méthode CoreState.cases_eclosion(r, p).
            if not defn_m.replaces_base_eclosion and st.essaim_reserve > 0:
                d_cells: list[tuple[int, int]] = [(nr, np)]
                pb = st.next_boisee_vers_bordure(nr, np)
                if pb is not None:
                    d_cells.append((nr, pb))
                ph = st.next_boisee_vers_coeur(nr, np)
                if ph is not None:
                    d_cells.append((nr, ph))
                if len(d_cells) == 1:
                    dr_c, dp_c = d_cells[0]
                else:
                    dr_c, dp_c = agent.choose_eclosion_cell(
                        make_obs(st, si, agent), m_num, tuple(d_cells)
                    )
                    if track:
                        st.metrics.record_pause(si, len(d_cells))
                verb_pondre(st, dr_c, dp_c, 1, track=track)
            dispatch_tile_window(
                st,
                agent,
                TileContext(
                    slot_idx=sl_m,
                    tile_id=tid_m,
                    gouverneur_seat=si,
                    window=WINDOW_NID_ECLOSION,
                    nid_pos=(nr, np),
                ),
                track=track,
            )

    # 4.B Parcours des cases 1 .. 6
    se = cfg.seat_of("E")
    sl_m3 = st.slot_of_tile("M3")
    has_m3a = (
        sl_m3 is not None
        and cfg.tile_spec("M3").effect_kind == "M3_A_LE_NID_TOMBE"
    )
    for col_c in range(1, TRACK_LEN + 1):
        st.current_assaut_col = col_c
        if st.boto_track_col == col_c:
            _resolve_g8b_boto(st, agent, track=track)

        r_num = st.reve_by_col[col_c - 1]
        deferred_r3a = 0
        if r_num > 0 and st.reve_total_occupants(r_num) > 0:
            if (
                r_num == 2
                and cfg.tile_spec("R2").effect_kind == "R2_A_LA_MEMOIRE_DES_SONGES"
            ):
                rep_reves = [
                    rn_rep
                    for rn_rep in range(1, 11)
                    if rn_rep != 2
                    and (sl_rep := st.slot_of_tile(f"R{rn_rep}")) is not None
                    and st.slot_status[sl_rep] == STATUS_REPOUSSE
                ]
                if rep_reves:
                    s_r2 = cfg.seat_of("E")
                    assert s_r2 is not None
                    opts_mem = tuple(("MEMOIRE_AIEULE", rn_rep) for rn_rep in rep_reves)
                    ch_mem = resolve_tile_choice(
                        st,
                        agent,
                        s_r2,
                        "R2",
                        WINDOW_REVE_GLISSE,
                        opts_mem,
                        allow_pass=False,
                        track=track,
                    )
                    if ch_mem is not None:
                        new_mem = int(ch_mem[1])
                        if st.aieule_memory_reve != new_mem:
                            sl_r2 = st.slot_of_tile("R2")
                            if sl_r2 is not None and sl_r2 in st.captive_by_slot:
                                crm, cmt = st.captive_by_slot.pop(sl_r2)
                                _release_chamane_captive(st, crm, cmt, track=track)
                            st.aieule_memory_reve = new_mem
                            if (
                                st.duel_on_reve == 2
                                and st.effective_reve_effect(2)
                                != "R3_A_ELLE_FAIT_FACE"
                            ):
                                st.duel_on_reve = 0

            if st.effective_reve_effect(r_num) == "R3_A_ELLE_FAIT_FACE":
                deferred_r3a = r_num
            else:
                _resolve_reve_action_and_close(
                    st,
                    agent,
                    col_c,
                    r_num,
                    seats_ord,
                    se,
                    is_deferred_r3a=False,
                    track=track,
                )

        while True:
            nxt_mach: tuple[int, int] | None = None
            for rm in seats_ord:
                for mt in (MACHINE_ABATTEUSE, MACHINE_BULLDOZER):
                    if (
                        st.mach_col[rm][mt] == col_c
                        and not st.mach_retired[rm][mt]
                        and not st.mach_activated_this_turn[rm][mt]
                    ):
                        nxt_mach = (rm, mt)
                        break
                if nxt_mach is not None:
                    break
            if nxt_mach is None:
                break
            rm, mt = nxt_mach
            st.mach_activated_this_turn[rm][mt] = True

            if st.mach_trapped_anaconda[rm][mt] > 0:
                continue
            if (rm, mt) in st.captive_by_slot.values():
                verb_etouffer(st, rm, mt, track=track)
                continue

            if st.mach_alt[rm][mt] > 0:
                st.mach_alt[rm][mt] -= 1
                st.alt_reserve += 1
                if track:
                    st.metrics.alt_triggered += 1
                _ops(st, 1, track=track)
                verb_reculer(st, agent, rm, mt, from_gardien=False, track=track)
                verb_etouffer(st, rm, mt, track=track)
                continue

            tac = st.active_col_tactic(col_c)
            rn_col = st.reve_by_col[col_c - 1]
            is_r7a = (
                rn_col > 0
                and st.effective_reve_effect(rn_col) == "R7_A_LA_FORET_A_L_ENVERS"
            )
            r7a_moved = False
            orig_p_r7a = 0
            if is_r7a:
                orig_p_r7a = st.mach_pos[rm][mt]
                steps_rev = (
                    2 if tac == TAC_AU_LOIN else (1 if tac == TAC_DEVANT else 0)
                )
                _, r7a_moved = _reverse_pas2_r7a(st, rm, mt, steps_rev, track=track)
            else:
                if tac == TAC_DEVANT:
                    verb_avancer(st, rm, mt, 1, track=track)
                elif tac == TAC_AU_LOIN:
                    verb_avancer(st, rm, mt, 2, track=track)

            # AUDIT [PERF-07 | PERFORMANCE | MINEUR] : fermeture recréée à chaque activation de machine alors
            # qu'elle ne sert qu'à R7:A. Même famille : emplacements en tuples de chaînes, ordered_seats()
            # retrié et slot_of_tile() rebalayé à chaque appel. Mis en cache ensemble : x1,00 à x1,03 seulement.
            # À traiter pour la lisibilité, pas pour la vitesse.
            def _finish_r7a(
                _moved: bool = r7a_moved,
                _rm: int = rm,
                _mt: int = mt,
                _orig_p: int = orig_p_r7a,
            ) -> None:
                if _moved and st.is_machine_in_forest(_rm, _mt):
                    fire_trigger(
                        st,
                        agent,
                        TRIG_FURTIVITE,
                        target_ray=_rm,
                        trigger_machine=(_rm, _mt),
                        trigger_origin_parcel=_orig_p,
                        track=track,
                    )

            p_cur = st.mach_pos[rm][mt]
            # AUDIT [FID-15 | FIDELITE | MINEUR] : priorité codée au Pas 3 : anneau au sol (G10:A), Guêpier
            # (M3:A), Piège, reflet (R8:A), fosse (M2:A). Aucun texte ne la fixe, alors que l'ordre change la
            # pièce dépensée. Piste : l'écrire dans le livret des tuiles.
            if st.ground_alt[rm][p_cur - 1] > 0:
                st.ground_alt[rm][p_cur - 1] -= 1
                if st.ground_alt[rm][p_cur - 1] == 0:
                    st.ground_alt_host_slot[rm][p_cur - 1] = -1
                st.mach_alt[rm][mt] += 1
                if track:
                    st.metrics.alt_placed += 1
                _ops(st, 1, track=track)
                verb_etouffer(st, rm, mt, track=track)
                _finish_r7a()
                continue

            if has_m3a and st.nids[rm][p_cur - 1] == 3 and sl_m3 is not None:
                verb_reculer(st, agent, rm, mt, from_gardien=False, track=track)
                verb_demonter(st, sl_m3, track=track)
                verb_etouffer(st, rm, mt, track=track)
                _finish_r7a()
                continue

            if st.pieges[rm][p_cur - 1] > 0:
                st.pieges[rm][p_cur - 1] -= 1
                st.r_trap_reserve += 1
                if track:
                    st.metrics.traps_triggered += 1
                _ops(st, 1, track=track)
                verb_reculer(st, agent, rm, mt, from_gardien=False, track=track)
                verb_etouffer(st, rm, mt, track=track)
                _finish_r7a()
                continue

            mir_trap = _find_r8a_trap_mirror(st, rm, p_cur)
            if mir_trap is not None:
                mr_r, mr_p = mir_trap
                st.pieges[mr_r][mr_p - 1] -= 1
                st.r_trap_reserve += 1
                if track:
                    st.metrics.traps_triggered += 1
                _ops(st, 1, track=track)
                verb_reculer(st, agent, rm, mt, from_gardien=False, track=track)
                verb_etouffer(st, rm, mt, track=track)
                _finish_r7a()
                continue

            if _is_m2a_fosse(st, rm, p_cur):
                st.insectes[rm][p_cur - 1] -= 2
                st.essaim_reserve += 2
                if track:
                    st.metrics.traps_triggered += 1
                _ops(st, 2, track=track)
                verb_reculer(st, agent, rm, mt, from_gardien=False, track=track)
                verb_etouffer(st, rm, mt, track=track)
                _finish_r7a()
                continue

            base_s = cfg.dotation[p_cur - 1]
            raw_seuil = (
                base_s + 1
                if tac == TAC_SUR_PLACE
                else (max(1, base_s - 1) if tac == TAC_AU_LOIN else base_s)
            )
            teju_delta = 0
            # AUDIT [FID-06 | FIDELITE | MINEUR] : l'Insecte de G14:A reste en place si la prochaine machine
            # activée est Altérée ou arrêtée avant le combat, alors que le texte le rend à « la prochaine
            # machine qui s'active sur cette case ». Piste : arbitrer, puis consommer au Pas 1 si le texte est
            # confirmé.
            if st.track_bug_teju[col_c - 1] > 0:
                st.track_bug_teju[col_c - 1] -= 1
                st.essaim_reserve += 1
                teju_delta = -1
                _ops(st, 1, track=track)
            seuil = max(
                1,
                raw_seuil
                + teju_delta
                + query_continuous_seuil_delta(st, col_c, rm, p_cur, tac),
            )

            if track:
                st.metrics.total_strikes += 1
            m1_info = _m1_active_pos(st)
            use_m1b = (
                m1_info is not None
                and m1_info[2] == "M1_B_LA_TOUR_DE_GUET"
                and _is_m1b_neighbor(st, m1_info[0], m1_info[1], rm, p_cur)
            )
            defs_cell = st.defenders_on_cell(rm, p_cur)
            defs_m1b = (
                st.defenders_on_cell(m1_info[0], m1_info[1])
                if use_m1b and m1_info is not None
                else []
            )
            all_defs = defs_cell + defs_m1b
            d_cnt = len(all_defs)
            for sd, di in all_defs:
                st.def_loc[sd][di] = ("MAIN", 0, 0)
            b_duel = 0
            if st.duel_pos == (rm, p_cur) or (
                use_m1b
                and m1_info is not None
                and st.duel_pos == (m1_info[0], m1_info[1])
            ):
                b_duel += 1
                st.duel_pos = None
                if track:
                    st.metrics.duel_uses += 1
            _ops(st, d_cnt + b_duel, track=track)
            ins_local = st.insectes[rm][p_cur - 1]
            ins_m1b = (
                st.insectes[m1_info[0]][m1_info[1] - 1]
                if use_m1b and m1_info is not None
                else 0
            )
            ins_p = ins_local + ins_m1b
            c_bon = query_continuous_defense_bonus(st, rm, p_cur)
            total_f = d_cnt + b_duel + c_bon + ins_p

            if total_f >= seuil:
                if track:
                    st.metrics.parades_count += 1
                sl_m1c = st.slot_of_tile("M1")
                m1c_free = (
                    m1_info is not None
                    and m1_info[2] == "M1_C_REMPART_D_ARGILE_ROUGE"
                    and p_cur == m1_info[1]
                    and sl_m1c is not None
                    and rm in cfg.frontier_rays(sl_m1c)
                )
                ins_dep = 0 if m1c_free else max(0, seuil - d_cnt - b_duel - c_bon)
                if ins_dep > 0:
                    from_loc = min(ins_dep, st.insectes[rm][p_cur - 1])
                    st.insectes[rm][p_cur - 1] -= from_loc
                    from_m1 = ins_dep - from_loc
                    if from_m1 > 0 and m1_info is not None:
                        st.insectes[m1_info[0]][m1_info[1] - 1] -= from_m1
                    st.essaim_reserve += ins_dep
                    _ops(st, 1, track=track)
                fire_trigger(
                    st,
                    agent,
                    TRIG_PARADE,
                    target_ray=rm,
                    trigger_machine=(rm, mt),
                    parade_excess=total_f - seuil,
                    track=track,
                )
                verb_etouffer(st, rm, mt, track=track)
                _finish_r7a()
                continue

            if (
                d_cnt >= 1
                and st.duel_guard_slot is not None
                and rm in cfg.frontier_rays(st.duel_guard_slot)
            ):
                st.duel_guard_slot = None
                if track:
                    st.metrics.duel_uses += 1
                    st.metrics.parades_count += 1
                _ops(st, 1, track=track)
                verb_etouffer(st, rm, mt, track=track)
                _finish_r7a()
                continue

            if track:
                st.metrics.percees_count += 1
            patron_hit = st.patron_ray == rm
            dr_rm = st.dernier_rempart_machine(rm)
            is_dr = dr_rm is not None and p_cur == dr_rm
            if track and is_dr:
                st.metrics.dr_breaches += 1
            a_b, s_b = st.arbres[rm][p_cur - 1], st.souches[rm][p_cur - 1]
            prot = st.protected_souches_count(rm, p_cur)
            if is_dr or patron_hit:
                felled = a_b
                st.arbres[rm][p_cur - 1] = 0
                st.souches[rm][p_cur - 1] = prot
            elif mt == MACHINE_ABATTEUSE:
                felled = a_b
                st.arbres[rm][p_cur - 1] = 0
                st.souches[rm][p_cur - 1] = max(prot, s_b + a_b - 1)
            else:
                felled = 1 if a_b >= 1 else 0
                st.arbres[rm][p_cur - 1] = a_b - felled
                st.souches[rm][p_cur - 1] = prot
            _ops(st, 1, track=track)
            if track:
                st.metrics.trees_felled_by_turn[st.tour - 1] += felled

            if not st.est_boisee(rm, p_cur):
                _vider_parcelle(st, rm, p_cur, track=track)
            if cfg.nb_animaux >= 1 and not st.temoin_eveil_couche:
                st.temoin_eveil_couche = True
                _ops(st, 1, track=track)

            if patron_hit:
                if track:
                    st.metrics.patron_sanctions += 1
                act_sl = tuple(
                    sorted(
                        (
                            sl
                            for sl, tid in enumerate(cfg.frontier_slots)
                            if SYNERGY_META[tid][1] == cfg.peuples[rm]
                            and st.slot_status[sl] == STATUS_ACTIVE
                            and tid not in st.tile_in_bag_cycle
                            and not (tid == "G10" and st.matamata_pos is not None)
                            and not (tid == "G14" and st.teju_under_nid > 0)
                        ),
                        key=lambda sl_i: cfg.frontier_slots[sl_i],
                    )
                )
                chosen_sl: int | None = None
                if len(act_sl) == 1:
                    chosen_sl = act_sl[0]
                elif len(act_sl) >= 2:
                    chosen_sl = agent.choose_patron_dismantle(
                        make_obs(st, rm, agent), rm, act_sl
                    )
                    if track:
                        st.metrics.record_pause(rm, len(act_sl))
                if chosen_sl is not None:
                    if track:
                        st.metrics.patron_dismantles += 1
                    verb_demonter(st, chosen_sl, track=track)
                st.patron_ray = None
                st.return_to_bag((CARD_PATRON,))
                _ops(st, 1, track=track)

            if st.mach_col[rm][mt] == col_c:
                verb_etouffer(st, rm, mt, track=track)
            _finish_r7a()

        # AUDIT [BUG-04 | BOGUE | MAJEUR] : l'Entraide déclenchée par cette Clôture différée arrive après la
        # boucle des machines de la case. G6:B ou G4:A peuvent alors ramener un jeton sur col_c : il n'est
        # jamais activé et reste sur la piste au tour suivant. Piste : rejouer la boucle while après la Clôture,
        # ou interdire col_c comme destination (voir _h_g6b et _h_g4a).
        if deferred_r3a > 0:
            _resolve_reve_action_and_close(
                st,
                agent,
                col_c,
                deferred_r3a,
                seats_ord,
                se,
                is_deferred_r3a=True,
                track=track,
            )

    if (
        st.tambour_reve > 0
        and st.effective_reve_effect(st.tambour_reve) == "R1_A_LA_TRANSE"
        and st.reve_col(st.tambour_reve) is not None
    ):
        transe_reves = [rn for rn in st.reve_by_col if rn > 0]
        if track:
            st.metrics.tambour_uses += 1
        for rn_t in transe_reves:
            if st.reve_col(rn_t) is not None:
                gl = verb_glisser(st, rn_t, track=track)
                if gl:
                    _trigger_r1c_resonance(st, agent, track=track)
        if st.tambour_reve != 0:
            st.tambour_reve = 0
            _ops(st, 1, track=track)

    st.current_assaut_col = 0
    st.mach_activated_this_turn = [[False, False] for _ in range(n)]
    st.reve_resolved_this_turn.clear()
    if track:
        for ti in range(3):
            cnt_t = len(st.gardiens_by_trig[ti])
            st.metrics.gardien_turns += cnt_t
            st.metrics.gardien_turns_by_trig[ti] += cnt_t


def run_accalmie(st: CoreState, agent: CoreAgent, *, track: bool = True) -> None:
    st.etape = 5
    seats_ord = st.cfg.ordered_seats()
    snap = st.clone()
    planned: dict[int, tuple[Any, ...]] = {}
    for s in seats_ord:
        opts_0 = list_accalmie_options(snap, s)
        if len(opts_0) > 1:
            planned[s] = agent.choose_accalmie(make_obs(snap, s, agent), opts_0)
    if not planned:
        return
    if track:
        st.metrics.record_sim_window(len(planned))
    for s in seats_ord:
        ch = planned.get(s)
        if ch is not None and ch[0] == "INFILTRER_SABOTAGE":
            d_i = int(ch[3])
            st.def_loc[s][d_i] = ("SAC", 0, 0)
            st.return_to_bag((saboteur_card_code(s, d_i),))
            if track:
                st.metrics.saboteurs_infiltrated += 1
            _ops(st, 1, track=track)
    for s in seats_ord:
        ch = planned.get(s)
        if ch is None or ch[0] in ("PASSER", "INFILTRER_SABOTAGE"):
            continue
        # AUDIT [BUG-05 | BOGUE | MAJEUR] : après un conflit, le bot peut rechoisir INFILTRER_SABOTAGE, mais
        # aucune branche ci-dessous ne l'exécute : l'action est perdue en silence (15 fois en 14 parties sur
        # 400, y compris sur le Cœur étalon). Piste : ajouter la branche, ou retirer l'option de cur_opts si la
        # règle l'interdit au second choix.
        cur_opts = list_accalmie_options(st, s)
        if ch not in cur_opts:
            if len(cur_opts) <= 1:
                continue
            ch = agent.choose_accalmie(make_obs(st, s, agent), cur_opts)
            if track:
                st.metrics.record_pause(s, len(cur_opts))
        act = ch[0]
        if act == "POSER_PIEGE_R":
            dr, dp = int(ch[1]), int(ch[2])
            if track:
                if st.machines_on_cell(dr, dp):
                    st.metrics.traps_under_mach += 1
                if st.pieges[dr][dp - 1] >= 1:
                    st.metrics.traps_stacked += 1
                st.metrics.traps_laid += 1
            _pop_defender(st, dr, dp)
            _ops(st, 1, track=track)
            verb_pieger(st, dr, dp, track=track)
        elif act == "DEPLACER_PIEGE_R":
            sr, sp, dr, dp = int(ch[1]), int(ch[2]), int(ch[3]), int(ch[4])
            if track:
                if st.machines_on_cell(dr, dp):
                    st.metrics.traps_under_mach += 1
                if st.pieges[dr][dp - 1] >= 1:
                    st.metrics.traps_stacked += 1
                st.metrics.traps_laid += 1
            _pop_defender(st, dr, dp)
            st.pieges[sr][sp - 1] -= 1
            st.pieges[dr][dp - 1] += 1
            _ops(st, 2, track=track)
        elif act in ("ENRACINER_GARDIEN", "ENRACINER_NID"):
            sl_a, ra, pa = int(ch[1]), int(ch[2]), int(ch[3])
            _pop_defender(st, ra, pa)
            _ops(st, 1, track=track)
            verb_enraciner(st, sl_a, track=track)


def run_ultimate_accalmie_t7(
    st: CoreState, agent: CoreAgent, *, track: bool = True
) -> None:
    st.etape = 5
    seats_ord = st.cfg.ordered_seats()
    snap = st.clone()
    planned: dict[int, tuple[Any, ...]] = {}
    for s in seats_ord:
        opts_0 = list_ultimate_accalmie_options(snap, s)
        if len(opts_0) > 1:
            planned[s] = agent.choose_accalmie(make_obs(snap, s, agent), opts_0)
    if not planned:
        return
    if track:
        st.metrics.record_sim_window(len(planned))
    for s in seats_ord:
        ch = planned.get(s)
        if ch is None or ch[0] != "ENRACINER_T7":
            continue
        cur_opts = list_ultimate_accalmie_options(st, s)
        if ch not in cur_opts:
            if len(cur_opts) <= 1:
                continue
            ch = agent.choose_accalmie(make_obs(st, s, agent), cur_opts)
            if track:
                st.metrics.record_pause(s, len(cur_opts))
        if ch[0] == "ENRACINER_T7":
            sl_a, ra, pa = int(ch[1]), int(ch[2]), int(ch[3])
            _pop_defender(st, ra, pa)
            _ops(st, 1, track=track)
            verb_enraciner(st, sl_a, track=track)


# AUDIT [REF-01 | REFERENTIEL | MAJEUR] : boucle monolithique : la position dans le tour (vague, case, machine)
# n'est pas dans CoreState, donc clone() ne permet pas de bifurquer en cours d'Étape 2 ou 4. Piste : découper en
# phases reprenables (menace, pose, construction, assaut, accalmie, bilan) ; un pilote par phases écrit hors
# dépôt redonne 300 parties sur 300 à l'identique.
def play_game(
    st: CoreState, agent: CoreAgent, *, check_invariants: bool = True
) -> GameOver:
    cfg = st.cfg
    n = cfg.n_players
    seats_ord = cfg.ordered_seats()

    while True:
        st.etape = 1
        st.paravents_ouverts = False
        st.hand_card_public = [False] * n
        st.metrics.reset_chain()
        for s in seats_ord:
            while True:
                if st.announced_card[s] != CARD_NONE:
                    c = st.announced_card[s]
                    st.announced_card[s] = CARD_NONE
                    from_announced = True
                    boxed = 0
                else:
                    c, boxed = st.draw_from_bag()
                    from_announced = False
                _ops(st, boxed, track=True)
                if from_announced and 1 <= c <= 12:
                    r_m, mt_m = unpack_machine_card(c)
                    if st.is_ray_empty(r_m):
                        st.mach_boxed[r_m][mt_m] = True
                        _ops(st, 1, track=True)
                        continue
                if c == CARD_PATRON:
                    st.patron_ray = s
                    st.metrics.patron_draws += 1
                    _ops(st, 2, track=True)
                    continue
                if is_saboteur_card(c):
                    os_i, od_i = unpack_saboteur_card(c)
                    st.def_loc[os_i][od_i] = ("PARAVENT", 0, 0)
                st.hand_card[s] = c
                st.hand_card_public[s] = from_announced and c != CARD_NONE
                if c != CARD_NONE:
                    _ops(st, 1, track=True)
                break
        for s in range(n):
            c = st.hand_card[s]
            if c == CARD_NONE or is_saboteur_card(c) or c == CARD_TILE_G1:
                st.hand_d1[s] = st.hand_d2[s] = 0
            else:
                p_code = cfg.peuples[s]
                p_id = PEUPLE_TO_ID[p_code]
                # AUDIT [STAT-06 | STATISTIQUE | MAJEUR] : le dé est attaché au siège et non au jeton pioché :
                # dès qu'une tuile change l'ordre du sac, les mêmes dés tombent sur d'autres machines et
                # l'appariement se perd. Piste : indexer le tirage par (tour, jeton). Voir return_to_bag.
                st.hand_d1[s] = roll_d6(
                    cfg.exp_seed, cfg.rep_id, SRC_DICE, st.tour, p_id, 0
                )
                if p_code == "O":
                    st.hand_d2[s] = roll_d6(
                        cfg.exp_seed, cfg.rep_id, SRC_DICE, st.tour, p_id, 1
                    )
                    _ops(st, 2, track=True)
                else:
                    st.hand_d2[s] = 0
                    _ops(st, 1, track=True)

        st.etape = 2
        st._step2_cache_active = True
        st._step2_threat_cache.clear()
        silo_snap = st.clone() if agent.silo_wave_snapshot else None
        for is_w1 in (True, False):
            active = [
                s
                for s in seats_ord
                if any(st.def_loc[s][i][0] == "MAIN" for i in (0, 1))
            ]
            if active:
                if silo_snap is not None:
                    planned_w: dict[int, tuple[Any, ...]] = {}
                    for s in active:
                        sim_s = silo_snap.clone()
                        sim_s._step2_cache_active = st._step2_cache_active
                        sim_s._step2_threat_cache = st._step2_threat_cache
                        if not is_w1 and st.def_loc[s][0][0] != "MAIN":
                            sim_s.def_loc[s][0] = st.def_loc[s][0]
                        leg_b = list_legal_wave_targets(sim_s, s, is_wave1=is_w1)
                        if leg_b:
                            planned_w[s] = agent.choose_wave_target(
                                make_obs(sim_s, s, agent), leg_b, is_wave1=is_w1
                            )
                    for s in sorted(
                        active, key=lambda x: cfg.peuple_prio(cfg.peuples[x])
                    ):
                        real_leg = list_legal_wave_targets(st, s, is_wave1=is_w1)
                        if real_leg:
                            tgt = planned_w.get(s, real_leg[0])
                            if tgt not in real_leg:
                                tgt = agent.choose_wave_target(
                                    make_obs(st, s, agent), real_leg, is_wave1=is_w1
                                )
                            place_wave_pawn(
                                st, s, tgt, agent, is_wave1=is_w1, track=True
                            )
                else:
                    rem = list(active)
                    # AUDIT [FACT-04 | DUPLICATION | MAJEUR] : ordonnanceur de vague recopié dans bots/agents.py
                    # (simulate_turn_to_step5). Piste : extraire jouer_vague(st, agent, ...) et l'appeler des
                    # deux côtés.
                    for tick in (1, 2, 3):
                        if not rem:
                            break
                        ready: list[tuple[int, int, int, int]] = []
                        for s in rem:
                            # AUDIT [PERF-02 | PERFORMANCE | MAJEUR] : cet appel évalue toute la pose une
                            # première fois pour chaque siège, puis le choix recommence : plus du quart du temps
                            # de B2, pour une force égale à un ordre fixe (+1,81 contre +1,78 pt face à la pose
                            # simultanée). Piste : ordre fixe ou urgence en O(1) ; gain mesuré x1,38 sous
                            # CPython, x1,35 sous PyPy.
                            tk, urg = agent.seat_wave_priority(
                                make_obs(st, s, agent), is_wave1=is_w1
                            )
                            if tk <= tick or tick == 3:
                                ready.append(
                                    (
                                        tick,
                                        -round(urg * 1_000_000),
                                        cfg.peuple_prio(cfg.peuples[s]),
                                        s,
                                    )
                                )
                        ready.sort()
                        for _tk, _nu, _pr, s in ready:
                            real_leg = list_legal_wave_targets(st, s, is_wave1=is_w1)
                            if real_leg:
                                tgt = agent.choose_wave_target(
                                    make_obs(st, s, agent), real_leg, is_wave1=is_w1
                                )
                                place_wave_pawn(
                                    st, s, tgt, agent, is_wave1=is_w1, track=True
                                )
                            rem.remove(s)

            if (
                is_w1
                and not st.paravents_ouverts
                and any(
                    st.reve_total_occupants(rn_a) >= 1
                    for rn_a, _sl_a in _active_reves_with_effect(
                        st, "R4_A_L_ALERTE_PUBLIQUE"
                    )
                )
            ):
                close_silence_and_open_paravents(st, agent, track=True)
                if agent.silo_wave_snapshot:
                    silo_snap = st.clone()

        close_silence_and_open_paravents(st, agent, track=True)
        st._step2_cache_active = False
        st._step2_threat_cache.clear()
        if check_invariants:
            assert st.audit_invariants() == []

        run_step3_constructions(st, agent, track=True)
        if check_invariants:
            assert st.audit_invariants() == []

        run_step4_assaut(st, agent, track=True)
        if check_invariants:
            assert st.audit_invariants() == []

        st.etape = 5
        st.metrics.reset_chain()
        if all(st.col_flipped) or st.tour >= 7:
            if _active_reves_with_effect(st, "R6_B_ENCORE_UNE_MINUTE"):
                run_ultimate_accalmie_t7(st, agent, track=True)
            go = apply_final_repousse(st, cause=CAUSE_TOUR_7)
            if check_invariants:
                assert st.audit_invariants() == []
            return go

        run_accalmie(st, agent, track=True)

        g_rep, _r_rep, _n_rep = st.count_rooted_by_family()
        ev_ok = not st.temoin_eveil_couche and g_rep >= cfg.nb_animaux + 1
        som_ok = st.effective_sommeil_reves_count() >= cfg.nb_oniriques + 1
        if (ev_ok or som_ok) and not st.post_early_victory:
            cause = (
                CAUSE_SOMMEIL_AND_EVEIL
                if (ev_ok and som_ok)
                else (CAUSE_SOMMEIL_PATRON if som_ok else CAUSE_EVEIL_FORET)
            )
            if not cfg.continue_after_early_victory:
                go = apply_final_repousse(st, cause=cause)
                if check_invariants:
                    assert st.audit_invariants() == []
                return go
            snap = st.clone()
            ed_go = apply_final_repousse(snap, cause=cause)
            st.metrics.ed_snapshot = {
                "tour_fin": st.tour,
                "cause_fin": cause,
                "score_arbres": ed_go.score_arbres,
                "ratio_arbres": ed_go.ratio_arbres,
                "phys_ops": snap.metrics.phys_ops,
                "phys_ops_by_step": list(snap.metrics.phys_ops_by_step),
                "bga_pauses": snap.metrics.bga_pauses,
                "gardien_acts": snap.metrics.gardien_acts,
                "gardien_turns": snap.metrics.gardien_turns,
                "gardien_acts_by_trig": list(snap.metrics.gardien_acts_by_trig),
                "gardien_turns_by_trig": list(snap.metrics.gardien_turns_by_trig),
                "trees_by_ray": [sum(row) for row in snap.arbres],
                "tile_built_by_id": dict(snap.metrics.tile_built_by_id),
                "tile_acts_by_id": dict(snap.metrics.tile_acts_by_id),
                "slot_status": list(snap.slot_status),
            }
            st.post_early_victory = True

        # 5.3 Menage
        # AUDIT [BUG-02 | BOGUE | CRITIQUE] : le Ménage ne rend ni les pions « REVE », ni duel_on_reve, ni
        # tambour_reve : un Rêve oublié par l'Assaut garde ses occupants. Piste : les libérer ici et l'ajouter à
        # audit_invariants (TEST-01).
        for s in range(n):
            for d_i in (0, 1):
                loc = st.def_loc[s][d_i]
                if loc[0] == "FORET" or (
                    loc[0] == "FRONTIERE" and st.is_active_perchoir_slot(loc[1])
                ):
                    st.def_loc[s][d_i] = ("MAIN", 0, 0)
                    _ops(st, 1, track=True)
                elif loc[0] == "SOUCHE_TAPIR":
                    ch_t = resolve_tile_choice(
                        st,
                        agent,
                        s,
                        "G7",
                        WINDOW_GARDIEN,
                        (("GARDER_SOUCHE_TAPIR", d_i), ("RELEVER_SOUCHE_TAPIR", d_i)),
                        allow_pass=False,
                        track=True,
                    )
                    if ch_t is not None and ch_t[0] == "RELEVER_SOUCHE_TAPIR":
                        st.def_loc[s][d_i] = ("MAIN", 0, 0)
                        _ops(st, 1, track=True)
        if st.duel_pos is not None:
            st.duel_pos = None
            _ops(st, 1, track=True)
        if st.duel_bridged is not None:
            st.duel_bridged = None
            st.duel_bridged_slot = None
            _ops(st, 1, track=True)
        for r in range(n):
            for mt in (MACHINE_ABATTEUSE, MACHINE_BULLDOZER):
                if st.mach_trapped_anaconda[r][mt] > 0:
                    st.r_trap_reserve += st.mach_trapped_anaconda[r][mt]
                    _ops(st, st.mach_trapped_anaconda[r][mt], track=True)
                    st.mach_trapped_anaconda[r][mt] = 0
                    st.anaconda_host_slot[r][mt] = -1
        st.harpie_die = 0
        st.current_assaut_col = 0
        st.mach_activated_this_turn = [[False, False] for _ in range(n)]
        st.reve_resolved_this_turn.clear()
        if cfg.nb_animaux >= 1 and st.temoin_eveil_couche:
            _ops(st, 1, track=True)
        st.temoin_eveil_couche = False
        for ci in range(TRACK_LEN):
            if not st.col_flipped[ci]:
                st.col_flipped[ci] = True
                _ops(st, 1, track=True)
                break
        st.paravents_ouverts = False
        st.tour += 1
        if check_invariants:
            assert st.audit_invariants() == []
    # AUDIT [DEAD-01 | CODE-MORT | MINEUR] : ligne inatteignable (la boucle while True ne sort que par return).
    # Piste : supprimer.
    _ = resolve_tile_choice


@dataclass
class RandomCoreAgent:
    open_paravents: bool = False
    blind_all_paravents: bool = False
    silo_wave_snapshot: bool = False
    _salts: list[int] = field(default_factory=lambda: [0] * 6)

    def _pick(self, obs: PlayerObs, options: Sequence[Any]) -> Any:
        pid = PEUPLE_TO_ID[obs.cfg.peuples[obs.observer_seat]]
        self._salts[pid] = (self._salts[pid] + 1) & 0xFFFF
        idx = rand_below(
            len(options),
            obs.cfg.exp_seed,
            obs.cfg.rep_id,
            SRC_BOT_TIEBREAK,
            obs.tour,
            pid,
            self._salts[pid],
        )
        return options[idx]

    def seat_wave_priority(
        self, obs: PlayerObs, *, is_wave1: bool
    ) -> tuple[int, float]:
        _ = (obs, is_wave1)
        return (2, 0.5)

    def choose_wave_target(
        self, obs: PlayerObs, legal: tuple[tuple[Any, ...], ...], *, is_wave1: bool
    ) -> tuple[Any, ...]:
        _ = is_wave1
        return self._pick(obs, legal) if legal else ("PASSER_IMPASSE",)

    def choose_duel(self, obs: PlayerObs, r: int, p: int) -> bool:
        _ = (r, p)
        return bool(self._pick(obs, (False, True)))

    def choose_tambour(self, obs: PlayerObs, r_num: int) -> bool:
        _ = r_num
        return bool(self._pick(obs, (False, True)))

    def choose_construction_order(
        self, obs: PlayerObs, pairs: tuple[tuple[int, int], ...]
    ) -> tuple[int, int]:
        return self._pick(obs, pairs)

    def choose_gardien_bandeau(
        self, obs: PlayerObs, slot_idx: int, triggers: tuple[int, ...]
    ) -> int:
        _ = slot_idx
        return int(self._pick(obs, triggers))

    def choose_nid_parcel(
        self, obs: PlayerObs, slot_idx: int, cells: tuple[tuple[int, int], ...]
    ) -> tuple[int, int]:
        _ = slot_idx
        return self._pick(obs, cells)

    def choose_gardien_effect(
        self, obs: PlayerObs, tile_id: str, options: tuple[tuple[Any, ...], ...]
    ) -> tuple[Any, ...]:
        _ = tile_id
        return self._pick(obs, options)

    def choose_tile_effect(
        self,
        obs: PlayerObs,
        tile_id: str,
        window: str,
        options: tuple[tuple[Any, ...], ...],
    ) -> tuple[Any, ...]:
        _ = (tile_id, window)
        return self._pick(obs, options)

    def choose_oiseau_die(
        self, obs: PlayerObs, card: int, dice: tuple[int, int]
    ) -> int:
        _ = card
        return int(self._pick(obs, dice))

    def choose_saboteur_target(
        self, obs: PlayerObs, targets: tuple[tuple[int, int], ...]
    ) -> tuple[int, int]:
        return self._pick(obs, targets)

    def choose_eclosion_cell(
        self, obs: PlayerObs, m_num: int, cells: tuple[tuple[int, int], ...]
    ) -> tuple[int, int]:
        _ = m_num
        return self._pick(obs, cells)

    def choose_reve_etouffer(
        self, obs: PlayerObs, col_1_6: int, machines: tuple[tuple[int, int], ...]
    ) -> tuple[int, int]:
        _ = col_1_6
        return self._pick(obs, machines)

    def choose_patron_dismantle(
        self,
        obs: PlayerObs,
        ray: int,
        slots: tuple[int, ...],
    ) -> int:
        _ = ray
        return self._pick(obs, slots)

    def choose_accalmie(
        self, obs: PlayerObs, options: tuple[tuple[Any, ...], ...]
    ) -> tuple[Any, ...]:
        return self._pick(obs, options)
