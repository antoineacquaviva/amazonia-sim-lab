# Journal — Campagne 2/3 « Radiographie des 30 tuiles v7.0 face au Cœur v7.4 »

Branche : `campagne/2-tuiles-v7-4` (jamais `main`). STATUS.md non modifié (cohabitation avec les campagnes 1/3 et 3/3).

## 2026-12-04 05:47 UTC — Ouverture
- `git pull --ff-only origin main` (HEAD `771c558`, Lot 19 v7.4) puis `git checkout -b campagne/2-tuiles-v7-4`.
- Modification locale préexistante de `docs/digests/index.json` (entrées audit v7.0 non publiées) mise de côté par `git stash` (« pre-campagne2 index.json local ») pour ne pas polluer la branche.

## 05:49 — Pré-requis de code : `campaigns/modular_studies.py` aligné sur `tiles_canon_v7_0.json`
- `load_tile_canon_metadata` lit désormais `contracts/tiles_canon_v7_0.json` (au lieu de v6.5) ; repli embarqué régénéré mécaniquement depuis le contrat v7.0 (champs `nature`, `est_twist`, `twist_niveau`, `roles_portes`, `tags`, `entrees`, `sorties` + `carte_des_roles.roles`).
- Le vocabulaire v7.0 diffère fortement de v6.4/v6.5 : `PERCHOIR` → `VIGIE`, `ALTERATION` → `ALTEREE`, `POSITION_REVE` → `RANG_REVE` (présent sur 25/30 tuiles), apparition de la Posture (`DEFENSEUR_DEBOUT/COUCHE`), `DEPOT`, `DE_ECARTE`, `ETOUFFEMENT`. **Choix retenu** :
  - 5 moteurs disjoints conservés (clés stables), règles de classement réécrites ; le moteur « Perchoir & Relais » devient `POSTURE_VIGIE_REDEPLOIEMENT`. Partition : Essaim & Nids (G13 G14 G15 M1–M5), Duel/Terrain/Thermique (G1 G2 G5 G6 G9), Posture/Vigie/Redéploiement (G3 G4 G7 G11), Sommeil & Rêves (G8 R1–R6 R9 R10), Altération & Lois (G10 G12 R7 R8).
  - 7 moteurs pivots recouvrants redéfinis avec un prédicat à deux niveaux (jetons reconnus en entrée ou sortie / jetons reconnus en **sortie seulement**) : `RANG_REVE`, `RANG_MACHINE` et `DEFENSEUR_DEBOUT` ne comptent qu'en sortie, sinon le moteur Sommeil engloberait 25 tuiles. `MOTEUR_CHAMANES_ANNULATION` devient `MOTEUR_CHAMANES` (Tambour & Chant), `MOTEUR_PERCHOIR_REDEPLOIEMENT` devient `MOTEUR_VIGIE_POSTURE`.
  - 7 rôles officiels v7.0 lus tels quels (`twists_forts_2K3`, `twists_legers_C6`, `alliances_3K2`, `leviers_reve`, `lois_passives`, `autonomie_A0`, `passerelles_horloge`).
- Test de parité (`tests/test_v6_4_modular_campaigns.py`) renforcé : version 7.0 du contrat, égalité ordonnée des entrées/sorties/rôles/tags/twist, égalité de la carte des rôles, partition disjointe attendue. 15/15 verts.
- Aucun fichier sous verrou SHA-256 modifié (le texte des 30 tuiles est intact).

## 05:51 — Devis
- Premier devis (reps 24/12/12/12/16) : 273 176 parties, ~0,42 € → au-dessus de la cible 150–200 k parties.
- Ajustement : 01 = 22 reps (~1 400 paires CRN/tuile), 02 = 10, 03 = 10, 04 = 5 (≈ 985 paires/moteur, 40 variantes sans filtre de présence), 05 = 16.
- Devis final : **197 240 parties, Cloud Batch Spot n2-highcpu-16, ~0,35 €, 0 € API LLM** → lancement automatique (≤ 1,50 € et ≤ 75 min).

