"""Validation, gabarit initial et adaptateur Studio des contrats bi-composant v6.3 / v6.4.

Sources d'autorité :
- `docs/cadrage_tuiles_v6_3.md` & `contracts/tiles_canon_v6_3.schema.json` (Archive Passe 1)
- `docs/cadrage_v6_4.md` & `contracts/tiles_canon_v6_4.schema.json` (Canon actif v6.4 Passe 2)
Invariant `I07` : aucune vérification ni métrique de comptage de mots, de nombre de phrases
ou de nombre de conditions sur les textes de règles (`carte_joueur.texte_regle`).
"""

from __future__ import annotations

import copy
import html
import json
import re
from collections.abc import Mapping
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
CONTRACTS_DIR = ROOT / "contracts"
PANELS_DIR = CONTRACTS_DIR / "panels"
V6_3_SCHEMA_PATH = CONTRACTS_DIR / "tiles_canon_v6_3.schema.json"
V6_3_CONTRACT_PATH = CONTRACTS_DIR / "tiles_canon_v6_3.json"
V6_4_SCHEMA_PATH = CONTRACTS_DIR / "tiles_canon_v6_4.schema.json"
V6_4_CONTRACT_PATH = CONTRACTS_DIR / "tiles_canon_v6_4.json"
V6_5_SCHEMA_PATH = CONTRACTS_DIR / "tiles_canon_v6_5.schema.json"
V6_5_CONTRACT_PATH = CONTRACTS_DIR / "tiles_canon_v6_5.json"
V7_0_SCHEMA_PATH = CONTRACTS_DIR / "tiles_canon_v7_0.schema.json"
V7_0_CONTRACT_PATH = CONTRACTS_DIR / "tiles_canon_v7_0.json"
V8_0_SCHEMA_PATH = CONTRACTS_DIR / "tiles_canon_v8_0.schema.json"
V8_0_CONTRACT_PATH = CONTRACTS_DIR / "tiles_canon_v8_0.json"
V8_1_SCHEMA_PATH = CONTRACTS_DIR / "tiles_canon_v8_1.schema.json"
V8_1_CONTRACT_PATH = CONTRACTS_DIR / "tiles_canon_v8_1.json"
V9_0_SCHEMA_PATH = CONTRACTS_DIR / "tiles_canon_v9_0.schema.json"
V9_0_CONTRACT_PATH = CONTRACTS_DIR / "tiles_canon_v9_0.json"

MURS_PORTEURS_V6_3: tuple[str, ...] = (
    "M1_TEMPS_BATAILLE",
    "M2_CONSERVATION_THERMIQUE",
    "M3_INTEGRITE_PLATEAU_ET_ICONES",
    "M4_AUTONOMIE_PLANCHER_SOLO",
)

SLOTS_SPEC_30: tuple[tuple[str, str, str, str, str], ...] = (
    ("G1", "GARDIEN", "M", "R", "M>R"),
    ("G2", "GARDIEN", "R", "M", "R>M"),
    ("G3", "GARDIEN", "M", "O", "M>O"),
    ("G4", "GARDIEN", "O", "M", "O>M"),
    ("G5", "GARDIEN", "R", "O", "R>O"),
    ("G6", "GARDIEN", "O", "R", "O>R"),
    ("G7", "GARDIEN", "M", "H", "M>H"),
    ("G8", "GARDIEN", "M", "E", "M>E"),
    ("G9", "GARDIEN", "R", "H", "R>H"),
    ("G10", "GARDIEN", "R", "E", "R>E"),
    ("G11", "GARDIEN", "O", "H", "O>H"),
    ("G12", "GARDIEN", "O", "E", "O>E"),
    ("G13", "GARDIEN", "M", "I", "M>I"),
    ("G14", "GARDIEN", "R", "I", "R>I"),
    ("G15", "GARDIEN", "O", "I", "O>I"),
    ("R1", "REVE", "H", "E", "H>E"),
    ("R2", "REVE", "E", "H", "E>H"),
    ("R3", "REVE", "H", "M", "H>M"),
    ("R4", "REVE", "H", "R", "H>R"),
    ("R5", "REVE", "H", "O", "H>O"),
    ("R6", "REVE", "H", "I", "H>I"),
    ("R7", "REVE", "E", "M", "E>M"),
    ("R8", "REVE", "E", "R", "E>R"),
    ("R9", "REVE", "E", "O", "E>O"),
    ("R10", "REVE", "E", "I", "E>I"),
    ("M1", "CROISSANCE", "I", "M", "I>M"),
    ("M2", "CROISSANCE", "I", "R", "I>R"),
    ("M3", "CROISSANCE", "I", "O", "I>O"),
    ("M4", "CROISSANCE", "I", "H", "I>H"),
    ("M5", "CROISSANCE", "I", "E", "I>E"),
)

SLOTS_BY_ID: dict[str, tuple[str, str, str, str]] = {
    sid: (fam, orig, vois, alias) for sid, fam, orig, vois, alias in SLOTS_SPEC_30
}

LOCKED_GARDIEN_CASTING_V6_3: dict[str, str] = {
    "G1": "Le Jaguar",
    "G2": "L’Anaconda vert",
    "G3": "L’Atèle",
    "G4": "L’Ara rouge",
    "G5": "L’Iguane vert",
    "G6": "Le Toucan toco",
    "G7": "Le Tapir",
    "G8": "Le Boto",
    "G9": "Le Caïman noir",
    "G10": "La Matamata",
    "G11": "La Harpie féroce",
    "G12": "L’Ibijau",
    "G13": "Le Tamanoir",
    "G14": "Le Téju",
    "G15": "Le Colibri",
}

LOCKED_GARDIEN_CASTING_V7_0: dict[str, str] = {
    "G1": "Le Jaguar",
    "G2": "L’Anaconda vert",
    "G3": "L’Atèle",
    "G4": "L’Ara rouge",
    "G5": "L’Iguane vert",
    "G6": "Le Toucan toco",
    "G7": "Le Tapir",
    "G8": "Le Boto",
    "G9": "Le Caïman noir",
    "G10": "Le Serpent Corail",
    "G11": "Le Martin-pêcheur",
    "G12": "L’Ibijau",
    "G13": "Le Singe-Capucin",
    "G14": "Le Téju",
    "G15": "Le Colibri",
}

I_LISIERE_SLOTS: frozenset[str] = frozenset(
    {"G13", "G14", "G15", "R6", "R10", "M1", "M2", "M3", "M4", "M5"}
)
A0_AUTONOMOUS_SLOTS: frozenset[str] = frozenset({"R1", "R2", "R6", "R10", "M4", "M5"})

VALID_ICONES_GARDIEN: frozenset[str] = frozenset(
    {
        "ICONE_PARADE",
        "ICONE_PIEGEAGE",
        "ICONE_SABOTAGE",
        "ICONE_REVE",
        "ICONE_INSECTE",
        "ICONE_RESONANCE",
    }
)
VALID_ICONES_HORLOGE_V7_0: frozenset[str] = frozenset(
    {
        "ICONE_SABOTAGE",
        "ICONE_REVE",
        "ICONE_INSECTE",
        "ICONE_PIEGEAGE",
        "ICONE_PARADE",
        "ICONE_ALERTE",
    }
)
VALID_ICONES_DECLENCHEURS_V9_0: frozenset[str] = frozenset(
    {
        "ICONE_PARADE",
        "ICONE_FURTIVITE",
        "ICONE_ENTRAIDE",
    }
)
DECLENCHEUR_V9_TO_SLOTS: dict[str, list[int]] = {
    "ICONE_PARADE": [1, 2],
    "ICONE_FURTIVITE": [3, 4],
    "ICONE_ENTRAIDE": [5, 6],
}
DECLENCHEUR_V9_TO_CODE: dict[str, int] = {
    "ICONE_PARADE": 1,
    "ICONE_FURTIVITE": 2,
    "ICONE_ENTRAIDE": 3,
}
HORLOGE_ICON_TO_CODE_V7_0: dict[str, int] = {
    "ICONE_SABOTAGE": 1,
    "ICONE_REVE": 2,
    "ICONE_INSECTE": 3,
    "ICONE_PIEGEAGE": 4,
    "ICONE_PARADE": 5,
    "ICONE_ALERTE": 6,
}
VALID_ROLES_PORTES: frozenset[str] = frozenset(
    {
        "CATALYSEUR_EVEIL",
        "LEVIER_REVE",
        "ENRACINEMENT",
        "LOI_PASSIVE",
        "AUTONOMIE_A0",
        "TWIST_2K3",
    }
)
VALID_ROLES_PORTES_V7_0: frozenset[str] = frozenset(
    {
        "CARREFOUR",
        "ALLIANCE",
        "LEVIER_REVE",
        "LOI_PASSIVE",
        "AUTONOMIE_A0",
        "TWIST_FORT",
        "TWIST_LEGER",
    }
)
VALID_ROLES_PORTES_V8_0: frozenset[str] = frozenset(
    {
        "NEUTRE_BLANC",
        "CARREFOUR",
        "ALLIANCE",
        "LEVIER_REVE",
        "LOI_PASSIVE",
        "AUTONOMIE_A0",
        "PRO_EVEIL",
        "MANOEUVRE_REVE",
    }
)
VALID_PAIEMENTS: frozenset[str] = frozenset({"P_ARBRE", "P_PARI", "P_RANG", "P_SOUCHE"})
VALID_NATURES: frozenset[str] = frozenset({"ACTION", "LOI_PASSIVE"})
VALID_CYCLES: frozenset[str] = frozenset(
    {"DOUBLE_FACE_UPGRADE", "SIMPLE_CONTINU", "PASSIF_CONTINU"}
)
VALID_CYCLES_V7_0: frozenset[str] = frozenset(
    {"FACE_UNIQUE_HORLOGE", "SIMPLE_CONTINU", "PASSIF_CONTINU"}
)
VALID_ENGINE_SYNC_STATUSES: frozenset[str] = frozenset(
    {
        "DRAFT_V6_3",
        "DESIGNED_V6_3",
        "REFINED_V6_3",
        "REFINED_V6_4",
        "REFINED_V6_5",
        "CONTRAT_V7_0",
        "COEUR_BLANC_V8_0",
        "COEUR_BLANC_V8_1",
        "COEUR_BLANC_V9_0",
        "ACTIVE_VERIFIED",
    }
)
VALID_STATUTS_CONCEPTION: frozenset[str] = frozenset(
    {
        "A_CONCEVOIR",
        "PASSE_1_CREATIF",
        "PASSE_2_AFFINE",
        "VALIDE_V6_3",
        "VALIDE_V6_4",
        "VALIDE_V6_5",
        "CONTRAT_V7_0",
        "VALIDE_V7_0",
        "COEUR_BLANC_V8_0",
        "VALIDE_V8_0",
        "COEUR_BLANC_V8_1",
        "VALIDE_V8_1",
        "COEUR_BLANC_V9_0",
        "VALIDE_V9_0",
    }
)

BANNED_V7_0_RETIRED_TERMS: tuple[str, ...] = (
    "Furtivité",
    "Rive Piège",
    "Rive Sabotage",
    "Sentinelle",
    "pari",
    "encoche",
    "Résonance",
    "Bouclier de lisière",
    "Coordonnateur",
    "cale",
    "ponte",
    "passager",
    "Chaud",
    "Calme",
)

BANNED_V8_0_RETIRED_TERMS: tuple[str, ...] = (
    "Réglette",
    "rang",
    "dé retenu",
    "dé écarté",
    "Refroidir",
    "Surchauffe",
    "jeton Rouge",
    "jeton Bleu",
    "Écaille",
    "Ratissage",
    "Mode Charge",
    "Mode Assaut",
    "Territoire tenu",
    "Dépôt de Sabotage",
)

BANNED_V8_1_RETIRED_TERMS: tuple[str, ...] = (
    "Frappe à blanc",
    "frappe à blanc",
    "Passe-Muraille",
    "Nid joker",
    "joker Nid",
    "joker Repousse",
    "joker commun",
    "Tambour",
    "Chant",
    "posture couchée",
    "couchés sur place",
    "Inhalation choisie",
)

BANNED_V9_0_RETIRED_TERMS: tuple[str, ...] = (
    "Le Campement",
    "Harcèlement",
    "Défausse du tour",
    "La Confrontation",
    "L'Assaut",
    "L’Assaut",
    "Piste des Tours",
    "Croc",
    "Piège personnel",
    "Pièges personnels",
    "Semer au sac",
    "face Réflexion",
    "tirages bonus",
    "tirage bonus",
)

_FORBIDDEN_GARDIEN_ORGAN_GESTURE_RE = re.compile(
    r"(?i)^\s*(?:le|la|l['’])\s+(?:bec|coup\s+de|bond|langue|piqu[ée]|chant|étreinte|"
    r"affût|guet|sentier|terrier|voltige|cri|mirage|va-et-vient|griffe|serre|aile|queue|croc)\b"
)
_SENTENCE_PUNCT_RE = re.compile(r"[.!?]")
_PIC_CODE_RE = re.compile(r"^PIC_[A-Z0-9_]+$")
_TEMOIN_ID_RE = re.compile(r"^(G([1-9]|1[0-5])|R([1-9]|10)|M[1-5])_T[1-3]$")
_EMOJI_RE = re.compile(r"[\U0001F300-\U0001FAFF\u2600-\u27BF]")
_MINI_TUILE_FORBIDDEN_SYNTAX_RE = re.compile(r"[\[\]&‖]")
_INTERNAL_CODE_RE = re.compile(
    r"(?:\b(?:G(?:1[0-5]|[1-9])|R(?:10|[1-9])|M[1-5])\b|\b[HEMROI]·[1-5]\b)"
)
_V6_4_ARTICLE_PREFIX_RE = re.compile(r"^(?:Le |La |Les |L’)")
_V6_4_CALE_RE = re.compile(r"(?i)\bcal(?:e|es|er|ée|ées)\b")
_V6_4_RETIRED_TERMS_RE = re.compile(
    r"(?:(?i:dé\s+d['’]envol|mini-paravent|plume\s+de\s+vigie|\bmigrations?\b|\bbalayages?\b)|\bPlume\b)"
)
_V6_5_RETIRED_TERMS_RE = re.compile(
    r"(?i:en\s+avançant|double[\s-]frappe|double[\s-]bond|anti-double-bond)"
)
_V7_0_RETIRED_TERMS_RE = re.compile(
    "|".join(rf"\b{re.escape(t)}\b" for t in BANNED_V7_0_RETIRED_TERMS)
)

