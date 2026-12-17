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

## 4. Studio V9.3ter hors ligne (`docs/`)
Recompile `docs/data/studio_bundle_v9.js` à partir de `contracts/tiles_candidates_v9.json` (et fusionne `data/studio_metrics_v9.json` s'il est présent) :
```bash
uv run python scripts/build_studio_v9.py
```

## 5. Passe 3ter complète (`campaigns/passe_3ter.py`)
En Sandbox (économie stricte de CPU, sorties sous `.tmp_runs/passe_3ter_fast/`, `< 45 s`) :
```bash
uv run python -m campaigns.passe_3ter --fast
```

Sur `amazonia-vm` sous PyPy 3.11 (Référentiel 10/10 + Volet 1 Scanner 74/92 + Volet 2 300 Catalogues & 4 Piliers + Volet 3 Bifurcations + Studio + `verify_lot.py`) :
```bash
./scripts/run_passe_3ter_vm.sh
```
