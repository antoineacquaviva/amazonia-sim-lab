"""Présages et Cartes à l'essai (2 janvier 2027) : règles communes, éteintes par défaut.

- Un Présage de chaque sorte est tiré à la mise en place, parmi ceux dont la Carte jumelle est à la table. Il ouvre sa
  fin. Les deux Présages sans Jumelle servent aux tables où aucune autre n'est possible.
- L'effet d'un Présage ajoute des marqueurs à sa jauge. **Un même effet ne donne son bonus qu'une fois par Parade**,
  même avec deux jetons spéciaux sur la parcelle, et un jeton spécial n'est compté qu'à sa première Parade du tour.
- Textes et décisions : `docs/REGLES_V1_CANDIDAT_MOTEUR.md`, section 8.
"""

from __future__ import annotations

from typing import Any

from engine.fin_alternative import (
    PEUPLES_ONIRIQUES,
    PEUPLES_SAUVAGES,
    derived_seed,
    eligible_central_cards,
    fin_eveil_ouverte,
    fin_sommeil_ouverte,
    taille_zone,
)
from engine.state import (
    PRESAGE_ALLIANCE,
    PRESAGE_PATRON,
    PRESAGES_ESSAI_EVEIL,
    PRESAGES_ESSAI_SOMMEIL,
    EssaiObs,
    EssaiState,
    GameConfig,
    GameState,
)

# Noms lisibles des Présages jumelés (les joueurs simulés ne connaissent aucune Carte par son numéro)
PRESAGE_REFLUX: str = "#01"
PRESAGE_FUTAIE: str = "#03"
PRESAGE_PERCHOIR: str = "#05"
PRESAGE_FIL: str = "#13"
PRESAGE_FOSSE: str = "#14"
PRESAGE_POLLINISATION: str = "#15"
PRESAGE_BERCEUSE: str = "#19"
PRESAGE_CHOEUR: str = "#20"
PRESAGE_LUCIDE: str = "#29"
LARGEUR_PATRON: int = 3  # cases de la jauge Sommeil couvertes par Le Patron endormi


def essai_de(state: GameState) -> EssaiState | None:
    return state.fins.essai if state.fins is not None else None


def remodelee(config: GameConfig, tile_id: str) -> bool:
    """Cette Carte se joue-t-elle avec son nouveau texte ?"""
    return tile_id in config.cartes_remodelees


def presage_joue(config: GameConfig, essai: EssaiState | EssaiObs | None, nom: str) -> bool:
    """Ce Présage est-il tiré, avec son effet ?"""
    return essai is not None and nom in (essai.presage_eveil, essai.presage_sommeil) and nom in config.presages_effets


def presages_possibles(config: GameConfig) -> tuple[tuple[str, ...], tuple[str, ...]]:
    """Présages d'Éveil et de Sommeil possibles à cette table, dans l'ordre des Cartes."""
    possibles = set(eligible_central_cards(config.active_tiles))
    eveil = tuple(x for x in PRESAGES_ESSAI_EVEIL if x in possibles)
    sommeil = tuple(x for x in PRESAGES_ESSAI_SOMMEIL if x in possibles)
    if not eveil and not sommeil:
        return (PRESAGE_ALLIANCE,), (PRESAGE_PATRON,)
    return eveil, sommeil


def tirer_presages(state: GameState, scenario_seed: int) -> None:
    """Mise en place : un Présage de chaque sorte, s'il y en a un de possible. Deux tirages indépendants."""
    essai = essai_de(state)
    cfg = state.config
    if essai is None or essai.tires or not cfg.presages_ouvrent:
        return
    choix: list[str] = []
    for sorte, possibles in zip(("eveil", "sommeil"), presages_possibles(cfg), strict=True):
        imposes = [x for x in possibles if x in cfg.presages_imposes]
        if imposes:
            choix.append(imposes[0])
        elif possibles:
            choix.append(possibles[derived_seed(f"presage_essai:{sorte}", scenario_seed) % len(possibles)])
        else:
            choix.append("")
    essai.presage_eveil, essai.presage_sommeil = choix
    essai.tires = True


