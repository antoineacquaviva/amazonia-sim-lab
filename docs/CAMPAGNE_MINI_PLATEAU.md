# Campagne du mini-plateau des fins anticipées (1er janvier 2027)

> **À lire d'abord (ajouté après la seconde campagne, le 1er janvier 2027 au soir).** Trois conclusions de cette page ne tiennent plus : les points 2, 3 et 4 de « Ce que la campagne montre ». L'Éveil ne résistait qu'à une recette maladroite, et la recette de Rêves ne faisait jeu égal qu'avec un « meilleur joueur » à qui personne n'avait appris à viser une fin. Les chiffres restent exacts pour les joueurs d'alors ; les joueurs ont changé. Résultats à jour et réglage recommandé : `docs/CAMPAGNE_2_MINI_PLATEAU.md`.

Première campagne de la branche `feat/mini-plateau-fins-anticipees`, jouée en tir à la demande sur GitHub (PyPy). Règles : `docs/REGLES_V1_CANDIDAT_MOTEUR.md`, section 7. Joueurs et recettes : `docs/JOURNAL_DES_BOTS.md`, essais 17 et 18. Rien n'est décidé ici : ce sont des mesures, un levier bougé à la fois.

## Ce qui a été joué

- **32 tirs**, environ 113 000 parties : `mp1-*` (14 réglages, commit `97e780c`) et `mp2-*` (les mêmes 14 réglages pour les tables à projet, plus 4 réglages du Sommeil, commit `eef4f74`).
- **Tables** : les 197 départs naturels en Normal, graines d'exploration seulement (`holdout_violations=0` partout). Trois graines par départ, soit 591 parties par profil ; une seule pour le meilleur joueur, soit 197 parties.
- **Réglage de départ** : jeu remanié, protection du Gardien, jeton spécial (deux par Carte Gardien, repris s'il ne pare pas), 5 pions Oubli (un sur chacune des cases 1 à 5), zone A égale au nombre de joueurs, zone B de 5, zone Éveil de 2, zone Sommeil de 5.
- **Commande d'un tir** : `scripts/tir.py demander NOM -- marche2-candidat --volet v1a-socle --plans naturel --profils-graines … --config-json '{…}'`. Chaque constat se relit par `scripts/tir.py lire NOM`.

## Les profils

| Profil | Ce qu'il joue |
| --- | --- |
| Meilleur joueur (`B6_ROLLOUT`) | Joue par anticipation ; il voit les fins, mais personne ne lui a appris à les viser. |
| Table attentive (`B3_ATTENTIF`) | La table de référence. |
| Table qui vise l'Éveil (`S_EVEIL`) | La table attentive, plus : deux Gardiens bâtis aux Tours 1 et 2, un pion en consigne dès que possible, le jeton joué là où elle aurait posé un pion. |
| Table qui vise le Sommeil (`S_SOMMEIL`) | La table attentive, plus la recette de Rêves complète. |
| Chaîne (`C_PROTEGE_CYCLE`) | Automate : bâtir des Gardiens et enchaîner les consignes. |
| Chaîne sobre (`C_CHAINE_SOBRE`) | La même, arrêtée à deux Gardiens. |
| Rêves simple (`S_REVES_SIMPLE`) | Automate : bâtir les Rêves par paires ; deux pions sur le Rêve de la case où ira ma machine secrète. |
| Rêves complète (`S_REVES_COMPLET`) | La même, plus les Rêves chercheurs, le Gardien à Oublis et les Nids à Oublis. |
| Mixte (`S_MIXTE`) | Chaîne sobre, plus la recette de Rêves complète. |

## Résultats

Dans chaque case : **fins par l'Éveil + fins par le Sommeil · Arbres sauvés**, en %. Un quatrième chiffre en gras donne les fins avant le Tour 5, quand il y en a.

| Réglage | Meilleur joueur | Table attentive | Table qui vise l'Éveil | Table qui vise le Sommeil | Chaîne | Chaîne sobre | Rêves simple | Rêves complète | Mixte |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Réglage de départ | 16 + 6 · 63,6 | 3 + 1 · 57,8 | 17 + 0 · 56,2 | 6 + 22 · 65,0 | 8 + 0 · 41,8 | 14 + 0 · 44,0 | 0 + 24 · 60,0 | 0 + 43 · 64,4 | 17 + 13 · 56,1 |
| Sans fin anticipée (7 tours) | 0 + 0 · 63,1 | 0 + 0 · 57,5 | 0 + 0 · 55,3 | 0 + 0 · 63,1 | 0 + 0 · 41,2 | 0 + 0 · 42,7 | 0 + 0 · 58,1 | 0 + 0 · 60,8 | 0 + 0 · 53,7 |
| Sans pions Oubli, sans fin anticipée | 0 + 0 · 66,1 | 0 + 0 · 57,9 | 0 + 0 · 55,5 | 0 + 0 · 71,5 | 0 + 0 · 41,2 | 0 + 0 · 42,7 | 0 + 0 · 62,6 | 0 + 0 · 72,9 | 0 + 0 · 66,3 |
| Zone A : joueurs − 1 | 8 + 1 · 63,5 | 1 + 0 · 57,7 | 7 + 0 · 55,5 | 3 + 10 · 64,0 | 1 + 0 · 41,3 | 3 + 0 · 42,9 | 0 + 13 · 59,2 | 0 + 24 · 62,9 | 6 + 6 · 54,8 |
| Zone A : joueurs + 1 | 31 + 7 · 63,5 | 6 + 1 · 58,0 | 38 + 0 · 57,5 | 10 + 31 · 65,9 | 29 + 0 · 43,4 | 37 + 0 · 46,0 | 0 + 31 · 60,7 | 0 + 59 · 65,7 | 28 + 21 · 57,8 |
| Zone B de 4 | 37 + 7 · 64,0 · **2** | 18 + 1 · 58,9 · **1** | 48 + 0 · 59,0 · **2** | 20 + 36 · 67,9 · **4** | 46 + 0 · 45,1 · **1** | 51 + 0 · 48,0 · **2** | 11 + 36 · 62,8 · **4** | 6 + 66 · 68,1 · **9** | 32 + 30 · 60,1 · **5** |
| Zone B de 6 | 2 + 1 · 63,0 | 1 + 0 · 57,6 | 3 + 0 · 55,3 | 1 + 5 · 63,5 | 0 + 0 · 41,2 | 0 + 0 · 42,8 | 0 + 6 · 58,5 | 0 + 13 · 61,8 | 2 + 2 · 54,0 |
| Zone Éveil de 3 | 4 + 7 · 63,8 | 1 + 1 · 57,7 | 5 + 0 · 55,5 | 1 + 25 · 64,9 | 7 + 0 · 41,7 | 9 + 0 · 43,6 | 0 + 24 · 60,0 | 0 + 43 · 64,4 | 4 + 21 · 55,6 |
| Zone Sommeil de 4 | 20 + 11 · 64,1 | 3 + 2 · 57,9 | 17 + 0 · 56,2 | 4 + 41 · 66,5 | 8 + 0 · 41,8 | 14 + 0 · 44,0 | 0 + 42 · 62,0 | 0 + 60 · 66,1 | 15 + 21 · 56,7 |
| Éveil 3 et Sommeil 4 | 4 + 17 · 63,5 | 1 + 2 · 57,8 | 5 + 0 · 55,5 | 1 + 43 · 66,4 | 7 + 0 · 41,7 | 9 + 0 · 43,6 | 0 + 42 · 62,0 | 0 + 60 · 66,1 | 3 + 31 · 56,5 |
| Zone Sommeil de 6 | 16 + 0 · 63,7 | 3 + 0 · 57,8 | 17 + 0 · 56,2 | 8 + 4 · 63,9 | 8 + 0 · 41,8 | 14 + 0 · 44,0 | 0 + 6 · 58,5 | 0 + 13 · 61,8 | 19 + 0 · 55,2 |
| Zone Sommeil de 5 / 5 / 6 / 6 | 16 + 0 · 63,6 | 3 + 0 · 57,8 | 17 + 0 · 56,2 | 8 + 5 · 64,0 | 8 + 0 · 41,8 | 14 + 0 · 44,0 | 0 + 8 · 58,7 | 0 + 18 · 62,0 | 19 + 3 · 55,3 |
| 4 pions Oubli (cases 1 à 4) | 16 + 1 · 61,7 | 3 + 0 · 57,4 | 17 + 0 · 55,9 | 5 + 3 · 60,5 | 8 + 0 · 41,8 | 14 + 0 · 44,0 | 0 + 4 · 53,4 | 0 + 10 · 58,3 | 14 + 1 · 51,7 |
| 4 pions Oubli et Sommeil de 4 | 17 + 7 · 61,8 | 3 + 1 · 57,4 | 17 + 0 · 55,9 | 4 + 18 · 61,6 | 8 + 0 · 41,8 | 14 + 0 · 44,0 | 0 + 16 · 54,6 | 0 + 32 · 60,4 | 13 + 9 · 52,2 |
| 6 pions Oubli (un par case) | 12 + 19 · 66,7 | 3 + 1 · 58,1 | 17 + 0 · 56,3 | 5 + 49 · 71,4 | 8 + 0 · 41,8 | 14 + 0 · 44,0 | 0 + 61 · 69,3 | 0 + 70 · 72,8 | 18 + 32 · 64,0 |
| 10 pions Oubli (deux sur les cases 1 à 5) | 17 + 20 · 66,9 | 3 + 2 · 58,1 | 17 + 0 · 56,3 | 4 + 56 · 72,8 | 8 + 0 · 41,8 | 14 + 0 · 44,0 | 0 + 51 · 66,5 | 0 + 74 · 73,5 | 10 + 46 · 66,2 |
| Jeton à usage unique | 14 + 3 · 63,7 | 3 + 1 · 57,8 | 11 + 0 · 55,1 | 5 + 22 · 65,0 | 8 + 0 · 41,7 | 13 + 0 · 43,9 | 0 + 24 · 60,0 | 0 + 43 · 64,4 | 16 + 13 · 56,0 |
| Jetons par Peuple | 13 + 4 · 62,8 | 3 + 1 · 57,9 | 18 + 0 · 56,4 | 6 + 22 · 65,0 | 8 + 0 · 41,8 | 14 + 0 · 43,9 | 0 + 24 · 60,0 | 0 + 43 · 64,4 | 17 + 13 · 56,1 |

### Le réglage de départ, par taille de table

| Profil | 3 joueurs | 4 joueurs | 5 joueurs | 6 joueurs |
| --- | --- | --- | --- | --- |
| Meilleur joueur | 5 + 0 · 61,8 | 11 + 0 · 62,3 | 15 + 3 · 65,0 | 25 + 15 · 63,6 |
| Table attentive | 2 + 0 · 57,7 | 4 + 1 · 59,1 | 4 + 0 · 58,3 | 1 + 0 · 56,4 |
| Table qui vise l'Éveil | 15 + 0 · 55,8 | 13 + 0 · 56,3 | 18 + 0 · 56,7 | 22 + 0 · 55,7 |
| Table qui vise le Sommeil | 5 + 2 · 62,2 | 4 + 6 · 64,5 | 5 + 22 · 65,5 | 9 + 39 · 65,8 |
| Chaîne | 18 + 0 · 47,4 | 8 + 0 · 42,9 | 6 + 0 · 41,1 | 8 + 0 · 40,0 |
| Chaîne sobre | 18 + 0 · 47,4 | 7 + 0 · 44,0 | 16 + 0 · 44,0 | 14 + 0 · 42,8 |
| Rêves simple | 0 + 2 · 58,6 | 0 + 5 · 58,4 | 0 + 25 · 60,0 | 0 + 43 · 61,9 |
| Rêves complète | 0 + 17 · 63,3 | 0 + 20 · 62,4 | 0 + 50 · 65,0 | 0 + 62 · 65,7 |
| Mixte | 8 + 7 · 56,2 | 9 + 7 · 55,3 | 17 + 17 · 56,6 | 26 + 16 · 56,2 |

## Ce que la campagne montre

1. **Aucune fin avant le Tour 5 tant que la zone B fait 5.** Avec une zone B de 4, il en revient pour tous les profils, jusqu'à 9 % pour la recette de Rêves complète.
2. *(Dépassé.)* **Le meilleur joueur est dans la cible au réglage de départ** : 22 % de fins anticipées (16 par l'Éveil, 6 par le Sommeil), pour une cible de 15 à 35 %.
3. *(Dépassé.)* **L'Éveil résiste aux recettes.** Les deux chaînes finissent 8 et 14 % de leurs parties et sauvent 42 et 44 % des Arbres, loin derrière la table attentive (58 %). La table qui vise l'Éveil l'obtient dans 17 % des parties, au prix de 1,6 point d'Arbres.
4. *(Dépassé pour la comparaison avec le meilleur joueur.)* **Le Sommeil ne résiste pas encore.** La recette de Rêves complète finit 43 % de ses parties par le Sommeil et sauve 64,4 % des Arbres, contre 63,6 % pour le meilleur joueur. Sans fin anticipée elle est à 60,8 % : c'est la fin anticipée qui lui donne ses 3,6 points.
5. **Les pions Oubli ferment la faille du jeu de base.** Sur sept tours sans fin anticipée, la recette complète passe de 72,9 % d'Arbres sauvés sans pions à 60,8 % avec cinq pions ; le meilleur joueur passe de 66,1 à 63,1 %, la table attentive ne bouge pas.
6. **Le nombre de pions pèse lourd.** Un sixième pion, en case 6, remonte la recette complète à 70 % de fins et 72,8 % d'Arbres. Un pion de moins (quatre) la ramène à 10 % et 58,3 %, mais ferme le Sommeil au meilleur joueur et lui coûte 2 points.
7. **La taille de la zone Sommeil règle la recette sans toucher à l'Éveil.** À 4 : 60 % de fins pour la recette complète. À 5 : 43 %. À 6 : 13 %, et 61,8 % d'Arbres, sous le meilleur joueur. À 5 / 5 / 6 / 6 selon la taille de la table : 18 %. Mais à 6 emplacements, le meilleur joueur n'obtient plus jamais le Sommeil.
8. **La zone A ouvre ou ferme tout à la fois.** Une case de moins divise les fins à peu près par deux, ou plus, pour tous les profils (9 % pour le meilleur joueur) ; une case de plus les fait monter à 38 % pour le meilleur joueur, 37 % pour la chaîne sobre et 59 % pour la recette de Rêves complète.
9. **Les fins grandissent avec la table.** Au réglage de départ, le meilleur joueur finit tôt 5 % de ses parties à 3 joueurs, 11 % à 4, 18 % à 5 et 40 % à 6. La recette de Rêves complète : 17, 20, 50 et 62 %.
10. **La zone Éveil de 3 ferme presque l'Éveil** : 4 % pour le meilleur joueur, 5 % pour la table qui le vise.
11. **Jetons par Gardien ou par Peuple : aucun écart mesurable** à ce réglage. Le jeton à usage unique touche surtout la table qui vise l'Éveil, qui passe de 17 à 11 %.

## Limites

- Le meilleur joueur n'est mesuré que sur 197 parties par réglage : ses pourcentages de fins se lisent à 5 ou 6 points près, ses Arbres sauvés à un ou deux points près (ordre de grandeur, non calculé partie par partie).
- Personne n'a appris au meilleur joueur à viser une fin. Ses 6 % de Sommeil disent ce qu'il obtient sans le chercher ; la table qui vise le Sommeil en obtient 22 %.
- Les joueurs simulés ne surveillent pas la zone A et n'économisent pas les pions Oubli.
- Les automates `C_REVES_SECRET`, `C_REVES_COMPLET` et `C_MIXTE`, mesurés dans la première vague, sont des versions simplifiées et ne figurent pas dans ce tableau (`docs/JOURNAL_DES_BOTS.md`, essai 18).
- Les cinq Cartes à exceptions ne sont pas écrites ; les conditions d'existence des deux fins sont provisoires.
