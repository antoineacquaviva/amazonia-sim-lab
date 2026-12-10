"""Worker Cloud PyPy 3.11 stdlib pure pour amazonia-sim-lab (Socle v6.1 & Mode 4)."""

from __future__ import annotations

import argparse
import contextlib
import gzip
import hashlib
import itertools
import json
import multiprocessing
import os
import platform
import re
import signal
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path
from typing import Any

import engine.effects  # noqa: F401
from bots.bot_b0 import play_game_b0
from bots.bot_b3_rh import play_game_b3
from bots.heuristic_engine import (
    play_game_b1,
    play_game_b2,
    play_game_b2_open,
    play_game_b_course,
    play_game_b_prepa,
)
from campaigns.designs import (
    ALL_V6_4_FORK_FAMILIES,
    ALL_V6_5_FORK_FAMILIES,
    BENCHMARK_ASSISE_KEYS,
    balanced_neighbor_mirror_tables,
    canonicalize_cyclic_oriented_assise,
    canonicalize_dihedral_assise,
    enumerate_197_canonical_assises,
    enumerate_394_oriented_assises,
    mirror_peuples,
    run_v6_4_causal_forks_on_config,
)
from campaigns.digest_builder import (
    build_mobile_one_tap_html,
    build_prompt_gemini_markdown,
    build_self_contained_digest,
)
from campaigns.modular_studies import (
    CANONICAL_30_TILES,
    get_disjoint_motors,
    get_pivot_motors,
    get_pivot_tiles,
    resolve_modular_study_variants,
    resolve_slot_selection,
)
from campaigns.ockham_and_traces import (
    RemarkableBookmarkTracker,
    V64DecisionAuditRecorder,
)
from campaigns.paravent_coordination import (
    parse_coordination_study_config,
    run_coordination_unit_pass,
)
from campaigns.referentiel_v74 import (
    parse_referentiel_v74_config,
    run_referentiel_v74_unit_pass,
)
from campaigns.referentiel_v80 import (
    parse_referentiel_v80_config,
    run_referentiel_v80_unit_pass,
)
from campaigns.stats_tools import cvar_exact_values
from campaigns.strategic_agency import (
    parse_agency_study_config,
    run_agency_unit_pass,
)
from campaigns.v81_difficulty_audit import (
    parse_difficulty_audit_config,
    run_difficulty_audit_unit_pass,
)
from campaigns.v81_simplicity_audit import (
    parse_simplicity_audit_config,
    run_simplicity_audit_unit_pass,
)
from engine.core_engine import get_edited_game_over
from engine.effects.registry import list_registered_tiles
from engine.primitives import (
    CAUSE_EVEIL_FORET,
    CAUSE_REVE_RANG_1,
    CAUSE_REVEIL_GARDIENS,
    CAUSE_SOMMEIL_AND_EVEIL,
    CAUSE_SOMMEIL_PATRON,
    CAUSE_TOUR_7,
    CAUSE_TOUR_8,
)
from engine.state import (
    ANIMAUX_SAUVAGES,
    CANONICAL_PROFIL_PISTE,
    FUMEE_CIGARE_V8_FIXE,
    MATRICE_PAIRES,
    PEUPLES_ONIRIQUES,
    PEUPLES_ORDER,
    PROFIL_PISTE_SPECS,
    RULES_PRESET_V8_0,
    RULES_PRESET_V8_1,
    RULES_PRESET_V9_0,
    RULES_PRESETS,
    STATE_BUF_SIZE,
    GameConfig,
    GameState,
)
from engine.telemetry import (
    DEFENSE_ATTRIBUTION_FIELDS,
    DILEMMA_CHOICE_FIELDS,
    OCKHAM_COUNT_FIELDS,
    REVEIL_ANATOMY_FIELDS,
    TelemetryTracker,
)

# Constantes de compatibilité manifeste V9.0 (châssis unique scellé + acceptation des clés historiques)
CANONICAL_REGLETTE_PROFILE: str = FUMEE_CIGARE_V8_FIXE
PROFIL_C_V65: str = "PROFIL_C_V65"
REGLETTE_PROFILES: frozenset[str] = frozenset(
    {FUMEE_CIGARE_V8_FIXE, "PROFIL_A_V7", "PROFIL_B_MEDIAN", "PROFIL_C_V65"}
)
BONUS_DRAW_NONE: str = "V8_TROIS_ACTES"
BONUS_DRAW_MAX_2D6: str = "V8_TROIS_ACTES"
BONUS_DRAW_MODES: frozenset[str] = frozenset({"V8_TROIS_ACTES", "NONE", "MAX_2D6", "MIN_2D6", "1D6"})
REPOUSSE_MODE_FREE_6_1: str = "V8_INHALATION_ACCALMIE"
REPOUSSE_MODE_PAID_2DEF: str = "V8_INHALATION_ACCALMIE"
REPOUSSE_MODES: frozenset[str] = frozenset(
    {"V8_INHALATION_ACCALMIE", "FREE_6_1", "PAID_2DEF"}
)
CHARGE_MODE_V7_0: str = "V8_FIXED_COLUMNS"
CHARGE_MODE_SYSTEMATIC: str = "V8_FIXED_COLUMNS"
CHARGE_MODES: frozenset[str] = frozenset({"V8_FIXED_COLUMNS", "CHARGE_V7_0", "SYSTEMATIC"})
EARLY_END_V7_0: str = "V8_NID_JOKER"
EARLY_END_V7_3: str = "V8_NID_JOKER"
EARLY_END_V7_4_INTEGRAL: str = "V8_NID_JOKER"
EARLY_END_V7_4_UNIFIED: str = "V8_NID_JOKER"
EARLY_END_MODES: frozenset[str] = frozenset(
    {"V8_NID_JOKER", "V7_0", "V7_3", "V7_4_INTEGRAL", "V7_4_UNIFIED"}
)
RULES_PRESET_NONE: str = RULES_PRESET_V9_0
RULES_PRESET_V7_3: str = "V7_3"
RULES_PRESET_V7_4: str = "V7_4"
RULES_PRESET_V7_4_INTEGRAL: str = "V7_4_INTEGRAL"
RULES_PRESET_V7_4_UNIFIED: str = "V7_4_UNIFIED"
ALLOWED_RULES_PRESETS: frozenset[str] = frozenset(
    set(RULES_PRESETS) | {"NONE", "V7_0", "V7_3", "V7_4", "V7_4_INTEGRAL", "V7_4_UNIFIED"}
)
SOMMEIL_CLOSING_ASAP: str = "ASAP"
SOMMEIL_CLOSING_POLICIES: frozenset[str] = frozenset({"ASAP", "PRUDENT"})

# Catalogue actif Mode 4 : 30 emplacements asymétriques (G1..G15, R1..R10, M1..M5) + 2 slots historiques neutres
CANONICAL_32_SLOTS: tuple[str, ...] = (
    *(f"G{i}" for i in range(1, 16)),
    *(f"R{i}" for i in range(1, 11)),
    *(f"M{i}" for i in range(1, 6)),
    "SLOT_BUG_CERVEAU",
    "SLOT_COLONISATION_GARDIENS",
)
CANONICAL_32_SLOTS_SET: frozenset[str] = frozenset(CANONICAL_32_SLOTS)
NATIVE_MIGRATION_SLOTS: frozenset[str] = frozenset(
    {"SLOT_BUG_CERVEAU", "SLOT_COLONISATION_GARDIENS"}
)
NEUTRAL_TILE_PROFILE: str = "NEUTRE"
CALIBRATION_BOT_PANEL: tuple[str, ...] = ("B0", "B1", "B2", "B2_OPEN")
FULL_SPECTRUM_BOT_PANEL: tuple[str, ...] = (
    "B0",
    "B1",
    "B2",
    "B_COURSE",
    "B_PREPA",
    "B2_OPEN",
    "B3",
)
POSTURE_BOT_PANEL: tuple[str, ...] = ("B2", "B_COURSE", "B_PREPA")
ALLOWED_BOTS: frozenset[str] = frozenset(
    {"B0", "B1", "B2", "B_COURSE", "B_PREPA", "B2_OPEN", "B3"}
)
ALLOWED_AB_TILE_PROTOCOLS: frozenset[str] = frozenset({"ACTIVE_VS_NEUTRE", "PROFILE_COMPARE"})

ALLOWED_MANIFEST_KEYS: frozenset[str] = frozenset(
    {
        "schema_version",
        "manifest_type",
        "campaign_name",
        "target_path",
        "description",
        "campaign_kind",
        "micro_forks",
        "fork_selection_rollouts",
        "fork_eval_rollouts",
        "fork_families",
        "agency_study",
        "coordination_study",
        "referentiel_v74",
        "referentiel_v80",
        "simplicity_audit",
        "difficulty_audit",
        "mode",
        "bot",
        "bots",
        "b3_config",
        "k_max",
        "seed",
        "player_counts",
        "table_selection",
        "min_animaux_sauvages",
        "games_per_configuration",
        "reps_per_assise",
        "include_full_tile_metrics",
        "include_v6_audit_blocks",
        "include_v64_ockham_audit",
        "extract_remarkable_traces",
        "base_instance",
        "active_slots",
        "neutral_slots",
        "tile_study",
        "slot_profile_comparisons",
        "ab_tile_protocol",
        "ab_slots",
        "reglette_profile",
        "reglette_profiles",
        "profil_piste",
        "profil_pistes",
        "bonus_draw_mode",
        "bonus_draw_modes",
        "repousse_mode",
        "repousse_modes",
        "charge_mode",
        "charge_modes",
        "rules_preset",
        "patron_enabled",
        "patron_modes",
        "early_end_mode",
        "early_end_modes",
        "reve_recall_rank1_only",
        "r7_choice_slide_or_alter",
        "r7_modes",
        "sommeil_closing_policy",
        "sommeil_closing_policies",
        "continue_after_early_victory",
        "probe_duel_entry_only",
        "probe_croc_2def",
        "probe_no_ralliement",
        "v81_min_early_victory_turn",
        "v81_reve_entry_cols_4_6",
        "v81_nid_joker_min_threshold_3",
        "v81_machines_start_p1_p2",
        "v81_croc_neighbors_only",
        "v81_alterations_cap",
        "v81_essaim_cap",
        "v81_vigie_opens_frontiers",
        "v81_ordinary_drift_jumps_reves",
        "v81_auto_inhale_col1",
        "v81_machines_start_p3_p4",
        "v81_abatteuse_soft_stump_first",
        "v90_piste_3_tactiques",
        "v90_reptiles_3_pieges",
        "v90_disable_sabotage_sac",
        "v90_patron_no_coupe_rase",
        "reference_variant_id",
        "spot_resilience",
        "report_output",
        "stages",
    }
)
ALLOWED_BASE_INSTANCE_KEYS: frozenset[str] = frozenset(
    {"bundle_id", "peuples_cercle", "profile_overrides", "active_slots", "neutral_slots"}
)
ALLOWED_TABLE_SELECTIONS: frozenset[str] = frozenset(
    {
        "DEFAULT",
        "ALL_PEUPLE_COMBOS",
        "BALANCED_CIRCLES",
        "ALL_197_ASSISES",
        "ALL_394_ORIENTED_ASSISES",
        "BENCHMARK_ASSISES",
    }
)
ALLOWED_CAMPAIGN_KINDS: frozenset[str] = frozenset(
    {
        "MACRO",
        "MICRO_FORKS",
        "AGENCY",
        "PARAVENT_COORDINATION",
        "REFERENTIEL_V74",
        "REFERENTIEL_V80",
        "V81_SIMPLICITY_AUDIT",
        "V81_DIFFICULTY_AUDIT",
    }
)
ALLOWED_BUNDLE_IDS: frozenset[str] = frozenset({"STANDARD_A", "ALL_NEUTRE"})

METADATA_TOKEN_URL: str = (
    "http://metadata.google.internal/computeMetadata/v1/"
    "instance/service-accounts/default/token"
)
BUCKET_NAME: str = "amazonia-sim-runs"
SMOKE_OBJECT_NAME: str = "smoke/shard_00.jsonl.gz"
MOBILE_LATEST_OBJECT: str = "mobile/latest.html"

DEFAULT_TABLES_BY_N: dict[int, tuple[tuple[str, tuple[str, ...]], ...]] = {
    3: (
        ("M-E-I", ("M", "E", "I")),
        ("I-E-M", ("I", "E", "M")),
        ("M-R-O", ("M", "R", "O")),
        ("O-R-M", ("O", "R", "M")),
        ("H-E-I", ("H", "E", "I")),
        ("I-E-H", ("I", "E", "H")),
    ),
    4: (
        ("M-R-H-I", ("M", "R", "H", "I")),
        ("I-H-R-M", ("I", "H", "R", "M")),
        ("M-O-H-E", ("M", "O", "H", "E")),
        ("E-H-O-M", ("E", "H", "O", "M")),
    ),
    5: (
        ("M-O-E-H-I", ("M", "O", "E", "H", "I")),
        ("I-H-E-O-M", ("I", "H", "E", "O", "M")),
        ("M-R-O-H-I", ("M", "R", "O", "H", "I")),
        ("I-H-O-R-M", ("I", "H", "O", "R", "M")),
    ),
    6: (
        ("M-H-O-I-R-E", ("M", "H", "O", "I", "R", "E")),
        ("E-R-I-O-H-M", ("E", "R", "I", "O", "H", "M")),
        ("M-R-O-H-E-I", ("M", "R", "O", "H", "E", "I")),
        ("I-E-H-O-R-M", ("I", "E", "H", "O", "R", "M")),
    ),
}


def _fetch_gcp_access_token() -> str:
    req = urllib.request.Request(
        METADATA_TOKEN_URL,
        headers={"Metadata-Flavor": "Google"},
        method="GET",
    )
    with urllib.request.urlopen(req, timeout=10) as resp:
        payload = json.loads(resp.read().decode("utf-8"))
    return str(payload["access_token"])


def _upload_gcs_bytes(
    bucket: str,
    object_name: str,
    data: bytes,
    token: str,
    *,
    content_type: str = "application/gzip",
) -> dict[str, Any]:
    encoded_name = urllib.parse.quote(object_name, safe="")
    url = (
        f"https://storage.googleapis.com/upload/storage/v1/b/{bucket}/o"
        f"?uploadType=media&name={encoded_name}"
    )
    req = urllib.request.Request(
        url,
        data=data,
        headers={
            "Authorization": f"Bearer {token}",
            "Content-Type": content_type,
        },
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=60) as resp:
        return dict(json.loads(resp.read().decode("utf-8")))


def _download_gcs_bytes(bucket: str, object_name: str, token: str) -> bytes:
    encoded_name = urllib.parse.quote(object_name, safe="")
    url = f"https://storage.googleapis.com/storage/v1/b/{bucket}/o/{encoded_name}?alt=media"
    req = urllib.request.Request(
        url,
        headers={"Authorization": f"Bearer {token}"},
        method="GET",
    )
    with urllib.request.urlopen(req, timeout=60) as resp:
        return bytes(resp.read())


def _gcs_object_exists(bucket: str, object_name: str, token: str) -> bool:
    encoded_name = urllib.parse.quote(object_name, safe="")
    url = f"https://storage.googleapis.com/storage/v1/b/{bucket}/o/{encoded_name}"
    req = urllib.request.Request(
        url,
        headers={"Authorization": f"Bearer {token}"},
        method="GET",
    )
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            return int(getattr(resp, "status", 200)) == 200
    except urllib.error.HTTPError as exc:
        if exc.code == 404:
            return False
        raise


def _upload_worker_mobile_latest_html(
    campaign_slug: str,
    records: list[dict[str, Any]],
    *,
    tested_tiles: tuple[tuple[str, str], ...],
    token: str,
) -> None:
    """Génère et pousse `gs://amazonia-sim-runs/mobile/latest.html` directement depuis le worker Cloud."""
    total_games = sum(int(r.get("n_games", 0)) for r in records)
    stats_payload: dict[str, Any] = {
        "campaign": campaign_slug,
        "generated_at_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "worker_direct_preview": {
            "task_index": 0,
            "shard_records": len(records),
            "shard_games": total_games,
        },
        "shard_00_summary": records[:24],
    }
    digest = build_self_contained_digest(
        stats_payload,
        tested_tiles=tested_tiles,
    )
    prompt_md = build_prompt_gemini_markdown(digest)
    html_bytes = build_mobile_one_tap_html(campaign_slug, prompt_md, digest).encode("utf-8")
    _upload_gcs_bytes(
        BUCKET_NAME,
        MOBILE_LATEST_OBJECT,
        html_bytes,
        token,
        content_type="text/html; charset=utf-8",
    )


def _run_jit_microloop(iterations: int = 1_000_000) -> tuple[float, int]:
    buf = bytearray(STATE_BUF_SIZE)
    t0 = time.perf_counter()
    acc = 0
    for i in range(iterations):
        idx = i % STATE_BUF_SIZE
        val = (buf[idx] + i) & 255
        buf[idx] = val
        acc = (acc + val) & 0xFFFFFFFF
    elapsed_ms = (time.perf_counter() - t0) * 1000.0
    return elapsed_ms, acc


def run_smoke_test() -> int:
    elapsed_ms, checksum = _run_jit_microloop(1_000_000)
    record = {
        "status": "SMOKE_OK",
        "python_implementation": platform.python_implementation(),
        "pypy_version": sys.version.replace("\n", " "),
        "iterations": 1_000_000,
        "cpu_ms": round(elapsed_ms, 3),
        "checksum": checksum,
    }
    raw_jsonl = (json.dumps(record, ensure_ascii=False) + "\n").encode("utf-8")
    compressed = gzip.compress(raw_jsonl)

    token = _fetch_gcp_access_token()
    gcs_resp = _upload_gcs_bytes(BUCKET_NAME, SMOKE_OBJECT_NAME, compressed, token)
    print(
        json.dumps(
            {
                "uploaded_to": f"gs://{BUCKET_NAME}/{SMOKE_OBJECT_NAME}",
                "size": gcs_resp.get("size"),
                "record": record,
            },
            ensure_ascii=False,
        )
    )
    return 0


def _quantile_sorted(sorted_vals: list[float], q: float) -> float:
    if not sorted_vals:
        return 0.0
    pos = q * (len(sorted_vals) - 1)
    lo = int(pos)
    hi = min(len(sorted_vals) - 1, lo + 1)
    frac = pos - lo
    return sorted_vals[lo] * (1.0 - frac) + sorted_vals[hi] * frac


def _sanitize_slug(raw: str) -> str:
    cleaned = re.sub(r"[^a-zA-Z0-9_-]+", "_", raw.strip().lower()).strip("_")
    return cleaned or "campagne_v6_1"


def _validate_tile_profile_executable(
    slot_id: str,
    profile: str,
    *,
    mode: int,
    registered_tiles: frozenset[tuple[str, str]],
) -> tuple[str, str]:
    """Vérifie qu'un couple `(slot_id, profile)` est exécutable dans le moteur (registre ou migration native)."""
    s_norm = str(slot_id).strip()
    p_norm = str(profile).strip().upper()
    if s_norm not in CANONICAL_32_SLOTS_SET:
        raise ValueError(
            f"Emplacement de tuile inconnu dans le manifeste : {slot_id!r} "
            "(attendu G1..G15, R1..R10, M1..M5, SLOT_BUG_CERVEAU ou SLOT_COLONISATION_GARDIENS)"
        )
    if not p_norm:
        raise ValueError(f"Profil vide interdit pour l'emplacement {s_norm!r}")
    if p_norm == NEUTRAL_TILE_PROFILE:
        return s_norm, p_norm
    if s_norm in NATIVE_MIGRATION_SLOTS:
        if (s_norm, p_norm) not in registered_tiles:
            raise ValueError(
                f"Profil de migration non implémenté dans le moteur : {s_norm}:{p_norm} "
                "(seuls 'B' et 'NEUTRE' sont exécutables en v6.1)"
            )
        return s_norm, p_norm
    if mode < 3:
        raise ValueError(
            f"Profil de tuile {s_norm}:{p_norm} demandé en mode={mode} : "
            "les effets de tuiles G/R/M ne s'exécutent qu'en Mode 3 ou 4."
        )
    if (s_norm, p_norm) not in registered_tiles:
        raise ValueError(
            f"Profil de tuile non enregistré dans le moteur : {s_norm}:{p_norm} "
            "(aucun gestionnaire @register_tile actif)"
        )
    return s_norm, p_norm


def _active_slots_for_peuples_tuple(peuples: tuple[str, ...]) -> frozenset[str]:
    """Retourne les emplacements (parmi les 32) effectivement présents sur ce cercle de peuples."""
    n = len(peuples)
    active: set[str] = set()
    if n >= 3:
        for i in range(n):
            pair_tiles = MATRICE_PAIRES.get(f"{peuples[i]}_{peuples[(i + 1) % n]}")
            if pair_tiles:
                active.add(pair_tiles[0])
                active.add(pair_tiles[1])
    if "I" in peuples:
        active.add("SLOT_BUG_CERVEAU")
        if any(p in ANIMAUX_SAUVAGES for p in peuples):
            active.add("SLOT_COLONISATION_GARDIENS")
    return frozenset(active)


