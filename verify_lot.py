"""Garde-fou local de validation de lot pour amazonia-sim-lab (Windows 11 & Ubuntu Linux)."""

from __future__ import annotations

import ast
import contextlib
import hashlib
import inspect
import io
import json
import os
import re
import shutil
import subprocess
import sys
import textwrap
import threading
import time
from collections.abc import Mapping
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent
CONTRACTS_DIR = ROOT / "contracts"
LOCKS_FILE = CONTRACTS_DIR / "kernel_locks.sha256"
SOCLE_V9_0_LOCKS_FILE = CONTRACTS_DIR / "v9_0_socle_locks.sha256"
RULES_CANON_V9_0_FILE = CONTRACTS_DIR / "rules_canon_v9_0.json"
INVARIANTS_V9_0_FILE = CONTRACTS_DIR / "physical_and_edge_invariants_v9_0.json"
TILES_CANON_V9_0_FILE = CONTRACTS_DIR / "tiles_canon_v9_0.json"
TILES_CANON_V9_0_SCHEMA_FILE = CONTRACTS_DIR / "tiles_canon_v9_0.schema.json"
RETIRED_TERMS_FILE = CONTRACTS_DIR / "termes_retires.json"
EFFECTS_DIR = ROOT / "engine" / "effects"
PYPROJECT_FILE = ROOT / "pyproject.toml"
SPEC_BUNDLE_FILE = ROOT / "data" / "spec_bundle_v6_0.json"
UPPER_CASE_RE = re.compile(r"^[A-Z][A-Z0-9_]*$")

_SKIP_DIRS: frozenset[str] = frozenset(
    {".git", ".venv", ".tmp_runs", "__pycache__", ".pytest_cache", ".ruff_cache", "archive"}
)
_FORBIDDEN_LLM_MODULES: tuple[str, ...] = (
    "google.genai",
    "google.generativeai",
    "google_genai",
    "vertexai",
)
_FORBIDDEN_GOOGLE_SUBMODULES: frozenset[str] = frozenset({"genai", "generativeai"})
_FORBIDDEN_API_KEY_TOKEN: str = "GEMINI_API_KEY"
_FORBIDDEN_PACKAGES: tuple[str, ...] = (
    "google-genai",
    "google-generativeai",
    "google-cloud-aiplatform",
)

# Linter structurel des tuiles (I07 : ZÉRO comptage de mots, de phrases ni de conditions)
_FACE_LABEL_RE = re.compile(
    r"^\s*(?:Face\s+[12]|Enraciné|En\s+Parade|En\s+Migration)\s*:\s*",
    re.IGNORECASE,
)
_HTML_TAG_RE = re.compile(r"<[^>]+>")
_BR_SPLIT_RE = re.compile(r"<br\s*/?>", re.IGNORECASE)
_STEP_CODE_RE = re.compile(r"\b[1-6]\.[0-3]\b")
_INSECT_LEXICON_RE = re.compile(r"(?i)\b(?:insectes?|nids?|essaims?|migrations?)\b")
_GARDIEN_LEXICON_RE = re.compile(r"(?i)\b(?:gardiens?|éveil|encoches?|résonance)\b")

_I_LISIERE_SLOTS: frozenset[str] = frozenset(
    {"G13", "G14", "G15", "R6", "R10", "M1", "M2", "M3", "M4", "M5"}
)
_A0_AUTONOMOUS_SLOTS: frozenset[str] = frozenset({"R1", "R2", "R6", "R10", "M4", "M5"})
_BANNED_TILE_TERMS: tuple[str, ...] = (
    "paquet",
    "carte Machine",
    "cartes Machine",
    "carte Sabotage",
    "cartes Sabotage",
    "non rasée",
    "hors Ratissage",
    "sans Piège",
    "sous sa tuile",
    "Embuscade",
    "armer",
    "Apprentissage",
    "Cerveau",
    "Bug",
    "Colonie",
    "case Furtivité",
    "Défenseur d'ajustement",
    "Défenseur d’ajustement",
    "pour ce tour",
    "jusqu'à la fin du tour",
    "jusqu’à la fin du tour",
)


def _is_immutable_expr(node: ast.AST | None) -> bool:
    if node is None:
        return True
    if isinstance(node, ast.Constant):
        return True
    if isinstance(node, ast.Tuple):
        return all(_is_immutable_expr(elt) for elt in node.elts)
    if isinstance(node, ast.UnaryOp) and isinstance(node.op, (ast.UAdd, ast.USub, ast.Invert)):
        return _is_immutable_expr(node.operand)
    if isinstance(node, ast.BinOp):
        return _is_immutable_expr(node.left) and _is_immutable_expr(node.right)
    if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id == "frozenset":
        return all(_is_immutable_expr(arg) for arg in node.args)
    return False


