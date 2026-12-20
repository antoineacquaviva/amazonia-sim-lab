"""Compilateur deterministe du Studio visuel V9 (docs/data/studio_bundle_v9.js)."""

from __future__ import annotations

import json
import sys
from collections.abc import Mapping
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from engine import (
    ALL_394_ORIENTED_CIRCLES,
    DEFAULT_CHIFFRES_GRAVES,
    DIFFICULTY_POSITIONS,
    PEUPLE_SHORT_CODE,
    PISTE_TACTIQUES_HORLOGE,
    is_horaire_circle,
)

ORDER_FAMILIES: tuple[str, ...] = ("M", "R", "O", "H", "E", "I")
MATRICE_PAIRES: dict[str, tuple[str, str]] = {
    "M_R": ("G1", "G2"),
    "R_M": ("G2", "G1"),
    "M_O": ("G3", "G4"),
    "O_M": ("G4", "G3"),
    "R_O": ("G5", "G6"),
    "O_R": ("G6", "G5"),
    "M_H": ("G7", "R3"),
    "H_M": ("R3", "G7"),
    "M_E": ("G8", "R7"),
    "E_M": ("R7", "G8"),
    "R_H": ("G9", "R4"),
    "H_R": ("R4", "G9"),
    "R_E": ("G10", "R8"),
    "E_R": ("R8", "G10"),
    "O_H": ("G11", "R5"),
    "H_O": ("R5", "G11"),
    "O_E": ("G12", "R9"),
    "E_O": ("R9", "G12"),
    "M_I": ("G13", "M1"),
    "I_M": ("M1", "G13"),
    "R_I": ("G14", "M2"),
    "I_R": ("M2", "G14"),
    "O_I": ("G15", "M3"),
    "I_O": ("M3", "G15"),
    "H_E": ("R1", "R2"),
    "E_H": ("R2", "R1"),
    "H_I": ("R6", "M4"),
    "I_H": ("M4", "R6"),
    "E_I": ("R10", "M5"),
    "I_E": ("M5", "R10"),
}


def _studio_v9_frontier_slots(short_peuples: tuple[str, ...]) -> list[str]:
    n = len(short_peuples)
    out: list[str] = []
    for s in range(n):
        t0, t1 = MATRICE_PAIRES[f"{short_peuples[s]}_{short_peuples[(s + 1) % n]}"]
        out.extend((t0, t1))
    return out

