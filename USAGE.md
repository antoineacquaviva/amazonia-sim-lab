# Mode d'emploi — `amazonia-sim-lab`

## 1. Environnement
- 100 % bibliothèque standard Python (`dependencies = []`), compatible **CPython 3.12+** (Sandbox) et **PyPy 3.11** (VM de campagne).
- Aucun appel réseau ni SDK LLM.

## 2. Portique de validation & Tests (`7/7` portes)
```bash
uv run pytest -q
uv run python verify_lot.py
```

## 3. Référentiel du Cœur V9 à 10 portes (`campaigns/referentiel.py`)
Mode rapide Sandbox (`< 15 s`, sorties isolées sous `.tmp_runs/referentiel_fast/`) :
```bash
uv run python -m campaigns.referentiel --fast --assert-gates
```

## 4. Studio V9.4b hors ligne (`docs/`)
Recompile `docs/data/studio_bundle_v9.js` à partir de `contracts/tiles_candidates_v9.json` (et fusionne `data/studio_metrics_v9.json` s'il est présent) :
```bash
uv run python scripts/build_studio_v9.py
```

## 5. Campagne pré-v1.0 Temps 4bis (`scripts/run_campagne_temps_4bis.py`)
En Sandbox (fumée rapide, sorties sous `.tmp_runs/temps_4bis_quick/`) :
```bash
uv run python scripts/run_campagne_temps_4bis.py --quick --workers 4
```

Sur `amazonia-vm` sous PyPy 3.11 (campagne complète 62 026 parties vers `data/`) :
```bash
pypy3 scripts/run_campagne_temps_4bis.py --full --workers 8
```

## 6. Campagne v1.0-rc1 Lot 3 — Dossiers S3/S4/S5 (`scripts/run_campagne_v1_0_rc1.py`)
En Sandbox (fumée rapide `< 5 s`, sortie isolée sous `.tmp_runs/s5_smoke/digest_v1_0_rc1_smoke.json`) :
```bash
uv run python scripts/run_campagne_v1_0_rc1.py --smoke --workers 2
```

Sur `amazonia-vm` sous PyPy 3.11 (rapport brut JSON sous `data/digests/`) :
```bash
./scripts/run_campagne_v1_0_rc1_vm.sh --agile --workers 8
./scripts/run_campagne_v1_0_rc1_vm.sh --full --workers 8
```

