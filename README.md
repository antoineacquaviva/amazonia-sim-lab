# `amazonia-sim-lab` — Laboratoire de Simulation (*Amazonia : Dernier Rempart*)

Laboratoire déterministe d'évaluation mathématique et d'équilibrage multi-assises (`3` à `6` joueurs, **`394` assises orientées = `197` paires chirales**) pour le jeu coopératif asymétrique à communication limitée **Amazonia : Dernier Rempart** (`V9.0`).

> 📄 Contexte IA complet du dépôt (mis à jour à chaque push sur `main`) : [`repo-context.txt`](https://github.com/antoineacquaviva/amazonia-sim-lab/releases/download/ai-context/repo-context.txt) (partie 1, cœur V9 ; son en-tête liste les liens des 4 parties de la [release `ai-context`](https://github.com/antoineacquaviva/amazonia-sim-lab/releases/tag/ai-context))

---

## Architecture duale stricte

1. **Runtime Simulation & Worker Cloud (`engine/`, `bots/`, `campaigns/worker_main.py`)** :
   - **100 % Python 3.11 stdlib pure** (optimisé pour **PyPy 3.11** JIT, compatible CPython 3.12).
   - État physique compact de `384` octets (`bytearray(384)`, `6` lignes de cache CPU), générateur pseudo-aléatoire `SplitMix64` adressable par événement (`Common Random Numbers` / `CRN`), zéro dépendance C++ externe, zéro dérive `PYTHONHASHSEED`.
2. **Runtime Local d'Agrégation & Validation (`run_campaign.py`, `verify_lot.py`, `scripts/`, `scripts_cloud/`, `tests/`)** :
   - **CPython 3.12 + DuckDB** via `uv` pour l'orchestration locale ou Cloud (`Cloud Run Jobs` / `Cloud Batch Spot`), l'agrégation SQL/Parquet, la génération de synthèses exécutives `< 35 Ko` (`data/digests_executifs/`), de rapports Markdown (`data/rapports/`), de traces `human_trace_1.0` (`data/traces/`), de dossiers IA (`exports_ia/`) et la validation qualité en `10` portes (`verify_lot.py`).
   - **Site GitHub Pages (`docs/index.html`)** : page statique légère à deux onglets (*Livret de règles* et *Explorateur de tuiles*).
   - **Zéro facturation API LLM** : aucun SDK ni appel HTTP vers une API LLM payante n'est autorisé dans le code Python (vérifié par AST à chaque `verify_lot.py`).

---

## Socle actif `v9.0.0` (`V9.0-Blanc`)

- **Socle canonique scellé `v9.0.0`** (`contracts/kernel_locks.sha256` & `contracts/v9_0_socle_locks.sha256`, préréglage `RULES_PRESET_V9_0 = "V9_0"`) :
  - Châssis `P5_12233` (`1-2-2-3-3`, `11 × N` Arbres/Souches), départ `BULLDOZER_P2_ABATTEUSE_P3` (sondes `V9_S1` `p=3/p=4` et `V9_S2` `p=1/p=2`), **`7` tours et `5` Étapes**, horloge portée par **`6` tuiles Colonne évolutives** recto-verso (*La fumée du cigare*, `0` Débordement), **`0` tirage bonus**, `1` dé permanent (`2` pour `O`), sac opaque à `2N` machines + *Le Patron* persistant dès le Tour 1 (double sanction *Coupe rase* + démontage) + Défenseurs saboteurs infiltrés à l'Accalmie, retour direct groupé au sac par colonne, pose muette en `2` vagues définitives (*Duel* `M` d'entrée seule, *Vigie* `O` rayon + `2` frontières, *Chamanes* `H` à accès universel dès la 1re vague), **`2` Pièges répulsifs exclusifs à `R`**, ***La Piste des Gardiens* `3 × 2`** (*Parade*, *Furtivité*, *Entraide*) + *Témoin d'Éveil*, **`5` Verbes & `4` Fenêtres**, `30` emplacements neutres `V9.0-Blanc`, `18` invariants (`INV-01..INV-18`) et `32` trajectoires figées (`contracts/reference_trajectories_v9_0.json`).
  - **Référentiel d'Évaluation V9.0 (`campaigns/referentiel_v90.py`) & Bots (`bots/`)** : audit des **`394` assises orientées**, Double Horizon T7 systématique, échelle `B0..B3`, postures (`B2`, `B_COURSE`, `B_PREPA`), `6` sondes CRN (`V9_S1..V9_S6`), étude paravent à `5` régimes (`campaigns/paravent_coordination.py`), audit d'agentivité à `7` boussoles (`campaigns/strategic_agency.py`), études modulaires « Tuiles à blanc » (`campaigns/modular_studies.py`) et matrice Pré-Chantier `3 × 2` (*Parade*, *Furtivité*, *Entraide*).