def resolve_manifest_plan(manifest: dict[str, Any]) -> dict[str, Any]:
    """Valide strictement et résout un manifeste JSON `campaigns/<nom>.json` en plan déterministe v6.4."""
    if not isinstance(manifest, dict):
        raise TypeError("Le manifeste de campagne doit être un objet JSON.")

    unknown_keys = sorted(str(k) for k in manifest if str(k) not in ALLOWED_MANIFEST_KEYS)
    if unknown_keys:
        raise ValueError(
            f"Clé(s) ou axe(s) inconnu(s)/obsolète(s) dans le manifeste : {unknown_keys}"
        )

    if "mode" not in manifest:
        raise ValueError(
            "Champ obligatoire 'mode' absent du manifeste (attendu 1, 2, 3 ou 4, aligné sur GameConfig)."
        )
    mode = int(manifest["mode"])
    if mode not in (1, 2, 3, 4):
        raise ValueError(f"mode invalide (attendu 1..4) : {mode}")

    default_cfg = GameConfig(mode=mode)

    campaign_name = _sanitize_slug(str(manifest.get("campaign_name", "campagne_v6_4")))
    raw_players = manifest.get("player_counts", [default_cfg.n_players])
    if not isinstance(raw_players, (list, tuple)) or not raw_players:
        raise ValueError(f"player_counts invalide (attendu liste non vide dans 3..6) : {raw_players!r}")
    player_counts = sorted({int(n) for n in raw_players})
    if any(n not in (3, 4, 5, 6) for n in player_counts):
        raise ValueError(f"player_counts invalide (attendu 3..6) : {player_counts}")

    raw_reps_per_assise = manifest.get("reps_per_assise")
    reps_per_assise: int | None = None
    if raw_reps_per_assise is not None:
        reps_per_assise = int(raw_reps_per_assise)
        if reps_per_assise < 1:
            raise ValueError(f"reps_per_assise doit être >= 1 (reçu {reps_per_assise})")

    games_per_cfg = int(manifest.get("games_per_configuration", reps_per_assise or 1))
    if games_per_cfg < 1:
        raise ValueError(f"games_per_configuration doit être >= 1 (reçu {games_per_cfg})")

    if "bot" in manifest and "bots" in manifest:
        raise ValueError("Spécifier soit 'bot', soit 'bots', mais pas les deux simultanément.")
    raw_bots = manifest.get("bots")
    if raw_bots is not None:
        if isinstance(raw_bots, str):
            norm_b = raw_bots.strip().upper()
            if norm_b == "CALIBRATION_PANEL":
                bot_list = list(CALIBRATION_BOT_PANEL)
            elif norm_b == "FULL_SPECTRUM":
                bot_list = list(FULL_SPECTRUM_BOT_PANEL)
            else:
                bot_list = [norm_b]
        elif isinstance(raw_bots, (list, tuple)):
            bot_list = [str(b).strip().upper() for b in raw_bots]
        else:
            raise ValueError(f"Format invalide pour 'bots' : {raw_bots!r}")
    else:
        bot_list = [str(manifest.get("bot", "B2")).strip().upper()]
    bot_list = list(dict.fromkeys(bot_list))
    if not bot_list or any(b not in ALLOWED_BOTS for b in bot_list):
        raise ValueError(
            f"Bot(s) non supporté(s) dans le manifeste : {bot_list!r} "
            f"(attendu {sorted(ALLOWED_BOTS)}, 'CALIBRATION_PANEL' ou 'FULL_SPECTRUM')"
        )
    bot_name = bot_list[0]

    # Validation optionnelle du budget MCTS B3
    raw_b3_cfg = manifest.get("b3_config")
    b3_config: dict[str, Any] = {}
    b3_reps_cap: int | None = None
    if raw_b3_cfg is not None:
        if not isinstance(raw_b3_cfg, dict):
            raise TypeError("b3_config doit être un objet JSON.")
        allowed_b3_keys = {
            "n_determinizations",
            "max_determinizations",
            "horizon_turns",
            "max_candidates",
            "uncertainty_threshold",
            "reps_cap_per_table",
        }
        unk_b3 = sorted(str(k) for k in raw_b3_cfg if str(k) not in allowed_b3_keys)
        if unk_b3:
            raise ValueError(f"Clé(s) inconnue(s) dans b3_config : {unk_b3}")
        if "n_determinizations" in raw_b3_cfg:
            b3_config["n_determinizations"] = max(1, int(raw_b3_cfg["n_determinizations"]))
        if "max_determinizations" in raw_b3_cfg and raw_b3_cfg["max_determinizations"] is not None:
            b3_config["max_determinizations"] = max(1, int(raw_b3_cfg["max_determinizations"]))
        if "horizon_turns" in raw_b3_cfg:
            b3_config["horizon_turns"] = max(1, int(raw_b3_cfg["horizon_turns"]))
        if "max_candidates" in raw_b3_cfg:
            b3_config["max_candidates"] = max(1, int(raw_b3_cfg["max_candidates"]))
        if "uncertainty_threshold" in raw_b3_cfg:
            b3_config["uncertainty_threshold"] = float(raw_b3_cfg["uncertainty_threshold"])
        if "reps_cap_per_table" in raw_b3_cfg and raw_b3_cfg["reps_cap_per_table"] is not None:
            b3_reps_cap = max(1, int(raw_b3_cfg["reps_cap_per_table"]))

    has_explicit_k_max = "k_max" in manifest
    if has_explicit_k_max:
        explicit_k_max = int(manifest["k_max"])
        if not (0 <= explicit_k_max <= 4):
            raise ValueError(f"k_max invalide (attendu 0..4) : {explicit_k_max}")
    else:
        explicit_k_max = default_cfg.max_revision_passes
    k_max_default = 0 if bot_name == "B0" else explicit_k_max

    exp_seed = int(manifest.get("seed", 20261201))
    include_full_tile_metrics = bool(manifest.get("include_full_tile_metrics", False))
    include_v6_audit = bool(manifest.get("include_v6_audit_blocks", False))
    include_v64_ockham_audit = bool(manifest.get("include_v64_ockham_audit", include_v6_audit))

    raw_traces = manifest.get("extract_remarkable_traces", False)
    if isinstance(raw_traces, dict):
        extract_traces_enabled = bool(raw_traces.get("enabled", True))
        extract_traces_max_games = max(1, int(raw_traces.get("max_games", 8)))
        extract_traces_path = str(raw_traces.get("output_path", "")).strip() or None
    else:
        extract_traces_enabled = bool(raw_traces)
        extract_traces_max_games = 8
        extract_traces_path = None

    campaign_kind = str(manifest.get("campaign_kind", "MACRO")).strip().upper()
    if campaign_kind not in ALLOWED_CAMPAIGN_KINDS:
        raise ValueError(
            f"campaign_kind invalide : {campaign_kind!r} (attendu {sorted(ALLOWED_CAMPAIGN_KINDS)})"
        )
    is_micro_forks = bool(manifest.get("micro_forks", False)) or (campaign_kind == "MICRO_FORKS")
    fork_n_sel = int(manifest.get("fork_selection_rollouts", 3))
    fork_n_eval = int(manifest.get("fork_eval_rollouts", 4))
    if fork_n_sel < 1 or fork_n_eval < 2:
        raise ValueError(
            f"Rollouts de micro-forks invalides : selection={fork_n_sel} (>=1), eval={fork_n_eval} (>=2)"
        )
    raw_fork_fams = manifest.get("fork_families")
    fork_families: tuple[str, ...] | None = None
    if raw_fork_fams is not None:
        if isinstance(raw_fork_fams, str):
            f_up = raw_fork_fams.strip().upper()
            if f_up in ("ALL_V65", "ALL_V6_5"):
                fork_families = ALL_V6_5_FORK_FAMILIES
            elif f_up == "ALL":
                fork_families = ALL_V6_4_FORK_FAMILIES
            else:
                fork_families = (f_up,)
        elif isinstance(raw_fork_fams, (list, tuple)) and raw_fork_fams:
            fork_families = tuple(str(f).strip().upper() for f in raw_fork_fams)
        else:
            raise ValueError(f"fork_families invalide : {raw_fork_fams!r}")
        unknown_ff = set(fork_families) - set(ALL_V6_5_FORK_FAMILIES)
        if unknown_ff:
            raise ValueError(
                f"Famille(s) de forks inconnue(s) : {sorted(unknown_ff)} "
                f"(attendu {list(ALL_V6_5_FORK_FAMILIES)})"
            )

    raw_agency = manifest.get("agency_study")
    if raw_agency is None and campaign_kind == "AGENCY":
        raw_agency = {"enabled": True}
    agency_cfg = parse_agency_study_config(raw_agency)

    raw_coord = manifest.get("coordination_study")
    if raw_coord is None and campaign_kind == "PARAVENT_COORDINATION":
        raw_coord = {"enabled": True}
    coord_cfg = parse_coordination_study_config(raw_coord)

    raw_ref74 = manifest.get("referentiel_v74")
    if raw_ref74 is None and campaign_kind == "REFERENTIEL_V74":
        raw_ref74 = {"enabled": True}
    ref74_cfg = parse_referentiel_v74_config(raw_ref74)

    raw_ref80 = manifest.get("referentiel_v80")
    if raw_ref80 is None and campaign_kind == "REFERENTIEL_V80":
        raw_ref80 = {"enabled": True}
    ref80_cfg = parse_referentiel_v80_config(raw_ref80)

    raw_simp = manifest.get("simplicity_audit")
    if raw_simp is None and campaign_kind == "V81_SIMPLICITY_AUDIT":
        raw_simp = {"enabled": True}
    simp_cfg = parse_simplicity_audit_config(raw_simp)

    raw_diff = manifest.get("difficulty_audit")
    if raw_diff is None and campaign_kind == "V81_DIFFICULTY_AUDIT":
        raw_diff = {"enabled": True}
    diff_cfg = parse_difficulty_audit_config(raw_diff)

    v8_manifest_overrides: dict[str, Any] = {}
    for _vk in (
        "probe_duel_entry_only",
        "probe_croc_2def",
        "probe_no_ralliement",
        "v81_min_early_victory_turn",
        "v81_reve_entry_cols_4_6",
        "v81_nid_joker_min_threshold_3",
        "v81_machines_start_p1_p2",
        "v81_croc_neighbors_only",
        "v81_alterations_cap",
        "v81_essaim_cap",
        "v81_vigie_opens_frontiers",
        "v81_ordinary_drift_jumps_reves",
        "v81_auto_inhale_col1",
        "v81_machines_start_p3_p4",
        "v81_abatteuse_soft_stump_first",
        "v90_piste_3_tactiques",
        "v90_reptiles_3_pieges",
        "v90_disable_sabotage_sac",
        "v90_patron_no_coupe_rase",
    ):
        if _vk in manifest:
            v8_manifest_overrides[_vk] = manifest[_vk]

    # Registre réel des effets exécutables (30 tuiles Mode 4 V8.0)
    registered_tiles: frozenset[tuple[str, str]] = frozenset(list_registered_tiles())

    # 1. Validation & résolution du génome de base Mode 4
    base_inst_raw = manifest.get("base_instance", {})
    if not isinstance(base_inst_raw, dict):
        raise TypeError("base_instance doit être un objet JSON.")
    unknown_base_keys = sorted(
        str(k) for k in base_inst_raw if str(k) not in ALLOWED_BASE_INSTANCE_KEYS
    )
    if unknown_base_keys:
        raise ValueError(f"Clé(s) inconnue(s) dans base_instance : {unknown_base_keys}")

    bundle_id = str(base_inst_raw.get("bundle_id", "STANDARD_A")).strip().upper()
    if bundle_id not in ALLOWED_BUNDLE_IDS:
        raise ValueError(
            f"base_instance.bundle_id invalide : {bundle_id!r} (attendu {sorted(ALLOWED_BUNDLE_IDS)})"
        )
    default_slot_prof = NEUTRAL_TILE_PROFILE if bundle_id == "ALL_NEUTRE" else "A"
    base_map: dict[str, str] = {slot_id: default_slot_prof for slot_id in CANONICAL_32_SLOTS}
    base_map["SLOT_BUG_CERVEAU"] = NEUTRAL_TILE_PROFILE
    base_map["SLOT_COLONISATION_GARDIENS"] = NEUTRAL_TILE_PROFILE

    # Raccourcis « Tuiles à blanc » : active_slots / neutral_slots (racine ou base_instance)
    top_active = manifest.get("active_slots")
    base_active = base_inst_raw.get("active_slots")
    top_neutral = manifest.get("neutral_slots")
    base_neutral = base_inst_raw.get("neutral_slots")
    if top_active is not None and base_active is not None:
        raise ValueError("Spécifier active_slots soit à la racine, soit dans base_instance.")
    if top_neutral is not None and base_neutral is not None:
        raise ValueError("Spécifier neutral_slots soit à la racine, soit dans base_instance.")
    eff_active_spec = top_active if top_active is not None else base_active
    eff_neutral_spec = top_neutral if top_neutral is not None else base_neutral
    if eff_active_spec is not None and eff_neutral_spec is not None:
        raise ValueError("active_slots et neutral_slots sont mutuellement exclusifs.")
    if eff_active_spec is not None:
        act_set = set(resolve_slot_selection(eff_active_spec))
        for s_30 in CANONICAL_30_TILES:
            if s_30 in act_set:
                _validate_tile_profile_executable(s_30, "A", mode=mode, registered_tiles=registered_tiles)
                base_map[s_30] = "A"
            else:
                base_map[s_30] = NEUTRAL_TILE_PROFILE
    elif eff_neutral_spec is not None:
        neut_set = set(resolve_slot_selection(eff_neutral_spec))
        for s_30 in CANONICAL_30_TILES:
            if s_30 in neut_set:
                base_map[s_30] = NEUTRAL_TILE_PROFILE
            elif mode >= 3:
                _validate_tile_profile_executable(s_30, "A", mode=mode, registered_tiles=registered_tiles)
                base_map[s_30] = "A"

    raw_overrides = base_inst_raw.get("profile_overrides", {})
    if not isinstance(raw_overrides, dict):
        raise TypeError("base_instance.profile_overrides doit être un objet JSON.")
    for slot_id, prof in raw_overrides.items():
        s_ok, p_ok = _validate_tile_profile_executable(
            str(slot_id), str(prof), mode=mode, registered_tiles=registered_tiles
        )
        base_map[s_ok] = p_ok

    # 2. Validation des variantes : tile_study (Tuiles à blanc) / ab_tile_protocol / slot_profile_comparisons
    raw_tile_study = manifest.get("tile_study")
    raw_ab_proto = manifest.get("ab_tile_protocol")
    raw_comps = manifest.get("slot_profile_comparisons", {})
    if not isinstance(raw_comps, dict):
        raise TypeError("slot_profile_comparisons doit être un objet JSON.")

    if raw_tile_study is not None:
        if not isinstance(raw_tile_study, dict):
            raise TypeError("tile_study doit être un objet JSON.")
        if raw_ab_proto is not None or raw_comps:
            raise ValueError(
                "tile_study est exclusif de ab_tile_protocol et slot_profile_comparisons."
            )
        if mode < 3:
            raise ValueError(
                f"tile_study requiert mode >= 3 (reçu mode={mode}) pour activer des sous-ensembles de tuiles."
            )

    ab_tile_protocol: str | None = None
    if raw_ab_proto is not None:
        ab_tile_protocol = str(raw_ab_proto).strip().upper()
        if ab_tile_protocol not in ALLOWED_AB_TILE_PROTOCOLS:
            raise ValueError(
                f"ab_tile_protocol invalide : {raw_ab_proto!r} "
                f"(attendu {sorted(ALLOWED_AB_TILE_PROTOCOLS)})"
            )

    raw_ab_slots = manifest.get("ab_slots")
    ab_slots: list[str] = []
    if raw_ab_slots is not None:
        if ab_tile_protocol != "ACTIVE_VS_NEUTRE":
            raise ValueError(
                "ab_slots ne peut être utilisé qu'avec ab_tile_protocol='ACTIVE_VS_NEUTRE'."
            )
        if isinstance(raw_ab_slots, str):
            norm_s = raw_ab_slots.strip().upper()
            if norm_s == "ALL_32":
                ab_slots = list(CANONICAL_32_SLOTS)
            elif norm_s == "ALL_30":
                ab_slots = list(CANONICAL_32_SLOTS[:30])
            else:
                raise ValueError(
                    f"ab_slots chaîne invalide : {raw_ab_slots!r} (attendu 'ALL_32', 'ALL_30' ou liste)"
                )
        elif isinstance(raw_ab_slots, (list, tuple)) and raw_ab_slots:
            for item in raw_ab_slots:
                s_item = str(item).strip()
                if s_item not in CANONICAL_32_SLOTS_SET:
                    raise ValueError(f"Emplacement inconnu dans ab_slots : {item!r}")
                if s_item not in ab_slots:
                    ab_slots.append(s_item)
        else:
            raise ValueError(f"ab_slots invalide : {raw_ab_slots!r}")
    elif ab_tile_protocol == "ACTIVE_VS_NEUTRE":
        ab_slots = list(CANONICAL_32_SLOTS[:30] if mode >= 3 else NATIVE_MIGRATION_SLOTS)

    if ab_tile_protocol == "ACTIVE_VS_NEUTRE" and raw_comps:
        raise ValueError(
            "ab_tile_protocol='ACTIVE_VS_NEUTRE' est exclusif de slot_profile_comparisons."
        )
    if ab_tile_protocol == "PROFILE_COMPARE" and not raw_comps:
        raise ValueError(
            "ab_tile_protocol='PROFILE_COMPARE' requiert un dictionnaire slot_profile_comparisons non vide."
        )

    validated_comps: dict[str, list[str]] = {}
    for raw_slot, raw_profs in raw_comps.items():
        slot_s = str(raw_slot).strip()
        if slot_s not in CANONICAL_32_SLOTS_SET:
            raise ValueError(
                f"Emplacement inconnu dans slot_profile_comparisons : {raw_slot!r}"
            )
        if not isinstance(raw_profs, (list, tuple)) or not raw_profs:
            raise ValueError(
                f"Liste de profils vide ou invalide pour {slot_s!r} dans slot_profile_comparisons."
            )
        prof_list: list[str] = []
        for p_item in raw_profs:
            _, p_ok = _validate_tile_profile_executable(
                slot_s, str(p_item), mode=mode, registered_tiles=registered_tiles
            )
            if p_ok not in prof_list:
                prof_list.append(p_ok)
        validated_comps[slot_s] = prof_list

    ordered_comp_slots = [s for s in CANONICAL_32_SLOTS if s in validated_comps]
    comp_lists = [validated_comps[s] for s in ordered_comp_slots]

    base_slots_canonical = ",".join(f"{s}:{base_map[s]}" for s in CANONICAL_32_SLOTS)
    resolved_32_slots_sha256 = hashlib.sha256(base_slots_canonical.encode("utf-8")).hexdigest()

    profile_variants: list[dict[str, Any]] = []
    tested_tiles_set: list[tuple[str, str]] = []
    varying_tiles_set: list[tuple[str, str]] = []
    modular_study_meta: dict[str, Any] | None = None

    if raw_tile_study is not None:
        mod_specs = resolve_modular_study_variants(raw_tile_study)
        touched_slots: set[str] = set()
        for v_idx, mspec in enumerate(mod_specs):
            gmap = dict(base_map)
            act_set = set(mspec.active_slots)
            for s_30 in CANONICAL_30_TILES:
                if s_30 in act_set:
                    _validate_tile_profile_executable(
                        s_30, "A", mode=mode, registered_tiles=registered_tiles
                    )
                    gmap[s_30] = "A"
                else:
                    gmap[s_30] = NEUTRAL_TILE_PROFILE
            touched_slots.update(mspec.target_slots)
            profile_variants.append(
                {
                    "variant_idx": v_idx,
                    "variant_id": mspec.variant_id,
                    "study_role": mspec.study_role,
                    "study_group_id": mspec.group_id,
                    "active_slots": mspec.active_slots,
                    "target_slots": mspec.target_slots,
                    "extra_meta": dict(mspec.extra_meta),
                    "compared_slots": {
                        "study_role": mspec.study_role,
                        "group_id": mspec.group_id,
                        "n_active": len(mspec.active_slots),
                    },
                    "required_active_slot": None,
                    "required_any_slots": mspec.required_any_slots,
                    "tile_profiles": tuple((s, gmap[s]) for s in CANONICAL_32_SLOTS),
                }
            )
        for s_t in sorted(touched_slots, key=lambda x: CANONICAL_30_TILES.index(x)):
            for pair in ((s_t, "A"), (s_t, NEUTRAL_TILE_PROFILE)):
                if pair not in varying_tiles_set:
                    varying_tiles_set.append(pair)
                if pair not in tested_tiles_set:
                    tested_tiles_set.append(pair)
        modular_study_meta = {
            "study_type": str(raw_tile_study.get("study_type", "SUBSET")).strip().upper(),
            "background": str(raw_tile_study.get("background", "ALL_NEUTRE")).strip().upper(),
            "filter_tables_by_presence": bool(raw_tile_study.get("filter_tables_by_presence", False)),
            "disjoint_motors": {k: list(v) for k, v in get_disjoint_motors().items()},
            "pivot_motors": {k: list(v) for k, v in get_pivot_motors().items()},
            "pivot_tiles": {k: list(v) for k, v in get_pivot_tiles().items()},
            "variants": [
                {
                    "variant_id": v["variant_id"],
                    "study_role": v["study_role"],
                    "group_id": v["study_group_id"],
                    "active_slots": list(v["active_slots"]),
                    "target_slots": list(v["target_slots"]),
                    "extra_meta": v["extra_meta"],
                }
                for v in profile_variants
            ],
        }
    elif ab_tile_protocol == "ACTIVE_VS_NEUTRE":
        for s_ab in ab_slots:
            _validate_tile_profile_executable(
                s_ab, base_map[s_ab], mode=mode, registered_tiles=registered_tiles
            )
            for pair in ((s_ab, base_map[s_ab]), (s_ab, NEUTRAL_TILE_PROFILE)):
                if pair not in varying_tiles_set:
                    varying_tiles_set.append(pair)
                if pair not in tested_tiles_set:
                    tested_tiles_set.append(pair)
        profile_variants.append(
            {
                "variant_idx": 0,
                "variant_id": "BASE",
                "study_role": "baseline_active",
                "study_group_id": "BASELINE",
                "active_slots": tuple(s for s in CANONICAL_30_TILES if base_map[s] != NEUTRAL_TILE_PROFILE),
                "target_slots": (),
                "extra_meta": {},
                "compared_slots": {},
                "required_active_slot": None,
                "required_any_slots": (),
                "tile_profiles": tuple((s, base_map[s]) for s in CANONICAL_32_SLOTS),
            }
        )
        for v_offset, s_ab in enumerate(ab_slots, start=1):
            gmap = dict(base_map)
            gmap[s_ab] = NEUTRAL_TILE_PROFILE
            profile_variants.append(
                {
                    "variant_idx": v_offset,
                    "variant_id": f"{s_ab}:{NEUTRAL_TILE_PROFILE}",
                    "study_role": "loo",
                    "study_group_id": s_ab,
                    "active_slots": tuple(s for s in CANONICAL_30_TILES if gmap[s] != NEUTRAL_TILE_PROFILE),
                    "target_slots": (s_ab,),
                    "extra_meta": {},
                    "compared_slots": {s_ab: NEUTRAL_TILE_PROFILE},
                    "required_active_slot": s_ab,
                    "required_any_slots": (),
                    "tile_profiles": tuple((s, gmap[s]) for s in CANONICAL_32_SLOTS),
                }
            )
    elif ordered_comp_slots:
        for s, letters in zip(ordered_comp_slots, comp_lists, strict=True):
            for letter in letters:
                pair = (s, letter)
                if pair not in varying_tiles_set:
                    varying_tiles_set.append(pair)
                if pair not in tested_tiles_set:
                    tested_tiles_set.append(pair)
        if mode >= 3:
            for s in CANONICAL_32_SLOTS[:30]:
                if s not in ordered_comp_slots and base_map[s] != "A":
                    pair = (s, base_map[s])
                    if pair not in tested_tiles_set:
                        tested_tiles_set.append(pair)
        for v_idx, combo in enumerate(itertools.product(*comp_lists)):
            overrides = dict(zip(ordered_comp_slots, combo, strict=True))
            gmap = dict(base_map)
            gmap.update(overrides)
            v_label = ",".join(f"{s}:{p}" for s, p in overrides.items())
            profile_variants.append(
                {
                    "variant_idx": v_idx,
                    "variant_id": v_label,
                    "study_role": "profile_compare",
                    "study_group_id": v_label,
                    "active_slots": tuple(s for s in CANONICAL_30_TILES if gmap[s] != NEUTRAL_TILE_PROFILE),
                    "target_slots": tuple(ordered_comp_slots),
                    "extra_meta": {},
                    "compared_slots": overrides,
                    "required_active_slot": None,
                    "required_any_slots": (),
                    "tile_profiles": tuple((s, gmap[s]) for s in CANONICAL_32_SLOTS),
                }
            )
    else:
        profile_variants.append(
            {
                "variant_idx": 0,
                "variant_id": "BASE",
                "study_role": "baseline",
                "study_group_id": "BASE",
                "active_slots": tuple(s for s in CANONICAL_30_TILES if base_map[s] != NEUTRAL_TILE_PROFILE),
                "target_slots": (),
                "extra_meta": {},
                "compared_slots": {},
                "required_active_slot": None,
                "required_any_slots": (),
                "tile_profiles": tuple((s, base_map[s]) for s in CANONICAL_32_SLOTS),
            }
        )
        if mode >= 3:
            for s in CANONICAL_32_SLOTS[:30]:
                if base_map[s] != "A":
                    tested_tiles_set.append((s, base_map[s]))

    raw_reg_profiles = manifest.get("reglette_profiles")
    raw_reg_single = manifest.get("reglette_profile")
    reglette_profiles: list[str] = []
    if raw_reg_profiles is not None:
        if not isinstance(raw_reg_profiles, list) or not raw_reg_profiles:
            raise ValueError("reglette_profiles doit être une liste non vide de profils Réglette.")
        for rp_item in raw_reg_profiles:
            rp_s = str(rp_item).strip().upper()
            if rp_s not in REGLETTE_PROFILES:
                raise ValueError(
                    f"Profil de Réglette invalide dans reglette_profiles : {rp_s!r} "
                    f"(attendu {sorted(REGLETTE_PROFILES)})"
                )
            if rp_s not in reglette_profiles:
                reglette_profiles.append(rp_s)
    elif raw_reg_single is not None:
        rp_s = str(raw_reg_single).strip().upper()
        if rp_s not in REGLETTE_PROFILES:
            raise ValueError(
                f"Profil de Réglette invalide dans reglette_profile : {rp_s!r} "
                f"(attendu {sorted(REGLETTE_PROFILES)})"
            )
        reglette_profiles.append(rp_s)
    else:
        reglette_profiles.append(CANONICAL_REGLETTE_PROFILE)

    raw_piste_list = manifest.get("profil_pistes")
    raw_piste_single = manifest.get("profil_piste")
    if raw_piste_list is not None and raw_piste_single is not None:
        raise ValueError("Spécifier soit 'profil_piste', soit 'profil_pistes', pas les deux.")
    profil_pistes: list[str] = []
    if raw_piste_list is not None:
        if not isinstance(raw_piste_list, list) or not raw_piste_list:
            raise ValueError("profil_pistes doit être une liste non vide.")
        for pp_item in raw_piste_list:
            pp_s = str(pp_item).strip().upper()
            if pp_s not in PROFIL_PISTE_SPECS:
                raise ValueError(
                    f"profil_piste invalide dans profil_pistes : {pp_s!r} "
                    f"(attendu {sorted(PROFIL_PISTE_SPECS)})"
                )
            if pp_s not in profil_pistes:
                profil_pistes.append(pp_s)
    elif raw_piste_single is not None:
        pp_s = str(raw_piste_single).strip().upper()
        if pp_s not in PROFIL_PISTE_SPECS:
            raise ValueError(
                f"profil_piste invalide : {pp_s!r} (attendu {sorted(PROFIL_PISTE_SPECS)})"
            )
        profil_pistes.append(pp_s)
    else:
        profil_pistes.append(CANONICAL_PROFIL_PISTE)

    sv_prefix = str(manifest.get("schema_version", ""))
    default_preset = (
        RULES_PRESET_V8_0
        if sv_prefix.startswith(("6.", "7.", "8.0"))
        else (RULES_PRESET_V8_1 if sv_prefix.startswith("8.1") else RULES_PRESET_V9_0)
    )
    raw_preset_in = str(manifest.get("rules_preset", default_preset)).strip().upper()
    if raw_preset_in not in ALLOWED_RULES_PRESETS:
        raise ValueError(
            f"rules_preset invalide : {raw_preset_in!r} (attendu {sorted(ALLOWED_RULES_PRESETS)})"
        )
    raw_preset = (
        default_preset
        if raw_preset_in == "NONE"
        else (raw_preset_in if raw_preset_in in RULES_PRESETS else default_preset)
    )

    raw_bonus_list = manifest.get("bonus_draw_modes")
    raw_bonus_single = manifest.get("bonus_draw_mode")
    if raw_bonus_list is not None and raw_bonus_single is not None:
        raise ValueError("Spécifier soit 'bonus_draw_mode', soit 'bonus_draw_modes', pas les deux.")
    bonus_draw_modes: list[str] = []
    if raw_bonus_list is not None:
        if not isinstance(raw_bonus_list, list) or not raw_bonus_list:
            raise ValueError("bonus_draw_modes doit être une liste non vide.")
        for bm_item in raw_bonus_list:
            bm_s = str(bm_item).strip().upper()
            if bm_s not in BONUS_DRAW_MODES:
                raise ValueError(
                    f"bonus_draw_mode invalide dans bonus_draw_modes : {bm_s!r} "
                    f"(attendu {sorted(BONUS_DRAW_MODES)})"
                )
            if bm_s not in bonus_draw_modes:
                bonus_draw_modes.append(bm_s)
    elif raw_bonus_single is not None:
        bm_s = str(raw_bonus_single).strip().upper()
        if bm_s not in BONUS_DRAW_MODES:
            raise ValueError(
                f"bonus_draw_mode invalide : {bm_s!r} (attendu {sorted(BONUS_DRAW_MODES)})"
            )
        bonus_draw_modes.append(bm_s)
    else:
        bonus_draw_modes.append(BONUS_DRAW_NONE)

    raw_repousse_list = manifest.get("repousse_modes")
    raw_repousse_single = manifest.get("repousse_mode")
    if raw_repousse_list is not None and raw_repousse_single is not None:
        raise ValueError("Spécifier soit 'repousse_mode', soit 'repousse_modes', pas les deux.")
    repousse_modes: list[str] = []
    if raw_repousse_list is not None:
        if not isinstance(raw_repousse_list, list) or not raw_repousse_list:
            raise ValueError("repousse_modes doit être une liste non vide.")
        for rm_item in raw_repousse_list:
            rm_s = str(rm_item).strip().upper()
            if rm_s not in REPOUSSE_MODES:
                raise ValueError(
                    f"repousse_mode invalide dans repousse_modes : {rm_s!r} "
                    f"(attendu {sorted(REPOUSSE_MODES)})"
                )
            if rm_s not in repousse_modes:
                repousse_modes.append(rm_s)
    elif raw_repousse_single is not None:
        rm_s = str(raw_repousse_single).strip().upper()
        if rm_s not in REPOUSSE_MODES:
            raise ValueError(
                f"repousse_mode invalide : {rm_s!r} (attendu {sorted(REPOUSSE_MODES)})"
            )
        repousse_modes.append(rm_s)
    else:
        repousse_modes.append(REPOUSSE_MODE_FREE_6_1)

    raw_charge_list = manifest.get("charge_modes")
    raw_charge_single = manifest.get("charge_mode")
    if raw_charge_list is not None and raw_charge_single is not None:
        raise ValueError("Spécifier soit 'charge_mode', soit 'charge_modes', pas les deux.")
    charge_modes: list[str] = []
    if raw_charge_list is not None:
        if not isinstance(raw_charge_list, list) or not raw_charge_list:
            raise ValueError("charge_modes doit être une liste non vide.")
        for cm_item in raw_charge_list:
            cm_s = str(cm_item).strip().upper()
            if cm_s not in CHARGE_MODES:
                raise ValueError(
                    f"charge_mode invalide dans charge_modes : {cm_s!r} "
                    f"(attendu {sorted(CHARGE_MODES)})"
                )
            if cm_s not in charge_modes:
                charge_modes.append(cm_s)
    elif raw_charge_single is not None:
        cm_s = str(raw_charge_single).strip().upper()
        if cm_s not in CHARGE_MODES:
            raise ValueError(
                f"charge_mode invalide : {cm_s!r} (attendu {sorted(CHARGE_MODES)})"
            )
        charge_modes.append(cm_s)
    else:
        charge_modes.append(CHARGE_MODE_V7_0)

    raw_patron_list = manifest.get("patron_modes")
    raw_patron_single = manifest.get("patron_enabled")
    if raw_patron_list is not None and raw_patron_single is not None:
        raise ValueError("Spécifier soit 'patron_enabled', soit 'patron_modes', pas les deux.")
    patron_modes: list[bool] = []
    if raw_patron_list is not None:
        if not isinstance(raw_patron_list, list) or not raw_patron_list:
            raise ValueError("patron_modes doit être une liste non vide de booléens.")
        for pm_item in raw_patron_list:
            pm_b = bool(pm_item)
            if pm_b not in patron_modes:
                patron_modes.append(pm_b)
    elif raw_patron_single is not None:
        patron_modes.append(bool(raw_patron_single))
    else:
        patron_modes.append(True)

    raw_eem_list = manifest.get("early_end_modes")
    raw_eem_single = manifest.get("early_end_mode")
    if raw_eem_list is not None and raw_eem_single is not None:
        raise ValueError("Spécifier soit 'early_end_mode', soit 'early_end_modes', pas les deux.")
    early_end_modes: list[str] = []
    if raw_eem_list is not None:
        if not isinstance(raw_eem_list, list) or not raw_eem_list:
            raise ValueError("early_end_modes doit être une liste non vide.")
        for em_item in raw_eem_list:
            em_s = str(em_item).strip().upper()
            if em_s not in EARLY_END_MODES:
                raise ValueError(
                    f"early_end_mode invalide dans early_end_modes : {em_s!r} "
                    f"(attendu {sorted(EARLY_END_MODES)})"
                )
            if em_s not in early_end_modes:
                early_end_modes.append(em_s)
    elif raw_eem_single is not None:
        em_s = str(raw_eem_single).strip().upper()
        if em_s not in EARLY_END_MODES:
            raise ValueError(
                f"early_end_mode invalide : {em_s!r} (attendu {sorted(EARLY_END_MODES)})"
            )
        early_end_modes.append(em_s)
    else:
        early_end_modes.append(EARLY_END_V7_0)

    raw_reve_rk1 = manifest.get("reve_recall_rank1_only")

    raw_r7_list = manifest.get("r7_modes")
    raw_r7_single = manifest.get("r7_choice_slide_or_alter")
    if raw_r7_list is not None and raw_r7_single is not None:
        raise ValueError("Spécifier soit 'r7_choice_slide_or_alter', soit 'r7_modes', pas les deux.")
    r7_modes: list[bool] = []
    if raw_r7_list is not None:
        if not isinstance(raw_r7_list, list) or not raw_r7_list:
            raise ValueError("r7_modes doit être une liste non vide de booléens.")
        for r7_item in raw_r7_list:
            r7_b = bool(r7_item)
            if r7_b not in r7_modes:
                r7_modes.append(r7_b)
    elif raw_r7_single is not None:
        r7_modes.append(bool(raw_r7_single))
    else:
        r7_modes.append(False)

    raw_scp_list = manifest.get("sommeil_closing_policies")
    raw_scp_single = manifest.get("sommeil_closing_policy")
    if raw_scp_list is not None and raw_scp_single is not None:
        raise ValueError(
            "Spécifier soit 'sommeil_closing_policy', soit 'sommeil_closing_policies', pas les deux."
        )
    sommeil_closing_policies: list[str] = []
    if raw_scp_list is not None:
        if not isinstance(raw_scp_list, list) or not raw_scp_list:
            raise ValueError("sommeil_closing_policies doit être une liste non vide.")
        for sc_item in raw_scp_list:
            sc_s = str(sc_item).strip().upper()
            if sc_s not in SOMMEIL_CLOSING_POLICIES:
                raise ValueError(
                    f"sommeil_closing_policy invalide : {sc_s!r} "
                    f"(attendu {sorted(SOMMEIL_CLOSING_POLICIES)})"
                )
            if sc_s not in sommeil_closing_policies:
                sommeil_closing_policies.append(sc_s)
    elif raw_scp_single is not None:
        sc_s = str(raw_scp_single).strip().upper()
        if sc_s not in SOMMEIL_CLOSING_POLICIES:
            raise ValueError(
                f"sommeil_closing_policy invalide : {sc_s!r} "
                f"(attendu {sorted(SOMMEIL_CLOSING_POLICIES)})"
            )
        sommeil_closing_policies.append(sc_s)
    else:
        sommeil_closing_policies.append(SOMMEIL_CLOSING_ASAP)

    continue_after_early_victory = bool(
        manifest.get("continue_after_early_victory", ref80_cfg.enabled)
    )

    multi_rp = len(reglette_profiles) > 1
    multi_pp = len(profil_pistes) > 1
    multi_bm = len(bonus_draw_modes) > 1
    multi_rm = len(repousse_modes) > 1
    multi_cm = len(charge_modes) > 1
    multi_pm = len(patron_modes) > 1
    multi_em = len(early_end_modes) > 1
    multi_r7 = len(r7_modes) > 1
    multi_scp = len(sommeil_closing_policies) > 1
    if not (
        multi_rp
        or multi_pp
        or multi_bm
        or multi_rm
        or multi_cm
        or multi_pm
        or multi_em
        or multi_r7
        or multi_scp
    ):
        sole_rp = reglette_profiles[0]
        sole_pp = profil_pistes[0]
        sole_bm = bonus_draw_modes[0]
        sole_rm = repousse_modes[0]
        sole_cm = charge_modes[0]
        sole_pm = patron_modes[0]
        sole_em = early_end_modes[0]
        sole_r7 = r7_modes[0]
        sole_scp = sommeil_closing_policies[0]
        sole_rk1 = bool(raw_reve_rk1) if raw_reve_rk1 is not None else False
        for v in profile_variants:
            v["reglette_profile"] = sole_rp
            v["profil_piste"] = sole_pp
            v["bonus_draw_mode"] = sole_bm
            v["repousse_mode"] = sole_rm
            v["charge_mode"] = sole_cm
            v["patron_enabled"] = sole_pm
            v["early_end_mode"] = sole_em
            v["rules_preset"] = raw_preset
            v["reve_recall_rank1_only"] = sole_rk1
            v["r7_choice_slide_or_alter"] = sole_r7
            v["sommeil_closing_policy"] = sole_scp
    else:
        expanded_variants: list[dict[str, Any]] = []
        new_idx = 0
        for v in profile_variants:
            base_vid = str(v["variant_id"])
            for rp_s in reglette_profiles:
                for pp_s in profil_pistes:
                    for bm_s in bonus_draw_modes:
                        for rm_s in repousse_modes:
                            for cm_s in charge_modes:
                                for pm_b in patron_modes:
                                    for em_s in early_end_modes:
                                        for r7_b in r7_modes:
                                            for sc_s in sommeil_closing_policies:
                                                v_copy = dict(v)
                                                v_copy["variant_idx"] = new_idx
                                                v_copy["reglette_profile"] = rp_s
                                                v_copy["profil_piste"] = pp_s
                                                v_copy["bonus_draw_mode"] = bm_s
                                                v_copy["repousse_mode"] = rm_s
                                                v_copy["charge_mode"] = cm_s
                                                v_copy["patron_enabled"] = pm_b
                                                v_copy["early_end_mode"] = em_s
                                                eff_rk1 = (
                                                    bool(raw_reve_rk1)
                                                    if raw_reve_rk1 is not None
                                                    else False
                                                )
                                                v_copy["reve_recall_rank1_only"] = eff_rk1
                                                v_copy["r7_choice_slide_or_alter"] = r7_b
                                                v_copy["sommeil_closing_policy"] = sc_s
                                                v_copy["rules_preset"] = raw_preset
                                                parts: list[str] = [] if base_vid == "BASE" else [base_vid]
                                                cs_map = dict(v.get("compared_slots") or {})
                                                if multi_rp:
                                                    parts.append(rp_s)
                                                    cs_map["reglette_profile"] = rp_s
                                                if multi_pp:
                                                    parts.append(pp_s)
                                                    cs_map["profil_piste"] = pp_s
                                                if multi_bm:
                                                    parts.append(f"BONUS_{bm_s}")
                                                    cs_map["bonus_draw_mode"] = bm_s
                                                if multi_rm:
                                                    parts.append(f"REPOUSSE_{rm_s}")
                                                    cs_map["repousse_mode"] = rm_s
                                                if multi_cm:
                                                    parts.append(cm_s)
                                                    cs_map["charge_mode"] = cm_s
                                                if multi_pm:
                                                    pm_lbl = "PATRON_ON" if pm_b else "PATRON_OFF"
                                                    parts.append(pm_lbl)
                                                    cs_map["patron_enabled"] = pm_lbl
                                                if multi_em:
                                                    parts.append(f"FINS_{em_s}")
                                                    cs_map["early_end_mode"] = em_s
                                                if multi_r7:
                                                    r7_lbl = "R7_CHOIX" if r7_b else "R7_ALTER"
                                                    parts.append(r7_lbl)
                                                    cs_map["r7_choice_slide_or_alter"] = r7_lbl
                                                if multi_scp:
                                                    parts.append(f"CLOS_{sc_s}")
                                                    cs_map["sommeil_closing_policy"] = sc_s
                                                new_vid = "__".join(parts) if parts else base_vid
                                                v_copy["variant_id"] = new_vid
                                                if base_vid == "BASE":
                                                    if multi_rp and not (
                                                        multi_pp
                                                        or multi_bm
                                                        or multi_rm
                                                        or multi_cm
                                                        or multi_pm
                                                        or multi_em
                                                        or multi_r7
                                                        or multi_scp
                                                    ):
                                                        v_copy["study_role"] = "reglette_compare"
                                                        v_copy["study_group_id"] = rp_s
                                                    else:
                                                        v_copy["study_role"] = "chassis_compare"
                                                        v_copy["study_group_id"] = new_vid
                                                v_copy["compared_slots"] = cs_map
                                                expanded_variants.append(v_copy)
                                                new_idx += 1
        profile_variants = expanded_variants

    raw_ref_vid = manifest.get("reference_variant_id")
    variant_ids = [str(v["variant_id"]) for v in profile_variants]
    if raw_ref_vid is not None:
        reference_variant_id = str(raw_ref_vid).strip()
        if reference_variant_id not in variant_ids:
            raise ValueError(
                f"reference_variant_id inconnu : {reference_variant_id!r} "
                f"(variantes résolues : {variant_ids})"
            )
    else:
        if CANONICAL_REGLETTE_PROFILE in variant_ids:
            reference_variant_id = CANONICAL_REGLETTE_PROFILE
        elif CANONICAL_PROFIL_PISTE in variant_ids:
            reference_variant_id = CANONICAL_PROFIL_PISTE
        elif "BONUS_NONE" in variant_ids:
            reference_variant_id = "BONUS_NONE"
        elif "BASE" in variant_ids:
            reference_variant_id = "BASE"
        elif "ALL_NEUTRE" in variant_ids:
            reference_variant_id = "ALL_NEUTRE"
        elif "ALL_ACTIVE" in variant_ids:
            reference_variant_id = "ALL_ACTIVE"
        else:
            reference_variant_id = variant_ids[0]

    # 3. Construction des unités de calcul (394 assises orientées V8, 197 diédrales ou cercles miroirs)
    base_peuples_raw = base_inst_raw.get("peuples_cercle", [])
    if not isinstance(base_peuples_raw, (list, tuple)):
        raise TypeError("base_instance.peuples_cercle doit être une liste de codes Peuples.")
    base_peuples: tuple[str, ...] = tuple(str(p).strip().upper() for p in base_peuples_raw)
    if base_peuples:
        if len(base_peuples) not in (3, 4, 5, 6) or len(set(base_peuples)) != len(base_peuples):
            raise ValueError(f"base_instance.peuples_cercle invalide : {base_peuples!r}")
        if any(p not in PEUPLES_ORDER for p in base_peuples):
            raise ValueError(f"Peuple inconnu dans base_instance.peuples_cercle : {base_peuples!r}")

    table_selection = str(manifest.get("table_selection", "BALANCED_CIRCLES")).strip().upper()
    if table_selection not in ALLOWED_TABLE_SELECTIONS:
        raise ValueError(
            f"table_selection invalide : {table_selection!r} "
            f"(attendu {sorted(ALLOWED_TABLE_SELECTIONS)})"
        )
    min_animaux = int(manifest.get("min_animaux_sauvages", 0))
    if not (0 <= min_animaux <= 3):
        raise ValueError(f"min_animaux_sauvages invalide (attendu 0..3) : {min_animaux}")

    all_197_assises = (
        enumerate_197_canonical_assises()
        if table_selection in ("ALL_197_ASSISES", "BENCHMARK_ASSISES")
        else ()
    )
    all_394_assises = (
        enumerate_394_oriented_assises()
        if table_selection == "ALL_394_ORIENTED_ASSISES"
        else ()
    )
    bench_keys = frozenset(BENCHMARK_ASSISE_KEYS)

    agency_target_bot = "B2" if "B2" in bot_list else bot_list[0]
    units: list[dict[str, Any]] = []
    config_idx = 0
    for b_name in bot_list:
        b_k_max = 0 if b_name == "B0" else explicit_k_max
        for n_pl in player_counts:
            use_exact_assises = (
                table_selection
                in ("ALL_197_ASSISES", "ALL_394_ORIENTED_ASSISES", "BENCHMARK_ASSISES")
                and len(base_peuples) != n_pl
            )
            assise_meta_by_tid: dict[str, tuple[str, str]] = {}

            if len(base_peuples) == n_pl:
                mir = mirror_peuples(base_peuples)
                t1_id = "-".join(base_peuples)
                t2_id = "-".join(mir)
                if games_per_cfg >= 2 and mir != base_peuples:
                    candidate_tables: tuple[tuple[str, tuple[str, ...]], ...] = (
                        (t1_id, base_peuples),
                        (t2_id, mir),
                    )
                else:
                    candidate_tables = ((t1_id, base_peuples),)
            elif table_selection == "ALL_394_ORIENTED_ASSISES":
                filtered_394 = [
                    a
                    for a in all_394_assises
                    if a.n_players == n_pl
                    and sum(1 for p in a.peuples if p in ANIMAUX_SAUVAGES) >= min_animaux
                ]
                candidate_tables = tuple((a.key, a.peuples) for a in filtered_394)
                for a in filtered_394:
                    assise_meta_by_tid[a.key] = (a.key, a.composition_key)
            elif use_exact_assises:
                filtered_assises = [
                    a
                    for a in all_197_assises
                    if a.n_players == n_pl
                    and sum(1 for p in a.peuples if p in ANIMAUX_SAUVAGES) >= min_animaux
                    and (table_selection == "ALL_197_ASSISES" or a.key in bench_keys)
                ]
                if not filtered_assises and table_selection == "BENCHMARK_ASSISES":
                    pool_n = [
                        a
                        for a in all_197_assises
                        if a.n_players == n_pl
                        and sum(1 for p in a.peuples if p in ANIMAUX_SAUVAGES) >= min_animaux
                    ]
                    if pool_n:
                        picked = [pool_n[0]]
                        if len(pool_n) > 1:
                            picked.append(pool_n[-1])
                        filtered_assises = picked
                candidate_tables = tuple((a.key, a.peuples) for a in filtered_assises)
                for a in filtered_assises:
                    assise_meta_by_tid[a.key] = (a.key, a.composition_key)
            elif table_selection in ("ALL_PEUPLE_COMBOS", "BALANCED_CIRCLES"):
                candidate_tables = balanced_neighbor_mirror_tables(
                    n_pl,
                    min_animaux_sauvages=min_animaux,
                    max_tables=games_per_cfg,
                    exp_seed=exp_seed,
                )
            else:
                candidate_tables = balanced_neighbor_mirror_tables(
                    n_pl,
                    min_animaux_sauvages=min_animaux,
                    max_tables=min(games_per_cfg, 10),
                    exp_seed=exp_seed,
                )

            if not candidate_tables:
                if table_selection == "BENCHMARK_ASSISES":
                    continue
                raise ValueError(
                    f"Aucune table légale pour n_players={n_pl} et min_animaux_sauvages={min_animaux}"
                )

            n_tables = len(candidate_tables)
            if use_exact_assises and reps_per_assise is not None:
                base_per_tbl = reps_per_assise
                rem_tbl = 0
            else:
                base_per_tbl = games_per_cfg // n_tables
                rem_tbl = games_per_cfg % n_tables

            table_groups: list[tuple[bool, tuple[tuple[int, str, tuple[str, ...]], ...]]] = []
            idx_t = 0
            while idx_t < n_tables:
                t_id_a, p_a = candidate_tables[idx_t]
                if (
                    table_selection == "ALL_394_ORIENTED_ASSISES"
                    and idx_t + 1 < n_tables
                    and canonicalize_cyclic_oriented_assise(mirror_peuples(p_a))[0]
                    == candidate_tables[idx_t + 1][0]
                ) or (
                    (not use_exact_assises)
                    and idx_t + 1 < n_tables
                    and mirror_peuples(p_a) == candidate_tables[idx_t + 1][1]
                ):
                    t_id_b, p_b = candidate_tables[idx_t + 1]
                    table_groups.append(
                        (True, ((idx_t, t_id_a, p_a), (idx_t + 1, t_id_b, p_b)))
                    )
                    idx_t += 2
                else:
                    table_groups.append((False, ((idx_t, t_id_a, p_a),)))
                    idx_t += 1

            for var in profile_variants:
                req_slot = var.get("required_active_slot")
                req_any_slots: tuple[str, ...] = tuple(var.get("required_any_slots", ()))
                rep_offset = 0
                emitted_for_var = False
                for is_mirror_pair, grp in table_groups:
                    max_g_in_grp = 0
                    for t_i, t_id, peuples in grp:
                        g_cnt = base_per_tbl + (1 if t_i < rem_tbl else 0)
                        if g_cnt <= 0:
                            continue
                        if b_name == "B3" and b3_reps_cap is not None:
                            g_cnt_eff = min(g_cnt, b3_reps_cap)
                        else:
                            g_cnt_eff = g_cnt
                        max_g_in_grp = max(max_g_in_grp, g_cnt)
                        tbl_active_slots = _active_slots_for_peuples_tuple(peuples)
                        if req_slot is not None and req_slot not in tbl_active_slots:
                            continue
                        if req_any_slots and not (tbl_active_slots & set(req_any_slots)):
                            continue
                        if t_id in assise_meta_by_tid:
                            assise_k, comp_k = assise_meta_by_tid[t_id]
                        else:
                            assise_k, _ = canonicalize_dihedral_assise(peuples)
                            comp_k = f"N{n_pl}-{''.join(p for p in ('H', 'E', 'M', 'R', 'O', 'I') if p in peuples)}"
                        emitted_for_var = True
                        units.append(
                            {
                                "campaign": campaign_name,
                                "config_id": config_idx,
                                "n_players": n_pl,
                                "n_machines_initial": 2 * n_pl,
                                "profil_piste": str(
                                    var.get("profil_piste", CANONICAL_PROFIL_PISTE)
                                ),
                                "reglette_profile": str(
                                    var.get("reglette_profile", CANONICAL_REGLETTE_PROFILE)
                                ),
                                "bonus_draw_mode": str(
                                    var.get("bonus_draw_mode", BONUS_DRAW_NONE)
                                ),
                                "repousse_mode": str(
                                    var.get("repousse_mode", REPOUSSE_MODE_FREE_6_1)
                                ),
                                "charge_mode": str(
                                    var.get("charge_mode", CHARGE_MODE_V7_0)
                                ),
                                "patron_enabled": bool(var.get("patron_enabled", True)),
                                "early_end_mode": str(var.get("early_end_mode", EARLY_END_V7_0)),
                                "rules_preset": str(var.get("rules_preset", RULES_PRESET_V9_0)),
                                "reve_recall_rank1_only": bool(var.get("reve_recall_rank1_only", False)),
                                "r7_choice_slide_or_alter": bool(var.get("r7_choice_slide_or_alter", False)),
                                "sommeil_closing_policy": str(
                                    var.get("sommeil_closing_policy", SOMMEIL_CLOSING_ASAP)
                                ),
                                "continue_after_early_victory": continue_after_early_victory,
                                **v8_manifest_overrides,
                                "variant_idx": var["variant_idx"],
                                "variant_id": var["variant_id"],
                                "study_role": str(var.get("study_role", "baseline")),
                                "study_group_id": str(var.get("study_group_id", "")),
                                "active_slots_count": len(var.get("active_slots", ())),
                                "compared_slots": var["compared_slots"],
                                "tile_profiles": var["tile_profiles"],
                                "micro_forks": is_micro_forks,
                                "fork_selection_rollouts": fork_n_sel,
                                "fork_eval_rollouts": fork_n_eval,
                                "fork_families": fork_families,
                                "include_v64_ockham_audit": include_v64_ockham_audit,
                                "extract_remarkable_traces": extract_traces_enabled,
                                "agency_study": (
                                    agency_cfg.to_dict()
                                    if (agency_cfg.enabled and b_name == agency_target_bot)
                                    else None
                                ),
                                "coordination_study": (
                                    coord_cfg.to_dict()
                                    if (coord_cfg.enabled and b_name == agency_target_bot)
                                    else None
                                ),
                                "referentiel_v74": (
                                    ref74_cfg.to_dict()
                                    if (ref74_cfg.enabled and b_name == agency_target_bot)
                                    else None
                                ),
                                "referentiel_v80": (
                                    ref80_cfg.to_dict()
                                    if (ref80_cfg.enabled and b_name == agency_target_bot)
                                    else None
                                ),
                                "simplicity_audit": (
                                    simp_cfg.to_dict()
                                    if (simp_cfg.enabled and b_name == agency_target_bot)
                                    else None
                                ),
                                "difficulty_audit": (
                                    diff_cfg.to_dict()
                                    if (diff_cfg.enabled and b_name == agency_target_bot)
                                    else None
                                ),
                                "b3_config": dict(b3_config),
                                "table_id": t_id,
                                "assise_key": assise_k,
                                "composition_key": comp_k,
                                "peuples": peuples,
                                "n_animaux_sauvages": sum(
                                    1 for p in peuples if p in ANIMAUX_SAUVAGES
                                ),
                                "has_insectes": 1 if "I" in peuples else 0,
                                "n_peuples_oniriques": sum(
                                    1 for p in peuples if p in PEUPLES_ONIRIQUES
                                ),
                                "is_mirror_pair": is_mirror_pair,
                                "bot": b_name,
                                "k_max": b_k_max,
                                "mode": mode,
                                "exp_seed": exp_seed,
                                "rep_start": rep_offset,
                                "n_games": g_cnt_eff,
                            }
                        )
                    rep_offset += max_g_in_grp
                if emitted_for_var:
                    config_idx += 1

    return {
        "campaign_name": campaign_name,
        "player_counts": player_counts,
        "profil_piste": profil_pistes[0],
        "profil_pistes": tuple(profil_pistes),
        "reglette_profiles": tuple(reglette_profiles),
        "bonus_draw_modes": tuple(bonus_draw_modes),
        "repousse_modes": tuple(repousse_modes),
        "charge_modes": tuple(charge_modes),
        "rules_preset": raw_preset,
        "patron_modes": tuple(patron_modes),
        "early_end_modes": tuple(early_end_modes),
        "r7_modes": tuple(r7_modes),
        "sommeil_closing_policies": tuple(sommeil_closing_policies),
        "continue_after_early_victory": continue_after_early_victory,
        **v8_manifest_overrides,
        "base_bundle_id": bundle_id,
        "base_tile_profiles": dict(base_map),
        "resolved_32_slots_sha256": resolved_32_slots_sha256,
        "profile_variants": profile_variants,
        "reference_variant_id": reference_variant_id,
        "ab_tile_protocol": ab_tile_protocol,
        "ab_slots": tuple(ab_slots),
        "modular_study_meta": modular_study_meta,
        "tested_tiles": tuple(tested_tiles_set),
        "varying_tiles": tuple(varying_tiles_set),
        "include_full_tile_metrics": include_full_tile_metrics,
        "include_v64_ockham_audit": include_v64_ockham_audit,
        "agency_study": agency_cfg.to_dict(),
        "coordination_study": coord_cfg.to_dict(),
        "referentiel_v74": ref74_cfg.to_dict(),
        "referentiel_v80": ref80_cfg.to_dict(),
        "simplicity_audit": simp_cfg.to_dict(),
        "difficulty_audit": diff_cfg.to_dict(),
        "extract_remarkable_traces": {
            "enabled": extract_traces_enabled,
            "max_games": extract_traces_max_games,
            "output_path": extract_traces_path,
        },
        "micro_forks": is_micro_forks,
        "fork_families": list(fork_families) if fork_families is not None else list(ALL_V6_4_FORK_FAMILIES),
        "b3_config": dict(b3_config),
        "b3_reps_cap": b3_reps_cap,
        "table_selection": table_selection,
        "reps_per_assise": reps_per_assise,
        "games_per_configuration": games_per_cfg,
        "total_configurations": config_idx,
        "total_games": sum(int(u["n_games"]) for u in units),
        "bot": bot_name,
        "bots": tuple(bot_list),
        "k_max": k_max_default,
        "mode": mode,
        "exp_seed": exp_seed,
        "units": units,
    }


