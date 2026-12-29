# Amazonia · Dernier Rempart

## Que reste-t-il à sauver ?

**Lecteur d’interprétation post-simulation**  
Spécification indépendante pour Python · Jeu v1.0 candidat

La première ligne d’un rapport donne les Arbres debout après la Repousse. La suivante précise, quand un rejeu le permet, ce qui aurait pu changer ce nombre. Le lecteur garde aussi la trace des choix qui transforment la suite de la partie à score égal.

> **Principe de lecture**  
> Pour chaque inquiétude, conserver la scène qui l’illustre, chercher une scène comparable qui la contredit et signaler ce que les données ne permettent pas de départager. Une scène isolée reste visible. L’auteur décide de sa portée pour la version.

| Partie | Contenu | Pages du PDF |
|---|---|---|
| **1 · Traçabilité des intentions** | Les 58 réponses, leur statut et les limites de preuve. | 2–7 |
| **2 · Capteurs et diagnostics** | Calculs, sondes et cas de recette pour Python. | 8–24 |
| **3 · Familles de joueurs et incertitude** | Appariement, couverture et explications concurrentes. | 25–28 |
| **4 · Rapport éditorial et micro-essais** | Restitution à l’auteur et vérification sur les trois supports. | 29–32 |

#### Mode d’emploi

**Auteur.** Commencer par le modèle de rapport en partie 4. Les identifiants de chaque constat ramènent à la réponse correspondante en partie 1 et au calcul en partie 2.

**Développement.** Entrer par le contrat en 2.1, vérifier les cas d’essai en 2.17 et appliquer les règles de comparaison de la partie 3 avant de produire une synthèse.

**Périmètre.** Les seules valeurs de conception proviennent de l’export du 29 décembre 2026 à 11 h 06. Les règles et le contrat de la mission définissent les observations possibles. Aucun journal de partie n’accompagne la mission. Les exemples chiffrés sont des calculs de structure ou des essais fictifs.

## 1. Traçabilité des intentions

### 1.1 · La promesse et le score

Les renvois L. indiquent la ligne du titre dans `amazonia_intentions_reponses_2026-12-29_1106.md`, empreinte du questionnaire `b523a5b773`. Les textes en retrait sont reproduits intégralement. Ils priment sur les cases cochées. Chaque ligne du tableau décrit une opération du lecteur.

**F** fait enregistré ou calcul exact · **S** signal limité aux parties et aux politiques testées · **H** observation humaine · **Ø** aucune norme à appliquer. Les numéros de section donnent le calcul ou le protocole.

| Intention | Preuve | Renvoi | Traitement dans le lecteur |
| --- | --- | --- | --- |
| **PRO-1** · L. 26 | F · S · H | 2.4, 2.9, 4.2 | Relier score, chemins alternatifs et envie exprimée de rejouer. |
| **PRO-2** · L. 36 | H | 4.2 | Recruter le public visé. Sa disponibilité ne fixe aucune durée de partie. |
| **VIC-1** · L. 48 | S · H | 2.5, 2.9 | Montrer les extrêmes avec les choix rejoués. Demander quels dilemmes ont été vécus. |
| **VIC-2** · L. 58 | F | 2.4 | Conserver toute l’échelle du score. |
| **VIC-3** · L. 68 · « Un degré de réussite » | F | 2.4 | Présenter les degrés de réussite en Arbres et en part du stock. |
| **VIC-3.c** · L. 74 | F · H | 2.4, 4.2 | Isoler les conversions. Faire anticiper le décompte aux joueurs. |
| **VIC-4.d** · L. 90 | S | 2.5 | Décrire les suites possibles pour chaque état initial observé en cours de jeu. |
| **VIC-4.e** · L. 101 | S | 2.5 | Suivre les pertes ultérieures, y compris après un début préservé. |

#### Textes de l’auteur

> **PRO-1** · Verbatim  
> j'aimerais que les joueurs aient le sentiment d'avoir réussi à sauver des arbres et que en essayant d'autres stratégies, d'autres peuples, d'autres combinaisons ils espèrent en sauver davantage et vivre une expérience renouvelée

> **PRO-2** · Verbatim  
> c'est clairement un jeu expert pour un groupe de joueurs motivés pour s'impliquer et disponibles pour minimum une heure et demie de jeux

> **VIC-1** · Verbatim  
> une belle victoire c'est une victoire où on a le sentiment d'avoir trouvé des bonnes solutions des bonnes stratégies et d'avoir parlé les plus grosses menaces. Une victoire qui me déçoit c'est les extremes : trop d'arbres perdus alors qu'il n'y a pas eu de grosses erreurs, trop d'arbres sauvés sans choix difficiles.

> **VIC-2** · Verbatim  
> c'est un point essentiel, il n'y a pas de défaite il n'y a que des victoires plus ou moins réussies

> **VIC-3.c** · Verbatim  
> je ne comprends pas bien la question. En fait on a un compteur qui est bien visible tout au long du jeu qui est le nombre  d'arbres qui restent debout et le final n'a d'incidence que au travers de la repousse, que l'on peut aussi anticiper pendant le jeu. Donc pas de renversement a priori sauf si on n'a pas été suffisamment attentif en particulier sur la repousse.

> **VIC-4.d** · Verbatim  
> oui mais c'est une question de degré c'est-à-dire que on peut mal partir et bien finir et donc à la fin le score sera probablement moyen

> **VIC-4.e** · Verbatim  
> même logique que pour la question précédente : une question de degré. Si on part bien et qu'à la fin c'est très mauvais le résultat sera sans doute mauvais parce qu'il y a plus d'enjeux sur la fin, mais les arbres sauvés au début seront quand même précieux. Attention il y a quand même une nuance dans ce que je viens de dire, quand je dis ils seront précieux ça veut pas dire qu'ils doivent être sanctuarisés. La mécanique du jeu est ce qu'elle est, et on peut mécaniquement risquer tous les arbres, aucun n'est acquis définitivement pour la partie c'est juste que, en fin de partie, certains arbres sont plus probablement épargnés et d'autres plus probablement menacés

### 1.2 · Les tours, la décision et l’entraide

| Intention | Preuve | Renvoi | Traitement dans le lecteur |
| --- | --- | --- | --- |
| **TOU-1.d** · L. 119 · « Non » | S · H | 2.5, 2.15 | Localiser les tours qui concentrent pertes et changements de parcours. |
| **TOU-1.e** · L. 125 · « Défaut » | S · H | 2.5 | Distinguer une menace contenue, une construction et un tour sans évolution visible. |
| **TOU-3** · L. 131 | F · S | 2.6, 3.3 | Ventiler les fins et confronter les proportions aux repères d’auteur. |
| **TOU-3.e** · L. 142 · « Le même jeu » | F · S | 2.3, 2.6 | Inclure les trois cercles sans Présage. Examiner aussi leur profil à 4 joueurs. |
| **TOU-4** · L. 148 · « Exploit exigeant » | S · H | 2.7 | Dater les progrès et mesurer l’écart lié à l’arrêt. Faire raconter le projet. |
| **TOU-4.e** · L. 160 | Ø | 2.6 | Aucune exigence d’égalité entre les neuf Présages. |
| **DEC-1** · L. 173 | F · S | 2.9 | Comparer séparément score, possibilités ultérieures et trajectoires. |
| **DEC-1.d** · L. 183 · « Défaut » | S · H | 2.9 | Tester la stabilité d’une option puis demander ce qui paraissait évident. |
| **DEC-4.d** · L. 200 · « Selon contexte » | S · H | 2.9 | Situer le coût d’une alternative dans son contexte, sans faute type. |
| **COO-2.a** · L. 213 · « Pas grave » | F | 2.11 | Un lien sans construction peut rester dans le récit sans pénalité. |
| **COO-3** · L. 219 · « Acceptable sous condition » | H | 4.2 | Observer l’influence après ouverture. Les conditions d’acceptabilité restent à préciser. |
| **COO-3.e** · L. 225 · « Victoire collective indistincte » | S · H | 2.14, 4.2 | Distinguer les choix répartis et la manière dont le groupe attribue le mérite. |

#### Textes de l’auteur

> **TOU-3** · Verbatim  
> je souhaite une majorité de fins normales tour 7 et pour les fins anticipées que ce soit une réussite relativement exceptionnelle et difficile. Je ne sais pas établir les proportions je vais quand même tenter de borner cela. Je dirais plus de 50 % de fins classiques tours 7 et entre 15 et 35 % pour chacune des fins anticipées pour une table de bons joueurs.

> **TOU-4** · Note  
> c'est plutôt exploit exigeant mais les deux autres propositions sont tout de même dans une certaine mesure en accord avec ma vision. Il s'agit aussi d'une quête mais ce n'est pas la quête majeure, c'est plutôt une quête annexe, comme un moyen supplémentaire de sauver des arbres, la quête majeure étant le sauvetage des arbres. Bifurcation opportuniste : ça peut être le cas mais c'est peu probable la fin anticipée est plutôt imaginée comme une stratégie long terme qu'on pose tôt dans la partie

> **TOU-4.e** · Verbatim  
> Je ne comprends pas la question.

> **DEC-1** · Verbatim  
> une vraie décision est une décision qui a des conséquences réelles sur le score final et/ou qui ouvre des nouvelles possibilités, et/ou dont 'alternative a des implications très différentes

### 1.3 · Les Cartes et les Peuples

| Intention | Preuve | Renvoi | Traitement dans le lecteur |
| --- | --- | --- | --- |
| **CAR-1** · L. 233 | S · H | 2.11, 2.12 | Documenter les investissements et les suites ouvertes. Faire décrire le lien au thème. |
| **CAR-1.d** · L. 243 | S · H | 2.12, 4.2 | Examiner chaque cercle, y compris ceux sans scène documentée. |
| **CAR-2.f** · L. 259 | S · H | 2.12 | Comparer la valeur collective en situation. Garder la largeur acceptable ouverte. |
| **CAR-2.g** · L. 270 · « Acceptable sous condition » | S · H | 2.12 | Afficher les écarts selon la taille avec les interactions en cause. |
| **CAR-4** · L. 282 | F · S · H | 2.13 | Reconstituer, si possible, la chaîne entre secret et résolution. Tester la lecture humaine. |
| **PEU-1** · L. 295 | S · H | 2.14 | Distinguer profil de jeu, complémentarité et contribution à la table. |
| **PEU-1.e** · L. 305 · « Les deux » | S · H | 2.14, 4.2 | Examiner le poids des choix et demander le plaisir de chacun séparément. |
| **PEU-1.f** · L. 311 · « Toléré » | S · H | 2.8, 2.14 | Documenter les sollicitations. Une exigence différente est tolérée. |
| **PEU-1.g** · L. 317 · « À éviter » | F · S | 2.14 | Comparer l’exposition des secteurs sans fixer une marge de tolérance. |
| **PEU-3** · L. 329 · « Des jeux différents assumés » | S · H | 2.14, 3.1 | Comparer difficulté, choix et contributions à chaque taille, en conservant les configurations. |

#### Textes de l’auteur

