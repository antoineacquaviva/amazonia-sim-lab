# Angles morts des bots

Ce que les joueurs simulés ne jouent pas, ou jouent mal. Sur ces sujets, une mesure parle des bots, pas du jeu. `scripts/labo.py consulter` le rappelle dès qu'un de ces mots est demandé.

Chaque ligne donne la mesure qui montre l'angle mort et la commande pour la refaire. Ajoute une ligne dès qu'un angle mort est mesuré ; retire-la, en le notant au journal, quand un bot le comble.

| Mots | Angle mort | Mesure qui le montre | Commande |
| --- | --- | --- | --- |
| Veillée des Racines, Veillée, sanctuaire, Veilleur, Clairière, Éveil | Les bots ne jouent presque jamais la Veillée des Racines. Sa valeur pour des joueurs reste inconnue. Sous la règle à l'essai « La Clairière aux Racines », c'est pareil : aucun bot ne bâtit son plan sur la Clairière (`docs/ESSAI_CLAIRIERE_AUX_RACINES.md`). | Poses sur un sanctuaire : 0,0 % en 1re vague et 0,1 % en 2e pour le bot attentif, 1,5 % et 0,8 % pour le bot expert. Interdire ces poses coûte 0,27 arbre (de 0,06 à 0,47) à la table du bot expert, et rien d'établi à celle du bot attentif (campagne du 24 déc. 2026, commit `9ece71d`). | `usages --bot B3_ATTENTIF --usages sanctuaire` |
| Gardien actif, Gardiens actifs, Gardien | Le bot expert se sert peu des Gardiens déjà bâtis. | Poses sur un Gardien actif : 1,0 % en 1re vague et 2,2 % en 2e pour le bot expert, contre 17,6 % et 9,5 % pour le bot attentif (campagne du 24 déc. 2026, commit `9ece71d`). | `usages --bot B4_EXPERT --usages gardien` |
| cœur, Coupe rase, défense du cœur | Le bot expert ne défend presque pas le cœur. On ne sait pas si cela tient au jeu ou au bot. | Le cœur tombe sur 41,3 % des rayons (de 39,4 à 43,2) ; 84 % de ces cœurs tombent sans aucune défense, sur 768 parties. Pour le bot attentif : 36,0 % des rayons, dont 25 % sans aucune défense (campagne du 24 déc. 2026, commit `9ece71d`). | `causes --bots B4_EXPERT` |
| Colibri, Tamanoir, Ibijau, Téju, tuile rarement bâtie | Le bot expert bâtit rarement quatre tuiles : leur valeur ne se lit que chez le bot attentif. | Bâties dans 5,5 %, 11,7 %, 13,3 % et 16,4 % des parties par le bot expert (tuiles #15, #13, #12, #14), contre 32 %, 43 %, 71 % et 40 % par le bot attentif (banc de la campagne du 24 déc. 2026, commit `9ece71d`). | `banc --taille complet` |
| B5, quasi optimal, plafond, meilleur jeu possible | Le bot B5 ne joue pas mieux que le bot expert : aucun bot ne donne le plafond du jeu. | Au banc, score officiel sur 394 parties : B5 35,78 arbres (de 34,77 à 36,79), bot expert 35,79 (de 34,77 à 36,82) (campagne du 24 déc. 2026, commit `9ece71d`). | `banc --taille complet` |
| appariement, bâtir à deux, entente, convention | Pour bâtir à deux, les bots suivent une convention commune qui n'est pas une règle du jeu. | Sans elle, le bot expert perd 2,86 arbres (de 2,55 à 3,16), 1 536 paires ; le bot attentif ne perd rien d'établi (+0,02, de −0,23 à +0,27, 192 paires) (campagne du 24 déc. 2026, commit `9ece71d`). | `comparer --reference-bot B4_EXPERT --variante-bot B4_SANS_APPARIEMENT` |
| deux familles, accord des bots, indépendance | Les deux familles de bots jugent les positions avec le même barème (`bots/valuation.py`). Leur accord n'est pas une double preuve. | Fait de construction : 1 seul barème pour les 2 familles. Le bot expert simule la suite avec le vrai moteur, puis note la position comme le bot attentif. | `examen --bots B3_ATTENTIF,B4_EXPERT` |

## Défauts des instruments

Aucun défaut ouvert. Deux défauts, trouvés le 24 décembre 2026, sont restés en place pendant l'analyse de la campagne, puis ont été corrigés le même jour, chacun avec son test. Aucun ne touchait un chiffre de la campagne `9ece71d`, et le catalogue rejoué avant et après la correction donne les mêmes mesures (`labo.py bouge --depuis f33ab7b`).

- `comparer` avec le même bot des deux côtés (`--reference-bot X --variante-bot X`) étiquetait la cellule du bot de `--bots` (`B4_EXPERT` par défaut). Les chiffres étaient ceux du bot X. La cellule porte maintenant le bot qui joue vraiment. Un résultat produit avant le commit de correction peut garder la mauvaise étiquette.
- `chance` sur un petit plan qui garde les quatre tailles de table (16 ou 32 tables) s'arrêtait sur une erreur, en cherchant la marge de la présence d'un Peuple. La commande va maintenant au bout et dit que la présence n'est pas donnée : il faut au moins trois tables par taille et difficulté.
