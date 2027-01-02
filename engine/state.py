"""État v1.0-rc1 S1, horloge des tactiques, clause_counters, invariants et PlayerObservation étanche."""

from __future__ import annotations

import hashlib
from collections.abc import Sequence
from dataclasses import dataclass, field
from dataclasses import replace as dataclass_replace
from functools import lru_cache
from types import MappingProxyType
from typing import Any, Literal, NamedTuple, TypedDict

from engine.assises import (
    DIFFICULTIES,
    PEUPLE_ENTITES,
    PEUPLE_HUMAINS,
    PEUPLE_INSECTES,
    PEUPLE_MAMMIFERES,
    PEUPLE_REPTILES,
    UNIVERSAL_RANK,
    active_tiles_for_circle,
    normalize_peuple,
)
from engine.catalog import (
    ALL_TILE_IDS,
    CATALOG_30_TILES,
    FAMILLE_GARDIEN,
    FAMILLE_NID,
    FAMILLE_REVE,
    FRONTIER_TILES,
)
from engine.rng import (
    BOTO_BAG_PIECE,
    CANONICAL_21_BAG_PIECES,
    JAGUAR_BAG_PIECE,
    MACHINE_ABATTEUSE,
    MACHINE_BULLDOZER,
    PATRON_PIECE,
    PIECE_KIND_MACHINE,
    PIECE_KIND_MINI_TUILE,
    BagPiece,
    infiltre_piece,
    machine_piece,
)

TRACK_LEN: int = 6
DEFAULT_CHIFFRES_GRAVES: tuple[int, int, int, int, int] = (1, 1, 2, 3, 4)

PARADE_COUCHE_MODES: tuple[str, ...] = ("aucun", "super", "toute")
PROFILS_PISTE: dict[str, tuple[int, int, int, int, int]] = {
    "1-1-2-3-4": (1, 1, 2, 3, 4),
    "1-2-2-3-3": (1, 2, 2, 3, 3),
    "2-2-2-2-3": (2, 2, 2, 2, 3),
    "1-1-3-3-3": (1, 1, 3, 3, 3),
}

RulesetProfile = Literal["v1_0_rc", "v1_0_candidat"]
RULESET_PROFILE_RC: RulesetProfile = "v1_0_rc"
RULESET_PROFILE_CANDIDAT: RulesetProfile = "v1_0_candidat"
RULESET_PROFILES: tuple[RulesetProfile, ...] = (
    RULESET_PROFILE_RC,
    RULESET_PROFILE_CANDIDAT,
)

DIFFICULTY_POSITIONS: MappingProxyType[str, tuple[int, int]] = MappingProxyType(
    {
        "NORMAL": (1, 2),
        "DIFFICILE": (2, 3),
    }
)

TAC_AU_LOIN: str = "AU_LOIN"
TAC_DEVANT: str = "DEVANT"
TAC_SUR_PLACE: str = "SUR_PLACE"

STATUS_A_CONSTRUIRE: str = "A_CONSTRUIRE"
STATUS_ACTIF: str = "ACTIF"
STATUS_EN_REPOUSSE: str = "EN_REPOUSSE"

OUTCOME_TRIOMPHE_EVEIL: str = "TRIOMPHE_EVEIL"
OUTCOME_TRIOMPHE_SOMMEIL: str = "TRIOMPHE_SOMMEIL"
OUTCOME_TRIOMPHE_DOUBLE: str = "TRIOMPHE_DOUBLE"
OUTCOME_DECOMPTE_FINAL: str = "DECOMPTE_FINAL"

TRIOMPHE_OUTCOMES: frozenset[str] = frozenset(
    (OUTCOME_TRIOMPHE_EVEIL, OUTCOME_TRIOMPHE_SOMMEIL, OUTCOME_TRIOMPHE_DOUBLE)
)

CLAUSE_KEYS: tuple[str, ...] = (
    "repli_abatteuse",
    "repli_main_rayon_rase",
    "tambour_evince_simultane",
    "abstention_forcee_vague1",
    "jeton_rayon_rase_remis_sac",
    "toucan_etouffement",
    "matamata_demontee_derniere_parcelle",
    "nid_demonte_vidage",
    "nid_non_posable_faute_parcelle",
    "piste_reves_pleine_repousse_directe",
    "glissement_repositionnement_machine",
    "rayon_rase",
    "coupe_rase_coeur",
    "coupe_rase_patron",
    "ruche_protection_souches_percee_zero",
    "alteration_prioritaire_sur_piege",
    "piege_declenche",
    "machine_retiree_avec_anneau",
    "chamane_glissement_cascade",
    "bivouac_deplacement_auto",
    "bivouac_bloque_autre_nid",
    "eclosion_recyclage_chaine",
    "patron_pioche_repioche",
    "infiltre_retour_public",
    "tisseur_visibilite_active",
    "siffleur_transfert_tambour_seul",
    "cheffe_construction_forcee",
    "anaconda_capture",
    "anaconda_liberation_enracinement",
    "triomphe_tour_7",
)


@dataclass(frozen=True, slots=True)
class TacticFace:
    name: str
    avance: int
    mod_seuil: int


# Horloge de La Piste des Tactiques (§1.5)
PISTE_TACTIQUES_HORLOGE: MappingProxyType[int, tuple[TacticFace, TacticFace]] = (
    MappingProxyType(
        {
            1: (TacticFace(TAC_AU_LOIN, 2, -1), TacticFace(TAC_SUR_PLACE, 0, 1)),
            2: (TacticFace(TAC_AU_LOIN, 2, -1), TacticFace(TAC_SUR_PLACE, 0, 1)),
            3: (TacticFace(TAC_DEVANT, 1, 0), TacticFace(TAC_SUR_PLACE, 0, 1)),
            4: (TacticFace(TAC_DEVANT, 1, 0), TacticFace(TAC_SUR_PLACE, 0, 1)),
            5: (TacticFace(TAC_SUR_PLACE, 0, 1), TacticFace(TAC_DEVANT, 1, 0)),
            6: (TacticFace(TAC_SUR_PLACE, 0, 1), TacticFace(TAC_DEVANT, 1, 0)),
        }
    )
)


DEFAULT_PISTE_TACTIQUES: tuple[tuple[str, str], ...] = tuple(
    (PISTE_TACTIQUES_HORLOGE[c][0].name, PISTE_TACTIQUES_HORLOGE[c][1].name)
    for c in range(1, TRACK_LEN + 1)
)
HORLOGE_H0: tuple[tuple[str, str], ...] = DEFAULT_PISTE_TACTIQUES
HORLOGE_H1_ALTERNEE: tuple[tuple[str, str], ...] = (
    (TAC_DEVANT, TAC_SUR_PLACE),
    (TAC_AU_LOIN, TAC_SUR_PLACE),
    (TAC_SUR_PLACE, TAC_DEVANT),
    (TAC_DEVANT, TAC_SUR_PLACE),
    (TAC_AU_LOIN, TAC_SUR_PLACE),
    (TAC_SUR_PLACE, TAC_DEVANT),
)
HORLOGE_H2_EQUILIBREE_222: tuple[tuple[str, str], ...] = (
    (TAC_SUR_PLACE, TAC_DEVANT),
    (TAC_DEVANT, TAC_SUR_PLACE),
    (TAC_AU_LOIN, TAC_DEVANT),
    (TAC_SUR_PLACE, TAC_AU_LOIN),
    (TAC_DEVANT, TAC_AU_LOIN),
    (TAC_AU_LOIN, TAC_SUR_PLACE),
)
HORLOGES_PISTE_TACTIQUES: MappingProxyType[str, tuple[tuple[str, str], ...]] = (
    MappingProxyType(
        {
            "H0": HORLOGE_H0,
            "H1_ALTERNEE": HORLOGE_H1_ALTERNEE,
            "H2_EQUILIBREE_222": HORLOGE_H2_EQUILIBREE_222,
        }
    )
)
DEFAULT_TACTIQUES_PARAMS: tuple[tuple[str, int, int], ...] = (
    (TAC_AU_LOIN, 2, -1),
    (TAC_DEVANT, 1, 0),
    (TAC_SUR_PLACE, 0, 1),
)
# Symboles de Repousse par tuile En Repousse : (Gardien, Rêve, Nid)
DEFAULT_REPOUSSE_SYMBOLS: tuple[int, int, int] = (1, 1, 2)



def _grille_entiers(brut: Any, longueur: int, mini: int, nom: str) -> tuple[int, ...]:
    """Normalise une grille d'entiers donnée en liste ou en tuple (réglages du mini-plateau)."""
    if isinstance(brut, (str, bytes)) or not isinstance(brut, (list, tuple)):
        raise TypeError(f"{nom} invalide : {brut!r} (attendu {longueur} entiers >= {mini})")
    if len(brut) != longueur or any(not isinstance(x, int) or isinstance(x, bool) or x < mini for x in brut):
        raise ValueError(f"{nom} invalide : {brut!r} (attendu {longueur} entiers >= {mini})")
    return tuple(int(x) for x in brut)


# Présages à l'essai : neuf portent le nom de leur Carte jumelle, deux sont réservés aux tables sans Jumelle
PRESAGE_ALLIANCE: str = "ALLIANCE"
PRESAGE_PATRON: str = "PATRON"
PRESAGES_ESSAI_EVEIL: tuple[str, ...] = ("#01", "#03", "#05", "#13", "#14", "#15", PRESAGE_ALLIANCE)
PRESAGES_ESSAI_SOMMEIL: tuple[str, ...] = ("#19", "#20", "#29", PRESAGE_PATRON)
PRESAGES_ESSAI: tuple[str, ...] = PRESAGES_ESSAI_EVEIL + PRESAGES_ESSAI_SOMMEIL
CARTES_REMODELEES: tuple[str, ...] = ("#02", "#04", "#07", "#10", "#11", "#14", "#15", "#19", "#20", "#22", "#29")


def _liste_connue(brut: Any, permis: tuple[str, ...], tout: str | None, nom: str) -> tuple[str, ...]:
    """Normalise une liste de noms, dans l'ordre de `permis` ; `tout` les prend tous."""
    if brut is None:
        return ()
    if tout is not None and brut == tout:
        return permis
    if isinstance(brut, str) or not isinstance(brut, (list, tuple, set, frozenset)):
        raise TypeError(f"{nom} invalide : {brut!r} (attendu une liste prise dans {permis})")
    inconnus = [x for x in brut if x not in permis]
    if inconnus:
        raise ValueError(f"{nom} : noms inconnus {inconnus} (attendu dans {permis})")
    return tuple(x for x in permis if x in brut)