DEFAULT_REFERENTIEL_PICTOGRAMMES: dict[str, dict[str, str]] = {
    "PIC_ARBRE": {
        "code": "PIC_ARBRE",
        "categorie": "FORET",
        "libelle": "Arbre debout",
        "symbole": "🌳",
    },
    "PIC_SOUCHE": {
        "code": "PIC_SOUCHE",
        "categorie": "FORET",
        "libelle": "Souche (retournable en Arbre)",
        "symbole": "🪵",
    },
    "PIC_ROUTE": {
        "code": "PIC_ROUTE",
        "categorie": "FORET",
        "libelle": "Route forestière",
        "symbole": "🛣️",
    },
    "PIC_ENRACINEMENT": {
        "code": "PIC_ENRACINEMENT",
        "categorie": "FORET",
        "libelle": "Enracinement volontaire",
        "symbole": "🌱",
    },
    "PIC_DEFENSEUR": {
        "code": "PIC_DEFENSEUR",
        "categorie": "DEFENSE",
        "libelle": "Défenseur",
        "symbole": "🛡️",
    },
    "PIC_DEFENSEUR_ATTENTE": {
        "code": "PIC_DEFENSEUR_ATTENTE",
        "categorie": "DEFENSE",
        "libelle": "Défenseur en attente (bâtisseur / rive / Rêve)",
        "symbole": "♻️",
    },
    "PIC_PIEGE": {
        "code": "PIC_PIEGE",
        "categorie": "DEFENSE",
        "libelle": "Piège autonome",
        "symbole": "🪤",
    },
    "PIC_CROC": {
        "code": "PIC_CROC",
        "categorie": "ACCESSOIRES",
        "libelle": "Croc Reptile (réutilisable)",
        "symbole": "🦷",
    },
    "PIC_SABOTAGE": {
        "code": "PIC_SABOTAGE",
        "categorie": "SAC",
        "libelle": "Jeton Sabotage (sac opaque)",
        "symbole": "💥",
    },
    "PIC_ECAILLE": {
        "code": "PIC_ECAILLE",
        "categorie": "ACCESSOIRES",
        "libelle": "Jeton Sabotage Écaille (Reptiles)",
        "symbole": "🦎",
    },
    "PIC_DES_PARAVENT": {
        "code": "PIC_DES_PARAVENT",
        "categorie": "SAC",
        "libelle": "Dés lancés sous paravent",
        "symbole": "🎲",
    },
    "PIC_ROUGE": {
        "code": "PIC_ROUGE",
        "categorie": "MACHINES",
        "libelle": "Jeton Puissance Rouge (+1)",
        "symbole": "🔴",
    },
    "PIC_BLEU": {
        "code": "PIC_BLEU",
        "categorie": "MACHINES",
        "libelle": "Jeton Surchauffe Bleu (−1 tous modes)",
        "symbole": "🔵",
    },
    "PIC_RECUL": {
        "code": "PIC_RECUL",
        "categorie": "MACHINES",
        "libelle": "Recul de machine (−1 parcelle)",
        "symbole": "⏪",
    },
    "PIC_CALE": {
        "code": "PIC_CALE",
        "categorie": "ACCESSOIRES",
        "libelle": "Cale sous machine mobile (Reptiles)",
        "symbole": "🧱",
    },
    "PIC_ALTERATION": {
        "code": "PIC_ALTERATION",
        "categorie": "ACCESSOIRES",
        "libelle": "Jeton Altération (Entités)",
        "symbole": "🌀",
    },
    "PIC_RANG_MACHINE": {
        "code": "PIC_RANG_MACHINE",
        "categorie": "PISTE_TACTIQUES",
        "libelle": "Rang de machine sur la Réglette 1–6",
        "symbole": "🔢",
    },
    "PIC_REVE": {
        "code": "PIC_REVE",
        "categorie": "PISTE_TACTIQUES",
        "libelle": "Tuile Rêve sur la Réglette 1–6",
        "symbole": "🌙",
    },
    "PIC_AVANCEE_REVE": {
        "code": "PIC_AVANCEE_REVE",
        "categorie": "PISTE_TACTIQUES",
        "libelle": "Déplacement / avancée de Rêve",
        "symbole": "⬅️",
    },
    "PIC_ANNULATION": {
        "code": "PIC_ANNULATION",
        "categorie": "PISTE_TACTIQUES",
        "libelle": "Machine annulée (jeton incliné 90°)",
        "symbole": "🚫",
    },
    "PIC_PARI_ENCOCHE": {
        "code": "PIC_PARI_ENCOCHE",
        "categorie": "PISTE_GARDIENS",
        "libelle": "Encoche / sécurisation de pari Gardien",
        "symbole": "⭐",
    },
    "PIC_RESONANCE": {
        "code": "PIC_RESONANCE",
        "categorie": "PISTE_GARDIENS",
        "libelle": "Icône Résonance / cascade de Gardiens",
        "symbole": "🔔",
    },
    "PIC_TAMBOUR": {
        "code": "PIC_TAMBOUR",
        "categorie": "ACCESSOIRES",
        "libelle": "Chamane Tambour (Humains)",
        "symbole": "🥁",
    },
    "PIC_CHANT": {
        "code": "PIC_CHANT",
        "categorie": "ACCESSOIRES",
        "libelle": "Chamane Chant (Humains)",
        "symbole": "🎶",
    },
    "PIC_DUEL": {
        "code": "PIC_DUEL",
        "categorie": "ACCESSOIRES",
        "libelle": "Jeton Duel — Défi / Territoire tenu (Mammifères)",
        "symbole": "⚔️",
    },
    "PIC_PLUME": {
        "code": "PIC_PLUME",
        "categorie": "ACCESSOIRES",
        "libelle": "Plume de Vigie — Chaud / Calme (Oiseaux)",
        "symbole": "🪶",
    },
    "PIC_PERCHOIR": {
        "code": "PIC_PERCHOIR",
        "categorie": "ACCESSOIRES",
        "libelle": "Perchoir de Vigie & Dé d’Envol (Oiseaux)",
        "symbole": "🦅",
    },
    "PIC_INSECTE": {
        "code": "PIC_INSECTE",
        "categorie": "ESSAIM",
        "libelle": "Jeton Insecte (exclusif lisières de I)",
        "symbole": "🐜",
    },
    "PIC_NID": {
        "code": "PIC_NID",
        "categorie": "ESSAIM",
        "libelle": "Nid de l’Essaim (exclusif lisières de I)",
        "symbole": "🪹",
    },
    "PIC_MIGRATION": {
        "code": "PIC_MIGRATION",
        "categorie": "ESSAIM",
        "libelle": "Migration / phorésie de l’Essaim",
        "symbole": "➡️",
    },
    "PIC_LOI_PASSIVE": {
        "code": "PIC_LOI_PASSIVE",
        "categorie": "ACTION",
        "libelle": "Loi passive permanente",
        "symbole": "⚖️",
    },
    "PIC_TWIST": {
        "code": "PIC_TWIST",
        "categorie": "ACTION",
        "libelle": "Brique-Twist 2K3",
        "symbole": "⚡",
    },
}


def _build_default_referentiel_pictogrammes_v6_4() -> dict[str, dict[str, str]]:
    ref = copy.deepcopy(DEFAULT_REFERENTIEL_PICTOGRAMMES)
    ref.pop("PIC_PLUME", None)
    ref["PIC_PERCHOIR"]["libelle"] = "Perchoir de Vigie — Chaud / Calme & jeton caché (Oiseaux)"
    ref["PIC_MIGRATION"]["libelle"] = "Déplacement / phorésie de l’Essaim"
    ref["PIC_ANNULATION"]["libelle"] = "Étouffer une machine (jeton incliné 90°, dé retiré)"
    ref["PIC_AVANCEE_REVE"]["libelle"] = "Glisser un Rêve sur la Réglette 1–6"
    ref["PIC_RESONANCE"]["libelle"] = "Icône Résonance (dernier pari glissé en encoche)"
    ref["PIC_CALE"]["libelle"] = "Cale sous machine mobile (exclusif Caïman noir)"
    return ref


DEFAULT_REFERENTIEL_PICTOGRAMMES_V6_4: dict[str, dict[str, str]] = (
    _build_default_referentiel_pictogrammes_v6_4()
)

DEFAULT_REFERENTIEL_PICTOGRAMMES_V7_0: dict[str, dict[str, str]] = {
    # 1. Piste-horloge (6)
    "PIC_SABOTAGE": {
        "code": "PIC_SABOTAGE",
        "categorie": "PISTE_HORLOGE",
        "libelle": "Icône Sabotage (Aube · révélation Sabotage ou Écaille)",
        "symbole": "💥",
    },
    "PIC_REVE": {
        "code": "PIC_REVE",
        "categorie": "PISTE_HORLOGE",
        "libelle": "Icône Rêve (Aube · résolution d’un Rêve défendu)",
        "symbole": "🌙",
    },
    "PIC_INSECTE": {
        "code": "PIC_INSECTE",
        "categorie": "PISTE_HORLOGE",
        "libelle": "Icône Insecte (Aube · déviation ±1, Production de Nid ou Parade Insecte)",
        "symbole": "🐜",
    },
    "PIC_PIEGEAGE": {
        "code": "PIC_PIEGEAGE",
        "categorie": "PISTE_HORLOGE",
        "libelle": "Icône Piégeage (Bataille · frappe parée par Croc ou Piège personnel)",
        "symbole": "🪤",
    },
    "PIC_PARADE": {
        "code": "PIC_PARADE",
        "categorie": "PISTE_HORLOGE",
        "libelle": "Icône Parade (Bataille · Parade classique à 0 Insecte défaussé)",
        "symbole": "🛡️",
    },
    "PIC_ALERTE": {
        "code": "PIC_ALERTE",
        "categorie": "PISTE_HORLOGE",
        "libelle": "Icône Alerte (Bataille · frappe sur parcelle réelle ni parée ni piégée)",
        "symbole": "🚨",
    },
    # 2. Marqueurs de nature (2)
    "PIC_TWIST": {
        "code": "PIC_TWIST",
        "categorie": "NATURE",
        "libelle": "Brique-Twist (plein = Fort 2K3, contour = Léger C6)",
        "symbole": "⚡",
    },
    "PIC_LOI_PASSIVE": {
        "code": "PIC_LOI_PASSIVE",
        "categorie": "NATURE",
        "libelle": "Loi passive permanente",
        "symbole": "⚖️",
    },
    # 3. États & actions du Cœur (7)
    "PIC_DEBOUT": {
        "code": "PIC_DEBOUT",
        "categorie": "ACTIONS_COEUR",
        "libelle": "Posture Debout & Relever un Défenseur couché",
        "symbole": "🧍",
    },
    "PIC_REDRESSER": {
        "code": "PIC_REDRESSER",
        "categorie": "ACTIONS_COEUR",
        "libelle": "Redresser un Gardien incliné à 90°",
        "symbole": "↩️",
    },
    "PIC_BLEU": {
        "code": "PIC_BLEU",
        "categorie": "ACTIONS_COEUR",
        "libelle": "Bleu Surchauffe (−1 tous modes · Refroidir / Charge)",
        "symbole": "🔵",
    },
    "PIC_RECUL": {
        "code": "PIC_RECUL",
        "categorie": "ACTIONS_COEUR",
        "libelle": "Reculer une machine (−1 parcelle vers la bordure)",
        "symbole": "⏪",
    },
    "PIC_ETOUFFER": {
        "code": "PIC_ETOUFFER",
        "categorie": "ACTIONS_COEUR",
        "libelle": "Étouffer une machine (jeton à 90°, dé retiré)",
        "symbole": "🚫",
    },
    "PIC_GLISSER": {
        "code": "PIC_GLISSER",
        "categorie": "ACTIONS_COEUR",
        "libelle": "Glisser un Rêve vers un rang libre de la Réglette",
        "symbole": "⬅️",
    },
    "PIC_DE_ECARTE": {
        "code": "PIC_DE_ECARTE",
        "categorie": "ACTIONS_COEUR",
        "libelle": "Dé écarté visible jusqu’au ménage",
        "symbole": "🎲",
    },
    # 4. Topologie & supports (5)
    "PIC_ARBRE": {
        "code": "PIC_ARBRE",
        "categorie": "TOPOLOGIE_SUPPORTS",
        "libelle": "Arbre debout (forêt intacte & verso Repousse)",
        "symbole": "🌳",
    },
    "PIC_ROUTE": {
        "code": "PIC_ROUTE",
        "categorie": "TOPOLOGIE_SUPPORTS",
        "libelle": "Route Forestière (saut radial ou barrage)",
        "symbole": "🛣️",
    },
    "PIC_RANG": {
        "code": "PIC_RANG",
        "categorie": "TOPOLOGIE_SUPPORTS",
        "libelle": "Rang 1–6 de la Réglette des Tactiques",
        "symbole": "🔢",
    },
    "PIC_RANG_JUMEAU": {
        "code": "PIC_RANG_JUMEAU",
        "categorie": "TOPOLOGIE_SUPPORTS",
        "libelle": "Rang jumeau sur la Réglette (1↔4, 2↔5, 3↔6)",
        "symbole": "🔄",
    },
    "PIC_DEPOT": {
        "code": "PIC_DEPOT",
        "categorie": "TOPOLOGIE_SUPPORTS",
        "libelle": "Dépôt commun de Sabotage (2 places, 4 jetons finis)",
        "symbole": "🛢️",
    },
    # 5. Accessoires 3 + 3 & Nids (8)
    "PIC_DUEL": {
        "code": "PIC_DUEL",
        "categorie": "ACCESSOIRES_ET_NIDS",
        "libelle": "Jeton Duel — Défi / Territoire tenu (Mammifères)",
        "symbole": "⚔️",
    },
    "PIC_CROC": {
        "code": "PIC_CROC",
        "categorie": "ACCESSOIRES_ET_NIDS",
        "libelle": "Croc Reptile (pare en 1er, revient en réserve)",
        "symbole": "🦷",
    },
    "PIC_ECAILLE": {
        "code": "PIC_ECAILLE",
        "categorie": "ACCESSOIRES_ET_NIDS",
        "libelle": "Jeton Écaille semé au sac (Reptiles)",
        "symbole": "🦎",
    },
    "PIC_VIGIE": {
        "code": "PIC_VIGIE",
        "categorie": "ACCESSOIRES_ET_NIDS",
        "libelle": "Vigie mobile sans polarité (Oiseaux)",
        "symbole": "🦅",
    },
    "PIC_TAMBOUR": {
        "code": "PIC_TAMBOUR",
        "categorie": "ACCESSOIRES_ET_NIDS",
        "libelle": "Chamane Tambour (Humains)",
        "symbole": "🥁",
    },
    "PIC_CHANT": {
        "code": "PIC_CHANT",
        "categorie": "ACCESSOIRES_ET_NIDS",
        "libelle": "Chamane Chant (Humains)",
        "symbole": "🎶",
    },
    "PIC_ALTERATION": {
        "code": "PIC_ALTERATION",
        "categorie": "ACCESSOIRES_ET_NIDS",
        "libelle": "Jeton Altération (Entités)",
        "symbole": "🌀",
    },
    "PIC_NID": {
        "code": "PIC_NID",
        "categorie": "ACCESSOIRES_ET_NIDS",
        "libelle": "Nid de l’Essaim (exclusif lisières de I)",
        "symbole": "🪹",
    },
}

DEFAULT_REFERENTIEL_PICTOGRAMMES_V8_0: dict[str, dict[str, str]] = {
    # 1. La Piste des Gardiens (6)
    "PIC_SABOTAGE": {
        "code": "PIC_SABOTAGE",
        "categorie": "PISTE_GARDIENS",
        "libelle": "Icône Sabotage (Aube · résolution d’un Sabotage de joueur)",
        "symbole": "💥",
    },
    "PIC_REVE": {
        "code": "PIC_REVE",
        "categorie": "PISTE_GARDIENS",
        "libelle": "Icône Rêve (Aube · clôture d’un Rêve défendu)",
        "symbole": "🌙",
    },
    "PIC_INSECTE": {
        "code": "PIC_INSECTE",
        "categorie": "PISTE_GARDIENS",
        "libelle": "Icône Insecte (Aube · chaque Éclosion et chaque Harcèlement)",
        "symbole": "🐜",
    },
    "PIC_PIEGEAGE": {
        "code": "PIC_PIEGEAGE",
        "categorie": "PISTE_GARDIENS",
        "libelle": "Icône Piégeage (Bataille · frappe parée par un Piège)",
        "symbole": "🪤",
    },
    "PIC_PARADE": {
        "code": "PIC_PARADE",
        "categorie": "PISTE_GARDIENS",
        "libelle": "Icône Parade (Bataille · toute Parade classique réussie)",
        "symbole": "🛡️",
    },
    "PIC_ALERTE": {
        "code": "PIC_ALERTE",
        "categorie": "PISTE_GARDIENS",
        "libelle": "Icône Alerte (Bataille · toute Percée)",
        "symbole": "🚨",
    },
    # 2. Marqueurs de nature & mode (2)
    "PIC_NEUTRE": {
        "code": "PIC_NEUTRE",
        "categorie": "NATURE",
        "libelle": "Tuile neutre à blanc (Cœur V8 pur · 0 pouvoir Recto)",
        "symbole": "⬜",
    },
    "PIC_LOI_PASSIVE": {
        "code": "PIC_LOI_PASSIVE",
        "categorie": "NATURE",
        "libelle": "Loi passive locale de colonne (max 2 sur 30)",
        "symbole": "⚖️",
    },
    # 3. Les 6 Verbes officiels du Cœur V8 (6)
    "PIC_RECUL": {
        "code": "PIC_RECUL",
        "categorie": "ACTIONS_COEUR",
        "libelle": "Reculer (−1 parcelle survivante vers la bordure)",
        "symbole": "⏪",
    },
    "PIC_ETOUFFER": {
        "code": "PIC_ETOUFFER",
        "categorie": "ACTIONS_COEUR",
        "libelle": "Étouffer (retirer le marqueur d’engagement de la piste)",
        "symbole": "🚫",
    },
    "PIC_ALTERATION": {
        "code": "PIC_ALTERATION",
        "categorie": "ACTIONS_COEUR",
        "libelle": "Altérer (circuit fermé de 3 Altérations · Entités)",
        "symbole": "🌀",
    },
    "PIC_SEMER": {
        "code": "PIC_SEMER",
        "categorie": "ACTIONS_COEUR",
        "libelle": "Semer au sac (1 Sabotage disponible du Campement)",
        "symbole": "🎒",
    },
    "PIC_GLISSER": {
        "code": "PIC_GLISSER",
        "categorie": "ACTIONS_COEUR",
        "libelle": "Glisser un Rêve vers une colonne libre",
        "symbole": "⬅️",
    },
    "PIC_PONDRE": {
        "code": "PIC_PONDRE",
        "categorie": "ACTIONS_COEUR",
        "libelle": "Pondre k (circuit fermé de 5 Insectes · Essaim)",
        "symbole": "🥚",
    },
    # 4. Topologie & supports V8 (4)
    "PIC_ARBRE": {
        "code": "PIC_ARBRE",
        "categorie": "TOPOLOGIE_SUPPORTS",
        "libelle": "Arbre debout & verso Repousse",
        "symbole": "🌳",
    },
    "PIC_DERNIER_REMPART": {
        "code": "PIC_DERNIER_REMPART",
        "categorie": "TOPOLOGIE_SUPPORTS",
        "libelle": "Dernier Rempart du rayon (Coupe rase sur Percée)",
        "symbole": "🪵",
    },
    "PIC_COLONNE": {
        "code": "PIC_COLONNE",
        "categorie": "TOPOLOGIE_SUPPORTS",
        "libelle": "Colonne 1–6 de La fumée du cigare",
        "symbole": "🔢",
    },
    "PIC_CAMPEMENT": {
        "code": "PIC_CAMPEMENT",
        "categorie": "TOPOLOGIE_SUPPORTS",
        "libelle": "Le Campement (2 places, N−1 Sabotages au départ)",
        "symbole": "🏕️",
    },
    # 5. Accessoires & Nids V8 (6)
    "PIC_DUEL": {
        "code": "PIC_DUEL",
        "categorie": "ACCESSOIRES_ET_NIDS",
        "libelle": "Jeton Duel mono-face (Mammifères)",
        "symbole": "⚔️",
    },
    "PIC_CROC": {
        "code": "PIC_CROC",
        "categorie": "ACCESSOIRES_ET_NIDS",
        "libelle": "Croc fondateur et agile (Reptiles)",
        "symbole": "🦷",
    },
    "PIC_VIGIE": {
        "code": "PIC_VIGIE",
        "categorie": "ACCESSOIRES_ET_NIDS",
        "libelle": "Figurine Vigie & Ralliement (Oiseaux)",
        "symbole": "🦅",
    },
    "PIC_TAMBOUR": {
        "code": "PIC_TAMBOUR",
        "categorie": "ACCESSOIRES_ET_NIDS",
        "libelle": "Chamane Tambour — 2 Étouffements (Humains)",
        "symbole": "🥁",
    },
    "PIC_CHANT": {
        "code": "PIC_CHANT",
        "categorie": "ACCESSOIRES_ET_NIDS",
        "libelle": "Chamane Chant — Dérive Passe-Muraille (Humains)",
        "symbole": "🎶",
    },
    "PIC_NID": {
        "code": "PIC_NID",
        "categorie": "ACCESSOIRES_ET_NIDS",
        "libelle": "Nid de l’Essaim (Éclosion & joker Repousse)",
        "symbole": "🪹",
    },
}

