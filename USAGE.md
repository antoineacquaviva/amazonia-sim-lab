# Mode d'emploi — `amazonia-sim-lab`

## 1. Environnement
- 100 % bibliothèque standard Python (`dependencies = []`), compatible **CPython 3.12+** (Sandbox) et **PyPy 3.11** (VM de campagne).
- Aucun appel réseau ni SDK LLM.

## 2. Portique de validation & Tests (`7/7` portes)
```bash
uv run pytest -q
uv run python verify_lot.py
```

Parties témoins (646 parties de référence, environ 7 s) : vérification seule, ou mise à jour volontaire de la référence.
```bash
uv run python scripts/temoins.py
uv run python scripts/temoins.py --update
```

## 3. Campagne pré-v1.0 `v1.0-rc5` — Dossiers S3/S4/S5 (`scripts/run_campagne_v1_0_rc1.py`)
En Sandbox (fumée rapide `< 5 s`, sortie isolée sous `.tmp_runs/s5_smoke/digest_v1_0_rc5_pre_v1_smoke.json`) :
```bash
uv run python scripts/run_campagne_v1_0_rc1.py --smoke --workers 2
```

Sur `amazonia-vm` sous PyPy 3.11 (rapport brut JSON sous `data/digests/`) :
```bash
./scripts/run_campagne_v1_0_rc1_vm.sh --agile --workers 8
./scripts/run_campagne_v1_0_rc1_vm.sh --full --workers 8
```