@dataclass(frozen=True, slots=True)
class GameConfig:
    """Configuration immuable d'une partie v1.0-rc1 S1/S2."""

    peuples: tuple[str, ...]
    difficulty: str = "NORMAL"
    chiffres_graves: tuple[int, ...] = DEFAULT_CHIFFRES_GRAVES
    start_bulldozer_override: int | None = None
    start_abatteuse_override: int | None = None
    track_clauses: bool = True
    record_log: bool = False
    neutralized_tiles: frozenset[str] = frozenset()
    hidden_neutralized_tiles: frozenset[str] = frozenset()
    neutralize_nid_ponte: bool = True
    continue_after_triomphe: bool = False
    no_defenders_mode: bool = False
    open_paravents_bound: bool = False
    track_metrics: bool = True
    wave2_confirm_pass: bool = True
    forbid_infiltrer: bool = False
    undifferentiated_machines_probe: bool = False
    disable_triomphe: bool = False
    build_wave2_only: bool = True
    build_end_of_turn: bool = True
    auto_order_same_player: bool = True
    # Sondes P3 uniquement. Les règles de référence restent inchangées.
    preplan_wave2: bool = False
    early_oiseaux_die: bool = False
    # Curseurs de variantes (labo de mesure) : les valeurs par défaut sont le jeu v1.0-rc5
    piste_tactiques: tuple[tuple[str, str], ...] = DEFAULT_PISTE_TACTIQUES
    tactiques_params: tuple[tuple[str, int, int], ...] = DEFAULT_TACTIQUES_PARAMS
    repousse_symbols: tuple[int, int, int] = DEFAULT_REPOUSSE_SYMBOLS
    dotation_pieges_poses: int = 1
    dotation_anneaux_poses: int = 1
    dotation_insectes_poses: int = 1
    # « La Clairière aux Racines », adoptée par l'auteur le 24 déc. 2026 (le jeu v1.0-rc5 : `JEU_RC5`)
    clairiere: bool = True
    # Témoin : nombre de cases Tactique sombres exigé pour veiller et pour le Bilan (0 = dès le Tour 1)
    clairiere_cases_sombres_min: int = 0
    # Témoin : marge de l'Éveil comptée en pions Veilleurs, et non en Gardiens et Nids Enracinés
    eveil_marge_veilleurs: bool = False
    # Nouveaux pouvoirs de deux tuiles, adoptés avec la Clairière
    tapir_clairiere: bool = True
    termitiere_clairiere: bool = True
    # Socle Dossier 2ter simplifié (adopté par défaut : zone d'Oubli fixe 1..5)
    gardiens_vague1: bool = True
    tambour_appel: bool = True
    oubli_case_entiere: bool = True
    oubli_zone_fixe: int | None = None
    oubli_zone_modulee: bool = False
    cheffe_chantier_entame: bool = False
    # Socle Volet 3A (adopté par défaut : maintien après tout Combat sur 1-1-2-3-4 ; options d'essai conservées)
    parade_maintien: bool = True
    parade_couche: str = "aucun"
    profil_piste: str = "1-1-2-3-4"
    # Socle Volet 3B (profil 6 noyau_ins2 adopté par défaut ; options écartées conservées éteintes)
    parade_super_recul: bool = False
    caiman_recul: bool = True
    atele_coeur: bool = True
    toucan_frein: bool = True
    permutation_16_19: bool = True
    guepier_sur_place: bool = True
    ibijau_double_glisse: bool = False
    insectes_depart_2: bool = True
    # Socle Dossier 4 — Volet 4A (pré-choix direct du dé des Oiseaux dès la 2e vague)
    oiseaux_prechoix_vague2: bool = True
    # Profil de règles explicite (v1_0_rc par défaut sur la Mission 1)
    ruleset_profile: RulesetProfile = RULESET_PROFILE_RC
    # Paramètres des cartes centrales « Fin alternative » (v1_0_candidat)
    central_card_override: str | None = "AUTO"
    central_track_overrides: tuple[tuple[str, tuple[int, int, int, int]], ...] = ()
    # Leviers matériels optionnels Marche 3 (défauts None/False = jeu actuel strictement inchangé)
    parcelle_init_bulldozer: int | None = None
    parcelle_init_abatteuse: int | None = None
    parcelle_init_piege_reptiles: int | None = None
    parcelles_init_insectes: tuple[int, ...] | None = None
    sans_arret_presage: bool = False
    presage_seuils_override: Any = None
    # Remaniement du candidat (décisions d'auteur du 31 déc. 2026 ; défauts = candidat scellé strictement inchangé)
    tenir_coute_que_coute: bool = True
    deux_presages: bool = False
    eveil_seuil_palets: Any = None  # [3J, 4J, 5J, 6J] : palets retirés exigés pour un Éveil ; None = règle éteinte
    coups_d_eclat: bool = True
    harpie_une_proie: bool = False
    piege_sur_demande: bool = False
    # Essai du 1er janvier 2027 : un Rêve n'Oublie que s'il est servi par deux Peuples différents
    oubli_deux_peuples: bool = False
    # Second remaniement (31 déc. 2026) : la protection du Gardien, éteinte par défaut
    protection_gardien: bool = False  # emplacement de protection sur chaque Gardien bâti ; le protégé compte double
    eveil_compte: str = "PARADES"  # PARADES (chaque Parade) | PROTEGES (chaque protégé d'une Parade réussie)
    eveil_insectes: bool = False  # avec PROTEGES : chaque Insecte d'une Parade réussie vaut aussi un cran
    jumelle_cran: bool = True  # à False, une Jumelle Enracinée n'offre plus le dernier cran d'un Présage
    # Variante de la protection : le marqueur rentre en main au Ménage et se garde jusqu'à une Parade réussie
    marqueur_jusqu_a_parade: bool = False
    # Mini-plateau des fins anticipées (règle à l'essai du 1er janv. 2027 ; tout est éteint par défaut)
    jeton_special: bool = False  # variante de la protection : Défenseur en consigne, jeton qui vaut 2 en forêt
    jeton_reserve: str = "GARDIEN"  # GARDIEN (chaque Carte Gardien apporte ses jetons) | PEUPLE (variante)
    jetons_par_gardien: int = 2  # jetons spéciaux posés sur chaque Carte Gardien, pour toute la partie
    jetons_par_peuple: int = 2  # variante PEUPLE : réserve de jetons de chaque Peuple, pour toute la partie
    jeton_usage_unique: bool = False  # variante : tout jeton engagé quitte le jeu, même sans Parade
    pions_oubli: Any = None  # [case 1, .., case 6] : pions Oubli posés sur la piste ; None = règle éteinte
    mini_plateau: bool = False  # zones A et B, zone Éveil et zone Sommeil ; remplace les Présages
    zone_a: Any = None  # [3J, 4J, 5J, 6J] ; None = (3, 4, 5, 6) quand le mini-plateau est en jeu
    # Essai du 2 janv. 2027 : limite propre à chaque tour, [Tour 1, .., Tour 6], la même à toutes les tables ;
    # remplace `zone_a` ; None = la même limite toute la partie (le Tour 7 garde celle du Tour 6)
    zone_a_par_tour: Any = None
    # Jauges (essai du 2 janv. 2027) : maximum de palets perdus, [Tour 1, .., Tour 6]. Chaque palet perdu en moins
    # met un marqueur sur chaque jauge de fin ouverte (`zone_eveil`, `zone_sommeil`) ; plus de zone B. None = règle éteinte
    jauge_max: Any = None
    poids_jeton: int = 1  # avec les jauges : marqueurs posés par un jeton spécial qui pare
    poids_pion: int = 1  # avec les jauges : marqueurs posés par un pion Oubli pris
    zone_b: Any = None  # None = (5, 5, 5, 5)
    zone_eveil: Any = None  # None = (2, 2, 2, 2) ; 0 = fin fermée
    zone_sommeil: Any = None  # None = (5, 5, 5, 5) ; 0 = fin fermée
    # Présages et Cartes remodelées (règle à l'essai du 2 janv. 2027 ; tout est éteint par défaut, `engine/essai.py`)
    presages_ouvrent: bool = False  # un Présage de chaque sorte est tiré et ouvre sa fin ; les autres restent fermées
    presages_effets: Any = ()  # Présages dont l'effet joue : "TOUS" ou une liste (`PRESAGES_ESSAI`)
    presages_imposes: Any = ()  # Présages pris d'office quand ils sont possibles à cette table (le tirage sinon)
    epargner_pion: bool = False  # un Rêve servi peut épargner son pion Oubli : son Protecteur l'annonce à l'Ouverture
    # Instrument de mesure, jamais une règle : Gardiens posés déjà Actifs au départ, pour mesurer leur texte
    gardiens_deja_batis: Any = ()
    cartes_remodelees: Any = ()  # Cartes jouées avec leur nouveau texte : "TOUTES" ou une liste (`CARTES_REMODELEES`)

    _tactic_faces: tuple[tuple[TacticFace, TacticFace], ...] = field(
        init=False, repr=False, compare=False
    )
    _active_tiles: tuple[str, ...] = field(init=False, repr=False, compare=False)
    _active_tiles_set: frozenset[str] = field(init=False, repr=False, compare=False)
    _universal_seats: tuple[int, ...] = field(init=False, repr=False, compare=False)
    _seat_by_key: dict[str, int] = field(init=False, repr=False, compare=False)
    _own_frontier_tiles: tuple[tuple[str, ...], ...] = field(
        init=False, repr=False, compare=False
    )
    _tile_frontier_seats: dict[str, tuple[int, int]] = field(
        init=False, repr=False, compare=False
    )
    _ray_machine_piece_ids: tuple[tuple[int, int], ...] = field(
        init=False, repr=False, compare=False
    )
    _infiltre_piece_ids: tuple[int, ...] = field(init=False, repr=False, compare=False)
    _expected_duel: int = field(init=False, repr=False, compare=False)
    _expected_piege: int = field(init=False, repr=False, compare=False)
    _expected_tambour: int = field(init=False, repr=False, compare=False)
    _expected_anneaux: int = field(init=False, repr=False, compare=False)
    _expected_insectes: int = field(init=False, repr=False, compare=False)
    _palets_per_ray: int = field(init=False, repr=False, compare=False)
    _total_initial_palets: int = field(init=False, repr=False, compare=False)

    def __post_init__(self) -> None:
        if self.preplan_wave2 and self.wave2_confirm_pass:
            raise ValueError("La préparation aveugle exclut la confirmation informée")
        norm = tuple(normalize_peuple(p) for p in self.peuples)
        if not (3 <= len(norm) <= 6) or len(set(norm)) != len(norm):
            raise ValueError(
                f"Attendu 3 à 6 Peuples distincts, reçu {self.peuples!r}"
            )
        if not self.clairiere and (
            self.clairiere_cases_sombres_min
            or self.eveil_marge_veilleurs
            or self.tapir_clairiere
            or self.termitiere_clairiere
        ):
            raise ValueError("Ces options complètent la règle de la Clairière : clairiere=true d'abord")
        if not (0 <= self.clairiere_cases_sombres_min <= 5):
            raise ValueError(
                f"clairiere_cases_sombres_min invalide : {self.clairiere_cases_sombres_min!r}"
            )
        if self.oubli_zone_fixe is not None:
            if not bool(self.oubli_case_entiere):
                raise ValueError("oubli_zone_fixe exige oubli_case_entiere=true")
            if (
                not isinstance(self.oubli_zone_fixe, int)
                or isinstance(self.oubli_zone_fixe, bool)
                or not (1 <= self.oubli_zone_fixe <= TRACK_LEN)
            ):
                raise ValueError(
                    f"oubli_zone_fixe invalide : {self.oubli_zone_fixe!r} (attendu 1..{TRACK_LEN})"
                )
        if self.parade_couche not in PARADE_COUCHE_MODES:
            raise ValueError(
                f"parade_couche invalide : {self.parade_couche!r} (autorisés : {PARADE_COUCHE_MODES})"
            )
        if self.profil_piste not in PROFILS_PISTE:
            raise ValueError(
                f"profil_piste invalide : {self.profil_piste!r} (autorisés : {tuple(PROFILS_PISTE)})"
            )
        if self.ruleset_profile not in RULESET_PROFILES:
            raise ValueError(
                f"ruleset_profile invalide : {self.ruleset_profile!r} (autorisés : {RULESET_PROFILES})"
            )
        if self.difficulty not in DIFFICULTIES:
            raise ValueError(
                f"Difficulté invalide ({self.difficulty!r}) ; autorisées : {DIFFICULTIES}"
            )
        if len(self.chiffres_graves) != 5 or any(c < 1 for c in self.chiffres_graves):
            raise ValueError(f"chiffres_graves invalide : {self.chiffres_graves!r}")
        if isinstance(self.neutralized_tiles, (str, bytes)):
            raise TypeError(
                f"neutralized_tiles doit être une collection d'IDs, reçu {self.neutralized_tiles!r}"
            )
        neut = frozenset(str(x) for x in self.neutralized_tiles)
        valid_ids = frozenset(ALL_TILE_IDS)
        unknown_neut = neut - valid_ids
        if unknown_neut:
            raise ValueError(
                f"Identifiants de tuiles inconnus dans neutralized_tiles : {sorted(unknown_neut)}"
            )
        if isinstance(self.hidden_neutralized_tiles, (str, bytes)):
            raise TypeError(
                f"hidden_neutralized_tiles doit être une collection d'IDs, reçu {self.hidden_neutralized_tiles!r}"
            )
        h_neut = frozenset(str(x) for x in self.hidden_neutralized_tiles)
        unknown_h_neut = h_neut - valid_ids
        if unknown_h_neut:
            raise ValueError(
                f"Identifiants de tuiles inconnus dans hidden_neutralized_tiles : {sorted(unknown_h_neut)}"
            )
        piste = tuple((str(a), str(b)) for a, b in self.piste_tactiques)
        params = tuple((str(nm), int(av), int(md)) for nm, av, md in self.tactiques_params)
        by_name = {nm: TacticFace(nm, av, md) for nm, av, md in params}
        if set(by_name) != {TAC_AU_LOIN, TAC_DEVANT, TAC_SUR_PLACE} or len(params) != 3:
            raise ValueError(f"tactiques_params invalide : {self.tactiques_params!r}")
        if any(not (0 <= f.avance <= 4) for f in by_name.values()):
            raise ValueError(f"Avance de tactique hors 0..4 : {self.tactiques_params!r}")
        if len(piste) != TRACK_LEN or any(
            a not in by_name or b not in by_name for a, b in piste
        ):
            raise ValueError(f"piste_tactiques invalide : {self.piste_tactiques!r}")
        if piste == DEFAULT_PISTE_TACTIQUES and params == DEFAULT_TACTIQUES_PARAMS:
            faces = tuple(PISTE_TACTIQUES_HORLOGE[c] for c in range(1, TRACK_LEN + 1))
        else:
            faces = tuple((by_name[a], by_name[b]) for a, b in piste)
        rep_sym = tuple(int(x) for x in self.repousse_symbols)
        if len(rep_sym) != 3 or any(x < 0 for x in rep_sym):
            raise ValueError(f"repousse_symbols invalide : {self.repousse_symbols!r}")
        if not (
            0 <= self.dotation_pieges_poses <= 2
            and 0 <= self.dotation_anneaux_poses <= 3
            and 0 <= self.dotation_insectes_poses <= 5
        ):
            raise ValueError(
                "Dotation de départ hors bornes (Pièges 0..2, anneaux 0..3, Insectes 0..5)"
            )
        if self.ruleset_profile == RULESET_PROFILE_CANDIDAT and self.difficulty == "NORMAL":
            sb_def, sa_def = (2, 2)
        else:
            sb_def, sa_def = DIFFICULTY_POSITIONS[self.difficulty]
        if self.parcelle_init_bulldozer is not None:
            if (
                not isinstance(self.parcelle_init_bulldozer, int)
                or isinstance(self.parcelle_init_bulldozer, bool)
                or not (1 <= self.parcelle_init_bulldozer <= 3)
            ):
                raise ValueError(
                    f"parcelle_init_bulldozer invalide : {self.parcelle_init_bulldozer!r} (attendu 1..3)"
                )
            sb = self.parcelle_init_bulldozer
        else:
            sb = (
                sb_def
                if self.start_bulldozer_override is None
                else self.start_bulldozer_override
            )
        if self.parcelle_init_abatteuse is not None:
            if (
                not isinstance(self.parcelle_init_abatteuse, int)
                or isinstance(self.parcelle_init_abatteuse, bool)
                or not (1 <= self.parcelle_init_abatteuse <= 3)
            ):
                raise ValueError(
                    f"parcelle_init_abatteuse invalide : {self.parcelle_init_abatteuse!r} (attendu 1..3)"
                )
            sa = self.parcelle_init_abatteuse
        else:
            sa = (
                sa_def
                if self.start_abatteuse_override is None
                else self.start_abatteuse_override
            )
        if not (1 <= sb <= 5 and 1 <= sa <= 5):
            raise ValueError(f"Positions initiales hors 1..5 : ({sb}, {sa})")
        if self.parcelle_init_piege_reptiles is not None and (
            not isinstance(self.parcelle_init_piege_reptiles, int)
            or isinstance(self.parcelle_init_piege_reptiles, bool)
            or not (1 <= self.parcelle_init_piege_reptiles <= 5)
        ):
            raise ValueError(
                f"parcelle_init_piege_reptiles invalide : {self.parcelle_init_piege_reptiles!r} (attendu 1..5)"
            )
        pii_norm: tuple[int, ...] | None = None
        if self.parcelles_init_insectes is not None:
            if isinstance(self.parcelles_init_insectes, (str, bytes)) or not isinstance(
                self.parcelles_init_insectes, (tuple, list)
            ):
                raise ValueError(
                    f"parcelles_init_insectes invalide : {self.parcelles_init_insectes!r}"
                )
            raw_pii: list[int] = []
            for x in self.parcelles_init_insectes:
                if not isinstance(x, int) or isinstance(x, bool) or not (1 <= x <= 5):
                    raise ValueError(
                        f"parcelles_init_insectes hors 1..5 : {self.parcelles_init_insectes!r}"
                    )
                raw_pii.append(int(x))
            if len(raw_pii) > 5 or len(set(raw_pii)) != len(raw_pii):
                raise ValueError(
                    f"parcelles_init_insectes attend au plus 5 parcelles distinctes : {self.parcelles_init_insectes!r}"
                )
            pii_norm = tuple(raw_pii)
        piste_trees = PROFILS_PISTE[self.profil_piste]
        raw_grav = tuple(int(x) for x in self.chiffres_graves)
        if self.profil_piste != "1-1-2-3-4":
            if raw_grav not in (DEFAULT_CHIFFRES_GRAVES, piste_trees):
                raise ValueError(
                    f"Conflit entre profil_piste={self.profil_piste!r} et chiffres_graves={self.chiffres_graves!r}"
                )
            grav: tuple[int, ...] = piste_trees
        else:
            grav = raw_grav
        n = len(norm)
        act_tiles = active_tiles_for_circle(norm)
        act_tiles_set = frozenset(act_tiles)
        univ_seats = tuple(sorted(range(n), key=lambda s: UNIVERSAL_RANK[norm[s]]))
        seat_by_key: dict[str, int] = {}
        for idx, p in enumerate(norm):
            seat_by_key[p] = idx
            seat_by_key[p[0]] = idx
        own_ft: list[tuple[str, ...]] = []
        for s in range(n):
            p_s = norm[s]
            p_l = norm[(s - 1) % n]
            p_r = norm[(s + 1) % n]
            ft = sorted(
                (
                    FRONTIER_TILES[(p_l, p_s)],
                    FRONTIER_TILES[(p_s, p_l)],
                    FRONTIER_TILES[(p_s, p_r)],
                    FRONTIER_TILES[(p_r, p_s)],
                )
            )
            own_ft.append(tuple(ft))
        t_f_seats: dict[str, tuple[int, int]] = {}
        for tid in act_tiles:
            td = CATALOG_30_TILES[tid]
            t_f_seats[tid] = (seat_by_key[td.gouverneur], seat_by_key[td.voisin])
        ray_m_ids = tuple(
            (
                machine_piece(p, MACHINE_ABATTEUSE).piece_id,
                machine_piece(p, MACHINE_BULLDOZER).piece_id,
            )
            for p in norm
        )
        inf_ids = tuple(infiltre_piece(p).piece_id for p in norm)
        exp_duel = 1 if PEUPLE_MAMMIFERES in norm else 0
        exp_piege = (
            (3 if self.ruleset_profile == RULESET_PROFILE_CANDIDAT else 2)
            if PEUPLE_REPTILES in norm
            else 0
        )
        exp_tamb = 1 if PEUPLE_HUMAINS in norm else 0
        exp_ann = 3 if PEUPLE_ENTITES in norm else 0
        exp_ins = 5 if PEUPLE_INSECTES in norm else 0
        pal_per_ray = sum(grav)

        # Normalisation & validation des options de cartes centrales « Fin alternative »
        valid_central = frozenset(
            ("#01", "#03", "#05", "#13", "#14", "#15", "#19", "#20", "#29")
        )
        cc_raw = self.central_card_override
        if cc_raw is None or (isinstance(cc_raw, str) and cc_raw.upper() == "NONE"):
            cc_norm: str | None = None
        elif isinstance(cc_raw, str) and cc_raw.upper() == "AUTO":
            cc_norm = "AUTO"
        elif isinstance(cc_raw, str) and cc_raw in valid_central:
            if (
                self.ruleset_profile == RULESET_PROFILE_CANDIDAT
                and cc_raw not in act_tiles_set
            ):
                raise ValueError(
                    f"Carte centrale {cc_raw!r} non éligible sur la table {norm}"
                )
            cc_norm = cc_raw
        else:
            raise ValueError(
                f"central_card_override invalide : {cc_raw!r} "
                f"(attendu AUTO, NONE/None ou {sorted(valid_central)})"
            )
        cto_raw = self.central_track_overrides
        if isinstance(cto_raw, dict):
            cto_items = list(cto_raw.items())
        else:
            cto_items = list(cto_raw)
        cto_map: dict[str, tuple[int, int, int, int]] = {}
        for k, vals in cto_items:
            cid = str(k)
            if cid not in valid_central:
                raise ValueError(f"Carte centrale inconnue dans central_track_overrides : {cid!r}")
            vtup = tuple(int(x) for x in vals)
            if len(vtup) != 4 or any(x < 1 for x in vtup):
                raise ValueError(
                    f"Piste centrale invalide pour {cid} : {vals!r} (attendu 4 entiers >= 1)"
                )
            cto_map[cid] = (vtup[0], vtup[1], vtup[2], vtup[3])

        pso_norm: tuple[tuple[str, tuple[int, int, int, int]], ...] | None = None
        if self.presage_seuils_override is not None:
            pso_raw = self.presage_seuils_override
            if isinstance(pso_raw, dict):
                pso_items = list(pso_raw.items())
            elif isinstance(pso_raw, (list, tuple)):
                pso_items = list(pso_raw)
            else:
                raise ValueError(
                    f"presage_seuils_override invalide : {pso_raw!r}"
                )
            pso_list: list[tuple[str, tuple[int, int, int, int]]] = []
            for k, vals in pso_items:
                if isinstance(k, int) and not isinstance(k, bool):
                    cid = f"#{k:02d}"
                else:
                    ks = str(k).strip()
                    cid = f"#{int(ks):02d}" if ks.isdigit() else ks
                if cid not in valid_central:
                    raise ValueError(
                        f"Présage inconnu dans presage_seuils_override : {k!r} (-> {cid!r})"
                    )
                if isinstance(vals, (str, bytes)) or not isinstance(vals, (list, tuple)):
                    raise TypeError(
                        f"Seuils invalides pour {cid} : {vals!r} (attendu 4 entiers >= 1)"
                    )
                if any(not isinstance(x, int) or isinstance(x, bool) for x in vals):
                    raise ValueError(
                        f"Seuils non entiers pour {cid} : {vals!r}"
                    )
                vtup = tuple(int(x) for x in vals)
                if len(vtup) != 4 or any(x < 1 for x in vtup):
                    raise ValueError(
                        f"Grille Présage invalide pour {cid} : {vals!r} (attendu [3J, 4J, 5J, 6J] >= 1)"
                    )
                tup4 = (vtup[0], vtup[1], vtup[2], vtup[3])
                pso_list.append((cid, tup4))
                cto_map[cid] = tup4
            pso_norm = tuple(sorted(pso_list))

        cto_norm = tuple(sorted(cto_map.items()))

        esp_norm: tuple[int, int, int, int] | None = None
        if self.eveil_seuil_palets is not None:
            esp_raw = self.eveil_seuil_palets
            if isinstance(esp_raw, (str, bytes)) or not isinstance(esp_raw, (list, tuple)):
                raise TypeError(f"eveil_seuil_palets invalide : {esp_raw!r} (attendu [3J, 4J, 5J, 6J] >= 1)")
            if len(esp_raw) != 4 or any(not isinstance(x, int) or isinstance(x, bool) or x < 1 for x in esp_raw):
                raise ValueError(f"eveil_seuil_palets invalide : {esp_raw!r} (attendu [3J, 4J, 5J, 6J] >= 1)")
            esp_norm = (int(esp_raw[0]), int(esp_raw[1]), int(esp_raw[2]), int(esp_raw[3]))

        object.__setattr__(self, "peuples", norm)
        object.__setattr__(self, "chiffres_graves", grav)
        object.__setattr__(self, "neutralized_tiles", neut)
        object.__setattr__(self, "hidden_neutralized_tiles", h_neut)
        object.__setattr__(self, "neutralize_nid_ponte", bool(self.neutralize_nid_ponte))
        object.__setattr__(self, "central_card_override", cc_norm)
        object.__setattr__(self, "central_track_overrides", cto_norm)
        object.__setattr__(self, "parcelles_init_insectes", pii_norm)
        object.__setattr__(self, "sans_arret_presage", bool(self.sans_arret_presage))
        object.__setattr__(self, "presage_seuils_override", pso_norm)
        object.__setattr__(self, "tenir_coute_que_coute", bool(self.tenir_coute_que_coute))
        object.__setattr__(self, "deux_presages", bool(self.deux_presages))
        object.__setattr__(self, "eveil_seuil_palets", esp_norm)
        object.__setattr__(self, "coups_d_eclat", bool(self.coups_d_eclat))
        object.__setattr__(self, "harpie_une_proie", bool(self.harpie_une_proie))
        object.__setattr__(self, "piege_sur_demande", bool(self.piege_sur_demande))
        object.__setattr__(self, "oubli_deux_peuples", bool(self.oubli_deux_peuples))
        object.__setattr__(self, "protection_gardien", bool(self.protection_gardien))
        object.__setattr__(self, "eveil_compte", str(self.eveil_compte))
        object.__setattr__(self, "eveil_insectes", bool(self.eveil_insectes))
        object.__setattr__(self, "jumelle_cran", bool(self.jumelle_cran))
        object.__setattr__(self, "marqueur_jusqu_a_parade", bool(self.marqueur_jusqu_a_parade))
        if self.marqueur_jusqu_a_parade and not self.protection_gardien:
            raise ValueError("marqueur_jusqu_a_parade exige protection_gardien=True")
        if self.eveil_compte not in ("PARADES", "PROTEGES"):
            raise ValueError(f"eveil_compte inconnu : {self.eveil_compte!r} (PARADES | PROTEGES)")
        if self.eveil_compte == "PROTEGES" and not self.protection_gardien:
            raise ValueError("eveil_compte='PROTEGES' exige protection_gardien=True")
        if self.eveil_insectes and self.eveil_compte != "PROTEGES":
            raise ValueError("eveil_insectes exige eveil_compte='PROTEGES'")
        object.__setattr__(self, "jeton_special", bool(self.jeton_special))
        object.__setattr__(self, "jeton_usage_unique", bool(self.jeton_usage_unique))
        object.__setattr__(self, "mini_plateau", bool(self.mini_plateau))
        for nom_j in ("jetons_par_peuple", "jetons_par_gardien"):
            val_j = getattr(self, nom_j)
            if isinstance(val_j, bool) or not isinstance(val_j, int) or val_j < 1:
                raise ValueError(f"{nom_j} invalide : {val_j!r} (attendu un entier >= 1)")
        object.__setattr__(self, "jeton_reserve", str(self.jeton_reserve))
        if self.jeton_reserve not in ("GARDIEN", "PEUPLE"):
            raise ValueError(f"jeton_reserve inconnu : {self.jeton_reserve!r} (GARDIEN | PEUPLE)")
        if self.jeton_special and (not self.protection_gardien or self.marqueur_jusqu_a_parade):
            raise ValueError("jeton_special exige protection_gardien=True, sans marqueur_jusqu_a_parade")
        if self.jeton_usage_unique and not self.jeton_special:
            raise ValueError("jeton_usage_unique exige jeton_special=True")
        object.__setattr__(
            self,
            "pions_oubli",
            None if self.pions_oubli is None else _grille_entiers(self.pions_oubli, TRACK_LEN, 0, "pions_oubli"),
        )
        for nom_z, defaut_z, mini_z in (
            ("zone_a", (3, 4, 5, 6), 1),
            ("zone_b", (5, 5, 5, 5), 1),
            ("zone_eveil", (2, 2, 2, 2), 0),
            ("zone_sommeil", (5, 5, 5, 5), 0),
        ):
            brut_z = getattr(self, nom_z)
            if brut_z is None:
                object.__setattr__(self, nom_z, defaut_z if self.mini_plateau else None)
            else:
                object.__setattr__(self, nom_z, _grille_entiers(brut_z, 4, mini_z, nom_z))
        if self.zone_a_par_tour is not None:
            if not self.mini_plateau:
                raise ValueError("zone_a_par_tour exige mini_plateau=True")
            object.__setattr__(
                self, "zone_a_par_tour", _grille_entiers(self.zone_a_par_tour, 6, 1, "zone_a_par_tour")
            )
        if self.jauge_max is not None:
            if not self.mini_plateau or self.zone_a_par_tour is not None:
                raise ValueError("jauge_max exige mini_plateau=True, sans zone_a_par_tour")
            object.__setattr__(self, "jauge_max", _grille_entiers(self.jauge_max, 6, 1, "jauge_max"))
        for nom_p in ("poids_jeton", "poids_pion"):
            val_p = getattr(self, nom_p)
            if isinstance(val_p, bool) or not isinstance(val_p, int) or val_p < 1:
                raise ValueError(f"{nom_p} invalide : {val_p!r} (attendu un entier >= 1)")
            if val_p != 1 and self.jauge_max is None:
                raise ValueError(f"{nom_p} exige jauge_max")
        object.__setattr__(self, "presages_ouvrent", bool(self.presages_ouvrent))
        object.__setattr__(self, "epargner_pion", bool(self.epargner_pion))
        for nom_e, permis, tout in (
            ("presages_effets", PRESAGES_ESSAI, "TOUS"),
            ("presages_imposes", PRESAGES_ESSAI, None),
            ("cartes_remodelees", CARTES_REMODELEES, "TOUTES"),
            (
                "gardiens_deja_batis",
                tuple(t for t, d in CATALOG_30_TILES.items() if d.famille == FAMILLE_GARDIEN),
                None,
            ),
        ):
            object.__setattr__(self, nom_e, _liste_connue(getattr(self, nom_e), permis, tout, nom_e))
        essai = self.presages_ouvrent or self.epargner_pion or self.cartes_remodelees
        if essai and (not self.jeton_special or self.pions_oubli is None or self.jauge_max is None):
            raise ValueError("Présages et Cartes à l'essai : il faut jeton_special, pions_oubli, mini_plateau et jauge_max")
        if (self.presages_effets or self.presages_imposes) and not self.presages_ouvrent:
            raise ValueError("presages_effets et presages_imposes exigent presages_ouvrent=True")
        object.__setattr__(self, "start_bulldozer_override", sb)
        object.__setattr__(self, "start_abatteuse_override", sa)
        object.__setattr__(self, "wave2_confirm_pass", bool(self.wave2_confirm_pass))
        object.__setattr__(self, "disable_triomphe", bool(self.disable_triomphe))
        object.__setattr__(self, "build_wave2_only", bool(self.build_wave2_only))
        object.__setattr__(self, "build_end_of_turn", bool(self.build_end_of_turn))
        object.__setattr__(
            self, "auto_order_same_player", bool(self.auto_order_same_player)
        )
        object.__setattr__(self, "preplan_wave2", bool(self.preplan_wave2))
        object.__setattr__(self, "early_oiseaux_die", bool(self.early_oiseaux_die))
        object.__setattr__(self, "gardiens_vague1", bool(self.gardiens_vague1))
        object.__setattr__(self, "tambour_appel", bool(self.tambour_appel))
        object.__setattr__(self, "oubli_case_entiere", bool(self.oubli_case_entiere))
        object.__setattr__(self, "oubli_zone_modulee", bool(self.oubli_zone_modulee))
        object.__setattr__(self, "cheffe_chantier_entame", bool(self.cheffe_chantier_entame))
        object.__setattr__(self, "parade_maintien", bool(self.parade_maintien))
        object.__setattr__(self, "parade_super_recul", bool(self.parade_super_recul))
        object.__setattr__(self, "caiman_recul", bool(self.caiman_recul))
        object.__setattr__(self, "atele_coeur", bool(self.atele_coeur))
        object.__setattr__(self, "toucan_frein", bool(self.toucan_frein))
        object.__setattr__(self, "permutation_16_19", bool(self.permutation_16_19))
        object.__setattr__(self, "guepier_sur_place", bool(self.guepier_sur_place))
        object.__setattr__(
            self, "ibijau_double_glisse", bool(self.ibijau_double_glisse)
        )
        object.__setattr__(self, "insectes_depart_2", bool(self.insectes_depart_2))
        object.__setattr__(
            self, "oiseaux_prechoix_vague2", bool(self.oiseaux_prechoix_vague2)
        )
        object.__setattr__(self, "piste_tactiques", piste)
        object.__setattr__(self, "tactiques_params", params)
        object.__setattr__(self, "repousse_symbols", rep_sym)
        object.__setattr__(self, "_tactic_faces", faces)
        object.__setattr__(self, "_active_tiles", act_tiles)
        object.__setattr__(self, "_active_tiles_set", act_tiles_set)
        object.__setattr__(self, "_universal_seats", univ_seats)
        object.__setattr__(self, "_seat_by_key", seat_by_key)
        object.__setattr__(self, "_own_frontier_tiles", tuple(own_ft))
        object.__setattr__(self, "_tile_frontier_seats", t_f_seats)
        object.__setattr__(self, "_ray_machine_piece_ids", ray_m_ids)
        object.__setattr__(self, "_infiltre_piece_ids", inf_ids)
        object.__setattr__(self, "_expected_duel", exp_duel)
        object.__setattr__(self, "_expected_piege", exp_piege)
        object.__setattr__(self, "_expected_tambour", exp_tamb)
        object.__setattr__(self, "_expected_anneaux", exp_ann)
        object.__setattr__(self, "_expected_insectes", exp_ins)
        object.__setattr__(self, "_palets_per_ray", pal_per_ray)
        object.__setattr__(self, "_total_initial_palets", n * pal_per_ray)

    def is_tile_neutralized(self, tile_id: str) -> bool:
        return tile_id in self.neutralized_tiles

    def is_tile_power_disabled(self, tile_id: str, *, etiquette: str = "") -> bool:
        """Indique si le pouvoir d'une carte est neutralisé à la résolution (visible ou à l'insu)."""
        if tile_id not in self.neutralized_tiles and tile_id not in self.hidden_neutralized_tiles:
            return False
        if etiquette == "CLOTURE" and not self.neutralize_nid_ponte:
            td = CATALOG_30_TILES.get(tile_id)
            if td is not None and td.famille == FAMILLE_NID:
                return False
        return True

    @property
    def n_players(self) -> int:
        return len(self.peuples)

    @property
    def start_bulldozer(self) -> int:
        assert self.start_bulldozer_override is not None
        return self.start_bulldozer_override

    @property
    def start_abatteuse(self) -> int:
        assert self.start_abatteuse_override is not None
        return self.start_abatteuse_override

    @property
    def parcel_trees(self) -> tuple[int, int, int, int, int]:
        return PROFILS_PISTE[self.profil_piste]

    @property
    def palets_per_ray(self) -> int:
        return self._palets_per_ray

    @property
    def total_initial_palets(self) -> int:
        return self._total_initial_palets

    @property
    def active_tiles(self) -> tuple[str, ...]:
        return self._active_tiles

    @property
    def universal_seats(self) -> tuple[int, ...]:
        return self._universal_seats

    def seat_of(self, peuple: str) -> int | None:
        return self._seat_by_key.get(peuple)

    def tile_frontier_seats(self, tile_id: str) -> tuple[int, int]:
        res = self._tile_frontier_seats.get(tile_id)
        if res is None:
            raise KeyError(f"Tuile {tile_id} non présente sur la table {self.peuples}")
        return res

    def own_frontier_tiles(self, seat: int) -> tuple[str, ...]:
        return self._own_frontier_tiles[seat]

    def lien_tiles(self, seat: int) -> tuple[str, ...]:
        return self._own_frontier_tiles[seat]

    def tile_lien_seats(self, tile_id: str) -> tuple[int, int]:
        return self.tile_frontier_seats(tile_id)

    def protecteur_seat(self, tile_id: str) -> int:
        return self.tile_frontier_seats(tile_id)[0]

    def voisin_seat(self, tile_id: str) -> int:
        return self.tile_frontier_seats(tile_id)[1]


