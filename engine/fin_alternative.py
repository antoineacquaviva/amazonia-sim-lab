"""Les 9 cartes centrales « Fin alternative » (règle 4A.2D S-Qualitatif, profil v1_0_candidat)."""

from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass
from pathlib import Path
from typing import TYPE_CHECKING, Any

from engine.assises import (
    ALL_197_CIRCLES,
    DIFFICULTIES,
    PEUPLE_ENTITES,
    PEUPLE_HUMAINS,
    PEUPLE_MAMMIFERES,
    PEUPLE_OISEAUX,
    PEUPLE_REPTILES,
)
from engine.rng import MACHINE_ABATTEUSE, MACHINE_BULLDOZER
from engine.state import (
    OUTCOME_TRIOMPHE_EVEIL,
    OUTCOME_TRIOMPHE_SOMMEIL,
    STATUS_EN_REPOUSSE,
    TAC_AU_LOIN,
    TAC_DEVANT,
    TAC_SUR_PLACE,
    GameConfig,
)

if TYPE_CHECKING:
    from engine.state import GameState

FAMILLE_EVEIL: str = "EVEIL"
FAMILLE_SOMMEIL: str = "SOMMEIL"

_CONTRACT_PATH = (
    Path(__file__).resolve().parent.parent / "contracts" / "fin_alternative_v1.json"
)
_MASK64 = 0xFFFFFFFFFFFFFFFF


def _splitmix64(x: int) -> int:
    z = (x + 0x9E3779B97F4A7C15) & _MASK64
    z = ((z ^ (z >> 30)) * 0xBF58476D1CE4E5B9) & _MASK64
    z = ((z ^ (z >> 27)) * 0x94D049BB133111EB) & _MASK64
    return (z ^ (z >> 31)) & _MASK64


def derived_seed(tag: str, scenario_seed: int = 0) -> int:
    """Dérive une graine 64 bits déterministe et indépendante du RNG `GameScenario`."""
    payload = f"{tag}:{int(scenario_seed)}".encode()
    digest = hashlib.sha256(payload).digest()
    raw = int.from_bytes(digest[:8], "big", signed=False)
    return _splitmix64(raw)


@dataclass(frozen=True, slots=True)
class FinAlternativeDef:
    card_id: str
    jumelle_id: str
    famille: str
    nom: str
    motif_qualitatif: str
    description: str
    piste_initiale: tuple[int, int, int, int]

    def initial_steps_for(self, n_players: int) -> int:
        if not (3 <= n_players <= 6):
            raise ValueError(f"Nombre de joueurs invalide : {n_players}")
        return self.piste_initiale[n_players - 3]


@dataclass(slots=True)
class CentralTrackState:
    card_id: str
    famille: str
    jumelle_id: str
    initial_steps: int
    remaining: int
    exploits_simples: int = 0
    exploits_doubles: int = 0

    def clone(self) -> CentralTrackState:
        return CentralTrackState(
            card_id=self.card_id,
            famille=self.famille,
            jumelle_id=self.jumelle_id,
            initial_steps=self.initial_steps,
            remaining=self.remaining,
            exploits_simples=self.exploits_simples,
            exploits_doubles=self.exploits_doubles,
        )

    def as_key(self) -> tuple[str, int]:
        return (self.card_id, self.remaining)


@dataclass(frozen=True, slots=True)
class CandidatStartSpec:
    circle_id: int
    circle_key: str
    peuples: tuple[str, ...]
    central_card_id: str | None
    difficulty: str


def _load_fin_alternative_cards() -> dict[str, FinAlternativeDef]:
    data = json.loads(_CONTRACT_PATH.read_text(encoding="utf-8"))
    out: dict[str, FinAlternativeDef] = {}
    for item in data["cartes"]:
        piste_raw = item["piste_initiale"]
        if len(piste_raw) != 4:
            raise ValueError(f"Piste initiale invalide pour {item['card_id']!r}")
        piste = (int(piste_raw[0]), int(piste_raw[1]), int(piste_raw[2]), int(piste_raw[3]))
        cdef = FinAlternativeDef(
            card_id=str(item["card_id"]),
            jumelle_id=str(item["jumelle_id"]),
            famille=str(item["famille"]),
            nom=str(item["nom"]),
            motif_qualitatif=str(item["motif_qualitatif"]),
            description=str(item["description"]),
            piste_initiale=piste,
        )
        out[cdef.card_id] = cdef
    return dict(sorted(out.items(), key=lambda kv: int(kv[0][1:])))


