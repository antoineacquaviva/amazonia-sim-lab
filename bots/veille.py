"""Ce qu'il faut pour former la Veillée, lu sur ce que toute la table voit.

Les bots n'y connaissent aucune tuile par son nom : le moteur dit qui veille d'office et comment
se compte la marge de l'Éveil selon la règle en vigueur ; ce module en tire les quelques nombres
dont les deux familles de bots ont besoin. Dans le jeu de base, ces nombres sont ceux d'avant.
"""

from __future__ import annotations

from collections.abc import Collection, Iterable
from dataclasses import dataclass
from typing import Any

from engine.regles import marge_acquise_de_l_eveil, sieges_veillant_d_office
from engine.state import STATUS_ACTIF, GameConfig


@dataclass(frozen=True, slots=True)
class _TileStatusProbe:
    tile_id: str
    status: str


def tile_grants_auto_vigil(config: GameConfig, tile_id: str) -> bool:
    """Vrai si cette tuile, une fois Active, fait veiller un joueur d'office."""
    return bool(
        sieges_veillant_d_office(
            config, (_TileStatusProbe(tile_id=tile_id, status=STATUS_ACTIF),)
        )
    )


@dataclass(frozen=True, slots=True)
class Veillee:
    quorum: int  # joueurs à réunir, ceux qui veillent d'office compris
    d_office: frozenset[int]  # comptés sans poser de pion, dès qu'un vrai pion veille
    marge_acquise: int | None  # Gardiens et Nids Enracinés ; None : la marge se compte en pions
    places_communes: bool  # toute la table veille sur les mêmes places, un pion par joueur

    def joueurs_a_reunir(self) -> int:
        """Joueurs qui doivent poser un vrai pion, hors ceux qui veillent d'office."""
        return max(1, self.quorum - len(self.d_office))

    def hors_d_office(self, sieges: Collection[int]) -> set[int]:
        return set(sieges) - self.d_office

    def formee_avec(self, sieges: Collection[int]) -> bool:
        """La Veillée serait-elle formée si ces joueurs avaient un pion qui veille ?"""
        reels = set(sieges)
        return bool(reels) and len(reels | self.d_office) >= self.quorum

    def marge(self, pions: int) -> int:
        """Ce qui doit dépasser le nombre de Percées."""
        return pions if self.marge_acquise is None else self.marge_acquise


def lire_la_veillee(config: GameConfig, tuiles: Iterable[Any]) -> Veillee:
    tuiles = tuple(tuiles)
    return Veillee(
        quorum=config.n_players // 2 + 1,
        d_office=sieges_veillant_d_office(config, tuiles),
        marge_acquise=marge_acquise_de_l_eveil(config, tuiles),
        places_communes=config.clairiere,
    )
