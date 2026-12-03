"""État de jeu déterministe scellé sur bytearray(384) et vue isolée PlayerObservation (v7.0)."""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass
from typing import Any, ClassVar, NamedTuple

from engine.rng import SRC_MACHINE_SHUFFLE, rand_below, rand_u64

__all__ = (
    "ABATTEUSE_INIT_PARCEL",
    "ANIMAUX_SAUVAGES",
    "BONUS_DICE_ENTITY_ID",
    "BONUS_DRAW_1D6",
    "BONUS_DRAW_MAX_2D6",
    "BONUS_DRAW_MODES",
    "BONUS_DRAW_NONE",
    "BONUS_SEAT",
    "BUF_CAPACITY",
    "BULLDOZER_INIT_PARCEL",
    "CANONICAL_ARBRES_PAR_RAYON",
    "CANONICAL_DOTATION",
    "CANONICAL_PROFIL_PISTE",
    "CANONICAL_P_MAX",
    "CANONICAL_REGLETTE_PROFILE",
    "CARD_ECAILLE",
    "CARD_NONE",
    "CARD_PATRON",
    "CARD_SABOTAGE",
    "CHAMAN_CHANT",
    "CHAMAN_NONE",
    "CHAMAN_TAMBOUR",
    "CHARGE_MODES",
    "CHARGE_MODE_SYSTEMATIC",
    "CHARGE_MODE_SYSTEMATIC_PURE_ENGRAVED",
    "CHARGE_MODE_V7_0",
    "DECK_SLOTS_CAPACITY",
    "DEPOT_CAP",
    "DUEL_DEFI",
    "DUEL_NONE",
    "DUEL_TERRITOIRE_TENU",
    "EARLY_CLOSURE_EVEIL",
    "EARLY_CLOSURE_NONE",
    "EARLY_CLOSURE_SOMMEIL",
    "EARLY_END_MODES",
    "EARLY_END_V7_0",
    "EARLY_END_V7_3",
    "EARLY_END_V7_4_INTEGRAL",
    "EARLY_END_V7_4_UNIFIED",
    "FACE_DEFINITIF",
    "FACE_REFLEXION",
    "FACE_VIDE",
    "FAMILLE_CROISSANCE",
    "FAMILLE_GARDIEN",
    "FAMILLE_REVE",
    "GARDIEN_ALLOWED_ICONS",
    "GUARDIAN_ICONS_ORDER",
    "LISIERE_ABSENT",
    "LISIERE_CONSTRUCTED",
    "LISIERE_ROOTED",
    "LISIERE_UNCONSTRUCTED",
    "MACHINE_ABATTEUSE",
    "MACHINE_BULLDOZER",
    "MACHINE_STATUS_NORMAL",
    "MACHINE_STATUS_RATISSAGE",
    "MACHINE_STATUS_RETIRED",
    "MATRICE_PAIRES",
    "MAX_ECAILLES",
    "MAX_N",
    "MAX_P",
    "MAX_SABOTAGES_FINIS",
    "MIN_FREE_RESERVE_BYTES",
    "PATRON_CASE_GENERAL",
    "PATRON_CASE_NONE",
    "PATRON_CASE_TARGETED",
    "PATRON_EXTRA_SEAT",
    "PEUPLES_ONIRIQUES",
    "PEUPLES_ORDER",
    "PEUPLE_DRAW_PRIORITY",
    "PEUPLE_TO_ID",
    "PFLAG_AUTO_PARADE_ONCE",
    "PFLAG_MATAMATA_MARK",
    "PFLAG_SANCTUAIRE_SOUCHE",
    "PIEGE_ACTIF",
    "PIEGE_AUCUN",
    "PROFIL_A_V7",
    "PROFIL_B_MEDIAN",
    "PROFIL_C_V65",
    "PROFIL_PISTE_P4_1233",
    "PROFIL_PISTE_P5_12223",
    "PROFIL_PISTE_P5_12233",
    "PROFIL_PISTE_SPECS",
    "RATISSAGE_TACTIQUE_SPEC",
    "REGLETTE_PROFILES",
    "REPOUSSE_MODES",
    "REPOUSSE_MODE_FREE_6_1",
    "REPOUSSE_MODE_PAID_2DEF",
    "RULES_PRESETS",
    "RULES_PRESET_NONE",
    "RULES_PRESET_V7_3",
    "RULES_PRESET_V7_4",
    "RULES_PRESET_V7_4_INTEGRAL",
    "RULES_PRESET_V7_4_UNIFIED",
    "SOMMEIL_CLOSING_ASAP",
    "SOMMEIL_CLOSING_MAX_TREES",
    "SOMMEIL_CLOSING_POLICIES",
    "STATE_BUF_SIZE",
    "STEP_1_2_DEAL",
    "STEP_1_3_DICE",
    "STEP_2_1_DEF1",
    "STEP_2_2_DEF2",
    "STEP_3_1_CONSTRUCT",
    "STEP_3_2_REVEAL",
    "STEP_4_2_NIDS",
    "STEP_5_1_TACTIQUES",
    "STEP_5_2_RATISSAGE",
    "STEP_5_3_END_CHECK",
    "STEP_6_1_ENRACINEMENT",
    "STEP_6_2_EVOLUTION",
    "STEP_6_3_END_TURN",
    "STEP_GAME_OVER",
    "SYNERGY_META",
    "TACTIQUES_SPEC",
    "TILE_REPOUSSE_SPEC",
    "TILE_R_BASE",
    "TRACK_LEN",
    "TRIG_ALERTE",
    "TRIG_INSECTE",
    "TRIG_PARADE",
    "TRIG_PIEGEAGE",
    "TRIG_REVE",
    "TRIG_SABOTAGE",
    "VIGIE_KIND_RANK",
    "VIGIE_KIND_RAY",
    "GameConfig",
    "GameState",
    "GardienSlotObs",
    "HandObs",
    "LisiereTileObs",
    "MachineObs",
    "ParcelObs",
    "PlayerObservation",
    "TactiqueSlotObs",
    "TactiqueSpec",
    "code_to_tile_id",
    "get_layout_report",
    "ignores_blue_in_charge_mode",
    "is_act2_tour",
    "is_eveil_rooted_mode",
    "is_reve_code",
    "is_systematic_charge_mode",
    "is_tactique_charge",
    "is_tactique_code",
    "is_v7_4_early_end_mode",
    "machine_card_code",
    "machine_threat_key_3_2",
    "resolve_reve_rank_cancellations",
    "slot_id_to_once_index",
    "tactique_mode_for_rank",
    "tile_id_to_code",
    "unpack_machine_card",
)

STATE_BUF_SIZE: int = 384  # 6 cache lines de 64 octets
BUF_CAPACITY: int = STATE_BUF_SIZE
MIN_FREE_RESERVE_BYTES: int = 32
MAX_N: int = 6
MAX_P: int = 5  # Stride fixe du buffer 384B (préserve l'indexation r * MAX_P + (p - 1))
NUM_PARCELS: int = MAX_N * MAX_P  # 30
NUM_SYNERGY_SLOTS: int = 2 * MAX_N  # 12
NUM_MACHINES: int = 2 * MAX_N  # 12
NUM_NIDS: int = 5  # M1..M5
TRACK_LEN: int = 6
DECK_SLOTS_CAPACITY: int = 64  # 32 octets * 2 nibbles

# Châssis canonique par défaut v7.0 (P5_12233 : 11×N) & variantes d'exploration v7.1/v7.2
PROFIL_PISTE_P5_12233: str = "P5_12233"
PROFIL_PISTE_P5_12223: str = "P5_12223"
PROFIL_PISTE_P4_1233: str = "P4_1233"
PROFIL_PISTE_SPECS: dict[str, tuple[int, ...]] = {
    PROFIL_PISTE_P5_12233: (1, 2, 2, 3, 3),
    PROFIL_PISTE_P5_12223: (1, 2, 2, 2, 3),
    PROFIL_PISTE_P4_1233: (1, 2, 3, 3),
}
CANONICAL_PROFIL_PISTE: str = PROFIL_PISTE_P5_12233
CANONICAL_P_MAX: int = 5
CANONICAL_DOTATION: tuple[int, ...] = (1, 2, 2, 3, 3)
CANONICAL_ARBRES_PAR_RAYON: int = 11
BULLDOZER_INIT_PARCEL: int = 2
ABATTEUSE_INIT_PARCEL: int = 3

# Régimes optionnels de pioche d'attaque bonus par tour (v7.1/v7.2 Sandbox)
BONUS_DRAW_NONE: str = "NONE"
BONUS_DRAW_1D6: str = "1D6"
BONUS_DRAW_MAX_2D6: str = "MAX_2D6"
BONUS_DRAW_MODES: tuple[str, ...] = (
    BONUS_DRAW_NONE,
    BONUS_DRAW_1D6,
    BONUS_DRAW_MAX_2D6,
)
BONUS_SEAT: int = MAX_N  # Emplacement virtuel (indice 6) du jeton d'attaque bonus
BONUS_DICE_ENTITY_ID: int = MAX_N  # Entité RNG dédiée (préserve le CRN des sièges 0..5)
PATRON_EXTRA_SEAT: int = MAX_N + 1  # Emplacement virtuel (indice 7) du 2e engin extrait par Le Patron

# Régimes optionnels de rappel en Repousse (v7.2 Sandbox : gratuit au ménage 6.1 par défaut vs payant à 2 Défenseurs en 3.1)
REPOUSSE_MODE_FREE_6_1: str = "FREE_6_1"
REPOUSSE_MODE_PAID_2DEF: str = "PAID_2DEF"
REPOUSSE_MODES: tuple[str, ...] = (
    REPOUSSE_MODE_FREE_6_1,
    REPOUSSE_MODE_PAID_2DEF,
)

# Régimes optionnels de dynamique Rouge / Bleu en Mode Charge (v7.2 Sandbox)
CHARGE_MODE_V7_0: str = "CHARGE_V7_0"
CHARGE_MODE_SYSTEMATIC: str = "CHARGE_SYSTEMATIC"
CHARGE_MODE_SYSTEMATIC_PURE_ENGRAVED: str = "CHARGE_SYSTEMATIC_PURE_ENGRAVED"
CHARGE_MODES: tuple[str, ...] = (
    CHARGE_MODE_V7_0,
    CHARGE_MODE_SYSTEMATIC,
    CHARGE_MODE_SYSTEMATIC_PURE_ENGRAVED,
)

# Régimes de fins anticipées et préréglages complets (v7.3 : Sommeil piste 100 % ; v7.4 : Sommeil Repousse au rang 1)
EARLY_END_V7_0: str = "V7_0"
EARLY_END_V7_3: str = "V7_3"
EARLY_END_V7_4_INTEGRAL: str = "V7_4_INTEGRAL"
EARLY_END_V7_4_UNIFIED: str = "V7_4_UNIFIED"
EARLY_END_MODES: tuple[str, ...] = (
    EARLY_END_V7_0,
    EARLY_END_V7_3,
    EARLY_END_V7_4_INTEGRAL,
    EARLY_END_V7_4_UNIFIED,
)
RULES_PRESET_NONE: str = "NONE"
RULES_PRESET_V7_3: str = "V7_3"
RULES_PRESET_V7_4: str = "V7_4"
RULES_PRESET_V7_4_INTEGRAL: str = "V7_4_INTEGRAL"
RULES_PRESET_V7_4_UNIFIED: str = "V7_4_UNIFIED"
RULES_PRESETS: tuple[str, ...] = (
    RULES_PRESET_NONE,
    RULES_PRESET_V7_3,
    RULES_PRESET_V7_4,
    RULES_PRESET_V7_4_INTEGRAL,
    RULES_PRESET_V7_4_UNIFIED,
)

# Politique bot de clôture sur le dernier rappel de Rêve déclenchant Le Sommeil v7.4
SOMMEIL_CLOSING_ASAP: str = "ASAP"
SOMMEIL_CLOSING_MAX_TREES: str = "MAX_TREES"
SOMMEIL_CLOSING_POLICIES: tuple[str, ...] = (
    SOMMEIL_CLOSING_ASAP,
    SOMMEIL_CLOSING_MAX_TREES,
)

# Cas d'inspection du jeton spécial « Le Patron » (v7.3)
PATRON_CASE_NONE: int = 0
PATRON_CASE_TARGETED: int = 1
PATRON_CASE_GENERAL: int = 2

# Codes d'instantané d'horizon édité lors d'une poursuite artificielle jusqu'au Tour 8
EARLY_CLOSURE_NONE: int = 0
EARLY_CLOSURE_SOMMEIL: int = 1
EARLY_CLOSURE_EVEIL: int = 2

# Dotation finie Sabotages & Dépôt de Sabotage (INV-04)
MAX_SABOTAGES_FINIS: int = 4
DEPOT_CAP: int = 2
MAX_ECAILLES: int = 4

# Piste-horloge des Gardiens v7.0 : 6 icônes directes sans pari (Aube | Bataille, INV-10)
TRIG_SABOTAGE: int = 1
TRIG_REVE: int = 2
TRIG_INSECTE: int = 3
TRIG_PIEGEAGE: int = 4
TRIG_PARADE: int = 5
TRIG_ALERTE: int = 6
GUARDIAN_ICONS_ORDER: tuple[str, ...] = (
    "SABOTAGE",
    "REVE",
    "INSECTE",
    "PIEGEAGE",
    "PARADE",
    "ALERTE",
)

# Icônes d'accueil autorisées sur la Piste-horloge (11 fixes + 4 passerelles Aube | Bataille)
GARDIEN_ALLOWED_ICONS: dict[str, tuple[int, ...]] = {
    "G1": (TRIG_PARADE,),
    "G2": (TRIG_PIEGEAGE,),
    "G3": (TRIG_PIEGEAGE,),
    "G4": (TRIG_ALERTE,),
    "G5": (TRIG_SABOTAGE,),
    "G6": (TRIG_PARADE,),
    "G7": (TRIG_ALERTE,),
    "G8": (TRIG_REVE,),
    "G9": (TRIG_REVE, TRIG_PARADE),
    "G10": (TRIG_REVE, TRIG_ALERTE),
    "G11": (TRIG_SABOTAGE,),
    "G12": (TRIG_REVE,),
    "G13": (TRIG_INSECTE, TRIG_PIEGEAGE),
    "G14": (TRIG_INSECTE,),
    "G15": (TRIG_INSECTE, TRIG_PARADE),
}

# Versos Repousse sans texte des 30 tuiles : (motif, peuple_origine, peuple_voisin)
TILE_REPOUSSE_SPEC: dict[str, tuple[str, str, str]] = {
    "G1": ("[2]", "M", "R"),
    "G2": ("[1]", "R", "M"),
    "G3": ("[1+1]", "M", "O"),
    "G4": ("[1]", "O", "M"),
    "G5": ("[1+1]", "R", "O"),
    "G6": ("[1+1]", "O", "R"),
    "G7": ("[1]", "M", "H"),
    "G8": ("[1+1]", "M", "E"),
    "G9": ("[2]", "R", "H"),
    "G10": ("[1]", "R", "E"),
    "G11": ("[1+1]", "O", "H"),
    "G12": ("[1]", "O", "E"),
    "G13": ("[1]", "M", "I"),
    "G14": ("[1+1]", "R", "I"),
    "G15": ("[2]", "O", "I"),
    "R1": ("[1+1]", "H", "E"),
    "R2": ("[1]", "E", "H"),
    "R3": ("[2]", "H", "M"),
    "R4": ("[1]", "H", "R"),
    "R5": ("[1]", "H", "O"),
    "R6": ("[1+1]", "H", "I"),
    "R7": ("[1+1]", "E", "M"),
    "R8": ("[1+1]", "E", "R"),
    "R9": ("[2]", "E", "O"),
    "R10": ("[1]", "E", "I"),
    "M1": ("[1+1]", "I", "M"),
    "M2": ("[1]", "I", "R"),
    "M3": ("[1]", "I", "O"),
    "M4": ("[1+1]", "I", "H"),
    "M5": ("[2]", "I", "E"),
}

# Bitmasks transitoires par parcelle (conservés à 0 en v7.0 pour audit mem_debt == 0)
PFLAG_SANCTUAIRE_SOUCHE: int = 1 << 0
PFLAG_MATAMATA_MARK: int = 1 << 1
PFLAG_AUTO_PARADE_ONCE: int = 1 << 2

# Types de machines par rayon
MACHINE_ABATTEUSE: int = 0
MACHINE_BULLDOZER: int = 1

# Statuts machine (pion double face : Normal / Ratissage ; ou Retirée)
MACHINE_STATUS_NORMAL: int = 0
MACHINE_STATUS_RATISSAGE: int = 1
MACHINE_STATUS_RETIRED: int = 2

# États des pièges personnels sur parcelle Forêt (1 par rayon, SINGLE_STRIKE)
PIEGE_AUCUN: int = 0
PIEGE_ACTIF: int = 1

# Faces des Défenseurs en Étape 2
FACE_VIDE: int = 0
FACE_REFLEXION: int = 1
FACE_DEFINITIF: int = 2

# Accessoires 3 + 3 épurés v7.0 (H Tambour/Chant, M Duel, O Vigie sans polarité, E Altération, R 4 Écailles + Croc, I Essaim)
CHAMAN_NONE: int = 0
CHAMAN_TAMBOUR: int = 1
CHAMAN_CHANT: int = 2

DUEL_NONE: int = 0
DUEL_DEFI: int = 1
DUEL_TERRITOIRE_TENU: int = 2

VIGIE_KIND_RAY: int = 0
VIGIE_KIND_RANK: int = 1

# États des tuiles de Synergie en frontière
LISIERE_ABSENT: int = 0
LISIERE_UNCONSTRUCTED: int = 1
LISIERE_CONSTRUCTED: int = 2
LISIERE_ROOTED: int = 3

# Familles de tuiles de Synergie
FAMILLE_GARDIEN: str = "GARDIEN"
FAMILLE_REVE: str = "REVE"
FAMILLE_CROISSANCE: str = "CROISSANCE"

# Codes jetons du sac opaque (4 bits : 0..15 ; main masquée autrui encodée sur 0xFFFF)
CARD_NONE: int = 0
# 1..12 = machine (ray * 2 + m_type + 1)
CARD_SABOTAGE: int = 13
CARD_ECAILLE: int = 14
CARD_PATRON: int = 15  # Jeton unique « Le Patron » (v7.3 : dès le Tour 1, retourne au sac au Ménage)

# Codes tuiles sur la Réglette des Tactiques / Rêves
# 1..6 = T1..T6 ; 101..110 = R1..R10
TILE_R_BASE: int = 100

# Étapes et sous-étapes de la machine à états v7.0 (6 étapes : 0 Furtivité 4.1)
STEP_1_2_DEAL: int = 12
STEP_1_3_DICE: int = 13
STEP_2_1_DEF1: int = 21
STEP_2_2_DEF2: int = 22
STEP_3_1_CONSTRUCT: int = 31
STEP_3_2_REVEAL: int = 32
STEP_4_2_NIDS: int = 42
STEP_5_1_TACTIQUES: int = 51
STEP_5_2_RATISSAGE: int = 52
STEP_5_3_END_CHECK: int = 53
STEP_6_1_ENRACINEMENT: int = 61
STEP_6_2_EVOLUTION: int = 62
STEP_6_3_END_TURN: int = 63
STEP_GAME_OVER: int = 99

# Bits de FLAGS (octet d'état global)
_FLAG_PARAVENTS_OUVERTS: int = 1 << 0
_FLAG_STEP2_LOCKED: int = 1 << 1
_FLAG_REPOUSSE_APPLIED: int = 1 << 2
_FLAG_POST_EARLY_VICTORY: int = 1 << 3

# Peuples canoniques (0..5), Animaux Sauvages (M/R/O) et Peuples Oniriques (H/E)
PEUPLES_ORDER: tuple[str, ...] = ("M", "R", "O", "H", "E", "I")
ANIMAUX_SAUVAGES: frozenset[str] = frozenset(("M", "R", "O"))
PEUPLES_ONIRIQUES: frozenset[str] = frozenset(("H", "E"))
PEUPLE_TO_ID: dict[str, int] = {code: idx for idx, code in enumerate(PEUPLES_ORDER)}
# Ordre déterministe de départage en pénurie (INV-04 : M, R, H, E, I puis toujours O en dernier)
PEUPLE_DRAW_PRIORITY: dict[str, int] = {"M": 0, "R": 1, "H": 2, "E": 3, "I": 4, "O": 5}

# Matrice canonique des paires adjacentes
MATRICE_PAIRES: dict[str, tuple[str, str]] = {
    "M_R": ("G1", "G2"),
    "R_M": ("G2", "G1"),
    "M_O": ("G3", "G4"),
    "O_M": ("G4", "G3"),
    "R_O": ("G5", "G6"),
    "O_R": ("G6", "G5"),
    "M_H": ("G7", "R3"),
    "H_M": ("R3", "G7"),
    "M_E": ("G8", "R7"),
    "E_M": ("R7", "G8"),
    "R_H": ("G9", "R4"),
    "H_R": ("R4", "G9"),
    "R_E": ("G10", "R8"),
    "E_R": ("R8", "G10"),
    "O_H": ("G11", "R5"),
    "H_O": ("R5", "G11"),
    "O_E": ("G12", "R9"),
    "E_O": ("R9", "G12"),
    "M_I": ("G13", "M1"),
    "I_M": ("M1", "G13"),
    "R_I": ("G14", "M2"),
    "I_R": ("M2", "G14"),
    "O_I": ("G15", "M3"),
    "I_O": ("M3", "G15"),
    "H_E": ("R1", "R2"),
    "E_H": ("R2", "R1"),
    "H_I": ("R6", "M4"),
    "I_H": ("M4", "R6"),
    "E_I": ("R10", "M5"),
    "I_E": ("M5", "R10"),
}

# Métadonnées structurelles des 30 emplacements de Synergie : (famille, peuple_origine, num_interne)
SYNERGY_META: dict[str, tuple[str, str, int]] = {
    "G1": (FAMILLE_GARDIEN, "M", 1),
    "G2": (FAMILLE_GARDIEN, "R", 2),
    "G3": (FAMILLE_GARDIEN, "M", 3),
    "G4": (FAMILLE_GARDIEN, "O", 4),
    "G5": (FAMILLE_GARDIEN, "R", 5),
    "G6": (FAMILLE_GARDIEN, "O", 6),
    "G7": (FAMILLE_GARDIEN, "M", 7),
    "G8": (FAMILLE_GARDIEN, "M", 8),
    "G9": (FAMILLE_GARDIEN, "R", 9),
    "G10": (FAMILLE_GARDIEN, "R", 10),
    "G11": (FAMILLE_GARDIEN, "O", 11),
    "G12": (FAMILLE_GARDIEN, "O", 12),
    "G13": (FAMILLE_GARDIEN, "M", 13),
    "G14": (FAMILLE_GARDIEN, "R", 14),
    "G15": (FAMILLE_GARDIEN, "O", 15),
    "R1": (FAMILLE_REVE, "H", 1),
    "R2": (FAMILLE_REVE, "E", 2),
    "R3": (FAMILLE_REVE, "H", 3),
    "R4": (FAMILLE_REVE, "H", 4),
    "R5": (FAMILLE_REVE, "H", 5),
    "R6": (FAMILLE_REVE, "H", 6),
    "R7": (FAMILLE_REVE, "E", 7),
    "R8": (FAMILLE_REVE, "E", 8),
    "R9": (FAMILLE_REVE, "E", 9),
    "R10": (FAMILLE_REVE, "E", 10),
    "M1": (FAMILLE_CROISSANCE, "I", 1),
    "M2": (FAMILLE_CROISSANCE, "I", 2),
    "M3": (FAMILLE_CROISSANCE, "I", 3),
    "M4": (FAMILLE_CROISSANCE, "I", 4),
    "M5": (FAMILLE_CROISSANCE, "I", 5),
}


