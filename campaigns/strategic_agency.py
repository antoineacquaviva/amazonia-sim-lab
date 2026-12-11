"""Étude d'Agentivité & de Palette Stratégique par Joueur (v7.0 — 100 % stdlib PyPy 3.11 / CPython 3.12).

Mesure l'expérience stratégique individuelle d'un joueur autour de la table sans modifier le noyau scellé :
1. Instrument A — Scanner de Palette dans l'Instant (`PaletteAccumulator`) :
   - Regroupe les options légales par famille d'intention stratégique (Parade, Embuscade/Piège, Sabotage,
     Rêve, Construction Gardien/Rêve/Nid, Repousse, Accessoires, Effets).
   - Compte à chaque décision le nombre de familles d'intention simultanément compétitives (en équivalent-arbres),
     le taux de moments sur rail automatique (1 seule famille viable), les dilemmes riches (>= 2 familles viables)
     et les choix purement cosmétiques, avec vérification optionnelle par courts rollouts appariés.
2. Instrument B — Banc des Boussoles Stratégiques sur Parties Jumelles (`run_seat_agency_twin_cluster`) :
   - Fixe l'assise de table, toute la séquence des dés et du sac (`exp_seed`, `rep_id`) ainsi que des
     partenaires coopératifs constants (`B2` standard déterministe), et ne fait varier que l'orientation
     stratégique cohérente d'un seul siège étudié parmi 7 boussoles compétentes (+ témoin passif bas `B0`).
   - Quantifie la diversité des moteurs viables, la distance de Jaccard des tuiles bâties/activées,
     l'inflexion des 6 canaux défensifs (Parade, Piège, Sabotage, Rêve, Repousse, Insectes), la capacité
     d'orienter la partie vers le Sommeil ou l'Éveil, et le levier individuel sur le score final.
"""

from __future__ import annotations

import json
import math
from collections.abc import Sequence
from dataclasses import dataclass, replace
from pathlib import Path
from typing import Any

from bots.b2_economy import (
    DEFAULT_B2_WEIGHTS,
    TREE_SCORE_UNIT,
    B2Weights,
    is_tile_text_active,
    score_target_b2_trees,
)
from bots.belief_and_ticks import (
    BeliefSummary,
    build_belief_summary,
    resolve_step2_full_with_ticks,
    select_best_vigie_target,
)
from bots.bot_b0 import choose_b0, score_target_b0
from bots.heuristic_engine import (
    choose_b2,
    score_decision_options_centitrees,
    score_target_b2,
)
from bots.human_eval import (
    HumanDecisionRecord,
    record_human_decision_from_state,
    write_human_traces_jsonl,
)
from engine.core_engine import (
    DEC_ACCALMIE_6_1,
    DEC_CHOIX_CASE_GARDIEN,
    DEC_CHOIX_CIBLE_REVE_3_2,
    DEC_DEPLOIEMENT_NID_4_2,
    DEC_ECLOSION_NID_4_3A,
    DEC_ENRACINEMENT_6_1,
    DEC_HUMAIN_CHAMAN_2_1,
    DEC_MAMMIFERE_DUEL_2,
    DEC_OISEAU_CHOIX_DE_1_3,
    DEC_OISEAU_CHOIX_DE_4_1,
    DEC_OISEAU_VIGIE_1_3,
    DEC_OISEAU_VIGIE_2,
    DEC_ORDRE_CONSTRUCTION_3_1,
    DEC_ORDRE_NID_4_2,
    DEC_PLACEMENT_NID_3_1,
    DEC_POSE_DEFENSEUR_1,
    DEC_POSE_DEFENSEUR_2,
    DEC_REVISION_DEFENSEUR_2,
    DEC_SABOTAGE_CIBLE_3_2,
    DEC_SABOTAGE_CIBLE_4_2,
    apply_choice,
    step_until_decision,
)
from engine.primitives import (
    CAUSE_EVEIL_FORET,
    CAUSE_REVE_RANG_1,
    CAUSE_REVEIL_GARDIENS,
    CAUSE_SOMMEIL_AND_EVEIL,
    CAUSE_SOMMEIL_PATRON,
    DEC_EFFET_TUILE,
    DecisionRequest,
    GameOver,
)
from engine.rng import SRC_BOT_TIEBREAK, rand_u64
from engine.state import (
    CANONICAL_PROFIL_PISTE,
    CARD_ECAILLE,
    CARD_SABOTAGE,
    CHAMAN_CHANT,
    CHAMAN_TAMBOUR,
    DUEL_TERRITOIRE_TENU,
    FAMILLE_CROISSANCE,
    FAMILLE_REVE,
    LISIERE_CONSTRUCTED,
    LISIERE_ROOTED,
    MACHINE_ABATTEUSE,
    MACHINE_BULLDOZER,
    MACHINE_STATUS_RETIRED,
    MAX_P,
    PEUPLES_ORDER,
    PIEGE_ACTIF,
    RULES_PRESET_V8_1,
    RULES_PRESET_V9_0,
    RULES_PRESETS,
    STEP_2_1_DEF1,
    STEP_2_2_DEF2,
    SYNERGY_META,
    TILE_REPOUSSE_SPEC,
    TRACK_LEN,
    TRIG_ALERTE,
    TRIG_INSECTE,
    TRIG_PARADE,
    TRIG_PIEGEAGE,
    TRIG_REVE,
    TRIG_SABOTAGE,
    V9_CASE_TO_TRIG,
    V9_TRIG_ENTRAIDE,
    V9_TRIG_FURTIVITE,
    V9_TRIG_PARADE,
    VIGIE_KIND_RAY,
    GameConfig,
    GameState,
    PlayerObservation,
    col_has_seuil_plus_one,
    is_reve_code,
    unpack_machine_card,
)
from engine.telemetry import TelemetryTracker

# Sentinelles de compatibilité pour la classification des anciennes traces v7
DEC_LIBERATION_BATISSEUR_3_1: str = "LIBERATION_BATISSEUR_3_1"
DEC_LIBERATION_DEPOT_3_1: str = "LIBERATION_DEPOT_3_1"
DEC_OISEAU_CHOIX_JETON_1_1: str = "OISEAU_CHOIX_JETON_1_1"
DEC_ORDRE_ATTAQUE_5_1: str = "ORDRE_ATTAQUE_5_1"
DEC_ORDRE_RATISSAGE_5_2: str = "ORDRE_RATISSAGE_5_2"
DEC_PIEGE_ACCALMIE_5_2: str = "PIEGE_ACCALMIE_5_2"
DEC_REPTILE_POSE_CROC_3_2: str = "REPTILE_POSE_CROC_3_2"
VIGIE_KIND_RANK: int = 1
BONUS_DRAW_NONE: str = "V8_ACT12_1_ACT3_2"
CANONICAL_REGLETTE_PROFILE: str = "PISTE_FIXE_V8"
REPOUSSE_MODE_FREE_6_1: str = "FREE_6_1"
CHARGE_MODE_V7_0: str = "SEUIL_FIXE_V8"
EARLY_END_V7_0: str = "V8_0_UNIFIED"
SOMMEIL_CLOSING_ASAP: str = "ASAP"


def is_tactique_charge(col_1_6: int, _tour: int) -> bool:
    return col_has_seuil_plus_one(col_1_6)

__all__ = (
    "ALL_7_COMPASS_IDS",
    "COMPASS_LABELS_FR",
    "DEFENSE_CHANNELS_6",
    "PASSIVE_COMPASS_ID",
    "PEUPLE_LABELS_FR",
    "AgencyStudyConfig",
    "PaletteAccumulator",
    "classify_option_family",
    "compact_agency_for_executive_digest",
    "estimate_agency_extra_games_for_unit",
    "extract_remarkable_agency_twins_jsonl",
    "parse_agency_study_config",
    "render_strategic_agency_markdown_sections",
    "run_agency_unit_pass",
    "run_seat_agency_twin_cluster",
    "summarize_agency_study_from_rows",
)

COMPASS_TEMOIN: str = "TEMOIN"
COMPASS_PARADE: str = "PARADE_TERRAIN"
COMPASS_PIEGES: str = "PIEGES_EMBUSCADE"
COMPASS_SABOTAGE: str = "SABOTAGE_REFROIDISSEMENT"
COMPASS_REVES: str = "REVES_SOMMEIL"
COMPASS_EVEIL: str = "GARDIENS_EVEIL"
COMPASS_REPOUSSE: str = "REPOUSSE_ESSAIM"
PASSIVE_COMPASS_ID: str = "PASSIF_B0"

ALL_7_COMPASS_IDS: tuple[str, ...] = (
    COMPASS_TEMOIN,
    COMPASS_PARADE,
    COMPASS_PIEGES,
    COMPASS_SABOTAGE,
    COMPASS_REVES,
    COMPASS_EVEIL,
    COMPASS_REPOUSSE,
)

COMPASS_LABELS_FR: dict[str, str] = {
    COMPASS_TEMOIN: "Témoin équilibré",
    COMPASS_PARADE: "Parade & tenue de terrain",
    COMPASS_PIEGES: "Pièges & embuscade",
    COMPASS_SABOTAGE: "Sabotage & refroidissement",
    COMPASS_REVES: "Rêves & Sommeil",
    COMPASS_EVEIL: "Gardiens & Éveil",
    COMPASS_REPOUSSE: "Repousse & Essaim",
    PASSIVE_COMPASS_ID: "Référence passive (sans anticipation)",
}

PEUPLE_LABELS_FR: dict[str, str] = {
    "M": "Montagnes",
    "R": "Rivières",
    "H": "Humains",
    "E": "Entités",
    "I": "Insectes",
    "O": "Oiseau",
}

DEFENSE_CHANNELS_6: tuple[str, ...] = (
    "parade",
    "piege",
    "sabotage",
    "reve",
    "repousse",
    "insectes",
)

DEFENSE_CHANNEL_LABELS_FR: dict[str, str] = {
    "parade": "Parade",
    "piege": "Pièges & Croc",
    "sabotage": "Sabotage",
    "reve": "Rêves (étouffement)",
    "repousse": "Repousse",
    "insectes": "Insectes (parade & déviation)",
}

STEP_BUCKET_ORDER: tuple[str, ...] = (
    "1_preparation",
    "2_1_pose_def1",
    "2_2_ajustement_def2",
    "3_1_construction",
    "3_2_revelation",
    "4_croissance",
    "5_attaques",
    "6_menage_repousse",
)

STEP_BUCKET_LABELS_FR: dict[str, str] = {
    "1_preparation": "Étape 1 — Préparation (Oiseau)",
    "2_1_pose_def1": "Étape 2.1 — Pose du 1er Défenseur",
    "2_2_ajustement_def2": "Étape 2.2 — Pose & révision du 2e Défenseur",
    "3_1_construction": "Étape 3.1 — Construction & Dépôt",
    "3_2_revelation": "Étape 3.2 — Révélation, Rêves & Sabotage",
    "4_croissance": "Étape 4 — Nids & déploiement d'Insectes",
    "5_attaques": "Étape 5 — Attaques & Piège d'accalmie",
    "6_menage_repousse": "Étape 6 — Ménage & Repousse",
}

# Tuiles associées préférentiellement à chaque boussole stratégique (Canon v7.0)
_COMPASS_PREFERRED_TILES: dict[str, frozenset[str]] = {
    COMPASS_PARADE: frozenset({"G1", "G2", "G3", "G4", "G7", "G11", "R3", "M1", "M4"}),
    COMPASS_PIEGES: frozenset({"G1", "G5", "G9", "G10", "G14", "M2"}),
    COMPASS_SABOTAGE: frozenset({"G6", "G9", "G10", "G12", "G13", "R5", "R8"}),
    COMPASS_REVES: frozenset({"G8", "G11", "G12", "R1", "R2", "R3", "R4", "R5", "R6", "R7", "R8", "R9", "R10", "M5"}),
    COMPASS_EVEIL: frozenset({f"G{i}" for i in range(1, 16)}),
    COMPASS_REPOUSSE: frozenset({"G1", "G7", "G13", "G14", "G15", "R1", "R2", "R6", "R10", "M1", "M2", "M3", "M4", "M5"}),
}


@dataclass(frozen=True, slots=True)
class AgencyStudyConfig:
    """Configuration validée du module d'étude d'Agentivité & de Palette Stratégique."""

    enabled: bool = False
    focus_peuples: tuple[str, ...] = PEUPLES_ORDER
    compasses: tuple[str, ...] = ALL_7_COMPASS_IDS
    include_passive_baseline: bool = True
    viability_drop_tol: float = 0.03
    viability_band_centitrees: float = 35.0
    palette_rollout_checks_per_game: int = 1
    palette_rollouts_per_branch: int = 2
    max_seats_per_rep: int = 0

    def to_dict(self) -> dict[str, Any]:
        return {
            "enabled": self.enabled,
            "focus_peuples": list(self.focus_peuples),
            "compasses": list(self.compasses),
            "include_passive_baseline": self.include_passive_baseline,
            "viability_drop_tol": self.viability_drop_tol,
            "viability_band_centitrees": self.viability_band_centitrees,
            "palette_rollout_checks_per_game": self.palette_rollout_checks_per_game,
            "palette_rollouts_per_branch": self.palette_rollouts_per_branch,
            "max_seats_per_rep": self.max_seats_per_rep,
        }