TILE_QUESTIONS: dict[str, str] = {
    "G1": "Le fauve reste-t-il à l'affût pour sauver un combat (A), ou se cache-t-il dans le sac pour frapper par surprise (B) ?",
    "G2": "Priver Le Patron d'un jeton Machine hors du sac (A), ou récompenser un Piège tendu derrière la machine (B) ?",
    "G3": "Faire voltiger un allié autour de la table (A), défendre deux parcelles avec le Duel (B), ou réveiller un autre Gardien (C) ?",
    "G4": "Dévier une machine avec le second dé des Oiseaux (A), coucher un Arbre pour l'Étouffer (B), ou piquer en renfort dessus (C) ?",
    "G5": "Poster un guetteur en réserve sur le perchoir (A), ou remplacer à chaud un Défenseur par un Piège (B) ?",
    "G6": "Révéler à découvert la prochaine pioche d'un joueur (A), ou décaler d'une case une machine annoncée (B) ?",
    "G7": "Mettre des Souches à l'abri pour la fin (A), coucher un Défenseur pour rendre une Souche indestructible (B), ou faire avancer un Rêve vide (C) ?",
    "G8": "Convertir le surplus de défense en Altérations (A), ou glisser un faux jeton dans le sac (B) ?",
    "G9": "Enrouler un Piège pour bloquer un jeton Machine un tour (A), ou prêter un Piège comme Défenseur sur un Rêve (B) ?",
    "G10": "Tendre 1 anneau d'Altération au sol en embuscade (A), ou camoufler toute une parcelle sous les feuilles mortes (B) ?",
    "G11": "Imiter à la volée une autre tuile active (A), déplacer Le Patron à votre guise (B), ou envoyer un Défenseur vers un Rêve (C) ?",
    "G12": "Pousser un grand cri unique qui Altère sa frontière avant de s'Enraciner (A), repousser depuis les Souches même en Repousse (B), ou faire sauter un Rêve vers la gauche (C) ?",
    "G13": "Avaler des Insectes en forêt pour faire Reculer d'autant (A), ou éventrer un Nid pour vider d'un coup la réserve (B) ?",
    "G14": "Creuser sous une case pour réduire le prochain Seuil (A), pondre deux Insectes sous la machine (B), ou couver sous un Nid pour partager son sort (C) ?",
    "G15": "Déposer du pollen qui doublera un autre Gardien (A), ou pondre autour des Oiseaux en changeant de bandeau (B) ?",
    "R1": "Faire résonner le Tambour en fin d'Assaut sur tous les Rêves (A), retenir captive une machine Altérée (B), ou Altérer sur H/E chaque fois que le Tambour fait Glisser ce Rêve (C) ?",
    "R2": "Adopter la mémoire d'un Rêve déjà en Repousse (A), barrer le rayon derrière chaque machine Altérée (B), ou doubler l'écho du Tambour (C) ?",
    "R3": "Faire face sans Étouffer en ajoutant sa défense à toute la case (A), ou redéployer ses rêveurs en forêt après le songe (B) ?",
    "R4": "Ouvrir tous les paravents dès la fin de la 1re vague (A), ou former une chaîne humaine qui stoppe l'avancée avant vos Défenseurs (B) ?",
    "R5": "Réunir un Grand Conseil multi-Peuples qui glisse vite et allume Entraide (A), ou bâtir à distance n'importe quelle tuile de la table (B) ?",
    "R6": "Faire refleurir les Souches du rayon par vos Insectes, Actif ou en Repousse (A), ou offrir une ultime Accalmie à la fin du Tour 7 (B) ?",
    "R7": "Inverser la marche des machines activées sur sa case (A), faire Reculer les engins Altérés sans user leur anneau (B), ou Glisser aussi en Étouffant (C) ?",
    "R8": "Refléter chaque Piège sur le rayon voisin en face (A), ou laisser/placer Le Patron sur E/R au Ménage pour Glisser d'une case en sautant (B) ?",
    "R9": "Le poser librement en case 1 à 6 puis siffler un Gardien actif (A), échanger la position des deux machines d'un rayon (B), ou Étouffer dès un seul Défenseur (C) ?",
    "R10": "Rendre 1 ou 2 Insectes pour sauter d'autant de cases (A), convertir les Insectes sous les machines en Altérations (B), ou garder ouverts les paravents des Entités et des Insectes (C) ?",
    "M1": "Engluer les machines sur la parcelle du Nid (A), projeter la défense du Nid sur toutes les parcelles voisines (B), ou épargner les Insectes en Parade sur les 2 rayons du Nid (C) ?",
    "M2": "Transformer 2 Insectes réunis en fosse-piège (A), ou faire migrer le Nid avec sa colonie avant chaque ponte (B) ?",
    "M3": "Faire tomber le Guêpier en embuscade sur l'assaillant (A), charger puis catapulter la colonie n'importe où (B), ou ouvrir dès la 1re vague toute parcelle portant un Insecte (C) ?",
    "M4": "Envoyer à l'Éclosion une abeille défendre un Rêve actif (A), ou compter la Ruche en Repousse vers Le Sommeil du Patron (B) ?",
    "M5": "Coucher des Arbres du Nid pour multiplier les pontes (A), semer du mycélium qui accélère les Rêves sur la piste (B), ou consumer un Insecte pour préserver les anneaux d'Altération (C) ?",
}

SINGLE_OR_EPILOGUE: frozenset[str] = frozenset(
    {"G2:A", "G10:B", "G12:A", "G14:C", "R1:B", "R6:A", "R6:B", "M4:B"}
)

VERDICT_META: dict[str, dict[str, Any]] = {
    "avere": {"key": "avere", "label": "Fait ses preuves", "order": 1},
    "direct": {"key": "direct", "label": "Utile & directe", "order": 2},
    "table": {"key": "table", "label": "À essayer à la table", "order": 3},
    "bridee": {"key": "bridee", "label": "Idée bridée (à ajuster)", "order": 4},
    "retrait": {"key": "retrait", "label": "En retrait", "order": 5},
}

PILE_META: list[dict[str, str]] = [
    {
        "key": "clair",
        "title": "1. Une piste se détache",
        "subtitle": "Une seule variante fait nettement ses preuves : choix rapide à confirmer.",
    },
    {
        "key": "gouts",
        "title": "2. À départager selon votre goût",
        "subtitle": "Au moins deux variantes solides : question de style ludique autour de la table.",
    },
    {
        "key": "table_ou_bridee",
        "title": "3. Pistes humaines ou idées bridées à sauver",
        "subtitle": "Variantes à éprouver entre joueurs humains ou freinées par une condition facile à assouplir.",
    },
    {
        "key": "revoir",
        "title": "4. Variantes sobres ou en retrait",
        "subtitle": "Effets directs discrets ou pistes en retrait à retoucher ou trancher selon votre envie.",
    },
]