FIN_ALTERNATIVE_CARDS: dict[str, FinAlternativeDef] = _load_fin_alternative_cards()
FIN_ALTERNATIVE_JUMELLES: tuple[str, ...] = tuple(FIN_ALTERNATIVE_CARDS.keys())


def eligible_central_cards(active_tiles: tuple[str, ...] | set[str] | frozenset[str]) -> tuple[str, ...]:
    """Retourne les cartes centrales éligibles selon les tuiles actives, ordre strict 01 -> 29."""
    active_set = set(active_tiles)
    return tuple(cid for cid in FIN_ALTERNATIVE_JUMELLES if cid in active_set)


def draw_central_card(
    active_tiles: tuple[str, ...] | set[str] | frozenset[str], scenario_seed: int
) -> str | None:
    """Tire uniformément 1 carte centrale éligible sur un flux RNG indépendant du sac et des dés."""
    elig = eligible_central_cards(active_tiles)
    if not elig:
        return None
    idx = derived_seed("fin_alternative", scenario_seed) % len(elig)
    return elig[idx]


def draw_two_presages(
    active_tiles: tuple[str, ...] | set[str] | frozenset[str], scenario_seed: int
) -> tuple[str | None, str | None]:
    """Option `deux_presages` : tire 1 Présage d'Éveil et 1 Présage de Sommeil parmi les éligibles (flux indépendants)."""
    elig = eligible_central_cards(active_tiles)
    eveils = tuple(c for c in elig if FIN_ALTERNATIVE_CARDS[c].famille == FAMILLE_EVEIL)
    sommeils = tuple(c for c in elig if FIN_ALTERNATIVE_CARDS[c].famille == FAMILLE_SOMMEIL)
    ev = eveils[derived_seed("fin_alternative_eveil", scenario_seed) % len(eveils)] if eveils else None
    so = sommeils[derived_seed("fin_alternative_sommeil", scenario_seed) % len(sommeils)] if sommeils else None
    return (ev, so)


def _new_track(config: GameConfig, card_id: str) -> CentralTrackState:
    cdef = FIN_ALTERNATIVE_CARDS[card_id]
    overrides_map = dict(config.central_track_overrides)
    if card_id in overrides_map:
        initial = int(overrides_map[card_id][config.n_players - 3])
    else:
        initial = cdef.initial_steps_for(config.n_players)
    return CentralTrackState(
        card_id=card_id,
        famille=cdef.famille,
        jumelle_id=cdef.jumelle_id,
        initial_steps=initial,
        remaining=initial,
    )


def init_central_tracks(
    config: GameConfig, scenario_seed: int
) -> tuple[CentralTrackState | None, CentralTrackState | None]:
    """Initialise la ou les pistes de Présage. Sans `deux_presages` : la piste unique d'origine, et `None`.

    Avec `deux_presages` : la piste principale est celle de l'Éveil s'il y en a un, sinon celle du Sommeil ;
    la seconde est celle du Sommeil quand les deux familles sont éligibles. Un `central_card_override` nommant
    une carte impose cette carte dans sa famille ; l'autre famille reste tirée au sort.
    """
    if not config.deux_presages:
        return (init_central_track(config, scenario_seed), None)
    override = config.central_card_override
    if override is None:
        return (None, None)
    ev, so = draw_two_presages(config.active_tiles, scenario_seed)
    if override != "AUTO":
        if override not in FIN_ALTERNATIVE_CARDS:
            raise ValueError(f"Carte centrale inconnue : {override!r}")
        if override not in eligible_central_cards(config.active_tiles):
            raise ValueError(f"Carte centrale {override!r} non éligible sur le cercle {config.peuples!r}")
        if FIN_ALTERNATIVE_CARDS[override].famille == FAMILLE_EVEIL:
            ev = override
        else:
            so = override
    cards = tuple(c for c in (ev, so) if c is not None)
    if not cards:
        return (None, None)
    first = _new_track(config, cards[0])
    second = _new_track(config, cards[1]) if len(cards) == 2 else None
    return (first, second)


