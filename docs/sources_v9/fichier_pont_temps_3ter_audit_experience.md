# Fichier-Pont — Passe 3ter : Correctifs d'Audit, Vivier 74 profils, Recalage des Bots, Référentiel 10 Portes & Instrumentation « Expérience Joueur » (4 Piliers + Bifurcations)

**Date :** 17 décembre 2026
**Statut :** Contrat d'exécution scellé de la **Passe 3ter** (`amazonia-sim-lab`, branche `main`, à la suite de l'audit `727d4c1`).

---

## 1. Garde-fous normatifs & Mode opératoire hybride (Sandbox -> VM PyPy 3.11)

1. **Intangibilité absolue du Cœur V9 scellé :**
   - `docs/sources_v9/livret_regles_coeur.md` et `docs/sources_v9/contrat_moteur_coeur.md` restent strictement intouchés (`git diff` vide).
   - Code 100 % bibliothèque standard compatible **PyPy 3.11** et **CPython 3.12+**, zéro appel API LLM, zéro CDN externe côté Web (`docs/`), encodage UTF-8 sans BOM et fins de ligne LF (`\n`).
   - Retirer `"duckdb>=2.0.0 ; implementation_name == 'cpython'"` de `pyproject.toml` (`INFRA-06` : `dependencies = []`).
2. **Économie stricte de CPU dans la Sandbox Cloud :**
   - En Sandbox, exécuter exclusivement les modes `--fast` (sorties isolées sous `.tmp_runs/`, budget total < 45 s) ainsi que `verify_lot.py`.
   - Le tir complet (Référentiel 10 portes + Volet 1 Scanner 74 profils / 92 duels + Volet 2 Catalogues complets 4 piliers + Volet 3 Bifurcations + recompilation Studio) sera exécuté sur `amazonia-vm` sous `pypy3` via `./scripts/run_passe_3ter_vm.sh`.
3. **Traitement des annotations `# AUDIT` :**
   - Traiter l'ensemble des constats du rapport `docs/sources_v9/audit_simulateur_temps_3ter.md` selon les arbitrages d'auteur ci-dessous, conserver le rapport `docs/sources_v9/audit_simulateur_temps_3ter.md` intact comme archive historique, et retirer du code Python les commentaires `# AUDIT [...]` au fur et à mesure que leurs correctifs et tests associés sont en place.

---

## 2. Mise à jour du Catalogue SSOT (`contracts/tiles_candidates_v9.json` -> `9.3ter`, 74 profils, 92 paires)

Mettre à jour `contracts/tiles_candidates_v9.json` (`metrics: null` conservé dans le SSOT) :
- `"schema_version": "9.3ter"`, `"updated_at": "2026-12-17"`.
- `"scanner_protocol": { "solo_background": "ETALON_DUAL15", "frontier_pairs_count": 92, "ecosystem_catalogs": 300, "bifurcation_rollouts": 6 }`.
- Dans `lots`, mettre à jour le `subtitle` du Lot 4 : `"Frontières 11 à 15 · 3 Gardiens + 2 Rêves + 5 Nids · 25 profils"`.

### 2.1. Ajout des 3 nouveaux Profils `C` (Twists continus précoces à 0 clic BGA)

*(Contrainte SSOT : aucun astérisque `*`, aucun terme banni par `BANNED_LEXICON_RE`, `len(mini_summary) <= 45`.)*

1. **Sur `M3` (`Le Guêpier des Hautes Cimes`, `I ▸ O`, `[1]`) — Profil `C` :**

    {
      "profile_id": "C",
      "effect_key": "M3_C_SENTINELLES_DES_CIMES",
      "title": "Les Sentinelles des cimes",
      "nature": "TWIST",
      "window_tag": "POSE_MUETTE",
      "is_continuous": true,
      "bag_compatible": false,
      "active_in_repousse": false,
      "mini_summary": "1re vague : tout joueur pose sur 1 Insecte",
      "rule_text": "Tant que ce Nid est actif, dès la 1re vague de la Pose muette, tout joueur peut poser son premier Défenseur sur n'importe quelle parcelle boisée portant au moins 1 Insecte (sur n'importe quel rayon de la table).",
      "metrics": null
    }

2. **Sur `R10` (`Le Tisseur de Lucioles`, `E ▸ I`, `[1+1]`) — Profil `C` :**

    {
      "profile_id": "C",
      "effect_key": "R10_C_CLAIRVOYANCE_BIOLUMINESCENTE",
      "title": "Clairvoyance bioluminescente",
      "nature": "TWIST",
      "window_tag": "POSE_MUETTE",
      "is_continuous": true,
      "bag_compatible": false,
      "active_in_repousse": false,
      "mini_summary": "Tant qu'actif : paravents E et I ouverts",
      "rule_text": "Tant que ce Rêve est actif, même sans Défenseur, les lucioles éclairent l'assaut : dès l'Étape 1, les Entités et les Insectes gardent leur paravent ouvert et laissent leur palet pioché ainsi que leur dé visibles de toute la table (toujours en silence pendant la Pose muette).",
      "metrics": null
    }

3. **Sur `M5` (`Les Jardins des Coupe-Feuilles`, `I ▸ E`, `[1+1]`) — Profil `C` :**

    {
      "profile_id": "C",
      "effect_key": "M5_C_SPORES_D_ENVOUTEMENT",
      "title": "Les Spores d'envoûtement",
      "nature": "TWIST",
      "window_tag": "CONTINU",
      "is_continuous": true,
      "bag_compatible": false,
      "active_in_repousse": false,
      "mini_summary": "Tant qu'actif : 1 Insecte préserve l'anneau",
      "rule_text": "Tant que ce Nid est actif, lorsqu'une machine Altérée s'active au Pas 1 sur une parcelle portant au moins 1 Insecte (sur n'importe quel rayon), elle conserve tous ses anneaux d'Altération : remettez 1 Insecte de cette parcelle en réserve à la place d'un anneau, puis faites-la Reculer d'1 parcelle boisée sans attaquer.",
      "metrics": null
    }

