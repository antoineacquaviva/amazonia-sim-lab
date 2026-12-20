"""Registre complet S2 des profils, styles chercheurs de failles, bornes et équipes mixtes."""

from __future__ import annotations

from collections.abc import Mapping

from bots.agents import (
    AttentiveCoreAgent,
    DoctrineCoreAgent,
    FamilyRandomAgent,
    HeuristicParameterizedAgent,
    MyopicCoreAgent,
    OccasionalCoreAgent,
    UniformRandomAgent,
)
from bots.search import ProphetBenchmarkAgent, SearchReferenceAgent
from bots.valuation import DEFAULT_WEIGHTS, ObjectiveMode, ValueWeights
from engine.assises import UNIVERSAL_RANK, normalize_peuple
from engine.core import Action, Agent
from engine.rng import BagPiece
from engine.state import GameConfig, GameState, PlayerObservation

AGENT_KINDS: tuple[str, ...] = (
    # Bornes & aléatoires
    "B0_FORET_SANS_DEFENSE",
    "B0_HASARD",
    "B0_UNIFORME",
    "B0_FAMILLES",
    "C1_BULLE_AVEUGLE",
    "H1_PARAVENTS_OUVERTS",
    "B4_EXCELLENTE_OUVERT",
    "C4_ATTENTIF_OUVERT",
    "H2_PROPHETE",
    # Échelle réaliste
    "B1_DEBUTANT",
    "B1_MYOPE",
    "B2_FAMILIAL",
    "B1_5_OCCASIONNEL",
    "B3_ATTENTIF",
    "B2_BONNE_MUET",
    "B4_EXPERT",
    "B3_EXCELLENTE_MUET",
    "B5_QUASI_OPTIMAL",
    # Styles stratégiques & chercheurs de failles
    "STYLE_REMPART",
    "S1_FORET_PURE",
    "STYLE_BATISSEUR",
    "STYLE_SPRINTEUR",
    "S2_RUSH_EVEIL",
    "S3_RUSH_SOMMEIL",
    "STYLE_JARDINIER",
    "S4_CROISSANCE_ESSAIM",
    "STYLE_SABOTEUR",
    "S5_SABOTAGE_INTENSIF",
    "STYLE_CONTROLEUR",
    "S6_CONTROLE_PIEGES_ALT",
    "STYLE_ETOUFFEUR",
    "STYLE_EGOISTE",
    "STYLE_SACRIFICATEUR",
)


class MixedTeamAgent:
    """Adaptateur d'équipe mixte routant chaque décision selon le Peuple ou le siège actif."""

    def __init__(
        self,
        *,
        agents_by_peuple: Mapping[str, Agent] | None = None,
        agents_by_seat: Mapping[int, Agent] | None = None,
        default_agent: Agent | None = None,
    ) -> None:
        self._by_peuple: dict[str, Agent] = (
            {normalize_peuple(k): v for k, v in agents_by_peuple.items()}
            if agents_by_peuple is not None
            else {}
        )
        self._by_seat: dict[int, Agent] = (
            dict(agents_by_seat) if agents_by_seat is not None else {}
        )
        self._default: Agent = (
            default_agent if default_agent is not None else AttentiveCoreAgent()
        )

    def _agent_for(self, obs: PlayerObservation) -> Agent:
        ag = self._by_peuple.get(obs.observer_peuple)
        if ag is not None:
            return ag
        ag = self._by_seat.get(obs.observer_seat)
        if ag is not None:
            return ag
        return self._default

    def choose_wave_action(
        self,
        obs: PlayerObservation,
        legal_actions: tuple[Action, ...],
        *,
        wave: int,
    ) -> Action:
        return self._agent_for(obs).choose_wave_action(obs, legal_actions, wave=wave)

    def choose_oiseaux_die(
        self,
        obs: PlayerObservation,
        piece: BagPiece,
        dice: tuple[int, int],
    ) -> int:
        return self._agent_for(obs).choose_oiseaux_die(obs, piece, dice)

    def choose_order(
        self,
        obs: PlayerObservation,
        context: str,
        items: tuple[str, ...],
    ) -> tuple[str, ...]:
        return self._agent_for(obs).choose_order(obs, context, items)

    def choose_option(
        self,
        obs: PlayerObservation,
        context: str,
        tile_id: str,
        options: tuple[Action, ...],
    ) -> Action:
        return self._agent_for(obs).choose_option(obs, context, tile_id, options)

    def choose_accalmie_action(
        self,
        obs: PlayerObservation,
        legal_actions: tuple[Action, ...],
    ) -> Action:
        return self._agent_for(obs).choose_accalmie_action(obs, legal_actions)

    def choose_wave2_lock(
        self,
        obs: PlayerObservation,
        chosen_action: Action,
        legal_actions: tuple[Action, ...],
    ) -> bool:
        ag = self._agent_for(obs)
        lock_fn = getattr(ag, "choose_wave2_lock", None)
        if lock_fn is None:
            return True
        return bool(lock_fn(obs, chosen_action, legal_actions))


