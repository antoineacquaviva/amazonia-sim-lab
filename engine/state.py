"""État de jeu déterministe scellé sur bytearray(384) et vue isolée PlayerObservation (v6.4)."""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass
from typing import Any, ClassVar, NamedTuple

from engine.rng import SRC_MACHINE_SHUFFLE, rand_u64

__all__ = (
    "ABATTEUSE_INIT_PARCEL",
    "ANIMAUX_SAUVAGES",
    "BUF_CAPACITY",
    "BULLDOZER_INIT_PARCEL",
    "CALE_CAIMAN",
    "CALE_ECAILLE",
    "CALE_NONE",
    "CALE_SABOTAGE",
    "CANONICAL_ARBRES_PAR_RAYON",
    "CANONICAL_DOTATION",
    "CANONICAL_PROFIL_PISTE",
    "CANONICAL_P_MAX",
    "CARD_ECAILLE",
    "CARD_NONE",
    "CARD_SABOTAGE",
    "CHAMAN_CHANT",
    "CHAMAN_NONE",
    "CHAMAN_TAMBOUR",
    "DECK_SLOTS_CAPACITY",
    "DOUBLE_FACE_UPGRADE_GARDIENS",
    "DUEL_DEFI",
    "DUEL_NONE",
    "DUEL_TERRITOIRE_TENU",
    "FACE_DEFINITIF",
    "FACE_REFLEXION",
    "FAMILLE_CROISSANCE",
    "FAMILLE_GARDIEN",
    "FAMILLE_REVE",
    "FURT_RIVE_PIEGE",
    "FURT_RIVE_SABOTAGE",
    "GARDIEN_BET_CAP",
    "GUARDIAN_ICONS_ORDER",
    "LISIERE_ABSENT",
    "LISIERE_CONSTRUCTED",
    "LISIERE_EJECTED",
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
    "MIN_FREE_RESERVE_BYTES",
    "PERCHOIR_CALME",
    "PERCHOIR_CHAUD",
    "PERCHOIR_KIND_RANK",
    "PERCHOIR_KIND_RAY",
    "PERCHOIR_NONE",
    "PEUPLES_ONIRIQUES",
    "PEUPLES_ORDER",
    "PEUPLE_TO_ID",
    "PFLAG_AUTO_PARADE_ONCE",
    "PFLAG_MATAMATA_MARK",
    "PFLAG_SANCTUAIRE_SOUCHE",
    "PIEGE_ACTIF",
    "PIEGE_AUCUN",
    "PLUME_CALME",
    "PLUME_CHAUD",
    "PLUME_KIND_RANK",
    "PLUME_KIND_RAY",
    "PLUME_NONE",
    "RATISSAGE_TACTIQUE_SPEC",
    "STATE_BUF_SIZE",
    "STEP_1_2_DEAL",
    "STEP_1_3_DICE",
    "STEP_2_1_DEF1",
    "STEP_2_2_DEF2",
    "STEP_3_1_CONSTRUCT",
    "STEP_3_2_REVEAL",
    "STEP_4_1_FURTIVITE",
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
    "TACTIQUES_SPEC_V6_5_DEV_SUR_DER",
    "TACTIQUES_SPEC_V6_5_SUR_DEV_DER",
    "TACTIQUE_PROFILES_SPEC",
    "TILE_R_BASE",
    "TRACK_LEN",
    "TRACK_PROFILES_SPEC",
    "TRIG_INSECTE",
    "TRIG_PARADE",
    "TRIG_PIEGEAGE",
    "TRIG_RESONANCE",
    "TRIG_REVE",
    "TRIG_SABOTAGE",
    "FurtiviteCellObs",
    "GameConfig",
    "GameState",
    "GardienSlotObs",
    "HandObs",
    "LisiereTileObs",
    "MachineObs",
    "ParcelObs",
    "PlayerObservation",
    "TactiqueSlotObs",
    "code_to_tile_id",
    "get_layout_report",
    "is_act2_tour",
    "is_reve_code",
    "is_tactique_charge",
    "is_tactique_code",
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
DECK_SLOTS_CAPACITY: int = 64  # 32 octets * 2 nibbles (supporte N=6 + forte dilution Sabotage)

# Châssis canonique unique v6.4 : P4_2233, Bulldozer p=1 / Abatteuse p=2, pari Gardiens max 2
CANONICAL_PROFIL_PISTE: str = "P4_2233"
CANONICAL_P_MAX: int = 4
CANONICAL_DOTATION: tuple[int, ...] = (2, 2, 3, 3)
CANONICAL_ARBRES_PAR_RAYON: int = 10
BULLDOZER_INIT_PARCEL: int = 1
ABATTEUSE_INIT_PARCEL: int = 2
GARDIEN_BET_CAP: int = 2

# Profils de piste supportés (référence v6.4 P4_2233 + candidats 5 parcelles banc comparatif v6.5)
# Format : (p_max, dotation_arbres, dotation_souches, seuil_base_parcelles, bulldo_init_p, abatteuse_init_p)
TRACK_PROFILES_SPEC: dict[
    str, tuple[int, tuple[int, ...], tuple[int, ...], tuple[int, ...], int, int]
] = {
    "P4_2233": (4, (2, 2, 3, 3), (0, 0, 0, 0), (2, 2, 3, 3), 1, 2),
    "P5_12233": (5, (1, 2, 2, 3, 3), (0, 0, 0, 0, 0), (1, 2, 2, 3, 3), 2, 3),
    "P5_S2233": (5, (0, 2, 2, 3, 3), (1, 0, 0, 0, 0), (1, 2, 2, 3, 3), 2, 3),
    "P5_12223": (5, (1, 2, 2, 2, 3), (0, 0, 0, 0, 0), (1, 2, 2, 2, 3), 2, 3),
}

# Piste des Gardiens v6.4 : 6 icônes dédiées directes sans balayage (Résonance en 6e position)
TRIG_PARADE: int = 1
TRIG_PIEGEAGE: int = 2
TRIG_SABOTAGE: int = 3
TRIG_REVE: int = 4
TRIG_INSECTE: int = 5
TRIG_RESONANCE: int = 6
GUARDIAN_ICONS_ORDER: tuple[str, ...] = (
    "PARADE",
    "PIEGEAGE",
    "SABOTAGE",
    "REVE",
    "INSECTE",
    "RESONANCE",
)

# Bitmasks transitoires par parcelle (TRANS_PARCEL_FLAGS, RAZ en 6.2 — conservés pour compat API)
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

# États des pièges sur parcelle Forêt (SINGLE_STRIKE : actif ou défaussé aussitôt)
PIEGE_AUCUN: int = 0
PIEGE_ACTIF: int = 1

# Faces des Défenseurs et rives de Furtivité par rayon (Rive 0 = Piège, Rive 1 = Sabotage)
FACE_VIDE: int = 0
FACE_REFLEXION: int = 1
FACE_DEFINITIF: int = 2
FURT_RIVE_PIEGE: int = 0
FURT_RIVE_SABOTAGE: int = 1

# Accessoires 3 + 3 v6.4 (H Tambour/Chant, M Duel unifié, O Perchoir orientable, E Altération, R Écailles/Croc/Cale, I Essaim)
CHAMAN_NONE: int = 0
CHAMAN_TAMBOUR: int = 1
CHAMAN_CHANT: int = 2

DUEL_NONE: int = 0
DUEL_DEFI: int = 1
DUEL_TERRITOIRE_TENU: int = 2

PERCHOIR_NONE: int = 0
PERCHOIR_CHAUD: int = 1
PERCHOIR_CALME: int = 2
PERCHOIR_KIND_RAY: int = 0
PERCHOIR_KIND_RANK: int = 1

# Alias rétro-compatibles (tests / bots)
PLUME_NONE: int = PERCHOIR_NONE
PLUME_CHAUD: int = PERCHOIR_CHAUD
PLUME_CALME: int = PERCHOIR_CALME
PLUME_KIND_RAY: int = PERCHOIR_KIND_RAY
PLUME_KIND_RANK: int = PERCHOIR_KIND_RANK

CALE_NONE: int = 0
CALE_CAIMAN: int = 1
CALE_SABOTAGE: int = 1
CALE_ECAILLE: int = 2

MAX_ECAILLES: int = 4

# États des tuiles de Synergie en lisière
LISIERE_ABSENT: int = 0
LISIERE_UNCONSTRUCTED: int = 1
LISIERE_CONSTRUCTED: int = 2
LISIERE_EJECTED: int = 3
LISIERE_ROOTED: int = 3

# Familles de tuiles de Synergie
FAMILLE_GARDIEN: str = "GARDIEN"
FAMILLE_REVE: str = "REVE"
FAMILLE_CROISSANCE: str = "CROISSANCE"

# Codes jetons du sac opaque (4 bits : 0..14 ; 15 = sentinelle masquée)
CARD_NONE: int = 0
# 1..12 = machine (ray * 2 + m_type + 1)
CARD_SABOTAGE: int = 13
CARD_ECAILLE: int = 14

# Codes tuiles sur la Piste des Tactiques / Rêves
# 1..6 = T1..T6 ; 101..110 = R1..R10
TILE_R_BASE: int = 100

# Étapes et sous-étapes de la machine à états (v6.4 : 4.2 Production directe -> 5.1, zéro 4.3 Migration)
STEP_1_2_DEAL: int = 12
STEP_1_3_DICE: int = 13
STEP_2_1_DEF1: int = 21
STEP_2_2_DEF2: int = 22
STEP_3_1_CONSTRUCT: int = 31
STEP_3_2_REVEAL: int = 32
STEP_4_1_FURTIVITE: int = 41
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

# Gardiens évolutifs double-face v6.4 (les 15 Gardiens passent Face 2 en 5.3 sur pari gagné)
DOUBLE_FACE_UPGRADE_GARDIENS: frozenset[tuple[str, str]] = frozenset(
    (f"G{i}", "A") for i in range(1, 16)
)

# Peuples canoniques (0..5), Animaux Sauvages (M/R/O) et Peuples Oniriques (H/E)
PEUPLES_ORDER: tuple[str, ...] = ("M", "R", "O", "H", "E", "I")
ANIMAUX_SAUVAGES: frozenset[str] = frozenset(("M", "R", "O"))
PEUPLES_ONIRIQUES: frozenset[str] = frozenset(("H", "E"))
PEUPLE_TO_ID: dict[str, int] = {code: idx for idx, code in enumerate(PEUPLES_ORDER)}

# Matrice canonique des paires adjacentes (v5.3.1)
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
    """Profil structurel immuable d'une tuile Tactique T1..T6."""

    code: int
    tile_id: str
    cibles: tuple[str, ...]
    avancee: int
    gain_rouge: int
    mod_seuil: int
    est_ratissage_profil: bool


TACTIQUES_SPEC: dict[int, TactiqueSpec] = {
    1: TactiqueSpec(1, "T1", ("SUR_PLACE",), 0, 0, 0, False),
    2: TactiqueSpec(2, "T2", ("DEVANT",), 0, 0, 0, False),
    3: TactiqueSpec(3, "T3", ("SUR_PLACE", "DEVANT"), 1, 0, -1, False),
    4: TactiqueSpec(4, "T4", ("SUR_PLACE",), 0, 0, 0, False),
    5: TactiqueSpec(5, "T5", ("DEVANT",), 0, 0, 0, False),
    6: TactiqueSpec(6, "T6", ("SUR_PLACE", "DEVANT"), 1, 0, -1, False),
}

# Réglettes atomiques v6.5 (« 1 activation = 1 cible = 1 parade », zéro mod_seuil -1)
# Candidats 1–3 : 1/4 Devant (+avance) · 2/5 Sur place · 3/6 Derrière
TACTIQUES_SPEC_V6_5_DEV_SUR_DER: dict[int, TactiqueSpec] = {
    1: TactiqueSpec(1, "T1", ("DEVANT",), 1, 0, 0, False),
    2: TactiqueSpec(2, "T2", ("SUR_PLACE",), 0, 0, 0, False),
    3: TactiqueSpec(3, "T3", ("DERRIERE",), 0, 0, 0, False),
    4: TactiqueSpec(4, "T4", ("DEVANT",), 1, 0, 0, False),
    5: TactiqueSpec(5, "T5", ("SUR_PLACE",), 0, 0, 0, False),
    6: TactiqueSpec(6, "T6", ("DERRIERE",), 0, 0, 0, False),
}

# Candidat 4 (témoin ordre initial) : 1/4 Sur place · 2/5 Devant (+avance) · 3/6 Derrière
TACTIQUES_SPEC_V6_5_SUR_DEV_DER: dict[int, TactiqueSpec] = {
    1: TactiqueSpec(1, "T1", ("SUR_PLACE",), 0, 0, 0, False),
    2: TactiqueSpec(2, "T2", ("DEVANT",), 1, 0, 0, False),
    3: TactiqueSpec(3, "T3", ("DERRIERE",), 0, 0, 0, False),
    4: TactiqueSpec(4, "T4", ("SUR_PLACE",), 0, 0, 0, False),
    5: TactiqueSpec(5, "T5", ("DEVANT",), 1, 0, 0, False),
    6: TactiqueSpec(6, "T6", ("DERRIERE",), 0, 0, 0, False),
}

TACTIQUE_PROFILES_SPEC: dict[str, dict[int, TactiqueSpec]] = {
    "V6_4": TACTIQUES_SPEC,
    "V6_5_DEV_SUR_DER": TACTIQUES_SPEC_V6_5_DEV_SUR_DER,
    "V6_5_SUR_DEV_DER": TACTIQUES_SPEC_V6_5_SUR_DEV_DER,
}

# Profil Ratissage v6.0 : détaché de la case 1, en mode ASSAUT permanent (Sur place, mod_seuil=0)
RATISSAGE_TACTIQUE_SPEC: TactiqueSpec = TactiqueSpec(
    0, "RATISSAGE", ("SUR_PLACE",), 0, 0, 0, True
)


def is_act2_tour(tour: int) -> bool:
    """Retourne True à partir du Tour 5 (Acte 2, Face B de la Réglette des Tactiques)."""
    return tour >= 5


def is_tactique_charge(rank_1_6: int, tour: int) -> bool:
    """Retourne True si la case `1..6` est en mode CHARGE au tour donné.

    - Acte 1 (Tours 1–4, Face A) : cases 1, 2, 3 = CHARGE ; cases 4, 5, 6 = ASSAUT.
    - Acte 2 (Tours 5–8, Face B) : cases 1, 2, 3 = ASSAUT ; cases 4, 5, 6 = CHARGE.
    """
    if not (1 <= rank_1_6 <= TRACK_LEN):
        return False
    if tour >= 5:
        return rank_1_6 >= 4
    return rank_1_6 <= 3


def tactique_mode_for_rank(rank_1_6: int, tour: int) -> str:
    """Retourne 'CHARGE' ou 'ASSAUT' pour la case `1..6` au tour donné (Réglette Face A / Face B)."""
    return "CHARGE" if is_tactique_charge(rank_1_6, tour) else "ASSAUT"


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
    """Résout exactement quels sièges sont annulés par `n_defenders` sur un rang portant un Rêve.

    Chaque entrée est `(seat, pos, status, eff_red)`. Retourne le `frozenset` des `seat` annulés
    (1 machine par Défenseur, en priorisant la plus menaçante selon `machine_threat_key_3_2`).
    """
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
    """Convertit un identifiant d'emplacement (G1..G15, R1..R10, M1..M5, Migration) en index 0..63."""
    if slot_id == "SLOT_BUG_CERVEAU":
        return 30
    if slot_id == "SLOT_COLONISATION_GARDIENS":
        return 31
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
    """Table complète des offsets alloués séquentiellement via _Layout.alloc()."""

    # 1. En-tête global (5 octets)
    TOUR: int = _Layout.alloc(1, "TOUR")
    STEP: int = _Layout.alloc(1, "STEP")
    COORDONNATEUR: int = _Layout.alloc(1, "COORDONNATEUR")
    FLAGS: int = _Layout.alloc(1, "FLAGS")
    # bits 0..4 = icônes 1..5 (PARADE, PIEGEAGE, SABOTAGE, REVE, INSECTE) ; bit 5 = icône 6 (RESONANCE, 1 fois/vague)
    TRIGGERS_LIT: int = _Layout.alloc(1, "TRIGGERS_LIT")

    # 2. Parcelles Forêt : MAX_N=6 * MAX_P=5 = 30 parcelles (88 octets)
    FORET_ARBRES_SOUCHES: int = _Layout.alloc(NUM_PARCELS, "FORET_ARBRES_SOUCHES")
    FORET_INSECTES: int = _Layout.alloc(NUM_PARCELS, "FORET_INSECTES")
    FORET_PIEGES: int = _Layout.alloc((NUM_PARCELS + 3) // 4, "FORET_PIEGES")  # 8 octets (2 bits/parcelle)
    FORET_DEFENSEURS: int = _Layout.alloc((NUM_PARCELS + 1) // 2, "FORET_DEFENSEURS")  # 15 octets (4 bits/parcelle)
    NIDS_STATE: int = _Layout.alloc(NUM_NIDS, "NIDS_STATE")  # 5 octets M1..M5 (parcelle + bit activé)

    # 3. Furtivité par rayon : 6 rayons * 4 slots (2 rives * 2 places, 2 bits/slot ; zéro Insecte en Furtivité) (6 octets)
    FURTIVITE_SLOTS: int = _Layout.alloc(MAX_N, "FURTIVITE_SLOTS")

    # 4. Suivi des pions Défenseurs des joueurs : 6 sièges * 2 pions (13 octets)
    PLAYER_DEF_LOC: int = _Layout.alloc(MAX_N * 2, "PLAYER_DEF_LOC")
    PLAYER_DEF2_DEF_MASK: int = _Layout.alloc(1, "PLAYER_DEF2_DEF_MASK")

    # 5. Tuiles de Synergie en lisière : 2N = 12 emplacements (6 octets, 4 bits/tuile)
    LISIERE_TILES: int = _Layout.alloc(NUM_SYNERGY_SLOTS // 2, "LISIERE_TILES")

    # 6. Pistes globales 1..6 (24 octets)
    GARDIENS_PISTE: int = _Layout.alloc(TRACK_LEN, "GARDIENS_PISTE")
    TACTIQUES_PISTE_ID: int = _Layout.alloc(TRACK_LEN, "TACTIQUES_PISTE_ID")
    PISTE_BUGS: int = _Layout.alloc(TRACK_LEN, "PISTE_BUGS")
    PISTE_COLONIE: int = _Layout.alloc(TRACK_LEN, "PISTE_COLONIE")

    # 7. Machines : 6 rayons * 2 types = 12 machines (24 octets)
    MACHINE_POS_STATUS: int = _Layout.alloc(NUM_MACHINES, "MACHINE_POS_STATUS")
    MACHINE_ROUGES_BLEUS: int = _Layout.alloc(NUM_MACHINES, "MACHINE_ROUGES_BLEUS")

    # 8. Paquet Machine (64 slots), dilution Sabotage & mains secrètes sous paravent (49 octets)
    DECK_LEN: int = _Layout.alloc(1, "DECK_LEN")
    DECK_CURSOR: int = _Layout.alloc(1, "DECK_CURSOR")
    SABOTAGE_DECK_COUNT: int = _Layout.alloc(1, "SABOTAGE_DECK_COUNT")
    SABOTAGE_PENDING_COUNT: int = _Layout.alloc(1, "SABOTAGE_PENDING_COUNT")
    RESHUFFLE_COUNT: int = _Layout.alloc(1, "RESHUFFLE_COUNT")
    DECK_CARDS: int = _Layout.alloc(DECK_SLOTS_CAPACITY // 2, "DECK_CARDS")  # 32 octets (64 cartes)
    PLAYER_HANDS: int = _Layout.alloc(MAX_N * 2, "PLAYER_HANDS")  # 12 octets (2 octets/joueur)

    # 9. Accessoires 3 + 3 persistants, Pontes G14 & Enracinement sur Rive Sabotage v6.4 (28 octets)
    ECAILLE_COUNTS: int = _Layout.alloc(1, "ECAILLE_COUNTS")  # lo4 = deck, hi4 = pending (max 4)
    CROC_LOC: int = _Layout.alloc(1, "CROC_LOC")  # 0 = réserve R, 1..30 = parcel_idx + 1
    MACHINE_CALE: int = _Layout.alloc((NUM_MACHINES + 3) // 4, "MACHINE_CALE")  # 3 octets (2 bits/machine)
    MACHINE_ALTERATION_MASK: int = _Layout.alloc(2, "MACHINE_ALTERATION_MASK")  # 12 bits (1/machine)
    MACHINE_PASSENGER_INS: int = _Layout.alloc(NUM_MACHINES // 2, "MACHINE_PASSENGER_INS")  # 6 octets (4 bits/machine)
    DUEL_STATE: int = _Layout.alloc(1, "DUEL_STATE")  # bits 0..4 = loc, 5..6 = status (0/1/2)
    OISEAU_PERCHOIR_CARD: int = _Layout.alloc(1, "OISEAU_PERCHOIR_CARD")  # 0 ou code carte 1..14 (masqué aux autres)
    NID_PONTE_MASK: int = _Layout.alloc(1, "NID_PONTE_MASK")  # bits 0..4 = ponte G14 sous M1..M5
    ROOTED_TILES: int = _Layout.alloc(NUM_SYNERGY_SLOTS, "ROOTED_TILES")  # 12 octets (1/slot lisière)

    # 10. Plage dédiée d'états transitoires de tour, RAZ systématique en 6.2 (96 octets)
    TRANSIENT_START: int = _Layout._cursor
    TRANS_MACHINE_STATS: int = _Layout.alloc(NUM_MACHINES // 2, "TRANS_MACHINE_STATS")  # 6 octets
    TRANS_MACHINE_SEUIL_MOD: int = _Layout.alloc(NUM_MACHINES // 2, "TRANS_MACHINE_SEUIL_MOD")  # 6 octets
    TRANS_REVE_OPENED_MASK: int = _Layout.alloc(2, "TRANS_REVE_OPENED_MASK")  # 2 octets (R1..R10 + cancelled seats)
    TRANS_STEP2_STATE: int = _Layout.alloc(1, "TRANS_STEP2_STATE")  # passe 2.2 + flag mouvement
    TRANS_GLOBAL_SEUIL_MOD: int = _Layout.alloc(1, "TRANS_GLOBAL_SEUIL_MOD")  # 1 octet signé
    TRANS_PARCEL_SEUIL_MOD: int = _Layout.alloc(NUM_PARCELS, "TRANS_PARCEL_SEUIL_MOD")  # 30 octets signés
    TRANS_PARCEL_FLAGS: int = _Layout.alloc(NUM_PARCELS, "TRANS_PARCEL_FLAGS")  # 30 octets bitmask
    TRANS_ONCE_PER_TURN: int = _Layout.alloc(8, "TRANS_ONCE_PER_TURN")  # 8 octets = 64 bits
    TRANS_GARDIEN_OPENED_MASK: int = _Layout.alloc(1, "TRANS_GARDIEN_OPENED_MASK")  # bits 0..5 = cases 1..6 ouvertes ce tour
    TRANS_BUG_DEVIATED_MASK: int = _Layout.alloc(1, "TRANS_BUG_DEVIATED_MASK")  # bits 0..5 = sièges déviés par Bug en 3.2
    TRANS_HUMAIN_CHAMAN: int = _Layout.alloc(1, "TRANS_HUMAIN_CHAMAN")  # lo2 = def0, bits 2..3 = def1 (0/1/2)
    # bit 0 = oiseau_chose_d2 (masqué si paravents fermés != O) ; bit 1 = gardien_bet_lost_this_turn ; bits 2..7 = ibijau_f2_seats
    TRANS_V6_4_FLAGS: int = _Layout.alloc(1, "TRANS_V6_4_FLAGS")
    TRANS_OISEAU_PERCHOIR: int = _Layout.alloc(1, "TRANS_OISEAU_PERCHOIR")  # bits 0..1 = face, bit 2 = kind, 3..5 = idx, 6 = locked
    TRANS_ALTERED_SEATS_MASK: int = _Layout.alloc(1, "TRANS_ALTERED_SEATS_MASK")  # bits 0..5 = sièges altérés en 3.2
    TRANS_PUSHED_HEART_MASK: int = _Layout.alloc(2, "TRANS_PUSHED_HEART_MASK")  # 12 bits = machines poussées vers cœur en 5.1
    TRANS_MACHINE_ETOUFFEE_MASK: int = _Layout.alloc(2, "TRANS_MACHINE_ETOUFFEE_MASK")  # 12 bits = machines Étouffées (90°) ce tour
    TRANS_MACHINE_FACEDOWN_MASK: int = _Layout.alloc(2, "TRANS_MACHINE_FACEDOWN_MASK")  # 12 bits = jetons Machine face cachée (R2 = 0 en m(r))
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
    """Configuration immuable d'une partie (socle v6.4 par défaut + banc comparatif v6.5, Mode 1..4)."""

    n_players: int = 4
    mode: int = 2
    peuples: tuple[str, ...] = ()
    exp_seed: int = 42
    rep_id: int = 0
    coordonnateur_initial: int = 0
    max_revision_passes: int = 4

    # Sélections de profils optionnelles Mode 3/4 (Panier 2) : ((slot_id, profile_key), ...)
    tile_profiles: tuple[tuple[str, str], ...] = ()

    # Drapeau optionnel de comparaison B0' (socle symétrique pur sans 3+3 ni Enracinement)
    symmetric_core_only: bool = False

    # Paramètres de variante (v6.4 canonique par défaut ; v6.5 atomique en banc comparatif)
    profil_piste: str = CANONICAL_PROFIL_PISTE
    tactique_profile: str = "V6_4"
    bounded_advance_on_new_route: bool = False

    # Champs dérivés immuables calculés à l'initialisation
    p_max: int = CANONICAL_P_MAX
    dotation_arbres: tuple[int, ...] = CANONICAL_DOTATION
    dotation_souches: tuple[int, ...] = (0, 0, 0, 0)
    seuil_base_parcelles: tuple[int, ...] = CANONICAL_DOTATION
    bulldozer_init_parcel: int = BULLDOZER_INIT_PARCEL
    abatteuse_init_parcel: int = ABATTEUSE_INIT_PARCEL
    lisiere_slots: tuple[str, ...] = ()
    total_gardiens_partie: int = 0
    total_reves_partie: int = 0
    nb_animaux_sauvages: int = 0
    nb_peuples_oniriques: int = 0

    def __post_init__(self) -> None:
        assert 3 <= self.n_players <= MAX_N, f"n_players invalide : {self.n_players}"
        assert self.mode in (1, 2, 3, 4), f"mode invalide : {self.mode}"
        assert self.profil_piste in TRACK_PROFILES_SPEC, (
            f"Profil de piste inconnu : {self.profil_piste} (attendus : {sorted(TRACK_PROFILES_SPEC)})"
        )
        assert self.tactique_profile in TACTIQUE_PROFILES_SPEC, (
            f"Profil de réglette inconnu : {self.tactique_profile} "
            f"(attendus : {sorted(TACTIQUE_PROFILES_SPEC)})"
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

        p_max, dot_a, dot_s, seuil_b, bu_init, ab_init = TRACK_PROFILES_SPEC[self.profil_piste]
        object.__setattr__(self, "p_max", p_max)
        object.__setattr__(self, "dotation_arbres", dot_a)
        object.__setattr__(self, "dotation_souches", dot_s)
        object.__setattr__(self, "seuil_base_parcelles", seuil_b)
        object.__setattr__(self, "bulldozer_init_parcel", bu_init)
        object.__setattr__(self, "abatteuse_init_parcel", ab_init)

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

    @property
    def atomic_tactics(self) -> bool:
        """Vrai lorsque la grammaire atomique v6.5 (« 1 activation = 1 cible = 1 parade ») est active."""
        return self.tactique_profile != "V6_4"

    def tactique_spec(self, code: int) -> TactiqueSpec:
        """Retourne le `TactiqueSpec` du rang `1..6` pour la réglette active."""
        return TACTIQUE_PROFILES_SPEC[self.tactique_profile][code]

    def seuil_base_parcel(self, p: int) -> int:
        """Retourne le Seuil de Parade gravé de la parcelle `p` (1..p_max)."""
        return self.seuil_base_parcelles[p - 1]

    def parcel_token_cap(self, p: int) -> int:
        """Retourne le plafond physique Arbres+Souches de la parcelle `p` (1..p_max)."""
        return self.dotation_arbres[p - 1] + self.dotation_souches[p - 1]

    @property
    def common_4_parcels(self) -> tuple[int, ...]:
        """Indices `1..p_max` des 4 parcelles communes (p=1..4 en P4, p=2..5 en P5)."""
        return (2, 3, 4, 5) if self.p_max == 5 else (1, 2, 3, 4)

    @property
    def common_4_init_trees_per_ray(self) -> int:
        """Nombre d'Arbres debout initiaux par rayon sur les 4 parcelles communes."""
        return sum(self.dotation_arbres[p - 1] for p in self.common_4_parcels)

    @property
    def has_insectes_peuple(self) -> bool:
        """Vrai uniquement si le Peuple Insectes ('I') siège autour de la table (clôture Essaim INV-21)."""
        return "I" in self.peuples

    @property
    def accessories_enabled(self) -> bool:
        """Vrai si les accessoires 3+3 sont actifs (actifs par défaut en Mode >= 2 sauf symmetric_core_only)."""
        return self.mode >= 2 and not self.symmetric_core_only

    @property
    def enracinement_enabled(self) -> bool:
        """Vrai si l'Enracinement volontaire au ménage est actif (actif par défaut en Mode >= 2 sauf symmetric_core_only)."""
        return self.mode >= 2 and not self.symmetric_core_only

    def seat_of_peuple(self, peuple_code: str) -> int | None:
        """Retourne le siège contrôlant ce Peuple, ou None s'il est absent de la table."""
        for idx, code in enumerate(self.peuples):
            if code == peuple_code:
                return idx
        return None

    def profile_for_slot(self, slot_id: str) -> str | None:
        """Retourne le profil actif d'un emplacement (v6.2 : Bug=B & Colonie=B ; Mode 3/4 : STANDARD_A ou NEUTRE)."""
        if self.mode == 1:
            return None
        if slot_id in ("SLOT_BUG_CERVEAU", "SLOT_COLONISATION_GARDIENS"):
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


class FurtiviteCellObs(NamedTuple):
    slots_faces: tuple[int, int, int, int]
    nb_def_rive_0: int
    nb_def_rive_1: int
    insectes: int


class LisiereTileObs(NamedTuple):
    tile_id: str
    status: int
    constructors: int


class GardienSlotObs(NamedTuple):
    gardien_num: int
    tile_id: str | None
    face: int
    remaining_defenders: int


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


_MASKED_HAS_CARD_SENTINEL: int = 0x0F
_ZERO_DECK_BYTES: bytes = b"\x00" * (DECK_SLOTS_CAPACITY // 2)
_ZERO_TRANSIENT_BYTES: bytes = b"\x00" * (_Mem.TRANSIENT_END - _Mem.TRANSIENT_START)
_ZERO_6_BYTES: bytes = b"\x00" * MAX_N
_ZERO_12_BYTES: bytes = b"\x00" * 12
_ZERO_15_BYTES: bytes = b"\x00" * 15


class PlayerObservation:
    """Vue immuable strictement isolée sur snapshot 384 octets assaini (zéro fuite paquet/mains)."""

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
    def tour(self) -> int:
        return self._snap[_Mem.TOUR]

    @property
    def step(self) -> int:
        return self._snap[_Mem.STEP]

    @property
    def coordonnateur(self) -> int:
        return self._snap[_Mem.COORDONNATEUR]

    @property
    def paravents_ouverts(self) -> bool:
        return bool(self._snap[_Mem.FLAGS] & _FLAG_PARAVENTS_OUVERTS)

    @property
    def repousse_finale_applied(self) -> bool:
        return bool(self._snap[_Mem.FLAGS] & _FLAG_REPOUSSE_APPLIED)

    @property
    def nb_peuples_oniriques(self) -> int:
        return self._cfg.nb_peuples_oniriques

    @property
    def gardien_pari_enabled(self) -> bool:
        return self._cfg.mode >= 2 and self._cfg.nb_animaux_sauvages >= 1

    @property
    def triggers_lit(self) -> int:
        return self._snap[_Mem.TRIGGERS_LIT]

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

    def hand_of(self, seat: int) -> HandObs:
        """Accès direct O(1) à la main observée d'un siège (masquée si paravent fermé)."""
        hp = _Mem.PLAYER_HANDS + seat * 2
        u16 = self._snap[hp] | (self._snap[hp + 1] << 8)
        card = u16 & 0x0F
        if card == _MASKED_HAS_CARD_SENTINEL:
            return HandObs(True, None, None, None, None, None)
        if not self.paravents_ouverts and seat != self.observer_seat:
            return HandObs(False, None, None, None, None, None)
        return HandObs(
            card != CARD_NONE,
            card,
            (u16 >> 4) & 0x07,
            (u16 >> 7) & 0x07,
            (u16 >> 10) & 0x07,
            (u16 >> 13) & 0x07,
        )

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
    def furtivite(self) -> tuple[tuple[FurtiviteCellObs, ...], ...]:
        buf = self._snap
        n = self._cfg.n_players
        p_max = self._cfg.p_max
        rows: list[tuple[FurtiviteCellObs, ...]] = []
        for l_idx in range(n):
            row: list[FurtiviteCellObs] = []
            for p_off in range(p_max):
                sb = buf[_Mem.FURTIVITE_SLOTS + l_idx] if p_off == 0 else 0
                s0, s1, s2, s3 = sb & 3, (sb >> 2) & 3, (sb >> 4) & 3, (sb >> 6) & 3
                row.append(
                    FurtiviteCellObs(
                        (s0, s1, s2, s3),
                        (1 if s0 else 0) + (1 if s1 else 0),
                        (1 if s2 else 0) + (1 if s3 else 0),
                        0,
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
                out.append(GardienSlotObs(0, None, 1, 0))
            else:
                out.append(
                    GardienSlotObs(
                        g_num,
                        _GARDIEN_STR_TABLE[g_num],
                        2 if (gb & 0x10) else 1,
                        self.gardien_pari_defenders(c_off + 1),
                    )
                )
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
    def piste_colonie(self) -> tuple[int, ...]:
        buf = self._snap
        return tuple(buf[_Mem.PISTE_COLONIE + i] for i in range(TRACK_LEN))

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
        """Retourne True si la parcelle (r, p) est une Route Forestière (0 Arbre, 0 Souche)."""
        return self._snap[_Mem.FORET_ARBRES_SOUCHES + r * MAX_P + (p - 1)] == 0

    def parcel_arbres(self, r: int, p: int) -> int:
        """Nombre d'Arbres debout sur (r, p) en O(1)."""
        return (self._snap[_Mem.FORET_ARBRES_SOUCHES + r * MAX_P + (p - 1)] >> 4) & 0x0F

    def parcel_souches(self, r: int, p: int) -> int:
        """Nombre de Souches sur (r, p) en O(1)."""
        return self._snap[_Mem.FORET_ARBRES_SOUCHES + r * MAX_P + (p - 1)] & 0x0F

    def parcel_insectes(self, r: int, p: int) -> int:
        """Nombre d'Insectes sur (r, p) en O(1)."""
        return self._snap[_Mem.FORET_INSECTES + r * MAX_P + (p - 1)]

    def parcel_piege(self, r: int, p: int) -> int:
        """État du Piège (0=aucun, 1=actif) sur (r, p) en O(1)."""
        idx = r * MAX_P + (p - 1)
        return (self._snap[_Mem.FORET_PIEGES + (idx >> 2)] >> ((idx & 3) * 2)) & 0x03

    def parcel_defenseurs(self, r: int, p: int) -> int:
        """Nombre de Défenseurs en forêt sur (r, p) en O(1)."""
        idx = r * MAX_P + (p - 1)
        b = self._snap[_Mem.FORET_DEFENSEURS + (idx >> 1)]
        return ((b >> 4) & 0x0F) if (idx & 1) else (b & 0x0F)

    def parcel_def1_count(self, r: int, p: int) -> int:
        """Nombre de 1ers Défenseurs (Étape 2.1, publics) posés sur la parcelle (r, p)."""
        target_raw = _LOC_FORET_BASE + r * MAX_P + (p - 1)
        buf = self._snap
        cnt = 0
        for s in range(self._cfg.n_players):
            if buf[_Mem.PLAYER_DEF_LOC + s * 2] == target_raw:
                cnt += 1
        return cnt

    def parcel_has_nid(self, r: int, p: int) -> bool:
        """Retourne True si un Nid est présent sur (r, p) en Mode >= 2."""
        if self._cfg.mode < 2:
            return False
        target_loc = r * MAX_P + p
        buf = self._snap
        for m_idx in range(NUM_NIDS):
            if (buf[_Mem.NIDS_STATE + m_idx] & 0x7F) == target_loc:
                return True
        return False

    def furtivite_defs_and_ins(self, lisiere: int, p: int) -> tuple[int, int]:
        """Retourne (nb_total_defenseurs, nb_insectes=0) sur la case Furtivité (lisiere, p) en O(1)."""
        if p != 1:
            return 0, 0
        sb = self._snap[_Mem.FURTIVITE_SLOTS + lisiere]
        nb_d = (
            (1 if (sb & 3) else 0)
            + (1 if ((sb >> 2) & 3) else 0)
            + (1 if ((sb >> 4) & 3) else 0)
            + (1 if ((sb >> 6) & 3) else 0)
        )
        return nb_d, 0

    def furtivite_rive_defs(self, lisiere: int, p: int, rive: int) -> int:
        """Retourne le nombre de Défenseurs (0..2) sur la rive `rive` (0 ou 1) de (lisiere, p) en O(1)."""
        if p != 1:
            return 0
        sb = self._snap[_Mem.FURTIVITE_SLOTS + lisiere]
        if rive == 0:
            return (1 if (sb & 3) else 0) + (1 if ((sb >> 2) & 3) else 0)
        return (1 if ((sb >> 4) & 3) else 0) + (1 if ((sb >> 6) & 3) else 0)

    def is_ray_furtivite_open(self, ray: int) -> bool:
        """Vrai si la piste de forêt `ray` n'est pas intégralement rasée (au moins 1 parcelle non-Route et >= 1 machine non retirée)."""
        has_non_route = False
        for p in range(1, self._cfg.p_max + 1):
            if not self.is_route(ray, p):
                has_non_route = True
                break
        if not has_non_route:
            return False
        for mt in (MACHINE_ABATTEUSE, MACHINE_BULLDOZER):
            _, st = self.machine_pos_status(ray, mt)
            if st != MACHINE_STATUS_RETIRED:
                return True
        return False

    def rooted_sentinels_on_ray(self, ray: int) -> int:
        """Nombre de tuiles enracinées en Sentinelle permanente sur la Rive Sabotage du rayon `ray` (0..2)."""
        if self._cfg.mode < 2:
            return 0
        buf = self._snap
        target_r1 = ray + 1
        cnt = 0
        for idx in range(2 * self._cfg.n_players):
            b = buf[_Mem.ROOTED_TILES + idx]
            if b != 0 and (b & 0x07) == target_r1:
                cnt += 1
        return min(2, cnt)

    def furtivite_rive_capacity(self, ray: int, rive: int) -> int:
        """Nombre maximal de Défenseurs actifs posables sur la rive `rive` de `ray` (Effet Sentinelle INV-14)."""
        if rive == FURT_RIVE_SABOTAGE:
            return max(0, 2 - self.rooted_sentinels_on_ray(ray))
        return 2

    def furtivite_rive_total_occupancy(self, ray: int, rive: int) -> int:
        """Occupation totale (Défenseurs actifs + tuiles enracinées en Sentinelle si Rive Sabotage, 0..2)."""
        defs = self.furtivite_ray_rive_defs(ray, rive)
        if rive == FURT_RIVE_SABOTAGE:
            return min(2, defs + self.rooted_sentinels_on_ray(ray))
        return defs

    def furtivite_ray_rive_defs(self, ray: int, rive: int) -> int:
        """Nombre de Défenseurs actifs (0..2) sur la rive `rive` (0=Piège, 1=Sabotage) au pied du rayon `ray`."""
        return self.furtivite_rive_defs(ray, 1, rive)

    def furtivite_ray_rive_split(self, ray: int, rive: int) -> tuple[int, int]:
        """Retourne `(nb_reflexion, nb_definitif)` sur la rive `rive` au pied du rayon `ray`."""
        sb = self._snap[_Mem.FURTIVITE_SLOTS + ray]
        s_a = (sb & 3) if rive == 0 else ((sb >> 4) & 3)
        s_b = ((sb >> 2) & 3) if rive == 0 else ((sb >> 6) & 3)
        n_ref = (1 if s_a == FACE_REFLEXION else 0) + (1 if s_b == FACE_REFLEXION else 0)
        n_def = (1 if s_a == FACE_DEFINITIF else 0) + (1 if s_b == FACE_DEFINITIF else 0)
        return n_ref, n_def

    def furtivite_ray_def1_rive_count(self, ray: int, rive: int) -> int:
        """Nombre de 1ers Défenseurs (2.1, publics) posés sur la rive `rive` au pied du rayon `ray`."""
        base_raw = _LOC_FURT_BASE + (ray * MAX_P) * 4 + rive * 2
        buf = self._snap
        cnt = 0
        for s in range(self._cfg.n_players):
            raw = buf[_Mem.PLAYER_DEF_LOC + s * 2]
            if raw == base_raw or raw == base_raw + 1:
                cnt += 1
        return cnt

    def player_def1_furtivite_target(self, seat: int) -> tuple[int, int] | None:
        """Retourne `(ray, rive)` si le 1er Défenseur de `seat` est en Furtivité, sinon None."""
        raw = self._snap[_Mem.PLAYER_DEF_LOC + seat * 2]
        if _LOC_FURT_BASE <= raw < _LOC_LISIERE_BASE:
            rel = raw - _LOC_FURT_BASE
            cell_idx, slot_0_3 = rel // 4, rel % 4
            return cell_idx // MAX_P, slot_0_3 // 2
        return None

    def player_def2_furtivite_target(self, seat: int) -> tuple[int, int] | None:
        """Retourne `(ray, rive)` si le 2e Défenseur de `seat` est en Furtivité, sinon None."""
        raw = self._snap[_Mem.PLAYER_DEF_LOC + seat * 2 + 1]
        if _LOC_FURT_BASE <= raw < _LOC_LISIERE_BASE:
            rel = raw - _LOC_FURT_BASE
            cell_idx, slot_0_3 = rel // 4, rel % 4
            return cell_idx // MAX_P, slot_0_3 // 2
        return None

    def mobilized_machines_for_ray(self, ray: int) -> int:
        """Retourne `m(ray)` (0..2) lorsque les paravents sont ouverts : jetons visibles (hors face cachée R2) + Ratissages."""
        assert self.paravents_ouverts, "mobilized_machines_for_ray requiert paravents_ouverts"
        cnt = 0
        for mt in (MACHINE_ABATTEUSE, MACHINE_BULLDOZER):
            pos, st = self.machine_pos_status(ray, mt)
            if st == MACHINE_STATUS_RETIRED or pos == 0:
                continue
            if self.machine_is_facedown(ray, mt):
                continue
            if st == MACHINE_STATUS_RATISSAGE:
                cnt += 1
                continue
            target_c = machine_card_code(ray, mt)
            for s in range(self._cfg.n_players):
                if self.hand_of(s).card == target_c:
                    cnt += 1
                    break
        return cnt

    def lisiere_tile_info(self, slot_idx: int) -> tuple[str, int, int]:
        """Retourne (tile_id, status, constructors) pour l'emplacement de lisière `slot_idx`."""
        lb = self._snap[_Mem.LISIERE_TILES + (slot_idx >> 1)]
        nib = ((lb >> 4) & 0x0F) if (slot_idx & 1) else (lb & 0x0F)
        return self._cfg.lisiere_slots[slot_idx], nib & 0x03, (nib >> 2) & 0x03

    def player_def1_lisiere_slot(self, seat: int) -> int | None:
        """Retourne `slot_idx` si le 1er Défenseur de `seat` est sur une tuile en lisière, sinon None."""
        raw = self._snap[_Mem.PLAYER_DEF_LOC + seat * 2]
        if _LOC_LISIERE_BASE <= raw < _LOC_GARDIEN_PARI_BASE:
            return raw - _LOC_LISIERE_BASE
        return None

    def player_def2_lisiere_slot(self, seat: int) -> int | None:
        """Retourne `slot_idx` si le 2e Défenseur de `seat` est sur une tuile en lisière, sinon None."""
        raw = self._snap[_Mem.PLAYER_DEF_LOC + seat * 2 + 1]
        if _LOC_LISIERE_BASE <= raw < _LOC_GARDIEN_PARI_BASE:
            return raw - _LOC_LISIERE_BASE
        return None

    def machine_pos_status(self, r: int, m_type: int) -> tuple[int, int]:
        """Retourne (position, status) de la machine `(r, m_type)` en O(1)."""
        ps = self._snap[_Mem.MACHINE_POS_STATUS + r * 2 + m_type]
        return ps & 0x07, (ps >> 3) & 0x03

    def machine_effective_rouges(self, r: int, m_type: int) -> int:
        """Retourne le nombre de jetons rouges physiques (INV-12 : 0 bonus imprimé en Ratissage)."""
        m_idx = r * 2 + m_type
        rb = self._snap[_Mem.MACHINE_ROUGES_BLEUS + m_idx]
        return (rb >> 4) & 0x0F

    def is_sommeil_victory(self) -> bool:
        """Vrai si tous les Rêves non enracinés sont en bloc à gauche ET aucun Rêve bloquant n'est enraciné (INV-22, R1)."""
        total_r = self._cfg.total_reves_partie
        if total_r <= 0 or self.has_any_rooted_reve:
            return False
        nonblocking_rooted_reves = 0
        buf = self._snap
        for idx in range(2 * self._cfg.n_players):
            b = buf[_Mem.ROOTED_TILES + idx]
            if (
                b != 0
                and not (b & 0x40)
                and SYNERGY_META[self._cfg.lisiere_slots[idx]][0] == FAMILLE_REVE
            ):
                nonblocking_rooted_reves += 1
        req_r = total_r - nonblocking_rooted_reves
        if req_r <= 0:
            return False
        for i in range(req_r):
            if not is_reve_code(buf[_Mem.TACTIQUES_PISTE_ID + i]):
                return False
        return True

    def count_face2_gardiens_on_track(self) -> int:
        """Nombre de Gardiens actuellement en piste sur leur Face 2 (Éveil cumulatif INV-10)."""
        buf = self._snap
        cnt = 0
        for c_off in range(TRACK_LEN):
            gb = buf[_Mem.GARDIENS_PISTE + c_off]
            if (gb & 0x0F) > 0 and (gb & 0x10):
                cnt += 1
        return cnt

    def has_gardien_bet_lost_this_turn(self) -> bool:
        """Vrai si au moins un pari de Gardien a été perdu ce tour (y compris sauvé par Bouclier)."""
        return bool(self._snap[_Mem.TRANS_V6_4_FLAGS] & 0x02)

    def is_eveil_gardiens_victory(self) -> bool:
        """Éveil de la Forêt cumulatif v6.4 (INV-10, Tours 1..7, A >= 1) :
        au moins A + 1 Gardiens en piste en Face 2 ET 0 pari de Gardien perdu ce tour.
        """
        if self._cfg.mode < 2 or self._cfg.nb_animaux_sauvages < 1 or self.tour >= 8:
            return False
        if self.has_gardien_bet_lost_this_turn() or self.total_gardien_pari_defenders() > 0:
            return False
        return self.count_face2_gardiens_on_track() >= (self._cfg.nb_animaux_sauvages + 1)

    def gardien_available_at_case(self, case_1_6: int) -> bool:
        """Retourne True si un Gardien occupe la case `1..6` et porte >= 1 2e Défenseur actif."""
        gb = self._snap[_Mem.GARDIENS_PISTE + (case_1_6 - 1)]
        return (gb & 0x0F) > 0 and self.gardien_pari_defenders(case_1_6) >= 1

    def gardien_present_at_case(self, case_1_6: int) -> bool:
        """Retourne True si un Gardien est construit sur la case `1..6`."""
        gb = self._snap[_Mem.GARDIENS_PISTE + (case_1_6 - 1)]
        return (gb & 0x0F) > 0

    def gardien_face_at_case(self, case_1_6: int) -> int:
        """Retourne 0 (vide), 1 (Face 1) ou 2 (Face 2) sur la case `1..6`."""
        gb = self._snap[_Mem.GARDIENS_PISTE + (case_1_6 - 1)]
        if (gb & 0x0F) == 0:
            return 0
        return 2 if (gb & 0x10) else 1

    def gardien_pari_defenders(self, case_1_6: int) -> int:
        """Nombre de 2es Défenseurs actifs (non consommés) posés en pari sur la case `1..6`."""
        target_raw = _LOC_GARDIEN_PARI_BASE + (case_1_6 - 1)
        buf = self._snap
        cnt = 0
        for s in range(self._cfg.n_players):
            if buf[_Mem.PLAYER_DEF_LOC + s * 2 + 1] == target_raw:
                cnt += 1
        return cnt

    def gardien_pari_consumed(self, case_1_6: int) -> int:
        """Nombre de 2es Défenseurs déjà consommés par ouverture sur la case `1..6` ce tour."""
        target_raw = _LOC_GARDIEN_PARI_CONSUMED_BASE + (case_1_6 - 1)
        buf = self._snap
        cnt = 0
        for s in range(self._cfg.n_players):
            if buf[_Mem.PLAYER_DEF_LOC + s * 2 + 1] == target_raw:
                cnt += 1
        return cnt

    def gardien_pari_defenders_split(self, case_1_6: int) -> tuple[int, int]:
        """Retourne `(nb_reflexion, nb_definitif)` des 2es Défenseurs actifs sur la case `1..6`."""
        target_raw = _LOC_GARDIEN_PARI_BASE + (case_1_6 - 1)
        buf = self._snap
        def_mask = buf[_Mem.PLAYER_DEF2_DEF_MASK]
        n_ref = 0
        n_def = 0
        for s in range(self._cfg.n_players):
            if buf[_Mem.PLAYER_DEF_LOC + s * 2 + 1] == target_raw:
                if def_mask & (1 << s):
                    n_def += 1
                else:
                    n_ref += 1
        return n_ref, n_def

    def total_gardien_pari_defenders(self) -> int:
        """Nombre total de 2es Défenseurs actifs (non consommés) sur la Piste des Gardiens."""
        buf = self._snap
        cnt = 0
        lo = _LOC_GARDIEN_PARI_BASE
        hi = _LOC_GARDIEN_PARI_BASE + TRACK_LEN
        for s in range(self._cfg.n_players):
            raw = buf[_Mem.PLAYER_DEF_LOC + s * 2 + 1]
            if lo <= raw < hi:
                cnt += 1
        return cnt

    def total_gardien_pari_engaged(self) -> int:
        """Nombre total de 2es Défenseurs engagés en 2.2 sur la Piste des Gardiens (actifs + consommés)."""
        buf = self._snap
        cnt = 0
        lo1 = _LOC_GARDIEN_PARI_BASE
        hi1 = _LOC_GARDIEN_PARI_BASE + TRACK_LEN
        lo2 = _LOC_GARDIEN_PARI_CONSUMED_BASE
        hi2 = _LOC_GARDIEN_PARI_CONSUMED_BASE + TRACK_LEN
        for s in range(self._cfg.n_players):
            raw = buf[_Mem.PLAYER_DEF_LOC + s * 2 + 1]
            if (lo1 <= raw < hi1) or (lo2 <= raw < hi2):
                cnt += 1
        return cnt

    def player_def2_gardien_pari_case(self, seat: int) -> int:
        """Retourne la case `1..6` ciblée en pari Gardien par le 2e Défenseur actif de `seat`, ou 0."""
        raw = self._snap[_Mem.PLAYER_DEF_LOC + seat * 2 + 1]
        if _LOC_GARDIEN_PARI_BASE <= raw < _LOC_GARDIEN_PARI_BASE + TRACK_LEN:
            return (raw - _LOC_GARDIEN_PARI_BASE) + 1
        return 0

    def reve_at_case(self, case_1_6: int) -> int:
        """Retourne r_num (1..10) si un Rêve occupe la case `1..6`, sinon 0."""
        code = self._snap[_Mem.TACTIQUES_PISTE_ID + (case_1_6 - 1)]
        return (code - TILE_R_BASE) if is_reve_code(code) else 0

    def reve_activation_defenders(self, case_1_6: int) -> int:
        """Nombre de Défenseurs debout (2.1 + 2.2, encore à résoudre) posés sur le Rêve en case `1..6`."""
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
        """Nombre de 1ers Défenseurs (2.1, fixes) posés debout sur le Rêve en case `1..6`."""
        target_raw = _LOC_REVE_ACTIVATION_BASE + (case_1_6 - 1)
        buf = self._snap
        cnt = 0
        for s in range(self._cfg.n_players):
            if buf[_Mem.PLAYER_DEF_LOC + s * 2] == target_raw:
                cnt += 1
        return cnt

    def reve_activation_consumed(self, case_1_6: int) -> int:
        """Nombre de Défenseurs couchés (Rêve déjà résolu) sur le Rêve en case `1..6` ce tour."""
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
        """Nombre total de Défenseurs debout (2.1 + 2.2) posés sur des Rêves."""
        buf = self._snap
        cnt = 0
        lo = _LOC_REVE_ACTIVATION_BASE
        hi = _LOC_REVE_ACTIVATION_BASE + TRACK_LEN
        for s in range(self._cfg.n_players):
            raw0 = buf[_Mem.PLAYER_DEF_LOC + s * 2]
            if lo <= raw0 < hi:
                cnt += 1
            raw1 = buf[_Mem.PLAYER_DEF_LOC + s * 2 + 1]
            if lo <= raw1 < hi:
                cnt += 1
        return cnt

    def total_reve_activation_engaged(self) -> int:
        """Nombre total de Défenseurs engagés en 2.1 ou 2.2 sur des Rêves (debout + couchés)."""
        buf = self._snap
        cnt = 0
        lo1 = _LOC_REVE_ACTIVATION_BASE
        hi1 = _LOC_REVE_ACTIVATION_BASE + TRACK_LEN
        lo2 = _LOC_REVE_ACTIVATION_CONSUMED_BASE
        hi2 = _LOC_REVE_ACTIVATION_CONSUMED_BASE + TRACK_LEN
        for s in range(self._cfg.n_players):
            for d in (0, 1):
                raw = buf[_Mem.PLAYER_DEF_LOC + s * 2 + d]
                if (lo1 <= raw < hi1) or (lo2 <= raw < hi2):
                    cnt += 1
        return cnt

    def reve_activation_defenders_split(self, case_1_6: int) -> tuple[int, int]:
        """Retourne `(nb_reflexion, nb_definitif)` des Défenseurs debout sur le Rêve en case `1..6`."""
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
        """Retourne la case `1..6` ciblée sur un Rêve par le 1er Défenseur (`2.1`) de `seat`, ou 0."""
        raw = self._snap[_Mem.PLAYER_DEF_LOC + seat * 2]
        if _LOC_REVE_ACTIVATION_BASE <= raw < _LOC_REVE_ACTIVATION_BASE + TRACK_LEN:
            return (raw - _LOC_REVE_ACTIVATION_BASE) + 1
        return 0

    def player_def2_reve_case(self, seat: int) -> int:
        """Retourne la case `1..6` ciblée sur un Rêve par le 2e Défenseur (`2.2`) de `seat`, ou 0."""
        raw = self._snap[_Mem.PLAYER_DEF_LOC + seat * 2 + 1]
        if _LOC_REVE_ACTIVATION_BASE <= raw < _LOC_REVE_ACTIVATION_BASE + TRACK_LEN:
            return (raw - _LOC_REVE_ACTIVATION_BASE) + 1
        return 0

    def tactique_code_bugs(self, rank_0_5: int) -> tuple[int, int]:
        """Retourne (code, bugs) au rang `0..5` de la Réglette des Tactiques."""
        buf = self._snap
        return (
            buf[_Mem.TACTIQUES_PISTE_ID + rank_0_5],
            buf[_Mem.PISTE_BUGS + rank_0_5],
        )

    # --- Accesseurs v6.4 (6 icônes, Accessoires 3+3 épurés, Enracinement sur Rive Sabotage, Pontes) ---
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
        """Retourne True si l'icône Gardien `1..6` est allumée (bit 5 pour 6=RESONANCE, 1 fois/vague)."""
        assert 1 <= case_num <= TRACK_LEN
        b = self._snap[_Mem.TRIGGERS_LIT]
        if case_num == TRIG_RESONANCE:
            return bool(b & 0x20)
        return bool(b & (1 << (case_num - 1)))

    @property
    def resonance_pending_count(self) -> int:
        """1 si Résonance (icône 6) est armée pour cette vague, 0 sinon (INV-09 v6.4)."""
        return 1 if (self._snap[_Mem.TRIGGERS_LIT] & 0x20) else 0

    @property
    def ecaille_deck_count(self) -> int:
        return self._snap[_Mem.ECAILLE_COUNTS] & 0x0F

    @property
    def ecaille_pending_count(self) -> int:
        return (self._snap[_Mem.ECAILLE_COUNTS] >> 4) & 0x0F

    def nid_has_ponte(self, m_num: int) -> bool:
        """Vrai si une ponte Écaille (G14) est glissée sous le Nid `M{m_num}`."""
        assert 1 <= m_num <= NUM_NIDS
        return bool(self._snap[_Mem.NID_PONTE_MASK] & (1 << (m_num - 1)))

    def count_nid_pontes(self) -> int:
        """Nombre total de pontes G14 actuellement glissées sous des Nids."""
        m = self._snap[_Mem.NID_PONTE_MASK] & 0x1F
        c = 0
        while m:
            m &= m - 1
            c += 1
        return c

    @property
    def croc_parcel(self) -> tuple[int, int] | None:
        """Retourne `(ray, p)` si le Croc Reptile est posé sur le plateau, sinon None (en réserve)."""
        loc = self._snap[_Mem.CROC_LOC]
        if loc == 0:
            return None
        p_idx = loc - 1
        return p_idx // MAX_P, (p_idx % MAX_P) + 1

    def machine_cale(self, r: int, m_type: int) -> int:
        """Retourne CALE_NONE (0) ou CALE_CAIMAN (1) sous la machine (exclusif G9)."""
        m_idx = r * 2 + m_type
        return (self._snap[_Mem.MACHINE_CALE + (m_idx >> 2)] >> ((m_idx & 3) * 2)) & 0x03

    def machine_has_alteration(self, r: int, m_type: int) -> bool:
        """Retourne True si la machine porte un jeton d'Altération des Entités (E)."""
        m_idx = r * 2 + m_type
        mask = self._snap[_Mem.MACHINE_ALTERATION_MASK] | (
            self._snap[_Mem.MACHINE_ALTERATION_MASK + 1] << 8
        )
        return bool(mask & (1 << m_idx))

    def machine_is_etouffee(self, r: int, m_type: int) -> bool:
        """Retourne True si la machine (mobile ou Ratissage) est Étouffée (90°) ce tour."""
        m_idx = r * 2 + m_type
        mask = self._snap[_Mem.TRANS_MACHINE_ETOUFFEE_MASK] | (
            self._snap[_Mem.TRANS_MACHINE_ETOUFFEE_MASK + 1] << 8
        )
        return bool(mask & (1 << m_idx))

    def machine_is_facedown(self, r: int, m_type: int) -> bool:
        """Retourne True si le jeton de la machine est retourné face cachée (R2 = 0 en m(r))."""
        m_idx = r * 2 + m_type
        mask = self._snap[_Mem.TRANS_MACHINE_FACEDOWN_MASK] | (
            self._snap[_Mem.TRANS_MACHINE_FACEDOWN_MASK + 1] << 8
        )
        return bool(mask & (1 << m_idx))

    def machine_passenger_insects(self, r: int, m_type: int) -> int:
        """Nombre d'Insectes passagers (M1) embarqués sur cette machine."""
        m_idx = r * 2 + m_type
        b = self._snap[_Mem.MACHINE_PASSENGER_INS + (m_idx >> 1)]
        return ((b >> 4) & 0x0F) if (m_idx & 1) else (b & 0x0F)

    @property
    def duel_state(self) -> tuple[int, int, int]:
        """Retourne `(status, ray, p)` du jeton Duel Mammifère (`(DUEL_NONE, 0, 0)` si en réserve)."""
        raw = self._snap[_Mem.DUEL_STATE]
        st = (raw >> 5) & 0x03
        loc = raw & 0x1F
        if st == DUEL_NONE or loc == 0:
            return (DUEL_NONE, 0, 0)
        p_idx = loc - 1
        return (st, p_idx // MAX_P, (p_idx % MAX_P) + 1)

    def humain_chaman_archetype(self, def_idx: int) -> int:
        """Archétype Chamane (CHAMAN_NONE/TAMBOUR/CHANT) du Défenseur `def_idx` (0 ou 1) de H."""
        assert def_idx in (0, 1)
        b = self._snap[_Mem.TRANS_HUMAIN_CHAMAN]
        return (b & 0x03) if def_idx == 0 else ((b >> 2) & 0x03)

    @property
    def oiseau_has_perchoir(self) -> bool:
        """Vrai si un jeton est actuellement posé face cachée sur le Perchoir de Vigie de O."""
        return self._snap[_Mem.OISEAU_PERCHOIR_CARD] != CARD_NONE

    @property
    def oiseau_perchoir_card(self) -> int | None:
        """Code carte sur le Perchoir de O (None si masqué pour autrui ou vide si CARD_NONE)."""
        raw = self._snap[_Mem.OISEAU_PERCHOIR_CARD]
        if raw == _MASKED_HAS_CARD_SENTINEL:
            return None
        return raw

    @property
    def is_oiseau_perchoir_revealed(self) -> bool:
        """Vrai si le jeton du Perchoir de O a été révélé publiquement ce tour."""
        return bool(self._snap[_Mem.TRANS_ALTERED_SEATS_MASK] & 0x40)

    @property
    def oiseau_chose_d2(self) -> bool:
        """Vrai si O a retenu son 2e dé (`d2`) plutôt que `d1` (masqué aux autres paravents fermés)."""
        return bool(self._snap[_Mem.TRANS_V6_4_FLAGS] & 0x01)

    def discarded_die_of(self, seat: int) -> int | None:
        """Dé écarté (1..6) sous le paravent de `seat`, ou None si masqué/non lancé (INV-07)."""
        h = self.hand_of(seat)
        if h.d1 is None or h.d2 is None or h.d1 == 0 or h.d2 == 0:
            return None
        if seat == self._cfg.seat_of_peuple("O") and self._cfg.accessories_enabled:
            return h.d1 if self.oiseau_chose_d2 else h.d2
        return max(h.d1, h.d2)

    @property
    def oiseau_perchoir_signal(self) -> tuple[int, int, int, bool]:
        """Retourne `(face, kind, idx, locked)` du Perchoir de Vigie orientable (`face=0` si non posé)."""
        raw = self._snap[_Mem.TRANS_OISEAU_PERCHOIR]
        face = raw & 0x03
        if face == PERCHOIR_NONE:
            return (PERCHOIR_NONE, 0, 0, False)
        kind = (raw >> 2) & 0x01
        idx = (raw >> 3) & 0x07
        locked = bool(raw & 0x40)
        return (face, kind, idx, locked)

    @property
    def oiseau_plume(self) -> tuple[int, int, int, bool]:
        """Alias rétro-compatible vers `oiseau_perchoir_signal`."""
        return self.oiseau_perchoir_signal

    def is_slot_rooted(self, slot_idx: int) -> bool:
        """Vrai si la tuile de lisière `slot_idx` a été enracinée volontairement sur la Rive Sabotage."""
        return self._snap[_Mem.ROOTED_TILES + slot_idx] != 0

    def slot_rooted_gue_marque(self, slot_idx: int) -> bool:
        """Vrai si la tuile enracinée `slot_idx` est en Gué marqué (R2 90° -> 2 Souches)."""
        return bool(self._snap[_Mem.ROOTED_TILES + slot_idx] & 0x10)

    def slot_rooted_info(self, slot_idx: int) -> tuple[int, int, int, bool] | None:
        """Retourne `(ray, slot_on_rive 0|1, tier_souches 1|2, blocks_sommeil)` si enraciné, sinon None."""
        b = self._snap[_Mem.ROOTED_TILES + slot_idx]
        if b == 0:
            return None
        ray = (b & 0x07) - 1
        slot_on_rive = 1 if (b & 0x08) else 0
        tier = 2 if (b & 0x20) else 1
        blocks_sommeil = bool(b & 0x40)
        return ray, slot_on_rive, tier, blocks_sommeil

    def list_rooted_tiles(self) -> list[tuple[int, str, int, int, int]]:
        """Liste toutes les tuiles enracinées : `(slot_idx, tile_id, ray, slot_on_rive, tier_souches)`."""
        if self._cfg.mode < 2:
            return []
        out: list[tuple[int, str, int, int, int]] = []
        buf = self._snap
        for idx in range(2 * self._cfg.n_players):
            b = buf[_Mem.ROOTED_TILES + idx]
            if b != 0:
                ray = (b & 0x07) - 1
                slot_on_rive = 1 if (b & 0x08) else 0
                tier = 2 if (b & 0x20) else 1
                out.append((idx, self._cfg.lisiere_slots[idx], ray, slot_on_rive, tier))
        return out

    @property
    def has_any_rooted_reve(self) -> bool:
        """Vrai si au moins un Rêve bloquant le Sommeil a été enraciné (tous Rêves sauf R1, INV-22)."""
        if self._cfg.mode < 2:
            return False
        buf = self._snap
        for idx in range(2 * self._cfg.n_players):
            b = buf[_Mem.ROOTED_TILES + idx]
            if b != 0 and (b & 0x40):
                return True
        return False

    @property
    def rooted_tiles(self) -> tuple[tuple[int, str, int, int, int], ...]:
        """Tuiles enracinées : tuple de `(slot_idx, tile_id, ray, slot_on_rive, tier_souches)`."""
        return tuple(self.list_rooted_tiles())

    def waiting_defenders_count(self, seat: int) -> int:
        """Nombre de Défenseurs couchés « en attente » devant `seat` (après construction 3.1)."""
        buf = self._snap
        cnt = 0
        if buf[_Mem.PLAYER_DEF_LOC + seat * 2] == _LOC_WAITING:
            cnt += 1
        if buf[_Mem.PLAYER_DEF_LOC + seat * 2 + 1] == _LOC_WAITING:
            cnt += 1
        return cnt


# --- Encodage compact des localisations de pions Défenseurs (0..229, 255) ---
# 0 : en main
# 1..30 : parcelle Forêt (1 + r * MAX_P + (p - 1))
# 31..150 : slot jumeau Furtivité (31 + (l * MAX_P + (p - 1)) * 4 + slot_0_3)
# 151..162 : tuile Synergie en lisière (151 + lisiere_slot_idx)
# 163..168 : Gardien ciblé en pari d'activation 2.2 (actif, non consommé : 163 + (case_1_6 - 1))
# 169..174 : Rêve sur piste ciblé en activation 2.1/2.2 (debout, encore à résoudre : 169 + (case_1_6 - 1))
# 175..180 : Défenseur consommé par ouverture d'un Gardien (encoche latérale jusqu'en 6.2 : 175 + (case_1_6 - 1))
# 181..186 : Défenseur couché à plat sur Rêve résolu en 3.2 (181 + (case_1_6 - 1))
# 187 : Défenseur couché « en attente » devant son propriétaire après construction (INV-19)
# 188..217 : Chamane en Bourbier sur une Route Forestière (G7 : 188 + r * MAX_P + (p - 1))
# 218..229 : Oiseau posé en Saisie sur le jeton d'une machine mobile (G11 : 218 + r * 2 + m_type)
# 255 : impasse (aucune case légale disponible ce tour, pion consommé hors plateau jusqu'en 6.2)
_LOC_HAND: int = 0
_LOC_FORET_BASE: int = 1
_LOC_FURT_BASE: int = _LOC_FORET_BASE + NUM_PARCELS  # 31
_LOC_LISIERE_BASE: int = _LOC_FURT_BASE + NUM_PARCELS * 4  # 151
_LOC_GARDIEN_PARI_BASE: int = _LOC_LISIERE_BASE + NUM_SYNERGY_SLOTS  # 163
_LOC_REVE_ACTIVATION_BASE: int = _LOC_GARDIEN_PARI_BASE + TRACK_LEN  # 169
_LOC_GARDIEN_PARI_CONSUMED_BASE: int = _LOC_REVE_ACTIVATION_BASE + TRACK_LEN  # 175
_LOC_REVE_ACTIVATION_CONSUMED_BASE: int = _LOC_GARDIEN_PARI_CONSUMED_BASE + TRACK_LEN  # 181
_LOC_WAITING: int = _LOC_REVE_ACTIVATION_CONSUMED_BASE + TRACK_LEN  # 187
_LOC_BOURBIER_BASE: int = _LOC_WAITING + 1  # 188..217
_LOC_SAISIE_HARPIE_BASE: int = _LOC_BOURBIER_BASE + NUM_PARCELS  # 218..229
_LOC_IMPASSE: int = 255


class GameState:
    """État complet d'une partie, intégralement contenu dans bytearray(384) + _continuation légère."""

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
        """Extrait immuable des octets alloués (pour assertions de tests et hachage déterministe)."""
        return bytes(self._buf[: _Mem.USED_BYTES])

    # ------------------------------------------------------------------
    # Initialisation d'une nouvelle partie
    # ------------------------------------------------------------------
    def _init_board(self) -> None:
        cfg = self.cfg
        n = cfg.n_players

        self.tour = 1
        self.step = STEP_1_2_DEAL
        self.coordonnateur = cfg.coordonnateur_initial
        self.paravents_ouverts = False

        self.triggers_lit = 0

        # Parcelles Forêt (dotation Arbres + éventuelles Souches initiales du profil de piste)
        for r in range(n):
            for p in range(1, cfg.p_max + 1):
                self.set_parcel_arbres_souches(
                    r, p, cfg.dotation_arbres[p - 1], cfg.dotation_souches[p - 1]
                )

        # Tuiles de Synergie en lisière (Mode 2+)
        if cfg.mode >= 2:
            for slot_idx in range(2 * n):
                self.set_lisiere_tile_state(slot_idx, LISIERE_UNCONSTRUCTED, 0)

        # Piste des Tactiques fixe T1..T6 imprimée en dur
        for rank_idx in range(TRACK_LEN):
            self.set_tactique_at_rank(rank_idx, rank_idx + 1)

        # Machines : départ décalé selon le profil de piste (P4: Bulldozer p1 / Abatteuse p2 ; P5: p2 / p3)
        for r in range(n):
            self.set_machine_pos_status(
                r, MACHINE_ABATTEUSE, cfg.abatteuse_init_parcel, MACHINE_STATUS_NORMAL
            )
            self.set_machine_pos_status(
                r, MACHINE_BULLDOZER, cfg.bulldozer_init_parcel, MACHINE_STATUS_NORMAL
            )

        # Paquet Machine initial (2N cartes Machine, 0 Sabotage, mélange initial reshuffle_count=0)
        self.sabotage_deck_count = 0
        self.sabotage_pending_count = 0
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
    def triggers_lit(self) -> int:
        return self._buf[_Mem.TRIGGERS_LIT]

    @triggers_lit.setter
    def triggers_lit(self, mask: int) -> None:
        assert 0 <= mask <= 0xFF
        self._buf[_Mem.TRIGGERS_LIT] = mask

    def get_resonance_pending_count(self) -> int:
        """Retourne 1 si l'icône 6 (RESONANCE) est allumée pour la vague en cours, sinon 0 (INV-09)."""
        return 1 if self.is_trigger_lit(TRIG_RESONANCE) else 0

    def light_trigger(self, case_num: int) -> None:
        """Allume l'icône Gardien `1..6` (drapeau 1 bit par icône, INV-09)."""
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
        """Éteint l'icône Gardien `1..6`."""
        assert 1 <= case_num <= TRACK_LEN
        self._buf[_Mem.TRIGGERS_LIT] &= ~(1 << (case_num - 1))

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
        """Une parcelle à 0 Arbre et 0 Souche est une Route Forestière."""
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

    def get_parcel_defenseurs(self, r: int, p: int) -> int:
        idx = self._assert_active_parcel(r, p)
        return self._get_nibble(_Mem.FORET_DEFENSEURS, idx)

    def set_parcel_defenseurs(self, r: int, p: int, count: int) -> None:
        idx = self._assert_active_parcel(r, p)
        assert 0 <= count <= 15
        self._set_nibble(_Mem.FORET_DEFENSEURS, idx, count)

    def get_parcel_nid(self, r: int, p: int) -> tuple[int, bool]:
        """Retourne (m_num 1..5 ou 0, active_ce_tour)."""
        idx = self._assert_active_parcel(r, p)
        target_loc = idx + 1
        for m_idx in range(NUM_NIDS):
            raw = self._buf[_Mem.NIDS_STATE + m_idx]
            if (raw & 0x7F) == target_loc:
                return m_idx + 1, bool(raw & 0x80)
        return 0, False

    def get_parcel_nid_encoded(self, r: int, p: int) -> int:
        """Retourne 0 ou (id_slot_M | (0x80 si activé ce tour))."""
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
        # Toute ponte (G14) glissée sous un Nid quittant la forêt retourne en réserve Reptile (INV-16)
        self.set_nid_ponte(m_num, False)

    def set_nid_activated(self, m_num: int, active_ce_tour: bool) -> None:
        assert 1 <= m_num <= NUM_NIDS
        raw = self._buf[_Mem.NIDS_STATE + (m_num - 1)]
        assert (raw & 0x7F) != 0, "Nid absent du plateau"
        self._buf[_Mem.NIDS_STATE + (m_num - 1)] = (raw & 0x7F) | (0x80 if active_ce_tour else 0)

    def get_nid_position(self, m_num: int) -> tuple[int, int, bool] | None:
        """Retourne (ray, p, active_ce_tour) si le Nid M{m_num} est en forêt, sinon None."""
        assert 1 <= m_num <= NUM_NIDS
        raw = self._buf[_Mem.NIDS_STATE + (m_num - 1)]
        loc = raw & 0x7F
        if loc == 0:
            return None
        p_idx = loc - 1
        return p_idx // MAX_P, (p_idx % MAX_P) + 1, bool(raw & 0x80)

    def get_nid_ponte(self, m_num: int) -> bool:
        """Vrai si une Écaille Ponte (G14 Le Téju) est glissée sous le Nid `M{m_num}`."""
        assert 1 <= m_num <= NUM_NIDS
        return bool(self._buf[_Mem.NID_PONTE_MASK] & (1 << (m_num - 1)))

    def set_nid_ponte(self, m_num: int, has_ponte: bool) -> None:
        """Pose ou retire une Écaille Ponte (G14 Le Téju) sous le Nid `M{m_num}`."""
        assert 1 <= m_num <= NUM_NIDS
        bit = 1 << (m_num - 1)
        if has_ponte:
            self._buf[_Mem.NID_PONTE_MASK] |= bit
        else:
            self._buf[_Mem.NID_PONTE_MASK] &= ~bit

    def count_nid_pontes(self) -> int:
        """Nombre total d'Écailles Ponte (G14) actuellement glissées sous des Nids."""
        mask = self._buf[_Mem.NID_PONTE_MASK]
        cnt = 0
        for m_idx in range(NUM_NIDS):
            if mask & (1 << m_idx):
                cnt += 1
        return cnt

    def count_total_insects_on_board(self) -> int:
        """Total physique d'Insectes en jeu (parcelles + Réglette + Piste Gardiens + passagers)."""
        if not self.cfg.has_insectes_peuple:
            return 0
        total = 0
        for r in range(self.cfg.n_players):
            for p in range(1, self.cfg.p_max + 1):
                total += self.get_parcel_insectes(r, p)
            for mt in (MACHINE_ABATTEUSE, MACHINE_BULLDOZER):
                total += self.get_machine_passenger_insects(r, mt)
        for c in range(1, TRACK_LEN + 1):
            total += self.get_bugs_at_case(c) + self.get_colonie_at_case(c)
        return total

    # Navigation sur rayon en sautant les Routes Forestières
    def next_non_razed_towards_heart(self, r: int, from_p: int) -> int | None:
        """Prochaine parcelle non rasée vers le cœur (p > from_p), ou None."""
        assert 0 <= r < self.cfg.n_players
        assert 0 <= from_p <= self.cfg.p_max
        for cand in range(from_p + 1, self.cfg.p_max + 1):
            if not self.is_route_forestiere(r, cand):
                return cand
        return None

    def next_non_razed_towards_border(self, r: int, from_p: int) -> int | None:
        """Prochaine parcelle non rasée vers la bordure (p < from_p), ou None."""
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
        """Nombre total d'Arbres debout sur les 4 parcelles communes (p=1..4 en P4, p=2..5 en P5)."""
        parcels = self.cfg.common_4_parcels
        return sum(
            self.get_parcel_arbres(r, p)
            for r in range(self.cfg.n_players)
            for p in parcels
        )

    def total_power_tokens_plateau(self) -> int:
        """Somme totale des jetons Puissance (rouges physiques) portés par les machines actives."""
        total = 0
        for r in range(self.cfg.n_players):
            for mt in (MACHINE_ABATTEUSE, MACHINE_BULLDOZER):
                pos, st, _ = self.get_machine_pos_status(r, mt)
                if st != MACHINE_STATUS_RETIRED and pos > 0:
                    r_tok, _ = self.get_machine_tokens(r, mt)
                    total += r_tok
        return total

    def total_blue_tokens_plateau(self) -> int:
        """Somme totale des jetons Bleus (Surchauffe) portés par les machines actives."""
        total = 0
        for r in range(self.cfg.n_players):
            for mt in (MACHINE_ABATTEUSE, MACHINE_BULLDOZER):
                pos, st, _ = self.get_machine_pos_status(r, mt)
                if st != MACHINE_STATUS_RETIRED and pos > 0:
                    _, b_tok = self.get_machine_tokens(r, mt)
                    total += b_tok
        return total

    # ------------------------------------------------------------------
    # Accesseurs Furtivité à 4 emplacements jumeaux (slots 0,1 = rive 0 ; 2,3 = rive 1)
    # ------------------------------------------------------------------
    def _assert_active_furtivite(self, lisiere: int, p: int) -> int:
        assert 0 <= lisiere < self.cfg.n_players
        assert 1 <= p <= self.cfg.p_max
        return lisiere

    def lisiere_ray_for_rive(self, lisiere: int, rive: int) -> int:
        assert 0 <= lisiere < self.cfg.n_players
        assert rive in (0, 1)
        return lisiere if rive == 0 else (lisiere + 1) % self.cfg.n_players

    def get_furtivite_slot_face(self, lisiere: int, p: int, slot_0_3: int) -> int:
        idx = self._assert_active_furtivite(lisiere, p)
        assert 0 <= slot_0_3 <= 3
        if p != 1:
            return FACE_VIDE
        b = self._buf[_Mem.FURTIVITE_SLOTS + idx]
        return (b >> (slot_0_3 * 2)) & 0x03

    def set_furtivite_slot_face(self, lisiere: int, p: int, slot_0_3: int, face: int) -> None:
        idx = self._assert_active_furtivite(lisiere, p)
        assert p == 1, "Furtivité v6.2 indexée uniquement par rayon (p=1)"
        assert 0 <= slot_0_3 <= 3
        assert face in (FACE_VIDE, FACE_REFLEXION, FACE_DEFINITIF)
        shift = slot_0_3 * 2
        b = self._buf[_Mem.FURTIVITE_SLOTS + idx]
        self._buf[_Mem.FURTIVITE_SLOTS + idx] = (b & ~(0x03 << shift)) | (face << shift)

    def get_furtivite_slots(self, lisiere: int, p: int) -> tuple[int, int, int, int]:
        idx = self._assert_active_furtivite(lisiere, p)
        if p != 1:
            return (FACE_VIDE, FACE_VIDE, FACE_VIDE, FACE_VIDE)
        b = self._buf[_Mem.FURTIVITE_SLOTS + idx]
        return (b & 0x03, (b >> 2) & 0x03, (b >> 4) & 0x03, (b >> 6) & 0x03)

    def get_furtivite_nb_def_rive(self, lisiere: int, p: int, rive: int) -> int:
        assert rive in (0, 1)
        s0, s1, s2, s3 = self.get_furtivite_slots(lisiere, p)
        if rive == 0:
            return int(s0 != FACE_VIDE) + int(s1 != FACE_VIDE)
        return int(s2 != FACE_VIDE) + int(s3 != FACE_VIDE)

    def get_furtivite_total_defs(self, lisiere: int, p: int) -> int:
        s0, s1, s2, s3 = self.get_furtivite_slots(lisiere, p)
        return (
            int(s0 != FACE_VIDE)
            + int(s1 != FACE_VIDE)
            + int(s2 != FACE_VIDE)
            + int(s3 != FACE_VIDE)
        )

    def get_furtivite_insectes(self, lisiere: int, p: int) -> int:
        self._assert_active_furtivite(lisiere, p)
        return 0

    def set_furtivite_insectes(self, lisiere: int, p: int, count: int) -> None:
        self._assert_active_furtivite(lisiere, p)
        assert count == 0, "Insectes en Furtivité strictement interdits en v6.2"

    # ------------------------------------------------------------------
    # Suivi individuel des Défenseurs 1 & 2 par joueur + primitives de pose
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

    def decode_def_loc(self, raw_loc: int) -> tuple[str, int, int, int]:
        """Décode une localisation brute en (kind, a, b, c)."""
        if raw_loc == _LOC_HAND:
            return ("HAND", 0, 0, 0)
        if raw_loc == _LOC_WAITING:
            return ("WAITING", 0, 0, 0)
        if raw_loc == _LOC_IMPASSE:
            return ("IMPASSE", 0, 0, 0)
        if _LOC_FORET_BASE <= raw_loc < _LOC_FURT_BASE:
            p_idx = raw_loc - _LOC_FORET_BASE
            return ("FORET", p_idx // MAX_P, (p_idx % MAX_P) + 1, 0)
        if _LOC_FURT_BASE <= raw_loc < _LOC_LISIERE_BASE:
            rel = raw_loc - _LOC_FURT_BASE
            cell_idx, slot_0_3 = rel // 4, rel % 4
            return ("FURTIVITE", cell_idx // MAX_P, (cell_idx % MAX_P) + 1, slot_0_3)
        if _LOC_LISIERE_BASE <= raw_loc < _LOC_GARDIEN_PARI_BASE:
            slot_idx = raw_loc - _LOC_LISIERE_BASE
            return ("LISIERE", slot_idx, 0, 0)
        if _LOC_GARDIEN_PARI_BASE <= raw_loc < _LOC_GARDIEN_PARI_BASE + TRACK_LEN:
            case_1_6 = (raw_loc - _LOC_GARDIEN_PARI_BASE) + 1
            return ("GARDIEN_PARI", case_1_6, 0, 0)
        if _LOC_REVE_ACTIVATION_BASE <= raw_loc < _LOC_REVE_ACTIVATION_BASE + TRACK_LEN:
            case_1_6 = (raw_loc - _LOC_REVE_ACTIVATION_BASE) + 1
            return ("REVE_ACTIVATION", case_1_6, 0, 0)
        if (
            _LOC_GARDIEN_PARI_CONSUMED_BASE
            <= raw_loc
            < _LOC_GARDIEN_PARI_CONSUMED_BASE + TRACK_LEN
        ):
            case_1_6 = (raw_loc - _LOC_GARDIEN_PARI_CONSUMED_BASE) + 1
            return ("GARDIEN_PARI_CONSUMED", case_1_6, 0, 0)
        if (
            _LOC_REVE_ACTIVATION_CONSUMED_BASE
            <= raw_loc
            < _LOC_REVE_ACTIVATION_CONSUMED_BASE + TRACK_LEN
        ):
            case_1_6 = (raw_loc - _LOC_REVE_ACTIVATION_CONSUMED_BASE) + 1
            return ("REVE_ACTIVATION_CONSUMED", case_1_6, 0, 0)
        if _LOC_BOURBIER_BASE <= raw_loc < _LOC_SAISIE_HARPIE_BASE:
            p_idx = raw_loc - _LOC_BOURBIER_BASE
            return ("BOURBIER", p_idx // MAX_P, (p_idx % MAX_P) + 1, 0)
        if _LOC_SAISIE_HARPIE_BASE <= raw_loc < _LOC_SAISIE_HARPIE_BASE + 12:
            m_idx = raw_loc - _LOC_SAISIE_HARPIE_BASE
            return ("SAISIE_HARPIE", m_idx // 2, m_idx % 2, 0)
        return ("IMPASSE", 0, 0, 0)

    def mark_defender_waiting(self, seat: int, def_idx: int) -> None:
        """Couche le Défenseur (seat, def_idx) « en attente » devant son propriétaire (après construction 3.1, INV-19)."""
        self.remove_player_defender(seat, def_idx)
        self.set_player_def_loc_raw(seat, def_idx, _LOC_WAITING)

    def list_waiting_defenders(self) -> list[tuple[int, int]]:
        """Retourne tous les `(seat, def_idx)` actuellement couchés « en attente »."""
        out: list[tuple[int, int]] = []
        for s in range(self.cfg.n_players):
            for d in (0, 1):
                if self.get_player_def_loc_raw(s, d) == _LOC_WAITING:
                    out.append((s, d))
        return out

    def list_available_waiting_defenders(self) -> list[tuple[int, int]]:
        """Retourne tous les `(seat, def_idx)` « en attente » (bâtisseurs couchés, couchés sur Rêve résolu,
        ou sur une rive de Furtivité après 4.1).
        """
        waiting: list[tuple[int, int]] = []
        furt: list[tuple[int, int]] = []
        reve_cons: list[tuple[int, int]] = []
        reve_act: list[tuple[int, int]] = []
        step_now = self.step
        for s in range(self.cfg.n_players):
            for d in (0, 1):
                raw = self.get_player_def_loc_raw(s, d)
                if raw == _LOC_WAITING:
                    waiting.append((s, d))
                    continue
                if raw == _LOC_HAND or raw == _LOC_IMPASSE:
                    continue
                kind, a, _, _ = self.decode_def_loc(raw)
                if kind == "FURTIVITE" and step_now >= STEP_4_2_NIDS:
                    furt.append((s, d))
                elif kind == "REVE_ACTIVATION_CONSUMED":
                    reve_cons.append((s, d))
                elif kind == "REVE_ACTIVATION":
                    resolved = step_now >= STEP_4_1_FURTIVITE
                    if not resolved and 1 <= a <= TRACK_LEN:
                        code = self.get_tactique_at_rank(a - 1)
                        if is_reve_code(code) and self.has_reve_opened_this_turn(code - TILE_R_BASE):
                            resolved = True
                    if resolved:
                        reve_act.append((s, d))
        return waiting + furt + reve_cons + reve_act

    def list_defenders_on_reve_case(self, case_1_6: int) -> list[tuple[int, int]]:
        """Retourne tous les `(seat, def_idx)` (debout + couchés) présents sur le Rêve en `case_1_6`."""
        assert 1 <= case_1_6 <= TRACK_LEN
        act_raw = _LOC_REVE_ACTIVATION_BASE + (case_1_6 - 1)
        con_raw = _LOC_REVE_ACTIVATION_CONSUMED_BASE + (case_1_6 - 1)
        out: list[tuple[int, int]] = []
        for s in range(self.cfg.n_players):
            for d in (0, 1):
                raw = self.get_player_def_loc_raw(s, d)
                if raw == act_raw or raw == con_raw:
                    out.append((s, d))
        return out

    def list_defenders_on_parcel(self, ray: int, p: int) -> list[tuple[int, int]]:
        """Retourne tous les `(seat, def_idx)` suivis actuellement sur la parcelle `(ray, p)`."""
        target_raw = _LOC_FORET_BASE + self._parcel_idx(ray, p)
        out: list[tuple[int, int]] = []
        for s in range(self.cfg.n_players):
            for d in (0, 1):
                if self.get_player_def_loc_raw(s, d) == target_raw:
                    out.append((s, d))
        return out

    def remove_player_defender(self, seat: int, def_idx: int) -> None:
        """Retire proprement le Défenseur (seat, def_idx) de sa position actuelle vers la main."""
        raw = self.get_player_def_loc_raw(seat, def_idx)
        if raw == _LOC_HAND:
            return
        kind, a, b, c = self.decode_def_loc(raw)
        if kind == "FORET":
            cur = self.get_parcel_defenseurs(a, b)
            assert cur >= 1
            self.set_parcel_defenseurs(a, b, cur - 1)
        elif kind == "FURTIVITE":
            self.set_furtivite_slot_face(a, b, c, FACE_VIDE)
        elif kind == "LISIERE":
            st, nb = self.get_lisiere_tile_state(a)
            if nb >= 1:
                self.set_lisiere_tile_state(a, st, nb - 1)
        self.set_player_def_loc_raw(seat, def_idx, _LOC_HAND)
        if def_idx == 1:
            self.set_player_def2_definitif(seat, False)

    def place_defender_foret(self, seat: int, def_idx: int, r: int, p: int, face: int) -> None:
        assert not self.is_route_forestiere(r, p), "Pose interdite sur une Route Forestière"
        assert face in (FACE_REFLEXION, FACE_DEFINITIF)
        self.remove_player_defender(seat, def_idx)
        self.set_parcel_defenseurs(r, p, self.get_parcel_defenseurs(r, p) + 1)
        raw = _LOC_FORET_BASE + self._parcel_idx(r, p)
        self.set_player_def_loc_raw(seat, def_idx, raw)
        if def_idx == 1:
            self.set_player_def2_definitif(seat, face == FACE_DEFINITIF)

    def place_defender_bourbier(self, seat: int, def_idx: int, r: int, p: int) -> None:
        """Pose un Chamane en Bourbier sur la Route Forestière `(r, p)` (G7 Le Tapir)."""
        assert self.is_route_forestiere(r, p), "Un Bourbier ne peut être posé que sur une Route Forestière"
        self.remove_player_defender(seat, def_idx)
        raw = _LOC_BOURBIER_BASE + self._parcel_idx(r, p)
        self.set_player_def_loc_raw(seat, def_idx, raw)
        if def_idx == 1:
            self.set_player_def2_definitif(seat, True)

    def place_defender_saisie_harpie(
        self, seat: int, def_idx: int, ray: int, m_type: int
    ) -> None:
        """Pose un Défenseur Oiseau en Saisie sur le jeton de la machine mobile `(ray, m_type)` (G11)."""
        m_idx = self._machine_idx(ray, m_type)
        self.remove_player_defender(seat, def_idx)
        self.set_player_def_loc_raw(seat, def_idx, _LOC_SAISIE_HARPIE_BASE + m_idx)
        if def_idx == 1:
            self.set_player_def2_definitif(seat, True)

    def is_ray_furtivite_open(self, ray: int) -> bool:
        """Vrai si le rayon `ray` n'est pas intégralement rasé (>= 1 parcelle non-Route et >= 1 machine non retirée)."""
        assert 0 <= ray < self.cfg.n_players
        if self.first_non_razed_from_border(ray) is None:
            return False
        for mt in (MACHINE_ABATTEUSE, MACHINE_BULLDOZER):
            _, st, _ = self.get_machine_pos_status(ray, mt)
            if st != MACHINE_STATUS_RETIRED:
                return True
        return False

    def count_rooted_sentinels_on_ray(self, ray: int) -> int:
        """Nombre de tuiles enracinées en Sentinelle permanente sur la Rive Sabotage de `ray` (0, 1 ou 2)."""
        assert 0 <= ray < self.cfg.n_players
        if self.cfg.mode < 2:
            return 0
        target = ray + 1
        cnt = 0
        for idx in range(2 * self.cfg.n_players):
            b = self._buf[_Mem.ROOTED_TILES + idx]
            if b != 0 and (b & 0x07) == target:
                cnt += 1
        return cnt

    def get_furtivite_rive_capacity(self, ray: int, rive: int) -> int:
        """Nombre max de Défenseurs actifs posables sur `rive` de `ray` (Rive Piège=2, Sabotage=2-Sentinelles)."""
        assert 0 <= ray < self.cfg.n_players
        assert rive in (FURT_RIVE_PIEGE, FURT_RIVE_SABOTAGE)
        if rive == FURT_RIVE_PIEGE:
            return 2
        return max(0, 2 - self.count_rooted_sentinels_on_ray(ray))

    def get_furtivite_rive_total_occupancy(self, ray: int, rive: int) -> int:
        """Occupation totale (Défenseurs actifs + tuiles enracinées en Sentinelle) de `rive` sur `ray` (0..2)."""
        assert 0 <= ray < self.cfg.n_players
        assert rive in (FURT_RIVE_PIEGE, FURT_RIVE_SABOTAGE)
        defs = self.get_furtivite_nb_def_rive(ray, 1, rive)
        if rive == FURT_RIVE_SABOTAGE:
            return min(2, defs + self.count_rooted_sentinels_on_ray(ray))
        return defs

    def count_mobilized_machines_for_ray(self, ray: int) -> int:
        """Retourne `m(ray)` en 4.1 (`0`, `1` ou `2`) : jetons Machine visibles devant `ray` + Ratissages actifs.

        Indépendant de toute déviation ±1 et de tout Étouffement ; exclut les jetons retournés face cachée (R2).
        """
        assert 0 <= ray < self.cfg.n_players
        cnt = 0
        for mt in (MACHINE_ABATTEUSE, MACHINE_BULLDOZER):
            pos, st, _ = self.get_machine_pos_status(ray, mt)
            if st == MACHINE_STATUS_RETIRED or pos == 0:
                continue
            if st == MACHINE_STATUS_RATISSAGE:
                cnt += 1
                continue
            if self.is_machine_facedown_this_turn(ray, mt):
                continue
            target_card = machine_card_code(ray, mt)
            for s in range(self.cfg.n_players):
                card, _, _, _, _ = self.get_player_hand(s)
                if card == target_card:
                    cnt += 1
                    break
        return cnt

    def place_defender_furtivite(
        self,
        seat: int,
        def_idx: int,
        ray: int,
        rive: int,
        face: int,
        preferred_twin: int = 0,
    ) -> None:
        """Pose librement un Défenseur en Furtivité au pied du rayon `ray` (`rive` 0=Piège, 1=Sabotage)."""
        assert 0 <= ray < self.cfg.n_players
        assert rive in (FURT_RIVE_PIEGE, FURT_RIVE_SABOTAGE)
        assert preferred_twin in (0, 1)
        assert face in (FACE_REFLEXION, FACE_DEFINITIF)
        assert self.is_ray_furtivite_open(ray), (
            "Zone de Furtivité fermée : piste intégralement transformée en Routes Forestières"
        )

        self.remove_player_defender(seat, def_idx)

        cap = self.get_furtivite_rive_capacity(ray, rive)
        assert self.get_furtivite_nb_def_rive(ray, 1, rive) < cap, (
            "Rive Furtivité déjà pleine (2 places occupées avec Sentinelles)"
        )

        cell_idx = self._parcel_idx(ray, 1)
        base_raw = _LOC_FURT_BASE + cell_idx * 4
        slot_a = rive * 2 + preferred_twin
        slot_b = rive * 2 + (1 - preferred_twin)
        target_slot = (
            slot_a
            if self.get_furtivite_slot_face(ray, 1, slot_a) == FACE_VIDE
            else slot_b
        )
        assert self.get_furtivite_slot_face(ray, 1, target_slot) == FACE_VIDE

        self.set_furtivite_slot_face(ray, 1, target_slot, face)
        self.set_player_def_loc_raw(seat, def_idx, base_raw + target_slot)
        if def_idx == 1:
            self.set_player_def2_definitif(seat, face == FACE_DEFINITIF)

    def flip_defender2_to_definitif_in_place(self, seat: int) -> None:
        """Retourne sur place le 2e Défenseur réflexion -> définitif (sans aucun tirage)."""
        raw = self.get_player_def_loc_raw(seat, 1)
        assert raw != _LOC_HAND, "2e Défenseur non posé"
        kind, a, b, c = self.decode_def_loc(raw)
        if kind == "FURTIVITE":
            self.set_furtivite_slot_face(a, b, c, FACE_DEFINITIF)
        self.set_player_def2_definitif(seat, True)

    def place_defender_lisiere_tile(
        self, seat: int, def_idx: int, lisiere_slot_idx: int, face: int
    ) -> None:
        assert self.cfg.mode >= 2, "Tuiles G/R/M interdites en Mode 1"
        assert 0 <= lisiere_slot_idx < 2 * self.cfg.n_players
        assert face in (FACE_REFLEXION, FACE_DEFINITIF)
        self.remove_player_defender(seat, def_idx)
        st, nb = self.get_lisiere_tile_state(lisiere_slot_idx)
        assert st == LISIERE_UNCONSTRUCTED, "Tuile déjà construite ou indisponible"
        assert nb < 2, "Tuile déjà pleine (2 constructeurs)"
        self.set_lisiere_tile_state(lisiere_slot_idx, st, nb + 1)
        self.set_player_def_loc_raw(seat, def_idx, _LOC_LISIERE_BASE + lisiere_slot_idx)
        if def_idx == 1:
            self.set_player_def2_definitif(seat, face == FACE_DEFINITIF)

    def count_gardien_pari_defenders_at_case(self, case_1_6: int) -> int:
        """Nombre de 2es Défenseurs actifs (non consommés) posés en pari sur la case `1..6`."""
        assert 1 <= case_1_6 <= TRACK_LEN
        target_raw = _LOC_GARDIEN_PARI_BASE + (case_1_6 - 1)
        cnt = 0
        for s in range(self.cfg.n_players):
            if self.get_player_def_loc_raw(s, 1) == target_raw:
                cnt += 1
        return cnt

    def count_gardien_pari_consumed_at_case(self, case_1_6: int) -> int:
        """Nombre de 2es Défenseurs déjà consommés par ouverture sur la case `1..6` ce tour."""
        assert 1 <= case_1_6 <= TRACK_LEN
        target_raw = _LOC_GARDIEN_PARI_CONSUMED_BASE + (case_1_6 - 1)
        cnt = 0
        for s in range(self.cfg.n_players):
            if self.get_player_def_loc_raw(s, 1) == target_raw:
                cnt += 1
        return cnt

    def total_gardien_pari_remaining(self) -> int:
        """Nombre total de 2es Défenseurs encore actifs (non consommés) sur la Piste des Gardiens."""
        cnt = 0
        lo = _LOC_GARDIEN_PARI_BASE
        hi = _LOC_GARDIEN_PARI_BASE + TRACK_LEN
        for s in range(self.cfg.n_players):
            raw = self.get_player_def_loc_raw(s, 1)
            if lo <= raw < hi:
                cnt += 1
        return cnt

    def total_gardien_pari_consumed(self) -> int:
        """Nombre total de Défenseurs déjà consommés par ouverture de Gardiens ce tour."""
        cnt = 0
        lo = _LOC_GARDIEN_PARI_CONSUMED_BASE
        hi = _LOC_GARDIEN_PARI_CONSUMED_BASE + TRACK_LEN
        for s in range(self.cfg.n_players):
            raw = self.get_player_def_loc_raw(s, 1)
            if lo <= raw < hi:
                cnt += 1
        return cnt

    def total_gardien_pari_engaged(self) -> int:
        """Nombre total de Défenseurs engagés en 2.2 sur la Piste des Gardiens (actifs + consommés)."""
        cnt = 0
        lo1 = _LOC_GARDIEN_PARI_BASE
        hi1 = _LOC_GARDIEN_PARI_BASE + TRACK_LEN
        lo2 = _LOC_GARDIEN_PARI_CONSUMED_BASE
        hi2 = _LOC_GARDIEN_PARI_CONSUMED_BASE + TRACK_LEN
        for s in range(self.cfg.n_players):
            raw = self.get_player_def_loc_raw(s, 1)
            if (lo1 <= raw < hi1) or (lo2 <= raw < hi2):
                cnt += 1
        return cnt

    def place_defender_gardien_pari(self, seat: int, case_1_6: int, face: int) -> None:
        """Engage le Défenseur de `seat` en pari d'activation sur le Gardien en case `1..6` (max 2)."""
        assert self.cfg.mode >= 2 and self.cfg.nb_animaux_sauvages >= 1, (
            "Pari d'activation des Gardiens inactif sans Animal Sauvage"
        )
        assert 1 <= case_1_6 <= TRACK_LEN
        assert face in (FACE_REFLEXION, FACE_DEFINITIF)
        self.remove_player_defender(seat, 1)
        g_num, _ = self.get_gardien_at_case(case_1_6)
        assert g_num > 0, "Aucun Gardien présent sur cette case"
        assert self.count_gardien_pari_defenders_at_case(case_1_6) < GARDIEN_BET_CAP, (
            f"Plafond de pari atteint sur case {case_1_6} (max {GARDIEN_BET_CAP} Défenseurs en 2.2)"
        )
        self.set_player_def_loc_raw(seat, 1, _LOC_GARDIEN_PARI_BASE + (case_1_6 - 1))
        self.set_player_def2_definitif(seat, face == FACE_DEFINITIF)

    def consume_one_gardien_pari_defender(self, case_1_6: int) -> bool:
        """Glisse 1 Défenseur actif sur la case `1..6` dans son encoche latérale jusqu'en 6.2."""
        assert 1 <= case_1_6 <= TRACK_LEN
        src_raw = _LOC_GARDIEN_PARI_BASE + (case_1_6 - 1)
        dst_raw = _LOC_GARDIEN_PARI_CONSUMED_BASE + (case_1_6 - 1)
        for s in range(self.cfg.n_players):
            if self.get_player_def_loc_raw(s, 1) == src_raw:
                self.set_player_def_loc_raw(s, 1, dst_raw)
                return True
        return False

    def count_reve_activation_defenders_at_case(self, case_1_6: int) -> int:
        """Nombre de Défenseurs debout (encore à résoudre) posés sur le Rêve en case `1..6`."""
        assert 1 <= case_1_6 <= TRACK_LEN
        target_raw = _LOC_REVE_ACTIVATION_BASE + (case_1_6 - 1)
        cnt = 0
        for s in range(self.cfg.n_players):
            for d in (0, 1):
                if self.get_player_def_loc_raw(s, d) == target_raw:
                    cnt += 1
        return cnt

    def count_reve_activation_consumed_at_case(self, case_1_6: int) -> int:
        """Nombre de Défenseurs couchés (consommés / Rêve résolu) sur le Rêve en case `1..6` ce tour."""
        assert 1 <= case_1_6 <= TRACK_LEN
        target_raw = _LOC_REVE_ACTIVATION_CONSUMED_BASE + (case_1_6 - 1)
        cnt = 0
        for s in range(self.cfg.n_players):
            for d in (0, 1):
                if self.get_player_def_loc_raw(s, d) == target_raw:
                    cnt += 1
        return cnt

    def total_reve_activation_remaining(self) -> int:
        """Nombre total de Défenseurs encore debout sur des Rêves."""
        cnt = 0
        lo = _LOC_REVE_ACTIVATION_BASE
        hi = _LOC_REVE_ACTIVATION_BASE + TRACK_LEN
        for s in range(self.cfg.n_players):
            for d in (0, 1):
                raw = self.get_player_def_loc_raw(s, d)
                if lo <= raw < hi:
                    cnt += 1
        return cnt

    def total_reve_activation_consumed(self) -> int:
        """Nombre total de Défenseurs couchés sur des Rêves ce tour."""
        cnt = 0
        lo = _LOC_REVE_ACTIVATION_CONSUMED_BASE
        hi = _LOC_REVE_ACTIVATION_CONSUMED_BASE + TRACK_LEN
        for s in range(self.cfg.n_players):
            for d in (0, 1):
                raw = self.get_player_def_loc_raw(s, d)
                if lo <= raw < hi:
                    cnt += 1
        return cnt

    def total_reve_activation_engaged(self) -> int:
        """Nombre total de Défenseurs engagés sur des Rêves (debout + couchés)."""
        cnt = 0
        lo1 = _LOC_REVE_ACTIVATION_BASE
        hi1 = _LOC_REVE_ACTIVATION_BASE + TRACK_LEN
        lo2 = _LOC_REVE_ACTIVATION_CONSUMED_BASE
        hi2 = _LOC_REVE_ACTIVATION_CONSUMED_BASE + TRACK_LEN
        for s in range(self.cfg.n_players):
            for d in (0, 1):
                raw = self.get_player_def_loc_raw(s, d)
                if (lo1 <= raw < hi1) or (lo2 <= raw < hi2):
                    cnt += 1
        return cnt

    def consume_reve_activation_defenders(self, case_1_6: int, count: int) -> int:
        """Couche jusqu'à `count` Défenseurs debout sur le Rêve en case `1..6` (2.1 d'abord puis 2.2)."""
        assert 1 <= case_1_6 <= TRACK_LEN
        if count <= 0:
            return 0
        src_raw = _LOC_REVE_ACTIVATION_BASE + (case_1_6 - 1)
        dst_raw = _LOC_REVE_ACTIVATION_CONSUMED_BASE + (case_1_6 - 1)
        consumed = 0
        n = self.cfg.n_players
        coord = self.coordonnateur
        for d in (0, 1):
            for off in range(n):
                if consumed >= count:
                    return consumed
                s = (coord + off) % n
                if self.get_player_def_loc_raw(s, d) == src_raw:
                    self.set_player_def_loc_raw(s, d, dst_raw)
                    consumed += 1
        return consumed

    def lay_down_all_defenders_on_reve(self, case_1_6: int) -> int:
        """Couche à plat tous les Défenseurs encore debout sur le Rêve `case_1_6` (marqueur résolu, INV-15)."""
        assert 1 <= case_1_6 <= TRACK_LEN
        src_raw = _LOC_REVE_ACTIVATION_BASE + (case_1_6 - 1)
        dst_raw = _LOC_REVE_ACTIVATION_CONSUMED_BASE + (case_1_6 - 1)
        laid = 0
        for s in range(self.cfg.n_players):
            for d in (0, 1):
                if self.get_player_def_loc_raw(s, d) == src_raw:
                    self.set_player_def_loc_raw(s, d, dst_raw)
                    laid += 1
        return laid

    def place_defender_reve_standing(self, seat: int, def_idx: int, case_1_6: int) -> None:
        """Pose ou transfère un Défenseur DEBOUT sur le Rêve `case_1_6` afin qu'il se résolve (R1/R2/G11)."""
        assert 1 <= case_1_6 <= TRACK_LEN
        assert is_reve_code(self.get_tactique_at_rank(case_1_6 - 1)), "Aucun Rêve sur ce rang"
        self.remove_player_defender(seat, def_idx)
        self.set_player_def_loc_raw(seat, def_idx, _LOC_REVE_ACTIVATION_BASE + (case_1_6 - 1))
        if def_idx == 1:
            self.set_player_def2_definitif(seat, True)

    def count_face2_gardiens_on_track(self) -> int:
        """Nombre de Gardiens actuellement en piste sur leur Face 2 (0..6, Éveil cumulatif INV-10)."""
        if self.cfg.mode < 2:
            return 0
        cnt = 0
        for c in range(1, TRACK_LEN + 1):
            g_num, face = self.get_gardien_at_case(c)
            if g_num > 0 and face == 2:
                cnt += 1
        return cnt

    def has_gardien_bet_lost_this_turn(self) -> bool:
        """Vrai si au moins 1 pari de Gardien a été perdu ce tour (même sauvé par Bouclier de lisière)."""
        return bool(self._buf[_Mem.TRANS_V6_4_FLAGS] & 0x02)

    def mark_gardien_bet_lost_this_turn(self) -> None:
        """Marque qu'au moins 1 pari de Gardien a été perdu à ce tour (INV-10 / INV-18)."""
        self._buf[_Mem.TRANS_V6_4_FLAGS] |= 0x02

    def is_eveil_attempt_eligible(self) -> bool:
        """Vrai si l'Éveil cumulatif est actif à ce tour (Mode 2+, A >= 1, Tours 1..7, INV-10)."""
        return self.cfg.mode >= 2 and self.cfg.nb_animaux_sauvages >= 1 and self.tour < 8

    def is_eveil_gardiens_victory(self) -> bool:
        """Éveil de la Forêt cumulatif en piste v6.4 (Tours 1..7, A >= 1, INV-10) :
        au moins `A + 1` Gardiens en piste sur leur Face 2 ET 0 pari de Gardien perdu à ce tour.
        """
        if not self.is_eveil_attempt_eligible():
            return False
        if self.has_gardien_bet_lost_this_turn():
            return False
        return self.count_face2_gardiens_on_track() >= (self.cfg.nb_animaux_sauvages + 1)

    def place_defender_reve_activation(
        self, seat: int, case_1_6: int, face: int, *, def_idx: int = 1
    ) -> None:
        """Engage un Défenseur (`def_idx` 0 en 2.1 ou 1 en 2.2) de `seat` sur un Rêve en case `1..6`."""
        assert self.cfg.mode >= 2, "Activation des Rêves interdite en Mode 1"
        assert def_idx in (0, 1)
        assert 1 <= case_1_6 <= TRACK_LEN
        assert face in (FACE_REFLEXION, FACE_DEFINITIF)
        assert is_reve_code(self.get_tactique_at_rank(case_1_6 - 1)), (
            "Aucun Rêve présent sur cette case"
        )
        self.remove_player_defender(seat, def_idx)
        self.set_player_def_loc_raw(seat, def_idx, _LOC_REVE_ACTIVATION_BASE + (case_1_6 - 1))
        if def_idx == 1:
            self.set_player_def2_definitif(seat, face == FACE_DEFINITIF)

    def mark_defender_impasse(self, seat: int, def_idx: int, face: int) -> None:
        """Consomme le Défenseur sans pose physique lorsque 100 % des cibles légales sont épuisées."""
        assert face in (FACE_REFLEXION, FACE_DEFINITIF)
        self.remove_player_defender(seat, def_idx)
        self.set_player_def_loc_raw(seat, def_idx, _LOC_IMPASSE)
        if def_idx == 1:
            self.set_player_def2_definitif(seat, face == FACE_DEFINITIF)

    # ------------------------------------------------------------------
    # Tuiles de Synergie en lisière (2N emplacements)
    # ------------------------------------------------------------------
    def get_lisiere_tile_state(self, slot_idx: int) -> tuple[int, int]:
        """Retourne (status, nb_constructors)."""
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
    # Piste des Gardiens 1..6 (index 0..5) — sans marqueur « utilisé »
    # ------------------------------------------------------------------
    def get_gardien_at_case(self, case_1_6: int) -> tuple[int, int]:
        """Retourne (g_num 0..15, face 1..2) sur la case 1..6."""
        assert 1 <= case_1_6 <= TRACK_LEN
        b = self._buf[_Mem.GARDIENS_PISTE + (case_1_6 - 1)]
        g_num = b & 0x0F
        if g_num == 0:
            return 0, 1
        face = 2 if (b & 0x10) else 1
        return g_num, face

    def set_gardien_at_case(self, case_1_6: int, g_num: int, face: int = 1) -> None:
        assert 1 <= case_1_6 <= TRACK_LEN
        assert 0 <= g_num <= 15
        if g_num == 0:
            self._buf[_Mem.GARDIENS_PISTE + (case_1_6 - 1)] = 0
            return
        assert face in (1, 2)
        val = g_num | (0x10 if face == 2 else 0)
        self._buf[_Mem.GARDIENS_PISTE + (case_1_6 - 1)] = val

    # ------------------------------------------------------------------
    # Piste des Tactiques / Rêves 1..6 & pistes Migration Bug / Colonie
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

    def get_colonie_at_case(self, case_1_6: int) -> int:
        assert 1 <= case_1_6 <= TRACK_LEN
        return self._buf[_Mem.PISTE_COLONIE + (case_1_6 - 1)]

    def set_colonie_at_case(self, case_1_6: int, count: int) -> None:
        assert 1 <= case_1_6 <= TRACK_LEN
        assert 0 <= count <= 255
        self._buf[_Mem.PISTE_COLONIE + (case_1_6 - 1)] = count

    # ------------------------------------------------------------------
    # Machines (ray 0..N-1, m_type 0=Abatteuse / 1=Bulldozer)
    # ------------------------------------------------------------------
    def _machine_idx(self, ray: int, m_type: int) -> int:
        assert 0 <= ray < self.cfg.n_players
        assert m_type in (MACHINE_ABATTEUSE, MACHINE_BULLDOZER)
        return ray * 2 + m_type

    def get_machine_pos_status(self, ray: int, m_type: int) -> tuple[int, int, bool]:
        """Retourne (pos 0..P_Max, status, pending_ratissage)."""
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
        """Retourne (rouges physiques, bleus)."""
        idx = self._machine_idx(ray, m_type)
        b = self._buf[_Mem.MACHINE_ROUGES_BLEUS + idx]
        return (b >> 4) & 0x0F, b & 0x0F

    def get_machine_effective_rouges(self, ray: int, m_type: int) -> int:
        """Retourne le nombre de jetons rouges physiques (v6.2 INV-12 : 0 bonus imprimé en Ratissage)."""
        r_tok, _ = self.get_machine_tokens(ray, m_type)
        return r_tok

    def set_machine_tokens(self, ray: int, m_type: int, rouges: int, bleus: int) -> None:
        idx = self._machine_idx(ray, m_type)
        assert 0 <= rouges <= 15 and 0 <= bleus <= 15
        self._buf[_Mem.MACHINE_ROUGES_BLEUS + idx] = (rouges << 4) | bleus

    def machines_on_parcel(self, ray: int, p: int) -> list[int]:
        """Retourne la liste des types de machines physiquement présentes sur (ray, p)."""
        out: list[int] = []
        for m_type in (MACHINE_ABATTEUSE, MACHINE_BULLDOZER):
            pos, st, _ = self.get_machine_pos_status(ray, m_type)
            if st != MACHINE_STATUS_RETIRED and pos == p:
                out.append(m_type)
        return out

    def is_sommeil_victory(self) -> bool:
        """Vrai si tous les Rêves en jeu (hors R1 enraciné non bloquant) sont en bloc à gauche (INV-22)."""
        total_r = self.cfg.total_reves_partie
        if total_r <= 0 or self.has_any_rooted_reve():
            return False
        non_blocking = 0
        for idx in range(2 * self.cfg.n_players):
            b = self._buf[_Mem.ROOTED_TILES + idx]
            if (
                b != 0
                and not (b & 0x40)
                and SYNERGY_META[self.cfg.lisiere_slots[idx]][0] == FAMILLE_REVE
            ):
                non_blocking += 1
        needed = total_r - non_blocking
        if needed <= 0:
            return False
        for i in range(needed):
            if not is_reve_code(self.get_tactique_at_rank(i)):
                return False
        return True

    # ------------------------------------------------------------------
    # Sac opaque (Machines, Sabotages, Écailles) & Mains secrètes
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
        assert 0 <= val <= 255
        self._buf[_Mem.SABOTAGE_DECK_COUNT] = val

    @property
    def sabotage_pending_count(self) -> int:
        return self._buf[_Mem.SABOTAGE_PENDING_COUNT]

    @sabotage_pending_count.setter
    def sabotage_pending_count(self, val: int) -> None:
        assert 0 <= val <= 255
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

    def count_active_cale_ecaille(self) -> int:
        """Nombre de jetons Écaille actuellement glissés en cale (0 en v6.4 ; conservé pour compatibilité)."""
        cnt = 0
        for r in range(self.cfg.n_players):
            for mt in (MACHINE_ABATTEUSE, MACHINE_BULLDOZER):
                if self.get_machine_cale(r, mt) == CALE_ECAILLE:
                    cnt += 1
        return cnt

    def count_total_ecailles_in_play(self) -> int:
        """Total physique d'Écailles sorties de la réserve Reptile (sac + attente + pontes G14 + cales <= 4)."""
        return (
            self.ecaille_deck_count
            + self.ecaille_pending_count
            + self.count_nid_pontes()
            + self.count_active_cale_ecaille()
        )

    def add_ecaille_to_bag(self, count: int = 1) -> int:
        """Ajoute jusqu'à `count` jetons Écaille depuis la réserve Reptile (plafond physique 4). Retourne le nombre ajouté."""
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

    def add_permanent_sabotage(self, count: int = 1, *, light_case_3: bool = True) -> None:
        """Ajoute définitivement +count jetons Sabotage (rejoignent le sac au ménage 6.3)."""
        assert count >= 1
        self.sabotage_pending_count += count
        if light_case_3:
            self.light_trigger(TRIG_SABOTAGE)

    def rebuild_and_shuffle_machine_deck(self, *, increment_reshuffle: bool) -> None:
        """Reconstitue le sac opaque hors Ratissages/retirées + Sabotages + Écailles et vide le Perchoir."""
        if increment_reshuffle:
            self.reshuffle_count += 1
        # Le jeton du Perchoir retourne au sac au ménage (INV-05)
        self._buf[_Mem.OISEAU_PERCHOIR_CARD] = CARD_NONE
        # Intégrer définitivement les Sabotages et Écailles acquis durant le tour
        total_sabotages = self.sabotage_deck_count + self.sabotage_pending_count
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

        keyed_cards.sort()
        shuffled = [c_code for _, c_code, _ in keyed_cards]
        self._store_deck_cards(shuffled)

    def _store_deck_cards(self, cards: list[int]) -> None:
        self.deck_len = len(cards)
        self.deck_cursor = 0
        for i in range(DECK_SLOTS_CAPACITY):
            code = cards[i] if i < len(cards) else CARD_NONE
            self._set_nibble(_Mem.DECK_CARDS, i, code)

    def remove_machine_card_from_deck_if_present(self, card_code: int) -> None:
        """Retire une carte Machine du paquet restant si elle passe en Siège en 1.1."""
        remaining: list[int] = []
        stored_count = min(self.deck_len, DECK_SLOTS_CAPACITY)
        removed = False
        for i in range(self.deck_cursor, stored_count):
            c = self._get_nibble(_Mem.DECK_CARDS, i)
            if not removed and c == card_code:
                removed = True
                continue
            remaining.append(c)
        if removed:
            self._store_deck_cards(remaining)

    def draw_next_machine_card(self) -> int:
        """Pioche la prochaine carte du paquet Machine (ou CARD_NONE si paquet épuisé)."""
        if self.deck_cursor >= self.deck_len:
            return CARD_NONE
        assert self.deck_cursor < DECK_SLOTS_CAPACITY
        c = self._get_nibble(_Mem.DECK_CARDS, self.deck_cursor)
        self.deck_cursor += 1
        return c

    def get_player_hand(self, seat: int) -> tuple[int, int, int, int, int]:
        """Retourne (card_code, d1, d2, lecture_m, bound_tactique) pour seat."""
        assert 0 <= seat < self.cfg.n_players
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
        assert 0 <= seat < self.cfg.n_players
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
        """Retourne (damaged_parcels_count 0..3, gained_red, attacked_this_turn)."""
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
        """Vrai si la machine du siège `seat` a déjà été annulée par un Rêve en 3.2 ce tour."""
        assert 0 <= seat < MAX_N
        mask = self._buf[_Mem.TRANS_REVE_OPENED_MASK] | (
            self._buf[_Mem.TRANS_REVE_OPENED_MASK + 1] << 8
        )
        return bool(mask & (1 << (10 + seat)))

    def mark_seat_cancelled_by_reve_this_turn(self, seat: int) -> None:
        """Marque le siège `seat` comme ayant eu sa machine annulée par un Rêve en 3.2."""
        assert 0 <= seat < MAX_N
        mask = self._buf[_Mem.TRANS_REVE_OPENED_MASK] | (
            self._buf[_Mem.TRANS_REVE_OPENED_MASK + 1] << 8
        )
        mask |= 1 << (10 + seat)
        self._buf[_Mem.TRANS_REVE_OPENED_MASK] = mask & 0xFF
        self._buf[_Mem.TRANS_REVE_OPENED_MASK + 1] = (mask >> 8) & 0xFF

    def get_step2_pass_state(self) -> tuple[int, bool]:
        """Retourne (pass_idx 0..15, moved_in_pass)."""
        b = self._buf[_Mem.TRANS_STEP2_STATE]
        return b & 0x0F, bool(b & 0x10)

    def set_step2_pass_state(self, pass_idx: int, moved_in_pass: bool) -> None:
        assert 0 <= pass_idx <= 15
        keep_hi = self._buf[_Mem.TRANS_STEP2_STATE] & 0xE0
        self._buf[_Mem.TRANS_STEP2_STATE] = keep_hi | pass_idx | (0x10 if moved_in_pass else 0)

    def get_global_mod_seuil_turn(self) -> int:
        """Modificateur global transitoire de Seuil de Parade pour le tour (-64..+63)."""
        raw = self._buf[_Mem.TRANS_GLOBAL_SEUIL_MOD]
        return raw - 256 if raw >= 128 else raw

    def add_global_mod_seuil_turn(self, delta: int) -> None:
        """Ajoute un bonus/malus transitoire global au Seuil de Parade pour le tour."""
        cur = self.get_global_mod_seuil_turn() + delta
        assert -64 <= cur <= 63
        self._buf[_Mem.TRANS_GLOBAL_SEUIL_MOD] = cur & 0xFF

    def get_machine_seuil_mod_turn(self, ray: int, m_type: int) -> int:
        """Modificateur transitoire de Seuil porté par une machine pour le tour (-8..+7)."""
        idx = self._machine_idx(ray, m_type)
        nib = self._get_nibble(_Mem.TRANS_MACHINE_SEUIL_MOD, idx)
        return nib - 16 if nib >= 8 else nib

    def add_machine_seuil_mod_turn(self, ray: int, m_type: int, delta: int) -> None:
        """Ajoute un bonus/malus transitoire de Seuil sur une machine (ex: G1 B Face 1, R10 A)."""
        idx = self._machine_idx(ray, m_type)
        cur = max(-8, min(7, self.get_machine_seuil_mod_turn(ray, m_type) + delta))
        self._set_nibble(_Mem.TRANS_MACHINE_SEUIL_MOD, idx, cur & 0x0F)

    def get_parcel_seuil_mod_turn(self, r: int, p: int) -> int:
        """Modificateur transitoire de Seuil sur la parcelle (r, p) pour le tour (-64..+63)."""
        idx = self._assert_active_parcel(r, p)
        raw = self._buf[_Mem.TRANS_PARCEL_SEUIL_MOD + idx]
        return raw - 256 if raw >= 128 else raw

    def add_parcel_seuil_mod_turn(self, r: int, p: int, delta: int) -> None:
        """Ajoute un bonus/malus transitoire de Seuil sur la parcelle (r, p) (ex: G4 A, G11 A, R9 A)."""
        idx = self._assert_active_parcel(r, p)
        cur = max(-64, min(63, self.get_parcel_seuil_mod_turn(r, p) + delta))
        self._buf[_Mem.TRANS_PARCEL_SEUIL_MOD + idx] = cur & 0xFF

    def get_parcel_flags_turn(self, r: int, p: int) -> int:
        """Retourne le bitmask transitoire de la parcelle (r, p) pour le tour."""
        idx = self._assert_active_parcel(r, p)
        return self._buf[_Mem.TRANS_PARCEL_FLAGS + idx]

    def has_parcel_flag_turn(self, r: int, p: int, flag_mask: int) -> bool:
        """Vérifie si le drapeau transitoire `flag_mask` est actif sur (r, p) ce tour."""
        return bool(self.get_parcel_flags_turn(r, p) & flag_mask)

    def set_parcel_flag_turn(self, r: int, p: int, flag_mask: int, active: bool = True) -> None:
        """Active ou désactive un drapeau transitoire de parcelle (SANCTUAIRE_SOUCHE, MATAMATA, etc.)."""
        idx = self._assert_active_parcel(r, p)
        assert 0 <= flag_mask <= 0xFF
        cur = self._buf[_Mem.TRANS_PARCEL_FLAGS + idx]
        self._buf[_Mem.TRANS_PARCEL_FLAGS + idx] = (
            (cur | flag_mask) if active else (cur & ~flag_mask)
        )

    def has_used_once_per_turn(self, lock_idx: int) -> bool:
        """Vérifie si le verrou 'une fois par tour' `lock_idx` (0..63) a déjà servi ce tour."""
        assert 0 <= lock_idx < 64
        byte_pos = _Mem.TRANS_ONCE_PER_TURN + (lock_idx >> 3)
        return bool(self._buf[byte_pos] & (1 << (lock_idx & 7)))

    def mark_used_once_per_turn(self, lock_idx: int) -> None:
        """Verrouille l'index `lock_idx` (0..63) pour le reste du tour."""
        assert 0 <= lock_idx < 64
        byte_pos = _Mem.TRANS_ONCE_PER_TURN + (lock_idx >> 3)
        self._buf[byte_pos] |= 1 << (lock_idx & 7)

    def has_slot_used_once_per_turn(self, slot_id: str) -> bool:
        """Vérifie si l'emplacement `slot_id` (ex: 'G3', 'R4', 'M1') a utilisé son quota 1/tour."""
        return self.has_used_once_per_turn(slot_id_to_once_index(slot_id))

    def mark_slot_used_once_per_turn(self, slot_id: str) -> None:
        """Marque l'emplacement `slot_id` comme ayant utilisé son effet limité à 1 fois par tour."""
        self.mark_used_once_per_turn(slot_id_to_once_index(slot_id))

    def has_gardien_opened_this_turn(self, case_1_6: int) -> bool:
        """Vrai si le Gardien de la case `1..6` s'est déjà ouvert au moins une fois ce tour."""
        assert 1 <= case_1_6 <= TRACK_LEN
        return bool(self._buf[_Mem.TRANS_GARDIEN_OPENED_MASK] & (1 << (case_1_6 - 1)))

    def mark_gardien_opened_this_turn(self, case_1_6: int) -> None:
        """Marque la case Gardien `1..6` comme ayant déjà été ouverte ce tour."""
        assert 1 <= case_1_6 <= TRACK_LEN
        self._buf[_Mem.TRANS_GARDIEN_OPENED_MASK] |= 1 << (case_1_6 - 1)

    def was_seat_deviated_by_bug_this_turn(self, seat: int) -> bool:
        """Vrai si la carte Machine du siège `seat` a déjà été déviée par un Bug en 3.2 ce tour."""
        assert 0 <= seat < MAX_N
        return bool(self._buf[_Mem.TRANS_BUG_DEVIATED_MASK] & (1 << seat))

    def mark_seat_deviated_by_bug_this_turn(self, seat: int) -> None:
        """Marque le siège `seat` comme ayant consommé son déclencheur 3.2 sur 6. Insecte (Bug)."""
        assert 0 <= seat < MAX_N
        self._buf[_Mem.TRANS_BUG_DEVIATED_MASK] |= 1 << seat

    def get_reve_advance_dest_rank(self, rank_0_5: int) -> int | None:
        """Retourne l'index `0..5` de la 1re case non-Rêve à gauche de `rank_0_5`, ou None si bloqué au bord."""
        assert 0 <= rank_0_5 < TRACK_LEN
        if rank_0_5 == 0:
            return None
        for j in range(rank_0_5 - 1, -1, -1):
            if not is_reve_code(self.get_tactique_at_rank(j)):
                return j
        return None

    def _migrate_reve_defenders(self, src_rank_0_5: int, dst_rank_0_5: int) -> None:
        """Déplace tous les Défenseurs (actifs + consommés) solidaires d'un Rêve de src_rank_0_5 vers dst_rank_0_5."""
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

    def shift_reve_block_left(self, rank_0_5: int) -> int | None:
        """Glisse le Rêve en `rank_0_5` d'1 rang à gauche en poussant tout bloc contigu et ses Défenseurs (INV-15).

        Retourne le nouvel index `rank_0_5 - 1` du Rêve poussé, ou None s'il est bloqué contre le rang 1.
        """
        assert 0 <= rank_0_5 < TRACK_LEN
        code = self.get_tactique_at_rank(rank_0_5)
        assert is_reve_code(code), "La tuile ciblée n'est pas un Rêve"
        dest = self.get_reve_advance_dest_rank(rank_0_5)
        if dest is None:
            return None
        # dest est non-Rêve (0 Défenseur Rêve dessus) ; dest+1..rank_0_5 forment le bloc contigu de Rêves
        for i in range(dest, rank_0_5):
            moved_code = self.get_tactique_at_rank(i + 1)
            self.set_tactique_at_rank(i, moved_code)
            self._migrate_reve_defenders(i + 1, i)
        # Le rang libéré retrouve sa Tactique fixe imprimée (rank_0_5 + 1)
        self.set_tactique_at_rank(rank_0_5, rank_0_5 + 1)
        return rank_0_5 - 1

    def move_reve_to_free_rank(self, src_rank_0_5: int, dst_rank_0_5: int) -> bool:
        """Glisse le Rêve de `src_rank_0_5` vers le rang libre (non-Rêve) `dst_rank_0_5` avec ses Défenseurs."""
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
        """Glisse le Rêve en `rank_0_5` vers `rank_0_5 - 1` UNIQUEMENT si ce rang est libre (non-Rêve)."""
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
        """Échange les tuiles Rêve présentes aux rangs `rank_a` et `rank_b` avec leurs Défenseurs solidaires."""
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
    # Accessoires 3 + 3 (H, M, O, E, R, I) & Enracinement volontaire v6.4
    # ------------------------------------------------------------------
    def get_croc_parcel(self) -> tuple[int, int] | None:
        """Retourne `(ray, p)` si le Croc Reptile est en forêt, ou None s'il est en réserve."""
        loc = self._buf[_Mem.CROC_LOC]
        if loc == 0:
            return None
        p_idx = loc - 1
        return p_idx // MAX_P, (p_idx % MAX_P) + 1

    def set_croc_parcel(self, ray: int, p: int) -> None:
        """Pose ou déplace le Croc Reptile sur la parcelle `(ray, p)` (peut cohabiter avec un Piège)."""
        idx = self._assert_active_parcel(ray, p)
        assert not self.is_route_forestiere(ray, p), "Croc interdit sur Route Forestière"
        self._buf[_Mem.CROC_LOC] = idx + 1

    def clear_croc(self) -> None:
        """Renvoie le Croc dans la réserve Reptile."""
        self._buf[_Mem.CROC_LOC] = 0

    def get_machine_cale(self, ray: int, m_type: int) -> int:
        """Retourne CALE_NONE (0) ou CALE_CAIMAN (1) sous la machine (exclusif G9 Le Caïman noir)."""
        return self._get_crumb(_Mem.MACHINE_CALE, self._machine_idx(ray, m_type))

    def set_machine_cale(self, ray: int, m_type: int, cale_type: int) -> None:
        """Pose (ou retire via CALE_NONE) la cale exclusive du Caïman noir (G9) sous une machine mobile."""
        assert cale_type in (CALE_NONE, CALE_CAIMAN, CALE_ECAILLE)
        self._set_crumb(_Mem.MACHINE_CALE, self._machine_idx(ray, m_type), cale_type)

    def clear_all_cales(self) -> None:
        """Retire la cale du Caïman noir de toutes les machines (lorsque G9 quitte la Piste des Gardiens)."""
        for r in range(self.cfg.n_players):
            for mt in (MACHINE_ABATTEUSE, MACHINE_BULLDOZER):
                if self.get_machine_cale(r, mt) != CALE_NONE:
                    self.set_machine_cale(r, mt, CALE_NONE)

    def find_machine_with_cale(self) -> tuple[int, int] | None:
        """Retourne `(ray, m_type)` de la machine portant la cale du Caïman noir, ou None."""
        for r in range(self.cfg.n_players):
            for mt in (MACHINE_ABATTEUSE, MACHINE_BULLDOZER):
                if self.get_machine_cale(r, mt) == CALE_CAIMAN:
                    return (r, mt)
        return None

    def has_machine_alteration(self, ray: int, m_type: int) -> bool:
        """Vrai si la machine porte un jeton d'Altération des Entités (max 1 par machine mobile)."""
        m_idx = self._machine_idx(ray, m_type)
        mask = self._buf[_Mem.MACHINE_ALTERATION_MASK] | (
            self._buf[_Mem.MACHINE_ALTERATION_MASK + 1] << 8
        )
        return bool(mask & (1 << m_idx))

    def set_machine_alteration(self, ray: int, m_type: int, active: bool) -> None:
        """Pose ou retire le jeton d'Altération des Entités sur la machine `(ray, m_type)`."""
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
        """Vrai si la machine (mobile ou Ratissage) est Étouffée (90°) pour ce tour (INV-08 / INV-12)."""
        m_idx = self._machine_idx(ray, m_type)
        mask = self._buf[_Mem.TRANS_MACHINE_ETOUFFEE_MASK] | (
            self._buf[_Mem.TRANS_MACHINE_ETOUFFEE_MASK + 1] << 8
        )
        return bool(mask & (1 << m_idx))

    def mark_machine_etouffee_this_turn(self, ray: int, m_type: int) -> None:
        """Marque la machine `(ray, m_type)` comme Étouffée (90°) pour le reste du tour."""
        m_idx = self._machine_idx(ray, m_type)
        mask = self._buf[_Mem.TRANS_MACHINE_ETOUFFEE_MASK] | (
            self._buf[_Mem.TRANS_MACHINE_ETOUFFEE_MASK + 1] << 8
        )
        mask |= 1 << m_idx
        self._buf[_Mem.TRANS_MACHINE_ETOUFFEE_MASK] = mask & 0xFF
        self._buf[_Mem.TRANS_MACHINE_ETOUFFEE_MASK + 1] = (mask >> 8) & 0xFF

    def is_machine_facedown_this_turn(self, ray: int, m_type: int) -> bool:
        """Vrai si le jeton Machine est retourné face cachée devant son rayon (0 dans m(r), R2)."""
        m_idx = self._machine_idx(ray, m_type)
        mask = self._buf[_Mem.TRANS_MACHINE_FACEDOWN_MASK] | (
            self._buf[_Mem.TRANS_MACHINE_FACEDOWN_MASK + 1] << 8
        )
        return bool(mask & (1 << m_idx))

    def mark_machine_facedown_this_turn(self, ray: int, m_type: int) -> None:
        """Retourne le jeton Machine face cachée devant son rayon pour le compte Furtivité 4.1 (R2)."""
        m_idx = self._machine_idx(ray, m_type)
        mask = self._buf[_Mem.TRANS_MACHINE_FACEDOWN_MASK] | (
            self._buf[_Mem.TRANS_MACHINE_FACEDOWN_MASK + 1] << 8
        )
        mask |= 1 << m_idx
        self._buf[_Mem.TRANS_MACHINE_FACEDOWN_MASK] = mask & 0xFF
        self._buf[_Mem.TRANS_MACHINE_FACEDOWN_MASK + 1] = (mask >> 8) & 0xFF

    def was_seat_altered_this_turn(self, seat: int) -> bool:
        """Vrai si la machine révélée par `seat` en 3.2 a été altérée (recul + Étouffement)."""
        assert 0 <= seat < MAX_N
        return bool(self._buf[_Mem.TRANS_ALTERED_SEATS_MASK] & (1 << seat))

    def mark_seat_altered_this_turn(self, seat: int) -> None:
        """Marque le siège `seat` comme ayant eu sa machine altérée en 3.2."""
        assert 0 <= seat < MAX_N
        self._buf[_Mem.TRANS_ALTERED_SEATS_MASK] |= 1 << seat

    def get_machine_passenger_insects(self, ray: int, m_type: int) -> int:
        """Nombre d'Insectes passagers (M1) actuellement embarqués sur cette machine."""
        return self._get_nibble(_Mem.MACHINE_PASSENGER_INS, self._machine_idx(ray, m_type))

    def set_machine_passenger_insects(self, ray: int, m_type: int, count: int) -> None:
        """Définit le nombre d'Insectes passagers (0..15) sur la machine (0 si I absent)."""
        assert 0 <= count <= 15
        if count > 0 and not self.cfg.has_insectes_peuple:
            return
        self._set_nibble(_Mem.MACHINE_PASSENGER_INS, self._machine_idx(ray, m_type), count)

    def get_duel_state(self) -> tuple[int, int, int]:
        """Retourne `(status, ray, p)` du jeton Duel Mammifère (`(DUEL_NONE, 0, 0)` si en réserve)."""
        raw = self._buf[_Mem.DUEL_STATE]
        st = (raw >> 5) & 0x03
        loc = raw & 0x1F
        if st == DUEL_NONE or loc == 0:
            return (DUEL_NONE, 0, 0)
        p_idx = loc - 1
        return (st, p_idx // MAX_P, (p_idx % MAX_P) + 1)

    def set_duel_defi(self, ray: int, p: int) -> None:
        """Pose ou déplace le jeton Duel face `DEFI` sur la parcelle `(ray, p)`."""
        idx = self._assert_active_parcel(ray, p)
        assert not self.is_route_forestiere(ray, p), "Duel interdit sur Route Forestière hors Bourbier"
        self._buf[_Mem.DUEL_STATE] = (DUEL_DEFI << 5) | (idx + 1)

    def set_duel_state_at(
        self, ray: int, p: int, face: int, *, allow_route: bool = False
    ) -> None:
        """Pose ou déplace le jeton Duel avec sa face (`DEFI` ou `TERRITOIRE_TENU`) sur `(ray, p)`."""
        idx = self._assert_active_parcel(ray, p)
        assert face in (DUEL_DEFI, DUEL_TERRITOIRE_TENU)
        if not allow_route:
            assert not self.is_route_forestiere(ray, p), "Duel interdit sur Route Forestière"
        self._buf[_Mem.DUEL_STATE] = (face << 5) | (idx + 1)

    def set_duel_bourbier(self, ray: int, p: int, face: int = DUEL_DEFI) -> None:
        """Pose le jeton Duel (en conservant sa face) sur une Route Forestière en Bourbier (G7 Le Tapir)."""
        idx = self._assert_active_parcel(ray, p)
        assert self.is_route_forestiere(ray, p), "Un Bourbier exige une Route Forestière"
        assert face in (DUEL_DEFI, DUEL_TERRITOIRE_TENU)
        self._buf[_Mem.DUEL_STATE] = (face << 5) | (idx + 1)

    def flip_duel_to_territoire_tenu(self) -> bool:
        """Bascule le Duel de `DEFI` vers `TERRITOIRE_TENU` en place. Retourne True si basculé."""
        raw = self._buf[_Mem.DUEL_STATE]
        st = (raw >> 5) & 0x03
        loc = raw & 0x1F
        if st == DUEL_DEFI and loc != 0:
            self._buf[_Mem.DUEL_STATE] = (DUEL_TERRITOIRE_TENU << 5) | loc
            return True
        return False

    def flip_duel_to_defi(self) -> bool:
        """Bascule le Duel de `TERRITOIRE_TENU` vers `DEFI` en place (G4 Second cri / G7 F2 Bourbier)."""
        raw = self._buf[_Mem.DUEL_STATE]
        st = (raw >> 5) & 0x03
        loc = raw & 0x1F
        if st == DUEL_TERRITOIRE_TENU and loc != 0:
            self._buf[_Mem.DUEL_STATE] = (DUEL_DEFI << 5) | loc
            return True
        return False

    def clear_duel(self) -> None:
        """Renvoie le jeton Duel dans la réserve Mammifère."""
        self._buf[_Mem.DUEL_STATE] = 0

    def is_duel_territoire_tenu_at(self, ray: int, p: int) -> bool:
        """Vrai si le jeton Duel est sur la parcelle non-Route `(ray, p)` face `TERRITOIRE_TENU`."""
        st, dr, dp = self.get_duel_state()
        return (
            st == DUEL_TERRITOIRE_TENU
            and dr == ray
            and dp == p
            and not self.is_route_forestiere(ray, p)
        )

    def get_bourbier_at(self, ray: int, p: int) -> tuple[str, int, int] | None:
        """Retourne `("DUEL", duel_face, 0)` ou `("CHAMAN", seat, def_idx)` si un Bourbier G7 occupe cette Route."""
        if not self.is_route_forestiere(ray, p):
            return None
        st, dr, dp = self.get_duel_state()
        if st in (DUEL_DEFI, DUEL_TERRITOIRE_TENU) and dr == ray and dp == p:
            return ("DUEL", st, 0)
        target_raw = _LOC_BOURBIER_BASE + self._parcel_idx(ray, p)
        for s in range(self.cfg.n_players):
            for d in (0, 1):
                if self.get_player_def_loc_raw(s, d) == target_raw:
                    return ("CHAMAN", s, d)
        return None

    def clear_all_bourbiers(self) -> None:
        """Nettoie tous les Bourbiers G7 lorsque Le Tapir quitte la Piste des Gardiens."""
        st, dr, dp = self.get_duel_state()
        if st != DUEL_NONE and self.is_route_forestiere(dr, dp):
            self.clear_duel()
        for s in range(self.cfg.n_players):
            for d in (0, 1):
                raw = self.get_player_def_loc_raw(s, d)
                if _LOC_BOURBIER_BASE <= raw < _LOC_SAISIE_HARPIE_BASE:
                    self.mark_defender_waiting(s, d)

    def get_humain_chaman_archetype(self, def_idx: int) -> int:
        """Retourne l'archétype Chamane (CHAMAN_NONE/TAMBOUR/CHANT) du pion `def_idx` (0 ou 1) de H."""
        assert def_idx in (0, 1)
        b = self._buf[_Mem.TRANS_HUMAIN_CHAMAN]
        return (b & 0x03) if def_idx == 0 else ((b >> 2) & 0x03)

    def set_humain_chaman_archetype(self, def_idx: int, archetype: int) -> None:
        """Enregistre l'archétype du pion `def_idx` de H et impose automatiquement l'autre au binôme."""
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

    def is_chant_on_reve_case(self, case_1_6: int) -> bool:
        """Vrai si le pion Chamane `CHANT` des Humains (H) défend (debout ou couché) le Rêve en `case_1_6`."""
        seat_h = self.cfg.seat_of_peuple("H")
        if seat_h is None or not self.cfg.accessories_enabled:
            return False
        act_raw = _LOC_REVE_ACTIVATION_BASE + (case_1_6 - 1)
        con_raw = _LOC_REVE_ACTIVATION_CONSUMED_BASE + (case_1_6 - 1)
        for d in (0, 1):
            if self.get_humain_chaman_archetype(d) == CHAMAN_CHANT:
                raw = self.get_player_def_loc_raw(seat_h, d)
                if raw == act_raw or raw == con_raw:
                    return True
        return False

    def is_tambour_on_reve_case(self, case_1_6: int) -> bool:
        """Vrai si le pion Chamane `TAMBOUR` des Humains (H) défend (debout ou couché) le Rêve en `case_1_6`."""
        seat_h = self.cfg.seat_of_peuple("H")
        if seat_h is None or not self.cfg.accessories_enabled:
            return False
        act_raw = _LOC_REVE_ACTIVATION_BASE + (case_1_6 - 1)
        con_raw = _LOC_REVE_ACTIVATION_CONSUMED_BASE + (case_1_6 - 1)
        for d in (0, 1):
            if self.get_humain_chaman_archetype(d) == CHAMAN_TAMBOUR:
                raw = self.get_player_def_loc_raw(seat_h, d)
                if raw == act_raw or raw == con_raw:
                    return True
        return False

    def get_humain_tambour_parcel(self) -> tuple[int, int] | None:
        """Retourne `(ray, p)` si le pion Chamane `TAMBOUR` de H est sur une parcelle forêt, sinon None."""
        seat_h = self.cfg.seat_of_peuple("H")
        if seat_h is None or not self.cfg.accessories_enabled:
            return None
        for d in (0, 1):
            if self.get_humain_chaman_archetype(d) == CHAMAN_TAMBOUR:
                kind, a, b, _ = self.decode_def_loc(self.get_player_def_loc_raw(seat_h, d))
                if kind == "FORET":
                    return (a, b)
        return None

    @property
    def oiseau_perchoir_card(self) -> int:
        """Code jeton (CARD_NONE ou 1..14) posé face cachée sur le Perchoir de Vigie de O."""
        return self._buf[_Mem.OISEAU_PERCHOIR_CARD]

    @oiseau_perchoir_card.setter
    def oiseau_perchoir_card(self, card_code: int) -> None:
        assert 0 <= card_code <= CARD_ECAILLE
        self._buf[_Mem.OISEAU_PERCHOIR_CARD] = card_code

    def is_oiseau_perchoir_revealed(self) -> bool:
        """Vrai si le jeton du Perchoir de Vigie a été révélé publiquement ce tour."""
        return bool(self._buf[_Mem.TRANS_ALTERED_SEATS_MASK] & 0x40)

    def reveal_oiseau_perchoir(self) -> None:
        """Révèle publiquement le jeton du Perchoir de Vigie pour le reste du tour."""
        self._buf[_Mem.TRANS_ALTERED_SEATS_MASK] |= 0x40

    def get_oiseau_chose_d2(self) -> bool:
        """Vrai si l'Oiseau (O) a librement choisi de retenir son 2e dé (`d2`) plutôt que `d1` (INV-07)."""
        return bool(self._buf[_Mem.TRANS_V6_4_FLAGS] & 0x01)

    def set_oiseau_chose_d2(self, chose_d2: bool) -> None:
        """Enregistre le choix secret de dé retenu de O (`False`=d1, `True`=d2 ; INV-07)."""
        if chose_d2:
            self._buf[_Mem.TRANS_V6_4_FLAGS] |= 0x01
        else:
            self._buf[_Mem.TRANS_V6_4_FLAGS] &= ~0x01

    def get_player_discarded_die(self, seat: int) -> int:
        """Retourne le dé écarté (1..6, ou 0 si aucun dé lancé) sous le paravent de `seat` (G12 / INV-07)."""
        _, d1, d2, _, _ = self.get_player_hand(seat)
        if d1 == 0 or d2 == 0:
            return 0
        if seat == self.cfg.seat_of_peuple("O") and self.cfg.accessories_enabled:
            return d1 if self.get_oiseau_chose_d2() else d2
        return max(d1, d2)

    def was_seat_ibijau_moved_f2(self, seat: int) -> bool:
        """Vrai si G12 Face 2 (L'Ibijau) a déplacé le dé de `seat` ce tour (glissement Rêve si Étouffée)."""
        assert 0 <= seat < MAX_N
        return bool(self._buf[_Mem.TRANS_V6_4_FLAGS] & (1 << (2 + seat)))

    def mark_seat_ibijau_moved_f2(self, seat: int) -> None:
        """Marque le siège `seat` comme déplacé par G12 Face 2 ce tour."""
        assert 0 <= seat < MAX_N
        self._buf[_Mem.TRANS_V6_4_FLAGS] |= 1 << (2 + seat)

    def get_oiseau_perchoir_signal(self) -> tuple[int, int, int, bool]:
        """Retourne `(face, kind, idx, locked)` du Perchoir de Vigie orientable (`face=0` si non posé)."""
        raw = self._buf[_Mem.TRANS_OISEAU_PERCHOIR]
        face = raw & 0x03
        if face == PERCHOIR_NONE:
            return (PERCHOIR_NONE, 0, 0, False)
        return (face, (raw >> 2) & 0x01, (raw >> 3) & 0x07, bool(raw & 0x40))

    def set_oiseau_perchoir_signal(
        self, face: int, kind: int, idx: int, *, locked: bool = False
    ) -> None:
        """Pose ou ajuste le Perchoir de Vigie (`face`: CHAUD/CALME, `kind`: RAY/RANK, `idx`: 0..5)."""
        assert face in (PERCHOIR_NONE, PERCHOIR_CHAUD, PERCHOIR_CALME)
        if face == PERCHOIR_NONE:
            self._buf[_Mem.TRANS_OISEAU_PERCHOIR] = 0
            return
        assert kind in (PERCHOIR_KIND_RAY, PERCHOIR_KIND_RANK)
        assert 0 <= idx < TRACK_LEN
        self._buf[_Mem.TRANS_OISEAU_PERCHOIR] = (
            face | (kind << 2) | (idx << 3) | (0x40 if locked else 0)
        )

    def lock_oiseau_perchoir_signal(self) -> None:
        """Fige le Perchoir de Vigie lorsque O retourne son 2e pion sur Définitif (INV-03 / INV-20)."""
        raw = self._buf[_Mem.TRANS_OISEAU_PERCHOIR]
        if (raw & 0x03) != PERCHOIR_NONE:
            self._buf[_Mem.TRANS_OISEAU_PERCHOIR] = raw | 0x40

    # Alias rétro-compatibles vers le Perchoir orientable unifié
    def get_oiseau_plume(self) -> tuple[int, int, int, bool]:
        return self.get_oiseau_perchoir_signal()

    def set_oiseau_plume(
        self, face: int, kind: int, idx: int, *, locked: bool = False
    ) -> None:
        self.set_oiseau_perchoir_signal(face, kind, idx, locked=locked)

    def lock_oiseau_plume(self) -> None:
        self.lock_oiseau_perchoir_signal()

    def is_slot_rooted(self, slot_idx: int) -> bool:
        """Vrai si l'emplacement de lisière `slot_idx` a été enraciné volontairement sur la Rive Sabotage."""
        assert 0 <= slot_idx < NUM_SYNERGY_SLOTS
        return self._buf[_Mem.ROOTED_TILES + slot_idx] != 0

    def is_tile_id_rooted(self, tile_id: str) -> bool:
        """Vrai si la tuile `tile_id` fait partie de la table et est actuellement enracinée."""
        slot_idx = self.find_lisiere_slot_by_tile_id(tile_id)
        if slot_idx is None:
            return False
        return self.is_slot_rooted(slot_idx)

    def is_slot_rooted_gue_marque(self, slot_idx: int) -> bool:
        """Vrai si la tuile enracinée `slot_idx` porte la marque 90° Gué marqué (R2 -> 2 Souches)."""
        assert 0 <= slot_idx < NUM_SYNERGY_SLOTS
        return bool(self._buf[_Mem.ROOTED_TILES + slot_idx] & 0x10)

    def get_slot_rooted_info(self, slot_idx: int) -> tuple[int, int, int, bool] | None:
        """Retourne `(ray, slot_on_rive 0|1, tier_souches 1|2, blocks_sommeil)` si enraciné, sinon None."""
        assert 0 <= slot_idx < NUM_SYNERGY_SLOTS
        b = self._buf[_Mem.ROOTED_TILES + slot_idx]
        if b == 0:
            return None
        ray = (b & 0x07) - 1
        slot_on_rive = 1 if (b & 0x08) else 0
        tier = 2 if (b & 0x20) else 1
        blocks_sommeil = bool(b & 0x40)
        return ray, slot_on_rive, tier, blocks_sommeil

    def root_tile_on_sabotage_bank(
        self,
        slot_idx: int,
        ray: int,
        *,
        tier_souches: int = 1,
        gue_marque: bool = False,
    ) -> None:
        """Enracine la tuile construite `slot_idx` sur une place libre de la Rive Sabotage de `ray` (INV-14 / INV-22)."""
        assert 0 <= slot_idx < 2 * self.cfg.n_players
        assert 0 <= ray < self.cfg.n_players
        assert tier_souches in (1, 2)
        assert not self.is_slot_rooted(slot_idx), "Tuile déjà enracinée"
        assert self.first_non_razed_from_border(ray) is not None, (
            "Enracinement interdit sur un rayon 100 % Routes Forestières"
        )
        sentinels = self.count_rooted_sentinels_on_ray(ray)
        assert sentinels < 2, "Rive Sabotage déjà pleine (2 tuiles enracinées)"
        tid = self.cfg.lisiere_slots[slot_idx]
        fam = SYNERGY_META[tid][0]
        blocks_sommeil = fam == FAMILLE_REVE and tid != "R1"
        eff_tier = 2 if gue_marque else tier_souches
        self._buf[_Mem.ROOTED_TILES + slot_idx] = (
            (ray + 1)
            | (0x08 if sentinels == 1 else 0)
            | (0x10 if gue_marque else 0)
            | (0x20 if eff_tier == 2 else 0)
            | (0x40 if blocks_sommeil else 0)
        )
        self.set_lisiere_tile_state(slot_idx, LISIERE_ROOTED, 0)

    def list_rooted_tiles(self) -> list[tuple[int, str, int, int, int]]:
        """Liste toutes les tuiles enracinées : `(slot_idx, tile_id, ray, slot_on_rive, tier_souches)`."""
        if self.cfg.mode < 2:
            return []
        out: list[tuple[int, str, int, int, int]] = []
        for idx in range(2 * self.cfg.n_players):
            b = self._buf[_Mem.ROOTED_TILES + idx]
            if b != 0:
                ray = (b & 0x07) - 1
                slot_on_rive = 1 if (b & 0x08) else 0
                tier = 2 if (b & 0x20) else 1
                out.append((idx, self.cfg.lisiere_slots[idx], ray, slot_on_rive, tier))
        return out

    def has_any_rooted_reve(self) -> bool:
        """Vrai si au moins un Rêve bloquant le Sommeil a été enraciné (tous Rêves sauf R1, INV-22)."""
        if self.cfg.mode < 2:
            return False
        for idx in range(2 * self.cfg.n_players):
            b = self._buf[_Mem.ROOTED_TILES + idx]
            if b != 0 and (b & 0x40):
                return True
        return False

    def was_machine_pushed_heart_this_turn(self, ray: int, m_type: int) -> bool:
        """Vrai si une création de Route en bordure a déjà poussé cette machine vers le cœur (INV-13)."""
        m_idx = self._machine_idx(ray, m_type)
        mask = self._buf[_Mem.TRANS_PUSHED_HEART_MASK] | (
            self._buf[_Mem.TRANS_PUSHED_HEART_MASK + 1] << 8
        )
        return bool(mask & (1 << m_idx))

    def mark_machine_pushed_heart_this_turn(self, ray: int, m_type: int) -> None:
        """Marque la machine comme déjà poussée d'1 parcelle vers le cœur sur création de Route en bordure."""
        m_idx = self._machine_idx(ray, m_type)
        mask = self._buf[_Mem.TRANS_PUSHED_HEART_MASK] | (
            self._buf[_Mem.TRANS_PUSHED_HEART_MASK + 1] << 8
        )
        mask |= 1 << m_idx
        self._buf[_Mem.TRANS_PUSHED_HEART_MASK] = mask & 0xFF
        self._buf[_Mem.TRANS_PUSHED_HEART_MASK + 1] = (mask >> 8) & 0xFF

    def reset_transient_modifiers(self) -> None:
        """Remet intégralement à zéro la plage dédiée de modificateurs transitoires en 6.2."""
        self._buf[_Mem.TRANSIENT_START : _Mem.TRANSIENT_END] = _ZERO_TRANSIENT_BYTES

    def cleanup_end_of_turn_6_2(self) -> None:
        """Ménage rapide de fin de tour 6.2 par tranches mémoire contiguës + descente Insectes passagers (INV-21)."""
        buf = self._buf
        # Descente sur place au ménage de tout Insecte passager non dépensé (M1 / INV-21)
        for r in range(self.cfg.n_players):
            for mt in (MACHINE_ABATTEUSE, MACHINE_BULLDOZER):
                p_ins = self.get_machine_passenger_insects(r, mt)
                if p_ins > 0:
                    self.set_machine_passenger_insects(r, mt, 0)
                    if self.cfg.has_insectes_peuple:
                        pos, st, _ = self.get_machine_pos_status(r, mt)
                        if (
                            st != MACHINE_STATUS_RETIRED
                            and pos >= 1
                            and not self.is_route_forestiere(r, pos)
                        ):
                            cur_i = self.get_parcel_insectes(r, pos)
                            self.set_parcel_insectes(r, pos, min(255, cur_i + p_ins))
        buf[_Mem.TRIGGERS_LIT] = 0
        for m_off in range(NUM_NIDS):
            buf[_Mem.NIDS_STATE + m_off] &= 0x7F  # Effacer bit activé ce tour
        buf[_Mem.FORET_DEFENSEURS : _Mem.FORET_DEFENSEURS + 15] = _ZERO_15_BYTES
        buf[_Mem.FURTIVITE_SLOTS : _Mem.FURTIVITE_SLOTS + MAX_N] = _ZERO_6_BYTES
        buf[_Mem.PLAYER_DEF_LOC : _Mem.PLAYER_DEF_LOC + MAX_N * 2] = _ZERO_12_BYTES
        buf[_Mem.PLAYER_DEF2_DEF_MASK] = 0
        buf[_Mem.PLAYER_HANDS : _Mem.PLAYER_HANDS + MAX_N * 2] = _ZERO_12_BYTES
        if self.cfg.mode >= 2:
            for b_off in range(NUM_SYNERGY_SLOTS // 2):
                buf[_Mem.LISIERE_TILES + b_off] &= 0x33  # Conserver statuts (bits 0..1 et 4..5), RAZ constructeurs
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
        # Le jeton du Perchoir de O reste STRICTEMENT FACE CACHÉE pour autrui sauf révélation explicite
        if (
            seat_o is not None
            and seat_id != seat_o
            and not self.is_oiseau_perchoir_revealed()
            and masked[_Mem.OISEAU_PERCHOIR_CARD] != CARD_NONE
        ):
            masked[_Mem.OISEAU_PERCHOIR_CARD] = _MASKED_HAS_CARD_SENTINEL
        # Purge stricte des mains et dés adverses tant que les paravents sont fermés
        if not (masked[_Mem.FLAGS] & _FLAG_PARAVENTS_OUVERTS):
            for s in range(MAX_N):
                if s == seat_id:
                    continue
                hp = _Mem.PLAYER_HANDS + s * 2
                has_c = (masked[hp] & 0x0F) != CARD_NONE and s < n
                masked[hp] = _MASKED_HAS_CARD_SENTINEL if has_c else 0
                masked[hp + 1] = 0
            if seat_o is not None and seat_id != seat_o:
                masked[_Mem.TRANS_V6_4_FLAGS] &= ~0x01
        return PlayerObservation(seat_id, self.cfg, bytes(masked))