def tracks_of(state: GameState) -> tuple[CentralTrackState, ...]:
    """Les pistes de Présage en jeu (0, 1 ou 2), la principale d'abord."""
    return tuple(t for t in (state.central_track, state.central_track_bis) if t is not None)


def track_of_famille(state: GameState, famille: str) -> CentralTrackState | None:
    for t in tracks_of(state):
        if t.famille == famille:
            return t
    return None


def enumerate_candidat_starts() -> tuple[CandidatStartSpec, ...]:
    """Énumère les 1 158 départs (576 couples cercle-centrale × 2 + 3 cercles purs × 2)."""
    starts: list[CandidatStartSpec] = []
    for circle in ALL_197_CIRCLES:
        elig = eligible_central_cards(circle.active_tiles)
        cards: tuple[str | None, ...] = elig if elig else (None,)
        for card_id in cards:
            for diff in DIFFICULTIES:
                starts.append(
                    CandidatStartSpec(
                        circle_id=circle.circle_id,
                        circle_key=circle.key,
                        peuples=circle.peuples,
                        central_card_id=card_id,
                        difficulty=diff,
                    )
                )
    return tuple(starts)


def init_central_track(config: GameConfig, scenario_seed: int) -> CentralTrackState | None:
    """Initialise la piste de compte à rebours centrale selon `config.central_card_override`."""
    override = config.central_card_override
    if override is None:
        return None
    elig = eligible_central_cards(config.active_tiles)
    if override == "AUTO":
        card_id = draw_central_card(config.active_tiles, scenario_seed)
        if card_id is None:
            return None
    else:
        if override not in FIN_ALTERNATIVE_CARDS:
            raise ValueError(f"Carte centrale inconnue : {override!r}")
        if override not in elig:
            raise ValueError(
                f"Carte centrale {override!r} non éligible sur le cercle {config.peuples!r} (éligibles : {elig!r})"
            )
        card_id = override

    cdef = FIN_ALTERNATIVE_CARDS[card_id]
    overrides_map = dict(config.central_track_overrides)
    if card_id in overrides_map:
        initial = int(overrides_map[card_id][config.n_players - 3])
    else:
        initial = cdef.initial_steps_for(config.n_players)
    return CentralTrackState(
        card_id=card_id,
        famille=cdef.famille,
        jumelle_id=cdef.jumelle_id,
        initial_steps=initial,
        remaining=initial,
    )


def _matches_eveil_qualitatif(
    card_id: str, *, tactic_name: str, parcel_rang: int, mtype: str
) -> bool:
    if card_id == "#01":
        return tactic_name == TAC_SUR_PLACE
    if card_id == "#03":
        return parcel_rang in (4, 5)
    if card_id == "#05":
        return tactic_name == TAC_AU_LOIN
    if card_id == "#13":
        return mtype == MACHINE_ABATTEUSE
    if card_id == "#14":
        return mtype == MACHINE_BULLDOZER
    if card_id == "#15":
        return tactic_name == TAC_DEVANT
    return False


def _matches_sommeil_qualitatif(
    card_id: str, *, mtype: str, was_alone_on_col: bool
) -> bool:
    if card_id == "#19":
        return was_alone_on_col
    if card_id == "#20":
        return mtype == MACHINE_BULLDOZER
    if card_id == "#29":
        return mtype == MACHINE_ABATTEUSE
    return False


def record_central_parade(
    state: GameState,
    *,
    tactic_name: str,
    parcel_rang: int,
    mtype: str,
    n_proteges: int = 0,
    n_insectes: int = 0,
) -> int:
    """Enregistre une vraie Parade au Combat (Tenir inclus, hors Anneau/Piège/Matamata).

    Retourne l'avance de la piste (0, 1 ou 2 ; avec `eveil_compte='PROTEGES'`, un cran par Défenseur protégé
    présent, et par Insecte présent si `eveil_insectes`).
    """
    ct: CentralTrackState | None = track_of_famille(state, FAMILLE_EVEIL)
    if ct is None:
        return 0
    if state.config.eveil_compte == "PROTEGES":
        crans = int(n_proteges) + (int(n_insectes) if state.config.eveil_insectes else 0)
        ct.remaining -= crans
        ct.exploits_simples += crans
        return crans
    is_double = state.config.coups_d_eclat and _matches_eveil_qualitatif(
        ct.card_id, tactic_name=tactic_name, parcel_rang=parcel_rang, mtype=mtype
    )
    delta = 2 if is_double else 1
    ct.remaining -= delta
    if is_double:
        ct.exploits_doubles += 1
    else:
        ct.exploits_simples += 1
    return delta


