"""Générateur de dossiers d'analyse IA complets & téléchargeables (`exports_ia/`).

Module 100 % stdlib Python (compatible PyPy 3.11 / CPython 3.12), zéro appel API LLM.
Produit deux fichiers complémentaires par campagne (ou suite multi-étapes) :
1. `exports_ia/DOSSIER_IA_<nom>.md` : objectifs, protocole expérimental V8.1,
   questions d'analyse attendues, dictionnaire des métriques et rapport complet.
2. `exports_ia/DONNEES_COMPLETES_<nom>.json` : 100 % des données statistiques et
   contrefactuelles non tronquées (y compris chaque sous-étape d'une suite),
   sans dupliquer les règles complètes que l'auteur joint en pièces jointes Markdown.
"""

from __future__ import annotations

import json
from collections.abc import Mapping, Sequence
from pathlib import Path
from typing import Any

ROOT: Path = Path(__file__).resolve().parent.parent
EXPORTS_IA_DIR: Path = ROOT / "exports_ia"

__all__ = (
    "EXPORTS_IA_DIR",
    "write_ai_analysis_bundle",
)

_STRIPPED_RULE_KEYS: frozenset[str] = frozenset(
    {
        "active_core_rules",
        "tested_tiles_rules",
        "consignes_restitution_auteur",
    }
)

