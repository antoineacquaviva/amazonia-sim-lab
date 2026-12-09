"""Audit de Simplicité & Légèreté du Cœur V8.1 (100 % stdlib PyPy 3.11 / CPython 3.12).

Identifie les règles/mécanismes lourds ou fréquents, mesure :
1. La charge gestuelle et décisionnelle étape par étape (10 phases de tour V8.1).
2. La matrice 18 règles : fréquence de déclenchement (éligible & global), gestes physiques,
   richesse décisionnelle (entropie normalisée, taux de vrais dilemmes, taux de rails automatiques,
   enjeu contrefactuel en arbres par rollouts) et verdict éditorial en 4 quadrants :
   - Q1 : Fréquent & lourd mais utile -> À alléger / rationaliser
   - Q2 : Rare & faible valeur -> À supprimer ou fusionner
   - Q3 : Léger & haute valeur -> Pilier à préserver
   - Q4 : Décision quasi-rail -> Candidat à l'automatisation
3. 16 ablations et simplifications causales appariées CRN (même graine, dés, sac et assise)
   avec court-circuitage mathématique exact sur les assises où le Peuple requis est absent.
"""

from __future__ import annotations

import math
from collections.abc import Mapping, Sequence
from dataclasses import dataclass, replace
from typing import Any

from bots.b2_rollouts import determinize_state_from_obs, rollout_end_of_turn_trees
from bots.belief_and_ticks import (
    TargetFilter,
    build_belief_summary,
    resolve_step2_full_with_ticks,
)
from bots.heuristic_engine import (
    choose_b2,
    play_game_b2,
    score_decision_options_centitrees,
    score_target_b2,
)
from campaigns.designs import ALL_394_ORIENTED_ASSISES, LOT0_NEUTRE_PROFILES
from campaigns.stats_tools import cluster_means_ci95, paired_cluster_delta_ci95
from engine.core_engine import (
    DEC_ACCALMIE_6_1,
    DEC_CHOIX_CASE_GARDIEN,
    DEC_DEPLOIEMENT_NID_4_2,
    DEC_ECLOSION_NID_4_3A,
    DEC_ENVOUTEMENT_4_4,
    DEC_HARCELEMENT_4_3B,
    DEC_HUMAIN_CHAMAN_2_1,
    DEC_MAMMIFERE_DUEL_2,
    DEC_OISEAU_CHOIX_DE_4_1,
    DEC_OISEAU_VIGIE_1_3,
    DEC_OISEAU_VIGIE_RAYON_RASE,
    DEC_ORDRE_CONSTRUCTION_3_1,
    DEC_ORDRE_NID_4_3A,
    DEC_PATRON_DEMONTAGE_5_8,
    DEC_PLACEMENT_NID_3_1,
    DEC_POSE_DEFENSEUR_1,
    DEC_POSE_DEFENSEUR_2,
    DEC_REVE_ETOUFFER_4_4,
    DEC_REVE_INHALATION_4_4,
    DEC_REVISION_DEFENSEUR_2,
    DEC_SABOTAGE_CIBLE_4_2,
    apply_choice,
    get_edited_game_over,
    step_until_decision,
)
from engine.primitives import DecisionRequest, GameOver
from engine.state import (
    RULES_PRESET_V8_1,
    STEP_0_SETUP,
    STEP_1_2_DEAL,
    STEP_1_3_DICE,
    STEP_1_4_VIGIE,
    STEP_2_1_DEF1,
    STEP_2_2_DEF2,
    STEP_3_1_CONSTRUCT,
    STEP_4_1_ENGAGEMENT,
    STEP_4_2_SABOTAGES,
    STEP_4_3_ESSAIM,
    STEP_4_4_REVES,
    STEP_5_1_ATTACKS,
    STEP_6_1_ACCALMIE,
    STEP_6_2_BILAN,
    STEP_6_3_MENAGE,
    STEP_GAME_OVER,
    GameConfig,
    GameState,
)
from engine.telemetry import TelemetryTracker

__all__ = (
    "RULE_SPECS_ORDER",
    "SIMPLICITY_ABLATIONS_ORDER",
    "STEP_BUCKETS_ORDER",
    "SimplicityAuditConfig",
    "SimplicityTelemetryCollector",
    "compact_simplicity_audit_for_executive_digest",
    "estimate_simplicity_audit_extra_games_for_unit",
    "parse_simplicity_audit_config",
    "render_simplicity_audit_markdown_sections",
    "run_simplicity_audit_unit_pass",
    "summarize_simplicity_audit_from_db_rows",
)

STEP_BUCKETS_ORDER: tuple[str, ...] = (
    "STEP_1_PREPARATION",
    "STEP_2_1_DEF1",
    "STEP_2_2_DEF2_REVISION",
    "STEP_3_CONSTRUCTIONS",
    "STEP_4_1_OUVERTURE_BONUS",
    "STEP_4_2_SABOTAGES",
    "STEP_4_3_ESSAIM",
    "STEP_4_4_REVES",
    "STEP_5_ATTAQUES",
    "STEP_6_ACCALMIE_BILAN_MENAGE",
)

STEP_BUCKET_LABELS: dict[str, str] = {
    "STEP_1_PREPARATION": "1. Préparation, dés & Vigie",
    "STEP_2_1_DEF1": "2.1 Pose 1er Défenseur & Duel",
    "STEP_2_2_DEF2_REVISION": "2.2 Pose 2e Défenseur & révision",
    "STEP_3_CONSTRUCTIONS": "3. Constructions, Nids & Orphelins",
    "STEP_4_1_OUVERTURE_BONUS": "4.1 Ouverture paravents, dé O & bonus",
    "STEP_4_2_SABOTAGES": "4.2 Sabotages au Campement",
    "STEP_4_3_ESSAIM": "4.3 Éclosion & Harcèlement Essaim",
    "STEP_4_4_REVES": "4.4 Rêves 2 places, Envoûtement & Dérive",
    "STEP_5_ATTAQUES": "5. Attaques colonnes 1→6 & Patron",
    "STEP_6_ACCALMIE_BILAN_MENAGE": "6. Accalmie, Bilan & Ménage",
}


def _step_bucket_for_state(step: int) -> str:
    if step in (STEP_0_SETUP, STEP_1_2_DEAL, STEP_1_3_DICE, STEP_1_4_VIGIE):
        return "STEP_1_PREPARATION"
    if step == STEP_2_1_DEF1:
        return "STEP_2_1_DEF1"
    if step == STEP_2_2_DEF2:
        return "STEP_2_2_DEF2_REVISION"
    if step == STEP_3_1_CONSTRUCT:
        return "STEP_3_CONSTRUCTIONS"
    if step == STEP_4_1_ENGAGEMENT:
        return "STEP_4_1_OUVERTURE_BONUS"
    if step == STEP_4_2_SABOTAGES:
        return "STEP_4_2_SABOTAGES"
    if step == STEP_4_3_ESSAIM:
        return "STEP_4_3_ESSAIM"
    if step == STEP_4_4_REVES:
        return "STEP_4_4_REVES"
    if step == STEP_5_1_ATTACKS:
        return "STEP_5_ATTAQUES"
    if step in (STEP_6_1_ACCALMIE, STEP_6_2_BILAN, STEP_6_3_MENAGE, STEP_GAME_OVER):
        return "STEP_6_ACCALMIE_BILAN_MENAGE"
    return "STEP_6_ACCALMIE_BILAN_MENAGE"


@dataclass(frozen=True, slots=True)
class RuleSpec:
    rule_id: str
    label: str
    peuple_req: str | None
    heavy_score: int
    linked_ablation_id: str | None
    remediation_hint: str