class EffectModuleVisitor(ast.NodeVisitor):
    """Visiteur AST vérifiant les contraintes stateless de engine/effects/."""

    def __init__(self, filename: str) -> None:
        self.filename = filename
        self.errors: list[str] = []

    def visit_Attribute(self, node: ast.Attribute) -> None:
        if node.attr == "_buf":
            self.errors.append(f"{self.filename}:{node.lineno}: accès interdit à l'attribut '_buf'")
        self.generic_visit(node)

    def visit_Import(self, node: ast.Import) -> None:
        for alias in node.names:
            if alias.name == "random" or alias.name.startswith("random."):
                self.errors.append(f"{self.filename}:{node.lineno}: import 'random' interdit")
        self.generic_visit(node)

    def visit_ImportFrom(self, node: ast.ImportFrom) -> None:
        if node.module == "random" or (node.module is not None and node.module.startswith("random.")):
            self.errors.append(f"{self.filename}:{node.lineno}: import depuis 'random' interdit")
        self.generic_visit(node)

    def check_module(self, tree: ast.Module) -> None:
        for stmt in tree.body:
            if isinstance(stmt, ast.Assign):
                self._check_global_assign(stmt.targets, stmt.value, stmt.lineno)
            elif isinstance(stmt, ast.AnnAssign):
                self._check_global_assign([stmt.target], stmt.value, stmt.lineno)
            elif isinstance(stmt, ast.AugAssign):
                self.errors.append(
                    f"{self.filename}:{stmt.lineno}: affectation globale mutable interdite"
                )
        self.visit(tree)

    def _check_global_assign(
        self, targets: list[ast.expr], value: ast.expr | None, lineno: int
    ) -> None:
        for target in targets:
            if not isinstance(target, ast.Name):
                self.errors.append(
                    f"{self.filename}:{lineno}: affectation globale non-simple interdite"
                )
                continue
            name = target.id
            if name == "__all__":
                continue
            if not UPPER_CASE_RE.match(name):
                self.errors.append(
                    f"{self.filename}:{lineno}: variable globale '{name}' interdite "
                    "(seules les constantes UPPER_CASE immuables sont autorisées)"
                )
                continue
            if not _is_immutable_expr(value):
                self.errors.append(
                    f"{self.filename}:{lineno}: constante '{name}' doit être immuable"
                )


def check_effect_source(source: str, filename: str = "<string>") -> list[str]:
    """Analyse une source Python d'effet et retourne la liste des violations."""
    tree = ast.parse(source, filename=filename)
    visitor = EffectModuleVisitor(filename)
    visitor.check_module(tree)
    return visitor.errors


def _is_forbidden_llm_module(mod_name: str) -> bool:
    return any(
        mod_name == forbidden or mod_name.startswith(forbidden + ".")
        for forbidden in _FORBIDDEN_LLM_MODULES
    )


def check_zero_llm_api_source(source: str, filename: str = "<string>") -> list[str]:
    """Vérifie qu'une source Python n'importe aucun SDK LLM payant ni ne lit la clé API Gemini."""
    tree = ast.parse(source, filename=filename)
    errors: list[str] = []

    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                if _is_forbidden_llm_module(alias.name):
                    errors.append(
                        f"{filename}:{node.lineno}: import SDK LLM payant interdit ('{alias.name}')"
                    )
        elif isinstance(node, ast.ImportFrom):
            mod = node.module or ""
            if _is_forbidden_llm_module(mod):
                errors.append(
                    f"{filename}:{node.lineno}: import SDK LLM payant interdit ('{mod}')"
                )
            elif mod == "google":
                for alias in node.names:
                    if alias.name in _FORBIDDEN_GOOGLE_SUBMODULES:
                        errors.append(
                            f"{filename}:{node.lineno}: import 'google.{alias.name}' interdit"
                        )
        elif isinstance(node, ast.Name) and node.id == _FORBIDDEN_API_KEY_TOKEN:
            errors.append(
                f"{filename}:{node.lineno}: référence interdite à '{_FORBIDDEN_API_KEY_TOKEN}'"
            )
        elif isinstance(node, ast.Attribute) and node.attr == _FORBIDDEN_API_KEY_TOKEN:
            errors.append(
                f"{filename}:{node.lineno}: attribut interdit '{_FORBIDDEN_API_KEY_TOKEN}'"
            )
        elif (
            isinstance(node, ast.Constant)
            and isinstance(node.value, str)
            and _FORBIDDEN_API_KEY_TOKEN in node.value
        ):
            errors.append(
                f"{filename}:{node.lineno}: chaîne interdite contenant '{_FORBIDDEN_API_KEY_TOKEN}'"
            )

    return errors


def _verify_sha256_lock_file(lock_file: Path) -> int:
    """Vérifie toutes les empreintes SHA-256 déclarées dans un fichier de verrouillage."""
    if not lock_file.exists():
        raise FileNotFoundError(f"Fichier de verrouillage manquant : {lock_file}")
    lines = [
        line.strip()
        for line in lock_file.read_text(encoding="utf-8").splitlines()
        if line.strip() and not line.strip().startswith("#")
    ]
    for line in lines:
        parts = line.split(maxsplit=1)
        if len(parts) != 2:
            raise ValueError(f"Ligne invalide dans {lock_file.name} : {line}")
        expected_hash, rel_path = parts[0].lower(), parts[1].strip().lstrip("*")
        target = ROOT / rel_path
        if not target.exists():
            raise FileNotFoundError(f"Fichier verrouillé absent : {rel_path}")
        actual_hash = hashlib.sha256(target.read_bytes()).hexdigest().lower()
        if actual_hash != expected_hash:
            raise RuntimeError(
                f"VIOLATION {lock_file.name} sur {rel_path}: "
                f"attendu {expected_hash}, obtenu {actual_hash}"
            )
    return len(lines)


