# Essai de règles : Volet 3B (« Remparts des trois Peuples, permutation `#16 / #19`, options complémentaires & duel Recul sur Parade »)

**Branche dédiée `essai-remparts-d3b` — aucune valeur par défaut de `main` n'a été modifiée.** Les huit nouvelles options booléennes de `GameConfig` restent éteintes (`False`) par défaut en attente de l'arbitrage de l'auteur. « Référence » ou profil `1. socle` désigne ci-dessous le socle `main` (`f24c87d31c0e45b6bd94105d4a48ad662c7bffdd`) : piste `1-1-2-3-4`, maintien des Défenseurs après tout Combat adopté à l'issue du Volet 3A (`parade_maintien=True`, `parade_couche="aucun"`), « La Clairière aux Racines » active (`clairiere=True`, `tapir_clairiere=True`, `termitiere_clairiere=True`) et Dossier 2ter simplifié à zone d'Oubli fixe `1..5` (`oubli_case_entiere=True`, `oubli_zone_modulee=False`, `tambour_appel=True`, `gardiens_vague1=True`).

**Aucun filtre couperet n'est appliqué dans ce document :** les **8 profils** du banc Volet 3B sont présentés systématiquement dans leur ordre canonique (`1. socle`, `2. recul_seul`, `3. noyau`, `4. noyau_recul`, `5. noyau_ibijau`, `6. noyau_ins2`, `7. complet_epure`, `8. complet_recul`), accompagnés des **5 analyses Shapley `apport`** des 6 Peuples et des **13 duels `comparer`** (4 duels principaux, 7 isolations brique par brique et 2 contrôles transversaux).

## En bref

- **Garde-fous E3 intégralement vérifiés sur `essai-remparts-d3b`** (base `main` `f24c87d31c0e45b6bd94105d4a48ad662c7bffdd`) :
  - **Commit 1 moteur** (`c2cb83432f008212d07e33d1816f2e79897fcbe3`) : 8 options booléennes éteintes par défaut dans `engine/` (`state.py`, `core.py`, `regles.py`, `__init__.py`), sous-commande `banc-d3b` dans `campaigns/labo.py` et `scripts/`, documentation [`REGLES_RC5_MOTEUR.md`](REGLES_RC5_MOTEUR.md) (section `7`) et tests unitaires moteur (`tests/test_d3b_moteur.py`). Zéro diff dans `bots/`, `docs/sources_v9/` et `tests/temoins_rc5.json`.
  - **Commit 2 bots** (`1cacb1bb57f0a6d149544da99ece693a3a1277bc`) : adaptation générique des deux familles de bots (`bots/agents.py`, `bots/beliefs.py`, `bots/search.py`, `bots/valuation.py`) et tests dédiés (`tests/test_bots_d3b.py`, `21/21` tests D3B moteur+bots verts), **zéro identifiant `#\d\d` dans `bots/`** (contrôle AST sur les 7 modules `bots/*.py`), invariance chirale et rotationnelle stricte (`0.000`). Options éteintes : **649/649 parties témoins** identiques et `labo.py bouge --depuis c2cb83432f008212d07e33d1816f2e79897fcbe3` : **41/41 mesures** identiques.
  - **Empreinte moteur+bots unique sur les 21 tirs** : `bbb80815b9186f8dc11c3c1d254902dc0d9a94c6c72adf2057edb16c19083ab4` (préfixe `engine_bots_sha256` : `bbb80815b9186f8d`).
