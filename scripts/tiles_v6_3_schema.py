"""Validation et adaptateur vers le bundle d'exécution du contrat de tuiles bi-composant V9.0.

Source d'autorité : `contracts/tiles_canon_v9_0.json` & `contracts/tiles_canon_v9_0.schema.json`.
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
V9_0_SCHEMA_PATH = CONTRACTS_DIR / "tiles_canon_v9_0.schema.json"
V9_0_CONTRACT_PATH = CONTRACTS_DIR / "tiles_canon_v9_0.json"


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

_PIC_CODE_RE = re.compile(r"^PIC_[A-Z0-9_]+$")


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


def is_v9_0_tiles_contract(doc: Mapping[str, Any]) -> bool:
    """Retourne True si `doc` suit le schéma bi-composant v9.0."""
    meta = doc.get("_meta")
    return isinstance(meta, Mapping) and str(meta.get("schema_version", "")).startswith("9.0.")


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


def main() -> int:
    """Valide le contrat de tuiles V9.0 (`contracts/tiles_canon_v9_0.json` par défaut) en mode strict."""
    import argparse

    parser = argparse.ArgumentParser(description="Validation stricte du contrat bi-composant tiles_canon_v9_0.json.")
    parser.add_argument(
        "path",
        nargs="?",
        default=str(V9_0_CONTRACT_PATH),
        help="Chemin vers le contrat JSON V9.0 à valider (défaut: contracts/tiles_canon_v9_0.json).",
    )
    args = parser.parse_args()
    target = Path(args.path)
    doc = json.loads(target.read_text(encoding="utf-8"))
    errs = validate_tiles_canon_v9_0(doc, strict=True)
    if errs:
        print("ERREURS contrat de tuiles V9.0 :")
        for e in errs:
            print(f"  - {e}")
        return 1
    print(f"tiles_v6_3_schema.py : OK ({target.as_posix()}, 30 slots V9.0, I07 sans C02)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