def record_central_oubli(
    state: GameState, *, mtype: str, was_alone_on_col: bool
) -> int:
    """Enregistre un jeton Machine explicitement Oublié (jeton par jeton).

    Retourne l'avance de la piste (0, 1 ou 2).
    """
    ct: CentralTrackState | None = track_of_famille(state, FAMILLE_SOMMEIL)
    if ct is None:
        return 0
    is_double = state.config.coups_d_eclat and _matches_sommeil_qualitatif(
        ct.card_id, mtype=mtype, was_alone_on_col=was_alone_on_col
    )
    delta = 2 if is_double else 1
    ct.remaining -= delta
    if is_double:
        ct.exploits_doubles += 1
    else:
        ct.exploits_simples += 1
    return delta


def advance_eligible_presages_parade(
    counters: dict[str, int], *, tactic_name: str, parcel_rang: int, mtype: str, eclats: bool = True
) -> None:
    """Fait progresser le compteur de chacun des Présages d'Éveil éligibles présents dans `counters`."""
    for cid in list(counters.keys()):
        cdef = FIN_ALTERNATIVE_CARDS.get(cid)
        if cdef is not None and cdef.famille == FAMILLE_EVEIL:
            is_double = eclats and _matches_eveil_qualitatif(
                cid, tactic_name=tactic_name, parcel_rang=parcel_rang, mtype=mtype
            )
            counters[cid] += 2 if is_double else 1


def advance_eligible_presages_oubli(
    counters: dict[str, int], *, mtype: str, was_alone_on_col: bool, eclats: bool = True
) -> None:
    """Fait progresser le compteur de chacun des Présages de Sommeil éligibles présents dans `counters`."""
    for cid in list(counters.keys()):
        cdef = FIN_ALTERNATIVE_CARDS.get(cid)
        if cdef is not None and cdef.famille == FAMILLE_SOMMEIL:
            is_double = eclats and _matches_sommeil_qualitatif(
                cid, mtype=mtype, was_alone_on_col=was_alone_on_col
            )
            counters[cid] += 2 if is_double else 1


def update_palets_retires(state: GameState) -> int:
    """Compteur de palets (Arbres et Souches) retirés des plateaux depuis le début ; il ne redescend jamais."""
    restants = sum(p.arbres_debout + p.souches for ray in state.rayons for p in ray.parcelles)
    initiaux = state.config.n_players * sum(state.config.chiffres_graves)
    state.palets_retires = max(state.palets_retires, initiaux - restants)
    return state.palets_retires


def eveil_palets_atteints(state: GameState) -> bool:
    """Option `eveil_seuil_palets` : le second compteur de l'Éveil. Sans l'option, toujours vrai."""
    seuils = state.config.eveil_seuil_palets
    if seuils is None:
        return True
    return state.palets_retires >= seuils[state.config.n_players - 3]


def _track_stop(state: GameState, ct: CentralTrackState) -> tuple[bool, str, str]:
    outcome = (
        OUTCOME_TRIOMPHE_EVEIL
        if ct.famille == FAMILLE_EVEIL
        else OUTCOME_TRIOMPHE_SOMMEIL
    )
    if ct.famille == FAMILLE_EVEIL and not eveil_palets_atteints(state):
        return (False, "", "")
    if ct.remaining <= 0:
        return (True, outcome, f"CENTRALE_ATTEINTE:{ct.card_id}:reste={ct.remaining}")
    if ct.remaining == 1 and state.config.jumelle_cran:
        ts = state.tiles.get(ct.jumelle_id)
        if ts is not None and ts.status == STATUS_EN_REPOUSSE:
            return (True, outcome, f"CENTRALE_JUMELLE_ENRACINEE:{ct.card_id}")
    return (False, "", "")


# --- Mini-plateau des fins anticipées (règle à l'essai du 1er janvier 2027, éteinte par défaut) ---