def valeur_jeton(config: GameConfig, fins: Any, parcelle: Any) -> int:
    """Défense d'un jeton spécial sur cette parcelle : 2, ou le nombre d'Arbres debout sous La Haute Futaie (#03)."""
    if fins is not None and presage_joue(config, fins.essai, "#03"):
        return max(1, int(parcelle.arbres_debout))
    return 2


def defenseur_de_la_carapace(config: GameConfig, protection: Any, matamata_pos: Any, secteur: int, rang: int) -> int | None:
    """#10 remodelée : siège du Défenseur en consigne qui se tient sur la parcelle de la Carte."""
    if matamata_pos is None or not remodelee(config, "#10") or tuple(matamata_pos) != (secteur, rang):
        return None
    if isinstance(protection, dict):
        tenu = protection.get("#10")
        return None if tenu is None else int(tenu[0])
    return next((int(s) for t, s, _m in protection if t == "#10"), None)


def ajouter_marqueurs(state: GameState, sorte: str, nb: int) -> int:
    """Pose des petits pions sur une jauge ouverte. Rend le nombre posé (la jauge peut être pleine)."""
    fins = state.fins
    essai = essai_de(state)
    if fins is None or essai is None or nb <= 0:
        return 0
    cfg = state.config
    if sorte == "EVEIL":
        if not fin_eveil_ouverte(cfg, fins):
            return 0
        pose = max(0, min(nb, taille_zone(cfg, "zone_eveil") - fins.zone_eveil))
        fins.zone_eveil += pose
        essai.bonus_eveil += nb
    else:
        if not fin_sommeil_ouverte(cfg, fins):
            return 0
        pose = max(0, min(nb, taille_zone(cfg, "zone_sommeil") - fins.zone_sommeil))
        fins.zone_sommeil += pose
        essai.bonus_sommeil += nb
    return pose


def bonus_parade(
    state: GameState,
    *,
    parcelle: Any,
    force: int,
    defense: int,
    defenseurs: list[int],
    nouveaux_jetons: int,
    dans_la_fosse: bool,
) -> list[tuple[str, int]]:
    """Marqueurs d'Éveil gagnés par une Parade où vient de participer au moins un jeton spécial : (Présage, nombre)."""
    essai = essai_de(state)
    cfg = state.config
    if essai is None or nouveaux_jetons <= 0:
        return []
    nom = essai.presage_eveil
    if not presage_joue(cfg, essai, nom):
        return []
    if nom == "#03":
        return [(nom, parcelle.arbres_debout - 2)] if parcelle.arbres_debout > 2 else []
    if nom == "#13":
        return [(nom, 2)] if defense == force and force >= 3 else []
    if nom == "#14":
        return [(nom, 2)] if dans_la_fosse else []
    if nom == "#15":
        return [(nom, 1)] if parcelle.souches >= 1 else []
    if nom == PRESAGE_ALLIANCE:
        peuples = {cfg.peuples[s] for s in defenseurs}
        if peuples & set(PEUPLES_SAUVAGES) and peuples & set(PEUPLES_ONIRIQUES):
            return [(nom, 3)]
    return []


def berceuse_sur(state: GameState, ms: int, rang: int) -> bool:
    """#19 : la machine qu'on vient d'Oublier se tenait-elle à la parcelle du Tambour ? Une fois par tour."""
    essai = essai_de(state)
    if essai is None or essai.berceuse_faite or essai.tambour_parcelle != (ms, rang):
        return False
    if not presage_joue(state.config, essai, "#19"):
        return False
    essai.berceuse_faite = True
    return True


def rendre_tambour(state: GameState) -> None:
    """Le Tambour posé en forêt revient en réserve."""
    essai = essai_de(state)
    if essai is not None and essai.tambour_parcelle is not None:
        essai.tambour_parcelle = None
        state.tambour_en_reserve = True
