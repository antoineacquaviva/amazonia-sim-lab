# Journal des décisions — Remaniement du candidat (31 décembre 2026)

Ce journal sépare deux choses : ce que l'auteur a décidé en séance, et les hypothèses prises à l'écriture du code, sans l'interrompre, **à valider après coup**. Tout est écrit en options de `GameConfig` éteintes par défaut (`docs/REGLES_V1_CANDIDAT_MOTEUR.md`, section 5) : le candidat scellé n'a pas bougé.

Origine : les mesures de `docs/RAPPORT_MARCHE3BIS_ROUTINES_EXTERNES.md` (une recette automatique à 74,2 % d'Arbres sauvés, contre 61,5 % pour `B3_ATTENTIF`), puis une séance de travail avec l'auteur les 30 et 31 décembre 2026.

## 1. Décisions de l'auteur

| N° | Décision | Option |
| --- | --- | --- |
| 1 | La règle **Tenir coûte que coûte** est supprimée. | `tenir_coute_que_coute=False` |
| 2 | Deux *Présages* par partie : un d'Éveil et un de Sommeil, tirés parmi ceux qui sont possibles. Le premier accompli arrête la partie. Chacun garde sa Jumelle. La cible de 15 à 35 % de fins anticipées vaut pour les deux réunis. | `deux_presages=True` |
| 3 | L'Éveil a deux compteurs : les Parades, et les palets retirés des plateaux, posés sur la Carte *Présage*. Il faut atteindre les deux Seuils. Second Seuil à essayer autour de 2 à 2,5 palets par joueur. | `eveil_seuil_palets` |
| 4 | Essai sans coups d'éclat : un cran par Parade et par Oubli, comparé au jeu avec. | `coups_d_eclat=False` |
| 5 | La Harpie féroce : une seule proie par tour, toujours sur toute la table. | `harpie_une_proie=True` |
| 6 | Le Piège sur demande : les Reptiles ne le tendent que sur une parcelle où se tient un Défenseur du Peuple du secteur. | `piege_sur_demande=True` |

L'auteur a aussi autorisé, explicitement, la modification directe des fichiers de bots, y compris `bots/famille3.py` et `bots/valuation.py`, marqués intangibles dans la seule mission des automates.

## 2. Hypothèses prises à l'écriture — à valider

### Tenir (décision 1)
- **H1.1.** Rien d'autre ne change : sans Tenir, plus aucun Défenseur n'est couché, donc le redressement à l'Ouverture devient sans objet.

### Deux Présages (décision 2)
- **H2.1.** Les deux tirages sont indépendants l'un de l'autre et du sac, chacun sur son propre flux dérivé de la graine de scénario.
- **H2.2.** Une carte nommée par `central_card_override` s'impose dans sa famille ; l'autre famille reste tirée au sort. Les plans « naturel » et « forcé » des campagnes fonctionnent donc sans changement.
- **H2.3.** Si les deux *Présages* s'accomplissent au même Assaut, l'issue annoncée est celle de l'Éveil.
- **H2.4.** Le cran offert par une Jumelle Enracinée vaut pour son seul *Présage*. Pour l'Éveil, il porte sur la piste des Parades, pas sur les palets.
- **H2.5.** Sur les 3 tables sans aucun *Présage* possible, rien ne change.

### Éveil à deux compteurs (décision 3)
- **H3.1.** Un palet compte quand il quitte un plateau : Arbre arraché par un Bulldozer, Souche retirée, Coupe rase, effet de Carte. Un Arbre devenu Souche reste sur son plateau et ne compte pas.
- **H3.2.** Le compteur ne redescend jamais, même si une Repousse remet des Arbres.
- **H3.3.** Il est relevé à la fin de l'Assaut, au moment où l'arrêt est vérifié.
- **H3.4.** Le Seuil de palets est le même pour les six *Présages* d'Éveil et ne dépend que du nombre de joueurs. Valeurs essayées : `6 / 8 / 10 / 12` (2 par joueur) et `8 / 10 / 13 / 15` (2,5 par joueur, arrondi au-dessus), comme convenu en séance.
- **H3.6. Balayage élargi.** Un premier regard local sur le jeu remanié (394 parties, toutes options allumées) montre que la forêt s'y use plus vite qu'en séance : environ 2,4 palets par joueur dès la fin du tour 4 pour `B3_ATTENTIF`, 3,8 à la fin du tour 6. À 2 ou 2,5 palets par joueur, le second compteur ne retarde donc plus l'arrêt jusqu'aux tours 5 et 6. La campagne essaie aussi `11 / 14 / 18 / 21` (3,5 par joueur) et `12 / 16 / 20 / 24` (4 par joueur).
- **H3.5.** Le Sommeil garde un seul compteur.

### Sans coups d'éclat (décision 4)
- **H4.1.** Les Seuils scellés ne sont pas retouchés par l'option. Sans Tenir ni coups d'éclat, `B3_ATTENTIF` ne les atteint plus (premier regard local : aucune fin anticipée). La campagne joue donc aussi une **grille provisoire**, passée en mémoire, jamais écrite au contrat : Seuils d'Éveil à 40 % et Seuils de Sommeil à 30 % de la grille scellée, arrondis au-dessus. Éveil : `#01` 4/4/6/6, `#03` 5/6/6/6, `#05` 3/5/6/6, `#13` 5/6/7/7, `#14` 4/5/6/7, `#15` 5/6/7/7. Sommeil : `#19` 3/4/4/4, `#20` 2/3/3/4, `#29` 3/3/4/4. Ce n'est qu'un point de départ pour le réglage.
- **H4.2. Second tour de sondage.** La grille provisoire s'est révélée trop basse pour les bots à recherche : à 4 palets par joueur, `B6_ROLLOUT` y finit 28,7 % de ses parties avant le Tour 5. Sans attendre l'auteur, huit tirs de plus ont été joués, toujours à 4 palets par joueur : les Seuils scellés ramenés à 80 % puis à 60 % (arrondis au-dessus, carte par carte), et la grille à 60 % avec une seule famille active, l'autre neutralisée par un Seuil de 99. Ces grilles sont passées en mémoire, jamais écrites au contrat. Ce sont des sondages, pas un étalonnage.

### La Harpie (décision 5)
- **H5.1.** Un second Défenseur posé sur la Harpie reste légal et sans effet.

### Le Piège sur demande (décision 6)
- **H6.1.** La condition porte sur la parcelle visée au moment de tendre, que le Piège vienne de la réserve ou soit déplacé. Un Piège posé reste en place quand le Défenseur s'en va.
- **H6.2.** Dans le secteur des Reptiles, le Défenseur requis est l'un des leurs. La condition d'origine demeure : les Reptiles ont au moins un Défenseur debout en forêt.
- **H6.3.** Les Défenseurs mis de côté à l'Ouverture (surplus d'une Carte) ne comptent pas : ils ne sont sur aucune parcelle.
- **H6.4.** Les Cartes qui posent ou échangent un Piège et le Piège de départ gardent leurs règles.

