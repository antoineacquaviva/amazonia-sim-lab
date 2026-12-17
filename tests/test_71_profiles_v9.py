"""Tests temoins deterministes des 74 profils candidats V9.4b, micro-regles, invariants, etancheite et symetrie."""

from __future__ import annotations

import json
import tempfile
from collections.abc import Callable, Mapping
from pathlib import Path
from typing import Any

from bots import (
    AttentiveCoreAgent,
    ExpertRolloutCoreAgent,
    make_agent,
    reconstruct_belief_state,
)
from engine import (
    ALL_394_ORIENTED_ASSISES,
    CARD_NONE,
    CARD_PATRON,
    CARD_TILE_G1,
    CARD_TILE_G8,
    CAUSE_SOMMEIL_PATRON,
    CAUSE_TOUR_7,
    G11_COPYABLE_EFFECTS,
    MACHINE_ABATTEUSE,
    MACHINE_BULLDOZER,
    STATUS_A_CONSTRUIRE,
    STATUS_ACTIVE,
    STATUS_REPOUSSE,
    SYNERGY_META,
    TRIG_ENTRAIDE,
    TRIG_FURTIVITE,
    TRIG_PARADE,
    WINDOW_GARDIEN,
    WINDOW_NID_ECLOSION,
    WINDOW_REVE_ETOUFFE,
    WINDOW_REVE_GLISSE,
    CoreConfig,
    CoreState,
    PlayerObs,
    RandomCoreAgent,
    TileContext,
    apply_final_repousse,
    build_candidate_catalog,
    check_and_trigger_mycelium_on_entry,
    close_silence_and_open_paravents,
    construct_single_slot,
    destination_avance,
    destination_recul,
    dispatch_tile_window,
    fire_trigger,
    list_legal_wave_targets,
    list_registered_effect_kinds,
    load_candidates_v9,
    machine_card_code,
    make_obs,
    play_game,
    query_continuous_defense_bonus,
    run_accalmie,
    run_step1_menace,
    run_step2_wave,
    run_step3_constructions,
    run_step4_assaut,
    run_step5_bilan_menage,
    run_ultimate_accalmie_t7,
    verb_avancer,
    verb_demonter,
    verb_enraciner,
    verb_glisser_saut,
    verb_pieger,
    verb_pondre,
    verb_reculer,
    verb_regenerer,
)
from scripts.build_studio_v9 import build_studio_payload

ROOT = Path(__file__).resolve().parent.parent


class _ScriptedAgent(AttentiveCoreAgent):
    """Agent deterministe parametrable pour les tests temoins des 74 profils."""

    def __init__(
        self,
        *,
        tile_picker: Callable[
            [PlayerObs, str, str, tuple[tuple[Any, ...], ...]], tuple[Any, ...]
        ]
        | None = None,
        wave_picker: Callable[
            [PlayerObs, tuple[tuple[Any, ...], ...], bool], tuple[Any, ...]
        ]
        | None = None,
        preferred_tags: tuple[str, ...] = (),
        accalmie_tags: tuple[str, ...] = (),
        accalmie_picker: Callable[[PlayerObs, tuple[tuple[Any, ...], ...]], tuple[Any, ...]]
        | None = None,
        duel_choice: bool | None = None,
        oiseau_die_choice: int | None = None,
        tambour_choice: bool | None = None,
    ) -> None:
        super().__init__()
        self._tile_picker = tile_picker
        self._wave_picker = wave_picker
        self._preferred_tags = preferred_tags
        self._accalmie_tags = accalmie_tags
        self._accalmie_picker = accalmie_picker
        self._duel_choice = duel_choice
        self._oiseau_die_choice = oiseau_die_choice
        self._tambour_choice = tambour_choice

    def choose_wave_target(
        self,
        obs: PlayerObs,
        legal: tuple[tuple[Any, ...], ...],
        *,
        is_wave1: bool,
    ) -> tuple[Any, ...]:
        if self._wave_picker is not None:
            return self._wave_picker(obs, legal, is_wave1)
        return super().choose_wave_target(obs, legal, is_wave1=is_wave1)

    def choose_tile_effect(
        self,
        obs: PlayerObs,
        tile_id: str,
        window: str,
        options: tuple[tuple[Any, ...], ...],
    ) -> tuple[Any, ...]:
        if self._tile_picker is not None:
            return self._tile_picker(obs, tile_id, window, options)
        for tag in self._preferred_tags:
            for opt in options:
                if opt[0] == tag:
                    return opt
        if len(options) >= 2 and options[0][0] == "PASSER" and "PASSER" not in self._preferred_tags:
            return options[1]
        return options[0] if options else ("PASSER",)

    def choose_accalmie(
        self, obs: PlayerObs, options: tuple[tuple[Any, ...], ...]
    ) -> tuple[Any, ...]:
        if self._accalmie_picker is not None:
            return self._accalmie_picker(obs, options)
        for tag in self._accalmie_tags:
            for opt in options:
                if opt[0] == tag:
                    return opt
        return options[0]

    def choose_duel(self, obs: PlayerObs, r: int, p: int) -> bool:
        if self._duel_choice is not None:
            return self._duel_choice
        return super().choose_duel(obs, r, p)

    def choose_oiseau_die(
        self, obs: PlayerObs, card: int, dice: tuple[int, int]
    ) -> int:
        if self._oiseau_die_choice is not None and self._oiseau_die_choice in dice:
            return self._oiseau_die_choice
        return super().choose_oiseau_die(obs, card, dice)

    def choose_tambour(self, obs: PlayerObs, r_num: int) -> bool:
        if self._tambour_choice is not None:
            return self._tambour_choice
        return super().choose_tambour(obs, r_num)


def _make_6p_state(
    overrides: Mapping[str, str],
    *,
    extra_tiles: tuple[str, ...] = (),
    difficulty: str = "NORMAL",
    exp_seed: int = 20261216,
    rep_id: int = 1,
    continue_after_early_victory: bool = False,
) -> CoreState:
    req = set(overrides) | set(extra_tiles)
    default_p: tuple[str, ...] = ("M", "R", "O", "H", "E", "I")
    peuples: tuple[str, ...] | None = None
    if req.issubset(CoreConfig(n_players=6, peuples=default_p).frontier_slots):
        peuples = default_p
    else:
        for a in ALL_394_ORIENTED_ASSISES:
            if a.n_players != 6:
                continue
            i_m = a.peuples.index("M")
            p_rot = a.peuples[i_m:] + a.peuples[:i_m]
            if req.issubset(CoreConfig(n_players=6, peuples=p_rot).frontier_slots):
                peuples = p_rot
                break
    assert peuples is not None, f"Aucune assise 6J ne contient {sorted(req)}"
    cfg = CoreConfig(
        n_players=6,
        peuples=peuples,
        exp_seed=exp_seed,
        rep_id=rep_id,
        difficulty=difficulty,
        etalon=True,
        continue_after_early_victory=continue_after_early_victory,
        custom_catalog=build_candidate_catalog(overrides),
    )
    return CoreState(cfg)


def _put_on_track(st: CoreState, r: int, mt: int, col: int) -> None:
    c = machine_card_code(r, mt)
    if c in st.bag:
        st.bag.remove(c)
    st.mach_col[r][mt] = col


def _put_in_hand(
    st: CoreState, seat: int, card: int, d1: int = 0, d2: int = 0
) -> None:
    if card in st.bag:
        st.bag.remove(card)
    st.hand_card[seat] = card
    st.hand_d1[seat] = d1
    st.hand_d2[seat] = d2


def _activate_gardien(st: CoreState, tid: str, trig_1_3: int) -> int:
    sl = st.slot_of_tile(tid)
    assert sl is not None
    g_num = int(tid[1:])
    st.slot_status[sl] = STATUS_ACTIVE
    if g_num not in st.gardiens_by_trig[trig_1_3 - 1]:
        st.gardiens_by_trig[trig_1_3 - 1].append(g_num)
    return sl


def _activate_reve(st: CoreState, tid: str, col_1_6: int) -> int:
    sl = st.slot_of_tile(tid)
    assert sl is not None
    r_num = int(tid[1:])
    st.slot_status[sl] = STATUS_ACTIVE
    st.reve_by_col[col_1_6 - 1] = r_num
    return sl


def _ctx(
    st: CoreState,
    *,
    window: str,
    slot_idx: int,
    tile_id: str,
    gouverneur_seat: int | None = None,
    **kwargs: Any,
) -> TileContext:
    gov_s = (
        gouverneur_seat
        if gouverneur_seat is not None
        else (st.cfg.seat_of(SYNERGY_META[tile_id][1]) or 0)
    )
    return TileContext(
        slot_idx=slot_idx,
        tile_id=tile_id,
        gouverneur_seat=gov_s,
        window=window,
        **kwargs,
    )


def _activate_nid(st: CoreState, tid: str, r: int, p: int) -> int:
    sl = st.slot_of_tile(tid)
    assert sl is not None
    assert r in st.cfg.frontier_rays(sl)
    m_num = int(tid[1:])
    st.slot_status[sl] = STATUS_ACTIVE
    st.nids[r][p - 1] = m_num
    return sl


def test_all_74_effect_keys_registered() -> None:
    data = load_candidates_v9()
    expected_keys = {
        str(p["effect_key"]) for t in data["tiles"] for p in t["profiles"]
    }
    assert len(expected_keys) == 74
    reg = set(list_registered_effect_kinds())
    assert {"NEUTRE", "ETALON"}.issubset(reg)
    assert expected_keys.issubset(reg)


def test_sealed_microrule_1_verb_glisser_saut_and_all_five_profiles() -> None:
    # 1) Direct verb_glisser_saut : saute une case occupee, puis saute par-dessus case 1 occupee -> REPOUSSE
    st = _make_6p_state({"G12": "C"}, extra_tiles=("R1", "R2", "R3"))
    sl_r1 = _activate_reve(st, "R1", 1)
    sl_r2 = _activate_reve(st, "R2", 3)
    sl_r3 = _activate_reve(st, "R3", 4)
    assert verb_glisser_saut(st, 3, 1)
    assert st.reve_col(3) == 2
    assert verb_glisser_saut(st, 3, 1)
    assert st.slot_status[sl_r3] == STATUS_REPOUSSE
    assert st.reve_col(3) is None
    assert st.slot_status[sl_r1] == STATUS_ACTIVE
    assert st.slot_status[sl_r2] == STATUS_ACTIVE
    assert st.audit_invariants() == []

    # 2) R7:C — Glissement avec saut apres Etouffement quand case 1 occupee
    st_r7c = _make_6p_state({"R7": "C"}, extra_tiles=("R1",))
    _activate_reve(st_r7c, "R1", 1)
    sl_r7 = _activate_reve(st_r7c, "R7", 2)
    st_r7c.def_loc[0][0] = ("REVE", 7, 0)
    st_r7c.def_loc[1][0] = ("REVE", 7, 0)
    _put_on_track(st_r7c, 0, MACHINE_ABATTEUSE, 2)
    run_step4_assaut(st_r7c, _ScriptedAgent())
    assert st_r7c.slot_status[sl_r7] == STATUS_REPOUSSE
    assert st_r7c.audit_invariants() == []

    # 3) G12:C — Activation Ibijau fait glisser avec saut -> REPOUSSE si case 1 occupee
    st_g12c = _make_6p_state({"G12": "C"}, extra_tiles=("R1", "R9"))
    _activate_gardien(st_g12c, "G12", TRIG_ENTRAIDE)
    _activate_reve(st_g12c, "R1", 1)
    sl_r9 = _activate_reve(st_g12c, "R9", 2)
    s_o12 = st_g12c.cfg.seat_of("O")
    s_e12 = st_g12c.cfg.seat_of("E")
    assert s_o12 is not None and s_e12 is not None
    fire_trigger(
        st_g12c,
        _ScriptedAgent(
            tile_picker=lambda _o, _t, _w, opts: next(
                o for o in opts if o == ("G12C_GLISSER_SAUT", 9)
            )
        ),
        TRIG_ENTRAIDE,
        target_ray=s_o12,
        involved_seats={s_o12, s_e12},
    )
    assert st_g12c.slot_status[sl_r9] == STATUS_REPOUSSE
    assert st_g12c.audit_invariants() == []

    # 4) R2:C — Double echo du Tambour saute par-dessus la case 1 occupee -> REPOUSSE
    st_r2c = _make_6p_state({"R2": "C"}, extra_tiles=("R1", "R4"))
    _activate_reve(st_r2c, "R1", 1)
    _activate_reve(st_r2c, "R2", 6)
    sl_r4 = _activate_reve(st_r2c, "R4", 2)
    s_hr2c = st_r2c.cfg.seat_of("H")
    assert s_hr2c is not None
    st_r2c.def_loc[s_hr2c][0] = ("REVE", 4, 0)
    st_r2c.tambour_reve = 4
    run_step4_assaut(st_r2c, _ScriptedAgent())
    assert st_r2c.slot_status[sl_r4] == STATUS_REPOUSSE
    assert st_r2c.audit_invariants() == []

    # 5) R10:A — Feux follets depense 1 ou 2 insectes pour glisser avec saut
    st_r10a = _make_6p_state({"R10": "A"}, extra_tiles=("R1",))
    _activate_reve(st_r10a, "R1", 1)
    sl_r10 = _activate_reve(st_r10a, "R10", 3)
    st_r10a.def_loc[4][0] = ("REVE", 10, 0)
    r0_10, _ = st_r10a.cfg.frontier_rays(sl_r10)
    verb_pondre(st_r10a, r0_10, 1, 2)
    # K=2 insects -> col 3 -> skips col 1 occupied -> REPOUSSE
    run_step4_assaut(
        st_r10a,
        _ScriptedAgent(
            tile_picker=lambda _o, _t, _w, opts: max(
                (o for o in opts if o[0] == "R10A_FEUX_FOLLETS"),
                key=lambda o: len(o[2]),
            )
        ),
    )
    assert st_r10a.slot_status[sl_r10] == STATUS_REPOUSSE
    assert st_r10a.essaim_reserve == 5 - sum(sum(row) for row in st_r10a.insectes)
    assert st_r10a.audit_invariants() == []

    # 6) M5:B — Mycelium des songes pose en case 2 saute R3 par-dessus case 1 occupee
    st_m5b = _make_6p_state({"M5": "B"}, extra_tiles=("R1", "R3"))
    r_m5 = st_m5b.cfg.frontier_rays(st_m5b.slot_of_tile("M5") or 0)[0]
    sl_m5 = _activate_nid(st_m5b, "M5", r_m5, 1)
    _activate_reve(st_m5b, "R1", 1)
    sl_r3b = _activate_reve(st_m5b, "R3", 2)
    dispatch_tile_window(
        st_m5b,
        _ScriptedAgent(
            tile_picker=lambda _o, _t, _w, opts: next(
                o for o in opts if o[0] == "M5B_MYCELIUM" and o[3] == 2
            )
        ),
        _ctx(st_m5b, window=WINDOW_NID_ECLOSION, slot_idx=sl_m5, tile_id="M5", nid_pos=(r_m5, 1)),
    )
    assert st_m5b.track_mycelium[1] == 1
    check_and_trigger_mycelium_on_entry(st_m5b, 3, 2)
    assert st_m5b.track_mycelium[1] == 0
    assert st_m5b.slot_status[sl_r3b] == STATUS_REPOUSSE
    assert st_m5b.audit_invariants() == []


