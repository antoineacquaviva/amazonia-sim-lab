"""Compilateur dérivé unique (SSOT v8.1 actif + archives v8.0 / v7.0 / v6.5 / v6.4 / v6.3 / v6.2 sanctuarisées) pour Amazonia Doc Studio.

Lit exclusivement les contrats SSOT de `contracts/` :
- Socle actif Studio & PyPy `v8.1` : `rules_canon_v8_1.json`, `physical_and_edge_invariants_v8_1.json`,
  `tiles_canon_v8_1.json`
- Archives sanctuarisées : `v8.0` (`rules_canon_v8_0.json`, `physical_and_edge_invariants_v8_0.json`,
  `tiles_canon_v8_0.json`), `v7.0`, `v6.5`, `v6.4`, `v6.3`, `v6.2`

Génère sans aucune constante métier codée en dur :
1. `docs/data/spec_formelle_v8_1.json`, `docs/data/catalog_v8_1.json`, `docs/data/canon_v8_1_data.js`
2. `docs/data/spec_formelle_v8_0.json`, `docs/data/catalog_v8_0.json`, `docs/data/canon_v8_0_data.js` (archive)
3. `docs/data/spec_formelle_v7_0.json`, `docs/data/catalog_v7_0.json`, `docs/data/canon_v7_0_data.js` (archive)
4. `docs/data/spec_formelle_v6_5.json`, `docs/data/catalog_v6_5.json`, `docs/data/canon_v6_5_data.js` (archive)
5. `docs/data/spec_formelle_v6_4.json`, `docs/data/catalog_v6_4.json`, `docs/data/canon_v6_4_data.js` (archive)
6. `docs/data/spec_formelle_v6_0.json`, `docs/data/catalog_v6_0.json`, `docs/data/amazonia_data_v6_0.js`
7. `docs/data/panels_v6_3_data.js` (archives duel P1/P2/P3)
8. `data/catalog_v6_0.json`, `data/spec_formelle_v6_0.json`, `data/studio_lock.json`, `data/spec_bundle_v6_0.json`
"""

from __future__ import annotations

import copy
import hashlib
import json
import subprocess
import sys
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
CONTRACTS_DIR = ROOT / "contracts"
DOCS_DATA_DIR = ROOT / "docs" / "data"
DATA_DIR = ROOT / "data"

RULES_CONTRACT_PATH = CONTRACTS_DIR / "rules_canon_v6_2.json"
INVARIANTS_CONTRACT_PATH = CONTRACTS_DIR / "physical_and_edge_invariants.json"
TILES_CONTRACT_PATH = CONTRACTS_DIR / "tiles_canon_v6_2.json"

RULES_V6_4_CONTRACT_PATH = CONTRACTS_DIR / "rules_canon_v6_4.json"
INVARIANTS_V6_4_CONTRACT_PATH = CONTRACTS_DIR / "physical_and_edge_invariants_v6_4.json"
TILES_V6_4_CONTRACT_PATH = CONTRACTS_DIR / "tiles_canon_v6_4.json"
TILES_V6_3_CONTRACT_PATH = CONTRACTS_DIR / "tiles_canon_v6_3.json"

RULES_V6_5_CONTRACT_PATH = CONTRACTS_DIR / "rules_canon_v6_5.json"
INVARIANTS_V6_5_CONTRACT_PATH = CONTRACTS_DIR / "physical_and_edge_invariants_v6_5.json"
TILES_V6_5_CONTRACT_PATH = CONTRACTS_DIR / "tiles_canon_v6_5.json"

RULES_V7_0_CONTRACT_PATH = CONTRACTS_DIR / "rules_canon_v7_0.json"
INVARIANTS_V7_0_CONTRACT_PATH = CONTRACTS_DIR / "physical_and_edge_invariants_v7_0.json"
TILES_V7_0_CONTRACT_PATH = CONTRACTS_DIR / "tiles_canon_v7_0.json"

RULES_V8_0_CONTRACT_PATH = CONTRACTS_DIR / "rules_canon_v8_0.json"
INVARIANTS_V8_0_CONTRACT_PATH = CONTRACTS_DIR / "physical_and_edge_invariants_v8_0.json"
TILES_V8_0_CONTRACT_PATH = CONTRACTS_DIR / "tiles_canon_v8_0.json"

RULES_V8_1_CONTRACT_PATH = CONTRACTS_DIR / "rules_canon_v8_1.json"
INVARIANTS_V8_1_CONTRACT_PATH = CONTRACTS_DIR / "physical_and_edge_invariants_v8_1.json"
TILES_V8_1_CONTRACT_PATH = CONTRACTS_DIR / "tiles_canon_v8_1.json"

RULES_V9_0_CONTRACT_PATH = CONTRACTS_DIR / "rules_canon_v9_0.json"
INVARIANTS_V9_0_CONTRACT_PATH = CONTRACTS_DIR / "physical_and_edge_invariants_v9_0.json"
TILES_V9_0_CONTRACT_PATH = CONTRACTS_DIR / "tiles_canon_v9_0.json"

PANELS_DIR = CONTRACTS_DIR / "panels"
AUTHOR_WORKSPACE_PATH = PANELS_DIR / "author_workspace_v6_3.json"
AUTHOR_WORKSPACE_V6_4_PATH = PANELS_DIR / "author_workspace_v6_4.json"
AUTHOR_WORKSPACE_V6_5_PATH = PANELS_DIR / "author_workspace_v6_5.json"
AUTHOR_WORKSPACE_V7_0_PATH = PANELS_DIR / "author_workspace_v7_0.json"
AUTHOR_WORKSPACE_V8_0_PATH = PANELS_DIR / "author_workspace_v8_0.json"
AUTHOR_WORKSPACE_V8_1_PATH = PANELS_DIR / "author_workspace_v8_1.json"
AUTHOR_WORKSPACE_V9_0_PATH = PANELS_DIR / "author_workspace_v9_0.json"
PANEL_IDS_V6_3: tuple[str, ...] = ("panel_1", "panel_2", "panel_3")

OUT_DOCS_SPEC = DOCS_DATA_DIR / "spec_formelle_v6_0.json"
OUT_DOCS_CATALOG = DOCS_DATA_DIR / "catalog_v6_0.json"
OUT_DOCS_JS = DOCS_DATA_DIR / "amazonia_data_v6_0.js"
OUT_DOCS_PANELS_V6_3_JS = DOCS_DATA_DIR / "panels_v6_3_data.js"
OUT_DOCS_SPEC_V6_4 = DOCS_DATA_DIR / "spec_formelle_v6_4.json"
OUT_DOCS_CATALOG_V6_4 = DOCS_DATA_DIR / "catalog_v6_4.json"
OUT_DOCS_CANON_V6_4_JS = DOCS_DATA_DIR / "canon_v6_4_data.js"
OUT_DOCS_SPEC_V6_5 = DOCS_DATA_DIR / "spec_formelle_v6_5.json"
OUT_DOCS_CATALOG_V6_5 = DOCS_DATA_DIR / "catalog_v6_5.json"
OUT_DOCS_CANON_V6_5_JS = DOCS_DATA_DIR / "canon_v6_5_data.js"
OUT_DOCS_SPEC_V7_0 = DOCS_DATA_DIR / "spec_formelle_v7_0.json"
OUT_DOCS_CATALOG_V7_0 = DOCS_DATA_DIR / "catalog_v7_0.json"
OUT_DOCS_CANON_V7_0_JS = DOCS_DATA_DIR / "canon_v7_0_data.js"
OUT_DOCS_SPEC_V8_0 = DOCS_DATA_DIR / "spec_formelle_v8_0.json"
OUT_DOCS_CATALOG_V8_0 = DOCS_DATA_DIR / "catalog_v8_0.json"
OUT_DOCS_CANON_V8_0_JS = DOCS_DATA_DIR / "canon_v8_0_data.js"
OUT_DOCS_SPEC_V8_1 = DOCS_DATA_DIR / "spec_formelle_v8_1.json"
OUT_DOCS_CATALOG_V8_1 = DOCS_DATA_DIR / "catalog_v8_1.json"
OUT_DOCS_CANON_V8_1_JS = DOCS_DATA_DIR / "canon_v8_1_data.js"
OUT_DOCS_SPEC_V9_0 = DOCS_DATA_DIR / "spec_formelle_v9_0.json"
OUT_DOCS_CATALOG_V9_0 = DOCS_DATA_DIR / "catalog_v9_0.json"
OUT_DOCS_CANON_V9_0_JS = DOCS_DATA_DIR / "canon_v9_0_data.js"
DOCS_LIVRET_JS = DOCS_DATA_DIR / "livret_v6_0.js"

OUT_DATA_SPEC = DATA_DIR / "spec_formelle_v6_0.json"
OUT_DATA_CATALOG = DATA_DIR / "catalog_v6_0.json"
OUT_STUDIO_LOCK = DATA_DIR / "studio_lock.json"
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


def _extract_existing_changelog(js_path: Path) -> list[dict[str, Any]]:
    """Extrait VERSION_CHANGELOG existant depuis docs/data/amazonia_data_v6_0.js via Node vm."""
    if not js_path.is_file():
        return []
    js_script = (
        "const fs = require('fs');\n"
        "const vm = require('vm');\n"
        "const ctx = { window: {} };\n"
        "vm.createContext(ctx);\n"
        f"const src = fs.readFileSync({json.dumps(js_path.as_posix())}, 'utf8');\n"
        "const res = vm.runInContext(src + '\\n;(typeof VERSION_CHANGELOG !== \"undefined\" ? VERSION_CHANGELOG : []);', ctx);\n"
        "process.stdout.write(JSON.stringify(res));\n"
    )
    proc = subprocess.run(
        ["node", "-"],
        input=js_script,
        capture_output=True,
        text=True,
        encoding="utf-8",
        check=True,
    )
    loaded = json.loads(proc.stdout)
    return list(loaded) if isinstance(loaded, list) else []


