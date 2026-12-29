"""Registre des mesures : fiches, empreintes, états et consultation.

Le code calcule et consigne, l'IA interprète : ce module ne rédige aucune conclusion.

Une fiche résume une mesure (question, résultat, marge, taille, version) et renvoie au fichier
de résultats complet, qui reste la source. Les fiches d'un même calcul sont réunies dans un
fichier `fiches/<source>.jsonl`, une fiche par ligne, jamais réécrit.

Trois empreintes datent une mesure :
- le jeu, tiré du comportement (les parties témoins de la famille « moteur ») ;
- les bots, tirés de leurs fichiers ;
- l'outil, tiré des fichiers du moteur et de l'instrument qui a mesuré.

L'état d'une fiche se calcule à la lecture, en comparant ses empreintes à celles d'une
référence (l'arbre de travail, ou `main`) : à jour, à rejouer, historique.

Une retouche du moteur qui ne change aucune mesure (un compteur, un commentaire) change quand
même l'empreinte de l'outil. Plutôt que de tout rejouer, on la déclare, preuve à l'appui, dans
`contracts/equivalences_outil.json` : les mesures d'avant restent à jour, et l'affichage le dit.

Aucun instrument de mesure n'importe ce module : le modifier ne périme aucune mesure.
"""

from __future__ import annotations

import ast
import hashlib
import json
import shlex
import unicodedata
from collections.abc import Callable, Iterable, Iterator
from pathlib import Path
from typing import Any

RACINE = Path(__file__).resolve().parent.parent
SCHEMA_FICHE = "fiche-v1"

# Commande du labo -> module d'entrée de l'instrument, dans campaigns/
INSTRUMENTS: dict[str, str] = {
    "comparer": "labo",
    "tuile": "labo",
    "examen": "labo",
    "epreuve": "competence",
    "banc": "banc_commun",
    "chance": "chance",
    "synergies": "synergies",
    "apport": "apport",
    "enjeux": "enjeux",
    "usages": "usages",
    "causes": "causes",
    "banc-d3a": "labo",
    "banc-d3b": "labo",
    "etalonnage-presages": "etalonnage_presages",
    "marche2-candidat": "marche2_candidat",
    "sonde-3-bras": "sonde_candidat",
    "pretir": "programme",
    "campagne": "runner_s5",
}

ETATS = ("à jour", "à rejouer", "historique")
EQUIVALENCES = "contracts/equivalences_outil.json"
LIGNES_PAR_CALCUL = 30  # dans le sommaire ; les fiches, elles, sont toutes gardées

# Mots du jeu attachés aux options réglables, pour retrouver une mesure par son sujet
MOTS_DES_OPTIONS: dict[str, str] = {
    "difficulty": "difficulté départ des machines",
    "chiffres_graves": "chiffres gravés parcelles",
    "start_bulldozer_override": "départ du Bulldozer",
    "start_abatteuse_override": "départ de l'Abatteuse",
    "neutralized_tiles": "tuile neutralisée pouvoir éteint",
    "no_defenders_mode": "forêt sans défense",
    "open_paravents_bound": "paravents ouverts",
    "wave2_confirm_pass": "passe de confirmation 2e vague",
    "forbid_infiltrer": "Infiltration interdite",
    "undifferentiated_machines_probe": "machines indifférenciées Bulldozer Abatteuse",
    "disable_triomphe": "fins anticipées Veillée des Racines Sommeil du Patron",
    "build_wave2_only": "construction en 2e vague seulement",
    "build_end_of_turn": "construction en fin de tour",
    "auto_order_same_player": "ordre automatique des tuiles",
    "preplan_wave2": "2e vague préparée",
    "early_oiseaux_die": "dé des Oiseaux avancé",
    "piste_tactiques": "piste des Tactiques",
    "tactiques_params": "Tactiques Au loin Devant Sur place Seuil",
    "repousse_symbols": "symboles de Repousse",
    "dotation_pieges_poses": "Pièges posés au départ Reptiles",
    "dotation_anneaux_poses": "Anneaux posés au départ Entités",
    "dotation_insectes_poses": "Insectes posés au départ",
    "clairiere": "Clairière aux Racines Veillée Éveil de la Forêt Bilan Dernier Enracinement",
    "clairiere_cases_sombres_min": "Clairière ouverte à partir de cases sombres",
    "eveil_marge_veilleurs": "Éveil marge comptée en Veilleurs Clairière pure",
    "tapir_clairiere": "nouveau Tapir Mammifères veillent",
    "termitiere_clairiere": "nouvelle Termitière-Cathédrale s'enracine à deux Insectes",
    "gardiens_vague1": "Gardiens volontaires actifs ouverts en 1re vague à toute la table",
    "tambour_appel": "Dossier 2ter Tambour d'appel Tout Défenseur prime sur le Tambour Oubli à deux Défenseurs",
    "oubli_case_entiere": "Dossier 2ter Oubli de case entière zone fixe 1..5 sas case 6",
    "oubli_zone_fixe": "témoin borne fixe zone d'Oubli des Rêves 1..4 ou 1..5",
    "oubli_zone_modulee": "témoin ancienne modulation zone d'Oubli 1..5 ou 1..4 selon Peuples Oniriques",
    "cheffe_chantier_entame": "La Cheffe sur chantier déjà entamé",
    "parade_maintien": "Volet 3A maintien des Défenseurs après Parade Combat",
    "parade_couche": "Volet 3A machine couchée après Parade ou Super-Parade redressement",
    "profil_piste": "Volet 3A profil de piste arbres parcelles 1-1-2-3-4 1-2-2-3-3 2-2-2-2-3 1-1-3-3-3",
    "parade_super_recul": "Volet 3B recul de la machine sur Super-Parade défense supérieure au Seuil",
    "caiman_recul": "Volet 3B #01 Le Caïman noir recul après tout Combat sur sa frontière",
    "atele_coeur": "Volet 3B #03 L'Atèle +1 défense passive sur Cœur défendu de sa frontière",
    "toucan_frein": "Volet 3B #05 Le Toucan toco avance plafonnée à 1 parcelle boisée sur sa frontière",
    "permutation_16_19": "Volet 3B permutation #16 Termitière-Cathédrale +1 défense Défenseur+Insecte et #19 Ruche des Mélipones auto-enracinement Clairière",
    "guepier_sur_place": "Volet 3B #18 Le Guêpier des Hautes Cimes Sur place sans hausse de Seuil sur sa frontière",
    "ibijau_double_glisse": "Volet 3B #12 L'Ibijau double Glissement par Défenseur à l'Engagement",
    "insectes_depart_2": "Volet 3B dotation initiale Insectes 2 pions posés et 3 en réserve",
    "oiseaux_prechoix_vague2": "Dossier 4 Volet 4A pré-choix direct du dé des Oiseaux dès la 2e vague simultanée",
    "ruleset_profile": "profil de règles v1_0_rc ou v1_0_candidat",
    "central_card_override": "carte centrale Fin alternative forcée (AUTO, NONE ou identifiant #01..#29)",
    "central_track_overrides": "longueurs de pistes centrales surchargées par carte et taille de table 3J..6J",
    "hidden_neutralized_tiles": "tuile neutralisée à l'insu des bots (bras muette_a_l_insu sonde 3 bras)",
    "neutralize_nid_ponte": "couper la ponte de base d'un Nid neutralisé (true=texte_entier_coupe, false=ponte_seule_conservee)",
    "parcelle_init_bulldozer": "parcelle initiale du Bulldozer (1..3, dissociée de l'Abatteuse)",
    "parcelle_init_abatteuse": "parcelle initiale de l'Abatteuse (1..3, dissociée du Bulldozer)",
    "parcelle_init_piege_reptiles": "parcelle initiale du Piège Reptiles (1 posé, 2 en réserve, total 3)",
    "parcelles_init_insectes": "parcelles initiales des Insectes posés en forêt (reste en réserve sur 5)",
    "sans_arret_presage": "mode 7 tours pleins sans arrêt anticipé par Présage aux Tours 1 à 6",
    "presage_seuils_override": "grille de seuils [3J, 4J, 5J, 6J] des 9 Présages injectée par tir",
}


