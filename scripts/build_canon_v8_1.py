"""Constructeur SSOT du catalogue `V8.1-Blanc` (`contracts/tiles_canon_v8_1.json` + `docs/panel_canon_v8_1.md`).

Génère les 30 emplacements orientés `X > Y` (`G1..G15`, `R1..R10`, `M1..M5`) en mode
**Tuiles Neutres (`V8.1-Blanc`)** conformément au Cœur V8.1 scellé et au Référentiel V8.1 :
- Chaque tuile conserve sa famille (Gardien, Rêve, Nid), son gouverneur `X`, sa frontière `X > Y`,
  ses icônes imprimées sur La Piste des Gardiens (`G1..G15`) et son verso Repousse (`[1]`, `[2]`, `[1+1]`) ;
- Aucun pouvoir textuel Recto additionnel (`0` texte Recto actif) : la tuile vit exclusivement par
  les moteurs natifs du Cœur V8.1 (construction à 2 Défenseurs, entrée Rêve exclusive en colonne 6,
  Mode Dérive à 1 pion / Mode Étouffement à 2 pions d'1 machine + Envoûtement, sortie auto en Repousse
  en colonne 1, inclinaison à 90° sur icône, Éclosion Pondre 1, Enracinement à l'Accalmie,
  victoires anticipées sans Nid et conversion finale des Souches survivantes).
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
from scripts.build_canon_v8_0 import (
    GARDIEN_PRINTED_ICONS_V8_BLANC,
    NID_THEMES_V8_BLANC,
    REPOUSSE_MOTIFS_V8,
    REVE_THEMES_V8_BLANC,
    _repousse,
)
from scripts.tiles_v6_3_schema import (
    A0_AUTONOMOUS_SLOTS,
    DEFAULT_REFERENTIEL_PICTOGRAMMES_V8_1,
    HORLOGE_ICON_TO_CODE_V7_0,
    I_LISIERE_SLOTS,
    LOCKED_GARDIEN_CASTING_V7_0,
    SLOTS_BY_ID,
    SLOTS_SPEC_30,
    V8_1_CONTRACT_PATH,
    validate_tiles_canon_v8_1,
)

OUT_MD_PATH = ROOT / "docs" / "panel_canon_v8_1.md"


def build_canon_v8_1_blanc_document() -> dict[str, Any]:
    """Construit le document JSON complet des 30 tuiles neutres `V8.1-Blanc`."""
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
    passerelles: list[str] = []

    for sid, fam, orig, vois, alias in SLOTS_SPEC_30:
        motif = REPOUSSE_MOTIFS_V8[sid]
        vr = _repousse(motif, orig, vois)
        roles: list[str] = ["NEUTRE_BLANC"]
        if sid in A0_AUTONOMOUS_SLOTS:
            roles.append("AUTONOMIE_A0")
        tags: list[str] = ["V8_1_BLANC", "REPOUSSE_FINALE"]
        if sid in I_LISIERE_SLOTS:
            tags.append("INSECTES")

        if fam == "GARDIEN":
            nom_base = LOCKED_GARDIEN_CASTING_V7_0[sid]
            icones_h: list[str] | None = list(GARDIEN_PRINTED_ICONS_V8_BLANC[sid])
            cablage: list[int] | None = sorted(HORLOGE_ICON_TO_CODE_V7_0[ic] for ic in icones_h)
            if len(icones_h) == 2:
                passerelles.append(f"{sid}={alias}")
            cycle = "FACE_UNIQUE_HORLOGE"
            fenetre_badge = "ICÔNE · " + " | ".join(ic.replace("ICONE_", "") for ic in icones_h)
            pictos = [ic.replace("ICONE_", "PIC_") for ic in icones_h] + ["PIC_NEUTRE", "PIC_ARBRE"]
            mots_cles = "Tuile neutre V8.1 · s’incline à 90° sur son icône → Enracinement à l’Accalmie"
            texte_regle = (
                "Tuile à blanc (Cœur V8.1 pur) : aucun pouvoir Recto additionnel. "
                "Lorsqu’elle occupe son icône à l’état droit et que cette icône s’allume, "
                "elle s’incline à 90° et devient éligible à l’Enracinement à l’Accalmie."
            )
            heuristique = (
                "Évaluer selon la fréquence d’allumage de son icône imprimée, la proximité du seuil A+1 "
                "d’Éveil de la Forêt, les Souches disponibles pour son verso Repousse et la protection "
                "tampon contre la sanction plafonnée du Patron."
            )
            entrees_plancher = ["ARBRE", "SOUCHE"]
            sorties = ["REPOUSSE"]
        elif fam == "REVE":
            nom_base = REVE_THEMES_V8_BLANC[sid]
            icones_h = None
            cablage = None
            cycle = "SIMPLE_CONTINU"
            fenetre_badge = "RÊVE · TEMPS 4"
            pictos = ["PIC_ETOUFFER", "PIC_GLISSER", "PIC_NEUTRE", "PIC_ARBRE"]
            mots_cles = "Tuile neutre V8.1 · Entrée col. 6 · 1 pion Dérive / 2 pions Étouffement"
            texte_regle = (
                "Tuile à blanc (Cœur V8.1 pur) : aucun pouvoir Recto additionnel. "
                "Construite exclusivement en colonne 6, elle agit selon les 4 points du Temps 4 : "
                "1 pion déclenche le Mode Dérive (glisse à gauche ou sort en Repousse en col. 1) ; "
                "2 pions déclenchent le Mode Étouffement d’1 machine active (plus Envoûtement si Entité présente) sans dériver."
            )
            heuristique = (
                "Construire en colonne 6 quand la colonne est libre, puis arbitrer entre Mode Dérive à 1 pion "
                "(libérer la colonne 6 ou sortir automatiquement en Repousse depuis la colonne 1) et Mode Étouffement à 2 pions "
                "(neutraliser 1 machine critique et déclencher la Marche arrière via Entités)."
            )
            entrees_plancher = ["POSITION_REVE", "SOUCHE"]
            sorties = ["ANNULATION", "REPOUSSE"]
        else:
            nom_base = NID_THEMES_V8_BLANC[sid]
            icones_h = None
            cablage = None
            cycle = "SIMPLE_CONTINU"
            fenetre_badge = "ÉCLOSION · TEMPS 3A"
            pictos = ["PIC_NID", "PIC_PONDRE", "PIC_NEUTRE", "PIC_ARBRE"]
            mots_cles = "Tuile neutre V8.1 · Pondre 1 à l’Éclosion & conversion finale de Souches"
            texte_regle = (
                "Tuile à blanc (Cœur V8.1 pur) : aucun pouvoir Recto additionnel. "
                "À l’Éclosion (Temps 3a), Pond 1 Insecte sur sa parcelle ou une parcelle survivante adjacente "
                "et allume Insecte ; enracinable à l’Accalmie pour convertir ses Souches au bilan final."
            )
            heuristique = (
                "Construire tôt pour alimenter le circuit fermé de 5 Insectes (Harcèlement libre et appoint de Parade "
                "sur des Défenseurs qui rentrent en main au premier choc), puis Enraciner à l’Accalmie pour le bilan final du Tour 8."
            )
            entrees_plancher = ["NID", "INSECTE", "SOUCHE"]
            sorties = ["INSECTE", "REPOUSSE"]

        titre_complet = f"{nom_base} (Neutre V8.1)"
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
            "vecteurs": "V8_1_COEUR_BLANC",
            "entrees_plancher": entrees_plancher,
            "entrees_synergie": [],
            "entrees": list(entrees_plancher),
            "sorties": sorties,
            "paiement": [],
            "nature": "ACTION",
            "declencheurs_amorces": ["ICONE_INSECTE"] if fam == "CROISSANCE" else (["ICONE_REVE"] if fam == "REVE" else []),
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
                "entite_illustree": f"{nom_base} — support de frontière {alias} (mode Cœur V8.1 à blanc)",
                "brief_illustration": f"Emplacement de frontière {alias} en attente du Chantier Tuiles V8.1.",
                "pitch_ambiance": f"Frontière {orig} vers {vois} réduite à l’essence pure du Cœur V8.1.",
                "texte_regle": {
                    "face_1": texte_regle,
                    "face_2": None,
                    "enracine": None,
                },
                "decision_et_renoncement": {
                    "choix": "Investir 2 Défenseurs pour activer le support natif et préparer sa mise en Repousse.",
                    "renoncement": "Mobiliser temporairement 2 Défenseurs hors de la défense immédiate en forêt.",
                },
            },
            "temoins": [
                {
                    "id": f"{sid}_T1",
                    "statut": "OK",
                    "resume": f"Construction à blanc sur {alias}, cycle actif dans le Cœur V8.1 et conversion finale du verso {vr['motif']}.",
                    "etat_initial": {"mode": "V8_1_BLANC", "slot": sid},
                }
            ],
            "heuristique_bot": heuristique,
            "engine_sync_status": "ACTIVE_VERIFIED",
            "statut_conception": "COEUR_BLANC_V8_1",
        }

    doc: dict[str, Any] = {
        "_meta": {
            "projet": "Amazonia : Dernier Rempart — Catalogue Cœur V8.1 à Blanc (V8.1-Blanc · 30 Tuiles Neutres)",
            "schema_version": "8.1.0",
            "socle_verrouille": "8.1.0",
            "cadrage_source": "docs/sources_v8/regles_coeur_v8_1.md",
            "etape_active": "COEUR_V8_1_BLANC",
            "statut_global": "COEUR_BLANC_ACTIVE_VERIFIED",
            "genere_le": "2026-12-08",
            "slots_count": 30,
            "c02_supprime": True,
            "panel_id": "canon_v8_1",
            "note_retrocompatibilite": (
                "Socle V8.1-Blanc : 30 tuiles neutres (0 texte Recto, icônes imprimées et versos Repousse conservés) "
                "destinées à la campagne cible 50 % sur les 394 assises orientées avant le Chantier Tuiles V8.1. "
                "Archives v8.0, v7.0, v6.5, v6.4, v6.3 et v6.2 intégralement sanctuarisées."
            ),
        },
        "referentiel_pictogrammes": copy.deepcopy(DEFAULT_REFERENTIEL_PICTOGRAMMES_V8_1),
        "casting_gardiens_verrouille": casting_out,
        "carte_des_roles": {
            "statut": "COEUR_V8_1_BLANC_NEUTRE",
            "roles": {
                "neutres_blanc": [f"{s}={SLOTS_BY_ID[s][3]}" for s, *_ in SLOTS_SPEC_30],
                "autonomie_A0": [f"{s}={SLOTS_BY_ID[s][3]}" for s in sorted(A0_AUTONOMOUS_SLOTS)],
                "passerelles_horloge": passerelles,
                "lois_passives": [],
            },
        },
        "rapport_audit_197": {
            "verdict_global": "OK",
            "c02_word_count_purged": True,
            "note": "Audit étendu aux 394 assises orientées (197 paires chirales) sans Nid dans Sommeil/Éveil dans rapport_audit_394.",
        },
        "rapport_audit_394": {},
        "tuiles_ciblees": tuiles_out,
    }

    errs = validate_tiles_canon_v8_1(doc, strict=True)
    if errs:
        raise RuntimeError("Validation tiles_canon_v8_1 échouée :\n" + "\n".join(errs))
    audit_rep = audit_tiles_catalog_394_v8(doc, include_nid_joker=False)
    if audit_rep["verdict_global"] != "OK":
        raise RuntimeError("Audit 394 V8.1 échoué :\n" + "\n".join(audit_rep["errors"]))
    doc["rapport_audit_394"] = audit_rep
    return doc


def write_canon_v8_1_files() -> dict[str, Any]:
    doc = build_canon_v8_1_blanc_document()
    V8_1_CONTRACT_PATH.write_text(
        json.dumps(doc, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
        newline="\n",
    )
    lines = [
        "# Catalogue Cœur V8.1 à Blanc (`V8.1-Blanc` — 30 Tuiles Neutres)",
        "",
        "Référence générée depuis `contracts/tiles_canon_v8_1.json` (`0` pouvoir Recto, icônes imprimées et versos *Repousse* actifs, sans Nid dans les victoires anticipées).",
        "",
        "| Slot | Frontière | Famille | Icônes imprimées | Verso Repousse |",
        "| :---: | :---: | :--- | :--- | :---: |",
    ]
    for sid, fam, _o, _v, alias in SLOTS_SPEC_30:
        t = doc["tuiles_ciblees"][sid]
        ics = " \\| ".join(ic.replace("ICONE_", "") for ic in (t["icones_horloge"] or [])) or "—"
        lines.append(f"| `{sid}` | `{alias}` | `{fam}` | {ics} | `{t['verso_repousse']['label_visuel']}` |")
    OUT_MD_PATH.write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
    return doc


def main() -> int:
    doc = write_canon_v8_1_files()
    rep = doc["rapport_audit_394"]
    print(
        f"build_canon_v8_1.py : OK ({V8_1_CONTRACT_PATH.as_posix()}, 30 tuiles neutres V8.1-Blanc, "
        f"394 assises orientées : Sommeil {rep['sommeil_constructible']}, Éveil {rep['eveil_constructible']}, "
        f"include_nid_joker={rep['include_nid_joker']})"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