def test_sealed_microrule_2_g1b_secret_draw_cloisonnement_and_ambush() -> None:
    st = _make_6p_state({"G1": "B"})
    sl_g1 = _activate_gardien(st, "G1", TRIG_PARADE)
    dispatch_tile_window(
        st,
        _ScriptedAgent(preferred_tags=("G1B_PLONGER",)),
        TileContext(
            window=WINDOW_GARDIEN,
            slot_idx=sl_g1,
            tile_id="G1",
            gouverneur_seat=0,
            trigger_code=TRIG_PARADE,
        ),
    )
    assert "G1" in st.tile_in_bag_cycle
    assert st.g1_last_bandeau == TRIG_PARADE
    assert 1 not in st.gardiens_by_trig[TRIG_PARADE - 1]
    assert st.audit_invariants() == []

    # En Etape 1, G1:B est piochee comme la pioche secrete sans de et sans repioche
    _put_in_hand(st, 2, CARD_TILE_G1, 0, 0)
    st.etape = 2
    st.paravents_ouverts = False

    # Cloisonnement PlayerObs : joueur 2 voit la mini-tuile, joueur 0 sait seulement qu'elle est en plongee
    obs_drawer = PlayerObs(st, observer_seat=2)
    obs_other = PlayerObs(st, observer_seat=0)
    assert obs_drawer.hand_of(2) == (CARD_TILE_G1, 0, 0)
    assert obs_other.hand_of(2) == (-1, 0, 0)
    assert "G1" in obs_other.tiles_in_bag_cycle()

    sim_b = reconstruct_belief_state(obs_other, sample_salt=19)
    assert sim_b.audit_invariants() == []

    # Engagement 4.A : M etouffe 1 jeton visant {2, 1, 3} et repose G1 Active (bandeau libre)
    _put_in_hand(st, 1, machine_card_code(1, MACHINE_ABATTEUSE), 4)
    run_step4_assaut(st, _ScriptedAgent(preferred_tags=("ETOUFFER", "RETOUR_G1_ACTIF")))
    assert "G1" not in st.tile_in_bag_cycle
    assert st.slot_status[sl_g1] == STATUS_ACTIVE
    assert 1 in st.gardiens_by_trig[TRIG_PARADE - 1]
    assert st.mach_col[1][MACHINE_ABATTEUSE] == 0
    assert st.audit_invariants() == []

    # Si le bandeau Parade est deja plein (2 Gardiens), G1 revient en Repousse (0 clic)
    st2 = _make_6p_state({"G1": "B"}, extra_tiles=("G2", "G3"))
    sl2 = _activate_gardien(st2, "G1", TRIG_PARADE)
    dispatch_tile_window(
        st2,
        _ScriptedAgent(preferred_tags=("G1B_PLONGER",)),
        TileContext(
            window=WINDOW_GARDIEN,
            slot_idx=sl2,
            tile_id="G1",
            gouverneur_seat=0,
            trigger_code=TRIG_PARADE,
        ),
    )
    _activate_gardien(st2, "G2", TRIG_PARADE)
    _activate_gardien(st2, "G3", TRIG_PARADE)
    _put_in_hand(st2, 0, CARD_TILE_G1, 0, 0)
    run_step4_assaut(st2, _ScriptedAgent(preferred_tags=("ETOUFFER", "RETOUR_G1_ACTIF")))
    assert st2.slot_status[sl2] == STATUS_REPOUSSE
    assert "G1" not in st2.tile_in_bag_cycle
    assert st2.audit_invariants() == []


def test_sealed_microrule_3_patron_immunity_g10b_and_g14c() -> None:
    # 1) G10:B (Matamata en foret) + G14:C (Teju sous Nid M1) sont immunises contre le Demontage du Patron
    st = _make_6p_state({"G10": "B", "G14": "C"}, extra_tiles=("M1",))
    s_r = st.cfg.seat_of("R")
    assert s_r is not None
    sl_g10 = _activate_gardien(st, "G10", TRIG_FURTIVITE)
    sl_g14 = _activate_gardien(st, "G14", TRIG_FURTIVITE)
    dispatch_tile_window(
        st,
        _ScriptedAgent(preferred_tags=("G10B_POSER_FORET",)),
        _ctx(st, window=WINDOW_GARDIEN, slot_idx=sl_g10, tile_id="G10"),
    )
    assert st.matamata_pos is not None
    mr, mp = st.matamata_pos
    assert 10 not in st.gardiens_by_trig[TRIG_FURTIVITE - 1]
    # Les machines sautent la parcelle Matamata
    assert not st.est_boisee_pour_machine(mr, mp)
    assert st.est_boisee(mr, mp)

    # Pose G14:C sous Nid actif M1
    r0_m1 = st.cfg.frontier_rays(st.slot_of_tile("M1") or 0)[0]
    sl_m1 = _activate_nid(st, "M1", r0_m1, 1)
    dispatch_tile_window(
        st,
        _ScriptedAgent(preferred_tags=("G14C_COUVER",)),
        _ctx(st, window=WINDOW_GARDIEN, slot_idx=sl_g14, tile_id="G14"),
    )
    assert st.teju_under_nid == 1
    assert 14 not in st.gardiens_by_trig[TRIG_FURTIVITE - 1]
    assert st.audit_invariants() == []

    # Sanction du Patron devant rayon de R : G10:B (en foret) et G14:C (sous Nid) sont tous deux immunises
    st_pat = st.clone()
    if CARD_PATRON in st_pat.bag:
        st_pat.bag.remove(CARD_PATRON)
    st_pat.patron_ray = s_r
    p_hit = 3 if (s_r, 3) != (mr, mp) else 4
    st_pat.pieges[s_r][p_hit - 1] = 0
    st_pat.r_trap_reserve = 2 - sum(sum(r) for r in st_pat.pieges)
    st_pat.insectes[s_r][p_hit - 1] = 0
    st_pat.essaim_reserve = 5 - sum(sum(r) for r in st_pat.insectes)
    st_pat.mach_pos[s_r][MACHINE_BULLDOZER] = p_hit
    _put_on_track(st_pat, s_r, MACHINE_BULLDOZER, 2)  # col=2 SUR_PLACE -> Percee garantie
    run_step4_assaut(st_pat, _ScriptedAgent())
    assert st_pat.metrics.patron_sanctions == 1
    assert st_pat.metrics.patron_dismantles == 0
    assert st_pat.matamata_pos == (mr, mp)
    assert st_pat.teju_under_nid == 1
    assert st_pat.slot_status[sl_g10] == STATUS_ACTIVE
    assert st_pat.slot_status[sl_g14] == STATUS_ACTIVE
    assert st_pat.audit_invariants() == []

    # Accalmie enracine G10:B normalement (mais Teju sous Nid ne s'enracine pas separement)
    st_acc = st.clone()
    st_acc.def_loc[s_r][0] = ("FORET", mr, mp)
    st_acc.etape = 5

    def _pick_g10_not_g14(
        _o: PlayerObs, opts: tuple[tuple[Any, ...], ...]
    ) -> tuple[Any, ...]:
        assert not any(
            o[0] == "ENRACINER_GARDIEN" and int(o[1]) == sl_g14 for o in opts
        )
        return next(
            (o for o in opts if o[0] == "ENRACINER_GARDIEN" and int(o[1]) == sl_g10),
            ("PASSER",),
        )

    run_accalmie(st_acc, _ScriptedAgent(accalmie_picker=_pick_g10_not_g14))
    assert st_acc.slot_status[sl_g10] == STATUS_REPOUSSE
    assert st_acc.matamata_pos is None
    assert st_acc.audit_invariants() == []

    # G14:C partage l'enracinement de son Nid hote M1
    st_root_m1 = st.clone()
    verb_enraciner(st_root_m1, sl_m1)
    assert st_root_m1.slot_status[sl_m1] == STATUS_REPOUSSE
    assert st_root_m1.slot_status[sl_g14] == STATUS_REPOUSSE
    assert st_root_m1.teju_under_nid == 0

    # G14:C partage le demontage de son Nid hote M1
    st_dem_m1 = st.clone()
    verb_demonter(st_dem_m1, sl_m1)
    assert st_dem_m1.slot_status[sl_m1] == STATUS_A_CONSTRUIRE
    assert st_dem_m1.slot_status[sl_g14] == STATUS_A_CONSTRUIRE
    assert st_dem_m1.teju_under_nid == 0

    # G10:B est demontee automatiquement si toute autre parcelle boisee de son rayon est videe
    st_solo_mat = _make_6p_state({"G10": "B"})
    sl10 = _activate_gardien(st_solo_mat, "G10", TRIG_FURTIVITE)
    r_m, _ = st_solo_mat.cfg.frontier_rays(sl10)
    for mt_i in (MACHINE_ABATTEUSE, MACHINE_BULLDOZER):
        if st_solo_mat.mach_pos[r_m][mt_i] == 1:
            st_solo_mat.mach_pos[r_m][mt_i] = 2
    dispatch_tile_window(
        st_solo_mat,
        _ScriptedAgent(
            tile_picker=lambda _o, _t, _w, opts: next(
                o
                for o in opts
                if o[0] == "G10B_POSER_FORET" and int(o[2]) == r_m and int(o[3]) == 1
            )
        ),
        _ctx(st_solo_mat, window=WINDOW_GARDIEN, slot_idx=sl10, tile_id="G10"),
    )
    assert st_solo_mat.matamata_pos == (r_m, 1)
    for pi in range(st_solo_mat.cfg.p_max):
        st_solo_mat.arbres[r_m][pi] = 1 if pi in (0, 1) else 0
        st_solo_mat.souches[r_m][pi] = 0
        st_solo_mat.pieges[r_m][pi] = 0
        st_solo_mat.insectes[r_m][pi] = 0
        st_solo_mat.nids[r_m][pi] = 0
    st_solo_mat.r_trap_reserve = 2 - sum(sum(r) for r in st_solo_mat.pieges)
    st_solo_mat.essaim_reserve = 5 - sum(sum(r) for r in st_solo_mat.insectes)
    st_solo_mat.mach_pos[r_m][MACHINE_ABATTEUSE] = 2
    st_solo_mat.mach_pos[r_m][MACHINE_BULLDOZER] = 2
    st_solo_mat.mach_alt[r_m] = [0, 0]
    st_solo_mat.alt_reserve = 3 - sum(sum(r) for r in st_solo_mat.mach_alt)
    _put_on_track(st_solo_mat, r_m, MACHINE_ABATTEUSE, 2)  # col=2 SUR_PLACE -> rase (r_m, 2)
    run_step4_assaut(st_solo_mat, _ScriptedAgent())
    assert st_solo_mat.matamata_pos is None
    assert st_solo_mat.slot_status[sl10] == STATUS_A_CONSTRUIRE
    assert st_solo_mat.audit_invariants() == []