> **CAR-1** · Verbatim  
> une grande carte réussie à deux possibilités cumulables 1. elle contribue à un moteur ou à plusieurs moteurs, c'est-à-dire qu'elle offre un choix de construction et d'investissement 2. elle permet une un twist, un changement ou une surcharge de règles, qui est à la fois originale et porteuse d'un potentiel stratégique. De plus une grande carte réussie est fortement ancrée dans sa thématique.

> **CAR-1.d** · Verbatim  
> il y aura les deux types de cartes mais je veux au moins une carte rare et marquante par configuration de table

> **CAR-2.f** · Verbatim  
> elle doivent être dans une fourchette de valeur apportée à la table relativement restreinte. Je ne suis pas d'accord qu'une carte apporte très peu de valeur et une autre une très grande valeur. Toute la question est la définition de cette fourchette je ne veux pas qu'elle soit trop stricte pour laisser de la latitude sur les effets leur diversité et leur originalité.

> **CAR-2.g** · Note  
> dans le principe je préfère éviter mais si une carte présente un intérêt particulier en termes d'originalité ou d'équilibrage et  que sa valeur soit très différente selon la taille de la table, je suis prêt à l'accepter

> **CAR-4** · Verbatim  
> alors attention on touche à un point très sensible. Je suis dans le principe complètement ouvert aux effets en chaîne, en revanche il y a quelque chose auquel je tiens, et c'est l'occasion de le préciser ici, c'est la prédicabilité de l'information secrète vue sous paravent. Il ne faut pas que, lors de la résolution, lors de l'assaut, une information connue sous paravent devienne caduque du fait d'un effet de résolution qui intervient sur la résolution elle-même.

> **PEU-1** · Verbatim  
> une asymétrie réussie c'est vivre une expérience réellement différente selon le peuple choisi et donner envie d'essayer les autres. C'est aussi une complémentarité et une synergie entre les peuples. Enfin le bon équilibre c'est contribuer de manière équitable à la réussite collective, et apporter une singularité au collectif.

> **PEU-1.g** · Note  
> dans le principe à éviter mais avec une marge de tolérance

> **PEU-3** · Note  
> par nature des jeux différents dans la mesure où les grandes tables auront plus de diversité de peuples. Ce qui doit rester constant en revanche c'est la difficulté, l'intérêt stratégique et l'apport équilibré de chaque peuple à la table. Ce qui peut varier c'est la durée de la partie et la combinatoire de synergies.

### 1.4 · Les supports et les points ouverts

| Intention | Preuve | Renvoi | Traitement dans le lecteur |
| --- | --- | --- | --- |
| **LIG-1** · L. 343 · « Deux expériences sœurs » | H | 4.2, 4.3 | Mener des essais distincts en physique et sur Board Game Arena. |
| **LIG-2** · L. 349 · « Deux façons de jouer, jugées séparément » | S · H | 2.8, 4.3 | Séparer le direct et le différé jusque dans les conclusions. |
| **LIG-2.b** · L. 355 · « Pilier de l’expérience » | H | 2.10, 4.3 | Maintenir l’absence de messagerie. La convention simulée est une politique préétablie. |
| **VER-1** · L. 363 | F · S · H | 2.2, 2.8 | Rechercher les traces incohérentes et les sièges oubliés. Tester les blocages et l’ennui. |
| **ZL-01** · L. 523 | Ø | 2.12 | Exclure de la grille toute norme ou note sur les dimensions laissées libres. |
| **ZL-10** · L. 533 | S · H | 2.9–2.14, 4.2 | Mettre en regard les décisions collectives, les constructions et les récits de surprise. |

#### Textes de l’auteur

> **VER-1** · Verbatim  
> la pire des parties possibles c'est une partie qui est bloquée, c'est-à-dire qu'on ne comprend pas la règle ou on n'arrive pas à l'appliquer ou la règle elle-même est buggé. Ou alors, autre expérience malheureuse, c'est une partie durant laquelle au moins un joueur s'ennuie parce que les choix offerts ne sont pas intéressants et la majeure partie des efforts consistent à dérouler des actions automatiquement.

> **ZL-01** · Verbatim  
> pas de garde-fou sur la portée, les effets, l'originalité, les twists, accordés aux grandes cartes.

> **ZL-10** · Verbatim  
> Alors peut-être que ce sera abordé plus loin mais je le dis quand même ici ce qui est important pour moi en tant qu'auteur c'est de permettre aux joueurs de profiter d'une expérience de communication silencieuse, de décision stratégique et tactique collective et de construction collective. La deuxième promesse du jeu à laquelle je tiens c'est l'originalité et la surprise de par l'asymétrie, les configurations et les twists apportés par les tuiles.

#### Quatre « ? » et 245 réponses absentes

| Point ouvert | Conséquence pour le logiciel |
|---|---|
| DEC-1.e · L. 189 | L’incertitude d’une décision ne reçoit aucune valeur positive ou négative. |
| VER-1.c · L. 373 | Donner séparément étendue et fréquence. Aucun classement combinant gravité et répétition. |
| VER-3.d · L. 384 | Préserver le constat d’une seule famille avec sa portée exacte. Aucun vote. |
| LR-O6 · L. 515 | Conserver chaque incident et son dénominateur. Aucune règle de rejet ou d’acquittement. |

Une question mère vide reste ouverte même si une sous-question a reçu une réponse. Une option non cochée ne vaut pas refus. Aucun des 245 blancs n’alimente une cible. Aucun code LV n’est sélectionné dans les 58 réponses. Le lecteur n’instancie aucun indicateur pour un LV. Les catégories Ferme, Souple et Pari ne sont jamais imputées.

### 1.5 · Les douze arbitrages

Le rapport affiche les deux pôles de chaque arbitrage. Il applique la priorité seulement si le cas décrit les met effectivement en conflit. Un refus d’opposer demande de chercher comment préserver les deux. Il n’autorise ni pondération ni compensation.

| Arbitrage | Position de l’auteur | Lecture dans le rapport |
| --- | --- | --- |
| **ARB-01** · L. 392 · Tension dramatique ↔ Sentiment de maîtrise | Refus d’opposer | **S H** · Présenter les menaces et les choix qui pouvaient les infléchir dans la même scène (2.5, 2.9). |
| **ARB-02** · L. 397 · Variété d’une partie à l’autre ↔ Possibilité de prévoir et de progresser | « Variété d’une partie à l’autre » prime | **S H** · Juxtaposer chemins observés et anticipation possible. Préserver la variété si un compromis s’impose, en respectant CAR-4. |
| **ARB-03** · L. 402 · Simplicité des règles communes ↔ Richesse des Grandes Cartes | Refus d’opposer | **F H** · Localiser les vérifications communes et les lectures de Carte. Tester les deux ensemble sans réduire la richesse à un coût (2.8). |
| **ARB-04** · L. 407 · Équilibre entre les Peuples ↔ Personnalité marquée de chaque Peuple | « Personnalité marquée de chaque Peuple » prime | **S H** · Éprouver les singularités avec les écarts de contribution et d’exposition. Garder les différences de jeu lors d’une correction (2.14). |
| **ARB-05** · L. 412 · Fidélité à la table physique ↔ Fluidité en ligne | « Fidélité à la table physique » prime | **S H** · Rejouer le même choix en physique puis en ligne. Documenter ce que ferait disparaître une automatisation (4.3). |
| **ARB-06** · L. 417 · Accueil de la première partie ↔ Profondeur pour les habitués | « Profondeur pour les habitués » prime | **S H** · Comparer la découverte et les décisions après plusieurs parties. Le témoin B1 ne tranche pas la profondeur (3.2). |
| **ARB-07** · L. 422 · Fidélité au propos ↔ Confort de jeu | Refus d’opposer | **H** · Demander quel geste donne sens à la protection et ce qui gêne son exécution. Chercher à conserver les deux qualités. |
| **ARB-08** · L. 427 · Surprise ↔ Comprendre pourquoi on a gagné ou perdu | « Comprendre pourquoi on a gagné ou perdu » prime | **F H** · Relier le résultat gradué aux causes observables. Vérifier si la table relie la surprise au décompte (2.4, 4.2). |
| **ARB-09** · L. 432 · Partie resserrée ↔ Ampleur du récit | « Partie resserrée » prime | **S H** · Montrer les séquences successives et le récit qu’elles produisent. Examiner où resserrer si elles s’opposent (2.8). |
| **ARB-10** · L. 437 · Chacun compte autant ↔ Moments de bravoure individuels | « Chacun compte autant » prime | **S H** · Vérifier qui pouvait infléchir la suite autour d’un exploit. Préserver la place de chacun si elle est en jeu (2.14). |
| **ARB-11** · L. 442 · Toutes les cartes utiles ↔ Quelques cartes inoubliables | Refus d’opposer | **S H** · Présenter les apports en situation et les souvenirs rapportés côte à côte. Aucune sélection par moyenne seule (2.12). |
| **ARB-12** · L. 447 · Silence et déduction ↔ Chaleur des échanges autour de la table | Refus d’opposer | **H** · Observer la déduction en silence et les moments de convivialité permis par chaque support, sans ajouter de négociation (4.2–4.3). |

> **Cas de lecture**  
> ARB-04 et ARB-10 ne définissent pas une hiérarchie universelle. Pour un Peuple très singulier qui concentre des choix, le rapport documente son identité, puis ce que ses partenaires peuvent encore faire. Il laisse à l’auteur l’arbitrage entre ces deux questions.

### 1.6 · Les scènes à instruire

| Scène et réponse | Preuve | Renvoi | Traitement dans le lecteur |
| --- | --- | --- | --- |
| **LR-01** · L. 454 · Un joueur n’a plus rien d’utile à faire avant la fin. · Exceptionnellement | S · H | 2.8, 2.9 | Examiner toutes les fins de partie sans choix pour un siège et les actions qui subsistent. |
| **LR-02** · L. 459 · L’issue est connue bien avant le terme de la partie. · Exceptionnellement | S · H | 2.5, 2.9 | Séparer plafonnement mécanique, éventail des suites testées et sentiment de connaître la fin. |
| **LR-03** · L. 464 · Une même façon de jouer gagne quels que soient les cartes et les Peuples. · Jamais | S | 2.15 | Chercher les inversions entre façons observables de jouer, sur tous les cercles couverts. |
| **LR-04** · L. 469 · Deux textes se contredisent et la table ne sait pas trancher. · Jamais | H | 2.15, 4.2 | Soumettre les deux textes et la scène à une vraie table. Un moteur a déjà choisi une interprétation. |
| **LR-05** · L. 474 · Une Grande Carte n’est jamais construite par personne. · Jamais | F · S | 2.11 | Compter les expositions sans construction et chercher un seul contre-exemple valide. |
| **LR-06** · L. 479 · Un Peuple est celui dont personne ne veut. · Jamais | H | 4.2 | Recueillir les choix libres de Peuple. La composition imposée n’informe pas sur l’envie. |
| **LR-07** · L. 484 · La table gagne sans s’être coordonnée. · Exceptionnellement | S · H | 2.10 | Mesurer l’écart continu avec et sans convention. La note commande la lecture. |
| **LR-08** · L. 495 · La table perd sans comprendre pourquoi. · Exceptionnellement | H | 4.2, 4.3 | Faire expliquer les pertes et les conversions sans suggérer de cause. |
| **LR-09** · L. 500 · La table perd sur un seul coup du sort. · Jamais | S · H | 2.15 | Isoler les chocs à examiner puis chercher des parades dans les branches disponibles. |
| **LR-O1** · L. 505 | F · S · H | 2.4, 2.8 | Trois prédicats directs. Examiner séparément élimination et passivité durable. |