### 2.2. Clarifications textuelles scellées sur les profils existants (Arbitrages 1B, 4A, 8.1, 8.4, 8.5, 8.7)

Mettre à jour `rule_text` sur les profils suivants (sans `*` ni mot banni) :
- **`G2:A`** : `"À chaque activation du Caïman noir, s'il ne retient encore aucun jeton, ciblez la machine qui l'a déclenché (ou 1 machine de votre choix sur sa frontière si aucune machine ne l'a déclenché) : si son jeton est visible sur La Piste des Tactiques (en cours d'activation ou encore en attente), gardez ce jeton Machine prisonnier sur sa Grande Carte hors du sac (rendu au sac s'il est Démonté ou Enraciné)."`
- **`G2:B`** : `"À chaque activation du Caïman noir, ciblez la machine qui l'a déclenché (ou 1 machine de votre choix sur sa frontière si aucune machine ne l'a déclenché) et regardez derrière elle vers la bordure : si au moins une parcelle y porte l'un de vos Pièges, faites Reculer cette machine jusqu'à la plus proche de ces parcelles (le Piège reste tendu sous elle)."`
- **`G3:A`** : `"À chaque activation de l'Atèle, vous pouvez choisir 1 Défenseur présent en forêt, vôtre ou allié (avec le Duel s'il s'y trouve) : il voltige de parcelle latéralement voisine en parcelle latéralement voisine, aussi loin que vous le voulez autour de la table, toujours au même rang et sans franchir aucune parcelle vide."`
- **`G4:C`** : `"À chaque activation de la Harpie féroce, vous pouvez poser 1 Défenseur Oiseau disponible de votre main sur la parcelle d'une machine de votre choix, sur n'importe quel rayon."`
- **`G6:A`** : `"À chaque activation du Toucan toco, vous pouvez choisir un joueur qui n'a aucun palet annoncé, piocher 1 palet dans le sac et le poser à découvert devant lui : à la prochaine Étape 1, ce palet constituera sa pioche (il le résout normalement et n'a plus qu'à lancer son dé derrière son paravent)."`
- **`G6:B`** : `"À chaque activation du Toucan toco, vous pouvez déplacer d'1 case vers la gauche ou vers la droite 1 jeton Machine non encore activé (à l'Étape 3, tournez simplement son dé d'1 point), sans pouvoir rejoindre une case déjà résolue."`
- **`G7:C`** : `"À chaque activation du Tapir, vous pouvez faire Glisser d'1 case vers la gauche 1 Rêve actif de votre choix ne portant aucun Défenseur."`
- **`G11:C`** : `"À chaque activation de l'Ara rouge, vous pouvez déplacer 1 Défenseur présent en forêt sur l'un des 3 rayons centrés sur les Oiseaux vers une place libre d'un Rêve actif situé sur une case non encore résolue ce tour-ci."`
- **`G12:B`** : `"À chaque activation de l'Ibijau, vous pouvez faire Reculer 1 machine de votre choix (n'importe où en forêt) dont la parcelle porte au moins 1 Souche ; même Enraciné en Repousse, l'Ibijau continue de se déclencher sur Furtivité (sur les 2 rayons de sa frontière)."`
- **`G12:C`** : `"À chaque activation de l'Ibijau, vous pouvez faire Glisser d'1 case vers la gauche 1 Rêve actif (en sautant par-dessus toute case déjà occupée par un autre Rêve)."`
- **`G14:A`** : `"À chaque activation du Téju, posez 1 Insecte (pris en forêt sur sa frontière ou en réserve) sur une case (1 à 6) de La Piste des Tactiques : la prochaine machine qui livre combat sur cette case voit son Seuil d'attaque réduit de 1 (minimum 1), puis rend cet Insecte en réserve."`
- **`G14:B`** : `"À chaque activation du Téju, Pondez immédiatement 2 Insectes sur la parcelle boisée de la machine qui l'a déclenché (ou d'1 machine de votre choix sur sa frontière si aucune machine ne l'a déclenché)."`
- **`R9:B`** : `"Quand ce Rêve agit, vous pouvez choisir un rayon : ses 2 machines échangent leurs places (simple repositionnement sans déclencher Furtivité)."`
- **`R9:C`** : `"Même défendu par 1 seul Défenseur, lorsqu'au moins 1 jeton Machine occupe sa case, ce Rêve doit Étouffer 1 jeton Machine (et Altère cette machine si au moins 1 Défenseur des Entités ou des Oiseaux y participe)."`
- **`R10:B`** : `"Quand ce Rêve agit, pour chaque machine dont la parcelle porte au moins 1 Insecte (tant qu'il reste au moins 1 anneau d'Altération en réserve), remettez 1 de ces Insectes en réserve pour Altérer cette machine."`

Mettre à jour `verify_lot.py` et `tests/test_studio_catalog_v9.py` sur les nouveaux totaux : **74 profils**, **92 paires 2×2**, **13 profils continus** (`is_continuous == True`, incluant `"M3:C"`, `"R10:C"`, `"M5:C"`), et inclure `docs/sources_v9/fichier_pont_temps_3ter_audit_experience.md` ainsi que `scripts/run_passe_3ter_vm.sh` (+x) dans les vérifications BOM/CRLF de `verify_lot.py`.