# --------------------------------------------------------------------------- empreintes


def _condense(parts: Iterable[tuple[str, bytes]]) -> str:
    h = hashlib.sha256()
    for nom, contenu in parts:
        h.update(nom.encode("utf-8") + b"\0" + contenu + b"\0")
    return h.hexdigest()[:12]


def empreinte_jeu(racine: Path) -> str | None:
    """Le jeu, identifié par les parties témoins du moteur (v1_0_rc + v1_0_candidat)."""
    chemin = racine / "tests" / "temoins_rc5.json"
    if not chemin.is_file():
        return None
    try:
        moteur = json.loads(chemin.read_text(encoding="utf-8")).get("moteur")
    except (ValueError, AttributeError):
        return None
    if not isinstance(moteur, dict) or not moteur:
        return None
    cand_moteur: dict[str, Any] | None = None
    cand_path = racine / "tests" / "temoins_v1_candidat.json"
    if cand_path.is_file():
        try:
            cand_raw = json.loads(cand_path.read_text(encoding="utf-8"))
            cand_moteur = cand_raw.get("moteur") or {
                k: v
                for k, v in (cand_raw.get("temoins") or {}).items()
                if str(k).startswith("B0_UNIFORME|")
            }
        except (ValueError, AttributeError):
            cand_moteur = None
    cible: Any = {"moteur": moteur, "moteur_candidat": cand_moteur} if cand_moteur else moteur
    brut = json.dumps(cible, sort_keys=True, ensure_ascii=False, separators=(",", ":"))
    return hashlib.sha256(brut.encode("utf-8")).hexdigest()[:12]


def empreinte_bots(racine: Path) -> str | None:
    """Les bots, identifiés par leurs fichiers : la moindre retouche change l'empreinte."""
    fichiers = sorted((racine / "bots").glob("*.py"))
    if not fichiers:
        return None
    return _condense((p.name, p.read_bytes()) for p in fichiers)


def modules_de_mesure(racine: Path, entree: str) -> list[str]:
    """Modules de campaigns/ atteints depuis le module d'entrée, imports différés compris."""
    vus: set[str] = set()
    pile = [entree]
    while pile:
        nom = pile.pop()
        chemin = racine / "campaigns" / f"{nom}.py"
        if nom in vus or not chemin.is_file():
            continue
        vus.add(nom)
        for noeud in ast.walk(ast.parse(chemin.read_text(encoding="utf-8"))):
            if isinstance(noeud, ast.ImportFrom) and noeud.module:
                if noeud.module == "campaigns":
                    pile.extend(alias.name for alias in noeud.names)
                elif noeud.module.startswith("campaigns."):
                    pile.append(noeud.module.split(".")[1])
            elif isinstance(noeud, ast.Import):
                pile.extend(a.name.split(".")[1] for a in noeud.names if a.name.startswith("campaigns."))
    return sorted(vus)


def empreinte_outil(racine: Path, instrument: str) -> str | None:
    """L'outil : fichiers du moteur, catalogues contractuels, et modules de l'instrument."""
    entree = INSTRUMENTS.get(instrument)
    if entree is None or not (racine / "campaigns" / f"{entree}.py").is_file():
        return None
    parts = [(f"engine/{p.name}", p.read_bytes()) for p in sorted((racine / "engine").glob("*.py"))]
    for rel in (
        "contracts/tiles_v1_0_rc1.json",
        "contracts/tiles_v1_0_candidat.json",
        "contracts/fin_alternative_v1.json",
        "docs/lecteurs_v1/amazonia_intentions_reponses_2026-12-29_1106.md",
    ):
        cp = racine / rel
        if cp.is_file():
            parts.append((rel, cp.read_bytes()))
    for module in modules_de_mesure(racine, entree):
        parts.append((f"campaigns/{module}.py", (racine / "campaigns" / f"{module}.py").read_bytes()))
    return _condense(parts)


def empreintes(racine: Path, instrument: str) -> dict[str, str | None]:
    return {
        "jeu": empreinte_jeu(racine),
        "bots": empreinte_bots(racine),
        "outil": empreinte_outil(racine, instrument),
    }


# ---------------------------------------------------------------- mesures principales

Mesure = dict[str, Any]


def _est(d: Any) -> tuple[float, list[float] | None] | None:
    """Lit une estimation {valeur|ecart|moyenne|mean, ic95} ; None si ce n'en est pas une."""
    if not isinstance(d, dict):
        return None
    for cle in ("valeur", "ecart", "moyenne", "mean"):
        v = d.get(cle)
        if isinstance(v, (int, float)) and not isinstance(v, bool):
            ic = d.get("ic95")
            if ic is None and d.get("ci95_low") is not None and d.get("ci95_high") is not None:
                ic = [d["ci95_low"], d["ci95_high"]]
            return float(v), _ic(ic)
    return None


def _ic(ic: Any) -> list[float] | None:
    if isinstance(ic, (list, tuple)) and len(ic) == 2 and all(isinstance(x, (int, float)) for x in ic):
        return [float(ic[0]), float(ic[1])]
    return None


def _mesure(
    libelle: str,
    est: tuple[float, list[float] | None] | None,
    unite: str,
    nature: str,
    *,
    chemin: str,
    bots: Iterable[Any] = (),
    mots: Iterable[Any] = (),
    taille: dict[str, Any] | None = None,
    verdict: str | None = None,
    extra: dict[str, Any] | None = None,
) -> Mesure | None:
    if est is None:
        return None
    return {
        "libelle": " ".join(libelle.split()),
        "valeur": est[0],
        "ic95": est[1],
        "unite": unite,
        "nature": nature,
        "chemin": chemin,
        "bots": [b for b in bots if b],
        "mots": [str(m) for m in mots if m],
        "taille": {k: v for k, v in (taille or {}).items() if v is not None},
        "verdict_instrument": verdict,
        "extra": {k: v for k, v in (extra or {}).items() if v is not None},
    }


def _bots_d_une_cellule(texte: Any) -> list[str]:
    return [b.strip() for b in str(texte or "").split("->") if b.strip()]


_NOMS_TUILES: dict[str, str] = {}


def noms_des_tuiles(racine: Path = RACINE) -> dict[str, str]:
    """Identifiant -> nom de chaque tuile, lu dans le catalogue canonique."""
    if not _NOMS_TUILES:
        chemin = racine / "contracts" / "tiles_v1_0_rc1.json"
        if chemin.is_file():

            def visiter(o: Any) -> None:
                if isinstance(o, dict):
                    if isinstance(o.get("tile_id"), str) and isinstance(o.get("name"), str):
                        _NOMS_TUILES[o["tile_id"]] = o["name"]
                    for v in o.values():
                        visiter(v)
                elif isinstance(o, list):
                    for v in o:
                        visiter(v)

            visiter(json.loads(chemin.read_text(encoding="utf-8")))
    return _NOMS_TUILES


def _tuile(ident: str) -> str:
    nom = noms_des_tuiles().get(ident)
    return f"{ident} {nom}" if nom else ident


def _jeu_modifie(bras: Any) -> dict[str, Any]:
    """Options de jeu d'un bras de comparaison, sans les mentions « par défaut »."""
    if not isinstance(bras, dict):
        return {}
    return {k: v for k, v in bras.items() if k not in ("jeu", "bot")}


def _decrire_comparaison(ref: dict[str, Any], var: dict[str, Any]) -> str:
    jeu_ref, jeu_var = _jeu_modifie(ref), _jeu_modifie(var)
    eteintes = jeu_ref.get("neutralized_tiles")
    if eteintes and not jeu_var and len(jeu_ref) == 1 and ref.get("bot") == var.get("bot"):
        return "Pouvoir de la tuile " + ", ".join(_tuile(t) for t in eteintes)
    morceaux = []
    if jeu_var or jeu_ref:
        a = json.dumps(jeu_var, ensure_ascii=False) if jeu_var else "jeu par défaut"
        b = json.dumps(jeu_ref, ensure_ascii=False) if jeu_ref else "jeu par défaut"
        morceaux.append(f"{a} moins {b}")
    if ref.get("bot") != var.get("bot"):
        morceaux.append(f"{var.get('bot')} moins {ref.get('bot')}")
    return " ; ".join(morceaux) or "variante moins référence"


