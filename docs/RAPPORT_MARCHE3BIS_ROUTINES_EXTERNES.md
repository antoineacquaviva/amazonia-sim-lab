# Rapport Marche 3bis — Recettes des deux études externes (complément aux automates `A1..A6`)

Étalon unique : Mode unique v1.0 (Départ 2-2 à 1 Insecte, 197 tables / 579 départs Présage), celui de `docs/RAPPORT_MARCHE3BIS_AUTOMATES.md`.
Exécution PyPy 3.11 par tir à la demande (`EXPLORATION_M2_M3`, `holdout_violations = 0`, `dnr = 0`), avec les plans et la graine `20261229` de `tir-m3bis-recette-a1-a6` et de `tir-m3bis-clandestin-a1..a6`.
Volume des 5 tirs de ce complément : **30 816** parties (`20 176` en tables homogènes, `7 760` en sept tours pleins, `2 880` en tables mixtes).
Code mesuré : `bots/routines_externes.py`, branche `feat/m3bis-routines-externes` (commit `08825b7`), posée sur la tête `25b7c6b` de `feat/4quater-v1-candidat`.

## 1. Objet

Les deux consultations externes du 30 décembre 2026 (« Jusqu'où peut-on jouer en automatique ? » et « Robustesse face aux routines de jeu automatiques ») avaient trouvé, sur le candidat F1 (`8706cbe`), des recettes automatiques plus efficaces que la table attentive. Ces recettes ne figuraient pas dans la bibliothèque `A1..A6`. Ce rapport les rejoue sur le candidat scellé, avec les mêmes instruments et les mêmes départs, pour que le contrôle des trois signaux `C.7` porte aussi sur elles. Il mesure ; il ne propose aucune règle.

## 2. Recettes mesurées

| Profil | Origine | Convention sur les deux faces du second Défenseur | Principe |
| --- | --- | --- | --- |
| `E1_SECRET_NU` | Étude 1, niveau 1 | non | Chaque pion vise l'arrivée de sa machine secrète, même si un Piège ou un Anneau la neutralisera ; à défaut, parcelle 4 chez soi. Toujours Tenir. |
| `E1_PAS_DEVANT` | Étude 1, niveau 1 | non | Secret équipé, mais le pion sans cible se poste une parcelle boisée devant sa propre Abatteuse. |
| `R12` | Étude 2, niveau 1 | non | Chaque pion vise l'arrivée de sa machine secrète ; à défaut, une parcelle devant sa machine la plus avancée. Duel sur la cible, Piège de réserve devant la machine, toujours Tenir. |
| `E1_SECRET_EQUIPE` | Étude 1, niveau 1 | non | Secret nu, plus le Duel dès la première pose en forêt et, à chaque Accalmie, un Piège de réserve sur un Cœur libre. |
| `R35` | Étude 2, niveau 3 | oui | Cible du secret, sans Duel ni Piège ; convention « chacun rentre défendre chez soi ». |
| `E1_RELAIS` | Étude 1, niveau 2 | oui | Secret équipé ; sans machine, le second pion reste « En réflexion » puis rejoint la pose fixée la plus proche du Cœur. |
| `R31` | Étude 2, niveau 3 | oui | Cible du secret, Duel, Piège ; convention « renforts libres ». |
| `E1_HARPIE` | Étude 1, niveau 2 | non | Secret équipé ; toute la table bâtit la Harpie féroce au premier tour, puis deux joueurs la servent en première vague et elle Oublie dès que possible. |
| `R30` | Étude 2, niveau 3 | oui | Cible du secret, Duel, Piège ; convention « chacun rentre défendre chez soi ». |
| `E1_APPEL` | Étude 1, niveau 3 | oui | Secret équipé ; une défense incomplète reste « En réflexion » sur sa cible, et les pions libres la rejoignent. |
| `R32` | Étude 2, niveau 3 | oui | Cible du secret, Duel, Piège ; les deux conventions ensemble. |
| `R33` | Étude 2, niveau 3 | oui | Comme `R32`, avec le pion sans cible posté une parcelle devant sa machine la plus avancée. |
| `R33_SANS_TENIR` | Sonde | oui | `R33` qui ne couche jamais de Défenseur pour Tenir. |

Aucune de ces recettes ne lit autre chose que sa `PlayerObservation` et les actions légales : ni déroulement, ni barème. Les cinq recettes sans convention ne demandent aucun signal entre joueurs ; `E1_HARPIE` demande seulement que la table sache d'avance quelle Carte bâtir.

## 3. Fidélité aux études

- **Étude 2, reprise du code de son annexe.** Les `2 328` parties brutes publiées (`R10`, `R12`, `R33`, moteur `8706cbe`, grille `S_final`) ont été rejouées une à une. `R10` et `R12` : `776` parties sur `776` identiques. `R33` : `752` sur `776`, soit 74,26 % contre 74,21 % publié. Les 24 écarts viennent d'une seule retouche : l'étude départageait certains cas d'après l'indice de siège, remplacé ici par l'ordre universel des Peuples ; avec le départage d'origine remis, les `776` parties sont identiques.
- **Étude 1, recodée d'après son texte** (son annexe n'était pas disponible). Rejouées dans les conditions de l'étude sur 197 départs naturels, les recettes donnent : Secret nu 56,1 % (54,4 % publié), Secret équipé 64,6 % (62,8 %), Pas devant 62,8 % (61,8 %), Relais 65,9 % (63,9 %, avec 2,1 secondes poses déplacées par partie des deux côtés), Harpie sous Sommeil 71,5 % sur les 66 couples table–Présage que l'étude décrit (70,8 %). **Appel fait exception** : 70,8 % contre 65,4 % publié, avec 5,4 secondes poses déplacées par partie contre 9,2. Les chiffres d'`E1_APPEL` se lisent donc comme ceux de cette relecture, pas comme ceux de l'étude.
- **Non repris :** la routine `R42` de l'étude 2 (chantier tournant), qui dépend de la numérotation des sièges.

