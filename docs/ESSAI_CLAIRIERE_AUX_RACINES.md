# Essai de règle : « La Clairière aux Racines »

État au 24 décembre 2026. La règle est **à l'essai et éteinte par défaut** : le jeu joué reste v1.0-rc5. Elle vit sur la branche `regle-clairiere` ; les mesures ci-dessous sont jouées sur le code du commit `5bdee81`. L'auteur décide de l'adopter ou non. Avant toute adoption, une autre IA doit relire l'adaptation des bots (exigence D5).

## En bref

- **La règle est codée** en cinq options. Tant qu'elles sont éteintes, les 649 parties témoins du jeu actuel sont identiques.
- **Les deux familles de bots la jouent** sans connaître aucune carte par son nom. Sur le jeu actuel, ils jouent comme avant : les 41 mesures d'essai du catalogue, rejouées avant et après, sont toutes identiques.
- **Mesure :** 15 tirs sur GitHub, 143 808 parties.
- **Score :** le bouquet complet déplace le score de −0,06 à +0,46 arbre selon les joueurs simulés, pour un score d'environ 33 arbres. Aucun de ces écarts n'atteint 1 arbre.
- **Éveil de la Forêt :** il arrive plus souvent chez les joueurs qui le jouent déjà. Bot expert : de 7,9 % à 10,9 % des parties.
- **Le Cœur fait l'essentiel de l'effet sur l'Éveil.** Les deux cartes ajoutent peu, et leur pouvoir vaut à peu près celui des anciennes.
- **Verrou avant le Tour 4 (témoin) :** il coûte de 0,3 à 1,4 arbre, parce qu'il ferme aussi le Sommeil du Patron aux Tours 1 à 3.
- **Limite principale :** aucun joueur simulé ne bâtit son plan sur la Clairière. La mesure dit ce que la règle fait à des tables qui jouent comme aujourd'hui.

## 1. Ce qui est essayé

Texte de l'auteur du 24 décembre 2026, avec ses arbitrages du même jour.

