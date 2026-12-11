"""Compilateur du bundle d'exécution `data/spec_bundle_v6_0.json` depuis les seuls contrats SSOT v9.0.

Lit exclusivement :
- `contracts/rules_canon_v9_0.json`
- `contracts/physical_and_edge_invariants_v9_0.json`
- `contracts/tiles_canon_v9_0.json`
"""

from __future__ import annotations

import copy
import hashlib
import json
import sys
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

CONTRACTS_DIR = ROOT / "contracts"
DATA_DIR = ROOT / "data"

RULES_V9_0_CONTRACT_PATH = CONTRACTS_DIR / "rules_canon_v9_0.json"
INVARIANTS_V9_0_CONTRACT_PATH = CONTRACTS_DIR / "physical_and_edge_invariants_v9_0.json"
TILES_V9_0_CONTRACT_PATH = CONTRACTS_DIR / "tiles_canon_v9_0.json"

OUT_SPEC_BUNDLE = DATA_DIR / "spec_bundle_v6_0.json"

RES_VOCAB: frozenset[str] = frozenset(
    {
        "RES_INSECTE",
        "RES_PIEGE",
        "RES_DEFENSEUR",
        "RES_JETON_BLEU",
        "RES_JETON_ROUGE",
        "RES_SEUIL_PARADE",
        "RES_DILUTION_SABOTAGE",
        "RES_SOUCHE",
        "RES_ARBRE",
        "RES_POSITION_MACHINE",
        "RES_POSITION_PISTE",
    }
)
TRIG_VOCAB: frozenset[str] = frozenset({f"TRIG_{i}" for i in range(1, 7)})

_CANON_TOKEN_TO_RES: dict[str, str] = {
    "INSECTE": "RES_INSECTE",
    "INSECTE_PASSAGER": "RES_INSECTE",
    "INSECTE_RANG": "RES_INSECTE",
    "NID": "RES_INSECTE",
    "NID_ACTIVE": "RES_INSECTE",
    "PIEGE": "RES_PIEGE",
    "PIEGE_ACCALMIE": "RES_PIEGE",
    "CROC": "RES_PIEGE",
    "DEFENSEUR_ATTENTE": "RES_DEFENSEUR",
    "DEFENSEUR_REDEPLOYE": "RES_DEFENSEUR",
    "DEFENSEUR_COUCHE": "RES_DEFENSEUR",
    "DEFENSEUR_DEBOUT": "RES_DEFENSEUR",
    "RELEVER": "RES_DEFENSEUR",
    "BLEU": "RES_JETON_BLEU",
    "ROUGE": "RES_JETON_ROUGE",
    "DUEL": "RES_SEUIL_PARADE",
    "TERRITOIRE": "RES_SEUIL_PARADE",
    "TAMBOUR": "RES_SEUIL_PARADE",
    "CHAMANE": "RES_SEUIL_PARADE",
    "SABOTAGE": "RES_DILUTION_SABOTAGE",
    "DEPOT": "RES_DILUTION_SABOTAGE",
    "ECAILLE": "RES_DILUTION_SABOTAGE",
    "SOUCHE": "RES_SOUCHE",
    "ARBRE": "RES_ARBRE",
    "REPOUSSE": "RES_ARBRE",
    "ALTEREE": "RES_POSITION_MACHINE",
    "ALTERATION": "RES_POSITION_MACHINE",
    "MARCHE_ARRIERE": "RES_POSITION_MACHINE",
    "RECUL": "RES_POSITION_MACHINE",
    "CALE": "RES_POSITION_MACHINE",
    "RANG_MACHINE": "RES_POSITION_MACHINE",
    "DE_ECARTE": "RES_POSITION_MACHINE",
    "POSITION_REVE": "RES_POSITION_PISTE",
    "RANG_REVE": "RES_POSITION_PISTE",
    "ANNULATION": "RES_POSITION_PISTE",
    "VIGIE": "RES_POSITION_PISTE",
    "REDRESSER": "RES_POSITION_PISTE",
}

