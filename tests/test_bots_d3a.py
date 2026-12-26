"""Tests comportementaux et d'invariance des bots pour le Volet 3A (zéro code par tuile)."""

from __future__ import annotations

import pytest

from bots import make_agent
from bots.agents import AttentiveCoreAgent
from bots.valuation import evaluate_state
from engine import (
    MACHINE_ABATTEUSE,
    MACHINE_BULLDOZER,
    STATUS_EN_REPOUSSE,
    UNIVERSAL_RANK,
    GameConfig,
    GameScenario,
    GameState,
    audit_invariants,
    list_legal_wave_actions,
    machine_piece,
    play_game,
)
from engine.core import apply_accalmie_action, list_accalmie_actions
from engine.state import SeatDrawState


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


def test_socle_par_defaut_volet_3a_gameconfig() -> None:
    cfg = GameConfig(peuples=("M", "H", "O", "E"))
    assert cfg.parade_maintien is True
    assert cfg.parade_couche == "aucun"
    assert cfg.profil_piste == "1-1-2-3-4"


@pytest.mark.parametrize(
    "opts",
    [
        {},
        {
            "parade_maintien": True,
            "parade_couche": "super",
            "profil_piste": "1-2-2-3-3",
        },
        {
            "parade_maintien": False,
            "parade_couche": "toute",
            "profil_piste": "2-2-2-2-3",
        },
    ],
)
@pytest.mark.parametrize("bot_kind", ["B3_ATTENTIF", "B4_EXPERT"])
def test_bots_invariance_chirale_et_rotationnelle_d3a(
    opts: dict[str, object], bot_kind: str
) -> None:
    base = ("M", "H", "O", "E")
    mir = (base[0], *reversed(base[1:]))
    variants = [base, mir] + [base[i:] + base[:i] for i in range(1, len(base))]
    sc = GameScenario.generate(7331)
    ref_snap = None
    ref_res = None
    for idx, peuples in enumerate(variants):
        cfg = GameConfig(peuples=peuples, **opts)  # type: ignore[arg-type]
        if not opts:
            assert cfg.parade_maintien is True
            assert cfg.parade_couche == "aucun"
            assert cfg.profil_piste == "1-1-2-3-4"
        st = GameState(cfg)
        res = play_game(
            st,
            sc,
            make_agent(bot_kind, bot_seed=303),
            check_invariants=True,
        )
        snap = _universal_board_snap(st)
        if idx == 0:
            ref_snap = snap
            ref_res = res
        else:
            assert res == ref_res, (
                f"{bot_kind} result divergence on {peuples} with {opts}"
            )
            assert snap == ref_snap, (
                f"{bot_kind} board divergence on {peuples} with {opts}"
            )


@pytest.mark.parametrize("bot_kind", ["B3_ATTENTIF", "B4_EXPERT"])
def test_zero_defense_fantome_sur_machine_couchee(bot_kind: str) -> None:
    """Un joueur ayant pioché une machine déjà couchée ne défend pas sa parcelle fantôme."""
    cfg = GameConfig(
        peuples=("M", "R", "O", "H"),
        parade_maintien=False,
        parade_couche="super",
    )
    st = GameState(cfg)
    st.tour = 3
    st.etape = "2_POSE"
    st.wave = 2
    st.hands = [1, 0, 0, 0]
    st.wave1_available = [False] * 4
    st.wave2_available = [True, False, False, False]

    # Les tuiles sont déjà en repousse pour isoler le choix forestier.
    for ts in st.tiles.values():
        ts.status = STATUS_EN_REPOUSSE

    # M détient le jeton de son propre Bulldozer COUCHÉ, placé devant une parcelle critique
    s_m = 0
    s_r = 1
    bu_m = st.rayons[s_m].bulldozer
    bu_m.pos = 5
    bu_m.couchee = True
    bu_m.track_col = 0
    p_m_couchee = machine_piece("M", MACHINE_BULLDOZER)

    # R a une Abatteuse debout révélée par paravent ouvert à gap=1 (retirer le piège initial R)
    ab_r = st.rayons[s_r].abatteuse
    ab_r.pos = 1
    ab_r.couchee = False
    p_r_ab = machine_piece("R", MACHINE_ABATTEUSE)
    col_r = 1
    tac_r = st.tactic_at(col_r)
    target_r = ab_r.pos
    for _ in range(max(0, tac_r.avance)):
        nxt = next(
            (
                rg
                for rg in range(target_r + 1, 6)
                if st.rayons[s_r].parcelles[rg - 1].est_boisee_non_couverte
            ),
            None,
        )
        if nxt is None:
            break
        target_r = nxt
    st.rayons[s_r].parcelles[target_r - 1].piege = False
    st.reserve_pieges += 1
    seuil_r = max(
        1, st.rayons[s_r].parcelles[target_r - 1].chiffre_grave + tac_r.mod_seuil
    )
    # Mettre exactement seuil_r - 1 de défense (gap == 1) sur le rayon R
    if seuil_r > 1:
        st.rayons[s_r].parcelles[target_r - 1].defenseurs = [s_r] * (seuil_r - 1)

    st.seat_draws[s_m] = SeatDrawState(drawn_piece=p_m_couchee, dice=())
    st.seat_draws[s_r] = SeatDrawState(drawn_piece=p_r_ab, dice=(col_r,))
    st.bag = [
        bp
        for bp in st.bag
        if bp.piece_id not in (p_m_couchee.piece_id, p_r_ab.piece_id)
    ]
    st.paravents_ouverts = True
    audit_invariants(st)

    obs = st.make_observation(s_m)
    legal = list_legal_wave_actions(st, s_m, wave=2)
    agent = make_agent(bot_kind, bot_seed=17)
    chosen = agent.choose_wave_action(obs, legal, wave=2)

    assert chosen[0] == "FORET"
    assert (int(chosen[1]), int(chosen[2])) == (s_r, target_r), (
        f"{bot_kind} aurait dû défendre la vraie menace {(s_r, target_r)}, pas {chosen}"
    )