#### Textes de l’auteur

> **LR-07** · Note  
> attention pas de victoire ou de défaite, un degré de réussite qui doit favoriser la coordination

> **LR-O1** · Verbatim  
> Une fin trop prématurée, c'est-à-dire disons avant le 5e tour. Une fin qui est beaucoup trop généreuse, plus de 95 % des arbres sauvés ou alors une fin qui est beaucoup trop dure, moins de 15 % des arbres sauvés. Un joueur éliminé ou qui est dans une situation durable qui le condamne à subir de manière passive.

#### Ce que signifie un franchissement

Un seuil de LR-O1 dépassé par un résultat officiel valide est un **fait de partie**. Un « Jamais » peut porter sur un univers infini, une compréhension ou une préférence. La force de la formulation ne transforme pas un indice en preuve. « Exceptionnellement » ne fournit aucun pourcentage.

**Contrôle du registre.** 34 réponses de PRO à VER, 12 arbitrages, 10 scènes et 2 zones ou promesses donnent 58 entrées distinctes. Les quatre « ? » sont tenus à part. La grille ne déduit aucune nouvelle ligne rouge des questions sans réponse.

## 2. Capteurs et diagnostics

### 2.1 · Entrées et sorties du module

Le lecteur est une fonction pure. Il ne consulte ni joueur, ni moteur, ni autre diagnostic. Il reçoit des journaux, éventuellement groupés par les trois protocoles. L’appelant identifie la campagne et l’ordre des bras. Ces étiquettes de transport n’ajoutent aucun fait de jeu.

```python
from collections.abc import Iterable, Mapping, Sequence
from typing import Any

J = Mapping[str, Any]                 # un FactJournal
Lot = Iterable[J]                     # un plan et un profil homogènes
Trio = tuple[J, J, J]                 # active, connue, à l'insu
Paire = tuple[J, J]                   # variante testée, référence
Branches = Mapping[str, Sequence[J]]  # option -> avenirs alignés

def lire(lots: Mapping[tuple, Lot], *,
         ablations: Iterable[tuple[str, Trio]] = (),
         rejeux: Iterable[tuple[J, int, Branches]] = (),
         equipes: Iterable[tuple[str, Paire]] = (),
         tirages: int, graine: int) -> dict: ...
```

**Clés.** `lots[(plan, profil)]` distingue `naturel` et `force`. Le profil reprend `agent_kind`, `convention_entraide`, budget B6 et, en mixte, composition ordonnée seulement si le protocole les distingue. Accepter un budget encodé dans le nom du bot. À défaut, marquer « budget inconnu ». Ne pas le déduire du score. Les équipes sont nommées par le contraste joué. Pour les rejeux, l’entier est l’index de base 0 de la demande d’origine. Les positions des listes désignent les mêmes avenirs selon le protocole.

**Si la livraison est plate.** Sans identification des bras, des plans, des options ou des avenirs, restituer les descriptifs identifiables. Donner `ND` pour le contraste concerné. N’apparier ni par proximité de score ni par ordre arbitraire de fichiers. Utiliser uniquement les résultats disponibles si les branches ne fournissent que `result`.

#### Ordre d’exécution

1. Normaliser des copies, contrôler les blocs indépendamment, conserver les références brutes.
2. Produire des lignes par partie, tour, siège, Tuile, demande et événement décodable. Construire les groupes de comparaison sur des clés exactes.
3. Calculer les mesures, chercher témoins et contre-exemples, puis agréger avec les poids fixés en 3.1. Rendre le dictionnaire de 4.1 et sa vue éditoriale.

Un motif textuel de non-disponibilité accompagne chaque `null`. Les noms des bras et les index sont des clés du protocole. Une liste vide signifie « recherche effectuée, aucun élément ». Aucun score manquant ne devient zéro.

### 2.2 · Valider sans masquer les incidents

**Identité d’une partie.** Utiliser le plan, le profil, `circle_id`, `peuples` ordonné, difficulté, Présage et ses paramètres, `scenario_seed` et `bot_seed`. Ajouter le rôle dans la sonde, la branche et l’avenir si nécessaire. Même clé et même contenu, compter une fois dans son plan. Même clé et contenus divergents, mettre le conflit à part. Conserver les deux références. Ne pas recompter comme parties naturelles les copies utilisées par les sondes.

| Bloc | Contrôles et politique en cas d’écart |
|---|---|
| Départ | N de 3 à 6, N Peuples distincts, longueurs N, deux Cartes dirigées par lien selon 2.3, difficulté connue, Présage compatible. Isoler les identités ambiguës des comparaisons touchées. |
| Résultat | Entiers stricts hors booléens. Vérifier 2.4. Consigner la différence entre ratio fourni et fraction exacte, même en cas d’arrondi. Retenir la fraction exacte. Une contradiction comptable empêche de certifier le score. |
| Tours | Suite exacte 1…T, états des Tuiles actives, composantes non négatives, Arbres + Souches ≤ 11 par secteur, drapeau rasé cohérent. Une lacune invalide les trajectoires qui la traversent. |
| Fin | Vérifier le croisement de 2.6. Une contradiction d’étiquette n’efface pas un T ou un score indépendamment établis. Isoler la comparaison en cause. |
| Demandes | Vérifier tour, siège, Peuple, fenêtre et nombre entier ≥ 2. Pour WAVE2_LOCK seulement, coder le domaine binaire par 2. Aucun autre booléen ne vaut un effectif. |
| Opérations | Contrôler tour et colonne 0…6. Garder l’index original. Respecter l’ordre de la liste quand il est chronologique. Les listes de décisions et de gestes n’ont pas d’horloge commune. |
| Projection | T < 7 attendu, total T7 entier de 0 à 11N, ratio vérifiable. Absence ou erreur affecte seulement la projection. |

**Lecture stricte de `detail`.** Conserver la chaîne. Un adaptateur par `(porteur, source, action)` lit uniquement les paires clé=valeur univoques, avec séparateurs documentés. Clé répétée, unité absente, valeur ambiguë ou siège non identifiable donnent `ND` au champ concerné. Distinguer acteur, propriétaire et cible. Déterminer la base des sièges par cohérence globale avec `peuple`, jamais au hasard.

**Couverture.** Pour chaque calcul fournir reçus, doublons, exploitables, manquants et motifs. En cas de conflit, publier aussi les incidents bruts à vérifier. Les parties bloquées avant production d’un journal complet peuvent être invisibles.

### 2.3 · Le plan de table et les expositions

Utiliser les initiales M, R, O, H, E, I des Peuples. Chaque couple dans la ligne suivante désigne d’abord le Protecteur puis le voisin. L’indice dans la liste commence à 1. Normaliser les identifiants de Tuile en `#01`…`#30` dans un espace distinct des Présages.

```python
liens = ("RM MR MO OM OR RO MH ME RH RE OH OE MI RI OI "
         "IM IR IO IH IE HM HR HO HE HI EM ER EO EH EI").split()
eveil, sommeil = {1, 3, 5, 13, 14, 15}, {19, 20, 29}
def actives(p):
    arcs = {a+b for a,b in zip(p, p[1:]+p[:1])}
    return {i for i,ab in enumerate(liens, 1)
            if ab in arcs or ab[::-1] in arcs}
```

L’ensemble admissible est `E(c) = actives(p) & (eveil | sommeil)`. Seul l’ensemble vide donne le Présage nul. Pour vérifier le catalogue, énumérer les permutations de longueur N sans répétition, garder celles dont le premier élément est le minimum lexicographique et le deuxième inférieur au dernier. Cette réduction sert au dénombrement. Les numéros de cercle et l’ordre effectif des sièges restent ceux du journal.

| N | Cercles | Sans Présage | Couples cercle–Présage | Départs naturels | Plan forcé complet |
|---|---:|---:|---:|---:|---:|
| 3 | 20 | 0 | 36 | 40 | 72 |
| 4 | 45 | 3 | 108 | 90 | 222 |
| 5 | 72 | 0 | 216 | 144 | 432 |
| 6 | 60 | 0 | 216 | 120 | 432 |
| Total | 197 | 3 | 576 | 394 | 1 158 |

Les trois cercles sans Présage sont M–H–R–E, M–H–O–E et R–H–O–E, à symétrie près. Les 576 couples donnent 1 152 départs sur deux difficultés. Les six autres sont des témoins sans carte centrale. Si un lot forcé les omet, l’indiquer. Ne pas les inférer.

> **Contrôle utile pour LR-05**  
> Chaque paire de voisins figure dans 64 cercles, soit 4, 12, 24 et 24 par taille. Chaque Carte dirigée a donc 128 départs naturels possibles sur les deux difficultés, avant répétition des graines. Les parties où elle est absente ne comptent jamais comme occasions manquées.

### 2.4 · Le décompte et les bornes de LR-O1

Pour un journal de N joueurs, poser `M = 11N`, `T = tour_fin`, `A = Σ arbres_avant_repousse_par_secteur`, `S = Σ souches_avant_repousse_par_secteur`, `B = symboles_repousse`, `C = conversions_effectives`, `Y = score_final`. Sous les règles fournies, chaque secteur a au plus 11 palets. Vérifier `B ≥ 0`, `C = min(B,S)`, `Y = A+C` et `0 ≤ Y ≤ M`. Utiliser le score officiel. Si une identité échoue, l’isoler et montrer les valeurs en désaccord.

**Décomposition exacte.** Le rapport donne `Y/M`, le nombre d’Arbres par joueur `Y/N`, les conversions `C`, les symboles non convertis `B−C` et les Souches restantes `S−C`. Afficher aussi `M−A−S` palets disparus. Ainsi `M−Y = (M−A−S) + (S−C)`. Des scores égaux peuvent recouvrir une forêt détruite ou des Souches encore présentes.

```python
def faits_lr_o1(n, tour, score):  # après validation des blocs utilisés
    stock = 11 * n
    return {"avant_t5": tour < 5,
            "sous_15": 100 * score < 15 * stock,
            "sur_95": 100 * score > 95 * stock}
```

| Joueurs | Stock | Moins de 15 % | Plus de 95 % | Tours avant le 5e |
|---|---:|---:|---:|---:|
| 3 | 33 | 0 à 4 | 32 à 33 | 1 à 4 |
| 4 | 44 | 0 à 6 | 42 à 44 | 1 à 4 |
| 5 | 55 | 0 à 8 | 53 à 55 | 1 à 4 |
| 6 | 66 | 0 à 9 | 63 à 66 | 1 à 4 |

**Publier les trois séries séparément.** Donner pour chacune cas/parties évaluables, cercles touchés/observés, répartition par profil, difficulté, taille et Présage. Conserver les intersections. Pour l’union, une partie compte une fois, avec vrai si un fait est vrai, faux si tous sont faux, inconnu sinon. T5 est hors du premier motif. Aucun arrondi ne précède la comparaison.