def _mots_d_un_jeu(*jeux: dict[str, Any]) -> list[str]:
    mots: list[str] = []
    for jeu in jeux:
        for cle, valeur in jeu.items():
            mots += [cle, MOTS_DES_OPTIONS.get(cle, "")]
            if cle == "neutralized_tiles" and isinstance(valeur, list):
                mots += [_tuile(str(t)) for t in valeur]
    return mots


def _de_comparaison(r: dict[str, Any]) -> Iterator[Mesure | None]:
    ref, var = r.get("reference") or {}, r.get("variante") or {}
    quoi = _decrire_comparaison(ref, var)
    question = str(r.get("question") or "").strip()
    libelle = f"{question} — {quoi}" if question and question != quoi else quoi
    mots = _mots_d_un_jeu(_jeu_modifie(ref), _jeu_modifie(var))
    tables = r.get("tables") or {}
    if tables:
        # Une mesure restreinte à certaines tables n'est pas la même mesure : son libellé le dit
        avec = [_tuile(str(t)) for t in tables.get("avec") or []]
        sans = [_tuile(str(t)) for t in tables.get("sans") or []]
        morceaux = [f"{mot} {', '.join(ids)}" for mot, ids in (("avec", avec), ("sans", sans)) if ids]
        libelle += f" (tables {' ; '.join(morceaux)})"
        mots += avec + sans
    for i, c in enumerate(r.get("cellules") or []):
        objectif = c.get("objectif")
        suffixe = "" if objectif in (None, "EQUILIBRE") else f" (objectif {objectif})"
        score = c.get("score_officiel_arbres") or {}
        yield _mesure(
            libelle + suffixe,
            _est(score),
            "arbres",
            "ecart",
            chemin=f"cellules/{i}/score_officiel_arbres",
            bots=_bots_d_une_cellule(c.get("bot")),
            mots=mots,
            taille={"paires": c.get("n_paires")},
            verdict=c.get("verdict"),
            extra={
                "reference": score.get("reference"),
                "tuile_batie_pct": c.get("tuiles_suivies_baties_pct"),
                "fins_par_voie_pct": c.get("fins_par_voie_pct"),
            },
        )


def _d_examen(r: dict[str, Any]) -> Iterator[Mesure | None]:
    for i, ligne in enumerate(r.get("lignes") or []):
        yield _mesure(
            f"Pouvoir de la tuile {ligne.get('tuile')} {ligne.get('nom')}",
            _est(ligne.get("valeur_arbres")),
            "arbres",
            "ecart",
            chemin=f"lignes/{i}/valeur_arbres",
            bots=[ligne.get("bot")],
            mots=[ligne.get("tuile"), ligne.get("nom"), ligne.get("famille"), "pouvoir éteint"],
            taille={"paires": ligne.get("n_paires")},
            verdict=ligne.get("diagnostic") or ligne.get("verdict"),
            extra={"batie_pct": ligne.get("batie_pct")},
        )


def _d_usages(r: dict[str, Any]) -> Iterator[Mesure | None]:
    bot, prive = r.get("bot"), r.get("peuple_prive")
    qui = f" ({prive} seuls privés)" if prive else ""
    blocs = (r.get("plan") or {}).get("blocs")
    mots_jeu = _mots_d_un_jeu(_jeu_modifie(r.get("jeu")))
    for nom, usage in (r.get("par_usage") or {}).items():
        libelle = f"Perte de la table privée d'un usage : {usage.get('libelle', nom)}{qui}"
        verdict = "ETABLI" if usage.get("etabli") else "NON_ETABLI"
        commun = {"bots": [bot], "mots": [nom, "usage des pions", *mots_jeu], "taille": {"blocs": blocs}}
        yield _mesure(
            libelle,
            _est(usage.get("perte_arbres")),
            "arbres",
            "ecart",
            chemin=f"par_usage/{nom}/perte_arbres",
            verdict=verdict,
            extra={"tuiles_baties": usage.get("tuiles_baties")},
            **commun,
        )
        if usage.get("perte_avec_ce_peuple_arbres") is not None:
            peuple = usage.get("peuple_concerne")
            yield _mesure(
                f"{libelle}, sur les seules tables où siègent les {peuple}",
                _est(usage["perte_avec_ce_peuple_arbres"]),
                "arbres",
                "ecart",
                chemin=f"par_usage/{nom}/perte_avec_ce_peuple_arbres",
                **commun,
            )


def _d_apport(r: dict[str, Any]) -> Iterator[Mesure | None]:
    fort, neutre = r.get("fort"), r.get("neutre")
    blocs = (r.get("plan") or {}).get("blocs")
    mots_jeu = _mots_d_un_jeu(_jeu_modifie(r.get("jeu")))
    yield _mesure(
        f"Équipe toute {fort} moins équipe toute {neutre}",
        _est(r.get("gain_total_arbres")),
        "arbres",
        "ecart",
        chemin="gain_total_arbres",
        bots=[fort, neutre],
        mots=["apport", *mots_jeu],
        taille={"blocs": blocs},
    )
    for peuple, p in (r.get("peuples") or {}).items():
        yield _mesure(
            f"Apport du jeu des {peuple} (siège tenu par {fort} au lieu de {neutre})",
            _est(p.get("apport_arbres")),
            "arbres",
            "ecart",
            chemin=f"peuples/{peuple}/apport_arbres",
            bots=[fort, neutre],
            mots=["apport", "poids du Peuple", peuple, *mots_jeu],
            taille={"blocs": p.get("blocs")},
            extra={"poids_relatif": p.get("poids_relatif")},
        )


def _de_chance(r: dict[str, Any]) -> Iterator[Mesure | None]:
    tables = (r.get("plan") or {}).get("tables")
    mots_jeu = _mots_d_un_jeu(_jeu_modifie(r.get("jeu")))
    niveaux = r.get("niveaux") or {}
    for bot, n in niveaux.items():
        commun = {"bots": [bot], "taille": {"tables": tables}}
        yield _mesure(
            "Chance à table fixée : écart-type du score d'une partie à l'autre",
            _est(n.get("chance_a_table_fixee_pct")),
            "points de forêt",
            "niveau",
            chemin=f"niveaux/{bot}/chance_a_table_fixee_pct",
            mots=["chance", "hasard", *mots_jeu],
            **commun,
        )
        presence = (n.get("entre_tables") or {}).get("presence_d_un_peuple_pct") or {}
        for peuple, p in presence.items():
            yield _mesure(
                f"Score des tables où siègent les {peuple}, moins les autres tables",
                _est(p),
                "points de forêt",
                "ecart",
                chemin=f"niveaux/{bot}/entre_tables/presence_d_un_peuple_pct/{peuple}",
                mots=["présence d'un Peuple", "poids du Peuple", peuple, *mots_jeu],
                **commun,
            )
    for paire, e in (r.get("entre_niveaux") or {}).items():
        faible, _, fort = paire.partition(">")
        yield _mesure(
            f"{fort} moins {faible}",
            _est(e.get("ecart_arbres")),
            "arbres",
            "ecart",
            chemin=f"entre_niveaux/{paire}/ecart_arbres",
            bots=[fort, faible],
            mots=["niveau des joueurs", *mots_jeu],
            taille={"tables": tables},
        )
    if len(niveaux) > 1:
        yield _mesure(
            "Part de la chance dans la variance du score, sur l'échelle " + " < ".join(niveaux),
            _est(r.get("part_de_chance_sur_l_echelle_pct")),
            "%",
            "niveau",
            chemin="part_de_chance_sur_l_echelle_pct",
            bots=list(niveaux),
            mots=["chance", "hasard", *mots_jeu],
            taille={"tables": tables},
        )


