# Essai de règles : Volet 3A (« Parade, machine couchée et profils de piste »)

**Branche dédiée `essai-parade-pistes-d3a` — aucune valeur par défaut de `main` n'a été modifiée.** Les trois nouvelles options de `GameConfig` restent éteintes (`parade_maintien=False`, `parade_couche="aucun"`, `profil_piste="1-1-2-3-4"`) en attente de l'arbitrage de l'auteur. « Référence » désigne ci-dessous le socle `main` (`df0c8725813ad8eaf4ab3d3b37662fbc32ab600a`), correspondant à la combinaison `#1` (`1-1-2-3-4`, `Retour`, `Aucun`) : « La Clairière aux Racines » active, Dossier 2ter simplifié à zone d'Oubli fixe `1..5`, Tambour d'appel, Gardiens Vague 1 et signal Vague 1.

**Aucun filtre couperet n'est appliqué dans ce document :** l'intégralité des **24 combinaisons** (`4` profils de piste × `2` modes de défenseurs après Parade × `3` modes de machine couchée) est présentée dans l'ordre canonique (piste, puis `Retour` / `Maintien`, puis `Aucun` / `Super` / `Toute`).

## En bref

- **Deux commits strictement séparés** (exigence E3 du guide méthodologique) :
  - Commit 1 moteur (`a16c285b7656b098a68f2b81090b2dbdb1a069fa`) : 3 options éteintes par défaut dans `engine/` (`state.py`, `core.py`, `regles.py`, `__init__.py`), sous-commande `banc-d3a` dans `campaigns/` et `scripts/`, documentation [`REGLES_RC5_MOTEUR.md`](REGLES_RC5_MOTEUR.md) (section `6`) et tests unitaires moteur (`tests/test_d3a_moteur.py`). Zéro diff dans `bots/`, `docs/sources_v9/` et `tests/temoins_rc5.json`.
  - Commit 2 bots (`e16ce2542dab5b086c507d7af24b9ae299af17e3`) : adaptation générique des deux familles de bots (`bots/agents.py`, `bots/beliefs.py`, `bots/search.py`, `bots/valuation.py`) et tests dédiés (`tests/test_bots_d3a.py`), **zéro identifiant `#\d\d` dans `bots/`**, invariance chirale et rotationnelle stricte (`0.000`). Options éteintes : **649/649 parties témoins** identiques et `labo.py bouge` : **41/41 mesures** identiques.
- **Volume total mesuré :** **12 tirs distants** sur GitHub Actions (`PyPy 3.11.17`, 4 cœurs), **135 552 parties**, **6 281,0 s** de calcul cumulé (~1 h 45 min), **12/12 code `0` (`success`)**. Les 8 tirs `banc-d3a` ont tous atteint `1 024/1 024` paires (`PLAFOND_DE_PAIRES`) sur 8 strates égales `{NORMAL, DIFFICILE} × {3, 4, 5, 6}`.
- **Synthèse factuelle par axe (effets moyens et plages appariées sur le banc `banc-d3a`, `EQUILIBRE` avec bonus) :**
  - **Axe 1 — `Maintien` vs `Retour` (12 couples piste × couche) :** effet faible en arbres sur les bots attentif/expert (`B4_EXPERT` : moyenne `+0,07`, plage `−0,11 à +0,42` ; `B3_ATTENTIF` : `+0,21`, plage `+0,12 à +0,29`), plus net chez `B1_DEBUTANT` (`+0,83`, plage `+0,55 à +1,04`). Hausse des Infiltrations (`B4` : `+0,72` / partie ; `B3` : `+0,41`) et baisse des manipulations physiques (`B4` : `−1,20` / tour ; `B3` : `−0,88`). Sur `d3a-axe-maintien` (`comparer --robuste`, 6 cellules), les 6 verdicts sont `NEGLIGEABLE` (`ROBUSTE`, `+0,08` à `+0,53` arbre).
  - **Axe 2 — Machine couchée `Super` et `Toute` vs `Aucun` (8 couples piste × maintien) :**
    - `Super` (défense `>` Seuil) : `B4_EXPERT` `+0,58` arbre (`+0,23 à +0,91`), `B3_ATTENTIF` `+0,51` (`+0,31 à +0,69`), `B1_DEBUTANT` `+1,67` (`+1,42 à +1,96`), `0,94` redressement(s) / partie sur `B4`. Sur `d3a-axe-super` (`comparer --robuste`), verdict `DEPEND_DU_BOT_OU_DE_L_OBJECTIF` (`1` `EFFET_POSITIF` sur `B4` sans bonus à `+0,94`, `5` `NEGLIGEABLE` de `+0,20` à `+0,56`).
    - `Toute` (toute Parade) : hausse marquée et uniforme (`B4_EXPERT` : `+1,87`, `+1,31 à +2,79` ; `B3_ATTENTIF` : `+1,84`, `+1,55 à +2,10` ; `B1_DEBUTANT` : `+4,62`, `+4,07 à +5,32`), `2,90` redressements / partie sur `B4`, baisse des manipulations/tour chez `B4` (`−1,53`) et légère hausse chez `B3` (`+0,32`). Divergence de fins de partie : `% Tour 7` monte de `+7,95` pts chez `B4` mais recule de `−4,02` pts chez `B3`. Sur `d3a-axe-toute` (`comparer --robuste`), 6/6 `EFFET_POSITIF` (`ROBUSTE`, `+1,60` à `+3,91` arbres).
  - **Axe 3 — Profils de piste vs `1-1-2-3-4` (6 couples maintien × couche chacun) :** les trois profils alternatifs réduisent l'écart `NORMAL − DIFFICILE` et la part de cœurs tombés, avec un gain de score croissant dans l'ordre `1-1-3-3-3` (`B4` : `+0,05`, `N−D` `−4,10` pts ; `B3` : `+1,39` ; `B1` : `+2,55`), `1-2-2-3-3` (`B4` : `+0,88`, `N−D` `−6,59` pts ; `B3` : `+2,17` ; `B1` : `+4,08`), puis `2-2-2-2-3` (`B4` : `+3,34`, `N−D` `−8,59` pts ; `B3` : `+3,84` ; `B1` : `+8,14`).

### Rappel des trois options évaluées

| Option (`GameConfig`) | Valeur par défaut (`main`) | Valeurs essayées | Mécanique résumée (`docs/REGLES_RC5_MOTEUR.md`, section 6) |
| --- | --- | --- | --- |
| `parade_maintien` | `False` (`Retour`) | `False`, `True` (`Maintien`) | Sur Parade, tous les Défenseurs (et Duel éventuel) restent sur la parcelle jusqu'au Ménage (ou Percée ultérieure vidant la parcelle) ; `#03 L'Atèle` devient redondante sur Parade |
| `parade_couche` | `"aucun"` (`Aucun`) | `"aucun"`, `"super"`, `"toute"` | Sur Parade (`super` si `défense > Seuil`, `toute` sur toute Parade), le jeton retourne au sac et la machine se couche ; repiochée à l'Écoute, elle est gardée secrète et se redresse à l'Ouverture (`+2` gestes, sans dé ni `#05`) |
| `profil_piste` | `"1-1-2-3-4"` | `1-1-2-3-4`, `1-2-2-3-3`, `2-2-2-2-3`, `1-1-3-3-3` | Répartition des `11` Arbres debout initiaux sur les `5` parcelles (`0` Souche) ; positions initiales `NORMAL` (`1`, `2`) et `DIFFICILE` (`2`, `3`) inchangées |

## 1. Tableau 1 — Scores, couloirs de difficulté & écarts appariés (24 combinaisons)

Évaluations `banc-d3a` : `1 024` paires CRN par combinaison et par bot (`B1_DEBUTANT`, `B3_ATTENTIF`, `B4_EXPERT`), objectif `EQUILIBRE` (fin anticipée avec bonus), `8` strates égales `{NORMAL, DIFFICILE} × {3, 4, 5, 6}`. L'écart apparié `Δ arbres vs réf` est calculé face à `#1 (1-1-2-3-4, Retour, Aucun)`.

