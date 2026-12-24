# Catalogue des questions

Les questions que l'on sait poser au simulateur, chacune avec la commande qui y répond. Cette page est la seule liste : `scripts/labo.py catalogue` la lit, et un test joue chaque commande d'essai.

Toutes les commandes se lancent par `uv run python scripts/labo.py …`. Avant de mesurer, regarde si c'est déjà fait : `consulter MOT`. Les durées sont relevées sur deux cœurs avec le bot attentif ; avec le bot expert, compte dix à quinze fois plus, donc un tir (`approfondir`).

Niveaux : 0 consulter, 1 explorer (sans demander), 2 confirmer (en l'annonçant), 3 approfondir par un tir (avec l'accord de l'auteur).

## Les questions

### Que vaut cette règle ou ce réglage ?

- **Commande :** `comparer --variante CLE=VALEUR --bots B3_ATTENTIF`
- **Essai :** `comparer --variante forbid_infiltrer=true --bots B3_ATTENTIF --max-paires 24 --budget-s 0`
- **Niveau :** 1 pour le signe ; 2 avec `--robuste --budget-s 180 --graine 2` à la place de `--bots` ; 3 pour trancher avec le bot expert
- **Durée :** 1 min
- **Unité :** arbres, au score officiel
- **Lire :** l'écart est « variante moins référence ». Le verdict dit si l'effet est établi, négligeable ou indéterminé. `options` liste les 22 réglages.
- **Ne dit pas :** ce que vaudrait une règle que le moteur ne connaît pas. Les bots gardent leurs réflexes du jeu par défaut : sous une règle très différente, ils la jouent mal.
- **Mots :** règle, réglage, option, variante, comparer, interdire, dotation, Tactiques, Repousse

### Que vaut le pouvoir de cette tuile ?

- **Commande :** `tuile "#17" --robuste`
- **Essai :** `tuile "#17" --bots B3_ATTENTIF --max-paires 24 --budget-s 0`
- **Niveau :** 2
- **Durée :** 2 min
- **Unité :** arbres, au score officiel
- **Lire :** jeu normal moins jeu où le pouvoir est éteint, sur les tables qui contiennent la tuile. Regarde « tuile bâtie » : sous 25 %, le chiffre ne dit rien d'elle.
- **Ne dit pas :** la valeur de la tuile pour des joueurs qui la jouent mieux que les bots. Éteindre un pouvoir ne retire pas la tuile : elle se bâtit et repousse encore.
- **Mots :** tuile, pouvoir, Gardien, Rêve, Nid, neutralisée, valeur d'une tuile

### Quelles tuiles sont bâties, lesquelles servent ?

- **Commande :** `examen --bots B3_ATTENTIF`
- **Essai :** `examen --bots B3_ATTENTIF --tuiles "#17" --paires 24 --budget-s 0`
- **Niveau :** 2 ; 3 pour le bot expert
- **Durée :** 2 min
- **Unité :** arbres pour la valeur ; % des parties pour « bâtie »
- **Lire :** une ligne par tuile : part des parties où elle est bâtie, valeur de son pouvoir, diagnostic. Le bilan compte les tuiles par diagnostic.
- **Ne dit pas :** pourquoi une tuile est peu bâtie : jeu, ou bot qui ne sait pas s'en servir. Compare les deux familles de bots.
- **Mots :** examen, état des lieux, 30 tuiles, bâtie, jamais bâtie

### Ces deux tuiles se complètent-elles ?

- **Commande :** `synergies --paire "#02,#06"`
- **Essai :** `synergies --paire "#02,#06" --blocs 16 --budget-s 0`
- **Niveau :** 1 ; 3 pour dépister les 435 paires
- **Durée :** 14 s
- **Unité :** arbres
- **Lire :** les deux pouvoirs ensemble, moins chacun seul. Positif : ils se renforcent. Négatif : l'un fait en partie le travail de l'autre.
- **Ne dit pas :** un dépistage ne se cite pas : seule la confirmation sur tirages neufs compte.
- **Mots :** synergie, redondance, paire, interaction, double emploi, se complètent

### À quoi servent les pions ?

- **Commande :** `usages`
- **Essai :** `usages --usages tambour --blocs 16 --budget-s 0`
- **Niveau :** 1
- **Durée :** 40 s
- **Unité :** % des poses pour la répartition ; arbres pour chaque privation
- **Lire :** d'abord où vont les poses, puis ce que perd la table privée d'un usage. `--usages a,b` choisit les privations, `--peuple` ne prive qu'un Peuple.
- **Ne dit pas :** la valeur d'un usage que le bot joue mal : elle est sous-estimée. Une privation n'est pas une règle : les autres joueurs ne savent pas que le coup manque.
- **Mots :** pions, poses, usage, Tambour, Duel, Piège, entraide, Enracinement, sanctuaire, à quoi sert

### Où se perdent les arbres ?

- **Commande :** `causes`
- **Essai :** `causes --bots B3_ATTENTIF --parties 24 --budget-s 0`
- **Niveau :** 1
- **Durée :** 6 s
- **Unité :** arbres sur 100 au départ ; % des machines piochées
- **Lire :** trois comptes exacts : le devenir de 100 arbres, celui de 100 machines, et les pertes par cause, par rang et par tour. Avec `--variante`, par où une règle gagne ou perd ses arbres.
- **Ne dit pas :** si une Percée était évitable. « Sans défense » compte les pions présents, rien de plus.
- **Mots :** pertes, cause des défaites, Coupe rase, Percée, cœur, machines, où passent les arbres

### Quelle décision compte vraiment ?

- **Commande :** `enjeux`
- **Essai :** `enjeux --blocs 16 --budget-s 0 --joueurs 3`
- **Niveau :** 1
- **Durée :** 30 s
- **Unité :** arbres perdus
- **Lire :** ce que coûte de jouer au hasard chaque type de décision, puis chaque tour. Plus la perte est grande, plus la partie se joue là.
- **Ne dit pas :** si la décision est intéressante à prendre : une décision peut peser lourd et être évidente.
- **Mots :** enjeu, décision, au hasard, 1re pose, 2e pose, Accalmie, tour décisif

### Quelle part revient au hasard ?

- **Commande :** `chance`
- **Essai :** `chance --bots B3_ATTENTIF --tables 16 --pioches 2 --des 2 --joueurs 3,4 --budget-s 0`
- **Niveau :** 2
- **Durée :** 1 min 20
- **Unité :** points de forêt pour la chance ; % pour sa part dans la variance
- **Lire :** de combien le score varie d'une partie à l'autre sur la même table, et d'où cela vient : pioche, dés, rencontre des deux. Entre deux niveaux de bots : l'écart, rapporté à la chance.
- **Ne dit pas :** la part de chance « du jeu » en général : elle dépend des bots comparés. Donne toujours l'échelle avec le chiffre.
- **Mots :** chance, hasard, variance, pioche, dés, aléa

### Ce Peuple pèse-t-il trop ?

- **Commande :** `chance --tables 160 --repliques 1`, puis `apport`
- **Essai :** `apport --blocs 16 --budget-s 0 --joueurs 3`
- **Niveau :** 2
- **Durée :** 3 min 15
- **Unité :** points de forêt pour la présence ; arbres pour l'apport
- **Lire :** `chance` donne le score des tables où le Peuple siège, moins les autres. `apport` donne ce que la table perd quand son siège est mal joué.
- **Ne dit pas :** l'apport dépend des deux bots comparés : rejoue avec `--neutre B2_FAMILIAL` et `--neutre B0_UNIFORME`, et ne garde que ce qui tient dans les trois cas.
- **Mots :** Peuple, poids, équité, Mammifères, Reptiles, Oiseaux, Humains, Entités, Insectes, faible, fort

### Est-ce pareil à 3 et à 6 joueurs ?

- **Commande :** `comparer --variante CLE=VALEUR --bots B3_ATTENTIF --joueurs 3`, puis `--joueurs 6`
- **Essai :** `comparer --variante forbid_infiltrer=true --bots B3_ATTENTIF --joueurs 3 --max-paires 24 --budget-s 0`
- **Niveau :** 1
- **Durée :** 2 min
- **Unité :** arbres : un arbre pèse plus lourd à 3 joueurs (33 arbres) qu'à 6 (66)
- **Lire :** deux mesures séparées, une par taille de table. Compare-les en points de forêt si tu veux un même étalon.
- **Ne dit pas :** l'écart entre les deux tailles n'est établi que si leurs intervalles ne se recouvrent pas.
- **Mots :** joueurs, taille de table, 3 joueurs, 6 joueurs, nombre de joueurs

### Combien de pauses cela ajoute-t-il ?

- **Commande :** `explorer confirmation --pairs 32 --json`, rubrique `pauses_per_turn`
- **Essai :** `explorer confirmation --pairs 1 --json`
- **Niveau :** 1
- **Durée :** 4 s
- **Unité :** pauses BGA par tour officiel
- **Lire :** écart du nombre d'arrêts de synchronisation sur Board Game Arena, sur une table. La campagne donne le même compte sur toutes les tables (`bga_pauses_per_turn`).
- **Ne dit pas :** la durée vécue ni l'agrément : une pause peut être courte ou bienvenue.
- **Mots :** pauses, BGA, clics, synchronisation, manipulations, fluidité

### Que s'est-il passé dans cette partie ?

- **Commande :** `explorer NOM --case 1`
- **Essai :** `explorer infiltration --pairs 1 --case 1`
- **Niveau :** 1
- **Durée :** 1 s
- **Unité :** points de forêt, sur une seule table
- **Lire :** le détail d'une paire de parties : tour par tour, ce qui diffère entre les deux bras. Sert à comprendre un mécanisme ou à trouver un contre-exemple.
- **Ne dit pas :** rien de général : une exploration donne une piste, jamais une conclusion.
- **Mots :** partie, détail, cas, exemple, contre-exemple, mécanisme, comprendre

## Ce que le simulateur ne sait pas mesurer

| Mots | Pourquoi |
| --- | --- |
| plaisir, agréable, amusant, fun, ennuyeux | Le simulateur compte des arbres et des pauses, pas le plaisir. À juger sur table. |
| clarté, clair, lisible, compréhensible, confus | Les bots appliquent une règle sans la lire. La clarté d'un texte se teste avec des joueurs. |
| frustration, frustrant, injuste, punitif | Il mesure une perte, pas ce qu'elle fait ressentir. |
| durée ressentie, longueur, long, rythme, attente | Il compte les pauses BGA et les manipulations, pas le temps vécu. |
| tension, suspense, dramatique | Il donne la part des parties serrées, pas l'émotion. |
| thème, immersion, beauté, illustration | Hors de portée d'un moteur de règles. |
| bluff, parole, négociation, discussion | Les bots ne se parlent pas : le jeu est simulé sans échange entre joueurs. |
