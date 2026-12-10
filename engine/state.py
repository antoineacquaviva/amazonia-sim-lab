"""État de jeu déterministe scellé sur bytearray(384) et vue isolée PlayerObservation (Cœur V9.0 actif / V8.1 & V8.0 préservés)."""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass
from typing import Any, ClassVar, NamedTuple

from engine.rng import SRC_MACHINE_SHUFFLE, shuffle_deterministic

__all__ = (
    "ABATTEUSE_INIT_PARCEL",
    "ANIMAUX_SAUVAGES",
    "BAG_CAPACITY",
    "BONUS_DICE_ENTITY_ID",
    "BUF_CAPACITY",
    "BULLDOZER_INIT_PARCEL",
    "CAMPEMENT_CAP",
    "CANONICAL_ARBRES_PAR_RAYON",
    "CANONICAL_DOTATION",
    "CANONICAL_PROFIL_PISTE",
    "CANONICAL_P_MAX",
    "CARD_ECAILLE",
    "CARD_NONE",
    "CARD_PATRON",
    "CARD_SABOTAGE",
    "CARD_SABOTEUR_BASE",
    "CHAMAN_CHANT",
    "CHAMAN_NONE",
    "CHAMAN_TAMBOUR",
    "DEFAULT_ALTERATIONS_CAP",
    "DEFAULT_ESSAIM_CAP",
    "DEF_LOC_SABOTEUR_PARAVENT",
    "DEF_LOC_SABOTEUR_SAC",
    "DEPOT_CAP",
    "DISCARD_CAPACITY",
    "DUEL_ACTIF",
    "DUEL_DEFI",
    "DUEL_NONE",
    "DUEL_TERRITOIRE_TENU",
    "EARLY_CLOSURE_EVEIL",
    "EARLY_CLOSURE_NONE",
    "EARLY_CLOSURE_SOMMEIL",
    "EARLY_CLOSURE_SOMMEIL_AND_EVEIL",
    "FACE_DEFINITIF",
    "FACE_REFLEXION",
    "FACE_VIDE",
    "FAMILLE_CROISSANCE",
    "FAMILLE_GARDIEN",
    "FAMILLE_REVE",
    "FUMEE_CIGARE_V8_FIXE",
    "FUMEE_CIGARE_V9_EVOLUTIVE",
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
    "MARKER_MACHINE_TOKEN",
    "MARKER_NONE",
    "MARKER_PATRON_DIE",
    "MARKER_PATRON_TOKEN",
    "MATRICE_PAIRES",
    "MAX_N",
    "MAX_P",
    "MIN_FREE_RESERVE_BYTES",
    "PATRON_CASE_GENERAL",
    "PATRON_CASE_NONE",
    "PATRON_CASE_TARGETED",
    "PEUPLES_ONIRIQUES",
    "PEUPLES_ORDER",
    "PEUPLE_DRAW_PRIORITY",
    "PEUPLE_TO_ID",
    "PIEGE_ACTIF",
    "PIEGE_AUCUN",
    "PROFIL_PISTE_P5_12233",
    "PROFIL_PISTE_SPECS",
    "RULES_PRESETS",
    "RULES_PRESET_V8_0",
    "RULES_PRESET_V8_1",
    "RULES_PRESET_V9_0",
    "STATE_BUF_SIZE",
    "STEP_0_SETUP",
    "STEP_1_2_DEAL",
    "STEP_1_3_DICE",
    "STEP_1_4_VIGIE",
    "STEP_2_1_DEF1",
    "STEP_2_2_DEF2",
    "STEP_3_1_CONSTRUCT",
    "STEP_3_2_REVEAL",
    "STEP_4_1_ENGAGEMENT",
    "STEP_4_2_NIDS",
    "STEP_4_2_SABOTAGES",
    "STEP_4_3_ESSAIM",
    "STEP_4_4_REVES",
    "STEP_5_1_ATTACKS",
    "STEP_5_1_TACTIQUES",
    "STEP_5_3_END_CHECK",
    "STEP_6_1_ACCALMIE",
    "STEP_6_1_ENRACINEMENT",
    "STEP_6_2_BILAN",
    "STEP_6_2_EVOLUTION",
    "STEP_6_3_END_TURN",
    "STEP_6_3_MENAGE",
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
    "V9_CASE_TO_TRIG",
    "V9_COL_EVOLUTION",
    "V9_COL_EVOLUTION_3_TACTIQUES",
    "V9_GARDIEN_TRIGGER",
    "V9_TACTIC_ENFONCEMENT",
    "V9_TACTIC_INCURSION",
    "V9_TACTIC_PILONNAGE",
    "V9_TACTIC_REVERS",
    "V9_TRIG_ENTRAIDE",
    "V9_TRIG_FURTIVITE",
    "V9_TRIG_PARADE",
    "V9_TRIG_TO_CASES",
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
    "act_of_tour",
    "bonus_draws_for_tour",
    "code_to_tile_id",
    "col_advances_towards_heart",
    "col_has_seuil_plus_one",
    "get_layout_report",
    "is_reve_code",
    "is_saboteur_card",
    "is_tactique_code",
    "machine_card_code",
    "saboteur_card_code",
    "slot_id_to_once_index",
    "tile_id_to_code",
    "unpack_machine_card",
    "unpack_saboteur_card",
    "v9_col_advances_towards_heart",
    "v9_col_has_seuil_plus_one",
    "v9_col_tactic_at",
    "v9_gardien_trigger_of_tile",
    "v9_tactic_advances_towards_heart",
    "v9_tactic_has_seuil_plus_one",
)

STATE_BUF_SIZE: int = 384  # 6 lignes de cache de 64 octets
BUF_CAPACITY: int = STATE_BUF_SIZE
MIN_FREE_RESERVE_BYTES: int = 32
MAX_N: int = 6
MAX_P: int = 5
NUM_PARCELS: int = MAX_N * MAX_P  # 30
NUM_SYNERGY_SLOTS: int = 2 * MAX_N  # 12
NUM_MACHINES: int = 2 * MAX_N  # 12
NUM_NIDS: int = 5
TRACK_LEN: int = 6
BAG_CAPACITY: int = 24  # Max théorique V8 : 12 Machines + 6 Sabotages + 1 Patron = 19 <= 24
DISCARD_CAPACITY: int = 24

# Châssis canonique V8.0 (P5_12233 : 1-2-2-3-3, 11×N)
PROFIL_PISTE_P5_12233: str = "P5_12233"
PROFIL_PISTE_SPECS: dict[str, tuple[int, ...]] = {
    PROFIL_PISTE_P5_12233: (1, 2, 2, 3, 3),
}
CANONICAL_PROFIL_PISTE: str = PROFIL_PISTE_P5_12233
CANONICAL_P_MAX: int = 5
CANONICAL_DOTATION: tuple[int, ...] = PROFIL_PISTE_SPECS[CANONICAL_PROFIL_PISTE]
CANONICAL_ARBRES_PAR_RAYON: int = sum(CANONICAL_DOTATION)  # 11
BULLDOZER_INIT_PARCEL: int = 2
ABATTEUSE_INIT_PARCEL: int = 3

DEFAULT_ALTERATIONS_CAP: int = 3
DEFAULT_ESSAIM_CAP: int = 5
CAMPEMENT_CAP: int = 2
DEPOT_CAP: int = CAMPEMENT_CAP

# Ordre universel fixe des Peuples en V8 (§ 1.3) : M -> R -> H -> E -> I -> O
PEUPLES_ORDER: tuple[str, ...] = ("M", "R", "H", "E", "I", "O")
PEUPLE_DRAW_PRIORITY: dict[str, int] = {"M": 0, "R": 1, "H": 2, "E": 3, "I": 4, "O": 5}
# Identifiants fixes de flux RNG par Peuple (invariants aux rotations et miroirs chiraux)
PEUPLE_TO_ID: dict[str, int] = {"M": 0, "R": 1, "O": 2, "H": 3, "E": 4, "I": 5}
BONUS_DICE_ENTITY_ID: int = 6

ANIMAUX_SAUVAGES: frozenset[str] = frozenset(("M", "R", "O"))
PEUPLES_ONIRIQUES: frozenset[str] = frozenset(("H", "E"))

FAMILLE_GARDIEN: str = "GARDIEN"
FAMILLE_REVE: str = "REVE"
FAMILLE_CROISSANCE: str = "CROISSANCE"

# Icônes de La Piste des Gardiens (§ 5.4)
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

# Déclencheurs V9.0 (3 déclencheurs × 2 emplacements = cases 1..6 sur La Piste des Gardiens)
V9_TRIG_PARADE: int = 1
V9_TRIG_FURTIVITE: int = 2
V9_TRIG_ENTRAIDE: int = 3

V9_TRIG_TO_CASES: dict[int, tuple[int, int]] = {
    V9_TRIG_PARADE: (1, 2),
    V9_TRIG_FURTIVITE: (3, 4),
    V9_TRIG_ENTRAIDE: (5, 6),
}

V9_CASE_TO_TRIG: dict[int, int] = {
    1: V9_TRIG_PARADE,
    2: V9_TRIG_PARADE,
    3: V9_TRIG_FURTIVITE,
    4: V9_TRIG_FURTIVITE,
    5: V9_TRIG_ENTRAIDE,
    6: V9_TRIG_ENTRAIDE,
}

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


@dataclass(frozen=True, slots=True)
class TactiqueSpec:
    """Spécification immuable d'une colonne de La fumée du cigare (1..6, § 4.2)."""

    code: int
    tile_id: str
    nom_officiel: str
    cibles: tuple[str, ...]
    avancee: int
    gain_rouge: int
    mod_seuil: int
    debordement: str  # "AUCUN" | "HORAIRE" | "ANTIHORAIRE"
    est_ratissage_profil: bool = False


FUMEE_CIGARE_V8_FIXE: str = "FUMEE_CIGARE_V8_FIXE"

TACTIQUES_SPEC: dict[int, TactiqueSpec] = {
    1: TactiqueSpec(1, "T1", "Enfoncement", ("SUR_PLACE",), 1, 0, 0, "AUCUN", False),
    2: TactiqueSpec(2, "T2", "Incursion (↻)", ("DEVANT",), 1, 0, 0, "HORAIRE", False),
    3: TactiqueSpec(3, "T3", "Revers", ("DERRIERE",), 0, 0, 1, "AUCUN", False),
    4: TactiqueSpec(4, "T4", "Pilonnage", ("SUR_PLACE",), 0, 0, 1, "AUCUN", False),
    5: TactiqueSpec(5, "T5", "Incursion (↺)", ("DEVANT",), 1, 0, 0, "ANTIHORAIRE", False),
    6: TactiqueSpec(6, "T6", "Pilonnage", ("SUR_PLACE",), 0, 0, 1, "AUCUN", False),
}


def col_has_seuil_plus_one(col_1_6: int) -> bool:
    """Vrai en colonnes 3, 4 et 6 (Revers, Pilonnages : +1 au Seuil, § 4.3)."""
    return col_1_6 in (3, 4, 6)


def col_advances_towards_heart(col_1_6: int) -> bool:
    """Vrai en colonnes 1, 2 et 5 (Enfoncement, Incursions : avancée +1 hors Dernier Rempart initial, § 4.2)."""
    return col_1_6 in (1, 2, 5)


FUMEE_CIGARE_V9_EVOLUTIVE: str = "FUMEE_CIGARE_V9_EVOLUTIVE"

V9_TACTIC_ENFONCEMENT: str = "ENFONCEMENT"
V9_TACTIC_INCURSION: str = "INCURSION"
V9_TACTIC_PILONNAGE: str = "PILONNAGE"
V9_TACTIC_REVERS: str = "REVERS"

# Grille canonique V9 (§ 4.2) : (face_initiale, face_finale) par colonne 1..6
V9_COL_EVOLUTION: dict[int, tuple[str, str]] = {
    1: (V9_TACTIC_ENFONCEMENT, V9_TACTIC_INCURSION),
    2: (V9_TACTIC_ENFONCEMENT, V9_TACTIC_INCURSION),
    3: (V9_TACTIC_INCURSION, V9_TACTIC_PILONNAGE),
    4: (V9_TACTIC_INCURSION, V9_TACTIC_PILONNAGE),
    5: (V9_TACTIC_PILONNAGE, V9_TACTIC_REVERS),
    6: (V9_TACTIC_REVERS, V9_TACTIC_PILONNAGE),
}

# Sonde Option B à 3 tactiques (sans Enfoncement : 4 Incursions init. -> 4 Pilonnages finaux)
V9_COL_EVOLUTION_3_TACTIQUES: dict[int, tuple[str, str]] = {
    1: (V9_TACTIC_INCURSION, V9_TACTIC_PILONNAGE),
    2: (V9_TACTIC_INCURSION, V9_TACTIC_PILONNAGE),
    3: (V9_TACTIC_INCURSION, V9_TACTIC_PILONNAGE),
    4: (V9_TACTIC_INCURSION, V9_TACTIC_PILONNAGE),
    5: (V9_TACTIC_PILONNAGE, V9_TACTIC_REVERS),
    6: (V9_TACTIC_REVERS, V9_TACTIC_INCURSION),
}

# Déclencheur unique imprimé sur chaque Gardien G1..G15 dans le Canon V9.0-Blanc (Esprit du gouverneur)
V9_GARDIEN_TRIGGER: dict[str, int] = {
    "G1": V9_TRIG_PARADE,
    "G2": V9_TRIG_FURTIVITE,
    "G3": V9_TRIG_PARADE,
    "G4": V9_TRIG_ENTRAIDE,
    "G5": V9_TRIG_FURTIVITE,
    "G6": V9_TRIG_ENTRAIDE,
    "G7": V9_TRIG_PARADE,
    "G8": V9_TRIG_PARADE,
    "G9": V9_TRIG_FURTIVITE,
    "G10": V9_TRIG_FURTIVITE,
    "G11": V9_TRIG_ENTRAIDE,
    "G12": V9_TRIG_ENTRAIDE,
    "G13": V9_TRIG_PARADE,
    "G14": V9_TRIG_FURTIVITE,
    "G15": V9_TRIG_ENTRAIDE,
}


def v9_gardien_trigger_of_tile(tile_id: str) -> int:
    return V9_GARDIEN_TRIGGER[tile_id]


def v9_col_tactic_at(col_1_6: int, is_flipped: bool, *, three_tactics: bool = False) -> str:
    table = V9_COL_EVOLUTION_3_TACTIQUES if three_tactics else V9_COL_EVOLUTION
    init_t, final_t = table[col_1_6]
    return final_t if is_flipped else init_t


def v9_tactic_has_seuil_plus_one(tactic: str) -> bool:
    return tactic in (V9_TACTIC_PILONNAGE, V9_TACTIC_REVERS)


def v9_tactic_advances_towards_heart(tactic: str) -> bool:
    return tactic in (V9_TACTIC_ENFONCEMENT, V9_TACTIC_INCURSION)


def v9_col_has_seuil_plus_one(
    col_1_6: int, is_flipped: bool = False, *, three_tactics: bool = False
) -> bool:
    return v9_tactic_has_seuil_plus_one(
        v9_col_tactic_at(col_1_6, is_flipped, three_tactics=three_tactics)
    )


def v9_col_advances_towards_heart(
    col_1_6: int, is_flipped: bool = False, *, three_tactics: bool = False
) -> bool:
    return v9_tactic_advances_towards_heart(
        v9_col_tactic_at(col_1_6, is_flipped, three_tactics=three_tactics)
    )


def act_of_tour(tour: int) -> int:
    """Retourne l'Acte V8 (1 = Confrontation T1 ; 2 = Le Patron T2–5 ; 3 = L'Assaut T6–8, § 5.3)."""
    if tour <= 1:
        return 1
    if tour <= 5:
        return 2
    return 3


def bonus_draws_for_tour(tour: int) -> int:
    """Nombre de tirages bonus au Temps 1b : 1 aux Tours 1–5, 2 aux Tours 6–8 (§ 5.3)."""
    return 2 if tour >= 6 else 1


TILE_R_BASE: int = 100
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
    raise ValueError(f"Code colonne/Rêve inconnu : {code}")


def tile_id_to_code(tile_id: str) -> int:
    if tile_id.startswith("T") and len(tile_id) == 2 and tile_id[1].isdigit():
        c = int(tile_id[1])
        if 1 <= c <= 6:
            return c
    if tile_id.startswith("R") and tile_id[1:].isdigit():
        r = int(tile_id[1:])
        if 1 <= r <= 10:
            return TILE_R_BASE + r
    raise ValueError(f"Identifiant piste inconnu : {tile_id}")


def slot_id_to_once_index(slot_id: str) -> int:
    if slot_id.startswith("G"):
        return int(slot_id[1:]) - 1
    if slot_id.startswith("R"):
        return 15 + int(slot_id[1:]) - 1
    if slot_id.startswith("M"):
        return 25 + int(slot_id[1:]) - 1
    raise ValueError(f"Slot inconnu : {slot_id}")


# Constantes d'entités, jetons et étapes V8
MACHINE_ABATTEUSE: int = 0
MACHINE_BULLDOZER: int = 1
MACHINE_STATUS_NORMAL: int = 0
MACHINE_STATUS_RATISSAGE: int = 1  # Conservé à 0 occurrence en V8 pour compatibilité traces
MACHINE_STATUS_RETIRED: int = 2

MARKER_NONE: int = 0
MARKER_MACHINE_TOKEN: int = 1
MARKER_PATRON_TOKEN: int = 2
MARKER_PATRON_DIE: int = 3

PIEGE_AUCUN: int = 0
PIEGE_ACTIF: int = 1

FACE_VIDE: int = 0
FACE_REFLEXION: int = 1
FACE_DEFINITIF: int = 2

CHAMAN_NONE: int = 0
CHAMAN_TAMBOUR: int = 1
CHAMAN_CHANT: int = 2

DUEL_NONE: int = 0
DUEL_ACTIF: int = 1
DUEL_DEFI: int = DUEL_ACTIF
DUEL_TERRITOIRE_TENU: int = DUEL_ACTIF

VIGIE_KIND_RAY: int = 0

