# Dossier pour la fusion — branche `labo-mesure`

24 décembre 2026. Ce dossier accompagne le pré-tir complet de la branche `labo-mesure`. Il est écrit pour l'agent qui fusionnera les deux branches dans `main`, et pour l'auteur.

Il a trois parties : ce que le simulateur révèle du jeu, les forces et les limites du simulateur, ce qu'il est recommandé de garder. Il ne propose aucun changement de règle : l'auteur a reporté ces questions après la fusion. Il a été écrit sans lire les résultats ni le rapport de l'autre branche (`feat/simulation-research`), à la demande de l'auteur : ses recommandations valent donc dans l'absolu, pas par comparaison.

## Le tir

| | |
| --- | --- |
| Code mesuré | commit `b1aa3e0`, empreinte du code de mesure `955f0fe18234cbe1`, moteur et bots `54891a0a4d347e99` |
| Machine | GitHub Actions, PyPy 3.11.17, quatre tirs de 4 cœurs lancés en même temps |
| Durée | 3 h 52 de jeu au total, 1 h 25 d'attente |
| Volume | environ 400 000 parties, dont 66 274 pour la campagne d'origine |
| Étapes | douze sur douze, aucune en échec |
| Rapport | `data/digests/pre_tir/pre_tir_labo-mesure_full.md` (à lire) et `.json` (complet) |
| Campagne d'origine | `data/digests/pre_tir/campagne_labo-mesure_full.json` |

Les douze étapes : campagne d'origine, banc commun, état des lieux des 30 tuiles, convention d'appariement, vingt réglages un par un, part de la chance, synergies des 435 paires, apport de chaque Peuple, enjeu des décisions, usage des pions, cause des défaites, épreuve de la première pose. Deux familles de joueurs simulés jouent presque partout : le bot attentif `B3`, qui applique des règles de jugement, et le bot expert `B4`, qui cherche en simulant la suite. Ils sont bâtis différemment : quand ils disent la même chose, le constat est plus solide.

Les écarts sont en arbres au score officiel, avec leur intervalle à 95 % entre parenthèses. « Non établi » veut dire que l'intervalle contient zéro.

## 1. Ce que le simulateur révèle du jeu

### Ce qui est solide

Les deux bots s'accordent, ou la mesure ne dépend pas du bot.

**Le niveau de jeu.** Les débutants sauvent 38 % de la forêt, les joueurs familiaux 41 %, les deux bons bots 65 à 66 %. Le saut est entre familial et attentif : +24,8 points (de 23,9 à 25,8), visible en 3 parties. Entre débutant et familial, il faut 140 parties pour voir l'écart. Le bot attentif et le bot expert ne se départagent pas : −0,4 point (de −1,3 à +0,3).

**La chance.** À table fixée, le tirage déplace le score d'une partie de ±11,5 points de forêt pour le bot attentif (5 à 6 arbres) et de ±9,0 pour le bot expert. Les dés seuls y comptent pour 5 à 8 % ; le reste vient de la pioche et de sa rencontre avec les dés. Sur l'échelle des quatre niveaux, la chance fait 30 % de la variance du score.

**La difficulté et la taille de table.** Le niveau difficile coûte 4,4 arbres au bot attentif (de 4,2 à 4,7) et 4,9 au bot expert. La taille de table ne change presque rien : de 64 à 67 % de forêt de 3 à 6 joueurs.

**Où part le bois.** Sur 100 arbres au départ, le bot attentif en garde 59 debout et en regagne 8 au Décompte ; 15 partent par des Percées ordinaires et 16 par des Coupes rases. La Coupe rase est d'abord celle du cœur : 13 arbres sur 100 (15 pour le bot expert). Un cœur sur trois tombe : 36 % des rayons pour le bot attentif, 41 % pour le bot expert. Hors du cœur, quatre Percées sur cinq frappent une parcelle sans défense. Plus d'une machine sur deux perce encore contre une bonne équipe.

**Où se joue la partie.** La 2e pose porte l'essentiel : jouée au hasard, elle coûte 14,3 arbres au bot attentif et 11,0 au bot expert. La 1re pose : 2,6 et 2,8. L'Accalmie : 1,7 et 1,8. L'ordre de résolution : zéro, il n'y a jamais de vraie décision à prendre. Le début de partie pèse plus que la fin : 5,5 arbres pour le Tour 1 contre 1,2 pour le Tour 7 (5,9 contre 0,5 pour le bot expert), parmi les parties qui y arrivent.

**Ce que vaut chaque usage des pions.** La table privée d'un usage, le bot jouant de son mieux avec le reste :

