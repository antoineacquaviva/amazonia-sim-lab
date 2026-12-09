# Amazonia : Dernier Rempart — Règles du Cœur V8.1 (hors tuiles)

**Statut du document :** Norme maîtresse scellée du **Cœur V8.1** (consolidation de la V8.0 et des sept décisions d'auteur post-campagne `campagne_v8_0_coeur_blanc` visant à la fois un allègement radical des règles et un socle nu nettement plus ravageur, calibré autour de $50\,\%$ d'arbres sauvés sans texte de tuile). Aucune option n'y demeure ouverte.
**Usage :** Ce document constitue la référence unique du Cœur V8.1 pour le moteur de simulation (`amazonia-sim-lab`), la rédaction du livret de règles et la préparation de l'ultime chantier de refonte intégrale des 30 tuiles (**Chantier Tuiles**).

### Synthèse différentielle `V8.0 → V8.1` (les 7 évolutions scellées)

1. **Disparition totale de la posture des Défenseurs (retour immédiat en main sur toute frappe non piégée) :** Un Défenseur n'est plus jamais couché en forêt. Dès qu'une frappe n'est pas interceptée par un Piège, **tous les Défenseurs présents sur la parcelle ciblée rentrent immédiatement en main**, que la Parade classique réussisse ou que la frappe perce. Tout Défenseur encore présent en forêt lors de l'Accalmie est donc éligible sans distinction de posture.

2. **Abatteuse en miroir du Bulldozer et suppression intégrale de la *Frappe à blanc* :** Hors *Dernier Rempart*, une Percée d'Abatteuse **retourne tous les Arbres debout en Souches, puis retire définitivement $1$ Souche** (y compris parmi celles qu'elle vient de créer). Toute Percée retire désormais au moins $1$ pion de forêt ; la *Frappe à blanc* disparaît du jeu.

3. **Altération en *Marche arrière* au combat (et suppression du tri d'Altération à l'ouverture) :** Une machine portant une Altération s'engage normalement sur sa colonne au Temps 1. Lorsqu'arrive son tour d'attaquer en Étape 5, elle ignore les instructions de sa colonne : elle **frappe *Derrière* à Seuil normal (`+0`)** (rabattue *Sur place* à `+0` s'il n'existe aucune parcelle survivante vers la bordure), **puis Recule d'$1$ parcelle survivante vers la bordure** et rend son jeton d'Altération à la réserve de `E`.

4. **Rêves à $2$ places (« $1$ pion dérive, $2$ pions étouffent $1$ machine »), entrée exclusive en colonne `6` et Chamanes unifiés :**
   * Tous les emplacements hors forêt (tuile Recto à construire, *Campement*, *Rêve* actif) obéissent à la **loi universelle des $2$ places** ($\le 2$ Défenseurs).
   * Un Rêve ne se construit que si la **colonne `6` est libre de Rêve** (et entre toujours en colonne `6`).
   * Au Temps 4 : avec **$1$ Défenseur**, le Rêve **Dérive** d'$1$ colonne libre à gauche sans rien étouffer (ou, s'il occupe déjà la colonne `1`, sort automatiquement en ***Repousse***) ; avec **$2$ Défenseurs**, le Rêve **Étouffe $1$ seule machine active** de sa colonne sans dériver (avec *Envoûtement* si au moins $1$ pion de `E` y participe) — ou **Dérive** d'$1$ colonne libre à gauche (ou en *Repousse* depuis la colonne `1`) s'il n'y a aucune machine active sur sa colonne.
   * Les Humains (`H`) disposent de **$2$ figurines Chamanes identiques** (accès universel à toute la table dès le $1^\text{er}$ Défenseur, sans exception *Tambour / Chant* sur les Rêves).

5. **Suppression du *Nid joker* dans les victoires anticipées :** *Le Sommeil du Patron* compte exclusivement les **Rêves** en *Repousse* ($R_{\text{rep}} \ge o + 1$) et *L'Éveil de la Forêt* exclusivement les **Gardiens** en *Repousse* ($G_{\text{rep}} \ge A + 1$, sans Percée ce tour). Les Nids en *Repousse* servent à convertir leurs Souches au décompte final.

6. **Sabotages tous au Campement à la mise en place :** Le Campement reçoit exactement $N$ Sabotages ($1$ par joueur) et le sac opaque n'en contient **aucun** au départ ($100\,\%$ de machines au Tour 1).

7. **Tirages bonus à machines garanties :** Au Temps 1b de l'Ouverture, on pioche dans le sac **jusqu'à engager effectivement $1$ machine disponible** (Tours 1 à 5) ou **$2$ machines disponibles** (Tours 6 à 8), ou jusqu'à ce que le sac soit vide, en envoyant directement à la *Défausse du tour* tout jeton sans effet tiré au passage (*Le Patron*, *Sabotage*, machine déjà engagée).

### Conventions d'écriture

* **Acte** désigne l'une des $3$ grandes périodes de la Piste des Tours ; **Étape** désigne l'une des $6$ séquences internes d'un tour.
* On écrit exclusivement **colonne** (jamais « rang ») et **marqueur d'engagement** (jamais « dé retenu d'une machine »).
* Les $4$ noms de tactiques des $6$ colonnes sont : **Enfoncement** (`1`), **Incursion** (`2` et `5`), **Revers** (`3`) et **Pilonnage** (`4` et `6`) — le mot **Assaut** étant strictement réservé à l'*Acte 3 — L'Assaut*.
* `M → O` abrège l'ordre universel des Peuples **`M → R → H → E → I → O`**.

---

## 1. Identité du jeu, Peuples et principes

*Amazonia : Dernier Rempart* V8.1 est un jeu coopératif asymétrique à communication muette, de $3$ à $6$ joueurs, en $8$ tours au plus répartis en $3$ Actes. L'équipe cherche à maximiser le nombre d'**Arbres debout** survivant sur ses $N$ rayons au moment du décompte final.

### 1.1. Paramètres de la partie

* **Genre :** Coopératif asymétrique ; aucune concertation verbale ni gestuelle codifiée n'est autorisée pendant l'Étape 2 (*Pose muette*).
* **Joueurs :** $N \in \{3, 4, 5, 6\}$ joueurs assis en cercle ; chaque joueur incarne $1$ Peuple distinct et gouverne $1$ rayon de forêt ($394$ assises orientées distinctes à rotation près).
* **Durée :** $8$ tours au plus, scandés en **3 Actes** :
  * **Acte 1 — La Confrontation** (Tour 1) ;
  * **Acte 2 — Le Patron** (Tours 2 à 5) ;
  * **Acte 3 — L'Assaut** (Tours 6 à 8).
