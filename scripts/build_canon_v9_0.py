"""Constructeur SSOT du catalogue `V9.0-Blanc` (`contracts/tiles_canon_v9_0.json` + `docs/panel_canon_v9_0.md`).

Génère les 30 emplacements orientés `X > Y` (`G1..G15`, `R1..R10`, `M1..M5`) en mode
**Tuiles Neutres (`V9.0-Blanc`)** conformément au Cœur V9.0 scellé (`Arbitrage A3` — Esprit du gouverneur) :
- Chaque Gardien porte **un seul déclencheur franc** aligné sur l'esprit de son gouverneur :
  `M → ICONE_PARADE` (5 tuiles), `R → ICONE_FURTIVITE` (5 tuiles), `O → ICONE_ENTRAIDE` (5 tuiles),
  offrant `2A` emplacements simultanés sans congestion sur les 392/392 assises `A ≥ 1` ;
- Chaque tuile conserve sa famille (Gardien, Rêve, Nid), son gouverneur `X`, sa frontière `X > Y`
  et son verso Repousse (`[1]`, `[2]`, `[1+1]`), avec `0` pouvoir textuel Recto additionnel.
"""

from __future__ import annotations

import copy
import json
import sys
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scripts.audit_394_v8 import audit_tiles_catalog_394_v8
from scripts.tiles_v6_3_schema import (
    A0_AUTONOMOUS_SLOTS,
    DECLENCHEUR_V9_TO_SLOTS,
    DEFAULT_REFERENTIEL_PICTOGRAMMES_V9_0,
    I_LISIERE_SLOTS,
    LOCKED_GARDIEN_CASTING_V7_0,
    SLOTS_BY_ID,
    SLOTS_SPEC_30,
    V9_0_CONTRACT_PATH,
    validate_tiles_canon_v9_0,
)

OUT_MD_PATH = ROOT / "docs" / "panel_canon_v9_0.md"

# Symétrie exacte des versos Repousse ([1, 1, 1+1, 1+1, 2] par Peuple = 8 arbres gouvernés / 8 potentiels)
REPOUSSE_MOTIFS_V8: dict[str, str] = {
    "G1": "[2]",
    "G2": "[1]",
    "G3": "[1+1]",
    "G4": "[1]",
    "G5": "[1+1]",
    "G6": "[1+1]",
    "G7": "[1]",
    "G8": "[1+1]",
    "G9": "[2]",
    "G10": "[1]",
    "G11": "[1+1]",
    "G12": "[1]",
    "G13": "[1]",
    "G14": "[1+1]",
    "G15": "[2]",
    "R1": "[1+1]",
    "R2": "[1]",
    "R3": "[2]",
    "R4": "[1]",
    "R5": "[1]",
    "R6": "[1+1]",
    "R7": "[1+1]",
    "R8": "[1+1]",
    "R9": "[2]",
    "R10": "[1]",
    "M1": "[1+1]",
    "M2": "[1]",
    "M3": "[1]",
    "M4": "[1+1]",
    "M5": "[2]",
}

REVE_THEMES_V8_BLANC: dict[str, str] = {
    "R1": "La Liane des Esprits",
    "R2": "La Samaúma",
    "R3": "Le Chamane-Jaguar",
    "R4": "La Pirogue-Anaconda",
    "R5": "Le Ciel à deux eaux",
    "R6": "La Tucandeira",
    "R7": "Le Curupira",
    "R8": "La Boiúna",
    "R9": "La Matinta Pereira",
    "R10": "La Rivière des lucioles",
}

NID_THEMES_V8_BLANC: dict[str, str] = {
    "M1": "La Castanheira",
    "M2": "L’Entonnoir des Fourmis-lions",
    "M3": "Le Bivouac des Légionnaires",
    "M4": "Le Rucher des Mélipones",
    "M5": "La Souche-lanterne",
}


def _repousse(motif: str, orig: str, vois: str) -> dict[str, Any]:
    if motif == "[2]":
        return {
            "motif": "[2]",
            "arbres_origine": 2,
            "arbres_voisin": 0,
            "label_visuel": f"🌳🌳 ({orig})",
        }
    if motif == "[1+1]":
        return {
            "motif": "[1+1]",
            "arbres_origine": 1,
            "arbres_voisin": 1,
            "label_visuel": f"🌳 ({orig}) | 🌳 ({vois})",
        }
    return {
        "motif": "[1]",
        "arbres_origine": 1,
        "arbres_voisin": 0,
        "label_visuel": f"🌳 ({orig})",
    }


SPIRIT_TRIGGER_BY_GOVERNOR_V9: dict[str, str] = {
    "M": "ICONE_PARADE",
    "R": "ICONE_FURTIVITE",
    "O": "ICONE_ENTRAIDE",
}