__all__ = (
    "OUT_SPEC_BUNDLE",
    "RES_VOCAB",
    "TRIG_VOCAB",
    "build_runtime_bundle",
    "derive_economie_bot",
)


def _write_text_lf(path: Path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8", newline="\n")


def _write_json(path: Path, payload: dict[str, Any]) -> None:
    _write_text_lf(path, json.dumps(payload, indent=2, ensure_ascii=False) + "\n")


def _file_lock_entry(path: Path) -> dict[str, object]:
    raw_bytes = path.read_bytes()
    resolved = path.resolve()
    try:
        src_label = resolved.relative_to(ROOT.resolve()).as_posix()
    except ValueError:
        src_label = resolved.as_posix()
    return {
        "sha256": hashlib.sha256(raw_bytes).hexdigest(),
        "bytes": len(raw_bytes),
        "source": src_label,
    }


def derive_economie_bot(
    slot: dict[str, Any],
    prof: dict[str, Any],
    trigger_codes: dict[str, int] | None = None,
) -> dict[str, Any]:
    """Dérive le graphe orienté `economie_bot` depuis les champs typés du contrat de tuiles."""
    famille = str(slot.get("famille", "")).upper()
    primitive = str(prof.get("primitive", "")).upper()
    fenetre = str(prof.get("fenetre", "")).upper()
    nature = str(prof.get("nature", "")).lower()
    tags = {str(t).upper() for t in prof.get("tags", [])}
    entrees = [str(x).upper() for x in (prof.get("entrees") or [])]
    sorties = [str(x).upper() for x in (prof.get("sorties") or [])]
    cablage = prof.get("cablage") or []
    declencheurs_amorces = prof.get("declencheurs_amorces") or []
    texte_lower = str(prof.get("texte", "")).lower()
    codes = trigger_codes or {"REVE": 4, "RESONANCE": 6}
    trig_reve = f"TRIG_{int(codes.get('REVE', 4))}"
    trig_resonance = f"TRIG_{int(codes.get('RESONANCE', 6))}"

    inputs: list[str] = []
    outputs: list[str] = []

    if isinstance(cablage, list):
        for trig_num in cablage:
            tok = f"TRIG_{int(trig_num)}"
            if tok in TRIG_VOCAB:
                inputs.append(tok)

    for raw_in in entrees:
        mapped = _CANON_TOKEN_TO_RES.get(raw_in)
        if mapped in RES_VOCAB:
            inputs.append(mapped)

    for raw_out in sorties:
        mapped = _CANON_TOKEN_TO_RES.get(raw_out)
        if mapped in RES_VOCAB:
            outputs.append(mapped)
        elif raw_out == "PARI_GLISSE" and trig_resonance in TRIG_VOCAB:
            outputs.append(trig_resonance)

    if "REPOUSSE_FINALE" in tags or "enraciné" in texte_lower and "arbre debout" in texte_lower:
        outputs.append("RES_ARBRE")

    if "ENRACINEMENT" in tags and "souche" in texte_lower:
        inputs.append("RES_SOUCHE")
        outputs.append("RES_ARBRE")

    if "SABOTAGE" in tags or "ECAILLE" in tags:
        outputs.append("RES_DILUTION_SABOTAGE")

    _icon_to_trig = {
        "ICONE_PARADE": f"TRIG_{int(codes.get('PARADE', 1))}",
        "ICONE_PIEGEAGE": f"TRIG_{int(codes.get('PIEGEAGE', 2))}",
        "ICONE_SABOTAGE": f"TRIG_{int(codes.get('SABOTAGE', 3))}",
        "ICONE_REVE": trig_reve,
        "ICONE_INSECTE": f"TRIG_{int(codes.get('INSECTE', 5))}",
        "ICONE_ALERTE": f"TRIG_{int(codes.get('ALERTE', 6))}",
        "ICONE_RESONANCE": trig_resonance,
    }
    if isinstance(declencheurs_amorces, list):
        for raw_trig in declencheurs_amorces:
            if isinstance(raw_trig, str):
                tok = _icon_to_trig.get(raw_trig.strip().upper(), "")
            else:
                tok = f"TRIG_{int(raw_trig)}"
            if tok in TRIG_VOCAB:
                outputs.append(tok)

    if famille == "REVE" and trig_reve in TRIG_VOCAB:
        outputs.append(trig_reve)

    if not outputs:
        outputs.append("RES_SEUIL_PARADE")

    inputs = list(dict.fromkeys(inputs))
    outputs = list(dict.fromkeys(outputs))

    # Rôle sémantique dérivé de nature / primitive / tags
    if nature == "loi_passive" or "MOD_LOI_DU_COEUR" in primitive or "LOI" in fenetre:
        role = "MODULATEUR"
    elif "CATALYSEUR_EVEIL" in tags and "PARI_GLISSE" in sorties:
        role = "CATALYSEUR"
    elif "CREATION_ENTITE" in primitive or "AJOUT_SABOTAGE" in primitive or "ECAILLE" in sorties:
        role = "PRODUCTEUR"
    elif (
        "DEPLACEMENT" in primitive
        or "GLISSEMENT" in primitive
        or "PERMUTATION" in primitive
        or "RECUL" in sorties
        or "RANG_REVE" in sorties
        or "RANG_MACHINE" in sorties
    ):
        role = "CONTROLE"
    else:
        role = "CONSOMMATEUR" if any(t.startswith("RES_") for t in inputs) else "MODULATEUR"

    # Portée
    if "toute la roue" in texte_lower or "n’importe quel" in texte_lower or "n'importe quel" in texte_lower:
        portee = "GLOBAL_PLATEAU"
    elif famille == "REVE" or "RANG_REVE" in sorties or "RANG_MACHINE" in sorties:
        portee = "PISTE_TACTIQUES"
    elif "voisin" in texte_lower or "lisière" in texte_lower or "des mammifères ou des reptiles" in texte_lower:
        portee = "LISIERES_ADJACENTES"
    else:
        portee = "LOCAL_RAYON"

    return {
        "role": role,
        "inputs_requis": inputs,
        "outputs_produits": outputs,
        "portee": portee,
    }


def _build_spec_formelle(
    rules: dict[str, Any],
    invariants: dict[str, Any],
    tiles: dict[str, Any],
) -> dict[str, Any]:
    meta = rules["meta"]
    chassis = rules["chassis_canonique"]
    topos_studio = rules["topologies_studio"]
    sf_src = rules["spec_formelle_v9_0"]
    tuiles = tiles["tuiles_ciblees"]

    total_slots = len(tuiles)
    total_profiles = sum(
        len(slot["profils"]) if isinstance(slot, dict) and "profils" in slot else 1
        for slot in tuiles.values()
    )
    mat_arbres = rules["materiel_fini_reversible"]["arbres_et_souches"]
    is_v7_or_v8 = "repousse_en_frontiere" in rules

    arch_ref: dict[str, Any] = {
        "total_emplacements_synergie": total_slots,
        "total_profils": total_profiles,
        "topologies_validees": {
            code: list(spec["dotation"]) for code, spec in topos_studio.items()
        },
        "reserves_materiel": (
            f"finie ({mat_arbres['dotation_formule']} pions uniques recto-verso "
            f"{mat_arbres['recto']}/{mat_arbres['verso']} ; sac opaque de jetons)"
        ),
        "plafond_repousse_parcelle": "dotation_initiale_arbres_physique",
        "repousse_finale_base": int(chassis["repousse_finale_base"]),
    }
    if is_v7_or_v8:
        arch_ref["repousse_en_frontiere"] = copy.deepcopy(rules["repousse_en_frontiere"])
        arch_ref["score_final"] = "arbres_debout_apres_repousse_en_frontiere"
    else:
        arch_ref["enracinement_volontaire"] = dict(rules["enracinement_volontaire"]["calibrage"])
        arch_ref["score_final"] = "arbres_debout_apres_enracinement_volontaire"

    out: dict[str, Any] = {
        "schema_version": str(meta["schema_version"]),
        "date_consolidation": str(meta["date_consolidation"]),
        "architecture_reference": arch_ref,
        "architecture_modulaire": copy.deepcopy(rules["architecture_modulaire"]),
        "principes_transverses": copy.deepcopy(sf_src["principes_transverses"]),
        "etapes_tour": copy.deepcopy(sf_src["etapes_tour"]),
        "step_arbitrages_map": copy.deepcopy(sf_src["step_arbitrages_map"]),
        "arbitrages_valides": copy.deepcopy(sf_src["arbitrages_valides"]),
        "invariants_physiques_ids": [str(inv["id"]) for inv in invariants["invariants"]],
    }
    if "huit_verbes_du_coeur" in rules:
        out["huit_verbes_du_coeur"] = copy.deepcopy(rules["huit_verbes_du_coeur"])
    elif "cinq_verbes_du_coeur" in rules:
        out["cinq_verbes_du_coeur"] = copy.deepcopy(rules["cinq_verbes_du_coeur"])
    elif "six_verbes_du_coeur" in rules:
        out["six_verbes_du_coeur"] = copy.deepcopy(rules["six_verbes_du_coeur"])
    if "quatre_fenetres_tuiles" in rules:
        out["quatre_fenetres_tuiles"] = copy.deepcopy(rules["quatre_fenetres_tuiles"])
    if "regles_directrices_chantier_tuiles" in rules:
        out["regles_directrices_chantier_tuiles"] = copy.deepcopy(
            rules["regles_directrices_chantier_tuiles"]
        )
    if "piste_evolutive_fumee_du_cigare" in rules:
        out["piste_evolutive_fumee_du_cigare"] = copy.deepcopy(rules["piste_evolutive_fumee_du_cigare"])
    if "piste_fixe_fumee_du_cigare" in rules:
        out["piste_fixe_fumee_du_cigare"] = copy.deepcopy(rules["piste_fixe_fumee_du_cigare"])
    if "reglette_profiles" in rules:
        out["reglette_profiles"] = copy.deepcopy(rules["reglette_profiles"])
    return out


def _build_catalog_json(
    rules: dict[str, Any],
    spec_formelle: dict[str, Any],
    tiles: dict[str, Any],
) -> dict[str, Any]:
    meta = rules["meta"]
    chassis = rules["chassis_canonique"]
    arb = spec_formelle["arbitrages_valides"]
    tuiles = tiles["tuiles_ciblees"]
    is_v9 = "piste_evolutive_fumee_du_cigare" in rules
    is_v8 = ("piste_fixe_fumee_du_cigare" in rules) or is_v9
    is_v7 = ("repousse_en_frontiere" in rules) and not is_v8

    topos_out: dict[str, Any] = {}
    for code, spec in rules["topologies_studio"].items():
        topos_out[code] = {
            "P_Max": int(spec["p_max"]),
            "seuil_imprime_et_dotation": list(spec["dotation"]),
            "arbres_par_rayon": int(spec["arbres_par_rayon"]),
            "arbres_par_joueur": int(spec["arbres_par_rayon"]),
        }

    out: dict[str, Any] = {
        "schema_version": str(meta["schema_version"]),
        "date_consolidation": str(meta["date_consolidation"]),
        "total_emplacements": len(tuiles),
        "total_profils": sum(
            len(s["profils"]) if isinstance(s, dict) and "profils" in s else 1
            for s in tuiles.values()
        ),
        "topologies": topos_out,
        "formule_seuil_parade": str(arb["A02"] if is_v8 else (arb["A07"] if is_v7 else arb["A23"])),
        "verification_fin_de_partie": str(arb["A18"] if is_v8 else (arb["A11"] if is_v7 else arb["A15"])),
        "regle_piege": str(arb["A09"] if (is_v8 or is_v7) else arb["A06"]),
        "bonus_constructeur_n3": int(chassis["bonus_constructeur_n3"]),
    }
    if is_v9:
        out["regle_sabotage_commun"] = str(arb["A05"])
        out["gouvernance_autorite"] = str(
            spec_formelle["principes_transverses"]["ordre_universel_et_gouvernance"]
        )
    elif is_v8:
        out["regle_campement_sabotage"] = str(arb["A05"])
        out["gouvernance_autorite"] = str(
            spec_formelle["principes_transverses"]["ordre_universel_et_gouvernance"]
        )
    elif is_v7:
        out["regle_depot_sabotage"] = str(arb["A04"])
        out["gouvernance_autorite"] = str(arb["A18"])
    else:
        out["regle_furtivite"] = str(arb["A03"])
        out["gouvernance_autorite"] = str(arb["A04"])
    out["spec_formelle"] = copy.deepcopy(spec_formelle)
    return out


def build_runtime_bundle(out_path: Path | None = None) -> dict[str, Any]:
    """Compile `data/spec_bundle_v6_0.json` depuis les trois contrats SSOT v9.0."""
    from scripts.tiles_v6_3_schema import adapt_tiles_contract_for_studio

    rules_v90 = json.loads(RULES_V9_0_CONTRACT_PATH.read_text(encoding="utf-8"))
    invariants_v90 = json.loads(INVARIANTS_V9_0_CONTRACT_PATH.read_text(encoding="utf-8"))
    tiles_v90 = json.loads(TILES_V9_0_CONTRACT_PATH.read_text(encoding="utf-8"))

    spec_formelle_v90 = _build_spec_formelle(rules_v90, invariants_v90, tiles_v90)
    catalog_v90 = _build_catalog_json(rules_v90, spec_formelle_v90, tiles_v90)

    adapted_v90_tiles = adapt_tiles_contract_for_studio(tiles_v90)
    trigger_codes = rules_v90["supports_fixes"]["piste_gardiens"]["codes_internes"]
    catalogue_bundle = copy.deepcopy(adapted_v90_tiles["tuiles_ciblees"])
    for slot in catalogue_bundle.values():
        for prof in slot["profils"].values():
            prof["economie_bot"] = derive_economie_bot(slot, prof, trigger_codes=trigger_codes)

    contracts_sha256: dict[str, dict[str, object]] = {
        "rules_canon_v9_0.json": _file_lock_entry(RULES_V9_0_CONTRACT_PATH),
        "physical_and_edge_invariants_v9_0.json": _file_lock_entry(INVARIANTS_V9_0_CONTRACT_PATH),
        "tiles_canon_v9_0.json": _file_lock_entry(TILES_V9_0_CONTRACT_PATH),
    }

    fumee = rules_v90["supports_fixes"]["fumee_du_cigare"]
    sac = rules_v90["materiel_fini_reversible"]["sac_opaque_sans_defausse"]
    chassis = rules_v90["chassis_canonique"]

    bundle: dict[str, Any] = {
        "meta": {
            "schema_version": str(rules_v90["meta"]["schema_version"]),
            "source_studio_version": "v9.0",
            "kernel_runtime_status": str(rules_v90["meta"]["kernel_sync_status"]),
            "contracts_sha256": contracts_sha256,
            "total_emplacements": len(catalogue_bundle),
            "total_profils": sum(len(s["profils"]) for s in catalogue_bundle.values()),
        },
        "peuples": copy.deepcopy(rules_v90["peuples"]),
        "matrice_paires": copy.deepcopy(rules_v90["matrice_paires"]),
        "chassis_canonique": copy.deepcopy(chassis),
        "chassis_axes": copy.deepcopy(rules_v90["chassis_axes_studio"]),
        "cinq_verbes_du_coeur": copy.deepcopy(rules_v90["cinq_verbes_du_coeur"]),
        "quatre_fenetres_tuiles": copy.deepcopy(rules_v90["quatre_fenetres_tuiles"]),
        "piste_evolutive_fumee_du_cigare": copy.deepcopy(
            rules_v90["piste_evolutive_fumee_du_cigare"]
        ),
        "topologies": {
            "validees": copy.deepcopy(spec_formelle_v90["architecture_reference"]["topologies_validees"]),
            "details_seuil_et_dotation": copy.deepcopy(catalog_v90["topologies"]),
            "reserves_materiel": spec_formelle_v90["architecture_reference"]["reserves_materiel"],
            "plafond_repousse_parcelle": spec_formelle_v90["architecture_reference"][
                "plafond_repousse_parcelle"
            ],
            "repousse_finale_base": int(chassis["repousse_finale_base"]),
        },
        "tactiques": copy.deepcopy(fumee["tactiques"]),
        "piste_gardiens": copy.deepcopy(rules_v90["supports_fixes"]["piste_gardiens"]),
        "machine_damage_rules": {
            "placement_initial_canonique": str(chassis["placement_initial_machines"]),
            "dernier_rempart_mode": str(chassis["dernier_rempart_mode"]),
            "abatteuse_miroir_zero_coups_nuls": bool(chassis.get("abatteuse_miroir_zero_coups_nuls", True)),
            "degats_hors_dr_en_un_geste": bool(chassis.get("degats_hors_dr_en_un_geste", True)),
            "alteration_marche_arriere": bool(chassis.get("alteration_marche_arriere", True)),
            "defenseurs_sans_posture": bool(chassis.get("defenseurs_sans_posture", True)),
            "formule_seuil_parade": "seuil_grave + 1_{tactique in {PILONNAGE, REVERS}}",
            "ABATTEUSE": {
                "coupe_tous_les_arbres": True,
                "souches_retirees": 1,
                "coupe_rase_sur_dernier_rempart": True,
            },
            "BULLDOZER": {
                "arbres_retournes_en_souche": 1,
                "retire_toutes_souches": True,
                "coupe_rase_sur_dernier_rempart": True,
                "test_parade_unique": True,
            },
            "repousse_finale_base": int(chassis["repousse_finale_base"]),
            "repousse_en_frontiere": copy.deepcopy(rules_v90["repousse_en_frontiere"]),
        },
        "machine_deck_rules": {
            "support_physique": "SAC_OPAQUE_SANS_DEFAUSSE",
            "jetons_machine_par_rayon": int(sac["jetons_machine_par_rayon"]),
            "types_par_rayon": ["ABATTEUSE", "BULLDOZER"],
            "total_initial_formula": "2 * N",
            "sabotage_dilution_permanente": False,
            "patron_dans_sac_des_debut": bool(sac["patron_dans_sac_des_debut"]),
            "defenseurs_saboteurs_infiltrables": bool(sac["defenseurs_saboteurs_infiltrables"]),
            "max_saboteurs_par_joueur": int(sac["max_saboteurs_par_joueur"]),
            "sabotages_sac_init": int(sac["sabotages_sac_init"]),
            "sabotage_effet_propre": str(sac["sabotage_effet_propre"]),
            "zero_defausse_du_tour": True,
            "zero_fouille_du_sac": True,
            "remise_sac_etape": "PASSAGE_4_B_ET_RETOUR_DIRECT",
            "penurie_ordre": str(sac["penurie_ordre"]),
        },
        "accessoires_3_plus_3": copy.deepcopy(rules_v90["accessoires_3_plus_3"]),
        "repousse_en_frontiere": copy.deepcopy(rules_v90["repousse_en_frontiere"]),
        "step_arbitrages_map": copy.deepcopy(spec_formelle_v90["step_arbitrages_map"]),
        "spec_formelle_v6_0": spec_formelle_v90,
        "catalogue_tuiles": catalogue_bundle,
    }
    target = out_path if out_path is not None else OUT_SPEC_BUNDLE
    _write_json(target, bundle)

    return {
        "schema_version": bundle["meta"]["schema_version"],
        "slots": bundle["meta"]["total_emplacements"],
        "profiles": bundle["meta"]["total_profils"],
        "invariants": len(invariants_v90["invariants"]),
    }


def main() -> int:
    summary = build_runtime_bundle()
    print(
        f"build_runtime_bundle.py : OK (Runtime PyPy v{summary['schema_version']}, "
        f"{summary['slots']} slots, {summary['profiles']} profils, {summary['invariants']} invariants)"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