def parse_agency_study_config(raw: Any) -> AgencyStudyConfig:
    """Valide et normalise le bloc `agency_study` d'un manifeste de campagne."""
    if not raw:
        return AgencyStudyConfig(enabled=False)
    if isinstance(raw, bool):
        return AgencyStudyConfig(enabled=raw)
    if not isinstance(raw, dict):
        raise TypeError("agency_study doit être un booléen ou un objet JSON.")

    enabled = bool(raw.get("enabled", True))
    if not enabled:
        return AgencyStudyConfig(enabled=False)

    fp_raw = raw.get("focus_peuples", "ALL")
    if isinstance(fp_raw, str) and fp_raw.strip().upper() == "ALL":
        focus_peuples = PEUPLES_ORDER
    elif isinstance(fp_raw, (list, tuple)) and fp_raw:
        fps: list[str] = []
        for p in fp_raw:
            ps = str(p).strip().upper()
            if ps not in PEUPLES_ORDER:
                raise ValueError(f"Peuple inconnu dans agency_study.focus_peuples : {ps!r}")
            if ps not in fps:
                fps.append(ps)
        focus_peuples = tuple(fps)
    else:
        raise ValueError(f"agency_study.focus_peuples invalide : {fp_raw!r}")

    comp_raw = raw.get("compasses", "ALL_7")
    if isinstance(comp_raw, str) and comp_raw.strip().upper() in ("ALL", "ALL_7"):
        compasses = ALL_7_COMPASS_IDS
    elif isinstance(comp_raw, (list, tuple)) and comp_raw:
        cps: list[str] = [COMPASS_TEMOIN]
        for c in comp_raw:
            cs = str(c).strip().upper()
            if cs not in ALL_7_COMPASS_IDS:
                raise ValueError(
                    f"Boussole inconnue dans agency_study.compasses : {cs!r} "
                    f"(attendu {ALL_7_COMPASS_IDS})"
                )
            if cs not in cps:
                cps.append(cs)
        if len(cps) < 2:
            raise ValueError("agency_study.compasses doit contenir au moins 2 orientations (dont TEMOIN).")
        compasses = tuple(cps)
    else:
        raise ValueError(f"agency_study.compasses invalide : {comp_raw!r}")

    include_passive = bool(raw.get("include_passive_baseline", True))
    viability_drop_tol = float(raw.get("viability_drop_tol", 0.03))
    if not (0.005 <= viability_drop_tol <= 0.25):
        raise ValueError(f"viability_drop_tol hors bornes [0.005, 0.25] : {viability_drop_tol}")

    viability_band = float(raw.get("viability_band_centitrees", 35.0))
    if not (5.0 <= viability_band <= 250.0):
        raise ValueError(f"viability_band_centitrees hors bornes [5, 250] : {viability_band}")

    rollout_checks = max(0, min(8, int(raw.get("palette_rollout_checks_per_game", 1))))
    rollouts_per_br = max(1, min(6, int(raw.get("palette_rollouts_per_branch", 2))))
    max_seats = max(0, min(6, int(raw.get("max_seats_per_rep", 0))))

    return AgencyStudyConfig(
        enabled=True,
        focus_peuples=focus_peuples,
        compasses=compasses,
        include_passive_baseline=include_passive,
        viability_drop_tol=viability_drop_tol,
        viability_band_centitrees=viability_band,
        palette_rollout_checks_per_game=rollout_checks,
        palette_rollouts_per_branch=rollouts_per_br,
        max_seats_per_rep=max_seats,
    )


def select_observed_seats_for_rep(
    peuples: Sequence[str],
    agency_cfg: AgencyStudyConfig,
    *,
    exp_seed: int,
    rep_id: int,
) -> tuple[int, ...]:
    """Sélectionne déterministiquement les sièges observés sur `(peuples, rep_id)`."""
    matching = [idx for idx, p in enumerate(peuples) if p in agency_cfg.focus_peuples]
    if not matching:
        return ()
    if agency_cfg.max_seats_per_rep <= 0 or len(matching) <= agency_cfg.max_seats_per_rep:
        return tuple(matching)
    # Rotation déterministe équitable par rep_id pour couvrir tous les sièges sans biais
    shift = int(rand_u64(exp_seed, rep_id, SRC_BOT_TIEBREAK, 0, 97, 0) % len(matching))
    rotated = matching[shift:] + matching[:shift]
    return tuple(sorted(rotated[: agency_cfg.max_seats_per_rep]))


def estimate_agency_extra_games_for_unit(unit: dict[str, Any]) -> int:
    """Estime le nombre équivalent de parties complètes simulées par `agency_study` sur une unité."""
    ag_cfg = parse_agency_study_config(unit.get("agency_study"))
    if not ag_cfg.enabled:
        return 0
    peuples = tuple(unit.get("peuples") or ())
    matching = sum(1 for p in peuples if p in ag_cfg.focus_peuples)
    if matching <= 0:
        return 0
    seats_per_rep = (
        min(matching, ag_cfg.max_seats_per_rep) if ag_cfg.max_seats_per_rep > 0 else matching
    )
    # TEMOIN est partagé entre tous les sièges d'un même rep_id ; chaque siège teste (len(compasses)-1 + passif)
    non_temoin = (len(ag_cfg.compasses) - 1) + (1 if ag_cfg.include_passive_baseline else 0)
    rollout_equiv = ag_cfg.palette_rollout_checks_per_game * ag_cfg.palette_rollouts_per_branch
    n_reps = int(unit.get("n_games", 0))
    return n_reps * (seats_per_rep * non_temoin + rollout_equiv)


# ---------------------------------------------------------------------------
# Classification sémantique des familles d'options (Instrument A)
# ---------------------------------------------------------------------------


def _decision_step_bucket(state_step: int, decision: DecisionRequest) -> str:
    dtype = decision.decision_type
    if dtype in (DEC_OISEAU_CHOIX_JETON_1_1, DEC_OISEAU_CHOIX_DE_1_3):
        return "1_preparation"
    if dtype in (DEC_POSE_DEFENSEUR_1, DEC_HUMAIN_CHAMAN_2_1):
        return "2_1_pose_def1"
    if dtype in (DEC_POSE_DEFENSEUR_2, DEC_REVISION_DEFENSEUR_2, DEC_MAMMIFERE_DUEL_2, DEC_OISEAU_VIGIE_2):
        return "2_2_ajustement_def2"
    if dtype in (
        DEC_ORDRE_CONSTRUCTION_3_1,
        DEC_CHOIX_CASE_GARDIEN,
        DEC_PLACEMENT_NID_3_1,
        DEC_LIBERATION_BATISSEUR_3_1,
        DEC_LIBERATION_DEPOT_3_1,
    ):
        return "3_1_construction"
    if dtype in (DEC_CHOIX_CIBLE_REVE_3_2, DEC_SABOTAGE_CIBLE_3_2, DEC_REPTILE_POSE_CROC_3_2):
        return "3_2_revelation"
    if dtype in (DEC_ORDRE_NID_4_2, DEC_DEPLOIEMENT_NID_4_2):
        return "4_croissance"
    if dtype in (DEC_ORDRE_ATTAQUE_5_1, DEC_ORDRE_RATISSAGE_5_2, DEC_PIEGE_ACCALMIE_5_2):
        return "5_attaques"
    if dtype == DEC_ENRACINEMENT_6_1:
        return "6_menage_repousse"
    # DEC_EFFET_TUILE selon l'étape courante
    if state_step < 20:
        return "1_preparation"
    if state_step == STEP_2_1_DEF1:
        return "2_1_pose_def1"
    if state_step == STEP_2_2_DEF2:
        return "2_2_ajustement_def2"
    if state_step == 31:
        return "3_1_construction"
    if state_step == 32:
        return "3_2_revelation"
    if 40 <= state_step < 50:
        return "4_croissance"
    if 50 <= state_step < 60:
        return "5_attaques"
    return "6_menage_repousse"


def _classify_step2_target_family(
    obs: PlayerObservation,
    cfg: GameConfig,
    target: tuple[Any, ...],
) -> str:
    if not target:
        return "AUTRE"
    kind = str(target[0])
    if kind == "PASSER_IMPASSE":
        return "IMPASSE"
    if kind == "DEPOT":
        return "SABOTAGE_DEPOT"
    if kind == "REVE_ACTIVATION":
        return "REVE_ETOUFFEMENT"
    if kind == "LISIERE":
        tid, st_l, _ = obs.lisiere_tile_info(int(target[1]))
        if st_l == LISIERE_CONSTRUCTED:
            return "RAPPEL_REPOUSSE"
        fam, _, _ = SYNERGY_META[tid]
        if fam == FAMILLE_REVE:
            return "CONSTRUIRE_REVE"
        if fam == FAMILLE_CROISSANCE:
            return "CONSTRUIRE_NID"
        return "CONSTRUIRE_GARDIEN"
    if kind == "FORET":
        r_i, p_i = int(target[1]), int(target[2])
        if obs.parcel_has_nid(r_i, p_i):
            return "DEFENDRE_NID"
        # Rayon éligible au Piège d'accalmie (aucune machine active sur le rayon et piège dispo)
        ray_zero_mach = all(
            obs.machine_pos_status(r_i, mt)[1] == MACHINE_STATUS_RETIRED
            or obs.machine_pos_status(r_i, mt)[0] <= 0
            for mt in (MACHINE_ABATTEUSE, MACHINE_BULLDOZER)
        )
        if ray_zero_mach and not obs.ray_has_personal_trap(r_i):
            return "EMBUSCADE_ACCALMIE"
        return "PARADE_TERRAIN"
    return kind


def classify_option_family(
    obs: PlayerObservation,
    cfg: GameConfig,
    decision: DecisionRequest,
    opt: Any,
) -> str:
    """Regroupe une option légale par famille d'intention stratégique distincte."""
    dtype = decision.decision_type

    if dtype == DEC_POSE_DEFENSEUR_1:
        return _classify_step2_target_family(obs, cfg, opt)

    if dtype in (DEC_POSE_DEFENSEUR_2, DEC_REVISION_DEFENSEUR_2):
        if isinstance(opt, tuple) and opt:
            act = str(opt[0])
            if act in ("GARDER_REFLEXION", "VERROUILLER_DEFINITIF"):
                return "MAINTIEN_POSTE"
            if len(opt) >= 2 and isinstance(opt[1], tuple):
                return _classify_step2_target_family(obs, cfg, opt[1])
        if isinstance(opt, tuple):
            return _classify_step2_target_family(obs, cfg, opt)
        return "AUTRE"

    if dtype == DEC_OISEAU_CHOIX_JETON_1_1 and isinstance(opt, int):
        ci = opt
        if ci in (CARD_SABOTAGE, CARD_ECAILLE):
            return "GARDER_SABOTAGE_ECAILLE"
        if 1 <= ci <= 2 * obs.n_players:
            rm, mt = unpack_machine_card(ci)
            return f"GARDER_MACHINE_R{rm}_{'AB' if mt == MACHINE_ABATTEUSE else 'BU'}"
        return "AUTRE"

    if dtype == DEC_OISEAU_CHOIX_DE_1_3 and isinstance(opt, int):
        ri = opt
        t_c, _ = obs.tactique_code_bugs(ri - 1)
        if is_reve_code(t_c):
            return "DE_SUR_REVE"
        if is_tactique_charge(ri, obs.tour):
            return f"DE_CHARGE_RANG_{ri}"
        return f"DE_ASSAUT_RANG_{ri}"

    if dtype == DEC_HUMAIN_CHAMAN_2_1 and isinstance(opt, int):
        return "CHAMAN_CHANT" if opt == CHAMAN_CHANT else "CHAMAN_TAMBOUR"

    if dtype == DEC_MAMMIFERE_DUEL_2:
        return "POSER_DUEL_DEFI" if opt == "POSER_DUEL_DEFI" else "PASSER_DUEL"

    if dtype == DEC_OISEAU_VIGIE_2:
        if opt == "PASSER":
            return "PASSER_VIGIE"
        if isinstance(opt, tuple) and len(opt) >= 2:
            if opt[0] == VIGIE_KIND_RAY:
                return "VIGIE_RAYON"
            if opt[0] == VIGIE_KIND_RANK:
                rk_i = int(opt[1])
                t_c, _ = obs.tactique_code_bugs(rk_i)
                return "VIGIE_RANG_REVE" if is_reve_code(t_c) else "VIGIE_RANG_TACTIQUE"
        return "AUTRE_VIGIE"

    if dtype == DEC_SABOTAGE_CIBLE_3_2 and isinstance(opt, tuple) and len(opt) >= 2:
        r_m, mt_m = int(opt[0]), int(opt[1])
        r_tok = obs.machines[r_m * 2 + mt_m].rouges
        return "SABOTAGE_REFROIDIR_ROUGE" if r_tok >= 1 else "SABOTAGE_RECULER_MOBILE"

    if dtype == DEC_CHOIX_CASE_GARDIEN and isinstance(opt, int):
        return f"ICONE_HORLOGE_{opt}"

    if dtype == DEC_ORDRE_CONSTRUCTION_3_1 and isinstance(opt, int):
        tid, st_l, _ = obs.lisiere_tile_info(opt)
        if st_l == LISIERE_CONSTRUCTED:
            return "ORDRE_RAPPEL_REPOUSSE"
        fam, _, _ = SYNERGY_META[tid]
        return f"ORDRE_{fam}"

    if dtype == DEC_CHOIX_CIBLE_REVE_3_2 and isinstance(opt, tuple):
        if len(opt) == 0:
            return "ETOUFFER_AUCUNE"
        rays: list[int] = []
        for s in opt:
            if isinstance(s, tuple) and len(s) >= 2:
                r_s = int(s[0])
                if r_s not in rays:
                    rays.append(r_s)
            elif isinstance(s, int):
                c_s = obs.hand_of(s).card
                if c_s is not None and 1 <= c_s <= 2 * obs.n_players:
                    r_s, _ = unpack_machine_card(c_s)
                    if r_s not in rays:
                        rays.append(r_s)
        rays.sort()
        return f"ETOUFFER_{len(opt)}_R{'_'.join(str(r) for r in rays)}"

    if dtype == DEC_DEPLOIEMENT_NID_4_2 and isinstance(opt, tuple) and opt:
        mk = str(opt[0])
        if mk == "BUG":
            return "DEPLOYER_INSECTE_PISTE"
        if mk == "FORET" and len(opt) >= 3:
            nid_r = int(decision.context.get("ray", -1))
            nid_p = int(decision.context.get("p", -1))
            if int(opt[1]) == nid_r and int(opt[2]) == nid_p:
                return "GARNISON_NID"
            return "DEPLOYER_INSECTE_FORET"
        return mk

    if dtype == DEC_PIEGE_ACCALMIE_5_2 and isinstance(opt, int):
        ray = int(decision.context.get("ray", decision.decideur))
        cand_p = opt
        max_m_pos = max(
            (
                obs.machine_pos_status(ray, mt)[0]
                for mt in (MACHINE_ABATTEUSE, MACHINE_BULLDOZER)
                if obs.machine_pos_status(ray, mt)[1] != MACHINE_STATUS_RETIRED
            ),
            default=0,
        )
        return "PIEGE_FRONT_MACHINE" if cand_p >= max(1, max_m_pos) else "PIEGE_SANCTUAIRE_ARRIERE"

    if dtype == DEC_REPTILE_POSE_CROC_3_2 and isinstance(opt, tuple) and len(opt) >= 2:
        r_c, p_c = int(opt[0]), int(opt[1])
        if obs.parcel_has_nid(r_c, p_c):
            return "CROC_SUR_NID"
        return f"CROC_RAYON_{r_c}"

    if dtype == DEC_ENRACINEMENT_6_1:
        if opt == "PASSER":
            return "CONSERVER_TUILES_EN_PISTE"
        if isinstance(opt, tuple) and opt:
            return str(opt[0])
        if isinstance(opt, int):
            tid, _, _ = obs.lisiere_tile_info(opt)
            fam, _, _ = SYNERGY_META[tid]
            return f"REPOUSSE_{fam}"
        return "AUTRE_REPOUSSE"

    if dtype in (DEC_LIBERATION_BATISSEUR_3_1, DEC_LIBERATION_DEPOT_3_1):
        if isinstance(opt, tuple) and len(opt) >= 2:
            r_l = int(opt[2]) if len(opt) >= 4 else int(opt[0])
            p_l = int(opt[3]) if len(opt) >= 4 else int(opt[1])
            return _classify_step2_target_family(obs, cfg, ("FORET", r_l, p_l))
        return "RETOUR_FORET"

    if dtype == DEC_PLACEMENT_NID_3_1 and isinstance(opt, tuple) and len(opt) >= 2:
        p_n = int(opt[1])
        return "NID_FOND_RAYON" if p_n >= 4 else "NID_AVANT_POSTE"

    if dtype in (DEC_ORDRE_ATTAQUE_5_1, DEC_ORDRE_RATISSAGE_5_2) and isinstance(opt, tuple) and len(opt) >= 2:
        return f"ATTAQUE_RAYON_{int(opt[0])}_{'AB' if int(opt[1]) == MACHINE_ABATTEUSE else 'BU'}"

    if dtype == DEC_ACCALMIE_6_1:
        if opt == "PASSER" or opt == ("PASSER",):
            return "PASSER_ACCALMIE"
        if isinstance(opt, tuple) and opt:
            return str(opt[0])
        return "AUTRE_ACCALMIE"

    if dtype == DEC_SABOTAGE_CIBLE_4_2:
        if isinstance(opt, tuple) and len(opt) >= 2:
            return f"SABOTAGE_RECUL_R{int(opt[0])}"
        return "SABOTAGE_RECUL"

    if dtype == DEC_OISEAU_CHOIX_DE_4_1 and isinstance(opt, int):
        return f"DE_COL_{int(opt)}"

    if dtype == DEC_OISEAU_VIGIE_1_3 and isinstance(opt, int):
        return f"VIGIE_RAYON_{int(opt)}"

    if dtype == DEC_ECLOSION_NID_4_3A and isinstance(opt, tuple) and opt:
        if opt[0] == "PASSER_RESERVE_VIDE":
            return "PASSER_RESERVE_VIDE"
        nid_r = int(decision.context.get("ray", -1))
        nid_p = int(decision.context.get("p", -1))
        if len(opt) >= 3 and int(opt[1]) == nid_r and int(opt[2]) == nid_p:
            return "ECLOSION_SUR_NID"
        return "ECLOSION_ADJACENTE"

    if dtype == DEC_EFFET_TUILE:
        if opt in ("PASSER", "RESTER"):
            return "PASSER_EFFET"
        if isinstance(opt, tuple) and opt:
            if isinstance(opt[0], str):
                return f"EFFET_{opt[0]}"
            if len(opt) == 2 and all(isinstance(x, int) for x in opt):
                return f"EFFET_CIBLE_R{int(opt[0])}"
            if len(opt) >= 4 and all(isinstance(x, int) for x in opt[:4]):
                return f"EFFET_REDEPLOYER_R{int(opt[2])}"
            return f"EFFET_TUPLE_{len(opt)}"
        return f"EFFET_{opt}"

    return str(opt)