PEUPLES_META: dict[str, dict[str, Any]] = {
    "M": {
        "code": "M",
        "rank": 1,
        "name": "Mammifères",
        "short": "Mammifères",
        "family": "Peuples Animaux",
        "tile_family": "GARDIEN",
        "natural_trigger": "PARADE",
        "asset": "1 jeton Duel (+1 défense au 1er combat)",
        "setup": "Duel en réserve",
        "color": "#B45309",
        "color_soft": "#FEF3C7",
        "color_border": "#D97706",
    },
    "R": {
        "code": "R",
        "rank": 2,
        "name": "Reptiles",
        "short": "Reptiles",
        "family": "Peuples Animaux",
        "tile_family": "GARDIEN",
        "natural_trigger": "FURTIVITE",
        "asset": "2 jetons Piège (annule attaque & Recule)",
        "setup": "1 Piège devant l'Abatteuse, 1 en réserve",
        "color": "#15803D",
        "color_soft": "#DCFCE7",
        "color_border": "#16A34A",
    },
    "O": {
        "code": "O",
        "rank": 3,
        "name": "Oiseaux",
        "short": "Oiseaux",
        "family": "Peuples Animaux",
        "tile_family": "GARDIEN",
        "natural_trigger": "ENTRAIDE",
        "asset": "2 dés secrets & Envol dès la 1re vague",
        "setup": "2 dés sous paravent",
        "color": "#0369A1",
        "color_soft": "#E0F2FE",
        "color_border": "#0284C7",
    },
    "H": {
        "code": "H",
        "rank": 4,
        "name": "Humains",
        "short": "Humains",
        "family": "Peuples Oniriques",
        "tile_family": "REVE",
        "natural_trigger": None,
        "asset": "1 pion Tambour (+1 Glisser sur Rêve actif)",
        "setup": "Tambour en réserve",
        "color": "#B91C1C",
        "color_soft": "#FEE2E2",
        "color_border": "#DC2626",
    },
    "E": {
        "code": "E",
        "rank": 5,
        "name": "Entités",
        "short": "Entités",
        "family": "Peuples Oniriques",
        "tile_family": "REVE",
        "natural_trigger": None,
        "asset": "3 anneaux d'Altération (Recule sans attaquer)",
        "setup": "1 Altération sur l'Abatteuse, 2 en réserve",
        "color": "#6D28D9",
        "color_soft": "#EDE9FE",
        "color_border": "#7C3AED",
    },
    "I": {
        "code": "I",
        "rank": 6,
        "name": "Insectes",
        "short": "Insectes",
        "family": "L'Essaim",
        "tile_family": "CROISSANCE",
        "natural_trigger": None,
        "asset": "5 pions Insecte persistants & Nids",
        "setup": "1 Insecte sur Abatteuse, 1 juste devant, 3 en réserve",
        "color": "#0F766E",
        "color_soft": "#CCFBF1",
        "color_border": "#0D9488",
    },
}

DIFFICULTY_LABELS: dict[str, str] = {
    "DECOUVERTE": "Découverte (1-1-2-3-4, pos. 1-2)",
    "NORMAL": "Normal (1-1-2-3-4, pos. 2-4)",
    "TENDU": "Tendu (1-1-2-3-4, pos. 3-4)",
}


def _fmt_fr(val: float, decimals: int = 1, *, signed: bool = False) -> str:
    rounded = round(float(val), decimals)
    if abs(rounded) < (0.5 * (10.0 ** (-decimals))):
        rounded = 0.0
    txt = f"{rounded:.{decimals}f}".replace(".", ",")
    if signed and rounded > 0.0:
        return "+" + txt
    return txt


