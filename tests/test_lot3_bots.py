"""Lot 3 (labo de mesure) : corrections des bots."""

from __future__ import annotations

from dataclasses import replace as dataclass_replace
from typing import Any

import pytest

from bots import AGENT_KINDS, compute_wave2_confirm_assignments, make_agent
from bots.agents import (
    ATTENTIVE_TILE_CALIBRATION,
    HeuristicParameterizedAgent,
    _canonical_choice_key,
)
from bots.beliefs import sample_belief_worlds
from bots.search import (
    MAX_OPTION_CHILDREN,
    SearchReferenceAgent,
    _dedup_decision_choices,
)
from engine import GameConfig, GameScenario, GameState, play_game
from engine.assises import ALL_394_ORIENTED_CIRCLES
from engine.core import Action, query_concertation_decision, reconstruct_open_state
from engine.rng import MACHINE_ABATTEUSE, BagPiece, machine_piece
from engine.state import STATUS_ACTIF, PlayerObservation

DIRECT = ("MAMMIFERES", "REPTILES", "HUMAINS", "ENTITES")
TOURNE = DIRECT[1:] + DIRECT[:1]


def test_cle_de_departage_invariante_pour_toutes_les_options_a_siege() -> None:
    """Deux options du moteur échappaient à la clé canonique et départageaient par numéro de siège."""
    for kind, suite in (("ALTERER", ("ABATTEUSE",)), ("SOURCE_PARCELLE", (3,)), ("ETOUFFER", ("BULLDOZER",))):
        for peuple in DIRECT:
            direct = _canonical_choice_key(DIRECT, (kind, DIRECT.index(peuple), *suite))
            tourne = _canonical_choice_key(TOURNE, (kind, TOURNE.index(peuple), *suite))
            assert direct == tourne, (kind, peuple)
        # Deux Peuples différents ne partagent pas la même clé
        assert _canonical_choice_key(DIRECT, (kind, 0, *suite)) != _canonical_choice_key(DIRECT, (kind, 1, *suite))


def test_symetrie_des_bots_recales_et_sans_appariement() -> None:
    """Miroir et rotation de la table : même partie, pour le bot attentif recalé et les deux profils sans appariement."""
    by_cid: dict[int, list[tuple[str, ...]]] = {}
    for oc in ALL_394_ORIENTED_CIRCLES:
        by_cid.setdefault(oc.circle_id, []).append(oc.peuples)
    plan = (
        ("B3_ATTENTIF", (1, 12, 30, 50, 70, 90, 110, 150, 170, 190)),
        ("B3_SANS_APPARIEMENT", (1, 12, 30, 50, 70, 90, 110, 150, 170, 190)),
        ("B4_SANS_APPARIEMENT", (12, 50)),
    )
    for kind, cercles in plan:
        for idx, cid in enumerate(cercles):
            p_dir, p_mir = by_cid[cid][0], by_cid[cid][1]
            scores = [
                play_game(
                    GameState(GameConfig(peuples=p, difficulty="DIFFICILE")),
                    GameScenario.generate(9000 + idx),
                    make_agent(kind, bot_seed=idx),
                    check_invariants=False,
                )
                for p in (p_dir, p_mir, p_dir[1:] + p_dir[:1])
            ]
            assert scores[0] == scores[1] == scores[2], (kind, cid)


def test_recalage_des_tuiles_du_bot_attentif() -> None:
    """Le bot attentif recalé joue les tuiles : plus de tuiles bâties et un meilleur score, à tirages appariés."""

    def partie(recalage: float, graine: int) -> tuple[int, int]:
        st = GameState(GameConfig(peuples=DIRECT, difficulty="NORMAL"))
        ag = HeuristicParameterizedAgent(
            bot_seed=graine, horizon=5, partner_reasoning=2, temperature=0.0, tile_knowledge=1.0, tile_calibration=recalage
        )
        res = play_game(st, GameScenario.generate(graine), ag, check_invariants=False)
        return (res.score_final, len(st.metrics.tile_built_turn))

    avant = [partie(0.0, g) for g in range(40)]
    apres = [partie(ATTENTIVE_TILE_CALIBRATION, g) for g in range(40)]
    assert sum(a[1] for a in apres) >= sum(a[1] for a in avant) + 2 * 40  # au moins 2 tuiles de plus par partie
    assert sum(a[0] for a in apres) - sum(a[0] for a in avant) >= 3 * 40  # au moins 3 arbres par partie
    # Le profil du panel porte bien ce recalage
    st = GameState(GameConfig(peuples=DIRECT, difficulty="NORMAL"))
    res = play_game(st, GameScenario.generate(0), make_agent("B3_ATTENTIF", bot_seed=0), check_invariants=False)
    assert (res.score_final, len(st.metrics.tile_built_turn)) == apres[0]