DEFAULT_REFERENTIEL_PICTOGRAMMES_V8_1: dict[str, dict[str, str]] = {
    # 1. La Piste des Gardiens (6)
    "PIC_SABOTAGE": {
        "code": "PIC_SABOTAGE",
        "categorie": "PISTE_GARDIENS",
        "libelle": "Icône Sabotage (Aube · résolution d’un Sabotage de joueur)",
        "symbole": "💥",
    },
    "PIC_REVE": {
        "code": "PIC_REVE",
        "categorie": "PISTE_GARDIENS",
        "libelle": "Icône Rêve (Aube · clôture d’un Rêve défendu)",
        "symbole": "🌙",
    },
    "PIC_INSECTE": {
        "code": "PIC_INSECTE",
        "categorie": "PISTE_GARDIENS",
        "libelle": "Icône Insecte (Aube · chaque Éclosion et chaque Harcèlement)",
        "symbole": "🐜",
    },
    "PIC_PIEGEAGE": {
        "code": "PIC_PIEGEAGE",
        "categorie": "PISTE_GARDIENS",
        "libelle": "Icône Piégeage (Bataille · frappe parée par un Piège, bouclier des Défenseurs)",
        "symbole": "🪤",
    },
    "PIC_PARADE": {
        "code": "PIC_PARADE",
        "categorie": "PISTE_GARDIENS",
        "libelle": "Icône Parade (Bataille · toute Parade classique réussie)",
        "symbole": "🛡️",
    },
    "PIC_ALERTE": {
        "code": "PIC_ALERTE",
        "categorie": "PISTE_GARDIENS",
        "libelle": "Icône Alerte (Bataille · toute Percée)",
        "symbole": "🚨",
    },
    # 2. Marqueurs de nature & mode (2)
    "PIC_NEUTRE": {
        "code": "PIC_NEUTRE",
        "categorie": "NATURE",
        "libelle": "Tuile neutre à blanc (Cœur V8.1 pur · 0 pouvoir Recto)",
        "symbole": "⬜",
    },
    "PIC_LOI_PASSIVE": {
        "code": "PIC_LOI_PASSIVE",
        "categorie": "NATURE",
        "libelle": "Loi passive locale de colonne (max 2 sur 30)",
        "symbole": "⚖️",
    },
    # 3. Les 6 Verbes officiels du Cœur V8.1 (6)
    "PIC_RECUL": {
        "code": "PIC_RECUL",
        "categorie": "ACTIONS_COEUR",
        "libelle": "Reculer (−1 parcelle survivante vers la bordure)",
        "symbole": "⏪",
    },
    "PIC_ETOUFFER": {
        "code": "PIC_ETOUFFER",
        "categorie": "ACTIONS_COEUR",
        "libelle": "Étouffer (Mode Étouffement à 2 pions : retire 1 marqueur d’engagement de la piste)",
        "symbole": "🚫",
    },
    "PIC_ALTERATION": {
        "code": "PIC_ALTERATION",
        "categorie": "ACTIONS_COEUR",
        "libelle": "Altérer (circuit fermé de 3 Altérations · Marche arrière en Étape 5)",
        "symbole": "🌀",
    },
    "PIC_SEMER": {
        "code": "PIC_SEMER",
        "categorie": "ACTIONS_COEUR",
        "libelle": "Semer au sac (1 Sabotage disponible du Campement)",
        "symbole": "🎒",
    },
    "PIC_GLISSER": {
        "code": "PIC_GLISSER",
        "categorie": "ACTIONS_COEUR",
        "libelle": "Glisser un Rêve vers la colonne libre à gauche (Mode Dérive à 1 pion)",
        "symbole": "⬅️",
    },
    "PIC_PONDRE": {
        "code": "PIC_PONDRE",
        "categorie": "ACTIONS_COEUR",
        "libelle": "Pondre k (circuit fermé de 5 Insectes · Essaim)",
        "symbole": "🥚",
    },
    # 4. Topologie & supports V8.1 (5)
    "PIC_ARBRE": {
        "code": "PIC_ARBRE",
        "categorie": "TOPOLOGIE_SUPPORTS",
        "libelle": "Arbre debout & verso Repousse",
        "symbole": "🌳",
    },
    "PIC_DERNIER_REMPART": {
        "code": "PIC_DERNIER_REMPART",
        "categorie": "TOPOLOGIE_SUPPORTS",
        "libelle": "Dernier Rempart du rayon (Coupe rase sur Percée)",
        "symbole": "🪵",
    },
    "PIC_COLONNE": {
        "code": "PIC_COLONNE",
        "categorie": "TOPOLOGIE_SUPPORTS",
        "libelle": "Colonne 1–6 de La fumée du cigare (entrée exclusive Rêve en col. 6)",
        "symbole": "🔢",
    },
    "PIC_CAMPEMENT": {
        "code": "PIC_CAMPEMENT",
        "categorie": "TOPOLOGIE_SUPPORTS",
        "libelle": "Le Campement (2 places, N Sabotages tous posés au départ)",
        "symbole": "🏕️",
    },
    "PIC_MARCHE_ARRIERE": {
        "code": "PIC_MARCHE_ARRIERE",
        "categorie": "TOPOLOGIE_SUPPORTS",
        "libelle": "Marche arrière d’une machine altérée (Derrière à Seuil +0 puis Recul)",
        "symbole": "↩️",
    },
    # 5. Accessoires & Nids V8.1 (5)
    "PIC_DUEL": {
        "code": "PIC_DUEL",
        "categorie": "ACCESSOIRES_ET_NIDS",
        "libelle": "Jeton Duel mono-face (Mammifères)",
        "symbole": "⚔️",
    },
    "PIC_CROC": {
        "code": "PIC_CROC",
        "categorie": "ACCESSOIRES_ET_NIDS",
        "libelle": "Croc fondateur et agile (Reptiles)",
        "symbole": "🦷",
    },
    "PIC_VIGIE": {
        "code": "PIC_VIGIE",
        "categorie": "ACCESSOIRES_ET_NIDS",
        "libelle": "Figurine Vigie & Ralliement (Oiseaux)",
        "symbole": "🦅",
    },
    "PIC_CHAMANE": {
        "code": "PIC_CHAMANE",
        "categorie": "ACCESSOIRES_ET_NIDS",
        "libelle": "Chamane identique à accès universel dès le 1er pion (Humains)",
        "symbole": "🪶",
    },
    "PIC_NID": {
        "code": "PIC_NID",
        "categorie": "ACCESSOIRES_ET_NIDS",
        "libelle": "Nid de l’Essaim (Éclosion & conversion finale de Souches)",
        "symbole": "🪹",
    },
}

DEFAULT_REFERENTIEL_PICTOGRAMMES_V9_0: dict[str, dict[str, str]] = {
    # 1. La Piste des Gardiens V9 : 3 déclencheurs × 2 emplacements + Témoin d'Éveil (4)
    "PIC_PARADE": {
        "code": "PIC_PARADE",
        "categorie": "PISTE_GARDIENS",
        "libelle": "Déclencheur Parade (Mammifères · toute Parade classique réussie)",
        "symbole": "🛡️",
    },
    "PIC_FURTIVITE": {
        "code": "PIC_FURTIVITE",
        "categorie": "PISTE_GARDIENS",
        "libelle": "Déclencheur Furtivité (Reptiles · Saboteur résolu ou Piège déclenché)",
        "symbole": "🦊",
    },
    "PIC_ENTRAIDE": {
        "code": "PIC_ENTRAIDE",
        "categorie": "PISTE_GARDIENS",
        "libelle": "Déclencheur Entraide (Oiseaux · Construction, Rêve ou Parade mobilisant ≥ 2 Peuples)",
        "symbole": "🤝",
    },
    "PIC_TEMOIN_EVEIL": {
        "code": "PIC_TEMOIN_EVEIL",
        "categorie": "PISTE_GARDIENS",
        "libelle": "Pion Témoin d’Éveil (matérialise l’absence de Percée dans le tour)",
        "symbole": "🌅",
    },
    # 2. Marqueurs de nature & mode (2)
    "PIC_NEUTRE": {
        "code": "PIC_NEUTRE",
        "categorie": "NATURE",
        "libelle": "Tuile neutre à blanc (Cœur V9.0 pur · 0 pouvoir Recto)",
        "symbole": "⬜",
    },
    "PIC_LOI_PASSIVE": {
        "code": "PIC_LOI_PASSIVE",
        "categorie": "NATURE",
        "libelle": "Loi passive locale de colonne (max 2 sur 30)",
        "symbole": "⚖️",
    },
    # 3. Les 5 Verbes officiels du Cœur V9 (5)
    "PIC_RECUL": {
        "code": "PIC_RECUL",
        "categorie": "ACTIONS_COEUR",
        "libelle": "Reculer (−1 parcelle survivante vers la bordure)",
        "symbole": "⏪",
    },
    "PIC_ETOUFFER": {
        "code": "PIC_ETOUFFER",
        "categorie": "ACTIONS_COEUR",
        "libelle": "Étouffer (Mode Étouffement à 2 pions : renvoie 1 jeton Machine au sac)",
        "symbole": "🚫",
    },
    "PIC_ALTERATION": {
        "code": "PIC_ALTERATION",
        "categorie": "ACTIONS_COEUR",
        "libelle": "Altérer (circuit fermé de 3 Altérations · Marche arrière en Étape 4.B)",
        "symbole": "🌀",
    },
    "PIC_GLISSER": {
        "code": "PIC_GLISSER",
        "categorie": "ACTIONS_COEUR",
        "libelle": "Glisser un Rêve vers la colonne libre à gauche (Mode Dérive à 1 pion)",
        "symbole": "⬅️",
    },
    "PIC_PONDRE": {
        "code": "PIC_PONDRE",
        "categorie": "ACTIONS_COEUR",
        "libelle": "Pondre k (circuit fermé de 5 Insectes · Essaim)",
        "symbole": "🥚",
    },
    # 4. Topologie, Sac, Sabotage & Patron V9 (7)
    "PIC_ARBRE": {
        "code": "PIC_ARBRE",
        "categorie": "TOPOLOGIE_SUPPORTS",
        "libelle": "Arbre debout & verso Repousse",
        "symbole": "🌳",
    },
    "PIC_DERNIER_REMPART": {
        "code": "PIC_DERNIER_REMPART",
        "categorie": "TOPOLOGIE_SUPPORTS",
        "libelle": "Dernier Rempart du rayon (Coupe rase sur Percée)",
        "symbole": "🪵",
    },
    "PIC_COLONNE_EVOLUTIVE": {
        "code": "PIC_COLONNE_EVOLUTIVE",
        "categorie": "TOPOLOGIE_SUPPORTS",
        "libelle": "Tuile Colonne recto-verso 1–6 (horloge des 7 tours & entrée Rêve col. 6)",
        "symbole": "🔢",
    },
    "PIC_SABOTEUR_SAC": {
        "code": "PIC_SABOTEUR_SAC",
        "categorie": "TOPOLOGIE_SUPPORTS",
        "libelle": "Défenseur saboteur infiltré dans le sac (≤ 1 par joueur, Recul + Furtivité)",
        "symbole": "🎒",
    },
    "PIC_PATRON": {
        "code": "PIC_PATRON",
        "categorie": "TOPOLOGIE_SUPPORTS",
        "libelle": "Le Patron persistant dès T1 (Coupe rase + démontage d’1 tuile active)",
        "symbole": "🎩",
    },
    "PIC_MARCHE_ARRIERE": {
        "code": "PIC_MARCHE_ARRIERE",
        "categorie": "TOPOLOGIE_SUPPORTS",
        "libelle": "Marche arrière d’une machine altérée (Derrière à Seuil +0 puis Recul)",
        "symbole": "↩️",
    },
    "PIC_INSECTE": {
        "code": "PIC_INSECTE",
        "categorie": "TOPOLOGIE_SUPPORTS",
        "libelle": "Insecte de l’Essaim (appoint de Parade classique + Entraide)",
        "symbole": "🐜",
    },
    # 5. Accessoires & Nids V9 (6)
    "PIC_DUEL": {
        "code": "PIC_DUEL",
        "categorie": "ACCESSOIRES_ET_NIDS",
        "libelle": "Jeton Duel d’entrée seule (Mammifères)",
        "symbole": "⚔️",
    },
    "PIC_PIEGE": {
        "code": "PIC_PIEGE",
        "categorie": "ACCESSOIRES_ET_NIDS",
        "libelle": "Circuit fermé de 2 Pièges répulsifs exclusifs (Reptiles)",
        "symbole": "🪤",
    },
    "PIC_VIGIE": {
        "code": "PIC_VIGIE",
        "categorie": "ACCESSOIRES_ET_NIDS",
        "libelle": "Figurine Vigie ouvrant rayon et 2 frontières & 2 dés permanents (Oiseaux)",
        "symbole": "🦅",
    },
    "PIC_CHAMANE": {
        "code": "PIC_CHAMANE",
        "categorie": "ACCESSOIRES_ET_NIDS",
        "libelle": "Chamanes à accès universel dès la 1re vague (Humains)",
        "symbole": "🪶",
    },
    "PIC_REVE": {
        "code": "PIC_REVE",
        "categorie": "ACCESSOIRES_ET_NIDS",
        "libelle": "Tuile Rêve à 2 places max (entrée col. 6 · passage unique 1 → 6)",
        "symbole": "🌙",
    },
    "PIC_NID": {
        "code": "PIC_NID",
        "categorie": "ACCESSOIRES_ET_NIDS",
        "libelle": "Nid de l’Essaim (Éclosion 4.A.3 & conversion finale en Repousse)",
        "symbole": "🪹",
    },
}

