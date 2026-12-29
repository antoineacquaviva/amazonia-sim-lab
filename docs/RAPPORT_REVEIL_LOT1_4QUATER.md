# Rapport de réveil — Pipe nocturne autonome, Lot 1 (`4quater` / `v1_0_candidat`)

> **Lecture rapide (3 min) — Branche locale `feat/4quater-v1-candidat` (base `archive/v1.0-rc` = `main` @ `6faf3d1`).**
> Aucun push n'a été effectué vers `main`, `phase1-radiographie` ni `registre`. Aucun workflow GitHub Actions distant n'a été déclenché. `docs/sources_v9/` est strictement intact.

## 1. Statut global des Missions 1 à 4

| Mission | Statut | Commits locaux (`feat/4quater-v1-candidat`) | Contenu livré |
| --- | --- | --- | --- |
| **Mission 1** | `VERT` | `561dea9`, `b79d2da` | Profilage `ruleset_profile`, séparation stricte arrêt officiel / prolongation T7, garde registre, formule de Combat unifiée et `TurnCursor` clonable/interruptible |
| **Mission 2** | `VERT` | `d3c3a53`, `6606e4b` | Châssis candidat 4 étapes, 6 Fiches-Paravents, Volet 0, « Tenir coûte que coûte », 9 cartes « Fin alternative » (`4A.2D` S-Qualitatif) & Journal factuel brut (`fact-journal-v1`) |
| **Mission 3** | `VERT` | `802fac1`, `3226d0f` | Catalogue déclaratif `contracts/tiles_v1_0_candidat.json`, 30 Grandes Cartes (`#01`..`#30`) sur les 5 étiquettes, tests positif/négatif + interactions `01 -> 30`, fiche `docs/REGLES_V1_CANDIDAT_MOTEUR.md` |
| **Mission 4** | `VERT` | `26a091d`, *commit Lot 4.B (HEAD)* | Loyauté `B3`/`B4`/`B6` + `B0`/`B1`/`B2` (évaluation générique zéro code par carte, test carte fantôme, sonde 3 bras moteur), énumérateurs `394`/`1 158`, `tests/temoins_v1_candidat.json`, mini-tir local & présent rapport |

## 2. Portes de vérification

- **`uv run python scripts/temoins.py` (sans `--update`) :** **653/653 identiques à l'octet** (`591` moteur + `62` bots `v1.0-rc` préservés intégralement).
- **`uv run python scripts/temoins_candidat.py` :** **21/21 identiques à la référence** (`tests/temoins_v1_candidat.json` couvrant 3J–6J, Normal/Difficile, les 3 tables pures `N4-MHRE`/`N4-MHOE`/`N4-RHOE`, les 9 centrales et les 3 familles `B3`/`B4`/`B6`).
- **`uv run ruff check .` :** `All checks passed!`.
- **`uv run pyright` :** `0 errors, 0 warnings, 0 informations`.
- **`verify_lot.py` portes `[1/7]..[3/7]` & `[7/7]` (`run_fuzzer(300)`) :** **OK** (zéro API LLM, zéro `#AUDIT`, zéro identifiant `#NN` dans `bots/*.py`, `dependencies = []`, documents scellés UTF-8 sans BOM, fuzzer 300 parties).
- **`git diff --exit-code archive/v1.0-rc -- docs/sources_v9/` :** strictement vide (code 0).
- **Suite complète `pytest` :** **550/550 tests verts sur 53/53 fichiers** (exécutés en lots disjoints sous le plafond VM de 600 s par commande, `tests/test_famille3_bots.py` lancé seul ; détail exact consigné dans `docs/ANTIGRAVITY_PIPE_STATE.md`).

## 3. Résultats factuels du mini-tir local de fumée (`v1_0_candidat`)

