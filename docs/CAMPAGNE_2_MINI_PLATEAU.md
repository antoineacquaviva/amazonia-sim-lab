# Seconde campagne du mini-plateau des fins anticipées (1er janvier 2027)

Branche `feat/mini-plateau-fins-anticipees`, sur le « go » de l'auteur. Règles : `docs/REGLES_V1_CANDIDAT_MOTEUR.md`, section 7. Joueurs et recettes : `docs/JOURNAL_DES_BOTS.md`, essai 19, gelés au commit `45851a4`. Rien n'est décidé ici : ce sont des mesures et une recommandation, l'auteur choisit.

## Réponse courte

**Un seul réglage, le même à toutes les tables, tient cinq des six critères de l'auteur : zone A de 4, zone B de 5, zone Éveil de 2, zone Sommeil de 5, un pion Oubli sur chacune des cases 1 à 5, deux jetons par Gardien, repris s'ils ne parent pas.** Le critère manqué : viser l'Éveil du premier au dernier tour coûte 3 points d'Arbres au meilleur joueur, soit un Arbre et demi sur une cinquantaine, au lieu de 2 points au plus. Aucun levier essayé ne le règle nettement. Tout est mesuré sur des parties neuves.

| Critère validé par l'auteur | Cible | **Cinq pions**, cases 1 à 5, zones 4 / 5 / 2 / 5 | **Quatre pions**, cases 1 à 4, zones 4 / 5 / 2 / 4 |
| --- | --- | --- | --- |
| Meilleur joueur, fins anticipées | 15 à 35 % | 33 %, puis 31 % | 27 %, puis 28 % |
| Fins avant le Tour 5 | aucune | aucune | aucune |
| Meilleur joueur qui vise une fin dès le Tour 1 | jusqu'à une fois sur deux | Éveil 37 puis 40 %, Sommeil 21 puis 21 % | Éveil 35 puis 36 %, Sommeil 22 puis 19 % |
| Viser une fin sans l'obtenir (fins coupées) | 2 points d'Arbres perdus au plus | Éveil : **3,0 ± 0,6** ; Sommeil : 0,0 ± 0,5 | Éveil : **2,5 ± 0,7** ; Sommeil : -0,6 ± 0,6 |
| Meilleure recette automatique, Arbres sauvés | sous le meilleur joueur | 64,9 % contre 75,1 % | 60,9 % contre 71,9 % |
| Meilleur joueur, fins à 3, 4, 5 et 6 joueurs | du simple au double au plus | 34 / 32 / 33 / 27 % | 34 / 31 / 27 / 24 % |

« Zones 4 / 5 / 2 / 5 » se lit A / B / Éveil / Sommeil. Le second chiffre vient d'une seconde série de parties neuves. Marges : 4 points pour les fins du meilleur joueur toutes tables réunies, 5 points par taille de table.

**Recommandation : cinq pions.** Quatre pions ne ramènent pas le coût de l'Éveil sous la cible de façon sûre. Ils rendent le jeu plus dur de 3 points pour le meilleur joueur, et une table attentive ne gagne plus rien à viser l'Éveil. Leur avantage : la recette de Rêves dépasse moins la table attentive sans plan (environ 3 points au lieu de 7).

## Ce que cette campagne corrige dans la première

Trois conclusions de `docs/CAMPAGNE_MINI_PLATEAU.md` ne tiennent plus.

1. **« L'Éveil résiste aux recettes. »** Faux. La recette d'Éveil de la première campagne était maladroite (14 % de fins). Bien écrite, elle obtient une fin dans 49 % des parties au même réglage. Ce qui reste vrai : elle y laisse des Arbres (62,6 % contre 74,8 % pour le meilleur joueur).
2. **« La recette de Rêves fait jeu égal avec le meilleur joueur. »** Faux. Personne n'avait appris au meilleur joueur à viser une fin. Depuis, il sauve 74,8 % des Arbres au même réglage, contre 66,7 % pour la recette.
3. **« Le meilleur joueur est dans la cible au réglage de départ. »** Faux pour la même raison : il y finit tôt 53 % de ses parties, pas 22 %. Le réglage de départ est trop généreux, surtout à 5 et 6 joueurs.

## Ce qui a été joué

| Tirs | Nombre | Parties | Ce qu'ils mesurent |
| --- | --- | --- | --- |
| `c2f-*` | 13 | 74 269 | Étape 4, sept tours pleins, fins coupées : un levier bougé à la fois. Chaque partie garde son film (palets, jetons, pions, tour par tour), ce qui donne les fins pour n'importe quelles tailles de zones |
| `c2v-*` | 12 | 68 556 | Étape 5, vraies parties : douze jeux de tailles de zones |
| `c2x-*`, `c2y-*` | 16 | 85 892 | Étape 5, vraies parties : les autres leviers croisés avec une zone A de 4 |
| `c2d-*` | 2 | 11 426 | Étape 5, deux finalistes en Difficile |
| `c2c-*` | 10 | 48 462 | Étape 6, parties neuves (graines de base 20270102, 20270104 et 20270105) : quatre réglages, et les sept tours pleins qui mesurent le coût d'un projet |
| `c2t3-*` à `c2t6-*` | 15 | 47 274 | Étape 6, parties neuves (graine de base 20270103), une taille de table à la fois |