def _de_synergies(r: dict[str, Any]) -> Iterator[Mesure | None]:
    bot = r.get("bot")
    mots_jeu = _mots_d_un_jeu(_jeu_modifie(r.get("jeu")))
    for i, c in enumerate(r.get("confirmations") or []):
        a, b = (list(c.get("tuiles") or []) + ["?", "?"])[:2]
        yield _mesure(
            f"Interaction {_tuile(a)} × {_tuile(b)} : les deux pouvoirs ensemble, moins chacun seul",
            _est(c.get("interaction_arbres")),
            "arbres",
            "ecart",
            chemin=f"confirmations/{i}/interaction_arbres",
            bots=[bot],
            mots=["synergie", "redondance", _tuile(a), _tuile(b), *mots_jeu],
            taille={"blocs": c.get("blocs")},
            verdict=c.get("verdict"),
        )
    depistage = r.get("depistage") or {}
    for cle, e in (depistage.get("ensemble") or {}).items():
        yield _mesure(
            "Tous les pouvoirs d'une table : " + cle.replace("_arbres", "").replace("_", " "),
            _est(e),
            "arbres",
            "ecart",
            chemin=f"depistage/ensemble/{cle}",
            bots=[bot],
            mots=["synergie", "pouvoirs", *mots_jeu],
            taille={"blocs": depistage.get("blocs")},
        )


_COMPTES_DES_CAUSES = (
    ("debout", "arbres debout"),
    ("repousses", "arbres repoussés au Décompte"),
    ("restes_souches", "arbres restés souches"),
    ("retires_percee", "arbres retirés par une Percée"),
    ("retires_coupe_rase", "arbres retirés par une Coupe rase"),
    ("cr_coeur", "bois retiré par la Coupe rase au cœur"),
)


def _de_causes(r: dict[str, Any]) -> Iterator[Mesure | None]:
    parties = (r.get("plan") or {}).get("parties_par_bras")
    variante = _jeu_modifie(r.get("variante"))
    mots_jeu = _mots_d_un_jeu(_jeu_modifie(r.get("jeu")), variante)
    for bras, comptes in (r.get("bras") or {}).items():
        bot, _, quel_jeu = bras.partition(" / ")
        if quel_jeu == "variante":
            ou = f", avec {json.dumps(variante, ensure_ascii=False)}"
        else:
            ou = f", {quel_jeu}" if quel_jeu else ""
        for cle, quoi in _COMPTES_DES_CAUSES:
            yield _mesure(
                f"Sur 100 arbres au départ : {quoi}{ou}",
                _est(comptes.get(cle)),
                "arbres sur 100",
                "niveau",
                chemin=f"bras/{bras}/{cle}",
                bots=[bot],
                mots=[
                    "cause des défaites",
                    "pertes",
                    *(("cœur",) if cle == "cr_coeur" else ()),
                    *(mots_jeu if quel_jeu != "jeu de base" else []),
                ],
                taille={"parties": parties},
            )


def _d_enjeux(r: dict[str, Any]) -> Iterator[Mesure | None]:
    bot = r.get("bot")
    commun = {"bots": [bot], "taille": {"blocs": (r.get("plan") or {}).get("blocs")}}
    mots = ["enjeu des décisions", "au hasard", *_mots_d_un_jeu(_jeu_modifie(r.get("jeu")))]
    for nom, t in (r.get("par_type") or {}).items():
        yield _mesure(
            f"Perte si cette décision est jouée au hasard : {t.get('libelle', nom)}",
            _est(t.get("perte_arbres")),
            "arbres",
            "ecart",
            chemin=f"par_type/{nom}/perte_arbres",
            mots=[*mots, nom],
            **commun,
        )
    for tour, t in (r.get("par_tour") or {}).items():
        yield _mesure(
            f"Perte si tout le Tour {tour} est joué au hasard",
            _est(t.get("perte_arbres")),
            "arbres",
            "ecart",
            chemin=f"par_tour/{tour}/perte_arbres",
            mots=[*mots, f"tour {tour}"],
            **commun,
        )
    yield _mesure(
        "Perte si toute la partie est jouée au hasard",
        _est((r.get("tout_au_hasard") or {}).get("perte_arbres")),
        "arbres",
        "ecart",
        chemin="tout_au_hasard/perte_arbres",
        mots=mots,
        **commun,
    )


def _d_epreuve(r: dict[str, Any]) -> Iterator[Mesure | None]:
    for bot, b in (r.get("bots") or {}).items():
        yield _mesure(
            "Regret de la première pose : ce que la meilleure pose aurait rapporté de plus (plancher)",
            _est(b.get("regret_arbres")),
            "arbres",
            "niveau",
            chemin=f"bots/{bot}/regret_arbres",
            bots=[bot],
            mots=["épreuve", "première pose", "regret", f"suite jouée par {r.get('suite_jouee_par')}"],
            taille={"cas": b.get("n_cas")},
        )


def _de_banc(r: dict[str, Any]) -> Iterator[Mesure | None]:
    for bot, e in (r.get("echelle") or {}).items():
        yield _mesure(
            "Score au banc commun",
            _est(e.get("score_arbres")),
            "arbres",
            "niveau",
            chemin=f"echelle/{bot}/score_arbres",
            bots=[bot],
            mots=["banc commun", "échelle des bots", "niveau des joueurs"],
            taille={"parties": e.get("parties")},
            extra={
                "tuiles_baties_par_partie": e.get("tuiles_baties_par_partie"),
                "fins_anticipees_pct": e.get("fins_anticipees_pct"),
            },
        )


def _de_campagne(r: dict[str, Any]) -> Iterator[Mesure | None]:
    """Mesures principales du fichier de campagne. Unité : points de forêt (score en % des arbres)."""
    for nom, c in (r.get("paired_contrasts") or {}).items():
        yield _mesure(
            f"Sonde {nom} : {c.get('variant')} moins {c.get('reference')}, score officiel",
            _est(c.get("official_score_pt")),
            "points de forêt",
            "ecart",
            chemin=f"paired_contrasts/{nom}/official_score_pt",
            mots=["campagne", "sonde", nom],
            taille={"paires": c.get("n_pairs")},
        )
    anciens = (r.get("sondes_arbitrage_p1_p6") or {}).get("ecarts_apparies") or {}
    for sonde, ecarts in anciens.items():
        for nom, e in (ecarts or {}).items():
            if not isinstance(e, dict) or e.get("delta_pt") is None:
                continue
            bras, _, reference = nom.partition("__moins__")
            yield _mesure(
                f"Sonde {sonde} : {bras} moins {reference}, score au Tour 7",
                (float(e["delta_pt"]), _ic(e.get("ci95_pt"))),
                "points de forêt",
                "ecart",
                chemin=f"sondes_arbitrage_p1_p6/ecarts_apparies/{sonde}/{nom}/delta_pt",
                mots=["campagne", "sonde", sonde, bras, reference],
                taille={"paires": e.get("n_pairs")},
            )
    for tuile, p in (r.get("portraits_30_tuiles") or {}).items():
        for prefixe, bot, n_cle in (("", "B3_ATTENTIF", "n_paired"), ("b4_", "B4_EXPERT", "b4_n_paired")):
            valeur = p.get(f"{prefixe}delta_text_vs_neutral_pt")
            if valeur is None:
                continue
            yield _mesure(
                f"Pouvoir de la tuile {_tuile(tuile)} : tuile normale moins pouvoir éteint, score au Tour 7, difficulté NORMAL",
                (float(valeur), _ic(p.get(f"{prefixe}delta_text_vs_neutral_ci95"))),
                "points de forêt",
                "ecart",
                chemin=f"portraits_30_tuiles/{tuile}/{prefixe}delta_text_vs_neutral_pt",
                bots=[bot],
                mots=["campagne", "portrait", "pouvoir éteint", _tuile(tuile), p.get("famille")],
                taille={"paires": p.get(n_cle)},
                verdict=p.get(f"{prefixe}measure_status"),
                extra={"batie_pct": p.get(f"{prefixe}built_rate_pct"), "q_fdr": p.get("delta_text_q_fdr") if not prefixe else None},
            )
    for nom, f in (r.get("matrices_15_frontieres_2x2") or {}).items():
        valeur = f.get("synergy_2x2_pt")
        if valeur is None:
            continue
        a, b = (list(f.get("tiles") or []) + ["?", "?"])[:2]
        yield _mesure(
            f"Interaction {_tuile(a)} × {_tuile(b)} (frontière) : les deux ensemble, moins chacune seule, score au Tour 7, difficulté NORMAL",
            (float(valeur), _ic(f.get("synergy_2x2_ci95"))),
            "points de forêt",
            "ecart",
            chemin=f"matrices_15_frontieres_2x2/{nom}/synergy_2x2_pt",
            bots=["B3_ATTENTIF"],
            mots=["campagne", "frontière", "synergie", _tuile(a), _tuile(b), *(f.get("peuples") or [])],
            taille={"paires": f.get("n_paired")},
        )
    for i, pas in enumerate((r.get("echelle_ecarts_apparies") or {}).get("steps") or []):
        valeur = pas.get("delta_arbres")
        if valeur is None:
            continue
        yield _mesure(
            f"{pas.get('to')} moins {pas.get('from')}, score au Tour 7",
            (float(valeur), _ic(pas.get("ci95_arbres"))),
            "arbres",
            "ecart",
            chemin=f"echelle_ecarts_apparies/steps/{i}/delta_arbres",
            bots=[pas.get("to"), pas.get("from")],
            mots=["campagne", "échelle des bots", "niveau des joueurs"],
            taille={"paires": pas.get("n_pairs")},
        )