* **Objectif :** Maximiser le total d'**Arbres debout** présents sur l'ensemble des $N$ rayons au décompte final, après application des seules tuiles retournées sur leur verso **Repousse** (maximum théorique : $11 \times N$).
* **Fins anticipées :** *Le Sommeil du Patron* et *L'Éveil de la Forêt*, testés au Bilan de chacun des Tours 1 à 7 (§ 10.1).
* **Principe zéro mémoire cachée (`mem_debt == 0`) :** Tout état actif en cours de partie est intégralement matérialisé sur la table (plus aucun Défenseur couché n'existe dans le jeu) :

| Information de jeu | Matérialisation physique directe en V8.1 |
| :--- | :--- |
| Défenseur disponible en forêt (combat & Accalmie) | Défenseur **présent** sur sa parcelle (s'il subit une frappe non piégée, il rentre aussitôt en main) |
| Gardien s'étant activé ce tour | Tuile Gardien **inclinée à $90^\circ$** sur son icône |
| Percée survenue ce tour (Tours 1 à 7) | Marqueur de Tour **incliné à $90^\circ$** |
| Machine engagée et active ce tour | **Marqueur d'engagement** unique posé sur sa colonne (`1..6`) |
| Machine prête à dérailler en *Marche arrière* | Jeton d'**Altération** posé sur la figurine de la machine en forêt |
| Menace de saccage du Patron active / éteinte | Figurine **Le Patron** dressée **devant le rayon** (active) ou posée **devant le paravent** du joueur visité (éteinte, repère du rayon conservé) |
| Rayon ouvert au Ralliement | Figurine **Vigie** dressée devant ce rayon |
| Intention sur un Rêve actif (`2` places max) | **$1$ Défenseur** = Dérive (ou *Repousse* en col. `1`) · **$2$ Défenseurs** = Étouffe $1$ machine sans dériver |
| Tuile construite ou en *Repousse* | Tuile sur son emplacement actif, ou verso *Repousse* visible sur sa frontière |
| Jetons du sac déjà résolus ce tour | **Défausse du tour** (pile ouverte à côté du sac) |
| Acte en cours | Case du marqueur de Tour ; $2^\text{e}$ dé des joueurs (hors `O`) rangé dans la boîte dès la case `6` |

### 1.2. Les six Peuples et les trois modules

| Code | Peuple | Tuiles gouvernées | Module | Composantes natives du Cœur (actives dès le Tour 1) |
| :---: | :--- | :--- | :--- | :--- |
| **`M`** | Mammifères | Gardiens | Gardiens & Éveil | **Duel** mono-face : barrage d'avancée immédiat (§ 7.1) |
| **`R`** | Reptiles | Gardiens | Gardiens & Éveil | **Croc** fondateur (Piège unique de `R`) : embuscade agile à $1$ Défenseur à l'Accalmie (§ 7.2) |
| **`O`** | Oiseaux | Gardiens | Gardiens & Éveil | **$2$ dés au choix** du Tour 1 au Tour 8 ; **Vigie** et **Ralliement** du $1^\text{er}$ Défenseur (§ 7.3) |
| **`H`** | Humains | Rêves | Rêves & Sommeil | **$2$ figurines Chamanes** : entraide universelle sur toute la table dès le $1^\text{er}$ Défenseur (§ 7.4) |
| **`E`** | Entités | Rêves | Rêves & Sommeil | **$3$ Altérations** en circuit fermé : *Altération fondatrice*, *Envoûtement* et déraillement en **Marche arrière** (§ 7.5) |
| **`I`** | Insectes | Nids | Essaim | **$5$ Insectes** en circuit fermé : *Essaim fondateur*, Éclosion autonome, *Harcèlement* et Parade (§ 7.6) |

* **Compteurs de table :** $A \in \{0, 1, 2, 3\}$ désigne le nombre de Peuples animaux (`M`, `R`, `O`) autour de la table ; $o \in \{0, 1, 2\}$ désigne le nombre de Peuples oniriques (`H`, `E`).
* **Étanchéité modulaire :**
  * Si $A = 0$ : *La Piste des Gardiens* et *L'Éveil de la Forêt* sont hors jeu ; **aucune icône ne s'allume jamais**.
  * Si $o = 0$ : aucune tuile Rêve n'est en jeu ; *Le Sommeil du Patron* est inactif.
  * Si `I` est absent : aucun jeton Insecte ni tuile Nid n'est en jeu ; le Temps 3 de l'Ouverture est sauté.
  * Si `E` est absent : aucun jeton d'Altération n'est en jeu ; tout effet *Altérer* est ignoré.
  * Si `M`, `R` ou `O` est absent : son accessoire propre (*Duel*, *Croc* ou *Vigie*) reste dans la boîte (sans `O`, il n'y a pas de *Ralliement*).
* **Pool de tuiles ($2 \times N$ tuiles, $100\,\%$ publiques dès la mise en place) :** La frontière entre deux voisins `X` et `Y` porte $2$ tuiles orientées : `X > Y` (gouvernée par `X`) et `Y > X` (gouvernée par `Y`). Chaque joueur gouverne exactement $2$ tuiles appartenant à la famille de son Peuple.

### 1.3. Ordre universel et gouvernance unitaire

* **Ordre fixe des Peuples :** **`M → R → H → E → I → O`**. Sur un même rayon : **`Abatteuse → Bulldozer`** (jamais inversé).
* Cet ordre unique régit sans vote : la pioche en cas de pénurie théorique (Étape 1), les constructions simultanées (Étape 3), les Sabotages (Temps 2), les attaques à colonne égale (Étape 5) et l'Accalmie (Étape 6.1).
* **Gouvernance unitaire :** Toute décision relative à une tuile appartient à son seul Peuple gouverneur ; toute décision de rayon (Piège personnel, action d'Accalmie) au propriétaire de ce rayon ; tout usage d'un accessoire ou d'une réserve à son seul Peuple.

### 1.4. Les quatre Règles d'or

1. **Primauté de la tuile :** Le texte d'une tuile l'emporte sur le Cœur, pour sa seule portée.
2. **L'impossible s'ignore :** Un effet s'applique autant qu'il le peut ; la part impossible est ignorée, sans compensation.
3. **Une tuile agit depuis son emplacement :** Une tuile construite n'agit que depuis son emplacement actif (icône, colonne ou parcelle). Dès qu'elle le quitte (démontage, sortie en *Repousse*, Enracinement), tous ses effets cessent immédiatement, Loi passive comprise. En *Repousse*, elle n'a d'autre effet que son verso.
4. **Simultanéité :** Ordre fixe `M → R → H → E → I → O` ; sur un même rayon, `Abatteuse → Bulldozer` ; un même Peuple ordonne librement ses propres effets simultanés.

---

## 2. Matériel et mise en place

### 2.1. Inventaire du matériel

| Élément | Quantité | Précisions |
| :--- | :--- | :--- |
| Rayons de forêt | $N$ rayons de $5$ parcelles | Chiffres gravés `1 - 2 - 2 - 3 - 3` de la bordure (`p = 1`) au cœur (`p = 5`) |
| Pions Arbre debout / Souche | $11$ par rayon ($11 \times N$) | Recto-verso ; aucune réserve supplémentaire |
| Figurines de machines | $2$ par rayon | $1$ Abatteuse et $1$ Bulldozer par rayon |
| Jetons Machine | $2$ par rayon | Piochés au sac ; servent directement de marqueur d'engagement |
| Jeton & Figurine **Le Patron** | $1$ jeton + $1$ figurine | Jeton en attente sur la case `2` au départ ; figurine de bordure |
| Jetons **Sabotage** | **$N$ jetons** ($1$ par joueur) | **Tous placés sur *Le Campement* à la mise en place** ($0$ dans le sac au départ) |
| Sac opaque & Défausse du tour | $1$ sac | La *Défausse du tour* est une pile ouverte posée à côté du sac |
| **Le Campement** | $1$ tuile commune | Dépôt à $2$ places |
| ***La fumée du cigare*** | $1$ piste fixe | $6$ colonnes imprimées en dur (`1` à `6`) ; entrée des Rêves en colonne `6` |
| Piste des Tours & marqueur | $1$ piste (`1` à `8`) + $1$ pion | Bascules imprimées sur les cases `2` et `6` ; rappel « $2$ machines bonus » sur `6–8` |
| ***La Piste des Gardiens*** | $1$ piste à $6$ icônes | Utilisée uniquement si $A \ge 1$ |
| Défenseurs (`Réflexion / Définitif`) | $2$ par joueur | Pour `H` : **$2$ figurines Chamanes identiques** ; aucune posture couchée en jeu |
| Paravents | $1$ par joueur | — |
| Dés à $6$ faces | $2$ par joueur + $2$ dés du sac | Les $2$ dés du sac servent aux tirages bonus T1–T8 ; le $2^\text{e}$ dé des joueurs (hors `O`) est rangé à l'Acte 3 |
| Pièges personnels | $1$ par rayon (sauf `R`) | Le **Croc** tient lieu de Piège personnel du rayon `R` |
| Accessoires animaux (`M, R, O`) | $1$ **Duel** · $1$ **Croc** · $1$ **Vigie** | Présents uniquement si leur Peuple respectif joue |
| Réserve d'Altération (`E`) | $3$ jetons | Circuit fermé, uniquement si `E` joue |
| L'Essaim (`I`) | $5$ jetons Insecte | Circuit fermé, uniquement si `I` joue |
| Tuiles | $2 \times N$ tuiles | $2$ par frontière active (Recto à $2$ places / Verso *Repousse*) |

### 2.2. Procédure de mise en place

1. Asseoir les $N$ joueurs autour du plateau. Le **sens horaire** (vu du dessus du plateau, comme le sens de jeu usuel) oriente les Débordements de la colonne `2`, et le **sens antihoraire** ceux de la colonne `5`.
2. Garnir chaque rayon de ses $11$ pions **Arbre debout** (`1, 2, 2, 3, 3` de `p = 1` à `p = 5`).
3. Poser sur chaque rayon son **Bulldozer en `p = 2`** et son **Abatteuse en `p = 3`** (`p = 1, 4, 5` sont libres).
4. Placer les $2 \times N$ tuiles sur leurs frontières respectives, **face Recto non construite** (`0` tuile sur les pistes ou en forêt).
5. Placer **$N$ Sabotages** ($1$ par joueur) sur *Le Campement*, et mettre dans le sac opaque **uniquement les $2 \times N$ jetons Machine** ($0$ Sabotage dans le sac au départ). Poser les $2$ dés du sac à côté du sac.
6. Poser le **jeton Le Patron** en attente sur la **case `2`** de la Piste des Tours, la **figurine Le Patron** de côté, et le **marqueur de Tour** droit sur la **case `1`**.
7. Remettre à chaque joueur son paravent, ses $2$ Défenseurs, ses $2$ dés, et — sauf pour `R` — le **Piège personnel** de son rayon en réserve visible.
8. Mettre en place les fondations des Peuples présents :
   * **`M` (Mammifères) :** pose le jeton **Duel** dans sa réserve visible.
   * **`R` (Reptiles) :** pose son **Croc fondateur** sur une parcelle survivante de son propre rayon au choix (`p = 1` à `p = 5`, y compris sous une machine).
   * **`O` (Oiseaux) :** dresse la figurine **Vigie** au bord du plateau devant son propre rayon.
   * **`H` (Humains) :** prend ses $2$ figurines distinctives de **Chamanes** ; aucune fondation sur le plateau.
   * **`E` (Entités) :** pose $1$ **Altération fondatrice** sur l'une des deux machines de son propre rayon (`p = 2` ou `p = 3`) ; les $2$ jetons restants forment sa **Réserve d'Altération** publique.
   * **`I` (Insectes) :** pose son **Essaim fondateur** (**$2$ Insectes**) sur une ou deux parcelles de son propre rayon (`p = 1` à `p = 5`) ; les $3$ jetons restants forment la **réserve de l'Essaim** publique.

---

## 3. Topologie de la forêt, Routes Forestières et Dernier Rempart

### 3.1. Rayons, parcelles survivantes et directions

* Une parcelle est dite **survivante** tant qu'elle porte au moins $1$ Arbre debout ou $1$ Souche.
* **Vers le cœur** signifie à indice `p` croissant (`1 → 5`) ; **vers la bordure** signifie à indice `p` décroissant (`5 → 1`). Tout déplacement, visée, recul, repli ou ponte adjacente le long d'un rayon **saute les Routes Forestières**.
* Les **rayons voisins** d'un rayon sont les deux rayons qui lui sont immédiatement adjacents dans le cercle ($1^\text{er}$ voisin horaire `↻` et $1^\text{er}$ voisin antihoraire `↺`), même si l'un d'eux est rasé. Un rayon est dit **rasé** lorsqu'il ne compte plus aucune parcelle survivante.

### 3.2. Routes Forestières

* **Création :** Dès qu'une parcelle tombe à **$0$ Arbre debout et $0$ Souche**, elle devient définitivement une **Route Forestière** (ce n'est plus une parcelle) :
  * tout **Nid** présent retourne sur sa frontière d'origine, face Recto (reconstructible) ;
  * tous les **Défenseurs** éventuellement présents rentrent immédiatement en main ;
  * tout **Piège** (Piège personnel ou Croc), **Duel** ou **Insecte** présent retourne dans sa réserve respective ;
  * toute **machine** présente sur cette case se **replie** sur la $1^\text{re}$ parcelle survivante vers la bordure (ou, s'il n'en existe aucune vers la bordure, sur la $1^\text{re}$ parcelle survivante vers le cœur) — à l'exception d'une machine attaquante qui effectue immédiatement son mouvement post-frappe (avancée vers le cœur en colonnes `1, 2, 5` non bloquée, ou recul vers la bordure en *Marche arrière*, § 8.6).
* **Destruction complète d'un rayon (rayon rasé) :** Lorsqu'un rayon n'a plus aucune parcelle survivante, ses deux figurines de machines sont définitivement retirées du jeu (leurs marqueurs d'engagement éventuels sur la piste sont retirés et leur éventuelle Altération retourne dans la Réserve d'Altération), sans jamais fouiller le sac pour chercher leurs jetons (§ 5.1). Si la **Vigie** se dressait devant ce rayon, `O` la déplace aussitôt devant un rayon survivant de son choix.
* **Statut d'une Route :** Une Route est toujours sautée le long d'un rayon et ne peut recevoir ni machine, ni Nid, ni Défenseur, ni Piège, ni Insecte, ni Duel.
* **Zéro écrasement :** L'entrée ou le passage d'une machine sur une parcelle survivante laisse intacts tous les éléments présents (Nid, Insectes, Piège, Duel, Défenseurs).

### 3.3. Le Dernier Rempart

* **Définition dynamique :** Sur chaque rayon non rasé, le **Dernier Rempart** est sa **parcelle survivante la plus proche du cœur** (celle d'indice `p` le plus élevé). Dès que `p = 5` devient une Route, `p = 4` devient immédiatement le nouveau Dernier Rempart du rayon, et ainsi de suite jusqu'à `p = 1`.
* Toute frappe de machine non parée ni piégée qui cible un *Dernier Rempart* inflige une **Coupe rase** (§ 4.1), transformant aussitôt ce Dernier Rempart en Route Forestière et provoquant le repli des machines qui l'occupaient vers la parcelle survivante précédente (qui devient le nouveau Dernier Rempart).

---

## 4. Machines, *La fumée du cigare* et Marche arrière

### 4.1. Familles de machines et dégâts en miroir (zéro frappe sans dégât)

Toutes les machines restent mobiles du Tour 1 au Tour 8. Toute frappe qui n'est ni interceptée par un Piège ni bloquée par une Parade classique est une **Percée** et retire **toujours** définitivement au moins $1$ pion de forêt :

* **Hors Dernier Rempart (dégâts en miroir selon la famille) :**
  * **Abatteuse :** retourne **tous** les *Arbres debout* de la parcelle ciblée sur leur face *Souche*, **puis** retire définitivement du plateau **$1$ *Souche*** de la parcelle ciblée (y compris parmi celles qu'elle vient de créer).
  * **Bulldozer :** retourne **$1$ *Arbre debout*** en *Souche* (s'il y en a au moins $1$), **puis** retire définitivement du plateau **toutes les *Souches*** de la parcelle ciblée (y compris celle qu'il vient de créer).
* **Sur un Dernier Rempart (*Coupe rase*, Abatteuse comme Bulldozer) :** retire simultanément et définitivement **tous les Arbres debout et toutes les Souches** de ce Dernier Rempart (qui devient immédiatement une Route Forestière).

Comme toute parcelle survivante porte au moins $1$ Arbre debout ou $1$ Souche, il n'existe **aucune frappe à blanc** dans le jeu : toute Percée incline le marqueur de Tour à $90^\circ$ aux Tours 1 à 7 et allume l'icône `Alerte`.

### 4.2. La piste des tactiques fixe à 6 colonnes (*La fumée du cigare*)

Hors machine altérée (§ 4.5), chaque colonne dépense le même budget : soit **avancer d'$1$ parcelle vers le cœur à Seuil normal (`+0`)**, soit **rester ancrée sur place à Seuil augmenté (`+1`)**.

| Colonne | Nom officiel | Cible de la frappe | Modif. Seuil | Après la frappe (hors Dernier Rempart initial) | Si la machine occupe déjà son *Dernier Rempart* avant la frappe |
| :---: | :--- | :--- | :---: | :--- | :--- |
| **`1`** | **Enfoncement** | **Sur place** (parcelle occupée) | **`+0`** | **Avance** d'$1$ parcelle survivante vers le cœur | Frappe **Sur place** (*Coupe rase* si Percée) à Seuil `+0` ; **n'avance pas** |
| **`2`** | **Incursion (`↻`)** | **Devant** ($1^\text{re}$ parcelle survivante vers le cœur) | **`+0`** | **Avance** d'$1$ parcelle survivante vers le cœur | **Débordement horaire (`↻`)** sur le *Dernier Rempart* du $1^\text{er}$ rayon voisin horaire, à Seuil `+0`, **sans bouger** |
| **`3`** | **Revers** | **Derrière** ($1^\text{re}$ parcelle survivante vers la bordure ; sinon **Sur place**) | **`+1`** | **Reste sur place** | Frappe **Derrière** (ordinaire, `+1`) sans bouger ; ou **Sur place** (*Coupe rase*, `+1`) si seule parcelle survivante du rayon |
| **`4`** | **Pilonnage** | **Sur place** (parcelle occupée) | **`+1`** | **Reste sur place** | Frappe **Sur place** (*Coupe rase* si Percée) à Seuil `+1`, **sans bouger** |
| **`5`** | **Incursion (`↺`)** | **Devant** ($1^\text{re}$ parcelle survivante vers le cœur) | **`+0`** | **Avance** d'$1$ parcelle survivante vers le cœur | **Débordement antihoraire (`↺`)** sur le *Dernier Rempart* du $1^\text{er}$ rayon voisin antihoraire, à Seuil `+0`, **sans bouger** |
| **`6`** | **Pilonnage** | **Sur place** (parcelle occupée) | **`+1`** | **Reste sur place** | Frappe **Sur place** (*Coupe rase* si Percée) à Seuil `+1`, **sans bouger** |

### 4.3. Formule unique du Seuil de parade

Pour une machine non altérée :
$$\text{Seuil} = \text{Chiffre gravé de la parcelle effectivement ciblée} + \begin{cases} 0 & \text{en colonnes } 1, 2, 5 \text{ (\emph{Enfoncement}, \emph{Incursions})} \\ 1 & \text{en colonnes } 3, 4, 6 \text{ (\emph{Revers}, \emph{Pilonnages})} \end{cases}$$
*(Pour une machine altérée en **Marche arrière**, le modificateur de Seuil est toujours **`+0`**, quelle que soit sa colonne, cf. § 4.5).*

Le Seuil maximal absolu est donc `4` (`3 + 1`, toujours parable même à $3$ joueurs), et tout *Débordement* (`2` ou `5`) comme toute *Marche arrière* se résout à Seuil normal (`+0`, soit au plus `3`).

### 4.4. Loi de la cible, Débordement et « Zéro frappe dans le vide »

* **Lecture $100\,\%$ locale sur la parcelle ciblée :** Chiffre gravé, Piège, Défenseurs présents, Insectes, Duel, statut de *Dernier Rempart*, création de Route et replis, présence de la **figurine Le Patron** devant le rayon de la parcelle ciblée — tout s'évalue exclusivement sur la parcelle visée.
* **Débordement (`↻` en colonne `2`, `↺` en colonne `5`, machine non altérée) :** Lorsqu'une machine non altérée occupe déjà son *Dernier Rempart* au moment de désigner sa cible, elle ne se déplace pas et frappe à distance, de cœur à cœur, le *Dernier Rempart* du $1^\text{er}$ rayon voisin correspondant. Le Patron éventuel est vérifié sur ce rayon voisin frappé.
* **Zéro frappe dans le vide (rabattement *Sur place*) :** S'il n'existe aucune parcelle survivante valide dans la direction visée — **Revers (`3`)** ou **Marche arrière** sans parcelle survivante vers la bordure, ou **Débordement (`2` ou `5`)** vers un $1^\text{er}$ voisin intégralement rasé —, la machine **rabat sa frappe Sur place** en conservant le modificateur de Seuil de son mode de tir (`+1` en *Revers*, `+0` en *Marche arrière* et en *Débordement*), sans avancer ni reculer.

### 4.5. Déraillement d'une machine altérée : la *Marche arrière*

* Une machine portant un jeton d'**Altération** s'engage **normalement** sur sa colonne au Temps 1 de l'Ouverture (elle reçoit son marqueur d'engagement comme toute autre machine et peut être harcelée ou étouffée — si elle est étouffée sur un Rêve, elle ne s'active pas ce tour et **conserve** son jeton d'Altération pour un tour ultérieur).
* Lorsqu'arrive son tour d'attaquer à l'Étape 5, la présence du jeton d'Altération sur sa figurine remplace les instructions de sa colonne par une **Marche arrière** :
  1. **Visée et Seuil :** Elle cible **Derrière** ($1^\text{re}$ parcelle survivante vers la bordure en sautant les Routes ; ou rabattement **Sur place** s'il n'existe aucune parcelle survivante vers la bordure — si ce rabattement *Sur place* a lieu sur l'unique parcelle survivante du rayon, qui est alors aussi le *Dernier Rempart*, il menace normalement d'une *Coupe rase*). Son modificateur de Seuil est toujours **`+0`** (Seuil normal, même en colonnes `3, 4, 6`).
  2. **Résolution du combat :** La frappe se résout normalement sur la parcelle ciblée (Piège, ou retour en main des Défenseurs avec Parade classique ou Percée, allumage d'icône et vérification du Patron).
  3. **Recul et retrait de l'Altération :** Au lieu de l'étape d'avancée, la machine **Recule d'$1$ parcelle survivante vers la bordure** (en sautant toutes les Routes, y compris celle qu'elle viendrait d'ouvrir ; s'il n'existe aucune parcelle survivante vers la bordure, elle reste sur place ; le Duel ne bloque jamais un Recul), puis **son jeton d'Altération retourne dans la Réserve d'Altération** de `E`.

### 4.6. Marqueur d'engagement unique

* Toute machine engagée devient **active** et reçoit sur sa colonne **un seul marqueur d'engagement** :
  * son propre **jeton Machine** (pioché par un joueur ou lors d'un tirage bonus) ;
  * le **jeton Le Patron** (pour l'Abatteuse engagée par Le Patron) ;
  * le **dé du joueur `P`** (pour le Bulldozer engagé par Le Patron).
* Déplacer une machine sur la piste (*Harcèlement*, tuile) consiste à déplacer ce marqueur ; l'**Étouffer** consiste à retirer ce marqueur de la piste (jeton vers la *Défausse du tour*, dé rendu à `P`). Aucun dé écarté n'est jamais conservé sur la table. Chaque colonne peut accueillir jusqu'à $5$ marqueurs à côté d'une tuile Rêve.

---

## 5. Supports communs et Loi universelle des $2$ places

### 5.1. Loi universelle des $2$ places hors forêt

En dehors des parcelles de forêt (où le nombre de Défenseurs est libre), **tout emplacement du jeu pouvant accueillir des Défenseurs comporte exactement $2$ places** (maximum $2$ Défenseurs présents simultanément) :
1. toute **tuile Recto non construite** sur une frontière (pour la construire à $2$ Défenseurs) ;
2. ***Le Campement*** (pour semer $1$ Sabotage au sac à $2$ Défenseurs) ;
3. toute **tuile Rêve active** sur *La fumée du cigare* ($1$ Défenseur pour Dériver, $2$ Défenseurs pour Étouffer $1$ machine).

### 5.2. Sac opaque, Défausse du tour et interdiction de fouille

* **Défausse du tour :** Pile ouverte à côté du sac qui reçoit tout jeton révélé dès que son rôle est achevé (jeton sans effet tiré au passage en Temps 1b ou jeton *Le Patron* n'engageant pas d'Abatteuse en Temps 1a ; Sabotage résolu en Temps 2 ; machine sitôt Étouffée ou à la fin de sa frappe en Étape 5). Au Ménage, toute la *Défausse du tour* rentre dans le sac en un seul geste.
* **Zéro fouille du sac :** On ne fouille jamais le sac opaque. Lorsqu'un jeton appartenant à une machine d'un rayon déjà rasé est pioché (par un joueur à l'Étape 1 ou lors d'un tirage bonus en Temps 1b), il est écarté définitivement dans la boîte et l'on repioche aussitôt. En cas de pénurie théorique de jetons à l'Étape 1, on sert dans l'ordre `M → O` et tout joueur restant ne pioche pas.

### 5.3. Le Campement

* Dépôt commun à $2$ places, recevant les **$N$ Sabotages** à la mise en place. Tant qu'il porte $\ge 1$ Sabotage, les joueurs peuvent occuper ses $2$ places à l'Étape 2 ($0$ Insecte). Si ses $2$ places sont occupées à l'Étape 3, on **Sème au sac** $1$ Sabotage du Campement (sans allumer d'icône) et les $2$ Défenseurs rentrent en main.

### 5.4. Piste des Tours : les 3 Actes et les 2 bascules matérielles

| Acte | Nom officiel | Tours | Sac opaque | Dés lancés sous paravent *(hors `O`)* | Machines bonus garanties (Temps 1b) |
| :---: | :--- | :---: | :--- | :--- | :--- |
| **Acte 1** | **La Confrontation** | **Tour 1** | Sans *Le Patron* (posé sur la case `2`) | **$2$ dés** (sur une machine, le plus petit engagera la machine à l'ouverture) | **$1$ machine disponible** engagée au $\max(2\text{d}6)$ |
| **Acte 2** | **Le Patron** | **Tours 2 à 5** | Avec *Le Patron* | **$2$ dés** (gardés cachés derrière le paravent jusqu'à l'ouverture) | **$1$ machine disponible** engagée au $\max(2\text{d}6)$ |
| **Acte 3** | **L'Assaut** | **Tours 6 à 8** | Avec *Le Patron* | **$1$ seul dé** (`2e` dé rangé dans la boîte) | **$2$ machines disponibles** engagées chacune au $\max(2\text{d}6)$ |

* *Exception permanente des Oiseaux (`O`) :* Du Tour 1 au Tour 8, `O` lance toujours $2$ dés sous paravent (§ 7.3).
* **Exécution des 2 bascules en fin de Ménage :**
  * **Entrée sur la case `2` (fin du Tour 1) :** glisser le jeton *Le Patron* dans le sac opaque.
  * **Entrée sur la case `6` (fin du Tour 5) :** chaque joueur (hors `O`) range définitivement son second dé dans la boîte (les $2$ dés du sac demeurent près du sac), et la piste rappelle le passage à **$2$ machines bonus garanties** par tour.

### 5.5. *La Piste des Gardiens* (active uniquement si $A \ge 1$)

Si $A = 0$, aucune icône ne s'allume jamais. Si $A \ge 1$, la piste comporte $6$ icônes (max $1$ Gardien par icône) scindées entre **Aube** (Étape 4) et **Bataille** (Étape 5) :

* **Icônes d'Aube :** `Sabotage` (résolution d'un Sabotage de joueur au Temps 2, même si aucun recul n'a pu être effectué ; jamais en Temps 1b ni au semis) · `Rêve` (clôture d'un Rêve défendu au point 4, même sorti en *Repousse* ou sans Étouffement) · `Insecte` (chaque Éclosion au Temps 3a et chaque Harcèlement au Temps 3b).
* **Icônes de Bataille :** `Piégeage` (frappe parée par un Piège) · `Parade` (toute Parade classique réussie, avec ou sans Insectes défaussés) · `Alerte` (toute Percée).
* **Résolution :** Une fois l'action ou la frappe achevée, si un Gardien **droit** occupe l'icône allumée, son gouverneur applique son éventuel pouvoir (fenêtre *Icône*) puis **incline ce Gardien à $90^\circ$** jusqu'au Ménage (`1` activation max/tour), ce qui le rend éligible à l'Enracinement lors de l'Accalmie du tour.

### 5.6. Défenseurs : zéro posture et retour immédiat en main au premier choc

* Chaque joueur pose obligatoirement ses $2$ Défenseurs à l'Étape 2. **Un Défenseur n'a jamais de posture debout ou couchée** (ni hors forêt, ni en forêt) : tant qu'il est sur le plateau, il est simplement **présent**.
* **Principe unique de retour en main :**
  * **Hors forêt** (frontières, Campement, Rêves), un Défenseur rentre immédiatement dans la main de son propriétaire dès que l'opération qui l'a mobilisé est résolue, démontée ou devenue impossible (au plus tard en fin d'Étape 3 pour les frontières/Campement, ou au point 4 de clôture pour un Rêve).
  * **En forêt**, dès qu'une frappe ciblant sa parcelle **n'est pas interceptée par un Piège**, **tous les Défenseurs présents sur cette parcelle rentrent immédiatement dans la main de leurs propriétaires** — que la Parade classique ait réussi ou que la frappe ait percé. *(Si un Piège intercepte la frappe en amont, les Défenseurs présents sur la parcelle ne sont pas sollicités et restent en place).* Tout Défenseur épargné par les combats reste en forêt jusqu'à son utilisation éventuelle pour un Enracinement à l'Accalmie ou jusqu'au Ménage.
* Un Défenseur rentré en main ne retourne plus en jeu durant le tour en cours. À l'entrée en Étape 5, $100\,\%$ des Défenseurs en jeu sont en forêt ; à l'entrée en Accalmie (Étape 6.1), $100\,\%$ des Défenseurs encore présents en forêt sont disponibles pour poser un Piège ou enraciner une tuile.

### 5.7. Les Pièges (unicité stricte et bouclier des Défenseurs)

* La catégorie des **Pièges** réunit les Pièges personnels des rayons (hors `R`) et le **Croc** de `R`.
* **Unicité :** Une parcelle ne peut **jamais porter plus d'$1$ Piège**.
* Lorsqu'une frappe cible une parcelle portant un Piège, ce Piège pare seul la frappe, retourne dans sa réserve respective, allume `Piégeage` **et préserve sur place tous les Défenseurs et Insectes présents sur la parcelle** (qui restent disponibles contre une seconde machine dans le même tour ou pour l'Accalmie). Hors morsure ou création de Route, un Piège reste en place d'un tour sur l'autre.

---

## 6. Cycle de vie générique des tuiles dans le Cœur

Toute tuile (`X > Y`, gouvernée par `X`, de famille Gardien, Rêve ou Nid, dotée au verso d'une valeur de *Repousse* `1`, `2` ou `1 + 1`) traverse exactement **trois états** :

1. **Recto non construite ($2$ places sur sa frontière) :** Peut recevoir jusqu'à $2$ Défenseurs à l'Étape 2 si son emplacement d'accueil est disponible :
   * **Gardien :** au moins une de ses icônes imprimées est libre sur *La Piste des Gardiens* ;
   * **Rêve :** la **colonne `6` est libre de Rêve** sur *La fumée du cigare* *(si un Rêve occupe actuellement la colonne `6`, aucun nouveau Rêve ne peut recevoir de Défenseur à l'Étape 2)* ;
   * **Nid :** il existe au moins une parcelle survivante sans machine ni autre Nid sur l'un des $2$ rayons bordant sa frontière.
2. **Construite, active :** Mise en jeu à l'Étape 3 dès qu'elle réunit $2$ Défenseurs (qui rentrent aussitôt en main) — un Gardien est posé droit sur son icône libre (au choix du gouverneur sur une passerelle), **un Rêve est toujours posé en colonne `6`** (et dispose lui-même de $2$ places pour les tours suivants), et un Nid sur une parcelle survivante sans machine ni autre Nid de l'un des $2$ rayons de sa frontière. Elle agit depuis cet emplacement et peut être démontée vers sa frontière face Recto par **Le Patron** (§ 9) — ou par l'ouverture d'une Route sur sa parcelle s'il s'agit d'un Nid.
3. **En *Repousse* (verso visible sur sa frontière, définitif) :** Acquise uniquement par **Dérive hors de la colonne `1`** (Rêve au Temps 4, § 8.5) ou par **Enracinement** à l'Accalmie (Gardien incliné ou Nid, Étape 6.1). Totalement immunisée contre Le Patron, elle ne reçoit plus jamais de Défenseur, convertit ses Souches survivantes au décompte final, et compte (pour les seuls Rêves et Gardiens) dans la victoire anticipée de sa propre famille (§ 10.1).

---

## 7. Les six Peuples : pouvoirs natifs et accessoires

### 7.1. Mammifères (`M`) — Le Duel (barrage mono-face immédiat)

* **Matériel & temps natif (Étape 2) :** $1$ jeton **Duel** mono-face (débute en réserve devant `M`). Lorsque `M` pose l'un de ses Défenseurs sur une parcelle survivante de forêt (ou ajuste son $2^\text{e}$ Défenseur encore face `Réflexion`), il peut poser le Duel depuis sa réserve ou le déplacer depuis une autre parcelle jusque sur la parcelle de ce Défenseur (*Ralliement* compris). Dès que les $2$ pions de `M` sont sur `Définitif`, le Duel ne bouge plus.
* **Effet de barrage :** Lors d'une avancée vers le cœur (point 5 d'une frappe non altérée), **aucune machine ne peut entrer sur la parcelle du Duel ni quitter la parcelle du Duel pour avancer vers le cœur** (elle reste sur sa parcelle). Le Duel n'empêche jamais une frappe, un *Recul* (Sabotage ou *Marche arrière*) ni un *Repli*.
* **Persistance :** Reste en place après une Parade, un Piégeage et au Ménage. Retourne dans la réserve de `M` uniquement si une **Percée** touche sa parcelle ou si elle devient une Route.

### 7.2. Reptiles (`R`) — Le Croc (Piège fondateur et embuscade agile)

* **Matériel & mise en place :** $1$ jeton **Croc**, qui est l'unique Piège du Peuple `R` (aucun autre Piège personnel sur le rayon `R`). Posé à la mise en place (*Croc fondateur*) sur une parcelle survivante du rayon `R`.
* **Temps natif (Étape 6.1 — Accalmie des Tours 1 à 7) :** En guise d'unique action d'Accalmie du tour, `R` peut **poser ou déplacer le Croc** (pris dans sa réserve ou sur sa parcelle actuelle en forêt) pour le placer sur une autre parcelle survivante de **n'importe quel rayon de la table**, sans machine ni autre Piège, portant **au moins $1$ Défenseur présent** (de tout Peuple ; ce pion reste sur place).

### 7.3. Oiseaux (`O`) — Agilité aux dés, Vigie et Ralliement

* **Pioche commune & Agilité aux $2$ dés (Tours 1 à 8) :** `O` pioche $1$ jeton au sac comme tout joueur. En revanche, du Tour 1 au Tour 8, `O` lance toujours **$2$ dés** sous paravent :
  * sur un **jeton Machine**, `O` choisit librement lequel de ses $2$ dés engagera cette machine (et reprend l'autre à l'ouverture) ;
  * sur **Le Patron à l'Acte 2 (Tours 2 à 5)**, ses $2$ dés suivent la règle commune (grand dé pour l'Abatteuse disponible de `O`, petit dé pour le Bulldozer disponible de `O`) ;
  * sur **Le Patron à l'Acte 3 (Tours 6 à 8)**, `O` choisit librement lequel de ses $2$ dés fixe la colonne unique de la *frappe jumelée* sur son rayon.
* **Vigie (fin de l'Étape 1) & Ralliement (Étape 2.1) :** La figurine **Vigie** se dresse au bord du plateau devant **exactement $1$ rayon survivant** (*le rayon de la Vigie*, ses parcelles survivantes et ses $2$ machines ; jamais une colonne). À la fin de l'Étape 1 (après pioche et dés secrets, avant la Pose muette), `O` peut déplacer la Vigie devant n'importe quel rayon survivant (ou la laisser sur place). Durant l'Étape 2.1, **tout joueur autour de la table peut poser son $1^\text{er}$ Défenseur sur n'importe quelle parcelle survivante du rayon de la Vigie**, comme sur son propre rayon (sans ouvrir les frontières de tuiles encadrant ce rayon).

### 7.4. Humains (`H`) — Les Chamanes (entraide universelle dès le $1^\text{er}$ pion)

* Les $2$ Défenseurs de `H` sont **$2$ figurines Chamanes identiques**, distinctives du Peuple Humain.
* **Entraide universelle (Étape 2.1) :** Dès la pose de son **$1^\text{er}$ Défenseur**, `H` ignore toute restriction de rayon ou de frontière et accède à toute cible légale de la table entière (toute parcelle survivante de tout rayon, toute place libre sur une tuile Recto à accueil disponible de n'importe quelle frontière, toute place libre sur un Rêve actif, toute place libre du Campement).
* Sur les Rêves comme en forêt, les deux Chamanes obéissent strictement aux mêmes règles que les autres Défenseurs (aucun double étouffement ni saut de Rêve natif).

### 7.5. Entités (`E`) — Réserve d'Altération, Envoûtement et Marche arrière

* **Circuit fermé de $3$ jetons :** $1$ *Altération fondatrice* posée sur une machine du rayon `E` à la mise en place + $2$ jetons en **Réserve d'Altération** publique ($\text{Altérations sur machines} + \text{Réserve} = 3$ à tout instant ; max $1$ par machine).
* **Envoûtement (Temps 4, sur un Rêve à $2$ Défenseurs) :** Lorsqu'un Rêve défendu par **$2$ Défenseurs** (qu'il soit gouverné par `E` ou par `H`) **Étouffe $1$ machine active** *et* qu'au moins **$1$ des deux Défenseurs présents appartient à `E`**, `E` **Altère** immédiatement cette machine tout juste étouffée (en prenant $1$ jeton dans sa Réserve d'Altération pour le poser sur la figurine de cette machine en forêt ; ignoré si la machine porte déjà une Altération ou si la Réserve est vide).
* **Effet au combat :** À sa prochaine attaque en Étape 5, la machine altérée déraille en **Marche arrière** (§ 4.5), puis rend son jeton à la Réserve d'Altération.

### 7.6. Insectes (`I`) — L'Essaim

* **Circuit fermé de $5$ jetons (*Loi de la parcelle*) :** $2$ *Insectes fondateurs* posés sur le rayon `I` à la mise en place + $3$ en réserve publique ($\text{Insectes en forêt} + \text{Réserve} = 5$ à tout instant). Dans le Cœur, un Insecte en jeu occupe toujours une parcelle survivante de forêt (sans plafond par parcelle) et ne remplace jamais un Défenseur (ni pour construire, ni sur un Rêve, ni au Campement, ni pour un Enracinement).
* **Usages natifs :** À l'Ouverture (Temps 3), chaque Nid actif **Éclot** gratuitement (*Pondre 1*) puis chaque Insecte situé sous une machine active peut la **Harceler** (`±1` colonne, § 8.5) ; aux Attaques (Étape 5), les Insectes présents sur la parcelle ciblée complètent ou assurent la **Parade classique** (§ 8.6). Tout Insecte défaussé ou sur une parcelle devenue Route retourne immédiatement en réserve ; les autres restent en place au Ménage.

---

## 8. Séquence canonique du tour en 6 Étapes

### 8.1. Vue d'ensemble

* **Paravents fermés :** **Étape 1** (*Pioche, dés et Vigie*) $\to$ **Étape 2** (*Pose muette*) $\to$ **Étape 3** (*Constructions et Campement*).
* **Paravents ouverts :** **Étape 4** (*Ouverture en 4 Temps*) $\to$ **Étape 5** (*Attaques*) $\to$ **Étape 6** (*Accalmie, Bilan et Ménage*).

### 8.2. Étape 1 — Pioche, dés et Vigie (paravents fermés)

1. **Pioche :** Chaque joueur pioche $1$ jeton dans le sac opaque et le garde secret derrière son paravent (si un jeton d'un rayon déjà rasé est tiré, l'écarter dans la boîte et repiocher ; en cas de pénurie, ordre `M → O`).
2. **Dés sous paravent :**
   * Aux **Actes 1 et 2 (Tours 1 à 5)**, chaque joueur lance $2$ dés et **garde les deux dés cachés derrière son paravent jusqu'à l'ouverture** (afin de ne pas révéler qui détient *Le Patron*).
   * À l'**Acte 3 (Tours 6 à 8)**, chaque joueur hors `O` ne lance qu'$1$ seul dé ; `O` lance toujours $2$ dés.
3. **Orientation de la Vigie *(si `O` joue)* :** `O` peut déplacer la **Vigie** devant n'importe quel rayon survivant (ou la laisser en place).

### 8.3. Étape 2 — Pose muette (paravents fermés)

Silence tactique complet. Chaque emplacement hors forêt (tuile Recto constructible, Campement, Rêve actif) ne peut recevoir au total **qu'au maximum $2$ Défenseurs**.

* **2.1 — $1^\text{er}$ Défenseur (temps réel libre, posé directement face `Définitif`) :**
  * toute parcelle survivante de **son propre rayon** (ou de tout rayon si le sien est rasé) ;
  * toute parcelle survivante du **rayon de la Vigie** (*Ralliement*, si `O` joue) ;
  * une place libre (`< 2` pions) sur une **tuile Recto non construite de l'une de ses $2$ frontières** dont l'accueil est disponible (pour un Rêve : uniquement si la **colonne `6` est libre de Rêve**) ;
  * une place libre (`< 2` pions) sur un **Rêve actif** présent sur *La fumée du cigare* ;
  * une place libre (`< 2` pions) au ***Campement*** (s'il y reste $\ge 1$ Sabotage) ;
  * *Exception des Chamanes (`H`) :* dès son $1^\text{er}$ Défenseur, `H` a accès à toutes les parcelles survivantes et à toutes les frontières constructibles de la table entière.
* **2.2 — $2^\text{e}$ Défenseur (posé face `Réflexion`, ajustable jusqu'au retournement sur `Définitif`) :** Mêmes cibles légales, ouvertes à **toute la table** pour tous les joueurs.
* **Duel (`M`) :** Peut accompagner la pose ou l'ajustement d'un Défenseur de `M` sur une parcelle de forêt (§ 7.1).
* **Clôture :** Dès que $N - 1$ joueurs ont validé leur $2^\text{e}$ pion sur `Définitif`, le dernier joueur effectue au plus $1$ ultime ajustement puis valide.

### 8.4. Étape 3 — Constructions et Campement (paravents fermés)

1. **Constructions (ordre `M → O` des gouverneurs) :** Toute tuile Recto réunissant $2$ Défenseurs est construite sur son emplacement actif (**colonne `6`** pour un Rêve, icône libre pour un Gardien, parcelle sans machine ni autre Nid sur l'un des $2$ rayons de la frontière pour un Nid) et ses $2$ bâtisseurs rentrent aussitôt en main. *(Si deux Rêves ont tous deux réuni $2$ Défenseurs au même tour alors que la colonne `6` était libre, seul le premier dans l'ordre `M → O` prend la colonne `6` ; le second ne peut plus être construit).*
2. **Campement :** S'il réunit $2$ Défenseurs, **Semer au sac** $1$ Sabotage du Campement (sans allumer d'icône) ; les $2$ Défenseurs rentrent en main.
3. **Nettoyage hors forêt :** Tout Défenseur resté seul (`1/2`) sur une frontière ou au Campement (ou sur une tuile dont l'accueil vient d'être pris à l'instant) **rentre immédiatement en main**.

### 8.5. Étape 4 — Ouverture des paravents

Tous les paravents s'ouvrent simultanément, puis on résout les **4 Temps** dans l'ordre :

* **Temps 1 — Engagement (toutes les machines appelées s'engagent, Altérées comprises) :**
  * **1a. Jeton Machine d'un joueur :** Engage cette machine sur la colonne du plus petit des $2$ dés du joueur aux Tours 1 à 5, ou de son dé unique aux Tours 6 à 8 (`O` choisit librement lequel de ses $2$ dés il retient du Tour 1 au Tour 8). Poser son **jeton Machine** sur cette colonne et reprendre les dés.
  * **1b. Le Patron *(Tours 2 à 8)* :** Si un joueur `P` révèle le jeton *Le Patron*, dresser la **figurine Le Patron** devant le rayon de `P`. Parmi les machines du rayon de `P` **encore présentes sur le plateau** dont le jeton Machine n'a été révélé sous aucun autre paravent ce tour :
    * l'**Abatteuse** disponible s'engage sur la colonne du **plus grand dé** retenu par `P`, marquée par le **jeton Le Patron** (si elle n'est pas disponible, le jeton *Le Patron* va à la *Défausse du tour*) ;
    * le **Bulldozer** disponible s'engage sur la colonne du **plus petit dé** retenu par `P`, marqué par **ce dé** (tout dé ne marquant pas ce Bulldozer est repris par `P`).
    * *(À l'Acte 3, l'unique dé retenu par `P` — ou le dé choisi par `O` — engage ainsi les deux machines ensemble sur la même colonne en **frappe jumelée**, résolue `Abatteuse → Bulldozer`. Si aucune machine de `P` n'est disponible, la figurine Le Patron reste tout de même dressée devant le rayon de `P`).*
  * **1c. Tirage(s) bonus à machines garanties :** Piocher dans le sac opaque **jusqu'à engager effectivement $1$ machine disponible** aux Tours 1 à 5, ou **$2$ machines disponibles** aux Tours 6 à 8 — **ou jusqu'à ce que le sac soit vide**.
    * Tout jeton d'un rayon déjà rasé est écarté dans la boîte.
    * Tout jeton *Le Patron*, *Sabotage* ou machine déjà engagée en `1a/1b` va directement à la *Défausse du tour*, sans effet, et l'on continue de piocher.
    * Pour chaque machine disponible ainsi tirée : lancer les $2$ dés du sac, poser son **jeton Machine** sur la colonne du **plus grand dé** $\max(d_1, d_2)$, et reprendre les $2$ dés.
* **Temps 2 — Sabotages (ordre `M → O`) :** Chaque joueur ayant révélé un Sabotage fait **Reculer** d'$1$ parcelle une machine de son rayon ou d'un rayon voisin, allume `Sabotage` (si $A \ge 1$), puis pose le jeton à la *Défausse du tour*.
* **Temps 3 — L'Essaim *(si `I` joue)* :**
  * **3a. Éclosion :** Dans l'ordre choisi par `I`, chaque Nid actif en forêt applique son éventuel pouvoir d'Éclosion autour de son ***Pondre 1*** (sur sa propre parcelle ou une parcelle survivante adjacente de son rayon, Routes sautées), puis allume `Insecte`.
  * **3b. Harcèlement :** Dans l'ordre librement choisi par `I`, pour toute machine active (non encore harcelée ce tour) dont la parcelle occupée porte $\ge 1$ Insecte, `I` peut défausser $1$ Insecte de cette parcelle en réserve pour décaler le marqueur de cette machine de $-1$ ou $+1$ colonne (borné à `1..6`, max $1$ Harcèlement par machine et par tour), en allumant `Insecte` après chaque Harcèlement.
* **Temps 4 — Rêves défendus :** Tant qu'il existe sur *La fumée du cigare* au moins $1$ Rêve portant **$1$ ou $2$ Défenseurs**, sélectionner celui situé **le plus à gauche** et appliquer la **Fiche du Rêve en 4 points** :
  1. **Action selon le nombre de Défenseurs présents ($1$ ou $2$) :**
     * **Avec $1$ seul Défenseur (*Mode Dérive*) :** Aucun Étouffement ; le Rêve devra **Dériver** au point 3.
     * **Avec $2$ Défenseurs (*Mode Étouffement*) :** S'il y a **au moins $1$ machine active** sur la colonne de ce Rêve, son gouverneur **Étouffe exactement $1$ machine active** de cette colonne (marqueur retiré), déclenche l'**Envoûtement** si au moins $1$ pion de `E` est présent sur ce Rêve (`E` Altère cette machine étouffée, § 7.5), et **le Rêve ne dérivera pas au point 3**. *(S'il n'y a **aucune** machine active sur la colonne à cet instant, les $2$ Défenseurs basculent en Mode Dérive : le Rêve dérivera au point 3).*
  2. **Fenêtre « Rêve » :** Application éventuelle du pouvoir inscrit sur la tuile Rêve (`0` sur un Rêve générique).
  3. **Dérive (uniquement en *Mode Dérive*) :**
     * Si le Rêve occupe la **colonne `1`** : il quitte immédiatement la piste et retourne définitivement sur sa frontière d'origine, **face *Repousse* visible** (mettant fin sur-le-champ à toute Loi passive qu'il portait).
     * Si le Rêve occupe une **colonne $c \in \{2..6\}$** : si la colonne immédiatement adjacente à sa gauche ($c - 1$) est **libre de Rêve**, il **Glisse** sur cette colonne $c - 1$ (quelle que soit la présence de machines sur $c$ ou $c - 1$) ; si $c - 1$ porte déjà un Rêve, il reste en place.
  4. **Clôture :** Le ou les Défenseurs présents sur ce Rêve **rentrent immédiatement en main**, puis (si $A \ge 1$) l'icône **`Rêve`** s'allume.

### 8.6. Étape 5 — Attaques

**Ordre de passage :** Colonnes `1 → 6` ; à colonne égale, ordre `M → O` du rayon d'appartenance de la machine, puis `Abatteuse → Bulldozer`. Chaque machine active exécute la **Fiche de frappe en 8 points** :

1. **Cible et Seuil :**
   * Si la machine porte un jeton d'**Altération** (*Marche arrière*, § 4.5) : cible = **Derrière** (rabattue **Sur place** sans parcelle survivante vers la bordure) ; $\text{Seuil} = \text{Chiffre gravé de la cible} + 0$.
   * Sinon : cible selon sa colonne (§ 4.2 / § 4.4, avec *Débordement* en `2` ou `5` si elle occupe déjà son *Dernier Rempart*, et rabattement *Sur place* sans parcelle valide) ; $\text{Seuil} = \text{Chiffre gravé de la cible} + 1$ en colonnes `3, 4, 6` (`+0` en `1, 2, 5`).
2. **Interception par un Piège ?** Si la parcelle ciblée porte $1$ **Piège** (Piège personnel ou Croc) : la frappe est parée. Le Piège retourne dans sa réserve respective ; **les Défenseurs, Insectes et Duel présents sur la parcelle restent intacts en place** ; icône à allumer au point 6 = `Piégeage`. Passer directement au point 5.
3. **Balayage des Défenseurs & Parade classique ?** Soit $D$ le nombre de Défenseurs présents sur la parcelle ciblée et $I_{\text{p}}$ le nombre d'Insectes présents.
   * **Tous les $D$ Défenseurs présents sur la parcelle ciblée rentrent immédiatement dans la main de leurs propriétaires** (dans tous les cas, que le Seuil soit atteint ou non).
   * Si $D + I_{\text{p}} \ge \text{Seuil}$ : **la Parade classique réussit**. Défausser en réserve exactement $\max(0, \text{Seuil} - D)$ Insectes de la parcelle (le Duel éventuel reste en place) ; icône à allumer au point 6 = `Parade`. Passer directement au point 5.
4. **Percée :** *(Exécutée si $D + I_{\text{p}} < \text{Seuil}$ ; les $D$ Défenseurs viennent déjà de rentrer en main au point 3, et les $I_{\text{p}}$ Insectes restent sur la parcelle tant qu'elle survit).*
   * Retirer un éventuel **Duel** vers la réserve de `M`.
   * Appliquer une **Coupe rase** si la cible est un *Dernier Rempart*, sinon les **dégâts en miroir de la famille** (§ 4.1 : Abatteuse = tous les Arbres en Souches puis $-1$ Souche ; Bulldozer = $1$ Arbre en Souche puis toutes les Souches retirées).
   * Si la parcelle tombe à $0$ Arbre et $0$ Souche, la convertir en **Route Forestière** (§ 3.2 ; l'attaquant ne se replie pas s'il exécute au point 5 une avancée vers le cœur non bloquée ou un recul de *Marche arrière*).
   * Aux Tours 1 à 7, incliner le **marqueur de Tour à $90^\circ$** ; icône à allumer au point 6 = `Alerte`.
5. **Mouvement post-frappe :**
   * **Si la machine porte une Altération (*Marche arrière*) :** Elle **Recule** d'$1$ parcelle survivante vers la bordure (*Routes sautées*, sans effet s'il n'en existe aucune), puis **rend son jeton d'Altération à la Réserve d'Altération** de `E`.
   * **Sinon :** Si elle s'active en colonne **`1`, `2` ou `5`** et n'occupait **pas** déjà son *Dernier Rempart* avant la frappe, elle **avance d'$1$ parcelle survivante vers le cœur comptée depuis sa parcelle actuelle, en sautant toutes les Routes** (y compris celle ouverte au point 4), sauf s'il n'existe plus aucune parcelle survivante vers le cœur ou si le **Duel** lui interdit de quitter sa parcelle ou d'entrer sur la parcelle d'arrivée.
6. **Icône d'horloge *(si $A \ge 1$)* :** Allumer l'icône déclenchée (`Piégeage`, `Parade` ou `Alerte`) ; un éventuel Gardien droit sur cette icône résout son pouvoir puis s'incline à $90^\circ$.
7. **Le Patron :** Si le point 4 a abattu ou retiré **au moins $1$ Arbre debout** sur un rayon devant lequel se dresse actuellement la **figurine Le Patron**, appliquer sa sanction (§ 9), puis **déplacer immédiatement la figurine Le Patron devant le paravent du joueur visité**.
8. **Fin de l'activation :** Retirer le marqueur d'engagement de la piste (jeton vers la *Défausse du tour*, dé rendu à `P`).

### 8.7. Étape 6 — Accalmie, Bilan et Ménage

* **6.1 — Accalmie *(Tours 1 à 7 uniquement)* :** Dans l'ordre `M → O`, chaque Peuple peut effectuer **au plus $1$ action** (ou passer), en s'appuyant sur les Défenseurs encore **présents** en forêt :
  1. **Poser son Piège personnel *(tout Peuple sauf `R`)* :** Piège disponible en réserve + une parcelle de **son propre rayon** sans machine ni Piège portant **$\ge 2$ Défenseurs présents** (les Défenseurs restent sur place).
  2. **Poser ou déplacer le Croc *(`R` uniquement)* :** Prendre le Croc (en réserve ou en forêt) et le poser sur une autre parcelle survivante de **tout rayon**, sans machine ni Piège, portant **$\ge 1$ Défenseur présent** (le Défenseur reste sur place).
  3. **Enraciner $1$ Gardien incliné *(gouverneur animal)* :** Faire **rentrer en main $1$ Défenseur présent** sur une parcelle de l'un des $2$ rayons bordant la frontière de ce Gardien incliné à $90^\circ$, et retourner définitivement ce Gardien sur sa frontière, **face *Repousse* visible** (libérant son icône).
  4. **Enraciner $1$ Nid actif *(`I` uniquement)* :** Faire **rentrer en main $1$ Défenseur présent** ($0$ Insecte) sur **la parcelle même de ce Nid**, et retourner définitivement ce Nid sur sa frontière, **face *Repousse* visible** (laissant Insectes et autres pions sur place).
  *(Un même Défenseur ayant permis de poser un Piège ou le Croc peut ensuite être rentré en main par un Peuple suivant dans l'ordre `M → O` pour un Enracinement).*
* **6.2 — Bilan :** Aux Tours 1 à 7, test des victoires anticipées (§ 10.1). Au Tour 8 (sans Accalmie), décompte final direct (§ 10.2).
* **6.3 — Ménage *(Tours 1 à 7 si la partie continue)* :**
  1. Tous les Défenseurs encore présents en forêt rentrent en main ; la **figurine Le Patron** (qu'elle soit devant un rayon ou devant un paravent) est remise de côté.
  2. Tous les Gardiens inclinés se redressent droits.
  3. Toute la *Défausse du tour* rentre dans le sac opaque en un seul geste.
  4. Le marqueur de Tour avance d'une case, se redresse droit et exécute la bascule éventuelle de sa nouvelle case (`Case 2` : *Le Patron* au sac ; `Case 6` : $2^\text{e}$ dé rangé hors `O` et $2$ machines bonus garanties).

---

## 9. Le Patron

* **Entrée et engagement :** Hors du sac au Tour 1 (posé sur la case `2`), le jeton *Le Patron* entre au sac en fin de Ménage du Tour 1. Révélé sous le paravent d'un joueur `P` (Temps 1b), il dresse la **figurine Le Patron** devant le rayon de `P` et engage directement les machines encore en jeu sur ce rayon non révélées ailleurs (Temps 1b). Tiré lors d'un tirage bonus (Temps 1c), il va sans effet à la *Défausse du tour* et l'on repioche.
* **Sanction unique et déplacement devant le paravent :** Lors de la première attaque du tour (point 7 de la fiche de frappe, après résolution de `Alerte`) qui abat ou retire **au moins $1$ Arbre debout** sur le rayon devant lequel se dresse la figurine *Le Patron* :
  1. si le Peuple de ce rayon possède au moins $1$ tuile construite active, il en choisit **exactement $1$ et la démonte** sur sa frontière d'origine, **face Recto non construite** (un Gardien libère son icône ; un Nid laisse ses Insectes sur place ; un Rêve quitte sa colonne, cesse sa Loi passive et rend ses Défenseurs éventuels en main ; les tuiles en *Repousse* sont immunisées) ;
  2. qu'une tuile ait été démontée ou non, **la figurine Le Patron quitte aussitôt le bord de la forêt et est posée devant le paravent de `P`** jusqu'au Ménage (signifiant à $100\,\%$ que la menace de saccage est éteinte tout en conservant l'identification du rayon de ses machines actives).

---

## 10. Fin de partie et décompte (sans Nid joker)

Soit $G_{\text{rep}}$ et $R_{\text{rep}}$ les nombres respectifs de **Gardiens** et de **Rêves** physiquement retournés sur leur verso **Repousse** sur leurs frontières. *(Les Nids en Repousse ne comptent dans aucune condition de victoire anticipée).*

### 10.1. Victoires anticipées (Bilan des Tours 1 à 7)

La partie s'achève immédiatement au Bilan d'un des Tours 1 à 7 si au moins l'une des deux conditions suivantes est vérifiée (co-victoire `SOMMEIL_AND_EVEIL` si les deux le sont simultanément) :

1. **Le Sommeil du Patron** *(actif uniquement si $o \ge 1$, sans condition sur les Percées)* :
   $$R_{\text{rep}} \ge o + 1 \quad (\text{soit } \ge 2 \text{ Rêves si } o = 1 \text{ ; } \ge 3 \text{ Rêves si } o = 2)$$
2. **L'Éveil de la Forêt** *(actif uniquement si $A \ge 1$)* :
   $$G_{\text{rep}} \ge A + 1 \quad \textbf{ET} \quad \text{Aucune Percée durant tout le tour (marqueur de Tour resté droit)}$$
   *(Soit $\ge 2$ Gardiens si $A = 1$, $\ge 3$ si $A = 2$, $\ge 4$ si $A = 3$).*

* *Propriété d'horloge sur le Cœur à blanc :* Avec l'entrée unique en colonne `6` et $6$ Dérives nécessaires jusqu'à la *Repousse* (un premier Rêve construit au Tour 1 sortant au plus tôt au Tour 7, et le second ne pouvant entrer en colonne `6` qu'au Tour 3 pour sortir au Tour 8), *Le Sommeil du Patron* vaut **$0\,\%$ par construction sur le Cœur à blanc** : il devient le fruit exclusif des pouvoirs d'accélération des futures tuiles Rêve et Gardien.

### 10.2. Tour 8 et décompte final

Au Tour 8, la partie s'achève directement après la dernière attaque (sans Accalmie ; un Rêve sorti en *Repousse* au Temps 4 du Tour 8 compte normalement). Quelle que soit la fin, chaque tuile physiquement en **Repousse** (Gardiens, Rêves **et Nids**) retourne en **Arbres debout** le nombre de Souches survivantes indiqué par son verso sur le ou les rayons désignés (dans la limite des Souches présentes ; une tuile encore construite ne convertit rien), puis l'équipe totalise l'ensemble des **Arbres debout** survivants sur les $N$ rayons.

---

## 11. Interface Cœur / Tuiles (4 Fenêtres, 6 Verbes & 8 Règles directrices)

Le Cœur ne nomme aucune tuile et applique la loi **« une famille de tuile, un seul moment d'action »**.

### 11.1. Liste fermée des 4 Fenêtres de déclenchement

| Fenêtre | Famille autorisée | Moment exact dans la séquence |
| :--- | :--- | :--- |
| **Icône** | **Gardiens** uniquement | Point 6 d'une frappe ou fin d'action d'Aube allumant l'icône du Gardien droit |
| **Rêve** | **Rêves** uniquement | Point 2 de la fiche d'un Rêve défendu (entre son Étouffement éventuel et sa Dérive éventuelle) |
| **Loi passive** | **Rêves** uniquement *(max $2$ dans tout le jeu)* | Effet permanent tant que ce Rêve est actif sur une colonne `1..6` |
| **Éclosion** | **Nids** uniquement | Temps 3a de l'Ouverture, pendant ou juste après le *Pondre 1* du Nid |

### 11.2. Les 6 Verbes officiels du Cœur

* ***Reculer :*** Déplacer $1$ machine d'$1$ parcelle survivante vers la bordure (*Routes sautées* ; sans effet s'il n'en existe aucune).
* ***Étouffer :*** Retirer le marqueur d'engagement d'$1$ machine active de *La fumée du cigare* (jeton vers la *Défausse du tour*, dé rendu à `P`) : elle ne frappe ni n'avance ce tour (et conserve une éventuelle Altération).
* ***Altérer :*** Poser $1$ jeton de la Réserve d'Altération sur $1$ machine en forêt qui n'en porte pas encore (ignoré si la Réserve est vide ou sans cible ; provoquera une *Marche arrière* à sa prochaine attaque).
* ***Semer au sac :*** Glisser dans le sac opaque $1$ jeton `Sabotage` disponible au *Campement*, sans allumer d'icône.
* ***Glisser un Rêve :*** Déplacer une tuile Rêve vers une colonne libre de Rêve sur *La fumée du cigare* (en emportant ses Défenseurs éventuels) — ou, si un texte de tuile fait explicitement glisser d'$1$ cran à gauche un Rêve occupant déjà la colonne `1`, le retourner en *Repousse* sur sa frontière.
* ***Pondre $k$ :*** Placer jusqu'à $k$ Insectes de la réserve de l'Essaim sur une parcelle survivante désignée ; si la réserve en contient moins de $k$, `I` peut prélever chaque Insecte manquant sur une autre parcelle du plateau (sinon le surplus est ignoré).

### 11.3. Les 8 Règles directrices du *Chantier Tuiles* (`U1–U5` & `F1–F3`)

* **U1 — Un moment, une phrase :** Chaque tuile déclare $1$ seule des 4 Fenêtres, tient en $1$ phrase concise sans branche morte (`< 10 %`), sans faux choix (`> 90 %`) et sans aucune clause *« à défaut »*.
* **U2 — Zéro doublon avec le Cœur :** Aucune tuile ne reproduit gratuitement un effet natif ni ne réintroduit une mécanique supprimée (jamais de posture couchée, jamais de remise en jeu d'un Défenseur déjà rentré en main ce tour).
* **U3 — Propriété stricte des leviers :** Seul le Peuple propriétaire manipule son accessoire ou sa réserve ; les tuiles partenaires le **lisent** comme condition géométrique (au plus $2$ exceptions dans tout le set de 30 tuiles).
* **U4 — Synergie de frontière orientée :** Une tuile `X > Y` relie le levier de `X` à celui de `Y` ; un Gardien `X > H, E` ou `I` privilégie une passerelle à deux icônes incluant `Rêve` ou `Insecte`, et aucun Gardien ne dépend seul de l'icône rare `Piégeage` sans aider lui-même à poser ou valoriser un Piège.
* **U5 — Zéro mémoire :** Aucun plafond par tour à mémoriser ; tout état créé par une tuile est porté physiquement sur le plateau.
* **F1 — Nids :** Fenêtre *Éclosion* uniquement, sans déplacer le Nid, max $1$ Insecte pondu par Nid et par tour, et au plus $2$ tuiles « hors forêt » dans tout le jeu.
* **F2 — Rêves :** Un seul effet au point 2 (sans déplacement avant le point 1, et sans référence à un Tambour ou un Chant distincts), au plus $2$ Rêves à *Loi passive*, et **$3$ à $4$ tuiles de manœuvre/accélération de Rêves** (glissements multiples, échange, ou poussée d'autres Rêves) indispensables pour ouvrir la course au *Sommeil du Patron* au-delà de l'horloge à blanc.
* **F3 — Gardiens :** Fenêtre *Icône* uniquement ; chaque Peuple animal compte au moins $1$ Gardien servant directement *L'Éveil de la Forêt* (qui ne porte jamais la seule icône `Alerte`) et des pouvoirs de sauvegarde active d'arbres capables de combler l'écart de 20 à 25 points entre le Cœur à blanc ($50\,\%$) et le jeu complet ($70\text{–}76\,\%$).

---

## 12. Invariants physiques du Cœur V8.1 (`M11.1`, `0` défaut exigé)

* **Forêt & Percées :** $\text{Arbres debout} + \text{Souches} + \text{Pions retirés} = 11 \times N$ ; $0$ *Frappe à blanc* (toute Percée retire $\ge 1$ pion) ; $0$ machine sur une Route.
* **Défenseurs & Loi des $2$ places :** $0$ Défenseur couché nulle part ; $\le 2$ Défenseurs sur chaque tuile Recto, au Campement et sur chaque Rêve actif ; $0$ Défenseur hors forêt à l'entrée en Étape 5 ; $0$ Défenseur restant sur une parcelle venant de subir une frappe non piégée.
* **Rêves :** Entrée exclusive en colonne `6` ; $\le 1$ Rêve par colonne ; $0\,\%$ de *Sommeil du Patron* sur le Cœur à blanc (vérification mathématique de l'horloge à 6 pas depuis la colonne `6`).
* **Sac, Sabotages & Tirages bonus :** $N$ Sabotages tous au Campement au départ ($0$ au sac au Tour 1) ; $0$ fouille du sac ; Temps 1c engage exactement $1$ (T1–T5) ou $2$ (T6–T8) machines disponibles sauf épuisement complet des machines disponibles dans le sac.
* **Altérations en Marche arrière :** $\text{Altérations sur machines} + \text{Réserve} = 3$ si `E` joue ($0$ sinon) ; une machine altérée s'engage normalement au Temps 1 et ne rend son jeton qu'au point 5 de sa frappe en *Marche arrière* (ou si son rayon est rasé).
* **Essaim & Accessoires animaux :** $5$ Insectes en forêt/réserve si `I` joue ; $1$ Duel mono-face, $1$ Croc ($0$ Écaille, $0$ Piège distinct sur `R`), $1$ Vigie sur rayon survivant ; $\le 1$ Piège par parcelle ; $0$ Nid compté dans le *Sommeil* ou l'*Éveil*.

— FIN DU DOCUMENT —