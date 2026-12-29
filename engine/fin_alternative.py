"""Les 9 cartes centrales « Fin alternative » (règle 4A.2D S-Qualitatif, profil v1_0_candidat)."""

from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass
from pathlib import Path
from typing import TYPE_CHECKING

from engine.assises import ALL_197_CIRCLES, DIFFICULTIES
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
    state: GameState, *, tactic_name: str, parcel_rang: int, mtype: str
) -> int:
    """Enregistre une vraie Parade au Combat (Tenir inclus, hors Anneau/Piège/Matamata).

    Retourne l'avance de la piste (0, 1 ou 2).
    """
    ct: CentralTrackState | None = state.central_track
    if ct is None or ct.famille != FAMILLE_EVEIL:
        return 0
    is_double = _matches_eveil_qualitatif(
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
    ct: CentralTrackState | None = state.central_track
    if ct is None or ct.famille != FAMILLE_SOMMEIL:
        return 0
    is_double = _matches_sommeil_qualitatif(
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
    counters: dict[str, int], *, tactic_name: str, parcel_rang: int, mtype: str
) -> None:
    """Fait progresser le compteur de chacun des Présages d'Éveil éligibles présents dans `counters`."""
    for cid in list(counters.keys()):
        cdef = FIN_ALTERNATIVE_CARDS.get(cid)
        if cdef is not None and cdef.famille == FAMILLE_EVEIL:
            is_double = _matches_eveil_qualitatif(
                cid, tactic_name=tactic_name, parcel_rang=parcel_rang, mtype=mtype
            )
            counters[cid] += 2 if is_double else 1


def advance_eligible_presages_oubli(
    counters: dict[str, int], *, mtype: str, was_alone_on_col: bool
) -> None:
    """Fait progresser le compteur de chacun des Présages de Sommeil éligibles présents dans `counters`."""
    for cid in list(counters.keys()):
        cdef = FIN_ALTERNATIVE_CARDS.get(cid)
        if cdef is not None and cdef.famille == FAMILLE_SOMMEIL:
            is_double = _matches_sommeil_qualitatif(
                cid, mtype=mtype, was_alone_on_col=was_alone_on_col
            )
            counters[cid] += 2 if is_double else 1


def check_central_stop(state: GameState) -> tuple[bool, str, str]:
    """Vérifie la condition d'arrêt centrale en fin d'Assaut (après la case 6).

    Arrêt si `remaining <= 0`, OU si `remaining == 1` et la tuile Jumelle est `Enracinée`.
    """
    ct: CentralTrackState | None = state.central_track
    if ct is None:
        return (False, "", "")
    outcome = (
        OUTCOME_TRIOMPHE_EVEIL
        if ct.famille == FAMILLE_EVEIL
        else OUTCOME_TRIOMPHE_SOMMEIL
    )
    if ct.remaining <= 0:
        return (True, outcome, f"CENTRALE_ATTEINTE:{ct.card_id}:reste={ct.remaining}")
    if ct.remaining == 1:
        ts = state.tiles.get(ct.jumelle_id)
        if ts is not None and ts.status == STATUS_EN_REPOUSSE:
            return (True, outcome, f"CENTRALE_JUMELLE_ENRACINEE:{ct.card_id}")
    return (False, "", "")