def instrument_d_un_resultat(r: dict[str, Any]) -> str | None:
    """Reconnaît l'instrument qui a produit un fichier de résultats."""
    schema = r.get("schema")
    if isinstance(r.get("portraits_30_tuiles"), dict) or isinstance(r.get("paired_contrasts"), dict):
        return "campagne"
    if not isinstance(schema, str):
        return None
    famille = schema.rsplit("-v", 1)[0]
    if famille == "labo":
        return "examen" if "lignes" in r else "comparer"
    return {
        "epreuve-pose": "epreuve",
        "banc-commun": "banc",
        "pre-tir": "pretir",
    }.get(famille, famille if famille in INSTRUMENTS else None)


def _de_banc_d3a(r: dict[str, Any]) -> Iterator[Mesure | None]:
    for i, c in enumerate(r.get("cellules") or []):
        val = c.get("delta_arbres_vs_ref")
        if not isinstance(val, (int, float)):
            continue
        piste = c.get("profil_piste")
        maint = c.get("parade_maintien")
        couche = c.get("parade_couche")
        yield _mesure(
            f"Volet 3A (piste={piste}, maintien={maint}, couche={couche}) moins réf.",
            (float(val), _ic(c.get("ic95_delta_vs_ref"))),
            "arbres",
            "ecart",
            chemin=f"cellules/{i}/delta_arbres_vs_ref",
            bots=[c.get("bot")],
            mots=[
                "Volet 3A",
                str(piste),
                str(couche),
                MOTS_DES_OPTIONS["parade_maintien"],
                MOTS_DES_OPTIONS["parade_couche"],
                MOTS_DES_OPTIONS["profil_piste"],
            ],
            taille={"paires": c.get("n_paires")},
            extra={
                "pct_foret": c.get("pct_foret"),
                "arbres_moy": c.get("arbres_moy"),
            },
        )


def _de_banc_d3b(r: dict[str, Any]) -> Iterator[Mesure | None]:
    for i, c in enumerate(r.get("cellules") or []):
        val = c.get("delta_arbres_vs_ref")
        if not isinstance(val, (int, float)):
            continue
        preset = c.get("preset")
        opts = c.get("options") or {}
        mots = ["Volet 3B", str(preset)]
        for k, enabled in opts.items():
            if enabled and k in MOTS_DES_OPTIONS:
                mots.append(MOTS_DES_OPTIONS[k])
        yield _mesure(
            f"Volet 3B (preset={preset}) moins réf. socle",
            (float(val), _ic(c.get("ic95_delta_vs_ref"))),
            "arbres",
            "ecart",
            chemin=f"cellules/{i}/delta_arbres_vs_ref",
            bots=[c.get("bot")],
            mots=mots,
            taille={"paires": c.get("n_paires")},
            extra={
                "pct_foret": c.get("pct_foret"),
                "arbres_moy": c.get("arbres_moy"),
                "parade_reculs_par_partie": c.get("parade_reculs_par_partie"),
            },
        )


def _d_etalonnage_presages(r: dict[str, Any]) -> Iterator[Mesure | None]:
    verif = r.get("verification_active") or {}
    for prof, vp in verif.items():
        for plan in ("naturel_394", "force_1158"):
            s = vp.get(plan) or {}
            if not s.get("n"):
                continue
            yield _mesure(
                f"Étalonnage Présages ({prof}, {plan}) — T5-T6",
                (float(s["t5_t6_pct"]), None),
                "%",
                "niveau",
                chemin=f"verification_active/{prof}/{plan}/t5_t6_pct",
                bots=[prof],
                mots=["Présages", "étalonnage", "Marche 1", plan, "TOU-3", "LR-O1"],
                taille={"parties": s["n"]},
                extra={
                    "t1_t4_pct": s.get("t1_t4_pct"),
                    "t7_pct": s.get("t7_pct"),
                    "presage_pct": s.get("presage_pct"),
                    "dnr": s.get("decisions_non_retrouvees"),
                },
            )


def _de_sonde_3_bras(r: dict[str, Any]) -> Iterator[Mesure | None]:
    ecarts = r.get("ecarts_ponderes") or {}
    tile_id = r.get("tile_id")
    bot = r.get("bot")
    nid_mode = r.get("nid_mode")
    n_starts = r.get("n_starts")
    mots = ["sonde-3-bras", str(tile_id), str(nid_mode), "ablation", "5.3A"]
    for cle, libelle in (
        ("active_moins_muette_connue", f"Sonde 3 bras {tile_id} ({nid_mode}) : active - muette connue"),
        ("active_moins_muette_a_l_insu", f"Sonde 3 bras {tile_id} ({nid_mode}) : active - muette à l'insu"),
    ):
        val = ecarts.get(cle)
        if isinstance(val, (int, float)):
            yield _mesure(
                libelle,
                (float(val), None),
                "arbres",
                "ecart",
                chemin=f"ecarts_ponderes/{cle}",
                bots=[bot],
                mots=mots,
                taille={"departs": n_starts},
            )