def _execute_manifest_unit(unit: dict[str, Any]) -> dict[str, Any]:
    t0 = time.perf_counter()
    n_pl = int(unit["n_players"])
    mode = int(unit["mode"])
    peuples = tuple(unit["peuples"])
    profil_piste = str(unit.get("profil_piste", CANONICAL_PROFIL_PISTE))
    reglette_profile = str(unit.get("reglette_profile", CANONICAL_REGLETTE_PROFILE))
    bonus_draw_mode = str(unit.get("bonus_draw_mode", BONUS_DRAW_NONE))
    repousse_mode = str(unit.get("repousse_mode", REPOUSSE_MODE_FREE_6_1))
    charge_mode = str(unit.get("charge_mode", CHARGE_MODE_V7_0))
    patron_enabled = bool(unit.get("patron_enabled", False))
    early_end_mode = str(unit.get("early_end_mode", EARLY_END_V7_0))
    rules_preset = str(unit.get("rules_preset", RULES_PRESET_NONE))
    reve_recall_rank1_only = bool(unit.get("reve_recall_rank1_only", False))
    r7_choice_slide_or_alter = bool(unit.get("r7_choice_slide_or_alter", False))
    sommeil_closing_policy = str(unit.get("sommeil_closing_policy", SOMMEIL_CLOSING_ASAP))
    continue_after_early_victory = bool(unit.get("continue_after_early_victory", False))
    tile_profiles = tuple((str(s), str(p)) for s, p in unit["tile_profiles"])
    is_micro_forks = bool(unit.get("micro_forks", False))
    fork_n_sel = int(unit.get("fork_selection_rollouts", 3))
    fork_n_eval = int(unit.get("fork_eval_rollouts", 4))
    raw_ff = unit.get("fork_families")
    fork_families = tuple(str(f) for f in raw_ff) if raw_ff is not None else None
    include_v64_ockham = bool(unit.get("include_v64_ockham_audit", False))
    extract_traces = bool(unit.get("extract_remarkable_traces", False))
    b3_cfg: dict[str, Any] = dict(unit.get("b3_config") or {})
    assise_key = str(unit.get("assise_key", ""))
    composition_key = str(unit.get("composition_key", ""))
    n_animaux = int(
        unit.get("n_animaux_sauvages", sum(1 for p in peuples if p in ANIMAUX_SAUVAGES))
    )
    has_insectes = int(unit.get("has_insectes", 1 if "I" in peuples else 0))
    n_oniriques = int(
        unit.get("n_peuples_oniriques", sum(1 for p in peuples if p in PEUPLES_ONIRIQUES))
    )
    bot_name = str(unit["bot"])
    k_max = int(unit["k_max"])
    exp_seed = int(unit["exp_seed"])
    rep_start = int(unit["rep_start"])
    n_games = int(unit["n_games"])

    ratios: list[float] = []
    rep_ratios_bp: list[int] = []
    ratio_bp_counts: dict[str, int] = {}
    comm4_bp_counts: dict[str, int] = {}
    t8h_ratios: list[float] = []
    t8h_rep_ratios_bp: list[int] = []
    t8h_ratio_bp_counts: dict[str, int] = {}
    t8h_comm4_bp_counts: dict[str, int] = {}
    cnt_continued_games = 0
    sum_t8h_arbres = 0
    sum_t8h_ratio = 0.0
    sum_sq_t8h_ratio = 0.0
    cnt_t8h_arbres_pos = 0
    sum_t8h_arbres_communs = 0
    sum_t8h_ratio_arbres_communs = 0.0
    sum_t8h_tours = 0
    sum_t8h_physical_ops = 0
    sum_t8h_player_decisions = 0
    sum_t8h_fiddliness = 0.0
    sum_t8h_repousse_arbres = 0
    sum_t8h_continued_edited_ratio = 0.0
    sum_t8h_continued_turn8_ratio = 0.0
    sum_t8h_power_tokens_end_game = 0
    sum_t8h_blue_tokens_end_game = 0
    sum_t8h_trees_cut_act2 = 0
    sum_t8h_repousse_recall_completed = 0
    sum_t8h_repousse_recall_orphans = 0
    t8h_recall_comp_by_t = [0] * 8
    t8h_recall_orph_by_t = [0] * 8
    sum_patron_case_a_total = 0
    sum_patron_case_a_ext0 = 0
    sum_patron_case_a_ext1 = 0
    sum_patron_case_a_ext2 = 0
    patron_case_a_by_t = [0] * 8
    sum_patron_case_b_total = 0
    patron_case_b_by_t = [0] * 8
    sum_patron_oiseau_seen = 0
    sum_patron_oiseau_kept = 0
    sum_patron_oiseau_returned = 0
    sum_patron_dismantled_total = 0
    sum_patron_dismantled_act1 = 0
    sum_patron_dismantled_act2 = 0
    sum_patron_dismantled_gardiens = 0
    sum_patron_dismantled_reves = 0
    sum_patron_dismantled_nids = 0
    patron_dismantled_by_t = [0] * 8
    sum_patron_sommeil_broken = 0
    sum_patron_head_reves_dismantled = 0
    sum_repousse_recall_reves_rank1 = 0
    sum_patron_rank1_reves_dismantled = 0
    sum_sommeil_rank1_waiting_turns = 0
    sum_g13_depot_uses = 0
    sum_g13_parcel_uses = 0
    sum_nid_deploy_bug = 0
    sum_nid_deploy_foret = 0
    sum_edited_parade_avec_insectes = 0
    sum_edited_insectes_foret_unused_end = 0
    sum_edited_bugs_unused_end = 0
    sum_t8h_patron_case_a_total = 0
    sum_t8h_patron_case_b_total = 0
    sum_t8h_patron_dismantled_total = 0
    sum_t8h_patron_dismantled_act2 = 0
    sum_t8h_patron_dismantled_gardiens = 0
    sum_t8h_patron_dismantled_reves = 0
    sum_t8h_patron_dismantled_nids = 0
    t8h_patron_dismantled_by_t = [0] * 8
    sum_t8h_patron_sommeil_broken = 0
    sum_t8h_patron_head_reves_dismantled = 0
    sum_t8h_repousse_recall_reves_rank1 = 0
    sum_t8h_patron_rank1_reves_dismantled = 0
    sum_t8h_g13_depot_uses = 0
    sum_t8h_g13_parcel_uses = 0
    sum_t8h_nid_deploy_bug = 0
    sum_t8h_nid_deploy_foret = 0
    exploit_minus_t8_hist: dict[str, int] = {}
    sommeil_exploit_minus_t8_hist: dict[str, int] = {}
    eveil_exploit_minus_t8_hist: dict[str, int] = {}
    exploit_minus_t8_by_turn_hist: dict[str, dict[str, int]] = {}
    sum_sommeil_continued_ed_arbres = 0
    sum_sommeil_continued_t8_arbres = 0
    sum_eveil_continued_ed_arbres = 0
    sum_eveil_continued_t8_arbres = 0
    post_sommeil_games = 0
    post_sommeil_turns_obs = 0
    post_sommeil_turns_held = 0
    post_sommeil_held_t_plus_1 = 0
    post_sommeil_unbroken_to_t8 = 0
    post_sommeil_broke_once = 0
    post_sommeil_reappeared = 0
    post_eveil_games = 0
    post_eveil_turns_obs = 0
    post_eveil_turns_held = 0
    post_eveil_held_t_plus_1 = 0
    post_eveil_unbroken_to_t8 = 0
    post_eveil_broke_once = 0
    post_eveil_reappeared = 0
    post_any_window_broke_once = 0
    post_any_window_reappeared = 0
    sum_trees_cut_act1 = 0
    sum_trees_cut_act2 = 0
    sum_repousse_recall_completed = 0
    sum_repousse_recall_orphans = 0
    sum_repousse_recall_gardiens = 0
    sum_repousse_recall_reves = 0
    sum_repousse_recall_nids = 0
    sum_repousse_recall_reve_collisions = 0
    recall_comp_by_t = [0] * 8
    recall_orph_by_t = [0] * 8
    tile_act_acc: dict[str, int] = {}
    sum_arbres = 0
    sum_ratio = 0.0
    sum_sq_ratio = 0.0
    sum_arbres_end_act1 = 0
    sum_ratio_arbres_end_act1 = 0.0
    sum_arbres_communs = 0
    sum_ratio_arbres_communs = 0.0
    sum_sq_ratio_arbres_communs = 0.0
    sum_blue_tokens_end_act1 = 0
    sum_blue_tokens_end_game = 0
    games_with_ratissage = 0
    sum_first_ratissage_tour = 0
    sum_void_strikes = 0
    games_void_strikes = 0
    sum_strike_count = 0
    sum_abatteuse_zero_tree_strikes = 0
    games_abatteuse_zero_tree_strikes = 0
    sum_total_machine_activations = 0
    sum_depot_activations = 0
    sum_piege_accalmie_placed = 0
    sum_duel_blocks_leave = 0
    sum_duel_blocks_enter = 0
    games_duel_blocks_enter = 0
    sum_bourbier_blocks = 0
    games_bourbier_blocks = 0
    sum_r7_turns_at_rank1 = 0
    games_r7_turns_at_rank1 = 0
    sum_r7_rank1_reversals = 0
    games_r7_rank1_reversals = 0
    sum_r7_other_reversals = 0
    sum_tours = 0
    cnt_t8 = 0
    cnt_reve = 0
    cnt_reveil = 0
    cnt_end_t5 = 0
    sommeil_by_t = [0] * 9
    eveil_by_t = [0] * 9
    sum_sommeil_tours = 0
    sum_sommeil_ratio = 0.0
    sum_eveil_tours = 0
    sum_eveil_ratio = 0.0
    cnt_reveil_attempts = 0
    cnt_reveil_failures = 0
    cnt_gardien_bets_won = 0
    cnt_gardien_bets_lost = 0
    cnt_bouclier_lisiere_saves = 0
    cnt_reves_activated = 0
    cnt_machines_cancelled_by_reve = 0
    cnt_machines_bypassed_inactive_reve = 0
    sum_power_tokens_end_act1 = 0
    cnt_act1_reached = 0
    sum_power_tokens_end_game = 0
    cnt_charge_gains = 0
    cnt_charge_gains_act1 = 0
    cnt_charge_gains_act2 = 0
    cnt_furtivite_1_rive_turns = 0
    cnt_arbres_pos = 0

    sum_mem_debt = 0
    sum_law_mean = 0.0
    max_law_max = 0
    sum_fiddliness = 0.0
    sum_physical_ops = 0
    sum_player_decisions = 0
    sum_cascade_sweeps = 0
    sum_mid_combat = 0
    reveil_anat_acc: dict[str, int] = {k: 0 for k in REVEIL_ANATOMY_FIELDS}
    def_attr_acc: dict[str, int] = {k: 0 for k in DEFENSE_ATTRIBUTION_FIELDS}
    ok_sum_acc: dict[str, int] = {f"sum_{k}": 0 for k in OCKHAM_COUNT_FIELDS}
    ok_games_acc: dict[str, int] = {f"games_{k}": 0 for k in OCKHAM_COUNT_FIELDS}
    dil_sum_acc: dict[str, int] = {f"sum_{k}": 0 for k in DILEMMA_CHOICE_FIELDS}

    v64_ockham = V64DecisionAuditRecorder() if include_v64_ockham else None
    bm_tracker = RemarkableBookmarkTracker() if extract_traces else None

    fork_anchors = 0
    fork_anchors_missed = 0
    fork_diverged = 0
    sum_delta_v_neg = 0.0
    sum_sq_delta_v_neg = 0.0
    sum_c_prive = 0.0
    sum_sq_c_prive = 0.0
    sum_g_naive = 0.0
    sum_g_unbiased = 0.0
    sum_rho_delta = 0.0
    fork_2_1_anchors = 0
    sum_delta_v_2_1_b2_vs_b0 = 0.0
    sum_sq_delta_v_2_1_b2_vs_b0 = 0.0
    fork_2_1_reve_anchors = 0
    sum_delta_v_2_1_reve = 0.0
    sum_sq_delta_v_2_1_reve = 0.0
    fork_furt_rp_anchors = 0
    sum_delta_v_furt_rp = 0.0
    sum_sq_delta_v_furt_rp = 0.0
    fork_furt_rs_anchors = 0
    sum_delta_v_furt_rs = 0.0
    sum_sq_delta_v_furt_rs = 0.0
    fork_furt_sent_anchors = 0
    sum_delta_v_furt_sent = 0.0
    sum_sq_delta_v_furt_sent = 0.0
    fork_4_1_piege_anchors = 0
    sum_delta_v_4_1_piege = 0.0
    sum_sq_delta_v_4_1_piege = 0.0
    fork_6_1_enrac_anchors = 0
    sum_delta_v_6_1_enrac = 0.0
    sum_sq_delta_v_6_1_enrac = 0.0
    fork_eveil_anchors = 0
    sum_delta_v_eveil_vs_survival = 0.0
    sum_sq_delta_v_eveil_vs_survival = 0.0
    fork_2_2_gpari_anchors = 0
    sum_delta_v_2_2_gpari = 0.0
    sum_sq_delta_v_2_2_gpari = 0.0
    fork_2_1_chaman_anchors = 0
    sum_delta_v_2_1_chaman_chosen = 0.0
    sum_sq_delta_v_2_1_chaman_chosen = 0.0
    sum_delta_v_2_1_chaman_tmc = 0.0
    sum_sq_delta_v_2_1_chaman_tmc = 0.0
    fork_alteration_anchors = 0
    sum_delta_v_alteration = 0.0
    sum_sq_delta_v_alteration = 0.0
    fork_3_1_gicon_anchors = 0
    sum_delta_v_3_1_gicon = 0.0
    sum_sq_delta_v_3_1_gicon = 0.0
    # Extensions micro-forks v6.5 (tactiques atomiques)
    fork_v65_derriere_anchors = 0
    sum_delta_v_v65_derriere_pmc = 0.0
    sum_sq_delta_v_v65_derriere_pmc = 0.0
    sum_delta_v_v65_derriere_ch = 0.0
    sum_sq_delta_v_v65_derriere_ch = 0.0
    fork_v65_sabotage_anchors = 0
    sum_delta_v_v65_sabotage_ch = 0.0
    sum_sq_delta_v_v65_sabotage_ch = 0.0
    sum_delta_v_v65_sabotage_rmr = 0.0
    sum_sq_delta_v_v65_sabotage_rmr = 0.0
    fork_v65_oiseau_de_anchors = 0
    sum_delta_v_v65_oiseau_de = 0.0
    sum_sq_delta_v_v65_oiseau_de = 0.0
    fork_v65_oiseau_de_min_anchors = 0
    sum_delta_v_v65_oiseau_de_min = 0.0
    sum_sq_delta_v_v65_oiseau_de_min = 0.0
    fork_v65_perch_orient_anchors = 0
    sum_delta_v_v65_perch_orient = 0.0
    sum_sq_delta_v_v65_perch_orient = 0.0
    fork_v65_perch_none_anchors = 0
    sum_delta_v_v65_perch_none = 0.0
    sum_sq_delta_v_v65_perch_none = 0.0
    fork_v65_bug_devant_anchors = 0
    sum_delta_v_v65_bug_devant_dmp = 0.0
    sum_sq_delta_v_v65_bug_devant_dmp = 0.0
    sum_delta_v_v65_bug_devant_ch = 0.0
    sum_sq_delta_v_v65_bug_devant_ch = 0.0
    fork_v65_bug_any_anchors = 0
    sum_delta_v_v65_bug_any = 0.0
    sum_sq_delta_v_v65_bug_any = 0.0
    fork_v65_duel_pose_anchors = 0
    sum_delta_v_v65_duel_pose = 0.0
    sum_sq_delta_v_v65_duel_pose = 0.0
    fork_v65_duel_tenu_anchors = 0
    sum_delta_v_v65_duel_tenu = 0.0
    sum_sq_delta_v_v65_duel_tenu = 0.0
    fork_v65_reve1_anchors = 0
    sum_delta_v_v65_reve1 = 0.0
    sum_sq_delta_v_v65_reve1 = 0.0
    fork_v65_sommeil_marche_anchors = 0
    sum_delta_v_v65_sommeil_marche = 0.0
    sum_sq_delta_v_v65_sommeil_marche = 0.0
    sum_delta_som_v65_sommeil_marche = 0.0
    sum_sq_delta_som_v65_sommeil_marche = 0.0

    for i in range(n_games):
        rep_id = rep_start + i
        eff_preset = rules_preset if rules_preset in RULES_PRESETS else RULES_PRESET_V9_0
        cfg = GameConfig(
            n_players=n_pl,
            mode=mode,
            peuples=peuples,
            exp_seed=exp_seed,
            rep_id=rep_id,
            max_revision_passes=k_max,
            tile_profiles=tile_profiles if mode >= 3 else (),
            profil_piste=profil_piste,
            rules_preset=eff_preset,
            continue_after_early_victory=continue_after_early_victory,
            probe_duel_entry_only=bool(unit.get("probe_duel_entry_only", False)),
            probe_croc_2def=bool(unit.get("probe_croc_2def", False)),
            probe_no_ralliement=bool(unit.get("probe_no_ralliement", False)),
            v81_min_early_victory_turn=int(unit.get("v81_min_early_victory_turn", 1)),
            v81_reve_entry_cols_4_6=bool(unit.get("v81_reve_entry_cols_4_6", False)),
            v81_nid_joker_min_threshold_3=bool(unit.get("v81_nid_joker_min_threshold_3", False)),
            v81_machines_start_p1_p2=bool(unit.get("v81_machines_start_p1_p2", False)),
            v81_croc_neighbors_only=bool(unit.get("v81_croc_neighbors_only", False)),
            v81_alterations_cap=int(unit.get("v81_alterations_cap", 3)),
            v81_essaim_cap=int(unit.get("v81_essaim_cap", 5)),
            v81_vigie_opens_frontiers=bool(unit.get("v81_vigie_opens_frontiers", False)),
            v81_ordinary_drift_jumps_reves=bool(unit.get("v81_ordinary_drift_jumps_reves", False)),
            v81_auto_inhale_col1=bool(unit.get("v81_auto_inhale_col1", False)),
            v81_machines_start_p3_p4=bool(unit.get("v81_machines_start_p3_p4", False)),
            v81_abatteuse_soft_stump_first=bool(unit.get("v81_abatteuse_soft_stump_first", False)),
            v90_piste_3_tactiques=bool(unit.get("v90_piste_3_tactiques", False)),
            v90_reptiles_3_pieges=bool(unit.get("v90_reptiles_3_pieges", False)),
            v90_disable_sabotage_sac=bool(unit.get("v90_disable_sabotage_sac", False)),
            v90_patron_no_coupe_rase=bool(unit.get("v90_patron_no_coupe_rase", False)),
        )

        if is_micro_forks:
            anchor_tour = 2 if (i % 2 == 0) else 3
            cf = run_v6_4_causal_forks_on_config(
                cfg,
                target_tour=anchor_tour,
                is_b2=(bot_name != "B1"),
                n_selection_rollouts=fork_n_sel,
                n_eval_rollouts=fork_n_eval,
                k_max_future=max(1, k_max),
                fork_families=fork_families,
            )
            if cf.mf_2_2 is None:
                fork_anchors_missed += 1
            else:
                fork_anchors += 1
                if cf.mf_2_2.diverged_in_2_2:
                    fork_diverged += 1
                sum_delta_v_neg += cf.mf_2_2.delta_v_negociation
                sum_sq_delta_v_neg += cf.mf_2_2.delta_v_negociation ** 2
                sum_c_prive += cf.mf_2_2.c_prive
                sum_sq_c_prive += cf.mf_2_2.c_prive ** 2
                sum_g_naive += cf.mf_2_2.g_naive_selection
                sum_g_unbiased += cf.mf_2_2.g_unbiased_eval
                sum_rho_delta += cf.mf_2_2.rho_delta
            if cf.has_2_1_anchor:
                fork_2_1_anchors += 1
                sum_delta_v_2_1_b2_vs_b0 += cf.delta_v_2_1_b2_vs_b0
                sum_sq_delta_v_2_1_b2_vs_b0 += cf.delta_v_2_1_b2_vs_b0 ** 2
            if cf.has_2_1_reve_fork:
                fork_2_1_reve_anchors += 1
                sum_delta_v_2_1_reve += cf.delta_v_2_1_reve
                sum_sq_delta_v_2_1_reve += cf.delta_v_2_1_reve ** 2
            if cf.has_furt_rive_piege_fork:
                fork_furt_rp_anchors += 1
                sum_delta_v_furt_rp += cf.delta_v_furt_rive_piege
                sum_sq_delta_v_furt_rp += cf.delta_v_furt_rive_piege ** 2
            if cf.has_furt_rive_sabotage_fork:
                fork_furt_rs_anchors += 1
                sum_delta_v_furt_rs += cf.delta_v_furt_rive_sabotage
                sum_sq_delta_v_furt_rs += cf.delta_v_furt_rive_sabotage ** 2
            if cf.has_furt_sentinelle_fork:
                fork_furt_sent_anchors += 1
                sum_delta_v_furt_sent += cf.delta_v_furt_sentinelle
                sum_sq_delta_v_furt_sent += cf.delta_v_furt_sentinelle ** 2
            if cf.has_4_1_piege_fork:
                fork_4_1_piege_anchors += 1
                sum_delta_v_4_1_piege += cf.delta_v_4_1_pose_piege
                sum_sq_delta_v_4_1_piege += cf.delta_v_4_1_pose_piege ** 2
            if cf.has_6_1_enracinement_fork:
                fork_6_1_enrac_anchors += 1
                sum_delta_v_6_1_enrac += cf.delta_v_6_1_enracinement
                sum_sq_delta_v_6_1_enrac += cf.delta_v_6_1_enracinement ** 2
            if cf.has_eveil_fork:
                fork_eveil_anchors += 1
                sum_delta_v_eveil_vs_survival += cf.delta_v_eveil_vs_survival
                sum_sq_delta_v_eveil_vs_survival += cf.delta_v_eveil_vs_survival ** 2
            if cf.has_2_2_gardien_pari_fork:
                fork_2_2_gpari_anchors += 1
                sum_delta_v_2_2_gpari += cf.delta_v_2_2_gardien_pari
                sum_sq_delta_v_2_2_gpari += cf.delta_v_2_2_gardien_pari ** 2
            if cf.has_2_1_chaman_fork:
                fork_2_1_chaman_anchors += 1
                sum_delta_v_2_1_chaman_chosen += cf.delta_v_2_1_chaman_chosen_vs_alt
                sum_sq_delta_v_2_1_chaman_chosen += cf.delta_v_2_1_chaman_chosen_vs_alt ** 2
                sum_delta_v_2_1_chaman_tmc += cf.delta_v_2_1_chaman_tambour_minus_chant
                sum_sq_delta_v_2_1_chaman_tmc += cf.delta_v_2_1_chaman_tambour_minus_chant ** 2
            if cf.has_alteration_fork:
                fork_alteration_anchors += 1
                sum_delta_v_alteration += cf.delta_v_alteration
                sum_sq_delta_v_alteration += cf.delta_v_alteration ** 2
            if cf.has_3_1_gardien_icone_fork:
                fork_3_1_gicon_anchors += 1
                sum_delta_v_3_1_gicon += cf.delta_v_3_1_gardien_icone
                sum_sq_delta_v_3_1_gicon += cf.delta_v_3_1_gardien_icone ** 2
            if cf.has_v65_parade_derriere_charge_fork:
                fork_v65_derriere_anchors += 1
                sum_delta_v_v65_derriere_pmc += cf.delta_v_v65_parade_derriere_parry_minus_concede
                sum_sq_delta_v_v65_derriere_pmc += cf.delta_v_v65_parade_derriere_parry_minus_concede ** 2
                sum_delta_v_v65_derriere_ch += cf.delta_v_v65_parade_derriere_chosen_vs_alt
                sum_sq_delta_v_v65_derriere_ch += cf.delta_v_v65_parade_derriere_chosen_vs_alt ** 2
            if cf.has_v65_sabotage_fork:
                fork_v65_sabotage_anchors += 1
                sum_delta_v_v65_sabotage_ch += cf.delta_v_v65_sabotage_chosen_vs_alt
                sum_sq_delta_v_v65_sabotage_ch += cf.delta_v_v65_sabotage_chosen_vs_alt ** 2
                sum_delta_v_v65_sabotage_rmr += cf.delta_v_v65_sabotage_refroidir_minus_reculer
                sum_sq_delta_v_v65_sabotage_rmr += cf.delta_v_v65_sabotage_refroidir_minus_reculer ** 2
            if cf.has_v65_oiseau_de_fork:
                fork_v65_oiseau_de_anchors += 1
                sum_delta_v_v65_oiseau_de += cf.delta_v_v65_oiseau_de_chosen_vs_alt
                sum_sq_delta_v_v65_oiseau_de += cf.delta_v_v65_oiseau_de_chosen_vs_alt ** 2
            if cf.has_v65_oiseau_de_libre_vs_min_fork:
                fork_v65_oiseau_de_min_anchors += 1
                sum_delta_v_v65_oiseau_de_min += cf.delta_v_v65_oiseau_de_libre_vs_min
                sum_sq_delta_v_v65_oiseau_de_min += cf.delta_v_v65_oiseau_de_libre_vs_min ** 2
            if cf.has_v65_oiseau_perchoir_orient_fork:
                fork_v65_perch_orient_anchors += 1
                sum_delta_v_v65_perch_orient += cf.delta_v_v65_oiseau_perchoir_orient
                sum_sq_delta_v_v65_perch_orient += cf.delta_v_v65_oiseau_perchoir_orient ** 2
            if cf.has_v65_oiseau_perchoir_vs_none_fork:
                fork_v65_perch_none_anchors += 1
                sum_delta_v_v65_perch_none += cf.delta_v_v65_oiseau_perchoir_vs_none
                sum_sq_delta_v_v65_perch_none += cf.delta_v_v65_oiseau_perchoir_vs_none ** 2
            if cf.has_v65_bug_devant_fork:
                fork_v65_bug_devant_anchors += 1
                sum_delta_v_v65_bug_devant_dmp += cf.delta_v_v65_bug_devant_deviate_minus_pass
                sum_sq_delta_v_v65_bug_devant_dmp += cf.delta_v_v65_bug_devant_deviate_minus_pass ** 2
                sum_delta_v_v65_bug_devant_ch += cf.delta_v_v65_bug_devant_chosen_vs_alt
                sum_sq_delta_v_v65_bug_devant_ch += cf.delta_v_v65_bug_devant_chosen_vs_alt ** 2
            if cf.has_v65_bug_any_fork:
                fork_v65_bug_any_anchors += 1
                sum_delta_v_v65_bug_any += cf.delta_v_v65_bug_any_vs_pass
                sum_sq_delta_v_v65_bug_any += cf.delta_v_v65_bug_any_vs_pass ** 2
            if cf.has_v65_duel_pose_fork:
                fork_v65_duel_pose_anchors += 1
                sum_delta_v_v65_duel_pose += cf.delta_v_v65_duel_pose
                sum_sq_delta_v_v65_duel_pose += cf.delta_v_v65_duel_pose ** 2
            if cf.has_v65_duel_tenu_fork:
                fork_v65_duel_tenu_anchors += 1
                sum_delta_v_v65_duel_tenu += cf.delta_v_v65_duel_tenu
                sum_sq_delta_v_v65_duel_tenu += cf.delta_v_v65_duel_tenu ** 2
            if cf.has_v65_reve_rang1_fork:
                fork_v65_reve1_anchors += 1
                sum_delta_v_v65_reve1 += cf.delta_v_v65_reve_rang1
                sum_sq_delta_v_v65_reve1 += cf.delta_v_v65_reve_rang1 ** 2
            if cf.has_v65_sommeil_marche_fork:
                fork_v65_sommeil_marche_anchors += 1
                sum_delta_v_v65_sommeil_marche += cf.delta_v_v65_sommeil_marche
                sum_sq_delta_v_v65_sommeil_marche += cf.delta_v_v65_sommeil_marche ** 2
                sum_delta_som_v65_sommeil_marche += cf.delta_sommeil_prob_v65_sommeil_marche
                sum_sq_delta_som_v65_sommeil_marche += cf.delta_sommeil_prob_v65_sommeil_marche ** 2

        trk = TelemetryTracker()
        st = GameState(cfg)
        if bot_name == "B0":
            res = play_game_b0(st, max_steps=2000, telemetry=trk, on_decision=v64_ockham)
        elif bot_name == "B1":
            res = play_game_b1(st, k_max_passes=k_max, max_steps=2000, telemetry=trk, on_decision=v64_ockham)
        elif bot_name == "B_COURSE":
            res = play_game_b_course(
                st, k_max_passes=k_max, max_steps=2000, telemetry=trk, on_decision=v64_ockham
            )
        elif bot_name == "B_PREPA":
            res = play_game_b_prepa(
                st, k_max_passes=k_max, max_steps=2000, telemetry=trk, on_decision=v64_ockham
            )
        elif bot_name == "B2_OPEN":
            res = play_game_b2_open(
                st, k_max_passes=k_max, max_steps=2000, telemetry=trk, on_decision=v64_ockham
            )
        elif bot_name == "B3":
            res = play_game_b3(
                st,
                k_max_passes=max(1, k_max),
                max_steps=2000,
                telemetry=trk,
                on_decision=v64_ockham,
                **b3_cfg,
            )
        else:
            res = play_game_b2(
                st, k_max_passes=k_max, max_steps=2000, telemetry=trk, on_decision=v64_ockham
            )

        ts = trk.summary()
        if continue_after_early_victory:
            ed = trk.edited_horizon_or_final(res)
            ed_res = get_edited_game_over(st, res)
            rt = float(ed.ratio_arbres)
            tf = int(ed.tour_fin)
            ed_score = int(ed.score_arbres)
            ed_cause = str(ed.cause_fin)
            rt_c4 = float(ed.ratio_arbres_communs)
            ed_c4_arbres = int(ed.arbres_communs)
            ed_blue_end = int(ed.blue_tokens_end_game)
            ed_pow_end = int(ed.power_tokens_end_game)
            ed_mem_debt = int(ed.mem_debt_score)
            ed_fidd = float(ed.fiddliness_ratio)
            ed_phys_ops = int(ed.total_physical_ops)
            ed_decisions = int(ed.total_player_decisions)
            ed_repousse = int(ed.arbres_repousse_finale)
            ed_cut_act1 = int(ed.trees_cut_act1)
            ed_cut_act2 = int(ed.trees_cut_act2)
            ed_rec_comp = int(ed.repousse_recall_completed)
            ed_rec_orph = int(ed.repousse_recall_orphans)
            ed_rec_g = int(ed.repousse_recall_gardiens)
            ed_rec_r = int(ed.repousse_recall_reves)
            ed_rec_m = int(ed.repousse_recall_nids)
            ed_rec_col = int(ed.repousse_recall_reve_collisions)
            ed_rec_comp_t = ed.repousse_recall_completed_by_turn
            ed_rec_orph_t = ed.repousse_recall_orphans_by_turn
            ed_pat_ca = int(ed.patron_case_a_total)
            ed_pat_ca0 = int(ed.patron_case_a_ext0)
            ed_pat_ca1 = int(ed.patron_case_a_ext1)
            ed_pat_ca2 = int(ed.patron_case_a_ext2)
            ed_pat_ca_t = ed.patron_case_a_by_turn
            ed_pat_cb = int(ed.patron_case_b_total)
            ed_pat_cb_t = ed.patron_case_b_by_turn
            ed_pat_os = int(ed.patron_oiseau_seen)
            ed_pat_ok = int(ed.patron_oiseau_kept)
            ed_pat_or = int(ed.patron_oiseau_returned)
            ed_pat_dis = int(ed.patron_dismantled_total)
            ed_pat_dis1 = int(ed.patron_dismantled_act1)
            ed_pat_dis2 = int(ed.patron_dismantled_act2)
            ed_pat_disg = int(ed.patron_dismantled_gardiens)
            ed_pat_disr = int(ed.patron_dismantled_reves)
            ed_pat_dism = int(ed.patron_dismantled_nids)
            ed_pat_dis_t = ed.patron_dismantled_by_turn
            ed_pat_som_brk = int(ed.patron_sommeil_alignments_broken)
            ed_pat_head_r = int(ed.patron_head_reves_dismantled)
            ed_rec_r1 = int(ed.repousse_recall_reves_rank1)
            ed_pat_r1_dis = int(ed.patron_rank1_reves_dismantled)
            ed_wait_r1 = int(ed.sommeil_rank1_waiting_turns)
            ed_g13_dep = int(ed.g13_depot_uses)
            ed_g13_par = int(ed.g13_parcel_uses)
            ed_nid_bug = int(ed.nid_deploy_bug)
            ed_nid_for = int(ed.nid_deploy_foret)
            ed_parade_ins = int(ed.da_parade_avec_insectes)
            ed_ins_for_end = int(ed.insectes_foret_unused_end)
            ed_bugs_end = int(ed.bugs_unused_end)

            rt8 = float(res.ratio_arbres)
            bp8 = round(rt8 * 10000)
            t8h_ratios.append(rt8)
            t8h_rep_ratios_bp.append(bp8)
            bp8_key = str(bp8)
            t8h_ratio_bp_counts[bp8_key] = t8h_ratio_bp_counts.get(bp8_key, 0) + 1
            rt8_c4 = float(trk.ratio_arbres_communs)
            c4_8_key = str(round(rt8_c4 * 10000))
            t8h_comm4_bp_counts[c4_8_key] = t8h_comm4_bp_counts.get(c4_8_key, 0) + 1
            sum_t8h_arbres += int(res.score_arbres)
            sum_t8h_ratio += rt8
            sum_sq_t8h_ratio += rt8 * rt8
            if res.score_arbres > 0:
                cnt_t8h_arbres_pos += 1
            sum_t8h_arbres_communs += int(trk.arbres_communs_fin)
            sum_t8h_ratio_arbres_communs += rt8_c4
            sum_t8h_tours += int(res.tour_fin)
            sum_t8h_physical_ops += int(ts.total_physical_ops)
            sum_t8h_player_decisions += int(ts.total_player_decisions)
            sum_t8h_fiddliness += float(ts.fiddliness_ratio)
            sum_t8h_repousse_arbres += int(ts.da_arbres_repousse_finale)
            sum_t8h_power_tokens_end_game += int(ts.power_tokens_end_game)
            sum_t8h_blue_tokens_end_game += int(trk.blue_tokens_end_game)
            sum_t8h_trees_cut_act2 += int(trk.trees_cut_act2)
            sum_t8h_repousse_recall_completed += int(trk.repousse_recall_completed)
            sum_t8h_repousse_recall_orphans += int(trk.repousse_recall_orphans)
            sum_t8h_patron_case_a_total += int(trk.patron_case_a_total)
            sum_t8h_patron_case_b_total += int(trk.patron_case_b_total)
            sum_t8h_patron_dismantled_total += int(trk.patron_dismantled_total)
            sum_t8h_patron_dismantled_act2 += int(trk.patron_dismantled_act2)
            sum_t8h_patron_dismantled_gardiens += int(trk.patron_dismantled_gardiens)
            sum_t8h_patron_dismantled_reves += int(trk.patron_dismantled_reves)
            sum_t8h_patron_dismantled_nids += int(trk.patron_dismantled_nids)
            sum_t8h_patron_sommeil_broken += int(trk.patron_sommeil_alignments_broken)
            sum_t8h_patron_head_reves_dismantled += int(trk.patron_head_reves_dismantled)
            sum_t8h_repousse_recall_reves_rank1 += int(trk.repousse_recall_reves_rank1)
            sum_t8h_patron_rank1_reves_dismantled += int(trk.patron_rank1_reves_dismantled)
            sum_t8h_g13_depot_uses += int(trk.g13_depot_uses)
            sum_t8h_g13_parcel_uses += int(trk.g13_parcel_uses)
            sum_t8h_nid_deploy_bug += int(trk.nid_deploy_bug)
            sum_t8h_nid_deploy_foret += int(trk.nid_deploy_foret)
            for t_idx in range(8):
                t8h_recall_comp_by_t[t_idx] += int(trk.repousse_recall_completed_by_turn[t_idx])
                t8h_recall_orph_by_t[t_idx] += int(trk.repousse_recall_orphans_by_turn[t_idx])
                t8h_patron_dismantled_by_t[t_idx] += int(trk.patron_dismantled_by_turn[t_idx])
            if ed.had_early_victory:
                cnt_continued_games += 1
                sum_t8h_continued_edited_ratio += rt
                sum_t8h_continued_turn8_ratio += rt8
                delta_trees = int(ed_score) - int(res.score_arbres)
                dt_k = str(delta_trees)
                exploit_minus_t8_hist[dt_k] = exploit_minus_t8_hist.get(dt_k, 0) + 1
                tf_k = str(tf)
                sub_th = exploit_minus_t8_by_turn_hist.setdefault(tf_k, {})
                sub_th[dt_k] = sub_th.get(dt_k, 0) + 1
                if trk.post_exploit_any_window_broke_once:
                    post_any_window_broke_once += 1
                if trk.post_exploit_any_window_reappeared:
                    post_any_window_reappeared += 1
                if ed_cause in (CAUSE_REVE_RANG_1, CAUSE_SOMMEIL_PATRON, CAUSE_SOMMEIL_AND_EVEIL):
                    sommeil_exploit_minus_t8_hist[dt_k] = (
                        sommeil_exploit_minus_t8_hist.get(dt_k, 0) + 1
                    )
                    sum_sommeil_continued_ed_arbres += int(ed_score)
                    sum_sommeil_continued_t8_arbres += int(res.score_arbres)
                    post_sommeil_games += 1
                    post_sommeil_turns_obs += int(trk.post_exploit_turns_observed)
                    post_sommeil_turns_held += int(trk.post_exploit_same_cause_turns_held)
                    if trk.post_exploit_same_cause_held_next_turn:
                        post_sommeil_held_t_plus_1 += 1
                    if trk.post_exploit_same_cause_unbroken_to_t8:
                        post_sommeil_unbroken_to_t8 += 1
                    if trk.post_exploit_same_cause_broke_once:
                        post_sommeil_broke_once += 1
                    if trk.post_exploit_same_cause_reappeared:
                        post_sommeil_reappeared += 1
                elif ed_cause in (CAUSE_REVEIL_GARDIENS, CAUSE_EVEIL_FORET):
                    eveil_exploit_minus_t8_hist[dt_k] = (
                        eveil_exploit_minus_t8_hist.get(dt_k, 0) + 1
                    )
                    sum_eveil_continued_ed_arbres += int(ed_score)
                    sum_eveil_continued_t8_arbres += int(res.score_arbres)
                    post_eveil_games += 1
                    post_eveil_turns_obs += int(trk.post_exploit_turns_observed)
                    post_eveil_turns_held += int(trk.post_exploit_same_cause_turns_held)
                    if trk.post_exploit_same_cause_held_next_turn:
                        post_eveil_held_t_plus_1 += 1
                    if trk.post_exploit_same_cause_unbroken_to_t8:
                        post_eveil_unbroken_to_t8 += 1
                    if trk.post_exploit_same_cause_broke_once:
                        post_eveil_broke_once += 1
                    if trk.post_exploit_same_cause_reappeared:
                        post_eveil_reappeared += 1
        else:
            ed_res = res
            rt = float(res.ratio_arbres)
            tf = int(res.tour_fin)
            ed_score = int(res.score_arbres)
            ed_cause = str(res.cause_fin)
            rt_c4 = float(trk.ratio_arbres_communs)
            ed_c4_arbres = int(trk.arbres_communs_fin)
            ed_blue_end = int(trk.blue_tokens_end_game)
            ed_pow_end = int(ts.power_tokens_end_game)
            ed_mem_debt = int(ts.mem_debt_score)
            ed_fidd = float(ts.fiddliness_ratio)
            ed_phys_ops = int(ts.total_physical_ops)
            ed_decisions = int(ts.total_player_decisions)
            ed_repousse = int(ts.da_arbres_repousse_finale)
            ed_cut_act1 = int(trk.trees_cut_act1)
            ed_cut_act2 = int(trk.trees_cut_act2)
            ed_rec_comp = int(trk.repousse_recall_completed)
            ed_rec_orph = int(trk.repousse_recall_orphans)
            ed_rec_g = int(trk.repousse_recall_gardiens)
            ed_rec_r = int(trk.repousse_recall_reves)
            ed_rec_m = int(trk.repousse_recall_nids)
            ed_rec_col = int(trk.repousse_recall_reve_collisions)
            ed_rec_comp_t = tuple(trk.repousse_recall_completed_by_turn)
            ed_rec_orph_t = tuple(trk.repousse_recall_orphans_by_turn)
            ed_pat_ca = int(trk.patron_case_a_total)
            ed_pat_ca0 = int(trk.patron_case_a_ext0)
            ed_pat_ca1 = int(trk.patron_case_a_ext1)
            ed_pat_ca2 = int(trk.patron_case_a_ext2)
            ed_pat_ca_t = tuple(trk.patron_case_a_by_turn)
            ed_pat_cb = int(trk.patron_case_b_total)
            ed_pat_cb_t = tuple(trk.patron_case_b_by_turn)
            ed_pat_os = int(trk.patron_oiseau_seen)
            ed_pat_ok = int(trk.patron_oiseau_kept)
            ed_pat_or = int(trk.patron_oiseau_returned)
            ed_pat_dis = int(trk.patron_dismantled_total)
            ed_pat_dis1 = int(trk.patron_dismantled_act1)
            ed_pat_dis2 = int(trk.patron_dismantled_act2)
            ed_pat_disg = int(trk.patron_dismantled_gardiens)
            ed_pat_disr = int(trk.patron_dismantled_reves)
            ed_pat_dism = int(trk.patron_dismantled_nids)
            ed_pat_dis_t = tuple(trk.patron_dismantled_by_turn)
            ed_pat_som_brk = int(trk.patron_sommeil_alignments_broken)
            ed_pat_head_r = int(trk.patron_head_reves_dismantled)
            ed_rec_r1 = int(trk.repousse_recall_reves_rank1)
            ed_pat_r1_dis = int(trk.patron_rank1_reves_dismantled)
            ed_wait_r1 = int(trk.sommeil_rank1_waiting_turns)
            ed_g13_dep = int(trk.g13_depot_uses)
            ed_g13_par = int(trk.g13_parcel_uses)
            ed_nid_bug = int(trk.nid_deploy_bug)
            ed_nid_for = int(trk.nid_deploy_foret)
            ed_parade_ins = int(ts.da_parade_avec_insectes)
            ed_ins_for_end = int(ts.ok_insectes_foret_unused_end)
            ed_bugs_end = int(ts.ok_bugs_unused_end)

        sum_trees_cut_act1 += ed_cut_act1
        sum_trees_cut_act2 += ed_cut_act2
        sum_repousse_recall_completed += ed_rec_comp
        sum_repousse_recall_orphans += ed_rec_orph
        sum_repousse_recall_gardiens += ed_rec_g
        sum_repousse_recall_reves += ed_rec_r
        sum_repousse_recall_nids += ed_rec_m
        sum_repousse_recall_reve_collisions += ed_rec_col
        sum_patron_case_a_total += ed_pat_ca
        sum_patron_case_a_ext0 += ed_pat_ca0
        sum_patron_case_a_ext1 += ed_pat_ca1
        sum_patron_case_a_ext2 += ed_pat_ca2
        sum_patron_case_b_total += ed_pat_cb
        sum_patron_oiseau_seen += ed_pat_os
        sum_patron_oiseau_kept += ed_pat_ok
        sum_patron_oiseau_returned += ed_pat_or
        sum_patron_dismantled_total += ed_pat_dis
        sum_patron_dismantled_act1 += ed_pat_dis1
        sum_patron_dismantled_act2 += ed_pat_dis2
        sum_patron_dismantled_gardiens += ed_pat_disg
        sum_patron_dismantled_reves += ed_pat_disr
        sum_patron_dismantled_nids += ed_pat_dism
        sum_patron_sommeil_broken += ed_pat_som_brk
        sum_patron_head_reves_dismantled += ed_pat_head_r
        sum_repousse_recall_reves_rank1 += ed_rec_r1
        sum_patron_rank1_reves_dismantled += ed_pat_r1_dis
        sum_sommeil_rank1_waiting_turns += ed_wait_r1
        sum_g13_depot_uses += ed_g13_dep
        sum_g13_parcel_uses += ed_g13_par
        sum_nid_deploy_bug += ed_nid_bug
        sum_nid_deploy_foret += ed_nid_for
        sum_edited_parade_avec_insectes += ed_parade_ins
        sum_edited_insectes_foret_unused_end += ed_ins_for_end
        sum_edited_bugs_unused_end += ed_bugs_end
        for t_idx in range(8):
            recall_comp_by_t[t_idx] += int(ed_rec_comp_t[t_idx])
            recall_orph_by_t[t_idx] += int(ed_rec_orph_t[t_idx])
            patron_case_a_by_t[t_idx] += int(ed_pat_ca_t[t_idx])
            patron_case_b_by_t[t_idx] += int(ed_pat_cb_t[t_idx])
            patron_dismantled_by_t[t_idx] += int(ed_pat_dis_t[t_idx])

        bp_int = round(rt * 10000)
        ratios.append(rt)
        rep_ratios_bp.append(bp_int)
        bp_key = str(bp_int)
        ratio_bp_counts[bp_key] = ratio_bp_counts.get(bp_key, 0) + 1
        sum_arbres += ed_score
        sum_ratio += rt
        sum_sq_ratio += rt * rt
        # Diagnostics comparatifs v6.5 (4 parcelles intérieures, Ratissage, Bleus, Duel, Tapir, Curupira)
        c4_bp_key = str(round(rt_c4 * 10000))
        comm4_bp_counts[c4_bp_key] = comm4_bp_counts.get(c4_bp_key, 0) + 1
        sum_arbres_communs += ed_c4_arbres
        sum_ratio_arbres_communs += rt_c4
        sum_sq_ratio_arbres_communs += rt_c4 * rt_c4
        sum_arbres_end_act1 += int(trk.arbres_end_act1)
        sum_ratio_arbres_end_act1 += float(trk.ratio_arbres_end_act1)
        sum_blue_tokens_end_act1 += int(trk.blue_tokens_end_act1)
        sum_blue_tokens_end_game += ed_blue_end
        if trk.first_ratissage_tour > 0:
            games_with_ratissage += 1
            sum_first_ratissage_tour += int(trk.first_ratissage_tour)
        if trk.void_strikes > 0:
            sum_void_strikes += int(trk.void_strikes)
            games_void_strikes += 1
        sum_strike_count += int(trk.strike_count)
        if trk.abatteuse_zero_tree_strikes > 0:
            sum_abatteuse_zero_tree_strikes += int(trk.abatteuse_zero_tree_strikes)
            games_abatteuse_zero_tree_strikes += 1
        sum_total_machine_activations += int(trk.total_machine_activations)
        sum_depot_activations += int(trk.depot_activations)
        sum_piege_accalmie_placed += int(trk.piege_accalmie_placed)
        sum_duel_blocks_leave += int(trk.duel_blocks_leave)
        if trk.duel_blocks_enter > 0:
            sum_duel_blocks_enter += int(trk.duel_blocks_enter)
            games_duel_blocks_enter += 1
        if trk.bourbier_blocks > 0:
            sum_bourbier_blocks += int(trk.bourbier_blocks)
            games_bourbier_blocks += 1
        if trk.r7_turns_at_rank1 > 0:
            sum_r7_turns_at_rank1 += int(trk.r7_turns_at_rank1)
            games_r7_turns_at_rank1 += 1
        if trk.r7_rank1_reversals > 0:
            sum_r7_rank1_reversals += int(trk.r7_rank1_reversals)
            games_r7_rank1_reversals += 1
        sum_r7_other_reversals += int(trk.r7_other_reversals)
        sum_tours += tf
        if tf == 5:
            cnt_end_t5 += 1
        if ed_score > 0:
            cnt_arbres_pos += 1
        if ed_cause in (CAUSE_TOUR_8, CAUSE_TOUR_7):
            cnt_t8 += 1
        elif ed_cause in (CAUSE_REVE_RANG_1, CAUSE_SOMMEIL_PATRON, CAUSE_SOMMEIL_AND_EVEIL):
            cnt_reve += 1
            sum_sommeil_tours += tf
            sum_sommeil_ratio += rt
            if 1 <= tf <= 8:
                sommeil_by_t[tf] += 1
        elif ed_cause in (CAUSE_REVEIL_GARDIENS, CAUSE_EVEIL_FORET):
            cnt_reveil += 1
            sum_eveil_tours += tf
            sum_eveil_ratio += rt
            if 1 <= tf <= 8:
                eveil_by_t[tf] += 1

        if bm_tracker is not None:
            bm_tracker.observe(
                cfg=cfg,
                res=ed_res,
                bot=bot_name,
                variant_id=str(unit["variant_id"]),
                chassis_id=int(unit["config_id"]),
                cascade_max=int(ts.cascade_sweeps),
                assise_key=assise_key,
                telemetry=trk,
            )
        for slot_act, cnt_act in ts.tile_activations:
            tile_act_acc[slot_act] = tile_act_acc.get(slot_act, 0) + int(cnt_act)
        cnt_reveil_attempts += int(ts.reveil_attempts)
        cnt_reveil_failures += int(ts.reveil_failures)
        cnt_gardien_bets_won += int(ts.gardien_bets_won)
        cnt_gardien_bets_lost += int(ts.gardien_bets_lost)
        cnt_bouclier_lisiere_saves += int(ts.bouclier_lisiere_saves)
        cnt_reves_activated += int(ts.reves_activated)
        cnt_machines_cancelled_by_reve += int(ts.machines_cancelled_by_reve)
        cnt_machines_bypassed_inactive_reve += int(ts.machines_bypassed_inactive_reve)
        sum_power_tokens_end_act1 += int(ts.power_tokens_end_act1)
        cnt_act1_reached += int(ts.act1_reached)
        sum_power_tokens_end_game += ed_pow_end
        cnt_charge_gains += int(ts.charge_gains)
        cnt_charge_gains_act1 += int(ts.charge_gains_act1)
        cnt_charge_gains_act2 += int(ts.charge_gains_act2)
        cnt_furtivite_1_rive_turns += int(ts.furtivite_1_rive_turns)
        sum_mem_debt += ed_mem_debt
        sum_law_mean += float(ts.law_stack_mean)
        max_law_max = max(max_law_max, int(ts.law_stack_max))
        sum_fiddliness += ed_fidd
        sum_physical_ops += ed_phys_ops
        sum_player_decisions += ed_decisions
        sum_cascade_sweeps += int(ts.cascade_sweeps)
        sum_mid_combat += int(ts.mid_combat_interrupts)
        for k in DEFENSE_ATTRIBUTION_FIELDS:
            if k == "da_arbres_repousse_finale":
                def_attr_acc[k] += ed_repousse
            else:
                def_attr_acc[k] += int(getattr(ts, k))
        for k in OCKHAM_COUNT_FIELDS:
            v_ok = int(getattr(ts, k))
            if v_ok > 0:
                ok_sum_acc[f"sum_{k}"] += v_ok
                ok_games_acc[f"games_{k}"] += 1
        for k in DILEMMA_CHOICE_FIELDS:
            v_dl = int(getattr(ts, k))
            if v_dl > 0:
                dil_sum_acc[f"sum_{k}"] += v_dl
        if ts.rs_count or ts.rf_count:
            for k in REVEIL_ANATOMY_FIELDS:
                reveil_anat_acc[k] += int(getattr(ts, k))

    unit_agency_cfg = parse_agency_study_config(unit.get("agency_study"))
    agency_unit_payload: dict[str, Any] | None = None
    if unit_agency_cfg.enabled:
        agency_unit_payload = run_agency_unit_pass(
            peuples=peuples,
            mode=mode,
            reglette_profile=reglette_profile,
            tile_profiles=tile_profiles,
            k_max=k_max if k_max > 0 else 3,
            exp_seed=exp_seed,
            rep_start=rep_start,
            n_games=n_games,
            assise_key=assise_key or str(unit["table_id"]),
            variant_id=str(unit["variant_id"]),
            agency_cfg=unit_agency_cfg,
            profil_piste=profil_piste,
            bonus_draw_mode=bonus_draw_mode,
            repousse_mode=repousse_mode,
            charge_mode=charge_mode,
            patron_enabled=patron_enabled,
            early_end_mode=early_end_mode,
            reve_recall_rank1_only=reve_recall_rank1_only,
            r7_choice_slide_or_alter=r7_choice_slide_or_alter,
            sommeil_closing_policy=sommeil_closing_policy,
            rules_preset=rules_preset,
        )

    unit_coord_cfg = parse_coordination_study_config(unit.get("coordination_study"))
    coord_unit_payload: dict[str, Any] | None = None
    if unit_coord_cfg.enabled:
        coord_unit_payload = run_coordination_unit_pass(
            peuples=peuples,
            mode=mode,
            reglette_profile=reglette_profile,
            tile_profiles=tile_profiles,
            k_max=k_max if k_max > 0 else 3,
            exp_seed=exp_seed,
            rep_start=rep_start,
            n_games=n_games,
            assise_key=assise_key or str(unit["table_id"]),
            assise_id=int(unit.get("config_id", -1)),
            coord_cfg=unit_coord_cfg,
            profil_piste=profil_piste,
            bonus_draw_mode=bonus_draw_mode,
            repousse_mode=repousse_mode,
            charge_mode=charge_mode,
            patron_enabled=patron_enabled,
            early_end_mode=early_end_mode,
            rules_preset=rules_preset,
            continue_after_early_victory=continue_after_early_victory,
            reve_recall_rank1_only=reve_recall_rank1_only,
            r7_choice_slide_or_alter=r7_choice_slide_or_alter,
            sommeil_closing_policy=sommeil_closing_policy,
        )

    unit_ref74_cfg = parse_referentiel_v74_config(unit.get("referentiel_v74"))
    ref74_unit_payload: dict[str, Any] | None = None
    if unit_ref74_cfg.enabled:
        ref74_unit_payload = run_referentiel_v74_unit_pass(
            peuples=peuples,
            mode=mode,
            reglette_profile=reglette_profile,
            tile_profiles=tile_profiles,
            exp_seed=exp_seed,
            rep_start=rep_start,
            n_games=n_games,
            assise_key=assise_key or str(unit["table_id"]),
            ref_cfg=unit_ref74_cfg,
            profil_piste=profil_piste,
            bonus_draw_mode=bonus_draw_mode,
            repousse_mode=repousse_mode,
            charge_mode=charge_mode,
            patron_enabled=patron_enabled,
            early_end_mode=early_end_mode,
            rules_preset=rules_preset,
            reve_recall_rank1_only=reve_recall_rank1_only,
            r7_choice_slide_or_alter=r7_choice_slide_or_alter,
            sommeil_closing_policy=sommeil_closing_policy,
        )

    unit_ref80_cfg = parse_referentiel_v80_config(unit.get("referentiel_v80"))
    ref80_unit_payload: dict[str, Any] | None = None
    if unit_ref80_cfg.enabled:
        v8_unit_ov: dict[str, Any] = {"max_revision_passes": k_max if k_max > 0 else 4}
        for _vk in (
            "probe_duel_entry_only",
            "probe_croc_2def",
            "probe_no_ralliement",
            "v81_min_early_victory_turn",
            "v81_reve_entry_cols_4_6",
            "v81_nid_joker_min_threshold_3",
            "v81_machines_start_p1_p2",
            "v81_machines_start_p3_p4",
            "v81_abatteuse_soft_stump_first",
            "v81_croc_neighbors_only",
            "v81_alterations_cap",
            "v81_essaim_cap",
            "v81_vigie_opens_frontiers",
            "v81_ordinary_drift_jumps_reves",
            "v81_auto_inhale_col1",
            "v90_piste_3_tactiques",
            "v90_reptiles_3_pieges",
            "v90_disable_sabotage_sac",
            "v90_patron_no_coupe_rase",
        ):
            if _vk in unit:
                v8_unit_ov[_vk] = unit[_vk]
        ref80_unit_payload = run_referentiel_v80_unit_pass(
            peuples=peuples,
            mode=mode,
            tile_profiles=tile_profiles if mode >= 3 else (),
            exp_seed=exp_seed,
            rep_start=rep_start,
            n_games=n_games,
            assise_key=assise_key or str(unit["table_id"]),
            ref_cfg=unit_ref80_cfg,
            profil_piste=profil_piste,
            rules_preset=rules_preset if rules_preset in RULES_PRESETS else RULES_PRESET_V9_0,
            v8_overrides=v8_unit_ov,
        )

    unit_simp_cfg = parse_simplicity_audit_config(unit.get("simplicity_audit"))
    simp_unit_payload: dict[str, Any] | None = None
    if unit_simp_cfg.enabled:
        simp_unit_payload = run_simplicity_audit_unit_pass(
            mode=mode,
            peuples=peuples,
            exp_seed=exp_seed,
            rep_start=rep_start,
            n_games=n_games,
            tile_profiles=tile_profiles if mode >= 3 else (),
            assise_key=assise_key or str(unit["table_id"]),
            simp_cfg=unit_simp_cfg,
            profil_piste=profil_piste,
            rules_preset=rules_preset if rules_preset in RULES_PRESETS else RULES_PRESET_V9_0,
        )

    unit_diff_cfg = parse_difficulty_audit_config(unit.get("difficulty_audit"))
    diff_unit_payload: dict[str, Any] | None = None
    if unit_diff_cfg.enabled:
        diff_unit_payload = run_difficulty_audit_unit_pass(
            mode=mode,
            peuples=peuples,
            exp_seed=exp_seed,
            rep_start=rep_start,
            n_games=n_games,
            tile_profiles=tile_profiles if mode >= 3 else (),
            assise_key=assise_key or str(unit["table_id"]),
            diff_cfg=unit_diff_cfg,
            profil_piste=profil_piste,
            rules_preset=rules_preset if rules_preset in RULES_PRESETS else RULES_PRESET_V9_0,
        )

    ratios.sort()
    p20_idx = min(len(ratios) - 1, max(0, int(0.2 * (len(ratios) - 1))))
    cvar20 = cvar_exact_values(ratios, alpha=0.20)
    p_max_eff = len(PROFIL_PISTE_SPECS[profil_piste])
    wall_sec = time.perf_counter() - t0

    out_row: dict[str, Any] = {
        "campaign": str(unit["campaign"]),
        "config_id": int(unit["config_id"]),
        "n_players": n_pl,
        "n_machines_initial": 2 * n_pl,
        "profil_piste": profil_piste,
        "reglette_profile": reglette_profile,
        "bonus_draw_mode": bonus_draw_mode,
        "repousse_mode": repousse_mode,
        "charge_mode": charge_mode,
        "patron_enabled": int(patron_enabled),
        "early_end_mode": early_end_mode,
        "rules_preset": rules_preset,
        "continue_after_early_victory": int(continue_after_early_victory),
        "reve_recall_rank1_only": int(reve_recall_rank1_only),
        "r7_choice_slide_or_alter": int(r7_choice_slide_or_alter),
        "sommeil_closing_policy": sommeil_closing_policy,
        "p_max": p_max_eff,
        "variant_idx": int(unit["variant_idx"]),
        "variant_id": str(unit["variant_id"]),
        "study_role": str(unit.get("study_role", "baseline")),
        "study_group_id": str(unit.get("study_group_id", "")),
        "active_slots_count": int(unit.get("active_slots_count", 30 if mode >= 3 else 0)),
        "compared_slots_json": json.dumps(unit["compared_slots"], sort_keys=True, ensure_ascii=False),
        "ratio_bp_counts_json": json.dumps(ratio_bp_counts, sort_keys=True),
        "comm4_bp_counts_json": json.dumps(comm4_bp_counts, sort_keys=True),
        "rep_ratios_bp_json": json.dumps(rep_ratios_bp, separators=(",", ":")),
        "tile_activations_json": json.dumps(tile_act_acc, sort_keys=True, separators=(",", ":")),
        "table_id": str(unit["table_id"]),
        "assise_key": assise_key,
        "composition_key": composition_key,
        "peuples": "-".join(peuples),
        "n_animaux_sauvages": n_animaux,
        "has_insectes": has_insectes,
        "n_peuples_oniriques": n_oniriques,
        "bot": bot_name,
        "k_max": k_max,
        "mode": mode,
        "exp_seed": exp_seed,
        "rep_start": rep_start,
        "n_games": n_games,
        "sum_arbres": sum_arbres,
        "sum_ratio_arbres": round(sum_ratio, 6),
        "sum_sq_ratio_arbres": round(sum_sq_ratio, 6),
        "sum_arbres_end_act1": sum_arbres_end_act1,
        "sum_ratio_arbres_end_act1": round(sum_ratio_arbres_end_act1, 6),
        "sum_arbres_communs": sum_arbres_communs,
        "sum_ratio_arbres_communs": round(sum_ratio_arbres_communs, 6),
        "sum_sq_ratio_arbres_communs": round(sum_sq_ratio_arbres_communs, 6),
        "sum_blue_tokens_end_act1": sum_blue_tokens_end_act1,
        "sum_blue_tokens_end_game": sum_blue_tokens_end_game,
        "sum_trees_cut_act1": sum_trees_cut_act1,
        "sum_trees_cut_act2": sum_trees_cut_act2,
        "sum_repousse_recall_completed": sum_repousse_recall_completed,
        "sum_repousse_recall_orphans": sum_repousse_recall_orphans,
        "sum_repousse_recall_gardiens": sum_repousse_recall_gardiens,
        "sum_repousse_recall_reves": sum_repousse_recall_reves,
        "sum_repousse_recall_nids": sum_repousse_recall_nids,
        "sum_repousse_recall_reve_collisions": sum_repousse_recall_reve_collisions,
        "repousse_recall_completed_by_turn_json": json.dumps(recall_comp_by_t, separators=(",", ":")),
        "repousse_recall_orphans_by_turn_json": json.dumps(recall_orph_by_t, separators=(",", ":")),
        "sum_patron_case_a_total": sum_patron_case_a_total,
        "sum_patron_case_a_ext0": sum_patron_case_a_ext0,
        "sum_patron_case_a_ext1": sum_patron_case_a_ext1,
        "sum_patron_case_a_ext2": sum_patron_case_a_ext2,
        "patron_case_a_by_turn_json": json.dumps(patron_case_a_by_t, separators=(",", ":")),
        "sum_patron_case_b_total": sum_patron_case_b_total,
        "patron_case_b_by_turn_json": json.dumps(patron_case_b_by_t, separators=(",", ":")),
        "sum_patron_oiseau_seen": sum_patron_oiseau_seen,
        "sum_patron_oiseau_kept": sum_patron_oiseau_kept,
        "sum_patron_oiseau_returned": sum_patron_oiseau_returned,
        "sum_patron_dismantled_total": sum_patron_dismantled_total,
        "sum_patron_dismantled_act1": sum_patron_dismantled_act1,
        "sum_patron_dismantled_act2": sum_patron_dismantled_act2,
        "sum_patron_dismantled_gardiens": sum_patron_dismantled_gardiens,
        "sum_patron_dismantled_reves": sum_patron_dismantled_reves,
        "sum_patron_dismantled_nids": sum_patron_dismantled_nids,
        "patron_dismantled_by_turn_json": json.dumps(patron_dismantled_by_t, separators=(",", ":")),
        "sum_patron_sommeil_broken": sum_patron_sommeil_broken,
        "sum_patron_head_reves_dismantled": sum_patron_head_reves_dismantled,
        "sum_repousse_recall_reves_rank1": sum_repousse_recall_reves_rank1,
        "sum_patron_rank1_reves_dismantled": sum_patron_rank1_reves_dismantled,
        "sum_sommeil_rank1_waiting_turns": sum_sommeil_rank1_waiting_turns,
        "sum_g13_depot_uses": sum_g13_depot_uses,
        "sum_g13_parcel_uses": sum_g13_parcel_uses,
        "sum_nid_deploy_bug": sum_nid_deploy_bug,
        "sum_nid_deploy_foret": sum_nid_deploy_foret,
        "sum_edited_parade_avec_insectes": sum_edited_parade_avec_insectes,
        "sum_edited_insectes_foret_unused_end": sum_edited_insectes_foret_unused_end,
        "sum_edited_bugs_unused_end": sum_edited_bugs_unused_end,
        "games_with_ratissage": games_with_ratissage,
        "sum_first_ratissage_tour": sum_first_ratissage_tour,
        "sum_void_strikes": sum_void_strikes,
        "games_void_strikes": games_void_strikes,
        "sum_strike_count": sum_strike_count,
        "sum_abatteuse_zero_tree_strikes": sum_abatteuse_zero_tree_strikes,
        "games_abatteuse_zero_tree_strikes": games_abatteuse_zero_tree_strikes,
        "sum_total_machine_activations": sum_total_machine_activations,
        "sum_depot_activations": sum_depot_activations,
        "sum_piege_accalmie_placed": sum_piege_accalmie_placed,
        "sum_duel_blocks_leave": sum_duel_blocks_leave,
        "sum_duel_blocks_enter": sum_duel_blocks_enter,
        "games_duel_blocks_enter": games_duel_blocks_enter,
        "sum_bourbier_blocks": sum_bourbier_blocks,
        "games_bourbier_blocks": games_bourbier_blocks,
        "sum_r7_turns_at_rank1": sum_r7_turns_at_rank1,
        "games_r7_turns_at_rank1": games_r7_turns_at_rank1,
        "sum_r7_rank1_reversals": sum_r7_rank1_reversals,
        "games_r7_rank1_reversals": games_r7_rank1_reversals,
        "sum_r7_other_reversals": sum_r7_other_reversals,
        "min_ratio_arbres": round(ratios[0], 6),
        "max_ratio_arbres": round(ratios[-1], 6),
        "p10_ratio": round(_quantile_sorted(ratios, 0.10), 6),
        "p20_ratio": round(ratios[p20_idx], 6),
        "p50_ratio": round(_quantile_sorted(ratios, 0.50), 6),
        "p90_ratio": round(_quantile_sorted(ratios, 0.90), 6),
        "cvar20_ratio": round(cvar20, 6),
        "count_arbres_pos": cnt_arbres_pos,
        "sum_tours": sum_tours,
        "count_tour_8": cnt_t8,
        "count_reve_rang_1": cnt_reve,
        "count_reveil_gardiens": cnt_reveil,
        "count_end_t5": cnt_end_t5,
        "sum_sommeil_tours": sum_sommeil_tours,
        "sum_sommeil_ratio_arbres": round(sum_sommeil_ratio, 6),
        "sommeil_t1": sommeil_by_t[1],
        "sommeil_t2": sommeil_by_t[2],
        "sommeil_t3": sommeil_by_t[3],
        "sommeil_t4": sommeil_by_t[4],
        "sommeil_t5": sommeil_by_t[5],
        "sommeil_t6": sommeil_by_t[6],
        "sommeil_t7": sommeil_by_t[7],
        "sum_eveil_tours": sum_eveil_tours,
        "sum_eveil_ratio_arbres": round(sum_eveil_ratio, 6),
        "eveil_t1": eveil_by_t[1],
        "eveil_t2": eveil_by_t[2],
        "eveil_t3": eveil_by_t[3],
        "eveil_t4": eveil_by_t[4],
        "eveil_t5": eveil_by_t[5],
        "eveil_t6": eveil_by_t[6],
        "eveil_t7": eveil_by_t[7],
        "count_reveil_attempts": cnt_reveil_attempts,
        "count_reveil_failures": cnt_reveil_failures,
        "count_gardien_bets_won": cnt_gardien_bets_won,
        "count_gardien_bets_lost": cnt_gardien_bets_lost,
        "count_bouclier_lisiere_saves": cnt_bouclier_lisiere_saves,
        "count_reves_activated": cnt_reves_activated,
        "count_machines_cancelled_by_reve": cnt_machines_cancelled_by_reve,
        "count_machines_bypassed_inactive_reve": cnt_machines_bypassed_inactive_reve,
        "sum_power_tokens_end_act1": sum_power_tokens_end_act1,
        "count_act1_reached": cnt_act1_reached,
        "sum_power_tokens_end_game": sum_power_tokens_end_game,
        "count_charge_gains": cnt_charge_gains,
        "count_charge_gains_act1": cnt_charge_gains_act1,
        "count_charge_gains_act2": cnt_charge_gains_act2,
        "count_furtivite_1_rive_turns": cnt_furtivite_1_rive_turns,
        "sum_mem_debt": sum_mem_debt,
        "sum_law_mean": round(sum_law_mean, 4),
        "max_law_max": max_law_max,
        "sum_fiddliness": round(sum_fiddliness, 4),
        "sum_physical_ops": sum_physical_ops,
        "sum_player_decisions": sum_player_decisions,
        "sum_cascade_sweeps": sum_cascade_sweeps,
        "sum_mid_combat": sum_mid_combat,
        "cell_wall_sec": round(wall_sec, 4),
    }
    if continue_after_early_victory:
        t8h_ratios.sort()
        t8h_cvar20 = cvar_exact_values(t8h_ratios, alpha=0.20)
        out_row.update(
            {
                "dual_horizon_enabled": 1,
                "count_continued_games": cnt_continued_games,
                "sum_t8h_arbres": sum_t8h_arbres,
                "sum_t8h_ratio_arbres": round(sum_t8h_ratio, 6),
                "sum_sq_t8h_ratio_arbres": round(sum_sq_t8h_ratio, 6),
                "t8h_cvar20_ratio": round(t8h_cvar20, 6),
                "count_t8h_arbres_pos": cnt_t8h_arbres_pos,
                "t8h_ratio_bp_counts_json": json.dumps(t8h_ratio_bp_counts, sort_keys=True),
                "t8h_comm4_bp_counts_json": json.dumps(t8h_comm4_bp_counts, sort_keys=True),
                "t8h_rep_ratios_bp_json": json.dumps(t8h_rep_ratios_bp, separators=(",", ":")),
                "sum_t8h_arbres_communs": sum_t8h_arbres_communs,
                "sum_t8h_ratio_arbres_communs": round(sum_t8h_ratio_arbres_communs, 6),
                "sum_t8h_tours": sum_t8h_tours,
                "sum_t8h_physical_ops": sum_t8h_physical_ops,
                "sum_t8h_player_decisions": sum_t8h_player_decisions,
                "sum_t8h_fiddliness": round(sum_t8h_fiddliness, 4),
                "sum_t8h_repousse_arbres": sum_t8h_repousse_arbres,
                "sum_t8h_power_tokens_end_game": sum_t8h_power_tokens_end_game,
                "sum_t8h_blue_tokens_end_game": sum_t8h_blue_tokens_end_game,
                "sum_t8h_trees_cut_act2": sum_t8h_trees_cut_act2,
                "sum_t8h_repousse_recall_completed": sum_t8h_repousse_recall_completed,
                "sum_t8h_repousse_recall_orphans": sum_t8h_repousse_recall_orphans,
                "t8h_repousse_recall_completed_by_turn_json": json.dumps(
                    t8h_recall_comp_by_t, separators=(",", ":")
                ),
                "t8h_repousse_recall_orphans_by_turn_json": json.dumps(
                    t8h_recall_orph_by_t, separators=(",", ":")
                ),
                "sum_t8h_continued_edited_ratio": round(sum_t8h_continued_edited_ratio, 6),
                "sum_t8h_continued_turn8_ratio": round(sum_t8h_continued_turn8_ratio, 6),
                "sum_t8h_patron_case_a_total": sum_t8h_patron_case_a_total,
                "sum_t8h_patron_case_b_total": sum_t8h_patron_case_b_total,
                "sum_t8h_patron_dismantled_total": sum_t8h_patron_dismantled_total,
                "sum_t8h_patron_dismantled_act2": sum_t8h_patron_dismantled_act2,
                "sum_t8h_patron_dismantled_gardiens": sum_t8h_patron_dismantled_gardiens,
                "sum_t8h_patron_dismantled_reves": sum_t8h_patron_dismantled_reves,
                "sum_t8h_patron_dismantled_nids": sum_t8h_patron_dismantled_nids,
                "t8h_patron_dismantled_by_turn_json": json.dumps(
                    t8h_patron_dismantled_by_t, separators=(",", ":")
                ),
                "sum_t8h_patron_sommeil_broken": sum_t8h_patron_sommeil_broken,
                "sum_t8h_patron_head_reves_dismantled": sum_t8h_patron_head_reves_dismantled,
                "sum_t8h_repousse_recall_reves_rank1": sum_t8h_repousse_recall_reves_rank1,
                "sum_t8h_patron_rank1_reves_dismantled": sum_t8h_patron_rank1_reves_dismantled,
                "sum_t8h_g13_depot_uses": sum_t8h_g13_depot_uses,
                "sum_t8h_g13_parcel_uses": sum_t8h_g13_parcel_uses,
                "sum_t8h_nid_deploy_bug": sum_t8h_nid_deploy_bug,
                "sum_t8h_nid_deploy_foret": sum_t8h_nid_deploy_foret,
                "exploit_minus_t8_hist_json": json.dumps(
                    exploit_minus_t8_hist, sort_keys=True, separators=(",", ":")
                ),
                "sommeil_exploit_minus_t8_hist_json": json.dumps(
                    sommeil_exploit_minus_t8_hist, sort_keys=True, separators=(",", ":")
                ),
                "eveil_exploit_minus_t8_hist_json": json.dumps(
                    eveil_exploit_minus_t8_hist, sort_keys=True, separators=(",", ":")
                ),
                "exploit_minus_t8_by_turn_hist_json": json.dumps(
                    exploit_minus_t8_by_turn_hist, sort_keys=True, separators=(",", ":")
                ),
                "sum_sommeil_continued_ed_arbres": sum_sommeil_continued_ed_arbres,
                "sum_sommeil_continued_t8_arbres": sum_sommeil_continued_t8_arbres,
                "sum_eveil_continued_ed_arbres": sum_eveil_continued_ed_arbres,
                "sum_eveil_continued_t8_arbres": sum_eveil_continued_t8_arbres,
                "post_sommeil_games": post_sommeil_games,
                "post_sommeil_turns_obs": post_sommeil_turns_obs,
                "post_sommeil_turns_held": post_sommeil_turns_held,
                "post_sommeil_held_t_plus_1": post_sommeil_held_t_plus_1,
                "post_sommeil_unbroken_to_t8": post_sommeil_unbroken_to_t8,
                "post_sommeil_broke_once": post_sommeil_broke_once,
                "post_sommeil_reappeared": post_sommeil_reappeared,
                "post_eveil_games": post_eveil_games,
                "post_eveil_turns_obs": post_eveil_turns_obs,
                "post_eveil_turns_held": post_eveil_turns_held,
                "post_eveil_held_t_plus_1": post_eveil_held_t_plus_1,
                "post_eveil_unbroken_to_t8": post_eveil_unbroken_to_t8,
                "post_eveil_broke_once": post_eveil_broke_once,
                "post_eveil_reappeared": post_eveil_reappeared,
                "post_any_window_broke_once": post_any_window_broke_once,
                "post_any_window_reappeared": post_any_window_reappeared,
            }
        )
    if agency_unit_payload is not None:
        out_row["agency_study_json"] = json.dumps(
            agency_unit_payload, sort_keys=True, separators=(",", ":"), ensure_ascii=False
        )
    if coord_unit_payload is not None:
        out_row["coordination_study_json"] = json.dumps(
            coord_unit_payload, sort_keys=True, separators=(",", ":"), ensure_ascii=False
        )
    if ref74_unit_payload is not None:
        out_row["referentiel_v74_json"] = json.dumps(
            ref74_unit_payload, sort_keys=True, separators=(",", ":"), ensure_ascii=False
        )
    if ref80_unit_payload is not None:
        out_row["referentiel_v80_json"] = json.dumps(
            ref80_unit_payload, sort_keys=True, separators=(",", ":"), ensure_ascii=False
        )
    if simp_unit_payload is not None:
        out_row["simplicity_audit_json"] = json.dumps(
            simp_unit_payload, sort_keys=True, separators=(",", ":"), ensure_ascii=False
        )
    if diff_unit_payload is not None:
        out_row["difficulty_audit_json"] = json.dumps(
            diff_unit_payload, sort_keys=True, separators=(",", ":"), ensure_ascii=False
        )
    if v64_ockham is not None:
        out_row["v64_dilemmas_json"] = json.dumps(
            v64_ockham.to_compact_dict(), sort_keys=True, separators=(",", ":"), ensure_ascii=False
        )
    if bm_tracker is not None:
        out_row["remarkable_bookmarks_json"] = json.dumps(
            bm_tracker.to_json_list(), separators=(",", ":"), ensure_ascii=False
        )
    if is_micro_forks:
        out_row.update(
            {
                "fork_anchors": fork_anchors,
                "fork_anchors_missed": fork_anchors_missed,
                "fork_diverged": fork_diverged,
                "sum_delta_v_neg": round(sum_delta_v_neg, 6),
                "sum_sq_delta_v_neg": round(sum_sq_delta_v_neg, 6),
                "sum_c_prive": round(sum_c_prive, 6),
                "sum_sq_c_prive": round(sum_sq_c_prive, 6),
                "sum_g_naive": round(sum_g_naive, 6),
                "sum_g_unbiased": round(sum_g_unbiased, 6),
                "sum_rho_delta": round(sum_rho_delta, 6),
                "fork_2_1_anchors": fork_2_1_anchors,
                "sum_delta_v_2_1_b2_vs_b0": round(sum_delta_v_2_1_b2_vs_b0, 6),
                "sum_sq_delta_v_2_1_b2_vs_b0": round(sum_sq_delta_v_2_1_b2_vs_b0, 6),
                "fork_2_1_reve_anchors": fork_2_1_reve_anchors,
                "sum_delta_v_2_1_reve": round(sum_delta_v_2_1_reve, 6),
                "sum_sq_delta_v_2_1_reve": round(sum_sq_delta_v_2_1_reve, 6),
                "fork_furt_rp_anchors": fork_furt_rp_anchors,
                "sum_delta_v_furt_rp": round(sum_delta_v_furt_rp, 6),
                "sum_sq_delta_v_furt_rp": round(sum_sq_delta_v_furt_rp, 6),
                "fork_furt_rs_anchors": fork_furt_rs_anchors,
                "sum_delta_v_furt_rs": round(sum_delta_v_furt_rs, 6),
                "sum_sq_delta_v_furt_rs": round(sum_sq_delta_v_furt_rs, 6),
                "fork_furt_sent_anchors": fork_furt_sent_anchors,
                "sum_delta_v_furt_sent": round(sum_delta_v_furt_sent, 6),
                "sum_sq_delta_v_furt_sent": round(sum_sq_delta_v_furt_sent, 6),
                "fork_4_1_piege_anchors": fork_4_1_piege_anchors,
                "sum_delta_v_4_1_piege": round(sum_delta_v_4_1_piege, 6),
                "sum_sq_delta_v_4_1_piege": round(sum_sq_delta_v_4_1_piege, 6),
                "fork_6_1_enrac_anchors": fork_6_1_enrac_anchors,
                "sum_delta_v_6_1_enrac": round(sum_delta_v_6_1_enrac, 6),
                "sum_sq_delta_v_6_1_enrac": round(sum_sq_delta_v_6_1_enrac, 6),
                "fork_eveil_anchors": fork_eveil_anchors,
                "sum_delta_v_eveil_vs_survival": round(sum_delta_v_eveil_vs_survival, 6),
                "sum_sq_delta_v_eveil_vs_survival": round(sum_sq_delta_v_eveil_vs_survival, 6),
                "fork_2_2_gpari_anchors": fork_2_2_gpari_anchors,
                "sum_delta_v_2_2_gpari": round(sum_delta_v_2_2_gpari, 6),
                "sum_sq_delta_v_2_2_gpari": round(sum_sq_delta_v_2_2_gpari, 6),
                "fork_2_1_chaman_anchors": fork_2_1_chaman_anchors,
                "sum_delta_v_2_1_chaman_chosen": round(sum_delta_v_2_1_chaman_chosen, 6),
                "sum_sq_delta_v_2_1_chaman_chosen": round(sum_sq_delta_v_2_1_chaman_chosen, 6),
                "sum_delta_v_2_1_chaman_tmc": round(sum_delta_v_2_1_chaman_tmc, 6),
                "sum_sq_delta_v_2_1_chaman_tmc": round(sum_sq_delta_v_2_1_chaman_tmc, 6),
                "fork_alteration_anchors": fork_alteration_anchors,
                "sum_delta_v_alteration": round(sum_delta_v_alteration, 6),
                "sum_sq_delta_v_alteration": round(sum_sq_delta_v_alteration, 6),
                "fork_3_1_gicon_anchors": fork_3_1_gicon_anchors,
                "sum_delta_v_3_1_gicon": round(sum_delta_v_3_1_gicon, 6),
                "sum_sq_delta_v_3_1_gicon": round(sum_sq_delta_v_3_1_gicon, 6),
                # Extensions v6.5
                "fork_v65_derriere_anchors": fork_v65_derriere_anchors,
                "sum_delta_v_v65_derriere_pmc": round(sum_delta_v_v65_derriere_pmc, 6),
                "sum_sq_delta_v_v65_derriere_pmc": round(sum_sq_delta_v_v65_derriere_pmc, 6),
                "sum_delta_v_v65_derriere_ch": round(sum_delta_v_v65_derriere_ch, 6),
                "sum_sq_delta_v_v65_derriere_ch": round(sum_sq_delta_v_v65_derriere_ch, 6),
                "fork_v65_sabotage_anchors": fork_v65_sabotage_anchors,
                "sum_delta_v_v65_sabotage_ch": round(sum_delta_v_v65_sabotage_ch, 6),
                "sum_sq_delta_v_v65_sabotage_ch": round(sum_sq_delta_v_v65_sabotage_ch, 6),
                "sum_delta_v_v65_sabotage_rmr": round(sum_delta_v_v65_sabotage_rmr, 6),
                "sum_sq_delta_v_v65_sabotage_rmr": round(sum_sq_delta_v_v65_sabotage_rmr, 6),
                "fork_v65_oiseau_de_anchors": fork_v65_oiseau_de_anchors,
                "sum_delta_v_v65_oiseau_de": round(sum_delta_v_v65_oiseau_de, 6),
                "sum_sq_delta_v_v65_oiseau_de": round(sum_sq_delta_v_v65_oiseau_de, 6),
                "fork_v65_oiseau_de_min_anchors": fork_v65_oiseau_de_min_anchors,
                "sum_delta_v_v65_oiseau_de_min": round(sum_delta_v_v65_oiseau_de_min, 6),
                "sum_sq_delta_v_v65_oiseau_de_min": round(sum_sq_delta_v_v65_oiseau_de_min, 6),
                "fork_v65_perch_orient_anchors": fork_v65_perch_orient_anchors,
                "sum_delta_v_v65_perch_orient": round(sum_delta_v_v65_perch_orient, 6),
                "sum_sq_delta_v_v65_perch_orient": round(sum_sq_delta_v_v65_perch_orient, 6),
                "fork_v65_perch_none_anchors": fork_v65_perch_none_anchors,
                "sum_delta_v_v65_perch_none": round(sum_delta_v_v65_perch_none, 6),
                "sum_sq_delta_v_v65_perch_none": round(sum_sq_delta_v_v65_perch_none, 6),
                "fork_v65_bug_devant_anchors": fork_v65_bug_devant_anchors,
                "sum_delta_v_v65_bug_devant_dmp": round(sum_delta_v_v65_bug_devant_dmp, 6),
                "sum_sq_delta_v_v65_bug_devant_dmp": round(sum_sq_delta_v_v65_bug_devant_dmp, 6),
                "sum_delta_v_v65_bug_devant_ch": round(sum_delta_v_v65_bug_devant_ch, 6),
                "sum_sq_delta_v_v65_bug_devant_ch": round(sum_sq_delta_v_v65_bug_devant_ch, 6),
                "fork_v65_bug_any_anchors": fork_v65_bug_any_anchors,
                "sum_delta_v_v65_bug_any": round(sum_delta_v_v65_bug_any, 6),
                "sum_sq_delta_v_v65_bug_any": round(sum_sq_delta_v_v65_bug_any, 6),
                "fork_v65_duel_pose_anchors": fork_v65_duel_pose_anchors,
                "sum_delta_v_v65_duel_pose": round(sum_delta_v_v65_duel_pose, 6),
                "sum_sq_delta_v_v65_duel_pose": round(sum_sq_delta_v_v65_duel_pose, 6),
                "fork_v65_duel_tenu_anchors": fork_v65_duel_tenu_anchors,
                "sum_delta_v_v65_duel_tenu": round(sum_delta_v_v65_duel_tenu, 6),
                "sum_sq_delta_v_v65_duel_tenu": round(sum_sq_delta_v_v65_duel_tenu, 6),
                "fork_v65_reve1_anchors": fork_v65_reve1_anchors,
                "sum_delta_v_v65_reve1": round(sum_delta_v_v65_reve1, 6),
                "sum_sq_delta_v_v65_reve1": round(sum_sq_delta_v_v65_reve1, 6),
                "fork_v65_sommeil_marche_anchors": fork_v65_sommeil_marche_anchors,
                "sum_delta_v_v65_sommeil_marche": round(sum_delta_v_v65_sommeil_marche, 6),
                "sum_sq_delta_v_v65_sommeil_marche": round(sum_sq_delta_v_v65_sommeil_marche, 6),
                "sum_delta_som_v65_sommeil_marche": round(sum_delta_som_v65_sommeil_marche, 6),
                "sum_sq_delta_som_v65_sommeil_marche": round(sum_sq_delta_som_v65_sommeil_marche, 6),
            }
        )
    out_row.update(def_attr_acc)
    out_row.update(ok_sum_acc)
    out_row.update(ok_games_acc)
    out_row.update(dil_sum_acc)
    out_row.update(reveil_anat_acc)
    return out_row


