---
name: palier-2
description: >-
  Construit et valide les joueurs virtuels coopératifs muets, les capteurs de charge mentale
  et l'évaluation par micro-forks sans biais placebo sur le socle actif v7.0.
---

# Skill `palier-2` — Bots Coopératifs Muets, Capteurs Cognitifs & Micro-Forks (`v7.0`)

## Pré-requis & Architecture Duale
1. Lire `GEMINI.md`, `STATUS.md`, `.agents/rules/rule-bots-telemetry.md`, `.agents/rules/rule-kernel.md` et `contracts/core_state_api.md`.
2. Respecter l'architecture duale stricte : `engine/`, `bots/` et `campaigns/` doivent rester **100 % Python 3.11 stdlib pure** (compatible PyPy 3.11, zéro `numpy`/`scipy`/`duckdb`).

## Composants Validés (`v7.0`)
1. **Capteurs Cognitifs (`engine/telemetry.py`)** : `mem_debt_score` (cible `0.0`), `law_stack_mean`/`max` (plafond `<= 2`), `fiddliness_ratio` (`3` ops par Insecte déplacé en Migration), `tile_activations` exactes et `arbres_end_act1` / `ratio_arbres_end_act1`.
2. **Bots Coopératifs Muets (`bots/`)** :
   - Isolation stricte sur `PlayerObservation` (zéro fuite des jetons piochés, du 2e jeton vu par l'Oiseau ou des dés adverses sous paravent fermé) ;
   - `B0` réflexe (`K_max = 0`), `B1` découverte (`DEFAULT_TAU_B1`), `B2` économie unifiée en arbres sauvés (`bots/b2_economy.py` + `bots/heuristic_engine.py` couvrant les 30 tuiles `v7.0`, Vigie conjointe rayons/rangs et Repousse Tours `1–7` + rollouts CRN `bots/b2_rollouts.py`), `B2_OPEN` et `B3` Rolling Horizon (`bots/bot_b3_rh.py` avec conservation exacte du sac sur `DEC_OISEAU_CHOIX_JETON_1_1`).
3. **Plans Expérimentaux (`campaigns/designs.py`)** : `ALL_197_ASSISES`, `balanced_neighbor_mirror_tables`, comparatif CRN des 3 profils de Réglette (`campaigns/v70_reglette_comparison.py`) et micro-forks sans biais placebo.
4. **Validation** : `uv run python verify_lot.py` 100 % vert.