class PhaseSplitAgent:
    """Délègue la phase muette (Étape 2) à silence_agent et la Concertation à concertation_agent."""

    def __init__(self, silence_agent: Agent, concertation_agent: Agent) -> None:
        self.silence_agent = silence_agent
        self.concertation_agent = concertation_agent

    def choose_wave_action(
        self,
        obs: PlayerObservation,
        legal_actions: tuple[Action, ...],
        *,
        wave: int,
    ) -> Action:
        return self.silence_agent.choose_wave_action(obs, legal_actions, wave=wave)

    def choose_oiseaux_die(
        self,
        obs: PlayerObservation,
        piece: BagPiece,
        dice: tuple[int, int],
    ) -> int:
        return self.silence_agent.choose_oiseaux_die(obs, piece, dice)

    def choose_order(
        self,
        obs: PlayerObservation,
        context: str,
        items: tuple[str, ...],
    ) -> tuple[str, ...]:
        return self.concertation_agent.choose_order(obs, context, items)

    def choose_option(
        self,
        obs: PlayerObservation,
        context: str,
        tile_id: str,
        options: tuple[Action, ...],
    ) -> Action:
        return self.concertation_agent.choose_option(obs, context, tile_id, options)

    def choose_accalmie_action(
        self,
        obs: PlayerObservation,
        legal_actions: tuple[Action, ...],
    ) -> Action:
        return self.concertation_agent.choose_accalmie_action(obs, legal_actions)

    def choose_wave2_lock(
        self,
        obs: PlayerObservation,
        chosen_action: Action,
        legal_actions: tuple[Action, ...],
    ) -> bool:
        lock_fn = getattr(self.silence_agent, "choose_wave2_lock", None)
        if lock_fn is None:
            return True
        return bool(lock_fn(obs, chosen_action, legal_actions))