LISIERE_ABSENT: int = 0
LISIERE_UNCONSTRUCTED: int = 1
LISIERE_CONSTRUCTED: int = 2
LISIERE_ROOTED: int = 3

CARD_NONE: int = 0
CARD_SABOTAGE: int = 13
CARD_ECAILLE: int = 14  # Purgé en V8 (0 occurrence)
CARD_PATRON: int = 15
CARD_SABOTEUR_BASE: int = 20  # 20 + seat*2 + def_idx (codes 20..31) pour V9.0

DEF_LOC_SABOTEUR_SAC: int = 50
DEF_LOC_SABOTEUR_PARAVENT: int = 51

PATRON_CASE_NONE: int = 0
PATRON_CASE_TARGETED: int = 1
PATRON_CASE_GENERAL: int = 2

EARLY_CLOSURE_NONE: int = 0
EARLY_CLOSURE_SOMMEIL: int = 1
EARLY_CLOSURE_EVEIL: int = 2
EARLY_CLOSURE_SOMMEIL_AND_EVEIL: int = 3

RULES_PRESET_V9_0: str = "V9_0"
RULES_PRESET_V8_1: str = "V8_1"
RULES_PRESET_V8_0: str = "V8_0"
RULES_PRESETS: tuple[str, ...] = (RULES_PRESET_V9_0, RULES_PRESET_V8_1, RULES_PRESET_V8_0, "NONE")

# Séquence des 6 Étapes du tour V8 (§ 8) / 5 Étapes V9
STEP_0_SETUP: int = 10
STEP_1_2_DEAL: int = 12
STEP_1_3_DICE: int = 13
STEP_1_4_VIGIE: int = 14
STEP_2_1_DEF1: int = 21
STEP_2_2_DEF2: int = 22
STEP_3_1_CONSTRUCT: int = 31
STEP_4_1_ENGAGEMENT: int = 41
STEP_4_2_SABOTAGES: int = 42
STEP_4_3_ESSAIM: int = 43
STEP_4_4_REVES: int = 44
STEP_5_1_ATTACKS: int = 51
STEP_6_1_ACCALMIE: int = 61
STEP_6_2_BILAN: int = 62
STEP_6_3_MENAGE: int = 63
STEP_GAME_OVER: int = 99

# Alias rétro-compatibles de lecture d'étape
STEP_3_2_REVEAL: int = STEP_4_1_ENGAGEMENT
STEP_4_2_NIDS: int = STEP_4_3_ESSAIM
STEP_5_1_TACTIQUES: int = STEP_5_1_ATTACKS
STEP_5_3_END_CHECK: int = STEP_6_2_BILAN
STEP_6_1_ENRACINEMENT: int = STEP_6_1_ACCALMIE
STEP_6_2_EVOLUTION: int = STEP_6_2_BILAN
STEP_6_3_END_TURN: int = STEP_6_3_MENAGE


def machine_card_code(ray: int, m_type: int) -> int:
    return ray * 2 + m_type + 1


def unpack_machine_card(card: int) -> tuple[int, int]:
    assert 1 <= card <= 12, f"Code jeton Machine invalide : {card}"
    idx = card - 1
    return idx // 2, idx % 2


def saboteur_card_code(seat: int, def_idx: int) -> int:
    assert 0 <= seat < MAX_N and def_idx in (0, 1)
    return CARD_SABOTEUR_BASE + seat * 2 + def_idx


def is_saboteur_card(card: int) -> bool:
    return CARD_SABOTEUR_BASE <= card < CARD_SABOTEUR_BASE + MAX_N * 2


def unpack_saboteur_card(card: int) -> tuple[int, int]:
    assert is_saboteur_card(card), f"Code Défenseur saboteur invalide : {card}"
    idx = card - CARD_SABOTEUR_BASE
    return idx // 2, idx % 2


class _Layout:
    _cursor: int = 0
    _blocks: ClassVar[list[tuple[str, int, int]]] = []

    @classmethod
    def alloc(cls, size: int, name: str) -> int:
        off = cls._cursor
        cls._cursor += size
        cls._blocks.append((name, off, size))
        return off


class _Mem:
    """Disposition mémoire fixe 384 octets (6 lignes de cache CPU, mem_debt == 0)."""

    # 1. En-tête permanent & ressources en circuit fermé (29 octets)
    TOUR: int = _Layout.alloc(1, "TOUR")  # 1..8
    STEP: int = _Layout.alloc(1, "STEP")
    FLAGS: int = _Layout.alloc(1, "FLAGS")
    # bit0=paravents_ouverts, bit1=step2_locked, bit2=repousse_finale_applied,
    # bit3=post_early_victory, bit4=patron_in_game, bit5=act3_second_die_boxed, bit6=setup_done
    CAMPEMENT_STOCK: int = _Layout.alloc(1, "CAMPEMENT_STOCK")  # 0..5 Sabotages au Campement
    ALTERATION_RESERVE: int = _Layout.alloc(1, "ALTERATION_RESERVE")  # 0..3
    ESSAIM_RESERVE: int = _Layout.alloc(1, "ESSAIM_RESERVE")  # 0..5
    PERSONAL_TRAP_RES_MASK: int = _Layout.alloc(1, "PERSONAL_TRAP_RES_MASK")  # bits 0..5 (hors R)
    CROC_LOC: int = _Layout.alloc(1, "CROC_LOC")  # 0=réserve R/absent, 1..30=parcel_idx+1
    DUEL_LOC: int = _Layout.alloc(1, "DUEL_LOC")  # 0=réserve M/absent, 1..30=parcel_idx+1
    VIGIE_RAY: int = _Layout.alloc(1, "VIGIE_RAY")  # 0=absent/tout rasé, 1..6=ray+1
    PATRON_FIGURINE: int = _Layout.alloc(1, "PATRON_FIGURINE")  # 0=off, 1..6=devant rayon, 7..12=devant paravent
    EARLY_CLOSURE_TOUR: int = _Layout.alloc(1, "EARLY_CLOSURE_TOUR")
    EARLY_CLOSURE_CAUSE: int = _Layout.alloc(1, "EARLY_CLOSURE_CAUSE")
    EARLY_CLOSURE_ARBRES: int = _Layout.alloc(1, "EARLY_CLOSURE_ARBRES")
    EARLY_CLOSURE_REPOUSSE: int = _Layout.alloc(1, "EARLY_CLOSURE_REPOUSSE")
    RESHUF_COUNT: int = _Layout.alloc(1, "RESHUF_COUNT")
    SABOTAGES_TOTAL: int = _Layout.alloc(1, "SABOTAGES_TOTAL")
    CONSEC_DUEL_BLOCKED: int = _Layout.alloc(NUM_MACHINES, "CONSEC_DUEL_BLOCKED")  # 12 octets

    # 2. Forêt (5 × 30 = 150 octets)
    PARCEL_TREES_STUMPS: int = _Layout.alloc(NUM_PARCELS, "PARCEL_TREES_STUMPS")  # lo4=arbres, hi4=souches
    PARCEL_INSECTS: int = _Layout.alloc(NUM_PARCELS, "PARCEL_INSECTS")
    PARCEL_PERSONAL_TRAP: int = _Layout.alloc(NUM_PARCELS, "PARCEL_PERSONAL_TRAP")
    PARCEL_DEFENDERS: int = _Layout.alloc(NUM_PARCELS, "PARCEL_DEFENDERS")
    PARCEL_NID: int = _Layout.alloc(NUM_PARCELS, "PARCEL_NID")  # bits 0..2=m_num(1..5), bit3=eclos_ce_tour

    # 3. Machines & marqueurs d'engagement uniques (38 octets)
    MACHINE_POS_STATUS: int = _Layout.alloc(NUM_MACHINES, "MACHINE_POS_STATUS")  # lo3=pos(0..5), bits3..4=status
    MACHINE_ALTERATION_MASK: int = _Layout.alloc(2, "MACHINE_ALTERATION_MASK")  # 12 bits
    MACHINE_ENGAGED_COL: int = _Layout.alloc(NUM_MACHINES, "MACHINE_ENGAGED_COL")  # 0=inactif, 1..6=colonne
    MACHINE_MARKER_KIND: int = _Layout.alloc(NUM_MACHINES, "MACHINE_MARKER_KIND")  # 0..3

    # 4. Sac opaque, Défausse du tour ouverte, Écartés boîte & Paravents (71 octets)
    BAG_LEN: int = _Layout.alloc(1, "BAG_LEN")
    BAG_CURSOR: int = _Layout.alloc(1, "BAG_CURSOR")
    BAG_CARDS: int = _Layout.alloc(BAG_CAPACITY, "BAG_CARDS")  # 24 octets (masqués dans PlayerObservation)
    DISCARD_LEN: int = _Layout.alloc(1, "DISCARD_LEN")
    DISCARD_CARDS: int = _Layout.alloc(DISCARD_CAPACITY, "DISCARD_CARDS")  # 24 octets (publics !)
    BOXED_MACHINE_MASK: int = _Layout.alloc(2, "BOXED_MACHINE_MASK")  # 12 bits (publics !)
    HAND_CARD: int = _Layout.alloc(MAX_N, "HAND_CARD")  # 6 octets (masqués hors soi avant Étape 4)
    HAND_D1: int = _Layout.alloc(MAX_N, "HAND_D1")  # 6 octets (masqués hors soi avant Étape 4)
    HAND_D2: int = _Layout.alloc(MAX_N, "HAND_D2")  # 6 octets (masqués hors soi avant Étape 4)

    # 5. Défenseurs, Frontières de tuiles, Piste des Gardiens & Fumée du cigare (40 octets)
    DEF_LOC: int = _Layout.alloc(2 * MAX_N, "DEF_LOC")  # 12 octets : 0=main, 1..30=forêt, 31..42=frontière, 43..48=Rêve, 49=Campement
    DEF_FACE2_MASK: int = _Layout.alloc(1, "DEF_FACE2_MASK")  # bits 0..5 = Def2 sur Définitif
    DEF_COUCHE_MASK: int = _Layout.alloc(2, "DEF_COUCHE_MASK")  # 12 bits (en forêt uniquement)
    HUMAIN_CHAMAN: int = _Layout.alloc(1, "HUMAIN_CHAMAN")  # bits 0..1=def0, bits 2..3=def1
    LISIERE_STATE: int = _Layout.alloc(NUM_SYNERGY_SLOTS, "LISIERE_STATE")  # lo4=status, hi4=constructors
    PISTE_GARDIENS: int = _Layout.alloc(TRACK_LEN, "PISTE_GARDIENS")  # bits 0..4=g_num(1..15), bit5=tilted
    PISTE_REVES: int = _Layout.alloc(TRACK_LEN, "PISTE_REVES")  # 0=vide, 1..10=R1..R10

    # 6. États transitoires du tour, remis à zéro au Ménage 6.3 (20 octets)
    TRANSIENT_START: int = _Layout._cursor
    TRANS_TRIGGERS_LIT: int = _Layout.alloc(1, "TRANS_TRIGGERS_LIT")  # bits 1..6
    TRANS_TOUR_TILTED: int = _Layout.alloc(1, "TRANS_TOUR_TILTED")  # 0/1
    TRANS_HARCELEE_MASK: int = _Layout.alloc(2, "TRANS_HARCELEE_MASK")  # 12 bits
    TRANS_ATTACKED_MASK: int = _Layout.alloc(2, "TRANS_ATTACKED_MASK")  # 12 bits
    TRANS_ETOUFFEE_MASK: int = _Layout.alloc(2, "TRANS_ETOUFFEE_MASK")  # 12 bits
    TRANS_ALTERED_INTERCEPT_MASK: int = _Layout.alloc(2, "TRANS_ALTERED_INTERCEPT_MASK")  # 12 bits
    TRANS_ACCALMIE_DONE_MASK: int = _Layout.alloc(1, "TRANS_ACCALMIE_DONE_MASK")  # bits 0..5
    TRANS_PATRON_DISMANTLED: int = _Layout.alloc(1, "TRANS_PATRON_DISMANTLED")  # 0..1
    TRANS_PATRON_DRAWER_SEAT: int = _Layout.alloc(1, "TRANS_PATRON_DRAWER_SEAT")  # 0=aucun, 1..6=seat+1
    TRANS_STEP2_PASS: int = _Layout.alloc(1, "TRANS_STEP2_PASS")
    TRANS_BONUS_DRAWS: int = _Layout.alloc(4, "TRANS_BONUS_DRAWS")  # (c1, col1, c2, col2)
    TRANS_DUEL_BLOCKED_TURN_MASK: int = _Layout.alloc(2, "TRANS_DUEL_BLOCKED_TURN_MASK")  # 12 bits
    TRANSIENT_END: int = _Layout._cursor
    V8_USED_BYTES: int = _Layout._cursor  # 348 octets figés pour V8.0 / V8.1

    # 7. États persistants V9.0 (2 octets)
    COL_FLIPPED_MASK: int = _Layout.alloc(1, "COL_FLIPPED_MASK")  # V9 : bits 0..5 = cols 1..6 retournées
    R_TRAP_RESERVE: int = _Layout.alloc(1, "R_TRAP_RESERVE")  # V9 : réserve fermée Pièges R (0..3)

    USED_BYTES: int = _Layout._cursor


assert _Mem.USED_BYTES <= STATE_BUF_SIZE - MIN_FREE_RESERVE_BYTES, (
    f"Réserve libre insuffisante : {_Mem.USED_BYTES} / {STATE_BUF_SIZE} octets"
)


def get_layout_report() -> dict[str, Any]:
    """Retourne le bilan détaillé d'allocation mémoire sur les 384 octets."""
    return {
        "capacity_bytes": STATE_BUF_SIZE,
        "used_bytes": _Mem.USED_BYTES,
        "free_bytes": STATE_BUF_SIZE - _Mem.USED_BYTES,
        "transient_range": (_Mem.TRANSIENT_START, _Mem.TRANSIENT_END),
        "blocks": list(_Layout._blocks),
    }