@dataclass(frozen=True, slots=True)
class TactiqueSpec:
    """Profil structurel immuable d'une case Tactique T1..T6."""

    code: int
    tile_id: str
    cibles: tuple[str, ...]
    avancee: int
    gain_rouge: int
    mod_seuil: int
    est_ratissage_profil: bool


# Les 3 profils de Réglette commutables v7.0 (comparatif A/B/C à graines appariées)
PROFIL_A_V7: str = "PROFIL_A_V7"
PROFIL_B_MEDIAN: str = "PROFIL_B_MEDIAN"
PROFIL_C_V65: str = "PROFIL_C_V65"
CANONICAL_REGLETTE_PROFILE: str = PROFIL_A_V7

REGLETTE_PROFILES: dict[str, dict[int, TactiqueSpec]] = {
    # Profil A (défaut v7.0) : 1/4 Sur place · 2/5 Derrière · 3/6 Devant (+ avancée)
    PROFIL_A_V7: {
        1: TactiqueSpec(1, "T1", ("SUR_PLACE",), 0, 0, 0, False),
        2: TactiqueSpec(2, "T2", ("DERRIERE",), 0, 0, 0, False),
        3: TactiqueSpec(3, "T3", ("DEVANT",), 1, 0, 0, False),
        4: TactiqueSpec(4, "T4", ("SUR_PLACE",), 0, 0, 0, False),
        5: TactiqueSpec(5, "T5", ("DERRIERE",), 0, 0, 0, False),
        6: TactiqueSpec(6, "T6", ("DEVANT",), 1, 0, 0, False),
    },
    # Profil B (médian) : 1/4 Sur place · 2/5 Devant (+ avancée) · 3/6 Derrière
    PROFIL_B_MEDIAN: {
        1: TactiqueSpec(1, "T1", ("SUR_PLACE",), 0, 0, 0, False),
        2: TactiqueSpec(2, "T2", ("DEVANT",), 1, 0, 0, False),
        3: TactiqueSpec(3, "T3", ("DERRIERE",), 0, 0, 0, False),
        4: TactiqueSpec(4, "T4", ("SUR_PLACE",), 0, 0, 0, False),
        5: TactiqueSpec(5, "T5", ("DEVANT",), 1, 0, 0, False),
        6: TactiqueSpec(6, "T6", ("DERRIERE",), 0, 0, 0, False),
    },
    # Profil C (historique v6.5) : 1/4 Devant (+ avancée) · 2/5 Sur place · 3/6 Derrière
    PROFIL_C_V65: {
        1: TactiqueSpec(1, "T1", ("DEVANT",), 1, 0, 0, False),
        2: TactiqueSpec(2, "T2", ("SUR_PLACE",), 0, 0, 0, False),
        3: TactiqueSpec(3, "T3", ("DERRIERE",), 0, 0, 0, False),
        4: TactiqueSpec(4, "T4", ("DEVANT",), 1, 0, 0, False),
        5: TactiqueSpec(5, "T5", ("SUR_PLACE",), 0, 0, 0, False),
        6: TactiqueSpec(6, "T6", ("DERRIERE",), 0, 0, 0, False),
    },
}

# Alias canonique par défaut (Profil A v7.0)
TACTIQUES_SPEC: dict[int, TactiqueSpec] = REGLETTE_PROFILES[CANONICAL_REGLETTE_PROFILE]

# Profil Ratissage : détaché de la réglette, en mode ASSAUT permanent (Sur place, mod_seuil=0)
RATISSAGE_TACTIQUE_SPEC: TactiqueSpec = TactiqueSpec(
    0, "RATISSAGE", ("SUR_PLACE",), 0, 0, 0, True
)


def is_act2_tour(tour: int) -> bool:
    """Retourne True à partir du Tour 5 (Acte 2, Face B de la bandelette d'Acte)."""
    return tour >= 5


def is_tactique_charge(rank_1_6: int, tour: int) -> bool:
    """Retourne True si la case `1..6` est en mode CHARGE au tour donné (bandelette d'Acte).

    - Acte 1 (Tours 1–4, Face A) : cases 1, 2, 3 = CHARGE ; cases 4, 5, 6 = ASSAUT.
    - Acte 2 (Tours 5–8, Face B) : cases 1, 2, 3 = ASSAUT ; cases 4, 5, 6 = CHARGE.
    """
    if not (1 <= rank_1_6 <= TRACK_LEN):
        return False
    if tour >= 5:
        return rank_1_6 >= 4
    return rank_1_6 <= 3


def tactique_mode_for_rank(rank_1_6: int, tour: int) -> str:
    """Retourne 'CHARGE' ou 'ASSAUT' pour la case `1..6` au tour donné."""
    return "CHARGE" if is_tactique_charge(rank_1_6, tour) else "ASSAUT"


def is_systematic_charge_mode(charge_mode: str) -> bool:
    """Vrai si toute frappe réelle en Mode Charge octroie +1 Rouge même parée ou piégée (v7.2)."""
    return charge_mode in (CHARGE_MODE_SYSTEMATIC, CHARGE_MODE_SYSTEMATIC_PURE_ENGRAVED)


def ignores_blue_in_charge_mode(charge_mode: str) -> bool:
    """Vrai si les jetons Bleus sont ignorés en Mode Charge (Seuil = chiffre gravé pur, v7.2)."""
    return charge_mode == CHARGE_MODE_SYSTEMATIC_PURE_ENGRAVED


def is_v7_4_early_end_mode(early_end_mode: str) -> bool:
    """Vrai si le régime de Sommeil v7.4 (inhalation en Repousse au rang 1) est actif."""
    return early_end_mode in (EARLY_END_V7_4_INTEGRAL, EARLY_END_V7_4_UNIFIED)


def is_eveil_rooted_mode(early_end_mode: str) -> bool:
    """Vrai si l'Éveil de la Forêt compte les Gardiens en Repousse (`v7.3` et `v7.4`)."""
    return early_end_mode in (EARLY_END_V7_3, EARLY_END_V7_4_INTEGRAL, EARLY_END_V7_4_UNIFIED)


_GARDIEN_STR_TABLE: tuple[str | None, ...] = (None, *[f"G{i}" for i in range(1, 16)])
_TACTIQUE_STR_TABLE: dict[int, str] = {
    **{i: f"T{i}" for i in range(1, 7)},
    **{TILE_R_BASE + i: f"R{i}" for i in range(1, 11)},
}


def is_tactique_code(code: int) -> bool:
    return 1 <= code <= 6


def is_reve_code(code: int) -> bool:
    return TILE_R_BASE + 1 <= code <= TILE_R_BASE + 10


def code_to_tile_id(code: int) -> str:
    found = _TACTIQUE_STR_TABLE.get(code)
    if found is not None:
        return found
    raise ValueError(f"Code piste inconnu : {code}")


def tile_id_to_code(tile_id: str) -> int:
    if tile_id.startswith("T") and len(tile_id) == 2:
        val = int(tile_id[1])
        assert 1 <= val <= 6
        return val
    if tile_id.startswith("R"):
        val = int(tile_id[1:])
        assert 1 <= val <= 10
        return TILE_R_BASE + val
    raise ValueError(f"Identifiant piste invalide : {tile_id}")


def machine_card_code(ray: int, m_type: int) -> int:
    assert 0 <= ray < MAX_N
    assert m_type in (MACHINE_ABATTEUSE, MACHINE_BULLDOZER)
    return ray * 2 + m_type + 1


def unpack_machine_card(card_code: int) -> tuple[int, int]:
    assert 1 <= card_code <= NUM_MACHINES
    idx = card_code - 1
    return idx // 2, idx % 2


def machine_threat_key_3_2(
    seat: int, pos: int, status: int, eff_red: int
) -> tuple[int, int, int, int, int]:
    """Clé canonique partagée (moteur & bots) de priorité décroissante de menace sur un Rêve en 3.2."""
    active = 1 if (status != MACHINE_STATUS_RETIRED and pos > 0) else 0
    is_rat = 1 if status == MACHINE_STATUS_RATISSAGE else 0
    red = eff_red if active else 0
    return (active, is_rat, red, pos, -seat)


def resolve_reve_rank_cancellations(
    entries: Sequence[tuple[int, int, int, int]],
    n_defenders: int,
) -> frozenset[int]:
    """Résout quels sièges sont annulés par `n_defenders` sur un rang portant un Rêve."""
    if n_defenders <= 0 or not entries:
        return frozenset()
    if n_defenders >= len(entries):
        return frozenset(e[0] for e in entries)
    ranked = sorted(
        entries,
        key=lambda e: machine_threat_key_3_2(e[0], e[1], e[2], e[3]),
        reverse=True,
    )
    return frozenset(e[0] for e in ranked[:n_defenders])


def slot_id_to_once_index(slot_id: str) -> int:
    """Convertit un identifiant d'emplacement (G1..G15, R1..R10, M1..M5, Bug) en index 0..63."""
    if slot_id == "SLOT_BUG_CERVEAU":
        return 30
    meta = SYNERGY_META.get(slot_id)
    if meta is None:
        raise ValueError(f"Emplacement inconnu pour verrou once-per-turn : {slot_id}")
    fam, _, num = meta
    if fam == FAMILLE_GARDIEN:
        return num - 1  # 0..14
    if fam == FAMILLE_REVE:
        return 15 + (num - 1)  # 15..24
    return 25 + (num - 1)  # 25..29


class _Layout:
    """Allocateur séquentiel sans magic numbers sur bytearray(384)."""

    _cursor: ClassVar[int] = 0
    _blocks: ClassVar[list[tuple[str, int, int]]] = []

    @classmethod
    def alloc(cls, size: int, name: str = "") -> int:
        assert size > 0
        offset = cls._cursor
        cls._cursor += size
        cls._blocks.append((name, offset, size))
        return offset


