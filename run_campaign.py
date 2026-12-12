"""Commande unique de bout en bout pour exécuter un manifeste `campaigns/<nom>.json`
sur Cloud Run Jobs / Cloud Batch (`europe-west9`), agréger via DuckDB, publier le bilan
(`data/digests_executifs/`, `data/rapports/`) et pousser sur `origin main`.

Usage :
    uv run python run_campaign.py campaigns/<nom>.json
    uv run python run_campaign.py campaigns/<nom>.json --build
    uv run python run_campaign.py campaigns/<nom>.json --no-build
    uv run python run_campaign.py campaigns/<nom>.json --backend batch
"""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import re
import shutil
import subprocess
import sys
import tempfile
import time
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import duckdb

ROOT: Path = Path(__file__).resolve().parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from campaigns.ai_bundle import write_ai_analysis_bundle
from campaigns.digest_builder import write_digest_and_prompt_files
from campaigns.modular_analytics import (
    build_assises_197_summary,
    build_b3_degenerate_audit,
    build_modular_study_block,
    build_ockham_decision_audit_from_rows,
    collect_remarkable_bookmarks_from_rows,
)
from campaigns.modular_studies import CANONICAL_30_TILES
from campaigns.ockham_and_traces import extract_remarkable_traces_jsonl
from campaigns.paravent_coordination import (
    extract_twin_coordination_traces_jsonl,
    render_twin_witness_dossier_markdown,
    summarize_coordination_study_from_db_rows,
)
from campaigns.referentiel_v90 import (
    estimate_referentiel_v90_extra_games_for_unit,
    summarize_referentiel_v90_from_db_rows,
)
from campaigns.reporting import (
    build_executive_digest,
    estimate_campaign_cost_and_duration,
    format_campaign_quote_5_lines,
    generate_balancing_alerts,
    render_campaign_markdown_report,
)
from campaigns.stats_tools import (
    assess_sign_stability,
    circle_dispersion_summary,
    cvar_exact_values,
    cvar_with_bootstrap_ci95,
    estimate_required_pairs,
    holm_bonferroni_adjust,
    paired_diff_cluster_ci95,
    sequential_ci_elimination,
)
from campaigns.strategic_agency import (
    estimate_agency_extra_games_for_unit,
    extract_remarkable_agency_twins_jsonl,
    summarize_agency_study_from_rows,
)
from campaigns.worker_main import (
    _execute_manifest_unit,
    resolve_manifest_plan,
    run_campaign_manifest,
)
from engine.state import MATRICE_PAIRES
from engine.telemetry import DEFENSE_ATTRIBUTION_FIELDS
from scripts_cloud.tool_paths import find_gcloud

REGION: str = "europe-west9"
BUCKET_NAME: str = "amazonia-sim-runs"
IMAGE_URI: str = "europe-west9-docker.pkg.dev/amazonia-sim/sim-workers/worker-pypy:latest"
WORKER_IMAGE_HASH_GCS_URI: str = f"gs://{BUCKET_NAME}/meta/worker_image_hash.txt"
# Sources embarquées dans `Dockerfile.worker` (COPY engine/, bots/, campaigns/, data/spec_bundle_v9_0.json)
# ainsi que `Dockerfile.worker` lui-même (image de base PyPy et ENTRYPOINT).
WORKER_IMAGE_SOURCE_PATHS: tuple[str, ...] = (
    "Dockerfile.worker",
    "engine",
    "bots",
    "campaigns",
    "data/spec_bundle_v9_0.json",
)
_IGNORED_DIR_NAMES: frozenset[str] = frozenset({"__pycache__", ".pytest_cache", ".ruff_cache"})
_IGNORED_FILE_SUFFIXES: frozenset[str] = frozenset({".pyc", ".pyo", ".pyd"})
CLOUD_RUN_JOB_NAME: str = "amazonia-campaign"
BATCH_THRESHOLD_GAMES: int = 50_000
DIGESTS_EXECUTIFS_DIR: Path = ROOT / "data" / "digests_executifs"
RAPPORTS_DIR: Path = ROOT / "data" / "rapports"
TRACES_DIR: Path = ROOT / "data" / "traces"
DATA_DIGESTS_DIR: Path = ROOT / "data" / "digests"
EXPORTS_IA_DIR: Path = ROOT / "exports_ia"
_DEFAULT_RAPPORTS_DIR: Path = RAPPORTS_DIR
_DEFAULT_TRACES_DIR: Path = TRACES_DIR
_DEFAULT_DATA_DIGESTS_DIR: Path = DATA_DIGESTS_DIR
_DEFAULT_EXPORTS_IA_DIR: Path = EXPORTS_IA_DIR


def _resolve_rapports_dir() -> Path:
    return RAPPORTS_DIR if RAPPORTS_DIR != _DEFAULT_RAPPORTS_DIR else ROOT / "data" / "rapports"


def _resolve_traces_dir() -> Path:
    return TRACES_DIR if TRACES_DIR != _DEFAULT_TRACES_DIR else ROOT / "data" / "traces"


def _resolve_data_digests_dir() -> Path | None:
    return DATA_DIGESTS_DIR if DATA_DIGESTS_DIR != _DEFAULT_DATA_DIGESTS_DIR else None


def _resolve_exports_ia_dir() -> Path:
    return EXPORTS_IA_DIR if EXPORTS_IA_DIR != _DEFAULT_EXPORTS_IA_DIR else ROOT / "exports_ia"


def _run(cmd: list[str], *, check: bool = True, capture: bool = False) -> subprocess.CompletedProcess[str]:
    print(f"$ {' '.join(cmd)}", flush=True)
    return subprocess.run(
        cmd,
        cwd=ROOT,
        check=check,
        text=True,
        capture_output=capture,
    )


def compute_worker_image_hash(root: Path = ROOT) -> str:
    """Calcule une empreinte SHA-256 déterministe des sources embarquées dans `Dockerfile.worker`.

    Couvre `Dockerfile.worker`, `engine/`, `bots/`, `campaigns/` (hors manifestes `*.json`
    téléversés à la volée sur GCS) et `data/spec_bundle_v9_0.json`, en ignorant les caches
    Python (`__pycache__`, `*.pyc`, etc.) conformément à `.dockerignore`.
    """
    collected: list[tuple[str, Path]] = []
    for rel_entry in WORKER_IMAGE_SOURCE_PATHS:
        target = root / rel_entry
        if not target.exists():
            raise FileNotFoundError(f"Source requise par Dockerfile.worker introuvable : {target}")
        if target.is_file():
            collected.append((target.relative_to(root).as_posix(), target))
            continue
        is_campaigns_dir = rel_entry == "campaigns"
        for file_path in target.rglob("*"):
            if not file_path.is_file():
                continue
            rel_path = file_path.relative_to(root)
            if any(part in _IGNORED_DIR_NAMES for part in rel_path.parts):
                continue
            if file_path.suffix in _IGNORED_FILE_SUFFIXES or file_path.name == ".DS_Store":
                continue
            if is_campaigns_dir and file_path.suffix == ".json":
                continue
            collected.append((rel_path.as_posix(), file_path))

    collected.sort(key=lambda item: item[0])
    hasher = hashlib.sha256()
    for rel_posix, file_path in collected:
        data = file_path.read_bytes()
        hasher.update(rel_posix.encode("utf-8"))
        hasher.update(b"\0")
        hasher.update(str(len(data)).encode("ascii"))
        hasher.update(b"\0")
        hasher.update(data)
        hasher.update(b"\n")
    return hasher.hexdigest()


def _read_remote_worker_image_hash(
    gcloud: str,
    gcs_uri: str = WORKER_IMAGE_HASH_GCS_URI,
) -> str | None:
    """Lit l'empreinte distante stockée sur GCS (`None` si absente ou illisible)."""
    proc = _run([gcloud, "storage", "cat", gcs_uri], check=False, capture=True)
    if proc.returncode != 0:
        return None
    value = proc.stdout.strip()
    return value or None


def _write_remote_worker_image_hash(
    gcloud: str,
    image_hash: str,
    gcs_uri: str = WORKER_IMAGE_HASH_GCS_URI,
) -> None:
    """Écrit la nouvelle empreinte de l'image worker dans GCS après un build réussi."""
    with tempfile.TemporaryDirectory() as tmp_dir:
        tmp_file = Path(tmp_dir) / "worker_image_hash.txt"
        tmp_file.write_text(f"{image_hash}\n", encoding="utf-8")
        _run([gcloud, "storage", "cp", str(tmp_file), gcs_uri])


def ensure_worker_image_up_to_date(
    gcloud: str,
    *,
    force_build: bool = False,
    no_build: bool = False,
    root: Path = ROOT,
    hash_gcs_uri: str = WORKER_IMAGE_HASH_GCS_URI,
) -> bool:
    """Vérifie si l'image `worker-pypy` doit être reconstruite avant le job Cloud.

    Retourne `True` si Cloud Build a été exécuté, `False` si le build a été sauté.
    """
    if force_build and no_build:
        raise ValueError("Les options --build et --no-build sont mutuellement exclusives.")

    if no_build:
        print("Build image worker sauté : option --no-build active.", flush=True)
        return False

    local_hash = compute_worker_image_hash(root=root)

    if force_build:
        print(
            f"Build image worker déclenché : reconstruction manuelle forcée (--build, empreinte={local_hash[:12]}).",
            flush=True,
        )
        _run([gcloud, "builds", "submit", "--config", "cloudbuild.yaml", "."])
        _write_remote_worker_image_hash(gcloud, local_hash, gcs_uri=hash_gcs_uri)
        return True

    remote_hash = _read_remote_worker_image_hash(gcloud, gcs_uri=hash_gcs_uri)
    if remote_hash == local_hash:
        print(
            f"Build image worker sauté : empreinte locale identique à GCS ({local_hash[:12]}).",
            flush=True,
        )
        return False

    if remote_hash is None:
        print(
            f"Build image worker déclenché : aucune empreinte distante trouvée sur {hash_gcs_uri} "
            f"(empreinte locale={local_hash[:12]}).",
            flush=True,
        )
    else:
        print(
            f"Build image worker déclenché : sources modifiées "
            f"(GCS={remote_hash[:12]} != local={local_hash[:12]}).",
            flush=True,
        )

    _run([gcloud, "builds", "submit", "--config", "cloudbuild.yaml", "."])
    _write_remote_worker_image_hash(gcloud, local_hash, gcs_uri=hash_gcs_uri)
    return True


def _query_dicts(con: duckdb.DuckDBPyConnection, sql: str) -> list[dict[str, Any]]:
    rel = con.sql(sql)
    cols = list(rel.columns)
    return [dict(zip(cols, row, strict=True)) for row in rel.fetchall()]


def _sanitize_gcp_name(raw: str, max_len: int = 40) -> str:
    cleaned = re.sub(r"[^a-z0-9-]+", "-", raw.strip().lower()).strip("-")
    if not cleaned or not cleaned[0].isalpha():
        cleaned = f"c-{cleaned}" if cleaned else "campaign"
    return cleaned[:max_len].rstrip("-")


def _build_run_id(manifest: dict[str, Any]) -> str:
    """Construit un identifiant unique `YYYYMMDDTHHMMSSZ_<sha8>` pour isoler les artefacts GCS/locaux."""
    ts = datetime.now(UTC).strftime("%Y%m%dT%H%M%SZ")
    canon = json.dumps(manifest, sort_keys=True, ensure_ascii=False).encode("utf-8")
    digest8 = hashlib.sha256(canon).hexdigest()[:8]
    return f"{ts}_{digest8}"


def _cvar_bottom_values(values: list[float], alpha: float = 0.20) -> float:
    """Calcule la CVaR continue uniforme sur une liste de ratios."""
    if not values:
        return 0.0
    return round(cvar_exact_values(values, alpha=alpha), 4)


def _quantile_values(values: list[float], q: float) -> float:
    """Calcule un quantile linéaire sur une liste de valeurs numériques."""
    if not values:
        return 0.0
    ordered = sorted(values)
    if len(ordered) == 1:
        return round(ordered[0], 4)
    pos = max(0.0, min(1.0, q)) * (len(ordered) - 1)
    lo = math.floor(pos)
    hi = min(len(ordered) - 1, lo + 1)
    frac = pos - lo
    return round(ordered[lo] * (1.0 - frac) + ordered[hi] * frac, 4)


def _inter_block_ci95(
    block_means: list[float],
    block_weights: list[int] | None = None,
) -> dict[str, Any]:
    """Calcule la moyenne pondérée et la dispersion inter-cercles (explicitement non estimable si 1 cercle)."""
    res = circle_dispersion_summary(block_means, block_weights)
    # Rétro-compatibilité douce des noms de champs std_inter_blocks / se_inter_blocks
    res["std_inter_blocks"] = res["std_inter_circles"]
    res["se_inter_blocks"] = res["se_inter_circles"]
    return res