---

## Démarrage rapide

```bash
# 1. Installer l'environnement CPython 3.12 (et PyPy 3.11 pour le fuzzer / les campagnes locales)
uv sync --frozen
uv python install pypy@3.11

# 2. Exécuter les 10 portes de validation qualité (SHA-256, AST, Zéro-API-LLM, Bundle V9, Audit 394, Anti-vestiges, Ruff, Pyright, Pytest, Fuzzer PyPy)
uv run python verify_lot.py

# 3. Afficher le devis 5 lignes d'un manifeste de campagne (0 exécution)
uv run python run_campaign.py campaigns/manifests/campagne_v9_0_coeur_blanc.json --quote-only

# 4. Lancer un tir de fumée local V9.0 sous PyPy 3.11 (0,00 € Cloud)
uv run python run_campaign.py campaigns/manifests/smoke_v9_0_coeur_blanc.json --backend local --local-pypy --skip-git-push
```

---

## Organisation du dépôt

| Répertoire | Rôle |
| :--- | :--- |
| `engine/` | Noyau déterministe scellé (`state.py`, `rng.py`, `primitives.py`, `core_engine.py`), catalogue neutre `engine/effects/*_v9_0.py` et télémétrie physique `telemetry.py` (`TelemetryProtocol`, `V90TelemetrySummary`). |
| `bots/` | Agents muets coopératifs `B0`, `B1`, `B2`, `B_COURSE`, `B_PREPA`, `B2_OPEN`, `B3`, croyances bayésiennes sous paravent (`belief_and_ticks.py`), évaluation humaine (`human_eval.py`) et interrupteurs chirurgicaux (`surgical_switches.py`). |
| `campaigns/` | Exécuteur worker (`worker_main.py`), outils statistiques (`stats_tools.py`), Référentiel `V9.0` (`referentiel_v90.py`), coordination/agentivité (`paravent_coordination.py`, `strategic_agency.py`), études modulaires (`modular_studies.py`, `modular_analytics.py`), rapports (`reporting.py`, `digest_builder.py`, `ai_bundle.py`) et manifestes `campaigns/manifests/`. |
| `contracts/` | Contrats SSOT `v9.0` (`rules_canon_v9_0.json`, `physical_and_edge_invariants_v9_0.json`, `tiles_canon_v9_0.json`, `tiles_canon_v9_0.schema.json`), empreintes `.sha256`, garde lexicale (`termes_retires.json`), API noyau (`core_state_api.md`) et trajectoires gelées (`reference_trajectories_v9_0.json`). |
| `docs/` | Sources éditoriales `docs/sources_v9/`, panneau généré `panel_canon_v9_0.md` et page GitHub Pages `docs/index.html`. |
| `data/` & `exports_ia/` | Bundle compilé `data/spec_bundle_v9_0.json` et sorties de campagnes (`data/digests/`, `data/digests_executifs/`, `data/rapports/`, `data/traces/`, `exports_ia/`). |
| `tests/` | Suites unitaires, invariants `INV-01..INV-18` (`V9.0`), empreintes bit-à-bit des `32` trajectoires figées et validation bout-en-bout des campagnes. |