_CORE_METRICS_DICTIONARY: dict[str, Any] = {
    "horizons_de_partie": {
        "ratio_arbres / mean_ed_pct (Horizon Édité)": (
            "Pourcentage moyen d'Arbres survivants à la fin réelle de la partie "
            "(incluant les victoires anticipées T1–T7 par Sommeil du Patron ou Éveil de la Forêt)."
        ),
        "t8h / mean_t8_pct (Horizon Tour 8)": (
            "Pourcentage d'Arbres survivants en prolongeant la partie jusqu'au Tour 8 inclus "
            "(indicateur structurel continu sur la résistance mécanique de la piste)."
        ),
        "cvar20_ratio": (
            "Moyenne exacte des 20 % pires parties (Conditional Value at Risk 20 %) mesurant "
            "la robustesse dans les configurations défavorables."
        ),
        "collapse_0_pct / pct_effondrement": (
            "Pourcentage de parties se terminant avec 0 Arbre debout (défaite totale de la table)."
        ),
        "fins_partie": (
            "Répartition entre fin au Bilan du Tour 8 (`pct_tour_8`), Sommeil du Patron "
            "(`pct_reve_rang_1` / victoires oniriques T1–T7) et Éveil de la Forêt (`pct_reveil_gardiens`)."
        ),
    },
    "protocole_statistique": {
        "394_assises_orientees": (
            "Ensemble exhaustif des 197 compositions chirales légales de 3 à 6 joueurs orientées "
            "selon les deux sens horaires/antihoraires d'influence de voisinage (M..O)."
        ),
        "CRN (Common Random Numbers)": (
            "Appariement strict : table, ordre des Peuples et tirages aléatoires de dés/sac "
            "sont figés à l'identique entre témoin et variante testée pour isoler l'effet causal pur."
        ),
        "CR1 / IC 95 %": (
            "Intervalle de confiance à 95 % calculé sur les moyennes groupées par assise orientée."
        ),
    },
    "bots_joueurs_virtuels": {
        "B0": "Joueur légal aléatoire uniforme (plancher passif sans heuristique ni coordination).",
        "B1": "Bot tactique local myope (optimise son propre rayon sans coordination sous paravent).",
        "B2": "Référence coopérative muette sous paravent (signalisation silencieuse réglementaire + prédiction des intentions alliées).",
        "B_COURSE": "Posture B2 orientée course rapide vers une victoire anticipée (Sommeil / Éveil).",
        "B_PREPA": "Posture B2 orientée défense longue durée et préparation du Bilan au Tour 8.",
        "B2_OPEN": "Plafond théorique à paravents ouverts : même compétence tactique que B2 mais avec information parfaite entre joueurs (mesure le coût pur du secret sous paravent).",
        "B3": "Planificateur par recherche arborescente en information imparfaite (IS-MCTS / déterminisations) mesurant la profondeur stratégique exploitable.",
    },
    "audit_simplicite_legerete": {
        "mean_phys_per_game": "Gestes physiques moyens par partie (pions, jetons, dés, cartes manipulés sur la table).",
        "mean_dec_per_game": "Nombre moyen de décisions actives demandées aux joueurs sur la partie.",
        "trigger_rate_games_pct": "Pourcentage de parties où la règle ou le mécanisme se déclenche au moins une fois.",
        "trigger_events_per_game": "Fréquence moyenne de déclenchement du mécanisme par partie.",
        "norm_entropy": "Entropie normalisée de Shannon [0..1] des choix légaux à ce point de décision (1 = choix équilibrés, 0 = choix figé).",
        "true_dilemma_pct": "Part des décisions où ≥ 2 familles d'action crédibles restent à moins de 12 centi-arbres d'écart selon les rollouts.",
        "rail_pct": "Part des décisions contraintes à 1 seule famille d'intention viable (« sur rail »).",
        "rollout_stakes_ct": "Écart moyen d'espérance (en centi-arbres) entre la meilleure option et la suivante au point de décision.",
        "quadrant": (
            "Q1_COEUR_ESSENTIEL (fréquent & riche) ; Q2_CANDIDAT_SIMPLIFICATION (fréquent mais coûteux/faible dilemme) ; "
            "Q3_NICHE_A_JUSTIFIER (rare mais fort dilemme) ; Q4_CANDIDAT_SUPPRESSION_OU_FUSION (rare & faible enjeu)."
        ),
        "causal_ablations": "Contrefactuels appariés CRN (S01..S16) mesurant Δ Survie éditée, Δ T8, Δ Gestes physiques et Δ Décisions lors du retrait ou de la fusion d'une règle.",
    },
    "audit_difficulte_patron": {
        "cut_conditions_conservation": (
            "Partition comptable exacte à 100 % des Arbres abattus : somme(by_origin) == trees_raw_total == somme(by_cause)."
        ),
        "by_origin": (
            "Origine exacte de la machine fautive : PARAVENT_JOUEUR (choisie au min 2d6), "
            "BONUS_MAX2D6 (tirage bonus garanti Temps 1b/1c), PATRON (inspection Acte 2 ou frappe jumelée Acte 3)."
        ),
        "by_cause": (
            "Cause tactique racine mutuellement exclusive : C1_BALAYAGE_MULTI_FRAPPES, C2_SURCHARGE_SEUIL_PLUS_1, "
            "C3_DEBORDEMENT_VOISIN, C4_REVERS_OU_MARCHE_ARRIERE, C5_SOUS_EFFECTIF_PARTIEL, C6_PARCELLE_OUVERTE_0_DEF."
        ),
        "defensive_shields": (
            "Efficacité des 7 boucliers : Parades Défenseurs, Parades Essaim, Piège perso, Croc, "
            "2es frappes sauvées grâce au Piège/Croc, Étouffement Rêves, Sabotages/Duels/Harcèlements et Repousse finale."
        ),
        "patron_autopsy": (
            "Bilan comparé du Patron en Acte 2 (inspections T2–T5) vs Acte 3 (T6–T8 jumelé avec Abatteuse+Bulldozer sur la même colonne) : étouffements, pièges cassant les combos, percées, arbres et démontages."
        ),
        "outcome_buckets": (
            "Profils contrastés entre parties à SURVIE_HAUTE (>= 45 % d'Arbres), ZONE_MEDIANE et EFFONDREMENT_0 (0 Arbre)."
        ),
    },
    "referentiel_multicritere": {
        "referentiel_v80": "Audit complet des critères V8.1, postures B2/B_COURSE/B_PREPA, 5 ablations chirurgicales, 3 sondes §5 et Pré-Chantier Tuiles.",
        "paravent_coordination": "Comparatif apparié CRN des 5 régimes d'information/coordination (A aveugle, C1_SILO, C1_PUBLIC, C2 référence muette, B paravents ouverts).",
        "strategic_agency": "Largeur de palette dans l'instant et influence individuelle sur parties jumelles à 7 boussoles stratégiques sur les 6 sièges.",
        "forks": "Micro-forks causaux sans biais placebo aux Tours 2 et 3 (`C_prive`, `Delta_V`, corrélation CRN `rho_delta`).",
    },
}