def _validate_js_syntax(js_source: str, label: str) -> None:
    """Valide une source JS via `new vm.Script()` dans Node."""
    js_script = (
        "const vm = require('vm');\n"
        "let src = '';\n"
        "process.stdin.setEncoding('utf8');\n"
        "process.stdin.on('data', chunk => { src += chunk; });\n"
        "process.stdin.on('end', () => {\n"
        f"  new vm.Script(src, {{ filename: {json.dumps(label)} }});\n"
        "  const ctx = { window: {} };\n"
        "  vm.createContext(ctx);\n"
        "  vm.runInContext(src, ctx);\n"
        "});\n"
    )
    proc = subprocess.run(
        ["node", "-e", js_script],
        input=js_source,
        capture_output=True,
        text=True,
        encoding="utf-8",
        check=False,
    )
    if proc.returncode != 0:
        raise RuntimeError(f"Validation Node vm.Script échouée pour {label} :\n{proc.stderr}")


def derive_economie_bot(
    slot: dict[str, Any],
    prof: dict[str, Any],
    trigger_codes: dict[str, int] | None = None,
) -> dict[str, Any]:
    """Dérive le graphe orienté `economie_bot` depuis les champs typés du Canon 0."""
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
    sf_src = (
        rules.get("spec_formelle_v9_0")
        or rules.get("spec_formelle_v8_1")
        or rules.get("spec_formelle_v8_0")
        or rules.get("spec_formelle_v7_0")
        or rules.get("spec_formelle_v6_5")
        or rules.get("spec_formelle_v6_4")
        or rules["spec_formelle_v6_2"]
    )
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


def _build_amazonia_js(
    rules: dict[str, Any],
    invariants: dict[str, Any],
    tiles: dict[str, Any],
    spec_formelle: dict[str, Any],
    existing_changelog: list[dict[str, Any]],
    *,
    extra_top_changelog: dict[str, Any] | None = None,
    extra_top_changelogs: list[dict[str, Any]] | None = None,
    active_rules_for_chassis: dict[str, Any] | None = None,
) -> str:
    meta = rules["meta"]
    chassis_rules = active_rules_for_chassis if active_rules_for_chassis is not None else rules
    changelog_v6_2 = copy.deepcopy(rules["changelog_v6_2"])
    v62_ver = str(changelog_v6_2["version"])
    head_blocks: list[dict[str, Any]] = []
    skip_versions: set[str] = {v62_ver}
    if extra_top_changelogs:
        for block in extra_top_changelogs:
            ver = str(block["version"])
            if ver not in skip_versions:
                head_blocks.append(copy.deepcopy(block))
                skip_versions.add(ver)
    if extra_top_changelog is not None:
        ver = str(extra_top_changelog["version"])
        if ver not in skip_versions:
            head_blocks.append(copy.deepcopy(extra_top_changelog))
            skip_versions.add(ver)
    head_blocks.append(changelog_v6_2)
    merged_changelog = head_blocks + [
        block for block in existing_changelog if str(block.get("version", "")) not in skip_versions
    ]

    catalogue_js = copy.deepcopy(tiles["tuiles_ciblees"])
    essaim_natives = copy.deepcopy(
        chassis_rules["architecture_modulaire"]["modules"]["module_essaim"]["regles_natives"]
    )
    invariants_list = copy.deepcopy(invariants["invariants"])

    sections = [
        "// =========================================================================",
        (
            f"// data/amazonia_data_v6_0.js — Généré automatiquement depuis contracts/ "
            f"(Archive v{meta['schema_version']} · {len(catalogue_js)} tuiles Canon 0 · "
            f"Châssis actif v{chassis_rules['meta']['schema_version']} · "
            f"Changelog aligné v{chassis_rules['meta']['schema_version']})"
        ),
        "// NE PAS ÉDITER À LA MAIN : exécuter `uv run python scripts/build_studio_artifacts.py`.",
        "// =========================================================================",
        f"const PEUPLES = {json.dumps(chassis_rules['peuples'], indent=2, ensure_ascii=False)};",
        "",
        f"const MATRICE_PAIRES = {json.dumps(chassis_rules['matrice_paires'], indent=2, ensure_ascii=False)};",
        "",
        f"const TOPOLOGIES_PISTE_SPEC = {json.dumps(chassis_rules['topologies_studio'], indent=2, ensure_ascii=False)};",
        "",
        f"const CHASSIS_AXES_SPEC = {json.dumps(chassis_rules['chassis_axes_studio'], indent=2, ensure_ascii=False)};",
        "",
        f"const MODULE_ESSAIM_REGLES_NATIVES = {json.dumps(essaim_natives, indent=2, ensure_ascii=False)};",
        "",
        f"const PHYSICAL_INVARIANTS_V6_2 = {json.dumps(invariants_list, indent=2, ensure_ascii=False)};",
        "",
        f"const CATALOGUE_TUILES = {json.dumps(catalogue_js, indent=2, ensure_ascii=False)};",
        "",
        f"const VERSION_CHANGELOG = {json.dumps(merged_changelog, indent=2, ensure_ascii=False)};",
        "",
        f"const SPEC_FORMELLE_V6_0 = {json.dumps(spec_formelle, indent=2, ensure_ascii=False)};",
        "",
    ]
    return "\n".join(sections)


def compile_panels_v6_3_js(
    panels_dir: Path = PANELS_DIR,
    workspace_path: Path | None = None,
) -> tuple[str, dict[str, Any]]:
    """Compile `docs/data/panels_v6_3_data.js` (3 panels v6.3.1, 32 pictos, workspace initial)."""
    from scripts.tiles_v6_3_schema import (
        DEFAULT_REFERENTIEL_PICTOGRAMMES,
        LOCKED_GARDIEN_CASTING_V6_3,
        SLOTS_SPEC_30,
    )

    panels_payload: dict[str, Any] = {}
    panel_files_used: list[Path] = []
    referentiel_pictos: dict[str, Any] = copy.deepcopy(DEFAULT_REFERENTIEL_PICTOGRAMMES)

    for pid in PANEL_IDS_V6_3:
        pfile = panels_dir / f"{pid}.json"
        if not pfile.is_file():
            continue
        raw_doc: dict[str, Any] = json.loads(pfile.read_text(encoding="utf-8"))
        if isinstance(raw_doc.get("referentiel_pictogrammes"), dict):
            for pcode, pentry in raw_doc["referentiel_pictogrammes"].items():
                if pcode in referentiel_pictos and isinstance(pentry, dict):
                    referentiel_pictos[pcode] = copy.deepcopy(pentry)
        panels_payload[pid] = {
            "_meta": copy.deepcopy(raw_doc.get("_meta") or {}),
            "carte_des_roles": copy.deepcopy(raw_doc.get("carte_des_roles") or {}),
            "rapport_audit_197": copy.deepcopy(raw_doc.get("rapport_audit_197") or {}),
            "tuiles_ciblees": copy.deepcopy(raw_doc.get("tuiles_ciblees") or {}),
        }
        panel_files_used.append(pfile)

    ws_file = workspace_path if workspace_path is not None else (panels_dir / "author_workspace_v6_3.json")
    initial_workspace: dict[str, Any] | None = None
    ws_used: Path | None = None
    if ws_file.is_file():
        loaded_ws = json.loads(ws_file.read_text(encoding="utf-8"))
        if isinstance(loaded_ws, dict):
            initial_workspace = loaded_ws
            ws_used = ws_file

    slots_spec = [
        {
            "id": sid,
            "famille": fam,
            "origine": orig,
            "voisin": vois,
            "alias_oriente": alias,
        }
        for sid, fam, orig, vois, alias in SLOTS_SPEC_30
    ]

    casting_out = {
        sid: {
            "alias_oriente": next(a for s, _f, _o, _v, a in SLOTS_SPEC_30 if s == sid),
            "nom_animal": animal,
            "origine": next(o for s, _f, o, _v, _a in SLOTS_SPEC_30 if s == sid),
            "voisin": next(v for s, _f, _o, v, _a in SLOTS_SPEC_30 if s == sid),
        }
        for sid, animal in LOCKED_GARDIEN_CASTING_V6_3.items()
    }

    sections = [
        "// =========================================================================",
        (
            "// data/panels_v6_3_data.js — Généré automatiquement depuis contracts/panels/ "
            f"(Atelier v6.3.1 · {len(panels_payload)} panels · {len(referentiel_pictos)} pictogrammes)"
        ),
        "// NE PAS ÉDITER À LA MAIN : exécuter `uv run python scripts/build_studio_artifacts.py`.",
        "// =========================================================================",
        f"const REFERENTIEL_PICTOGRAMMES_V6_3 = {json.dumps(referentiel_pictos, indent=2, ensure_ascii=False)};",
        "",
        f"const CASTING_GARDIENS_V6_3 = {json.dumps(casting_out, indent=2, ensure_ascii=False)};",
        "",
        f"const SLOTS_SPEC_V6_3 = {json.dumps(slots_spec, indent=2, ensure_ascii=False)};",
        "",
        f"const PANELS_V6_3 = {json.dumps(panels_payload, indent=2, ensure_ascii=False)};",
        "",
        f"const AUTHOR_WORKSPACE_INITIAL_V6_3 = {json.dumps(initial_workspace, indent=2, ensure_ascii=False)};",
        "",
    ]
    js_src = "\n".join(sections)
    _validate_js_syntax(js_src, "docs/data/panels_v6_3_data.js")
    return js_src, {
        "panels_count": len(panels_payload),
        "pictograms_count": len(referentiel_pictos),
        "panel_files": panel_files_used,
        "workspace_file": ws_used,
    }