- **68 tirs, 335 879 parties**, plus les relevés de menace de l'étape 2. Graines d'exploration seulement (`holdout_violations=0` partout) : la réserve de la Marche 4 reste scellée.
- **Tables** : les 197 départs naturels en Normal (20 tables à 3 joueurs, 45 à 4, 72 à 5, 60 à 6). Au criblage, une partie par table pour les trois versions du meilleur joueur, deux ou trois pour les autres. À la confirmation, deux ou trois parties par table pour le meilleur joueur, puis 288 à 315 parties par taille de table.
- **Commande d'un tir** : `scripts/tir.py demander NOM -- marche2-candidat --volet v1a-socle --plans naturel --profils-graines … --config-json '{…}'`. Chaque constat se relit par `scripts/tir.py lire NOM`. L'option `--tailles 3` ne joue que les tables de cette taille.
- **Le réglage recommandé, prêt à rejouer** (`--config-json`) :

```json
{"tenir_coute_que_coute":false,"coups_d_eclat":false,"harpie_une_proie":true,"piege_sur_demande":true,"protection_gardien":true,"jeton_special":true,"pions_oubli":[1,1,1,1,1,0],"mini_plateau":true,"zone_a":[4,4,4,4],"zone_b":[5,5,5,5],"zone_eveil":[2,2,2,2],"zone_sommeil":[5,5,5,5]}
```

## Les joueurs

| Nom dans cette page | Profil | Ce qu'il joue |
| --- | --- | --- |
| Meilleur joueur | `B7_CHOIX` | Joue par anticipation et choisit, tour par tour, laquelle des deux fins servir. C'est une borne haute : aucune table ne calcule autant. |
| Meilleur joueur, vise l'Éveil ou le Sommeil | `B7_EVEIL`, `B7_SOMMEIL` | Le même, décidé dès le Tour 1 et fidèle à son plan. |
| Table attentive | `B3_ATTENTIF` | La table de référence. Elle n'a aucun plan. |
| Table attentive, vise l'Éveil ou le Sommeil | `T_EVEIL`, `T_SOMMEIL` | La table attentive, avec les gestes de la recette. C'est sans doute le plus proche d'une vraie table qui se donne un projet. |
| Recette d'Éveil | `R_EVEIL` | Automate : deux Gardiens, consignes à tour de rôle, jeton sur la Parade la plus sûre, et la recette de Rêves. |
| Recette de Rêves | `R_REVES` | Automate : Nids et Rêves bâtis tôt, mes deux pions sur le Rêve de ma case secrète. |
| Recette de jetons | `R_JETONS` | Automate : deux Gardiens, consignes et jetons, rien d'autre. |

## 1. La menace sur la Piste des Tactiques

**Les cases 1 et 2 font le plus mal à la table attentive, et presque aucun Rêve n'y passe** : les siens se tiennent en cases 5 et 6. La menace culmine aux Tours 2 et 3, sur les cases 1 et 2 ; la case 6 suit pour le meilleur joueur.

| Case | Arbres perdus par machine, table attentive | Points gagnés par un Oubli offert | Un Rêve s'y trouve | Arbres perdus par machine, meilleur joueur | Points gagnés par un Oubli offert | Un Rêve s'y trouve |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | 1,19 | 1,68 | 2 % | 0,84 | 1,19 | 16 % |
| 2 | 1,21 | 1,56 | 1 % | 0,69 | 0,82 | 18 % |
| 3 | 0,83 | 1,23 | 4 % | 0,62 | 0,82 | 20 % |
| 4 | 0,82 | 1,20 | 9 % | 0,56 | 0,88 | 25 % |
| 5 | 0,95 | 1,22 | 29 % | 0,52 | 0,71 | 30 % |
| 6 | 1,00 | 1,28 | 58 % | 0,87 | 1,09 | 42 % |

« Oubli offert » : on rejoue la même partie en effaçant d'office les machines de la case, sans rien payer. Table attentive : 1 182 parties ; meilleur joueur : 197.

**Le pion de la case 5 est celui que la recette ramasse toute seule.** Part des parties où le pion de chaque case est pris (cinq pions, sept tours pleins) :

| Case | Recette de Rêves, fin du Tour 3 | fin du Tour 6 | Table attentive qui vise le Sommeil, fin du Tour 3 | fin du Tour 6 | Meilleur joueur, fin du Tour 3 | fin du Tour 6 |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | 20 % | 72 % | 13 % | 50 % | 12 % | 60 % |
| 2 | 26 % | 66 % | 14 % | 40 % | 11 % | 55 % |
| 3 | 19 % | 87 % | 16 % | 60 % | 29 % | 66 % |
| 4 | 25 % | 78 % | 14 % | 45 % | 31 % | 61 % |
| 5 | 59 % | 93 % | 38 % | 77 % | 32 % | 61 % |

La recette prend le pion de la case 5 dans 93 % des parties, parce que ses Rêves y stationnent. Le meilleur joueur prend les cinq à peu près aussi souvent. Recette et table attentive : 197 parties ; meilleur joueur : 100.

## 2. Les leviers, un par un

Arbres sauvés en %, **fins coupées**, pour voir ce que chaque levier fait au jeu de base.

