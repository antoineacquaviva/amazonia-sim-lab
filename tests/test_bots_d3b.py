"""Tests comportementaux et d'invariance des bots pour le Volet 3B (zéro code par tuile)."""

from __future__ import annotations

import pytest

from bots import make_agent
from bots.valuation import prime_recul_super_parade
from engine import (
    MACHINE_ABATTEUSE,
    MACHINE_BULLDOZER,
    STATUS_ACTIF,
    STATUS_EN_REPOUSSE,
    TAC_AU_LOIN,
    TAC_DEVANT,
    TAC_SUR_PLACE,
    UNIVERSAL_RANK,
    GameConfig,
    GameScenario,
    GameState,
    audit_invariants,
    list_legal_wave_actions,
    machine_piece,
    play_game,
)
from engine.core import init_concertation_stepper, query_concertation_decision
from engine.state import SeatDrawState

NOYAU_3B_OPTS: dict[str, object] = {
    "caiman_recul": True,
    "atele_coeur": True,
    "toucan_frein": True,
    "permutation_16_19": True,
    "guepier_sur_place": True,
}

COMPLET_RECUL_3B_OPTS: dict[str, object] = {
    **NOYAU_3B_OPTS,
    "parade_super_recul": True,
    "ibijau_double_glisse": True,
    "insectes_depart_2": True,
}


def _universal_board_snap(st: GameState) -> tuple[object, ...]:
    cfg = st.config
    peuples = cfg.peuples

    def rk(s: int) -> int:
        return UNIVERSAL_RANK[peuples[s]]

    return (
        st.tour,
        st.etape,
        tuple(st.col_sombre),
        st.duel_en_reserve,
        st.tambour_en_reserve,
        st.reserve_anneaux,
        st.reserve_pieges,
        st.reserve_insectes,
        rk(st.patron_ray) if st.patron_ray is not None else None,
        tuple(
            (
                r.peuple,
                r.est_rase,
                tuple(r.jetons_percee),
                (
                    r.abatteuse.pos,
                    r.abatteuse.retiree,
                    r.abatteuse.anneaux,
                    r.abatteuse.track_col,
                    r.abatteuse.couchee,
                ),
                (
                    r.bulldozer.pos,
                    r.bulldozer.retiree,
                    r.bulldozer.anneaux,
                    r.bulldozer.track_col,
                    r.bulldozer.couchee,
                ),
                tuple(
                    (
                        p.arbres_debout,
                        p.souches,
                        tuple(sorted(rk(s) for s in p.defenseurs)),
                        p.duel,
                        p.piege,
                        p.insectes,
                        p.nid_id,
                        p.matamata_couvre,
                    )
                    for p in r.parcelles
                ),
            )
            for rs in cfg.universal_seats
            for r in (st.rayons[rs],)
        ),
        tuple(
            (
                tid,
                st.tiles[tid].status,
                tuple(sorted(rk(s) for s in st.tiles[tid].occupants)),
                st.tiles[tid].tambour,
                st.tiles[tid].reve_col,
                st.tiles[tid].repousse_epuisee,
            )
            for tid in sorted(cfg.active_tiles)
        ),
    )


def _find_col_with_tactic(st: GameState, tac_name: str) -> int:
    for col in range(1, 7):
        if st.tactic_at(col).name == tac_name:
            return col
    raise AssertionError(f"Tactique {tac_name} introuvable")


@pytest.mark.parametrize(
    ("base_peuples", "opts"),
    [
        (("M", "R", "O", "I"), NOYAU_3B_OPTS),
        (("M", "O", "E", "I"), COMPLET_RECUL_3B_OPTS),
    ],
)
@pytest.mark.parametrize("bot_kind", ["B3_ATTENTIF", "B4_EXPERT"])
def test_bots_invariance_chirale_et_rotationnelle_d3b(
    base_peuples: tuple[str, ...],
    opts: dict[str, object],
    bot_kind: str,
) -> None:
    """Invariance chirale et rotationnelle stricte (0.000) sur noyau et complet_recul."""
    mir = (base_peuples[0], *reversed(base_peuples[1:]))
    variants = [base_peuples, mir] + [
        base_peuples[i:] + base_peuples[:i] for i in range(1, len(base_peuples))
    ]
    sc = GameScenario.generate(8419)
    ref_snap = None
    ref_res = None
    for idx, peuples in enumerate(variants):
        cfg = GameConfig(peuples=peuples, **opts)  # type: ignore[arg-type]
        st = GameState(cfg)
        res = play_game(
            st,
            sc,
            make_agent(bot_kind, bot_seed=409),
            check_invariants=True,
        )
        snap = _universal_board_snap(st)
        if idx == 0:
            ref_snap = snap
            ref_res = res
        else:
            assert res == ref_res, (
                f"{bot_kind} divergence de résultat sur {peuples} ({opts})"
            )
            assert snap == ref_snap, (
                f"{bot_kind} divergence de plateau sur {peuples} ({opts})"
            )