| # | Piste | Défenseurs | Machine couchée | % NORMAL (B1 / B3 / B4) | % DIFFICILE (B1 / B3 / B4) | Écart NORM−DIFF (B4) | Gain maîtrise B4−B1 (NORM) | Δ arbres vs réf [IC95] (B3) | Δ arbres vs réf [IC95] (B4) |
| ---: | --- | --- | --- | :---: | :---: | ---: | ---: | --- | --- |
| 1 | `1-1-2-3-4` | Retour | Aucun | 42,1 / 70,2 / 71,3 | 34,0 / 61,2 / 59,7 | +11,65 | +29,25 | +0,00 [+0,00 ; +0,00] | +0,00 [+0,00 ; +0,00] |
| 2 | `1-1-2-3-4` | Retour | Super | 45,8 / 71,1 / 73,5 | 36,0 / 61,8 / 61,1 | +12,42 | +27,73 | +0,33 [+0,21 ; +0,45] | +0,91 [+0,54 ; +1,27] |
| 3 | `1-1-2-3-4` | Retour | Toute | 55,1 / 74,1 / 80,0 | 40,6 / 63,9 / 63,1 | +16,90 | +24,86 | +1,57 [+1,35 ; +1,79] | +2,79 [+2,37 ; +3,22] |
| 4 | `1-1-2-3-4` | Maintien | Aucun | 43,6 / 70,4 / 72,3 | 35,6 / 61,6 / 60,4 | +11,84 | +28,64 | +0,14 [−0,01 ; +0,30] | +0,42 [+0,13 ; +0,70] |
| 5 | `1-1-2-3-4` | Maintien | Super | 47,9 / 71,2 / 74,7 | 37,4 / 62,1 / 61,1 | +13,59 | +26,75 | +0,46 [+0,27 ; +0,65] | +1,04 [+0,67 ; +1,41] |
| 6 | `1-1-2-3-4` | Maintien | Toute | 56,0 / 74,7 / 79,4 | 41,9 / 64,0 / 63,2 | +16,22 | +23,39 | +1,70 [+1,46 ; +1,94] | +2,70 [+2,28 ; +3,12] |
| 7 | `1-2-2-3-3` | Retour | Aucun | 46,9 / 71,6 / 71,6 | 45,7 / 67,9 / 65,2 | +6,47 | +24,76 | +2,00 [+1,74 ; +2,26] | +1,47 [+1,07 ; +1,87] |
| 8 | `1-2-2-3-3` | Retour | Super | 50,4 / 72,7 / 72,7 | 49,0 / 69,2 / 66,1 | +6,62 | +22,27 | +2,56 [+2,28 ; +2,84] | +1,85 [+1,43 ; +2,27] |
| 9 | `1-2-2-3-3` | Retour | Toute | 56,5 / 74,7 / 76,5 | 54,2 / 72,2 / 67,7 | +8,84 | +20,06 | +3,75 [+3,45 ; +4,06] | +3,13 [+2,70 ; +3,57] |
| 10 | `1-2-2-3-3` | Maintien | Aucun | 48,9 / 72,2 / 72,2 | 47,7 / 68,0 / 65,9 | +6,29 | +23,23 | +2,17 [+1,91 ; +2,43] | +1,71 [+1,31 ; +2,12] |
| 11 | `1-2-2-3-3` | Maintien | Super | 52,1 / 73,1 / 72,9 | 50,6 / 69,4 / 66,3 | +6,59 | +20,74 | +2,71 [+2,42 ; +3,00] | +1,94 [+1,53 ; +2,35] |
| 12 | `1-2-2-3-3` | Maintien | Toute | 57,6 / 75,2 / 76,1 | 55,7 / 72,8 / 67,9 | +8,24 | +18,50 | +4,05 [+3,73 ; +4,36] | +3,02 [+2,59 ; +3,45] |
| 13 | `2-2-2-2-3` | Retour | Aucun | 53,5 / 74,3 / 75,4 | 53,9 / 71,3 / 70,4 | +4,98 | +21,85 | +3,51 [+3,22 ; +3,81] | +3,67 [+3,27 ; +4,07] |
| 14 | `2-2-2-2-3` | Retour | Super | 57,6 / 75,5 / 77,2 | 57,7 / 72,9 / 72,6 | +4,56 | +19,62 | +4,15 [+3,83 ; +4,46] | +4,53 [+4,10 ; +4,96] |
| 15 | `2-2-2-2-3` | Retour | Toute | 65,3 / 78,1 / 80,5 | 63,8 / 76,2 / 74,3 | +6,25 | +15,26 | +5,59 [+5,25 ; +5,92] | +5,71 [+5,26 ; +6,15] |
| 16 | `2-2-2-2-3` | Maintien | Aucun | 55,5 / 74,7 / 75,7 | 56,0 / 71,9 / 70,9 | +4,81 | +20,28 | +3,74 [+3,44 ; +4,04] | +3,87 [+3,46 ; +4,28] |
| 17 | `2-2-2-2-3` | Maintien | Super | 59,8 / 75,9 / 77,0 | 59,5 / 73,5 / 72,6 | +4,33 | +17,13 | +4,44 [+4,12 ; +4,75] | +4,48 [+4,05 ; +4,91] |
| 18 | `2-2-2-2-3` | Maintien | Toute | 66,2 / 78,4 / 80,5 | 65,1 / 76,8 / 74,3 | +6,15 | +14,28 | +5,85 [+5,50 ; +6,19] | +5,65 [+5,22 ; +6,09] |
| 19 | `1-1-3-3-3` | Retour | Aucun | 44,5 / 70,8 / 71,4 | 41,8 / 65,4 / 62,1 | +9,34 | +26,95 | +1,17 [+0,91 ; +1,42] | +0,68 [+0,29 ; +1,07] |
| 20 | `1-1-3-3-3` | Retour | Super | 48,3 / 71,7 / 72,5 | 44,6 / 66,6 / 63,0 | +9,58 | +24,22 | +1,68 [+1,40 ; +1,95] | +1,09 [+0,69 ; +1,49] |
| 21 | `1-1-3-3-3` | Retour | Toute | 55,2 / 74,2 / 75,9 | 49,8 / 69,9 / 65,0 | +10,85 | +20,69 | +3,06 [+2,76 ; +3,35] | +2,27 [+1,85 ; +2,69] |
| 22 | `1-1-3-3-3` | Maintien | Aucun | 46,2 / 71,4 / 71,1 | 43,9 / 65,7 / 62,5 | +8,67 | +24,90 | +1,38 [+1,11 ; +1,65] | +0,65 [+0,25 ; +1,04] |
| 23 | `1-1-3-3-3` | Maintien | Super | 50,2 / 72,2 / 72,9 | 46,6 / 67,0 / 63,6 | +9,34 | +22,68 | +1,93 [+1,64 ; +2,23] | +1,30 [+0,90 ; +1,69] |
| 24 | `1-1-3-3-3` | Maintien | Toute | 56,2 / 74,9 / 75,4 | 51,5 / 70,1 / 65,2 | +10,26 | +19,19 | +3,29 [+2,99 ; +3,60] | +2,17 [+1,75 ; +2,59] |

## 2. Tableau 2 — Tenue d'échelle 3J → 6J & répartition des fins de partie

### 2.1 `B4_EXPERT` (24 combinaisons)