def _load_manifest_from_source(source: str) -> dict[str, Any]:
    if source.startswith("gs://"):
        without_scheme = source[5:]
        bucket, _, obj_name = without_scheme.partition("/")
        if not bucket or not obj_name:
            raise ValueError(f"URI GCS invalide : {source}")
        token = _fetch_gcp_access_token()
        raw = _download_gcs_bytes(bucket, obj_name, token)
        return dict(json.loads(raw.decode("utf-8")))
    return dict(json.loads(Path(source).read_text(encoding="utf-8")))


def _unit_checkpoint_key(item: dict[str, Any]) -> tuple[int, str, str, str, int]:
    """Clé déterministe d'identification d'une unité de simulation pour la reprise Spot sans doublon."""
    return (
        int(item["config_id"]),
        str(item["variant_id"]),
        str(item["table_id"]),
        str(item["bot"]),
        int(item["rep_start"]),
    )


def _save_checkpoint_records(
    records: list[dict[str, Any]],
    *,
    local_ckpt_path: Path | None,
    gcs_ckpt_object: str | None,
) -> None:
    if not records:
        return
    raw_jsonl = "".join(json.dumps(r, ensure_ascii=False) + "\n" for r in records).encode("utf-8")
    compressed = gzip.compress(raw_jsonl)
    if local_ckpt_path is not None:
        local_ckpt_path.parent.mkdir(parents=True, exist_ok=True)
        tmp_p = local_ckpt_path.with_suffix(".tmp")
        tmp_p.write_bytes(compressed)
        tmp_p.replace(local_ckpt_path)
    elif gcs_ckpt_object is not None:
        token = _fetch_gcp_access_token()
        _upload_gcs_bytes(BUCKET_NAME, gcs_ckpt_object, compressed, token)