RULE_SPECS: tuple[RuleSpec, ...] = (
    RuleSpec(
        "R01_PARAVENT_REVISION_2_2",
        "Révision muette Étape 2.2 (Réflexion → Définitif)",
        None,
        4,
        "S15_SANS_REVISION_2_2",
        "Alléger le nombre de passes de révision ou verrouiller dès la pose 2",
    ),
    RuleSpec(
        "R02_PATRON_INSPECTION_DEMONTAGE",
        "Le Patron (inspection & démontage 5.1)",
        None,
        4,
        None,
        "Simplifier l'inspection générale Cas B ou automatiser le démontage unique",
    ),
    RuleSpec(
        "R03_TIRAGES_BONUS_GARANTIS_1C",
        "Tirages bonus garantis Temps 1b/1c (1 / 2 machines)",
        None,
        2,
        None,
        "Standard de montée en charge des 3 Actes — conserver si fluide",
    ),
    RuleSpec(
        "R04_DEBORDEMENTS_RABATTEMENT",
        "Débordements latéraux (↻/↺) & Rabattements",
        None,
        4,
        "S01_SYMMETRIC_CORE_ONLY",
        "Unifier les règles de ciblage si coût cognitif supérieur au gain tactique",
    ),
    RuleSpec(
        "R05_CAMPEMENT_ET_SABOTAGES",
        "Sabotage au Campement (4.2 recul voisin)",
        None,
        3,
        "S16_SANS_CAMPEMENT",
        "Vérifier l'arbitrage Sabotage vs défense directe et le coût de manipulation",
    ),
    RuleSpec(
        "R06_ACCALMIE_PIEGE_PERSO",
        "Accalmie : poser son Piège personnel (2 Déf. debout)",
        None,
        2,
        None,
        "Condition simple mais dépendante des tours calmes ; garder tel quel si utile",
    ),
    RuleSpec(
        "R07_ACCALMIE_ENRACINEMENT_VOLONTAIRE",
        "Accalmie : Enracinement volontaire Gardien/Nid",
        None,
        3,
        None,
        "Vérifier si la fréquence en T1-T7 justifie la règle séparée de 3.1/Bilan",
    ),
    RuleSpec(
        "R08_CONSTRUCTIONS_FRONTIERES_3_1",
        "Constructions en frontière (Gardien / Rêve / Nid)",
        None,
        2,
        None,
        "Moteur central des 3 fins — préserver la lisibilité des placements",
    ),
    RuleSpec(
        "R09_MAMMIFERE_DUEL_BIDIRECTIONNEL",
        "Mammifère : Duel (blocage entrée & sortie)",
        "M",
        3,
        "S02_DUEL_ENTREE_SEULE",
        "Comparer à la variante entrée seule (S02) plus intuitive pour les joueurs",
    ),
    RuleSpec(
        "R10_REPTILE_CROC_1DEF_TABLE",
        "Reptile : Croc (1 Défenseur, toute la table)",
        "R",
        3,
        "S03_CROC_2DEF_COMME_PIEGE",
        "Aligner sur voisins (S04) ou 2 Défenseurs comme Piège (S03) si trop asymétrique",
    ),
    RuleSpec(
        "R11_OISEAU_VIGIE_RALLIEMENT",
        "Oiseau : Vigie mobile & Ralliement 2.1",
        "O",
        4,
        "S05_SANS_RALLIEMENT_VIGIE",
        "Règle à 2 exceptions (rayon Vigie + relocalisation rasée) : tester sans Ralliement",
    ),
    RuleSpec(
        "R12_OISEAU_CHOIX_DE_4_1",
        "Oiseau : choix secret entre 2 dés (4.1)",
        "O",
        2,
        "S07_OISEAU_SANS_CHOIX_DE",
        "Très léger physiquement ; fusionnable si gain < 0.3 pt",
    ),
    RuleSpec(
        "R13_HUMAIN_1ER_PION_LIBRE",
        "Humain : 1er Défenseur libre sur toute la table",
        "H",
        1,
        None,
        "Zéro geste supplémentaire, pilier identitaire léger",
    ),
    RuleSpec(
        "R14_INSECTES_ECLOSION_PARADE",
        "Insectes : Nids, Éclosion (4.3a) & Parade Essaim",
        "I",
        3,
        "S08_ESSAIM_CAP_3",
        "Contrôler la gestion de réserve 5 vs 3 jetons (S08)",
    ),
    RuleSpec(
        "R15_INSECTES_HARCELEMENT_COLONNE",
        "Insectes : Harcèlement de colonne (4.3b)",
        "I",
        4,
        "S09_ESSAIM_SANS_HARCELEMENT",
        "Micro-phase dédiée 4.3b : supprimer si coût de phase > gain stratégique",
    ),
    RuleSpec(
        "R16_ENTITES_ENVOUTEMENT_MARCHE_ARRIERE",
        "Entités : Altération (3) & Marche arrière (4.4→5)",
        "E",
        5,
        "S11_SANS_MARCHE_ARRIERE_E",
        "Règle la plus complexe du Cœur (jeton + cible Derrière + recul pt 5 + retour)",
    ),
    RuleSpec(
        "R17_REVES_2_PLACES_DERIVE_ETOUFFEMENT",
        "Rêves à 2 places : Dérive (1) vs Étouffement (2)",
        "ONIRIQUE",
        4,
        "S13_DERIVE_SAUTE_REVES",
        "Double comportement 1 vs 2 Défenseurs & repli : simplifier si choix rails",
    ),
    RuleSpec(
        "R18_REVES_INHALATION_COL1",
        "Inhalation col. 1 & auto-Repousse Rêves",
        "ONIRIQUE",
        3,
        "S12_REVE_AUTO_INHALE_COL1",
        "Automatiser l'Inhalation en col. 1 (S12) si l'option maintenir est un faux choix",
    ),
)

RULE_SPECS_ORDER: tuple[str, ...] = tuple(r.rule_id for r in RULE_SPECS)
RULE_SPECS_BY_ID: dict[str, RuleSpec] = {r.rule_id: r for r in RULE_SPECS}


@dataclass(frozen=True, slots=True)
class SimplicityAblationSpec:
    ablation_id: str
    label: str
    peuple_req: str | None
    kind: str  # "config" | "chooser" | "target_filter" | "step2" | "no_alt"
    linked_rule_id: str | None


SIMPLICITY_ABLATIONS: tuple[SimplicityAblationSpec, ...] = (
    SimplicityAblationSpec("S01_SYMMETRIC_CORE_ONLY", "Tronc symétrique seul (sans accessoires)", None, "config", "R04_DEBORDEMENTS_RABATTEMENT"),
    SimplicityAblationSpec("S02_DUEL_ENTREE_SEULE", "Duel M en entrée seule", "M", "config", "R09_MAMMIFERE_DUEL_BIDIRECTIONNEL"),
    SimplicityAblationSpec("S03_CROC_2DEF_COMME_PIEGE", "Croc R aligné sur 2 Défenseurs", "R", "config", "R10_REPTILE_CROC_1DEF_TABLE"),
    SimplicityAblationSpec("S04_CROC_VOISINS_SEULS", "Croc R restreint aux rayons voisins", "R", "config", "R10_REPTILE_CROC_1DEF_TABLE"),
    SimplicityAblationSpec("S05_SANS_RALLIEMENT_VIGIE", "Oiseau : Vigie sans Ralliement 2.1", "O", "config", "R11_OISEAU_VIGIE_RALLIEMENT"),
    SimplicityAblationSpec("S06_VIGIE_OUVRE_FRONTIERES", "Oiseau : Vigie ouvre aussi frontières", "O", "config", "R11_OISEAU_VIGIE_RALLIEMENT"),
    SimplicityAblationSpec("S07_OISEAU_SANS_CHOIX_DE", "Oiseau : dé fixe min(2d6) sans choix", "O", "chooser", "R12_OISEAU_CHOIX_DE_4_1"),
    SimplicityAblationSpec("S08_ESSAIM_CAP_3", "Insectes : réserve Essaim à 3 jetons", "I", "config", "R14_INSECTES_ECLOSION_PARADE"),
    SimplicityAblationSpec("S09_ESSAIM_SANS_HARCELEMENT", "Insectes : sans phase Harcèlement 4.3b", "I", "chooser", "R15_INSECTES_HARCELEMENT_COLONNE"),
    SimplicityAblationSpec("S10_ALTERATIONS_CAP_2", "Entités : réserve d'Altérations à 2", "E", "config", "R16_ENTITES_ENVOUTEMENT_MARCHE_ARRIERE"),
    SimplicityAblationSpec("S11_SANS_MARCHE_ARRIERE_E", "Entités : sans Altération/Marche arrière", "E", "no_alt", "R16_ENTITES_ENVOUTEMENT_MARCHE_ARRIERE"),
    SimplicityAblationSpec("S12_REVE_AUTO_INHALE_COL1", "Rêves : Inhalation auto en col. 1", "ONIRIQUE", "config", "R18_REVES_INHALATION_COL1"),
    SimplicityAblationSpec("S13_DERIVE_SAUTE_REVES", "Rêves : Dérive saute les Rêves voisins", "ONIRIQUE", "config", "R17_REVES_2_PLACES_DERIVE_ETOUFFEMENT"),
    SimplicityAblationSpec("S14_REVE_ENTREE_COLS_4_6", "Rêves : entrée autorisée colonnes 4–6", "ONIRIQUE", "config", "R17_REVES_2_PLACES_DERIVE_ETOUFFEMENT"),
    SimplicityAblationSpec("S15_SANS_REVISION_2_2", "Étape 2.2 : zéro passe de révision", None, "step2", "R01_PARAVENT_REVISION_2_2"),
    SimplicityAblationSpec("S16_SANS_CAMPEMENT", "Suppression du Campement / Sabotages", None, "target_filter", "R05_CAMPEMENT_ET_SABOTAGES"),
)

SIMPLICITY_ABLATIONS_ORDER: tuple[str, ...] = tuple(a.ablation_id for a in SIMPLICITY_ABLATIONS)
SIMPLICITY_ABLATIONS_BY_ID: dict[str, SimplicityAblationSpec] = {
    a.ablation_id: a for a in SIMPLICITY_ABLATIONS
}


def is_peuple_req_satisfied(req: str | None, peuples: Sequence[str]) -> bool:
    if req is None:
        return True
    if req == "ONIRIQUE":
        return any(p in ("H", "E", "I") for p in peuples)
    if req == "ANIMAL":
        return any(p in ("M", "R", "O") for p in peuples)
    return req in peuples


@dataclass(frozen=True, slots=True)
class SimplicityAuditConfig:
    enabled: bool = False
    include_ablations: bool = True
    ablation_reps_cap: int = 16
    rollout_checks_per_game: int = 3
    rollout_det_count: int = 2
    gardien_reve_rollouts: int = 0

    def to_dict(self) -> dict[str, Any]:
        return {
            "enabled": bool(self.enabled),
            "include_ablations": bool(self.include_ablations),
            "ablation_reps_cap": int(self.ablation_reps_cap),
            "rollout_checks_per_game": int(self.rollout_checks_per_game),
            "rollout_det_count": int(self.rollout_det_count),
            "gardien_reve_rollouts": int(self.gardien_reve_rollouts),
        }


def parse_simplicity_audit_config(raw: Any) -> SimplicityAuditConfig:
    if raw is None or raw is False:
        return SimplicityAuditConfig(enabled=False)
    if raw is True:
        return SimplicityAuditConfig(enabled=True)
    if not isinstance(raw, Mapping):
        raise TypeError(f"simplicity_audit invalide (attendu objet ou booléen) : {raw!r}")
    return SimplicityAuditConfig(
        enabled=bool(raw.get("enabled", True)),
        include_ablations=bool(raw.get("include_ablations", True)),
        ablation_reps_cap=max(0, int(raw.get("ablation_reps_cap", 16))),
        rollout_checks_per_game=max(0, int(raw.get("rollout_checks_per_game", 3))),
        rollout_det_count=max(0, int(raw.get("rollout_det_count", 2))),
        gardien_reve_rollouts=max(0, int(raw.get("gardien_reve_rollouts", 0))),
    )