---

## 3. Câblage des 3 nouveaux Twists & Correctifs Moteur / Fidélité / Invariants / Portique

### 3.1. Câblage moteur des 3 nouveaux Twists (`engine/`)

1. **`M3_C_SENTINELLES_DES_CIMES` :**
   - Enregistré dans `engine/effects_v9.py` (`windows=frozenset(), handler=None`).
   - Si `M3` est `STATUS_ACTIVE` avec `effect_kind == "M3_C_SENTINELLES_DES_CIMES"`, alors dans `list_legal_wave_targets(st, seat, is_wave1=True)`, autoriser en plus toute parcelle boisée `(r, p)` (`r in cfg.ordered_seats()`) portant `st.insectes[r][p - 1] >= 1` (sans doublon dans la liste retournée).
2. **`R10_C_CLAIRVOYANCE_BIOLUMINESCENTE` :**
   - Enregistré dans `engine/effects_v9.py` (`windows=frozenset(), handler=None`).
   - Ajouter `CoreState.is_seat_paravent_open_by_r10c(seat: int) -> bool` : vrai ssi `not self.paravents_ouverts`, `self.cfg.peuples[seat] in ("E", "I")` et il existe `rn > 0` dans `self.reve_by_col` tel que `self.effective_reve_effect(rn) == "R10_C_CLAIRVOYANCE_BIOLUMINESCENTE"` (couvre aussi la mémoire `R2:A`).
   - Dans `PlayerObs.hand_of(seat)` : `can_see` inclut `(not self.blind_all_paravents and self._st.is_seat_paravent_open_by_r10c(seat))`.
   - Note pour `reconstruct_belief_state` et le test d'étanchéité : lorsque `R10:C` est actif, les mains et dés de `E` et `I` sont légitimement publics dès l'Étape 1 (ne pas redistribuer leurs tirages lors du test de non-fuite des secrets cachés).
3. **`M5_C_SPORES_D_ENVOUTEMENT` :**
   - Enregistré dans `engine/effects_v9.py` (`windows=frozenset(), handler=None`).
   - Au Pas 1 de `run_step4_assaut` (`if st.mach_alt[rm][mt] > 0:`) : si `M5` est `STATUS_ACTIVE` avec `effect_kind == "M5_C_SPORES_D_ENVOUTEMENT"` et `st.insectes[rm][p_cur - 1] >= 1` (`p_cur = st.mach_pos[rm][mt]`), consommer `1` Insecte de `(rm, p_cur)` vers `st.essaim_reserve` **au lieu** de retirer 1 anneau d'Altération (`st.mach_alt[rm][mt]` reste intact), incrémenter `alt_triggered`, compter 1 opération physique et 1 effet matériel pour `M5`, puis exécuter `verb_reculer(..., from_gardien=False)` et `verb_etouffer(...)`.

### 3.2. Arbitrages d'auteur 1B à 8 & Correctifs des Bogues Moteur (`BUG-01` à `BUG-08`, `FID-01` à `FID-15`, `STAT-10`)

1. **`BUG-01` & `INFRA-03` (Compatibilité `verify_lot.py` avec `data/studio_metrics_v9.json`) :**
   - Dans `tests/test_71_profiles_v9.py`, tester le cas sans métriques via un `tempfile.TemporaryDirectory()` isolé (ne jamais supposer l'absence de `data/studio_metrics_v9.json` à la racine du dépôt). Ajouter un test vérifiant que `build_studio_payload(ROOT)` fonctionne dans les deux états.
2. **`BUG-02` (Arbitrage 1B — Rêves dépassés & Ménage) :**
   - Dans `_h_g11c` (`G11:C`), restreindre les Rêves cibles aux Rêves actifs situés sur une case non encore résolue (`rn not in st.reve_resolved_this_turn` et `(st.etape != 4 or ((col_r := st.reve_col(rn)) is not None and col_r >= st.current_assaut_col))`). Ne poser aucune restriction de cible sur `_h_g12c`.
   - Au Ménage (Étape 5.3), libérer tout Défenseur `("REVE", rn, 0)` vers `"MAIN"` ainsi que `duel_on_reve = 0` et `tambour_reve = 0` (en comptant les opérations physiques), **tout en laissant en place** `reve_trap_defs` (`G9:B`) et `reve_insect_defs` (`M4:A`) jusqu'à la prochaine Clôture du Rêve.
   - Sur `R3:A` différé (`deferred_r3a`), exécuter systématiquement sa Clôture en fin de case s'il occupe encore `col_c` (même s'il n'a pas agi à cause d'un jeton étreint par `G9:A`, en allumant *Entraide* à 2 Peuples conformément à `8.6`).
