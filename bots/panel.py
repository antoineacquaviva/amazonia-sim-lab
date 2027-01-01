"""Registre complet S2 des profils, styles chercheurs de failles, bornes et équipes mixtes."""

from __future__ import annotations

from collections.abc import Mapping

from bots.agents import (
    ATTENTIVE_TILE_CALIBRATION,
    AttentiveCoreAgent,
    FamilyRandomAgent,
    HeuristicParameterizedAgent,
    MyopicCoreAgent,
    OccasionalCoreAgent,
    UniformRandomAgent,
)
from bots.automates import AUTOMATE_KINDS, make_automate_agent
from bots.famille3 import FAMILLE3_KINDS, PRIME_EQUILIBRE_PCT, make_famille3_agent
from bots.projet import PROJET_KINDS, make_joueur_projet
from bots.routines_externes import ROUTINE_KINDS, make_routine
from bots.search import SearchReferenceAgent
from bots.surcouches import SURCOUCHE_KINDS, SURCOUCHES, envelopper
from bots.valuation import DEFAULT_WEIGHTS, ObjectiveMode, ValueWeights
from engine.assises import UNIVERSAL_RANK, normalize_peuple
from engine.core import Action, Agent
from engine.rng import BagPiece
from engine.state import (
    RULESET_PROFILE_RC,
    GameConfig,
    GameState,
    PlayerObservation,
    RulesetProfile,
)

AGENT_KINDS: tuple[str, ...] = (
    # Bornes & aléatoires
    "B0_FORET_SANS_DEFENSE",
    "B0_UNIFORME",
    "B0_FAMILLES",
    "C1_BULLE_AVEUGLE",
    "H1_PARAVENTS_OUVERTS",
    # Échelle réaliste
    "B1_DEBUTANT",
    "B2_FAMILIAL",
    "B3_ATTENTIF",
    "B4_EXPERT",
    "B5_QUASI_OPTIMAL",
    # Styles stratégiques & chercheurs de failles
    "STYLE_REMPART",
    "STYLE_SPRINTEUR",
    "STYLE_JARDINIER",
    "STYLE_SABOTEUR",
    "STYLE_CONTROLEUR",
    "STYLE_ETOUFFEUR",
    "STYLE_EGOISTE",
    "STYLE_SACRIFICATEUR",
    # Sondes de comportement : le même bot, sans la convention d'appariement pour bâtir à deux
    "B3_SANS_APPARIEMENT",
    "B4_SANS_APPARIEMENT",
    # Profil attentif non recalé orienté défense de forêt (référence feat/simulation-research)
    "B3_PRUDENT",
    # 6e style stratégique : Clairière / Éveil de la Forêt
    "STYLE_CLAIRIERE",
    # Bibliothèque des 6 routines réflexes Marche 3bis (A1..A6)
    *AUTOMATE_KINDS,
    # Recettes des deux études externes de robustesse (R00..R41, E1_*)
    *ROUTINE_KINDS,
    # Le joueur par anticipation, avec un plan de table (mini-plateau des fins anticipées)
    *PROJET_KINDS,
    # Tables à projet : un joueur du panel, plus les gestes d'une recette (mini-plateau des fins anticipées)
    *SURCOUCHE_KINDS,
    # 3e famille indépendante (déroulement moteur sans barème)
    *FAMILLE3_KINDS,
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
    sonde_coeur_atele: bool = False,
    sonde_gardiens_v1: bool = False,
    sonde_clairiere_audace: bool = False,
    convention_entraide: bool | None = None,
    tile_pose_bonus: float | None = None,
    prime_equilibre_pct: int | None = None,
) -> Agent:
    """Instancie un agent du panel par son nom canonique."""
    # Bornes & aléatoires
    if kind in ("B0_FORET_SANS_DEFENSE", "B0_UNIFORME"):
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
            convention_entraide=convention_entraide,
            tile_pose_bonus=tile_pose_bonus,
        )
    if kind == "H1_PARAVENTS_OUVERTS":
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
            convention_entraide=convention_entraide,
            tile_pose_bonus=tile_pose_bonus,
        )

    # Échelle réaliste
    if kind == "B1_DEBUTANT":
        return MyopicCoreAgent(bot_seed=bot_seed)
    if kind == "B2_FAMILIAL":
        return OccasionalCoreAgent(bot_seed=bot_seed)
    if kind in ("B3_ATTENTIF", "B3_SANS_APPARIEMENT", "B3_PRUDENT"):
        return HeuristicParameterizedAgent(
            bot_seed=bot_seed,
            horizon=5,
            partner_reasoning=2,
            temperature=0.0,
            tile_knowledge=1.0,
            objective=objective,
            weights=weights,
            target_ratio=target_ratio,
            tile_calibration=0.0 if kind == "B3_PRUDENT" else ATTENTIVE_TILE_CALIBRATION,
            tile_pose_bonus=tile_pose_bonus,
            pairing_convention=kind != "B3_SANS_APPARIEMENT",
            convention_entraide=convention_entraide,
            sonde_coeur_atele=sonde_coeur_atele if kind == "B3_ATTENTIF" else False,
            sonde_gardiens_v1=sonde_gardiens_v1 if kind == "B3_ATTENTIF" else False,
            sonde_clairiere_audace=sonde_clairiere_audace if kind == "B3_ATTENTIF" else False,
        )
    if kind in ("B4_EXPERT", "B4_SANS_APPARIEMENT"):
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
            pairing_convention=kind == "B4_EXPERT",
            convention_entraide=convention_entraide,
            tile_pose_bonus=tile_pose_bonus,
            sonde_coeur_atele=sonde_coeur_atele if kind == "B4_EXPERT" else False,
            sonde_gardiens_v1=sonde_gardiens_v1 if kind == "B4_EXPERT" else False,
            sonde_clairiere_audace=sonde_clairiere_audace if kind == "B4_EXPERT" else False,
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
            convention_entraide=convention_entraide,
            tile_pose_bonus=tile_pose_bonus,
        )

    # Styles stratégiques & chercheurs de failles
    if kind == "STYLE_REMPART":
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
    if kind == "STYLE_SPRINTEUR":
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
    if kind == "STYLE_JARDINIER":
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
            tile_calibration=ATTENTIVE_TILE_CALIBRATION,
        )
    if kind == "STYLE_SABOTEUR":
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
            tile_calibration=ATTENTIVE_TILE_CALIBRATION,
        )
    if kind == "STYLE_CONTROLEUR":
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
            tile_calibration=ATTENTIVE_TILE_CALIBRATION,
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
            tile_calibration=ATTENTIVE_TILE_CALIBRATION,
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
    if kind == "STYLE_CLAIRIERE":
        return HeuristicParameterizedAgent(
            bot_seed=bot_seed,
            horizon=5,
            partner_reasoning=2,
            temperature=0.0,
            tile_knowledge=1.0,
            objective=objective,
            weights=weights,
            target_ratio=target_ratio,
            clairiere_bonus=20.0,
            tile_calibration=ATTENTIVE_TILE_CALIBRATION,
        )

    if kind in FAMILLE3_KINDS:
        return make_famille3_agent(
            kind,
            bot_seed=bot_seed,
            objective=objective,
            target_ratio=target_ratio,
            convention_entraide=True if convention_entraide is None else bool(convention_entraide),
            prime_equilibre_pct=(
                PRIME_EQUILIBRE_PCT
                if prime_equilibre_pct is None
                else int(prime_equilibre_pct)
            ),
        )

    if kind in AUTOMATE_KINDS:
        return make_automate_agent(kind, bot_seed=bot_seed)

    if kind in ROUTINE_KINDS:
        return make_routine(kind, bot_seed=bot_seed)

    if kind in PROJET_KINDS:
        return make_joueur_projet(
            kind,
            bot_seed=bot_seed,
            objective=objective,
            target_ratio=target_ratio,
            convention_entraide=True if convention_entraide is None else bool(convention_entraide),
            prime_equilibre_pct=(
                PRIME_EQUILIBRE_PCT if prime_equilibre_pct is None else int(prime_equilibre_pct)
            ),
        )

    if kind in SURCOUCHE_KINDS:
        base = make_agent(
            SURCOUCHES[kind][0],
            bot_seed=bot_seed,
            objective=objective,
            target_ratio=target_ratio,
            weights=weights,
            convention_entraide=convention_entraide,
        )
        return envelopper(kind, base)

    raise ValueError(f"Profil d'agent inconnu : {kind!r}")