def test_lot1_profiles_g1a_to_g6b() -> None:
    # G1:A Dette de sang : persiste au menage, convertit 1re percee sur frontiere G1 en Parade 0 insecte
    st1 = _make_6p_state({"G1": "A"})
    sl1 = _activate_gardien(st1, "G1", TRIG_PARADE)
    dispatch_tile_window(
        st1,
        _ScriptedAgent(preferred_tags=("G1A_ARME_DUEL",)),
        TileContext(window=WINDOW_GARDIEN, slot_idx=sl1, tile_id="G1", gouverneur_seat=0),
    )
    assert st1.duel_guard_slot == sl1
    st1.def_loc[0][0] = ("FORET", 0, 3)
    st1.mach_pos[0][MACHINE_BULLDOZER] = 3
    _put_on_track(st1, 0, MACHINE_BULLDOZER, 2)  # col=2 SUR_PLACE sur parcelle 3
    # S'assurer qu'il n'y a pas d'autre piege et que F=1 < Seuil -> G1:A convertit en Parade sans declencher fire_trigger
    st1.pieges[0][2] = 0
    ins_before = st1.essaim_reserve
    acts_before = st1.metrics.gardien_acts
    st1.etape = 4
    run_step4_assaut(st1, _ScriptedAgent())
    assert st1.duel_guard_slot is None
    assert st1.metrics.parades_count == 1
    assert st1.metrics.percees_count == 0
    assert st1.essaim_reserve == ins_before
    assert st1.metrics.gardien_acts == acts_before
    assert st1.audit_invariants() == []

    # G2:A Machoire (capturer + liberation au demontage) & G2:B (traine jusqu'au piege)
    st2a = _make_6p_state({"G2": "A"})
    sl2a = _activate_gardien(st2a, "G2", TRIG_FURTIVITE)
    _put_on_track(st2a, 1, MACHINE_ABATTEUSE, 5)
    dispatch_tile_window(
        st2a,
        _ScriptedAgent(preferred_tags=("G2A_CAPTURER",)),
        _ctx(
            st2a,
            window=WINDOW_GARDIEN,
            slot_idx=sl2a,
            tile_id="G2",
            trigger_machine=(1, MACHINE_ABATTEUSE),
        ),
    )
    assert st2a.caiman_prisoner_by_slot.get(sl2a) == (1, MACHINE_ABATTEUSE)
    assert st2a.mach_col[1][MACHINE_ABATTEUSE] == 0
    verb_demonter(st2a, sl2a)
    assert st2a.caiman_prisoner_by_slot.get(sl2a) is None
    assert st2a.audit_invariants() == []

    st2b = _make_6p_state({"G2": "B"})
    sl2b = _activate_gardien(st2b, "G2", TRIG_FURTIVITE)
    st2b.mach_pos[1][MACHINE_ABATTEUSE] = 4
    verb_pieger(st2b, 1, 2)
    dispatch_tile_window(
        st2b,
        _ScriptedAgent(preferred_tags=("G2B_TRAINE",)),
        _ctx(
            st2b,
            window=WINDOW_GARDIEN,
            slot_idx=sl2b,
            tile_id="G2",
            trigger_machine=(1, MACHINE_ABATTEUSE),
        ),
    )
    assert st2b.mach_pos[1][MACHINE_ABATTEUSE] == 2
    assert st2b.audit_invariants() == []

    # G3:A Voltige (avec Duel), G3:B Duel en pont (+1 defense continu), G3:C Rebond 1 coup
    st3 = _make_6p_state({"G3": "A", "G1": "A"})
    sl3a = _activate_gardien(st3, "G3", TRIG_PARADE)
    st3.def_loc[0][0] = ("FORET", 0, 2)
    st3.duel_pos = (0, 2)
    dispatch_tile_window(
        st3,
        _ScriptedAgent(
            tile_picker=lambda _o, _t, _w, opts: next(
                o for o in opts if o[0] == "G3A_VOLTIGER" and int(o[5]) != 0
            )
        ),
        _ctx(st3, window=WINDOW_GARDIEN, slot_idx=sl3a, tile_id="G3"),
    )
    new_loc = st3.def_loc[0][0]
    assert new_loc[0] == "FORET" and int(new_loc[1]) != 0
    assert st3.duel_pos == (int(new_loc[1]), int(new_loc[2]))
    assert st3.audit_invariants() == []

    st3b = _make_6p_state({"G3": "B"})
    sl3b = _activate_gardien(st3b, "G3", TRIG_PARADE)
    ra, rb = st3b.cfg.frontier_rays(sl3b)
    dispatch_tile_window(
        st3b,
        _ScriptedAgent(preferred_tags=("G3B_DUEL_PONT",)),
        _ctx(st3b, window=WINDOW_GARDIEN, slot_idx=sl3b, tile_id="G3"),
    )
    assert st3b.duel_bridged is not None
    bp = st3b.duel_bridged[2]
    assert query_continuous_defense_bonus(st3b, ra, bp) == 1
    assert query_continuous_defense_bonus(st3b, rb, bp) == 1
    verb_demonter(st3b, sl3b)
    assert st3b.duel_bridged is None
    assert st3b.audit_invariants() == []

    st3c = _make_6p_state({"G3": "C", "G2": "B"})
    sl3c = _activate_gardien(st3c, "G3", TRIG_PARADE)
    _activate_gardien(st3c, "G2", TRIG_FURTIVITE)
    r_r3c = st3c.cfg.seat_of("R")
    assert r_r3c is not None
    st3c.mach_pos[r_r3c][MACHINE_ABATTEUSE] = 4
    verb_pieger(st3c, r_r3c, 2)
    dispatch_tile_window(
        st3c,
        _ScriptedAgent(
            tile_picker=lambda _o, _t, _w, opts: next(
                o for o in opts if o[0] == "G3C_REBONDIR" and o[2] == "G2"
            )
            if any(o[0] == "G3C_REBONDIR" for o in opts)
            else opts[0]
        ),
        _ctx(st3c, window=WINDOW_GARDIEN, slot_idx=sl3c, tile_id="G3"),
    )
    assert st3c.mach_pos[r_r3c][MACHINE_ABATTEUSE] == 2
    assert st3c.audit_invariants() == []

    # G4:A Serre du second de (y compris sur double), G4:B abattre arbre -> etouffer, G4:C pique
    st4a = _make_6p_state({"G4": "A"})
    sl4a = _activate_gardien(st4a, "G4", TRIG_ENTRAIDE)
    s_o4a = st4a.cfg.seat_of("O")
    assert s_o4a is not None
    _put_in_hand(st4a, s_o4a, machine_card_code(s_o4a, MACHINE_BULLDOZER), 3, 3)
    close_silence_and_open_paravents(st4a, _ScriptedAgent())
    assert st4a.harpie_die == 3
    _put_on_track(st4a, 0, MACHINE_BULLDOZER, 5)
    st4a.current_assaut_col = 4
    dispatch_tile_window(
        st4a,
        _ScriptedAgent(preferred_tags=("G4A_DEPLACER",)),
        _ctx(st4a, window=WINDOW_GARDIEN, slot_idx=sl4a, tile_id="G4"),
    )
    # 3 < current_assaut_col=4 -> etouffe aussitot et harpie_die remis a 0
    assert st4a.harpie_die == 0
    assert st4a.mach_col[0][MACHINE_BULLDOZER] == 0
    assert st4a.audit_invariants() == []

    st4b = _make_6p_state({"G4": "B"})
    sl4b = _activate_gardien(st4b, "G4", TRIG_ENTRAIDE)
    r4b_0, _ = st4b.cfg.frontier_rays(sl4b)
    _put_on_track(st4b, r4b_0, MACHINE_ABATTEUSE, 5)
    tot_trees_before = st4b.total_arbres()
    souches_before = sum(sum(row) for row in st4b.souches)
    dispatch_tile_window(
        st4b,
        _ScriptedAgent(preferred_tags=("G4B_COUCHER_ETOUFFER",)),
        _ctx(st4b, window=WINDOW_GARDIEN, slot_idx=sl4b, tile_id="G4"),
    )
    assert st4b.mach_col[r4b_0][MACHINE_ABATTEUSE] == 0
    assert st4b.total_arbres() == tot_trees_before - 1
    assert sum(sum(row) for row in st4b.souches) == souches_before + 1
    assert st4b.audit_invariants() == []

    st4c = _make_6p_state({"G4": "C"})
    sl4c = _activate_gardien(st4c, "G4", TRIG_ENTRAIDE)
    s_o4c = st4c.cfg.seat_of("O")
    assert s_o4c is not None
    dispatch_tile_window(
        st4c,
        _ScriptedAgent(preferred_tags=("G4C_PIQUER",)),
        _ctx(st4c, window=WINDOW_GARDIEN, slot_idx=sl4c, tile_id="G4"),
    )
    assert any(st4c.def_loc[s_o4c][d][0] == "FORET" for d in (0, 1))
    assert st4c.audit_invariants() == []

    # G5:A Le Perchoir (Step 2 frontiere ouverte, conservee Step 3, plongee en foret), G5:B pieger sans Accalmie
    st5a = _make_6p_state({"G5": "A"})
    sl5a = _activate_gardien(st5a, "G5", TRIG_FURTIVITE)
    assert st5a.is_active_perchoir_slot(sl5a)
    st5a.def_loc[1][0] = ("FRONTIERE", sl5a, 0)
    run_step3_constructions(st5a, _ScriptedAgent())
    assert st5a.def_loc[1][0] == ("FRONTIERE", sl5a, 0)
    dispatch_tile_window(
        st5a,
        _ScriptedAgent(preferred_tags=("G5A_PLONGER",)),
        _ctx(st5a, window=WINDOW_GARDIEN, slot_idx=sl5a, tile_id="G5"),
    )
    assert st5a.def_loc[1][0][0] == "FORET"
    assert st5a.audit_invariants() == []

    st5b = _make_6p_state({"G5": "B"})
    sl5b = _activate_gardien(st5b, "G5", TRIG_FURTIVITE)
    st5b.def_loc[0][0] = ("FORET", 0, 2)
    r_tr_before = st5b.r_trap_reserve
    dispatch_tile_window(
        st5b,
        _ScriptedAgent(preferred_tags=("G5B_PIEGER",)),
        _ctx(st5b, window=WINDOW_GARDIEN, slot_idx=sl5b, tile_id="G5"),
    )
    assert st5b.def_loc[0][0] == ("MAIN", 0, 0)
    assert st5b.r_trap_reserve + sum(sum(r) for r in st5b.pieges) == 2
    assert r_tr_before >= st5b.r_trap_reserve
    assert st5b.audit_invariants() == []

    # G6:A Menace annoncee (cloisonnement : public id, de cache), G6:B detourner +-1
    st6a = _make_6p_state({"G6": "A"})
    sl6a = _activate_gardien(st6a, "G6", TRIG_ENTRAIDE)
    dispatch_tile_window(
        st6a,
        _ScriptedAgent(
            tile_picker=lambda _o, _t, _w, opts: next(
                o for o in opts if o[0] == "G6A_ANNONCER" and int(o[1]) == 0
            )
        ),
        _ctx(st6a, window=WINDOW_GARDIEN, slot_idx=sl6a, tile_id="G6"),
    )
    ann_c = st6a.announced_card[0]
    assert ann_c != 0
    obs6 = PlayerObs(st6a, observer_seat=2)
    assert obs6.announced_card(0) == ann_c
    # Prochaine Etape 1 simulee : hand_card_public = True mais le de reste cache a autrui
    st6a.hand_card[0] = ann_c
    st6a.announced_card[0] = 0
    st6a.hand_card_public[0] = True
    st6a.hand_d1[0] = 4
    obs6_b = PlayerObs(st6a, observer_seat=2)
    assert obs6_b.hand_of(0) == (ann_c, 0, 0)
    assert st6a.audit_invariants() == []

    st6b = _make_6p_state({"G6": "B"})
    sl6b = _activate_gardien(st6b, "G6", TRIG_ENTRAIDE)
    _put_on_track(st6b, 0, MACHINE_ABATTEUSE, 3)
    st6b.current_assaut_col = 2
    dispatch_tile_window(
        st6b,
        _ScriptedAgent(
            tile_picker=lambda _o, _t, _w, opts: next(
                o for o in opts if o[0] == "G6B_DETOURNER" and int(o[3]) == 4
            )
        ),
        _ctx(st6b, window=WINDOW_GARDIEN, slot_idx=sl6b, tile_id="G6"),
    )
    assert st6b.mach_col[0][MACHINE_ABATTEUSE] == 4
    assert st6b.audit_invariants() == []


def test_lot2_profiles_g7a_to_r8b() -> None:
    # G7:A Jardinier des cendres (+arbres finaux si ACTIVE/REPOUSSE, perdus si demonte)
    st7a = _make_6p_state({"G7": "A"})
    sl7a = _activate_gardien(st7a, "G7", TRIG_PARADE)
    r7a_0, _ = st7a.cfg.frontier_rays(sl7a)
    st7a.arbres[r7a_0][1] = 1
    st7a.souches[r7a_0][1] = 1
    dispatch_tile_window(
        st7a,
        _ScriptedAgent(
            tile_picker=lambda _o, _t, _w, opts: next(
                o for o in opts if o[0] == "G7A_PRELEVER_SOUCHE"
            )
        ),
        _ctx(st7a, window=WINDOW_GARDIEN, slot_idx=sl7a, tile_id="G7"),
    )
    assert st7a.tapir_stumps_by_slot[sl7a] == 1
    assert st7a.active_or_rooted_tapir_stumps() == 1
    trees_no_tapir = st7a.total_arbres()
    go7a = apply_final_repousse(st7a.clone())
    assert go7a.score_arbres >= trees_no_tapir + 1
    verb_demonter(st7a, sl7a)
    assert st7a.tapir_stumps_by_slot[sl7a] == 0
    assert st7a.audit_invariants() == []

    # G7:B Couche sur la souche : protege la souche contre Bulldozer, conserve ou releve, et reveille sur regeneration
    st7b = _make_6p_state({"G7": "B"})
    sl7b = _activate_gardien(st7b, "G7", TRIG_PARADE)
    r7b_0, _ = st7b.cfg.frontier_rays(sl7b)
    st7b.arbres[r7b_0][1] = 1
    st7b.souches[r7b_0][1] = 1
    dispatch_tile_window(
        st7b,
        _ScriptedAgent(preferred_tags=("G7B_COUCHER_SOUCHE",)),
        _ctx(st7b, window=WINDOW_GARDIEN, slot_idx=sl7b, tile_id="G7"),
    )
    assert st7b.protected_souches_count(r7b_0, 2) == 1
    # Bulldozer frappe (r7b_0, 2) -> la souche protegee survit !
    st7b.mach_pos[r7b_0][MACHINE_BULLDOZER] = 2
    _put_on_track(st7b, r7b_0, MACHINE_BULLDOZER, 2)  # col=2 SUR_PLACE sur (r7b_0, 2)
    st7b.pieges[r7b_0][1] = 0
    st7b.r_trap_reserve = 2 - sum(sum(r) for r in st7b.pieges)
    run_step4_assaut(st7b, _ScriptedAgent())
    assert st7b.arbres[r7b_0][1] == 0 and st7b.souches[r7b_0][1] == 1
    assert verb_regenerer(st7b, r7b_0, 2, 1) == 1
    assert st7b.protected_souches_count(r7b_0, 2) == 0
    assert st7b.audit_invariants() == []

    # G7:C Le Sentier des reves (glisse 1 Reve sans defenseur)
    st7c = _make_6p_state({"G7": "C"}, extra_tiles=("R3",))
    sl7c = _activate_gardien(st7c, "G7", TRIG_PARADE)
    _activate_reve(st7c, "R3", 4)
    dispatch_tile_window(
        st7c,
        _ScriptedAgent(preferred_tags=("G7C_GLISSER_REVE",)),
        _ctx(st7c, window=WINDOW_GARDIEN, slot_idx=sl7c, tile_id="G7"),
    )
    assert st7c.reve_col(3) == 3
    assert st7c.audit_invariants() == []

    # R3:A Elle fait face (+defense avant mach sur sa case, Duel M pose et rendu a la cloture) + R3:B charge apres songe
    str3a = _make_6p_state({"R3": "A"})
    _activate_reve(str3a, "R3", 1)
    str3a.def_loc[0][0] = ("REVE", 3, 0)
    str3a.duel_on_reve = 3
    _put_on_track(str3a, 2, MACHINE_ABATTEUSE, 1)
    str3a.mach_pos[2][MACHINE_ABATTEUSE] = 2
    str3a.arbres[2][1] = 2
    run_step4_assaut(str3a, _ScriptedAgent())
    # Apres machines + R3:A glisse depuis case 1 -> REPOUSSE, duel rendu
    assert str3a.duel_on_reve == 0
    assert not str3a.has_duel_deployed()
    assert str3a.audit_invariants() == []

    str3b = _make_6p_state({"R3": "B"})
    sl_r3b = _activate_reve(str3b, "R3", 2)
    str3b.def_loc[0][0] = ("REVE", 3, 0)
    run_step4_assaut(str3b, _ScriptedAgent(duel_choice=True))
    assert str3b.def_loc[0][0][0] == "FORET"
    assert int(str3b.def_loc[0][0][1]) in str3b.cfg.frontier_rays(sl_r3b)
    assert str3b.duel_pos == (int(str3b.def_loc[0][0][1]), int(str3b.def_loc[0][0][2]))
    assert str3b.audit_invariants() == []

    # G8:A La Force en trop (exces parade et origin origin defenders sur furtivite) & G8:B Le Faux jeton
    st8a = _make_6p_state({"G8": "A"})
    sl8a = _activate_gardien(st8a, "G8", TRIG_PARADE)
    dispatch_tile_window(
        st8a,
        _ScriptedAgent(),
        _ctx(
            st8a,
            window=WINDOW_GARDIEN,
            slot_idx=sl8a,
            tile_id="G8",
            trigger_code=TRIG_PARADE,
            trigger_machine=(0, MACHINE_BULLDOZER),
            parade_excess=2,
        ),
    )
    assert st8a.mach_alt[0][MACHINE_BULLDOZER] == 2
    assert st8a.alt_reserve == 0
    assert st8a.audit_invariants() == []

    st8b = _make_6p_state({"G8": "B"})
    sl8b = _activate_gardien(st8b, "G8", TRIG_PARADE)
    s_o8b = st8b.cfg.seat_of("O")
    assert s_o8b is not None
    dispatch_tile_window(
        st8b,
        _ScriptedAgent(preferred_tags=("G8B_PLONGER",)),
        _ctx(st8b, window=WINDOW_GARDIEN, slot_idx=sl8b, tile_id="G8"),
    )
    assert "G8" in st8b.tile_in_bag_cycle
    _put_in_hand(st8b, s_o8b, CARD_TILE_G8, 2, 5)
    close_silence_and_open_paravents(st8b, _ScriptedAgent(oiseau_die_choice=2))
    assert st8b.hand_d1[s_o8b] == 2
    run_step4_assaut(st8b, _ScriptedAgent(preferred_tags=("ALTERER",)))
    assert "G8" not in st8b.tile_in_bag_cycle
    assert st8b.slot_status[sl8b] == STATUS_ACTIVE
    assert st8b.boto_track_col == 0
    assert st8b.alt_reserve == 1
    assert st8b.audit_invariants() == []

    # R7:A La Foret a l'envers (recul vers bordure + Furtivite apres activation) & R7:B Colliers d'empreintes
    str7a = _make_6p_state({"R7": "A"})
    _activate_reve(str7a, "R7", 3)
    _put_on_track(str7a, 0, MACHINE_BULLDOZER, 3)  # col=3 AU_LOIN -> recule 2 pas (4->2)
    str7a.mach_pos[0][MACHINE_BULLDOZER] = 4
    str7a.arbres[0][1] = 2
    str7a.pieges[0] = [0] * 5
    str7a.r_trap_reserve = 2 - sum(sum(r) for r in str7a.pieges)
    run_step4_assaut(str7a, _ScriptedAgent())
    assert str7a.mach_pos[0][MACHINE_BULLDOZER] == 2
    assert str7a.audit_invariants() == []

    str7b = _make_6p_state({"R7": "B"})
    _activate_reve(str7b, "R7", 3)
    s_e7b = str7b.cfg.seat_of("E")
    assert s_e7b is not None
    str7b.def_loc[0][0] = ("REVE", 7, 0)
    str7b.mach_pos[s_e7b][MACHINE_ABATTEUSE] = 4  # Alteree au setup
    run_step4_assaut(str7b, _ScriptedAgent())
    assert str7b.mach_pos[s_e7b][MACHINE_ABATTEUSE] == 3
    assert str7b.mach_alt[s_e7b][MACHINE_ABATTEUSE] == 1
    assert str7b.audit_invariants() == []

    # G9:A Etreinte lente + conservation Pieges == 2 + G9:B Serpent sous le songe
    st9a = _make_6p_state({"G9": "A"})
    sl9a = _activate_gardien(st9a, "G9", TRIG_FURTIVITE)
    _put_in_hand(st9a, 0, machine_card_code(0, MACHINE_BULLDOZER), 4)
    st9a.etape = 3
    st9a.paravents_ouverts = True
    dispatch_tile_window(
        st9a,
        _ScriptedAgent(preferred_tags=("G9A_ETREINDRE",)),
        _ctx(st9a, window=WINDOW_GARDIEN, slot_idx=sl9a, tile_id="G9"),
    )
    assert st9a.mach_col[0][MACHINE_BULLDOZER] == 4
    assert st9a.mach_trapped_anaconda[0][MACHINE_BULLDOZER] == 1
    assert st9a.r_trap_reserve == 0
    assert st9a.audit_invariants() == []
    # En 4.B, ce jeton ne s'active pas
    pos_before = st9a.mach_pos[0][MACHINE_BULLDOZER]
    run_step4_assaut(st9a, _ScriptedAgent())
    assert st9a.mach_pos[0][MACHINE_BULLDOZER] == pos_before
    # Si G9 quitte la piste en cours de route ou au menage, le piege retourne en reserve
    verb_demonter(st9a, sl9a)
    assert st9a.r_trap_reserve == 1
    assert st9a.mach_trapped_anaconda[0][MACHINE_BULLDOZER] == 0
    assert st9a.audit_invariants() == []

    st9b = _make_6p_state({"G9": "B"}, extra_tiles=("R4",))
    sl9b = _activate_gardien(st9b, "G9", TRIG_FURTIVITE)
    _activate_reve(st9b, "R4", 3)
    dispatch_tile_window(
        st9b,
        _ScriptedAgent(preferred_tags=("G9B_PIEGE_REVE",)),
        _ctx(st9b, window=WINDOW_GARDIEN, slot_idx=sl9b, tile_id="G9"),
    )
    assert st9b.reve_trap_defs[4] == 1
    assert st9b.r_trap_reserve == 0
    assert st9b.reve_total_occupants(4) == 1
    run_step4_assaut(st9b, _ScriptedAgent())
    # R4 avec 1 Piege R4 glisse puis cloture rendant le Piege en reserve
    assert st9b.reve_trap_defs[4] == 0
    assert st9b.r_trap_reserve == 1
    assert st9b.audit_invariants() == []

    # R4:A L'Alerte publique (ouvre paravents des vague 1) & R4:B La Chaine humaine (bloque machine)
    str4a = _make_6p_state({"R4": "A"})
    _activate_reve(str4a, "R4", 2)
    str4a.def_loc[3][0] = ("REVE", 4, 0)
    assert any(
        rn > 0
        and str4a.effective_reve_effect(rn) == "R4_A_L_ALERTE_PUBLIQUE"
        and str4a.reve_total_occupants(rn) >= 1
        for rn in str4a.reve_by_col
    )
    close_silence_and_open_paravents(str4a, _ScriptedAgent())
    assert str4a.paravents_ouverts

    str4b = _make_6p_state({"R4": "B"})
    sl_r4b = _activate_reve(str4b, "R4", 4)
    r4_0, _ = str4b.cfg.frontier_rays(sl_r4b)
    str4b.mach_pos[r4_0][MACHINE_BULLDOZER] = 1
    _put_on_track(str4b, r4_0, MACHINE_BULLDOZER, 1)  # col=1 AU_LOIN = 2 pas
    str4b.def_loc[0][0] = ("FORET", r4_0, 2)  # bloque entree sur parcelle 2
    str4b.def_loc[0][1] = ("FORET", r4_0, 1)
    str4b.arbres[r4_0][0] = 2
    str4b.pieges[r4_0][0] = 0
    str4b.r_trap_reserve = 2 - sum(sum(r) for r in str4b.pieges)
    run_step4_assaut(str4b, _ScriptedAgent())
    assert str4b.mach_pos[r4_0][MACHINE_BULLDOZER] == 1
    assert str4b.audit_invariants() == []

    # G10:A Anneau sous les feuilles (annule attaque apres Pas 2, entoure machine, retourne jeton au sac, conserve alt == 3)
    st10a = _make_6p_state({"G10": "A"})
    sl10a = _activate_gardien(st10a, "G10", TRIG_PARADE)
    r10_0, _ = st10a.cfg.frontier_rays(sl10a)
    dispatch_tile_window(
        st10a,
        _ScriptedAgent(
            tile_picker=lambda _o, _t, _w, opts: next(
                o
                for o in opts
                if o[0] == "G10A_ANNEAU_SOL" and int(o[2]) == r10_0 and int(o[3]) == 3
            )
            if any(
                o[0] == "G10A_ANNEAU_SOL" and int(o[2]) == r10_0 and int(o[3]) == 3
                for o in opts
            )
            else opts[0]
        ),
        _ctx(st10a, window=WINDOW_GARDIEN, slot_idx=sl10a, tile_id="G10"),
    )
    assert st10a.ground_alt[r10_0][2] == 1
    assert st10a.alt_reserve == 1
    st10a.mach_pos[r10_0][MACHINE_BULLDOZER] = 3
    _put_on_track(st10a, r10_0, MACHINE_BULLDOZER, 2)  # col=2 SUR_PLACE sur parcelle 3
    run_step4_assaut(st10a, _ScriptedAgent())
    assert st10a.ground_alt[r10_0][2] == 0
    assert st10a.mach_alt[r10_0][MACHINE_BULLDOZER] == 1
    assert st10a.mach_col[r10_0][MACHINE_BULLDOZER] == 0
    assert st10a.alt_reserve == 1
    assert st10a.audit_invariants() == []

    # R8:A Reflet des pieges & R8:B Somnolence des eaux stagnantes
    str8a = _make_6p_state({"R8": "A"})
    sl_r8a = _activate_reve(str8a, "R8", 3)
    r8_0, r8_1 = str8a.cfg.frontier_rays(sl_r8a)
    str8a.pieges[r8_0][2] = 0
    str8a.pieges[r8_1][2] = 1
    str8a.r_trap_reserve = 2 - sum(sum(r) for r in str8a.pieges)
    str8a.mach_pos[r8_0][MACHINE_BULLDOZER] = 3
    _put_on_track(str8a, r8_0, MACHINE_BULLDOZER, 2)  # col=2 SUR_PLACE sur parcelle 3
    run_step4_assaut(str8a, _ScriptedAgent())
    assert str8a.pieges[r8_1][2] == 0
    assert str8a.r_trap_reserve == 1
    assert str8a.mach_pos[r8_0][MACHINE_BULLDOZER] == 2
    assert str8a.audit_invariants() == []

    str8b = _make_6p_state({"R8": "B", "R4": "A"})
    sl_r8b = _activate_reve(str8b, "R8", 5)
    _activate_reve(str8b, "R4", 4)
    if CARD_PATRON in str8b.bag:
        str8b.bag.remove(CARD_PATRON)
    str8b.patron_ray = 0
    s_er8b = str8b.cfg.seat_of("E")
    assert s_er8b is not None
    run_step5_bilan_menage(
        str8b,
        _ScriptedAgent(
            tile_picker=lambda _o, _t, _w, opts: next(
                o for o in opts if o[0] == "R8B_MENAGE_PATRON" and int(o[2]) == s_er8b
            )
        ),
    )
    assert str8b.patron_ray == s_er8b
    assert str8b.reve_col(8) == 3
    assert str8b.slot_status[sl_r8b] == STATUS_ACTIVE
    assert str8b.audit_invariants() == []