def verify_kernel_locks() -> None:
    """Vérifie les empreintes SHA-256 du noyau (`kernel_locks.sha256`) et du socle v9.0."""
    n_kernel = _verify_sha256_lock_file(LOCKS_FILE)
    n_socle_90 = _verify_sha256_lock_file(SOCLE_V9_0_LOCKS_FILE)
    print(
        f"[1/10] kernel_locks.sha256 ({n_kernel} fichiers noyau v9.0) + "
        f"v9_0_socle_locks.sha256 ({n_socle_90} contrats SSOT v9.0 scellés) : OK"
    )


def verify_effects_ast() -> None:
    """Vérifie par AST tous les modules Python dans engine/effects/."""
    py_files = sorted(EFFECTS_DIR.rglob("*.py"))
    all_errors: list[str] = []
    for py_file in py_files:
        source = py_file.read_text(encoding="utf-8")
        rel = py_file.relative_to(ROOT).as_posix()
        all_errors.extend(check_effect_source(source, rel))
    if all_errors:
        raise RuntimeError("Erreurs AST dans engine/effects/ :\n" + "\n".join(all_errors))
    print(f"[2/10] AST engine/effects/ ({len(py_files)} fichiers) : OK")


def verify_zero_llm_api_billing() -> None:
    """Échoue immédiatement si un fichier Python ou pyproject.toml référence une API LLM payante."""
    all_errors: list[str] = []
    scanned_py = 0

    for py_file in sorted(ROOT.rglob("*.py")):
        if any(part in _SKIP_DIRS for part in py_file.parts):
            continue
        if py_file.resolve() == Path(__file__).resolve():
            continue
        scanned_py += 1
        rel = py_file.relative_to(ROOT).as_posix()
        source = py_file.read_text(encoding="utf-8")
        all_errors.extend(check_zero_llm_api_source(source, rel))

    if PYPROJECT_FILE.exists():
        pyproject_txt = PYPROJECT_FILE.read_text(encoding="utf-8").lower()
        for pkg in _FORBIDDEN_PACKAGES:
            if pkg in pyproject_txt:
                all_errors.append(f"pyproject.toml: dépendance LLM payante interdite ('{pkg}')")

    if all_errors:
        raise RuntimeError(
            "VIOLATION Zéro-Facturation API LLM :\n" + "\n".join(all_errors)
        )
    print(f"[3/10] Garde Zéro-API-LLM ({scanned_py} fichiers Python) : OK")


def lint_tiles_canon_dict(
    tiles_map: Mapping[str, Mapping[str, Any]],
    *,
    source_label: str = "catalogue",
    require_engine_sync_status: bool = False,
) -> list[str]:
    """Linter éditorial et mécanique strict sur un dictionnaire de tuiles Canon 0."""
    errors: list[str] = []
    expected_slots = (
        {f"G{i}" for i in range(1, 16)}
        | {f"R{i}" for i in range(1, 11)}
        | {f"M{i}" for i in range(1, 6)}
    )
    actual_slots = set(tiles_map.keys())
    if actual_slots != expected_slots:
        missing = sorted(expected_slots - actual_slots)
        extra = sorted(actual_slots - expected_slots)
        errors.append(
            f"{source_label}: ensemble d'emplacements invalide (manquants={missing}, en trop={extra})"
        )

    for slot_id, slot in sorted(tiles_map.items()):
        couple = {str(p) for p in (slot.get("couple") or [])}
        has_i = "I" in couple
        if has_i and slot_id not in _I_LISIERE_SLOTS:
            errors.append(f"{source_label}.{slot_id}: couple contient 'I' hors des 10 tuiles I")
        if not has_i and slot_id in _I_LISIERE_SLOTS:
            errors.append(f"{source_label}.{slot_id}: lisière I attendue mais couple={sorted(couple)}")

        profils = slot.get("profils")
        if not isinstance(profils, Mapping) or not profils:
            errors.append(f"{source_label}.{slot_id}: aucun profil défini")
            continue

        for prof_key, prof in profils.items():
            label = f"{source_label}.{slot_id}:{prof_key}"
            if require_engine_sync_status:
                sync_status = prof.get("engine_sync_status")
                if sync_status != "ACTIVE_VERIFIED":
                    errors.append(
                        f"{label}: engine_sync_status doit valoir 'ACTIVE_VERIFIED' "
                        f"(obtenu {sync_status!r} — 0 tuile PENDING tolérée)"
                    )

            raw_text = str(prof.get("texte", "")).strip()
            if not raw_text:
                errors.append(f"{label}: champ 'texte' vide")
                continue

            parts = [p.strip() for p in _BR_SPLIT_RE.split(raw_text) if p.strip()]
            for face_idx, part in enumerate(parts, start=1):
                no_html = _HTML_TAG_RE.sub("", part).strip()
                clean = _FACE_LABEL_RE.sub("", no_html).strip()

                # Invariant I07 : aucune vérification de nombre de mots, de phrases ou de conditions (C02 purgé).
                step_hits = _STEP_CODE_RE.findall(no_html)
                if step_hits:
                    errors.append(
                        f"{label} (face {face_idx}): code numérique d'étape interdit {step_hits}"
                    )

                for term in _BANNED_TILE_TERMS:
                    if re.search(rf"(?i)\b{re.escape(term)}\b", no_html):
                        errors.append(
                            f"{label} (face {face_idx}): terme banni {term!r} dans {no_html!r}"
                        )

                if slot_id not in _I_LISIERE_SLOTS:
                    ins_hits = _INSECT_LEXICON_RE.findall(clean)
                    if ins_hits:
                        errors.append(
                            f"{label} (face {face_idx}): mention Insecte/Essaim hors lisières de I ({ins_hits})"
                        )

                if slot_id in _A0_AUTONOMOUS_SLOTS:
                    g_hits = _GARDIEN_LEXICON_RE.findall(clean)
                    if g_hits:
                        errors.append(
                            f"{label} (face {face_idx}): mention Gardien interdite sur tuile A=0 ({g_hits})"
                        )

    return errors