# ---------------------------------------------------------------------------
# Boussoles Stratégiques par Siège (Instrument B)
# ---------------------------------------------------------------------------


def _compass_target_bonus_centitrees(
    compass_id: str,
    obs: PlayerObservation,
    cfg: GameConfig,
    belief: BeliefSummary,
    target: tuple[Any, ...],
    *,
    is_first_defender: bool,
) -> float:
    """Bonus d'orientation borné (en centi-arbres) pour le siège étudié uniquement.

    Étalonné entre 45 et 115 centi-arbres (0,45 à 1,15 arbre) afin d'orienter franchement tous
    les arbitrages tactiques proches sans jamais commettre d'erreur suicidaire lorsqu'une parcelle
    vitale exige une Parade d'urgence (300+ centi-arbres).
    """
    if compass_id == COMPASS_TEMOIN or not target:
        return 0.0
    kind = str(target[0])
    if kind == "PASSER_IMPASSE":
        return 0.0

    # Urgence Éveil en Acte 2 (Tours 5..7) : si >= A+1 Gardiens sont en piste (ou en passe de l'être)
    # et qu'aucune machine n'a encore frappé ce tour, couvrir une frappe non parée vaut très cher !
    if compass_id == COMPASS_EVEIL and kind == "FORET" and 5 <= obs.tour <= 7:
        g_cnt = obs.count_gardiens_on_track()
        if cfg.nb_animaux_sauvages >= 1 and g_cnt >= cfg.nb_animaux_sauvages:
            r_f, p_f = int(target[1]), int(target[2])
            idx_f = r_f * MAX_P + (p_f - 1)
            defs_f = obs.parcel_defenseurs(r_f, p_f) + obs.parcel_insectes(r_f, p_f)
            if (
                obs.parcel_piege(r_f, p_f) != PIEGE_ACTIF
                and belief.parcel_strike_prob[idx_f] >= 0.25
                and defs_f < belief.parcel_expected_seuil[idx_f] <= defs_f + 1
            ):
                return 95.0

    if compass_id == COMPASS_PARADE:
        if kind == "FORET":
            r_f, p_f = int(target[1]), int(target[2])
            idx_f = r_f * MAX_P + (p_f - 1)
            defs_f = obs.parcel_defenseurs(r_f, p_f) + obs.parcel_insectes(r_f, p_f)
            if obs.parcel_piege(r_f, p_f) != PIEGE_ACTIF and belief.parcel_strike_prob[idx_f] >= 0.20:
                if defs_f < belief.parcel_expected_seuil[idx_f] <= defs_f + 1:
                    return 95.0
                return 55.0
            return 30.0
        if kind == "LISIERE":
            tid, st_l, _ = obs.lisiere_tile_info(int(target[1]))
            if st_l != LISIERE_CONSTRUCTED and tid in _COMPASS_PREFERRED_TILES[COMPASS_PARADE] and is_tile_text_active(cfg, tid):
                return 65.0
        return -20.0

    if compass_id == COMPASS_PIEGES:
        if kind == "FORET":
            r_f, p_f = int(target[1]), int(target[2])
            if cfg.is_v90:
                if "R" in cfg.peuples and obs.tour <= 6:
                    has_mach_here = any(
                        obs.machine_pos_status(r_f, mt)[1] != MACHINE_STATUS_RETIRED
                        and obs.machine_pos_status(r_f, mt)[0] == p_f
                        for mt in (MACHINE_ABATTEUSE, MACHINE_BULLDOZER)
                    )
                    if (
                        not has_mach_here
                        and obs.parcel_piege(r_f, p_f) != PIEGE_ACTIF
                        and obs.parcel_defenseurs(r_f, p_f) == 0
                    ):
                        return 80.0 if p_f >= 3 else 45.0
                return 15.0
            ray_zero = all(
                obs.machine_pos_status(r_f, mt)[1] == MACHINE_STATUS_RETIRED
                or obs.machine_pos_status(r_f, mt)[0] <= 0
                for mt in (MACHINE_ABATTEUSE, MACHINE_BULLDOZER)
            )
            if ray_zero and not obs.ray_has_personal_trap(r_f):
                cur_stand = sum(
                    obs.parcel_defenseurs(r_f, pq)
                    for pq in range(1, cfg.p_max + 1)
                    if not obs.is_route(r_f, pq)
                )
                if cur_stand == 1:
                    return 110.0
                if cur_stand == 0:
                    return 65.0
            return 15.0
        if kind == "LISIERE":
            tid, st_l, _ = obs.lisiere_tile_info(int(target[1]))
            if st_l != LISIERE_CONSTRUCTED and tid in _COMPASS_PREFERRED_TILES[COMPASS_PIEGES] and is_tile_text_active(cfg, tid):
                return 95.0
        return -15.0

    if compass_id == COMPASS_SABOTAGE:
        if (
            cfg.is_v90
            and kind == "FORET"
            and (not cfg.v90_disable_sabotage_sac)
            and obs.tour <= 5
            and not obs.player_has_defender_in_sabotage_cycle(obs.observer_seat)
        ):
            r_f, p_f = int(target[1]), int(target[2])
            has_mach_here = any(
                obs.machine_pos_status(r_f, mt)[1] != MACHINE_STATUS_RETIRED
                and obs.machine_pos_status(r_f, mt)[0] == p_f
                for mt in (MACHINE_ABATTEUSE, MACHINE_BULLDOZER)
            )
            if (
                not has_mach_here
                and belief.parcel_strike_prob[r_f * MAX_P + (p_f - 1)] < 0.22
            ):
                return 85.0 if obs.tour <= 4 else 45.0
        if kind == "DEPOT" and obs.depot_sabotage_stock > 0:
            return 115.0 if obs.depot_total_occupancy >= 1 else 90.0
        if kind == "LISIERE":
            tid, st_l, _ = obs.lisiere_tile_info(int(target[1]))
            if st_l != LISIERE_CONSTRUCTED and tid in _COMPASS_PREFERRED_TILES[COMPASS_SABOTAGE] and is_tile_text_active(cfg, tid):
                return 80.0
        return -15.0

    if compass_id == COMPASS_REVES:
        if kind == "REVE_ACTIVATION":
            rk_c = int(target[1])
            return 110.0 + float(TRACK_LEN - rk_c) * 8.0
        if kind == "LISIERE":
            tid, st_l, _ = obs.lisiere_tile_info(int(target[1]))
            fam, _, _ = SYNERGY_META[tid]
            if st_l == LISIERE_CONSTRUCTED:
                return -90.0 if (fam == FAMILLE_REVE and obs.tour <= 6) else -20.0
            if fam == FAMILLE_REVE:
                return 115.0
            if tid in _COMPASS_PREFERRED_TILES[COMPASS_REVES] and is_tile_text_active(cfg, tid):
                return 65.0
        return -20.0

    if compass_id == COMPASS_EVEIL:
        if kind == "LISIERE":
            tid, st_l, _ = obs.lisiere_tile_info(int(target[1]))
            if st_l == LISIERE_CONSTRUCTED:
                if cfg.is_v81_or_v90:
                    return 85.0 if (cfg.nb_animaux_sauvages >= 1 and tid.startswith("G")) else -10.0
                return -90.0 if (tid.startswith("G") and obs.tour <= 6) else -10.0
            if tid.startswith("G"):
                g_cnt = obs.count_gardiens_on_track()
                req = cfg.nb_animaux_sauvages + 1
                return 120.0 if (cfg.nb_animaux_sauvages >= 1 and g_cnt < req) else 80.0
        return -10.0

    if compass_id == COMPASS_REPOUSSE:
        if kind == "LISIERE":
            tid, st_l, _ = obs.lisiere_tile_info(int(target[1]))
            fam, _, _ = SYNERGY_META[tid]
            motif, orig_p, vois_p = TILE_REPOUSSE_SPEC[tid]
            if st_l == LISIERE_CONSTRUCTED:
                a_orig = 2 if motif == "[2]" else 1
                a_vois = 1 if motif == "[1+1]" else 0
                s_orig = cfg.seat_of_peuple(orig_p)
                s_vois = cfg.seat_of_peuple(vois_p)
                sch_o = (
                    sum(
                        obs.parcel_souches(s_orig, p_s)
                        for p_s in range(1, cfg.p_max + 1)
                        if not obs.is_route(s_orig, p_s)
                    )
                    if s_orig is not None
                    else 0
                )
                sch_v = (
                    sum(
                        obs.parcel_souches(s_vois, p_s)
                        for p_s in range(1, cfg.p_max + 1)
                        if not obs.is_route(s_vois, p_s)
                    )
                    if s_vois is not None
                    else 0
                )
                eff_g = min(sch_o, a_orig) + min(sch_v, a_vois)
                if eff_g <= 0:
                    return -60.0
                if obs.tour >= 4:
                    return 95.0 + 35.0 * float(eff_g)
                return 20.0
            rep_b = 45.0 if motif in ("[2]", "[1+1]") else 25.0
            if fam == FAMILLE_CROISSANCE:
                return 105.0 + rep_b * 0.4
            return 55.0 + rep_b
        if kind == "FORET":
            r_f, p_f = int(target[1]), int(target[2])
            if obs.parcel_has_nid(r_f, p_f):
                return 95.0
        return 0.0

    _ = is_first_defender
    return 0.0