_V8_0_RETIRED_TERMS_RE = re.compile(
    "|".join(rf"\b{re.escape(t)}\b" for t in BANNED_V8_0_RETIRED_TERMS)
)
_V8_1_RETIRED_TERMS_RE = re.compile(
    "|".join(rf"\b{re.escape(t)}\b" for t in BANNED_V8_1_RETIRED_TERMS)
)
_V9_0_RETIRED_TERMS_RE = re.compile(
    "|".join(rf"\b{re.escape(t)}\b" for t in BANNED_V9_0_RETIRED_TERMS)
)


def _norm_apostrophe(text: str) -> str:
    return text.strip().replace("'", "’")


def is_v9_0_tiles_contract(doc: Mapping[str, Any]) -> bool:
    """Retourne True si `doc` suit le schéma bi-composant v9.0."""
    meta = doc.get("_meta")
    return isinstance(meta, Mapping) and str(meta.get("schema_version", "")).startswith("9.0.")


def is_v8_1_tiles_contract(doc: Mapping[str, Any]) -> bool:
    """Retourne True si `doc` suit le schéma bi-composant v8.1."""
    meta = doc.get("_meta")
    return isinstance(meta, Mapping) and str(meta.get("schema_version", "")).startswith("8.1.")


def is_v8_0_tiles_contract(doc: Mapping[str, Any]) -> bool:
    """Retourne True si `doc` suit le schéma bi-composant v8.0."""
    meta = doc.get("_meta")
    return isinstance(meta, Mapping) and str(meta.get("schema_version", "")).startswith("8.0.")


def is_v7_0_tiles_contract(doc: Mapping[str, Any]) -> bool:
    """Retourne True si `doc` suit le schéma bi-composant v7.0."""
    meta = doc.get("_meta")
    return isinstance(meta, Mapping) and str(meta.get("schema_version", "")).startswith("7.0.")


def is_v6_5_tiles_contract(doc: Mapping[str, Any]) -> bool:
    """Retourne True si `doc` suit le schéma bi-composant v6.5."""
    meta = doc.get("_meta")
    return isinstance(meta, Mapping) and str(meta.get("schema_version", "")).startswith("6.5.")


def is_v6_4_tiles_contract(doc: Mapping[str, Any]) -> bool:
    """Retourne True si `doc` suit le schéma bi-composant v6.4."""
    meta = doc.get("_meta")
    return isinstance(meta, Mapping) and str(meta.get("schema_version", "")).startswith("6.4.")


def is_v6_3_tiles_contract(doc: Mapping[str, Any]) -> bool:
    """Retourne True si `doc` suit le schéma bi-composant v6.3..v9.0."""
    meta = doc.get("_meta")
    if isinstance(meta, Mapping) and str(meta.get("schema_version", "")).startswith(
        ("6.3.", "6.4.", "6.5.", "7.0.", "8.0.", "8.1.", "9.0.")
    ):
        return True
    tuiles = doc.get("tuiles_ciblees")
    if isinstance(tuiles, Mapping) and tuiles:
        first = next(iter(tuiles.values()))
        if isinstance(first, Mapping) and "tuile_plateau" in first and "carte_joueur" in first:
            return True
    return False


def validate_tiles_canon_v9_0(
    doc: Mapping[str, Any],
    *,
    strict: bool = True,
) -> list[str]:
    """Valide strictement un contrat `tiles_canon_v9_0.json` (Cœur V9.0 à blanc ou tuiles V9.0)."""
    errors: list[str] = []
    required_root = (
        "_meta",
        "referentiel_pictogrammes",
        "casting_gardiens_verrouille",
        "carte_des_roles",
        "rapport_audit_197",
        "tuiles_ciblees",
    )
    for key in required_root:
        if key not in doc:
            errors.append(f"Racine v9.0 : clé obligatoire manquante {key!r}")

    meta = doc.get("_meta")
    if isinstance(meta, Mapping):
        if not str(meta.get("schema_version", "")).startswith("9.0."):
            errors.append(
                f"_meta.schema_version doit commencer par '9.0.' (obtenu {meta.get('schema_version')!r})"
            )
        if meta.get("socle_verrouille") != "9.0.0":
            errors.append(
                f"_meta.socle_verrouille doit valoir '9.0.0' (obtenu {meta.get('socle_verrouille')!r})"
            )
        if meta.get("slots_count") != 30:
            errors.append(f"_meta.slots_count doit valoir 30 (obtenu {meta.get('slots_count')!r})")
        if meta.get("c02_supprime") is not True:
            errors.append("_meta.c02_supprime doit valoir true (invariant I07)")
    else:
        errors.append("_meta doit être un objet JSON")

    ref_pics_raw = doc.get("referentiel_pictogrammes")
    if isinstance(ref_pics_raw, Mapping):
        if len(ref_pics_raw) != len(DEFAULT_REFERENTIEL_PICTOGRAMMES_V9_0):
            errors.append(
                f"referentiel_pictogrammes v9.0 doit déclarer exactement "
                f"{len(DEFAULT_REFERENTIEL_PICTOGRAMMES_V9_0)} pictogrammes (obtenu {len(ref_pics_raw)})"
            )
        for pcode, pentry in ref_pics_raw.items():
            if not _PIC_CODE_RE.match(str(pcode)):
                errors.append(f"referentiel_pictogrammes: code invalide {pcode!r}")
                continue
            if not isinstance(pentry, Mapping) or pentry.get("code") != pcode:
                errors.append(f"referentiel_pictogrammes.{pcode}: entrée invalide")
    else:
        errors.append("referentiel_pictogrammes doit être un objet non vide")

    tuiles = doc.get("tuiles_ciblees")
    if not isinstance(tuiles, Mapping):
        errors.append("tuiles_ciblees doit être un objet JSON")
        return errors

    expected_ids = set(SLOTS_BY_ID.keys())
    actual_ids = set(tuiles.keys())
    if actual_ids != expected_ids:
        errors.append(
            f"tuiles_ciblees : emplacements invalides "
            f"(manquants={sorted(expected_ids - actual_ids)}, en trop={sorted(actual_ids - expected_ids)})"
        )

    for sid, (exp_fam, exp_orig, exp_vois, exp_alias) in SLOTS_BY_ID.items():
        tile = tuiles.get(sid)
        if not isinstance(tile, Mapping):
            continue
        lbl = f"tuiles_ciblees.{sid}"
        if tile.get("id") != sid:
            errors.append(f"{lbl}: id discordant")
        if tile.get("famille") != exp_fam:
            errors.append(f"{lbl}: famille attendue {exp_fam!r}")
        if tile.get("origine") != exp_orig or tile.get("voisin") != exp_vois:
            errors.append(f"{lbl}: couple origine/voisin discordant")
        if tile.get("alias_oriente") != exp_alias:
            errors.append(f"{lbl}: alias_oriente discordant")
        icones_h = tile.get("icones_horloge")
        cablage = tile.get("cablage")
        if exp_fam == "GARDIEN":
            if not isinstance(icones_h, list) or len(icones_h) != 1:
                errors.append(f"{lbl}: Gardien v9.0 doit déclarer exactement 1 déclencheur dans icones_horloge")
            else:
                ic = str(icones_h[0])
                if ic not in VALID_ICONES_DECLENCHEURS_V9_0:
                    errors.append(f"{lbl}: déclencheur v9.0 invalide {ic!r}")
                expected_cab = DECLENCHEUR_V9_TO_SLOTS.get(ic, [])
                if not isinstance(cablage, list) or sorted(cablage) != expected_cab:
                    errors.append(f"{lbl}: cablage attendu {expected_cab!r}, obtenu {cablage!r}")
        else:
            if icones_h is not None or cablage is not None:
                errors.append(f"{lbl}: icones_horloge/cablage doivent être null hors GARDIEN")
        vr = tile.get("verso_repousse")
        if not isinstance(vr, Mapping) or vr.get("motif") not in ("[1]", "[2]", "[1+1]"):
            errors.append(f"{lbl}: verso_repousse invalide")
        cj = tile.get("carte_joueur")
        tp = tile.get("tuile_plateau")
        texts_v9: list[tuple[str, str]] = []
        if isinstance(tp, Mapping):
            mcp_v = tp.get("mots_cles_plateau")
            if isinstance(mcp_v, Mapping) and isinstance(mcp_v.get("face_1"), str):
                texts_v9.append(("tuile_plateau.mots_cles_plateau.face_1", str(mcp_v["face_1"])))
        if isinstance(cj, Mapping):
            tr_v = cj.get("texte_regle")
            if isinstance(tr_v, Mapping) and isinstance(tr_v.get("face_1"), str):
                texts_v9.append(("carte_joueur.texte_regle.face_1", str(tr_v["face_1"])))
        for fpath, fval in texts_v9:
            for label_rx, rx in (
                ("V8.0", _V8_0_RETIRED_TERMS_RE),
                ("V8.1", _V8_1_RETIRED_TERMS_RE),
                ("V9.0", _V9_0_RETIRED_TERMS_RE),
            ):
                hits = rx.findall(fval)
                if hits:
                    errors.append(f"{lbl}.{fpath}: terme retiré {label_rx} détecté ({hits})")
        if strict and tile.get("statut_conception") not in ("COEUR_BLANC_V9_0", "VALIDE_V9_0"):
            errors.append(f"{lbl}: statut_conception v9.0 invalide {tile.get('statut_conception')!r}")
    return errors


def validate_tiles_canon_v8_1(
    doc: Mapping[str, Any],
    *,
    strict: bool = True,
) -> list[str]:
    """Valide strictement un contrat `tiles_canon_v8_1.json` (Cœur V8.1 à blanc ou tuiles V8.1 sous U1–F3)."""
    errors: list[str] = []
    required_root = (
        "_meta",
        "referentiel_pictogrammes",
        "casting_gardiens_verrouille",
        "carte_des_roles",
        "rapport_audit_197",
        "tuiles_ciblees",
    )
    for key in required_root:
        if key not in doc:
            errors.append(f"Racine v8.1 : clé obligatoire manquante {key!r}")

    meta = doc.get("_meta")
    if isinstance(meta, Mapping):
        if not str(meta.get("schema_version", "")).startswith("8.1."):
            errors.append(
                f"_meta.schema_version doit commencer par '8.1.' (obtenu {meta.get('schema_version')!r})"
            )
        if meta.get("socle_verrouille") != "8.1.0":
            errors.append(
                f"_meta.socle_verrouille doit valoir '8.1.0' (obtenu {meta.get('socle_verrouille')!r})"
            )
        if meta.get("slots_count") != 30:
            errors.append(f"_meta.slots_count doit valoir 30 (obtenu {meta.get('slots_count')!r})")
        if meta.get("c02_supprime") is not True:
            errors.append("_meta.c02_supprime doit valoir true (invariant I07)")
    else:
        errors.append("_meta doit être un objet JSON")

    ref_pics_raw = doc.get("referentiel_pictogrammes")
    valid_pics: set[str] = set()
    if isinstance(ref_pics_raw, Mapping):
        if len(ref_pics_raw) != len(DEFAULT_REFERENTIEL_PICTOGRAMMES_V8_1):
            errors.append(
                f"referentiel_pictogrammes v8.1 doit déclarer exactement "
                f"{len(DEFAULT_REFERENTIEL_PICTOGRAMMES_V8_1)} pictogrammes (obtenu {len(ref_pics_raw)})"
            )
        for pcode, pentry in ref_pics_raw.items():
            if not _PIC_CODE_RE.match(str(pcode)):
                errors.append(f"referentiel_pictogrammes: code invalide {pcode!r}")
                continue
            if not isinstance(pentry, Mapping) or pentry.get("code") != pcode:
                errors.append(f"referentiel_pictogrammes.{pcode}: entrée invalide")
                continue
            valid_pics.add(str(pcode))
    else:
        errors.append("referentiel_pictogrammes doit être un objet non vide")

    tuiles = doc.get("tuiles_ciblees")
    if not isinstance(tuiles, Mapping):
        errors.append("tuiles_ciblees doit être un objet JSON")
        return errors

    expected_ids = set(SLOTS_BY_ID.keys())
    actual_ids = set(tuiles.keys())
    if actual_ids != expected_ids:
        errors.append(
            f"tuiles_ciblees : emplacements invalides "
            f"(manquants={sorted(expected_ids - actual_ids)}, en trop={sorted(actual_ids - expected_ids)})"
        )

    for sid, (exp_fam, exp_orig, exp_vois, exp_alias) in SLOTS_BY_ID.items():
        tile = tuiles.get(sid)
        if not isinstance(tile, Mapping):
            continue
        lbl = f"tuiles_ciblees.{sid}"
        if tile.get("id") != sid:
            errors.append(f"{lbl}: id discordant")
        if tile.get("famille") != exp_fam:
            errors.append(f"{lbl}: famille attendue {exp_fam!r}")
        if tile.get("origine") != exp_orig or tile.get("voisin") != exp_vois:
            errors.append(f"{lbl}: couple origine/voisin discordant")
        if tile.get("alias_oriente") != exp_alias:
            errors.append(f"{lbl}: alias_oriente discordant")
        icones_h = tile.get("icones_horloge")
        cablage = tile.get("cablage")
        if exp_fam == "GARDIEN":
            if not isinstance(icones_h, list) or not (1 <= len(icones_h) <= 2):
                errors.append(f"{lbl}: Gardien v8.1 doit déclarer 1 ou 2 icones_horloge")
            else:
                for ic in icones_h:
                    if ic not in VALID_ICONES_HORLOGE_V7_0:
                        errors.append(f"{lbl}: icone invalide {ic!r}")
                expected_cab = sorted(
                    HORLOGE_ICON_TO_CODE_V7_0[ic] for ic in icones_h if ic in HORLOGE_ICON_TO_CODE_V7_0
                )
                if not isinstance(cablage, list) or sorted(cablage) != expected_cab:
                    errors.append(f"{lbl}: cablage discordant")
        else:
            if icones_h is not None or cablage is not None:
                errors.append(f"{lbl}: icones_horloge/cablage doivent être null hors GARDIEN")
        vr = tile.get("verso_repousse")
        if not isinstance(vr, Mapping) or vr.get("motif") not in ("[1]", "[2]", "[1+1]"):
            errors.append(f"{lbl}: verso_repousse invalide")
        cj = tile.get("carte_joueur")
        tp = tile.get("tuile_plateau")
        texts_v8: list[tuple[str, str]] = []
        if isinstance(tp, Mapping):
            mcp_v = tp.get("mots_cles_plateau")
            if isinstance(mcp_v, Mapping) and isinstance(mcp_v.get("face_1"), str):
                texts_v8.append(("tuile_plateau.mots_cles_plateau.face_1", str(mcp_v["face_1"])))
        if isinstance(cj, Mapping):
            tr_v = cj.get("texte_regle")
            if isinstance(tr_v, Mapping) and isinstance(tr_v.get("face_1"), str):
                texts_v8.append(("carte_joueur.texte_regle.face_1", str(tr_v["face_1"])))
        for fpath, fval in texts_v8:
            hits80 = _V8_0_RETIRED_TERMS_RE.findall(fval)
            if hits80:
                errors.append(f"{lbl}.{fpath}: terme retiré V8.0 détecté ({hits80})")
            hits81 = _V8_1_RETIRED_TERMS_RE.findall(fval)
            if hits81:
                errors.append(f"{lbl}.{fpath}: terme retiré V8.1 détecté ({hits81})")
        if strict and tile.get("statut_conception") not in ("COEUR_BLANC_V8_1", "VALIDE_V8_1"):
            errors.append(f"{lbl}: statut_conception v8.1 invalide {tile.get('statut_conception')!r}")
    return errors


