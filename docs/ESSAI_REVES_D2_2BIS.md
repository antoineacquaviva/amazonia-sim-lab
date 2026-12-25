# Essai de règles : Dossier 2 (« Le Tambour d'appel ») vs Dossier 2bis (« L'Oubli en chaîne 1 à N », variantes 2bis-A et 2bis-B)

**Branche dédiée `essai-reves-d2-2bis` — aucune valeur par défaut de `main` n'a été modifiée.** Les six options restent éteintes (`False`) en attente de la décision de l'auteur. « Jeu actuel » désigne ci-dessous le Cœur `v1.0-rc5` avec « La Clairière aux Racines » active par défaut (commit de départ `22f411f`).

## En bref

- **Deux commits strictement séparés** (exigence E3 du guide méthodologique) :
  - Commit 1 (`7f04206`) : moteur seul, 6 options booléennes éteintes par défaut, exposition dans `campaigns/` et `docs/REGLES_RC5_MOTEUR.md`, tests unitaires moteur. Zéro diff dans `bots/`, `docs/sources_v9/` et `tests/temoins_rc5.json`.
  - Commit 2 (`1ccea18`) : adaptation générique des deux familles de bots (`bots/agents.py`, `bots/search.py`, `bots/beliefs.py`) et helper agnostique dans `engine/regles.py`, **zéro identifiant `#\d\d` dans `bots/`**, invariance chirale et rotationnelle stricte (`0.000`). Options éteintes : **649/649 parties témoins** identiques et `labo.py bouge --depuis 7f04206` : *« Rien n'a bougé : 41 mesures comparées, toutes identiques. »*
- **Volume mesuré :** **37 tirs distants** sur GitHub Actions (`PyPy 3.11.17`, 4 cœurs), **294 240 parties**, **12 373 s** de calcul cumulé (~3 h 26 min), exécutés en deux vagues sans aucun échec (code 0 partout).
- **Classement global contre le jeu actuel** (toutes métriques confondues) : **Jeu actuel ≥ Dossier 2 > Variante 2bis-A > Variante 2bis-B.**
- **Dossier 2 complet (`d2-bouquet`) :**
  - `B4_EXPERT` : `−0,44` à `−0,65` arbre (`NEGLIGEABLE` sous le seuil de 1 arbre sur les 3 objectifs), fins anticipées `−2,7` à `−3,4` points.
  - `B3_ATTENTIF` : `−1,05` à `−1,17` arbre (`EFFET_NEGATIF`), fins anticipées `−7,8` à `−9,5` points.
  - L'isolation des briques montre que `gardiens_vague1` (`−0,20` à `+0,04`) et `tambour_appel` (`−0,25` à `+0,02`) sont `NEGLIGEABLE` partout ; **c'est `cheffe_chantier_entame` qui porte l'essentiel de la baisse** (`−0,72` à `−1,41` sur `B4`, `−2,06` à `−2,53` sur `B3` sur les 64 tables avec `#23`).
- **Variante 2bis-A (`d2bis-a-bouquet`) :** `EFFET_NEGATIF ROBUSTE` sur les 6 cellules (`−1,50` à `−2,56` arbres sur `B4_EXPERT` ; `−3,90` à `−4,55` sur `B3_ATTENTIF`), fins anticipées en baisse de `8,8` à `22,2` points.
- **Variante 2bis-B (`d2bis-b-bouquet`) :** `EFFET_NEGATIF ROBUSTE` encore plus prononcé (`−2,29` à `−4,50` arbres sur `B4_EXPERT` ; `−6,80` à `−7,06` sur `B3_ATTENTIF`), fins anticipées en baisse de `9,8` à `24,4` points.
- **Duel direct `2bis-B − 2bis-A` (`d2bis-b-contre-a` et `d2bis-duel-3j..6j`) :** l'empilement au seuil fait perdre `−0,79` à `−1,94` arbre à `B4_EXPERT` (`−2,25` à `−3,08` à `B3_ATTENTIF`), et **l'écart se creuse continûment quand la table grandit de 3 à 6 joueurs** (`B4_EXPERT` : `−0,31` → `−0,96` → `−1,40` → `−2,12` ; `B3_ATTENTIF` : `−1,04` → `−1,96` → `−3,31` → `−5,00`).
- **Réserve méthodologique majeure (écart `B3` vs `B4` sous 2bis) :** le profil `B3_ATTENTIF` applique un recalage fixe (`ATTENTIVE_TILE_CALIBRATION = +100.0`) à toute pose `TUILE`/`PISTE` de score brut positif, ce qui l'amène à consacrer `51 %` de sa 1re vague à la Piste sous 2bis malgré un faible rendement d'Oubli (`1,0 %` à `1,1 %` des machines étouffées par un Rêve contre `12,7 %` en référence). `B4_EXPERT` (sans biais `+100`) maintient une valeur positive nette des Rêves et du Tambour, tout en enregistrant un recul net face au jeu actuel (section 7).

## 1. Ce qui est essayé

Six options booléennes ajoutées dans `GameConfig` (`engine/state.py`, toutes `False` par défaut, avec validation des dépendances dans `__post_init__`). Le détail moteur figure dans [`REGLES_RC5_MOTEUR.md`](REGLES_RC5_MOTEUR.md), section 5 ter.

| Option | Rôle |
| --- | --- |
| `gardiens_vague1` | En 1re vague, tout Gardien volontaire `ACTIF` ayant au moins 1 place libre est ouvert à tous les sièges (hors de ses deux frontières) |
| `tambour_appel` | Dossier 2 : loi « Tout Défenseur prime sur le Tambour » (relève immédiate en Vague 2 / `#11`, Oubli seulement à 2 vrais Défenseurs, `#21` ne compte que `occupants`, `#22` exige `>= 1` Défenseur) |
| `cheffe_chantier_entame` | `#23` Le Rêve de la Cheffe ne cible que les tuiles `A_CONSTRUIRE` portant déjà au moins 1 Défenseur |
| `cheffe_chantier_allie` | Témoin Dossier 2 (exige `cheffe_chantier_entame`) : restreint `#23` aux chantiers portant au moins 1 Défenseur d'un siège différent des Humains |
| `oubli_chaine` | Dossier 2bis (exclusif avec `tambour_appel`) : poses sur la Piste des Tactiques `1..6`, Oubli en chaîne `1..col` (toutes machines sur `col`), Reflux de fin d'Assaut avant le Bilan |
| `oubli_empilement` | Variante 2bis-B (exige `oubli_chaine`) : empilement libre sur la Piste, Oubli tout-ou-rien ssi `len(piste[col]) >= len(targets)` |