def make_game_setup(
    circle_peuples: tuple[str, ...],
    difficulty: str = "NORMAL",
    kind: str = "B3_ATTENTIF",
    *,
    bot_seed: int = 0,
    neutralized_tiles: frozenset[str] = frozenset(),
    hidden_neutralized_tiles: frozenset[str] = frozenset(),
    neutralize_nid_ponte: bool = True,
    continue_after_triomphe: bool = False,
    objective: ObjectiveMode = ObjectiveMode.EQUILIBRE,
    target_ratio: float = 0.65,
    ruleset_profile: RulesetProfile = RULESET_PROFILE_RC,
    central_card_override: str | None = "AUTO",
    convention_entraide: bool | None = None,
    tile_pose_bonus: float | None = None,
    prime_equilibre_pct: int | None = None,
    record_journal: bool = False,
) -> tuple[GameState, Agent]:
    """Crée (GameState, Agent) en activant automatiquement les drapeaux des bornes spéciales."""
    no_def = kind == "B0_FORET_SANS_DEFENSE"
    open_parav = kind == "H1_PARAVENTS_OUVERTS"
    cfg = GameConfig(
        peuples=circle_peuples,
        difficulty=difficulty,
        neutralized_tiles=neutralized_tiles,
        hidden_neutralized_tiles=hidden_neutralized_tiles,
        neutralize_nid_ponte=neutralize_nid_ponte,
        continue_after_triomphe=continue_after_triomphe,
        no_defenders_mode=no_def,
        open_paravents_bound=open_parav,
        ruleset_profile=ruleset_profile,
        central_card_override=central_card_override,
    )
    st = GameState(cfg, record_journal=record_journal)
    ag = make_agent(
        kind,
        bot_seed=bot_seed,
        objective=objective,
        target_ratio=target_ratio,
        convention_entraide=convention_entraide,
        tile_pose_bonus=tile_pose_bonus,
        prime_equilibre_pct=prime_equilibre_pct,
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