def _is_trivial_noop_stmt(stmt: ast.stmt) -> bool:
    """Vrai si l'instruction AST ne produit aucun effet (docstring, pass, return None, `_ = ...`)."""
    if isinstance(stmt, ast.Pass):
        return True
    if isinstance(stmt, ast.Expr) and isinstance(stmt.value, ast.Constant):
        return True
    if isinstance(stmt, ast.Return) and (
        stmt.value is None
        or (isinstance(stmt.value, ast.Constant) and stmt.value.value is None)
    ):
        return True
    return (
        isinstance(stmt, ast.Assign)
        and all(isinstance(t, ast.Name) and t.id == "_" for t in stmt.targets)
        and isinstance(stmt.value, (ast.Name, ast.Tuple, ast.Constant))
    )


def check_active_tile_handlers_non_noop(
    tiles_map: Mapping[str, Mapping[str, Any]],
) -> tuple[int, list[str]]:
    """Vérifie par AST que chaque profil actif (`ACTIVE_VERIFIED` / `COEUR_BLANC_V8..V9`) possède un handler non-no-op."""
    import engine.effects  # noqa: F401
    from engine.effects.registry import get_tile_registration

    checked = 0
    errors: list[str] = []
    for slot_id, slot in sorted(tiles_map.items()):
        profils = slot.get("profils")
        if not isinstance(profils, Mapping):
            continue
        for prof_key, prof in sorted(profils.items()):
            sync_st = prof.get("engine_sync_status")
            if sync_st not in ("ACTIVE_VERIFIED", "COEUR_BLANC_V8_0", "COEUR_BLANC_V8_1", "COEUR_BLANC_V9_0"):
                continue
            checked += 1
            reg = get_tile_registration(str(slot_id), str(prof_key))
            if reg is None:
                errors.append(
                    f"{slot_id}:{prof_key} marqué {sync_st} mais absent du registre @register_tile"
                )
                continue
            if not reg.hooks:
                errors.append(
                    f"{slot_id}:{prof_key} enregistré sans aucun hook ({reg.handler.__name__})"
                )
                continue
            try:
                src = textwrap.dedent(inspect.getsource(reg.handler))
                tree = ast.parse(src)
            except (OSError, TypeError, SyntaxError) as exc:
                errors.append(
                    f"{slot_id}:{prof_key}: impossible d'analyser l'AST du handler {reg.handler!r} ({exc})"
                )
                continue
            fn_node = next(
                (n for n in tree.body if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))),
                None,
            )
            if fn_node is None or not any(
                not _is_trivial_noop_stmt(st) for st in fn_node.body
            ):
                errors.append(
                    f"{slot_id}:{prof_key}: handler no-op détecté ({reg.handler.__name__})"
                )
    return checked, errors