| Combinaison | % forêt 3J / 4J / 5J / 6J | Écart 6J−3J (pts) | % Tour 7 | % Éveil | % Sommeil | % Double | Tours moy. |
| --- | :---: | ---: | ---: | ---: | ---: | ---: | ---: |
| #1 `1-1-2-3-4` / Retour / Aucun | 63,5 / 64,3 / 65,4 / 68,9 | +5,36 | 59,7 | 8,7 | 31,4 | 0,2 | 5,86 |
| #2 `1-1-2-3-4` / Retour / Super | 65,1 / 65,8 / 68,3 / 70,2 | +5,02 | 58,9 | 7,2 | 33,4 | 0,5 | 5,85 |
| #3 `1-1-2-3-4` / Retour / Toute | 70,6 / 71,7 / 71,6 / 72,2 | +1,52 | 63,8 | 8,0 | 27,8 | 0,4 | 6,03 |
| #4 `1-1-2-3-4` / Maintien / Aucun | 64,5 / 64,7 / 66,5 / 69,8 | +5,24 | 58,1 | 9,8 | 31,7 | 0,4 | 5,83 |
| #5 `1-1-2-3-4` / Maintien / Super | 66,4 / 67,6 / 68,2 / 69,1 | +2,68 | 61,9 | 6,8 | 30,5 | 0,8 | 5,90 |
| #6 `1-1-2-3-4` / Maintien / Toute | 70,5 / 71,1 / 71,7 / 72,0 | +1,52 | 68,9 | 7,1 | 23,5 | 0,4 | 6,13 |
| #7 `1-2-2-3-3` / Retour / Aucun | 65,5 / 67,2 / 69,2 / 71,7 | +6,13 | 59,8 | 7,4 | 32,5 | 0,3 | 5,87 |
| #8 `1-2-2-3-3` / Retour / Super | 67,6 / 68,8 / 69,5 / 71,7 | +4,07 | 62,2 | 5,6 | 31,7 | 0,5 | 5,93 |
| #9 `1-2-2-3-3` / Retour / Toute | 70,8 / 72,2 / 72,5 / 73,1 | +2,34 | 68,8 | 4,5 | 26,5 | 0,3 | 6,15 |
| #10 `1-2-2-3-3` / Maintien / Aucun | 66,4 / 68,5 / 69,8 / 71,3 | +4,88 | 60,3 | 7,1 | 32,4 | 0,2 | 5,85 |
| #11 `1-2-2-3-3` / Maintien / Super | 67,9 / 69,2 / 69,5 / 71,8 | +3,87 | 64,2 | 5,8 | 30,0 | 0,1 | 5,98 |
| #12 `1-2-2-3-3` / Maintien / Toute | 71,4 / 72,1 / 72,1 / 72,4 | +1,01 | 70,5 | 5,0 | 24,2 | 0,3 | 6,17 |
| #13 `2-2-2-2-3` / Retour / Aucun | 70,3 / 71,9 / 73,4 / 76,0 | +5,67 | 58,0 | 5,5 | 36,1 | 0,4 | 5,75 |
| #14 `2-2-2-2-3` / Retour / Super | 73,1 / 75,1 / 75,4 / 76,0 | +2,86 | 57,6 | 4,8 | 37,4 | 0,2 | 5,72 |
| #15 `2-2-2-2-3` / Retour / Toute | 76,5 / 77,6 / 77,6 / 77,9 | +1,31 | 65,1 | 3,9 | 30,9 | 0,1 | 5,98 |
| #16 `2-2-2-2-3` / Maintien / Aucun | 70,9 / 72,1 / 73,9 / 76,3 | +5,43 | 58,7 | 4,3 | 36,7 | 0,3 | 5,75 |
| #17 `2-2-2-2-3` / Maintien / Super | 72,7 / 75,3 / 75,6 / 75,6 | +2,86 | 61,2 | 4,6 | 34,1 | 0,1 | 5,85 |
| #18 `2-2-2-2-3` / Maintien / Toute | 77,1 / 77,5 / 77,8 / 77,2 | +0,08 | 67,3 | 4,6 | 28,1 | 0,0 | 6,04 |
| #19 `1-1-3-3-3` / Retour / Aucun | 62,9 / 66,5 / 67,5 / 70,1 | +7,23 | 60,0 | 6,9 | 32,6 | 0,5 | 5,84 |
| #20 `1-1-3-3-3` / Retour / Super | 65,3 / 67,3 / 67,6 / 70,7 | +5,45 | 61,3 | 7,4 | 30,8 | 0,5 | 5,92 |
| #21 `1-1-3-3-3` / Retour / Toute | 69,5 / 70,7 / 70,8 / 70,9 | +1,42 | 67,0 | 5,2 | 27,5 | 0,3 | 6,06 |
| #22 `1-1-3-3-3` / Maintien / Aucun | 64,0 / 66,0 / 67,4 / 69,8 | +5,73 | 61,4 | 7,0 | 31,1 | 0,5 | 5,88 |
| #23 `1-1-3-3-3` / Maintien / Super | 66,4 / 67,7 / 67,7 / 71,1 | +4,74 | 61,4 | 7,5 | 30,7 | 0,4 | 5,91 |
| #24 `1-1-3-3-3` / Maintien / Toute | 69,6 / 70,6 / 70,1 / 70,8 | +1,21 | 68,2 | 5,8 | 25,9 | 0,2 | 6,10 |

### 2.2 `B3_ATTENTIF` (24 combinaisons)

| Combinaison | % forêt 3J / 4J / 5J / 6J | Écart 6J−3J (pts) | % Tour 7 | % Éveil | % Sommeil | % Double | Tours moy. |
| --- | :---: | ---: | ---: | ---: | ---: | ---: | ---: |
| #1 `1-1-2-3-4` / Retour / Aucun | 64,6 / 64,8 / 65,4 / 68,0 | +3,42 | 74,0 | 0,7 | 25,1 | 0,2 | 6,37 |
| #2 `1-1-2-3-4` / Retour / Super | 65,6 / 65,5 / 66,2 / 68,4 | +2,81 | 73,1 | 1,0 | 25,7 | 0,2 | 6,35 |
| #3 `1-1-2-3-4` / Retour / Toute | 68,5 / 68,7 / 68,1 / 70,8 | +2,22 | 72,5 | 1,2 | 26,3 | 0,1 | 6,33 |
| #4 `1-1-2-3-4` / Maintien / Aucun | 65,1 / 65,0 / 65,7 / 68,3 | +3,27 | 74,5 | 0,8 | 24,5 | 0,2 | 6,38 |
| #5 `1-1-2-3-4` / Maintien / Super | 65,5 / 65,7 / 66,5 / 68,9 | +3,47 | 74,1 | 0,7 | 25,0 | 0,2 | 6,38 |
| #6 `1-1-2-3-4` / Maintien / Toute | 68,9 / 69,2 / 68,5 / 70,7 | +1,81 | 72,9 | 1,3 | 25,7 | 0,1 | 6,33 |
| #7 `1-2-2-3-3` / Retour / Aucun | 68,8 / 68,5 / 69,9 / 71,9 | +3,02 | 76,6 | 0,5 | 22,9 | 0,0 | 6,41 |
| #8 `1-2-2-3-3` / Retour / Super | 70,0 / 70,0 / 70,9 / 72,8 | +2,81 | 76,0 | 0,5 | 23,5 | 0,0 | 6,40 |
| #9 `1-2-2-3-3` / Retour / Toute | 73,0 / 73,2 / 72,9 / 74,7 | +1,78 | 73,0 | 1,5 | 25,4 | 0,1 | 6,33 |
| #10 `1-2-2-3-3` / Maintien / Aucun | 69,2 / 69,2 / 70,1 / 72,0 | +2,77 | 77,4 | 0,6 | 22,0 | 0,0 | 6,43 |
| #11 `1-2-2-3-3` / Maintien / Super | 70,3 / 70,6 / 71,2 / 72,9 | +2,61 | 77,2 | 0,7 | 22,1 | 0,0 | 6,42 |
| #12 `1-2-2-3-3` / Maintien / Toute | 73,4 / 73,6 / 73,8 / 75,3 | +1,87 | 73,2 | 1,6 | 25,2 | 0,0 | 6,32 |
| #13 `2-2-2-2-3` / Retour / Aucun | 71,4 / 71,8 / 73,4 / 74,6 | +3,18 | 75,1 | 0,7 | 24,2 | 0,0 | 6,34 |
| #14 `2-2-2-2-3` / Retour / Super | 73,0 / 73,7 / 74,4 / 75,5 | +2,51 | 73,9 | 0,9 | 25,2 | 0,0 | 6,31 |
| #15 `2-2-2-2-3` / Retour / Toute | 76,6 / 76,9 / 77,1 / 78,1 | +1,48 | 69,0 | 1,7 | 29,0 | 0,3 | 6,20 |
| #16 `2-2-2-2-3` / Maintien / Aucun | 71,7 / 72,7 / 73,8 / 74,8 | +3,16 | 75,6 | 0,8 | 23,6 | 0,0 | 6,36 |
| #17 `2-2-2-2-3` / Maintien / Super | 73,3 / 74,5 / 75,0 / 76,1 | +2,83 | 74,6 | 0,9 | 24,5 | 0,0 | 6,33 |
| #18 `2-2-2-2-3` / Maintien / Toute | 76,5 / 77,3 / 77,8 / 78,9 | +2,42 | 68,7 | 1,8 | 29,6 | 0,0 | 6,19 |
| #19 `1-1-3-3-3` / Retour / Aucun | 66,8 / 67,4 / 67,9 / 70,2 | +3,35 | 76,5 | 0,6 | 22,9 | 0,0 | 6,41 |
| #20 `1-1-3-3-3` / Retour / Super | 68,0 / 68,5 / 68,8 / 71,1 | +3,12 | 76,3 | 0,7 | 23,0 | 0,0 | 6,40 |
| #21 `1-1-3-3-3` / Retour / Toute | 71,2 / 72,2 / 71,3 / 73,4 | +2,26 | 72,3 | 1,5 | 26,3 | 0,0 | 6,32 |
| #22 `1-1-3-3-3` / Maintien / Aucun | 67,2 / 68,4 / 68,1 / 70,5 | +3,29 | 77,0 | 0,8 | 22,3 | 0,0 | 6,43 |
| #23 `1-1-3-3-3` / Maintien / Super | 68,0 / 69,8 / 69,2 / 71,5 | +3,58 | 76,9 | 1,1 | 22,1 | 0,0 | 6,43 |
| #24 `1-1-3-3-3` / Maintien / Toute | 71,6 / 72,7 / 72,0 / 73,7 | +2,14 | 72,9 | 1,8 | 25,4 | 0,0 | 6,33 |

## 3. Tableau 3 — Écosystème des contres & vase communicant Parade ↔ Infiltration

