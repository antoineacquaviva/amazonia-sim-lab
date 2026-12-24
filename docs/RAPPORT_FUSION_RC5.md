# Rapport de fusion RC5 — `amazonia-sim-lab`

**Date :** 24 décembre 2026  
**Branche d'intégration :** `fusion/rc5-integration` → `main`  
**Rôle :** Architecte principal et arbitre indépendant  
**Référence de jeu :** `v1.0-rc5` — 17 décisions validées par l'auteur ([`docs/REGLES_RC5_MOTEUR.md`](REGLES_RC5_MOTEUR.md), [`docs/REFERENCE_RC5.md`](REFERENCE_RC5.md))  
**Documents scellés :** `docs/sources_v9/` strictement intacts (`git diff -- docs/sources_v9/` vide)

---

## Résumé exécutif

La version intégrée réunit le meilleur des deux branches parallèles sans modifier aucune règle du jeu et sans compromettre ni l'historique ni les artefacts d'origine :

1. **Conformité moteur totale :** les **591 parties témoins du moteur** sont rejouées à l'identique (`0` différence) sur CPython 3.12 et sur PyPy 3.11. Les **7 portes** de `verify_lot.py`, `ruff`, `pyright`, les **235 tests `pytest`** (152 lot A + 83 lot B), le smoke de campagne validé par `valider_pretir.py`, `pre_tir --smoke` (12/12 étapes) et le cache/rejeu sont tous verts.
2. **Correction de deux défauts cachés :**
   - Retrait total du cache interne `_tile_probe_cache` dans `bots/agents.py` (qui fuyait des valeurs périmées entre appels d'une même phase, modifiant `0,8 %` des scores de `B3_ATTENTIF` au banc commun V4 malgré une clé incluant le siège).
   - Correction de `tambour_used_count` dans `campaigns/metrics_s3.py` grâce au nouveau compteur moteur `GameMetrics.tambour_placed` (qui compte les poses réelles au lieu de soustraire les pions expulsés par des Percées).
3. **Meilleur de chaque famille de bots sans régression :**
   - `B3_ATTENTIF` recalé de `labo-mesure` (**`35,37`** arbres, **`+9,96 [+9,31 ; +10,62]`** vs `feat/simulation-research`, `7,34` tuiles bâties/partie, 29/30 tuiles bâties).
   - `B3_PRUDENT` conservé sous un nom distinct (ancien réglage prudent avant recalage) pour tester la sensibilité à l'appétit de construction.
   - `B4_EXPERT` (**`35,79`**) et `B5_QUASI_OPTIMAL` (**`35,78`**) fidèles à `feat/simulation-research` (**`0,00`** d'écart, `0,0 %` changées vs `feat/simulation-research`), corrigeant la régression de **`-1,14`** arbre sur `B5` introduite par les retouches écartées de `labo-mesure` (**`+1,14 [+0,72 ; +1,56]`** récupéré au banc V4 fusionné).
   - Profils `B3_SANS_APPARIEMENT` et `B4_SANS_APPARIEMENT` conservés pour mesurer la convention d'appariement tacite.
4. **Deux échelles réunies pour les IA sous `scripts/labo.py` :**
   - **La loupe** (`etude` / `rejouer`, alias de `--study` / `--replay`) : expériences rapides, cachées sous `.tmp_runs/studies/`, détail `--case`, comparaison aux parties humaines (`--tables`), rejeu exact par jeton `sr2.<empreinte>...`.
   - **La balance** (11 instruments : `comparer`, `tuile`, `examen`, `epreuve`, `banc`, `chance`, `synergies`, `apport`, `enjeux`, `usages`, `causes`, plus `pretir`) prolongée gratuitement sous PyPy 3.11 par GitHub Actions (`scripts/tir.py` + `.github/workflows/tir.yml`).

---

## 1. Périmètre, généalogie Git et intégrité des sources

### Révisions de référence

| Rôle | Branche / réf. | SHA complet | Remarque |
| :--- | :--- | :--- | :--- |
| Ancêtre commun & base | `origin/main` | `36d6d9314d6ba2d553f1da701a477353daa74d63` | Inchangée avant la fusion |
| Source 1 (tête) | `origin/feat/simulation-research` | `27a4ea10b3fbaa112b2eafc6613d4ba540374598` | N'ajoute au pré-tir que le rapport et les 2 JSON agile/full |
| Source 1 (pré-tir Full) | `3aac8c2` | `3aac8c2693507f1c12508f4c7c5890e6cac18b70` | 66 470 tâches principales (Agile : 25 205, dont 24 917 reprises dans Full — non cumulées) |
| Source 1 (banc V4) | `dfa7cb9` | `dfa7cb9` (`data/digests/banc_feat-simulation-research.json`) | CPython 3.12.16, 8 workers, 1 796,9 s |
| Source 2 (tête) | `origin/labo-mesure` | `0293202aaaa93171c1ba1e0336861b351976ac9f` | Commits post-`b1aa3e0` uniquement documentaires |
| Source 2 (pré-tir Full) | `b1aa3e0` | `b1aa3e0` (`data/digests/pre_tir/`) | 12 étapes, ~400 000 parties dont 66 274 campagne d'origine |
| Source 2 (banc V4) | `160989c` (doc `1fd8a4e`) | `160989c` (`data/digests/banc_labo-mesure.json`) | PyPy 3.11.17, 4 workers, 995,0 s — identique au banc rejoué dans le pré-tir Full (`0692692`, empreinte `97d5f78150a5a128`) |
| Pull Request brouillon | PR #1 (`labo-mesure` → `main`) | `OPEN`, `isDraft: true` | Non fusionnée, conservée comme référence |

### Commits d'intégration sur `fusion/rc5-integration`

| Commit | Objet |
| :--- | :--- |
| `4f77396` | `feat(moteur): fusion rc5 (décision 15, curseurs labo, stepper 5A, capteurs) et 591 témoins moteur` |
| `9918bfc` | `feat(bots): fusion multi-profils (B3_ATTENTIF recalé, B3_PRUDENT, B4/B5 fidèles, SANS_APPARIEMENT)` |
| `b8e1d7a` | `feat(campagnes): socle statistique unifié, S3/S4/S5, sonde de flexibilité enrichie et study/replay` |
| `2ffe8a8` | `feat(labo): instruments d'analyse, banc commun V4, pre_tir et CLI unifiée etude/rejouer` |
| `caa5fae` | `feat(infra,docs): workflows portique/tir, skill labo-amazonia, archives pré-tirs et documentation unifiée` |
| *(commit courant)* | `docs(fusion): rapport d'arbitrage RC5 et résultats du banc commun V4 fusionné` |

**Invariants de périmètre vérifiés :**
- Les deux branches sources (`origin/feat/simulation-research`, `origin/labo-mesure`) et la PR #1 brouillon sont intactes.
- `git diff -- docs/sources_v9/` est strictement vide.
- Aucune règle du jeu n'a été modifiée.
- Les résultats des tirs Agile (`25 205` tâches, `24 917` communes avec Full) et Full (`66 470` tâches) de `feat/simulation-research` n'ont jamais été cumulés.
- Les deux grands pré-tirs ont été traités comme des protocoles distincts et complémentaires, sans mélange de populations statistiques.

---

## 2. Comparaison objective sur le Banc commun V4

### Protocole et traçabilité

- **Schéma :** `banc-commun-v4`, **graine :** `20261223`, **effectifs :** `394` parties par niveau (`197` cercles × `2` difficultés, alternance équilibrée dès le début), `800` positions / **`911` cas retenus sur `2 716` sièges à étudier** (`3J` : 249/345, `4J` : 288/641, `5J` : 208/739, `6J` : 166/991).
- **Témoins moteur :** `0/591` différente sur les trois versions (`meme_jeu: True`).
- **Témoins bots :**
  - `feat/simulation-research` : `23/55` différentes (+ `2` absentes).
  - `labo-mesure` : `0/57` différentes.
  - `fusion-rc5` : `0/58` différentes (inclusion de `B3_PRUDENT`).
- **Exécution du banc fusionné :** [GitHub Actions run `51520655701`](https://github.com/antoineacquaviva/amazonia-sim-lab/actions/runs/51520655701), branche `tir/banc-v4-fusion-rc5` (commit `d6fccb2`, code `9cfc7b1485266b11`, PyPy 3.11.17, 4 cœurs, `1 056,6 s`), archivé dans [`data/digests/banc_fusion_rc5.json`](../data/digests/banc_fusion_rc5.json).

### Échelle des niveaux (score officiel en arbres, 394 parties / niveau)

| Niveau | `feat` (arbres / % / fins / tuiles) | `labo` (arbres / % / fins / tuiles) | `fusion-rc5` (arbres [IC 95 %] / % / fins / tuiles) | `fusion − feat` [IC 95 %] | `fusion − labo` [IC 95 %] | Débit `fusion` (p/s/cœur) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| `B0_UNIFORME` | 17,95 / 33,2 % / 0,8 % / 0,63 | 17,95 / 33,2 % / 0,8 % / 0,63 | **17,95** [17,34 ; 18,57] / 33,2 % / 0,8 % / 0,63 | `+0,00 [+0,00 ; +0,00]` (0,0 %) | `+0,00 [+0,00 ; +0,00]` (0,0 %) | 117,83 |
| `B1_DEBUTANT` | 20,34 / 37,6 % / 0,0 % / 0,00 | 20,34 / 37,6 % / 0,0 % / 0,00 | **20,34** [19,69 ; 20,99] / 37,6 % / 0,0 % / 0,00 | `+0,00 [+0,00 ; +0,00]` (0,0 %) | `+0,00 [+0,00 ; +0,00]` (0,0 %) | 59,70 |
| `B2_FAMILIAL` | 21,97 / 40,8 % / 1,0 % / 1,23 | 21,97 / 40,8 % / 1,0 % / 1,23 | **21,97** [21,25 ; 22,69] / 40,8 % / 1,0 % / 1,23 | `+0,00 [+0,00 ; +0,00]` (0,0 %) | `+0,00 [+0,00 ; +0,00]` (0,0 %) | 25,75 |
| `B3_ATTENTIF` | 25,40 / 47,4 % / 2,5 % / 2,12 | 35,37 / 66,0 % / 22,6 % / 7,35 | **35,37** [34,46 ; 36,27] / 66,0 % / 23,1 % / 7,34 | **`+9,96 [+9,31 ; +10,62]`** (98,2 %) | `+0,00 [-0,02 ; +0,02]` (0,8 %)* | 14,26 |
| `B4_EXPERT` | 35,79 / 66,8 % / 40,1 % / 5,06 | 35,71 / 66,6 % / 34,3 % / 5,18 | **35,79** [34,77 ; 36,82] / 66,8 % / 40,1 % / 5,06 | **`+0,00 [+0,00 ; +0,00]`** (0,0 %) | `+0,08 [-0,46 ; +0,62]` (75,1 %) | 2,61 |
| `B5_QUASI_OPTIMAL` | 35,78 / 66,7 % / 40,1 % / 4,80 | 34,64 / 64,6 % / 27,4 % / 5,05 | **35,78** [34,77 ; 36,79] / 66,7 % / 40,1 % / 4,80 | **`+0,00 [+0,00 ; +0,00]`** (0,0 %) | **`+1,14 [+0,72 ; +1,56]`** (49,0 %) | 1,73 |

*\*Preuve expérimentale directe de la fuite `_tile_probe_cache` : `git diff origin/labo-mesure -- bots/agents.py` ne contient **que** la suppression de `_tile_probe_cache`. Pourtant `0,8 %` des parties de `B3_ATTENTIF` changent de score (taux de fins anticipées `22,6 % → 23,1 %`, tuiles bâties `7,35 → 7,34`), démontrant que le cache interne contaminait réellement des appels ultérieurs portant la même clé `(observer_seat, tour, wave, etape, tile_id)`.*

Les 27 tuiles dont le taux de construction évolue d'au moins 15 points entre `feat` et `fusion-rc5` pour `B3_ATTENTIF` correspondent exactement au recalage voulu (passant par exemple de `0,0 %` à `75,8 %` sur `#09`, `0,0 %` à `71,1 %` sur `#12`, `0,0 %` à `43,0 %` sur `#13`, `0,0 %` à `39,8 %` sur `#14`, `0,0 %` à `32,0 %` sur `#15`, `6,2 %` à `98,4 %` sur `#20`, `2,3 %` à `50,8 %` sur `#30`).

### Épreuve de la première pose (911 cas retenus / 2 716 sièges)

| Candidat | `feat` plancher [IC 95 %] / plafond | `labo` plancher [IC 95 %] / plafond | `fusion-rc5` plancher [IC 95 %] / plafond |
| :--- | :---: | :---: | :---: |
| `B0_UNIFORME` | `+0,31 [0,26 ; 0,35]` / `+0,50` | `+0,17 [0,14 ; 0,21]` / `+0,37` | **`+0,17 [0,14 ; 0,21]` / `+0,37`** |
| `B3_ATTENTIF` | `+0,36 [0,32 ; 0,41]` / `+0,56` | `+0,16 [0,12 ; 0,19]` / `+0,35` | **`+0,16 [0,12 ; 0,19]` / `+0,35`** |
| `B4_EXPERT` | `+0,21 [0,17 ; 0,25]` / `+0,41` | `+0,10 [0,07 ; 0,13]` / `+0,29` | **`+0,09 [0,06 ; 0,12]` / `+0,29`** |

**Limites de comparabilité explicites :**
1. La suite des parties après la 1re pose est jouée par le `B3_ATTENTIF` de la branche mesurée (`suite_jouee_par: B3_ATTENTIF`). Les regrets de `feat` (barème `B3` prudent à `25,40` arbres) et de `labo` / `fusion-rc5` (barème `B3` recalé à `35,37` arbres) **ne sont pas sur le même barème** : la baisse apparente du regret de `B0` (`+0,31 → +0,17`) reflète la force supérieure du bot de suite, pas un meilleur hasard.
2. Les `911` cas retenus sur `2 716` sièges privilégient les positions calmes des petites tables (`72 %` retenus à 3J contre `17 %` à 6J) où la vue privée est aisément reconstituée.
3. Les écarts de débit entre `feat` (CPython 3.12, 8 workers) et `labo`/`fusion-rc5` (PyPy 3.11, 4 workers) ne sont pas comparables directement ; en revanche, entre `labo` et `fusion-rc5` (tous deux PyPy 3.11, 4 workers), le retour à `SearchReferenceAgent` de `feat` **améliore le débit** de `B4_EXPERT` (`2,12 → 2,61` p/s/cœur, `+23 %`) et `B5_QUASI_OPTIMAL` (`1,42 → 1,73` p/s/cœur, `+22 %`).

### Lecture croisée des deux pré-tirs Full (non cumulés)

- **`feat/simulation-research` (Full `3aac8c2`, 66 470 tâches principales) :** démontre l'intérêt décisif de conserver le **double horizon** (score officiel + projection T7) : `B4` triomphe dans `44,32 %` des cas pondérés et l'arrêt anticipé économise `+12,64` points de forêt par rapport à la poursuite au Tour 7 (`+14,06` points pour `B3`). Mesure également la passe de confirmation (`+5,29` pt chez `B3`, `+5,27` pt chez `B4` en NORMAL) et les 17 contrastes appariés.
- **`labo-mesure` (Full `b1aa3e0`, 12 étapes / ~400 000 parties) :** apporte l'anatomie mécaniste complète (variance de la chance `±11,5` pt `B3` / `±9,0` pt `B4`, enjeu de la 2e pose `14,3` / `11,0` arbres, grand livre exact des pertes et machines, privations d'usages, valeur de Shapley des Peuples, synergies d'ordre 2 sur 435 paires avec contrôle FDR + confirmation hors échantillon).

Les deux approches sont **complémentaires** et sont toutes deux présentes dans la version fusionnée.

---

## 3. Registre des divergences du moteur tranchées par la règle de départage

Règle appliquée sans consultation (Section 3) : (1) accord des deux branches → garder ; (2) divergence → celle qui applique une des 17 décisions de `docs/REGLES_RC5_MOTEUR.md` / `docs/REFERENCE_RC5.md` ; (3) sinon → moteur de `main`.

| Sujet / fonction | `main` (`36d6d93`) | `feat/simulation-research` | `labo-mesure` | Règle appliquée | Décision retenue & écartée | Impact témoins moteur |
| :--- | :--- | :--- | :--- | :---: | :--- | :---: |
| Accès aux Rêves en vague 1 (`wave1_tile_allowed`) | Limité à `#22`/`#24`/`#25` | Tous les Rêves actifs accessibles | Tous les Rêves actifs accessibles | **3.1** (accord des 2 branches) | **Retenu :** `wave1_tile_allowed` (décision 15). **Écarté :** restriction de `main`. | 0 / 591 (référence RC5 déjà alignée) |
| Fin d'Accalmie dans le stepper (`_advance_stepper` à `5A_SEAT`) | Ne déclenchait pas `finish_accalmie` avant `5A_SEAT` | Appelle `finish_accalmie` avant `5A_SEAT` | Non modifié | **3.2** (décision 10) | **Retenu :** `finish_accalmie` de `feat` (cohérence pas-à-pas / `play_game`, contrôle victoire anticipée avant enracinements auto T7). **Écarté :** comportement incomplet de `main`/`labo`. | 0 / 591 |
| Compteur `automatic_roots` (`GameMetrics`) | Confondu avec `accalmie_counts["ENRACINER"]` | Séparé sur `GameMetrics` | Non présent | **Observabilité** (décisions 9–10, zéro effet règle) | **Retenu :** champ `automatic_roots` de `feat`. | 0 / 591 |
| Garde dé des Oiseaux sur Toucan `#05` (`_reveal_and_apply_toucan`) | Pas de vérification explicite | Lève `ValueError` si dé invalide en révélation non contrôlée | Non présent | **Garde de sûreté rollout** (zéro effet règle) | **Retenu :** garde de `feat`. | 0 / 591 |
| Droit de vague 2 visible (`PlayerObservation.wave2_rights`) | Absent | Exposé en lecture seule (déductible de l'écran propre + tuiles publiques) | Absent | **3.3 / étanchéité BGA** (observabilité pure) | **Retenu :** champ `wave2_rights` de `feat`, conforme à l'information cachée BGA. | 0 / 591 |
| Drapeaux de variantes (`preplan_wave2`, `early_oiseaux_die`) & 6 curseurs numériques (`piste_tactiques`, `tactiques_params`, `repousse_symbols`, `dotation_*_poses`) | Absents | 2 drapeaux booléens (défaut `False`) | 6 curseurs chiffrés (défauts RC5) + garde `mod > 0 and tac.name == TAC_SUR_PLACE` pour `#18` | **Options orthogonales** (défauts = jeu RC5 exact) | **Retenus ensemble** ; jeu par défaut strictement inchangé. | 0 / 591 |
| Compteur `GameMetrics.tambour_placed` | Absent (`metrics_s3` estimait par soustraction) | Absent | Absent | **Correction de mesure** (zéro effet règle) | **Ajouté :** incrément dans `resolve_wave_simultaneous` ; corrige la sous-estimation causée par les pions expulsés par des Percées. | 0 / 591 |

---

## 4. Matrice complète des décisions d'arbitrage (Domaines A à F)

| Composant | Solutions des deux branches | Avantages et limites | Preuves expérimentales | Décision retenue & justification | Test de validation |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **A. Moteur (`engine/`)** | `feat` : `wave1_tile_allowed`, stepper 5A, `wave2_rights`, `automatic_roots`, Toucan guard, `preplan_wave2`/`early_oiseaux_die`. `labo` : `wave1_tile_allowed`, 6 curseurs numériques `GameConfig`, garde `#18`. | Complémentaires et orthogonaux ; aucun écart sur le jeu par défaut. | `591/591` témoins moteur identiques (CPython 3.12 & PyPy 3.11) ; fuzzer 300 parties vert. | **Union complète** + ajout de `tambour_placed` (commit `4f77396`). Zéro règle modifiée. | `scripts/temoins.py` (591 moteur), `test_fiche_regles_rc5.py`, `test_dream_access.py`, `test_reference_rc5.py`. |
| **B1. `bots/agents.py`** | `feat` : pas de cache inter-appels, `B3` prudent d'origine. `labo` : `_canonical_choice_key` corrigé (`ALTERER`, `SOURCE_PARCELLE`), `pairing_convention`, `ATTENTIVE_TILE_CALIBRATION=100.0`, **`_tile_probe_cache`**. | Le recalage + la correction chirale de `labo` sont excellents, mais `_tile_probe_cache` fuitait entre décisions. | `B3_ATTENTIF` : `+9,96 [+9,31 ; +10,62]` arbres et 29/30 tuiles bâties. Retrait du cache → `0,8 %` des parties `B3_ATTENTIF` modifiées. | **Base `labo-mesure` avec suppression totale de `_tile_probe_cache`** (commit `9918bfc`). Élimine toute fuite inter-sièges, inter-mondes ou intra-tour. | `test_lot3_bots.py` (`assert not hasattr(..., "_tile_probe_cache")`), invariance chirale/rotative, banc V4. |
| **B2. Profil `B3_PRUDENT`** | `feat` : ancien `B3_ATTENTIF` prudent (`25,40` arbres). `labo` : remplacé par le `B3_ATTENTIF` recalé (`35,37`). | Un seul `B3` fait perdre la sensibilité à l'appétit de construction. | `feat` montre que la construction modifie le signe de certaines tuiles (ex. `#21`, `#24`). | **Garder les deux sous deux noms distincts :** `B3_ATTENTIF` (recalé) et `B3_PRUDENT` (`tile_calibration=0.0`, ajouté **en fin** de `AGENT_KINDS` pour ne décaler aucun index). | `test_b3_prudent_profil_et_symetrie`, `temoins_rc5.json` (`B3_PRUDENT\|N4-MROI\|DIFFICILE`). |
| **B3. `bots/search.py` (`B4`/`B5`)** | `feat` : `SearchReferenceAgent` d'origine (`B4` 35,79, `B5` 35,78, dé Oiseaux en rollout). `labo` : retouches `_post_combat_value`, `MAX_OPTION_CHILDREN=24`, `first_k=max(2,...)`. | Les retouches de `labo` accélèrent parfois le tri mais dégradent nettement `B5` et ralentissent le banc V4 sous PyPy. | Banc V4 : `B5` `labo` = `34,64` vs `feat` = `35,78` (`-1,14 [-1,56 ; -0,72]`). Après fusion : **`+1,14 [+0,72 ; +1,56]`** récupéré et débit `+22 %` (`B5`) / `+23 %` (`B4`). | **Base `feat/simulation-research`** + plomberie neutre `pairing_convention` et `repousse_symbols`. Retouches heuristiques de `labo` écartées. | `test_bots_recherche_choisissent_de_oiseaux_en_simulation`, banc V4 (`0,00` vs `feat` sur `B4`/`B5`). |
| **B4. `bots/beliefs.py` & `valuation.py` & `panel.py`** | `feat` : `obs.wave2_rights` dans `beliefs.py`. `labo` : `cfg.repousse_symbols` dans `valuation.py`, profils `*_SANS_APPARIEMENT` dans `panel.py`. | Aucun conflit conceptuel ; renforce l'étanchéité et la paramétrabilité. | Tests unitaires & banc V4 (`0/58` témoins bots divergents). | **Fusion propre** (`beliefs` de `feat`, `valuation` de `labo`, `panel` de `labo` + `B3_PRUDENT`). | `pytest` (lot A) + `scripts/temoins.py`. |
| **C1. Statistiques (`campaigns/stats.py`, `metrics_s3.py`)** | `feat` : `cluster_stats` (`math.fsum`), pondération stratifiée homogène, `scenario_seed=-1`, `bot_seed=-1`, `pair_key`, double horizon officiel + T7. `labo` : `Estimate`, `paired_delta_stats`, `measure_status`, filtrage FDR/EB, échantillons équilibrés par Peuple. | Approches très complémentaires ; l'union couvre exactitude numérique, inférence appariée et contrôle des faux positifs. | Vérifié par `test_lot1_mesures.py`, `test_s3_s4_s5_campaigns.py`, `valider_pretir.py smoke`. | **Union complète** + correctif `tambour_used_count = m_t7.tambour_placed` (commit `b8e1d7a`). | `test_tambour_used_count_compte_les_poses_pas_les_evictions`, `valider_pretir.py smoke`. |
| **C2. Sonde de flexibilité (`campaigns/metrics_s4.py`)** | Les deux partagent la correction `_RigidPreRevealAgent`. `feat` ajoute `_WaveTrace`/`_score_wave_options` et `alternating_difficulties`. | La sonde ne plantait plus, mais masquait les replis `ValueError` et les suites de longueurs inégales. | Sur 24 cercles (`max_events=24`), `4` replis et `1` décalage de longueur observés (voir §6). | **Garder la correction commune** + ajouter `fallback_count`, `rigid_fallback_decisions` et `sequence_length_mismatch_events`. `FLEX` smoke élargi à 2 cercles (`[circle 1, circle 2]`). | `test_le_joueur_rigide_choisit_a_l_aveugle_quand_la_simulation_echoue`, `test_pretir.py`. |
| **D. Instruments d'analyse & campagnes** | `feat` : `study.py` / `calibration.py` / `comparisons.py`, 22 profils / 17 contrastes dans `runner_s5.py`, `valider_pretir.py`. `labo` : 11 instruments (`labo`, `chance`, `synergies`, `apport`, `enjeux`, `usages`, `causes`, `competence`, `banc_commun`, `programme`, `temoins`). | Répondent à des questions différentes (loupe rapide / bilan S3-S4-S5 / anatomie mécaniste). | 117/117 tests du lot labo passés ; `pre_tir --smoke` 12/12 étapes (87,3 s) ; `valider_pretir.py smoke` vert. | **Intégration complète des deux familles** avec `B3_PRUDENT`, `preplan_wave2` et `early_oiseaux_die` câblés dans `labo.py` et `study.py` (commits `b8e1d7a`, `2ffe8a8`). | `test_lot4_*.py`, `test_pre_tir.py`, `test_study.py`, `test_banc_commun.py`. |
| **E. Infrastructure & Workflows CI** | `feat` : `validate.yml` (doublon), `pretir-recherche.yml` (figé sur empreinte `2286203d...`). `labo` : `portique.yml` (CPython 3.12 + PyPy 3.11), `tir.yml` (tirs PyPy à la demande). | `tir.yml` est indispensable pour exécuter gratuitement des mesures longues sous PyPy 3.11. `validate.yml` ferait doublon ; `pretir-recherche.yml` est obsolète après fusion. | `tir.yml` validé en conditions réelles par le run `51520655701` (17 m 50 s, code 0). | **Retenir `portique.yml` (élargi à `timeout-minutes: 25`, `valider_pretir.py smoke` et `labo.py etude confirmation --pairs 2`) et `tir.yml`. Écarter `validate.yml` et `pretir-recherche.yml`.** | Exécution CI `Portique 7 portes` sur la PR d'intégration. |
| **F. Interface IA unifiée** | `feat` : `run_campagne_v1_0_rc1.py --study/--replay` (cache, `--case`, `--tables`, jetons `sr2.*`). `labo` : `scripts/labo.py`, `scripts/tir.py`, `docs/METHODE_LABO.md`, `.claude/skills/labo-amazonia/SKILL.md`. | Une seule entrée CLI réduit la friction et la consommation de tokens pour toutes les IA (Claude, ChatGPT, Gemini…). | Cache hit vérifié (`games_run: 0`), rejeu sans cache bit-à-bit identique (`effects`, `official_score_pairs`), `B3_PRUDENT` fonctionnel. | **CLI unifiée `scripts/labo.py`** exposant les deux échelles (`etude`/`rejouer` + balance 11 instruments + `pretir`), alias de `--study`/`--replay`, documentée dans `AGENTS.md`, `USAGE.md`, `docs/METHODE_LABO.md`, `SKILL.md`. | `test_labo_etude_et_rejouer` + vérification manuelle cache/rejeu. |

---

## 5. Audit des parties témoins (`tests/temoins_rc5.json`)

- **Total :** `649` parties (`591` `moteur` + `58` `bots`).
- **Famille `moteur` :** **`591/591` strictement inchangées** (CPython 3.12 et PyPy 3.11). Aucune référence moteur modifiée.
- **Famille `bots` :** `49/58` inchangées, **`9` entrées ajoutées ou mises à jour** lors du commit `9918bfc` (uniquement en raison de l'ajout de `B3_PRUDENT` et du retour au `SearchReferenceAgent` de `feat/simulation-research`) :

| Clé témoin | Ancienne référence (`labo-mesure`) | Nouvelle référence (`fusion-rc5`) | Motif |
| :--- | :--- | :--- | :--- |
| `B3_PRUDENT\|N4-MROI\|DIFFICILE` | *(absent)* | `21 D7 65a6f4931682` | Ajout du profil prudent historique |
| `B4_EXPERT\|N3-OHI\|DIFFICILE` | `32 S4 f3c609e1d7b3` | `32 S4 d46d55c05a0b` | Retour à `search.py` de `feat` |
| `B4_EXPERT\|N4-RHOE\|NORMAL` | `32 D7 3db5d2b38b54` | `30 D7 6fbc6889a594` | Retour à `search.py` de `feat` |
| `B4_EXPERT\|N5-MREHO\|DIFFICILE` | `40 S5 7462e1e6e5cc` | `40 S5 49b36e026ed9` | Retour à `search.py` de `feat` |
| `B4_EXPERT\|N6-MREIHO\|NORMAL` | `56 S3 ad9a664abb23` | `51 D7 3c26a6c56a94` | Retour à `search.py` de `feat` |
| `B4_SANS_APPARIEMENT\|N3-MOH\|NORMAL` | `26 D7 e8c150e3502e` | `26 V6 2e6bef2d30bb` | Retour à `search.py` de `feat` |
| `H1_PARAVENTS_OUVERTS\|N3-MOH\|DIFFICILE` | `15 D7 961332819b3c` | `14 D7 8cf735c6a569` | Retour à `search.py` de `feat` |
| `H1_PARAVENTS_OUVERTS\|N5-MROHI\|DIFFICILE` | `34 D7 74714ff364cb` | `33 D7 0bef371714fd` | Retour à `search.py` de `feat` |
| `H1_PARAVENTS_OUVERTS\|N6-MORHEI\|NORMAL` | `51 D7 281c658efe04` | `55 S4 41748a3202ee` | Retour à `search.py` de `feat` |

Les 58 témoins `bots` ont été vérifiés à `0` différence en local (CPython 3.12) **et** sur GitHub Actions (PyPy 3.11, run `51520655701`).

---

## 6. Limites connues, découvertes de fusion et améliorations futures

### Découverte empirique de la sonde de flexibilité enrichie

Les nouveaux compteurs `rigid_fallback_decisions` et `sequence_length_mismatch_events` ajoutés à `run_flexibility_probe` révèlent que, sous le `B3_ATTENTIF` recalé, le joueur rigide échoue fréquemment à rejouer son plan initial dès qu'un choix change :

| Échantillon mesuré (`NORMAL` / `DIFFICILE`) | `n_events` | `total_concertation_decisions` | `rigid_fallback_decisions` | `sequence_length_mismatch_events` | `pivot_rate_pct` | `mean_net_trees_gain` |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| Cercle 1 (`MAMMIFERES`, `REPTILES`, `OISEAUX`) | 1 | 0 | 0 | 0 | 0,0 % | 0,00 |
| Cercle 2 (`MAMMIFERES`, `REPTILES`, `HUMAINS`) | 2 | 6 | **4** | 0 | 0,0 % | 0,00 |
| Cercle 3 (`MAMMIFERES`, `REPTILES`, `ENTITES`) | 2 | 5 | **2** | 0 | 20,0 % | 0,00 |
| Cercle 6 (`MAMMIFERES`, `OISEAUX`, `ENTITES`) | 1 | 3 | **2** | 0 | 0,0 % | 0,00 |
| Premiers 24 cercles (`max_events=24`) | 24 | 59 | **4** | **1** | 8,47 % | +0,25 |

**Conséquence :** les chiffres de flexibilité doivent toujours être lus **avec** leur taux de repli et de désalignement de longueur, sans les assimiler à un pur effet d'adaptation tactique. Sur le cercle 1 seul, l'absence de décision de concertation expliquait l'échec du `smoke` initial (résolu en portant le `smoke` `FLEX` à 2 cercles).

### Autres limites connues à garder en tête

1. **Sonde de nature des décisions (Accalmie) :** qualifie 100 % des choix d'Accalmie comme des dilemmes (artefact de seuil hérité, signalé dans `PRETIR_RECHERCHE_RC5.md`). Ne pas juger l'intérêt humain d'une phase sur cette seule étiquette.
2. **Zones aveugles des bots :** *La Veillée des Racines* reste presque inexplorée par `B3_ATTENTIF` ; `B4_EXPERT` utilise peu les Gardiens actifs ; `B5_QUASI_OPTIMAL` plafonne au même score que `B4_EXPERT` (`35,78` vs `35,79`) ; la borne `H1_PARAVENTS_OUVERTS` reste limitée par le budget de recherche de `B4`.
3. **Biais de sélection de `epreuve` :** `911/2 716` sièges retenus (situations calmes et petites tables surreprésentées) ; regret encadré (plancher / plafond) sans mesure ponctuelle exacte.
4. **Privations (`usages`) ≠ variantes de règle :** les coéquipiers simulés ignorent que l'option est retirée.
5. **Validité externe :** aucune partie humaine anonymisée n'a encore été injectée via `--tables`.
6. **Durée `pytest` sous CPython 3.12 :** les 235 tests totalisent ~10 min 28 s en séquentiel local (152 lot A : 3 m 31 s ; 83 lot B : 6 m 56 s). Le workflow `portique.yml` dispose de `timeout-minutes: 25` pour exécuter l'intégralité de `verify_lot.py` d'un trait.

### Pistes d'amélioration post-fusion

- Enrichir les bots `B4`/`B5` (exploration explicite des sanctuaires *Veillée des Racines* et vraie borne `H1` à budget élargi) dans une branche dédiée, validée par le banc commun V4.
- Recalibrer les seuils de la sonde de nature des décisions.
- Ajouter à `causes` une classification des Percées en « inévitables / évitables par la table / évitables par le joueur ».
- Intégrer les premiers CSV anonymisés de parties humaines sans chat via `scripts/labo.py etude ... --tables`.

---

## 7. Validations obtenues sur la branche d'intégration

| Contrôle | Outil / environnement | Résultat |
| :--- | :--- | :--- |
| Intangibilité sources scellées | `git diff -- docs/sources_v9/` | Vide (OK) |
| Portes 1–3 et 7 (`verify_lot.py`) | CPython 3.12 (fuzzer 300 parties, 69 fichiers `.py`, catalogue SSOT, UTF-8/LF) | **4/4 OK** |
| Analyse statique & typage | `ruff check .` + `pyright` | **All checks passed / 0 error, 0 warning** |
| Suite de tests complète | `pytest` (235 tests collectés : lot A 152 + lot B 83) | **235/235 passés (0 échec)** |
| Parties témoins | `scripts/temoins.py` (CPython 3.12 + PyPy 3.11) | **649/649 identiques (591 moteur, 58 bots)** |
| Smoke campagne & validateur | `run_campagne_v1_0_rc1.py --smoke` + `valider_pretir.py smoke` | **OK** (98 parties, 3,27 s, SHA-256 `8e5251b8…`) |
| Pré-tir smoke & banc essai | `pre_tir.py --smoke --workers 2` + `banc.py tirer --taille essai` | **12/12 étapes (87,3 s) + essai OK** |
| Cache & rejeu loupe | `--study`/`--replay` et `labo.py etude`/`rejouer` (`B3_PRUDENT`, `--case 1`) | **Cache hit exact + rejeu bit-à-bit identique** |
| Banc commun V4 complet | GitHub Actions `51520655701` (PyPy 3.11.17, 4 cœurs, `1 056,6 s`) | **Vert** (`B3` 35,37 / `B4` 35,79 / `B5` 35,78) |
| CI intégration PR | `Portique 7 portes` (CPython 3.12 + PyPy 3.11) | *Vérifiée sur la PR avant fusion* |

---

## 8. Proposition de protocole pour la grande campagne d'évaluation post-fusion

Le simulateur est **mûr et stabilisé** pour la grande campagne d'évaluation de `v1.0-rc5`. Protocole recommandé en 4 phases (aucune lancée dans le cadre de la présente fusion) :

1. **Verrou de départ (1 min) :** partir du commit fusionné de `main`, vérifier `scripts/temoins.py` (649/649) et `verify_lot.py` (7/7), figer le SHA et la graine `20261223`.
2. **Campagne générale double-horizon (`S3-S4-S5 Full`, sur `amazonia-vm` ou 4 shards PyPy GitHub Actions) :**
   - Exécuter `run_campagne_v1_0_rc1.py --full` + `valider_pretir.py full`.
   - Rapporter systématiquement **les deux horizons** (Score officiel et Projection T7) pour `B3_PRUDENT`, `B3_ATTENTIF`, `B4_EXPERT`, `B3_SANS_APPARIEMENT` et `B4_SANS_APPARIEMENT`, avec intervalles à 95 % appariés et contrôle FDR sur les 30 tuiles / 15 frontières.
   - Lire `rigid_fallback_decisions` et `sequence_length_mismatch_events` en regard de la sonde de flexibilité.
3. **Batterie mécaniste du labo (en parallèle par `scripts/tir.py` sous PyPy 3.11) :**
   - `causes`, `enjeux`, `usages`, `chance` (incluant présence des Peuples `--tables 160 --repliques 1`), `apport` (avec 3 bots neutres `B0`/`B1`/`B2`), et `synergies` (dépistage FDR sur 435 paires + confirmation hors échantillon).
   - Comparer `B3_ATTENTIF` et `B4_EXPERT` côte à côte : ne retenir comme constat robuste que ce qui tient avec les deux familles et sous sensibilité `*_SANS_APPARIEMENT`.
4. **Confrontation aux tables humaines (hors simulateur) :**
   - Collecter des parties humaines anonymisées sans chat et les confronter aux distributions du simulateur via `scripts/labo.py etude ... --tables <csv>`, en ciblant en priorité les zones aveugles identifiées (*Veillée des Racines*, Gardiens actifs, entraide, 1re vague).
