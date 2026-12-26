# Essai de règles : Dossier 2ter (« Oubli de case entière par zone 1–5 / 1–4 + Tambour d'appel »)

**Branche dédiée `essai-reves-d2ter` — aucune valeur par défaut de `main` n'a été modifiée.** Les cinq nouvelles options de `GameConfig` restent éteintes (`False` / `None`) en attente de la décision de l'auteur. « Jeu actuel » désigne ci-dessous le Cœur `v1.0-rc5` avec « La Clairière aux Racines » active par défaut (base `main` `b4ad48c`, incluant `22f411f`).

## En bref

- **Deux commits strictement séparés** (exigence E3 du guide méthodologique) :
  - Commit 1 (`05e5f4cf355f92bf838292a822b052091ff0c5db`) : moteur seul, 5 options éteintes par défaut, helper pur `max_col_oubli_reve`, exposition dans `campaigns/` (`labo.py`, `registre.py`, `metrics_s3.py`), documentation `docs/REGLES_RC5_MOTEUR.md` (section `5 ter`) et tests unitaires moteur (`tests/test_d2ter.py`). Zéro diff dans `bots/`, `docs/sources_v9/` et `tests/temoins_rc5.json`.
  - Commit 2 (`2cb9e01fa40377e1e157b80b0b8f57892b07bafe`) : adaptation générique des deux familles de bots (`bots/agents.py`, `bots/beliefs.py`, `bots/search.py`) et tests dédiés (`tests/test_bots_d2ter.py`), **zéro identifiant `#\d\d` dans `bots/`**, invariance chirale et rotationnelle stricte (`0.000`). Options éteintes : **649/649 parties témoins** identiques et `labo.py bouge --depuis 05e5f4cf355f92bf838292a822b052091ff0c5db` : *« Rien n'a bougé : 41 mesures comparées, toutes identiques. »*
- **Volume mesuré :** **16 tirs distants** sur GitHub Actions (`PyPy 3.11.17`, 4 cœurs), **120 800 parties**, **5 690,9 s** de calcul cumulé (~1 h 35 min), **16/16 code 0 (`success`)**.
- **Positionnement face aux essais précédents** (`docs/ESSAI_REVES_D2_2BIS.md`, sur `origin/essai-reves-d2-2bis`) :
  - Dossier 2ter se situe **nettement au-dessus de 2bis-A et 2bis-B**, et **proche du Dossier 2** :
    - `d2ter-bouquet` contre jeu actuel : `B4_EXPERT` `−0,52` (`NEGLIGEABLE`), `−0,77` (`EFFET_NEGATIF`) et `−0,89` (`EFFET_NEGATIF`), fins anticipées `−2,1` à `−4,6` points ; `B3_ATTENTIF` `−0,92` à `−1,00` (`EFFET_NEGATIF` × 3), fins anticipées `−4,1` à `−5,8` points (`DEPEND_DU_BOT_OU_DE_L_OBJECTIF`).
    - À titre de comparaison : Dossier 2 (`d2-bouquet`) donnait `−0,44` à `−0,65` (`B4`) et `−1,05` à `−1,17` (`B3`, fins ant. `−7,8` à `−9,5`) ; 2bis-A donnait `−1,50` à `−2,56` (`B4`) et `−3,90` à `−4,55` (`B3`) ; 2bis-B donnait `−2,29` à `−4,50` (`B4`) et `−6,80` à `−7,06` (`B3`).
- **Source exacte du coût de Dossier 2ter :**
  - `d2ter-oubli-seul` explique la quasi-totalité de l'écart (`−0,47` à `−0,75` sur `B4`, `−0,90` à `−0,96` sur `B3`).
  - L'effet est **quasi nul hors des tables à 2 Peuples Oniriques** (`d2ter-sans-humains`, 37 tables : `−0,61` `B4` / `−0,34` `B3`, `NEGLIGEABLE ROBUSTE`) et **concentré sur les tables à 2 Oniriques où la zone est réduite à `1..4`** (`d2ter-2oniriques-voisins`, 64 tables `#24` : **`−1,72` `B4` / `−1,97` `B3`**, `EFFET_NEGATIF ROBUSTE`, fins ant. `−6,4` / `−10,7` points).
  - Le témoin `d2ter-vs-fixe4` est nul (`−0,12` à `+0,10`, 6/6 `NEGLIGEABLE ROBUSTE`) ; le témoin `d2ter-vs-fixe5` est `NEGLIGEABLE ROBUSTE` mais **uniformément positif** (`+0,24` à `+0,50` `B4` ; `+0,59` à `+0,71` `B3`, fins ant. `+2,3` à `+4,2` pts), quantifiant le gain qu'apporte l'extension de la zone `1..5` aux tables à 2 Oniriques.
  - Ajouter `cheffe_chantier_entame` par-dessus Dossier 2ter (`d2ter-plus-cheffe`, 64 tables `#23`) aggrave la baisse de `−0,71` à `−1,67` (`B4`) et de `−1,66` à `−2,17` (`B3`, fins ant. `−15,6` à `−17,4` pts), confirmant l'intérêt de conserver la règle actuelle de `#23`.
- **Absence totale de biais d'effondrement sur `B3_ATTENTIF` :** contrairement à 2bis, priver toute la table des Rêves actifs coûte **`+6,47` arbres (`B4`) et `+3,93` (`B3`)**, et priver les tables avec Humains du Tambour coûte **`+3,28` (`B4`) et `+5,04` (`B3`)**. Les deux bots obtiennent le même score moyen sous D2ter (`B3 → B4` : `+0,2` point de forêt `[−0,8 ; +1,1]`, `0,02×` la chance).

## 1. Ce qui est essayé

Cinq options ajoutées dans `GameConfig` (`engine/state.py`, toutes `False` / `None` par défaut, avec validation stricte dans `__post_init__`). Le détail moteur figure dans [`REGLES_RC5_MOTEUR.md`](REGLES_RC5_MOTEUR.md), section `5 ter`.