class ParcelState:
    __slots__ = (
        "arbres_debout",
        "chiffre_grave",
        "defenseurs",
        "duel",
        "insectes",
        "matamata_couvre",
        "nids",
        "piege",
        "rang",
        "souches",
    )

    def __init__(
        self,
        rang: int,
        chiffre_grave: int,
        arbres_debout: int,
        souches: int,
        defenseurs: list[int],
        duel: bool = False,
        piege: bool = False,
        insectes: int = 0,
        nid_id: str | None = None,
        matamata_couvre: bool = False,
        nids: list[str] | None = None,
    ) -> None:
        self.rang: int = rang
        self.chiffre_grave: int = chiffre_grave
        self.arbres_debout: int = arbres_debout
        self.souches: int = souches
        self.defenseurs: list[int] = defenseurs
        self.duel: bool = duel
        self.piege: bool = piege
        self.insectes: int = insectes
        self.matamata_couvre: bool = matamata_couvre
        if nids is not None:
            self.nids: list[str] = list(nids)
        elif nid_id is not None:
            self.nids = [nid_id]
        else:
            self.nids = []

    @property
    def nid_id(self) -> str | None:
        return self.nids[0] if self.nids else None

    @nid_id.setter
    def nid_id(self, value: str | None) -> None:
        if value is None:
            self.nids.clear()
        else:
            self.nids = [value]

    def __repr__(self) -> str:
        return (
            f"ParcelState(rang={self.rang}, chiffre_grave={self.chiffre_grave}, "
            f"arbres_debout={self.arbres_debout}, souches={self.souches}, "
            f"defenseurs={self.defenseurs!r}, duel={self.duel}, piege={self.piege}, "
            f"insectes={self.insectes}, nids={self.nids!r}, "
            f"matamata_couvre={self.matamata_couvre})"
        )

    @property
    def est_boisee(self) -> bool:
        return (self.arbres_debout + self.souches) >= 1

    @property
    def est_boisee_non_couverte(self) -> bool:
        return self.est_boisee and not self.matamata_couvre

    def clone(self) -> ParcelState:
        p = object.__new__(ParcelState)
        p.rang = self.rang
        p.chiffre_grave = self.chiffre_grave
        p.arbres_debout = self.arbres_debout
        p.souches = self.souches
        p.defenseurs = self.defenseurs.copy()
        p.duel = self.duel
        p.piege = self.piege
        p.insectes = self.insectes
        p.matamata_couvre = self.matamata_couvre
        p.nids = self.nids.copy()
        return p


@dataclass(slots=True)
class MachineState:
    peuple: str
    mtype: str
    pos: int  # 1..5 si en forêt, 0 si retirée
    retiree: bool = False
    anneaux: int = 0
    track_col: int = 0  # 1..6 si posé sur la Piste des Tactiques
    captive_anaconda: bool = False
    jeton_boite: bool = False
    couchee: bool = False

    def clone(self) -> MachineState:
        return MachineState(
            peuple=self.peuple,
            mtype=self.mtype,
            pos=self.pos,
            retiree=self.retiree,
            anneaux=self.anneaux,
            track_col=self.track_col,
            captive_anaconda=self.captive_anaconda,
            jeton_boite=self.jeton_boite,
            couchee=self.couchee,
        )


@dataclass(slots=True)
class RayonState:
    seat: int
    peuple: str
    parcelles: list[ParcelState]
    abatteuse: MachineState
    bulldozer: MachineState
    est_rase: bool = False
    jetons_percee: list[BagPiece] = None  # type: ignore[assignment]

    def __post_init__(self) -> None:
        if self.jetons_percee is None:
            self.jetons_percee = []

    def machine(self, mtype: str) -> MachineState:
        return self.abatteuse if mtype == MACHINE_ABATTEUSE else self.bulldozer

    def parcel(self, rang: int) -> ParcelState:
        return self.parcelles[rang - 1]

    def total_arbres(self) -> int:
        return sum(p.arbres_debout for p in self.parcelles)

    def total_souches(self) -> int:
        return sum(p.souches for p in self.parcelles)

    def dernier_rempart(self) -> int | None:
        for rang in range(5, 0, -1):
            if self.parcelles[rang - 1].est_boisee_non_couverte:
                return rang
        return None

    def clone(self) -> RayonState:
        return RayonState(
            seat=self.seat,
            peuple=self.peuple,
            parcelles=[p.clone() for p in self.parcelles],
            abatteuse=self.abatteuse.clone(),
            bulldozer=self.bulldozer.clone(),
            est_rase=self.est_rase,
            jetons_percee=list(self.jetons_percee),
        )


@dataclass(slots=True)
class TileState:
    tile_id: str
    status: str = STATUS_A_CONSTRUIRE
    occupants: list[int] = None  # type: ignore[assignment]
    tambour: bool = False
    reve_col: int = 0
    nid_pos: tuple[int, int] | None = None  # (seat, rang)
    matamata_pos: tuple[int, int] | None = None  # (seat, rang)
    in_bag: bool = False
    drawn_by_seat: int | None = None
    anaconda_captive_piece: BagPiece | None = None
    anaconda_has_piege: bool = False
    vigil_pawn: bool = False
    lent_mini_to_seat: int | None = None
    lent_mini_in_hand: bool = False
    lent_mini_loc: tuple[Any, ...] | None = None
    repousse_epuisee: bool = False

    def __post_init__(self) -> None:
        if self.occupants is None:
            self.occupants = []

    def clone(self) -> TileState:
        return TileState(
            tile_id=self.tile_id,
            status=self.status,
            occupants=list(self.occupants),
            tambour=self.tambour,
            reve_col=self.reve_col,
            nid_pos=self.nid_pos,
            matamata_pos=self.matamata_pos,
            in_bag=self.in_bag,
            drawn_by_seat=self.drawn_by_seat,
            anaconda_captive_piece=self.anaconda_captive_piece,
            anaconda_has_piege=self.anaconda_has_piege,
            vigil_pawn=self.vigil_pawn,
            lent_mini_to_seat=self.lent_mini_to_seat,
            lent_mini_in_hand=self.lent_mini_in_hand,
            lent_mini_loc=self.lent_mini_loc,
            repousse_epuisee=self.repousse_epuisee,
        )


@dataclass(slots=True)
class SeatDrawState:
    drawn_piece: BagPiece | None = None
    dice: tuple[int, ...] = ()
    kept_die: int = 0
    discarded_die: int = 0
    infiltre_returned_owner: int | None = None
    patron_drawn_this_turn: bool = False
    chosen_die_idx: int | None = None

    def clone(self) -> SeatDrawState:
        return SeatDrawState(
            drawn_piece=self.drawn_piece,
            dice=self.dice,
            kept_die=self.kept_die,
            discarded_die=self.discarded_die,
            infiltre_returned_owner=self.infiltre_returned_owner,
            patron_drawn_this_turn=self.patron_drawn_this_turn,
            chosen_die_idx=self.chosen_die_idx,
        )


@dataclass(frozen=True, slots=True)
class GameResult:
    outcome: str
    tour_fin: int
    score_final: int
    arbres_debout: int
    souches: int
    palets_retires: int
    min_arbres_par_rayon: int
    symboles: int
    conversions_effectives: int
    symboles_excedentaires: int
    ratio_score: float


@dataclass(slots=True)
class GameMetrics:
    """Compteurs ergonomiques Niveau 2 & causaux S3/S4 (pauses BGA, gestes, entonnoirs, projets)."""

    bga_pauses: int = 0
    bga_pauses_by_step: list[int] = field(default_factory=lambda: [0, 0, 0, 0, 0])
    bga_assaut_pauses: int = 0
    bga_assaut_pause_requests: list[tuple[int, int, str, int]] = field(
        default_factory=list
    )
    bga_assaut_invalid_pauses: int = 0
    phys_ops: int = 0
    phys_ops_by_step: list[int] = field(default_factory=lambda: [0, 0, 0, 0, 0])
    tiles_built: int = 0
    builds_by_turn: list[int] = field(default_factory=lambda: [0, 0, 0, 0, 0, 0, 0])
    tile_built_turn: dict[str, int] = field(default_factory=dict)
    tile_rooted_turn: dict[str, int] = field(default_factory=dict)
    tile_rooted_reason: dict[str, str] = field(default_factory=dict)
    tile_activations: dict[str, int] = field(default_factory=dict)
    tile_bag_entries: dict[str, int] = field(default_factory=dict)
    tile_demount_count: dict[str, int] = field(default_factory=dict)
    draws_patron: int = 0
    draws_infiltre: int = 0
    draws_mini_tuile: int = 0
    draws_machine: int = 0
    anaconda_captive_turns: int = 0
    m_fate_rayon_rase: int = 0
    m_fate_etouffe_toucan: int = 0
    m_fate_captif_anaconda: int = 0
    m_fate_etouffe_engagement: int = 0
    m_fate_etouffe_reve: int = 0
    m_fate_alteree: int = 0
    m_fate_piegee: int = 0
    m_fate_parade: int = 0
    m_fate_percee_ordinaire: int = 0
    m_fate_percee_coupe_rase: int = 0
    m_parade_couche: int = 0
    m_parade_recul: int = 0
    m_redressement_ouverture: int = 0
    arbres_couches_en_souches: int = 0
    souches_retirees_ordinaire: int = 0
    arbres_retires_ordinaire: int = 0
    arbres_retires_coupe_rase: int = 0
    souches_retirees_coupe_rase: int = 0
    wave_tile_collisions: list[int] = field(default_factory=lambda: [0, 0])
    wave_evicted_pawns: list[int] = field(default_factory=lambda: [0, 0])
    wave_tambour_evictions: list[int] = field(default_factory=lambda: [0, 0])
    orphan_build_pawns: int = 0
    w2_revision_rounds: int = 0
    w2_revised_moves: int = 0
    automatic_roots: int = 0
    preplanned_moves: int = 0
    fallback_moves: int = 0
    early_dice: int = 0
    tambour_placed: int = 0
    accalmie_counts: dict[str, int] = field(
        default_factory=lambda: {
            "PASSER": 0,
            "ENRACINER": 0,
            "INFILTRER": 0,
            "TENDRE_PIEGE": 0,
        }
    )
    bga_pauses_by_tile: dict[str, int] = field(default_factory=dict)
    tile_first_invest_turn: dict[str, int] = field(default_factory=dict)
    tile_invest_pawns_total: dict[str, int] = field(default_factory=dict)
    turn_snapshots: list[tuple[float, ...]] = field(default_factory=list)
    exhausted_sanctuaries: int = 0
    _last_seq_actor: int | None = None

    def total_machine_fates(self) -> int:
        return (
            self.m_fate_rayon_rase
            + self.m_fate_etouffe_toucan
            + self.m_fate_captif_anaconda
            + self.m_fate_etouffe_engagement
            + self.m_fate_etouffe_reve
            + self.m_fate_alteree
            + self.m_fate_piegee
            + self.m_fate_parade
            + self.m_fate_percee_ordinaire
            + self.m_fate_percee_coupe_rase
        )

    def total_palet_removals(self) -> int:
        return (
            self.souches_retirees_ordinaire
            + self.arbres_retires_ordinaire
            + self.arbres_retires_coupe_rase
            + self.souches_retirees_coupe_rase
        )

    def clone(self) -> GameMetrics:
        return GameMetrics(
            bga_pauses=self.bga_pauses,
            bga_pauses_by_step=list(self.bga_pauses_by_step),
            bga_assaut_pauses=self.bga_assaut_pauses,
            bga_assaut_pause_requests=list(self.bga_assaut_pause_requests),
            bga_assaut_invalid_pauses=self.bga_assaut_invalid_pauses,
            phys_ops=self.phys_ops,
            phys_ops_by_step=list(self.phys_ops_by_step),
            tiles_built=self.tiles_built,
            builds_by_turn=list(self.builds_by_turn),
            tile_built_turn=dict(self.tile_built_turn),
            tile_rooted_turn=dict(self.tile_rooted_turn),
            tile_rooted_reason=dict(self.tile_rooted_reason),
            tile_activations=dict(self.tile_activations),
            tile_bag_entries=dict(self.tile_bag_entries),
            tile_demount_count=dict(self.tile_demount_count),
            draws_patron=self.draws_patron,
            draws_infiltre=self.draws_infiltre,
            draws_mini_tuile=self.draws_mini_tuile,
            draws_machine=self.draws_machine,
            anaconda_captive_turns=self.anaconda_captive_turns,
            m_fate_rayon_rase=self.m_fate_rayon_rase,
            m_fate_etouffe_toucan=self.m_fate_etouffe_toucan,
            m_fate_captif_anaconda=self.m_fate_captif_anaconda,
            m_fate_etouffe_engagement=self.m_fate_etouffe_engagement,
            m_fate_etouffe_reve=self.m_fate_etouffe_reve,
            m_fate_alteree=self.m_fate_alteree,
            m_fate_piegee=self.m_fate_piegee,
            m_fate_parade=self.m_fate_parade,
            m_fate_percee_ordinaire=self.m_fate_percee_ordinaire,
            m_fate_percee_coupe_rase=self.m_fate_percee_coupe_rase,
            m_parade_couche=self.m_parade_couche,
            m_parade_recul=self.m_parade_recul,
            m_redressement_ouverture=self.m_redressement_ouverture,
            arbres_couches_en_souches=self.arbres_couches_en_souches,
            souches_retirees_ordinaire=self.souches_retirees_ordinaire,
            arbres_retires_ordinaire=self.arbres_retires_ordinaire,
            arbres_retires_coupe_rase=self.arbres_retires_coupe_rase,
            souches_retirees_coupe_rase=self.souches_retirees_coupe_rase,
            wave_tile_collisions=list(self.wave_tile_collisions),
            wave_evicted_pawns=list(self.wave_evicted_pawns),
            wave_tambour_evictions=list(self.wave_tambour_evictions),
            orphan_build_pawns=self.orphan_build_pawns,
            w2_revision_rounds=self.w2_revision_rounds,
            w2_revised_moves=self.w2_revised_moves,
            automatic_roots=self.automatic_roots,
            preplanned_moves=self.preplanned_moves,
            fallback_moves=self.fallback_moves,
            early_dice=self.early_dice,
            tambour_placed=self.tambour_placed,
            accalmie_counts=dict(self.accalmie_counts),
            bga_pauses_by_tile=dict(self.bga_pauses_by_tile),
            tile_first_invest_turn=dict(self.tile_first_invest_turn),
            tile_invest_pawns_total=dict(self.tile_invest_pawns_total),
            turn_snapshots=list(self.turn_snapshots),
            exhausted_sanctuaries=self.exhausted_sanctuaries,
            _last_seq_actor=self._last_seq_actor,
        )


