"""Tests comportementaux et d'invariance des bots pour le Dossier 2ter (zéro code par tuile)."""

from __future__ import annotations

import pytest

from bots import make_agent
from engine import (
    MACHINE_ABATTEUSE,
    STATUS_ACTIF,
    UNIVERSAL_RANK,
    GameConfig,
    GameScenario,
    GameState,
    list_legal_wave_actions,
    machine_piece,
    play_game,
)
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
                ),
                (
                    r.bulldozer.pos,
                    r.bulldozer.retiree,
                    r.bulldozer.anneaux,
                    r.bulldozer.track_col,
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


@pytest.mark.parametrize(
    "opts",
    [
        {"gardiens_vague1": True, "tambour_appel": True, "oubli_case_entiere": True},
        {
            "gardiens_vague1": True,
            "tambour_appel": True,
            "oubli_case_entiere": True,
            "cheffe_chantier_entame": True,
        },
    ],
)
@pytest.mark.parametrize("bot_kind", ["B3_ATTENTIF", "B4_EXPERT"])
def test_bots_invariance_chirale_et_rotationnelle_d2ter(
    opts: dict[str, bool], bot_kind: str
) -> None:
    base = ("M", "H", "O", "E")
    mir = (base[0], *reversed(base[1:]))
    variants = [base, mir] + [base[i:] + base[:i] for i in range(1, len(base))]
    sc = GameScenario.generate(4242)
    ref_snap = None
    ref_res = None
    for idx, peuples in enumerate(variants):
        st = GameState(GameConfig(peuples=peuples, **opts))  # type: ignore[arg-type]
        res = play_game(
            st,
            sc,
            make_agent(bot_kind, bot_seed=101),
            check_invariants=True,
        )
        snap = _universal_board_snap(st)
        if idx == 0:
            ref_snap = snap
            ref_res = res
        else:
            assert res == ref_res, f"{bot_kind} result divergence on {peuples} with {opts}"
            assert snap == ref_snap, f"{bot_kind} board divergence on {peuples} with {opts}"


@pytest.mark.parametrize("bot_kind", ["B3_ATTENTIF", "B4_EXPERT"])
@pytest.mark.parametrize(
    ("peuples", "sas_col"),
    [
        (("M", "R", "O", "H"), 6),  # 1 Onirique -> zone 1..5, sas = 6
        (("M", "H", "O", "E"), 5),  # 2 Oniriques -> zone 1..4, sas = 5
    ],
)
def test_non_eviction_tambour_dans_le_sas_et_chantier(
    bot_kind: str, peuples: tuple[str, ...], sas_col: int
) -> None:
    # 1) Rêve ACTIF dans le sas portant 1 Défenseur + Tambour (non CONTINU)
    cfg = GameConfig(
        peuples=peuples,
        gardiens_vague1=True,
        tambour_appel=True,
        oubli_case_entiere=True,
    )
    st = GameState(cfg)
    s_h = cfg.seat_of("H")
    s_o = cfg.seat_of("O")
    assert s_h is not None and s_o is not None
    ts = st.tiles["#23"]
    ts.status = STATUS_ACTIF
    ts.reve_col = sas_col
    ts.occupants = [s_h]
    ts.tambour = True
    st.hands[s_h] -= 1
    st.tambour_en_reserve = False
    st.etape = "2_POSE"
    st.wave = 2
    st.wave2_available = [True] * len(peuples)
    obs = st.make_observation(s_o)
    legal = list_legal_wave_actions(st, s_o, wave=2)
    act = make_agent(bot_kind, bot_seed=7).choose_wave_action(obs, legal, wave=2)
    assert act != ("TUILE", "#23", False), (
        f"{bot_kind} ne doit pas évincer le Tambour dans le sas col={sas_col}"
    )

    # 2) Rêve A_CONSTRUIRE portant déjà 1 Défenseur + Tambour
    st2 = GameState(cfg)
    t_b = st2.tiles["#23"]
    t_b.occupants = [s_h]
    t_b.tambour = True
    st2.hands[s_h] -= 1
    st2.tambour_en_reserve = False
    st2.etape = "2_POSE"
    st2.wave = 2
    st2.wave2_available = [True] * len(peuples)
    obs2 = st2.make_observation(s_o)
    legal2 = list_legal_wave_actions(st2, s_o, wave=2)
    act2 = make_agent(bot_kind, bot_seed=7).choose_wave_action(obs2, legal2, wave=2)
    assert act2 != ("TUILE", "#23", False), (
        f"{bot_kind} ne doit pas gaspiller un 2e Défenseur sur un chantier déjà plein avec Tambour"
    )


@pytest.mark.parametrize("bot_kind", ["B3_ATTENTIF", "B4_EXPERT"])
def test_releve_cooperative_tambour_en_zone_oubli_face_menace_visible(
    bot_kind: str,
) -> None:
    cfg = GameConfig(
        peuples=("M", "H", "O", "E"),
        gardiens_vague1=True,
        tambour_appel=True,
        oubli_case_entiere=True,
    )
    st = GameState(cfg)
    s_m, s_h, s_o, s_e = 0, 1, 2, 3
    # Rêve ACTIF en zone d'Oubli (col=4 <= 4) portant 1 Défenseur + Tambour
    ts = st.tiles["#23"]
    ts.status = STATUS_ACTIF
    ts.reve_col = 4
    ts.occupants = [s_h]
    ts.tambour = True
    st.hands[s_h] -= 1
    st.tambour_en_reserve = False
    from engine import MACHINE_BULLDOZER

    # Menace visible critique (Patron) sur col=4 (rang 3, seuil 2 : hors frontière de #23 mais même case !)
    st.patron_ray = s_e
    st.rayons[s_e].bulldozer.pos = 2
    piece_e = machine_piece("E", MACHINE_BULLDOZER)
    st.bag.remove(piece_e)
    st.seat_draws[s_o] = SeatDrawState(
        drawn_piece=piece_e, dice=(4, 4), kept_die=4
    )
    st.etape = "2_POSE"
    st.wave = 2
    st.wave2_available = [True, True, True, True]
    st.paravents_ouverts = False
    # L'observateur O (qui voit son propre tirage sur col=4) doit relever le Tambour sur #23
    obs = st.make_observation(s_o)
    legal = list_legal_wave_actions(st, s_o, wave=2)
    assert ("TUILE", "#23", False) in legal
    act = make_agent(bot_kind, bot_seed=19).choose_wave_action(obs, legal, wave=2)
    assert act == ("TUILE", "#23", False), (
        f"{bot_kind} (O) devrait relever le Tambour sur #23 face à une menace visible col=4, reçu {act}"
    )
    _ = (s_m, s_e)


@pytest.mark.parametrize("bot_kind", ["B3_ATTENTIF", "B4_EXPERT"])
def test_oiseaux_choisit_de_sous_reve_arme_en_zone_oubli(bot_kind: str) -> None:
    cfg = GameConfig(
        peuples=("M", "H", "O", "E"),
        gardiens_vague1=True,
        tambour_appel=True,
        oubli_case_entiere=True,
    )
    st = GameState(cfg)
    s_m, s_h, s_o, _s_e = 0, 1, 2, 3
    # Rêve armé (2 vrais Défenseurs) sur col=3 (zone 1..4)
    ts = st.tiles["#21"]
    ts.status = STATUS_ACTIF
    ts.reve_col = 3
    ts.occupants = [s_m, s_h]
    st.hands[s_m] -= 1
    st.hands[s_h] -= 1
    st.col_sombre[2] = True  # col 3 -> SUR_PLACE (0, +1)
    st.col_sombre[4] = False  # col 5 -> SUR_PLACE (0, +1) (hors zone d'Oubli !)
    piece_o = machine_piece("M", MACHINE_ABATTEUSE)
    st.bag.remove(piece_o)
    st.seat_draws[s_o] = SeatDrawState(drawn_piece=piece_o, dice=(5, 3))
    st.etape = "2_POSE"
    st.wave = 2
    obs = st.make_observation(s_o)
    idx = make_agent(bot_kind, bot_seed=29).choose_oiseaux_die(obs, piece_o, (5, 3))
    assert idx == 1, f"{bot_kind} devrait choisir le dé 3 (oublié par #21), pas le dé 5"