## 3. Bots et recettes

- Adaptations des bots : `docs/JOURNAL_DES_BOTS.md`, essai 14.
- Trois recettes de contrôle, une par règle exposée à un exploit (`bots/routines_externes.py`) : `C_HARPIE_SOLO`, `C_SACRIFICE_LISIERE`, `C_APPEL_PIEGE`.

## 4. Résultats

- Campagne 1, 22 tirs, 205 640 parties : `docs/RAPPORT_REMANIEMENT_CAMPAGNE_1.md`.

## 5. Ce qui n'est pas fait

- Aucune grille de Seuils n'est étalonnée carte par carte ni taille par taille. L'instrument `marche2-candidat` ne rend pas encore le détail par taille de table ; il faudra le lui ajouter avant un réglage fin.
- Aucun Seuil n'est scellé. `contracts/fin_alternative_v1.json` n'a pas bougé.
- Le livret de règles et la feuille de route ne sont pas mis à jour : ils le seront après validation des résultats par l'auteur.

## 6. Second remaniement — la protection du Gardien (31 décembre 2026, après la campagne 1)

### 6.1 Décisions de l'auteur

| N° | Décision | Option |
| --- | --- | --- |
| 7 | L'Éveil à deux compteurs (palets retirés) est écarté, et les coups d'éclat avec lui : ils ne sont plus rejoués. | `eveil_seuil_palets=None`, `coups_d_eclat=False` |
| 8 | **Sous la protection du Gardien.** Chaque Gardien bâti a un emplacement pour un Défenseur. Le Défenseur y est retenu un tour, reçoit un marqueur « protégé » au Ménage, puis compte double à sa sortie en forêt. Le Gardien garde son pouvoir. C'est la mécanique de base, jouable sans *Présage*. | `protection_gardien=True` |
| 9 | Le *Présage* d'Éveil, mode avancé : chaque Défenseur protégé présent dans une Parade réussie avance le compteur d'un cran. | `eveil_compte="PROTEGES"` |
| 10 | Variante à mesurer : chaque Insecte présent dans une Parade réussie avance aussi le compteur d'un cran. | `eveil_insectes=True` |
| 11 | Réponses au questionnaire : le Défenseur marqué **peut rester** sur son Gardien ; **tout Peuple** peut se poser sur tout Gardien bâti ; en **première ou seconde vague** ; **un cran par protégé et par Insecte** d'une même Parade. | — |
| 12 | Les *Présages* restent jumelés à leur Carte (pas de *Présage* générique). Le « grand soir » est mis de côté, hors campagne. | — |
| 13 | Campagne 2 : la protection seule, le Sommeil à 60 % et à 70 % des Seuils scellés. | — |

