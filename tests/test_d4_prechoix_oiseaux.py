"""Tests unitaires et comportementaux Dossier 4 — Volet 4A (oiseaux_prechoix_vague2)."""

from __future__ import annotations

from typing import Any

import pytest

from bots import make_agent
from engine import (
    MACHINE_ABATTEUSE,
    PEUPLE_MAMMIFERES,
    STATUS_A_CONSTRUIRE,
    STATUS_ACTIF,
    STATUS_EN_REPOUSSE,
    UNIVERSAL_RANK,
    Action,
    BagPiece,
    GameConfig,
    GameScenario,
    GameState,
    PlayerObservation,
    audit_invariants,
    list_legal_wave_actions,
    machine_piece,
    play_game,
    run_step2_pose_et_revelation,
)
from engine.core import run_wave2_and_reveal
from engine.state import SeatDrawState


class _TraceD4Agent:
    """Agent déterministe instrumenté enregistrant les vues reçues par choose_oiseaux_die."""

    def __init__(
        self,
        *,
        w2_actions: dict[int, Action] | None = None,
        confirm_actions: dict[int, Action] | None = None,
        locks: dict[int, bool] | None = None,
        pre_die_idx: int = 0,
        confirm_die_idx: int = 1,
    ) -> None:
        self.w2_actions = w2_actions or {}
        self.confirm_actions = confirm_actions or {}
        self.locks = locks or {}
        self.pre_die_idx = pre_die_idx
        self.confirm_die_idx = confirm_die_idx
        self.die_views: list[PlayerObservation] = []

    def choose_wave_action(
        self,
        obs: PlayerObservation,
        legal_actions: tuple[Action, ...],
        *,
        wave: int,
    ) -> Action:
        if wave == 1:
            return ("FORET", obs.observer_seat, 1, False)
        if obs.tentative_wave2 and obs.observer_seat in self.confirm_actions:
            cand = self.confirm_actions[obs.observer_seat]
            if cand in legal_actions:
                return cand
        if obs.observer_seat in self.w2_actions:
            cand = self.w2_actions[obs.observer_seat]
            if cand in legal_actions:
                return cand
        return legal_actions[0]

    def choose_wave2_lock(
        self,
        obs: PlayerObservation,
        chosen_action: Action,
        legal_actions: tuple[Action, ...],
    ) -> bool:
        _ = (chosen_action, legal_actions)
        return self.locks.get(obs.observer_seat, True)

    def choose_oiseaux_die(
        self,
        obs: PlayerObservation,
        piece: BagPiece,
        dice: tuple[int, int],
    ) -> int:
        _ = (piece, dice)
        self.die_views.append(obs)
        if obs.tentative_wave2:
            return self.confirm_die_idx
        return self.pre_die_idx

    def choose_order(
        self,
        obs: PlayerObservation,
        context: str,
        items: tuple[str, ...],
    ) -> tuple[str, ...]:
        _ = (obs, context)
        return items

    def choose_option(
        self,
        obs: PlayerObservation,
        context: str,
        tile_id: str,
        options: tuple[Action, ...],
    ) -> Action:
        _ = (obs, context, tile_id)
        return options[0]

    def choose_accalmie_action(
        self,
        obs: PlayerObservation,
        legal_actions: tuple[Action, ...],
    ) -> Action:
        _ = (obs, legal_actions)
        return ("PASSER",)


def _setup_step2_with_oiseaux_machine(
    *,
    dice: tuple[int, int],
    oiseaux_prechoix_vague2: bool = True,
    hands: tuple[int, int, int] = (2, 2, 2),
) -> tuple[GameState, BagPiece]:
    cfg = GameConfig(
        peuples=("M", "R", "O"),
        difficulty="NORMAL",
        oiseaux_prechoix_vague2=oiseaux_prechoix_vague2,
    )
    st = GameState(cfg)
    st.tour = 2
    st.hands = list(hands)
    pm = machine_piece(PEUPLE_MAMMIFERES, MACHINE_ABATTEUSE)
    st.bag.remove(pm)
    st.seat_draws[2] = SeatDrawState(drawn_piece=pm, dice=dice)
    return st, pm


def test_d4_sans_machine_ou_des_identiques_zero_arret_bga() -> None:
    # 1) Deux dés identiques (d1 == d2) : aucun appel requis, 0 arrêt BGA post-Vague 2
    st_eq, _ = _setup_step2_with_oiseaux_machine(dice=(4, 4))
    ag_eq = _TraceD4Agent(locks={0: True, 1: True, 2: True})
    run_step2_pose_et_revelation(st_eq, ag_eq)
    assert len(ag_eq.die_views) == 0
    assert st_eq.metrics.bga_pauses == 2  # V1 (1) + V2 (1) + 0 post-V2
    assert st_eq.rayons[0].abatteuse.track_col == 4
    assert audit_invariants(st_eq) == []

    # 2) Oiseaux sans jeton Machine actif et 0 pion en Vague 2 : 0 arrêt BGA en Vague 2
    st_none = GameState(
        GameConfig(peuples=("M", "R", "O"), no_defenders_mode=True)
    )
    st_none.wave2_available = [False, False, False]
    ag_none = _TraceD4Agent()
    run_wave2_and_reveal(st_none, ag_none)
    assert len(ag_none.die_views) == 0
    assert st_none.metrics.bga_pauses == 0
    assert audit_invariants(st_none) == []