| Usage retiré | B3 attentif | B4 expert |
| --- | --- | --- |
| Toute construction | 11,6 (de 10,9 à 12,2) | 9,5 (de 8,5 à 10,5) |
| Les Rêves (aucun construit) | 4,9 (de 4,4 à 5,4) | 6,2 (de 5,3 à 7,1) |
| La 1re pose sur une tuile | 4,0 (de 3,5 à 4,6) | 4,9 (de 4,0 à 5,8) |
| Le Tambour | 4,7 ; 6,3 quand les Humains siègent | 2,5 ; 3,4 quand les Humains siègent |
| L'Infiltration | 1,7 (de 1,1 à 2,4) | 3,0 (de 1,9 à 4,1) |
| Les Nids (aucun construit) | 0,8 (de 0,4 à 1,3) | 0,2, non établi |
| Les Gardiens (aucun construit) | 0,1, non établi | −0,2, non établi |
| On ne construit que des Rêves | 0,5, non établi | −0,1, non établi |

Les Rêves portent la valeur de la construction avec les deux bots. Bâtir des Gardiens n'ajoute rien de mesurable aux Rêves, avec aucun des deux. Seuls à pouvoir être construits, les Gardiens rapportent pourtant 5,8 arbres au bot attentif et 2,4 au bot expert : ils remplacent, ils ne s'ajoutent pas. L'Infiltration se recoupe par deux voies : retirée au bot (1,7 et 3,0), ou interdite par l'option du moteur (1,9 et 2,8).

**Les réglages existants.** Sur vingt réglages, six déplacent le score d'un arbre environ, ou plus, avec les deux bots (les trois variantes de chiffres gravés, qui changent le nombre d'arbres du rayon, sont laissées de côté) :

| Réglage | B3 attentif | B4 expert |
| --- | --- | --- |
| Niveau difficile | −4,4 | −4,9 |
| Au loin : avance de 1 au lieu de 2 | +3,7 (de +3,5 à +4,0) | +4,0 (de +3,4 à +4,6) |
| Sans l'Infiltration | −1,9 | −2,8 |
| Aucun anneau posé au départ | −1,5 | −1,1 |
| Machines indifférenciées | +1,1 | +0,9 |
| 2e vague sans passe de confirmation | −1,0 | −2,3 |

Avec une avance de 1 pour Au loin, les cœurs tombés passent de 36 % à 16 % des rayons (bot attentif). Les trois barèmes de Repousse, les Insectes posés au départ et l'ordre de résolution au choix ne changent rien de mesurable.

**Les Peuples.** Une table où siègent les Humains marque plus que les autres : +6,4 points de forêt avec le bot attentif (de 3,7 à 9,2), +8,9 avec le bot expert (de 6,5 à 11,1). Avec les Insectes : −6,5 et −6,4. Avec les Mammifères : −4,1 et −5,3. Avec les Reptiles : +5,6 et +3,2. Dans une équipe, bien jouer les Humains pèse plus du double d'une part équitable (poids 2,4 et 2,1), et bien jouer les Mammifères le tiers (0,3 et 0,5). Chez les débutants ces écarts n'existent pas : ils viennent de ce que les bons joueurs font des tuiles et des accessoires.

**Les tuiles une par une.** Quatre Rêves des Humains ont un pouvoir utile avec les deux bots : l'Activiste (+1,3 et +2,3), la Cheffe (+1,8 et +2,4), la Guerrière (+0,8 et +1,8), la Petite Fille (+0,9 et +0,7). La Termitière a un pouvoir qui coûte, avec les deux bots : −1,2 (de −1,7 à −0,7) et −1,0 (de −1,5 à −0,5). La plupart des autres pouvoirs n'ont pas d'effet net mesurable : 21 tuiles sur 30 pour le bot attentif, 16 pour le bot expert.

### Ce qui reste incertain

La mesure dépend du bot, ou sa précision ne suffit pas.