def test_le_recalage_ne_releve_que_les_poses_notees_positivement(monkeypatch: pytest.MonkeyPatch) -> None:
    """Le choix du bot, notes imposées : une tuile notée zéro ou moins reste sous la forêt."""
    st = GameState(GameConfig(peuples=DIRECT))
    vue = st.make_observation(0)
    foret, eteinte, bonne = ("FORET", 0, 2, False), ("TUILE", "#04", False), ("TUILE", "#21", False)

    def choix(notes: dict[Action, float], recalage: float) -> Action:
        ag = HeuristicParameterizedAgent(bot_seed=1, temperature=0.0, tile_calibration=recalage)
        monkeypatch.setattr(ag, "_score_wave_action", lambda obs, act, **kw: notes[act])
        return ag.choose_wave_action(vue, tuple(notes), wave=1)

    assert ATTENTIVE_TILE_CALIBRATION == 100.0
    # Une tuile déjà jugée bonne passe devant une forêt mieux notée
    assert choix({foret: 60.0, eteinte: -15.0, bonne: 36.0}, ATTENTIVE_TILE_CALIBRATION) == bonne
    assert choix({foret: 60.0, eteinte: -15.0, bonne: 36.0}, 0.0) == foret
    # Une tuile notée zéro ou moins n'est pas relevée, même si la forêt est mal notée
    assert choix({foret: 3.0, eteinte: -15.0}, ATTENTIVE_TILE_CALIBRATION) == foret
    assert choix({foret: 3.0, eteinte: 0.0}, ATTENTIVE_TILE_CALIBRATION) == foret
    # Une pose en forêt n'est jamais relevée
    assert choix({foret: 3.0, ("FORET", 0, 3, False): 5.0, eteinte: -1.0}, ATTENTIVE_TILE_CALIBRATION) == ("FORET", 0, 3, False)


def test_sonde_de_tuile_cloisonnee_par_joueur() -> None:
    """Un même objet sert tous les sièges : la valeur calculée pour un joueur ne doit pas servir à un autre."""
    peuples = ("MAMMIFERES", "REPTILES", "OISEAUX")
    st = GameState(GameConfig(peuples=peuples))
    st.tiles["#04"].status = STATUS_ACTIF
    tirage = machine_piece("MAMMIFERES", MACHINE_ABATTEUSE)
    st.seat_draws[0].drawn_piece = tirage
    st.seat_draws[0].dice = (1,)
    st.bag = [b for b in st.bag if b != tirage]
    vues = [st.make_observation(seat) for seat in range(3)]

    seuls = [HeuristicParameterizedAgent(bot_seed=1)._probe_tile_special_value(v, "#04") for v in vues]
    assert seuls[0] > seuls[1] == seuls[2]  # seul le siège 0 connaît son tirage, qui menace cette frontière

    partage = HeuristicParameterizedAgent(bot_seed=1)
    ensemble = [partage._probe_tile_special_value(v, "#04") for v in vues]
    assert ensemble == seuls  # interrogés à la suite par le même objet : mêmes valeurs que séparément
    assert {cle[0] for cle in partage._tile_probe_cache} == {0, 1, 2}