Les trois bouquets comparés :
- **Dossier 2 (`d2`)** : `gardiens_vague1=true`, `tambour_appel=true`, `cheffe_chantier_entame=true`
- **Variante 2bis-A (`d2bis-a`)** : `gardiens_vague1=true`, `oubli_chaine=true`, `cheffe_chantier_entame=true`
- **Variante 2bis-B (`d2bis-b`)** : `gardiens_vague1=true`, `oubli_chaine=true`, `oubli_empilement=true`, `cheffe_chantier_entame=true`

## 2. Protocole de mesure & garde-fous

- **Paires appariées (CRN)** : même table, mêmes tirages, mêmes graines de bot ; l'écart est toujours `variante − référence` en arbres au score officiel (seuil d'intérêt : `1,0` arbre), avec intervalle de confiance à 95 % (`IC95`).
- **Deux familles de bots × trois objectifs (`--robuste`)** : `B4_EXPERT` (recherche en faisceau / mondes de croyance) et `B3_ATTENTIF` (heuristique analytique), chacun évalué avec fin anticipée sans bonus, avec bonus (réglage courant) et prioritaire.
- **Témoins sans convention d'appariement** : `B4_SANS_APPARIEMENT` et `B3_SANS_APPARIEMENT` pour vérifier que la hiérarchie ne tient pas à la convention d'appariement des ouvertures en Vague 2.
- **Tenue d'échelle** : mesures séparées à 3, 4, 5 et 6 joueurs sur le duel `2bis-B − 2bis-A`, et à 3 et 6 joueurs contre le jeu actuel.
- **Anatomie mécaniste** (vague 2) : `causes` (768 parties par bras), `apport` Shapley (`B4/B1` 192 blocs et `B3/B2` 384 blocs), `chance` (160 tables × 4 pioches × 4 dés × 1 réplique) et `usages` (`B4` 192 blocs et `B3` 384 blocs).
- **Contrôle de non-régression (options éteintes)** : `649/649` témoins (`591` moteur + `58` bots) identiques sans `--update` ; `labo.py bouge --depuis 7f04206` : `41/41` mesures identiques ; portes `verify_lot.py` (`1/7`, `2/7`, `3/7`, `7/7`), `ruff`, `pyright` et `git diff -- docs/sources_v9/` vide.

## 3. Match principal des 3 bouquets & duel direct 2bis-B contre 2bis-A

Chaque tableau correspond à 6 cellules × 1 536 paires (18 432 parties par tir). Les colonnes `Éveil`, `Sommeil` et `Double` indiquent `référence → variante` (% des parties).

### 3.1 Dossier 2 complet contre jeu actuel (`tir/d2-bouquet`)

| Bot / objectif | Écart [IC95] (arbres) | Réf. | Fins ant. (Δ pts) | Éveil % | Sommeil % | Double % | Verdict |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `B4_EXPERT` / sans bonus | −0,51 [−0,69 ; −0,34] | 31,28 | 21,29 % (−2,7) | 0,13 → 0,07 | 21,16 → 18,49 | 0,00 → 0,00 | `NEGLIGEABLE` |
| `B4_EXPERT` / avec bonus | −0,44 [−0,65 ; −0,23] | 33,05 | 46,09 % (−2,7) | 9,96 → 7,62 | 35,42 → 35,42 | 0,72 → 0,33 | `NEGLIGEABLE` |
| `B4_EXPERT` / prioritaire | −0,65 [−0,87 ; −0,43] | 34,17 | 52,93 % (−3,4) | 9,83 → 6,58 | 41,73 → 42,51 | 1,37 → 0,46 | `NEGLIGEABLE` |
| `B3_ATTENTIF` / sans bonus | −1,17 [−1,33 ; −1,00] | 33,45 | 30,08 % (−9,4) | 0,00 → 0,00 | 30,08 → 20,70 | 0,00 → 0,00 | `EFFET_NEGATIF` |
| `B3_ATTENTIF` / avec bonus | −1,11 [−1,28 ; −0,94] | 33,04 | 26,43 % (−9,5) | 0,46 → 0,39 | 25,78 → 16,47 | 0,20 → 0,07 | `EFFET_NEGATIF` |
| `B3_ATTENTIF` / prioritaire | −1,05 [−1,24 ; −0,87] | 32,47 | 35,29 % (−7,8) | 8,53 → 8,33 | 26,43 → 18,95 | 0,33 → 0,26 | `EFFET_NEGATIF` |

Robustesse : `DEPEND_DU_BOT_OU_DE_L_OBJECTIF`.

### 3.2 Variante 2bis-A contre jeu actuel (`tir/d2bis-a-bouquet`)

| Bot / objectif | Écart [IC95] (arbres) | Réf. | Fins ant. (Δ pts) | Éveil % | Sommeil % | Double % | Verdict |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `B4_EXPERT` / sans bonus | −1,50 [−1,74 ; −1,25] | 31,28 | 21,29 % (−8,8) | 0,13 → 0,00 | 21,16 → 12,50 | 0,00 → 0,00 | `EFFET_NEGATIF` |
| `B4_EXPERT` / avec bonus | −2,39 [−2,68 ; −2,10] | 33,05 | 46,09 % (−16,3) | 9,96 → 5,53 | 35,42 → 23,96 | 0,72 → 0,26 | `EFFET_NEGATIF` |
| `B4_EXPERT` / prioritaire | −2,56 [−2,88 ; −2,24] | 34,17 | 52,93 % (−15,2) | 9,83 → 4,88 | 41,73 → 32,42 | 1,37 → 0,46 | `EFFET_NEGATIF` |
| `B3_ATTENTIF` / sans bonus | −3,98 [−4,24 ; −3,71] | 33,45 | 30,08 % (−22,2) | 0,00 → 0,00 | 30,08 → 7,88 | 0,00 → 0,00 | `EFFET_NEGATIF` |
| `B3_ATTENTIF` / avec bonus | −3,90 [−4,16 ; −3,63] | 33,04 | 26,43 % (−18,6) | 0,46 → 0,65 | 25,78 → 7,10 | 0,20 → 0,07 | `EFFET_NEGATIF` |
| `B3_ATTENTIF` / prioritaire | −4,55 [−4,84 ; −4,26] | 32,47 | 35,29 % (−19,1) | 8,53 → 9,18 | 26,43 → 6,97 | 0,33 → 0,07 | `EFFET_NEGATIF` |