def _load_checkpoint_records(
    *,
    local_ckpt_path: Path | None,
    gcs_ckpt_object: str | None,
) -> list[dict[str, Any]]:
    raw_bytes: bytes | None = None
    if local_ckpt_path is not None:
        if local_ckpt_path.is_file():
            raw_bytes = local_ckpt_path.read_bytes()
    elif gcs_ckpt_object is not None:
        try:
            token = _fetch_gcp_access_token()
            if _gcs_object_exists(BUCKET_NAME, gcs_ckpt_object, token):
                raw_bytes = _download_gcs_bytes(BUCKET_NAME, gcs_ckpt_object, token)
        except (OSError, ValueError, RuntimeError, urllib.error.URLError):
            return []
    if not raw_bytes:
        return []
    out: list[dict[str, Any]] = []
    try:
        text = gzip.decompress(raw_bytes).decode("utf-8")
        for line in text.splitlines():
            s = line.strip()
            if s:
                out.append(dict(json.loads(s)))
    except (OSError, ValueError, TypeError):
        return []
    return out


def _reset_worker_sigterm() -> None:
    """Restaure SIG_DFL sur SIGTERM dans les enfants multiprocessing.Pool pour éviter tout deadlock lors de pool.terminate()."""
    with contextlib.suppress(ValueError, OSError, AttributeError):
        signal.signal(signal.SIGTERM, signal.SIG_DFL)