class _Guetteur:
    """Joue comme le bot de base et retient la première décision de pouvoir à plus de 8 options."""

    def __init__(self, base: Any) -> None:
        self.base = base
        self.vue: PlayerObservation | None = None
        self.options: tuple[Action, ...] = ()
        self.vue_pose: PlayerObservation | None = None
        self.poses: tuple[Action, ...] = ()

    def choose_wave_action(self, obs: PlayerObservation, legal_actions: tuple[Action, ...], *, wave: int) -> Action:
        if self.vue_pose is None and wave == 2 and obs.tour >= 3 and len(legal_actions) > 12:
            self.vue_pose, self.poses = obs, legal_actions
        return self.base.choose_wave_action(obs, legal_actions, wave=wave)

    def choose_wave2_lock(self, obs: PlayerObservation, chosen: Action, legal: tuple[Action, ...]) -> bool:
        return bool(self.base.choose_wave2_lock(obs, chosen, legal))

    def choose_oiseaux_die(self, obs: PlayerObservation, piece: BagPiece, dice: tuple[int, int]) -> int:
        return int(self.base.choose_oiseaux_die(obs, piece, dice))

    def choose_order(self, obs: PlayerObservation, context: str, items: tuple[str, ...]) -> tuple[str, ...]:
        return tuple(self.base.choose_order(obs, context, items))

    def choose_option(self, obs: PlayerObservation, context: str, tile_id: str, options: tuple[Action, ...]) -> Action:
        if self.vue is None and len(options) > 8 and obs.etape == "4A_ENGAGEMENT":
            self.vue, self.options = obs, options
        return self.base.choose_option(obs, context, tile_id, options)

    def choose_accalmie_action(self, obs: PlayerObservation, legal_actions: tuple[Action, ...]) -> Action:
        return self.base.choose_accalmie_action(obs, legal_actions)


def _decision_a_plus_de_huit_options() -> tuple[PlayerObservation, tuple[Action, ...]]:
    for graine in range(8):
        guet = _Guetteur(make_agent("B3_ATTENTIF", bot_seed=graine))
        st = GameState(GameConfig(peuples=("REPTILES", "HUMAINS", "ENTITES")))
        play_game(st, GameScenario.generate(graine), guet, check_invariants=False)
        if guet.vue is not None:
            return (guet.vue, guet.options)
    raise AssertionError("aucune décision de pouvoir à plus de 8 options sur 8 parties")


def test_bot_expert_examine_toutes_les_options_d_un_pouvoir() -> None:
    vue, options = _decision_a_plus_de_huit_options()
    sim = reconstruct_open_state(vue)
    dec = query_concertation_decision(sim)
    assert dec is not None and dec.callback_kind == "OPTION"
    # L'ancienne limite de 8 enfants écartait des options avant de les avoir essayées
    assert len(_dedup_decision_choices(sim, dec, 8)) == 8 < len(options) <= MAX_OPTION_CHILDREN
    assert len(_dedup_decision_choices(sim, dec, MAX_OPTION_CHILDREN)) == len(options)

    expert = SearchReferenceAgent(bot_seed=1)
    notees: list[float] = []
    origine = expert._post_combat_value

    def _espion(state: GameState, decision: Any) -> float:
        valeur = origine(state, decision)
        notees.append(valeur)
        return valeur

    expert._post_combat_value = _espion  # type: ignore[method-assign]
    choix, plan = expert._beam_plan_from_obs(vue)
    assert choix in options and plan
    assert len(notees) >= len(options) - 1  # chaque option qui ne clôt pas l'étape est notée après le combat
    assert len(set(notees)) > 1  # et ces notes distinguent les options


def test_bot_expert_un_plan_par_joueur() -> None:
    """Chaque joueur planifie seul : aucun siège ne suit le plan calculé pour un autre."""
    vue, _ = _decision_a_plus_de_huit_options()
    expert = SearchReferenceAgent(bot_seed=1)
    premier = expert._query_plan(vue)
    assert set(expert._plans_by_seat) == {vue.observer_seat} and expert._plans_by_seat[vue.observer_seat]
    # Le même joueur retrouve son plan ; rien n'est déposé pour un autre siège
    assert expert._query_plan(vue) == premier
    autre = (vue.observer_seat + 1) % vue.config.n_players
    assert autre not in expert._plans_by_seat


def test_bot_expert_premier_tri_des_poses_sur_deux_mondes() -> None:
    """Un candidat n'est plus écarté sur la foi d'un seul tirage possible."""
    guet = _Guetteur(make_agent("B3_ATTENTIF", bot_seed=3))
    play_game(GameState(GameConfig(peuples=DIRECT)), GameScenario.generate(3), guet, check_invariants=False)
    assert guet.vue_pose is not None
    vue, poses = guet.vue_pose, guet.poses

    expert = SearchReferenceAgent(bot_seed=1, n_worlds=4, max_wave_cands=6)
    candidats = expert._preselect_wave_candidates(vue, poses, wave=2)
    mondes = sample_belief_worlds(vue, n_worlds=4, bot_seed=1, partner_reasoning=1)
    assert len(candidats) == 6 and len(mondes) == 4

    par_candidat: dict[Action, int] = {}
    origine = expert._rollout_world_with_action

    def _espion(world: GameState, seat: int, act: Action, **kw: Any) -> float:
        par_candidat[act] = par_candidat.get(act, 0) + 1
        return origine(world, seat, act, **kw)

    expert._rollout_world_with_action = _espion  # type: ignore[method-assign]
    choix = expert.choose_wave_action_from_worlds(vue, poses, mondes, wave=2)
    assert choix in candidats
    comptes = sorted(par_candidat.values())
    assert set(par_candidat) == set(candidats)
    assert comptes[0] == 2  # chaque candidat écarté a été joué sur 2 mondes, pas 1
    assert comptes[-1] == 4 and comptes.count(4) in (2, 3)  # les finalistes sur les 4


