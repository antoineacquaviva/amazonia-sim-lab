# Fichier-Pont — Passe 3B : Câblage moteur des 71 profils V9, Bots, Tests témoins & Scanner hybride

**Date :** 16 décembre 2026  
**Statut :** Contrat d'exécution scellé de la **Passe 3B** (`amazonia-sim-lab`, branche `main`, à la suite de `4e477cc`).

---

## 1. Mode opératoire hybride (Sandbox Cloud → VM PyPy) & Garde-fous

1. **Économie stricte de CPU dans la Sandbox Cloud :**
   - Dans la Sandbox (4 vCPU CPython), la campagne complète sur les 394 tables n'est **jamais** lancée : seul le mode de fumée `--fast` (sortie isolée dans `.tmp_runs/scanner_fast/`, < 35 s) est exécuté et certifié.
   - Le tir massif complet est lancé sur la VM dédiée (`amazonia-vm`) sous **PyPy 3.11** via `./scripts/run_scanner_3b_vm.sh`.
2. **Invariants normatifs :**
   - `docs/sources_v9/livret_regles_coeur.md` et `docs/sources_v9/contrat_moteur_coeur.md` restent strictement intouchés (`git diff` vide).
   - `contracts/tiles_candidates_v9.json` conserve son schéma SSOT `9.3a` (`metrics: null`).
   - Code 100 % bibliothèque standard compatible **PyPy 3.11** et **CPython 3.12+**, zéro appel API LLM, encodage UTF-8 sans BOM et fins de ligne LF (`\n`).
3. **Identité bit-pour-bit du Cœur scellé (`BLANC`, `ETALON`, `ETALON_DUAL15`) :**
   - Zéro tirage PRNG supplémentaire et zéro décalage d'opérations/pauses lorsque seules des tuiles `"NEUTRE"` ou `"ETALON"` sont actives.
   - Symétrie chirale stricte `0.000 pt` préservée sur les 197 paires miroirs : tout parcours de rayons, sièges ou emplacements de frontières trie selon l'ordre universel `M -> R -> O -> H -> E -> I` ou par identifiant de tuile, jamais par indice de siège horaire brut.

---

## 2. Les 3 micro-règles d'auteur scellées (16/12/2026)

1. **Glissement avec saut face à une case 1 occupée (`verb_glisser_saut`) :**
   - Pour les 5 profils faisant *Glisser* un Rêve « en sautant par-dessus toute case déjà occupée par un autre Rêve » (`R7:C`, `G12:C`, `R2:C`, `R10:A`, `M5:B`), chercher la première case libre `< col_courante` vers la gauche ; s'il n'en existe aucune (y compris lorsque la case 1 est déjà occupée par un autre Rêve), le Rêve **saute par-dessus la case 1 et s'Enracine directement en `STATUS_REPOUSSE`**.
2. **Pioche du Jaguar dans le sac (`G1:B` — *Rôdeur invisible dans les fourrés*) :**
   - Piocher la Mini-Tuile `CARD_TILE_G1` (`41`) à l'Étape 1 constitue la pioche secrète du joueur pour ce tour (`hand_d1 = hand_d2 = 0`, **aucune repioche** derrière, exactement comme un Défenseur infiltré).
3. **Immunité au Démontage du Patron hors piste :**
   - Tant que `G10:B` (*La Matamata — Un tas de feuilles mortes*) est posée sur une parcelle en forêt ou que `G14:C` (*Le Téju — Des œufs dans la termitière*) couve sous un Nid actif, cette tuile est **exclue** des tuiles pouvant être Démontées lors d'une sanction du *Patron* (tandis que `G10:B` reste enracinable normalement à l'Accalmie, et `G14:C` suit exclusivement l'Enracinement ou le Démontage de son Nid hôte).

---

## 3. Extensions d'état & Conservation fermée des 5 réserves

Toute pièce déplacée hors de son emplacement du Cœur est clonée dans `CoreState.clone()`, cloisonnée sans fuite d'information dans `PlayerObs`, reconstruite dans `bots/agents.py:reconstruct_belief_state()` et vérifiée par `CoreState.audit_invariants()` :