Note de lecture : `% Parades couchant` est exprimé en **% de l'ensemble des machines sur la piste** (donc égal à `% Parades tot.` lorsque `parade_couche="toute"`). Les colonnes `% Oubli Rêve`, `% Oubli hors Rêve`, `% Piégées`, `% Percées ord.` et `% Coupes rases` désignent également des parts des machines sur la piste.

### 3.1 `B4_EXPERT` (24 combinaisons)

| Combinaison | Mach. piste/p. | % Parades tot. | % Parades couchant | Redressements/p. | Infiltrations/p. (% Accalmie) | Enracinements/p. | Pièges/p. | % Oubli Rêve | % Oubli hors Rêve | % Piégées | % Percées ord. | % Coupes rases | % Cœurs tombés | Tuiles bâties |
| --- | ---: | ---: | ---: | ---: | :---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| #1 `1-1-2-3-4` / Retour / Aucun | 20,95 | 15,26 | 0,00 | 0,00 | 7,28 (33,2 %) | 1,75 | 1,94 | 10,18 | 0,81 | 9,29 | 46,57 | 12,14 | 42,48 | 4,63 |
| #2 `1-1-2-3-4` / Retour / Super | 20,03 | 17,34 | 6,56 | 0,94 | 7,17 (32,8 %) | 1,68 | 1,85 | 9,52 | 0,73 | 9,23 | 45,35 | 12,06 | 41,14 | 4,40 |
| #3 `1-1-2-3-4` / Retour / Toute | 18,27 | 24,19 | 24,19 | 3,13 | 7,70 (34,0 %) | 1,60 | 1,94 | 6,63 | 0,73 | 9,56 | 41,48 | 12,12 | 37,26 | 3,90 |
| #4 `1-1-2-3-4` / Maintien / Aucun | 20,41 | 15,89 | 0,00 | 0,00 | 7,86 (36,1 %) | 1,74 | 2,02 | 9,55 | 0,67 | 9,54 | 46,77 | 11,99 | 42,07 | 4,42 |
| #5 `1-1-2-3-4` / Maintien / Super | 19,64 | 17,96 | 7,03 | 0,98 | 8,06 (36,4 %) | 1,68 | 2,02 | 8,71 | 0,60 | 9,51 | 45,76 | 11,96 | 40,49 | 4,15 |
| #6 `1-1-2-3-4` / Maintien / Toute | 18,06 | 24,73 | 24,73 | 3,13 | 8,56 (37,0 %) | 1,62 | 2,03 | 5,56 | 0,48 | 9,70 | 42,34 | 12,19 | 37,11 | 3,66 |
| #7 `1-2-2-3-3` / Retour / Aucun | 20,79 | 13,99 | 0,00 | 0,00 | 7,42 (34,0 %) | 1,62 | 2,00 | 9,73 | 0,71 | 9,38 | 48,68 | 11,62 | 39,67 | 4,39 |
| #8 `1-2-2-3-3` / Retour / Super | 20,26 | 15,23 | 5,67 | 0,82 | 7,47 (33,7 %) | 1,50 | 1,99 | 8,91 | 0,63 | 9,53 | 48,71 | 11,47 | 38,00 | 4,19 |
| #9 `1-2-2-3-3` / Retour / Toute | 18,97 | 19,99 | 19,99 | 2,70 | 7,96 (34,3 %) | 1,46 | 2,06 | 6,92 | 0,52 | 9,69 | 46,35 | 11,36 | 34,91 | 3,85 |
| #10 `1-2-2-3-3` / Maintien / Aucun | 20,39 | 14,05 | 0,00 | 0,00 | 7,93 (36,4 %) | 1,57 | 2,05 | 9,75 | 0,60 | 9,47 | 48,76 | 11,66 | 39,09 | 4,21 |
| #11 `1-2-2-3-3` / Maintien / Super | 20,00 | 15,58 | 5,66 | 0,81 | 8,24 (36,7 %) | 1,48 | 2,11 | 8,48 | 0,56 | 9,76 | 48,62 | 11,57 | 38,21 | 3,94 |
| #12 `1-2-2-3-3` / Maintien / Toute | 18,68 | 19,99 | 19,99 | 2,65 | 8,68 (37,2 %) | 1,47 | 2,10 | 6,31 | 0,38 | 9,55 | 47,17 | 11,50 | 34,40 | 3,59 |
| #13 `2-2-2-2-3` / Retour / Aucun | 20,27 | 18,16 | 0,00 | 0,00 | 7,23 (34,1 %) | 1,42 | 1,93 | 9,82 | 0,71 | 9,16 | 45,29 | 11,19 | 38,58 | 4,19 |
| #14 `2-2-2-2-3` / Retour / Super | 19,25 | 20,44 | 8,93 | 1,21 | 7,19 (33,8 %) | 1,31 | 1,92 | 8,83 | 0,72 | 9,35 | 44,02 | 11,11 | 35,80 | 3,94 |
| #15 `2-2-2-2-3` / Retour / Toute | 17,79 | 25,79 | 25,79 | 3,25 | 7,88 (35,1 %) | 1,30 | 1,98 | 5,77 | 0,50 | 9,60 | 42,49 | 10,62 | 30,69 | 3,49 |
| #16 `2-2-2-2-3` / Maintien / Aucun | 19,86 | 18,71 | 0,00 | 0,00 | 7,90 (37,3 %) | 1,39 | 2,02 | 9,76 | 0,52 | 9,37 | 44,65 | 11,35 | 38,68 | 3,94 |
| #17 `2-2-2-2-3` / Maintien / Super | 19,06 | 21,20 | 9,12 | 1,23 | 8,20 (37,5 %) | 1,30 | 2,08 | 8,02 | 0,39 | 9,67 | 44,06 | 11,18 | 35,87 | 3,61 |
| #18 `2-2-2-2-3` / Maintien / Toute | 17,53 | 26,62 | 26,62 | 3,31 | 8,63 (37,8 %) | 1,27 | 2,09 | 4,90 | 0,34 | 9,74 | 42,47 | 10,84 | 30,72 | 3,17 |
| #19 `1-1-3-3-3` / Retour / Aucun | 20,73 | 13,31 | 0,00 | 0,00 | 7,35 (33,9 %) | 1,64 | 1,96 | 10,39 | 0,76 | 9,38 | 48,38 | 11,94 | 40,13 | 4,42 |
| #20 `1-1-3-3-3` / Retour / Super | 20,30 | 14,76 | 5,26 | 0,78 | 7,36 (33,3 %) | 1,61 | 1,97 | 9,46 | 0,69 | 9,34 | 48,34 | 11,70 | 38,45 | 4,35 |
| #21 `1-1-3-3-3` / Retour / Toute | 18,90 | 19,25 | 19,25 | 2,55 | 7,81 (34,2 %) | 1,53 | 2,04 | 7,19 | 0,60 | 9,68 | 46,22 | 11,67 | 34,87 | 3,86 |
| #22 `1-1-3-3-3` / Maintien / Aucun | 20,54 | 13,58 | 0,00 | 0,00 | 7,88 (35,9 %) | 1,64 | 2,07 | 9,79 | 0,68 | 9,57 | 48,71 | 11,87 | 40,13 | 4,32 |
| #23 `1-1-3-3-3` / Maintien / Super | 19,83 | 15,18 | 5,48 | 0,76 | 7,97 (36,2 %) | 1,60 | 2,06 | 8,87 | 0,65 | 9,53 | 48,38 | 11,63 | 37,33 | 4,17 |
| #24 `1-1-3-3-3` / Maintien / Toute | 18,62 | 19,58 | 19,58 | 2,49 | 8,57 (37,2 %) | 1,50 | 2,15 | 6,36 | 0,45 | 9,92 | 46,72 | 11,87 | 34,99 | 3,59 |

### 3.2 `B3_ATTENTIF` (24 combinaisons)