Robustesse : `ROBUSTE`.

### 3.3 Variante 2bis-B contre jeu actuel (`tir/d2bis-b-bouquet`)

| Bot / objectif | Écart [IC95] (arbres) | Réf. | Fins ant. (Δ pts) | Éveil % | Sommeil % | Double % | Verdict |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `B4_EXPERT` / sans bonus | −2,29 [−2,54 ; −2,04] | 31,28 | 21,29 % (−9,8) | 0,13 → 0,00 | 21,16 → 11,46 | 0,00 → 0,00 | `EFFET_NEGATIF` |
| `B4_EXPERT` / avec bonus | −3,54 [−3,84 ; −3,23] | 33,05 | 46,09 % (−19,0) | 9,96 → 5,34 | 35,42 → 21,61 | 0,72 → 0,13 | `EFFET_NEGATIF` |
| `B4_EXPERT` / prioritaire | −4,50 [−4,83 ; −4,18] | 34,17 | 52,93 % (−20,8) | 9,83 → 4,75 | 41,73 → 26,95 | 1,37 → 0,39 | `EFFET_NEGATIF` |
| `B3_ATTENTIF` / sans bonus | −7,06 [−7,39 ; −6,72] | 33,45 | 30,08 % (−24,4) | 0,00 → 0,00 | 30,08 → 5,66 | 0,00 → 0,00 | `EFFET_NEGATIF` |
| `B3_ATTENTIF` / avec bonus | −6,84 [−7,16 ; −6,51] | 33,04 | 26,43 % (−20,4) | 0,46 → 0,33 | 25,78 → 5,66 | 0,20 → 0,00 | `EFFET_NEGATIF` |
| `B3_ATTENTIF` / prioritaire | −6,80 [−7,14 ; −6,46] | 32,47 | 35,29 % (−24,3) | 8,53 → 5,40 | 26,43 → 5,60 | 0,33 → 0,00 | `EFFET_NEGATIF` |

Robustesse : `ROBUSTE`.

### 3.4 Duel direct : Variante 2bis-B moins Variante 2bis-A (`tir/d2bis-b-contre-a`)

| Bot / objectif | Écart [IC95] (arbres) | Réf. 2bis-A | Fins ant. (Δ pts) | Éveil % | Sommeil % | Double % | Verdict |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `B4_EXPERT` / sans bonus | −0,79 [−0,96 ; −0,63] | 29,78 | 12,50 % (−1,0) | 0,00 → 0,00 | 12,50 → 11,46 | 0,00 → 0,00 | `NEGLIGEABLE` |
| `B4_EXPERT` / avec bonus | −1,15 [−1,39 ; −0,91] | 30,67 | 29,75 % (−2,7) | 5,53 → 5,34 | 23,96 → 21,61 | 0,26 → 0,13 | `EFFET_NEGATIF` |
| `B4_EXPERT` / prioritaire | −1,94 [−2,21 ; −1,67] | 31,62 | 37,76 % (−5,7) | 4,88 → 4,75 | 32,42 → 26,95 | 0,46 → 0,39 | `EFFET_NEGATIF` |
| `B3_ATTENTIF` / sans bonus | −3,08 [−3,31 ; −2,85] | 29,48 | 7,88 % (−2,2) | 0,00 → 0,00 | 7,88 → 5,66 | 0,00 → 0,00 | `EFFET_NEGATIF` |
| `B3_ATTENTIF` / avec bonus | −2,94 [−3,17 ; −2,71] | 29,15 | 7,81 % (−1,8) | 0,65 → 0,33 | 7,10 → 5,66 | 0,07 → 0,00 | `EFFET_NEGATIF` |
| `B3_ATTENTIF` / prioritaire | −2,25 [−2,48 ; −2,01] | 27,92 | 16,21 % (−5,2) | 9,18 → 5,40 | 6,97 → 5,60 | 0,07 → 0,00 | `EFFET_NEGATIF` |

Robustesse : `DEPEND_DU_BOT_OU_DE_L_OBJECTIF` (seule la cellule `B4_EXPERT` sans bonus reste juste sous le seuil de 1 arbre à `−0,79`).

## 4. Isolation des briques, témoin La Cheffe alliée & sans convention d'appariement

### 4.1 Briques isolées du Dossier 2 et témoin `#23`

| Tir | Bot / objectif | Écart [IC95] (arbres) | Paires | Fins ant. (Δ pts) | Verdict |
| --- | --- | --- | --- | --- | --- |
| `d2-gardiens-v1` (197 tables) | `B4_EXPERT` (3 obj.) | −0,07 [−0,16 ; +0,03] / −0,06 [−0,15 ; +0,03] / +0,04 [−0,04 ; +0,12] | 1536 / 1536 / 768 | −1,2 / −0,7 / +0,8 | `NEGLIGEABLE` (ROBUSTE) |
| `d2-gardiens-v1` (197 tables) | `B3_ATTENTIF` (3 obj.) | −0,20 [−0,32 ; −0,08] / −0,13 [−0,26 ; −0,00] / −0,06 [−0,19 ; +0,08] | 1536 / 1536 / 1536 | −2,3 / −2,6 / −1,9 | `NEGLIGEABLE` (ROBUSTE) |
| `d2-tambour-seul` (197 tables) | `B4_EXPERT` (3 obj.) | −0,24 [−0,38 ; −0,09] / +0,02 [−0,17 ; +0,20] / −0,20 [−0,40 ; −0,01] | 1536 / 1536 / 1536 | −1,0 / +0,3 / −0,6 | `NEGLIGEABLE` (ROBUSTE) |
| `d2-tambour-seul` (197 tables) | `B3_ATTENTIF` (3 obj.) | −0,25 [−0,35 ; −0,16] / −0,18 [−0,28 ; −0,08] / −0,24 [−0,33 ; −0,15] | 768 / 384 / 768 | −1,8 / −0,8 / −0,1 | `NEGLIGEABLE` (ROBUSTE) |
| `d2-cheffe-seule` (64 tables `#23`) | `B4_EXPERT` (3 obj.) | −0,72 [−0,90 ; −0,53] / −0,76 [−0,99 ; −0,53] / −1,41 [−1,66 ; −1,16] | 1536 × 3 | −4,7 / −5,0 / −8,2 | `NEGLIGEABLE` / `NEGLIGEABLE` / `EFFET_NEGATIF` |
| `d2-cheffe-seule` (64 tables `#23`) | `B3_ATTENTIF` (3 obj.) | −2,06 [−2,26 ; −1,85] / −2,06 [−2,27 ; −1,85] / −2,53 [−2,76 ; −2,31] | 1536 × 3 | −18,4 / −17,4 / −19,4 | `EFFET_NEGATIF` × 3 |
| `d2-cheffe-allie` (vs `cheffe_chantier_entame`, 64 tables `#23`) | `B4_EXPERT` (3 obj.) | +0,03 [−0,11 ; +0,17] / −0,09 [−0,28 ; +0,09] / +0,14 [−0,05 ; +0,33] | 1536 × 3 | +0,3 / −1,1 / −0,2 | `NEGLIGEABLE` (ROBUSTE) |
| `d2-cheffe-allie` (vs `cheffe_chantier_entame`, 64 tables `#23`) | `B3_ATTENTIF` (3 obj.) | +0,42 [+0,28 ; +0,55] / +0,50 [+0,36 ; +0,64] / +0,49 [+0,34 ; +0,64] | 1536 × 3 | +3,3 / +3,3 / +4,0 | `NEGLIGEABLE` (ROBUSTE) |