- **Mini-Tuiles au sac (`CARD_TILE_G1 = 41`, `CARD_TILE_G8 = 48`) :** `tile_in_bag_cycle`, `g1_last_bandeau`, `boto_track_col`. Cloisonnement : tant que `paravents_ouverts == False`, un observateur tiers voit seulement que la Mini-Tuile est dans `tiles_in_bag_cycle()`, sans savoir si elle est encore dans `bag` ou sous un paravent adverse.
- **Duel (`M`, total `<= 1`) :** `duel_pos` ∪ `duel_guard_slot` (`G1:A`) ∪ `duel_bridged` (`G3:B`) ∪ `duel_on_reve` (`R3:A`).
- **Pièges (`R`, total `2` si `R` joue) :** `sum(pieges) + sum(mach_trapped_anaconda) + sum(reve_trap_defs) + r_trap_reserve == 2`.
- **Altérations (`E`, total `3` si `E` joue) :** `sum(mach_alt) + sum(ground_alt) + alt_reserve == 3`.
- **Insectes (`I`, total `5` si `I` joue) :** `sum(insectes) + sum(reve_insect_defs) + sum(track_bug_teju) + sum(track_mycelium) + sum(gardien_pollen) + essaim_reserve == 5`.
- **Machines, Patron & États spéciaux :** `caiman_prisoner_by_slot` (`G2:A`), `captive_by_slot` (`R1:B`), `announced_card` & `hand_card_public` (`G6:A` : identité publique, dé caché sous paravent), `tapir_stumps_by_slot` (`G7:A`), `"SOUCHE_TAPIR"` (`G7:B`), `matamata_pos` (`G10:B`), `teju_under_nid` (`G14:C`), `harpie_die` (`G4:A`), `aieule_memory_reve` (`R2:A`).

---

## 4. Bots & Évaluateur mi-tour universel (`bots/agents.py`)

- `evaluate_mid_turn_state(st)` combine `evaluate_post_turn_state(st)` et la pénalité espérée des attaques imminentes des machines encore actives ou sous paravent ouvert dans le tour.
- `AttentiveCoreAgent.choose_tile_effect()` exécute le vrai callback `apply_tile_option(sim_o, self, opt, track=False)` pour chacun des 71 profils candidats et sélectionne l'option maximisant `evaluate_mid_turn_state(sim_o)` (sans modifier `ETALON`).
- `_landing_on_tactic`, `_collect_board_threats`, `choose_wave_target`, `choose_oiseau_die`, `choose_accalmie` et `reconstruct_belief_state` intègrent les lois continues, l'Ultime Accalmie Tour 7 (`R6:B`), le Perchoir (`G5:A`), l'Alerte publique (`R4:A`), le Grand Conseil (`R5:A`), la Transe (`R1:A`) et le Miel (`M4:B`).

---

## 5. Protocole Scanner CRN (`campaigns/scanner_temps_3b.py`) & Studio

- **Graine & Appariement :** `exp_seed = 20261216`, `rep_id = assise.pair_id * 100 + rep_l`, `continue_after_early_victory = True`, `reps = 3` (`--fast` : 8 paires chirales stratifiées = 16 tables, `reps = 1`).
- **Mutualisation exacte :**
  1. Cache unique du fond `ETALON_DUAL15` (`S_00`).
  2. **Volet 1 (71 profils solo sur fond `ETALON_DUAL15`) :** `S_10[(tid, pid)]`, `delta_vs_etalon_pct`, `ci95` par grappes chirales, `cvar20_pct`, `built_rate`, `acts_per_game`, `rooted_rate`, `eveil_pct`, `sommeil_pct`, `delta_bga_pt`, `delta_ops`, `chiral_diff_pt`.
  3. **Volet 2 (85 face-à-face sur les 15 frontières) :** simulation du seul bras `S_11` puis calcul sans recalcul de `delta_both_pct` et `synergy_2x2_pct = (S_11 - S_00) - (S_10 - S_00) - (S_01 - S_00)` (+ `ci95`).
- **Livrables générés :** `data/studio_metrics_v9.json`, `data/rapports/rapport_scanner_temps_3b.md`, `data/digests_executifs/digest_scanner_temps_3b.json` (< 32 Ko), et mise à jour automatique du bundle `docs/data/studio_bundle_v9.js` via `scripts/build_studio_v9.py` (cartouches profils + matrices `2×2`/`3×3` par frontière).