| Combinaison | Mach. piste/p. | % Parades tot. | % Parades couchant | Redressements/p. | Infiltrations/p. (% Accalmie) | Enracinements/p. | Pièges/p. | % Oubli Rêve | % Oubli hors Rêve | % Piégées | % Percées ord. | % Coupes rases | % Cœurs tombés | Tuiles bâties |
| --- | ---: | ---: | ---: | ---: | :---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| #1 `1-1-2-3-4` / Retour / Aucun | 23,31 | 9,82 | 0,00 | 0,00 | 5,66 (23,4 %) | 1,31 | 1,70 | 11,17 | 7,25 | 8,41 | 47,28 | 9,99 | 38,18 | 6,62 |
| #2 `1-1-2-3-4` / Retour / Super | 22,98 | 10,15 | 2,50 | 0,33 | 5,58 (23,1 %) | 1,31 | 1,69 | 11,03 | 7,19 | 8,39 | 47,25 | 9,87 | 37,13 | 6,61 |
| #3 `1-1-2-3-4` / Retour / Toute | 21,94 | 10,51 | 10,51 | 1,47 | 5,33 (22,2 %) | 1,34 | 1,65 | 11,08 | 7,28 | 8,34 | 46,94 | 9,52 | 33,77 | 6,69 |
| #4 `1-1-2-3-4` / Maintien / Aucun | 23,12 | 10,14 | 0,00 | 0,00 | 6,00 (24,7 %) | 1,39 | 1,78 | 11,01 | 7,09 | 8,48 | 47,18 | 10,01 | 38,46 | 6,47 |
| #5 `1-1-2-3-4` / Maintien / Super | 22,81 | 10,52 | 2,60 | 0,32 | 5,93 (24,5 %) | 1,41 | 1,77 | 10,80 | 7,03 | 8,53 | 47,16 | 9,85 | 37,50 | 6,48 |
| #6 `1-1-2-3-4` / Maintien / Toute | 21,79 | 10,87 | 10,87 | 1,48 | 5,57 (23,1 %) | 1,45 | 1,73 | 10,75 | 7,28 | 8,54 | 46,74 | 9,52 | 34,04 | 6,60 |
| #7 `1-2-2-3-3` / Retour / Aucun | 23,50 | 11,13 | 0,00 | 0,00 | 5,68 (23,2 %) | 1,36 | 1,70 | 10,88 | 7,26 | 8,27 | 47,44 | 8,98 | 32,45 | 6,58 |
| #8 `1-2-2-3-3` / Retour / Super | 23,05 | 11,58 | 3,31 | 0,44 | 5,60 (23,0 %) | 1,38 | 1,69 | 10,72 | 7,12 | 8,30 | 47,50 | 8,68 | 29,94 | 6,60 |
| #9 `1-2-2-3-3` / Retour / Toute | 21,82 | 11,81 | 11,81 | 1,68 | 5,30 (22,0 %) | 1,44 | 1,66 | 10,41 | 7,32 | 8,37 | 47,71 | 8,04 | 24,58 | 6,73 |
| #10 `1-2-2-3-3` / Maintien / Aucun | 23,18 | 11,25 | 0,00 | 0,00 | 6,19 (25,2 %) | 1,44 | 1,84 | 10,44 | 7,11 | 8,53 | 47,63 | 9,08 | 32,07 | 6,39 |
| #11 `1-2-2-3-3` / Maintien / Super | 22,79 | 11,74 | 3,45 | 0,43 | 6,07 (24,8 %) | 1,46 | 1,84 | 10,22 | 7,05 | 8,62 | 47,61 | 8,70 | 29,54 | 6,43 |
| #12 `1-2-2-3-3` / Maintien / Toute | 21,49 | 12,20 | 12,20 | 1,69 | 5,59 (23,3 %) | 1,51 | 1,77 | 10,05 | 7,29 | 8,56 | 47,73 | 7,91 | 24,12 | 6,56 |
| #13 `2-2-2-2-3` / Retour / Aucun | 23,21 | 13,11 | 0,00 | 0,00 | 5,66 (23,5 %) | 1,32 | 1,67 | 10,69 | 7,13 | 8,19 | 46,33 | 8,60 | 31,82 | 6,52 |
| #14 `2-2-2-2-3` / Retour / Super | 22,58 | 13,61 | 4,26 | 0,59 | 5,54 (23,1 %) | 1,32 | 1,65 | 10,55 | 7,04 | 8,18 | 46,37 | 8,26 | 29,06 | 6,53 |
| #15 `2-2-2-2-3` / Retour / Toute | 21,15 | 13,90 | 13,90 | 1,93 | 5,16 (21,9 %) | 1,35 | 1,64 | 10,20 | 7,37 | 8,49 | 46,38 | 7,31 | 22,71 | 6,68 |
| #16 `2-2-2-2-3` / Maintien / Aucun | 22,87 | 13,50 | 0,00 | 0,00 | 6,23 (25,8 %) | 1,39 | 1,82 | 10,16 | 6,97 | 8,52 | 46,43 | 8,60 | 31,89 | 6,27 |
| #17 `2-2-2-2-3` / Maintien / Super | 22,28 | 14,02 | 4,43 | 0,59 | 6,05 (25,1 %) | 1,42 | 1,81 | 10,04 | 6,95 | 8,54 | 46,44 | 8,11 | 28,55 | 6,33 |
| #18 `2-2-2-2-3` / Maintien / Toute | 20,79 | 14,33 | 14,33 | 1,92 | 5,49 (23,4 %) | 1,40 | 1,75 | 9,92 | 7,20 | 8,70 | 46,23 | 7,28 | 22,49 | 6,49 |
| #19 `1-1-3-3-3` / Retour / Aucun | 23,49 | 11,34 | 0,00 | 0,00 | 5,70 (23,3 %) | 1,36 | 1,70 | 10,73 | 7,18 | 8,24 | 47,31 | 9,19 | 32,95 | 6,55 |
| #20 `1-1-3-3-3` / Retour / Super | 23,06 | 11,69 | 3,46 | 0,49 | 5,57 (22,8 %) | 1,39 | 1,69 | 10,60 | 7,12 | 8,32 | 47,28 | 8,98 | 30,81 | 6,62 |
| #21 `1-1-3-3-3` / Retour / Toute | 21,71 | 12,23 | 12,23 | 1,73 | 5,29 (22,0 %) | 1,40 | 1,65 | 10,39 | 7,26 | 8,33 | 47,28 | 8,28 | 25,01 | 6,71 |
| #22 `1-1-3-3-3` / Maintien / Aucun | 23,17 | 11,46 | 0,00 | 0,00 | 6,18 (25,2 %) | 1,44 | 1,83 | 10,39 | 7,01 | 8,64 | 47,39 | 9,21 | 32,56 | 6,39 |
| #23 `1-1-3-3-3` / Maintien / Super | 22,80 | 11,94 | 3,57 | 0,46 | 6,05 (24,7 %) | 1,48 | 1,82 | 10,24 | 6,96 | 8,67 | 47,46 | 8,81 | 29,96 | 6,45 |
| #24 `1-1-3-3-3` / Maintien / Toute | 21,52 | 12,61 | 12,61 | 1,71 | 5,59 (23,2 %) | 1,50 | 1,76 | 10,09 | 7,33 | 8,53 | 47,15 | 8,09 | 24,72 | 6,57 |

## 4. Tableau 4 — Survie finale du rayon par Peuple (`/ 11` arbres debout)

### 4.1 `B4_EXPERT` (24 combinaisons)

| Combinaison | Mammifères | Reptiles | Oiseaux | Humains | Entités | Insectes | Écart max−min entre Peuples |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| #1 `1-1-2-3-4` / Retour / Aucun | 6,98 | 7,63 | 5,18 | 6,15 | 7,35 | 5,14 | 2,49 |
| #2 `1-1-2-3-4` / Retour / Super | 7,45 | 7,62 | 5,33 | 6,22 | 7,54 | 5,47 | 2,29 |
| #3 `1-1-2-3-4` / Retour / Toute | 7,92 | 7,97 | 5,80 | 6,54 | 8,29 | 6,04 | 2,49 |
| #4 `1-1-2-3-4` / Maintien / Aucun | 7,28 | 7,73 | 5,18 | 6,13 | 7,42 | 5,25 | 2,55 |
| #5 `1-1-2-3-4` / Maintien / Super | 7,71 | 7,67 | 5,34 | 6,20 | 7,58 | 5,54 | 2,37 |
| #6 `1-1-2-3-4` / Maintien / Toute | 8,12 | 7,91 | 5,86 | 6,52 | 8,20 | 6,04 | 2,34 |
| #7 `1-2-2-3-3` / Retour / Aucun | 7,42 | 7,68 | 5,62 | 6,39 | 7,47 | 5,64 | 2,06 |
| #8 `1-2-2-3-3` / Retour / Super | 7,80 | 7,66 | 5,63 | 6,57 | 7,59 | 5,71 | 2,17 |
| #9 `1-2-2-3-3` / Retour / Toute | 8,11 | 7,85 | 5,93 | 6,85 | 7,85 | 6,33 | 2,18 |
| #10 `1-2-2-3-3` / Maintien / Aucun | 7,60 | 7,79 | 5,59 | 6,45 | 7,55 | 5,61 | 2,20 |
| #11 `1-2-2-3-3` / Maintien / Super | 7,89 | 7,66 | 5,73 | 6,52 | 7,56 | 5,80 | 2,16 |
| #12 `1-2-2-3-3` / Maintien / Toute | 8,36 | 7,78 | 5,98 | 6,77 | 7,76 | 6,30 | 2,38 |
| #13 `2-2-2-2-3` / Retour / Aucun | 7,84 | 8,11 | 6,44 | 7,09 | 7,91 | 6,44 | 1,67 |
| #14 `2-2-2-2-3` / Retour / Super | 8,25 | 8,20 | 6,68 | 7,34 | 8,02 | 6,68 | 1,57 |
| #15 `2-2-2-2-3` / Retour / Toute | 8,67 | 8,24 | 7,10 | 7,68 | 8,23 | 7,37 | 1,57 |
| #16 `2-2-2-2-3` / Maintien / Aucun | 8,13 | 8,18 | 6,47 | 7,15 | 7,91 | 6,46 | 1,72 |
| #17 `2-2-2-2-3` / Maintien / Super | 8,40 | 8,10 | 6,74 | 7,31 | 7,98 | 6,81 | 1,66 |
| #18 `2-2-2-2-3` / Maintien / Toute | 8,89 | 8,25 | 7,17 | 7,59 | 8,24 | 7,35 | 1,72 |
| #19 `1-1-3-3-3` / Retour / Aucun | 7,08 | 7,72 | 5,32 | 6,22 | 7,45 | 5,21 | 2,51 |
| #20 `1-1-3-3-3` / Retour / Super | 7,48 | 7,72 | 5,30 | 6,37 | 7,35 | 5,33 | 2,42 |
| #21 `1-1-3-3-3` / Retour / Toute | 7,79 | 8,00 | 5,47 | 6,59 | 7,88 | 5,83 | 2,53 |
| #22 `1-1-3-3-3` / Maintien / Aucun | 7,25 | 7,76 | 5,22 | 6,22 | 7,34 | 5,26 | 2,54 |
| #23 `1-1-3-3-3` / Maintien / Super | 7,72 | 7,76 | 5,34 | 6,34 | 7,41 | 5,49 | 2,42 |
| #24 `1-1-3-3-3` / Maintien / Toute | 7,96 | 7,93 | 5,56 | 6,52 | 7,85 | 5,83 | 2,40 |