- **Ce que valent les pouvoirs propres des tuiles, tous ensemble.** 7,0 arbres pour le bot attentif (de 6,7 à 7,2), 1,8 pour le bot expert (de 1,3 à 2,3). Le bot expert tire son score de la mécanique des familles (un Rêve occupé Étouffe, un sanctuaire repousse) bien plus que des pouvoirs écrits sur les tuiles. Les deux lectures sont plausibles ; des parties humaines trancheraient.
- **Les paires de tuiles.** Avec le bot attentif, cinq redondances tiennent sur des tirages neufs : Activiste × Cheffe (−2,2), Harpie × Iguane (−1,2), Iguane × Bivouac (−1,1), Iguane × Termitière (−1,1), Termitière × Bivouac (−0,9). Avec le bot expert, aucune paire n'est établie, mais sa précision est deux fois moindre (±0,8 arbre). Aucune synergie de plus d'un demi-arbre n'a été trouvée ; les petites (Boto × Colibri, Téju × Termitière) changent de verdict d'un jeu de tirages à l'autre.
- **Les Gardiens actifs.** Y poser un pion vaut 2,0 arbres au bot attentif, rien d'établi au bot expert, qui n'y va presque pas (1 à 2 % de ses poses).
- **L'entraide en forêt.** 0,3 arbre, non établi, pour le bot attentif ; 1,5 pour le bot expert, qui y met un tiers de ses secondes poses.
- **La convention d'appariement des bots.** Sans elle, le bot attentif marque autant ; le bot expert perd 2,5 arbres (de 2,2 à 2,8).
- **Les Oiseaux et les Entités.** Leur présence à la table change de signe d'un bot à l'autre.
- **La 1re pose.** Entre la meilleure pose et une pose au hasard, il y a de 0,1 à 0,3 arbre pour un siège seul ; aucun bot ne fait mieux que le hasard sur ce choix. Mais toute la table qui pose au hasard perd 2,6 arbres : l'enjeu est d'aller à plusieurs sur une tuile, pas le choix de la parcelle.
- **La Veillée des Racines.** Les bots ne la jouent pas : aucun pion du bot attentif sur un sanctuaire, 2 % des premières poses du bot expert. Le tir ne dit rien de cette fin anticipée.
- **La sortie des fins anticipées.** Sans elles, le bot attentif perd 0,6 arbre et le bot expert 2,1 : l'effet dépend de la fréquence à laquelle le bot les atteint (20 % et 33 % des parties).

### Ce que ces constats ne disent pas

Ce sont des parties de joueurs simulés. Un usage que les deux bots jouent mal paraît valoir moins qu'il ne vaut : les Gardiens, la Veillée des Racines et l'entraide sont les premiers à vérifier sur table. Les constats disent où regarder, pas quoi changer.

## 2. Forces et limites du simulateur

### Forces

- **Le jeu mesuré est écrit et verrouillé.** `docs/REGLES_RC5_MOTEUR.md` décrit ce que joue le moteur, avec les 17 décisions de l'auteur. 648 parties témoins sont rejouées à chaque test : une règle qui change sans le dire fait échouer la suite. Les 591 parties témoins du moteur sont identiques sur les deux branches.
- **Chaque chiffre a sa marge d'erreur et un verdict.** Les comparaisons se font sur les mêmes tables et les mêmes tirages. Le labo dit « établi », « négligeable » ou « indéterminé », jamais un écart nu. Les listes longues passent un contrôle des fausses découvertes.
- **Deux familles de bots, bâties différemment.** Elles servent de contre-épreuve l'une à l'autre. Le bot attentif bâtit 29 tuiles sur 30 ; avant ce chantier, presque toutes les parties étaient jouées par des bots qui ne bâtissaient presque rien.
- **Douze mesures qui répondent à des questions de conception distinctes** : combien pèse la chance, quelle décision compte, que vaut un usage, où part le bois, que vaut un pouvoir, seul ou à deux, que pèse un Peuple. Onze sont des outils nouveaux ; la douzième est la campagne d'origine, gardée telle quelle.
- **Des mesures sans toucher au moteur.** La carte des pertes observe le moteur par son crochet d'invariants ; l'usage des pions et l'enjeu des décisions passent par un joueur enveloppe. Les totaux de la carte des pertes retrouvent les compteurs du moteur.
- **Un outil qu'une IA peut manier en conversation.** Une commande, un constat de quelques lignes, 180 secondes au plus en local ; au-delà, un tir à la demande gratuit sur GitHub, sans machine à préparer. Ce pré-tir complet a été lancé et réuni de cette façon.
- **Relu et éprouvé.** Chaque lot a été relu par un second agent qui ne l'avait pas écrit ; les défauts trouvés et leur suite sont dans `docs/PLAN_LABO_MESURE.md`. Des bogues silencieux injectés dans une copie vérifient que les tests voient quelque chose : 37 sur 37 détectés.
- **La répétition a servi.** Elle a trouvé un défaut de la campagne d'origine, présent dans `main` : la sonde de flexibilité s'arrêtait dès que les bots bâtissaient certaines tuiles. Corrigé, testé.

### Limites