def _de_marche2_candidat(r: dict[str, Any]) -> Iterator[Mesure | None]:
    volet = str(r.get("volet") or "")
    syn = r.get("synthese") or {}
    prm = r.get("parametres") or {}
    mots_base = ["marche2-candidat", "Marche 2", volet, "v1_0_candidat"]
    if prm.get("reglage"):
        mots_base.extend(["Marche 3", str(prm["reglage"])])
    if prm.get("sans_arret_presage"):
        mots_base.append("7T_pleins")
    dnr = r.get("decisions_non_retrouvees_total")
    for cle, c in sorted((syn.get("cellules") or {}).items()):
        val = c.get("score_pct_moy")
        if isinstance(val, (int, float)):
            yield _mesure(
                f"Marche 2 ({c.get('difficulty')}, {c.get('plan')}) : score moyen pondéré",
                (float(val), None),
                "%",
                "niveau",
                chemin=f"synthese/cellules/{cle}/score_pct_moy",
                bots=[c.get("profil")],
                mots=[*mots_base, str(c.get("difficulty")), str(c.get("plan"))],
                taille={"parties": c.get("n")},
                extra={
                    "t1_t4_pct": c.get("t1_t4_pct"),
                    "t5_t6_pct": c.get("t5_t6_pct"),
                    "t7_pct": c.get("t7_pct"),
                    "dnr": dnr,
                },
            )
    for cle, t in sorted((syn.get("par_tuile") or {}).items()):
        val = t.get("v_moy_arbres")
        if isinstance(val, (int, float)):
            yield _mesure(
                f"Marche 2 P1 {t.get('tile_id')} : V = active - muette connue",
                (float(val), None),
                "arbres",
                "ecart",
                chemin=f"synthese/par_tuile/{cle}/v_moy_arbres",
                bots=[t.get("profil")],
                mots=[*mots_base, "P1", str(t.get("tile_id"))],
                taille={"trios": t.get("n_trios")},
                extra={"f_moy_arbres": t.get("f_moy_arbres"), "r_moy_arbres": t.get("r_moy_arbres"), "dnr": dnr},
            )
    for prof, ps in sorted((syn.get("par_profil") or {}).items()):
        val = ps.get("impact_arbres_moy")
        if isinstance(val, (int, float)):
            yield _mesure(
                f"Marche 2 P2 ({prof}) : impact moyen en arbres",
                (float(val), None),
                "arbres",
                "niveau",
                chemin=f"synthese/par_profil/{prof}/impact_arbres_moy",
                bots=[prof],
                mots=[*mots_base, "P2"],
                taille={"rejeux": ps.get("n_rejeux")},
                extra={"n_b1_top": ps.get("n_b1_top"), "k_avenirs": syn.get("k_avenirs"), "dnr": dnr},
            )
    for cle, c in sorted((syn.get("contrastes") or {}).items()):
        val = c.get("delta_ratio_moy")
        if isinstance(val, (int, float)):
            yield _mesure(
                f"Marche 2 P3 ({cle}) : écart moyen de ratio",
                (float(val), None),
                "ratio",
                "ecart",
                chemin=f"synthese/contrastes/{cle}/delta_ratio_moy",
                bots=[cle.split(":", 1)[-1]],
                mots=[*mots_base, "P3", cle.split(":", 1)[0]],
                taille={"paires": c.get("n")},
                extra={"dnr": dnr},
            )


_EXTRACTEURS: dict[str, Callable[[dict[str, Any]], Iterator[Mesure | None]]] = {
    "comparer": _de_comparaison,
    "examen": _d_examen,
    "usages": _d_usages,
    "apport": _d_apport,
    "chance": _de_chance,
    "synergies": _de_synergies,
    "causes": _de_causes,
    "enjeux": _d_enjeux,
    "epreuve": _d_epreuve,
    "banc": _de_banc,
    "banc-d3a": _de_banc_d3a,
    "banc-d3b": _de_banc_d3b,
    "etalonnage-presages": _d_etalonnage_presages,
    "marche2-candidat": _de_marche2_candidat,
    "sonde-3-bras": _de_sonde_3_bras,
    "campagne": _de_campagne,
}


def resultats_imbriques(o: Any, chemin: str = "") -> Iterator[tuple[str, str, dict[str, Any]]]:
    """Parcourt un fichier et rend (chemin, instrument, résultat) pour chaque résultat reconnu."""
    if isinstance(o, dict):
        instrument = instrument_d_un_resultat(o)
        if instrument is not None and instrument != "pretir":
            yield chemin, instrument, o
            return
        for cle, valeur in o.items():
            yield from resultats_imbriques(valeur, f"{chemin}/{cle}" if chemin else str(cle))
    elif isinstance(o, list):
        for i, valeur in enumerate(o):
            yield from resultats_imbriques(valeur, f"{chemin}/{i}" if chemin else str(i))


def mesures_principales(resultat: dict[str, Any]) -> list[tuple[str, Mesure]]:
    """Mesures principales d'un fichier, chacune avec l'instrument qui l'a produite."""
    sorties: list[tuple[str, Mesure]] = []
    for chemin, instrument, sous_resultat in resultats_imbriques(resultat):
        try:
            mesures = [m for m in _EXTRACTEURS[instrument](sous_resultat) if m is not None]
        except (AttributeError, KeyError, TypeError, ValueError):
            mesures = []
        for m in mesures:
            if chemin:
                m["chemin"] = f"{chemin}/{m['chemin']}"
            m["question"] = str(sous_resultat.get("question") or "").strip()
            sorties.append((instrument, m))
    return sorties


# ------------------------------------------------------------------------------ fiches

_VERDICTS = {
    "EFFET_POSITIF": "établi",
    "EFFET_NEGATIF": "établi",
    "ETABLI": "établi",
    "POUVOIR_UTILE": "établi",
    "POUVOIR_NUISIBLE": "établi",
    "SYNERGIE": "établi",
    "REDONDANCE": "établi",
    "NEGLIGEABLE": "négligeable",
    "SANS_EFFET_NET": "négligeable",
    "IDENTIQUE": "identique",
    "NON_MESURABLE": "non mesurable",
    "NON_JOUEE": "non mesurable",
    "JAMAIS_BATIE": "non mesurable",
    "RAREMENT_BATIE": "non mesurable",
}


def verdict_d_une_mesure(m: Mesure) -> str:
    """Verdict en mots courants. « Non établi » ne veut pas dire « sans effet »."""
    if m["nature"] == "niveau":
        return "descriptif"
    connu = _VERDICTS.get(str(m.get("verdict_instrument") or ""))
    if connu is not None:
        return connu
    ic = m.get("ic95")
    if ic is None:
        return "sans marge"
    return "établi" if ic[0] > 0 or ic[1] < 0 else "non établi"


def _tracabilite(r: dict[str, Any]) -> dict[str, Any]:
    t = r.get("tracabilite") or r.get("traceability") or {}
    return t if isinstance(t, dict) else {}


def construire_fiches(
    resultat: dict[str, Any],
    *,
    source: str,
    date: str,
    commande: list[str] | None,
    versions: Callable[[str], dict[str, Any]],
) -> list[dict[str, Any]]:
    """Fiches d'un fichier de résultats. `versions(instrument)` rend commit, python et empreintes."""
    trace = _tracabilite(resultat)
    graine = trace.get("graine", (resultat.get("sampling") or {}).get("seed"))
    texte_commande = "labo.py " + " ".join(commande) if commande else None
    principales = mesures_principales(resultat)
    fiches: list[dict[str, Any]] = []
    for instrument, m in principales:
        fiches.append(
            {
                "schema": SCHEMA_FICHE,
                "id": f"{source}/{len(fiches) + 1:03d}",
                "date": date,
                "instrument": instrument,
                "question": m["question"],
                "libelle": m["libelle"],
                "bots": m["bots"],
                "resultat": {"valeur": m["valeur"], "ic95": m["ic95"], "unite": m["unite"], "nature": m["nature"]},
                "verdict": verdict_d_une_mesure(m),
                "verdict_instrument": m["verdict_instrument"],
                "taille": m["taille"],
                "extra": m["extra"],
                "mots": m["mots"],
                "graine": graine,
                "commande": texte_commande,
                "source": {"nom": source, "fichier": f"resultats/{source}.json", "chemin": m["chemin"]},
                "version": versions(instrument),
            }
        )
    if not fiches:
        instrument = instrument_d_un_resultat(resultat) or (commande[0] if commande else "inconnu")
        fiches.append(
            {
                "schema": SCHEMA_FICHE,
                "id": f"{source}/001",
                "date": date,
                "instrument": instrument,
                "question": str(resultat.get("question") or "").strip(),
                "libelle": "Résultat versé sans mesure extraite : lire le fichier complet",
                "bots": [],
                "resultat": None,
                "verdict": "détail non extrait",
                "verdict_instrument": None,
                "taille": {"parties": trace.get("parties")} if trace.get("parties") else {},
                "extra": {},
                "mots": [instrument],
                "graine": graine,
                "commande": texte_commande,
                "source": {"nom": source, "fichier": f"resultats/{source}.json", "chemin": ""},
                "version": versions(instrument),
            }
        )
    return fiches


