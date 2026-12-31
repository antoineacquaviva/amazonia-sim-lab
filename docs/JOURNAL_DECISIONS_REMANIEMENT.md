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
