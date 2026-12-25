# Campagne rejouée sur le jeu adopté (25 décembre 2026)

La campagne complète du 24 décembre avait été jouée sur le jeu v1.0-rc5 (commit `9ece71d`). Elle est rejouée ici sur le jeu adopté, « La Clairière aux Racines » active par défaut, code du commit `c15b919`. Cette note ne donne que des faits ; elle ne propose aucune règle.

## Ce qui a été joué

- Quatre tirs sur GitHub (`campagne-clairiere-a` à `d`), réunis sans rien rejouer : douze étapes sur douze, 11 624 s de jeu, dont 66 754 parties pour la campagne d'origine.
- Rapport : `data/digests/pre_tir/pre_tir_clairiere_full.md` (à lire), `pre_tir_clairiere_full.json` et `campagne_clairiere_full.json`.
- Les mesures sont au registre, à jour : `uv run python scripts/labo.py consulter MOT`.

## Les bots sur le nouveau jeu

| Niveau | Score officiel, en arbres | Fins anticipées, % des parties |
| --- | --- | --- |
| Hasard | 17,97 (de 17,35 à 18,58) | 0,8 |
| Débutant | 20,34 (de 19,69 à 20,99) | 0,0 |
| Familial | 21,97 (de 21,25 à 22,69) | 1,0 |
| Attentif | 35,77 (de 34,85 à 36,70) | 23,6 |
| Expert | 35,76 (de 34,74 à 36,77) | 42,6 |
| Quasi optimal | 35,69 (de 34,68 à 36,71) | 40,4 |

Sur l'ancien jeu, le même banc donnait 35,37 pour l'attentif, 35,79 pour l'expert et 35,78 pour le quasi optimal.

**Contrôle des bots (`labo.py controle`) : feu vert sur les quatre épreuves.** Attentif moins familial : 13,80 arbres (alerte sous 8). Écart attentif-expert : 0,02 arbre (alerte au-dessus de 3). Tuile la moins bâtie : 32 % des parties (alerte sous 20 %). Première pose : le bot attentif regrette moins que le hasard.

## Ce qui a bougé par rapport à l'ancien jeu

Rapport `labo.py bouge`, de `pre-tir-full-9ece71d` à chacun des quatre tirs : **403 mesures comparées, 3 dépassent leur marge**, 65 sont identiques, 335 changent sans dépasser leur marge.

| Mesure | Ancien jeu | Jeu adopté | Marge |
| --- | --- | --- | --- |
| Perte si tout le Tour 7 est joué au hasard, bot expert | 0,44 arbre | 0,24 arbre | ±0,17 |
| Perte de la table privée de tout Enracinement choisi, bot attentif | 0,70 arbre | 0,33 arbre | ±0,31 |
| Arbres repoussés au Décompte, sur 100 au départ, sonde des machines indifférenciées, bot attentif | 12,00 | 12,70 | ±0,64 |

Les deux premières vont dans le sens de la règle : au Tour 7, l'Accalmie a disparu et le Dernier Enracinement est automatique, donc les choix de fin de partie pèsent moins. Trois dépassements sur 403 restent proches de ce que le hasard seul produit avec des marges à 95 %.

Des mesures n'ont pas de vis-à-vis : celles qui portaient sur l'ancien Tapir, l'ancienne Termitière ou la Veillée des Racines, et celles qui portent sur leurs remplaçants.

## Réserves

- Ce sont des joueurs simulés. Aucun ne bâtit son plan sur la Clairière, et les deux familles partagent le même barème (`docs/ESSAI_CLAIRIERE_AUX_RACINES.md`, section 5).
- Les mesures de l'ancien jeu restent au registre, classées « historique ».