def validate_tiles_canon_v8_0(
    doc: Mapping[str, Any],
    *,
    strict: bool = True,
) -> list[str]:
    """Valide strictement un contrat `tiles_canon_v8_0.json` (Cœur V8 à blanc ou tuiles V8 sous U1–F3)."""
    errors: list[str] = []
    required_root = (
        "_meta",
        "referentiel_pictogrammes",
        "casting_gardiens_verrouille",
        "carte_des_roles",
        "rapport_audit_197",
        "tuiles_ciblees",
    )
    for key in required_root:
        if key not in doc:
            errors.append(f"Racine v8.0 : clé obligatoire manquante {key!r}")

    meta = doc.get("_meta")
    if isinstance(meta, Mapping):
        if not str(meta.get("schema_version", "")).startswith("8.0."):
            errors.append(
                f"_meta.schema_version doit commencer par '8.0.' (obtenu {meta.get('schema_version')!r})"
            )
        if meta.get("socle_verrouille") != "8.0.0":
            errors.append(
                f"_meta.socle_verrouille doit valoir '8.0.0' (obtenu {meta.get('socle_verrouille')!r})"
            )
        if meta.get("slots_count") != 30:
            errors.append(f"_meta.slots_count doit valoir 30 (obtenu {meta.get('slots_count')!r})")
        if meta.get("c02_supprime") is not True:
            errors.append("_meta.c02_supprime doit valoir true (invariant I07)")
    else:
        errors.append("_meta doit être un objet JSON")

    ref_pics_raw = doc.get("referentiel_pictogrammes")
    valid_pics: set[str] = set()
    if isinstance(ref_pics_raw, Mapping):
        if len(ref_pics_raw) != len(DEFAULT_REFERENTIEL_PICTOGRAMMES_V8_0):
            errors.append(
                f"referentiel_pictogrammes v8.0 doit déclarer exactement "
                f"{len(DEFAULT_REFERENTIEL_PICTOGRAMMES_V8_0)} pictogrammes (obtenu {len(ref_pics_raw)})"
            )
        for pcode, pentry in ref_pics_raw.items():
            if not _PIC_CODE_RE.match(str(pcode)):
                errors.append(f"referentiel_pictogrammes: code invalide {pcode!r}")
                continue
            if not isinstance(pentry, Mapping) or pentry.get("code") != pcode:
                errors.append(f"referentiel_pictogrammes.{pcode}: entrée invalide")
                continue
            valid_pics.add(str(pcode))
    else:
        errors.append("referentiel_pictogrammes doit être un objet non vide")

    tuiles = doc.get("tuiles_ciblees")
    if not isinstance(tuiles, Mapping):
        errors.append("tuiles_ciblees doit être un objet JSON")
        return errors

    expected_ids = set(SLOTS_BY_ID.keys())
    actual_ids = set(tuiles.keys())
    if actual_ids != expected_ids:
        errors.append(
            f"tuiles_ciblees : emplacements invalides "
            f"(manquants={sorted(expected_ids - actual_ids)}, en trop={sorted(actual_ids - expected_ids)})"
        )

    for sid, (exp_fam, exp_orig, exp_vois, exp_alias) in SLOTS_BY_ID.items():
        tile = tuiles.get(sid)
        if not isinstance(tile, Mapping):
            continue
        lbl = f"tuiles_ciblees.{sid}"
        if tile.get("id") != sid:
            errors.append(f"{lbl}: id discordant")
        if tile.get("famille") != exp_fam:
            errors.append(f"{lbl}: famille attendue {exp_fam!r}")
        if tile.get("origine") != exp_orig or tile.get("voisin") != exp_vois:
            errors.append(f"{lbl}: couple origine/voisin discordant")
        if tile.get("alias_oriente") != exp_alias:
            errors.append(f"{lbl}: alias_oriente discordant")
        icones_h = tile.get("icones_horloge")
        cablage = tile.get("cablage")
        if exp_fam == "GARDIEN":
            if not isinstance(icones_h, list) or not (1 <= len(icones_h) <= 2):
                errors.append(f"{lbl}: Gardien v8.0 doit déclarer 1 ou 2 icones_horloge")
            else:
                for ic in icones_h:
                    if ic not in VALID_ICONES_HORLOGE_V7_0:
                        errors.append(f"{lbl}: icone invalide {ic!r}")
                expected_cab = sorted(
                    HORLOGE_ICON_TO_CODE_V7_0[ic] for ic in icones_h if ic in HORLOGE_ICON_TO_CODE_V7_0
                )
                if not isinstance(cablage, list) or sorted(cablage) != expected_cab:
                    errors.append(f"{lbl}: cablage discordant")
        else:
            if icones_h is not None or cablage is not None:
                errors.append(f"{lbl}: icones_horloge/cablage doivent être null hors GARDIEN")
        vr = tile.get("verso_repousse")
        if not isinstance(vr, Mapping) or vr.get("motif") not in ("[1]", "[2]", "[1+1]"):
            errors.append(f"{lbl}: verso_repousse invalide")
        cj = tile.get("carte_joueur")
        tp = tile.get("tuile_plateau")
        texts_v8: list[tuple[str, str]] = []
        if isinstance(tp, Mapping):
            mcp_v = tp.get("mots_cles_plateau")
            if isinstance(mcp_v, Mapping) and isinstance(mcp_v.get("face_1"), str):
                texts_v8.append(("tuile_plateau.mots_cles_plateau.face_1", str(mcp_v["face_1"])))
        if isinstance(cj, Mapping):
            tr_v = cj.get("texte_regle")
            if isinstance(tr_v, Mapping) and isinstance(tr_v.get("face_1"), str):
                texts_v8.append(("carte_joueur.texte_regle.face_1", str(tr_v["face_1"])))
        for fpath, fval in texts_v8:
            hits = _V8_0_RETIRED_TERMS_RE.findall(fval)
            if hits:
                errors.append(f"{lbl}.{fpath}: terme retiré V8 détecté ({hits})")
        if strict and tile.get("statut_conception") not in ("COEUR_BLANC_V8_0", "VALIDE_V8_0"):
            errors.append(f"{lbl}: statut_conception v8.0 invalide {tile.get('statut_conception')!r}")
    return errors


def validate_tiles_canon_v6_3(
    doc: Mapping[str, Any],
    *,
    strict: bool = False,
) -> list[str]:
    """Valide un contrat bi-composant `v6.3` (ou délègue à `v6.4`..`v9.0` selon `schema_version`)."""
    if is_v9_0_tiles_contract(doc):
        return validate_tiles_canon_v9_0(doc, strict=strict)
    if is_v8_1_tiles_contract(doc):
        return validate_tiles_canon_v8_1(doc, strict=strict)
    if is_v8_0_tiles_contract(doc):
        return validate_tiles_canon_v8_0(doc, strict=strict)
    if is_v7_0_tiles_contract(doc):
        return validate_tiles_canon_v7_0(doc, strict=strict)
    if is_v6_5_tiles_contract(doc):
        return validate_tiles_canon_v6_5(doc, strict=strict)
    if is_v6_4_tiles_contract(doc):
        return validate_tiles_canon_v6_4(doc, strict=strict)
    return _validate_bicomponent_tiles(doc, strict=strict, target_version="6.3")


def validate_tiles_canon_v6_4(
    doc: Mapping[str, Any],
    *,
    strict: bool = True,
) -> list[str]:
    """Valide un contrat `tiles_canon_v6_4.json` contre les règles du cadrage `v6.4` (Passe 2)."""
    return _validate_bicomponent_tiles(doc, strict=strict, target_version="6.4")


def validate_tiles_canon_v6_5(
    doc: Mapping[str, Any],
    *,
    strict: bool = True,
) -> list[str]:
    """Valide un contrat `tiles_canon_v6_5.json` contre les règles du cadrage `v6.5` (Option C1)."""
    return _validate_bicomponent_tiles(doc, strict=strict, target_version="6.5")


def validate_tiles_canon_v7_0(
    doc: Mapping[str, Any],
    *,
    strict: bool = True,
) -> list[str]:
    """Valide strictement un contrat `tiles_canon_v7_0.json` (Piste-horloge, 28 pictos, versos Repousse)."""
    errors: list[str] = []
    required_root = (
        "_meta",
        "referentiel_pictogrammes",
        "casting_gardiens_verrouille",
        "carte_des_roles",
        "rapport_audit_197",
        "tuiles_ciblees",
    )
    for key in required_root:
        if key not in doc:
            errors.append(f"Racine v7.0 : clé obligatoire manquante {key!r}")

    meta = doc.get("_meta")
    if isinstance(meta, Mapping):
        if not str(meta.get("schema_version", "")).startswith("7.0."):
            errors.append(
                f"_meta.schema_version doit commencer par '7.0.' (obtenu {meta.get('schema_version')!r})"
            )
        if meta.get("socle_verrouille") != "7.0.0":
            errors.append(
                f"_meta.socle_verrouille doit valoir '7.0.0' (obtenu {meta.get('socle_verrouille')!r})"
            )
        if meta.get("cadrage_source") != "docs/sources_v7/tuiles_v7.md":
            errors.append("_meta.cadrage_source doit référencer 'docs/sources_v7/tuiles_v7.md'")
        if meta.get("slots_count") != 30:
            errors.append(f"_meta.slots_count doit valoir 30 (obtenu {meta.get('slots_count')!r})")
        if meta.get("c02_supprime") is not True:
            errors.append("_meta.c02_supprime doit valoir true (invariant I07)")
    else:
        errors.append("_meta doit être un objet JSON")

    audit_rep = doc.get("rapport_audit_197")
    if isinstance(audit_rep, Mapping):
        if "C02_textes" in audit_rep:
            errors.append("rapport_audit_197 ne doit jamais contenir 'C02_textes' (I07)")
        if audit_rep.get("c02_word_count_purged") is not True:
            errors.append("rapport_audit_197.c02_word_count_purged doit valoir true")

    ref_pics_raw = doc.get("referentiel_pictogrammes")
    valid_pics: set[str] = set()
    if isinstance(ref_pics_raw, Mapping):
        if len(ref_pics_raw) != 28:
            errors.append(
                f"referentiel_pictogrammes v7.0 doit déclarer exactement 28 pictogrammes (obtenu {len(ref_pics_raw)})"
            )
        for pcode, pentry in ref_pics_raw.items():
            if not _PIC_CODE_RE.match(str(pcode)):
                errors.append(f"referentiel_pictogrammes: code invalide {pcode!r}")
                continue
            if not isinstance(pentry, Mapping) or pentry.get("code") != pcode:
                errors.append(f"referentiel_pictogrammes.{pcode}: entrée invalide ou code discordant")
                continue
            valid_pics.add(str(pcode))
        expected_pics = set(DEFAULT_REFERENTIEL_PICTOGRAMMES_V7_0.keys())
        if valid_pics != expected_pics:
            errors.append(
                f"referentiel_pictogrammes v7.0 discordant "
                f"(manquants={sorted(expected_pics - valid_pics)}, en trop={sorted(valid_pics - expected_pics)})"
            )
    else:
        errors.append("referentiel_pictogrammes doit être un objet non vide")

    casting = doc.get("casting_gardiens_verrouille")
    if isinstance(casting, Mapping):
        for gid, expected_animal in LOCKED_GARDIEN_CASTING_V7_0.items():
            c_entry = casting.get(gid)
            if not isinstance(c_entry, Mapping):
                errors.append(f"casting_gardiens_verrouille.{gid}: manquant")
                continue
            if _norm_apostrophe(str(c_entry.get("nom_animal", ""))) != _norm_apostrophe(expected_animal):
                errors.append(
                    f"casting_gardiens_verrouille.{gid}: attendu {expected_animal!r}, "
                    f"obtenu {c_entry.get('nom_animal')!r}"
                )
    else:
        errors.append("casting_gardiens_verrouille doit être un objet JSON")

    tuiles = doc.get("tuiles_ciblees")
    if not isinstance(tuiles, Mapping):
        errors.append("tuiles_ciblees doit être un objet JSON")
        return errors

    expected_ids = set(SLOTS_BY_ID.keys())
    actual_ids = set(tuiles.keys())
    if actual_ids != expected_ids:
        errors.append(
            f"tuiles_ciblees : emplacements invalides "
            f"(manquants={sorted(expected_ids - actual_ids)}, en trop={sorted(actual_ids - expected_ids)})"
        )

    for sid, (exp_fam, exp_orig, exp_vois, exp_alias) in SLOTS_BY_ID.items():
        tile = tuiles.get(sid)
        if not isinstance(tile, Mapping):
            continue
        lbl = f"tuiles_ciblees.{sid}"

        if tile.get("id") != sid:
            errors.append(f"{lbl}: id discordant ({tile.get('id')!r} != {sid!r})")
        if tile.get("famille") != exp_fam:
            errors.append(f"{lbl}: famille attendue {exp_fam!r}, obtenue {tile.get('famille')!r}")
        if tile.get("origine") != exp_orig:
            errors.append(f"{lbl}: origine attendue {exp_orig!r}, obtenue {tile.get('origine')!r}")
        if tile.get("voisin") != exp_vois:
            errors.append(f"{lbl}: voisin attendu {exp_vois!r}, obtenu {tile.get('voisin')!r}")
        if tile.get("alias_oriente") != exp_alias:
            errors.append(f"{lbl}: alias_oriente attendu {exp_alias!r}, obtenu {tile.get('alias_oriente')!r}")
        if list(tile.get("couple") or []) != [exp_orig, exp_vois]:
            errors.append(f"{lbl}: couple attendu {[exp_orig, exp_vois]!r}")

        cycle = tile.get("cycle")
        if cycle not in VALID_CYCLES_V7_0:
            errors.append(f"{lbl}: cycle v7.0 invalide {cycle!r}")
        elif exp_fam == "GARDIEN" and cycle != "FACE_UNIQUE_HORLOGE":
            errors.append(f"{lbl}: un Gardien v7.0 doit avoir cycle='FACE_UNIQUE_HORLOGE'")

        icones_h = tile.get("icones_horloge")
        cablage = tile.get("cablage")
        if exp_fam == "GARDIEN":
            if not isinstance(icones_h, list) or not (1 <= len(icones_h) <= 2):
                errors.append(f"{lbl}: Gardien v7.0 doit déclarer 1 ou 2 icones_horloge")
            else:
                for ic in icones_h:
                    if ic not in VALID_ICONES_HORLOGE_V7_0:
                        errors.append(f"{lbl}: icone_horloge invalide {ic!r}")
                expected_cablage = sorted(HORLOGE_ICON_TO_CODE_V7_0[ic] for ic in icones_h if ic in HORLOGE_ICON_TO_CODE_V7_0)
                if not isinstance(cablage, list) or sorted(cablage) != expected_cablage:
                    errors.append(f"{lbl}: cablage {cablage!r} discordant avec icones_horloge {icones_h!r}")
        else:
            if icones_h is not None:
                errors.append(f"{lbl}: icones_horloge doit être null hors GARDIEN")
            if cablage is not None:
                errors.append(f"{lbl}: cablage doit être null hors GARDIEN")

        nature = tile.get("nature")
        if nature not in VALID_NATURES:
            errors.append(f"{lbl}: nature invalide {nature!r}")

        roles = tile.get("roles_portes")
        if not isinstance(roles, list):
            errors.append(f"{lbl}: roles_portes doit être une liste")
            roles = []
        else:
            for r in roles:
                if r not in VALID_ROLES_PORTES_V7_0:
                    errors.append(f"{lbl}: rôle v7.0 inconnu {r!r}")
            if sid in A0_AUTONOMOUS_SLOTS and "AUTONOMIE_A0" not in roles:
                errors.append(f"{lbl}: tuile A=0 doit porter 'AUTONOMIE_A0'")
            if nature == "LOI_PASSIVE" and "LOI_PASSIVE" not in roles:
                errors.append(f"{lbl}: nature='LOI_PASSIVE' requiert 'LOI_PASSIVE' dans roles_portes")
            tw_lvl = tile.get("twist_niveau")
            if tw_lvl not in ("AUCUN", "FORT", "LEGER"):
                errors.append(f"{lbl}: twist_niveau invalide {tw_lvl!r}")
            elif tw_lvl == "FORT":
                if tile.get("est_twist") is not True or "TWIST_FORT" not in roles:
                    errors.append(f"{lbl}: twist_niveau='FORT' requiert est_twist=true et 'TWIST_FORT'")
            elif tw_lvl == "LEGER":
                if tile.get("est_twist") is not True or "TWIST_LEGER" not in roles:
                    errors.append(f"{lbl}: twist_niveau='LEGER' requiert est_twist=true et 'TWIST_LEGER'")
            else:
                if tile.get("est_twist") is not False or "TWIST_FORT" in roles or "TWIST_LEGER" in roles:
                    errors.append(f"{lbl}: twist_niveau='AUCUN' incohérent avec est_twist/roles")

        vr = tile.get("verso_repousse")
        if not isinstance(vr, Mapping):
            errors.append(f"{lbl}: verso_repousse manquant ou invalide")
        else:
            motif = vr.get("motif")
            a_o = vr.get("arbres_origine")
            a_v = vr.get("arbres_voisin")
            valid_combos = {("[1]", 1, 0), ("[2]", 2, 0), ("[1+1]", 1, 1)}
            if (motif, a_o, a_v) not in valid_combos:
                errors.append(f"{lbl}: verso_repousse incohérent ({motif!r}, orig={a_o!r}, vois={a_v!r})")

        for trig in tile.get("declencheurs_amorces") or []:
            if trig not in VALID_ICONES_HORLOGE_V7_0:
                errors.append(f"{lbl}: declencheur v7.0 inconnu {trig!r}")

        tp = tile.get("tuile_plateau")
        if not isinstance(tp, Mapping):
            errors.append(f"{lbl}: tuile_plateau manquant")
        else:
            nom_court = str(tp.get("nom_court", "")).strip()
            if exp_fam == "GARDIEN":
                exp_animal = LOCKED_GARDIEN_CASTING_V7_0[sid]
                if _norm_apostrophe(nom_court) != _norm_apostrophe(exp_animal):
                    errors.append(f"{lbl}.tuile_plateau.nom_court: attendu {exp_animal!r}, obtenu {nom_court!r}")
            elif not _V6_4_ARTICLE_PREFIX_RE.match(nom_court):
                errors.append(f"{lbl}.tuile_plateau.nom_court: article défini requis ({nom_court!r})")
            if "'" in nom_court:
                errors.append(f"{lbl}.tuile_plateau.nom_court: apostrophe droite interdite (utiliser ’)")

            pics = tp.get("pictogrammes")
            if not isinstance(pics, list) or not (2 <= len(pics) <= 4):
                errors.append(f"{lbl}.tuile_plateau.pictogrammes: 2 à 4 pictogrammes requis")
            else:
                for p in pics:
                    if str(p) not in valid_pics:
                        errors.append(f"{lbl}.tuile_plateau.pictogrammes: code non déclaré {p!r}")
                if tile.get("est_twist") is True and "PIC_TWIST" not in pics:
                    errors.append(f"{lbl}.tuile_plateau.pictogrammes: PIC_TWIST obligatoire sur un Twist")
                if tile.get("est_twist") is False and "PIC_TWIST" in pics:
                    errors.append(f"{lbl}.tuile_plateau.pictogrammes: PIC_TWIST interdit hors Twist")
                if nature == "LOI_PASSIVE" and "PIC_LOI_PASSIVE" not in pics:
                    errors.append(f"{lbl}.tuile_plateau.pictogrammes: PIC_LOI_PASSIVE obligatoire sur Loi passive")
                if nature != "LOI_PASSIVE" and "PIC_LOI_PASSIVE" in pics:
                    errors.append(f"{lbl}.tuile_plateau.pictogrammes: PIC_LOI_PASSIVE interdit hors Loi passive")

            mcp = tp.get("mots_cles_plateau")
            if not isinstance(mcp, Mapping):
                errors.append(f"{lbl}.tuile_plateau.mots_cles_plateau manquant")
            else:
                if not str(mcp.get("face_1") or "").strip():
                    errors.append(f"{lbl}.tuile_plateau.mots_cles_plateau.face_1 requis")
                if mcp.get("face_2") is not None or mcp.get("enracine") is not None:
                    errors.append(f"{lbl}.tuile_plateau.mots_cles_plateau: face_2 et enracine doivent être null en v7.0")
                f1_mk = str(mcp.get("face_1") or "")
                if _SENTENCE_PUNCT_RE.search(f1_mk):
                    errors.append(f"{lbl}.tuile_plateau.mots_cles_plateau.face_1: zéro phrase rédigée ({f1_mk!r})")
                if "'" in f1_mk:
                    errors.append(f"{lbl}.tuile_plateau.mots_cles_plateau.face_1: apostrophe droite interdite")
                if _EMOJI_RE.search(f1_mk):
                    errors.append(f"{lbl}.tuile_plateau.mots_cles_plateau.face_1: zéro émoji")
                if _INTERNAL_CODE_RE.search(f1_mk):
                    errors.append(f"{lbl}.tuile_plateau.mots_cles_plateau.face_1: code interne interdit ({f1_mk!r})")

            if tp.get("verso_repousse") != vr:
                errors.append(f"{lbl}.tuile_plateau.verso_repousse doit correspondre à verso_repousse racine")

        cj = tile.get("carte_joueur")
        if not isinstance(cj, Mapping):
            errors.append(f"{lbl}: carte_joueur manquant")
        else:
            tr = cj.get("texte_regle")
            if not isinstance(tr, Mapping) or not str(tr.get("face_1") or "").strip():
                errors.append(f"{lbl}.carte_joueur.texte_regle.face_1 requis")
            else:
                if tr.get("face_2") is not None or tr.get("enracine") is not None:
                    errors.append(f"{lbl}.carte_joueur.texte_regle: face_2 et enracine doivent être null en v7.0")
                tval = str(tr["face_1"])
                if "'" in tval:
                    errors.append(f"{lbl}.carte_joueur.texte_regle.face_1: apostrophe droite interdite")
                if _INTERNAL_CODE_RE.search(tval):
                    errors.append(f"{lbl}.carte_joueur.texte_regle.face_1: code interne interdit ({_INTERNAL_CODE_RE.findall(tval)})")
            for req_cj in ("titre_complet", "entite_illustree", "brief_illustration", "pitch_ambiance"):
                val_cj = str(cj.get(req_cj) or "").strip()
                if not val_cj:
                    errors.append(f"{lbl}.carte_joueur.{req_cj} requis")
                elif "'" in val_cj:
                    errors.append(f"{lbl}.carte_joueur.{req_cj}: apostrophe droite interdite")

        # Contrôle strict des 14 termes retirés v6.5→v7.0 + termes retirés v6.4/v6.5 sur tous les textes de la tuile
        texts_v7: list[tuple[str, str]] = []
        if isinstance(tile.get("heuristique_bot"), str):
            texts_v7.append(("heuristique_bot", str(tile["heuristique_bot"])))
        if isinstance(tp, Mapping):
            if isinstance(tp.get("resume_plateau"), str):
                texts_v7.append(("tuile_plateau.resume_plateau", str(tp["resume_plateau"])))
            mcp_v = tp.get("mots_cles_plateau")
            if isinstance(mcp_v, Mapping) and isinstance(mcp_v.get("face_1"), str):
                texts_v7.append(("tuile_plateau.mots_cles_plateau.face_1", str(mcp_v["face_1"])))
        if isinstance(cj, Mapping):
            for ck in ("titre_complet", "pitch_ambiance"):
                if isinstance(cj.get(ck), str):
                    texts_v7.append((f"carte_joueur.{ck}", str(cj[ck])))
            tr_v = cj.get("texte_regle")
            if isinstance(tr_v, Mapping) and isinstance(tr_v.get("face_1"), str):
                texts_v7.append(("carte_joueur.texte_regle.face_1", str(tr_v["face_1"])))
            dr_v = cj.get("decision_et_renoncement")
            if isinstance(dr_v, Mapping):
                for dk in ("choix", "renoncement"):
                    if isinstance(dr_v.get(dk), str):
                        texts_v7.append((f"carte_joueur.decision_et_renoncement.{dk}", str(dr_v[dk])))
        temoins = tile.get("temoins")
        if not isinstance(temoins, list) or not (1 <= len(temoins) <= 3):
            errors.append(f"{lbl}.temoins: 1 à 3 témoins requis")
        else:
            for idx_t, t_obj in enumerate(temoins):
                if isinstance(t_obj, Mapping):
                    tid_str = str(t_obj.get("id", ""))
                    if not _TEMOIN_ID_RE.match(tid_str) or not tid_str.startswith(f"{sid}_T"):
                        errors.append(f"{lbl}.temoins[{idx_t}].id invalide ({tid_str!r})")
                    if isinstance(t_obj.get("resume"), str):
                        texts_v7.append((f"temoins[{idx_t}].resume", str(t_obj["resume"])))

        for fpath, fval in texts_v7:
            for pat_name, rx in (
                ("v7.0", _V7_0_RETIRED_TERMS_RE),
                ("v6.5", _V6_5_RETIRED_TERMS_RE),
                ("v6.4", _V6_4_RETIRED_TERMS_RE),
            ):
                hits = rx.findall(fval)
                if hits:
                    errors.append(f"{lbl}.{fpath}: terme retiré {pat_name} détecté ({hits})")

        if strict and tile.get("statut_conception") not in ("CONTRAT_V7_0", "VALIDE_V7_0"):
            errors.append(f"{lbl}: statut_conception invalide {tile.get('statut_conception')!r}")

    return errors