## 05:52 — Tir final (détaché)
- Commit pré-requis `ac163dc`.
- `tmux new -d -s campagne "uv run python run_campaign.py campaigns/campagne_2_tuiles_v7_4.json --backend batch 2>&1 | tee .tmp_runs/campagne.log; echo FINI > .tmp_runs/campagne.done"`.
- **run_id de suite : `20261204T055236Z_37815162`** (reprise : `--resume-run-id 20261204T055236Z_37815162`).
- Cloud Build relancé automatiquement (empreinte worker modifiée, attendu).

## 06:26 — Porte de validation pendant le tir
- `uv run python verify_lot.py` : **10/10 portes 100 % vert** (pytest 32/32 suites, fuzzer PyPy 1 000 parties).

## 05:54 → 10:15 — Exécution Cloud Batch Spot (5 étapes, aucune préemption ni reprise nécessaire)

| Étape | Parties | Temps de calcul (s) |
|---|---:|---:|
| 01 solo / LOO 30 tuiles | 93 148 | 5 458 |
| 02 carrés 2×2 fond neutre | 30 770 | 2 197 |
| 03 carrés 2×2 fond actif | 30 770 | 3 134 |
| 04 moteurs | 39 400 | 3 362 |
| 05 cycle de vie (+3 152 parties instrumentées Référentiel) | 3 152 | 1 260 |

> [!WARNING]
> **Dépassement du devis.** Durée murale réelle **4 h 23** (cible 45–75 min, devis « ~6,8 min »). Cause : le devis suppose 32 machines × 16 vCPU en parallèle alors que `spot_resilience.max_parallelism = 6` (repris du manifeste v6.5) plafonne à 6 machines, et le débit PyPy réel par partie (règles v7.4, double horizon) est bien inférieur à l'hypothèse du devis. Coût Cloud estimé a posteriori : ≈ 410 vCPU·h Spot n2 ≈ **2,5 à 3,5 €** (au-dessus du plafond de 1,50 €, à vérifier dans la facturation GCP). 0 € API LLM. Recommandation pour les prochains tirs : relever `max_parallelism` (≥ 24) ou recalibrer le débit du devis sur une étape pilote.

- Fin de suite : `run_campaign.py` a publié digests, rapports et traces, commité (`e9d5d4f`) et poussé **sur la branche `campagne/2-tuiles-v7-4`** (la ligne de log « poussée sur origin main » est un libellé figé : la cible réelle est la branche courante).
- La session agent a été interrompue pendant le tir ; reprise à 10:37 UTC : `.tmp_runs/campagne.done` présent, `suite_state.json` = 5/5 étapes terminées, aucune reprise `--resume-run-id` nécessaire.

## 10:38 — Analyse et livrables
- `scripts/analyse_campagne_2_tuiles_v7_4.py` (CPython + DuckDB, stdlib + `campaigns.stats_tools`) : lit les 5 `cells.parquet`, calcule par tuile Δ solo, Δ éco, levier synergique apparié partie à partie, effets CVaR20 (bootstrap par assise), effets sur les parts de fin, I_2x2 des 15 lisières (fond neutre et actif), moteurs (seul / retrait / surplus vs somme des tuiles), cycle de vie (constructions, activations, Repousse, tremplins) et choix internes des effets. IC95 groupés par assise, Holm-Bonferroni (effets principaux) et Benjamini-Hochberg (indicateurs secondaires). Les valeurs Δ solo / Δ éco / L_syn recoupent exactement le digest automatique de l'étape 01.
- Sorties : `docs/rapports/annexe_campagne_2_tuiles_v7_4.{md,json}` et `docs/rapports/synthese_auteur_campagne_2_tuiles_v7_4.md` (fiches des 30 tuiles, verdicts 9 GARDER / 6 SIMPLIFIER / 4 RENFORCER / 8 REFONDRE / 3 REMPLACER, carte des moteurs, combinaisons, équilibre par Peuple, 10 pistes).
- Activations de Tuiles à blanc : 0 (aucun biais bot).
- Fichiers non suivis préexistants d'autres sessions (`audit_complet_v7_0`, `calibration_pari_gardiens_v5_4`, `data/digest_*.json` historiques) : laissés hors de la branche et mis de côté par `git stash push -u` (« campagne2: artefacts non suivis preexistants », récupérables par `git stash pop`), de même que la modification locale de `docs/digests/index.json` mise de côté au démarrage (« pre-campagne2 index.json local »).