def _compass_decision_bonus_centitrees(
    compass_id: str,
    obs: PlayerObservation,
    cfg: GameConfig,
    belief: BeliefSummary,
    decision: DecisionRequest,
    opt: Any,
) -> float:
    """Bonus d'orientation hors Étape 2 (Étapes 1, 3, 4, 5, 6 et Accessoires) en centi-arbres."""
    if compass_id == COMPASS_TEMOIN:
        return 0.0
    dtype = decision.decision_type

    if dtype in (DEC_POSE_DEFENSEUR_1,):
        if isinstance(opt, tuple):
            return _compass_target_bonus_centitrees(
                compass_id, obs, cfg, belief, opt, is_first_defender=True
            )
        return 0.0

    if dtype in (DEC_POSE_DEFENSEUR_2, DEC_REVISION_DEFENSEUR_2):
        if isinstance(opt, tuple) and len(opt) >= 2 and isinstance(opt[1], tuple):
            return _compass_target_bonus_centitrees(
                compass_id, obs, cfg, belief, opt[1], is_first_defender=False
            )
        return 0.0

    if dtype == DEC_HUMAIN_CHAMAN_2_1:
        if compass_id == COMPASS_REVES:
            return 85.0 if opt == CHAMAN_CHANT else -25.0
        if compass_id in (COMPASS_PARADE, COMPASS_EVEIL):
            return 65.0 if opt == CHAMAN_TAMBOUR else -15.0
        return 0.0

    if dtype == DEC_MAMMIFERE_DUEL_2:
        if compass_id in (COMPASS_PARADE, COMPASS_PIEGES):
            return 55.0 if opt == "POSER_DUEL_DEFI" else -20.0
        return 0.0

    if dtype == DEC_OISEAU_VIGIE_2 and isinstance(opt, tuple) and len(opt) >= 2:
        if compass_id == COMPASS_REVES and opt[0] == VIGIE_KIND_RANK:
            t_c, _ = obs.tactique_code_bugs(int(opt[1]))
            if is_reve_code(t_c):
                return 65.0
        if compass_id in (COMPASS_PARADE, COMPASS_PIEGES, COMPASS_EVEIL) and opt[0] == VIGIE_KIND_RAY:
            return 35.0
        return 0.0

    if dtype == DEC_OISEAU_CHOIX_JETON_1_1 and isinstance(opt, int):
        ci = opt
        if ci in (CARD_SABOTAGE, CARD_ECAILLE) and compass_id == COMPASS_SABOTAGE:
            return 80.0
        return 0.0

    if dtype == DEC_OISEAU_CHOIX_DE_1_3 and isinstance(opt, int):
        ri = opt
        t_c, _ = obs.tactique_code_bugs(ri - 1)
        if compass_id == COMPASS_REVES and is_reve_code(t_c):
            return 75.0
        return 0.0

    if dtype == DEC_SABOTAGE_CIBLE_3_2 and isinstance(opt, tuple) and len(opt) >= 2:
        r_m, mt_m = int(opt[0]), int(opt[1])
        r_tok = obs.machines[r_m * 2 + mt_m].rouges
        if compass_id == COMPASS_SABOTAGE:
            return 45.0 if r_tok >= 1 else 25.0
        if compass_id == COMPASS_PARADE and r_tok >= 1:
            return 50.0
        if compass_id in (COMPASS_PIEGES, COMPASS_EVEIL) and r_tok == 0:
            return 45.0
        return 0.0

    if dtype == DEC_CHOIX_CASE_GARDIEN and isinstance(opt, int):
        ic = opt
        if cfg.is_v90:
            pref_v9 = {
                COMPASS_PARADE: V9_TRIG_PARADE,
                COMPASS_PIEGES: V9_TRIG_FURTIVITE,
                COMPASS_SABOTAGE: V9_TRIG_FURTIVITE,
                COMPASS_EVEIL: V9_TRIG_ENTRAIDE,
                COMPASS_REVES: V9_TRIG_ENTRAIDE,
                COMPASS_REPOUSSE: V9_TRIG_PARADE,
            }.get(compass_id, 0)
            return 42.0 if V9_CASE_TO_TRIG.get(ic, 0) == pref_v9 else 0.0
        pref_ic = {
            COMPASS_PARADE: TRIG_PARADE,
            COMPASS_PIEGES: TRIG_PIEGEAGE,
            COMPASS_SABOTAGE: TRIG_SABOTAGE,
            COMPASS_REVES: TRIG_REVE,
            COMPASS_EVEIL: TRIG_ALERTE,
            COMPASS_REPOUSSE: TRIG_INSECTE,
        }.get(compass_id, 0)
        return 42.0 if ic == pref_ic else 0.0

    if dtype == DEC_DEPLOIEMENT_NID_4_2 and isinstance(opt, tuple) and opt:
        mk = str(opt[0])
        if compass_id == COMPASS_REVES and mk == "BUG":
            return 55.0
        if compass_id in (COMPASS_PARADE, COMPASS_PIEGES, COMPASS_REPOUSSE) and mk == "FORET":
            return 45.0
        return 0.0

    if dtype == DEC_PIEGE_ACCALMIE_5_2 and isinstance(opt, int):
        ray = int(decision.context.get("ray", decision.decideur))
        cand_p = opt
        max_m_pos = max(
            (
                obs.machine_pos_status(ray, mt)[0]
                for mt in (MACHINE_ABATTEUSE, MACHINE_BULLDOZER)
                if obs.machine_pos_status(ray, mt)[1] != MACHINE_STATUS_RETIRED
            ),
            default=0,
        )
        if compass_id == COMPASS_PIEGES and cand_p >= max(1, max_m_pos):
            return 45.0
        return 0.0

    if dtype == DEC_ENRACINEMENT_6_1:
        if opt == "PASSER":
            if compass_id in (COMPASS_EVEIL, COMPASS_REVES) and obs.tour <= 6:
                return 60.0
            return 0.0
        if not isinstance(opt, int):
            return 0.0
        sl_idx = opt
        tid_rt, _, _ = obs.lisiere_tile_info(sl_idx)
        fam_rt, _, _ = SYNERGY_META[tid_rt]
        motif, orig_p, vois_p = TILE_REPOUSSE_SPEC[tid_rt]
        a_orig = 2 if motif == "[2]" else 1
        a_vois = 1 if motif == "[1+1]" else 0
        s_orig = cfg.seat_of_peuple(orig_p)
        s_vois = cfg.seat_of_peuple(vois_p)
        sch_o = (
            sum(
                obs.parcel_souches(s_orig, p_s)
                for p_s in range(1, cfg.p_max + 1)
                if not obs.is_route(s_orig, p_s)
            )
            if s_orig is not None
            else 0
        )
        sch_v = (
            sum(
                obs.parcel_souches(s_vois, p_s)
                for p_s in range(1, cfg.p_max + 1)
                if not obs.is_route(s_vois, p_s)
            )
            if s_vois is not None
            else 0
        )
        eff_g = min(sch_o, a_orig) + min(sch_v, a_vois)
        if eff_g <= 0:
            return -80.0
        if compass_id == COMPASS_REPOUSSE and obs.tour >= 3:
            # Autorise la Repousse proactive dès le Tour 3..7 quand les souches sont au rendez-vous !
            early_unlock = 125.0 if obs.tour < 5 else 85.0
            return early_unlock + 35.0 * float(eff_g)
        if compass_id == COMPASS_EVEIL and tid_rt.startswith("G") and obs.tour <= 6:
            return -120.0
        if compass_id == COMPASS_REVES and fam_rt == FAMILLE_REVE and obs.tour <= 6:
            return -120.0
        return 0.0

    if dtype == DEC_ACCALMIE_6_1 and isinstance(opt, tuple) and opt:
        act = str(opt[0])
        if compass_id == COMPASS_SABOTAGE:
            if act == "INFILTRER_SABOTAGE":
                return 115.0 if obs.tour <= 5 else (35.0 if obs.tour == 6 else 0.0)
            if act == "PASSER" and obs.tour <= 4:
                return -25.0
            return 0.0
        if compass_id == COMPASS_PIEGES:
            return (
                115.0
                if act
                in (
                    "POSER_PIEGE_R",
                    "DEPLACER_PIEGE_R",
                    "POSER_PIEGE_PERSO",
                    "POSER_CROC",
                    "DEPLACER_CROC",
                )
                else 0.0
            )
        if compass_id == COMPASS_EVEIL:
            return 115.0 if act == "ENRACINER_GARDIEN" else 0.0
        if compass_id == COMPASS_REPOUSSE:
            return 105.0 if act in ("ENRACINER_NID", "ENRACINER_GARDIEN") else 0.0
        return 0.0

    if dtype == DEC_EFFET_TUILE and isinstance(opt, tuple) and opt and isinstance(opt[0], str):
        tag = opt[0].upper()
        if compass_id == COMPASS_SABOTAGE and tag in ("REFROIDIR", "COOL", "SABOTAGE", "DEPOT", "ECAILLE", "SEMER_ECAILLE"):
            return 45.0
        if compass_id == COMPASS_PIEGES and tag in ("CROC", "PIEGE"):
            return 45.0
        if compass_id == COMPASS_REVES and tag in ("SLIDE", "ALTER", "ALTERER"):
            return 45.0
        if compass_id == COMPASS_EVEIL and tag in ("REDRESSER", "FLIP_DUEL_BOTH"):
            return 50.0
        if compass_id == COMPASS_PARADE and tag in ("RELEVER", "DUEL", "RETOURNER_TERRITOIRE"):
            return 45.0
    return 0.0


class _HeterogeneousSeatScorer:
    """Évaluateur coopératif par siège : `B2` pur sur les alliés, boussole dédiée sur `focal_seat`."""

    retreat_orphans: bool = True

    def __init__(
        self,
        focal_seat: int,
        compass_id: str,
        weights: B2Weights = DEFAULT_B2_WEIGHTS,
    ) -> None:
        self.focal_seat = focal_seat
        self.compass_id = compass_id
        self.weights = weights

    def __call__(
        self,
        obs: PlayerObservation,
        cfg: GameConfig,
        belief: BeliefSummary,
        target: tuple[Any, ...],
        is_first_defender: bool,
    ) -> float:
        if obs.observer_seat != self.focal_seat:
            return score_target_b2(obs, cfg, belief, target, is_first_defender)
        if self.compass_id == PASSIVE_COMPASS_ID:
            return score_target_b0(obs, cfg, belief, target, is_first_defender)
        base = (
            score_target_b2_trees(
                obs,
                cfg,
                belief,
                target,
                is_held_spot=False,
                is_first_defender=is_first_defender,
                weights=self.weights,
            )
            * TREE_SCORE_UNIT
        )
        return base + _compass_target_bonus_centitrees(
            self.compass_id,
            obs,
            cfg,
            belief,
            target,
            is_first_defender=is_first_defender,
        )

    def held_score(
        self,
        obs: PlayerObservation,
        cfg: GameConfig,
        belief: BeliefSummary,
        cur_spot: tuple[Any, ...],
    ) -> float:
        if obs.observer_seat != self.focal_seat:
            return score_target_b2.held_score(obs, cfg, belief, cur_spot)
        if self.compass_id == PASSIVE_COMPASS_ID:
            return score_target_b0(obs, cfg, belief, cur_spot, False) + 250.0
        base = (
            score_target_b2_trees(
                obs,
                cfg,
                belief,
                cur_spot,
                is_held_spot=True,
                is_first_defender=False,
                weights=self.weights,
            )
            * TREE_SCORE_UNIT
        )
        return base + _compass_target_bonus_centitrees(
            self.compass_id,
            obs,
            cfg,
            belief,
            cur_spot,
            is_first_defender=False,
        )

    def choose_step2_accessory(
        self,
        obs: PlayerObservation,
        cfg: GameConfig,
        belief: BeliefSummary,
        decision: DecisionRequest,
    ) -> Any:
        if obs.observer_seat != self.focal_seat:
            if decision.decision_type == DEC_OISEAU_VIGIE_2:
                return select_best_vigie_target(obs, cfg, belief, allowed_opts=decision.options)
            if decision.decision_type == DEC_MAMMIFERE_DUEL_2:
                r_d = int(decision.context.get("ray", obs.observer_seat))
                p_d = int(decision.context.get("p", 1))
                idx_d = r_d * MAX_P + (p_d - 1)
                if obs.duel_state[0] != DUEL_TERRITOIRE_TENU and (
                    belief.parcel_strike_prob[idx_d] >= 0.15 or obs.duel_state[0] == 0
                ):
                    return "POSER_DUEL_DEFI"
                return "PASSER"
            return None
        return _choose_with_compass(obs, cfg, belief, decision, self.compass_id, scorer=self)


def _choose_with_compass(
    obs: PlayerObservation,
    cfg: GameConfig,
    belief: BeliefSummary,
    decision: DecisionRequest,
    compass_id: str,
    *,
    scorer: Any | None = None,
) -> Any:
    opts = decision.options
    if len(opts) == 1:
        return opts[0]
    if compass_id == COMPASS_TEMOIN:
        from bots.heuristic_engine import BotB2

        return BotB2.choose(obs, decision, cfg)

    base_scores = score_decision_options_centitrees(obs, cfg, belief, decision, scorer=scorer)
    best_idx = 0
    best_key: tuple[float, int] | None = None
    for idx, (opt, sc_base) in enumerate(zip(opts, base_scores, strict=True)):
        sc = sc_base + _compass_decision_bonus_centitrees(compass_id, obs, cfg, belief, decision, opt)
        tb = int(
            rand_u64(
                cfg.exp_seed,
                cfg.rep_id,
                SRC_BOT_TIEBREAK,
                obs.tour,
                obs.observer_seat,
                ((obs.step + 503) * 37 + idx) & 0xFFFFFFFF,
            )
        )
        cand_key = (round(sc, 6), tb)
        if best_key is None or cand_key > best_key:
            best_key = cand_key
            best_idx = idx
    return opts[best_idx]


def play_twin_game_with_focal_compass(
    state: GameState,
    *,
    focal_seat: int,
    compass_id: str,
    telemetry: TelemetryTracker | None = None,
    on_decision: Any | None = None,
    max_steps: int = 2000,
) -> GameOver:
    """Déroule une partie complète où seul `focal_seat` suit `compass_id`, tous ses alliés jouant `B2`."""
    het_scorer = _HeterogeneousSeatScorer(focal_seat=focal_seat, compass_id=compass_id)
    steps = 0
    while True:
        steps += 1
        if steps > max_steps:
            raise RuntimeError(
                f"max_steps={max_steps} dépassé dans play_twin_game_with_focal_compass "
                f"(seat={focal_seat}, compass={compass_id}, tour={state.tour}, step={state.step})"
            )
        out = step_until_decision(state, max_internal_steps=max_steps, telemetry=telemetry)
        if isinstance(out, GameOver):
            return out

        if state.step in (STEP_2_1_DEF1, STEP_2_2_DEF2) and out.decision_type in (
            DEC_HUMAIN_CHAMAN_2_1,
            DEC_POSE_DEFENSEUR_1,
            DEC_POSE_DEFENSEUR_2,
        ):
            resolve_step2_full_with_ticks(
                state,
                het_scorer,
                k_max_passes=None,
                epsilon_base=24.0,
                epsilon_step=12.0,
                telemetry=telemetry,
                post_revision_hook=None,
                on_decision=on_decision,
            )
            continue

        if out.decideur != focal_seat or compass_id == COMPASS_TEMOIN:
            choice = choose_b2(state, out)
        elif compass_id == PASSIVE_COMPASS_ID:
            choice = choose_b0(state, out)
        else:
            obs_d = state.get_observation(out.decideur)
            bel_d = build_belief_summary(obs_d, state.cfg)
            choice = _choose_with_compass(
                obs_d, state.cfg, bel_d, out, compass_id, scorer=het_scorer
            )
        if on_decision is not None:
            on_decision(state, out, choice)
        apply_choice(state, choice, telemetry=telemetry)


# ---------------------------------------------------------------------------
# Instrument A — Scanner de Palette dans l'Instant (`PaletteAccumulator`)
# ---------------------------------------------------------------------------


def _new_palette_bucket() -> dict[str, float]:
    return {
        "n_decisions": 0.0,
        "sum_legal_options": 0.0,
        "sum_distinct_families": 0.0,
        "sum_viable_options": 0.0,
        "sum_viable_families": 0.0,
        "n_multifamily": 0.0,
        "n_forced_rail": 0.0,
        "n_rich_dilemma": 0.0,
        "n_very_rich_dilemma": 0.0,
        "n_cosmetic_tie": 0.0,
        "n_rollout_checks": 0.0,
        "n_rollout_viable": 0.0,
        "n_rollout_cosmetic": 0.0,
        "sum_rollout_abs_delta": 0.0,
    }


def _merge_palette_bucket(dst: dict[str, float], src: dict[str, Any]) -> None:
    for k in dst:
        dst[k] += float(src.get(k, 0.0))