class _Mem:
    """Table complète des offsets alloués séquentiellement via _Layout.alloc() (v7.0)."""

    # 1. En-tête global (5 octets)
    TOUR: int = _Layout.alloc(1, "TOUR")
    STEP: int = _Layout.alloc(1, "STEP")
    # Octet conservé à 0 en v7.0 (retrait du Coordonnateur, INV-04 / INV-18)
    COORDONNATEUR: int = _Layout.alloc(1, "COORDONNATEUR")
    FLAGS: int = _Layout.alloc(1, "FLAGS")
    # bits 0..5 = icônes 1..6 (SABOTAGE, REVE, INSECTE, PIEGEAGE, PARADE, ALERTE)
    TRIGGERS_LIT: int = _Layout.alloc(1, "TRIGGERS_LIT")

    # 2. Parcelles Forêt : MAX_N=6 * MAX_P=5 = 30 parcelles (88 octets)
    FORET_ARBRES_SOUCHES: int = _Layout.alloc(NUM_PARCELS, "FORET_ARBRES_SOUCHES")
    FORET_INSECTES: int = _Layout.alloc(NUM_PARCELS, "FORET_INSECTES")
    FORET_PIEGES: int = _Layout.alloc((NUM_PARCELS + 3) // 4, "FORET_PIEGES")  # 8 octets
    FORET_DEFENSEURS: int = _Layout.alloc((NUM_PARCELS + 1) // 2, "FORET_DEFENSEURS")  # 15 octets
    NIDS_STATE: int = _Layout.alloc(NUM_NIDS, "NIDS_STATE")  # 5 octets M1..M5

    # 3. Dépôt de Sabotage persistant (1 octet : lo4=stock Sabotage 0..4, hi4=Insectes G13 0..2)
    DEPOT_STATE: int = _Layout.alloc(1, "DEPOT_STATE")

    # 4. Suivi des pions Défenseurs des joueurs : 6 sièges * 2 pions (13 octets)
    PLAYER_DEF_LOC: int = _Layout.alloc(MAX_N * 2, "PLAYER_DEF_LOC")
    PLAYER_DEF2_DEF_MASK: int = _Layout.alloc(1, "PLAYER_DEF2_DEF_MASK")

    # 5. Tuiles de Synergie en frontière : 2N = 12 emplacements (6 octets, 4 bits/tuile)
    LISIERE_TILES: int = _Layout.alloc(NUM_SYNERGY_SLOTS // 2, "LISIERE_TILES")

    # 6. Pistes globales 1..6 (18 octets — zéro Insecte sur Piste-horloge, INV-17)
    # GARDIENS_PISTE : lo4 = g_num (0..15), bit 4 (0x10) = incliné à 90° (0=droit, 1=incliné)
    GARDIENS_PISTE: int = _Layout.alloc(TRACK_LEN, "GARDIENS_PISTE")
    TACTIQUES_PISTE_ID: int = _Layout.alloc(TRACK_LEN, "TACTIQUES_PISTE_ID")
    PISTE_BUGS: int = _Layout.alloc(TRACK_LEN, "PISTE_BUGS")

    # 7. Machines : 6 rayons * 2 types = 12 machines (24 octets)
    MACHINE_POS_STATUS: int = _Layout.alloc(NUM_MACHINES, "MACHINE_POS_STATUS")
    MACHINE_ROUGES_BLEUS: int = _Layout.alloc(NUM_MACHINES, "MACHINE_ROUGES_BLEUS")

    # 8. Sac opaque (64 slots), Sabotages finis & mains secrètes sous paravent + slots virtuels (53 octets)
    DECK_LEN: int = _Layout.alloc(1, "DECK_LEN")
    DECK_CURSOR: int = _Layout.alloc(1, "DECK_CURSOR")
    SABOTAGE_DECK_COUNT: int = _Layout.alloc(1, "SABOTAGE_DECK_COUNT")
    SABOTAGE_PENDING_COUNT: int = _Layout.alloc(1, "SABOTAGE_PENDING_COUNT")
    RESHUFFLE_COUNT: int = _Layout.alloc(1, "RESHUFFLE_COUNT")
    DECK_CARDS: int = _Layout.alloc(DECK_SLOTS_CAPACITY // 2, "DECK_CARDS")  # 32 octets
    # 16 octets : sièges 0..5 + BONUS_SEAT (6) + PATRON_EXTRA_SEAT (7)
    PLAYER_HANDS: int = _Layout.alloc((MAX_N + 2) * 2, "PLAYER_HANDS")

    # 9. Accessoires 3 + 3 épurés persistants, Versos Repousse & Instantané double horizon (23 octets)
    ECAILLE_COUNTS: int = _Layout.alloc(1, "ECAILLE_COUNTS")  # lo4 = deck, hi4 = pending (max 4)
    CROC_LOC: int = _Layout.alloc(1, "CROC_LOC")  # 0 = réserve R, 1..30 = parcel_idx + 1
    MACHINE_ALTERATION_MASK: int = _Layout.alloc(2, "MACHINE_ALTERATION_MASK")  # 12 bits
    DUEL_STATE: int = _Layout.alloc(1, "DUEL_STATE")  # bits 0..4 = loc, 5..6 = status (0/1/2)
    # Vigie sans polarité persistante : bit 0 = active, bit 1 = kind (0=RAY, 1=RANK), bits 2..4 = idx (0..5), bit 5 = locked
    VIGIE_STATE: int = _Layout.alloc(1, "VIGIE_STATE")
    ROOTED_TILES: int = _Layout.alloc(NUM_SYNERGY_SLOTS, "ROOTED_TILES")  # 12 octets (0=non, 1=Repousse)
    EARLY_CLOSURE_TOUR: int = _Layout.alloc(1, "EARLY_CLOSURE_TOUR")
    EARLY_CLOSURE_CAUSE: int = _Layout.alloc(1, "EARLY_CLOSURE_CAUSE")
    EARLY_CLOSURE_ARBRES: int = _Layout.alloc(1, "EARLY_CLOSURE_ARBRES")
    EARLY_CLOSURE_COMM4_ARBRES: int = _Layout.alloc(1, "EARLY_CLOSURE_COMM4_ARBRES")
    EARLY_CLOSURE_REPOUSSE: int = _Layout.alloc(1, "EARLY_CLOSURE_REPOUSSE")

    # 10. Plage dédiée d'états transitoires de tour, RAZ systématique en 6.2 (97 octets)
    TRANSIENT_START: int = _Layout._cursor
    TRANS_MACHINE_STATS: int = _Layout.alloc(NUM_MACHINES // 2, "TRANS_MACHINE_STATS")  # 6 octets
    TRANS_MACHINE_SEUIL_MOD: int = _Layout.alloc(NUM_MACHINES // 2, "TRANS_MACHINE_SEUIL_MOD")  # 6 octets
    TRANS_REVE_OPENED_MASK: int = _Layout.alloc(2, "TRANS_REVE_OPENED_MASK")  # 2 octets
    TRANS_STEP2_STATE: int = _Layout.alloc(1, "TRANS_STEP2_STATE")
    TRANS_GLOBAL_SEUIL_MOD: int = _Layout.alloc(1, "TRANS_GLOBAL_SEUIL_MOD")
    TRANS_PARCEL_SEUIL_MOD: int = _Layout.alloc(NUM_PARCELS, "TRANS_PARCEL_SEUIL_MOD")  # 30 octets
    TRANS_PARCEL_FLAGS: int = _Layout.alloc(NUM_PARCELS, "TRANS_PARCEL_FLAGS")  # 30 octets
    TRANS_ONCE_PER_TURN: int = _Layout.alloc(8, "TRANS_ONCE_PER_TURN")  # 8 octets
    TRANS_GARDIEN_OPENED_MASK: int = _Layout.alloc(1, "TRANS_GARDIEN_OPENED_MASK")  # bits 0..5
    TRANS_BUG_DEVIATED_MASK: int = _Layout.alloc(1, "TRANS_BUG_DEVIATED_MASK")  # bits 0..7
    TRANS_HUMAIN_CHAMAN: int = _Layout.alloc(1, "TRANS_HUMAIN_CHAMAN")  # lo2=def0, bits 2..3=def1
    # bit 0 = oiseau_chose_d2 (masqué si paravents fermés != O) ; bit 1 = tour_marker_tilted (Éveil)
    TRANS_V7_FLAGS: int = _Layout.alloc(1, "TRANS_V7_FLAGS")
    TRANS_ALTERED_SEATS_MASK: int = _Layout.alloc(1, "TRANS_ALTERED_SEATS_MASK")  # bits 0..7
    TRANS_MACHINE_ETOUFFEE_MASK: int = _Layout.alloc(2, "TRANS_MACHINE_ETOUFFEE_MASK")  # 12 bits
    TRANS_DEF_COUCHE_MASK: int = _Layout.alloc(2, "TRANS_DEF_COUCHE_MASK")  # 12 bits (seat*2 + def_idx)
    TRANS_DEPOT_LAST_PLACER: int = _Layout.alloc(1, "TRANS_DEPOT_LAST_PLACER")  # 0=none, else 1+seat*2+def_idx
    TRANS_CANCELLED_SEATS_MASK: int = _Layout.alloc(1, "TRANS_CANCELLED_SEATS_MASK")  # bits 0..7
    # bits 0..5 = rayons sous inspection du Patron ; bit 6 = Cas A (Visite ciblée) ; bit 7 = Cas B (Inspection générale)
    TRANS_PATRON_INSPECTED_RAYS: int = _Layout.alloc(1, "TRANS_PATRON_INSPECTED_RAYS")
    # bits 0..2 = seat_p + 1 (0 si aucun) ; bits 3..4 = extracted_count (0..2) ; bit 5 = has_min_discarded_die
    TRANS_PATRON_DRAWER_INFO: int = _Layout.alloc(1, "TRANS_PATRON_DRAWER_INFO")
    TRANSIENT_END: int = _Layout._cursor

    USED_BYTES: int = _Layout._cursor


assert _Layout._cursor <= STATE_BUF_SIZE - MIN_FREE_RESERVE_BYTES, (
    f"Réserve libre insuffisante : {_Layout._cursor} octets utilisés sur {STATE_BUF_SIZE} "
    f"(réserve < {MIN_FREE_RESERVE_BYTES})"
)


def get_layout_report() -> dict[str, Any]:
    """Retourne le bilan détaillé d'allocation mémoire sur les 384 octets (6 cache lines)."""
    return {
        "capacity_bytes": STATE_BUF_SIZE,
        "used_bytes": _Mem.USED_BYTES,
        "free_bytes": STATE_BUF_SIZE - _Mem.USED_BYTES,
        "transient_range": (_Mem.TRANSIENT_START, _Mem.TRANSIENT_END),
        "blocks": list(_Layout._blocks),
    }


@dataclass(frozen=True, slots=True)
class GameConfig:
    """Configuration immuable d'une partie (socle canonique v7.0 P5_12233 & extensions v7.1..v7.3, Mode 1..4)."""

    n_players: int = 4
    mode: int = 2
    peuples: tuple[str, ...] = ()
    exp_seed: int = 42
    rep_id: int = 0
    coordonnateur_initial: int = 0
    max_revision_passes: int = 4

    # Sélections de profils optionnelles Mode 3/4 : ((slot_id, profile_key), ...)
    tile_profiles: tuple[tuple[str, str], ...] = ()

    # Drapeau optionnel de comparaison (socle symétrique pur sans 3+3 ni Repousse)
    symmetric_core_only: bool = False

    # Profil de rayon : P5_12233 par défaut v7.0 (1-2-2-3-3, 11×N) ou P4_1233 (1-2-3-3, 9×N)
    profil_piste: str = CANONICAL_PROFIL_PISTE

    # Profil de Réglette commutable v7.0 : PROFIL_A_V7 (défaut), PROFIL_B_MEDIAN ou PROFIL_C_V65
    reglette_profile: str = CANONICAL_REGLETTE_PROFILE

    # Extensions optionnelles d'exploration v7.1..v7.4 (désactivées par défaut pour 100 % fidélité v7.0)
    bonus_draw_mode: str = BONUS_DRAW_NONE
    continue_after_early_victory: bool = False
    repousse_mode: str = REPOUSSE_MODE_FREE_6_1
    charge_mode: str = CHARGE_MODE_V7_0
    patron_enabled: bool = False
    early_end_mode: str = EARLY_END_V7_0
    rules_preset: str = RULES_PRESET_NONE
    reve_recall_rank1_only: bool = False
    r7_choice_slide_or_alter: bool = False
    sommeil_closing_policy: str = SOMMEIL_CLOSING_ASAP

    # Champs dérivés immuables calculés à l'initialisation
    p_max: int = CANONICAL_P_MAX
    dotation_arbres: tuple[int, ...] = CANONICAL_DOTATION
    lisiere_slots: tuple[str, ...] = ()
    total_gardiens_partie: int = 0
    total_reves_partie: int = 0
    nb_animaux_sauvages: int = 0
    nb_peuples_oniriques: int = 0

    def __post_init__(self) -> None:
        assert 3 <= self.n_players <= MAX_N, f"n_players invalide : {self.n_players}"
        assert self.mode in (1, 2, 3, 4), f"mode invalide : {self.mode}"
        assert self.rules_preset in RULES_PRESETS, (
            f"Préréglage de règles inconnu : {self.rules_preset} "
            f"(attendus : {RULES_PRESETS})"
        )
        if self.rules_preset == RULES_PRESET_V7_3:
            object.__setattr__(self, "bonus_draw_mode", BONUS_DRAW_MAX_2D6)
            object.__setattr__(self, "repousse_mode", REPOUSSE_MODE_PAID_2DEF)
            object.__setattr__(self, "charge_mode", CHARGE_MODE_SYSTEMATIC)
            object.__setattr__(self, "patron_enabled", True)
            object.__setattr__(self, "early_end_mode", EARLY_END_V7_3)
        elif self.rules_preset in (
            RULES_PRESET_V7_4,
            RULES_PRESET_V7_4_INTEGRAL,
            RULES_PRESET_V7_4_UNIFIED,
        ):
            object.__setattr__(self, "bonus_draw_mode", BONUS_DRAW_MAX_2D6)
            object.__setattr__(self, "repousse_mode", REPOUSSE_MODE_PAID_2DEF)
            object.__setattr__(self, "charge_mode", CHARGE_MODE_SYSTEMATIC)
            object.__setattr__(self, "patron_enabled", True)
            object.__setattr__(self, "reve_recall_rank1_only", True)
            if self.rules_preset == RULES_PRESET_V7_4_UNIFIED:
                object.__setattr__(self, "early_end_mode", EARLY_END_V7_4_UNIFIED)
            elif (
                self.rules_preset == RULES_PRESET_V7_4_INTEGRAL
                or self.early_end_mode == EARLY_END_V7_0
            ):
                object.__setattr__(self, "early_end_mode", EARLY_END_V7_4_INTEGRAL)

        if is_v7_4_early_end_mode(self.early_end_mode):
            object.__setattr__(self, "reve_recall_rank1_only", True)

        assert self.profil_piste in PROFIL_PISTE_SPECS, (
            f"Profil de piste inconnu : {self.profil_piste} "
            f"(attendus : {tuple(PROFIL_PISTE_SPECS.keys())})"
        )
        assert self.reglette_profile in REGLETTE_PROFILES, (
            f"Profil de Réglette inconnu : {self.reglette_profile} "
            f"(attendus : {tuple(REGLETTE_PROFILES.keys())})"
        )
        assert self.bonus_draw_mode in BONUS_DRAW_MODES, (
            f"Mode de pioche bonus inconnu : {self.bonus_draw_mode} "
            f"(attendus : {BONUS_DRAW_MODES})"
        )
        assert self.repousse_mode in REPOUSSE_MODES, (
            f"Mode de Repousse inconnu : {self.repousse_mode} "
            f"(attendus : {REPOUSSE_MODES})"
        )
        assert self.charge_mode in CHARGE_MODES, (
            f"Mode de Charge inconnu : {self.charge_mode} "
            f"(attendus : {CHARGE_MODES})"
        )
        assert self.early_end_mode in EARLY_END_MODES, (
            f"Mode de fins anticipées inconnu : {self.early_end_mode} "
            f"(attendus : {EARLY_END_MODES})"
        )
        assert self.sommeil_closing_policy in SOMMEIL_CLOSING_POLICIES, (
            f"Politique de clôture Sommeil inconnue : {self.sommeil_closing_policy} "
            f"(attendus : {SOMMEIL_CLOSING_POLICIES})"
        )
        assert 0 <= self.coordonnateur_initial < self.n_players

        peuples = self.peuples if self.peuples else PEUPLES_ORDER[: self.n_players]
        assert len(peuples) == self.n_players
        assert len(set(peuples)) == self.n_players
        for p in peuples:
            assert p in PEUPLE_TO_ID, f"Peuple inconnu : {p}"
        object.__setattr__(self, "peuples", tuple(peuples))

        nb_animaux = sum(1 for p in peuples if p in ANIMAUX_SAUVAGES)
        object.__setattr__(self, "nb_animaux_sauvages", nb_animaux)
        nb_oniriques = sum(1 for p in peuples if p in PEUPLES_ONIRIQUES)
        object.__setattr__(self, "nb_peuples_oniriques", nb_oniriques)

        dotation = PROFIL_PISTE_SPECS[self.profil_piste]
        object.__setattr__(self, "p_max", len(dotation))
        object.__setattr__(self, "dotation_arbres", dotation)

        if self.mode == 1:
            object.__setattr__(self, "lisiere_slots", ())
            object.__setattr__(self, "total_gardiens_partie", 0)
            object.__setattr__(self, "total_reves_partie", 0)
        else:
            slots: list[str] = []
            g_count = 0
            r_count = 0
            for s in range(self.n_players):
                p_left = peuples[s]
                p_right = peuples[(s + 1) % self.n_players]
                t0, t1 = MATRICE_PAIRES[f"{p_left}_{p_right}"]
                slots.extend((t0, t1))
                for t_slot in (t0, t1):
                    fam = SYNERGY_META[t_slot][0]
                    if fam == FAMILLE_GARDIEN:
                        g_count += 1
                    elif fam == FAMILLE_REVE:
                        r_count += 1
            object.__setattr__(self, "lisiere_slots", tuple(slots))
            object.__setattr__(self, "total_gardiens_partie", g_count)
            object.__setattr__(self, "total_reves_partie", r_count)

    def tactique_spec(self, code: int) -> TactiqueSpec:
        """Retourne le `TactiqueSpec` du rang `1..6` selon `self.reglette_profile`."""
        return REGLETTE_PROFILES[self.reglette_profile][code]

    def seuil_base_parcel(self, p: int) -> int:
        """Retourne le Seuil de Parade gravé de la parcelle `p` selon `self.dotation_arbres`."""
        return self.dotation_arbres[p - 1]

    def parcel_token_cap(self, p: int) -> int:
        """Retourne le plafond physique Arbres+Souches de la parcelle `p` selon `self.dotation_arbres`."""
        return self.dotation_arbres[p - 1]

    @property
    def init_trees_per_ray(self) -> int:
        """Nombre d'Arbres debout initiaux par rayon (`11` en P5_12233, `9` en P4_1233)."""
        return sum(self.dotation_arbres)

    @property
    def common_4_parcels(self) -> tuple[int, ...]:
        """Indices des parcelles intérieures hors bordure (`p=2..p_max`)."""
        return tuple(range(2, self.p_max + 1))

    @property
    def common_4_init_trees_per_ray(self) -> int:
        """Nombre d'Arbres debout initiaux par rayon sur les parcelles intérieures (`p=2..p_max`)."""
        return sum(self.dotation_arbres[1:])

    @property
    def has_insectes_peuple(self) -> bool:
        """Vrai uniquement si le Peuple Insectes ('I') siège autour de la table (INV-17)."""
        return "I" in self.peuples

    @property
    def accessories_enabled(self) -> bool:
        """Vrai si les accessoires 3+3 épurés sont actifs (Mode >= 2 sauf symmetric_core_only)."""
        return self.mode >= 2 and not self.symmetric_core_only

    @property
    def enracinement_enabled(self) -> bool:
        """Vrai si la Repousse volontaire en frontière est active (Mode >= 2 sauf symmetric_core_only)."""
        return self.mode >= 2 and not self.symmetric_core_only

    @property
    def is_reve_recall_rank1_only(self) -> bool:
        """Vrai si le rappel payant en Repousse d'un Rêve construit est restreint au rang 1 (v7.4)."""
        return bool(self.reve_recall_rank1_only or is_v7_4_early_end_mode(self.early_end_mode))

    def sommeil_required_reves(self) -> int:
        """Nombre de Rêves requis pour le Sommeil (`0` si 0 Onirique ; `2/4` en v7.3/v7.4 Intégral, `2/3` en v7.0/v7.4 Unifié)."""
        if self.nb_peuples_oniriques <= 0:
            return 0
        if self.early_end_mode in (EARLY_END_V7_3, EARLY_END_V7_4_INTEGRAL):
            return 2 if self.nb_peuples_oniriques == 1 else 4
        return 2 if self.nb_peuples_oniriques == 1 else 3

    def early_end_min_tour(self) -> int:
        """Premier tour autorisant la vérification des fins anticipées (`1` en v7.3/v7.4, `5` en v7.0)."""
        return 1 if self.early_end_mode != EARLY_END_V7_0 else 5

    def can_place_defender_on_lisiere_status(self, status: int) -> bool:
        """Vrai si un Défenseur peut être posé sur une case frontière de statut `status` (construction ou rappel v7.2)."""
        if status == LISIERE_UNCONSTRUCTED:
            return True
        return (
            status == LISIERE_CONSTRUCTED
            and self.enracinement_enabled
            and self.repousse_mode == REPOUSSE_MODE_PAID_2DEF
        )

    def seat_of_peuple(self, peuple_code: str) -> int | None:
        """Retourne le siège contrôlant ce Peuple, ou None s'il est absent de la table."""
        for idx, code in enumerate(self.peuples):
            if code == peuple_code:
                return idx
        return None

    def profile_for_slot(self, slot_id: str) -> str | None:
        """Retourne le profil actif d'un emplacement (SLOT_BUG_CERVEAU=B ; Mode 3/4 : A ou NEUTRE)."""
        if self.mode == 1:
            return None
        if slot_id == "SLOT_BUG_CERVEAU":
            for s_id, prof in self.tile_profiles:
                if s_id == slot_id and prof == "NEUTRE":
                    return None
            return "B"
        if self.mode == 2:
            return None
        for s_id, prof in self.tile_profiles:
            if s_id == slot_id:
                return None if prof == "NEUTRE" else prof
        return "A"


# --- Structures immuables d'observation publique/privée ---


class ParcelObs(NamedTuple):
    arbres: int
    souches: int
    insectes: int
    piege: int
    defenseurs: int
    nid_id: int
    nid_active_ce_tour: bool
    est_route: bool


class LisiereTileObs(NamedTuple):
    tile_id: str
    status: int
    constructors: int


class GardienSlotObs(NamedTuple):
    gardien_num: int
    tile_id: str | None
    tilted: bool


class TactiqueSlotObs(NamedTuple):
    code: int
    tile_id: str
    bugs: int


class MachineObs(NamedTuple):
    ray: int
    m_type: int
    position: int
    status: int
    rouges: int
    bleus: int


class HandObs(NamedTuple):
    """Main observée d'un siège : None sur les champs secrets si paravents fermés pour autrui."""

    has_card: bool
    card: int | None
    d1: int | None
    d2: int | None
    lecture_m: int | None
    bound_tactique: int | None


# --- Encodage compact des localisations de pions Défenseurs (0..87, 255) ---
# 0 : en main
# 1..30 : parcelle Forêt (1 + r * MAX_P + (p - 1)) — posture dans TRANS_DEF_COUCHE_MASK
# 31..42 : tuile Synergie en frontière (31 + lisiere_slot_idx)
# 43..48 : Rêve sur Réglette ciblé en activation 2.1/2.2 (debout, encore à résoudre : 43 + rank_0_5)
# 49..54 : Défenseur couché à plat sur Rêve résolu en 3.2 (49 + rank_0_5)
# 55..56 : Dépôt de Sabotage (places 0 et 1)
# 57 : Défenseur couché « en attente » devant son propriétaire après construction / Dépôt (INV-15)
# 58..87 : Défenseur sur Route Forestière (G7 Le Tapir : 58 + r * MAX_P + (p - 1)) — posture dans TRANS_DEF_COUCHE_MASK
# 255 : impasse (aucune case légale disponible ce tour)
_LOC_HAND: int = 0
_LOC_FORET_BASE: int = 1
_LOC_LISIERE_BASE: int = _LOC_FORET_BASE + NUM_PARCELS  # 31
_LOC_REVE_ACTIVATION_BASE: int = _LOC_LISIERE_BASE + NUM_SYNERGY_SLOTS  # 43
_LOC_REVE_ACTIVATION_CONSUMED_BASE: int = _LOC_REVE_ACTIVATION_BASE + TRACK_LEN  # 49
_LOC_DEPOT_BASE: int = _LOC_REVE_ACTIVATION_CONSUMED_BASE + TRACK_LEN  # 55..56
_LOC_WAITING: int = _LOC_DEPOT_BASE + DEPOT_CAP  # 57
_LOC_ROUTE_BASE: int = _LOC_WAITING + 1  # 58..87
_LOC_IMPASSE: int = 255

_MASKED_HAS_CARD_U16: int = 0xFFFF
_ZERO_DECK_BYTES: bytes = b"\x00" * (DECK_SLOTS_CAPACITY // 2)
_ZERO_TRANSIENT_BYTES: bytes = b"\x00" * (_Mem.TRANSIENT_END - _Mem.TRANSIENT_START)
_ZERO_12_BYTES: bytes = b"\x00" * 12
_ZERO_15_BYTES: bytes = b"\x00" * 15
_ZERO_16_BYTES: bytes = b"\x00" * 16


class PlayerObservation:
    """Vue immuable strictement isolée sur snapshot 384 octets assaini (zéro fuite sac/mains)."""

    __slots__ = ("_cfg", "_snap", "observer_seat")

    def __init__(self, observer_seat: int, cfg: GameConfig, sanitized_snap: bytes) -> None:
        self.observer_seat: int = observer_seat
        self._cfg: GameConfig = cfg
        self._snap: bytes = sanitized_snap

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, PlayerObservation):
            return NotImplemented
        return (
            self.observer_seat == other.observer_seat
            and self._snap == other._snap
            and self._cfg == other._cfg
        )

    def __hash__(self) -> int:
        return hash((self.observer_seat, self._snap))

    @property
    def n_players(self) -> int:
        return self._cfg.n_players

    @property
    def mode(self) -> int:
        return self._cfg.mode

    @property
    def reglette_profile(self) -> str:
        return self._cfg.reglette_profile

    @property
    def bonus_draw_mode(self) -> str:
        return self._cfg.bonus_draw_mode

    @property
    def repousse_mode(self) -> str:
        return self._cfg.repousse_mode

    @property
    def charge_mode(self) -> str:
        return self._cfg.charge_mode

    @property
    def patron_enabled(self) -> bool:
        return self._cfg.patron_enabled

    @property
    def early_end_mode(self) -> str:
        return self._cfg.early_end_mode

    @property
    def rules_preset(self) -> str:
        return self._cfg.rules_preset

    @property
    def reve_recall_rank1_only(self) -> bool:
        return self._cfg.is_reve_recall_rank1_only

    @property
    def r7_choice_slide_or_alter(self) -> bool:
        return self._cfg.r7_choice_slide_or_alter

    @property
    def sommeil_closing_policy(self) -> str:
        return self._cfg.sommeil_closing_policy

    @property
    def tour(self) -> int:
        return self._snap[_Mem.TOUR]

    @property
    def step(self) -> int:
        return self._snap[_Mem.STEP]

    @property
    def paravents_ouverts(self) -> bool:
        return bool(self._snap[_Mem.FLAGS] & _FLAG_PARAVENTS_OUVERTS)

    @property
    def repousse_finale_applied(self) -> bool:
        return bool(self._snap[_Mem.FLAGS] & _FLAG_REPOUSSE_APPLIED)

    @property
    def post_early_victory(self) -> bool:
        """Vrai uniquement après franchissement d'une victoire anticipée en mode poursuite Tour 8."""
        return bool(self._snap[_Mem.FLAGS] & _FLAG_POST_EARLY_VICTORY)

    @property
    def nb_peuples_oniriques(self) -> int:
        return self._cfg.nb_peuples_oniriques

    @property
    def nb_animaux_sauvages(self) -> int:
        return self._cfg.nb_animaux_sauvages

    @property
    def triggers_lit(self) -> int:
        return self._snap[_Mem.TRIGGERS_LIT]

    @property
    def tour_marker_tilted(self) -> bool:
        """Vrai si le marqueur de Tour est incliné à 90° (≥ 1 frappe réelle percée ce tour, INV-11)."""
        return bool(self._snap[_Mem.TRANS_V7_FLAGS] & 0x02)

    @property
    def patron_case_this_turn(self) -> int:
        """Cas d'inspection du Patron révélé ce tour (`PATRON_CASE_NONE/TARGETED/GENERAL`)."""
        raw = self._snap[_Mem.TRANS_PATRON_INSPECTED_RAYS]
        if raw & 0x40:
            return PATRON_CASE_TARGETED
        if raw & 0x80:
            return PATRON_CASE_GENERAL
        return PATRON_CASE_NONE

    @property
    def inspected_rays_mask(self) -> int:
        """Masque 6 bits des rayons actuellement sous l'inspection du Patron ce tour."""
        return self._snap[_Mem.TRANS_PATRON_INSPECTED_RAYS] & 0x3F

    def is_ray_under_patron_inspection(self, ray: int) -> bool:
        """Vrai si le rayon `ray` est placé sous l'inspection du Patron ce tour (Cas A ou Cas B)."""
        return bool(self.inspected_rays_mask & (1 << ray))

    @property
    def patron_drawer_seat(self) -> int | None:
        """Siège ayant révélé Le Patron sous son paravent (Cas A), ou `None`."""
        val = self._snap[_Mem.TRANS_PATRON_DRAWER_INFO] & 0x07
        return (val - 1) if val > 0 else None

    @property
    def patron_extracted_count(self) -> int:
        """Nombre d'engins extraits du sac lors d'une Visite ciblée Cas A (`0..2`)."""
        return (self._snap[_Mem.TRANS_PATRON_DRAWER_INFO] >> 3) & 0x03

    @property
    def deck_remaining_count(self) -> int:
        rem = self._snap[_Mem.DECK_LEN] - self._snap[_Mem.DECK_CURSOR]
        return max(0, rem)

    @property
    def sabotage_deck_count(self) -> int:
        return self._snap[_Mem.SABOTAGE_DECK_COUNT]

    @property
    def sabotage_pending_count(self) -> int:
        return self._snap[_Mem.SABOTAGE_PENDING_COUNT]

    @property
    def reshuffle_count(self) -> int:
        return self._snap[_Mem.RESHUFFLE_COUNT]

    @property
    def depot_sabotage_stock(self) -> int:
        """Nombre de jetons Sabotage restants sur le Dépôt (0..4, INV-04)."""
        return self._snap[_Mem.DEPOT_STATE] & 0x0F

    @property
    def depot_insects(self) -> int:
        """Nombre d'Insectes G13 occupant le Dépôt (0..2)."""
        return (self._snap[_Mem.DEPOT_STATE] >> 4) & 0x0F

    @property
    def depot_defenders_count(self) -> int:
        """Nombre de Défenseurs actuellement posés au Dépôt de Sabotage (0..2)."""
        buf = self._snap
        cnt = 0
        lo = _LOC_DEPOT_BASE
        hi = _LOC_DEPOT_BASE + DEPOT_CAP
        for s in range(self._cfg.n_players):
            if lo <= buf[_Mem.PLAYER_DEF_LOC + s * 2] < hi:
                cnt += 1
            if lo <= buf[_Mem.PLAYER_DEF_LOC + s * 2 + 1] < hi:
                cnt += 1
        return cnt

    @property
    def depot_total_occupancy(self) -> int:
        """Occupation totale du Dépôt (Défenseurs + Insectes G13, 0..2)."""
        return min(DEPOT_CAP, self.depot_defenders_count + self.depot_insects)

    def depot_def1_count(self) -> int:
        """Nombre de 1ers Défenseurs (2.1, fixes) posés au Dépôt."""
        buf = self._snap
        cnt = 0
        lo = _LOC_DEPOT_BASE
        hi = _LOC_DEPOT_BASE + DEPOT_CAP
        for s in range(self._cfg.n_players):
            if lo <= buf[_Mem.PLAYER_DEF_LOC + s * 2] < hi:
                cnt += 1
        return cnt

    def depot_defenders_split(self) -> tuple[int, int]:
        """Retourne `(nb_reflexion, nb_definitif)` des Défenseurs au Dépôt."""
        buf = self._snap
        def_mask = buf[_Mem.PLAYER_DEF2_DEF_MASK]
        lo = _LOC_DEPOT_BASE
        hi = _LOC_DEPOT_BASE + DEPOT_CAP
        n_ref = 0
        n_def = 0
        for s in range(self._cfg.n_players):
            if lo <= buf[_Mem.PLAYER_DEF_LOC + s * 2] < hi:
                n_def += 1
            if lo <= buf[_Mem.PLAYER_DEF_LOC + s * 2 + 1] < hi:
                if def_mask & (1 << s):
                    n_def += 1
                else:
                    n_ref += 1
        return n_ref, n_def

    def player_def1_on_depot(self, seat: int) -> bool:
        raw = self._snap[_Mem.PLAYER_DEF_LOC + seat * 2]
        return _LOC_DEPOT_BASE <= raw < _LOC_DEPOT_BASE + DEPOT_CAP

    def player_def2_on_depot(self, seat: int) -> bool:
        raw = self._snap[_Mem.PLAYER_DEF_LOC + seat * 2 + 1]
        return _LOC_DEPOT_BASE <= raw < _LOC_DEPOT_BASE + DEPOT_CAP

    def hand_of(self, seat: int) -> HandObs:
        """Accès direct O(1) à la main observée d'un siège ou d'un slot virtuel (masquée si paravent fermé)."""
        assert 0 <= seat < self._cfg.n_players or seat in (BONUS_SEAT, PATRON_EXTRA_SEAT)
        hp = _Mem.PLAYER_HANDS + seat * 2
        u16 = self._snap[hp] | (self._snap[hp + 1] << 8)
        if u16 == _MASKED_HAS_CARD_U16:
            return HandObs(True, None, None, None, None, None)
        if not self.paravents_ouverts and seat != self.observer_seat:
            return HandObs(False, None, None, None, None, None)
        card = u16 & 0x0F
        return HandObs(
            card != CARD_NONE,
            card,
            (u16 >> 4) & 0x07,
            (u16 >> 7) & 0x07,
            (u16 >> 10) & 0x07,
            (u16 >> 13) & 0x07,
        )

    @property
    def bonus_hand(self) -> HandObs:
        """Vue observée du jeton d'attaque bonus (`BONUS_SEAT`), masquée avant l'ouverture 3.2."""
        return self.hand_of(BONUS_SEAT)

    @property
    def patron_extra_hand(self) -> HandObs:
        """Vue observée du 2e engin extrait par Le Patron (`PATRON_EXTRA_SEAT`)."""
        return self.hand_of(PATRON_EXTRA_SEAT)

    def iter_hand_seats(self) -> tuple[int, ...]:
        """Indices des mains susceptibles de porter un jeton ce tour (`0..N-1` + slots virtuels actifs)."""
        out = list(range(self._cfg.n_players))
        if self._cfg.bonus_draw_mode != BONUS_DRAW_NONE:
            out.append(BONUS_SEAT)
        if self._cfg.patron_enabled:
            out.append(PATRON_EXTRA_SEAT)
        return tuple(out)

    @property
    def hands(self) -> tuple[HandObs, ...]:
        return tuple(self.hand_of(s) for s in range(self._cfg.n_players))

    @property
    def foret(self) -> tuple[tuple[ParcelObs, ...], ...]:
        buf = self._snap
        n = self._cfg.n_players
        p_max = self._cfg.p_max
        nid_by_loc: dict[int, tuple[int, bool]] = {}
        if self._cfg.mode >= 2:
            for m_idx in range(NUM_NIDS):
                raw_n = buf[_Mem.NIDS_STATE + m_idx]
                loc_n = raw_n & 0x7F
                if loc_n != 0:
                    nid_by_loc[loc_n - 1] = (m_idx + 1, bool(raw_n & 0x80))
        rows: list[tuple[ParcelObs, ...]] = []
        for r in range(n):
            row: list[ParcelObs] = []
            r_base = r * MAX_P
            for p_off in range(p_max):
                idx = r_base + p_off
                as_byte = buf[_Mem.FORET_ARBRES_SOUCHES + idx]
                piege = (buf[_Mem.FORET_PIEGES + (idx >> 2)] >> ((idx & 3) * 2)) & 0x03
                def_b = buf[_Mem.FORET_DEFENSEURS + (idx >> 1)]
                defs = ((def_b >> 4) & 0x0F) if (idx & 1) else (def_b & 0x0F)
                nid_pair = nid_by_loc.get(idx)
                nid_id, nid_act = (0, False) if nid_pair is None else nid_pair
                row.append(
                    ParcelObs(
                        (as_byte >> 4) & 0x0F,
                        as_byte & 0x0F,
                        buf[_Mem.FORET_INSECTES + idx],
                        piege,
                        defs,
                        nid_id,
                        nid_act,
                        as_byte == 0,
                    )
                )
            rows.append(tuple(row))
        return tuple(rows)

    @property
    def lisieres(self) -> tuple[LisiereTileObs, ...]:
        if self._cfg.mode == 1:
            return ()
        buf = self._snap
        l_slots = self._cfg.lisiere_slots
        out: list[LisiereTileObs] = []
        for idx in range(2 * self._cfg.n_players):
            lb = buf[_Mem.LISIERE_TILES + (idx >> 1)]
            nib = ((lb >> 4) & 0x0F) if (idx & 1) else (lb & 0x0F)
            out.append(LisiereTileObs(l_slots[idx], nib & 0x03, (nib >> 2) & 0x03))
        return tuple(out)

    @property
    def piste_gardiens(self) -> tuple[GardienSlotObs, ...]:
        buf = self._snap
        out: list[GardienSlotObs] = []
        for c_off in range(TRACK_LEN):
            gb = buf[_Mem.GARDIENS_PISTE + c_off]
            g_num = gb & 0x0F
            if g_num == 0:
                out.append(GardienSlotObs(0, None, False))
            else:
                out.append(GardienSlotObs(g_num, _GARDIEN_STR_TABLE[g_num], bool(gb & 0x10)))
        return tuple(out)

    @property
    def piste_tactiques(self) -> tuple[TactiqueSlotObs, ...]:
        buf = self._snap
        return tuple(
            TactiqueSlotObs(
                buf[_Mem.TACTIQUES_PISTE_ID + i],
                _TACTIQUE_STR_TABLE[buf[_Mem.TACTIQUES_PISTE_ID + i]],
                buf[_Mem.PISTE_BUGS + i],
            )
            for i in range(TRACK_LEN)
        )

    @property
    def machines(self) -> tuple[MachineObs, ...]:
        buf = self._snap
        out: list[MachineObs] = []
        for r in range(self._cfg.n_players):
            for mt in (MACHINE_ABATTEUSE, MACHINE_BULLDOZER):
                m_idx = r * 2 + mt
                ps = buf[_Mem.MACHINE_POS_STATUS + m_idx]
                rb = buf[_Mem.MACHINE_ROUGES_BLEUS + m_idx]
                out.append(MachineObs(r, mt, ps & 0x07, (ps >> 3) & 0x03, (rb >> 4) & 0x0F, rb & 0x0F))
        return tuple(out)

    # --- Accesseurs scalaires O(1) zéro-allocation pour les bots sous JIT PyPy ---
    def is_route(self, r: int, p: int) -> bool:
        return self._snap[_Mem.FORET_ARBRES_SOUCHES + r * MAX_P + (p - 1)] == 0

    def parcel_arbres(self, r: int, p: int) -> int:
        return (self._snap[_Mem.FORET_ARBRES_SOUCHES + r * MAX_P + (p - 1)] >> 4) & 0x0F

    def parcel_souches(self, r: int, p: int) -> int:
        return self._snap[_Mem.FORET_ARBRES_SOUCHES + r * MAX_P + (p - 1)] & 0x0F

    def parcel_insectes(self, r: int, p: int) -> int:
        return self._snap[_Mem.FORET_INSECTES + r * MAX_P + (p - 1)]

    def parcel_piege(self, r: int, p: int) -> int:
        idx = r * MAX_P + (p - 1)
        return (self._snap[_Mem.FORET_PIEGES + (idx >> 2)] >> ((idx & 3) * 2)) & 0x03

    def ray_has_personal_trap(self, ray: int) -> bool:
        """Vrai si l'unique Piège personnel du rayon `ray` est déjà posé sur le plateau."""
        for p in range(1, self._cfg.p_max + 1):
            if self.parcel_piege(ray, p) == PIEGE_ACTIF:
                return True
        return False

    def parcel_defenseurs(self, r: int, p: int) -> int:
        idx = r * MAX_P + (p - 1)
        b = self._snap[_Mem.FORET_DEFENSEURS + (idx >> 1)]
        return ((b >> 4) & 0x0F) if (idx & 1) else (b & 0x0F)

    def is_defender_couche(self, seat: int, def_idx: int) -> bool:
        mask = self._snap[_Mem.TRANS_DEF_COUCHE_MASK] | (
            self._snap[_Mem.TRANS_DEF_COUCHE_MASK + 1] << 8
        )
        return bool(mask & (1 << (seat * 2 + def_idx)))

    def parcel_standing_defenseurs(self, r: int, p: int) -> int:
        """Nombre de Défenseurs encore DEBOUT sur la parcelle `(r, p)` (Piège d'accalmie)."""
        target_raw = _LOC_FORET_BASE + r * MAX_P + (p - 1)
        buf = self._snap
        cmask = buf[_Mem.TRANS_DEF_COUCHE_MASK] | (buf[_Mem.TRANS_DEF_COUCHE_MASK + 1] << 8)
        cnt = 0
        for s in range(self._cfg.n_players):
            for d in (0, 1):
                if buf[_Mem.PLAYER_DEF_LOC + s * 2 + d] == target_raw and not (
                    cmask & (1 << (s * 2 + d))
                ):
                    cnt += 1
        return cnt

    def parcel_def1_count(self, r: int, p: int) -> int:
        target_raw = _LOC_FORET_BASE + r * MAX_P + (p - 1)
        buf = self._snap
        cnt = 0
        for s in range(self._cfg.n_players):
            if buf[_Mem.PLAYER_DEF_LOC + s * 2] == target_raw:
                cnt += 1
        return cnt

    def parcel_has_nid(self, r: int, p: int) -> bool:
        if self._cfg.mode < 2:
            return False
        target_loc = r * MAX_P + p
        buf = self._snap
        for m_idx in range(NUM_NIDS):
            if (buf[_Mem.NIDS_STATE + m_idx] & 0x7F) == target_loc:
                return True
        return False

    def parcel_nid_num(self, r: int, p: int) -> int:
        if self._cfg.mode < 2:
            return 0
        target_loc = r * MAX_P + p
        buf = self._snap
        for m_idx in range(NUM_NIDS):
            if (buf[_Mem.NIDS_STATE + m_idx] & 0x7F) == target_loc:
                return m_idx + 1
        return 0

    def lisiere_tile_info(self, slot_idx: int) -> tuple[str, int, int]:
        lb = self._snap[_Mem.LISIERE_TILES + (slot_idx >> 1)]
        nib = ((lb >> 4) & 0x0F) if (slot_idx & 1) else (lb & 0x0F)
        return self._cfg.lisiere_slots[slot_idx], nib & 0x03, (nib >> 2) & 0x03

    def player_def1_lisiere_slot(self, seat: int) -> int | None:
        raw = self._snap[_Mem.PLAYER_DEF_LOC + seat * 2]
        if _LOC_LISIERE_BASE <= raw < _LOC_REVE_ACTIVATION_BASE:
            return raw - _LOC_LISIERE_BASE
        return None

    def player_def2_lisiere_slot(self, seat: int) -> int | None:
        raw = self._snap[_Mem.PLAYER_DEF_LOC + seat * 2 + 1]
        if _LOC_LISIERE_BASE <= raw < _LOC_REVE_ACTIVATION_BASE:
            return raw - _LOC_LISIERE_BASE
        return None

    def machine_pos_status(self, r: int, m_type: int) -> tuple[int, int]:
        ps = self._snap[_Mem.MACHINE_POS_STATUS + r * 2 + m_type]
        return ps & 0x07, (ps >> 3) & 0x03

    def machine_effective_rouges(self, r: int, m_type: int) -> int:
        m_idx = r * 2 + m_type
        rb = self._snap[_Mem.MACHINE_ROUGES_BLEUS + m_idx]
        return (rb >> 4) & 0x0F

    def machine_bleus(self, r: int, m_type: int) -> int:
        m_idx = r * 2 + m_type
        return self._snap[_Mem.MACHINE_ROUGES_BLEUS + m_idx] & 0x0F

    def is_sommeil_pattern_met(self) -> bool:
        """Vrai si la condition du Sommeil est réunie (v7.0/v7.3 : tête de piste ; v7.4 : Rêves en Repousse)."""
        req = self._cfg.sommeil_required_reves()
        if self._cfg.mode < 2 or req <= 0:
            return False
        if is_v7_4_early_end_mode(self._cfg.early_end_mode):
            return self.count_rooted_reves() >= req
        buf = self._snap
        for i in range(req):
            if not is_reve_code(buf[_Mem.TACTIQUES_PISTE_ID + i]):
                return False
        return True

    def is_sommeil_victory(self) -> bool:
        """Sommeil du Patron/Contremaître (v7.0 : Tours 5–7 ; v7.3/v7.4 : Tours 1–7)."""
        min_t = self._cfg.early_end_min_tour()
        return min_t <= self.tour <= 7 and self.is_sommeil_pattern_met()

    def can_recall_lisiere_slot(self, slot_idx: int) -> bool:
        """Vrai si la tuile construite `slot_idx` est une cible légale de rappel payant en Repousse."""
        if (
            self._cfg.mode < 2
            or not (0 <= slot_idx < 2 * self._cfg.n_players)
            or not self._cfg.enracinement_enabled
            or self._cfg.repousse_mode != REPOUSSE_MODE_PAID_2DEF
        ):
            return False
        tid, st_l, _ = self.lisiere_tile_info(slot_idx)
        if st_l != LISIERE_CONSTRUCTED:
            return False
        if self._cfg.is_reve_recall_rank1_only:
            fam, _, num = SYNERGY_META[tid]
            if fam == FAMILLE_REVE:
                return self._snap[_Mem.TACTIQUES_PISTE_ID] == TILE_R_BASE + num
        return True

    def count_gardiens_on_track(self) -> int:
        """Nombre total de Gardiens actuellement présents sur la Piste des Gardiens (droits ou inclinés)."""
        if self._cfg.mode < 2:
            return 0
        buf = self._snap
        cnt = 0
        for c_off in range(TRACK_LEN):
            if (buf[_Mem.GARDIENS_PISTE + c_off] & 0x0F) > 0:
                cnt += 1
        return cnt

    def count_rooted_gardiens(self) -> int:
        """Nombre total de tuiles Gardien retournées sur leur face Repousse autour de la table."""
        if self._cfg.mode < 2:
            return 0
        buf = self._snap
        slots = self._cfg.lisiere_slots
        cnt = 0
        for idx in range(2 * self._cfg.n_players):
            if buf[_Mem.ROOTED_TILES + idx] != 0 and SYNERGY_META[slots[idx]][0] == FAMILLE_GARDIEN:
                cnt += 1
        return cnt

    def count_rooted_reves(self) -> int:
        """Nombre total de tuiles Rêve retournées sur leur face Repousse autour de la table."""
        if self._cfg.mode < 2:
            return 0
        buf = self._snap
        slots = self._cfg.lisiere_slots
        cnt = 0
        for idx in range(2 * self._cfg.n_players):
            if buf[_Mem.ROOTED_TILES + idx] != 0 and SYNERGY_META[slots[idx]][0] == FAMILLE_REVE:
                cnt += 1
        return cnt

    def is_eveil_gardiens_pattern_met(self) -> bool:
        """Vrai si la condition plateau + 0 percée de l'Éveil de la Forêt est réunie à cet instant."""
        if self._cfg.mode < 2 or self._cfg.nb_animaux_sauvages < 1:
            return False
        if self.tour_marker_tilted:
            return False
        req = self._cfg.nb_animaux_sauvages + 1
        if is_eveil_rooted_mode(self._cfg.early_end_mode):
            return self.count_rooted_gardiens() >= req
        return self.count_gardiens_on_track() >= req

    def is_eveil_gardiens_victory(self) -> bool:
        """Éveil de la Forêt (v7.0 : Tours 5–7 en piste ; v7.3 : Tours 1–7 en Repousse + 0 percée)."""
        min_t = self._cfg.early_end_min_tour()
        if not (min_t <= self.tour <= 7):
            return False
        return self.is_eveil_gardiens_pattern_met()

    def gardien_present_at_case(self, case_1_6: int) -> bool:
        return (self._snap[_Mem.GARDIENS_PISTE + (case_1_6 - 1)] & 0x0F) > 0

    def gardien_tilted_at_case(self, case_1_6: int) -> bool:
        gb = self._snap[_Mem.GARDIENS_PISTE + (case_1_6 - 1)]
        return (gb & 0x0F) > 0 and bool(gb & 0x10)

    def gardien_upright_at_case(self, case_1_6: int) -> bool:
        gb = self._snap[_Mem.GARDIENS_PISTE + (case_1_6 - 1)]
        return (gb & 0x0F) > 0 and not (gb & 0x10)

    def reve_at_case(self, case_1_6: int) -> int:
        code = self._snap[_Mem.TACTIQUES_PISTE_ID + (case_1_6 - 1)]
        return (code - TILE_R_BASE) if is_reve_code(code) else 0

    def reve_activation_defenders(self, case_1_6: int) -> int:
        target_raw = _LOC_REVE_ACTIVATION_BASE + (case_1_6 - 1)
        buf = self._snap
        cnt = 0
        for s in range(self._cfg.n_players):
            if buf[_Mem.PLAYER_DEF_LOC + s * 2] == target_raw:
                cnt += 1
            if buf[_Mem.PLAYER_DEF_LOC + s * 2 + 1] == target_raw:
                cnt += 1
        return cnt

    def reve_def1_count(self, case_1_6: int) -> int:
        target_raw = _LOC_REVE_ACTIVATION_BASE + (case_1_6 - 1)
        buf = self._snap
        cnt = 0
        for s in range(self._cfg.n_players):
            if buf[_Mem.PLAYER_DEF_LOC + s * 2] == target_raw:
                cnt += 1
        return cnt

    def reve_activation_consumed(self, case_1_6: int) -> int:
        target_raw = _LOC_REVE_ACTIVATION_CONSUMED_BASE + (case_1_6 - 1)
        buf = self._snap
        cnt = 0
        for s in range(self._cfg.n_players):
            if buf[_Mem.PLAYER_DEF_LOC + s * 2] == target_raw:
                cnt += 1
            if buf[_Mem.PLAYER_DEF_LOC + s * 2 + 1] == target_raw:
                cnt += 1
        return cnt

    def total_reve_activation_defenders(self) -> int:
        buf = self._snap
        cnt = 0
        lo = _LOC_REVE_ACTIVATION_BASE
        hi = _LOC_REVE_ACTIVATION_BASE + TRACK_LEN
        for s in range(self._cfg.n_players):
            if lo <= buf[_Mem.PLAYER_DEF_LOC + s * 2] < hi:
                cnt += 1
            if lo <= buf[_Mem.PLAYER_DEF_LOC + s * 2 + 1] < hi:
                cnt += 1
        return cnt

    def reve_activation_defenders_split(self, case_1_6: int) -> tuple[int, int]:
        target_raw = _LOC_REVE_ACTIVATION_BASE + (case_1_6 - 1)
        buf = self._snap
        def_mask = buf[_Mem.PLAYER_DEF2_DEF_MASK]
        n_ref = 0
        n_def = 0
        for s in range(self._cfg.n_players):
            if buf[_Mem.PLAYER_DEF_LOC + s * 2] == target_raw:
                n_def += 1
            if buf[_Mem.PLAYER_DEF_LOC + s * 2 + 1] == target_raw:
                if def_mask & (1 << s):
                    n_def += 1
                else:
                    n_ref += 1
        return n_ref, n_def

    def player_def1_reve_case(self, seat: int) -> int:
        raw = self._snap[_Mem.PLAYER_DEF_LOC + seat * 2]
        if _LOC_REVE_ACTIVATION_BASE <= raw < _LOC_REVE_ACTIVATION_BASE + TRACK_LEN:
            return (raw - _LOC_REVE_ACTIVATION_BASE) + 1
        return 0

    def player_def2_reve_case(self, seat: int) -> int:
        raw = self._snap[_Mem.PLAYER_DEF_LOC + seat * 2 + 1]
        if _LOC_REVE_ACTIVATION_BASE <= raw < _LOC_REVE_ACTIVATION_BASE + TRACK_LEN:
            return (raw - _LOC_REVE_ACTIVATION_BASE) + 1
        return 0

    def player_def_loc_public(self, seat: int, def_idx: int) -> tuple[str, int, int, bool]:
        """Localisation publique `(kind, a, b, couche)` du Défenseur `(seat, def_idx)`."""
        assert 0 <= seat < self._cfg.n_players and def_idx in (0, 1)
        bit = seat * 2 + def_idx
        couche_mask = self._snap[_Mem.TRANS_DEF_COUCHE_MASK] | (
            self._snap[_Mem.TRANS_DEF_COUCHE_MASK + 1] << 8
        )
        couche = bool(couche_mask & (1 << bit))
        raw = self._snap[_Mem.PLAYER_DEF_LOC + bit]
        if raw == _LOC_HAND:
            return ("HAND", 0, 0, couche)
        if raw == _LOC_WAITING:
            return ("WAITING", 0, 0, True)
        if raw == _LOC_IMPASSE:
            return ("IMPASSE", 0, 0, couche)
        if _LOC_FORET_BASE <= raw < _LOC_LISIERE_BASE:
            p_idx = raw - _LOC_FORET_BASE
            return ("FORET", p_idx // MAX_P, (p_idx % MAX_P) + 1, couche)
        if _LOC_LISIERE_BASE <= raw < _LOC_REVE_ACTIVATION_BASE:
            return ("LISIERE", raw - _LOC_LISIERE_BASE, 0, couche)
        if _LOC_REVE_ACTIVATION_BASE <= raw < _LOC_REVE_ACTIVATION_CONSUMED_BASE:
            return ("REVE_ACTIVATION", (raw - _LOC_REVE_ACTIVATION_BASE) + 1, 0, couche)
        if _LOC_REVE_ACTIVATION_CONSUMED_BASE <= raw < _LOC_DEPOT_BASE:
            return (
                "REVE_ACTIVATION_CONSUMED",
                (raw - _LOC_REVE_ACTIVATION_CONSUMED_BASE) + 1,
                0,
                True,
            )
        if _LOC_DEPOT_BASE <= raw < _LOC_WAITING:
            return ("DEPOT", raw - _LOC_DEPOT_BASE, 0, couche)
        if _LOC_ROUTE_BASE <= raw < _LOC_ROUTE_BASE + NUM_PARCELS:
            p_idx = raw - _LOC_ROUTE_BASE
            return ("ROUTE", p_idx // MAX_P, (p_idx % MAX_P) + 1, couche)
        return ("IMPASSE", 0, 0, couche)

    def tactique_code_bugs(self, rank_0_5: int) -> tuple[int, int]:
        buf = self._snap
        return (
            buf[_Mem.TACTIQUES_PISTE_ID + rank_0_5],
            buf[_Mem.PISTE_BUGS + rank_0_5],
        )

    @property
    def has_insectes_peuple(self) -> bool:
        return self._cfg.has_insectes_peuple

    @property
    def accessories_enabled(self) -> bool:
        return self._cfg.accessories_enabled

    @property
    def enracinement_enabled(self) -> bool:
        return self._cfg.enracinement_enabled

    def is_trigger_lit(self, case_num: int) -> bool:
        assert 1 <= case_num <= TRACK_LEN
        return bool(self._snap[_Mem.TRIGGERS_LIT] & (1 << (case_num - 1)))

    @property
    def ecaille_deck_count(self) -> int:
        return self._snap[_Mem.ECAILLE_COUNTS] & 0x0F

    @property
    def ecaille_pending_count(self) -> int:
        return (self._snap[_Mem.ECAILLE_COUNTS] >> 4) & 0x0F

    @property
    def croc_parcel(self) -> tuple[int, int] | None:
        loc = self._snap[_Mem.CROC_LOC]
        if loc == 0:
            return None
        p_idx = loc - 1
        return p_idx // MAX_P, (p_idx % MAX_P) + 1

    def machine_has_alteration(self, r: int, m_type: int) -> bool:
        m_idx = r * 2 + m_type
        mask = self._snap[_Mem.MACHINE_ALTERATION_MASK] | (
            self._snap[_Mem.MACHINE_ALTERATION_MASK + 1] << 8
        )
        return bool(mask & (1 << m_idx))

    def machine_is_etouffee(self, r: int, m_type: int) -> bool:
        m_idx = r * 2 + m_type
        mask = self._snap[_Mem.TRANS_MACHINE_ETOUFFEE_MASK] | (
            self._snap[_Mem.TRANS_MACHINE_ETOUFFEE_MASK + 1] << 8
        )
        return bool(mask & (1 << m_idx))

    def machine_attacked_this_turn(self, r: int, m_type: int) -> bool:
        m_idx = r * 2 + m_type
        b = self._snap[_Mem.TRANS_MACHINE_STATS + (m_idx >> 1)]
        nib = (b >> 4) & 0x0F if (m_idx & 1) else (b & 0x0F)
        return bool(nib & 0x08)

    @property
    def duel_state(self) -> tuple[int, int, int]:
        raw = self._snap[_Mem.DUEL_STATE]
        st = (raw >> 5) & 0x03
        loc = raw & 0x1F
        if st == DUEL_NONE or loc == 0:
            return (DUEL_NONE, 0, 0)
        p_idx = loc - 1
        return (st, p_idx // MAX_P, (p_idx % MAX_P) + 1)

    def humain_chaman_archetype(self, def_idx: int) -> int:
        assert def_idx in (0, 1)
        b = self._snap[_Mem.TRANS_HUMAIN_CHAMAN]
        return (b & 0x03) if def_idx == 0 else ((b >> 2) & 0x03)

    @property
    def oiseau_chose_d2(self) -> bool:
        return bool(self._snap[_Mem.TRANS_V7_FLAGS] & 0x01)

    def discarded_die_of(self, seat: int) -> int | None:
        """Dé écarté (1..6) devant `seat`, ou None si masqué/non lancé/consommé par 2 extractions Patron."""
        h = self.hand_of(seat)
        if h.d1 is None or h.d2 is None or h.d1 == 0 or h.d2 == 0:
            return None
        if seat in (BONUS_SEAT, PATRON_EXTRA_SEAT):
            return min(h.d1, h.d2)
        if self.paravents_ouverts and seat == self.patron_drawer_seat:
            if not (self._snap[_Mem.TRANS_PATRON_DRAWER_INFO] & 0x20):
                return None
            return min(h.d1, h.d2)
        if seat == self._cfg.seat_of_peuple("O") and self._cfg.accessories_enabled:
            return h.d1 if self.oiseau_chose_d2 else h.d2
        return max(h.d1, h.d2)

    @property
    def vigie_signal(self) -> tuple[bool, int, int, bool]:
        """Retourne `(active, kind, idx, locked)` de la Vigie sans polarité (INV-16)."""
        raw = self._snap[_Mem.VIGIE_STATE]
        active = bool(raw & 0x01)
        if not active:
            return (False, 0, 0, False)
        return (True, (raw >> 1) & 0x01, (raw >> 2) & 0x07, bool(raw & 0x20))

    def is_slot_rooted(self, slot_idx: int) -> bool:
        return self._snap[_Mem.ROOTED_TILES + slot_idx] != 0

    def list_rooted_tiles(self) -> list[tuple[int, str, str, str, str]]:
        """Liste les tuiles retournées face Repousse en frontière : `(slot_idx, tile_id, motif, orig, vois)`."""
        if self._cfg.mode < 2:
            return []
        out: list[tuple[int, str, str, str, str]] = []
        buf = self._snap
        for idx in range(2 * self._cfg.n_players):
            if buf[_Mem.ROOTED_TILES + idx] != 0:
                tid = self._cfg.lisiere_slots[idx]
                motif, orig, vois = TILE_REPOUSSE_SPEC[tid]
                out.append((idx, tid, motif, orig, vois))
        return out

    @property
    def rooted_tiles(self) -> tuple[tuple[int, str, str, str, str], ...]:
        return tuple(self.list_rooted_tiles())

    def waiting_defenders_count(self, seat: int) -> int:
        buf = self._snap
        cnt = 0
        if buf[_Mem.PLAYER_DEF_LOC + seat * 2] == _LOC_WAITING:
            cnt += 1
        if buf[_Mem.PLAYER_DEF_LOC + seat * 2 + 1] == _LOC_WAITING:
            cnt += 1
        return cnt


class GameState:
    """État complet d'une partie v7.0, intégralement contenu dans bytearray(384) + _continuation."""

    __slots__ = ("_buf", "_continuation", "cfg")

    def __init__(
        self,
        cfg: GameConfig,
        *,
        _raw_buf: bytearray | None = None,
        _continuation: list[tuple[Any, ...]] | None = None,
    ) -> None:
        self.cfg: GameConfig = cfg
        if _raw_buf is not None:
            assert len(_raw_buf) == STATE_BUF_SIZE
            self._buf: bytearray = _raw_buf
            self._continuation: list[tuple[Any, ...]] = (
                list(_continuation) if _continuation else []
            )
            return

        self._buf = bytearray(STATE_BUF_SIZE)
        self._continuation = []
        self._init_board()

    def clone(self) -> GameState:
        """Copie rapide et strictement indépendante à l'octet près (compatible IS-MCTS / Forks)."""
        cont_copy = [
            tuple(item) if isinstance(item, list) else item for item in self._continuation
        ]
        return GameState(self.cfg, _raw_buf=bytearray(self._buf), _continuation=cont_copy)

    def raw_used_bytes(self) -> bytes:
        return bytes(self._buf[: _Mem.USED_BYTES])

    # ------------------------------------------------------------------
    # Initialisation d'une nouvelle partie v7.0
    # ------------------------------------------------------------------
    def _init_board(self) -> None:
        cfg = self.cfg
        n = cfg.n_players

        self.tour = 1
        self.step = STEP_1_2_DEAL
        self._buf[_Mem.COORDONNATEUR] = 0
        self.paravents_ouverts = False
        self.triggers_lit = 0

        # Parcelles Forêt (dotation selon cfg.profil_piste, 0 Souche)
        for r in range(n):
            for p in range(1, cfg.p_max + 1):
                self.set_parcel_arbres_souches(r, p, cfg.dotation_arbres[p - 1], 0)

        # Tuiles de Synergie en frontière (Mode 2+)
        if cfg.mode >= 2:
            for slot_idx in range(2 * n):
                self.set_lisiere_tile_state(slot_idx, LISIERE_UNCONSTRUCTED, 0)

        # Réglette des Tactiques 1..6 fixe
        for rank_idx in range(TRACK_LEN):
            self.set_tactique_at_rank(rank_idx, rank_idx + 1)

        # Machines : départ décalé canonique (Bulldozer en p=2 / Abatteuse en p=3)
        for r in range(n):
            self.set_machine_pos_status(
                r, MACHINE_ABATTEUSE, ABATTEUSE_INIT_PARCEL, MACHINE_STATUS_NORMAL
            )
            self.set_machine_pos_status(
                r, MACHINE_BULLDOZER, BULLDOZER_INIT_PARCEL, MACHINE_STATUS_NORMAL
            )

        # Dotation finie de 4 Sabotages ordinaires (INV-04) :
        # 3J -> 2 au sac / 2 au Dépôt ; 4–6J -> 1 au sac / 3 au Dépôt
        init_sab_bag = 2 if n == 3 else 1
        init_sab_depot = MAX_SABOTAGES_FINIS - init_sab_bag
        self.sabotage_deck_count = init_sab_bag
        self.sabotage_pending_count = 0
        self.depot_sabotage_stock = init_sab_depot
        self.depot_insects = 0
        self.reshuffle_count = 0
        self.rebuild_and_shuffle_machine_deck(increment_reshuffle=False)

    # ------------------------------------------------------------------
    # Utilitaires internes nibble / 2-bit
    # ------------------------------------------------------------------
    @staticmethod
    def _parcel_idx(r: int, p: int) -> int:
        assert 0 <= r < MAX_N, f"rayon hors bornes : {r}"
        assert 1 <= p <= MAX_P, f"profondeur hors bornes : {p}"
        return r * MAX_P + (p - 1)

    def _get_nibble(self, base: int, idx: int) -> int:
        b = self._buf[base + (idx >> 1)]
        return (b >> 4) & 0x0F if (idx & 1) else (b & 0x0F)

    def _set_nibble(self, base: int, idx: int, val: int) -> None:
        assert 0 <= val <= 0x0F, f"valeur nibble hors bornes : {val}"
        pos = base + (idx >> 1)
        b = self._buf[pos]
        if idx & 1:
            self._buf[pos] = (b & 0x0F) | (val << 4)
        else:
            self._buf[pos] = (b & 0xF0) | val

    def _get_crumb(self, base: int, idx: int) -> int:
        b = self._buf[base + (idx >> 2)]
        shift = (idx & 3) * 2
        return (b >> shift) & 0x03

    def _set_crumb(self, base: int, idx: int, val: int) -> None:
        assert 0 <= val <= 0x03, f"valeur 2-bit hors bornes : {val}"
        pos = base + (idx >> 2)
        shift = (idx & 3) * 2
        self._buf[pos] = (self._buf[pos] & ~(0x03 << shift)) | (val << shift)

    # ------------------------------------------------------------------
    # Accesseurs globaux de tour et contrôle
    # ------------------------------------------------------------------
    @property
    def tour(self) -> int:
        return self._buf[_Mem.TOUR]

    @tour.setter
    def tour(self, val: int) -> None:
        assert 1 <= val <= 16
        self._buf[_Mem.TOUR] = val

    @property
    def step(self) -> int:
        return self._buf[_Mem.STEP]

    @step.setter
    def step(self, val: int) -> None:
        assert 0 <= val <= 255
        self._buf[_Mem.STEP] = val

    @property
    def coordonnateur(self) -> int:
        """Toujours 0 en v7.0 (retrait du Coordonnateur ; conservé pour compatibilité d'API)."""
        return self._buf[_Mem.COORDONNATEUR]

    @coordonnateur.setter
    def coordonnateur(self, seat: int) -> None:
        assert 0 <= seat < self.cfg.n_players
        self._buf[_Mem.COORDONNATEUR] = seat

    @property
    def paravents_ouverts(self) -> bool:
        return bool(self._buf[_Mem.FLAGS] & _FLAG_PARAVENTS_OUVERTS)

    @paravents_ouverts.setter
    def paravents_ouverts(self, opened: bool) -> None:
        if opened:
            self._buf[_Mem.FLAGS] |= _FLAG_PARAVENTS_OUVERTS
        else:
            self._buf[_Mem.FLAGS] &= ~_FLAG_PARAVENTS_OUVERTS

    @property
    def step2_locked(self) -> bool:
        return bool(self._buf[_Mem.FLAGS] & _FLAG_STEP2_LOCKED)

    @step2_locked.setter
    def step2_locked(self, locked: bool) -> None:
        if locked:
            self._buf[_Mem.FLAGS] |= _FLAG_STEP2_LOCKED
        else:
            self._buf[_Mem.FLAGS] &= ~_FLAG_STEP2_LOCKED

    @property
    def repousse_finale_applied(self) -> bool:
        return bool(self._buf[_Mem.FLAGS] & _FLAG_REPOUSSE_APPLIED)

    @repousse_finale_applied.setter
    def repousse_finale_applied(self, applied: bool) -> None:
        if applied:
            self._buf[_Mem.FLAGS] |= _FLAG_REPOUSSE_APPLIED
        else:
            self._buf[_Mem.FLAGS] &= ~_FLAG_REPOUSSE_APPLIED

    @property
    def post_early_victory(self) -> bool:
        """Vrai uniquement après franchissement d'une victoire anticipée en mode poursuite Tour 8."""
        return bool(self._buf[_Mem.FLAGS] & _FLAG_POST_EARLY_VICTORY)

    @post_early_victory.setter
    def post_early_victory(self, active: bool) -> None:
        if active:
            self._buf[_Mem.FLAGS] |= _FLAG_POST_EARLY_VICTORY
        else:
            self._buf[_Mem.FLAGS] &= ~_FLAG_POST_EARLY_VICTORY

    def record_early_closure_snapshot(
        self,
        *,
        tour_fin: int,
        cause_code: int,
        score_arbres: int,
        arbres_communs: int,
        arbres_repousse: int,
    ) -> None:
        """Enregistre sans muter le plateau l'instantané exact du jeu édité lors de la 1re victoire anticipée."""
        assert self.cfg.early_end_min_tour() <= tour_fin <= 7
        assert cause_code in (EARLY_CLOSURE_SOMMEIL, EARLY_CLOSURE_EVEIL)
        assert 0 <= score_arbres <= 255
        assert 0 <= arbres_communs <= 255
        assert 0 <= arbres_repousse <= 255
        self._buf[_Mem.EARLY_CLOSURE_TOUR] = tour_fin
        self._buf[_Mem.EARLY_CLOSURE_CAUSE] = cause_code
        self._buf[_Mem.EARLY_CLOSURE_ARBRES] = score_arbres
        self._buf[_Mem.EARLY_CLOSURE_COMM4_ARBRES] = arbres_communs
        self._buf[_Mem.EARLY_CLOSURE_REPOUSSE] = arbres_repousse

    def get_early_closure_snapshot(self) -> tuple[int, int, int, int, int] | None:
        """Retourne `(tour_fin, cause_code, score_arbres, arbres_communs, arbres_repousse)` ou `None`."""
        t_fin = self._buf[_Mem.EARLY_CLOSURE_TOUR]
        if t_fin == 0:
            return None
        return (
            t_fin,
            self._buf[_Mem.EARLY_CLOSURE_CAUSE],
            self._buf[_Mem.EARLY_CLOSURE_ARBRES],
            self._buf[_Mem.EARLY_CLOSURE_COMM4_ARBRES],
            self._buf[_Mem.EARLY_CLOSURE_REPOUSSE],
        )

    @property
    def tour_marker_tilted(self) -> bool:
        """Vrai si le marqueur de Tour est incliné à 90° (≥ 1 frappe réelle percée ce tour, INV-11)."""
        return bool(self._buf[_Mem.TRANS_V7_FLAGS] & 0x02)

    def set_tour_marker_tilted(self, tilted: bool) -> None:
        if tilted:
            self._buf[_Mem.TRANS_V7_FLAGS] |= 0x02
        else:
            self._buf[_Mem.TRANS_V7_FLAGS] &= ~0x02

    @property
    def triggers_lit(self) -> int:
        return self._buf[_Mem.TRIGGERS_LIT]

    @triggers_lit.setter
    def triggers_lit(self, mask: int) -> None:
        assert 0 <= mask <= 0xFF
        self._buf[_Mem.TRIGGERS_LIT] = mask

    def light_trigger(self, case_num: int) -> None:
        """Allume l'icône de la Piste-horloge `1..6` (INV-10)."""
        assert 1 <= case_num <= TRACK_LEN
        if self.cfg.mode < 2:
            return
        if case_num == TRIG_INSECTE and not self.cfg.has_insectes_peuple:
            return
        self._buf[_Mem.TRIGGERS_LIT] |= 1 << (case_num - 1)

    def is_trigger_lit(self, case_num: int) -> bool:
        assert 1 <= case_num <= TRACK_LEN
        return bool(self._buf[_Mem.TRIGGERS_LIT] & (1 << (case_num - 1)))

    def clear_trigger(self, case_num: int) -> None:
        assert 1 <= case_num <= TRACK_LEN
        self._buf[_Mem.TRIGGERS_LIT] &= ~(1 << (case_num - 1))

    # ------------------------------------------------------------------
    # Dépôt de Sabotage (4 Sabotages finis, 2 places, Insecte G13 persistant)
    # ------------------------------------------------------------------
    @property
    def depot_sabotage_stock(self) -> int:
        return self._buf[_Mem.DEPOT_STATE] & 0x0F

    @depot_sabotage_stock.setter
    def depot_sabotage_stock(self, val: int) -> None:
        assert 0 <= val <= MAX_SABOTAGES_FINIS
        cur = self._buf[_Mem.DEPOT_STATE]
        self._buf[_Mem.DEPOT_STATE] = (cur & 0xF0) | val

    @property
    def depot_insects(self) -> int:
        return (self._buf[_Mem.DEPOT_STATE] >> 4) & 0x0F

    @depot_insects.setter
    def depot_insects(self, val: int) -> None:
        assert 0 <= val <= DEPOT_CAP
        if val > 0 and not self.cfg.has_insectes_peuple:
            return
        cur = self._buf[_Mem.DEPOT_STATE]
        self._buf[_Mem.DEPOT_STATE] = (cur & 0x0F) | (val << 4)

    def list_defenders_on_depot(self) -> list[tuple[int, int]]:
        """Retourne les `(seat, def_idx)` actuellement posés sur le Dépôt de Sabotage."""
        out: list[tuple[int, int]] = []
        lo = _LOC_DEPOT_BASE
        hi = _LOC_DEPOT_BASE + DEPOT_CAP
        for s in range(self.cfg.n_players):
            for d in (0, 1):
                raw = self.get_player_def_loc_raw(s, d)
                if lo <= raw < hi:
                    out.append((s, d))
        return out

    def count_depot_defenders(self) -> int:
        return len(self.list_defenders_on_depot())

    def get_depot_total_occupancy(self) -> int:
        return min(DEPOT_CAP, self.count_depot_defenders() + self.depot_insects)

    def get_depot_last_placer(self) -> tuple[int, int] | None:
        raw = self._buf[_Mem.TRANS_DEPOT_LAST_PLACER]
        if raw == 0:
            return None
        idx = raw - 1
        return idx // 2, idx % 2

    def set_depot_last_placer(self, seat: int, def_idx: int) -> None:
        self._buf[_Mem.TRANS_DEPOT_LAST_PLACER] = 1 + seat * 2 + def_idx

    def clear_depot_last_placer(self) -> None:
        self._buf[_Mem.TRANS_DEPOT_LAST_PLACER] = 0

    def place_defender_depot(self, seat: int, def_idx: int, face: int) -> None:
        """Pose un Défenseur sur une place libre du Dépôt de Sabotage (INV-04 / INV-15)."""
        assert face in (FACE_REFLEXION, FACE_DEFINITIF)
        assert self.depot_sabotage_stock >= 1, "Dépôt de Sabotage vide"
        self.remove_player_defender(seat, def_idx)
        assert self.get_depot_total_occupancy() < DEPOT_CAP, "Dépôt de Sabotage déjà plein (2/2)"
        # Trouver un emplacement libre 0 ou 1
        used_0 = any(
            self.get_player_def_loc_raw(s, d) == _LOC_DEPOT_BASE
            for s in range(self.cfg.n_players)
            for d in (0, 1)
        )
        raw_slot = _LOC_DEPOT_BASE + (1 if used_0 else 0)
        self.set_player_def_loc_raw(seat, def_idx, raw_slot)
        self.set_defender_couche(seat, def_idx, False)
        self.set_depot_last_placer(seat, def_idx)
        if def_idx == 1:
            self.set_player_def2_definitif(seat, face == FACE_DEFINITIF)

    # ------------------------------------------------------------------
    # Accesseurs Parcelles Forêt & Routes Forestières
    # ------------------------------------------------------------------
    def _assert_active_parcel(self, r: int, p: int) -> int:
        assert 0 <= r < self.cfg.n_players, f"rayon invalide {r}"
        assert 1 <= p <= self.cfg.p_max, f"parcelle invalide {p}"
        return r * MAX_P + (p - 1)

    def get_parcel_arbres(self, r: int, p: int) -> int:
        idx = self._assert_active_parcel(r, p)
        return (self._buf[_Mem.FORET_ARBRES_SOUCHES + idx] >> 4) & 0x0F

    def get_parcel_souches(self, r: int, p: int) -> int:
        idx = self._assert_active_parcel(r, p)
        return self._buf[_Mem.FORET_ARBRES_SOUCHES + idx] & 0x0F

    def set_parcel_arbres_souches(self, r: int, p: int, arbres: int, souches: int) -> None:
        idx = self._assert_active_parcel(r, p)
        assert 0 <= arbres <= 15 and 0 <= souches <= 15
        self._buf[_Mem.FORET_ARBRES_SOUCHES + idx] = (arbres << 4) | souches

    def is_route_forestiere(self, r: int, p: int) -> bool:
        idx = self._assert_active_parcel(r, p)
        return self._buf[_Mem.FORET_ARBRES_SOUCHES + idx] == 0

    def get_parcel_insectes(self, r: int, p: int) -> int:
        idx = self._assert_active_parcel(r, p)
        return self._buf[_Mem.FORET_INSECTES + idx]

    def set_parcel_insectes(self, r: int, p: int, count: int) -> None:
        idx = self._assert_active_parcel(r, p)
        assert 0 <= count <= 255
        self._buf[_Mem.FORET_INSECTES + idx] = count

    def get_parcel_piege(self, r: int, p: int) -> int:
        idx = self._assert_active_parcel(r, p)
        return self._get_crumb(_Mem.FORET_PIEGES, idx)

    def set_parcel_piege(self, r: int, p: int, state_val: int) -> None:
        idx = self._assert_active_parcel(r, p)
        assert state_val in (PIEGE_AUCUN, PIEGE_ACTIF)
        self._set_crumb(_Mem.FORET_PIEGES, idx, state_val)

    def ray_has_personal_trap(self, ray: int) -> bool:
        """Vrai si l'unique Piège personnel du rayon `ray` est actuellement posé en forêt (INV-09)."""
        assert 0 <= ray < self.cfg.n_players
        for p in range(1, self.cfg.p_max + 1):
            if self.get_parcel_piege(ray, p) == PIEGE_ACTIF:
                return True
        return False

    def get_parcel_defenseurs(self, r: int, p: int) -> int:
        idx = self._assert_active_parcel(r, p)
        return self._get_nibble(_Mem.FORET_DEFENSEURS, idx)

    def set_parcel_defenseurs(self, r: int, p: int, count: int) -> None:
        idx = self._assert_active_parcel(r, p)
        assert 0 <= count <= 15
        self._set_nibble(_Mem.FORET_DEFENSEURS, idx, count)

    def get_parcel_nid(self, r: int, p: int) -> tuple[int, bool]:
        idx = self._assert_active_parcel(r, p)
        target_loc = idx + 1
        for m_idx in range(NUM_NIDS):
            raw = self._buf[_Mem.NIDS_STATE + m_idx]
            if (raw & 0x7F) == target_loc:
                return m_idx + 1, bool(raw & 0x80)
        return 0, False

    def get_parcel_nid_encoded(self, r: int, p: int) -> int:
        m_num, active = self.get_parcel_nid(r, p)
        if m_num == 0:
            return 0
        return m_num | (0x80 if active else 0)

    def set_parcel_nid(self, r: int, p: int, m_num: int, active_ce_tour: bool = False) -> None:
        idx = self._assert_active_parcel(r, p)
        assert 1 <= m_num <= NUM_NIDS
        existing, _ = self.get_parcel_nid(r, p)
        assert existing in (0, m_num), "1 seul Nid maximum par parcelle"
        self._buf[_Mem.NIDS_STATE + (m_num - 1)] = (idx + 1) | (0x80 if active_ce_tour else 0)

    def clear_nid(self, m_num: int) -> None:
        assert 1 <= m_num <= NUM_NIDS
        self._buf[_Mem.NIDS_STATE + (m_num - 1)] = 0

    def set_nid_activated(self, m_num: int, active_ce_tour: bool) -> None:
        assert 1 <= m_num <= NUM_NIDS
        raw = self._buf[_Mem.NIDS_STATE + (m_num - 1)]
        assert (raw & 0x7F) != 0, "Nid absent du plateau"
        self._buf[_Mem.NIDS_STATE + (m_num - 1)] = (raw & 0x7F) | (0x80 if active_ce_tour else 0)

    def get_nid_position(self, m_num: int) -> tuple[int, int, bool] | None:
        assert 1 <= m_num <= NUM_NIDS
        raw = self._buf[_Mem.NIDS_STATE + (m_num - 1)]
        loc = raw & 0x7F
        if loc == 0:
            return None
        p_idx = loc - 1
        return p_idx // MAX_P, (p_idx % MAX_P) + 1, bool(raw & 0x80)

    def count_total_insects_on_board(self) -> int:
        """Total physique d'Insectes en jeu (parcelles + rangs 1–6 + Dépôt G13, INV-17)."""
        if not self.cfg.has_insectes_peuple:
            return 0
        total = self.depot_insects
        for r in range(self.cfg.n_players):
            for p in range(1, self.cfg.p_max + 1):
                total += self.get_parcel_insectes(r, p)
        for c in range(1, TRACK_LEN + 1):
            total += self.get_bugs_at_case(c)
        return total

    # Navigation sur rayon en sautant les Routes Forestières
    def next_non_razed_towards_heart(self, r: int, from_p: int) -> int | None:
        assert 0 <= r < self.cfg.n_players
        assert 0 <= from_p <= self.cfg.p_max
        for cand in range(from_p + 1, self.cfg.p_max + 1):
            if not self.is_route_forestiere(r, cand):
                return cand
        return None

    def next_non_razed_towards_border(self, r: int, from_p: int) -> int | None:
        assert 0 <= r < self.cfg.n_players
        assert 1 <= from_p <= self.cfg.p_max + 1
        for cand in range(from_p - 1, 0, -1):
            if not self.is_route_forestiere(r, cand):
                return cand
        return None

    def first_non_razed_from_border(self, r: int) -> int | None:
        return self.next_non_razed_towards_heart(r, 0)

    def last_non_razed_parcel(self, r: int) -> int | None:
        return self.next_non_razed_towards_border(r, self.cfg.p_max + 1)

    def total_arbres_rayon(self, r: int) -> int:
        return sum(self.get_parcel_arbres(r, p) for p in range(1, self.cfg.p_max + 1))

    def total_arbres_plateau(self) -> int:
        return sum(self.total_arbres_rayon(r) for r in range(self.cfg.n_players))

    def total_arbres_communs_plateau(self) -> int:
        parcels = self.cfg.common_4_parcels
        return sum(
            self.get_parcel_arbres(r, p)
            for r in range(self.cfg.n_players)
            for p in parcels
        )

    def total_power_tokens_plateau(self) -> int:
        total = 0
        for r in range(self.cfg.n_players):
            for mt in (MACHINE_ABATTEUSE, MACHINE_BULLDOZER):
                pos, st, _ = self.get_machine_pos_status(r, mt)
                if st != MACHINE_STATUS_RETIRED and pos > 0:
                    r_tok, _ = self.get_machine_tokens(r, mt)
                    total += r_tok
        return total

    def total_blue_tokens_plateau(self) -> int:
        total = 0
        for r in range(self.cfg.n_players):
            for mt in (MACHINE_ABATTEUSE, MACHINE_BULLDOZER):
                pos, st, _ = self.get_machine_pos_status(r, mt)
                if st != MACHINE_STATUS_RETIRED and pos > 0:
                    _, b_tok = self.get_machine_tokens(r, mt)
                    total += b_tok
        return total

    # ------------------------------------------------------------------
    # Suivi individuel des Défenseurs 1 & 2 + Posture Debout / Couché (INV-09)
    # ------------------------------------------------------------------
    def get_player_def_loc_raw(self, seat: int, def_idx: int) -> int:
        assert 0 <= seat < self.cfg.n_players
        assert def_idx in (0, 1)
        return self._buf[_Mem.PLAYER_DEF_LOC + seat * 2 + def_idx]

    def set_player_def_loc_raw(self, seat: int, def_idx: int, raw_loc: int) -> None:
        assert 0 <= seat < self.cfg.n_players
        assert def_idx in (0, 1)
        assert 0 <= raw_loc <= 255
        self._buf[_Mem.PLAYER_DEF_LOC + seat * 2 + def_idx] = raw_loc

    def is_player_def2_definitif(self, seat: int) -> bool:
        assert 0 <= seat < self.cfg.n_players
        return bool(self._buf[_Mem.PLAYER_DEF2_DEF_MASK] & (1 << seat))

    def set_player_def2_definitif(self, seat: int, is_definitif: bool) -> None:
        assert 0 <= seat < self.cfg.n_players
        if is_definitif:
            self._buf[_Mem.PLAYER_DEF2_DEF_MASK] |= 1 << seat
        else:
            self._buf[_Mem.PLAYER_DEF2_DEF_MASK] &= ~(1 << seat)

    def is_defender_couche(self, seat: int, def_idx: int) -> bool:
        """Vrai si le Défenseur `(seat, def_idx)` est couché à plat (FORET, ROUTE, REVE résolu ou WAITING)."""
        assert 0 <= seat < self.cfg.n_players and def_idx in (0, 1)
        raw = self.get_player_def_loc_raw(seat, def_idx)
        if raw == _LOC_WAITING:
            return True
        if _LOC_REVE_ACTIVATION_CONSUMED_BASE <= raw < _LOC_DEPOT_BASE:
            return True
        mask = self._buf[_Mem.TRANS_DEF_COUCHE_MASK] | (
            self._buf[_Mem.TRANS_DEF_COUCHE_MASK + 1] << 8
        )
        return bool(mask & (1 << (seat * 2 + def_idx)))

    def set_defender_couche(self, seat: int, def_idx: int, couche: bool) -> None:
        """Définit le bit de posture (0=DEBOUT, 1=COUCHE) pour `(seat, def_idx)`."""
        assert 0 <= seat < self.cfg.n_players and def_idx in (0, 1)
        bit = 1 << (seat * 2 + def_idx)
        mask = self._buf[_Mem.TRANS_DEF_COUCHE_MASK] | (
            self._buf[_Mem.TRANS_DEF_COUCHE_MASK + 1] << 8
        )
        if couche:
            mask |= bit
        else:
            mask &= ~bit
        self._buf[_Mem.TRANS_DEF_COUCHE_MASK] = mask & 0xFF
        self._buf[_Mem.TRANS_DEF_COUCHE_MASK + 1] = (mask >> 8) & 0xFF

    def set_parcel_defenders_posture(self, ray: int, p: int, *, couche: bool) -> int:
        """Met tous les Défenseurs suivis de `(ray, p)` dans la posture demandée. Retourne le nombre changé."""
        changed = 0
        for s, d in self.list_defenders_on_parcel(ray, p):
            if self.is_defender_couche(s, d) != couche:
                self.set_defender_couche(s, d, couche)
                changed += 1
        return changed

    def count_standing_defenders_on_parcel(self, ray: int, p: int) -> int:
        """Nombre de Défenseurs encore DEBOUT sur `(ray, p)` (Piège d'accalmie, INV-09)."""
        cnt = 0
        for s, d in self.list_defenders_on_parcel(ray, p):
            if not self.is_defender_couche(s, d):
                cnt += 1
        return cnt

    def decode_def_loc(self, raw_loc: int) -> tuple[str, int, int, int]:
        """Décode une localisation brute en (kind, a, b, c)."""
        if raw_loc == _LOC_HAND:
            return ("HAND", 0, 0, 0)
        if raw_loc == _LOC_WAITING:
            return ("WAITING", 0, 0, 0)
        if raw_loc == _LOC_IMPASSE:
            return ("IMPASSE", 0, 0, 0)
        if _LOC_FORET_BASE <= raw_loc < _LOC_LISIERE_BASE:
            p_idx = raw_loc - _LOC_FORET_BASE
            return ("FORET", p_idx // MAX_P, (p_idx % MAX_P) + 1, 0)
        if _LOC_LISIERE_BASE <= raw_loc < _LOC_REVE_ACTIVATION_BASE:
            return ("LISIERE", raw_loc - _LOC_LISIERE_BASE, 0, 0)
        if _LOC_REVE_ACTIVATION_BASE <= raw_loc < _LOC_REVE_ACTIVATION_CONSUMED_BASE:
            return ("REVE_ACTIVATION", (raw_loc - _LOC_REVE_ACTIVATION_BASE) + 1, 0, 0)
        if _LOC_REVE_ACTIVATION_CONSUMED_BASE <= raw_loc < _LOC_DEPOT_BASE:
            return (
                "REVE_ACTIVATION_CONSUMED",
                (raw_loc - _LOC_REVE_ACTIVATION_CONSUMED_BASE) + 1,
                0,
                0,
            )
        if _LOC_DEPOT_BASE <= raw_loc < _LOC_WAITING:
            return ("DEPOT", raw_loc - _LOC_DEPOT_BASE, 0, 0)
        if _LOC_ROUTE_BASE <= raw_loc < _LOC_ROUTE_BASE + NUM_PARCELS:
            p_idx = raw_loc - _LOC_ROUTE_BASE
            return ("ROUTE", p_idx // MAX_P, (p_idx % MAX_P) + 1, 0)
        return ("IMPASSE", 0, 0, 0)

    def mark_defender_waiting(self, seat: int, def_idx: int) -> None:
        """Couche le Défenseur `(seat, def_idx)` « en attente » devant son propriétaire (INV-15)."""
        self.remove_player_defender(seat, def_idx)
        self.set_player_def_loc_raw(seat, def_idx, _LOC_WAITING)
        self.set_defender_couche(seat, def_idx, True)

    def list_waiting_defenders(self) -> list[tuple[int, int]]:
        out: list[tuple[int, int]] = []
        for s in range(self.cfg.n_players):
            for d in (0, 1):
                if self.get_player_def_loc_raw(s, d) == _LOC_WAITING:
                    out.append((s, d))
        return out

    def list_couche_defenders(
        self,
        *,
        include_foret: bool = True,
        include_reve: bool = True,
        include_waiting: bool = True,
        include_route: bool = True,
    ) -> list[tuple[int, int]]:
        """Retourne tous les `(seat, def_idx)` actuellement couchés selon les zones filtrées."""
        out: list[tuple[int, int]] = []
        for s in range(self.cfg.n_players):
            for d in (0, 1):
                raw = self.get_player_def_loc_raw(s, d)
                if raw in (_LOC_HAND, _LOC_IMPASSE):
                    continue
                kind, _, _, _ = self.decode_def_loc(raw)
                if kind == "WAITING" and include_waiting or kind == "REVE_ACTIVATION_CONSUMED" and include_reve or kind == "FORET" and include_foret and self.is_defender_couche(s, d) or kind == "ROUTE" and include_route and self.is_defender_couche(s, d):
                    out.append((s, d))
        return out

    def list_defenders_on_reve_case(
        self, case_1_6: int, *, standing_only: bool = False
    ) -> list[tuple[int, int]]:
        assert 1 <= case_1_6 <= TRACK_LEN
        act_raw = _LOC_REVE_ACTIVATION_BASE + (case_1_6 - 1)
        con_raw = _LOC_REVE_ACTIVATION_CONSUMED_BASE + (case_1_6 - 1)
        out: list[tuple[int, int]] = []
        for s in range(self.cfg.n_players):
            for d in (0, 1):
                raw = self.get_player_def_loc_raw(s, d)
                if raw == act_raw or (not standing_only and raw == con_raw):
                    out.append((s, d))
        return out

    def list_defenders_on_parcel(self, ray: int, p: int) -> list[tuple[int, int]]:
        target_raw = _LOC_FORET_BASE + self._parcel_idx(ray, p)
        out: list[tuple[int, int]] = []
        for s in range(self.cfg.n_players):
            for d in (0, 1):
                if self.get_player_def_loc_raw(s, d) == target_raw:
                    out.append((s, d))
        return out

    def list_standing_defenders_on_route(self, ray: int, p: int) -> list[tuple[int, int]]:
        """Retourne les `(seat, def_idx)` DEBOUT sur la Route Forestière `(ray, p)` (G7 Le Tapir)."""
        target_raw = _LOC_ROUTE_BASE + self._parcel_idx(ray, p)
        out: list[tuple[int, int]] = []
        for s in range(self.cfg.n_players):
            for d in (0, 1):
                if self.get_player_def_loc_raw(s, d) == target_raw and not self.is_defender_couche(
                    s, d
                ):
                    out.append((s, d))
        return out

    def remove_player_defender(self, seat: int, def_idx: int) -> None:
        """Retire proprement le Défenseur `(seat, def_idx)` de sa position actuelle vers la main."""
        raw = self.get_player_def_loc_raw(seat, def_idx)
        if raw == _LOC_HAND:
            return
        kind, a, b, _ = self.decode_def_loc(raw)
        if kind == "FORET":
            cur = self.get_parcel_defenseurs(a, b)
            assert cur >= 1
            self.set_parcel_defenseurs(a, b, cur - 1)
        elif kind == "LISIERE":
            st, nb = self.get_lisiere_tile_state(a)
            if nb >= 1:
                self.set_lisiere_tile_state(a, st, nb - 1)
        self.set_player_def_loc_raw(seat, def_idx, _LOC_HAND)
        self.set_defender_couche(seat, def_idx, False)
        if def_idx == 1:
            self.set_player_def2_definitif(seat, False)

    def place_defender_foret(
        self,
        seat: int,
        def_idx: int,
        r: int,
        p: int,
        face: int,
        *,
        couche: bool = False,
    ) -> None:
        assert not self.is_route_forestiere(r, p), "Pose interdite sur une Route Forestière"
        assert face in (FACE_REFLEXION, FACE_DEFINITIF)
        self.remove_player_defender(seat, def_idx)
        self.set_parcel_defenseurs(r, p, self.get_parcel_defenseurs(r, p) + 1)
        raw = _LOC_FORET_BASE + self._parcel_idx(r, p)
        self.set_player_def_loc_raw(seat, def_idx, raw)
        self.set_defender_couche(seat, def_idx, couche)
        if def_idx == 1:
            self.set_player_def2_definitif(seat, face == FACE_DEFINITIF)

    def place_defender_route_standing(self, seat: int, def_idx: int, r: int, p: int) -> None:
        """Pose un Défenseur DEBOUT sur la Route Forestière `(r, p)` (G7 Le Tapir v7.0)."""
        assert self.is_route_forestiere(r, p), "Un garde de Route exige une Route Forestière"
        self.remove_player_defender(seat, def_idx)
        raw = _LOC_ROUTE_BASE + self._parcel_idx(r, p)
        self.set_player_def_loc_raw(seat, def_idx, raw)
        self.set_defender_couche(seat, def_idx, False)
        if def_idx == 1:
            self.set_player_def2_definitif(seat, True)

    def flip_defender2_to_definitif_in_place(self, seat: int) -> None:
        raw = self.get_player_def_loc_raw(seat, 1)
        assert raw != _LOC_HAND, "2e Défenseur non posé"
        self.set_player_def2_definitif(seat, True)

    def can_recall_lisiere_slot(self, slot_idx: int) -> bool:
        """Vrai si la tuile construite `slot_idx` est une cible légale de rappel payant en Repousse."""
        if (
            self.cfg.mode < 2
            or not (0 <= slot_idx < 2 * self.cfg.n_players)
            or not self.cfg.enracinement_enabled
            or self.cfg.repousse_mode != REPOUSSE_MODE_PAID_2DEF
        ):
            return False
        st, _ = self.get_lisiere_tile_state(slot_idx)
        if st != LISIERE_CONSTRUCTED:
            return False
        if self.cfg.is_reve_recall_rank1_only:
            tid = self.cfg.lisiere_slots[slot_idx]
            fam, _, num = SYNERGY_META[tid]
            if fam == FAMILLE_REVE:
                return self.get_tactique_at_rank(0) == TILE_R_BASE + num
        return True

    def place_defender_lisiere_tile(
        self, seat: int, def_idx: int, lisiere_slot_idx: int, face: int
    ) -> None:
        assert self.cfg.mode >= 2, "Tuiles G/R/M interdites en Mode 1"
        assert 0 <= lisiere_slot_idx < 2 * self.cfg.n_players
        assert face in (FACE_REFLEXION, FACE_DEFINITIF)
        self.remove_player_defender(seat, def_idx)
        st, nb = self.get_lisiere_tile_state(lisiere_slot_idx)
        assert self.cfg.can_place_defender_on_lisiere_status(st), (
            "Tuile déjà enracinée ou indisponible"
        )
        if st == LISIERE_CONSTRUCTED:
            assert self.can_recall_lisiere_slot(lisiere_slot_idx), (
                "Rappel payant interdit : Rêve hors rang 1 en v7.4"
            )
        assert nb < 2, "Emplacement de frontière déjà plein (2 Défenseurs)"
        self.set_lisiere_tile_state(lisiere_slot_idx, st, nb + 1)
        self.set_player_def_loc_raw(seat, def_idx, _LOC_LISIERE_BASE + lisiere_slot_idx)
        self.set_defender_couche(seat, def_idx, False)
        if def_idx == 1:
            self.set_player_def2_definitif(seat, face == FACE_DEFINITIF)

    def count_reve_activation_defenders_at_case(self, case_1_6: int) -> int:
        assert 1 <= case_1_6 <= TRACK_LEN
        target_raw = _LOC_REVE_ACTIVATION_BASE + (case_1_6 - 1)
        cnt = 0
        for s in range(self.cfg.n_players):
            for d in (0, 1):
                if self.get_player_def_loc_raw(s, d) == target_raw:
                    cnt += 1
        return cnt

    def count_reve_activation_consumed_at_case(self, case_1_6: int) -> int:
        assert 1 <= case_1_6 <= TRACK_LEN
        target_raw = _LOC_REVE_ACTIVATION_CONSUMED_BASE + (case_1_6 - 1)
        cnt = 0
        for s in range(self.cfg.n_players):
            for d in (0, 1):
                if self.get_player_def_loc_raw(s, d) == target_raw:
                    cnt += 1
        return cnt

    def lay_down_all_defenders_on_reve(self, case_1_6: int) -> int:
        """Couche à plat tous les Défenseurs encore debout sur le Rêve `case_1_6` (INV-13)."""
        assert 1 <= case_1_6 <= TRACK_LEN
        src_raw = _LOC_REVE_ACTIVATION_BASE + (case_1_6 - 1)
        dst_raw = _LOC_REVE_ACTIVATION_CONSUMED_BASE + (case_1_6 - 1)
        laid = 0
        for s in range(self.cfg.n_players):
            for d in (0, 1):
                if self.get_player_def_loc_raw(s, d) == src_raw:
                    self.set_player_def_loc_raw(s, d, dst_raw)
                    self.set_defender_couche(s, d, True)
                    laid += 1
        return laid

    def place_defender_reve_standing(self, seat: int, def_idx: int, case_1_6: int) -> None:
        """Pose ou transfère un Défenseur DEBOUT sur le Rêve `case_1_6` (R1 / G11)."""
        assert 1 <= case_1_6 <= TRACK_LEN
        assert is_reve_code(self.get_tactique_at_rank(case_1_6 - 1)), "Aucun Rêve sur ce rang"
        self.remove_player_defender(seat, def_idx)
        self.set_player_def_loc_raw(seat, def_idx, _LOC_REVE_ACTIVATION_BASE + (case_1_6 - 1))
        self.set_defender_couche(seat, def_idx, False)
        if def_idx == 1:
            self.set_player_def2_definitif(seat, True)

    def place_defender_reve_activation(
        self, seat: int, case_1_6: int, face: int, *, def_idx: int = 1
    ) -> None:
        assert self.cfg.mode >= 2, "Activation des Rêves interdite en Mode 1"
        assert def_idx in (0, 1)
        assert 1 <= case_1_6 <= TRACK_LEN
        assert face in (FACE_REFLEXION, FACE_DEFINITIF)
        assert is_reve_code(self.get_tactique_at_rank(case_1_6 - 1)), (
            "Aucun Rêve présent sur cette case"
        )
        self.remove_player_defender(seat, def_idx)
        self.set_player_def_loc_raw(seat, def_idx, _LOC_REVE_ACTIVATION_BASE + (case_1_6 - 1))
        self.set_defender_couche(seat, def_idx, False)
        if def_idx == 1:
            self.set_player_def2_definitif(seat, face == FACE_DEFINITIF)

    def mark_defender_impasse(self, seat: int, def_idx: int, face: int) -> None:
        assert face in (FACE_REFLEXION, FACE_DEFINITIF)
        self.remove_player_defender(seat, def_idx)
        self.set_player_def_loc_raw(seat, def_idx, _LOC_IMPASSE)
        if def_idx == 1:
            self.set_player_def2_definitif(seat, face == FACE_DEFINITIF)

    # ------------------------------------------------------------------
    # Tuiles de Synergie en frontière (2N emplacements)
    # ------------------------------------------------------------------
    def get_lisiere_tile_state(self, slot_idx: int) -> tuple[int, int]:
        assert 0 <= slot_idx < NUM_SYNERGY_SLOTS
        nib = self._get_nibble(_Mem.LISIERE_TILES, slot_idx)
        return nib & 0x03, (nib >> 2) & 0x03

    def set_lisiere_tile_state(self, slot_idx: int, status: int, constructors: int) -> None:
        assert 0 <= slot_idx < NUM_SYNERGY_SLOTS
        assert 0 <= status <= 3 and 0 <= constructors <= 3
        self._set_nibble(_Mem.LISIERE_TILES, slot_idx, (constructors << 2) | status)

    def find_lisiere_slot_by_tile_id(self, tile_id: str) -> int | None:
        for idx, tid in enumerate(self.cfg.lisiere_slots):
            if tid == tile_id:
                return idx
        return None

    # ------------------------------------------------------------------
    # Piste-horloge des Gardiens 1..6 (une seule face, inclinaison 90°)
    # ------------------------------------------------------------------
    def get_gardien_at_case(self, case_1_6: int) -> tuple[int, bool]:
        """Retourne `(g_num 0..15, tilted_90: bool)` sur l'icône `1..6`."""
        assert 1 <= case_1_6 <= TRACK_LEN
        b = self._buf[_Mem.GARDIENS_PISTE + (case_1_6 - 1)]
        g_num = b & 0x0F
        if g_num == 0:
            return 0, False
        return g_num, bool(b & 0x10)

    def set_gardien_at_case(self, case_1_6: int, g_num: int, tilted: bool = False) -> None:
        assert 1 <= case_1_6 <= TRACK_LEN
        assert 0 <= g_num <= 15
        if g_num == 0:
            self._buf[_Mem.GARDIENS_PISTE + (case_1_6 - 1)] = 0
            return
        self._buf[_Mem.GARDIENS_PISTE + (case_1_6 - 1)] = g_num | (0x10 if tilted else 0)

    def is_gardien_tilted(self, case_1_6: int) -> bool:
        g_num, tilted = self.get_gardien_at_case(case_1_6)
        return g_num > 0 and tilted

    def set_gardien_tilted(self, case_1_6: int, tilted: bool) -> None:
        g_num, _ = self.get_gardien_at_case(case_1_6)
        if g_num > 0:
            self.set_gardien_at_case(case_1_6, g_num, tilted=tilted)

    def count_gardiens_on_track(self) -> int:
        """Nombre total de Gardiens en piste (droits ou inclinés, INV-11)."""
        if self.cfg.mode < 2:
            return 0
        cnt = 0
        for c in range(1, TRACK_LEN + 1):
            if self.get_gardien_at_case(c)[0] > 0:
                cnt += 1
        return cnt

    def count_rooted_gardiens(self) -> int:
        """Nombre total de tuiles Gardien retournées sur leur face Repousse autour de la table."""
        if self.cfg.mode < 2:
            return 0
        slots = self.cfg.lisiere_slots
        cnt = 0
        for idx in range(2 * self.cfg.n_players):
            if self._buf[_Mem.ROOTED_TILES + idx] != 0 and SYNERGY_META[slots[idx]][0] == FAMILLE_GARDIEN:
                cnt += 1
        return cnt

    def count_rooted_reves(self) -> int:
        """Nombre total de tuiles Rêve retournées sur leur face Repousse autour de la table."""
        if self.cfg.mode < 2:
            return 0
        slots = self.cfg.lisiere_slots
        cnt = 0
        for idx in range(2 * self.cfg.n_players):
            if self._buf[_Mem.ROOTED_TILES + idx] != 0 and SYNERGY_META[slots[idx]][0] == FAMILLE_REVE:
                cnt += 1
        return cnt

    def is_eveil_attempt_eligible(self) -> bool:
        """Vrai aux tours autorisés (`5..7` en v7.0, `1..7` en v7.3) si Mode >= 2, A >= 1 et hors post-clôture."""
        min_t = self.cfg.early_end_min_tour()
        return (
            not self.post_early_victory
            and self.cfg.mode >= 2
            and self.cfg.nb_animaux_sauvages >= 1
            and min_t <= self.tour <= 7
        )

    def is_eveil_gardiens_pattern_met(self) -> bool:
        """Vrai si la condition plateau + 0 percée de l'Éveil de la Forêt est réunie à cet instant."""
        if self.cfg.mode < 2 or self.cfg.nb_animaux_sauvages < 1:
            return False
        if self.tour_marker_tilted:
            return False
        req = self.cfg.nb_animaux_sauvages + 1
        if is_eveil_rooted_mode(self.cfg.early_end_mode):
            return self.count_rooted_gardiens() >= req
        return self.count_gardiens_on_track() >= req

    def is_eveil_gardiens_victory(self) -> bool:
        """Éveil de la Forêt (v7.0 : Tours 5–7 en piste ; v7.3 : Tours 1–7 en Repousse + 0 percée)."""
        if not self.is_eveil_attempt_eligible():
            return False
        return self.is_eveil_gardiens_pattern_met()

    # ------------------------------------------------------------------
    # Réglette des Tactiques / Rêves 1..6 & Insectes sur rangs 1..6
    # ------------------------------------------------------------------
    def get_tactique_at_rank(self, rank_0_5: int) -> int:
        assert 0 <= rank_0_5 < TRACK_LEN
        return self._buf[_Mem.TACTIQUES_PISTE_ID + rank_0_5]

    def set_tactique_at_rank(self, rank_0_5: int, code: int) -> None:
        assert 0 <= rank_0_5 < TRACK_LEN
        assert is_tactique_code(code) or is_reve_code(code)
        self._buf[_Mem.TACTIQUES_PISTE_ID + rank_0_5] = code

    def find_tactique_rank(self, code: int) -> int | None:
        for idx in range(TRACK_LEN):
            if self._buf[_Mem.TACTIQUES_PISTE_ID + idx] == code:
                return idx
        return None

    def get_bugs_at_case(self, case_1_6: int) -> int:
        assert 1 <= case_1_6 <= TRACK_LEN
        return self._buf[_Mem.PISTE_BUGS + (case_1_6 - 1)]

    def set_bugs_at_case(self, case_1_6: int, count: int) -> None:
        assert 1 <= case_1_6 <= TRACK_LEN
        assert 0 <= count <= 255
        self._buf[_Mem.PISTE_BUGS + (case_1_6 - 1)] = count

    # ------------------------------------------------------------------
    # Machines (ray 0..N-1, m_type 0=Abatteuse / 1=Bulldozer)
    # ------------------------------------------------------------------
    def _machine_idx(self, ray: int, m_type: int) -> int:
        assert 0 <= ray < self.cfg.n_players
        assert m_type in (MACHINE_ABATTEUSE, MACHINE_BULLDOZER)
        return ray * 2 + m_type

    def get_machine_pos_status(self, ray: int, m_type: int) -> tuple[int, int, bool]:
        idx = self._machine_idx(ray, m_type)
        b = self._buf[_Mem.MACHINE_POS_STATUS + idx]
        return b & 0x07, (b >> 3) & 0x03, bool(b & 0x20)

    def set_machine_pos_status(
        self, ray: int, m_type: int, pos: int, status: int, pending_ratissage: bool = False
    ) -> None:
        idx = self._machine_idx(ray, m_type)
        assert 0 <= pos <= self.cfg.p_max
        assert status in (MACHINE_STATUS_NORMAL, MACHINE_STATUS_RATISSAGE, MACHINE_STATUS_RETIRED)
        val = pos | (status << 3) | (0x20 if pending_ratissage else 0)
        self._buf[_Mem.MACHINE_POS_STATUS + idx] = val

    def get_machine_tokens(self, ray: int, m_type: int) -> tuple[int, int]:
        idx = self._machine_idx(ray, m_type)
        b = self._buf[_Mem.MACHINE_ROUGES_BLEUS + idx]
        return (b >> 4) & 0x0F, b & 0x0F

    def get_machine_effective_rouges(self, ray: int, m_type: int) -> int:
        r_tok, _ = self.get_machine_tokens(ray, m_type)
        return r_tok

    def set_machine_tokens(self, ray: int, m_type: int, rouges: int, bleus: int) -> None:
        idx = self._machine_idx(ray, m_type)
        assert 0 <= rouges <= 15 and 0 <= bleus <= 15
        self._buf[_Mem.MACHINE_ROUGES_BLEUS + idx] = (rouges << 4) | bleus

    def machines_on_parcel(self, ray: int, p: int) -> list[int]:
        out: list[int] = []
        for m_type in (MACHINE_ABATTEUSE, MACHINE_BULLDOZER):
            pos, st, _ = self.get_machine_pos_status(ray, m_type)
            if st != MACHINE_STATUS_RETIRED and pos == p:
                out.append(m_type)
        return out

    def count_ratissage_on_ray(self, ray: int) -> int:
        cnt = 0
        for mt in (MACHINE_ABATTEUSE, MACHINE_BULLDOZER):
            pos, st, _ = self.get_machine_pos_status(ray, mt)
            if st == MACHINE_STATUS_RATISSAGE and pos > 0:
                cnt += 1
        return cnt

    def is_sommeil_pattern_met(self) -> bool:
        """Vrai si la condition du Sommeil est réunie (v7.0/v7.3 : tête de piste ; v7.4 : Rêves en Repousse)."""
        req = self.cfg.sommeil_required_reves()
        if self.cfg.mode < 2 or req <= 0:
            return False
        if is_v7_4_early_end_mode(self.cfg.early_end_mode):
            return self.count_rooted_reves() >= req
        for i in range(req):
            if not is_reve_code(self.get_tactique_at_rank(i)):
                return False
        return True

    def is_sommeil_victory(self) -> bool:
        """Sommeil du Patron/Contremaître hors phase post-clôture (`5..7` en v7.0, `1..7` en v7.3/v7.4)."""
        min_t = self.cfg.early_end_min_tour()
        return not self.post_early_victory and min_t <= self.tour <= 7 and self.is_sommeil_pattern_met()

    # ------------------------------------------------------------------
    # Sac opaque (Machines, 4 Sabotages finis, 4 Écailles) & Mains secrètes
    # ------------------------------------------------------------------
    @property
    def deck_len(self) -> int:
        return self._buf[_Mem.DECK_LEN]

    @deck_len.setter
    def deck_len(self, val: int) -> None:
        assert 0 <= val <= 255
        self._buf[_Mem.DECK_LEN] = val

    @property
    def deck_cursor(self) -> int:
        return self._buf[_Mem.DECK_CURSOR]

    @deck_cursor.setter
    def deck_cursor(self, val: int) -> None:
        assert 0 <= val <= 255
        self._buf[_Mem.DECK_CURSOR] = val

    @property
    def sabotage_deck_count(self) -> int:
        return self._buf[_Mem.SABOTAGE_DECK_COUNT]

    @sabotage_deck_count.setter
    def sabotage_deck_count(self, val: int) -> None:
        assert 0 <= val <= MAX_SABOTAGES_FINIS
        self._buf[_Mem.SABOTAGE_DECK_COUNT] = val

    @property
    def sabotage_pending_count(self) -> int:
        return self._buf[_Mem.SABOTAGE_PENDING_COUNT]

    @sabotage_pending_count.setter
    def sabotage_pending_count(self, val: int) -> None:
        assert 0 <= val <= MAX_SABOTAGES_FINIS
        self._buf[_Mem.SABOTAGE_PENDING_COUNT] = val

    @property
    def ecaille_deck_count(self) -> int:
        return self._buf[_Mem.ECAILLE_COUNTS] & 0x0F

    @ecaille_deck_count.setter
    def ecaille_deck_count(self, val: int) -> None:
        assert 0 <= val <= MAX_ECAILLES
        cur = self._buf[_Mem.ECAILLE_COUNTS]
        self._buf[_Mem.ECAILLE_COUNTS] = (cur & 0xF0) | val

    @property
    def ecaille_pending_count(self) -> int:
        return (self._buf[_Mem.ECAILLE_COUNTS] >> 4) & 0x0F

    @ecaille_pending_count.setter
    def ecaille_pending_count(self, val: int) -> None:
        assert 0 <= val <= MAX_ECAILLES
        cur = self._buf[_Mem.ECAILLE_COUNTS]
        self._buf[_Mem.ECAILLE_COUNTS] = (cur & 0x0F) | (val << 4)

    def count_total_ecailles_in_play(self) -> int:
        """Total physique d'Écailles sorties de la réserve Reptile (sac + attente <= 4)."""
        return self.ecaille_deck_count + self.ecaille_pending_count

    def add_ecaille_to_bag(self, count: int = 1) -> int:
        assert count >= 1
        avail = max(0, MAX_ECAILLES - self.count_total_ecailles_in_play())
        added = min(count, avail)
        if added > 0:
            self.ecaille_pending_count += added
        return added

    @property
    def reshuffle_count(self) -> int:
        return self._buf[_Mem.RESHUFFLE_COUNT]

    @reshuffle_count.setter
    def reshuffle_count(self, val: int) -> None:
        assert 0 <= val <= 255
        self._buf[_Mem.RESHUFFLE_COUNT] = val

    def add_permanent_sabotage(self, count: int = 1, *, from_depot: bool = True) -> int:
        """Glisse jusqu'à `count` jetons Sabotage du Dépôt dans le sac (pile finie de 4, INV-04)."""
        assert count >= 1
        if from_depot:
            moved = min(count, self.depot_sabotage_stock)
            if moved <= 0:
                return 0
            self.depot_sabotage_stock -= moved
            self.sabotage_pending_count += moved
            return moved
        avail = max(
            0,
            MAX_SABOTAGES_FINIS - (self.sabotage_deck_count + self.sabotage_pending_count),
        )
        added = min(count, avail)
        if added > 0:
            self.sabotage_pending_count += added
            if self.depot_sabotage_stock >= added:
                self.depot_sabotage_stock -= added
        return added

    def rebuild_and_shuffle_machine_deck(self, *, increment_reshuffle: bool) -> None:
        """Reconstitue le sac opaque hors Ratissages/retirées + Sabotages + Écailles (+ Le Patron en v7.3)."""
        if increment_reshuffle:
            self.reshuffle_count += 1
        total_sabotages = min(
            MAX_SABOTAGES_FINIS, self.sabotage_deck_count + self.sabotage_pending_count
        )
        self.sabotage_deck_count = total_sabotages
        self.sabotage_pending_count = 0
        total_ecailles = min(MAX_ECAILLES, self.ecaille_deck_count + self.ecaille_pending_count)
        self.ecaille_deck_count = total_ecailles
        self.ecaille_pending_count = 0

        exp_seed = self.cfg.exp_seed
        rep_id = self.cfg.rep_id
        reshuffle_idx = self.reshuffle_count
        keyed_cards: list[tuple[int, int, int]] = []
        for r in range(self.cfg.n_players):
            for m_type in (MACHINE_ABATTEUSE, MACHINE_BULLDOZER):
                _, st, _ = self.get_machine_pos_status(r, m_type)
                if st == MACHINE_STATUS_NORMAL:
                    c_code = machine_card_code(r, m_type)
                    k_val = rand_u64(
                        exp_seed, rep_id, SRC_MACHINE_SHUFFLE, reshuffle_idx, c_code, 0
                    )
                    keyed_cards.append((k_val, c_code, 0))
        for sab_copy in range(total_sabotages):
            k_val = rand_u64(
                exp_seed, rep_id, SRC_MACHINE_SHUFFLE, reshuffle_idx, CARD_SABOTAGE, sab_copy
            )
            keyed_cards.append((k_val, CARD_SABOTAGE, sab_copy))
        for ec_copy in range(total_ecailles):
            k_val = rand_u64(
                exp_seed, rep_id, SRC_MACHINE_SHUFFLE, reshuffle_idx, CARD_ECAILLE, ec_copy
            )
            keyed_cards.append((k_val, CARD_ECAILLE, ec_copy))
        if self.cfg.patron_enabled:
            k_val = rand_u64(
                exp_seed, rep_id, SRC_MACHINE_SHUFFLE, reshuffle_idx, CARD_PATRON, 0
            )
            keyed_cards.append((k_val, CARD_PATRON, 0))

        keyed_cards.sort()
        shuffled = [c_code for _, c_code, _ in keyed_cards]
        self._store_deck_cards(shuffled)

    def _store_deck_cards(self, cards: list[int]) -> None:
        self.deck_len = len(cards)
        self.deck_cursor = 0
        for i in range(DECK_SLOTS_CAPACITY):
            code = cards[i] if i < len(cards) else CARD_NONE
            self._set_nibble(_Mem.DECK_CARDS, i, code)

    def draw_next_machine_card(self) -> int:
        if self.deck_cursor >= self.deck_len:
            return CARD_NONE
        assert self.deck_cursor < DECK_SLOTS_CAPACITY
        c = self._get_nibble(_Mem.DECK_CARDS, self.deck_cursor)
        self.deck_cursor += 1
        return c

    def draw_random_remaining_card(self, *, tour: int, entity_id: int, salt: int) -> int:
        """Pioche uniformément 1 jeton parmi ceux restant physiquement dans le sac opaque."""
        cur = self.deck_cursor
        dlen = self.deck_len
        rem = dlen - cur
        if rem <= 0:
            return CARD_NONE
        pick_off = (
            0
            if rem == 1
            else rand_below(
                rem, self.cfg.exp_seed, self.cfg.rep_id, SRC_MACHINE_SHUFFLE, tour, entity_id, salt
            )
        )
        pick_idx = cur + pick_off
        c = self._get_nibble(_Mem.DECK_CARDS, pick_idx)
        for shift in range(pick_idx, dlen - 1):
            nxt = self._get_nibble(_Mem.DECK_CARDS, shift + 1)
            self._set_nibble(_Mem.DECK_CARDS, shift, nxt)
        self._set_nibble(_Mem.DECK_CARDS, dlen - 1, CARD_NONE)
        self.deck_len = dlen - 1
        return c

    def return_card_to_deck(self, card_code: int) -> None:
        """Remet le 2e jeton regardé par l'Oiseau dans le sac opaque (INV-04)."""
        assert card_code != CARD_NONE
        if self.deck_cursor > 0:
            self.deck_cursor -= 1
            self._set_nibble(_Mem.DECK_CARDS, self.deck_cursor, card_code)
        elif self.deck_len < DECK_SLOTS_CAPACITY:
            self._set_nibble(_Mem.DECK_CARDS, self.deck_len, card_code)
            self.deck_len += 1

    def remove_machine_card_from_deck_if_present(self, card_code: int) -> bool:
        """Retire 1 occurrence de `card_code` de la partie restante du sac (déterminisation/Patron)."""
        cur = self.deck_cursor
        dlen = self.deck_len
        for idx in range(cur, dlen):
            if self._get_nibble(_Mem.DECK_CARDS, idx) == card_code:
                for shift in range(idx, dlen - 1):
                    nxt = self._get_nibble(_Mem.DECK_CARDS, shift + 1)
                    self._set_nibble(_Mem.DECK_CARDS, shift, nxt)
                self._set_nibble(_Mem.DECK_CARDS, dlen - 1, CARD_NONE)
                self.deck_len = dlen - 1
                return True
        return False

    def iter_hand_seats(self) -> tuple[int, ...]:
        """Indices des mains susceptibles de porter un jeton ce tour (`0..N-1` + slots virtuels actifs)."""
        out = list(range(self.cfg.n_players))
        if self.cfg.bonus_draw_mode != BONUS_DRAW_NONE:
            out.append(BONUS_SEAT)
        if self.cfg.patron_enabled:
            out.append(PATRON_EXTRA_SEAT)
        return tuple(out)

    def get_player_hand(self, seat: int) -> tuple[int, int, int, int, int]:
        assert 0 <= seat < self.cfg.n_players or seat in (BONUS_SEAT, PATRON_EXTRA_SEAT)
        pos = _Mem.PLAYER_HANDS + seat * 2
        u16 = self._buf[pos] | (self._buf[pos + 1] << 8)
        card = u16 & 0x0F
        d1 = (u16 >> 4) & 0x07
        d2 = (u16 >> 7) & 0x07
        lecture_m = (u16 >> 10) & 0x07
        bound_t = (u16 >> 13) & 0x07
        return card, d1, d2, lecture_m, bound_t

    def set_player_hand(
        self,
        seat: int,
        card: int,
        d1: int = 0,
        d2: int = 0,
        lecture_m: int = 0,
        bound_tactique: int = 0,
    ) -> None:
        assert 0 <= seat < self.cfg.n_players or seat in (BONUS_SEAT, PATRON_EXTRA_SEAT)
        assert 0 <= card <= 15
        assert 0 <= d1 <= 6 and 0 <= d2 <= 6 and 0 <= lecture_m <= 6
        assert 0 <= bound_tactique <= 6
        u16 = (
            card
            | (d1 << 4)
            | (d2 << 7)
            | (lecture_m << 10)
            | (bound_tactique << 13)
        )
        pos = _Mem.PLAYER_HANDS + seat * 2
        self._buf[pos] = u16 & 0xFF
        self._buf[pos + 1] = (u16 >> 8) & 0xFF

    # ------------------------------------------------------------------
    # Modificateurs transitoires de tour (remis à zéro systématiquement en 6.2)
    # ------------------------------------------------------------------
    def get_machine_turn_stats(self, ray: int, m_type: int) -> tuple[int, bool, bool]:
        idx = self._machine_idx(ray, m_type)
        nib = self._get_nibble(_Mem.TRANS_MACHINE_STATS, idx)
        return nib & 0x03, bool(nib & 0x04), bool(nib & 0x08)

    def set_machine_turn_stats(
        self, ray: int, m_type: int, damaged_count: int, gained_red: bool, attacked: bool
    ) -> None:
        idx = self._machine_idx(ray, m_type)
        capped_dmg = min(3, max(0, damaged_count))
        nib = capped_dmg | (0x04 if gained_red else 0) | (0x08 if attacked else 0)
        self._set_nibble(_Mem.TRANS_MACHINE_STATS, idx, nib)

    def has_reve_opened_this_turn(self, r_num: int) -> bool:
        assert 1 <= r_num <= 10
        mask = self._buf[_Mem.TRANS_REVE_OPENED_MASK] | (
            self._buf[_Mem.TRANS_REVE_OPENED_MASK + 1] << 8
        )
        return bool(mask & (1 << (r_num - 1)))

    def mark_reve_opened_this_turn(self, r_num: int) -> None:
        assert 1 <= r_num <= 10
        mask = self._buf[_Mem.TRANS_REVE_OPENED_MASK] | (
            self._buf[_Mem.TRANS_REVE_OPENED_MASK + 1] << 8
        )
        mask |= 1 << (r_num - 1)
        self._buf[_Mem.TRANS_REVE_OPENED_MASK] = mask & 0xFF
        self._buf[_Mem.TRANS_REVE_OPENED_MASK + 1] = (mask >> 8) & 0xFF

    def was_seat_cancelled_by_reve_this_turn(self, seat: int) -> bool:
        assert 0 <= seat <= PATRON_EXTRA_SEAT
        return bool(self._buf[_Mem.TRANS_CANCELLED_SEATS_MASK] & (1 << seat))

    def mark_seat_cancelled_by_reve_this_turn(self, seat: int) -> None:
        assert 0 <= seat <= PATRON_EXTRA_SEAT
        self._buf[_Mem.TRANS_CANCELLED_SEATS_MASK] |= 1 << seat

    def get_step2_pass_state(self) -> tuple[int, bool]:
        b = self._buf[_Mem.TRANS_STEP2_STATE]
        return b & 0x0F, bool(b & 0x10)

    def set_step2_pass_state(self, pass_idx: int, moved_in_pass: bool) -> None:
        assert 0 <= pass_idx <= 15
        keep_hi = self._buf[_Mem.TRANS_STEP2_STATE] & 0xE0
        self._buf[_Mem.TRANS_STEP2_STATE] = keep_hi | pass_idx | (0x10 if moved_in_pass else 0)

    def get_global_mod_seuil_turn(self) -> int:
        raw = self._buf[_Mem.TRANS_GLOBAL_SEUIL_MOD]
        return raw - 256 if raw >= 128 else raw

    def add_global_mod_seuil_turn(self, delta: int) -> None:
        cur = self.get_global_mod_seuil_turn() + delta
        assert -64 <= cur <= 63
        self._buf[_Mem.TRANS_GLOBAL_SEUIL_MOD] = cur & 0xFF

    def get_machine_seuil_mod_turn(self, ray: int, m_type: int) -> int:
        idx = self._machine_idx(ray, m_type)
        nib = self._get_nibble(_Mem.TRANS_MACHINE_SEUIL_MOD, idx)
        return nib - 16 if nib >= 8 else nib

    def add_machine_seuil_mod_turn(self, ray: int, m_type: int, delta: int) -> None:
        idx = self._machine_idx(ray, m_type)
        cur = max(-8, min(7, self.get_machine_seuil_mod_turn(ray, m_type) + delta))
        self._set_nibble(_Mem.TRANS_MACHINE_SEUIL_MOD, idx, cur & 0x0F)

    def get_parcel_seuil_mod_turn(self, r: int, p: int) -> int:
        idx = self._assert_active_parcel(r, p)
        raw = self._buf[_Mem.TRANS_PARCEL_SEUIL_MOD + idx]
        return raw - 256 if raw >= 128 else raw

    def add_parcel_seuil_mod_turn(self, r: int, p: int, delta: int) -> None:
        idx = self._assert_active_parcel(r, p)
        cur = max(-64, min(63, self.get_parcel_seuil_mod_turn(r, p) + delta))
        self._buf[_Mem.TRANS_PARCEL_SEUIL_MOD + idx] = cur & 0xFF

    def get_parcel_flags_turn(self, r: int, p: int) -> int:
        idx = self._assert_active_parcel(r, p)
        return self._buf[_Mem.TRANS_PARCEL_FLAGS + idx]

    def has_parcel_flag_turn(self, r: int, p: int, flag_mask: int) -> bool:
        return bool(self.get_parcel_flags_turn(r, p) & flag_mask)

    def set_parcel_flag_turn(self, r: int, p: int, flag_mask: int, active: bool = True) -> None:
        idx = self._assert_active_parcel(r, p)
        assert 0 <= flag_mask <= 0xFF
        cur = self._buf[_Mem.TRANS_PARCEL_FLAGS + idx]
        self._buf[_Mem.TRANS_PARCEL_FLAGS + idx] = (
            (cur | flag_mask) if active else (cur & ~flag_mask)
        )

    def has_used_once_per_turn(self, lock_idx: int) -> bool:
        assert 0 <= lock_idx < 64
        byte_pos = _Mem.TRANS_ONCE_PER_TURN + (lock_idx >> 3)
        return bool(self._buf[byte_pos] & (1 << (lock_idx & 7)))

    def mark_used_once_per_turn(self, lock_idx: int) -> None:
        assert 0 <= lock_idx < 64
        byte_pos = _Mem.TRANS_ONCE_PER_TURN + (lock_idx >> 3)
        self._buf[byte_pos] |= 1 << (lock_idx & 7)

    def has_slot_used_once_per_turn(self, slot_id: str) -> bool:
        return self.has_used_once_per_turn(slot_id_to_once_index(slot_id))

    def mark_slot_used_once_per_turn(self, slot_id: str) -> None:
        self.mark_used_once_per_turn(slot_id_to_once_index(slot_id))

    def has_gardien_opened_this_turn(self, case_1_6: int) -> bool:
        assert 1 <= case_1_6 <= TRACK_LEN
        return bool(self._buf[_Mem.TRANS_GARDIEN_OPENED_MASK] & (1 << (case_1_6 - 1)))

    def mark_gardien_opened_this_turn(self, case_1_6: int) -> None:
        assert 1 <= case_1_6 <= TRACK_LEN
        self._buf[_Mem.TRANS_GARDIEN_OPENED_MASK] |= 1 << (case_1_6 - 1)

    def was_seat_deviated_by_bug_this_turn(self, seat: int) -> bool:
        assert 0 <= seat <= PATRON_EXTRA_SEAT
        return bool(self._buf[_Mem.TRANS_BUG_DEVIATED_MASK] & (1 << seat))

    def mark_seat_deviated_by_bug_this_turn(self, seat: int) -> None:
        assert 0 <= seat <= PATRON_EXTRA_SEAT
        self._buf[_Mem.TRANS_BUG_DEVIATED_MASK] |= 1 << seat

    def _migrate_reve_defenders(self, src_rank_0_5: int, dst_rank_0_5: int) -> None:
        """Déplace tous les Défenseurs (debout + couchés) solidaires d'un Rêve (postures conservées)."""
        if src_rank_0_5 == dst_rank_0_5:
            return
        src_act = _LOC_REVE_ACTIVATION_BASE + src_rank_0_5
        dst_act = _LOC_REVE_ACTIVATION_BASE + dst_rank_0_5
        src_con = _LOC_REVE_ACTIVATION_CONSUMED_BASE + src_rank_0_5
        dst_con = _LOC_REVE_ACTIVATION_CONSUMED_BASE + dst_rank_0_5
        for s in range(self.cfg.n_players):
            for d in (0, 1):
                raw = self.get_player_def_loc_raw(s, d)
                if raw == src_act:
                    self.set_player_def_loc_raw(s, d, dst_act)
                elif raw == src_con:
                    self.set_player_def_loc_raw(s, d, dst_con)

    def move_reve_to_free_rank(self, src_rank_0_5: int, dst_rank_0_5: int) -> bool:
        """Glisse le Rêve de `src_rank_0_5` vers le rang libre (non-Rêve) `dst_rank_0_5`."""
        assert 0 <= src_rank_0_5 < TRACK_LEN and 0 <= dst_rank_0_5 < TRACK_LEN
        if src_rank_0_5 == dst_rank_0_5:
            return False
        code = self.get_tactique_at_rank(src_rank_0_5)
        if not is_reve_code(code) or is_reve_code(self.get_tactique_at_rank(dst_rank_0_5)):
            return False
        self.set_tactique_at_rank(dst_rank_0_5, code)
        self.set_tactique_at_rank(src_rank_0_5, src_rank_0_5 + 1)
        self._migrate_reve_defenders(src_rank_0_5, dst_rank_0_5)
        return True

    def slide_reve_1_free_left(self, rank_0_5: int) -> int | None:
        """Glisse le Rêve en `rank_0_5` vers `rank_0_5 - 1` UNIQUEMENT si ce rang est libre de Rêve."""
        assert 0 <= rank_0_5 < TRACK_LEN
        if rank_0_5 <= 0:
            return None
        if not is_reve_code(self.get_tactique_at_rank(rank_0_5)):
            return None
        if is_reve_code(self.get_tactique_at_rank(rank_0_5 - 1)):
            return None
        self.move_reve_to_free_rank(rank_0_5, rank_0_5 - 1)
        return rank_0_5 - 1

    def swap_tactique_ranks(self, rank_a: int, rank_b: int) -> None:
        """Échange les Rêves aux rangs `rank_a` et `rank_b` avec leurs Défenseurs (postures conservées)."""
        assert 0 <= rank_a < TRACK_LEN and 0 <= rank_b < TRACK_LEN
        if rank_a == rank_b:
            return
        code_a = self.get_tactique_at_rank(rank_a)
        code_b = self.get_tactique_at_rank(rank_b)
        self.set_tactique_at_rank(rank_a, code_b if is_reve_code(code_b) else (rank_a + 1))
        self.set_tactique_at_rank(rank_b, code_a if is_reve_code(code_a) else (rank_b + 1))
        act_a = _LOC_REVE_ACTIVATION_BASE + rank_a
        act_b = _LOC_REVE_ACTIVATION_BASE + rank_b
        con_a = _LOC_REVE_ACTIVATION_CONSUMED_BASE + rank_a
        con_b = _LOC_REVE_ACTIVATION_CONSUMED_BASE + rank_b
        for s in range(self.cfg.n_players):
            for d in (0, 1):
                raw = self.get_player_def_loc_raw(s, d)
                if raw == act_a:
                    self.set_player_def_loc_raw(s, d, act_b)
                elif raw == act_b:
                    self.set_player_def_loc_raw(s, d, act_a)
                elif raw == con_a:
                    self.set_player_def_loc_raw(s, d, con_b)
                elif raw == con_b:
                    self.set_player_def_loc_raw(s, d, con_a)

    # ------------------------------------------------------------------
    # Accessoires 3 + 3 épurés (H, M, O, E, R, I) & Repousse en frontière v7.0
    # ------------------------------------------------------------------
    def get_croc_parcel(self) -> tuple[int, int] | None:
        loc = self._buf[_Mem.CROC_LOC]
        if loc == 0:
            return None
        p_idx = loc - 1
        return p_idx // MAX_P, (p_idx % MAX_P) + 1

    def set_croc_parcel(self, ray: int, p: int) -> None:
        idx = self._assert_active_parcel(ray, p)
        assert not self.is_route_forestiere(ray, p), "Croc interdit sur Route Forestière"
        self._buf[_Mem.CROC_LOC] = idx + 1

    def clear_croc(self) -> None:
        self._buf[_Mem.CROC_LOC] = 0

    def has_machine_alteration(self, ray: int, m_type: int) -> bool:
        m_idx = self._machine_idx(ray, m_type)
        mask = self._buf[_Mem.MACHINE_ALTERATION_MASK] | (
            self._buf[_Mem.MACHINE_ALTERATION_MASK + 1] << 8
        )
        return bool(mask & (1 << m_idx))

    def set_machine_alteration(self, ray: int, m_type: int, active: bool) -> None:
        m_idx = self._machine_idx(ray, m_type)
        mask = self._buf[_Mem.MACHINE_ALTERATION_MASK] | (
            self._buf[_Mem.MACHINE_ALTERATION_MASK + 1] << 8
        )
        if active:
            mask |= 1 << m_idx
        else:
            mask &= ~(1 << m_idx)
        self._buf[_Mem.MACHINE_ALTERATION_MASK] = mask & 0xFF
        self._buf[_Mem.MACHINE_ALTERATION_MASK + 1] = (mask >> 8) & 0xFF

    def is_machine_etouffee_this_turn(self, ray: int, m_type: int) -> bool:
        m_idx = self._machine_idx(ray, m_type)
        mask = self._buf[_Mem.TRANS_MACHINE_ETOUFFEE_MASK] | (
            self._buf[_Mem.TRANS_MACHINE_ETOUFFEE_MASK + 1] << 8
        )
        return bool(mask & (1 << m_idx))

    def mark_machine_etouffee_this_turn(self, ray: int, m_type: int) -> None:
        m_idx = self._machine_idx(ray, m_type)
        mask = self._buf[_Mem.TRANS_MACHINE_ETOUFFEE_MASK] | (
            self._buf[_Mem.TRANS_MACHINE_ETOUFFEE_MASK + 1] << 8
        )
        mask |= 1 << m_idx
        self._buf[_Mem.TRANS_MACHINE_ETOUFFEE_MASK] = mask & 0xFF
        self._buf[_Mem.TRANS_MACHINE_ETOUFFEE_MASK + 1] = (mask >> 8) & 0xFF

    def was_seat_altered_this_turn(self, seat: int) -> bool:
        assert 0 <= seat <= PATRON_EXTRA_SEAT
        return bool(self._buf[_Mem.TRANS_ALTERED_SEATS_MASK] & (1 << seat))

    def mark_seat_altered_this_turn(self, seat: int) -> None:
        assert 0 <= seat <= PATRON_EXTRA_SEAT
        self._buf[_Mem.TRANS_ALTERED_SEATS_MASK] |= 1 << seat

    # Inspection du Patron (v7.3 : Cas A Visite ciblée ou Cas B Inspection générale surprise)
    @property
    def patron_case_this_turn(self) -> int:
        raw = self._buf[_Mem.TRANS_PATRON_INSPECTED_RAYS]
        if raw & 0x40:
            return PATRON_CASE_TARGETED
        if raw & 0x80:
            return PATRON_CASE_GENERAL
        return PATRON_CASE_NONE

    @property
    def inspected_rays_mask(self) -> int:
        return self._buf[_Mem.TRANS_PATRON_INSPECTED_RAYS] & 0x3F

    def is_ray_under_patron_inspection(self, ray: int) -> bool:
        assert 0 <= ray < self.cfg.n_players
        return bool(self.inspected_rays_mask & (1 << ray))

    @property
    def patron_drawer_seat(self) -> int | None:
        val = self._buf[_Mem.TRANS_PATRON_DRAWER_INFO] & 0x07
        return (val - 1) if val > 0 else None

    @property
    def patron_extracted_count(self) -> int:
        return (self._buf[_Mem.TRANS_PATRON_DRAWER_INFO] >> 3) & 0x03

    def set_patron_targeted_visit(
        self, seat_p: int, *, extracted_count: int, has_min_discarded_die: bool
    ) -> None:
        assert 0 <= seat_p < self.cfg.n_players
        assert 0 <= extracted_count <= 2
        self._buf[_Mem.TRANS_PATRON_INSPECTED_RAYS] = (1 << seat_p) | 0x40
        self._buf[_Mem.TRANS_PATRON_DRAWER_INFO] = (
            (seat_p + 1)
            | ((extracted_count & 0x03) << 3)
            | (0x20 if has_min_discarded_die else 0)
        )

    def set_patron_general_inspection(self) -> None:
        all_rays = (1 << self.cfg.n_players) - 1
        self._buf[_Mem.TRANS_PATRON_INSPECTED_RAYS] = all_rays | 0x80
        self._buf[_Mem.TRANS_PATRON_DRAWER_INFO] = 0

    def get_duel_state(self) -> tuple[int, int, int]:
        raw = self._buf[_Mem.DUEL_STATE]
        st = (raw >> 5) & 0x03
        loc = raw & 0x1F
        if st == DUEL_NONE or loc == 0:
            return (DUEL_NONE, 0, 0)
        p_idx = loc - 1
        return (st, p_idx // MAX_P, (p_idx % MAX_P) + 1)

    def set_duel_defi(self, ray: int, p: int) -> None:
        idx = self._assert_active_parcel(ray, p)
        assert not self.is_route_forestiere(ray, p), "Duel interdit sur Route Forestière"
        self._buf[_Mem.DUEL_STATE] = (DUEL_DEFI << 5) | (idx + 1)

    def set_duel_state_at(self, ray: int, p: int, face: int) -> None:
        idx = self._assert_active_parcel(ray, p)
        assert face in (DUEL_DEFI, DUEL_TERRITOIRE_TENU)
        assert not self.is_route_forestiere(ray, p), "Duel interdit sur Route Forestière"
        self._buf[_Mem.DUEL_STATE] = (face << 5) | (idx + 1)

    def flip_duel_to_territoire_tenu(self) -> bool:
        raw = self._buf[_Mem.DUEL_STATE]
        st = (raw >> 5) & 0x03
        loc = raw & 0x1F
        if st == DUEL_DEFI and loc != 0:
            self._buf[_Mem.DUEL_STATE] = (DUEL_TERRITOIRE_TENU << 5) | loc
            return True
        return False

    def flip_duel_to_defi(self) -> bool:
        raw = self._buf[_Mem.DUEL_STATE]
        st = (raw >> 5) & 0x03
        loc = raw & 0x1F
        if st == DUEL_TERRITOIRE_TENU and loc != 0:
            self._buf[_Mem.DUEL_STATE] = (DUEL_DEFI << 5) | loc
            return True
        return False

    def clear_duel(self) -> None:
        self._buf[_Mem.DUEL_STATE] = 0

    def is_duel_territoire_tenu_at(self, ray: int, p: int) -> bool:
        st, dr, dp = self.get_duel_state()
        return (
            st == DUEL_TERRITOIRE_TENU
            and dr == ray
            and dp == p
            and not self.is_route_forestiere(ray, p)
        )

    def get_humain_chaman_archetype(self, def_idx: int) -> int:
        assert def_idx in (0, 1)
        b = self._buf[_Mem.TRANS_HUMAIN_CHAMAN]
        return (b & 0x03) if def_idx == 0 else ((b >> 2) & 0x03)

    def set_humain_chaman_archetype(self, def_idx: int, archetype: int) -> None:
        assert def_idx in (0, 1)
        assert archetype in (CHAMAN_NONE, CHAMAN_TAMBOUR, CHAMAN_CHANT)
        if archetype == CHAMAN_NONE:
            self._buf[_Mem.TRANS_HUMAIN_CHAMAN] = 0
            return
        other = CHAMAN_CHANT if archetype == CHAMAN_TAMBOUR else CHAMAN_TAMBOUR
        if def_idx == 0:
            self._buf[_Mem.TRANS_HUMAIN_CHAMAN] = archetype | (other << 2)
        else:
            self._buf[_Mem.TRANS_HUMAIN_CHAMAN] = other | (archetype << 2)

    def is_chant_on_reve_case(self, case_1_6: int, *, standing_only: bool = False) -> bool:
        seat_h = self.cfg.seat_of_peuple("H")
        if seat_h is None or not self.cfg.accessories_enabled:
            return False
        act_raw = _LOC_REVE_ACTIVATION_BASE + (case_1_6 - 1)
        con_raw = _LOC_REVE_ACTIVATION_CONSUMED_BASE + (case_1_6 - 1)
        for d in (0, 1):
            if self.get_humain_chaman_archetype(d) == CHAMAN_CHANT:
                raw = self.get_player_def_loc_raw(seat_h, d)
                if raw == act_raw or (not standing_only and raw == con_raw):
                    return True
        return False

    def is_tambour_on_reve_case(self, case_1_6: int, *, standing_only: bool = False) -> bool:
        seat_h = self.cfg.seat_of_peuple("H")
        if seat_h is None or not self.cfg.accessories_enabled:
            return False
        act_raw = _LOC_REVE_ACTIVATION_BASE + (case_1_6 - 1)
        con_raw = _LOC_REVE_ACTIVATION_CONSUMED_BASE + (case_1_6 - 1)
        for d in (0, 1):
            if self.get_humain_chaman_archetype(d) == CHAMAN_TAMBOUR:
                raw = self.get_player_def_loc_raw(seat_h, d)
                if raw == act_raw or (not standing_only and raw == con_raw):
                    return True
        return False

    def get_humain_chamane_def_idx(self, archetype: int) -> int | None:
        """Retourne l'indice `0` ou `1` du pion Chamane `TAMBOUR` ou `CHANT` de `H`."""
        if self.cfg.seat_of_peuple("H") is None or not self.cfg.accessories_enabled:
            return None
        for d in (0, 1):
            if self.get_humain_chaman_archetype(d) == archetype:
                return d
        return None

    def list_chamane_forest_rays(self) -> tuple[int, ...]:
        """Rayons portant actuellement au moins un Chamane (`H`) en forêt."""
        seat_h = self.cfg.seat_of_peuple("H")
        if seat_h is None or not self.cfg.accessories_enabled:
            return ()
        rays: list[int] = []
        for d in (0, 1):
            kind, a, _, _ = self.decode_def_loc(self.get_player_def_loc_raw(seat_h, d))
            if kind == "FORET" and a not in rays:
                rays.append(a)
        return tuple(sorted(rays))

    def get_humain_tambour_parcel(self) -> tuple[int, int] | None:
        seat_h = self.cfg.seat_of_peuple("H")
        if seat_h is None or not self.cfg.accessories_enabled:
            return None
        for d in (0, 1):
            if self.get_humain_chaman_archetype(d) == CHAMAN_TAMBOUR:
                kind, a, b, _ = self.decode_def_loc(self.get_player_def_loc_raw(seat_h, d))
                if kind == "FORET":
                    return (a, b)
        return None

    def get_oiseau_chose_d2(self) -> bool:
        return bool(self._buf[_Mem.TRANS_V7_FLAGS] & 0x01)

    def set_oiseau_chose_d2(self, chose_d2: bool) -> None:
        if chose_d2:
            self._buf[_Mem.TRANS_V7_FLAGS] |= 0x01
        else:
            self._buf[_Mem.TRANS_V7_FLAGS] &= ~0x01

    def get_player_discarded_die(self, seat: int) -> int:
        """Retourne le dé écarté (1..6, ou 0 si aucun dé lancé / consommé par 2 extractions Patron)."""
        _, d1, d2, _, _ = self.get_player_hand(seat)
        if d1 == 0 or d2 == 0:
            return 0
        if seat in (BONUS_SEAT, PATRON_EXTRA_SEAT):
            return min(d1, d2)
        if self.paravents_ouverts and seat == self.patron_drawer_seat:
            if not (self._buf[_Mem.TRANS_PATRON_DRAWER_INFO] & 0x20):
                return 0
            return min(d1, d2)
        if seat == self.cfg.seat_of_peuple("O") and self.cfg.accessories_enabled:
            return d1 if self.get_oiseau_chose_d2() else d2
        return max(d1, d2)

    # Vigie sans polarité persistante (O, INV-16)
    def get_vigie_signal(self) -> tuple[bool, int, int, bool]:
        """Retourne `(active, kind, idx, locked)` de la Vigie sans polarité."""
        raw = self._buf[_Mem.VIGIE_STATE]
        active = bool(raw & 0x01)
        if not active:
            return (False, 0, 0, False)
        return (True, (raw >> 1) & 0x01, (raw >> 2) & 0x07, bool(raw & 0x20))

    def set_vigie_signal(
        self, active: bool, kind: int = VIGIE_KIND_RAY, idx: int = 0, *, locked: bool = False
    ) -> None:
        if not active:
            self._buf[_Mem.VIGIE_STATE] = 0
            return
        assert kind in (VIGIE_KIND_RAY, VIGIE_KIND_RANK)
        assert 0 <= idx < TRACK_LEN
        self._buf[_Mem.VIGIE_STATE] = 0x01 | (kind << 1) | (idx << 2) | (0x20 if locked else 0)

    def lock_vigie_signal(self) -> None:
        """Fige la Vigie lorsque O retourne son 2e pion sur Définitif (INV-03 / INV-16)."""
        raw = self._buf[_Mem.VIGIE_STATE]
        if raw & 0x01:
            self._buf[_Mem.VIGIE_STATE] = raw | 0x20

    # Repousse volontaire en frontière (INV-12 : verso visuel sans texte, irréversible, ne ferme jamais Sommeil)
    def is_slot_rooted(self, slot_idx: int) -> bool:
        assert 0 <= slot_idx < NUM_SYNERGY_SLOTS
        return self._buf[_Mem.ROOTED_TILES + slot_idx] != 0

    def is_tile_id_rooted(self, tile_id: str) -> bool:
        slot_idx = self.find_lisiere_slot_by_tile_id(tile_id)
        if slot_idx is None:
            return False
        return self.is_slot_rooted(slot_idx)

    def root_tile_on_frontier(self, slot_idx: int) -> None:
        """Retourne irréversiblement la tuile `slot_idx` sur sa frontière d'origine, face Repousse (INV-12)."""
        assert 0 <= slot_idx < 2 * self.cfg.n_players
        assert not self.is_slot_rooted(slot_idx), "Tuile déjà retournée en Repousse"
        self._buf[_Mem.ROOTED_TILES + slot_idx] = 1
        self.set_lisiere_tile_state(slot_idx, LISIERE_ROOTED, 0)

    def list_rooted_tiles(self) -> list[tuple[int, str, str, str, str]]:
        """Liste toutes les tuiles en Repousse : `(slot_idx, tile_id, motif, orig_peuple, vois_peuple)`."""
        if self.cfg.mode < 2:
            return []
        out: list[tuple[int, str, str, str, str]] = []
        for idx in range(2 * self.cfg.n_players):
            if self._buf[_Mem.ROOTED_TILES + idx] != 0:
                tid = self.cfg.lisiere_slots[idx]
                motif, orig, vois = TILE_REPOUSSE_SPEC[tid]
                out.append((idx, tid, motif, orig, vois))
        return out

    def reset_transient_modifiers(self) -> None:
        self._buf[_Mem.TRANSIENT_START : _Mem.TRANSIENT_END] = _ZERO_TRANSIENT_BYTES

    def cleanup_end_of_turn_6_2(self) -> None:
        """Ménage rapide de fin de tour 6.2 (INV-10 / INV-11) :
        - Retour en main des Défenseurs
        - Redressement droit des Gardiens en piste (inclinaison 90° effacée)
        - Effacement des modificateurs transitoires (redresse aussi les Ratissages Étouffés et le marqueur de Tour)
        - Préservation des Insectes (forêt, rangs 1..6, Dépôt 1/2), Pièges, Croc, Duel, Vigie (déverrouillée), Altérations et Repousses.
        """
        buf = self._buf
        buf[_Mem.TRIGGERS_LIT] = 0
        for c_off in range(TRACK_LEN):
            buf[_Mem.GARDIENS_PISTE + c_off] &= 0x0F  # Redresser droit tout Gardien incliné à 90°
        for m_off in range(NUM_NIDS):
            buf[_Mem.NIDS_STATE + m_off] &= 0x7F  # Effacer bit activé ce tour
        buf[_Mem.FORET_DEFENSEURS : _Mem.FORET_DEFENSEURS + 15] = _ZERO_15_BYTES
        buf[_Mem.PLAYER_DEF_LOC : _Mem.PLAYER_DEF_LOC + MAX_N * 2] = _ZERO_12_BYTES
        buf[_Mem.PLAYER_DEF2_DEF_MASK] = 0
        buf[_Mem.PLAYER_HANDS : _Mem.PLAYER_HANDS + (MAX_N + 2) * 2] = _ZERO_16_BYTES
        if self.cfg.mode >= 2:
            for b_off in range(NUM_SYNERGY_SLOTS // 2):
                buf[_Mem.LISIERE_TILES + b_off] &= 0x33  # Conserver statuts, RAZ constructeurs
        buf[_Mem.VIGIE_STATE] &= ~0x20  # Conserver la position de la Vigie en la déverrouillant pour le tour suivant
        buf[_Mem.FLAGS] &= ~(_FLAG_PARAVENTS_OUVERTS | _FLAG_STEP2_LOCKED)
        buf[_Mem.TRANSIENT_START : _Mem.TRANSIENT_END] = _ZERO_TRANSIENT_BYTES

    # ------------------------------------------------------------------
    # Isolation stricte Public / Privé : get_observation(seat_id)
    # ------------------------------------------------------------------
    def get_observation(self, seat_id: int) -> PlayerObservation:
        """Construit une vue immuable strictement isolée sur snapshot 384B assaini en O(1)."""
        n = self.cfg.n_players
        assert 0 <= seat_id < n
        masked = bytearray(self._buf)
        # Purge totale de l'ordre futur du sac opaque
        masked[_Mem.DECK_CARDS : _Mem.DECK_CARDS + (DECK_SLOTS_CAPACITY // 2)] = _ZERO_DECK_BYTES
        seat_o = self.cfg.seat_of_peuple("O")
        # Purge stricte des mains et dés adverses (ainsi que des slots virtuels) tant que les paravents sont fermés
        if not (masked[_Mem.FLAGS] & _FLAG_PARAVENTS_OUVERTS):
            for s in range(MAX_N + 2):
                if s == seat_id:
                    continue
                hp = _Mem.PLAYER_HANDS + s * 2
                has_c = (masked[hp] & 0x0F) != CARD_NONE and (
                    s < n or s in (BONUS_SEAT, PATRON_EXTRA_SEAT)
                )
                if has_c:
                    masked[hp] = 0xFF
                    masked[hp + 1] = 0xFF
                else:
                    masked[hp] = 0
                    masked[hp + 1] = 0
            if seat_o is not None and seat_id != seat_o:
                masked[_Mem.TRANS_V7_FLAGS] &= ~0x01
        return PlayerObservation(seat_id, self.cfg, bytes(masked))
