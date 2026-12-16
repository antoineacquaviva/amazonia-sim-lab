#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT_DIR"

if command -v pypy3 >/dev/null 2>&1; then
  SCANNER_CMD=(pypy3 -m campaigns.scanner_temps_3b)
elif command -v uv >/dev/null 2>&1 && uv run --no-project --python pypy@3.11 python --version >/dev/null 2>&1; then
  SCANNER_CMD=(uv run --no-project --python pypy@3.11 python -m campaigns.scanner_temps_3b)
elif command -v uv >/dev/null 2>&1; then
  SCANNER_CMD=(uv run python -m campaigns.scanner_temps_3b)
else
  SCANNER_CMD=(python3 -m campaigns.scanner_temps_3b)
fi

echo "[amazonia-vm] Interpréteur scanner : ${SCANNER_CMD[*]}"
echo "[amazonia-vm] CPU disponibles     : $(nproc 2>/dev/null || echo 1)"

if [[ "$#" -gt 0 ]]; then
  "${SCANNER_CMD[@]}" "$@"
else
  "${SCANNER_CMD[@]}" --reps 3 --update-studio
fi

if command -v uv >/dev/null 2>&1; then
  uv run python verify_lot.py
else
  "${SCANNER_CMD[0]}" verify_lot.py
fi

cat <<'EOF'

====================================================================
Scanner Temps 3B terminé et vérifié (verify_lot.py au vert).
Livrables générés :
  - Digest Gemini  : data/digests_executifs/digest_scanner_temps_3b.json
  - Rapport complet: data/rapports/rapport_scanner_temps_3b.md
  - Métriques      : data/studio_metrics_v9.json
  - Bundle Studio  : docs/data/studio_bundle_v9.js

Commandes Git prêtes à exécuter :
  git add data/studio_metrics_v9.json data/rapports/rapport_scanner_temps_3b.md \
          data/digests_executifs/digest_scanner_temps_3b.json docs/data/studio_bundle_v9.js
  git commit -m "Temps 3B : resultats du scanner 71 profils & 85 face-a-face"
  git push origin main
====================================================================
EOF
