# Des jauges remplies par les Arbres sauvés (2 janvier 2027)

Proposition de l'auteur, essayée sur son « go ». Options `jauge_max`, `poids_jeton`, `poids_pion`, éteintes par défaut (`docs/REGLES_V1_CANDIDAT_MOTEUR.md`, section 7). Rien n'est adopté.

**La règle.** Chaque tour a un maximum de palets perdus. À la fin de l'Assaut, chaque palet perdu en moins pose un marqueur sur **chaque** jauge de fin ouverte (décision de l'auteur). Un jeton spécial qui pare et un pion Oubli pris posent des marqueurs sur leur jauge. Une jauge pleine arrête la partie. Plus de zone B, plus de nombre de bons tours imposé. Les Présages sont hors jeu ; l'Éveil s'ouvre avec un Peuple sauvage, le Sommeil avec un Peuple onirique.

## Réponse courte

**L'architecture fonctionne, et fait mieux que la règle actuelle sur presque tout, sauf pour la table attentive qui vise l'Éveil.** Réglage conseillé : maximum de 4 palets à chaque tour, un jeton vaut 3, un pion vaut 2, jauge Éveil de 22, jauge Sommeil de 25, à toutes les tables.

| Deux séries neuves, fins en % | Règle actuelle | **Jauges 22 / 25** (jeton 3, pion 2) | Jauges 22 / 29 (jeton 3, pion 3) |
| --- | --- | --- | --- |
| Meilleur joueur | 31 | 31 | 34 |
| … qui vise l'Éveil / le Sommeil | 38 / 20 | 45 / 26 | 46 / 27 |
| Recette d'Éveil | 24 | 18 | 18 |
| Recette de Rêves | 16 | 13 | 16 |
| Recette de jetons | 15 | 11 | 11 |
| Table attentive qui vise l'Éveil | 9,8 | 7,3 | 7,5 |
| Table attentive qui vise le Sommeil | 7,2 | 9,8 | 10,5 |
| Meilleur joueur à 3 / 4 / 5 / 6 joueurs | 31 / 36 / 29 / 30 | 44 / 35 / 32 / 23 | 43 / 37 / 34 / 29 |
| Recettes, à fréquence égale du meilleur joueur | | −4,9 ± 3,0 | −6,0 ± 2,9 |

## Les critères, fixés avant de jouer

| Critère | Jauges 22 / 25 | Jauges 22 / 29 |
| --- | --- | --- |
| C1, meilleur joueur 15 à 35 % | tenu (31 %) | tenu de justesse (34 %) |
| C2, aucune fin avant le Tour 5 | tenu pour lui ; 1 partie sur 800 quand il vise l'Éveil | 1 partie sur 400 |
| C3, viser dès le Tour 1, une fois sur deux au plus | tenu (45 et 26 %) | tenu (46 et 27 %) |
| C4, viser sans obtenir, 2 points au plus | inchangé : l'Éveil coûte 3 points. Mesuré fins coupées, il ne dépend pas de la règle des fins | idem |
| C5, recettes sous le meilleur joueur | tenu (64 % d'Arbres contre 75 %) | tenu (64 contre 75 %) |
| C6, 3 contre 6 joueurs, du simple au double | tenu de justesse (44 et 23 %) | tenu (43 et 29 %) |
| C7, recettes −5 points à fréquence égale | à la limite (−4,9 ± 3,0) | tenu (−6,0 ± 2,9) |
| C8, fins sans jeton ni pion, 10 % au plus | tenu (environ 7 %, recomptage) | tenu (environ 7 %, recomptage) |
| C9, table attentive, une fois sur dix pour chaque fin | Sommeil tenu, **Éveil manqué (7 %)** | Sommeil tenu, **Éveil manqué (7,5 %)** |

## Les huit réglages joués (une série, graine de base 20270301)

| Réglage | Meilleur joueur | Recettes, à fréquence égale | Attentive, Éveil / Sommeil |
| --- | --- | --- | --- |
| Maximum 4, poids 1 et 1, jauges 21 / 21 | 26 | −6,0 ± 5,2 | 4 / 11 |
| Maximum 3, poids 1 et 1, jauges 16 / 16 | 26 | −6,1 ± 5,4 | 4 / 10 |
| Maximum 3, poids 2 et 2, jauges 16 / 20 | 31 | −9,3 ± 4,0 | 6 / 11 |
| Maximum 3, poids 3 et 2, jauges 18 / 20 | 34 | −10,2 ± 3,3 | 7 / 10 |
| Maximum 3, poids 3 et 2, jauges 17 / 20 | 37 | −10,5 ± 3,6 | 9 / 11 |
| Maximum 3, poids 3 et 2, hauteurs par taille de table | 29 | −7,8 ± 4,4 | 7 / 8 |
| Maximum 4, poids 3 et 2, jauges 22 / 25 | 32 | −7,5 ± 4,0 | 10 / 11 |
| Maximum 4, poids 3 et 3, jauges 22 / 29 | 35 | −8,1 ± 3,4 | 10 / 12 |

- **Le poids du jeton décide de l'Éveil.** À 1, le meilleur joueur qui vise l'Éveil finit moins souvent (19 %) que celui qui choisit. À 3, l'Éveil redevient un projet.
- **Une hauteur unique suffit** de 3 à 6 joueurs ; les petites tables restent un peu avantagées.
- **En pratique, la fin arrive après 4, 5 ou 6 bons tours** (7, 67 et 26 % au réglage conseillé, recomptage), presque toujours au Tour 6 (77 %) ou au Tour 5 (22 %).
- Les deux tiers des marqueurs viennent des Arbres sauvés, le reste des jetons ou des pions.

## Limites

- 19 tirs, 153 660 parties, graines d'exploration (confirmation : 20270302 et 20270303). L'avance sur les recettes a fondu à la confirmation, comme pour les essais précédents.
- Le maximum est le même à chaque tour. `jauge_max` accepte déjà un maximum par tour ; il n'a pas été essayé.
- Rien n'a été joué en Difficile. Le simulateur ne dit pas si tenir deux jauges de plus de 20 marqueurs est agréable.