- **Les deux bons bots plafonnent au même niveau**, et rien ne dit où est le plafond du jeu. `B5`, plus coûteux, ne fait pas mieux que `B4` (34,6 arbres contre 35,7). La borne « paravents ouverts » n'est pas une vraie borne : elle joue avec le budget de calcul de `B4`.
- **Les bots ne jouent pas tout le jeu.** Ni l'un ni l'autre ne joue la Veillée des Racines ; le bot expert néglige les Gardiens actifs et bâtit rarement quatre tuiles ; le bot attentif ne pose pas mieux que le hasard à la 1re vague.
- **Le bot expert est lent** : 2 parties par seconde et par cœur, contre 14 pour le bot attentif. Ses mesures ont des marges deux à trois fois plus larges, et le dépistage des paires n'en établit aucune.
- **Une privation n'est pas une variante de règle.** Les autres joueurs simulés ne savent pas que le coup est retiré. La valeur d'un usage est celle que le bot en tire.
- **L'épreuve de la première pose ne retient qu'un siège sur trois**, ceux dont la vue se reconstitue ; elle encadre le regret entre un plancher et un plafond sans le fixer.
- **La défense présente au moment d'une Percée ne dit pas si elle était évitable.** Il manque un classement des pertes en inévitables, évitables par la table, évitables par le joueur.
- **Rien n'est calé sur des parties humaines.** Aucun relevé de table n'entre dans les mesures.
- **Les intervalles de l'écart entre compositions supposent des écarts à peu près normaux**, et le nombre de parties « pour voir un écart » vaut à table fixée.
- **Le score officiel sert partout.** Une fin anticipée fige le score : un usage qui en déclenche davantage est crédité de ce gel.

## 3. Ce qu'il est recommandé de garder à la fusion

Par ordre d'importance. Chaque ligne dit ce que la pièce apporte et où elle se trouve.

1. **La fiche de règles et les parties témoins** (`docs/REGLES_RC5_MOTEUR.md`, `tests/temoins_rc5.json`, `scripts/temoins.py`). C'est ce qui garantit que les deux branches, puis `main`, mesurent le même jeu. Sans elle, deux résultats ne se comparent pas.
2. **La correction de la sonde de flexibilité** (`campaigns/metrics_s4.py`, classe `_RigidPreRevealAgent`, et ses deux tests). Sans elle, la campagne d'origine s'arrête à la taille `agile` dès que les bots bâtissent.
3. **Le labo et sa méthode** (`scripts/labo.py`, `campaigns/labo.py`, `docs/METHODE_LABO.md`, la skill `.claude/skills/labo-amazonia`). C'est la réponse à la seconde demande de l'auteur : un simulateur qu'une IA manie pendant une conversation de conception, à coût borné.
4. **Le tir à la demande** (`scripts/tir.py`, `.github/workflows/tir.yml`). Il donne à toute IA de quoi jouer plusieurs heures de calcul sans machine à préparer.
5. **Les mesures qui ont produit les constats les plus nets** : `usages`, `causes` avec la carte des pertes, `enjeux`, `chance` avec la présence des Peuples (`campaigns/usages.py`, `causes.py`, `enjeux.py`, `chance.py`). Elles ne touchent pas au moteur et se greffent sur n'importe quels bots.
6. **Le bot attentif recalé** (`bots/agents.py`). Presque toutes les parties d'une campagne sont jouées par lui ou par un bot bâti sur lui ; il gagne 10 arbres et bâtit 29 tuiles sur 30. S'il n'est pas repris, les mesures par tuile de la campagne restent celles d'un bot qui bâtit peu.
7. **Le programme du pré-tir** (`campaigns/programme.py`, `scripts/pre_tir.py`). Douze étapes, un rapport, reprise par étape, tirs partiels réunis. Il sert de modèle à la grande campagne d'après la fusion.
8. **Le banc commun** (`scripts/banc.py`, `campaigns/banc_commun.py`, `docs/BANC_COMMUN.md`). Les deux branches l'ont joué en version 4 ; la comparaison est laissée à celui qui fusionne.
9. **Les garde-fous de mesure** : contrôle des fausses découvertes, intervalles corrigés pour les petits plans, somme identique sous CPython et PyPy (`campaigns/stats.py`, `chance.py`, `causes.py`).

À reprendre avec réserve, ou à laisser :

- **`synergies` et `apport`** sont justes mais chers, et leurs constats dépendent beaucoup du bot. À garder comme outils, pas comme étapes obligées d'une campagne.
- **L'épreuve de la première pose** est lourde pour ce qu'elle établit (la 1re pose d'un siège seul pèse peu). À garder pour éprouver un bot, pas pour mesurer le jeu.
- **Le bot expert retouché** ne fait pas mieux que le bot attentif. S'il existe mieux sur l'autre branche, rien ici ne justifie de préférer celui-ci.

Les points de couture connus entre les deux branches (fichiers modifiés des deux côtés) sont listés dans `docs/COMPARAISON_OUTILS_MESURE.md`. Les questions de jeu que l'auteur a notées pour l'après-fusion sont dans `docs/PLAN_LABO_MESURE.md`, section « À reprendre après la fusion ».