def _build_coeur_super_recul_state(
    *, tour: int, parade_super_recul: bool
) -> tuple[GameState, int, int]:
    """État Vague 2 contrôlé : Cœur (rang 5) déjà à defense == seuil avec parcelle 4 boisée derrière."""
    cfg = GameConfig(
        peuples=("M", "R", "O", "H"),
        parade_super_recul=parade_super_recul,
    )
    st = GameState(cfg)
    st.tour = tour
    st.etape = "2_POSE"
    st.wave = 2
    st.hands = [1, 0, 0, 0]
    st.wave1_available = [False] * 4
    st.wave2_available = [True, False, False, False]
    st.duel_en_reserve = False

    for ts in st.tiles.values():
        ts.status = STATUS_EN_REPOUSSE
        ts.repousse_epuisee = True

    s_m = 0
    s_h = 3
    # Bulldozer M déjà sur le Cœur (rang 5), avec la parcelle 4 encore boisée derrière lui
    bu_m = st.rayons[s_m].bulldozer
    bu_m.pos = 5
    p_m_bu = machine_piece("M", MACHINE_BULLDOZER)
    col_m = _find_col_with_tactic(st, TAC_DEVANT)
    tac_m = st.tactic_at(col_m)
    p_coeur = st.rayons[s_m].parcelles[4]
    assert st.rayons[s_m].parcelles[3].est_boisee_non_couverte
    seuil_m = max(1, p_coeur.chiffre_grave + tac_m.mod_seuil)
    p_coeur.insectes = seuil_m
    st.reserve_insectes = max(0, st.reserve_insectes - seuil_m)

    # Menace secondaire déterministe : 1 souche menacée à gap == 1 sur le rayon H
    col_h = _find_col_with_tactic(st, TAC_SUR_PLACE)
    tac_h = st.tactic_at(col_h)
    ab_h = st.rayons[s_h].abatteuse
    ab_h.pos = 2
    p_h_ab = machine_piece("H", MACHINE_ABATTEUSE)
    p_sec = st.rayons[s_h].parcelles[1]
    p_sec.arbres_debout = 0
    p_sec.souches = 1
    seuil_h = max(1, p_sec.chiffre_grave + tac_h.mod_seuil)
    if seuil_h > 1:
        p_sec.defenseurs = [s_h] * (seuil_h - 1)

    st.seat_draws[s_m] = SeatDrawState(drawn_piece=p_m_bu, dice=(col_m,))
    st.seat_draws[s_h] = SeatDrawState(drawn_piece=p_h_ab, dice=(col_h,))
    st.bag = [
        bp
        for bp in st.bag
        if bp.piece_id not in (p_m_bu.piece_id, p_h_ab.piece_id)
    ]
    st.paravents_ouverts = True
    audit_invariants(st)
    return (st, s_m, 5)