def ecrire_fiches(fiches: list[dict[str, Any]]) -> str:
    """Une fiche par ligne, dans l'ordre : le fichier d'une source n'est jamais réécrit."""
    return "".join(json.dumps(f, ensure_ascii=False, separators=(",", ":")) + "\n" for f in fiches)


def lire_fiches(texte: str) -> list[dict[str, Any]]:
    return [json.loads(ligne) for ligne in texte.splitlines() if ligne.strip()]


# ------------------------------------------------------------------------------- états


def charger_equivalences(racine: Path) -> dict[str, tuple[str, str]]:
    """Empreinte d'outil d'avant -> (empreinte d'après, jour de la déclaration). Vide si rien n'est déclaré."""
    chemin = racine / EQUIVALENCES
    if not chemin.is_file():
        return {}
    suites: dict[str, tuple[str, str]] = {}
    for entree in json.loads(chemin.read_text(encoding="utf-8")).get("equivalences", []):
        for avant, apres in entree["outils"].items():
            if avant != apres:
                suites[avant] = (apres, entree["date"])
    return suites


class Reference:
    """Empreintes auxquelles on compare les fiches : celles d'un arbre de fichiers."""

    def __init__(self, racine: Path, nom: str) -> None:
        self.racine = racine
        self.nom = nom
        self.jeu = empreinte_jeu(racine)
        self.bots = empreinte_bots(racine)
        self._outils: dict[str, str | None] = {}
        self.equivalences = charger_equivalences(racine)

    def equivalence(self, outil: str | None, instrument: str) -> str | None:
        """Jour de la dernière déclaration qui relie cette empreinte à l'outil de la référence, ou None."""
        cible = self.outil(instrument)
        jour: str | None = None
        vues: set[str] = set()
        while outil and outil != cible and outil in self.equivalences and outil not in vues:
            vues.add(outil)
            outil, jour = self.equivalences[outil]
        return jour if outil and outil == cible else None

    def meme_outil(self, outil: str | None, instrument: str) -> bool:
        cible = self.outil(instrument)
        if not outil or not cible:
            return False
        return outil == cible or self.equivalence(outil, instrument) is not None

    def outil(self, instrument: str) -> str | None:
        if instrument not in self._outils:
            self._outils[instrument] = empreinte_outil(self.racine, instrument)
        return self._outils[instrument]


def _a_valeur_extraite(fiche: dict[str, Any]) -> bool:
    """Vrai uniquement si la fiche porte une mesure chiffrée extraite (jamais None)."""
    res = fiche.get("resultat")
    return isinstance(res, dict) and res.get("valeur") is not None


def etat(fiche: dict[str, Any], reference: Reference) -> str:
    """À jour : même jeu, mêmes bots, même outil, mesure extraite. À rejouer : même jeu seulement. Sinon historique."""
    version = fiche.get("version") or {}
    if not version.get("jeu") or version["jeu"] != reference.jeu:
        return "historique"
    if (
        not _a_valeur_extraite(fiche)
        or not version.get("bots")
        or version.get("bots") != reference.bots
        or not version.get("outil")
        or not reference.meme_outil(version.get("outil"), fiche["instrument"])
    ):
        return "à rejouer"
    return "à jour"


def raison(fiche: dict[str, Any], reference: Reference) -> str:
    """Pourquoi une fiche n'est pas à jour, en quelques mots."""
    version = fiche.get("version") or {}
    if not version.get("jeu"):
        return "version du jeu non identifiée"
    if version["jeu"] != reference.jeu:
        return "le jeu a changé"
    causes = []
    if not _a_valeur_extraite(fiche):
        causes.append("mesure non extraite")
    if not version.get("bots") or version.get("bots") != reference.bots:
        causes.append("bots modifiés")
    if not version.get("outil"):
        causes.append("empreinte d'outil absente")
    elif not reference.meme_outil(version.get("outil"), fiche["instrument"]):
        causes.append("outil modifié")
    return ", ".join(causes)


def deja_mesure(
    fiches: list[dict[str, Any]],
    commande: list[str],
    reference: Reference,
    *,
    normaliser: Callable[[list[str]], str | None] | None = None,
) -> list[dict[str, Any]]:
    """Fiches à jour produites par cette commande (même réglage, même si l'ordre des options diffère)."""
    texte = "labo.py " + " ".join(commande)
    cible = normaliser(commande) if normaliser is not None else None

    def meme_commande(fiche_cmd: Any) -> bool:
        if not isinstance(fiche_cmd, str):
            return False
        if fiche_cmd == texte:
            return True
        if cible is None or normaliser is None or not fiche_cmd.startswith("labo.py "):
            return False
        try:
            mots = shlex.split(fiche_cmd[len("labo.py ") :])
        except ValueError:
            return False
        return normaliser(mots) == cible

    return [f for f in fiches if etat(f, reference) == "à jour" and meme_commande(f.get("commande"))]


# ------------------------------------------------------------------------ consultation


def sans_accents(texte: str) -> str:
    plat = unicodedata.normalize("NFD", texte.lower())
    sans = "".join(c for c in plat if unicodedata.category(c) != "Mn")
    return sans.replace("’", "'").replace("œ", "oe").replace("æ", "ae")


def _index(fiche: dict[str, Any]) -> str:
    morceaux = [fiche["libelle"], fiche["instrument"], fiche["source"]["nom"], fiche.get("commande") or ""]
    morceaux.append(fiche.get("question") or "")
    morceaux += fiche.get("bots") or []
    mots = fiche.get("mots") or []
    if fiche.get("instrument") == "causes" and "cœur" not in fiche["libelle"]:
        mots = [m for m in mots if m != "cœur"]
    morceaux += mots
    return sans_accents(" ".join(str(m) for m in morceaux))


def chercher(fiches: list[dict[str, Any]], mots: list[str]) -> list[dict[str, Any]]:
    """Fiches dont le libellé, les mots, les bots ou la commande contiennent tous les mots demandés."""
    cles = [sans_accents(m) for m in mots if m.strip()]
    return [f for f in fiches if all(cle in _index(f) for cle in cles)]


_MOIS = ("janv.", "févr.", "mars", "avr.", "mai", "juin", "juil.", "août", "sept.", "oct.", "nov.", "déc.")


def date_courte(iso: str) -> str:
    try:
        annee, mois, jour = (int(x) for x in iso[:10].split("-"))
        return f"{jour} {_MOIS[mois - 1]} {annee}"
    except (ValueError, IndexError):
        return iso


def _nombre(x: float) -> str:
    return f"{x:+.2f}" if abs(x) < 100 else f"{x:+.1f}"


def resultat_en_clair(fiche: dict[str, Any]) -> str:
    r = fiche.get("resultat")
    if not r:
        return fiche["verdict"]
    signe = _nombre if r["nature"] == "ecart" else "{:.2f}".format
    valeur = signe(r["valeur"])
    marge = f" [{signe(r['ic95'][0])} ; {signe(r['ic95'][1])}]" if r.get("ic95") else ""
    return f"{valeur} {r['unite']}{marge}, {fiche['verdict']}"


def taille_en_clair(fiche: dict[str, Any]) -> str:
    return ", ".join(f"{v} {k}" for k, v in (fiche.get("taille") or {}).items())


def ligne_de_fiche(fiche: dict[str, Any], reference: Reference) -> str:
    """L'état d'abord, le chiffre ensuite."""
    bots = " · " + ", ".join(fiche["bots"]) if fiche.get("bots") else ""
    taille = taille_en_clair(fiche)
    return (
        f"[{etat_en_clair(fiche, reference)}] {fiche['libelle']}{bots} : {resultat_en_clair(fiche)}"
        f" · {taille + ' · ' if taille else ''}{date_courte(fiche['date'])} · {fiche['id']}"
    )


def etat_en_clair(fiche: dict[str, Any], reference: Reference) -> str:
    """L'état, et pour une mesure à rejouer ce qui a changé depuis : « à rejouer : outil modifié »."""
    nom = etat(fiche, reference)
    if nom == "à rejouer":
        return f"{nom} : {raison(fiche, reference)}"
    if nom == "à jour":
        jour = reference.equivalence((fiche.get("version") or {}).get("outil"), fiche["instrument"])
        if jour:
            return f"{nom}, par équivalence déclarée le {date_courte(jour)}"
    return nom