def estimate_simplicity_audit_extra_games_for_unit(unit: Mapping[str, Any]) -> int:
    raw = unit.get("simplicity_audit")
    if not isinstance(raw, Mapping) or not raw.get("enabled"):
        return 0
    if not raw.get("include_ablations", True):
        return 0
    n_games = int(unit.get("n_games", 0))
    cap = int(raw.get("ablation_reps_cap", 16))
    reps_ab = min(n_games, max(0, cap))
    if reps_ab <= 0:
        return 0
    peuples = tuple(str(p) for p in (unit.get("peuples") or ()))
    eligible_cnt = sum(1 for a in SIMPLICITY_ABLATIONS if is_peuple_req_satisfied(a.peuple_req, peuples))
    return reps_ab * eligible_cnt


def _decision_to_rule_id(state: GameState, req: DecisionRequest, choice: Any) -> str | None:
    dt = str(req.decision_type)
    if dt in (DEC_POSE_DEFENSEUR_2, DEC_REVISION_DEFENSEUR_2):
        return "R01_PARAVENT_REVISION_2_2"
    if dt == DEC_PATRON_DEMONTAGE_5_8:
        return "R02_PATRON_INSPECTION_DEMONTAGE"
    if dt == DEC_SABOTAGE_CIBLE_4_2:
        return "R05_CAMPEMENT_ET_SABOTAGES"
    if dt in (DEC_ORDRE_CONSTRUCTION_3_1, DEC_CHOIX_CASE_GARDIEN):
        return "R08_CONSTRUCTIONS_FRONTIERES_3_1"
    if dt == DEC_MAMMIFERE_DUEL_2:
        return "R09_MAMMIFERE_DUEL_BIDIRECTIONNEL"
    if dt in (DEC_OISEAU_VIGIE_1_3, DEC_OISEAU_VIGIE_RAYON_RASE):
        return "R11_OISEAU_VIGIE_RALLIEMENT"
    if dt == DEC_OISEAU_CHOIX_DE_4_1:
        return "R12_OISEAU_CHOIX_DE_4_1"
    if dt in (DEC_PLACEMENT_NID_3_1, DEC_ORDRE_NID_4_3A, DEC_ECLOSION_NID_4_3A, DEC_DEPLOIEMENT_NID_4_2):
        return "R14_INSECTES_ECLOSION_PARADE"
    if dt == DEC_HARCELEMENT_4_3B:
        return "R15_INSECTES_HARCELEMENT_COLONNE"
    if dt == DEC_ENVOUTEMENT_4_4:
        return "R16_ENTITES_ENVOUTEMENT_MARCHE_ARRIERE"
    if dt == DEC_REVE_ETOUFFER_4_4:
        return "R17_REVES_2_PLACES_DERIVE_ETOUFFEMENT"
    if dt == DEC_REVE_INHALATION_4_4:
        return "R18_REVES_INHALATION_COL1"
    if dt == DEC_POSE_DEFENSEUR_1:
        peuple = state.cfg.peuples[req.decideur]
        if peuple == "H":
            return "R13_HUMAIN_1ER_PION_LIBRE"
        if isinstance(choice, tuple) and choice:
            if choice[0] == "DEPOT":
                return "R05_CAMPEMENT_ET_SABOTAGES"
            if choice[0] == "FORET" and int(choice[1]) != req.decideur:
                return "R11_OISEAU_VIGIE_RALLIEMENT"
        return None
    if dt == DEC_ACCALMIE_6_1:
        if isinstance(choice, tuple) and choice:
            tag = str(choice[0])
            if tag == "POSER_CROC":
                return "R10_REPTILE_CROC_1DEF_TABLE"
            if tag in ("ENRACINER_GARDIEN", "ENRACINER_NID"):
                return "R07_ACCALMIE_ENRACINEMENT_VOLONTAIRE"
            if tag == "POSER_PIEGE_PERSO":
                return "R06_ACCALMIE_PIEGE_PERSO"
        opts = req.options
        if any(isinstance(o, tuple) and o and o[0] == "POSER_CROC" for o in opts):
            return "R10_REPTILE_CROC_1DEF_TABLE"
        if any(isinstance(o, tuple) and o and o[0] in ("ENRACINER_GARDIEN", "ENRACINER_NID") for o in opts):
            return "R07_ACCALMIE_ENRACINEMENT_VOLONTAIRE"
        if any(isinstance(o, tuple) and o and o[0] == "POSER_PIEGE_PERSO" for o in opts):
            return "R06_ACCALMIE_PIEGE_PERSO"
        return None
    return None


def _rule_bucket_for_decision_type(state: GameState, req: DecisionRequest, choice: Any) -> str | None:
    rid = _decision_to_rule_id(state, req, choice)
    if rid is not None:
        return rid
    return None