| Option | Type / défaut | Rôle |
| --- | --- | --- |
| `gardiens_vague1` | `bool = False` | En 1re vague, tout Gardien volontaire `ACTIF` ayant au moins 1 place libre est ouvert à tous les sièges (même hors de ses deux frontières) |
| `tambour_appel` | `bool = False` | Loi « Tout Défenseur prime sur le Tambour » : un Rêve portant `1 Défenseur + Tambour` reste ouvert à un 2e vrai Défenseur (relève immédiate en Vague 1/2 ou via `#11`) ; l'Oubli exige `2` vrais Défenseurs ; `#21` ne compte que `occupants` ; `#22` exige `>= 1` vrai Défenseur |
| `oubli_case_entiere` | `bool = False` | En `4.B` Temps 1, un Rêve armé sur `col <= max_col_oubli_reve(cfg)` nettoie les jetons de rayons rasés sur `col` puis Oublie **toutes** les machines présentes sur `col` tous Peuples confondus (ordre canonique), avec anneau Entités et recul collectif `#26` (1 activation). En sas haut (`col > zone_max`), aucun Oubli mais Glissement et pouvoirs restent actifs |
| `oubli_zone_fixe` | `int \| None = None` | Témoin exigeant `oubli_case_entiere=True` (`1 <= v <= 6`) : fige la borne `max_col_oubli_reve` au lieu de la moduler (`5` si `<= 1` Onirique, `4` si `>= 2` Oniriques) |
| `cheffe_chantier_entame` | `bool = False` | Témoin : `#23` Le Rêve de la Cheffe ne cible que les tuiles `A_CONSTRUIRE` portant déjà au moins 1 vrai Défenseur |

Le bouquet principal **Dossier 2ter** combine `gardiens_vague1=true`, `tambour_appel=true`, `oubli_case_entiere=true` (en conservant la règle actuelle de `#23` La Cheffe). Les options abandonnées des essais précédents (`oubli_chaine`, `oubli_empilement`, `cheffe_chantier_allie`) sont totalement absentes de cette branche.

## 2. Protocole de mesure & garde-fous

- **Paires appariées (CRN)** : même table, mêmes tirages, mêmes graines de bot ; l'écart est toujours `variante − référence` en arbres au score officiel (seuil d'intérêt : `1,0` arbre), avec intervalle de confiance à 95 % (`IC95`).
- **Deux familles de bots × trois objectifs (`--robuste`)** : `B4_EXPERT` (recherche en faisceau / mondes de croyance) et `B3_ATTENTIF` (heuristique analytique), chacun évalué avec fin anticipée sans bonus, avec bonus (réglage courant) et prioritaire.
- **Témoins d'échelle, de composition et d'appariement** : 3 J et 6 J, tables sans Humains (`--sans-tuiles 21,22,23,24,25`, 37 tables à 0 ou 1 Onirique), tables où Humains et Entités sont voisins (`--avec-tuiles 24`, 64 tables à 2 Oniriques en zone `1..4`), et témoin sans convention d'appariement (`B4_SANS_APPARIEMENT`, `B3_SANS_APPARIEMENT`).
- **Anatomie mécaniste** : `causes` (768 parties par bras), `apport` Shapley (`B4/B1` 192 blocs, `B3/B2` 384 blocs), `chance` (160 tables × 4 pioches × 4 dés × 1 réplique) et `usages` (`B4` 192 blocs, `B3` 384 blocs).
- **Garde-fous validés (options éteintes)** :
  - `649/649` parties témoins (`591` moteur + `58` bots) identiques sans `--update` après Commit 1 et Commit 2 ;
  - `labo.py bouge --depuis 05e5f4cf355f92bf838292a822b052091ff0c5db` : `41/41` mesures d'essai identiques entre Commit 1 et Commit 2 ;
  - invariance chirale et rotationnelle stricte (`0.000`) vérifiée sur `B3_ATTENTIF` et `B4_EXPERT` dans `tests/test_bots_d2ter.py` (12/12 verts) ;
  - zéro constante chaîne `#\d\d` dans `bots/` (contrôle AST `verify_lot.py` sur 86 fichiers Python) ;
  - `tests/test_d2ter.py` (11/11 verts), `ruff`, `pyright`, portes `1/7`, `2/7`, `3/7` et `7/7` (fuzzer 300 parties), smoke test campagne + `valider_pretir.py smoke` verts, et `git diff -- docs/sources_v9/ tests/temoins_rc5.json` strictement vide.
  - Note d'exécution locale : la commande unique `verify_lot.py` sous CPython 3.12 dépasse la limite de 600 s de la sandbox pendant `test_pre_tir.py::test_programme_complet_a_la_plus_petite_taille` ; l'ensemble des tests `pytest` découpé en deux passes et toutes les portes individuelles ont réussi à 100 %.

## 3. Match principal & isolation des briques et bornes (5 tirs)

Les colonnes `Éveil`, `Sommeil` et `Double` indiquent `référence → variante` (% des parties). Seuil d'intérêt : `1,0` arbre.

### 3.1 Bouquet Dossier 2ter contre jeu actuel (`tir/d2ter-bouquet`, 18 432 parties)

| Bot / objectif | Écart [IC95] (arbres) | Réf. | Fins ant. (Δ pts) | Éveil % | Sommeil % | Double % | Verdict |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `B4_EXPERT` / sans bonus | −0,52 [−0,74 ; −0,29] | 31,28 | 21,29 % (−2,1) | 0,13 → 0,07 | 21,16 → 19,14 | 0,00 → 0,00 | `NEGLIGEABLE` (PRECISION) |
| `B4_EXPERT` / avec bonus | −0,77 [−1,05 ; −0,49] | 33,05 | 46,09 % (−4,6) | 9,96 → 7,81 | 35,42 → 33,27 | 0,72 → 0,39 | `EFFET_NEGATIF` (PLAFOND) |
| `B4_EXPERT` / prioritaire | −0,89 [−1,18 ; −0,61] | 34,17 | 52,93 % (−4,1) | 9,83 → 8,20 | 41,73 → 39,58 | 1,37 → 1,04 | `EFFET_NEGATIF` (PLAFOND) |
| `B3_ATTENTIF` / sans bonus | −1,00 [−1,21 ; −0,78] | 33,45 | 30,08 % (−5,8) | 0,00 → 0,00 | 30,08 → 24,28 | 0,00 → 0,00 | `EFFET_NEGATIF` (PRECISION) |
| `B3_ATTENTIF` / avec bonus | −0,93 [−1,16 ; −0,71] | 33,04 | 26,43 % (−5,6) | 0,46 → 0,26 | 25,78 → 20,57 | 0,20 → 0,00 | `EFFET_NEGATIF` (PRECISION) |
| `B3_ATTENTIF` / prioritaire | −0,92 [−1,16 ; −0,69] | 32,47 | 35,29 % (−4,1) | 8,53 → 8,07 | 26,43 → 22,79 | 0,33 → 0,33 | `EFFET_NEGATIF` (PRECISION) |