PEUPLES_SAUVAGES: tuple[str, ...] = (PEUPLE_MAMMIFERES, PEUPLE_REPTILES, PEUPLE_OISEAUX)
PEUPLES_ONIRIQUES: tuple[str, ...] = (PEUPLE_HUMAINS, PEUPLE_ENTITES)


def taille_zone(config: GameConfig, nom: str) -> int:
    """Nombre d'emplacements d'une zone du mini-plateau (`zone_a`, `zone_b`, `zone_eveil`, `zone_sommeil`)."""
    grille = getattr(config, nom)
    return 0 if grille is None else int(grille[config.n_players - 3])


def limite_zone_a(config: GameConfig, tour: int) -> int:
    """Emplacements de la zone A à ce tour : la limite du tour si elle est réglée, sinon celle de la table."""
    par_tour = config.zone_a_par_tour if config.jauge_max is None else config.jauge_max
    if par_tour is None:
        return taille_zone(config, "zone_a")
    return int(par_tour[min(max(tour, 1), len(par_tour)) - 1])


def fin_eveil_ouverte(config: GameConfig, fins: Any = None) -> bool:
    """L'Éveil de la Forêt est ouvert s'il y a un Peuple d'animaux sauvages à la table.

    Avec `presages_ouvrent`, c'est le Présage tiré qui l'ouvre : `fins` (état ou observation) dit lequel.
    """
    if config.presages_ouvrent and fins is not None:
        return bool(fins.essai.presage_eveil) and taille_zone(config, "zone_eveil") > 0
    return bool(
        config.mini_plateau
        and taille_zone(config, "zone_eveil") > 0
        and any(p in PEUPLES_SAUVAGES for p in config.peuples)
    )


def fin_sommeil_ouverte(config: GameConfig, fins: Any = None) -> bool:
    """Le Sommeil du Patron est ouvert s'il y a un Peuple onirique à la table (ou par son Présage, comme l'Éveil)."""
    if config.presages_ouvrent and fins is not None:
        return bool(fins.essai.presage_sommeil) and taille_zone(config, "zone_sommeil") > 0
    return bool(
        config.mini_plateau
        and taille_zone(config, "zone_sommeil") > 0
        and any(p in PEUPLES_ONIRIQUES for p in config.peuples)
    )


def verser_jeton_zone_eveil(state: GameState) -> bool:
    """Un jeton spécial vient de réussir une Parade : il va dans la zone Éveil s'il y reste une place (sinon la boîte)."""
    fins = state.fins
    cfg = state.config
    if fins is None or not fin_eveil_ouverte(cfg, fins) or fins.zone_eveil >= taille_zone(cfg, "zone_eveil"):
        return False
    fins.zone_eveil = min(taille_zone(cfg, "zone_eveil"), fins.zone_eveil + cfg.poids_jeton)
    return True


def pion_oubli_disponible(state: GameState, col: int) -> bool:
    """Sans la règle des pions Oubli, toujours vrai ; avec elle, il faut un pion sur la case."""
    if state.config.pions_oubli is None:
        return True
    fins = state.fins
    return fins is not None and 1 <= col <= len(fins.pions_oubli) and fins.pions_oubli[col - 1] > 0


def consommer_pion_oubli(state: GameState, col: int) -> str:
    """Retire un pion Oubli de la case : il va dans la zone Sommeil s'il y reste une place, sinon dans la boîte."""
    fins = state.fins
    cfg = state.config
    if cfg.pions_oubli is None or fins is None:
        return ""
    fins.pions_oubli[col - 1] -= 1
    fins.pions_retires += 1
    if fin_sommeil_ouverte(cfg, fins) and fins.zone_sommeil < taille_zone(cfg, "zone_sommeil"):
        fins.zone_sommeil = min(taille_zone(cfg, "zone_sommeil"), fins.zone_sommeil + cfg.poids_pion)
        return "ZONE_SOMMEIL"
    return "BOITE"