@dataclass(frozen=True, slots=True)
class GameConfig:
    """Configuration immuable d'une partie d'Amazonia V9.0 (rétro-compatible V8.1 & V8.0 scellés)."""

    n_players: int = 4
    mode: int = 4
    peuples: tuple[str, ...] = ()
    exp_seed: int = 42
    rep_id: int = 0
    coordonnateur_initial: int = 0
    max_revision_passes: int = 4

    # Sélections de profils optionnelles Mode 3/4 : ((slot_id, "A" | "NEUTRE"), ...)
    tile_profiles: tuple[tuple[str, str], ...] = ()
    symmetric_core_only: bool = False
    profil_piste: str = CANONICAL_PROFIL_PISTE
    rules_preset: str = RULES_PRESET_V9_0

    # Double horizon systématique pour les victoires anticipées (§ 1.2.2 & § 4.2)
    continue_after_early_victory: bool = False

    # 3 Sondes d'ablation rapides du Référentiel V8 (§ 5, inactives par défaut)
    probe_duel_entry_only: bool = False  # A_Duel_EntreeSeule (natif en V9.0)
    probe_croc_2def: bool = False  # A_Croc_2Def
    probe_no_ralliement: bool = False  # A_Sans_Ralliement

    # 4 Sondes causales spécifiques V9.0 (Référentiel V9 § 4.3 ; V9_S1/S2 réutilisent start_p3_p4 / start_p1_p2)
    v90_piste_3_tactiques: bool = False  # V9_S3 : Option B à 3 tactiques (sans Enfoncement)
    v90_reptiles_3_pieges: bool = False  # V9_S4 : Réserve R portée à 3 Pièges (1 fondateur + 2 réserve)
    v90_disable_sabotage_sac: bool = False  # V9_S5 : Désactive l'infiltration de Défenseurs au sac
    v90_patron_no_coupe_rase: bool = False  # V9_S6 : Le Patron démonte 1 tuile sans Coupe rase punitive

    # Réserve de leviers de calibrage (§ 6, tous désactivés par défaut dans le Cœur canonique)
    v81_min_early_victory_turn: int = 1  # Option 1 : 5 pour verrouiller Sommeil/Éveil aux T5–T7
    v81_reve_entry_cols_4_6: bool = False  # Option 2a historique V8.0 : colonnes 4..6
    v81_nid_joker_min_threshold_3: bool = False  # Option 2b historique V8.0 : joker Nid seuils >= 3
    v81_machines_start_p1_p2: bool = False  # Départ reculé Bulldozer p=1, Abatteuse p=2 (V9_S2)
    v81_machines_start_p3_p4: bool = False  # Départ avancé Bulldozer p=3, Abatteuse p=4 (V9_S1)
    v81_abatteuse_soft_stump_first: bool = False  # Levier V8.1 § 6 Option A : retire 1 Souche existante avant d'abattre
    v81_croc_neighbors_only: bool = False  # Portée du Croc limitée à R et ses 2 voisins
    v81_alterations_cap: int = DEFAULT_ALTERATIONS_CAP  # 3 (ou 2 en sonde)
    v81_essaim_cap: int = DEFAULT_ESSAIM_CAP  # 5 (ou 4 en sonde)
    v81_vigie_opens_frontiers: bool = False  # Natif en V9.0 ; levier optionnel en V8.1
    v81_ordinary_drift_jumps_reves: bool = False  # Dérive ordinaire V8.0 saute les Rêves
    v81_auto_inhale_col1: bool = False  # Sortie auto col. 1 (natif en V8.1)

    # Champs dérivés immuables calculés à l'initialisation
    p_max: int = CANONICAL_P_MAX
    dotation_arbres: tuple[int, ...] = CANONICAL_DOTATION
    lisiere_slots: tuple[str, ...] = ()
    total_gardiens_partie: int = 0
    total_reves_partie: int = 0
    total_nids_partie: int = 0
    nb_animaux_sauvages: int = 0
    nb_peuples_oniriques: int = 0

    def __post_init__(self) -> None:
        assert 3 <= self.n_players <= MAX_N, f"n_players invalide : {self.n_players}"
        assert self.mode in (1, 2, 3, 4), f"mode invalide : {self.mode}"
        assert self.profil_piste in PROFIL_PISTE_SPECS, f"Profil inconnu : {self.profil_piste}"
        assert 1 <= self.v81_min_early_victory_turn <= 8
        assert 1 <= self.v81_alterations_cap <= 3
        assert 2 <= self.v81_essaim_cap <= 5

        peuples_eff = tuple(self.peuples) if self.peuples else PEUPLES_ORDER[: self.n_players]
        assert len(peuples_eff) == self.n_players, (
            f"len(peuples)={len(peuples_eff)} != n_players={self.n_players}"
        )
        assert len(set(peuples_eff)) == self.n_players, f"Peuples dupliqués : {peuples_eff}"
        for p in peuples_eff:
            assert p in PEUPLE_DRAW_PRIORITY, f"Peuple inconnu : {p}"
        object.__setattr__(self, "peuples", peuples_eff)

        dot = PROFIL_PISTE_SPECS[self.profil_piste]
        object.__setattr__(self, "dotation_arbres", dot)
        object.__setattr__(self, "p_max", len(dot))

        if self.symmetric_core_only or self.mode == 1:
            slots: tuple[str, ...] = ()
        else:
            acc: list[str] = []
            for s in range(self.n_players):
                p_left = peuples_eff[s]
                p_right = peuples_eff[(s + 1) % self.n_players]
                t0, t1 = MATRICE_PAIRES[f"{p_left}_{p_right}"]
                acc.extend((t0, t1))
            slots = tuple(acc)
        object.__setattr__(self, "lisiere_slots", slots)
        object.__setattr__(
            self,
            "total_gardiens_partie",
            sum(1 for tid in slots if SYNERGY_META[tid][0] == FAMILLE_GARDIEN),
        )
        object.__setattr__(
            self,
            "total_reves_partie",
            sum(1 for tid in slots if SYNERGY_META[tid][0] == FAMILLE_REVE),
        )
        object.__setattr__(
            self,
            "total_nids_partie",
            sum(1 for tid in slots if SYNERGY_META[tid][0] == FAMILLE_CROISSANCE),
        )
        object.__setattr__(
            self,
            "nb_animaux_sauvages",
            sum(1 for p in peuples_eff if p in ANIMAUX_SAUVAGES),
        )
        object.__setattr__(
            self,
            "nb_peuples_oniriques",
            sum(1 for p in peuples_eff if p in PEUPLES_ONIRIQUES),
        )

    @property
    def is_v90(self) -> bool:
        return self.rules_preset == RULES_PRESET_V9_0

    @property
    def is_v81(self) -> bool:
        return self.rules_preset in (RULES_PRESET_V8_1, "NONE")

    @property
    def is_v81_or_v90(self) -> bool:
        return self.rules_preset in (RULES_PRESET_V9_0, RULES_PRESET_V8_1, "NONE")

    @property
    def max_turns(self) -> int:
        return 7 if self.is_v90 else 8

    @property
    def r_traps_cap(self) -> int:
        if (not self.is_v90) or (not self.accessories_enabled) or ("R" not in self.peuples):
            return 0
        return 3 if self.v90_reptiles_3_pieges else 2

    @property
    def bulldozer_init_parcel(self) -> int:
        if self.v81_machines_start_p3_p4:
            return min(self.p_max, 3)
        return 1 if self.v81_machines_start_p1_p2 else BULLDOZER_INIT_PARCEL

    @property
    def abatteuse_init_parcel(self) -> int:
        if self.v81_machines_start_p3_p4:
            return min(self.p_max, 4)
        return 2 if self.v81_machines_start_p1_p2 else ABATTEUSE_INIT_PARCEL

    @property
    def init_trees_per_ray(self) -> int:
        return sum(self.dotation_arbres)

    @property
    def common_4_parcels(self) -> tuple[int, ...]:
        return tuple(range(1, self.p_max + 1))

    @property
    def common_4_init_trees_per_ray(self) -> int:
        return self.init_trees_per_ray

    @property
    def has_insectes_peuple(self) -> bool:
        return (not self.symmetric_core_only) and ("I" in self.peuples)

    @property
    def has_entites_peuple(self) -> bool:
        return (not self.symmetric_core_only) and ("E" in self.peuples)

    @property
    def accessories_enabled(self) -> bool:
        return (not self.symmetric_core_only) and (self.mode >= 2)

    @property
    def enracinement_enabled(self) -> bool:
        return (not self.symmetric_core_only) and (self.mode >= 2)

    @property
    def reglette_profile(self) -> str:
        return FUMEE_CIGARE_V9_EVOLUTIVE if self.is_v90 else FUMEE_CIGARE_V8_FIXE

    @property
    def bonus_draw_mode(self) -> str:
        if self.is_v90:
            return "V9_0_SANS_BONUS_1D6"
        return "V8_1_TROIS_ACTES_GARANTIS" if self.is_v81 else "V8_TROIS_ACTES"

    @property
    def repousse_mode(self) -> str:
        if self.is_v90:
            return "V9_0_DERIVE_ACCALMIE"
        return "V8_1_DERIVE_ACCALMIE" if self.is_v81 else "V8_INHALATION_ACCALMIE"

    @property
    def charge_mode(self) -> str:
        return "V9_EVOLUTIVE_4_TACTIQUES" if self.is_v90 else "V8_FIXED_COLUMNS"

    @property
    def patron_enabled(self) -> bool:
        return True

    @property
    def early_end_mode(self) -> str:
        if self.is_v90:
            return "V9_0_SANS_NID_JOKER_T6"
        return "V8_1_SANS_NID_JOKER" if self.is_v81 else "V8_NID_JOKER"

    def tactique_spec(self, code: int) -> TactiqueSpec:
        return TACTIQUES_SPEC[code]

    def seuil_base_parcel(self, p: int) -> int:
        return self.dotation_arbres[p - 1]

    def parcel_token_cap(self, p: int) -> int:
        return self.dotation_arbres[p - 1]

    def seat_of_peuple(self, peuple_code: str) -> int | None:
        for idx, code in enumerate(self.peuples):
            if code == peuple_code:
                return idx
        return None

    def profile_for_slot(self, slot_id: str) -> str | None:
        if self.mode < 3:
            return None
        for sid, pkey in self.tile_profiles:
            if sid == slot_id:
                return None if pkey == "NEUTRE" else pkey
        return "A"

    def sommeil_required_threshold(self) -> int:
        if self.nb_peuples_oniriques <= 0:
            return 0
        return self.nb_peuples_oniriques + 1

    def eveil_required_threshold(self) -> int:
        if self.nb_animaux_sauvages <= 0:
            return 0
        return self.nb_animaux_sauvages + 1

    def sommeil_required_reves(self) -> int:
        return self.sommeil_required_threshold()

    def early_end_min_tour(self) -> int:
        return self.v81_min_early_victory_turn

    def can_place_defender_on_lisiere_status(self, status: int) -> bool:
        return status == LISIERE_UNCONSTRUCTED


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
    engaged_col: int = 0
    marker_kind: int = 0
    altered: bool = False


class HandObs(NamedTuple):
    has_card: bool
    card: int | None
    d1: int | None
    d2: int | None
    lecture_m: int | None
    bound_tactique: int | None