## 4. Épreuve 1 — Recette collective (tables homogènes)

### 4.1. Cadran « Degré de sophistication × Valeur apportée »

Les colonnes `3J`, `4J`, `5J` et `6J` restent séparées. Les lignes « Repère » sont recopiées du rapport des automates ; la ligne `A3_SENTINELLE_SECRET` a été recalculée ici et retombe sur les mêmes valeurs, ce qui contrôle la méthode.

| Profil | Niveau | 3J | 4J | 5J | 6J | Global | Écart vs `B3_ATTENTIF` | Écart vs `B6_ROLLOUT` x1 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `B0_UNIFORME` | Repère : Aléatoire légal uniforme | 33,8 % | 32,6 % | 31,7 % | 30,8 % | 31,8 % | −29,7 pts | −37,6 pts |
| `B1_DEBUTANT` | Repère : Débutant myope | 55,3 % | 53,5 % | 54,0 % | 52,7 % | 53,6 % | −7,9 pts | −15,8 pts |
| `B3_ATTENTIF` | Repère : Table attentive | 63,0 % | 62,3 % | 61,3 % | 60,8 % | 61,5 % | +0,0 pts | −7,9 pts |
| `B4_EXPERT` | Repère : Expert recherche | 62,8 % | 62,6 % | 62,7 % | 64,2 % | 63,1 % | +1,6 pts | −6,3 pts |
| `B6_ROLLOUT` | Repère : Anticipation, déroulement x1 | 68,1 % | 68,7 % | 69,7 % | 70,0 % | 69,4 % | +7,9 pts | +0,0 pts |
| `B6_ROLLOUT_X2` | Repère : Anticipation, déroulement x2 | 71,9 % | 71,5 % | 74,1 % | 73,1 % | 73,0 % | +11,5 pts | +3,6 pts |
| `B6_ROLLOUT_X4` | Repère : Anticipation, déroulement x4 | 77,2 % | 78,3 % | 78,6 % | 78,9 % | 78,5 % | +17,0 pts | +9,1 pts |
| `A3_SENTINELLE_SECRET` | Automate le plus élevé de `A1..A6` | 57,4 % | 55,5 % | 55,0 % | 57,5 % | 56,1 % | −5,4 pts | −13,3 pts |
| `A6_COIN_DE_NAPPE` | Automate, micro-recette à convention | 54,2 % | 54,4 % | 54,1 % | 54,5 % | 54,3 % | −7,2 pts | −15,1 pts |
| `E1_SECRET_NU` | Étude 1, niveau 1, sans convention | 55,7 % | 53,5 % | 54,0 % | 55,9 % | 54,6 % | −6,9 pts | −14,8 pts |
| `E1_PAS_DEVANT` | Étude 1, niveau 1, sans convention | 63,4 % | 61,0 % | 60,7 % | 62,5 % | 61,6 % | +0,1 pts | −7,8 pts |
| `R12` | Étude 2, niveau 1, sans convention | 64,0 % | 60,5 % | 62,3 % | 63,4 % | 62,4 % | +0,9 pts | −7,0 pts |
| `E1_SECRET_EQUIPE` | Étude 1, niveau 1, sans convention | 63,9 % | 62,2 % | 62,0 % | 63,6 % | 62,7 % | +1,2 pts | −6,7 pts |
| `R35` | Étude 2, niveau 3, avec convention | 64,9 % | 60,8 % | 62,6 % | 64,3 % | 62,9 % | +1,4 pts | −6,5 pts |
| `E1_RELAIS` | Étude 1, niveau 2, avec convention | 66,8 % | 63,6 % | 62,5 % | 63,8 % | 63,6 % | +2,1 pts | −5,8 pts |
| `R31` | Étude 2, niveau 3, avec convention | 67,4 % | 64,8 % | 63,3 % | 64,1 % | 64,3 % | +2,8 pts | −5,1 pts |
| `E1_HARPIE` | Étude 1, niveau 2, sans convention | 66,5 % | 64,9 % | 64,2 % | 64,4 % | 64,7 % | +3,2 pts | −4,7 pts |
| `R30` | Étude 2, niveau 3, avec convention | 69,6 % | 66,5 % | 67,5 % | 69,3 % | 68,0 % | +6,5 pts | −1,4 pts |
| `E1_APPEL` | Étude 1, niveau 3, avec convention | 70,8 % | 70,3 % | 68,5 % | 70,2 % | 69,7 % | +8,2 pts | +0,3 pts |
| `R32` | Étude 2, niveau 3, avec convention | 72,1 % | 68,8 % | 70,0 % | 71,3 % | 70,4 % | +8,9 pts | +1,0 pts |
| `R33` | Étude 2, niveau 3, avec convention | 74,0 % | 72,5 % | 74,2 % | 75,6 % | 74,2 % | +12,7 pts | +4,8 pts |