**Portée.** Seules les parties de jeu normales du plan analysé alimentent ces fréquences, y compris les résultats des départs forcés dans leur vue propre. Exclure les prolongations, les branches de rejeu et les bras muets. Un extrême ne dit ni qui a mal joué, ni si la version doit changer. Les deux autres composantes de LR-O1 sont traitées en 2.8.

#### Contrôle indépendant de la Repousse

Si la photo terminale est prise après la Dernière Accalmie, calculer `B₀` comme le nombre de Gardiens et Rêves enracinés plus deux fois le nombre de Nids enracinés. Vérifier `B ≥ B₀`. Si ni #07 ni #25 n’est En jeu ou Enracinée, vérifier `B = B₀`. Sinon donner `B−B₀` comme complément total implicite. Les photos sectorielles ne suffisent pas à compter les parcelles de seules Souches ou les Insectes en forêt. Ne pas inventer la ventilation.

### 2.5 · Ce qui pouvait encore changer

Pour `1 ≤ t < T`, sommer les vecteurs `arbres_par_secteur` et `souches_par_secteur` de la photo dont `tour == t`. Pour `t = T`, prendre les deux vecteurs **avant Repousse** de `result`. Poser `A₀ = M` et `S₀ = 0`. Cette convention évite de mélanger la Repousse avec les pertes du dernier tour. Si la dernière photographie diffère, vérifier si ses totaux correspondent à l’après-Repousse avant de diagnostiquer une anomalie.

#### Suivre un début sans le classer bon ou mauvais

Pour chaque t joué, diffuser `(Aₜ, Sₜ, Aₜ−A, C, Y)`, avec T et motif de fin. À état `(t,Aₜ,Sₜ)` identique, donner la distribution de `Y` et la décomposition `Y−Aₜ = C−(Aₜ−A)`. Sur les parties ayant encore un tour à jouer, comparer aussi les rangs de `Aₜ/M` et `Y/M` dans le même groupe, avec demi-poids aux égalités (3.1). Une remontée relative peut résulter de pertes ultérieures moindres.

**Borne mécanique.** Avant la fin, `Uₜ = Aₜ+Sₜ` borne le score final par le haut, sans garantir que ces palets puissent tous être sauvés. La borne inférieure prudente est 0. Si `Uₜ = 0`, le score est fixé à zéro sous ces règles. Sinon, le journal seul n’établit généralement pas qu’il soit fixé. Donner la largeur des scores rejoués en 2.9 et les tours restant à jouer. Une largeur nulle sur K essais reste un constat d’échantillon (LR-02).

#### Décrire chaque tour

- `Lₜ = Aₜ₋₁−Aₜ` mesure la perte d’Arbres debout. `Dₜ = Uₜ₋₁−Uₜ` mesure les palets disparus. Vérifier la non-négativité, garder les ex æquo de chaque maximum. Donner `max Lₜ / ΣLₜ` seulement si la somme est positive. Même calcul pour D. Aucun seuil de concentration.
- Joindre les nombres de Parades, Oublis, Percées, Pièges, consommations d’Anneaux et constructions identifiées, les changements d’état de Tuile, les mouvements de piste et les demandes par siège. Compter une action par ligne sauf multiplicité explicitement décodée, présentée séparément.
- Extraire les tours où pertes, changements de Tuile, progrès, constructions et événements de défense ou Percée sont tous nuls, puis indiquer les choix restants. Une défense réussie sans perte a son propre récit. Les contrôles et les poses restent visibles. Le caractère creux ou décisif est à éprouver.

Toujours donner `n(T≥t)`, `n(T>t)` et les fins à t. Aucune valeur de tour fictif après l’arrêt.

**Vérifier l’impression d’un tour décisif.** Pour chaque tour disposant de sondes, afficher le maximum des étendues des moyennes par option de 2.9, les ex æquo et le nombre de demandes sondées sur les demandes enregistrées. Mettre les maxima de pertes en face. La perte et la possibilité d’éviter cette perte peuvent se situer sur des tours différents. Ne pas additionner des effets de décisions dépendantes.

### 2.6 · Trois fins et une ambiguïté au tour 7

Construire le tableau croisé de `outcome` et de T, par Présage tiré, famille de Présage, N, difficulté et profil. Vérifier les issues avant T7 contre la famille active. Un cercle sans Présage exige `DECOMPTE_FINAL` à T7. Une impossibilité est une anomalie de données ou de moteur à instruire, jamais une quatrième fin de jeu.

| Situation validée | Classe de calendrier | Lecture de l’étiquette |
|---|---|---|
| T < 7 et TRIOMPHE_EVEIL | Éveil anticipé | Éveil |
| T < 7 et TRIOMPHE_SOMMEIL | Sommeil anticipé | Sommeil |
| T = 7 et DECOMPTE_FINAL | Terme | Décompte classique |
| T = 7 et un TRIOMPHE compatible | Terme | Présage au terme, à montrer séparément |
| T < 7 et DECOMPTE_FINAL | Incohérence | Écarter du calcul des proportions, conserver T pour LR-O1 si fiable |

#### Deux lectures visibles pour TOU-3

Sur le même ensemble de parties naturelles valides, avec les poids de 3.1, publier `p7 = P(T=7)`, `pE = P(T<7 et Éveil)`, `pS = P(T<7 et Sommeil)`. Vérifier `p7+pE+pS = 1`. Décomposer `p7 = pClassique + pPrésageAuTerme` selon l’étiquette. Si le moteur ne signale pas une coïncidence, ne pas la déduire d’un simple T7.

**Repères proposés par l’auteur pour une table de bons joueurs.** Afficher la position de `pClassique` et de `p7` par rapport à « plus de 50 % » et de `pE` et `pS` par rapport à « entre 15 et 35 % » chacune. À une borne, afficher « sur la borne » et conserver le signe strict pour la majorité. Les deux proportions anticipées doivent aussi laisser la place à cette majorité. Montrer la plage d’incertitude et chaque profil sans désigner un bot comme bon joueur.

**Autre dénominateur explicite.** Pour chaque famille F, fournir `qF = P(T<7 | famille tirée = F)` et l’exposition `eF = P(famille tirée = F)`. On doit retrouver `pF = eF × qF`. Distinguer ce que signifie la fourchette sous chacune des deux lectures. Aucune cible par Tuile, taille, niveau ou cercle.

**Contrôle.** À cercles équipondérés et tirage uniforme parmi les éligibles, `eSommeil = 314/985`, soit environ 31,88 %. Même si chaque Sommeil arrêtait le jeu tôt, sa part globale serait limitée par cette exposition. La vue sans Présage reste incluse dans le total et visible séparément.

**À quatre joueurs.** Pour chaque cercle sans Présage, comparer Y/M, C, pertes par tour et demandes par siège aux autres cercles à 4 joueurs, au même niveau et profil. À graines communes, utiliser la différence des moyennes par graine entre les deux ensembles. La différence de composition interdit d’attribuer l’écart à la seule absence de Présage.

### 2.7 · Le Présage et le prix de l’arrêt

#### Du premier progrès à l’arrêt

Poser `r₀ = presage_seuil_initial`, `rₜ = presage_restant`. Conserver le chemin brut. Si les deux champs ont la même unité de distance à l’étoile, calculer `rₜ₋₁−rₜ`. Dater le premier et le dernier tour avec une opération `AVANCE_PISTE_EVEIL` ou `AVANCE_PISTE_SOMMEIL` compatible. Rendre leur écart, la liste des tours concernés et les tours avec Parade ou Oubli. Compter séparément événements et pas. Un coup d’éclat peut déplacer le marqueur de deux cases.

Pour chaque Présage, afficher les traces de la jumelle dans `tuiles_etat`, son premier enracinement constaté et les fins associées. Distinguer les enracinements attestés avant le contrôle d’arrêt des enracinements possibles en Dernière Accalmie. L’état final seul ne prouve pas l’accès anticipé à l’avant-dernière case. Sans ordre et distance fiables, rendre ce mécanisme indéterminé. Un progrès précoce ne prouve pas l’intention de poursuivre une quête.

#### À partir du même arrêt, combien d’Arbres de différence ?

Pour chaque partie officiellement terminée avant T7 avec projection valide, calculer

```python
delta = result["score_final"] - projected_t7["score_final_t7"]
part = delta / (11 * n)
```

Afficher les distributions du score officiel, du score prolongé et **des différences individuelles**, les effectifs négatifs, nuls et positifs, par tour, difficulté, cercle, famille, Présage et profil. Compter séparément les projections absentes parmi les arrêts éligibles. Pour les projections, préciser le stade des `arbres_t7_par_secteur` seulement s’il est documenté. Aucun score sectoriel officiel après Repousse n’est fourni.

> **Ce que le signe permet de dire**  
> Un écart positif indique davantage d’Arbres dans la fin officielle que dans cette continuation. Un écart négatif rend visible une occasion de Repousse ou de défense à examiner. La projection combine tout ce qui change après l’arrêt, y compris la Dernière Accalmie. Elle n’isole ni la valeur de la stratégie depuis le tour 1 ni celle du texte du Présage.

**Comparaison forcée.** À cercle, niveau, profil et graines identiques, comparer deux Présages admissibles sur l’ensemble de leurs parties appariées, arrêts ou non, pour Y, T et la part de fins avant T7. Garder l’identité des jumelles. Les écarts de projection entre les seuls arrêts restent conditionnels à des ensembles sélectionnés différents.

### 2.8 · Quand un siège ne choisit plus

Pour chaque siège i et tour t joué, former `dᵢₜ`, nombre de lignes de `decisions` de ce siège, y compris les passes. Séparer fenêtres simultanées et arrêts séquentiels, puis `etape × context × porteur × source`. Conserver les distributions de `nb_options_legales`. Deux demandes imbriquées ne constituent pas nécessairement deux dilemmes. Une passe au milieu de plusieurs options reste un choix.

#### LR-01, LR-O1 et VER-1

- Pour chaque siège, extraire tous les intervalles maximaux consécutifs de `dᵢₜ = 0`. Donner début, fin, durée et durée divisée par T. La longueur terminale vaut `T − max({t où dᵢₜ > 0} ∪ {0})`. Publier chaque durée exacte, le maximum par table et les sièges correspondants. Ne choisir aucune durée pour définir « durable ».
- Pour chaque intervalle, joindre les gestes attribuables au joueur, les décisions disponibles chez ses partenaires et les états de son secteur, des couchés et surplus. Montrer les tours postérieurs au premier secteur rasé en partant du tour suivant la photo. Une photo de fin de tour ne reconstitue pas la main disponible en Pose.
- Pour les sièges qui choisissent, donner aussi le nombre de demandes sondées, celles dont les suites diffèrent sur au moins un axe en 2.9 et celles sans différence détectée. Un choix unique forcé n’apparaît pas dans `decisions`. Des choix sans effet observé et des choix absents ont des sens différents.