def compile_canon_v6_4_js(
    rules_v64: dict[str, Any],
    invariants_v64: dict[str, Any],
    tiles_v64: dict[str, Any],
    tiles_v63: dict[str, Any],
    spec_formelle_v64: dict[str, Any],
    workspace_v64_path: Path | None = None,
) -> tuple[str, dict[str, Any]]:
    """Compile `docs/data/canon_v6_4_data.js` (Cœur v6.4, 22 INV, 6 Verbes, Canon 30 affiné + Archive Passe 1)."""
    ws_file = workspace_v64_path if workspace_v64_path is not None else AUTHOR_WORKSPACE_V6_4_PATH
    initial_ws_v64: dict[str, Any] | None = None
    ws_used: Path | None = None
    if ws_file.is_file():
        loaded_ws = json.loads(ws_file.read_text(encoding="utf-8"))
        if isinstance(loaded_ws, dict):
            initial_ws_v64 = loaded_ws
            ws_used = ws_file

    canon_v64_payload = {
        "_meta": copy.deepcopy(tiles_v64.get("_meta") or {}),
        "carte_des_roles": copy.deepcopy(tiles_v64.get("carte_des_roles") or {}),
        "rapport_audit_197": copy.deepcopy(tiles_v64.get("rapport_audit_197") or {}),
        "tuiles_ciblees": copy.deepcopy(tiles_v64.get("tuiles_ciblees") or {}),
    }
    canon_v63_payload = {
        "_meta": copy.deepcopy(tiles_v63.get("_meta") or {}),
        "carte_des_roles": copy.deepcopy(tiles_v63.get("carte_des_roles") or {}),
        "rapport_audit_197": copy.deepcopy(tiles_v63.get("rapport_audit_197") or {}),
        "tuiles_ciblees": copy.deepcopy(tiles_v63.get("tuiles_ciblees") or {}),
    }
    ref_pictos_v64 = copy.deepcopy(tiles_v64.get("referentiel_pictogrammes") or {})
    essaim_natives_v64 = copy.deepcopy(
        rules_v64["architecture_modulaire"]["modules"]["module_essaim"]["regles_natives"]
    )
    rules_summary_v64 = {
        "meta": copy.deepcopy(rules_v64["meta"]),
        "six_verbes_du_coeur": copy.deepcopy(rules_v64["six_verbes_du_coeur"]),
        "architecture_modulaire": copy.deepcopy(rules_v64["architecture_modulaire"]),
        "accessoires_3_plus_3": copy.deepcopy(rules_v64["accessoires_3_plus_3"]),
        "enracinement_volontaire": copy.deepcopy(rules_v64["enracinement_volontaire"]),
        "supports_fixes": copy.deepcopy(rules_v64["supports_fixes"]),
        "changelog_v6_4": copy.deepcopy(rules_v64["changelog_v6_4"]),
    }

    sections = [
        "// =========================================================================",
        (
            "// data/canon_v6_4_data.js — Généré automatiquement depuis contracts/*_v6_4.json "
            f"(SSOT v{rules_v64['meta']['schema_version']} · 30 tuiles Passe 2 affinées · "
            f"{len(ref_pictos_v64)} pictogrammes · Archive Passe 1 v6.3 incluse)"
        ),
        "// NE PAS ÉDITER À LA MAIN : exécuter `uv run python scripts/build_studio_artifacts.py`.",
        "// =========================================================================",
        f"const SIX_VERBES_COEUR_V6_4 = {json.dumps(rules_v64['six_verbes_du_coeur'], indent=2, ensure_ascii=False)};",
        "",
        f"const RULES_CANON_V6_4 = {json.dumps(rules_summary_v64, indent=2, ensure_ascii=False)};",
        "",
        f"const MODULE_ESSAIM_REGLES_NATIVES_V6_4 = {json.dumps(essaim_natives_v64, indent=2, ensure_ascii=False)};",
        "",
        f"const PHYSICAL_INVARIANTS_V6_4 = {json.dumps(invariants_v64['invariants'], indent=2, ensure_ascii=False)};",
        "",
        f"const SPEC_FORMELLE_V6_4 = {json.dumps(spec_formelle_v64, indent=2, ensure_ascii=False)};",
        "",
        f"const REFERENTIEL_PICTOGRAMMES_V6_4 = {json.dumps(ref_pictos_v64, indent=2, ensure_ascii=False)};",
        "",
        f"const CANON_V6_4 = {json.dumps(canon_v64_payload, indent=2, ensure_ascii=False)};",
        "",
        f"const CANON_V6_3_PASSE1 = {json.dumps(canon_v63_payload, indent=2, ensure_ascii=False)};",
        "",
        f"const AUTHOR_WORKSPACE_INITIAL_V6_4 = {json.dumps(initial_ws_v64, indent=2, ensure_ascii=False)};",
        "",
    ]
    js_src = "\n".join(sections)
    _validate_js_syntax(js_src, "docs/data/canon_v6_4_data.js")
    return js_src, {
        "pictograms_v6_4": len(ref_pictos_v64),
        "invariants_v6_4": len(invariants_v64["invariants"]),
        "workspace_v6_4_file": ws_used,
    }


def compile_canon_v6_5_js(
    rules_v65: dict[str, Any],
    invariants_v65: dict[str, Any],
    tiles_v65: dict[str, Any],
    tiles_v64: dict[str, Any],
    tiles_v63: dict[str, Any],
    spec_formelle_v65: dict[str, Any],
    workspace_v65_path: Path | None = None,
) -> tuple[str, dict[str, Any]]:
    """Compile `docs/data/canon_v6_5_data.js` (Cœur v6.5 atomique, 22 INV, 6 Verbes, Canon 30 + Archives v6.4/v6.3)."""
    ws_file = workspace_v65_path if workspace_v65_path is not None else AUTHOR_WORKSPACE_V6_5_PATH
    initial_ws_v65: dict[str, Any] | None = None
    ws_used: Path | None = None
    if ws_file.is_file():
        loaded_ws = json.loads(ws_file.read_text(encoding="utf-8"))
        if isinstance(loaded_ws, dict):
            initial_ws_v65 = loaded_ws
            ws_used = ws_file

    canon_v65_payload = {
        "_meta": copy.deepcopy(tiles_v65.get("_meta") or {}),
        "carte_des_roles": copy.deepcopy(tiles_v65.get("carte_des_roles") or {}),
        "rapport_audit_197": copy.deepcopy(tiles_v65.get("rapport_audit_197") or {}),
        "tuiles_ciblees": copy.deepcopy(tiles_v65.get("tuiles_ciblees") or {}),
    }
    canon_v64_archive_payload = {
        "_meta": copy.deepcopy(tiles_v64.get("_meta") or {}),
        "carte_des_roles": copy.deepcopy(tiles_v64.get("carte_des_roles") or {}),
        "rapport_audit_197": copy.deepcopy(tiles_v64.get("rapport_audit_197") or {}),
        "tuiles_ciblees": copy.deepcopy(tiles_v64.get("tuiles_ciblees") or {}),
    }
    canon_v63_payload = {
        "_meta": copy.deepcopy(tiles_v63.get("_meta") or {}),
        "carte_des_roles": copy.deepcopy(tiles_v63.get("carte_des_roles") or {}),
        "rapport_audit_197": copy.deepcopy(tiles_v63.get("rapport_audit_197") or {}),
        "tuiles_ciblees": copy.deepcopy(tiles_v63.get("tuiles_ciblees") or {}),
    }
    ref_pictos_v65 = copy.deepcopy(tiles_v65.get("referentiel_pictogrammes") or {})
    essaim_natives_v65 = copy.deepcopy(
        rules_v65["architecture_modulaire"]["modules"]["module_essaim"]["regles_natives"]
    )
    rules_summary_v65 = {
        "meta": copy.deepcopy(rules_v65["meta"]),
        "six_verbes_du_coeur": copy.deepcopy(rules_v65["six_verbes_du_coeur"]),
        "architecture_modulaire": copy.deepcopy(rules_v65["architecture_modulaire"]),
        "accessoires_3_plus_3": copy.deepcopy(rules_v65["accessoires_3_plus_3"]),
        "enracinement_volontaire": copy.deepcopy(rules_v65["enracinement_volontaire"]),
        "supports_fixes": copy.deepcopy(rules_v65["supports_fixes"]),
        "changelog_v6_5": copy.deepcopy(rules_v65["changelog_v6_5"]),
    }

    sections = [
        "// =========================================================================",
        (
            "// data/canon_v6_5_data.js — Généré automatiquement depuis contracts/*_v6_5.json "
            f"(SSOT v{rules_v65['meta']['schema_version']} · 30 tuiles atomiques · "
            f"{len(ref_pictos_v65)} pictogrammes · Archives v6.4 & v6.3 incluses)"
        ),
        "// NE PAS ÉDITER À LA MAIN : exécuter `uv run python scripts/build_studio_artifacts.py`.",
        "// =========================================================================",
        f"const SIX_VERBES_COEUR_V6_5 = {json.dumps(rules_v65['six_verbes_du_coeur'], indent=2, ensure_ascii=False)};",
        "",
        f"const RULES_CANON_V6_5 = {json.dumps(rules_summary_v65, indent=2, ensure_ascii=False)};",
        "",
        f"const MODULE_ESSAIM_REGLES_NATIVES_V6_5 = {json.dumps(essaim_natives_v65, indent=2, ensure_ascii=False)};",
        "",
        f"const PHYSICAL_INVARIANTS_V6_5 = {json.dumps(invariants_v65['invariants'], indent=2, ensure_ascii=False)};",
        "",
        f"const SPEC_FORMELLE_V6_5 = {json.dumps(spec_formelle_v65, indent=2, ensure_ascii=False)};",
        "",
        f"const REFERENTIEL_PICTOGRAMMES_V6_5 = {json.dumps(ref_pictos_v65, indent=2, ensure_ascii=False)};",
        "",
        f"const CANON_V6_5 = {json.dumps(canon_v65_payload, indent=2, ensure_ascii=False)};",
        "",
        f"const CANON_V6_4_ARCHIVE = {json.dumps(canon_v64_archive_payload, indent=2, ensure_ascii=False)};",
        "",
        f"const CANON_V6_3_PASSE1 = {json.dumps(canon_v63_payload, indent=2, ensure_ascii=False)};",
        "",
        f"const AUTHOR_WORKSPACE_INITIAL_V6_5 = {json.dumps(initial_ws_v65, indent=2, ensure_ascii=False)};",
        "",
    ]
    js_src = "\n".join(sections)
    _validate_js_syntax(js_src, "docs/data/canon_v6_5_data.js")
    return js_src, {
        "pictograms_v6_5": len(ref_pictos_v65),
        "invariants_v6_5": len(invariants_v65["invariants"]),
        "workspace_v6_5_file": ws_used,
    }