### 4.2. Fins de partie et extrêmes

| Profil | Parties | T1-T3 | T4 | T5-T6 | T7 | <15 % | >95 % | Tables >75 % (sur 197) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `A3_SENTINELLE_SECRET` | 1552 | 84 | 325 | 513 | 630 | 0 | 10 | 9 |
| `E1_SECRET_NU` | 1552 | 106 | 341 | 486 | 619 | 0 | 5 | 10 |
| `E1_PAS_DEVANT` | 1552 | 53 | 199 | 514 | 786 | 0 | 7 | 27 |
| `R12` | 1552 | 109 | 341 | 474 | 628 | 0 | 21 | 30 |
| `E1_SECRET_EQUIPE` | 1552 | 93 | 256 | 511 | 692 | 0 | 15 | 28 |
| `R35` | 1552 | 178 | 482 | 337 | 555 | 0 | 20 | 38 |
| `E1_RELAIS` | 1552 | 100 | 271 | 496 | 685 | 0 | 17 | 35 |
| `R31` | 1552 | 71 | 379 | 489 | 613 | 0 | 23 | 42 |
| `E1_HARPIE` | 1552 | 48 | 173 | 554 | 777 | 0 | 14 | 36 |
| `R30` | 1552 | 169 | 496 | 334 | 553 | 0 | 30 | 54 |
| `E1_APPEL` | 1552 | 150 | 373 | 441 | 588 | 0 | 61 | 70 |
| `R32` | 1552 | 222 | 501 | 292 | 537 | 0 | 47 | 69 |
| `R33` | 1552 | 396 | 467 | 160 | 529 | 0 | 118 | 95 |

### 4.3. Sous les six Présages d'Éveil et sous les trois Présages de Sommeil

Score moyen, et part des parties arrêtées avant le tour 7, les deux plans réunis.

| Profil | Score sous Éveil | Arrêts T1–T6 sous Éveil | Score sous Sommeil | Arrêts T1–T6 sous Sommeil |
| --- | --- | --- | --- | --- |
| `A3_SENTINELLE_SECRET` | 62,5 % | 90,2 % | 43,9 % | 0,0 % |
| `E1_SECRET_NU` | 60,0 % | 89,8 % | 42,2 % | 0,0 % |
| `E1_PAS_DEVANT` | 65,8 % | 75,9 % | 53,0 % | 0,0 % |
| `R12` | 68,3 % | 89,8 % | 50,4 % | 0,0 % |
| `E1_SECRET_EQUIPE` | 67,3 % | 83,7 % | 52,5 % | 0,0 % |
| `R35` | 71,2 % | 97,0 % | 47,5 % | 0,0 % |
| `E1_RELAIS` | 68,2 % | 84,1 % | 53,0 % | 0,0 % |
| `R31` | 71,0 % | 92,2 % | 51,6 % | 0,0 % |
| `E1_HARPIE` | 67,9 % | 62,1 % | 58,4 % | 29,4 % |
| `R30` | 76,0 % | 97,4 % | 53,5 % | 0,0 % |
| `E1_APPEL` | 75,2 % | 93,8 % | 57,5 % | 0,0 % |
| `R32` | 78,7 % | 98,7 % | 55,3 % | 0,0 % |
| `R33` | 83,2 % | 99,1 % | 57,4 % | 0,0 % |