Plan local exécuté en **125,2 s CPU** (40 parties avec `check_invariants=True` : 5 tables `3J`, `4J pure N4-MHRE`, `4J centrale`, `5J`, `6J` × 2 difficultés × 4 profils ; **0 violation d'invariant**, **0 décision non retrouvée pour `B6_ROLLOUT`**) :

| Profil | Parties | Temps (s) | Débit (parties/s) | Score moyen (%) | Questions `Tenir` | `TENIR` choisis | Arrêts anticipés | `B6` non retrouvées |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `B1_DEBUTANT` | 10 | 0,84 | 11,89 | 63,88 | 15 | 15 | 3 | — |
| `B3_ATTENTIF` | 10 | 0,92 | 10,86 | 72,41 | 11 | 9 | 7 | — |
| `B4_EXPERT` | 10 | 61,55 | 0,16 | 67,30 | 15 | 12 | 3 | — |
| `B6_ROLLOUT` | 10 | 61,85 | 0,16 | 63,68 | 16 | 15 | 3 | **0** |

### Exemples de progressions sur pistes centrales (`4A.2D`)
- `3J_centrale` `NORMAL` / `B3_ATTENTIF` / `#03` (`EVEIL`) : `8 -> 0` (`4` simples, `2` doubles) → `TRIOMPHE_EVEIL` au Tour 4 (`33` arbres).
- `3J_centrale` `DIFFICILE` / `B4_EXPERT` / `#03` (`EVEIL`) : `8 -> 0` (`0` simple, `4` doubles) → `TRIOMPHE_EVEIL` au Tour 5 (`28` arbres).
- `3J_centrale` `DIFFICILE` / `B6_ROLLOUT` / `#01` (`EVEIL`) : `7 -> 0` (`3` simples, `2` doubles) → `TRIOMPHE_EVEIL` au Tour 6 (`16` arbres).
- `4J_centrale` `NORMAL` / `B1_DEBUTANT` / `#05` (`EVEIL`) : `7 -> -3` (`6` simples, `2` doubles) → `TRIOMPHE_EVEIL` au Tour 5 (`37` arbres).

### Mini-sonde d'ablation à 3 bras (`campaigns/sonde_candidat.py`, 4 départs appariés chacune, `2,44 s`)

| Carte (mode Nid) | `active` (score / constr.) | `muette_connue` (score / constr.) | `muette_a_l_insu` (score / constr.) | `active − connue` | `active − à l'insu` |
| --- | ---: | ---: | ---: | ---: | ---: |
| `#01` Gardien (`non_applicable`) | `22,75` / `75 %` | `24,00` / `25 %` | `22,75` / `75 %` | `-1,25` | `0,00` |
| `#16` Nid (`ponte_seule_conservee`) | `28,25` / `75 %` | `28,50` / `0 %` | `28,25` / `75 %` | `-0,25` | `0,00` |
| `#16` Nid (`texte_entier_coupe`) | `28,25` / `75 %` | `28,50` / `0 %` | `28,25` / `75 %` | `-0,25` | `0,00` |

> **Constat d'intégrité :** `muette_a_l_insu` maintient exactement le taux de construction du bras `active` (`75 %` vs `75 %`) alors que `muette_connue` le fait chuter (`25 %` / `0 %`), confirmant l'isolation réelle de la perception des bots.

### Validation des 2 Journaux factuels bruts (`fact-journal-v1`)
- `journal_1.json` (`B3_ATTENTIF`, `N4-MHRE` pur, `NORMAL`) : `56 840` octets, `245` lignes JSONL (`147` opérations, `90` décisions, `7` résumés), arrêt officiel `DECOMPTE_FINAL` Tour 7 (`33` arbres, `2` coupes rases). **Conforme à `docs/SCHEMA_JOURNAL_BRUT_V1.md`.**
- `journal_2.json` (`B6_ROLLOUT`, `N4-MROH` centrale `#01`, `DIFFICILE`) : `63 418` octets, `276` lignes JSONL (`158` opérations, `111` décisions, `6` résumés), arrêt officiel `TRIOMPHE_EVEIL` Tour 6 (`22` arbres, `1` souche, `5` coupes rases, `1` pion couché, `centrale_reste = -1`). **Conforme à `docs/SCHEMA_JOURNAL_BRUT_V1.md`.**

## 4. Prêt pour le Lot 2 (3 IA lectrices post-simulation)

`docs/SCHEMA_JOURNAL_BRUT_V1.md` est **gelé, complet et vérifié sur exports réels JSON/JSONL** (`fact-journal-v1` : 4 `porteur`, 4 `categorie_geste`, aucun barème `3/5/7`). Il peut être transmis tel quel aux 3 IA chargées de concevoir les 3 lecteurs post-simulation du Lot 2.

## 5. Récapitulatif de tous les arbitrages techniques autonomes (Missions 1 à 4)

| Mission | Sujet | Décision retenue | Justification |
| --- | --- | --- | --- |
| M1 | Récupération de `charge_table.py` | Checkout sélectif de `instruments/charge_table.py`, son test et le câblage CLI minimal (`+35` lignes). | Répond au test CLI `scripts/labo.py charge-table` sans importer les rapports Phase 1. |
| M1 | Garde de gel `test_famille3_bots.py` | `docs/sources_v9/` verrouillé inconditionnellement face à `archive/v1.0-rc` ; gel `engine/`/`contracts/` limité à `main` @ `archive/v1.0-rc`. | Autorise la refonte légitime sur la branche candidate tout en préservant les sources scellées. |
| M1 | Arrêt officiel / Prolongation T7 | Champs figés `ray_razed_at_triomphe`, `clause_counters_at_triomphe`, `tile_rooted_reason` et `t7_projection: T7Projection \| None`. | Égalité stricte de tous les champs officiels entre `continue_after_triomphe=False` et `True`. |
| M1 | Enregistrement `ruleset_profile` | Ajouté à `campaigns/labo.py` (`CONFIG_KEYS`) et `campaigns/registre.py`. | Préserve l'invariant `set(config_defaults()) == set(CONFIG_KEYS)`. |
| M1 | Durcissement `campaigns/registre.py` | `meme_outil` refuse `None`/vide ; `etat()` exige une valeur numérique extraite et des empreintes valides. | Empêche les fiches vides (`charge-table-v1`, `c2-*`) d'être marquées `"à jour"`. |
| M1 | Formule de Combat unifiée | Centralisée dans `engine/regles.py` (`CombatEvaluation`, `compute_combat_values`, `evaluate_combat`). | Élimine toute divergence entre moteur et bots à règles `v1.0-rc` inchangées. |
| M1 | `TurnCursor` mutable slotted | `TurnCursor` mutable avec `.clone()` / `.as_key()`, `DecisionRequest` figé, bypass `STEP4B_INIT` sans hook sur `v1_0_rc`. | Divise par ~2 le coût CPU sous CPython (`dataclasses.replace` représentait ~49 % du profil B6). |
| M1 | Snapshot du curseur & `STEP5A_INIT` | `canonical_snapshot()` n'inclut le curseur que lorsqu'il est suspendu (hors repos). | Préserve à l'octet les 653 témoins `v1.0-rc`. |
| M1 | Dispatch direct `bots/famille3.py` | `_Politique.choix_req(sim, req)` sans allocation `PlayerObservation` en rollout rapide. | Maintient `decisions_non_retrouvees == 0` et le budget temps 4J. |
| M1 | Documentation `bga_assaut_invalid_pauses_total` | Ajoutée dans `docs/LECTURE_DES_RESULTATS.md`. | Satisfait `tests/test_lecture.py`. |
| M1–M4 | Fractionnement `pytest` sous plafond 600 s | Lots disjoints `< 600 s` (`test_famille3_bots.py` seul) + portes `[1..3]` & `[7/7]` de `verify_lot.py`. | Contourne proprement le plafond de 600 s par commande de la VM. |
| M2 | Isolation du châssis candidat | Routage explicite vers `engine/candidat.py` sous `v1_0_candidat` ; dotation Reptiles 3 Pièges sous candidat seul. | Zéro drapeau mort hérité, 653 témoins `v1.0-rc` intacts. |
| M2 | Tuples d'action canoniques & registre | Alignement sur `ENRACINER`/`TENDRE_PIEGE`/`PARCELLE` ; registre sur 5 étiquettes avec auto-résolution cible unique. | Préserve le tie-breaking chiral/rotationnel et prépare les 30 cartes. |
| M2 | 9 cartes centrales & garde T7 | `contracts/fin_alternative_v1.json` + `engine/fin_alternative.py` ; RNG SHA-256/SplitMix64 indépendant ; garde `not all(col_sombre)`. | Indépendance totale vis-à-vis du sac/dés et zéro Tour 8 parasite. |
| M2 | Journal factuel brut neutre | `engine/fact_journal.py`, désactivé en `_fast_sim`, remis à `None` dans `clone()`/`clone_fast()`. | Aucune pollution des branches de recherche ni de la prolongation T7. |
| M3 | Catalogue déclaratif séparé | `contracts/tiles_v1_0_candidat.json` + `engine/catalog_candidat.py`. | Garde `contracts/tiles_v1_0_rc1.json` intact. |
| M3 | Sous-étapes multi-coups `cand_effect_sub` | `TurnCursor.cand_effect_sub` cloné et inclus dans `as_key()`. | Suspension/reprise exacte des effets séquentiels sans générateur. |
| M3 | Pièces de cartes isolées & RNG `#02` | `caiman_pos`, `candidat_matamata_pos`, `candidat_anaconda_machine`, `candidat_decompte_bonus` ; clé RNG séparée pour le Jaguar. | Stabilité CRN du sac et isolation stricte de `v1_0_rc`. |
| M3 | Spécificités `#16` / `#23` / `#26` | Maintien total `#16`, terminaison sûre `VIA_23`, recul `#26` effacé après Combat. | Conformité exacte aux règles scellées des 30 cartes. |
| M4 | Sonde 3 bras moteur & perception cachée | `GameConfig.hidden_neutralized_tiles` + `neutralize_nid_ponte` + `is_tile_power_disabled()` ; `TileObs.is_neutralized` lit uniquement `neutralized_tiles` ; les bots retirent `hidden_neutralized_tiles` de leurs clones de planification (`_strip_hidden_ablation`). | Assure une vraie ablation `muette_a_l_insu` sans fuite dans les rollouts ni modification des tests moteur. |
| M4 | Observation ouverte candidat sanitizée | `PlayerObservation.candidat_turn_cursor` (sans secrets de vagues ni soumissions simultanées d'Accalmie), `candidat_machine_flags`, `candidat_parcel_bonus`. | Permet `decisions_non_retrouvees == 0` pour `B6_ROLLOUT` et l'évaluation générique `TurnCursor` pour `B3`/`B4` sans fuite secrète. |
| M4 | Délégation `list_legal_wave_actions` / `resolve_wave_simultaneous` | Déléguées à `engine/candidat.py` lorsque `ruleset_profile == "v1_0_candidat"`. | Respecte la loi de collision `1.4A` et les droits de pose candidats dans toutes les prévisualisations de `famille3.py` et `search.py`. |
| M4 | Barème loyal `5.3A` & RNG sémantique | `evaluate_state_candidat` sans Clairière/Veilleurs/auras ; coût explicite des pions couchés (`0` au T7, aussi dans `_intertemp_sig`) ; défense explicite du Cœur ; prime centrale par pertes attendues évitées (`0` si pur) ; `tile_pose_bonus=0.0` par défaut ; RNG indexé sémantiquement après tri canonique `_action_tie_key`. | Corrige les biais historiques et garantit une symétrie chirale/rotative `0.000`. |
| M4 | Suite témoin séparée & `campaigns/sonde_candidat.py` | `tests/temoins_v1_candidat.json` (21 parties) séparé de `tests/temoins_rc5.json` (653 parties) ; `enumerate_394_natural_starts`, `enumerate_1158_forced_starts` (poids `1/k`, somme `394,0`), `sonde_ablation_3_bras`. | Préserve intégralement la référence historique tout en offrant une sonde 3 bras prête pour le Lot 2. |

## 6. Commandes pour inspecter ou rejouer une partie candidate

```bash
# Vérifier les 653 témoins historiques v1.0-rc (intacts)
uv run python scripts/temoins.py

# Vérifier les 21 témoins v1_0_candidat
uv run python scripts/temoins_candidat.py

# Rejouer une partie candidate et exporter son Journal factuel brut JSON/JSONL
uv run python -c "
from bots import make_game_setup
from engine.core import play_game
from engine.rng import GameScenario
from engine.state import RULESET_PROFILE_CANDIDAT
st, ag = make_game_setup(('MAMMIFERES','REPTILES','OISEAUX','HUMAINS'), 'NORMAL', 'B6_ROLLOUT',
                         bot_seed=42, ruleset_profile=RULESET_PROFILE_CANDIDAT,
                         central_card_override='#01', record_journal=True)
res = play_game(st, GameScenario.generate(42), ag, check_invariants=True)
print(res, 'non_retrouvees=', ag.decisions_non_retrouvees)
print('journal_ops=', len(st.fact_journal.operations), 'decisions=', len(st.fact_journal.decisions))
"

# Lancer les tests dédiés Mission 4 (carte fantôme, loyauté, symétrie 0.000, placebo 0.000, sonde 3 bras)
uv run pytest -q tests/test_mission4_loyaute_sonde.py
```
