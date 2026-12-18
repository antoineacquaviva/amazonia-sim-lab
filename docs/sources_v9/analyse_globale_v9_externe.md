# Analyse globale V9 : « Cœur + 30 tuiles », regard externe

**En bref.** Le jeu est excellent là où il se tait : deux vagues de pose, un Rêve qu'un pion fait avancer et que deux pions font Étouffer, une machine en 4 pas. Il s'alourdit ailleurs : des Gardiens qui questionnent les joueurs entre deux machines, des Rêves qui font la queue derrière la case 6, des tuiles qui corrigent le Cœur au lieu de s'y appuyer. Je propose huit règles resserrées et 21 textes raccourcis, sans pièce nouvelle. En simulation, les arrêts BGA passent de 4,6 à 2,7 par tour, les tuiles perdent 54 % de leurs mots, et le Sommeil, aujourd'hui réservé aux tables où Oiseaux et Entités sont voisins, s'ouvre à toutes celles qui ont un Peuple Onirique.

**D'où viennent les chiffres.** Le jeu scellé est mesuré par votre rapport de vérification, que j'ai reproduit à l'identique dans une copie et complété de compteurs. J'y ai ensuite essayé chaque piste sur les mêmes tables et les mêmes tirages, niveau Normal : en général 2 364 parties par règle, 384 par tuile. Score : part d'Arbres debout en fin de partie ; arrêts : votre BGA/t, compté paravents ouverts. Les bots n'ont pas été réglés pour les nouveaux textes : ces mesures trient les pistes, elles ne remplacent pas une table.

## 1. Diagnostic global

### À sanctuariser
- **Le silence en deux vagues.** La première parle, la seconde répond. Jouer à découvert rapporte 5 points, ne pas lire les pions des autres en coûte 2 : le silence pèse sans écraser.
- **Les tuiles d'une phrase** qui modulent le silence ou prolongent un voisin : Activiste, Chamane, Cheffe, Tisseur, Termitière, Bivouac, Guêpier.
- **L'absence de doctrine dominante.** Cinq équipes spécialisées restent à 1 point de l'équipe équilibrée ; la sixième, qui ne bâtit rien, en perd près de 9.