def _finalize_palette_bucket(b: dict[str, float]) -> dict[str, Any]:
    n = round(b["n_decisions"])
    if n <= 0:
        return {"n_decisions": 0}
    n_mf = round(b["n_multifamily"])
    n_rc = round(b["n_rollout_checks"])
    out: dict[str, Any] = {
        "n_decisions": n,
        "n_multifamily_decisions": n_mf,
        "mean_legal_options": round(b["sum_legal_options"] / n, 2),
        "mean_distinct_families": round(b["sum_distinct_families"] / n, 2),
        "mean_viable_options": round(b["sum_viable_options"] / n, 2),
        "mean_viable_families": round(b["sum_viable_families"] / n, 2),
        "pct_forced_rail": round(b["n_forced_rail"] * 100.0 / n_mf, 2) if n_mf > 0 else 0.0,
        "pct_rich_dilemma": round(b["n_rich_dilemma"] * 100.0 / n, 2),
        "pct_very_rich_dilemma": round(b["n_very_rich_dilemma"] * 100.0 / n, 2),
        "pct_cosmetic_choices": round(b["n_cosmetic_tie"] * 100.0 / n, 2),
    }
    if n_rc > 0:
        out["n_rollout_checks"] = n_rc
        out["pct_rollout_verified_viable"] = round(b["n_rollout_viable"] * 100.0 / n_rc, 2)
        out["pct_rollout_cosmetic"] = round(b["n_rollout_cosmetic"] * 100.0 / n_rc, 2)
        out["mean_rollout_abs_delta_pts"] = round((b["sum_rollout_abs_delta"] / n_rc) * 100.0, 2)
    return out


class PaletteAccumulator:
    """Collecteur léger sans effet de bord (`delta == 0`) de la largeur de palette instantanée."""

    __slots__ = (
        "_rollout_done_this_game",
        "by_peuple",
        "by_step",
        "by_tour",
        "global_bucket",
        "observed_seats",
        "rollout_checks_per_game",
        "rollouts_per_branch",
        "viability_band_centitrees",
        "viability_drop_tol",
    )

    def __init__(
        self,
        *,
        observed_seats: frozenset[int],
        viability_band_centitrees: float = 35.0,
        viability_drop_tol: float = 0.03,
        rollout_checks_per_game: int = 1,
        rollouts_per_branch: int = 2,
    ) -> None:
        self.observed_seats = observed_seats
        self.viability_band_centitrees = viability_band_centitrees
        self.viability_drop_tol = viability_drop_tol
        self.rollout_checks_per_game = rollout_checks_per_game
        self.rollouts_per_branch = rollouts_per_branch
        self._rollout_done_this_game = 0
        self.global_bucket = _new_palette_bucket()
        self.by_peuple: dict[str, dict[str, float]] = {}
        self.by_step: dict[str, dict[str, float]] = {}
        self.by_tour: dict[str, dict[str, float]] = {}

    def reset_game_quota(self, observed_seats: frozenset[int]) -> None:
        self.observed_seats = observed_seats
        self._rollout_done_this_game = 0

    def _add_obs(
        self,
        peuple: str,
        step_key: str,
        tour_key: str,
        *,
        n_legal: int,
        n_fam: int,
        n_viable_opt: int,
        n_viable_fam: int,
        is_cosmetic: bool,
        rollout_res: tuple[bool, bool, float] | None,
    ) -> None:
        for b in (
            self.global_bucket,
            self.by_peuple.setdefault(peuple, _new_palette_bucket()),
            self.by_step.setdefault(step_key, _new_palette_bucket()),
            self.by_tour.setdefault(tour_key, _new_palette_bucket()),
        ):
            b["n_decisions"] += 1.0
            b["sum_legal_options"] += float(n_legal)
            b["sum_distinct_families"] += float(n_fam)
            b["sum_viable_options"] += float(n_viable_opt)
            b["sum_viable_families"] += float(n_viable_fam)
            if n_fam >= 2:
                b["n_multifamily"] += 1.0
                if n_viable_fam <= 1:
                    b["n_forced_rail"] += 1.0
            if n_viable_fam >= 2:
                b["n_rich_dilemma"] += 1.0
            if n_viable_fam >= 3:
                b["n_very_rich_dilemma"] += 1.0
            if is_cosmetic:
                b["n_cosmetic_tie"] += 1.0
            if rollout_res is not None:
                is_rv, is_rc, abs_dv = rollout_res
                b["n_rollout_checks"] += 1.0
                if is_rv:
                    b["n_rollout_viable"] += 1.0
                if is_rc:
                    b["n_rollout_cosmetic"] += 1.0
                b["sum_rollout_abs_delta"] += abs_dv

    def __call__(self, state: GameState, decision: DecisionRequest, _choice: Any) -> None:
        opts = decision.options
        if len(opts) < 2:
            return
        seat = decision.decideur
        if seat not in self.observed_seats:
            return

        cfg = state.cfg
        obs = state.get_observation(seat)
        belief = build_belief_summary(obs, cfg)
        scores = score_decision_options_centitrees(obs, cfg, belief, decision)
        if not scores:
            return

        fams = [classify_option_family(obs, cfg, decision, o) for o in opts]
        best_sc = max(scores)
        band = self.viability_band_centitrees

        viable_indices = [i for i, sc in enumerate(scores) if best_sc - sc <= band]
        distinct_fams = set(fams)
        viable_fams = {fams[i] for i in viable_indices}

        # Détection légère d'équivalence cosmétique immédiate (plusieurs options viables d'une même
        # famille ayant un score strictement identique au millième et le même sous-type matériel)
        is_cosmetic = False
        if len(viable_indices) >= 2 and len(viable_fams) == 1:
            top_scores_rounded = {round(scores[i], 3) for i in viable_indices}
            if len(top_scores_rounded) == 1 and decision.decision_type not in (
                DEC_POSE_DEFENSEUR_1,
                DEC_POSE_DEFENSEUR_2,
                DEC_SABOTAGE_CIBLE_3_2,
            ):
                is_cosmetic = True

        # Sous-échantillon déterministe de rollouts appariés hors Ticks internes Step 2
        rollout_res: tuple[bool, bool, float] | None = None
        if (
            self._rollout_done_this_game < self.rollout_checks_per_game
            and len(distinct_fams) >= 2
            and state.step not in (STEP_2_1_DEF1, STEP_2_2_DEF2)
            and state.tour >= 2
        ):
            # Sélectionner les meilleures options des 2 premières familles distinctes
            best_by_fam: dict[str, tuple[float, int]] = {}
            for idx_o, (fm, sc_o) in enumerate(zip(fams, scores, strict=True)):
                prev = best_by_fam.get(fm)
                if prev is None or sc_o > prev[0]:
                    best_by_fam[fm] = (sc_o, idx_o)
            ranked_fams = sorted(best_by_fam.values(), key=lambda x: -x[0])
            if len(ranked_fams) >= 2:
                self._rollout_done_this_game += 1
                idx_a = ranked_fams[0][1]
                idx_b = ranked_fams[1][1]
                rollout_res = _evaluate_top2_family_rollout(
                    state,
                    opts[idx_a],
                    opts[idx_b],
                    n_rollouts=self.rollouts_per_branch,
                    viability_drop_tol=self.viability_drop_tol,
                )
                if rollout_res[1]:
                    is_cosmetic = True

        peuple = cfg.peuples[seat]
        step_key = _decision_step_bucket(state.step, decision)
        tour_key = f"T{state.tour}"
        self._add_obs(
            peuple,
            step_key,
            tour_key,
            n_legal=len(opts),
            n_fam=len(distinct_fams),
            n_viable_opt=len(viable_indices),
            n_viable_fam=len(viable_fams),
            is_cosmetic=is_cosmetic,
            rollout_res=rollout_res,
        )

    def to_compact_dict(self) -> dict[str, Any]:
        return {
            "global": self.global_bucket,
            "by_peuple": self.by_peuple,
            "by_step": self.by_step,
            "by_tour": self.by_tour,
        }


def _reseed_state_clone(state: GameState, new_seed: int, new_rep: int) -> GameState:
    cloned = state.clone()
    old = cloned.cfg
    cloned.cfg = replace(
        old,
        exp_seed=new_seed,
        rep_id=new_rep,
        continue_after_early_victory=(old.continue_after_early_victory and cloned.post_early_victory),
    )
    return cloned


def _finish_rollout_b2(state: GameState, max_steps: int = 2000) -> tuple[GameOver, TelemetryTracker]:
    trk = TelemetryTracker()
    steps = 0
    while True:
        steps += 1
        if steps > max_steps:
            raise RuntimeError("max_steps dépassé dans _finish_rollout_b2")
        out = step_until_decision(state, max_internal_steps=max_steps, telemetry=trk)
        if isinstance(out, GameOver):
            return out, trk
        if state.step in (STEP_2_1_DEF1, STEP_2_2_DEF2) and out.decision_type in (
            DEC_HUMAIN_CHAMAN_2_1,
            DEC_POSE_DEFENSEUR_1,
            DEC_POSE_DEFENSEUR_2,
        ):
            resolve_step2_full_with_ticks(
                state,
                score_target_b2,
                epsilon_base=24.0,
                epsilon_step=12.0,
                telemetry=trk,
            )
            continue
        apply_choice(state, choose_b2(state, out), telemetry=trk)


def _evaluate_top2_family_rollout(
    state_before: GameState,
    opt_a: Any,
    opt_b: Any,
    *,
    n_rollouts: int = 2,
    viability_drop_tol: float = 0.03,
) -> tuple[bool, bool, float]:
    """Compare par rollouts appariés les meilleures options de 2 familles d'intention distinctes."""
    sa_base = state_before.clone()
    apply_choice(sa_base, opt_a)
    sb_base = state_before.clone()
    apply_choice(sb_base, opt_b)

    if sa_base.raw_used_bytes() == sb_base.raw_used_bytes():
        return (True, True, 0.0)

    sum_a = 0.0
    sum_b = 0.0
    all_identical = True
    base_seed = state_before.cfg.exp_seed
    base_rep = state_before.cfg.rep_id

    for j in range(n_rollouts):
        r_seed = base_seed + 810_000 + j * 43
        r_rep = base_rep * 53 + j + 1
        out_a, trk_a = _finish_rollout_b2(_reseed_state_clone(sa_base, r_seed, r_rep))
        out_b, trk_b = _finish_rollout_b2(_reseed_state_clone(sb_base, r_seed, r_rep))
        sum_a += out_a.ratio_arbres
        sum_b += out_b.ratio_arbres
        if (
            abs(out_a.ratio_arbres - out_b.ratio_arbres) > 1e-6
            or out_a.cause_fin != out_b.cause_fin
            or out_a.tour_fin != out_b.tour_fin
            or trk_a.da_parade_classique != trk_b.da_parade_classique
            or trk_a.da_piege != trk_b.da_piege
            or trk_a.da_reve_annulation != trk_b.da_reve_annulation
            or trk_a.da_sabotage_revele != trk_b.da_sabotage_revele
        ):
            all_identical = False

    abs_dv = abs(sum_a - sum_b) / float(n_rollouts)
    is_viable = abs_dv <= (viability_drop_tol + 0.005)
    return (is_viable, all_identical, abs_dv)


# ---------------------------------------------------------------------------
# Extraction des empreintes d'une partie jumelle & calcul d'agentivité
# ---------------------------------------------------------------------------


def _extract_defense_shares(trk: TelemetryTracker) -> dict[str, float]:
    raw = {
        "parade": float(trk.da_parade_classique),
        "piege": float(trk.da_piege),
        "sabotage": float(trk.da_sabotage_revele),
        "reve": float(trk.da_reve_annulation),
        "repousse": float(trk.da_arbres_repousse_finale),
        "insectes": float(trk.da_parade_avec_insectes + trk.da_insecte_bug_deviation),
    }
    tot = sum(raw.values())
    if tot <= 0.0:
        return {k: 0.0 for k in DEFENSE_CHANNELS_6}
    return {k: v / tot for k, v in raw.items()}


def _extract_built_slots(state: GameState) -> frozenset[str]:
    cfg = state.cfg
    obs0 = state.get_observation(0)
    built: set[str] = set()
    for idx, slot_id in enumerate(cfg.lisiere_slots):
        _, st_l, _ = obs0.lisiere_tile_info(idx)
        if st_l in (LISIERE_CONSTRUCTED, LISIERE_ROOTED):
            built.add(slot_id)
    for slot_id, cnt in state_tile_built_fallback(state).items():
        if cnt > 0:
            built.add(slot_id)
    return frozenset(built)


def state_tile_built_fallback(state: GameState) -> dict[str, int]:
    out: dict[str, int] = {}
    for rk in range(TRACK_LEN):
        tc = state.get_tactique_at_rank(rk)
        if is_reve_code(tc):
            out[f"R{tc - 20}"] = 1
    for ic in range(1, 7):
        g_info = state.get_gardien_at_case(ic)
        g_num = g_info[0] if isinstance(g_info, tuple) else int(g_info)
        if g_num > 0:
            out[f"G{g_num}"] = 1
    return out


def _ending_code_str(cause_fin: str) -> str:
    if cause_fin in (CAUSE_REVE_RANG_1, CAUSE_SOMMEIL_PATRON, CAUSE_SOMMEIL_AND_EVEIL):
        return "SOMMEIL"
    if cause_fin in (CAUSE_REVEIL_GARDIENS, CAUSE_EVEIL_FORET):
        return "EVEIL"
    return "TOUR_8"


@dataclass(frozen=True, slots=True)
class TwinRunOutcome:
    compass_id: str
    ratio_arbres: float
    ending: str
    tour_fin: int
    built_slots: frozenset[str]
    active_motor_tokens: frozenset[str]
    defense_shares: dict[str, float]
    n_built_g: int
    n_built_r: int
    n_built_m: int


def _snapshot_twin_outcome(
    compass_id: str,
    state: GameState,
    game_over: GameOver,
    trk: TelemetryTracker,
) -> TwinRunOutcome:
    built = _extract_built_slots(state)
    activated = {sl for sl, cnt in trk.tile_activations.items() if cnt > 0}
    motor_tokens = frozenset(built | {f"ACT:{sl}" for sl in activated})
    n_g = sum(1 for sl in built if sl.startswith("G"))
    n_r = sum(1 for sl in built if sl.startswith("R"))
    n_m = sum(1 for sl in built if sl.startswith("M"))
    return TwinRunOutcome(
        compass_id=compass_id,
        ratio_arbres=float(game_over.ratio_arbres),
        ending=_ending_code_str(game_over.cause_fin),
        tour_fin=int(game_over.tour_fin),
        built_slots=built,
        active_motor_tokens=motor_tokens,
        defense_shares=_extract_defense_shares(trk),
        n_built_g=n_g,
        n_built_r=n_r,
        n_built_m=n_m,
    )


def _jaccard_distance(a: frozenset[str], b: frozenset[str]) -> float:
    union_n = len(a | b)
    if union_n == 0:
        return 0.0
    return 1.0 - (len(a & b) / float(union_n))


def _tvd_shares(sa: dict[str, float], sb: dict[str, float]) -> float:
    return 0.5 * sum(abs(sa.get(k, 0.0) - sb.get(k, 0.0)) for k in DEFENSE_CHANNELS_6)