@pytest.mark.parametrize("bot_kind", ["B3_ATTENTIF", "B4_EXPERT"])
def test_valorisation_seuil_plus_un_parade_super_recul_tour3_vs_tour7(
    bot_kind: str,
) -> None:
    """Au Tour 3 sous parade_super_recul, B3 et B4 investissent seuil+1 pour chasser la machine du Cœur ; nul au Tour 7."""
    st_t3, s_m, target_m = _build_coeur_super_recul_state(
        tour=3, parade_super_recul=True
    )
    assert prime_recul_super_parade(st_t3.config, 3, st_t3.rayons[s_m], 5) > 0.0
    obs_t3 = st_t3.make_observation(s_m)
    legal_t3 = tuple(
        a for a in list_legal_wave_actions(st_t3, s_m, wave=2) if a[0] == "FORET"
    )
    chosen_t3 = make_agent(bot_kind, bot_seed=73).choose_wave_action(
        obs_t3, legal_t3, wave=2
    )
    assert chosen_t3 == ("FORET", s_m, target_m, False), (
        f"{bot_kind} devrait investir seuil+1 sur le Cœur au Tour 3 sous parade_super_recul, obtenu {chosen_t3}"
    )

    # Tour 7 : gain de recul strictement nul -> préférer sauver la souche secondaire
    st_t7, s_m7, target_m7 = _build_coeur_super_recul_state(
        tour=7, parade_super_recul=True
    )
    assert prime_recul_super_parade(st_t7.config, 7, st_t7.rayons[s_m7], 5) == 0.0
    obs_t7 = st_t7.make_observation(s_m7)
    legal_t7 = tuple(
        a for a in list_legal_wave_actions(st_t7, s_m7, wave=2) if a[0] == "FORET"
    )
    chosen_t7 = make_agent(bot_kind, bot_seed=73).choose_wave_action(
        obs_t7, legal_t7, wave=2
    )
    assert chosen_t7 != ("FORET", s_m7, target_m7, False), (
        f"{bot_kind} ne devrait ajouter aucun bonus de recul au Tour 7, obtenu {chosen_t7}"
    )

    # Tour 3 avec parade_super_recul=False : aucune raison de sur-défendre
    st_off, s_mo, target_mo = _build_coeur_super_recul_state(
        tour=3, parade_super_recul=False
    )
    obs_off = st_off.make_observation(s_mo)
    legal_off = tuple(
        a for a in list_legal_wave_actions(st_off, s_mo, wave=2) if a[0] == "FORET"
    )
    chosen_off = make_agent(bot_kind, bot_seed=73).choose_wave_action(
        obs_off, legal_off, wave=2
    )
    assert chosen_off != ("FORET", s_mo, target_mo, False)