def test_d4_cas_a_zero_en_reflexion_zero_pause_post_v2_sans_fuite() -> None:
    from engine import infiltre_piece

    # Cas A : d1 != d2, 0 pion En réflexion -> pré-choix sans fuite Vague 2 et 0 pause post-V2
    st_a, _ = _setup_step2_with_oiseaux_machine(
        dice=(2, 5),
        oiseaux_prechoix_vague2=True,
    )
    ag_a = _TraceD4Agent(
        w2_actions={
            0: ("FORET", 0, 5, False),
            1: ("FORET", 1, 5, False),
            2: ("FORET", 2, 5, False),
        },
        locks={0: True, 1: True, 2: True},
        pre_die_idx=1,
        confirm_die_idx=0,
    )
    run_step2_pose_et_revelation(st_a, ag_a)
    assert len(ag_a.die_views) == 1
    assert ag_a.die_views[0].tentative_wave2 == ()
    assert ag_a.die_views[0].wave2_locked_seats == ()
    assert st_a.metrics.w2_revision_rounds == 0
    assert st_a.metrics.bga_pauses == 2  # V1 (1) + V2 simultanée (1), 0 post-V2
    assert st_a.rayons[0].abatteuse.track_col == 5  # pre_die_idx=1 appliqué directement
    assert audit_invariants(st_a) == []

    # Même situation sans aucun 2e Défenseur à la table (1 pion infiltré au sac par joueur) : 1 pause V2 pour le pré-choix, 0 post-V2
    st_no_w2, _ = _setup_step2_with_oiseaux_machine(
        dice=(2, 5),
        oiseaux_prechoix_vague2=True,
        hands=(1, 1, 1),
    )
    for s_inf, p_inf in enumerate(st_no_w2.config.peuples):
        st_no_w2.infiltre_in_bag[s_inf] = True
        st_no_w2.bag.append(infiltre_piece(p_inf))
    ag_no_w2 = _TraceD4Agent(pre_die_idx=0)
    run_step2_pose_et_revelation(st_no_w2, ag_no_w2)
    assert len(ag_no_w2.die_views) == 1
    assert ag_no_w2.die_views[0].tentative_wave2 == ()
    assert st_no_w2.metrics.bga_pauses == 2  # V1 (1) + pré-choix V2 (1), 0 post-V2
    assert st_no_w2.rayons[0].abatteuse.track_col == 2
    assert audit_invariants(st_no_w2) == []

    # Témoin historique oiseaux_prechoix_vague2=False : arrêt séquentiel dédié post-V2 (+1 pause) avec vue V2
    st_old, _ = _setup_step2_with_oiseaux_machine(
        dice=(2, 5),
        oiseaux_prechoix_vague2=False,
    )
    ag_old = _TraceD4Agent(
        w2_actions={
            0: ("FORET", 0, 5, False),
            1: ("FORET", 1, 5, False),
            2: ("FORET", 2, 5, False),
        },
        locks={0: True, 1: True, 2: True},
        pre_die_idx=1,
        confirm_die_idx=0,
    )
    run_step2_pose_et_revelation(st_old, ag_old)
    assert len(ag_old.die_views) == 1
    assert len(ag_old.die_views[0].tentative_wave2) == 3
    assert st_old.metrics.bga_pauses == 3  # V1 (1) + V2 (1) + arrêt séquentiel Oiseaux (1)
    assert st_old.rayons[0].abatteuse.track_col == 2


def test_d4_cas_b_passe_simultanee_unique_et_ajustement_du_de() -> None:
    # Cas B1 : un partenaire (siège 0) pose En réflexion, les Oiseaux (siège 2) avaient verrouillé
    st_b1, _ = _setup_step2_with_oiseaux_machine(dice=(2, 5))
    ag_b1 = _TraceD4Agent(
        w2_actions={
            0: ("FORET", 0, 4, False),
            1: ("FORET", 1, 5, False),
            2: ("FORET", 2, 5, False),
        },
        confirm_actions={0: ("FORET", 0, 5, False)},
        locks={0: False, 1: True, 2: True},
        pre_die_idx=0,      # pré-choix aveugle V2 : dé 2
        confirm_die_idx=1,  # ajustement en passe simultanée : dé 5
    )
    run_step2_pose_et_revelation(st_b1, ag_b1)
    assert len(ag_b1.die_views) == 2
    assert ag_b1.die_views[0].tentative_wave2 == ()
    assert len(ag_b1.die_views[1].tentative_wave2) == 3
    assert ag_b1.die_views[1].wave2_locked_seats == (1, 2)
    assert st_b1.metrics.w2_revision_rounds == 1
    assert st_b1.metrics.w2_revised_moves == 1
    # 1 pause V1 + 1 pause V2 + 1 SEUL arrêt simultané combiné (confirmation + dé Oiseaux) = 3 pauses !
    assert st_b1.metrics.bga_pauses == 3
    assert st_b1.rayons[0].abatteuse.track_col == 5
    assert audit_invariants(st_b1) == []

    # Cas B2 : les partenaires verrouillent, mais les Oiseaux eux-mêmes posent En réflexion
    st_b2, _ = _setup_step2_with_oiseaux_machine(dice=(2, 5))
    ag_b2 = _TraceD4Agent(
        w2_actions={
            0: ("FORET", 0, 5, False),
            1: ("FORET", 1, 5, False),
            2: ("FORET", 2, 3, False),
        },
        confirm_actions={2: ("FORET", 2, 5, False)},
        locks={0: True, 1: True, 2: False},
        pre_die_idx=0,
        confirm_die_idx=1,
    )
    run_step2_pose_et_revelation(st_b2, ag_b2)
    assert len(ag_b2.die_views) == 2
    assert ag_b2.die_views[0].tentative_wave2 == ()
    assert dict(ag_b2.die_views[1].tentative_wave2)[2] == ("FORET", 2, 5, False)
    assert st_b2.metrics.w2_revision_rounds == 1
    assert st_b2.metrics.bga_pauses == 3
    assert st_b2.rayons[0].abatteuse.track_col == 5
    assert audit_invariants(st_b2) == []