### 6.2 Hypothèses prises à l'écriture — à valider

- **H8.1. Le marqueur ne bouge qu'au Ménage.** Il est posé sur le Défenseur qui a passé un Ménage sur l'emplacement, et rendu au Ménage du tour où ce Défenseur est sorti, qu'il ait combattu ou non.
- **H8.2. Deux Combats le même tour.** Tant qu'il porte son marqueur, un protégé compte double à chaque Combat de sa parcelle, et chaque Parade réussie donne son cran. Deux machines arrêtées sur la même parcelle par le même protégé font donc deux crans.
- **H8.3. Sortie.** En première vague le protégé sort chez lui, comme toute pose de première vague ; en seconde vague il sort où il veut, mais seulement si son joueur n'a plus de pion en main (un pion en main se pose d'abord). « Rester » est toujours permis.
- **H8.4. Emplacement libéré.** Un autre Défenseur peut s'y poser à la vague suivante, pas dans la même vague.
- **H8.5. Deux pions sur un emplacement.** Le premier Peuple dans l'ordre universel le garde ; l'autre a perdu sa pose pour le tour et récupère son pion au Ménage.
- **H8.6. Le Duel** ne se pose qu'avec un Défenseur venu de la main, pas avec un protégé qui sort.
- **H8.7. Gardien parti au sac** : on ne peut pas s'y poser ; un Défenseur déjà dessus y reste et garde ses droits. **Gardien retourné « À construire »** : son Défenseur rentre en main au Ménage, sans marqueur.
- **H8.8. Compte double** : `+1 Défense` par protégé présent sur la parcelle, en plus de sa présence ; rien d'autre ne change (Duel, Insectes, Piège sur demande).
- **H9.1. Seuils du compteur.** Passés en mémoire, jamais écrits au contrat : « joueurs moins un » (`2 / 3 / 4 / 5`), « joueurs » (`3 / 4 / 5 / 6`) et « joueurs plus un » (`4 / 5 / 6 / 7`), les mêmes pour les six *Présages* d'Éveil.
- **H9.2. Le cran de la Jumelle Enracinée** reste acquis, comme dans le candidat scellé.
- **H10.1. Variante Insectes** : tout Insecte présent dans la Parade compte, y compris ceux que la Termitière maintient sur sa parcelle.
- **H11.1. Le cran de la Jumelle Enracinée, mis en question.** Pendant l'écriture, l'auteur a dit craindre d'avoir gardé « une règle qui alourdit et qui n'est peut-être pas utile ». Une option `jumelle_cran` permet de jouer sans ce cran offert ; la campagne 2 la mesure en variante, pour l'Éveil et le Sommeil ensemble. Par défaut, rien ne change.

### 6.3 Bots et recettes

- Adaptations des bots : `docs/JOURNAL_DES_BOTS.md`, essai 15.
- Recettes de contrôle (`bots/routines_externes.py`) : `C_PROTEGE_CYCLE` (protection à la chaîne), `C_PROTEGE_LIBRE` (seuls les pions sans cible) et leur témoin `C_BATISSEUR_GARDIENS` (mêmes Gardiens bâtis, aucune protection).

### 6.4 Résultats

- Campagne 2, 26 tirs `tir-rem3b-*`, 232 024 parties : `docs/RAPPORT_REMANIEMENT_CAMPAGNE_2.md`.
- Un premier jet de 26 tirs (`tir-rem3-*`) est écarté : le joueur par anticipation n'y jouait pas la protection. Il a été corrigé (`docs/JOURNAL_DES_BOTS.md`, essai 15) et tous les tirs ont été rejoués.

### 6.5 Après la campagne 2 — le marqueur gardé et le Seuil fixe

Décision de l'auteur (31 décembre 2026, après lecture de la campagne 2) :

| N° | Décision | Option |
| --- | --- | --- |
| 14 | Mesurer un marqueur **gardé jusqu'à la prochaine Parade réussie**, au lieu d'un marqueur rendu au Ménage. | `marqueur_jusqu_a_parade=True` |
| 15 | Mesurer un **Seuil d'Éveil fixe**, le même à toutes les tailles de table (2 crans, puis 3). | `presage_seuils_override` |