def compute_profile_editorial(
    tile: Mapping[str, Any],
    prof: Mapping[str, Any],
    metrics: Mapping[str, Any] | None,
    catalog_lookup: Mapping[str, tuple[str, str]],
) -> dict[str, Any] | None:
    if not isinstance(metrics, Mapping):
        return None

    tid = str(tile["tile_id"])
    pid = str(prof["profile_id"])
    key = f"{tid}:{pid}"
    famille = str(tile["famille"])

    d_ed = float(metrics.get("delta_vs_etalon_pct") or 0.0)
    ci_raw = metrics.get("ci95")
    if isinstance(ci_raw, (list, tuple)) and len(ci_raw) >= 2:
        ci_lo = float(ci_raw[0])
    else:
        ci_lo = d_ed

    t_build_raw = (
        metrics.get("eco_mean_build_turn")
        if metrics.get("eco_mean_build_turn") is not None
        else metrics.get("mean_build_turn")
    )
    t_build = float(t_build_raw) if t_build_raw is not None else None

    if metrics.get("material_acts_per_game") is not None:
        mat_raw = metrics["material_acts_per_game"]
    elif metrics.get("mat_acts_per_game") is not None:
        mat_raw = metrics["mat_acts_per_game"]
    elif metrics.get("eco_material_acts") is not None:
        mat_raw = metrics["eco_material_acts"]
    else:
        mat_raw = metrics.get("acts_per_game") or 0.0
    mat_acts = float(mat_raw)

    rooted_raw = (
        metrics.get("rooted_rate")
        if metrics.get("rooted_rate") is not None
        else metrics.get("eco_rooted_rate")
    )
    rooted = float(rooted_raw or 0.0)
    d_bga = float(metrics.get("delta_bga_pt") or 0.0)
    tve = (
        float(metrics["tve_profile_pct"])
        if metrics.get("tve_profile_pct") is not None
        else None
    )
    sa = float(metrics.get("silent_agency_pct") or 0.0)
    vlp = float(metrics.get("vlp_pt") or 0.0)
    c_cls = str(
        metrics.get("choice_cls")
        or metrics.get("choice_class")
        or ("AUTOMATIQUE_SILENCIEUX" if prof.get("is_continuous") else "")
    )

    # Repere 1 : Agit en partie ?
    if key in SINGLE_OR_EPILOGUE:
        if (
            mat_acts >= 0.85
            or (tve is not None and tve >= 55.0)
            or (key == "M4:B" and ci_lo > 0.3)
        ):
            presence_level = 3
            presence_label = "Fidèle à son rôle"
        elif (
            mat_acts >= 0.35
            or (tve is not None and tve >= 30.0)
            or ci_lo > 0.0
        ):
            presence_level = 2
            presence_label = "Régulièrement"
        elif mat_acts >= 0.12 or (tve is not None and tve >= 15.0):
            presence_level = 1
            presence_label = "Occasionnellement"
        else:
            presence_level = 0
            presence_label = "Presque jamais"
    else:
        if mat_acts >= 2.0:
            presence_level = 3
            presence_label = "Souvent"
        elif mat_acts >= 0.85:
            presence_level = 2
            presence_label = "Environ 1 fois / partie"
        elif mat_acts >= 0.15:
            presence_level = 1
            presence_label = "Rarement"
        else:
            presence_level = 0
            presence_label = "Presque jamais"

    if key == "R6:A":
        n_per_100 = round(mat_acts * 100.0)
        presence_detail = (
            "carte de fin de partie · active ou enracinée"
            f" ({n_per_100} déclenchements sur 100 parties)"
        )
    elif key in {"M4:B", "R6:B"}:
        n_per_100 = round(mat_acts * 100.0)
        presence_detail = (
            f"carte de fin de partie · enracinée dans {_fmt_fr(rooted, 0)} % des parties"
            f" ({n_per_100} déclenchements sur 100 parties)"
        )
    else:
        tour_part = (
            f" · bâtie vers le tour {_fmt_fr(t_build, 1)}"
            if t_build is not None
            else ""
        )
        if mat_acts < 0.02:
            presence_detail = f"0 déclenchement observé{tour_part}"
        else:
            presence_detail = f"{_fmt_fr(mat_acts, 1)} fois par partie{tour_part}"

    # Repere 2 : Fait reflechir ?
    if (c_cls == "RAIL_OU_TIRAGE_BOT" and vlp >= 0.22) or key in {
        "R10:C",
        "G2:A",
        "R2:A",
    }:
        think_level = -1
        think_label = "À voir entre humains"
        think_detail = (
            "éclaire 2 paravents : précieux entre humains"
            if key == "R10:C"
            else "vrai enjeu tactique, que des bots muets exploitent mal"
        )
    elif vlp >= 0.25:
        think_level = 3
        think_label = "Oui, vrai dilemme"
        think_detail = "la meilleure option dépend du plateau"
    elif sa >= 6.0:
        think_level = 3
        think_label = "Oui, oriente la pose muette"
        think_detail = f"modifie {_fmt_fr(sa, 1)} % des placements sous paravent"
    elif vlp >= 0.12:
        think_level = 2
        think_label = "Un peu"
        think_detail = "choix de timing ou de cible ponctuel"
    elif sa >= 3.0:
        think_level = 2
        think_label = "Oui, sans clic"
        think_detail = f"modifie {_fmt_fr(sa, 1)} % des placements sous paravent"
    elif c_cls == "AUTOMATIQUE_SILENCIEUX":
        think_level = 0
        think_label = "Effet direct"
        think_detail = "s'applique tout seul sans clic"
    else:
        think_level = 1
        think_label = "Peu d'enjeu au clic"
        think_detail = "une option domine ou les cibles se valent"

    # Repere 3 : Equilibre
    clamped = max(-5.0, min(5.0, d_ed))
    balance_pos_pct = round(50.0 + clamped * 9.6, 1)
    if abs(d_ed) <= 1.0:
        balance_label = "Équilibrée"
        balance_tone = "ok"
    elif 1.0 < d_ed <= 2.4:
        balance_label = "Un peu forte"
        balance_tone = "high"
    elif d_ed > 2.4:
        balance_label = "Très forte (à doser)"
        balance_tone = "very-high"
    elif -2.4 <= d_ed < -1.0:
        balance_label = "Un peu faible"
        balance_tone = "low"
    else:
        balance_label = "Faible en l'état"
        balance_tone = "very-low"
    balance_detail = f"{_fmt_fr(d_ed, 1, signed=True)} pt vs tuile générique"

    # Verdicts editoriaux (ordre de priorite strict Section 4.3)
    verdict_key: str
    why: str
    if d_bga > 0.50:
        verdict_key = "bridee"
        why = (
            f"Efficace sur le plateau, mais gourmande en clics en ligne"
            f" ({_fmt_fr(d_bga, 1, signed=True)} arrêt/tour) : à simplifier si vous la retenez."
        )
    elif key == "G7:A" and mat_acts < 0.05:
        verdict_key = "bridee"
        why = (
            "Bloquée en mode Normal : une parcelle à 2 Arbres ne laisse qu'une Souche isolée,"
            " or le texte exige 2 palets. À assouplir d'une phrase."
        )
    elif key == "G2:B" and mat_acts < 0.05:
        verdict_key = "bridee"
        why = (
            "Presque jamais déclenchée en simulation faute de Piège déjà posé derrière la machine."
            " À assouplir ou tester entre humains."
        )
    elif (
        t_build is not None
        and t_build <= 3.7
        and presence_level <= 1
        and key not in {"R6:A", "R6:B", "M4:B"}
    ):
        verdict_key = "bridee"
        n_per_100 = round(mat_acts * 100.0)
        why = (
            f"Bâtie à temps, mais sa condition se présente trop rarement"
            f" ({n_per_100} fois sur 100 parties) : facile à élargir si l'idée vous plaît."
        )
    elif (
        famille == "REVE"
        and t_build is not None
        and t_build >= 4.1
        and (presence_level <= 1 or d_ed < -1.5)
    ):
        verdict_key = "bridee"
        why = (
            f"Arrive souvent tard en jeu (vers le tour {_fmt_fr(t_build, 1)})"
            " à cause de la file d'attente en case 6 des Rêves."
        )
    elif think_level == -1:
        verdict_key = "table"
        if key == "R10:C":
            why = (
                "Éclaire deux paravents dès le début du tour : un vrai levier de"
                " coordination humaine à éprouver autour de la table."
            )
        elif key in {"G2:A", "R2:A"}:
            why = (
                "Mécanique singulière bien équilibrée, dont le ressenti se juge"
                " surtout entre joueurs humains."
            )
        else:
            why = (
                "Le choix compte vraiment, mais les bots muets le lisent encore mal :"
                " à départager à la table."
            )
    elif presence_level >= 2 and think_level >= 2:
        verdict_key = "avere"
        why = "Agit régulièrement et propose un vrai intérêt tactique sans alourdir le rythme."
        if d_ed > 2.4:
            why += " Puissance élevée à doser au Temps 5."
    elif presence_level >= 2 and think_level in {0, 1} and c_cls != "FAUX_CHOIX":
        verdict_key = "direct"
        why = "Remplit clairement son rôle sans demander de clic inutile ni charger la réflexion."
    else:
        verdict_key = "retrait"
        if key in {"R6:A", "R6:B"}:
            why = (
                "Promesse de fin de bataille discrète sur le score moyen : à retenir"
                " surtout si vous aimez ce rendez-vous final."
            )
        else:
            why = "Impact modeste ou choix qui change peu l'issue de la partie en l'état."

    bga_warning: str | None = None
    if d_bga > 0.35:
        bga_warning = (
            f"Rythme en ligne : {_fmt_fr(d_bga, 1, signed=True)} arrêt/tour"
            " (à surveiller à 6 joueurs)"
        )

    alliance_text: str | None = None
    if metrics.get("best_any_partner") is not None:
        syn_partner = str(metrics["best_any_partner"])
        syn_val_raw = metrics.get("best_any_synergy_pct")
    else:
        syn_partner_raw = metrics.get("best_partner_profile")
        syn_partner = str(syn_partner_raw) if syn_partner_raw else ""
        syn_val_raw = metrics.get("synergy_2x2_pct")

    if (
        syn_partner
        and syn_partner in catalog_lookup
        and syn_val_raw is not None
        and float(syn_val_raw) >= 0.85
    ):
        p_tile_name, p_prof_title = catalog_lookup[syn_partner]
        p_pid = syn_partner.split(":", 1)[1]
        alliance_text = (
            f"Belle alliance avec : {p_tile_name} ({p_pid} · {p_prof_title},"
            f" {_fmt_fr(float(syn_val_raw), 1, signed=True)} pt)"
        )

    return {
        "verdict_key": verdict_key,
        "verdict_label": VERDICT_META[verdict_key]["label"],
        "why": why,
        "presence_level": presence_level,
        "presence_label": presence_label,
        "presence_detail": presence_detail,
        "think_level": think_level,
        "think_label": think_label,
        "think_detail": think_detail,
        "balance_pos_pct": balance_pos_pct,
        "balance_label": balance_label,
        "balance_tone": balance_tone,
        "balance_detail": balance_detail,
        "bga_warning": bga_warning,
        "alliance_text": alliance_text,
    }