def _clean_digest_payload(payload: Mapping[str, Any]) -> dict[str, Any]:
    """Retire les copies redondantes de règles détaillées pour alléger le JSON d'analyse."""
    return {
        str(k): v
        for k, v in payload.items()
        if str(k) not in _STRIPPED_RULE_KEYS
    }


def _detect_analysis_questions(
    digest: Mapping[str, Any],
    stage_digests: Sequence[tuple[str, Mapping[str, Any]]] | None = None,
) -> list[str]:
    keys_present: set[str] = {str(k) for k in digest}
    if stage_digests:
        for _st_name, st_d in stage_digests:
            keys_present.update(str(k) for k in st_d)

    questions: list[str] = [
        (
            "Dresse d'abord une synthèse décisionnelle en français naturel de jeu de société "
            "(avec intervalles de confiance à 95 % et distinction Horizon Édité vs Horizon Tour 8) "
            "en croisant ces résultats avec les règles V8.1 jointes."
        )
    ]

    if "simplicity_audit" in keys_present:
        questions.extend(
            [
                (
                    "Charge ergonomique par étape : quelles étapes (1 à 6) concentrent le plus "
                    "de gestes physiques et de micro-décisions par partie ?"
                ),
                (
                    "Arbitrage complexité vs richesse des 18 règles : identifie les règles situées en "
                    "`Q2_CANDIDAT_SIMPLIFICATION` (fréquentes mais lourdes / à faible taux de vrais dilemmes "
                    "ou faible enjeu rollout) à alléger en priorité, et les règles en "
                    "`Q4_CANDIDAT_SUPPRESSION_OU_FUSION` (rares et peu structurantes) à supprimer ou fusionner."
                ),
                (
                    "Contrefactuels causaux CRN (`S01..S16`) : quelles ablations/simplifications économisent "
                    "le plus de gestes physiques et de décisions tout en laissant intacts (ou en améliorant) "
                    "la survie éditée, le pire quintile et l'équilibre des fins ?"
                ),
            ]
        )

    if "difficulty_audit" in keys_present:
        questions.extend(
            [
                (
                    "Anatomie des pertes d'arbres : quelles origines de machines (`PARAVENT_JOUEUR`, "
                    "`BONUS_MAX2D6`, `PATRON`) et quelles causes tactiques racines (`C1..C6`), colonnes (1→6), "
                    "parcelles (p1→p5) et Actes (1/2/3) expliquent la majorité des coupes d'arbres et coupes rases ?"
                ),
                (
                    "Protection des Défenseurs : quel est l'apport réel des 7 boucliers (Parades pures, "
                    "Parades Essaim, Piège perso, Croc et % de 2es frappes sauvées, Étouffement Rêves, "
                    "Sabotages, Repousse), qu'est-ce qui distingue les parties `SURVIE_HAUTE` des `EFFONDREMENT_0`, "
                    "et quelle part de difficulté relève de la compétence/information (`B0 → B1 → B2 → B2_OPEN → B3`) ?"
                ),
                (
                    "Autopsie du Patron & leviers § 6 : comment se compare l'efficacité du Patron entre "
                    "Acte 2 et Acte 3 jumelé (combos cassés par Piège/Croc/Rêve, démontages), et quel calibrage "
                    "parmi les 5 leviers CRN (`L1..L5`) rapproche le mieux la survie de la cible 50 % à blanc ?"
                ),
            ]
        )

    if any(
        k in keys_present
        for k in ("referentiel_v80", "paravent_coordination", "strategic_agency", "forks")
    ):
        questions.extend(
            [
                (
                    "Évaluation multicritère V8.1 : évalue la tenue des critères de référence (survie éditée, "
                    "CVaR_20 %, équilibre Sommeil/Éveil/Tour 8, taux d'effondrement, charge mentale, équité "
                    "chiralité/6 Peuples), l'impact des postures (`B2`/`B_COURSE`/`B_PREPA`), les 5 ablations "
                    "chirurgicales, les 3 sondes § 5 et les marges de manœuvre du Pré-Chantier Tuiles."
                ),
                (
                    "Coordination sous paravent, agentivité & micro-forks : vérifie la hiérarchie des 5 régimes "
                    "(`A < C1_SILO < C1_PUBLIC < C2 < B`), la valeur de la signalisation silencieuse pure, la "
                    "largeur de palette et le pouvoir d'orientation des 7 boussoles par Peuple, ainsi que "
                    "l'intérêt décisionnel net mesuré par les micro-forks causaux Tours 2–3 (`C_prive`, `Delta_V`, `rho_delta`)."
                ),
            ]
        )

    return questions