class SimplicityTelemetryCollector:
    """Proxy télémétrique transparent mesurant la charge par étape, la fréquence des 18 règles et la richesse de jeu."""

    def __init__(
        self,
        *,
        rollout_checks_per_game: int = 3,
        rollout_det_count: int = 2,
    ) -> None:
        self.inner = TelemetryTracker(check_invariants_each_step=False)
        self.rollout_checks_per_game = max(0, int(rollout_checks_per_game))
        self.rollout_det_count = max(0, int(rollout_det_count))
        self.step_phys_ops: dict[str, int] = {k: 0 for k in STEP_BUCKETS_ORDER}
        self.step_decisions: dict[str, int] = {k: 0 for k in STEP_BUCKETS_ORDER}
        self.rule_triggers: dict[str, int] = {k: 0 for k in RULE_SPECS_ORDER}
        self.rule_phys_ops: dict[str, int] = {k: 0 for k in RULE_SPECS_ORDER}
        # [n_dec_multi, sum_n_opts, sum_entropy_bits, true_dilemmas, rails, rollout_checks, sum_rollout_gap]
        self.rule_richness: dict[str, list[float]] = {
            k: [0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0] for k in RULE_SPECS_ORDER
        }
        self.global_dec_multi: int = 0
        self.global_sum_opts: int = 0
        self.global_sum_entropy: float = 0.0
        self.global_true_dilemmas: int = 0
        self.global_rails: int = 0
        self.global_rollout_checks: int = 0
        self.global_rollout_gap_sum: float = 0.0
        self._rollouts_done: int = 0
        self._last_rule_step_hint: dict[int, str] = {}

    def __getattr__(self, name: str) -> Any:
        return getattr(self.inner, name)

    def _add_rule_trigger(self, state: GameState, rule_id: str, ops: int = 0) -> None:
        if state.post_early_victory:
            return
        if rule_id in self.rule_triggers:
            self.rule_triggers[rule_id] += 1
            if ops > 0:
                self.rule_phys_ops[rule_id] += ops

    def record_physical_ops(self, state: GameState, count: int) -> None:
        self.inner.record_physical_ops(state, count)
        if count <= 0 or state.post_early_victory:
            return
        sb = _step_bucket_for_state(state.step)
        self.step_phys_ops[sb] += int(count)
        hint_rid = self._last_rule_step_hint.get(state.step)
        if hint_rid is not None and hint_rid in self.rule_phys_ops:
            self.rule_phys_ops[hint_rid] += int(count)
        elif state.step == STEP_2_2_DEF2:
            self.rule_phys_ops["R01_PARAVENT_REVISION_2_2"] += int(count)
        elif state.step == STEP_4_2_SABOTAGES:
            self.rule_phys_ops["R05_CAMPEMENT_ET_SABOTAGES"] += int(count)
        elif state.step == STEP_4_3_ESSAIM:
            self.rule_phys_ops["R14_INSECTES_ECLOSION_PARADE"] += int(count)
        elif state.step == STEP_3_1_CONSTRUCT:
            self.rule_phys_ops["R08_CONSTRUCTIONS_FRONTIERES_3_1"] += int(count)

    def record_player_decision(self, state: GameState, seat: int) -> None:
        self.inner.record_player_decision(state, seat)
        if state.post_early_victory:
            return
        sb = _step_bucket_for_state(state.step)
        self.step_decisions[sb] += 1

    def on_decision_callback(self, state: GameState, req: DecisionRequest, choice: Any) -> None:
        if state.post_early_victory:
            return
        rid = _rule_bucket_for_decision_type(state, req, choice)
        if rid is not None:
            self._last_rule_step_hint[state.step] = rid
        opts = req.options
        k = len(opts)
        if k < 2:
            return
        sb = _step_bucket_for_state(state.step)
        # Les ticks de Step 2 déclenchent la callback sans record_player_decision engine : déjà comptés sinon si hors Step 2
        _ = sb
        obs = state.get_observation(req.decideur)
        belief = build_belief_summary(obs, state.cfg, infer_ally_signals=True)
        scores = score_decision_options_centitrees(obs, state.cfg, belief, req)
        if len(scores) != k or k < 2:
            return
        indexed = sorted(enumerate(scores), key=lambda kv: kv[1], reverse=True)
        best_idx, best_sc = indexed[0]
        second_idx, second_sc = indexed[1]
        gap = max(0.0, float(best_sc - second_sc))

        tau = 20.0
        probs: list[float] = []
        total_w = 0.0
        for s_val in scores:
            z = (float(s_val) - float(best_sc)) / tau
            w = math.exp(z) if z > -50.0 else 0.0
            probs.append(w)
            total_w += w
        entropy_bits = 0.0
        if total_w > 0.0:
            for w in probs:
                p = w / total_w
                if p > 1e-12:
                    entropy_bits -= p * math.log2(p)
        max_ent = math.log2(float(k))
        norm_entropy = (entropy_bits / max_ent) if max_ent > 1e-9 else 0.0
        is_dilemma = 1.0 if gap <= 18.0 else 0.0
        is_rail = 1.0 if gap >= 65.0 else 0.0

        self.global_dec_multi += 1
        self.global_sum_opts += k
        self.global_sum_entropy += norm_entropy
        if is_dilemma > 0.0:
            self.global_true_dilemmas += 1
        if is_rail > 0.0:
            self.global_rails += 1

        if rid is not None and rid in self.rule_richness:
            rr = self.rule_richness[rid]
            rr[0] += 1.0
            rr[1] += float(k)
            rr[2] += norm_entropy
            rr[3] += is_dilemma
            rr[4] += is_rail

        # Rollout contrefactuel d'enjeu réel sur les décisions avec vraie pile WAIT_DECISION
        can_rollout = (
            self.rollout_det_count > 0
            and self._rollouts_done < self.rollout_checks_per_game
            and state._continuation
            and state._continuation[-1][0] == "WAIT_DECISION"
            and gap <= 55.0
        )
        if can_rollout:
            self._rollouts_done += 1
            opt_a = opts[best_idx]
            opt_b = opts[second_idx]
            sum_diff = 0.0
            for det_i in range(self.rollout_det_count):
                det_a = determinize_state_from_obs(state, obs, det_idx=det_i)
                det_b = det_a.clone()
                apply_choice(det_a, opt_a, telemetry=None)
                apply_choice(det_b, opt_b, telemetry=None)
                va = rollout_end_of_turn_trees(det_a, chooser=choose_b2, max_steps=350)
                vb = rollout_end_of_turn_trees(det_b, chooser=choose_b2, max_steps=350)
                sum_diff += abs(float(va) - float(vb))
            mean_gap = sum_diff / float(self.rollout_det_count)
            self.global_rollout_checks += 1
            self.global_rollout_gap_sum += mean_gap
            if rid is not None and rid in self.rule_richness:
                self.rule_richness[rid][5] += 1.0
                self.rule_richness[rid][6] += mean_gap

    def on_decision_applied(self, state: GameState, req: Any, choice: Any) -> None:
        self.inner.on_decision_applied(state, req, choice)
        rid = _decision_to_rule_id(state, req, choice)
        if rid is not None:
            self._last_rule_step_hint[state.step] = rid
            if rid == "R01_PARAVENT_REVISION_2_2" and req.decision_type == DEC_REVISION_DEFENSEUR_2:
                act = str(choice[0]) if isinstance(choice, tuple) and choice else ""
                if act in ("DEPLACER_REFLEXION", "DEPLACER_DEFINITIF", "VERROUILLER_DEFINITIF"):
                    self._add_rule_trigger(state, "R01_PARAVENT_REVISION_2_2")
            elif rid == "R13_HUMAIN_1ER_PION_LIBRE":
                if isinstance(choice, tuple) and choice:
                    tag = str(choice[0])
                    is_foreign = (tag == "FORET" and int(choice[1]) != req.decideur) or (
                        tag in ("LISIERE", "REVE", "DEPOT")
                    )
                    if is_foreign:
                        self._add_rule_trigger(state, "R13_HUMAIN_1ER_PION_LIBRE")
            elif rid == "R09_MAMMIFERE_DUEL_BIDIRECTIONNEL":
                if isinstance(choice, tuple) and choice and choice[0] != "PASSER":
                    self._add_rule_trigger(state, "R09_MAMMIFERE_DUEL_BIDIRECTIONNEL")
            elif rid == "R10_REPTILE_CROC_1DEF_TABLE":
                if isinstance(choice, tuple) and choice and choice[0] == "POSER_CROC":
                    self._add_rule_trigger(state, "R10_REPTILE_CROC_1DEF_TABLE")
            elif rid == "R06_ACCALMIE_PIEGE_PERSO":
                if isinstance(choice, tuple) and choice and choice[0] == "POSER_PIEGE_PERSO":
                    self._add_rule_trigger(state, "R06_ACCALMIE_PIEGE_PERSO")
            elif (
                rid == "R07_ACCALMIE_ENRACINEMENT_VOLONTAIRE"
                and isinstance(choice, tuple)
                and choice
                and choice[0] in ("ENRACINER_GARDIEN", "ENRACINER_NID")
            ):
                self._add_rule_trigger(state, "R07_ACCALMIE_ENRACINEMENT_VOLONTAIRE")

    def on_after_engagement_markers(self, state: GameState) -> None:
        self.inner.on_after_engagement_markers(state)
        for b_card, b_col in state.get_bonus_draws_info():
            if 1 <= int(b_card) <= 12 and int(b_col) > 0:
                self._add_rule_trigger(state, "R03_TIRAGES_BONUS_GARANTIS_1C", ops=2)

    def on_patron_revealed(
        self,
        state: GameState,
        seat_p: int,
        *,
        ab_engaged: bool,
        bu_engaged: bool,
        twin_strike: bool,
    ) -> None:
        self.inner.on_patron_revealed(
            state, seat_p, ab_engaged=ab_engaged, bu_engaged=bu_engaged, twin_strike=twin_strike
        )
        self._add_rule_trigger(state, "R02_PATRON_INSPECTION_DEMONTAGE")

    def on_patron_dismantle(self, state: GameState, ray: int, tid: str) -> None:
        self.inner.on_patron_dismantle(state, ray, tid)
        self._add_rule_trigger(state, "R02_PATRON_INSPECTION_DEMONTAGE")

    def on_machine_strike_resolved(
        self,
        state: GameState,
        mr: int,
        mt: int,
        col: int,
        tr: int,
        tp: int,
        *,
        seuil: int,
        outcome: str,
        mode_cible: str,
    ) -> None:
        self.inner.on_machine_strike_resolved(
            state, mr, mt, col, tr, tp, seuil=seuil, outcome=outcome, mode_cible=mode_cible
        )
        if mode_cible in ("DEBORDEMENT_HORAIRE", "DEBORDEMENT_ANTIHORAIRE", "RABATTEMENT_SUR_PLACE"):
            self._add_rule_trigger(state, "R04_DEBORDEMENTS_RABATTEMENT")

    def on_campement_activated(self, state: GameState) -> None:
        self.inner.on_campement_activated(state)
        self._add_rule_trigger(state, "R05_CAMPEMENT_ET_SABOTAGES")

    def on_sabotage_resolved(self, state: GameState, seat: int, *, moved: bool) -> None:
        self.inner.on_sabotage_resolved(state, seat, moved=moved)
        self._add_rule_trigger(state, "R05_CAMPEMENT_ET_SABOTAGES")

    def on_trap_parry(self, state: GameState, tr: int, tp: int, *, was_croc: bool) -> None:
        self.inner.on_trap_parry(state, tr, tp, was_croc=was_croc)
        if was_croc:
            self._add_rule_trigger(state, "R10_REPTILE_CROC_1DEF_TABLE")
        else:
            self._add_rule_trigger(state, "R06_ACCALMIE_PIEGE_PERSO")

    def on_tile_constructed(self, state: GameState, tid: str, *, loc: tuple[Any, ...]) -> None:
        self.inner.on_tile_constructed(state, tid, loc=loc)
        self._add_rule_trigger(state, "R08_CONSTRUCTIONS_FRONTIERES_3_1")

    def on_duel_block(self, state: GameState, mr: int, mt: int, *, kind: str, consec_turns: int) -> None:
        self.inner.on_duel_block(state, mr, mt, kind=kind, consec_turns=consec_turns)
        self._add_rule_trigger(state, "R09_MAMMIFERE_DUEL_BIDIRECTIONNEL")

    def on_ralliement_def1(self, state: GameState, seat: int, r: int, p: int) -> None:
        self.inner.on_ralliement_def1(state, seat, r, p)
        self._add_rule_trigger(state, "R11_OISEAU_VIGIE_RALLIEMENT")

    def on_vigie_choice(self, state: GameState, *, prev_ray: int | None, new_ray: int) -> None:
        self.inner.on_vigie_choice(state, prev_ray=prev_ray, new_ray=new_ray)
        self._add_rule_trigger(state, "R11_OISEAU_VIGIE_RALLIEMENT")

    def on_oiseau_die_choice(self, state: GameState, card: int, d1: int, d2: int, chosen_d: int) -> None:
        self.inner.on_oiseau_die_choice(state, card, d1, d2, chosen_d)
        self._add_rule_trigger(state, "R12_OISEAU_CHOIX_DE_4_1")

    def on_eclosion_choice(self, state: GameState, m_num: int, *, on_nid_parcel: bool) -> None:
        self.inner.on_eclosion_choice(state, m_num, on_nid_parcel=on_nid_parcel)
        self._add_rule_trigger(state, "R14_INSECTES_ECLOSION_PARADE")

    def on_classical_parade(
        self,
        state: GameState,
        tr: int,
        tp: int,
        *,
        seuil: int,
        n_defs: int,
        n_ins: int,
        ins_used: int,
        newly_laid: int,
    ) -> None:
        self.inner.on_classical_parade(
            state, tr, tp, seuil=seuil, n_defs=n_defs, n_ins=n_ins, ins_used=ins_used, newly_laid=newly_laid
        )
        if ins_used > 0:
            self._add_rule_trigger(state, "R14_INSECTES_ECLOSION_PARADE")

    def on_harcelement(self, state: GameState, r: int, mt: int, dst_col: int) -> None:
        self.inner.on_harcelement(state, r, mt, dst_col)
        self._add_rule_trigger(state, "R15_INSECTES_HARCELEMENT_COLONNE")

    def on_envoutement(self, state: GameState, r: int, mt: int) -> None:
        self.inner.on_envoutement(state, r, mt)
        self._add_rule_trigger(state, "R16_ENTITES_ENVOUTEMENT_MARCHE_ARRIERE")

    def on_marche_arriere_resolved(
        self,
        state: GameState,
        mr: int,
        mt: int,
        col: int,
        tr: int,
        tp: int,
        *,
        outcome: str,
        recul_moved: bool,
        mode_cible: str,
    ) -> None:
        self.inner.on_marche_arriere_resolved(
            state, mr, mt, col, tr, tp, outcome=outcome, recul_moved=recul_moved, mode_cible=mode_cible
        )
        self._add_rule_trigger(state, "R16_ENTITES_ENVOUTEMENT_MARCHE_ARRIERE")

    def on_reve_v81_mode(self, state: GameState, slot_id: str, col_1_6: int, *, mode: str) -> None:
        self.inner.on_reve_v81_mode(state, slot_id, col_1_6, mode=mode)
        self._add_rule_trigger(state, "R17_REVES_2_PLACES_DERIVE_ETOUFFEMENT")

    def on_inhalation_choice(self, state: GameState, slot_id: str, *, inhaled: bool) -> None:
        self.inner.on_inhalation_choice(state, slot_id, inhaled=inhaled)
        self._add_rule_trigger(state, "R18_REVES_INHALATION_COL1")

    def on_reve_auto_repousse_col1(self, state: GameState, slot_id: str) -> None:
        self.inner.on_reve_auto_repousse_col1(state, slot_id)
        self._add_rule_trigger(state, "R18_REVES_INHALATION_COL1")


