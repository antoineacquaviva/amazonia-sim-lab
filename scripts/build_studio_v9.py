"""Compilateur deterministe du Studio visuel V9 (docs/data/studio_bundle_v9.js)."""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from engine import (
    ALL_394_ORIENTED_ASSISES,
    DIFFICULTY_SPECS,
    FACE_DOTATIONS,
    MATRICE_PAIRES,
    ORDER_FAMILIES,
    PISTE_TACTIQUES,
    frontier_slots_of_assise,
    is_horaire_assise,
)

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
    "DECOUVERTE": "Découverte (Face 1, pos. 1-2)",
    "NORMAL": "Normal (Face 1, pos. 2-3)",
    "TENDU": "Tendu (Face 2, pos. 1-2)",
    "EXPERT": "Expert (Face 2, pos. 2-3)",
}


def _load_optional_studio_metrics(
    metrics_path: Path,
) -> tuple[
    dict[str, Any],
    dict[str, Any],
    dict[str, Any] | None,
    dict[str, Any] | None,
    list[dict[str, Any]],
]:
    if not metrics_path.is_file():
        return {}, {}, None, None, []
    raw = json.loads(metrics_path.read_text(encoding="utf-8"))
    if not isinstance(raw, dict):
        return {}, {}, None, None, []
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
    return profiles, frontiers, summary_out, exp_out, top_syn_out


def build_studio_payload(root: Path = ROOT) -> dict[str, Any]:
    catalog_path = root / "contracts" / "tiles_candidates_v9.json"
    livret_path = root / "docs" / "sources_v9" / "livret_regles_coeur.md"
    metrics_path = root / "data" / "studio_metrics_v9.json"

    catalog = json.loads(catalog_path.read_text(encoding="utf-8"))
    livret_md = livret_path.read_text(encoding="utf-8").replace("\r\n", "\n")
    (
        metrics_by_key,
        frontier_duels,
        baseline_summary,
        experience_summary,
        top_synergies_any_frontier,
    ) = _load_optional_studio_metrics(metrics_path)

    tiles_out: list[dict[str, Any]] = []
    for tile in catalog["tiles"]:
        t_copy = dict(tile)
        prof_list: list[dict[str, Any]] = []
        for prof in tile["profiles"]:
            p_copy = dict(prof)
            key_short = f"{tile['tile_id']}:{prof['profile_id']}"
            eff_key = str(prof["effect_key"])
            if key_short in metrics_by_key:
                p_copy["metrics"] = metrics_by_key[key_short]
            elif eff_key in metrics_by_key:
                p_copy["metrics"] = metrics_by_key[eff_key]
            prof_list.append(p_copy)
        t_copy["profiles"] = prof_list
        tiles_out.append(t_copy)

    frontiers_out: list[dict[str, Any]] = []
    for fr in catalog["frontiers"]:
        fr_copy = dict(fr)
        fid = str(fr["frontier_id"])
        fr_copy["duels_matrix"] = frontier_duels.get(fid) if frontier_duels else None
        frontiers_out.append(fr_copy)

    assises_out: list[dict[str, Any]] = []
    for a in ALL_394_ORIENTED_ASSISES:
        assises_out.append(
            {
                "index": a.index,
                "pair_id": a.pair_id,
                "orientation": a.orientation,
                "is_horaire": is_horaire_assise(a.peuples),
                "n_players": a.n_players,
                "key": a.key,
                "mirror_key": a.mirror_key,
                "dihedral_key": a.dihedral_key,
                "composition_key": a.composition_key,
                "peuples": list(a.peuples),
                "nb_animaux": a.nb_animaux,
                "nb_oniriques": a.nb_oniriques,
                "has_insectes": a.has_insectes,
                "frontier_slots": list(frontier_slots_of_assise(a.peuples)),
            }
        )

    difficulties = [
        {
            "id": diff_id,
            "label": DIFFICULTY_LABELS[diff_id],
            "face": face,
            "dotation": list(FACE_DOTATIONS[face]),
            "start_bull_pos": sb,
            "start_abat_pos": sa,
        }
        for diff_id, (face, sb, sa) in DIFFICULTY_SPECS.items()
    ]

    piste_tactiques = [
        {"col": col, "recto": tac0, "verso": tac1}
        for col, (tac0, tac1) in sorted(PISTE_TACTIQUES.items())
    ]

    return {
        "schema_version": catalog["schema_version"],
        "updated_at": catalog["updated_at"],
        "scanner_protocol": catalog["scanner_protocol"],
        "metrics_loaded": bool(metrics_by_key),
        "baseline_summary": baseline_summary,
        "experience_summary": experience_summary,
        "top_synergies_any_frontier": top_synergies_any_frontier,
        "order_families": list(ORDER_FAMILIES),
        "peuples_meta": PEUPLES_META,
        "matrice_paires": MATRICE_PAIRES,
        "difficulties": difficulties,
        "piste_tactiques": piste_tactiques,
        "lots": catalog["lots"],
        "frontiers": frontiers_out,
        "tiles": tiles_out,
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