def _validate_bicomponent_tiles(
    doc: Mapping[str, Any],
    *,
    strict: bool,
    target_version: str,
) -> list[str]:
    is_v65 = target_version == "6.5"
    is_v64 = target_version in ("6.4", "6.5")
    errors: list[str] = []

    required_root = (
        "_meta",
        "referentiel_pictogrammes",
        "casting_gardiens_verrouille",
        "carte_des_roles",
        "rapport_audit_197",
        "tuiles_ciblees",
    )
    for key in required_root:
        if key not in doc:
            errors.append(f"Racine v{target_version} : clé obligatoire manquante {key!r}")

    meta = doc.get("_meta")
    if isinstance(meta, Mapping):
        exp_prefix = f"{target_version}."
        if not str(meta.get("schema_version", "")).startswith(exp_prefix):
            errors.append(
                f"_meta.schema_version doit commencer par {exp_prefix!r} (obtenu {meta.get('schema_version')!r})"
            )
        exp_socle = "6.5.0" if is_v65 else ("6.4.0" if is_v64 else "6.2.0")
        if meta.get("socle_verrouille") != exp_socle:
            errors.append(
                f"_meta.socle_verrouille doit valoir {exp_socle!r} (obtenu {meta.get('socle_verrouille')!r})"
            )
        exp_cadrage = (
            "docs/cadrage_v6_5.md"
            if is_v65
            else ("docs/cadrage_v6_4.md" if is_v64 else "docs/cadrage_tuiles_v6_3.md")
        )
        if meta.get("cadrage_source") != exp_cadrage:
            errors.append(f"_meta.cadrage_source doit référencer {exp_cadrage!r}")
        if meta.get("slots_count") != 30:
            errors.append(f"_meta.slots_count doit valoir 30 (obtenu {meta.get('slots_count')!r})")
        if meta.get("c02_supprime") is not True:
            errors.append("_meta.c02_supprime doit valoir true (invariant I07)")
    else:
        errors.append("_meta doit être un objet JSON")

    audit_rep = doc.get("rapport_audit_197")
    if isinstance(audit_rep, Mapping):
        if "C02_textes" in audit_rep:
            errors.append("rapport_audit_197 ne doit jamais contenir 'C02_textes' (I07)")
        if audit_rep.get("c02_word_count_purged") is not True:
            errors.append("rapport_audit_197.c02_word_count_purged doit valoir true")

    ref_pics_raw = doc.get("referentiel_pictogrammes")
    valid_pics: set[str] = set()
    if isinstance(ref_pics_raw, Mapping) and ref_pics_raw:
        for pcode, pentry in ref_pics_raw.items():
            if not _PIC_CODE_RE.match(str(pcode)):
                errors.append(f"referentiel_pictogrammes: code invalide {pcode!r}")
                continue
            if not isinstance(pentry, Mapping) or pentry.get("code") != pcode:
                errors.append(f"referentiel_pictogrammes.{pcode}: entrée invalide ou code discordant")
                continue
            valid_pics.add(str(pcode))
    else:
        errors.append("referentiel_pictogrammes doit être un objet non vide")

    casting = doc.get("casting_gardiens_verrouille")
    if isinstance(casting, Mapping):
        for gid, expected_animal in LOCKED_GARDIEN_CASTING_V6_3.items():
            c_entry = casting.get(gid)
            if not isinstance(c_entry, Mapping):
                errors.append(f"casting_gardiens_verrouille.{gid}: manquant")
                continue
            if _norm_apostrophe(str(c_entry.get("nom_animal", ""))) != _norm_apostrophe(expected_animal):
                errors.append(
                    f"casting_gardiens_verrouille.{gid}: attendu {expected_animal!r}, "
                    f"obtenu {c_entry.get('nom_animal')!r}"
                )
    else:
        errors.append("casting_gardiens_verrouille doit être un objet JSON")

    tuiles = doc.get("tuiles_ciblees")
    if not isinstance(tuiles, Mapping):
        errors.append("tuiles_ciblees doit être un objet JSON")
        return errors

    expected_ids = set(SLOTS_BY_ID.keys())
    actual_ids = set(tuiles.keys())
    if actual_ids != expected_ids:
        errors.append(
            f"tuiles_ciblees : emplacements invalides "
            f"(manquants={sorted(expected_ids - actual_ids)}, en trop={sorted(actual_ids - expected_ids)})"
        )

    for sid, (exp_fam, exp_orig, exp_vois, exp_alias) in SLOTS_BY_ID.items():
        tile = tuiles.get(sid)
        if not isinstance(tile, Mapping):
            continue
        lbl = f"tuiles_ciblees.{sid}"

        # Interdiction stricte de tout vestige C02
        if "mots_par_face" in tile:
            errors.append(f"{lbl}: champ C02 interdit 'mots_par_face'")

        # 1. Identité & Rôle
        if tile.get("id") != sid:
            errors.append(f"{lbl}: id discordant ({tile.get('id')!r} != {sid!r})")
        if tile.get("famille") != exp_fam:
            errors.append(f"{lbl}: famille attendue {exp_fam!r}, obtenue {tile.get('famille')!r}")
        if tile.get("origine") != exp_orig:
            errors.append(f"{lbl}: origine attendue {exp_orig!r}, obtenue {tile.get('origine')!r}")
        if tile.get("voisin") != exp_vois:
            errors.append(f"{lbl}: voisin attendu {exp_vois!r}, obtenu {tile.get('voisin')!r}")
        if tile.get("alias_oriente") != exp_alias:
            errors.append(
                f"{lbl}: alias_oriente attendu {exp_alias!r}, obtenu {tile.get('alias_oriente')!r}"
            )
        if list(tile.get("couple") or []) != [exp_orig, exp_vois]:
            errors.append(f"{lbl}: couple attendu {[exp_orig, exp_vois]!r}, obtenu {tile.get('couple')!r}")

        cycle = tile.get("cycle")
        if cycle not in VALID_CYCLES:
            errors.append(f"{lbl}: cycle invalide {cycle!r}")
        elif exp_fam == "GARDIEN" and cycle != "DOUBLE_FACE_UPGRADE":
            errors.append(f"{lbl}: un Gardien doit avoir cycle='DOUBLE_FACE_UPGRADE'")

        cablage = tile.get("cablage")
        if exp_fam == "GARDIEN":
            if not isinstance(cablage, list) or sorted(cablage) != [1, 2, 3, 4, 5, 6]:
                errors.append(f"{lbl}: un Gardien doit déclarer cablage=[1,2,3,4,5,6]")
        elif cablage is not None:
            errors.append(f"{lbl}: cablage doit être null hors famille GARDIEN")

        nature = tile.get("nature")
        if nature not in VALID_NATURES:
            errors.append(f"{lbl}: nature invalide {nature!r} (attendu ACTION ou LOI_PASSIVE)")

        roles = tile.get("roles_portes")
        if not isinstance(roles, list):
            errors.append(f"{lbl}: roles_portes doit être une liste")
            roles = []
        else:
            for r in roles:
                if r not in VALID_ROLES_PORTES:
                    errors.append(f"{lbl}: rôle inconnu {r!r}")
            if sid in A0_AUTONOMOUS_SLOTS and "AUTONOMIE_A0" not in roles:
                errors.append(f"{lbl}: tuile A=0 doit porter le rôle 'AUTONOMIE_A0'")
            if nature == "LOI_PASSIVE" and "LOI_PASSIVE" not in roles:
                errors.append(f"{lbl}: nature='LOI_PASSIVE' requiert 'LOI_PASSIVE' dans roles_portes")
            if tile.get("est_twist") is True and "TWIST_2K3" not in roles:
                errors.append(f"{lbl}: est_twist=true requiert 'TWIST_2K3' dans roles_portes")
            if tile.get("est_twist") is False and "TWIST_2K3" in roles:
                errors.append(f"{lbl}: 'TWIST_2K3' dans roles_portes incohérent avec est_twist=false")

        if not isinstance(tile.get("est_twist"), bool):
            errors.append(f"{lbl}: est_twist doit être un booléen")

        for list_field in ("entrees", "sorties", "paiement", "declencheurs_amorces", "tags"):
            if not isinstance(tile.get(list_field), list):
                errors.append(f"{lbl}: {list_field} doit être une liste")

        for opt_list in ("entrees_plancher", "entrees_synergie"):
            if opt_list in tile and not isinstance(tile.get(opt_list), list):
                errors.append(f"{lbl}: {opt_list} doit être une liste")
        if isinstance(tile.get("entrees_plancher"), list) and isinstance(
            tile.get("entrees_synergie"), list
        ):
            overlap = sorted(
                {str(x).upper() for x in tile["entrees_plancher"]}
                & {str(x).upper() for x in tile["entrees_synergie"]}
            )
            if overlap:
                errors.append(
                    f"{lbl}: entrees_plancher et entrees_synergie doivent être disjoints "
                    f"(doublons={overlap})"
                )

        for pay in tile.get("paiement") or []:
            if pay not in VALID_PAIEMENTS:
                errors.append(f"{lbl}: paiement invalide {pay!r}")

        for trig in tile.get("declencheurs_amorces") or []:
            if trig not in VALID_ICONES_GARDIEN:
                errors.append(f"{lbl}: declencheur inconnu {trig!r}")

        sync_st = tile.get("engine_sync_status")
        if sync_st not in VALID_ENGINE_SYNC_STATUSES:
            errors.append(f"{lbl}: engine_sync_status invalide {sync_st!r}")

        conception_st = tile.get("statut_conception")
        if conception_st not in VALID_STATUTS_CONCEPTION:
            errors.append(f"{lbl}: statut_conception invalide {conception_st!r}")

        is_authored = strict or conception_st != "A_CONCEVOIR"

        # 2. Mini-Tuile Plateau (`tuile_plateau`)
        tp = tile.get("tuile_plateau")
        if not isinstance(tp, Mapping):
            errors.append(f"{lbl}: bloc 'tuile_plateau' manquant ou invalide")
        else:
            nom_court = str(tp.get("nom_court", "")).strip()
            if exp_fam == "GARDIEN":
                exp_animal = LOCKED_GARDIEN_CASTING_V6_3[sid]
                if _norm_apostrophe(nom_court) != _norm_apostrophe(exp_animal):
                    errors.append(
                        f"{lbl}.tuile_plateau.nom_court: casting Gardien verrouillé "
                        f"attendu {exp_animal!r}, obtenu {nom_court!r}"
                    )
                if _FORBIDDEN_GARDIEN_ORGAN_GESTURE_RE.match(nom_court):
                    errors.append(
                        f"{lbl}.tuile_plateau.nom_court: titre organe/geste interdit ({nom_court!r})"
                    )
            elif is_authored and not nom_court:
                errors.append(f"{lbl}.tuile_plateau.nom_court requis")
            if is_v64 and is_authored and exp_fam != "GARDIEN" and not _V6_4_ARTICLE_PREFIX_RE.match(nom_court):
                errors.append(
                    f"{lbl}.tuile_plateau.nom_court: article défini obligatoire (Le / La / L’) en v6.4 ({nom_court!r})"
                )

            ic_cons = tp.get("icone_conseillee")
            if ic_cons is not None and ic_cons not in VALID_ICONES_GARDIEN:
                errors.append(f"{lbl}.tuile_plateau.icone_conseillee invalide {ic_cons!r}")
            if exp_fam != "GARDIEN" and ic_cons is not None:
                errors.append(f"{lbl}.tuile_plateau.icone_conseillee doit être null hors GARDIEN")
            if exp_fam == "GARDIEN" and is_authored and ic_cons is None:
                errors.append(f"{lbl}.tuile_plateau.icone_conseillee requis sur Gardien rédigé")

            pics = tp.get("pictogrammes")
            if not isinstance(pics, list):
                errors.append(f"{lbl}.tuile_plateau.pictogrammes doit être une liste")
            else:
                if len(pics) > 4:
                    errors.append(f"{lbl}.tuile_plateau.pictogrammes: max 4 pictogrammes (obtenu {len(pics)})")
                if is_authored and len(pics) < 2:
                    errors.append(
                        f"{lbl}.tuile_plateau.pictogrammes: 2 à 4 pictogrammes requis (obtenu {len(pics)})"
                    )
                for p in pics:
                    if str(p) not in valid_pics:
                        errors.append(f"{lbl}.tuile_plateau.pictogrammes: code non déclaré {p!r}")
                if is_v64 and is_authored:
                    if "PIC_PLUME" in pics:
                        errors.append(
                            f"{lbl}.tuile_plateau.pictogrammes: PIC_PLUME retiré en v6.4 (utiliser PIC_PERCHOIR)"
                        )
                    if tile.get("est_twist") is True and "PIC_TWIST" not in pics:
                        errors.append(
                            f"{lbl}.tuile_plateau.pictogrammes: PIC_TWIST obligatoire sur un Twist 2K3 en v6.4"
                        )
                    if tile.get("est_twist") is False and "PIC_TWIST" in pics:
                        errors.append(
                            f"{lbl}.tuile_plateau.pictogrammes: PIC_TWIST interdit hors Twist 2K3 en v6.4"
                        )
                    if nature == "LOI_PASSIVE" and "PIC_LOI_PASSIVE" not in pics:
                        errors.append(
                            f"{lbl}.tuile_plateau.pictogrammes: PIC_LOI_PASSIVE obligatoire sur une Loi passive en v6.4"
                        )
                    if nature != "LOI_PASSIVE" and "PIC_LOI_PASSIVE" in pics:
                        errors.append(
                            f"{lbl}.tuile_plateau.pictogrammes: PIC_LOI_PASSIVE interdit hors Loi passive en v6.4"
                        )

            mcp = tp.get("mots_cles_plateau")
            if not isinstance(mcp, Mapping):
                errors.append(f"{lbl}.tuile_plateau.mots_cles_plateau manquant")
            else:
                for mkey in ("face_1", "face_2", "enracine"):
                    if mkey not in mcp:
                        errors.append(f"{lbl}.tuile_plateau.mots_cles_plateau.{mkey} manquant")
                        continue
                    mval = mcp.get(mkey)
                    # Mini-Tuile : zéro phrase rédigée (pas de ponctuation terminale de phrase)
                    if isinstance(mval, str) and mval.strip():
                        if _SENTENCE_PUNCT_RE.search(mval):
                            errors.append(
                                f"{lbl}.tuile_plateau.mots_cles_plateau.{mkey}: "
                                f"zéro phrase rédigée sur la Mini-Tuile ({mval!r})"
                            )
                        if is_v64:
                            if _EMOJI_RE.search(mval):
                                errors.append(
                                    f"{lbl}.tuile_plateau.mots_cles_plateau.{mkey}: "
                                    f"zéro émoji en v6.4 ({mval!r})"
                                )
                            if _MINI_TUILE_FORBIDDEN_SYNTAX_RE.search(mval):
                                errors.append(
                                    f"{lbl}.tuile_plateau.mots_cles_plateau.{mkey}: "
                                    f"syntaxe interdite ([], &, ‖) en v6.4 ({mval!r})"
                                )
                            if "'" in mval:
                                errors.append(
                                    f"{lbl}.tuile_plateau.mots_cles_plateau.{mkey}: "
                                    f"apostrophe droite interdite en v6.4 (utiliser ’)"
                                )
                            if _INTERNAL_CODE_RE.search(mval):
                                errors.append(
                                    f"{lbl}.tuile_plateau.mots_cles_plateau.{mkey}: "
                                    f"code interne interdit sur la Mini-Tuile ({mval!r})"
                                )
                            if _V6_4_RETIRED_TERMS_RE.search(mval):
                                errors.append(
                                    f"{lbl}.tuile_plateau.mots_cles_plateau.{mkey}: "
                                    f"terme retiré v6.4 détecté ({mval!r})"
                                )
                            if sid != "G9" and _V6_4_CALE_RE.search(mval):
                                errors.append(
                                    f"{lbl}.tuile_plateau.mots_cles_plateau.{mkey}: "
                                    f"mot 'cale' exclusif à G9 en v6.4 ({mval!r})"
                                )
                if is_authored:
                    if not str(mcp.get("face_1") or "").strip():
                        errors.append(f"{lbl}.tuile_plateau.mots_cles_plateau.face_1 requis")
                    if exp_fam == "GARDIEN" and not str(mcp.get("face_2") or "").strip():
                        errors.append(f"{lbl}.tuile_plateau.mots_cles_plateau.face_2 requis sur Gardien")
                    if is_v64:
                        has_enr_role = "ENRACINEMENT" in roles
                        if not has_enr_role and mcp.get("enracine") is not None:
                            errors.append(
                                f"{lbl}.tuile_plateau.mots_cles_plateau.enracine doit être null hors ENRACINEMENT en v6.4"
                            )
                        if has_enr_role and not str(mcp.get("enracine") or "").strip():
                            errors.append(
                                f"{lbl}.tuile_plateau.mots_cles_plateau.enracine requis pour le rôle ENRACINEMENT en v6.4"
                            )

            resume_p = tp.get("resume_plateau")
            if isinstance(resume_p, str) and resume_p.strip():
                if _SENTENCE_PUNCT_RE.search(resume_p):
                    errors.append(
                        f"{lbl}.tuile_plateau.resume_plateau: zéro phrase rédigée sur la Mini-Tuile ({resume_p!r})"
                    )
                if is_v64:
                    if _EMOJI_RE.search(resume_p):
                        errors.append(
                            f"{lbl}.tuile_plateau.resume_plateau: zéro émoji en v6.4 ({resume_p!r})"
                        )
                    if _MINI_TUILE_FORBIDDEN_SYNTAX_RE.search(resume_p):
                        errors.append(
                            f"{lbl}.tuile_plateau.resume_plateau: syntaxe interdite ([], &, ‖) en v6.4 ({resume_p!r})"
                        )
                    if "'" in resume_p:
                        errors.append(
                            f"{lbl}.tuile_plateau.resume_plateau: apostrophe droite interdite en v6.4 (utiliser ’)"
                        )
                    if _INTERNAL_CODE_RE.search(resume_p):
                        errors.append(
                            f"{lbl}.tuile_plateau.resume_plateau: code interne interdit ({resume_p!r})"
                        )
                    if _V6_4_RETIRED_TERMS_RE.search(resume_p):
                        errors.append(
                            f"{lbl}.tuile_plateau.resume_plateau: terme retiré v6.4 ({resume_p!r})"
                        )
                    if sid != "G9" and _V6_4_CALE_RE.search(resume_p):
                        errors.append(
                            f"{lbl}.tuile_plateau.resume_plateau: mot 'cale' exclusif à G9 en v6.4 ({resume_p!r})"
                        )
            if is_v64 and "'" in nom_court:
                errors.append(
                    f"{lbl}.tuile_plateau.nom_court: apostrophe droite interdite en v6.4 (utiliser ’)"
                )

        # 3. Grande Carte Joueur (`carte_joueur`) — ZÉRO limite de mots / phrases / conditions (I07)
        cj = tile.get("carte_joueur")
        if not isinstance(cj, Mapping):
            errors.append(f"{lbl}: bloc 'carte_joueur' manquant ou invalide")
        else:
            if "mots_par_face" in cj:
                errors.append(f"{lbl}.carte_joueur: champ C02 interdit 'mots_par_face'")
            titre = str(cj.get("titre_complet", "")).strip()
            if exp_fam == "GARDIEN":
                exp_animal = LOCKED_GARDIEN_CASTING_V6_3[sid]
                if _FORBIDDEN_GARDIEN_ORGAN_GESTURE_RE.match(titre):
                    errors.append(
                        f"{lbl}.carte_joueur.titre_complet: titre organe/geste interdit ({titre!r})"
                    )
                if _norm_apostrophe(exp_animal).lower() not in _norm_apostrophe(titre).lower():
                    errors.append(
                        f"{lbl}.carte_joueur.titre_complet doit célébrer l'animal {exp_animal!r} "
                        f"(obtenu {titre!r})"
                    )

            tr = cj.get("texte_regle")
            if not isinstance(tr, Mapping):
                errors.append(f"{lbl}.carte_joueur.texte_regle manquant")
            else:
                for tkey in ("face_1", "face_2", "enracine"):
                    if tkey not in tr:
                        errors.append(f"{lbl}.carte_joueur.texte_regle.{tkey} manquant")
                if is_authored:
                    if not str(tr.get("face_1") or "").strip():
                        errors.append(f"{lbl}.carte_joueur.texte_regle.face_1 requis")
                    if exp_fam == "GARDIEN" and not str(tr.get("face_2") or "").strip():
                        errors.append(
                            f"{lbl}.carte_joueur.texte_regle.face_2 requis (Face 2 autonome sur Gardien)"
                        )
                    if exp_fam != "GARDIEN" and tr.get("face_2") is not None:
                        errors.append(
                            f"{lbl}.carte_joueur.texte_regle.face_2 doit être null hors GARDIEN"
                        )
                    if is_v64:
                        has_enr_role = "ENRACINEMENT" in roles
                        if not has_enr_role and tr.get("enracine") is not None:
                            errors.append(
                                f"{lbl}.carte_joueur.texte_regle.enracine doit être null hors ENRACINEMENT en v6.4"
                            )
                        if has_enr_role and not str(tr.get("enracine") or "").strip():
                            errors.append(
                                f"{lbl}.carte_joueur.texte_regle.enracine requis pour ENRACINEMENT en v6.4"
                            )
                        for tkey in ("face_1", "face_2", "enracine"):
                            tval = tr.get(tkey)
                            if isinstance(tval, str) and tval.strip():
                                if "'" in tval:
                                    errors.append(
                                        f"{lbl}.carte_joueur.texte_regle.{tkey}: apostrophe droite interdite en v6.4 (utiliser ’)"
                                    )
                                if _INTERNAL_CODE_RE.search(tval):
                                    errors.append(
                                        f"{lbl}.carte_joueur.texte_regle.{tkey}: code interne interdit ({_INTERNAL_CODE_RE.findall(tval)})"
                                    )
                                if _V6_4_RETIRED_TERMS_RE.search(tval):
                                    errors.append(
                                        f"{lbl}.carte_joueur.texte_regle.{tkey}: terme retiré v6.4 ({_V6_4_RETIRED_TERMS_RE.findall(tval)})"
                                    )
                                if sid != "G9" and _V6_4_CALE_RE.search(tval):
                                    errors.append(
                                        f"{lbl}.carte_joueur.texte_regle.{tkey}: mot 'cale' exclusif à G9 en v6.4"
                                    )

            dr = cj.get("decision_et_renoncement")
            if not isinstance(dr, Mapping) or "choix" not in dr or "renoncement" not in dr:
                errors.append(f"{lbl}.carte_joueur.decision_et_renoncement invalide")
            elif is_authored:
                if not str(dr.get("choix") or "").strip():
                    errors.append(f"{lbl}.carte_joueur.decision_et_renoncement.choix requis")
                if not str(dr.get("renoncement") or "").strip():
                    errors.append(f"{lbl}.carte_joueur.decision_et_renoncement.renoncement requis")
                if is_v64:
                    for dkey in ("choix", "renoncement"):
                        if "'" in str(dr.get(dkey) or ""):
                            errors.append(
                                f"{lbl}.carte_joueur.decision_et_renoncement.{dkey}: apostrophe droite interdite en v6.4"
                            )

            if is_authored:
                for req_cj in ("titre_complet", "entite_illustree", "brief_illustration", "pitch_ambiance"):
                    val_cj = str(cj.get(req_cj) or "").strip()
                    if not val_cj:
                        errors.append(f"{lbl}.carte_joueur.{req_cj} requis")
                    elif is_v64:
                        if "'" in val_cj:
                            errors.append(
                                f"{lbl}.carte_joueur.{req_cj}: apostrophe droite interdite en v6.4 (utiliser ’)"
                            )
                        if req_cj in ("titre_complet", "pitch_ambiance") and _INTERNAL_CODE_RE.search(val_cj):
                            errors.append(
                                f"{lbl}.carte_joueur.{req_cj}: code interne interdit ({_INTERNAL_CODE_RE.findall(val_cj)})"
                            )
                if is_v64:
                    pitch_val = str(cj.get("pitch_ambiance") or "").strip()
                    if pitch_val.startswith("«") or pitch_val.endswith("»"):
                        errors.append(
                            f"{lbl}.carte_joueur.pitch_ambiance: guillemets « » interdits en v6.4"
                        )

        # 4. Exécution & Preuve
        temoins = tile.get("temoins")
        if not isinstance(temoins, list):
            errors.append(f"{lbl}.temoins doit être une liste")
        else:
            if len(temoins) > 3:
                errors.append(f"{lbl}.temoins: max 3 témoins (obtenu {len(temoins)})")
            if is_authored and len(temoins) < 1:
                errors.append(f"{lbl}.temoins: 1 à 3 témoins requis")
            for idx_t, t_obj in enumerate(temoins):
                if not isinstance(t_obj, Mapping):
                    errors.append(f"{lbl}.temoins[{idx_t}] doit être un objet")
                    continue
                tid_str = str(t_obj.get("id", ""))
                if not _TEMOIN_ID_RE.match(tid_str) or not tid_str.startswith(f"{sid}_T"):
                    errors.append(f"{lbl}.temoins[{idx_t}].id invalide ({tid_str!r})")
                if not str(t_obj.get("resume", "")).strip():
                    errors.append(f"{lbl}.temoins[{idx_t}].resume vide")
        if is_authored and not str(tile.get("heuristique_bot") or "").strip():
            errors.append(f"{lbl}.heuristique_bot requis")

        if is_v65:
            texts_v65: list[tuple[str, str]] = []
            if isinstance(tile.get("double_ouverture"), str):
                texts_v65.append(("double_ouverture", str(tile["double_ouverture"])))
            if isinstance(tile.get("heuristique_bot"), str):
                texts_v65.append(("heuristique_bot", str(tile["heuristique_bot"])))
            if isinstance(tp, Mapping):
                if isinstance(tp.get("resume_plateau"), str):
                    texts_v65.append(("tuile_plateau.resume_plateau", str(tp["resume_plateau"])))
                mcp_v = tp.get("mots_cles_plateau")
                if isinstance(mcp_v, Mapping):
                    for mk in ("face_1", "face_2", "enracine"):
                        if isinstance(mcp_v.get(mk), str):
                            texts_v65.append((f"tuile_plateau.mots_cles_plateau.{mk}", str(mcp_v[mk])))
            if isinstance(cj, Mapping):
                tr_v = cj.get("texte_regle")
                if isinstance(tr_v, Mapping):
                    for tk in ("face_1", "face_2", "enracine"):
                        if isinstance(tr_v.get(tk), str):
                            texts_v65.append((f"carte_joueur.texte_regle.{tk}", str(tr_v[tk])))
                dr_v = cj.get("decision_et_renoncement")
                if isinstance(dr_v, Mapping):
                    for dk in ("choix", "renoncement"):
                        if isinstance(dr_v.get(dk), str):
                            texts_v65.append((f"carte_joueur.decision_et_renoncement.{dk}", str(dr_v[dk])))
            if isinstance(temoins, list):
                for idx_t, t_obj in enumerate(temoins):
                    if isinstance(t_obj, Mapping) and isinstance(t_obj.get("resume"), str):
                        texts_v65.append((f"temoins[{idx_t}].resume", str(t_obj["resume"])))
            for fpath, fval in texts_v65:
                hits_v65 = _V6_5_RETIRED_TERMS_RE.findall(fval)
                if hits_v65:
                    errors.append(f"{lbl}.{fpath}: terme retiré v6.5 détecté ({hits_v65})")

    return errors