class _NoAltTelemetryProxy:
    """Purge toute Altération dès qu'elle est posée afin d'isoler l'ablation S11 sans Marche arrière."""

    def __init__(self, inner: Any) -> None:
        self._inner = inner

    def __getattr__(self, name: str) -> Any:
        return getattr(self._inner, name)

    def _clear_all(self, state: GameState) -> None:
        for r in range(state.cfg.n_players):
            for mt in (0, 1):
                if state.has_machine_alteration(r, mt):
                    state.set_machine_alteration(r, mt, False)
                    state.alteration_reserve += 1

    def on_envoutement(self, state: GameState, r: int, mt: int) -> None:
        self._clear_all(state)
        if self._inner is not None and hasattr(self._inner, "on_envoutement"):
            self._inner.on_envoutement(state, r, mt)

    def on_alteration_triggered(self, state: GameState, r: int, mt: int) -> None:
        self._clear_all(state)
        if self._inner is not None and hasattr(self._inner, "on_alteration_triggered"):
            self._inner.on_alteration_triggered(state, r, mt)


def _play_b2_with_simplicity_ablation(
    state: GameState,
    *,
    ablation_id: str,
    gardien_reve_rollouts: int = 0,
    telemetry: Any | None = None,
    max_steps: int = 2000,
) -> GameOver:
    """Exécute B2 avec une ablation/simplification causale donnée (100 % stdlib & public API)."""
    _ = gardien_reve_rollouts
    spec = SIMPLICITY_ABLATIONS_BY_ID[ablation_id]
    eff_k_max = 0 if ablation_id == "S15_SANS_REVISION_2_2" else 2
    eff_telemetry = _NoAltTelemetryProxy(telemetry) if spec.kind == "no_alt" else telemetry

    target_filter: TargetFilter | None = None
    if ablation_id == "S16_SANS_CAMPEMENT":
        def _no_campement_filter(tgt: tuple[Any, ...], _is_first: bool) -> bool:
            return str(tgt[0]) != "DEPOT"

        target_filter = _no_campement_filter

    def _chooser(st_now: GameState, dec_now: DecisionRequest) -> Any:
        dt = str(dec_now.decision_type)
        opts = dec_now.options
        if ablation_id == "S07_OISEAU_SANS_CHOIX_DE" and dt == DEC_OISEAU_CHOIX_DE_4_1 and opts:
            return min(int(o) for o in opts)
        if (
            ablation_id == "S09_ESSAIM_SANS_HARCELEMENT"
            and dt == DEC_HARCELEMENT_4_3B
            and ("PASSER",) in opts
        ):
            return ("PASSER",)
        return choose_b2(st_now, dec_now)

    def _purge_alt_if_needed(st_now: GameState) -> None:
        if spec.kind != "no_alt":
            return
        for r in range(st_now.cfg.n_players):
            for mt in (0, 1):
                if st_now.has_machine_alteration(r, mt):
                    st_now.set_machine_alteration(r, mt, False)
                    st_now.alteration_reserve += 1

    steps = 0
    while True:
        steps += 1
        if steps > max_steps:
            raise RuntimeError(f"Garde-fou max_steps={max_steps} dépassé (ablation={ablation_id})")
        _purge_alt_if_needed(state)
        out = step_until_decision(state, max_internal_steps=max(2000, max_steps), telemetry=eff_telemetry)
        _purge_alt_if_needed(state)
        if isinstance(out, GameOver):
            return out
        if state.step in (STEP_2_1_DEF1, STEP_2_2_DEF2) and out.decision_type in (
            DEC_HUMAIN_CHAMAN_2_1,
            DEC_POSE_DEFENSEUR_1,
            DEC_POSE_DEFENSEUR_2,
        ):
            resolve_step2_full_with_ticks(
                state,
                score_target_b2,
                k_max_passes=eff_k_max,
                epsilon_base=24.0,
                epsilon_step=12.0,
                target_filter=target_filter,
                telemetry=eff_telemetry,
            )
            continue
        ch = _chooser(state, out)
        apply_choice(state, ch, telemetry=eff_telemetry)


def _ablation_cfg(base_cfg: GameConfig, ablation_id: str) -> GameConfig:
    if ablation_id == "S01_SYMMETRIC_CORE_ONLY":
        return replace(base_cfg, symmetric_core_only=True)
    if ablation_id == "S02_DUEL_ENTREE_SEULE":
        return replace(base_cfg, probe_duel_entry_only=True)
    if ablation_id == "S03_CROC_2DEF_COMME_PIEGE":
        return replace(base_cfg, probe_croc_2def=True)
    if ablation_id == "S04_CROC_VOISINS_SEULS":
        return replace(base_cfg, v81_croc_neighbors_only=True)
    if ablation_id == "S05_SANS_RALLIEMENT_VIGIE":
        return replace(base_cfg, probe_no_ralliement=True)
    if ablation_id == "S06_VIGIE_OUVRE_FRONTIERES":
        return replace(base_cfg, v81_vigie_opens_frontiers=True)
    if ablation_id == "S08_ESSAIM_CAP_3":
        return replace(base_cfg, v81_essaim_cap=3)
    if ablation_id == "S10_ALTERATIONS_CAP_2":
        return replace(base_cfg, v81_alterations_cap=2)
    if ablation_id == "S12_REVE_AUTO_INHALE_COL1":
        return replace(base_cfg, v81_auto_inhale_col1=True)
    if ablation_id == "S13_DERIVE_SAUTE_REVES":
        return replace(base_cfg, v81_ordinary_drift_jumps_reves=True)
    if ablation_id == "S14_REVE_ENTREE_COLS_4_6":
        return replace(base_cfg, v81_reve_entry_cols_4_6=True)
    return base_cfg