Hypothèses prises à l'écriture — à valider :
- **H14.1. Le marqueur suit le joueur, pas le pion.** Au Ménage, le Défenseur rentre en main et son joueur détient un marqueur ; il le joue ensuite avec le Défenseur de son choix. À deux Défenseurs par joueur, la différence avec « le pion garde son marqueur » ne se voit que si le pion marqué part sur une Carte.
- **H14.2. Deux marqueurs au plus par joueur**, un par Défenseur.
- **H14.3. Un marqueur par pose**, sans le Duel.
- **H14.4. Le marqueur part à la première Parade réussie de sa parcelle**, même si elle aurait tenu sans lui, et donne alors son cran. Un marqueur vaut donc exactement un cran ; l'hypothèse H8.2 (deux crans pour deux Combats) ne s'applique plus à la variante.
- **H14.5. Un marqueur posé qui n'a pas paré** (Percée, ou aucun Combat) reste à son joueur.
- **H14.6. L'emplacement se libère au Ménage**, puisque le Défenseur rentre en main ; « rester sur le Gardien » n'existe plus dans la variante.
- **H15.1. Le cran de la Jumelle Enracinée reste actif** dans ces mesures : avec un Seuil de 2, une Jumelle Enracinée ramène l'Éveil à 1 cran.

Résultats :
- Campagne 3, 18 tirs `tir-rem4b-*`, 160 632 parties : `docs/RAPPORT_REMANIEMENT_CAMPAGNE_3.md`.
- Un premier jet de 18 tirs (`tir-rem4-*`) est écarté : le joueur par anticipation n'envoyait pas son protégé quand il ne manquait qu'un point à sa Parade. Il a été corrigé (`docs/JOURNAL_DES_BOTS.md`, essai 15) et tous les tirs ont été rejoués. Le même défaut touchait la campagne 2 : un erratum figure en tête de son rapport.

### 6.6 Ce qui n'est pas fait

- Aucun Seuil n'est scellé ; `contracts/fin_alternative_v1.json` n'a pas bougé.
- Le « grand soir » n'est pas écrit dans le moteur : il n'a été joué qu'en sonde locale.
- Le livret et la feuille de route ne sont pas mis à jour.

## 7. Séance orale du 31 décembre 2026, après la campagne 3 — le jeton spécial

Rien de cette section n'est écrit dans le moteur. L'auteur a demandé d'attendre son « go » avant tout test de campagne.

### 7.1 Ce que l'auteur a dit

| N° | Décision ou intention | État |
| --- | --- | --- |
| 16 | **Le jeton spécial remplace le marqueur.** Un Défenseur posé sur l'emplacement d'un Gardien bâti y reste en consigne ; son joueur prend à la place un jeton spécial qui vaut 2 en forêt. | décidé |
| 17 | Le jeton ne sert **qu'en forêt** : ni chantier, ni Carte, ni infiltration. Il porte la couleur de son Peuple : **2 jetons par Peuple**. | décidé |
| 18 | **Toute Carte peut contredire la règle générale**, si son texte le dit. | décidé |
| 19 | Essayer la limite de 2 crans par joueur : après sa Parade, le jeton reste sur la Carte *Présage*. À comparer au jeton qui retourne en réserve. | à tester |
| 20 | Panel de Cartes à exceptions : l'Atèle, le Toucan toco, l'Anaconda vert et le Rêve de la Guerrière accueillent et déploient le jeton ; sur la parcelle de la Termitière-Cathédrale, le jeton donne son cran et revient en main. | convient a priori, à reprendre |