- **Volume total mesuré :** **21 tirs distants** sur GitHub Actions (`PyPy 3.11.17`, 4 cœurs), **238 752 parties**, **11 150,9 s** de calcul cumulé (~3 h 06 min), **21/21 code `0` (`success`)**. Les 3 tirs `banc-d3b` ont tous atteint `1 024 / 1 024` paires CRN (`PLAFOND_DE_PAIRES`) sur 8 strates égales `{NORMAL, DIFFICILE} × {3, 4, 5, 6}`, avec cohérence exacte du ré-ancrage interne à `socle` entre `d3b-banc-noyau`, `d3b-banc-options` et `d3b-banc-complets`.
- **Synthèse factuelle sur les 4 questions d'arbitrage :**
  1. **(a) Apport du noyau des remparts (`3. noyau` vs `1. socle`, 5 drapeaux : `#01`, `#03`, `#05`, `#16 ↔ #19`, `#18`) :**
     - *Usage des tuiles et Parades :* les 3 Gardiens retravaillés, sous-bâtis sur `socle` (`#03` y étant devenue redondante depuis `parade_maintien=True`), deviennent massivement construits et activés (`B4_EXPERT` : `#01` `52,9 → 75,3 %` bâtie et `0,26 → 1,84` activation/partie, `#03` `37,0 → 74,0 %` et `0,00 → 0,19`, `#05` `37,7 → 70,0 %` et `0,04 → 0,59` ; `B3_ATTENTIF` : `96,4` à `98,4 %` bâties, `#01` `3,02` et `#05` `1,56` activations/partie). `#18` monte de `0,05 → 0,51` activation/partie (`B4`) et `0,33 → 1,71` (`B3`), tandis que la permutation `#16 ↔ #19` porte les activations défensives de `#16` de `0,16 → 0,58` (`B4`) et l'enracinement Clairière de `#19` de `24,8 → 89,2 %` chez `B3` (`54,2 → 54,6 %` chez `B4`). La part de machines arrêtées en Parade progresse de `15,89 → 18,78 %` (`B4`) et `10,14 → 11,32 %` (`B3`).
     - *Score et rythme :* en pure conservation sans bonus (`d3b-noyau-epure`, `B4_EXPERT` / sans bonus), l'écart est quasi nul (`−0,07 [−0,35 ; +0,22]`, `NEGLIGEABLE`, score Tour 7 prolongé `−0,02`). Avec bonus de fin anticipée (`EQUILIBRE`), le noyau recule de **`−1,85 [−2,23 ; −1,47]` arbre** (`B4`) et **`−0,97 [−1,24 ; −0,71]`** (`B3`) sur `banc-d3b` (`+0,00` sur `B1`), et de `−1,93` (`B4`) / `−0,99` (`B3`) sur `d3b-noyau-epure`, sous l'effet d'un net transfert des victoires anticipées vers le Tour 7 (`% Tour 7` sur `banc-d3b` : `58,1 → 74,8 %` chez `B4`, `74,5 → 80,1 %` chez `B3`). Les arrêts BGA/tour diminuent légèrement (`4,13 → 4,07` sur `B4`, `4,63 → 4,49` sur `B3`).
  2. **(b) Duel direct *Voie épurée* vs *Parade `>` Seuil → Recul* (`parade_super_recul=true`) :**
     - *Seul sur le socle (`d3b-recul-seul` et `2. recul_seul`) :* **6/6 cellules `NEGLIGEABLE` (`ROBUSTE`)** sur `d3b-recul-seul` (`+0,22`, `−0,65`, `−0,17` sur `B4` ; `+0,17`, `−0,02`, `−0,05` sur `B3`). Sur `banc-d3b`, `2. recul_seul` donne `−0,76 [−1,11 ; −0,41]` (`B4`), `−0,02 [−0,17 ; +0,14]` (`B3`) et `+0,22 [+0,12 ; +0,32]` (`B1`), avec `0,89` recul/partie (`B4`) et `0,51` (`B3`).
     - *Par-dessus le noyau (`d3b-noyau-vs-recul`, `4. noyau_recul` vs `3. noyau`, `8. complet_recul` vs `7. complet_epure`) :* sur `d3b-noyau-vs-recul`, **6/6 cellules sont `NEGLIGEABLE` (`ROBUSTE`)** — gain positif mais inférieur au seuil d'`1,0` arbre chez `B4_EXPERT` (`+0,62 [+0,38 ; +0,86]` sans bonus, `+0,61 [+0,41 ; +0,81]` avec bonus, `+0,32 [+0,11 ; +0,53]` prioritaire) et effet nul chez `B3_ATTENTIF` (`+0,02`, `−0,07`, `+0,08`). Sur `banc-d3b`, l'ajout de `parade_super_recul` relève la moyenne de `+0,36` arbre (`B4`), `+0,11` (`B3`), `+0,22` (`B1`) sur le noyau, et de `+0,39` (`B4`), `+0,15` (`B3`), `+0,19` (`B1`) sur le bouquet complet, pour `1,17` à `1,27` recul/partie (`B4`), `+0,11` manip. phys./tour et une clause supplémentaire au livret (contre `0` règle de Combat ajoutée dans la voie épurée).
  3. **(c) Bilan carte par carte des 5 briques du noyau (`d3b-carte-*`, contre `socle`) :**
     - Sans bonus (`B4_EXPERT` / `CONSERVATION_PURE`), `#18 Le Guêpier` produit un **`EFFET_POSITIF` (`+0,95 [+0,66 ; +1,25]`)**, `#16 ↔ #19` est à `+0,15`, et `#05` (`−0,30`), `#01` (`−0,37`) et `#03` (`−0,57`) sont `NEGLIGEABLE`. Chez `B3_ATTENTIF` (`EQUILIBRE`), `#18` (`+0,22`), `#16 ↔ #19` (`+0,05`) et `#05` (`−0,48`) sont `NEGLIGEABLE`, tandis que `#01` (`−0,78`, `EFFET_NEGATIF` car IC95 sous `−1,00`) et `#03` (`−1,69`, `EFFET_NEGATIF`) abaissent le score sur leurs 64 tables.
     - Avec bonus (`B4_EXPERT` / `EQUILIBRE`), les 5 duels unitaires contre `socle` s'échelonnent de `−0,73` (`#18`) à `−2,16` (`#01`). Leur somme algébrique (`−7,88`) est quatre fois supérieure à l'effet du noyau complet (`−1,93`), car chaque activation isolée d'un premier drapeau V3B déclenche simultanément par rapport à `socle` la bascule commune d'évaluation générique `has_v3b_options(cfg)` (qui tempère la recherche de fin anticipée d'environ `−10` à `−18` pts).
  4. **(d) Options complémentaires (`#12 L'Ibijau` ×2 Glissements, départ à `2` Insectes) & couloirs des 6 Peuples :**
     - *Départ à `2` Insectes (`d3b-opt-ins2`, `6. noyau_ins2` vs `3. noyau`) :* **6/6 cellules positives et `NEGLIGEABLE` (`ROBUSTE`)** de `+0,19` à `+0,43` arbre (`+0,39` `B4` avec bonus, `+0,29` `B3`). Sur `banc-d3b`, il ajoute `+0,33` arbre (`B4`), `+0,18` (`B3`) et `+0,22` (`B1`), augmente les Parades d'environ `+1,0` pt (`18,78 → 19,74 %` sur `B4`, `11,32 → 12,30 %` sur `B3`) et remonte le rayon final des **Insectes** de `+0,30` (`4,91 → 5,21 / 11` sur `B4`) et `+0,25` (`5,27 → 5,52 / 11` sur `B3`).
     - *`#12 L'Ibijau` à `2` Glissements (`d3b-opt-12-ibijau`, `d3b-ibijau-sans-humains`, `5. noyau_ibijau` vs `3. noyau`) :* quasi nul chez `B4_EXPERT` (`−0,07` sur ses 64 tables, `−0,05` sur le banc, `−0,12` sur les 37 tables sans Humains où `% Sommeil` reste figé à `1,04 → 1,04 %`), mais nettement négatif chez `B3_ATTENTIF` sur les 64 tables `#12` (`−2,20 [−2,44 ; −1,97]`, `EFFET_NEGATIF`, `−0,62` sur le banc complet) : `B3` bâtit `#12` dans `92,2 %` des parties où elle siège (`1,96` activation/partie, contre `18,5 %` et `0,07` chez `B4`), expulsant plus vite les Rêves hors de la zone d'Oubli `1..5` (`% Oubli Rêve` `11,27 → 9,86 %`, `% Sommeil` sur les 64 tables `17,77 → 14,19 %`, et `0,00 → 0,00 %` sur les 37 tables sans Humains). Sur le banc, les deux options se combinent de manière quasi additive (`7. complet_epure − 3. noyau` : `+0,28` `B4`, `−0,39` `B3`, `+0,22` `B1`).
     - *Équilibre des 6 Peuples face aux repères `rayon ≥ 5,8 / 11` et `poids ∈ [0,75 ; 1,35]` :* en survie de rayon, l'amplitude `max − min` chez `B4` se resserre légèrement (`2,55` sur `socle` → `2,42..2,47` sur les 7 profils V3B, **Mammifères** montant à `7,30..7,41 / 11`), mais la raréfaction des fins anticipées fait passer **Humains** sous `5,8` (`6,13 → 5,51..5,65` sur `B4`, `6,02 → 5,45..5,61` sur `B3`), laissant `3 / 6` Peuples `≥ 5,8` (`Mammifères`, `Reptiles`, `Entités`) contre `4 / 6` sur `socle` (`Oiseaux` `4,87..5,23` et `Insectes` `4,91..5,52` restant sous `5,8`, malgré la remontée des Insectes à `5,41` / `5,45` sous `complet_recul`). En poids Shapley `apport`, **`B3_ATTENTIF / B2_FAMILIAL`** place **4 / 6 Peuples dans `[0,75 ; 1,35]`** (`Reptiles` `1,12 / 1,10`, `Entités` `0,95 / 1,02`, `Insectes` `0,96 / 0,88`, `Oiseaux` `0,77 / 0,76` ; hors couloir : `Humains` `1,48 / 1,56` et `Mammifères` `0,67 / 0,62`), tandis que **`B4_EXPERT / B1_DEBUTANT`** place **0 / 6 Peuple dans `[0,75 ; 1,35]`** sur les trois bouquets testés (`Humains` `2,16..2,25` et `Reptiles` `1,45..1,48` au-dessus ; `Entités` `0,66..0,70`, `Insectes` `0,62..0,72`, `Mammifères` `0,43..0,44`, `Oiseaux` `0,38..0,45` au-dessous).

### Rappel des 8 options `GameConfig` et des 8 profils `banc-d3b`

| Option (`GameConfig`) | Défaut (`main`) | Périmètre | Mécanique résumée ([`REGLES_RC5_MOTEUR.md`](REGLES_RC5_MOTEUR.md), section `7`) |
| --- | :---: | --- | --- |
| `parade_super_recul` | `False` | Règle Cœur (`4.B`) | Sur une Parade avec `défense > Seuil` (machine non retirée), la machine Recule d'`1` parcelle boisée après retour du jeton au sac (`+1` geste physique si déplacement effectif) |
| `caiman_recul` | `False` | `#01` (`REPTILES ▸ MAMMIFERES`) | Remplace le recul sur Parade seule : à la fin de **tout Combat** (Parade ou Percée, tant que le rayon n'est pas rasé) sur sa frontière, la machine Recule d'`1` parcelle boisée (cumul franc jusqu'à `2` parcelles avec `parade_super_recul`) |
| `atele_coeur` | `False` | `#03` (`MAMMIFERES ▸ OISEAUX`) | Remplace l'ancien maintien sur Parade (redondant sous `parade_maintien=True`) : lors d'un Combat au **Cœur (5e parcelle)** sur sa frontière avec `≥ 1` vrai Défenseur, ajoute **`+1`** à la défense |
| `toucan_frein` | `False` | `#05` (`OISEAUX ▸ REPTILES`) | Remplace l'Étouffement sur dé écarté à l'Ouverture : en `4.B` Pas 2 (Avance) sur sa frontière, plafonne l'avance à **au plus `1` parcelle boisée** (*Au loin* avance d'`1` max en conservant `−1` au Seuil) |
| `permutation_16_19` | `False` | `#16` ↔ `#19` (`INSECTES`) | `#16 La Termitière-Cathédrale` (`INSECTES ▸ MAMMIFERES`) pond normalement et donne **`+1`** défense sur sa frontière avec `≥ 1` vrai Défenseur et `≥ 1` Insecte ; `#19 La Ruche des Mélipones` (`INSECTES ▸ HUMAINS`) reprend l'auto-enracinement Clairière dès `2` Insectes à l'Éclosion |
| `guepier_sur_place` | `False` | `#18` (`INSECTES ▸ OISEAUX`) | Remplace la condition d'Insecte sur toute la table : sur sa frontière, *Sur place* n'augmente plus le Seuil (**`+0` au lieu de `+1`**, sans condition d'Insecte) |
| `ibijau_double_glisse` | `False` | `#12` (`OISEAUX ▸ ENTITES`) | À l'Engagement (`4.A.3`), chaque Défenseur sur `#12` fait Glisser le Rêve Actif choisi **jusqu'à `2` fois** de suite vers la gauche (`0` arrêt BGA supplémentaire) |
| `insectes_depart_2` | `False` | Mise en place (`INSECTES`) | Pose `2` Insectes au départ (sous l'Abatteuse en rang `2`/`3` et juste devant vers le Cœur en rang `3`/`4`, `3` en réserve, total invariant de `5`) au lieu d'`1` seul (`4` en réserve) |

| # | Profil `banc-d3b` | Tir source | Noyau 5 drapeaux (`#01, #03, #05, #16↔#19, #18`) | `parade_super_recul` | `ibijau_double_glisse` | `insectes_depart_2` |
| ---: | --- | --- | :---: | :---: | :---: | :---: |
| 1 | `socle` | `tir/d3b-banc-noyau` | — | — | — | — |
| 2 | `recul_seul` | `tir/d3b-banc-noyau` | — | **Oui** | — | — |
| 3 | `noyau` | `tir/d3b-banc-noyau` | **Oui** | — | — | — |
| 4 | `noyau_recul` | `tir/d3b-banc-noyau` | **Oui** | **Oui** | — | — |
| 5 | `noyau_ibijau` | `tir/d3b-banc-options` | **Oui** | — | **Oui** | — |
| 6 | `noyau_ins2` | `tir/d3b-banc-options` | **Oui** | — | — | **Oui** |
| 7 | `complet_epure` | `tir/d3b-banc-complets` | **Oui** | — | **Oui** | **Oui** |
| 8 | `complet_recul` | `tir/d3b-banc-complets` | **Oui** | **Oui** | **Oui** | **Oui** |

---

## 1. Banc CRN des 8 profils : Scores, couloirs de difficulté, tenue d'échelle & fins (`banc-d3b`)

Évaluations `banc-d3b` : `1 024` paires CRN par profil et par bot (`B1_DEBUTANT`, `B3_ATTENTIF`, `B4_EXPERT`), objectif `EQUILIBRE` (fin anticipée avec bonus), `8` strates égales `{NORMAL, DIFFICILE} × {3, 4, 5, 6}`. Tous les écarts appariés `Δ arbres vs socle` sont mesurés face à `1. socle` sur les mêmes `1 024` tirages.

### 1.1 Tableau 1.1 — Scores par difficulté, maîtrise & écarts appariés face au socle

| # | Profil | % NORMAL (B1 / B3 / B4) | % DIFFICILE (B1 / B3 / B4) | Écart NORM−DIFF (B4 / B1) | Gain maîtrise B4−B1 (NORM) | Δ arbres vs socle [IC95] (B3) | Δ arbres vs socle [IC95] (B4) |
| ---: | --- | :---: | :---: | :---: | ---: | --- | --- |
| 1 | `socle` | 43,6 / 70,4 / 72,3 | 35,6 / 61,6 / 60,4 | +11,84 / +7,98 | +28,64 | +0,00 [+0,00 ; +0,00] | +0,00 [+0,00 ; +0,00] |
| 2 | `recul_seul` | 44,3 / 70,6 / 71,2 | 36,0 / 61,4 / 59,1 | +12,04 / +8,30 | +26,91 | −0,02 [−0,17 ; +0,14] | −0,76 [−1,11 ; −0,41] |
| 3 | `noyau` | 43,6 / 69,0 / 68,6 | 35,6 / 58,9 / 57,2 | +11,40 / +7,98 | +24,97 | −0,97 [−1,24 ; −0,71] | −1,85 [−2,23 ; −1,47] |
| 4 | `noyau_recul` | 44,3 / 69,4 / 69,8 | 36,0 / 59,0 / 57,5 | +12,26 / +8,30 | +25,49 | −0,86 [−1,12 ; −0,59] | −1,49 [−1,89 ; −1,10] |
| 5 | `noyau_ibijau` | 43,6 / 67,6 / 68,5 | 35,6 / 57,9 / 57,1 | +11,46 / +7,98 | +24,90 | −1,59 [−1,88 ; −1,30] | −1,90 [−2,28 ; −1,52] |
| 6 | `noyau_ins2` | 44,0 / 69,2 / 69,2 | 36,1 / 59,3 / 58,0 | +11,21 / +7,87 | +25,15 | −0,79 [−1,06 ; −0,53] | −1,52 [−1,91 ; −1,14] |
| 7 | `complet_epure` | 44,0 / 68,0 / 69,1 | 36,1 / 58,3 / 57,8 | +11,30 / +7,87 | +25,08 | −1,37 [−1,66 ; −1,07] | −1,57 [−1,96 ; −1,19] |
| 8 | `complet_recul` | 44,5 / 68,4 / 70,5 | 36,4 / 58,6 / 58,0 | +12,57 / +8,11 | +25,97 | −1,22 [−1,51 ; −0,92] | −1,19 [−1,57 ; −0,80] |

**Constats factuels (Tableau 1.1) :**
- Sur `B1_DEBUTANT`, le noyau seul et l'Ibijau ne modifient pas le score (`+0,00` arbre sur `3. noyau` et `5. noyau_ibijau`, `B1` construisant très peu de tuiles), tandis que `parade_super_recul` et `insectes_depart_2` apportent chacun `+0,22` arbre et se cumulent à `+0,41 [+0,29 ; +0,52]` sur `8. complet_recul`.
- Sur `B3_ATTENTIF` et `B4_EXPERT`, tous les profils dotés du noyau (`#3` à `#8`) s'établissent entre `62,8 %` et `64,3 %` de forêt globale (contre `66,0 %` et `66,4 %` sur `1. socle`). L'écart `NORMAL − DIFFICILE` reste très stable autour de `+11,2` à `+12,6` pts chez `B4` (`+7,9` à `+8,3` pts chez `B1`), et le gain de maîtrise `B4 − B1` en `NORMAL` demeure élevé (`+24,9` à `+26,0` pts, contre `+28,6` sur `socle`).
- À l'intérieur des profils à noyau, le classement interne sur `B4_EXPERT` place en tête `8. complet_recul` (`−1,19` vs socle, soit **`+0,67` arbre au-dessus de `3. noyau`**), devant `4. noyau_recul` (`−1,49`, `+0,36` vs `noyau`), `6. noyau_ins2` (`−1,52`, `+0,33` vs `noyau`) et `7. complet_epure` (`−1,57`, `+0,28` vs `noyau`). Sur `B3_ATTENTIF`, `6. noyau_ins2` (`−0,79`, `+0,18` vs `noyau`) et `4. noyau_recul` (`−0,86`, `+0,11` vs `noyau`) précèdent `3. noyau` (`−0,97`), tandis que l'ajout de `#12 L'Ibijau` à `2` Glissements coûte `−0,62` arbre (`5. noyau_ibijau` à `−1,59`, `7. complet_epure` à `−1,37`).

### 1.2 Tableau 1.2 — Tenue d'échelle `3J → 6J` & répartition des fins de partie

#### `B4_EXPERT` (8 profils)

| Profil | % forêt 3J / 4J / 5J / 6J | Écart 6J−3J (pts) | % Tour 7 | % Éveil | % Sommeil | % Double | Tours moy. |
| --- | :---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `1. socle` | 64,5 / 64,7 / 66,5 / 69,8 | +5,24 | 58,1 | 9,8 | 31,7 | 0,4 | 5,83 |
| `2. recul_seul` | 64,9 / 64,1 / 65,2 / 66,4 | +1,50 | 67,3 | 6,9 | 25,4 | 0,4 | 6,10 |
| `3. noyau` | 62,0 / 62,6 / 62,7 / 64,3 | +2,39 | 74,8 | 6,1 | 19,1 | 0,0 | 6,35 |
| `4. noyau_recul` | 62,5 / 63,6 / 63,3 / 65,1 | +2,58 | 75,2 | 5,2 | 19,6 | 0,0 | 6,34 |
| `5. noyau_ibijau` | 61,8 / 62,5 / 62,7 / 64,2 | +2,41 | 75,3 | 5,7 | 19,0 | 0,0 | 6,36 |
| `6. noyau_ins2` | 62,4 / 63,7 / 63,2 / 64,9 | +2,51 | 72,9 | 5,4 | 21,8 | 0,0 | 6,29 |
| `7. complet_epure` | 62,3 / 63,4 / 63,2 / 64,9 | +2,61 | 73,4 | 5,1 | 21,5 | 0,0 | 6,30 |
| `8. complet_recul` | 63,0 / 64,2 / 64,1 / 65,6 | +2,54 | 76,0 | 3,9 | 20,1 | 0,0 | 6,33 |

#### `B3_ATTENTIF` (8 profils)

| Profil | % forêt 3J / 4J / 5J / 6J | Écart 6J−3J (pts) | % Tour 7 | % Éveil | % Sommeil | % Double | Tours moy. |
| --- | :---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `1. socle` | 65,1 / 65,0 / 65,7 / 68,3 | +3,27 | 74,5 | 0,8 | 24,5 | 0,2 | 6,38 |
| `2. recul_seul` | 65,4 / 64,9 / 65,6 / 68,2 | +2,71 | 77,1 | 0,7 | 22,0 | 0,2 | 6,46 |
| `3. noyau` | 62,4 / 62,9 / 63,8 / 66,7 | +4,30 | 80,1 | 0,2 | 19,7 | 0,0 | 6,53 |
| `4. noyau_recul` | 62,8 / 63,2 / 64,0 / 66,8 | +3,98 | 79,8 | 0,1 | 20,1 | 0,0 | 6,52 |
| `5. noyau_ibijau` | 61,1 / 62,6 / 62,7 / 64,7 | +3,67 | 79,9 | 0,2 | 19,9 | 0,0 | 6,53 |
| `6. noyau_ins2` | 62,8 / 63,0 / 64,0 / 67,3 | +4,53 | 79,0 | 0,3 | 20,7 | 0,0 | 6,49 |
| `7. complet_epure` | 61,4 / 62,6 / 63,2 / 65,5 | +4,03 | 78,5 | 0,3 | 21,2 | 0,0 | 6,49 |
| `8. complet_recul` | 61,8 / 63,0 / 63,6 / 65,7 | +3,87 | 78,1 | 0,3 | 21,6 | 0,0 | 6,48 |

**Constats factuels (Tableau 1.2) :**
- **Tenue d'échelle `3J → 6J` resserrée chez `B4_EXPERT` :** l'écart `6J − 3J` passe de `+5,24` pts sur `1. socle` à **`+2,39..+2,61` pts** sur tous les profils à noyau (`#3` à `#8`), et `+1,50` pt sur `2. recul_seul`, essentiellement parce que le score à `6J` passe de `69,8 %` à `64,2..65,6 %` tandis que le score à `3J` bouge moins (`64,5 %` → `61,8..63,0 %`). Chez `B3_ATTENTIF`, l'écart `6J − 3J` reste compris entre `+2,71` et `+4,53` pts (`+3,27` sur `socle`).
- **Bascule marquée des fins anticipées vers le Tour 7 :** chez `B4_EXPERT`, la part de parties allant au Tour 7 monte de `58,1 %` (`1. socle`) à `67,3 %` (`2. recul_seul`) et **`72,9 %` à `76,0 %`** sur les 6 profils à noyau (`% Sommeil` reculant de `31,7 %` à `19,0..21,8 %` et `% Éveil` de `9,8 %` à `3,9..6,1 %`, allongeant la durée moyenne de `5,83` à `6,29..6,36` tours). Chez `B3_ATTENTIF`, `% Tour 7` passe de `74,5 %` à `78,1..80,1 %` (`% Sommeil` de `24,5 %` à `19,7..21,6 %`).

---

## 2. Écosystème des contres, Parades, Reculs & Charge physique / BGA sur les 8 profils (`banc-d3b`)

Note de lecture : `% Parades tot.`, `% Oubli Rêve`, `% Oubli hors Rêve`, `% Piégées`, `% Percées ord.` et `% Coupes rases` sont exprimés en **% de l'ensemble des machines entrées sur la piste** (`Mach. piste/p.`). `Reculs Parade > Seuil / p.` indique le nombre moyen par partie de reculs déclenchés spécifiquement par `parade_super_recul` (hors reculs de `#01 Le Caïman noir`).

### 2.1 Tableau 2.1 — Devenir des machines, gestes d'Accalmie & construction

#### `B4_EXPERT` (8 profils)

| Profil | Mach. piste/p. | % Parades tot. | Reculs Parade > Seuil / p. | Infiltrations/p. (% Accalmie) | Enracinements/p. | Pièges/p. | % Oubli Rêve | % Oubli hors Rêve | % Piégées | % Percées ord. | % Coupes rases | % Cœurs tombés | Tuiles bâties |
| --- | ---: | ---: | ---: | :---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `1. socle` | 20,41 | 15,89 | 0,00 | 7,86 (36,1 %) | 1,74 | 2,02 | 9,55 | 0,67 | 9,54 | 46,77 | 11,99 | 42,07 | 4,42 |
| `2. recul_seul` | 21,33 | 17,56 | 0,89 | 8,32 (36,0 %) | 1,50 | 2,19 | 7,95 | 0,58 | 9,80 | 47,22 | 11,81 | 42,71 | 4,12 |
| `3. noyau` | 22,04 | 18,78 | 0,00 | 8,67 (35,9 %) | 1,47 | 2,41 | 7,09 | 0,42 | 10,02 | 47,12 | 12,03 | 45,22 | 4,02 |
| `4. noyau_recul` | 21,98 | 20,00 | 1,17 | 8,70 (36,1 %) | 1,45 | 2,35 | 6,84 | 0,40 | 9,65 | 46,98 | 11,72 | 43,89 | 3,92 |
| `5. noyau_ibijau` | 22,07 | 18,80 | 0,00 | 8,67 (35,8 %) | 1,47 | 2,42 | 7,00 | 0,40 | 10,04 | 47,18 | 12,08 | 45,15 | 4,00 |
| `6. noyau_ins2` | 21,86 | 19,74 | 0,00 | 8,60 (35,9 %) | 1,41 | 2,40 | 7,04 | 0,41 | 10,06 | 46,32 | 11,94 | 44,71 | 3,96 |
| `7. complet_epure` | 21,89 | 19,75 | 0,00 | 8,60 (35,9 %) | 1,41 | 2,41 | 6,95 | 0,38 | 10,07 | 46,41 | 12,00 | 44,66 | 3,93 |
| `8. complet_recul` | 21,96 | 20,97 | 1,27 | 8,70 (36,1 %) | 1,41 | 2,35 | 7,00 | 0,40 | 9,69 | 45,87 | 11,65 | 43,28 | 3,91 |

#### `B3_ATTENTIF` (8 profils)

| Profil | Mach. piste/p. | % Parades tot. | Reculs Parade > Seuil / p. | Infiltrations/p. (% Accalmie) | Enracinements/p. | Pièges/p. | % Oubli Rêve | % Oubli hors Rêve | % Piégées | % Percées ord. | % Coupes rases | % Cœurs tombés | Tuiles bâties |
| --- | ---: | ---: | ---: | :---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `1. socle` | 23,12 | 10,14 | 0,00 | 6,00 (24,7 %) | 1,39 | 1,78 | 11,01 | 7,09 | 8,48 | 47,18 | 10,01 | 38,46 | 6,47 |
| `2. recul_seul` | 23,39 | 10,23 | 0,51 | 6,05 (24,5 %) | 1,48 | 1,79 | 11,20 | 7,09 | 8,52 | 46,88 | 9,98 | 38,59 | 6,57 |
| `3. noyau` | 23,58 | 11,32 | 0,00 | 6,45 (25,9 %) | 1,52 | 1,93 | 11,27 | 4,07 | 9,35 | 48,19 | 10,44 | 41,17 | 6,58 |
| `4. noyau_recul` | 23,56 | 11,31 | 0,62 | 6,47 (26,0 %) | 1,54 | 1,93 | 11,26 | 4,04 | 9,38 | 48,38 | 10,30 | 40,42 | 6,58 |
| `5. noyau_ibijau` | 23,62 | 11,22 | 0,00 | 6,43 (25,8 %) | 1,60 | 2,02 | 9,86 | 3,55 | 9,64 | 49,72 | 10,79 | 42,41 | 6,60 |
| `6. noyau_ins2` | 23,46 | 12,30 | 0,00 | 6,42 (25,9 %) | 1,51 | 1,93 | 11,27 | 4,02 | 9,33 | 47,38 | 10,45 | 41,27 | 6,55 |
| `7. complet_epure` | 23,48 | 12,15 | 0,00 | 6,40 (25,9 %) | 1,58 | 2,01 | 9,92 | 3,51 | 9,63 | 48,84 | 10,82 | 42,56 | 6,57 |
| `8. complet_recul` | 23,48 | 12,31 | 0,63 | 6,41 (25,9 %) | 1,58 | 2,01 | 9,94 | 3,47 | 9,61 | 48,89 | 10,67 | 41,74 | 6,57 |

#### Taux de construction (`%`) et activations par partie présente des 7 tuiles du Volet 3B

Chaque cellule affiche `bâtie % (activations / partie où la tuile siège)` sur `banc-d3b` :

| Profil (`bot`) | `#01` Caïman | `#03` Atèle | `#05` Toucan | `#12` Ibijau | `#16` Termitière | `#18` Guêpier | `#19` Ruche |
| --- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `socle` (`B4`) | 52,9 % (0,26) | 37,0 % (0,00) | 37,7 % (0,04) | 12,3 % (0,04) | 85,9 % (0,16) | 78,9 % (0,05) | 64,4 % (0,02) |
| `noyau` (`B4`) | 75,3 % (1,84) | 74,0 % (0,19) | 70,0 % (0,59) | 10,7 % (0,04) | 86,6 % (0,58) | 79,3 % (0,51) | 57,2 % (0,44) |
| `complet_epure` (`B4`) | 76,3 % (1,84) | 72,1 % (0,15) | 71,6 % (0,60) | 16,6 % (0,06) | 83,3 % (0,68) | 79,9 % (0,50) | 55,2 % (0,49) |
| `complet_recul` (`B4`) | 78,2 % (1,81) | 70,1 % (0,16) | 73,9 % (0,63) | 16,2 % (0,10) | 83,7 % (0,61) | 79,9 % (0,61) | 56,2 % (0,49) |
| `socle` (`B3`) | 36,5 % (0,11) | 22,4 % (0,00) | 23,2 % (0,04) | 67,5 % (0,71) | 100,0 % (0,96) | 99,7 % (0,33) | 95,4 % (0,16) |
| `noyau` (`B3`) | 98,4 % (3,02) | 96,4 % (0,63) | 98,1 % (1,56) | 50,0 % (0,49) | 98,7 % (0,99) | 100,0 % (1,71) | 94,1 % (0,88) |
| `complet_epure` (`B3`) | 98,4 % (3,03) | 95,5 % (0,61) | 98,1 % (1,59) | 90,9 % (1,96) | 99,0 % (1,28) | 100,0 % (1,69) | 93,8 % (0,86) |
| `complet_recul` (`B3`) | 98,4 % (3,01) | 95,5 % (0,60) | 98,1 % (1,60) | 90,9 % (1,95) | 99,0 % (1,24) | 100,0 % (1,74) | 93,8 % (0,86) |

**Constats factuels (Tableau 2.1) :**
- **Essor des Parades et réveil des trois Gardiens de rempart (`#01`, `#03`, `#05`) :** le noyau porte le taux de Parades de `15,89 %` à `18,78 %` chez `B4_EXPERT` — jusqu'à **`19,75 %`** avec `complet_epure` et **`20,97 %`** avec `complet_recul` (`+5,08` pts vs `socle`) — et de `10,14 %` à `12,15 %` (`complet_epure`) / `12,31 %` (`complet_recul`) chez `B3_ATTENTIF`. Parallèlement, la suppression de l'ancien Étouffement à l'Ouverture de `#05 Le Toucan toco` fait logiquement baisser `% Oubli hors Rêve` (`0,67 → 0,38..0,42 %` chez `B4`, et surtout **`7,09 → 3,47..4,07 %`** chez `B3_ATTENTIF` qui construisait davantage `#05` et `#07`).
- **Fréquence du Recul sur Parade `>` Seuil :** lorsqu'il est activé, `parade_super_recul` déclenche **`0,89` recul/partie** seul sur le socle (`23,8 %` des Parades de `B4`), **`1,17` recul/partie** sur `4. noyau_recul` (`26,7 %` des Parades) et **`1,27` recul/partie** sur `8. complet_recul` (`27,6 %` des Parades) chez `B4_EXPERT` (respectivement `0,51`, `0,62` et `0,63` recul/partie chez `B3_ATTENTIF`, soit `21,4 %` à `23,1 %` de ses Parades). Il réduit `% Coupes rases` d'environ `0,3` pt (`12,00 → 11,65 %` sur `B4`) et `% Cœurs tombés` de `1,3` à `1,4` pt (`44,66 → 43,28 %` sur `B4`, `42,56 → 41,74 %` sur `B3`).
- **Mécanisme de la pénalité d'Ibijau `×2` sur `B3_ATTENTIF` :** passer de `3. noyau` à `5. noyau_ibijau` fait bondir la construction de `#12` chez `B3` de `50,0 %` (`0,49` activation/partie) à **`92,2 %` (`1,96` activation/partie)** ; les Rêves ainsi propulsés deux fois plus vite quittent prématurément les colonnes `1..5`, ce qui abaisse `% Oubli Rêve` de `11,27 %` à `9,86 %` et relève `% Percées ord.` de `48,19 %` à `49,72 %`. Chez `B4_EXPERT`, `#12` n'est bâtie qu'à `18,5 %` (`0,07` activation/partie) et `% Oubli Rêve` reste stable (`7,09 → 7,00 %`).

### 2.2 Tableau 2.2 — Charge physique, fluidité BGA & écart éditorial

| Profil | Manip. phys. / tour (B4 / B3) | Manip. phys. / partie (B4 / B3) | Arrêts BGA / tour moy. (B4 / B3) | Arrêts BGA / tour à 6J (B4 / B3) | Écart éditorial (livret & cartes) |
| --- | :---: | :---: | :---: | :---: | --- |
| `1. socle` | 44,11 / 46,99 | 257,3 / 299,9 | 4,13 / 4,63 | 4,44 / 4,97 | Référence active (`main` : maintien après Combat, Oubli `1..5`, Clairière — `0` texte modifié) |
| `2. recul_seul` | 44,06 / 47,07 | 269,0 / 304,0 | 4,11 / 4,63 | 4,41 / 4,99 | **Livret** : `+1` clause au Pas de Parade (`défense > Seuil` → Recul d'`1` parcelle boisée) ; **Cartes** : `0` |
| `3. noyau` | 43,72 / 46,69 | 277,7 / 304,7 | 4,07 / 4,49 | 4,35 / 4,86 | **Livret** : `0` règle ajoutée (voie épurée) ; **Cartes** : `6` réécrites (`#01`, `#03`, `#05`, `#16 ↔ #19`, `#18`) |
| `4. noyau_recul` | 43,83 / 46,80 | 278,0 / 305,2 | 4,07 / 4,49 | 4,36 / 4,86 | **Livret** : `+1` clause Parade `> Seuil` → Recul (cumul franc jusqu'à `2` parcelles avec `#01`) ; **Cartes** : `6` réécrites |
| `5. noyau_ibijau` | 43,70 / 46,79 | 277,9 / 305,3 | 4,07 / 4,46 | 4,35 / 4,81 | **Livret** : `0` règle ajoutée ; **Cartes** : `7` réécrites (noyau `6` + `#12` à `2` Glissements) |
| `6. noyau_ins2` | 43,71 / 46,63 | 275,1 / 302,6 | 4,06 / 4,48 | 4,35 / 4,85 | **Livret** : mise en place Insectes à `2` pions posés (`3` en réserve) ; **Cartes** : `6` réécrites |
| `7. complet_epure` | 43,69 / 46,70 | 275,2 / 302,8 | 4,06 / 4,46 | 4,35 / 4,80 | **Livret** : mise en place Insectes à `2` pions (`0` règle de Combat ajoutée) ; **Cartes** : `7` réécrites (`#01, #03, #05, #12, #16, #18, #19`) |
| `8. complet_recul` | 43,81 / 46,81 | 277,5 / 303,5 | 4,06 / 4,45 | 4,35 / 4,80 | **Livret** : mise en place Insectes à `2` pions + clause Parade `> Seuil` → Recul ; **Cartes** : `7` réécrites |

**Constats factuels (Tableau 2.2) :**
- **Charge par tour stable ou en légère baisse :** le noyau réduit légèrement les manipulations physiques **par tour** (`44,11 → 43,69..43,72` sur `B4`, `46,99 → 46,63..46,79` sur `B3`) ainsi que les **arrêts BGA par tour** (`4,13 → 4,06..4,07` sur `B4`, `4,63 → 4,45..4,49` sur `B3`, et à 6 joueurs `4,44 → 4,35` sur `B4`, `4,97 → 4,80..4,86` sur `B3` grâce à la disparition de toute pause liée à l'ancien `#05` et au maintien de `0` arrêt supplémentaire sur `#12` à `2` Glissements). L'augmentation des manipulations **par partie** chez `B4` (`257,3 → 275,1..278,0`) provient uniquement de l'allongement moyen des parties (`5,83 → 6,30..6,36` tours).
- **Coût physique et éditorial propre à `parade_super_recul` :** ajouter `parade_super_recul` au noyau ou au bouquet complet n'ajoute aucun arrêt BGA (`+0,00` arrêt/tour) et seulement `+0,11` à `+0,12` manipulation physique par tour, mais introduit une règle conditionnelle supplémentaire dans le livret au Pas de Parade (`défense > Seuil`), là où `3. noyau` et `7. complet_epure` laissent la règle de Combat du livret inchangée.

---

## 3. Équilibre des 6 Peuples : Survie des rayons (`/ 11`) & Poids coopératif Shapley (`apport`)

### 3.1 Tableau 3.1 — Survie finale du rayon par Peuple (`/ 11` arbres debout)

Repère cible examiné : **`rayon ≥ 5,80 / 11`** pour chaque Peuple.

#### `B4_EXPERT` (8 profils)

| Profil | Mammifères | Reptiles | Oiseaux | Humains | Entités | Insectes | Écart max−min | Peuples `≥ 5,8 / 11` |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | :---: |
| `1. socle` | 7,28 | 7,73 | 5,18 | 6,13 | 7,42 | 5,25 | 2,55 | 4 / 6 |
| `2. recul_seul` | 7,27 | 7,47 | 5,00 | 5,90 | 7,24 | 5,14 | 2,47 | 4 / 6 |
| `3. noyau` | 7,30 | 7,32 | 4,90 | 5,51 | 7,01 | 4,91 | 2,42 | 3 / 6 |
| `4. noyau_recul` | 7,36 | 7,44 | 4,99 | 5,60 | 6,96 | 5,10 | 2,45 | 3 / 6 |
| `5. noyau_ibijau` | 7,29 | 7,30 | 4,87 | 5,52 | 6,99 | 4,93 | 2,43 | 3 / 6 |
| `6. noyau_ins2` | 7,36 | 7,37 | 4,90 | 5,60 | 7,03 | 5,21 | 2,47 | 3 / 6 |
| `7. complet_epure` | 7,34 | 7,36 | 4,90 | 5,61 | 7,00 | 5,20 | 2,46 | 3 / 6 |
| `8. complet_recul` | 7,41 | 7,43 | 4,98 | 5,65 | 6,98 | 5,41 | 2,45 | 3 / 6 |

#### `B3_ATTENTIF` (8 profils)

| Profil | Mammifères | Reptiles | Oiseaux | Humains | Entités | Insectes | Écart max−min | Peuples `≥ 5,8 / 11` |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | :---: |
| `1. socle` | 6,52 | 7,60 | 5,42 | 6,02 | 6,99 | 5,50 | 2,18 | 4 / 6 |
| `2. recul_seul` | 6,36 | 7,55 | 5,44 | 6,02 | 6,89 | 5,56 | 2,11 | 4 / 6 |
| `3. noyau` | 6,33 | 7,46 | 5,20 | 5,61 | 6,60 | 5,27 | 2,26 | 3 / 6 |
| `4. noyau_recul` | 6,37 | 7,46 | 5,23 | 5,60 | 6,62 | 5,30 | 2,23 | 3 / 6 |
| `5. noyau_ibijau` | 6,25 | 7,30 | 4,96 | 5,46 | 6,50 | 5,12 | 2,34 | 3 / 6 |
| `6. noyau_ins2` | 6,35 | 7,42 | 5,22 | 5,61 | 6,59 | 5,52 | 2,20 | 3 / 6 |
| `7. complet_epure` | 6,29 | 7,28 | 4,97 | 5,45 | 6,50 | 5,38 | 2,31 | 3 / 6 |
| `8. complet_recul` | 6,33 | 7,30 | 5,01 | 5,46 | 6,49 | 5,45 | 2,29 | 3 / 6 |

**Mise en regard avec le repère `≥ 5,80 / 11` :**
- Sur `1. socle`, `4 / 6` Peuples dépassent `5,80 / 11` (`Reptiles`, `Entités`, `Mammifères`, `Humains`), tandis qu'**Oiseaux** (`5,18` `B4` / `5,42` `B3`) et **Insectes** (`5,25` `B4` / `5,50` `B3`) se situent déjà sous ce seuil.
- Sur les profils à noyau (`#3` à `#8`), l'écart `max − min` entre Peuples se **resserre légèrement chez `B4_EXPERT`** (`2,42` à `2,47` contre `2,55` sur `socle`) grâce au maintien ou à la hausse des **Mammifères** (`7,28 → 7,29..7,41`) combiné au recul modéré des **Reptiles** (`7,73 → 7,30..7,44`) et des **Entités** (`7,42 → 6,96..7,03`). En revanche, l'allongement moyen d'un demi-tour vers le Tour 7 abaisse la survie brute des **Humains** sous `5,80` (`6,13 → 5,51..5,65` sur `B4`, `6,02 → 5,45..5,61` sur `B3`), portant à **3** le nombre de Peuples sous `5,80 / 11` (`Oiseaux`, `Insectes`, `Humains`).
- Parmi les leviers testés par-dessus le noyau, **`insectes_depart_2`** est celui qui redresse le plus le rayon des **Insectes** (`+0,30` chez `B4` de `4,91` à `5,21` ; `+0,25` chez `B3` de `5,27` à `5,52`), et son cumul avec `parade_super_recul` (`8. complet_recul`) porte les Insectes à `5,41` (`B4`) et `5,45` (`B3`), au-dessus de leur niveau du socle chez `B4` (`+0,16`), tout en restant à `0,39` arbre du repère `5,80`. Les **Oiseaux** demeurent le rayon le plus exposé sur les 8 profils (`4,87` à `5,18` chez `B4`, `4,96` à `5,44` chez `B3`).

### 3.2 Tableau 3.2 — Poids coopératif Shapley des 6 Peuples (`5` tirs `d3b-apport-*`)

Chaque tir `apport` évalue toutes les coalitions mixtes `fort / neutre` (`192` blocs = `6 624` parties pour `B4_EXPERT / B1_DEBUTANT` ; `384` blocs = `13 248` parties pour `B3_ATTENTIF / B2_FAMILIAL`). Les poids en **gras** appartiennent au couloir cible **`[0,75 ; 1,35]`** (`1,00` = part équitable).

> **Note importante sur les colonnes *Rappel D2ter* :** les valeurs rappelées de [`ESSAI_REVES_D2TER.md`](ESSAI_REVES_D2TER.md) (section `5.2`) ont été mesurées sur un **socle antérieur différent** (`parade_maintien=False` avec retour des Défenseurs en main après Parade, et zone d'Oubli modulée `1..5` / `1..4` à 2 Oniriques au lieu de `1..5` fixe sur `main`). Elles constituent un repère historique indicatif et non un écart à socle constant.

| Peuple | Noyau épuré (`B4/B1`) : Poids — Gain [IC95] | Complet épuré (`B4/B1`) : Poids — Gain [IC95] | Complet + Recul (`B4/B1`) : Poids — Gain [IC95] | *Rappel D2ter (`B4/B1`)* | Noyau épuré (`B3/B2`) : Poids — Gain [IC95] | Complet épuré (`B3/B2`) : Poids — Gain [IC95] | *Rappel D2ter (`B3/B2`)* |
| --- | --- | --- | --- | :---: | --- | --- | :---: |
| **Mammifères** | 0,44 — +1,08 [+0,73 ; +1,42] | 0,43 — +1,10 [+0,75 ; +1,45] | 0,44 — +1,15 [+0,79 ; +1,52] | *0,53* | 0,67 — +1,52 [+1,22 ; +1,83] | 0,62 — +1,31 [+0,99 ; +1,63] | *0,73* |
| **Reptiles** | 1,48 — +3,78 [+3,36 ; +4,21] | 1,47 — +3,76 [+3,32 ; +4,19] | 1,45 — +3,84 [+3,41 ; +4,27] | *1,38* | **1,12** — +2,78 [+2,45 ; +3,11] | **1,10** — +2,51 [+2,19 ; +2,83] | *1,09* |
| **Oiseaux** | 0,38 — +0,91 [+0,58 ; +1,24] | 0,40 — +0,99 [+0,63 ; +1,34] | 0,45 — +1,16 [+0,81 ; +1,52] | *0,57* | **0,77** — +1,84 [+1,57 ; +2,11] | **0,76** — +1,66 [+1,38 ; +1,93] | *0,80* |
| **Humains** | 2,25 — +5,96 [+5,28 ; +6,65] | 2,22 — +6,17 [+5,47 ; +6,87] | 2,16 — +6,15 [+5,47 ; +6,84] | *1,90* | 1,48 — +3,75 [+3,30 ; +4,20] | 1,56 — +3,70 [+3,26 ; +4,15] | *1,42* |
| **Entités** | 0,70 — +1,83 [+1,43 ; +2,23] | 0,70 — +1,89 [+1,50 ; +2,29] | 0,66 — +1,85 [+1,44 ; +2,26] | *0,86* | **0,95** — +2,23 [+1,95 ; +2,51] | **1,02** — +2,15 [+1,87 ; +2,42] | *0,89* |
| **Insectes** | 0,62 — +1,46 [+1,09 ; +1,82] | 0,64 — +1,58 [+1,20 ; +1,96] | 0,72 — +1,83 [+1,45 ; +2,20] | *0,69* | **0,96** — +2,29 [+2,01 ; +2,58] | **0,88** — +2,01 [+1,73 ; +2,29] | *1,05* |

#### Paramètres globaux des coalitions, interactions de voisinage & pouvoirs propres des tuiles

| Tir `apport` | Couple (`fort / neutre`) | Blocs (parties) | Toute forte / Toute neutre (% forêt) | Gain total à partager [IC95] | Interaction voisins [IC95] | Pouvoirs propres établis (arbres [IC95]) | Couloir `[0,75 ; 1,35]` |
| --- | --- | ---: | :---: | --- | --- | --- | :---: |
| `tir/d3b-apport-noyau-b4` | `B4_EXPERT` / `B1_DEBUTANT` | 192 (6 624) | 62,7 % / 39,9 % | +11,28 [+10,23 ; +12,33] | +0,19 [−0,02 ; +0,39] | Humains +2,90 [+2,02 ; +3,77], Entités +0,95 [+0,43 ; +1,47], Insectes −2,12 [−3,14 ; −1,10] | 0 / 6 |
| `tir/d3b-apport-noyau-b3` | `B3_ATTENTIF` / `B2_FAMILIAL` | 384 (13 248) | 62,9 % / 41,6 % | +10,80 [+10,05 ; +11,56] | −1,15 [−1,31 ; −0,99] | Humains +2,58 [+2,03 ; +3,13], Entités +0,52 [+0,26 ; +0,77], Insectes +0,81 [+0,25 ; +1,37] | 4 / 6 |
| `tir/d3b-apport-complet-b4` | `B4_EXPERT` / `B1_DEBUTANT` | 192 (6 624) | 63,8 % / 40,3 % | +11,63 [+10,55 ; +12,71] | +0,27 [+0,07 ; +0,48] | Humains +3,11 [+2,20 ; +4,02], Entités +0,84 [+0,31 ; +1,37], Insectes −1,62 [−2,74 ; −0,51] | 0 / 6 |
| `tir/d3b-apport-complet-b3` | `B3_ATTENTIF` / `B2_FAMILIAL` | 384 (13 248) | 61,9 % / 42,1 % | +10,00 [+9,27 ; +10,73] | −1,23 [−1,39 ; −1,07] | Oiseaux −0,86 [−1,36 ; −0,36], Humains +2,60 [+2,05 ; +3,14], Entités +0,47 [+0,22 ; +0,72], Insectes +0,84 [+0,25 ; +1,43] | 4 / 6 |
| `tir/d3b-apport-recul-b4` | `B4_EXPERT` / `B1_DEBUTANT` | 192 (6 624) | 65,2 % / 41,1 % | +12,00 [+10,86 ; +13,14] | +0,35 [+0,14 ; +0,56] | Humains +3,49 [+2,58 ; +4,39], Entités +0,83 [+0,29 ; +1,36], Insectes −1,41 [−2,48 ; −0,34] | 0 / 6 |

**Lecture face au couloir cible `[0,75 ; 1,35]` :**
- **Sous `B3_ATTENTIF / B2_FAMILIAL` (`noyau` et `complet_epure`), `4 / 6` Peuples se situent dans `[0,75 ; 1,35]` :** `Reptiles` (`1,12` puis `1,10`), `Insectes` (`0,96` puis `0,88`), `Entités` (`0,95` puis `1,02`) et `Oiseaux` (`0,77` puis `0,76`, juste au-dessus du plancher `0,75`). Deux Peuples restent hors couloir : les **Humains** au-dessus (`1,48` puis `1,56`, portés par un pouvoir propre de leurs tuiles de `+2,58` à `+2,60` arbres) et les **Mammifères** en dessous (`0,67` puis `0,62`).
- **Sous `B4_EXPERT / B1_DEBUTANT` (`noyau`, `complet_epure` et `complet_recul`), `0 / 6` Peuple ne figure dans `[0,75 ; 1,35]` :** la hiérarchie coopérative entre un expert et un débutant reste fortement polarisée entre, d'un côté, les **Humains** (`2,25` → `2,22` → `2,16`, gain `+5,96` à `+6,17` arbres) et les **Reptiles** (`1,48` → `1,47` → `1,45`, gain `+3,76` à `+3,84` arbres via les Pièges d'Accalmie et `#01`), et de l'autre côté les **Entités** (`0,70 / 0,70 / 0,66`), les **Insectes** (`0,62 → 0,64 → 0,72`), les **Mammifères** (`0,44 / 0,43 / 0,44`) et les **Oiseaux** (`0,38 → 0,40 → 0,45`).
- **Effet différentiel des options sur les poids `B4/B1` :** le passage de `noyau` à `complet_epure` puis `complet_recul` resserre légèrement l'écart extrême (`Humains` redescend de `2,25` à `2,16`, tandis qu'`Insectes` remonte de `0,62` à `0,72`, à `0,03` du plancher `0,75`, et `Oiseaux` de `0,38` à `0,45`). Noter également sur `B4/B1` que la contribution propre « pouvoirs de ses tuiles » des **Insectes** est négative (`−2,12` sur `noyau`, ramenée à `−1,62` sur `complet_epure` et `−1,41` sur `complet_recul`), alors qu'elle est positive chez `B3/B2` (`+0,81` et `+0,84`) : face à des coéquipiers `B1_DEBUTANT`, l'investissement de `B4` dans les Nids se substitue en partie à la défense directe en forêt, tandis que l'apport global du joueur Insectes (`+1,46` à `+1,83` arbre) reste significativement positif.

---

## 4. Duels principaux `comparer --robuste` (Mission 4A-A, 4 tirs à 6 cellules)

Protocole commun : `197` tables éligibles (`3` à `6` joueurs, `NORMAL` et `DIFFICILE`), précision cible `0,25` arbre, plafond `1 536` paires CRN par cellule, seuil d'intérêt `1,0` arbre. Écart = `variante − référence` au score officiel ; les colonnes `Éveil %`, `Sommeil %` et `Double %` indiquent `référence → variante`.

### 4.1 `parade_super_recul=true` seul contre socle (`tir/d3b-recul-seul`, 11 136 parties)

| Bot / objectif | Écart [IC95] (arbres) | Réf. | Fins ant. (Δ pts) | Éveil % | Sommeil % | Double % | Paires | Verdict |
| --- | --- | ---: | ---: | :---: | :---: | :---: | ---: | --- |
| `B4_EXPERT` / sans bonus | +0,22 [−0,02 ; +0,46] | 31,28 | 20,12 % (−2,4) | 0,20 → 0,13 | 19,92 → 17,58 | 0,00 → 0,00 | 1 536 | `NEGLIGEABLE` (PRECISION_ATTEINTE) |
| `B4_EXPERT` / avec bonus | −0,65 [−0,94 ; −0,36] | 33,12 | 43,10 % (−8,3) | 9,51 → 7,81 | 33,27 → 26,63 | 0,33 → 0,33 | 1 536 | `NEGLIGEABLE` (PLAFOND_DE_PAIRES) |
| `B4_EXPERT` / prioritaire | −0,17 [−0,41 ; +0,08] | 34,29 | 50,72 % (−4,1) | 9,31 → 7,55 | 40,62 → 37,83 | 0,78 → 1,24 | 1 536 | `NEGLIGEABLE` (PRECISION_ATTEINTE) |
| `B3_ATTENTIF` / sans bonus | +0,17 [−0,04 ; +0,38] | 32,52 | 20,31 % (+1,6) | 0,00 → 0,00 | 20,31 → 21,88 | 0,00 → 0,00 | 192 | `NEGLIGEABLE` (PRECISION_ATTEINTE) |
| `B3_ATTENTIF` / avec bonus | −0,02 [−0,23 ; +0,19] | 32,53 | 21,35 % (−0,5) | 1,04 → 0,78 | 20,31 → 20,05 | 0,00 → 0,00 | 384 | `NEGLIGEABLE` (PRECISION_ATTEINTE) |
| `B3_ATTENTIF` / prioritaire | −0,05 [−0,29 ; +0,18] | 32,26 | 34,38 % (−0,8) | 9,90 → 9,11 | 24,48 → 24,48 | 0,00 → 0,00 | 384 | `NEGLIGEABLE` (PRECISION_ATTEINTE) |

Robustesse : **`ROBUSTE`** (6 cellule(s), heuristique, recherche).

L'effet propre de `parade_super_recul` seul sur le socle est `NEGLIGEABLE` sur les 6 cellules : légèrement positif en conservation pure (`+0,22` `B4`, `+0,17` `B3` ; score prolongé au Tour 7 : `+0,37` `B4`, `+0,08` `B3`), quasi nul sur `B3_ATTENTIF` avec bonus (`−0,02`), et à `−0,65` sur `B4_EXPERT` avec bonus en raison d'un recul de `−8,3` pts des fins anticipées (`Sommeil` `33,27 → 26,63 %`).

### 4.2 Noyau des remparts (5 drapeaux, voie épurée) contre socle (`tir/d3b-noyau-epure`, 18 432 parties)

| Bot / objectif | Écart [IC95] (arbres) | Réf. | Fins ant. (Δ pts) | Éveil % | Sommeil % | Double % | Paires | Verdict |
| --- | --- | ---: | ---: | :---: | :---: | :---: | ---: | --- |
| `B4_EXPERT` / sans bonus | −0,07 [−0,35 ; +0,22] | 31,28 | 20,12 % (−0,1) | 0,20 → 0,00 | 19,92 → 19,99 | 0,00 → 0,00 | 1 536 | `NEGLIGEABLE` (PLAFOND_DE_PAIRES) |
| `B4_EXPERT` / avec bonus | −1,93 [−2,26 ; −1,61] | 33,12 | 43,10 % (−19,0) | 9,51 → 4,43 | 33,27 → 19,40 | 0,33 → 0,26 | 1 536 | `EFFET_NEGATIF` (PLAFOND_DE_PAIRES) |
| `B4_EXPERT` / prioritaire | −2,03 [−2,36 ; −1,71] | 34,29 | 50,72 % (−14,4) | 9,31 → 10,03 | 40,62 → 25,78 | 0,78 → 0,52 | 1 536 | `EFFET_NEGATIF` (PLAFOND_DE_PAIRES) |
| `B3_ATTENTIF` / sans bonus | −1,16 [−1,38 ; −0,94] | 33,37 | 27,93 % (−4,0) | 0,00 → 0,00 | 27,93 → 23,89 | 0,00 → 0,00 | 1 536 | `EFFET_NEGATIF` (PRECISION_ATTEINTE) |
| `B3_ATTENTIF` / avec bonus | −0,99 [−1,21 ; −0,76] | 32,94 | 23,63 % (−3,2) | 0,39 → 0,26 | 23,24 → 20,12 | 0,00 → 0,07 | 1 536 | `EFFET_NEGATIF` (PRECISION_ATTEINTE) |
| `B3_ATTENTIF` / prioritaire | −0,68 [−0,91 ; −0,46] | 32,55 | 34,77 % (−8,3) | 8,40 → 2,41 | 26,04 → 23,70 | 0,33 → 0,33 | 1 536 | `NEGLIGEABLE` (PRECISION_ATTEINTE) |

Robustesse : **`DEPEND_DU_BOT_OU_DE_L_OBJECTIF`** (6 cellule(s), heuristique, recherche).

Le contraste entre objectifs chez `B4_EXPERT` éclaire directement la mécanique du noyau : **sans bonus de fin anticipée (`CONSERVATION_PURE`), le noyau est strictement neutre (`−0,07 [−0,35 ; +0,22]`, score Tour 7 `−0,02`)**, alors qu'avec bonus (`EQUILIBRE`) ou priorité au Triomphe (`TRIOMPHE_PRIORITAIRE`), la chute de `−19,0` pts et `−14,4` pts des fins anticipées (`Sommeil` `33,27 → 19,40 %` et `40,62 → 25,78 %`) creuse un écart officiel de `−1,93` et `−2,03` arbres. Chez `B3_ATTENTIF`, la baisse est plus modérée (`−0,68` à `−1,16` arbre, score Tour 7 `−0,31` à `−0,87`).

### 4.3 Duel direct : ajout de `parade_super_recul=true` par-dessus le noyau (`tir/d3b-noyau-vs-recul`, 8 640 parties)

Référence = `noyau` (5 drapeaux) ; Variante = `noyau` + `parade_super_recul=true`. Les deux bras activant `has_v3b_options(cfg)`, ce duel mesure **sans aucun changement de branchement heuristique** l'effet mécanique pur du recul sur Super-Parade une fois le noyau en place :

| Bot / objectif | Écart [IC95] (arbres) | Réf. | Fins ant. (Δ pts) | Éveil % | Sommeil % | Double % | Paires | Verdict |
| --- | --- | ---: | ---: | :---: | :---: | :---: | ---: | --- |
| `B4_EXPERT` / sans bonus | +0,62 [+0,38 ; +0,86] | 31,07 | 19,40 % (+1,7) | 0,00 → 0,00 | 19,40 → 21,09 | 0,00 → 0,00 | 768 | `NEGLIGEABLE` (PRECISION_ATTEINTE) |
| `B4_EXPERT` / avec bonus | +0,61 [+0,41 ; +0,81] | 31,18 | 24,09 % (+0,8) | 4,43 → 3,91 | 19,40 → 20,90 | 0,26 → 0,13 | 1 536 | `NEGLIGEABLE` (PRECISION_ATTEINTE) |
| `B4_EXPERT` / prioritaire | +0,32 [+0,11 ; +0,53] | 32,26 | 36,33 % (+1,0) | 10,03 → 11,20 | 25,78 → 25,46 | 0,52 → 0,65 | 1 536 | `NEGLIGEABLE` (PRECISION_ATTEINTE) |
| `B3_ATTENTIF` / sans bonus | +0,02 [−0,17 ; +0,20] | 31,95 | 19,79 % (+0,5) | 0,00 → 0,00 | 19,79 → 20,31 | 0,00 → 0,00 | 192 | `NEGLIGEABLE` (PRECISION_ATTEINTE) |
| `B3_ATTENTIF` / avec bonus | −0,07 [−0,22 ; +0,07] | 32,25 | 17,71 % (+0,0) | 1,04 → 1,04 | 16,67 → 16,67 | 0,00 → 0,00 | 96 | `NEGLIGEABLE` (PRECISION_ATTEINTE) |
| `B3_ATTENTIF` / prioritaire | +0,08 [−0,11 ; +0,27] | 31,56 | 20,83 % (+0,5) | 3,12 → 3,12 | 17,71 → 18,23 | 0,00 → 0,00 | 192 | `NEGLIGEABLE` (PRECISION_ATTEINTE) |

Robustesse : **`ROBUSTE`** (6 cellule(s), heuristique, recherche).

Les **6 cellules concluent `NEGLIGEABLE` (`ROBUSTE`)** : `B4_EXPERT` exploite le cumul franc avec `#01 Le Caïman noir` et la mise à distance du Cœur pour gagner **`+0,32` à `+0,62` arbre** (toujours sous le seuil d'`1,0` arbre, avec `+0,9` à `+1,7` pt de fins anticipées), tandis que `B3_ATTENTIF` est insensible à la règle (`−0,07` à `+0,08` arbre, arrêt dès `96` à `192` paires par précision atteinte).

### 4.4 Bouquet complet épuré (`noyau` + `ibijau_double_glisse` + `insectes_depart_2`) contre socle (`tir/d3b-complet-epure`, 18 432 parties)

| Bot / objectif | Écart [IC95] (arbres) | Réf. | Fins ant. (Δ pts) | Éveil % | Sommeil % | Double % | Paires | Verdict |
| --- | --- | ---: | ---: | :---: | :---: | :---: | ---: | --- |
| `B4_EXPERT` / sans bonus | +0,26 [−0,04 ; +0,55] | 31,28 | 20,12 % (+0,7) | 0,20 → 0,00 | 19,92 → 20,83 | 0,00 → 0,00 | 1 536 | `NEGLIGEABLE` (PLAFOND_DE_PAIRES) |
| `B4_EXPERT` / avec bonus | −1,52 [−1,85 ; −1,18] | 33,12 | 43,10 % (−17,2) | 9,51 → 4,30 | 33,27 → 21,42 | 0,33 → 0,20 | 1 536 | `EFFET_NEGATIF` (PLAFOND_DE_PAIRES) |
| `B4_EXPERT` / prioritaire | −1,64 [−1,98 ; −1,30] | 34,29 | 50,72 % (−12,9) | 9,31 → 10,48 | 40,62 → 26,95 | 0,78 → 0,39 | 1 536 | `EFFET_NEGATIF` (PLAFOND_DE_PAIRES) |
| `B3_ATTENTIF` / sans bonus | −1,56 [−1,82 ; −1,30] | 33,37 | 27,93 % (−4,1) | 0,00 → 0,00 | 27,93 → 23,83 | 0,00 → 0,00 | 1 536 | `EFFET_NEGATIF` (PLAFOND_DE_PAIRES) |
| `B3_ATTENTIF` / avec bonus | −1,37 [−1,62 ; −1,12] | 32,94 | 23,63 % (−3,1) | 0,39 → 0,39 | 23,24 → 20,12 | 0,00 → 0,07 | 1 536 | `EFFET_NEGATIF` (PLAFOND_DE_PAIRES) |
| `B3_ATTENTIF` / prioritaire | −0,93 [−1,18 ; −0,69] | 32,55 | 34,77 % (−8,7) | 8,40 → 2,54 | 26,04 → 23,31 | 0,33 → 0,26 | 1 536 | `EFFET_NEGATIF` (PRECISION_ATTEINTE) |

Robustesse : **`DEPEND_DU_BOT_OU_DE_L_OBJECTIF`** (6 cellule(s), heuristique, recherche).

Par rapport à `d3b-noyau-epure`, l'ajout conjoint de `#12 L'Ibijau` (`×2` Glissements) et du départ à `2` Insectes **améliore les 3 cellules de `B4_EXPERT` d'environ `+0,33` à `+0,41` arbre** (`CONSERVATION_PURE` passe en territoire positif à `+0,26 [−0,04 ; +0,55]`, `EQUILIBRE` remonte de `−1,93` à `−1,52`), mais **dégrade les 3 cellules de `B3_ATTENTIF` de `−0,25` à `−0,40` arbre** (`EQUILIBRE` passant de `−0,99` à `−1,37`), sous l'effet de la sur-construction de `#12` par `B3` détaillée en section `5.6`.

---

## 5. Isolation brique par brique des tuiles du noyau, options complémentaires & contrôles (Mission 4A-B & 4B-C, 9 tirs)

### Synthèse condensée des 7 isolations (Mission 4A-B)

| Tir | Brique isolée | Réf. | Périmètre | `B4` sans bonus [IC95] | `B4` avec bonus [IC95] (Δ fins ant.) | `B3` avec bonus [IC95] (Δ fins ant.) | Robustesse (6 cell.) |
| --- | --- | :---: | --- | --- | --- | --- | --- |
| `tir/d3b-carte-01-caiman` | `caiman_recul` (`#01` Caïman noir) | `socle` | 64 tables avec `#01` | −0,37 [−0,65 ; −0,08] | −2,16 [−2,47 ; −1,84] (−18,4 pts) | −0,78 [−1,01 ; −0,56] (−3,3 pts) | `DEPEND_DU_BOT_OU_DE_L_OBJECTIF` |
| `tir/d3b-carte-03-atele` | `atele_coeur` (`#03` L'Atèle) | `socle` | 64 tables avec `#03` | −0,57 [−0,87 ; −0,27] | −2,10 [−2,42 ; −1,77] (−15,3 pts) | −1,69 [−1,93 ; −1,45] (−3,4 pts) | `DEPEND_DU_BOT_OU_DE_L_OBJECTIF` |
| `tir/d3b-carte-05-toucan` | `toucan_frein` (`#05` Toucan toco) | `socle` | 64 tables avec `#05` | −0,30 [−0,59 ; −0,02] | −1,80 [−2,11 ; −1,49] (−18,4 pts) | −0,48 [−0,69 ; −0,26] (−2,5 pts) | `DEPEND_DU_BOT_OU_DE_L_OBJECTIF` |
| `tir/d3b-carte-16-19-perm` | `permutation_16_19` (`#16 ↔ #19`) | `socle` | 197 tables (toutes) | +0,15 [−0,10 ; +0,41] | −1,09 [−1,38 ; −0,81] (−9,5 pts) | +0,05 [−0,15 ; +0,26] (−1,0 pts) | `DEPEND_DU_BOT_OU_DE_L_OBJECTIF` |
| `tir/d3b-carte-18-guepier` | `guepier_sur_place` (`#18` Guêpier) | `socle` | 64 tables avec `#18` | +0,95 [+0,66 ; +1,25] | −0,73 [−1,05 ; −0,40] (−12,0 pts) | +0,22 [−0,02 ; +0,45] (−0,3 pts) | `DEPEND_DU_BOT_OU_DE_L_OBJECTIF` |
| `tir/d3b-opt-12-ibijau` | `ibijau_double_glisse` (`#12` ×2 Gliss.) | `noyau` | 64 tables avec `#12` | −0,19 [−0,39 ; +0,01] | −0,07 [−0,24 ; +0,11] (−1,2 pts) | −2,20 [−2,44 ; −1,97] (−3,0 pts) | `DEPEND_DU_BOT_OU_DE_L_OBJECTIF` |
| `tir/d3b-opt-ins2` | `insectes_depart_2` (`2` Insectes départ) | `noyau` | 197 tables (toutes) | +0,19 [−0,01 ; +0,40] | +0,39 [+0,15 ; +0,62] (+1,6 pts) | +0,29 [+0,05 ; +0,54] (+0,5 pts) | `ROBUSTE` |

**Note de lecture essentielle sur la non-additivité des 5 briques face à `socle` :** sur `B4_EXPERT` avec bonus, l'addition naïve des 5 isolations contre `socle` vaudrait `−7,88` arbres (`−2,16 − 2,10 − 1,80 − 1,09 − 0,73`), alors que leur réunion dans `d3b-noyau-epure` ne vaut que **`−1,93` arbres** (soit moins que `#01` ou `#03` prise isolément). Outre le chevauchement des sous-ensembles de `64` tables, chaque duel unitaire contre `socle` fait franchir à `B4_EXPERT` le seuil `has_v3b_options(cfg)` (`False → True`), qui active une seule fois pour l'ensemble du Volet 3B la valorisation générique des auras de rempart et réduit d'environ `10` à `18` points la fréquence des fins anticipées. À l'inverse, les deux isolations mesurées **par-dessus `noyau`** (`d3b-opt-12-ibijau` et `d3b-opt-ins2`, où les deux bras ont déjà `has_v3b_options=True`) sont quasi additives (`−0,07` et `+0,39` sur `B4`, contre `+0,41` pour leur réunion `d3b-complet-epure − d3b-noyau-epure`).

### 5.1 Isolation `#01 Le Caïman noir` — Recul après tout Combat (`tir/d3b-carte-01-caiman`, 64 tables `#01`, 18 432 parties)

| Bot / objectif | Écart [IC95] (arbres) | Réf. | Fins ant. (Δ pts) | Éveil % | Sommeil % | Double % | Paires | Verdict |
| --- | --- | ---: | ---: | :---: | :---: | :---: | ---: | --- |
| `B4_EXPERT` / sans bonus | −0,37 [−0,65 ; −0,08] | 31,71 | 19,34 % (−1,2) | 0,00 → 0,00 | 19,34 → 18,16 | 0,00 → 0,00 | 1 536 | `NEGLIGEABLE` (PLAFOND_DE_PAIRES) |
| `B4_EXPERT` / avec bonus | −2,16 [−2,47 ; −1,84] | 33,55 | 43,82 % (−18,4) | 11,13 → 7,03 | 32,36 → 18,23 | 0,33 → 0,13 | 1 536 | `EFFET_NEGATIF` (PLAFOND_DE_PAIRES) |
| `B4_EXPERT` / prioritaire | −1,26 [−1,57 ; −0,95] | 34,38 | 50,00 % (−8,6) | 10,29 → 12,63 | 39,39 → 28,19 | 0,33 → 0,59 | 1 536 | `EFFET_NEGATIF` (PLAFOND_DE_PAIRES) |
| `B3_ATTENTIF` / sans bonus | −0,87 [−1,08 ; −0,65] | 33,68 | 25,13 % (−1,4) | 0,00 → 0,00 | 25,13 → 23,76 | 0,00 → 0,00 | 1 536 | `EFFET_NEGATIF` (PRECISION_ATTEINTE) |
| `B3_ATTENTIF` / avec bonus | −0,78 [−1,01 ; −0,56] | 33,31 | 22,53 % (−3,3) | 1,69 → 0,72 | 20,70 → 18,49 | 0,13 → 0,00 | 1 536 | `EFFET_NEGATIF` (PRECISION_ATTEINTE) |
| `B3_ATTENTIF` / prioritaire | −0,65 [−0,88 ; −0,41] | 33,09 | 35,87 % (−6,9) | 11,46 → 6,32 | 24,28 → 22,27 | 0,13 → 0,39 | 1 536 | `NEGLIGEABLE` (PRECISION_ATTEINTE) |

Robustesse : **`DEPEND_DU_BOT_OU_DE_L_OBJECTIF`** (6 cellule(s), heuristique, recherche).

### 5.2 Isolation `#03 L'Atèle` — `+1` défense au Cœur défendu (`tir/d3b-carte-03-atele`, 64 tables `#03`, 18 432 parties)

| Bot / objectif | Écart [IC95] (arbres) | Réf. | Fins ant. (Δ pts) | Éveil % | Sommeil % | Double % | Paires | Verdict |
| --- | --- | ---: | ---: | :---: | :---: | :---: | ---: | --- |
| `B4_EXPERT` / sans bonus | −0,57 [−0,87 ; −0,27] | 30,74 | 15,76 % (+0,8) | 0,00 → 0,00 | 15,76 → 16,54 | 0,00 → 0,00 | 1 536 | `NEGLIGEABLE` (PLAFOND_DE_PAIRES) |
| `B4_EXPERT` / avec bonus | −2,10 [−2,42 ; −1,77] | 32,46 | 38,80 % (−15,3) | 9,51 → 6,51 | 29,10 → 16,67 | 0,20 → 0,33 | 1 536 | `EFFET_NEGATIF` (PLAFOND_DE_PAIRES) |
| `B4_EXPERT` / prioritaire | −1,39 [−1,70 ; −1,07] | 33,35 | 46,42 % (−9,5) | 10,68 → 11,07 | 35,03 → 25,33 | 0,72 → 0,52 | 1 536 | `EFFET_NEGATIF` (PLAFOND_DE_PAIRES) |
| `B3_ATTENTIF` / sans bonus | −1,92 [−2,15 ; −1,68] | 33,89 | 24,28 % (−3,1) | 0,00 → 0,00 | 24,28 → 21,16 | 0,00 → 0,00 | 1 536 | `EFFET_NEGATIF` (PRECISION_ATTEINTE) |
| `B3_ATTENTIF` / avec bonus | −1,69 [−1,93 ; −1,45] | 33,18 | 22,20 % (−3,4) | 1,89 → 0,52 | 20,18 → 18,16 | 0,13 → 0,13 | 1 536 | `EFFET_NEGATIF` (PRECISION_ATTEINTE) |
| `B3_ATTENTIF` / prioritaire | −0,91 [−1,17 ; −0,65] | 31,90 | 33,79 % (−10,0) | 11,91 → 4,23 | 21,09 → 19,21 | 0,78 → 0,39 | 1 536 | `EFFET_NEGATIF` (PLAFOND_DE_PAIRES) |

Robustesse : **`DEPEND_DU_BOT_OU_DE_L_OBJECTIF`** (6 cellule(s), heuristique, recherche).

`#03 L'Atèle` est la brique dont le coût unitaire est le plus marqué chez `B3_ATTENTIF` (`−1,69` avec bonus, `−1,92` sans bonus) : sur `socle`, `B3` ne construisait `#03` que dans `22,4 %` des parties (tuile redondante sous `parade_maintien=True`), contre `96,4 %` une fois dotée du bonus `+1` au Cœur, détournant `2` poses de Vague 2 par table ayant `#03` au détriment d'autres chantiers ou renforts immédiats.

### 5.3 Isolation `#05 Le Toucan toco` — Avance plafonnée à `1` parcelle (`tir/d3b-carte-05-toucan`, 64 tables `#05`, 18 432 parties)

| Bot / objectif | Écart [IC95] (arbres) | Réf. | Fins ant. (Δ pts) | Éveil % | Sommeil % | Double % | Paires | Verdict |
| --- | --- | ---: | ---: | :---: | :---: | :---: | ---: | --- |
| `B4_EXPERT` / sans bonus | −0,30 [−0,59 ; −0,02] | 31,93 | 17,84 % (+0,3) | 0,00 → 0,00 | 17,84 → 18,10 | 0,00 → 0,00 | 1 536 | `NEGLIGEABLE` (PLAFOND_DE_PAIRES) |
| `B4_EXPERT` / avec bonus | −1,80 [−2,11 ; −1,49] | 33,48 | 42,51 % (−18,4) | 12,37 → 6,05 | 29,88 → 18,10 | 0,26 → 0,00 | 1 536 | `EFFET_NEGATIF` (PLAFOND_DE_PAIRES) |
| `B4_EXPERT` / prioritaire | −1,70 [−2,03 ; −1,37] | 34,33 | 47,85 % (−12,0) | 9,96 → 10,68 | 37,43 → 24,80 | 0,46 → 0,39 | 1 536 | `EFFET_NEGATIF` (PLAFOND_DE_PAIRES) |
| `B3_ATTENTIF` / sans bonus | −0,50 [−0,71 ; −0,29] | 34,01 | 22,92 % (−1,3) | 0,00 → 0,00 | 22,92 → 21,61 | 0,00 → 0,00 | 1 536 | `NEGLIGEABLE` (PRECISION_ATTEINTE) |
| `B3_ATTENTIF` / avec bonus | −0,48 [−0,69 ; −0,26] | 33,56 | 21,55 % (−2,5) | 1,76 → 0,52 | 19,79 → 18,55 | 0,00 → 0,00 | 1 536 | `NEGLIGEABLE` (PRECISION_ATTEINTE) |
| `B3_ATTENTIF` / prioritaire | −0,20 [−0,44 ; +0,04] | 32,65 | 36,59 % (−7,7) | 15,17 → 8,92 | 21,09 → 19,73 | 0,33 → 0,26 | 1 536 | `NEGLIGEABLE` (PRECISION_ATTEINTE) |

Robustesse : **`DEPEND_DU_BOT_OU_DE_L_OBJECTIF`** (6 cellule(s), heuristique, recherche).

Le remplacement de l'Étouffement gratuit sur dé écarté par le frein continu d'Avance (*Au loin* limité à `1` parcelle) reste `NEGLIGEABLE` sur les 3 objectifs de `B3_ATTENTIF` (`−0,20` à `−0,50` arbre) ainsi qu'en conservation pure chez `B4_EXPERT` (`−0,30`).

### 5.4 Isolation permutation `#16 La Termitière-Cathédrale` ↔ `#19 La Ruche des Mélipones` (`tir/d3b-carte-16-19-perm`, 197 tables, 11 520 parties)

| Bot / objectif | Écart [IC95] (arbres) | Réf. | Fins ant. (Δ pts) | Éveil % | Sommeil % | Double % | Paires | Verdict |
| --- | --- | ---: | ---: | :---: | :---: | :---: | ---: | --- |
| `B4_EXPERT` / sans bonus | +0,15 [−0,10 ; +0,41] | 31,28 | 20,12 % (+1,7) | 0,20 → 0,13 | 19,92 → 21,68 | 0,00 → 0,00 | 1 536 | `NEGLIGEABLE` (PLAFOND_DE_PAIRES) |
| `B4_EXPERT` / avec bonus | −1,09 [−1,38 ; −0,81] | 33,12 | 43,10 % (−9,5) | 9,51 → 6,45 | 33,27 → 27,02 | 0,33 → 0,13 | 1 536 | `EFFET_NEGATIF` (PLAFOND_DE_PAIRES) |
| `B4_EXPERT` / prioritaire | −0,60 [−0,86 ; −0,33] | 34,29 | 50,72 % (−5,0) | 9,31 → 9,11 | 40,62 → 35,94 | 0,78 → 0,65 | 1 536 | `NEGLIGEABLE` (PLAFOND_DE_PAIRES) |
| `B3_ATTENTIF` / sans bonus | +0,07 [−0,15 ; +0,29] | 32,90 | 23,70 % (+0,0) | 0,00 → 0,00 | 23,70 → 23,70 | 0,00 → 0,00 | 384 | `NEGLIGEABLE` (PRECISION_ATTEINTE) |
| `B3_ATTENTIF` / avec bonus | +0,05 [−0,15 ; +0,26] | 32,53 | 21,35 % (−1,0) | 1,04 → 0,78 | 20,31 → 19,53 | 0,00 → 0,00 | 384 | `NEGLIGEABLE` (PRECISION_ATTEINTE) |
| `B3_ATTENTIF` / prioritaire | −0,19 [−0,44 ; +0,05] | 32,26 | 34,38 % (−4,4) | 9,90 → 6,51 | 24,48 → 23,44 | 0,00 → 0,00 | 384 | `NEGLIGEABLE` (PRECISION_ATTEINTE) |

Robustesse : **`DEPEND_DU_BOT_OU_DE_L_OBJECTIF`** (6 cellule(s), heuristique, recherche).

Sur les 197 tables, déplacer l'auto-enracinement Clairière de `#16` (`INSECTES ▸ MAMMIFERES`) vers `#19` (`INSECTES ▸ HUMAINS`) tout en donnant à `#16` le bonus `+1` défense (`Défenseur + Insecte`) est strictement neutre chez `B3_ATTENTIF` (`+0,07`, `+0,05`, `−0,19`, arrêt à `384` paires) et légèrement positif en conservation pure chez `B4_EXPERT` (`+0,15`), avec un recul de `−1,09` sur `B4` avec bonus lié à `−9,5` pts de fins anticipées.

### 5.5 Isolation `#18 Le Guêpier des Hautes Cimes` — *Sur place* `+0` Seuil sans condition d'Insecte (`tir/d3b-carte-18-guepier`, 64 tables `#18`, 12 288 parties)

| Bot / objectif | Écart [IC95] (arbres) | Réf. | Fins ant. (Δ pts) | Éveil % | Sommeil % | Double % | Paires | Verdict |
| --- | --- | ---: | ---: | :---: | :---: | :---: | ---: | --- |
| `B4_EXPERT` / sans bonus | +0,95 [+0,66 ; +1,25] | 29,45 | 11,33 % (+6,6) | 0,00 → 0,00 | 11,33 → 17,90 | 0,00 → 0,00 | 1 536 | `EFFET_POSITIF` (PLAFOND_DE_PAIRES) |
| `B4_EXPERT` / avec bonus | −0,73 [−1,05 ; −0,40] | 31,49 | 36,33 % (−12,0) | 13,15 → 4,62 | 22,92 → 19,40 | 0,26 → 0,33 | 1 536 | `EFFET_NEGATIF` (PLAFOND_DE_PAIRES) |
| `B4_EXPERT` / prioritaire | −2,07 [−2,40 ; −1,74] | 32,88 | 42,25 % (−14,6) | 11,98 → 8,46 | 29,82 → 19,08 | 0,46 → 0,13 | 1 536 | `EFFET_NEGATIF` (PLAFOND_DE_PAIRES) |
| `B3_ATTENTIF` / sans bonus | +0,21 [−0,02 ; +0,43] | 31,55 | 19,79 % (−0,5) | 0,00 → 0,00 | 19,79 → 19,27 | 0,00 → 0,00 | 384 | `NEGLIGEABLE` (PRECISION_ATTEINTE) |
| `B3_ATTENTIF` / avec bonus | +0,22 [−0,02 ; +0,45] | 31,48 | 18,49 % (−0,3) | 1,04 → 0,78 | 17,45 → 17,45 | 0,00 → 0,00 | 384 | `NEGLIGEABLE` (PRECISION_ATTEINTE) |
| `B3_ATTENTIF` / prioritaire | +0,06 [−0,16 ; +0,27] | 31,18 | 28,91 % (−4,3) | 10,16 → 5,47 | 18,75 → 19,14 | 0,00 → 0,00 | 768 | `NEGLIGEABLE` (PRECISION_ATTEINTE) |

Robustesse : **`DEPEND_DU_BOT_OU_DE_L_OBJECTIF`** (6 cellule(s), heuristique, recherche).

`#18 Le Guêpier` est la brique la plus porteuse en survie pure de la forêt : **`+0,95 [+0,66 ; +1,25]` arbre (`EFFET_POSITIF`)** sur `B4_EXPERT` sans bonus (avec `+6,6` pts de Sommeil naturel) et `+0,21` / `+0,22` (`NEGLIGEABLE`) chez `B3_ATTENTIF`, la suppression de la condition d'Insecte sécurisant en continu la frontière `INSECTES ▸ OISEAUX` face aux tactiques *Sur place*.

### 5.6 Option `#12 L'Ibijau` à `2` Glissements par-dessus le noyau (`tir/d3b-opt-12-ibijau`, 64 tables `#12`, 13 056 parties)

Référence = `noyau` ; Variante = `noyau` + `ibijau_double_glisse=true` (sur les 64 tables où siège `#12`) :

| Bot / objectif | Écart [IC95] (arbres) | Réf. | Fins ant. (Δ pts) | Éveil % | Sommeil % | Double % | Paires | Verdict |
| --- | --- | ---: | ---: | :---: | :---: | :---: | ---: | --- |
| `B4_EXPERT` / sans bonus | −0,19 [−0,39 ; +0,01] | 30,49 | 14,06 % (+0,0) | 0,00 → 0,00 | 14,06 → 14,06 | 0,00 → 0,00 | 768 | `NEGLIGEABLE` (PRECISION_ATTEINTE) |
| `B4_EXPERT` / avec bonus | −0,07 [−0,24 ; +0,11] | 30,71 | 19,79 % (−1,2) | 3,39 → 2,47 | 16,15 → 16,02 | 0,26 → 0,13 | 768 | `NEGLIGEABLE` (PRECISION_ATTEINTE) |
| `B4_EXPERT` / prioritaire | +0,04 [−0,21 ; +0,28] | 31,86 | 32,03 % (+0,8) | 8,85 → 9,11 | 22,92 → 22,40 | 0,26 → 1,30 | 384 | `NEGLIGEABLE` (PRECISION_ATTEINTE) |
| `B3_ATTENTIF` / sans bonus | −2,34 [−2,58 ; −2,10] | 32,11 | 22,59 % (−1,9) | 0,00 → 0,00 | 22,59 → 20,70 | 0,00 → 0,00 | 1 536 | `EFFET_NEGATIF` (PRECISION_ATTEINTE) |
| `B3_ATTENTIF` / avec bonus | −2,20 [−2,44 ; −1,97] | 31,59 | 17,84 % (−3,0) | 0,07 → 0,65 | 17,77 → 14,19 | 0,00 → 0,00 | 1 536 | `EFFET_NEGATIF` (PRECISION_ATTEINTE) |
| `B3_ATTENTIF` / prioritaire | −1,62 [−1,86 ; −1,39] | 31,35 | 23,76 % (−0,6) | 2,80 → 4,10 | 20,83 → 18,82 | 0,13 → 0,26 | 1 536 | `EFFET_NEGATIF` (PRECISION_ATTEINTE) |

Robustesse : **`DEPEND_DU_BOT_OU_DE_L_OBJECTIF`** (6 cellule(s), heuristique, recherche).

Divergence franche entre les deux familles de bots : `B4_EXPERT` ne bâtit `#12` qu'à bon escient (`18,5 %` sur le banc) et affiche un effet nul sur les 3 objectifs (`−0,19`, `−0,07`, `+0,04`, tous `NEGLIGEABLE`), tandis que `B3_ATTENTIF` la bâtit quasi systématiquement (`92,2 %`) et perd **`−1,62` à `−2,34` arbres** (`EFFET_NEGATIF` sur les 3 objectifs) en faisant sortir trop tôt ses Rêves de la zone d'Oubli `1..5`.

### 5.7 Contrôle `#12 L'Ibijau` (`×2` Glissements) sur les 37 tables sans les Humains (`tir/d3b-ibijau-sans-humains`, 960 parties)

Référence = `noyau` ; Variante = `noyau` + `ibijau_double_glisse=true`, restreint aux **37 tables sans `#21..#25` (sans Humains)** — périmètre où les Entités (ou l'absence d'Oniriques) privent la table du Tambour et des Rêves humains pour atteindre le *Sommeil du Patron* :

| Bot / objectif | Écart [IC95] (arbres) | Réf. | Fins ant. (Δ pts) | Éveil % | Sommeil % | Double % | Paires | Verdict |
| --- | --- | ---: | ---: | :---: | :---: | :---: | ---: | --- |
| `B4_EXPERT` / avec bonus | −0,12 [−0,29 ; +0,04] | 24,68 | 9,38 % (−1,0) | 8,33 → 7,29 | 1,04 → 1,04 | 0,00 → 0,00 | 96 | `NEGLIGEABLE` (PRECISION_ATTEINTE) |
| `B3_ATTENTIF` / avec bonus | −0,58 [−0,79 ; −0,37] | 25,86 | 0,26 % (+0,3) | 0,26 → 0,52 | 0,00 → 0,00 | 0,00 → 0,00 | 384 | `NEGLIGEABLE` (PRECISION_ATTEINTE) |

Robustesse : **`ROBUSTE`** (2 cellule(s), heuristique, recherche).

**Focus sur l'évolution du `% Sommeil` sans les Humains :** sur ces 37 tables (où `#12` n'est présente que lorsque Oiseaux et Entités sont voisins, soit un sous-ensemble des tables à 1 seul Onirique), doubler le Glissement de `#12` **ne débloque aucune hausse du *Sommeil du Patron*** : `% Sommeil` demeure exactement à **`1,04 % → 1,04 %`** chez `B4_EXPERT` (et **`0,00 % → 0,00 %`** chez `B3_ATTENTIF`), l'écart en arbres restant `NEGLIGEABLE` (`ROBUSTE`) sur les deux bots (`−0,12` `B4` dès `96` paires, `−0,58` `B3` en `384` paires). Sans les Humains ni le Tambour, la rareté des Rêves actifs en jeu — et non leur vitesse de traversée une fois construits — constitue le véritable goulot d'étranglement du *Sommeil*.

### 5.8 Option départ à `2` Insectes par-dessus le noyau (`tir/d3b-opt-ins2`, 197 tables, 5 760 parties)

Référence = `noyau` ; Variante = `noyau` + `insectes_depart_2=true` :

| Bot / objectif | Écart [IC95] (arbres) | Réf. | Fins ant. (Δ pts) | Éveil % | Sommeil % | Double % | Paires | Verdict |
| --- | --- | ---: | ---: | :---: | :---: | :---: | ---: | --- |
| `B4_EXPERT` / sans bonus | +0,19 [−0,01 ; +0,40] | 31,07 | 19,40 % (−0,1) | 0,00 → 0,00 | 19,40 → 19,27 | 0,00 → 0,00 | 768 | `NEGLIGEABLE` (PRECISION_ATTEINTE) |
| `B4_EXPERT` / avec bonus | +0,39 [+0,15 ; +0,62] | 31,05 | 22,66 % (+1,6) | 4,56 → 3,78 | 17,84 → 20,18 | 0,26 → 0,26 | 768 | `NEGLIGEABLE` (PRECISION_ATTEINTE) |
| `B4_EXPERT` / prioritaire | +0,43 [+0,20 ; +0,66] | 32,08 | 35,42 % (+2,5) | 10,68 → 11,85 | 24,09 → 25,13 | 0,65 → 0,91 | 768 | `NEGLIGEABLE` (PRECISION_ATTEINTE) |
| `B3_ATTENTIF` / sans bonus | +0,27 [+0,06 ; +0,49] | 31,95 | 19,79 % (+0,5) | 0,00 → 0,00 | 19,79 → 20,31 | 0,00 → 0,00 | 192 | `NEGLIGEABLE` (PRECISION_ATTEINTE) |
| `B3_ATTENTIF` / avec bonus | +0,29 [+0,05 ; +0,54] | 31,72 | 16,15 % (+0,5) | 1,56 → 1,04 | 14,58 → 15,62 | 0,00 → 0,00 | 192 | `NEGLIGEABLE` (PRECISION_ATTEINTE) |
| `B3_ATTENTIF` / prioritaire | +0,21 [+0,00 ; +0,42] | 31,56 | 20,83 % (+0,0) | 3,12 → 2,08 | 17,71 → 18,75 | 0,00 → 0,00 | 192 | `NEGLIGEABLE` (PRECISION_ATTEINTE) |

Robustesse : **`ROBUSTE`** (6 cellule(s), heuristique, recherche).

Seul levier complémentaire **uniformément positif sur les 6 cellules (`+0,19` à `+0,43` arbre, `6/6 NEGLIGEABLE`, `ROBUSTE`)**, avec une légère hausse du `% Sommeil` (`+1,0` à `+2,3` pts sur `EQUILIBRE`) et aucun effet secondaire défavorable sur `B3_ATTENTIF`.

### 5.9 Contrôle sans convention d'appariement sur le bouquet complet épuré (`tir/d3b-sans-appariement`, 6 144 parties)

Référence = `socle` (`main`) ; Variante = `complet_epure` (`noyau` + `ibijau_double_glisse` + `insectes_depart_2`), évalué sur les témoins **`B4_SANS_APPARIEMENT`** et **`B3_SANS_APPARIEMENT`** (objectif `EQUILIBRE` avec bonus) :

| Bot / objectif | Écart [IC95] (arbres) | Réf. | Fins ant. (Δ pts) | Éveil % | Sommeil % | Double % | Paires | Verdict |
| --- | --- | ---: | ---: | :---: | :---: | :---: | ---: | --- |
| `B4_SANS_APPARIEMENT` / avec bonus | +0,71 [+0,52 ; +0,90] | 29,65 | 20,31 % (+0,0) | 0,91 → 0,65 | 19,27 → 19,53 | 0,13 → 0,13 | 1 536 | `NEGLIGEABLE` (PRECISION_ATTEINTE) |
| `B3_SANS_APPARIEMENT` / avec bonus | −1,43 [−1,68 ; −1,18] | 32,92 | 24,41 % (−3,8) | 0,46 → 0,26 | 23,96 → 20,31 | 0,00 → 0,00 | 1 536 | `EFFET_NEGATIF` (PLAFOND_DE_PAIRES) |

Robustesse : **`DEPEND_DU_BOT_OU_DE_L_OBJECTIF`** (2 cellule(s), heuristique, recherche).

**Mise en regard avec le jeu avec convention d'appariement (`d3b-complet-epure` / `banc-d3b`) :**
- Chez **`B3_SANS_APPARIEMENT`**, l'écart (`−1,43 [−1,68 ; −1,18]`) est pratiquement identique à celui de `B3_ATTENTIF` avec convention (`−1,37 [−1,62 ; −1,12]` sur `d3b-complet-epure` et `−1,37 [−1,66 ; −1,07]` sur `banc-d3b`).
- Chez **`B4_SANS_APPARIEMENT`**, en revanche, l'écart devient **positif (`+0,71 [+0,52 ; +0,90]`, `NEGLIGEABLE`)** contre `−1,52` avec convention : sans convention d'appariement, le niveau de départ de `B4` sur `socle` est plus bas (`29,65` arbres et seulement `20,31 %` de fins anticipées, contre `33,12` arbres et `43,10 %` de fins anticipées pour `B4_EXPERT`), de sorte que le bouquet complet n'entraîne aucune perte de fins anticipées (`+0,0` pt) et exprime directement le gain défensif de ses remparts (`+0,63` arbre au Tour 7 prolongé).

---

## 6. Limites méthodologiques & Traçabilité complète

### 6.1 Limites méthodologiques

1. **Joueurs simulés uniquement.** Toutes les mesures proviennent des profils `B1_DEBUTANT`, `B2_FAMILIAL`, `B3_ATTENTIF`, `B4_EXPERT` et de leurs témoins sans convention d'appariement (`bots/`), sans négociation orale ni planification humaine multi-tours. Elles quantifient les effets mécaniques à barèmes constants, mais ne mesurent ni l'agrément thématique des 7 cartes réécrites ni la perception psychologique du recul sur table.
2. **Non-additivité des isolations unitaires face à `socle` et seuil `has_v3b_options(cfg)`.** Afin de préserver bit-à-bit les `649` parties témoins et les `41` mesures de `labo.py bouge` lorsque toutes les options V3B sont éteintes, les bots n'activent leurs routines génériques d'évaluation des auras continues de rempart que lorsqu'au moins un drapeau V3B est actif (`has_v3b_options(cfg)` dans `bots/valuation.py`, `bots/search.py` et `bots/agents.py`). Tout duel opposant une brique isolée à `socle` cumule donc l'effet mécanique propre de cette brique et la bascule commune d'évaluation `socle → V3B` (particulièrement visible sur le taux de fins anticipées de `B4_EXPERT`). Les duels internes au Volet 3B (`d3b-noyau-vs-recul`, `d3b-opt-12-ibijau`, `d3b-opt-ins2`, `d3b-ibijau-sans-humains`, ainsi que les écarts entre les profils `#3` à `#8` de `banc-d3b`) comparent deux bras ayant tous deux `has_v3b_options=True` et sont exempts de cet effet de seuil.
3. **Effet de périmètre des sous-ensembles de tables (`64` ou `37` tables).** Six isolations portent uniquement sur les `64` tables où siège la frontière concernée (sur `197` cercles au total, soit `32,5 %` des tables), et `d3b-ibijau-sans-humains` porte sur les `37` tables sans les Humains (`3` à `5` joueurs uniquement, score de référence plus bas à `24,68` / `25,86` arbres). Un écart de `Δ` arbres mesuré sur `64` tables correspond, dilué à l'échelle des `197` tables toutes compositions confondues, à un poids brut d'environ `0,325 × Δ`.
4. **Différence de plan entre `banc-d3b` et `comparer --robuste`.** `banc-d3b` évalue chaque profil sur un plan fixe de `1 024` paires CRN équiréparties sur les `8` strates `{NORMAL, DIFFICILE} × {3, 4, 5, 6}` pour un seul objectif (`EQUILIBRE`), tandis que `comparer --robuste` échantillonne séquentiellement jusqu'à la précision cible (`0,25` arbre) ou au plafond (`1 536` paires) sur `2` familles de bots × `3` objectifs.
5. **Sensibilité de `apport` au couple de bots comparés.** Conformément à la réserve méthodologique de l'instrument `apport`, les poids Shapley mesurent le partage du gain entre un profil `fort` et un profil `neutre` donnés : la comparaison systématique `B4_EXPERT / B1_DEBUTANT` vs `B3_ATTENTIF / B2_FAMILIAL` (Tableau 3.2) montre que `4 / 6` Peuples entrent dans `[0,75 ; 1,35]` sur `B3/B2` contre `0 / 6` sur `B4/B1`, seuls les deux extrêmes (`Humains` au-dessus de `1,35`, `Mammifères` au-dessous de `0,75`) étant invariants aux deux couples de bots.

### 6.2 Traçabilité complète des 21 tirs (`PyPy 3.11.17`, 4 cœurs)

- **Socle de référence `main` (`1. socle`) :** `f24c87d31c0e45b6bd94105d4a48ad662c7bffdd`
- **Branche d'essai :** `essai-remparts-d3b`
  - **Commit 1 (moteur, `banc-d3b` & doc moteur) :** `c2cb83432f008212d07e33d1816f2e79897fcbe3`
  - **Commit 2 (adaptation générique des bots) :** `1cacb1bb57f0a6d149544da99ece693a3a1277bc`
- **Empreinte `empreinte_moteur_bots` (identique sur les 21 tirs) :** `bbb80815b9186f8dc11c3c1d254902dc0d9a94c6c72adf2057edb16c19083ab4` (préfixe `engine_bots_sha256` : `bbb80815b9186f8d`).
- **Intangibilité vérifiée :** `git diff origin/main..HEAD -- docs/sources_v9/ tests/temoins_rc5.json` strictement vide (`649/649` parties témoins intactes, `41/41` mesures `labo.py bouge` identiques).

| # | Branche tir | Lot / Instrument | Commit tir | Parties | Durée (s) | Code | Question |
| ---: | --- | --- | --- | ---: | ---: | ---: | --- |
| 1 | `tir/d3b-recul-seul` | 4A-A (`comparer`) | `93e00c6` | 11 136 | 828,9 | 0 | Effet propre de Parade > Seuil -> Recul seul sur le socle |
| 2 | `tir/d3b-noyau-epure` | 4A-A (`comparer`) | `b5c2909` | 18 432 | 638,3 | 0 | Noyau des remparts (voie epuree) contre socle |
| 3 | `tir/d3b-noyau-vs-recul` | 4A-A (`comparer`) | `3c396d0` | 8 640 | 974,2 | 0 | Duel direct : ajout de Parade > Seuil -> Recul par-dessus le noyau des remparts |
| 4 | `tir/d3b-complet-epure` | 4A-A (`comparer`) | `a871a85` | 18 432 | 1 409,0 | 0 | Bouquet complet epure (noyau + Ibijau x2 + 2 Insectes) contre socle |
| 5 | `tir/d3b-carte-01-caiman` | 4A-B (`comparer`) | `85afd86` | 18 432 | 790,8 | 0 | Isolation #01 Caiman noir (Recul apres Combat) sur ses 64 tables |
| 6 | `tir/d3b-carte-03-atele` | 4A-B (`comparer`) | `44ed063` | 18 432 | 825,3 | 0 | Isolation #03 Atele (+1 defense Coeur frontiere) sur ses 64 tables |
| 7 | `tir/d3b-carte-05-toucan` | 4A-B (`comparer`) | `874d2e6` | 18 432 | 632,8 | 0 | Isolation #05 Toucan toco (Avance max 1 parcelle) sur ses 64 tables |
| 8 | `tir/d3b-carte-16-19-perm` | 4A-B (`comparer`) | `6465bfd` | 11 520 | 549,3 | 0 | Isolation permutation #16 Termitiere (+1 Def+Ins) / #19 Ruche (Clairiere) |
| 9 | `tir/d3b-carte-18-guepier` | 4A-B (`comparer`) | `fc02850` | 12 288 | 667,3 | 0 | Isolation #18 Guepier (Sur place +0 Seuil sans condition) sur ses 64 tables |
| 10 | `tir/d3b-opt-12-ibijau` | 4A-B (`comparer`) | `9204d59` | 13 056 | 521,3 | 0 | Apport propre de #12 Ibijau (2 Glissements) par-dessus le noyau sur ses 64 tables |
| 11 | `tir/d3b-opt-ins2` | 4A-B (`comparer`) | `c748610` | 5 760 | 408,3 | 0 | Apport propre du depart a 2 Insectes par-dessus le noyau |
| 12 | `tir/d3b-banc-noyau` | 4B-A (`banc-d3b`) | `1f617dc` | 12 288 | 313,5 | 0 | Banc D3B socle vs recul seul vs noyau remparts (epure et avec recul) |
| 13 | `tir/d3b-banc-options` | 4B-A (`banc-d3b`) | `1f5f7fd` | 9 216 | 330,2 | 0 | Banc D3B noyau + Ibijau x2 et noyau + 2 Insectes au depart |
| 14 | `tir/d3b-banc-complets` | 4B-A (`banc-d3b`) | `b12f22a` | 9 216 | 480,8 | 0 | Banc D3B bouquets complets (epure vs avec recul sur Parade > Seuil) |
| 15 | `tir/d3b-apport-noyau-b4` | 4B-B (`apport`) | `08f7d7c` | 6 624 | 324,1 | 0 | Apport Shapley des 6 Peuples (B4/B1) sous le noyau des remparts |
| 16 | `tir/d3b-apport-noyau-b3` | 4B-B (`apport`) | `12ac6cd` | 13 248 | 160,5 | 0 | Apport Shapley des 6 Peuples (B3/B2) sous le noyau des remparts |
| 17 | `tir/d3b-apport-complet-b4` | 4B-B (`apport`) | `34d85cb` | 6 624 | 302,6 | 0 | Apport Shapley des 6 Peuples (B4/B1) sous le bouquet complet epure |
| 18 | `tir/d3b-apport-complet-b3` | 4B-B (`apport`) | `6c0a70b` | 13 248 | 255,1 | 0 | Apport Shapley des 6 Peuples (B3/B2) sous le bouquet complet epure |
| 19 | `tir/d3b-apport-recul-b4` | 4B-B (`apport`) | `68b600c` | 6 624 | 389,0 | 0 | Apport Shapley des 6 Peuples (B4/B1) sous le bouquet complet + Recul Parade |
| 20 | `tir/d3b-sans-appariement` | 4B-C (`comparer`) | `355213f` | 6 144 | 315,2 | 0 | Bouquet complet epure sans convention d'appariement |
| 21 | `tir/d3b-ibijau-sans-humains` | 4B-C (`comparer`) | `aadf9a0` | 960 | 34,4 | 0 | Effet de #12 Ibijau (2 Glissements) sur les 37 tables sans les Humains |
| — | **Total (21 tirs)** | `13 comparer` + `3 banc-d3b` + `5 apport` | — | **238 752** | **11 150,9** | **21/21 `0`** | Empreinte commune `bbb80815b9186f8d…` |