def run_seat_agency_twin_cluster(
    cfg: GameConfig,
    *,
    focal_seat: int,
    agency_cfg: AgencyStudyConfig,
    cached_temoin: TwinRunOutcome | None = None,
) -> dict[str, Any]:
    """Exécute la grappe de parties jumelles sur `(cfg, focal_seat)` à dés et alliés constants."""
    outcomes: dict[str, TwinRunOutcome] = {}
    for comp_id in agency_cfg.compasses:
        if comp_id == COMPASS_TEMOIN and cached_temoin is not None:
            outcomes[COMPASS_TEMOIN] = cached_temoin
            continue
        st = GameState(cfg)
        trk = TelemetryTracker()
        go = play_twin_game_with_focal_compass(
            st,
            focal_seat=focal_seat,
            compass_id=comp_id,
            telemetry=trk,
        )
        outcomes[comp_id] = _snapshot_twin_outcome(comp_id, st, go, trk)

    passive_outcome: TwinRunOutcome | None = None
    if agency_cfg.include_passive_baseline:
        st_p = GameState(cfg)
        trk_p = TelemetryTracker()
        go_p = play_twin_game_with_focal_compass(
            st_p,
            focal_seat=focal_seat,
            compass_id=PASSIVE_COMPASS_ID,
            telemetry=trk_p,
        )
        passive_outcome = _snapshot_twin_outcome(PASSIVE_COMPASS_ID, st_p, go_p, trk_p)

    active_list = [outcomes[c] for c in agency_cfg.compasses]
    ratios_sorted = sorted((o.ratio_arbres for o in active_list), reverse=True)
    best_ratio = ratios_sorted[0]
    worst_ratio = ratios_sorted[-1]
    top2_gap = (ratios_sorted[0] - ratios_sorted[1]) if len(ratios_sorted) >= 2 else 0.0
    temoin_ratio = outcomes[COMPASS_TEMOIN].ratio_arbres
    tol = agency_cfg.viability_drop_tol

    viable_outcomes = [
        o
        for o in active_list
        if o.ratio_arbres >= best_ratio - tol and o.ratio_arbres >= temoin_ratio - tol
    ]
    n_viable = len(viable_outcomes)

    # Distance de Jaccard moyenne entre moteurs construits/activés des boussoles viables
    jacc_pairs: list[float] = []
    pool_for_jacc = viable_outcomes if len(viable_outcomes) >= 2 else active_list
    for i in range(len(pool_for_jacc)):
        for j in range(i + 1, len(pool_for_jacc)):
            jacc_pairs.append(
                _jaccard_distance(
                    pool_for_jacc[i].active_motor_tokens,
                    pool_for_jacc[j].active_motor_tokens,
                )
            )
    mean_jacc = (sum(jacc_pairs) / len(jacc_pairs)) if jacc_pairs else 0.0

    # Amplitude maximale de déformation des canaux défensifs sur ce même tirage de dés
    max_tvd = 0.0
    for i in range(len(active_list)):
        for j in range(i + 1, len(active_list)):
            max_tvd = max(max_tvd, _tvd_shares(active_list[i].defense_shares, active_list[j].defense_shares))

    channel_swings: dict[str, float] = {}
    for ch in DEFENSE_CHANNELS_6:
        vals_ch = [o.defense_shares[ch] for o in active_list]
        channel_swings[ch] = max(vals_ch) - min(vals_ch)

    endings_set = {o.ending for o in active_list}
    viable_endings_set = {o.ending for o in viable_outcomes}
    ending_steerable = len(endings_set) >= 2
    viable_ending_steerable = len(viable_endings_set) >= 2
    steered_sommeil = ("SOMMEIL" in endings_set) and (len(endings_set) >= 2)
    steered_eveil = ("EVEIL" in endings_set) and (len(endings_set) >= 2)

    skill_lev = (best_ratio - passive_outcome.ratio_arbres) if passive_outcome is not None else 0.0

    # Score d'intérêt éditorial pour extraction éventuelle de parties jumelles remarquables
    drama_score = (
        (2.0 if viable_ending_steerable else (1.0 if ending_steerable else 0.0))
        + mean_jacc * 1.5
        + max_tvd * 1.5
        + (0.8 if best_ratio >= 0.72 and n_viable >= 3 else 0.0)
    )
    best_non_temoin = max(
        (o for o in active_list if o.compass_id != COMPASS_TEMOIN),
        key=lambda o: (
            1 if o.ending != outcomes[COMPASS_TEMOIN].ending else 0,
            _jaccard_distance(o.active_motor_tokens, outcomes[COMPASS_TEMOIN].active_motor_tokens),
            o.ratio_arbres,
        ),
    )

    return {
        "peuple": cfg.peuples[focal_seat],
        "focal_seat": focal_seat,
        "outcomes": outcomes,
        "passive_outcome": passive_outcome,
        "best_ratio": best_ratio,
        "worst_ratio": worst_ratio,
        "temoin_ratio": temoin_ratio,
        "top2_gap": top2_gap,
        "active_range": best_ratio - worst_ratio,
        "skill_leverage": skill_lev,
        "n_viable_compasses": n_viable,
        "viable_compass_ids": {o.compass_id for o in viable_outcomes},
        "mean_motor_jaccard": mean_jacc,
        "max_defense_tvd": max_tvd,
        "channel_swings": channel_swings,
        "distinct_endings": len(endings_set),
        "ending_steerable": ending_steerable,
        "viable_ending_steerable": viable_ending_steerable,
        "steered_sommeil": steered_sommeil,
        "steered_eveil": steered_eveil,
        "drama_score": drama_score,
        "contrast_compass_id": best_non_temoin.compass_id,
    }


# ---------------------------------------------------------------------------
# Pré-agrégation compacte par unité Worker (`run_agency_unit_pass`)
# ---------------------------------------------------------------------------


def _new_agency_cluster_bucket() -> dict[str, float]:
    b: dict[str, float] = {
        "n_clusters": 0.0,
        "sum_viable_compasses": 0.0,
        "n_multi_motor_ge3": 0.0,
        "n_single_rail_eq1": 0.0,
        "sum_motor_jaccard": 0.0,
        "sum_defense_tvd": 0.0,
        "sum_distinct_endings": 0.0,
        "n_ending_steerable": 0.0,
        "n_viable_ending_steerable": 0.0,
        "n_steered_sommeil": 0.0,
        "n_steered_eveil": 0.0,
        "sum_best_ratio": 0.0,
        "sum_temoin_ratio": 0.0,
        "sum_active_range": 0.0,
        "sum_top2_gap": 0.0,
        "n_passive": 0.0,
        "sum_skill_leverage": 0.0,
    }
    for ch in DEFENSE_CHANNELS_6:
        b[f"swing_{ch}"] = 0.0
    return b


def _add_cluster_to_bucket(b: dict[str, float], cl: dict[str, Any], has_passive: bool) -> None:
    b["n_clusters"] += 1.0
    nv = int(cl["n_viable_compasses"])
    b["sum_viable_compasses"] += float(nv)
    if nv >= 3:
        b["n_multi_motor_ge3"] += 1.0
    if nv <= 1:
        b["n_single_rail_eq1"] += 1.0
    b["sum_motor_jaccard"] += float(cl["mean_motor_jaccard"])
    b["sum_defense_tvd"] += float(cl["max_defense_tvd"])
    b["sum_distinct_endings"] += float(cl["distinct_endings"])
    if cl["ending_steerable"]:
        b["n_ending_steerable"] += 1.0
    if cl["viable_ending_steerable"]:
        b["n_viable_ending_steerable"] += 1.0
    if cl["steered_sommeil"]:
        b["n_steered_sommeil"] += 1.0
    if cl["steered_eveil"]:
        b["n_steered_eveil"] += 1.0
    b["sum_best_ratio"] += float(cl["best_ratio"])
    b["sum_temoin_ratio"] += float(cl["temoin_ratio"])
    b["sum_active_range"] += float(cl["active_range"])
    b["sum_top2_gap"] += float(cl["top2_gap"])
    if has_passive:
        b["n_passive"] += 1.0
        b["sum_skill_leverage"] += float(cl["skill_leverage"])
    for ch in DEFENSE_CHANNELS_6:
        b[f"swing_{ch}"] += float(cl["channel_swings"][ch])


def _merge_cluster_bucket(dst: dict[str, float], src: dict[str, Any]) -> None:
    for k in dst:
        dst[k] += float(src.get(k, 0.0))


def _finalize_cluster_bucket(b: dict[str, float]) -> dict[str, Any]:
    n = round(b["n_clusters"])
    if n <= 0:
        return {"n_seat_clusters": 0}
    np = round(b["n_passive"])
    out: dict[str, Any] = {
        "n_seat_clusters": n,
        "mean_viable_compasses": round(b["sum_viable_compasses"] / n, 2),
        "pct_multi_motor_ge3": round(b["n_multi_motor_ge3"] * 100.0 / n, 2),
        "pct_single_rail_eq1": round(b["n_single_rail_eq1"] * 100.0 / n, 2),
        "mean_motor_tile_jaccard_pct": round((b["sum_motor_jaccard"] / n) * 100.0, 2),
        "mean_defense_swing_tvd_pct": round((b["sum_defense_tvd"] / n) * 100.0, 2),
        "max_channel_steering_pts": {
            ch: round((b[f"swing_{ch}"] / n) * 100.0, 2) for ch in DEFENSE_CHANNELS_6
        },
        "mean_distinct_endings": round(b["sum_distinct_endings"] / n, 2),
        "pct_ending_steerable": round(b["n_ending_steerable"] * 100.0 / n, 2),
        "pct_viable_ending_steerable": round(b["n_viable_ending_steerable"] * 100.0 / n, 2),
        "pct_steerable_to_sommeil": round(b["n_steered_sommeil"] * 100.0 / n, 2),
        "pct_steerable_to_eveil": round(b["n_steered_eveil"] * 100.0 / n, 2),
        "mean_best_compass_pct": round((b["sum_best_ratio"] / n) * 100.0, 2),
        "mean_temoin_pct": round((b["sum_temoin_ratio"] / n) * 100.0, 2),
        "mean_active_compass_range_pts": round((b["sum_active_range"] / n) * 100.0, 2),
        "mean_top2_compass_gap_pts": round((b["sum_top2_gap"] / n) * 100.0, 2),
        "mean_skill_leverage_pts": round((b["sum_skill_leverage"] / np) * 100.0, 2) if np > 0 else None,
    }
    return out


def _new_compass_profile_bucket() -> dict[str, float]:
    b: dict[str, float] = {
        "n_runs": 0.0,
        "n_viable": 0.0,
        "sum_ratio": 0.0,
        "n_tour_8": 0.0,
        "n_sommeil": 0.0,
        "n_eveil": 0.0,
        "sum_built_g": 0.0,
        "sum_built_r": 0.0,
        "sum_built_m": 0.0,
    }
    for ch in DEFENSE_CHANNELS_6:
        b[f"share_{ch}"] = 0.0
    return b


def _add_outcome_to_compass_bucket(
    b: dict[str, float],
    o: TwinRunOutcome,
    *,
    is_viable: bool,
) -> None:
    b["n_runs"] += 1.0
    if is_viable:
        b["n_viable"] += 1.0
    b["sum_ratio"] += o.ratio_arbres
    if o.ending == "SOMMEIL":
        b["n_sommeil"] += 1.0
    elif o.ending == "EVEIL":
        b["n_eveil"] += 1.0
    else:
        b["n_tour_8"] += 1.0
    b["sum_built_g"] += float(o.n_built_g)
    b["sum_built_r"] += float(o.n_built_r)
    b["sum_built_m"] += float(o.n_built_m)
    for ch in DEFENSE_CHANNELS_6:
        b[f"share_{ch}"] += float(o.defense_shares[ch])


def _merge_compass_bucket(dst: dict[str, float], src: dict[str, Any]) -> None:
    for k in dst:
        dst[k] += float(src.get(k, 0.0))


def _finalize_compass_bucket(cid: str, b: dict[str, float]) -> dict[str, Any]:
    n = round(b["n_runs"])
    if n <= 0:
        return {"compass_id": cid, "n_runs": 0}
    return {
        "compass_id": cid,
        "label_fr": COMPASS_LABELS_FR.get(cid, cid),
        "n_runs": n,
        "pct_viable": round(b["n_viable"] * 100.0 / n, 2),
        "pct_arbres": round((b["sum_ratio"] / n) * 100.0, 2),
        "pct_tour_8": round(b["n_tour_8"] * 100.0 / n, 2),
        "pct_sommeil": round(b["n_sommeil"] * 100.0 / n, 2),
        "pct_eveil": round(b["n_eveil"] * 100.0 / n, 2),
        "mean_built_tiles": {
            "G": round(b["sum_built_g"] / n, 2),
            "R": round(b["sum_built_r"] / n, 2),
            "M": round(b["sum_built_m"] / n, 2),
        },
        "defense_shares_pct": {
            ch: round((b[f"share_{ch}"] / n) * 100.0, 2) for ch in DEFENSE_CHANNELS_6
        },
    }