def test_b3_reconnait_auras_passives_atele_termitiere_guepier_et_frein_toucan() -> None:
    """Vérifie sur états contrôlés que B3_ATTENTIF exploite atele_coeur, permutation_16_19, guepier_sur_place et toucan_frein."""
    # 1) atele_coeur (#03 actif sur M-O) : Cœur M (seuil 4) avec 2 Insectes et 1 seul Défenseur restant à toute l'équipe
    for flag in (False, True):
        cfg = GameConfig(peuples=("M", "O", "H", "I"), atele_coeur=flag)
        st = GameState(cfg)
        st.tour = 3
        st.etape = "2_POSE"
        st.wave = 2
        st.hands = [1, 0, 0, 0]
        st.wave1_available = [False] * 4
        st.wave2_available = [True, False, False, False]
        st.duel_en_reserve = False
        for tid, ts in st.tiles.items():
            ts.status = STATUS_ACTIF if tid == "#03" else STATUS_EN_REPOUSSE
            ts.repousse_epuisee = True
        col_d = _find_col_with_tactic(st, TAC_DEVANT)
        st.rayons[0].abatteuse.pos = 4  # avance de 1 -> Cœur (rang 5, chiffre 4, seuil 4)
        st.rayons[0].parcelles[4].insectes = 2
        st.reserve_insectes -= 2
        # Menace secondaire atteignable à 1 pion sur H (rang 2, seuil 1)
        st.rayons[2].abatteuse.pos = 1
        p_m = machine_piece("M", MACHINE_ABATTEUSE)
        p_h = machine_piece("H", MACHINE_ABATTEUSE)
        st.seat_draws[0] = SeatDrawState(drawn_piece=p_m, dice=(col_d,))
        st.seat_draws[2] = SeatDrawState(drawn_piece=p_h, dice=(col_d,))
        st.bag = [bp for bp in st.bag if bp.piece_id not in (p_m.piece_id, p_h.piece_id)]
        st.paravents_ouverts = True
        audit_invariants(st)
        legal = tuple(a for a in list_legal_wave_actions(st, 0, wave=2) if a[0] == "FORET")
        ch = make_agent("B3_ATTENTIF", bot_seed=11).choose_wave_action(
            st.make_observation(0), legal, wave=2
        )
        if flag:
            assert ch == ("FORET", 0, 5, False)
        else:
            assert ch == ("FORET", 2, 2, False)

    # 2) permutation_16_19 (#16 actif sur I-M) : parcelle rang 4 (chiffre 3, seuil 3) avec 1 Insecte et 1 seul Défenseur restant
    for flag in (False, True):
        cfg = GameConfig(peuples=("M", "O", "H", "I"), permutation_16_19=flag)
        st = GameState(cfg)
        st.tour = 3
        st.etape = "2_POSE"
        st.wave = 2
        st.hands = [1, 0, 0, 0]
        st.wave1_available = [False] * 4
        st.wave2_available = [True, False, False, False]
        st.duel_en_reserve = False
        for tid, ts in st.tiles.items():
            ts.status = STATUS_ACTIF if tid == "#16" else STATUS_EN_REPOUSSE
            ts.repousse_epuisee = True
        if "#16" in st.tiles:
            st.tiles["#16"].nid_pos = (0, 4)
            st.rayons[0].parcelles[3].nid_id = "#16"
        col_d = _find_col_with_tactic(st, TAC_DEVANT)
        st.rayons[0].bulldozer.pos = 3  # avance de 1 -> rang 4 (chiffre 3, seuil 3)
        st.rayons[0].parcelles[3].insectes = 1
        st.reserve_insectes -= 1
        # Rendre rang 4 critique (derniers arbres debout du rayon M) face à une parade simple sur O (rang 2, seuil 1)
        for idx_p in (0, 1, 2, 4):
            st.rayons[0].parcelles[idx_p].arbres_debout = 0
            st.rayons[0].parcelles[idx_p].souches = 1
        st.rayons[1].abatteuse.pos = 1
        p_m = machine_piece("M", MACHINE_BULLDOZER)
        p_o = machine_piece("O", MACHINE_ABATTEUSE)
        st.seat_draws[0] = SeatDrawState(drawn_piece=p_m, dice=(col_d,))
        st.seat_draws[1] = SeatDrawState(drawn_piece=p_o, dice=(col_d,))
        st.bag = [bp for bp in st.bag if bp.piece_id not in (p_m.piece_id, p_o.piece_id)]
        st.paravents_ouverts = True
        audit_invariants(st)
        legal = tuple(a for a in list_legal_wave_actions(st, 0, wave=2) if a[0] == "FORET")
        ch = make_agent("B3_ATTENTIF", bot_seed=11).choose_wave_action(
            st.make_observation(0), legal, wave=2
        )
        if flag:
            assert ch == ("FORET", 0, 4, False)
        else:
            assert ch == ("FORET", 1, 2, False)

    # 3) guepier_sur_place (#18 actif sur I-O) : Cœur O (rang 5, chiffre 4, 0 Insecte) sous SUR_PLACE avec défense 3 et 1 seul pion en main
    for flag in (False, True):
        cfg = GameConfig(peuples=("M", "I", "O", "H"), guepier_sur_place=flag)
        st = GameState(cfg)
        assert "#18" in st.tiles
        st.tour = 3
        st.etape = "2_POSE"
        st.wave = 2
        st.hands = [0, 0, 1, 0]
        st.wave1_available = [False] * 4
        st.wave2_available = [False, False, True, False]
        st.duel_en_reserve = False
        for tid, ts in st.tiles.items():
            ts.status = STATUS_ACTIF if tid == "#18" else STATUS_EN_REPOUSSE
            ts.repousse_epuisee = True
        col_sp = _find_col_with_tactic(st, TAC_SUR_PLACE)
        col_d = _find_col_with_tactic(st, TAC_DEVANT)
        st.rayons[2].abatteuse.pos = 5  # SUR_PLACE sur Cœur O (sans Insecte !) : seuil 4 si guepier_sur_place, 5 sinon
        st.rayons[2].parcelles[4].defenseurs = [0, 1, 3]  # cur_def = 3
        st.rayons[3].abatteuse.pos = 1  # DEVANT sur H -> rang 2, seuil 1
        p_o = machine_piece("O", MACHINE_ABATTEUSE)
        p_h = machine_piece("H", MACHINE_ABATTEUSE)
        st.seat_draws[2] = SeatDrawState(drawn_piece=p_o, dice=(col_sp,))
        st.seat_draws[3] = SeatDrawState(drawn_piece=p_h, dice=(col_d,))
        st.bag = [bp for bp in st.bag if bp.piece_id not in (p_o.piece_id, p_h.piece_id)]
        st.paravents_ouverts = True
        audit_invariants(st)
        legal = tuple(a for a in list_legal_wave_actions(st, 2, wave=2) if a[0] == "FORET")
        ch = make_agent("B3_ATTENTIF", bot_seed=11).choose_wave_action(
            st.make_observation(2), legal, wave=2
        )
        if flag:
            assert ch == ("FORET", 2, 5, False)
        else:
            assert ch == ("FORET", 3, 2, False)

    # 4) toucan_frein (#05 actif sur O-R) : machine O en pos 2 sous AU_LOIN -> frappe rang 3 (+1) au lieu de rang 4 (+2)
    for flag in (False, True):
        cfg = GameConfig(peuples=("M", "R", "O", "H"), toucan_frein=flag)
        st = GameState(cfg)
        assert "#05" in st.tiles
        st.tour = 2
        st.etape = "2_POSE"
        st.wave = 2
        st.hands = [0, 0, 1, 0]
        st.wave1_available = [False] * 4
        st.wave2_available = [False, False, True, False]
        for tid, ts in st.tiles.items():
            ts.status = STATUS_ACTIF if tid == "#05" else STATUS_EN_REPOUSSE
            ts.repousse_epuisee = True
        col_al = _find_col_with_tactic(st, TAC_AU_LOIN)
        st.rayons[2].abatteuse.pos = 2
        # Seuil en rang 3 sous AU_LOIN (-1) = max(1, 2 - 1) = 1 ; en rang 4 sous AU_LOIN (-1) = max(1, 3 - 1) = 2 (mettre 1 défenseur en rang 4 pour que gap == 1 aussi sans frein)
        st.rayons[2].parcelles[3].defenseurs = [0]
        p_o = machine_piece("O", MACHINE_ABATTEUSE)
        st.seat_draws[2] = SeatDrawState(drawn_piece=p_o, dice=(col_al,))
        st.bag = [bp for bp in st.bag if bp.piece_id != p_o.piece_id]
        st.paravents_ouverts = True
        audit_invariants(st)
        legal = tuple(a for a in list_legal_wave_actions(st, 2, wave=2) if a[0] == "FORET")
        ch = make_agent("B3_ATTENTIF", bot_seed=11).choose_wave_action(
            st.make_observation(2), legal, wave=2
        )
        if flag:
            assert ch == ("FORET", 2, 3, False)
        else:
            assert ch == ("FORET", 2, 4, False)