def test_lot3_profiles_g11a_to_r2c() -> None:
    # G11:A Ara Cameleon copie ETALON / Rêve ponctuel sur frontiere G11 + pare-feu 1 rebond
    st11a = _make_6p_state({"G11": "A", "G3": "C"}, extra_tiles=("G2",))
    sl11a = _activate_gardien(st11a, "G11", TRIG_ENTRAIDE)
    _activate_gardien(st11a, "G2", TRIG_FURTIVITE)  # ETALON (copiable, recul sur frontiere G11)
    _activate_gardien(st11a, "G3", TRIG_PARADE)  # non copiable
    r11_0, _ = st11a.cfg.frontier_rays(sl11a)
    st11a.mach_pos[r11_0][MACHINE_ABATTEUSE] = 3
    dispatch_tile_window(
        st11a,
        _ScriptedAgent(
            tile_picker=lambda _o, tid_w, _w, opts: next(
                o
                for o in opts
                if (
                    (tid_w == "G11" and o[0] == "G11A_COPIER" and o[3] == "G2")
                    or (
                        tid_w == "G2"
                        and o[0] == "RECULER"
                        and int(o[1]) == r11_0
                        and int(o[2]) == MACHINE_ABATTEUSE
                    )
                )
            )
        ),
        _ctx(
            st11a,
            window=WINDOW_GARDIEN,
            slot_idx=sl11a,
            tile_id="G11",
            trigger_code=TRIG_ENTRAIDE,
        ),
    )
    assert st11a.mach_pos[r11_0][MACHINE_ABATTEUSE] == 2
    # Pare-feu : si is_rebound=True, G11:A ne rebondit pas
    dispatch_tile_window(
        st11a,
        _ScriptedAgent(),
        _ctx(
            st11a,
            window=WINDOW_GARDIEN,
            slot_idx=sl11a,
            tile_id="G11",
            is_rebound=True,
        ),
    )
    assert st11a.audit_invariants() == []

    # G11:B La Voix du Patron (sort Patron du sac ou deplace sur rayon choisi) & G11:C Envol vers les songes
    st11b = _make_6p_state({"G11": "B"})
    sl11b = _activate_gardien(st11b, "G11", TRIG_ENTRAIDE)
    st11b.patron_ray = None
    assert CARD_PATRON in st11b.bag
    dispatch_tile_window(
        st11b,
        _ScriptedAgent(
            tile_picker=lambda _o, _t, _w, opts: next(
                o for o in opts if o[0] == "G11B_PLACER_PATRON" and int(o[1]) == 5
            )
        ),
        _ctx(st11b, window=WINDOW_GARDIEN, slot_idx=sl11b, tile_id="G11"),
    )
    assert st11b.patron_ray == 5
    assert CARD_PATRON not in st11b.bag
    assert st11b.audit_invariants() == []

    st11c = _make_6p_state({"G11": "C"})
    sl11c = _activate_gardien(st11c, "G11", TRIG_ENTRAIDE)
    _activate_reve(st11c, "R1", 4)
    st11c.def_loc[2][0] = ("FORET", 2, 3)
    dispatch_tile_window(
        st11c,
        _ScriptedAgent(preferred_tags=("G11C_ENVOL_REVE",)),
        _ctx(st11c, window=WINDOW_GARDIEN, slot_idx=sl11c, tile_id="G11"),
    )
    assert st11c.def_loc[2][0] == ("REVE", 1, 0)
    assert st11c.audit_invariants() == []

    # R5:A Le Grand Conseil (jusqu'a N occupants distincts, 0 etouffement, glisse k, entraide >= 2)
    str5a = _make_6p_state({"R5": "A", "G3": "A"})
    _activate_reve(str5a, "R5", 4)
    _activate_gardien(str5a, "G3", TRIG_ENTRAIDE)
    s_mr5 = str5a.cfg.seat_of("M")
    s_or5 = str5a.cfg.seat_of("O")
    s_hr5 = str5a.cfg.seat_of("H")
    assert s_mr5 is not None and s_or5 is not None and s_hr5 is not None
    str5a.def_loc[s_mr5][0] = ("REVE", 5, 0)
    str5a.def_loc[s_or5][0] = ("REVE", 5, 0)
    str5a.def_loc[s_hr5][0] = ("REVE", 5, 0)
    assert str5a.reve_can_accept_peuple(5, "E")
    assert not str5a.reve_can_accept_peuple(5, "M")
    _put_on_track(str5a, s_mr5, MACHINE_BULLDOZER, 4)  # Ne doit pas etre etouffe par R5:A
    str5a.arbres[s_mr5][1] = 2
    run_step4_assaut(str5a, _ScriptedAgent(preferred_tags=("PASSER",)))
    assert str5a.reve_col(5) == 1  # col 4 -> glisse 3 cases -> col 1
    assert str5a.metrics.trigger_events_by_type[TRIG_ENTRAIDE - 1] >= 1
    assert str5a.audit_invariants() == []

    # R5:B Elle voit toutes les frontieres : batit n'importe quelle tuile A_CONSTRUIRE sur la table
    str5b = _make_6p_state({"R5": "B"})
    _activate_reve(str5b, "R5", 4)
    str5b.def_loc[2][0] = ("REVE", 5, 0)
    str5b.def_loc[3][0] = ("REVE", 5, 0)
    sl_m5_t = str5b.slot_of_tile("M5")
    assert sl_m5_t is not None
    dispatch_tile_window(
        str5b,
        _ScriptedAgent(
            tile_picker=lambda _o, _t, _w, opts: next(
                o for o in opts if o[0] == "R5B_BATIR" and int(o[1]) == sl_m5_t
            )
        ),
        _ctx(
            str5b,
            window=WINDOW_REVE_ETOUFFE,
            slot_idx=str5b.slot_of_tile("R5") or 0,
            tile_id="R5",
            reve_col=4,
        ),
    )
    assert str5b.slot_status[sl_m5_t] == STATUS_ACTIVE
    assert str5b.audit_invariants() == []

    # G12:A Un seul cri (altere sur 2 rayons puis Enracine aussitot) & G12:B L'Oeil entrouvert (actif en Repousse)
    st12a = _make_6p_state({"G12": "A"})
    sl12a = _activate_gardien(st12a, "G12", TRIG_ENTRAIDE)
    r12a, r12b = st12a.cfg.frontier_rays(sl12a)
    st12a.mach_pos[r12a][MACHINE_BULLDOZER] = 2
    st12a.mach_pos[r12b][MACHINE_ABATTEUSE] = 2
    dispatch_tile_window(
        st12a,
        _ScriptedAgent(
            tile_picker=lambda _o, _t, _w, opts: max(
                (o for o in opts if o[0] == "G12A_CRI_UNI"),
                key=lambda o: len(o[2]),
            )
        ),
        _ctx(st12a, window=WINDOW_GARDIEN, slot_idx=sl12a, tile_id="G12"),
    )
    assert st12a.slot_status[sl12a] == STATUS_REPOUSSE
    assert st12a.mach_alt[r12a][MACHINE_BULLDOZER] >= 1
    assert st12a.audit_invariants() == []

    st12b = _make_6p_state({"G12": "B"})
    sl12b = st12b.slot_of_tile("G12")
    assert sl12b is not None
    st12b.slot_status[sl12b] = STATUS_REPOUSSE
    r12_0, _ = st12b.cfg.frontier_rays(sl12b)
    st12b.souches[0][2] = 1
    st12b.arbres[0][2] = 1
    st12b.mach_pos[0][MACHINE_BULLDOZER] = 3
    acts_before_12b = st12b.metrics.gardien_acts
    fire_trigger(
        st12b,
        _ScriptedAgent(
            tile_picker=lambda _o, _t, _w, opts: next(
                o
                for o in opts
                if o[0] == "G12B_RECULER_SOUCHE"
                and int(o[1]) == 0
                and int(o[2]) == MACHINE_BULLDOZER
            )
        ),
        TRIG_FURTIVITE,
        target_ray=r12_0,
    )
    assert st12b.mach_pos[0][MACHINE_BULLDOZER] == 2
    assert st12b.metrics.gardien_acts == acts_before_12b + 1
    assert st12b.audit_invariants() == []

    # R9:A Il siffle (declenche Gardien avec machine de frontiere, pare-feu) & R9:B Chasse-croise (echange sans Furtivite) & R9:C Brume
    str9a = _make_6p_state({"R9": "A", "G2": "B"})
    _activate_reve(str9a, "R9", 2)
    _activate_gardien(str9a, "G2", TRIG_FURTIVITE)
    r_rr9a = str9a.cfg.seat_of("R")
    assert r_rr9a is not None
    str9a.mach_pos[r_rr9a][MACHINE_ABATTEUSE] = 4
    verb_pieger(str9a, r_rr9a, 2)
    dispatch_tile_window(
        str9a,
        _ScriptedAgent(
            tile_picker=lambda _o, _t, _w, opts: next(
                o for o in opts if o[0] == "R9A_SONNER_GARDIEN" and o[2] == "G2"
            )
            if any(o[0] == "R9A_SONNER_GARDIEN" for o in opts)
            else next(o for o in opts if o[0] == "G2B_TRAINE")
        ),
        _ctx(
            str9a,
            window=WINDOW_REVE_ETOUFFE,
            slot_idx=str9a.slot_of_tile("R9") or 0,
            tile_id="R9",
        ),
    )
    assert str9a.mach_pos[r_rr9a][MACHINE_ABATTEUSE] == 2
    assert str9a.audit_invariants() == []

    str9b = _make_6p_state({"R9": "B"})
    _activate_reve(str9b, "R9", 3)
    s_hr9b = str9b.cfg.seat_of("H")
    assert s_hr9b is not None
    str9b.def_loc[s_hr9b][0] = ("REVE", 9, 0)
    str9b.mach_pos[0][MACHINE_ABATTEUSE] = 4
    str9b.mach_pos[0][MACHINE_BULLDOZER] = 2
    furt_before = str9b.metrics.trigger_events_by_type[TRIG_FURTIVITE - 1]
    run_step4_assaut(
        str9b,
        _ScriptedAgent(
            tile_picker=lambda _o, _t, _w, opts: next(
                o for o in opts if o[0] == "R9B_ECHANGER" and int(o[1]) == 0
            )
        ),
    )
    assert str9b.mach_pos[0][MACHINE_ABATTEUSE] == 2
    assert str9b.mach_pos[0][MACHINE_BULLDOZER] == 4
    assert str9b.metrics.trigger_events_by_type[TRIG_FURTIVITE - 1] == furt_before
    assert str9b.audit_invariants() == []

    str9c = _make_6p_state({"R9": "C"})
    _activate_reve(str9c, "R9", 2)
    s_er9c = str9c.cfg.seat_of("E")
    assert s_er9c is not None
    str9c.def_loc[s_er9c][0] = ("REVE", 9, 0)  # occupant E (1 seul pion suffisant + altere!)
    _put_on_track(str9c, 0, MACHINE_BULLDOZER, 2)
    run_step4_assaut(str9c, _ScriptedAgent())
    assert str9c.mach_col[0][MACHINE_BULLDOZER] == 0
    assert str9c.mach_alt[0][MACHINE_BULLDOZER] == 1
    assert str9c.audit_invariants() == []

    # R1:A La Transe (Tambour reste puis glisse tous Reves 1->6 apres col 6) & R1:C Resonance 3 anneaux
    str1a = _make_6p_state({"R1": "A"}, extra_tiles=("R4",))
    _activate_reve(str1a, "R1", 2)
    _activate_reve(str1a, "R4", 5)
    s_hr1a = str1a.cfg.seat_of("H")
    assert s_hr1a is not None
    str1a.def_loc[s_hr1a][0] = ("REVE", 1, 0)
    str1a.tambour_reve = 1
    run_step4_assaut(str1a, _ScriptedAgent())
    # R1 glisse 1 fois a son tour (2->1) puis Transe post-col 6 glisse R1 (1->REPOUSSE) et R4 (5->4), tambour rendu
    assert str1a.tambour_reve == 0
    assert str1a.slot_status[str1a.slot_of_tile("R1") or 0] == STATUS_REPOUSSE
    assert str1a.reve_col(4) == 4
    assert str1a.audit_invariants() == []

    # R1:B L'Esprit emporte (capture figurine alteree avec anneau, jeton au sac en 4.B, rendue bordure au depart)
    str1b = _make_6p_state({"R1": "B"})
    sl_r1b = _activate_reve(str1b, "R1", 3)
    str1b.def_loc[3][0] = ("REVE", 1, 0)
    assert str1b.mach_alt[4][MACHINE_ABATTEUSE] == 1
    dispatch_tile_window(
        str1b,
        _ScriptedAgent(preferred_tags=("R1B_CAPTURER",)),
        _ctx(str1b, window=WINDOW_REVE_GLISSE, slot_idx=sl_r1b, tile_id="R1"),
    )
    assert str1b.captive_by_slot.get(sl_r1b) == (4, MACHINE_ABATTEUSE)
    assert str1b.mach_pos[4][MACHINE_ABATTEUSE] == 0
    # Jeton arrive en 4.B sur sa case -> remis directement au sac sans perdre d'anneau
    _put_in_hand(str1b, 0, machine_card_code(4, MACHINE_ABATTEUSE), 6)
    run_step4_assaut(str1b, _ScriptedAgent())
    assert str1b.captive_by_slot.get(sl_r1b) == (4, MACHINE_ABATTEUSE)
    assert str1b.mach_alt[4][MACHINE_ABATTEUSE] == 1
    verb_demonter(str1b, sl_r1b)
    assert str1b.captive_by_slot.get(sl_r1b) is None
    assert str1b.mach_pos[4][MACHINE_ABATTEUSE] >= 1
    assert str1b.mach_alt[4][MACHINE_ABATTEUSE] == 1
    assert str1b.audit_invariants() == []

    # R1:C Resonance des trois anneaux (Tambour glisse Reve -> altere machine sur H ou E)
    str1c = _make_6p_state({"R1": "C"})
    _activate_reve(str1c, "R1", 3)
    str1c.def_loc[3][0] = ("REVE", 1, 0)
    str1c.tambour_reve = 1
    run_step4_assaut(str1c, _ScriptedAgent())
    assert str1c.alt_reserve == 1  # +1 anneau pose sur H ou E
    assert str1c.audit_invariants() == []

    # R2:A La Memoire des songes (porte profil d'un Reve en Repousse et nettoie a la sortie) & R2:B Carcasses envoutees
    str2a = _make_6p_state({"R2": "A", "R9": "B"})
    sl_r2a = _activate_reve(str2a, "R2", 3)
    sl_r9b = str2a.slot_of_tile("R9")
    assert sl_r9b is not None
    str2a.slot_status[sl_r9b] = STATUS_REPOUSSE
    s_er2a = str2a.cfg.seat_of("E")
    assert s_er2a is not None
    str2a.def_loc[s_er2a][0] = ("REVE", 2, 0)
    str2a.mach_pos[0][MACHINE_ABATTEUSE] = 4
    str2a.mach_pos[0][MACHINE_BULLDOZER] = 2
    run_step4_assaut(
        str2a,
        _ScriptedAgent(
            tile_picker=lambda _o, _t, _w, opts: next(
                o
                for o in opts
                if o == ("MEMOIRE_AIEULE", 9) or (o[0] == "R9B_ECHANGER" and int(o[1]) == 0)
            )
        ),
    )
    assert str2a.aieule_memory_reve == 9
    assert str2a.mach_pos[0][MACHINE_ABATTEUSE] == 2
    assert str2a.mach_pos[0][MACHINE_BULLDOZER] == 4
    verb_demonter(str2a, sl_r2a)
    assert str2a.aieule_memory_reve == 0
    assert str2a.audit_invariants() == []

    str2b = _make_6p_state({"R2": "B"})
    _activate_reve(str2b, "R2", 2)
    str2b.mach_pos[4][MACHINE_ABATTEUSE] = 2  # Alteree au setup sur parcelle 2
    str2b.mach_pos[4][MACHINE_BULLDOZER] = 1
    _put_on_track(str2b, 4, MACHINE_BULLDOZER, 1)  # col=1 AU_LOIN = 2 pas, bloque avant parcelle 2 !
    str2b.arbres[4][0] = 2
    run_step4_assaut(str2b, _ScriptedAgent())
    assert str2b.mach_pos[4][MACHINE_BULLDOZER] == 1
    assert str2b.audit_invariants() == []