def compute_tile_editorial(
    tile_out: Mapping[str, Any],
) -> tuple[str | None, str, float | None]:
    profs = list(tile_out.get("profiles") or [])
    if not profs or any(pr.get("editorial") is None for pr in profs):
        return (
            None,
            "Comparez le texte complet des variantes côte à côte et marquez votre préférence (★ Retenir, 🛠 À retravailler ou ✕ Écarter).",
            None,
        )

    d_eds = [float((pr.get("metrics") or {}).get("delta_vs_etalon_pct") or 0.0) for pr in profs]
    contrast_pt = round(max(d_eds) - min(d_eds), 2)

    by_v: dict[str, list[Mapping[str, Any]]] = {
        "avere": [],
        "direct": [],
        "table": [],
        "bridee": [],
        "retrait": [],
    }
    for pr in profs:
        vk = str(pr["editorial"]["verdict_key"])
        by_v[vk].append(pr)

    n_avere = len(by_v["avere"])
    n_direct = len(by_v["direct"])
    n_table = len(by_v["table"])
    n_bridee = len(by_v["bridee"])
    n_retrait = len(by_v["retrait"])

    def _fmt_names(items: list[Mapping[str, Any]]) -> str:
        return " et ".join(f"{it['profile_id']} ({it['title']})" for it in items)

    if (n_avere + n_direct) >= 2 and n_avere >= 1:
        pile = "gouts"
        solids = by_v["avere"] + by_v["direct"]
        advice = f"Deux pistes solides à départager selon votre goût : {_fmt_names(solids)}."
        if n_table > 0:
            verb_r = "restent" if n_table > 1 else "reste"
            advice += f" ({_fmt_names(by_v['table'])} {verb_r} à éprouver à la table.)"
        elif n_bridee > 0:
            verb_d = "demanderaient" if n_bridee > 1 else "demanderait"
            advice += f" ({_fmt_names(by_v['bridee'])} {verb_d} un léger ajustement.)"
    elif n_avere == 1 or (n_avere == 0 and n_direct == 1 and n_retrait == len(profs) - 1):
        pile = "clair"
        lead = by_v["avere"][0] if n_avere == 1 else by_v["direct"][0]
        advice = f"La piste {lead['profile_id']} ({lead['title']}) se détache nettement"
        if n_table > 0:
            verb_m = "méritent" if n_table > 1 else "mérite"
            advice += f" ; {_fmt_names(by_v['table'])} {verb_m} un essai entre humains."
        elif n_bridee > 0:
            verb_p = "pourraient" if n_bridee > 1 else "pourrait"
            advice += f" ; {_fmt_names(by_v['bridee'])} {verb_p} suivre avec une retouche."
        else:
            advice += "."
    elif n_avere == 0 and (n_table + n_bridee) >= 1:
        pile = "table_ou_bridee"
        if n_table > 0 and n_bridee > 0:
            adj_b = "bridées mais récupérables" if n_bridee > 1 else "bridée mais récupérable"
            advice = (
                f"{_fmt_names(by_v['table'])} à trancher à la table ;"
                f" {_fmt_names(by_v['bridee'])} {adj_b} d'un ajustement."
            )
        elif n_table > 0:
            advice = f"Pistes humaines à tester autour de la table : {_fmt_names(by_v['table'])}."
        else:
            verb_m = "méritent" if n_bridee > 1 else "mérite"
            advice = (
                f"Aucune variante ne sort d'emblée : {_fmt_names(by_v['bridee'])}"
                f" {verb_m} un coup d'œil pour lever son blocage."
            )
    else:
        pile = "revoir"
        if n_direct >= 1:
            verb_f = "font" if n_direct > 1 else "fait"
            advice = (
                f"Variantes sobres sans relief majeur : {_fmt_names(by_v['direct'])}"
                f" {verb_f} le travail, les autres options sont en retrait."
            )
        else:
            advice = "Variantes actuellement en retrait : comparez les idées pour retenir celle à retravailler."

    return pile, advice, contrast_pt


