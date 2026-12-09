# `amazonia-sim-lab` — Laboratoire de Simulation & Doc Studio (*Amazonia : Dernier Rempart*)

Laboratoire déterministe d'évaluation mathématique, d'équilibrage multi-assises (`3` à `6` joueurs, **`394` assises orientées = `197` paires chirales**) et d'édition documentaire pour le jeu coopératif asymétrique à communication limitée **Amazonia : Dernier Rempart**.

---

## Architecture duale stricte

1. **Runtime Simulation & Worker Cloud (`engine/`, `bots/`, `campaigns/worker_main.py`)** :
   - **100 % Python 3.11 stdlib pure** (optimisé pour **PyPy 3.11** JIT, compatible CPython 3.12).
   - État physique compact de `384` octets (`bytearray(384)`, `6` lignes de cache CPU), générateur pseudo-aléatoire contre-compteur `SplitMix64` à flux orthogonaux (`Common Random Numbers` / `CRN`), zéro dépendance C++ externe, zéro dérive `PYTHONHASHSEED`.
2. **Runtime Local d'Agrégation, Audit & Studio (`run_campaign.py`, `verify_lot.py`, `scripts/`, `tests/`, `docs/`)** :
   - **CPython 3.12 + DuckDB** via `uv` pour l'agrégation SQL/Parquet, la génération de synthèses exécutives `< 35 Ko` et de rapports Markdown, et la validation qualité en `10` portes.
   - **Amazonia Doc Studio (`docs/index.html`)** : application statique autonome (`file://` et HTTPS) réunissant le Livret Joueur modulaire (`8.1.0`), l'Explorateur des `30` emplacements et archives (`v8.0` / `v7.0` / `v6.5` / `v6.4` / `v6.3`), le tableau de bord des campagnes et le lecteur de parties `docs/human_logger.html` (`human_trace_1.0`).
   - **Zéro facturation API LLM** : aucun SDK ni appel HTTP vers une API LLM payante n'est autorisé dans le code Python (vérifié par AST à chaque `verify_lot.py`).

---

## Socle actif `v8.1.0` Cœur Blanc & Archives sanctuarisées (`v8.0` / `v7.0..v7.4` / `v6.x`)

- **Socle canonique actif `v8.1.0` (`SOCLE_V8_1_COEUR_BLANC_FIGE`)** (`contracts/kernel_locks.sha256` & `contracts/v8_1_socle_locks.sha256`, préréglage par défaut `RULES_PRESET_V8_1`) :
  - Châssis `P5_12233` (`1-2-2-3-3`, `11 × N` Arbres/Souches), départ `BULLDOZER_P2_ABATTEUSE_P3` (avec sondes § 6 `p=1/p=2` et `p=3/p=4`), sac à `2N` machines sans Sabotage initial, *La fumée du cigare* fixe `6` colonnes (entrée unique des Rêves en colonne `6` à `2` places max, partage *Dérive* `1` pion vs *Étouffement* `2` pions), `0` Défenseur couché (retour en main sur toute frappe non piégée), `0` *Frappe à blanc* (Abatteuse retirant `1` Souche par percée + Option A douce paramétrable), Altération en *Marche arrière*, tirages bonus garantis Temps `1b`/`1c` (`1` machine aux T1–T5, `2` aux T6–T8), suppression du *Nid joker* au *Sommeil*, `30` emplacements neutres `V8.1` (`G1..G15`, `R1..R10`, `M1..M5`), `18` invariants miroirs (`INV-01..INV-18`), et `32` trajectoires témoins figées (`contracts/reference_trajectories_v8_1.json`).
  - **Référentiel d'Évaluation V8.1 (`campaigns/referentiel_v80.py`) & Bots calibrés (`bots/`)** : audit des **`394` assises orientées**, Double Horizon T8 systématique, échelle `B0..B3`, triptyque de postures (`B2`, `B_COURSE`, `B_PREPA`), `5` ablations chirurgicales `CRN`, `3` sondes § 5, étude paravent à `5` régimes (`campaigns/paravent_coordination.py`), audit d'agentivité à `7` boussoles (`campaigns/strategic_agency.py`), et banc de sondes de contingence § 6 (`scripts/run_v8_1_contingency_probes.py`).
- **Archives sanctuarisées intactes** : `v8.0.0` (`contracts/v8_0_socle_locks.sha256`, `contracts/reference_trajectories_v8.json`), `v7.0–v7.4` (`contracts/v7_0_socle_locks.sha256`, `contracts/reference_trajectories_v7.json`, `archive/effects_v7_0/`), `v6.5` (`archive/effects_v6_5/`), `v6.4` (`archive/effects_v6_4/`) et `v6.2` (`contracts/v6_2_socle_locks.sha256`).

---

## Démarrage rapide

```bash
# 1. Installer l'environnement CPython 3.12 (et PyPy 3.11 pour le fuzzer / les campagnes locales)
uv sync --frozen
uv python install pypy@3.11

# 2. Exécuter les 10 portes de validation qualité (SHA-256, AST, Zéro-API-LLM, Studio, Audit 394, Ruff, Pyright, Pytest, Fuzzer PyPy)
uv run python verify_lot.py

# 3. Afficher le devis 5 lignes d'un manifeste de campagne (0 exécution)
uv run python run_campaign.py campaigns/manifests/campagne_v8_1_coeur_blanc.json --quote-only

# 4. Lancer un tir de fumée local V8.1 sous PyPy 3.11 (0,00 € Cloud)
uv run python run_campaign.py campaigns/manifests/smoke_v8_1_coeur_blanc.json --backend local --local-pypy --skip-git-push
```

---

## Organisation du dépôt

| Répertoire | Rôle |
| :--- | :--- |
| `engine/` | Noyau déterministe scellé (`state.py`, `rng.py`, `primitives.py`, `core_engine.py`), catalogue neutre `engine/effects/*_v8_0.py` (`V8.1` actif) et télémétrie physique `telemetry.py` (`TelemetryProtocol`, `V80TelemetrySummary`). |
| `bots/` | Agents muets coopératifs `B0`, `B1`, `B2`, `B_COURSE`, `B_PREPA`, `B2_OPEN`, `B3`, croyances bayésiennes sous paravent (`belief_and_ticks.py`) et interrupteurs chirurgicaux (`surgical_switches.py`). |
| `campaigns/` | Exécuteur worker (`worker_main.py`), outils statistiques (`stats_tools.py`), coordination/agentivité (`paravent_coordination.py`, `strategic_agency.py`), Référentiel `V8.0`/`V8.1` (`referentiel_v80.py`), rapports (`reporting.py`) et manifestes `campaigns/manifests/`. |
| `contracts/` | Contrats SSOT `v8.1` (et archives `v8.0`/`v7.0`/`v6.2`/`v6.4`/`v6.5`), empreintes `.sha256`, gardes éditoriales (`studio_rules_guards.json`) et trajectoires gelées (`reference_trajectories_v8_1.json`, `v8`, `v7`). |
| `docs/` | Amazonia Doc Studio (`index.html`), sources éditoriales `v8.1`/`v8.0`, digests exécutifs (`docs/digests/`), rapports (`docs/rapports/`) et traces `human_trace_1.0` (`docs/traces/`). |
| `tests/` | Suites unitaires, témoins des `30` emplacements, invariants `INV-01..INV-18` (`V8.0` & `V8.1`), empreintes bit-à-bit et validation bout-en-bout des campagnes. |