def verify_tiles_canon() -> None:
    """Linter structurel, audit 394 assises et contrat bi-composant v9.0 (seul contrat de tuiles actif)."""
    for req_file, label in (
        (TILES_CANON_V9_0_SCHEMA_FILE, "Schéma JSON v9.0"),
        (TILES_CANON_V9_0_FILE, "Contrat bi-composant v9.0"),
    ):
        if not req_file.is_file():
            raise FileNotFoundError(f"{label} manquant : {req_file}")

    from scripts.audit_394_v8 import audit_tiles_catalog_394_v8
    from scripts.tiles_v6_3_schema import (
        adapt_tiles_contract_for_studio,
        validate_tiles_canon_v9_0,
    )

    errors: list[str] = []

    # Validation stricte du schéma JSON v9.0 et du Canon actif V9.0-Blanc (394 assises orientées sans joker Nid)
    schema_v90 = json.loads(TILES_CANON_V9_0_SCHEMA_FILE.read_text(encoding="utf-8"))
    if not isinstance(schema_v90, dict) or "$defs" not in schema_v90:
        errors.append("contracts/tiles_canon_v9_0.schema.json invalide")
    v90_doc: dict[str, Any] = json.loads(TILES_CANON_V9_0_FILE.read_text(encoding="utf-8"))
    errors.extend(
        f"tiles_canon_v9_0.json: {e}"
        for e in validate_tiles_canon_v9_0(v90_doc, strict=True)
    )
    audit_v90 = audit_tiles_catalog_394_v8(v90_doc, include_nid_joker=False)
    if audit_v90["verdict_global"] != "OK":
        errors.extend(f"audit_394_v8[v9.0]: {e}" for e in audit_v90["errors"])

    v90_adapted_tiles = adapt_tiles_contract_for_studio(v90_doc)["tuiles_ciblees"]
    # Linter structurel des 30 emplacements (I07 : zéro comptage de mots), sur les tuiles v9.0 adaptées
    errors.extend(
        lint_tiles_canon_dict(
            v90_adapted_tiles,
            source_label="contracts/tiles_canon_v9_0.json (adapté)",
            require_engine_sync_status=True,
        )
    )
    v90_verified_handlers, v90_noop_errors = check_active_tile_handlers_non_noop(v90_adapted_tiles)
    errors.extend(v90_noop_errors)
    if v90_verified_handlers != 30:
        errors.append(
            f"Nombre de profils v9.0 COEUR_BLANC_V9_0 invalide : attendu 30, obtenu {v90_verified_handlers}"
        )
    v90_witnesses_total = 0
    v90_witnesses_ok = 0
    for sid90, t90 in sorted((v90_doc.get("tuiles_ciblees") or {}).items()):
        if t90.get("statut_conception") != "COEUR_BLANC_V9_0":
            errors.append(f"tiles_canon_v9_0.json.{sid90}: statut_conception != COEUR_BLANC_V9_0")
        if t90.get("engine_sync_status") != "ACTIVE_VERIFIED":
            errors.append(f"tiles_canon_v9_0.json.{sid90}: engine_sync_status != ACTIVE_VERIFIED")
        for w in t90.get("temoins") or []:
            v90_witnesses_total += 1
            if w.get("statut") == "OK":
                v90_witnesses_ok += 1
            else:
                errors.append(f"tiles_canon_v9_0.json.{sid90}.{w.get('id')}: statut != OK")

    if errors:
        raise RuntimeError("VIOLATION Linter Tuiles / Audit 394 / Schéma v9.0 :\n" + "\n".join(errors))

    print(
        f"[5/10] Linter Tuiles + Audit 394 assises V9.0 + Schéma v9.0 "
        f"({len(v90_adapted_tiles)} slots, {v90_verified_handlers}/30 v9.0 COEUR_BLANC_V9_0, "
        f"{v90_witnesses_ok}/{v90_witnesses_total} témoins OK, 0 no-op, STRICT_V9_0) : OK"
    )


def _retired_term_hits_whole_word(pat: str, txt: str) -> bool:
    """Recherche en mot entier ; « frappe à blanc » reste toléré dans « zéro frappe à blanc »."""
    if pat == "frappe à blanc":
        return bool(re.search(rf"(?<!\w)(?<!zéro ){re.escape(pat)}(?!\w)", txt))
    return bool(re.search(rf"(?<!\w){re.escape(pat)}(?!\w)", txt))


def verify_global_anti_vestiges() -> None:
    """Scanner global anti-vestiges + garde des termes retirés sur les contrats v9.0."""
    guards: dict[str, Any] = json.loads(RETIRED_TERMS_FILE.read_text(encoding="utf-8"))
    banned_everywhere: list[str] = [str(p) for p in guards.get("partout", [])]
    if not banned_everywhere:
        raise RuntimeError("Liste 'partout' vide dans termes_retires.json")
    banned_v9_substring: list[str] = [str(p) for p in guards.get("contrats_v9_sous_chaine", [])]
    banned_v9_whole_word: list[str] = [str(p) for p in guards.get("contrats_v9_mot_entier", [])]

    targets: list[Path] = []
    for f in sorted(CONTRACTS_DIR.glob("*.json")):
        if f.name == RETIRED_TERMS_FILE.name:
            continue
        targets.append(f)
    agents_dir = ROOT / ".agents"
    if agents_dir.is_dir():
        targets.extend(sorted(agents_dir.rglob("*.md")))

    errors: list[str] = []
    for path in targets:
        rel = path.relative_to(ROOT).as_posix()
        txt = path.read_text(encoding="utf-8")
        for pat in banned_everywhere:
            if pat in txt:
                errors.append(f"{rel}: vestige interdit {pat!r} détecté")

    v90_targets: list[Path] = [
        p for p in (RULES_CANON_V9_0_FILE, INVARIANTS_V9_0_FILE, TILES_CANON_V9_0_FILE) if p.is_file()
    ]
    for path in v90_targets:
        rel = path.relative_to(ROOT).as_posix()
        raw_txt = path.read_text(encoding="utf-8")
        for pat in banned_v9_substring:
            if pat in raw_txt:
                errors.append(f"{rel}: terme retiré interdit {pat!r} détecté")
        if path == RULES_CANON_V9_0_FILE:
            r90_obj = json.loads(raw_txt)
            if isinstance(r90_obj, dict):
                r90_obj.pop("changelog_v9_0", None)
            txt = json.dumps(r90_obj, ensure_ascii=False)
        else:
            txt = raw_txt
        for pat in banned_v9_whole_word:
            if _retired_term_hits_whole_word(pat, txt):
                errors.append(f"{rel}: terme retiré interdit {pat!r} détecté")

    if errors:
        raise RuntimeError("VIOLATION Scanner Global Anti-Vestiges :\n" + "\n".join(errors))
    print(
        f"[6/10] Scanner global anti-vestiges ({len(targets)} fichiers + "
        f"{len(v90_targets)} contrats v9.0 sous garde des termes retirés) : OK"
    )