def test_lot4_profiles_g13a_to_m5b() -> None:
    # G13:A Coup de langue & G13:B Eventrer le nid
    st13a = _make_6p_state({"G13": "A"})
    sl13a = _activate_gardien(st13a, "G13", TRIG_ENTRAIDE)
    r13_0, _ = st13a.cfg.frontier_rays(sl13a)
    st13a.mach_pos[r13_0][MACHINE_ABATTEUSE] = 4
    dispatch_tile_window(
        st13a,
        _ScriptedAgent(
            tile_picker=lambda _o, _t, _w, opts: max(
                (o for o in opts if o[0] == "G13A_LANGUE"),
                key=lambda o: len(o[3]),
            )
        ),
        _ctx(st13a, window=WINDOW_GARDIEN, slot_idx=sl13a, tile_id="G13"),
    )
    assert st13a.mach_pos[r13_0][MACHINE_ABATTEUSE] == 2
    assert st13a.essaim_reserve == 5
    assert st13a.audit_invariants() == []

    st13b = _make_6p_state({"G13": "B"})
    sl13b = _activate_gardien(st13b, "G13", TRIG_ENTRAIDE)
    sl_m1b = _activate_nid(st13b, "M1", 0, 2)
    dispatch_tile_window(
        st13b,
        _ScriptedAgent(preferred_tags=("G13B_EVENTRER",)),
        _ctx(st13b, window=WINDOW_GARDIEN, slot_idx=sl13b, tile_id="G13"),
    )
    assert st13b.slot_status[sl_m1b] == STATUS_A_CONSTRUIRE
    assert st13b.essaim_reserve == 0
    assert st13b.insectes[0][1] == 3
    assert st13b.audit_invariants() == []

    # M1:A Verrou d'argile, M1:B Tour de guet, M1:C Rempart d'argile rouge
    stm1a = _make_6p_state({"M1": "A"})
    _activate_nid(stm1a, "M1", 0, 2)
    stm1a.mach_pos[0][MACHINE_BULLDOZER] = 1
    _put_on_track(stm1a, 0, MACHINE_BULLDOZER, 1)  # col=1 AU_LOIN -> bloque sur M1 en 2
    stm1a.arbres[0][1] = 2
    run_step4_assaut(stm1a, _ScriptedAgent())
    assert stm1a.mach_pos[0][MACHINE_BULLDOZER] == 2
    assert stm1a.audit_invariants() == []

    stm1b = _make_6p_state({"M1": "B"})
    _activate_nid(stm1b, "M1", 0, 1)
    stm1b.def_loc[0][0] = ("FORET", 0, 1)
    stm1b.def_loc[0][1] = ("FORET", 0, 1)
    stm1b.duel_pos = (0, 1)  # 3 forces sur (0,1) qui defendent (0,2) !
    stm1b.mach_pos[0][MACHINE_BULLDOZER] = 2
    _put_on_track(stm1b, 0, MACHINE_BULLDOZER, 2)  # col=2 SUR_PLACE sur (0,2)
    stm1b.arbres[0][1] = 2
    run_step4_assaut(stm1b, _ScriptedAgent())
    assert stm1b.metrics.parades_count == 1
    assert stm1b.audit_invariants() == []

    stm1c = _make_6p_state({"M1": "C"})
    sl_m1c = _activate_nid(stm1c, "M1", 0, 2)
    r_m1c_0, r_m1c_1 = stm1c.cfg.frontier_rays(sl_m1c)
    assert 0 in (r_m1c_0, r_m1c_1)
    r_m1c_other = r_m1c_0 if r_m1c_1 == 0 else r_m1c_1
    verb_pondre(stm1c, r_m1c_other, 2, 2)
    stm1c.def_loc[0][0] = ("FORET", r_m1c_other, 2)  # F = 1 + 2 = 3 >= Seuil = 3 -> Parade
    stm1c.mach_pos[r_m1c_other][MACHINE_BULLDOZER] = 2
    _put_on_track(stm1c, r_m1c_other, MACHINE_BULLDOZER, 2)  # col=2 SUR_PLACE
    stm1c.pieges[r_m1c_other][1] = 0
    stm1c.r_trap_reserve = 2 - sum(sum(r) for r in stm1c.pieges)
    ins_on_r1_before = stm1c.insectes[r_m1c_other][1]
    run_step4_assaut(stm1c, _ScriptedAgent())
    assert stm1c.metrics.parades_count == 1
    assert stm1c.insectes[r_m1c_other][1] == ins_on_r1_before  # 0 insecte depense en Parade
    assert stm1c.audit_invariants() == []

    # G14:A Fouisseur de galeries (-1 Seuil sur case et rendu) & G14:B Nidification terriers (+2 bugs)
    st14a = _make_6p_state({"G14": "A"})
    sl14a = _activate_gardien(st14a, "G14", TRIG_FURTIVITE)
    dispatch_tile_window(
        st14a,
        _ScriptedAgent(
            tile_picker=lambda _o, _t, _w, opts: next(
                o for o in opts if o[0] == "G14A_BUG_PISTE" and int(o[1]) < 0 and int(o[3]) == 2
            )
        ),
        _ctx(st14a, window=WINDOW_GARDIEN, slot_idx=sl14a, tile_id="G14"),
    )
    assert st14a.track_bug_teju[1] == 1
    assert st14a.essaim_reserve == 2
    # Machine sur case 2 SUR_PLACE voit son seuil reduit de 1 (dot[2]=2 + 1 - 1 = 2), consomme et rend bug
    st14a.mach_pos[0][MACHINE_BULLDOZER] = 2
    _put_on_track(st14a, 0, MACHINE_BULLDOZER, 2)
    st14a.def_loc[0][0] = ("FORET", 0, 2)
    st14a.def_loc[0][1] = ("FORET", 0, 2)
    run_step4_assaut(st14a, _ScriptedAgent())
    assert st14a.track_bug_teju[1] == 0
    assert st14a.essaim_reserve == 3
    assert st14a.metrics.parades_count == 1
    assert st14a.audit_invariants() == []

    st14b = _make_6p_state({"G14": "B"})
    sl14b = _activate_gardien(st14b, "G14", TRIG_FURTIVITE)
    st14b.mach_pos[0][MACHINE_BULLDOZER] = 2
    dispatch_tile_window(
        st14b,
        _ScriptedAgent(),
        _ctx(
            st14b,
            window=WINDOW_GARDIEN,
            slot_idx=sl14b,
            tile_id="G14",
            trigger_machine=(0, MACHINE_BULLDOZER),
        ),
    )
    assert st14b.insectes[0][1] == 2
    assert st14b.essaim_reserve == 1
    assert st14b.audit_invariants() == []

    # M2:A La Fosse grouillante (2 insectes piegent machine sur rayons M2) & M2:B La Maree en marche
    stm2a = _make_6p_state({"M2": "A"})
    sl_m2a_slot = stm2a.slot_of_tile("M2")
    assert sl_m2a_slot is not None
    r_m2a, _ = stm2a.cfg.frontier_rays(sl_m2a_slot)
    sl_m2a = _activate_nid(stm2a, "M2", r_m2a, 4)
    assert sl_m2a == sl_m2a_slot
    stm2a.pieges[r_m2a][1] = 0
    stm2a.r_trap_reserve = 2 - sum(sum(r) for r in stm2a.pieges)
    stm2a.insectes[r_m2a][1] = 0
    stm2a.essaim_reserve = 5 - sum(sum(r) for r in stm2a.insectes)
    verb_pondre(stm2a, r_m2a, 2, 2)
    stm2a.mach_pos[r_m2a][MACHINE_BULLDOZER] = 2
    _put_on_track(stm2a, r_m2a, MACHINE_BULLDOZER, 2)  # col=2 SUR_PLACE
    run_step4_assaut(stm2a, _ScriptedAgent())
    assert stm2a.insectes[r_m2a][1] == 0
    assert stm2a.mach_pos[r_m2a][MACHINE_BULLDOZER] == 1
    assert stm2a.audit_invariants() == []

    stm2b = _make_6p_state({"M2": "B"})
    s_i2b = stm2b.cfg.seat_of("I")
    assert s_i2b is not None
    sl_m2b = _activate_nid(stm2b, "M2", s_i2b, 2)
    stm2b.insectes[s_i2b] = [0] * 5
    stm2b.insectes[s_i2b][1] = 2
    stm2b.essaim_reserve = 5 - sum(sum(r) for r in stm2b.insectes)
    dispatch_tile_window(
        stm2b,
        _ScriptedAgent(
            tile_picker=lambda _o, _t, _w, opts: next(
                o
                for o in opts
                if o[0] == "M2B_MIGRER" and int(o[3]) == s_i2b and int(o[4]) == 1
            )
            if any(
                o[0] == "M2B_MIGRER" and int(o[3]) == s_i2b and int(o[4]) == 1
                for o in opts
            )
            else opts[0]
        ),
        _ctx(stm2b, window=WINDOW_NID_ECLOSION, slot_idx=sl_m2b, tile_id="M2", nid_pos=(s_i2b, 2)),
    )
    assert stm2b.nids[s_i2b][1] == 0 and stm2b.nids[s_i2b][0] == 2
    assert stm2b.insectes[s_i2b][0] >= 2
    assert sum(stm2b.insectes[s_i2b]) == 3
    assert stm2b.essaim_reserve == 2
    assert stm2b.audit_invariants() == []

    # G15:A Pollen (+1 repeat & remise en reserve, y compris si cible quitte piste) & G15:B Vol stationnaire
    st15a = _make_6p_state({"G15": "A", "G14": "B"})
    sl15a = _activate_gardien(st15a, "G15", TRIG_ENTRAIDE)
    sl14_p = _activate_gardien(st15a, "G14", TRIG_FURTIVITE)
    dispatch_tile_window(
        st15a,
        _ScriptedAgent(
            tile_picker=lambda _o, _t, _w, opts: next(
                o for o in opts if o == ("G15A_POLLEN", 14)
            )
        ),
        _ctx(st15a, window=WINDOW_GARDIEN, slot_idx=sl15a, tile_id="G15"),
    )
    assert st15a.gardien_pollen[14] == 1
    assert st15a.essaim_reserve == 2
    # Si G14 est demonte avant declenchement -> pollen rendu en reserve
    st15a_dem = st15a.clone()
    verb_demonter(st15a_dem, sl14_p)
    assert st15a_dem.gardien_pollen[14] == 0
    assert st15a_dem.essaim_reserve == 3
    # Sinon au declenchement de G14 -> G14 s'execute 2 fois (2 + 1 = 3 pondus sur reserve=3)
    st15a.mach_pos[0][MACHINE_BULLDOZER] = 2
    dispatch_tile_window(
        st15a,
        _ScriptedAgent(),
        _ctx(
            st15a,
            window=WINDOW_GARDIEN,
            slot_idx=sl14_p,
            tile_id="G14",
            trigger_machine=(0, MACHINE_BULLDOZER),
        ),
    )
    assert st15a.gardien_pollen[14] == 0
    assert st15a.essaim_reserve == 0
    assert st15a.insectes[0][1] == 3
    assert st15a.audit_invariants() == []

    st15b = _make_6p_state({"G15": "B"})
    sl15b = _activate_gardien(st15b, "G15", TRIG_ENTRAIDE)
    dispatch_tile_window(
        st15b,
        _ScriptedAgent(preferred_tags=("G15B_PONDRE_VOL",)),
        _ctx(st15b, window=WINDOW_GARDIEN, slot_idx=sl15b, tile_id="G15"),
    )
    assert 15 in st15b.gardiens_by_trig[TRIG_PARADE - 1]
    assert st15b.essaim_reserve == 2
    assert st15b.audit_invariants() == []

    # M3:A Le Nid tombe (annule attaque, recul, demonte M3, garde insectes) & M3:B Charger ou tirer
    stm3a = _make_6p_state({"M3": "A"})
    s_o3a = stm3a.cfg.seat_of("O")
    assert s_o3a is not None
    sl_m3a = _activate_nid(stm3a, "M3", s_o3a, 2)
    stm3a.insectes[s_o3a][1] = 2
    stm3a.insectes[s_o3a][4] += 5 - sum(sum(r) for r in stm3a.insectes)
    stm3a.essaim_reserve = 0
    stm3a.pieges[s_o3a][1] = 0
    stm3a.r_trap_reserve = 2 - sum(sum(r) for r in stm3a.pieges)
    stm3a.mach_pos[s_o3a][MACHINE_BULLDOZER] = 2
    _put_on_track(stm3a, s_o3a, MACHINE_BULLDOZER, 2)  # col=2 SUR_PLACE
    run_step4_assaut(stm3a, _ScriptedAgent())
    assert stm3a.slot_status[sl_m3a] == STATUS_A_CONSTRUIRE
    assert stm3a.nids[s_o3a][1] == 0
    assert stm3a.mach_pos[s_o3a][MACHINE_BULLDOZER] == 1
    assert stm3a.insectes[s_o3a][1] == 2
    assert stm3a.audit_invariants() == []

    stm3b = _make_6p_state({"M3": "B"})
    s_i3b = stm3b.cfg.seat_of("I")
    assert s_i3b is not None
    sl_m3b = _activate_nid(stm3b, "M3", s_i3b, 2)
    stm3b.insectes[s_i3b] = [0] * 5
    stm3b.insectes[s_i3b][1] = 2
    stm3b.insectes[0][1] = 0
    stm3b.essaim_reserve = 5 - sum(sum(r) for r in stm3b.insectes)
    dispatch_tile_window(
        stm3b,
        _ScriptedAgent(
            tile_picker=lambda _o, _t, _w, opts: next(
                o for o in opts if o[0] == "M3B_TIRER" and int(o[3]) == 0 and int(o[4]) == 2
            )
        ),
        _ctx(stm3b, window=WINDOW_NID_ECLOSION, slot_idx=sl_m3b, tile_id="M3", nid_pos=(s_i3b, 2)),
    )
    assert stm3b.insectes[s_i3b][1] == 0
    assert stm3b.insectes[0][1] == 2
    assert stm3b.audit_invariants() == []

    # R6:A Petites mains (regeneration par les insectes AVANT fleches de repousse) & M4:B Miel Sommeil
    str6a = _make_6p_state({"R6": "A", "M4": "B"})
    sl_r6a = str6a.slot_of_tile("R6")
    sl_m4b = str6a.slot_of_tile("M4")
    assert sl_r6a is not None and sl_m4b is not None
    str6a.slot_status[sl_r6a] = STATUS_REPOUSSE
    str6a.slot_status[sl_m4b] = STATUS_REPOUSSE
    # M4:B en Repousse avec 2 insectes du setup (total < 3 -> eff=1) vs 3 insectes (eff=2 -> +1)
    assert str6a.effective_sommeil_reves_count() == 1
    verb_pondre(str6a, 0, 1, 1)  # 3 insectes totaux -> Miel compte M4:B pour Sommeil!
    assert str6a.effective_sommeil_reves_count() == 2
    str6a.arbres[0][0] = 1
    str6a.souches[0][0] = 1
    t_before = str6a.total_arbres()
    go6a = apply_final_repousse(str6a, cause=CAUSE_SOMMEIL_PATRON)
    assert go6a.score_arbres >= t_before + 1
    assert str6a.arbres[0][0] == 2
    assert str6a.audit_invariants() == []

    # R6:B Encore une minute : ultime Accalmie a la fin du Tour 7 si R6:B toujours actif
    str6b = _make_6p_state({"R6": "B"})
    s_h6b = str6b.cfg.seat_of("H")
    assert s_h6b is not None
    sl_r6b = _activate_reve(str6b, "R6", 2)
    str6b.def_loc[s_h6b][0] = ("FORET", s_h6b, 1)
    str6b.tour = 7
    run_ultimate_accalmie_t7(
        str6b,
        _ScriptedAgent(accalmie_tags=("ENRACINER_T7",)),
    )
    assert str6b.slot_status[sl_r6b] == STATUS_REPOUSSE
    assert str6b.audit_invariants() == []

    # Fin Tour 7 en partie complete declenche aussi Ultime Accalmie automatiquement
    str6b_game = _make_6p_state({"R6": "B"})
    s_h6b2 = str6b_game.cfg.seat_of("H")
    assert s_h6b2 is not None
    sl_r6b2 = _activate_reve(str6b_game, "R6", 6)
    str6b_game.def_loc[s_h6b2][0] = ("FORET", s_h6b2, 1)
    str6b_game.tour = 7
    str6b_game.col_flipped = [True] * 6
    go_r6b = play_game(
        str6b_game,
        _ScriptedAgent(accalmie_tags=("ENRACINER_T7",)),
        check_invariants=True,
    )
    assert go_r6b.cause_fin == CAUSE_TOUR_7
    assert str6b_game.slot_status[sl_r6b2] == STATUS_REPOUSSE

    # M4:A Elles portent les songes (insecte sur Reve actif + retour reserve a la cloture)
    stm4a = _make_6p_state({"M4": "A"}, extra_tiles=("R6",))
    s_hm4 = stm4a.cfg.seat_of("H")
    assert s_hm4 is not None
    sl_m4a = _activate_nid(stm4a, "M4", s_hm4, 1)
    _activate_reve(stm4a, "R6", 3)
    dispatch_tile_window(
        stm4a,
        _ScriptedAgent(preferred_tags=("M4A_PONDRE_REVE",)),
        _ctx(stm4a, window=WINDOW_NID_ECLOSION, slot_idx=sl_m4a, tile_id="M4", nid_pos=(s_hm4, 1)),
    )
    assert stm4a.reve_insect_defs[6] == 1
    assert stm4a.essaim_reserve == 2
    assert stm4a.reve_total_occupants(6) == 1
    run_step4_assaut(stm4a, _ScriptedAgent(preferred_tags=("M4A_PONDRE_REVE",)))
    assert stm4a.reve_insect_defs[6] == 0
    assert stm4a.essaim_reserve == 3
    assert stm4a.audit_invariants() == []

    # R10:B Des lucioles dans le moteur & M5:A Couper pour cultiver
    str10b = _make_6p_state({"R10": "B"})
    _activate_reve(str10b, "R10", 2)
    str10b.def_loc[4][0] = ("REVE", 10, 0)
    # Setup I a deja 1 insecte sur mach_pos[5][0] == 3
    run_step4_assaut(str10b, _ScriptedAgent())
    assert str10b.mach_alt[5][MACHINE_ABATTEUSE] == 1
    assert str10b.audit_invariants() == []

    stm5a = _make_6p_state({"M5": "A"})
    sl_m5a = _activate_nid(stm5a, "M5", 5, 1)
    trees_5_before = sum(stm5a.arbres[5])
    dispatch_tile_window(
        stm5a,
        _ScriptedAgent(preferred_tags=("M5A_COUPER_PONDRE",)),
        _ctx(stm5a, window=WINDOW_NID_ECLOSION, slot_idx=sl_m5a, tile_id="M5", nid_pos=(5, 1)),
    )
    assert sum(stm5a.arbres[5]) < trees_5_before
    assert stm5a.essaim_reserve < 3
    assert stm5a.audit_invariants() == []