class PlayerObservation:
    """Vue immuable strictement filtrée pour un siège donné (zéro fuite du sac ni des paravents fermés)."""

    __slots__ = ("_snap", "cfg", "observer_seat")

    def __init__(self, observer_seat: int, cfg: GameConfig, sanitized_snap: bytes) -> None:
        self.observer_seat = observer_seat
        self.cfg = cfg
        self._snap = sanitized_snap

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, PlayerObservation):
            return NotImplemented
        return (
            self.observer_seat == other.observer_seat
            and self.cfg == other.cfg
            and self._snap == other._snap
        )

    def __hash__(self) -> int:
        return hash((self.observer_seat, self.cfg, self._snap))

    @property
    def n_players(self) -> int:
        return self.cfg.n_players

    @property
    def mode(self) -> int:
        return self.cfg.mode

    @property
    def tour(self) -> int:
        return self._snap[_Mem.TOUR]

    @property
    def acte(self) -> int:
        return act_of_tour(self.tour)

    @property
    def step(self) -> int:
        return self._snap[_Mem.STEP]

    @property
    def paravents_ouverts(self) -> bool:
        return bool(self._snap[_Mem.FLAGS] & 1)

    @property
    def step2_locked(self) -> bool:
        return bool(self._snap[_Mem.FLAGS] & 2)

    @property
    def repousse_finale_applied(self) -> bool:
        return bool(self._snap[_Mem.FLAGS] & 4)

    @property
    def post_early_victory(self) -> bool:
        return bool(self._snap[_Mem.FLAGS] & 8)

    @property
    def patron_in_game(self) -> bool:
        return bool(self._snap[_Mem.FLAGS] & 16)

    @property
    def act3_second_die_boxed(self) -> bool:
        return bool(self._snap[_Mem.FLAGS] & 32)

    @property
    def campement_sabotage_stock(self) -> int:
        return self._snap[_Mem.CAMPEMENT_STOCK]

    @property
    def depot_sabotage_stock(self) -> int:
        return self.campement_sabotage_stock

    @property
    def depot_insects(self) -> int:
        return 0

    @property
    def alteration_reserve(self) -> int:
        return self._snap[_Mem.ALTERATION_RESERVE]

    @property
    def essaim_reserve(self) -> int:
        return self._snap[_Mem.ESSAIM_RESERVE]

    @property
    def sabotages_total_in_game(self) -> int:
        return self._snap[_Mem.SABOTAGES_TOTAL]

    @property
    def sabotage_in_circulation(self) -> int:
        return max(0, self.sabotages_total_in_game - self.campement_sabotage_stock)

    @property
    def sabotage_deck_count(self) -> int:
        return self.sabotage_in_circulation

    @property
    def ecaille_deck_count(self) -> int:
        return 0

    def iter_hand_seats(self) -> tuple[int, ...]:
        return tuple(range(self.cfg.n_players))

    @property
    def deck_remaining_count(self) -> int:
        return max(0, self._snap[_Mem.BAG_LEN] - self._snap[_Mem.BAG_CURSOR])

    @property
    def reshuffle_count(self) -> int:
        return self._snap[_Mem.RESHUF_COUNT]

    @property
    def turn_discard_cards(self) -> tuple[int, ...]:
        dlen = self._snap[_Mem.DISCARD_LEN]
        base = _Mem.DISCARD_CARDS
        return tuple(self._snap[base + i] for i in range(dlen))

    @property
    def boxed_machine_mask(self) -> int:
        return self._snap[_Mem.BOXED_MACHINE_MASK] | (self._snap[_Mem.BOXED_MACHINE_MASK + 1] << 8)

    def is_machine_token_boxed(self, ray: int, m_type: int) -> bool:
        bit = ray * 2 + m_type
        return bool(self.boxed_machine_mask & (1 << bit))

    @property
    def patron_figurine_raw(self) -> int:
        return self._snap[_Mem.PATRON_FIGURINE]

    @property
    def patron_figurine_ray(self) -> int | None:
        v = self._snap[_Mem.PATRON_FIGURINE]
        return (v - 1) if 1 <= v <= 6 else None

    @property
    def patron_figurine_screen_seat(self) -> int | None:
        v = self._snap[_Mem.PATRON_FIGURINE]
        return (v - 7) if 7 <= v <= 12 else None

    def is_ray_under_patron_inspection(self, ray: int) -> bool:
        return self.patron_figurine_ray == ray

    @property
    def patron_drawer_seat(self) -> int | None:
        v = self._snap[_Mem.TRANS_PATRON_DRAWER_SEAT]
        return (v - 1) if v > 0 else None

    @property
    def triggers_lit(self) -> int:
        return self._snap[_Mem.TRANS_TRIGGERS_LIT]

    def is_trigger_lit(self, case_num: int) -> bool:
        return bool(self._snap[_Mem.TRANS_TRIGGERS_LIT] & (1 << case_num))

    @property
    def tour_marker_tilted(self) -> bool:
        return bool(self._snap[_Mem.TRANS_TOUR_TILTED])

    @property
    def nb_peuples_oniriques(self) -> int:
        return self.cfg.nb_peuples_oniriques

    @property
    def nb_animaux_sauvages(self) -> int:
        return self.cfg.nb_animaux_sauvages

    @property
    def has_insectes_peuple(self) -> bool:
        return self.cfg.has_insectes_peuple

    @property
    def accessories_enabled(self) -> bool:
        return self.cfg.accessories_enabled

    @property
    def enracinement_enabled(self) -> bool:
        return self.cfg.enracinement_enabled

    @property
    def vigie_ray(self) -> int | None:
        v = self._snap[_Mem.VIGIE_RAY]
        return (v - 1) if v >= 1 else None

    @property
    def vigie_signal(self) -> tuple[bool, int, int, bool]:
        vr = self.vigie_ray
        if vr is None:
            return (False, VIGIE_KIND_RAY, 0, False)
        return (True, VIGIE_KIND_RAY, vr, True)

    @property
    def croc_parcel(self) -> tuple[int, int] | None:
        loc = self._snap[_Mem.CROC_LOC]
        if loc == 0:
            return None
        idx = loc - 1
        return idx // MAX_P, (idx % MAX_P) + 1

    @property
    def duel_parcel(self) -> tuple[int, int] | None:
        loc = self._snap[_Mem.DUEL_LOC]
        if loc == 0:
            return None
        idx = loc - 1
        return idx // MAX_P, (idx % MAX_P) + 1

    @property
    def duel_state(self) -> tuple[int, int, int]:
        dp = self.duel_parcel
        if dp is None:
            return (DUEL_NONE, -1, -1)
        return (DUEL_ACTIF, dp[0], dp[1])

    def parcel_arbres(self, r: int, p: int) -> int:
        return self._snap[_Mem.PARCEL_TREES_STUMPS + r * MAX_P + (p - 1)] & 0x0F

    def parcel_souches(self, r: int, p: int) -> int:
        return (self._snap[_Mem.PARCEL_TREES_STUMPS + r * MAX_P + (p - 1)] >> 4) & 0x0F

    def is_route(self, r: int, p: int) -> bool:
        return self._snap[_Mem.PARCEL_TREES_STUMPS + r * MAX_P + (p - 1)] == 0

    def is_ray_razed(self, r: int) -> bool:
        base = _Mem.PARCEL_TREES_STUMPS + r * MAX_P
        for off in range(self.cfg.p_max):
            if self._snap[base + off] != 0:
                return False
        return True

    def dernier_rempart_of_ray(self, r: int) -> int | None:
        base = _Mem.PARCEL_TREES_STUMPS + r * MAX_P
        for p in range(self.cfg.p_max, 0, -1):
            if self._snap[base + (p - 1)] != 0:
                return p
        return None

    def is_dernier_rempart(self, r: int, p: int) -> bool:
        dr = self.dernier_rempart_of_ray(r)
        return dr is not None and dr == p

    def next_non_razed_towards_heart(self, r: int, from_p: int) -> int | None:
        base = _Mem.PARCEL_TREES_STUMPS + r * MAX_P
        for p in range(from_p + 1, self.cfg.p_max + 1):
            if self._snap[base + (p - 1)] != 0:
                return p
        return None

    def next_non_razed_towards_border(self, r: int, from_p: int) -> int | None:
        base = _Mem.PARCEL_TREES_STUMPS + r * MAX_P
        for p in range(from_p - 1, 0, -1):
            if self._snap[base + (p - 1)] != 0:
                return p
        return None

    def parcel_insectes(self, r: int, p: int) -> int:
        return self._snap[_Mem.PARCEL_INSECTS + r * MAX_P + (p - 1)]

    def parcel_has_personal_trap(self, r: int, p: int) -> bool:
        return self._snap[_Mem.PARCEL_PERSONAL_TRAP + r * MAX_P + (p - 1)] == 1

    def parcel_piege(self, r: int, p: int) -> int:
        idx = r * MAX_P + (p - 1)
        if self._snap[_Mem.PARCEL_PERSONAL_TRAP + idx] == 1:
            return PIEGE_ACTIF
        if self._snap[_Mem.CROC_LOC] == idx + 1:
            return PIEGE_ACTIF
        return PIEGE_AUCUN

    def ray_has_personal_trap_in_reserve(self, ray: int) -> bool:
        return bool(self._snap[_Mem.PERSONAL_TRAP_RES_MASK] & (1 << ray))

    def ray_has_personal_trap(self, ray: int) -> bool:
        base = _Mem.PARCEL_PERSONAL_TRAP + ray * MAX_P
        for off in range(self.cfg.p_max):
            if self._snap[base + off] == 1:
                return True
        return False

    def parcel_defenseurs(self, r: int, p: int) -> int:
        return self._snap[_Mem.PARCEL_DEFENDERS + r * MAX_P + (p - 1)]

    def is_defender_couche(self, seat: int, def_idx: int) -> bool:
        bit = seat * 2 + def_idx
        mask = self._snap[_Mem.DEF_COUCHE_MASK] | (self._snap[_Mem.DEF_COUCHE_MASK + 1] << 8)
        return bool(mask & (1 << bit))

    def parcel_standing_defenseurs(self, r: int, p: int) -> int:
        target_raw = r * MAX_P + (p - 1) + 1
        cnt = 0
        couche_mask = self._snap[_Mem.DEF_COUCHE_MASK] | (self._snap[_Mem.DEF_COUCHE_MASK + 1] << 8)
        for s in range(self.cfg.n_players):
            for d_idx in (0, 1):
                bit = s * 2 + d_idx
                if self._snap[_Mem.DEF_LOC + bit] == target_raw and not (couche_mask & (1 << bit)):
                    cnt += 1
        return cnt

    def parcel_def1_count(self, r: int, p: int) -> int:
        target_raw = r * MAX_P + (p - 1) + 1
        cnt = 0
        for s in range(self.cfg.n_players):
            if self._snap[_Mem.DEF_LOC + s * 2] == target_raw:
                cnt += 1
        return cnt

    def parcel_has_nid(self, r: int, p: int) -> bool:
        return (self._snap[_Mem.PARCEL_NID + r * MAX_P + (p - 1)] & 0x07) != 0

    def parcel_nid_num(self, r: int, p: int) -> int:
        return self._snap[_Mem.PARCEL_NID + r * MAX_P + (p - 1)] & 0x07

    def machine_pos_status(self, r: int, m_type: int) -> tuple[int, int]:
        raw = self._snap[_Mem.MACHINE_POS_STATUS + r * 2 + m_type]
        return raw & 0x07, (raw >> 3) & 0x03

    def machine_effective_rouges(self, _r: int, _m_type: int) -> int:
        return 0

    def machine_bleus(self, _r: int, _m_type: int) -> int:
        return 0

    def machine_has_alteration(self, r: int, m_type: int) -> bool:
        bit = r * 2 + m_type
        mask = self._snap[_Mem.MACHINE_ALTERATION_MASK] | (
            self._snap[_Mem.MACHINE_ALTERATION_MASK + 1] << 8
        )
        return bool(mask & (1 << bit))

    def machine_engaged_col(self, r: int, m_type: int) -> int:
        return self._snap[_Mem.MACHINE_ENGAGED_COL + r * 2 + m_type]

    def machine_marker_kind(self, r: int, m_type: int) -> int:
        return self._snap[_Mem.MACHINE_MARKER_KIND + r * 2 + m_type]

    def machine_is_harcelee(self, r: int, m_type: int) -> bool:
        bit = r * 2 + m_type
        mask = self._snap[_Mem.TRANS_HARCELEE_MASK] | (self._snap[_Mem.TRANS_HARCELEE_MASK + 1] << 8)
        return bool(mask & (1 << bit))

    def machine_is_etouffee(self, r: int, m_type: int) -> bool:
        bit = r * 2 + m_type
        mask = self._snap[_Mem.TRANS_ETOUFFEE_MASK] | (self._snap[_Mem.TRANS_ETOUFFEE_MASK + 1] << 8)
        return bool(mask & (1 << bit))

    def machine_attacked_this_turn(self, r: int, m_type: int) -> bool:
        bit = r * 2 + m_type
        mask = self._snap[_Mem.TRANS_ATTACKED_MASK] | (self._snap[_Mem.TRANS_ATTACKED_MASK + 1] << 8)
        return bool(mask & (1 << bit))

    def markers_on_column(self, col_1_6: int) -> tuple[tuple[int, int, int], ...]:
        out: list[tuple[int, int, int]] = []
        for r in range(self.cfg.n_players):
            for m_type in (MACHINE_ABATTEUSE, MACHINE_BULLDOZER):
                idx = r * 2 + m_type
                if self._snap[_Mem.MACHINE_ENGAGED_COL + idx] == col_1_6:
                    out.append((r, m_type, self._snap[_Mem.MACHINE_MARKER_KIND + idx]))
        return tuple(out)

    def count_markers_on_column(self, col_1_6: int) -> int:
        cnt = 0
        for idx in range(self.cfg.n_players * 2):
            if self._snap[_Mem.MACHINE_ENGAGED_COL + idx] == col_1_6:
                cnt += 1
        return cnt

    def hand_of(self, seat: int) -> HandObs:
        c = self._snap[_Mem.HAND_CARD + seat]
        d1 = self._snap[_Mem.HAND_D1 + seat]
        d2 = self._snap[_Mem.HAND_D2 + seat]
        if c == 0xFF:
            return HandObs(True, None, None, None, None, None)
        if c == CARD_NONE and d1 == 0 and d2 == 0:
            return HandObs(False, None, None, None, None, None)
        d1_out = d1 if d1 > 0 else None
        d2_out = d2 if d2 > 0 else None
        lec: int | None = None
        if 1 <= c <= 12 and d1_out is not None:
            if d2_out is not None:
                if self.cfg.is_v90:
                    lec = d1_out if d1_out == d2_out else None
                else:
                    lec = min(d1_out, d2_out)
            else:
                lec = d1_out
        return HandObs(c != CARD_NONE, c if c != CARD_NONE else None, d1_out, d2_out, lec, None)

    @property
    def hands(self) -> tuple[HandObs, ...]:
        return tuple(self.hand_of(s) for s in range(self.cfg.n_players))

    def discarded_die_of(self, _seat: int) -> int | None:
        return None

    def lisiere_tile_info(self, slot_idx: int) -> tuple[str, int, int]:
        tid = self.cfg.lisiere_slots[slot_idx]
        raw = self._snap[_Mem.LISIERE_STATE + slot_idx]
        return tid, raw & 0x0F, (raw >> 4) & 0x0F

    def is_slot_rooted(self, slot_idx: int) -> bool:
        return (self._snap[_Mem.LISIERE_STATE + slot_idx] & 0x0F) == LISIERE_ROOTED

    def list_rooted_tiles(self) -> tuple[tuple[int, str, str, str, str], ...]:
        out: list[tuple[int, str, str, str, str]] = []
        for idx, tid in enumerate(self.cfg.lisiere_slots):
            if self.is_slot_rooted(idx):
                motif, orig, vois = TILE_REPOUSSE_SPEC[tid]
                out.append((idx, tid, motif, orig, vois))
        return tuple(out)

    @property
    def rooted_tiles(self) -> tuple[tuple[int, str, str, str, str], ...]:
        return self.list_rooted_tiles()

    def count_rooted_by_family(self) -> tuple[int, int, int]:
        g_rep = 0
        r_rep = 0
        n_rep = 0
        for idx, tid in enumerate(self.cfg.lisiere_slots):
            if self.is_slot_rooted(idx):
                fam = SYNERGY_META[tid][0]
                if fam == FAMILLE_GARDIEN:
                    g_rep += 1
                elif fam == FAMILLE_REVE:
                    r_rep += 1
                else:
                    n_rep += 1
        return g_rep, r_rep, n_rep

    def count_rooted_gardiens(self) -> int:
        return self.count_rooted_by_family()[0]

    def count_rooted_reves(self) -> int:
        return self.count_rooted_by_family()[1]

    def count_rooted_nids(self) -> int:
        return self.count_rooted_by_family()[2]

    @property
    def is_v90(self) -> bool:
        return self.cfg.is_v90

    @property
    def is_v81(self) -> bool:
        return self.cfg.is_v81

    @property
    def is_v81_or_v90(self) -> bool:
        return self.cfg.is_v81_or_v90

    @property
    def v9_col_flipped_mask(self) -> int:
        return self._snap[_Mem.COL_FLIPPED_MASK]

    def is_col_flipped(self, col_1_6: int) -> bool:
        return bool(self._snap[_Mem.COL_FLIPPED_MASK] & (1 << (col_1_6 - 1)))

    def v9_active_col_tactic(self, col_1_6: int) -> str:
        return v9_col_tactic_at(
            col_1_6,
            self.is_col_flipped(col_1_6),
            three_tactics=self.cfg.v90_piste_3_tactiques,
        )

    @property
    def r_trap_reserve(self) -> int:
        return self._snap[_Mem.R_TRAP_RESERVE]

    def count_r_traps_on_board(self) -> int:
        cnt = 0
        for r in range(self.cfg.n_players):
            base = _Mem.PARCEL_PERSONAL_TRAP + r * MAX_P
            for off in range(self.cfg.p_max):
                if self._snap[base + off] == 1:
                    cnt += 1
        return cnt

    def public_saboteurs_in_cycle_count(self) -> int:
        cnt = 0
        for i in range(self.cfg.n_players * 2):
            if self._snap[_Mem.DEF_LOC + i] in (DEF_LOC_SABOTEUR_SAC, DEF_LOC_SABOTEUR_PARAVENT):
                cnt += 1
        return cnt

    def player_has_defender_in_sabotage_cycle(self, seat: int) -> bool:
        for d_idx in (0, 1):
            if self._snap[_Mem.DEF_LOC + seat * 2 + d_idx] in (
                DEF_LOC_SABOTEUR_SAC,
                DEF_LOC_SABOTEUR_PARAVENT,
            ):
                return True
        return False

    def hand_defenders_indices(self, seat: int) -> tuple[int, ...]:
        return tuple(d_idx for d_idx in (0, 1) if self._snap[_Mem.DEF_LOC + seat * 2 + d_idx] == 0)

    def is_sommeil_pattern_met(self) -> bool:
        o = self.cfg.nb_peuples_oniriques
        if o <= 0:
            return False
        _g, r_rep, n_rep = self.count_rooted_by_family()
        target = o + 1
        if self.cfg.is_v81_or_v90:
            return r_rep >= target
        joker = 0 if (self.cfg.v81_nid_joker_min_threshold_3 and target < 3) else min(1, n_rep)
        return (r_rep + joker) >= target

    def is_sommeil_victory(self) -> bool:
        max_early_t = 6 if self.cfg.is_v90 else 7
        if self.tour < self.cfg.v81_min_early_victory_turn or self.tour > max_early_t:
            return False
        return self.is_sommeil_pattern_met()

    def is_eveil_gardiens_pattern_met(self) -> bool:
        a = self.cfg.nb_animaux_sauvages
        if a <= 0:
            return False
        g_rep, _r, n_rep = self.count_rooted_by_family()
        target = a + 1
        if self.cfg.is_v81_or_v90:
            return g_rep >= target
        joker = 0 if (self.cfg.v81_nid_joker_min_threshold_3 and target < 3) else min(1, n_rep)
        return (g_rep + joker) >= target

    def is_eveil_gardiens_victory(self) -> bool:
        max_early_t = 6 if self.cfg.is_v90 else 7
        if self.tour < self.cfg.v81_min_early_victory_turn or self.tour > max_early_t:
            return False
        return (not self.tour_marker_tilted) and self.is_eveil_gardiens_pattern_met()

    def gardien_present_at_case(self, case_1_6: int) -> int:
        return self._snap[_Mem.PISTE_GARDIENS + (case_1_6 - 1)] & 0x1F

    def gardien_tilted_at_case(self, case_1_6: int) -> bool:
        raw = self._snap[_Mem.PISTE_GARDIENS + (case_1_6 - 1)]
        return (raw & 0x1F) != 0 and bool(raw & 0x20)

    def gardien_upright_at_case(self, case_1_6: int) -> bool:
        raw = self._snap[_Mem.PISTE_GARDIENS + (case_1_6 - 1)]
        return (raw & 0x1F) != 0 and not bool(raw & 0x20)

    def count_gardiens_on_track(self) -> int:
        cnt = 0
        for off in range(TRACK_LEN):
            if (self._snap[_Mem.PISTE_GARDIENS + off] & 0x1F) != 0:
                cnt += 1
        return cnt

    def reve_at_case(self, case_1_6: int) -> int:
        return self._snap[_Mem.PISTE_REVES + (case_1_6 - 1)]

    def reve_tile_id_at_case(self, case_1_6: int) -> str | None:
        r_num = self._snap[_Mem.PISTE_REVES + (case_1_6 - 1)]
        return f"R{r_num}" if 1 <= r_num <= 10 else None

    def tactique_code_bugs(self, rank_0_5: int) -> tuple[int, int]:
        r_num = self._snap[_Mem.PISTE_REVES + rank_0_5]
        code = (TILE_R_BASE + r_num) if r_num > 0 else (rank_0_5 + 1)
        return code, 0

    def reve_activation_defenders(self, case_1_6: int) -> int:
        target = 42 + case_1_6
        cnt = 0
        for i in range(self.cfg.n_players * 2):
            if self._snap[_Mem.DEF_LOC + i] == target:
                cnt += 1
        return cnt

    def reve_def1_count(self, case_1_6: int) -> int:
        target = 42 + case_1_6
        cnt = 0
        for s in range(self.cfg.n_players):
            if self._snap[_Mem.DEF_LOC + s * 2] == target:
                cnt += 1
        return cnt

    def reve_choke_capacity(self, case_1_6: int) -> int:
        if self.cfg.is_v81_or_v90:
            return 1 if self.reve_activation_defenders(case_1_6) >= 2 else 0
        target = 42 + case_1_6
        cap = 0
        seat_h = self.cfg.seat_of_peuple("H")
        for s in range(self.cfg.n_players):
            for d_idx in (0, 1):
                if self._snap[_Mem.DEF_LOC + s * 2 + d_idx] == target:
                    if s == seat_h and self.humain_chaman_archetype(d_idx) == CHAMAN_TAMBOUR:
                        cap += 2
                    else:
                        cap += 1
        return cap

    def depot_defenders_count(self) -> int:
        cnt = 0
        for i in range(self.cfg.n_players * 2):
            if self._snap[_Mem.DEF_LOC + i] == 49:
                cnt += 1
        return cnt

    @property
    def depot_total_occupancy(self) -> int:
        return self.depot_defenders_count()

    def depot_def1_count(self) -> int:
        cnt = 0
        for s in range(self.cfg.n_players):
            if self._snap[_Mem.DEF_LOC + s * 2] == 49:
                cnt += 1
        return cnt

    def player_def_loc_public(self, seat: int, def_idx: int) -> tuple[str, int, int, bool]:
        raw = self._snap[_Mem.DEF_LOC + seat * 2 + def_idx]
        is_def = True if (def_idx == 0 or self.cfg.is_v90) else bool(
            self._snap[_Mem.DEF_FACE2_MASK] & (1 << seat)
        )
        if raw == 0:
            return ("MAIN", -1, -1, is_def)
        if 1 <= raw <= 30:
            idx = raw - 1
            return ("FORET", idx // MAX_P, (idx % MAX_P) + 1, is_def)
        if 31 <= raw <= 42:
            return ("LISIERE", raw - 31, 0, is_def)
        if 43 <= raw <= 48:
            return ("REVE", raw - 42, 0, is_def)
        if raw == 49:
            return ("DEPOT", 0, 0, is_def)
        if raw in (DEF_LOC_SABOTEUR_SAC, DEF_LOC_SABOTEUR_PARAVENT):
            return ("SABOTAGE_SAC", -1, -1, True)
        return ("MAIN", -1, -1, is_def)

    def player_def1_lisiere_slot(self, seat: int) -> int | None:
        raw = self._snap[_Mem.DEF_LOC + seat * 2]
        return (raw - 31) if 31 <= raw <= 42 else None

    def player_def2_lisiere_slot(self, seat: int) -> int | None:
        raw = self._snap[_Mem.DEF_LOC + seat * 2 + 1]
        return (raw - 31) if 31 <= raw <= 42 else None

    def player_def1_reve_case(self, seat: int) -> int | None:
        raw = self._snap[_Mem.DEF_LOC + seat * 2]
        return (raw - 42) if 43 <= raw <= 48 else None

    def player_def2_reve_case(self, seat: int) -> int | None:
        raw = self._snap[_Mem.DEF_LOC + seat * 2 + 1]
        return (raw - 42) if 43 <= raw <= 48 else None

    def player_def1_on_depot(self, seat: int) -> bool:
        return self._snap[_Mem.DEF_LOC + seat * 2] == 49

    def player_def2_on_depot(self, seat: int) -> bool:
        return self._snap[_Mem.DEF_LOC + seat * 2 + 1] == 49

    def humain_chaman_archetype(self, def_idx: int) -> int:
        shift = def_idx * 2
        return (self._snap[_Mem.HUMAIN_CHAMAN] >> shift) & 0x03

    def waiting_defenders_count(self, _seat: int) -> int:
        return 0

    @property
    def foret(self) -> tuple[tuple[ParcelObs, ...], ...]:
        rows: list[tuple[ParcelObs, ...]] = []
        for r in range(self.cfg.n_players):
            p_list: list[ParcelObs] = []
            for p in range(1, self.cfg.p_max + 1):
                idx = r * MAX_P + (p - 1)
                ts = self._snap[_Mem.PARCEL_TREES_STUMPS + idx]
                nid_raw = self._snap[_Mem.PARCEL_NID + idx]
                p_list.append(
                    ParcelObs(
                        arbres=ts & 0x0F,
                        souches=(ts >> 4) & 0x0F,
                        insectes=self._snap[_Mem.PARCEL_INSECTS + idx],
                        piege=self.parcel_piege(r, p),
                        defenseurs=self._snap[_Mem.PARCEL_DEFENDERS + idx],
                        nid_id=nid_raw & 0x07,
                        nid_active_ce_tour=bool(nid_raw & 0x08),
                        est_route=(ts == 0),
                    )
                )
            rows.append(tuple(p_list))
        return tuple(rows)

    @property
    def lisieres(self) -> tuple[LisiereTileObs, ...]:
        out: list[LisiereTileObs] = []
        for idx, tid in enumerate(self.cfg.lisiere_slots):
            raw = self._snap[_Mem.LISIERE_STATE + idx]
            out.append(LisiereTileObs(tid, raw & 0x0F, (raw >> 4) & 0x0F))
        return tuple(out)

    @property
    def piste_gardiens(self) -> tuple[GardienSlotObs, ...]:
        out: list[GardienSlotObs] = []
        for c in range(1, TRACK_LEN + 1):
            raw = self._snap[_Mem.PISTE_GARDIENS + (c - 1)]
            g_num = raw & 0x1F
            out.append(GardienSlotObs(g_num, _GARDIEN_STR_TABLE[g_num] if g_num else None, bool(raw & 0x20)))
        return tuple(out)

    @property
    def piste_tactiques(self) -> tuple[TactiqueSlotObs, ...]:
        out: list[TactiqueSlotObs] = []
        for idx in range(TRACK_LEN):
            code, bugs = self.tactique_code_bugs(idx)
            out.append(TactiqueSlotObs(code, code_to_tile_id(code), bugs))
        return tuple(out)

    @property
    def machines(self) -> tuple[MachineObs, ...]:
        out: list[MachineObs] = []
        for r in range(self.cfg.n_players):
            for m_type in (MACHINE_ABATTEUSE, MACHINE_BULLDOZER):
                pos, st = self.machine_pos_status(r, m_type)
                out.append(
                    MachineObs(
                        ray=r,
                        m_type=m_type,
                        position=pos,
                        status=st,
                        rouges=0,
                        bleus=0,
                        engaged_col=self.machine_engaged_col(r, m_type),
                        marker_kind=self.machine_marker_kind(r, m_type),
                        altered=self.machine_has_alteration(r, m_type),
                    )
                )
        return tuple(out)


class GameState:
    """État de jeu déterministe du Cœur V8 scellé sur bytearray(384)."""

    __slots__ = ("_buf", "_continuation", "cfg")

    def __init__(
        self,
        cfg: GameConfig,
        *,
        _raw_buf: bytearray | None = None,
        _continuation: list[tuple[Any, ...]] | None = None,
    ) -> None:
        self.cfg = cfg
        if _raw_buf is not None:
            self._buf = _raw_buf
            self._continuation = list(_continuation) if _continuation is not None else []
            return

        buf = bytearray(STATE_BUF_SIZE)
        self._buf = buf
        self._continuation = []

        n = cfg.n_players
        buf[_Mem.TOUR] = 1

        # 1. Garnir les N rayons (1, 2, 2, 3, 3 Arbres debout ; 0 Souche)
        for r in range(n):
            for p_idx, trees in enumerate(cfg.dotation_arbres):
                buf[_Mem.PARCEL_TREES_STUMPS + r * MAX_P + p_idx] = trees & 0x0F
            # Machines : Bulldozer p=2, Abatteuse p=3 (ou p=1/p=2 sous levier V8.1)
            buf[_Mem.MACHINE_POS_STATUS + r * 2 + MACHINE_BULLDOZER] = cfg.bulldozer_init_parcel & 0x07
            buf[_Mem.MACHINE_POS_STATUS + r * 2 + MACHINE_ABATTEUSE] = cfg.abatteuse_init_parcel & 0x07

        # 2. Tuiles 2×N face Recto non construites
        for slot_idx in range(len(cfg.lisiere_slots)):
            buf[_Mem.LISIERE_STATE + slot_idx] = LISIERE_UNCONSTRUCTED

        # 3. Campement & Sac opaque initial :
        # - V9.0 : 0 Campement, 0 jeton Sabotage au sac (2×N Machines + Le Patron dès le Tour 1)
        # - V8.1 : N Sabotages tous posés au Campement, 0 au sac (2×N Machines dans le sac, sans Patron au T1)
        # - V8.0 : N − 1 Sabotages au Campement + 1 au sac à 4–6J (2 au sac à 3J)
        if cfg.is_v90:
            camp_sab = 0
            sac_sab = 0
        elif cfg.is_v81:
            camp_sab = n
            sac_sab = 0
        else:
            camp_sab = (n - 1) if not cfg.symmetric_core_only else (2 if n == 3 else 3)
            sac_sab = 2 if n == 3 else 1
        buf[_Mem.CAMPEMENT_STOCK] = camp_sab
        buf[_Mem.SABOTAGES_TOTAL] = camp_sab + sac_sab

        init_bag: list[int] = []
        for r in range(n):
            init_bag.append(machine_card_code(r, MACHINE_ABATTEUSE))
            init_bag.append(machine_card_code(r, MACHINE_BULLDOZER))
        for _ in range(sac_sab):
            init_bag.append(CARD_SABOTAGE)
        if cfg.is_v90:
            init_bag.append(CARD_PATRON)
        shuffled = shuffle_deterministic(
            init_bag, cfg.exp_seed, cfg.rep_id, SRC_MACHINE_SHUFFLE, 1, 0
        )
        buf[_Mem.BAG_LEN] = len(shuffled)
        buf[_Mem.BAG_CURSOR] = 0
        for i, code in enumerate(shuffled):
            buf[_Mem.BAG_CARDS + i] = code

        # 4. Réserves & Pièges (V9 : circuit fermé R sans pièges personnels ; V8 : 1 par rayon sauf R)
        if cfg.is_v90:
            buf[_Mem.FLAGS] |= 16  # patron_in_game = True dès le Tour 1
            buf[_Mem.PERSONAL_TRAP_RES_MASK] = 0
            buf[_Mem.R_TRAP_RESERVE] = cfg.r_traps_cap
            buf[_Mem.COL_FLIPPED_MASK] = 0
        else:
            trap_mask = 0
            for r in range(n):
                if not (cfg.accessories_enabled and cfg.peuples[r] == "R"):
                    trap_mask |= 1 << r
            buf[_Mem.PERSONAL_TRAP_RES_MASK] = trap_mask

        if cfg.accessories_enabled:
            seat_o = cfg.seat_of_peuple("O")
            if seat_o is not None:
                buf[_Mem.VIGIE_RAY] = seat_o + 1
            if cfg.has_entites_peuple:
                buf[_Mem.ALTERATION_RESERVE] = cfg.v81_alterations_cap
            if cfg.has_insectes_peuple:
                buf[_Mem.ESSAIM_RESERVE] = cfg.v81_essaim_cap
            need_setup = (
                cfg.seat_of_peuple("R") is not None
                or cfg.seat_of_peuple("E") is not None
                or cfg.seat_of_peuple("I") is not None
            )
            if need_setup:
                buf[_Mem.STEP] = STEP_0_SETUP
            else:
                buf[_Mem.FLAGS] |= 64  # setup_done
                buf[_Mem.STEP] = STEP_1_2_DEAL
        else:
            buf[_Mem.FLAGS] |= 64  # setup_done
            buf[_Mem.STEP] = STEP_1_2_DEAL

    def clone(self) -> GameState:
        return GameState(
            self.cfg,
            _raw_buf=bytearray(self._buf),
            _continuation=list(self._continuation),
        )

    def raw_used_bytes(self) -> bytes:
        end = _Mem.USED_BYTES if self.cfg.is_v90 else _Mem.V8_USED_BYTES
        return bytes(self._buf[:end])

    def get_observation(self, seat_id: int) -> PlayerObservation:
        assert 0 <= seat_id < self.cfg.n_players
        snap = bytearray(self._buf)
        # 1. Effacer intégralement l'ordre interne des jetons restant dans le sac opaque
        for i in range(BAG_CAPACITY):
            snap[_Mem.BAG_CARDS + i] = 0
        # 2. Tant que les paravents sont fermés, masquer la pioche, les dés et l'état tiré des saboteurs
        if not self.paravents_ouverts:
            own_card = self._buf[_Mem.HAND_CARD + seat_id]
            for s in range(self.cfg.n_players):
                if s != seat_id:
                    has_c = snap[_Mem.HAND_CARD + s] != CARD_NONE
                    snap[_Mem.HAND_CARD + s] = 0xFF if has_c else CARD_NONE
                    snap[_Mem.HAND_D1 + s] = 0
                    snap[_Mem.HAND_D2 + s] = 0
            if self.cfg.is_v90:
                for i in range(self.cfg.n_players * 2):
                    if (
                        snap[_Mem.DEF_LOC + i] == DEF_LOC_SABOTEUR_PARAVENT
                        and own_card != (CARD_SABOTEUR_BASE + i)
                    ):
                        snap[_Mem.DEF_LOC + i] = DEF_LOC_SABOTEUR_SAC
        return PlayerObservation(seat_id, self.cfg, bytes(snap))

    # --- Propriétés globales ---
    @property
    def tour(self) -> int:
        return self._buf[_Mem.TOUR]

    @tour.setter
    def tour(self, val: int) -> None:
        self._buf[_Mem.TOUR] = val

    @property
    def acte(self) -> int:
        return act_of_tour(self.tour)

    @property
    def step(self) -> int:
        return self._buf[_Mem.STEP]

    @step.setter
    def step(self, val: int) -> None:
        self._buf[_Mem.STEP] = val

    @property
    def coordonnateur(self) -> int:
        return 0

    @property
    def paravents_ouverts(self) -> bool:
        return bool(self._buf[_Mem.FLAGS] & 1)

    @paravents_ouverts.setter
    def paravents_ouverts(self, val: bool) -> None:
        if val:
            self._buf[_Mem.FLAGS] |= 1
        else:
            self._buf[_Mem.FLAGS] &= ~1

    @property
    def step2_locked(self) -> bool:
        return bool(self._buf[_Mem.FLAGS] & 2)

    @step2_locked.setter
    def step2_locked(self, val: bool) -> None:
        if val:
            self._buf[_Mem.FLAGS] |= 2
        else:
            self._buf[_Mem.FLAGS] &= ~2

    @property
    def repousse_finale_applied(self) -> bool:
        return bool(self._buf[_Mem.FLAGS] & 4)

    @repousse_finale_applied.setter
    def repousse_finale_applied(self, val: bool) -> None:
        if val:
            self._buf[_Mem.FLAGS] |= 4
        else:
            self._buf[_Mem.FLAGS] &= ~4

    @property
    def post_early_victory(self) -> bool:
        return bool(self._buf[_Mem.FLAGS] & 8)

    @post_early_victory.setter
    def post_early_victory(self, val: bool) -> None:
        if val:
            self._buf[_Mem.FLAGS] |= 8
        else:
            self._buf[_Mem.FLAGS] &= ~8

    @property
    def patron_in_game(self) -> bool:
        return bool(self._buf[_Mem.FLAGS] & 16)

    @patron_in_game.setter
    def patron_in_game(self, val: bool) -> None:
        if val:
            self._buf[_Mem.FLAGS] |= 16
        else:
            self._buf[_Mem.FLAGS] &= ~16

    @property
    def act3_second_die_boxed(self) -> bool:
        return bool(self._buf[_Mem.FLAGS] & 32)

    @act3_second_die_boxed.setter
    def act3_second_die_boxed(self, val: bool) -> None:
        if val:
            self._buf[_Mem.FLAGS] |= 32
        else:
            self._buf[_Mem.FLAGS] &= ~32

    @property
    def setup_done(self) -> bool:
        return bool(self._buf[_Mem.FLAGS] & 64)

    @setup_done.setter
    def setup_done(self, val: bool) -> None:
        if val:
            self._buf[_Mem.FLAGS] |= 64
        else:
            self._buf[_Mem.FLAGS] &= ~64

    @property
    def campement_sabotage_stock(self) -> int:
        return self._buf[_Mem.CAMPEMENT_STOCK]

    @campement_sabotage_stock.setter
    def campement_sabotage_stock(self, val: int) -> None:
        self._buf[_Mem.CAMPEMENT_STOCK] = val

    @property
    def depot_sabotage_stock(self) -> int:
        return self._buf[_Mem.CAMPEMENT_STOCK]

    @depot_sabotage_stock.setter
    def depot_sabotage_stock(self, val: int) -> None:
        self._buf[_Mem.CAMPEMENT_STOCK] = val

    @property
    def depot_insects(self) -> int:
        return 0

    @property
    def alteration_reserve(self) -> int:
        return self._buf[_Mem.ALTERATION_RESERVE]

    @alteration_reserve.setter
    def alteration_reserve(self, val: int) -> None:
        self._buf[_Mem.ALTERATION_RESERVE] = val

    @property
    def essaim_reserve(self) -> int:
        return self._buf[_Mem.ESSAIM_RESERVE]

    @essaim_reserve.setter
    def essaim_reserve(self, val: int) -> None:
        self._buf[_Mem.ESSAIM_RESERVE] = val

    @property
    def v9_col_flipped_mask(self) -> int:
        return self._buf[_Mem.COL_FLIPPED_MASK]

    def is_col_flipped(self, col_1_6: int) -> bool:
        return bool(self._buf[_Mem.COL_FLIPPED_MASK] & (1 << (col_1_6 - 1)))

    def set_col_flipped(self, col_1_6: int, flipped: bool) -> None:
        if flipped:
            self._buf[_Mem.COL_FLIPPED_MASK] |= 1 << (col_1_6 - 1)
        else:
            self._buf[_Mem.COL_FLIPPED_MASK] &= ~(1 << (col_1_6 - 1))

    def flip_leftmost_unflipped_col(self) -> int | None:
        mask = self._buf[_Mem.COL_FLIPPED_MASK]
        for col in range(1, TRACK_LEN + 1):
            bit = 1 << (col - 1)
            if not (mask & bit):
                self._buf[_Mem.COL_FLIPPED_MASK] = mask | bit
                return col
        return None

    def all_cols_flipped(self) -> bool:
        return (self._buf[_Mem.COL_FLIPPED_MASK] & 0x3F) == 0x3F

    def v9_active_col_tactic(self, col_1_6: int) -> str:
        return v9_col_tactic_at(
            col_1_6,
            self.is_col_flipped(col_1_6),
            three_tactics=self.cfg.v90_piste_3_tactiques,
        )

    @property
    def r_trap_reserve(self) -> int:
        return self._buf[_Mem.R_TRAP_RESERVE]

    @r_trap_reserve.setter
    def r_trap_reserve(self, val: int) -> None:
        assert 0 <= val <= 3
        self._buf[_Mem.R_TRAP_RESERVE] = val

    def count_r_traps_on_board(self) -> int:
        cnt = 0
        for r in range(self.cfg.n_players):
            base = _Mem.PARCEL_PERSONAL_TRAP + r * MAX_P
            for off in range(self.cfg.p_max):
                if self._buf[base + off] == 1:
                    cnt += 1
        return cnt

    def list_r_traps_on_board(self) -> list[tuple[int, int]]:
        out: list[tuple[int, int]] = []
        for r in range(self.cfg.n_players):
            for p in range(1, self.cfg.p_max + 1):
                if self.get_parcel_personal_trap(r, p) == 1:
                    out.append((r, p))
        return out

    @property
    def sabotages_total_in_game(self) -> int:
        return self._buf[_Mem.SABOTAGES_TOTAL]

    @property
    def reshuffle_count(self) -> int:
        return self._buf[_Mem.RESHUF_COUNT]

    # --- Early closure snapshot (Double Horizon T8) ---
    def record_early_closure_snapshot(
        self,
        *,
        tour: int,
        cause_code: int,
        arbres: int,
        repousse_trees: int,
    ) -> None:
        self._buf[_Mem.EARLY_CLOSURE_TOUR] = tour
        self._buf[_Mem.EARLY_CLOSURE_CAUSE] = cause_code
        self._buf[_Mem.EARLY_CLOSURE_ARBRES] = arbres
        self._buf[_Mem.EARLY_CLOSURE_REPOUSSE] = repousse_trees

    @property
    def early_closure_arbres(self) -> int:
        return self._buf[_Mem.EARLY_CLOSURE_ARBRES]

    def get_early_closure_snapshot(self) -> tuple[int, int, int, int, int] | None:
        c = self._buf[_Mem.EARLY_CLOSURE_CAUSE]
        if c == EARLY_CLOSURE_NONE:
            return None
        arbres = self._buf[_Mem.EARLY_CLOSURE_ARBRES]
        return (
            self._buf[_Mem.EARLY_CLOSURE_TOUR],
            c,
            arbres,
            arbres,
            self._buf[_Mem.EARLY_CLOSURE_REPOUSSE],
        )

    # --- Forêt, Routes & Dernier Rempart ---
    def get_parcel_arbres(self, r: int, p: int) -> int:
        return self._buf[_Mem.PARCEL_TREES_STUMPS + r * MAX_P + (p - 1)] & 0x0F

    def get_parcel_souches(self, r: int, p: int) -> int:
        return (self._buf[_Mem.PARCEL_TREES_STUMPS + r * MAX_P + (p - 1)] >> 4) & 0x0F

    def set_parcel_arbres_souches(self, r: int, p: int, arbres: int, souches: int) -> None:
        assert 0 <= arbres <= 3 and 0 <= souches <= 3
        self._buf[_Mem.PARCEL_TREES_STUMPS + r * MAX_P + (p - 1)] = (arbres & 0x0F) | (
            (souches & 0x0F) << 4
        )

    def is_route_forestiere(self, r: int, p: int) -> bool:
        return self._buf[_Mem.PARCEL_TREES_STUMPS + r * MAX_P + (p - 1)] == 0

    def is_ray_razed(self, r: int) -> bool:
        base = _Mem.PARCEL_TREES_STUMPS + r * MAX_P
        for off in range(self.cfg.p_max):
            if self._buf[base + off] != 0:
                return False
        return True

    def dernier_rempart_of_ray(self, r: int) -> int | None:
        base = _Mem.PARCEL_TREES_STUMPS + r * MAX_P
        for p in range(self.cfg.p_max, 0, -1):
            if self._buf[base + (p - 1)] != 0:
                return p
        return None

    def last_non_razed_parcel(self, r: int) -> int | None:
        return self.dernier_rempart_of_ray(r)

    def first_non_razed_from_border(self, r: int) -> int | None:
        base = _Mem.PARCEL_TREES_STUMPS + r * MAX_P
        for p in range(1, self.cfg.p_max + 1):
            if self._buf[base + (p - 1)] != 0:
                return p
        return None

    def is_dernier_rempart(self, r: int, p: int) -> bool:
        dr = self.dernier_rempart_of_ray(r)
        return dr is not None and dr == p

    def next_non_razed_towards_heart(self, r: int, from_p: int) -> int | None:
        base = _Mem.PARCEL_TREES_STUMPS + r * MAX_P
        for p in range(from_p + 1, self.cfg.p_max + 1):
            if self._buf[base + (p - 1)] != 0:
                return p
        return None

    def next_non_razed_towards_border(self, r: int, from_p: int) -> int | None:
        base = _Mem.PARCEL_TREES_STUMPS + r * MAX_P
        for p in range(from_p - 1, 0, -1):
            if self._buf[base + (p - 1)] != 0:
                return p
        return None

    def total_arbres_rayon(self, r: int) -> int:
        base = _Mem.PARCEL_TREES_STUMPS + r * MAX_P
        return sum(self._buf[base + off] & 0x0F for off in range(self.cfg.p_max))

    def total_souches_rayon(self, r: int) -> int:
        base = _Mem.PARCEL_TREES_STUMPS + r * MAX_P
        return sum((self._buf[base + off] >> 4) & 0x0F for off in range(self.cfg.p_max))

    def total_arbres_plateau(self) -> int:
        return sum(self.total_arbres_rayon(r) for r in range(self.cfg.n_players))

    def total_souches_plateau(self) -> int:
        return sum(self.total_souches_rayon(r) for r in range(self.cfg.n_players))

    def total_arbres_communs_plateau(self) -> int:
        return self.total_arbres_plateau()

    def total_power_tokens_plateau(self) -> int:
        return 0

    def total_blue_tokens_plateau(self) -> int:
        return 0

    # --- Insectes, Pièges & Nids ---
    def get_parcel_insectes(self, r: int, p: int) -> int:
        return self._buf[_Mem.PARCEL_INSECTS + r * MAX_P + (p - 1)]

    def set_parcel_insectes(self, r: int, p: int, count: int) -> None:
        assert 0 <= count <= 5
        self._buf[_Mem.PARCEL_INSECTS + r * MAX_P + (p - 1)] = count

    def count_total_insects_on_board(self) -> int:
        tot = 0
        for r in range(self.cfg.n_players):
            base = _Mem.PARCEL_INSECTS + r * MAX_P
            for off in range(self.cfg.p_max):
                tot += self._buf[base + off]
        return tot

    def get_parcel_personal_trap(self, r: int, p: int) -> int:
        return self._buf[_Mem.PARCEL_PERSONAL_TRAP + r * MAX_P + (p - 1)]

    def set_parcel_personal_trap(self, r: int, p: int, val: int) -> None:
        assert val in (0, 1)
        self._buf[_Mem.PARCEL_PERSONAL_TRAP + r * MAX_P + (p - 1)] = val

    def ray_has_personal_trap_in_reserve(self, ray: int) -> bool:
        return bool(self._buf[_Mem.PERSONAL_TRAP_RES_MASK] & (1 << ray))

    def set_ray_personal_trap_in_reserve(self, ray: int, in_reserve: bool) -> None:
        if in_reserve:
            self._buf[_Mem.PERSONAL_TRAP_RES_MASK] |= 1 << ray
        else:
            self._buf[_Mem.PERSONAL_TRAP_RES_MASK] &= ~(1 << ray)

    def ray_has_personal_trap(self, ray: int) -> bool:
        base = _Mem.PARCEL_PERSONAL_TRAP + ray * MAX_P
        return any(self._buf[base + off] == 1 for off in range(self.cfg.p_max))

    def get_croc_parcel(self) -> tuple[int, int] | None:
        loc = self._buf[_Mem.CROC_LOC]
        if loc == 0:
            return None
        idx = loc - 1
        return idx // MAX_P, (idx % MAX_P) + 1

    def set_croc_parcel(self, ray: int, p: int) -> None:
        idx = ray * MAX_P + (p - 1)
        assert self._buf[_Mem.PARCEL_PERSONAL_TRAP + idx] == 0, "Unicité stricte des Pièges violée"
        self._buf[_Mem.CROC_LOC] = idx + 1

    def clear_croc(self) -> None:
        self._buf[_Mem.CROC_LOC] = 0

    def get_parcel_piege(self, r: int, p: int) -> int:
        idx = r * MAX_P + (p - 1)
        if self._buf[_Mem.PARCEL_PERSONAL_TRAP + idx] == 1 or self._buf[_Mem.CROC_LOC] == idx + 1:
            return PIEGE_ACTIF
        return PIEGE_AUCUN

    def set_parcel_piege(self, r: int, p: int, val: int) -> None:
        if self.cfg.is_v90:
            if val == PIEGE_ACTIF:
                self.place_r_trap(r, p)
            else:
                self.remove_r_trap_to_reserve(r, p)
            return
        if val == PIEGE_ACTIF:
            idx = r * MAX_P + (p - 1)
            assert self._buf[_Mem.CROC_LOC] != idx + 1, "Unicité stricte des Pièges violée"
            self.set_parcel_personal_trap(r, p, 1)
            self.set_ray_personal_trap_in_reserve(r, False)
        else:
            if self.get_parcel_personal_trap(r, p) == 1:
                self.set_parcel_personal_trap(r, p, 0)
                if not (self.cfg.accessories_enabled and self.cfg.peuples[r] == "R"):
                    self.set_ray_personal_trap_in_reserve(r, True)

    def place_r_trap(self, r: int, p: int) -> None:
        assert self.cfg.is_v90
        assert self.r_trap_reserve >= 1, "Aucun Piège R en réserve"
        assert self.get_parcel_personal_trap(r, p) == 0, "Parcelle déjà piégée"
        self.set_parcel_personal_trap(r, p, 1)
        self.r_trap_reserve = self.r_trap_reserve - 1

    def remove_r_trap_to_reserve(self, r: int, p: int) -> bool:
        if self.get_parcel_personal_trap(r, p) != 1:
            return False
        self.set_parcel_personal_trap(r, p, 0)
        if self.cfg.is_v90:
            self.r_trap_reserve = min(self.cfg.r_traps_cap, self.r_trap_reserve + 1)
        return True

    def move_r_trap(self, src_r: int, src_p: int, dst_r: int, dst_p: int) -> None:
        assert self.cfg.is_v90
        assert (src_r, src_p) != (dst_r, dst_p)
        assert self.get_parcel_personal_trap(src_r, src_p) == 1, "Piège source absent"
        assert self.get_parcel_personal_trap(dst_r, dst_p) == 0, "Parcelle destination déjà piégée"
        self.set_parcel_personal_trap(src_r, src_p, 0)
        self.set_parcel_personal_trap(dst_r, dst_p, 1)

    def get_parcel_nid(self, r: int, p: int) -> tuple[int, bool]:
        raw = self._buf[_Mem.PARCEL_NID + r * MAX_P + (p - 1)]
        return raw & 0x07, bool(raw & 0x08)

    def set_parcel_nid(self, r: int, p: int, m_num: int, eclos_ce_tour: bool = False) -> None:
        val = (m_num & 0x07) | (0x08 if (m_num > 0 and eclos_ce_tour) else 0)
        self._buf[_Mem.PARCEL_NID + r * MAX_P + (p - 1)] = val

    def get_nid_position(self, m_num: int) -> tuple[int, int, bool] | None:
        for r in range(self.cfg.n_players):
            for p in range(1, self.cfg.p_max + 1):
                num, eclos = self.get_parcel_nid(r, p)
                if num == m_num:
                    return (r, p, eclos)
        return None

    def clear_nid(self, m_num: int) -> None:
        pos = self.get_nid_position(m_num)
        if pos is not None:
            self.set_parcel_nid(pos[0], pos[1], 0, False)

    def set_nid_activated(self, m_num: int, eclos_ce_tour: bool) -> None:
        pos = self.get_nid_position(m_num)
        if pos is not None:
            self.set_parcel_nid(pos[0], pos[1], m_num, eclos_ce_tour)

    # --- Duel & Vigie ---
    def get_duel_parcel(self) -> tuple[int, int] | None:
        loc = self._buf[_Mem.DUEL_LOC]
        if loc == 0:
            return None
        idx = loc - 1
        return idx // MAX_P, (idx % MAX_P) + 1

    def get_duel_state(self) -> tuple[int, int, int]:
        dp = self.get_duel_parcel()
        if dp is None:
            return (DUEL_NONE, -1, -1)
        return (DUEL_ACTIF, dp[0], dp[1])

    def set_duel_parcel(self, ray: int, p: int) -> None:
        self._buf[_Mem.DUEL_LOC] = ray * MAX_P + (p - 1) + 1

    def clear_duel(self) -> None:
        self._buf[_Mem.DUEL_LOC] = 0

    @property
    def vigie_ray(self) -> int | None:
        v = self._buf[_Mem.VIGIE_RAY]
        return (v - 1) if v >= 1 else None

    def set_vigie_ray(self, ray: int | None) -> None:
        self._buf[_Mem.VIGIE_RAY] = 0 if ray is None else (ray + 1)

    def get_vigie_signal(self) -> tuple[bool, int, int, bool]:
        vr = self.vigie_ray
        if vr is None:
            return (False, VIGIE_KIND_RAY, 0, False)
        return (True, VIGIE_KIND_RAY, vr, True)

    # --- Machines, Altérations & Marqueurs d'engagement ---
    def get_machine_pos_status(self, ray: int, m_type: int) -> tuple[int, int, bool]:
        raw = self._buf[_Mem.MACHINE_POS_STATUS + ray * 2 + m_type]
        return raw & 0x07, (raw >> 3) & 0x03, False

    def set_machine_pos_status(
        self, ray: int, m_type: int, pos: int, status: int, _pending: bool = False
    ) -> None:
        val = (0 if status == MACHINE_STATUS_RETIRED else (pos & 0x07)) | ((status & 0x03) << 3)
        self._buf[_Mem.MACHINE_POS_STATUS + ray * 2 + m_type] = val

    def get_machine_tokens(self, _ray: int, _m_type: int) -> tuple[int, int]:
        return (0, 0)

    def machines_on_parcel(self, ray: int, p: int) -> tuple[int, ...]:
        out: list[int] = []
        for m_type in (MACHINE_ABATTEUSE, MACHINE_BULLDOZER):
            pos, st, _ = self.get_machine_pos_status(ray, m_type)
            if st != MACHINE_STATUS_RETIRED and pos == p:
                out.append(m_type)
        return tuple(out)

    def count_ratissage_on_ray(self, _ray: int) -> int:
        return 0

    def has_machine_alteration(self, ray: int, m_type: int) -> bool:
        bit = ray * 2 + m_type
        mask = self._buf[_Mem.MACHINE_ALTERATION_MASK] | (
            self._buf[_Mem.MACHINE_ALTERATION_MASK + 1] << 8
        )
        return bool(mask & (1 << bit))

    def set_machine_alteration(self, ray: int, m_type: int, active: bool) -> None:
        bit = ray * 2 + m_type
        mask = self._buf[_Mem.MACHINE_ALTERATION_MASK] | (
            self._buf[_Mem.MACHINE_ALTERATION_MASK + 1] << 8
        )
        if active:
            mask |= 1 << bit
        else:
            mask &= ~(1 << bit)
        self._buf[_Mem.MACHINE_ALTERATION_MASK] = mask & 0xFF
        self._buf[_Mem.MACHINE_ALTERATION_MASK + 1] = (mask >> 8) & 0xFF

    def count_alterations_on_machines(self) -> int:
        mask = self._buf[_Mem.MACHINE_ALTERATION_MASK] | (
            self._buf[_Mem.MACHINE_ALTERATION_MASK + 1] << 8
        )
        return mask.bit_count()

    def get_machine_engaged_col(self, ray: int, m_type: int) -> int:
        return self._buf[_Mem.MACHINE_ENGAGED_COL + ray * 2 + m_type]

    def get_machine_marker_kind(self, ray: int, m_type: int) -> int:
        return self._buf[_Mem.MACHINE_MARKER_KIND + ray * 2 + m_type]

    def engage_machine_on_column(
        self, ray: int, m_type: int, col_1_6: int, marker_kind: int
    ) -> None:
        assert 1 <= col_1_6 <= TRACK_LEN and marker_kind in (
            MARKER_MACHINE_TOKEN,
            MARKER_PATRON_TOKEN,
            MARKER_PATRON_DIE,
        )
        idx = ray * 2 + m_type
        self._buf[_Mem.MACHINE_ENGAGED_COL + idx] = col_1_6
        self._buf[_Mem.MACHINE_MARKER_KIND + idx] = marker_kind

    def move_machine_marker_column(self, ray: int, m_type: int, dst_col_1_6: int) -> None:
        assert 1 <= dst_col_1_6 <= TRACK_LEN
        idx = ray * 2 + m_type
        assert self._buf[_Mem.MACHINE_ENGAGED_COL + idx] != 0
        self._buf[_Mem.MACHINE_ENGAGED_COL + idx] = dst_col_1_6

    def release_machine_marker_to_discard(self, ray: int, m_type: int) -> int:
        """Retire le marqueur de la piste : jeton vers Défausse du tour (V8) ou directement au sac (V9)."""
        idx = ray * 2 + m_type
        mk = self._buf[_Mem.MACHINE_MARKER_KIND + idx]
        self._buf[_Mem.MACHINE_ENGAGED_COL + idx] = 0
        self._buf[_Mem.MACHINE_MARKER_KIND + idx] = MARKER_NONE
        if self.cfg.is_v90:
            if mk == MARKER_MACHINE_TOKEN:
                self.return_cards_directly_to_bag((machine_card_code(ray, m_type),))
            elif mk == MARKER_PATRON_TOKEN:
                self.return_cards_directly_to_bag((CARD_PATRON,))
            return mk
        if mk == MARKER_MACHINE_TOKEN:
            self.push_turn_discard(machine_card_code(ray, m_type))
        elif mk == MARKER_PATRON_TOKEN:
            self.push_turn_discard(CARD_PATRON)
        return mk

    def release_machine_marker_code(self, ray: int, m_type: int) -> int:
        """Retire le marqueur de la piste sans toucher ni au sac ni à la défausse ; retourne le code carte."""
        idx = ray * 2 + m_type
        mk = self._buf[_Mem.MACHINE_MARKER_KIND + idx]
        self._buf[_Mem.MACHINE_ENGAGED_COL + idx] = 0
        self._buf[_Mem.MACHINE_MARKER_KIND + idx] = MARKER_NONE
        if mk == MARKER_MACHINE_TOKEN:
            return machine_card_code(ray, m_type)
        if mk == MARKER_PATRON_TOKEN:
            return CARD_PATRON
        return CARD_NONE

    def count_markers_on_column(self, col_1_6: int) -> int:
        cnt = 0
        for idx in range(self.cfg.n_players * 2):
            if self._buf[_Mem.MACHINE_ENGAGED_COL + idx] == col_1_6:
                cnt += 1
        return cnt

    # --- Sac opaque, Défausse du tour & Paravents (0 fouille du sac !) ---
    @property
    def deck_len(self) -> int:
        return self._buf[_Mem.BAG_LEN]

    @property
    def deck_cursor(self) -> int:
        return self._buf[_Mem.BAG_CURSOR]

    @property
    def deck_remaining_count(self) -> int:
        return max(0, self._buf[_Mem.BAG_LEN] - self._buf[_Mem.BAG_CURSOR])

    def remaining_bag_cards(self) -> tuple[int, ...]:
        cur = self._buf[_Mem.BAG_CURSOR]
        end = self._buf[_Mem.BAG_LEN]
        return tuple(self._buf[_Mem.BAG_CARDS + i] for i in range(cur, end))

    def set_bag_cards(self, cards: Sequence[int]) -> None:
        assert len(cards) <= BAG_CAPACITY
        for i in range(BAG_CAPACITY):
            self._buf[_Mem.BAG_CARDS + i] = cards[i] if i < len(cards) else 0
        self._buf[_Mem.BAG_LEN] = len(cards)
        self._buf[_Mem.BAG_CURSOR] = 0

    def push_turn_discard(self, card_code: int) -> None:
        assert card_code != CARD_NONE
        if self.cfg.is_v90:
            self.return_cards_directly_to_bag((card_code,))
            return
        dlen = self._buf[_Mem.DISCARD_LEN]
        assert dlen < DISCARD_CAPACITY, "Défausse du tour saturée"
        self._buf[_Mem.DISCARD_CARDS + dlen] = card_code
        self._buf[_Mem.DISCARD_LEN] = dlen + 1

    def turn_discard_cards(self) -> tuple[int, ...]:
        dlen = self._buf[_Mem.DISCARD_LEN]
        return tuple(self._buf[_Mem.DISCARD_CARDS + i] for i in range(dlen))

    def mark_machine_token_boxed(self, ray: int, m_type: int) -> None:
        bit = ray * 2 + m_type
        mask = self._buf[_Mem.BOXED_MACHINE_MASK] | (self._buf[_Mem.BOXED_MACHINE_MASK + 1] << 8)
        mask |= 1 << bit
        self._buf[_Mem.BOXED_MACHINE_MASK] = mask & 0xFF
        self._buf[_Mem.BOXED_MACHINE_MASK + 1] = (mask >> 8) & 0xFF

    def is_machine_token_boxed(self, ray: int, m_type: int) -> bool:
        bit = ray * 2 + m_type
        mask = self._buf[_Mem.BOXED_MACHINE_MASK] | (self._buf[_Mem.BOXED_MACHINE_MASK + 1] << 8)
        return bool(mask & (1 << bit))

    def draw_from_bag_skipping_razed(self) -> tuple[int, int]:
        """Pioche 1 jeton sans fouille ; écarte dans la boîte et repioche si machine d'un rayon déjà rasé (§ 5.1).

        Retourne `(card_code, boxed_razed_count)`.
        """
        boxed = 0
        while self._buf[_Mem.BAG_CURSOR] < self._buf[_Mem.BAG_LEN]:
            cur = self._buf[_Mem.BAG_CURSOR]
            card = self._buf[_Mem.BAG_CARDS + cur]
            self._buf[_Mem.BAG_CARDS + cur] = 0
            self._buf[_Mem.BAG_CURSOR] = cur + 1
            if 1 <= card <= 12:
                m_ray, m_type = unpack_machine_card(card)
                if self.is_ray_razed(m_ray):
                    self.mark_machine_token_boxed(m_ray, m_type)
                    boxed += 1
                    continue
            return card, boxed
        return CARD_NONE, boxed

    def seed_sabotage_from_campement_into_bag(self, *, salt: int = 0) -> bool:
        """Verbe officiel 'Semer au sac' : glisse 1 Sabotage disponible du Campement dans le sac opaque."""
        if self._buf[_Mem.CAMPEMENT_STOCK] <= 0:
            return False
        self._buf[_Mem.CAMPEMENT_STOCK] -= 1
        rem = list(self.remaining_bag_cards())
        rem.append(CARD_SABOTAGE)
        shuffled = shuffle_deterministic(
            rem,
            self.cfg.exp_seed,
            self.cfg.rep_id,
            SRC_MACHINE_SHUFFLE,
            self.tour,
            100 + salt,
        )
        self.set_bag_cards(shuffled)
        return True

    def return_cards_directly_to_bag(self, cards: Sequence[int]) -> int:
        """Remet directement un ou plusieurs jetons dans le sac opaque (V9.0, 0 défausse) et mélange."""
        valid = [c for c in cards if c != CARD_NONE]
        if not valid:
            return 0
        rem = list(self.remaining_bag_cards())
        rem.extend(valid)
        self._buf[_Mem.RESHUF_COUNT] = min(255, self._buf[_Mem.RESHUF_COUNT] + 1)
        shuffled = shuffle_deterministic(
            rem,
            self.cfg.exp_seed,
            self.cfg.rep_id,
            SRC_MACHINE_SHUFFLE,
            self.tour,
            200 + self._buf[_Mem.RESHUF_COUNT],
        )
        self.set_bag_cards(shuffled)
        return len(valid)

    def return_turn_discard_and_shuffle_bag_6_3(self, *, inject_patron: bool = False) -> int:
        """Remet toute la Défausse du tour dans le sac en un seul geste (+ jeton Patron fin T1) et mélange."""
        rem = list(self.remaining_bag_cards())
        disc = list(self.turn_discard_cards())
        had_discard = len(disc)
        for i in range(DISCARD_CAPACITY):
            self._buf[_Mem.DISCARD_CARDS + i] = 0
        self._buf[_Mem.DISCARD_LEN] = 0
        pool = rem + disc
        if inject_patron:
            pool.append(CARD_PATRON)
            self.patron_in_game = True
        self._buf[_Mem.RESHUF_COUNT] = min(255, self._buf[_Mem.RESHUF_COUNT] + 1)
        shuffled = shuffle_deterministic(
            pool,
            self.cfg.exp_seed,
            self.cfg.rep_id,
            SRC_MACHINE_SHUFFLE,
            self.tour + 1,
            self._buf[_Mem.RESHUF_COUNT],
        )
        self.set_bag_cards(shuffled)
        return had_discard

    def get_player_hand(self, seat: int) -> tuple[int, int, int, int, int]:
        c = self._buf[_Mem.HAND_CARD + seat]
        d1 = self._buf[_Mem.HAND_D1 + seat]
        d2 = self._buf[_Mem.HAND_D2 + seat]
        lec = 0
        if 1 <= c <= 12 and d1 > 0:
            if d2 > 0:
                if self.cfg.is_v90:
                    lec = d1 if d1 == d2 else 0
                else:
                    lec = min(d1, d2)
            else:
                lec = d1
        return (c, d1, d2, lec, 0)

    def set_player_hand(
        self, seat: int, card: int, d1: int = 0, d2: int = 0, _lec: int = 0, _bound: int = 0
    ) -> None:
        self._buf[_Mem.HAND_CARD + seat] = card
        self._buf[_Mem.HAND_D1 + seat] = d1
        self._buf[_Mem.HAND_D2 + seat] = d2

    def clear_player_dice(self, seat: int) -> None:
        self._buf[_Mem.HAND_D1 + seat] = 0
        self._buf[_Mem.HAND_D2 + seat] = 0

    # --- Le Patron (figurine devant rayon -> devant paravent -> retirée) ---
    @property
    def patron_figurine_ray(self) -> int | None:
        v = self._buf[_Mem.PATRON_FIGURINE]
        return (v - 1) if 1 <= v <= 6 else None

    @property
    def patron_figurine_screen_seat(self) -> int | None:
        v = self._buf[_Mem.PATRON_FIGURINE]
        return (v - 7) if 7 <= v <= 12 else None

    def set_patron_figurine_at_ray(self, ray: int) -> None:
        self._buf[_Mem.PATRON_FIGURINE] = ray + 1

    def move_patron_figurine_to_screen(self, seat: int) -> None:
        self._buf[_Mem.PATRON_FIGURINE] = 7 + seat

    def clear_patron_figurine(self) -> None:
        self._buf[_Mem.PATRON_FIGURINE] = 0

    def is_ray_under_patron_inspection(self, ray: int) -> bool:
        return self.patron_figurine_ray == ray

    @property
    def patron_drawer_seat(self) -> int | None:
        v = self._buf[_Mem.TRANS_PATRON_DRAWER_SEAT]
        return (v - 1) if v > 0 else None

    def set_patron_drawer_seat(self, seat: int | None) -> None:
        self._buf[_Mem.TRANS_PATRON_DRAWER_SEAT] = 0 if seat is None else (seat + 1)

    @property
    def patron_dismantled_this_turn(self) -> int:
        return self._buf[_Mem.TRANS_PATRON_DISMANTLED]

    def increment_patron_dismantled_this_turn(self) -> None:
        self._buf[_Mem.TRANS_PATRON_DISMANTLED] += 1

    # --- Défenseurs & Postures ---
    def get_player_def_loc_raw(self, seat: int, def_idx: int) -> int:
        return self._buf[_Mem.DEF_LOC + seat * 2 + def_idx]

    def decode_def_loc(self, raw_loc: int) -> tuple[str, int, int]:
        if raw_loc == 0:
            return ("MAIN", -1, -1)
        if 1 <= raw_loc <= 30:
            idx = raw_loc - 1
            return ("FORET", idx // MAX_P, (idx % MAX_P) + 1)
        if 31 <= raw_loc <= 42:
            return ("LISIERE", raw_loc - 31, 0)
        if 43 <= raw_loc <= 48:
            return ("REVE", raw_loc - 42, 0)
        if raw_loc == 49:
            return ("DEPOT", 0, 0)
        if raw_loc in (DEF_LOC_SABOTEUR_SAC, DEF_LOC_SABOTEUR_PARAVENT):
            return ("SABOTAGE_SAC", -1, -1)
        return ("MAIN", -1, -1)

    def hand_defenders_indices(self, seat: int) -> tuple[int, ...]:
        return tuple(d_idx for d_idx in (0, 1) if self._buf[_Mem.DEF_LOC + seat * 2 + d_idx] == 0)

    def next_hand_defender_idx(self, seat: int) -> int | None:
        for d_idx in (0, 1):
            if self._buf[_Mem.DEF_LOC + seat * 2 + d_idx] == 0:
                return d_idx
        return None

    def player_has_defender_in_sabotage_cycle(self, seat: int) -> bool:
        for d_idx in (0, 1):
            if self._buf[_Mem.DEF_LOC + seat * 2 + d_idx] in (
                DEF_LOC_SABOTEUR_SAC,
                DEF_LOC_SABOTEUR_PARAVENT,
            ):
                return True
        return False

    def public_saboteurs_in_cycle_count(self) -> int:
        cnt = 0
        for i in range(self.cfg.n_players * 2):
            if self._buf[_Mem.DEF_LOC + i] in (DEF_LOC_SABOTEUR_SAC, DEF_LOC_SABOTEUR_PARAVENT):
                cnt += 1
        return cnt

    def infiltrate_defender_to_bag(self, seat: int, def_idx: int) -> bool:
        """V9 Accalmie : glisse un Défenseur présent en forêt dans le sac opaque (max 1 par joueur)."""
        assert self.cfg.is_v90
        raw = self._buf[_Mem.DEF_LOC + seat * 2 + def_idx]
        if not (1 <= raw <= 30):
            return False
        other_raw = self._buf[_Mem.DEF_LOC + seat * 2 + (1 - def_idx)]
        if other_raw in (DEF_LOC_SABOTEUR_SAC, DEF_LOC_SABOTEUR_PARAVENT):
            return False
        idx = raw - 1
        assert self._buf[_Mem.PARCEL_DEFENDERS + idx] > 0
        self._buf[_Mem.PARCEL_DEFENDERS + idx] -= 1
        self._buf[_Mem.DEF_LOC + seat * 2 + def_idx] = DEF_LOC_SABOTEUR_SAC
        self.set_defender_couche(seat, def_idx, False)
        if def_idx == 1:
            self.set_player_def2_definitif(seat, False)
        self.return_cards_directly_to_bag((saboteur_card_code(seat, def_idx),))
        return True

    def set_saboteur_drawn_to_paravent(self, owner_seat: int, def_idx: int) -> None:
        assert self._buf[_Mem.DEF_LOC + owner_seat * 2 + def_idx] == DEF_LOC_SABOTEUR_SAC
        self._buf[_Mem.DEF_LOC + owner_seat * 2 + def_idx] = DEF_LOC_SABOTEUR_PARAVENT

    def reset_saboteur_paravent_to_sac(self) -> None:
        """Remet en état `SAC` (50) tout saboteur actuellement masqué sous paravent (`51`)."""
        for i in range(self.cfg.n_players * 2):
            if self._buf[_Mem.DEF_LOC + i] == DEF_LOC_SABOTEUR_PARAVENT:
                self._buf[_Mem.DEF_LOC + i] = DEF_LOC_SABOTEUR_SAC

    def restore_defender_saboteur_cycle(
        self, owner_seat: int, def_idx: int, *, in_paravent: bool = False
    ) -> None:
        """Restaure directement un Défenseur dans le cycle Sabotage (`SAC` 50 ou `PARAVENT` 51)."""
        assert self.cfg.is_v90
        self._buf[_Mem.DEF_LOC + owner_seat * 2 + def_idx] = (
            DEF_LOC_SABOTEUR_PARAVENT if in_paravent else DEF_LOC_SABOTEUR_SAC
        )

    def return_saboteur_to_owner_hand(self, owner_seat: int, def_idx: int) -> None:
        raw = self._buf[_Mem.DEF_LOC + owner_seat * 2 + def_idx]
        assert raw in (DEF_LOC_SABOTEUR_SAC, DEF_LOC_SABOTEUR_PARAVENT)
        self._buf[_Mem.DEF_LOC + owner_seat * 2 + def_idx] = 0
        self.set_defender_couche(owner_seat, def_idx, False)
        if def_idx == 1:
            self.set_player_def2_definitif(owner_seat, False)

    def return_one_defender_from_parcel_of_seat(self, ray: int, p: int, owner_seat: int) -> int | None:
        target = ray * MAX_P + (p - 1) + 1
        for d_idx in (1, 0):
            if self._buf[_Mem.DEF_LOC + owner_seat * 2 + d_idx] == target:
                self.remove_player_defender(owner_seat, d_idx)
                return d_idx
        return None

    def is_player_def2_definitif(self, seat: int) -> bool:
        return bool(self._buf[_Mem.DEF_FACE2_MASK] & (1 << seat))

    def set_player_def2_definitif(self, seat: int, is_definitif: bool) -> None:
        if is_definitif:
            self._buf[_Mem.DEF_FACE2_MASK] |= 1 << seat
        else:
            self._buf[_Mem.DEF_FACE2_MASK] &= ~(1 << seat)

    def flip_defender2_to_definitif_in_place(self, seat: int) -> None:
        self.set_player_def2_definitif(seat, True)

    def is_defender_couche(self, seat: int, def_idx: int) -> bool:
        bit = seat * 2 + def_idx
        mask = self._buf[_Mem.DEF_COUCHE_MASK] | (self._buf[_Mem.DEF_COUCHE_MASK + 1] << 8)
        return bool(mask & (1 << bit))

    def set_defender_couche(self, seat: int, def_idx: int, couche: bool) -> None:
        bit = seat * 2 + def_idx
        mask = self._buf[_Mem.DEF_COUCHE_MASK] | (self._buf[_Mem.DEF_COUCHE_MASK + 1] << 8)
        if couche:
            mask |= 1 << bit
        else:
            mask &= ~(1 << bit)
        self._buf[_Mem.DEF_COUCHE_MASK] = mask & 0xFF
        self._buf[_Mem.DEF_COUCHE_MASK + 1] = (mask >> 8) & 0xFF

    def get_parcel_defenseurs(self, r: int, p: int) -> int:
        return self._buf[_Mem.PARCEL_DEFENDERS + r * MAX_P + (p - 1)]

    def count_standing_defenders_on_parcel(self, ray: int, p: int) -> int:
        target = ray * MAX_P + (p - 1) + 1
        cnt = 0
        for s in range(self.cfg.n_players):
            for d_idx in (0, 1):
                if self.get_player_def_loc_raw(s, d_idx) == target and not self.is_defender_couche(
                    s, d_idx
                ):
                    cnt += 1
        return cnt

    def list_defenders_on_parcel(self, ray: int, p: int) -> list[tuple[int, int]]:
        target = ray * MAX_P + (p - 1) + 1
        out: list[tuple[int, int]] = []
        for s in range(self.cfg.n_players):
            for d_idx in (0, 1):
                if self.get_player_def_loc_raw(s, d_idx) == target:
                    out.append((s, d_idx))
        return out

    def set_parcel_defenders_posture(self, ray: int, p: int, *, couche: bool) -> int:
        changed = 0
        for s, d_idx in self.list_defenders_on_parcel(ray, p):
            if self.is_defender_couche(s, d_idx) != couche:
                self.set_defender_couche(s, d_idx, couche)
                changed += 1
        return changed

    def return_all_parcel_defenders_to_hand(self, ray: int, p: int) -> int:
        """Retourne immédiatement en main tous les Défenseurs présents sur `(ray, p)` (§ 5.6 / § 8.6 pt 3)."""
        defs = list(self.list_defenders_on_parcel(ray, p))
        for s, d_idx in defs:
            self.remove_player_defender(s, d_idx)
        return len(defs)

    def remove_player_defender(self, seat: int, def_idx: int) -> None:
        raw = self._buf[_Mem.DEF_LOC + seat * 2 + def_idx]
        if raw == 0 or raw in (DEF_LOC_SABOTEUR_SAC, DEF_LOC_SABOTEUR_PARAVENT):
            return
        if 1 <= raw <= 30:
            idx = raw - 1
            assert self._buf[_Mem.PARCEL_DEFENDERS + idx] > 0
            self._buf[_Mem.PARCEL_DEFENDERS + idx] -= 1
        elif 31 <= raw <= 42:
            s_idx = raw - 31
            st, c_cnt = self.get_lisiere_tile_state(s_idx)
            self.set_lisiere_tile_state(s_idx, st, max(0, c_cnt - 1))
        self._buf[_Mem.DEF_LOC + seat * 2 + def_idx] = 0
        self.set_defender_couche(seat, def_idx, False)
        if def_idx == 1:
            self.set_player_def2_definitif(seat, False)

    def return_one_standing_defender_from_parcel(self, ray: int, p: int) -> tuple[int, int] | None:
        target = ray * MAX_P + (p - 1) + 1
        # Préférer d'abord un pion du propriétaire du rayon s'il en a un debout, sinon ordre M->O
        ordered_seats = sorted(
            range(self.cfg.n_players),
            key=lambda s: (0 if s == ray else 1, PEUPLE_DRAW_PRIORITY[self.cfg.peuples[s]]),
        )
        for s in ordered_seats:
            for d_idx in (1, 0):
                if self.get_player_def_loc_raw(s, d_idx) == target and not self.is_defender_couche(
                    s, d_idx
                ):
                    self.remove_player_defender(s, d_idx)
                    return (s, d_idx)
        return None

    def place_defender_foret(
        self, seat: int, def_idx: int, r: int, p: int, face: int, *, couche: bool = False
    ) -> None:
        self.remove_player_defender(seat, def_idx)
        idx = r * MAX_P + (p - 1)
        assert not self.is_route_forestiere(r, p), "Pose interdite sur une Route Forestière"
        self._buf[_Mem.DEF_LOC + seat * 2 + def_idx] = idx + 1
        self._buf[_Mem.PARCEL_DEFENDERS + idx] += 1
        self.set_defender_couche(seat, def_idx, couche and (not self.cfg.is_v81_or_v90))
        if def_idx == 1:
            self.set_player_def2_definitif(seat, (face == FACE_DEFINITIF) or self.cfg.is_v90)

    def place_defender_lisiere_tile(
        self, seat: int, def_idx: int, slot_idx: int, face: int
    ) -> None:
        self.remove_player_defender(seat, def_idx)
        st, cnt = self.get_lisiere_tile_state(slot_idx)
        assert st == LISIERE_UNCONSTRUCTED and cnt < 2, "Tuile non constructible ou déjà complète"
        self.set_lisiere_tile_state(slot_idx, st, cnt + 1)
        self._buf[_Mem.DEF_LOC + seat * 2 + def_idx] = 31 + slot_idx
        if def_idx == 1:
            self.set_player_def2_definitif(seat, (face == FACE_DEFINITIF) or self.cfg.is_v90)

    def place_defender_reve(self, seat: int, def_idx: int, col_1_6: int, face: int) -> None:
        self.remove_player_defender(seat, def_idx)
        assert self.get_reve_num_at_col(col_1_6) > 0, f"Aucun Rêve actif en colonne {col_1_6}"
        if self.cfg.is_v81_or_v90:
            assert len(self.list_defenders_on_reve_case(col_1_6)) < 2, (
                f"Loi des 2 places violée sur Rêve en colonne {col_1_6}"
            )
        self._buf[_Mem.DEF_LOC + seat * 2 + def_idx] = 42 + col_1_6
        if def_idx == 1:
            self.set_player_def2_definitif(seat, (face == FACE_DEFINITIF) or self.cfg.is_v90)

    def place_defender_depot(self, seat: int, def_idx: int, face: int) -> None:
        self.remove_player_defender(seat, def_idx)
        assert self.campement_sabotage_stock >= 1 and self.count_depot_defenders() < CAMPEMENT_CAP
        self._buf[_Mem.DEF_LOC + seat * 2 + def_idx] = 49
        if def_idx == 1:
            self.set_player_def2_definitif(seat, face == FACE_DEFINITIF)

    def list_defenders_on_depot(self) -> list[tuple[int, int]]:
        out: list[tuple[int, int]] = []
        for s in range(self.cfg.n_players):
            for d_idx in (0, 1):
                if self.get_player_def_loc_raw(s, d_idx) == 49:
                    out.append((s, d_idx))
        return out

    def count_depot_defenders(self) -> int:
        return len(self.list_defenders_on_depot())

    def get_depot_total_occupancy(self) -> int:
        return self.count_depot_defenders()

    def list_defenders_on_lisiere(self, slot_idx: int) -> list[tuple[int, int]]:
        target = 31 + slot_idx
        out: list[tuple[int, int]] = []
        for s in range(self.cfg.n_players):
            for d_idx in (0, 1):
                if self.get_player_def_loc_raw(s, d_idx) == target:
                    out.append((s, d_idx))
        return out

    def list_defenders_on_reve_case(
        self, case_1_6: int, *, standing_only: bool = False
    ) -> list[tuple[int, int]]:
        _ = standing_only
        target = 42 + case_1_6
        out: list[tuple[int, int]] = []
        for s in range(self.cfg.n_players):
            for d_idx in (0, 1):
                if self.get_player_def_loc_raw(s, d_idx) == target:
                    out.append((s, d_idx))
        return out

    # --- Chamanes Humains ---
    def get_humain_chaman_archetype(self, def_idx: int) -> int:
        return (self._buf[_Mem.HUMAIN_CHAMAN] >> (def_idx * 2)) & 0x03

    def set_humain_chaman_archetype(self, def_idx: int, archetype: int) -> None:
        shift = def_idx * 2
        self._buf[_Mem.HUMAIN_CHAMAN] = (self._buf[_Mem.HUMAIN_CHAMAN] & ~(0x03 << shift)) | (
            (archetype & 0x03) << shift
        )

    def is_chant_on_reve_case(self, case_1_6: int) -> bool:
        seat_h = self.cfg.seat_of_peuple("H")
        if seat_h is None:
            return False
        target = 42 + case_1_6
        for d_idx in (0, 1):
            if (
                self.get_player_def_loc_raw(seat_h, d_idx) == target
                and self.get_humain_chaman_archetype(d_idx) == CHAMAN_CHANT
            ):
                return True
        return False

    def is_tambour_on_reve_case(self, case_1_6: int) -> bool:
        seat_h = self.cfg.seat_of_peuple("H")
        if seat_h is None:
            return False
        target = 42 + case_1_6
        for d_idx in (0, 1):
            if (
                self.get_player_def_loc_raw(seat_h, d_idx) == target
                and self.get_humain_chaman_archetype(d_idx) == CHAMAN_TAMBOUR
            ):
                return True
        return False

    def list_chamane_forest_rays(self) -> tuple[int, ...]:
        seat_h = self.cfg.seat_of_peuple("H")
        if seat_h is None:
            return ()
        rays: list[int] = []
        for d_idx in (0, 1):
            kind, r, _p = self.decode_def_loc(self.get_player_def_loc_raw(seat_h, d_idx))
            if kind == "FORET" and r not in rays:
                rays.append(r)
        return tuple(rays)

    # --- Frontières, Piste des Gardiens & Piste des Rêves ---
    def get_lisiere_tile_state(self, slot_idx: int) -> tuple[int, int]:
        raw = self._buf[_Mem.LISIERE_STATE + slot_idx]
        return raw & 0x0F, (raw >> 4) & 0x0F

    def set_lisiere_tile_state(self, slot_idx: int, status: int, constructors: int) -> None:
        self._buf[_Mem.LISIERE_STATE + slot_idx] = (status & 0x0F) | ((constructors & 0x0F) << 4)

    def find_lisiere_slot_by_tile_id(self, tile_id: str) -> int | None:
        for idx, tid in enumerate(self.cfg.lisiere_slots):
            if tid == tile_id:
                return idx
        return None

    def is_slot_rooted(self, slot_idx: int) -> bool:
        return (self._buf[_Mem.LISIERE_STATE + slot_idx] & 0x0F) == LISIERE_ROOTED

    def is_tile_id_rooted(self, tile_id: str) -> bool:
        idx = self.find_lisiere_slot_by_tile_id(tile_id)
        return idx is not None and self.is_slot_rooted(idx)

    def root_tile_on_frontier(self, slot_idx: int) -> None:
        """Passe définitivement une tuile active (Gardien, Rêve ou Nid) sur son verso Repousse (§ 6.3)."""
        tid = self.cfg.lisiere_slots[slot_idx]
        fam, _gov, num = SYNERGY_META[tid]
        if fam == FAMILLE_GARDIEN:
            for c in range(1, TRACK_LEN + 1):
                g_num, _tilted = self.get_gardien_at_case(c)
                if g_num == num:
                    self.set_gardien_at_case(c, 0, False)
        elif fam == FAMILLE_REVE:
            for c in range(1, TRACK_LEN + 1):
                if self.get_reve_num_at_col(c) == num:
                    self.set_reve_num_at_col(c, 0)
        else:
            self.clear_nid(num)
        self.set_lisiere_tile_state(slot_idx, LISIERE_ROOTED, 0)

    def dismantle_active_tile_to_recto(self, slot_idx: int) -> None:
        """Démonte une tuile active vers sa frontière face Recto (Le Patron § 9 ou Route sur Nid § 3.2)."""
        tid = self.cfg.lisiere_slots[slot_idx]
        fam, _gov, num = SYNERGY_META[tid]
        if fam == FAMILLE_GARDIEN:
            for c in range(1, TRACK_LEN + 1):
                g_num, _tilted = self.get_gardien_at_case(c)
                if g_num == num:
                    self.set_gardien_at_case(c, 0, False)
        elif fam == FAMILLE_REVE:
            for c in range(1, TRACK_LEN + 1):
                if self.get_reve_num_at_col(c) == num:
                    for s, d_idx in list(self.list_defenders_on_reve_case(c)):
                        self.remove_player_defender(s, d_idx)
                    self.set_reve_num_at_col(c, 0)
        else:
            self.clear_nid(num)
        self.set_lisiere_tile_state(slot_idx, LISIERE_UNCONSTRUCTED, 0)

    def list_rooted_tiles(self) -> tuple[tuple[int, str, str, str, str], ...]:
        out: list[tuple[int, str, str, str, str]] = []
        for idx, tid in enumerate(self.cfg.lisiere_slots):
            if self.is_slot_rooted(idx):
                motif, orig, vois = TILE_REPOUSSE_SPEC[tid]
                out.append((idx, tid, motif, orig, vois))
        return tuple(out)

    def count_rooted_by_family(self) -> tuple[int, int, int]:
        g_rep = 0
        r_rep = 0
        n_rep = 0
        for idx, tid in enumerate(self.cfg.lisiere_slots):
            if self.is_slot_rooted(idx):
                fam = SYNERGY_META[tid][0]
                if fam == FAMILLE_GARDIEN:
                    g_rep += 1
                elif fam == FAMILLE_REVE:
                    r_rep += 1
                else:
                    n_rep += 1
        return g_rep, r_rep, n_rep

    def count_rooted_gardiens(self) -> int:
        return self.count_rooted_by_family()[0]

    def count_rooted_reves(self) -> int:
        return self.count_rooted_by_family()[1]

    def count_rooted_nids(self) -> int:
        return self.count_rooted_by_family()[2]

    def get_gardien_at_case(self, case_1_6: int) -> tuple[int, bool]:
        raw = self._buf[_Mem.PISTE_GARDIENS + (case_1_6 - 1)]
        g_num = raw & 0x1F
        return g_num, (bool(raw & 0x20) if g_num != 0 else False)

    def set_gardien_at_case(self, case_1_6: int, g_num: int, tilted: bool = False) -> None:
        val = 0 if g_num == 0 else ((g_num & 0x1F) | (0x20 if tilted else 0))
        self._buf[_Mem.PISTE_GARDIENS + (case_1_6 - 1)] = val

    def is_gardien_tilted(self, case_1_6: int) -> bool:
        return self.get_gardien_at_case(case_1_6)[1]

    def set_gardien_tilted(self, case_1_6: int, tilted: bool) -> None:
        g_num, _ = self.get_gardien_at_case(case_1_6)
        if g_num > 0:
            self.set_gardien_at_case(case_1_6, g_num, tilted)

    def count_gardiens_on_track(self) -> int:
        return sum(1 for c in range(1, TRACK_LEN + 1) if self.get_gardien_at_case(c)[0] > 0)

    def get_reve_num_at_col(self, col_1_6: int) -> int:
        return self._buf[_Mem.PISTE_REVES + (col_1_6 - 1)]

    def set_reve_num_at_col(self, col_1_6: int, r_num: int) -> None:
        assert 0 <= r_num <= 10
        self._buf[_Mem.PISTE_REVES + (col_1_6 - 1)] = r_num

    def get_tactique_at_rank(self, rank_0_5: int) -> int:
        r_num = self._buf[_Mem.PISTE_REVES + rank_0_5]
        return (TILE_R_BASE + r_num) if r_num > 0 else (rank_0_5 + 1)

    def find_reve_column(self, r_num: int) -> int | None:
        for c in range(1, TRACK_LEN + 1):
            if self._buf[_Mem.PISTE_REVES + (c - 1)] == r_num:
                return c
        return None

    def move_reve_to_free_col(self, src_col_1_6: int, dst_col_1_6: int) -> bool:
        """Verbe officiel 'Glisser un Rêve' : déplace le Rêve et tous ses Défenseurs vers une colonne libre."""
        if src_col_1_6 == dst_col_1_6 or not (1 <= dst_col_1_6 <= TRACK_LEN):
            return False
        r_num = self.get_reve_num_at_col(src_col_1_6)
        if r_num == 0 or self.get_reve_num_at_col(dst_col_1_6) != 0:
            return False
        self.set_reve_num_at_col(src_col_1_6, 0)
        self.set_reve_num_at_col(dst_col_1_6, r_num)
        src_loc = 42 + src_col_1_6
        dst_loc = 42 + dst_col_1_6
        for i in range(self.cfg.n_players * 2):
            if self._buf[_Mem.DEF_LOC + i] == src_loc:
                self._buf[_Mem.DEF_LOC + i] = dst_loc
        return True

    # --- Victoires anticipées (§ 10.1) ---
    def is_sommeil_pattern_met(self) -> bool:
        o = self.cfg.nb_peuples_oniriques
        if o <= 0:
            return False
        _g, r_rep, n_rep = self.count_rooted_by_family()
        target = o + 1
        if self.cfg.is_v81_or_v90:
            return r_rep >= target
        joker = 0 if (self.cfg.v81_nid_joker_min_threshold_3 and target < 3) else min(1, n_rep)
        return (r_rep + joker) >= target

    def is_sommeil_victory(self) -> bool:
        max_early_t = 6 if self.cfg.is_v90 else 7
        if self.tour < self.cfg.v81_min_early_victory_turn or self.tour > max_early_t:
            return False
        return self.is_sommeil_pattern_met()

    def is_eveil_gardiens_pattern_met(self) -> bool:
        a = self.cfg.nb_animaux_sauvages
        if a <= 0:
            return False
        g_rep, _r, n_rep = self.count_rooted_by_family()
        target = a + 1
        if self.cfg.is_v81_or_v90:
            return g_rep >= target
        joker = 0 if (self.cfg.v81_nid_joker_min_threshold_3 and target < 3) else min(1, n_rep)
        return (g_rep + joker) >= target

    def is_eveil_gardiens_victory(self) -> bool:
        max_early_t = 6 if self.cfg.is_v90 else 7
        if self.tour < self.cfg.v81_min_early_victory_turn or self.tour > max_early_t:
            return False
        return (not self.tour_marker_tilted) and self.is_eveil_gardiens_pattern_met()

    # --- États transitoires de tour ---
    @property
    def triggers_lit(self) -> int:
        return self._buf[_Mem.TRANS_TRIGGERS_LIT]

    def light_trigger(self, case_num: int) -> None:
        if self.cfg.nb_animaux_sauvages >= 1:
            self._buf[_Mem.TRANS_TRIGGERS_LIT] |= 1 << case_num

    def is_trigger_lit(self, case_num: int) -> bool:
        return bool(self._buf[_Mem.TRANS_TRIGGERS_LIT] & (1 << case_num))

    @property
    def tour_marker_tilted(self) -> bool:
        return bool(self._buf[_Mem.TRANS_TOUR_TILTED])

    def set_tour_marker_tilted(self, tilted: bool) -> None:
        self._buf[_Mem.TRANS_TOUR_TILTED] = 1 if tilted else 0

    def is_machine_harcelee_this_turn(self, ray: int, m_type: int) -> bool:
        bit = ray * 2 + m_type
        mask = self._buf[_Mem.TRANS_HARCELEE_MASK] | (
            self._buf[_Mem.TRANS_HARCELEE_MASK + 1] << 8
        )
        return bool(mask & (1 << bit))

    def mark_machine_harcelee_this_turn(self, ray: int, m_type: int) -> None:
        bit = ray * 2 + m_type
        mask = self._buf[_Mem.TRANS_HARCELEE_MASK] | (
            self._buf[_Mem.TRANS_HARCELEE_MASK + 1] << 8
        )
        mask |= 1 << bit
        self._buf[_Mem.TRANS_HARCELEE_MASK] = mask & 0xFF
        self._buf[_Mem.TRANS_HARCELEE_MASK + 1] = (mask >> 8) & 0xFF

    def has_machine_attacked_this_turn(self, ray: int, m_type: int) -> bool:
        bit = ray * 2 + m_type
        mask = self._buf[_Mem.TRANS_ATTACKED_MASK] | (
            self._buf[_Mem.TRANS_ATTACKED_MASK + 1] << 8
        )
        return bool(mask & (1 << bit))

    def mark_machine_attacked_this_turn(self, ray: int, m_type: int) -> None:
        bit = ray * 2 + m_type
        mask = self._buf[_Mem.TRANS_ATTACKED_MASK] | (
            self._buf[_Mem.TRANS_ATTACKED_MASK + 1] << 8
        )
        mask |= 1 << bit
        self._buf[_Mem.TRANS_ATTACKED_MASK] = mask & 0xFF
        self._buf[_Mem.TRANS_ATTACKED_MASK + 1] = (mask >> 8) & 0xFF

    def is_machine_etouffee_this_turn(self, ray: int, m_type: int) -> bool:
        bit = ray * 2 + m_type
        mask = self._buf[_Mem.TRANS_ETOUFFEE_MASK] | (
            self._buf[_Mem.TRANS_ETOUFFEE_MASK + 1] << 8
        )
        return bool(mask & (1 << bit))

    def mark_machine_etouffee_this_turn(self, ray: int, m_type: int) -> None:
        bit = ray * 2 + m_type
        mask = self._buf[_Mem.TRANS_ETOUFFEE_MASK] | (
            self._buf[_Mem.TRANS_ETOUFFEE_MASK + 1] << 8
        )
        mask |= 1 << bit
        self._buf[_Mem.TRANS_ETOUFFEE_MASK] = mask & 0xFF
        self._buf[_Mem.TRANS_ETOUFFEE_MASK + 1] = (mask >> 8) & 0xFF

    def was_machine_altered_intercepted_this_turn(self, ray: int, m_type: int) -> bool:
        bit = ray * 2 + m_type
        mask = self._buf[_Mem.TRANS_ALTERED_INTERCEPT_MASK] | (
            self._buf[_Mem.TRANS_ALTERED_INTERCEPT_MASK + 1] << 8
        )
        return bool(mask & (1 << bit))

    def mark_machine_altered_intercepted_this_turn(self, ray: int, m_type: int) -> None:
        bit = ray * 2 + m_type
        mask = self._buf[_Mem.TRANS_ALTERED_INTERCEPT_MASK] | (
            self._buf[_Mem.TRANS_ALTERED_INTERCEPT_MASK + 1] << 8
        )
        mask |= 1 << bit
        self._buf[_Mem.TRANS_ALTERED_INTERCEPT_MASK] = mask & 0xFF
        self._buf[_Mem.TRANS_ALTERED_INTERCEPT_MASK + 1] = (mask >> 8) & 0xFF

    def has_seat_acted_accalmie(self, seat: int) -> bool:
        return bool(self._buf[_Mem.TRANS_ACCALMIE_DONE_MASK] & (1 << seat))

    def mark_seat_acted_accalmie(self, seat: int) -> None:
        self._buf[_Mem.TRANS_ACCALMIE_DONE_MASK] |= 1 << seat

    def mark_machine_duel_blocked_this_turn(self, ray: int, m_type: int) -> int:
        """Marque une avancée bloquée par le Duel ce tour et retourne le compteur de tours consécutifs."""
        idx = ray * 2 + m_type
        mask = self._buf[_Mem.TRANS_DUEL_BLOCKED_TURN_MASK] | (
            self._buf[_Mem.TRANS_DUEL_BLOCKED_TURN_MASK + 1] << 8
        )
        if not (mask & (1 << idx)):
            mask |= 1 << idx
            self._buf[_Mem.TRANS_DUEL_BLOCKED_TURN_MASK] = mask & 0xFF
            self._buf[_Mem.TRANS_DUEL_BLOCKED_TURN_MASK + 1] = (mask >> 8) & 0xFF
            self._buf[_Mem.CONSEC_DUEL_BLOCKED + idx] = min(
                8, self._buf[_Mem.CONSEC_DUEL_BLOCKED + idx] + 1
            )
        return self._buf[_Mem.CONSEC_DUEL_BLOCKED + idx]

    def finalize_duel_consecutive_blocks_end_of_step5(self) -> None:
        """Réinitialise le compteur de tours consécutifs des machines non bloquées par le Duel ce tour."""
        mask = self._buf[_Mem.TRANS_DUEL_BLOCKED_TURN_MASK] | (
            self._buf[_Mem.TRANS_DUEL_BLOCKED_TURN_MASK + 1] << 8
        )
        for idx in range(self.cfg.n_players * 2):
            if not (mask & (1 << idx)):
                self._buf[_Mem.CONSEC_DUEL_BLOCKED + idx] = 0

    def get_machine_consecutive_duel_blocked_turns(self, ray: int, m_type: int) -> int:
        return self._buf[_Mem.CONSEC_DUEL_BLOCKED + ray * 2 + m_type]

    def get_step2_pass_state(self) -> int:
        return self._buf[_Mem.TRANS_STEP2_PASS]

    def set_step2_pass_state(self, val: int) -> None:
        self._buf[_Mem.TRANS_STEP2_PASS] = val

    def record_bonus_draw_info(self, b_idx: int, card: int, col: int) -> None:
        if b_idx in (0, 1):
            self._buf[_Mem.TRANS_BONUS_DRAWS + b_idx * 2] = card
            self._buf[_Mem.TRANS_BONUS_DRAWS + b_idx * 2 + 1] = col

    def get_bonus_draws_info(self) -> tuple[tuple[int, int], tuple[int, int]]:
        return (
            (self._buf[_Mem.TRANS_BONUS_DRAWS], self._buf[_Mem.TRANS_BONUS_DRAWS + 1]),
            (self._buf[_Mem.TRANS_BONUS_DRAWS + 2], self._buf[_Mem.TRANS_BONUS_DRAWS + 3]),
        )

    def reset_transient_modifiers(self) -> None:
        for pos in range(_Mem.TRANSIENT_START, _Mem.TRANSIENT_END):
            self._buf[pos] = 0
        # Effacer aussi le flag eclos_ce_tour sur tous les Nids en forêt
        for idx in range(NUM_PARCELS):
            self._buf[_Mem.PARCEL_NID + idx] &= 0x07