def verify_runtime_bundle_coherence() -> None:
    """Vérifie la cohérence du bundle d'exécution v9 (`data/spec_bundle_v6_0.json` <-> contrats v9 <-> `engine.state`)."""
    for req_file in (
        RULES_CANON_V9_0_FILE,
        INVARIANTS_V9_0_FILE,
        TILES_CANON_V9_0_FILE,
        SPEC_BUNDLE_FILE,
    ):
        if not req_file.is_file():
            raise FileNotFoundError(f"Fichier requis manquant : {req_file}")

    rules_v90: dict[str, Any] = json.loads(RULES_CANON_V9_0_FILE.read_text(encoding="utf-8"))
    invariants_v90: dict[str, Any] = json.loads(INVARIANTS_V9_0_FILE.read_text(encoding="utf-8"))
    tiles_v90: dict[str, Any] = json.loads(TILES_CANON_V9_0_FILE.read_text(encoding="utf-8"))
    bundle: dict[str, Any] = json.loads(SPEC_BUNDLE_FILE.read_text(encoding="utf-8"))

    errors: list[str] = []

    # 0. Invariants et versions des contrats v9.0
    if len(invariants_v90.get("invariants", [])) != 18:
        errors.append(
            "physical_and_edge_invariants_v9_0.json doit définir 18 invariants "
            f"(obtenu {len(invariants_v90.get('invariants', []))})"
        )
    if str((rules_v90.get("meta") or {}).get("schema_version")) != "9.0.0":
        errors.append("rules_canon_v9_0.json meta.schema_version attendu '9.0.0'")

    meta: dict[str, Any] = dict(bundle.get("meta") or {})
    if str(meta.get("schema_version")) != "9.0.0":
        errors.append(
            f"data/spec_bundle_v6_0.json meta.schema_version attendu '9.0.0', obtenu {meta.get('schema_version')!r}"
        )
    if "studio_sha256" in meta:
        errors.append("data/spec_bundle_v6_0.json meta.studio_sha256 ne doit plus être présent")

    expected_contracts: dict[str, Path] = {
        "rules_canon_v9_0.json": RULES_CANON_V9_0_FILE,
        "physical_and_edge_invariants_v9_0.json": INVARIANTS_V9_0_FILE,
        "tiles_canon_v9_0.json": TILES_CANON_V9_0_FILE,
    }
    bundle_contracts: dict[str, Any] = dict(meta.get("contracts_sha256") or {})
    if set(bundle_contracts) != set(expected_contracts):
        errors.append(
            "meta.contracts_sha256 doit lister exactement les 3 contrats v9.0 "
            f"(obtenu {sorted(bundle_contracts)})"
        )
    else:
        for cname, cpath in expected_contracts.items():
            expected_sha = str((bundle_contracts[cname] or {}).get("sha256", "")).lower()
            actual_sha = hashlib.sha256(cpath.read_bytes()).hexdigest().lower()
            if actual_sha != expected_sha:
                errors.append(
                    f"Empreinte SHA-256 du contrat {cname} divergente dans le bundle : "
                    f"attendu {expected_sha[:12]}, obtenu {actual_sha[:12]} "
                    "(exécuter scripts/build_runtime_bundle.py)"
                )

    # 1. Cohérence spec_formelle du bundle <-> contrats v9.0
    from scripts.build_runtime_bundle import _build_spec_formelle

    bundle_sf: dict[str, Any] = dict(bundle.get("spec_formelle_v6_0") or {})
    if bundle_sf != _build_spec_formelle(rules_v90, invariants_v90, tiles_v90):
        errors.append(
            "Désynchronisation entre contracts/*_v9_0.json et "
            "data/spec_bundle_v6_0.json['spec_formelle_v6_0'] (exécuter scripts/build_runtime_bundle.py)"
        )
    if len(bundle.get("cinq_verbes_du_coeur") or {}) != 5:
        errors.append("data/spec_bundle_v6_0.json doit définir 5 Verbes du Cœur")
    if len(bundle.get("quatre_fenetres_tuiles") or {}) != 4:
        errors.append("data/spec_bundle_v6_0.json doit définir 4 Fenêtres")

    from engine.state import (
        CANONICAL_DOTATION,
        CANONICAL_PROFIL_PISTE,
        V9_COL_EVOLUTION,
        v9_tactic_advances_towards_heart,
        v9_tactic_has_seuil_plus_one,
    )

    # 2. Châssis canonique unique P5_12233 : spec_bundle <-> engine.state
    topos_bundle: dict[str, Any] = dict(
        (bundle.get("topologies") or {}).get("details_seuil_et_dotation") or {}
    )
    if CANONICAL_PROFIL_PISTE not in topos_bundle:
        errors.append(
            f"Topologie canonique {CANONICAL_PROFIL_PISTE!r} absente de data/spec_bundle_v6_0.json"
        )
    else:
        b_dot = tuple(
            int(x) for x in topos_bundle[CANONICAL_PROFIL_PISTE]["seuil_imprime_et_dotation"]
        )
        if b_dot != CANONICAL_DOTATION:
            errors.append(
                f"Dotation {CANONICAL_PROFIL_PISTE} dans spec_bundle ({b_dot}) != "
                f"engine.state.CANONICAL_DOTATION ({CANONICAL_DOTATION})"
            )

    # 3. Verrouillage du placement initial v9.0
    bundle_axes_raw: list[dict[str, Any]] = list(bundle.get("chassis_axes") or [])
    placement_ax = next(
        (ax for ax in bundle_axes_raw if ax.get("key") == "Placement_Initial_Machines"),
        None,
    )
    if placement_ax is None or placement_ax.get("defaultVal") != "BULLDOZER_P2_ABATTEUSE_P3":
        errors.append(
            "Placement_Initial_Machines.defaultVal doit valoir 'BULLDOZER_P2_ABATTEUSE_P3'"
        )
    if (bundle.get("machine_damage_rules") or {}).get(
        "placement_initial_canonique"
    ) != "BULLDOZER_P2_ABATTEUSE_P3":
        errors.append(
            "machine_damage_rules.placement_initial_canonique doit valoir 'BULLDOZER_P2_ABATTEUSE_P3'"
        )

    # 4. Piste évolutive La fumée du cigare cols 1..6 : spec_bundle <-> engine.state.V9_COL_EVOLUTION
    bundle_tactiques = bundle.get("tactiques", [])
    if len(bundle_tactiques) != 6:
        errors.append(f"tactiques bundle invalides (attendu 6, obtenu {len(bundle_tactiques)})")
    else:
        for idx, b_tac in enumerate(bundle_tactiques, start=1):
            exp_init, exp_final = V9_COL_EVOLUTION[idx]
            exp_seuil = 1 if v9_tactic_has_seuil_plus_one(exp_init) else 0
            exp_av = 1 if v9_tactic_advances_towards_heart(exp_init) else 0
            if (
                int(b_tac.get("colonne", -1)) != idx
                or str(b_tac.get("face_initiale", "")) != exp_init
                or str(b_tac.get("face_finale", "")) != exp_final
                or int(b_tac.get("bascule_fin_tour", -1)) != idx
                or int(b_tac.get("avancee", -99)) != exp_av
                or int(b_tac.get("mod_seuil", -99)) != exp_seuil
                or str(b_tac.get("debordement", "")) != "AUCUN"
            ):
                errors.append(
                    f"Écart Colonne V9 #{idx} entre spec_bundle ({b_tac}) et V9_COL_EVOLUTION ({exp_init}->{exp_final})"
                )
    piste_v9_cols = (bundle_sf.get("piste_evolutive_fumee_du_cigare") or {}).get("colonnes", {})
    if len(piste_v9_cols) != 6:
        errors.append("spec_formelle_v6_0.piste_evolutive_fumee_du_cigare.colonnes doit définir 6 colonnes")
    else:
        for idx in range(1, 7):
            c_obj = piste_v9_cols.get(str(idx)) or {}
            exp_init, exp_final = V9_COL_EVOLUTION[idx]
            if (
                c_obj.get("face_initiale") != exp_init
                or c_obj.get("face_finale") != exp_final
                or int(c_obj.get("bascule_fin_tour", -1)) != idx
            ):
                errors.append(
                    f"Écart spec_formelle col.{idx} ({c_obj}) != V9_COL_EVOLUTION ({exp_init}->{exp_final})"
                )

    # Reconstruction complète du bundle depuis les seuls contrats v9 : identité octet à octet exigée
    import tempfile

    from scripts.build_runtime_bundle import build_runtime_bundle

    with tempfile.TemporaryDirectory() as tmp_dir:
        rebuilt_path = Path(tmp_dir) / SPEC_BUNDLE_FILE.name
        with contextlib.redirect_stdout(io.StringIO()):
            build_runtime_bundle(out_path=rebuilt_path)
        if rebuilt_path.read_bytes() != SPEC_BUNDLE_FILE.read_bytes():
            errors.append(
                "data/spec_bundle_v6_0.json diffère de sa reconstruction par scripts/build_runtime_bundle.py"
            )

    if errors:
        raise RuntimeError("VIOLATION Cohérence du bundle d'exécution v9 :\n" + "\n".join(errors))
    print(
        "[4/10] Cohérence du bundle d'exécution v9 (contracts/*_v9_0.json <-> data/spec_bundle_v6_0.json <-> "
        f"engine.state : 18 invariants, 5 Verbes, 4 Fenêtres, châssis {CANONICAL_PROFIL_PISTE}, reconstruction identique) : OK"
    )