### Frottements visibles à froid
- Parade et Furtivité tombent en plein Assaut, et 9 Gardiens sur 15 disent « vous pouvez ».
- Quatre tuiles réécrivent Glisser (« en sautant par-dessus… »), trois traînent une clause de repli (« si aucune machine ne l'a déclenché »).
- Deux tuiles vont dans le sac, avec deux procédures dont aucune n'est celle du Défenseur infiltré.
- Perchoir, Tapir couché, parcelle camouflée, dé stocké, pioche annoncée, pollen, mycélium : sept états sur la table, sept sous-règles.
- L'Ara rouge rejoue le texte d'une autre tuile sur un nouveau périmètre : c'est la plus dure à arbitrer et à coder.
- Bâtir un Rêve quand la case 6 est prise gaspille deux pions.

### Ce que les simulations ajoutent
- **Le Sommeil tient à une seule frontière.** Il survient dans 34 % des parties quand Oiseaux et Entités sont voisins, 0,1 % sinon. Les bots n'y sont pour rien : un Rêve bâti au Tour 1 occupe encore la case 6 à l'Étape 3 du Tour 2. Il entre donc un Rêve tous les deux tours, et le troisième, requis avec deux Peuples Oniriques, n'a plus qu'un tour pour franchir six cases. Seuls le Siffleur et l'Ibijau contournent ce goulot.
- **L'Éveil punit les grandes tables.** 7,5 % à 3 joueurs, 1,7 % à 6. Le Témoin est couché dans 89 % des tours à 3 joueurs, 97 % à 6.
- **Entraide écrase les autres bandeaux.** 1,3 éveil par Gardien et par tour, contre 0,4 pour Parade et 0,5 pour Furtivité. Pour les 11 Gardiens qui la portent, le double déclencheur est un faux choix.
- **Les flèches visent un gisement vide.** 5,3 flèches par partie pour 1,7 Souche. Quatre sur cinq sont perdues ; une répartition parfaite en perdrait encore deux sur trois.
- **Le Patron fait toute la difficulté du jeu à 3.** 56,9 % avec lui, 62,7 % sans lui, contre 61,6 à 63,9 % de 4 à 6 joueurs.
- **Normal et Tendu sont le même niveau.** 62,2 et 61,8 %.

### Trois indicateurs à ne pas prendre au mot
- `bga_mid_strike = 0` ne regarde que l'intérieur des 4 pas : le compteur se coupe avant l'éveil des Gardiens. En réalité, l'Assaut s'arrête 1,3 fois par tour, 1,7 à 6 joueurs.
- Le choix du dé des Oiseaux fait attendre toute la table 0,75 fois par tour quand ils jouent, et n'est pas compté.
- « Tour de construction » et « part de bandeau » reflètent des priorités écrites en dur dans `bots/agents.py`, pas des ouvertures imposées.

## 2. Pistes d'allègement pur

J'ai pesé chaque choix : points perdus si on le supprime, arrêts gagnés. Choisir quelle machine un Rêve Étouffe vaut 0,65 point : ce clic est mérité, je n'y touche pas. Les choix de règle supprimés ci-dessous en valent 0,2 ou moins.

### 2.1 Un bandeau par Peuple, un seul voisinage
- **Règle.** « Un Gardien se pose sur le bandeau de son Peuple : Parade pour les Mammifères, Furtivité pour les Reptiles, Entraide pour les Oiseaux. *Parade* : une attaque est arrêtée, par la défense ou par un Piège. *Furtivité* : une machine Recule. Les deux valent sur le rayon de ce Peuple et ses 2 rayons voisins. *Entraide* : un Oiseau et un allié viennent de bâtir une tuile, ou de faire agir un Rêve, ensemble. »
- **Problème.** Faux choix à la pose, bandeau plein, rabattement, exception du Piège, frontière à vérifier tuile par tuile. Avec 2 cases par bandeau et 2 Gardiens par Peuple, la place existe toujours.
- **Gestes/clics.** Un seul bandeau à surveiller par joueur ; −0,6 arrêt par tour. La zone devient celle du Défenseur infiltré.
- **Effet.** Score inchangé. Chaque Peuple Animal tient son rôle : parer, piéger, s'associer.

### 2.2 Glisser saute toujours
- **Règle.** « Glisser : avancez le Rêve sur la première case sans Rêve à sa gauche. S'il n'y en a plus, Enracinez-le. »
- **Problème.** Environ un glissement bloqué par partie ; la même parenthèse sur Pas Inversés, Mère des Eaux Noires, Ibijau et Coupe-Feuilles.
- **Gestes/clics.** Rien de plus : c'est la loi des parcelles vides, sur l'autre piste.
- **Effet.** +0,3 point. Deux Rêves qui se suivent se poussent vers la sortie.

### 2.3 Un Nid pond chez lui
- **Règle.** « À l'Éclosion, chaque Nid actif Pond 1 Insecte sur sa parcelle. »
- **Problème.** Trois destinations à comparer, pour chaque Nid, à chaque tour.
- **Gestes/clics.** −0,3 arrêt par tour.
- **Effet.** −0,2 point. La vraie décision demeure : où bâtir le Nid.

### 2.4 Les Oiseaux écartent leur dé pendant la 2e vague
- **Règle.** « Pendant la 2e vague, les Oiseaux écartent en secret l'un de leurs 2 dés. »
- **Problème.** Toute la table attend un seul joueur.
- **Gestes/clics.** −0,75 arrêt par tour aux tables avec Oiseaux, le plus gros gain.
- **Effet.** −0,1 point. La Harpie garde son dé écarté.

### 2.5 Pendant l'Assaut, un Gardien agit sans rien demander
- **Règle d'écriture.** « Cette machine » désigne celle qui vient d'éveiller le Gardien. Un Gardien Mammifère ou Reptile n'offre ni « vous pouvez » ni cible à choisir.
- **Problème.** Questions entre deux machines ; clause de repli que 2.1 rend inutile, sauf sur le Siffleur.
- **Gestes/clics.** Questions des Gardiens pendant l'Assaut : 0,85 → 0,26 par tour. Parade et Furtivité n'en posent plus.
- **Effet.** Tuile par tuile en section 3.

### 2.6 Un seul invité dans le sac
- **Règle.** Seul le Jaguar s'y glisse, et il se joue comme un Défenseur infiltré. Le Boto reste sur sa piste.
- **Problème.** Deux procédures d'exception, avec ou sans dé.
- **Gestes/clics.** −0,2 arrêt par tour aux tables de l'un comme de l'autre.
- **Effet.** Neutre. Une seule Mini-Tuile sur 30 doit encore tromper les doigts.

## 3. Pistes sur les 30 tuiles

### 3.1 Une grammaire : le premier blason dit quand, le second dit quoi
Un Gardien Mammifère s'éveille sur Parade ; tourné vers les Entités il Altère, vers les Insectes il compte les Insectes, vers les Humains il fait Glisser un Rêve. Une vingtaine de tuiles suivent alors cette lecture.

### 3.2 Quinze effets réécrits
Arrêts et score : écart avec le texte scellé, dans le paquet complet, aux 64 tables où la tuile joue (« = » : non mesurable).

| Tuile | Règle exacte | Problème résolu | Arrêts/tour | Score |
|---|---|---|---:|---:|
| Jaguar (M▸R) | Glissez le Jaguar dans le sac. Pioché, il se joue comme un Défenseur infiltré, mais Étouffe 1 jeton Machine au lieu de faire Reculer, puis reprend sa case. | Procédure à part, double choix | −0,20 | = |
| Atèle (M▸O) | Les Défenseurs qui viennent de combattre restent sur leur parcelle. | Voltige à vérifier ; garde un pion pour l'Accalmie | −0,15 | = |
| Tapir (M▸H) | Le Rêve actif sans Défenseur le plus à gauche Glisse. *(G7-C, sans choix)* | Pion couché, question à chaque Ménage | −0,16 | +0,8 |
| Boto (M▸E) | Altérez cette machine. | 82 mots, second invité du sac | −0,16 | = |
| Tamanoir (M▸I) | Cette machine Recule d'1 parcelle boisée, plus 1 par Insecte présent sur la sienne. | Tuile la plus lente sur BGA | −0,39 | −0,5 |
| Iguane (R▸O) | Posez 1 Défenseur Reptile de votre main sur la parcelle de cette machine. | Perchoir et ses exceptions ; prépare un Piège | = | +0,6 |
| Anaconda (R▸H) | Posez 1 Piège de votre réserve sur le Rêve actif le plus à gauche qui a une place libre. | Choix sans enjeu | −0,15 | = |
| Matamata (R▸E) | Altérez cette machine. | Parcelle « vide » à retenir, effet négatif | −0,27 | +1,9 |
| Toucan (O▸R) | Les Reptiles peuvent aussitôt Tendre un Piège. *(G5-B, déplacé)* | Annonce indifférente pour les bots (93 %) | −0,36 | = |
| Ara (O▸H) | Vous pouvez poser 1 Défenseur Oiseau de votre main sur un Rêve actif. | Copie d'une autre tuile | = | = |
| Ibijau (O▸E) | Vous pouvez Altérer l'Abatteuse de chacun des 2 rayons de sa frontière, puis Enraciner l'Ibijau. *(G12-A, allégé)* | Concentre le Sommeil sur une frontière | −0,44 | +1,3 |
| Colibri (O▸I) | Pondez 1 Insecte sur la parcelle boisée de votre choix. | Multiplicateur inutile sur 6 Gardiens | = | +0,9 |
| Aïeule (E▸H) | Tant que ce Rêve est actif, tout Rêve qui Étouffe Altère aussi la machine, même sans Défenseur des Entités. | Effet vu 0,08 fois par partie | −0,09 | +1,0 |
| Mère des Eaux Noires (E▸R) | Quand ce Rêve agit, la machine de sa frontière la plus proche du cœur Recule. | Question au Ménage, dépendance au Patron ; éveille Furtivité | −0,15 | = |
| Coupe-Feuilles (I▸E) | À l'Éclosion, si une machine occupe la parcelle de ce Nid, Altérez-la au lieu de Pondre. | Trois parenthèses, Insecte égaré sur la piste | −0,32 | +0,8 |

Seul le Tamanoir coûte des points. Une seule tuile dessert nettement les bots (le Guêpier, inchangé) contre quatre aujourd'hui ; la plus forte apporte 2,5 points, contre 3,7.

### 3.3 Six textes raccourcis, effet inchangé
- **Caïman.** « S'il n'en retient aucun, il garde le jeton de cette machine, si ce jeton est sur La Piste des Tactiques. Il le rend au sac en quittant sa case. »
- **Téju.** « Pondez 2 Insectes sur la parcelle de cette machine. »
- **Guerrière.** « Ce Rêve n'Étouffe pas. Chacun de ses Défenseurs ajoute +1 en défense à tous les combats de sa case ; il Glisse une fois ces combats finis. » L'exception du Duel disparaît.
- **Pas Inversés.** « Quand ce Rêve Étouffe, il Glisse aussi d'1 case. »
- **Siffleur.** « Bâti, il se pose sur la case libre de votre choix. Quand il agit, il éveille 1 Gardien actif ; si le texte vise “cette machine”, choisissez-la sur sa frontière. »
- **Mélipones.** « À l'Éclosion, ce Nid peut Pondre sur une place libre d'un Rêve actif au lieu de la forêt. »

### 3.4 Repousse : une tuile, un Arbre
- **Règle.** « Au Décompte, chaque tuile en Repousse rend 1 Arbre perdu au rayon de son Gouverneur, s'il n'est pas rasé. »
- **Problème.** Les 48 flèches, 8 par Peuple, sont équitables, mais quatre sur cinq se perdent. Enraciner un Nid sacrifie un Insecte par tour pour 0,3 Arbre.
- **Gestes/clics.** Ni sens de flèche, ni Souche à retourner ; un seul verso.
- **Effet.** +4,2 points, fins de partie inchangées. Garder un texte ou encaisser un Arbre devient un vrai choix. À coupler avec 4.5, qui compense. La Petite Fille suit : « Au Décompte, si ce Rêve est actif ou en Repousse, chaque rayon portant au moins 1 Insecte gagne 1 Arbre debout. »

## 4. Pistes sur le Cœur et les accessoires

### 4.1 Les Rêves n'attendent plus
- **Règle.** « Un Rêve bâti se pose sur la case sans Rêve la plus à droite. S'il n'Étouffe pas, il Glisse d'1 case par Défenseur. Le Sommeil arrive quand tous les Rêves de la table sont en Repousse. »
- **Problème.** Goulot de la case 6, second pion gaspillé quand aucune machine ne vient, seuils à retenir.
- **Gestes/clics.** Avec 2.1, aucun Gardien ni Rêve ne peut plus échouer à entrer : la vérification d'accueil et le repère BGA disparaissent.
- **Effet.** Avec 2.2, 4.2 et le nouvel Ibijau : Sommeil à 15, 17, 15 et 12 % de 3 à 6 joueurs ; 15 % avec les seuls Humains (0,6 % aujourd'hui), 20 % avec les seules Entités. Avec l'Ibijau scellé, 40 % à sa frontière et 13 % ailleurs. +3,6 points, surtout à 6 joueurs.

### 4.2 Le Tambour compte pour un pion
- **Règle.** « Tout accessoire posé sur un Rêve y occupe une place, compte comme 1 Défenseur de son Peuple, et retourne en réserve à la Clôture. » Le Tambour se pose toujours avec un Défenseur Humain. Chamane : « Quand ce Rêve agit avec le Tambour, Altérez 1 machine du rayon des Humains ou des Entités. »
- **Problème.** Duel et Tambour sont jumeaux mais suivent deux logiques ; le même principe est écrit trois fois (Tambour, Anaconda, Mélipones).
- **Gestes/clics.** Une étape de moins dans la résolution d'un Rêve.
- **Effet.** Score neutre. Les Humains peuvent Étouffer seuls, comme les Mammifères peuvent parer seuls. Sans ce réglage, le paquet complet monterait à 36 % de Sommeil, au lieu de 18. Le Chamane y perd son avance (apport de 3,7 à 0,3 point).

### 4.3 L'Éveil ne regarde que les Animaux
- **Règle.** « Le Témoin d'Éveil se couche à la première Percée sur le rayon d'un Peuple Animal. »
- **Problème.** Une attaque par joueur et par tour : plus la table grandit, plus le tour parfait est rare.
- **Gestes/clics.** Témoin couché moins souvent.
- **Effet.** Éveil de 3,8 à 9,4 %. Une équipe qui le vise l'obtient dans 22 % des parties, à 3 comme à 6 joueurs (8 % aujourd'hui), pour +1,4 point : viable, pas dominant.

### 4.4 À 3 joueurs, Le Patron reste dans la boîte
- **Règle.** « À 3 joueurs, n'utilisez pas Le Patron. »
- **Problème.** Il pèse sur un tiers de la forêt à 3, sur un sixième à 6.
- **Gestes/clics.** Une règle de moins pour le format d'initiation.
- **Effet.** 56,9 → 62,7 %. La nouvelle Mère des Eaux Noires ne dépend plus de lui.

### 4.5 Tous les accessoires commencent en réserve
- **Règle.** « Au départ, chacun garde tous ses accessoires en réserve. »
- **Problème.** Trois placements à part, qui changent avec la position des machines et expliquent plus de la moitié de l'écart entre rayons (Insectes 70 %, Oiseaux 55 %).
- **Gestes/clics.** Mise en place en une phrase.
- **Effet.** −5,7 points seule, −1,6 avec 3.4 ; l'écart entre rayons passe alors de 15 à 9 points. Coût réel : les Entités n'ont rien de distinctif avant le Tour 2. À trancher à la table.

### 4.6 Quatre vrais niveaux, un seuil de victoire
- **Règle.** « Tendu : Face 2, Abatteuse en 3e parcelle. Expert : Face 2, Abatteuse en 4e ; Bulldozer inchangé. Victoire : au moins 7 Arbres debout par joueur. »
- **Problème.** Deux niveaux jumeaux ; le livret dit « vous gagnez ou perdez » sans dire quand. Sur BGA, une partie coopérative au score positif [compte comme gagnée](https://en.doc.boardgamearena.com/Game_meta-information:_gameinfos.inc.php).
- **Gestes/clics.** Aucun.
- **Effet.** Jeu scellé : 69, 50, 32 et 16 % de victoires, de Découverte à Expert. Avec le paquet : 92, 77, 64 et 42 %.

### 4.7 Essayé, puis écarté
- Supprimer « aucune Percée » de l'Éveil : 46 % d'Éveils quand on le vise, +2,8 points. La course devient dominante.
- Fluidifier les Rêves en gardant le seuil actuel : 48 % de Sommeil sans le chercher.
- Repousse dès l'Enracinement : −0,4 point, Éveils plus que divisés par deux.
- Un éveil par Gardien et par tour : −0,5 point, et une tuile à incliner chaque fois.

### 4.8 Le paquet, étage par étage

| | Scellé | A. Règles et Ibijau | B. A + textes | C. B + 3.4 et 4.5 |
|---|---:|---:|---:|---:|
| Arrêts par tour (à 6) | 4,6 (5,6) | 3,4 (4,4) | 2,7 (3,4) | 2,8 (3,4) |
| Score | 62 % | 66 % | 69 % | 72 % |
| Écart entre formats | 7,0 | 5,7 | 5,2 | 5,5 |
| Tour 7 / Éveil / Sommeil | 85/4/11 | 75/9/16 | 69/14/18 | 68/16/17 |
| Sièges spectateurs | 9,9 % | 13,1 % | 9,4 % | 9,5 % |
| Courir à l'Éveil / au Sommeil | +0,9 / −0,3 | +0,9 / −0,3 | +3,2 / −0,9 | +3,2 / +0,1 |

**Ordre conseillé.** D'abord 4.1, 4.2, 2.2 et l'Ibijau, qui se tiennent ; puis 2.1 avec les textes de la section 3 ; le reste se greffe librement.

**À surveiller.**
- La course à l'Éveil gagne 3,2 points en B, dont 2,7 même en jouant les 7 tours : les Gardiens sont surtout devenus rentables. Réglez les bots avant d'y toucher.
- À 3 joueurs, 57 % des parties s'arrêtent avant le Tour 7.
- Sans les Humains, les Entités n'atteignent le Sommeil que dans 10 % des parties, 38 % quand elles le visent.
- Sièges spectateurs : Mammifères 14 % (9 aujourd'hui), Humains 15 (11), Insectes 17 (12) ; mais Entités 2 (15) et Reptiles 4 (11).