@pytest.mark.parametrize("bot_kind", ["B3_ATTENTIF", "B4_EXPERT"])
def test_d4_bots_oiseaux_en_reflexion_sur_reve_ou_ecart_serre(bot_kind: str) -> None:
    # État Vague 2 où l'action choisie des Oiseaux est la complétion 1/2 d'une tuile qu'ils gouvernent (#04 O->M) :
    # Sans enjeu de dé, choose_wave2_lock retourne True (Choix définitif).
    cfg = GameConfig(peuples=("M", "O", "H"))
    st = GameState(cfg)
    st.tour = 2
    st.etape = "2_POSE"
    st.wave = 2
    st.hands = [1, 1, 0]
    st.wave2_available = [True, True, False]
    for tid, ts in st.tiles.items():
        if tid == "#04":
            ts.status = STATUS_A_CONSTRUIRE
            ts.occupants = [0]
            st.hands[0] = 1  # M a encore 1 pion pour Vague 2
        elif tid == "#21":
            ts.status = STATUS_ACTIF
            ts.reve_col = 3
        else:
            ts.status = STATUS_EN_REPOUSSE
            ts.repousse_epuisee = True

    pm = machine_piece(PEUPLE_MAMMIFERES, MACHINE_ABATTEUSE)
    st.bag.remove(pm)
    act_build_gov: Action = ("TUILE", "#04", False)
    legal = list_legal_wave_actions(st, 1, wave=2)
    assert act_build_gov in legal
    bot: Any = make_agent(bot_kind, bot_seed=41)

    # 1) Dés identiques (4, 4) -> aucun enjeu de dé : Choix définitif (lock == True)
    st.seat_draws[1] = SeatDrawState(drawn_piece=pm, dice=(4, 4))
    assert bot.choose_wave2_lock(st.make_observation(1), act_build_gov, legal) is True

    # 2) Rêve En jeu en case 3 sur l'un des deux dés distincts (3, 6) -> En réflexion (lock == False)
    st.seat_draws[1] = SeatDrawState(drawn_piece=pm, dice=(3, 6))
    assert bot.choose_wave2_lock(st.make_observation(1), act_build_gov, legal) is False

    # 3) Aucun Rêve sur (3, 4), mais les deux dés (3 et 4 = DEVANT) menacent la même parcelle à écart serré -> En réflexion (lock == False)
    st.tiles["#21"].reve_col = 6
    st.seat_draws[1] = SeatDrawState(drawn_piece=pm, dice=(3, 4))
    assert bot.choose_wave2_lock(st.make_observation(1), act_build_gov, legal) is False

    # 4) Invariance chirale et rotationnelle stricte (0.000) sous oiseaux_prechoix_vague2=True
    base_p = ("M", "O", "H", "E")
    mir_p = (base_p[0], *reversed(base_p[1:]))
    rot_p = base_p[1:] + base_p[:1]
    sc = GameScenario.generate(9401)
    snaps: list[tuple[object, ...]] = []
    for p_tup in (base_p, mir_p, rot_p):
        st_inv = GameState(GameConfig(peuples=p_tup, oiseaux_prechoix_vague2=True))
        res_inv = play_game(
            st_inv,
            sc,
            make_agent(bot_kind, bot_seed=307),
            check_invariants=True,
        )
        by_peuple = tuple(
            (
                st_inv.rayons[rs].peuple,
                st_inv.rayons[rs].total_arbres(),
                st_inv.rayons[rs].total_souches(),
            )
            for rs in sorted(
                range(len(p_tup)),
                key=lambda s: UNIVERSAL_RANK[st_inv.config.peuples[s]],
            )
        )
        snaps.append((res_inv, st_inv.metrics.bga_pauses, by_peuple))
    assert snaps[0] == snaps[1] == snaps[2]