| Option | Ce qu'elle allume |
| --- | --- |
| `clairiere` | Le nouveau Cœur : places de Veilleur communes à toute la table, un seul Veilleur par joueur et par tour, Bilan juste après l'Assaut aux Tours 1 à 6, Éveil de la Forêt, Dernier Enracinement |
| `tapir_clairiere` | Le nouveau Tapir (#07) : aucune place de Défenseur tant qu'il est Actif ; les Mammifères comptent parmi les joueurs qui veillent dès qu'un vrai pion veille |
| `termitiere_clairiere` | La nouvelle Termitière-Cathédrale (#16) : ponte normale, puis elle s'enracine dès que sa parcelle porte deux Insectes |
| `eveil_marge_veilleurs` | Témoin « Clairière pure » : la marge de l'Éveil se compte en pions Veilleurs, et non en Gardiens et Nids Enracinés |
| `clairiere_cases_sombres_min=3` | Témoin : Clairière et Bilan fermés tant qu'il n'y a pas trois cases Tactique sombres (Tours 1 à 3) |

Le « bouquet » réunit les trois premières. Le Sommeil du Patron garde sa condition actuelle. Ce que joue exactement le moteur est décrit dans [`REGLES_RC5_MOTEUR.md`](REGLES_RC5_MOTEUR.md), section « Règle à l'essai ».

## 2. Quatre lectures du texte, confirmées par l'auteur

L'auteur les a confirmées le 24 décembre 2026 : le moteur joue bien ce qu'il voulait tester.

1. **Le Bilan a lieu avant l'Accalmie.** Aujourd'hui : Assaut, Accalmie, Bilan. Avec la règle : Assaut, Bilan, Accalmie. C'est l'effet voulu : la marge de l'Éveil repose sur les Gardiens et Nids Enracinés, et le Bilan passe avant l'Accalmie pour préserver le pari pris sous paravent. Une tuile enracinée pendant l'Accalmie ne compte qu'au Bilan du tour suivant. Pour le Sommeil du Patron, rien ne change. Regard local sur le jeu actuel : l'Accalmie n'a changé l'issue d'aucune fin anticipée, sur 2 304 parties du bot attentif et 192 du bot expert.
2. **Au Tour 7, il n'y a plus d'Accalmie.** Sitôt l'Assaut achevé, le chantier s'arrête : Dernier Enracinement automatique, sans limite, puis Décompte final. Aujourd'hui, l'Accalmie se joue au Tour 7 (décision 10 de l'auteur, 23 décembre) : l'auteur revient sur cette décision pour la règle à l'essai. Toutes les fins de partie se déroulent ainsi de la même façon, et un arrêt sans enjeu disparaît sur BGA. Les constructions de fin de tour n'existent déjà pas au Tour 7. Effet sur le score : environ +0,1 arbre sur les parties qui vont au bout (regard local, 552 paires du bot attentif).
3. **Le témoin « trois cases sombres » ferme tout le Bilan avant le Tour 4,** Sommeil du Patron compris : c'était sa raison d'être. Aujourd'hui, le Sommeil finit des parties dès le Tour 2 (regard local, 768 parties du bot attentif : 51 des 181 parties finies par le Sommeil s'arrêtent aux Tours 2 et 3, aucune au Tour 1). Le témoin n'est pas à rejouer : son coût confirme le choix d'une règle de base ouverte dès le Tour 1.
4. **Le Dernier Enracinement n'est pas gratuit, et il se joue sans décision.** Conditions d'un Enracinement normal : seuls les Gardiens et les Nids encore Actifs, avec un Défenseur du Gouverneur sur la tuile ou sur une parcelle boisée d'un des deux rayons de sa frontière. Un Veilleur de la Clairière ne compte pas ; un même pion ne sert qu'une fois ; les pions qui ne peuvent servir qu'une tuile passent d'abord. Une tuile par Gouverneur lors d'un arrêt anticipé, sans plafond au Tour 7, tant qu'il reste des Souches non couvertes. Le moteur choisit la tuile qui porte le plus de symboles de Repousse ; à égalité, le plus petit numéro.

## 3. Comment c'est mesuré

- **Des paires de parties.** Même table, mêmes tirages, mêmes graines de bot ; une partie sous chaque règle. L'écart est « règle à l'essai moins référence », en arbres, au score officiel. Les parenthèses donnent l'intervalle à 95 %.
- **Deux familles de joueurs simulés,** le bot attentif et le bot expert, chacun sous trois réglages : il ignore les fins anticipées, il les compte avec un bonus (réglage courant), ou il les cherche.
- **Avec et sans la convention d'appariement** des constructions.
- **Ligne de base.** Les bots adaptés jouent le jeu actuel exactement comme avant (parties témoins et catalogue identiques). Les écarts ci-dessous viennent donc de la règle.
- **Colonnes « Éveil » et « Sommeil seul » :** part des parties finies par cette voie, dans la référence puis sous la règle à l'essai. « Éveil » compte aussi les parties où les deux fins arrivent ensemble.

**Les bots jouent-ils le geste ?** Regard local, jeu actuel puis bouquet :

| Joueurs simulés | Parties où un Veilleur est posé | Parties où la Veillée est formée | Parties |
| --- | --- | --- | --- |
| Attentif, réglage courant | 0,5 % → 1,6 % | 0,5 % → 1,6 % | 384 |
| Attentif, cherche la fin anticipée | 19,8 % → 28,6 % | 17,4 % → 18,2 % | 384 |
| Expert, réglage courant | 21,9 % → 25,0 % | 14,6 % → 20,8 % | 96 |

Le bot attentif, dans son réglage courant, ne veille presque jamais : ses lignes ne disent rien de l'Éveil. Elles disent ce que le reste de la règle fait au score.

## 4. Résultats

### 4.1 Le bouquet complet contre le jeu actuel (197 tables)

| Joueurs simulés | Écart de score | Éveil, % des parties | Sommeil seul, % des parties | Paires |
| --- | --- | --- | --- | --- |
| Expert, ignore les fins anticipées | +0,06 (de −0,02 à +0,14) | 0,0 → 0,1 | 21,0 → 21,2 | 1536 |
| Expert, réglage courant | −0,06 (de −0,16 à +0,04) | 7,9 → 10,9 | 36,1 → 34,4 | 1536 |
| Expert, cherche la fin anticipée | +0,12 (de −0,01 à +0,24) | 6,5 → 11,3 | 43,1 → 41,7 | 1536 |
| Attentif, ignore les fins anticipées | +0,46 (de +0,36 à +0,55) | 0,0 → 0,0 | 30,1 → 30,1 | 1536 |
| Attentif, réglage courant | +0,27 (de +0,17 à +0,37) | 0,2 → 0,7 | 24,7 → 25,2 | 1536 |
| Attentif, cherche la fin anticipée | +0,08 (de −0,02 à +0,19) | 7,4 → 9,0 | 26,1 → 26,4 | 1536 |

- **Le score bouge peu :** nul pour le bot expert, de +0,1 à +0,5 arbre pour le bot attentif.
- **L'Éveil arrive plus souvent chez ceux qui le jouent.** Bot expert : de 7,9 % à 10,9 % des parties dans son réglage courant, de 6,5 % à 11,3 % quand il cherche la fin. Bot attentif qui cherche la fin : de 7,4 % à 9,0 %, à la limite de ce que 1 536 paires distinguent. Le Sommeil seul recule un peu ou reste stable.
- **Le gain du bot attentif ne vient pas de l'Éveil,** qu'il ne joue presque pas. Il vient surtout du Dernier Enracinement. Regard local sur 768 paires du Cœur seul : 216 s'arrêtent tôt, au même tour sous les deux règles, avec en moyenne 0,5 symbole de Repousse et 0,7 arbre de plus à l'arrêt.
- **Au score du Tour 7,** celui qu'on aurait si toutes les parties allaient au bout, le bot expert perd 0,3 arbre (de −0,40 à −0,23). Explication probable : les pions qui veillent ne défendent pas. Au score officiel, l'arrêt anticipé compense.

### 4.2 Le nouveau Cœur seul

Toutes tables, les anciennes cartes gardant leur pouvoir là où elles siègent :

| Joueurs simulés | Écart de score | Éveil, % des parties | Sommeil seul, % des parties | Paires |
| --- | --- | --- | --- | --- |
| Expert, ignore les fins anticipées | +0,04 (de −0,01 à +0,09) | 0,0 → 0,0 | 19,3 → 19,3 | 192 |
| Expert, réglage courant | −0,06 (de −0,14 à +0,02) | 7,9 → 9,8 | 36,1 → 35,0 | 1536 |
| Expert, cherche la fin anticipée | +0,13 (de +0,05 à +0,22) | 6,5 → 10,3 | 43,1 → 42,5 | 1536 |
| Attentif, ignore les fins anticipées | +0,25 (de +0,20 à +0,30) | 0,0 → 0,0 | 28,1 → 28,1 | 768 |
| Attentif, réglage courant | +0,12 (de +0,07 à +0,16) | 0,2 → 0,1 | 24,7 → 25,3 | 1536 |
| Attentif, cherche la fin anticipée | +0,01 (de −0,03 à +0,06) | 7,4 → 7,1 | 26,1 → 26,4 | 1536 |

Sur les 85 tables où ni le Tapir ni la Termitière ne siègent :

| Joueurs simulés | Écart de score | Éveil, % des parties | Sommeil seul, % des parties | Paires |
| --- | --- | --- | --- | --- |
| Expert, ignore les fins anticipées | +0,01 (de −0,01 à +0,03) | 0,0 → 0,0 | 20,8 → 20,8 | 96 |
| Expert, réglage courant | +0,01 (de −0,06 à +0,08) | 7,2 → 9,9 | 38,1 → 37,4 | 1536 |
| Expert, cherche la fin anticipée | +0,13 (de +0,04 à +0,23) | 6,1 → 10,2 | 44,4 → 44,3 | 1536 |
| Attentif, ignore les fins anticipées | +0,30 (de +0,26 à +0,33) | 0,0 → 0,0 | 33,4 → 33,4 | 1536 |
| Attentif, réglage courant | +0,12 (de +0,08 à +0,16) | 0,3 → 0,3 | 26,9 → 27,5 | 1536 |
| Attentif, cherche la fin anticipée | +0,03 (de −0,01 à +0,07) | 8,6 → 8,0 | 31,1 → 31,6 | 1536 |

Pour le bot expert, le Cœur seul donne tout l'effet du bouquet. Pour le bot attentif, il en donne environ la moitié ; le reste vient des deux cartes. Sur les 85 tables sans les deux cartes, les ordres de grandeur sont les mêmes.

### 4.3 Les deux cartes

Nouvelle carte contre ancienne, sous le nouveau Cœur, sur les 64 tables où la carte siège.

Le nouveau Tapir :

| Joueurs simulés | Écart de score | Éveil, % des parties | Sommeil seul, % des parties | Paires |
| --- | --- | --- | --- | --- |
| Expert, ignore les fins anticipées | −0,01 (de −0,08 à +0,07) | 0,0 → 0,0 | 29,6 → 28,7 | 1536 |
| Expert, réglage courant | −0,08 (de −0,18 à +0,01) | 4,8 → 6,0 | 44,3 → 43,3 | 1536 |
| Expert, cherche la fin anticipée | −0,05 (de −0,16 à +0,06) | 5,8 → 8,0 | 51,3 → 49,5 | 1536 |
| Attentif, ignore les fins anticipées | +0,21 (de +0,11 à +0,30) | 0,0 → 0,0 | 37,1 → 37,4 | 1536 |
| Attentif, réglage courant | +0,15 (de +0,04 à +0,26) | 0,1 → 0,9 | 33,0 → 33,0 | 1536 |
| Attentif, cherche la fin anticipée | +0,17 (de +0,07 à +0,27) | 4,0 → 5,9 | 34,4 → 34,6 | 1536 |

La nouvelle Termitière-Cathédrale :

| Joueurs simulés | Écart de score | Éveil, % des parties | Sommeil seul, % des parties | Paires |
| --- | --- | --- | --- | --- |
| Expert, ignore les fins anticipées | −0,02 (de −0,12 à +0,07) | 0,1 → 0,0 | 15,2 → 15,3 | 1536 |
| Expert, réglage courant | −0,02 (de −0,09 à +0,06) | 13,1 → 12,9 | 26,2 → 25,8 | 1536 |
| Expert, cherche la fin anticipée | −0,01 (de −0,06 à +0,05) | 10,5 → 10,5 | 34,8 → 34,8 | 1536 |
| Attentif, ignore les fins anticipées | +0,45 (de +0,33 à +0,58) | 0,0 → 0,0 | 21,4 → 22,7 | 1536 |
| Attentif, réglage courant | +0,24 (de +0,11 à +0,37) | 0,1 → 1,5 | 18,0 → 17,8 | 1536 |
| Attentif, cherche la fin anticipée | −0,05 (de −0,19 à +0,08) | 6,8 → 11,5 | 20,0 → 20,1 | 1536 |

Ce que vaut chaque nouvelle carte : pouvoir allumé contre pouvoir éteint, sous le nouveau Cœur.

Le nouveau Tapir :

| Joueurs simulés | Écart de score | Éveil, % des parties | Sommeil seul, % des parties | Paires | Carte bâtie |
| --- | --- | --- | --- | --- | --- |
| Expert, réglage courant | −0,19 (de −0,32 à −0,06) | 4,2 → 6,0 | 45,1 → 43,3 | 1536 | 53,7 % |
| Attentif, réglage courant | −0,47 (de −0,60 à −0,33) | 0,1 → 0,9 | 35,8 → 33,0 | 1536 | 91,5 % |

La nouvelle Termitière-Cathédrale :

| Joueurs simulés | Écart de score | Éveil, % des parties | Sommeil seul, % des parties | Paires | Carte bâtie |
| --- | --- | --- | --- | --- | --- |
| Expert, réglage courant | −0,38 (de −0,64 à −0,13) | 9,9 → 12,9 | 29,8 → 25,8 | 1536 | 91,5 % |
| Attentif, réglage courant | −0,95 (de −1,17 à −0,72) | 0,6 → 1,5 | 18,6 → 17,8 | 1536 | 100,0 % |

- **Remplacer les cartes change peu le score :** rien pour le bot expert, de 0 à +0,45 arbre pour le bot attentif selon son réglage.
- **Chaque carte ajoute un peu d'Éveil,** de 1 à 5 points. Le seul écart net est celui de la Termitière chez le bot attentif qui cherche la fin : de 6,8 % à 11,5 %. Les autres sont à la limite de ce que 1 536 paires distinguent ; la Termitière ne change rien pour le bot expert.
- **Leur pouvoir reste légèrement négatif,** comme celui des anciennes cartes au jeu actuel (campagne du 24 décembre : Tapir −0,45 pour le bot attentif et −0,28 pour l'expert ; Termitière −1,24 et −0,43). Ces chiffres comparent la carte à un support sans pouvoir, que les bots enracinent tôt.

### 4.4 Les deux témoins

Marge de l'Éveil comptée en pions Veilleurs, contre Gardiens et Nids Enracinés :

| Joueurs simulés | Écart de score | Éveil, % des parties | Sommeil seul, % des parties | Paires |
| --- | --- | --- | --- | --- |
| Expert, ignore les fins anticipées | +0,00 (de 0,00 à +0,00) | 0,1 → 0,1 | 21,0 → 21,0 | 1536 |
| Expert, réglage courant | +0,00 (de −0,02 à +0,03) | 9,8 → 9,6 | 35,0 → 34,9 | 1536 |
| Expert, cherche la fin anticipée | +0,02 (de −0,01 à +0,04) | 10,3 → 10,9 | 42,5 → 42,3 | 1536 |
| Attentif, ignore les fins anticipées | +0,00 (de +0,00 à +0,00) | 0,0 → 0,0 | 25,0 → 25,0 | 96 |
| Attentif, réglage courant | +0,00 (de +0,00 à +0,00) | 0,0 → 0,0 | 21,9 → 21,9 | 96 |
| Attentif, cherche la fin anticipée | +0,00 (de +0,00 à +0,00) | 8,3 → 8,3 | 22,9 → 22,9 | 96 |

Les deux façons de compter donnent presque le même jeu. Aucune partie ne change pour le bot attentif (96 paires par réglage : la mesure s'arrête quand tout est identique). Pour le bot expert, de 0,3 % à 5,3 % des parties changent, sans écart de score. Un premier tir, arrêté à 96 paires, disait la même chose (`clairiere2-temoin-marge-veilleurs`).

Ouverture à partir de trois cases sombres, contre ouverture dès le Tour 1 :

| Joueurs simulés | Écart de score | Éveil, % des parties | Sommeil seul, % des parties | Paires |
| --- | --- | --- | --- | --- |
| Expert, ignore les fins anticipées | −0,36 (de −0,45 à −0,26) | 0,1 → 0,1 | 21,0 → 17,1 | 1536 |
| Expert, réglage courant | −0,91 (de −1,07 à −0,74) | 9,8 → 11,1 | 35,0 → 26,0 | 1536 |
| Expert, cherche la fin anticipée | −1,43 (de −1,63 à −1,24) | 10,3 → 12,3 | 42,5 → 29,8 | 1536 |
| Attentif, ignore les fins anticipées | −0,41 (de −0,51 à −0,31) | 0,0 → 0,0 | 30,1 → 25,9 | 1536 |
| Attentif, réglage courant | −0,33 (de −0,42 à −0,24) | 0,1 → 0,1 | 25,3 → 21,2 | 1536 |
| Attentif, cherche la fin anticipée | −0,49 (de −0,60 à −0,38) | 7,1 → 7,7 | 26,4 → 21,7 | 1536 |

Le verrou coûte de 0,3 à 1,4 arbre. La perte vient du Sommeil du Patron, que ce témoin ferme aussi aux Tours 1 à 3 ; l'Éveil, lui, ne recule pas. Ce témoin ne dit donc pas ce que vaudrait un verrou posé sur la seule Clairière.

### 4.5 Sans la convention d'appariement

Le bouquet contre le jeu actuel :

| Joueurs simulés | Écart de score | Éveil, % des parties | Sommeil seul, % des parties | Paires |
| --- | --- | --- | --- | --- |
| Expert, sans appariement | +0,03 (de −0,01 à +0,08) | 2,1 → 1,0 | 21,9 → 21,9 | 96 |
| Attentif, sans appariement | +0,20 (de +0,10 à +0,30) | 0,1 → 0,6 | 24,5 → 24,7 | 1536 |

Le Cœur seul, toutes tables :

| Joueurs simulés | Écart de score | Éveil, % des parties | Sommeil seul, % des parties | Paires |
| --- | --- | --- | --- | --- |
| Expert, sans appariement | +0,04 (de 0,00 à +0,07) | 1,6 → 1,0 | 22,9 → 22,9 | 192 |
| Attentif, sans appariement | +0,07 (de +0,03 à +0,11) | 0,0 → 0,0 | 23,7 → 23,7 | 768 |

Le Cœur seul, 85 tables sans les deux cartes :

| Joueurs simulés | Écart de score | Éveil, % des parties | Sommeil seul, % des parties | Paires |
| --- | --- | --- | --- | --- |
| Expert, sans appariement | −0,01 (de −0,05 à +0,04) | 0,5 → 0,5 | 26,0 → 25,5 | 192 |
| Attentif, sans appariement | +0,12 (de +0,08 à +0,16) | 0,4 → 0,5 | 27,9 → 28,8 | 1536 |

Le nouveau Tapir contre l'ancien :

| Joueurs simulés | Écart de score | Éveil, % des parties | Sommeil seul, % des parties | Paires |
| --- | --- | --- | --- | --- |
| Expert, sans appariement | 0,00 (de −0,05 à +0,04) | 1,0 → 1,0 | 34,6 → 34,4 | 384 |
| Attentif, sans appariement | +0,16 (de +0,05 à +0,26) | 0,0 → 0,6 | 34,1 → 33,4 | 1536 |

La nouvelle Termitière contre l'ancienne :

| Joueurs simulés | Écart de score | Éveil, % des parties | Sommeil seul, % des parties | Paires |
| --- | --- | --- | --- | --- |
| Expert, sans appariement | +0,03 (de −0,02 à +0,08) | 0,3 → 0,1 | 16,0 → 16,1 | 768 |
| Attentif, sans appariement | +0,10 (de −0,04 à +0,23) | 0,1 → 1,2 | 18,6 → 18,1 | 1536 |

Les conclusions sont les mêmes sans la convention. Un fait à part : sans elle, les parties du bot expert ne finissent presque plus par l'Éveil, sous les deux règles (environ 1 % des parties, contre 8 % avec).

## 5. Ce que la mesure ne dit pas

- **Une table qui organise son jeu autour de la Clairière.** Aucun bot ne le fait. Rien n'a été ajouté pour les y pousser : au jeu actuel, chasser une fin anticipée coûte cher (bot « sprinteur » : −7,95 points de forêt). Si de vrais joueurs s'en servent autrement, l'effet peut être plus grand, dans un sens ou dans l'autre.
- **L'envie de jouer la Veillée, la tension, la clarté du texte.** Cela se teste avec des joueurs.
- **Les deux familles ont été adaptées par la même IA.** Le bot expert suit la mécanique grâce au vrai moteur, mais il juge les positions avec le même barème que le bot attentif : les deux peuvent se tromper ensemble. Une contre-expertise par une autre IA reste due.
- **Le pouvoir d'une carte « contre un support sans pouvoir »** dépend de ce que les bots font du support. Un chiffre négatif ne dit pas que la carte est mauvaise pour des joueurs.

## 6. Un défaut trouvé en chemin, corrigé

La première adaptation des bots jugeait mal une fin anticipée sous la règle à l'essai. Le bot attentif n'évitait plus le Sommeil du Patron : 29,0 % des parties finies par cette voie au lieu de 23,6 %. L'écart venait du bot et passait pour un effet de la règle. Il a été repéré parce que le bot qui ignore les fins anticipées ne montrait aucun écart.

Corrigé dans le commit `5bdee81`, avec un test qui verrouille le même barème sous les deux règles. Les 14 tirs lancés avant la correction (`clairiere-…`, sans le « 2 ») sont à écarter ; le registre les classe « à rejouer : bots modifiés ». Le détail est dans [`JOURNAL_DES_BOTS.md`](JOURNAL_DES_BOTS.md), essai 9.

## 7. Rejouer ces mesures

```bash
uv run python scripts/labo.py consulter Clairière          # ce qui est au registre, l'état avant le chiffre
uv run python scripts/labo.py comparer --variante clairiere=true tapir_clairiere=true termitiere_clairiere=true --robuste
uv run python scripts/labo.py comparer --variante clairiere=true --sans-tuiles 07,16 --bots B3_ATTENTIF
uv run python scripts/labo.py comparer --reference clairiere=true --variante clairiere=true tapir_clairiere=true --avec-tuiles 07
```

Les options se donnent derrière un seul `--variante`. `--avec-tuiles` et `--sans-tuiles` ne gardent que les tables où ces cartes siègent, ou ne siègent pas. Les tirs portent les noms `clairiere2-…` (`scripts/tir.py lire NOM`).

## 8. Suite

1. **Une autre IA** relit l'adaptation des bots (contre-expertise).
2. **L'auteur** adopte la règle ou non. Les quatre lectures de la section 2 sont confirmées.
3. **Si la règle est adoptée :** elle devient active par défaut, les parties témoins sont régénérées, le catalogue est rejoué et le rapport « ce qui a bougé » est lu (`labo.py bouge`). La marche est dans [`GUIDE_METHODOLOGIQUE.md`](GUIDE_METHODOLOGIQUE.md), section 7.
4. **Si elle ne l'est pas :** les options sont retirées, les mesures restent au registre.