GARDIEN_PRINTED_TRIGGER_V9_BLANC: dict[str, str] = {
    sid: SPIRIT_TRIGGER_BY_GOVERNOR_V9[orig]
    for sid, fam, orig, _vois, _alias in SLOTS_SPEC_30
    if fam == "GARDIEN"
}


def build_canon_v9_0_blanc_document() -> dict[str, Any]:
    """Construit le document JSON complet des 30 tuiles neutres `V9.0-Blanc`."""
    casting_out = {
        sid: {
            "alias_oriente": SLOTS_BY_ID[sid][3],
            "nom_animal": animal,
            "origine": SLOTS_BY_ID[sid][1],
            "voisin": SLOTS_BY_ID[sid][2],
        }
        for sid, animal in LOCKED_GARDIEN_CASTING_V7_0.items()
    }

    tuiles_out: dict[str, Any] = {}

    for sid, fam, orig, vois, alias in SLOTS_SPEC_30:
        motif = REPOUSSE_MOTIFS_V8[sid]
        vr = _repousse(motif, orig, vois)
        roles: list[str] = ["NEUTRE_BLANC"]
        if sid in A0_AUTONOMOUS_SLOTS:
            roles.append("AUTONOMIE_A0")
        tags: list[str] = ["V9_0_BLANC", "REPOUSSE_FINALE"]
        if sid in I_LISIERE_SLOTS:
            tags.append("INSECTES")

        if fam == "GARDIEN":
            nom_base = LOCKED_GARDIEN_CASTING_V7_0[sid]
            trig = GARDIEN_PRINTED_TRIGGER_V9_BLANC[sid]
            icones_h: list[str] | None = [trig]
            cablage: list[int] | None = list(DECLENCHEUR_V9_TO_SLOTS[trig])
            cycle = "FACE_UNIQUE_HORLOGE"
            trig_label = (
                "Parade"
                if trig == "ICONE_PARADE"
                else ("Furtivité" if trig == "ICONE_FURTIVITE" else "Entraide")
            )
            fenetre_badge = f"DÉCLENCHEUR · {trig_label.upper()}"
            pictos = [trig.replace("ICONE_", "PIC_"), "PIC_NEUTRE", "PIC_ARBRE"]
            mots_cles = f"Tuile neutre V9.0 · déclencheur {trig_label} → s’incline à 90° → Enracinement à l’Accalmie"
            texte_regle = (
                f"Tuile à blanc (Cœur V9.0 pur) : aucun pouvoir Recto additionnel. "
                f"Posée sur un emplacement du déclencheur {trig_label}, elle s’incline à 90° "
                f"lorsque {trig_label} s’allume et devient éligible à l’Enracinement à l’Accalmie (Tours 1–6)."
            )
            heuristique = (
                f"Évaluer selon la fréquence d’allumage du déclencheur {trig_label}, "
                f"la proximité du seuil A+1 d’Éveil de la Forêt, les Souches disponibles pour son verso "
                f"Repousse et la protection tampon contre le démontage du Patron."
            )
            entrees_plancher = ["ARBRE", "SOUCHE"]
            sorties = ["REPOUSSE"]
        elif fam == "REVE":
            nom_base = REVE_THEMES_V8_BLANC[sid]
            icones_h = None
            cablage = None
            cycle = "SIMPLE_CONTINU"
            fenetre_badge = "RÊVE · PASSAGE 1→6"
            pictos = ["PIC_ETOUFFER", "PIC_GLISSER", "PIC_NEUTRE", "PIC_ARBRE"]
            mots_cles = "Tuile neutre V9.0 · Entrée col. 6 · 1 pion Dérive / 2 pions Étouffement (+ Entraide si ≥ 2 Peuples)"
            texte_regle = (
                "Tuile à blanc (Cœur V9.0 pur) : aucun pouvoir Recto additionnel. "
                "Construite en colonne 6 et résolue pendant le passage unique 1 → 6 juste avant les frappes "
                "de sa colonne : 1 pion déclenche le Mode Dérive (glisse à gauche ou sort en Repousse en col. 1) ; "
                "2 pions déclenchent le Mode Étouffement d’1 machine active vers le sac (plus Envoûtement si Entités présent), "
                "et allument Entraide si 2 Peuples distincts ont porté le Rêve."
            )
            heuristique = (
                "Construire en colonne 6 quand elle est libre, puis arbitrer entre Mode Dérive à 1 pion "
                "(avancer vers la sortie automatique en Repousse en colonne 1) et Mode Étouffement à 2 pions distincts "
                "(renvoyer 1 machine critique au sac, déclencher la Marche arrière via E et allumer Entraide)."
            )
            entrees_plancher = ["POSITION_REVE", "SOUCHE"]
            sorties = ["ANNULATION", "REPOUSSE"]
        else:
            nom_base = NID_THEMES_V8_BLANC[sid]
            icones_h = None
            cablage = None
            cycle = "SIMPLE_CONTINU"
            fenetre_badge = "ÉCLOSION · 4.A.3"
            pictos = ["PIC_NID", "PIC_PONDRE", "PIC_NEUTRE", "PIC_ARBRE"]
            mots_cles = "Tuile neutre V9.0 · Pondre 1 à l’Éclosion (4.A.3) & conversion de Souches en Repousse"
            texte_regle = (
                "Tuile à blanc (Cœur V9.0 pur) : aucun pouvoir Recto additionnel. "
                "À l’Engagement (Étape 4.A.3), Pond 1 Insecte sur sa parcelle ou une parcelle survivante adjacente "
                "afin de renforcer les Parades classiques (+ Entraide multi-Peuples) ; enracinable à l’Accalmie (Tours 1–6) "
                "pour convertir ses Souches survivantes en Arbres debout au décompte final."
            )
            heuristique = (
                "Construire tôt pour alimenter le circuit fermé de 5 Insectes (Parade d’appoint + Entraide), "
                "puis Enraciner à l’Accalmie des Tours 4–6 avant le décompte direct du Tour 7."
            )
            entrees_plancher = ["NID", "INSECTE", "SOUCHE"]
            sorties = ["INSECTE", "REPOUSSE"]

        titre_complet = f"{nom_base} (Neutre V9.0)"
        tuiles_out[sid] = {
            "id": sid,
            "alias_oriente": alias,
            "famille": fam,
            "origine": orig,
            "voisin": vois,
            "couple": [orig, vois],
            "cycle": cycle,
            "cablage": cablage,
            "icones_horloge": icones_h,
            "roles_portes": roles,
            "est_twist": False,
            "twist_niveau": "AUCUN",
            "verso_repousse": vr,
            "vecteurs": "V9_0_COEUR_BLANC",
            "entrees_plancher": entrees_plancher,
            "entrees_synergie": [],
            "entrees": list(entrees_plancher),
            "sorties": sorties,
            "paiement": [],
            "nature": "ACTION",
            "declencheurs_amorces": (
                ["ICONE_PARADE", "ICONE_ENTRAIDE"]
                if fam == "CROISSANCE"
                else (["ICONE_ENTRAIDE"] if fam == "REVE" else [])
            ),
            "double_ouverture": None,
            "tags": tags,
            "tuile_plateau": {
                "nom_court": nom_base,
                "fenetre_badge": fenetre_badge,
                "icone_conseillee": icones_h[0] if icones_h else None,
                "pictogrammes": pictos,
                "verso_repousse": copy.deepcopy(vr),
                "mots_cles_plateau": {
                    "face_1": mots_cles,
                    "face_2": None,
                    "enracine": None,
                },
                "resume_plateau": f"{alias} · Verso {vr['motif']}",
            },
            "carte_joueur": {
                "titre_complet": titre_complet,
                "entite_illustree": f"{nom_base} — support de frontière {alias} (Cœur V9 à blanc)",
                "brief_illustration": f"Emplacement de frontière {alias} en attente du Chantier Tuiles V9.0.",
                "pitch_ambiance": f"Frontière {orig} vers {vois} réduite à l’essence pure du Cœur V9.0.",
                "texte_regle": {
                    "face_1": texte_regle,
                    "face_2": None,
                    "enracine": None,
                },
                "decision_et_renoncement": {
                    "choix": "Investir 2 Défenseurs (dont Entraide si 2 Peuples distincts) pour activer le support natif.",
                    "renoncement": "Mobiliser temporairement 1 à 2 Défenseurs hors de la défense immédiate en forêt.",
                },
            },
            "temoins": [
                {
                    "id": f"{sid}_T1",
                    "statut": "OK",
                    "resume": f"Construction à blanc sur {alias}, cycle actif dans le Cœur V9.0 et conversion finale du verso {vr['motif']}.",
                    "etat_initial": {"mode": "V9_0_BLANC", "slot": sid},
                }
            ],
            "heuristique_bot": heuristique,
            "engine_sync_status": "ACTIVE_VERIFIED",
            "statut_conception": "COEUR_BLANC_V9_0",
        }

    doc: dict[str, Any] = {
        "_meta": {
            "projet": "Amazonia : Dernier Rempart — Catalogue Cœur V9.0 à Blanc (V9.0-Blanc · 30 Tuiles Neutres)",
            "schema_version": "9.0.0",
            "socle_verrouille": "9.0.0",
            "cadrage_source": "docs/sources_v9/regles_coeur_v9_0.md",
            "etape_active": "COEUR_V9_0_BLANC",
            "statut_global": "COEUR_BLANC_ACTIVE_VERIFIED",
            "genere_le": "2026-12-09",
            "slots_count": 30,
            "c02_supprime": True,
            "panel_id": "canon_v9_0",
            "note_retrocompatibilite": (
                "Socle Cœur V9.0 à Blanc : 30 tuiles neutres (0 texte Recto, déclencheur unique franc "
                "Parade / Furtivité / Entraide aligné sur l'esprit du gouverneur et versos Repousse conservés) "
                "destinées à la campagne de validation sur les 394 assises orientées avant le Chantier Tuiles V9. "
                "Archives v8.1, v8.0, v7.0, v6.5, v6.4, v6.3 et v6.2 intégralement sanctuarisées."
            ),
        },
        "referentiel_pictogrammes": copy.deepcopy(DEFAULT_REFERENTIEL_PICTOGRAMMES_V9_0),
        "casting_gardiens_verrouille": casting_out,
        "carte_des_roles": {
            "statut": "COEUR_V9_0_BLANC_NEUTRE",
            "roles": {
                "neutres_blanc": [f"{s}={SLOTS_BY_ID[s][3]}" for s, *_ in SLOTS_SPEC_30],
                "autonomie_A0": [f"{s}={SLOTS_BY_ID[s][3]}" for s in sorted(A0_AUTONOMOUS_SLOTS)],
                "repartition_declencheurs": {
                    "ICONE_PARADE": [s for s, t in GARDIEN_PRINTED_TRIGGER_V9_BLANC.items() if t == "ICONE_PARADE"],
                    "ICONE_FURTIVITE": [s for s, t in GARDIEN_PRINTED_TRIGGER_V9_BLANC.items() if t == "ICONE_FURTIVITE"],
                    "ICONE_ENTRAIDE": [s for s, t in GARDIEN_PRINTED_TRIGGER_V9_BLANC.items() if t == "ICONE_ENTRAIDE"],
                },
                "lois_passives": [],
            },
        },
        "rapport_audit_197": {
            "verdict_global": "OK",
            "c02_word_count_purged": True,
            "note": "Audit étendu aux 394 assises orientées (197 paires chirales) avec 3 déclencheurs × 2 emplacements sans Nid dans Sommeil/Éveil dans rapport_audit_394.",
        },
        "rapport_audit_394": {},
        "tuiles_ciblees": tuiles_out,
    }

    errs = validate_tiles_canon_v9_0(doc, strict=True)
    if errs:
        raise RuntimeError("Validation tiles_canon_v9_0 échouée :\n" + "\n".join(errs))
    audit_rep = audit_tiles_catalog_394_v8(doc, include_nid_joker=False)
    if audit_rep["verdict_global"] != "OK":
        raise RuntimeError("Audit 394 V9.0 échoué :\n" + "\n".join(audit_rep["errors"]))
    doc["rapport_audit_394"] = audit_rep
    return doc