def run_agency_unit_pass(
    *,
    peuples: tuple[str, ...],
    mode: int,
    reglette_profile: str,
    tile_profiles: tuple[tuple[str, str], ...],
    k_max: int,
    exp_seed: int,
    rep_start: int,
    n_games: int,
    assise_key: str,
    variant_id: str,
    agency_cfg: AgencyStudyConfig,
    profil_piste: str = CANONICAL_PROFIL_PISTE,
    bonus_draw_mode: str = BONUS_DRAW_NONE,
    repousse_mode: str = REPOUSSE_MODE_FREE_6_1,
    charge_mode: str = CHARGE_MODE_V7_0,
    patron_enabled: bool = False,
    early_end_mode: str = EARLY_END_V7_0,
    reve_recall_rank1_only: bool = False,
    r7_choice_slide_or_alter: bool = False,
    sommeil_closing_policy: str = SOMMEIL_CLOSING_ASAP,
    rules_preset: str = RULES_PRESET_V8_1,
) -> dict[str, Any]:
    """Exécute l'étude complète d'Agentivité & de Palette sur une unité `(table, rep_start..+n_games)`."""
    eff_preset = rules_preset if rules_preset in RULES_PRESETS else RULES_PRESET_V9_0
    palette_acc = PaletteAccumulator(
        observed_seats=frozenset(),
        viability_band_centitrees=agency_cfg.viability_band_centitrees,
        viability_drop_tol=agency_cfg.viability_drop_tol,
        rollout_checks_per_game=agency_cfg.palette_rollout_checks_per_game,
        rollouts_per_branch=agency_cfg.palette_rollouts_per_branch,
    )
    global_cl = _new_agency_cluster_bucket()
    by_peuple_cl: dict[str, dict[str, float]] = {}
    compass_buckets: dict[str, dict[str, float]] = {}
    twin_games_simulated = 0
    best_twin_bm: dict[str, Any] | None = None

    for i in range(n_games):
        rep_id = rep_start + i
        obs_seats = select_observed_seats_for_rep(
            peuples, agency_cfg, exp_seed=exp_seed, rep_id=rep_id
        )
        if not obs_seats:
            continue

        _ = (
            reglette_profile,
            bonus_draw_mode,
            repousse_mode,
            charge_mode,
            patron_enabled,
            early_end_mode,
            reve_recall_rank1_only,
            r7_choice_slide_or_alter,
            sommeil_closing_policy,
            assise_key,
            variant_id,
        )
        cfg = GameConfig(
            n_players=len(peuples),
            mode=mode,
            peuples=peuples,
            exp_seed=exp_seed,
            rep_id=rep_id,
            max_revision_passes=k_max,
            tile_profiles=tile_profiles,
            profil_piste=profil_piste,
            rules_preset=eff_preset,
        )

        # 1. Partie Témoin partagée (alimente à la fois le Scanner de Palette et la branche TEMOIN)
        palette_acc.reset_game_quota(frozenset(obs_seats))
        st_tem = GameState(cfg)
        trk_tem = TelemetryTracker()
        go_tem = play_twin_game_with_focal_compass(
            st_tem,
            focal_seat=obs_seats[0],
            compass_id=COMPASS_TEMOIN,
            telemetry=trk_tem,
            on_decision=palette_acc,
        )
        temoin_out = _snapshot_twin_outcome(COMPASS_TEMOIN, st_tem, go_tem, trk_tem)
        twin_games_simulated += 1

        # 2. Grappes de parties jumelles par siège observé
        for seat in obs_seats:
            cl = run_seat_agency_twin_cluster(
                cfg,
                focal_seat=seat,
                agency_cfg=agency_cfg,
                cached_temoin=temoin_out,
            )
            twin_games_simulated += (len(agency_cfg.compasses) - 1) + (
                1 if agency_cfg.include_passive_baseline else 0
            )
            p_code = str(cl["peuple"])
            _add_cluster_to_bucket(global_cl, cl, agency_cfg.include_passive_baseline)
            _add_cluster_to_bucket(
                by_peuple_cl.setdefault(p_code, _new_agency_cluster_bucket()),
                cl,
                agency_cfg.include_passive_baseline,
            )

            viable_ids: set[str] = cl["viable_compass_ids"]
            for cid, out_c in cl["outcomes"].items():
                _add_outcome_to_compass_bucket(
                    compass_buckets.setdefault(cid, _new_compass_profile_bucket()),
                    out_c,
                    is_viable=(cid in viable_ids),
                )
            if cl["passive_outcome"] is not None:
                p_out: TwinRunOutcome = cl["passive_outcome"]
                _add_outcome_to_compass_bucket(
                    compass_buckets.setdefault(PASSIVE_COMPASS_ID, _new_compass_profile_bucket()),
                    p_out,
                    is_viable=False,
                )

            if best_twin_bm is None or float(cl["drama_score"]) > float(best_twin_bm["drama_score"]):
                c_alt = str(cl["contrast_compass_id"])
                alt_out: TwinRunOutcome = cl["outcomes"][c_alt]
                best_twin_bm = {
                    "drama_score": round(float(cl["drama_score"]), 4),
                    "assise_key": assise_key,
                    "variant_id": variant_id,
                    "peuples": list(peuples),
                    "mode": mode,
                    "reglette_profile": reglette_profile,
                    "profil_piste": profil_piste,
                    "bonus_draw_mode": bonus_draw_mode,
                    "repousse_mode": repousse_mode,
                    "charge_mode": charge_mode,
                    "patron_enabled": patron_enabled,
                    "early_end_mode": early_end_mode,
                    "reve_recall_rank1_only": reve_recall_rank1_only,
                    "r7_choice_slide_or_alter": r7_choice_slide_or_alter,
                    "sommeil_closing_policy": sommeil_closing_policy,
                    "tile_profiles": [list(tp) for tp in tile_profiles],
                    "k_max": k_max,
                    "exp_seed": exp_seed,
                    "rep_id": rep_id,
                    "focal_seat": seat,
                    "peuple": p_code,
                    "temoin_ending": temoin_out.ending,
                    "temoin_ratio": round(temoin_out.ratio_arbres, 4),
                    "contrast_compass_id": c_alt,
                    "contrast_ending": alt_out.ending,
                    "contrast_ratio": round(alt_out.ratio_arbres, 4),
                }

    return {
        "config": agency_cfg.to_dict(),
        "twin_games_simulated": twin_games_simulated,
        "palette": palette_acc.to_compact_dict(),
        "clusters_global": global_cl,
        "clusters_by_peuple": by_peuple_cl,
        "compass_buckets": compass_buckets,
        "best_twin_bookmark": best_twin_bm,
    }


# ---------------------------------------------------------------------------
# Synthèse multi-unités DuckDB -> Digest & Rapport Markdown
# ---------------------------------------------------------------------------


def _cluster_ci95_mean(values: Sequence[float]) -> tuple[float, float | None]:
    n = len(values)
    if n == 0:
        return (0.0, None)
    mean_v = sum(values) / float(n)
    if n < 2:
        return (mean_v, None)
    var = sum((x - mean_v) ** 2 for x in values) / float(n - 1)
    half = 1.96 * math.sqrt(var / float(n))
    return (mean_v, half)


def summarize_agency_study_from_rows(rows: Sequence[dict[str, Any]]) -> dict[str, Any] | None:
    """Agrège les colonnes `agency_study_json` de toutes les unités d'une campagne."""
    parsed_rows: list[tuple[dict[str, Any], dict[str, Any]]] = []
    for r in rows:
        raw_j = r.get("agency_study_json")
        if not raw_j:
            continue
        obj = json.loads(raw_j) if isinstance(raw_j, str) else raw_j
        if isinstance(obj, dict) and obj.get("clusters_global"):
            parsed_rows.append((r, obj))

    if not parsed_rows:
        return None

    pal_global = _new_palette_bucket()
    pal_by_peuple: dict[str, dict[str, float]] = {}
    pal_by_step: dict[str, dict[str, float]] = {}
    pal_by_tour: dict[str, dict[str, float]] = {}
    pal_by_n: dict[int, dict[str, float]] = {}

    cl_global = _new_agency_cluster_bucket()
    cl_by_peuple: dict[str, dict[str, float]] = {}
    cl_by_n: dict[int, dict[str, float]] = {}
    cl_by_variant: dict[str, dict[str, float]] = {}
    pal_by_variant: dict[str, dict[str, float]] = {}
    cl_by_assise: dict[str, dict[str, float]] = {}
    compass_global: dict[str, dict[str, float]] = {}

    total_twin_games = 0
    twin_bookmarks: list[dict[str, Any]] = []
    sample_cfg: dict[str, Any] = {}

    for row, ag in parsed_rows:
        if not sample_cfg and isinstance(ag.get("config"), dict):
            sample_cfg = dict(ag["config"])
        n_pl = int(row.get("n_players") or 0)
        vid = str(row.get("variant_id") or "BASE")
        akey = str(row.get("assise_key") or row.get("table_id") or "")
        total_twin_games += int(ag.get("twin_games_simulated") or 0)

        pal = ag.get("palette") or {}
        if isinstance(pal.get("global"), dict):
            _merge_palette_bucket(pal_global, pal["global"])
            if n_pl > 0:
                _merge_palette_bucket(pal_by_n.setdefault(n_pl, _new_palette_bucket()), pal["global"])
            _merge_palette_bucket(pal_by_variant.setdefault(vid, _new_palette_bucket()), pal["global"])
        for pk, pb in (pal.get("by_peuple") or {}).items():
            _merge_palette_bucket(pal_by_peuple.setdefault(str(pk), _new_palette_bucket()), pb)
        for sk, sb in (pal.get("by_step") or {}).items():
            _merge_palette_bucket(pal_by_step.setdefault(str(sk), _new_palette_bucket()), sb)
        for tk, tb in (pal.get("by_tour") or {}).items():
            _merge_palette_bucket(pal_by_tour.setdefault(str(tk), _new_palette_bucket()), tb)

        cg = ag.get("clusters_global") or {}
        _merge_cluster_bucket(cl_global, cg)
        if n_pl > 0:
            _merge_cluster_bucket(cl_by_n.setdefault(n_pl, _new_agency_cluster_bucket()), cg)
        _merge_cluster_bucket(cl_by_variant.setdefault(vid, _new_agency_cluster_bucket()), cg)
        if akey:
            _merge_cluster_bucket(cl_by_assise.setdefault(akey, _new_agency_cluster_bucket()), cg)

        for pk, cb in (ag.get("clusters_by_peuple") or {}).items():
            _merge_cluster_bucket(cl_by_peuple.setdefault(str(pk), _new_agency_cluster_bucket()), cb)

        for cid, cpb in (ag.get("compass_buckets") or {}).items():
            _merge_compass_bucket(
                compass_global.setdefault(str(cid), _new_compass_profile_bucket()), cpb
            )

        bm = ag.get("best_twin_bookmark")
        if isinstance(bm, dict) and bm.get("n_clusters", 1) != 0:
            twin_bookmarks.append(bm)

    if round(cl_global["n_clusters"]) <= 0:
        return None

    # Intervalles de confiance à 95 % groupés par assise sur les observables clés d'agentivité
    assise_viable_means: list[float] = []
    assise_steer_means: list[float] = []
    assise_lev_means: list[float] = []
    assise_summaries: list[dict[str, Any]] = []
    for ak, ab in sorted(cl_by_assise.items()):
        fin_a = _finalize_cluster_bucket(ab)
        if fin_a.get("n_seat_clusters", 0) <= 0:
            continue
        fin_a["assise_key"] = ak
        assise_summaries.append(fin_a)
        assise_viable_means.append(float(fin_a["mean_viable_compasses"]))
        assise_steer_means.append(float(fin_a["pct_ending_steerable"]))
        if isinstance(fin_a.get("mean_skill_leverage_pts"), (int, float)):
            assise_lev_means.append(float(fin_a["mean_skill_leverage_pts"]))

    _, ci_viable = _cluster_ci95_mean(assise_viable_means)
    _, ci_steer = _cluster_ci95_mean(assise_steer_means)
    _, ci_lev = _cluster_ci95_mean(assise_lev_means)

    global_agency_fin = _finalize_cluster_bucket(cl_global)
    global_agency_fin["n_twin_games_simulated"] = total_twin_games
    global_agency_fin["n_assises_evaluated"] = len(assise_summaries)
    global_agency_fin["ci95_half_viable_compasses"] = (
        round(ci_viable, 2) if ci_viable is not None else None
    )
    global_agency_fin["ci95_half_ending_steerable_pct"] = (
        round(ci_steer, 2) if ci_steer is not None else None
    )
    global_agency_fin["ci95_half_skill_leverage_pts"] = (
        round(ci_lev, 2) if ci_lev is not None else None
    )

    # Classement des assises les plus ouvertes vs les plus contraintes
    assise_ranked = sorted(
        assise_summaries,
        key=lambda x: (
            float(x["mean_viable_compasses"]),
            float(x["mean_motor_tile_jaccard_pct"]),
            float(x["pct_ending_steerable"]),
        ),
    )
    most_constrained = assise_ranked[:5]
    most_open = list(reversed(assise_ranked[-5:]))

    ordered_compass_ids = [c for c in (*ALL_7_COMPASS_IDS, PASSIVE_COMPASS_ID) if c in compass_global]
    compass_profiles = {
        cid: _finalize_compass_bucket(cid, compass_global[cid]) for cid in ordered_compass_ids
    }

    peuple_agency = {}
    for p_code in PEUPLES_ORDER:
        if p_code in cl_by_peuple:
            pa = _finalize_cluster_bucket(cl_by_peuple[p_code])
            pa["label_fr"] = PEUPLE_LABELS_FR.get(p_code, p_code)
            if p_code in pal_by_peuple:
                pa["palette"] = _finalize_palette_bucket(pal_by_peuple[p_code])
            peuple_agency[p_code] = pa

    by_step_fin = {
        sk: {
            "label_fr": STEP_BUCKET_LABELS_FR.get(sk, sk),
            **_finalize_palette_bucket(pal_by_step[sk]),
        }
        for sk in STEP_BUCKET_ORDER
        if sk in pal_by_step
    }
    by_tour_fin = {
        f"T{t}": _finalize_palette_bucket(pal_by_tour[f"T{t}"])
        for t in range(1, 9)
        if f"T{t}" in pal_by_tour
    }
    by_n_fin = {
        str(n_k): {
            "agency": _finalize_cluster_bucket(cl_by_n[n_k]),
            "palette": _finalize_palette_bucket(pal_by_n[n_k]) if n_k in pal_by_n else {},
        }
        for n_k in sorted(cl_by_n)
    }
    by_variant_fin = {
        v_k: {
            "agency": _finalize_cluster_bucket(cl_by_variant[v_k]),
            "palette": _finalize_palette_bucket(pal_by_variant[v_k]) if v_k in pal_by_variant else {},
        }
        for v_k in sorted(cl_by_variant)
    }

    twin_bookmarks.sort(key=lambda b: -float(b.get("drama_score", 0.0)))
    top_bookmarks = twin_bookmarks[:6]

    return {
        "schema_version": "7.0",
        "config": sample_cfg,
        "global_palette": _finalize_palette_bucket(pal_global),
        "palette_by_step": by_step_fin,
        "palette_by_tour": by_tour_fin,
        "global_agency": global_agency_fin,
        "compass_profiles": compass_profiles,
        "by_peuple": peuple_agency,
        "by_n_players": by_n_fin,
        "by_variant": by_variant_fin if len(by_variant_fin) > 1 else {},
        "most_open_assises": most_open,
        "most_constrained_assises": most_constrained,
        "remarkable_twin_bookmarks": top_bookmarks,
    }