def test_sans_convention_d_appariement_seules_restent_les_deductions_des_regles() -> None:
    """Décision de l'auteur (23 déc. 2026) : garder la convention, et pouvoir jouer sans pour la mesurer."""
    st = GameState(GameConfig(peuples=("M", "R", "O", "E"), disable_triomphe=True))
    st.tour = 2
    vue = dataclass_replace(
        st.make_observation(2),
        tentative_wave2=(
            (0, ("TUILE", "#01", False)),
            (1, ("TUILE", "#01", False)),
            (2, ("TUILE", "#06", False)),
            (3, ("TUILE", "#08", False)),
        ),
        wave2_locked_seats=(),
    )
    avec = compute_wave2_confirm_assignments(vue)
    sans = compute_wave2_confirm_assignments(vue, pairing_convention=False)
    # Deux ouvreurs sur la même tuile se voient : ils restent, avec ou sans convention
    assert avec[0] == avec[1] == sans[0] == sans[1] == "#01"
    # Les deux ouvreurs seuls : la convention les réunit sur une tuile ; sans elle, chacun se replie
    assert avec[2] is not None and avec[2] == avec[3]
    assert sans[2] is None and sans[3] is None

    assert {"B3_SANS_APPARIEMENT", "B4_SANS_APPARIEMENT"} <= set(AGENT_KINDS)
    for kind, attendu in (("B3_ATTENTIF", True), ("B3_SANS_APPARIEMENT", False), ("B4_EXPERT", True), ("B4_SANS_APPARIEMENT", False)):
        agent: Any = make_agent(kind, bot_seed=1)
        assert agent.pairing_convention is attendu, kind
    expert: Any = make_agent("B4_SANS_APPARIEMENT", bot_seed=1)
    assert expert._partner.pairing_convention is False  # le modèle de partenaires suit le même réglage
    # Le reste du profil est identique : même recalage des tuiles pour le bot attentif
    b3: Any = make_agent("B3_ATTENTIF", bot_seed=1)
    b3_sans: Any = make_agent("B3_SANS_APPARIEMENT", bot_seed=1)
    assert b3.tile_calibration == b3_sans.tile_calibration == ATTENTIVE_TILE_CALIBRATION


def test_le_bot_expert_simule_ses_partenaires_avec_le_meme_reglage_d_appariement() -> None:
    """La passe de confirmation que le bot expert imagine pour ses partenaires suit son propre réglage."""

    def confirmer(kind: str) -> dict[int, Any]:
        st = GameState(GameConfig(peuples=("M", "R", "O", "E"), disable_triomphe=True))
        st.tour = 2
        poses: dict[int, Any] = {
            0: ("TUILE", "#01", False),
            1: ("TUILE", "#01", False),
            2: ("TUILE", "#06", False),
            3: ("FORET", 3, st.rayons[3].abatteuse.pos, False),
        }
        expert: Any = make_agent(kind, bot_seed=5)
        expert._simulate_w2_confirm_on_subs(st, poses)
        return poses

    avec, sans = confirmer("B4_EXPERT"), confirmer("B4_SANS_APPARIEMENT")
    # Deux ouvreurs sur la même tuile restent dans les deux cas
    for poses in (avec, sans):
        assert poses[0][:2] == poses[1][:2] == ("TUILE", "#01")
    # L'ouvreur seul : rejoint par le joueur libre avec la convention, replié en forêt sans elle
    assert avec[2][:2] == avec[3][:2] == ("TUILE", "#06")
    assert sans[2][0] == "FORET" and sans[3][0] == "FORET"
