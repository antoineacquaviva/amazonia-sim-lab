"""Garde-fou local de validation de lot pour amazonia-sim-lab (Windows 11 & Ubuntu Linux)."""

from __future__ import annotations

import ast
import hashlib
import inspect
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
SOCLE_V6_2_LOCKS_FILE = CONTRACTS_DIR / "v6_2_socle_locks.sha256"
SOCLE_V6_4_LOCKS_FILE = CONTRACTS_DIR / "v6_4_socle_locks.sha256"
SOCLE_V6_5_LOCKS_FILE = CONTRACTS_DIR / "v6_5_socle_locks.sha256"
SOCLE_V7_0_LOCKS_FILE = CONTRACTS_DIR / "v7_0_socle_locks.sha256"
SOCLE_V8_0_LOCKS_FILE = CONTRACTS_DIR / "v8_0_socle_locks.sha256"
SOCLE_V8_1_LOCKS_FILE = CONTRACTS_DIR / "v8_1_socle_locks.sha256"
SOCLE_V9_0_LOCKS_FILE = CONTRACTS_DIR / "v9_0_socle_locks.sha256"
RULES_CANON_FILE = CONTRACTS_DIR / "rules_canon_v6_2.json"
INVARIANTS_FILE = CONTRACTS_DIR / "physical_and_edge_invariants.json"
TILES_CANON_FILE = CONTRACTS_DIR / "tiles_canon_v6_2.json"
TILES_CANON_V6_3_FILE = CONTRACTS_DIR / "tiles_canon_v6_3.json"
TILES_CANON_V6_3_SCHEMA_FILE = CONTRACTS_DIR / "tiles_canon_v6_3.schema.json"
RULES_CANON_V6_4_FILE = CONTRACTS_DIR / "rules_canon_v6_4.json"
INVARIANTS_V6_4_FILE = CONTRACTS_DIR / "physical_and_edge_invariants_v6_4.json"
TILES_CANON_V6_4_FILE = CONTRACTS_DIR / "tiles_canon_v6_4.json"
TILES_CANON_V6_4_SCHEMA_FILE = CONTRACTS_DIR / "tiles_canon_v6_4.schema.json"
RULES_CANON_V6_5_FILE = CONTRACTS_DIR / "rules_canon_v6_5.json"
INVARIANTS_V6_5_FILE = CONTRACTS_DIR / "physical_and_edge_invariants_v6_5.json"
TILES_CANON_V6_5_FILE = CONTRACTS_DIR / "tiles_canon_v6_5.json"
TILES_CANON_V6_5_SCHEMA_FILE = CONTRACTS_DIR / "tiles_canon_v6_5.schema.json"
RULES_CANON_V7_0_FILE = CONTRACTS_DIR / "rules_canon_v7_0.json"
INVARIANTS_V7_0_FILE = CONTRACTS_DIR / "physical_and_edge_invariants_v7_0.json"
TILES_CANON_V7_0_FILE = CONTRACTS_DIR / "tiles_canon_v7_0.json"
TILES_CANON_V7_0_SCHEMA_FILE = CONTRACTS_DIR / "tiles_canon_v7_0.schema.json"
RULES_CANON_V8_0_FILE = CONTRACTS_DIR / "rules_canon_v8_0.json"
INVARIANTS_V8_0_FILE = CONTRACTS_DIR / "physical_and_edge_invariants_v8_0.json"
TILES_CANON_V8_0_FILE = CONTRACTS_DIR / "tiles_canon_v8_0.json"
TILES_CANON_V8_0_SCHEMA_FILE = CONTRACTS_DIR / "tiles_canon_v8_0.schema.json"
RULES_CANON_V8_1_FILE = CONTRACTS_DIR / "rules_canon_v8_1.json"
INVARIANTS_V8_1_FILE = CONTRACTS_DIR / "physical_and_edge_invariants_v8_1.json"
TILES_CANON_V8_1_FILE = CONTRACTS_DIR / "tiles_canon_v8_1.json"
TILES_CANON_V8_1_SCHEMA_FILE = CONTRACTS_DIR / "tiles_canon_v8_1.schema.json"
RULES_CANON_V9_0_FILE = CONTRACTS_DIR / "rules_canon_v9_0.json"
INVARIANTS_V9_0_FILE = CONTRACTS_DIR / "physical_and_edge_invariants_v9_0.json"
TILES_CANON_V9_0_FILE = CONTRACTS_DIR / "tiles_canon_v9_0.json"
TILES_CANON_V9_0_SCHEMA_FILE = CONTRACTS_DIR / "tiles_canon_v9_0.schema.json"
PANELS_DIR = CONTRACTS_DIR / "panels"
GUARDS_FILE = CONTRACTS_DIR / "studio_rules_guards.json"
EFFECTS_DIR = ROOT / "engine" / "effects"
PYPROJECT_FILE = ROOT / "pyproject.toml"
DOCS_DATA_DIR = ROOT / "docs" / "data"
STUDIO_CONTEXT_FILE = ROOT / "docs" / "AMAZONIA_STUDIO_CONTEXT.md"
STUDIO_CATALOG_FILE = DOCS_DATA_DIR / "catalog_v6_0.json"
STUDIO_SPEC_FILE = DOCS_DATA_DIR / "spec_formelle_v6_0.json"
STUDIO_JS_FILE = DOCS_DATA_DIR / "amazonia_data_v6_0.js"
STUDIO_LIVRET_JS_FILE = DOCS_DATA_DIR / "livret_v6_0.js"
STUDIO_CATALOG_V6_4_FILE = DOCS_DATA_DIR / "catalog_v6_4.json"
STUDIO_SPEC_V6_4_FILE = DOCS_DATA_DIR / "spec_formelle_v6_4.json"
STUDIO_CANON_V6_4_JS_FILE = DOCS_DATA_DIR / "canon_v6_4_data.js"
STUDIO_CATALOG_V6_5_FILE = DOCS_DATA_DIR / "catalog_v6_5.json"
STUDIO_SPEC_V6_5_FILE = DOCS_DATA_DIR / "spec_formelle_v6_5.json"
STUDIO_CANON_V6_5_JS_FILE = DOCS_DATA_DIR / "canon_v6_5_data.js"
STUDIO_CATALOG_V7_0_FILE = DOCS_DATA_DIR / "catalog_v7_0.json"
STUDIO_SPEC_V7_0_FILE = DOCS_DATA_DIR / "spec_formelle_v7_0.json"
STUDIO_CANON_V7_0_JS_FILE = DOCS_DATA_DIR / "canon_v7_0_data.js"
STUDIO_CATALOG_V8_0_FILE = DOCS_DATA_DIR / "catalog_v8_0.json"
STUDIO_SPEC_V8_0_FILE = DOCS_DATA_DIR / "spec_formelle_v8_0.json"
STUDIO_CANON_V8_0_JS_FILE = DOCS_DATA_DIR / "canon_v8_0_data.js"
STUDIO_CATALOG_V8_1_FILE = DOCS_DATA_DIR / "catalog_v8_1.json"
STUDIO_SPEC_V8_1_FILE = DOCS_DATA_DIR / "spec_formelle_v8_1.json"
STUDIO_CANON_V8_1_JS_FILE = DOCS_DATA_DIR / "canon_v8_1_data.js"
STUDIO_CATALOG_V9_0_FILE = DOCS_DATA_DIR / "catalog_v9_0.json"
STUDIO_SPEC_V9_0_FILE = DOCS_DATA_DIR / "spec_formelle_v9_0.json"
STUDIO_CANON_V9_0_JS_FILE = DOCS_DATA_DIR / "canon_v9_0_data.js"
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
    """Vérifie les empreintes SHA-256 du noyau (`kernel_locks.sha256`) et des socles v6.2..v9.0."""
    n_kernel = _verify_sha256_lock_file(LOCKS_FILE)
    n_socle_62 = _verify_sha256_lock_file(SOCLE_V6_2_LOCKS_FILE)
    n_socle_64 = _verify_sha256_lock_file(SOCLE_V6_4_LOCKS_FILE)
    n_socle_65 = _verify_sha256_lock_file(SOCLE_V6_5_LOCKS_FILE)
    n_socle_70 = _verify_sha256_lock_file(SOCLE_V7_0_LOCKS_FILE)
    n_socle_80 = _verify_sha256_lock_file(SOCLE_V8_0_LOCKS_FILE)
    n_socle_81 = _verify_sha256_lock_file(SOCLE_V8_1_LOCKS_FILE)
    n_socle_90 = _verify_sha256_lock_file(SOCLE_V9_0_LOCKS_FILE)
    print(
        f"[1/10] kernel_locks.sha256 ({n_kernel} fichiers noyau v9.0) + "
        f"archives intactes v6_2 ({n_socle_62}) + v6_4 ({n_socle_64}) + v6_5 ({n_socle_65}) + "
        f"v7_0 ({n_socle_70}) + v8_0 ({n_socle_80}) + v8_1 ({n_socle_81}) + "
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


def _load_studio_js_catalog_and_axes(studio_js_path: Path) -> dict[str, Any]:
    """Charge CATALOGUE_TUILES et CHASSIS_AXES_SPEC depuis docs/data/amazonia_data_v6_0.js via Node vm."""
    js_script = (
        "const fs = require('fs');\n"
        "const vm = require('vm');\n"
        "const ctx = { window: {} };\n"
        "vm.createContext(ctx);\n"
        f"const src = fs.readFileSync({json.dumps(studio_js_path.as_posix())}, 'utf8');\n"
        "const res = vm.runInContext("
        "src + '\\n;({ CATALOGUE_TUILES, CHASSIS_AXES_SPEC });', ctx);\n"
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
    return dict(json.loads(proc.stdout))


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
    """Linter structurel, audit 197/394 assises et contrats bi-composants v6.3..v8.1."""
    for req_file, label in (
        (TILES_CANON_FILE, "Contrat tuiles Canon 0 v6.2"),
        (STUDIO_JS_FILE, "Fichier Studio JS"),
        (TILES_CANON_V6_3_SCHEMA_FILE, "Schéma JSON v6.3"),
        (TILES_CANON_V6_3_FILE, "Contrat bi-composant v6.3"),
        (TILES_CANON_V6_4_SCHEMA_FILE, "Schéma JSON v6.4"),
        (TILES_CANON_V6_4_FILE, "Contrat bi-composant v6.4"),
        (TILES_CANON_V6_5_SCHEMA_FILE, "Schéma JSON v6.5"),
        (TILES_CANON_V6_5_FILE, "Contrat bi-composant v6.5"),
        (TILES_CANON_V7_0_SCHEMA_FILE, "Schéma JSON v7.0"),
        (TILES_CANON_V7_0_FILE, "Contrat bi-composant v7.0"),
        (TILES_CANON_V8_0_SCHEMA_FILE, "Schéma JSON v8.0"),
        (TILES_CANON_V8_0_FILE, "Contrat bi-composant v8.0"),
        (TILES_CANON_V8_1_SCHEMA_FILE, "Schéma JSON v8.1"),
        (TILES_CANON_V8_1_FILE, "Contrat bi-composant v8.1"),
        (TILES_CANON_V9_0_SCHEMA_FILE, "Schéma JSON v9.0"),
        (TILES_CANON_V9_0_FILE, "Contrat bi-composant v9.0"),
    ):
        if not req_file.is_file():
            raise FileNotFoundError(f"{label} manquant : {req_file}")

    from scripts.audit_197 import audit_panels_directory, audit_tiles_catalog_197
    from scripts.audit_394_v8 import audit_tiles_catalog_394_v8
    from scripts.tiles_v6_3_schema import (
        adapt_tiles_contract_for_studio,
        validate_tiles_canon_v6_3,
        validate_tiles_canon_v6_4,
        validate_tiles_canon_v6_5,
        validate_tiles_canon_v7_0,
        validate_tiles_canon_v8_0,
        validate_tiles_canon_v8_1,
        validate_tiles_canon_v9_0,
    )

    canon_doc: dict[str, Any] = json.loads(TILES_CANON_FILE.read_text(encoding="utf-8"))
    canon_tiles: dict[str, Any] = dict(canon_doc.get("tuiles_ciblees", {}))
    studio_js = _load_studio_js_catalog_and_axes(STUDIO_JS_FILE)
    studio_tiles: dict[str, Any] = dict(studio_js.get("CATALOGUE_TUILES", {}))

    errors: list[str] = []
    errors.extend(
        lint_tiles_canon_dict(
            canon_tiles,
            source_label="contracts/tiles_canon_v6_2.json",
            require_engine_sync_status=True,
        )
    )
    errors.extend(
        lint_tiles_canon_dict(
            studio_tiles,
            source_label="docs/data/amazonia_data_v6_0.js[CATALOGUE_TUILES]",
            require_engine_sync_status=False,
        )
    )

    if canon_tiles != studio_tiles:
        errors.append(
            "Désynchronisation entre contracts/tiles_canon_v6_2.json['tuiles_ciblees'] "
            "et docs/data/amazonia_data_v6_0.js['CATALOGUE_TUILES']"
        )

    verified_handlers, noop_errors = check_active_tile_handlers_non_noop(canon_tiles)
    errors.extend(noop_errors)
    if verified_handlers != 30:
        errors.append(
            f"Nombre de profils ACTIVE_VERIFIED invalide : attendu 30, obtenu {verified_handlers}"
        )

    # Audit structurel sur les 197 assises + 4 murs porteurs M1..M4 (zéro C02) sur l'archive v6.2
    audit_v62 = audit_tiles_catalog_197(canon_doc, allow_draft=False)
    if audit_v62["verdict_global"] != "OK":
        errors.extend(f"audit_197[v6.2]: {e}" for e in audit_v62["errors"])

    # Validation du schéma JSON v6.3 et du contrat bi-composant tiles_canon_v6_3.json (Archive Passe 1)
    schema_v63 = json.loads(TILES_CANON_V6_3_SCHEMA_FILE.read_text(encoding="utf-8"))
    if not isinstance(schema_v63, dict) or "$defs" not in schema_v63:
        errors.append("contracts/tiles_canon_v6_3.schema.json invalide")
    v63_doc: dict[str, Any] = json.loads(TILES_CANON_V6_3_FILE.read_text(encoding="utf-8"))
    v63_is_draft = any(
        isinstance(t, Mapping) and t.get("statut_conception") == "A_CONCEVOIR"
        for t in (v63_doc.get("tuiles_ciblees") or {}).values()
    )
    errors.extend(
        f"tiles_canon_v6_3.json: {e}"
        for e in validate_tiles_canon_v6_3(v63_doc, strict=not v63_is_draft)
    )
    audit_v63 = audit_tiles_catalog_197(v63_doc, allow_draft=v63_is_draft)
    if audit_v63["verdict_global"] != "OK":
        errors.extend(f"audit_197[v6.3]: {e}" for e in audit_v63["errors"])

    # Validation stricte du schéma JSON v6.4 (Archive v6.4)
    schema_v64 = json.loads(TILES_CANON_V6_4_SCHEMA_FILE.read_text(encoding="utf-8"))
    if not isinstance(schema_v64, dict) or "$defs" not in schema_v64:
        errors.append("contracts/tiles_canon_v6_4.schema.json invalide")
    v64_doc: dict[str, Any] = json.loads(TILES_CANON_V6_4_FILE.read_text(encoding="utf-8"))
    errors.extend(
        f"tiles_canon_v6_4.json: {e}"
        for e in validate_tiles_canon_v6_4(v64_doc, strict=True)
    )
    audit_v64 = audit_tiles_catalog_197(v64_doc, allow_draft=False)
    if audit_v64["verdict_global"] != "OK":
        errors.extend(f"audit_197[v6.4]: {e}" for e in audit_v64["errors"])

    # Validation stricte du schéma JSON v6.5 (Archive v6.5 sanctuarisée)
    schema_v65 = json.loads(TILES_CANON_V6_5_SCHEMA_FILE.read_text(encoding="utf-8"))
    if not isinstance(schema_v65, dict) or "$defs" not in schema_v65:
        errors.append("contracts/tiles_canon_v6_5.schema.json invalide")
    v65_doc: dict[str, Any] = json.loads(TILES_CANON_V6_5_FILE.read_text(encoding="utf-8"))
    errors.extend(
        f"tiles_canon_v6_5.json: {e}"
        for e in validate_tiles_canon_v6_5(v65_doc, strict=True)
    )
    audit_v65 = audit_tiles_catalog_197(v65_doc, allow_draft=False)
    if audit_v65["verdict_global"] != "OK":
        errors.extend(f"audit_197[v6.5]: {e}" for e in audit_v65["errors"])

    # Validation stricte du schéma JSON v7.0 (Archive v7.0 sanctuarisée)
    schema_v70 = json.loads(TILES_CANON_V7_0_SCHEMA_FILE.read_text(encoding="utf-8"))
    if not isinstance(schema_v70, dict) or "$defs" not in schema_v70:
        errors.append("contracts/tiles_canon_v7_0.schema.json invalide")
    v70_doc: dict[str, Any] = json.loads(TILES_CANON_V7_0_FILE.read_text(encoding="utf-8"))
    errors.extend(
        f"tiles_canon_v7_0.json: {e}"
        for e in validate_tiles_canon_v7_0(v70_doc, strict=True)
    )
    audit_v70 = audit_tiles_catalog_197(v70_doc, allow_draft=False)
    if audit_v70["verdict_global"] != "OK":
        errors.extend(f"audit_197[v7.0]: {e}" for e in audit_v70["errors"])

    for sid70, t70 in sorted((v70_doc.get("tuiles_ciblees") or {}).items()):
        if t70.get("engine_sync_status") != "ACTIVE_VERIFIED":
            errors.append(f"tiles_canon_v7_0.json.{sid70}: engine_sync_status != ACTIVE_VERIFIED")
        for w in t70.get("temoins") or []:
            if w.get("statut") != "OK":
                errors.append(f"tiles_canon_v7_0.json.{sid70}.{w.get('id')}: statut != OK")

    # Validation stricte du schéma JSON v8.0 (Archive v8.0 sanctuarisée)
    schema_v80 = json.loads(TILES_CANON_V8_0_SCHEMA_FILE.read_text(encoding="utf-8"))
    if not isinstance(schema_v80, dict) or "$defs" not in schema_v80:
        errors.append("contracts/tiles_canon_v8_0.schema.json invalide")
    v80_doc: dict[str, Any] = json.loads(TILES_CANON_V8_0_FILE.read_text(encoding="utf-8"))
    errors.extend(
        f"tiles_canon_v8_0.json: {e}"
        for e in validate_tiles_canon_v8_0(v80_doc, strict=True)
    )
    audit_v80 = audit_tiles_catalog_394_v8(v80_doc)
    if audit_v80["verdict_global"] != "OK":
        errors.extend(f"audit_394_v8[v8.0]: {e}" for e in audit_v80["errors"])

    v80_adapted_tiles = adapt_tiles_contract_for_studio(v80_doc)["tuiles_ciblees"]
    v80_verified_handlers, v80_noop_errors = check_active_tile_handlers_non_noop(v80_adapted_tiles)
    errors.extend(v80_noop_errors)
    if v80_verified_handlers != 30:
        errors.append(
            f"Nombre de profils v8.0 COEUR_BLANC_V8_0 invalide : attendu 30, obtenu {v80_verified_handlers}"
        )
    for sid80, t80 in sorted((v80_doc.get("tuiles_ciblees") or {}).items()):
        if t80.get("statut_conception") != "COEUR_BLANC_V8_0":
            errors.append(f"tiles_canon_v8_0.json.{sid80}: statut_conception != COEUR_BLANC_V8_0")
        if t80.get("engine_sync_status") != "ACTIVE_VERIFIED":
            errors.append(f"tiles_canon_v8_0.json.{sid80}: engine_sync_status != ACTIVE_VERIFIED")
        for w in t80.get("temoins") or []:
            if w.get("statut") != "OK":
                errors.append(f"tiles_canon_v8_0.json.{sid80}.{w.get('id')}: statut != OK")

    # Validation stricte du schéma JSON v8.1 et du Canon actif V8.1-Blanc (394 assises orientées sans joker Nid)
    schema_v81 = json.loads(TILES_CANON_V8_1_SCHEMA_FILE.read_text(encoding="utf-8"))
    if not isinstance(schema_v81, dict) or "$defs" not in schema_v81:
        errors.append("contracts/tiles_canon_v8_1.schema.json invalide")
    v81_doc: dict[str, Any] = json.loads(TILES_CANON_V8_1_FILE.read_text(encoding="utf-8"))
    errors.extend(
        f"tiles_canon_v8_1.json: {e}"
        for e in validate_tiles_canon_v8_1(v81_doc, strict=True)
    )
    audit_v81 = audit_tiles_catalog_394_v8(v81_doc, include_nid_joker=False)
    if audit_v81["verdict_global"] != "OK":
        errors.extend(f"audit_394_v8[v8.1]: {e}" for e in audit_v81["errors"])

    v81_adapted_tiles = adapt_tiles_contract_for_studio(v81_doc)["tuiles_ciblees"]
    v81_verified_handlers, v81_noop_errors = check_active_tile_handlers_non_noop(v81_adapted_tiles)
    errors.extend(v81_noop_errors)
    if v81_verified_handlers != 30:
        errors.append(
            f"Nombre de profils v8.1 COEUR_BLANC_V8_1 invalide : attendu 30, obtenu {v81_verified_handlers}"
        )
    v81_witnesses_total = 0
    v81_witnesses_ok = 0
    for sid81, t81 in sorted((v81_doc.get("tuiles_ciblees") or {}).items()):
        if t81.get("statut_conception") != "COEUR_BLANC_V8_1":
            errors.append(f"tiles_canon_v8_1.json.{sid81}: statut_conception != COEUR_BLANC_V8_1")
        if t81.get("engine_sync_status") != "ACTIVE_VERIFIED":
            errors.append(f"tiles_canon_v8_1.json.{sid81}: engine_sync_status != ACTIVE_VERIFIED")
        for w in t81.get("temoins") or []:
            v81_witnesses_total += 1
            if w.get("statut") == "OK":
                v81_witnesses_ok += 1
            else:
                errors.append(f"tiles_canon_v8_1.json.{sid81}.{w.get('id')}: statut != OK")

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

    # Répertoire multi-panels (`contracts/panels/`) : JSON bien formé requis, audit diagnostic non bloquant
    panels_summary = "0 panel"
    if not PANELS_DIR.is_dir():
        errors.append(f"Répertoire multi-panels manquant : {PANELS_DIR}")
    else:
        panel_jsons = sorted(
            p
            for p in PANELS_DIR.glob("*.json")
            if p.is_file() and not p.name.startswith("author_workspace")
        )
        if panel_jsons:
            try:
                batch = audit_panels_directory(PANELS_DIR, allow_draft=False)
                ok_cnt = sum(1 for r in batch["comparison"] if r["verdict"] == "OK")
                panels_summary = f"{len(panel_jsons)} panels ({ok_cnt} OK)"
            except (json.JSONDecodeError, TypeError, KeyError) as exc:
                errors.append(f"contracts/panels/: JSON mal formé ({exc})")

    if errors:
        raise RuntimeError(
            "VIOLATION Linter Tuiles / Audit 197 & 394 / Schémas v6.3..v9.0 :\n" + "\n".join(errors)
        )

    v63_mode = "DRAFT_V6_3" if v63_is_draft else "STRICT_V6_3"
    print(
        f"[5/10] Linter Tuiles + Audit 394 assises V9.0 + Schémas v6.3..v9.0 "
        f"({len(canon_tiles)} slots, {v90_verified_handlers}/30 v9.0 COEUR_BLANC_V9_0, "
        f"{v90_witnesses_ok}/{v90_witnesses_total} témoins OK, 0 no-op, {v63_mode}, STRICT_V6_4..V9_0, {panels_summary}) : OK"
    )


def verify_global_anti_vestiges() -> None:
    """Scanner global anti-vestiges + garde termes retirés v6.4..v9.0 sur les artefacts cibles."""
    guards: dict[str, Any] = json.loads(GUARDS_FILE.read_text(encoding="utf-8"))
    banned_patterns: list[str] = [str(p) for p in guards.get("banned_global_vestiges", [])]
    if not banned_patterns:
        raise RuntimeError("Liste 'banned_global_vestiges' vide dans studio_rules_guards.json")
    banned_v64_retired: list[str] = [str(p) for p in guards.get("banned_v6_4_retired_terms", [])]
    banned_v65_retired: list[str] = [str(p) for p in guards.get("banned_v6_5_retired_terms", [])]
    banned_v70_retired: list[str] = [str(p) for p in guards.get("banned_v7_0_retired_terms", [])]
    banned_v80_retired: list[str] = [str(p) for p in guards.get("banned_v8_0_retired_terms", [])]
    banned_v81_retired: list[str] = [str(p) for p in guards.get("banned_v8_1_retired_terms", [])]
    banned_v90_retired: list[str] = [str(p) for p in guards.get("banned_v9_0_retired_terms", [])]

    targets: list[Path] = []
    for f in sorted(CONTRACTS_DIR.glob("*.json")):
        if f.name == GUARDS_FILE.name:
            continue
        targets.append(f)
    targets.extend(sorted(DOCS_DATA_DIR.glob("*.json")))
    if STUDIO_CONTEXT_FILE.is_file():
        targets.append(STUDIO_CONTEXT_FILE)
    agents_dir = ROOT / ".agents"
    if agents_dir.is_dir():
        targets.extend(sorted(agents_dir.rglob("*.md")))

    errors: list[str] = []
    for path in targets:
        rel = path.relative_to(ROOT).as_posix()
        txt = path.read_text(encoding="utf-8")
        for pat in banned_patterns:
            if pat in txt:
                errors.append(f"{rel}: vestige interdit {pat!r} détecté")

    # Garde stricte des termes retirés v6.4 sur v6.4..v9.0 (archives v6.2/v6.3 isolées)
    v64_plus_targets: list[Path] = [
        p
        for p in (
            RULES_CANON_V6_4_FILE,
            INVARIANTS_V6_4_FILE,
            TILES_CANON_V6_4_FILE,
            STUDIO_CATALOG_V6_4_FILE,
            STUDIO_SPEC_V6_4_FILE,
            RULES_CANON_V6_5_FILE,
            INVARIANTS_V6_5_FILE,
            TILES_CANON_V6_5_FILE,
            STUDIO_CATALOG_V6_5_FILE,
            STUDIO_SPEC_V6_5_FILE,
            RULES_CANON_V7_0_FILE,
            INVARIANTS_V7_0_FILE,
            TILES_CANON_V7_0_FILE,
            STUDIO_CATALOG_V7_0_FILE,
            STUDIO_SPEC_V7_0_FILE,
            RULES_CANON_V8_0_FILE,
            INVARIANTS_V8_0_FILE,
            TILES_CANON_V8_0_FILE,
            STUDIO_CATALOG_V8_0_FILE,
            STUDIO_SPEC_V8_0_FILE,
            RULES_CANON_V8_1_FILE,
            INVARIANTS_V8_1_FILE,
            TILES_CANON_V8_1_FILE,
            STUDIO_CATALOG_V8_1_FILE,
            STUDIO_SPEC_V8_1_FILE,
            RULES_CANON_V9_0_FILE,
            INVARIANTS_V9_0_FILE,
            TILES_CANON_V9_0_FILE,
            STUDIO_CATALOG_V9_0_FILE,
            STUDIO_SPEC_V9_0_FILE,
            STUDIO_LIVRET_JS_FILE,
            STUDIO_CONTEXT_FILE,
        )
        if p.is_file()
    ]
    for path in v64_plus_targets:
        rel = path.relative_to(ROOT).as_posix()
        txt = path.read_text(encoding="utf-8")
        for pat in banned_v64_retired:
            if pat in txt:
                errors.append(f"{rel}: terme retiré v6.4 interdit {pat!r} détecté")

    # Garde stricte des termes retirés v6.5 sur v6.5..v9.0 (archives v6.2/v6.3/v6.4 isolées)
    v65_plus_targets: list[Path] = [
        p
        for p in (
            RULES_CANON_V6_5_FILE,
            INVARIANTS_V6_5_FILE,
            TILES_CANON_V6_5_FILE,
            STUDIO_CATALOG_V6_5_FILE,
            STUDIO_SPEC_V6_5_FILE,
            RULES_CANON_V7_0_FILE,
            INVARIANTS_V7_0_FILE,
            TILES_CANON_V7_0_FILE,
            STUDIO_CATALOG_V7_0_FILE,
            STUDIO_SPEC_V7_0_FILE,
            RULES_CANON_V8_0_FILE,
            INVARIANTS_V8_0_FILE,
            TILES_CANON_V8_0_FILE,
            STUDIO_CATALOG_V8_0_FILE,
            STUDIO_SPEC_V8_0_FILE,
            RULES_CANON_V8_1_FILE,
            INVARIANTS_V8_1_FILE,
            TILES_CANON_V8_1_FILE,
            STUDIO_CATALOG_V8_1_FILE,
            STUDIO_SPEC_V8_1_FILE,
            RULES_CANON_V9_0_FILE,
            INVARIANTS_V9_0_FILE,
            TILES_CANON_V9_0_FILE,
            STUDIO_CATALOG_V9_0_FILE,
            STUDIO_SPEC_V9_0_FILE,
            STUDIO_LIVRET_JS_FILE,
            STUDIO_CONTEXT_FILE,
        )
        if p.is_file()
    ]
    for path in v65_plus_targets:
        rel = path.relative_to(ROOT).as_posix()
        txt = path.read_text(encoding="utf-8")
        for pat in banned_v65_retired:
            if pat in txt:
                errors.append(f"{rel}: terme retiré v6.5 interdit {pat!r} détecté")

    # Garde stricte des termes retirés v7.0 sur les artefacts archive v7.0 (V8 restaure officiellement "Ponte")
    v70_archive_targets: list[Path] = [
        p
        for p in (
            RULES_CANON_V7_0_FILE,
            INVARIANTS_V7_0_FILE,
            TILES_CANON_V7_0_FILE,
            STUDIO_CATALOG_V7_0_FILE,
            STUDIO_SPEC_V7_0_FILE,
        )
        if p.is_file()
    ]
    for path in v70_archive_targets:
        rel = path.relative_to(ROOT).as_posix()
        txt = path.read_text(encoding="utf-8")
        for pat in banned_v70_retired:
            if re.search(rf"(?<!\w){re.escape(pat)}(?!\w)", txt):
                errors.append(f"{rel}: terme retiré v7.0 interdit {pat!r} détecté")
            if path != TILES_CANON_V7_0_FILE and re.search(
                rf"(?i)(?<!\w){re.escape(pat)}s?(?!\w)", txt
            ):
                errors.append(f"{rel}: variante de terme retiré v7.0 interdite {pat!r} détectée")
    if TILES_CANON_V7_0_FILE.is_file():
        t70_doc = json.loads(TILES_CANON_V7_0_FILE.read_text(encoding="utf-8"))
        for sid, tile in sorted((t70_doc.get("tuiles_ciblees") or {}).items()):
            rule_txt = " ".join(
                str(x or "")
                for x in (
                    (tile.get("carte_joueur") or {}).get("texte_regle", {}).get("face_1"),
                    (tile.get("tuile_plateau") or {}).get("mots_cles_plateau", {}).get("face_1"),
                )
            )
            for pat in banned_v70_retired:
                if re.search(rf"(?i)(?<!\w){re.escape(pat)}s?(?!\w)", rule_txt):
                    errors.append(
                        f"contracts/tiles_canon_v7_0.json[{sid}]: terme retiré v7.0 {pat!r} dans le texte de règle"
                    )

    # Garde stricte des termes retirés v8.0 sur les artefacts archive v8.0 & v8.1 (V9.0 restaure officiellement "Furtivité")
    v80_active_targets: list[Path] = [
        p
        for p in (
            RULES_CANON_V8_0_FILE,
            INVARIANTS_V8_0_FILE,
            TILES_CANON_V8_0_FILE,
            STUDIO_CATALOG_V8_0_FILE,
            STUDIO_SPEC_V8_0_FILE,
            RULES_CANON_V8_1_FILE,
            INVARIANTS_V8_1_FILE,
            TILES_CANON_V8_1_FILE,
            STUDIO_CATALOG_V8_1_FILE,
            STUDIO_SPEC_V8_1_FILE,
        )
        if p.is_file()
    ]
    for path in v80_active_targets:
        rel = path.relative_to(ROOT).as_posix()
        txt = path.read_text(encoding="utf-8")
        for pat in banned_v80_retired:
            if re.search(rf"(?<!\w){re.escape(pat)}(?!\w)", txt):
                errors.append(f"{rel}: terme retiré v8.0 interdit {pat!r} détecté")
            if path not in (TILES_CANON_V8_0_FILE, TILES_CANON_V8_1_FILE) and re.search(
                rf"(?i)(?<!\w){re.escape(pat)}s?(?!\w)", txt
            ):
                errors.append(f"{rel}: variante de terme retiré v8.0 interdite {pat!r} détectée")
    for archive_path_8 in (TILES_CANON_V8_0_FILE, TILES_CANON_V8_1_FILE):
        if archive_path_8.is_file():
            t8_doc = json.loads(archive_path_8.read_text(encoding="utf-8"))
            for sid, tile in sorted((t8_doc.get("tuiles_ciblees") or {}).items()):
                rule_txt = " ".join(
                    str(x or "")
                    for x in (
                        (tile.get("carte_joueur") or {}).get("texte_regle", {}).get("face_1"),
                        (tile.get("tuile_plateau") or {}).get("mots_cles_plateau", {}).get("face_1"),
                    )
                )
                for pat in banned_v80_retired:
                    if re.search(rf"(?i)(?<!\w){re.escape(pat)}s?(?!\w)", rule_txt):
                        errors.append(
                            f"{archive_path_8.relative_to(ROOT).as_posix()}[{sid}]: "
                            f"terme retiré v8.0 {pat!r} dans le texte de règle"
                        )

    # Garde stricte des termes retirés v8.1 sur les artefacts archive v8.1
    v81_active_targets: list[Path] = [
        p
        for p in (
            RULES_CANON_V8_1_FILE,
            INVARIANTS_V8_1_FILE,
            TILES_CANON_V8_1_FILE,
            STUDIO_CATALOG_V8_1_FILE,
            STUDIO_SPEC_V8_1_FILE,
            STUDIO_CANON_V8_1_JS_FILE,
        )
        if p.is_file()
    ]
    for path in v81_active_targets:
        rel = path.relative_to(ROOT).as_posix()
        if path == RULES_CANON_V8_1_FILE:
            r81_obj = json.loads(path.read_text(encoding="utf-8"))
            if isinstance(r81_obj, dict):
                r81_obj.pop("changelog_v8_1", None)
            txt = json.dumps(r81_obj, ensure_ascii=False)
        elif path == STUDIO_CANON_V8_1_JS_FILE:
            js_extract = (
                "const fs = require('fs'), vm = require('vm');\n"
                "const ctx = { window: {} }; vm.createContext(ctx);\n"
                f"new vm.Script(fs.readFileSync({json.dumps(path.as_posix())}, 'utf8'), "
                "{ filename: 'canon_v8_1_data.js' }).runInContext(ctx);\n"
                "const out = vm.runInContext(`(() => {\n"
                "  const rc = Object.assign({}, RULES_CANON_V8_1 || {}); delete rc.changelog_v8_1;\n"
                "  return JSON.stringify({\n"
                "    SIX_VERBES_COEUR_V8_1, QUATRE_FENETRES_TUILES_V8_1, REGLES_DIRECTRICES_TUILES_V8_1,\n"
                "    RULES_CANON_V8_1: rc, MODULE_ESSAIM_REGLES_NATIVES_V8_1, PHYSICAL_INVARIANTS_V8_1,\n"
                "    SPEC_FORMELLE_V8_1, REFERENTIEL_PICTOGRAMMES_V8_1, CANON_V8_1,\n"
                "    AUTHOR_WORKSPACE_INITIAL_V8_1\n"
                "  });\n"
                "})()`, ctx);\n"
                "process.stdout.write(out);\n"
            )
            txt = subprocess.run(
                ["node", "-"],
                input=js_extract,
                capture_output=True,
                text=True,
                encoding="utf-8",
                check=True,
            ).stdout
        else:
            txt = path.read_text(encoding="utf-8")
        for pat in banned_v81_retired:
            if pat == "frappe à blanc":
                hit = bool(re.search(rf"(?<!\w)(?<!zéro ){re.escape(pat)}(?!\w)", txt))
            else:
                hit = bool(re.search(rf"(?<!\w){re.escape(pat)}(?!\w)", txt))
            if hit:
                errors.append(f"{rel}: terme retiré v8.1 interdit {pat!r} détecté")

    # Garde stricte des termes retirés v9.0 (+ v8.1 + v8.0 hors "Furtivité") sur les fichiers actifs V9.0 + Livret + Contexte
    banned_v80_no_furtivite: list[str] = [p for p in banned_v80_retired if p.lower() != "furtivité"]
    v90_active_targets: list[Path] = [
        p
        for p in (
            RULES_CANON_V9_0_FILE,
            INVARIANTS_V9_0_FILE,
            TILES_CANON_V9_0_FILE,
            STUDIO_CATALOG_V9_0_FILE,
            STUDIO_SPEC_V9_0_FILE,
            STUDIO_CANON_V9_0_JS_FILE,
            STUDIO_LIVRET_JS_FILE,
            STUDIO_CONTEXT_FILE,
        )
        if p.is_file()
    ]
    for path in v90_active_targets:
        rel = path.relative_to(ROOT).as_posix()
        if path == RULES_CANON_V9_0_FILE:
            r90_obj = json.loads(path.read_text(encoding="utf-8"))
            if isinstance(r90_obj, dict):
                r90_obj.pop("changelog_v9_0", None)
            txt = json.dumps(r90_obj, ensure_ascii=False)
        elif path == STUDIO_CANON_V9_0_JS_FILE:
            js_extract_90 = (
                "const fs = require('fs'), vm = require('vm');\n"
                "const ctx = { window: {} }; vm.createContext(ctx);\n"
                f"new vm.Script(fs.readFileSync({json.dumps(path.as_posix())}, 'utf8'), "
                "{ filename: 'canon_v9_0_data.js' }).runInContext(ctx);\n"
                "const out = vm.runInContext(`(() => {\n"
                "  const rc = Object.assign({}, RULES_CANON_V9_0 || {}); delete rc.changelog_v9_0;\n"
                "  return JSON.stringify({\n"
                "    CINQ_VERBES_COEUR_V9_0, QUATRE_FENETRES_TUILES_V9_0, REGLES_DIRECTRICES_TUILES_V9_0,\n"
                "    RULES_CANON_V9_0: rc, MODULE_ESSAIM_REGLES_NATIVES_V9_0, PHYSICAL_INVARIANTS_V9_0,\n"
                "    SPEC_FORMELLE_V9_0, REFERENTIEL_PICTOGRAMMES_V9_0, CANON_V9_0,\n"
                "    AUTHOR_WORKSPACE_INITIAL_V9_0\n"
                "  });\n"
                "})()`, ctx);\n"
                "process.stdout.write(out);\n"
            )
            txt = subprocess.run(
                ["node", "-"],
                input=js_extract_90,
                capture_output=True,
                text=True,
                encoding="utf-8",
                check=True,
            ).stdout
        else:
            txt = path.read_text(encoding="utf-8")
        for pat in banned_v90_retired:
            if re.search(rf"(?<!\w){re.escape(pat)}(?!\w)", txt):
                errors.append(f"{rel}: terme retiré v9.0 interdit {pat!r} détecté")
        for pat in banned_v81_retired:
            if pat == "frappe à blanc":
                hit = bool(re.search(rf"(?<!\w)(?<!zéro ){re.escape(pat)}(?!\w)", txt))
            else:
                hit = bool(re.search(rf"(?<!\w){re.escape(pat)}(?!\w)", txt))
            if hit:
                errors.append(f"{rel}: terme retiré v8.1 interdit {pat!r} détecté")
        for pat in banned_v80_no_furtivite:
            if re.search(rf"(?<!\w){re.escape(pat)}(?!\w)", txt):
                errors.append(f"{rel}: terme retiré v8.0 interdit {pat!r} détecté")

    if errors:
        raise RuntimeError("VIOLATION Scanner Global Anti-Vestiges :\n" + "\n".join(errors))
    print(
        f"[6/10] Scanner global anti-vestiges ({len(targets)} fichiers + "
        f"{len(v64_plus_targets)} cibles v6.4+ + {len(v65_plus_targets)} cibles v6.5+ + "
        f"{len(v70_archive_targets)} archives v7.0 + {len(v80_active_targets)} archives v8.0/v8.1 + "
        f"{len(v90_active_targets)} cibles actives V9.0) : OK"
    )


def _check_canon_v6_4_js_vm(canon_js_path: Path) -> dict[str, Any]:
    """Valide `docs/data/canon_v6_4_data.js` via Node `new vm.Script()` et renvoie ses métriques clés."""
    js_script = (
        "const fs = require('fs');\n"
        "const vm = require('vm');\n"
        "const ctx = { window: {} };\n"
        "vm.createContext(ctx);\n"
        f"const src = fs.readFileSync({json.dumps(canon_js_path.as_posix())}, 'utf8');\n"
        "new vm.Script(src, { filename: 'docs/data/canon_v6_4_data.js' }).runInContext(ctx);\n"
        "const out = vm.runInContext(\n"
        "  '({ verbes: Object.keys(SIX_VERBES_COEUR_V6_4 || {}), '\n"
        "  + 'invariants: (PHYSICAL_INVARIANTS_V6_4 || []).map(x => x.id), '\n"
        "  + 'pictos: Object.keys(REFERENTIEL_PICTOGRAMMES_V6_4 || {}), '\n"
        "  + 'slots_v64: Object.keys((CANON_V6_4 && CANON_V6_4.tuiles_ciblees) || {}), '\n"
        "  + 'slots_v63: Object.keys((CANON_V6_3_PASSE1 && CANON_V6_3_PASSE1.tuiles_ciblees) || {}) })', ctx);\n"
        "process.stdout.write(JSON.stringify(out));\n"
    )
    proc = subprocess.run(
        ["node", "-"],
        input=js_script,
        capture_output=True,
        text=True,
        encoding="utf-8",
        check=True,
    )
    return dict(json.loads(proc.stdout))


def _check_canon_v6_5_js_vm(canon_js_path: Path) -> dict[str, Any]:
    """Valide `docs/data/canon_v6_5_data.js` via Node `new vm.Script()` et renvoie ses métriques clés."""
    js_script = (
        "const fs = require('fs');\n"
        "const vm = require('vm');\n"
        "const ctx = { window: {} };\n"
        "vm.createContext(ctx);\n"
        f"const src = fs.readFileSync({json.dumps(canon_js_path.as_posix())}, 'utf8');\n"
        "new vm.Script(src, { filename: 'docs/data/canon_v6_5_data.js' }).runInContext(ctx);\n"
        "const out = vm.runInContext(\n"
        "  '({ verbes: Object.keys(SIX_VERBES_COEUR_V6_5 || {}), '\n"
        "  + 'invariants: (PHYSICAL_INVARIANTS_V6_5 || []).map(x => x.id), '\n"
        "  + 'pictos: Object.keys(REFERENTIEL_PICTOGRAMMES_V6_5 || {}), '\n"
        "  + 'slots_v65: Object.keys((CANON_V6_5 && CANON_V6_5.tuiles_ciblees) || {}), '\n"
        "  + 'slots_v64: Object.keys((CANON_V6_4_ARCHIVE && CANON_V6_4_ARCHIVE.tuiles_ciblees) || {}), '\n"
        "  + 'slots_v63: Object.keys((CANON_V6_3_PASSE1 && CANON_V6_3_PASSE1.tuiles_ciblees) || {}) })', ctx);\n"
        "process.stdout.write(JSON.stringify(out));\n"
    )
    proc = subprocess.run(
        ["node", "-"],
        input=js_script,
        capture_output=True,
        text=True,
        encoding="utf-8",
        check=True,
    )
    return dict(json.loads(proc.stdout))


def _check_canon_v7_0_js_vm(canon_js_path: Path) -> dict[str, Any]:
    """Valide `docs/data/canon_v7_0_data.js` via Node `new vm.Script()` et renvoie ses métriques clés."""
    js_script = (
        "const fs = require('fs');\n"
        "const vm = require('vm');\n"
        "const ctx = { window: {} };\n"
        "vm.createContext(ctx);\n"
        f"const src = fs.readFileSync({json.dumps(canon_js_path.as_posix())}, 'utf8');\n"
        "new vm.Script(src, { filename: 'docs/data/canon_v7_0_data.js' }).runInContext(ctx);\n"
        "const out = vm.runInContext(\n"
        "  '({ verbes: Object.keys(HUIT_VERBES_COEUR_V7_0 || {}), '\n"
        "  + 'invariants: (PHYSICAL_INVARIANTS_V7_0 || []).map(x => x.id), '\n"
        "  + 'pictos: Object.keys(REFERENTIEL_PICTOGRAMMES_V7_0 || {}), '\n"
        "  + 'slots_v70: Object.keys((CANON_V7_0 && CANON_V7_0.tuiles_ciblees) || {}), '\n"
        "  + 'slots_v65: Object.keys((CANON_V6_5_ARCHIVE && CANON_V6_5_ARCHIVE.tuiles_ciblees) || {}), '\n"
        "  + 'slots_v64: Object.keys((CANON_V6_4_ARCHIVE && CANON_V6_4_ARCHIVE.tuiles_ciblees) || {}), '\n"
        "  + 'slots_v63: Object.keys((CANON_V6_3_PASSE1 && CANON_V6_3_PASSE1.tuiles_ciblees) || {}) })', ctx);\n"
        "process.stdout.write(JSON.stringify(out));\n"
    )
    proc = subprocess.run(
        ["node", "-"],
        input=js_script,
        capture_output=True,
        text=True,
        encoding="utf-8",
        check=True,
    )
    return dict(json.loads(proc.stdout))


def _check_canon_v8_0_js_vm(canon_js_path: Path) -> dict[str, Any]:
    """Valide `docs/data/canon_v8_0_data.js` via Node `new vm.Script()` et renvoie ses métriques clés."""
    js_script = (
        "const fs = require('fs');\n"
        "const vm = require('vm');\n"
        "const ctx = { window: {} };\n"
        "vm.createContext(ctx);\n"
        f"const src = fs.readFileSync({json.dumps(canon_js_path.as_posix())}, 'utf8');\n"
        "new vm.Script(src, { filename: 'docs/data/canon_v8_0_data.js' }).runInContext(ctx);\n"
        "const out = vm.runInContext(\n"
        "  '({ verbes: Object.keys(SIX_VERBES_COEUR_V8_0 || {}), '\n"
        "  + 'fenetres: Object.keys(QUATRE_FENETRES_TUILES_V8_0 || {}), '\n"
        "  + 'invariants: (PHYSICAL_INVARIANTS_V8_0 || []).map(x => x.id), '\n"
        "  + 'pictos: Object.keys(REFERENTIEL_PICTOGRAMMES_V8_0 || {}), '\n"
        "  + 'slots_v80: Object.keys((CANON_V8_0 && CANON_V8_0.tuiles_ciblees) || {}), '\n"
        "  + 'slots_v70: Object.keys((CANON_V7_0_ARCHIVE && CANON_V7_0_ARCHIVE.tuiles_ciblees) || {}), '\n"
        "  + 'slots_v65: Object.keys((CANON_V6_5_ARCHIVE && CANON_V6_5_ARCHIVE.tuiles_ciblees) || {}), '\n"
        "  + 'slots_v64: Object.keys((CANON_V6_4_ARCHIVE && CANON_V6_4_ARCHIVE.tuiles_ciblees) || {}), '\n"
        "  + 'slots_v63: Object.keys((CANON_V6_3_PASSE1 && CANON_V6_3_PASSE1.tuiles_ciblees) || {}) })', ctx);\n"
        "process.stdout.write(JSON.stringify(out));\n"
    )
    proc = subprocess.run(
        ["node", "-"],
        input=js_script,
        capture_output=True,
        text=True,
        encoding="utf-8",
        check=True,
    )
    return dict(json.loads(proc.stdout))


def _check_canon_v8_1_js_vm(canon_js_path: Path) -> dict[str, Any]:
    """Valide `docs/data/canon_v8_1_data.js` via Node `new vm.Script()` et renvoie ses métriques clés."""
    js_script = (
        "const fs = require('fs');\n"
        "const vm = require('vm');\n"
        "const ctx = { window: {} };\n"
        "vm.createContext(ctx);\n"
        f"const src = fs.readFileSync({json.dumps(canon_js_path.as_posix())}, 'utf8');\n"
        "new vm.Script(src, { filename: 'docs/data/canon_v8_1_data.js' }).runInContext(ctx);\n"
        "const out = vm.runInContext(\n"
        "  '({ verbes: Object.keys(SIX_VERBES_COEUR_V8_1 || {}), '\n"
        "  + 'fenetres: Object.keys(QUATRE_FENETRES_TUILES_V8_1 || {}), '\n"
        "  + 'invariants: (PHYSICAL_INVARIANTS_V8_1 || []).map(x => x.id), '\n"
        "  + 'pictos: Object.keys(REFERENTIEL_PICTOGRAMMES_V8_1 || {}), '\n"
        "  + 'slots_v81: Object.keys((CANON_V8_1 && CANON_V8_1.tuiles_ciblees) || {}), '\n"
        "  + 'slots_v80: Object.keys((CANON_V8_0_ARCHIVE && CANON_V8_0_ARCHIVE.tuiles_ciblees) || {}), '\n"
        "  + 'slots_v70: Object.keys((CANON_V7_0_ARCHIVE && CANON_V7_0_ARCHIVE.tuiles_ciblees) || {}), '\n"
        "  + 'slots_v65: Object.keys((CANON_V6_5_ARCHIVE && CANON_V6_5_ARCHIVE.tuiles_ciblees) || {}), '\n"
        "  + 'slots_v64: Object.keys((CANON_V6_4_ARCHIVE && CANON_V6_4_ARCHIVE.tuiles_ciblees) || {}), '\n"
        "  + 'slots_v63: Object.keys((CANON_V6_3_PASSE1 && CANON_V6_3_PASSE1.tuiles_ciblees) || {}) })', ctx);\n"
        "process.stdout.write(JSON.stringify(out));\n"
    )
    proc = subprocess.run(
        ["node", "-"],
        input=js_script,
        capture_output=True,
        text=True,
        encoding="utf-8",
        check=True,
    )
    return dict(json.loads(proc.stdout))


def _check_canon_v9_0_js_vm(canon_js_path: Path) -> dict[str, Any]:
    """Valide `docs/data/canon_v9_0_data.js` via Node `new vm.Script()` et renvoie ses métriques clés."""
    js_script = (
        "const fs = require('fs');\n"
        "const vm = require('vm');\n"
        "const ctx = { window: {} };\n"
        "vm.createContext(ctx);\n"
        f"const src = fs.readFileSync({json.dumps(canon_js_path.as_posix())}, 'utf8');\n"
        "new vm.Script(src, { filename: 'docs/data/canon_v9_0_data.js' }).runInContext(ctx);\n"
        "const out = vm.runInContext(\n"
        "  '({ verbes: Object.keys(CINQ_VERBES_COEUR_V9_0 || {}), '\n"
        "  + 'fenetres: Object.keys(QUATRE_FENETRES_TUILES_V9_0 || {}), '\n"
        "  + 'invariants: (PHYSICAL_INVARIANTS_V9_0 || []).map(x => x.id), '\n"
        "  + 'pictos: Object.keys(REFERENTIEL_PICTOGRAMMES_V9_0 || {}), '\n"
        "  + 'slots_v90: Object.keys((CANON_V9_0 && CANON_V9_0.tuiles_ciblees) || {}), '\n"
        "  + 'slots_v81: Object.keys((CANON_V8_1_ARCHIVE && CANON_V8_1_ARCHIVE.tuiles_ciblees) || {}), '\n"
        "  + 'slots_v80: Object.keys((CANON_V8_0_ARCHIVE && CANON_V8_0_ARCHIVE.tuiles_ciblees) || {}), '\n"
        "  + 'slots_v70: Object.keys((CANON_V7_0_ARCHIVE && CANON_V7_0_ARCHIVE.tuiles_ciblees) || {}), '\n"
        "  + 'slots_v65: Object.keys((CANON_V6_5_ARCHIVE && CANON_V6_5_ARCHIVE.tuiles_ciblees) || {}), '\n"
        "  + 'slots_v64: Object.keys((CANON_V6_4_ARCHIVE && CANON_V6_4_ARCHIVE.tuiles_ciblees) || {}), '\n"
        "  + 'slots_v63: Object.keys((CANON_V6_3_PASSE1 && CANON_V6_3_PASSE1.tuiles_ciblees) || {}) })', ctx);\n"
        "process.stdout.write(JSON.stringify(out));\n"
    )
    proc = subprocess.run(
        ["node", "-"],
        input=js_script,
        capture_output=True,
        text=True,
        encoding="utf-8",
        check=True,
    )
    return dict(json.loads(proc.stdout))


def verify_studio_coherence() -> None:
    """Vérifie la cohérence SSOT v9.0 (Studio & runtime PyPy actifs) + archives v8.1/v8.0/v7.0/v6.5/v6.4/v6.2."""
    studio_lock_file = ROOT / "data" / "studio_lock.json"
    for req_file in (
        RULES_CANON_FILE,
        INVARIANTS_FILE,
        TILES_CANON_FILE,
        RULES_CANON_V6_4_FILE,
        INVARIANTS_V6_4_FILE,
        TILES_CANON_V6_4_FILE,
        RULES_CANON_V6_5_FILE,
        INVARIANTS_V6_5_FILE,
        TILES_CANON_V6_5_FILE,
        RULES_CANON_V7_0_FILE,
        INVARIANTS_V7_0_FILE,
        TILES_CANON_V7_0_FILE,
        RULES_CANON_V8_0_FILE,
        INVARIANTS_V8_0_FILE,
        TILES_CANON_V8_0_FILE,
        RULES_CANON_V8_1_FILE,
        INVARIANTS_V8_1_FILE,
        TILES_CANON_V8_1_FILE,
        RULES_CANON_V9_0_FILE,
        INVARIANTS_V9_0_FILE,
        TILES_CANON_V9_0_FILE,
        STUDIO_CATALOG_FILE,
        STUDIO_SPEC_FILE,
        STUDIO_JS_FILE,
        STUDIO_LIVRET_JS_FILE,
        STUDIO_CATALOG_V6_4_FILE,
        STUDIO_SPEC_V6_4_FILE,
        STUDIO_CANON_V6_4_JS_FILE,
        STUDIO_CATALOG_V6_5_FILE,
        STUDIO_SPEC_V6_5_FILE,
        STUDIO_CANON_V6_5_JS_FILE,
        STUDIO_CATALOG_V7_0_FILE,
        STUDIO_SPEC_V7_0_FILE,
        STUDIO_CANON_V7_0_JS_FILE,
        STUDIO_CATALOG_V8_0_FILE,
        STUDIO_SPEC_V8_0_FILE,
        STUDIO_CANON_V8_0_JS_FILE,
        STUDIO_CATALOG_V8_1_FILE,
        STUDIO_SPEC_V8_1_FILE,
        STUDIO_CANON_V8_1_JS_FILE,
        STUDIO_CATALOG_V9_0_FILE,
        STUDIO_SPEC_V9_0_FILE,
        STUDIO_CANON_V9_0_JS_FILE,
        SPEC_BUNDLE_FILE,
        studio_lock_file,
    ):
        if not req_file.is_file():
            raise FileNotFoundError(f"Fichier SSOT/Studio manquant : {req_file}")

    invariants_doc: dict[str, Any] = json.loads(INVARIANTS_FILE.read_text(encoding="utf-8"))
    invariants_v64_doc: dict[str, Any] = json.loads(INVARIANTS_V6_4_FILE.read_text(encoding="utf-8"))
    invariants_v65_doc: dict[str, Any] = json.loads(INVARIANTS_V6_5_FILE.read_text(encoding="utf-8"))
    invariants_v70_doc: dict[str, Any] = json.loads(INVARIANTS_V7_0_FILE.read_text(encoding="utf-8"))
    invariants_v80_doc: dict[str, Any] = json.loads(INVARIANTS_V8_0_FILE.read_text(encoding="utf-8"))
    invariants_v81_doc: dict[str, Any] = json.loads(INVARIANTS_V8_1_FILE.read_text(encoding="utf-8"))
    invariants_v90_doc: dict[str, Any] = json.loads(INVARIANTS_V9_0_FILE.read_text(encoding="utf-8"))
    spec_doc: dict[str, Any] = json.loads(STUDIO_SPEC_FILE.read_text(encoding="utf-8"))
    spec_v64_doc: dict[str, Any] = json.loads(STUDIO_SPEC_V6_4_FILE.read_text(encoding="utf-8"))
    catalog_v64: dict[str, Any] = json.loads(STUDIO_CATALOG_V6_4_FILE.read_text(encoding="utf-8"))
    spec_v65_doc: dict[str, Any] = json.loads(STUDIO_SPEC_V6_5_FILE.read_text(encoding="utf-8"))
    catalog_v65: dict[str, Any] = json.loads(STUDIO_CATALOG_V6_5_FILE.read_text(encoding="utf-8"))
    spec_v70_doc: dict[str, Any] = json.loads(STUDIO_SPEC_V7_0_FILE.read_text(encoding="utf-8"))
    catalog_v70: dict[str, Any] = json.loads(STUDIO_CATALOG_V7_0_FILE.read_text(encoding="utf-8"))
    spec_v80_doc: dict[str, Any] = json.loads(STUDIO_SPEC_V8_0_FILE.read_text(encoding="utf-8"))
    catalog_v80: dict[str, Any] = json.loads(STUDIO_CATALOG_V8_0_FILE.read_text(encoding="utf-8"))
    spec_v81_doc: dict[str, Any] = json.loads(STUDIO_SPEC_V8_1_FILE.read_text(encoding="utf-8"))
    catalog_v81: dict[str, Any] = json.loads(STUDIO_CATALOG_V8_1_FILE.read_text(encoding="utf-8"))
    spec_v90_doc: dict[str, Any] = json.loads(STUDIO_SPEC_V9_0_FILE.read_text(encoding="utf-8"))
    catalog_v90: dict[str, Any] = json.loads(STUDIO_CATALOG_V9_0_FILE.read_text(encoding="utf-8"))
    bundle: dict[str, Any] = json.loads(SPEC_BUNDLE_FILE.read_text(encoding="utf-8"))
    lock_doc: dict[str, Any] = json.loads(studio_lock_file.read_text(encoding="utf-8"))
    studio_js = _load_studio_js_catalog_and_axes(STUDIO_JS_FILE)
    v64_js_meta = _check_canon_v6_4_js_vm(STUDIO_CANON_V6_4_JS_FILE)
    v65_js_meta = _check_canon_v6_5_js_vm(STUDIO_CANON_V6_5_JS_FILE)
    v70_js_meta = _check_canon_v7_0_js_vm(STUDIO_CANON_V7_0_JS_FILE)
    v80_js_meta = _check_canon_v8_0_js_vm(STUDIO_CANON_V8_0_JS_FILE)
    v81_js_meta = _check_canon_v8_1_js_vm(STUDIO_CANON_V8_1_JS_FILE)
    v90_js_meta = _check_canon_v9_0_js_vm(STUDIO_CANON_V9_0_JS_FILE)

    errors: list[str] = []

    # 0. Registres permanents d'invariants : INV-01..INV-22 (archives v6.2..v6.5) & INV-01..INV-18 (archives v7.0..v8.1 + actif v9.0)
    expected_inv_ids_22 = [f"INV-{i:02d}" for i in range(1, 23)]
    expected_inv_ids_18 = [f"INV-{i:02d}" for i in range(1, 19)]
    for lbl, doc in (
        ("physical_and_edge_invariants.json", invariants_doc),
        ("physical_and_edge_invariants_v6_4.json", invariants_v64_doc),
        ("physical_and_edge_invariants_v6_5.json", invariants_v65_doc),
    ):
        inv_ids = [str(item.get("id", "")) for item in doc.get("invariants", [])]
        if inv_ids != expected_inv_ids_22:
            errors.append(
                f"Registre invariants archive invalide ({lbl}) : attendu INV-01..INV-22, obtenu {inv_ids}"
            )
    for lbl18, doc18 in (
        ("physical_and_edge_invariants_v7_0.json", invariants_v70_doc),
        ("physical_and_edge_invariants_v8_0.json", invariants_v80_doc),
        ("physical_and_edge_invariants_v8_1.json", invariants_v81_doc),
        ("physical_and_edge_invariants_v9_0.json", invariants_v90_doc),
    ):
        inv_ids_18 = [str(item.get("id", "")) for item in doc18.get("invariants", [])]
        if inv_ids_18 != expected_inv_ids_18:
            errors.append(
                f"Registre invariants invalide ({lbl18}) : attendu INV-01..INV-18, obtenu {inv_ids_18}"
            )

    # 0b. Cohérence Studio archives v6.4..v8.1 et actif v9.0
    if str(spec_v64_doc.get("schema_version")) != "6.4.0":
        errors.append(
            f"docs/data/spec_formelle_v6_4.json schema_version attendu '6.4.0', obtenu {spec_v64_doc.get('schema_version')!r}"
        )
    if str(catalog_v64.get("schema_version")) != "6.4.0":
        errors.append(
            f"docs/data/catalog_v6_4.json schema_version attendu '6.4.0', obtenu {catalog_v64.get('schema_version')!r}"
        )
    if str(spec_v65_doc.get("schema_version")) != "6.5.0":
        errors.append(
            f"docs/data/spec_formelle_v6_5.json schema_version attendu '6.5.0', obtenu {spec_v65_doc.get('schema_version')!r}"
        )
    if str(catalog_v65.get("schema_version")) != "6.5.0":
        errors.append(
            f"docs/data/catalog_v6_5.json schema_version attendu '6.5.0', obtenu {catalog_v65.get('schema_version')!r}"
        )
    if str(spec_v70_doc.get("schema_version")) != "7.0.0":
        errors.append(
            f"docs/data/spec_formelle_v7_0.json schema_version attendu '7.0.0', obtenu {spec_v70_doc.get('schema_version')!r}"
        )
    if str(catalog_v70.get("schema_version")) != "7.0.0":
        errors.append(
            f"docs/data/catalog_v7_0.json schema_version attendu '7.0.0', obtenu {catalog_v70.get('schema_version')!r}"
        )
    if str(spec_v80_doc.get("schema_version")) != "8.0.0":
        errors.append(
            f"docs/data/spec_formelle_v8_0.json schema_version attendu '8.0.0', obtenu {spec_v80_doc.get('schema_version')!r}"
        )
    if str(catalog_v80.get("schema_version")) != "8.0.0":
        errors.append(
            f"docs/data/catalog_v8_0.json schema_version attendu '8.0.0', obtenu {catalog_v80.get('schema_version')!r}"
        )
    if str(spec_v81_doc.get("schema_version")) != "8.1.0":
        errors.append(
            f"docs/data/spec_formelle_v8_1.json schema_version attendu '8.1.0', obtenu {spec_v81_doc.get('schema_version')!r}"
        )
    if str(catalog_v81.get("schema_version")) != "8.1.0":
        errors.append(
            f"docs/data/catalog_v8_1.json schema_version attendu '8.1.0', obtenu {catalog_v81.get('schema_version')!r}"
        )
    if str(spec_v90_doc.get("schema_version")) != "9.0.0":
        errors.append(
            f"docs/data/spec_formelle_v9_0.json schema_version attendu '9.0.0', obtenu {spec_v90_doc.get('schema_version')!r}"
        )
    if str(catalog_v90.get("schema_version")) != "9.0.0":
        errors.append(
            f"docs/data/catalog_v9_0.json schema_version attendu '9.0.0', obtenu {catalog_v90.get('schema_version')!r}"
        )
    if str(lock_doc.get("studio_version")) != "v9.0" or str(lock_doc.get("schema_version")) != "9.0.0":
        errors.append(
            f"data/studio_lock.json doit déclarer studio_version='v9.0' & schema_version='9.0.0' "
            f"(obtenu {lock_doc.get('studio_version')!r} / {lock_doc.get('schema_version')!r})"
        )
    if len(v64_js_meta.get("verbes", [])) != 6 or len(v64_js_meta.get("slots_v64", [])) != 30:
        errors.append("Archive docs/data/canon_v6_4_data.js corrompue")
    if len(v65_js_meta.get("verbes", [])) != 6 or len(v65_js_meta.get("slots_v65", [])) != 30:
        errors.append("Archive docs/data/canon_v6_5_data.js corrompue")
    if len(v70_js_meta.get("verbes", [])) != 8 or len(v70_js_meta.get("slots_v70", [])) != 30:
        errors.append("Archive docs/data/canon_v7_0_data.js corrompue")
    if len(v80_js_meta.get("verbes", [])) != 6:
        errors.append(f"SIX_VERBES_COEUR_V8_0 doit contenir 6 verbes, obtenu {v80_js_meta.get('verbes')}")
    if len(v80_js_meta.get("fenetres", [])) != 4:
        errors.append(f"QUATRE_FENETRES_TUILES_V8_0 doit contenir 4 fenêtres, obtenu {v80_js_meta.get('fenetres')}")
    if v80_js_meta.get("invariants") != expected_inv_ids_18:
        errors.append("PHYSICAL_INVARIANTS_V8_0 dans canon_v8_0_data.js != INV-01..INV-18")
    pictos_v80 = list(v80_js_meta.get("pictos", []))
    if (
        len(pictos_v80) != 24
        or "PIC_VIGIE" not in pictos_v80
        or "PIC_ECAILLE" in pictos_v80
        or "PIC_SURCHAUFFE" in pictos_v80
    ):
        errors.append(
            f"REFERENTIEL_PICTOGRAMMES_V8_0 invalide (len={len(pictos_v80)}, PIC_VIGIE={'PIC_VIGIE' in pictos_v80})"
        )
    if (
        len(v80_js_meta.get("slots_v80", [])) != 30
        or len(v80_js_meta.get("slots_v70", [])) != 30
        or len(v80_js_meta.get("slots_v65", [])) != 30
        or len(v80_js_meta.get("slots_v64", [])) != 30
        or len(v80_js_meta.get("slots_v63", [])) != 30
    ):
        errors.append(
            "Archive canon_v8_0_data.js (CANON_V8_0 / V7_0 / V6_5 / V6_4 / V6_3) doit contenir 30 tuiles chacun"
        )
    if len(v81_js_meta.get("verbes", [])) != 6:
        errors.append(f"SIX_VERBES_COEUR_V8_1 doit contenir 6 verbes, obtenu {v81_js_meta.get('verbes')}")
    if len(v81_js_meta.get("fenetres", [])) != 4:
        errors.append(f"QUATRE_FENETRES_TUILES_V8_1 doit contenir 4 fenêtres, obtenu {v81_js_meta.get('fenetres')}")
    if v81_js_meta.get("invariants") != expected_inv_ids_18:
        errors.append("PHYSICAL_INVARIANTS_V8_1 dans canon_v8_1_data.js != INV-01..INV-18")
    pictos_v81 = list(v81_js_meta.get("pictos", []))
    if (
        len(pictos_v81) != 24
        or "PIC_VIGIE" not in pictos_v81
        or "PIC_CHAMANE" not in pictos_v81
        or "PIC_ECAILLE" in pictos_v81
        or "PIC_SURCHAUFFE" in pictos_v81
    ):
        errors.append(
            f"REFERENTIEL_PICTOGRAMMES_V8_1 invalide (len={len(pictos_v81)}, PIC_CHAMANE={'PIC_CHAMANE' in pictos_v81})"
        )
    if (
        len(v81_js_meta.get("slots_v81", [])) != 30
        or len(v81_js_meta.get("slots_v80", [])) != 30
        or len(v81_js_meta.get("slots_v70", [])) != 30
        or len(v81_js_meta.get("slots_v65", [])) != 30
        or len(v81_js_meta.get("slots_v64", [])) != 30
        or len(v81_js_meta.get("slots_v63", [])) != 30
    ):
        errors.append(
            "Archive canon_v8_1_data.js (CANON_V8_1 / V8_0 / V7_0 / V6_5 / V6_4 / V6_3) "
            "doivent contenir 30 tuiles chacun"
        )

    if len(v90_js_meta.get("verbes", [])) != 5:
        errors.append(f"CINQ_VERBES_COEUR_V9_0 doit contenir 5 verbes, obtenu {v90_js_meta.get('verbes')}")
    if len(v90_js_meta.get("fenetres", [])) != 4:
        errors.append(f"QUATRE_FENETRES_TUILES_V9_0 doit contenir 4 fenêtres, obtenu {v90_js_meta.get('fenetres')}")
    if v90_js_meta.get("invariants") != expected_inv_ids_18:
        errors.append("PHYSICAL_INVARIANTS_V9_0 dans canon_v9_0_data.js != INV-01..INV-18")
    pictos_v90 = list(v90_js_meta.get("pictos", []))
    if (
        len(pictos_v90) != 24
        or "PIC_VIGIE" not in pictos_v90
        or "PIC_FURTIVITE" not in pictos_v90
        or "PIC_SABOTEUR_SAC" not in pictos_v90
        or "PIC_ECAILLE" in pictos_v90
        or "PIC_SURCHAUFFE" in pictos_v90
    ):
        errors.append(
            f"REFERENTIEL_PICTOGRAMMES_V9_0 invalide (len={len(pictos_v90)}, PIC_FURTIVITE={'PIC_FURTIVITE' in pictos_v90})"
        )
    if (
        len(v90_js_meta.get("slots_v90", [])) != 30
        or len(v90_js_meta.get("slots_v81", [])) != 30
        or len(v90_js_meta.get("slots_v80", [])) != 30
        or len(v90_js_meta.get("slots_v70", [])) != 30
        or len(v90_js_meta.get("slots_v65", [])) != 30
        or len(v90_js_meta.get("slots_v64", [])) != 30
        or len(v90_js_meta.get("slots_v63", [])) != 30
    ):
        errors.append(
            "CANON_V9_0 / CANON_V8_1_ARCHIVE / CANON_V8_0_ARCHIVE / CANON_V7_0_ARCHIVE / "
            "CANON_V6_5_ARCHIVE / CANON_V6_4_ARCHIVE / CANON_V6_3_PASSE1 doivent contenir 30 tuiles chacun"
        )

    # 1. Cohérence spec_formelle_v9_0.json <-> bundle (runtime PyPy v9.0 actif)
    if bundle.get("spec_formelle_v6_0") != spec_v90_doc:
        errors.append(
            "Désynchronisation entre docs/data/spec_formelle_v9_0.json et "
            "data/spec_bundle_v6_0.json['spec_formelle_v6_0']"
        )
    _ = spec_doc  # Archive v6.2 toujours présente dans docs/data/spec_formelle_v6_0.json

    from engine.state import (
        CANONICAL_DOTATION,
        CANONICAL_PROFIL_PISTE,
        V9_COL_EVOLUTION,
        v9_tactic_advances_towards_heart,
        v9_tactic_has_seuil_plus_one,
    )

    # 2. Châssis canonique unique P5_12233 : docs/data/catalog_v9_0.json <-> engine.state
    topos_cat = catalog_v90.get("topologies", {})
    if CANONICAL_PROFIL_PISTE not in topos_cat:
        errors.append(
            f"Topologie canonique {CANONICAL_PROFIL_PISTE!r} absente de docs/data/catalog_v9_0.json"
        )
    else:
        cat_dot = tuple(
            int(x) for x in topos_cat[CANONICAL_PROFIL_PISTE]["seuil_imprime_et_dotation"]
        )
        if cat_dot != CANONICAL_DOTATION:
            errors.append(
                f"Dotation {CANONICAL_PROFIL_PISTE} dans catalog_v9_0.json ({cat_dot}) != "
                f"engine.state.CANONICAL_DOTATION ({CANONICAL_DOTATION})"
            )

    # 3. Cohérence Studio <-> spec_bundle & verrouillage placement initial v9.0
    studio_axes_raw: list[dict[str, Any]] = studio_js["CHASSIS_AXES_SPEC"]
    bundle_axes_raw: list[dict[str, Any]] = bundle["chassis_axes"]

    def _norm_axes(axes_list: list[dict[str, Any]]) -> list[tuple[str, Any, tuple[Any, ...]]]:
        return [
            (str(ax["key"]).lower(), ax.get("defaultVal"), tuple(opt["val"] for opt in ax["options"]))
            for ax in axes_list
        ]

    if _norm_axes(studio_axes_raw) != _norm_axes(bundle_axes_raw):
        errors.append(
            "Désynchronisation entre docs/data/amazonia_data_v6_0.js['CHASSIS_AXES_SPEC'] "
            "et data/spec_bundle_v6_0.json['chassis_axes']"
        )

    placement_ax = next(
        (ax for ax in studio_axes_raw if ax.get("key") == "Placement_Initial_Machines"),
        None,
    )
    if placement_ax is None or placement_ax.get("defaultVal") != "BULLDOZER_P2_ABATTEUSE_P3":
        errors.append(
            "Placement_Initial_Machines.defaultVal doit valoir 'BULLDOZER_P2_ABATTEUSE_P3'"
        )

    # 4. Piste évolutive La fumée du cigare cols 1..6 (V9.0) : spec_bundle & spec_formelle_v9_0 <-> engine.state.V9_COL_EVOLUTION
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
    piste_v9_cols = (spec_v90_doc.get("piste_evolutive_fumee_du_cigare") or {}).get("colonnes", {})
    if len(piste_v9_cols) != 6:
        errors.append("spec_formelle_v9_0.piste_evolutive_fumee_du_cigare.colonnes doit définir 6 colonnes")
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
                    f"Écart spec_formelle_v9_0 col.{idx} ({c_obj}) != V9_COL_EVOLUTION ({exp_init}->{exp_final})"
                )

    # 5. Empreintes SHA-256 du Studio et des contrats verrouillées dans data/studio_lock.json
    for fname, info in lock_doc.get("files", {}).items():
        expected_sha = str(info.get("sha256", "")).lower()
        target_f = DOCS_DATA_DIR / str(fname)
        if not target_f.is_file():
            errors.append(f"Fichier Studio listé dans studio_lock.json introuvable : {fname}")
        else:
            actual_sha = hashlib.sha256(target_f.read_bytes()).hexdigest().lower()
            if actual_sha != expected_sha:
                errors.append(
                    f"Empreinte SHA-256 Studio divergente sur {fname} : "
                    f"attendu {expected_sha[:12]}, obtenu {actual_sha[:12]}"
                )

    for cname, info in lock_doc.get("contracts", {}).items():
        expected_sha = str(info.get("sha256", "")).lower()
        target_c = CONTRACTS_DIR / str(cname)
        if not target_c.is_file():
            errors.append(f"Contrat SSOT listé dans studio_lock.json introuvable : {cname}")
        else:
            actual_sha = hashlib.sha256(target_c.read_bytes()).hexdigest().lower()
            if actual_sha != expected_sha:
                errors.append(
                    f"Empreinte SHA-256 Contrat SSOT divergente sur {cname} : "
                    f"attendu {expected_sha[:12]}, obtenu {actual_sha[:12]} "
                    "(exécuter scripts/build_studio_artifacts.py)"
                )

    if errors:
        raise RuntimeError("VIOLATION Cohérence SSOT Studio <-> Simulateur :\n" + "\n".join(errors))
    print(
        f"[4/10] Cohérence SSOT v9.0 Studio + Runtime PyPy (contracts/ <-> docs/data/ <-> simulateur : "
        f"18 invariants, 5 Verbes, 4 Fenêtres, 24 pictos, châssis {CANONICAL_PROFIL_PISTE}, studio_lock) : OK"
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
    "test_v8_1_invariants.py": 25,
    "test_v8_0_invariants.py": 25,
    "test_lot5_human_and_b1_softmax.py": 25,
    "test_v9_0_reference_fingerprints.py": 18,
    "test_v8_1_reference_fingerprints.py": 18,
    "test_v8_0_reference_fingerprints.py": 18,
    "test_mode4_hooks_smoke.py": 16,
    "test_run_campaign.py": 15,
    "test_palier2_bots_telemetry_designs.py": 13,
    "test_studio_explorer_v6_3.py": 9,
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
    verify_studio_coherence()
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