Robustesse : `DEPEND_DU_BOT_OU_DE_L_OBJECTIF` (1 536 paires par cellule).

### 3.2 Brique `oubli_case_entiere` seule contre jeu actuel (`tir/d2ter-oubli-seul`, 18 432 parties)

| Bot / objectif | Écart [IC95] (arbres) | Réf. | Fins ant. (Δ pts) | Éveil % | Sommeil % | Double % | Verdict |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `B4_EXPERT` / sans bonus | −0,47 [−0,69 ; −0,25] | 31,28 | 21,29 % (−2,2) | 0,13 → 0,13 | 21,16 → 18,95 | 0,00 → 0,00 | `NEGLIGEABLE` (PRECISION) |
| `B4_EXPERT` / avec bonus | −0,75 [−1,02 ; −0,47] | 33,05 | 46,09 % (−3,6) | 9,96 → 8,85 | 35,42 → 33,14 | 0,72 → 0,46 | `EFFET_NEGATIF` (PLAFOND) |
| `B4_EXPERT` / prioritaire | −0,73 [−1,03 ; −0,44] | 34,17 | 52,93 % (−2,9) | 9,83 → 9,51 | 41,73 → 39,19 | 1,37 → 1,30 | `EFFET_NEGATIF` (PLAFOND) |
| `B3_ATTENTIF` / sans bonus | −0,96 [−1,17 ; −0,76] | 33,45 | 30,08 % (−5,9) | 0,00 → 0,00 | 30,08 → 24,15 | 0,00 → 0,00 | `EFFET_NEGATIF` (PRECISION) |
| `B3_ATTENTIF` / avec bonus | −0,90 [−1,11 ; −0,68] | 33,04 | 26,43 % (−5,7) | 0,46 → 0,26 | 25,78 → 20,38 | 0,20 → 0,13 | `EFFET_NEGATIF` (PRECISION) |
| `B3_ATTENTIF` / prioritaire | −0,94 [−1,17 ; −0,71] | 32,47 | 35,29 % (−2,9) | 8,53 → 8,66 | 26,43 → 23,31 | 0,33 → 0,46 | `EFFET_NEGATIF` (PRECISION) |

Robustesse : `DEPEND_DU_BOT_OU_DE_L_OBJECTIF` (1 536 paires par cellule). L'ajout de `gardiens_vague1` + `tambour_appel` à `oubli_case_entiere` ne déplace la moyenne que de `−0,02` à `−0,16` arbre sur `B4_EXPERT` et de `−0,04` à `+0,02` sur `B3_ATTENTIF`.

### 3.3 Témoins de borne fixe (`tir/d2ter-vs-fixe4`, `tir/d2ter-vs-fixe5`) et `#23` (`tir/d2ter-plus-cheffe`)

Écart = variante − Dossier 2ter modulé (`1..5` si `<= 1` Onirique, `1..4` si `>= 2` Oniriques).

**Borne fixe `1..4` partout moins Dossier 2ter (`tir/d2ter-vs-fixe4`, 1 152 parties, 96 paires/cellule) :**

| Bot / objectif | Écart [IC95] (arbres) | Réf. D2ter | Fins ant. (Δ pts) | Verdict |
| --- | --- | --- | --- | --- |
| `B4_EXPERT` / sans bonus | +0,00 [−0,15 ; +0,15] | 31,74 | 23,96 % (+0,0) | `NEGLIGEABLE` (PRECISION) |
| `B4_EXPERT` / avec bonus | +0,10 [−0,02 ; +0,23] | 31,71 | 38,54 % (+2,1) | `NEGLIGEABLE` (PRECISION) |
| `B4_EXPERT` / prioritaire | −0,10 [−0,30 ; +0,09] | 33,01 | 43,75 % (−1,0) | `NEGLIGEABLE` (PRECISION) |
| `B3_ATTENTIF` / sans bonus | −0,12 [−0,32 ; +0,07] | 32,54 | 20,83 % (−1,0) | `NEGLIGEABLE` (PRECISION) |
| `B3_ATTENTIF` / avec bonus | −0,09 [−0,28 ; +0,09] | 32,14 | 19,79 % (−1,0) | `NEGLIGEABLE` (PRECISION) |
| `B3_ATTENTIF` / prioritaire | −0,09 [−0,28 ; +0,09] | 31,72 | 28,12 % (−1,0) | `NEGLIGEABLE` (PRECISION) |

Robustesse : `ROBUSTE`.

**Borne fixe `1..5` partout moins Dossier 2ter (`tir/d2ter-vs-fixe5`, 7 680 parties) :**

| Bot / objectif | Écart [IC95] (arbres) | Réf. D2ter | Fins ant. (Δ pts) | Paires | Verdict |
| --- | --- | --- | --- | --- | --- |
| `B4_EXPERT` / sans bonus | +0,24 [−0,00 ; +0,49] | 30,87 | 18,49 % (+0,3) | 384 | `NEGLIGEABLE` (PRECISION) |
| `B4_EXPERT` / avec bonus | +0,36 [+0,12 ; +0,60] | 32,09 | 40,23 % (+0,1) | 768 | `NEGLIGEABLE` (PRECISION) |
| `B4_EXPERT` / prioritaire | +0,50 [+0,30 ; +0,69] | 33,28 | 48,83 % (+0,8) | 1 536 | `NEGLIGEABLE` (PRECISION) |
| `B3_ATTENTIF` / sans bonus | +0,70 [+0,47 ; +0,92] | 32,08 | 20,83 % (+4,2) | 384 | `NEGLIGEABLE` (PRECISION) |
| `B3_ATTENTIF` / avec bonus | +0,59 [+0,36 ; +0,82] | 31,88 | 19,79 % (+3,4) | 384 | `NEGLIGEABLE` (PRECISION) |
| `B3_ATTENTIF` / prioritaire | +0,71 [+0,47 ; +0,95] | 31,38 | 32,03 % (+2,3) | 384 | `NEGLIGEABLE` (PRECISION) |

Robustesse : `ROBUSTE`. Toutes les 6 cellules sont positives : relever les tables à 2 Oniriques de `1..4` à `1..5` regagne **`+0,24` à `+0,50` arbre (`B4_EXPERT`)** et **`+0,59` à `+0,71` arbre (`B3_ATTENTIF`)**, soit la majeure partie de l'écart global du bouquet par rapport au jeu actuel.

**Effet propre de `cheffe_chantier_entame` par-dessus Dossier 2ter (`tir/d2ter-plus-cheffe`, 64 tables `#23`, 18 432 parties) :**