Le contrat ne fournit ni état « joueur éliminé », ni utilité exhaustive des gestes, ni ressenti. Les deux volets personnels de LR-O1 restent **indéterminés** en simulation. Un secteur sans palet peut encore s’investir ailleurs. Le rapport conserve comme contre-exemple une action ou une branche influente ultérieure, sans effacer l’intervalle.

#### Rythme selon le support

Compter les opérations par catégorie de geste, porteur et étape, en nombres par partie et par tour joué. Mettre à côté les demandes simultanées par contexte et les demandes individuelles par siège. Si l’ordre est attesté, couper la liste aux fenêtres simultanées et changements de tour ou d’étape. Dans chaque segment individuel, compter les suites maximales d’un même siège et leurs longueurs.

Un segment est une occasion de tester une reprise en différé. Le journal ne mesure ni notification, ni temps d’attente, ni temps de réflexion. Les opérations du moteur ne correspondent pas une à une à des manipulations physiques. Les essais de 4.2 et 4.3 vérifient ces écarts.

### 2.9 · Rejouer les décisions sur trois axes

Identifier une demande par partie et index dans `decisions`. Vérifier le contexte, l’option choisie et la correspondance bijective entre options et bras, passe comprise si légale. Exiger le même état cloné, les engagements simultanés des autres inchangés à l’instant du choix et les mêmes avenirs k. La suite est conduite par les politiques du protocole. Pour chaque axe retenir les k complets sur toutes les options, afficher K reçu et K retenu. Si une option manque, limiter les comparaisons aux paires disponibles et renoncer aux conclusions globales sur la demande.

| Axe de DEC-1 | Calcul pour chaque paire d’options a, b et avenir k |
|---|---|
| Arbres | `δₖ = Yₐₖ − Yᵦₖ`. Donner distribution, moyenne, effectifs des trois signes et `moyenne(abs(δₖ))`. Des effets opposés peuvent s’annuler en moyenne. |
| Possibilités | Dans les tours strictement suivants, former l’ensemble des tuples `(tour, siège, contexte, source, nombre d’options)`. Lister les différences dans les deux sens et la part de k où elles existent. Distinguer une suite écourtée d’un changement à horizon commun. |
| Suites | Comparer T, motif, vecteurs avant Repousse, conversions, états des Tuiles et opérations de défense par tour commun. Pour chaque composante donner la part des k différents et une paire témoin. Exclure la demande manipulée. |

Comparer les possibilités d’abord jusqu’à `min(Tₐₖ,Tᵦₖ)` puis sur les tours supplémentaires. Pour k, le test de différence de possibilités vaut 1 si la différence symétrique des ensembles est non vide, 0 sinon. Deux menus de même cardinalité peuvent avoir des contenus différents. Les nouvelles demandes observées reflètent aussi les choix ultérieurs. L’ouverture exacte de nouveaux coups légaux reste inconnue.

**À l’échelle de la demande.** Avec `μₐ = moyenneₖ(Yₐₖ)`, donner `max μₐ − min μₐ` et `max μₐ − μ_choisie`, ainsi que l’étendue de tous les Y. Extraire les options telles que, pour tout autre bras et tout k, leur score est au moins égal, et strictement supérieur sur au moins un k par autre bras. Noter les égalités, inversions et différences non comptables. La sélection du maximum favorise l’option estimée la plus chanceuse. Aucun verdict d’évidence ou d’erreur.

**Exemple Tenir.** Comparer Parade et pertes actuelles si identifiables, demandes d’Accalmie puis de Pose suivante du même siège, et Y. Si la partie s’arrête, indiquer « sans tour suivant ». Une branche conditionnée sur les secrets réels ne représente pas ce que savait le Protecteur.

**Plan de sonde.** Recenser les demandes par profil, siège, tour et contexte. Si le laboratoire ne les rejoue pas toutes, séparer explicitement les demandes choisies pour illustrer une alerte de celles tirées au hasard dans chaque groupe. À défaut d’un plan connu, restreindre les conclusions aux demandes testées. Pour les jeux simultanés, ne pas divulguer les décisions concurrentes au bot qui continue la branche.

### 2.10 · Mesurer l’apport d’une convention

Pour B3 puis B4, former les paires de même profil hors convention, même cercle, difficulté, Présage et graines. Pour chaque mesure x, prendre **x avec convention − x sans convention**. Garder les parties qui changent de date ou de type de fin. Calculer les différences de Y, Y/M, C, T et des indicatrices des trois fins calendaires. Donner les signes, les écarts par paire et les intervalles de 3.3. Les témoins et B6 n’entrent dans ce contraste que si les deux variantes existent réellement.

#### Reconstituer la coopération quand les traces le permettent

| Observation par partie | Numérateur et dénominateur |
|---|---|
| Aide en forêt | Poses définitives sur un secteur autre que celui de l’acteur / poses définitives en forêt dont acteur et cible sont connus. |
| Construction commune | Constructions ordinaires avec au moins deux propriétaires de bâtisseurs distincts / constructions ordinaires avec attribution complète. |
| Rassemblement | Pour chaque Tuile et tour, nombre de propriétaires distincts participant finalement à la pose, puis liste des Peuples impliqués. |
| Confirmation | Demandes WAVE2_CONFIRM / demandes WAVE2_LOCK. Donner séparément les déplacements confirmés / confirmations dont les deux destinations sont connues. |
| Surplus | Défenseurs écartés à l’Ouverture par tour joué. Pour les constructions ordinaires, donner à part `max(0, bâtisseurs−2)` par construction documentée. |

Utiliser les opérations de pose stabilisée. Si les traces le permettent, remplacer la deuxième pose initiale par sa confirmation pour le même siège et le même pion. Ne compter ni Tambour ni Duel comme vrai Défenseur, ni la position initiale et sa correction comme deux engagements. Exclure du surplus les rassemblements permis par #21 et distinguer la mise en jeu par #23. Si la destination finale ou le nombre de pions ne peut être reconstruit, garder les comptes bruts de gestes avec leur unité.

**Lecture de LR-07.** Présenter, pour chaque profil, un exemple où la convention accompagne un gain, un où elle accompagne une perte et les égalités disponibles. Rechercher au même départ ce qui change dans les constructions et les aides. Un bénéfice de score sans variation de ces gestes demeure visible.

**Limite.** Une table sans convention peut se coordonner par déduction. Une convention peut aussi induire un comportement inadapté. Ce protocole mesure la différence entre politiques, sans établir l’absence de coordination vécue. Pour les équipes mixtes, appliquer le contraste de 2.14.

### 2.11 · Exposition, construction et contre-exemple

Construire une ligne pour toute paire `(partie, Tuile active)`, même si la Tuile ne change jamais d’état. Grouper par cercle, difficulté, Présage, profil et taille. Compter aussi les deux Tuiles de chaque lien ensemble pour repérer les liens sans construction, sans jugement sur leur inertie.

#### Deux sens à conserver pour LR-05

1. **Mise en jeu attestée.** Un tour valide dans `tuiles_construites_tour`, une entrée identifiée par les opérations, ou une photo `EN_JEU`, `AU_SAC` ou `ENRACINEE` prouve un passage par le jeu, selon les règles. Garder la source de preuve. Une photo indique « au plus tard au tour t ». Elle ne date pas la première construction.
2. **Construction ordinaire attestée.** Une opération explicite de construction ordinaire ayant cette Tuile pour cible, distinguée de l’effet de #23. À part, isoler les entrées par #23. Une source #23 ne signifie pas que #23 est la Tuile construite. Un identifiant de Présage n’est pas une construction de sa jumelle.

Pour chaque sens, coder `oui / non / inconnu`. « Non » exige une source exhaustive pour la définition choisie, par exemple un registre complet des entrées en jeu ou des événements de construction ordinaire. Ne jamais le conclure de photographies seules. Une Tuile peut être construite, retirée et reconstruite. Ne pas traiter la valeur unique du dictionnaire comme la liste de ses constructions. Signaler les contradictions entre sources.

**Calcul.** Soient `E` expositions, `b` parties avec preuve, `z` absences certaines, `u=E−b−z`. Si E est nul, écrire « non exposée ». Sinon, publier `b/E` à `(b+u)/E` comme bornes de la fréquence sur ce lot, avec `b/(b+z)` si défini, et la liste des cercles et graines concernés. Pour chaque date certaine, rapporter les premières constructions au nombre de parties encore en cours sans construction antérieure connue à ce tour. Les dates incertaines sont comptées à part.

> **Formulation autorisée**  
> Si `E>0`, `b=0` et `u=0`, écrire « aucune construction observée dans les expositions vérifiées ». Si `b>0`, produire le premier témoin reproductible dans l’ordre de 4.1. Si `u>0`, quantifier le manque. Le cas universel « jamais par personne » n’est pas établi par une campagne finie.

Un témoin dans une branche possible démontre une possibilité dans ce cadre, pas une fréquence naturelle. Conserver les témoins forcés séparément. N’utiliser aucun bras muet pour déclarer une Carte délaissée.

### 2.12 · Valeur collective et souvenir d’une Carte

Pour une Carte c active au départ, constituer les triplets appariés `A = active`, `K = muette_connue`, `I = muette_a_l_insu`. Vérifier présence de c et invariance du cercle, du Présage, du niveau, du profil et des graines. Le texte neutralisé est celui du protocole. Ne pas supposer que le coût, la Repousse ou la jumelle disparaissent. Si leur traitement varie, consigner le périmètre et limiter l’interprétation au contraste effectivement fourni.

| Contraste signé, en Arbres | Question posée |
|---|---|
| `V = Y_A − Y_K` | Que rapporte la disponibilité du texte quand les politiques peuvent s’y adapter ? |
| `F = Y_A − Y_I` | Que change le texte à poses identiques dans la sonde à l’insu ? |
| `R = Y_I − Y_K` | Quel écart accompagne le changement d’information et de comportement quand le texte est neutralisé ? |

Vérifier `V = F + R` par triplet. Répéter pour Y/M, C et T. Un contraste de scores n’épuise pas la valeur stratégique. Le résidu R peut inclure des interactions. N’appeler F « à poses identiques » que si cette garantie est fournie et compatible avec les traces. Comparer les poses définitives décodables sur le préfixe commun. Si elles divergent, publier « à l’insu, poses divergentes » et ne pas certifier l’isolation. Distinguer fin précoce et absence de données.

**Population.** Inclure toutes les expositions initiales appariées, même sans construction. La sélection sur les seules constructions du bras actif est une vue descriptive supplémentaire. Pour chaque Carte, donner distribution des différences, moyenne, incertitude, signes, résultats par taille, liens et jumelle tirée ou non. Comparer deux Cartes sur leurs cercles communs par `V_c−V_d` à départ identique, en gardant la référence active commune. Sinon décrire les populations séparément.

#### CAR-1.d, une recherche dans chaque cercle

Ouvrir une fiche pour chacun des 197 cercles, déclinée par difficulté. Pour chaque Carte présente, juxtaposer fréquence de construction vérifiée, rejeux où un investissement identifié change la suite et scènes à raconter. Une demande est liée à cette Carte seulement si la cible de l’investissement est explicite. Choisir les exemples positifs, négatifs et à score égal selon 4.1. Les occurrences de construction, d’usage et de souvenir ont des dénominateurs différents.

