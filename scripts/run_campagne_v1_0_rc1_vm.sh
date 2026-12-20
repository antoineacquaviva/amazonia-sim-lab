#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT_DIR"

if command -v pypy3 >/dev/null 2>&1; then
    PYTHON_CMD=(pypy3)
elif command -v uv >/dev/null 2>&1; then
    PYTHON_CMD=(uv run python)
else
    PYTHON_CMD=(python3)
fi

if [[ $# -eq 0 ]]; then
    exec "${PYTHON_CMD[@]}" scripts/run_campagne_v1_0_rc1.py --agile --workers 8
else
    exec "${PYTHON_CMD[@]}" scripts/run_campagne_v1_0_rc1.py "$@"
fi