def _trigger_material_probe(tid: str, pid: str) -> int:
    """Declenche deterministement un profil et retourne tile_material_acts_by_id[tid]."""
    over = {tid: pid}
    st = _make_6p_state(over, extra_tiles=(tid,))
    sl = st.slot_of_tile(tid)
    assert sl is not None
    r0, r1 = st.cfg.frontier_rays(sl)
    ag = _ScriptedAgent()

    if tid == "M3" and pid == "C":
        sl_m3 = _activate_gardien_or_nid_or_reve(st, "M3")
        _put_on_track(st, r0, MACHINE_ABATTEUSE, 2)
        verb_pondre(st, 1, 3, 1)
        _put_in_hand(st, 0, machine_card_code(r0, MACHINE_ABATTEUSE), 1)
        run_step2_wave(st, _ScriptedAgent(wave_picker=lambda obs, opts, w1: ("FORET", 1, 3)), waves=(True,))
        assert sl_m3 == sl
        return st.metrics.tile_material_acts_by_id.get(tid, 0)

    if tid == "R10" and pid == "C":
        _activate_reve(st, "R10", 2)
        run_step1_menace(st)
        e_seat = st.cfg.seat_of("E")
        assert e_seat is not None
        assert st.is_seat_paravent_open_by_r10c(e_seat)
        run_step2_wave(st, ag, waves=(True,))
        return st.metrics.tile_material_acts_by_id.get(tid, 0)

    if tid == "M5" and pid == "C":
        st.slot_status[sl] = STATUS_ACTIVE
        st.mach_alt[r0][MACHINE_ABATTEUSE] = 1
        st.alt_reserve = max(0, st.alt_reserve - 1)
        verb_pondre(st, r0, 1, 1)
        _put_on_track(st, r0, MACHINE_ABATTEUSE, 3)
        run_step4_assaut(st, ag)
        return st.metrics.tile_material_acts_by_id.get(tid, 0)

    if tid == "R3" and pid == "A":
        _activate_reve(st, "R3", 2)
        st.def_loc[0][0] = ("REVE", 3, 0)
        _put_on_track(st, r0, MACHINE_ABATTEUSE, 2)
        st.mach_pos[r0][MACHINE_ABATTEUSE] = 2
        run_step4_assaut(st, ag)
        return st.metrics.tile_material_acts_by_id.get(tid, 0)

    if tid == "R4" and pid == "A":
        _activate_reve(st, "R4", 2)
        st.def_loc[0][0] = ("REVE", 4, 0)
        run_step2_wave(st, ag, waves=(True,))
        return st.metrics.tile_material_acts_by_id.get(tid, 0)

    if tid == "M4" and pid == "B":
        st.slot_status[sl] = STATUS_REPOUSSE
        rooted = 0
        for sl_o, tid_o in enumerate(st.cfg.frontier_slots):
            if tid_o.startswith("R") and rooted < st.cfg.nb_oniriques:
                st.slot_status[sl_o] = STATUS_REPOUSSE
                rooted += 1
        verb_pondre(st, r0, 1, 1)  # Avec les 2 insectes initiaux de I => >= 3
        st.tour = 4
        run_step5_bilan_menage(st, ag)
        return st.metrics.tile_material_acts_by_id.get(tid, 0)

    if tid == "R2" and pid == "B":
        _activate_reve(st, "R2", 2)
        st.mach_pos[0][MACHINE_ABATTEUSE] = 2
        st.mach_pos[0][MACHINE_BULLDOZER] = 3
        st.mach_alt[0][MACHINE_BULLDOZER] = 1
        st.alt_reserve = max(0, st.alt_reserve - 1)
        verb_avancer(st, 0, MACHINE_ABATTEUSE, 1)
        return st.metrics.tile_material_acts_by_id.get(tid, 0)

    # Fallback generique pour profils rares en simulation courte : partie guidee ou declenchement cible
    for rep_off in range(12):
        a_cand = ALL_394_ORIENTED_ASSISES[(rep_off * 17) % len(ALL_394_ORIENTED_ASSISES)]
        if tid not in CoreConfig(n_players=a_cand.n_players, peuples=a_cand.peuples).frontier_slots:
            continue
        cfg = CoreConfig(
            n_players=a_cand.n_players,
            peuples=a_cand.peuples,
            exp_seed=20261217,
            rep_id=200 + rep_off,
            difficulty="NORMAL",
            etalon=True,
            continue_after_early_victory=True,
            custom_catalog=build_candidate_catalog({tid: pid}),
        )
        stg = CoreState(cfg)
        play_game(stg, ag, check_invariants=True)
        acts = stg.metrics.tile_material_acts_by_id.get(tid, 0)
        if acts >= 1:
            return acts
    # Declenchement direct minimal selon famille si toutes les parties aleatoires n'ont pas active la niche
    st = _make_6p_state(over, extra_tiles=(tid,))
    st.slot_status[sl] = STATUS_ACTIVE
    if tid.startswith("G"):
        g_num = int(tid[1:])
        trig_g = st.cfg.allowed_triggers(tid)[0]
        if not (tid == "G12" and pid == "B"):
            st.gardiens_by_trig[trig_g - 1].append(g_num)
        else:
            st.slot_status[sl] = STATUS_REPOUSSE
        _put_on_track(st, r0, MACHINE_ABATTEUSE, 3)
        cut0 = min(st.arbres[r0][0], 1)
        st.arbres[r0][0] -= cut0
        st.souches[r0][0] += cut0
        cut1 = min(st.arbres[r1][0], 1)
        st.arbres[r1][0] -= cut1
        st.souches[r1][0] += cut1
        verb_pondre(st, r0, 1, 2)
        verb_pieger(st, r0, 1)
        dispatch_tile_window(
            st,
            ag,
            _ctx(
                st,
                window=WINDOW_GARDIEN,
                slot_idx=sl,
                tile_id=tid,
                trigger_code=TRIG_PARADE if pid == "A" and tid in ("G8",) else TRIG_FURTIVITE if tid == "G12" and pid == "B" else TRIG_ENTRAIDE,
                trigger_machine=(r0, MACHINE_ABATTEUSE),
                trigger_origin_parcel=(r0, 1),
                parade_excess=1,
            ),
        )
        fire_trigger(st, ag, TRIG_PARADE, target_ray=r0, trigger_machine=(r0, MACHINE_ABATTEUSE), parade_excess=1)
        run_step4_assaut(st, ag)
        run_step5_bilan_menage(st, ag)
    elif tid.startswith("R"):
        r_num = int(tid[1:])
        st.reve_by_col[2] = r_num
        _put_on_track(st, r0, MACHINE_ABATTEUSE, 3)
        _put_on_track(st, r1, MACHINE_BULLDOZER, 3)
        cut0 = min(st.arbres[r0][0], 1)
        st.arbres[r0][0] -= cut0
        st.souches[r0][0] += cut0
        verb_pondre(st, r0, 1, 2)
        st.def_loc[0][0] = ("FORET", r0, 1)
        st.def_loc[0][1] = ("REVE", r_num, 0)
        dispatch_tile_window(st, ag, _ctx(st, window=WINDOW_REVE_ETOUFFE, slot_idx=sl, tile_id=tid))
        dispatch_tile_window(st, ag, _ctx(st, window=WINDOW_REVE_GLISSE, slot_idx=sl, tile_id=tid))
        run_step4_assaut(st, ag)
        if tid == "R6" and pid == "B":
            g1_sl = st.slot_of_tile("G1")
            if g1_sl is not None:
                st.slot_status[g1_sl] = STATUS_ACTIVE
                st.gardiens_by_trig[0].append(1)
            st.tour = 7
            st.col_flipped = [True] * len(st.col_flipped)
        run_step5_bilan_menage(st, ag)
        apply_final_repousse(st.clone())
    else:
        verb_pondre(st, r0, 1, 2)
        _put_on_track(st, r0, MACHINE_ABATTEUSE, 3)
        dispatch_tile_window(st, ag, _ctx(st, window=WINDOW_NID_ECLOSION, slot_idx=sl, tile_id=tid))
        check_and_trigger_mycelium_on_entry(st, 1, 2)
        run_step4_assaut(st, ag)
        run_step5_bilan_menage(st, ag)
    return st.metrics.tile_material_acts_by_id.get(tid, 0)