3. **`BUG-03` & `FID-03` (Arbitrage 3A — Pas de construction gratuite par l'Ara & Perchoir propre) :**
   - Retirer `"R5_B_ELLE_VOIT_TOUTES_FRONTIERES"` de `G11_COPYABLE_EFFECTS` et supprimer l'exception `not ctx.is_rebound` dans `_h_r5b`.
   - Dans `construct_single_slot`, rendre systématiquement en `MAIN` tous les Défenseurs présents sur `sl` (supprimer le paramètre `clear_frontier_builders`). En fin d'Étape 3, si un perchoir actif `G5:A` portait malgré tout > 1 Défenseur, n'en conserver qu'un seul.
4. **`BUG-04` (Case d'Assaut close avant Clôture différée `R3:A`) :**
   - Dans `run_step4_assaut`, poser `st.current_assaut_col = col_c + 1` dès la sortie de la boucle `while True:` des machines de `col_c` (avant `if deferred_r3a > 0:`). Ainsi `_h_g6b` ne peut plus renvoyer un jeton sur `col_c` close, et `_h_g4a` l'Étouffe immédiatement (`d_val < st.current_assaut_col`).
5. **`BUG-05` (Second choix `INFILTRER_SABOTAGE` à l'Accalmie) :**
   - Ajouter la branche d'exécution `if act == "INFILTRER_SABOTAGE":` lors du re-choix après conflit dans `run_accalmie`.
6. **`BUG-06` (Événement d'origine conservé lors d'un rebond `G3:C` vers `G8:A`) :**
   - Transmettre `ctx.trigger_code` d'origine dans le tuple `G3C_REBONDIR` (et dans `TileContext`) afin que `G8:A` lise l'événement ayant déclenché l'Atèle (*Parade* + `parade_excess`, ou *Furtivité* + `trigger_origin_parcel`) et non le bandeau du Boto.
7. **`BUG-07`, `INFRA-02`, `INFRA-04`, `INFRA-05` :**
   - Protéger tout appel `explorer.exe` par `if os.name == "nt":`.
   - Mettre à jour `Dockerfile.worker` (`COPY contracts/ ./contracts/`, `ENTRYPOINT ["pypy3", "-m", "campaigns.passe_3ter"]`).
   - Réparer `.github/scripts/build_ai_context.sh` (supprimer la syntaxe Markdown cassée dans `REPO` et `BASE_URL`, aligner `PARTS` sur les fichiers V9 réels).
   - Aligner `README.md`, `GEMINI.md`, `STATUS.md` et `USAGE.md` sur les 7 portes de `verify_lot.py`, les 74 profils et les chiffres du Référentiel rejoué.
8. **`BUG-08` (Invariance stricte par rotation du siège 0) :**
   - Remplacer `obs.cfg.seat_of(gov) or obs.observer_seat` par un test explicite `is None` partout dans `bots/agents.py`.
9. **`FID-01` (Arbitrage 2A — Rebond unique autorisé sur les 6 Gardiens mobiles) :**
   - Retirer `ctx.is_rebound` des gardes bloquantes de `_h_g1b`, `_h_g8b`, `_h_g10b`, `_h_g12a`, `_h_g14c` et du changement de bandeau de `_h_g15b`. Conserver le pare-feu `if ctx.is_rebound: return` sur `_h_g3c`, `_h_g11a` et `_h_r9a`.
10. **`FID-04` & `FID-05` (Arbitrages 5.1A & 5.2A — Barrages dès la parcelle de départ & Verrou total `M1:A`) :**
    - *5.1A* : sous `R2:B` ou `R4:B`, une machine commençant son déplacement **déjà sur** une parcelle portant l'autre machine Altérée (`R2:B`) ou un Défenseur (`R4:B`) ne peut pas non plus *Avancer* vers le cœur.
    - *5.2A* : sous `M1:A` (*Le Verrou d'argile*), aucune machine présente sur la parcelle de `M1` ne peut la quitter, **ni pour Avancer ni pour Reculer** (`verb_avancer`, `verb_reculer`, `_reverse_pas2_r7a`, `G13:A`, cibles d'infiltrés en 4.A.2, `G12:B`, `_handle_etalon`). Toute machine reculant de plusieurs pas (`R7:A`, `G13:A`) qui entre sur `M1:A` s'y arrête également.
11. **Micro-cas `8.2`, `8.3`, `8.7`, `STAT-10` :**
    - `8.2` : mémoriser les Défenseurs de `R3:B` avant le glissement pour les déployer en forêt même si `R3:B` sort en `STATUS_REPOUSSE` ; évaluer la présence active de `R1:C` avant le glissement du Tambour (y compris post-case 6 sous `R1:A`) pour qu'il résonne aussi lors de sa propre sortie en `STATUS_REPOUSSE`.
    - `8.3` : dans `_h_g5b`, proposer à la fois la réserve (`sr = -1` si `r_trap_reserve > 0`) et le déplacement d'un Piège déjà en forêt (`(sr, sp) != (dr, dp)`).
    - `8.7` : passer `allow_pass=True` sur `_h_g3a`, `_h_g4c`, `_h_g6a`, `_h_g6b`, `_h_g7c`, `_h_g11c`, `_h_g12b`, `_h_g12c`, `_h_r9b`.
    - `STAT-10` : appeler `record_pause` sur le choix d'ordre de construction à l'Étape 3 lorsqu'il est non trivial (concurrence d'accueil ou *Entraide* potentielle) et sur `choose_duel` lors du déploiement `R3:B`.
    - Ordre officiel Pas 3 (Arbitrage 6A) maintenu : `1. Anneau au sol (G10:A) -> 2. Guêpier (M3:A) -> 3. Piège local -> 4. Reflet (R8:A) -> 5. Fosse 2 Insectes (M2:A)`.

### 3.3. Invariants de fin de phase, Fuzzer découplé & Test d'étanchéité (`TEST-01` à `TEST-07`, `INFRA-01`)

- **`CoreState.audit_invariants()` (`TEST-01`) :**
  - Si `etape == 4 and current_assaut_col == 0 and paravents_ouverts` (sortie d'Assaut) ou `etape == 5` : vérifier `boto_track_col == 0` et `mach_col[r][mt] == 0` pour toute machine non étreinte (`mach_trapped_anaconda[r][mt] == 0`).
  - Ajouter `CoreState.audit_post_menage()` appelé à la fin du Ménage : vérifier `0` Défenseur en `"FORET"`, `"FRONTIERE"` ou `"REVE"`, `duel_pos is None`, `duel_bridged is None`, `duel_on_reve == 0`, `tambour_reve == 0`, `harpie_die == 0` et tous `mach_trapped_anaconda == 0`.
- **`verify_lot.py` (`INFRA-01`) :** tirer indépendamment difficulté, table, catalogue et agent ; inclure `300` parties avec un `ExploratoryFuzzAgent` (pose `AttentiveCoreAgent`, choix d'effets et d'Accalmie aléatoires) pour couvrir les collisions à haute densité de tuiles bâties.
- **Suite `tests/` (`TEST-02` à `TEST-07`) :** restaurer proprement `_EFFECT_REGISTRY` après `test_modular_tile_hooks_and_double_horizon`, corriger l'assertion de `G4:B`, garder `node --check` sous `pytest.mark.skipif(shutil.which("node") is None, ...)`, tester l'invariance par rotation et symétrie chirale sur 20 paires aléatoires × catalogues variés, vérifier que chacun des **74 profils** produit un effet matériel réel, et ajouter un test d'absence de fuite d'information cachée (redistribution des secrets non publics -> décision identique sur `B2` et `B3`).

---

## 4. Factorisation, Pilote par Phases, CRN par Jeton & Accélération PyPy

1. **Nettoyage du code mort (`DEAD-01` à `DEAD-13`)** : supprimer les branches, constantes et accesseurs morts identifiés (rediriger ou archiver `campaigns/run_etalon_4_difficultes.py`, permettre à `campaigns/modular_tiles.py` de charger un catalogue candidat).
2. **Module pur `engine/regles.py` (`FACT-01`, `02`, `03`, `06`, `08`)** : unifier la lecture des effets continus, `trajectoire_machine` (`Avancer`/`Reculer` + Seuil), `quotas_repousse`, `cases_eclosion` et `frontier_slots_of_assise` entre `engine/` et `bots/`.
3. **Module `campaigns/stats.py` (`FACT-07`)** : définition unique de `cvar20` (`math.ceil(0.20 * n)`), `cluster_ci95` (quantiles exacts de Student sur `df = k - 1` grappes), `benjamini_hochberg` et `empirical_bayes_shrink`.
4. **Pilote par phases reprenables (`REF-01`, `FACT-04`, `FACT-05`)** : découper `play_game` en étapes modulaires (`run_step1_menace`, `run_step2_wave`, `close_silence_and_open_paravents`, `run_step3_constructions`, `run_step4_assaut`, `run_step5_bilan_menage`) appelant `apply_tile_option` comme source unique des mutations d'options, réutilisées par `simulate_turn_to_step5` et `campaigns/bifurcations.py`.
5. **Appariement CRN par jeton (`STAT-06`) & Vitesse PyPy (`PERF-01`, `02`, `03`, `04`, `08`)** :
   - Indexer la pioche dans `bag` et les dés de l'Étape 1 par `cle_jeton(cfg, carte)` (basée sur `PEUPLE_TO_ID[cfg.peuples[r]] * 2 + mt` pour une machine, `40 + PEUPLE_TO_ID[cfg.peuples[s]] * 2 + d` pour un infiltré, `100 + carte` sinon — strictement invariante par symétrie miroir et rotation).
   - Remplacer le double passage `seat_wave_priority` de `AttentiveCoreAgent` par un ordre fixe universel des Peuples (`PERF-02`) et n'évaluer le départage PRNG (arithmétique bornée sur 62 bits compatible JIT PyPy, `PERF-03`) qu'en cas d'égalité de score.
   - Dans les campagnes multi-processus, exécuter les **197 tables canoniques (`orientation == "DIRECT"`)** avec contrôle miroir systématique sur un sous-échantillon de **16 paires chirales** (`chiral_check_max_diff == 0.0`), tâches entrelacées 3J..6J sur un unique `multiprocessing.Pool` persistant.

---

## 5. Recalage des Joueurs Simulés aux 3 Étages (`bots/agents.py` — `BOT-01` à `BOT-17`)

1. **Évaluateur de plateau (`BOT-01`, `BOT-02`, `BOT-13`) :**
   - Dans `evaluate_post_turn_state` (`rem_t = 7 - st.tour`, `tree_pct = 100.0 / cfg.total_init_trees`) :
     - Gardiens actifs : `(0.30 + 0.05 * rem_t)` arbre par défaut, modulé par `ACTIVE_VALUE_BY_EFFECT` (ex. `G10:A`, `G6:B`, `G9:A`, `G7:A` valorisés à leur rendement mesuré).
     - Nids actifs : `(0.28 + 0.06 * rem_t)` arbre (maintenu même à `essaim_reserve == 0` pour les Nids continus `M1:A/B/C`, `M2:A`, `M3:A`, `M3:C`, `M5:C`).
     - Rêves actifs : `(0.60 + 0.06 * rem_t)` arbre + prime de progression vers *Le Sommeil du Patron* uniquement lorsqu'un Sommeil avant T7 ou une Repousse utile est atteignable.
     - **Coût de reconstruction :** pénaliser la perte nette d'une tuile active retournée `STATUS_A_CONSTRUIRE` (`-0.85 * tree_pct` par rapport au nombre de tuiles bâties) afin que `G13:B` (*Éventrer le Nid*) soit refusé dans > 80 % des situations non critiques et réservé aux grosses pontes décisives (>= 3 Insectes en réserve sur rayon menacé).
     - **Terme Patron :** si `st.patron_ray is not None`, appliquer une pénalité proportionnelle au risque de Percée/Démontage sur `st.patron_ray` (`-0.43 * tree_pct` en moyenne, quasi nulle sur un rayon déjà rasé ou verrouillé, forte sur un rayon exposé gouvernant des tuiles actives — ce qui guide `G11:B` et `R8:B`).
     - **Constantes `extra_v9` recalées :** `tile_in_bag_cycle = 1.85`, `caiman_prisoner_by_slot = 0.15`, `captive_by_slot = 0.85`, `duel_guard_slot = 0.22`, `ground_alt = 0.22` (hors arrêt imminent déjà compté en mi-tour), `teju_under_nid = 0.60`, `matamata_pos = 0.50`, `SOUCHE_TAPIR = -0.20` (positif uniquement si la Souche protège contre une Coupe rase / Bulldozer imminent, sinon le pion est relevé au Ménage), bonus `announced_card` (`G6:A`) et mémoire active `aieule_memory_reve` (`R2:A`).
     - **Sanction du Patron (`BOT-13`) :** choisir le slot `sl` minimisant la perte d'`evaluate_post_turn_state` après simulation de `verb_demonter(clone, sl)`.
2. **Étage 1 — Construire, Bandeaux, Nids & Pose (`BOT-04` à `BOT-07`, `BOT-11`, `BOT-12`, `BOT-15`, `BOT-16`) :**
   - Supprimer les freins propres à `n_players == 3` dans `_score_frontier` (`BOT-06`).
   - Ajouter dans `_score_frontier` un terme `BUILD_PRIORITY_BY_EFFECT.get(eff_kind, 0.0) * (rem_t / 6.0)` valorisant tôt les lois continues et moteurs (`R7:A`, `R1:C`, `R1:A`, `R1:B`, `R3:B`, `R9:A/B/C`, `R10:B`, `R10:C`, `M3:C`, `M5:C`, `M1:B`, `M2:A`).
   - Recaler `_expected_bandeau_cadence` sur les vraies cadences (*Entraide* > *Furtivité* ~ *Parade*, avec affinité de fenêtre : *Parade* préféré par `G4:B`, *Entraide* préféré par les effets de préparation avant Assaut `G3:A`, `G9:A`, `G9:B`, `G13:A`, `G14:B`).
   - Dans `choose_nid_parcel` (`BOT-07`), placer les Nids dans le passage des machines : `sc = 0.4 * vital + 0.9 * risk + 1.2 * near + (0.6 if p == dr else 0.0)` (+ menace des voisins latéraux pour `M1:B` et `M1:C`).
   - Adapter les réflexes de pose et d'éclosion aux synergies des profils : surplus de Parade pour `G8:A`, Piège côté bordure pour `G2:B` et miroir pour `R8:A`, empilement de 2 Insectes autorisé pour `M2:A`/`M1:C`, essaimage d'Insectes sur rayons menacés pour `M3:C`, ponte sous machine Altérée pour `M5:C`, Souches visées à T6–T7 pour `R6:A`, 1 Défenseur conservé en forêt à T7 pour `R6:B`, 3 Insectes préservés dès T4 pour `M4:B`, dé écarté valorisé pour `G4:A`, suppression de la prime fixe aveugle sur `R5:A`, pondération de `G5:A` par la probabilité d'activation de l'Iguane.
3. **Étage 2 — Enraciner par comparaison de valeurs (`BOT-03`, `BOT-14`) :**
   - Supprimer les paliers fixes des Tours 4, 5 et 6 dans `choose_accalmie`. Calculer en arbres : `gain_fleches_utiles + gain_victoire_anticipee - valeur_active_restante(eff_kind, cadence, rem_t)` (ne jamais traiter `essaim_reserve == 0` comme fin d'utilité d'un Nid continu ; n'enraciner `G12:B` tôt que s'il occupe *Furtivité* ou prépare l'*Éveil*).
4. **Étage 3 — Agir avec la tuile (`BOT-08`, `BOT-09`, `BOT-10`, `BOT-17`) :**
   - Sous-agent évaluateur à profondeur `1` (évalue les sous-options via `evaluate_mid_turn_state` pour `G11:A`, `G3:C`, `R9:A`, `R2:A`, `R5:B`).
   - Dans `choose_tile_effect`, moyenner `score_fn` sur **4 croyances reconstruites** (1 croyance si `paravents_ouverts` et aucun secret pertinent au tour courant) avec micro-départage déterministe métier (menace de la parcelle/case, proximité du Dernier Rempart) pour éliminer les tirages au sort aveugles.
   - Simuler exactement sur clone les glissements longs/sautés (`R8:B`, `R2:C`, `R10:A`, `M5:B`) dans `_score_reve`.
   - Paramétrer `B3` (`ExpertRolloutCoreAgent`) avec `max_cands=3, n_samples=3`.

---

## 6. Référentiel du Cœur à 10 Portes mis à niveau (`10A-Oui` : `campaigns/referentiel.py`)

1. **Statistiques sur 197 grappes chirales (`STAT-08`)** : calculer `se_197` et `ci95` sur les 197 paires miroirs indépendantes.
2. **Portes 1 & 2 réelles (`REF-02`, `DEAD-04`)** : auditer `audit_invariants()` sur 100 % des parties (`invariant_violations == 0`), alimenter réellement `bga_pre_silence_pauses` et `bga_mid_strike_interrupts` et vérifier qu'ils valent `0.0`.
3. **Portes 5, 9 & 10 rigoureuses (`REF-03`, `REF-04`, `REF-05`)** :
   - **Porte 5 :** survie `NOR_ETALON` compatible à 95 % avec la fenêtre `[58.0 %, 68.0 %]` (`ci95_high >= 58.0` et `ci95_low <= 68.0`) et `tuiles_T1_3 >= 6.5`.
   - **Porte 9 :** mêmes répétitions appariées (`reps=2` sur les 197 tables `DIRECT` + contrôle miroir 16 paires) pour `B1`, `B1.5`, `B2`, `B3`, `B4` ; monotonie `B1 < B1.5 < B2 < B3 < B4` et `gain_3J >= 3.0 pts`.
   - **Porte 10 :** sanction `S1_FORET_PURE - NOR_ETALON` compatible avec `<= -5.0 pt` (`ci95_low <= -5.0`), `Sommeil_blanc_sans_H == 0.0 %`, **et anti-hégémonie complète : pour toute doctrine spécialisée `S1..S6`, la borne basse de l'IC95 apparié de `(S_k - NOR_ETALON)` est `<= +1.50 pt`**.
4. **Empreinte moteur (`engine_bots_sha256`)** : inscrire dans `digest_referentiel_coeur_scelle.json` le SHA-256 combiné des fichiers `engine/*.py`, `bots/*.py` et `contracts/tiles_candidates_v9.json`.

---

## 7. Pipeline Complet Passe 3ter (`10B-Complète`) & Studio V9

### 7.1. Sondes d'effets matériels sur les 74 profils (`STAT-05`)
Ajouter dans `CoreMetrics` un suivi par `tile_id` (figé dans `ed_snapshot` lors d'une victoire anticipée) :
- `tile_material_acts_by_id[tid]` : nombre d'effets matériels réels (pour un handler : uniquement lorsque l'état / `phys_ops` a effectivement changé, jamais sur `PASSER` ou cible vide ; pour chacun des profils continus / automatiques / décompte, incrémenté par une sonde dédiée dès que la règle modifie une cible légale, un déplacement, un combat, un paravent, un anneau, un enracinement ou le score/bilan).
- `tile_material_turn_mask_by_id[tid]` : masque binaire des tours `1..7` où la tuile a produit au moins 1 effet matériel (avant la fin réelle `ED`).

### 7.2. Les 3 Volets orchestrés par `campaigns/passe_3ter.py` (et `./scripts/run_passe_3ter_vm.sh`)

1. **Volet 1 — Scanner individuel (74 profils) & voisinage (92 duels) (`campaigns/scanner_temps_3b.py` mis à jour) :**
   - Sur les **197 tables `DIRECT` × `reps = 8`** (en `--fast` : 16 tables × `reps = 1`) + contrôle chiral sur 16 paires miroirs.
   - **Score principal = vraie fin de partie (`ED`)** (`ed_snapshot["ratio_arbres"]`, `tour_fin`, `bga_pauses`, `phys_ops`, sondes matérielles) ; **score Tour 7 (`T7`)** conservé en champ secondaire `delta_t7_pct`.
   - Calculer `ci95` par grappes, `p_bh` (Benjamini-Hochberg sur 74 profils), `bga_6j_p95` (95e centile des pauses/tour à 6 joueurs), et appliquer `empirical_bayes_shrink` aux synergies 2×2.

2. **Volet 2 — Campagne « Vrais Catalogues Complets » & 4 Piliers de l'Échelle 5 (`campaigns/experience_joueur_3ter.py`) :**
   - Générer déterministement **300 catalogues complets équilibrés** (chaque profil de chaque tuile présent à fréquence uniforme ; `--fast` : 18 catalogues sur 16 tables) joués sur les **197 tables `DIRECT` × `1` répétition** (`59 100` parties).
   - Extraire :
     - **Effet marginal en écosystème complet (`delta_eco_pct`) & meilleures synergies inter-frontières** : régression ridge (`lambda_main = 5.0`, `lambda_pair = 100.0`) sur les 74 profils et les paires de profils co-présents + IC95 par grappes sur les meilleures paires (`top_synergies_any_frontier`).
     - **Pilier 1 — Twist vécu à temps (`TVE`)** : par profil `TWIST` (`tve_profile_pct` : 1er tour matériel `<= 4` et `>= 2` tours matériels distincts, ou déclenchement effectif `<= T4` / décisif au Bilan pour les effets uniques `G2:A`, `G7:B`, `G12:A`, `G14:C`, `M4:B`, `R6:B`) et par table (notamment les **20 compositions à 3 joueurs** : `tve_by_3p_comp`).
     - **Pilier 2 — Vitalité des 3 étages & Agentivité silencieuse (`silent_agency_pct`)** : tour moyen de construction (`mean_build_turn`), taux de maintien actif vs Enracinement T3–T6, répartition entre les 2 bandeaux (`bandeau_split`), fréquence de l'option dominante (`dom_pct`), taux d'égalité (`tie_pct`), et **Agentivité silencieuse** mesurée en ligne à l'Étape 2 sans partie supplémentaire (part des poses où `choose_wave_target` change lorsque la tuile active étudiée est temporairement neutralisée en `"ETALON"`).
     - **Pilier 4 — Zéro siège spectateur** : taux de sièges spectateurs par Peuple (`spectator_rate_by_peuple` : `<= 2` tours matériels sur ses 2 frontières, ou `0` tour matériel sur ses tuiles gouvernées, ou 1re tuile gouvernée bâtie après T4) et réduction du taux de spectateur apportée par chaque profil (`delta_spectator_pct`), plus nombre moyen de familles de moteur mobilisées par siège (`mot_mean`).

3. **Volet 3 — Banc de Bifurcations « Vrai dilemme ou faux choix » (`campaigns/bifurcations.py`) :**
   - Grâce au pilote par phases reprenables, échantillonner sur les parties de catalogues complets :
     - les **3 choix macroscopiques** (Construire T1–T3, Bandeau Gardien, Enraciner vs Garder T4–T6) ;
     - chacun des **profils à choix explicite** (`>= 2` options légales : `100` décisions échantillonnées par profil × `K = 6` avenirs communs re-mélangés après la fin du tour courant ; `--fast` : `6` décisions × `2` avenirs).
   - Calculer pour chaque profil à choix : `mu_pt`, `tau_pt` (écart-type vrai hors bruit Monte-Carlo), `bascule_pct`, **`vlp_pt` (Valeur de Lecture du Plateau en points d'arbres sauvés)**, `end_shift_pct` (part d'avenirs changeant la nature de la fin `TOUR_7 / EVEIL / SOMMEIL`), et la classe croisant `dom_pct` et `vlp_pt` :
     - `"VRAI_DILEMME"` (`vlp_pt >= 0.25` et `dom_pct <= 90`),
     - `"RAIL_OU_TIRAGE_BOT"` (`vlp_pt >= 0.25` et (`dom_pct > 90` ou `tie_pct > 80`)),
     - `"CHOIX_NUANCE"` (`0.12 <= vlp_pt < 0.25`),
     - `"EVIDENCE_TRIVIALE"` (`abs(mu_pt) >= 0.50` et `bascule_pct < 15`),
     - `"FAUX_CHOIX"` (`vlp_pt < 0.12` et `abs(mu_pt) < 0.50`),
     - `"AUTOMATIQUE_SILENCIEUX"` (pour les profils à 0 clic, qualifiés par `silent_agency_pct`).

### 7.3. Livrables générés & Mise à jour du Studio GitHub Pages (`docs/`)

- `campaigns/passe_3ter.py` (appelé par `./scripts/run_passe_3ter_vm.sh`, exécutable `+x`) exécute :
  1. `campaigns.referentiel` (met à jour `data/digests_executifs/digest_referentiel_coeur_scelle.json` et `data/rapports/rapport_referentiel_coeur_scelle.md`, vérifie `10/10` portes) ;
  2. les Volets 1, 2 et 3 ci-dessus, écrivant :
     - `data/studio_metrics_v9.json` (schéma `9.3ter` complet fusionnant Volet 1 + Volet 2 + Volet 3) ;
     - `data/rapports/rapport_passe_3ter.md` (synthèse lisible des 74 profils, des 20 tables à 3 joueurs, des 4 piliers Expérience Joueur, des bifurcations et des synergies toutes frontières) ;
     - `data/digests_executifs/digest_passe_3ter.json` (**strictement `< 32 768` octets** pour lecture directe dans Gemini au Temps 4, contenant `engine_bots_sha256`, le résumé du Référentiel 10/10, le bilan global des 4 piliers dont les 20 compositions 3J, le dictionnaire compact des 74 profils `[d_ed, ci_ed, d_t7, d_eco, built, t_build, mat_acts, rooted, bga, tve, sa, vlp, choice_cls, top_syn]` et le top 25 des synergies inter-frontières confirmées) ;
  3. `scripts/build_studio_v9.py` (met à jour `docs/data/studio_bundle_v9.js`) puis `verify_lot.py` (`7/7` portes vertes).
- **Enrichissement de l'interface `docs/` (`index.html`, `studio_v9.js`, `studio_v9.css`) :**
  - Mettre à jour les badges d'en-tête (`SSOT V9.3ter`, `30 tuiles · 74 profils · 92 paires`).
  - Dans les cartouches de profils (Onglets 1 et 3), afficher clairement les deux volets si `metrics` est présent :
    1. *Performance & Rythme :* `Δ Étalon (ED)` (+ `IC95` et `Δ T7`), `Δ Écosystème`, `Bâtie % (T moyen)`, `Effets réels/p`, `Δ BGA/t` ;
    2. *Expérience Joueur (Échelle 5) :* badge coloré de nature de choix (`Vrai dilemme`, `Choix à nuance`, `Évidence`, `Faux choix` ou `Sans clic` + `VLP` en pts ou `Pose muette` en %), `Twist vécu %` (si `TWIST`), et `Meilleure synergie (toutes frontières)`.
  - Dans l'Onglet 2 (*Simulateur de Table*), ajouter un bloc `(f) Aperçu Expérience Joueur (Échelle 5)` résumant pour la table active l'estimation de *Twist vécu à temps*, le budget d'*arrêts BGA/tour* (avec repère du 95e centile à 6J) et les alertes éventuelles de *faux choix*.

---

## 8. Portes d'acceptation obligatoires en Sandbox & Commande VM

Avant tout commit de clôture de la Passe 3ter en Sandbox :
1. `uv run python -m campaigns.referentiel --fast --assert-gates` -> `10/10` portes OK.
2. `uv run python -m campaigns.passe_3ter --fast` -> génère `.tmp_runs/passe_3ter_fast/` (`studio_metrics_v9.json`, `digest_passe_3ter.json` < 32 Ko, `rapport_passe_3ter.md`) en < 45 s, `0` violation d'invariant, symétrie chirale `0.000 pt`.
3. `uv run python scripts/build_studio_v9.py` -> recompile `docs/data/studio_bundle_v9.js`.
4. `uv run python verify_lot.py` -> **`7/7 PORTES 100% VERT`** (vérifié aussi lorsqu'un `studio_metrics_v9.json` est présent).
5. `git diff docs/sources_v9/livret_regles_coeur.md docs/sources_v9/contrat_moteur_coeur.md` -> vide.

Commande unique à exécuter ensuite sur `amazonia-vm` (PyPy 3.11) :

    git pull --ff-only origin main && ./scripts/run_passe_3ter_vm.sh