def run_simplicity_audit_unit_pass(
    *,
    mode: int,
    peuples: tuple[str, ...],
    exp_seed: int,
    rep_start: int,
    n_games: int,
    tile_profiles: tuple[tuple[str, str], ...],
    assise_key: str,
    simp_cfg: SimplicityAuditConfig,
    profil_piste: str = "P5_12233",
    rules_preset: str = RULES_PRESET_V8_1,
) -> dict[str, Any]:
    """Exécute la passe d'audit Simplicité & Légèreté V8.1 sur une unité (1 assise orientée)."""
    n_pl = len(peuples)
    eff_profiles = tile_profiles if tile_profiles else LOT0_NEUTRE_PROFILES

    def _make_cfg(rep_id: int) -> GameConfig:
        return GameConfig(
            n_players=n_pl,
            mode=mode,
            peuples=peuples,
            exp_seed=exp_seed,
            rep_id=rep_id,
            tile_profiles=eff_profiles,
            profil_piste=profil_piste,
            rules_preset=rules_preset,
            continue_after_early_victory=True,
        )

    step_ops_acc: dict[str, int] = {k: 0 for k in STEP_BUCKETS_ORDER}
    step_dec_acc: dict[str, int] = {k: 0 for k in STEP_BUCKETS_ORDER}
    rule_trig_acc: dict[str, int] = {k: 0 for k in RULE_SPECS_ORDER}
    rule_games_trig_acc: dict[str, int] = {k: 0 for k in RULE_SPECS_ORDER}
    rule_ops_acc: dict[str, int] = {k: 0 for k in RULE_SPECS_ORDER}
    rule_rich_acc: dict[str, list[float]] = {k: [0.0] * 7 for k in RULE_SPECS_ORDER}

    g_dec_multi = 0
    g_sum_opts = 0
    g_sum_ent = 0.0
    g_dilemmas = 0
    g_rails = 0
    g_roll_cnt = 0
    g_roll_gap_sum = 0.0

    sum_phys_ed = 0
    sum_dec_ed = 0
    sum_turns_ed = 0
    sum_fidd_ed = 0.0

    base_ed_ratios: list[float] = []
    base_t8_ratios: list[float] = []
    base_ops_ed: list[int] = []
    base_early_flags: list[int] = []

    for g_idx in range(n_games):
        rep_id = rep_start + g_idx
        cfg = _make_cfg(rep_id)
        st = GameState(cfg)
        col = SimplicityTelemetryCollector(
            rollout_checks_per_game=simp_cfg.rollout_checks_per_game,
            rollout_det_count=simp_cfg.rollout_det_count,
        )
        go_t8 = play_game_b2(
            st,
            gardien_reve_rollouts=simp_cfg.gardien_reve_rollouts,
            telemetry=col,
            on_decision=col.on_decision_callback,
        )
        go_ed = get_edited_game_over(st, go_t8)
        s_ed = col.inner.v80_summary(edited=True)

        base_ed_ratios.append(float(go_ed.ratio_arbres))
        base_t8_ratios.append(float(go_t8.ratio_arbres))
        base_ops_ed.append(int(s_ed.total_physical_ops))
        base_early_flags.append(1 if str(go_ed.cause_fin) != "TOUR_8" else 0)

        sum_phys_ed += int(s_ed.total_physical_ops)
        sum_dec_ed += int(s_ed.total_player_decisions)
        sum_turns_ed += int(s_ed.turns_measured)
        sum_fidd_ed += float(s_ed.total_physical_ops) / float(max(1, int(s_ed.total_player_decisions)))

        for sk in STEP_BUCKETS_ORDER:
            step_ops_acc[sk] += int(col.step_phys_ops[sk])
            step_dec_acc[sk] += int(col.step_decisions[sk])

        for rk in RULE_SPECS_ORDER:
            tc = int(col.rule_triggers[rk])
            rule_trig_acc[rk] += tc
            if tc > 0:
                rule_games_trig_acc[rk] += 1
            rule_ops_acc[rk] += int(col.rule_phys_ops[rk])
            src_rr = col.rule_richness[rk]
            dst_rr = rule_rich_acc[rk]
            for j in range(7):
                dst_rr[j] += float(src_rr[j])

        g_dec_multi += col.global_dec_multi
        g_sum_opts += col.global_sum_opts
        g_sum_ent += col.global_sum_entropy
        g_dilemmas += col.global_true_dilemmas
        g_rails += col.global_rails
        g_roll_cnt += col.global_rollout_checks
        g_roll_gap_sum += col.global_rollout_gap_sum

    # Passe CRN des 16 ablations/simplifications (avec court-circuitage exact si Peuple absent)
    ablation_unit_results: dict[str, dict[str, Any]] = {}
    reps_ab = min(n_games, simp_cfg.ablation_reps_cap) if simp_cfg.include_ablations else 0
    if reps_ab > 0:
        base_sub_ed = sum(base_ed_ratios[:reps_ab]) / float(reps_ab)
        base_sub_t8 = sum(base_t8_ratios[:reps_ab]) / float(reps_ab)
        base_sub_ops = sum(base_ops_ed[:reps_ab]) / float(reps_ab)
        base_sub_early = sum(base_early_flags[:reps_ab]) / float(reps_ab)

        for spec in SIMPLICITY_ABLATIONS:
            elig = is_peuple_req_satisfied(spec.peuple_req, peuples)
            if not elig:
                ablation_unit_results[spec.ablation_id] = {
                    "eligible": False,
                    "n_pairs": reps_ab,
                    "base_ed_mean": base_sub_ed,
                    "ab_ed_mean": base_sub_ed,
                    "base_t8_mean": base_sub_t8,
                    "ab_t8_mean": base_sub_t8,
                    "base_ops_mean": base_sub_ops,
                    "ab_ops_mean": base_sub_ops,
                    "base_early_pct": base_sub_early * 100.0,
                    "ab_early_pct": base_sub_early * 100.0,
                }
                continue

            ab_ed_sum = 0.0
            ab_t8_sum = 0.0
            ab_ops_sum = 0.0
            ab_early_sum = 0
            for g_i in range(reps_ab):
                rep_id = rep_start + g_i
                b_cfg = _make_cfg(rep_id)
                a_cfg = _ablation_cfg(b_cfg, spec.ablation_id)
                st_a = GameState(a_cfg)
                trk_a = TelemetryTracker(check_invariants_each_step=False)
                go_t8_a = _play_b2_with_simplicity_ablation(
                    st_a,
                    ablation_id=spec.ablation_id,
                    gardien_reve_rollouts=simp_cfg.gardien_reve_rollouts,
                    telemetry=trk_a,
                )
                go_ed_a = get_edited_game_over(st_a, go_t8_a)
                ab_ed_sum += float(go_ed_a.ratio_arbres)
                ab_t8_sum += float(go_t8_a.ratio_arbres)
                ab_ops_sum += float(trk_a.v80_summary(edited=True).total_physical_ops)
                if str(go_ed_a.cause_fin) != "TOUR_8":
                    ab_early_sum += 1

            ablation_unit_results[spec.ablation_id] = {
                "eligible": True,
                "n_pairs": reps_ab,
                "base_ed_mean": base_sub_ed,
                "ab_ed_mean": ab_ed_sum / float(reps_ab),
                "base_t8_mean": base_sub_t8,
                "ab_t8_mean": ab_t8_sum / float(reps_ab),
                "base_ops_mean": base_sub_ops,
                "ab_ops_mean": ab_ops_sum / float(reps_ab),
                "base_early_pct": base_sub_early * 100.0,
                "ab_early_pct": 100.0 * float(ab_early_sum) / float(reps_ab),
            }

    return {
        "schema_version": "8.1.0",
        "assise_key": assise_key,
        "peuples": list(peuples),
        "n_players": n_pl,
        "n_games": int(n_games),
        "ergonomics": {
            "sum_phys_ed": int(sum_phys_ed),
            "sum_dec_ed": int(sum_dec_ed),
            "sum_turns_ed": int(sum_turns_ed),
            "sum_fiddliness_ed": round(sum_fidd_ed, 4),
            "step_phys_ops": step_ops_acc,
            "step_decisions": step_dec_acc,
        },
        "global_richness": {
            "dec_multi": int(g_dec_multi),
            "sum_opts": int(g_sum_opts),
            "sum_entropy": round(g_sum_ent, 4),
            "true_dilemmas": int(g_dilemmas),
            "rails": int(g_rails),
            "rollout_checks": int(g_roll_cnt),
            "rollout_gap_sum": round(g_roll_gap_sum, 4),
        },
        "rules": {
            rk: {
                "eligible": is_peuple_req_satisfied(RULE_SPECS_BY_ID[rk].peuple_req, peuples),
                "triggers": int(rule_trig_acc[rk]),
                "games_triggered": int(rule_games_trig_acc[rk]),
                "phys_ops": int(rule_ops_acc[rk]),
                "richness": [round(float(x), 4) for x in rule_rich_acc[rk]],
            }
            for rk in RULE_SPECS_ORDER
        },
        "ablations": ablation_unit_results,
    }


def _classify_quadrant(
    *,
    heavy_score: int,
    elig_games_pct: float,
    elig_triggers_pg: float,
    abs_delta_ed_pts: float | None,
    dilemma_pct: float | None,
    rail_pct: float | None,
) -> tuple[str, str]:
    is_heavy = heavy_score >= 3
    is_frequent = elig_games_pct >= 28.0 or elig_triggers_pg >= 0.45
    high_value = (abs_delta_ed_pts is not None and abs_delta_ed_pts >= 0.65) or (
        dilemma_pct is not None and dilemma_pct >= 28.0
    )
    if rail_pct is not None and rail_pct >= 62.0 and not high_value:
        return ("Q4_RAIL_AUTOMATIQUE", "Automatiser (décision quasi-rail)")
    if is_heavy and is_frequent:
        if high_value:
            return ("Q1_FREQUENT_LOURD_UTILE", "Alléger l'ergonomie sans casser l'enjeu")
        return ("Q1_FREQUENT_LOURD_FAIBLE_GAIN", "Priorité #1 de simplification")
    if (not is_frequent) and (not high_value):
        return ("Q2_RARE_FAIBLE_GAIN", "Supprimer ou fusionner")
    return ("Q3_LEGER_OU_HAUTE_VALEUR", "Pilier à préserver")


def _seq_ci95(vals: Sequence[float]) -> dict[str, float]:
    if not vals:
        return {"mean": 0.0, "ci95_low": 0.0, "ci95_high": 0.0}
    return cluster_means_ci95({idx: (float(v),) for idx, v in enumerate(vals)})


def _pairs_delta_ci95(pairs: Sequence[tuple[float, float]]) -> dict[str, float]:
    if not pairs:
        return {"mean_delta": 0.0, "ci95_low": 0.0, "ci95_high": 0.0}
    res = paired_cluster_delta_ci95(
        {idx: ((float(a),), (float(b),)) for idx, (a, b) in enumerate(pairs)}
    )
    return {
        "mean_delta": float(res["delta_mean"]),
        "ci95_low": float(res["ci95_low"]),
        "ci95_high": float(res["ci95_high"]),
    }