def _build_super_parade_state(
    *, tour: int, parade_couche: str
) -> tuple[GameState, int, int]:
    """Construit un état Vague 2 contrôlé comparant seuil+1 sur (0, target_m) à un salut 1 arbre."""
    cfg = GameConfig(
        peuples=("M", "R", "O", "H"),
        parade_maintien=False,
        parade_couche=parade_couche,
    )
    st = GameState(cfg)
    st.tour = tour
    st.etape = "2_POSE"
    st.wave = 2
    st.hands = [1, 0, 0, 0]
    st.wave1_available = [False] * 4
    st.wave2_available = [True, False, False, False]
    st.duel_en_reserve = False

    # Toutes les tuiles sont en repousse sans place utile de duo, pour isoler l'arbitrage FORET
    for ts in st.tiles.values():
        ts.status = STATUS_EN_REPOUSSE
        ts.repousse_epuisee = True

    s_m = 0
    s_h = 3
    bu_m = st.rayons[s_m].bulldozer
    bu_m.pos = 2
    bu_m.couchee = False
    p_m_bu = machine_piece("M", MACHINE_BULLDOZER)
    col_m = 1
    tac_m = st.tactic_at(col_m)
    target_m = bu_m.pos
    for _ in range(max(0, tac_m.avance)):
        nxt = next(
            (
                rg
                for rg in range(target_m + 1, 6)
                if st.rayons[s_m].parcelles[rg - 1].est_boisee_non_couverte
            ),
            None,
        )
        if nxt is None:
            break
        target_m = nxt
    p_tgt = st.rayons[s_m].parcelles[target_m - 1]
    seuil_m = max(1, p_tgt.chiffre_grave + tac_m.mod_seuil)
    # Exactement `seuil_m` défenseurs (via insectes pour garder les mains propres)
    p_tgt.insectes = seuil_m
    st.reserve_insectes = max(0, st.reserve_insectes - seuil_m)

    # Menace secondaire déterministe : 1 souche détruite définitivement (1 point final exactement)
    # -> supérieure à 0 au Tour 7 (évite l'ex-aequo), inférieure à prime_couche au Tour 2.
    col_h = 6  # SUR_PLACE (avance=0, mod_seuil=+1)
    tac_h = st.tactic_at(col_h)
    ab_h = st.rayons[s_h].abatteuse
    ab_h.pos = 2
    ab_h.couchee = False
    p_h_ab = machine_piece("H", MACHINE_ABATTEUSE)
    target_h = ab_h.pos
    for _ in range(max(0, tac_h.avance)):
        nxt = next(
            (
                rg
                for rg in range(target_h + 1, 6)
                if st.rayons[s_h].parcelles[rg - 1].est_boisee_non_couverte
            ),
            None,
        )
        if nxt is None:
            break
        target_h = nxt
    p_sec = st.rayons[s_h].parcelles[target_h - 1]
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
    return (st, s_m, target_m)