| Levier (sept tours pleins) | Meilleur joueur | Table attentive | Table attentive, vise le Sommeil | Recette de Rêves | Recette d'Éveil | Avance du meilleur joueur sur la recette de Rêves |
| --- | --- | --- | --- | --- | --- | --- |
| **Réglage de départ** : cinq pions, cases 1 à 5 | 73,4 | 57,5 | 65,8 | 64,1 | 59,2 | 9,2 ± 1,6 |
| Quatre pions, cases 1 à 4 | 70,6 | 57,1 | 62,8 | 60,0 | 56,7 | 10,6 ± 1,5 |
| Six pions, un par case | 75,1 | 57,7 | 69,4 | 67,8 | 61,8 | 7,3 ± 1,5 |
| Trois pions, cases 1 à 3 | 68,3 | 56,7 | 60,6 | 59,0 | 54,9 | 9,4 ± 1,5 |
| Cinq pions à gauche (2, 2, 1, 0, 0, 0) | 69,5 | 56,9 | 61,3 | 60,5 | 55,8 | 9,1 ± 1,6 |
| Cinq pions à droite (0, 0, 0, 1, 2, 2) | 71,5 | 56,9 | 66,0 | 64,6 | 58,5 | 7,0 ± 1,5 |
| Cinq pions au milieu (0, 1, 2, 2, 0, 0) | 69,0 | 56,8 | 62,5 | 60,0 | 56,4 | 9,0 ± 1,6 |
| Cinq pions sur les cases menaçantes (1, 2, 0, 0, 0, 2) | 72,4 | 56,8 | 66,6 | 64,4 | 59,0 | 8,0 ± 1,5 |
| Oubli par deux Peuples différents | 72,8 | 57,5 | 65,7 | 63,8 | 59,3 | 9,0 ± 1,5 |
| Un seul jeton par Gardien | 72,9 | 57,6 | 65,8 | 64,1 | 59,2 | 8,7 ± 1,7 |
| Jeton à usage unique | 73,3 | 57,5 | 65,8 | 64,1 | 58,4 | 9,1 ± 1,6 |
| Piste alternée (H1) | 74,9 | 59,4 | 68,7 | 64,5 | 60,0 | 10,4 ± 1,5 |
| Piste équilibrée 2-2-2 (H2) | 75,5 | 58,5 | 68,0 | 66,8 | 62,6 | 8,7 ± 1,5 |

- **Moins de pions, jeu plus dur pour qui joue les Rêves**, presque rien pour une table sans plan.
- **Mettre les pions à gauche ou au milieu coûte environ 4 points** au meilleur joueur comme à la recette : ce n'est pas un test qui les sépare. À droite, l'écart se resserre.
- **Les cases menaçantes ne séparent pas mieux.** Il n'y a donc pas de raison de redessiner la Piste des Tactiques pour y faire tomber les pions.
- **Jetons et deux Peuples : moins d'un point d'écart**, pour tout le monde.
- **Les deux autres Pistes rendent le jeu plus facile à tout le monde** (de 0,4 à 3,5 points selon qui joue). C'est un levier de difficulté. Avec la Piste équilibrée, les fins montent aussi, pour le bon joueur comme pour les recettes (section 4).

## 3. Les tailles de zones

Dans chaque case : **fins par l'Éveil + fins par le Sommeil · Arbres sauvés**, en %. A, B, É et S désignent les quatre zones ; quatre nombres séparés par des barres vont de 3 à 6 joueurs ; sauf mention, B vaut 5. Aucune fin avant le Tour 5 dans tout le tableau.

| Réglage | Meilleur joueur | Meilleur joueur, vise l'Éveil | Meilleur joueur, vise le Sommeil | Table attentive, vise l'Éveil | Table attentive, vise le Sommeil | Recette d'Éveil | Recette de Rêves | Recette de jetons | Table attentive |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| A = nombre de joueurs, É 2, S 5 (départ) | 32 + 21 · 74,8 | 62 + 4 · 73,5 | 1 + 39 · 75,1 | 19 + 4 · 60,4 | 2 + 15 · 66,8 | 44 + 5 · 62,6 | 0 + 40 · 66,7 | 32 + 0 · 55,2 | 3 + 1 · 57,8 |
| **A 4**, É 2, S 5 | 16 + 17 · 74,4 | 37 + 5 · 72,1 | 1 + 20 · 73,7 | 11 + 1 · 59,8 | 1 + 6 · 66,2 | 20 + 3 · 60,6 | 0 + 19 · 65,2 | 16 + 0 · 53,8 | 2 + 0 · 57,7 |
| **A 4**, É 2, S 4/5/5/5 | 16 + 18 · 74,7 | 37 + 5 · 72,1 | 1 + 22 · 74,0 | 11 + 1 · 59,9 | 1 + 7 · 66,2 | 20 + 3 · 60,6 | 0 + 20 · 65,3 | 16 + 0 · 53,8 | 2 + 0 · 57,7 |
| A 4, É 2, S 4/4/5/5 | 16 + 21 · 74,5 | 38 + 8 · 72,7 | 1 + 24 · 73,9 | 11 + 2 · 59,9 | 1 + 8 · 66,3 | 20 + 3 · 60,6 | 0 + 24 · 65,5 | 16 + 0 · 53,8 | 2 + 0 · 57,7 |
| A 4, É 2, S 4 | 8 + 34 · 74,5 | 31 + 11 · 72,5 | 0 + 37 · 74,6 | 10 + 5 · 60,1 | 1 + 16 · 66,6 | 20 + 4 · 60,7 | 0 + 30 · 65,8 | 16 + 0 · 53,8 | 2 + 1 · 57,7 |
| A 4, É 3, S 5 | 4 + 20 · 74,0 | 17 + 12 · 71,9 | 0 + 21 · 73,8 | 4 + 1 · 59,5 | 0 + 6 · 66,2 | 9 + 5 · 60,1 | 0 + 19 · 65,2 | 7 + 0 · 53,0 | 1 + 0 · 57,6 |
| A 4/4/4/5, É 2/2/2/3, S 4/5/5/6 | 16 + 15 · 74,5 | 48 + 2 · 72,9 | 1 + 20 · 74,1 | 10 + 1 · 59,8 | 1 + 6 · 66,2 | 23 + 2 · 60,8 | 0 + 18 · 65,1 | 17 + 0 · 53,9 | 2 + 0 · 57,7 |
| A 4/4/4/5, É 2/2/2/3, S 4/4/5/6 | 16 + 18 · 74,4 | 48 + 5 · 73,6 | 1 + 22 · 74,0 | 10 + 2 · 59,8 | 1 + 8 · 66,2 | 23 + 3 · 60,8 | 0 + 22 · 65,3 | 17 + 0 · 53,9 | 2 + 0 · 57,7 |
| A 4/4/5/5, É 2/2/3/3, S 4/5/6/6 | 19 + 13 · 74,1 | 54 + 1 · 72,3 | 0 + 18 · 74,4 | 9 + 1 · 59,7 | 0 + 4 · 66,0 | 23 + 2 · 60,8 | 0 + 16 · 64,9 | 19 + 0 · 53,9 | 2 + 0 · 57,8 |
| A = nombre de joueurs, É 3, S 6 | 20 + 11 · 73,8 | 56 + 2 · 72,5 | 0 + 17 · 73,8 | 6 + 1 · 59,6 | 0 + 3 · 65,9 | 20 + 2 · 60,5 | 0 + 14 · 64,9 | 16 + 0 · 53,7 | 1 + 0 · 57,7 |
| A 3/4/4/5, É 2, S 5 | 22 + 21 · 75,4 | 49 + 5 · 73,8 | 1 + 28 · 74,4 | 11 + 2 · 59,9 | 1 + 9 · 66,4 | 27 + 4 · 61,3 | 0 + 25 · 65,6 | 19 + 0 · 54,1 | 1 + 0 · 57,7 |
| A 5, **B 6**, É 2, S 5 | 11 + 14 · 73,7 | 29 + 2 · 71,4 | 0 + 12 · 73,9 | 5 + 1 · 59,5 | 0 + 2 · 65,9 | 14 + 2 · 60,2 | 0 + 12 · 64,7 | 12 + 0 · 53,1 | 1 + 0 · 57,6 |