| Bot / objectif | Écart [IC95] (arbres) | Réf. D2ter | Fins ant. (Δ pts) | Éveil % | Sommeil % | Double % | Verdict |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `B4_EXPERT` / sans bonus | −0,71 [−0,93 ; −0,50] | 31,37 | 29,49 % (−3,1) | 0,00 → 0,07 | 29,49 → 26,37 | 0,00 → 0,00 | `NEGLIGEABLE` (PRECISION) |
| `B4_EXPERT` / avec bonus | −0,89 [−1,16 ; −0,62] | 33,42 | 51,50 % (−5,3) | 8,79 → 3,58 | 41,73 → 42,38 | 0,98 → 0,26 | `EFFET_NEGATIF` (PLAFOND) |
| `B4_EXPERT` / prioritaire | −1,67 [−1,97 ; −1,37] | 34,62 | 64,00 % (−12,8) | 17,06 → 8,20 | 44,86 → 42,32 | 2,08 → 0,72 | `EFFET_NEGATIF` (PLAFOND) |
| `B3_ATTENTIF` / sans bonus | −1,72 [−1,95 ; −1,49] | 33,31 | 41,21 % (−15,8) | 0,00 → 0,00 | 41,21 → 25,39 | 0,00 → 0,00 | `EFFET_NEGATIF` (PRECISION) |
| `B3_ATTENTIF` / avec bonus | −1,66 [−1,89 ; −1,43] | 32,84 | 36,39 % (−15,6) | 0,33 → 0,20 | 35,94 → 20,57 | 0,13 → 0,07 | `EFFET_NEGATIF` (PRECISION) |
| `B3_ATTENTIF` / prioritaire | −2,17 [−2,42 ; −1,92] | 32,48 | 43,88 % (−17,4) | 5,66 → 5,79 | 36,98 → 19,86 | 1,24 → 0,78 | `EFFET_NEGATIF` (PLAFOND) |

Robustesse : `DEPEND_DU_BOT_OU_DE_L_OBJECTIF` (1 536 paires/cellule). L'ordre de grandeur rejoint étroitement `d2-cheffe-seule` sur le jeu actuel (`B4` : `−0,72 / −0,76 / −1,41`, `B3` : `−2,06 / −2,06 / −2,53`).

### 3.4 Comparaison directe aux bouquets Dossier 2 et Dossier 2bis (`avec bonus`)

| Bouquet | `B4_EXPERT` (arbres / Δ fins ant.) | `B3_ATTENTIF` (arbres / Δ fins ant.) | Robustesse (6 cell.) |
| --- | --- | --- | --- |
| **Dossier 2** (`d2-bouquet`) | −0,44 [−0,65 ; −0,23] / −2,7 pts | −1,11 [−1,28 ; −0,94] / −9,5 pts | `DEPEND` |
| **Dossier 2ter** (`d2ter-bouquet`) | **−0,77 [−1,05 ; −0,49] / −4,6 pts** | **−0,93 [−1,16 ; −0,71] / −5,6 pts** | `DEPEND` |
| **Variante 2bis-A** (`d2bis-a-bouquet`) | −2,39 [−2,68 ; −2,10] / −16,3 pts | −3,90 [−4,16 ; −3,63] / −18,6 pts | `ROBUSTE` (`EFFET_NEGATIF`) |
| **Variante 2bis-B** (`d2bis-b-bouquet`) | −3,54 [−3,84 ; −3,23] / −19,0 pts | −6,84 [−7,16 ; −6,51] / −20,4 pts | `ROBUSTE` (`EFFET_NEGATIF`) |

## 4. Tenue d'échelle 3 J / 6 J, 0–1 vs 2 Oniriques & sans appariement (5 tirs)

Toutes les mesures de cette section utilisent l'objectif `avec bonus`.