@pytest.mark.parametrize("bot_kind", ["B3_ATTENTIF", "B4_EXPERT"])
def test_investissement_seuil_plus_un_super_parade_tour2_vs_tour7(
    bot_kind: str,
) -> None:
    # Tour 2 sous "super" : investir le pion qui fait passer la défense à seuil + 1
    st_t2, s_m, target_m = _build_super_parade_state(tour=2, parade_couche="super")
    obs_t2 = st_t2.make_observation(s_m)
    legal_t2 = [
        a
        for a in list_legal_wave_actions(st_t2, s_m, wave=2)
        if a[0] == "FORET"
    ]
    chosen_t2 = make_agent(bot_kind, bot_seed=91).choose_wave_action(
        obs_t2, tuple(legal_t2), wave=2
    )
    assert chosen_t2 == ("FORET", s_m, target_m, False), (
        f"{bot_kind} devrait investir seuil+1 au Tour 2 sous super, obtenu {chosen_t2}"
    )

    # Tour 7 sous "super" : zéro bénéfice futur -> ne pas investir seuil + 1
    st_t7, s_m7, target_m7 = _build_super_parade_state(tour=7, parade_couche="super")
    obs_t7 = st_t7.make_observation(s_m7)
    legal_t7 = [
        a
        for a in list_legal_wave_actions(st_t7, s_m7, wave=2)
        if a[0] == "FORET"
    ]
    chosen_t7 = make_agent(bot_kind, bot_seed=91).choose_wave_action(
        obs_t7, tuple(legal_t7), wave=2
    )
    assert chosen_t7 != ("FORET", s_m7, target_m7, False), (
        f"{bot_kind} ne devrait pas investir seuil+1 au Tour 7, obtenu {chosen_t7}"
    )

    # Tour 2 sous "aucun" : pas de mécanique de couchage -> s'abstenir également
    st_auc, s_ma, target_ma = _build_super_parade_state(tour=2, parade_couche="aucun")
    obs_auc = st_auc.make_observation(s_ma)
    legal_auc = [
        a
        for a in list_legal_wave_actions(st_auc, s_ma, wave=2)
        if a[0] == "FORET"
    ]
    chosen_auc = make_agent(bot_kind, bot_seed=91).choose_wave_action(
        obs_auc, tuple(legal_auc), wave=2
    )
    assert chosen_auc != ("FORET", s_ma, target_ma, False), (
        f"{bot_kind} ne devrait pas investir seuil+1 sous aucun, obtenu {chosen_auc}"
    )


def test_vase_communicant_infiltration_machines_couchees() -> None:
    """Le score d'INFILTRER décroît de manière strictement monotone quand 0 -> 2 -> 4 machines sont couchées."""
    scores_b3: list[float] = []
    choices_b3: list[tuple[object, ...]] = []
    deltas_b4: list[float] = []

    for n_couchees in (0, 2, 4):
        cfg = GameConfig(
            peuples=("M", "R", "O", "H"),
            parade_maintien=True,
            parade_couche="super",
        )
        st = GameState(cfg)
        st.tour = 2
        st.etape = "5A_ACCALMIE"
        st.paravents_ouverts = True
        st.hands = [1, 2, 2, 2]
        st.rayons[0].parcelles[0].defenseurs = [0]

        # Coucher exactement n_couchees machines non retirées
        all_machs = [
            m
            for r in st.rayons
            for m in (r.abatteuse, r.bulldozer)
            if not m.retiree
        ]
        for idx in range(n_couchees):
            all_machs[idx].couchee = True
            all_machs[idx].track_col = 0
        audit_invariants(st)

        obs = st.make_observation(0)
        legal = list_accalmie_actions(st, 0)
        assert any(a[0] == "INFILTRER" for a in legal)
        inf_act = next(a for a in legal if a[0] == "INFILTRER")

        b3 = AttentiveCoreAgent(bot_seed=19)
        scored = b3.score_accalmie_actions(obs, legal)
        inf_sc = next(sc for act, sc in scored if act[0] == "INFILTRER")
        scores_b3.append(inf_sc)
        choices_b3.append(b3.choose_accalmie_action(obs, legal))

        sim_pass = st.clone_fast()
        apply_accalmie_action(sim_pass, 0, ("PASSER",))
        sim_inf = st.clone_fast()
        apply_accalmie_action(sim_inf, 0, inf_act)
        deltas_b4.append(evaluate_state(sim_inf) - evaluate_state(sim_pass))

    assert scores_b3[0] > scores_b3[1] > scores_b3[2], (
        f"Scores B3 INFILTRER non strictement décroissants : {scores_b3}"
    )
    assert choices_b3[2] == ("PASSER",), (
        f"À 4 machines couchées, B3 devrait conserver son pion plutôt qu'infiltrer : {choices_b3}"
    )
    assert deltas_b4[0] > deltas_b4[1] > deltas_b4[2], (
        f"Deltas evaluate_state INFILTRER (B4) non strictement décroissants : {deltas_b4}"
    )