def compile_canon_v7_0_js(
    rules_v70: dict[str, Any],
    invariants_v70: dict[str, Any],
    tiles_v70: dict[str, Any],
    tiles_v65: dict[str, Any],
    tiles_v64: dict[str, Any],
    tiles_v63: dict[str, Any],
    spec_formelle_v70: dict[str, Any],
    workspace_v70_path: Path | None = None,
) -> tuple[str, dict[str, Any]]:
    """Compile `docs/data/canon_v7_0_data.js` (Cœur v7.0, 18 INV, 8 Verbes, 28 pictos, Canon 30 + Archives v6.5/v6.4/v6.3)."""
    ws_file = workspace_v70_path if workspace_v70_path is not None else AUTHOR_WORKSPACE_V7_0_PATH
    initial_ws_v70: dict[str, Any] | None = None
    ws_used: Path | None = None
    if ws_file.is_file():
        loaded_ws = json.loads(ws_file.read_text(encoding="utf-8"))
        if isinstance(loaded_ws, dict):
            initial_ws_v70 = loaded_ws
            ws_used = ws_file

    def _pack_tiles(src: dict[str, Any]) -> dict[str, Any]:
        return {
            "_meta": copy.deepcopy(src.get("_meta") or {}),
            "casting_gardiens_verrouille": copy.deepcopy(src.get("casting_gardiens_verrouille") or {}),
            "referentiel_pictogrammes": copy.deepcopy(src.get("referentiel_pictogrammes") or {}),
            "carte_des_roles": copy.deepcopy(src.get("carte_des_roles") or {}),
            "rapport_audit_197": copy.deepcopy(src.get("rapport_audit_197") or {}),
            "tuiles_ciblees": copy.deepcopy(src.get("tuiles_ciblees") or {}),
        }

    canon_v70_payload = _pack_tiles(tiles_v70)
    canon_v65_archive_payload = _pack_tiles(tiles_v65)
    canon_v64_archive_payload = _pack_tiles(tiles_v64)
    canon_v63_payload = _pack_tiles(tiles_v63)
    ref_pictos_v70 = copy.deepcopy(tiles_v70.get("referentiel_pictogrammes") or {})
    essaim_natives_v70 = copy.deepcopy(
        rules_v70["architecture_modulaire"]["modules"]["module_essaim"]["regles_natives"]
    )
    rules_summary_v70 = {
        "meta": copy.deepcopy(rules_v70["meta"]),
        "huit_verbes_du_coeur": copy.deepcopy(rules_v70["huit_verbes_du_coeur"]),
        "reglette_profiles": copy.deepcopy(rules_v70["reglette_profiles"]),
        "architecture_modulaire": copy.deepcopy(rules_v70["architecture_modulaire"]),
        "accessoires_3_plus_3": copy.deepcopy(rules_v70["accessoires_3_plus_3"]),
        "repousse_en_frontiere": copy.deepcopy(rules_v70["repousse_en_frontiere"]),
        "supports_fixes": copy.deepcopy(rules_v70["supports_fixes"]),
        "changelog_v7_0": copy.deepcopy(rules_v70["changelog_v7_0"]),
    }

    sections = [
        "// =========================================================================",
        (
            "// data/canon_v7_0_data.js — Généré automatiquement depuis contracts/*_v7_0.json "
            f"(SSOT v{rules_v70['meta']['schema_version']} · 30 tuiles v7.0 · "
            f"{len(ref_pictos_v70)} pictogrammes · Archives v6.5, v6.4 & v6.3 incluses)"
        ),
        "// NE PAS ÉDITER À LA MAIN : exécuter `uv run python scripts/build_studio_artifacts.py`.",
        "// =========================================================================",
        f"const HUIT_VERBES_COEUR_V7_0 = {json.dumps(rules_v70['huit_verbes_du_coeur'], indent=2, ensure_ascii=False)};",
        "",
        f"const RULES_CANON_V7_0 = {json.dumps(rules_summary_v70, indent=2, ensure_ascii=False)};",
        "",
        f"const MODULE_ESSAIM_REGLES_NATIVES_V7_0 = {json.dumps(essaim_natives_v70, indent=2, ensure_ascii=False)};",
        "",
        f"const PHYSICAL_INVARIANTS_V7_0 = {json.dumps(invariants_v70['invariants'], indent=2, ensure_ascii=False)};",
        "",
        f"const SPEC_FORMELLE_V7_0 = {json.dumps(spec_formelle_v70, indent=2, ensure_ascii=False)};",
        "",
        f"const REFERENTIEL_PICTOGRAMMES_V7_0 = {json.dumps(ref_pictos_v70, indent=2, ensure_ascii=False)};",
        "",
        f"const CANON_V7_0 = {json.dumps(canon_v70_payload, indent=2, ensure_ascii=False)};",
        "",
        f"const CANON_V6_5_ARCHIVE = {json.dumps(canon_v65_archive_payload, indent=2, ensure_ascii=False)};",
        "",
        f"const CANON_V6_4_ARCHIVE = {json.dumps(canon_v64_archive_payload, indent=2, ensure_ascii=False)};",
        "",
        f"const CANON_V6_3_PASSE1 = {json.dumps(canon_v63_payload, indent=2, ensure_ascii=False)};",
        "",
        f"const AUTHOR_WORKSPACE_INITIAL_V7_0 = {json.dumps(initial_ws_v70, indent=2, ensure_ascii=False)};",
        "",
    ]
    js_src = "\n".join(sections)
    _validate_js_syntax(js_src, "docs/data/canon_v7_0_data.js")
    return js_src, {
        "pictograms_v7_0": len(ref_pictos_v70),
        "invariants_v7_0": len(invariants_v70["invariants"]),
        "workspace_v7_0_file": ws_used,
    }


def compile_canon_v8_0_js(
    rules_v80: dict[str, Any],
    invariants_v80: dict[str, Any],
    tiles_v80: dict[str, Any],
    tiles_v70: dict[str, Any],
    tiles_v65: dict[str, Any],
    tiles_v64: dict[str, Any],
    tiles_v63: dict[str, Any],
    spec_formelle_v80: dict[str, Any],
    workspace_v80_path: Path | None = None,
) -> tuple[str, dict[str, Any]]:
    """Compile `docs/data/canon_v8_0_data.js` (Cœur V8.0, 18 INV, 6 Verbes, 4 Fenêtres, 22 pictos, Canon 30 V8-C6-Blanc + Archives v7.0/v6.5/v6.4/v6.3)."""
    ws_file = workspace_v80_path if workspace_v80_path is not None else AUTHOR_WORKSPACE_V8_0_PATH
    initial_ws_v80: dict[str, Any] | None = None
    ws_used: Path | None = None
    if ws_file.is_file():
        loaded_ws = json.loads(ws_file.read_text(encoding="utf-8"))
        if isinstance(loaded_ws, dict):
            initial_ws_v80 = loaded_ws
            ws_used = ws_file

    def _pack_tiles(src: dict[str, Any]) -> dict[str, Any]:
        out_p: dict[str, Any] = {
            "_meta": copy.deepcopy(src.get("_meta") or {}),
            "casting_gardiens_verrouille": copy.deepcopy(src.get("casting_gardiens_verrouille") or {}),
            "referentiel_pictogrammes": copy.deepcopy(src.get("referentiel_pictogrammes") or {}),
            "carte_des_roles": copy.deepcopy(src.get("carte_des_roles") or {}),
            "tuiles_ciblees": copy.deepcopy(src.get("tuiles_ciblees") or {}),
        }
        if "rapport_audit_394" in src:
            out_p["rapport_audit_394"] = copy.deepcopy(src.get("rapport_audit_394") or {})
        if "rapport_audit_197" in src:
            out_p["rapport_audit_197"] = copy.deepcopy(src.get("rapport_audit_197") or {})
        return out_p

    canon_v80_payload = _pack_tiles(tiles_v80)
    canon_v70_archive_payload = _pack_tiles(tiles_v70)
    canon_v65_archive_payload = _pack_tiles(tiles_v65)
    canon_v64_archive_payload = _pack_tiles(tiles_v64)
    canon_v63_payload = _pack_tiles(tiles_v63)
    ref_pictos_v80 = copy.deepcopy(tiles_v80.get("referentiel_pictogrammes") or {})
    essaim_natives_v80 = copy.deepcopy(
        rules_v80["architecture_modulaire"]["modules"]["module_essaim"]["regles_natives"]
    )
    rules_summary_v80 = {
        "meta": copy.deepcopy(rules_v80["meta"]),
        "six_verbes_du_coeur": copy.deepcopy(rules_v80["six_verbes_du_coeur"]),
        "quatre_fenetres_tuiles": copy.deepcopy(rules_v80["quatre_fenetres_tuiles"]),
        "regles_directrices_chantier_tuiles": copy.deepcopy(
            rules_v80["regles_directrices_chantier_tuiles"]
        ),
        "piste_fixe_fumee_du_cigare": copy.deepcopy(rules_v80["piste_fixe_fumee_du_cigare"]),
        "architecture_modulaire": copy.deepcopy(rules_v80["architecture_modulaire"]),
        "accessoires_3_plus_3": copy.deepcopy(rules_v80["accessoires_3_plus_3"]),
        "repousse_en_frontiere": copy.deepcopy(rules_v80["repousse_en_frontiere"]),
        "supports_fixes": copy.deepcopy(rules_v80["supports_fixes"]),
        "changelog_v8_0": copy.deepcopy(rules_v80["changelog_v8_0"]),
    }

    sections = [
        "// =========================================================================",
        (
            "// data/canon_v8_0_data.js — Généré automatiquement depuis contracts/*_v8_0.json "
            f"(SSOT v{rules_v80['meta']['schema_version']} · 30 tuiles neutres V8-C6-Blanc · "
            f"{len(ref_pictos_v80)} pictogrammes · Archives v7.0, v6.5, v6.4 & v6.3 incluses)"
        ),
        "// NE PAS ÉDITER À LA MAIN : exécuter `uv run python scripts/build_studio_artifacts.py`.",
        "// =========================================================================",
        f"const SIX_VERBES_COEUR_V8_0 = {json.dumps(rules_v80['six_verbes_du_coeur'], indent=2, ensure_ascii=False)};",
        "",
        f"const QUATRE_FENETRES_TUILES_V8_0 = {json.dumps(rules_v80['quatre_fenetres_tuiles'], indent=2, ensure_ascii=False)};",
        "",
        f"const REGLES_DIRECTRICES_TUILES_V8_0 = {json.dumps(rules_v80['regles_directrices_chantier_tuiles'], indent=2, ensure_ascii=False)};",
        "",
        f"const RULES_CANON_V8_0 = {json.dumps(rules_summary_v80, indent=2, ensure_ascii=False)};",
        "",
        f"const MODULE_ESSAIM_REGLES_NATIVES_V8_0 = {json.dumps(essaim_natives_v80, indent=2, ensure_ascii=False)};",
        "",
        f"const PHYSICAL_INVARIANTS_V8_0 = {json.dumps(invariants_v80['invariants'], indent=2, ensure_ascii=False)};",
        "",
        f"const SPEC_FORMELLE_V8_0 = {json.dumps(spec_formelle_v80, indent=2, ensure_ascii=False)};",
        "",
        f"const REFERENTIEL_PICTOGRAMMES_V8_0 = {json.dumps(ref_pictos_v80, indent=2, ensure_ascii=False)};",
        "",
        f"const CANON_V8_0 = {json.dumps(canon_v80_payload, indent=2, ensure_ascii=False)};",
        "",
        f"const CANON_V7_0_ARCHIVE = {json.dumps(canon_v70_archive_payload, indent=2, ensure_ascii=False)};",
        "",
        f"const CANON_V6_5_ARCHIVE = {json.dumps(canon_v65_archive_payload, indent=2, ensure_ascii=False)};",
        "",
        f"const CANON_V6_4_ARCHIVE = {json.dumps(canon_v64_archive_payload, indent=2, ensure_ascii=False)};",
        "",
        f"const CANON_V6_3_PASSE1 = {json.dumps(canon_v63_payload, indent=2, ensure_ascii=False)};",
        "",
        f"const AUTHOR_WORKSPACE_INITIAL_V8_0 = {json.dumps(initial_ws_v80, indent=2, ensure_ascii=False)};",
        "",
    ]
    js_src = "\n".join(sections)
    _validate_js_syntax(js_src, "docs/data/canon_v8_0_data.js")
    return js_src, {
        "pictograms_v8_0": len(ref_pictos_v80),
        "invariants_v8_0": len(invariants_v80["invariants"]),
        "workspace_v8_0_file": ws_used,
    }