@dataclass(frozen=True, slots=True)
class ConcertationCursor:
    """Curseur public immuable de progression exacte dans les Étapes 3, 4.A et 5.A."""

    phase: str
    idx: int = 0
    pending_tiles: tuple[str, ...] = ()
    resolved_tiles: tuple[str, ...] = ()
    active_tile: str | None = None
    rem_k: int = 0
    pending_occ: tuple[int, ...] = ()
    sub_step: int = 0
    target_seat: int = -1
    target_rang: int = 0
    return_phase: str = ""
    recycled_when_zero: bool = False


@dataclass(frozen=True, slots=True)
class DecisionRequest:
    """Demande de décision active, immuable, clonable et à décideur individuel unique."""

    request_id: int
    seat: int
    kind: str
    etape: str
    context: str
    tile_id: str = ""
    col: int = 0
    moment: str = ""
    options: tuple[Any, ...] = ()
    wave: int = 0
    tentative_wave2: tuple[tuple[int, Any], ...] = ()
    wave2_locked_seats: tuple[int, ...] = ()
    own_wave1_action: Any = None
    own_wave1_legal: tuple[Any, ...] = ()
    own_wave2_chosen: Any = None
    order_items: tuple[str, ...] = ()
    piece: BagPiece | None = None
    dice: tuple[int, ...] = ()


@dataclass(slots=True)
class TurnCursor:
    """Curseur complet d'exécution d'un tour en pure structure de données (clonable, interruptible)."""

    stage: str = "TURN_START"
    next_request_id: int = 1
    pending_decision: DecisionRequest | None = None
    # Étape 2 — Vague 1
    w1_seats: tuple[int, ...] = ()
    w1_idx: int = 0
    w1_subs: tuple[tuple[int, Any], ...] = ()
    w1_has_choice: bool = False
    lent_info: tuple[str, int] | None = None
    extra_mini_sub: tuple[str, int, Any] | None = None
    w1_awaiting_extra_mini: bool = False
    w1_last_action: Any = None
    w1_last_legal: tuple[Any, ...] = ()
    preplan_seats: tuple[int, ...] = ()
    preplan_idx: int = 0
    preplan_plans: tuple[tuple[int, tuple[Any, ...]], ...] = ()
    early_die: int | None = None
    # Étape 2 — Vague 2 & dé des Oiseaux
    w2_active_seats: tuple[int, ...] = ()
    w2_idx: int = 0
    w2_awaiting_lock: bool = False
    w2_subs: tuple[tuple[int, Any], ...] = ()
    w2_locked: tuple[tuple[int, bool], ...] = ()
    w2_legal: tuple[tuple[int, tuple[Any, ...]], ...] = ()
    w2_has_choice: bool = False
    need_ois_obs: bool = False
    ois_has_choice: bool = False
    refl_seats: tuple[int, ...] = ()
    refl_idx: int = 0
    w2_final_subs: tuple[tuple[int, Any], ...] = ()
    w2_changed: int = 0
    ois_confirm_pending: bool = False
    # Étapes 3 / 4.A / 5.A
    step4a_sub_idx: int = 0
    accalmie_had_choice: bool = False
    defs_before_5a: int = 0
    # Étape 4.B (Assaut) interruptible
    assaut_col: int = 1
    assaut_sub: str = "T1"  # "T1" | "T2_INIT" | "T2_MACHINE" | "BILAN"
    assaut_remaining: tuple[tuple[int, str], ...] = ()
    assaut_machine_idx: int = 0
    assaut_pending_handled: bool = False
    assaut_pending_choice: Any = None
    # Châssis candidat v1_0_candidat
    cand_effect_queue: tuple[str, ...] = ()
    cand_effect_idx: int = 0
    cand_effect_sub: tuple[Any, ...] = ()
    cand_build_queue: tuple[str, ...] = ()
    cand_build_idx: int = 0
    cand_acc_seats: tuple[int, ...] = ()
    cand_acc_idx: int = 0
    cand_acc_subs: tuple[tuple[int, Any], ...] = ()
    cand_last_acc_seats: tuple[int, ...] = ()
    cand_last_acc_idx: int = 0
    cand_stop_outcome: str = ""

    def clone(self) -> TurnCursor:
        return TurnCursor(
            self.stage,
            self.next_request_id,
            self.pending_decision,
            self.w1_seats,
            self.w1_idx,
            self.w1_subs,
            self.w1_has_choice,
            self.lent_info,
            self.extra_mini_sub,
            self.w1_awaiting_extra_mini,
            self.w1_last_action,
            self.w1_last_legal,
            self.preplan_seats,
            self.preplan_idx,
            self.preplan_plans,
            self.early_die,
            self.w2_active_seats,
            self.w2_idx,
            self.w2_awaiting_lock,
            self.w2_subs,
            self.w2_locked,
            self.w2_legal,
            self.w2_has_choice,
            self.need_ois_obs,
            self.ois_has_choice,
            self.refl_seats,
            self.refl_idx,
            self.w2_final_subs,
            self.w2_changed,
            self.ois_confirm_pending,
            self.step4a_sub_idx,
            self.accalmie_had_choice,
            self.defs_before_5a,
            self.assaut_col,
            self.assaut_sub,
            self.assaut_remaining,
            self.assaut_machine_idx,
            self.assaut_pending_handled,
            self.assaut_pending_choice,
            self.cand_effect_queue,
            self.cand_effect_idx,
            self.cand_effect_sub,
            self.cand_build_queue,
            self.cand_build_idx,
            self.cand_acc_seats,
            self.cand_acc_idx,
            self.cand_acc_subs,
            self.cand_last_acc_seats,
            self.cand_last_acc_idx,
            self.cand_stop_outcome,
        )

    def as_key(self) -> tuple[Any, ...]:
        return (
            self.stage,
            self.next_request_id,
            self.pending_decision,
            self.w1_seats,
            self.w1_idx,
            self.w1_subs,
            self.w1_has_choice,
            self.lent_info,
            self.extra_mini_sub,
            self.w1_awaiting_extra_mini,
            self.w1_last_action,
            self.w1_last_legal,
            self.preplan_seats,
            self.preplan_idx,
            self.preplan_plans,
            self.early_die,
            self.w2_active_seats,
            self.w2_idx,
            self.w2_awaiting_lock,
            self.w2_subs,
            self.w2_locked,
            self.w2_legal,
            self.w2_has_choice,
            self.need_ois_obs,
            self.ois_has_choice,
            self.refl_seats,
            self.refl_idx,
            self.w2_final_subs,
            self.w2_changed,
            self.ois_confirm_pending,
            self.step4a_sub_idx,
            self.accalmie_had_choice,
            self.defs_before_5a,
            self.assaut_col,
            self.assaut_sub,
            self.assaut_remaining,
            self.assaut_machine_idx,
            self.assaut_pending_handled,
            self.assaut_pending_choice,
            self.cand_effect_queue,
            self.cand_effect_idx,
            self.cand_effect_sub,
            self.cand_build_queue,
            self.cand_build_idx,
            self.cand_acc_seats,
            self.cand_acc_idx,
            self.cand_acc_subs,
            self.cand_last_acc_seats,
            self.cand_last_acc_idx,
            self.cand_stop_outcome,
        )


_EMPTY_DICT_STR_INT: dict[str, int] = {}
_EMPTY_LIST_STR: list[str] = []
_INERT_METRICS: GameMetrics = GameMetrics()


# --- Vues gelées 100 % étanches pour PlayerObservation ---


@dataclass(frozen=True, slots=True)
class ParcelObs:
    rang: int
    chiffre_grave: int
    arbres_debout: int
    souches: int
    defenseurs: tuple[int, ...]
    duel: bool
    piege: bool
    insectes: int
    nid_id: str | None
    matamata_couvre: bool
    nids: tuple[str, ...] = ()

    @property
    def est_boisee(self) -> bool:
        return (self.arbres_debout + self.souches) >= 1

    @property
    def est_boisee_non_couverte(self) -> bool:
        return self.est_boisee and not self.matamata_couvre


@dataclass(frozen=True, slots=True)
class MachineObs:
    peuple: str
    mtype: str
    pos: int
    retiree: bool
    anneaux: int
    track_col: int
    captive_anaconda: bool
    jeton_boite: bool = False
    couchee: bool = False


@dataclass(frozen=True, slots=True)
class RayonObs:
    seat: int
    peuple: str
    parcelles: tuple[ParcelObs, ...]
    abatteuse: MachineObs
    bulldozer: MachineObs
    est_rase: bool
    jetons_percee: tuple[BagPiece, ...]
    dernier_rempart: int | None
    total_arbres: int
    total_souches: int
    couches: int = 0
    surplus_debout: int = 0


@dataclass(frozen=True, slots=True)
class TileObs:
    tile_id: str
    status: str
    occupants: tuple[int, ...]
    tambour: bool
    reve_col: int
    nid_pos: tuple[int, int] | None
    matamata_pos: tuple[int, int] | None
    in_bag: bool
    anaconda_captive_piece: BagPiece | None
    anaconda_has_piege: bool
    free_places: int
    eligible_for_defender: bool
    is_neutralized: bool = False
    drawn_by_seat: int | None = None
    vigil_pawn: bool = False
    lent_mini_to_seat: int | None = None
    lent_mini_in_hand: bool = False
    lent_mini_loc: tuple[Any, ...] | None = None
    repousse_epuisee: bool = False


class EssaiObs(NamedTuple):
    """Présages et Cartes à l'essai : tout ce qui se lit sur la table. Mêmes noms que `EssaiState`."""

    presage_eveil: str = ""  # Présage d'Éveil tiré ("" : fin fermée)
    presage_sommeil: str = ""
    tires: bool = False
    perches: tuple[tuple[int, str], ...] = ()  # jetons spéciaux posés sur la Piste : (case, Gardien)
    perches_pares: tuple[tuple[int, str], ...] = ()
    retournes: int = 0  # jetons posés retournés sur la jauge : une Repousse chacun au Décompte
    tambour_parcelle: tuple[int, int] | None = None
    berceuse_faite: bool = False
    reves_muets: tuple[str, ...] = ()  # Rêves qui n'Oublient pas ce tour : pion épargné, ou barricade
    epargne_vue: tuple[str, ...] = ()  # Rêves déjà interrogés à la fin de l'Ouverture
    lucide: bool = False  # le Rêve de la case en cours était servi et n'a pas Oublié
    parades_case: int = 0
    force_moins: int = 0  # case dont les machines ont 1 de Force en moins
    patron_col: int = 0
    patron_endormi: bool = False
    tapir_souche: tuple[int, int] | None = None
    jaguar_pos: tuple[int, int] | None = None
    bonus_eveil: int = 0  # marqueurs venus des effets de Présage, pour les comptes
    bonus_sommeil: int = 0


class EssaiState:
    """État mutable des Présages et des Cartes à l'essai. Ne contient que des valeurs immuables : la copie est directe."""

    __slots__ = EssaiObs._fields

    presage_eveil: str
    presage_sommeil: str
    tires: bool
    perches: tuple[tuple[int, str], ...]
    perches_pares: tuple[tuple[int, str], ...]
    retournes: int
    tambour_parcelle: tuple[int, int] | None
    berceuse_faite: bool
    reves_muets: tuple[str, ...]
    epargne_vue: tuple[str, ...]
    lucide: bool
    parades_case: int
    force_moins: int
    patron_col: int
    patron_endormi: bool
    tapir_souche: tuple[int, int] | None
    jaguar_pos: tuple[int, int] | None
    bonus_eveil: int
    bonus_sommeil: int

    def __init__(self, obs: EssaiObs | None = None) -> None:
        for nom, val in zip(EssaiObs._fields, obs if obs is not None else EssaiObs(), strict=True):
            setattr(self, nom, val)

    def clone(self) -> EssaiState:
        st = object.__new__(EssaiState)
        for nom in EssaiObs._fields:
            setattr(st, nom, getattr(self, nom))
        return st

    def to_obs(self) -> EssaiObs:
        return EssaiObs(*(getattr(self, nom) for nom in EssaiObs._fields))

    def fin_de_tour(self) -> None:
        """Ce qui ne dure qu'un tour s'efface au Ménage."""
        self.perches = ()
        self.perches_pares = ()
        self.tambour_parcelle = None
        self.berceuse_faite = False
        self.reves_muets = ()
        self.epargne_vue = ()
        self.lucide = False
        self.parades_case = 0
        self.force_moins = 0
        self.patron_col = 0
        self.jaguar_pos = None


@dataclass(frozen=True, slots=True)
class FinsObs:
    """Vue publique du jeton spécial, des pions Oubli et du mini-plateau des fins anticipées."""

    jetons_reserve: tuple[int, ...] = ()
    jetons_gardien: tuple[tuple[str, int], ...] = ()
    jetons_sortis: tuple[int, ...] = ()
    jetons_perdus: tuple[int, ...] = ()
    jetons_foret: tuple[tuple[tuple[int, int], tuple[str, ...]], ...] = ()
    jetons_pares: tuple[tuple[tuple[int, int], tuple[str, ...]], ...] = ()
    pions_oubli: tuple[int, ...] = ()
    pions_retires: int = 0
    zone_a: int = 0
    zone_b: int = 0
    zone_eveil: int = 0
    zone_sommeil: int = 0
    eveil_arbres: int = 0
    sommeil_arbres: int = 0
    tour_zones: int = 0
    essai: EssaiObs | None = None

    def nb_jetons(self, secteur: int, rang: int) -> int:
        """Jetons spéciaux posés sur cette parcelle (chacun vaut 2 en défense)."""
        cle = (secteur, rang)
        return sum(len(v) for k, v in self.jetons_foret if k == cle) + sum(len(v) for k, v in self.jetons_pares if k == cle)

    def jetons_poses(self) -> frozenset[str]:
        """Gardiens dont le jeton est posé en forêt ce tour-ci, paré ou non."""
        poses = frozenset(t for _k, v in self.jetons_foret for t in v) | frozenset(t for _k, v in self.jetons_pares for t in v)
        e = self.essai
        if e is not None and (e.perches or e.perches_pares):
            return poses | {t for _c, t in e.perches} | {t for _c, t in e.perches_pares}
        return poses


class FinsState:
    """État du jeton spécial, des pions Oubli et du mini-plateau (options éteintes par défaut).

    Un jeton spécial porte le nom du Gardien où attend son Défenseur en consigne : `jetons_foret` et `jetons_pares`
    rangent, par parcelle, les jetons posés ce tour-ci (pas encore parés, puis parés). Un jeton « en main » est une
    consigne marquée de `GameState.protection` dont le jeton n'est pas posé.
    """

    __slots__ = (
        "essai",
        "eveil_arbres",
        "jetons_foret",
        "jetons_gardien",
        "jetons_pares",
        "jetons_perdus",
        "jetons_reserve",
        "jetons_sortis",
        "pions_oubli",
        "pions_retires",
        "sommeil_arbres",
        "tour_zones",
        "zone_a",
        "zone_b",
        "zone_eveil",
        "zone_sommeil",
    )

    def __init__(self, config: GameConfig) -> None:
        n = config.n_players
        par_peuple = config.jeton_special and config.jeton_reserve == "PEUPLE"
        par_gardien = config.jeton_special and config.jeton_reserve == "GARDIEN"
        self.jetons_reserve: list[int] = [int(config.jetons_par_peuple) if par_peuple else 0] * n
        # Règle : chaque Carte Gardien de la table apporte ses jetons, posés sur elle
        self.jetons_gardien: dict[str, int] = (
            {
                t: int(config.jetons_par_gardien)
                for t in config.active_tiles
                if CATALOG_30_TILES[t].famille == FAMILLE_GARDIEN
            }
            if par_gardien
            else {}
        )
        self.jetons_sortis: list[int] = [0] * n
        self.jetons_perdus: list[int] = [0] * n
        self.jetons_foret: dict[tuple[int, int], list[str]] = {}
        self.jetons_pares: dict[tuple[int, int], list[str]] = {}
        self.pions_oubli: list[int] = list(config.pions_oubli) if config.pions_oubli is not None else []
        self.pions_retires: int = 0
        self.zone_a: int = 0
        self.zone_b: int = 0
        self.zone_eveil: int = 0
        self.zone_sommeil: int = 0
        self.eveil_arbres: int = 0
        self.sommeil_arbres: int = 0
        self.tour_zones: int = 0
        self.essai: EssaiState | None = (
            EssaiState() if config.presages_ouvrent or config.epargner_pion or config.cartes_remodelees else None
        )

    def clone(self) -> FinsState:
        st = object.__new__(FinsState)
        st.jetons_reserve = self.jetons_reserve.copy()
        st.jetons_gardien = self.jetons_gardien.copy()
        st.jetons_sortis = self.jetons_sortis.copy()
        st.jetons_perdus = self.jetons_perdus.copy()
        st.jetons_foret = {k: list(v) for k, v in self.jetons_foret.items()} if self.jetons_foret else {}
        st.jetons_pares = {k: list(v) for k, v in self.jetons_pares.items()} if self.jetons_pares else {}
        st.pions_oubli = self.pions_oubli.copy()
        st.pions_retires = self.pions_retires
        st.zone_a = self.zone_a
        st.zone_b = self.zone_b
        st.zone_eveil = self.zone_eveil
        st.zone_sommeil = self.zone_sommeil
        st.eveil_arbres = self.eveil_arbres
        st.sommeil_arbres = self.sommeil_arbres
        st.tour_zones = self.tour_zones
        st.essai = None if self.essai is None else self.essai.clone()
        return st

    def jetons_poses(self) -> set[str]:
        """Gardiens dont le jeton est posé en forêt ce tour-ci, paré ou non."""
        poses = {t for v in self.jetons_foret.values() for t in v} | {t for v in self.jetons_pares.values() for t in v}
        e = self.essai
        if e is not None and (e.perches or e.perches_pares):
            poses |= {t for _c, t in e.perches} | {t for _c, t in e.perches_pares}
        return poses

    def nb_jetons(self, secteur: int, rang: int) -> int:
        """Jetons spéciaux présents sur cette parcelle (chacun vaut 2 en défense)."""
        cle = (secteur, rang)
        return len(self.jetons_foret.get(cle, ())) + len(self.jetons_pares.get(cle, ()))

    def as_key(self) -> tuple[Any, ...]:
        return (
            tuple(self.jetons_reserve),
            tuple(sorted(self.jetons_gardien.items())),
            tuple(self.jetons_sortis),
            tuple(self.jetons_perdus),
            tuple(sorted((k, tuple(v)) for k, v in self.jetons_foret.items())),
            tuple(sorted((k, tuple(v)) for k, v in self.jetons_pares.items())),
            tuple(self.pions_oubli),
            self.zone_a,
            self.zone_b,
            self.zone_eveil,
            self.zone_sommeil,
            self.tour_zones,
            *(() if self.essai is None else (tuple(self.essai.to_obs()),)),
        )

    def to_obs(self) -> FinsObs:
        return FinsObs(
            jetons_reserve=tuple(self.jetons_reserve),
            jetons_gardien=tuple(sorted(self.jetons_gardien.items())),
            jetons_sortis=tuple(self.jetons_sortis),
            jetons_perdus=tuple(self.jetons_perdus),
            jetons_foret=tuple(sorted((k, tuple(v)) for k, v in self.jetons_foret.items())),
            jetons_pares=tuple(sorted((k, tuple(v)) for k, v in self.jetons_pares.items())),
            pions_oubli=tuple(self.pions_oubli),
            pions_retires=self.pions_retires,
            zone_a=self.zone_a,
            zone_b=self.zone_b,
            zone_eveil=self.zone_eveil,
            zone_sommeil=self.zone_sommeil,
            eveil_arbres=self.eveil_arbres,
            sommeil_arbres=self.sommeil_arbres,
            tour_zones=self.tour_zones,
            essai=None if self.essai is None else self.essai.to_obs(),
        )

    @classmethod
    def from_obs(cls, obs: FinsObs) -> FinsState:
        st = object.__new__(cls)
        st.jetons_reserve = list(obs.jetons_reserve)
        st.jetons_gardien = dict(obs.jetons_gardien)
        st.jetons_sortis = list(obs.jetons_sortis)
        st.jetons_perdus = list(obs.jetons_perdus)
        st.jetons_foret = {k: list(v) for k, v in obs.jetons_foret}
        st.jetons_pares = {k: list(v) for k, v in obs.jetons_pares}
        st.pions_oubli = list(obs.pions_oubli)
        st.pions_retires = int(obs.pions_retires)
        st.zone_a = int(obs.zone_a)
        st.zone_b = int(obs.zone_b)
        st.zone_eveil = int(obs.zone_eveil)
        st.zone_sommeil = int(obs.zone_sommeil)
        st.eveil_arbres = int(obs.eveil_arbres)
        st.sommeil_arbres = int(obs.sommeil_arbres)
        st.tour_zones = int(obs.tour_zones)
        st.essai = None if obs.essai is None else EssaiState(obs.essai)
        return st


