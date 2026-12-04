# Journal de session — Campagne 1/3 : évaluation complète v7.4

- **Branche** : `campagne/1-evaluation-v7-4` (aucun push sur `main`, `STATUS.md` non modifié, aucun fichier scellé touché).
- **Machine** : VM AWS Graviton3, 8 vCPU ARM64, PyPy 3.11 natif — 100 % local, 0 € Cloud, 0 € API LLM.
- **Manifeste** : [`campaigns/campagne_1_evaluation_v7_4.json`](../../campaigns/campagne_1_evaluation_v7_4.json) (`campaign_suite`, graine `20261205`, socle `V7_4_UNIFIED` / `PROFIL_A_V7` / Sommeil ASAP / option R7 / 197 assises 3J–6J répété dans chaque étape).

## Chronologie

| Heure (UTC) | Événement |
|---|---|
| 05:40 | `git pull --ff-only origin main`, création de la branche `campagne/1-evaluation-v7-4` |
| 05:41 | Devis `--quote-only` (local, 8 workers) : 15 366 parties, durée annoncée ~5 min (devis naïf, ne compte pas le surcoût des sous-études) |
| 05:41–05:44 | Micro-pilote PyPy (`BENCHMARK_ASSISES` = 11 assises, `--skip-git-push`, nom `pilote_tmp_c1_v74`, artefacts supprimés ensuite) |
| 05:45 | Tir final lancé dans `tmux` (session `campagne`), log `.tmp_runs/campagne.log`, témoin `.tmp_runs/campagne.done` |

## Micro-pilote : débit mesuré (CPU par partie ou par unité, PyPy, 1 cœur)

| Étape | 3J | 4J | 5J | 6J |
|---|---|---|---|---|
| 01 Référentiel — coût par répétition à ablations complètes | 8,6 s | 12,6 s | 20,9 s | 34,4 s |
| 02 Échelle — B0 / B1 / B2 / B2_OPEN par partie | 0,04 / 0,13 / 0,38 / 0,44 s | 0,05 / 0,23 / 0,47 / 0,51 s | 0,06 / 0,31 / 1,27 / 0,71 s | 0,09 / 0,43 / 2,49 / 1,72 s |
| 02 Échelle — B3 par partie | 3,2 s | 3,9 s | 7,2 s | 10,3 s |
| 03 Agentivité — par répétition (8 variantes jumelles + palette) | 4,2 s | 6,3 s | 9,4 s | 11,7 s |

Pondéré par les 197 assises (20 × 3J, 45 × 4J, 72 × 5J, 60 × 6J) sur 8 cœurs :

- 01 avec `ablation_reps_cap = 4` ≈ 39 min ; avec `3` ≈ 29 min.
- 02 avec 16 répétitions ≈ 28 min ; avec 12 ≈ 24 min (B3 plafonné à 4 répétitions par table, soit ~46 % du coût).
- 03 avec 2 répétitions ≈ 7 min. Post-traitement DuckDB / rapports ≈ 1–2 min par étape.

## Dimensionnement retenu (cible 45–75 min)

| Étape | Répétitions / assise | Réglages | Estimation |
|---|---|---|---|
| 01_referentiel_v74 | 8 | `ablation_reps_cap = 3` (au lieu de 4), rollouts 4/2, 8 dilemmes/partie | ~29 min |
| 02_echelle_b0_b3_double_horizon | 12 (au lieu de 16) | B3 : 4 rép./table, 2–4 déterminisations, 4 candidats, horizon 1 | ~24 min |
| 03_agentivite_7_boussoles | 2 | 7 boussoles + témoin passif, 1 siège/rép. | ~7 min |
| **Total** | | | **~65 min** |

Raison : on garde 8 répétitions par assise au Référentiel (au-dessus du plancher de 4) et 3 répétitions à ablations complètes. On réduit B0–B2_OPEN de 16 à 12 répétitions à l'étape 02, parce que la comparaison appariée B3 − B2 ne dépend que des 4 premières répétitions par table (plafond B3).

## Suivi du tir

| Heure (UTC) | Événement |
|---|---|
| 05:45:20 | Étape 01 lancée (197 unités, 1 576 parties de base + 591 répétitions de contrôle) |
| 06:05:20 | Étape 01 terminée : calcul **20 min 00 s**, rapports publiés à 06:05:21 |
| 06:05:22 | Étape 02 lancée (985 unités, 10 244 parties) |
| 06:18:10 | Étape 02 terminée : calcul **12 min 48 s**, rapports et 16 traces publiés à 06:18:30 |
| 06:18:30 | Étape 03 lancée (197 unités) |
| ~06:20 | **Redémarrage du serveur/VM** : la session tmux est tuée pendant l'étape 03 (100 unités sur 197 sauvegardées dans les checkpoints) |
| 12:20 | Reprise de session agent : relecture du log, `suite_state.json` confirme que 01 et 02 sont terminées |
| 12:20:44 | Relance dans tmux : `run_campaign.py … --resume-run-id 20261204T054520Z_32756fcc`. Les étapes 01 et 02 sont sautées, l'étape 03 reprend 100 unités depuis les checkpoints |
| 12:22:07 | Étape 03 terminée (97 unités restantes en **82 s**). Le suivi automatique (`git_commit_and_push`) commite et pousse sur la branche `campagne/1-evaluation-v7-4`, sans toucher à `main` |
| 12:22–12:32 | Analyse, synthèse auteur, commit des artefacts 01/02 restés non suivis (la reprise ne les re-stage pas), `uv run python verify_lot.py` : **10/10 portes 100 % vert** |

### Bilan de durée

Calcul net hors interruption : ~20 + 13 + ~3 min ≈ **36 min**, plus environ 1 min de post-traitement par étape. C'est **sous** la fourchette visée de 45–75 min : le micro-pilote avait surestimé le coût par partie, sans doute parce que les mesures par unité (`cell_wall_sec`) y étaient gonflées par la contention sur seulement 11 unités. Pour la campagne suivante, on peut revenir à `ablation_reps_cap = 4` et à 16 répétitions à l'étape 02 en restant sous 60 min.

### Écarts et remarques

- Le message du suivi automatique dit « poussée sur origin main ». En réalité, `git_commit_and_push` pousse sur la **branche courante** (vérifié dans le log : `git push origin campagne/1-evaluation-v7-4`).
- En reprise (`--resume-run-id`), les artefacts des étapes déjà terminées ne sont pas inclus dans le commit automatique. Ils ont été commités à la main.
- Aucun fichier scellé n'a été modifié, `STATUS.md` n'a pas été touché, aucune ressource GCP n'a été utilisée.

## Livrables

- Synthèse auteur : [synthese_auteur_campagne_1_evaluation_v7_4.md](synthese_auteur_campagne_1_evaluation_v7_4.md)
- Rapports : `docs/rapports/rapport_campagne_1_evaluation_v7_4*.md` (maître + 3 étapes)
- Digests : `docs/digests/digest_campagne_1_evaluation_v7_4*.json`, `data/digests/digest_campagne_1_evaluation_v7_4*.json`, `data/digest_campagne_1_evaluation_v7_4*.json`
- Traces : `docs/traces/traces_campagne_1_evaluation_v7_4__02_*.jsonl` (16 parties), `docs/traces/traces_campagne_1_evaluation_v7_4__03_*.jsonl` (6 parties jumelles)
