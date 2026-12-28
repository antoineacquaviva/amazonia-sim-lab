# État du Pipe Nocturne Autonome — `feat/4quater-v1-candidat`

- **Base de référence (`archive/v1.0-rc`) :** `main` @ `6faf3d1` (conforme à l'attendu).
- **Branche de travail :** `feat/4quater-v1-candidat` (aucun push vers `main`, `phase1-radiographie` ni `registre`).
- **Date de démarrage :** 2026-12-28.

## STATUT_GLOBAL

`EN_COURS`

## MISSION_1

- **Statut :** `EN_COURS`
- **Périmètre :** Socle technique, séparation d'horizons & curseur de tour interruptible (à règles `v1.0-rc` constantes, 653 témoins = `591` moteur + `62` bots).
- **Commits créés :**
  - Commit 1 (Lot 1.A) : *à compléter*
  - Commit 2 (Lot 1.B) : *à compléter*
- **Résumé des preuves :** *à compléter*

## MISSION_2

- **Statut :** `A_FAIRE`
- **Commits créés :** *aucun*
- **Résumé des preuves :** *à compléter*

## MISSION_3

- **Statut :** `A_FAIRE`
- **Commits créés :** *aucun*
- **Résumé des preuves :** *à compléter*

## MISSION_4

- **Statut :** `A_FAIRE`
- **Commits créés :** *aucun*
- **Résumé des preuves :** *à compléter*

## ARBITRAGES_TECHNIQUES_AUTONOMES

| Date | Sujet | Décision retenue | Fichiers touchés | Justification |
| --- | --- | --- | --- | --- |
| 2026-12-28 | Récupération de `charge_table.py` depuis `phase1-radiographie` (`f9bce11`) | Fetch ponctuel dans `FETCH_HEAD` et checkout sélectif des fichiers `instruments/charge_table.py`, `tests/test_phase1_charge_table.py` et du câblage CLI minimal (+35 lignes) dans `scripts/labo.py`. | `instruments/charge_table.py`, `tests/test_phase1_charge_table.py`, `scripts/labo.py` | Le test `test_inertie_labo_comparer_et_cli_charge_table` invoque la sous-commande `scripts/labo.py charge-table`. Récupérer uniquement ces 35 lignes garde l'arbre minimal sans importer les rapports Phase 1. |
| 2026-12-28 | Garde de gel dans `tests/test_famille3_bots.py` et `tests/test_phase1_charge_table.py` | Verrouillage inconditionnel de `docs/sources_v9/` face à `archive/v1.0-rc` ; contrôle de gel de `engine/` et `contracts/` limité à `branch == "main" and HEAD == archive/v1.0-rc`. | `tests/test_famille3_bots.py`, `tests/test_phase1_charge_table.py` | Autorise les refontes légitimes du moteur sur `feat/4quater-v1-candidat` tout en préservant l'immuabilité des documents scellés et du socle gelé. |
| 2026-12-28 | Séparation stricte Arrêt officiel / Prolongation T7 | Ajout des champs figés `ray_razed_at_triomphe` et `clause_counters_at_triomphe` sur `GameState` (exclus de `canonical_snapshot()`), du motif `tile_rooted_reason` (premier motif préservé) sur `GameMetrics`, et de `t7_projection: T7Projection | None = None` sur `GameSample` (sans retirer `t7_score_final` / `t7_score_pct` existants). | `engine/state.py`, `engine/core.py`, `bots/beliefs.py`, `campaigns/metrics_s3.py` | Garantit l'égalité exacte de tous les champs officiels entre `continue_after_triomphe=False` et `True` sans casser les consommateurs existants de `GameSample`. |
| 2026-12-28 | Enregistrement `ruleset_profile` dans le labo et le registre | Ajout de `ruleset_profile` dans `CONFIG_KEYS`, `_coerce`, `parse_overrides` et `MOTS_DES_OPTIONS`. | `campaigns/labo.py`, `campaigns/registre.py` | Préserve l'invariant `set(config_defaults()) == set(CONFIG_KEYS)` vérifié par `tests/test_lot2_labo.py`. |
| 2026-12-28 | Durcissement `campaigns/registre.py` | `Reference.meme_outil` retourne `False` si `outil` ou `cible` vaut `None`/vide ; `etat()` exige une valeur numérique extraite (`_a_valeur_extraite`) ainsi que des empreintes `bots` et `outil` non vides. | `campaigns/registre.py`, `tests/test_registre.py` | Empêche `None == None` et les fiches sans mesure extraite (`charge-table-v1`, `c2-ablation-v1`, `c2-sonde-enjeux-v1`) d'apparaître `"à jour"`. |

## INCIDENTS_OU_RELIQUATS

*Aucun incident.*