def fins_en_jeu(config: GameConfig) -> bool:
    """Vrai si le jeton spécial, les pions Oubli ou le mini-plateau sont allumés."""
    return bool(config.jeton_special or config.pions_oubli is not None or config.mini_plateau)


@dataclass(frozen=True, slots=True)
class SeatDrawObs:
    seat: int
    peuple: str
    is_public: bool
    has_secret_draw: bool
    revealed_piece: BagPiece | None
    dice: tuple[int, ...]
    infiltre_returned_owner: int | None
    patron_drawn_this_turn: bool


@dataclass(frozen=True, slots=True)
class PlayerObservation:
    """Vue strictement filtrée et 100 % immuable d'un siège : zéro référence vers l'état interne."""

    observer_seat: int
    observer_peuple: str
    config: GameConfig
    tour: int
    etape: str
    wave: int
    paravents_ouverts: bool
    tisseur_actif_debut_tour: bool
    col_sombre: tuple[bool, ...]
    tactics: tuple[TacticFace, ...]
    rayons: tuple[RayonObs, ...]
    tiles: tuple[TileObs, ...]
    hands: tuple[int, ...]
    infiltre_absent_seats: tuple[bool, ...]
    patron_ray: int | None
    bag_count: int
    duel_en_reserve: bool
    tambour_en_reserve: bool
    reserve_pieges: int
    reserve_anneaux: int
    reserve_insectes: int
    seat_draws: tuple[SeatDrawObs, ...]
    own_drawn_piece: BagPiece | None
    own_dice: tuple[int, ...]
    own_wave1_playable: bool
    own_wave2_playable: bool
    public_history: tuple[str, ...]
    post_triomphe: bool = False
    veillee_au_bilan: bool = False  # Clairière : verdict public du Bilan de ce tour
    concertation_cursor: ConcertationCursor | None = None
    tentative_wave2: tuple[tuple[int, Any], ...] = ()
    own_extra_wave1_pawn: bool = False
    wave2_locked_seats: tuple[int, ...] = ()
    wave2_rights: tuple[bool, ...] = ()
    couches_par_secteur: tuple[int, ...] = ()
    central_card_id: str | None = None
    central_remaining: int | None = None
    central_initial_steps: int | None = None
    # Second Présage (option `deux_presages`) et compteur de palets retirés (option `eveil_seuil_palets`)
    central_bis_card_id: str | None = None
    central_bis_remaining: int | None = None
    central_bis_initial_steps: int | None = None
    palets_retires: int = 0
    # Protection du Gardien (option `protection_gardien`) : (tuile, siège, marqué) et (parcelle, nombre de protégés)
    protection: tuple[tuple[str, int, bool], ...] = ()
    proteges_foret: tuple[tuple[tuple[int, int], int], ...] = ()
    # Variante `marqueur_jusqu_a_parade` : marqueurs détenus par siège, et sièges des marqueurs posés par parcelle
    marqueurs: tuple[int, ...] = ()
    proteges_sieges: tuple[tuple[tuple[int, int], tuple[int, ...]], ...] = ()
    # Jeton spécial, pions Oubli et mini-plateau des fins anticipées (None tant que ces options sont éteintes)
    fins: FinsObs | None = None
    caiman_pos: tuple[int, int] | None = None
    candidat_matamata_pos: tuple[int, int] | None = None
    candidat_anaconda_machine: tuple[int, str] | None = None
    candidat_turn_cursor: TurnCursor | None = None
    candidat_machine_flags: tuple[tuple[tuple[int, str], tuple[str, ...]], ...] = ()
    candidat_parcel_bonus: tuple[tuple[tuple[int, int], int], ...] = ()
    surplus_debout: tuple[int, ...] = ()

    @property
    def secteurs(self) -> tuple[RayonObs, ...]:
        return self.rayons

    def tile(self, tile_id: str) -> TileObs:
        for t in self.tiles:
            if t.tile_id == tile_id:
                return t
        raise KeyError(f"Tuile {tile_id} absente de l'observation")

    def tactic_at(self, col_1_6: int) -> TacticFace:
        return self.tactics[col_1_6 - 1]


# Le jeu v1.0-rc5, d'avant « La Clairière aux Racines » : il reste jouable, pour comparer.
class OptionsDuJeuRc5(TypedDict):
    clairiere: bool
    tapir_clairiere: bool
    termitiere_clairiere: bool


JEU_RC5: OptionsDuJeuRc5 = {"clairiere": False, "tapir_clairiere": False, "termitiere_clairiere": False}


@lru_cache(maxsize=256)
def config_de_simulation(cfg: GameConfig) -> GameConfig:
    """Configuration des états que les joueurs simulés se construisent pour réfléchir.

    Avec la Clairière, une simulation se poursuit toujours après une fin anticipée, que la vraie
    partie s'arrête là ou qu'une campagne la prolonge : un bot décide ainsi de la même façon
    dans les deux cas. Dans le jeu v1.0-rc5, la configuration est rendue telle quelle.
    """
    if not cfg.clairiere or cfg.continue_after_triomphe:
        return cfg
    return dataclass_replace(cfg, continue_after_triomphe=True)