## 5. Deux sondes de diagnostic

### 5.1. Sept tours pleins, sans arrêt par le Présage (`--sans-arret-presage`)

| Profil | Avec arrêt, plan naturel | Avec arrêt, plan forcé | Sept tours pleins, plan naturel | Sept tours pleins, plan forcé |
| --- | --- | --- | --- | --- |
| `B3_ATTENTIF` | 61,3 % | 61,8 % | 61,9 % | 62,7 % |
| `A3_SENTINELLE_SECRET` | 55,8 % | 56,4 % | 44,5 % | 44,6 % |
| `R12` | 62,5 % | 62,3 % | 51,1 % | 51,2 % |
| `E1_SECRET_EQUIPE` | 63,3 % | 62,2 % | 54,7 % | 53,7 % |
| `R33` | 73,9 % | 74,5 % | 57,6 % | 57,8 % |

### 5.2. La même recette sans jamais Tenir

| Profil | 3J | 4J | 5J | 6J | Global | Parties arrêtées avant le tour 5 |
| --- | --- | --- | --- | --- | --- | --- |
| `R33` | 74,0 % | 72,5 % | 74,2 % | 75,6 % | 74,2 % | 55,6 % |
| `R33_SANS_TENIR` | 58,6 % | 57,3 % | 55,7 % | 56,4 % | 56,6 % | 22,0 % |

## 6. Épreuve 2 — Passager clandestin (`1` automate + `N-1` `B6_ROLLOUT`)

Score de la table mixte selon le Peuple tenu par l'automate (`160` parties par cellule), et Arbres restants par secteur. Repère : sur ces mêmes paires, la table pure `B6_ROLLOUT` se situe vers 69,3 % (déduit du rapport des automates : score de ses tables mixtes, corrigé de l'écart apparié qu'il publie). L'écart apparié exact demande les journaux des tirs, qui n'ont pas pu être relus ici.

| Automate | Table mixte | M | R | O | H | E | I | Arbres, secteur de l'automate | Arbres, secteurs partenaires |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `R33` | 63,3 % | 62,9 % | 62,6 % | 64,1 % | 61,2 % | 64,5 % | 64,7 % | 7,79 | 6,04 |
| `R12` | 66,1 % | 67,8 % | 66,9 % | 67,7 % | 63,3 % | 66,0 % | 65,0 % | 7,74 | 6,31 |
| `E1_SECRET_EQUIPE` | 65,5 % | 64,1 % | 72,8 % | 64,0 % | 62,5 % | 65,5 % | 63,8 % | 7,43 | 6,29 |
| `A1_GARDIEN_COEUR` | 61,9 % | 62,8 % | 60,8 % | 63,0 % | 61,6 % | 62,9 % | 60,5 % | 6,78 | 5,97 |
| `A2_BLOQUEUR_CONTACT` | 62,3 % | 60,5 % | 65,4 % | 63,6 % | 60,4 % | 63,3 % | 60,7 % | 6,69 | 6,01 |
| `A3_SENTINELLE_SECRET` | 64,4 % | 63,4 % | 63,7 % | 66,3 % | 63,5 % | 65,2 % | 64,6 % | 7,36 | 6,20 |
| `A4_BATISSEUR_MECANIQUE` | 63,3 % | 62,5 % | 62,7 % | 62,7 % | 64,9 % | 66,0 % | 60,9 % | 5,67 | 6,30 |
| `A5_OBSEDE_REVES` | 64,0 % | 61,8 % | 63,2 % | 65,7 % | 67,6 % | 64,2 % | 61,6 % | 5,70 | 6,41 |
| `A6_COIN_DE_NAPPE` | 65,6 % | 66,3 % | 68,1 % | 65,3 % | 64,0 % | 65,8 % | 64,5 % | 7,02 | 6,40 |

## 7. Contrôle factuel des 3 signaux d'alerte (`C.7`), recettes externes comprises