@pytest.mark.parametrize("bot_kind", ["B3_ATTENTIF", "B4_EXPERT"])
def test_eclosion_permutee_19_cible_parcelle_avec_insecte_et_double_glissement_ibijau(
    bot_kind: str,
) -> None:
    """Vérifie le placement de #19 sur une parcelle déjà munie d'1 Insecte sous permutation_16_19, et le ciblage à 2 glissements sous ibijau_double_glisse."""
    # 1) Éclosion permutée : #19 (I ▸ H) devient ECLOSION et cible la parcelle portant déjà 1 Insecte pour essaimer dans la Clairière
    cfg_nid = GameConfig(
        peuples=("M", "E", "I", "H"),
        permutation_16_19=True,
        insectes_depart_2=False,
    )
    st_nid = GameState(cfg_nid)
    st_nid.tour = 2
    st_nid.paravents_ouverts = True
    s_ins = cfg_nid.seat_of("I")
    s_hum = cfg_nid.seat_of("H")
    assert s_ins is not None and s_hum is not None
    # Avec 1 seul Insecte initial en NORMAL, la parcelle index 1 (rang 2) du rayon I porte l'Insecte initial
    assert st_nid.rayons[s_ins].parcelles[1].insectes == 1
    assert st_nid.reserve_insectes >= 1
    st_nid.tiles["#19"].occupants = [s_ins, s_hum]
    st_nid.etape = "3_CONSTRUCTIONS"
    init_concertation_stepper(st_nid, "3_CONSTRUCTIONS")
    dec_nid = query_concertation_decision(st_nid)
    assert dec_nid is not None
    assert dec_nid.context == "STEP3_NID_PARCEL"
    assert dec_nid.tile_id == "#19"

    agent_nid = make_agent(bot_kind, bot_seed=53)
    obs_nid = st_nid.make_observation(dec_nid.seat)
    chosen_parcel = agent_nid.choose_option(
        obs_nid, dec_nid.context, dec_nid.tile_id, dec_nid.choices
    )
    assert chosen_parcel == ("PARCELLE", s_ins, 2), (
        f"{bot_kind} devrait placer #19 sur la parcelle (rayon I, rang 2) munie d'1 Insecte pour essaimer, obtenu {chosen_parcel}"
    )

    # 2) Double Glissement (#12 O ▸ E) : deux Rêves actifs armés en col 4 et col 6 (sas), machine menaçante en col 3.
    # À 1 glissement (défaut), le Rêve en col 4 glisse en col 3 et étouffe la machine ;
    # À 2 glissements (ibijau_double_glisse=True), le Rêve en col 4 dépasserait vers col 2, tandis que le Rêve du sas (col 6)
    # glisse en 2 pas (6 -> 5 -> 3 en sautant col 4) directement sur la machine en col 3 !
    for double_glisse in (False, True):
        cfg_g = GameConfig(
            peuples=("M", "O", "E", "H"),
            ibijau_double_glisse=double_glisse,
        )
        st_g = GameState(cfg_g)
        st_g.tour = 3
        st_g.paravents_ouverts = True
        for ts in st_g.tiles.values():
            ts.status = STATUS_EN_REPOUSSE
            ts.repousse_epuisee = True

        # Activer #12 (O ▸ E) avec 1 Défenseur, et deux Rêves actifs armés (2 Défenseurs chacun)
        reves_ids = [
            tid
            for tid in cfg_g.active_tiles
            if tid not in ("#12",)
            and st_g.tiles[tid].tile_id in cfg_g.active_tiles
        ]
        from engine.catalog import CATALOG_30_TILES, FAMILLE_REVE

        active_reves = [
            tid for tid in reves_ids if CATALOG_30_TILES[tid].famille == FAMILLE_REVE
        ]
        assert len(active_reves) >= 2
        r_col4, r_sas6 = active_reves[0], active_reves[1]

        st_g.tiles["#12"].status = STATUS_ACTIF
        st_g.tiles["#12"].occupants = [1]

        st_g.tiles[r_col4].status = STATUS_ACTIF
        st_g.tiles[r_col4].reve_col = 4
        st_g.tiles[r_col4].occupants = [0, 2]

        st_g.tiles[r_sas6].status = STATUS_ACTIF
        st_g.tiles[r_sas6].reve_col = 6
        st_g.tiles[r_sas6].occupants = [1, 3]

        # Machine active non anneautée sur la colonne 3 menaçant directement le Cœur M
        ab_m = st_g.rayons[0].abatteuse
        ab_m.pos = 5
        ab_m.track_col = 3
        p_m_ab = machine_piece("M", MACHINE_ABATTEUSE)
        st_g.bag = [bp for bp in st_g.bag if bp.piece_id != p_m_ab.piece_id]
        st_g.hands = [0, 0, 0, 0]
        st_g.etape = "4A_ENGAGEMENT"
        init_concertation_stepper(st_g, "4A_ENGAGEMENT")
        dec_g = query_concertation_decision(st_g)
        assert dec_g is not None
        assert dec_g.context == "STEP4A3_IBIJAU"

        agent_g = make_agent(bot_kind, bot_seed=53)
        obs_g = st_g.make_observation(dec_g.seat)
        chosen_glide = agent_g.choose_option(
            obs_g, dec_g.context, dec_g.tile_id, dec_g.choices
        )
        expected_reve = r_sas6 if double_glisse else r_col4
        assert chosen_glide == ("GLISSER", expected_reve), (
            f"Sous ibijau_double_glisse={double_glisse}, {bot_kind} devait cibler {expected_reve}, obtenu {chosen_glide}"
        )