Constat net : **`gardiens_vague1` et `tambour_appel` seuls sont quasi neutres.** Le coût du Dossier 2 provient essentiellement de la restriction de `#23` Le Rêve de la Cheffe aux chantiers déjà entamés (sur les 64 tables où elle siège, le Sommeil recule de `17,4` à `19,4` points chez `B3_ATTENTIF` et de `4,7` à `8,2` points de fins anticipées chez `B4_EXPERT`). Exiger un pion allié (témoin `cheffe_chantier_allie`) n'aggrave pas la perte : il est neutre sur `B4_EXPERT` et légèrement favorable (`+0,42` à `+0,50` arbre, `+3,3` à `+4,0` points de fins anticipées) sur `B3_ATTENTIF`, ce qui suggère que sur ce profil la restriction « allié » réoriente les poses vers des ouvertures plus cohérentes.

### 4.2 Sensibilité sans convention d'appariement (`avec bonus`, 1 536 paires/cellule)

| Bouquet | `B4_SANS_APPARIEMENT` (réf. 30,20) | `B3_SANS_APPARIEMENT` (réf. 32,94) | Fins ant. B4 / B3 (Δ pts) | Robustesse |
| --- | --- | --- | --- | --- |
| Dossier 2 (`d2-sans-appariement`) | −0,42 [−0,60 ; −0,25] (`NEGLIGEABLE`) | −1,05 [−1,21 ; −0,88] (`EFFET_NEGATIF`) | −0,8 / −8,5 | `DEPEND_DU_BOT_OU_DE_L_OBJECTIF` |
| Variante 2bis-A (`d2bis-a-sans-appariement`) | −2,76 [−3,02 ; −2,49] (`EFFET_NEGATIF`) | −3,97 [−4,24 ; −3,70] (`EFFET_NEGATIF`) | −13,1 / −18,4 | `ROBUSTE` |
| Variante 2bis-B (`d2bis-b-sans-appariement`) | −3,19 [−3,47 ; −2,91] (`EFFET_NEGATIF`) | −6,88 [−7,22 ; −6,54] (`EFFET_NEGATIF`) | −13,9 / −19,7 | `ROBUSTE` |

La hiérarchie `D2 > 2bis-A > 2bis-B` et les amplitudes sont pratiquement inchangées sans convention d'appariement.

## 5. Tenue d'échelle de 3 à 6 joueurs (2bis-A et 2bis-B, objectif `avec bonus`)

### 5.1 Duel direct `2bis-B − 2bis-A` par taille de table

| Taille | `B4_EXPERT` écart [IC95] (réf. 2bis-A) | `B4` paires / fins ant. | `B3_ATTENTIF` écart [IC95] (réf. 2bis-A) | `B3` paires / fins ant. | Robustesse |
| --- | --- | --- | --- | --- | --- |
| **3 J** (`d2bis-duel-3j`) | −0,31 [−0,73 ; +0,10] (19,63) | 192 / 37,5 % (−2,6) | −1,04 [−1,44 ; −0,64] (19,11) | 96 / 19,79 % (−7,3) | `DEPEND` |
| **4 J** (`d2bis-duel-4j`) | −0,96 [−1,35 ; −0,57] (26,85) | 384 / 30,47 % (−3,9) | −1,96 [−2,35 ; −1,57] (26,00) | 384 / 10,42 % (−3,6) | `ROBUSTE` |
| **5 J** (`d2bis-duel-5j`) | −1,40 [−1,77 ; −1,03] (34,34) | 768 / 28,26 % (−3,1) | −3,31 [−3,68 ; −2,95] (32,55) | 768 / 7,94 % (−3,9) | `ROBUSTE` |
| **6 J** (`d2bis-duel-6j`) | −2,12 [−2,57 ; −1,68] (42,17) | 768 / 24,35 % (−1,9) | −5,00 [−5,38 ; −4,62] (38,71) | 768 / 2,60 % (−1,6) | `ROBUSTE` |

La pénalité de l'empilement au seuil (`2bis-B`) **croît de façon strictement monotone avec la taille de table** sur les deux familles de bots : plus il y a de joueurs, plus de machines convergent sur la même colonne `col`, rendant le seuil tout-ou-rien (`pile >= targets`) plus coûteux en Défenseurs et plus fragile face aux surcharges.

### 5.2 Confrontation au jeu actuel aux bornes 3 J et 6 J

| Tir | `B4_EXPERT` écart [IC95] (réf. / fins ant.) | `B3_ATTENTIF` écart [IC95] (réf. / fins ant.) |
| --- | --- | --- |
| `d2bis-a-3j` (2bis-A vs actuel, 3 J) | −2,49 [−2,95 ; −2,04] (21,74 / 48,7 %, −14,3) | −2,92 [−3,39 ; −2,45] (21,64 / 29,17 %, −14,3) |
| `d2bis-a-6j` (2bis-A vs actuel, 6 J) | −1,84 [−2,37 ; −1,31] (44,01 / 39,32 %, −15,0) | −5,25 [−5,65 ; −4,84] (43,96 / 17,97 %, −15,4) |
| `d2bis-b-3j` (2bis-B vs actuel, 3 J) | −2,76 [−3,22 ; −2,30] (21,74 / 48,7 %, −14,8) | −3,62 [−3,98 ; −3,26] (21,61 / 29,82 %, −18,5) |
| `d2bis-b-6j` (2bis-B vs actuel, 6 J) | −3,96 [−4,50 ; −3,43] (44,01 / 39,32 %, −16,9) | −10,24 [−10,70 ; −9,79] (43,96 / 17,97 %, −16,9) |