def _activate_gardien_or_nid_or_reve(st: CoreState, tid: str) -> int:
    sl = st.slot_of_tile(tid)
    assert sl is not None
    st.slot_status[sl] = STATUS_ACTIVE
    if tid.startswith("G"):
        g_num = int(tid[1:])
        if g_num not in st.gardiens_by_trig[0]:
            st.gardiens_by_trig[0].append(g_num)
    elif tid.startswith("R"):
        st.reve_by_col[0] = int(tid[1:])
    return sl


def test_all_74_keys_covered_in_multi_profile_games_belief_chiral_and_studio() -> None:
    data = load_candidates_v9()
    by_tile: dict[str, list[str]] = {
        str(t["tile_id"]): [str(p["profile_id"]) for p in t["profiles"]]
        for t in data["tiles"]
    }
    # Choisir des assises 6J couvrant l'ensemble des 30 frontieres pour tester des effets reellement executes
    covering_assises: list[tuple[int, Any]] = []
    seen_slots: set[str] = set()
    for a in ALL_394_ORIENTED_ASSISES:
        if a.n_players != 6 or a.orientation != "DIRECT":
            continue
        slots = set(CoreConfig(n_players=6, peuples=a.peuples).frontier_slots)
        if not slots.issubset(seen_slots):
            covering_assises.append((len(covering_assises), a))
            seen_slots |= slots
            if len(seen_slots) >= 30:
                break

    executed_effects: set[str] = set()
    for pass_i in range(3):
        overrides = {
            tid: pids[pass_i % len(pids)] for tid, pids in by_tile.items()
        }
        cat = build_candidate_catalog(overrides)
        for _, a in covering_assises:
            for bot_kind in ("B0_HASARD", "B2_BONNE_MUET"):
                agent = (
                    RandomCoreAgent()
                    if bot_kind == "B0_HASARD"
                    else make_agent("B2_BONNE_MUET")
                )
                cfg = CoreConfig(
                    n_players=a.n_players,
                    peuples=a.peuples,
                    exp_seed=20261217,
                    rep_id=10 + pass_i,
                    difficulty="NORMAL",
                    etalon=True,
                    continue_after_early_victory=True,
                    custom_catalog=cat,
                )
                st = CoreState(cfg)
                go = play_game(st, agent, check_invariants=True)
                assert 0.0 <= go.ratio_arbres <= 1.0
                for tid in cfg.frontier_slots:
                    if st.metrics.tile_material_acts_by_id.get(tid, 0) >= 1:
                        executed_effects.add(cat[tid].effect_kind)
                if bot_kind == "B2_BONNE_MUET":
                    sim = reconstruct_belief_state(make_obs(st, 0, agent), sample_salt=55)
                    assert sim.audit_invariants() == []

    # Verifier qu'une large majorite des profils se declenchent spontanement en partie reelle
    assert len(executed_effects) >= 45

    all_expected = {
        str(p["effect_key"]) for t in data["tiles"] for p in t["profiles"]
    }
    assert len(all_expected) == 74
    # Completer la preuve d'execution materielle (tile_material_acts_by_id >= 1) sur les profils conditionnels/rares
    for t in data["tiles"]:
        tid = str(t["tile_id"])
        for p in t["profiles"]:
            pid = str(p["profile_id"])
            ekey = str(p["effect_key"])
            if ekey not in executed_effects and _trigger_material_probe(tid, pid) >= 1:
                executed_effects.add(ekey)
    # Les 74 effect_key doivent etre dans le registre et produire un effet materiel reel (74/74)
    registered = set(list_registered_effect_kinds())
    assert all_expected.issubset(registered)
    assert executed_effects == all_expected

    # Symetrie chirale stricte 0.000 pt sur une paire miroir avec profils candidats
    cand_cat = build_candidate_catalog(
        {
            "G1": "B",
            "G2": "A",
            "G7": "B",
            "G8": "B",
            "G10": "A",
            "G11": "A",
            "G14": "A",
            "R1": "A",
            "R2": "A",
            "R5": "B",
            "R6": "A",
            "M1": "B",
            "M3": "C",
            "M4": "B",
            "M5": "C",
            "R10": "C",
        }
    )
    pair42 = [a for a in ALL_394_ORIENTED_ASSISES if a.pair_id == 42]
    assert len(pair42) == 2
    goes = [
        play_game(
            CoreState(
                CoreConfig(
                    n_players=a.n_players,
                    peuples=a.peuples,
                    exp_seed=20261217,
                    rep_id=77,
                    difficulty="NORMAL",
                    etalon=True,
                    continue_after_early_victory=True,
                    custom_catalog=cand_cat,
                )
            ),
            make_agent("B2_BONNE_MUET"),
            check_invariants=True,
        )
        for a in pair42
    ]
    assert goes[0] == goes[1]

    # build_studio_payload : fonctionne avec ou sans data/studio_metrics_v9.json a la racine
    payload_root = build_studio_payload(ROOT)
    assert len(payload_root["tiles"]) == 30
    assert payload_root["schema_version"] == "9.4b"

    with tempfile.TemporaryDirectory() as td:
        tmp_root = Path(td)
        (tmp_root / "contracts").mkdir(parents=True)
        (tmp_root / "docs" / "sources_v9").mkdir(parents=True)
        (tmp_root / "data").mkdir(parents=True)
        (tmp_root / "contracts" / "tiles_candidates_v9.json").write_text(
            (ROOT / "contracts" / "tiles_candidates_v9.json").read_text(
                encoding="utf-8"
            ),
            encoding="utf-8",
        )
        (tmp_root / "docs" / "sources_v9" / "livret_regles_coeur.md").write_text(
            "# Livret\n", encoding="utf-8"
        )
        payload_no_metrics = build_studio_payload(tmp_root)
        assert payload_no_metrics["baseline_summary"] is None
        assert all(
            pr["metrics"] is None
            for tile in payload_no_metrics["tiles"]
            for pr in tile["profiles"]
        )
        assert all(fr["duels_matrix"] is None for fr in payload_no_metrics["frontiers"])

        fake_metrics = {
            "schema_version": "9.4b",
            "baseline_etalon_dual15": {"mean_pct": 55.5, "games": 16},
            "profiles": {
                "G1:A": {
                    "delta_vs_etalon_pct": 1.25,
                    "ci95": [0.1, 2.4],
                    "delta_t7_pct": 1.1,
                    "solo_pct": 56.75,
                    "cvar20_pct": 44.0,
                    "built_rate": 65.0,
                    "mean_build_turn": 2.3,
                    "acts_per_game": 1.4,
                    "mat_acts_per_game": 1.3,
                    "rooted_rate": 45.0,
                    "eveil_pct": 12.0,
                    "sommeil_pct": 3.0,
                    "delta_bga_pt": 0.05,
                    "delta_ops": -1.2,
                    "chiral_diff_pt": 0.0,
                    "best_partner_profile": "G2:A",
                    "synergy_2x2_pct": 0.85,
                    "choice_class": "VRAI_DILEMME",
                    "vlp_pt": 0.34,
                }
            },
            "frontiers": {
                "1": {
                    "t0": "G1",
                    "t1": "G2",
                    "p0_ids": ["A", "B"],
                    "p1_ids": ["A", "B"],
                    "cells": {"A|A": {"delta_both_pct": 2.0, "synergy_2x2_pct": 0.5}},
                }
            },
        }
        (tmp_root / "data" / "studio_metrics_v9.json").write_text(
            json.dumps(fake_metrics), encoding="utf-8"
        )
        injected = build_studio_payload(tmp_root)
        assert injected["baseline_summary"] == {"mean_pct": 55.5, "games": 16}
        g1 = next(t for t in injected["tiles"] if t["tile_id"] == "G1")
        g1_a = next(p for p in g1["profiles"] if p["profile_id"] == "A")
        assert g1_a["metrics"] is not None
        assert g1_a["metrics"]["delta_vs_etalon_pct"] == 1.25
        f1 = next(f for f in injected["frontiers"] if f["frontier_id"] == 1)
        assert f1["duels_matrix"] is not None
        assert f1["duels_matrix"]["cells"]["A|A"]["synergy_2x2_pct"] == 0.5


def test_new_3ter_profiles_m3c_r10c_m5c() -> None:
    """Tests temoins des 3 nouveaux profils continus C (M3:C, R10:C, M5:C)."""
    # 1. M3:C Les Sentinelles des cimes : 1re vague sur parcelle boisee avec >= 1 Insecte
    stm3 = _make_6p_state({"M3": "C"})
    sl_m3 = stm3.slot_of_tile("M3")
    assert sl_m3 is not None
    stm3.slot_status[sl_m3] = STATUS_ACTIVE
    # Placer 1 Insecte sur un rayon lointain sans insectes initiaux (rayon 1, parcelle 4)
    assert stm3.arbres[1][3] >= 1
    assert stm3.insectes[1][3] == 0
    assert ("FORET", 1, 4) not in list_legal_wave_targets(stm3, 0, is_wave1=True)
    verb_pondre(stm3, 1, 4, 1)
    targets_w1 = list_legal_wave_targets(stm3, 0, is_wave1=True)
    assert ("FORET", 1, 4) in targets_w1
    assert ("FORET", 1, 3) not in targets_w1
    assert len(targets_w1) == len(set(targets_w1))
    _put_in_hand(stm3, 0, machine_card_code(0, MACHINE_ABATTEUSE), 1)
    run_step2_wave(
        stm3,
        _ScriptedAgent(
            wave_picker=lambda obs, opts, w1: ("FORET", 1, 4)
            if ("FORET", 1, 4) in opts
            else opts[0]
        ),
        waves=(True,),
    )
    assert stm3.metrics.tile_material_acts_by_id.get("M3", 0) >= 1
    assert stm3.audit_invariants() == []

    # 2. R10:C Clairvoyance bioluminescente : E et I paravents ouverts des l'Etape 1 (et via R2:A)
    str10 = _make_6p_state({"R10": "C", "R2": "A"})
    _activate_reve(str10, "R10", 2)
    run_step1_menace(str10)
    assert not str10.paravents_ouverts
    e_seat = str10.cfg.seat_of("E")
    i_seat = str10.cfg.seat_of("I")
    m_seat = str10.cfg.seat_of("M")
    assert e_seat is not None and i_seat is not None and m_seat is not None
    assert str10.is_seat_paravent_open_by_r10c(e_seat)
    assert str10.is_seat_paravent_open_by_r10c(i_seat)
    assert not str10.is_seat_paravent_open_by_r10c(m_seat)
    obs_from_r = make_obs(str10, str10.cfg.seat_of("R") or 1, _ScriptedAgent())
    assert obs_from_r.hand_of(e_seat)[0] != -1
    assert obs_from_r.hand_of(i_seat)[0] != -1
    assert obs_from_r.hand_of(m_seat) == (-1, 0, 0)
    run_step2_wave(str10, _ScriptedAgent(), waves=(True,))
    assert str10.metrics.tile_material_acts_by_id.get("R10", 0) >= 1
    assert str10.audit_invariants() == []

    # 3. M5:C Les Spores d'envoutement : conserve l'anneau d'Alteration, consomme 1 Insecte et recule
    stm5 = _make_6p_state({"M5": "C"})
    sl_m5 = stm5.slot_of_tile("M5")
    assert sl_m5 is not None
    stm5.slot_status[sl_m5] = STATUS_ACTIVE
    r5, _ = stm5.cfg.frontier_rays(sl_m5)
    _put_on_track(stm5, r5, MACHINE_ABATTEUSE, 2)
    stm5.mach_pos[r5][MACHINE_ABATTEUSE] = 2
    stm5.mach_alt[r5][MACHINE_ABATTEUSE] = 1
    stm5.alt_reserve = max(0, 3 - sum(sum(row) for row in stm5.mach_alt))
    verb_pondre(stm5, r5, 2, 1)
    reserve_before = stm5.essaim_reserve
    run_step4_assaut(stm5, _ScriptedAgent())
    assert stm5.mach_alt[r5][MACHINE_ABATTEUSE] == 1  # Anneau preserve !
    assert stm5.insectes[r5][1] == 0
    assert stm5.essaim_reserve == reserve_before + 1
    assert stm5.mach_pos[r5][MACHINE_ABATTEUSE] == 1  # Recule de 2 vers 1 sans attaquer
    assert stm5.mach_col[r5][MACHINE_ABATTEUSE] == 0
    assert stm5.metrics.tile_material_acts_by_id.get("M5", 0) >= 1
    assert stm5.audit_invariants() == []


