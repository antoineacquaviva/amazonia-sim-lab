"""Chargeur déclaratif du catalogue v1.0 candidat (30 Grandes Cartes sur 5 étiquettes)."""

from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path

_CATALOG_CANDIDAT_PATH = (
    Path(__file__).resolve().parent.parent
    / "contracts"
    / "tiles_v1_0_candidat.json"
)


@dataclass(frozen=True, slots=True)
class CandidatEffectDef:
    etiquette: str
    code: str
    description: str


@dataclass(frozen=True, slots=True)
class CandidatTileDef:
    tile_id: str
    num: int
    name: str
    famille: str
    protecteur: str
    voisin: str
    places_chantier: int
    places_en_jeu: int
    repousse_enracinee: int
    etiquettes: tuple[CandidatEffectDef, ...]

    def has_etiquette(self, etiquette: str) -> bool:
        return any(eff.etiquette == etiquette for eff in self.etiquettes)


def load_tiles_catalog_candidat() -> dict[str, CandidatTileDef]:
    data = json.loads(_CATALOG_CANDIDAT_PATH.read_text(encoding="utf-8"))
    out: dict[str, CandidatTileDef] = {}
    valid_etiq = set(data["etiquettes"])
    for item in data["tiles"]:
        effs = tuple(
            CandidatEffectDef(
                etiquette=str(e["etiquette"]),
                code=str(e["code"]),
                description=str(e["description"]),
            )
            for e in item["etiquettes"]
        )
        for e in effs:
            if e.etiquette not in valid_etiq:
                raise ValueError(
                    f"Étiquette invalide {e.etiquette!r} sur {item['tile_id']!r}"
                )
        tdef = CandidatTileDef(
            tile_id=str(item["tile_id"]),
            num=int(item["num"]),
            name=str(item["name"]),
            famille=str(item["famille"]),
            protecteur=str(item["protecteur"]),
            voisin=str(item["voisin"]),
            places_chantier=int(item["places_chantier"]),
            places_en_jeu=int(item["places_en_jeu"]),
            repousse_enracinee=int(item["repousse_enracinee"]),
            etiquettes=effs,
        )
        out[tdef.tile_id] = tdef
    return dict(sorted(out.items(), key=lambda kv: kv[1].num))


CATALOG_CANDIDAT_30_TILES: dict[str, CandidatTileDef] = load_tiles_catalog_candidat()


def candidat_places_en_jeu(tile_id: str) -> int:
    """Retourne le nombre de places de Défenseur `En jeu` (0 ou 2) sous `v1_0_candidat`."""
    return CATALOG_CANDIDAT_30_TILES[tile_id].places_en_jeu