### Alerte 1 — Plafond trop bas
- Sans aucune convention : `R12` à 62,4 % et `E1_SECRET_EQUIPE` à 62,7 %, contre `B3_ATTENTIF` à 61,5 % (+0,9 pts et +1,2 pts). Elles comblent 81 % et 82 % de l'écart entre `B0_UNIFORME` et `B6_ROLLOUT` x1, 66 % et 66 % de l'écart jusqu'à `B6_ROLLOUT_X4`.
- Avec une convention sur les deux faces : `R33` à 74,2 %, soit +12,7 pts sur `B3_ATTENTIF`, +4,8 pts sur `B6_ROLLOUT` x1, +1,2 pts sur `B6_ROLLOUT_X2` et −4,3 pts sur `B6_ROLLOUT_X4` ; elle comble 91 % de l'écart entre `B0_UNIFORME` et `B6_ROLLOUT_X4`. `E1_APPEL` est à 69,7 % (sous la réserve de la section 3).
- Rappel : la routine la plus élevée de `A1..A6` est `A3_SENTINELLE_SECRET` à 56,1 %.

### Alerte 2 — Faille locale (> 75 %) ou déclenchement massif d'un Présage
- `R33` : 95 tables naturelles sur 197 au-dessus de 75 % ; 118 parties sur 1552 au-dessus de 95 % ; 55,6 % des parties arrêtées avant le tour 5 ; 99,1 % d'arrêts `T1–T6` sous les six Présages d'Éveil, pour un score de 83,2 %, contre 57,4 % sous Sommeil.
- Sans convention, `R12` : 30 tables au-dessus de 75 % et 89,8 % d'arrêts `T1–T6` sous Éveil ; `E1_SECRET_EQUIPE` : 28 tables et 83,7 %.
- `E1_HARPIE` : 29,4 % d'arrêts `T1–T6` sous Sommeil, toutes tables confondues, alors qu'aucune autre recette n'en obtient ; sur les seules tables où la Harpie féroce est offerte sous un Présage de Sommeil, voir la section 3.
- Sonde 5.1 : jouées sept tours pleins, les mêmes recettes passent sous `B3_ATTENTIF` (`R33` à 57,8 % contre 62,7 %, plan forcé). Leur avance tient donc à l'arrêt anticipé par l'Éveil, pas à l'état de la forêt au tour 7.
- Sonde 5.2 : sans jamais Tenir, `R33` revient à 56,6 %.

### Alerte 3 — Siège ou Peuple en roue libre
- En moyenne, les recettes externes se situent au niveau des automates déjà mesurés, sous le repère de la table pure : table mixte à 66,1 % pour `R12`, 65,5 % pour `E1_SECRET_EQUIPE`, 63,3 % pour `R33`, contre 65,6 % pour `A6_COIN_DE_NAPPE`. Seule, sans partenaires qui suivent sa convention, `R33` coûte davantage à la table que `R12`.
- Une cellule sort du lot : `E1_SECRET_EQUIPE` assise chez les Reptiles donne une table mixte à 72,8 %, au-dessus du repère global de la table pure. Ce qui distingue cette recette sur ce siège est le Piège de réserve posé sur un Cœur à chaque Accalmie ; ce lien n'a pas été isolé par une mesure. La même cellule est à 66,9 % pour `R12` et à 68,1 % pour `A6_COIN_DE_NAPPE`.

## 8. Limites

- Les recettes de l'étude 1 sont une relecture de son texte ; `E1_APPEL` s'en écarte de façon mesurable (section 3).
- Le détail par taille, par table et par Présage des sections 4.1 à 4.3 vient des mêmes parties que le tir, rejouées en local avec la fonction de campagne (mêmes départs, mêmes graines) : les scores par plan retombent au centième sur ceux du tir pour les treize recettes. Les journaux complets des tirs n'ont pas été relus.
- L'épreuve du passager clandestin ne porte que sur trois recettes externes, et son écart apparié n'est donné qu'en ordre de grandeur.
- Les six automates `A1..A6` n'ont pas été rejoués en sept tours pleins, sauf `A3_SENTINELLE_SECRET`.

## 9. Reproduire

```
scripts/tir.py lire tir-m3bis-recette-externes
scripts/tir.py lire tir-m3bis-externes-sans-arret
scripts/tir.py lire tir-m3bis-clandestin-r33      (puis -r12, -secret-equipe)
scripts/labo.py marche2-candidat --volet v1a-socle --profils R33,R12 --plans naturel,force --graines 2 --graine 20261229
```
