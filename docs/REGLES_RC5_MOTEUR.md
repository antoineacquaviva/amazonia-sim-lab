# Amazonia : Dernier Rempart — ce que joue le moteur candidat `v1.0-rc`

**Depuis le 26 déc. 2026, le socle candidat `v1.0-rc` actif par défaut sur `main` réunit :**

- **« La Clairière aux Racines »** (section 5 bis : places communes de Veilleur, Bilan juste après l'Assaut, Éveil de la Forêt, Dernier Enracinement automatique, `#07 Le Tapir`) ;
- **le Dossier 2ter simplifié** (section 5 ter : Gardiens volontaires En jeu ouverts à toute la table dès la 1re vague, Tambour d'appel, Oubli de case entière en zone fixe `1..5` avec sas universel en case `6`) ;
- **le Volet 3A épuré** (section 6 : maintien unifié des Défenseurs après tout Combat — Parade comme Percée — sur la piste `1-1-2-3-4`) ;
- **le Volet 3B — profil 6 `noyau_ins2`** (section 7 : `#01 Le Caïman noir` recul après chaque Combat, `#03 L'Atèle` `+1` défense sur le Cœur défendu, `#05 Le Toucan toco` avance plafonnée à 1 parcelle boisée, permutation `#16 La Termitière-Cathédrale` ↔ `#19 La Ruche des Mélipones`, `#18 Le Guêpier des Hautes Cimes` *Sur place* sans hausse de Seuil sur sa frontière, et dotation initiale Insectes à 2 pions posés et 3 en réserve) ;
- **le Dossier 4** (section 7 bis : **Volet 4A** pré-choix direct du dé des Oiseaux dès la 2e vague simultanée `oiseaux_prechoix_vague2=True` ; **Volet 4B** alignement du **Lexique v1.0**).

Les sections 1 à 4 décrivent la mécanique commune du moteur en **Lexique v1.0** (en précisant là où les options du socle `v1.0-rc` remplacent le comportement historique `v1.0-rc5`, qui reste intégralement rejouable en éteignant ces drapeaux dans `GameConfig`). Cette fiche est tirée du code (`engine/`, branche `main`) et ne modifie jamais les documents scellés de `docs/sources_v9/`.

Trois usages :

- **Référence de mesure.** Tout chiffre produit par le simulateur porte sur ces règles, pas sur celles du livret v9. Les campagnes prolongent chaque partie jusqu'au Tour 7 même après une fin anticipée (`continue_after_triomphe=True`), tout en enregistrant l'arrêt officiel.
- **Liste des écarts.** La section 8 compare le moteur au livret scellé v9, point par point.
- **Décisions de l'auteur.** La section 9 consigne ses réponses aux 17 points initiaux du 23 déc. 2026 ainsi que les arbitrages scellés des 24–26 déc. 2026.

Les règles résumées des 30 Grandes Cartes figurent dans `contracts/tiles_v1_0_rc1.json` (champ `summary`, aligné sur les 4 étiquettes du Lexique v1.0). Les constantes internes Python (`STATUS_A_CONSTRUIRE`, `STATUS_ACTIF`, `STATUS_EN_REPOUSSE`, `ts.occupants`, compteurs `m_fate_*`) et les clés JSON sont volontairement conservées telles quelles pour la compatibilité des outils de campagne.

## 1. Matériel et mise en place

| Élément | Dans le moteur (`v1.0-rc` par défaut) |
| --- | --- |
| Joueurs | 3 à 6, un Peuple chacun, en cercle. 197 tables distinctes. |
| Rayon | 5 parcelles, de la bordure (rang 1) vers **le Cœur** (5e parcelle, rang 5), gravées `1 - 1 - 2 - 3 - 4`. 11 Arbres debout par rayon. |
| Difficulté | Deux niveaux. `NORMAL` : Bulldozer au rang 1, Abatteuse au rang 2. `DIFFICILE` : Bulldozer au rang 2, Abatteuse au rang 3. Attention aux noms : le `NORMAL` du moteur correspond aux positions « Découverte » du livret v9, et `DIFFICILE` à celles du « Normal » du livret v9. |
| Frontières | 2 tuiles par frontière, toutes **À construire** au départ. Soit `2 × N` tuiles sur la table. |
| Sac | 2 jetons Machine par Peuple présent, plus Le Patron. |
| Défenseurs | 2 par joueur, en main. |
| Mammifères | Duel en réserve. |
| Reptiles | 1 Piège posé sur la parcelle boisée juste devant leur Abatteuse (rang 3 en `NORMAL`, rang 4 en `DIFFICILE`). 1 Piège en réserve. |
| Oiseaux | 2 dés. |
| Humains | Tambour en réserve. |
| Entités | 1 anneau posé sur leur Abatteuse. 2 anneaux en réserve. |
| Insectes | **2 Insectes posés** à la mise en place (`insectes_depart_2=True` : 1 sous leur Abatteuse et 1 sur la parcelle boisée juste devant vers le Cœur — rangs 2 et 3 en `NORMAL`, rangs 3 et 4 en `DIFFICILE`) et **3 Insectes en réserve** (sous `insectes_depart_2=False` : 1 posé et 4 en réserve). |

### La Piste des Tactiques

| Case | Face claire | Face sombre |
| --- | --- | --- |
| 1 et 2 | Au loin (avance de 2 parcelles boisées, Seuil − 1, minimum 1) | Sur place (immobile, Seuil + 1) |
| 3 et 4 | Devant (avance d'1 parcelle boisée, Seuil normal) | Sur place |
| 5 et 6 | Sur place | Devant |

L'horloge retourne une case par fin de tour, **de la droite vers la gauche** : case 6 en fin de Tour 1, case 1 en fin de Tour 6. Au Tour 7, les six cases sont sombres.

## 2. Déroulement d'un tour

### Étape 1 — Écoute (paravents fermés)

Les joueurs piochent dans un ordre tiré au hasard à chaque tour. Si le sac est vide, le joueur n'a pas de tirage. Selon la pièce piochée :

- **Jeton Machine.** Le joueur le garde en secret sous son paravent avec son dé (2 dés lancés pour les Oiseaux).
- **Jeton d'un rayon rasé.** Il part dans la boîte, le joueur repioche.
- **Le Patron.** Il se pose devant le rayon du piocheur, qui repioche.
- **Défenseur infiltré.** Le pion rentre aussitôt, face visible, dans la main de son propriétaire. Le piocheur n'a pas de tirage ce tour-ci. Aucune machine ne recule.
- **Mini-Tuile du Jaguar (`#02`) ou du Boto (`#08`).** Le joueur la garde en secret, sans dé.

Si `#30 Le Tisseur de Lucioles` est **En jeu** au début du tour, les tirages et dés des Entités et des Insectes sont publics dès l'Étape 1.

### Étape 2 — Pose muette en deux vagues & Ouverture des paravents

La pose est obligatoire dès qu'un emplacement légal existe.

**1re vague** (tout joueur ayant au moins 1 Défenseur en main) :

- **une parcelle boisée** non couverte de son propre rayon ;
- tout Gardien volontaire **En jeu** ayant au moins 1 place libre sur la table (`gardiens_vague1=True` ; limité aux 2 frontières du joueur sous `gardiens_vague1=False`) ;
- tout Rêve **En jeu** ayant au moins 1 place libre, où qu'il soit sur la table ;
- toute place commune de Veilleur dans **la Clairière aux Racines** (Gardien ou Nid **Enraciné** non rangé, aux Tours 1 à 6).

On ne pose pas sur une tuile **À construire** en 1re vague (`build_wave2_only=True`). Un joueur au rayon rasé n'a pas accès à la forêt en 1re vague.

**2e vague** (tout joueur qui avait 2 Défenseurs en main au début de l'étape) : toute parcelle boisée non couverte de la table, et toute tuile ayant une place libre, y compris les tuiles **À construire**. Chaque joueur pose son pion soit en *Choix définitif*, soit *En réflexion*.

**Pré-choix simultané du dé des Oiseaux & Passe de confirmation (`oiseaux_prechoix_vague2=True`).**

- Si les Oiseaux n'ont pas de jeton Machine actif sous paravent ou si leurs deux dés sont identiques (`d1 == d2`), aucun choix de dé n'est requis (`0` arrêt BGA).
- Si les Oiseaux détiennent un jeton Machine actif avec deux dés distincts (`d1 != d2`), ils **pré-sélectionnent** leur dé retenu **pendant la 2e vague simultanée**, en ne disposant que de l'information légale de début de 2e vague (aucune fuite des poses de 2e vague des autres sièges) :
  - **Cas A — Aucun pion *En réflexion* posé à la table en 2e vague :** aucune passe de confirmation ne s'ouvre, et le dé pré-choisi par les Oiseaux s'applique directement à l'ouverture des paravents (**`0` arrêt BGA** entre la 2e vague et l'ouverture des paravents).
  - **Cas B — Au moins un pion *En réflexion* posé à la table en 2e vague (par un partenaire ou par les Oiseaux eux-mêmes) :** la passe simultanée unique de confirmation s'ouvre (**`1` seul arrêt simultané BGA au total**), au cours de laquelle les joueurs *En réflexion* confirment ou révisent leur pose de 2e vague et les Oiseaux confirment ou ajustent leur dé retenu au vu des poses de 2e vague révélées.

**Accessoires.** Les Mammifères peuvent joindre le Duel à une pose sur une parcelle boisée. Les Humains peuvent joindre le Tambour d'appel (`tambour_appel=True`) à une pose sur un Rêve (**À construire** en 2e vague, ou **En jeu**) dont les 2 places sont libres (`0` Défenseur et sans Tambour) : le Tambour prend la 2e place, mais tout vrai Défenseur arrivant ensuite prime sur le Tambour et le renvoie aussitôt en réserve. Un Défenseur des Humains et le Tambour totalisent **2 places prises** : ils suffisent à mettre un Rêve **En jeu** en fin de tour (et à Activer `#23 Le Rêve de la Cheffe`), tandis que l'**Oubli** à l'Assaut exige toujours **2 Défenseurs**.

**Collisions.** Si trop de Défenseurs visent la même tuile hors Clairière, la priorité va au Gouverneur, puis au Voisin, puis à l'ordre universel des Peuples. Tout Défenseur évincé se replie sur la parcelle boisée de l'Abatteuse de son propre rayon, ou reste en main si ce rayon est rasé. Un Tambour disputé est évincé.

**Ouverture des paravents.** Les paravents s'ouvrent et chaque jeton Machine révélé se pose sur la case de la Piste des Tactiques indiquée par son dé retenu.

### Étape 3 — Constructions

Par défaut (`build_end_of_turn=True`), les mises En jeu ont lieu **en fin de tour** (Étape 5). Les Défenseurs (et le Tambour éventuel) posés sur une tuile **À construire** y restent jusque-là.

### Étape 4.A — Engagement

Lorsqu'une tuile volontaire **En jeu** réunit les Défenseurs (ou places prises) requis, son Gouverneur peut l'**Activer** dans cet ordre :

1. **Mini-Tuiles piochées :** `#02 Le Jaguar` (**Oublie** 1 jeton Machine en piste au choix puis revient **En jeu**) et `#08 Le Boto` (Altère 1 machine en forêt puis revient **En jeu**).
2. **Rêves à effet d'Engagement :** `#28 Le Siffleur des Brumes`, `#22 Le Rêve de l'Activiste`, `#23 Le Rêve de la Cheffe`, `#24 Le Rêve du Chamane`.
3. **Gardiens volontaires En jeu portant au moins 1 Défenseur**, par Gouverneur dans l'ordre universel (Mammifères, Reptiles, Oiseaux) — dont `#04 La Harpie féroce` (**Oublie** 1 jeton Machine de sa frontière seul sur sa case par Défenseur).
4. **Éclosion :** chaque Nid **En jeu** pond 1 Insecte de la réserve sur sa propre parcelle boisée, puis résout son effet d'`Éclosion :` éventuel (`#17 Le Bivouac des Légionnaires` peut rendre 2 Insectes de sa parcelle boisée pour **Oublier** 1 jeton Machine de sa frontière et se déplacer ; `#19 La Ruche des Mélipones`, dès 2 Insectes sur sa parcelle boisée après la ponte, devient aussitôt **Enracinée** dans la Clairière en laissant les Insectes sur place ; `#20 Les Jardins des Coupe-Feuilles` peut rendre 2 Insectes pour Altérer 1 machine de sa frontière).

### Étape 4.B — Assaut (100 % automatique, `0` arrêt BGA)

Les cases de la Piste des Tactiques sont résolues de `1` à `6`.

**Temps 1 — Rêve En jeu sur la case, s'il a au moins 1 place prise (Défenseur ou Tambour) :**

- **Oubli (`oubli_case_entiere=True`, zone fixe `1..5`) :** sur les cases `1` à `5`, si le Rêve porte **2 Défenseurs**, il nettoie d'abord sur sa case tout jeton de rayon rasé, puis **Oublie** tous les jetons Machine présents sur sa case (toute la table, dans l'ordre universel, Abatteuse avant Bulldozer : chaque jeton oublié retourne directement au sac sans combattre). Si un Défenseur des Entités participe et qu'il reste des anneaux en réserve, chaque machine oubliée reçoit 1 anneau ; s'il s'agit de `#26 L'Esprit aux Pas Inversés`, chaque machine oubliée Recule en outre d'1 parcelle boisée. En case `6` (sas universel), aucun Oubli n'a lieu.
- **Glissement :** le Rêve Glisse ensuite vers la gauche d'autant de cases libres qu'il a de **places prises** (`1` ou `2`, Tambour compris), en sautant les cases portant déjà un autre Rêve En jeu. S'il n'y a plus de case libre à gauche, le Rêve devient **Enraciné**.
- Ses Défenseurs rentrent en main (et son Tambour éventuel retourne en réserve).

**Temps 2 — Chaque machine encore sur la case, dans l'ordre universel, Abatteuse avant Bulldozer :**

1. **Altérée.** Si la machine porte au moins 1 anneau, elle rend 1 anneau en réserve, Recule d'1 parcelle boisée, et son jeton retourne au sac.
2. **Avance.** La machine avance vers **le Cœur** du nombre de parcelles boisées non couvertes indiqué par la Tactique (plafonné à `1` parcelle boisée si `#05 Le Toucan toco` est En jeu sur sa frontière), sans dépasser la dernière parcelle boisée non couverte du rayon.
3. **Piégée.** Si sa parcelle boisée porte un Piège, le Piège retourne en réserve, la machine Recule d'1 parcelle boisée, et son jeton retourne au sac.
4. **Combat.**
   - `Seuil` = chiffre gravé de la parcelle boisée + modificateur de la Tactique (minimum `1` ; la hausse `+1` de *Sur place* est annulée si `#18 Le Guêpier des Hautes Cimes` est En jeu sur la frontière du rayon).
   - `Défense` = Défenseurs + Insectes + Duel présents sur la parcelle boisée, plus les bonus continus éventuels des tuiles **En jeu** sur la frontière (`+1` sur **le Cœur** défendu par au moins 1 Défenseur avec `#03 L'Atèle` ; `+1` avec au moins 1 Défenseur et 1 Insecte sous `#16 La Termitière-Cathédrale` ; Défenseurs présents sur `#21 Le Rêve de la Guerrière` non encore résolu).

- **Parade** (`Défense ≥ Seuil`) : tous les Insectes de la parcelle boisée retournent en réserve et le jeton Machine retourne au sac. Les Défenseurs et le Duel **restent sur la parcelle boisée** (`parade_maintien=True`), défendent contre une éventuelle 2e machine durant le même Assaut et restent disponibles à l'Accalmie.
- **Percée** (`Défense < Seuil`) : les Défenseurs, le Duel et les Insectes restent sur la parcelle boisée (sauf si elle est vidée), et le rayon subit **une Percée** :

| Cas | Dégât de la Percée |
| --- | --- |
| Combat sur **le Cœur** (5e parcelle, rang 5), ou sur le rayon devant lequel se tient Le Patron | **Coupe rase :** tous les Arbres debout et Souches de la parcelle sont retirés du jeu. Le Patron retourne au sac. |
| Abatteuse, sur une autre parcelle boisée | S'il y a des Arbres debout, ils deviennent tous des Souches. Sinon, 1 Souche est retirée. |
| Bulldozer, sur une autre parcelle boisée | S'il y a des Souches, elles sont toutes retirées. Sinon, 1 Arbre debout est retiré. |

Le jeton d'une machine ayant infligé une Percée reste devant le rayon jusqu'au Ménage : il matérialise **une Percée** au Bilan.

- **Recul de fin de Combat (`#01 Le Caïman noir`) :** si `#01` est **En jeu** sur la frontière du rayon et que le rayon n'est pas rasé, la machine Recule d'`1` parcelle boisée à l'issue du Combat (après Parade comme après Percée).

**Parcelle vidée.** Dès qu'une parcelle tombe à `0` palet, ses Défenseurs rentrent en main, ses accessoires retournent en réserve et son Nid En jeu éventuel est Démonté (revient **À construire**). Si `#10 La Matamata` couvre désormais la seule parcelle boisée restante du rayon, elle est Démontée. Les machines présentes sur la parcelle vidée glissent sur la parcelle boisée non couverte la plus proche vers la bordure, sinon vers **le Cœur**. Si le rayon n'a plus aucune parcelle boisée, il est rasé et ses machines quittent la partie.

### Étape 5 — Bilan, Accalmie, mises En jeu de fin de tour et Ménage

1. **Bilan (juste après l'Assaut, sous `clairiere=True`).** Au Tour 7, le chantier s'arrête aussitôt après l'Assaut, exécute le Dernier Enracinement sans limite puis passe au Décompte final. Aux Tours 1 à 6, si **l'Éveil de la Forêt** ou **le Sommeil du Patron** est atteint (section 3), le chantier s'arrête, exécute le Dernier Enracinement (1 tuile max par Gouverneur) puis passe au Décompte final.
2. **Accalmie (Tours 1 à 6 sans arrêt anticipé).** Dans l'ordre universel, chaque joueur effectue au plus une action avec l'un de **ses propres Défenseurs** encore présents sur le plateau :
   - **Enraciner** un Gardien ou un Nid **En jeu** qu'il gouverne (avec un Défenseur à lui posé sur la tuile ou sur une parcelle boisée de sa frontière) : la tuile devient définitivement **Enracinée** dans la Clairière ;
   - **S'infiltrer** : placer dans le sac un Défenseur posé sur une parcelle boisée (1 seul infiltré par joueur à la fois) ;
   - **Tendre un Piège** (Reptiles) : reprendre en main un Défenseur posé sur une parcelle boisée et placer un Piège (pris en réserve ou déplacé) sur n'importe quelle parcelle boisée non couverte sans Piège.
3. **Mises En jeu de fin de tour (Tours 1 à 6).** Toute tuile **À construire** réunissant **2 places prises** (2 Défenseurs, ou 1 Défenseur des Humains + le Tambour sur un Rêve) passe **En jeu**, par Gouverneur dans l'ordre universel :
   - **Gardien** : passe **En jeu** sur sa frontière ;
   - **Rêve** : passe **En jeu** sur la case libre la plus à droite de la piste (`1..6`, ou case libre au choix pour `#28 Le Siffleur des Brumes` ; si les 6 cases portent déjà un Rêve En jeu, il devient directement **Enraciné**) ;
   - **Nid** : passe **En jeu** et les Insectes choisissent une parcelle boisée non couverte sans Nid sur sa frontière (faute de parcelle boisée éligible, le Nid reste **À construire**).
4. **Ménage.** Tous les Défenseurs encore sur le plateau rentrent en main ; le Duel et le Tambour retournent en réserve ; les jetons de Percée et Le Patron retournent au sac ; les Mini-Tuiles de la Clairière ayant porté un Veilleur sont rangées uniquement si la Veillée était formée au Bilan de ce tour ; l'horloge assombrit la case claire la plus à droite.

## 3. Fins de partie et Décompte final (la Repousse)

### Deux fins anticipées (Bilan des Tours 1 à 6)

On compare le progrès collectif au nombre total de **Percées** subies durant l'Assaut de ce tour :

- **L'Éveil de la Forêt (`clairiere=True`).** La Veillée est formée (strictement plus de la moitié des joueurs veillent dans la Clairière — y compris les Mammifères dès qu'un vrai Défenseur veille et que `#07 Le Tapir` est En jeu) **et** le nombre total de Gardiens et de Nids **Enracinés** (rangés compris) est strictement supérieur au nombre de **Percées**.
- **Le Sommeil du Patron.** Le Patron est présent devant un rayon qui n'a subi aucune Percée ce tour-ci **et** le nombre de Rêves « devant la Nuit » (**Enracinés**, ou **En jeu** sur une case Tactique encore claire) est strictement supérieur au nombre de **Percées**.

### Décompte final et symboles de Repousse

Dans le **Lexique v1.0**, le nom **la Repousse** désigne exclusivement les symboles `+1 / +2` convertissant les Souches au Décompte final :

- **Symboles de Repousse :** `+1` par Gardien **Enraciné**, `+1` par Rêve **Enraciné**, `+2` par Nid **Enraciné** (`repousse_symbols=(1, 1, 2)`), auxquels s'ajoutent `#25 Le Rêve de la Petite Fille` (`+1` par Insecte en forêt si elle est **En jeu ou enracinée**) et `#29 L'Aïeule d'Écorce` (`+2` si elle est **En jeu ou enracinée**).
- Chaque symbole de Repousse convertit `1` Souche en Arbre debout sur toute la table, dans la limite des Souches présentes.
- **Score final** = Arbres debout + Souches converties par la Repousse (le même calcul s'applique lors d'une fin anticipée, après le Dernier Enracinement).

## 4. Règles communes des tuiles & Lexique v1.0 (Volet 4B)

### 4.1 États durables, activation et étiquettes des 30 Grandes Cartes

1. **Verbe unique `Oublier` :** remplace partout l'ancien terme *Étouffer* pour le renvoi direct d'un jeton Machine de la Piste des Tactiques vers le sac sans Combat (Rêves à 2 Défenseurs en cases `1..5`, `#02 Le Jaguar`, `#04 La Harpie féroce`, `#17 Le Bivouac des Légionnaires`, `#26 L'Esprit aux Pas Inversés`).
2. **Trois états durables d'une tuile :** **`À construire` → `En jeu` → `Enraciné(e)`** (une tuile Démontée revient `À construire` ; l'état `Enraciné(e)` est définitif). On distingue ces trois états durables du verbe **`Activer` / `Activé(e)`** (déclenchement d'un pouvoir volontaire à l'Engagement) et de **`la Repousse`** (réservée aux symboles `+1 / +2` du Décompte final). Le mot *occupant* est banni au profit de **Défenseur(s)** et de **place(s) prise(s)**.
3. **Quatre étiquettes courtes en tête des 30 Grandes Cartes (`contracts/tiles_v1_0_rc1.json`) :**
   - **`En jeu :`** (10 cartes à effet continu, réflexe, d'Écoute ou d'Assaut : `#01`, `#03`, `#05`, `#07`, `#16`, `#18`, `#21`, `#26`, `#27`, `#30`) ;
   - **`Activé(e) :`** (15 cartes déclenchées à l'Engagement : `#02`, `#04`, `#06`, `#08`, `#09`, `#10`, `#11`, `#12`, `#13`, `#14`, `#15`, `#22`, `#23`, `#24`, `#28`) ;
   - **`Éclosion :`** (3 Nids à effet d'Éclosion en `4.A.4` : `#17`, `#19`, `#20`) ;
   - **`En jeu ou enracinée :`** (2 Rêves de Décompte final : `#25`, `#29`).
4. **Termes spatiaux et de combat unifiés :** **le Cœur** (5e parcelle, rang 5), **une parcelle boisée** et **une Percée**.

### 4.2 Places disponibles sur les tuiles

| État et famille de la tuile | Places disponibles |
| --- | --- |
| Tuile **À construire** | 2 places (sur un Rêve en 2e vague, le Tambour peut prendre la 2e place tant qu'aucun 2e Défenseur ne la réclame) |
| Rêve **En jeu** | 2 places (le Tambour peut prendre la 2e place tant qu'aucun 2e Défenseur ne la réclame) |
| Gardien volontaire **En jeu** (`#02`, `#04`, `#06`, `#08`..`#15`) | 2 places pour des Défenseurs (sauf `#02`/`#08` dans le sac, `#10` couvrant une parcelle boisée, `#09` retenant un captif) |
| Gardien continu **En jeu** (`#01`, `#03`, `#05`, `#07`) | 0 place |
| Nid **En jeu** (`#16`..`#20`) | 0 place |
| Gardien ou Nid **Enraciné** non rangé (Clairière ouverte, Tours 1 à 6) | 1 place commune de Veilleur (au plus 1 Veilleur par joueur et par tour) |

## 5. Réglages généraux de `GameConfig`

| Option | Défaut | Effet |
| --- | --- | --- |
| `difficulty` | `NORMAL` | Position de départ des machines (`NORMAL` : `1, 2` ; `DIFFICILE` : `2, 3`). |
| `chiffres_graves` | `(1, 1, 2, 3, 4)` | Chiffres gravés des 5 parcelles (de la bordure vers le Cœur). |
| `start_bulldozer_override`, `start_abatteuse_override` | aucun | Positions initiales libres. |
| `build_wave2_only` | **oui** | Interdit la pose sur tuile À construire en 1re vague. |
| `build_end_of_turn` | **oui** | Mises En jeu en fin de tour plutôt qu'à l'Étape 3. |
| `wave2_confirm_pass` | **oui** | Passe simultanée unique de confirmation en 2e vague si au moins 1 pion est *En réflexion*. |
| `auto_order_same_player` | **oui** | Ordre automatique par numéro croissant lorsqu'un même joueur gouverne plusieurs tuiles simultanées. |
| `disable_triomphe` | non | Désactive les deux fins anticipées. |
| `continue_after_triomphe` | non dans le moteur, **oui en campagne** | Poursuit la simulation jusqu'au Tour 7 après avoir photographié une fin anticipée. |
| `forbid_infiltrer` | non | Interdit l'Infiltration à l'Accalmie. |
| `undifferentiated_machines_probe` | non | Sonde : le Bulldozer frappe comme une Abatteuse. |
| `neutralized_tiles` | aucune | Tuiles dont le pouvoir propre est éteint (elles restent constructibles et enracinables). |
| `no_defenders_mode`, `open_paravents_bound` | non | Bornes théoriques : forêt sans défense, paravents ouverts. |
| `piste_tactiques`, `tactiques_params`, `repousse_symbols` | valeurs standard | Horloge des Tactiques, paramètres `(avance, mod_seuil)` et symboles de Repousse `(1, 1, 2)`. |
| `dotation_pieges_poses`, `dotation_anneaux_poses`, `dotation_insectes_poses` | `1, 1, 1` | Dotations initiales paramétrables (pour les Insectes, `insectes_depart_2=True` prévaut par défaut et pose `2` Insectes). |

### 5 bis. La Clairière aux Racines (active par défaut, adoptée le 24 déc. 2026)

Pour rejouer l'ancien socle `v1.0-rc5`, utiliser `engine.state.JEU_RC5` (`clairiere=False, tapir_clairiere=False, termitiere_clairiere=False`) en désactivant également les ajouts postérieurs : onze autres options, quatorze en tout (liste exacte et vérification dans `AGENTS.md`, section 1, point 10). Mesures détaillées : [`ESSAI_CLAIRIERE_AUX_RACINES.md`](ESSAI_CLAIRIERE_AUX_RACINES.md).

| Option | Défaut | Effet |
| --- | --- | --- |
| `clairiere` | **oui** | Places communes de Veilleur sur les Gardiens et Nids Enracinés non rangés, Bilan juste après l'Assaut, Éveil de la Forêt, Dernier Enracinement automatique, arrêt dès l'Assaut au Tour 7. |
| `tapir_clairiere` | **oui** | `#07 Le Tapir` (`En jeu :`) : 0 place, plus de Mini-Tuile prêtée ; dès qu'un vrai Défenseur veille, les Mammifères comptent parmi les joueurs qui veillent. |
| `termitiere_clairiere` | **oui** | Auto-enracinement Clairière à l'Éclosion dès 2 Insectes sur la parcelle boisée (transféré sur `#19 La Ruche des Mélipones` lorsque `permutation_16_19=True`, actif par défaut). |
| `clairiere_cases_sombres_min` | `0` | Témoin (`0..5`) : nombre minimal de cases Tactique sombres pour ouvrir la Clairière et le Bilan. |
| `eveil_marge_veilleurs` | non | Témoin : marge de l'Éveil comptée en pions Veilleurs plutôt qu'en Gardiens et Nids Enracinés. |

### 5 ter. Dossier 2ter simplifié (actif par défaut, adopté le 26 déc. 2026)

Mesures détaillées des 16 tirs : [`ESSAI_REVES_D2TER.md`](ESSAI_REVES_D2TER.md).

| Option | Défaut | Effet |
| --- | --- | --- |
| `gardiens_vague1` | **oui** | En 1re vague, tout Gardien volontaire En jeu ayant au moins 1 place libre est ouvert à tous les sièges. |
| `tambour_appel` | **oui** | Loi « Tout Défenseur prime sur le Tambour » : un 2e vrai Défenseur arrivant sur un Rêve renvoie le Tambour en réserve ; `2` places prises (Défenseur + Tambour) suffisent pour mettre le Rêve En jeu ou Activer `#23`, mais l'Oubli exige `2` Défenseurs (`#21` compte les Défenseurs, `#22` exige au moins `1` Défenseur). |
| `oubli_case_entiere` | **oui** | En `4.B` Temps 1, un Rêve En jeu portant `2` Défenseurs en zone fixe `1..5` Oublie toutes les machines présentes sur sa case sur toute la table (case `6` = sas universel sans Oubli). |
| `oubli_zone_fixe` | `None` | Témoin (`1..6`) : force une autre borne fixe de zone d'Oubli. |
| `oubli_zone_modulee` | non | Témoin : ancienne modulation `1..5` / `1..4` selon le nombre de Peuples Oniriques. |
| `cheffe_chantier_entame` | non | Option écartée : restreint `#23` aux tuiles À construire portant déjà au moins 1 Défenseur. |

## 6. Dossier 3 — Volet 3A : Maintien unifié après tout Combat (actif par défaut, adopté le 26 déc. 2026)

Rapport complet des 24 combinaisons : [`ESSAI_PARADE_PISTES_D3A.md`](ESSAI_PARADE_PISTES_D3A.md).

| Option | Défaut | Effet |
| --- | --- | --- |
| `parade_maintien` | **oui** | Après une Parade comme après une Percée non vidante, tous les Défenseurs (et le Duel) restent sur la parcelle boisée jusqu'à l'Accalmie / au Ménage (les Insectes retournent en réserve sur Parade). |
| `parade_couche` | `"aucun"` | Option écartée (`"aucun"` \| `"super"` \| `"toute"`) : figurine couchée sur place après Parade ou Super-Parade. |
| `profil_piste` | `"1-1-2-3-4"` | Profil d'Arbres debout par parcelle boisée (`"1-1-2-3-4"` conservé par défaut). |

## 7. Dossier 3 — Volet 3B : Remparts des trois peuples — profil 6 `noyau_ins2` (actif par défaut, adopté le 26 déc. 2026)

Suite aux campagnes consignées dans [`ESSAI_REMPARTS_D3B.md`](ESSAI_REMPARTS_D3B.md) et aux contre-analyses placebo, l'auteur a retenu le **profil 6 (`noyau_ins2`)** comme socle actif par défaut sur `main` (6 drapeaux à `True`) et écarté `parade_super_recul` ainsi que `ibijau_double_glisse` (conservés à `False`). L'évaluation générique des bots dans `bots/` est unifiée en permanence sans aucune garde globale `has_v3b_options`, garantissant `0.00` effet placebo lorsqu'une option concerne une tuile absente de la table.

| Option | Défaut | Effet |
| --- | --- | --- |
| `caiman_recul` | **oui** | **`#01 Le Caïman noir` (`En jeu :`, Reptiles ▸ Mammifères).** À la fin de **chaque Combat** (Parade ou Percée, Coupe rase comprise tant que le rayon n'est pas rasé) sur sa frontière, la machine Recule d'`1` parcelle boisée. |
| `atele_coeur` | **oui** | **`#03 L'Atèle` (`En jeu :`, Mammifères ▸ Oiseaux).** Lors d'un Combat sur **le Cœur** (5e parcelle) d'un rayon de sa frontière portant au moins 1 Défenseur, ajoute **`+1`** à la défense. |
| `toucan_frein` | **oui** | **`#05 Le Toucan toco` (`En jeu :`, Oiseaux ▸ Reptiles).** En `4.B` Temps 2 Pas 2 (Avance) sur sa frontière, plafonne l'avance d'une machine à **au plus `1` parcelle boisée** (remplace l'ancien Oubli à l'ouverture des paravents). |
| `permutation_16_19` | **oui** | **Permutation `#16` ↔ `#19`.** `#16 La Termitière-Cathédrale` (`En jeu :`, Insectes ▸ Mammifères) pond 1 Insecte comme tout Nid En jeu et ajoute **`+1`** à la défense lors d'un Combat sur une parcelle boisée de sa frontière portant au moins 1 Défenseur et 1 Insecte. `#19 La Ruche des Mélipones` (`Éclosion :`, Insectes ▸ Humains) reprend l'auto-enracinement dans la Clairière dès 2 Insectes sur sa parcelle boisée après la ponte. |
| `guepier_sur_place` | **oui** | **`#18 Le Guêpier des Hautes Cimes` (`En jeu :`, Insectes ▸ Oiseaux).** Lors d'un Combat sur sa frontière, la tactique *Sur place* n'augmente pas le Seuil (`+0` au lieu de `+1`, sans condition d'Insecte). |
| `insectes_depart_2` | **oui** | **Dotation initiale Insectes à 2 pions.** Pose 1 Insecte sous l'Abatteuse des Insectes et 1 Insecte sur la parcelle boisée juste devant vers le Cœur, avec 3 Insectes en réserve (total invariant de 5). |
| `parade_super_recul` | non | Option écartée : Recul d'`1` parcelle boisée lors d'une Parade à `Défense > Seuil`. |
| `ibijau_double_glisse` | non | Option écartée : double Glissement par Défenseur sur `#12 L'Ibijau` (`#12` reste à 1 Glissement par Défenseur). |

## 7 bis. Dossier 4 — Volet 4A (`oiseaux_prechoix_vague2`) & Volet 4B (Lexique v1.0)

| Option | Défaut | Effet |
| --- | --- | --- |
| `oiseaux_prechoix_vague2` | **oui** | **Volet 4A — Pré-choix direct du dé des Oiseaux dès la 2e vague.** Lorsque les Oiseaux détiennent un jeton Machine actif à deux dés distincts (`d1 != d2`), ils pré-choisissent leur dé pendant la 2e vague simultanée (sur la seule base de l'état pré-2e vague, sans fuite des poses alliées de 2e vague). S'il n'y a aucun pion *En réflexion* en 2e vague (**Cas A**), ce pré-choix s'applique directement à l'ouverture des paravents à **`0` arrêt BGA** post-2e vague. S'il y a au moins un pion *En réflexion* (**Cas B**), l'unique passe simultanée de confirmation (**`1` seul arrêt simultané BGA**) permet à la fois de confirmer les pions *En réflexion* et d'ajuster le dé des Oiseaux au vu des poses de 2e vague. Passer `oiseaux_prechoix_vague2=False` rétablit l'ancien arrêt séquentiel dédié d'après 2e vague. |
| `early_oiseaux_die`, `preplan_wave2` | non | Sondes historiques P3 conservées éteintes. |

## 8. Écarts principaux du candidat `v1.0-rc` avec le livret scellé (v9)

| Sujet | Livret scellé (v9) | Moteur candidat `v1.0-rc` (`main`) |
| --- | --- | --- |
| Parcelles d'un rayon | `2-2-2-2-3` ou `1-1-3-3-3` | `1-1-2-3-4` (5e parcelle = **le Cœur**) |
| Difficulté | 4 niveaux | 2 niveaux (`NORMAL` `1, 2` ; `DIFFICILE` `2, 3`) |
| Cases des Tactiques & horloge | 1 et 3 Au loin, 2 et 5 Sur place, 4 et 6 Devant ; gauche → droite | 1 et 2 Au loin, 3 et 4 Devant, 5 et 6 Sur place ; droite → gauche |
| Dotation initiale des Insectes | 2 Insectes posés, 3 en réserve | **2 Insectes posés, 3 en réserve** (aligné par `insectes_depart_2=True`) |
| Défenseur infiltré pioché | fait Reculer une machine à l'Engagement | rentre aussitôt en main à l'Écoute, sans Recul |
| Mises En jeu (constructions) | Étape 3, dès la 1re vague | En fin de tour, pose en 2e vague seulement |
| 2e vague & dé des Oiseaux | pose définitive puis choix séquentiel du dé | pions *En réflexion* avec au plus 1 passe simultanée combinant confirmation et ajustement du pré-choix de dé des Oiseaux |
| Collision sur une tuile | ordre universel | Gouverneur, puis Voisin, puis ordre universel (file commune dans la Clairière) ; repli devant son Abatteuse |
| Tambour | sur un Rêve En jeu seulement ; +1 Glissement | Tambour d'appel sur Rêve À construire (2e vague) ou En jeu à 2 places libres ; tout Défenseur prime sur le Tambour ; compte pour 1 place prise (mise En jeu, Glissement, `#23`), mais l'Oubli exige 2 Défenseurs |
| Gardiens | Piste des Gardiens et bandeaux ; aucun Défenseur sur un Gardien En jeu | En jeu sans piste ni bandeau : 4 Gardiens continus (`En jeu :`, 0 place) et 11 Gardiens volontaires (`Activé(e) :`, 2 places, ouverts à tous dès la 1re vague) |
| Oubli par un Rêve | 1 jeton de sa case | Avec 2 Défenseurs en cases `1..5`, **Oublie** tous les jetons Machine de sa case sur toute la table (case `6` = sas sans Oubli) |
| Glissement d'un Rêve | 1 case s'il n'a pas agi, bloqué par une case prise | Toujours, 1 case libre par place prise (`1` ou `2`), en sautant les Rêves En jeu |
| Défenseurs et Duel au Combat | rentrent en main après Parade et après Percée | Restent sur toute parcelle boisée non vidée après Parade comme après Percée (`parade_maintien=True`) |
| Coupe rase | sur le Dernier Rempart mobile | Sur **le Cœur** (rang 5) seulement, et devant Le Patron |
| Percée ordinaire | cumul conversion + retrait | Un seul effet (Abatteuse : Arbres → Souches, sinon −1 Souche ; Bulldozer : −toutes les Souches, sinon −1 Arbre) |
| Le Patron | reste jusqu'à une Percée et démonte une tuile | Retourne au sac après une Coupe rase ou à chaque Ménage, ne démonte rien |
| Fins anticipées & Tour 7 | Témoin d'Éveil ; Sommeil avec Rêves Enracinés | **La Clairière aux Racines** : Bilan juste après l'Assaut (Éveil de la Forêt & Sommeil du Patron), Dernier Enracinement automatique, pas d'Accalmie au Tour 7 |
| Lexique v1.0 | *Étouffer*, *Active*, *En Repousse*, *occupant* | **`Oublier`**, **`À construire → En jeu → Enraciné(e)`**, **`Activer / Activé(e)`**, **`la Repousse`** réservée aux symboles `+1 / +2` du Décompte final, **Défenseur(s)** / **place(s) prise(s)** |

## 9. Décisions de l'auteur (23–26 déc. 2026)

| # | Sujet | Décision scellée | État dans `main` (`v1.0-rc`) |
| --- | --- | --- | --- |
| 1–9, 11–17 | Arbitrages initiaux RC5 du 23 déc. 2026 | Forêt `1-1-2-3-4`, Repousse `1/1/2` globale, Infiltré sans Recul, Patron au Ménage, Coupe rase sur le Cœur et devant Le Patron, Percée à effet unique, Insectes rendus à la Parade, passe de confirmation sur table, tous les Rêves En jeu accessibles en 1re vague, Tambour bâtisseur, niveaux `NORMAL` / `DIFFICILE`. | Conforme (le maintien des Défenseurs après Percée de la décision 9 a été étendu à tout Combat par le Volet 3A). |
| 10 & Clairière | La Clairière aux Racines (24 déc. 2026) | Places communes de Veilleur, Bilan juste après l'Assaut, fin de l'Accalmie au Tour 7, Dernier Enracinement automatique, nouveau `#07 Le Tapir`. | Actif par défaut (`clairiere=True`, `tapir_clairiere=True`, `termitiere_clairiere=True`). |
| D2ter | Rêves & ouverture Vague 1 (26 déc. 2026) | Gardiens volontaires En jeu ouverts en 1re vague, Tambour d'appel, Oubli collectif de case entière en zone fixe `1..5` (sas en case `6`). | Actif par défaut (`gardiens_vague1=True`, `tambour_appel=True`, `oubli_case_entiere=True`). |
| Volet 3A | Maintien unifié après Combat (26 déc. 2026) | Maintien des Défenseurs et du Duel après Parade comme après Percée sur `1-1-2-3-4` ; abandon de la machine couchée. | Actif par défaut (`parade_maintien=True`, `parade_couche="aucun"`). |
| Volet 3B | Remparts des 3 peuples — profil 6 `noyau_ins2` (26 déc. 2026) | Adoption de `#01` recul après Combat, `#03` `+1` sur le Cœur défendu, `#05` frein d'avance à 1 parcelle boisée, permutation `#16` ↔ `#19`, `#18` *Sur place* sans hausse de Seuil sur sa frontière, et départ Insectes à 2 pions posés ; abandon de `parade_super_recul` et `ibijau_double_glisse` ; unification anti-placebo des bots. | Actif par défaut (`caiman_recul=True`, `atele_coeur=True`, `toucan_frein=True`, `permutation_16_19=True`, `guepier_sur_place=True`, `insectes_depart_2=True`). |
| Dossier 4 | Pré-choix Oiseaux Vague 2 & Lexique v1.0 (26 déc. 2026) | Volet 4A : pré-choix simultané du dé des Oiseaux en 2e vague (`0` arrêt BGA post-Vague 2 sans pion *En réflexion*, `1` seul arrêt simultané combiné sinon). Volet 4B : verbe unique `Oublier`, états `À construire → En jeu → Enraciné(e)`, `Activer / Activé(e)`, `la Repousse` réservée au Décompte, 4 étiquettes de Grandes Cartes, termes `le Cœur` / `parcelle boisée` / `Percée`. | Actif par défaut (`oiseaux_prechoix_vague2=True`) et documenté dans cette fiche et dans `contracts/tiles_v1_0_rc1.json`. |
