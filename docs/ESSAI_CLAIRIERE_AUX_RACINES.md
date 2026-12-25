# Essai de règle : « La Clairière aux Racines »

**Règle adoptée par l'auteur le 24 décembre 2026,** au vu de ce dossier. Depuis, elle est le jeu par défaut sur la branche `regle-clairiere`. Les mesures ci-dessous ont été jouées avant l'adoption, sur le code du commit `02f136d`, quand la règle était une option éteinte : « jeu actuel » y désigne le jeu v1.0-rc5.

## En bref

- **La règle est codée** en cinq options. Tant qu'elles sont éteintes, les 649 parties témoins du jeu actuel sont identiques.
- **Les deux familles de bots la jouent** sans connaître aucune carte par son nom. Sur le jeu actuel, ils jouent comme avant : les 41 mesures d'essai du catalogue, rejouées avant et après, sont toutes identiques.
- **Une autre IA a relu le tout** (section 6). Verdict : « à corriger ». Ses constats sont reproduits et corrigés, et toutes les mesures sont rejouées.
- **Mesure :** 16 tirs sur GitHub, 173 184 parties, sur deux séries de tirages.
- **Score :** le bouquet complet déplace le score de −0,03 à +0,52 arbre selon les joueurs simulés, pour un score d'environ 33 arbres. Aucun écart n'atteint 1 arbre. Bot expert : de 0 à +0,1 arbre. Bot attentif : +0,3 à +0,5 arbre quand il ne cherche pas la fin anticipée.
- **Éveil de la Forêt :** il arrive plus souvent chez les joueurs qui le jouent déjà. Bot expert : de 7,9 % à 10,7 % des parties (de 7,2 % à 8,7 % sur d'autres tirages).
- **Le Cœur fait l'essentiel de l'effet sur l'Éveil.** Les deux cartes ajoutent peu, et leur pouvoir vaut à peu près celui des anciennes.
- **Verrou avant le Tour 4 (témoin) :** il coûte de 0,3 à 1,4 arbre, parce qu'il ferme aussi le Sommeil du Patron aux Tours 1 à 3.
- **Limite principale :** aucun joueur simulé ne bâtit son plan sur la Clairière, et les deux familles jugent les positions avec le même barème. La mesure dit ce que la règle fait à des tables qui jouent comme aujourd'hui.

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

## 2. Cinq lectures du texte, confirmées par l'auteur

L'auteur les a confirmées le 24 décembre 2026.

1. **Le Bilan a lieu avant l'Accalmie.** Aujourd'hui : Assaut, Accalmie, Bilan. Avec la règle : Assaut, Bilan, Accalmie. C'est l'effet voulu : la marge de l'Éveil repose sur les Gardiens et Nids Enracinés, et le Bilan passe avant l'Accalmie pour préserver le pari pris sous paravent. Une tuile enracinée pendant l'Accalmie ne compte qu'au Bilan du tour suivant. Pour le Sommeil du Patron, rien ne change. Regard local sur le jeu actuel : l'Accalmie n'a changé l'issue d'aucune fin anticipée, sur 2 304 parties du bot attentif et 192 du bot expert.
2. **Au Tour 7, il n'y a plus d'Accalmie.** Sitôt l'Assaut achevé, le chantier s'arrête : Dernier Enracinement automatique, sans limite, puis Décompte final. Aujourd'hui, l'Accalmie se joue au Tour 7 (décision 10 de l'auteur, 23 décembre) : l'auteur revient sur cette décision pour la règle à l'essai. Toutes les fins de partie se déroulent ainsi de la même façon, et un arrêt sans enjeu disparaît sur BGA. Les constructions de fin de tour n'existent déjà pas au Tour 7.
3. **Le témoin « trois cases sombres » ferme tout le Bilan avant le Tour 4,** Sommeil du Patron compris : c'était sa raison d'être. Aujourd'hui, le Sommeil finit des parties dès le Tour 2 (regard local, 768 parties du bot attentif : 51 des 181 parties finies par le Sommeil s'arrêtent aux Tours 2 et 3, aucune au Tour 1).
4. **Le Dernier Enracinement n'est pas gratuit, et il se joue sans décision.** Conditions d'un Enracinement normal : seuls les Gardiens et les Nids encore Actifs, avec un Défenseur du Gouverneur sur la tuile ou sur une parcelle boisée d'un des deux rayons de sa frontière. Un Veilleur de la Clairière ne compte pas ; un même pion ne sert qu'une fois ; les pions qui ne peuvent servir qu'une tuile passent d'abord. Une tuile par Gouverneur lors d'un arrêt anticipé, sans plafond au Tour 7, tant qu'il reste des Souches non couvertes. Le moteur choisit la tuile qui porte le plus de symboles de Repousse ; à égalité, le plus petit numéro.
5. **Le Bilan fait foi pour ranger les Mini-Tuiles.** Une Mini-Tuile qui portait un Veilleur est rangée si la Veillée était formée au Bilan de ce tour. Ce qui change ensuite n'y touche plus : un Tapir enraciné pendant l'Accalmie, par exemple, ne fait plus compter les Mammifères au Ménage. Cas trouvé par la contre-expertise ; le moteur rejugeait la Veillée au Ménage.

## 3. Comment c'est mesuré

- **Des paires de parties.** Même table, mêmes tirages, mêmes graines de bot ; une partie sous chaque règle. L'écart est « règle à l'essai moins référence », en arbres, au score officiel. Les parenthèses donnent l'intervalle à 95 %.
- **Deux familles de joueurs simulés,** le bot attentif et le bot expert, chacun sous trois réglages : il ignore les fins anticipées, il les compte avec un bonus (réglage courant), ou il les cherche.
- **Avec et sans la convention d'appariement** des constructions.
- **Deux séries de tirages** pour le bouquet et pour le Cœur : la série habituelle, et une réplique sur d'autres tirages (`--graine 2`).
- **Ligne de base.** Les bots adaptés jouent le jeu actuel exactement comme avant (parties témoins et catalogue identiques). Les écarts ci-dessous viennent donc de la règle.
- **Colonnes « Éveil » et « Sommeil seul » :** part des parties finies par cette voie, dans la référence puis sous la règle à l'essai. « Éveil » compte aussi les parties où les deux fins arrivent ensemble.

**Les bots jouent-ils le geste ?** Regard local, jeu actuel puis bouquet :

| Joueurs simulés | Parties où un Veilleur est posé | Parties où la Veillée est formée | Parties |
| --- | --- | --- | --- |
| Attentif, réglage courant | 0,5 % → 1,6 % | 0,5 % → 1,6 % | 384 |
| Attentif, cherche la fin anticipée | 19,8 % → 28,6 % | 17,4 % → 18,2 % | 384 |
| Expert, réglage courant | 21,9 % → 24,0 % | 14,6 % → 20,8 % | 96 |

Le bot attentif, dans son réglage courant, ne veille presque jamais : ses lignes ne disent rien de l'Éveil. Elles disent ce que le reste de la règle fait au score.

## 4. Résultats

### 4.1 Le bouquet complet contre le jeu actuel (197 tables)

| Joueurs simulés | Écart de score | Éveil, % des parties | Sommeil seul, % des parties | Paires |
| --- | --- | --- | --- | --- |
| Expert, ignore les fins anticipées | +0,06 (de −0,01 à +0,14) | 0,0 → 0,1 | 21,0 → 21,2 | 1536 |
| Expert, réglage courant | +0,06 (de −0,03 à +0,14) | 7,9 → 10,7 | 36,1 → 35,4 | 1536 |
| Expert, cherche la fin anticipée | +0,11 (de −0,01 à +0,23) | 6,5 → 11,2 | 43,1 → 41,7 | 1536 |
| Attentif, ignore les fins anticipées | +0,46 (de +0,36 à +0,55) | 0,0 → 0,0 | 30,1 → 30,1 | 1536 |
| Attentif, réglage courant | +0,29 (de +0,19 à +0,39) | 0,2 → 0,7 | 24,7 → 25,8 | 1536 |
| Attentif, cherche la fin anticipée | +0,07 (de −0,03 à +0,18) | 7,4 → 8,9 | 26,1 → 26,4 | 1536 |

Réplique sur d'autres tirages :

| Joueurs simulés | Écart de score | Éveil, % des parties | Sommeil seul, % des parties | Paires |
| --- | --- | --- | --- | --- |
| Expert, ignore les fins anticipées | +0,00 (de −0,07 à +0,08) | 0,1 → 0,0 | 21,8 → 21,3 | 1536 |
| Expert, réglage courant | +0,07 (de −0,02 à +0,15) | 7,2 → 8,7 | 35,9 → 35,5 | 1536 |
| Expert, cherche la fin anticipée | −0,03 (de −0,13 à +0,07) | 6,8 → 10,4 | 43,0 → 41,9 | 1536 |
| Attentif, ignore les fins anticipées | +0,52 (de +0,43 à +0,61) | 0,0 → 0,0 | 30,7 → 31,0 | 1536 |
| Attentif, réglage courant | +0,32 (de +0,22 à +0,43) | 0,5 → 1,6 | 24,3 → 24,7 | 1536 |
| Attentif, cherche la fin anticipée | −0,02 (de −0,13 à +0,09) | 8,6 → 9,6 | 27,4 → 27,5 | 1536 |

- **Le score bouge peu.** Bot expert : de 0 à +0,1 arbre sur les deux séries, sans que l'écart soit établi. Bot attentif : +0,3 à +0,5 arbre quand il ignore les fins ou les compte au réglage courant, rien quand il les cherche.
- **L'Éveil arrive plus souvent chez le bot expert,** sur les deux séries : de 7,9 % à 10,7 % et de 7,2 % à 8,7 % au réglage courant ; de 6,5 % à 11,2 % et de 6,8 % à 10,4 % quand il cherche la fin. Chez le bot attentif qui cherche la fin, la hausse est faible (de 7,4 % à 8,9 %, puis de 8,6 % à 9,6 %) : à la limite de ce que 1 536 paires distinguent.
- **Le Sommeil seul ne bouge presque pas :** moins de 1,5 point partout.
- **Le gain du bot attentif ne vient pas de l'Éveil,** qu'il ne joue presque pas. Il vient surtout du Dernier Enracinement. Regard local sur 768 paires du Cœur seul : 216 s'arrêtent tôt, au même tour sous les deux règles, avec en moyenne 0,5 symbole de Repousse et 0,7 arbre de plus à l'arrêt.
- **Au score du Tour 7,** celui qu'on aurait si toutes les parties allaient au bout, le bot expert ne montre aucun écart : −0,03 (de −0,09 à +0,04). Une version antérieure de ce dossier lui faisait perdre 0,3 arbre ; c'était un défaut du bot, trouvé par la contre-expertise (section 6).

### 4.2 Le nouveau Cœur seul

Toutes tables, les anciennes cartes gardant leur pouvoir là où elles siègent :

| Joueurs simulés | Écart de score | Éveil, % des parties | Sommeil seul, % des parties | Paires |
| --- | --- | --- | --- | --- |
| Expert, ignore les fins anticipées | +0,07 (de +0,03 à +0,11) | 0,0 → 0,0 | 19,0 → 19,0 | 384 |
| Expert, réglage courant | +0,07 (de +0,01 à +0,12) | 7,9 → 10,0 | 36,1 → 35,9 | 1536 |
| Expert, cherche la fin anticipée | +0,12 (de +0,04 à +0,21) | 6,5 → 10,3 | 43,1 → 42,5 | 1536 |
| Attentif, ignore les fins anticipées | +0,25 (de +0,20 à +0,30) | 0,0 → 0,0 | 28,1 → 28,1 | 768 |
| Attentif, réglage courant | +0,10 (de +0,05 à +0,14) | 0,0 → 0,0 | 23,6 → 24,1 | 768 |
| Attentif, cherche la fin anticipée | +0,00 (de −0,04 à +0,05) | 7,4 → 7,1 | 26,1 → 26,4 | 1536 |

Réplique sur d'autres tirages :

| Joueurs simulés | Écart de score | Éveil, % des parties | Sommeil seul, % des parties | Paires |
| --- | --- | --- | --- | --- |
| Expert, ignore les fins anticipées | +0,06 (de +0,02 à +0,10) | 0,0 → 0,0 | 23,2 → 23,2 | 384 |
| Expert, réglage courant | +0,09 (de +0,03 à +0,15) | 7,2 → 9,1 | 35,9 → 36,1 | 1536 |
| Expert, cherche la fin anticipée | +0,06 (de −0,01 à +0,14) | 6,8 → 10,3 | 43,0 → 42,3 | 1536 |
| Attentif, ignore les fins anticipées | +0,27 (de +0,22 à +0,32) | 0,0 → 0,0 | 27,6 → 27,6 | 768 |
| Attentif, réglage courant | +0,15 (de +0,10 à +0,20) | 0,5 → 0,7 | 24,3 → 25,3 | 1536 |
| Attentif, cherche la fin anticipée | −0,02 (de −0,07 à +0,03) | 8,6 → 8,0 | 27,4 → 27,7 | 1536 |

Sur les 85 tables où ni le Tapir ni la Termitière ne siègent :

| Joueurs simulés | Écart de score | Éveil, % des parties | Sommeil seul, % des parties | Paires |
| --- | --- | --- | --- | --- |
| Expert, ignore les fins anticipées | +0,01 (de −0,01 à +0,03) | 0,0 → 0,0 | 20,8 → 20,8 | 96 |
| Expert, réglage courant | +0,12 (de +0,06 à +0,17) | 7,2 → 9,8 | 38,1 → 38,2 | 1536 |
| Expert, cherche la fin anticipée | +0,14 (de +0,04 à +0,23) | 6,1 → 10,6 | 44,4 → 44,2 | 1536 |
| Attentif, ignore les fins anticipées | +0,30 (de +0,26 à +0,33) | 0,0 → 0,0 | 33,4 → 33,4 | 1536 |
| Attentif, réglage courant | +0,12 (de +0,08 à +0,16) | 0,3 → 0,3 | 26,9 → 27,7 | 1536 |
| Attentif, cherche la fin anticipée | +0,03 (de −0,02 à +0,07) | 8,6 → 8,0 | 31,1 → 31,6 | 1536 |

Pour le bot expert, le Cœur seul donne un petit gain de score, établi sur les deux séries (environ +0,1 arbre), et tout l'effet sur l'Éveil (de 7,9 % à 10,0 % au réglage courant). Pour le bot attentif, il donne entre un tiers et la moitié du gain de score ; le reste vient des deux cartes. Sur les 85 tables sans les deux cartes, les ordres de grandeur sont les mêmes.

### 4.3 Les deux cartes

Nouvelle carte contre ancienne, sous le nouveau Cœur, sur les 64 tables où la carte siège.

Le nouveau Tapir :

| Joueurs simulés | Écart de score | Éveil, % des parties | Sommeil seul, % des parties | Paires |
| --- | --- | --- | --- | --- |
| Expert, ignore les fins anticipées | −0,01 (de −0,08 à +0,06) | 0,0 → 0,0 | 29,6 → 28,7 | 1536 |
| Expert, réglage courant | −0,08 (de −0,18 à +0,02) | 4,7 → 5,6 | 44,7 → 43,7 | 1536 |
| Expert, cherche la fin anticipée | −0,08 (de −0,19 à +0,03) | 5,8 → 7,0 | 51,4 → 49,5 | 1536 |
| Attentif, ignore les fins anticipées | +0,21 (de +0,11 à +0,30) | 0,0 → 0,0 | 37,1 → 37,4 | 1536 |
| Attentif, réglage courant | +0,16 (de +0,05 à +0,27) | 0,1 → 1,0 | 33,1 → 33,3 | 1536 |
| Attentif, cherche la fin anticipée | +0,17 (de +0,07 à +0,27) | 4,0 → 5,8 | 34,4 → 34,6 | 1536 |

La nouvelle Termitière-Cathédrale :

| Joueurs simulés | Écart de score | Éveil, % des parties | Sommeil seul, % des parties | Paires |
| --- | --- | --- | --- | --- |
| Expert, ignore les fins anticipées | −0,02 (de −0,12 à +0,07) | 0,1 → 0,0 | 15,2 → 15,3 | 1536 |
| Expert, réglage courant | −0,01 (de −0,08 à +0,06) | 12,8 → 12,6 | 26,6 → 26,2 | 1536 |
| Expert, cherche la fin anticipée | 0,00 (de −0,06 à +0,05) | 10,7 → 10,8 | 34,8 → 34,8 | 1536 |
| Attentif, ignore les fins anticipées | +0,45 (de +0,33 à +0,58) | 0,0 → 0,0 | 21,4 → 22,7 | 1536 |
| Attentif, réglage courant | +0,26 (de +0,13 à +0,39) | 0,1 → 1,5 | 18,1 → 18,0 | 1536 |
| Attentif, cherche la fin anticipée | −0,06 (de −0,19 à +0,08) | 6,8 → 11,5 | 20,0 → 20,1 | 1536 |

Ce que vaut chaque nouvelle carte : pouvoir allumé contre pouvoir éteint, sous le nouveau Cœur.

Le nouveau Tapir :

| Joueurs simulés | Écart de score | Éveil, % des parties | Sommeil seul, % des parties | Paires | Carte bâtie |
| --- | --- | --- | --- | --- | --- |
| Expert, réglage courant | −0,18 (de −0,31 à −0,05) | 4,2 → 5,6 | 45,4 → 43,7 | 1536 | 53,6 % |
| Attentif, réglage courant | −0,46 (de −0,59 à −0,32) | 0,1 → 1,0 | 36,1 → 33,3 | 1536 | 91,5 % |

La nouvelle Termitière-Cathédrale :

| Joueurs simulés | Écart de score | Éveil, % des parties | Sommeil seul, % des parties | Paires | Carte bâtie |
| --- | --- | --- | --- | --- | --- |
| Expert, réglage courant | −0,45 (de −0,71 à −0,19) | 10,2 → 12,6 | 30,7 → 26,2 | 1536 | 91,9 % |
| Attentif, réglage courant | −0,93 (de −1,16 à −0,70) | 0,6 → 1,5 | 18,9 → 18,0 | 1536 | 100,0 % |

- **Remplacer les cartes change peu le score :** rien d'établi pour le bot expert, de 0 à +0,45 arbre pour le bot attentif selon son réglage.
- **Chaque carte ajoute un peu d'Éveil,** de 1 à 5 points. Le seul écart net est celui de la Termitière chez le bot attentif qui cherche la fin : de 6,8 % à 11,5 %. Les autres sont à la limite de ce que 1 536 paires distinguent ; la Termitière ne change rien pour le bot expert.
- **Leur pouvoir reste légèrement négatif,** comme celui des anciennes cartes au jeu actuel (campagne du 24 décembre : Tapir −0,45 pour le bot attentif et −0,28 pour l'expert ; Termitière −1,24 et −0,43). Ces chiffres comparent la carte à un support sans pouvoir, que les bots enracinent tôt.

### 4.4 Les deux témoins

Marge de l'Éveil comptée en pions Veilleurs, contre Gardiens et Nids Enracinés :

| Joueurs simulés | Écart de score | Éveil, % des parties | Sommeil seul, % des parties | Paires |
| --- | --- | --- | --- | --- |
| Expert, ignore les fins anticipées | +0,00 (de 0,00 à +0,00) | 0,1 → 0,1 | 21,0 → 21,0 | 1536 |
| Expert, réglage courant | 0,00 (de −0,03 à +0,02) | 10,0 → 9,8 | 35,9 → 35,9 | 1536 |
| Expert, cherche la fin anticipée | +0,02 (de 0,00 à +0,05) | 10,3 → 11,1 | 42,5 → 42,2 | 1536 |
| Attentif, ignore les fins anticipées | +0,00 (de +0,00 à +0,00) | 0,0 → 0,0 | 25,0 → 25,0 | 96 |
| Attentif, réglage courant | +0,00 (de +0,00 à +0,00) | 0,0 → 0,0 | 21,9 → 21,9 | 96 |
| Attentif, cherche la fin anticipée | +0,00 (de +0,00 à +0,00) | 8,3 → 8,3 | 22,9 → 22,9 | 96 |

Les deux façons de compter donnent presque le même jeu. Aucune partie ne change pour le bot attentif (96 paires par réglage : la mesure s'arrête quand tout est identique). Pour le bot expert, de 0,3 % à 5,1 % des parties changent, sans écart de score.

Ouverture à partir de trois cases sombres, contre ouverture dès le Tour 1 :

| Joueurs simulés | Écart de score | Éveil, % des parties | Sommeil seul, % des parties | Paires |
| --- | --- | --- | --- | --- |
| Expert, ignore les fins anticipées | −0,36 (de −0,45 à −0,26) | 0,1 → 0,1 | 21,0 → 17,1 | 1536 |
| Expert, réglage courant | −0,97 (de −1,14 à −0,80) | 10,0 → 11,3 | 35,9 → 26,6 | 1536 |
| Expert, cherche la fin anticipée | −1,41 (de −1,61 à −1,22) | 10,3 → 12,5 | 42,5 → 29,8 | 1536 |
| Attentif, ignore les fins anticipées | −0,41 (de −0,51 à −0,31) | 0,0 → 0,0 | 30,1 → 25,9 | 1536 |
| Attentif, réglage courant | −0,34 (de −0,44 à −0,25) | 0,1 → 0,1 | 25,9 → 21,7 | 1536 |
| Attentif, cherche la fin anticipée | −0,49 (de −0,59 à −0,38) | 7,1 → 7,7 | 26,4 → 21,7 | 1536 |

Le verrou coûte de 0,34 à 1,41 arbre. La perte vient du Sommeil du Patron, que ce témoin ferme aussi aux Tours 1 à 3 ; l'Éveil, lui, ne recule pas. Ce coût confirme le choix d'une règle de base ouverte dès le Tour 1.

### 4.5 Sans la convention d'appariement

Le bouquet contre le jeu actuel :

| Joueurs simulés | Écart de score | Éveil, % des parties | Sommeil seul, % des parties | Paires |
| --- | --- | --- | --- | --- |
| Expert, sans appariement | +0,03 (de −0,01 à +0,08) | 2,1 → 1,0 | 21,9 → 21,9 | 96 |
| Attentif, sans appariement | +0,23 (de +0,13 à +0,32) | 0,1 → 0,6 | 24,5 → 25,1 | 1536 |

Le Cœur seul, toutes tables :

| Joueurs simulés | Écart de score | Éveil, % des parties | Sommeil seul, % des parties | Paires |
| --- | --- | --- | --- | --- |
| Expert, sans appariement | +0,04 (de 0,00 à +0,07) | 1,6 → 1,0 | 22,9 → 22,9 | 192 |
| Attentif, sans appariement | +0,05 (de +0,01 à +0,08) | 0,0 → 0,0 | 23,4 → 23,4 | 192 |

Le Cœur seul, 85 tables sans les deux cartes :

| Joueurs simulés | Écart de score | Éveil, % des parties | Sommeil seul, % des parties | Paires |
| --- | --- | --- | --- | --- |
| Expert, sans appariement | +0,02 (de −0,01 à +0,05) | 0,0 → 0,0 | 25,0 → 25,0 | 96 |
| Attentif, sans appariement | +0,13 (de +0,08 à +0,17) | 0,4 → 0,5 | 27,9 → 29,0 | 1536 |

Le nouveau Tapir contre l'ancien :

| Joueurs simulés | Écart de score | Éveil, % des parties | Sommeil seul, % des parties | Paires |
| --- | --- | --- | --- | --- |
| Expert, sans appariement | +0,02 (de −0,03 à +0,06) | 1,0 → 1,3 | 34,6 → 34,6 | 384 |
| Attentif, sans appariement | +0,16 (de +0,06 à +0,27) | 0,0 → 0,6 | 34,2 → 33,7 | 1536 |

La nouvelle Termitière contre l'ancienne :

| Joueurs simulés | Écart de score | Éveil, % des parties | Sommeil seul, % des parties | Paires |
| --- | --- | --- | --- | --- |
| Expert, sans appariement | +0,03 (de −0,02 à +0,08) | 0,3 → 0,1 | 16,0 → 16,1 | 768 |
| Attentif, sans appariement | +0,11 (de −0,02 à +0,25) | 0,1 → 1,2 | 18,6 → 18,2 | 1536 |

Les conclusions sont les mêmes sans la convention. Un fait à part : sans elle, les parties du bot expert ne finissent presque plus par l'Éveil, sous les deux règles (environ 1 % des parties, contre 8 % avec).

## 5. Ce que la mesure ne dit pas

- **Une table qui organise son jeu autour de la Clairière.** Aucun bot ne le fait. Rien n'a été ajouté pour les y pousser : au jeu actuel, chasser une fin anticipée coûte cher (bot « sprinteur » : −7,95 points de forêt). Si de vrais joueurs s'en servent autrement, l'effet peut être plus grand, dans un sens ou dans l'autre.
- **L'envie de jouer la Veillée, la tension, la clarté du texte.** Cela se teste avec des joueurs.
- **Les deux familles partagent le même barème.** Le bot expert suit la mécanique grâce au vrai moteur, mais il juge les positions comme le bot attentif : les deux peuvent se tromper ensemble. Ce barème compare mal « s'arrêter maintenant » et « continuer » : dans le cas signalé par la contre-expertise, une position notée 74,86 a donné un score de 51. Le goût des bots pour une fin anticipée, ou leur refus, en dépend, sous les deux règles.
- **Le pouvoir d'une carte « contre un support sans pouvoir »** dépend de ce que les bots font du support. Un chiffre négatif ne dit pas que la carte est mauvaise pour des joueurs.

## 6. Contre-expertise et défauts corrigés

**Premier défaut, trouvé par l'auteur du code (commit `5bdee81`).** La première adaptation jugeait une fin anticipée simulée comme une position ordinaire. Le bot attentif n'évitait plus le Sommeil du Patron : 29,0 % des parties finies par cette voie au lieu de 23,6 %.

**Contre-expertise du 24 décembre, par une autre IA.** Verdict : « à corriger ». Chaque constat a été reproduit avant d'être traité.

| Constat | Ce qui a été fait |
| --- | --- |
| Une fin simulée gardait sa note d'arrêt une fois l'Accalmie passée, alors que le jeu actuel juge alors la position comme une position ordinaire. Sur 1 536 paires du Cœur seul, le bot attentif finissait 389 parties par le Sommeil au lieu de 397. | Corrigé (commit `ad53ba3`). Le cas signalé est reproduit, et les 397 parties retrouvées. |
| Après une fin officielle, la partie prolongée re-récompensait cette fin à chaque tour. Aucun score officiel n'en dépend, mais le score projeté au Tour 7 était faussé. | Corrigé (commit `ad53ba3`). La phrase du dossier sur le Tour 7 est retirée. |
| Le partenaire simulé du bot expert envisageait un second Veilleur pour un même joueur. | Corrigé (commit `ad53ba3`). |
| Avec le nouveau Tapir, la Veillée peut ne plus être la même au Ménage qu'au Bilan ; la fiche disait à tort que cela revenait au même. | Décision de l'auteur : le Bilan fait foi (commit `02f136d`). |
| Sur 20 erreurs glissées dans une copie, les tests en trouvaient 12. | Exercice refait : 52 erreurs glissées une à une, 49 trouvées après ajout de sept tests. Les trois autres ne changent rien au jeu. |
| Sur d'autres tirages, le signe de l'écart chez le bot expert ne se retrouvait pas. | Deux répliques jouées (sections 4.1 et 4.2) : chez l'expert, l'écart reste entre 0 et +0,1 arbre sur les deux séries. |

**Ce que la contre-expertise a confirmé.** Règle éteinte, les 649 parties témoins et les 41 mesures du catalogue sont identiques. Aucun identifiant de carte dans les fichiers des bots. Selon ses propres essais, échanger deux tirages secrets laisse les choix des bots identiques, et elle n'a trouvé aucun nouveau canal de communication entre bots.

**Mesures écartées.** Les tirs `clairiere-…` (avant le premier défaut) et `clairiere2-…` (avant la contre-expertise) sont à écarter ; le registre les classe « à rejouer : bots modifiés ». Seuls les tirs `clairiere3-…` comptent. Le détail est dans [`JOURNAL_DES_BOTS.md`](JOURNAL_DES_BOTS.md), essais 9 et 10.

## 7. Rejouer ces mesures

Depuis l'adoption, la règle est le jeu par défaut : c'est l'ancien jeu qui se demande, en référence.

```bash
uv run python scripts/labo.py consulter Clairière          # ce qui est au registre, l'état avant le chiffre
uv run python scripts/labo.py comparer --reference clairiere=false tapir_clairiere=false termitiere_clairiere=false --robuste   # l'ancien jeu contre le jeu adopté
uv run python scripts/labo.py comparer --variante clairiere=true --sans-tuiles 07,16 --bots B3_ATTENTIF
uv run python scripts/labo.py comparer --reference clairiere=true --variante clairiere=true tapir_clairiere=true --avec-tuiles 07
uv run python scripts/labo.py comparer --variante clairiere=true --robuste --graine 2      # d'autres tirages
```

Les options se donnent derrière un seul `--variante`. `--avec-tuiles` et `--sans-tuiles` ne gardent que les tables où ces cartes siègent, ou ne siègent pas. Les tirs portent les noms `clairiere3-…` (`scripts/tir.py lire NOM`).

## 8. Suite

1. **Adoption (24 décembre) :** l'auteur adopte la règle, sans seconde vérification des corrections.
2. **Fait dans la foulée :** la règle est active par défaut, les parties témoins sont régénérées (594 sur 649 ont changé), le catalogue est rejoué. Rapport « ce qui a bougé » : sur 41 mesures d'essai, aucune ne dépasse sa marge, 38 changent sans la dépasser.
3. **Reste :** rejouer en grand les mesures du registre faites sur l'ancien jeu, puis fusionner la branche.
