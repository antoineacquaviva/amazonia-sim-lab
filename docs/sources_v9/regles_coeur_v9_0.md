# Amazonia : Dernier Rempart — Règles du Cœur V9 (hors tuiles)

**Statut du document :** Norme maîtresse scellée du **Cœur V9** (refonte d'allègement radical issue des audits multicritères, de simplicité et de difficulté de la `V8.1`, visant à passer sous la barre des $480$ gestes physiques par partie sans appauvrir la richesse tactique, tout en calibrant un socle nu exigeant avant l'ouverture du **Chantier Tuiles**). Aucune option n'y demeure ouverte.

**Usage :** Ce document constitue la référence unique du Cœur V9 pour le moteur de simulation (`amazonia-sim-lab`), la rédaction du livret de règles et la conception des $30$ tuiles.

### Synthèse différentielle `V8.1 → V9` (les 9 évolutions scellées)

1. **Fin des Actes, disparition de la Piste des Tours et horloge portée par les 6 tuiles Colonne (partie en 7 tours) :** *La fumée du cigare* est désormais formée de **$6$ tuiles Colonne recto-verso** (`1` à `6`) portant $4$ tactiques de budget équivalent (*Enfoncement*, *Incursion*, *Pilonnage*, *Revers*), **sans aucun Débordement latéral**. À chaque fin de tour, on retourne la tuile Colonne non retournée la plus à gauche (`1` en fin de Tour 1 $\dots$ `6` en fin de Tour 6) : le **Tour 7** se joue avec les $6$ colonnes sur leur face finale et se clôt directement par le décompte final.
2. **Un seul dé permanent et suppression de tous les tirages supplémentaires :** Du Tour 1 au Tour 7, chaque joueur lance **$1$ seul dé** sous paravent (`2` dés au choix pour les Oiseaux `O`). Tous les tirages bonus d'ouverture et les dés du sac disparaissent : **$100\,\%$ des machines qui attaquent proviennent des paravents des joueurs**.
3. **Disparition de la *Défausse du tour* :** Puisqu'aucun tirage dans le sac n'intervient au milieu d'un tour, tout jeton Machine résolu ou étouffé (ainsi que *Le Patron* sitôt sa sanction appliquée) **retourne directement dans le sac opaque**.
4. **Nouveau rôle du Patron (épée de Damoclès persistante dès le Tour 1) :** Le jeton *Le Patron* est dans le sac dès la mise en place (plus besoin de marqueurs d'emprunt sur les colonnes). Lorsqu'un joueur le pioche à l'Étape 1, il le pose **immédiatement à découvert devant son rayon** (ou le surmonte de sa figurine) et **repioche aussitôt** un jeton pour son paravent. *Le Patron* reste devant ce rayon d'un tour sur l'autre jusqu'à la première Percée qui y abat au moins $1$ Arbre debout : cette Percée inflige alors une **Coupe rase** de la parcelle **ET** le **démontage d'$1$ tuile active** de ce Peuple, puis *Le Patron* retourne dans le sac.
5. **Pose muette définitive en deux vagues simultanées :** Les pions Défenseurs n'ont plus de face `Réflexion` (tous les Défenseurs ont le même gabarit physique que les jetons du sac). L'Étape 2 se joue en **deux vagues simultanées définitives** ($1^\text{re}$ vague sur son périmètre — la **Vigie** de `O` ouvrant désormais aussi les $2$ frontières de son rayon — ; $2^\text{e}$ vague sur toute la table). Le **Duel** de `M` devient un barrage d'**entrée seule** (*aucune machine ne peut avancer sur sa parcelle*).
6. **Résolution en un seul passage de la colonne `1` à `6` et retrait du Harcèlement :** L'ouverture et les attaques fusionnent. Après un engagement unique (pose des machines sur leur colonne, résolution des Défenseurs saboteurs, Éclosion des Nids — le *Harcèlement* des Insectes disparaît), on parcourt la piste **une seule fois de `1` à `6`** : sur chaque colonne, son Rêve défendu agit, puis ses machines restantes frappent.
7. **Inversion Sabotage / Pièges (Sabotage commun par Défenseur dans le sac, Pièges exclusifs aux Reptiles `R`) :** Le *Campement*, les jetons Sabotage et les Pièges personnels communs disparaissent.
   * **Sabotage (commun à tous) :** À l'Accalmie, un joueur peut glisser dans le sac **$1$ de ses Défenseurs présent en forêt** (à condition que son autre Défenseur soit visible, plafonnant à $1$ saboteur par joueur dans le sac). Pioché sous un paravent à un tour ultérieur, ce Défenseur remplace une machine : à l'ouverture, le joueur qui l'a tiré fait **Reculer** une machine d'$1$ parcelle, allume **Furtivité**, et rend le Défenseur **dans la main** de son propriétaire (disponible au tour suivant).
   * **Pièges (exclusifs à `R`, $2$ jetons) :** Seuls les Reptiles introduisent des Pièges ($1$ fondateur au départ + pose/déplacement à l'Accalmie sur toute parcelle sans machine comptant $\ge 1$ Défenseur). Lorsqu'une machine vise une parcelle piégée, **son attaque est annulée, elle Recule d'$1$ parcelle**, les pions présents restent intacts, le Piège retourne en réserve de `R` et allume **Furtivité**.
8. **Piste des Gardiens repensée à 3 déclencheurs $\times$ 2 emplacements :** Les $6$ anciennes icônes laissent place à **$3$ déclencheurs positifs** dotés chacun de **$2$ emplacements** : **Parade** *(associé à `M`)*, **Furtivité** *(associé à `R`)* et **Entraide** *(associé à `O`, allumé dès qu'une Construction, un Rêve ou une Parade mobilise l'apport effectif d'au moins $2$ Peuples distincts)*. Un événement incline au plus $1$ Gardien droit du déclencheur. Un pion **Témoin d'Éveil** au bout de la piste matérialise l'absence de Percée dans le tour.
9. **Dégâts hors Dernier Rempart réécrits en un seul geste (à état final identique) :** Toute Percée hors Dernier Rempart retire d'abord directement **$1$ Arbre debout** (l'Abatteuse retire $1$ Souche s'il n'en reste plus), puis l'Abatteuse couche en Souches les Arbres restants et le Bulldozer retire toutes les Souches.

### Conventions d'écriture

* **Étape** désigne l'une des $5$ séquences internes d'un tour (`1` à `5`). Il n'y a plus d'Actes.
* On écrit exclusivement **colonne** (jamais « rang ») et **déclencheur** pour les $3$ zones de *La Piste des Gardiens*.
* `M → O` abrège l'ordre universel des Peuples **`M → R → H → E → I → O`**.

---

## 1. Identité du jeu, Peuples et principes

*Amazonia : Dernier Rempart* V9 est un jeu coopératif asymétrique à communication muette, de $3$ à $6$ joueurs, en **$7$ tours** au plus. L'équipe cherche à maximiser le nombre d'**Arbres debout** survivant sur ses $N$ rayons au moment du décompte final.

### 1.1. Paramètres de la partie

* **Genre :** Coopératif asymétrique ; aucune concertation verbale ni gestuelle codifiée n'est autorisée pendant l'Étape 2 (*Pose muette*).
* **Joueurs :** $N \in \{3, 4, 5, 6\}$ joueurs assis en cercle ; chaque joueur incarne $1$ Peuple distinct et gouverne $1$ rayon de forêt ($394$ assises orientées distinctes à rotation près).
* **Durée :** **$7$ tours** au plus, matérialisés sans compteur dédié par le retournement successif des **$6$ tuiles Colonne** de *La fumée du cigare* en fin des Tours 1 à 6.
* **Objectif :** Maximiser le total d'**Arbres debout** présents sur l'ensemble des $N$ rayons au décompte final, après application des seules tuiles retournées sur leur verso **Repousse** (maximum théorique : $11 \times N$).
* **Fins anticipées :** *Le Sommeil du Patron* et *L'Éveil de la Forêt*, testés au Bilan de chacun des Tours 1 à 6 (§ 10.1).
* **Principe zéro mémoire cachée (`mem_debt == 0`) :** Tout état actif en cours de partie est intégralement matérialisé sur la table :

| Information de jeu | Matérialisation physique directe en V9 |
| :--- | :--- |
| Tour en cours (`1` à `7`) | Nombre de tuiles Colonne déjà retournées sur leur face finale (`0` au Tour 1 $\dots$ `6` au Tour 7) |
| Défenseur disponible / infiltré en Sabotage | Présent en main, posé sur le plateau, ou physiquement **dans le sac opaque** |
| Gardien s'étant activé ce tour | Tuile Gardien **inclinée à $90^\circ$** sur son emplacement de déclencheur |
| Percée survenue ce tour (Tours 1 à 6) | Pion **Témoin d'Éveil** **couché** sur *La Piste des Gardiens* |
| Machine engagée et active ce tour | Son **jeton Machine** posé sur sa colonne (`1..6`) ; tout ce qui reste sur la piste montre ce qu'il reste à résoudre |
| Machine prête à dérailler en *Marche arrière* | Jeton d'**Altération** posé sur la figurine de la machine en forêt |
| Menace persistante du Patron | Jeton (et figurine) **Le Patron** posé **devant le rayon menacé** jusqu'à déclenchement |
| Rayon et frontières ouverts au Ralliement | Figurine **Vigie** dressée devant ce rayon |
| Intention sur un Rêve actif (`2` places max) | **$1$ Défenseur** = Dérive (ou *Repousse* en col. `1`) · **$2$ Défenseurs** = Étouffe $1$ machine sans dériver |
| Tuile construite ou en *Repousse* | Tuile sur son emplacement actif, ou verso *Repousse* visible sur sa frontière |

### 1.2. Les six Peuples et les trois modules

| Code | Peuple | Tuiles gouvernées | Module | Déclencheur d'esprit | Composantes natives du Cœur (actives dès le Tour 1) |
| :---: | :--- | :--- | :--- | :---: | :--- |
| **`M`** | Mammifères | Gardiens | Gardiens & Éveil | **Parade** | **Duel** : barrage interdisant aux machines d'avancer sur sa parcelle (§ 7.1) |
| **`R`** | Reptiles | Gardiens | Gardiens & Éveil | **Furtivité** | **$2$ Pièges** en circuit fermé : *Piège fondateur*, pose agile à $1$ Défenseur, annulation & **Recul** (§ 7.2) |
| **`O`** | Oiseaux | Gardiens | Gardiens & Éveil | **Entraide** | **$2$ dés au choix** du Tour 1 au Tour 7 ; **Vigie** ouvrant rayon **et frontières** à la $1^\text{re}$ vague (§ 7.3) |
| **`H`** | Humains | Rêves | Rêves & Sommeil | — | **Accès universel** à toute la table dès la $1^\text{re}$ vague de pose (§ 7.4) |
| **`E`** | Entités | Rêves | Rêves & Sommeil | — | **$3$ Altérations** en circuit fermé : *Altération fondatrice*, *Envoûtement* et **Marche arrière** (§ 7.5) |
| **`I`** | Insectes | Nids | Essaim | — | **$5$ Insectes** en circuit fermé : *Essaim fondateur*, Éclosion autonome et appoint de **Parade** (§ 7.6) |

* **Compteurs de table :** $A \in \{0, 1, 2, 3\}$ désigne le nombre de Peuples animaux (`M`, `R`, `O`) autour de la table ; $o \in \{0, 1, 2\}$ désigne le nombre de Peuples oniriques (`H`, `E`).
* **Étanchéité modulaire :**
  * Si $A = 0$ : *La Piste des Gardiens*, son *Témoin d'Éveil* et *L'Éveil de la Forêt* restent dans la boîte ; **aucun déclencheur ne s'allume jamais**.
  * Si $o = 0$ : aucune tuile Rêve n'est en jeu ; *Le Sommeil du Patron* est inactif.
  * Si `I` est absent : aucun jeton Insecte ni tuile Nid n'est en jeu.
  * Si `E` est absent : aucun jeton d'Altération n'est en jeu ; tout effet *Altérer* est ignoré.
  * Si `R` est absent : aucun jeton **Piège** n'est en jeu (*Furtivité* reste alimentée par les Sabotages communs).
  * Si `M` ou `O` est absent : son accessoire propre (*Duel* ou *Vigie*) reste dans la boîte (sans `O`, il n'y a pas de *Ralliement*).
* **Pool de tuiles ($2 \times N$ tuiles, $100\,\%$ publiques dès la mise en place) :** La frontière entre deux voisins `X` et `Y` porte $2$ tuiles orientées : `X > Y` (gouvernée par `X`) et `Y > X` (gouvernée par `Y`). Chaque joueur gouverne exactement $2$ tuiles appartenant à la famille de son Peuple.

### 1.3. Ordre universel et gouvernance unitaire

* **Ordre fixe des Peuples :** **`M → R → H → E → I → O`**. Sur un même rayon : **`Abatteuse → Bulldozer`** (jamais inversé).
* Cet ordre unique régit sans vote : la pioche en cas de pénurie théorique (Étape 1), la priorité en cas de geste simultané sur une dernière place libre (Étape 2), les constructions (Étape 3), les Sabotages révélés et les attaques à colonne égale (Étape 4), l'activation d'un Gardien lorsque deux Gardiens droits partagent un même déclencheur, et l'Accalmie (Étape 5.1).
* **Gouvernance unitaire :** Toute décision relative à une tuile appartient à son seul Peuple gouverneur ; toute action d'Accalmie à son Peuple ; tout usage d'un accessoire ou d'une réserve à son seul Peuple.

### 1.4. Les quatre Règles d'or

1. **Primauté de la tuile :** Le texte d'une tuile l'emporte sur le Cœur, pour sa seule portée.
2. **L'impossible s'ignore :** Un effet s'applique autant qu'il le peut ; la part impossible est ignorée, sans compensation.
3. **Une tuile agit depuis son emplacement :** Une tuile construite n'agit que depuis son emplacement actif (déclencheur, colonne ou parcelle). Dès qu'elle le quitte (démontage, sortie en *Repousse*, Enracinement), tous ses effets cessent immédiatement, Loi passive comprise. En *Repousse*, elle n'a d'autre effet que son verso.
4. **Simultanéité :** Ordre fixe `M → R → H → E → I → O` ; sur un même rayon, `Abatteuse → Bulldozer` ; un même Peuple ordonne librement ses propres effets simultanés.

---

## 2. Matériel et mise en place

### 2.1. Inventaire du matériel

| Élément | Quantité | Précisions |
| :--- | :--- | :--- |
| Rayons de forêt | $N$ rayons de $5$ parcelles | Chiffres gravés `1 - 2 - 2 - 3 - 3` de la bordure (`p = 1`) au cœur (`p = 5`) |
| Pions Arbre debout / Souche | $11$ par rayon ($11 \times N$) | Recto-verso ; aucune réserve supplémentaire |
| Figurines de machines | $2$ par rayon | $1$ Abatteuse et $1$ Bulldozer par rayon |
| Jetons Machine | $2$ par rayon | Piochés au sac ; servent directement de marqueur sur les colonnes |
| **Le Patron** | $1$ jeton (+ $1$ figurine repère) | Dans le sac dès le Tour 1 ; même gabarit physique que les jetons Machine |
| **Défenseurs** | **$2$ par joueur** | **Même gabarit physique** que les jetons Machine et *Le Patron* (indiscernables au toucher dans le sac), mono-face, identifiés par la couleur/symbole du Peuple |
| Sac opaque | $1$ sac | Aucune défausse externe : tout jeton résolu retourne directement dans le sac |
| ***La fumée du cigare*** | **$6$ tuiles Colonne recto-verso** | Numérotées `1` à `6` (face initiale / face finale) ; horloge des $7$ tours |
| ***La Piste des Gardiens*** | $1$ piste + $1$ pion **Témoin d'Éveil** | $3$ déclencheurs (*Parade*, *Furtivité*, *Entraide*) à **$2$ emplacements** chacun (utilisée uniquement si $A \ge 1$) |
| Paravents | $1$ par joueur | — |
| Dés à $6$ faces | **$1$ par joueur** (**$2$ pour `O`**) | Aucun dé du sac ; aucun dé ajouté ni rangé en cours de partie |
| Accessoire Mammifères (`M`) | $1$ jeton **Duel** | Mono-face ; uniquement si `M` joue |
| Réserve de Pièges (`R`) | **$2$ jetons Piège** | Circuit fermé, portant l'icône *Furtivité* ; uniquement si `R` joue |
| Accessoire Oiseaux (`O`) | $1$ figurine **Vigie** | Uniquement si `O` joue |
| Réserve d'Altération (`E`) | **$3$ jetons Altération** | Circuit fermé ; uniquement si `E` joue |
| L'Essaim (`I`) | **$5$ jetons Insecte** | Circuit fermé ; uniquement si `I` joue |
| Tuiles | $2 \times N$ tuiles | $2$ par frontière active (Recto à $2$ places / Verso *Repousse*) |

### 2.2. Procédure de mise en place

1. Asseoir les $N$ joueurs autour du plateau.
2. Garnir chaque rayon de ses $11$ pions **Arbre debout** (`1, 2, 2, 3, 3` de `p = 1` à `p = 5`).
3. Poser sur chaque rayon son **Bulldozer en `p = 2`** et son **Abatteuse en `p = 3`** (`p = 1, 4, 5` sont libres).
4. Aligner dans l'ordre `1` à `6` les **$6$ tuiles Colonne** de *La fumée du cigare* sur leur **face initiale** (§ 4.2).
5. Si $A \ge 1$, poser ***La Piste des Gardiens*** et dresser le pion **Témoin d'Éveil** droit sur son emplacement.
6. Placer les $2 \times N$ tuiles sur leurs frontières respectives, **face Recto non construite** (`0` tuile sur les pistes ou en forêt).
7. Mettre dans le sac opaque **les $2 \times N$ jetons Machine et le jeton *Le Patron*** ($2N + 1$ jetons au départ ; la figurine *Le Patron* reste de côté).
8. Remettre à chaque joueur son paravent, ses **$2$ Défenseurs** en main et **$1$ dé** (**$2$ dés** pour `O`).
9. Mettre en place les fondations des Peuples présents :
   * **`M` (Mammifères) :** pose le jeton **Duel** dans sa réserve visible.
   * **`R` (Reptiles) :** pose **$1$ Piège fondateur** sur une parcelle survivante de son propre rayon au choix (`p = 1` à `p = 5`, y compris sous une machine) ; le $2^\text{e}$ jeton **Piège** forme sa réserve visible.
   * **`O` (Oiseaux) :** dresse la figurine **Vigie** au bord du plateau devant son propre rayon.
   * **`H` (Humains) :** aucune fondation sur le plateau.
   * **`E` (Entités) :** pose **$1$ Altération fondatrice** sur l'une des deux machines de son propre rayon (`p = 2` ou `p = 3`) ; les $2$ jetons restants forment sa **Réserve d'Altération** publique.
   * **`I` (Insectes) :** pose son **Essaim fondateur** (**$2$ Insectes**) sur une ou deux parcelles de son propre rayon (`p = 1` à `p = 5`) ; les $3$ jetons restants forment la **réserve de l'Essaim** publique.

---

## 3. Topologie de la forêt, Routes Forestières et Dernier Rempart

### 3.1. Rayons, parcelles survivantes et directions

* Une parcelle est dite **survivante** tant qu'elle porte au moins $1$ Arbre debout ou $1$ Souche.
* **Vers le cœur** signifie à indice `p` croissant (`1 → 5`) ; **vers la bordure** signifie à indice `p` décroissant (`5 → 1`). Tout déplacement, visée, recul, repli ou ponte adjacente le long d'un rayon **saute les Routes Forestières**.
* Les **rayons voisins** d'un rayon sont les deux rayons qui lui sont immédiatement adjacents dans le cercle, même si l'un d'eux est rasé. Un rayon est dit **rasé** lorsqu'il ne compte plus aucune parcelle survivante.

### 3.2. Routes Forestières

* **Création :** Dès qu'une parcelle tombe à **$0$ Arbre debout et $0$ Souche**, elle devient définitivement une **Route Forestière** (ce n'est plus une parcelle) :
  * tout **Nid** présent retourne sur sa frontière d'origine, face Recto (reconstructible) ;
  * tous les **Défenseurs** éventuellement présents rentrent immédiatement en main ;
  * tout **Piège**, **Duel** ou **Insecte** présent retourne dans sa réserve respective ;
  * toute **machine** présente sur cette case se **replie** sur la $1^\text{re}$ parcelle survivante vers la bordure (ou, s'il n'en existe aucune vers la bordure, sur la $1^\text{re}$ parcelle survivante vers le cœur) — à l'exception d'une machine attaquante qui effectue immédiatement son mouvement post-frappe (avancée vers le cœur non bloquée, ou recul vers la bordure en *Marche arrière*, § 8.4).
* **Destruction complète d'un rayon (rayon rasé) :** Lorsqu'un rayon n'a plus aucune parcelle survivante, ses deux figurines de machines sont définitivement retirées du jeu (leurs jetons Machine éventuellement présents sur la piste sont écartés dans la boîte et leur éventuelle Altération retourne dans la Réserve d'Altération), sans jamais fouiller le sac (§ 5.2). Si **Le Patron** se dressait devant ce rayon, son jeton retourne immédiatement dans le sac. Si la **Vigie** se dressait devant ce rayon, `O` la déplace aussitôt devant un rayon survivant de son choix.
* **Statut d'une Route :** Une Route est toujours sautée le long d'un rayon et ne peut recevoir ni machine, ni Nid, ni Défenseur, ni Piège, ni Insecte, ni Duel.
* **Zéro écrasement :** L'entrée ou le passage d'une machine sur une parcelle survivante laisse intacts tous les éléments présents (Nid, Insectes, Piège, Duel, Défenseurs) sans déclencher de Piège.

### 3.3. Le Dernier Rempart

* **Définition dynamique :** Sur chaque rayon non rasé, le **Dernier Rempart** est sa **parcelle survivante la plus proche du cœur** (celle d'indice `p` le plus élevé). Dès que `p = 5` devient une Route, `p = 4` devient immédiatement le nouveau Dernier Rempart du rayon, et ainsi de suite jusqu'à `p = 1`.
* Toute frappe de machine non parée ni piégée qui cible un *Dernier Rempart* inflige une **Coupe rase** (§ 4.1), transformant aussitôt ce Dernier Rempart en Route Forestière.

---

## 4. Machines, *La fumée du cigare* évolutive et Marche arrière

### 4.1. Familles de machines et dégâts en un seul geste (zéro frappe sans dégât)

Toutes les machines restent mobiles du Tour 1 au Tour 7. Toute frappe qui n'est ni interceptée par un Piège ni bloquée par une Parade classique est une **Percée** et retire **toujours** définitivement au moins $1$ pion de forêt :

* **Sur un Dernier Rempart — ou lors du déclenchement du Patron (§ 9) — (*Coupe rase*, Abatteuse comme Bulldozer) :** retire simultanément et définitivement **tous les Arbres debout et toutes les Souches** de la parcelle ciblée (qui devient immédiatement une Route Forestière).
* **Hors Dernier Rempart (et sans déclenchement du Patron) :**
  1. Toute Percée **retire d'abord définitivement $1$ Arbre debout** de la parcelle ciblée *(s'il n'en reste déjà plus, l'**Abatteuse** retire définitivement **$1$ Souche** à la place)*.
  2. Puis l'**Abatteuse** retourne en **Souches** tous les *Arbres debout* restants de la parcelle, tandis que le **Bulldozer** retire définitivement **toutes les *Souches*** de la parcelle.

Comme toute parcelle survivante porte au moins $1$ Arbre debout ou $1$ Souche, il n'existe **aucune frappe à blanc** : toute Percée couche le pion **Témoin d'Éveil** (si $A \ge 1$).

### 4.2. Les 4 tactiques équilibrées et les 6 tuiles Colonne évolutives (*La fumée du cigare*)

Hors machine altérée (§ 4.4), chaque tactique dépense le même budget : soit **avancer d'$1$ parcelle vers le cœur à Seuil normal (`+0`)**, soit **rester ancrée sur place à Seuil augmenté (`+1`)**. Il n'existe **aucun Débordement** sur les rayons voisins.

| Tactique | Cible de la frappe | Modif. Seuil | Après la frappe |
| :--- | :--- | :---: | :--- |
| **Enfoncement** | **Sur place** (parcelle occupée) | **`+0`** | **Avance** d'$1$ parcelle survivante vers le cœur |
| **Incursion** | **Devant** ($1^\text{re}$ parcelle survivante vers le cœur ; rabattue **Sur place** sur le *Dernier Rempart*) | **`+0`** | **Avance** d'$1$ parcelle survivante vers le cœur *(reste sur place si déjà sur le Dernier Rempart)* |
| **Pilonnage** | **Sur place** (parcelle occupée) | **`+1`** | **Reste sur place** |
| **Revers** | **Derrière** ($1^\text{re}$ parcelle survivante vers la bordure ; rabattue **Sur place** s'il n'en existe aucune) | **`+1`** | **Reste sur place** |

Les $6$ tuiles Colonne démarrent sur leur **face initiale** et se retournent une à une sur leur **face finale** à la fin des Tours 1 à 6 :

| Colonne | Face initiale (début de partie) | Transition de bascule | Face finale (jusqu'à la fin du Tour 7) |
| :---: | :--- | :---: | :--- |
| **`1`** | **Enfoncement** *(Sur place `+0`, avance)* | Fin du Tour 1 | **Incursion** *(Devant `+0`, avance)* |
| **`2`** | **Enfoncement** *(Sur place `+0`, avance)* | Fin du Tour 2 | **Incursion** *(Devant `+0`, avance)* |
| **`3`** | **Incursion** *(Devant `+0`, avance)* | Fin du Tour 3 | **Pilonnage** *(Sur place `+1`, reste)* |
| **`4`** | **Incursion** *(Devant `+0`, avance)* | Fin du Tour 4 | **Pilonnage** *(Sur place `+1`, reste)* |
| **`5`** | **Pilonnage** *(Sur place `+1`, reste)* | Fin du Tour 5 | **Revers** *(Derrière `+1`, reste)* |
| **`6`** | **Revers** *(Derrière `+1`, reste)* | Fin du Tour 6 | **Pilonnage** *(Sur place `+1`, reste)* |

### 4.3. Formule du Seuil et loi « Zéro frappe dans le vide »

* **Formule unique du Seuil :**
  $$\text{Seuil} = \text{Chiffre gravé de la parcelle effectivement ciblée} + \begin{cases} 0 & \text{en \emph{Enfoncement}, \emph{Incursion} ou \emph{Marche arrière}} \\ 1 & \text{en \emph{Pilonnage} ou \emph{Revers}} \end{cases}$$
  Le Seuil maximal absolu est `4` (`3 + 1`, toujours parable même à $3$ joueurs).
* **Lecture $100\,\%$ locale et rabattement *Sur place* :** Tout s'évalue exclusivement sur la parcelle effectivement ciblée. Lorsqu'une machine occupe déjà son *Dernier Rempart* en *Incursion* — ou qu'il n'existe aucune parcelle survivante vers la bordure en *Revers* ou en *Marche arrière* —, elle **rabat sa frappe Sur place** en conservant le modificateur de Seuil de sa tactique (`+0` en *Incursion* et *Marche arrière*, `+1` en *Revers*), sans bouger après la frappe.

### 4.4. Déraillement d'une machine altérée : la *Marche arrière*

* Une machine portant un jeton d'**Altération** pose normalement son jeton Machine sur sa colonne lors de l'Engagement (si elle est étouffée par un Rêve de cette colonne, elle ne s'active pas ce tour et **conserve** son jeton d'Altération).
* Lorsqu'arrive son tour d'attaquer lors du passage sur sa colonne, le jeton d'Altération remplace la tactique de la colonne par une **Marche arrière** :
  1. **Visée et Seuil :** Elle cible **Derrière** (rabattue **Sur place** s'il n'existe aucune parcelle survivante vers la bordure) avec un modificateur de Seuil de **`+0`**.
  2. **Résolution du combat :** La frappe se résout normalement sur la parcelle ciblée (interception par un Piège, ou retour en main des Défenseurs avec Parade classique ou Percée, déclencheurs éventuels et vérification du Patron).
  3. **Recul et retrait de l'Altération :** Si elle n'a pas déjà reculé à cause d'un Piège au point 2, la machine **Recule d'$1$ parcelle survivante vers la bordure** (*Routes sautées* ; reste sur place s'il n'en existe aucune), puis **son jeton d'Altération retourne dans la Réserve d'Altération** de `E` *(si un Piège l'a interceptée et fait reculer au point 2, elle ne recule pas une seconde fois mais rend tout de même son jeton d'Altération)*.

---

## 5. Supports communs, Sac opaque et Piste des Gardiens

### 5.1. Loi universelle des $2$ places hors forêt

En dehors des parcelles de forêt (où le nombre de Défenseurs est libre), **tout emplacement du jeu pouvant accueillir des Défenseurs comporte exactement $2$ places** (maximum $2$ Défenseurs présents simultanément) :
1. toute **tuile Recto non construite** sur une frontière (pour la construire à $2$ Défenseurs) ;
2. toute **tuile Rêve active** sur *La fumée du cigare* ($1$ Défenseur pour Dériver, $2$ Défenseurs pour Étouffer $1$ machine).

### 5.2. Sac opaque sans défausse externe et interdiction de fouille

* **Contenu dynamique du sac :** Le sac opaque contient les **jetons Machine** non engagés sur la piste, le jeton **Le Patron** (lorsqu'il n'est pas dressé devant un rayon) et les éventuels **Défenseurs saboteurs** infiltrés par les joueurs à l'Accalmie.
* **Retour direct au sac :** Il n'y a aucune défausse du tour. Dès qu'un jeton Machine est étouffé par un Rêve ou que toutes les machines d'une colonne ont frappé, ces jetons Machine retournent directement dans le sac opaque.
* **Zéro fouille du sac :** On ne fouille jamais le sac opaque. Lorsqu'un jeton appartenant à une machine d'un rayon déjà rasé est pioché à l'Étape 1, il est écarté définitivement dans la boîte et le joueur repioche aussitôt.

### 5.3. *La Piste des Gardiens* à 3 déclencheurs (active uniquement si $A \ge 1$)

Si $A = 0$, aucun déclencheur ne s'allume jamais. Si $A \ge 1$, la piste comporte **$3$ déclencheurs**, dotés chacun de **$2$ emplacements** pouvant accueillir chacun au plus $1$ tuile Gardien construite, ainsi que le pion **Témoin d'Éveil** :

| Déclencheur | Esprit associé | Condition exacte d'allumage |
| :--- | :---: | :--- |
| **Parade** | Mammifères (`M`) | Chaque fois qu'une frappe de machine est stoppée par une **Parade classique** (Défenseurs et/ou Insectes, § 8.4 — *hors interception par un Piège*). |
| **Furtivité** | Reptiles (`R`) | Chaque fois qu'un **Défenseur saboteur** révélé à l'Engagement est résolu (§ 8.4.A) **ou** qu'un **Piège** intercepte la frappe d'une machine (§ 8.4.B). |
| **Entraide** | Oiseaux (`O`) | Chaque fois qu'une **Construction** (Étape 3), un **Rêve défendu** (Étape 4) ou une **Parade classique** réussie (Étape 4) est résolu grâce à l'apport effectif de pions appartenant à **au moins $2$ Peuples distincts** *(Défenseurs d'au moins $2$ joueurs différents, ou — lors d'une Parade — Défenseur(s) d'au moins un joueur hors `I` complété(s) par au moins $1$ Insecte effectivement défaussé)*. |

* **Cumul Parade + Entraide :** Une Parade classique réussie grâce à l'apport effectif d'au moins $2$ Peuples distincts allume successivement **Parade** puis **Entraide**.
* **Règle « 1 allumage = 1 Gardien droit » :** Chaque fois qu'un déclencheur s'allume, s'il porte au moins $1$ Gardien **droit**, **un seul Gardien droit** de ce déclencheur s'active et **s'incline à $90^\circ$** jusqu'au Ménage (s'il y a $2$ Gardiens droits sur les $2$ emplacements de ce déclencheur, on active celui dont le Peuple gouverneur vient en premier dans l'ordre `M → R → O` ; si un même Peuple gouverne les deux, il choisit lequel s'active). Activer les deux Gardiens d'un même déclencheur dans le même tour exige donc d'allumer ce déclencheur deux fois dans le tour.

### 5.4. Défenseurs : pose définitive, retour au premier choc et infiltration en Sabotage

* **Zéro posture et pose définitive :** Un Défenseur posé sur le plateau à l'Étape 2 ne se déplace plus et n'est jamais couché.
* **Retour immédiat en main :**
  * **Hors forêt** (frontières, Rêves), un Défenseur rentre dans la main de son propriétaire dès que la Construction, le nettoyage des pions isolés (Étape 3) ou l'action du Rêve (Étape 4) est résolue, ou si le Rêve est démonté par Le Patron.
  * **En forêt**, dès qu'une frappe ciblant sa parcelle **n'est pas interceptée par un Piège**, **tous les Défenseurs présents sur cette parcelle rentrent immédiatement dans la main de leurs propriétaires** — que la Parade réussisse ou que la frappe perce. *(Si un Piège intercepte la frappe en amont, les Défenseurs présents restent intacts sur place).*
* **Sabotage commun (cycle dans le sac) :**
  1. *Infiltration (Étape 5.1 — Accalmie) :* En guise d'action d'Accalmie, un joueur peut prendre **$1$ de ses propres Défenseurs encore présent en forêt** et le glisser dans le **sac opaque**, **uniquement si son second Défenseur est visible** (dans sa main ou en forêt — un joueur n'a donc jamais plus d'$1$ Défenseur dans le sac et dispose toujours d'au moins $1$ Défenseur pour jouer).
  2. *Sortie du sac (Étape 1 $\to$ Étape 4.A) :* Tant qu'il n'est pas pioché, ce Défenseur reste dans le sac. Lorsqu'un joueur (son propriétaire ou un allié) le pioche sous son paravent à l'Étape 1, il le garde secret en guise de jeton pioché (il ne peut pas le poser à l'Étape 2) et lance son dé normalement. À l'Engagement (Étape 4.A), aucune machine n'est engagée pour ce paravent : **le joueur qui l'a pioché** fait **Reculer** d'$1$ parcelle une machine de **son propre rayon ou d'un rayon voisin**, allume **Furtivité** (si $A \ge 1$), puis rend immédiatement ce Défenseur **dans la main de son propriétaire** (où il attendra le tour suivant pour être posé).

---

## 6. Cycle de vie générique des tuiles dans le Cœur

Toute tuile (`X > Y`, gouvernée par `X`, de famille Gardien, Rêve ou Nid, dotée au verso d'une valeur de *Repousse* `1`, `2` ou `1 + 1`) traverse exactement **trois états** :

1. **Recto non construite ($2$ places sur sa frontière) :** Peut recevoir jusqu'à $2$ Défenseurs à l'Étape 2 si son emplacement d'accueil est disponible :
   * **Gardien :** au moins $1$ des $2$ emplacements de son déclencheur imprimé est libre sur *La Piste des Gardiens* ;
   * **Rêve :** la **colonne `6` est libre de Rêve** sur *La fumée du cigare* ;
   * **Nid :** il existe au moins une parcelle survivante sans machine ni autre Nid sur l'un des $2$ rayons bordant sa frontière.
2. **Construite, active :** Mise en jeu à l'Étape 3 dès qu'elle réunit $2$ Défenseurs (qui rentrent aussitôt en main) — un Gardien est posé droit sur un emplacement libre de son déclencheur, **un Rêve est toujours posé en colonne `6`**, et un Nid sur une parcelle survivante sans machine ni autre Nid de l'un des $2$ rayons de sa frontière. Elle agit depuis cet emplacement et peut être démontée vers sa frontière face Recto par **Le Patron** (§ 9) — ou par l'ouverture d'une Route sur sa parcelle s'il s'agit d'un Nid.
3. **En *Repousse* (verso visible sur sa frontière, définitif) :** Acquise uniquement par **Dérive hors de la colonne `1`** (Rêve lors du passage sur la colonne `1`, § 8.4.B) ou par **Enracinement** à l'Accalmie (Gardien incliné ou Nid, Étape 5.1). Immunisée contre Le Patron, elle convertit ses Souches survivantes au décompte final et compte (pour les seuls Rêves et Gardiens) dans la victoire anticipée de sa famille (§ 10.1).

---

## 7. Les six Peuples : pouvoirs natifs et accessoires

### 7.1. Mammifères (`M`) — Le Duel (barrage d'entrée)

* **Pose à l'Étape 2 :** $1$ jeton **Duel** mono-face (débute en réserve devant `M`). Lorsque `M` pose un Défenseur sur une parcelle survivante de forêt (en $1^\text{re}$ ou en $2^\text{e}$ vague), il peut poser le Duel depuis sa réserve ou le déplacer depuis une autre parcelle jusque sur la parcelle de ce Défenseur.
* **Effet de barrage :** Lors d'une avancée vers le cœur, **aucune machine ne peut avancer sur la parcelle du Duel** (elle reste sur sa parcelle de départ ; une machine qui se trouvait déjà sur la parcelle du Duel peut en revanche la quitter normalement). Le Duel n'empêche jamais une frappe, un *Recul* ni un *Repli*.
* **Persistance :** Reste en place après une Parade, un Piège et au Ménage. Retourne dans la réserve de `M` uniquement si une **Percée** touche sa parcelle ou si elle devient une Route.

### 7.2. Reptiles (`R`) — Les Pièges (embuscades répulsives)

* **Circuit fermé de $2$ jetons Piège :** $1$ *Piège fondateur* posé sur le rayon `R` à la mise en place + $1$ jeton en réserve visible devant `R` ($\text{Pièges en forêt} + \text{Réserve} = 2$ ; **max $1$ Piège par parcelle**). Sans `R`, aucun Piège n'est en jeu.
* **Pose ou redéploiement (Étape 5.1 — Accalmie des Tours 1 à 6) :** En guise d'unique action d'Accalmie du tour, `R` prend $1$ Piège dans sa réserve *(ou, si ses $2$ Pièges sont déjà en forêt, prend l'un de ses Pièges en forêt)* et le pose sur une autre parcelle survivante de **n'importe quel rayon de la table**, sans machine ni autre Piège, portant **au moins $1$ Défenseur présent** (de tout Peuple ; ce pion reste sur place).
* **Déclenchement au combat :** Dès qu'une machine cible une parcelle portant un Piège, **la frappe est annulée**, le Piège retourne dans la réserve de `R`, tous les Défenseurs, Insectes et Duel présents sur la parcelle **restent intacts sur place**, **la machine attaquante Recule immédiatement d'$1$ parcelle survivante vers la bordure** (à la place de son mouvement post-frappe ; si elle portait une Altération, elle rend son jeton d'Altération sans reculer une seconde fois), et le déclencheur **Furtivité** s'allume (si $A \ge 1$). Hors déclenchement ou création de Route, un Piège reste en place d'un tour sur l'autre.

### 7.3. Oiseaux (`O`) — Agilité aux 2 dés, Vigie et Ralliement élargi

* **Agilité aux $2$ dés (Tours 1 à 7) :** `O` pioche $1$ jeton au sac comme tout joueur, mais lance toujours **$2$ dés** sous son paravent. S'il a pioché un jeton Machine, il choisit librement à l'Engagement lequel de ses $2$ dés fixe la colonne de cette machine.
* **Vigie (fin de l'Étape 1) & Ralliement élargi (Étape 2, $1^\text{re}$ vague) :** À la fin de l'Étape 1 (avant la Pose muette), `O` peut déplacer la figurine **Vigie** devant n'importe quel rayon survivant (ou la laisser sur place). Lors de la **$1^\text{re}$ vague** de l'Étape 2, **tout joueur autour de la table peut poser son $1^\text{er}$ Défenseur sur n'importe quelle parcelle survivante du rayon de la Vigie AINSI QUE sur toute tuile Recto à accueil disponible des $2$ frontières encadrant ce rayon**.

### 7.4. Humains (`H`) — Entraide universelle dès la $1^\text{re}$ vague

* Dès la **$1^\text{re}$ vague** de l'Étape 2, `H` ignore toute restriction de rayon ou de frontière et peut poser son $1^\text{er}$ Défenseur sur toute cible légale de la table entière (toute parcelle survivante de tout rayon, toute place libre sur une tuile Recto à accueil disponible de toute frontière, toute place libre sur un Rêve actif).

### 7.5. Entités (`E`) — Réserve d'Altération, Envoûtement et Marche arrière

* **Circuit fermé de $3$ jetons :** $1$ *Altération fondatrice* posée sur une machine du rayon `E` à la mise en place + $2$ jetons en **Réserve d'Altération** publique ($\text{Altérations sur machines} + \text{Réserve} = 3$ ; max $1$ par machine).
* **Envoûtement (Étape 4.B, sur un Rêve à $2$ Défenseurs) :** Lorsqu'un Rêve défendu par **$2$ Défenseurs** **Étouffe $1$ machine active** de sa colonne *et* qu'au moins **$1$ des deux Défenseurs présents appartient à `E`**, `E` **Altère** immédiatement cette machine tout juste étouffée ($1$ jeton de sa Réserve posé sur la figurine de cette machine en forêt ; ignoré si elle porte déjà une Altération ou si la Réserve est vide).
* **Effet au combat :** À sa prochaine attaque, la machine altérée déraille en **Marche arrière** (§ 4.4), puis rend son jeton à la Réserve d'Altération.

### 7.6. Insectes (`I`) — L'Essaim

* **Circuit fermé de $5$ jetons :** $2$ *Insectes fondateurs* posés sur le rayon `I` à la mise en place + $3$ en réserve publique ($\text{Insectes en forêt} + \text{Réserve} = 5$). Dans le Cœur, un Insecte en jeu occupe toujours une parcelle survivante de forêt (sans plafond par parcelle) et ne remplace jamais un Défenseur hors forêt ni à l'Accalmie.
* **Éclosion et Parade :** À l'Engagement (Étape 4.A), chaque Nid actif **Éclot** gratuitement (*Pondre 1* sur sa parcelle ou une parcelle survivante adjacente de son rayon, *Routes sautées*). Lors d'une attaque non piégée, les Insectes présents sur la parcelle ciblée complètent ou assurent la **Parade classique** (§ 8.4.B) — et allument **Entraide** lorsqu'au moins $1$ Insecte défaussé complète le(s) Défenseur(s) d'au moins un allié. Les Insectes non défaussés survivent aux Percées (tant que la parcelle ne devient pas une Route) et restent en place au Ménage.

---

## 8. Séquence canonique du tour en 5 Étapes (passage unique)

### 8.1. Vue d'ensemble

* **Paravents fermés :** **Étape 1** (*Menace : pioche, dé et Vigie*) $\to$ **Étape 2** (*Pose muette en 2 vagues*) $\to$ **Étape 3** (*Constructions*).
* **Paravents ouverts :** **Étape 4** (*Engagement et Passage unique des colonnes `1 → 6`*) $\to$ **Étape 5** (*Accalmie, Bilan, Ménage et retournement de Colonne*).

### 8.2. Étape 1 — Menace : pioche, dé et Vigie (paravents fermés)

1. **Pioche et cas immédiat du Patron :** Chaque joueur pioche $1$ jeton dans le sac opaque :
   * S'il tire un jeton d'un rayon déjà rasé, il l'écarte dans la boîte et repioche aussitôt.
   * S'il tire **Le Patron**, il le révèle **immédiatement**, le pose à découvert devant son propre rayon (§ 9), et **repioche aussitôt** $1$ jeton dans le sac pour son paravent.
   * Il garde secret derrière son paravent le jeton retenu (**jeton Machine** ou **Défenseur saboteur**). *(Même s'il a pioché son propre Défenseur saboteur, ce pion constitue son tirage secret du tour et reste sous son paravent jusqu'à l'Étape 4).*
2. **Dé sous paravent :** Chaque joueur lance **$1$ dé** (`2` dés pour `O`) et le garde caché derrière son paravent — **y compris s'il a pioché un Défenseur saboteur**, afin de ne rien révéler.
3. **Orientation de la Vigie *(si `O` joue)* :** `O` peut déplacer la **Vigie** devant n'importe quel rayon survivant (ou la laisser en place).

### 8.3. Étape 2 — Pose muette en deux vagues simultanées (paravents fermés)

Silence tactique complet. Tout pion lâché sur un emplacement légal est **définitivement posé** pour le tour (en cas de geste simultané sur une dernière place libre, priorité dans l'ordre `M → O`). Chaque tuile Recto constructible et chaque Rêve actif comporte au maximum **$2$ places**.

* **1re vague simultanée — $1^\text{er}$ Défenseur *(tous les joueurs participent)* :** Chacun pose simultanément $1$ Défenseur de sa main sur :
  * toute parcelle survivante de **son propre rayon** (ou de tout rayon si le sien est rasé) ;
  * une place libre (`< 2` pions) sur une **tuile Recto non construite de l'une de ses $2$ frontières** dont l'accueil est disponible (colonne `6` libre de Rêve pour un Rêve ; $\ge 1$ des $2$ emplacements de son déclencheur libre pour un Gardien ; parcelle libre sans machine ni Nid sur l'un des $2$ rayons pour un Nid) ;
  * toute parcelle survivante du **rayon de la Vigie** ou toute place libre sur une tuile Recto à accueil disponible des **$2$ frontières encadrant le rayon de la Vigie** (*Ralliement élargi*, si `O` joue) ;
  * une place libre (`< 2` pions) sur un **Rêve actif** présent sur *La fumée du cigare* ;
  * *Accès universel des Humains (`H`) :* dès cette $1^\text{re}$ vague, `H` peut poser son pion sur toute cible légale de la table entière.
* **2e vague simultanée — $2^\text{e}$ Défenseur *(dès que tous les pions de la $1^\text{re}$ vague sont posés)* :** Tout joueur ayant un $2^\text{e}$ Défenseur en main le pose simultanément sur **n'importe quelle cible légale de la table entière** *(un joueur dont le $2^\text{e}$ Défenseur est actuellement dans le sac passe cette vague)*.
* **Duel (`M`) :** Lorsqu'il pose un Défenseur sur une parcelle de forêt (en $1^\text{re}$ ou en $2^\text{e}$ vague), `M` peut y poser ou y déplacer son jeton **Duel** (§ 7.1).

### 8.4. Étape 3 — Constructions (paravents fermés)

1. **Constructions (ordre `M → O` des gouverneurs) :** Toute tuile Recto réunissant **$2$ Défenseurs** est construite sur son emplacement actif (**colonne `6`** pour un Rêve, emplacement libre de son déclencheur pour un Gardien, parcelle survivante sans machine ni autre Nid sur l'un des $2$ rayons de la frontière pour un Nid).
   * Si les $2$ bâtisseurs appartiennent à **$2$ Peuples distincts** (et que $A \ge 1$), allumer le déclencheur **Entraide** *(un Gardien tout juste construit sur Entraide peut s'y activer s'il est choisi, sauf si l'équipe préfère activer un autre Gardien déjà présent selon la règle d'ordre § 5.3 — plus simplement, l'allumage d'Entraide est résolu juste après la pose de la tuile construite et le retour en main de ses $2$ bâtisseurs)*.
   * Ses $2$ bâtisseurs rentrent aussitôt en main. *(Si deux Rêves ont réuni $2$ Défenseurs au même tour alors que la colonne `6` était libre, seul le premier dans l'ordre `M → O` prend la colonne `6` ; le second ne peut plus être construit).*
2. **Nettoyage des frontières :** Tout Défenseur resté seul (`1/2`) sur une frontière (ou sur une tuile dont le dernier emplacement d'accueil vient d'être pris) **rentre immédiatement en main**.

### 8.5. Étape 4 — Engagement et Passage unique des colonnes `1 → 6` (paravents ouverts)

Tous les paravents s'ouvrent simultanément.

#### A. Engagement unique

1. **Jetons Machine :** Chaque joueur ayant révélé un **jeton Machine** le pose directement sur la **colonne indiquée par son dé** (`O` choisit l'un de ses $2$ dés) et reprend son ou ses dés. *(Toutes les machines appelées s'engagent, Altérées comprises).*
2. **Défenseurs saboteurs (ordre `M → O` des joueurs les ayant révélés) :** Chaque joueur ayant révélé un **Défenseur saboteur** reprend son dé sans engager de machine, fait **Reculer** d'$1$ parcelle survivante vers la bordure une machine de **son propre rayon ou d'un rayon voisin**, allume le déclencheur **Furtivité** (si $A \ge 1$), puis rend immédiatement ce Défenseur **dans la main de son propriétaire**.
3. **Éclosion des Nids *(si `I` joue)* :** Dans l'ordre choisi par `I`, chaque Nid actif en forêt applique son éventuel pouvoir d'Éclosion autour de son ***Pondre 1*** (sur sa propre parcelle ou une parcelle survivante adjacente de son rayon, *Routes sautées*).

#### B. Passage unique de la colonne `1` à la colonne `6`

Parcourir les colonnes dans l'ordre strict **`1 → 2 → 3 → 4 → 5 → 6`**. Sur chaque colonne $c$ :

* **B1. Action du Rêve de la colonne $c$ *(s'il y a un Rêve en colonne $c$ portant $1$ ou $2$ Défenseurs)* :**
  1. **Étouffement ou Dérive :**
     * **Avec $1$ seul Défenseur (*Mode Dérive*) :** Aucun Étouffement ; le Rêve dérivera au point 3.
     * **Avec $2$ Défenseurs (*Mode Étouffement*) :** S'il y a **au moins $1$ jeton Machine** sur cette colonne $c$, le gouverneur du Rêve en choisit **$1$ et l'Étouffe** (ce jeton Machine **retourne directement dans le sac opaque**), déclenche l'**Envoûtement** si au moins $1$ des deux Défenseurs appartient à `E` (`E` Altère cette machine en forêt, § 7.5), et **le Rêve ne dérive pas au point 3**. *(S'il n'y a **aucun** jeton Machine sur la colonne $c$, les $2$ Défenseurs basculent en Mode Dérive).*
  2. **Fenêtre « Rêve » :** Application éventuelle du pouvoir inscrit sur la tuile Rêve.
  3. **Dérive *(uniquement en Mode Dérive)* :**
     * Si $c = 1$ : le Rêve quitte la piste et retourne définitivement sur sa frontière d'origine, **face *Repousse* visible**.
     * Si $c \in \{2..6\}$ et que la colonne $c - 1$ (déjà résolue ce tour) est **libre de Rêve** : le Rêve **Glisse** sur la colonne $c - 1$ (où il ne se réactivera pas ce tour, puisque le passage va de `1` vers `6`) ; si $c - 1$ porte déjà un Rêve, il reste en colonne $c$.
  4. **Clôture du Rêve :** Notez si les $2$ Défenseurs présents appartenaient à **$2$ Peuples distincts**, faites-les **rentrer immédiatement en main**, puis (le cas échéant et si $A \ge 1$) allumez le déclencheur **Entraide**.

* **B2. Frappes des machines restantes de la colonne $c$ *(ordre `M → O` du rayon de la machine, puis `Abatteuse → Bulldozer`)* :**
  Chaque machine dont le jeton occupe encore la colonne $c$ exécute la **Fiche de frappe en 6 points** :
  1. **Cible et Seuil :**
     * Si la machine porte une **Altération** (*Marche arrière*, § 4.4) : cible = **Derrière** (rabattue *Sur place* sans parcelle survivante vers la bordure) ; $\text{Seuil} = \text{Chiffre gravé} + 0$.
     * Sinon : cible et modificateur de Seuil (`+0` ou `+1`) selon la face actuellement visible de la tuile Colonne $c$ (§ 4.2 / § 4.3).
  2. **Interception par un Piège ?** Si la parcelle ciblée porte $1$ **Piège** (`R`) : la frappe est annulée. Le Piège retourne dans la réserve de `R` ; Défenseurs, Insectes et Duel présents restent intacts sur place ; **la machine attaquante Recule d'$1$ parcelle survivante vers la bordure** (*Routes sautées* ; si elle portait une Altération, elle rend son jeton d'Altération à `E` sans reculer une seconde fois) ; allumer **Furtivité** (si $A \ge 1$). Fin de la frappe de cette machine.
  3. **Balayage des Défenseurs & Parade classique ?** Soit $D$ le nombre de Défenseurs présents sur la parcelle ciblée et $I_{\text{p}}$ le nombre d'Insectes présents.
     * **Tous les $D$ Défenseurs présents rentrent immédiatement dans la main de leurs propriétaires.**
     * Si $D + I_{\text{p}} \ge \text{Seuil}$ : **la Parade classique réussit**. Défausser vers la réserve de l'Essaim exactement $I_{\text{dép}} = \max(0, \text{Seuil} - D)$ Insectes de la parcelle (le Duel et les Insectes restants demeurent en place). Effectuer le mouvement du point 5, puis (si $A \ge 1$) allumer **Parade**, suivi d'**Entraide** si les pions ayant contribué ($D$ Défenseurs rentrés en main + $I_{\text{dép}}$ Insectes effectivement défaussés) proviennent d'**au moins $2$ Peuples distincts**. Fin de la frappe de cette machine.
  4. **Percée :** *(Exécutée si $D + I_{\text{p}} < \text{Seuil}$ ; les $D$ Défenseurs sont déjà rentrés en main au point 3, et les $I_{\text{p}}$ Insectes restent sur la parcelle tant qu'elle survit).*
     * Retirer un éventuel **Duel** vers la réserve de `M`.
     * **Vérifier Le Patron avant d'appliquer les dégâts :** Si **Le Patron** se dresse devant ce rayon **ET** que la parcelle ciblée porte **au moins $1$ Arbre debout**, la Percée déclenche la sanction du Patron (§ 9) : infliger une **Coupe rase** intégrale de la parcelle ciblée. Sinon, appliquer une **Coupe rase** si la cible est le *Dernier Rempart*, ou les **dégâts en un seul geste** hors Dernier Rempart (§ 4.1 : retirer $1$ Arbre debout — ou $1$ Souche pour l'Abatteuse s'il n'en reste plus —, puis l'Abatteuse couche le reste en Souches et le Bulldozer retire toutes les Souches).
     * Si la parcelle tombe à $0$ Arbre et $0$ Souche, la convertir en **Route Forestière** (§ 3.2).
     * Si $A \ge 1$, **coucher le pion Témoin d'Éveil**.
     * Si la sanction du **Patron** s'est déclenchée sur cette Percée : le Peuple de ce rayon **démonte $1$ de ses tuiles construites actives** vers sa frontière (face Recto ; si c'est un Rêve situé sur une colonne non encore résolue, ses éventuels Défenseurs rentrent aussitôt en main), puis le jeton **Le Patron retourne directement dans le sac opaque** (§ 9).
  5. **Mouvement post-frappe *(Parade classique ou Percée)* :**
     * **Si la machine porte une Altération (*Marche arrière*) :** Elle **Recule** d'$1$ parcelle survivante vers la bordure (*Routes sautées*), puis **rend son jeton d'Altération** à la réserve de `E`.
     * **Sinon :** Si la face active de la colonne $c$ est **Enfoncement** ou **Incursion** et que la machine n'occupait **pas** déjà son *Dernier Rempart* avant la frappe, elle **avance d'$1$ parcelle survivante vers le cœur** comptée depuis sa parcelle actuelle (*Routes sautées*), sauf si cette parcelle d'arrivée porte le **Duel** (ou s'il n'existe plus de parcelle survivante vers le cœur).

* **B3. Nettoyage immédiat de la colonne $c$ :** Dès que toutes les machines de la colonne $c$ ont frappé, remettre **tous les jetons Machine de la colonne $c$ directement dans le sac opaque** d'un seul geste, puis passer à la colonne suivante.

### 8.6. Étape 5 — Accalmie, Bilan, Ménage et Retournement de Colonne

* **Test immédiat de fin du Tour 7 :** Si **les $6$ tuiles Colonne sont déjà toutes sur leur face finale**, on est à la fin du Tour 7 : il n'y a ni Accalmie ni Ménage — procéder directement au **décompte final** (§ 10.2).
* **Sinon *(Tours 1 à 6 : il reste au moins $1$ tuile Colonne sur sa face initiale)* :**
  1. **5.1 — Accalmie :** Dans l'ordre `M → O`, chaque Peuple peut effectuer **au plus $1$ action** (ou passer), en s'appuyant sur les Défenseurs encore **présents** en forêt :
     * **S'infiltrer en Sabotage *(tout Peuple)* :** Prendre **$1$ de ses propres Défenseurs** présent en forêt et le glisser dans le **sac opaque**, **uniquement si son autre Défenseur est visible** (dans sa main ou en forêt).
     * **Poser ou déplacer $1$ Piège *(`R` uniquement)* :** Prendre $1$ Piège dans sa réserve (ou en forêt si les $2$ y sont déjà) et le poser sur une autre parcelle survivante de **tout rayon**, sans machine ni Piège, portant **$\ge 1$ Défenseur présent** de tout Peuple (ce Défenseur reste sur place).
     * **Enraciner $1$ Gardien incliné *(gouverneur animal)* :** Faire **rentrer en main $1$ Défenseur présent** (de tout Peuple) sur une parcelle de l'un des $2$ rayons bordant la frontière de ce Gardien incliné à $90^\circ$, et retourner définitivement ce Gardien sur sa frontière, **face *Repousse* visible**.
     * **Enraciner $1$ Nid actif *(`I` uniquement)* :** Faire **rentrer en main $1$ Défenseur présent** (de tout Peuple, $0$ Insecte) sur **la parcelle même de ce Nid**, et retourner définitivement ce Nid sur sa frontière, **face *Repousse* visible**.
     *(Un Défenseur ayant permis à `R` de poser un Piège reste sur place et peut donc être utilisé juste après dans la même Accalmie pour s'infiltrer en Sabotage ou pour un Enracinement).*
  2. **5.2 — Bilan (Tours 1 à 6) :** Tester les deux conditions de victoire anticipée (§ 10.1). Si l'une est atteinte, la partie s'achève immédiatement sur le décompte final (§ 10.2).
  3. **5.3 — Ménage et Retournement de Colonne :**
     * Tous les Défenseurs encore présents en forêt rentrent dans la main de leurs propriétaires *(Le Patron éventuellement dressé devant un rayon **reste en place**)* ;
     * Si $A \ge 1$, redresser droits tous les Gardiens inclinés ainsi que le pion **Témoin d'Éveil** ;
     * **Retourner sur sa face finale la tuile Colonne encore sur sa face initiale la plus à gauche** (`1` en fin de Tour 1, `2` en fin de Tour 2 $\dots$ `6` en fin de Tour 6).

---

## 9. Le Patron (récapitulatif intégral)

* **Dans le sac dès le Tour 1 :** Le jeton *Le Patron* démarre la partie dans le sac opaque avec les $2N$ jetons Machine. Il ne va jamais sur une colonne et n'engage aucune machine supplémentaire.
* **Révélation immédiate et repioche (Étape 1) :** Dès qu'un joueur pioche *Le Patron* à l'Étape 1, il le pose **immédiatement à découvert** devant son propre rayon (éventuellement surmonté de sa figurine pour la visibilité) et **repioche aussitôt** un jeton dans le sac pour son paravent. L'équipe connaît donc le rayon menacé avant de poser ses Défenseurs à l'Étape 2.
* **Persistance inter-tours :** Tant qu'aucune Percée n'abat d'Arbre debout sur ce rayon, *Le Patron* **reste en place devant ce rayon au Ménage** (et n'est donc plus dans le sac aux tours suivants). Si ce rayon finit entièrement rasé par ailleurs (ex. dernière parcelle composée uniquement de Souches rasée sans Arbre debout), *Le Patron* retourne immédiatement dans le sac.
* **Double sanction à la première Percée abattant un Arbre debout :** Dès qu'une machine subit une Percée sur une parcelle de ce rayon qui porte **au moins $1$ Arbre debout** *(une Percée sur une parcelle ne portant plus que des Souches, hors Dernier Rempart avec Arbre debout, ne déclenche pas Le Patron)* :
  1. **Coupe rase immédiate :** La parcelle ciblée subit une **Coupe rase** intégrale (tous ses Arbres debout et toutes ses Souches sont retirés définitivement, ouvrant aussitôt une Route Forestière), même s'il ne s'agissait pas du Dernier Rempart ;
  2. **Démontage d'une tuile active :** Si le Peuple gouvernant ce rayon possède au moins $1$ tuile construite active (Gardien sur un déclencheur, Rêve sur une colonne ou Nid en forêt), il en choisit **exactement $1$ et la démonte** sur sa frontière d'origine, **face Recto non construite** (les tuiles déjà en *Repousse* sont immunisées ; si un Rêve portant encore des Défenseurs sur une colonne non encore atteinte est démonté, ces Défenseurs rentrent aussitôt en main) ;
  3. **Retour au sac :** Le jeton *Le Patron* **retourne immédiatement dans le sac opaque** (la figurine éventuelle est remise de côté).

---

## 10. Fin de partie et décompte

Soit $G_{\text{rep}}$ et $R_{\text{rep}}$ les nombres respectifs de **Gardiens** et de **Rêves** physiquement retournés sur leur verso **Repousse** sur leurs frontières. *(Les Nids en Repousse ne comptent dans aucune condition de victoire anticipée).*

### 10.1. Victoires anticipées (Bilan des Tours 1 à 6)

La partie s'achève immédiatement au Bilan d'un des Tours 1 à 6 si au moins l'une des deux conditions suivantes est vérifiée (co-victoire `SOMMEIL_AND_EVEIL` si les deux le sont simultanément) :

1. **Le Sommeil du Patron** *(actif uniquement si $o \ge 1$, sans condition sur les Percées)* :
   $$R_{\text{rep}} \ge o + 1 \quad (\text{soit } \ge 2 \text{ Rêves si } o = 1 \text{ ; } \ge 3 \text{ Rêves si } o = 2)$$
2. **L'Éveil de la Forêt** *(actif uniquement si $A \ge 1$)* :
   $$G_{\text{rep}} \ge A + 1 \quad \textbf{ET} \quad \text{Aucune Percée durant tout le tour (pion Témoin d'Éveil resté droit)}$$
   *(Soit $\ge 2$ Gardiens si $A = 1$, $\ge 3$ si $A = 2$, $\ge 4$ si $A = 3$).*

* *Propriété d'horloge sur le Cœur à blanc (7 tours) :* Avec l'entrée unique en colonne `6` et une résolution lors du passage de `1` à `6`, un premier Rêve construit au Tour 1 en colonne `6` dérive aux Tours 2 (`col. 5`), 3 (`col. 4`), 4 (`col. 3`), 5 (`col. 2`), 6 (`col. 1`), et ne sort en *Repousse* qu'au passage du **Tour 7** (`0` Rêve en *Repousse* aux Bilans des Tours 1 à 6 sans texte de tuile). *Le Sommeil du Patron* vaut donc **$0\,\%$ par construction sur le Cœur V9 à blanc** et demeure le fruit exclusif des futures tuiles d'accélération de Rêves.

### 10.2. Fin du Tour 7 et décompte final

Au Tour 7 (lorsque les $6$ tuiles Colonne sont sur leur face finale), la partie s'achève directement après le nettoyage de la colonne `6` (sans Accalmie ; un Rêve sorti en *Repousse* de la colonne `1` au début du passage du Tour 7 compte normalement pour convertir ses Souches). Quelle que soit la fin, chaque tuile physiquement en **Repousse** (Gardiens, Rêves **et Nids**) retourne en **Arbres debout** le nombre de Souches survivantes indiqué par son verso sur le ou les rayons désignés (dans la limite des Souches présentes ; une tuile encore construite ne convertit rien), puis l'équipe totalise l'ensemble des **Arbres debout** survivants sur les $N$ rayons.

---

## 11. Interface Cœur / Tuiles V9 (4 Fenêtres, 5 Verbes & Règles directrices)

### 11.1. Liste fermée des 4 Fenêtres de déclenchement

| Fenêtre | Famille autorisée | Moment exact dans la séquence V9 |
| :--- | :--- | :--- |
| **Déclencheur** *(ex-Icône)* | **Gardiens** uniquement | Lorsqu'un événement allume `Parade`, `Furtivité` ou `Entraide` et incline ce Gardien droit (§ 5.3) |
| **Rêve** | **Rêves** uniquement | Point 2 de l'action d'un Rêve défendu lors du passage sur sa colonne (§ 8.5.B1) |
| **Loi passive** | **Rêves** uniquement *(max $2$ dans tout le jeu)* | Effet permanent tant que ce Rêve est actif sur une colonne `1..6` |
| **Éclosion** | **Nids** uniquement | Étape 4.A.3 de l'Engagement, pendant ou juste après le *Pondre 1* du Nid |

### 11.2. Les 5 Verbes officiels du Cœur V9

*(Le verbe « Semer au sac » disparaît avec les jetons Sabotage ; toute action d'un verbe de tuile s'exécute sans jamais rallumer en cascade un déclencheur de Gardien).*

* ***Reculer :*** Déplacer $1$ machine d'$1$ parcelle survivante vers la bordure (*Routes sautées* ; sans effet s'il n'en existe aucune ; n'allume pas *Furtivité*).
* ***Étouffer :*** Retirer de *La fumée du cigare* le jeton Machine d'$1$ machine active et le **remettre directement dans le sac opaque** : elle ne frappe ni n'avance ce tour (et conserve une éventuelle Altération).
* ***Altérer :*** Poser $1$ jeton de la Réserve d'Altération sur $1$ machine en forêt qui n'en porte pas encore (ignoré si la Réserve est vide ou sans cible ; provoquera une *Marche arrière* à sa prochaine attaque).
* ***Glisser un Rêve :*** Déplacer une tuile Rêve vers une colonne libre de Rêve sur *La fumée du cigare* (en emportant ses Défenseurs éventuels ; attention : pendant le passage `1 → 6`, glisser un Rêve non encore résolu vers la droite peut l'amener sur une colonne qui sera résolue plus tard dans le même passage, tandis que le glisser vers une colonne déjà dépassée à gauche ne le réactive pas ce tour — si un texte fait explicitement glisser d'$1$ cran à gauche un Rêve en colonne `1`, il sort en *Repousse* sur sa frontière).
* ***Pondre $k$ :*** Placer jusqu'à $k$ Insectes de la réserve de l'Essaim sur une parcelle survivante désignée ; si la réserve en contient moins de $k$, `I` peut prélever chaque Insecte manquant sur une autre parcelle du plateau (sinon le surplus est ignoré).

### 11.3. Adaptations des règles directrices pour le *Chantier Tuiles* V9

* **Un seul déclencheur franc par Gardien (fin des passerelles) :** Avec $3$ déclencheurs vivants à $2$ places chacun (*Parade*, *Furtivité*, *Entraide*), chaque tuile Gardien porte **un seul déclencheur imprimé**, prioritairement aligné sur l'esprit de son gouverneur (`M` $\to$ *Parade*, `R` $\to$ *Furtivité*, `O` $\to$ *Entraide*) ou croisé avec le Peuple partenaire de sa frontière `X > Y`.
* **Zéro cascade de déclencheurs :** Un effet issu du texte d'une tuile (ex. faire *Reculer* une machine, *Pondre* un Insecte) n'allume jamais lui-même un déclencheur de *La Piste des Gardiens*.
* **Respect strict du plafond du sac :** Aucune tuile ne peut envoyer un Défenseur dans le sac si l'autre Défenseur de ce joueur s'y trouve déjà.

---

## 12. Invariants physiques du Cœur V9 (`M11.1`, `0` défaut exigé)

* **Horloge & Tours :** Exactement $t - 1$ tuiles Colonne retournées sur leur face finale au début du Tour $t \in \{1..7\}$ (en ordre croissant `1` à `t - 1`) ; $0$ Piste des Tours ; décompte final immédiat après la colonne `6` lorsque les $6$ colonnes sont sur leur face finale.
* **Forêt & Percées :** $\text{Arbres debout} + \text{Souches} + \text{Pions retirés} = 11 \times N$ ; $0$ *Frappe à blanc* ; $0$ Débordement latéral ; $0$ machine sur une Route.
* **Sac, Défenseurs & Loi des $2$ places :** $0$ *Défausse du tour* ; pour chaque joueur $j$, $\text{Défenseurs}_j(\text{main}) + \text{Défenseurs}_j(\text{plateau}) + \text{Défenseurs}_j(\text{sac}) = 2$, avec **$\text{Défenseurs}_j(\text{sac}) \in \{0, 1\}$** à tout instant ; $0$ Défenseur couché ; $\le 2$ Défenseurs par tuile Recto et par Rêve actif ; $0$ Défenseur hors forêt au début du passage de la colonne `1` (hors Défenseurs posés sur les Rêves non encore atteints).
* **Le Patron :** $\text{Patron}(\text{sac}) + \text{Patron}(\text{devant un rayon survivant}) = 1$ à tout instant ($0$ Patron sur les colonnes) ; repioche immédiate à l'Étape 1 ; double sanction (*Coupe rase* + démontage d'$1$ tuile active) et retour immédiat au sac dès la $1^\text{re}$ Percée sur une parcelle de ce rayon comptant $\ge 1$ Arbre debout.
* **Piste des Gardiens :** $3$ déclencheurs $\times$ $2$ emplacements max ($\le 2$ Gardiens actifs par déclencheur) ; $1$ allumage incline au plus $1$ Gardien droit ; si $A = 0$, $0$ allumage.
* **Rêves :** Entrée exclusive en colonne `6` ; $\le 1$ Rêve par colonne ; $0\,\%$ de *Sommeil du Patron* sur le Cœur V9 à blanc.
* **Accessoires & Réserves :** $1$ Duel d'entrée seule (`M`) ; $\text{Pièges en forêt} + \text{Réserve} = 2$ si `R` joue ($0$ sinon, $\le 1$ Piège par parcelle) ; $1$ Vigie ouvrant rayon + $2$ frontières en $1^\text{re}$ vague (`O`) ; $\text{Altérations sur machines} + \text{Réserve} = 3$ si `E` joue ($0$ sinon) ; $\text{Insectes en forêt} + \text{Réserve} = 5$ si `I` joue ($0$ sinon) ; $0$ Nid compté dans *Sommeil* ou *Éveil*.

— FIN DU DOCUMENT —