def _find_uv() -> str:
    found = shutil.which("uv")
    if found:
        return found
    bin_names = ("uv.exe", "uv") if os.name == "nt" else ("uv",)
    home = Path.home()
    for folder in (home / ".local" / "bin", home / ".cargo" / "bin"):
        for bname in bin_names:
            cand = folder / bname
            if cand.exists():
                return str(cand)
    raise FileNotFoundError("Impossible de trouver l'exécutable 'uv'.")


_HEAVY_SUITE_PRIORITY_SEC: dict[str, int] = {
    "test_v6_4_modular_campaigns.py": 106,
    "test_lot1_causal_integrity.py": 60,
    "test_lot4_b2_economy_and_b3.py": 39,
    "test_lot2_stats_and_ab.py": 33,
    "test_v7_0_strategic_agency.py": 27,
    "test_v9_0_invariants.py": 25,
    "test_lot5_human_and_b1_softmax.py": 25,
    "test_v9_0_reference_fingerprints.py": 18,
    "test_mode4_hooks_smoke.py": 16,
    "test_run_campaign.py": 15,
    "test_palier2_bots_telemetry_designs.py": 13,
}


def run_tool(step_label: str, cmd: list[str]) -> None:
    """Exécute un outil de contrôle et échoue si le code de retour != 0."""
    print(f"{step_label} -> {' '.join(cmd)}", flush=True)
    subprocess.run(cmd, cwd=ROOT, check=True)