def compile_canon_v8_1_js(
    rules_v81: dict[str, Any],
    invariants_v81: dict[str, Any],
    tiles_v81: dict[str, Any],
    tiles_v80: dict[str, Any],
    tiles_v70: dict[str, Any],
    tiles_v65: dict[str, Any],
    tiles_v64: dict[str, Any],
    tiles_v63: dict[str, Any],
    spec_formelle_v81: dict[str, Any],
    workspace_v81_path: Path | None = None,
) -> tuple[str, dict[str, Any]]:
    """Compile `docs/data/canon_v8_1_data.js` (Cœur V8.1, 18 INV, 6 Verbes, 4 Fenêtres, 24 pictos, Canon 30 V8.1-Blanc + Archives v8.0..v6.3)."""
    ws_file = workspace_v81_path if workspace_v81_path is not None else AUTHOR_WORKSPACE_V8_1_PATH
    initial_ws_v81: dict[str, Any] | None = None
    ws_used: Path | None = None
    if ws_file.is_file():
        loaded_ws = json.loads(ws_file.read_text(encoding="utf-8"))
        if isinstance(loaded_ws, dict):
            initial_ws_v81 = loaded_ws
            ws_used = ws_file

    def _pack_tiles(src: dict[str, Any]) -> dict[str, Any]:
        out_p: dict[str, Any] = {
            "_meta": copy.deepcopy(src.get("_meta") or {}),
            "casting_gardiens_verrouille": copy.deepcopy(src.get("casting_gardiens_verrouille") or {}),
            "referentiel_pictogrammes": copy.deepcopy(src.get("referentiel_pictogrammes") or {}),
            "carte_des_roles": copy.deepcopy(src.get("carte_des_roles") or {}),
            "tuiles_ciblees": copy.deepcopy(src.get("tuiles_ciblees") or {}),
        }
        if "rapport_audit_394" in src:
            out_p["rapport_audit_394"] = copy.deepcopy(src.get("rapport_audit_394") or {})
        if "rapport_audit_197" in src:
            out_p["rapport_audit_197"] = copy.deepcopy(src.get("rapport_audit_197") or {})
        return out_p

    canon_v81_payload = _pack_tiles(tiles_v81)
    canon_v80_archive_payload = _pack_tiles(tiles_v80)
    canon_v70_archive_payload = _pack_tiles(tiles_v70)
    canon_v65_archive_payload = _pack_tiles(tiles_v65)
    canon_v64_archive_payload = _pack_tiles(tiles_v64)
    canon_v63_payload = _pack_tiles(tiles_v63)
    ref_pictos_v81 = copy.deepcopy(tiles_v81.get("referentiel_pictogrammes") or {})
    essaim_natives_v81 = copy.deepcopy(
        rules_v81["architecture_modulaire"]["modules"]["module_essaim"]["regles_natives"]
    )
    rules_summary_v81 = {
        "meta": copy.deepcopy(rules_v81["meta"]),
        "six_verbes_du_coeur": copy.deepcopy(rules_v81["six_verbes_du_coeur"]),
        "quatre_fenetres_tuiles": copy.deepcopy(rules_v81["quatre_fenetres_tuiles"]),
        "regles_directrices_chantier_tuiles": copy.deepcopy(
            rules_v81["regles_directrices_chantier_tuiles"]
        ),
        "piste_fixe_fumee_du_cigare": copy.deepcopy(rules_v81["piste_fixe_fumee_du_cigare"]),
        "architecture_modulaire": copy.deepcopy(rules_v81["architecture_modulaire"]),
        "accessoires_3_plus_3": copy.deepcopy(rules_v81["accessoires_3_plus_3"]),
        "repousse_en_frontiere": copy.deepcopy(rules_v81["repousse_en_frontiere"]),
        "supports_fixes": copy.deepcopy(rules_v81["supports_fixes"]),
        "changelog_v8_1": copy.deepcopy(rules_v81["changelog_v8_1"]),
    }

    sections = [
        "// =========================================================================",
        (
            "// data/canon_v8_1_data.js — Généré automatiquement depuis contracts/*_v8_1.json "
            f"(SSOT v{rules_v81['meta']['schema_version']} · 30 tuiles neutres V8.1-Blanc · "
            f"{len(ref_pictos_v81)} pictogrammes · Archives v8.0, v7.0, v6.5, v6.4 & v6.3 incluses)"
        ),
        "// NE PAS ÉDITER À LA MAIN : exécuter `uv run python scripts/build_studio_artifacts.py`.",
        "// =========================================================================",
        f"const SIX_VERBES_COEUR_V8_1 = {json.dumps(rules_v81['six_verbes_du_coeur'], indent=2, ensure_ascii=False)};",
        "",
        f"const QUATRE_FENETRES_TUILES_V8_1 = {json.dumps(rules_v81['quatre_fenetres_tuiles'], indent=2, ensure_ascii=False)};",
        "",
        f"const REGLES_DIRECTRICES_TUILES_V8_1 = {json.dumps(rules_v81['regles_directrices_chantier_tuiles'], indent=2, ensure_ascii=False)};",
        "",
        f"const RULES_CANON_V8_1 = {json.dumps(rules_summary_v81, indent=2, ensure_ascii=False)};",
        "",
        f"const MODULE_ESSAIM_REGLES_NATIVES_V8_1 = {json.dumps(essaim_natives_v81, indent=2, ensure_ascii=False)};",
        "",
        f"const PHYSICAL_INVARIANTS_V8_1 = {json.dumps(invariants_v81['invariants'], indent=2, ensure_ascii=False)};",
        "",
        f"const SPEC_FORMELLE_V8_1 = {json.dumps(spec_formelle_v81, indent=2, ensure_ascii=False)};",
        "",
        f"const REFERENTIEL_PICTOGRAMMES_V8_1 = {json.dumps(ref_pictos_v81, indent=2, ensure_ascii=False)};",
        "",
        f"const CANON_V8_1 = {json.dumps(canon_v81_payload, indent=2, ensure_ascii=False)};",
        "",
        f"const CANON_V8_0_ARCHIVE = {json.dumps(canon_v80_archive_payload, indent=2, ensure_ascii=False)};",
        "",
        f"const CANON_V7_0_ARCHIVE = {json.dumps(canon_v70_archive_payload, indent=2, ensure_ascii=False)};",
        "",
        f"const CANON_V6_5_ARCHIVE = {json.dumps(canon_v65_archive_payload, indent=2, ensure_ascii=False)};",
        "",
        f"const CANON_V6_4_ARCHIVE = {json.dumps(canon_v64_archive_payload, indent=2, ensure_ascii=False)};",
        "",
        f"const CANON_V6_3_PASSE1 = {json.dumps(canon_v63_payload, indent=2, ensure_ascii=False)};",
        "",
        f"const AUTHOR_WORKSPACE_INITIAL_V8_1 = {json.dumps(initial_ws_v81, indent=2, ensure_ascii=False)};",
        "",
    ]
    js_src = "\n".join(sections)
    _validate_js_syntax(js_src, "docs/data/canon_v8_1_data.js")
    return js_src, {
        "pictograms_v8_1": len(ref_pictos_v81),
        "invariants_v8_1": len(invariants_v81["invariants"]),
        "workspace_v8_1_file": ws_used,
    }