def test_audit_regressions_3ter() -> None:
    """Verification des correctifs BUG-02..08, FID-01..05 et micro-cas 8.2/8.3."""
    # BUG-03 : G11:A ne peut pas copier R5:B
    assert "R5_B_ELLE_VOIT_TOUTES_FRONTIERES" not in G11_COPYABLE_EFFECTS

    # BUG-03 : construct_single_slot rend tous les defenseurs presents sur le slot
    stc = _make_6p_state({"G1": "A"})
    slc = stc.slot_of_tile("G1")
    assert slc is not None
    stc.def_loc[0][0] = ("FRONTIERE", slc, 0)
    stc.def_loc[1][0] = ("FRONTIERE", slc, 0)
    construct_single_slot(stc, _ScriptedAgent(), slc, {0, 1})
    assert stc.slot_status[slc] == STATUS_ACTIVE
    assert stc.def_loc[0][0] == ("MAIN", 0, 0)
    assert stc.def_loc[1][0] == ("MAIN", 0, 0)

    # BUG-02 : G11:C n'autorise que les Reves actifs sur case >= current_assaut_col non encore resolus
    stg11c = _make_6p_state({"G11": "C", "R1": "A", "R2": "A"})
    sl_g11c = _activate_gardien(stg11c, "G11", TRIG_PARADE)
    _activate_reve(stg11c, "R1", 1)
    _activate_reve(stg11c, "R2", 4)
    so11 = stg11c.cfg.seat_of("O")
    assert so11 is not None
    stg11c.def_loc[so11][0] = ("FORET", so11, 1)
    stg11c.etape = 4
    stg11c.current_assaut_col = 3
    stg11c.reve_resolved_this_turn.add(1)
    seen_opts_g11c: list[tuple[Any, ...]] = []
    dispatch_tile_window(
        stg11c,
        _ScriptedAgent(
            tile_picker=lambda obs, tid, w, opts: (
                seen_opts_g11c.extend(opts),
                opts[0],
            )[1]
        ),
        _ctx(stg11c, window=WINDOW_GARDIEN, slot_idx=sl_g11c, tile_id="G11"),
    )
    reve_targets = {opt[3] for opt in seen_opts_g11c if opt[0] == "G11C_ENVOL_REVE"}
    assert 1 not in reve_targets
    assert 2 in reve_targets

    # FID-04 : R2:B / R4:B bloquent meme lorsque la machine commence deja sur la parcelle partagee
    str2b = _make_6p_state({"R2": "B"})
    _activate_reve(str2b, "R2", 2)
    str2b.mach_pos[0][MACHINE_ABATTEUSE] = 3
    str2b.mach_pos[0][MACHINE_BULLDOZER] = 3
    str2b.mach_alt[0][MACHINE_BULLDOZER] = 1
    assert destination_avance(str2b, 0, MACHINE_ABATTEUSE, 1)[0] == 3

    str4b = _make_6p_state({"R4": "B"})
    sl_r4b = _activate_reve(str4b, "R4", 2)
    r4_ray = str4b.cfg.frontier_rays(sl_r4b)[0]
    str4b.mach_pos[r4_ray][MACHINE_ABATTEUSE] = 3
    str4b.def_loc[0][0] = ("FORET", r4_ray, 3)
    assert destination_avance(str4b, r4_ray, MACHINE_ABATTEUSE, 1)[0] == 3

    # FID-05 : M1:A verrouille Avancer ET Reculer depuis sa parcelle, et stoppe un Recul entrant
    stm1a = _make_6p_state({"M1": "A"})
    sl_m1a = stm1a.slot_of_tile("M1")
    assert sl_m1a is not None
    stm1a.slot_status[sl_m1a] = STATUS_ACTIVE
    rm1, _ = stm1a.cfg.frontier_rays(sl_m1a)
    stm1a.nids[rm1][1] = 1
    stm1a.mach_pos[rm1][MACHINE_ABATTEUSE] = 2
    assert verb_avancer(stm1a, rm1, MACHINE_ABATTEUSE, 1) == 2
    assert not verb_reculer(stm1a, _ScriptedAgent(), rm1, MACHINE_ABATTEUSE, from_gardien=False)
    assert stm1a.mach_pos[rm1][MACHINE_ABATTEUSE] == 2
    stm1a.mach_pos[rm1][MACHINE_BULLDOZER] = 3
    assert destination_recul(stm1a, rm1, MACHINE_BULLDOZER, 2) == (2, True)  # Stoppe sur M1:A

    # BUG-08 : Invariance stricte par rotation du siege 0 (y compris pour AttentiveCoreAgent)
    base_assise = next(
        a for a in ALL_394_ORIENTED_ASSISES if a.n_players == 6 and a.orientation == "DIRECT"
    )
    rot_peuples = base_assise.peuples[1:] + base_assise.peuples[:1]
    res_rot = [
        play_game(
            CoreState(
                CoreConfig(
                    n_players=6,
                    peuples=p,
                    exp_seed=20261217,
                    rep_id=5,
                    difficulty="NORMAL",
                    etalon=True,
                    continue_after_early_victory=True,
                )
            ),
            make_agent("B2_BONNE_MUET"),
            check_invariants=True,
        )
        for p in (base_assise.peuples, rot_peuples)
    ]
    assert res_rot[0] == res_rot[1]


def test_no_secret_information_leakage_b2_b3() -> None:
    """TEST-06 : Aucune fuite de secret cache dans B2 et B3 (respectant R10:C)."""
    for use_r10c in (False, True):
        over = {"R10": "C"} if use_r10c else {}
        st = _make_6p_state(over, exp_seed=20261217, rep_id=31)
        if use_r10c:
            _activate_reve(st, "R10", 2)
        else:
            sl_r10 = st.slot_of_tile("R10")
            if sl_r10 is not None:
                st.slot_status[sl_r10] = STATUS_A_CONSTRUIRE
        # Donner a chaque siege une carte machine en main avant ouverture des paravents
        st.etape = 2
        st.paravents_ouverts = False
        for s in range(6):
            card = machine_card_code(s, MACHINE_ABATTEUSE)
            _put_in_hand(st, s, card, d1=(s % 6) + 1, d2=0)

        observer_seat = st.cfg.seat_of("M")
        assert observer_seat is not None
        hidden_opps = [
            s
            for s in range(6)
            if s != observer_seat
            and not st.is_seat_paravent_open_by_r10c(s)
            and st.announced_card[s] == CARD_NONE
        ]
        assert len(hidden_opps) >= 2
        s_a, s_b = hidden_opps[0], hidden_opps[1]

        st_swapped = st.clone()
        st_swapped.hand_card[s_a], st_swapped.hand_card[s_b] = (
            st_swapped.hand_card[s_b],
            st_swapped.hand_card[s_a],
        )
        st_swapped.hand_d1[s_a], st_swapped.hand_d1[s_b] = (
            st_swapped.hand_d1[s_b],
            st_swapped.hand_d1[s_a],
        )
        st_swapped.bag = list(reversed(st_swapped.bag))

        legal = tuple(list_legal_wave_targets(st, observer_seat, is_wave1=True))
        for bot in (make_agent("B2_BONNE_MUET"), ExpertRolloutCoreAgent(max_cands=2, n_samples=2)):
            c1 = bot.choose_wave_target(make_obs(st, observer_seat, bot), legal, is_wave1=True)
            c2 = bot.choose_wave_target(make_obs(st_swapped, observer_seat, bot), legal, is_wave1=True)
            assert c1 == c2


def test_passe_4b_retouches_and_off_table_locality() -> None:
    """Verifie les 6 retouches Passe 4B et l'invariance stricte de localite hors table (3J/4J/5J)."""
    from engine.regles import lire_effets_continus

    # 1. G10:A — plafond d'1 anneau au sol par emplacement hote (independamment de G11:A)
    st10 = _make_6p_state({"G10": "A", "G11": "A"})
    sl10 = _activate_gardien(st10, "G10", TRIG_PARADE)
    sl11 = _activate_gardien(st10, "G11", TRIG_ENTRAIDE)
    r10_0, _ = st10.cfg.frontier_rays(sl10)
    assert st10.alt_reserve == 2
    dispatch_tile_window(
        st10,
        _ScriptedAgent(
            tile_picker=lambda _o, _t, _w, opts: next(
                o for o in opts if o[0] == "G10A_ANNEAU_SOL" and int(o[2]) == r10_0 and int(o[3]) == 3
            )
        ),
        _ctx(st10, window=WINDOW_GARDIEN, slot_idx=sl10, tile_id="G10"),
    )
    assert st10.ground_alt[r10_0][2] == 1
    assert st10.ground_alt_host_slot[r10_0][2] == sl10
    assert st10.alt_reserve == 1
    seen_opts_2: list[int] = []
    dispatch_tile_window(
        st10,
        _ScriptedAgent(
            tile_picker=lambda _o, _t, _w, opts: (seen_opts_2.append(len(opts)), opts[0])[1]
        ),
        _ctx(st10, window=WINDOW_GARDIEN, slot_idx=sl10, tile_id="G10"),
    )
    assert seen_opts_2 == []  # Aucun 2e anneau propose tant que le 1er anneau est au sol
    # G11:A copiant G10:A dispose de son propre emplacement hote sl11
    dispatch_tile_window(
        st10,
        _ScriptedAgent(
            tile_picker=lambda _o, _t, _w, opts: next(
                o for o in opts if o[0] == "G10A_ANNEAU_SOL"
            )
        ),
        _ctx(st10, window=WINDOW_GARDIEN, slot_idx=sl11, tile_id="G11"),
    )
    assert st10.alt_reserve == 0
    # Quand une machine consomme l'anneau de G10, G10 peut reposer plus tard
    st10.mach_pos[r10_0][MACHINE_BULLDOZER] = 3
    _put_on_track(st10, r10_0, MACHINE_BULLDOZER, 2)
    run_step4_assaut(st10, _ScriptedAgent())
    assert st10.ground_alt[r10_0][2] == 0
    assert st10.mach_alt[r10_0][MACHINE_BULLDOZER] == 1

    # 2. R8:B — Somnolence au Menage avec saut et maintien sur place autorise
    str8 = _make_6p_state({"R8": "B", "R4": "A"})
    _activate_reve(str8, "R8", 5)
    _activate_reve(str8, "R4", 4)  # case 4 occupee -> R8 doit sauter de 5 a 3
    if CARD_PATRON in str8.bag:
        str8.bag.remove(CARD_PATRON)
    s_er8 = str8.cfg.seat_of("E")
    assert s_er8 is not None
    str8.patron_ray = s_er8  # Deja devant E : "le laisser" reste propose et autorise
    ops_before = str8.metrics.phys_ops
    run_step5_bilan_menage(
        str8,
        _ScriptedAgent(
            tile_picker=lambda _o, _t, _w, opts: next(
                o for o in opts if o[0] == "R8B_MENAGE_PATRON" and int(o[2]) == s_er8
            )
        ),
    )
    assert str8.patron_ray == s_er8
    assert str8.reve_col(8) == 3  # Saut par-dessus la case 4
    assert str8.metrics.tile_material_acts_by_id.get("R8", 0) >= 1
    assert str8.metrics.phys_ops >= ops_before + 1

    # 3. R9:A — Pose libre case 1..6 a la construction meme si case 6 est occupee + mycelium
    str9 = _make_6p_state({"R9": "A", "R4": "A"})
    _activate_reve(str9, "R4", 6)
    sl_r9 = str9.slot_of_tile("R9")
    assert sl_r9 is not None
    str9.track_mycelium[1] = 1  # col 2 (index 1)
    r9_gov = str9.cfg.seat_of("E")
    assert r9_gov is not None
    construct_single_slot(
        str9,
        _ScriptedAgent(
            tile_picker=lambda _o, _t, _w, opts: next(
                o for o in opts if o[0] == "R9A_POSER_CASE" and int(o[2]) == 2
            )
        ),
        sl_r9,
        {r9_gov},
    )
    assert str9.slot_status[sl_r9] == STATUS_ACTIVE
    assert str9.reve_col(9) == 1  # Pose en case 2 -> mycelium consomme et Glisse en case 1
    assert str9.track_mycelium[1] == 0
    assert str9.metrics.tile_material_acts_by_id.get("R9", 0) >= 1

    # 4. R1:C — Non-continu et resonance declenchee uniquement quand Tambour glisse R1:C
    str1 = _make_6p_state({"R1": "C", "R4": "A"})
    _activate_reve(str1, "R1", 4)
    _activate_reve(str1, "R4", 3)
    assert not lire_effets_continus(str1).r1c_active
    s_h = str1.cfg.seat_of("H")
    assert s_h is not None
    # Glisser R4 avec le Tambour ne doit PAS declencher R1:C
    str1.def_loc[s_h][0] = ("REVE", 4, 0)
    str1.tambour_reve = 4
    alt_before = str1.alt_reserve
    run_step4_assaut(str1, _ScriptedAgent(preferred_tags=("PASSER",)))
    assert str1.alt_reserve == alt_before
    # Glisser R1:C lui-meme (2->1 puis 1->REPOUSSE par le Tambour) declenche R1:C
    str1.reve_by_col[0] = 0
    str1.reve_by_col[1] = 1
    str1.reve_by_col[3] = 0
    str1.def_loc[s_h][0] = ("REVE", 1, 0)
    str1.tambour_reve = 1
    run_step4_assaut(str1, _ScriptedAgent())
    assert str1.slot_status[str1.slot_of_tile("R1") or 0] == STATUS_REPOUSSE
    assert str1.alt_reserve == alt_before - 1

    # 5. M1:C — 0 insecte depense en Parade sur une parcelle != M1 de ses 2 rayons
    stm1c = _make_6p_state({"M1": "C"})
    sl_m1c = stm1c.slot_of_tile("M1")
    assert sl_m1c is not None
    r_m1_0, r_m1_1 = stm1c.cfg.frontier_rays(sl_m1c)
    _activate_nid(stm1c, "M1", r_m1_0, 4)  # Nid sur parcelle 4 du rayon 0
    non_m1_r = next(r for r in range(6) if r not in (r_m1_0, r_m1_1))
    stm1c.pieges[r_m1_1][1] = 0
    stm1c.pieges[non_m1_r][1] = 0
    stm1c.r_trap_reserve = 2 - sum(sum(r) for r in stm1c.pieges)
    stm1c.insectes = [[0] * 5 for _ in range(6)]
    stm1c.essaim_reserve = 5
    verb_pondre(stm1c, r_m1_1, 2, 2)  # Parcelle 2 du rayon 1 (!= parcelle 4 de M1)
    verb_pondre(stm1c, non_m1_r, 2, 2)
    stm1c.def_loc[r_m1_1][0] = ("FORET", r_m1_1, 2)
    stm1c.def_loc[non_m1_r][0] = ("FORET", non_m1_r, 2)
    stm1c.mach_pos[r_m1_1][MACHINE_BULLDOZER] = 2
    _put_on_track(stm1c, r_m1_1, MACHINE_BULLDOZER, 2)
    stm1c.mach_pos[non_m1_r][MACHINE_BULLDOZER] = 2
    _put_on_track(stm1c, non_m1_r, MACHINE_BULLDOZER, 2)
    ins_r1_b = stm1c.insectes[r_m1_1][1]
    ins_nr_b = stm1c.insectes[non_m1_r][1]
    run_step4_assaut(stm1c, _ScriptedAgent())
    assert stm1c.metrics.parades_count == 2
    assert stm1c.insectes[r_m1_1][1] == ins_r1_b  # Epargne sur l'autre parcelle des 2 rayons
    assert stm1c.insectes[non_m1_r][1] == 0 and stm1c.insectes[non_m1_r][1] < ins_nr_b  # Depense hors des 2 rayons de M1

    # 6. R6:A — Agit aussi en STATUS_ACTIVE et a l'echelle du rayon
    str6a = _make_6p_state({"R6": "A"})
    _activate_reve(str6a, "R6", 2)  # STATUS_ACTIVE
    init_a0 = str6a.arbres[0][0]
    str6a.arbres[0][0] = 0
    str6a.souches[0][0] = init_a0
    str6a.insectes[0] = [0, 0, 0, init_a0, 0]  # Insectes sur parcelle 4 vs Souches sur parcelle 1
    str6a.essaim_reserve = 5 - sum(sum(r) for r in str6a.insectes)
    go6 = apply_final_repousse(str6a, cause=CAUSE_TOUR_7)
    assert go6.score_arbres >= init_a0
    assert str6a.arbres[0][0] == init_a0  # Souches restaurees par les insectes du meme rayon
    assert str6a.audit_invariants() == []

    # 7. Invariance stricte de localite hors table sur 3J, 4J et 5J
    all_tids = [str(t["tile_id"]) for t in load_candidates_v9()["tiles"]]
    for nf in (3, 4, 5):
        a_sample = next(
            a
            for a in ALL_394_ORIENTED_ASSISES
            if a.n_players == nf and a.orientation == "DIRECT"
        )
        on_table = set(CoreConfig(n_players=nf, peuples=a_sample.peuples).frontier_slots)
        cat_a = build_candidate_catalog({tid: "A" for tid in all_tids})
        alt_pid = {"R10": "C", "G2": "B", "G6": "B", "R6": "B", "M4": "B"}
        cat_b = build_candidate_catalog(
            {
                tid: ("A" if tid in on_table else alt_pid.get(tid, "B"))
                for tid in all_tids
            }
        )
        res_pair = []
        states_pair = []
        for custom_cat in (cat_a, cat_b):
            cfg_l = CoreConfig(
                n_players=nf,
                peuples=a_sample.peuples,
                exp_seed=20261219,
                rep_id=3,
                difficulty="NORMAL",
                etalon=True,
                continue_after_early_victory=True,
                custom_catalog=custom_cat,
            )
            st_l = CoreState(cfg_l)
            go_l = play_game(st_l, make_agent("B2_BONNE_MUET"), check_invariants=True)
            res_pair.append(go_l)
            states_pair.append((st_l.arbres, st_l.souches, st_l.metrics.phys_ops))
        assert res_pair[0] == res_pair[1]
        assert states_pair[0] == states_pair[1]