class GameState:
    """État mutable complet du moteur v1.0-rc1 S1."""

    def __init__(
        self,
        config: GameConfig,
        *,
        _empty: bool = False,
        record_journal: bool = False,
    ) -> None:
        self.config = config
        # La Clairière aux Racines : la Veillée était-elle formée au Bilan de ce tour ? C'est ce
        # verdict, et non l'état du plateau au Ménage, qui range les Mini-Tuiles occupées.
        self.veillee_au_bilan: bool = False
        self.surplus_debout: list[int] = [0] * config.n_players
        self.candidat_presage_atteint_tour7: bool = False
        self.candidat_arbres_avant_repousse: tuple[int, ...] | None = None
        self.candidat_souches_avant_repousse: tuple[int, ...] | None = None
        self.candidat_elig_presages_counters: dict[str, int] = {}
        self.candidat_assaut_presages_history: list[dict[str, dict[str, Any]]] = []
        if _empty:
            return

        n = config.n_players
        self.tour: int = 1
        self.etape: str = "1_ECOUTE"
        self.wave: int = 0
        self.paravents_ouverts: bool = False
        self.tisseur_actif_debut_tour: bool = False
        self.col_sombre: list[bool] = [False] * TRACK_LEN

        init_trees: tuple[int, ...] = (
            config.chiffres_graves
            if (
                config.profil_piste == "1-1-2-3-4"
                and config.chiffres_graves != DEFAULT_CHIFFRES_GRAVES
            )
            else config.parcel_trees
        )
        self.rayons: list[RayonState] = []
        for seat, peuple in enumerate(config.peuples):
            parcelles = [
                ParcelState(
                    rang=r,
                    chiffre_grave=init_trees[r - 1],
                    arbres_debout=init_trees[r - 1],
                    souches=0,
                    defenseurs=[],
                )
                for r in range(1, 6)
            ]
            abat = MachineState(
                peuple=peuple, mtype=MACHINE_ABATTEUSE, pos=config.start_abatteuse
            )
            bull = MachineState(
                peuple=peuple, mtype=MACHINE_BULLDOZER, pos=config.start_bulldozer
            )
            self.rayons.append(
                RayonState(
                    seat=seat,
                    peuple=peuple,
                    parcelles=parcelles,
                    abatteuse=abat,
                    bulldozer=bull,
                )
            )

        self.tiles: dict[str, TileState] = {
            tid: TileState(tile_id=tid) for tid in config.active_tiles
        }
        for tid in config.gardiens_deja_batis:
            if tid in self.tiles:
                self.tiles[tid].status = STATUS_ACTIF

        self.bag: list[BagPiece] = []
        for seat in config.universal_seats:
            p = config.peuples[seat]
            self.bag.append(machine_piece(p, MACHINE_ABATTEUSE))
            self.bag.append(machine_piece(p, MACHINE_BULLDOZER))
        self.bag.append(PATRON_PIECE)

        self._fast_sim: bool = False
        self.hands: list[int] = [0] * n if config.no_defenders_mode else [2] * n
        self.infiltre_in_bag: list[bool] = [False] * n
        self.wave1_available: list[bool] = [False] * n
        self.wave2_available: list[bool] = [False] * n
        self.patron_ray: int | None = None
        self.duel_en_reserve: bool = PEUPLE_MAMMIFERES in config.peuples
        self.tambour_en_reserve: bool = PEUPLE_HUMAINS in config.peuples
        self.reserve_pieges: int = config._expected_piege
        self.reserve_anneaux: int = 3 if PEUPLE_ENTITES in config.peuples else 0
        self.reserve_insectes: int = 5 if PEUPLE_INSECTES in config.peuples else 0

        # Dotations et fondations initiales (§1.6 — zéro Tour 0)
        sr = config.seat_of(PEUPLE_REPTILES)
        if sr is not None:
            if config.parcelle_init_piege_reptiles is not None:
                p_trap = self.rayons[sr].parcel(config.parcelle_init_piege_reptiles)
                if not p_trap.piege:
                    p_trap.piege = True
                    self.reserve_pieges -= 1
            else:
                for k in range(config.dotation_pieges_poses):
                    p_trap = self.rayons[sr].parcel(min(5, config.start_abatteuse + 1 + k))
                    if not p_trap.piege:
                        p_trap.piege = True
                        self.reserve_pieges -= 1
        se = config.seat_of(PEUPLE_ENTITES)
        if se is not None:
            self.rayons[se].abatteuse.anneaux = config.dotation_anneaux_poses
            self.reserve_anneaux -= config.dotation_anneaux_poses
        si = config.seat_of(PEUPLE_INSECTES)
        if si is not None:
            if config.parcelles_init_insectes is not None:
                for p_rang_ins in config.parcelles_init_insectes:
                    self.rayons[si].parcel(p_rang_ins).insectes += 1
                    self.reserve_insectes -= 1
            else:
                if (
                    config.ruleset_profile == RULESET_PROFILE_CANDIDAT
                    and config.difficulty == "NORMAL"
                ):
                    self.rayons[si].parcel(min(5, config.start_abatteuse + 1)).insectes += 1
                    self.reserve_insectes -= 1
                else:
                    nb_ins_poses = (
                        2 if config.insectes_depart_2 else config.dotation_insectes_poses
                    )
                    for k in range(nb_ins_poses):
                        self.rayons[si].parcel(min(5, config.start_abatteuse + k)).insectes += 1
                        self.reserve_insectes -= 1

        self.seat_draws: list[SeatDrawState] = [SeatDrawState() for _ in range(n)]
        self.palets_retires: int = 0
        self.result: GameResult | None = None
        self.triomphe_snapshot: GameResult | None = None
        self.potential_repousse_score_at_triomphe: int | None = None
        self.ray_trees_at_triomphe: tuple[int, ...] | None = None
        self.ray_razed_at_triomphe: tuple[bool, ...] | None = None
        self.metrics: GameMetrics = GameMetrics()
        self.metrics_at_triomphe: GameMetrics | None = None
        self.clause_counters_at_triomphe: dict[str, int] | None = None
        self.concertation_cursor: ConcertationCursor | None = None
        self.turn_cursor: TurnCursor | None = None
        # État spécifique au châssis candidat v1_0_candidat
        self.couches: list[int] = [0] * n
        self.surplus_debout: list[int] = [0] * n
        self.central_track: Any = None
        self.central_track_bis: Any = None
        self.palets_retires: int = 0
        self.protection: dict[str, tuple[int, bool]] = {}
        self.proteges_foret: dict[tuple[int, int], int] = {}
        self.marqueurs: list[int] = [0] * n
        self.proteges_sieges: dict[tuple[int, int], list[int]] = {}
        self.fins: FinsState | None = FinsState(config) if fins_en_jeu(config) else None
        self.fact_journal: Any = None
        self.candidat_machine_flags: dict[tuple[int, str], set[str]] = {}
        self.candidat_parcel_bonus: dict[tuple[int, int], int] = {}
        self.candidat_coupes_rases: int = 0
        self.caiman_pos: tuple[int, int] | None = None
        self.candidat_matamata_pos: tuple[int, int] | None = None
        self.candidat_anaconda_machine: tuple[int, str] | None = None
        self.candidat_decompte_bonus: int = 0
        self.candidat_suppress_central_stop: bool = False
        self.candidat_pending_projection: GameState | None = None
        self.projected_t7_result: GameResult | None = None
        self.projected_t7_metrics: GameMetrics | None = None
        self.projected_t7_ray_trees: tuple[int, ...] | None = None
        self.projected_t7_ray_razed: tuple[bool, ...] | None = None
        if record_journal and config.ruleset_profile == RULESET_PROFILE_CANDIDAT:
            self._init_fact_journal_if_enabled()
        self.clause_counters: dict[str, int] = {k: 0 for k in CLAUSE_KEYS}
        self.public_history: list[str] = []
        self.log: list[str] = []

    def _init_fact_journal_if_enabled(self) -> None:
        if self._fast_sim:
            return
        from engine.fact_journal import FactJournal

        self.fact_journal = FactJournal(
            ruleset_profile=self.config.ruleset_profile,
            peuples=self.config.peuples,
            difficulty=self.config.difficulty,
        )

    def inc_clause(self, key: str, delta: int = 1) -> None:
        if not self._fast_sim and self.config.track_clauses:
            self.clause_counters[key] = self.clause_counters.get(key, 0) + delta

    def record_event(self, msg: str, *, public: bool = False) -> None:
        if self._fast_sim:
            return
        if self.config.record_log:
            self.log.append(msg)
        if public:
            self.public_history.append(msg)

    def add_phys_op(self, step_idx: int, count: int = 1) -> None:
        if self._fast_sim or not self.config.track_metrics or count == 0:
            return
        m = self.metrics
        m.phys_ops += count
        m.phys_ops_by_step[step_idx] += count

    def add_bga_simul_pause(self, step_idx: int, count: int = 1) -> None:
        if self._fast_sim or not self.config.track_metrics or count == 0:
            return
        m = self.metrics
        m.bga_pauses += count
        m.bga_pauses_by_step[step_idx] += count

    def reset_bga_seq_actor(self) -> None:
        if self._fast_sim or not self.config.track_metrics:
            return
        self.metrics._last_seq_actor = None

    def add_bga_seq_pause(
        self, step_idx: int, actor_seat: int, n_options: int, tile_id: str = ""
    ) -> None:
        if self._fast_sim or not self.config.track_metrics or n_options < 2:
            return
        m = self.metrics
        if m._last_seq_actor != actor_seat:
            m.bga_pauses += 1
            m.bga_pauses_by_step[step_idx] += 1
            m._last_seq_actor = actor_seat
            if tile_id:
                m.bga_pauses_by_tile[tile_id] = m.bga_pauses_by_tile.get(tile_id, 0) + 1

    def record_tile_built(self, tile_id: str) -> None:
        if self._fast_sim or not self.config.track_metrics:
            return
        m = self.metrics
        m.tiles_built += 1
        m.tile_built_turn.setdefault(tile_id, self.tour)
        if 1 <= self.tour <= 7:
            m.builds_by_turn[self.tour - 1] += 1

    def record_assaut_pause(
        self, request_id: int, seat: int, context: str, n_options: int
    ) -> None:
        if self._fast_sim or not self.config.track_metrics:
            return
        m = self.metrics
        valid = (
            isinstance(request_id, int)
            and request_id >= 1
            and isinstance(seat, int)
            and 0 <= seat < self.config.n_players
            and bool(context)
            and isinstance(n_options, int)
            and n_options >= 2
        )
        m.bga_assaut_pauses += 1
        if valid:
            m.bga_assaut_pause_requests.append((request_id, seat, context, n_options))
        else:
            m.bga_assaut_invalid_pauses += 1

    def record_tile_rooted(self, tile_id: str, reason: str = "") -> None:
        if self._fast_sim or not self.config.track_metrics:
            return
        m = self.metrics
        if tile_id not in m.tile_rooted_turn:
            m.tile_rooted_turn[tile_id] = self.tour
        if reason and tile_id not in m.tile_rooted_reason:
            m.tile_rooted_reason[tile_id] = reason

    def record_tile_activation(self, tile_id: str, count: int = 1) -> None:
        if self._fast_sim or not self.config.track_metrics or count == 0:
            return
        m = self.metrics
        m.tile_activations[tile_id] = m.tile_activations.get(tile_id, 0) + count

    def record_tile_bag_entry(self, tile_id: str, count: int = 1) -> None:
        if self._fast_sim or not self.config.track_metrics or count == 0:
            return
        m = self.metrics
        m.tile_bag_entries[tile_id] = m.tile_bag_entries.get(tile_id, 0) + count

    def tactic_at(self, col_1_6: int) -> TacticFace:
        clair, sombre = self.config._tactic_faces[col_1_6 - 1]
        return sombre if self.col_sombre[col_1_6 - 1] else clair

    def tile_free_places(self, tile_id: str) -> int:
        ts = self.tiles[tile_id]
        td = CATALOG_30_TILES[tile_id]
        if ts.status == STATUS_EN_REPOUSSE:
            if td.famille == FAMILLE_REVE or ts.repousse_epuisee:
                return 0
            if self.config.clairiere and not self.clairiere_ouverte():
                return 0
            return max(0, 1 - len(ts.occupants))
        if self.config.ruleset_profile == RULESET_PROFILE_CANDIDAT:
            if ts.status == STATUS_EN_REPOUSSE or ts.in_bag:
                return 0
            if ts.status == STATUS_A_CONSTRUIRE:
                cap = 2
            else:
                from engine.catalog_candidat import candidat_places_en_jeu

                cap = candidat_places_en_jeu(tile_id, self.config)
                if cap == 0:
                    return 0
            if td.famille == FAMILLE_REVE:
                used = len(ts.occupants)
            else:
                used = len(ts.occupants) + (1 if ts.tambour else 0)
            return max(0, cap - used)
        if ts.status == STATUS_A_CONSTRUIRE:
            cap = 2
        elif td.famille == FAMILLE_NID:
            return 0
        elif td.famille == FAMILLE_REVE:
            cap = 2
        else:
            # Gardien ACTIF
            if td.is_reflex_gardien:
                return 0
            if ts.in_bag:
                return 0
            if ts.lent_mini_to_seat is not None:
                return 0
            if tile_id == "#07" and self.config.tapir_clairiere:
                # Nouveau Tapir : effet continu, aucune place de Défenseur tant qu'il est Actif
                return 0
            if tile_id == "#10" and ts.matamata_pos is not None:
                return 0
            if tile_id == "#09" and ts.anaconda_captive_piece is not None:
                return 0
            cap = 2
        if td.famille == FAMILLE_REVE and self.config.tambour_appel:
            used = len(ts.occupants)
        else:
            used = len(ts.occupants) + (1 if ts.tambour else 0)
        return max(0, cap - used)

    def clairiere_ouverte(self) -> bool:
        """La Clairière accueille des Veilleurs tant qu'il reste une case Tactique claire (et, pour le
        témoin, dès que assez de cases sont sombres)."""
        sombres = sum(1 for c in self.col_sombre if c)
        return sombres < len(self.col_sombre) and sombres >= self.config.clairiere_cases_sombres_min

    def veilleurs(self) -> list[int]:
        """Sièges des pions qui veillent, un par pion (sur une Mini-Tuile Enracinée)."""
        return [
            s
            for tid in self.config.active_tiles
            if self.tiles[tid].status == STATUS_EN_REPOUSSE
            and CATALOG_30_TILES[tid].famille in (FAMILLE_GARDIEN, FAMILLE_NID)
            for s in self.tiles[tid].occupants
        ]

    def joueurs_qui_veillent(self) -> set[int]:
        """Joueurs comptés dans la Veillée : ceux qui ont un Veilleur, et les Mammifères quand le
        nouveau Tapir est Actif et qu'un vrai pion veille déjà."""
        joueurs = set(self.veilleurs())
        if joueurs and self.config.tapir_clairiere and self.is_tile_power_active("#07"):
            mammiferes = self.config.seat_of(PEUPLE_MAMMIFERES)
            if mammiferes is not None:
                joueurs.add(mammiferes)
        return joueurs

    def veillee_formee(self) -> bool:
        """Plus de la moitié des joueurs veillent."""
        return len(self.joueurs_qui_veillent()) > self.config.n_players // 2

    def fin_prononcee_ici(self) -> bool:
        """Une fin anticipée a été prononcée dans cet état, ou dans l'état dont il est la copie.

        Faux pour un état reconstruit depuis une observation d'après fin : il ne porte qu'un
        rappel de la fin antérieure, sans son décompte.
        """
        return (
            self.triomphe_snapshot is not None
            and self.potential_repousse_score_at_triomphe is not None
        )

    def is_tile_eligible_for_defender(self, tile_id: str) -> bool:
        if self.config.ruleset_profile == RULESET_PROFILE_CANDIDAT:
            ts = self.tiles[tile_id]
            if ts.status == STATUS_EN_REPOUSSE or ts.in_bag:
                return False
            if ts.status == STATUS_A_CONSTRUIRE:
                return True
            from engine.catalog_candidat import candidat_places_en_jeu

            return candidat_places_en_jeu(tile_id, self.config) == 2
        return self.tile_free_places(tile_id) >= 1

    def reve_at(self, col_1_6: int) -> str | None:
        for tid, ts in self.tiles.items():
            if ts.status == STATUS_ACTIF and ts.reve_col == col_1_6:
                return tid
        return None

    def is_tile_active(self, tile_id: str) -> bool:
        ts = self.tiles.get(tile_id)
        return ts is not None and ts.status == STATUS_ACTIF

    def is_tile_active_on_ray(self, tile_id: str, seat: int) -> bool:
        if not self.is_tile_active(tile_id):
            return False
        return seat in self.config.tile_frontier_seats(tile_id)

    def is_tile_power_active(self, tile_id: str) -> bool:
        return self.is_tile_active(tile_id) and not self.config.is_tile_neutralized(
            tile_id
        )

    def is_tile_power_active_on_ray(self, tile_id: str, seat: int) -> bool:
        return self.is_tile_active_on_ray(
            tile_id, seat
        ) and not self.config.is_tile_neutralized(tile_id)

    def total_arbres(self) -> int:
        return sum(r.total_arbres() for r in self.rayons)

    def total_souches(self) -> int:
        return sum(r.total_souches() for r in self.rayons)

    def total_insectes_en_foret(self) -> int:
        return sum(p.insectes for r in self.rayons for p in r.parcelles)

    def total_pieges_en_foret(self) -> int:
        return sum(1 for r in self.rayons for p in r.parcelles if p.piege)

    def count_rooted_by_family(self) -> tuple[int, int, int]:
        g_rep = r_rep = n_rep = 0
        for tid in self.config.active_tiles:
            if self.tiles[tid].status == STATUS_EN_REPOUSSE:
                fam = CATALOG_30_TILES[tid].famille
                if fam == FAMILLE_GARDIEN:
                    g_rep += 1
                elif fam == FAMILLE_REVE:
                    r_rep += 1
                elif fam == FAMILLE_NID:
                    n_rep += 1
        return g_rep, r_rep, n_rep

    def machine_of(self, seat: int, mtype: str) -> MachineState:
        return self.rayons[seat].machine(mtype)

    def make_observations_for_seats(
        self, seats: Sequence[int]
    ) -> dict[int, PlayerObservation]:
        """Construit en une passe le plateau public immuable puis filtre la vue par siège."""
        if not seats:
            return {}
        cfg = self.config
        peuples = cfg.peuples
        n = len(peuples)
        rayons_list: list[RayonObs] = []
        for r in self.rayons:
            p_list: list[ParcelObs] = []
            tot_a = 0
            tot_s = 0
            dr: int | None = None
            for p in r.parcelles:
                pa = p.arbres_debout
                ps = p.souches
                tot_a += pa
                tot_s += ps
                if (pa + ps) >= 1 and not p.matamata_couvre:
                    dr = p.rang
                p_list.append(
                    ParcelObs(
                        rang=p.rang,
                        chiffre_grave=p.chiffre_grave,
                        arbres_debout=pa,
                        souches=ps,
                        defenseurs=tuple(p.defenseurs),
                        duel=p.duel,
                        piege=p.piege,
                        insectes=p.insectes,
                        nid_id=p.nid_id,
                        matamata_couvre=p.matamata_couvre,
                        nids=tuple(p.nids),
                    )
                )
            ab = r.abatteuse
            bu = r.bulldozer
            rayons_list.append(
                RayonObs(
                    seat=r.seat,
                    peuple=r.peuple,
                    parcelles=tuple(p_list),
                    abatteuse=MachineObs(
                        peuple=ab.peuple,
                        mtype=ab.mtype,
                        pos=ab.pos,
                        retiree=ab.retiree,
                        anneaux=ab.anneaux,
                        track_col=ab.track_col,
                        captive_anaconda=ab.captive_anaconda,
                        jeton_boite=ab.jeton_boite,
                        couchee=ab.couchee,
                    ),
                    bulldozer=MachineObs(
                        peuple=bu.peuple,
                        mtype=bu.mtype,
                        pos=bu.pos,
                        retiree=bu.retiree,
                        anneaux=bu.anneaux,
                        track_col=bu.track_col,
                        captive_anaconda=bu.captive_anaconda,
                        jeton_boite=bu.jeton_boite,
                        couchee=bu.couchee,
                    ),
                    est_rase=r.est_rase,
                    jetons_percee=tuple(r.jetons_percee),
                    dernier_rempart=dr,
                    total_arbres=tot_a,
                    total_souches=tot_s,
                    couches=self.couches[r.seat],
                    surplus_debout=self.surplus_debout[r.seat],
                )
            )
        rayons_tup = tuple(rayons_list)

        tiles_dict = self.tiles
        tiles_list: list[TileObs] = []
        tile_free = self.tile_free_places
        for tid in cfg._active_tiles:
            ts = tiles_dict[tid]
            fp = tile_free(tid)
            tiles_list.append(
                TileObs(
                    tile_id=tid,
                    status=ts.status,
                    occupants=tuple(ts.occupants),
                    tambour=ts.tambour,
                    reve_col=ts.reve_col,
                    nid_pos=ts.nid_pos,
                    matamata_pos=ts.matamata_pos,
                    in_bag=ts.in_bag,
                    anaconda_captive_piece=ts.anaconda_captive_piece,
                    anaconda_has_piege=ts.anaconda_has_piege,
                    free_places=fp,
                    eligible_for_defender=(fp >= 1),
                    is_neutralized=(tid in cfg.neutralized_tiles),
                    drawn_by_seat=(ts.drawn_by_seat if self.paravents_ouverts else None),
                    vigil_pawn=ts.vigil_pawn,
                    lent_mini_to_seat=ts.lent_mini_to_seat,
                    lent_mini_in_hand=ts.lent_mini_in_hand,
                    lent_mini_loc=ts.lent_mini_loc,
                    repousse_epuisee=ts.repousse_epuisee,
                )
            )
        tiles_tup = tuple(tiles_list)

        parav_open = self.paravents_ouverts
        open_bound = cfg.open_paravents_bound
        tisseur = self.tisseur_actif_debut_tour
        seat_draws = self.seat_draws
        full_draw_obs: list[SeatDrawObs] = []
        public_draw_obs: list[SeatDrawObs] = []
        for s in range(n):
            sd = seat_draws[s]
            peuple_s = peuples[s]
            full_obs = SeatDrawObs(
                seat=s,
                peuple=peuple_s,
                is_public=True,
                has_secret_draw=False,
                revealed_piece=sd.drawn_piece,
                dice=sd.dice,
                infiltre_returned_owner=sd.infiltre_returned_owner,
                patron_drawn_this_turn=sd.patron_drawn_this_turn,
            )
            full_draw_obs.append(full_obs)
            if (
                parav_open
                or open_bound
                or (
                    tisseur and peuple_s in (PEUPLE_ENTITES, PEUPLE_INSECTES)
                )
            ):
                public_draw_obs.append(full_obs)
            else:
                # Paravent fermé : un infiltré rendu est public ; machine vs mini-tuile reste indiscernable
                public_draw_obs.append(
                    SeatDrawObs(
                        seat=s,
                        peuple=peuple_s,
                        is_public=(sd.infiltre_returned_owner is not None),
                        has_secret_draw=(sd.drawn_piece is not None),
                        revealed_piece=None,
                        dice=(),
                        infiltre_returned_owner=sd.infiltre_returned_owner,
                        patron_drawn_this_turn=sd.patron_drawn_this_turn,
                    )
                )

        col_s = self.col_sombre
        col_sombre_tup = tuple(col_s)
        faces = cfg._tactic_faces
        tactics_tup = (
            faces[0][1 if col_s[0] else 0],
            faces[1][1 if col_s[1] else 0],
            faces[2][1 if col_s[2] else 0],
            faces[3][1 if col_s[3] else 0],
            faces[4][1 if col_s[4] else 0],
            faces[5][1 if col_s[5] else 0],
        )
        hands_tup = tuple(self.hands)
        infiltre_tup = tuple(self.infiltre_in_bag)
        history_tup = tuple(self.public_history)
        bag_count = len(self.bag)
        tour = self.tour
        etape = self.etape
        wave = self.wave
        patron_ray = self.patron_ray
        duel_res = self.duel_en_reserve
        tamb_res = self.tambour_en_reserve
        res_pieges = self.reserve_pieges
        res_anneaux = self.reserve_anneaux
        res_insectes = self.reserve_insectes
        w1_avail = self.wave1_available
        w2_avail = self.wave2_available
        post_triomphe = self.triomphe_snapshot is not None
        cursor = self.concertation_cursor

        cand_flags_tup: tuple[tuple[tuple[int, str], tuple[str, ...]], ...] = ()
        cand_bonus_tup: tuple[tuple[tuple[int, int], int], ...] = ()
        is_cand_open = parav_open and cfg.ruleset_profile == RULESET_PROFILE_CANDIDAT
        if is_cand_open:
            cand_flags_tup = tuple(
                sorted(
                    (k, tuple(sorted(v)))
                    for k, v in self.candidat_machine_flags.items()
                    if v
                )
            )
            cand_bonus_tup = tuple(sorted(self.candidat_parcel_bonus.items()))

        out: dict[int, PlayerObservation] = {}
        shared_public_tup = tuple(public_draw_obs)
        for observer_seat in seats:
            if observer_seat in out:
                continue
            sd_own = seat_draws[observer_seat]
            if full_draw_obs[observer_seat] is public_draw_obs[observer_seat]:
                draws_tup = shared_public_tup
            else:
                draws_tup = tuple(
                    full_draw_obs[s] if s == observer_seat else public_draw_obs[s]
                    for s in range(n)
                )
            cand_cur_obs: TurnCursor | None = None
            if is_cand_open and self.turn_cursor is not None:
                cand_cur_obs = self.turn_cursor.clone()
                cand_cur_obs.w1_seats = ()
                cand_cur_obs.w1_subs = ()
                cand_cur_obs.w2_active_seats = ()
                cand_cur_obs.w2_subs = ()
                cand_cur_obs.w2_locked = ()
                cand_cur_obs.w2_final_subs = ()
                cand_cur_obs.refl_seats = ()
                if cand_cur_obs.stage == "CAND_STEP4_ACCALMIE":
                    cand_cur_obs.cand_acc_seats = (observer_seat,) + tuple(
                        s for s in cand_cur_obs.cand_acc_seats if s != observer_seat
                    )
                    cand_cur_obs.cand_acc_idx = 0
                    cand_cur_obs.cand_acc_subs = ()
                elif cand_cur_obs.stage == "CAND_STEP4_DERNIERE_ACCALMIE":
                    cand_cur_obs.cand_last_acc_seats = (observer_seat,) + tuple(
                        s for s in cand_cur_obs.cand_last_acc_seats if s != observer_seat
                    )
                    cand_cur_obs.cand_last_acc_idx = 0
                    cand_cur_obs.cand_acc_subs = ()
            obs_cfg = (
                dataclass_replace(cfg, hidden_neutralized_tiles=frozenset())
                if cfg.hidden_neutralized_tiles
                else cfg
            )
            out[observer_seat] = PlayerObservation(
                observer_seat=observer_seat,
                observer_peuple=peuples[observer_seat],
                config=obs_cfg,
                tour=tour,
                etape=etape,
                wave=wave,
                paravents_ouverts=parav_open,
                tisseur_actif_debut_tour=tisseur,
                col_sombre=col_sombre_tup,
                tactics=tactics_tup,
                rayons=rayons_tup,
                tiles=tiles_tup,
                hands=hands_tup,
                infiltre_absent_seats=infiltre_tup,
                patron_ray=patron_ray,
                bag_count=bag_count,
                duel_en_reserve=duel_res,
                tambour_en_reserve=tamb_res,
                reserve_pieges=res_pieges,
                reserve_anneaux=res_anneaux,
                reserve_insectes=res_insectes,
                seat_draws=draws_tup,
                own_drawn_piece=sd_own.drawn_piece,
                own_dice=sd_own.dice,
                own_wave1_playable=w1_avail[observer_seat],
                own_wave2_playable=w2_avail[observer_seat],
                wave2_rights=tuple(w2_avail) if etape == "2_POSE" else (),
                public_history=history_tup,
                post_triomphe=post_triomphe,
                veillee_au_bilan=self.veillee_au_bilan,
                concertation_cursor=cursor,
                own_extra_wave1_pawn=any(
                    ts.lent_mini_to_seat == observer_seat and ts.lent_mini_in_hand
                    for ts in tiles_dict.values()
                ),
                couches_par_secteur=tuple(self.couches),
                central_card_id=(
                    self.central_track.card_id
                    if (self.central_track is not None and not cfg.sans_arret_presage)
                    else None
                ),
                central_remaining=(
                    self.central_track.remaining
                    if (self.central_track is not None and not cfg.sans_arret_presage)
                    else None
                ),
                central_initial_steps=(
                    self.central_track.initial_steps
                    if (self.central_track is not None and not cfg.sans_arret_presage)
                    else None
                ),
                central_bis_card_id=(
                    self.central_track_bis.card_id
                    if (self.central_track_bis is not None and not cfg.sans_arret_presage)
                    else None
                ),
                central_bis_remaining=(
                    self.central_track_bis.remaining
                    if (self.central_track_bis is not None and not cfg.sans_arret_presage)
                    else None
                ),
                central_bis_initial_steps=(
                    self.central_track_bis.initial_steps
                    if (self.central_track_bis is not None and not cfg.sans_arret_presage)
                    else None
                ),
                palets_retires=self.palets_retires,
                protection=tuple(sorted((t, s, m) for t, (s, m) in self.protection.items())),
                proteges_foret=tuple(sorted(self.proteges_foret.items())),
                marqueurs=tuple(self.marqueurs),
                proteges_sieges=tuple(sorted((k, tuple(v)) for k, v in self.proteges_sieges.items())),
                fins=None if self.fins is None else self.fins.to_obs(),
                caiman_pos=self.caiman_pos,
                candidat_matamata_pos=self.candidat_matamata_pos,
                candidat_anaconda_machine=self.candidat_anaconda_machine,
                candidat_turn_cursor=cand_cur_obs,
                candidat_machine_flags=cand_flags_tup,
                candidat_parcel_bonus=cand_bonus_tup,
                surplus_debout=tuple(self.surplus_debout),
            )
        return out

    def make_observation(self, observer_seat: int) -> PlayerObservation:
        """Construit un instantané immuable et strictement cloisonné pour observer_seat."""
        return self.make_observations_for_seats((observer_seat,))[observer_seat]

    def _central_key(self) -> Any:
        """Clé des fins anticipées ; inchangée tant que le jeton, les pions Oubli et le mini-plateau sont éteints."""
        base_k = self._central_key_presages()
        return base_k if self.fins is None else (base_k, self.fins.as_key())

    def _central_key_presages(self) -> Any:
        """Clé de la ou des pistes de Présage ; inchangée tant que les options du remaniement sont éteintes."""
        base = None if self.central_track is None else self.central_track.as_key()
        if self.config.protection_gardien:
            bis_p = None if self.central_track_bis is None else self.central_track_bis.as_key()
            return (
                base,
                bis_p,
                self.palets_retires,
                tuple(sorted((t, s, m) for t, (s, m) in self.protection.items())),
                tuple(sorted(self.proteges_foret.items())),
                tuple(self.marqueurs),
                tuple(sorted((k, tuple(v)) for k, v in self.proteges_sieges.items())),
            )
        if self.central_track_bis is None and self.config.eveil_seuil_palets is None:
            return base
        bis = None if self.central_track_bis is None else self.central_track_bis.as_key()
        return (base, bis, self.palets_retires)

    def proteges_marques(self, seat: int) -> tuple[str, ...]:
        """Gardiens où ce siège a un Défenseur marqué « protégé », prêt à sortir."""
        return tuple(sorted(t for t, (s, m) in self.protection.items() if s == seat and m))

    def marqueurs_libres(self, seat: int) -> int:
        """Variante `marqueur_jusqu_a_parade` : marqueurs de ce siège pas encore posés en forêt ce tour-ci."""
        poses = sum(v.count(seat) for v in self.proteges_sieges.values())
        return max(0, self.marqueurs[seat] - poses)

    def jetons_speciaux_en_main(self, seat: int) -> tuple[str, ...]:
        """Option `jeton_special` : Gardiens dont ce siège tient le jeton (Défenseur en consigne, jeton pas encore posé)."""
        if self.fins is None:
            return ()
        poses = self.fins.jetons_poses()
        return tuple(sorted(t for t, (s, m) in self.protection.items() if s == seat and m and t not in poses))

    def jeton_special_disponible(self, seat: int, tile_id: str) -> bool:
        """Option `jeton_special` : un jeton attend-il le Défenseur que ce siège poserait en consigne sur ce Gardien ?"""
        fins = self.fins
        if fins is None:
            return False
        if self.config.jeton_reserve == "GARDIEN":
            return fins.jetons_gardien.get(tile_id, 0) > 0
        return fins.jetons_reserve[seat] - self.consignes_en_attente(seat) > 0

    def consignes_en_attente(self, seat: int) -> int:
        """Option `jeton_special` : Défenseurs de ce siège posés ce tour-ci sur un Gardien, jeton pas encore pris."""
        return sum(1 for s, m in self.protection.values() if s == seat and not m)

    def pions_proteges(self, seat: int) -> int:
        """Nombre de Défenseurs de ce siège posés sur un emplacement de protection."""
        return sum(1 for s, _m in self.protection.values() if s == seat)

    def clone(self) -> GameState:
        st = GameState(self.config, _empty=True)
        st._fast_sim = self._fast_sim
        st.tour = self.tour
        st.etape = self.etape
        st.wave = self.wave
        st.paravents_ouverts = self.paravents_ouverts
        st.tisseur_actif_debut_tour = self.tisseur_actif_debut_tour
        st.col_sombre = list(self.col_sombre)
        st.rayons = [r.clone() for r in self.rayons]
        st.tiles = {tid: ts.clone() for tid, ts in self.tiles.items()}
        st.bag = list(self.bag)
        st.hands = list(self.hands)
        st.infiltre_in_bag = list(self.infiltre_in_bag)
        st.wave1_available = list(self.wave1_available)
        st.wave2_available = list(self.wave2_available)
        st.patron_ray = self.patron_ray
        st.duel_en_reserve = self.duel_en_reserve
        st.tambour_en_reserve = self.tambour_en_reserve
        st.reserve_pieges = self.reserve_pieges
        st.reserve_anneaux = self.reserve_anneaux
        st.reserve_insectes = self.reserve_insectes
        st.seat_draws = [sd.clone() for sd in self.seat_draws]
        st.palets_retires = self.palets_retires
        st.protection = dict(self.protection)
        st.proteges_foret = dict(self.proteges_foret)
        st.marqueurs = list(self.marqueurs)
        st.proteges_sieges = {k: list(v) for k, v in self.proteges_sieges.items()}
        st.fins = None if self.fins is None else self.fins.clone()
        st.result = self.result
        st.veillee_au_bilan = self.veillee_au_bilan
        st.triomphe_snapshot = self.triomphe_snapshot
        st.potential_repousse_score_at_triomphe = (
            self.potential_repousse_score_at_triomphe
        )
        st.ray_trees_at_triomphe = self.ray_trees_at_triomphe
        st.ray_razed_at_triomphe = self.ray_razed_at_triomphe
        st.concertation_cursor = self.concertation_cursor
        st.turn_cursor = None if self.turn_cursor is None else self.turn_cursor.clone()
        st.couches = list(self.couches)
        st.surplus_debout = list(self.surplus_debout)
        st.central_track = (
            None if self.central_track is None else self.central_track.clone()
        )
        st.central_track_bis = (
            None if self.central_track_bis is None else self.central_track_bis.clone()
        )
        st.palets_retires = self.palets_retires
        st.protection = dict(self.protection)
        st.proteges_foret = dict(self.proteges_foret)
        st.marqueurs = list(self.marqueurs)
        st.proteges_sieges = {k: list(v) for k, v in self.proteges_sieges.items()}
        st.fins = None if self.fins is None else self.fins.clone()
        st.fact_journal = None
        st.candidat_machine_flags = {
            k: set(v) for k, v in self.candidat_machine_flags.items()
        }
        st.candidat_parcel_bonus = dict(self.candidat_parcel_bonus)
        st.candidat_coupes_rases = self.candidat_coupes_rases
        st.caiman_pos = self.caiman_pos
        st.candidat_matamata_pos = self.candidat_matamata_pos
        st.candidat_anaconda_machine = self.candidat_anaconda_machine
        st.candidat_decompte_bonus = self.candidat_decompte_bonus
        st.candidat_suppress_central_stop = self.candidat_suppress_central_stop
        st.candidat_pending_projection = None
        st.projected_t7_result = self.projected_t7_result
        st.projected_t7_metrics = (
            self.projected_t7_metrics.clone()
            if (not self._fast_sim and self.projected_t7_metrics is not None)
            else None
        )
        st.projected_t7_ray_trees = self.projected_t7_ray_trees
        st.projected_t7_ray_razed = self.projected_t7_ray_razed
        st.candidat_presage_atteint_tour7 = self.candidat_presage_atteint_tour7
        st.candidat_arbres_avant_repousse = self.candidat_arbres_avant_repousse
        st.candidat_souches_avant_repousse = self.candidat_souches_avant_repousse
        st.candidat_elig_presages_counters = (
            dict(self.candidat_elig_presages_counters) if not self._fast_sim else {}
        )
        st.candidat_assaut_presages_history = (
            [dict(x) for x in self.candidat_assaut_presages_history]
            if not self._fast_sim
            else []
        )
        if self._fast_sim:
            st.metrics = _INERT_METRICS
            st.metrics_at_triomphe = None
            st.clause_counters_at_triomphe = None
            st.clause_counters = _EMPTY_DICT_STR_INT
            st.public_history = _EMPTY_LIST_STR
            st.log = _EMPTY_LIST_STR
        else:
            st.metrics = self.metrics.clone()
            st.metrics_at_triomphe = (
                self.metrics_at_triomphe.clone()
                if self.metrics_at_triomphe is not None
                else None
            )
            st.clause_counters_at_triomphe = (
                dict(self.clause_counters_at_triomphe)
                if self.clause_counters_at_triomphe is not None
                else None
            )
            st.clause_counters = dict(self.clause_counters)
            st.public_history = list(self.public_history)
            st.log = list(self.log)
        return st

    def clone_fast(self) -> GameState:
        """Clone ultra-léger réservé aux simulations internes (désactive journaux, clauses et métriques)."""
        st = object.__new__(GameState)
        st.config = self.config
        st._fast_sim = True
        st.tour = self.tour
        st.etape = self.etape
        st.wave = self.wave
        st.paravents_ouverts = self.paravents_ouverts
        st.tisseur_actif_debut_tour = self.tisseur_actif_debut_tour
        st.col_sombre = self.col_sombre.copy()
        st.rayons = [r.clone() for r in self.rayons]
        st.tiles = {tid: ts.clone() for tid, ts in self.tiles.items()}
        st.bag = self.bag.copy()
        st.hands = self.hands.copy()
        st.infiltre_in_bag = self.infiltre_in_bag.copy()
        st.wave1_available = self.wave1_available.copy()
        st.wave2_available = self.wave2_available.copy()
        st.patron_ray = self.patron_ray
        st.duel_en_reserve = self.duel_en_reserve
        st.tambour_en_reserve = self.tambour_en_reserve
        st.reserve_pieges = self.reserve_pieges
        st.reserve_anneaux = self.reserve_anneaux
        st.reserve_insectes = self.reserve_insectes
        st.seat_draws = [sd.clone() for sd in self.seat_draws]
        st.palets_retires = self.palets_retires
        st.protection = dict(self.protection)
        st.proteges_foret = dict(self.proteges_foret)
        st.marqueurs = list(self.marqueurs)
        st.proteges_sieges = {k: list(v) for k, v in self.proteges_sieges.items()}
        st.fins = None if self.fins is None else self.fins.clone()
        st.result = self.result
        st.veillee_au_bilan = self.veillee_au_bilan
        st.triomphe_snapshot = self.triomphe_snapshot
        st.potential_repousse_score_at_triomphe = (
            self.potential_repousse_score_at_triomphe
        )
        st.ray_trees_at_triomphe = self.ray_trees_at_triomphe
        st.ray_razed_at_triomphe = self.ray_razed_at_triomphe
        st.concertation_cursor = self.concertation_cursor
        st.turn_cursor = None if self.turn_cursor is None else self.turn_cursor.clone()
        st.couches = self.couches.copy()
        st.surplus_debout = self.surplus_debout.copy()
        st.central_track = (
            None if self.central_track is None else self.central_track.clone()
        )
        st.central_track_bis = (
            None if self.central_track_bis is None else self.central_track_bis.clone()
        )
        st.palets_retires = self.palets_retires
        st.protection = dict(self.protection)
        st.proteges_foret = dict(self.proteges_foret)
        st.marqueurs = list(self.marqueurs)
        st.proteges_sieges = {k: list(v) for k, v in self.proteges_sieges.items()}
        st.fins = None if self.fins is None else self.fins.clone()
        st.fact_journal = None
        st.candidat_machine_flags = (
            {k: set(v) for k, v in self.candidat_machine_flags.items()}
            if self.candidat_machine_flags
            else {}
        )
        st.candidat_parcel_bonus = (
            self.candidat_parcel_bonus.copy() if self.candidat_parcel_bonus else {}
        )
        st.candidat_coupes_rases = self.candidat_coupes_rases
        st.caiman_pos = self.caiman_pos
        st.candidat_matamata_pos = self.candidat_matamata_pos
        st.candidat_anaconda_machine = self.candidat_anaconda_machine
        st.candidat_decompte_bonus = self.candidat_decompte_bonus
        st.candidat_suppress_central_stop = self.candidat_suppress_central_stop
        st.candidat_pending_projection = None
        st.projected_t7_result = self.projected_t7_result
        st.projected_t7_metrics = None
        st.projected_t7_ray_trees = self.projected_t7_ray_trees
        st.projected_t7_ray_razed = self.projected_t7_ray_razed
        st.candidat_presage_atteint_tour7 = self.candidat_presage_atteint_tour7
        st.candidat_arbres_avant_repousse = self.candidat_arbres_avant_repousse
        st.candidat_souches_avant_repousse = self.candidat_souches_avant_repousse
        st.candidat_elig_presages_counters = _EMPTY_DICT_STR_INT
        st.candidat_assaut_presages_history = []
        st.metrics = _INERT_METRICS
        st.metrics_at_triomphe = None
        st.clause_counters_at_triomphe = None
        st.clause_counters = _EMPTY_DICT_STR_INT
        st.public_history = _EMPTY_LIST_STR
        st.log = _EMPTY_LIST_STR
        return st

    def fast_board_key(self) -> tuple[Any, ...]:
        """Clé immuable rapide du plateau mécanique et du curseur pour déduplication en recherche."""
        tiles = self.tiles
        is_cand = self.config.ruleset_profile == RULESET_PROFILE_CANDIDAT
        return (
            self.tour,
            self.etape,
            self.concertation_cursor,
            None if self.turn_cursor is None else self.turn_cursor.as_key(),
            *(
                (
                    tuple(self.couches),
                    tuple(self.surplus_debout),
                    self._central_key(),
                    tuple(
                        sorted(
                            (k, tuple(sorted(v)))
                            for k, v in self.candidat_machine_flags.items()
                            if v
                        )
                    ),
                    tuple(sorted(self.candidat_parcel_bonus.items())),
                    self.caiman_pos,
                    self.candidat_matamata_pos,
                    self.candidat_anaconda_machine,
                )
                if is_cand
                else ()
            ),
            tuple(self.hands),
            tuple(self.infiltre_in_bag),
            self.patron_ray,
            self.duel_en_reserve,
            self.tambour_en_reserve,
            self.reserve_pieges,
            self.reserve_anneaux,
            self.reserve_insectes,
            self.palets_retires,
            tuple(
                (
                    r.abatteuse.pos,
                    r.abatteuse.retiree,
                    r.abatteuse.anneaux,
                    r.abatteuse.track_col,
                    r.abatteuse.captive_anaconda,
                    r.abatteuse.jeton_boite,
                    r.abatteuse.couchee,
                    r.bulldozer.pos,
                    r.bulldozer.retiree,
                    r.bulldozer.anneaux,
                    r.bulldozer.track_col,
                    r.bulldozer.captive_anaconda,
                    r.bulldozer.jeton_boite,
                    r.bulldozer.couchee,
                    len(r.jetons_percee),
                    tuple(
                        (
                            p.arbres_debout,
                            p.souches,
                            tuple(sorted(p.defenseurs)),
                            p.duel,
                            p.piege,
                            p.insectes,
                            tuple(sorted(p.nids)) if is_cand else p.nid_id,
                            p.matamata_couvre,
                        )
                        for p in r.parcelles
                    ),
                )
                for r in self.rayons
            ),
            tuple(
                (
                    tiles[tid].status,
                    tuple(sorted(tiles[tid].occupants)),
                    tiles[tid].tambour,
                    tiles[tid].reve_col,
                    tiles[tid].nid_pos,
                    tiles[tid].matamata_pos,
                    tiles[tid].in_bag,
                    tiles[tid].drawn_by_seat,
                    (
                        cp.piece_id
                        if (cp := tiles[tid].anaconda_captive_piece) is not None
                        else -1
                    ),
                    tiles[tid].anaconda_has_piege,
                    tiles[tid].vigil_pawn,
                    tiles[tid].lent_mini_to_seat,
                    tiles[tid].lent_mini_in_hand,
                    tiles[tid].lent_mini_loc,
                    tiles[tid].repousse_epuisee,
                )
                for tid in self.config._active_tiles
            ),
        )

    def canonical_snapshot(self) -> tuple[Any, ...]:
        """Représentation immuable complète pour comparaison stricte bit-à-bit."""
        is_cand = self.config.ruleset_profile == RULESET_PROFILE_CANDIDAT
        return (
            self.tour,
            self.etape,
            self.wave,
            self.paravents_ouverts,
            self.tisseur_actif_debut_tour,
            tuple(self.col_sombre),
            tuple(
                (
                    r.est_rase,
                    tuple(r.jetons_percee),
                    (
                        r.abatteuse.pos,
                        r.abatteuse.retiree,
                        r.abatteuse.anneaux,
                        r.abatteuse.track_col,
                        r.abatteuse.captive_anaconda,
                        r.abatteuse.jeton_boite,
                        *((True,) if r.abatteuse.couchee else ()),
                    ),
                    (
                        r.bulldozer.pos,
                        r.bulldozer.retiree,
                        r.bulldozer.anneaux,
                        r.bulldozer.track_col,
                        r.bulldozer.captive_anaconda,
                        r.bulldozer.jeton_boite,
                        *((True,) if r.bulldozer.couchee else ()),
                    ),
                    tuple(
                        (
                            p.arbres_debout,
                            p.souches,
                            tuple(sorted(p.defenseurs)),
                            p.duel,
                            p.piege,
                            p.insectes,
                            tuple(sorted(p.nids)) if is_cand else p.nid_id,
                            p.matamata_couvre,
                        )
                        for p in r.parcelles
                    ),
                )
                for r in self.rayons
            ),
            tuple(
                (
                    tid,
                    self.tiles[tid].status,
                    tuple(sorted(self.tiles[tid].occupants)),
                    self.tiles[tid].tambour,
                    self.tiles[tid].reve_col,
                    self.tiles[tid].nid_pos,
                    self.tiles[tid].matamata_pos,
                    self.tiles[tid].in_bag,
                    self.tiles[tid].drawn_by_seat,
                    self.tiles[tid].anaconda_captive_piece,
                    self.tiles[tid].anaconda_has_piege,
                    self.tiles[tid].vigil_pawn,
                    self.tiles[tid].lent_mini_to_seat,
                    self.tiles[tid].lent_mini_in_hand,
                    self.tiles[tid].lent_mini_loc,
                    self.tiles[tid].repousse_epuisee,
                )
                for tid in self.config.active_tiles
            ),
            tuple(sorted(self.bag, key=lambda bp: bp.label())),
            tuple(self.hands),
            tuple(self.infiltre_in_bag),
            self.patron_ray,
            self.duel_en_reserve,
            self.tambour_en_reserve,
            self.reserve_pieges,
            self.reserve_anneaux,
            self.reserve_insectes,
            self.palets_retires,
            tuple(
                (
                    sd.drawn_piece,
                    sd.dice,
                    sd.kept_die,
                    sd.discarded_die,
                    sd.infiltre_returned_owner,
                    sd.patron_drawn_this_turn,
                )
                for sd in self.seat_draws
            ),
            self.result,
            *(
                (self.turn_cursor.as_key(),)
                if (
                    self.turn_cursor is not None
                    and (
                        self.turn_cursor.pending_decision is not None
                        or self.turn_cursor.stage
                        not in (
                            "TURN_START",
                            "GAME_OVER",
                            "STEP5A_INIT",
                            "STEP5A_FINISH",
                            "STEP5B_MENAGE",
                        )
                    )
                )
                else ()
            ),
            *(
                (
                    tuple(self.couches),
                    tuple(self.surplus_debout),
                    self._central_key(),
                    tuple(
                        sorted(
                            (k, tuple(sorted(v)))
                            for k, v in self.candidat_machine_flags.items()
                            if v
                        )
                    ),
                    tuple(sorted(self.candidat_parcel_bonus.items())),
                    self.caiman_pos,
                    self.candidat_matamata_pos,
                    self.candidat_anaconda_machine,
                )
                if is_cand
                else ()
            ),
            tuple(sorted(self.clause_counters.items())),
        )

    def fingerprint(self) -> str:
        raw = repr(self.canonical_snapshot()).encode("utf-8")
        return hashlib.sha256(raw).hexdigest()