def mini_plateau_fin_assaut(state: GameState) -> tuple[str, ...]:
    """Fin de l'Assaut : si la zone A n'est pas pleine, un Arbre va dans B, ou dans chaque zone de fin ouverte.

    Rend les gestes faits, pour le journal : `ZONE_A_PLEINE`, `ARBRE_ZONE_B`, `ARBRE_ZONE_EVEIL`,
    `ARBRE_ZONE_SOMMEIL`. La zone A est vidée dans tous les cas. Ne fait rien deux fois le même tour.
    """
    fins = state.fins
    cfg = state.config
    if fins is None or not cfg.mini_plateau or fins.tour_zones == state.tour:
        return ()
    fins.tour_zones = state.tour
    gestes: list[str] = []
    sauves = limite_zone_a(cfg, state.tour) - fins.zone_a
    if sauves <= 0:
        gestes.append("ZONE_A_PLEINE")
    elif cfg.jauge_max is not None:
        # Jauges : autant de marqueurs que de palets perdus en moins, sur chaque jauge de fin ouverte
        if fin_eveil_ouverte(cfg, fins):
            pose = min(sauves, taille_zone(cfg, "zone_eveil") - fins.zone_eveil)
            fins.zone_eveil += pose
            fins.eveil_arbres += pose
            gestes.append("JAUGE_EVEIL")
        if fin_sommeil_ouverte(cfg, fins):
            pose = min(sauves, taille_zone(cfg, "zone_sommeil") - fins.zone_sommeil)
            fins.zone_sommeil += pose
            fins.sommeil_arbres += pose
            gestes.append("JAUGE_SOMMEIL")
    elif fins.zone_b < taille_zone(cfg, "zone_b"):
        fins.zone_b += 1
        gestes.append("ARBRE_ZONE_B")
    else:
        if fin_eveil_ouverte(cfg, fins) and fins.zone_eveil < taille_zone(cfg, "zone_eveil"):
            fins.zone_eveil += 1
            fins.eveil_arbres += 1
            gestes.append("ARBRE_ZONE_EVEIL")
        if fin_sommeil_ouverte(cfg, fins) and fins.zone_sommeil < taille_zone(cfg, "zone_sommeil"):
            fins.zone_sommeil += 1
            fins.sommeil_arbres += 1
            gestes.append("ARBRE_ZONE_SOMMEIL")
    fins.zone_a = 0
    return tuple(gestes)


def check_mini_plateau_stop(state: GameState) -> tuple[bool, str, str]:
    """La partie s'arrête quand la zone B est pleine et qu'une zone de fin ouverte est pleine.

    Avec les jauges (`jauge_max`), il n'y a pas de zone B : une jauge pleine suffit.
    """
    fins = state.fins
    cfg = state.config
    if fins is None or not cfg.mini_plateau:
        return (False, "", "")
    if cfg.jauge_max is None and fins.zone_b < taille_zone(cfg, "zone_b"):
        return (False, "", "")
    if fin_eveil_ouverte(cfg, fins) and fins.zone_eveil >= taille_zone(cfg, "zone_eveil"):
        return (True, OUTCOME_TRIOMPHE_EVEIL, f"MINI_PLATEAU_EVEIL:zone={fins.zone_eveil};arbres={fins.eveil_arbres}")
    if fin_sommeil_ouverte(cfg, fins) and fins.zone_sommeil >= taille_zone(cfg, "zone_sommeil"):
        return (
            True,
            OUTCOME_TRIOMPHE_SOMMEIL,
            f"MINI_PLATEAU_SOMMEIL:zone={fins.zone_sommeil};arbres={fins.sommeil_arbres}",
        )
    return (False, "", "")


def check_central_stop(state: GameState) -> tuple[bool, str, str]:
    """Vérifie la condition d'arrêt centrale en fin d'Assaut (après la case 6).

    Arrêt si `remaining <= 0`, OU si `remaining == 1` et la tuile Jumelle est `Enracinée`. Avec deux Présages,
    le premier accompli arrête la partie (la piste principale est regardée d'abord). Avec `eveil_seuil_palets`,
    un Présage d'Éveil ne s'accomplit que si le compteur de palets retirés a lui aussi atteint son Seuil.
    Avec `mini_plateau`, les Présages sont hors jeu : c'est le mini-plateau qui arrête la partie.
    """
    if state.config.mini_plateau:
        return check_mini_plateau_stop(state)
    for ct in tracks_of(state):
        res = _track_stop(state, ct)
        if res[0]:
            return res
    return (False, "", "")