def write_ai_analysis_bundle(
    *,
    campaign_name: str,
    manifest: Mapping[str, Any],
    digest: Mapping[str, Any],
    report_markdown: str,
    out_dir: Path | None = None,
    stage_digests: Sequence[tuple[str, Mapping[str, Any]]] | None = None,
    stage_markdowns: Sequence[tuple[str, str]] | None = None,
) -> tuple[Path, Path]:
    """Écrit le duo complet pour analyse IA (`DOSSIER_IA_<nom>.md` + `DONNEES_COMPLETES_<nom>.json`)."""
    target_dir = out_dir if out_dir is not None else EXPORTS_IA_DIR
    target_dir.mkdir(parents=True, exist_ok=True)

    slug = campaign_name.strip()
    clean_results = _clean_digest_payload(digest)
    clean_stages: dict[str, dict[str, Any]] = {}
    if stage_digests:
        for st_name, st_digest in stage_digests:
            clean_stages[str(st_name)] = _clean_digest_payload(st_digest)

    description = str(manifest.get("description") or digest.get("description") or slug).strip()
    generated_at = str(digest.get("generated_at_utc") or "").strip()
    analysis_questions = _detect_analysis_questions(digest, stage_digests)

    rules_preset_s = str(manifest.get("rules_preset") or "V9_0").upper()
    is_v90 = rules_preset_s == "V9_0"
    rules_ver = "9.0.0" if is_v90 else ("8.1.0" if rules_preset_s == "V8_1" else "8.0.0")
    exp_attachments = (
        [
            "docs/sources_v9/regles_coeur_v9_0.md",
            "docs/sources_v9/referentiel_evaluation_v9_0.md",
        ]
        if is_v90
        else [
            "docs/sources_v8/regles_coeur_v8_1.md",
            "docs/sources_v8/referentiel_evaluation_v8_1.md",
        ]
    )
    campaign_brief: dict[str, Any] = {
        "campaign_name": slug,
        "description": description,
        "generated_at_utc": generated_at,
        "rules_version": rules_ver,
        "rules_preset": rules_preset_s,
        "expected_rules_attachments": exp_attachments,
        "experimental_protocol": {
            "chassis": "P5_12233 (1-2-2-3-3), départ Bulldozer P2 / Abatteuse P3",
            "tiles_mode": "Mode 4 ALL_NEUTRE (30 emplacements sans texte recto, icônes & Repousses conservées)",
            "tables": "394 assises orientées (197 paires chirales de 3 à 6 joueurs)",
            "dual_horizon": (
                "Horizon Édité (fin réelle T1–T7) vs Horizon Tour 7 (prolongation mécanique T7)"
                if is_v90
                else "Horizon Édité (fin réelle T1–T8) vs Horizon Tour 8 (prolongation mécanique T8)"
            ),
            "paired_design": "CRN (graines/dés/sac appariés) & intervalles de confiance à 95 % groupés par assise (CR1)",
        },
        "analysis_questions": analysis_questions,
    }

    md_filename = f"DOSSIER_IA_{slug}.md"
    json_filename = f"DONNEES_COMPLETES_{slug}.json"
    md_path = target_dir / md_filename
    json_path = target_dir / json_filename

    json_payload: dict[str, Any] = {
        "schema_version": rules_ver,
        "bundle_format": "amazonia_ai_analysis_bundle_v1",
        "campaign_name": slug,
        "generated_at_utc": generated_at,
        "campaign_brief": campaign_brief,
        "metrics_dictionary": _CORE_METRICS_DICTIONARY,
        "manifest": dict(manifest),
        "results": clean_results,
    }
    if clean_stages:
        json_payload["stages_full_results"] = clean_stages

    json_text = json.dumps(json_payload, indent=2, ensure_ascii=False) + "\n"
    json_path.write_text(json_text, encoding="utf-8", newline="\n")

    md_lines: list[str] = [
        f"# Dossier d'Analyse IA — Campagne `{slug}` (`{rules_preset_s}`)",
        "",
        "## Pièces jointes recommandées pour l'IA analyste",
        f"- **`{exp_attachments[0]}`** (règles complètes du Cœur {rules_preset_s})",
        f"- **`{exp_attachments[1]}`** (critères d'évaluation & cibles {rules_preset_s})",
        f"- **`{json_filename}`** (100 % des données brutes agrégées non tronquées de cette campagne)",
        "",
        "## 1. Objectif & Protocole de la campagne",
        f"- **Identifiant** : `{slug}`",
        f"- **Description** : {description}",
        f"- **Généré (UTC)** : `{generated_at}`",
        f"- **Socle de règles** : `{campaign_brief['rules_preset']}` (`{campaign_brief['rules_version']}`)",
        "- **Châssis & Tuiles** : `P5_12233` (`1-2-2-3-3`, Bulldozer P2 / Abatteuse P3), `Mode 4 ALL_NEUTRE` (icônes et Repousses conservées, zéro texte recto).",
        (
            "- **Plan statistique** : `394` assises orientées (`197` paires chirales 3J–6J), Double Horizon (Édité vs Tour 7), appariement strict CRN et IC 95 % groupés par assise."
            if is_v90
            else "- **Plan statistique** : `394` assises orientées (`197` paires chirales 3J–6J), Double Horizon (Édité vs Tour 8), appariement strict CRN et IC 95 % groupés par assise."
        ),
        "",
        "## 2. Questions d'analyse attendues",
    ]
    for idx, q in enumerate(analysis_questions, start=1):
        md_lines.append(f"{idx}. {q}")
    md_lines.extend(["", "## 3. Dictionnaire rapide des métriques & bots"])
    for sec_name, sec_map in _CORE_METRICS_DICTIONARY.items():
        md_lines.append(f"### `{sec_name}`")
        if isinstance(sec_map, Mapping):
            for mk, mv in sec_map.items():
                md_lines.append(f"- **`{mk}`** : {mv}")
        md_lines.append("")

    md_lines.extend(
        [
            "---",
            "",
            "## 4. Rapport quantitatif complet",
            "",
            report_markdown.strip(),
            "",
        ]
    )

    if stage_markdowns:
        md_lines.extend(["---", "", "## 5. Détail complet par étape", ""])
        for st_name, st_md in stage_markdowns:
            stripped_st = st_md.strip()
            if not stripped_st:
                continue
            md_lines.extend(
                [
                    f"### Étape — `{st_name}`",
                    "",
                    stripped_st,
                    "",
                ]
            )

    md_path.write_text("\n".join(md_lines).rstrip() + "\n", encoding="utf-8", newline="\n")
    return md_path, json_path