def _auto_task_count(n_units: int, total_games: int, backend: str) -> int:
    if backend == "local" or n_units <= 1 or total_games <= 32:
        return 1
    if backend == "batch":
        return min(n_units, max(2, min(32, (total_games + 1999) // 2000)))
    return min(n_units, max(1, min(10, (total_games + 499) // 500)))


def _run_cloud_run_job(
    gcloud: str,
    *,
    manifest_gcs_uri: str,
    gcs_prefix: str,
    tasks: int,
    cpu: str,
    memory: str,
    timeout_sec: int,
    image_uri: str = IMAGE_URI,
    checkpoint_every: int = 10,
) -> tuple[str, float]:
    args_value = (
        f"--campaign-manifest={manifest_gcs_uri},"
        f"--gcs-prefix={gcs_prefix},"
        f"--workers={cpu},"
        f"--skip-existing-shards,"
        f"--checkpoint-every={max(0, int(checkpoint_every))}"
    )
    _run(
        [
            gcloud,
            "run",
            "jobs",
            "deploy",
            CLOUD_RUN_JOB_NAME,
            "--image",
            image_uri,
            "--region",
            REGION,
            "--tasks",
            str(tasks),
            "--parallelism",
            str(tasks),
            "--cpu",
            cpu,
            "--memory",
            memory,
            "--max-retries",
            "1",
            "--task-timeout",
            f"{timeout_sec}s",
            f"--args={args_value}",
        ]
    )
    t0 = time.perf_counter()
    _run(
        [
            gcloud,
            "run",
            "jobs",
            "execute",
            CLOUD_RUN_JOB_NAME,
            "--region",
            REGION,
            "--wait",
        ]
    )
    wall_sec = time.perf_counter() - t0
    return CLOUD_RUN_JOB_NAME, wall_sec


def _machine_resources_for_type(machine_type: str) -> tuple[int, int, int]:
    """Retourne `(cpu_milli, memory_mib, default_workers)` pour un type de VM Cloud Batch."""
    mt = machine_type.strip().lower()
    is_highcpu = "highcpu" in mt
    if mt.endswith("-16"):
        return 16000, (12288 if is_highcpu else 16384), 16
    if mt.endswith("-8"):
        return 8000, (6144 if is_highcpu else 8192), 8
    if mt.endswith("-4"):
        return 4000, (3072 if is_highcpu else 4096), 4
    return 4000, 4096, 4


def _build_cloud_batch_spec(
    *,
    manifest_gcs_uri: str,
    gcs_prefix: str,
    tasks: int,
    timeout_sec: int,
    image_uri: str = IMAGE_URI,
    machine_type: str = "c3d-highcpu-4",
    workers: int | None = None,
    max_retry_count: int = 5,
    checkpoint_every: int = 20,
    task_indices: tuple[int, ...] | None = None,
    total_tasks: int | None = None,
    provisioning_model: str = "SPOT",
    max_parallelism: int | None = None,
) -> dict[str, Any]:
    """Construit la spécification JSON Cloud Batch résiliente aux préemptions Spot."""
    cpu_milli, mem_mib, default_w = _machine_resources_for_type(machine_type)
    eff_w = max(1, int(workers) if workers is not None else default_w)
    eff_task_count = len(task_indices) if task_indices is not None else tasks
    eff_parallelism = (
        max(1, min(eff_task_count, int(max_parallelism)))
        if max_parallelism is not None
        else eff_task_count
    )
    commands: list[str] = [
        f"--campaign-manifest={manifest_gcs_uri}",
        f"--gcs-prefix={gcs_prefix}",
        f"--workers={eff_w}",
        "--skip-existing-shards",
        f"--checkpoint-every={max(0, int(checkpoint_every))}",
    ]
    if task_indices is not None:
        commands.append("--task-indices=" + ",".join(str(i) for i in task_indices))
        commands.append(f"--total-tasks={int(total_tasks or tasks)}")

    return {
        "taskGroups": [
            {
                "taskSpec": {
                    "runnables": [
                        {
                            "container": {
                                "imageUri": image_uri,
                                "commands": commands,
                            }
                        }
                    ],
                    "computeResource": {"cpuMilli": cpu_milli, "memoryMib": mem_mib},
                    "maxRetryCount": max(1, int(max_retry_count)),
                    "maxRunDuration": f"{max(600, int(timeout_sec))}s",
                    "lifecyclePolicies": [
                        {
                            "action": "RETRY_TASK",
                            "actionCondition": {"exitCodes": [50001, 143]},
                        }
                    ],
                },
                "taskCount": eff_task_count,
                "parallelism": eff_parallelism,
            }
        ],
        "allocationPolicy": {
            "instances": [
                {
                    "policy": {
                        "machineType": machine_type,
                        "provisioningModel": provisioning_model,
                    }
                }
            ]
        },
        "logsPolicy": {"destination": "CLOUD_LOGGING"},
    }


def _list_gcs_present_shard_indices(gcloud: str, gcs_prefix: str) -> set[int]:
    """Liste les indices des shards `shard_XX.jsonl.gz` déjà écrits sur GCS."""
    glob_uri = f"gs://{BUCKET_NAME}/{gcs_prefix.rstrip('/')}/shard_*.jsonl.gz"
    proc = _run([gcloud, "storage", "ls", glob_uri], check=False, capture=True)
    if proc.returncode != 0:
        return set()
    found: set[int] = set()
    for line in (proc.stdout or "").splitlines():
        m = re.search(r"shard_(\d+)\.jsonl\.gz$", line.strip())
        if m:
            found.add(int(m.group(1)))
    return found


def _run_cloud_batch_job(
    gcloud: str,
    *,
    campaign_name: str,
    manifest_gcs_uri: str,
    gcs_prefix: str,
    tasks: int,
    timeout_sec: int,
    run_dir: Path,
    image_uri: str = IMAGE_URI,
    machine_type: str = "c3d-highcpu-4",
    workers: int | None = None,
    max_retry_count: int = 5,
    checkpoint_every: int = 20,
    task_indices: tuple[int, ...] | None = None,
    total_tasks: int | None = None,
    wave_idx: int = 1,
    provisioning_model: str = "SPOT",
    max_parallelism: int | None = None,
) -> tuple[str, float]:
    ts = datetime.now(UTC).strftime("%Y%m%d%H%M%S")
    wave_suffix = f"-w{wave_idx}" if wave_idx > 1 else ""
    job_name = f"amazonia-{_sanitize_gcp_name(campaign_name, max_len=24)}{wave_suffix}-{ts}"
    batch_spec = _build_cloud_batch_spec(
        manifest_gcs_uri=manifest_gcs_uri,
        gcs_prefix=gcs_prefix,
        tasks=tasks,
        timeout_sec=timeout_sec,
        image_uri=image_uri,
        machine_type=machine_type,
        workers=workers,
        max_retry_count=max_retry_count,
        checkpoint_every=checkpoint_every,
        task_indices=task_indices,
        total_tasks=total_tasks,
        provisioning_model=provisioning_model,
        max_parallelism=max_parallelism,
    )
    spec_path = run_dir / (f"batch_job_wave{wave_idx}.json" if wave_idx > 1 else "batch_job.json")
    spec_path.parent.mkdir(parents=True, exist_ok=True)
    spec_path.write_text(json.dumps(batch_spec, indent=2) + "\n", encoding="utf-8")

    t0 = time.perf_counter()
    _run(
        [
            gcloud,
            "batch",
            "jobs",
            "submit",
            job_name,
            "--location",
            REGION,
            "--config",
            str(spec_path),
        ]
    )

    while True:
        proc = _run(
            [
                gcloud,
                "batch",
                "jobs",
                "describe",
                job_name,
                "--location",
                REGION,
                "--format=value(status.state)",
            ],
            capture=True,
        )
        state = proc.stdout.strip().upper()
        print(f"Cloud Batch [{job_name}] état : {state}", flush=True)
        if state == "SUCCEEDED":
            break
        if state in ("FAILED", "DELETION_IN_PROGRESS"):
            raise RuntimeError(f"Le job Cloud Batch {job_name} a échoué (état={state}).")
        time.sleep(10)

    wall_sec = time.perf_counter() - t0
    return job_name, wall_sec


def _run_cloud_batch_with_spot_recovery(
    gcloud: str,
    *,
    campaign_name: str,
    run_id: str,
    manifest_gcs_uri: str,
    gcs_prefix: str,
    tasks: int,
    timeout_sec: int,
    run_dir: Path,
    image_uri: str = IMAGE_URI,
    machine_type: str = "c3d-highcpu-4",
    workers: int | None = None,
    max_retry_count: int = 5,
    max_spot_waves: int = 4,
    checkpoint_every: int = 20,
    provisioning_model: str = "SPOT",
    max_parallelism: int | None = None,
) -> tuple[str, float]:
    """Orchestre jusqu'à `max_spot_waves` vagues Cloud Batch Spot ne relançant que les shards manquants."""
    state_path = run_dir / "run_state.json"
    run_dir.mkdir(parents=True, exist_ok=True)
    total_wall = 0.0
    last_job_name = f"batch-resume-{run_id}"
    expected = set(range(tasks))
    waves_done = 0

    for wave in range(1, max(1, int(max_spot_waves)) + 1):
        present = _list_gcs_present_shard_indices(gcloud, gcs_prefix)
        missing = tuple(sorted(expected - present))
        state_payload = {
            "campaign_name": campaign_name,
            "run_id": run_id,
            "gcs_prefix": gcs_prefix,
            "tasks": tasks,
            "present_shards": sorted(present),
            "missing_shards": list(missing),
            "waves_executed": waves_done,
            "status": "COMPLETE" if not missing else f"WAVE_{wave}_RUNNING",
            "updated_at_utc": datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ"),
        }
        state_path.write_text(json.dumps(state_payload, indent=2) + "\n", encoding="utf-8")

        if not missing:
            print(
                f"Cloud Batch Spot : {len(present)}/{tasks} shards déjà complets sur GCS (reprise instantanée).",
                flush=True,
            )
            return last_job_name, total_wall

        is_partial = len(missing) < tasks
        print(
            f"Cloud Batch Spot [vague {wave}/{max_spot_waves}] : lancement de {len(missing)}/{tasks} shard(s)"
            + (f" manquants {list(missing)}" if is_partial else ""),
            flush=True,
        )
        waves_done += 1
        try:
            last_job_name, w_sec = _run_cloud_batch_job(
                gcloud,
                campaign_name=campaign_name,
                manifest_gcs_uri=manifest_gcs_uri,
                gcs_prefix=gcs_prefix,
                tasks=tasks,
                timeout_sec=timeout_sec,
                run_dir=run_dir,
                image_uri=image_uri,
                machine_type=machine_type,
                workers=workers,
                max_retry_count=max_retry_count,
                checkpoint_every=checkpoint_every,
                task_indices=missing if is_partial else None,
                total_tasks=tasks,
                wave_idx=wave,
                provisioning_model=provisioning_model,
                max_parallelism=max_parallelism,
            )
            total_wall += w_sec
        except RuntimeError as exc:
            if wave >= max_spot_waves:
                raise
            print(
                f"Préemption/échec Spot détecté sur la vague {wave} ({exc}) — reprise automatique des shards manquants...",
                flush=True,
            )

    present_final = _list_gcs_present_shard_indices(gcloud, gcs_prefix)
    missing_final = sorted(expected - present_final)
    state_path.write_text(
        json.dumps(
            {
                "campaign_name": campaign_name,
                "run_id": run_id,
                "gcs_prefix": gcs_prefix,
                "tasks": tasks,
                "present_shards": sorted(present_final),
                "missing_shards": missing_final,
                "waves_executed": waves_done,
                "status": "COMPLETE" if not missing_final else "INCOMPLETE",
                "updated_at_utc": datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ"),
            },
            indent=2,
        )
        + "\n",
        encoding="utf-8",
    )
    if missing_final:
        raise RuntimeError(
            f"Campagne Cloud Batch Spot incomplète après {max_spot_waves} vagues : "
            f"shards manquants {missing_final}. Relancer avec --resume-run-id {run_id}."
        )
    return last_job_name, total_wall


def _find_uv_bin() -> str:
    """Résout le binaire `uv` local pour lancer PyPy 3.11 sans solliciter de ressource distante."""
    uv_bin = shutil.which("uv")
    if uv_bin:
        return uv_bin
    for cand in (
        Path.home() / ".local" / "bin" / "uv",
        Path.home() / ".cargo" / "bin" / "uv",
    ):
        if cand.is_file():
            return str(cand)
    raise FileNotFoundError(
        "Exécutable `uv` introuvable pour lancer PyPy 3.11 en local (--local-pypy)."
    )


def _run_local_execution(
    *,
    manifest_path: Path,
    shards_dir: Path,
    tasks: int,
    workers: int | None,
    checkpoint_every: int = 20,
    use_pypy: bool = False,
) -> tuple[str, float]:
    """Exécute localement tous les shards du manifeste sans aucun appel GCP (validation locale 0 €)."""
    shards_dir.mkdir(parents=True, exist_ok=True)
    eff_workers = workers if workers is not None else 1
    t0 = time.perf_counter()
    if use_pypy:
        uv_bin = _find_uv_bin()
        for t_idx in range(tasks):
            _run(
                [
                    uv_bin,
                    "run",
                    "--no-project",
                    "--python",
                    "pypy@3.11",
                    "python",
                    "-m",
                    "campaigns.worker_main",
                    "--campaign-manifest",
                    str(manifest_path),
                    "--task-index",
                    str(t_idx),
                    "--task-count",
                    str(tasks),
                    "--workers",
                    str(eff_workers),
                    "--local-out-dir",
                    str(shards_dir),
                    "--skip-existing-shards",
                    "--checkpoint-every",
                    str(checkpoint_every),
                ]
            )
        return "local-pypy311", time.perf_counter() - t0

    for t_idx in range(tasks):
        rc = run_campaign_manifest(
            manifest_source=str(manifest_path),
            task_index=t_idx,
            task_count=tasks,
            workers=eff_workers,
            local_out_dir=str(shards_dir),
            skip_existing_shards=True,
            checkpoint_every=checkpoint_every,
        )
        if rc != 0:
            raise RuntimeError(f"Échec du shard local {t_idx}/{tasks} (code={rc}).")
    return "local-runner", time.perf_counter() - t0


def _build_defense_attribution_block(
    con: duckdb.DuckDBPyConnection,
    cell_cols: set[str],
    total_games: int,
) -> dict[str, Any] | None:
    """Construit la section `defense_attribution` (7 postes + moyennes par partie + ventilation par bot)."""
    if not any(col in cell_cols for col in DEFENSE_ATTRIBUTION_FIELDS):
        return None

    def _sum_sql(col: str) -> str:
        return (
            f"CAST(COALESCE(SUM({col}), 0) AS BIGINT) AS {col}"
            if col in cell_cols
            else f"0 AS {col}"
        )

    select_cols = ",\n            ".join(_sum_sql(c) for c in DEFENSE_ATTRIBUTION_FIELDS)
    g_raw = _query_dicts(con, f"SELECT {select_cols} FROM cells")[0]

    key_map: tuple[tuple[str, str], ...] = (
        ("parade_classique", "da_parade_classique"),
        ("piege", "da_piege"),
        ("parade_avec_insectes", "da_parade_avec_insectes"),
        ("reve_annulation", "da_reve_annulation"),
        ("sabotage_revele", "da_sabotage_revele"),
        ("insecte_bug_deviation", "da_insecte_bug_deviation"),
        ("arbres_repousse_finale", "da_arbres_repousse_finale"),
    )
    denom = max(1, total_games)
    out: dict[str, Any] = {}
    per_game: dict[str, float] = {}
    neutral_keys = (
        "parade_classique",
        "piege",
        "parade_avec_insectes",
        "reve_annulation",
        "sabotage_revele",
        "insecte_bug_deviation",
    )
    total_neutral = 0
    for pub_k, col_k in key_map:
        val = int(g_raw.get(col_k) or 0)
        out[pub_k] = val
        per_game[pub_k] = round(val / denom, 3)
        if pub_k in neutral_keys:
            total_neutral += val
    out["total_neutralisations"] = total_neutral
    out["per_game"] = per_game

    by_bot_raw = _query_dicts(
        con,
        f"""
        SELECT
            bot,
            CAST(SUM(n_games) AS INTEGER) AS n_games,
            {select_cols}
        FROM cells
        GROUP BY bot
        ORDER BY bot
        """,
    )
    if len(by_bot_raw) > 1:
        by_bot_out: list[dict[str, Any]] = []
        for brow in by_bot_raw:
            b_ng = max(1, int(brow["n_games"]))
            b_entry: dict[str, Any] = {"bot": str(brow["bot"]), "n_games": int(brow["n_games"])}
            for pub_k, col_k in key_map:
                b_entry[pub_k] = round(int(brow.get(col_k) or 0) / b_ng, 3)
            by_bot_out.append(b_entry)
        out["by_bot"] = by_bot_out
    return out


def _build_acceptance_block(
    con: duckdb.DuckDBPyConnection,
    cell_cols: set[str],
    game_cvar20_by_vbn: dict[tuple[str, str, int], float] | None = None,
) -> dict[str, Any] | None:
    """Construit la couverture intégrale des Blocs 1 & 2 du Référentiel d'acceptation v6.x."""
    needed = {"has_insectes", "n_peuples_oniriques", "n_animaux_sauvages"}
    if not needed.issubset(cell_cols):
        return None

    cell_rows = _query_dicts(
        con,
        """
        SELECT
            variant_id,
            bot,
            n_players,
            n_animaux_sauvages,
            has_insectes,
            n_peuples_oniriques,
            n_games,
            sum_ratio_arbres * 1.0 / n_games AS table_mean_ratio
        FROM cells
        WHERE n_games > 0
        """,
    )
    if not cell_rows:
        return None

    # 1. Monotonie de la hiérarchie cognitive B0 < B1 < B2 (<= B3) par variante et par N
    bot_var_rows = _query_dicts(
        con,
        """
        SELECT
            variant_id,
            bot,
            CAST(SUM(n_games) AS INTEGER) AS n_games,
            ROUND(SUM(sum_ratio_arbres) / SUM(n_games), 4) AS mean_ratio_arbres,
            ROUND(SUM(cvar20_ratio * n_games) / SUM(n_games), 4) AS cvar20_ratio,
            ROUND(SUM(sum_mem_debt) * 1.0 / SUM(n_games), 4) AS mean_mem_debt,
            ROUND(SUM(sum_fiddliness) / SUM(n_games), 3) AS mean_fiddliness_ops
        FROM cells
        GROUP BY variant_id, bot
        ORDER BY variant_id, bot
        """,
    )
    bot_var_n_rows = _query_dicts(
        con,
        """
        SELECT
            variant_id,
            n_players,
            bot,
            ROUND(SUM(sum_ratio_arbres) / SUM(n_games), 4) AS mean_ratio_arbres
        FROM cells
        GROUP BY variant_id, n_players, bot
        ORDER BY variant_id, n_players, bot
        """,
    )
    bv_map: dict[str, dict[str, dict[str, Any]]] = {}
    for r in bot_var_rows:
        bv_map.setdefault(str(r["variant_id"]), {})[str(r["bot"])] = r
    bvn_map: dict[tuple[str, int], dict[str, float]] = {}
    for r in bot_var_n_rows:
        bvn_map.setdefault((str(r["variant_id"]), int(r["n_players"])), {})[str(r["bot"])] = float(
            r["mean_ratio_arbres"]
        )

    hierarchy_by_variant: list[dict[str, Any]] = []
    for vid in sorted(bv_map):
        bdict = bv_map[vid]
        m_b0 = bdict.get("B0", {}).get("mean_ratio_arbres")
        m_b1 = bdict.get("B1", {}).get("mean_ratio_arbres")
        m_b2 = bdict.get("B2", {}).get("mean_ratio_arbres")
        m_b3 = bdict.get("B3", {}).get("mean_ratio_arbres")
        strict_global = True
        if m_b0 is not None and m_b1 is not None and not (float(m_b0) < float(m_b1)):
            strict_global = False
        if m_b1 is not None and m_b2 is not None and not (float(m_b1) < float(m_b2)):
            strict_global = False
        if m_b2 is not None and m_b3 is not None and not (float(m_b2) <= float(m_b3) + 0.005):
            strict_global = False

        per_n_checks: dict[str, Any] = {}
        for n_pl in (3, 4, 5, 6):
            nm = bvn_map.get((vid, n_pl))
            if not nm:
                continue
            ok_n = True
            if "B0" in nm and "B1" in nm and not (nm["B0"] < nm["B1"]):
                ok_n = False
            if "B1" in nm and "B2" in nm and not (nm["B1"] < nm["B2"]):
                ok_n = False
            per_n_checks[f"{n_pl}J"] = {**nm, "monotonic_b0_b1_b2": ok_n}

        hierarchy_by_variant.append(
            {
                "variant_id": vid,
                "bots": bdict,
                "strict_b0_lt_b1_lt_b2_global": strict_global,
                "zero_mem_debt_all_bots": all(
                    float(v.get("mean_mem_debt") or 0.0) == 0.0 for v in bdict.values()
                ),
                "by_n_players": per_n_checks,
            }
        )

    # 2. Ventilation d'équité dédiée sur B2 (et B3 si présent) par variante
    present_ref_bots = sorted(
        {str(r["bot"]) for r in cell_rows if str(r["bot"]) in ("B2", "B3")}
    )
    if not present_ref_bots:
        present_ref_bots = sorted({str(r["bot"]) for r in cell_rows})

    t_ratios_n: dict[tuple[str, str, int], list[float]] = {}
    t_ratios_a: dict[tuple[str, str, int], list[float]] = {}
    t_ratios_ins: dict[tuple[str, str, int], list[float]] = {}
    t_ratios_oni: dict[tuple[str, str, int], list[float]] = {}
    for r in cell_rows:
        b_s = str(r["bot"])
        if b_s not in present_ref_bots:
            continue
        v_s = str(r["variant_id"])
        mr = float(r["table_mean_ratio"])
        t_ratios_n.setdefault((b_s, v_s, int(r["n_players"])), []).append(mr)
        t_ratios_a.setdefault((b_s, v_s, int(r["n_animaux_sauvages"])), []).append(mr)
        t_ratios_ins.setdefault((b_s, v_s, int(r["has_insectes"])), []).append(mr)
        t_ratios_oni.setdefault((b_s, v_s, int(r["n_peuples_oniriques"])), []).append(mr)

    def _equity_axis_query(axis_col: str, bot_filter: str, vid_filter: str) -> list[dict[str, Any]]:
        safe_b = bot_filter.replace("'", "''")
        safe_v = vid_filter.replace("'", "''")
        return _query_dicts(
            con,
            f"""
            SELECT
                {axis_col} AS stratum,
                CAST(SUM(n_games) AS INTEGER) AS n_games,
                ROUND(SUM(sum_ratio_arbres) / SUM(n_games), 4) AS mean_ratio_arbres,
                ROUND(SUM(cvar20_ratio * n_games) / SUM(n_games), 4) AS cvar20_ratio,
                ROUND(SUM(sum_tours) * 1.0 / SUM(n_games), 3) AS mean_tours,
                ROUND(SUM(count_tour_8) * 100.0 / SUM(n_games), 2) AS pct_tour_8,
                ROUND(SUM(count_reve_rang_1) * 100.0 / SUM(n_games), 2) AS pct_reve_rang_1,
                ROUND(SUM(count_reveil_gardiens) * 100.0 / SUM(n_games), 2) AS pct_reveil_gardiens
            FROM cells
            WHERE bot = '{safe_b}' AND variant_id = '{safe_v}'
            GROUP BY {axis_col}
            ORDER BY {axis_col}
            """,
        )

    equity_blocks: list[dict[str, Any]] = []
    distinct_vids = sorted({str(r["variant_id"]) for r in cell_rows})
    for b_ref in present_ref_bots:
        for vid in distinct_vids:
            rows_n = _equity_axis_query("n_players", b_ref, vid)
            if not rows_n:
                continue
            for rn in rows_n:
                n_str = int(rn["stratum"])
                rn["table_cvar20_ratio"] = _cvar_bottom_values(
                    t_ratios_n.get((b_ref, vid, n_str), []), 0.20
                )
                rn["game_cvar20_ratio"] = (
                    game_cvar20_by_vbn[(vid, b_ref, n_str)]
                    if (game_cvar20_by_vbn is not None and (vid, b_ref, n_str) in game_cvar20_by_vbn)
                    else rn["cvar20_ratio"]
                )
            rows_a = _equity_axis_query("n_animaux_sauvages", b_ref, vid)
            for ra in rows_a:
                ra["table_cvar20_ratio"] = _cvar_bottom_values(
                    t_ratios_a.get((b_ref, vid, int(ra["stratum"])), []), 0.20
                )
            rows_ins = _equity_axis_query("has_insectes", b_ref, vid)
            for ri in rows_ins:
                ri["label"] = "AVEC_INSECTES" if int(ri["stratum"]) == 1 else "SANS_INSECTES"
                ri["table_cvar20_ratio"] = _cvar_bottom_values(
                    t_ratios_ins.get((b_ref, vid, int(ri["stratum"])), []), 0.20
                )
            rows_oni = _equity_axis_query("n_peuples_oniriques", b_ref, vid)
            for ro in rows_oni:
                ro["table_cvar20_ratio"] = _cvar_bottom_values(
                    t_ratios_oni.get((b_ref, vid, int(ro["stratum"])), []), 0.20
                )

            n_means = [float(r["mean_ratio_arbres"]) for r in rows_n]
            n_cvars = [float(r["table_cvar20_ratio"]) for r in rows_n]
            a_means = [float(r["mean_ratio_arbres"]) for r in rows_a if int(r["stratum"]) >= 1]
            ins_map = {int(r["stratum"]): float(r["mean_ratio_arbres"]) for r in rows_ins}
            oni_map = {int(r["stratum"]): float(r["mean_ratio_arbres"]) for r in rows_oni}

            equity_blocks.append(
                {
                    "bot": b_ref,
                    "variant_id": vid,
                    "by_n_players": rows_n,
                    "spread_n_players_ratio": round(max(n_means) - min(n_means), 4)
                    if len(n_means) >= 2
                    else 0.0,
                    "spread_n_players_table_cvar20": round(max(n_cvars) - min(n_cvars), 4)
                    if len(n_cvars) >= 2
                    else 0.0,
                    "by_n_animaux_sauvages": rows_a,
                    "spread_animaux_1_to_3_ratio": round(max(a_means) - min(a_means), 4)
                    if len(a_means) >= 2
                    else 0.0,
                    "by_has_insectes": rows_ins,
                    "delta_insectes_with_minus_without": round(ins_map[1] - ins_map[0], 4)
                    if (0 in ins_map and 1 in ins_map)
                    else None,
                    "by_n_peuples_oniriques": rows_oni,
                    "delta_oniriques_2_minus_1": round(oni_map[2] - oni_map[1], 4)
                    if (1 in oni_map and 2 in oni_map)
                    else None,
                }
            )

    return {
        "bot_hierarchy_and_cognition": hierarchy_by_variant,
        "equity_by_bot_x_variant": equity_blocks,
    }


def _build_sommeil_temporality_block(
    con: duckdb.DuckDBPyConnection,
    cell_cols: set[str],
) -> dict[str, Any] | None:
    """Construit la temporalité complète T1..T7 des Sommeils (% avant Tour 5 + ratio exact 6J / 3J)."""
    t_cols = tuple(f"sommeil_t{t}" for t in range(1, 8))
    if not all(c in cell_cols for c in t_cols):
        return None

    sum_sql = """
        CAST(SUM(n_games) AS INTEGER) AS n_games,
        CAST(SUM(count_reve_rang_1) AS INTEGER) AS count_sommeil,
        SUM(sum_sommeil_tours) AS sum_sommeil_tours,
        SUM(sum_sommeil_ratio_arbres) AS sum_sommeil_ratio_arbres,
        CAST(SUM(sommeil_t1) AS INTEGER) AS t1,
        CAST(SUM(sommeil_t2) AS INTEGER) AS t2,
        CAST(SUM(sommeil_t3) AS INTEGER) AS t3,
        CAST(SUM(sommeil_t4) AS INTEGER) AS t4,
        CAST(SUM(sommeil_t5) AS INTEGER) AS t5,
        CAST(SUM(sommeil_t6) AS INTEGER) AS t6,
        CAST(SUM(sommeil_t7) AS INTEGER) AS t7
    """

    def _fmt_sommeil(r: dict[str, Any]) -> dict[str, Any]:
        ng = max(1, int(r["n_games"]))
        cs = int(r["count_sommeil"] or 0)
        counts = {f"T{t}": int(r[f"t{t}"] or 0) for t in range(1, 8)}
        before_t5 = counts["T1"] + counts["T2"] + counts["T3"] + counts["T4"]
        return {
            "n_games": int(r["n_games"]),
            "count_sommeil": cs,
            "pct_sommeil": round(cs * 100.0 / ng, 2),
            "mean_sommeil_tour": round(float(r["sum_sommeil_tours"] or 0) / cs, 3)
            if cs > 0
            else 0.0,
            "mean_sommeil_ratio_arbres": round(
                float(r["sum_sommeil_ratio_arbres"] or 0.0) / cs, 4
            )
            if cs > 0
            else 0.0,
            "pct_before_t5_of_sommeil": round(before_t5 * 100.0 / cs, 2) if cs > 0 else 0.0,
            "pct_before_t5_of_all_games": round(before_t5 * 100.0 / ng, 2),
            "tour_counts": counts,
            "tour_pct_of_sommeil": {
                k: (round(v * 100.0 / cs, 2) if cs > 0 else 0.0) for k, v in counts.items()
            },
        }

    g_raw = _query_dicts(con, f"SELECT {sum_sql} FROM cells")[0]
    by_vbn_raw = _query_dicts(
        con,
        f"""
        SELECT variant_id, bot, n_players, {sum_sql}
        FROM cells
        GROUP BY variant_id, bot, n_players
        ORDER BY variant_id, bot, n_players
        """,
    )
    by_vb_raw = _query_dicts(
        con,
        f"""
        SELECT variant_id, bot, {sum_sql}
        FROM cells
        GROUP BY variant_id, bot
        ORDER BY variant_id, bot
        """,
    )

    pct_map_all: dict[tuple[str, str, int], float] = {}
    formatted_vbn: list[dict[str, Any]] = []
    for r in by_vbn_raw:
        fmt = _fmt_sommeil(r)
        vid = str(r["variant_id"])
        bot_s = str(r["bot"])
        n_pl = int(r["n_players"])
        pct_map_all[(vid, bot_s, n_pl)] = fmt["pct_sommeil"]
        formatted_vbn.append({"variant_id": vid, "bot": bot_s, "n_players": n_pl, **fmt})

    pct_map_oniric: dict[tuple[str, str, int], float] = {}
    if "n_peuples_oniriques" in cell_cols:
        oni_rows = _query_dicts(
            con,
            """
            SELECT
                variant_id,
                bot,
                n_players,
                ROUND(SUM(count_reve_rang_1) * 100.0 / NULLIF(SUM(n_games), 0), 4) AS pct_som
            FROM cells
            WHERE n_peuples_oniriques >= 1
            GROUP BY variant_id, bot, n_players
            """,
        )
        for ro in oni_rows:
            if ro["pct_som"] is not None:
                pct_map_oniric[
                    (str(ro["variant_id"]), str(ro["bot"]), int(ro["n_players"]))
                ] = float(ro["pct_som"])

    summary_vb: list[dict[str, Any]] = []
    for r in by_vb_raw:
        vid = str(r["variant_id"])
        bot_s = str(r["bot"])
        fmt = _fmt_sommeil(r)
        p3 = pct_map_all.get((vid, bot_s, 3))
        p6 = pct_map_all.get((vid, bot_s, 6))
        ratio_6_3 = (
            round(p6 / p3, 3)
            if (p3 is not None and p6 is not None and p3 > 0.0)
            else ("INF" if (p3 == 0.0 and p6 is not None and p6 > 0.0) else None)
        )
        p3_oni = pct_map_oniric.get((vid, bot_s, 3))
        p6_oni = pct_map_oniric.get((vid, bot_s, 6))
        ratio_6_3_oni = (
            round(p6_oni / p3_oni, 3)
            if (p3_oni is not None and p6_oni is not None and p3_oni > 0.0)
            else ("INF" if (p3_oni == 0.0 and p6_oni is not None and p6_oni > 0.0) else None)
        )
        summary_vb.append(
            {
                "variant_id": vid,
                "bot": bot_s,
                **fmt,
                "pct_sommeil_3j": p3,
                "pct_sommeil_6j": p6,
                "ratio_6j_over_3j": ratio_6_3,
                "ratio_6j_over_3j_oniric_tables": ratio_6_3_oni,
            }
        )

    out_som: dict[str, Any] = {
        "global": _fmt_sommeil(g_raw),
        "by_variant_x_bot": summary_vb,
    }
    active_som_vbn = [row for row in formatted_vbn if int(row.get("count_sommeil") or 0) > 0]
    if active_som_vbn:
        out_som["by_variant_x_bot_x_n_players"] = active_som_vbn
    return out_som


def _active_slots_for_peuples_circle(peuples_str: str) -> set[str]:
    """Retourne l'ensemble des emplacements (parmi les 30) effectivement actifs sur ce cercle."""
    peuples = tuple(p.strip().upper() for p in peuples_str.split("-") if p.strip())
    n = len(peuples)
    active: set[str] = set()
    if n >= 3:
        for i in range(n):
            pair_key = f"{peuples[i]}_{peuples[(i + 1) % n]}"
            pair_tiles = MATRICE_PAIRES.get(pair_key)
            if pair_tiles:
                active.add(pair_tiles[0])
                active.add(pair_tiles[1])
    return active


def _parse_json_dict(raw: Any) -> dict[str, Any]:
    if not raw:
        return {}
    if isinstance(raw, dict):
        return raw
    try:
        parsed = json.loads(str(raw))
        return parsed if isinstance(parsed, dict) else {}
    except (TypeError, ValueError):
        return {}


def _parse_bp_list(raw: Any) -> list[int] | None:
    if not raw:
        return None
    if isinstance(raw, list):
        return [int(x) for x in raw]
    try:
        parsed = json.loads(str(raw))
        if isinstance(parsed, list) and parsed:
            return [int(x) for x in parsed]
    except (TypeError, ValueError):
        return None
    return None


def _extract_cell_diffs_pair(row_var: dict[str, Any], row_ref: dict[str, Any]) -> list[float]:
    """Extrait les différences appariées jeu-à-jeu (CRN) entre deux cellules sur la même table."""
    bp_v = _parse_bp_list(row_var.get("rep_ratios_bp_json"))
    bp_r = _parse_bp_list(row_ref.get("rep_ratios_bp_json"))
    if bp_v is not None and bp_r is not None and len(bp_v) == len(bp_r) and bp_v:
        return [(a - b) / 10000.0 for a, b in zip(bp_v, bp_r, strict=True)]
    nv = max(1, int(row_var.get("n_games") or 1))
    nr = max(1, int(row_ref.get("n_games") or 1))
    mv = float(row_var.get("sum_ratio_arbres") or 0.0) / nv
    mr = float(row_ref.get("sum_ratio_arbres") or 0.0) / nr
    return [mv - mr] * min(nv, nr)


def _build_weighted_circle_dispersion(
    cell_rows: list[dict[str, Any]],
) -> tuple[dict[str, Any], dict[str, Any], dict[str, dict[str, Any]]]:
    """Calcule la moyenne pondérée et la dispersion inter-cercles (explicite non estimable si 1 cercle)."""
    # Agrégation exacte par cercle orienté `peuples` (poids = n_games) -> moyenne globale unifiée avec totals
    by_circle_global: dict[str, list[float]] = {}
    by_n_circle: dict[int, dict[str, list[float]]] = {}
    by_bn_circle: dict[tuple[str, int], dict[str, list[float]]] = {}
    by_var_circle: dict[str, dict[str, list[float]]] = {}

    for r in cell_rows:
        ng = int(r.get("n_games") or 0)
        if ng <= 0:
            continue
        sr = float(r.get("sum_ratio_arbres") or 0.0)
        circle_key = str(r.get("peuples") or r.get("table_id") or "")
        n_pl = int(r["n_players"])
        bot_s = str(r["bot"])
        vid = str(r["variant_id"])

        for bucket, k in (
            (by_circle_global, circle_key),
            (by_n_circle.setdefault(n_pl, {}), circle_key),
            (by_bn_circle.setdefault((bot_s, n_pl), {}), circle_key),
            (by_var_circle.setdefault(vid, {}), circle_key),
        ):
            acc = bucket.get(k)
            if acc is None:
                bucket[k] = [sr, float(ng)]
            else:
                acc[0] += sr
                acc[1] += float(ng)

    def _summarize_circle_map(cmap: dict[str, list[float]]) -> dict[str, Any]:
        means: list[float] = []
        weights: list[int] = []
        for c_key in sorted(cmap):
            sr_c, ng_c = cmap[c_key]
            w_i = round(ng_c)
            if w_i > 0:
                means.append(sr_c / w_i)
                weights.append(w_i)
        return _inter_block_ci95(means, weights)

    global_disp = _summarize_circle_map(by_circle_global)
    by_n_disp = {str(n_pl): _summarize_circle_map(by_n_circle[n_pl]) for n_pl in sorted(by_n_circle)}
    by_bn_disp = [
        {"bot": bot_s, "n_players": n_pl, **_summarize_circle_map(by_bn_circle[(bot_s, n_pl)])}
        for (bot_s, n_pl) in sorted(by_bn_circle)
    ]
    by_var_disp = {vid: _summarize_circle_map(by_var_circle[vid]) for vid in sorted(by_var_circle)}

    inter_block_intervals: dict[str, Any] = {
        "global": global_disp,
        "by_n_players": by_n_disp,
    }
    circle_dispersion: dict[str, Any] = {
        "global": global_disp,
        "by_n_players": by_n_disp,
        "by_bot_x_n_players": by_bn_disp,
    }
    return inter_block_intervals, circle_dispersion, by_var_disp


def _build_stratified_cvar_bootstrap(
    cell_rows: list[dict[str, Any]],
    *,
    alpha: float = 0.20,
    n_boot: int = 300,
    seed: int = 20261201,
) -> dict[str, Any]:
    """Calcule la CVaR directe (alpha uniforme) et son IC 95 % bootstrap sur chaque strate."""
    global_clusters: dict[str, dict[int, int]] = {}
    by_mode: dict[tuple[int, str], dict[str, dict[int, int]]] = {}
    by_n: dict[int, dict[str, dict[int, int]]] = {}
    by_anim: dict[int, dict[str, dict[int, int]]] = {}
    by_var: dict[str, dict[str, dict[int, int]]] = {}
    by_var_n: dict[tuple[str, int], dict[str, dict[int, int]]] = {}
    by_vbn: dict[tuple[str, str, int], dict[str, dict[int, int]]] = {}
    by_var_anim: dict[tuple[str, int], dict[str, dict[int, int]]] = {}

    has_any_hist = False
    for r in cell_rows:
        raw_h = r.get("ratio_bp_counts_json")
        if not raw_h:
            continue
        parsed_h = _parse_json_dict(raw_h)
        if not parsed_h:
            continue
        has_any_hist = True
        hist = {int(k): int(v) for k, v in parsed_h.items() if int(v) > 0}
        if not hist:
            continue

        circle_k = str(r.get("peuples") or r.get("table_id") or "")
        mode_i = int(r["mode"])
        bot_s = str(r["bot"])
        n_pl = int(r["n_players"])
        vid = str(r["variant_id"])

        def _merge(target: dict[str, dict[int, int]], c_key: str, h_add: dict[int, int]) -> None:
            dst = target.setdefault(c_key, {})
            for bp_v, cnt_v in h_add.items():
                dst[bp_v] = dst.get(bp_v, 0) + cnt_v

        _merge(global_clusters, circle_k, hist)
        _merge(by_mode.setdefault((mode_i, bot_s), {}), circle_k, hist)
        _merge(by_n.setdefault(n_pl, {}), circle_k, hist)
        _merge(by_var.setdefault(vid, {}), circle_k, hist)
        _merge(by_var_n.setdefault((vid, n_pl), {}), circle_k, hist)
        _merge(by_vbn.setdefault((vid, bot_s, n_pl), {}), circle_k, hist)
        if r.get("n_animaux_sauvages") is not None:
            na = int(r["n_animaux_sauvages"])
            _merge(by_anim.setdefault(na, {}), circle_k, hist)
            _merge(by_var_anim.setdefault((vid, na), {}), circle_k, hist)

    if not has_any_hist:
        return {"has_hist": False}

    def _run_boot(cmap: dict[str, dict[int, int]], salt: int) -> dict[str, Any]:
        ordered = [cmap[k] for k in sorted(cmap)]
        return cvar_with_bootstrap_ci95(
            ordered, alpha=alpha, n_boot=n_boot, seed=(seed ^ salt) & 0x7FFFFFFF
        )

    return {
        "has_hist": True,
        "global": _run_boot(global_clusters, 101),
        "by_mode": {k: _run_boot(v, 200 + i) for i, (k, v) in enumerate(sorted(by_mode.items()))},
        "by_n": {k: _run_boot(v, 300 + i) for i, (k, v) in enumerate(sorted(by_n.items()))},
        "by_anim": {k: _run_boot(v, 400 + i) for i, (k, v) in enumerate(sorted(by_anim.items()))},
        "by_variant": {k: _run_boot(v, 500 + i) for i, (k, v) in enumerate(sorted(by_var.items()))},
        "by_variant_n": {
            k: _run_boot(v, 600 + i) for i, (k, v) in enumerate(sorted(by_var_n.items()))
        },
        "by_vbn": {k: _run_boot(v, 700 + i) for i, (k, v) in enumerate(sorted(by_vbn.items()))},
        "by_variant_anim": {
            k: _run_boot(v, 800 + i) for i, (k, v) in enumerate(sorted(by_var_anim.items()))
        },
    }


def _build_paired_comparisons_block(
    cell_rows: list[dict[str, Any]],
    *,
    reference_variant_id: str,
    by_variant_rows: list[dict[str, Any]],
    circle_ci_by_variant: dict[str, dict[str, Any]],
) -> dict[str, Any] | None:
    """Construit les différences appariées + IC 95 % groupés par table, correction Holm et stabilité panel."""
    if not cell_rows:
        return None

    distinct_variants = sorted({str(r["variant_id"]) for r in cell_rows})
    distinct_bots = sorted({str(r["bot"]) for r in cell_rows})
    ref_vid = (
        reference_variant_id
        if reference_variant_id in distinct_variants
        else ("BASE" if "BASE" in distinct_variants else distinct_variants[0])
    )

    # Indexation CRN : (variant_id, bot, n_players, table_id, exp_seed, rep_start) -> row
    indexed: dict[tuple[str, str, int, str, int, int], dict[str, Any]] = {}
    for r in cell_rows:
        key = (
            str(r["variant_id"]),
            str(r["bot"]),
            int(r["n_players"]),
            str(r.get("table_id") or r.get("peuples") or ""),
            int(r.get("exp_seed") or 0),
            int(r.get("rep_start") or 0),
        )
        indexed[key] = r

    vs_ref_entries: list[dict[str, Any]] = []
    p_items_global: list[tuple[str, float | None]] = []

    if len(distinct_variants) >= 2:
        for vid in distinct_variants:
            if vid == ref_vid:
                continue
            diffs_all_by_tbl: dict[tuple[int, str], list[float]] = {}
            diffs_by_bot: dict[str, dict[tuple[int, str], list[float]]] = {}
            diffs_by_bn: dict[tuple[str, int], dict[str, list[float]]] = {}

            for (v_k, b_k, n_k, t_k, s_k, rs_k), row_v in indexed.items():
                if v_k != vid:
                    continue
                row_ref = indexed.get((ref_vid, b_k, n_k, t_k, s_k, rs_k))
                if row_ref is None:
                    continue
                d_list = _extract_cell_diffs_pair(row_v, row_ref)
                diffs_all_by_tbl.setdefault((n_k, t_k), []).extend(d_list)
                diffs_by_bot.setdefault(b_k, {}).setdefault((n_k, t_k), []).extend(d_list)
                diffs_by_bn.setdefault((b_k, n_k), {}).setdefault(t_k, []).extend(d_list)

            glob_stat = paired_diff_cluster_ci95(diffs_all_by_tbl)
            bot_stats = {
                b_s: paired_diff_cluster_ci95(diffs_by_bot[b_s]) for b_s in sorted(diffs_by_bot)
            }
            bn_list = [
                {"bot": b_s, "n_players": n_pl, **paired_diff_cluster_ci95(diffs_by_bn[(b_s, n_pl)])}
                for (b_s, n_pl) in sorted(diffs_by_bn)
            ]
            sign_stab = assess_sign_stability(bot_stats)
            p_items_global.append((vid, glob_stat.get("p_value")))
            vs_ref_entries.append(
                {
                    "variant_id": vid,
                    "reference_variant_id": ref_vid,
                    "global": glob_stat,
                    "by_bot": bot_stats,
                    "by_bot_x_n_players": bn_list,
                    "sign_stability_b1_b2_open": sign_stab,
                }
            )

        holm_map = holm_bonferroni_adjust(p_items_global, alpha=0.05)
        for entry in vs_ref_entries:
            h_res = holm_map.get(str(entry["variant_id"]), {})
            entry["holm_adjusted_p"] = h_res.get("holm_adjusted_p")
            entry["holm_significant"] = bool(h_res.get("reject_h0", False))

    # Élimination séquentielle par IC 95 % entre variantes si >= 2 variantes
    seq_elim: dict[str, Any] | None = None
    if len(by_variant_rows) >= 2:
        cand_list = []
        for vr in by_variant_rows:
            vid = str(vr["variant_id"])
            ci_v = circle_ci_by_variant.get(vid, {})
            cand_list.append(
                {
                    "id": vid,
                    "mean": float(vr["mean_ratio_arbres"]),
                    "ci95_low": ci_v.get("ci95_low"),
                    "ci95_high": ci_v.get("ci95_high"),
                }
            )
        seq_elim = sequential_ci_elimination(cand_list, maximize=True)

    # Comparaisons appariées du panel de bots (B1/B2/B2_OPEN vs B0 et B2_OPEN vs B2)
    bot_panel_comps: list[dict[str, Any]] = []
    if len(distinct_bots) >= 2:
        bot_pairs: list[tuple[str, str]] = []
        if "B0" in distinct_bots:
            for b_other in ("B1", "B2", "B2_OPEN", "B3"):
                if b_other in distinct_bots:
                    bot_pairs.append((b_other, "B0"))
        if "B1" in distinct_bots and "B2" in distinct_bots:
            bot_pairs.append(("B2", "B1"))
        if "B2" in distinct_bots and "B2_OPEN" in distinct_bots:
            bot_pairs.append(("B2_OPEN", "B2"))
        for b_hi, b_lo in bot_pairs:
            d_tbl: dict[tuple[int, str], list[float]] = {}
            d_by_n: dict[int, dict[str, list[float]]] = {}
            for (v_k, b_k, n_k, t_k, s_k, rs_k), row_hi in indexed.items():
                if b_k != b_hi:
                    continue
                row_lo = indexed.get((v_k, b_lo, n_k, t_k, s_k, rs_k))
                if row_lo is None:
                    continue
                dl = _extract_cell_diffs_pair(row_hi, row_lo)
                d_tbl.setdefault((n_k, t_k), []).extend(dl)
                d_by_n.setdefault(n_k, {}).setdefault(t_k, []).extend(dl)
            if d_tbl:
                bot_panel_comps.append(
                    {
                        "comparison": f"{b_hi}_minus_{b_lo}",
                        "bot_high": b_hi,
                        "bot_low": b_lo,
                        "global": paired_diff_cluster_ci95(d_tbl),
                        "by_n_players": {
                            str(n_pl): paired_diff_cluster_ci95(d_by_n[n_pl])
                            for n_pl in sorted(d_by_n)
                        },
                    }
                )

    if not vs_ref_entries and not bot_panel_comps:
        return None

    out_block: dict[str, Any] = {
        "reference_variant_id": ref_vid,
        "multiple_comparison_method": "holm_bonferroni",
        "bots_present": distinct_bots,
        "has_full_calibration_panel": all(
            b in distinct_bots for b in ("B0", "B1", "B2", "B2_OPEN")
        ),
    }
    if vs_ref_entries:
        out_block["variants_vs_reference"] = vs_ref_entries
    if seq_elim is not None:
        out_block["sequential_ci_elimination"] = seq_elim
    if bot_panel_comps:
        out_block["bot_panel_diffs"] = bot_panel_comps
    return out_block


def _build_dual_horizon_block(
    cell_rows: list[dict[str, Any]],
    *,
    reference_variant_id: str = "BASE",
    seed: int = 20261201,
) -> dict[str, Any] | None:
    """Construit le bilan côte à côte « Jeu édité (arrêt anticipé) » vs « Tour 8 complet »."""
    dh_rows = [r for r in cell_rows if int(r.get("dual_horizon_enabled") or 0) > 0 and int(r.get("n_games") or 0) > 0]
    if not dh_rows:
        return None

    def _summarize_slice(rows_s: list[dict[str, Any]], salt: int) -> dict[str, Any]:
        ng = sum(int(r["n_games"]) for r in rows_s)
        if ng <= 0:
            return {"n_games": 0}
        cnt_cont = sum(int(r.get("count_continued_games") or 0) for r in rows_s)
        ed_arbres = sum(int(r.get("sum_arbres") or 0) for r in rows_s)
        ed_ratio = sum(float(r.get("sum_ratio_arbres") or 0.0) for r in rows_s) / ng
        ed_tours = sum(float(r.get("sum_tours") or 0.0) for r in rows_s) / ng
        ed_t8_pct = sum(int(r.get("count_tour_8") or 0) for r in rows_s) * 100.0 / ng
        ed_som_pct = sum(int(r.get("count_reve_rang_1") or 0) for r in rows_s) * 100.0 / ng
        ed_ev_pct = sum(int(r.get("count_reveil_gardiens") or 0) for r in rows_s) * 100.0 / ng
        ed_eff_pct = max(0.0, 100.0 - ed_t8_pct - ed_som_pct - ed_ev_pct)
        ed_ops = sum(float(r.get("sum_physical_ops") or 0.0) for r in rows_s) / ng
        ed_decs = sum(float(r.get("sum_player_decisions") or 0.0) for r in rows_s) / ng
        ed_fidd = sum(float(r.get("sum_fiddliness") or 0.0) for r in rows_s) / ng
        ed_comm4_sum = sum(float(r.get("sum_ratio_arbres_communs") or 0.0) for r in rows_s)

        t8_arbres = sum(int(r.get("sum_t8h_arbres") or 0) for r in rows_s)
        t8_ratio = sum(float(r.get("sum_t8h_ratio_arbres") or 0.0) for r in rows_s) / ng
        t8_tours = sum(float(r.get("sum_t8h_tours") or 0.0) for r in rows_s) / ng
        t8_pos = sum(int(r.get("count_t8h_arbres_pos") or 0) for r in rows_s)
        t8_eff_pct = max(0.0, 100.0 - (t8_pos * 100.0 / ng))
        t8_ops = sum(float(r.get("sum_t8h_physical_ops") or 0.0) for r in rows_s) / ng
        t8_decs = sum(float(r.get("sum_t8h_player_decisions") or 0.0) for r in rows_s) / ng
        t8_fidd = sum(float(r.get("sum_t8h_fiddliness") or 0.0) for r in rows_s) / ng
        t8_comm4_sum = sum(float(r.get("sum_t8h_ratio_arbres_communs") or 0.0) for r in rows_s)
        t8_repousse = sum(float(r.get("sum_t8h_repousse_arbres") or 0.0) for r in rows_s) / ng

        ed_clusters: dict[str, dict[int, int]] = {}
        t8_clusters: dict[str, dict[int, int]] = {}
        diffs_by_tbl: dict[tuple[int, str], list[float]] = {}
        for r in rows_s:
            ck = str(r.get("peuples") or r.get("table_id") or "")
            n_pl_i = int(r["n_players"])
            h_ed = _parse_json_dict(r.get("ratio_bp_counts_json"))
            if h_ed:
                dst_ed = ed_clusters.setdefault(ck, {})
                for k_bp, v_cnt in h_ed.items():
                    if int(v_cnt) > 0:
                        dst_ed[int(k_bp)] = dst_ed.get(int(k_bp), 0) + int(v_cnt)
            h_t8 = _parse_json_dict(r.get("t8h_ratio_bp_counts_json"))
            if h_t8:
                dst_t8 = t8_clusters.setdefault(ck, {})
                for k_bp, v_cnt in h_t8.items():
                    if int(v_cnt) > 0:
                        dst_t8[int(k_bp)] = dst_t8.get(int(k_bp), 0) + int(v_cnt)

            bp_ed = _parse_bp_list(r.get("rep_ratios_bp_json"))
            bp_t8 = _parse_bp_list(r.get("t8h_rep_ratios_bp_json"))
            if bp_ed is not None and bp_t8 is not None and len(bp_ed) == len(bp_t8) and bp_ed:
                d_l = [(b8 - be) / 10000.0 for be, b8 in zip(bp_ed, bp_t8, strict=True)]
            else:
                rg = max(1, int(r["n_games"]))
                m_e = float(r.get("sum_ratio_arbres") or 0.0) / rg
                m_8 = float(r.get("sum_t8h_ratio_arbres") or 0.0) / rg
                d_l = [m_8 - m_e] * rg
            diffs_by_tbl.setdefault((n_pl_i, ck), []).extend(d_l)

        ed_boot = (
            cvar_with_bootstrap_ci95(
                [ed_clusters[k] for k in sorted(ed_clusters)],
                alpha=0.20,
                n_boot=200,
                seed=(seed ^ salt) & 0x7FFFFFFF,
            )
            if ed_clusters
            else None
        )
        t8_boot = (
            cvar_with_bootstrap_ci95(
                [t8_clusters[k] for k in sorted(t8_clusters)],
                alpha=0.20,
                n_boot=200,
                seed=(seed ^ (salt + 97)) & 0x7FFFFFFF,
            )
            if t8_clusters
            else None
        )
        ed_cvar = float(ed_boot["cvar"]) if ed_boot is not None else round(
            sum(float(r.get("cvar20_ratio") or 0.0) * int(r["n_games"]) for r in rows_s) / ng, 4
        )
        t8_cvar = float(t8_boot["cvar"]) if t8_boot is not None else round(
            sum(float(r.get("t8h_cvar20_ratio") or 0.0) * int(r["n_games"]) for r in rows_s) / ng, 4
        )
        diff_stat = paired_diff_cluster_ci95(diffs_by_tbl)

        cont_ed_sum = sum(float(r.get("sum_t8h_continued_edited_ratio") or 0.0) for r in rows_s)
        cont_t8_sum = sum(float(r.get("sum_t8h_continued_turn8_ratio") or 0.0) for r in rows_s)
        cont_ed_mean = round(cont_ed_sum / cnt_cont, 4) if cnt_cont > 0 else None
        cont_t8_mean = round(cont_t8_sum / cnt_cont, 4) if cnt_cont > 0 else None

        return {
            "n_games": ng,
            "edited_game": {
                "mean_score_arbres": round(ed_arbres / ng, 3),
                "mean_ratio_arbres": round(ed_ratio, 4),
                "cvar20_ratio": ed_cvar,
                "cvar20_ci95_low": ed_boot["ci95_low"] if ed_boot is not None else None,
                "cvar20_ci95_high": ed_boot["ci95_high"] if ed_boot is not None else None,
                "mean_ratio_arbres_communs": round(ed_comm4_sum / ng, 4),
                "mean_tours": round(ed_tours, 3),
                "pct_tour_8": round(ed_t8_pct, 2),
                "pct_sommeil": round(ed_som_pct, 2),
                "pct_eveil": round(ed_ev_pct, 2),
                "pct_effondrement": round(ed_eff_pct, 2),
                "mean_physical_ops": round(ed_ops, 2),
                "mean_player_decisions": round(ed_decs, 2),
                "mean_fiddliness_ops": round(ed_fidd, 3),
            },
            "turn_8_complete": {
                "mean_score_arbres": round(t8_arbres / ng, 3),
                "mean_ratio_arbres": round(t8_ratio, 4),
                "cvar20_ratio": t8_cvar,
                "cvar20_ci95_low": t8_boot["ci95_low"] if t8_boot is not None else None,
                "cvar20_ci95_high": t8_boot["ci95_high"] if t8_boot is not None else None,
                "mean_ratio_arbres_communs": round(t8_comm4_sum / ng, 4),
                "mean_tours": round(t8_tours, 3),
                "pct_tour_8": 100.0,
                "pct_sommeil": 0.0,
                "pct_eveil": 0.0,
                "pct_effondrement": round(t8_eff_pct, 2),
                "mean_physical_ops": round(t8_ops, 2),
                "mean_player_decisions": round(t8_decs, 2),
                "mean_fiddliness_ops": round(t8_fidd, 3),
                "mean_repousse_arbres": round(t8_repousse, 3),
            },
            "delta_turn8_minus_edited": {
                "delta_ratio_arbres": (
                    diff_stat["mean_delta"]
                    if diff_stat.get("mean_delta") is not None
                    else round(t8_ratio - ed_ratio, 4)
                ),
                "ci95_low": diff_stat.get("ci95_low"),
                "ci95_high": diff_stat.get("ci95_high"),
                "p_value": diff_stat.get("p_value"),
                "delta_cvar20_ratio": round(t8_cvar - ed_cvar, 4),
                "delta_pct_effondrement_pts": round(t8_eff_pct - ed_eff_pct, 2),
                "delta_tours": round(t8_tours - ed_tours, 3),
                "delta_physical_ops": round(t8_ops - ed_ops, 2),
                "delta_player_decisions": round(t8_decs - ed_decs, 2),
            },
            "early_victory_subset": {
                "count_games": cnt_cont,
                "pct_of_all_games": round(cnt_cont * 100.0 / ng, 2),
                "mean_edited_ratio_arbres": cont_ed_mean,
                "mean_turn8_ratio_arbres": cont_t8_mean,
                "delta_attrition_post_closure_ratio": (
                    round(cont_t8_mean - cont_ed_mean, 4)
                    if (cont_ed_mean is not None and cont_t8_mean is not None)
                    else None
                ),
            },
        }

    by_bot_groups: dict[str, list[dict[str, Any]]] = {}
    by_n_groups: dict[int, list[dict[str, Any]]] = {}
    by_var_groups: dict[str, list[dict[str, Any]]] = {}
    for r in dh_rows:
        by_bot_groups.setdefault(str(r["bot"]).upper(), []).append(r)
        by_n_groups.setdefault(int(r["n_players"]), []).append(r)
        by_var_groups.setdefault(str(r["variant_id"]), []).append(r)

    out_dh: dict[str, Any] = {
        "enabled": True,
        "global": _summarize_slice(dh_rows, 901),
        "by_bot": {
            b_k: _summarize_slice(by_bot_groups[b_k], 920 + idx)
            for idx, b_k in enumerate(sorted(by_bot_groups))
        },
        "by_n_players": {
            str(n_k): _summarize_slice(by_n_groups[n_k], 940 + idx)
            for idx, n_k in enumerate(sorted(by_n_groups))
        },
    }
    if len(by_var_groups) >= 2:
        out_dh["by_variant"] = {
            v_k: _summarize_slice(by_var_groups[v_k], 960 + idx)
            for idx, v_k in enumerate(sorted(by_var_groups))
        }
        ref_v = (
            reference_variant_id
            if reference_variant_id in by_var_groups
            else min(by_var_groups)
        )
        idx_t8: dict[tuple[str, str, int, str, int, int], dict[str, Any]] = {
            (
                str(r["variant_id"]),
                str(r["bot"]),
                int(r["n_players"]),
                str(r.get("table_id") or r.get("peuples") or ""),
                int(r.get("exp_seed") or 0),
                int(r.get("rep_start") or 0),
            ): r
            for r in dh_rows
        }
        var_t8_vs_ref: dict[str, Any] = {}
        for v_k in sorted(by_var_groups):
            if v_k == ref_v:
                continue
            d_tbl: dict[tuple[int, str], list[float]] = {}
            for (vk_i, bk_i, nk_i, tk_i, sk_i, rsk_i), rv in idx_t8.items():
                if vk_i != v_k:
                    continue
                rr = idx_t8.get((ref_v, bk_i, nk_i, tk_i, sk_i, rsk_i))
                if rr is None:
                    continue
                b_v = _parse_bp_list(rv.get("t8h_rep_ratios_bp_json"))
                b_r = _parse_bp_list(rr.get("t8h_rep_ratios_bp_json"))
                if b_v is not None and b_r is not None and len(b_v) == len(b_r) and b_v:
                    dl = [(a - b) / 10000.0 for a, b in zip(b_v, b_r, strict=True)]
                else:
                    nv = max(1, int(rv["n_games"]))
                    nr = max(1, int(rr["n_games"]))
                    dl = [
                        float(rv.get("sum_t8h_ratio_arbres") or 0.0) / nv
                        - float(rr.get("sum_t8h_ratio_arbres") or 0.0) / nr
                    ] * min(nv, nr)
                d_tbl.setdefault((nk_i, tk_i), []).extend(dl)
            if d_tbl:
                var_t8_vs_ref[v_k] = {
                    "reference_variant_id": ref_v,
                    **paired_diff_cluster_ci95(d_tbl),
                }
        if var_t8_vs_ref:
            out_dh["paired_variants_turn8_vs_reference"] = var_t8_vs_ref

    return out_dh


def _build_paired_ab_tile_metrics(
    cell_rows: list[dict[str, Any]],
    *,
    plan: dict[str, Any],
) -> dict[str, dict[str, Any]]:
    """Construit `tile_metrics` par protocole A/B apparié (ou audit d'activations sans biais N/lisière)."""
    base_tile_profiles: dict[str, str] = dict(plan.get("base_tile_profiles", {}))
    ab_protocol = plan.get("ab_tile_protocol")

    # Pré-parsing de compared_slots, active_slots et tile_activations par cellule
    parsed_rows: list[dict[str, Any]] = []
    slot_act_by_var: dict[tuple[str, str], list[int]] = {}
    slot_act_by_vbn: dict[tuple[str, str, str, int], list[int]] = {}
    slot_act_global: dict[str, list[int]] = {}

    for r in cell_rows:
        ng = int(r.get("n_games") or 0)
        if ng <= 0:
            continue
        vid = str(r["variant_id"])
        bot_s = str(r["bot"])
        n_pl = int(r["n_players"])
        peuples_s = str(r.get("peuples") or r.get("table_id") or "")
        act_slots = _active_slots_for_peuples_circle(peuples_s)
        comp_map = {str(k): str(v) for k, v in _parse_json_dict(r.get("compared_slots_json")).items()}
        acts_map = {str(k): int(v) for k, v in _parse_json_dict(r.get("tile_activations_json")).items()}

        for s_id in act_slots:
            a_cnt = acts_map.get(s_id, 0)
            cur_g = slot_act_global.get(s_id)
            if cur_g is None:
                slot_act_global[s_id] = [ng, a_cnt]
            else:
                cur_g[0] += ng
                cur_g[1] += a_cnt

            k_var = (vid, s_id)
            cur_v = slot_act_by_var.get(k_var)
            if cur_v is None:
                slot_act_by_var[k_var] = [ng, a_cnt]
            else:
                cur_v[0] += ng
                cur_v[1] += a_cnt

            k_vbn = (vid, bot_s, s_id, n_pl)
            cur_b = slot_act_by_vbn.get(k_vbn)
            if cur_b is None:
                slot_act_by_vbn[k_vbn] = [ng, a_cnt]
            else:
                cur_b[0] += ng
                cur_b[1] += a_cnt

        parsed_rows.append(
            {
                **r,
                "_active_slots": act_slots,
                "_comp_map": comp_map,
                "_acts_map": acts_map,
            }
        )

    def _act_rate(pair_counts: list[int] | None) -> tuple[int, int, float]:
        if not pair_counts or pair_counts[0] <= 0:
            return 0, 0, 0.0
        ng_v, act_v = pair_counts[0], pair_counts[1]
        return ng_v, act_v, round(act_v / ng_v, 4)

    # Indexation CRN : (variant_id, bot, n_players, table_id, exp_seed, rep_start) -> parsed_row
    indexed_by_vid: dict[tuple[str, str, int, str, int, int], dict[str, Any]] = {
        (
            str(r["variant_id"]),
            str(r["bot"]),
            int(r["n_players"]),
            str(r.get("table_id") or r.get("peuples") or ""),
            int(r.get("exp_seed") or 0),
            int(r.get("rep_start") or 0),
        ): r
        for r in parsed_rows
    }

    # --- Cas 1 : Protocole A/B explicite ACTIVE_VS_NEUTRE (BASE vs "{slot}:NEUTRE") ---
    if ab_protocol == "ACTIVE_VS_NEUTRE":
        ab_slots: tuple[str, ...] = tuple(plan.get("ab_slots", ()))
        out_ab: dict[str, dict[str, Any]] = {}
        p_items_ab: list[tuple[str, float | None]] = []

        for s_id in ab_slots:
            active_prof = str(base_tile_profiles.get(s_id, "A"))
            neutre_vid = f"{s_id}:NEUTRE"
            diffs_all: dict[tuple[int, str], list[float]] = {}
            diffs_bot: dict[str, dict[tuple[int, str], list[float]]] = {}
            diffs_bn: dict[tuple[str, int], dict[str, list[float]]] = {}

            for (v_k, b_k, n_k, t_k, seed_k, rs_k), row_neu in indexed_by_vid.items():
                if v_k != neutre_vid:
                    continue
                if s_id not in row_neu["_active_slots"]:
                    continue
                row_base = indexed_by_vid.get(("BASE", b_k, n_k, t_k, seed_k, rs_k))
                if row_base is None:
                    continue
                # Effet positif = la tuile active améliore le score par rapport à la tuile neutralisée
                d_list = _extract_cell_diffs_pair(row_base, row_neu)
                diffs_all.setdefault((n_k, t_k), []).extend(d_list)
                diffs_bot.setdefault(b_k, {}).setdefault((n_k, t_k), []).extend(d_list)
                diffs_bn.setdefault((b_k, n_k), {}).setdefault(t_k, []).extend(d_list)

            ng_in_play, act_tot, act_pg = _act_rate(slot_act_by_var.get(("BASE", s_id)))
            glob_s = paired_diff_cluster_ci95(diffs_all)
            bot_s_map = {b_k: paired_diff_cluster_ci95(diffs_bot[b_k]) for b_k in sorted(diffs_bot)}
            bn_rows: list[dict[str, Any]] = []
            for b_k, n_pl in sorted(diffs_bn):
                _, _, act_bn = _act_rate(slot_act_by_vbn.get(("BASE", b_k, s_id, n_pl)))
                bn_st = paired_diff_cluster_ci95(diffs_bn[(b_k, n_pl)])
                bn_rows.append(
                    {
                        "bot": b_k,
                        "n_players": n_pl,
                        "n_tables": bn_st["n_tables"],
                        "n_pairs": bn_st["n_pairs"],
                        "mean_delta_ratio": bn_st["mean_delta"],
                        "ci95_low": bn_st["ci95_low"],
                        "ci95_high": bn_st["ci95_high"],
                        "activations_per_game": act_bn,
                        "low_activation_lt1": bool(act_bn < 1.0),
                    }
                )

            tok = f"{s_id}:{active_prof}"
            p_items_ab.append((tok, glob_s.get("p_value")))
            out_ab[tok] = {
                "slot": s_id,
                "profile": active_prof,
                "ref_profile": "NEUTRE",
                "protocol": "PAIRED_AB_ACTIVE_VS_NEUTRE",
                "ab_effect_estimable": bool(glob_s["estimable"]),
                "n_games": ng_in_play,
                "n_games_in_play": ng_in_play,
                "n_tables": glob_s["n_tables"],
                "n_pairs": glob_s["n_pairs"],
                "mean_delta_ratio": glob_s["mean_delta"],
                "se_clustered": glob_s["se_clustered"],
                "ci95_low": glob_s["ci95_low"],
                "ci95_high": glob_s["ci95_high"],
                "p_value": glob_s["p_value"],
                "activations_total": act_tot,
                "activations_per_game": act_pg,
                "low_activation_lt1": bool(act_pg < 1.0),
                "sign_stability_b1_b2_open": assess_sign_stability(bot_s_map),
                "by_bot_x_n_players": bn_rows,
            }

        holm_ab = holm_bonferroni_adjust(p_items_ab, alpha=0.05)
        for tok, entry in out_ab.items():
            h_res = holm_ab.get(tok, {})
            entry["holm_adjusted_p"] = h_res.get("holm_adjusted_p")
            raw_sig = bool(h_res.get("reject_h0", False))
            entry["raw_significant"] = raw_sig
            entry["significant"] = bool(raw_sig and not entry["low_activation_lt1"])
        return out_ab

    # --- Cas 2 : Comparaisons de profils (`slot_profile_comparisons`, ex. G7:A vs G7:NEUTRE) ---
    slot_to_profs: dict[str, list[str]] = {}
    for r in parsed_rows:
        for s_id, prof in r["_comp_map"].items():
            plist = slot_to_profs.setdefault(s_id, [])
            if prof not in plist:
                plist.append(prof)

    if slot_to_profs:
        out_comp: dict[str, dict[str, Any]] = {}
        p_items_comp: list[tuple[str, float | None]] = []

        # Indexation générique par (bot, n_players, table_id, exp_seed, rep_start, frozen_comp_map)
        indexed_comp: dict[
            tuple[str, int, str, int, int, tuple[tuple[str, str], ...]], dict[str, Any]
        ] = {}
        for r in parsed_rows:
            comp_key = tuple(sorted(r["_comp_map"].items()))
            indexed_comp[
                (
                    str(r["bot"]),
                    int(r["n_players"]),
                    str(r.get("table_id") or r.get("peuples") or ""),
                    int(r.get("exp_seed") or 0),
                    int(r.get("rep_start") or 0),
                    comp_key,
                )
            ] = r

        for s_id in [s for s in CANONICAL_30_TILES if s in slot_to_profs]:
            profs = slot_to_profs[s_id]
            ref_prof = "NEUTRE" if "NEUTRE" in profs else profs[0]

            # Statistiques d'activation & moyenne sur tables actives pour chaque profil de s_id
            prof_ng_act: dict[str, list[int]] = {}
            prof_ratio_acc: dict[str, list[float]] = {}
            prof_bn_act: dict[tuple[str, str, int], list[int]] = {}
            for r in parsed_rows:
                p_cur = r["_comp_map"].get(s_id)
                if p_cur is None or s_id not in r["_active_slots"]:
                    continue
                ng = int(r["n_games"])
                a_cnt = r["_acts_map"].get(s_id, 0)
                sr = float(r.get("sum_ratio_arbres") or 0.0)
                cur_a = prof_ng_act.setdefault(p_cur, [0, 0])
                cur_a[0] += ng
                cur_a[1] += a_cnt
                cur_r = prof_ratio_acc.setdefault(p_cur, [0.0, 0.0])
                cur_r[0] += sr
                cur_r[1] += float(ng)
                b_key = (p_cur, str(r["bot"]), int(r["n_players"]))
                cur_bn = prof_bn_act.setdefault(b_key, [0, 0])
                cur_bn[0] += ng
                cur_bn[1] += a_cnt

            # Entrée de référence explicite
            ref_ng, ref_act, ref_act_pg = _act_rate(prof_ng_act.get(ref_prof))
            ref_mean = (
                round(prof_ratio_acc[ref_prof][0] / prof_ratio_acc[ref_prof][1], 4)
                if (ref_prof in prof_ratio_acc and prof_ratio_acc[ref_prof][1] > 0)
                else None
            )
            out_comp[f"{s_id}:{ref_prof}"] = {
                "slot": s_id,
                "profile": ref_prof,
                "ref_profile": ref_prof,
                "is_reference": True,
                "protocol": "PAIRED_AB_REFERENCE",
                "ab_effect_estimable": True,
                "n_games": ref_ng,
                "n_games_in_play": ref_ng,
                "mean_ratio_arbres_in_play": ref_mean,
                "mean_delta_ratio": 0.0,
                "ci95_low": 0.0,
                "ci95_high": 0.0,
                "activations_total": ref_act,
                "activations_per_game": ref_act_pg,
                "low_activation_lt1": bool(ref_act_pg < 1.0),
                "significant": False,
            }

            for p_cand in profs:
                if p_cand == ref_prof:
                    continue
                diffs_all: dict[tuple[int, str], list[float]] = {}
                diffs_bot: dict[str, dict[tuple[int, str], list[float]]] = {}
                diffs_bn: dict[tuple[str, int], dict[str, list[float]]] = {}

                for (b_k, n_k, t_k, seed_k, rs_k, comp_t), row_c in indexed_comp.items():
                    if dict(comp_t).get(s_id) != p_cand:
                        continue
                    if s_id not in row_c["_active_slots"]:
                        continue
                    ref_comp_dict = dict(comp_t)
                    ref_comp_dict[s_id] = ref_prof
                    row_r = indexed_comp.get(
                        (b_k, n_k, t_k, seed_k, rs_k, tuple(sorted(ref_comp_dict.items())))
                    )
                    if row_r is None:
                        continue
                    dl = _extract_cell_diffs_pair(row_c, row_r)
                    diffs_all.setdefault((n_k, t_k), []).extend(dl)
                    diffs_bot.setdefault(b_k, {}).setdefault((n_k, t_k), []).extend(dl)
                    diffs_bn.setdefault((b_k, n_k), {}).setdefault(t_k, []).extend(dl)

                ng_c, act_c, act_pg_c = _act_rate(prof_ng_act.get(p_cand))
                cand_mean = (
                    round(prof_ratio_acc[p_cand][0] / prof_ratio_acc[p_cand][1], 4)
                    if (p_cand in prof_ratio_acc and prof_ratio_acc[p_cand][1] > 0)
                    else None
                )
                glob_s = paired_diff_cluster_ci95(diffs_all)
                bot_s_map = {
                    b_k: paired_diff_cluster_ci95(diffs_bot[b_k]) for b_k in sorted(diffs_bot)
                }
                bn_rows: list[dict[str, Any]] = []
                for b_k, n_pl in sorted(diffs_bn):
                    _, _, act_bn = _act_rate(prof_bn_act.get((p_cand, b_k, n_pl)))
                    bn_st = paired_diff_cluster_ci95(diffs_bn[(b_k, n_pl)])
                    bn_rows.append(
                        {
                            "bot": b_k,
                            "n_players": n_pl,
                            "n_tables": bn_st["n_tables"],
                            "n_pairs": bn_st["n_pairs"],
                            "mean_delta_ratio": bn_st["mean_delta"],
                            "ci95_low": bn_st["ci95_low"],
                            "ci95_high": bn_st["ci95_high"],
                            "activations_per_game": act_bn,
                            "low_activation_lt1": bool(act_bn < 1.0),
                        }
                    )

                tok = f"{s_id}:{p_cand}"
                p_items_comp.append((tok, glob_s.get("p_value")))
                out_comp[tok] = {
                    "slot": s_id,
                    "profile": p_cand,
                    "ref_profile": ref_prof,
                    "is_reference": False,
                    "protocol": "PAIRED_AB_PROFILE_COMPARE",
                    "ab_effect_estimable": bool(glob_s["estimable"]),
                    "n_games": ng_c,
                    "n_games_in_play": ng_c,
                    "mean_ratio_arbres_in_play": cand_mean,
                    "n_tables": glob_s["n_tables"],
                    "n_pairs": glob_s["n_pairs"],
                    "mean_delta_ratio": glob_s["mean_delta"],
                    "se_clustered": glob_s["se_clustered"],
                    "ci95_low": glob_s["ci95_low"],
                    "ci95_high": glob_s["ci95_high"],
                    "p_value": glob_s["p_value"],
                    "activations_total": act_c,
                    "activations_per_game": act_pg_c,
                    "low_activation_lt1": bool(act_pg_c < 1.0),
                    "sign_stability_b1_b2_open": assess_sign_stability(bot_s_map),
                    "by_bot_x_n_players": bn_rows,
                }

        holm_c = holm_bonferroni_adjust(p_items_comp, alpha=0.05)
        for tok, h_res in holm_c.items():
            entry = out_comp[tok]
            entry["holm_adjusted_p"] = h_res.get("holm_adjusted_p")
            raw_sig = bool(h_res.get("reject_h0", False))
            entry["raw_significant"] = raw_sig
            entry["significant"] = bool(raw_sig and not entry["low_activation_lt1"])
        return out_comp

    # --- Cas 3 : Campagne mono-variante (sans protocole A/B) -> audit d'activations pur ---
    if not (bool(plan.get("include_full_tile_metrics", False)) or int(plan.get("mode", 0)) >= 4):
        return {}

    out_audit: dict[str, dict[str, Any]] = {}
    for s_id in CANONICAL_30_TILES:
        ng_s, act_s, act_pg_s = _act_rate(slot_act_global.get(s_id))
        if ng_s <= 0:
            continue
        prof = str(base_tile_profiles.get(s_id, "A"))
        out_audit[f"{s_id}:{prof}"] = {
            "slot": s_id,
            "profile": prof,
            "protocol": "ACTIVATION_AUDIT_ONLY",
            "ab_effect_estimable": False,
            "n_games": ng_s,
            "n_games_in_play": ng_s,
            "activations_total": act_s,
            "activations_per_game": act_pg_s,
            "low_activation_lt1": bool(act_pg_s < 1.0),
            "significant": False,
            "note": "Effet causal non estimable sans protocole A/B apparié (ab_tile_protocol: ACTIVE_VS_NEUTRE).",
        }
    return out_audit


def run_pilot_sample_size_estimation(
    manifest: dict[str, Any],
    *,
    pilot_pairs: int = 100,
    target_delta: float = 0.02,
) -> dict[str, Any]:
    """Exécute un pilote local (~100 paires CRN) et estime la taille d'échantillon n = (1,96*sigma/delta)^2."""
    if pilot_pairs < 4:
        raise ValueError(f"pilot_pairs doit être >= 4 (reçu {pilot_pairs})")
    if target_delta <= 0.0:
        raise ValueError(f"target_delta doit être > 0 (reçu {target_delta})")

    pilot_manifest = dict(manifest)
    pilot_manifest["games_per_configuration"] = int(pilot_pairs)
    plan = resolve_manifest_plan(pilot_manifest)
    ref_vid = str(plan["reference_variant_id"])
    variants = [str(v["variant_id"]) for v in plan["profile_variants"]]
    if len(variants) < 2:
        raise ValueError(
            "Le dimensionnement apparié requiert au moins 2 variantes (ex. slot_profile_comparisons ou ab_tile_protocol)."
        )

    records = [_execute_manifest_unit(u) for u in plan["units"]]
    indexed: dict[tuple[str, str, int, str, int, int], dict[str, Any]] = {
        (
            str(r["variant_id"]),
            str(r["bot"]),
            int(r["n_players"]),
            str(r["table_id"]),
            int(r["exp_seed"]),
            int(r["rep_start"]),
        ): r
        for r in records
    }

    estimates: list[dict[str, Any]] = []
    for vid in variants:
        if vid == ref_vid:
            continue
        diffs_by_bn: dict[tuple[str, int], list[float]] = {}
        diffs_all: list[float] = []
        for (v_k, b_k, n_k, t_k, s_k, rs_k), row_v in indexed.items():
            if v_k != vid:
                continue
            row_r = indexed.get((ref_vid, b_k, n_k, t_k, s_k, rs_k))
            if row_r is None:
                continue
            dl = _extract_cell_diffs_pair(row_v, row_r)
            diffs_all.extend(dl)
            diffs_by_bn.setdefault((b_k, n_k), []).extend(dl)

        if len(diffs_all) >= 2:
            entry: dict[str, Any] = {
                "variant_id": vid,
                "reference_variant_id": ref_vid,
                "global": estimate_required_pairs(diffs_all, target_delta=target_delta),
                "by_bot_x_n_players": [
                    {
                        "bot": b_k,
                        "n_players": n_pl,
                        **estimate_required_pairs(
                            diffs_by_bn[(b_k, n_pl)], target_delta=target_delta
                        ),
                    }
                    for (b_k, n_pl) in sorted(diffs_by_bn)
                    if len(diffs_by_bn[(b_k, n_pl)]) >= 2
                ],
            }
            estimates.append(entry)

    return {
        "campaign": str(plan["campaign_name"]),
        "pilot_pairs_requested": int(pilot_pairs),
        "target_delta": float(target_delta),
        "reference_variant_id": ref_vid,
        "estimates": estimates,
    }


def aggregate_campaign_duckdb(
    *,
    manifest: dict[str, Any],
    plan: dict[str, Any],
    shards_dir: Path,
    parquet_path: Path,
    backend: str,
    job_name: str,
    tasks: int,
    job_wall_sec: float,
    run_id: str | None = None,
    gcs_prefix: str | None = None,
    image_uri: str = IMAGE_URI,
) -> tuple[Path, Path, dict[str, Any]]:
    """Agrège les shards JSONL.gz via DuckDB, archive Parquet et écrit le digest auto-portant."""
    campaign_name = str(plan["campaign_name"])
    glob_pattern = (shards_dir / "shard_*.jsonl.gz").as_posix()
    parquet_posix = parquet_path.as_posix()

    con = duckdb.connect(":memory:", config={"threads": 1})
    con.execute(f"CREATE TABLE cells AS SELECT * FROM read_json_auto('{glob_pattern}')")
    con.execute(f"COPY cells TO '{parquet_posix}' (FORMAT PARQUET, COMPRESSION ZSTD)")

    cell_cols = {str(r[0]) for r in con.sql("DESCRIBE cells").fetchall()}
    has_ops_cols = "sum_physical_ops" in cell_cols and "sum_player_decisions" in cell_cols
    ops_select_sql = (
        """
            ROUND(SUM(sum_physical_ops) * 1.0 / SUM(n_games), 3) AS mean_physical_ops,
            ROUND(SUM(sum_player_decisions) * 1.0 / SUM(n_games), 3) AS mean_player_decisions,
        """
        if has_ops_cols
        else """
            NULL AS mean_physical_ops,
            NULL AS mean_player_decisions,
        """
    )
    mid_combat_sql = (
        "ROUND(SUM(sum_mid_combat) * 1.0 / SUM(n_games), 3) AS mean_mid_combat_interrupts,"
        if "sum_mid_combat" in cell_cols
        else "NULL AS mean_mid_combat_interrupts,"
    )
    extra_q_sql_parts: list[str] = []
    if "min_ratio_arbres" in cell_cols:
        extra_q_sql_parts.append("ROUND(MIN(min_ratio_arbres), 4) AS cell_min_ratio,")
    else:
        extra_q_sql_parts.append("NULL AS cell_min_ratio,")
    if "max_ratio_arbres" in cell_cols:
        extra_q_sql_parts.append("ROUND(MAX(max_ratio_arbres), 4) AS cell_max_ratio,")
    else:
        extra_q_sql_parts.append("NULL AS cell_max_ratio,")
    for q_col in ("p10_ratio", "p20_ratio", "p50_ratio", "p90_ratio"):
        if q_col in cell_cols:
            extra_q_sql_parts.append(
                f"ROUND(SUM({q_col} * n_games) / SUM(n_games), 4) AS weighted_{q_col},"
            )
        else:
            extra_q_sql_parts.append(f"NULL AS weighted_{q_col},")
    extra_q_sql = "\n            ".join(extra_q_sql_parts)

    has_reveil_diag_cols = (
        "count_reveil_attempts" in cell_cols and "count_reveil_failures" in cell_cols
    )
    has_gardien_bets_cols = (
        "count_gardien_bets_won" in cell_cols and "count_gardien_bets_lost" in cell_cols
    )
    has_bouclier_col = "count_bouclier_lisiere_saves" in cell_cols
    reveil_diag_sql = (
        (
            """
            CAST(SUM(count_reveil_attempts) AS INTEGER) AS count_reveil_attempts,
            CAST(SUM(count_reveil_failures) AS INTEGER) AS count_reveil_failures,
        """
            if has_reveil_diag_cols
            else """
            0 AS count_reveil_attempts,
            0 AS count_reveil_failures,
        """
        )
        + (
            """
            CAST(SUM(count_gardien_bets_won) AS INTEGER) AS count_gardien_bets_won,
            CAST(SUM(count_gardien_bets_lost) AS INTEGER) AS count_gardien_bets_lost,
        """
            if has_gardien_bets_cols
            else """
            0 AS count_gardien_bets_won,
            0 AS count_gardien_bets_lost,
        """
        )
        + (
            """
            CAST(SUM(count_bouclier_lisiere_saves) AS INTEGER) AS count_bouclier_lisiere_saves,
        """
            if has_bouclier_col
            else """
            0 AS count_bouclier_lisiere_saves,
        """
        )
    )
    has_reve_act_cols = (
        "count_reves_activated" in cell_cols
        and "count_machines_cancelled_by_reve" in cell_cols
        and "count_machines_bypassed_inactive_reve" in cell_cols
    )
    reve_act_sql = (
        """
            CAST(SUM(count_reves_activated) AS INTEGER) AS count_reves_activated,
            CAST(SUM(count_machines_cancelled_by_reve) AS INTEGER) AS count_machines_cancelled_by_reve,
            CAST(SUM(count_machines_bypassed_inactive_reve) AS INTEGER) AS count_machines_bypassed_inactive_reve,
        """
        if has_reve_act_cols
        else """
            0 AS count_reves_activated,
            0 AS count_machines_cancelled_by_reve,
            0 AS count_machines_bypassed_inactive_reve,
        """
    )
    has_audit_metrics_cols = (
        "sum_power_tokens_end_act1" in cell_cols
        and "count_act1_reached" in cell_cols
        and "sum_power_tokens_end_game" in cell_cols
    )
    audit_metrics_sql = (
        """
            CAST(ROUND(COALESCE(SUM(sum_power_tokens_end_act1) * 1.0 / NULLIF(SUM(count_act1_reached), 0), 0.0), 3) AS DOUBLE) AS mean_power_tokens_end_act1,
            CAST(ROUND(SUM(sum_power_tokens_end_game) * 1.0 / SUM(n_games), 3) AS DOUBLE) AS mean_power_tokens_end_game,
        """
        if has_audit_metrics_cols
        else """
            CAST(0.0 AS DOUBLE) AS mean_power_tokens_end_act1,
            CAST(0.0 AS DOUBLE) AS mean_power_tokens_end_game,
        """
    )
    has_n_animaux_col = "n_animaux_sauvages" in cell_cols

    g_stats = _query_dicts(
        con,
        f"""
        SELECT
            CAST(SUM(n_games) AS INTEGER) AS total_games,
            COUNT(DISTINCT task_index) AS n_shards,
            COUNT(*) AS n_cells,
            COUNT(DISTINCT config_id) AS n_configurations,
            ROUND(SUM(sum_arbres) * 1.0 / SUM(n_games), 3) AS mean_score_arbres,
            ROUND(SUM(sum_ratio_arbres) / SUM(n_games), 4) AS mean_ratio_arbres,
            ROUND(SUM(cvar20_ratio * n_games) / SUM(n_games), 4) AS cvar20_ratio,
            ROUND(SUM(sum_tours) * 1.0 / SUM(n_games), 3) AS mean_tours,
            ROUND(SUM(count_tour_8) * 100.0 / SUM(n_games), 2) AS pct_tour_8,
            ROUND(SUM(count_reve_rang_1) * 100.0 / SUM(n_games), 2) AS pct_reve_rang_1,
            ROUND(SUM(count_reveil_gardiens) * 100.0 / SUM(n_games), 2) AS pct_reveil_gardiens,
            {reveil_diag_sql}
            {reve_act_sql}
            {audit_metrics_sql}
            ROUND(SUM(sum_mem_debt) * 1.0 / SUM(n_games), 3) AS mean_mem_debt,
            ROUND(SUM(sum_law_mean) / SUM(n_games), 3) AS mean_active_laws,
            CAST(MAX(max_law_max) AS INTEGER) AS max_active_laws,
            ROUND(SUM(sum_fiddliness) / SUM(n_games), 3) AS mean_fiddliness_ops,
            {ops_select_sql}
            {mid_combat_sql}
            {extra_q_sql}
            ROUND(SUM(sum_cascade_sweeps) * 1.0 / SUM(n_games), 3) AS mean_cascade_sweeps
        FROM cells
        """,
    )[0]

    # Chargement unifié des cellules pour CVaR directe (alpha=0.20 uniforme + bootstrap IC95),
    # dispersion inter-cercles pondérée, différences appariées groupées par table et A/B tuiles.
    opt_cell_cols = (
        ("n_animaux_sauvages", "NULL AS n_animaux_sauvages"),
        ("table_id", "peuples AS table_id"),
        ("peuples", "table_id AS peuples"),
        ("assise_key", "'' AS assise_key"),
        ("composition_key", "'' AS composition_key"),
        ("study_role", "'' AS study_role"),
        ("study_group_id", "'' AS study_group_id"),
        ("active_slots_count", "NULL AS active_slots_count"),
        ("config_id", "-1 AS config_id"),
        ("count_tour_8", "0 AS count_tour_8"),
        ("count_reve_rang_1", "0 AS count_reve_rang_1"),
        ("count_reveil_gardiens", "0 AS count_reveil_gardiens"),
        ("compared_slots_json", "'{}' AS compared_slots_json"),
        ("exp_seed", "0 AS exp_seed"),
        ("rep_start", "0 AS rep_start"),
        ("ratio_bp_counts_json", "NULL AS ratio_bp_counts_json"),
        ("comm4_bp_counts_json", "NULL AS comm4_bp_counts_json"),
        ("rep_ratios_bp_json", "NULL AS rep_ratios_bp_json"),
        ("tile_activations_json", "NULL AS tile_activations_json"),
        ("decision_dilemmas_json", "NULL AS decision_dilemmas_json"),
        ("remarkable_bookmarks_json", "NULL AS remarkable_bookmarks_json"),
        ("agency_study_json", "NULL AS agency_study_json"),
        ("coordination_study_json", "NULL AS coordination_study_json"),
        ("referentiel_v90_json", "NULL AS referentiel_v90_json"),
        ("sum_arbres", "0 AS sum_arbres"),
        ("sum_arbres_communs", "0 AS sum_arbres_communs"),
        ("sum_ratio_arbres_communs", "NULL AS sum_ratio_arbres_communs"),
        ("sum_physical_ops", "0 AS sum_physical_ops"),
        ("sum_player_decisions", "0 AS sum_player_decisions"),
        ("sum_fiddliness", "0.0 AS sum_fiddliness"),
        ("sum_tours", "0 AS sum_tours"),
        ("profil_piste", "'P5_12233' AS profil_piste"),
        ("rules_preset", "'V9_0' AS rules_preset"),
        ("continue_after_early_victory", "0 AS continue_after_early_victory"),
        ("dual_horizon_enabled", "0 AS dual_horizon_enabled"),
        ("count_arbres_pos", "0 AS count_arbres_pos"),
        ("count_continued_games", "0 AS count_continued_games"),
        ("sum_t8h_arbres", "0 AS sum_t8h_arbres"),
        ("sum_t8h_ratio_arbres", "0.0 AS sum_t8h_ratio_arbres"),
        ("sum_sq_t8h_ratio_arbres", "0.0 AS sum_sq_t8h_ratio_arbres"),
        ("t8h_cvar20_ratio", "0.0 AS t8h_cvar20_ratio"),
        ("count_t8h_arbres_pos", "0 AS count_t8h_arbres_pos"),
        ("t8h_ratio_bp_counts_json", "NULL AS t8h_ratio_bp_counts_json"),
        ("t8h_comm4_bp_counts_json", "NULL AS t8h_comm4_bp_counts_json"),
        ("t8h_rep_ratios_bp_json", "NULL AS t8h_rep_ratios_bp_json"),
        ("sum_t8h_arbres_communs", "0 AS sum_t8h_arbres_communs"),
        ("sum_t8h_ratio_arbres_communs", "0.0 AS sum_t8h_ratio_arbres_communs"),
        ("sum_t8h_tours", "0 AS sum_t8h_tours"),
        ("sum_t8h_physical_ops", "0 AS sum_t8h_physical_ops"),
        ("sum_t8h_player_decisions", "0 AS sum_t8h_player_decisions"),
        ("sum_t8h_fiddliness", "0.0 AS sum_t8h_fiddliness"),
        ("sum_t8h_repousse_arbres", "0 AS sum_t8h_repousse_arbres"),
        ("sum_t8h_continued_edited_ratio", "0.0 AS sum_t8h_continued_edited_ratio"),
        ("sum_t8h_continued_turn8_ratio", "0.0 AS sum_t8h_continued_turn8_ratio"),
        ("has_insectes", "0 AS has_insectes"),
        ("n_peuples_oniriques", "NULL AS n_peuples_oniriques"),
    )
    opt_select_sql = ",\n            ".join(
        col if col in cell_cols else fallback for col, fallback in opt_cell_cols
    )
    cell_table_rows = _query_dicts(
        con,
        f"""
        SELECT
            mode,
            bot,
            n_players,
            variant_id,
            n_games,
            sum_ratio_arbres,
            {opt_select_sql},
            sum_ratio_arbres * 1.0 / n_games AS table_mean_ratio
        FROM cells
        WHERE n_games > 0
        """,
    )
    all_table_ratios: list[float] = []
    ratios_by_mode: dict[tuple[int, str], list[float]] = {}
    ratios_by_n: dict[int, list[float]] = {}
    ratios_by_variant: dict[str, list[float]] = {}
    ratios_by_n_animaux: dict[int, list[float]] = {}
    ratios_by_variant_n: dict[tuple[str, int], list[float]] = {}
    ratios_by_variant_bot_n: dict[tuple[str, str, int], list[float]] = {}
    ratios_by_variant_animaux: dict[tuple[str, int], list[float]] = {}
    for tr in cell_table_rows:
        mr_t = float(tr["table_mean_ratio"])
        v_id_t = str(tr["variant_id"])
        bot_t = str(tr["bot"])
        n_pl_t = int(tr["n_players"])
        all_table_ratios.append(mr_t)
        ratios_by_mode.setdefault((int(tr["mode"]), bot_t), []).append(mr_t)
        ratios_by_n.setdefault(n_pl_t, []).append(mr_t)
        ratios_by_variant.setdefault(v_id_t, []).append(mr_t)
        ratios_by_variant_n.setdefault((v_id_t, n_pl_t), []).append(mr_t)
        ratios_by_variant_bot_n.setdefault((v_id_t, bot_t, n_pl_t), []).append(mr_t)
        if tr.get("n_animaux_sauvages") is not None:
            na_t = int(tr["n_animaux_sauvages"])
            ratios_by_n_animaux.setdefault(na_t, []).append(mr_t)
            ratios_by_variant_animaux.setdefault((v_id_t, na_t), []).append(mr_t)

    global_table_cvar20 = _cvar_bottom_values(all_table_ratios, 0.20)
    campaign_seed = int(manifest.get("seed", plan.get("exp_seed", 20261201)))
    cvar_boot = _build_stratified_cvar_bootstrap(
        cell_table_rows, alpha=0.20, n_boot=300, seed=campaign_seed
    )

    def _apply_direct_cvar(row: dict[str, Any], boot_info: dict[str, Any] | None) -> None:
        if boot_info is not None:
            row["cvar20_ratio"] = boot_info["cvar"]
            row["game_cvar20_ratio"] = boot_info["cvar"]
            row["cvar20_ci95_low"] = boot_info["ci95_low"]
            row["cvar20_ci95_high"] = boot_info["ci95_high"]

    task_rows = _query_dicts(
        con,
        """
        SELECT
            task_index,
            MAX(task_games) AS games,
            MAX(task_wall_sec) AS compute_sec,
            MAX(task_games_per_sec) AS games_per_sec
        FROM cells
        GROUP BY task_index
        ORDER BY task_index
        """,
    )
    total_games = int(g_stats["total_games"])
    max_compute_sec = max((float(r["compute_sec"]) for r in task_rows), default=0.0)
    sum_worker_gps = round(sum(float(r["games_per_sec"]) for r in task_rows), 1)
    eff_gps = round(total_games / max_compute_sec, 1) if max_compute_sec > 0 else 0.0

    by_mode = _query_dicts(
        con,
        f"""
        SELECT
            mode,
            bot,
            CAST(SUM(n_games) AS INTEGER) AS n_games,
            ROUND(SUM(sum_arbres) * 1.0 / SUM(n_games), 3) AS mean_score_arbres,
            ROUND(SUM(sum_ratio_arbres) / SUM(n_games), 4) AS mean_ratio_arbres,
            ROUND(SUM(cvar20_ratio * n_games) / SUM(n_games), 4) AS cvar20_ratio,
            ROUND(SUM(sum_tours) * 1.0 / SUM(n_games), 3) AS mean_tours,
            ROUND(SUM(count_tour_8) * 100.0 / SUM(n_games), 2) AS pct_tour_8,
            ROUND(SUM(count_reve_rang_1) * 100.0 / SUM(n_games), 2) AS pct_reve_rang_1,
            {reveil_diag_sql}
            {audit_metrics_sql}
            ROUND(SUM(count_reveil_gardiens) * 100.0 / SUM(n_games), 2) AS pct_reveil_gardiens
        FROM cells
        GROUP BY mode, bot
        ORDER BY mode, bot
        """,
    )
    for row in by_mode:
        m_key = (int(row["mode"]), str(row["bot"]))
        row["table_cvar20_ratio"] = _cvar_bottom_values(ratios_by_mode.get(m_key, []), 0.20)
        if cvar_boot.get("has_hist"):
            _apply_direct_cvar(row, cvar_boot["by_mode"].get(m_key))

    by_n_players = _query_dicts(
        con,
        f"""
        SELECT
            n_players,
            CAST(SUM(n_games) AS INTEGER) AS n_games,
            ROUND(SUM(sum_arbres) * 1.0 / SUM(n_games), 3) AS mean_score_arbres,
            ROUND(SUM(sum_ratio_arbres) / SUM(n_games), 4) AS mean_ratio_arbres,
            ROUND(SUM(cvar20_ratio * n_games) / SUM(n_games), 4) AS cvar20_ratio,
            ROUND(SUM(sum_tours) * 1.0 / SUM(n_games), 3) AS mean_tours,
            ROUND(SUM(count_tour_8) * 100.0 / SUM(n_games), 2) AS pct_tour_8,
            ROUND(SUM(count_reve_rang_1) * 100.0 / SUM(n_games), 2) AS pct_reve_rang_1,
            {reveil_diag_sql}
            {audit_metrics_sql}
            ROUND(SUM(count_reveil_gardiens) * 100.0 / SUM(n_games), 2) AS pct_reveil_gardiens
        FROM cells
        GROUP BY n_players
        ORDER BY n_players
        """,
    )
    for row in by_n_players:
        n_key = int(row["n_players"])
        row["table_cvar20_ratio"] = _cvar_bottom_values(ratios_by_n.get(n_key, []), 0.20)
        if cvar_boot.get("has_hist"):
            _apply_direct_cvar(row, cvar_boot["by_n"].get(n_key))

    by_n_animaux_sauvages: list[dict[str, Any]] = []
    if has_n_animaux_col:
        by_n_animaux_sauvages = _query_dicts(
            con,
            f"""
            SELECT
                n_animaux_sauvages,
                CAST(SUM(n_games) AS INTEGER) AS n_games,
                ROUND(SUM(sum_arbres) * 1.0 / SUM(n_games), 3) AS mean_score_arbres,
                ROUND(SUM(sum_ratio_arbres) / SUM(n_games), 4) AS mean_ratio_arbres,
                ROUND(SUM(cvar20_ratio * n_games) / SUM(n_games), 4) AS cvar20_ratio,
                ROUND(SUM(sum_tours) * 1.0 / SUM(n_games), 3) AS mean_tours,
                ROUND(SUM(count_tour_8) * 100.0 / SUM(n_games), 2) AS pct_tour_8,
                ROUND(SUM(count_reve_rang_1) * 100.0 / SUM(n_games), 2) AS pct_reve_rang_1,
                {reveil_diag_sql}
                ROUND(SUM(count_reveil_gardiens) * 100.0 / SUM(n_games), 2) AS pct_reveil_gardiens
            FROM cells
            GROUP BY n_animaux_sauvages
            ORDER BY n_animaux_sauvages
            """,
        )
        for row in by_n_animaux_sauvages:
            a_key = int(row["n_animaux_sauvages"])
            row["table_cvar20_ratio"] = _cvar_bottom_values(ratios_by_n_animaux.get(a_key, []), 0.20)
            if cvar_boot.get("has_hist"):
                _apply_direct_cvar(row, cvar_boot["by_anim"].get(a_key))

    by_variant = _query_dicts(
        con,
        f"""
        SELECT
            variant_id,
            compared_slots_json,
            CAST(SUM(n_games) AS INTEGER) AS n_games,
            ROUND(SUM(sum_arbres) * 1.0 / SUM(n_games), 3) AS mean_score_arbres,
            ROUND(SUM(sum_ratio_arbres) / SUM(n_games), 4) AS mean_ratio_arbres,
            ROUND(SUM(cvar20_ratio * n_games) / SUM(n_games), 4) AS cvar20_ratio,
            ROUND(SUM(sum_tours) * 1.0 / SUM(n_games), 3) AS mean_tours,
            ROUND(SUM(count_tour_8) * 100.0 / SUM(n_games), 2) AS pct_tour_8,
            ROUND(SUM(count_reve_rang_1) * 100.0 / SUM(n_games), 2) AS pct_reve_rang_1,
            {reveil_diag_sql}
            {reve_act_sql}
            ROUND(SUM(count_reveil_gardiens) * 100.0 / SUM(n_games), 2) AS pct_reveil_gardiens
        FROM cells
        GROUP BY variant_id, compared_slots_json
        ORDER BY mean_ratio_arbres DESC, variant_id ASC
        """,
    )
    for row in by_variant:
        v_key = str(row["variant_id"])
        row["table_cvar20_ratio"] = _cvar_bottom_values(ratios_by_variant.get(v_key, []), 0.20)
        if cvar_boot.get("has_hist"):
            _apply_direct_cvar(row, cvar_boot["by_variant"].get(v_key))

    by_variant_x_n_players = _query_dicts(
        con,
        f"""
        SELECT
            variant_id,
            n_players,
            CAST(SUM(n_games) AS INTEGER) AS n_games,
            ROUND(SUM(sum_arbres) * 1.0 / SUM(n_games), 3) AS mean_score_arbres,
            ROUND(SUM(sum_ratio_arbres) / SUM(n_games), 4) AS mean_ratio_arbres,
            ROUND(SUM(cvar20_ratio * n_games) / SUM(n_games), 4) AS cvar20_ratio,
            ROUND(SUM(sum_tours) * 1.0 / SUM(n_games), 3) AS mean_tours,
            ROUND(SUM(count_tour_8) * 100.0 / SUM(n_games), 2) AS pct_tour_8,
            ROUND(SUM(count_reve_rang_1) * 100.0 / SUM(n_games), 2) AS pct_reve_rang_1,
            {reveil_diag_sql}
            {reve_act_sql}
            ROUND(SUM(count_reveil_gardiens) * 100.0 / SUM(n_games), 2) AS pct_reveil_gardiens
        FROM cells
        GROUP BY variant_id, n_players
        ORDER BY variant_id ASC, n_players ASC
        """,
    )
    for row in by_variant_x_n_players:
        vn_key = (str(row["variant_id"]), int(row["n_players"]))
        row["table_cvar20_ratio"] = _cvar_bottom_values(ratios_by_variant_n.get(vn_key, []), 0.20)
        if cvar_boot.get("has_hist"):
            _apply_direct_cvar(row, cvar_boot["by_variant_n"].get(vn_key))

    by_variant_x_bot_x_n_players = _query_dicts(
        con,
        f"""
        SELECT
            variant_id,
            bot,
            n_players,
            CAST(SUM(n_games) AS INTEGER) AS n_games,
            ROUND(SUM(sum_arbres) * 1.0 / SUM(n_games), 3) AS mean_score_arbres,
            ROUND(SUM(sum_ratio_arbres) / SUM(n_games), 4) AS mean_ratio_arbres,
            ROUND(SUM(cvar20_ratio * n_games) / SUM(n_games), 4) AS cvar20_ratio,
            ROUND(SUM(sum_tours) * 1.0 / SUM(n_games), 3) AS mean_tours,
            ROUND(SUM(count_tour_8) * 100.0 / SUM(n_games), 2) AS pct_tour_8,
            ROUND(SUM(count_reve_rang_1) * 100.0 / SUM(n_games), 2) AS pct_reve_rang_1,
            {reveil_diag_sql}
            {reve_act_sql}
            {audit_metrics_sql}
            ROUND(SUM(count_reveil_gardiens) * 100.0 / SUM(n_games), 2) AS pct_reveil_gardiens
        FROM cells
        GROUP BY variant_id, bot, n_players
        ORDER BY variant_id ASC, bot ASC, n_players ASC
        """,
    )
    for row in by_variant_x_bot_x_n_players:
        vbn_key = (str(row["variant_id"]), str(row["bot"]), int(row["n_players"]))
        row["table_cvar20_ratio"] = _cvar_bottom_values(ratios_by_variant_bot_n.get(vbn_key, []), 0.20)
        if cvar_boot.get("has_hist"):
            _apply_direct_cvar(row, cvar_boot["by_vbn"].get(vbn_key))

    by_variant_x_n_animaux_sauvages: list[dict[str, Any]] = []
    if has_n_animaux_col:
        by_variant_x_n_animaux_sauvages = _query_dicts(
            con,
            f"""
            SELECT
                variant_id,
                n_animaux_sauvages,
                CAST(SUM(n_games) AS INTEGER) AS n_games,
                ROUND(SUM(sum_arbres) * 1.0 / SUM(n_games), 3) AS mean_score_arbres,
                ROUND(SUM(sum_ratio_arbres) / SUM(n_games), 4) AS mean_ratio_arbres,
                ROUND(SUM(cvar20_ratio * n_games) / SUM(n_games), 4) AS cvar20_ratio,
                ROUND(SUM(sum_tours) * 1.0 / SUM(n_games), 3) AS mean_tours,
                ROUND(SUM(count_tour_8) * 100.0 / SUM(n_games), 2) AS pct_tour_8,
                ROUND(SUM(count_reve_rang_1) * 100.0 / SUM(n_games), 2) AS pct_reve_rang_1,
                {reveil_diag_sql}
                {reve_act_sql}
                ROUND(SUM(count_reveil_gardiens) * 100.0 / SUM(n_games), 2) AS pct_reveil_gardiens
            FROM cells
            GROUP BY variant_id, n_animaux_sauvages
            ORDER BY variant_id ASC, n_animaux_sauvages ASC
            """,
        )
        for row in by_variant_x_n_animaux_sauvages:
            va_key = (str(row["variant_id"]), int(row["n_animaux_sauvages"]))
            row["table_cvar20_ratio"] = _cvar_bottom_values(
                ratios_by_variant_animaux.get(va_key, []), 0.20
            )
            if cvar_boot.get("has_hist"):
                _apply_direct_cvar(row, cvar_boot["by_variant_anim"].get(va_key))

    # Protocole A/B apparié par tuile (remplace l'ancien tile_metrics confondu avec N et co-lisières)
    base_tile_profiles_plan: dict[str, str] = dict(plan.get("base_tile_profiles", {}))
    tile_metrics = _build_paired_ab_tile_metrics(cell_table_rows, plan=plan)

    by_variant_clean = [
        {k: v for k, v in row.items() if k != "compared_slots_json"}
        for row in by_variant[:24]
    ]

    tested_tiles: tuple[tuple[str, str], ...] = tuple(plan["tested_tiles"])
    varying_tiles: tuple[tuple[str, str], ...] = tuple(plan.get("varying_tiles", ()))
    generated_at = datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ")

    # Quantiles inter-tables + quantiles intra-cellules disponibles dans DuckDB
    quantiles_block: dict[str, Any] = {
        "min_ratio_arbres": _quantile_values(all_table_ratios, 0.0),
        "p10_ratio": _quantile_values(all_table_ratios, 0.10),
        "p20_ratio": _quantile_values(all_table_ratios, 0.20),
        "p50_ratio": _quantile_values(all_table_ratios, 0.50),
        "p90_ratio": _quantile_values(all_table_ratios, 0.90),
        "max_ratio_arbres": _quantile_values(all_table_ratios, 1.0),
    }
    for q_key in (
        "cell_min_ratio",
        "cell_max_ratio",
        "weighted_p10_ratio",
        "weighted_p20_ratio",
        "weighted_p50_ratio",
        "weighted_p90_ratio",
    ):
        if g_stats.get(q_key) is not None:
            quantiles_block[q_key] = float(g_stats[q_key])

    # Dispersion inter-cercles pondérée par n_games (unifiée avec totals.mean_ratio_arbres,
    # et explicitement marquée non estimable lorsqu'un seul cercle a été exécuté)
    inter_block_intervals, circle_dispersion, circle_ci_by_variant = (
        _build_weighted_circle_dispersion(cell_table_rows)
    )

    # Différences appariées + IC 95 % groupés par table, correction Holm et stabilité panel B1/B2/B2_OPEN
    ref_vid_plan = str(plan.get("reference_variant_id") or "BASE")
    paired_comparisons = _build_paired_comparisons_block(
        cell_table_rows,
        reference_variant_id=ref_vid_plan,
        by_variant_rows=by_variant,
        circle_ci_by_variant=circle_ci_by_variant,
    )

    # CVaR_20% exact sur les parties individuelles (alpha=0.20 uniforme) + IC 95 % bootstrap
    global_cvar_boot: dict[str, Any] | None = (
        cvar_boot["global"] if cvar_boot.get("has_hist") else None
    )
    exact_game_cvar20: float | None = (
        float(global_cvar_boot["cvar"]) if global_cvar_boot is not None else None
    )
    game_cvar20_by_vbn: dict[tuple[str, str, int], float] = (
        {kv: float(bv["cvar"]) for kv, bv in cvar_boot["by_vbn"].items()}
        if cvar_boot.get("has_hist")
        else {}
    )


    execution_meta: dict[str, Any] = {
        "backend": backend,
        "region": REGION,
        "job_name": job_name,
        "image": image_uri,
        "tasks": tasks,
        "seed": campaign_seed,
        "job_wall_sec": round(job_wall_sec, 3),
        "max_worker_compute_sec": round(max_compute_sec, 3),
        "sum_worker_games_per_sec": sum_worker_gps,
        "effective_cluster_games_per_sec": eff_gps,
    }
    if run_id is not None:
        execution_meta["run_id"] = run_id
    if gcs_prefix is not None:
        execution_meta["gcs_prefix"] = gcs_prefix

    telemetry_block: dict[str, Any] = {
        "mean_mem_debt": g_stats["mean_mem_debt"],
        "mean_active_laws": g_stats["mean_active_laws"],
        "max_active_laws": g_stats["max_active_laws"],
        "mean_fiddliness_ops": g_stats["mean_fiddliness_ops"],
        "mean_cascade_sweeps": g_stats["mean_cascade_sweeps"],
    }
    if g_stats["mean_physical_ops"] is not None:
        telemetry_block["mean_physical_ops"] = g_stats["mean_physical_ops"]
    if g_stats["mean_player_decisions"] is not None:
        telemetry_block["mean_player_decisions"] = g_stats["mean_player_decisions"]
    if g_stats.get("mean_mid_combat_interrupts") is not None:
        telemetry_block["mean_mid_combat_interrupts"] = g_stats["mean_mid_combat_interrupts"]

    pct_eff_global = round(
        max(
            0.0,
            100.0
            - float(g_stats["pct_tour_8"] or 0.0)
            - float(g_stats["pct_reve_rang_1"] or 0.0)
            - float(g_stats["pct_reveil_gardiens"] or 0.0),
        ),
        2,
    )
    by_bot_dict: dict[str, dict[str, Any]] = {}
    for row_bm in by_mode:
        b_k = str(row_bm["bot"]).upper()
        p_t8_b = float(row_bm.get("pct_tour_8") or 0.0)
        p_som_b = float(row_bm.get("pct_reve_rang_1") or 0.0)
        p_ev_b = float(row_bm.get("pct_reveil_gardiens") or 0.0)
        by_bot_dict[b_k] = {
            "n_games": int(row_bm["n_games"]),
            "mean_ratio_arbres": float(row_bm["mean_ratio_arbres"]),
            "cvar20_ratio": float(row_bm["cvar20_ratio"]),
            "mean_tours": float(row_bm["mean_tours"]),
            "pct_tour_8": p_t8_b,
            "pct_reve_rang_1": p_som_b,
            "pct_reveil_gardiens": p_ev_b,
            "pct_effondrement": round(max(0.0, 100.0 - p_t8_b - p_som_b - p_ev_b), 2),
        }

    plan_summary: dict[str, Any] = {
        "mode": int(plan.get("mode", manifest.get("mode", 4))),
        "table_selection": str(plan.get("table_selection", "BALANCED_CIRCLES")),
        "player_counts": list(plan.get("player_counts", ())),
        "bots": list(plan.get("bots", ())),
        "bot": str(plan.get("bot", "")),
        "base_bundle_id": str(plan.get("base_bundle_id", "STANDARD_A")),
    }
    if plan.get("profil_piste") and plan.get("profil_piste") != "P5_12233":
        plan_summary["profil_piste"] = str(plan["profil_piste"])
    if len(plan.get("profil_pistes") or ()) > 1:
        plan_summary["profil_pistes"] = list(plan["profil_pistes"])
    if plan.get("rules_preset"):
        plan_summary["rules_preset"] = str(plan["rules_preset"])
    if plan.get("continue_after_early_victory"):
        plan_summary["continue_after_early_victory"] = True

    try:
        parquet_rel_str = parquet_path.resolve().relative_to(ROOT.resolve()).as_posix()
    except ValueError:
        parquet_rel_str = parquet_path.as_posix()

    digest_payload: dict[str, Any] = {
        "campaign": campaign_name,
        "description": str(manifest.get("description", "")).strip(),
        "generated_at_utc": generated_at,
        "plan": plan_summary,
        "execution": execution_meta,
        "totals": {
            "total_games": total_games,
            "n_shards": int(g_stats["n_shards"]),
            "n_cells": int(g_stats["n_cells"]),
            "n_configurations": int(g_stats["n_configurations"]),
            "mean_score_arbres": g_stats["mean_score_arbres"],
            "mean_ratio_arbres": g_stats["mean_ratio_arbres"],
            "cvar20_ratio": exact_game_cvar20 if exact_game_cvar20 is not None else g_stats["cvar20_ratio"],
            "game_cvar20_ratio": exact_game_cvar20 if exact_game_cvar20 is not None else g_stats["cvar20_ratio"],
            "cvar20_ci95_low": global_cvar_boot["ci95_low"] if global_cvar_boot is not None else None,
            "cvar20_ci95_high": global_cvar_boot["ci95_high"] if global_cvar_boot is not None else None,
            "cvar20_bootstrap_level": (
                global_cvar_boot["bootstrap_level"] if global_cvar_boot is not None else "unavailable"
            ),
            "table_cvar20_ratio": global_table_cvar20,
            "mean_tours": g_stats["mean_tours"],
            "pct_tour_8": g_stats["pct_tour_8"],
            "pct_reve_rang_1": g_stats["pct_reve_rang_1"],
            "pct_reveil_gardiens": g_stats["pct_reveil_gardiens"],
            "pct_effondrement": pct_eff_global,
            "count_reveil_attempts": int(g_stats["count_reveil_attempts"]),
            "count_reveil_failures": int(g_stats["count_reveil_failures"]),
            "count_gardien_bets_won": int(g_stats["count_gardien_bets_won"]),
            "count_gardien_bets_lost": int(g_stats["count_gardien_bets_lost"]),
            "count_bouclier_lisiere_saves": int(g_stats["count_bouclier_lisiere_saves"]),
            "count_reves_activated": int(g_stats["count_reves_activated"]),
            "count_machines_cancelled_by_reve": int(g_stats["count_machines_cancelled_by_reve"]),
            "count_machines_bypassed_inactive_reve": int(
                g_stats["count_machines_bypassed_inactive_reve"]
            ),
            "mean_power_tokens_end_act1": float(g_stats["mean_power_tokens_end_act1"] or 0.0),
            "mean_power_tokens_end_game": float(g_stats["mean_power_tokens_end_game"] or 0.0),
            "tested_tiles": [f"{s}:{p}" for s, p in tested_tiles],
            "parquet_archive": parquet_rel_str,
        },
        "quantiles": quantiles_block,
        "inter_block_intervals": inter_block_intervals,
        "circle_dispersion": circle_dispersion,
        "telemetry": telemetry_block,
        "by_bot": by_bot_dict,
        "by_mode": by_mode,
        "by_n_players": by_n_players,
        "by_variant": by_variant_clean,
        "by_variant_x_n_players": by_variant_x_n_players,
        "tile_metrics": tile_metrics,
    }
    dual_horizon_block = _build_dual_horizon_block(
        cell_table_rows,
        reference_variant_id=ref_vid_plan,
        seed=campaign_seed,
    )
    if dual_horizon_block is not None:
        digest_payload["dual_horizon"] = dual_horizon_block
    if paired_comparisons is not None:
        digest_payload["paired_comparisons"] = paired_comparisons
    if int(plan.get("mode", 0)) >= 3 or varying_tiles:
        digest_payload["mode4_catalog"] = {
            "base_bundle_id": str(plan.get("base_bundle_id", "STANDARD_A")),
            "n_resolved_slots": len(base_tile_profiles_plan) if base_tile_profiles_plan else 30,
            "resolved_30_slots_sha256": str(plan.get("resolved_30_slots_sha256", "")),
        }
    if len(by_mode) > 1 or int(plan.get("mode", 0)) == 2:
        digest_payload["by_variant_x_bot_x_n_players"] = by_variant_x_bot_x_n_players
    if by_n_animaux_sauvages:
        digest_payload["by_n_animaux_sauvages"] = by_n_animaux_sauvages
    if by_variant_x_n_animaux_sauvages:
        digest_payload["by_variant_x_n_animaux_sauvages"] = by_variant_x_n_animaux_sauvages
    defense_attr_block = _build_defense_attribution_block(con, cell_cols, total_games)
    if defense_attr_block is not None:
        digest_payload["defense_attribution"] = defense_attr_block

    # Blocs analytiques v6.4 : Étude modulaire Tuiles à blanc, 197 Assises, Audit B3, Ockham v6.4 & Traces remarquables
    modular_study_block = build_modular_study_block(cell_table_rows, plan)
    if modular_study_block is not None:
        digest_payload["modular_study"] = modular_study_block

    assises_197_block = build_assises_197_summary(cell_table_rows)
    if assises_197_block is not None:
        digest_payload["assises_197_summary"] = assises_197_block

    variant_tile_profiles_map: dict[str, tuple[tuple[str, str], ...]] = {
        str(v["variant_id"]): tuple(sorted(dict(v.get("tile_profiles") or {}).items()))
        for v in plan.get("profile_variants", ())
    }
    b3_audit_block, b3_outlier_bm = build_b3_degenerate_audit(
        cell_table_rows,
        variant_tile_profiles_map=variant_tile_profiles_map,
    )
    if b3_audit_block.get("enabled"):
        digest_payload["b3_degenerate_audit"] = b3_audit_block

    # Les 5 blocs analytiques détaillés d'audit du socle (acceptance, sommeil_temporality,
    # furtivite_metrics, ockham_razor) sont émis pour toute campagne Mode 2
    # ou multi-bots (ou si explicitement demandé via `include_audit_blocks: true`).
    emit_audit = (
        int(plan.get("mode", 0)) == 2
        or len(by_mode) > 1
        or bool(manifest.get("include_audit_blocks", False))
    )
    if emit_audit:
        acceptance_block = _build_acceptance_block(con, cell_cols, game_cvar20_by_vbn)
        if acceptance_block is not None:
            digest_payload["acceptance"] = acceptance_block
        sommeil_temp_block = _build_sommeil_temporality_block(con, cell_cols)
        if sommeil_temp_block is not None:
            digest_payload["sommeil_temporality"] = sommeil_temp_block

    ockham_decision_block = build_ockham_decision_audit_from_rows(cell_table_rows)
    if ockham_decision_block is not None:
        ock_container = digest_payload.setdefault("ockham_razor", {})
        ock_container["decision_audit"] = ockham_decision_block

    agency_block = summarize_agency_study_from_rows(cell_table_rows)
    if agency_block is not None:
        digest_payload["strategic_agency"] = agency_block

    coord_block = summarize_coordination_study_from_db_rows(cell_table_rows)
    if coord_block is not None:
        digest_payload["paravent_coordination"] = coord_block

    ref80_block = summarize_referentiel_v90_from_db_rows(cell_table_rows)
    if ref80_block:
        digest_payload["referentiel_v90"] = ref80_block

    traces_cfg = plan.get("extract_remarkable_traces") or {}
    if isinstance(traces_cfg, dict) and traces_cfg.get("enabled"):
        max_tr = int(traces_cfg.get("max_games", 8))
        traces_dir = _resolve_traces_dir()
        custom_tr = traces_cfg.get("output_path")
        trace_out_path = (
            (ROOT / str(custom_tr))
            if custom_tr
            else (traces_dir / f"traces_{campaign_name}.jsonl")
        )
        tr_meta: dict[str, Any] | None = None
        if coord_block is not None and coord_block.get("remarkable_twin_bookmarks"):
            c_cfg_d = coord_block.get("study_config") or {}
            tr_meta = extract_twin_coordination_traces_jsonl(
                coord_block["remarkable_twin_bookmarks"],
                output_path=trace_out_path,
                campaign_name=campaign_name,
                max_groups=int(c_cfg_d.get("max_twin_groups", max(1, max_tr // 4))),
                gardien_reve_rollouts=int(c_cfg_d.get("gardien_reve_rollouts", 8)),
            )
            dossier_md_path = _resolve_rapports_dir() / f"dossier_parties_temoins_{campaign_name}.md"
            dossier_md_path.parent.mkdir(parents=True, exist_ok=True)
            try:
                rel_tr_tmp = trace_out_path.resolve().relative_to(ROOT.resolve()).as_posix()
            except ValueError:
                rel_tr_tmp = trace_out_path.as_posix()
            tr_meta["path"] = rel_tr_tmp
            dossier_md_text = render_twin_witness_dossier_markdown(
                tr_meta,
                coord_block,
                campaign_name=campaign_name,
            )
            dossier_md_path.write_text(dossier_md_text, encoding="utf-8", newline="\n")
            try:
                rel_dossier = dossier_md_path.resolve().relative_to(ROOT.resolve()).as_posix()
            except ValueError:
                rel_dossier = dossier_md_path.as_posix()
            tr_meta["dossier_markdown_path"] = rel_dossier
            digest_payload["twin_coordination_traces"] = tr_meta
        elif agency_block is not None and agency_block.get("remarkable_twin_bookmarks"):
            tr_meta = extract_remarkable_agency_twins_jsonl(
                agency_block["remarkable_twin_bookmarks"],
                output_path=trace_out_path,
                campaign_name=campaign_name,
                max_pairs=max(1, max_tr // 2),
            )
        else:
            extra_bms = [b3_outlier_bm] if b3_outlier_bm is not None else None
            bookmarks = collect_remarkable_bookmarks_from_rows(
                cell_table_rows,
                extra_bookmarks=extra_bms,
                max_games=max_tr,
            )
            if bookmarks:
                b3_kw = plan.get("b3_config") if isinstance(plan.get("b3_config"), dict) else None
                tr_meta = extract_remarkable_traces_jsonl(
                    bookmarks,
                    output_path=trace_out_path,
                    campaign_name=campaign_name,
                    b3_kwargs=b3_kw,
                )
        if tr_meta is not None:
            try:
                rel_tr = trace_out_path.resolve().relative_to(ROOT.resolve()).as_posix()
            except ValueError:
                rel_tr = trace_out_path.as_posix()
            tr_meta["path"] = rel_tr
            tr_meta["traces_jsonl_path"] = rel_tr
            digest_payload["remarkable_traces"] = tr_meta
            if coord_block is not None and isinstance(digest_payload.get("twin_coordination_traces"), dict):
                digest_payload["twin_coordination_traces"]["path"] = rel_tr
            digest_payload["traces_jsonl_path"] = rel_tr

    # Alertes automatiques d'équilibrage & résumé exécutif (0 € LLM)
    alerts = generate_balancing_alerts(digest_payload)
    digest_payload["alerts"] = alerts
    n_danger = sum(1 for a in alerts if a.get("level") == "danger")
    n_warn = sum(1 for a in alerts if a.get("level") == "warn")
    n_info = sum(1 for a in alerts if a.get("level") == "info")
    digest_payload["executive_summary"] = {
        "campaign": campaign_name,
        "verdict": "ACTION_REQUISE" if n_danger > 0 else ("A_SURVEILLER" if n_warn > 0 else "SAIN"),
        "alerts_counts": {"danger": n_danger, "warn": n_warn, "info": n_info},
        "total_games": total_games,
        "mean_ratio_arbres": g_stats["mean_ratio_arbres"],
        "cvar20_ratio": exact_game_cvar20 if exact_game_cvar20 is not None else g_stats["cvar20_ratio"],
        "top_alerts": [a["text"] for a in alerts[:6]],
    }

    digest_path, prompt_path, final_digest = write_digest_and_prompt_files(
        campaign_name,
        digest_payload,
        tested_tiles=tested_tiles,
        varying_tiles=varying_tiles if varying_tiles else None,
        digests_dir=_resolve_data_digests_dir(),
        legacy_data_copy=False,
        warn_budget=False,
    )

    print(f"\n=== SYNTHÈSE DUCKDB — {campaign_name} ({total_games} parties) ===")
    vbn_cvar_rows = [
        (
            int(r["n_players"]),
            str(r["bot"]),
            str(r["variant_id"]),
            float(r["cvar20_ratio"]) if r.get("cvar20_ratio") is not None else None,
        )
        for r in by_variant_x_bot_x_n_players
    ]
    con.execute(
        "CREATE OR REPLACE TEMP TABLE _vbn_exact_cvar (n_players INTEGER, bot VARCHAR, variant_id VARCHAR, exact_cvar20 DOUBLE)"
    )
    if vbn_cvar_rows:
        con.executemany(
            "INSERT INTO _vbn_exact_cvar VALUES (?, ?, ?, ?)",
            vbn_cvar_rows,
        )
    con.sql(
        """
        SELECT
            c.n_players AS N,
            c.bot,
            c.variant_id AS variante,
            CAST(SUM(c.n_games) AS INTEGER) AS parties,
            ROUND(SUM(c.sum_ratio_arbres) * 100.0 / SUM(c.n_games), 2) AS pct_arbres,
            ROUND(COALESCE(MAX(v.exact_cvar20) * 100.0, SUM(c.cvar20_ratio * c.n_games) * 100.0 / SUM(c.n_games)), 2) AS pct_cvar20,
            ROUND(SUM(c.sum_tours) * 1.0 / SUM(c.n_games), 2) AS tours_moy
        FROM cells c
        LEFT JOIN _vbn_exact_cvar v
          ON v.n_players = c.n_players AND v.bot = c.bot AND v.variant_id = c.variant_id
        GROUP BY c.n_players, c.bot, c.variant_id
        ORDER BY c.n_players, c.bot, c.variant_id
        """
    ).show()
    con.close()
    return digest_path, prompt_path, final_digest


def publish_campaign_markdown_report(
    *,
    campaign_name: str,
    digest: dict[str, Any],
    manifest: dict[str, Any],
    report_title: str | None = None,
) -> Path:
    """Écrit le rapport Markdown lisible complet dans `data/rapports/rapport_<nom>.md` (UTF-8 sans BOM, LF)."""
    rep_cfg = manifest.get("report_output") if isinstance(manifest.get("report_output"), dict) else {}
    custom_md = rep_cfg.get("markdown_path") if isinstance(rep_cfg, dict) else None
    if custom_md:
        report_path = Path(str(custom_md))
        if not report_path.is_absolute():
            report_path = ROOT / report_path
    else:
        report_path = _resolve_rapports_dir() / f"rapport_{campaign_name}.md"
    report_path.parent.mkdir(parents=True, exist_ok=True)
    md_text = render_campaign_markdown_report(digest, report_title=report_title)
    report_path.write_text(md_text, encoding="utf-8", newline="\n")
    return report_path


def publish_executive_digest(
    *,
    campaign_name: str,
    digest_path: Path,
    digest: dict[str, Any],
    manifest: dict[str, Any],
) -> Path:
    """Publie le digest exécutif léger (< 35 Ko) dans `data/digests_executifs/` et le rapport Markdown dans `data/rapports/`."""
    DIGESTS_EXECUTIFS_DIR.mkdir(parents=True, exist_ok=True)
    target_digest_path = DIGESTS_EXECUTIFS_DIR / digest_path.name

    try:
        full_rel = digest_path.resolve().relative_to(ROOT.resolve()).as_posix()
    except ValueError:
        full_rel = digest_path.name

    digest_for_report = dict(digest)
    digest_for_report.setdefault("full_digest_path", full_rel)
    report_md_path = publish_campaign_markdown_report(
        campaign_name=campaign_name,
        digest=digest_for_report,
        manifest=manifest,
    )
    try:
        report_rel = report_md_path.resolve().relative_to(ROOT.resolve()).as_posix()
    except ValueError:
        report_rel = report_md_path.name

    rep_cfg = manifest.get("report_output") if isinstance(manifest.get("report_output"), dict) else {}
    max_exec_bytes = int(rep_cfg.get("executive_max_bytes", 34_000)) if isinstance(rep_cfg, dict) else 34_000
    exec_digest = build_executive_digest(
        digest_for_report,
        max_bytes=max_exec_bytes,
        full_digest_path=full_rel,
        report_markdown_path=report_rel,
        traces_jsonl_path=digest.get("traces_jsonl_path"),
    )
    pretty_exec = json.dumps(exec_digest, indent=2, ensure_ascii=False) + "\n"
    if len(pretty_exec.encode("utf-8")) <= max_exec_bytes:
        target_digest_path.write_text(pretty_exec, encoding="utf-8", newline="\n")
    else:
        compact_exec = json.dumps(exec_digest, separators=(",", ":"), ensure_ascii=False) + "\n"
        target_digest_path.write_text(compact_exec, encoding="utf-8", newline="\n")

    return target_digest_path


def git_commit_and_push(
    *,
    campaign_name: str,
    total_games: int,
    paths_to_stage: list[Path],
) -> None:
    """Exécute `git add`, `git commit` et `git push origin <branche>`."""
    rel_paths: list[str] = []
    for p in paths_to_stage:
        resolved = p.resolve()
        try:
            rel = resolved.relative_to(ROOT.resolve()).as_posix()
            if rel not in rel_paths:
                rel_paths.append(rel)
        except ValueError:
            continue

    _run(["git", "add", *rel_paths])
    diff_check = _run(["git", "diff", "--cached", "--quiet"], check=False)
    if diff_check.returncode == 0:
        print("Aucun changement à committer dans Git.")
        return

    commit_msg = f"chore(campaign): publier bilan {campaign_name} ({total_games} parties)"
    _run(["git", "commit", "-m", commit_msg])
    branch_res = _run(["git", "rev-parse", "--abbrev-ref", "HEAD"], capture=True)
    target_branch = (branch_res.stdout or "").strip() or "main"

    for attempt in range(6):
        push_res = _run(["git", "push", "origin", target_branch], check=False, capture=True)
        if push_res.returncode == 0:
            return
        if attempt == 5:
            raise RuntimeError(
                f"Échec git push origin {target_branch} après {attempt + 1} tentatives : {push_res.stderr}"
            )
        time.sleep(0.6 * float(attempt + 1))
        _run(["git", "fetch", "origin", target_branch])
        reb_res = _run(
            ["git", "rebase", "--autostash", f"origin/{target_branch}"],
            check=False,
            capture=True,
        )
        if reb_res.returncode != 0:
            _run(["git", "rebase", "--abort"], check=False)
            raise RuntimeError(f"Conflit git rebase origin/{target_branch} non résolu automatiquement.")


def _resolve_suite_stage_manifest(
    suite_manifest: dict[str, Any],
    stage_spec: dict[str, Any],
    stage_idx: int,
    suite_dir: Path,
    *,
    write_file: bool = True,
) -> tuple[dict[str, Any], Path]:
    """Résout le manifeste complet d'une étape de `campaign_suite` (fichier ou inline)."""
    suite_name = str(suite_manifest.get("campaign_name") or "suite_v9_0")
    if "manifest_path" in stage_spec:
        ref = Path(str(stage_spec["manifest_path"]))
        if not ref.is_absolute():
            ref = (ROOT / ref).resolve()
        if not ref.exists():
            raise FileNotFoundError(f"Manifeste d'étape introuvable : {ref}")
        base_m: dict[str, Any] = json.loads(ref.read_text(encoding="utf-8"))
        for k, v in stage_spec.items():
            if k not in ("manifest_path", "stage_name"):
                base_m[k] = v
    else:
        base_m = {k: v for k, v in stage_spec.items() if k != "stage_name"}

    # Héritage propre des paramètres communs de la suite s'ils sont absents dans l'étape
    for inheritable in (
        "schema_version",
        "seed",
        "player_counts",
        "rules_preset",
        "base_instance",
        "continue_after_early_victory",
        "spot_resilience",
        "report_output",
        "b3_config",
    ):
        if inheritable not in base_m and inheritable in suite_manifest:
            base_m[inheritable] = suite_manifest[inheritable]

    base_m.setdefault("schema_version", "9.0.0")
    base_m.setdefault("manifest_type", "campaign_plan")
    stage_slug = str(stage_spec.get("stage_name") or base_m.get("campaign_name") or f"etape_{stage_idx + 1}")
    if not base_m.get("campaign_name"):
        base_m["campaign_name"] = f"{suite_name}__{stage_slug}"

    stage_manifest_path = suite_dir / f"stage_{stage_idx:02d}_{_sanitize_gcp_name(stage_slug, max_len=36)}.json"
    if write_file:
        suite_dir.mkdir(parents=True, exist_ok=True)
        stage_manifest_path.write_text(
            json.dumps(base_m, indent=2, ensure_ascii=False) + "\n",
            encoding="utf-8",
            newline="\n",
        )
    return base_m, stage_manifest_path


def _execute_single_campaign(
    *,
    manifest: dict[str, Any],
    manifest_path: Path,
    args: argparse.Namespace,
    plan: dict[str, Any] | None = None,
    run_id_override: str | None = None,
    skip_git_push: bool | None = None,
    gcloud_state: dict[str, Any] | None = None,
    print_quote: bool = True,
    write_ai_bundle: bool = True,
) -> dict[str, Any]:
    """Exécute une campagne unitaire (`local`, `cloudrun` ou `batch` Spot avec reprise) et publie ses livrables."""
    resolved_plan = plan if plan is not None else resolve_manifest_plan(manifest)
    campaign_name = str(resolved_plan["campaign_name"])
    total_games_planned = int(resolved_plan["total_games"]) + sum(
        estimate_agency_extra_games_for_unit(u)
        + estimate_referentiel_v90_extra_games_for_unit(u)
        for u in resolved_plan["units"]
    )
    n_units = len(resolved_plan["units"])

    raw_spot_cfg = manifest.get("spot_resilience")
    spot_cfg: dict[str, Any] = raw_spot_cfg if isinstance(raw_spot_cfg, dict) else {}
    backend = (
        ("batch" if total_games_planned > BATCH_THRESHOLD_GAMES else "cloudrun")
        if args.backend == "auto"
        else str(args.backend)
    )
    cfg_tasks = spot_cfg.get("tasks")
    tasks = (
        max(1, min(int(args.tasks), n_units))
        if args.tasks is not None
        else (
            max(1, min(int(cfg_tasks), n_units))
            if cfg_tasks is not None and backend == "batch"
            else _auto_task_count(n_units, total_games_planned, backend)
        )
    )
    machine_type = (
        str(args.machine_type)
        if args.machine_type != "c3d-highcpu-4"
        else str(spot_cfg.get("machine_type", args.machine_type))
    )
    _, _, default_vcpu = _machine_resources_for_type(machine_type)
    workers_eff = (
        int(args.workers)
        if args.workers is not None
        else (
            int(spot_cfg["workers"])
            if spot_cfg.get("workers") is not None
            else (1 if backend == "local" else default_vcpu)
        )
    )
    max_spot_waves = (
        int(args.max_spot_waves)
        if args.max_spot_waves != 4
        else int(spot_cfg.get("max_spot_waves", 4))
    )
    max_retry_count = int(spot_cfg.get("max_retry_count", 5))
    checkpoint_every = int(spot_cfg.get("checkpoint_every", 20))
    provisioning_model = str(spot_cfg.get("provisioning_model", "SPOT")).strip().upper() or "SPOT"
    raw_max_par = spot_cfg.get("max_parallelism")
    max_parallelism = int(raw_max_par) if raw_max_par is not None else None
    timeout_eff = (
        int(args.timeout)
        if int(args.timeout) != 1800
        else int(spot_cfg.get("timeout_sec", args.timeout))
    )
    image_uri = str(args.image_uri).strip() or IMAGE_URI
    run_id = (
        run_id_override.strip()
        if isinstance(run_id_override, str) and run_id_override.strip()
        else _build_run_id(manifest)
    )

    if print_quote:
        quote_text = format_campaign_quote_5_lines(
            manifest,
            resolved_plan,
            backend=backend,
            tasks=tasks,
            workers=workers_eff,
            machine_type=machine_type,
            is_spot=(backend == "batch"),
        )
        print("\n=== DEVIS CAMPAGNE (0,00 € API LLM) ===", flush=True)
        print(quote_text, flush=True)
        print("=======================================\n", flush=True)

    run_dir = ROOT / ".tmp_runs" / "campaigns" / campaign_name / run_id
    shards_dir = run_dir / "shards"
    parquet_path = run_dir / "cells.parquet"
    gcs_prefix: str | None = None

    if backend == "local":
        print(
            f"=== Campagne locale '{campaign_name}' [run_id={run_id}] : "
            f"{total_games_planned} parties ({n_units} unités, workers={workers_eff}) ===",
            flush=True,
        )
        job_name, job_wall_sec = _run_local_execution(
            manifest_path=manifest_path,
            shards_dir=shards_dir,
            tasks=tasks,
            workers=workers_eff,
            checkpoint_every=checkpoint_every,
            use_pypy=bool(getattr(args, "local_pypy", False)),
        )
        print(f"Calcul local ({job_name}) terminé en {job_wall_sec:.2f}s murale.", flush=True)
    else:
        print(
            f"=== Campagne '{campaign_name}' [run_id={run_id}] : {total_games_planned} parties "
            f"({resolved_plan['total_configurations']} configs, {n_units} unités) | "
            f"backend={backend} ({REGION}, {tasks} tâche(s)) ===",
            flush=True,
        )
        if gcloud_state is not None and gcloud_state.get("gcloud"):
            gcloud = str(gcloud_state["gcloud"])
        else:
            gcloud = find_gcloud()
            if gcloud_state is not None:
                gcloud_state["gcloud"] = gcloud

        gcs_prefix = f"campaigns/{campaign_name}/{run_id}"
        manifest_gcs_uri = f"gs://{BUCKET_NAME}/{gcs_prefix}/manifest.json"
        shards_gcs_glob = f"gs://{BUCKET_NAME}/{gcs_prefix}/shard_*.jsonl.gz"

        # 1. Auto-détection (ou forçage --build / saut --no-build) du build de l'image worker PyPy (1 seule fois par suite)
        if gcloud_state is None or not gcloud_state.get("image_checked"):
            ensure_worker_image_up_to_date(
                gcloud,
                force_build=bool(args.build),
                no_build=bool(args.no_build),
            )
            if gcloud_state is not None:
                gcloud_state["image_checked"] = True

        # 2. Upload du manifeste sous préfixe GCS isolé par run_id
        _run([gcloud, "storage", "cp", str(manifest_path), manifest_gcs_uri])

        # 3. Exécution Cloud Run Jobs ou Cloud Batch Spot (europe-west9) avec reprise automatique
        if backend == "batch":
            job_name, job_wall_sec = _run_cloud_batch_with_spot_recovery(
                gcloud,
                campaign_name=campaign_name,
                run_id=run_id,
                manifest_gcs_uri=manifest_gcs_uri,
                gcs_prefix=gcs_prefix,
                tasks=tasks,
                timeout_sec=timeout_eff,
                run_dir=run_dir,
                image_uri=image_uri,
                machine_type=machine_type,
                workers=workers_eff,
                max_retry_count=max_retry_count,
                max_spot_waves=max_spot_waves,
                checkpoint_every=checkpoint_every,
                provisioning_model=provisioning_model,
                max_parallelism=max_parallelism,
            )
        else:
            job_name, job_wall_sec = _run_cloud_run_job(
                gcloud,
                manifest_gcs_uri=manifest_gcs_uri,
                gcs_prefix=gcs_prefix,
                tasks=tasks,
                cpu=str(args.cpu),
                memory=str(args.memory),
                timeout_sec=timeout_eff,
                image_uri=image_uri,
                checkpoint_every=checkpoint_every,
            )
        print(f"Calcul Cloud ({backend}/{job_name}) terminé en {job_wall_sec:.2f}s murale.", flush=True)

        # 4. Rapatriement local des shards depuis gs://amazonia-sim-runs
        if shards_dir.exists():
            shutil.rmtree(shards_dir)
        shards_dir.mkdir(parents=True, exist_ok=True)
        _run([gcloud, "storage", "cp", shards_gcs_glob, str(shards_dir)])

    # 5. Agrégation DuckDB + génération digest_<nom>.json auto-portant + traces remarquables
    digest_path, prompt_path, final_digest = aggregate_campaign_duckdb(
        manifest=manifest,
        plan=resolved_plan,
        shards_dir=shards_dir,
        parquet_path=parquet_path,
        backend=backend,
        job_name=job_name,
        tasks=tasks,
        job_wall_sec=job_wall_sec,
        run_id=run_id,
        gcs_prefix=gcs_prefix,
        image_uri=image_uri,
    )
    print(f"Digest complet généré : {digest_path.relative_to(ROOT).as_posix()} ({digest_path.stat().st_size} octets)")

    # 6. Publication digest exécutif (< 35 Ko) dans data/digests_executifs/ + rapport Markdown dans data/rapports/
    exec_digest_path = publish_executive_digest(
        campaign_name=campaign_name,
        digest_path=digest_path,
        digest=final_digest,
        manifest=manifest,
    )
    rep_cfg = manifest.get("report_output") if isinstance(manifest.get("report_output"), dict) else {}
    custom_md = rep_cfg.get("markdown_path") if isinstance(rep_cfg, dict) else None
    if custom_md:
        report_md_path = Path(str(custom_md))
        if not report_md_path.is_absolute():
            report_md_path = ROOT / report_md_path
    else:
        report_md_path = _resolve_rapports_dir() / f"rapport_{campaign_name}.md"

    print(
        f"Digest exécutif : {exec_digest_path.relative_to(ROOT).as_posix()} "
        f"({exec_digest_path.stat().st_size} octets)"
    )
    if report_md_path.exists():
        print(f"Rapport Markdown : {report_md_path.relative_to(ROOT).as_posix()}")

    paths_to_stage: list[Path] = [
        manifest_path,
        digest_path,
        prompt_path,
        exec_digest_path,
    ]
    if report_md_path.exists():
        paths_to_stage.append(report_md_path)
    if write_ai_bundle:
        report_md_text = (
            report_md_path.read_text(encoding="utf-8") if report_md_path.exists() else ""
        )
        ai_md_path, ai_json_path = write_ai_analysis_bundle(
            campaign_name=campaign_name,
            manifest=manifest,
            digest=final_digest,
            report_markdown=report_md_text,
            out_dir=_resolve_exports_ia_dir(),
        )
        print(
            f"Dossier IA complet : {ai_md_path.relative_to(ROOT).as_posix()} ({ai_md_path.stat().st_size} o) "
            f"+ {ai_json_path.relative_to(ROOT).as_posix()} ({ai_json_path.stat().st_size} o)"
        )
        paths_to_stage.extend([ai_md_path, ai_json_path])
    traces_rel = final_digest.get("traces_jsonl_path")
    if isinstance(traces_rel, str) and traces_rel:
        trace_p = Path(traces_rel)
        if not trace_p.is_absolute():
            trace_p = ROOT / trace_p
        if trace_p.exists():
            paths_to_stage.append(trace_p)
    twin_meta_d = final_digest.get("twin_coordination_traces")
    if isinstance(twin_meta_d, dict):
        dos_rel = twin_meta_d.get("dossier_markdown_path")
        if isinstance(dos_rel, str) and dos_rel:
            dos_p = Path(dos_rel)
            if not dos_p.is_absolute():
                dos_p = ROOT / dos_p
            if dos_p.exists():
                paths_to_stage.append(dos_p)

    do_skip_push = bool(args.skip_git_push) if skip_git_push is None else bool(skip_git_push)
    if not do_skip_push:
        git_commit_and_push(
            campaign_name=campaign_name,
            total_games=int(final_digest["totals"]["total_games"]),
            paths_to_stage=paths_to_stage,
        )
        print("Résultats de campagne poussés sur origin main.")
    elif skip_git_push is None:
        print("Option --skip-git-push active : commit/push ignorés.")

    return {
        "campaign_name": campaign_name,
        "run_id": run_id,
        "digest_path": digest_path,
        "prompt_path": prompt_path,
        "exec_digest_path": exec_digest_path,
        "report_md_path": report_md_path,
        "traces_jsonl_path": traces_rel,
        "digest": final_digest,
        "paths_to_stage": paths_to_stage,
    }


def _execute_campaign_suite(
    *,
    suite_manifest: dict[str, Any],
    manifest_path: Path,
    args: argparse.Namespace,
) -> int:
    """Orchestre une suite multi-étapes (`manifest_type: campaign_suite`) avec reprise et rapport maître unifié."""
    suite_name = str(suite_manifest.get("campaign_name") or manifest_path.stem)
    raw_stages = suite_manifest.get("stages")
    if not isinstance(raw_stages, list) or not raw_stages:
        raise ValueError("Un manifeste `campaign_suite` doit contenir une liste non vide `stages`.")

    suite_run_id = (
        str(args.resume_run_id).strip()
        if isinstance(args.resume_run_id, str) and args.resume_run_id.strip()
        else _build_run_id(suite_manifest)
    )
    suite_dir = ROOT / ".tmp_runs" / "suites" / suite_name / suite_run_id
    state_file = suite_dir / "suite_state.json"

    raw_suite_spot = suite_manifest.get("spot_resilience")
    spot_cfg: dict[str, Any] = raw_suite_spot if isinstance(raw_suite_spot, dict) else {}
    machine_type = (
        str(args.machine_type)
        if args.machine_type != "c3d-highcpu-4"
        else str(spot_cfg.get("machine_type", args.machine_type))
    )
    _, _, default_vcpu = _machine_resources_for_type(machine_type)
    workers_quote = (
        int(args.workers)
        if args.workers is not None
        else (1 if args.backend == "local" else int(spot_cfg.get("workers", default_vcpu)))
    )

    resolved_stages: list[tuple[str, dict[str, Any], Path, dict[str, Any]]] = []
    stage_summaries_quote: list[dict[str, Any]] = []
    for idx, st_spec in enumerate(raw_stages):
        if not isinstance(st_spec, dict):
            raise TypeError(f"Étape #{idx + 1} invalide dans `campaign_suite` (attendu un objet JSON).")
        st_manifest, st_path = _resolve_suite_stage_manifest(
            suite_manifest,
            st_spec,
            idx,
            suite_dir,
            write_file=not bool(args.quote_only),
        )
        st_plan = resolve_manifest_plan(st_manifest)
        st_name = str(st_spec.get("stage_name") or st_plan["campaign_name"])
        st_eff_games = int(st_plan["total_games"]) + sum(
            estimate_agency_extra_games_for_unit(u)
            + estimate_referentiel_v90_extra_games_for_unit(u)
            for u in st_plan["units"]
        )
        st_backend = (
            ("batch" if st_eff_games > BATCH_THRESHOLD_GAMES else "cloudrun")
            if args.backend == "auto"
            else str(args.backend)
        )
        st_tasks = (
            max(1, min(int(args.tasks), len(st_plan["units"])))
            if args.tasks is not None
            else _auto_task_count(len(st_plan["units"]), st_eff_games, st_backend)
        )
        st_est = estimate_campaign_cost_and_duration(
            st_plan,
            backend=st_backend,
            tasks=st_tasks,
            workers=workers_quote,
            is_spot=(st_backend == "batch"),
        )
        resolved_stages.append((st_name, st_manifest, st_path, st_plan))
        stage_summaries_quote.append(
            {
                "name": st_name,
                "est": st_est,
                "bots": list(st_plan.get("bots", ())),
                "player_counts": list(st_plan.get("player_counts", ())),
            }
        )

    backend_lbl = str(args.backend) if args.backend != "auto" else "batch"
    quote_tasks = int(args.tasks) if args.tasks is not None else max(
        1, max(int(s["est"]["effective_tasks"]) for s in stage_summaries_quote)
    )
    quote_text = format_campaign_quote_5_lines(
        suite_manifest,
        resolved_stages[0][3],
        backend=backend_lbl,
        tasks=quote_tasks,
        workers=workers_quote,
        machine_type=machine_type,
        is_spot=(backend_lbl == "batch"),
        stage_summaries=stage_summaries_quote,
    )
    print("\n=== DEVIS SUITE ORCHESTRÉE (0,00 € API LLM) ===", flush=True)
    print(quote_text, flush=True)
    print("=============================================\n", flush=True)

    if args.quote_only:
        return 0

    prev_state: dict[str, Any] = (
        json.loads(state_file.read_text(encoding="utf-8"))
        if state_file.exists()
        else {"suite_name": suite_name, "suite_run_id": suite_run_id, "completed_stages": {}}
    )
    completed_map: dict[str, dict[str, Any]] = dict(prev_state.get("completed_stages") or {})

    gcloud_state: dict[str, Any] = {}
    stages_summary_rows: list[dict[str, Any]] = []
    stage_digests: list[tuple[str, dict[str, Any]]] = []
    stage_markdowns: list[tuple[str, str]] = []
    all_alerts: list[dict[str, str]] = []
    seen_alert_keys: set[tuple[str, str]] = set()
    all_paths_to_stage: list[Path] = [manifest_path]
    total_games_suite = 0
    weighted_ratio_sum = 0.0
    weighted_cvar_sum = 0.0
    weighted_t8_sum = 0.0
    weighted_som_sum = 0.0
    weighted_ev_sum = 0.0
    weighted_tours_sum = 0.0

    for st_name, st_manifest, st_path, st_plan in resolved_stages:
        prev_info = completed_map.get(st_name)
        if prev_info and Path(str(prev_info.get("digest_path", ""))).exists():
            print(f"[Suite {suite_name}] Étape '{st_name}' déjà terminée — reprise sautée.", flush=True)
            st_digest = json.loads(Path(str(prev_info["digest_path"])).read_text(encoding="utf-8"))
            st_report_rel = str(prev_info.get("report_md_rel", ""))
            st_paths: list[Path] = []
            st_md_path = (
                Path(st_report_rel)
                if Path(st_report_rel).is_absolute()
                else (ROOT / st_report_rel)
            )
            st_md_text = (
                st_md_path.read_text(encoding="utf-8")
                if (st_report_rel and st_md_path.is_file())
                else ""
            )
        else:
            st_run_id = f"{suite_run_id}_{_sanitize_gcp_name(st_name, max_len=24)}"
            res = _execute_single_campaign(
                manifest=st_manifest,
                manifest_path=st_path,
                args=args,
                plan=st_plan,
                run_id_override=st_run_id,
                skip_git_push=True,
                gcloud_state=gcloud_state,
                print_quote=False,
                write_ai_bundle=False,
            )
            st_digest = res["digest"]
            st_md_file = Path(res["report_md_path"])
            st_md_text = st_md_file.read_text(encoding="utf-8") if st_md_file.is_file() else ""
            try:
                st_report_rel = st_md_file.resolve().relative_to(ROOT.resolve()).as_posix()
            except ValueError:
                st_report_rel = str(st_md_file)
            completed_map[st_name] = {
                "campaign_name": res["campaign_name"],
                "run_id": res["run_id"],
                "digest_path": str(res["digest_path"]),
                "report_md_rel": st_report_rel,
            }
            prev_state["completed_stages"] = completed_map
            prev_state["updated_at_utc"] = datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ")
            state_file.write_text(json.dumps(prev_state, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
            st_paths = [p for p in res["paths_to_stage"] if p != st_path]

        stage_digests.append((st_name, st_digest))
        stage_markdowns.append((st_name, st_md_text))
        all_paths_to_stage.extend(st_paths)
        st_tot = st_digest.get("totals") or {}
        ng = int(st_tot.get("total_games", 0))
        total_games_suite += ng
        weighted_ratio_sum += float(st_tot.get("mean_ratio_arbres") or 0.0) * ng
        weighted_cvar_sum += float(st_tot.get("cvar20_ratio") or 0.0) * ng
        weighted_t8_sum += float(st_tot.get("pct_tour_8") or 0.0) * ng
        weighted_som_sum += float(st_tot.get("pct_reve_rang_1") or 0.0) * ng
        weighted_ev_sum += float(st_tot.get("pct_reveil_gardiens") or 0.0) * ng
        weighted_tours_sum += float(st_tot.get("mean_tours") or 0.0) * ng

        st_alerts = list(st_digest.get("alerts") or generate_balancing_alerts(st_digest))
        n_d = sum(1 for a in st_alerts if a.get("level") == "danger")
        n_w = sum(1 for a in st_alerts if a.get("level") == "warn")
        for a in st_alerts:
            if a.get("level") in ("danger", "warn"):
                base_code = str(a.get("code", ""))
                dedup_key = (str(a["level"]), base_code)
                if dedup_key not in seen_alert_keys:
                    seen_alert_keys.add(dedup_key)
                    all_alerts.append(
                        {
                            "level": str(a["level"]),
                            "code": base_code or f"{_sanitize_gcp_name(st_name, 16).upper()}_ALERT",
                            "text": f"[{st_name}] {a.get('text', '')}",
                        }
                    )
        stages_summary_rows.append(
            {
                "stage_name": st_name,
                "campaign": str(st_digest.get("campaign", st_name)),
                "total_games": ng,
                "mean_ratio_arbres": st_tot.get("mean_ratio_arbres"),
                "cvar20_ratio": st_tot.get("cvar20_ratio"),
                "danger_alerts": n_d,
                "warn_alerts": n_w,
                "report_md": st_report_rel,
                "traces_jsonl": st_digest.get("traces_jsonl_path"),
            }
        )

    denom = max(1, total_games_suite)
    p8_m = round(weighted_t8_sum / denom, 2)
    ps_m = round(weighted_som_sum / denom, 2)
    pe_m = round(weighted_ev_sum / denom, 2)
    if not all_alerts:
        all_alerts.append(
            {
                "level": "info",
                "code": "SUITE_SAINE",
                "text": f"Aucune alerte critique ou de vigilance sur les {len(stages_summary_rows)} étapes de la suite.",
            }
        )
    n_dan_tot = sum(1 for a in all_alerts if a.get("level") == "danger")
    n_wrn_tot = sum(1 for a in all_alerts if a.get("level") == "warn")
    n_inf_tot = sum(1 for a in all_alerts if a.get("level") == "info")

    # Fusion des blocs analytiques clés issus des étapes dans le bilan maître unifié
    merged_modular: dict[str, Any] = {
        "study_type": "SUITE_MULTI_ETAPES",
        "reference_bot": "B2",
        "solo_vs_ecosystem": {},
        "edges_2x2": {},
        "subsets_summary": {},
    }
    has_merged_modular = False
    merged_tile_act: dict[str, dict[str, Any]] = {}
    master_extra: dict[str, Any] = {}

    for _st_n, sd in stage_digests:
        if "by_bot" in sd and isinstance(sd["by_bot"], dict) and len(sd["by_bot"]) > len(master_extra.get("by_bot") or {}):
            master_extra["by_bot"] = sd["by_bot"]
        if "b3_degenerate_audit" in sd and isinstance(sd["b3_degenerate_audit"], dict) and sd["b3_degenerate_audit"].get("enabled"):
            master_extra["b3_degenerate_audit"] = sd["b3_degenerate_audit"]
        if "assises_197_summary" in sd and isinstance(sd["assises_197_summary"], dict):
            cur_a = master_extra.get("assises_197_summary") or {}
            if int(sd["assises_197_summary"].get("n_assises_covered", 0)) >= int(cur_a.get("n_assises_covered", 0)) and (
                not cur_a
                or ("by_bot" in sd and len(sd["by_bot"]) >= len(master_extra.get("by_bot") or {}))
            ):
                master_extra["assises_197_summary"] = sd["assises_197_summary"]
                if "by_n_players" in sd:
                    master_extra["by_n_players"] = sd["by_n_players"]
        if "telemetry" in sd and "telemetry" not in master_extra:
            master_extra["telemetry"] = sd["telemetry"]
        if "remarkable_traces" in sd and "remarkable_traces" not in master_extra:
            master_extra["remarkable_traces"] = sd["remarkable_traces"]
        if sd.get("traces_jsonl_path") and "traces_jsonl_path" not in master_extra:
            master_extra["traces_jsonl_path"] = sd["traces_jsonl_path"]
        if (
            "ockham_razor" in sd
            and isinstance(sd["ockham_razor"], dict)
            and "ockham_razor" not in master_extra
        ):
            master_extra["ockham_razor"] = sd["ockham_razor"]
        if (
            isinstance(sd.get("strategic_agency"), dict)
            and "strategic_agency" not in master_extra
        ):
            master_extra["strategic_agency"] = sd["strategic_agency"]
        if (
            isinstance(sd.get("paravent_coordination"), dict)
            and "paravent_coordination" not in master_extra
        ):
            master_extra["paravent_coordination"] = sd["paravent_coordination"]
        if (
            isinstance(sd.get("referentiel_v90"), dict)
            and "referentiel_v90" not in master_extra
        ):
            master_extra["referentiel_v90"] = sd["referentiel_v90"]
        if isinstance(sd.get("tile_metrics"), dict):
            for tk, tv in sd["tile_metrics"].items():
                if tk not in merged_tile_act and isinstance(tv, dict):
                    merged_tile_act[tk] = tv
        ms_s = sd.get("modular_study")
        if isinstance(ms_s, dict):
            has_merged_modular = True
            if ms_s.get("baseline_all_neutre_ratio") is not None and merged_modular.get("baseline_all_neutre_ratio") is None:
                merged_modular["baseline_all_neutre_ratio"] = ms_s["baseline_all_neutre_ratio"]
            if ms_s.get("baseline_all_active_ratio") is not None and merged_modular.get("baseline_all_active_ratio") is None:
                merged_modular["baseline_all_active_ratio"] = ms_s["baseline_all_active_ratio"]
            for s_k, s_v in (ms_s.get("solo_vs_ecosystem") or {}).items():
                if isinstance(s_v, dict):
                    merged_modular["solo_vs_ecosystem"].setdefault(s_k, {}).update(s_v)
            for e_k, e_v in (ms_s.get("edges_2x2") or {}).items():
                if isinstance(e_v, dict):
                    merged_modular["edges_2x2"].setdefault(e_k, {}).update(e_v)
            for sub_k, sub_v in (ms_s.get("subsets_summary") or {}).items():
                if isinstance(sub_v, dict):
                    merged_modular["subsets_summary"].setdefault(sub_k, {}).update(sub_v)

    if has_merged_modular:
        master_extra["modular_study"] = merged_modular
        # Enrichir `tile_metrics` (métriques synthétiques des 30 tuiles)
        sve_m = merged_modular.get("solo_vs_ecosystem") or {}
        if sve_m:
            tile_metrics_compact: dict[str, dict[str, Any]] = {}
            for slot_id, srow in sve_m.items():
                tok = f"{slot_id}:A"
                act_src = merged_tile_act.get(tok, {})
                ci_e = srow.get("ci95_eco")
                act_pg = act_src.get("activations_per_game")
                p_h = srow.get("p_holm_eco")
                p_hs = srow.get("p_holm_solo")
                ds_v = srow.get("delta_solo")
                de_v = srow.get("delta_eco")
                ls_v = srow.get("levier_synergique")
                is_sig = bool(
                    (isinstance(p_h, (int, float)) and p_h < 0.05)
                    or (isinstance(p_hs, (int, float)) and p_hs < 0.05)
                )
                t_alerts: list[str] = []
                if isinstance(ds_v, (int, float)) and abs(ds_v) > 0.08:
                    t_alerts.append(f"Solo {ds_v * 100:+.1f} pts")
                if isinstance(de_v, (int, float)) and de_v < -0.005 and isinstance(p_h, (int, float)) and p_h < 0.05:
                    t_alerts.append(f"Éco LOO {de_v * 100:+.1f} pts")
                if isinstance(ls_v, (int, float)) and ls_v < -0.04:
                    t_alerts.append(f"L_syn {ls_v * 100:+.1f} pts")
                tile_metrics_compact[tok] = {
                    "slot": slot_id,
                    "profile": "A",
                    "ref_profile": "NEUTRE",
                    "protocol": "PAIRED_AB_ACTIVE_VS_NEUTRE",
                    "ab_effect_estimable": de_v is not None,
                    "mean_delta_ratio": de_v,
                    "delta_solo": ds_v,
                    "levier_synergique": ls_v,
                    "ci95_low": ci_e[0] if isinstance(ci_e, list) and len(ci_e) == 2 else None,
                    "ci95_high": ci_e[1] if isinstance(ci_e, list) and len(ci_e) == 2 else None,
                    "holm_adjusted_p": p_h,
                    "significant": is_sig,
                    "n_tables": srow.get("n_paired_tables_eco", 0),
                    "activations_per_game": act_pg,
                    "low_activation_lt1": bool(not is_sig and isinstance(act_pg, (int, float)) and act_pg < 1.0),
                    **({"alerts": t_alerts} if t_alerts else {}),
                }
            master_extra["tile_metrics"] = tile_metrics_compact

    master_payload: dict[str, Any] = {
        "schema_version": str(suite_manifest.get("schema_version", "9.0.0")),
        "campaign": suite_name,
        "description": str(suite_manifest.get("description", f"Suite orchestrée {suite_name}")).strip(),
        "generated_at_utc": datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "plan": {
            "mode": 4,
            "table_selection": "SUITE_MULTI_ETAPES",
            "player_counts": sorted({n for s in stage_summaries_quote for n in s["player_counts"]}),
            "bots": sorted({b for s in stage_summaries_quote for b in s["bots"]}),
        },
        "totals": {
            "total_games": total_games_suite,
            "n_stages": len(stages_summary_rows),
            "mean_ratio_arbres": round(weighted_ratio_sum / denom, 4),
            "cvar20_ratio": round(weighted_cvar_sum / denom, 4),
            "mean_tours": round(weighted_tours_sum / denom, 3),
            "pct_tour_8": p8_m,
            "pct_reve_rang_1": ps_m,
            "pct_reveil_gardiens": pe_m,
            "pct_effondrement": round(max(0.0, 100.0 - p8_m - ps_m - pe_m), 2),
        },
        **master_extra,
        "stages_summary": stages_summary_rows,
        "alerts": all_alerts,
        "executive_summary": {
            "campaign": suite_name,
            "verdict": "ACTION_REQUISE" if n_dan_tot > 0 else ("A_SURVEILLER" if n_wrn_tot > 0 else "SAIN"),
            "alerts_counts": {"danger": n_dan_tot, "warn": n_wrn_tot, "info": n_inf_tot},
            "total_games": total_games_suite,
            "mean_ratio_arbres": round(weighted_ratio_sum / denom, 4),
            "cvar20_ratio": round(weighted_cvar_sum / denom, 4),
            "top_alerts": [a["text"] for a in all_alerts[:6]],
        },
    }
    master_digest_path, master_prompt_path, master_digest = write_digest_and_prompt_files(
        suite_name,
        master_payload,
        tested_tiles=(),
        legacy_data_copy=False,
        warn_budget=False,
    )
    exec_master_digest = publish_executive_digest(
        campaign_name=suite_name,
        digest_path=master_digest_path,
        digest=master_digest,
        manifest=suite_manifest,
    )
    master_report_path = _resolve_rapports_dir() / f"rapport_{suite_name}.md"
    all_paths_to_stage.extend(
        [master_digest_path, master_prompt_path, exec_master_digest]
    )
    if master_report_path.exists():
        all_paths_to_stage.append(master_report_path)
    master_md_text = (
        master_report_path.read_text(encoding="utf-8") if master_report_path.exists() else ""
    )
    ai_md_path, ai_json_path = write_ai_analysis_bundle(
        campaign_name=suite_name,
        manifest=suite_manifest,
        digest=master_digest,
        report_markdown=master_md_text,
        out_dir=_resolve_exports_ia_dir(),
        stage_digests=stage_digests,
        stage_markdowns=stage_markdowns,
    )
    print(
        f"Dossier IA complet (Suite) : {ai_md_path.relative_to(ROOT).as_posix()} ({ai_md_path.stat().st_size} o) "
        f"+ {ai_json_path.relative_to(ROOT).as_posix()} ({ai_json_path.stat().st_size} o)"
    )
    all_paths_to_stage.extend([ai_md_path, ai_json_path])

    if not args.skip_git_push:
        git_commit_and_push(
            campaign_name=suite_name,
            total_games=total_games_suite,
            paths_to_stage=all_paths_to_stage,
        )
        print("Suite orchestrée publiée et poussée sur origin main.")
    else:
        print("Option --skip-git-push active : commit/push ignorés pour la suite.")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Exécute un manifeste campaigns/<nom>.json (ou campaign_suite) -> DuckDB -> Digest exécutif -> Rapport Markdown."
    )
    parser.add_argument(
        "manifest",
        type=str,
        help="Chemin vers le manifeste JSON de campagne ou de suite (ex: campaigns/manifests/smoke_v9_0_coeur_blanc.json).",
    )
    parser.add_argument(
        "--backend",
        choices=("auto", "cloudrun", "batch", "local"),
        default="auto",
        help="Moteur d'exécution : auto (<=50k cloudrun, >50k batch), cloudrun, batch (Spot) ou local (validation 0 €).",
    )
    parser.add_argument(
        "--tasks",
        type=int,
        default=None,
        help="Nombre de tâches parallèles Cloud (calculé automatiquement si omis).",
    )
    parser.add_argument(
        "--workers",
        type=int,
        default=None,
        help="Nombre de workers Python par tâche (défaut : vCPU machine sur Batch, 1 en local).",
    )
    parser.add_argument(
        "--machine-type",
        type=str,
        default="c3d-highcpu-4",
        help="Type de VM Cloud Batch Spot (ex: c3d-highcpu-4, c3-standard-8).",
    )
    parser.add_argument(
        "--max-spot-waves",
        type=int,
        default=4,
        help="Nombre maximal de vagues automatiques de reprise sur préemption Spot (défaut: 4).",
    )
    parser.add_argument(
        "--resume-run-id",
        type=str,
        default=None,
        help="Identifiant `run_id` existant à reprendre (ne relance que les shards ou étapes manquants).",
    )
    parser.add_argument(
        "--quote-only",
        "--dry-run",
        dest="quote_only",
        action="store_true",
        help="Affiche le devis auteur en 5 lignes (volume, durée, coût Cloud, 0 € LLM) et quitte sans rien lancer.",
    )
    parser.add_argument("--cpu", type=str, default="2", help="vCPU par tâche Cloud Run (défaut: 2).")
    parser.add_argument("--memory", type=str, default="1Gi", help="Mémoire par tâche Cloud Run (défaut: 1Gi).")
    parser.add_argument(
        "--timeout",
        type=int,
        default=1800,
        help="Timeout max par tâche en secondes (défaut: 1800).",
    )
    parser.add_argument(
        "--image-uri",
        type=str,
        default=IMAGE_URI,
        help="URI d'image Docker worker PyPy (recommandé : digest immuable @sha256:... pour reproductibilité).",
    )
    build_group = parser.add_mutually_exclusive_group()
    build_group.add_argument(
        "--build",
        action="store_true",
        help="Force la reconstruction et le push de l'image worker PyPy via Cloud Build avant exécution.",
    )
    build_group.add_argument(
        "--no-build",
        action="store_true",
        help="Force le saut du build Cloud même si les sources locales diffèrent de GCS.",
    )
    parser.add_argument(
        "--local-pypy",
        action="store_true",
        help="En mode --backend local, exécute les shards via PyPy 3.11 (`uv run --no-project --python pypy@3.11`).",
    )
    parser.add_argument(
        "--skip-git-push",
        action="store_true",
        help="N'exécute pas git add/commit/push (utile pour validation locale).",
    )
    parser.add_argument(
        "--estimate-sample-size",
        action="store_true",
        help="Mode pré-campagne local : exécute un pilote apparié et estime n = (1,96*sigma/delta)^2.",
    )
    parser.add_argument(
        "--pilot-pairs",
        type=int,
        default=100,
        help="Nombre de paires pilote pour --estimate-sample-size (défaut: 100).",
    )
    parser.add_argument(
        "--target-delta",
        type=float,
        default=0.02,
        help="Précision cible delta (ratio d'arbres) pour --estimate-sample-size (défaut: 0.02).",
    )
    args = parser.parse_args(argv)

    manifest_path = Path(args.manifest)
    if not manifest_path.is_absolute():
        manifest_path = (ROOT / manifest_path).resolve()
    if not manifest_path.exists():
        raise FileNotFoundError(f"Manifeste introuvable : {manifest_path}")

    manifest: dict[str, Any] = json.loads(manifest_path.read_text(encoding="utf-8"))
    if not manifest.get("campaign_name"):
        manifest["campaign_name"] = manifest_path.stem

    if str(manifest.get("manifest_type", "campaign_plan")).strip() == "campaign_suite":
        return _execute_campaign_suite(
            suite_manifest=manifest,
            manifest_path=manifest_path,
            args=args,
        )

    if args.estimate_sample_size:
        sizing = run_pilot_sample_size_estimation(
            manifest,
            pilot_pairs=int(args.pilot_pairs),
            target_delta=float(args.target_delta),
        )
        print(json.dumps(sizing, indent=2, ensure_ascii=False))
        return 0

    plan = resolve_manifest_plan(manifest)
    if args.quote_only:
        raw_q_spot = manifest.get("spot_resilience")
        spot_cfg: dict[str, Any] = raw_q_spot if isinstance(raw_q_spot, dict) else {}
        total_games_p = int(plan["total_games"]) + sum(
            estimate_agency_extra_games_for_unit(u)
            + estimate_referentiel_v90_extra_games_for_unit(u)
            for u in plan["units"]
        )
        n_units_p = len(plan["units"])
        backend_q = (
            ("batch" if total_games_p > BATCH_THRESHOLD_GAMES else "cloudrun")
            if args.backend == "auto"
            else str(args.backend)
        )
        tasks_q = (
            max(1, min(int(args.tasks), n_units_p))
            if args.tasks is not None
            else _auto_task_count(n_units_p, total_games_p, backend_q)
        )
        mtype_q = (
            str(args.machine_type)
            if args.machine_type != "c3d-highcpu-4"
            else str(spot_cfg.get("machine_type", args.machine_type))
        )
        _, _, def_vcpu_q = _machine_resources_for_type(mtype_q)
        workers_q = (
            int(args.workers)
            if args.workers is not None
            else (1 if backend_q == "local" else int(spot_cfg.get("workers", def_vcpu_q)))
        )
        print(
            format_campaign_quote_5_lines(
                manifest,
                plan,
                backend=backend_q,
                tasks=tasks_q,
                workers=workers_q,
                machine_type=mtype_q,
                is_spot=(backend_q == "batch"),
            )
        )
        return 0

    _execute_single_campaign(
        manifest=manifest,
        manifest_path=manifest_path,
        args=args,
        plan=plan,
        run_id_override=args.resume_run_id,
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