- **La zone A est le levier le plus fort.** Au réglage de départ elle grandit avec la table, et les fins avec elle : 30 / 31 / 61 / 67 % à 3, 4, 5 et 6 joueurs pour le meilleur joueur. À 4 partout, les quatre tailles se rejoignent.
- **Pourquoi elle pèse autant** : ce qui manque le plus souvent pour finir tôt, ce n'est pas le dernier jeton ni le dernier pion, c'est la zone B. Avec A de 4, elle est pleine à la fin du Tour 6 dans 54 % des parties du meilleur joueur, 42 % de la recette de Rêves, 31 % de la recette d'Éveil et 23 % de la table attentive (films des parties de sept tours).
- **Une fin anticipée tombe presque toujours au Tour 6** (huit à neuf fois sur dix dans les mêmes films) : elle épargne un tour à la table, rarement deux.
- **Zone Sommeil de 4 partout** : le meilleur joueur dépasse la cible et la recette de Rêves remonte à 30 %.
- **Zone Éveil de 3 partout** : le meilleur joueur qui vise l'Éveil ne l'obtient plus qu'une fois sur six.
- **Zone B de 6** (avec A de 5) : la fin ne peut plus tomber qu'au Tour 6, et une table attentive qui la vise n'y arrive presque plus (2 à 6 %).

## 4. Les croisements

Tous avec une zone A de 4, B de 5 et É de 2 ; S de 5 sauf mention.

