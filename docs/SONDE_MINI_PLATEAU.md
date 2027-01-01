# Sondes locales — du Sommeil au mini-plateau des fins anticipées (31 décembre 2026 et 1er janvier 2027)

Relevés d'ordres de grandeur, pas des campagnes. Graines d'exploration seulement (`20261229`), code du moteur au commit `4a68217`, départs `NORMAL`. Sauf mention contraire : 197 parties par ligne, soit une par table, tirage naturel.

Ces sondes ont été jouées **par-dessus** le moteur, sans le modifier : les règles essayées y étaient imitées. Depuis, ces règles sont écrites dans le moteur (`docs/REGLES_V1_CANDIDAT_MOTEUR.md`, section 7). Les trois scripts (`sonde_sommeil.py`, `sonde_palets.py`, `sonde_mini.py`) ont été remis à l'auteur ; ils ne sont pas dans le dépôt.

Socle commun : le jeu remanié des campagnes 2 et 3 (sans Tenir coûte que coûte, sans coups d'éclat, Harpie féroce à une proie, Piège sur demande).

## 1. Les profils

| Nom | Ce que c'est |
| :--- | :--- |
| Table attentive | `B3_ATTENTIF`, sans adaptation. |
| Meilleur joueur | `B6_ROLLOUT`, sans adaptation. En anticipant, il déroule la partie avec les règles imitées. |
| Débutant | `B1_DEBUTANT`. |
| Recette de Rêves simple | On bâtit d'abord les Rêves, par paires fixes ; quand le dé de ma machine secrète tombe sur la case d'un Rêve, j'y pose mes deux Défenseurs. Par-dessus `C_APPEL_PIEGE`. |
| Recette de Rêves complète | La même, plus : le Chamane et le Siffleur servis chaque tour, un Rêve coincé en case 6 poussé d'une case, la Harpie bâtie et servie, les Nids à Oublis, la Jumelle Enracinée. |
| Recette à la chaîne | `C_PROTEGE_CYCLE`. « Limitée à 2 Gardiens » : la même, qui cesse de bâtir à deux Gardiens. |
| Recette mixte | La recette de Rêves complète par-dessus la chaîne limitée à 2 Gardiens. |
| Table qui vise l'Éveil | `B3_ATTENTIF` qui bâtit deux Gardiens aux Tours 1 et 2, met un pion en consigne dès qu'un Gardien est libre, et joue son jeton avec toute pose en forêt. |

## 2. Le Sommeil face à une recette de Rêves (31 décembre)

Tables où un *Présage* de Sommeil est possible, chaque *Présage* imposé à son tour ; Seuils de Sommeil à 70 % des Seuils scellés, Éveil neutralisé, protection du Gardien éteinte. 384 parties par ligne, 192 pour le meilleur joueur.

| Profil | Fins par le Sommeil, % | Avant le Tour 5, % | Arbres sauvés, % |
| :--- | :---: | :---: | :---: |
| Table attentive | 0,3 | 0,0 | 56,5 |
| Meilleur joueur | 24,9 | 1,4 | 67,4 |
| Recette de Rêves simple | 61,3 | 24,4 | 70,4 |
| Recette de Rêves complète | 91,1 | 36,0 | 78,4 |

Relevés :
- Sans aucun *Présage*, sur sept tours : recette complète 74,3 % d'Arbres sauvés, recette simple 64,6 %, table attentive 56,4 %.
- Aux Seuils scellés : recette complète 70,3 % de fins, dont 3,6 % avant le Tour 5.
- En exigeant deux Peuples différents sur le Rêve : 92,2 % de fins.
- Avec « un cran par tour » pour le Sommeil et un Seuil de 5 : table attentive 4,3 %, meilleur joueur 14,1 %, recette simple 33,4 %, recette complète 82,2 % ; aucune fin avant le Tour 5.

## 3. Les palets qui quittent un secteur (1er janvier)

Aucune règle changée, aucun *Présage*, sept tours pleins. Un « bon tour » est un tour où il sort moins de palets que la zone A n'a d'emplacements.

| Profil | Palets par joueur et par tour, Tours 1 à 6 (3J / 4J / 5J / 6J) |
| :--- | :---: |
| Table attentive | 0,59 / 0,62 / 0,63 / 0,68 |
| Meilleur joueur | 0,57 / 0,53 / 0,52 / 0,54 |
| Débutant | 0,66 / 0,68 / 0,66 / 0,73 |
| Recette de Rêves complète | 0,43 / 0,39 / 0,34 / 0,36 |
| Recette à la chaîne | 0,80 / 0,87 / 0,92 / 0,94 |
| Recette de pure Parade (`R33_SANS_TENIR`) | 0,65 / 0,62 / 0,73 / 0,73 |

Huit palets sur dix sortent côté Arbre. Part des parties où la zone B est pleine à la fin du Tour 4, du Tour 5 et du Tour 6, avec une zone A égale au nombre de joueurs :

| Profil | B de 4 | B de 5 |
| :--- | :---: | :---: |
| Table attentive | 23 / 55 / 84 | 0 / 12 / 41 |
| Meilleur joueur | 28 / 67 / 92 | 0 / 22 / 60 |
| Débutant | 15 / 49 / 73 | 0 / 6 / 29 |
| Recette de Rêves complète | 57 / 88 / 95 | 0 / 53 / 85 |
| Recette à la chaîne | 1 / 15 / 44 | 0 / 1 / 8 |
| Recette de pure Parade | 13 / 38 / 67 | 0 / 5 / 25 |

## 4. La maquette du mini-plateau (1er janvier)

Le jeton spécial y était imité par le marqueur gardé du moteur (un Défenseur et son marqueur valent 2, comme le jeton), avec le Gardien fermé tant que le jeton n'était pas sorti du jeu et deux jetons par Peuple pour toute la partie. Écarts avec la règle : le Défenseur en consigne rentrait en main, et le pion qui portait le marqueur restait un vrai Défenseur.

### 4.1 Les pions Oubli dans le jeu de base

Sept tours pleins, sans fin anticipée. Arbres sauvés, % :

| Profil | Sans limite | 5 pions (1 sur chaque case 1 à 5) | 6 pions (2 en case 5) | 10 pions (2 par case) |
| :--- | :---: | :---: | :---: | :---: |
| Table attentive | 57,5 | 57,2 | — | — |
| Recette de Rêves simple | 63,5 | 58,9 | 60,3 | 63,2 |
| Recette de Rêves complète | 73,3 | 61,8 | 64,0 | 69,2 |
| Meilleur joueur (99 tables) | 65,8 | 63,6 avec la fin anticipée | — | — |

### 4.2 Deux réglages joués en entier

Zone A égale au nombre de joueurs, zone B de 5, cinq pions Oubli, jeton repris en main. Case : `fins par l'Éveil % · fins par le Sommeil % · Arbres sauvés %`. Aucune fin avant le Tour 5, dans aucune case.

| Profil | Zone Éveil 3, zone Sommeil 4 | Zone Éveil 2, zone Sommeil 5 |
| :--- | :---: | :---: |
| Table attentive | 0,5 · 1,0 · 57,2 | 3,6 · 0,5 · 57,4 |
| Table qui vise l'Éveil, 2 Gardiens | — | 15,7 · 0,0 · 57,1 |
| Meilleur joueur | 0,5 · 18,3 · 63,6 | 6,1 · 3,0 · 63,6 (99 tables) |
| Débutant | 0,0 · 0,0 · 47,0 | — |
| Recette de Rêves simple | 0,0 · 44,2 · 63,1 | 0,0 · 24,9 · 61,0 |
| Recette de Rêves complète | 0,0 · 59,9 · 67,3 | 0,0 · 45,2 · 65,8 |
| Recette à la chaîne | 7,1 · 0,0 · 42,3 | 11,2 · 0,0 · 42,6 |
| Chaîne limitée à 2 Gardiens | 8,6 · 0,0 · 44,5 | 17,3 · 0,0 · 45,0 |
| Recette mixte | 3,0 · 32,0 · 58,9 | 19,8 · 14,7 · 58,5 |

### 4.3 Ce que fait chaque levier

Balayage des parties enregistrées sans fin anticipée (valable pour les profils qui ne réagissent pas aux zones). Fins par l'Éveil de la table qui vise l'Éveil avec 2 Gardiens, et fins par le Sommeil de la recette de Rêves complète, % :

| Zone A | Zone B | Éveil, zone de 2 | Éveil, zone de 3 | Sommeil, zone de 4 | Sommeil, zone de 5 |
| :--- | :---: | :---: | :---: | :---: | :---: |
| Joueurs − 1 | 5 | 7 | 1 | 39 | 26 |
| Joueurs | 5 | 16 | 3 | 60 | 45 |
| Joueurs + 1 | 5 | 36 | 12 | 80 | 63 |
| Joueurs | 4 | — | 21 | 84, dont 25 avant le Tour 5 | 72, dont 9 avant le Tour 5 |

Relevés :
- Avec une zone B de 4, une zone de fin de 2 se remplit par les seuls Arbres : une zone de fin doit avoir plus d'emplacements que 6 moins B.
- Avec un sixième pion Oubli, la recette de Rêves complète passe de 45 à 65 % de fins (zone Sommeil de 5, zone B de 5).
- Jeton à usage unique : la table qui vise l'Éveil, avec un Gardien, perd 1,60 jeton par partie pour 0,73 qui pare ; la recette à la chaîne en perd 0,75 pour 4,18 qui parent.
- Le Sommeil grandit avec la table. Meilleur joueur, zone Sommeil de 4 : 5, 4, 24 et 28 % de fins à 3, 4, 5 et 6 joueurs.

## 5. Limites

- Un seul jeu de graines, une partie par table : les écarts de quelques points ne se lisent pas.
- Les joueurs simulés ne connaissaient pas les règles essayées. Seules les recettes les suivaient, et le meilleur joueur voyait les fins en anticipant. Aucun profil ne surveillait la zone A.
- Le jeton était imité, avec les écarts dits en section 4.
- La comparaison du meilleur joueur avec et sans pions Oubli mêle deux effets : les pions, et la fin anticipée.