Les 4 comparaisons aux bornes sont `EFFET_NEGATIF` et `ROBUSTE`. À 6 joueurs sous `2bis-B`, le taux de fins anticipées de `B3_ATTENTIF` tombe à `1,04 %` (contre `17,97 %` sur le jeu actuel) et l'écart atteint `−10,24` arbres.

## 6. Anatomie mécaniste des 3 bouquets

### 6.1 Devenir des arbres et des machines (`causes`, 768 parties par bras)

| Bot | Variante | Score % forêt (debout / repoussés / souches) | Retirés Percée / Coupe rase | Fins ant. % / Tuiles bâties | Machines / partie | Étouffées par Rêve % | Percées ord. % / Coupes rases % | Cœurs tombés % |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `B4_EXPERT` | Jeu actuel | 66,7 % (59,0 / 7,7 / 2,0) | 13,4 / 17,9 | 42,8 % / 4,6 | 20,8 | **11,1 %** | 44,5 % / 12,1 % | 41,6 % |
| `B4_EXPERT` | Dossier 2 | 66,4 % (59,0 / 7,4 / 2,1) | 13,5 / 18,0 | 40,6 % / 4,5 | 20,8 | **10,7 %** | 44,8 % / 12,0 % | 41,5 % |
| `B4_EXPERT` | 2bis-A | 62,4 % (55,5 / 6,9 / 3,1) | 15,2 / 19,3 | 31,5 % / 3,9 | 21,5 | **6,7 %** | 48,3 % / 12,6 % | 44,6 % |
| `B4_EXPERT` | 2bis-B | 59,7 % (52,6 / 7,1 / 2,7) | 16,8 / 20,8 | 26,0 % / 4,1 | 22,6 | **4,9 %** | 50,4 % / 13,0 % | 47,8 % |
| `B3_ATTENTIF` | Jeu actuel | 67,4 % (59,0 / 8,4 / 1,4) | 15,2 / 16,0 | 24,6 % / 6,7 | 23,3 | **12,7 %** | 45,1 % / 10,0 % | 36,0 % |
| `B3_ATTENTIF` | Dossier 2 | 64,4 % (56,1 / 8,4 / 1,4) | 16,8 / 17,4 | 15,2 % / 6,7 | 24,3 | **10,4 %** | 46,7 % / 10,4 % | 39,1 % |
| `B3_ATTENTIF` | 2bis-A | 58,7 % (50,5 / 8,2 / 1,7) | 19,7 / 19,9 | 8,2 % / 5,8 | 24,4 | **1,0 %** | 53,6 % / 11,8 % | 45,1 % |
| `B3_ATTENTIF` | 2bis-B | 53,0 % (46,4 / 6,5 / 2,9) | 22,6 / 21,5 | 4,4 % / 6,1 | 26,3 | **1,1 %** | 56,3 % / 11,9 % | 48,2 % |

Écarts établis sur `B4_EXPERT` (à au plus 10 % de fausses découvertes) :
- **Dossier 2** : seule la baisse de tuiles bâties (`−0,2 [−0,3 ; −0,1]`) est établie ; aucune dégradation établie des machines étouffées par un Rêve ni des cœurs tombés.
- **2bis-A** : étouffées par un Rêve `−4,4 [−5,1 ; −3,8]`, Percées ordinaires `+3,8 [+3,1 ; +4,5]`, cœurs tombés `+3,0 [+1,5 ; +4,5]`, score `−4,3 [−5,2 ; −3,5]` pts de forêt.
- **2bis-B** : étouffées par un Rêve `−6,2 [−6,8 ; −5,6]`, Percées ordinaires `+5,9 [+5,2 ; +6,6]`, cœurs tombés `+6,3 [+4,7 ; +7,8]`, score `−7,0 [−7,9 ; −6,1]` pts de forêt.

### 6.2 Apport des Peuples (`apport` Shapley : `B4/B1` 192 blocs, `B3/B2` 384 blocs)

**Poids normalisé (`1 = part équitable`), apport en arbres [IC95] et pouvoirs de ses tuiles — `B4_EXPERT` vs `B1_DEBUTANT` :**

| Peuple | D2 (gain +13,78 ; 66,2 % vs 38,5 %) | 2bis-A (gain +11,99 ; 62,4 % vs 38,5 %) | 2bis-B (gain +10,48 ; 59,7 % vs 38,5 %) |
| --- | --- | --- | --- |
| **Humains** | **1,83** · +5,90 [+5,29 ; +6,50] · tuiles +4,38 | **2,09** · +5,81 [+5,18 ; +6,44] · tuiles +3,08 | **2,16** · +5,07 [+4,44 ; +5,70] · tuiles +2,34 |
| **Reptiles** | **1,35** · +4,27 [+3,82 ; +4,72] · tuiles +0,23 | **1,45** · +4,08 [+3,60 ; +4,56] · tuiles +0,34 | **1,45** · +3,62 [+3,15 ; +4,08] · tuiles +0,34 |
| **Entités** | **0,94** · +2,97 [+2,56 ; +3,38] · tuiles +2,62 | **0,86** · +2,32 [+1,90 ; +2,73] · tuiles +1,32 | **0,85** · +2,00 [+1,61 ; +2,38] · tuiles +0,59 |
| **Insectes** | **0,65** · +1,91 [+1,54 ; +2,28] · tuiles −0,45 | **0,54** · +1,40 [+1,03 ; +1,76] · tuiles +0,38 | **0,59** · +1,35 [+0,96 ; +1,73] · tuiles +0,48 |
| **Oiseaux** | **0,59** · +1,73 [+1,34 ; +2,12] · tuiles +0,03 | **0,56** · +1,44 [+1,05 ; +1,83] · tuiles +0,24 | **0,48** · +1,08 [+0,72 ; +1,43] · tuiles +0,22 |
| **Mammifères** | **0,53** · +1,58 [+1,19 ; +1,97] · tuiles −0,24 | **0,37** · +0,93 [+0,53 ; +1,33] · tuiles −0,36 | **0,38** · +0,85 [+0,43 ; +1,27] · tuiles −0,22 |