def _load_optional_sealed_catalog(sealed_path: Path) -> dict[str, Any] | None:
    if not sealed_path.is_file():
        return None
    raw = json.loads(sealed_path.read_text(encoding="utf-8"))
    if not isinstance(raw, dict) or not isinstance(raw.get("tiles"), dict):
        return None
    return dict(raw)


def _load_optional_studio_metrics(
    metrics_path: Path,
) -> tuple[
    dict[str, Any],
    dict[str, Any],
    dict[str, Any] | None,
    dict[str, Any] | None,
    list[dict[str, Any]],
    dict[str, Any] | None,
    dict[str, Any] | None,
]:
    if not metrics_path.is_file():
        return {}, {}, None, None, [], None, None
    raw = json.loads(metrics_path.read_text(encoding="utf-8"))
    if not isinstance(raw, dict):
        return {}, {}, None, None, [], None, None
    profiles = (
        dict(raw["profiles"]) if isinstance(raw.get("profiles"), dict) else dict(raw)
    )
    frontiers = (
        {str(k): v for k, v in raw["frontiers"].items()}
        if isinstance(raw.get("frontiers"), dict)
        else {}
    )
    summary = raw.get("baseline_etalon_dual15")
    summary_out = dict(summary) if isinstance(summary, dict) else None
    exp_summary = raw.get("experience_summary")
    exp_out = dict(exp_summary) if isinstance(exp_summary, dict) else None
    top_syn = raw.get("top_synergies_any_frontier")
    top_syn_out = list(top_syn) if isinstance(top_syn, list) else []
    cat_4b = raw.get("catalogs_4b")
    cat_4b_out = dict(cat_4b) if isinstance(cat_4b, dict) else None
    verif_sc = raw.get("verif_catalogue_scelle")
    verif_sc_out = dict(verif_sc) if isinstance(verif_sc, dict) else None
    return (
        profiles,
        frontiers,
        summary_out,
        exp_out,
        top_syn_out,
        cat_4b_out,
        verif_sc_out,
    )