def make_agent(
    kind: str,
    *,
    bot_seed: int = 0,
    objective: ObjectiveMode = ObjectiveMode.EQUILIBRE,
    target_ratio: float = 0.65,
    weights: ValueWeights = DEFAULT_WEIGHTS,
) -> Agent:
    """Instancie un agent du panel S1/S2 par son nom canonique ou alias."""
    # Bornes & aléatoires
    if kind in ("B0_FORET_SANS_DEFENSE", "B0_HASARD", "B0_UNIFORME"):
        return UniformRandomAgent(bot_seed=bot_seed)
    if kind == "B0_FAMILLES":
        return FamilyRandomAgent(bot_seed=bot_seed)
    if kind == "C1_BULLE_AVEUGLE":
        return HeuristicParameterizedAgent(
            bot_seed=bot_seed,
            horizon=4,
            partner_reasoning=1,
            temperature=0.0,
            tile_knowledge=1.0,
            objective=objective,
            weights=weights,
            target_ratio=target_ratio,
            blind_own_draw=True,
        )
    if kind in ("H1_PARAVENTS_OUVERTS", "B4_EXCELLENTE_OUVERT", "C4_ATTENTIF_OUVERT"):
        if kind == "C4_ATTENTIF_OUVERT":
            return HeuristicParameterizedAgent(
                bot_seed=bot_seed,
                horizon=5,
                partner_reasoning=2,
                temperature=0.0,
                tile_knowledge=1.0,
                objective=objective,
                weights=weights,
                target_ratio=target_ratio,
            )
        return SearchReferenceAgent(
            bot_seed=bot_seed,
            n_worlds=1,
            max_wave_cands=6,
            beam_width=6,
            n_next_scenarios=1,
            partner_reasoning=2,
            objective=objective,
            weights=weights,
            target_ratio=target_ratio,
        )
    if kind == "H2_PROPHETE":
        return ProphetBenchmarkAgent(
            bot_seed=bot_seed,
            objective=objective,
            weights=weights,
            target_ratio=target_ratio,
        )

    # Échelle réaliste
    if kind in ("B1_DEBUTANT", "B1_MYOPE"):
        return MyopicCoreAgent(bot_seed=bot_seed)
    if kind in ("B2_FAMILIAL", "B1_5_OCCASIONNEL"):
        return OccasionalCoreAgent(bot_seed=bot_seed)
    if kind in ("B3_ATTENTIF", "B2_BONNE_MUET"):
        return HeuristicParameterizedAgent(
            bot_seed=bot_seed,
            horizon=5,
            partner_reasoning=2,
            temperature=0.0,
            tile_knowledge=1.0,
            objective=objective,
            weights=weights,
            target_ratio=target_ratio,
        )
    if kind in ("B4_EXPERT", "B3_EXCELLENTE_MUET"):
        return SearchReferenceAgent(
            bot_seed=bot_seed,
            n_worlds=4,
            max_wave_cands=6,
            beam_width=6,
            n_next_scenarios=1,
            partner_reasoning=1,
            objective=objective,
            weights=weights,
            target_ratio=target_ratio,
        )
    if kind == "B5_QUASI_OPTIMAL":
        return SearchReferenceAgent(
            bot_seed=bot_seed,
            n_worlds=8,
            max_wave_cands=12,
            beam_width=12,
            n_next_scenarios=2,
            partner_reasoning=2,
            objective=objective,
            weights=weights,
            target_ratio=target_ratio,
        )

    # Styles stratégiques & chercheurs de failles
    if kind in ("STYLE_REMPART", "S1_FORET_PURE"):
        return HeuristicParameterizedAgent(
            bot_seed=bot_seed,
            horizon=4,
            partner_reasoning=1,
            temperature=0.0,
            tile_knowledge=0.8,
            objective=ObjectiveMode.CONSERVATION_PURE,
            weights=weights,
            target_ratio=target_ratio,
            forbid_build=True,
            forest_bonus=20.0,
        )
    if kind == "STYLE_BATISSEUR":
        return DoctrineCoreAgent(bot_seed=bot_seed)
    if kind in ("STYLE_SPRINTEUR", "S2_RUSH_EVEIL", "S3_RUSH_SOMMEIL"):
        return HeuristicParameterizedAgent(
            bot_seed=bot_seed,
            horizon=6,
            partner_reasoning=2,
            temperature=0.0,
            tile_knowledge=1.0,
            objective=ObjectiveMode.TRIOMPHE_PRIORITAIRE,
            weights=weights,
            target_ratio=target_ratio,
            sprint_mode=True,
            tile_build_bonus=24.0,
        )
    if kind in ("STYLE_JARDINIER", "S4_CROISSANCE_ESSAIM"):
        return HeuristicParameterizedAgent(
            bot_seed=bot_seed,
            horizon=5,
            partner_reasoning=2,
            temperature=0.0,
            tile_knowledge=1.0,
            objective=objective,
            weights=weights,
            target_ratio=target_ratio,
            jardinier_bonus=20.0,
        )
    if kind in ("STYLE_SABOTEUR", "S5_SABOTAGE_INTENSIF"):
        return HeuristicParameterizedAgent(
            bot_seed=bot_seed,
            horizon=5,
            partner_reasoning=2,
            temperature=0.0,
            tile_knowledge=1.0,
            objective=objective,
            weights=weights,
            target_ratio=target_ratio,
            sabotage_bonus=20.0,
        )
    if kind in ("STYLE_CONTROLEUR", "S6_CONTROLE_PIEGES_ALT"):
        return HeuristicParameterizedAgent(
            bot_seed=bot_seed,
            horizon=5,
            partner_reasoning=2,
            temperature=0.0,
            tile_knowledge=1.0,
            objective=objective,
            weights=weights,
            target_ratio=target_ratio,
            control_bonus=20.0,
        )
    if kind == "STYLE_ETOUFFEUR":
        return HeuristicParameterizedAgent(
            bot_seed=bot_seed,
            horizon=5,
            partner_reasoning=2,
            temperature=0.0,
            tile_knowledge=1.0,
            objective=objective,
            weights=weights,
            target_ratio=target_ratio,
            etouffeur_bonus=22.0,
        )
    if kind == "STYLE_EGOISTE":
        return HeuristicParameterizedAgent(
            bot_seed=bot_seed,
            horizon=3,
            partner_reasoning=0,
            temperature=0.0,
            tile_knowledge=0.8,
            objective=objective,
            weights=weights,
            target_ratio=target_ratio,
            egoiste_only_local=True,
        )
    if kind == "STYLE_SACRIFICATEUR":
        return HeuristicParameterizedAgent(
            bot_seed=bot_seed,
            horizon=4,
            partner_reasoning=1,
            temperature=0.0,
            tile_knowledge=1.0,
            objective=ObjectiveMode.CONSERVATION_PURE,
            weights=weights,
            target_ratio=target_ratio,
            sacrifice_weakest_ray=True,
        )

    raise ValueError(f"Profil d'agent inconnu : {kind!r}")