| Réglage | Meilleur joueur | Meilleur joueur, vise l'Éveil | Meilleur joueur, vise le Sommeil | Table attentive, vise l'Éveil | Table attentive, vise le Sommeil | Recette d'Éveil | Recette de Rêves | Recette de jetons | Table attentive |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Cinq pions, cases 1 à 5 | 16 + 17 · 74,4 | 37 + 5 · 72,1 | 1 + 20 · 73,7 | 11 + 1 · 59,8 | 1 + 6 · 66,2 | 20 + 3 · 60,6 | 0 + 19 · 65,2 | 16 + 0 · 53,8 | 2 + 0 · 57,7 |
| **Quatre pions, cases 1 à 4, S 4** | 18 + 18 · 72,5 | 33 + 4 · 70,0 | 2 + 23 · 72,1 | 9 + 0 · 57,8 | 1 + 3 · 63,1 | 17 + 2 · 57,9 | 0 + 12 · 60,7 | 16 + 0 · 53,8 | 2 + 0 · 57,3 |
| Quatre pions, cases 1 à 4, S 5 | 18 + 2 · 71,1 | 31 + 1 · 69,3 | 3 + 3 · 70,9 | 9 + 0 · 57,8 | 1 + 0 · 62,9 | 17 + 0 · 57,8 | 0 + 2 · 60,1 | 16 + 0 · 53,8 | 2 + 0 · 57,3 |
| Quatre pions, cases 2 à 5, S 4 | 10 + 18 · 72,2 | 32 + 5 · 70,4 | 1 + 24 · 72,5 | 10 + 1 · 58,5 | 1 + 8 · 64,3 | 20 + 2 · 58,8 | 0 + 18 · 62,8 | 16 + 0 · 53,8 | 2 + 1 · 57,5 |
| Trois pions, cases 1 à 3, S 3 | 13 + 20 · 70,4 | 30 + 3 · 69,0 | 1 + 22 · 70,0 | 8 + 1 · 55,9 | 1 + 3 · 60,9 | 18 + 2 · 56,2 | 0 + 13 · 59,8 | 16 + 0 · 53,8 | 2 + 0 · 57,0 |
| Cinq pions sans la case 5 (1, 1, 1, 2, 0, 0) | 13 + 12 · 71,8 | 34 + 1 · 70,5 | 1 + 12 · 71,6 | 9 + 0 · 58,1 | 1 + 3 · 63,6 | 17 + 2 · 58,5 | 0 + 11 · 62,0 | 16 + 0 · 53,8 | 2 + 0 · 57,4 |
| Six pions, un par case, S 6 | 19 + 22 · 77,7 | 43 + 6 · 75,2 | 2 + 23 · 76,7 | 11 + 2 · 62,1 | 2 + 9 · 69,9 | 26 + 3 · 63,8 | 0 + 25 · 69,6 | 16 + 0 · 53,8 | 2 + 0 · 58,0 |
| Cinq pions à gauche (2, 2, 1, 0, 0, 0) | 17 + 5 · 70,5 | 31 + 2 · 69,2 | 1 + 5 · 69,2 | 8 + 0 · 56,1 | 1 + 0 · 61,4 | 18 + 0 · 57,1 | 0 + 3 · 60,7 | 16 + 0 · 53,8 | 2 + 0 · 57,1 |
| Cinq pions à droite (0, 0, 0, 1, 2, 2) | 14 + 10 · 71,6 | 36 + 1 · 70,0 | 2 + 11 · 72,3 | 10 + 1 · 59,4 | 1 + 7 · 66,6 | 23 + 1 · 60,3 | 0 + 16 · 65,9 | 16 + 0 · 53,8 | 2 + 0 · 57,2 |
| Cinq pions sur les cases menaçantes (1, 2, 0, 0, 0, 2) | 17 + 10 · 73,5 | 39 + 1 · 71,3 | 1 + 15 · 73,4 | 11 + 1 · 59,5 | 1 + 6 · 66,8 | 24 + 1 · 60,8 | 0 + 15 · 65,3 | 16 + 0 · 53,8 | 2 + 0 · 57,0 |
| Oubli par deux Peuples différents | 14 + 12 · 73,1 | 31 + 3 · 71,0 | 1 + 17 · 72,8 | 10 + 1 · 59,9 | 1 + 6 · 66,1 | 20 + 3 · 60,8 | 0 + 18 · 64,8 | 16 + 0 · 53,8 | 2 + 0 · 57,7 |
| Un jeton par Gardien | 16 + 16 · 74,2 | 39 + 2 · 73,4 | 1 + 21 · 73,7 | 8 + 1 · 60,1 | 1 + 6 · 66,3 | 18 + 3 · 60,7 | 0 + 19 · 65,2 | 13 + 0 · 53,4 | 1 + 0 · 57,8 |
| Trois jetons par Gardien | 16 + 16 · 74,5 | 38 + 4 · 72,4 | 1 + 20 · 73,7 | 11 + 1 · 59,8 | 1 + 6 · 66,2 | 20 + 3 · 60,6 | 0 + 19 · 65,2 | 16 + 0 · 53,8 | 2 + 0 · 57,8 |
| Jeton à usage unique | 12 + 15 · 73,9 | 29 + 4 · 72,3 | 1 + 20 · 73,7 | 8 + 1 · 59,0 | 1 + 6 · 66,2 | 14 + 3 · 59,6 | 0 + 19 · 65,2 | 12 + 0 · 52,2 | 2 + 0 · 57,8 |
| Piste alternée (H1) | 19 + 17 · 76,0 | 40 + 5 · 75,1 | 1 + 25 · 75,4 | 12 + 2 · 62,1 | 2 + 8 · 69,2 | 25 + 3 · 61,9 | 0 + 21 · 65,9 | 14 + 0 · 54,1 | 2 + 0 · 59,5 |
| Piste équilibrée 2-2-2 (H2) | 27 + 18 · 77,5 | 45 + 4 · 75,2 | 2 + 27 · 77,8 | 15 + 1 · 62,3 | 2 + 9 · 68,8 | 29 + 3 · 65,1 | 0 + 26 · 68,4 | 22 + 0 · 57,5 | 3 + 0 · 58,8 |

- **Quatre pions sur les cases 1 à 4, avec un Sommeil de 4**, semblait le mieux séparer le bon joueur de la recette de Rêves. C'est pourquoi ce réglage est allé en confirmation. L'avantage ne s'est pas confirmé (section 5).
- **Pas plus de places au Sommeil que de pions.** Quatre pions et un Sommeil de 5 : cette fin disparaît pour tout le monde.
- **Pions à gauche** : le Sommeil se ferme au bon joueur autant qu'à la recette (5 et 3 %). Obliger la table à aller chercher les pions à gauche ne récompense donc pas le beau jeu.
- **Un, deux ou trois jetons par Gardien : même résultat.** À usage unique, viser l'Éveil devient un peu plus dur (33 % de fins au lieu de 42).
- **Servir un Rêve avec deux Peuples différents** ne retire rien à la recette de Rêves (18 % de fins au lieu de 19). Cette règle ne répond pas au problème.

## 5. Confirmation sur des parties neuves

