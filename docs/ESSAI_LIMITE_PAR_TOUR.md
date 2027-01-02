# Une limite de zone A propre à chaque tour (2 janvier 2027)

Essai demandé par l'auteur. Question : la limite qui fait un bon tour (moins de 4 palets partis) doit-elle changer d'un tour à l'autre ? Option `zone_a_par_tour`, éteinte par défaut. Zone B de 5, Éveil de 2, Sommeil de 5, cinq pions, comme au réglage recommandé. Rien n'est adopté.

## Réponse courte

**Oui, cela passe la barre fixée d'avance, d'un peu.** La meilleure forme est « souple au début, sévère à la fin » : **moins de 3, 6, 6, 2, 2, 2** palets, du Tour 1 au Tour 6. À fréquence de fins égale pour le meilleur joueur, les recettes obtiennent 6,1 ± 2,0 points de fins de moins (barre : 5). Le prix : six nombres à suivre, un équilibre moins bon entre les tailles de table, et des tables attentives un peu moins servies.

| Trois séries de parties neuves | Limite fixe de 4 | 3, 6, 6, 2, 2, 2 | Écart direct |
| --- | --- | --- | --- |
| Meilleur joueur, fins | 29 % | 32 % | +2,9 ± 2,6 |
| Recette d'Éveil | 23 % | 20 % | −3,1 ± 1,5 |
| Recette de Rêves | 18 % | 14 % | −4,6 ± 1,2 |
| Table attentive qui vise l'Éveil | 11 % | 10 % | −1,2 ± 1,2 |
| Table attentive qui vise le Sommeil | 8 % | 7 % | −0,8 ± 0,9 |
| Meilleur joueur à 3 / 4 / 5 / 6 joueurs | 31 / 35 / 27 / 28 % | 44 / 40 / 29 / 25 % | |

Aucune fin avant le Tour 5. Le coût de viser l'Éveil sans l'obtenir n'a pas été remesuré.

## Comment

1. **Enregistrer** 17 730 parties de sept tours pleins (`c3f-*`, graines de base 20270201 et 20270202).
2. **Mesurer chaque tour.** Les Tours 2 et 3 ne distinguent presque pas le meilleur joueur des recettes aux limites de 4 et plus. Les Tours 4 à 6 le font (7 à 21 points d'écart de bons tours).
3. **Recompter** les 905 combinaisons à deux changements au plus (limites 2 à 6), puis les 117 649 de 1 à 7, tri sur une moitié, vérification sur l'autre (accord 0,70). Le recomptage est exact pour les recettes ; pour le meilleur joueur, qui s'adapte, il classe bien (corrélation 0,87) mais sous-estime les fins.
4. **Rejouer** huit réglages sur les mêmes tirages (`c3r-*`, 20270203) : limites fixes 3, 4, 5 et cinq limites par tour.
5. **Confirmer** les deux meilleurs (`c3c-*`, 20270204 et 20270205), contre les limites fixes 4 et 5.

| Parties rejouées, à fréquence égale du meilleur joueur | Meilleur joueur | Recettes | Tables attentives qui visent |
| --- | --- | --- | --- |
| 3, 6, 6, 2, 2, 2 | 32 % | −6,5 ± 3,0 | −2,5 ± 1,7 |
| 2, 3, 6, 6, 6, 6 | 46 % (hors cible) | −6,4 ± 3,1 | +0,7 ± 2,0 |
| 2, 5, 5, 5, 5, 2 | 31 % | −4,3 ± 3,2 | −0,2 ± 1,7 |
| 5, 5, 5, 3, 3, 3 | 37 % | −3,2 ± 2,8 | −0,8 ± 1,5 |
| 3, 5, 3, 3, 3, 3 | 25 % | −2,3 ± 3,1 | −0,3 ± 1,2 |

À la confirmation : 3, 6, 6, 2, 2, 2 donne −5,7 ± 2,9 ; 2, 3, 5, 5, 5, 5 donne −5,2 ± 2,6, sans rien prendre aux tables attentives, mais le meilleur joueur dépasse la cible (37 %) et la recette de jetons progresse.

## Lecture de la piste suivante : des jauges remplies par les Arbres sauvés

Idée de l'auteur (2 janvier, 9 h 15) : chaque tour a un maximum de palets ; chaque palet perdu en moins met un marqueur sur chaque jauge de fin ouverte. Plus de zone B. Simple recomptage sur les parties `c3f-*` : **aucune partie n'a été jouée avec cette règle.**

| Recomptage, fins en % | Meilleur joueur | Recette d'Éveil | Recette de Rêves | Attentive, vise l'Éveil | Attentive, vise le Sommeil | Sans projet |
| --- | --- | --- | --- | --- | --- | --- |
| Jauges simples : maximum 4, seuils 21, jeton et pion valent 1 | 24 | 6 | 12 | 4 | 11 | 2 |
| Architecture actuelle, à la même fréquence | 24 | 35 | 24 | 17 | 12 | 4 |
| Jauges pondérées : maximum 3, jeton 3, pion 2, seuils É 19/18/18/17, S 21/20/21/20 | 20 | 14 | 10 | 5 | 8 | 1 |
| Architecture actuelle, à la même fréquence | 20 | 29 | 20 | 13 | 10 | 3 |

- Les jauges séparent bien mieux le bon joueur des recettes que la limite par tour.
- Aux jauges simples, l'Éveil et le Sommeil se confondent presque : la table qui vise l'Éveil finit moins souvent (17 %) que celle qui choisit. Avec des jetons et des pions plus lourds, aucune fin n'arrive sans eux.
- Les jauges simples défavorisent les grandes tables (38 / 29 / 25 / 14 % de 3 à 6 joueurs) : il faut des seuils par taille de table.
- En pratique, la fin arrive encore après 5 ou 6 bons tours (67 et 33 %).