def _piece_idx(bp: BagPiece) -> int:
    pid = bp.piece_id
    if pid >= 0:
        return pid
    return CANONICAL_21_BAG_PIECES.index(bp)


def audit_invariants(state: GameState) -> list[str]:
    """Vérifie de façon exhaustive tous les invariants matériels et structurels du Défi 04."""
    errs: list[str] = []
    cfg = state.config
    n = cfg.n_players
    rayons = state.rayons
    tiles = state.tiles
    hands = state.hands
    infiltre_in_bag = state.infiltre_in_bag
    ray_m_ids = cfg._ray_machine_piece_ids
    inf_ids = cfg._infiltre_piece_ids
    active_tiles_set = cfg._active_tiles_set
    catalog = CATALOG_30_TILES

    def_counts = [0] * n
    for s in range(n):
        h = hands[s]
        if h < 0:
            errs.append(f"Main négative pour siège {s}")
        def_counts[s] = h + (1 if infiltre_in_bag[s] else 0)

    bag_set_counts = [0] * 21
    bag_only_counts = [0] * 21
    for bp in state.bag:
        idx = bp.piece_id
        if idx < 0:
            idx = _piece_idx(bp)
        bag_only_counts[idx] += 1
        bag_set_counts[idx] += 1

    for sd in state.seat_draws:
        dp = sd.drawn_piece
        if dp is not None:
            if dp.kind != PIECE_KIND_MACHINE and dp.kind != PIECE_KIND_MINI_TUILE:
                errs.append(f"Pièce invalide restée en main : {dp}")
            idx = dp.piece_id
            if idx < 0:
                idx = _piece_idx(dp)
            bag_set_counts[idx] += 1

    # 1) Passe unique sur les rayons : bois, parcelles, défenseurs, accessoires, machines, Nids/Matamata
    tot_a = 0
    tot_s = 0
    duel_cnt = 1 if state.duel_en_reserve else 0
    pieges_foret = 0
    insectes_foret = 0
    anneaux_machines = 0
    ts_mat = tiles.get("#10")
    mat_active = ts_mat is not None and ts_mat.status == STATUS_ACTIF
    mat_pos = ts_mat.matamata_pos if ts_mat is not None else None
    palets_per_ray = cfg.palets_per_ray
    expected_trees: tuple[int, ...] = (
        cfg.chiffres_graves
        if (
            cfg.profil_piste == "1-1-2-3-4"
            and cfg.chiffres_graves != DEFAULT_CHIFFRES_GRAVES
        )
        else cfg.parcel_trees
    )

    for r in rayons:
        r_seat = r.seat
        r_peuple = r.peuple
        parcelles = r.parcelles
        ray_palets = 0
        boisee_count = 0
        non_couverte_count = 0
        for p in parcelles:
            pa = p.arbres_debout
            ps = p.souches
            if pa < 0 or ps < 0:
                errs.append(f"Palets négatifs en ({r_peuple}, {p.rang})")
            pal = pa + ps
            expected_p_max = expected_trees[p.rang - 1]
            if p.chiffre_grave != expected_p_max:
                errs.append(
                    f"chiffre_grave incohérent en ({r_peuple}, {p.rang}): {p.chiffre_grave} != {expected_p_max}"
                )
            if pal > expected_p_max:
                errs.append(
                    f"Palets > chiffre gravé en ({r_peuple}, {p.rang}): {pal} > {expected_p_max}"
                )
            ray_palets += pal
            tot_a += pa
            tot_s += ps
            p_def = p.defenseurs
            p_duel = p.duel
            p_piege = p.piege
            p_ins = p.insectes
            p_nids = p.nids
            p_mat = p.matamata_couvre
            if p_def:
                for owner in p_def:
                    def_counts[owner] += 1
            if p_duel:
                duel_cnt += 1
            if p_piege:
                pieges_foret += 1
            if p_ins:
                insectes_foret += p_ins
            if pal >= 1:
                boisee_count += 1
                if not p_mat:
                    non_couverte_count += 1
            elif p_def or p_duel or p_piege or p_ins != 0 or p_nids or p_mat:
                errs.append(f"Élément sur parcelle vide ({r_peuple}, {p.rang})")
            if p_mat:
                if p_def or p_duel or p_piege or p_ins != 0 or p_nids:
                    errs.append(
                        f"Élément sur parcelle couverte par Matamata ({r_peuple}, {p.rang})"
                    )
                if not mat_active or mat_pos != (r_seat, p.rang):
                    errs.append(f"Matamata fantôme sur ({r_peuple},{p.rang})")
            if cfg.ruleset_profile == RULESET_PROFILE_CANDIDAT:
                if len(p_nids) > 2:
                    errs.append(f"Plus de 2 Nids sur ({r_peuple},{p.rang}): {p_nids!r}")
                if len(set(p_nids)) != len(p_nids):
                    errs.append(f"Nid dupliqué sur ({r_peuple},{p.rang}): {p_nids!r}")
                for nid_t in p_nids:
                    ts_n = tiles.get(nid_t)
                    if (
                        ts_n is None
                        or ts_n.status != STATUS_ACTIF
                        or ts_n.nid_pos != (r_seat, p.rang)
                    ):
                        errs.append(
                            f"Parcelle ({r_peuple},{p.rang}) pointe Nid invalide {nid_t}"
                        )
            elif p_nids:
                p_nid = p_nids[0]
                ts_n = tiles.get(p_nid)
                if (
                    ts_n is None
                    or ts_n.status != STATUS_ACTIF
                    or ts_n.nid_pos != (r_seat, p.rang)
                ):
                    errs.append(f"Parcelle ({r_peuple},{p.rang}) pointe Nid invalide {p_nid}")

        if ray_palets > palets_per_ray:
            errs.append(f"Rayon {r_peuple} > {palets_per_ray} palets : {ray_palets}")
        if r.est_rase != (boisee_count == 0):
            errs.append(
                f"est_rase incohérent pour {r_peuple} : {r.est_rase} vs {boisee_count} boisées"
            )
        ab = r.abatteuse
        bu = r.bulldozer
        anneaux_machines += ab.anneaux + bu.anneaux
        for m in (ab, bu):
            if m.retiree and m.couchee:
                errs.append(f"Machine retirée et couchée {m.peuple}/{m.mtype}")
            if m.couchee and m.track_col != 0:
                errs.append(
                    f"Machine couchée sur piste {m.peuple}/{m.mtype} col={m.track_col}"
                )
            if cfg.ruleset_profile == RULESET_PROFILE_CANDIDAT:
                if m.couchee:
                    errs.append(f"Machine couchée interdite sous v1_0_candidat {m.peuple}/{m.mtype}")
                if m.anneaux > 1:
                    errs.append(f"Plafond 1 Anneau violé sur {m.peuple}/{m.mtype} : {m.anneaux}")
                if m.jeton_boite:
                    errs.append(f"jeton_boite interdit sous v1_0_candidat (3B) sur {m.peuple}/{m.mtype}")
                if m.retiree:
                    errs.append(f"machine.retiree interdit sous v1_0_candidat (3B) sur {m.peuple}/{m.mtype}")
        if cfg.ruleset_profile == RULESET_PROFILE_CANDIDAT and r.jetons_percee:
            errs.append(f"Jeton de Percée interdit sous v1_0_candidat sur {r_peuple}")
        if r.est_rase:
            if cfg.ruleset_profile != RULESET_PROFILE_CANDIDAT and (not ab.retiree or not bu.retiree):
                errs.append(f"Machine non retirée sur rayon rasé {r_peuple}")
        else:
            if non_couverte_count == 0:
                errs.append(f"Rayon non rasé {r_peuple} sans parcelle non couverte")
            for m in (ab, bu):
                if m.retiree:
                    errs.append(f"Machine retirée sur rayon non rasé {r_peuple}")
                elif not (1 <= m.pos <= 5):
                    errs.append(
                        f"Machine {m.peuple}/{m.mtype} sur parcelle invalide {m.pos}"
                    )
                else:
                    mp = parcelles[m.pos - 1]
                    if (mp.arbres_debout + mp.souches) < 1 or mp.matamata_couvre:
                        errs.append(
                            f"Machine {m.peuple}/{m.mtype} sur parcelle invalide {m.pos}"
                        )

        for bp in r.jetons_percee:
            idx = bp.piece_id
            if idx < 0:
                idx = _piece_idx(bp)
            bag_set_counts[idx] += 1

        ab_id, bu_id = ray_m_ids[r_seat]
        if ab.track_col > 0:
            if ab.track_col > TRACK_LEN:
                errs.append(f"track_col invalide pour {ab.peuple}/{ab.mtype}")
            bag_set_counts[ab_id] += 1
        if ab.captive_anaconda:
            bag_set_counts[ab_id] += 1
        if bu.track_col > 0:
            if bu.track_col > TRACK_LEN:
                errs.append(f"track_col invalide pour {bu.peuple}/{bu.mtype}")
            bag_set_counts[bu_id] += 1
        if bu.captive_anaconda:
            bag_set_counts[bu_id] += 1

    if tot_a + tot_s + state.palets_retires != cfg.total_initial_palets:
        errs.append(
            f"Conservation palets violée : {tot_a}+{tot_s}+{state.palets_retires} != {cfg.total_initial_palets}"
        )

    # 2) Passe unique sur les tuiles actives
    if len(tiles) != len(active_tiles_set):
        errs.append("Ensemble des tuiles actives incohérent")
    reve_cols_seen: dict[int, str] = {}
    piege_anaconda = 0
    tamb_tiles = 0
    extra_board_defs = [0] * n
    is_cand = cfg.ruleset_profile == RULESET_PROFILE_CANDIDAT
    cand_stage = state.turn_cursor.stage if state.turn_cursor is not None else ""
    cand_post_skim = is_cand and (
        state.etape in ("4_CLOTURE", "4_DERNIERE_ACCALMIE")
        or cand_stage == "CAND_STEP3_ASSAUT"
    )
    for tid, ts in tiles.items():
        if tid not in active_tiles_set:
            errs.append("Ensemble des tuiles actives incohérent")
        occ = ts.occupants
        if occ:
            for owner in occ:
                def_counts[owner] += 1
        ts_tamb = ts.tambour
        if ts_tamb:
            tamb_tiles += 1
        if is_cand:
            if ts_tamb and len(occ) >= 2:
                errs.append(f"Tambour présent avec >= 2 Défenseurs sur {tid}")
            if (
                cand_post_skim
                and ts.status == STATUS_ACTIF
                and len(occ) > 2
            ):
                errs.append(f"Capacité dépassée après écrémage sur {tid}")
        elif len(occ) + (1 if ts_tamb else 0) > 2:
            errs.append(f"Capacité dépassée sur {tid}")
        if ts.anaconda_has_piege:
            piege_anaconda += 1
        if ts.anaconda_captive_piece is not None:
            if tid != "#09":
                errs.append(f"Captif Anaconda sur tuile {tid}")
            cp = ts.anaconda_captive_piece
            cs = cfg.seat_of(cp.peuple or "")
            if cs is None or not state.machine_of(cs, cp.subtype or "").captive_anaconda:
                errs.append("Incohérence captif Anaconda entre tuile et machine")

        td = catalog[tid]
        fam = td.famille
        st_tile = ts.status
        if ts.vigil_pawn and (
            st_tile != STATUS_ACTIF
            or fam != FAMILLE_GARDIEN
            or td.is_reflex_gardien
            or ts.in_bag
            or len(occ) != 1
            or ts.lent_mini_to_seat is not None
            or ts.lent_mini_in_hand
            or ts.lent_mini_loc is not None
        ):
            errs.append(f"État vigil_pawn incohérent sur {tid}")
        if ts.lent_mini_to_seat is not None:
            l_seat = ts.lent_mini_to_seat
            if (
                not (0 <= l_seat < n)
                or st_tile != STATUS_ACTIF
                or ts.vigil_pawn
                or occ
                or ts.in_bag
            ):
                errs.append(f"État lent_mini incohérent sur {tid}")
            elif ts.lent_mini_in_hand and ts.lent_mini_loc is None:
                pass
            elif not ts.lent_mini_in_hand and ts.lent_mini_loc is not None:
                extra_board_defs[l_seat] += 1
                lloc = ts.lent_mini_loc
                if (
                    len(lloc) == 3
                    and lloc[0] == "FORET"
                    and isinstance(lloc[1], int)
                    and isinstance(lloc[2], int)
                    and 0 <= lloc[1] < n
                    and 1 <= lloc[2] <= 5
                ):
                    if l_seat not in rayons[lloc[1]].parcelles[lloc[2] - 1].defenseurs:
                        errs.append(
                            f"Mini-Tuile {tid} absente de sa parcelle {lloc}"
                        )
                elif (
                    len(lloc) == 2
                    and lloc[0] == "TUILE"
                    and isinstance(lloc[1], str)
                    and lloc[1] in tiles
                ):
                    if tiles[lloc[1]].status == STATUS_EN_REPOUSSE:
                        errs.append(
                            f"Mini-Tuile {tid} interdite sur tuile en Repousse {lloc[1]}"
                        )
                    if l_seat not in tiles[lloc[1]].occupants:
                        errs.append(
                            f"Mini-Tuile {tid} absente de sa tuile {lloc}"
                        )
                else:
                    errs.append(f"lent_mini_loc invalide sur {tid}: {lloc!r}")
            else:
                errs.append(
                    f"Combinaison lent_mini_in_hand/lent_mini_loc invalide sur {tid}"
                )
        elif ts.lent_mini_in_hand or ts.lent_mini_loc is not None:
            errs.append(f"lent_mini résiduel sans lent_mini_to_seat sur {tid}")

        if ts.repousse_epuisee and (
            st_tile != STATUS_EN_REPOUSSE or fam == FAMILLE_REVE
        ):
            errs.append(f"repousse_epuisee invalide sur {tid} (status={st_tile})")

        if fam == FAMILLE_REVE:
            if st_tile == STATUS_ACTIF:
                rc = ts.reve_col
                if not (1 <= rc <= TRACK_LEN):
                    errs.append(f"Rêve actif {tid} hors piste : {rc}")
                elif rc in reve_cols_seen:
                    errs.append(
                        f"Collision Rêves sur case {rc}: {reve_cols_seen[rc]} et {tid}"
                    )
                else:
                    reve_cols_seen[rc] = tid
            else:
                if ts.reve_col != 0:
                    errs.append(f"Rêve inactif {tid} encore sur la piste : {ts.reve_col}")
                if st_tile == STATUS_EN_REPOUSSE and (occ or ts_tamb):
                    errs.append(f"Rêve en Repousse {tid} avec occupants résiduels")
        elif fam == FAMILLE_NID:
            if ts_tamb:
                errs.append(f"Tambour interdit sur Nid {tid}")
            if st_tile == STATUS_ACTIF and occ:
                errs.append(f"Occupants interdits sur Nid non à construire {tid}")
            if st_tile == STATUS_EN_REPOUSSE:
                if ts.repousse_epuisee and occ:
                    errs.append(f"Occupants interdits sur Nid en Repousse épuisé {tid}")
                elif len(occ) > 1:
                    errs.append(f"Capacité de veille dépassée sur Nid {tid}")
            if st_tile == STATUS_ACTIF:
                if ts.nid_pos is None:
                    errs.append(f"Nid actif {tid} sans nid_pos")
                else:
                    nr, np = ts.nid_pos
                    if is_cand:
                        if tid not in rayons[nr].parcelles[np - 1].nids:
                            errs.append(f"Nid actif {tid} désynchronisé de la parcelle")
                    elif rayons[nr].parcelles[np - 1].nid_id != tid:
                        errs.append(f"Nid actif {tid} désynchronisé de la parcelle")
            elif ts.nid_pos is not None:
                errs.append(f"Nid inactif {tid} avec nid_pos={ts.nid_pos}")
        else:
            if ts_tamb:
                errs.append(f"Tambour interdit sur Gardien {tid}")
            if is_cand:
                from engine.catalog_candidat import candidat_places_en_jeu

                if st_tile == STATUS_ACTIF and candidat_places_en_jeu(tid, cfg) == 0 and occ:
                    errs.append(f"Occupants interdits sur Gardien à 0 place En jeu actif {tid}")
                if st_tile == STATUS_EN_REPOUSSE and occ:
                    errs.append(f"Occupants interdits sur Gardien en Repousse {tid} sous v1_0_candidat")
            else:
                if st_tile == STATUS_ACTIF and td.is_reflex_gardien and occ:
                    errs.append(f"Occupants interdits sur Gardien réflexe actif {tid}")
                if st_tile == STATUS_EN_REPOUSSE:
                    if ts.repousse_epuisee and occ:
                        errs.append(
                            f"Occupants interdits sur Gardien en Repousse épuisé {tid}"
                        )
                    elif len(occ) > 1:
                        errs.append(f"Capacité de veille dépassée sur Gardien {tid}")

    # 3) Vérifications de conservation des Défenseurs, machines, PATRON, infiltrés et Jaguar/Boto
    if is_cand:
        for tid_c, ts_c in tiles.items():
            if ts_c.vigil_pawn:
                errs.append(f"vigil_pawn interdit sous v1_0_candidat sur {tid_c}")
            if ts_c.lent_mini_to_seat is not None:
                errs.append(f"Prêt de Mini-Tuile interdit sous v1_0_candidat sur {tid_c}")
        if state.caiman_pos is not None:
            ts01 = tiles.get("#01")
            cr, cp = state.caiman_pos
            if (
                ts01 is None
                or ts01.status != STATUS_ACTIF
                or cr not in cfg.tile_lien_seats("#01")
                or not (1 <= cp <= 5)
                or not rayons[cr].parcelles[cp - 1].est_boisee
            ):
                errs.append(f"caiman_pos incohérent : {state.caiman_pos!r}")
        if state.candidat_matamata_pos is not None:
            ts10 = tiles.get("#10")
            mr, mp = state.candidat_matamata_pos
            if (
                ts10 is None
                or ts10.status != STATUS_ACTIF
                or mr not in cfg.tile_lien_seats("#10")
                or not (1 <= mp <= 5)
                or not rayons[mr].parcelles[mp - 1].est_boisee
                or rayons[mr].parcelles[mp - 1].matamata_couvre
            ):
                errs.append(
                    f"candidat_matamata_pos incohérent : {state.candidat_matamata_pos!r}"
                )
        if state.candidat_anaconda_machine is not None:
            ts09 = tiles.get("#09")
            ar, amt = state.candidat_anaconda_machine
            if (
                ts09 is None
                or ts09.status != STATUS_ACTIF
                or ar not in cfg.tile_lien_seats("#09")
                or amt not in (MACHINE_ABATTEUSE, MACHINE_BULLDOZER)
                or rayons[ar].machine(amt).retiree
            ):
                errs.append(
                    f"candidat_anaconda_machine incohérent : {state.candidat_anaconda_machine!r}"
                )
    exp_defs = 0 if cfg.no_defenders_mode else 2
    for s in range(n):
        c_s = state.couches[s]
        sd_s = state.surplus_debout[s]
        if cfg.ruleset_profile == RULESET_PROFILE_RC and c_s != 0:
            errs.append(f"Défenseurs couchés interdits sous v1_0_rc siège {s} : {c_s}")
        if cfg.ruleset_profile == RULESET_PROFILE_RC and sd_s != 0:
            errs.append(f"surplus_debout interdit sous v1_0_rc siège {s} : {sd_s}")
        if c_s < 0:
            errs.append(f"Nombre négatif de Défenseurs couchés siège {s} : {c_s}")
        if sd_s < 0:
            errs.append(f"Nombre négatif de surplus_debout siège {s} : {sd_s}")
        def_counts[s] += c_s + sd_s + state.pions_proteges(s)
        expected_s = exp_defs + extra_board_defs[s]
        if def_counts[s] != expected_s:
            errs.append(
                f"Conservation Défenseurs violée siège {s} : {def_counts[s]} != {expected_s}"
            )
        r_s = rayons[s]
        ab_id, bu_id = ray_m_ids[s]
        for m, m_id in ((r_s.abatteuse, ab_id), (r_s.bulldozer, bu_id)):
            if m.jeton_boite and not r_s.est_rase:
                errs.append(f"jeton_boite actif sur rayon non rasé {r_s.peuple}/{m.mtype}")
            total_m = bag_set_counts[m_id] + (1 if m.jeton_boite else 0)
            if total_m != 1:
                mp = machine_piece(cfg.peuples[s], m.mtype)
                errs.append(f"Conservation machine {mp.label()} violée : {total_m}")
        inf_id = inf_ids[s]
        in_bag_cnt = bag_only_counts[inf_id]
        if infiltre_in_bag[s] and in_bag_cnt != 1:
            errs.append(f"Infiltré siège {s} marqué en sac mais count={in_bag_cnt}")
        if not infiltre_in_bag[s] and in_bag_cnt != 0:
            errs.append(f"Infiltré fantôme en sac siège {s}")
        if bag_set_counts[inf_id] > 1:
            errs.append(f"Plus d'un infiltré pour siège {s}")

    essai = state.fins.essai if state.fins is not None else None
    patron_total = (
        bag_set_counts[PATRON_PIECE.piece_id]
        + (1 if state.patron_ray is not None else 0)
        + (1 if essai is not None and essai.patron_endormi else 0)
    )
    if patron_total != 1:
        errs.append(f"Conservation PATRON violée : {patron_total} != 1")

    for tid_bag, bp_bag in (("#02", JAGUAR_BAG_PIECE), ("#08", BOTO_BAG_PIECE)):
        cnt_bp = bag_set_counts[bp_bag.piece_id]
        ts_b = tiles.get(tid_bag)
        if ts_b is None:
            if cnt_bp != 0:
                errs.append(f"{tid_bag} hors table mais présent dans le sac/paravent")
        elif ts_b.in_bag:
            if cnt_bp != 1 or ts_b.status != STATUS_ACTIF:
                errs.append(f"Cycle sac {tid_bag} incohérent (count={cnt_bp})")
        elif cnt_bp != 0:
            errs.append(f"{tid_bag} hors cycle sac mais count={cnt_bp}")

    # 4) Accessoires (Duel=1, Pièges=2, Tambour=1, Anneaux=3, Insectes=5)
    if duel_cnt != cfg._expected_duel:
        errs.append(f"Conservation Duel violée : {duel_cnt} != {cfg._expected_duel}")

    piege_cnt = state.reserve_pieges + pieges_foret + piege_anaconda
    if state.reserve_pieges < 0 or piege_cnt != cfg._expected_piege:
        errs.append(f"Conservation Pièges violée : {piege_cnt} != {cfg._expected_piege}")

    tamb_cnt = (1 if state.tambour_en_reserve else 0) + tamb_tiles
    if essai is not None and essai.tambour_parcelle is not None:
        tamb_cnt += 1
    if tamb_cnt != cfg._expected_tambour:
        errs.append(f"Conservation Tambour violée : {tamb_cnt} != {cfg._expected_tambour}")

    anneaux_cnt = state.reserve_anneaux + anneaux_machines
    if state.reserve_anneaux < 0 or anneaux_cnt != cfg._expected_anneaux:
        errs.append(
            f"Conservation Anneaux violée : {anneaux_cnt} != {cfg._expected_anneaux}"
        )

    insectes_cnt = state.reserve_insectes + insectes_foret
    if state.reserve_insectes < 0 or insectes_cnt != cfg._expected_insectes:
        errs.append(
            f"Conservation Insectes violée : {insectes_cnt} != {cfg._expected_insectes}"
        )

    fins = state.fins
    if fins is not None:
        if cfg.jeton_special:
            if cfg.jeton_reserve == "GARDIEN":
                en_cours_g = sum(1 for _sj, mj in state.protection.values() if mj)
                tot_g = sum(fins.jetons_gardien.values()) + en_cours_g + sum(fins.jetons_sortis) + sum(fins.jetons_perdus)
                attendu_g = cfg.jetons_par_gardien * len(fins.jetons_gardien)
                if tot_g != attendu_g or any(v < 0 for v in fins.jetons_gardien.values()):
                    errs.append(f"Conservation des jetons spéciaux violée : {tot_g} != {attendu_g}")
            for s in range(n) if cfg.jeton_reserve == "PEUPLE" else ():
                en_cours = sum(1 for sj, mj in state.protection.values() if sj == s and mj)
                tot_j = fins.jetons_reserve[s] + en_cours + fins.jetons_sortis[s] + fins.jetons_perdus[s]
                if tot_j != cfg.jetons_par_peuple or fins.jetons_reserve[s] < 0:
                    errs.append(
                        f"Conservation des jetons spéciaux violée pour le siège {s} : {tot_j} != {cfg.jetons_par_peuple}"
                    )
            for t_j in sorted(fins.jetons_poses()):
                if t_j not in state.protection or not state.protection[t_j][1]:
                    errs.append(f"Jeton spécial posé sans Défenseur en consigne : {t_j}")
        if cfg.pions_oubli is not None and (
            any(x < 0 for x in fins.pions_oubli)
            or sum(fins.pions_oubli) + fins.pions_retires != sum(cfg.pions_oubli)
        ):
            errs.append("Conservation des pions Oubli violée")
    return errs