def build_v6_3_scaffold(*, genere_le: str = "2026-11-25") -> dict[str, Any]:
    """Construit le squelette propre et valide `contracts/tiles_canon_v6_3.json` pour l'Étape 2."""
    casting_out: dict[str, dict[str, str]] = {}
    tuiles_out: dict[str, dict[str, Any]] = {}

    for sid, fam, orig, vois, alias in SLOTS_SPEC_30:
        is_gardien = fam == "GARDIEN"
        is_a0 = sid in A0_AUTONOMOUS_SLOTS

        if is_gardien:
            animal = LOCKED_GARDIEN_CASTING_V6_3[sid]
            casting_out[sid] = {
                "alias_oriente": alias,
                "nom_animal": animal,
                "origine": orig,
                "voisin": vois,
            }
            nom_court = animal
            titre_complet = animal
            entite_illustree = f"{animal} — animal sauvage entier dans son biotope amazonien"
            fenetre_badge = "ACTIVATION"
            cycle = "DOUBLE_FACE_UPGRADE"
            cablage: list[int] | None = [1, 2, 3, 4, 5, 6]
            face_2_placeholder: str | None = ""
        elif fam == "REVE":
            nom_court = ""
            titre_complet = ""
            entite_illustree = ""
            fenetre_badge = "OUVERTURE"
            cycle = "SIMPLE_CONTINU"
            cablage = None
            face_2_placeholder = None
        else:
            nom_court = ""
            titre_complet = ""
            entite_illustree = ""
            fenetre_badge = "PRODUCTION"
            cycle = "SIMPLE_CONTINU"
            cablage = None
            face_2_placeholder = None

        roles_portes = ["AUTONOMIE_A0"] if is_a0 else []
        tags = ["A0"] if is_a0 else []
        if sid in I_LISIERE_SLOTS:
            tags.append("INSECTES")

        tuiles_out[sid] = {
            "id": sid,
            "alias_oriente": alias,
            "famille": fam,
            "origine": orig,
            "voisin": vois,
            "couple": [orig, vois],
            "cycle": cycle,
            "cablage": cablage,
            "roles_portes": roles_portes,
            "est_twist": False,
            "vecteurs": "",
            "entrees_plancher": [],
            "entrees_synergie": [],
            "entrees": [],
            "sorties": [],
            "paiement": [],
            "nature": "ACTION",
            "declencheurs_amorces": [],
            "double_ouverture": "" if is_gardien else None,
            "tags": tags,
            "tuile_plateau": {
                "nom_court": nom_court,
                "fenetre_badge": fenetre_badge,
                "icone_conseillee": None,
                "pictogrammes": [],
                "mots_cles_plateau": {
                    "face_1": "",
                    "face_2": face_2_placeholder,
                    "enracine": None,
                },
                "resume_plateau": "",
            },
            "carte_joueur": {
                "titre_complet": titre_complet,
                "entite_illustree": entite_illustree,
                "brief_illustration": "",
                "pitch_ambiance": "",
                "texte_regle": {
                    "face_1": "",
                    "face_2": face_2_placeholder,
                    "enracine": None,
                },
                "decision_et_renoncement": {
                    "choix": "",
                    "renoncement": "",
                },
            },
            "temoins": [],
            "heuristique_bot": "",
            "engine_sync_status": "DRAFT_V6_3",
            "statut_conception": "A_CONCEVOIR",
        }

    return {
        "_meta": {
            "projet": "Amazonia : Dernier Rempart — Catalogue Canonique v6.3 (Bi-Composant Mini-Tuile + Grande Carte)",
            "schema_version": "6.3.1-draft",
            "socle_verrouille": "6.2.0",
            "cadrage_source": "docs/cadrage_tuiles_v6_3.md",
            "etape_active": "ETAPE_1_CADRAGE_ET_SCHEMA",
            "statut_global": "SCAFFOLD_PRET_ETAPE_2",
            "genere_le": genere_le,
            "slots_count": 30,
            "c02_supprime": True,
            "panel_id": "canon_v6_3",
            "murs_porteurs_verrouilles": list(MURS_PORTEURS_V6_3),
            "note_retrocompatibilite": (
                "Squelette v6.3.1 (4 murs porteurs M1..M4 + séparation entrees_plancher / "
                "entrees_synergie) : le build Doc Studio actif reste transitoirement sur "
                "contracts/tiles_canon_v6_2.json (archive sanctuarisée) jusqu'aux Étapes 3–5, "
                "tout en disposant déjà de l'adaptateur bi-composant v6.3."
            ),
        },
        "referentiel_pictogrammes": copy.deepcopy(DEFAULT_REFERENTIEL_PICTOGRAMMES),
        "casting_gardiens_verrouille": casting_out,
        "carte_des_roles": {
            "statut": "A_CONCEVOIR_ETAPE_2",
            "roles": {
                "catalyseurs_eveil": [],
                "leviers_reve": [],
                "synergies_enracinement": [],
                "lois_passives": [],
                "autonomie_A0": [
                    f"{sid}={SLOTS_BY_ID[sid][3]}" for sid in ("R1", "R2", "R6", "R10", "M4", "M5")
                ],
                "twists_2K3": [],
            },
        },
        "rapport_audit_197": {
            "verdict_global": "EN_ATTENTE_ETAPE_2 — Squelette v6.3 initialisé ; zéro contrainte C02.",
            "c02_word_count_purged": True,
        },
        "tuiles_ciblees": tuiles_out,
    }


