# Angles morts des bots

Ce que les joueurs simulés ne jouent pas, ou jouent mal. Sur ces sujets, une mesure parle des bots, pas du jeu. `scripts/labo.py consulter` le rappelle dès qu'un de ces mots est demandé.

Chaque ligne donne la mesure qui montre l'angle mort et la commande pour la refaire. Ajoute une ligne dès qu'un angle mort est mesuré ; retire-la, en le notant au journal, quand un bot le comble.

| Mots | Angle mort | Mesure qui le montre | Commande |
| --- | --- | --- | --- |
| Veillée des Racines, Veillée, sanctuaire, Veilleur | Les bots ne jouent presque jamais la Veillée des Racines. Sa valeur pour des joueurs reste inconnue. | Poses sur un sanctuaire : 0,0 % en 1re vague et 0,1 % en 2e pour le bot attentif, 1,5 % et 1,0 % pour le bot expert. Retirer cet usage ne change rien d'établi (24 déc. 2026). | `usages --bot B3_ATTENTIF --usages sanctuaire` |
| Gardien actif, Gardiens actifs, Gardien | Le bot expert se sert peu des Gardiens déjà bâtis. | Poses sur un Gardien actif : 1 % en 1re vague et 3 % en 2e pour le bot expert, contre 18 % et 9 % pour le bot attentif (24 déc. 2026). | `usages --bot B4_EXPERT --usages gardien` |
| cœur, Coupe rase, défense du cœur | Le bot expert ne défend presque pas le cœur. On ne sait pas si cela tient au jeu ou au bot. | Le cœur tombe sur 41,8 % des rayons ; 79 % de ces cœurs tombent sans aucun pion de défense, sur 192 parties (24 déc. 2026). | `causes --bots B4_EXPERT` |
| Colibri, Tamanoir, Ibijau, Téju, tuile rarement bâtie | Le bot expert bâtit rarement quatre tuiles : leur valeur ne se lit que chez le bot attentif. | Bâties dans 5,5 %, 11,7 %, 13,3 % et 16,4 % des parties par le bot expert (tuiles #15, #13, #12, #14), contre 32 à 43 % par le bot attentif (banc du 24 déc. 2026). | `banc --taille complet` |
| B5, quasi optimal, plafond, meilleur jeu possible | Le bot B5 ne joue pas mieux que le bot expert : aucun bot ne donne le plafond du jeu. | B5 moins B4 : −0,04 arbre (de −0,89 à +0,80), 96 paires (pré-tir du 24 déc. 2026). | `comparer --reference-bot B4_EXPERT --variante-bot B5_QUASI_OPTIMAL` |
| appariement, bâtir à deux, entente, convention | Pour bâtir à deux, les bots suivent une convention commune qui n'est pas une règle du jeu. | Sans elle, le bot expert perd 2,46 arbres (de 2,17 à 2,75), 1 536 paires ; le bot attentif ne perd rien d'établi (23 déc. 2026). | `comparer --reference-bot B4_EXPERT --variante-bot B4_SANS_APPARIEMENT` |
| deux familles, accord des bots, indépendance | Les deux familles de bots jugent les positions avec le même barème (`bots/valuation.py`). Leur accord n'est pas une double preuve. | Fait de construction : 1 seul barème pour les 2 familles. Le bot expert simule la suite avec le vrai moteur, puis note la position comme le bot attentif. | `examen --bots B3_ATTENTIF,B4_EXPERT` |

## Défauts connus des instruments

À corriger après la grande campagne, pour ne périmer aucune mesure en cours.

- `comparer` avec le même bot des deux côtés (`--reference-bot X --variante-bot X`) étiquette la cellule `B4_EXPERT`, quel que soit X. Les chiffres sont justes, l'étiquette est fausse.
- `chance` sur un petit plan qui garde les quatre tailles de table (16 ou 32 tables) s'arrête sur une erreur, en calculant la présence des Peuples. Le plan par défaut passe, et un petit plan limité à `--joueurs 3,4` aussi.
