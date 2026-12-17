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

## 5. Passe 4B — Retouches scellées, 768 catalogues & 3 finalistes (`campaigns/passe_4b.py`)
En Sandbox (économie stricte de CPU, sorties sous `.tmp_runs/passe_4b_fast/`, `< 35 s`) :
```bash
./scripts/run_passe_4b_vm.sh --fast
```

Sur `amazonia-vm` sous PyPy 3.11 (Référentiel 10/10 + rafraîchissement des 6 profils retouchés + scan exact des 768 catalogues + certification des 3 finalistes + Studio + `verify_lot.py`) :
```bash
./scripts/run_passe_4b_vm.sh
```