def write_canon_v9_0_files() -> dict[str, Any]:
    doc = build_canon_v9_0_blanc_document()
    V9_0_CONTRACT_PATH.write_text(
        json.dumps(doc, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
        newline="\n",
    )
    lines = [
        "# Catalogue Cœur V9.0 à Blanc (`V9.0-Blanc` — 30 Tuiles Neutres)",
        "",
        "Référence générée depuis `contracts/tiles_canon_v9_0.json` (`0` pouvoir Recto, déclencheur unique franc `Parade` / `Furtivité` / `Entraide` et versos *Repousse* actifs, sans Nid dans les victoires anticipées).",
        "",
        "| Slot | Frontière | Famille | Déclencheur imprimé | Verso Repousse |",
        "| :---: | :---: | :--- | :--- | :---: |",
    ]
    for sid, fam, _o, _v, alias in SLOTS_SPEC_30:
        t = doc["tuiles_ciblees"][sid]
        ics = " \\| ".join(ic.replace("ICONE_", "") for ic in (t["icones_horloge"] or [])) or "—"
        lines.append(f"| `{sid}` | `{alias}` | `{fam}` | {ics} | `{t['verso_repousse']['label_visuel']}` |")
    OUT_MD_PATH.write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
    return doc


def main() -> int:
    doc = write_canon_v9_0_files()
    rep = doc["rapport_audit_394"]
    print(
        f"build_canon_v9_0.py : OK ({V9_0_CONTRACT_PATH.as_posix()}, 30 tuiles neutres V9.0-Blanc, "
        f"394 assises orientées : Sommeil {rep['sommeil_constructible']}, Éveil {rep['eveil_constructible']}, "
        f"include_nid_joker={rep['include_nid_joker']})"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