Chez `B4_EXPERT / B1_DEBUTANT`, la complémentarité entre voisins reste positive dans les 3 bouquets (`+0,47` sous D2, `+0,36` sous 2bis-A, `+0,28` sous 2bis-B), mais **les pouvoirs des tuiles des Entités s'effondrent** sous 2bis (`+2,62` sous D2 → `+1,32` sous 2bis-A → `+0,59` sous 2bis-B, non établi) et **les Humains concentrent plus du double de la part équitable** (`2,09` et `2,16`).

**Poids normalisé (`1 = part équitable`) et apport en arbres [IC95] — `B3_ATTENTIF` vs `B2_FAMILIAL` :**

| Peuple | D2 (gain +12,47 ; 63,9 % vs 38,7 %) | 2bis-A (gain +9,43 ; 58,3 % vs 39,1 %) | 2bis-B (gain +6,67 ; 53,0 % vs 39,0 %) |
| --- | --- | --- | --- |
| **Reptiles** | **1,15** · +3,33 [+3,03 ; +3,62] | **1,33** · +3,07 [+2,75 ; +3,38] | **1,34** · +2,32 [+2,00 ; +2,64] |
| **Humains** | **1,15** · +3,30 [+2,93 ; +3,67] | **0,89** · +1,81 [+1,44 ; +2,17] | **0,59** · +0,75 [+0,37 ; +1,12] |
| **Insectes** | **1,09** · +2,93 [+2,64 ; +3,22] | **1,25** · +2,58 [+2,27 ; +2,89] | **1,25** · +1,80 [+1,50 ; +2,10] |
| **Entités** | **1,02** · +2,77 [+2,48 ; +3,07] | **0,85** · +1,70 [+1,47 ; +1,94] | **0,93** · +1,33 [+1,06 ; +1,59] |
| **Oiseaux** | **0,83** · +2,27 [+2,00 ; +2,54] | **0,92** · +1,96 [+1,67 ; +2,24] | **1,03** · +1,64 [+1,36 ; +1,93] |
| **Mammifères** | **0,75** · +2,03 [+1,74 ; +2,33] | **0,71** · +1,46 [+1,17 ; +1,75] | **0,74** · +1,06 [+0,75 ; +1,38] |

Les interactions de binômes sont toutes compensatoires chez `B3/B2` (`−1,00` entre voisins sous D2, `−0,81` sous 2bis-A, `−0,94` sous 2bis-B).

### 6.3 Présence des Peuples, taille de table et part de chance (`chance`, 160 tables × 4 × 4)

| Bouquet | Bot | Moyenne % (arbres) | Chance ± pts | 3J / 4J / 5J / 6J (% forêt) | Écart `B3 → B4` (arbres / part de chance) |
| --- | --- | --- | --- | --- | --- |
| Dossier 2 | `B3_ATTENTIF` | 64,4 % (31,99) | ±11,6 [11,1 ; 12,1] | 62,6 / 64,7 / 65,0 / 65,2 | +0,50 [+0,0 ; +1,9 pts] · 0,08× chance (100 % variance) |
| Dossier 2 | `B4_EXPERT` | 65,4 % (32,48) | ±12,7 [12,2 ; 13,1] | 63,6 / 65,8 / 66,2 / 66,1 | — |
| 2bis-A | `B3_ATTENTIF` | 58,7 % (29,16) | ±11,6 [11,0 ; 12,1] | 57,1 / 58,7 / 59,6 / 59,3 | +1,55 [+2,0 ; +4,1 pts] · 0,24× chance (99 % variance) |
| 2bis-A | `B4_EXPERT` | 61,6 % (30,71) | ±12,6 [12,0 ; 13,2] | 58,9 / 61,5 / 62,6 / 63,4 | — |
| 2bis-B | `B3_ATTENTIF` | 53,2 % (26,22) | ±11,3 [10,7 ; 12,0] | 54,3 / 53,4 / 53,8 / 51,3 | +3,33 [+5,0 ; +7,6 pts] · 0,52× chance (94 % variance) |
| 2bis-B | `B4_EXPERT` | 59,5 % (29,55) | ±12,5 [11,9 ; 13,0] | 57,5 / 60,0 / 59,8 / 60,5 | — |

Effet de **présence d'un Peuple** (tables où il siège moins les autres, à taille et difficulté égales, en points de forêt) :

| Peuple | D2 (`B4` / `B3`) | 2bis-A (`B4` / `B3`) | 2bis-B (`B4` / `B3`) |
| --- | --- | --- | --- |
| **Mammifères** | −5,3 / −3,0 | −4,4 / −1,1 | −4,6 / +0,6 |
| **Reptiles** | +4,0 / +7,2 | +6,5 / +10,2 | +6,7 / +9,6 |
| **Oiseaux** | −4,9 / −3,2 | −2,8 / −1,1 | −3,8 / +1,6 |
| **Humains** | **+7,7 / +3,4** | **+4,0 / −4,5** | **+3,1 / −10,2** |
| **Entités** | +4,4 / +0,3 | +2,4 / +0,4 | +2,3 / +0,4 |
| **Insectes** | −6,0 / −4,9 | −5,7 / −4,0 | −4,0 / −2,2 |

L'amplitude des écarts entre compositions à taille et difficulté égales reste modérée chez `B4_EXPERT` (`±5,4` pts sous D2, `±4,2` sous 2bis-A, `±4,7` sous 2bis-B), mais se creuse chez `B3_ATTENTIF` (`±4,7` → `±6,3` → `±7,1` pts), où la présence des **Humains** bascule de `+3,4` pts (D2) à `−4,5` (2bis-A) puis **`−10,2` pts** (2bis-B).

### 6.4 Usages des pions & pertes à la privation (`usages`)

**Part des poses en 1re vague / 2e vague / Accalmie :**