def assert_assaut_pauses_valid(state: GameState) -> None:
    """Vérifie le contrat d'arrêts pendant l'Assaut (4.B) selon `ruleset_profile`.

    - `v1_0_rc` : zéro arrêt (`bga_assaut_pauses == 0`).
    - `v1_0_candidat` : chaque arrêt enregistré doit correspondre à une demande légale
      à décideur individuel unique (`request_id >= 1`, siège valide, `>= 2` options).
    """
    m = state.metrics
    profile = state.config.ruleset_profile
    if profile == RULESET_PROFILE_RC:
        assert m.bga_assaut_pauses == 0, (
            f"Arrêts interdits en 4.B sous v1_0_rc : {m.bga_assaut_pauses}"
        )
        return
    if profile == RULESET_PROFILE_CANDIDAT:
        assert m.bga_assaut_invalid_pauses == 0, (
            f"Arrêts invalides enregistrés en 4.B : {m.bga_assaut_invalid_pauses}"
        )
        assert len(m.bga_assaut_pause_requests) == m.bga_assaut_pauses, (
            "Désalignement entre bga_assaut_pauses et bga_assaut_pause_requests : "
            f"{m.bga_assaut_pauses} != {len(m.bga_assaut_pause_requests)}"
        )
        n = state.config.n_players
        for req_id, seat, ctx, n_opts in m.bga_assaut_pause_requests:
            assert req_id >= 1 and 0 <= seat < n and bool(ctx) and n_opts >= 2, (
                f"Demande d'arrêt 4.B invalide : {(req_id, seat, ctx, n_opts)!r}"
            )
        return
    raise ValueError(f"ruleset_profile inconnu : {profile!r}")
