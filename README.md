# `amazonia-sim-lab` — Laboratoire de Simulation & Doc Studio (*Amazonia : Dernier Rempart*)

Laboratoire déterministe d'évaluation mathématique, d'équilibrage multi-assises (`3` à `6` joueurs, `197` assises canoniques) et d'édition documentaire pour le jeu coopératif asymétrique à communication limitée **Amazonia : Dernier Rempart**.

---

## Architecture duale stricte

1. **Runtime Simulation & Worker Cloud (`engine/`, `bots/`, `campaigns/worker_main.py`)** :
   - **100 % Python 3.11 stdlib pure** (optimisé pour **PyPy 3.11** JIT, compatible CPython 3.12).
   - État physique compact de `384` octets (`bytearray(384)`, `6` lignes de cache CPU), générateur pseudo-aléatoire contre-compteur `SplitMix64` à flux orthogonaux (`Common Random Numbers` / `CRN`), zéro dépendance C++ externe, zéro dérive `PYTHONHASHSEED`.
2. **Runtime Local d'Agrégation, Audit & Studio (`run_campaign.py`, `verify_lot.py`, `scripts/`, `tests/`, `docs/`)** :
   - **CPython 3.12 + DuckDB** via `uv` pour l'agrégation SQL/Parquet, la génération de synthèses exécutives `< 35 Ko` et de rapports Markdown, et la validation qualité en `10` portes.
   - **Amazonia Doc Studio (`docs/index.html`)** : application statique autonome (`file://` et HTTPS) réunissant le Livret Joueur modulaire (`v7.0.0`), l'Explorateur des `30` tuiles bi-composant, le tableau de bord des campagnes et le lecteur de parties `docs/human_logger.html` (`human_trace_1.0`).
   - **Zéro facturation API LLM** : aucun SDK ni appel HTTP vers une API LLM payante n'est autorisé dans le code Python (vérifié par AST à chaque `verify_lot.py`).

---

## Socle scellé `v7.0` & Couche d'exploration consolidée `v7.1..v7.4`

- **Socle canonique scellé `v7.0.0`** (`contracts/kernel_locks.sha256` & `contracts/v7_0_socle_locks.sha256`) :
  - Piste à `5` parcelles `P5_12233` (`1-2-2-3-3`, `11 × N` Arbres/Souches), départ décalé Bulldozer `p=2` / Abatteuse `p=3`, Réglette commutable `3` profils (`PROFIL_A_V7`, `PROFIL_B_MEDIAN`, `PROFIL_C_V65`), `30` tuiles `ACTIVE_VERIFIED` (`G1..G15`, `R1..R10`, `M1..M5`), `18` invariants miroirs (`INV-01..INV-18`).
- **Extensions paramétrables `v7.1..v7.4` & Référentiel consolidé `I1..I11`** (activables par configuration sans altérer le comportement par défaut `v7.0`, vérifiées bit-à-bit par `contracts/reference_trajectories_v7.json`) :
  - Préréglages `V7_3`, `V7_4_INTEGRAL`, `V7_4_UNIFIED` (*Le Patron*, pioche bonus `MAX_2D6`, rappel payant `PAID_2DEF`, Charge systématique, *Sommeil du Patron* au rang `1`, option `R7 Le Curupira`, double horizon *Jeu Édité + Poursuite Tour 8*).
  - **Bots calibrés `B0..B3` & Interrupteurs chirurgicaux** (`bots/b2_rollouts.py`, `bots/bot_b3_rh.py`, `bots/surgical_switches.py`) : évaluateur de fin de tour unifié `B2`/`B3` centré par tour, arrêt adaptatif exact de Student sur `B3`, mémoïsation déterministe de `BeliefSummary`, et `9` ablations chirurgicales `CRN` (`AVEUGLE`, `SOURD`, `OMNISCIENT`, `FIGE`, `SILO`, `SANS_RAPPEL`, `RAPPEL_IMMEDIAT`, `MYOPE_SOUCHES`, `ORDRE_FIXE`) + courbe continue `S(α)` + passager `B0` mixte (`CPA_P`).
  - **Référentiel consolidé d'évaluation `v7.4`** (`campaigns/referentiel_v74.py`, `campaign_kind: "REFERENTIEL_V74"`) : mesure simultanée des **`11` intentions ludiques `I1..I11`**, des **`22` critères directeurs ★ (`M1.1..M11.2`)**, de l'indice de réalisation normalisé `r(x) ∈ [0, 1]` avec règle de non-compensation (`min r == 0`), des verdicts `IC95` à `3` états (`VALIDATED` / `INCONCLUSIVE` / `REJECTED`), des valeurs de Shapley exactes à `N` fixé, de la divergence de Jensen-Shannon `D_JS` et de la correction `FDR` de Benjamini-Hochberg.

---

## Démarrage rapide

```bash
# 1. Installer l'environnement CPython 3.12 (et PyPy 3.11 pour le fuzzer / les campagnes locales)
uv sync --frozen
uv python install pypy@3.11

# 2. Exécuter les 10 portes de validation qualité (SHA-256, AST, Zéro-API-LLM, Studio, Audit 197, Ruff, Pyright, Pytest, Fuzzer PyPy)
uv run python verify_lot.py

# 3. Afficher le devis 5 lignes d'un manifeste de campagne (0 exécution)
uv run python run_campaign.py campaigns/manifests/audit_referentiel_v7_4.json --quote-only

# 4. Lancer un tir de fumée local sous PyPy 3.11 (0,00 € Cloud)
uv run python run_campaign.py campaigns/manifests/smoke_referentiel_v7_4.json --backend local --local-pypy --no-push
```

---

## Organisation du dépôt

| Répertoire | Rôle |
| :--- | :--- |
| `engine/` | Noyau déterministe scellé (`state.py`, `rng.py`, `primitives.py`, `core_engine.py`), catalogue `engine/effects/*_v7_0.py` et télémétrie physique `telemetry.py` (`TelemetryProtocol`, `V74TelemetrySummary`). |
| `bots/` | Agents muets coopératifs `B0`, `B1`, `B2`, `B3` (`RH-IS-MCTS`), croyances bayésiennes sous paravent (`belief_and_ticks.py`) et interrupteurs chirurgicaux (`surgical_switches.py`). |
| `campaigns/` | Exécuteur worker (`worker_main.py`), outils statistiques (`stats_tools.py`), études modulaires/agentivité/coordination (`modular_studies.py`, `strategic_agency.py`, `paravent_coordination.py`), Référentiel `v7.4` (`referentiel_v74.py`), rapports (`reporting.py`) et manifestes `campaigns/manifests/`. |
| `contracts/` | Contrats SSOT `v7.0` (et archives `v6.2`/`v6.4`/`v6.5`), empreintes `.sha256`, gardes éditoriales (`studio_rules_guards.json`) et trajectoires gelées (`reference_trajectories_v7.json`). |
| `docs/` | Amazonia Doc Studio (`index.html`), sources éditoriales `v7.0`, digests exécutifs (`docs/digests/`), rapports (`docs/rapports/`) et traces `human_trace_1.0` (`docs/traces/`). |
| `tests/` | Suites unitaires, témoins des `30` tuiles, invariants `INV-01..INV-18`, empreintes de référence bit-à-bit et validation bout-en-bout des campagnes. |