def run_pytest_parallel() -> None:
    """Exécute 100 % des fichiers `tests/test_*.py` par ordonnancement dynamique LPT multi-cœurs (stdlib pure)."""
    test_files = sorted(
        (ROOT / "tests").rglob("test_*.py"),
        key=lambda p: (_HEAVY_SUITE_PRIORITY_SEC.get(p.name, 0), p.stat().st_size),
        reverse=True,
    )
    n_workers = min(4, max(1, os.cpu_count() or 1))
    if n_workers <= 1 or len(test_files) < 2:
        run_tool("[9/10] pytest", [sys.executable, "-m", "pytest", "-q"])
        return

    total_files = len(test_files)
    actual_workers = min(n_workers, total_files)
    n_buckets = min(total_files, max(actual_workers, actual_workers * 2))
    bucket_loads: list[float] = [0.0] * n_buckets
    buckets: list[list[str]] = [[] for _ in range(n_buckets)]
    for tf in test_files:
        est_sec = float(_HEAVY_SUITE_PRIORITY_SEC.get(tf.name, 3))
        b_min = min(range(n_buckets), key=lambda idx: (bucket_loads[idx], len(buckets[idx])))
        buckets[b_min].append(str(tf.relative_to(ROOT)))
        bucket_loads[b_min] += est_sec
    work_items: list[tuple[str, list[str]]] = []
    for b_idx, grp in enumerate(buckets):
        if grp:
            lbl = grp[0] if len(grp) == 1 else f"lot_lpt_{b_idx + 1} ({len(grp)} suites: {grp[0]}..)"
            work_items.append((lbl, grp))
    total_items = len(work_items)
    print(
        f"[9/10] pytest -> {total_files} fichiers ({total_items} lots LPT) sur {actual_workers} workers ({sys.executable})",
        flush=True,
    )
    lock = threading.Lock()
    cursor = 0
    failures: list[tuple[str, int, str]] = []
    t_start = time.monotonic()

    def _worker(wid: int) -> None:
        nonlocal cursor
        while True:
            with lock:
                if cursor >= total_items:
                    return
                item_lbl, item_args = work_items[cursor]
                idx_done = cursor + 1
                cursor += 1
            t0 = time.monotonic()
            proc = subprocess.run(
                [sys.executable, "-m", "pytest", "-q", *item_args],
                cwd=ROOT,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                text=True,
                check=False,
            )
            dt = time.monotonic() - t0
            summary_line = next(
                (ln.strip() for ln in reversed(proc.stdout.splitlines()) if ln.strip()),
                f"rc={proc.returncode}",
            )
            with lock:
                print(
                    f"  [pytest {idx_done:2d}/{total_items} w{wid + 1} {dt:5.1f}s] {item_lbl} -> {summary_line}",
                    flush=True,
                )
                if proc.returncode != 0:
                    failures.append((item_lbl, proc.returncode, proc.stdout))

    threads = [threading.Thread(target=_worker, args=(w,), daemon=True) for w in range(actual_workers)]
    for th in threads:
        th.start()
    for th in threads:
        th.join()

    if failures:
        for rel_tf, rc, out in failures:
            print(f"--- ÉCHEC pytest {rel_tf} (rc={rc}) ---\n{out}", flush=True)
        raise SystemExit(1)
    print(
        f"  [pytest OK] {total_files}/{total_files} suites vertes en {time.monotonic() - t_start:.1f}s",
        flush=True,
    )


def main() -> int:
    verify_kernel_locks()
    verify_effects_ast()
    verify_zero_llm_api_billing()
    verify_runtime_bundle_coherence()
    verify_tiles_canon()
    verify_global_anti_vestiges()
    run_tool("[7/10] ruff", [sys.executable, "-m", "ruff", "check", "."])
    run_tool("[8/10] pyright", [sys.executable, "-m", "pyright"])
    run_pytest_parallel()
    uv_bin = _find_uv()
    run_tool(
        "[10/10] PyPy Invariant Fuzzer",
        [
            uv_bin,
            "run",
            "--no-project",
            "--python",
            "pypy@3.11",
            "python",
            "scripts_cloud/fuzz_invariants.py",
            "--games",
            "1000",
        ],
    )
    print("verify_lot.py : 10/10 PORTES 100% VERT")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
