"""Lot 3 (labo de mesure) : corrections des bots."""

from __future__ import annotations

from typing import Any

from bots import make_agent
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


def test_symetrie_du_bot_attentif_recale_sur_dix_tables() -> None:
    by_cid: dict[int, list[tuple[str, ...]]] = {}
    for oc in ALL_394_ORIENTED_CIRCLES:
        by_cid.setdefault(oc.circle_id, []).append(oc.peuples)
    for idx, cid in enumerate((1, 12, 30, 50, 70, 90, 110, 150, 170, 190)):
        p_dir, p_mir = by_cid[cid][0], by_cid[cid][1]
        scores = [
            play_game(
                GameState(GameConfig(peuples=p, difficulty="DIFFICILE")),
                GameScenario.generate(9000 + idx),
                make_agent("B3_ATTENTIF", bot_seed=idx),
                check_invariants=False,
            )
            for p in (p_dir, p_mir, p_dir[1:] + p_dir[:1])
        ]
        assert scores[0] == scores[1] == scores[2], cid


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


def test_tuile_au_pouvoir_eteint_reste_sous_la_foret() -> None:
    """Le recalage ne touche que les poses déjà jugées bonnes : une pose déconseillée le reste."""
    ag = HeuristicParameterizedAgent(bot_seed=1, tile_calibration=ATTENTIVE_TILE_CALIBRATION)
    assert ag.tile_calibration == 100.0
    notes = [(("TUILE", "#04", False), -15.0), (("FORET", 0, 2, False), 3.0), (("TUILE", "#21", False), 36.0)]
    recale = [(a, s + ag.tile_calibration if (a[0] == "TUILE" and s > 0.0) else s) for a, s in notes]
    assert max(recale, key=lambda x: x[1])[0] == ("TUILE", "#21", False)
    assert dict(recale)[("TUILE", "#04", False)] < dict(recale)[("FORET", 0, 2, False)]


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