| Tir (périmètre) | `B4_EXPERT` écart [IC95] (réf. / fins ant. Δ) | `B3_ATTENTIF` écart [IC95] (réf. / fins ant. Δ) | Paires (B4 / B3) | Robustesse |
| --- | --- | --- | --- | --- |
| `d2ter-3j` (3 joueurs) | −1,25 [−1,51 ; −0,99] (21,81 / 48,18 %, −5,2) | −1,47 [−1,71 ; −1,22] (21,61 / 29,82 %, −7,9) | 768 / 768 | `ROBUSTE` (`EFFET_NEGATIF`) |
| `d2ter-6j` (6 joueurs) | **+0,48 [−0,04 ; +1,00]** (44,01 / 39,32 %, +0,5) | −0,66 [−1,04 ; −0,28] (43,96 / 17,97 %, −3,8) | 768 / 768 | `A_CONFIRMER` (`INDETERMINE` / `EFFET_NEGATIF`) |
| `d2ter-sans-humains` (37 tables sans `#21..#25`) | −0,61 [−0,87 ; −0,35] (26,93 / 32,55 %, −3,3) | −0,34 [−0,54 ; −0,15] (27,03 / 1,30 %, +1,3) | 768 / 384 | `ROBUSTE` (`NEGLIGEABLE`) |
| `d2ter-2oniriques-voisins` (64 tables `#24`, zone `1..4`) | **−1,72 [−2,14 ; −1,31]** (34,43 / 49,61 %, −6,4) | **−1,97 [−2,33 ; −1,61]** (33,93 / 38,02 %, −10,7) | 768 / 768 | `ROBUSTE` (`EFFET_NEGATIF`) |
| `d2ter-sans-appariement` (sans conv. d'appariement) | −0,88 [−1,11 ; −0,65] (30,20 / 25,72 %, −4,4) | −0,88 [−1,11 ; −0,66] (32,94 / 25,65 %, −4,0) | 1 536 / 1 536 | `ROBUSTE` (`EFFET_NEGATIF`) |

Trois enseignements nets :
1. **Effet d'échelle inverse de 2bis** : la règle d'Oubli de case entière pénalise sensiblement les petites tables (**3 J** : `−1,25` / `−1,47`, moins de machines regroupées sur une même case), mais **s'améliore fortement à 6 joueurs** (`+0,48` `B4_EXPERT` / `−0,66` `B3_ATTENTIF`), là où 2bis-A plongeait à `−1,84` / `−5,25` et 2bis-B à `−3,96` / `−10,24`.
2. **Contraste net entre 0–1 Onirique et 2 Oniriques** : sur les 37 tables sans Humains (`d2ter-sans-humains`), Dossier 2ter est `NEGLIGEABLE ROBUSTE` (`−0,61` / `−0,34`). Sur les 64 tables où Humains et Entités sont voisins (`#24`, zone réduite à `1..4`), la baisse atteint **`−1,72` (`B4`) et `−1,97` (`B3`)** — cohérent avec le tir `d2ter-vs-fixe5`.
3. **Indépendance à la convention d'appariement** : `d2ter-sans-appariement` donne exactement `−0,88` sur les deux bots (proche de `−0,77` / `−0,93` avec convention).

## 5. Anatomie mécaniste complète du bouquet D2ter (6 tirs)

### 5.1 Devenir des arbres et des machines (`tir/d2ter-causes`, 768 parties par bras)

| Bot | Variante | Score % forêt (debout / repoussés / souches) | Retirés Percée / Coupe rase | Fins ant. % / Tuiles bâties | Machines / partie | Étouffées par Rêve % | Percées ord. % / Coupes rases % | Cœurs tombés % |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `B4_EXPERT` | Jeu actuel | 66,7 % (59,0 / 7,7 / 2,0) | 13,4 / 17,9 | 42,8 % / 4,6 | 20,8 | **11,1 %** | 44,5 % / 12,1 % | 41,6 % |
| `B4_EXPERT` | Dossier 2 *(réf.)* | 66,4 % (59,0 / 7,4 / 2,1) | 13,5 / 18,0 | 40,6 % / 4,5 | 20,8 | 10,7 % | 44,8 % / 12,0 % | 41,5 % |
| `B4_EXPERT` | **Dossier 2ter** | **65,6 % (57,6 / 7,9 / 2,1)** | **14,1 / 18,2** | **40,4 % / 4,6** | **20,9** | **8,1 %** | **46,8 % / 12,2 %** | **42,1 %** |
| `B4_EXPERT` | 2bis-A *(réf.)* | 62,4 % (55,5 / 6,9 / 3,1) | 15,2 / 19,3 | 31,5 % / 3,9 | 21,5 | 6,7 % | 48,3 % / 12,6 % | 44,6 % |
| `B4_EXPERT` | 2bis-B *(réf.)* | 59,7 % (52,6 / 7,1 / 2,7) | 16,8 / 20,8 | 26,0 % / 4,1 | 22,6 | 4,9 % | 50,4 % / 13,0 % | 47,8 % |
| `B3_ATTENTIF` | Jeu actuel | 67,4 % (59,0 / 8,4 / 1,4) | 15,2 / 16,0 | 24,6 % / 6,7 | 23,3 | **12,7 %** | 45,1 % / 10,0 % | 36,0 % |
| `B3_ATTENTIF` | Dossier 2 *(réf.)* | 64,4 % (56,1 / 8,4 / 1,4) | 16,8 / 17,4 | 15,2 % / 6,7 | 24,3 | 10,4 % | 46,7 % / 10,4 % | 39,1 % |
| `B3_ATTENTIF` | **Dossier 2ter** | **64,5 % (55,8 / 8,7 / 1,5)** | **16,6 / 17,3** | **19,8 % / 6,9** | **23,9** | **8,9 %** | **47,6 % / 10,5 %** | **39,0 %** |
| `B3_ATTENTIF` | 2bis-A *(réf.)* | 58,7 % (50,5 / 8,2 / 1,7) | 19,7 / 19,9 | 8,2 % / 5,8 | 24,4 | 1,0 % | 53,6 % / 11,8 % | 45,1 % |
| `B3_ATTENTIF` | 2bis-B *(réf.)* | 53,0 % (46,4 / 6,5 / 2,9) | 22,6 / 21,5 | 4,4 % / 6,1 | 26,3 | 1,1 % | 56,3 % / 11,9 % | 48,2 % |

Écarts établis entre jeu actuel et Dossier 2ter (au plus 10 % de fausses découvertes) :
- **`B4_EXPERT`** : étouffées par un Rêve `−3,0 [−3,7 ; −2,4]`, Percées ordinaires `+2,3 [+1,6 ; +2,9]`, debout `−1,4 [−2,3 ; −0,5]`, score `−1,1 [−2,0 ; −0,3]` pts, piégées `+0,9 [+0,5 ; +1,3]`, retirés par une Percée `+0,8 [+0,4 ; +1,2]`, souches `+0,8 [+0,4 ; +1,2]`, retirés par le Bulldozer `+0,5 [+0,2 ; +0,9]`, Percées hors du cœur `+0,5 [+0,2 ; +0,7]`, hors du cœur sans défense `+0,5 [+0,3 ; +0,8]`, rang 4 `+0,4 [+0,1 ; +0,8]`, Tour 2 `+0,4 [+0,3 ; +0,5]`, rang 3 `+0,3 [+0,1 ; +0,5]`, Abatteuse `+0,2 [+0,1 ; +0,4]`.
- **`B3_ATTENTIF`** : fins anticipées `−4,8 [−7,6 ; −2,0]`, étouffées par un Rêve `−3,9 [−4,5 ; −3,3]`, debout `−3,1 [−3,9 ; −2,4]`, cœurs tombés `+3,1 [+1,9 ; +4,2]`, score `−2,8 [−3,5 ; −2,2]` pts, Percées ordinaires `+2,5 [+1,9 ; +3,1]`, retirés par une Percée `+1,4 [+1,1 ; +1,8]`, souches `+1,4 [+1,1 ; +1,8]`, Coupe rase `+1,3 [+0,9 ; +1,8]`, Bulldozer `+1,2 [+0,9 ; +1,6]`, Coupe rase au cœur `+1,1 [+0,7 ; +1,5]`, rang 5 `+1,1 [+0,7 ; +1,5]`, rang 4 `+0,9 [+0,6 ; +1,2]`, Percées hors du cœur `+0,9 [+0,7 ; +1,1]`.

La part des machines étouffées par un Rêve recule donc d'environ `3` à `4` points par rapport au jeu actuel (de `11,1 %` à `8,1 %` chez `B4_EXPERT` et de `12,7 %` à `8,9 %` chez `B3_ATTENTIF`), **sans du tout s'effondrer** comme sous 2bis (`1,0 %`–`1,1 %` chez `B3_ATTENTIF`).

### 5.2 Apport Shapley des Peuples (`tir/d2ter-apport-b4`, `tir/d2ter-apport-b3`)

**`B4_EXPERT` vs `B1_DEBUTANT` (192 blocs, 6 624 parties — toute forte `65,4 %`, toute neutre `38,5 %`, gain `+13,44 [+12,22 ; +14,65]` arbres) :**

| Peuple | Apport [IC95] (arbres) | Poids (`1 = équit.`) | Écart à la part équitable | Pouvoirs de ses tuiles | Arbres debout (/ 11) | Poids D2 *(réf.)* |
| --- | --- | --- | --- | --- | --- | --- |
| **Humains** | +5,93 [+5,31 ; +6,56] | **1,90** | +2,82 [+2,31 ; +3,32] | +3,50 [+2,37 ; +4,63] | 5,69 | 1,83 |
| **Reptiles** | +4,19 [+3,69 ; +4,68] | **1,38** | +1,15 [+0,75 ; +1,55] | +0,01 [−0,54 ; +0,57] | 7,78 | 1,35 |
| **Entités** | +2,59 [+2,18 ; +2,99] | **0,86** | −0,44 [−0,77 ; −0,11] | +1,39 [+0,39 ; +2,39] | 7,28 | 0,94 |
| **Insectes** | +1,96 [+1,61 ; +2,32] | **0,69** | −0,90 [−1,24 ; −0,56] | −0,69 [−1,93 ; +0,56] | 5,28 | 0,65 |
| **Oiseaux** | +1,69 [+1,28 ; +2,11] | **0,57** | −1,26 [−1,58 ; −0,94] | −0,07 [−0,54 ; +0,40] | 5,07 | 0,59 |
| **Mammifères** | +1,54 [+1,13 ; +1,94] | **0,53** | −1,39 [−1,75 ; −1,03] | −0,12 [−0,54 ; +0,30] | 7,10 | 0,53 |

Complémentarité de binôme : entre voisins **`+0,43 [+0,18 ; +0,68]`** arbre (tables 4 à 6 J : entre voisins `+0,27 [+0,02 ; +0,52]`, entre éloignés `+0,21 [−0,03 ; +0,46]`). Les pouvoirs des tuiles des Entités restent établis et positifs (`+1,39`, contre `+2,62` sous D2 et seulement `+0,59` non établi sous 2bis-B).

**`B3_ATTENTIF` vs `B2_FAMILIAL` (384 blocs, 13 248 parties — toute forte `64,4 %`, toute neutre `38,7 %`, gain `+12,88 [+12,13 ; +13,63]` arbres) :**

| Peuple | Apport [IC95] (arbres) | Poids (`1 = équit.`) | Écart à la part équitable | Pouvoirs de ses tuiles | Arbres debout (/ 11) | Poids D2 *(réf.)* |
| --- | --- | --- | --- | --- | --- | --- |
| **Humains** | +4,21 [+3,79 ; +4,63] | **1,42** | +1,25 [+0,91 ; +1,58] | +2,60 [+2,06 ; +3,15] | 5,77 | 1,15 |
| **Reptiles** | +3,27 [+2,97 ; +3,57] | **1,09** | +0,26 [−0,00 ; +0,53] | +0,47 [+0,03 ; +0,90] | 7,55 | 1,15 |
| **Insectes** | +2,89 [+2,60 ; +3,19] | **1,05** | +0,14 [−0,10 ; +0,38] | +1,30 [+0,64 ; +1,96] | 5,44 | 1,09 |
| **Entités** | +2,49 [+2,22 ; +2,76] | **0,89** | −0,31 [−0,56 ; −0,06] | +0,45 [+0,18 ; +0,73] | 6,32 | 1,02 |
| **Oiseaux** | +2,27 [+2,00 ; +2,55] | **0,80** | −0,57 [−0,80 ; −0,35] | +0,72 [+0,29 ; +1,14] | 5,14 | 0,83 |
| **Mammifères** | +2,04 [+1,74 ; +2,35] | **0,73** | −0,76 [−1,02 ; −0,49] | +0,95 [+0,50 ; +1,40] | 6,59 | 0,75 |

Interactions de binôme compensatoires : entre voisins `−0,91 [−1,07 ; −0,76]` (tables 4 à 6 J : entre voisins `−0,85 [−1,00 ; −0,69]`, entre éloignés `−0,81 [−0,96 ; −0,66]`). Chez `B3/B2`, les **Humains** conservent pleinement leur rang de premier contributeur (`1,42`, `+4,21` arbres, alors qu'ils tombaient à `0,89` sous 2bis-A et `0,59` sous 2bis-B).

### 5.3 Présence des Peuples, taille de table et part de chance (`tir/d2ter-chance`, 5 120 parties)

160 tables (3 à 6 joueurs ; `NORMAL` / `DIFFICILE`) × 4 pioches × 4 lancers de dés × 1 réplique.

| Bot | Moyenne % (arbres) | Fins ant. % | Chance ± pts (3J / 4J / 5J / 6J en arbres) | Origine (pioche / dés / rencontre) | 3J / 4J / 5J / 6J (% forêt) | NORMAL / DIFFICILE | Dispersion entre tables |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `B3_ATTENTIF` | 64,3 % (32,06) | 21,3 % | ±12,1 [11,5 ; 12,6] (±4,8 / ±5,6 / ±6,3 / ±6,0) | 36 % / 12 % / 52 % | 60,8 / 64,4 / 65,6 / 66,3 | 68,9 % / 59,7 % | ±5,1 [4,1 ; 6,3] pts |
| `B4_EXPERT` | 64,5 % (32,17) | 41,7 % | ±12,8 [12,4 ; 13,3] (±4,9 / ±5,7 / ±6,7 / ±7,3) | 25 % / 7 % / 68 % | 61,5 / 64,0 / 66,2 / 66,3 | 70,7 % / 58,4 % | ±5,4 [4,5 ; 6,5] pts |

Si toute partie allait au Tour 7, la chance vaudrait `±10,5 [10,1 ; 10,9]` points (`B3`) et `±10,2 [9,8 ; 10,5]` points (`B4`). **Écart entre niveaux `B3_ATTENTIF → B4_EXPERT`** : `+0,2` point de forêt `[−0,8 ; +1,1]` (`+0,1` arbre), soit `0,02×` la chance d'une partie (`B4` fait mieux dans `50 % [47 ; 52]` des parties séparées, `50,5 %` sur même tirage ; `100 % [100 ; 100]` de la variance liée à la chance).

**Effet de présence d'un Peuple** (tables où il siège moins les autres, à taille et difficulté égales, en points de forêt) :

| Peuple | `B4_EXPERT` [IC95] | `B3_ATTENTIF` [IC95] | D2 *(réf. `B4` / `B3`)* | 2bis-B *(réf. `B4` / `B3`)* |
| --- | --- | --- | --- | --- |
| **Mammifères** | −6,4 [−9,2 ; −3,5] | −3,6 [−6,4 ; −1,0] | −5,3 / −3,0 | −4,6 / +0,6 |
| **Reptiles** | +5,3 [+2,8 ; +8,2] | +8,1 [+5,3 ; +11,4] | +4,0 / +7,2 | +6,7 / +9,6 |
| **Oiseaux** | −3,1 [−6,3 ; +0,0] | −1,1 [−4,0 ; +2,0] | −4,9 / −3,2 | −3,8 / +1,6 |
| **Humains** | **+6,7 [+3,8 ; +9,1]** | **+2,6 [−0,2 ; +5,5]** | +7,7 / +3,4 | +3,1 / −10,2 |
| **Entités** | +3,5 [+0,5 ; +6,9] | −0,6 [−3,8 ; +3,2] | +4,4 / +0,3 | +2,3 / +0,4 |
| **Insectes** | −6,1 [−9,2 ; −3,5] | −5,4 [−8,5 ; −2,6] | −6,0 / −4,9 | −4,0 / −2,2 |

L'effet de présence des **Humains** reste positif sur les deux profils (`+6,7` `B4`, `+2,6` `B3`), là où 2bis le faisait basculer à `−4,5` puis `−10,2` chez `B3_ATTENTIF`.

### 5.4 Usages des pions & pertes à la privation (`tir/d2ter-usages-b4`, `tir/d2ter-usages-b3`)

**Part des poses en 1re vague / 2e vague / Accalmie :**

| Bot | Base (arbres / bâties / fins ant.) | V1 (poses/partie) : propre rayon / Rêve actif / sanctuaire / Gardien actif (Duel / Tambour) | V2 (poses/partie) : autre rayon / Rêve à constr. / Gardien à constr. / Nid à constr. / Rêve actif / propre rayon / Gardien actif / sanctuaire (Duel / Tambour) | Accalmie (choix/partie) : Infiltrer / Piège / Enraciner / Passer |
| --- | --- | --- | --- | --- |
| `B4_EXPERT` (192 blocs, 3 648 p.) | 32,61 / 4,6 / 45,3 % | (26,0) 61 / 37 / 2 / 1 % (2 / 5 %) | (16,5) 30 / 17 / 16 / 15 / 11 / 8 / 2 / 1 % (2 / 9 %) | (11,2) 64 / 16 / 15 / 5 % |
| `B3_ATTENTIF` (384 blocs, 7 296 p.) | 32,09 / 6,8 / 20,8 % | (29,4) 26 / 49 / 0 / 25 % (0 / 11 %) | (21,0) 15 / 12 / 29 / 19 / 12 / 4 / 8 / 0 % (1 / 13 %) | (12,6) 46 / 14 / 12 / 28 % |

**Perte en arbres [IC95] lorsque toute la table est privée de l'usage (positif = l'usage sert) :**

| Usage retiré | `B4_EXPERT` D2ter | `B3_ATTENTIF` D2ter | `B4` D2 *(réf.)* | `B3` 2bis-B *(réf.)* |
| --- | --- | --- | --- | --- |
| aucun chantier | 9,35 [8,38 ; 10,32] | 10,66 [9,98 ; 11,33] | 9,45 [8,50 ; 10,41] | 4,77 [4,13 ; 5,40] |
| on ne construit que des Nids | 7,43 [6,48 ; 8,37] | 6,51 [5,89 ; 7,14] | — | — |
| **personne sur un Rêve actif** | **6,47 [5,50 ; 7,43]** | **3,93 [3,40 ; 4,45]** | 6,38 [5,41 ; 7,35] | −1,89 [−2,43 ; −1,36] |
| on ne construit que des Gardiens | 6,46 [5,47 ; 7,45] | 5,06 [4,41 ; 5,71] | — | — |
| 1re pose en forêt seulement | 5,86 [4,96 ; 6,76] | 3,67 [3,12 ; 4,22] | 6,17 [5,25 ; 7,09] | −1,04 [−1,60 ; −0,48] |
| **aucun Rêve construit** | **5,52 [4,54 ; 6,50]** | **3,74 [3,21 ; 4,27]** | 5,65 [4,73 ; 6,56] | −2,15 [−2,68 ; −1,62] |
| aucune Infiltration | 2,83 [1,71 ; 3,95] | 1,98 [1,38 ; 2,59] | 2,73 [1,63 ; 3,83] | 4,15 [3,58 ; 4,71] |
| **sans le Tambour (tables avec H)** | **3,28 [2,32 ; 4,25]** (toutes : 2,46 [1,71 ; 3,21]) | **5,04 [4,40 ; 5,67]** (toutes : 3,78 [3,26 ; 4,30]) | 3,12 [2,12 ; 4,13] | −1,79 [−2,46 ; −1,12] |
| aucun Piège tendu (tables avec R) | 2,83 [1,98 ; 3,68] (toutes : 2,14 [1,47 ; 2,80]) | 1,38 [0,90 ; 1,87] (toutes : 1,04 [0,67 ; 1,40]) | — | — |
| 2e pose jamais dans la forêt d'un autre | 1,95 [1,24 ; 2,65] | 0,50 [0,21 ; 0,79] | — | — |
| on ne construit que des Rêves | 1,25 [0,34 ; 2,16] | 0,27 [−0,42 ; 0,97] *(non établi)* | — | — |
| sans le Duel (tables avec M) | 1,31 [0,71 ; 1,90] (toutes : 0,98 [0,53 ; 1,43]) | 0,51 [0,28 ; 0,74] (toutes : 0,39 [0,21 ; 0,56]) | — | — |
| aucun Gardien construit | 0,78 [0,01 ; 1,56] | −0,34 [−0,86 ; 0,17] *(non établi)* | — | — |
| personne sur un sanctuaire | 0,39 [0,17 ; 0,60] | −0,00 [−0,04 ; 0,03] *(non établi)* | — | — |
| 2e pose jamais sur son propre rayon | 0,29 [−0,19 ; 0,78] *(non établi)* | 0,24 [0,09 ; 0,40] | — | — |
| personne sur un Gardien actif | 0,12 [−0,15 ; 0,40] *(non établi)* | 2,03 [1,59 ; 2,47] | 0,06 [−0,14 ; 0,26] | 3,38 [2,90 ; 3,87] |
| aucun Nid construit | 0,06 [−0,85 ; 0,98] *(non établi)* | 0,86 [0,35 ; 1,36] | — | — |
| aucun Enracinement choisi (hors T7 auto.) | −0,37 [−0,76 ; 0,02] *(non établi)* | 0,22 [−0,03 ; 0,47] *(non établi)* | — | — |

## 6. Limites méthodologiques & lecture de l'écart `B3_ATTENTIF` vs `B4_EXPERT`

1. **Zéro inversion pathologique sur `B3_ATTENTIF` sous Dossier 2ter.** Sous 2bis, le recalage historique `ATTENTIVE_TILE_CALIBRATION = +100.0` conduisait `B3_ATTENTIF` à sur-investir la Piste avec un effondrement des machines étouffées (`1,0 %`–`1,1 %`) et des pertes à la privation **négatives** (priver `B3` de Rêves ou du Tambour améliorait son score). Sous **Dossier 2ter**, les pertes à la privation de `B3_ATTENTIF` sont **toutes fortement positives et alignées sur `B4_EXPERT`** : Rêve actif `+3,93` (`B4` : `+6,47`), aucun Rêve construit `+3,74` (`B4` : `+5,52`), sans le Tambour sur tables avec Humains `+5,04` (`B4` : `+3,28`). De même, sur `d2ter-chance`, l'écart entre `B3_ATTENTIF` et `B4_EXPERT` est quasi nul (`+0,2` point de forêt `[−0,8 ; +1,1]`, `0,02×` la chance).
2. **Origine mécanique réelle de l'écart au jeu actuel.** La baisse mesurée sur `d2ter-bouquet` (`−0,52` à `−0,89` `B4`, `−0,92` à `−1,00` `B3`) reflète donc un compromis mécanique authentique, et non un artefact de bot :
   - suppression de l'Oubli en case `6` (et en case `5` dès que 2 Peuples Oniriques siègent), faisant baisser les machines étouffées par un Rêve de `3,0` pts (`B4`) et `3,9` pts (`B3`) ;
   - concentration de la pénalité sur les tables à 2 Oniriques (`d2ter-2oniriques-voisins` : `−1,72` / `−1,97`), confirmée par le gain uniforme du témoin `1..5` partout (`d2ter-vs-fixe5` : `+0,24..+0,50` `B4` et `+0,59..+0,71` `B3`) ;
   - compensation partielle — et même renversement à 6 joueurs (`+0,48` `B4`) — grâce à l'Oubli collectif de toute la case sur les tables populeuses où plusieurs machines convergent sur la même colonne.
3. **Autres limites communes.** Les mesures portent sur des joueurs simulés (mêmes barèmes `bots/valuation.py`), sans communication orale ni planification humaine multi-tours. Les Humains restent le premier Peuple en poids Shapley (`1,90` sur `B4/B1`, `1,42` sur `B3/B2`), proche du niveau déjà observé sous Dossier 2 (`1,83` et `1,15`). Les tirs `d2ter-vs-fixe4` (96 paires/cellule) et `d2ter-vs-fixe5` (384–1 536 paires/cellule) ont tous atteint la précision cible (`0,25` arbre).

## 7. Traçabilité des 16 tirs (PyPy 3.11.17, 4 cœurs)

Code source de la campagne : branche `essai-reves-d2ter`, Commit 1 moteur `05e5f4cf355f92bf838292a822b052091ff0c5db`, Commit 2 bots `2cb9e01fa40377e1e157b80b0b8f57892b07bafe`. Tous les tirs ont retourné le code `0`. Total : **120 800 parties**, **5 690,9 s**.

| Branche tir | Commit tir | Parties | Durée (s) | Code | Question |
| --- | --- | ---: | ---: | ---: | --- |
| `tir/d2ter-bouquet` | `acc6c87` | 18 432 | 871,6 | 0 | Dossier 2ter (Oubli de case 1-5/1-4 + Tambour d'appel, Cheffe actuelle) contre jeu actuel |
| `tir/d2ter-oubli-seul` | `3b93123` | 18 432 | 1 099,9 | 0 | Brique Oubli de case entière (1-5 / 1-4) seule contre jeu actuel |
| `tir/d2ter-vs-fixe4` | `1938472` | 1 152 | 85,1 | 0 | Témoin borne fixe 1..4 partout moins Dossier 2ter modulé (1..5 / 1..4) |
| `tir/d2ter-vs-fixe5` | `577f462` | 7 680 | 473,0 | 0 | Témoin borne fixe 1..5 partout moins Dossier 2ter modulé (1..5 / 1..4) |
| `tir/d2ter-plus-cheffe` | `5082395` | 18 432 | 958,2 | 0 | Effet propre de La Cheffe sur chantier entamé par-dessus Dossier 2ter (64 tables `#23`) |
| `tir/d2ter-3j` | `c7c7c99` | 3 072 | 105,0 | 0 | Dossier 2ter contre jeu actuel à 3 joueurs |
| `tir/d2ter-6j` | `fef7475` | 3 072 | 192,4 | 0 | Dossier 2ter contre jeu actuel à 6 joueurs |
| `tir/d2ter-sans-humains` | `cf938d0` | 2 304 | 133,4 | 0 | Dossier 2ter sur les tables sans les Humains (Entités seules ou 0 Onirique) |
| `tir/d2ter-2oniriques-voisins` | `51a9d72` | 3 072 | 244,5 | 0 | Dossier 2ter sur les 64 tables où Humains et Entités sont voisins (zone 1..4) |
| `tir/d2ter-sans-appariement` | `543e80b` | 6 144 | 171,0 | 0 | Dossier 2ter sans convention d'appariement |
| `tir/d2ter-causes` | `f344178` | 3 072 | 202,3 | 0 | Causes et devenir des machines sous Dossier 2ter |
| `tir/d2ter-apport-b4` | `7242352` | 6 624 | 407,8 | 0 | Apport des Peuples (`B4/B1`) sous Dossier 2ter |
| `tir/d2ter-apport-b3` | `1cc973e` | 13 248 | 142,2 | 0 | Apport des Peuples (`B3/B2`) sous Dossier 2ter |
| `tir/d2ter-chance` | `3530e44` | 5 120 | 279,5 | 0 | Présence des Peuples et taille de table sous Dossier 2ter |
| `tir/d2ter-usages-b4` | `0c01987` | 3 648 | 269,2 | 0 | Usages des pions (`B4`) sous Dossier 2ter |
| `tir/d2ter-usages-b3` | `9be83e1` | 7 296 | 55,8 | 0 | Usages des pions (`B3`) sous Dossier 2ter |