| Bot / bouquet | V1 : propre rayon / Rêve actif / Gardien actif / Tambour % | V2 : rayon d'un autre / Rêve actif / Rêve à construire / Gardien à construire / Nid à construire / Tambour % | Accalmie : Infiltrer / Piège / Enraciner / Passer % |
| --- | --- | --- | --- |
| `B4_EXPERT` / D2 | 52 / 46 / 0 / 5 % | 31 / 8 / 18 / 17 / 15 / 9 % | 65 / 17 / 14 / 4 % |
| `B4_EXPERT` / 2bis-A | 65 / 32 / 1 / 6 % | 27 / 21 / 17 / 12 / 14 / 8 % | 64 / 18 / 12 / 6 % |
| `B4_EXPERT` / 2bis-B | 64 / 33 / 2 / 6 % | 30 / 19 / 16 / 13 / 13 / 7 % | 66 / 18 / 13 / 4 % |
| `B3_ATTENTIF` / D2 | 26 / 42 / 33 / 11 % | 15 / 12 / 12 / 31 / 19 / 12 % | 45 / 14 / 12 / 29 % |
| `B3_ATTENTIF` / 2bis-A | 28 / 51 / 21 / 11 % | 14 / 15 / 9 / 29 / 20 / 7 % | 42 / 15 / 12 / 31 % |
| `B3_ATTENTIF` / 2bis-B | 27 / 51 / 22 / 11 % | 15 / 16 / 8 / 26 / 17 / 6 % | 44 / 15 / 11 / 31 % |

**Perte en arbres [IC95] lorsque toute la table est privée de l'usage (positif = l'usage sert) :**

| Usage retiré | `B4` D2 | `B4` 2bis-A | `B4` 2bis-B | `B3` D2 | `B3` 2bis-A | `B3` 2bis-B |
| --- | --- | --- | --- | --- | --- | --- |
| aucun chantier | 9,45 [8,50 ; 10,41] | 7,60 [6,70 ; 8,50] | 6,64 [5,80 ; 7,47] | 10,64 [10,01 ; 11,26] | 7,92 [7,28 ; 8,56] | 4,77 [4,13 ; 5,40] |
| personne sur un Rêve actif | **6,38 [5,41 ; 7,35]** | **4,86 [3,98 ; 5,74]** | **3,91 [3,06 ; 4,76]** | 3,77 [3,27 ; 4,26] | 1,23 [0,77 ; 1,70] | **−1,89 [−2,43 ; −1,36]** |
| aucun Rêve construit | **5,65 [4,73 ; 6,56]** | **3,80 [2,89 ; 4,70]** | **2,83 [1,99 ; 3,67]** | 3,72 [3,22 ; 4,23] | 1,00 [0,54 ; 1,46] | **−2,15 [−2,68 ; −1,62]** |
| sans le Tambour (tables avec H) | **3,12 [2,12 ; 4,13]** | **3,36 [2,42 ; 4,30]** | **2,88 [2,02 ; 3,73]** | 4,85 [4,24 ; 5,47] | 1,69 [1,12 ; 2,27] | **−1,79 [−2,46 ; −1,12]** |
| 1re pose en forêt seulement | 6,17 [5,25 ; 7,09] | 3,72 [2,94 ; 4,51] | 3,21 [2,40 ; 4,01] | 4,18 [3,65 ; 4,72] | 1,78 [1,29 ; 2,27] | **−1,04 [−1,60 ; −0,48]** |
| aucune Infiltration | 2,73 [1,63 ; 3,83] | 3,51 [2,39 ; 4,63] | 4,15 [3,04 ; 5,26] | 2,39 [1,77 ; 3,00] | 4,97 [4,35 ; 5,59] | 4,15 [3,58 ; 4,71] |
| personne sur un Gardien actif | 0,06 [−0,14 ; 0,26] | 0,27 [−0,06 ; 0,59] | 0,45 [0,08 ; 0,82] | 1,83 [1,39 ; 2,26] | 2,39 [1,95 ; 2,82] | 3,38 [2,90 ; 3,87] |

## 7. Limites méthodologiques & lecture de l'écart `B3` vs `B4` sous 2bis