def summarize_simplicity_audit_from_db_rows(
    cell_rows: Sequence[Mapping[str, Any]],
) -> dict[str, Any] | None:
    """Agrège les payloads `simplicity_audit_json` de toutes les assises en rapport complet + 4 quadrants."""
    import json

    units: list[dict[str, Any]] = []
    seen: set[str] = set()
    for r in cell_rows:
        raw = r.get("simplicity_audit_json")
        if not raw or not isinstance(raw, str):
            continue
        try:
            u = json.loads(raw)
        except json.JSONDecodeError:
            continue
        if not isinstance(u, dict) or "rules" not in u:
            continue
        ak = str(u.get("assise_key") or r.get("assise_key") or r.get("table_id") or "")
        if ak and ak in seen:
            continue
        if ak:
            seen.add(ak)
        units.append(u)

    if not units:
        return None

    tot_games = max(1, sum(int(u.get("n_games", 0)) for u in units))
    tot_phys = sum(int(u["ergonomics"]["sum_phys_ed"]) for u in units)
    tot_dec = sum(int(u["ergonomics"]["sum_dec_ed"]) for u in units)
    tot_turns = max(1, sum(int(u["ergonomics"]["sum_turns_ed"]) for u in units))
    tot_fidd = sum(float(u["ergonomics"]["sum_fiddliness_ed"]) for u in units)

    phys_pg_seq = [float(u["ergonomics"]["sum_phys_ed"]) / float(max(1, int(u["n_games"]))) for u in units]
    phys_pt_seq = [
        float(u["ergonomics"]["sum_phys_ed"]) / float(max(1, int(u["ergonomics"]["sum_turns_ed"])))
        for u in units
    ]
    phys_pg_ci = _seq_ci95(phys_pg_seq)
    phys_pt_ci = _seq_ci95(phys_pt_seq)

    step_breakdown: list[dict[str, Any]] = []
    for sk in STEP_BUCKETS_ORDER:
        s_ops = sum(int(u["ergonomics"]["step_phys_ops"].get(sk, 0)) for u in units)
        s_dec = sum(int(u["ergonomics"]["step_decisions"].get(sk, 0)) for u in units)
        step_breakdown.append(
            {
                "step_id": sk,
                "label": STEP_BUCKET_LABELS[sk],
                "phys_ops_per_game": round(s_ops / float(tot_games), 2),
                "phys_ops_share_pct": round(100.0 * s_ops / float(max(1, tot_phys)), 2),
                "decisions_per_game": round(s_dec / float(tot_games), 2),
                "decisions_share_pct": round(100.0 * s_dec / float(max(1, tot_dec)), 2),
            }
        )

    gr_dec_multi = max(1, sum(int(u["global_richness"]["dec_multi"]) for u in units))
    gr_sum_opts = sum(int(u["global_richness"]["sum_opts"]) for u in units)
    gr_sum_ent = sum(float(u["global_richness"]["sum_entropy"]) for u in units)
    gr_dil = sum(int(u["global_richness"]["true_dilemmas"]) for u in units)
    gr_rail = sum(int(u["global_richness"]["rails"]) for u in units)
    gr_roll_n = sum(int(u["global_richness"]["rollout_checks"]) for u in units)
    gr_roll_gap = sum(float(u["global_richness"]["rollout_gap_sum"]) for u in units)

    # Agrégation des 16 ablations causales (conditionnel sur assises éligibles + global 394)
    ablations_summary: list[dict[str, Any]] = []
    ab_by_id: dict[str, dict[str, Any]] = {}
    for spec in SIMPLICITY_ABLATIONS:
        aid = spec.ablation_id
        elig_pairs_ed: list[tuple[float, float]] = []
        elig_pairs_t8: list[tuple[float, float]] = []
        elig_pairs_ops: list[tuple[float, float]] = []
        elig_pairs_early: list[tuple[float, float]] = []
        all_pairs_ed: list[tuple[float, float]] = []
        all_pairs_ops: list[tuple[float, float]] = []
        n_pairs_elig = 0
        for u in units:
            ab = (u.get("ablations") or {}).get(aid)
            if not isinstance(ab, dict):
                continue
            b_ed = float(ab["base_ed_mean"]) * 100.0
            a_ed = float(ab["ab_ed_mean"]) * 100.0
            b_t8 = float(ab["base_t8_mean"]) * 100.0
            a_t8 = float(ab["ab_t8_mean"]) * 100.0
            b_op = float(ab["base_ops_mean"])
            a_op = float(ab["ab_ops_mean"])
            b_er = float(ab["base_early_pct"])
            a_er = float(ab["ab_early_pct"])
            all_pairs_ed.append((a_ed, b_ed))
            all_pairs_ops.append((a_op, b_op))
            if bool(ab.get("eligible", False)):
                n_pairs_elig += int(ab.get("n_pairs", 0))
                elig_pairs_ed.append((a_ed, b_ed))
                elig_pairs_t8.append((a_t8, b_t8))
                elig_pairs_ops.append((a_op, b_op))
                elig_pairs_early.append((a_er, b_er))
        if not all_pairs_ed:
            continue
        ed_ci_elig = _pairs_delta_ci95(elig_pairs_ed) if elig_pairs_ed else {"mean_delta": 0.0, "ci95_low": 0.0, "ci95_high": 0.0}
        t8_ci_elig = _pairs_delta_ci95(elig_pairs_t8) if elig_pairs_t8 else {"mean_delta": 0.0, "ci95_low": 0.0, "ci95_high": 0.0}
        ops_ci_elig = _pairs_delta_ci95(elig_pairs_ops) if elig_pairs_ops else {"mean_delta": 0.0, "ci95_low": 0.0, "ci95_high": 0.0}
        early_ci_elig = _pairs_delta_ci95(elig_pairs_early) if elig_pairs_early else {"mean_delta": 0.0, "ci95_low": 0.0, "ci95_high": 0.0}
        ed_ci_all = _pairs_delta_ci95(all_pairs_ed)
        ops_ci_all = _pairs_delta_ci95(all_pairs_ops)
        row_a = {
            "ablation_id": aid,
            "label": spec.label,
            "peuple_req": spec.peuple_req or "TOUS",
            "linked_rule_id": spec.linked_rule_id,
            "n_eligible_assises": len(elig_pairs_ed),
            "n_pairs_eligible": int(n_pairs_elig),
            "delta_ed_pts_eligible": round(float(ed_ci_elig["mean_delta"]), 2),
            "ci95_ed_eligible": [
                round(float(ed_ci_elig["ci95_low"]), 2),
                round(float(ed_ci_elig["ci95_high"]), 2),
            ],
            "delta_t8_pts_eligible": round(float(t8_ci_elig["mean_delta"]), 2),
            "delta_early_pct_eligible": round(float(early_ci_elig["mean_delta"]), 2),
            "delta_ops_pg_eligible": round(float(ops_ci_elig["mean_delta"]), 2),
            "ci95_ops_eligible": [
                round(float(ops_ci_elig["ci95_low"]), 2),
                round(float(ops_ci_elig["ci95_high"]), 2),
            ],
            "delta_ed_pts_global394": round(float(ed_ci_all["mean_delta"]), 2),
            "delta_ops_pg_global394": round(float(ops_ci_all["mean_delta"]), 2),
        }
        ablations_summary.append(row_a)
        ab_by_id[aid] = row_a

    # Agrégation des 18 règles + jointure causale + 4 quadrants
    rules_matrix: list[dict[str, Any]] = []
    for spec in RULE_SPECS:
        rk = spec.rule_id
        elig_units = [u for u in units if bool((u["rules"].get(rk) or {}).get("eligible", False))]
        g_elig = max(1, sum(int(u["n_games"]) for u in elig_units))
        trig_elig = sum(int(u["rules"][rk]["triggers"]) for u in elig_units)
        g_trig_elig = sum(int(u["rules"][rk]["games_triggered"]) for u in elig_units)
        ops_elig = sum(int(u["rules"][rk]["phys_ops"]) for u in elig_units)

        rr_sum = [0.0] * 7
        for u in elig_units:
            vec = u["rules"][rk]["richness"]
            for j in range(7):
                rr_sum[j] += float(vec[j])

        n_dm = round(rr_sum[0])
        mean_opts = round(rr_sum[1] / float(n_dm), 2) if n_dm > 0 else None
        mean_ent = round(rr_sum[2] / float(n_dm), 3) if n_dm > 0 else None
        dil_pct = round(100.0 * rr_sum[3] / float(n_dm), 1) if n_dm > 0 else None
        rail_pct = round(100.0 * rr_sum[4] / float(n_dm), 1) if n_dm > 0 else None
        roll_n = round(rr_sum[5])
        roll_gap = round(rr_sum[6] / float(roll_n), 3) if roll_n > 0 else None

        linked_ab = ab_by_id.get(spec.linked_ablation_id or "")
        delta_ed_ab = linked_ab["delta_ed_pts_eligible"] if linked_ab else None
        delta_ops_ab = linked_ab["delta_ops_pg_eligible"] if linked_ab else None
        abs_delta = abs(float(delta_ed_ab)) if delta_ed_ab is not None else None

        elig_games_pct = round(100.0 * g_trig_elig / float(g_elig), 1)
        elig_trig_pg = round(trig_elig / float(g_elig), 3)
        global_trig_pg = round(trig_elig / float(tot_games), 3)
        elig_ops_pg = round(ops_elig / float(g_elig), 2)
        q_code, q_label = _classify_quadrant(
            heavy_score=spec.heavy_score,
            elig_games_pct=elig_games_pct,
            elig_triggers_pg=elig_trig_pg,
            abs_delta_ed_pts=abs_delta,
            dilemma_pct=dil_pct,
            rail_pct=rail_pct,
        )
        rules_matrix.append(
            {
                "rule_id": rk,
                "label": spec.label,
                "peuple_req": spec.peuple_req or "TOUS",
                "heavy_score": spec.heavy_score,
                "n_eligible_assises": len(elig_units),
                "elig_games_triggered_pct": elig_games_pct,
                "elig_triggers_per_game": elig_trig_pg,
                "global_triggers_per_game": global_trig_pg,
                "elig_phys_ops_per_game": elig_ops_pg,
                "decision_multi_count": n_dm,
                "mean_options": mean_opts,
                "mean_entropy_norm": mean_ent,
                "true_dilemma_pct": dil_pct,
                "rail_pct": rail_pct,
                "rollout_checks": roll_n,
                "rollout_mean_gap_trees": roll_gap,
                "linked_ablation_id": spec.linked_ablation_id,
                "ablation_delta_ed_pts": delta_ed_ab,
                "ablation_delta_ops_pg": delta_ops_ab,
                "quadrant": q_code,
                "recommendation": q_label,
                "remediation_hint": spec.remediation_hint,
            }
        )

    quadrant_counts: dict[str, int] = {}
    for rm in rules_matrix:
        qc = str(rm["quadrant"])
        quadrant_counts[qc] = quadrant_counts.get(qc, 0) + 1

    return {
        "schema_version": "8.1.0",
        "n_assises": len(units),
        "n_games": int(tot_games),
        "covered_assises_target": len(ALL_394_ORIENTED_ASSISES),
        "global_ergonomics": {
            "mean_phys_ops_per_game": round(float(phys_pg_ci["mean"]), 2),
            "ci95_phys_ops_per_game": [round(float(phys_pg_ci["ci95_low"]), 2), round(float(phys_pg_ci["ci95_high"]), 2)],
            "mean_phys_ops_per_turn": round(float(phys_pt_ci["mean"]), 2),
            "ci95_phys_ops_per_turn": [round(float(phys_pt_ci["ci95_low"]), 2), round(float(phys_pt_ci["ci95_high"]), 2)],
            "mean_decisions_per_game": round(tot_dec / float(tot_games), 2),
            "mean_turns": round(tot_turns / float(tot_games), 3),
            "mean_fiddliness": round(tot_fidd / float(tot_games), 3),
            "mean_multi_options": round(gr_sum_opts / float(gr_dec_multi), 2),
            "mean_entropy_norm": round(gr_sum_ent / float(gr_dec_multi), 3),
            "true_dilemma_pct": round(100.0 * gr_dil / float(gr_dec_multi), 1),
            "rail_pct": round(100.0 * gr_rail / float(gr_dec_multi), 1),
            "rollout_checks_total": int(gr_roll_n),
            "rollout_mean_stakes_trees": round(gr_roll_gap / float(max(1, gr_roll_n)), 3) if gr_roll_n > 0 else None,
        },
        "step_breakdown": step_breakdown,
        "rules_matrix": rules_matrix,
        "causal_ablations": ablations_summary,
        "quadrant_counts": quadrant_counts,
        "priority_shortlists": {
            "to_simplify_frequent_heavy": [
                r["rule_id"] for r in rules_matrix if str(r["quadrant"]).startswith("Q1_")
            ],
            "to_cut_or_merge_rare_low": [
                r["rule_id"] for r in rules_matrix if r["quadrant"] == "Q2_RARE_FAIBLE_GAIN"
            ],
            "to_automate_rails": [
                r["rule_id"] for r in rules_matrix if r["quadrant"] == "Q4_RAIL_AUTOMATIQUE"
            ],
            "pillars_to_keep": [
                r["rule_id"] for r in rules_matrix if r["quadrant"] == "Q3_LEGER_OU_HAUTE_VALEUR"
            ],
        },
    }