### 4.2 Rappel synthétique sur `B3_ATTENTIF` (24 combinaisons)

Sur les 24 combinaisons, l'écart `max − min` entre Peuples chez `B3_ATTENTIF` s'établit en moyenne à **`1,89`** arbres (plage `1,38` à `2,21`, contre `2,21` sur la référence `#1`). L'ordre moyen des Peuples demeure stable :

| Peuple | Réf. `#1` (`/ 11`) | Moyenne 24 comb. | Min | Max | Moy. `1-1-2-3-4` | Moy. `1-2-2-3-3` | Moy. `2-2-2-2-3` | Moy. `1-1-3-3-3` |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| **Mammifères** | 6,35 | 7,20 | 6,35 | 8,22 | 6,64 | 7,29 | 7,85 | 7,01 |
| **Reptiles** | 7,58 | 7,92 | 7,58 | 8,43 | 7,66 | 7,94 | 8,21 | 7,88 |
| **Oiseaux** | 5,37 | 6,08 | 5,37 | 7,06 | 5,56 | 6,16 | 6,70 | 5,89 |
| **Humains** | 6,05 | 6,72 | 6,02 | 7,69 | 6,19 | 6,78 | 7,37 | 6,54 |
| **Entités** | 6,94 | 7,12 | 6,85 | 7,54 | 7,01 | 7,14 | 7,40 | 6,94 |
| **Insectes** | 5,50 | 6,08 | 5,50 | 7,05 | 5,67 | 6,04 | 6,74 | 5,86 |

## 5. Tableau 5 — Charge physique, fluidité BGA & écart éditorial dans le livret (24 combinaisons)

Compteurs issus du moteur (`phys_ops_par_tour`, `phys_ops_par_partie`, `arrets_bga_par_tour`, `arrets_bga_par_tour_6j`). Chaque paire affiche `B4_EXPERT / B3_ATTENTIF`.

| Combinaison | Manip. phys. / tour (B4 / B3) | Manip. phys. / partie (B4 / B3) | Arrêts BGA / tour moy. (B4 / B3) | Arrêts BGA / tour à 6J (B4 / B3) | Écart descriptif de règle dans le livret |
| --- | :---: | :---: | :---: | :---: | --- |
| #1 `1-1-2-3-4` / Retour / Aucun | 45,23 / 47,75 | 265,2 / 304,1 | 4,16 / 4,66 | 4,45 / 5,02 | Référence active (`main` — aucun écart supplémentaire) |
| #2 `1-1-2-3-4` / Retour / Super | 45,04 / 47,81 | 263,6 / 303,5 | 4,15 / 4,67 | 4,43 / 5,02 | Ajout du geste coucher/redresser sur Parade avec défense > Seuil |
| #3 `1-1-2-3-4` / Retour / Toute | 43,38 / 47,81 | 261,5 / 302,7 | 4,09 / 4,68 | 4,38 / 5,02 | Ajout du geste coucher/redresser sur toute Parade |
| #4 `1-1-2-3-4` / Maintien / Aucun | 44,11 / 46,99 | 257,3 / 299,9 | 4,13 / 4,63 | 4,44 / 4,97 | Suppression du retour en main après Parade (tout Combat unifié, relève au Ménage) |
| #5 `1-1-2-3-4` / Maintien / Super | 43,64 / 47,00 | 257,6 / 299,6 | 4,11 / 4,63 | 4,42 / 4,98 | Suppression du retour en main après Parade (tout Combat unifié, relève au Ménage) ; ajout du geste coucher/redresser sur Parade avec défense > Seuil |
| #6 `1-1-2-3-4` / Maintien / Toute | 41,95 / 47,26 | 257,1 / 299,4 | 4,02 / 4,66 | 4,33 / 5,00 | Suppression du retour en main après Parade (tout Combat unifié, relève au Ménage) ; ajout du geste coucher/redresser sur toute Parade |
| #7 `1-2-2-3-3` / Retour / Aucun | 44,54 / 47,38 | 261,4 / 303,8 | 4,15 / 4,65 | 4,46 / 5,01 | Plateau-rayon seul (`1-2-2-3-3`) |
| #8 `1-2-2-3-3` / Retour / Super | 44,46 / 47,43 | 263,9 / 303,4 | 4,13 / 4,64 | 4,45 / 5,00 | Plateau-rayon seul (`1-2-2-3-3`) ; ajout du geste coucher/redresser sur Parade avec défense > Seuil |
| #9 `1-2-2-3-3` / Retour / Toute | 43,31 / 47,60 | 266,3 / 301,4 | 4,07 / 4,67 | 4,36 / 5,01 | Plateau-rayon seul (`1-2-2-3-3`) ; ajout du geste coucher/redresser sur toute Parade |
| #10 `1-2-2-3-3` / Maintien / Aucun | 43,62 / 46,37 | 255,3 / 298,1 | 4,10 / 4,60 | 4,43 / 4,96 | Plateau-rayon seul (`1-2-2-3-3`) ; suppression du retour en main après Parade (tout Combat unifié, relève au Ménage) |
| #11 `1-2-2-3-3` / Maintien / Super | 43,23 / 46,50 | 258,7 / 298,4 | 4,08 / 4,61 | 4,42 / 4,97 | Plateau-rayon seul (`1-2-2-3-3`) ; suppression du retour en main après Parade (tout Combat unifié, relève au Ménage) ; ajout du geste coucher/redresser sur Parade avec défense > Seuil |
| #12 `1-2-2-3-3` / Maintien / Toute | 42,18 / 46,84 | 260,3 / 295,8 | 4,01 / 4,64 | 4,35 / 4,99 | Plateau-rayon seul (`1-2-2-3-3`) ; suppression du retour en main après Parade (tout Combat unifié, relève au Ménage) ; ajout du geste coucher/redresser sur toute Parade |
| #13 `2-2-2-2-3` / Retour / Aucun | 44,12 / 47,15 | 253,5 / 298,9 | 4,13 / 4,63 | 4,43 / 4,99 | Plateau-rayon seul (`2-2-2-2-3`) |
| #14 `2-2-2-2-3` / Retour / Super | 44,26 / 47,28 | 253,2 / 298,2 | 4,11 / 4,63 | 4,42 / 4,99 | Plateau-rayon seul (`2-2-2-2-3`) ; ajout du geste coucher/redresser sur Parade avec défense > Seuil |
| #15 `2-2-2-2-3` / Retour / Toute | 42,66 / 47,43 | 254,9 / 294,2 | 4,03 / 4,67 | 4,34 / 5,01 | Plateau-rayon seul (`2-2-2-2-3`) ; ajout du geste coucher/redresser sur toute Parade |
| #16 `2-2-2-2-3` / Maintien / Aucun | 42,95 / 46,00 | 246,8 / 292,7 | 4,08 / 4,58 | 4,39 / 4,96 | Plateau-rayon seul (`2-2-2-2-3`) ; suppression du retour en main après Parade (tout Combat unifié, relève au Ménage) |
| #17 `2-2-2-2-3` / Maintien / Super | 42,59 / 46,24 | 249,1 / 292,6 | 4,04 / 4,59 | 4,36 / 4,98 | Plateau-rayon seul (`2-2-2-2-3`) ; suppression du retour en main après Parade (tout Combat unifié, relève au Ménage) ; ajout du geste coucher/redresser sur Parade avec défense > Seuil |
| #18 `2-2-2-2-3` / Maintien / Toute | 41,45 / 46,60 | 250,3 / 288,5 | 3,98 / 4,63 | 4,30 / 4,99 | Plateau-rayon seul (`2-2-2-2-3`) ; suppression du retour en main après Parade (tout Combat unifié, relève au Ménage) ; ajout du geste coucher/redresser sur toute Parade |
| #19 `1-1-3-3-3` / Retour / Aucun | 44,60 / 47,40 | 260,5 / 303,8 | 4,15 / 4,65 | 4,45 / 5,01 | Plateau-rayon seul (`1-1-3-3-3`) |
| #20 `1-1-3-3-3` / Retour / Super | 44,65 / 47,54 | 264,2 / 304,2 | 4,15 / 4,65 | 4,42 / 5,01 | Plateau-rayon seul (`1-1-3-3-3`) ; ajout du geste coucher/redresser sur Parade avec défense > Seuil |
| #21 `1-1-3-3-3` / Retour / Toute | 43,39 / 47,60 | 263,1 / 301,0 | 4,09 / 4,67 | 4,37 / 5,02 | Plateau-rayon seul (`1-1-3-3-3`) ; ajout du geste coucher/redresser sur toute Parade |
| #22 `1-1-3-3-3` / Maintien / Aucun | 43,73 / 46,40 | 257,3 / 298,3 | 4,12 / 4,60 | 4,43 / 4,97 | Plateau-rayon seul (`1-1-3-3-3`) ; suppression du retour en main après Parade (tout Combat unifié, relève au Ménage) |
| #23 `1-1-3-3-3` / Maintien / Super | 43,49 / 46,56 | 257,0 / 299,2 | 4,11 / 4,61 | 4,42 / 4,98 | Plateau-rayon seul (`1-1-3-3-3`) ; suppression du retour en main après Parade (tout Combat unifié, relève au Ménage) ; ajout du geste coucher/redresser sur Parade avec défense > Seuil |
| #24 `1-1-3-3-3` / Maintien / Toute | 42,30 / 46,89 | 258,0 / 296,9 | 4,03 / 4,65 | 4,35 / 5,00 | Plateau-rayon seul (`1-1-3-3-3`) ; suppression du retour en main après Parade (tout Combat unifié, relève au Ménage) ; ajout du geste coucher/redresser sur toute Parade |