La question « au moins une » reste à vérifier par cercle auprès des joueurs et de l’auteur, qui qualifient la rareté et le souvenir. Une case sans essai humain reste ouverte. **Aucune note de puissance, de portée, de nouveauté ou de twist.** Aucun plafond, barème de pénalité ou ordre de correction n’est déduit des ablations.

### 2.13 · La prédiction sous paravent

CAR-4 porte sur la validité d’une information. Pour chaque tour, tenter de suivre **une même pièce** depuis l’Écoute jusqu’à son sort. Conserver séparément ce qui était connu, la première transformation observable et sa conséquence. Ne produire aucun indice de sévérité des effets de Carte.

#### Chaîne de preuve à trois états

| Étape | Condition nécessaire et conséquence |
|---|---|
| 1 · Secret | Identifier le piocheur et le jeton sans ambiguïté, par exemple par type et secteur. Séparer les informations publiques, notamment #30 actif à l’Écoute pour E et I. Exclure le Patron. |
| 2 · Engagement | Relever la case issue du dé effectivement gardé, si attestée, et l’information disponible à la dernière pose. Pour les Oiseaux, tenir compte d’un ajustement final. Une case lue après transformation n’établit pas le dé initial. |
| 3 · Ouverture | Retrouver la même pièce à l’ouverture puis les déplacements, échanges, attractions ou Oublis explicitement reliés. Dater l’intervention relativement à la révélation et au traitement de la case. |
| 4 · Assaut | Relever la case de traitement, le devenir de l’Avance et le sort du jeton. Garder les étapes intermédiaires, même si la case d’origine est rétablie. |

**Algorithme.** Clé locale `(partie, tour, type_machine, secteur_machine)` si unique. Parcourir les opérations ordonnées, garder les index de preuve. Tenir un état `(case_connue, case_courante, sort)`. N’attribuer un changement à une source que si le détail identifie la cible et la transformation. Une opération avec deux jetons ne permet pas de choisir arbitrairement l’un d’eux.

- **Transformation établie** si une proposition précise, par exemple « jeton J affecté à la case c », est attestée à l’engagement puis remplacée pendant la résolution. Afficher l’avant, l’après, l’auteur de la décision s’il est connu et la phase. Distinguer changement d’affectation, neutralisation et changement du seul dommage.
- **Stabilité documentée** seulement pour la proposition suivie et une chaîne complète. La fin inchangée n’efface pas une modification intermédiaire.
- **Indéterminé** si secret, cible, ordre ou dé final manque. Une décision #05, #12 ou #24 seule ne démontre aucun changement de cette pièce.

Reste à demander au joueur ce qu’il tenait pour acquis et à l’auteur quelles transformations rendent cette information caduque. Un jeton Oublié peut précisément réaliser le plan anticipé. Les chaînes de Cartes sont admises.

### 2.14 · Distinguer secteur, Peuple et table

Pour chaque Peuple p présent au siège i, utiliser les valeurs de fin **avant** Repousse. Analyser `11−Aᵢ`, `11−Aᵢ−Sᵢ`, `Sᵢ`, premier tour rasé observé et `1[Aᵢ+Sᵢ=0]`. Ne pas répartir les conversions collectives entre Peuples. Le score de table n’est jamais attribué en entier à chaque siège comme sa contribution personnelle.

#### Comparaisons au sein des mêmes parties

Pour une mesure sectorielle x, calculer `xᵢ − Σⱼ≠ᵢ xⱼ/(N−1)`. Pour deux Peuples présents, donner aussi `xᵢ−xⱼ`. Grouper les écarts par N, niveau, paire de voisins, cercle et Présage, puis profil. Montrer les co-présences et l’étendue entre cercles. Un secteur davantage touché peut correspondre à un investissement utile au collectif. Aucun écart tolérable n’est fixé.

| Dimension | Calcul et limite |
|---|---|
| Singularité | Pour chaque siège, ventiler ses demandes par contexte, source et porteur, en nombres et parts de ses demandes. Joindre gestes de Peuple attribuables et aides documentées. Zéro demande donne des parts indéfinies. |
| Influence | Pour chaque siège, distribution des étendues de scores et des différences de suites de 2.9. Montrer la couverture par contexte et les sièges sans sonde. Ne pas additionner des gains incompatibles. |
| Complémentarité | Lister les paires de Peuples qui participent ensemble à une construction attestée. Dénominateur de fréquence par paire, parties où les deux sont présents et où le codage est complet. |
| Taille | Par niveau et profil, comparer Y/N, Y/M, bornes de LR-O1, chemins de décisions, écarts sectoriels et profils d’influence. La durée et les combinaisons peuvent varier. |

**Mixité.** Si le protocole change uniquement le contrôleur du siège i, calculer `Y_mixte−Y_référence` à départ apparié, puis comparer ces écarts pour i et j quand les deux substitutions isolées sont disponibles. Si deux substitutions et la double existent, l’interaction locale est `Y_ij−Y_i−Y_j+Y_base`, avec les quatre mêmes départs. Elle caractérise des contrôleurs dans cette composition. Sans ces bras, rester au contraste d’équipes observé.

Changer de Peuple peut modifier voisins, Cartes et Présages éligibles. Ni une corrélation de présence ni la substitution d’un bot n’identifie une valeur intrinsèque du Peuple. Plaisir, envie de l’essayer et sentiment de peser exigent les essais humains.

### 2.15 · Les « Jamais » et leurs contre-exemples

#### LR-03 · Une façon de jouer partout supérieure

Les familles sont des politiques candidates, jamais des stratégies humaines identifiées. Décrire leurs comportements par un tuple de nombres par tour commun, sans agrégation en note. Inclure poses propres, alliées, sur Tuile, constructions, Tenir et enracinements, pour les composantes documentées. Deux tuples identiques n’établissent pas l’identité des intentions.

Pour deux politiques a et b, calculer dans chaque cellule `g = (cercle, difficulté, Présage)` la moyenne appariée `d_g(a,b)` de `Y_a−Y_b`. Sur les cellules communes, écrire les ensembles de signes et donner les cellules minimale et maximale avec incertitude. Chercher pour chaque a si, face à chaque b disponible, tous les `d_g` sont non négatifs et si au moins un est positif pour chaque adversaire. Signaler les égalités et la couverture exacte. Répéter, plus strictement, avec les signes par paire de graines.

Un changement de signe est un contre-exemple à l’ordre observé sur ce support. Une supériorité uniforme de bot reste une piste. Vérifier si ses gestes changent avec les Cartes et si une autre famille obtient le même résultat par d’autres choix. Les politiques disponibles ne permettent pas d’imposer une même stratégie sur toutes les configurations.

#### LR-04 · Deux textes incompatibles

Extraire les traces d’incohérences vérifiables en 2.2 et les interactions concernant la même cible, si elles sont décodables. Fournir l’ordre, les sources et les états. Par exemple, soumettre à une table le traitement d’une Tuile mise en jeu par #23 dont le rang d’Ouverture est déjà passé. La scène est une question de test. L’ordre choisi par le code ne prouve ni contradiction ni accord des lecteurs. Une partie terminée ne renseigne pas sur les abandons non journalisés.

#### LR-09 · Un coup du sort

Pour chaque partie, réunir les tours maximisant L et D en 2.5. Si les pertes sont attribuées sans double compte, relever la plus grande perte par résolution de machine, sa part de la perte totale d’Arbres si positive et les autres événements du tour. Ne pas additionner une Percée et sa Coupe rase pour les mêmes palets. Un choc comptable concentré n’est pas encore un tirage causal.

Comparer les branches disponibles avant et après le choc, avec les informations alors accessibles. Fournir les alternatives qui changent la suite. Les K avenirs peuvent modifier plusieurs tirages. Aucun des trois protocoles ne remplace un seul hasard en maintenant tout le reste constant. Même une forte perte sans recours trouvé laisse la causalité unique indéterminée. LR-05 et LR-06 sont traités en 2.11 et 4.2.

### 2.16 · Une partie, plusieurs motifs

Stocker une ligne d’incident par partie et par intention. Pour LR-O1, conserver une table de vérité par motif, avec une seule référence de partie pour les trois prédicats. Voici une ligne fictive calculée à partir du cas de 4.4. `P1` est un identifiant local de démonstration. Dans une campagne, l’index du rapport relie chaque identifiant à la clé complète de 2.2.

```json
{
  "partie": "P1",
  "intention": "LR-O1",
  "niveau_preuve": "fait",
  "references": ["result.tour_fin", "result.score_final",
                 "meta.n_players"],
  "valeurs": {"T": 4, "Y": 42, "M": 44},
  "motifs": {"avant_t5": true, "sous_15": false, "sur_95": true},
  "au_moins_un_motif_chiffre": true,
  "elimination": null,
  "passivite_durable": null,
  "motif_nd": {
    "elimination": "Statut de joueur absent du journal",
    "passivite_durable": "Utilité et vécu à examiner"
  }
}
```

**Réduction.** Pour chacune des trois clés m, sélectionner les lignes du groupe dont `motifs[m]` est un booléen. La somme des vrais donne le numérateur et le nombre de lignes sélectionnées donne le dénominateur. Procéder de même pour l’union calculée selon 2.4. Les intersections correspondent aux combinaisons exactes de motifs vrais sur les lignes entièrement connues. Garder les combinaisons partielles dans une table distincte.

**Test de dédoublonnage.** Pour cet exemple, la partie alimente deux numérateurs et une seule fois l’union. Si le score devient non certifiable, les deux motifs de score passent à `null`. Le tour 4 suffit toujours à établir l’union. Si le tour était 5 dans ce second cas, l’union serait inconnue.

**Toutes les scènes.** Employer `fait` pour les observations exactes, `signal` pour les interprétations limitées et `humain` pour les questions d’essai. Scinder une observation et son interprétation en deux enregistrements reliés par leur référence. Aucune valeur de preuve ne correspond à une décision de publication ou de rejet.

### 2.17 · Cas de recette avant branchement

Les exemples ci-dessous sont **synthétiques**. Exécuter ce bloc avec les fonctions de 2.3 et 2.4. Il vérifie les bornes entières et la pondération théorique, sans requérir le moteur.

```python
from fractions import Fraction
from itertools import permutations

attendu = {3: (4,32), 4: (6,42), 5: (8,53), 6: (9,63)}
for n, (bas, haut) in attendu.items():
    for y in range(11*n+1):
        for t in range(1,8):
            assert faits_lr_o1(n,t,y) == dict(
                avant_t5=t<=4, sous_15=y<=bas, sur_95=y>=haut)
cercles = [p for n in range(3,7) for p in permutations("MROHEI", n)
           if p[0]==min(p) and p[1]<p[-1]]
E = [actives(p) & (eveil | sommeil) for p in cercles]
assert (len(E), E.count(set()), sum(map(len,E))) == (197,3,576)
assert 2*sum(max(1,len(e)) for e in E) == 1158
assert all(sum(i in actives(p) for p in cercles)==64
           for i in range(1,31))
assert sum(Fraction(len(e & sommeil), len(e)) for e in E if e
           )/len(E) == Fraction(314,985)
```