def test_pose_muette_double_glissement_et_nid_bastion_16_et_maintien_rempart() -> None:
    """Vérifie la valorisation à la pose sur Gardien à 2 glissements, le placement bastion de #16 et la rétention en 5.A."""
    from bots.agents import AttentiveCoreAgent
    from engine.catalog import CATALOG_30_TILES, FAMILLE_REVE
    from engine.core import list_accalmie_actions

    # 1) Pose muette Vague 2 sur #12 : un Rêve armé au sas (col 6) peut atteindre en 2 glissements une machine en col 4
    scores_pose: dict[bool, float] = {}
    for double_glisse in (False, True):
        cfg = GameConfig(
            peuples=("M", "O", "E", "H"),
            ibijau_double_glisse=double_glisse,
        )
        st = GameState(cfg)
        st.tour = 3
        st.etape = "2_POSE"
        st.wave = 2
        st.hands = [0, 1, 0, 0]
        st.wave1_available = [False] * 4
        st.wave2_available = [False, True, False, False]
        for ts in st.tiles.values():
            ts.status = STATUS_EN_REPOUSSE
            ts.repousse_epuisee = True
        r_sas = next(
            tid
            for tid in cfg.active_tiles
            if CATALOG_30_TILES[tid].famille == FAMILLE_REVE
        )
        st.tiles["#12"].status = STATUS_ACTIF
        st.tiles[r_sas].status = STATUS_ACTIF
        st.tiles[r_sas].reve_col = 6
        st.tiles[r_sas].occupants = [0, 2]
        st.rayons[0].abatteuse.pos = 5
        p_m = machine_piece("M", MACHINE_ABATTEUSE)
        st.seat_draws[1] = SeatDrawState(drawn_piece=p_m, dice=(4,))
        st.bag = [bp for bp in st.bag if bp.piece_id != p_m.piece_id]
        audit_invariants(st)
        obs = st.make_observation(1)
        b3 = AttentiveCoreAgent(bot_seed=19)
        scores_pose[double_glisse] = b3._probe_tile_special_value(obs, "#12")
    assert scores_pose[True] > scores_pose[False] + 0.5

    # 2) Nid bastion #16 sous permutation_16_19=True : préfère une parcelle défendue/menacée SANS Insecte
    cfg_b = GameConfig(
        peuples=("M", "O", "H", "I"),
        permutation_16_19=True,
        build_end_of_turn=False,
    )
    st_b = GameState(cfg_b)
    st_b.tour = 2
    st_b.paravents_ouverts = True
    s_m = 0
    s_i = 3
    # Rang 2 de I a déjà 1 Insecte ; rang 4 de M est juste devant les 2 machines en pos 3 et a 0 Insecte
    st_b.rayons[s_m].abatteuse.pos = 3
    st_b.rayons[s_m].bulldozer.pos = 3
    st_b.rayons[s_m].parcelles[3].defenseurs = [s_m]
    st_b.tiles["#16"].occupants = [s_i, s_m]
    st_b.etape = "3_CONSTRUCTIONS"
    init_concertation_stepper(st_b, "3_CONSTRUCTIONS")
    dec_b = query_concertation_decision(st_b)
    assert dec_b is not None and dec_b.tile_id == "#16"
    for bot_k in ("B3_ATTENTIF", "B4_EXPERT"):
        ch_b = make_agent(bot_k, bot_seed=31).choose_option(
            st_b.make_observation(dec_b.seat),
            dec_b.context,
            dec_b.tile_id,
            dec_b.choices,
        )
        assert ch_b == ("PARCELLE", s_m, 4)

    # 3) Rétention active en 5.A : un rempart continu Volet 3B sous pression n'est pas enraciné prématurément au Tour 2
    cfg_acc = GameConfig(peuples=("M", "R", "O", "H"), caiman_recul=True)
    st_acc = GameState(cfg_acc)
    st_acc.tour = 2
    st_acc.etape = "5A_ACCALMIE"
    st_acc.paravents_ouverts = True
    st_acc.tiles["#01"].status = STATUS_ACTIF
    st_acc.rayons[1].abatteuse.pos = 4
    st_acc.rayons[0].bulldozer.pos = 4
    st_acc.rayons[1].parcelles[3].defenseurs = [1]
    audit_invariants(st_acc)
    legal_acc = list_accalmie_actions(st_acc, 1)
    assert any(a[0] == "ENRACINER" and a[1] == "#01" for a in legal_acc)
    ch_acc = make_agent("B3_ATTENTIF", bot_seed=29).choose_accalmie_action(
        st_acc.make_observation(1), legal_acc
    )
    assert not (ch_acc[0] == "ENRACINER" and ch_acc[1] == "#01")