def _render_texte_regle_html(famille: str, nature: str, texte_regle: Mapping[str, Any]) -> str:
    """Projette `carte_joueur.texte_regle` en HTML rétro-compatible pour Doc Studio."""
    f1 = html.escape(str(texte_regle.get("face_1") or "").strip())
    f2_raw = texte_regle.get("face_2")
    f2 = html.escape(str(f2_raw).strip()) if isinstance(f2_raw, str) and f2_raw.strip() else ""
    enr_raw = texte_regle.get("enracine")
    enr = html.escape(str(enr_raw).strip()) if isinstance(enr_raw, str) and enr_raw.strip() else ""

    parts: list[str] = []
    if famille == "GARDIEN" and f2:
        if f1:
            parts.append(f"<strong>Face 1 :</strong> {f1}")
        parts.append(f"<strong>Face 2 :</strong> {f2}")
    else:
        if f1:
            if nature == "LOI_PASSIVE" and not f1.lower().startswith("loi passive"):
                parts.append(f"<strong>Loi passive :</strong> {f1}")
            else:
                parts.append(f1)
    if enr:
        parts.append(f"<strong>Enraciné :</strong> {enr}")
    if not parts and nature == "NEUTRE_COEUR_V9":
        return "<em>Tuile neutre Cœur V9 à Blanc (déclencheur unique et verso Repousse actifs, sans texte Recto)</em>"
    if not parts and nature == "NEUTRE_COEUR_V8":
        return "<em>Tuile neutre V8-C6-Blanc (icône et verso Repousse actifs, sans texte Recto)</em>"
    return "<br>".join(parts)


def project_v6_3_tile_to_studio_compat(tile: Mapping[str, Any]) -> dict[str, Any]:
    """Convertit une entrée bi-composant `v6.3..v7.0` vers le format slot Studio."""
    sid = str(tile["id"])
    famille = str(tile["famille"])
    origine = str(tile["origine"])
    voisin = str(tile["voisin"])
    alias = str(tile["alias_oriente"])
    nature = str(tile.get("nature", "ACTION")).upper()
    tp = dict(tile["tuile_plateau"])
    cj = dict(tile["carte_joueur"])
    dr = dict(cj.get("decision_et_renoncement") or {})
    tr = dict(cj.get("texte_regle") or {})
    temoins_list = list(tile.get("temoins") or [])
    first_temoin_txt = (
        str(temoins_list[0].get("resume", ""))
        if temoins_list and isinstance(temoins_list[0], Mapping)
        else ""
    )

    nom_base = str(tp.get("nom_court") or cj.get("titre_complet") or sid)
    titre_complet = str(cj.get("titre_complet") or nom_base)
    is_v7 = "verso_repousse" in tile or "icones_horloge" in tile

    profile_a: dict[str, Any] = {
        "nom": titre_complet,
        "cycle": str(tile.get("cycle", "FACE_UNIQUE_HORLOGE" if is_v7 and famille == "GARDIEN" else ("DOUBLE_FACE_UPGRADE" if famille == "GARDIEN" else "SIMPLE_CONTINU"))),
        "cablage": copy.deepcopy(tile.get("cablage")),
        "icones_horloge": copy.deepcopy(tile.get("icones_horloge")),
        "verso_repousse": copy.deepcopy(tile.get("verso_repousse")),
        "twist_niveau": tile.get("twist_niveau"),
        "fenetre": str(tp.get("fenetre_badge") or ""),
        "primitive": "BI_COMPOSANT_V7_0" if is_v7 else "BI_COMPOSANT_V6_3",
        "tags": list(tile.get("tags") or []),
        "requires_options": {},
        "texte": _render_texte_regle_html(famille, nature, tr),
        "temoin": first_temoin_txt,
        "alias_oriente": alias,
        "id_profil": f"{alias}·A",
        "alias_profil": f"{sid}-A",
        "animal_ou_theme": str(cj.get("entite_illustree") or nom_base),
        "est_twist_canon0": bool(tile.get("est_twist", False)),
        "est_twist": bool(tile.get("est_twist", False)),
        "role_porte": list(tile.get("roles_portes") or []),
        "roles_portes": list(tile.get("roles_portes") or []),
        "decision_joueur": {
            "choix": str(dr.get("choix", "")),
            "renoncement": str(dr.get("renoncement", "")),
        },
        "entrees_plancher": list(tile.get("entrees_plancher") or []),
        "entrees_synergie": list(tile.get("entrees_synergie") or []),
        "entrees": list(
            dict.fromkeys(
                [
                    *(tile.get("entrees_plancher") or []),
                    *(tile.get("entrees_synergie") or []),
                    *(tile.get("entrees") or []),
                ]
            )
        ),
        "sorties": list(tile.get("sorties") or []),
        "paiement": list(tile.get("paiement") or []),
        "vecteurs": str(tile.get("vecteurs") or ""),
        "nature": "loi_passive" if nature == "LOI_PASSIVE" else "action",
        "declencheurs_amorces": list(tile.get("declencheurs_amorces") or []),
        "double_ouverture": tile.get("double_ouverture"),
        "cablage_recommande": tp.get("icone_conseillee"),
        "heuristique_bot": str(tile.get("heuristique_bot") or ""),
        "temoins": copy.deepcopy(temoins_list),
        "tuile_plateau": copy.deepcopy(tp),
        "carte_joueur": copy.deepcopy(cj),
        "statut_conception": str(tile.get("statut_conception", "A_CONCEVOIR")),
        "engine_sync_status": str(tile.get("engine_sync_status", "DRAFT_V6_3")),
    }

    out: dict[str, Any] = {
        "id": sid,
        "famille": famille,
        "couple": [origine, voisin],
        "origine": origine,
        "peuple_origine": origine,
        "nomBase": nom_base,
        "tuile_plateau": copy.deepcopy(tp),
        "carte_joueur": copy.deepcopy(cj),
        "profils": {"A": profile_a},
    }
    if is_v7:
        out["verso_repousse"] = copy.deepcopy(tile.get("verso_repousse"))
        out["icones_horloge"] = copy.deepcopy(tile.get("icones_horloge"))
        out["twist_niveau"] = tile.get("twist_niveau")
    return out


def adapt_tiles_contract_for_studio(tiles_doc: Mapping[str, Any]) -> dict[str, Any]:
    """Adapte un contrat `v6.2` ou `v6.3` vers le dictionnaire `tuiles_ciblees` attendu par Studio."""
    if not is_v6_3_tiles_contract(tiles_doc):
        return copy.deepcopy(dict(tiles_doc))
    adapted = copy.deepcopy(dict(tiles_doc))
    raw_tiles = tiles_doc.get("tuiles_ciblees") or {}
    adapted["tuiles_ciblees"] = {
        str(sid): project_v6_3_tile_to_studio_compat(tile)
        for sid, tile in raw_tiles.items()
    }
    return adapted


def write_v6_3_scaffold(target_path: Path = V6_3_CONTRACT_PATH) -> dict[str, Any]:
    """Écrit le squelette initialisé `contracts/tiles_canon_v6_3.json` en UTF-8 LF et le valide."""
    scaffold = build_v6_3_scaffold()
    errs = validate_tiles_canon_v6_3(scaffold, strict=False)
    if errs:
        raise RuntimeError("Squelette v6.3 invalide :\n" + "\n".join(errs))
    target_path.parent.mkdir(parents=True, exist_ok=True)
    target_path.write_text(
        json.dumps(scaffold, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
        newline="\n",
    )
    return scaffold


def main() -> int:
    import argparse

    parser = argparse.ArgumentParser(
        description="Validation ou génération du contrat bi-composant tiles_canon_v6_3.json."
    )
    parser.add_argument(
        "path",
        nargs="?",
        default=str(V6_3_CONTRACT_PATH),
        help="Chemin vers le contrat JSON v6.3 à valider (défaut: contracts/tiles_canon_v6_3.json).",
    )
    parser.add_argument(
        "--strict",
        action="store_true",
        help="Active la validation complète (toutes les 30 tuiles rédigées ; zéro plafond C02).",
    )
    parser.add_argument(
        "--init-scaffold",
        action="store_true",
        help="Génère le squelette initialisé v6.3 à l'emplacement cible.",
    )
    args = parser.parse_args()
    target = Path(args.path)

    if args.init_scaffold:
        write_v6_3_scaffold(target)
        print(f"tiles_v6_3_schema.py : squelette généré dans {target.as_posix()} (30 slots, C02 purgé)")
        return 0

    doc = json.loads(target.read_text(encoding="utf-8"))
    errs = validate_tiles_canon_v6_3(doc, strict=args.strict)
    if errs:
        print("ERREURS schéma v6.3 :")
        for e in errs:
            print(f"  - {e}")
        return 1
    mode_lbl = "STRICT" if args.strict else "DRAFT-AWARE"
    print(f"tiles_v6_3_schema.py : OK ({target.as_posix()}, mode={mode_lbl}, 30 slots, I07 sans C02)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