1. **Effet du recalage historique `ATTENTIVE_TILE_CALIBRATION = +100.0` chez `B3_ATTENTIF`.** Ce recalage historique est appliqué à toute pose `TUILE` ou `PISTE` dont le score brut est strictement positif. Sous 2bis, il pousse `B3_ATTENTIF` à envoyer `51 %` de ses Défenseurs de 1re vague sur la Piste (contre `32–33 %` pour `B4_EXPERT`), y compris quand la chaîne `1..N` a peu de chances d'être bouclée ou que la pile 2bis-B risque la surcharge. Résultat : `B3_ATTENTIF` ne réussit plus qu'à étouffer `1,0 %` (2bis-A) et `1,1 %` (2bis-B) des machines par un Rêve (contre `12,7 %` en référence), et sous 2bis-B priver `B3` de Rêves ou du Tambour **améliore** son score (`+1,89`, `+2,15`, `+1,79` arbres sur tables avec Humains). L'ampleur exacte du décrochage de `B3_ATTENTIF` sous 2bis-B (`−6,8` à `−7,1` arbres, `−10,24` à 6J) surévalue donc ce que subirait une table humaine qui sait renoncer à la chaîne quand elle est trop chère.
2. **Ce que confirme `B4_EXPERT` (sans biais `+100`).** `B4_EXPERT` arbitre par simulation de mondes de croyance et garde une valeur positive nette des Rêves (`+4,86` sous 2bis-A, `+3,91` sous 2bis-B), de leur construction (`+3,80`, `+2,83`) et du Tambour (`+3,36`, `+2,88` sur tables avec Humains). Son propre recul reste néanmoins net et robuste : **`−0,44` à `−0,65` sous Dossier 2** (`NEGLIGEABLE`), **`−1,50` à `−2,56` sous 2bis-A**, **`−2,29` à `−4,50` sous 2bis-B**, et **`−0,79` à `−1,94` sur le duel direct `2bis-B − 2bis-A`**.
3. **Autres limites communes.** Les résultats valent pour des joueurs simulés (les deux familles partagent le même barème d'évaluation `bots/valuation.py`), sans communication orale ni planification humaine sur plusieurs tours. L'architecture `oubli_chaine` augmente en outre la dépendance à l'action **Infiltration** (`+2,73` → `+3,51` → `+4,15` chez `B4_EXPERT`) et la concentration de valeur chez les **Humains** (`1,83` → `2,09` → `2,16` en poids Shapley `B4/B1`).

## 8. Traçabilité des 37 tirs (PyPy 3.11.17, 4 cœurs)

Code source de la campagne : branche `essai-reves-d2-2bis`, Commit 1 moteur `7f0420627277fee9b6576d407f7a7ed11d668d5f`, Commit 2 bots `1ccea188792e3cf4c37d79a295f34a274555fe17`. Tous les tirs ont retourné le code `0`. Total : **294 240 parties**, **12 373 s**.

| Branche | Commit tir | Parties | Durée | Code | Question |
| --- | --- | --- | --- | --- | --- |
| `tir/d2-bouquet` | `cea5852` | 18 432 | 793 s | 0 | Dossier 2 complet (Tambour d'appel) contre jeu actuel |
| `tir/d2bis-a-bouquet` | `67a5a7d` | 18 432 | 905 s | 0 | Variante 2bis-A (Oubli en chaine 1 a N, 1 pion max par case) contre jeu actuel |
| `tir/d2bis-b-bouquet` | `167b36f` | 18 432 | 1 037 s | 0 | Variante 2bis-B (Oubli en chaine 1 a N, empilement au seuil) contre jeu actuel |
| `tir/d2bis-b-contre-a` | `ea343d1` | 18 432 | 898 s | 0 | Duel direct Variante 2bis-B moins Variante 2bis-A |
| `tir/d2-gardiens-v1` | `e0a550b` | 16 896 | 465 s | 0 | Brique 1 seule : Gardiens en jeu ouverts en 1re vague |
| `tir/d2-tambour-seul` | `bfa9380` | 13 056 | 523 s | 0 | Brique 2 seule : Tambour d'appel et Oubli a 2 Defenseurs |
| `tir/d2-cheffe-seule` | `8effa23` | 18 432 | 892 s | 0 | Brique 3 seule : La Cheffe sur chantier deja entame |
| `tir/d2-cheffe-allie` | `f1069ce` | 18 432 | 738 s | 0 | Temoin La Cheffe : pion allie exige contre tout chantier entame |
| `tir/d2-sans-appariement` | `ea16254` | 6 144 | 184 s | 0 | Dossier 2 sans convention d'appariement |
| `tir/d2bis-a-sans-appariement` | `37158cb` | 6 144 | 278 s | 0 | Variante 2bis-A sans convention d'appariement |
| `tir/d2bis-b-sans-appariement` | `3a9baf5` | 6 144 | 277 s | 0 | Variante 2bis-B sans convention d'appariement |
| `tir/d2bis-duel-3j` | `9239db2` | 576 | 32 s | 0 | Duel 2bis-B moins 2bis-A a 3 joueurs |
| `tir/d2bis-duel-4j` | `b951f54` | 1 536 | 68 s | 0 | Duel 2bis-B moins 2bis-A a 4 joueurs |
| `tir/d2bis-duel-5j` | `d4c4f15` | 3 072 | 175 s | 0 | Duel 2bis-B moins 2bis-A a 5 joueurs |
| `tir/d2bis-duel-6j` | `3d26a8e` | 3 072 | 213 s | 0 | Duel 2bis-B moins 2bis-A a 6 joueurs |
| `tir/d2bis-a-3j` | `724ed0e` | 1 536 | 64 s | 0 | Variante 2bis-A contre jeu actuel a 3 joueurs |
| `tir/d2bis-a-6j` | `206a384` | 3 072 | 291 s | 0 | Variante 2bis-A contre jeu actuel a 6 joueurs |
| `tir/d2bis-b-3j` | `af7453d` | 2 304 | 90 s | 0 | Variante 2bis-B contre jeu actuel a 3 joueurs |
| `tir/d2bis-b-6j` | `3beffe7` | 3 072 | 430 s | 0 | Variante 2bis-B contre jeu actuel a 6 joueurs |
| `tir/d2-causes` | `1ff2550` | 3 072 | 122 s | 0 | Causes et devenir des machines sous Dossier 2 |
| `tir/d2-apport-b4` | `d831339` | 6 624 | 268 s | 0 | Apport des Peuples (B4/B1) sous Dossier 2 |
| `tir/d2-apport-b3` | `01ade05` | 13 248 | 104 s | 0 | Apport des Peuples (B3/B2) sous Dossier 2 |
| `tir/d2-chance` | `c07e8c5` | 5 120 | 233 s | 0 | Presence des Peuples et taille de table sous Dossier 2 |
| `tir/d2-usages-b4` | `3db507a` | 3 648 | 374 s | 0 | Usages des pions (B4) sous Dossier 2 |
| `tir/d2-usages-b3` | `ff41651` | 7 296 | 70 s | 0 | Usages des pions (B3) sous Dossier 2 |
| `tir/d2bis-a-causes` | `8808e79` | 3 072 | 241 s | 0 | Causes et devenir des machines sous Variante 2bis-A |
| `tir/d2bis-a-apport-b4` | `0576528` | 6 624 | 446 s | 0 | Apport des Peuples (B4/B1) sous Variante 2bis-A |
| `tir/d2bis-a-apport-b3` | `55a6f2b` | 13 248 | 183 s | 0 | Apport des Peuples (B3/B2) sous Variante 2bis-A |
| `tir/d2bis-a-chance` | `e1e9479` | 5 120 | 359 s | 0 | Presence des Peuples et taille de table sous Variante 2bis-A |
| `tir/d2bis-a-usages-b4` | `f05aa86` | 3 648 | 336 s | 0 | Usages des pions (B4) sous Variante 2bis-A |
| `tir/d2bis-a-usages-b3` | `9470397` | 7 296 | 67 s | 0 | Usages des pions (B3) sous Variante 2bis-A |
| `tir/d2bis-b-causes` | `6f43108` | 3 072 | 146 s | 0 | Causes et devenir des machines sous Variante 2bis-B |
| `tir/d2bis-b-apport-b4` | `214cdbf` | 6 624 | 316 s | 0 | Apport des Peuples (B4/B1) sous Variante 2bis-B |
| `tir/d2bis-b-apport-b3` | `72ea32c` | 13 248 | 116 s | 0 | Apport des Peuples (B3/B2) sous Variante 2bis-B |
| `tir/d2bis-b-chance` | `bb0501b` | 5 120 | 252 s | 0 | Presence des Peuples et taille de table sous Variante 2bis-B |
| `tir/d2bis-b-usages-b4` | `73b33b8` | 3 648 | 319 s | 0 | Usages des pions (B4) sous Variante 2bis-B |
| `tir/d2bis-b-usages-b3` | `29baa27` | 7 296 | 70 s | 0 | Usages des pions (B3) sous Variante 2bis-B |

Pour relire un constat brut : `uv run python scripts/tir.py lire <nom>`.