Nouveaux tirages, joueurs gelés, aucun réglage retouché entre-temps.

| Réglage | Meilleur joueur | Meilleur joueur, vise l'Éveil | Meilleur joueur, vise le Sommeil | Table attentive, vise l'Éveil | Table attentive, vise le Sommeil | Recette d'Éveil | Recette de Rêves | Recette de jetons | Table attentive |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Un réglage pour toutes les tables : cinq pions, zones 4 / 5 / 2 / 5 | 15 + 17 · 75,1 | 34 + 3 · 72,4 | 2 + 19 · 74,9 | 10 + 1 · 60,3 | 1 + 8 · 66,9 | 24 + 2 · 61,1 | 0 + 18 · 64,9 | 13 + 0 · 53,1 | 3 + 0 · 57,1 |
| Le même, Sommeil de 4 à 3 joueurs | 15 + 19 · 75,1 | 34 + 4 · 72,5 | 2 + 21 · 74,9 | 10 + 1 · 60,3 | 1 + 10 · 66,9 | 24 + 2 · 61,1 | 0 + 19 · 65,0 | 13 + 0 · 53,1 | 3 + 0 · 57,1 |
| A 4/4/4/5, É 2/2/2/3, S 4/5/5/6 | 14 + 15 · 74,5 | 41 + 3 · 72,3 | 2 + 18 · 74,6 | 9 + 1 · 60,2 | 1 + 8 · 66,8 | 25 + 2 · 61,0 | 0 + 17 · 64,8 | 14 + 0 · 53,2 | 3 + 0 · 57,1 |
| Quatre pions, cases 1 à 4, zones 4 / 5 / 2 / 4 | 12 + 15 · 71,9 | 32 + 3 · 70,0 | 0 + 21 · 72,0 | 9 + 1 · 57,8 | 1 + 6 · 63,7 | 18 + 2 · 58,3 | 0 + 15 · 60,9 | 13 + 0 · 53,1 | 3 + 0 · 56,6 |

**Le réglage unique fait aussi bien que les réglages taillés table par table.** Les quatre pions ne séparent pas nettement mieux que les cinq : 27 % de fins pour le meilleur joueur et 15 % pour la recette de Rêves, contre 33 et 18 %. Ils restent une variante plus dure : 3,2 ± 0,9 points d'Arbres en moins pour le meilleur joueur.

Taille par taille, sur de nouvelles parties encore. **Fins anticipées · Arbres sauvés**, en % :

| Réglage | Qui joue | 3 joueurs | 4 joueurs | 5 joueurs | 6 joueurs |
| --- | --- | --- | --- | --- | --- |
| Cinq pions, 4 / 5 / 2 / 5 | Meilleur joueur | 34 · 72,5 | 32 · 74,3 | 33 · 75,4 | 27 · 75,3 |
| Cinq pions, 4 / 5 / 2 / 5 | Meilleur joueur, vise l'Éveil | 46 · 69,5 | 52 · 72,1 | 38 · 72,1 | 31 · 72,7 |
| Cinq pions, 4 / 5 / 2 / 5 | Meilleur joueur, vise le Sommeil | 12 · 72,1 | 15 · 72,9 | 25 · 74,5 | 22 · 75,2 |
| Cinq pions, 4 / 5 / 2 / 5 | Recette d'Éveil | 46 · 61,4 | 32 · 60,2 | 25 · 61,3 | 13 · 60,0 |
| Cinq pions, 4 / 5 / 2 / 5 | Recette de Rêves | 7 · 63,3 | 15 · 64,6 | 20 · 64,6 | 14 · 63,8 |
| Cinq pions, 4 / 5 / 2 / 5 | Recette de jetons | 37 · 55,8 | 23 · 55,4 | 11 · 53,3 | 4 · 52,2 |
| Quatre pions, 4 / 5 / 2 / 4 | Meilleur joueur | 34 · 70,4 | 31 · 72,0 | 27 · 72,0 | 24 · 72,8 |
| Quatre pions, 4 / 5 / 2 / 4 | Meilleur joueur, vise l'Éveil | 50 · 68,6 | 45 · 70,6 | 35 · 69,7 | 24 · 70,0 |
| Quatre pions, 4 / 5 / 2 / 4 | Meilleur joueur, vise le Sommeil | 8 · 69,6 | 19 · 71,4 | 23 · 71,7 | 18 · 72,5 |
| Quatre pions, 4 / 5 / 2 / 4 | Recette d'Éveil | 40 · 59,2 | 29 · 57,7 | 18 · 58,4 | 12 · 57,8 |
| Quatre pions, 4 / 5 / 2 / 4 | Recette de Rêves | 8 · 60,3 | 13 · 60,3 | 17 · 61,2 | 7 · 59,5 |
| Quatre pions, 4 / 5 / 2 / 4 | Recette de jetons | 37 · 55,8 | 23 · 55,4 | 11 · 53,3 | 4 · 52,2 |

### Ce que coûte un projet qui n'aboutit pas

Sept tours pleins, fins coupées, au réglage de chaque finaliste. Six parties par table pour le meilleur joueur et pour l'Éveil, trois pour les autres lignes :

