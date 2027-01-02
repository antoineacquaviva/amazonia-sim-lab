# Un maximum de palets propre à chaque tour, sur les jauges (2 janvier 2027)

Suite de `docs/ESSAI_JAUGES.md`, sur le « go » de l'auteur. Deux objectifs : aider la table attentive qui vise l'Éveil, rapprocher les petites et les grandes tables. Rien n'est adopté.

## Réponse courte

**Le maximum par tour change peu de choses. Une forme tient les objectifs, « 3, 3, 5, 5, 7, 7 », mais l'essentiel de son gain vient du jeton porté à 4 marqueurs, et elle rend à la recette d'Éveil ce que les jauges lui avaient pris.**

| Deux séries neuves, fins en % | Zones (limite fixe 4) | Jauges, maximum fixe de 4 (jeton 3, pion 2, 22 / 25) | **3, 3, 5, 5, 7, 7** (jeton 4, pion 2, 29 / 31) | 5, 2, 2, 5, 5, 5 (jeton 3, pion 2, 23 / 27) |
| --- | --- | --- | --- | --- |
| Meilleur joueur | 29 | 28 | 33 | 28 |
| … qui vise l'Éveil / le Sommeil | 41 / 21 | 45 / 23 | 54 / 24 | 48 / 20 |
| Recette d'Éveil / de Rêves | 23 / 16 | 18 / 13 | 23 / 13 | 18 / 8 |
| Table attentive, Éveil / Sommeil | 10,2 / 7,8 | 7,9 / 10,7 | **10,0** / 10,5 | 7,4 / 7,1 |
| Recettes, à fréquence égale du meilleur joueur | | −3,7 ± 2,5 | −4,5 ± 2,3 | −5,1 ± 2,3 |
| Meilleur joueur à 3 / 4 / 5 / 6 joueurs | 32 / 31 / 26 / 31 | 42 / 35 / 25 / 22 | 42 / 43 / 31 / 26 | 33 / 33 / 29 / 20 |
| Fins avant le Tour 5 | aucune | 1 partie sur 600 | aucune | aucune |

- **3, 3, 5, 5, 7, 7** : table attentive +2,1 ± 0,7 points d'Éveil face au maximum fixe ; recette d'Éveil +5,4 ± 1,1. Viser l'Éveil dès le Tour 1 réussit 54 fois sur 100 au meilleur joueur : un peu plus que la limite d'une fois sur deux.
- **5, 2, 2, 5, 5, 5** : sévère aux Tours 2 et 3, ceux qui dépendent le plus des dés. Freine le mieux la recette de Rêves, mais prend 3,6 points de Sommeil à la table attentive. L'écart entre tailles de table ne se réduit pas vraiment.

## Ce que dit la première vague (graine de base 20270401)

| Maximum, jeton / pion, jauges | Meilleur joueur | Recettes, à fréquence égale | Attentive, Éveil / Sommeil |
| --- | --- | --- | --- |
| 4 fixe, 3 / 2, 22 / 25 | 32 | −6,3 ± 3,0 | 6,3 / 9,9 |
| 4 fixe, **4** / 2, 23 / 25 | 39 | −8,0 ± 2,7 | 8,6 / 9,6 |
| 5,2,2,5,5,5, 3 / 2, 23 / 26 | 36 | −8,5 ± 3,2 | 7,0 / 9,7 |
| 5,2,2,5,5,5, **4** / 2, 24 / 26 | 40 | −7,2 ± 3,2 | 9,0 / 10,0 |
| 3,3,5,5,7,7, **4** / 2, 29 / 31 | 35 | −6,6 ± 2,6 | 7,8 / 10,0 |
| 6,6,5,5,4,4, **4** / 2, 29 / 31 | 33 | −6,7 ± 2,7 | 7,2 / 8,3 |
| 4,4,5,5,5,6, **4** / 2, 29 / 29 | 34 | −5,7 ± 3,0 | 6,6 / 11,8 |

- **C'est le poids du jeton qui aide l'Éveil**, avec un maximum fixe comme avec un maximum par tour.
- **L'Éveil de la table attentive et celui de la recette montent ensemble.** Aucun des réglages triés n'aide nettement l'une sans aider l'autre : les deux jouent les mêmes gestes.

## Limites

- Tri de tous les maximums de 2 à 7 à deux changements au plus, quatre couples de poids. 19 tirs, 150 902 parties, graines d'exploration (confirmation : 20270402 et 20270403).
- Le maximum fixe avec un jeton à 4 n'a été joué qu'en première vague, à des hauteurs qui font dépasser la cible au meilleur joueur (39 %). La part exacte du « par tour » n'est donc pas isolée à la confirmation.
- La référence à maximum fixe freine les recettes de 3,7 points ici, contre 4,9 le matin : l'avance des jauges est réelle mais modeste.
- Viser l'Éveil sans l'obtenir coûte toujours 3 points d'Arbres : ce coût ne dépend pas de la règle des fins.