| Entrée de contrôle | Résultat requis |
|---|---|
| 4 joueurs, T4, A=39, S=3, B=5, C=3 | Y=42. Deux motifs LR-O1 sur une partie. Deux symboles non convertis. |
| Même situation, Y annoncé à 41 | Compte incohérent. T reste testable si fiable. |
| T7, triomphe compatible | Terme et Présage au terme. Aucun arrêt avant T7. |
| T6, projection absente | Garder la fin officielle. Écart de projection indisponible. |
| Secteur rasé, choix au dernier tour | Longueur terminale sans demande nulle. Aucune élimination déduite. |
| Aucun événement attribuable, photos seules | Ne pas remplir la construction ordinaire par zéro. |
| Options à scores (25,29) et (29,25) | Différence moyenne nulle, absolue moyenne de 4, inversion selon l’avenir. |
| Deux options de même score, menu futur distinct | Conserver le signal d’ouverture de possibilités. |
| Trio A=27, K=25, I=28 | V=2, F=−1, R=3. La décomposition reste signée. |
| Bras manquant, option ou graine non alignée | Contraste incomplet signalé. Aucune paire artificielle. |

## 3. Familles de joueurs et incertitude

### 3.1 · Comparer les mêmes départs

**Cellule de base.** Conserver N, niveau, cercle, profil et, selon la question, Présage, Peuple, voisins, Carte et tour. Pour les agrégats, publier à la fois comptes bruts et estimations équilibrées avec leur population. Les comparaisons entre tailles utilisent des rapports ou des Arbres par joueur. Toujours montrer les deux difficultés séparément.

#### Pondération explicite

- **Naturel.** À profil et niveau fixés, chaque cercle observé du domaine visé pèse autant. Dans un cercle, chaque `scenario_seed` pèse autant, puis chaque répétition distincte de `bot_seed` à scénario fixé. Le Présage tiré fait partie du scénario. Si le catalogue est incomplet, nommer les absents et limiter la population aux présents.
- **Forcé.** Dans chaque cercle donner le même poids à chacun des `m_c = max(1, |E(c)|)` départs du cercle, y compris le nul s’il est seul. Répartir ensuite par scénario et graine de bot. Pour une moyenne sur C cercles complets, chaque ligne pèse `1/(C × m_c × n_scénarios × n_bots_du_scénario)`. Ne pas redistribuer silencieusement le poids d’un Présage manquant. Afficher la vue complète sur les cercles complets et la vue partielle à part.
- **Sous-groupes.** Pour une fréquence conditionnelle, restreindre puis renormaliser les poids de la population de référence. Pour une vue par taille à taille équipondérée, publier séparément la moyenne des quatre vues si elles sont toutes couvertes. La vue principale à cercles égaux conserve les 20, 45, 72 et 60 cercles. Aucune de ces pondérations ne prétend représenter les ventes ou la fréquentation réelle.

#### Calculs reproductibles

Pour chaque variable x, donner effectif valide, manquants, minimum, quantiles 10, 25, 50, 75 et 90 %, maximum et moyenne. Renvoyer aussi l’histogramme entier de Y et T. Pour `wᵢ>0`, `F(x)=Σ wᵢ 1[xᵢ≤x] / Σ wᵢ`. Le quantile d’ordre p est la plus petite valeur observée telle que F ≥ p. Rang relatif de x, `F(x)−0,5 × poids(xᵢ=x)/Σwᵢ`. Aucune interpolation. Les quantiles résument, sans filtrer les scènes.

Pour les taux d’événements, donner `Σ wᵢ nombreᵢ / Σ wᵢ expositionsᵢ` et l’unité. Un taux par occasion diffère d’une moyenne des taux par partie. Si le dénominateur est nul, rendre `ND`. Pour plusieurs sondes par partie, partager son poids entre les demandes examinées du contexte. Puis partager entre les paires d’options si nécessaire. Donner la couverture des demandes éligibles.

**Écarts appariés.** Calculer d’abord chaque différence dans une paire, puis sa distribution, jamais la différence brute des quantiles pour représenter le quantile des différences. Les trois signes se lisent séparément. Pour les comparaisons aux bornes, conserver les fractions exactes avec `fractions.Fraction`. Un champ inconnu est retiré du calcul qui l’utilise, avec son poids manquant publié avant renormalisation.

### 3.2 · Les familles sur un terrain commun

| Série | Lectures permises | Erreur à éviter |
|---|---|---|
| B3_ATTENTIF | Comparer les deux conventions du barème analytique. | Prendre ses priorités pour celles de l’auteur. |
| B4_EXPERT | Refaire les mêmes contrastes avec recherche locale. | Déduire de son nom une expertise humaine ou une vue à long terme. |
| B6_ROLLOUT | Afficher ×1, ×2, ×4 et leurs écarts appariés successifs, avec inversions éventuelles. | Compter trois votes ou présumer l’optimalité du dernier budget. |
| B1_DEBUTANT | Situer les chemins suivis par le témoin débutant. | Assimiler ses erreurs à celles d’une première table réelle. |
| B0_ALEATOIRE | Donner un témoin des issues accessibles sous cette politique. | En faire une norme de difficulté ou une preuve de hasard pur. |

#### Clé d’appariement

Former un index sur `(plan, cercle, peuples_ordonnés, N, niveau, actives_triées, Présage, famille, seuil, scenario_seed, bot_seed, profil)`. Retirer seulement les dimensions que le protocole fait varier. Pour une comparaison de Présages enlever aussi famille et seuil. Pour les deux difficultés, conserver le même cercle, Présage et profil, et contrôler les différences de mise en place prévues. Donner l’écart **Difficile moins Normal** en Arbres et en part.

Apparier un à un sur l’intersection des clés, annoncer les deux effectifs initiaux, paires complètes et exclus de chaque côté. En cas de répétitions non alignées de `bot_seed`, comparer d’abord les moyennes par scénario commun sous un libellé distinct, si leurs plans de répétition sont comparables. Un tirage naturel de Présage qui diffère interdit une paire stricte de profils. Ne pas substituer une graine voisine.

**Taille et présence.** Des cercles de tailles différentes ne sont jamais la même table. Si le plan fournit des graines communes, comparer au sein de chaque graine la moyenne sur les cercles de chaque taille à même niveau et profil, éventuellement restreinte au même Peuple, à la même Carte ou au même Présage. Utiliser un ensemble fixe de cercles par taille pour ces paires. Publier la composition. Sinon, séparer les distributions non appariées.

**Trois vues.** Conserver le support propre de chaque profil, les paires pour chaque comparaison et l’intersection commune des profils effectivement comparés. Un constat qui disparaît sur l’intersection peut tenir au plan. Aucun manque de couverture ne devient une absence d’effet. Une graine partagée ne garantit pas les mêmes tirages après divergence des états du sac.

### 3.3 · Combien de confiance accorder à un écart ?

Les cercles du catalogue constituent un domaine fini. Pour le décrire, les garder fixes. L’incertitude de simulation vient des graines et des suites tirées. Les choix suivants sont des conventions de calcul affichées, modifiables sans changer les intentions d’auteur.

#### Rééchantillonner par scénarios complets

1. Définir les groupes indépendants au niveau des `scenario_seed`. Une graine réutilisée sur plusieurs cercles, difficultés, familles ou bras doit y garder la même multiplicité. Inclure ses répétitions de bot, ses sièges et tous ses tours. Ne jamais tirer chaque ligne d’opération comme une partie indépendante.
2. Sur un plan rectangulaire de G graines communes, tirer G graines avec remise. Pour des ensembles indépendants disjoints, tirer dans chacun. Si les ensembles se recouvrent partiellement, stratifier les graines par ensemble exact de cellules couvertes et rééchantillonner les graines de même couverture ensemble. Conserver les strates fixes sans réplication et les signaler.
3. Recalculer le contraste complet et ses poids à chaque tirage, en gardant les bras ensemble. Utiliser `random.Random(graine)`, clés et strates triées, `choices(..., k=G)` et le nombre de tirages demandé. Conserver graine, version Python, nombre demandé et nombre exploitable. Une division impossible reste manquante.
4. Afficher, à titre descriptif, les quantiles 2,5 et 97,5 % des estimations valides. Une plage traversant zéro montre des directions compatibles dans ce calcul. Une plage d’un seul côté ne désigne ni un défaut ni une importance ludique. Pour un seul bloc indépendant, ne pas annoncer de précision empirique.

**Zéro observation.** Un rééchantillonnage de zéros ne prouve rien sur l’impossibilité. Afficher plutôt 0 sur l’exposition totale et le nombre de graines distinctes. Si les G blocs sont indépendants, de même plan et de même loi, une borne supérieure unilatérale indicative à 95 % est `1−0,05^(1/G)` pour la probabilité qu’un **bloc** contienne au moins un cas. Elle ne s’applique pas à chaque partie d’un bloc. Sans ces conditions, omettre la borne.

**Rejeux.** À état fixé, tirer les index k communs à tous les bras pour décrire la variation entre avenirs. Pour plusieurs décisions d’une campagne, rééchantillonner les scénarios d’origine avec leurs branches. Présenter séparément la variation dans l’état et entre états. Une sélection ciblée de scènes ne permet pas une fréquence dans toute la campagne.

Les plages sont ponctuelles. Conserver la liste complète des comparaisons. Vérifier les constats repérés parmi de nombreux cercles sur de nouvelles graines du même protocole si disponibles. À défaut, mentionner « exploratoire ».

### 3.4 · Distinguer règle, politique et incertitude

Pour chaque question, construire une ligne par profil, jamais une moyenne de familles. Donner les signes sur les mêmes départs, les écarts observés et leurs plages, les départs exclus et les cas qui vont dans l’autre sens. Une conclusion sur les joueurs humains exige un essai du support concerné.

| Fait rencontré | Explication à éprouver | Vérification discriminante |
|---|---|---|
| Invariant de décompte violé | Saisie, schéma ou exécution à contrôler. | Refaire le calcul à partir des vecteurs. Isoler la première divergence. Aucune conclusion de conception. |
| Un profil utilise peu une Carte | Politique peu sensible à ses occasions, ou occasions absentes. | Même cercle et mêmes graines, rechercher un témoin ailleurs. Examiner une branche de construction puis l’ablation. |
| Le signal change avec le budget B6 | Sensibilité à la recherche, à la variance ou au choix des suites. | Comparer ×2−×1 et ×4−×2 sur les mêmes graines. Vérifier les changements de geste. |
| Les familles vont dans le même sens | Mécanisme partagé plausible, biais du moteur également possible. | Localiser l’étape commune. Chercher une branche qui rompt la chaîne et confronter la règle au geste. |
| Les effets s’inversent selon le Peuple ou la taille | Interaction de composition ou d’éligibilité. | Détailler les cercles, voisins et Présages. Répéter sur le support commun disponible. |
| Un seul siège ne choisit plus | Main contrainte, choix forcés, effet de politique ou capacité réellement réduite. | Rejouer en amont et observer le même siège après changement de politique, puis avec un humain. |

#### Quand le mot « règle » est-il justifié ?