| Points d'Arbres sauvés, sept tours pleins | Cinq pions | Quatre pions |
| --- | --- | --- |
| Meilleur joueur qui vise l'Éveil, face au meilleur joueur | −3,0 ± 0,6 | −2,5 ± 0,7 |
| Meilleur joueur qui vise le Sommeil, face au meilleur joueur | 0,0 ± 0,5 | +0,6 ± 0,6 |
| Table attentive qui vise l'Éveil, face à la table attentive | +1,7 ± 1,0 | −0,1 ± 0,9 |
| Table attentive qui vise le Sommeil, face à la table attentive | +8,4 ± 1,0 | +5,6 ± 0,9 |

- **Viser le Sommeil ne coûte rien.** Viser l'Éveil dépasse la cible de 2 points chez le meilleur joueur, avec cinq pions ; avec quatre, la mesure ne permet pas de trancher.
- **Avec cinq pions, une table attentive gagne à se donner un projet**, même si la fin ne vient pas. Avec quatre, ce gain disparaît pour l'Éveil.
- Une première série (zones du départ, tableau suivant) donnait 2,2 points avec cinq pions et 1,4 avec quatre. Les séries plus longues, au bon réglage, donnent plus.

Arbres sauvés en %, fins coupées, avec les zones du départ et tous les joueurs :

| Arbres sauvés, % | Meilleur joueur | Meilleur joueur, vise l'Éveil | Meilleur joueur, vise le Sommeil | Table attentive, vise l'Éveil | Table attentive, vise le Sommeil | Recette d'Éveil | Recette de Rêves | Recette de jetons | Table attentive |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Cinq pions, sept tours pleins | 73,6 | 71,5 | 74,0 | 59,6 | 66,4 | 59,1 | 63,6 | 52,2 | 57,0 |
| Quatre pions, sept tours pleins | 70,8 | 69,4 | 70,7 | 57,2 | 63,3 | 57,0 | 59,8 | 52,2 | 56,5 |

### Jeu contre nature ? Ce que fait chaque table

| Par partie | Meilleur joueur | Meilleur joueur, vise l'Éveil | Meilleur joueur, vise le Sommeil | Table attentive, vise l'Éveil | Table attentive, vise le Sommeil | Table attentive |
| --- | --- | --- | --- | --- | --- | --- |
| Gardiens bâtis | 1,5 | 2,2 | 1,2 | 1,8 | 0,6 | 0,4 |
| Nids bâtis | 1,3 | 0,9 | 1,4 | 0,4 | 1,4 | 1,1 |
| Rêves bâtis | 2,7 | 1,7 | 3,0 | 1,2 | 2,6 | 1,5 |
| Parades | 6,3 | 6,9 | 6,1 | 5,0 | 5,3 | 5,6 |
| Pièges tendus | 3,5 | 3,5 | 3,6 | 3,3 | 3,7 | 4,2 |
| Défenseurs mis en consigne | 0,9 | 2,7 | 0,1 | 2,4 | 0,5 | 0,5 |
| Jetons qui parent | 0,6 | 2,3 | 0,1 | 1,3 | 0,2 | 0,3 |
| Pions Oubli pris | 3,6 | 3,1 | 3,8 | 2,1 | 3,1 | 1,0 |
| Bons tours (Arbres en zone B) | 4,8 | 4,6 | 4,8 | 4,4 | 4,5 | 4,2 |

Le meilleur joueur qui vise une fin bâtit autre chose, mais il pare et piège autant. La table attentive qui vise l'Éveil pare et piège un peu moins (5,0 Parades au lieu de 5,6) et sauve pourtant plus d'Arbres. La recette de jetons, elle, sacrifie la forêt : 53,1 % d'Arbres sauvés.

### À 3 joueurs

Le réglage unique convient (34 % de fins pour le meilleur joueur), mais la recette d'Éveil y aboutit presque une fois sur deux. **Une zone A de 3 et un Sommeil de 4, à 3 joueurs seulement, la ramènent à 30 %** sans toucher au meilleur joueur. 300 parties par ligne pour le meilleur joueur :