def compact_simplicity_audit_for_executive_digest(
    block: Mapping[str, Any], *, slim_level: int = 0
) -> dict[str, Any]:
    """Compresse `simplicity_audit` en préservant la lisibilité pour le digest `< 34 Ko`."""
    if slim_level <= 0:
        return dict(block)
    out: dict[str, Any] = {
        "schema_version": block.get("schema_version", "8.1.0"),
        "n_assises": block.get("n_assises"),
        "n_games": block.get("n_games"),
        "global_ergonomics": block.get("global_ergonomics"),
        "quadrant_counts": block.get("quadrant_counts"),
        "priority_shortlists": block.get("priority_shortlists"),
    }
    if slim_level == 1:
        out["step_breakdown"] = [
            {
                "step_id": s.get("step_id"),
                "ops_pg": s.get("phys_ops_per_game"),
                "ops_pct": s.get("phys_ops_share_pct"),
                "dec_pg": s.get("decisions_per_game"),
            }
            for s in (block.get("step_breakdown") or ())
        ]
        out["rules_matrix"] = [
            {
                "rule_id": r.get("rule_id"),
                "peuple": r.get("peuple_req"),
                "heavy": r.get("heavy_score"),
                "games_pct": r.get("elig_games_triggered_pct"),
                "trig_pg": r.get("elig_triggers_per_game"),
                "ops_pg": r.get("elig_phys_ops_per_game"),
                "dil_pct": r.get("true_dilemma_pct"),
                "rail_pct": r.get("rail_pct"),
                "ab_ed": r.get("ablation_delta_ed_pts"),
                "ab_ops": r.get("ablation_delta_ops_pg"),
                "quad": r.get("quadrant"),
            }
            for r in (block.get("rules_matrix") or ())
        ]
        out["causal_ablations"] = [
            {
                "id": a.get("ablation_id"),
                "peuple": a.get("peuple_req"),
                "d_ed": a.get("delta_ed_pts_eligible"),
                "d_ops": a.get("delta_ops_pg_eligible"),
                "d_g394": a.get("delta_ed_pts_global394"),
            }
            for a in (block.get("causal_ablations") or ())
        ]
    else:
        out["rules_matrix_compact"] = [
            [
                r.get("rule_id"),
                r.get("heavy_score"),
                r.get("elig_games_triggered_pct"),
                r.get("true_dilemma_pct"),
                r.get("ablation_delta_ed_pts"),
                r.get("quadrant"),
            ]
            for r in (block.get("rules_matrix") or ())
        ]
        out["causal_ablations_compact"] = [
            [a.get("ablation_id"), a.get("delta_ed_pts_eligible"), a.get("delta_ops_pg_eligible")]
            for a in (block.get("causal_ablations") or ())
        ]
    return out


def render_simplicity_audit_markdown_sections(block: Mapping[str, Any]) -> list[str]:
    """Génère les sections Markdown françaises détaillées de l'Audit Simplicité & Légèreté V8.1."""
    lines: list[str] = []
    ge = block.get("global_ergonomics") or {}
    lines.append("## Audit de Simplicité & Légèreté V8.1")
    lines.append("")
    lines.append(
        f"- **Volume analysé** : `{block.get('n_games', 0)}` parties sur `{block.get('n_assises', 0)}` assises orientées."
    )
    lines.append(
        f"- **Charge physique** : `{ge.get('mean_phys_ops_per_game')}` gestes/partie "
        f"(`{ge.get('mean_phys_ops_per_turn')}` gestes/tour, fidélité `M11.2`: `{ge.get('mean_fiddliness')}` gestes/décision, "
        f"`{ge.get('mean_decisions_per_game')}` décisions/partie)."
    )
    lines.append(
        f"- **Richesse décisionnelle globale** : `{ge.get('mean_multi_options')}` options moyennes, "
        f"entropie normalisée `{ge.get('mean_entropy_norm')}`, "
        f"**taux de vrais dilemmes** `{ge.get('true_dilemma_pct')} %`, "
        f"**taux de rails automatiques** `{ge.get('rail_pct')} %`, "
        f"enjeu moyen par rollout `{ge.get('rollout_mean_stakes_trees')}` arbres."
    )
    lines.append("")
    lines.append("### 1. Charge physique & décisionnelle par Étape")
    lines.append("| Étape | Gestes / partie | Part gestes | Décisions / partie | Part décisions |")
    lines.append("|---|---:|---:|---:|---:|")
    for s in block.get("step_breakdown") or ():
        lines.append(
            f"| {s.get('label')} | {s.get('phys_ops_per_game')} | {s.get('phys_ops_share_pct')} % | "
            f"{s.get('decisions_per_game')} | {s.get('decisions_share_pct')} % |"
        )
    lines.append("")
    lines.append("### 2. Matrice des 18 règles : fréquence, poids, richesse & verdict 4 quadrants")
    lines.append(
        "| Règle | Peuple | Poids | Parties (%) | Décl./partie | Gestes/p | Dilemmes (%) | Rails (%) | Δ Survie ablation (pts) | Δ Gestes | Quadrant |"
    )
    lines.append("|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---|")
    for r in block.get("rules_matrix") or ():
        lines.append(
            f"| `{r.get('rule_id')}` | {r.get('peuple_req')} | {r.get('heavy_score')}/5 | "
            f"{r.get('elig_games_triggered_pct')} % | {r.get('elig_triggers_per_game')} | "
            f"{r.get('elig_phys_ops_per_game')} | {r.get('true_dilemma_pct')} | "
            f"{r.get('rail_pct')} | {r.get('ablation_delta_ed_pts')} | "
            f"{r.get('ablation_delta_ops_pg')} | `{r.get('quadrant')}` |"
        )
    lines.append("")
    lines.append("### 3. 16 Simplifications & Ablations causales appariées CRN")
    lines.append(
        "| Ablation / Simplification | Peuple | Assises él. | Δ Édité él. (pts) [IC 95 %] | Δ T8 él. (pts) | Δ Gestes él. | Δ Édité global 394 |"
    )
    lines.append("|---|---|---:|---|---:|---:|---:|")
    for a in block.get("causal_ablations") or ():
        ci_e = a.get("ci95_ed_eligible") or [0.0, 0.0]
        lines.append(
            f"| `{a.get('ablation_id')}` — {a.get('label')} | {a.get('peuple_req')} | "
            f"{a.get('n_eligible_assises')} | {a.get('delta_ed_pts_eligible'):+.2f} "
            f"[{ci_e[0]:+.2f}, {ci_e[1]:+.2f}] | {a.get('delta_t8_pts_eligible'):+.2f} | "
            f"{a.get('delta_ops_pg_eligible'):+.2f} | {a.get('delta_ed_pts_global394'):+.2f} |"
        )
    lines.append("")
    ps = block.get("priority_shortlists") or {}
    lines.append("### 4. Pistes d'allègement immédiates")
    lines.append(f"- **Lourds & fréquents (Q1)** : `{', '.join(ps.get('to_simplify_frequent_heavy') or ['Aucun'])}`")
    lines.append(f"- **Rares & faible gain (Q2 — candidats à la suppression/fusion)** : `{', '.join(ps.get('to_cut_or_merge_rare_low') or ['Aucun'])}`")
    lines.append(f"- **Rails automatiques (Q4 — candidats à l'automatisation)** : `{', '.join(ps.get('to_automate_rails') or ['Aucun'])}`")
    lines.append(f"- **Piliers légers / haute valeur (Q3 — à sanctuariser)** : `{', '.join(ps.get('pillars_to_keep') or ['Aucun'])}`")
    lines.append("")
    return lines