def make_game_setup(
    circle_peuples: tuple[str, ...],
    difficulty: str = "NORMAL",
    kind: str = "B3_ATTENTIF",
    *,
    bot_seed: int = 0,
    neutralized_tiles: frozenset[str] = frozenset(),
    continue_after_triomphe: bool = False,
    objective: ObjectiveMode = ObjectiveMode.EQUILIBRE,
    target_ratio: float = 0.65,
) -> tuple[GameState, Agent]:
    """Crée (GameState, Agent) en activant automatiquement les drapeaux des bornes spéciales."""
    no_def = kind == "B0_FORET_SANS_DEFENSE"
    open_parav = kind in (
        "H1_PARAVENTS_OUVERTS",
        "B4_EXCELLENTE_OUVERT",
        "C4_ATTENTIF_OUVERT",
        "H2_PROPHETE",
    )
    cfg = GameConfig(
        peuples=circle_peuples,
        difficulty=difficulty,
        neutralized_tiles=neutralized_tiles,
        continue_after_triomphe=continue_after_triomphe,
        no_defenders_mode=no_def,
        open_paravents_bound=open_parav,
    )
    st = GameState(cfg)
    ag = make_agent(
        kind,
        bot_seed=bot_seed,
        objective=objective,
        target_ratio=target_ratio,
    )
    return (st, ag)


def make_weak_link_team(
    weak_peuple: str,
    expert_kind: str = "B4_EXPERT",
    weak_kind: str = "B1_DEBUTANT",
    bot_seed: int = 0,
) -> MixedTeamAgent:
    return MixedTeamAgent(
        agents_by_peuple={
            normalize_peuple(weak_peuple): make_agent(weak_kind, bot_seed=bot_seed)
        },
        default_agent=make_agent(expert_kind, bot_seed=bot_seed),
    )


def make_leader_team(
    leader_peuple: str,
    leader_kind: str = "B4_EXPERT",
    rest_kind: str = "B1_DEBUTANT",
    bot_seed: int = 0,
) -> MixedTeamAgent:
    return MixedTeamAgent(
        agents_by_peuple={
            normalize_peuple(leader_peuple): make_agent(leader_kind, bot_seed=bot_seed)
        },
        default_agent=make_agent(rest_kind, bot_seed=bot_seed),
    )


def make_shapley_coalition_team(
    circle_peuples: tuple[str, ...],
    expert_peuples: frozenset[str],
    expert_kind: str = "B4_EXPERT",
    neutral_kind: str = "B1_DEBUTANT",
    bot_seed: int = 0,
) -> MixedTeamAgent:
    norm_exp = {normalize_peuple(p) for p in expert_peuples}
    by_p: dict[str, Agent] = {}
    for p in circle_peuples:
        np = normalize_peuple(p)
        k = expert_kind if np in norm_exp else neutral_kind
        by_p[np] = make_agent(k, bot_seed=bot_seed)
    return MixedTeamAgent(agents_by_peuple=by_p)


def make_cross_play_team(
    circle_peuples: tuple[str, ...],
    kind_even: str = "B4_EXPERT",
    kind_odd: str = "B3_ATTENTIF",
    bot_seed: int = 0,
) -> MixedTeamAgent:
    """Équipe croisée indexée par rang universel des Peuples présents (invariante miroir/rotation)."""
    ordered = sorted(
        (normalize_peuple(p) for p in circle_peuples),
        key=lambda p: UNIVERSAL_RANK[p],
    )
    by_p: dict[str, Agent] = {}
    for idx, p in enumerate(ordered):
        k = kind_even if (idx % 2 == 0) else kind_odd
        by_p[p] = make_agent(k, bot_seed=bot_seed)
    return MixedTeamAgent(agents_by_peuple=by_p)