Ces décisions remplacent H14.1 (le marqueur suit le joueur) et H14.6 (l'emplacement se libère au Ménage).

### 7.2 Hypothèses formulées en séance — à valider

- **H16.1.** L'échange se fait en fin de tour : le Défenseur passe un tour sur le Gardien.
- **H16.2.** Après une Parade réussie avec le jeton : 1 cran, et le Défenseur en consigne revient en main. Le Gardien peut protéger à nouveau.
- **H16.3.** Sans Parade réussie, le jeton revient en main et se rejoue.
- **H16.4.** Le pouvoir du Gardien continue de marcher pendant la consigne.
- **H16.5.** Non tranché : le jeton avec le Duel ; deux jetons dans la même Parade (proposition : deux crans).

### 7.3 Sonde locale

`docs/SONDE_JETON_SPECIAL.md` : méthode, chiffres et code de la sonde. Aucune campagne lancée.

## 8. Séance du 1er janvier 2027 — le mini-plateau des fins anticipées

Écrit dans le moteur le 1er janvier 2027, sur le « go » de l'auteur, en options éteintes par défaut, sur la branche `feat/mini-plateau-fins-anticipees` (`docs/REGLES_V1_CANDIDAT_MOTEUR.md`, section 7). Deux campagnes ont suivi le même jour : `docs/CAMPAGNE_MINI_PLATEAU.md`, puis `docs/CAMPAGNE_2_MINI_PLATEAU.md`, qui corrige trois conclusions de la première.

### 8.1 Ce qui a conduit à cette règle

Trois sondes locales, détaillées dans `docs/SONDE_MINI_PLATEAU.md` :
- le Sommeil ne résistait pas à une recette bâtie sur les Rêves (91 % de fins, 78 % d'Arbres sauvés, Seuils à 70 %) ;
- l'Éveil par le jeton restait ouvert à une course aux Gardiens et aux jetons ;
- une maquette du mini-plateau, jouée par-dessus le moteur, a ramené ces recettes sous le meilleur joueur simulé ou à son niveau, sans aucune fin avant le Tour 5.

### 8.2 Décisions de l'auteur

| N° | Décision | Option |
| --- | --- | --- |
| 21 | Les *Présages*, leurs Jumelles et le cran de la Jumelle sont **mis de côté** pendant l'essai. Deux fins anticipées : le Sommeil du Patron s'il y a un Peuple onirique à la table (Humains, Entités), l'Éveil de la Forêt s'il y a un Peuple d'animaux sauvages (Mammifères, Reptiles, Oiseaux). Un seul Peuple suffit, les Insectes n'ouvrent rien. Provisoire : à reprendre avec les Cartes *Présages*. | `mini_plateau` |
| 22 | Les fins anticipées sont un **mode avancé** greffé sur le jeu, qui se joue sans elles. | — |
| 23 | Un **mini-plateau** à emplacements : une zone pleine marque un Seuil atteint, et on n'y pose que des éléments qui existent dans le jeu de base. | `zone_*` |
| 24 | **Zone A** : tout palet qui quitte un secteur, Arbre ou Souche, y est posé ; si elle est pleine, il va dans la boîte. Un Arbre abattu en Souche ne compte pas. | `zone_a` |
| 25 | **À la fin de l'Assaut**, si A n'est pas pleine : un Arbre dans B, ou, si B est pleine, un Arbre dans chaque zone de fin ouverte, mêlé aux jetons ou aux pions ; il vient de la boîte s'il le faut. On vide A. | `zone_b` |
| 26 | **Fin anticipée** quand B est pleine et qu'une zone de fin est pleine, vérifiée à la fin de l'Assaut. Décompte final habituel, avec la Repousse. | — |
| 27 | **Jeton spécial** : celui qui réussit une Parade va dans la zone Éveil, dès le début de la partie ; toute Parade compte, même si elle tenait sans lui ; plusieurs jetons le même tour se posent tous ; zone pleine, il va dans la boîte. Sans fins anticipées, il est défaussé pour de bon : deux coups doubles par Peuple et par partie. | `jeton_special`, `jetons_par_peuple` |
| 28 | Détails du jeton : le joueur le prend à la fin du tour où son Défenseur s'est posé sur le Gardien ; le jeton se pose seul, chez soi en première vague, partout en seconde ; après une Parade réussie le Défenseur en consigne revient à la fin du tour ; le pouvoir du Gardien continue ; pas de Duel avec le jeton. | — |
| 29 | Un jeton qui ne pare pas est **repris en main** ; le jeton **à usage unique**, défaussé dès qu'il est engagé, est gardé en variante. | `jeton_usage_unique` |
| 30 | **Pions Oubli** posés sur les cases de la Piste des Tactiques : un seul pion par Oubli, et toutes les machines de la case sont Oubliées ; case vide, plus d'Oubli ; un Rêve servi sur une case vide glisse sans Oublier ; les Cartes qui Oublient prennent un pion sur la case du jeton visé (a priori) ; la case 6 n'a plus de règle à part. Le pion retiré va dans la zone Sommeil, ou dans la boîte. | `pions_oubli`, `zone_sommeil` |
| 31 | **Tous les chiffres sont des leviers à tester**, y compris la taille de A, que rien ne fixe au nombre de joueurs. | — |
| 32 | Les cinq Cartes à exceptions (décision 20) restent hors des premiers tests. | — |
| 33 | **Les jetons appartiennent au Gardien** : chaque Carte Gardien apporte ses **deux** jetons, que n'importe quel joueur peut venir prendre en y mettant un Défenseur en consigne. Les deux jetons par Peuple sont gardés en variante. | `jeton_reserve`, `jetons_par_gardien` |

### 8.2 bis Le « go » de la seconde campagne (17 h 26)

L'auteur a demandé un plan pour explorer la règle, tous ses réglages et tous les leviers, puis une nouvelle campagne avec les joueurs et les recettes les mieux adaptés. Il l'a validé « sans aucune réserve ». Ce « go » a été lu comme couvrant les six étapes, de la mesure de la menace à la confirmation sur des parties neuves ; le choix du réglage lui revient.

Critères de réussite, fixés avant de voir les chiffres :

| N° | Critère | Cible |
| --- | --- | --- |
| C1 | Meilleur joueur, fins anticipées | 15 à 35 % |
| C2 | Fins avant le Tour 5 | aucune |
| C3 | Table qui vise une fin dès le Tour 1 | jusqu'à une fois sur deux, « du moment que ça ne les amène pas à faire du jeu contre nature » |
| C4 | Viser une fin sans l'obtenir | 2 points d'Arbres perdus au plus, fins coupées |
| C5 | Recettes automatiques | sous le meilleur joueur en Arbres sauvés |
| C6 | Fins à 6 joueurs contre 3 joueurs | du simple au double au plus |

### 8.3 Hypothèses prises à l'écriture — à valider

- **H34.1. Oubli par deux Peuples différents** (`oubli_deux_peuples`, mis à l'essai sur une question de l'auteur) : deux Défenseurs du même Peuple font glisser le Rêve de deux cases sans Oublier, et aucun pion n'est retiré. L'exception de `#29` *L'Aïeule d'Écorce* (un Défenseur et le Tambour) est gardée. Les Cartes qui Oublient ne sont pas touchées. La campagne n'y voit aucun intérêt : l'option peut être abandonnée.
- **H27.1. Un jeton porte le nom de son Gardien.** Le jeton pris sur un Gardien est lié au Défenseur qui y attend : c'est ce Défenseur qui revient quand ce jeton quitte le jeu.
- **H27.2. Le jeton n'est pas un Défenseur.** Il n'accompagne pas le Duel (un Duel resté seul avec un jeton vaut 0), ne compte pas pour le Piège sur demande ni pour Tenir, et ne fait aucune action d'Accalmie (S'infiltrer, Enraciner, Tendre un Piège).
- **H27.3. Le jeton n'est jamais obligatoire.** Un joueur qui n'a plus que des jetons en main peut passer. Avec un Défenseur en main, il doit poser, le Défenseur ou le jeton.
- **H27.4. Un jeton qui a paré défend encore sa parcelle jusqu'au Ménage**, contre une seconde machine du même Assaut. Il n'est compté qu'une fois.
- **H27.5. Parcelle vidée.** Le jeton qui s'y trouvait est traité au Ménage comme les autres : repris, ou défaussé avec la variante.
- **H27.6. Gardien retourné « À construire »** : son Défenseur revient au Ménage, et son jeton non joué retourne sur la Carte (dans la variante, à la réserve du Peuple). **Gardien parti au sac** : le Défenseur en consigne y reste.
- **H27.7. Pas de consigne sans jeton en réserve**, en comptant les consignes posées le même tour.
- **H33.1. Un jeton à la fois par Carte Gardien.** L'emplacement de consigne est unique : le second jeton d'une Carte ne se prend qu'après le départ du premier (Parade réussie, ou défausse avec la variante).
- **H33.2. Carte vidée de ses deux jetons** : plus de consigne possible sur elle ; son pouvoir continue.
- **H33.3. Un même joueur peut tenir des jetons de plusieurs Gardiens**, et prendre les deux jetons d'une même Carte l'un après l'autre : rien ne limite un Peuple, c'est le nombre de Gardiens bâtis qui borne la table.
- **H27.8. Deux Peuples sur le même emplacement dans la même vague** : règle H8.5, inchangée.
- **H27.9. Compatibilité avec les *Présages*.** Sans mini-plateau et avec `eveil_compte="PROTEGES"`, chaque jeton qui pare avance le *Présage* d'Éveil d'un cran.
- **H30.1. Un Rêve servi sur une case sans machine ne retire aucun pion.**
- **H30.2. Cartes qui Oublient.** Les jetons Machine dont la case n'a plus de pion ne sont pas proposés ; si aucun ne reste, la Carte n'Oublie rien.
- **H30.3. Un pion posé en case 6 y permet l'Oubli**, puisque la case n'a plus de règle à part.
- **H25.1. Le tour où B se remplit ne donne rien aux zones de fin** : elles ne reçoivent un Arbre qu'à partir du bon tour suivant.
- **H25.2. Zone de fin pleine** : l'Arbre en trop reste dans la boîte.
- **H26.1. Les deux zones de fin pleines au même Assaut** : l'issue annoncée est l'Éveil.
- **H21.1. Une zone de fin de taille 0 ferme cette fin**, pour mesurer l'autre seule.
- **H21.2. Avec le mini-plateau, aucun *Présage* n'est tiré**, même si la configuration en nomme un.
- **H31.1. Réglages par défaut provisoires**, issus des sondes : A égale au nombre de joueurs, B de 5, zone Éveil de 2, zone Sommeil de 5. La disposition des pions Oubli n'a pas de défaut : elle se donne (essais locaux avec un pion sur chacune des cases 1 à 5).

### 8.4 Ce qui n'est pas fait

- **Le critère C4 n'est pas tenu pour l'Éveil** au réglage recommandé : le viser sans l'obtenir coûte 3,0 ± 0,6 points d'Arbres au meilleur joueur, pour 2 au plus. Les cinq autres critères sont tenus.
- **Le réglage des zones A et B n'a pas été choisi** : les jauges les remplacent (section 9). La seconde campagne recommande une zone A de 4, une zone B de 5, une zone Éveil de 2 et une zone Sommeil de 5 à toutes les tables, avec un pion Oubli sur chacune des cases 1 à 5. Les valeurs par défaut du moteur n'ont pas bougé.
- **La dépense des pions ralentie en début de partie** n'est pas écrite : la règle était à choisir avec l'auteur, et la zone A de 4 suffit à tenir la recette de Rêves.
- Les cinq Cartes à exceptions ne sont pas écrites.
- Le livret n'est pas mis à jour.
- Le registre des mesures n'est pas touché : aucune équivalence n'est déclarée pour cette branche (`AGENTS.md`, section 5). Options éteintes, les 653 parties témoins sont identiques.
- **Une limite de zone A par tour** (`zone_a_par_tour`, essai du 2 janvier 2027, `docs/ESSAI_LIMITE_PAR_TOUR.md`) passe de peu la barre fixée d'avance. Elle n'est pas adoptée : l'auteur a proposé entre-temps une architecture à jauges, à l'étude.
- **Les jauges** (`jauge_max`, `docs/ESSAI_JAUGES.md`), proposées par l'auteur le 2 janvier 2027, remplacent la zone B. Décidé : les Arbres sauvés comptent sur les deux jauges. Essai concluant, sauf pour la table attentive qui vise l'Éveil. Retenues comme base de travail provisoire (section 9, décision 34).
- **Un maximum par tour sur les jauges** (`docs/ESSAI_JAUGES_PAR_TOUR.md`, 2 janvier 2027) : gain modeste, dû surtout au jeton porté à 4 marqueurs. Non retenu pour l'instant ; le mini-plateau garde la possibilité d'un maximum différent à chaque tour (section 9, décision 35).

## 9. Décisions du 2 janvier 2027 — jauges, mini-plateau et Présages

L'auteur a pris ces décisions dans une autre discussion, consacrée à la conception, et les a apportées ici à 15 h 54. **Rien n'est écrit dans le moteur ni dans les bots, et aucun test n'est lancé** : les options citées existaient déjà, et restent éteintes par défaut.

### 9.1 Décisions de l'auteur

| N° | Décision | Dans le moteur |
| --- | --- | --- |
| 34 | **Base de travail provisoire** des jauges : 4 palets perdus au maximum à chaque tour, un jeton spécial vaut 3 marqueurs, un pion Oubli 2, jauge Éveil de 22, jauge Sommeil de 25. On **n'affine plus ces nombres** : ils seront réglés quand les *Présages* et certaines Cartes auront leurs nouveaux effets. | `jauge_max`, `poids_jeton`, `poids_pion`, `zone_eveil`, `zone_sommeil` : jouables, défauts inchangés |
| 35 | **Mini-plateau à 6 rangées**, une par tour (Tours 1 à 6). Une rangée a autant d'emplacements que le maximum de palets du tour, ce qui garde la possibilité d'un maximum différent à chaque tour. Chaque emplacement porte d'avance un petit pion Arbre sauvé par fin ouverte. Un palet perdu recouvre un emplacement. À la fin de l'Assaut, les pions encore visibles vont sur leur jauge. | Même calcul que `jauge_max` ; c'est le geste sur table qui est décidé |
| 36 | **Les jauges se remplissent avec les pièces du jeu, selon leur largeur** : Arbre sauvé 1 case, pion Oubli 2 cases, jeton spécial 3 cases. Ce que donnerait la Jumelle Enracinée est **à l'étude**. | Poids déjà jouables ; Jumelle non écrite |
| 37 | **Les fins sont ouvertes par les *Présages***, et non par la seule présence des Peuples. À la mise en place, on tire un *Présage* d'Éveil et un de Sommeil parmi ceux dont la Jumelle est sur la table. Chacun ouvre sa fin et aide à remplir sa jauge. Deux *Présages* spéciaux serviront aux trois tables qui n'en ont aucun. Remplace la décision 21. | Non écrit : `mini_plateau` ne tire aucun *Présage* et ouvre les fins selon les Peuples |
| 38 | **Épargner un pion Oubli** : un Rêve servi par deux Défenseurs peut épargner le pion Oubli de sa case. Son Protecteur l'annonce à la fin de l'Ouverture, avant l'Assaut. Les machines agissent alors normalement, le pion reste, et le Rêve glisse quand même. | Non écrit |
| 39 | **Onze Cartes seront remodelées** : #02 le Jaguar, #04 la Harpie féroce, #07 le Tapir, #10 la Matamata, #11 l'Ara rouge, #14 le Téju, #15 le Colibri, #19 la Ruche des Mélipones, #20 les Jardins des Coupe-Feuilles, #22 le Rêve de l'Activiste, #29 l'Aïeule d'Écorce. Leurs effets et ceux des *Présages* se conçoivent dans l'autre discussion, avec l'aide de plusieurs IA. L'auteur les apportera quand ils seront prêts à être testés. | Non écrit |
| 40 | **Les tables à une seule fin sont voulues.** Sur 197 tables, 49 n'ouvrent que l'Éveil et 7 que le Sommeil : le déséquilibre entre les deux fins est assumé. Les deux *Présages* spéciaux ne servent qu'aux 3 tables qui n'ouvriraient aucune fin. | Non écrit |
| 41 | **Les cinq Cartes à exceptions pour le jeton** (décision 20 : l'Atèle, le Toucan toco, l'Anaconda vert, le Rêve de la Guerrière, la Termitière-Cathédrale) sont **mises en réserve**. On y reviendra si les nouveaux effets n'apportent pas assez à l'Éveil. | Non écrit |

Le même jour, l'auteur a aussi changé le **statut des fins anticipées** : elles font partie du jeu, pensé comme un tout avec elles. Un mode initiation-découverte permet de jouer sans elles, sans être optimisé en priorité. Cela remplace la décision 22 (« mode avancé »).

Les décisions 40 et 41 ont été prises à 16 h 22. Depuis, la conception et la tenue du dépôt se font dans une seule et même discussion.

### 9.2 Point laissé ouvert

Relevé à l'inscription, **non tranché** (les deux autres points ouverts sont devenus les décisions 40 et 41) :

- **La base de travail a été mesurée avec des fins ouvertes par les Peuples**, sans *Présage*, et jamais en mode Difficile. Ses résultats (`docs/ESSAI_JAUGES.md`) ne vaudront plus tels quels une fois les décisions 37 à 39 écrites.

### 9.3 Décisions de la soirée du 2 janvier 2027 — les effets à tester

Les onze *Présages* et les onze Cartes ont été conçus à partir de trois études, réunies dans une proposition que l'auteur a acceptée comme **sélection à tester**. Rien n'est adopté : les nombres et les textes attendent les mesures. Écrit dans le moteur le soir même, éteint par défaut (`docs/REGLES_V1_CANDIDAT_MOTEUR.md`, section 8).

| N° | Décision | Dans le moteur |
| --- | --- | --- |
| 42 | **La sélection à tester** : un effet pour chacun des neuf *Présages* jumelés, deux *Présages* spéciaux (L'Alliance des Deux Mondes, Le Patron s'endort), un nouveau texte pour chacune des onze Cartes de la décision 39. | `presages_effets`, `cartes_remodelees` |
| 43 | **Loi confirmée par l'auteur** : aucun Arbre ne repousse avant le Décompte. Pollinisation et le Tapir sont écrits pour la respecter. | Tests dédiés |
| 44 | **Aucune messagerie sur BGA.** Le jeu doit se jouer sans un mot écrit : aucun effet retenu ne demande de se concerter en dehors des gestes visibles. | Le Tapir : son joueur décide seul, l'ordre des Peuples départage |
| 45 | **Choix par défaut acceptés** : une fin fermée garde ses jetons et ses pions, sans jauge ; la Jumelle Enracinée ne va pas sur la jauge ; l'Alliance demande trois pions pour 3 marqueurs ; jauges de 22 et 25 au départ ; deux jetons dans la même Parade donnent un seul bonus. | Oui |
| 46 | **Accord de l'auteur à 20 h 57** pour préparer la première campagne. Il verra un petit essai avant la grande campagne. | — |

### 9.4 Flous levés en écrivant les règles (hypothèses de codage, à relire par l'auteur)

- **H42.1.** Un jeton spécial n'est compté, et ne donne un bonus, qu'à sa première Parade du tour.
- **H42.2. Reflux** : un marqueur par pas réellement Reculé pendant l'Assaut, quelle qu'en soit la cause.
- **H42.3. Perchoir** : à la première Parade de la case, tous les jetons perchés vont sur la jauge ; 2 marqueurs par Parade suivante de cette case.
- **H42.4. Fosse** : le jeton posé sur le Piège ne doit pas avoir déjà paré ce tour.
- **H42.5. Berceuse** : une fois par tour. On regarde la machine là où elle se trouve au moment de l'Oubli.
- **H42.6. Rêve Lucide** : une machine arrêtée par un Anneau ou un Piège n'est pas « parée ».
- **H42.7. Patron** : son dé est le premier dé de celui qui le pioche. Endormi, il rapporte 2 marqueurs pour le pion et 3 pour lui.
- **H42.8. Tapir** : un Bulldozer qui ne trouve que la Souche gardée ne retire rien.
- **H42.9. Colibri** : le décalage est refusé s'il n'y a pas d'Insecte à poser ou à rendre.
- **H42.10.** Les deux *Présages* spéciaux ne sortent qu'aux 3 tables sans aucune Jumelle.