def build_studio_payload(root: Path = ROOT) -> dict[str, Any]:
    catalog_path = root / "contracts" / "tiles_candidates_v9.json"
    sealed_path = root / "contracts" / "catalog_scelle_v9.json"
    livret_path = root / "docs" / "sources_v9" / "livret_regles_coeur.md"
    metrics_path = root / "data" / "studio_metrics_v9.json"

    catalog = json.loads(catalog_path.read_text(encoding="utf-8"))
    sealed_catalog_v9 = _load_optional_sealed_catalog(sealed_path)
    livret_md = livret_path.read_text(encoding="utf-8").replace("\r\n", "\n")
    (
        metrics_by_key,
        frontier_duels,
        baseline_summary,
        experience_summary,
        top_synergies_any_frontier,
        catalogs_4b,
        verif_catalogue_scelle,
    ) = _load_optional_studio_metrics(metrics_path)

    catalog_lookup: dict[str, tuple[str, str]] = {
        f"{tile['tile_id']}:{prof['profile_id']}": (
            str(tile["name"]),
            str(prof["title"]),
        )
        for tile in catalog["tiles"]
        for prof in tile["profiles"]
    }

    tiles_out: list[dict[str, Any]] = []
    for tile in catalog["tiles"]:
        t_copy = dict(tile)
        tid = str(tile["tile_id"])
        t_copy["question"] = TILE_QUESTIONS.get(tid, "")
        prof_list: list[dict[str, Any]] = []
        for prof in tile["profiles"]:
            p_copy = dict(prof)
            key_short = f"{tid}:{prof['profile_id']}"
            eff_key = str(prof["effect_key"])
            if key_short in metrics_by_key:
                p_copy["metrics"] = metrics_by_key[key_short]
            elif eff_key in metrics_by_key:
                p_copy["metrics"] = metrics_by_key[eff_key]
            p_copy["editorial"] = compute_profile_editorial(
                t_copy, p_copy, p_copy.get("metrics"), catalog_lookup
            )
            prof_list.append(p_copy)
        t_copy["profiles"] = prof_list
        pile, advice, contrast_pt = compute_tile_editorial(t_copy)
        t_copy["editorial_pile"] = pile
        t_copy["editorial_advice"] = advice
        t_copy["internal_contrast_pt"] = contrast_pt
        tiles_out.append(t_copy)

    frontiers_out: list[dict[str, Any]] = []
    for fr in catalog["frontiers"]:
        fr_copy = dict(fr)
        fid = str(fr["frontier_id"])
        fr_copy["duels_matrix"] = frontier_duels.get(fid) if frontier_duels else None
        frontiers_out.append(fr_copy)

    assises_out: list[dict[str, Any]] = []
    for a in ALL_394_ORIENTED_CIRCLES:
        short_p = tuple(PEUPLE_SHORT_CODE[p] for p in a.peuples)
        assises_out.append(
            {
                "index": a.index,
                "pair_id": a.circle_id,
                "orientation": a.orientation,
                "is_horaire": is_horaire_circle(a.peuples),
                "n_players": a.n_players,
                "key": a.key,
                "mirror_key": a.mirror_key,
                "dihedral_key": a.dihedral_key,
                "composition_key": a.composition_key,
                "peuples": list(short_p),
                "peuples_v1": list(a.peuples),
                "nb_animaux": a.nb_animaux,
                "nb_oniriques": a.nb_oniriques,
                "has_insectes": a.has_insectes,
                "frontier_slots": _studio_v9_frontier_slots(short_p),
                "active_tiles_v1": list(a.active_tiles),
            }
        )

    difficulties = [
        {
            "id": diff_id,
            "label": DIFFICULTY_LABELS[diff_id],
            "face": 1,
            "dotation": list(DEFAULT_CHIFFRES_GRAVES),
            "start_bull_pos": sb,
            "start_abat_pos": sa,
        }
        for diff_id, (sb, sa) in DIFFICULTY_POSITIONS.items()
    ]

    piste_tactiques = [
        {"col": col, "recto": clair.name, "verso": sombre.name}
        for col, (clair, sombre) in sorted(PISTE_TACTIQUES_HORLOGE.items())
    ]

    v1_cat_path = root / "contracts" / "tiles_v1_0_rc1.json"
    catalog_v1_0_rc1 = (
        json.loads(v1_cat_path.read_text(encoding="utf-8"))
        if v1_cat_path.is_file()
        else None
    )

    return {
        "schema_version": catalog["schema_version"],
        "updated_at": catalog["updated_at"],
        "scanner_protocol": catalog["scanner_protocol"],
        "metrics_loaded": bool(metrics_by_key),
        "baseline_summary": baseline_summary,
        "experience_summary": experience_summary,
        "top_synergies_any_frontier": top_synergies_any_frontier,
        "catalogs_4b": catalogs_4b,
        "sealed_catalog_v9": sealed_catalog_v9,
        "catalog_v1_0_rc1": catalog_v1_0_rc1,
        "verif_catalogue_scelle": verif_catalogue_scelle,
        "order_families": list(ORDER_FAMILIES),
        "peuples_meta": PEUPLES_META,
        "matrice_paires": MATRICE_PAIRES,
        "difficulties": difficulties,
        "piste_tactiques": piste_tactiques,
        "lots": catalog["lots"],
        "frontiers": frontiers_out,
        "tiles": tiles_out,
        "tile_questions": TILE_QUESTIONS,
        "editorial_piles_meta": PILE_META,
        "verdict_meta": VERDICT_META,
        "assises_394": assises_out,
        "livret_markdown": livret_md,
    }


def build_studio_bundle_js(root: Path = ROOT) -> str:
    payload = build_studio_payload(root)
    serialized = json.dumps(payload, ensure_ascii=False, separators=(",", ":"))
    return (
        "// Fichier genere automatiquement par scripts/build_studio_v9.py — ne pas editer a la main.\n"
        "window.AMAZONIA_STUDIO_V9 = " + serialized + ";\n"
    )


def main() -> int:
    out_path = ROOT / "docs" / "data" / "studio_bundle_v9.js"
    out_path.parent.mkdir(parents=True, exist_ok=True)
    js_src = build_studio_bundle_js(ROOT)
    out_path.write_text(js_src, encoding="utf-8", newline="\n")
    print(
        f"Studio bundle genere : {out_path} ({len(js_src.encode('utf-8')) / 1024.0:.1f} Ko)"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