def compile_canon_v9_0_js(
    rules_v90: dict[str, Any],
    invariants_v90: dict[str, Any],
    tiles_v90: dict[str, Any],
    tiles_v81: dict[str, Any],
    tiles_v80: dict[str, Any],
    tiles_v70: dict[str, Any],
    tiles_v65: dict[str, Any],
    tiles_v64: dict[str, Any],
    tiles_v63: dict[str, Any],
    spec_formelle_v90: dict[str, Any],
    workspace_v90_path: Path | None = None,
) -> tuple[str, dict[str, Any]]:
    """Compile `docs/data/canon_v9_0_data.js` (Cœur V9.0, 18 INV, 5 Verbes, 4 Fenêtres, 24 pictos, Canon 30 V9.0-Blanc + Archives v8.1..v6.3)."""
    ws_file = workspace_v90_path if workspace_v90_path is not None else AUTHOR_WORKSPACE_V9_0_PATH
    initial_ws_v90: dict[str, Any] | None = None
    ws_used: Path | None = None
    if ws_file.is_file():
        loaded_ws = json.loads(ws_file.read_text(encoding="utf-8"))
        if isinstance(loaded_ws, dict):
            initial_ws_v90 = loaded_ws
            ws_used = ws_file

    def _pack_tiles(src: dict[str, Any]) -> dict[str, Any]:
        out_p: dict[str, Any] = {
            "_meta": copy.deepcopy(src.get("_meta") or {}),
            "casting_gardiens_verrouille": copy.deepcopy(src.get("casting_gardiens_verrouille") or {}),
            "referentiel_pictogrammes": copy.deepcopy(src.get("referentiel_pictogrammes") or {}),
            "carte_des_roles": copy.deepcopy(src.get("carte_des_roles") or {}),
            "tuiles_ciblees": copy.deepcopy(src.get("tuiles_ciblees") or {}),
        }
        if "rapport_audit_394" in src:
            out_p["rapport_audit_394"] = copy.deepcopy(src.get("rapport_audit_394") or {})
        if "rapport_audit_197" in src:
            out_p["rapport_audit_197"] = copy.deepcopy(src.get("rapport_audit_197") or {})
        return out_p

    canon_v90_payload = _pack_tiles(tiles_v90)
    canon_v81_archive_payload = _pack_tiles(tiles_v81)
    canon_v80_archive_payload = _pack_tiles(tiles_v80)
    canon_v70_archive_payload = _pack_tiles(tiles_v70)
    canon_v65_archive_payload = _pack_tiles(tiles_v65)
    canon_v64_archive_payload = _pack_tiles(tiles_v64)
    canon_v63_payload = _pack_tiles(tiles_v63)
    ref_pictos_v90 = copy.deepcopy(tiles_v90.get("referentiel_pictogrammes") or {})
    essaim_natives_v90 = copy.deepcopy(
        rules_v90["architecture_modulaire"]["modules"]["module_essaim"]["regles_natives"]
    )
    rules_summary_v90 = {
        "meta": copy.deepcopy(rules_v90["meta"]),
        "cinq_verbes_du_coeur": copy.deepcopy(rules_v90["cinq_verbes_du_coeur"]),
        "quatre_fenetres_tuiles": copy.deepcopy(rules_v90["quatre_fenetres_tuiles"]),
        "regles_directrices_chantier_tuiles": copy.deepcopy(
            rules_v90["regles_directrices_chantier_tuiles"]
        ),
        "piste_evolutive_fumee_du_cigare": copy.deepcopy(
            rules_v90["piste_evolutive_fumee_du_cigare"]
        ),
        "architecture_modulaire": copy.deepcopy(rules_v90["architecture_modulaire"]),
        "accessoires_3_plus_3": copy.deepcopy(rules_v90["accessoires_3_plus_3"]),
        "repousse_en_frontiere": copy.deepcopy(rules_v90["repousse_en_frontiere"]),
        "supports_fixes": copy.deepcopy(rules_v90["supports_fixes"]),
        "changelog_v9_0": copy.deepcopy(rules_v90["changelog_v9_0"]),
    }

    sections = [
        "// =========================================================================",
        (
            "// data/canon_v9_0_data.js — Généré automatiquement depuis contracts/*_v9_0.json "
            f"(SSOT v{rules_v90['meta']['schema_version']} · 30 tuiles neutres V9.0-Blanc · "
            f"{len(ref_pictos_v90)} pictogrammes · Archives v8.1, v8.0, v7.0, v6.5, v6.4 & v6.3 incluses)"
        ),
        "// NE PAS ÉDITER À LA MAIN : exécuter `uv run python scripts/build_studio_artifacts.py`.",
        "// =========================================================================",
        f"const CINQ_VERBES_COEUR_V9_0 = {json.dumps(rules_v90['cinq_verbes_du_coeur'], indent=2, ensure_ascii=False)};",
        "",
        f"const QUATRE_FENETRES_TUILES_V9_0 = {json.dumps(rules_v90['quatre_fenetres_tuiles'], indent=2, ensure_ascii=False)};",
        "",
        f"const REGLES_DIRECTRICES_TUILES_V9_0 = {json.dumps(rules_v90['regles_directrices_chantier_tuiles'], indent=2, ensure_ascii=False)};",
        "",
        f"const RULES_CANON_V9_0 = {json.dumps(rules_summary_v90, indent=2, ensure_ascii=False)};",
        "",
        f"const MODULE_ESSAIM_REGLES_NATIVES_V9_0 = {json.dumps(essaim_natives_v90, indent=2, ensure_ascii=False)};",
        "",
        f"const PHYSICAL_INVARIANTS_V9_0 = {json.dumps(invariants_v90['invariants'], indent=2, ensure_ascii=False)};",
        "",
        f"const SPEC_FORMELLE_V9_0 = {json.dumps(spec_formelle_v90, indent=2, ensure_ascii=False)};",
        "",
        f"const REFERENTIEL_PICTOGRAMMES_V9_0 = {json.dumps(ref_pictos_v90, indent=2, ensure_ascii=False)};",
        "",
        f"const CANON_V9_0 = {json.dumps(canon_v90_payload, indent=2, ensure_ascii=False)};",
        "",
        f"const CANON_V8_1_ARCHIVE = {json.dumps(canon_v81_archive_payload, indent=2, ensure_ascii=False)};",
        "",
        f"const CANON_V8_0_ARCHIVE = {json.dumps(canon_v80_archive_payload, indent=2, ensure_ascii=False)};",
        "",
        f"const CANON_V7_0_ARCHIVE = {json.dumps(canon_v70_archive_payload, indent=2, ensure_ascii=False)};",
        "",
        f"const CANON_V6_5_ARCHIVE = {json.dumps(canon_v65_archive_payload, indent=2, ensure_ascii=False)};",
        "",
        f"const CANON_V6_4_ARCHIVE = {json.dumps(canon_v64_archive_payload, indent=2, ensure_ascii=False)};",
        "",
        f"const CANON_V6_3_PASSE1 = {json.dumps(canon_v63_payload, indent=2, ensure_ascii=False)};",
        "",
        f"const AUTHOR_WORKSPACE_INITIAL_V9_0 = {json.dumps(initial_ws_v90, indent=2, ensure_ascii=False)};",
        "",
    ]
    js_src = "\n".join(sections)
    _validate_js_syntax(js_src, "docs/data/canon_v9_0_data.js")
    return js_src, {
        "pictograms_v9_0": len(ref_pictos_v90),
        "invariants_v9_0": len(invariants_v90["invariants"]),
        "workspace_v9_0_file": ws_used,
    }


def compile_studio_payloads(
    rules: dict[str, Any],
    invariants: dict[str, Any],
    tiles: dict[str, Any],
    existing_changelog: list[dict[str, Any]],
    *,
    extra_top_changelog: dict[str, Any] | None = None,
    extra_top_changelogs: list[dict[str, Any]] | None = None,
    active_rules_for_chassis: dict[str, Any] | None = None,
) -> tuple[dict[str, Any], dict[str, Any], str, dict[str, Any]]:
    """Compile en mémoire `(spec_formelle, catalog_doc, amazonia_js, adapted_tiles)`."""
    from scripts.tiles_v6_3_schema import adapt_tiles_contract_for_studio

    adapted_tiles = adapt_tiles_contract_for_studio(tiles)
    spec_formelle = _build_spec_formelle(rules, invariants, adapted_tiles)
    catalog_doc = _build_catalog_json(rules, spec_formelle, adapted_tiles)
    amazonia_js = _build_amazonia_js(
        rules,
        invariants,
        adapted_tiles,
        spec_formelle,
        existing_changelog,
        extra_top_changelog=extra_top_changelog,
        extra_top_changelogs=extra_top_changelogs,
        active_rules_for_chassis=active_rules_for_chassis,
    )
    _validate_js_syntax(amazonia_js, "docs/data/amazonia_data_v6_0.js")
    return spec_formelle, catalog_doc, amazonia_js, adapted_tiles