| Réglage | Meilleur joueur | Meilleur joueur, vise l'Éveil | Meilleur joueur, vise le Sommeil | Table attentive, vise l'Éveil | Table attentive, vise le Sommeil | Recette d'Éveil | Recette de Rêves | Recette de jetons | Table attentive |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| A 4, É 2, S 5 (réglage unique) | 29 + 5 · 72,5 | 41 + 4 · 69,5 | 4 + 8 · 72,1 | 22 + 1 · 59,7 | 3 + 4 · 65,1 | 44 + 2 · 61,4 | 0 + 7 · 63,3 | 37 + 0 · 55,8 | 9 + 0 · 60,1 |
| A 4, É 2, S 4 | 27 + 18 · 73,5 | 42 + 9 · 70,1 | 2 + 24 · 73,2 | 22 + 4 · 59,8 | 4 + 12 · 65,4 | 44 + 4 · 61,6 | 0 + 20 · 63,9 | 37 + 0 · 55,8 | 9 + 0 · 60,2 |
| A 4, É 3, S 4 | 4 + 22 · 73,5 | 20 + 12 · 67,7 | 0 + 24 · 72,8 | 6 + 4 · 58,8 | 0 + 12 · 65,3 | 22 + 6 · 60,4 | 0 + 20 · 63,9 | 16 + 0 · 54,5 | 2 + 0 · 59,7 |
| A 4, É 3, S 5 | 7 + 7 · 72,6 | 22 + 4 · 67,9 | 0 + 8 · 71,9 | 7 + 1 · 58,7 | 0 + 4 · 64,9 | 22 + 3 · 60,1 | 0 + 7 · 63,3 | 16 + 0 · 54,5 | 2 + 0 · 59,7 |
| **A 3, É 2, S 4** | 20 + 16 · 73,5 | 38 + 8 · 69,6 | 2 + 20 · 72,8 | 16 + 3 · 59,4 | 3 + 10 · 65,2 | 26 + 3 · 60,6 | 0 + 12 · 63,4 | 23 + 0 · 54,8 | 6 + 0 · 60,0 |
| A 3, É 2, S 5 | 23 + 4 · 72,2 | 38 + 2 · 69,2 | 3 + 7 · 72,2 | 16 + 1 · 59,3 | 3 + 3 · 64,9 | 27 + 2 · 60,4 | 0 + 4 · 63,1 | 23 + 0 · 54,8 | 6 + 0 · 60,0 |
| Quatre pions : A 4, É 2, S 4 | 29 + 5 · 70,4 | 45 + 4 · 68,6 | 1 + 8 · 69,6 | 23 + 1 · 58,3 | 2 + 2 · 62,8 | 40 + 0 · 59,2 | 0 + 8 · 60,3 | 37 + 0 · 55,8 | 9 + 0 · 59,5 |
| Quatre pions : A 4, É 3, S 4 | 10 + 8 · 71,2 | 20 + 6 · 65,7 | 0 + 8 · 69,6 | 7 + 1 · 57,3 | 0 + 3 · 62,7 | 20 + 2 · 58,0 | 0 + 8 · 60,3 | 16 + 0 · 54,5 | 2 + 0 · 59,1 |
| Quatre pions : A 3, É 2, S 4 | 22 + 6 · 71,0 | 38 + 5 · 68,9 | 1 + 8 · 70,0 | 15 + 1 · 57,7 | 2 + 2 · 62,8 | 25 + 0 · 58,2 | 0 + 4 · 60,1 | 23 + 0 · 54,8 | 6 + 0 · 59,3 |

## 6. En Difficile

Les fins anticipées y sont moitié moins fréquentes, sans aucune fin avant le Tour 5.

| Réglage | Meilleur joueur | Meilleur joueur, vise l'Éveil | Meilleur joueur, vise le Sommeil | Table attentive, vise l'Éveil | Table attentive, vise le Sommeil | Recette d'Éveil | Recette de Rêves | Recette de jetons | Table attentive |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Cinq pions, zones 4 / 5 / 2 / 5 | 8 + 7 · 67,7 | 18 + 2 · 65,6 | 1 + 11 · 67,6 | 3 + 0 · 54,3 | 0 + 5 · 61,1 | 11 + 1 · 55,4 | 0 + 9 · 59,7 | 9 + 0 · 49,3 | 0 + 0 · 50,0 |
| Quatre pions, zones 4 / 5 / 2 / 4 | 6 + 6 · 65,2 | 15 + 4 · 63,5 | 0 + 9 · 66,3 | 3 + 0 · 52,4 | 0 + 2 · 58,1 | 11 + 1 · 53,8 | 0 + 6 · 56,3 | 9 + 0 · 49,3 | 0 + 0 · 49,7 |

## Ce qui revient à l'auteur

1. **Adopter ou non le réglage à cinq pions** (4 / 5 / 2 / 5), avec ou sans la retouche à 3 joueurs, et dire si 3 points perdus en visant l'Éveil sont acceptables.
2. **Sur qui caler la fréquence des fins ?** Le réglage est calé sur le meilleur joueur. Une table attentive qui vise une fin dès le Tour 1 ne l'obtient qu'une fois sur dix. Avec la zone A du départ (égale au nombre de joueurs), elle l'obtient environ une fois sur cinq, mais le meilleur joueur finit alors tôt plus d'une partie sur deux.
3. **Abandonner trois pistes** qui n'apportent rien aux fins anticipées : l'Oubli par deux Peuples, la place des pions selon la menace, la dépense des pions ralentie en début de partie. La dernière n'a pas été écrite : avec une zone A de 4, le Sommeil de la recette est déjà tombé de 40 à 18 %.

## Limites

- **Le meilleur joueur est une borne haute.** Il calcule en moyenne des dés ce qu'aucune table ne calcule. Une vraie table se situe entre lui et la table attentive.
- **Un joueur plus calculateur finirait peut-être plus souvent tôt.** Avec deux fois plus d'anticipation, le meilleur joueur passe de 33 à 40 % de fins (écart de 6,6 ± 8,5 points, donc pas établi) sans sauver plus d'Arbres. Une seule série de 197 parties.
- **Une partie par table au criblage** : les fins du meilleur joueur s'y lisent à 6 ou 7 points près, ses Arbres à moins de 2 points près. L'exemple des quatre pions montre que ces écarts peuvent fondre à la confirmation. À la confirmation : 4 points près pour les fins, 5 points près par taille de table.
- **Les fins lues dans les films** sont exactes pour les recettes et sous-estiment le meilleur joueur, qui s'adapte aux zones.
- **Hors des fins anticipées, la recette de Rêves reste 6,6 ± 1,2 points au-dessus d'une table attentive sans plan.** Elle n'est plus au-dessus du meilleur joueur, mais les Rêves restent la voie la plus rentable du jeu.
- La recette d'Éveil se rabat environ deux fois par partie sur son poste de garde, faute de place sur la parcelle voulue (compteur `decisions_non_retrouvees`). Aucun autre profil n'est concerné, sauf la recette de jetons, une fois toutes les douze parties.
- Les cinq Cartes à exceptions ne sont pas écrites. Les conditions qui ouvrent chaque fin restent provisoires.