def _ordre(fiche: dict[str, Any], reference: Reference) -> tuple[int, int, str, int]:
    """À jour d'abord ; puis ce qui s'en écarte le moins (l'outil seul avant les bots), le plus récent, le plus gros."""
    taille = max([v for v in (fiche.get("taille") or {}).values() if isinstance(v, (int, float))] or [0])
    ecarts = 0 if etat(fiche, reference) == "à jour" else raison(fiche, reference).count(",") + 1
    return (
        ETATS.index(etat(fiche, reference)),
        ecarts,
        "".join(chr(255 - ord(c)) for c in fiche["date"]),
        -int(taille),
    )


def sans_repetitions(fiches: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Une mesure recopiée à l'identique dans un même calcul ne compte qu'une fois.

    Un pré-tir recopie par exemple le bras « jeu de base » de `causes` sous chacun de ses réglages.
    """
    vues: dict[tuple[str, ...], dict[str, Any]] = {}
    for fiche in fiches:
        cle = (
            str(fiche["source"]["nom"]),
            str(fiche["libelle"]),
            " ".join(fiche.get("bots") or ()),
            json.dumps(fiche.get("resultat"), sort_keys=True),
            json.dumps(fiche.get("taille"), sort_keys=True),
        )
        vues.setdefault(cle, fiche)
    return list(vues.values())


def rendre_consultation(
    fiches: list[dict[str, Any]], mots: list[str], reference: Reference, *, limite: int = 8
) -> str:
    """Réponse de `consulter` : dix lignes au plus, sauf demande contraire."""
    trouvees = sorted(sans_repetitions(chercher(fiches, mots)), key=lambda f: _ordre(f, reference))
    demande = " ".join(mots)
    if not trouvees:
        return (
            f"Aucune mesure au registre pour « {demande} » ({len(fiches)} fiches cherchées).\n"
            "Ce n'est pas une absence d'effet : la question n'a pas été mesurée, ou sous d'autres mots."
        )
    comptes = {e: sum(1 for f in trouvees if etat(f, reference) == e) for e in ETATS}
    resume = ", ".join(f"{n} {e}" for e, n in comptes.items() if n)
    lignes = [f"« {demande} » : {len(trouvees)} mesure(s) — {resume}. Référence : {reference.nom}."]
    lignes += [ligne_de_fiche(f, reference) for f in trouvees[:limite]]
    if len(trouvees) > limite:
        lignes.append(f"… {len(trouvees) - limite} autre(s) : ajoute un mot pour préciser, ou --tout.")
    return "\n".join(lignes)


def rendre_fiche(fiche: dict[str, Any], reference: Reference) -> str:
    """Une fiche en entier, avec la raison de son état et l'adresse du fichier complet."""
    e = etat(fiche, reference)
    version = fiche.get("version") or {}
    pourquoi = "" if e == "à jour" else f" ({raison(fiche, reference)})"
    jour = reference.equivalence(version.get("outil"), fiche["instrument"]) if e == "à jour" else None
    if jour:
        pourquoi = f", par équivalence déclarée le {date_courte(jour)} (`{EQUIVALENCES}`)"
    lignes = [
        f"{fiche['id']} — {fiche['libelle']}",
        f"État : {e}{pourquoi}. Référence : {reference.nom}.",
        f"Résultat : {resultat_en_clair(fiche)}",
        (
            f"Bots : {', '.join(fiche.get('bots') or []) or 'non précisés'}"
            f" · Taille : {taille_en_clair(fiche) or 'non précisée'} · Graine : {fiche.get('graine')}"
        ),
    ]
    if fiche.get("extra"):
        lignes.append("Autour : " + ", ".join(f"{k} = {v}" for k, v in fiche["extra"].items()))
    if fiche.get("commande"):
        lignes.append(f"Commande : {fiche['commande']}")
    lignes.append(
        f"Mesuré le {date_courte(fiche['date'])}, commit {version.get('commit')}, {version.get('python')}"
        f" · empreintes jeu {version.get('jeu')}, bots {version.get('bots')}, outil {version.get('outil')}"
    )
    lignes.append(f"Fichier complet : {fiche['source']['fichier']} → {fiche['source']['chemin'] or '(racine)'}")
    return "\n".join(lignes)


# ---------------------------------------------------------------------------- sommaire


def rendre_sommaire(
    fiches: list[dict[str, Any]], reference: Reference, *, date: str, complet: tuple[str, ...] = ()
) -> str:
    """Page lisible sur GitHub : les calculs, les plus récents d'abord, 30 mesures au plus chacun.

    `complet` : états dont les calculs sont listés en entier. Le fichier donné aux IA qui ne lancent
    aucune commande liste ainsi toutes les mesures à jour et à rejouer ; pour elles, ce qui n'est pas
    écrit n'existe pas.
    """
    par_source: dict[str, list[dict[str, Any]]] = {}
    for f in fiches:
        par_source.setdefault(f["source"]["nom"], []).append(f)
    comptes = {e: sum(1 for f in fiches if etat(f, reference) == e) for e in ETATS}
    lignes = [
        "# Registre des mesures : sommaire",
        "",
        f"{len(fiches)} mesures, {len(par_source)} calculs. "
        + ", ".join(f"{n} {e}" for e, n in comptes.items())
        + f". État calculé le {date_courte(date)} par rapport à {reference.nom}.",
        "",
        (
            f"Les calculs {' et '.join(complet)} viennent d'abord, toutes leurs mesures listées. "
            f"Les autres sont limités à {LIGNES_PAR_CALCUL} mesures chacun ; le reste est sur la branche `registre` du dépôt."
            if complet
            else "Page écrite par le code à chaque dépôt : ne pas la modifier à la main. "
            "`scripts/labo.py consulter MOT` recalcule l'état à la lecture."
        ),
        "",
        "- **À jour** : même jeu, mêmes bots, même outil. On peut la citer.",
        (
            "- **À jour, par équivalence déclarée** : l'outil a été retouché depuis sans changer aucune mesure, "
            f"preuve consignée dans `{EQUIVALENCES}`. On peut la citer."
        ),
        "- **À rejouer** : même jeu, mais bots ou outil modifiés depuis. La rejouer d'abord.",
        "- **Historique** : le jeu a changé, ou sa version n'est pas identifiée. Ne sert qu'à comparer deux versions.",
        "",
    ]
    sources = sorted(par_source.items(), key=lambda kv: (kv[1][0]["date"], kv[0]), reverse=True)
    if complet:
        # Pour un lecteur sans outil : ce qu'on peut citer d'abord, l'historique à la fin
        sources.sort(key=lambda kv: min(ETATS.index(etat(f, reference)) for f in kv[1]))
    for nom, groupe in sources:
        premier = groupe[0]
        etats = sorted({etat(f, reference) for f in groupe}, key=ETATS.index)
        lignes += [
            f"## {nom}",
            "",
            f"{date_courte(premier['date'])} · {' / '.join(etats)} · commit `{(premier.get('version') or {}).get('commit')}`"
            + (f" · `{premier['commande']}`" if premier.get("commande") else ""),
            "",
            "| Mesure | Bots | Résultat | Taille |",
            "| --- | --- | --- | --- |",
        ]
        limite = len(groupe) if set(etats) & set(complet) else LIGNES_PAR_CALCUL
        for f in groupe[:limite]:
            libelle = f["libelle"].replace("|", "/")
            lignes.append(
                f"| {libelle} | {', '.join(f.get('bots') or [])} | {resultat_en_clair(f)} | {taille_en_clair(f)} |"
            )
        if len(groupe) > limite:
            lignes += ["", f"… et {len(groupe) - limite} autres mesures, dans `fiches/{nom}.jsonl`."]
        lignes.append("")
    return "\n".join(lignes)