def build_all_artifacts(tiles_contract_path: Path | None = None) -> dict[str, Any]:
    """Compile l'ensemble des artefacts dérivés Studio v9.0 actif + archives v8.1 / v8.0 / v7.0 / v6.5 / v6.4 / v6.3 / v6.2."""
    active_tiles_path = tiles_contract_path or TILES_CONTRACT_PATH
    for req in (
        RULES_CONTRACT_PATH,
        INVARIANTS_CONTRACT_PATH,
        active_tiles_path,
        RULES_V6_4_CONTRACT_PATH,
        INVARIANTS_V6_4_CONTRACT_PATH,
        TILES_V6_4_CONTRACT_PATH,
        TILES_V6_3_CONTRACT_PATH,
        RULES_V6_5_CONTRACT_PATH,
        INVARIANTS_V6_5_CONTRACT_PATH,
        TILES_V6_5_CONTRACT_PATH,
        RULES_V7_0_CONTRACT_PATH,
        INVARIANTS_V7_0_CONTRACT_PATH,
        TILES_V7_0_CONTRACT_PATH,
        RULES_V8_0_CONTRACT_PATH,
        INVARIANTS_V8_0_CONTRACT_PATH,
        TILES_V8_0_CONTRACT_PATH,
        RULES_V8_1_CONTRACT_PATH,
        INVARIANTS_V8_1_CONTRACT_PATH,
        TILES_V8_1_CONTRACT_PATH,
        RULES_V9_0_CONTRACT_PATH,
        INVARIANTS_V9_0_CONTRACT_PATH,
        TILES_V9_0_CONTRACT_PATH,
    ):
        if not req.is_file():
            raise FileNotFoundError(f"Contrat SSOT manquant : {req}")

    rules: dict[str, Any] = json.loads(RULES_CONTRACT_PATH.read_text(encoding="utf-8"))
    invariants: dict[str, Any] = json.loads(INVARIANTS_CONTRACT_PATH.read_text(encoding="utf-8"))
    raw_tiles: dict[str, Any] = json.loads(active_tiles_path.read_text(encoding="utf-8"))

    rules_v64: dict[str, Any] = json.loads(RULES_V6_4_CONTRACT_PATH.read_text(encoding="utf-8"))
    invariants_v64: dict[str, Any] = json.loads(INVARIANTS_V6_4_CONTRACT_PATH.read_text(encoding="utf-8"))
    tiles_v64: dict[str, Any] = json.loads(TILES_V6_4_CONTRACT_PATH.read_text(encoding="utf-8"))
    tiles_v63: dict[str, Any] = json.loads(TILES_V6_3_CONTRACT_PATH.read_text(encoding="utf-8"))

    rules_v65: dict[str, Any] = json.loads(RULES_V6_5_CONTRACT_PATH.read_text(encoding="utf-8"))
    invariants_v65: dict[str, Any] = json.loads(INVARIANTS_V6_5_CONTRACT_PATH.read_text(encoding="utf-8"))
    tiles_v65: dict[str, Any] = json.loads(TILES_V6_5_CONTRACT_PATH.read_text(encoding="utf-8"))

    rules_v70: dict[str, Any] = json.loads(RULES_V7_0_CONTRACT_PATH.read_text(encoding="utf-8"))
    invariants_v70: dict[str, Any] = json.loads(INVARIANTS_V7_0_CONTRACT_PATH.read_text(encoding="utf-8"))
    tiles_v70: dict[str, Any] = json.loads(TILES_V7_0_CONTRACT_PATH.read_text(encoding="utf-8"))

    rules_v80: dict[str, Any] = json.loads(RULES_V8_0_CONTRACT_PATH.read_text(encoding="utf-8"))
    invariants_v80: dict[str, Any] = json.loads(INVARIANTS_V8_0_CONTRACT_PATH.read_text(encoding="utf-8"))
    tiles_v80: dict[str, Any] = json.loads(TILES_V8_0_CONTRACT_PATH.read_text(encoding="utf-8"))

    rules_v81: dict[str, Any] = json.loads(RULES_V8_1_CONTRACT_PATH.read_text(encoding="utf-8"))
    invariants_v81: dict[str, Any] = json.loads(INVARIANTS_V8_1_CONTRACT_PATH.read_text(encoding="utf-8"))
    tiles_v81: dict[str, Any] = json.loads(TILES_V8_1_CONTRACT_PATH.read_text(encoding="utf-8"))

    rules_v90: dict[str, Any] = json.loads(RULES_V9_0_CONTRACT_PATH.read_text(encoding="utf-8"))
    invariants_v90: dict[str, Any] = json.loads(INVARIANTS_V9_0_CONTRACT_PATH.read_text(encoding="utf-8"))
    tiles_v90: dict[str, Any] = json.loads(TILES_V9_0_CONTRACT_PATH.read_text(encoding="utf-8"))

    existing_changelog = _extract_existing_changelog(OUT_DOCS_JS)
    top_changelogs: list[dict[str, Any]] = []
    if isinstance(rules_v90.get("changelog_v9_0"), dict):
        top_changelogs.append(rules_v90["changelog_v9_0"])
    if isinstance(rules_v81.get("changelog_v8_1"), dict):
        top_changelogs.append(rules_v81["changelog_v8_1"])
    if isinstance(rules_v80.get("changelog_v8_0"), dict):
        top_changelogs.append(rules_v80["changelog_v8_0"])
    if isinstance(rules_v70.get("changelog_v7_0"), dict):
        top_changelogs.append(rules_v70["changelog_v7_0"])
    if isinstance(rules_v65.get("changelog_v6_5"), dict):
        top_changelogs.append(rules_v65["changelog_v6_5"])
    if isinstance(rules_v64.get("changelog_v6_4"), dict):
        top_changelogs.append(rules_v64["changelog_v6_4"])

    spec_formelle, catalog_doc, amazonia_js, _tiles = compile_studio_payloads(
        rules,
        invariants,
        raw_tiles,
        existing_changelog,
        extra_top_changelogs=top_changelogs,
        active_rules_for_chassis=rules_v90,
    )
    panels_v6_3_js, panels_meta = compile_panels_v6_3_js(PANELS_DIR, AUTHOR_WORKSPACE_PATH)

    # Archive Studio v6.4
    spec_formelle_v64 = _build_spec_formelle(rules_v64, invariants_v64, tiles_v64)
    catalog_v64 = _build_catalog_json(rules_v64, spec_formelle_v64, tiles_v64)
    canon_v6_4_js, v64_meta = compile_canon_v6_4_js(
        rules_v64,
        invariants_v64,
        tiles_v64,
        tiles_v63,
        spec_formelle_v64,
        AUTHOR_WORKSPACE_V6_4_PATH,
    )

    # Archive Studio v6.5 (sanctuarisée en lecture seule)
    spec_formelle_v65 = _build_spec_formelle(rules_v65, invariants_v65, tiles_v65)
    catalog_v65 = _build_catalog_json(rules_v65, spec_formelle_v65, tiles_v65)
    canon_v6_5_js, v65_meta = compile_canon_v6_5_js(
        rules_v65,
        invariants_v65,
        tiles_v65,
        tiles_v64,
        tiles_v63,
        spec_formelle_v65,
        AUTHOR_WORKSPACE_V6_5_PATH,
    )

    # Archive Studio v7.0 (sanctuarisée en lecture seule)
    spec_formelle_v70 = _build_spec_formelle(rules_v70, invariants_v70, tiles_v70)
    catalog_v70 = _build_catalog_json(rules_v70, spec_formelle_v70, tiles_v70)
    canon_v7_0_js, v70_meta = compile_canon_v7_0_js(
        rules_v70,
        invariants_v70,
        tiles_v70,
        tiles_v65,
        tiles_v64,
        tiles_v63,
        spec_formelle_v70,
        AUTHOR_WORKSPACE_V7_0_PATH,
    )

    # Archive Studio v8.0 (sanctuarisée en lecture seule)
    spec_formelle_v80 = _build_spec_formelle(rules_v80, invariants_v80, tiles_v80)
    catalog_v80 = _build_catalog_json(rules_v80, spec_formelle_v80, tiles_v80)
    canon_v8_0_js, v80_meta = compile_canon_v8_0_js(
        rules_v80,
        invariants_v80,
        tiles_v80,
        tiles_v70,
        tiles_v65,
        tiles_v64,
        tiles_v63,
        spec_formelle_v80,
        AUTHOR_WORKSPACE_V8_0_PATH,
    )

    # Couche Studio active v8.1 (Cœur V8.1 + 30 Tuiles Neutres V8.1-Blanc + Archives v8.0..v6.3)
    spec_formelle_v81 = _build_spec_formelle(rules_v81, invariants_v81, tiles_v81)
    catalog_v81 = _build_catalog_json(rules_v81, spec_formelle_v81, tiles_v81)
    canon_v8_1_js, v81_meta = compile_canon_v8_1_js(
        rules_v81,
        invariants_v81,
        tiles_v81,
        tiles_v80,
        tiles_v70,
        tiles_v65,
        tiles_v64,
        tiles_v63,
        spec_formelle_v81,
        AUTHOR_WORKSPACE_V8_1_PATH,
    )

    spec_formelle_v90 = _build_spec_formelle(rules_v90, invariants_v90, tiles_v90)
    catalog_v90 = _build_catalog_json(rules_v90, spec_formelle_v90, tiles_v90)
    canon_v9_0_js, v90_meta = compile_canon_v9_0_js(
        rules_v90,
        invariants_v90,
        tiles_v90,
        tiles_v81,
        tiles_v80,
        tiles_v70,
        tiles_v65,
        tiles_v64,
        tiles_v63,
        spec_formelle_v90,
        AUTHOR_WORKSPACE_V9_0_PATH,
    )

    # 1. Écriture des artefacts Studio (docs/data/)
    _write_json(OUT_DOCS_SPEC, spec_formelle)
    _write_json(OUT_DOCS_CATALOG, catalog_doc)
    _write_text_lf(OUT_DOCS_JS, amazonia_js)
    _write_text_lf(OUT_DOCS_PANELS_V6_3_JS, panels_v6_3_js)
    _write_json(OUT_DOCS_SPEC_V6_4, spec_formelle_v64)
    _write_json(OUT_DOCS_CATALOG_V6_4, catalog_v64)
    _write_text_lf(OUT_DOCS_CANON_V6_4_JS, canon_v6_4_js)
    _write_json(OUT_DOCS_SPEC_V6_5, spec_formelle_v65)
    _write_json(OUT_DOCS_CATALOG_V6_5, catalog_v65)
    _write_text_lf(OUT_DOCS_CANON_V6_5_JS, canon_v6_5_js)
    _write_json(OUT_DOCS_SPEC_V7_0, spec_formelle_v70)
    _write_json(OUT_DOCS_CATALOG_V7_0, catalog_v70)
    _write_text_lf(OUT_DOCS_CANON_V7_0_JS, canon_v7_0_js)
    _write_json(OUT_DOCS_SPEC_V8_0, spec_formelle_v80)
    _write_json(OUT_DOCS_CATALOG_V8_0, catalog_v80)
    _write_text_lf(OUT_DOCS_CANON_V8_0_JS, canon_v8_0_js)
    _write_json(OUT_DOCS_SPEC_V8_1, spec_formelle_v81)
    _write_json(OUT_DOCS_CATALOG_V8_1, catalog_v81)
    _write_text_lf(OUT_DOCS_CANON_V8_1_JS, canon_v8_1_js)
    _write_json(OUT_DOCS_SPEC_V9_0, spec_formelle_v90)
    _write_json(OUT_DOCS_CATALOG_V9_0, catalog_v90)
    _write_text_lf(OUT_DOCS_CANON_V9_0_JS, canon_v9_0_js)

    # 2. Miroirs data/ et verrou SHA-256 data/studio_lock.json
    _write_json(OUT_DATA_SPEC, spec_formelle)
    _write_json(OUT_DATA_CATALOG, catalog_doc)

    studio_sha256: dict[str, dict[str, object]] = {
        "catalog_v6_0.json": _file_lock_entry(OUT_DOCS_CATALOG),
        "spec_formelle_v6_0.json": _file_lock_entry(OUT_DOCS_SPEC),
        "amazonia_data_v6_0.js": _file_lock_entry(OUT_DOCS_JS),
        "livret_v6_0.js": _file_lock_entry(DOCS_LIVRET_JS),
        "panels_v6_3_data.js": _file_lock_entry(OUT_DOCS_PANELS_V6_3_JS),
        "catalog_v6_4.json": _file_lock_entry(OUT_DOCS_CATALOG_V6_4),
        "spec_formelle_v6_4.json": _file_lock_entry(OUT_DOCS_SPEC_V6_4),
        "canon_v6_4_data.js": _file_lock_entry(OUT_DOCS_CANON_V6_4_JS),
        "catalog_v6_5.json": _file_lock_entry(OUT_DOCS_CATALOG_V6_5),
        "spec_formelle_v6_5.json": _file_lock_entry(OUT_DOCS_SPEC_V6_5),
        "canon_v6_5_data.js": _file_lock_entry(OUT_DOCS_CANON_V6_5_JS),
        "catalog_v7_0.json": _file_lock_entry(OUT_DOCS_CATALOG_V7_0),
        "spec_formelle_v7_0.json": _file_lock_entry(OUT_DOCS_SPEC_V7_0),
        "canon_v7_0_data.js": _file_lock_entry(OUT_DOCS_CANON_V7_0_JS),
        "catalog_v8_0.json": _file_lock_entry(OUT_DOCS_CATALOG_V8_0),
        "spec_formelle_v8_0.json": _file_lock_entry(OUT_DOCS_SPEC_V8_0),
        "canon_v8_0_data.js": _file_lock_entry(OUT_DOCS_CANON_V8_0_JS),
        "catalog_v8_1.json": _file_lock_entry(OUT_DOCS_CATALOG_V8_1),
        "spec_formelle_v8_1.json": _file_lock_entry(OUT_DOCS_SPEC_V8_1),
        "canon_v8_1_data.js": _file_lock_entry(OUT_DOCS_CANON_V8_1_JS),
        "catalog_v9_0.json": _file_lock_entry(OUT_DOCS_CATALOG_V9_0),
        "spec_formelle_v9_0.json": _file_lock_entry(OUT_DOCS_SPEC_V9_0),
        "canon_v9_0_data.js": _file_lock_entry(OUT_DOCS_CANON_V9_0_JS),
    }
    contracts_sha256: dict[str, dict[str, object]] = {
        "rules_canon_v6_2.json": _file_lock_entry(RULES_CONTRACT_PATH),
        "physical_and_edge_invariants.json": _file_lock_entry(INVARIANTS_CONTRACT_PATH),
        active_tiles_path.name: _file_lock_entry(active_tiles_path),
        "rules_canon_v6_4.json": _file_lock_entry(RULES_V6_4_CONTRACT_PATH),
        "physical_and_edge_invariants_v6_4.json": _file_lock_entry(INVARIANTS_V6_4_CONTRACT_PATH),
        "tiles_canon_v6_4.json": _file_lock_entry(TILES_V6_4_CONTRACT_PATH),
        "tiles_canon_v6_3.json": _file_lock_entry(TILES_V6_3_CONTRACT_PATH),
        "rules_canon_v6_5.json": _file_lock_entry(RULES_V6_5_CONTRACT_PATH),
        "physical_and_edge_invariants_v6_5.json": _file_lock_entry(INVARIANTS_V6_5_CONTRACT_PATH),
        "tiles_canon_v6_5.json": _file_lock_entry(TILES_V6_5_CONTRACT_PATH),
        "rules_canon_v7_0.json": _file_lock_entry(RULES_V7_0_CONTRACT_PATH),
        "physical_and_edge_invariants_v7_0.json": _file_lock_entry(INVARIANTS_V7_0_CONTRACT_PATH),
        "tiles_canon_v7_0.json": _file_lock_entry(TILES_V7_0_CONTRACT_PATH),
        "rules_canon_v8_0.json": _file_lock_entry(RULES_V8_0_CONTRACT_PATH),
        "physical_and_edge_invariants_v8_0.json": _file_lock_entry(INVARIANTS_V8_0_CONTRACT_PATH),
        "tiles_canon_v8_0.json": _file_lock_entry(TILES_V8_0_CONTRACT_PATH),
        "rules_canon_v8_1.json": _file_lock_entry(RULES_V8_1_CONTRACT_PATH),
        "physical_and_edge_invariants_v8_1.json": _file_lock_entry(INVARIANTS_V8_1_CONTRACT_PATH),
        "tiles_canon_v8_1.json": _file_lock_entry(TILES_V8_1_CONTRACT_PATH),
        "rules_canon_v9_0.json": _file_lock_entry(RULES_V9_0_CONTRACT_PATH),
        "physical_and_edge_invariants_v9_0.json": _file_lock_entry(INVARIANTS_V9_0_CONTRACT_PATH),
        "tiles_canon_v9_0.json": _file_lock_entry(TILES_V9_0_CONTRACT_PATH),
    }
    for pfile in panels_meta["panel_files"]:
        rel_panel = pfile.relative_to(CONTRACTS_DIR).as_posix()
        contracts_sha256[rel_panel] = _file_lock_entry(pfile)
    if panels_meta["workspace_file"] is not None:
        ws_rel = panels_meta["workspace_file"].relative_to(CONTRACTS_DIR).as_posix()
        contracts_sha256[ws_rel] = _file_lock_entry(panels_meta["workspace_file"])
    if v64_meta["workspace_v6_4_file"] is not None:
        ws64_rel = v64_meta["workspace_v6_4_file"].relative_to(CONTRACTS_DIR).as_posix()
        contracts_sha256[ws64_rel] = _file_lock_entry(v64_meta["workspace_v6_4_file"])
    if v65_meta["workspace_v6_5_file"] is not None:
        ws65_rel = v65_meta["workspace_v6_5_file"].relative_to(CONTRACTS_DIR).as_posix()
        contracts_sha256[ws65_rel] = _file_lock_entry(v65_meta["workspace_v6_5_file"])
    if v70_meta["workspace_v7_0_file"] is not None:
        ws70_rel = v70_meta["workspace_v7_0_file"].relative_to(CONTRACTS_DIR).as_posix()
        contracts_sha256[ws70_rel] = _file_lock_entry(v70_meta["workspace_v7_0_file"])
    if v80_meta["workspace_v8_0_file"] is not None:
        ws80_rel = v80_meta["workspace_v8_0_file"].relative_to(CONTRACTS_DIR).as_posix()
        contracts_sha256[ws80_rel] = _file_lock_entry(v80_meta["workspace_v8_0_file"])
    if v81_meta["workspace_v8_1_file"] is not None:
        ws81_rel = v81_meta["workspace_v8_1_file"].relative_to(CONTRACTS_DIR).as_posix()
        contracts_sha256[ws81_rel] = _file_lock_entry(v81_meta["workspace_v8_1_file"])
    if v90_meta["workspace_v9_0_file"] is not None:
        ws90_rel = v90_meta["workspace_v9_0_file"].relative_to(CONTRACTS_DIR).as_posix()
        contracts_sha256[ws90_rel] = _file_lock_entry(v90_meta["workspace_v9_0_file"])

    lock_payload: dict[str, Any] = {
        "studio_version": "v9.0",
        "schema_version": str(rules_v90["meta"]["schema_version"]),
        "runtime_bundle_version": str(rules_v90["meta"]["schema_version"]),
        "files": studio_sha256,
        "contracts": contracts_sha256,
    }
    _write_json(OUT_STUDIO_LOCK, lock_payload)

    # 3. Construction de data/spec_bundle_v6_0.json (runtime PyPy v9.0 actif & graphe economie_bot 30 tuiles V9.0-Blanc)
    from scripts.tiles_v6_3_schema import adapt_tiles_contract_for_studio

    adapted_v90_tiles = adapt_tiles_contract_for_studio(tiles_v90)
    trigger_codes = rules_v90["supports_fixes"]["piste_gardiens"]["codes_internes"]
    catalogue_bundle = copy.deepcopy(adapted_v90_tiles["tuiles_ciblees"])
    for slot in catalogue_bundle.values():
        for prof in slot["profils"].values():
            prof["economie_bot"] = derive_economie_bot(slot, prof, trigger_codes=trigger_codes)

    fumee = rules_v90["supports_fixes"]["fumee_du_cigare"]
    sac = rules_v90["materiel_fini_reversible"]["sac_opaque_sans_defausse"]
    chassis = rules_v90["chassis_canonique"]

    bundle: dict[str, Any] = {
        "meta": {
            "schema_version": str(rules_v90["meta"]["schema_version"]),
            "source_studio_version": "v9.0",
            "kernel_runtime_status": str(rules_v90["meta"]["kernel_sync_status"]),
            "studio_sha256": studio_sha256,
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
    _write_json(OUT_SPEC_BUNDLE, bundle)

    return {
        "schema_version": bundle["meta"]["schema_version"],
        "studio_schema_version": str(rules_v90["meta"]["schema_version"]),
        "slots": bundle["meta"]["total_emplacements"],
        "profiles": bundle["meta"]["total_profils"],
        "invariants": len(invariants_v90["invariants"]),
        "panels_v6_3": panels_meta["panels_count"],
        "pictograms_v6_3": panels_meta["pictograms_count"],
        "pictograms_v6_4": v64_meta["pictograms_v6_4"],
        "pictograms_v6_5": v65_meta["pictograms_v6_5"],
        "pictograms_v7_0": v70_meta["pictograms_v7_0"],
        "pictograms_v8_0": v80_meta["pictograms_v8_0"],
        "pictograms_v8_1": v81_meta["pictograms_v8_1"],
        "pictograms_v9_0": v90_meta["pictograms_v9_0"],
    }


def main() -> int:
    summary = build_all_artifacts()
    print(
        f"build_studio_artifacts.py : OK (Studio v{summary['studio_schema_version']} · "
        f"Runtime PyPy v{summary['schema_version']}, {summary['slots']} slots, "
        f"{summary['invariants']} invariants, {summary['pictograms_v9_0']} pictos v9.0, "
        f"{summary['pictograms_v8_1']} pictos archive v8.1, {summary['pictograms_v8_0']} pictos archive v8.0, "
        f"{summary['panels_v6_3']} panels archive)"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