def test_zero_placebo_options_absentes() -> None:
    """Contrôle anti-placebo strict : 0.00 écart tour par tour quand la tuile d'une option est absente."""
    import ast
    import re
    from pathlib import Path
    from typing import Any

    # 1) Garde AST : zéro identifiant #\d\d dans bots/*.py
    bots_dir = Path(__file__).resolve().parent.parent / "bots"
    tile_re = re.compile(r"#\d\d")
    for py_f in sorted(bots_dir.glob("*.py")):
        tree = ast.parse(py_f.read_text(encoding="utf-8"), filename=py_f.as_posix())
        for node in ast.walk(tree):
            if isinstance(node, ast.Constant) and isinstance(node.value, str):
                assert tile_re.search(node.value) is None, f"ID tuile interdit dans {py_f}"

    class _DecisionLogger:
        def __init__(self, inner: Any) -> None:
            self.inner = inner
            self.decisions: list[tuple[Any, ...]] = []

        def choose_wave_action(self, obs: Any, legal_actions: Any, *, wave: int) -> Any:
            res = self.inner.choose_wave_action(obs, legal_actions, wave=wave)
            self.decisions.append(("WAVE", obs.tour, wave, obs.observer_peuple, res))
            return res

        def choose_wave2_lock(self, obs: Any, chosen_action: Any, legal_actions: Any) -> bool:
            lock_fn = getattr(self.inner, "choose_wave2_lock", None)
            res = True if lock_fn is None else bool(lock_fn(obs, chosen_action, legal_actions))
            self.decisions.append(("LOCK", obs.tour, obs.observer_peuple, res))
            return res

        def choose_oiseaux_die(self, obs: Any, piece: Any, dice: Any) -> int:
            res = int(self.inner.choose_oiseaux_die(obs, piece, dice))
            self.decisions.append(("DIE", obs.tour, bool(obs.tentative_wave2), res))
            return res

        def choose_order(self, obs: Any, context: str, items: Any) -> Any:
            res = self.inner.choose_order(obs, context, items)
            self.decisions.append(("ORDER", obs.tour, context, res))
            return res

        def choose_option(self, obs: Any, context: str, tile_id: str, options: Any) -> Any:
            res = self.inner.choose_option(obs, context, tile_id, options)
            self.decisions.append(("OPTION", obs.tour, context, tile_id, res))
            return res

        def choose_accalmie_action(self, obs: Any, legal_actions: Any) -> Any:
            res = self.inner.choose_accalmie_action(obs, legal_actions)
            self.decisions.append(("ACCALMIE", obs.tour, obs.observer_peuple, res))
            return res

    # 2) Non-placebo strict (décisions tour par tour, empreintes pas-à-pas et état final)
    placebo_cases: tuple[tuple[tuple[str, ...], str, str], ...] = (
        (("M", "R", "O", "H"), "#12", "ibijau_double_glisse"),  # frontière O-E absente
        (("M", "O", "H", "E"), "#01", "caiman_recul"),          # frontière R-M absente
        (("M", "R", "H", "E"), "#03", "atele_coeur"),           # frontière M-O absente
    )
    sc = GameScenario.generate(20261226)
    for peuples, absent_tid, flag_name in placebo_cases:
        cfg_base = GameConfig(peuples=peuples, continue_after_triomphe=True)
        assert absent_tid not in cfg_base.active_tiles
        cfg_off = GameConfig(
            peuples=peuples,
            continue_after_triomphe=True,
            **{flag_name: False},  # type: ignore[arg-type]
        )
        cfg_on = GameConfig(
            peuples=peuples,
            continue_after_triomphe=True,
            **{flag_name: True},  # type: ignore[arg-type]
        )
        for bot_kind in ("B3_ATTENTIF", "B4_EXPERT"):
            fps_off: list[str] = []
            fps_on: list[str] = []
            log_off = _DecisionLogger(make_agent(bot_kind, bot_seed=701))
            log_on = _DecisionLogger(make_agent(bot_kind, bot_seed=701))

            st_off = GameState(cfg_off)
            res_off = play_game(
                st_off,
                sc,
                log_off,
                check_invariants=True,
                invariant_hook=lambda _l, s, acc=fps_off: acc.append(s.fingerprint()),
            )

            st_on = GameState(cfg_on)
            res_on = play_game(
                st_on,
                sc,
                log_on,
                check_invariants=True,
                invariant_hook=lambda _l, s, acc=fps_on: acc.append(s.fingerprint()),
            )

            assert log_off.decisions == log_on.decisions, (
                f"Écart placebo sur décisions ({bot_kind}, {flag_name}, table {peuples})"
            )
            assert fps_off == fps_on, (
                f"Écart placebo sur empreintes tour par tour ({bot_kind}, {flag_name}, table {peuples})"
            )
            assert res_off == res_on
            assert st_off.fingerprint() == st_on.fingerprint()

    # 3) Invariance chirale et rotationnelle stricte (0.000) sur GameConfig() par défaut
    base_p = ("M", "R", "O", "I")
    variants = [
        base_p,
        (base_p[0], *reversed(base_p[1:])),
        base_p[1:] + base_p[:1],
    ]
    for bot_kind in ("B3_ATTENTIF", "B4_EXPERT"):
        snaps: list[tuple[object, ...]] = []
        for p_v in variants:
            st_v = GameState(GameConfig(peuples=p_v))
            res_v = play_game(
                st_v,
                sc,
                make_agent(bot_kind, bot_seed=701),
                check_invariants=True,
            )
            snaps.append((res_v, _universal_board_snap(st_v)))
        assert snaps[0] == snaps[1] == snaps[2]