def run_campaign_manifest(
    *,
    manifest_source: str,
    gcs_prefix: str | None = None,
    task_index: int | None = None,
    task_count: int | None = None,
    workers: int | None = None,
    local_out_dir: str | None = None,
    task_indices: tuple[int, ...] | None = None,
    total_tasks: int | None = None,
    skip_existing_shards: bool = False,
    checkpoint_every: int = 20,
) -> int:
    """Exécute un manifeste JSON `campaigns/<nom>.json` sur Cloud Batch Spot / Cloud Run ou en local.

    Supporte la résilience Spot complète :
    - `--task-indices` + `--total-tasks` : reprise ciblée des shards manquants par vagues,
    - `--skip-existing-shards` : ignore instantanément un shard déjà écrit en GCS/local,
    - `--checkpoint-every` + gestionnaire `SIGTERM` : sauvegarde incrémentale & reprise sans perte.
    """
    phys_idx = (
        task_index
        if task_index is not None
        else int(os.environ.get("CLOUD_RUN_TASK_INDEX", os.environ.get("BATCH_TASK_INDEX", "0")))
    )
    phys_cnt = (
        task_count
        if task_count is not None
        else int(os.environ.get("CLOUD_RUN_TASK_COUNT", os.environ.get("BATCH_TASK_COUNT", "1")))
    )
    if task_indices is not None:
        if not (0 <= phys_idx < len(task_indices)):
            print(
                json.dumps(
                    {
                        "status": "CAMPAIGN_MANIFEST_SHARD_OUT_OF_RANGE",
                        "phys_idx": phys_idx,
                        "n_indices": len(task_indices),
                    },
                    ensure_ascii=False,
                ),
                flush=True,
            )
            return 0
        t_idx = int(task_indices[phys_idx])
        t_cnt = int(total_tasks) if total_tasks is not None else max(phys_cnt, max(task_indices) + 1)
    else:
        t_idx = phys_idx
        t_cnt = int(total_tasks) if total_tasks is not None else phys_cnt

    manifest = _load_manifest_from_source(manifest_source)
    plan = resolve_manifest_plan(manifest)
    campaign_name = str(plan["campaign_name"])
    prefix = gcs_prefix if gcs_prefix else f"campaigns/{campaign_name}"

    shard_filename = f"shard_{t_idx:02d}.jsonl.gz"
    local_shard_path = (Path(local_out_dir) / shard_filename) if local_out_dir is not None else None
    gcs_shard_obj = None if local_out_dir is not None else f"{prefix.rstrip('/')}/{shard_filename}"
    local_ckpt_path = (
        (Path(local_out_dir) / "checkpoints" / f"ckpt_{t_idx:02d}.jsonl.gz")
        if local_out_dir is not None
        else None
    )
    gcs_ckpt_obj = (
        None
        if local_out_dir is not None
        else f"{prefix.rstrip('/')}/checkpoints/ckpt_{t_idx:02d}.jsonl.gz"
    )

    if skip_existing_shards:
        already_done = False
        if local_shard_path is not None:
            already_done = local_shard_path.is_file() and local_shard_path.stat().st_size > 0
        elif gcs_shard_obj is not None:
            token_chk = _fetch_gcp_access_token()
            already_done = _gcs_object_exists(BUCKET_NAME, gcs_shard_obj, token_chk)
        if already_done:
            print(
                json.dumps(
                    {
                        "status": "CAMPAIGN_MANIFEST_SHARD_SKIPPED_EXISTING",
                        "campaign": campaign_name,
                        "task_index": t_idx,
                        "task_count": t_cnt,
                        "shard": shard_filename,
                    },
                    ensure_ascii=False,
                ),
                flush=True,
            )
            return 0

    all_units: list[dict[str, Any]] = list(plan["units"])
    my_units = [u for i, u in enumerate(all_units) if i % t_cnt == t_idx]
    n_procs = workers if workers is not None else max(1, os.cpu_count() or 1)

    # Reprise depuis checkpoint éventuel (préemption Spot précédente)
    records: list[dict[str, Any]] = []
    done_keys: set[tuple[int, str, str, str, int]] = set()
    if checkpoint_every > 0:
        prev_recs = _load_checkpoint_records(
            local_ckpt_path=local_ckpt_path,
            gcs_ckpt_object=gcs_ckpt_obj,
        )
        for pr in prev_recs:
            k_pr = _unit_checkpoint_key(pr)
            if k_pr not in done_keys:
                done_keys.add(k_pr)
                records.append(pr)

    remaining_units = [u for u in my_units if _unit_checkpoint_key(u) not in done_keys]
    if n_procs > 1 and len(remaining_units) > 1:
        # Ordonnancement LPT (Longest-Processing-Time-First) pour lisser la fin de shard
        # sans aucun impact sur la reproductibilité (records est trié déterministiquement ensuite).
        def _lpt_weight(u: dict[str, Any]) -> tuple[int, int]:
            b_u = str(u.get("bot", "B2")).upper()
            b_rank = (
                5
                if (u.get("referentiel_v80") or u.get("simplicity_audit") or u.get("difficulty_audit"))
                else (
                    4
                    if b_u == "B3"
                    else (
                        3
                        if u.get("micro_forks")
                        else (
                            2
                            if (b_u.startswith("B2") or b_u in ("B_COURSE", "B_PREPA"))
                            else (1 if b_u == "B1" else 0)
                        )
                    )
                )
            )
            return (b_rank, int(u.get("n_players", 4)) * int(u.get("n_games", 1)))

        remaining_units.sort(key=_lpt_weight, reverse=True)

    preempted = False
    prev_sigterm = None

    def _on_sigterm(_signum: int, _frame: Any) -> None:
        nonlocal preempted
        preempted = True

    try:
        prev_sigterm = signal.signal(signal.SIGTERM, _on_sigterm)
    except (ValueError, OSError, AttributeError):
        prev_sigterm = None

    t0 = time.perf_counter()
    new_since_ckpt = 0
    try:
        if n_procs > 1 and len(remaining_units) > 1:
            with multiprocessing.Pool(
                processes=min(n_procs, len(remaining_units)),
                initializer=_reset_worker_sigterm,
            ) as pool:
                for rec in pool.imap_unordered(_execute_manifest_unit, remaining_units):
                    records.append(rec)
                    new_since_ckpt += 1
                    if checkpoint_every > 0 and new_since_ckpt >= checkpoint_every:
                        _save_checkpoint_records(
                            records, local_ckpt_path=local_ckpt_path, gcs_ckpt_object=gcs_ckpt_obj
                        )
                        new_since_ckpt = 0
                    if preempted:
                        pool.terminate()
                        break
        else:
            for u in remaining_units:
                if preempted:
                    break
                records.append(_execute_manifest_unit(u))
                new_since_ckpt += 1
                if checkpoint_every > 0 and new_since_ckpt >= checkpoint_every:
                    _save_checkpoint_records(
                        records, local_ckpt_path=local_ckpt_path, gcs_ckpt_object=gcs_ckpt_obj
                    )
                    new_since_ckpt = 0
    finally:
        if prev_sigterm is not None:
            with contextlib.suppress(ValueError, OSError, AttributeError):
                signal.signal(signal.SIGTERM, prev_sigterm)

    if preempted:
        _save_checkpoint_records(
            records, local_ckpt_path=local_ckpt_path, gcs_ckpt_object=gcs_ckpt_obj
        )
        print(
            json.dumps(
                {
                    "status": "CAMPAIGN_MANIFEST_SHARD_PREEMPTED_CHECKPOINTED",
                    "campaign": campaign_name,
                    "task_index": t_idx,
                    "completed_units": len(records),
                    "total_units": len(my_units),
                },
                ensure_ascii=False,
            ),
            flush=True,
        )
        return 143

    # Tri déterministe des enregistrements pour reproductibilité exacte même avec imap_unordered/reprise
    records.sort(key=_unit_checkpoint_key)
    wall_sec = time.perf_counter() - t0
    task_games = sum(int(r["n_games"]) for r in records)
    task_gps = task_games / wall_sec if wall_sec > 0 else 0.0

    for rec in records:
        rec["task_index"] = t_idx
        rec["task_count"] = t_cnt
        rec["task_workers"] = n_procs
        rec["task_games"] = task_games
        rec["task_wall_sec"] = round(wall_sec, 4)
        rec["task_games_per_sec"] = round(task_gps, 2)
        rec["python_impl"] = platform.python_implementation()

    if not records:
        print(
            json.dumps(
                {
                    "status": "CAMPAIGN_MANIFEST_SHARD_EMPTY",
                    "campaign": campaign_name,
                    "task_index": t_idx,
                    "task_count": t_cnt,
                },
                ensure_ascii=False,
            ),
            flush=True,
        )
        return 0

    raw_jsonl = "".join(json.dumps(r, ensure_ascii=False) + "\n" for r in records).encode("utf-8")
    compressed = gzip.compress(raw_jsonl)

    if local_shard_path is not None:
        local_shard_path.parent.mkdir(parents=True, exist_ok=True)
        local_shard_path.write_bytes(compressed)
        if local_ckpt_path is not None and local_ckpt_path.is_file():
            try:
                local_ckpt_path.unlink()
            except OSError:
                pass
        dest_uri = str(local_shard_path)
    else:
        assert gcs_shard_obj is not None
        token = _fetch_gcp_access_token()
        _upload_gcs_bytes(BUCKET_NAME, gcs_shard_obj, compressed, token)
        if t_idx == 0:
            _upload_worker_mobile_latest_html(
                campaign_name,
                records,
                tested_tiles=tuple(plan["tested_tiles"]),
                token=token,
            )
        dest_uri = f"gs://{BUCKET_NAME}/{gcs_shard_obj}"

    print(
        json.dumps(
            {
                "status": "CAMPAIGN_MANIFEST_SHARD_OK",
                "campaign": campaign_name,
                "task_index": t_idx,
                "task_count": t_cnt,
                "workers": n_procs,
                "units": len(my_units),
                "resumed_units": len(done_keys),
                "games": task_games,
                "wall_sec": round(wall_sec, 3),
                "games_per_sec": round(task_gps, 1),
                "dest": dest_uri,
            },
            ensure_ascii=False,
        ),
        flush=True,
    )
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Amazonia Sim Lab PyPy Worker (Socle v6.4 & Études Modulaires)")
    parser.add_argument(
        "--smoke-test",
        action="store_true",
        help="Exécute le smoke-test JIT PyPy -> GCS.",
    )
    parser.add_argument(
        "--campaign-manifest",
        type=str,
        default=None,
        help="Chemin local ou URI gs:// vers un manifeste JSON campaigns/<nom>.json.",
    )
    parser.add_argument(
        "--gcs-prefix",
        type=str,
        default=None,
        help="Préfixe GCS dans gs://amazonia-sim-runs pour écrire les shards.",
    )
    parser.add_argument("--task-index", type=int, default=None)
    parser.add_argument("--task-count", type=int, default=None)
    parser.add_argument(
        "--task-indices",
        type=str,
        default=None,
        help="Liste d'indices de shards logiques séparés par virgules (reprise Spot par vagues).",
    )
    parser.add_argument(
        "--total-tasks",
        type=int,
        default=None,
        help="Nombre total de shards logiques du run (pour --task-indices).",
    )
    parser.add_argument(
        "--skip-existing-shards",
        action="store_true",
        help="Ignore le shard si le fichier final existe déjà.",
    )
    parser.add_argument(
        "--checkpoint-every",
        type=int,
        default=20,
        help="Fréquence (en unités terminées) de sauvegarde du checkpoint Spot (0 = désactivé).",
    )
    parser.add_argument("--workers", type=int, default=None)
    parser.add_argument("--local-out-dir", type=str, default=None)

    args = parser.parse_args(argv)
    if args.smoke_test:
        return run_smoke_test()
    if args.campaign_manifest:
        parsed_indices: tuple[int, ...] | None = None
        if args.task_indices:
            parsed_indices = tuple(
                int(tok.strip()) for tok in str(args.task_indices).split(",") if tok.strip()
            )
        return run_campaign_manifest(
            manifest_source=args.campaign_manifest,
            gcs_prefix=args.gcs_prefix,
            task_index=args.task_index,
            task_count=args.task_count,
            workers=args.workers,
            local_out_dir=args.local_out_dir,
            task_indices=parsed_indices,
            total_tasks=args.total_tasks,
            skip_existing_shards=bool(args.skip_existing_shards),
            checkpoint_every=max(0, int(args.checkpoint_every)),
        )
    parser.print_help()
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
