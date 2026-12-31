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