## 6. Contrôles croisés `comparer --robuste` & sans convention d'appariement (Mission 4B)

Écart = `variante − référence` en arbres au score officiel (seuil d'intérêt : `1,0` arbre). Les colonnes `Éveil`, `Sommeil` et `Double` indiquent `référence → variante` (% des parties). Référence : jeu par défaut `main` (`1-1-2-3-4`, `Retour`, `Aucun`).

### 6.1 Effet propre de `parade_maintien=true` (`tir/d3a-axe-maintien`, 11 520 parties)

| Bot / objectif | Écart [IC95] (arbres) | Réf. | Fins ant. (Δ pts) | Éveil % | Sommeil % | Double % | Paires | Verdict |
| --- | --- | ---: | ---: | :---: | :---: | :---: | ---: | --- |
| `B4_EXPERT` / sans bonus | +0,22 [+0,03 ; +0,41] | 31,06 | 20,70 % (−0,6) | 0,13 → 0,20 | 20,57 → 19,92 | 0,00 → 0,00 | 1 536 | `NEGLIGEABLE` (PRECISION_ATTEINTE) |
| `B4_EXPERT` / avec bonus | +0,31 [+0,09 ; +0,54] | 32,80 | 42,90 % (+0,2) | 7,81 → 9,51 | 34,83 → 33,27 | 0,26 → 0,33 | 1 536 | `NEGLIGEABLE` (PRECISION_ATTEINTE) |
| `B4_EXPERT` / prioritaire | +0,53 [+0,30 ; +0,77] | 33,76 | 48,89 % (+1,8) | 8,33 → 9,31 | 39,71 → 40,62 | 0,85 → 0,78 | 1 536 | `NEGLIGEABLE` (PRECISION_ATTEINTE) |
| `B3_ATTENTIF` / sans bonus | +0,12 [−0,13 ; +0,37] | 32,77 | 24,74 % (−1,0) | 0,00 → 0,00 | 24,74 → 23,70 | 0,00 → 0,00 | 384 | `NEGLIGEABLE` (PRECISION_ATTEINTE) |
| `B3_ATTENTIF` / avec bonus | +0,08 [−0,14 ; +0,30] | 32,45 | 23,18 % (−1,8) | 0,78 → 1,04 | 22,40 → 20,31 | 0,00 → 0,00 | 384 | `NEGLIGEABLE` (PRECISION_ATTEINTE) |
| `B3_ATTENTIF` / prioritaire | +0,23 [+0,00 ; +0,46] | 32,03 | 34,11 % (+0,3) | 9,11 → 9,90 | 25,00 → 24,48 | 0,00 → 0,00 | 384 | `NEGLIGEABLE` (PRECISION_ATTEINTE) |

Robustesse : **`ROBUSTE`** (6 cellule(s), heuristique, recherche).

### 6.2 Effet propre de `parade_couche=super` (`tir/d3a-axe-super`, 10 368 parties)

| Bot / objectif | Écart [IC95] (arbres) | Réf. | Fins ant. (Δ pts) | Éveil % | Sommeil % | Double % | Paires | Verdict |
| --- | --- | ---: | ---: | :---: | :---: | :---: | ---: | --- |
| `B4_EXPERT` / sans bonus | +0,94 [+0,66 ; +1,22] | 31,06 | 20,70 % (−0,1) | 0,13 → 0,07 | 20,57 → 20,51 | 0,00 → 0,00 | 1 536 | `EFFET_POSITIF` (PLAFOND_DE_PAIRES) |
| `B4_EXPERT` / avec bonus | +0,51 [+0,22 ; +0,81] | 32,80 | 42,90 % (−3,7) | 7,81 → 7,55 | 34,83 → 31,32 | 0,26 → 0,33 | 1 536 | `NEGLIGEABLE` (PLAFOND_DE_PAIRES) |
| `B4_EXPERT` / prioritaire | +0,56 [+0,27 ; +0,85] | 33,76 | 48,89 % (−0,7) | 8,33 → 8,85 | 39,71 → 38,67 | 0,85 → 0,65 | 1 536 | `NEGLIGEABLE` (PLAFOND_DE_PAIRES) |
| `B3_ATTENTIF` / sans bonus | +0,41 [+0,24 ; +0,58] | 32,77 | 24,74 % (+1,3) | 0,00 → 0,00 | 24,74 → 26,04 | 0,00 → 0,00 | 384 | `NEGLIGEABLE` (PRECISION_ATTEINTE) |
| `B3_ATTENTIF` / avec bonus | +0,20 [−0,04 ; +0,43] | 32,73 | 25,00 % (+0,0) | 0,00 → 0,00 | 25,00 → 25,00 | 0,00 → 0,00 | 96 | `NEGLIGEABLE` (PRECISION_ATTEINTE) |
| `B3_ATTENTIF` / prioritaire | +0,39 [+0,15 ; +0,62] | 32,22 | 29,17 % (+0,0) | 5,21 → 5,21 | 23,96 → 23,96 | 0,00 → 0,00 | 96 | `NEGLIGEABLE` (PRECISION_ATTEINTE) |

Robustesse : **`DEPEND_DU_BOT_OU_DE_L_OBJECTIF`** (6 cellule(s), heuristique, recherche).

### 6.3 Effet propre de `parade_couche=toute` (`tir/d3a-axe-toute`, 13 824 parties)

| Bot / objectif | Écart [IC95] (arbres) | Réf. | Fins ant. (Δ pts) | Éveil % | Sommeil % | Double % | Paires | Verdict |
| --- | --- | ---: | ---: | :---: | :---: | :---: | ---: | --- |
| `B4_EXPERT` / sans bonus | +3,91 [+3,59 ; +4,23] | 31,06 | 20,70 % (+2,5) | 0,13 → 0,13 | 20,57 → 23,11 | 0,00 → 0,00 | 1 536 | `EFFET_POSITIF` (PLAFOND_DE_PAIRES) |
| `B4_EXPERT` / avec bonus | +2,55 [+2,21 ; +2,89] | 32,80 | 42,90 % (−7,2) | 7,81 → 7,36 | 34,83 → 28,26 | 0,26 → 0,13 | 1 536 | `EFFET_POSITIF` (PLAFOND_DE_PAIRES) |
| `B4_EXPERT` / prioritaire | +2,11 [+1,77 ; +2,46] | 33,76 | 48,89 % (−6,2) | 8,33 → 10,74 | 39,71 → 30,99 | 0,85 → 0,91 | 1 536 | `EFFET_POSITIF` (PLAFOND_DE_PAIRES) |
| `B3_ATTENTIF` / sans bonus | +1,62 [+1,40 ; +1,85] | 32,71 | 24,48 % (+3,1) | 0,00 → 0,00 | 24,48 → 27,60 | 0,00 → 0,00 | 768 | `EFFET_POSITIF` (PRECISION_ATTEINTE) |
| `B3_ATTENTIF` / avec bonus | +1,60 [+1,36 ; +1,84] | 32,36 | 21,61 % (+2,6) | 0,52 → 1,17 | 21,09 → 23,05 | 0,00 → 0,00 | 768 | `EFFET_POSITIF` (PRECISION_ATTEINTE) |
| `B3_ATTENTIF` / prioritaire | +1,76 [+1,52 ; +2,00] | 31,96 | 33,07 % (+5,9) | 8,46 → 11,85 | 24,35 → 26,56 | 0,26 → 0,52 | 768 | `EFFET_POSITIF` (PRECISION_ATTEINTE) |

Robustesse : **`ROBUSTE`** (6 cellule(s), heuristique, recherche).

### 6.4 Contrôle sans convention d'appariement sur `parade_maintien=true` + `parade_couche=super` (`tir/d3a-sans-appariement`, 4 608 parties)

| Bot / objectif | Écart [IC95] (arbres) | Réf. | Fins ant. (Δ pts) | Éveil % | Sommeil % | Double % | Paires | Verdict |
| --- | --- | ---: | ---: | :---: | :---: | :---: | ---: | --- |
| `B4_SANS_APPARIEMENT` / avec bonus | +1,25 [+1,00 ; +1,51] | 29,65 | 22,59 % (−1,5) | 1,11 → 0,91 | 21,35 → 19,99 | 0,13 → 0,20 | 1 536 | `EFFET_POSITIF` (PLAFOND_DE_PAIRES) |
| `B3_SANS_APPARIEMENT` / avec bonus | +0,64 [+0,42 ; +0,85] | 32,34 | 22,79 % (+0,3) | 0,39 → 0,65 | 22,40 → 22,40 | 0,00 → 0,00 | 768 | `NEGLIGEABLE` (PRECISION_ATTEINTE) |

Robustesse : **`DEPEND_DU_BOT_OU_DE_L_OBJECTIF`** (2 cellule(s), heuristique, recherche).

Mise en regard factuelle avec la combinaison `#5 (1-1-2-3-4 / Maintien / Super)` de `banc-d3a` (avec convention d'appariement, `EQUILIBRE` avec bonus) : `B4_EXPERT` `+1,04` [+0,67 ; +1,41] (contre `+1,25` sans appariement) et `B3_ATTENTIF` `+0,46` [+0,27 ; +0,65] (contre `+0,64` sans appariement).

## 7. Limites méthodologiques & Traçabilité complète

### 7.1 Limites méthodologiques

1. **Joueurs simulés uniquement.** Toutes les mesures proviennent des profils `B1_DEBUTANT`, `B3_ATTENTIF`, `B4_EXPERT` et de leurs témoins sans appariement (`bots/valuation.py`), sans communication orale ni planification humaine multi-tours. Elles ne mesurent ni le plaisir de jeu, ni la lisibilité sur table, ni la fluidité ressentie du geste coucher/redresser.
2. **Échantillonnage différent entre `banc-d3a` et `comparer --robuste`.** `banc-d3a` évalue les 24 combinaisons sur `1 024` paires CRN stratifiées également sur les 8 couples `{NORMAL, DIFFICILE} × {3, 4, 5, 6}` avec un seul objectif (`EQUILIBRE` avec bonus), tandis que `comparer --robuste` croise 2 familles de bots × 3 objectifs et s'arrête soit à la précision cible (`0,25` arbre), soit au plafond de `1 536` paires.
3. **Effet de `#03 L'Atèle` sous `parade_maintien=true`.** Le code de la tuile `#03` est volontairement conservé à l'identique dans le moteur ; sous `parade_maintien=true`, son effet de maintien après Parade devient simplement redondant.
4. **Portée des compteurs physiques et BGA.** Les colonnes du Tableau 5 comptabilisent les opérations élémentaires et arrêts BGA modélisés par le moteur ; elles servent à comparer les variantes entre elles à protocole identique, pas à estimer une durée réelle en minutes autour d'une table.
5. **Décomposition de la charge de la machine couchée.** `% Parades couchant` est exprimé en proportion de toutes les machines entrées sur la piste ; les gestes de couchage (`+1` sur Parade couchante) et de redressement (`+2` à l'Ouverture) sont intégrés à `Manip. phys. / tour` et `Manip. phys. / partie`.

### 7.2 Traçabilité des 12 tirs (`PyPy 3.11.17`, 4 cœurs)

- **Base `main` (référence `#1`) :** `df0c8725813ad8eaf4ab3d3b37662fbc32ab600a`
- **Branche d'essai :** `essai-parade-pistes-d3a`
  - **Commit 1 (moteur seul) :** `a16c285b7656b098a68f2b81090b2dbdb1a069fa`
  - **Commit 2 (bots génériques) :** `e16ce2542dab5b086c507d7af24b9ae299af17e3`
- **Empreinte `empreinte_moteur_bots` (identique sur les 12 tirs) :** `ec5d023a0dee793c8f8c9b04e1de7e63c58d924d6c5d78b7c44018d6edb02618` (préfixe court `engine_bots_sha256` dans `comparer` : `ec5d023a0dee793c`).
- **Intangibilité :** `git diff --stat origin/main...HEAD -- docs/sources_v9/ tests/temoins_rc5.json` vide.

| Branche tir | Commit tir | Parties | Durée (s) | Code | Question |
| --- | --- | ---: | ---: | ---: | --- |
| `tir/d3a-p1-retour` | `145b05a` | 9 216 | 430,3 | 0 | Banc D3A piste 1-1-2-3-4 avec retour des Defenseurs (3 cas) |
| `tir/d3a-p1-maintien` | `703e47d` | 12 288 | 526,0 | 0 | Banc D3A piste 1-1-2-3-4 avec maintien des Defenseurs (3 cas) |
| `tir/d3a-p2-retour` | `04bc7d1` | 12 288 | 393,2 | 0 | Banc D3A piste 1-2-2-3-3 avec retour des Defenseurs (3 cas) |
| `tir/d3a-p2-maintien` | `0d6b3ac` | 12 288 | 388,0 | 0 | Banc D3A piste 1-2-2-3-3 avec maintien des Defenseurs (3 cas) |
| `tir/d3a-p3-retour` | `d9d0f96` | 12 288 | 369,2 | 0 | Banc D3A piste 2-2-2-2-3 avec retour des Defenseurs (3 cas) |
| `tir/d3a-p3-maintien` | `a9b52a1` | 12 288 | 478,2 | 0 | Banc D3A piste 2-2-2-2-3 avec maintien des Defenseurs (3 cas) |
| `tir/d3a-p4-retour` | `9b50238` | 12 288 | 378,9 | 0 | Banc D3A piste 1-1-3-3-3 avec retour des Defenseurs (3 cas) |
| `tir/d3a-p4-maintien` | `6401fce` | 12 288 | 321,7 | 0 | Banc D3A piste 1-1-3-3-3 avec maintien des Defenseurs (3 cas) |
| `tir/d3a-axe-maintien` | `e4710ec` | 11 520 | 635,6 | 0 | Effet propre de parade_maintien=true (6 cellules B4/B3 x 3 objectifs) |
| `tir/d3a-axe-super` | `01497e9` | 10 368 | 995,8 | 0 | Effet propre de parade_couche=super (6 cellules B4/B3 x 3 objectifs) |
| `tir/d3a-axe-toute` | `14b9c67` | 13 824 | 1 175,5 | 0 | Effet propre de parade_couche=toute (6 cellules B4/B3 x 3 objectifs) |
| `tir/d3a-sans-appariement` | `391e49d` | 4 608 | 188,5 | 0 | Controle sans convention d'appariement sur maintien + super |
| **Total (12 tirs)** | — | **135 552** | **6 281,0** | **12/12 `0`** | 8 tirs `banc-d3a` (24 comb.) + 4 tirs `comparer` |