Une implication démontrable des règles fournies peut être nommée. Ainsi, à 4 joueurs sans Présage, l’absence d’arrêt anticipé est structurelle. Une récurrence entre bots ne suffit pas. Même une ablation appariée n’identifie que l’effet du traitement pour les états et politiques sondés. Une alternative réalisable peut contredire une impossibilité prétendue, sans garantir qu’un humain la verrait.

**Formulation attendue.** « Observé chez [profils], sur [départs]. Chez [autres], [inverse / égalité / non couvert]. La branche [référence] modifie [fait]. Reste à vérifier [cause précise]. » Séparer la fréquence de l’ampleur et conserver aussi le témoin isolé. VER-1.c, VER-3.d et LR-O6 restent ouverts.

## 4. Rapport éditorial et micro-essais

### 4.1 · Le rapport que reçoit l’auteur

**Première page.** « Combien d’Arbres restent debout, quels choix ont changé la suite et quelles scènes méritent une vérification ? » Une phrase par constat. Afficher « non observé sur ce lot », « non mesuré » ou « à tester » chaque fois que nécessaire. Les détails et les références restent accessibles dans les fiches suivantes.

| Ordre | Contenu visible |
|---|---|
| 1 · Périmètre | Cercles couverts sur 197, difficultés, familles et graines, journaux inutilisables, présence des sondes. Séparer naturel et forcé. |
| 2 · Arbres | Par taille et niveau, score médian, intervalle central, extrêmes et part due aux conversions en nombre d’Arbres. Joindre les trois formes de fin et les deux lectures de TOU-3. |
| 3 · Lignes rouges | Franchissements factuels de LR-O1 avec dénominateurs et intersections. Puis « Jamais » à instruire, scènes exceptionnelles et points sans mesure directe. |
| 4 · Choix | Une décision qui change le score et une qui change la suite à score égal, si présentes. Ajouter un cas contradictoire et ce qui était visible au moment du choix. |
| 5 · Arbitrages | Pour chacun des douze ARB de 1.5, afficher les faits des deux côtés, la priorité exacte, la limite de preuve et l’essai proposé. En l’absence de conflit, l’indiquer. |
| 6 · Essais | Une scène reproductible, une consigne neutre et un fait à relever pour chaque support. Les observations humaines ne sont jamais inventées par le lecteur. |

#### Dictionnaire de sortie sérialisable en JSON

```python
{"version": "1.0", "plan": {}, "couverture": [], "anomalies": [],
 "mesures": [], "incidents": [], "arbitrages": [], "essais": []}
```

Le format d’un incident figure en 2.16. Chaque mesure contient `id`, `intentions`, `niveau_preuve`, `groupe`, `unite`, `population`, `numerateur`, `denominateur`, `n_valides`, `n_manquants`, `valeur`, `distribution`, `plage`, `motif_nd`, `temoins`, `contre_exemples` et `limite`. Les valeurs sont des nombres, tableaux, objets ou `null`. Interdire NaN. Conserver les effectifs entiers à côté des parts pondérées.

**Reproductibilité.** Chaque témoin pointe vers la clé de 2.2, le siège, le tour et les index de listes utiles. Pour un contraste signé choisir par signe le plus grand écart absolu, puis pour les égalités un cas à suites différentes si disponible. Pour un incident logique choisir le premier par clé. Départager par ordre lexicographique du JSON canonique des références (clés triées, UTF-8). Étiqueter les extrêmes comme tels. Garder tous les incidents dans les données.

### 4.2 · Micro-essais autour d’une table

Recruter des groupes motivés par un jeu expert et disposant du temps indiqué en PRO-2. Rejouer une scène avec ses seules informations visibles, puis une scène comparable qui la contredit si elle existe. Le journal peut ne pas suffire à restaurer les mains et secrets. Dans ce cas, préparer une situation analogue légale et la nommer comme telle. Poser les questions individuellement après la décision, avant de raconter le diagnostic.

| Scène et moment | Question à poser | Observation à conserver |
|---|---|---|
| Avant le choix des Peuples · LR-06 | « Lesquels aimeriez-vous jouer aujourd’hui ? Et à la prochaine partie ? » | Réponses indépendantes avant attribution, Peuples offerts et raisons. Refaire après expérience. Un refus collectif local ne prouve aucune préférence universelle. |
| Pendant la Pose puis après ouverture · CAR-4 | « Qu’aviez-vous tenu pour acquis ? À quel geste votre lecture a-t-elle changé ? » | Prédiction privée consignée avant révélation, fait connu, hypothèse, transformation et projet encore possible. |
| Derniers tours d’un siège · LR-01, LR-O1 | « Que pouviez-vous encore changer pour la table ? » | Options citées, action tentée, effet compris, moment éventuel de décrochage et retour possible. |
| Interprétation litigieuse · LR-04 | « Que feriez-vous maintenant ? Sur quels passages vous appuyez-vous ? » | Deux lectures indépendantes, textes montrés, point d’accord ou impossibilité de poursuivre sans arbitrage. |
| Après une perte concentrée · LR-09 | « À quel moment auriez-vous pu faire autrement ? Que saviez-vous alors ? » | Distinguer réponse disponible à l’époque, reconstruction après coup et hasard identifié. |
| Avant puis après Repousse · VIC-3.c, LR-08 | « Combien d’Arbres prévoyez-vous ? Qu’est-ce qui explique l’écart ? » | Prévision, conversions attendues, différence constatée, cause spontanément citée. |
| Au rangement · CAR-1.d, PEU-1, ZL-10 | « Quel moment raconteriez-vous ? Qu’avez-vous compris d’un autre joueur sans parler ? Que voudriez-vous retenter ? » | Récit spontané avant de nommer une Carte, expérience du Peuple, plaisir, auteur du choix et rôle des partenaires. |

**Pour COO-3.** Noter qui suggère après l’ouverture, qui tranche et si le Protecteur peut expliquer sa décision. Demander ensuite à chacun comment il a vécu l’intervention. La condition d’acceptabilité appartient à l’auteur.

**Pour la rareté.** Conserver par cercle les Cartes citées, les occasions de les voir et le jugement explicite de la table. Une Carte absente du récit ne reçoit aucune note négative automatique.

### 4.3 · Micro-essais sur Board Game Arena

Les mêmes points de décision peuvent préparer deux essais indépendants. Conserver le mode de jeu dans chaque fiche. Aucune messagerie de négociation. Recueillir les réponses hors jeu ou individuellement, sans transmettre d’information aux autres avant la fin de la fenêtre.

#### En direct

| Situation | Consigne et observation |
|---|---|
| Seconde vague avec confirmation | Faire jouer sans commentaire. Demander ensuite « Qu’avez-vous lu dans les poses ? Quel indice vous a fait maintenir ou déplacer votre pion ? » Séparer indice vu, intention supposée et effet réel. |
| Deux effets successifs à l’Ouverture | Demander au Protecteur et à un autre joueur de retracer la même séquence. Noter ce que chacun a vu, ce qu’il attribue à la règle ou à la Carte et ce qu’il a dû rouvrir. |
| Fin de partie | Avant le décompte, demander ce qui est encore incertain. Après celui-ci, demander d’où viennent les Arbres récupérés. Comparer les explications à celles de la table physique. |

#### En différé

Choisir une interruption individuelle attestée telle que Tenir, une intervention sur une Tuile, puis une reprise en fenêtre simultanée. Laisser le participant reprendre dans les conditions ordinaires de l’essai, sans rappel oral. Relever séparément l’affichage disponible, les gestes de consultation, le temps observé et ce que le joueur peut expliquer.

| Moment | Question neutre | Ce que le journal laisse ouvert |
|---|---|---|
| À la reprise | « Où en est l’Assaut ? Qui attend quoi ? » | Compréhension de la phase, de la dernière transformation et du joueur attendu. |
| Avant de décider | « Quelles suites envisagez-vous si vous faites l’un ou l’autre choix ? » | Valeur perçue d’une demande isolée, liens avec la prochaine Pose. |
| Au retour suivant | « Qu’est devenu votre choix précédent ? Qu’avez-vous dû retrouver ? » | Continuité du récit, visibilité de l’effet et lisibilité de l’historique. |
| Après la partie | « Quel moment collectif avez-vous identifié à distance ? » | Communication silencieuse et sentiment de construction commune. |

**Fiche à remplir hors lecteur.** Support, référence de scène, rôle, informations visibles, phrase exacte du participant, gestes observés, explication concurrente et décision laissée à l’auteur. Ne pas injecter ces notes dans le calcul des fréquences simulées. Si une automatisation est envisagée, confronter le choix humain conservé et l’attente documentée avec ARB-05.

### 4.4 · Exemple de restitution à l’auteur

**Exercice de présentation uniquement.** Les données ci-dessous sont inventées pour vérifier les calculs et les formulations. Elles ne décrivent aucune campagne et ne sont pas un diagnostic d’Amazonia.

#### Une fin précoce et un décompte élevé sur la même partie

> **42 Arbres sur 44 après la Repousse.** Dans ce cas fictif à quatre joueurs, il en restait 39 debout et 3 sous forme de Souches. Trois des cinq symboles ont pu convertir une Souche. Deux palets avaient disparu.
>
> La partie s’est arrêtée au tour 4. Elle franchit donc deux repères de LR-O1, la date et la part d’Arbres sauvés. Il s’agit d’une seule partie. Pour juger de la répétition de ce cas, il manque une campagne de référence.

| Ce qu’on peut dire | Ce qui reste à établir |
|---|---|
| Si la continuation donne 38 Arbres à T7, l’arrêt a conservé 4 Arbres de plus dans cette comparaison. | La table avait-elle préparé cette fin ? Connaissait-elle l’effet de sa dernière décision ? |
| Le Protecteur dont le secteur est endommagé reçoit encore une demande en Dernière Accalmie, si la trace le confirme. | Cette demande lui a-t-elle permis d’infléchir la suite ? Comment a-t-il vécu les tours précédents ? |

#### Deux autres essais indépendants

**Une moyenne égale peut cacher un choix.** Sur deux avenirs fictifs, la première option conserve 25 puis 29 Arbres, la seconde 29 puis 25. Les deux donnent 27 en moyenne. Dans chaque avenir, le choix change pourtant le score de quatre Arbres. Demander au joueur sur quel indice il pouvait s’appuyer. Ne rien conclure sur l’agrément de l’incertitude.

**Une Carte jamais vue en construction ordinaire.** Si une seule entrée est établie par la Cheffe et qu’aucune construction par des bâtisseurs n’est enregistrée dans un registre exhaustif, publier les deux constats côte à côte. La première trace réfute l’absence de mise en jeu dans ce lot. Elle laisse ouverte la question de l’investissement ordinaire.

#### Ce qui doit rester visible en bas de page

- Le profil, les départs comparés, les graines et les cas manquants figurent avec chaque constat réel.
- Une question sans observation conserve la mention « à vérifier ». Le lecteur ne rend aucun verdict automatique sur la version.
- Le dernier mot du rapport revient à une scène que l’auteur peut remettre sur la table, avec le choix à refaire et l’information disponible à cet instant.