def compact_agency_for_executive_digest(ag_block: dict[str, Any]) -> dict[str, Any]:
    """Produit le résumé exécutif compact (`< 5 Ko`) pour `data/digests_executifs/digest_<nom>.json`."""
    gp = ag_block.get("global_palette") or {}
    ga = ag_block.get("global_agency") or {}
    by_p_compact: dict[str, Any] = {}
    for p_code, p_info in (ag_block.get("by_peuple") or {}).items():
        pal_p = p_info.get("palette") or {}
        by_p_compact[p_code] = {
            "viable_compasses": p_info.get("mean_viable_compasses"),
            "pct_single_rail": p_info.get("pct_single_rail_eq1"),
            "motor_jaccard_pct": p_info.get("mean_motor_tile_jaccard_pct"),
            "defense_swing_pct": p_info.get("mean_defense_swing_tvd_pct"),
            "ending_steerable_pct": p_info.get("pct_ending_steerable"),
            "skill_leverage_pts": p_info.get("mean_skill_leverage_pts"),
            "viable_families_instant": pal_p.get("mean_viable_families"),
            "pct_forced_rail_instant": pal_p.get("pct_forced_rail"),
        }
    comp_compact: dict[str, Any] = {}
    for cid, c_info in (ag_block.get("compass_profiles") or {}).items():
        comp_compact[cid] = {
            "pct_arbres": c_info.get("pct_arbres"),
            "pct_viable": c_info.get("pct_viable"),
            "pct_sommeil": c_info.get("pct_sommeil"),
            "pct_eveil": c_info.get("pct_eveil"),
            "defense_shares_pct": c_info.get("defense_shares_pct"),
        }
    out: dict[str, Any] = {
        "global_palette": gp,
        "global_agency": ga,
        "by_peuple": by_p_compact,
        "compass_profiles": comp_compact,
        "most_constrained_assises": [
            {
                "assise_key": a.get("assise_key"),
                "viable_compasses": a.get("mean_viable_compasses"),
                "ending_steerable_pct": a.get("pct_ending_steerable"),
            }
            for a in (ag_block.get("most_constrained_assises") or [])[:3]
        ],
        "most_open_assises": [
            {
                "assise_key": a.get("assise_key"),
                "viable_compasses": a.get("mean_viable_compasses"),
                "ending_steerable_pct": a.get("pct_ending_steerable"),
            }
            for a in (ag_block.get("most_open_assises") or [])[:3]
        ],
    }
    if ag_block.get("by_variant"):
        out["by_variant"] = {
            vk: {
                "viable_compasses": (vv.get("agency") or {}).get("mean_viable_compasses"),
                "ending_steerable_pct": (vv.get("agency") or {}).get("pct_ending_steerable"),
                "viable_families_instant": (vv.get("palette") or {}).get("mean_viable_families"),
            }
            for vk, vv in (ag_block.get("by_variant") or {}).items()
        }
    return out


# ---------------------------------------------------------------------------
# Export de paires de parties jumelles remarquables (`human_trace_1.0`)
# ---------------------------------------------------------------------------


def extract_remarkable_agency_twins_jsonl(
    bookmarks: Sequence[dict[str, Any]],
    *,
    output_path: Path,
    campaign_name: str,
    max_pairs: int = 3,
) -> dict[str, Any]:
    """Rejoue et exporte en `human_trace_1.0` les paires jumelles (Témoin vs Boussole contrastée)."""
    records: list[HumanDecisionRecord] = []
    exported_games: list[dict[str, Any]] = []

    for idx_pair, bm in enumerate(list(bookmarks)[:max_pairs]):
        peuples = tuple(str(p) for p in bm["peuples"])
        tile_profiles = tuple((str(tp[0]), str(tp[1])) for tp in bm["tile_profiles"])
        cfg = GameConfig(
            n_players=len(peuples),
            mode=int(bm.get("mode", 4)),
            peuples=peuples,
            exp_seed=int(bm["exp_seed"]),
            rep_id=int(bm["rep_id"]),
            max_revision_passes=int(bm.get("k_max", 4)),
            tile_profiles=tile_profiles,
            profil_piste=str(bm.get("profil_piste", CANONICAL_PROFIL_PISTE)),
            rules_preset=str(bm.get("rules_preset", RULES_PRESET_V8_1)),
        )
        focal_seat = int(bm["focal_seat"])
        p_code = str(bm["peuple"])
        alt_cid = str(bm["contrast_compass_id"])

        for cid in (COMPASS_TEMOIN, alt_cid):
            st = GameState(cfg)
            gid = f"{campaign_name}__twin{idx_pair + 1}_{p_code}_{cid}"
            game_recs: list[HumanDecisionRecord] = []

            def _rec_cb(
                s_now: GameState,
                dec: DecisionRequest,
                ch: Any,
                _gid: str = gid,
                _cid: str = cid,
                _pcode: str = p_code,
                _grecs: list[HumanDecisionRecord] = game_recs,
            ) -> None:
                dtype = dec.decision_type
                if dtype not in (DEC_POSE_DEFENSEUR_1, DEC_POSE_DEFENSEUR_2):
                    return
                is_first = dtype == DEC_POSE_DEFENSEUR_1
                if is_first:
                    tgt = ch
                else:
                    if not isinstance(ch, tuple) or len(ch) < 2:
                        return
                    tgt = ch[1]
                if not isinstance(tgt, tuple) or not tgt or tgt[0] == "PASSER_IMPASSE":
                    return
                try:
                    rec = record_human_decision_from_state(
                        s_now,
                        dec.decideur,
                        tgt,
                        game_id=_gid,
                        decision_id=len(_grecs) + 1,
                        is_first_defender=is_first,
                        player_level=f"B2+{_cid}" if _cid != COMPASS_TEMOIN else "B2_TEMOIN",
                        notes=f"[jumelle:{_pcode}:{_cid}]",
                    )
                except ValueError:
                    return
                _grecs.append(rec)

            go = play_twin_game_with_focal_compass(
                st,
                focal_seat=focal_seat,
                compass_id=cid,
                on_decision=_rec_cb,
            )
            records.extend(game_recs)
            exported_games.append(
                {
                    "category": f"twin_{p_code}_{cid.lower()}",
                    "bot": f"B2+{cid}" if cid != COMPASS_TEMOIN else "B2_TEMOIN",
                    "variant_id": str(bm.get("variant_id", "BASE")),
                    "assise_key": str(bm.get("assise_key", "")),
                    "cause_fin": _ending_code_str(go.cause_fin),
                    "tour_fin": int(go.tour_fin),
                    "ratio_arbres": round(float(go.ratio_arbres), 4),
                    "n_decisions_exported": len(game_recs),
                }
            )

    write_human_traces_jsonl(output_path, records)
    return {
        "path": str(output_path),
        "n_games": len(exported_games),
        "n_decisions": len(records),
        "games": exported_games,
    }


# ---------------------------------------------------------------------------
# Rendu Markdown lisible pour `data/rapports/rapport_<nom>.md`
# ---------------------------------------------------------------------------


def _f(val: Any, suffix: str = "", digits: int = 2) -> str:
    if not isinstance(val, (int, float)) or math.isnan(float(val)):
        return "—"
    return f"{float(val):.{digits}f}{suffix}"


def render_strategic_agency_markdown_sections(digest: dict[str, Any]) -> list[str]:
    """Construit la section Markdown dédiée à l'Agentivité & à la Palette Stratégique."""
    ag = digest.get("strategic_agency")
    if not isinstance(ag, dict) or not ag.get("global_agency"):
        return []

    gp = ag.get("global_palette") or {}
    ga = ag.get("global_agency") or {}
    ci_v = ga.get("ci95_half_viable_compasses")
    ci_s = ga.get("ci95_half_ending_steerable_pct")
    ci_l = ga.get("ci95_half_skill_leverage_pts")

    lines: list[str] = [
        "## Étude d'Agentivité & de Palette Stratégique par Joueur",
        "",
        "### A. Synthèse globale (Palette dans l'instant & Pouvoir d'orientation sur parties jumelles)",
        "",
        f"- **Grappes de sièges évaluées** : `{ga.get('n_seat_clusters', 0)}` sur `{ga.get('n_assises_evaluated', 0)}` assises (`{ga.get('n_twin_games_simulated', 0)}` parties jumelles simulées à dés et partenaires constants).",
        f"- **Palette instantanée** : **{_f(gp.get('mean_viable_families'))}** familles d'intention crédibles par décision | Dilemmes riches (`≥ 2` familles viables) : **{_f(gp.get('pct_rich_dilemma'), ' %', 1)}** | Moments sur rail unique : **{_f(gp.get('pct_forced_rail'), ' %', 1)}** | Choix cosmétiques : **{_f(gp.get('pct_cosmetic_choices'), ' %', 1)}**.",
        f"- **Diversité des moteurs viables (sur 7 boussoles)** : **{_f(ga.get('mean_viable_compasses'))}** orientations viables (`±{_f(ci_v)}` IC95) | Sièges multi-moteurs (`≥ 3` voies) : **{_f(ga.get('pct_multi_motor_ge3'), ' %', 1)}** | Sièges monorail (`1` voie) : **{_f(ga.get('pct_single_rail_eq1'), ' %', 1)}** | Renouvellement des tuiles (Jaccard) : **{_f(ga.get('mean_motor_tile_jaccard_pct'), ' %', 1)}**.",
        f"- **Pouvoir d'orientation des fins & défenses** : Bascule de fin à dés identiques sur **{_f(ga.get('pct_ending_steerable'), ' %', 1)}** des donnes (`±{_f(ci_s)} pts` IC95 ; vers Sommeil : **{_f(ga.get('pct_steerable_to_sommeil'), ' %', 1)}**, vers Éveil : **{_f(ga.get('pct_steerable_to_eveil'), ' %', 1)}**) | Amplitude de bascule des canaux défensifs : **{_f(ga.get('mean_defense_swing_tvd_pct'), ' pts', 1)}**.",
        f"- **Influence individuelle sur le score final** : Levier compétence vs passif = **+{_f(ga.get('mean_skill_leverage_pts'), ' pts', 2)}** (`±{_f(ci_l)} pts` IC95) | Écart entre 1re et 2e meilleure orientation = **{_f(ga.get('mean_top2_compass_gap_pts'), ' pts', 2)}**.",
        "",
    ]

    # Tableau par étape du tour
    by_step = ag.get("palette_by_step") or {}
    if by_step:
        lines.extend(
            [
                "### B. Largeur de la palette de choix par Étape du tour",
                "",
                "| Étape du tour | Décisions | Options légales | Familles distinctes | Familles crédibles | Dilemmes riches (`≥ 2`) | Rail unique |",
                "|---|---:|---:|---:|---:|---:|---:|",
            ]
        )
        for sk in STEP_BUCKET_ORDER:
            if sk not in by_step:
                continue
            sb = by_step[sk]
            if int(sb.get("n_decisions", 0)) <= 0:
                continue
            lines.append(
                f"| {sb.get('label_fr', sk)} | {sb['n_decisions']} | {_f(sb.get('mean_legal_options'))} | "
                f"{_f(sb.get('mean_distinct_families'))} | **{_f(sb.get('mean_viable_families'))}** | "
                f"{_f(sb.get('pct_rich_dilemma'), ' %', 1)} | {_f(sb.get('pct_forced_rail'), ' %', 1)} |"
            )
        lines.append("")

    # Tableau par Peuple
    by_p = ag.get("by_peuple") or {}
    if by_p:
        lines.extend(
            [
                "### C. Agentivité et liberté stratégique par Peuple",
                "",
                "| Peuple | Grappes | Familles crédibles (instant) | Boussoles viables (`/7`) | Monorail (`1` voie) | Jaccard moteurs | Bascule défenses | Bascule de fin | Levier score |",
                "|---|---:|---:|---:|---:|---:|---:|---:|---:|",
            ]
        )
        for p_code in PEUPLES_ORDER:
            if p_code not in by_p:
                continue
            pi = by_p[p_code]
            pal_p = pi.get("palette") or {}
            lines.append(
                f"| **{pi.get('label_fr', p_code)}** (`{p_code}`) | {pi.get('n_seat_clusters', 0)} | "
                f"{_f(pal_p.get('mean_viable_families'))} | **{_f(pi.get('mean_viable_compasses'))}** | "
                f"{_f(pi.get('pct_single_rail_eq1'), ' %', 1)} | {_f(pi.get('mean_motor_tile_jaccard_pct'), ' %', 1)} | "
                f"{_f(pi.get('mean_defense_swing_tvd_pct'), ' pts', 1)} | {_f(pi.get('pct_ending_steerable'), ' %', 1)} | "
                f"+{_f(pi.get('mean_skill_leverage_pts'), ' pts', 2)} |"
            )
        lines.append("")

    # Matrice d'empreinte des 7 boussoles (+ référence passive)
    c_profs = ag.get("compass_profiles") or {}
    if c_profs:
        lines.extend(
            [
                "### D. Matrice d'empreinte des Boussoles Stratégiques (parties jumelles à dés fixés)",
                "",
                "| Orientation du joueur étudié | Survie | Taux viable | Fin Tour 8 | Sommeil | Éveil | Parade | Pièges | Sabotage | Rêves | Repousse | Insectes | Tuiles `G/R/N` |",
                "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|",
            ]
        )
        for cid, ci in c_profs.items():
            ds = ci.get("defense_shares_pct") or {}
            bt = ci.get("mean_built_tiles") or {}
            viab_str = "—" if cid == PASSIVE_COMPASS_ID else _f(ci.get("pct_viable"), " %", 1)
            lines.append(
                f"| {ci.get('label_fr', cid)} | **{_f(ci.get('pct_arbres'), ' %', 1)}** | {viab_str} | "
                f"{_f(ci.get('pct_tour_8'), ' %', 1)} | {_f(ci.get('pct_sommeil'), ' %', 1)} | {_f(ci.get('pct_eveil'), ' %', 1)} | "
                f"{_f(ds.get('parade'), ' %', 1)} | {_f(ds.get('piege'), ' %', 1)} | {_f(ds.get('sabotage'), ' %', 1)} | "
                f"{_f(ds.get('reve'), ' %', 1)} | {_f(ds.get('repousse'), ' %', 1)} | {_f(ds.get('insectes'), ' %', 1)} | "
                f"{_f(bt.get('G'), '', 1)}/{_f(bt.get('R'), '', 1)}/{_f(bt.get('M'), '', 1)} |"
            )
        lines.append("")

    # Comparatif inter-variantes éventuel
    by_var = ag.get("by_variant") or {}
    if len(by_var) > 1:
        lines.extend(
            [
                "### E. Comparaison d'ouverture stratégique entre variantes",
                "",
                "| Variante | Familles crédibles (instant) | Rail unique | Boussoles viables (`/7`) | Jaccard moteurs | Bascule de fin | Levier score |",
                "|---|---:|---:|---:|---:|---:|---:|",
            ]
        )
        for vk, vv in by_var.items():
            va = vv.get("agency") or {}
            vp = vv.get("palette") or {}
            lines.append(
                f"| `{vk}` | {_f(vp.get('mean_viable_families'))} | {_f(vp.get('pct_forced_rail'), ' %', 1)} | "
                f"**{_f(va.get('mean_viable_compasses'))}** | {_f(va.get('mean_motor_tile_jaccard_pct'), ' %', 1)} | "
                f"{_f(va.get('pct_ending_steerable'), ' %', 1)} | +{_f(va.get('mean_skill_leverage_pts'), ' pts', 2)} |"
            )
        lines.append("")

    return lines
