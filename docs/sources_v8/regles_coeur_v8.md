# Amazonia : Dernier Rempart — Règles du Cœur V8 (hors tuiles)

**Statut du document :** Norme maîtresse scellée du **Cœur V8** (fusion consolidée du socle V7.4 et des Chantiers 1 à 6, incluant l'ensemble des arbitrages finaux d'auteur). Aucune option n'y demeure ouverte.
**Usage :** Ce document constitue la référence unique du Cœur V8 pour le moteur de simulation (`amazonia-sim-lab`), la rédaction du livret de règles et la préparation de l'ultime chantier de refonte intégrale des 30 tuiles (**Chantier Tuiles**). Toute observation sur le déclenchement précoce éventuel des victoires anticipées est confiée aux campagnes de simulation (avec poursuite artificielle au Tour 8) en vue d'un éventuel calibrage `V8.1`.

### Conventions d'écriture

* **Acte** désigne l'une des $3$ grandes périodes de la Piste des Tours ; **Étape** désigne l'une des $6$ séquences internes d'un tour.
* On écrit exclusivement **colonne** (jamais « rang ») et **marqueur d'engagement** (jamais « dé retenu d'une machine »).
* Les $4$ noms de tactiques des $6$ colonnes sont : **Enfoncement** (`1`), **Incursion** (`2` et `5`), **Revers** (`3`) et **Pilonnage** (`4` et `6`) — le mot **Assaut** étant strictement réservé à l'*Acte 3 — L'Assaut*.
* `M → O` abrège l'ordre universel des Peuples **`M → R → H → E → I → O`**.

---

## 1. Identité du jeu, Peuples et principes

*Amazonia : Dernier Rempart* V8 est un jeu coopératif asymétrique à communication muette, de $3$ à $6$ joueurs, en $8$ tours au plus répartis en $3$ Actes. L'équipe cherche à maximiser le nombre d'**Arbres debout** survivant sur ses $N$ rayons au moment du décompte final.

### 1.1. Paramètres de la partie

* **Genre :** Coopératif asymétrique ; aucune concertation verbale ni gestuelle codifiée n'est autorisée pendant l'Étape 2 (*Pose muette*).
* **Joueurs :** $N \in \{3, 4, 5, 6\}$ joueurs assis en cercle ; chaque joueur incarne $1$ Peuple distinct et gouverne $1$ rayon de forêt. *(En raison de l'orientation horaire/antihoraire des Débordements, le placement circulaire compte $394$ assises orientées distinctes à rotation près).*
* **Durée :** $8$ tours au plus, scandés en **3 Actes** :
  * **Acte 1 — La Confrontation** (Tour 1) ;
  * **Acte 2 — Le Patron** (Tours 2 à 5) ;
  * **Acte 3 — L'Assaut** (Tours 6 à 8).
* **Objectif :** Maximiser le total d'**Arbres debout** présents sur l'ensemble des $N$ rayons au décompte final, après application des seules tuiles retournées sur leur verso **Repousse** (maximum théorique : $11 \times N$).
* **Fins anticipées :** *Le Sommeil du Patron* et *L'Éveil de la Forêt*, testés au Bilan de chacun des Tours 1 à 7 (§ 10.1).
* **Principe zéro mémoire cachée (`mem_debt == 0`) :** Tout état actif en cours de partie est intégralement matérialisé sur la table :

| Information de jeu | Matérialisation physique directe en V8 |
| :--- | :--- |
| Défenseur ayant déjà paré en forêt ce tour | Défenseur **couché** sur sa parcelle |
| Gardien s'étant activé ce tour | Tuile Gardien **inclinée à $90^\circ$** sur son icône |
| Percée survenue ce tour (Tours 1 à 7) | Marqueur de Tour **incliné à $90^\circ$** |
| Machine engagée et active ce tour | **Marqueur d'engagement** unique posé sur sa colonne (`1..6`) |
| Menace de saccage du Patron active / éteinte | Figurine **Le Patron** dressée **devant le rayon** (active) ou retirée **devant le paravent** du joueur visité (éteinte, repère du rayon conservé) |
| Rayon ouvert au Ralliement | Figurine **Vigie** dressée devant ce rayon |
| Tuile construite ou en *Repousse* | Tuile sur son emplacement actif, ou verso *Repousse* visible sur sa frontière |
| Jetons du sac déjà résolus ce tour | **Défausse du tour** (pile ouverte à côté du sac) |
| Acte en cours | Case du marqueur de Tour ; $2^\text{e}$ dé des joueurs (hors `O`) rangé dans la boîte dès la case `6` |
| Altération en attente sur une machine | Jeton d'Altération posé sur la figurine de la machine |

### 1.2. Les six Peuples et les trois modules

| Code | Peuple | Tuiles gouvernées | Module | Composantes natives du Cœur (actives dès le Tour 1) |
| :---: | :--- | :--- | :--- | :--- |
| **`M`** | Mammifères | Gardiens | Gardiens & Éveil | **Duel** mono-face : barrage d'avancée immédiat (§ 7.1) |
| **`R`** | Reptiles | Gardiens | Gardiens & Éveil | **Croc** fondateur (Piège unique de `R`) : embuscade agile à $1$ Défenseur debout à l'Accalmie (§ 7.2) |
| **`O`** | Oiseaux | Gardiens | Gardiens & Éveil | **$2$ dés au choix** du Tour 1 au Tour 8 ; **Vigie** et **Ralliement** du $1^\text{er}$ Défenseur (§ 7.3) |
| **`H`** | Humains | Rêves | Rêves & Sommeil | Chamanes **Tambour** et **Chant** : entraide universelle dès le $1^\text{er}$ pion, double Étouffement, Dérive *Passe-Muraille* (§ 7.4) |
| **`E`** | Entités | Rêves | Rêves & Sommeil | **$3$ Altérations** en circuit fermé : *Altération fondatrice* et *Envoûtement* sur les Rêves (§ 7.5) |
| **`I`** | Insectes | Nids | Essaim | **$5$ Insectes** en circuit fermé : *Essaim fondateur*, Éclosion autonome, *Harcèlement* et Parade (§ 7.6) |

* **Compteurs de table :** $A \in \{0, 1, 2, 3\}$ désigne le nombre de Peuples animaux (`M`, `R`, `O`) autour de la table ; $o \in \{0, 1, 2\}$ désigne le nombre de Peuples oniriques (`H`, `E`).
* **Étanchéité modulaire :**
  * Si $A = 0$ : *La Piste des Gardiens* et *L'Éveil de la Forêt* sont hors jeu ; **aucune icône ne s'allume jamais**.
  * Si $o = 0$ : aucune tuile Rêve n'est en jeu ; *Le Sommeil du Patron* est inactif.
  * Si `I` est absent : aucun jeton Insecte ni tuile Nid n'est en jeu ; le Temps 3 de l'Ouverture est sauté.
  * Si `E` est absent : aucun jeton d'Altération n'est en jeu ; tout effet *Altérer* est ignoré.
  * Si `M`, `R` ou `O` est absent : son accessoire propre (*Duel*, *Croc* ou *Vigie*) reste dans la boîte (sans `O`, il n'y a pas de *Ralliement*).
* **Pool de tuiles ($2 \times N$ tuiles, $100\,\%$ publiques dès la mise en place) :** La frontière entre deux voisins `X` et `Y` porte $2$ tuiles orientées : `X > Y` (gouvernée par `X`) et `Y > X` (gouvernée par `Y`). Chaque joueur gouverne donc exactement $2$ tuiles appartenant à la famille de son Peuple.

### 1.3. Ordre universel et gouvernance unitaire

* **Ordre fixe des Peuples :** **`M → R → H → E → I → O`**. Sur un même rayon : **`Abatteuse → Bulldozer`** (jamais inversé).
* Cet ordre unique régit sans vote : la pioche en cas de pénurie théorique (Étape 1), les constructions simultanées (Étape 3), les Sabotages (Temps 2), les attaques à colonne égale (Étape 5) et l'Accalmie (Étape 6.1).
* **Gouvernance unitaire :** Toute décision relative à une tuile appartient à son seul Peuple gouverneur ; toute décision de rayon (Piège personnel, action d'Accalmie) au propriétaire de ce rayon ; tout usage d'un accessoire ou d'une réserve à son seul Peuple.

### 1.4. Les quatre Règles d'or

1. **Primauté de la tuile :** Le texte d'une tuile l'emporte sur le Cœur, pour sa seule portée.
2. **L'impossible s'ignore :** Un effet s'applique autant qu'il le peut ; la part impossible est ignorée, sans compensation.
3. **Une tuile agit depuis son emplacement :** Une tuile construite n'agit que depuis son emplacement actif (icône, colonne ou parcelle). Dès qu'elle le quitte (démontage, Inhalation, Enracinement), tous ses effets cessent immédiatement, Loi passive comprise. En *Repousse*, elle n'a d'autre effet que son verso.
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
| Jetons **Sabotage** | $N - 1$ au Campement + $1$ au sac ($2$ au sac à $3$ joueurs) | Soit $4$ Sabotages à $3\text{–}4$ joueurs, $5$ à $5$ joueurs, $6$ à $6$ joueurs |
| Sac opaque & Défausse du tour | $1$ sac | La *Défausse du tour* est une pile ouverte posée à côté du sac |
| **Le Campement** | $1$ tuile commune | Dépôt à $2$ places |
| ***La fumée du cigare*** | $1$ piste fixe | $6$ colonnes imprimées en dur (`1` à `6`) |
| Piste des Tours & marqueur | $1$ piste (`1` à `8`) + $1$ pion | Bascules imprimées sur les cases `2` et `6` ; rappel « $2$ tirages bonus » sur `6–8` |
| ***La Piste des Gardiens*** | $1$ piste à $6$ icônes | Utilisée uniquement si $A \ge 1$ |
| Défenseurs (`Réflexion / Définitif`) | $2$ par joueur | Pour `H` : $2$ figurines distinctes (**Tambour** et **Chant**) |
| Paravents | $1$ par joueur | — |
| Dés à $6$ faces | $2$ par joueur + $2$ dés du sac | Les $2$ dés du sac servent aux tirages bonus T1–T8 ; le $2^\text{e}$ dé des joueurs (hors `O`) est rangé à l'Acte 3 |
| Pièges personnels | $1$ par rayon (sauf `R`) | Le **Croc** tient lieu de Piège personnel du rayon `R` |
| Accessoires animaux (`M, R, O`) | $1$ **Duel** · $1$ **Croc** · $1$ **Vigie** | Présents uniquement si leur Peuple respectif joue |
| Réserve d'Altération (`E`) | $3$ jetons | Circuit fermé, uniquement si `E` joue |
| L'Essaim (`I`) | $5$ jetons Insecte | Circuit fermé, uniquement si `I` joue |
| Tuiles | $2 \times N$ tuiles | $2$ par frontière active (Recto à construire / Verso *Repousse*) |

### 2.2. Procédure de mise en place

1. Asseoir les $N$ joueurs autour du plateau. Le **sens horaire** (vu du dessus du plateau, comme le sens de jeu usuel) oriente les Débordements de la colonne `2`, et le **sens antihoraire** ceux de la colonne `5`.
2. Garnir chaque rayon de ses $11$ pions **Arbre debout** (`1, 2, 2, 3, 3` de `p = 1` à `p = 5`).
3. Poser sur chaque rayon son **Bulldozer en `p = 2`** et son **Abatteuse en `p = 3`** (`p = 1, 4, 5` sont libres).
4. Placer les $2 \times N$ tuiles sur leurs frontières respectives, **face Recto non construite** (`0` tuile sur les pistes ou en forêt).
5. Placer **$N - 1$ Sabotages** sur *Le Campement*, et mettre dans le sac opaque les $2 \times N$ jetons Machine ainsi que **$1$ Sabotage** (**$2$ Sabotages** dans le sac à $3$ joueurs). Poser les $2$ dés du sac à côté du sac.
6. Poser le **jeton Le Patron** en attente sur la **case `2`** de la Piste des Tours, la **figurine Le Patron** de côté, et le **marqueur de Tour** droit sur la **case `1`**.
7. Remettre à chaque joueur son paravent, ses $2$ Défenseurs, ses $2$ dés, et — sauf pour `R` — le **Piège personnel** de son rayon en réserve visible.
8. Mettre en place les fondations des Peuples présents :
   * **`M` (Mammifères) :** pose le jeton **Duel** dans sa réserve visible.
   * **`R` (Reptiles) :** pose son **Croc fondateur** sur une parcelle survivante de son propre rayon au choix (`p = 1` à `p = 5`, y compris sous une machine).
   * **`O` (Oiseaux) :** dresse la figurine **Vigie** au bord du plateau devant son propre rayon.
   * **`H` (Humains) :** prend ses deux Chamanes (*Tambour* et *Chant*) ; aucune fondation sur le plateau.
   * **`E` (Entités) :** pose **$1$ Altération fondatrice** sur l'une des deux machines de son propre rayon (`p = 2` ou `p = 3`) ; les $2$ jetons restants forment sa **Réserve d'Altération** publique.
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
  * tous les **Défenseurs** présents rentrent immédiatement en main ;
  * tout **Piège** (Piège personnel ou Croc), **Duel** ou **Insecte** présent retourne dans sa réserve respective ;
  * toute **machine** présente sur cette case se **replie** sur la $1^\text{re}$ parcelle survivante vers la bordure (ou, s'il n'en existe aucune vers la bordure, sur la $1^\text{re}$ parcelle survivante vers le cœur) — à l'exception d'une machine attaquante qui avance au point `6` de sa propre frappe (§ 8.6, point 5).
* **Destruction complète d'un rayon (rayon rasé) :** Lorsqu'un rayon n'a plus aucune parcelle survivante, ses deux figurines de machines sont définitivement retirées du jeu (leurs marqueurs d'engagement éventuels sur la piste sont retirés et leur éventuelle Altération retourne dans la Réserve d'Altération), sans jamais fouiller le sac pour chercher leurs jetons (§ 5.1). Si la **Vigie** se dressait devant ce rayon, `O` la déplace aussitôt devant un rayon survivant de son choix.
* **Statut d'une Route :** Une Route est toujours sautée le long d'un rayon et ne peut recevoir ni machine, ni Nid, ni Défenseur, ni Piège, ni Insecte, ni Duel (sauf texte explicite de tuile).
* **Zéro écrasement :** L'entrée ou le passage d'une machine sur une parcelle survivante laisse intacts tous les éléments présents (Nid, Insectes, Piège, Duel, Défenseurs).

### 3.3. Le Dernier Rempart

* **Définition dynamique :** Sur chaque rayon non rasé, le **Dernier Rempart** est sa **parcelle survivante la plus proche du cœur** (celle d'indice `p` le plus élevé). Dès que `p = 5` devient une Route, `p = 4` devient immédiatement le nouveau Dernier Rempart du rayon, et ainsi de suite jusqu'à `p = 1`.
* Toute frappe de machine non parée ni piégée qui cible un *Dernier Rempart* inflige une **Coupe rase** (§ 4.1), transformant aussitôt ce Dernier Rempart en Route Forestière et provoquant le repli des machines qui l'occupaient vers la parcelle survivante précédente (qui devient le nouveau Dernier Rempart).

---

## 4. Machines et *La fumée du cigare*

### 4.1. Familles de machines et dégâts

Toutes les machines restent mobiles du Tour 1 au Tour 8. Lorsqu'une frappe n'est ni parée ni piégée (hors *Frappe à blanc*) :

* **Hors Dernier Rempart (frappe ordinaire selon la famille) :**
  * **Abatteuse :** retourne tous les *Arbres debout* de la parcelle ciblée sur leur face *Souche* (ne retire jamais de Souches).
  * **Bulldozer :** retourne $1$ *Arbre debout* en *Souche* (s'il y en a au moins $1$), **puis** retire définitivement du plateau toutes les *Souches* de la parcelle ciblée (y compris celle qu'il vient de créer).
* **Sur un Dernier Rempart (*Coupe rase*, Abatteuse comme Bulldozer) :** retire simultanément et définitivement **tous les Arbres debout et toutes les Souches** de ce Dernier Rempart (qui devient immédiatement une Route Forestière).

### 4.2. La piste des tactiques fixe à 6 colonnes (*La fumée du cigare*)

Chaque colonne dépense le même budget : soit **avancer d'$1$ parcelle vers le cœur à Seuil normal (`+0`)**, soit **rester ancrée sur place à Seuil augmenté (`+1`)**.

| Colonne | Nom officiel | Cible de la frappe | Modif. Seuil | Après la frappe (hors Dernier Rempart initial) | Si la machine occupe déjà son *Dernier Rempart* avant la frappe |
| :---: | :--- | :--- | :---: | :--- | :--- |
| **`1`** | **Enfoncement** | **Sur place** (parcelle occupée) | **`+0`** | **Avance** d'$1$ parcelle survivante vers le cœur | Frappe **Sur place** (*Coupe rase* si Percée) à Seuil `+0` ; **n'avance pas** |
| **`2`** | **Incursion (`↻`)** | **Devant** ($1^\text{re}$ parcelle survivante vers le cœur) | **`+0`** | **Avance** d'$1$ parcelle survivante vers le cœur | **Débordement horaire (`↻`)** sur le *Dernier Rempart* du $1^\text{er}$ rayon voisin horaire, à Seuil `+0`, **sans bouger** |
| **`3`** | **Revers** | **Derrière** ($1^\text{re}$ parcelle survivante vers la bordure ; sinon **Sur place**) | **`+1`** | **Reste sur place** | Frappe **Derrière** (ordinaire, `+1`) sans bouger ; ou **Sur place** (*Coupe rase*, `+1`) si seule parcelle survivante du rayon |
| **`4`** | **Pilonnage** | **Sur place** (parcelle occupée) | **`+1`** | **Reste sur place** | Frappe **Sur place** (*Coupe rase* si Percée) à Seuil `+1`, **sans bouger** |
| **`5`** | **Incursion (`↺`)** | **Devant** ($1^\text{re}$ parcelle survivante vers le cœur) | **`+0`** | **Avance** d'$1$ parcelle survivante vers le cœur | **Débordement antihoraire (`↺`)** sur le *Dernier Rempart* du $1^\text{er}$ rayon voisin antihoraire, à Seuil `+0`, **sans bouger** |
| **`6`** | **Pilonnage** | **Sur place** (parcelle occupée) | **`+1`** | **Reste sur place** | Frappe **Sur place** (*Coupe rase* si Percée) à Seuil `+1`, **sans bouger** |

### 4.3. Formule unique du Seuil de parade

$$\text{Seuil} = \text{Chiffre gravé de la parcelle effectivement ciblée} + \begin{cases} 0 & \text{en colonnes } 1, 2, 5 \text{ (\emph{Enfoncement}, \emph{Incursions})} \\ 1 & \text{en colonnes } 3, 4, 6 \text{ (\emph{Revers}, \emph{Pilonnages})} \end{cases}$$

Le Seuil maximal absolu est donc `4` (`3 + 1`, toujours parable même à $3$ joueurs), et tout *Débordement* (`2` ou `5`) se résout à Seuil normal (`+0`, soit au plus `3`).

### 4.4. Loi de la cible, Débordement et « Zéro frappe dans le vide »

* **Lecture $100\,\%$ locale sur la parcelle ciblée :** Chiffre gravé, Piège, Défenseurs (debout et couchés), Insectes, Duel, statut de *Dernier Rempart*, création de Route et replis, présence de la **figurine Le Patron** devant le rayon de la parcelle ciblée — tout s'évalue exclusivement sur la parcelle visée. La machine n'apporte que sa colonne (modificateur de Seuil et avancée) et sa famille (dégâts hors Dernier Rempart).
* **Débordement (`↻` en colonne `2`, `↺` en colonne `5`) :** Lorsqu'une machine occupe déjà son *Dernier Rempart* au moment de désigner sa cible, elle ne se déplace pas et frappe à distance, de cœur à cœur (sans traverser aucune Route), le *Dernier Rempart* du $1^\text{er}$ rayon voisin correspondant. Le Patron éventuel est vérifié sur ce rayon voisin frappé.
* **Zéro frappe dans le vide (rabattement *Sur place*) :** S'il n'existe aucune parcelle survivante valide dans la direction indiquée par sa colonne — **Revers (`3`)** sans parcelle survivante vers la bordure, ou **Débordement (`2` ou `5`)** vers un $1^\text{er}$ voisin intégralement rasé (le tir ne saute jamais au rayon suivant) —, la machine n'avance pas et **rabat sa frappe Sur place** en conservant le modificateur de Seuil de sa colonne (`+1` en `3`, `+0` en `2` et `5`).

### 4.5. Frappe à blanc et Percée

* **Frappe à blanc :** Cas unique d'une **Abatteuse** ciblant une parcelle survivante à **$0$ Arbre debout** qui **n'est pas un Dernier Rempart**. Le choc est intégralement ignoré ($0$ Piège ni Insecte consommé, $0$ Défenseur couché, Duel inchangé, $0$ icône allumée, marqueur de Tour laissé droit), mais **la machine effectue normalement l'avancée vers le cœur prévue par sa colonne** (`1, 2, 5`).
* **Percée :** Toute frappe ni parée ni piégée qui n'est pas une *Frappe à blanc*. Elle abat ou retire toujours au moins $1$ pion de forêt, incline le marqueur de Tour à $90^\circ$ aux Tours 1 à 7, et allume l'icône `Alerte`.

### 4.6. Engagement, marqueur unique et Altération

* À l'Engagement (Étape 4 — Temps 1), toute machine engagée qui porte un jeton d'**Altération** **ne s'engage pas** : elle **Recule** d'$1$ parcelle survivante vers la bordure, rend son Altération à la Réserve d'Altération, et son jeton rejoint la *Défausse du tour* (ou le dé du Bulldozer du Patron est rendu à son joueur).
* Sinon, elle devient **active** et reçoit sur sa colonne **un seul marqueur d'engagement** :
  * son propre **jeton Machine** (pioché par un joueur ou lors d'un tirage bonus) ;
  * le **jeton Le Patron** (pour l'Abatteuse engagée par Le Patron) ;
  * le **dé du joueur `P`** (pour le Bulldozer engagé par Le Patron).
* Déplacer une machine sur la piste (*Harcèlement*, tuile) consiste à déplacer ce marqueur ; l'**Étouffer** consiste à retirer ce marqueur de la piste (jeton vers la *Défausse du tour*, dé rendu à `P`). Aucun dé écarté n'est jamais conservé sur la table. Chaque colonne peut accueillir jusqu'à $5$ marqueurs à côté d'une tuile Rêve.

---

## 5. Supports communs

### 5.1. Sac opaque, Défausse du tour et interdiction de fouille

* **Défausse du tour :** Pile ouverte à côté du sac qui reçoit tout jeton révélé dès que son rôle est achevé (jeton bonus sans effet ou jeton *Le Patron* n'engageant pas d'Abatteuse en Temps 1 ; machine altérée en Temps 1c ; Sabotage résolu en Temps 2 ; machine sitôt Étouffée ou à la fin de sa frappe en Étape 5). Au Ménage, toute la *Défausse du tour* rentre dans le sac en un seul geste.
* **Zéro fouille du sac :** On ne fouille jamais le sac opaque. Lorsqu'un jeton appartenant à une machine d'un rayon déjà rasé est pioché (par un joueur à l'Étape 1 ou lors d'un tirage bonus en Temps 1b), il est simplement écarté définitivement dans la boîte et l'on repioche aussitôt un jeton de remplacement. En cas de pénurie théorique de jetons à l'Étape 1, on sert dans l'ordre `M → O` et tout joueur restant ne pioche pas.

### 5.2. Le Campement

* Dépôt commun à $2$ places. Tant qu'il porte $\ge 1$ Sabotage, les joueurs peuvent y poser des Défenseurs à l'Étape 2 ($0$ Insecte). Si ses $2$ places sont occupées à l'Étape 3, on **Sème au sac** $1$ Sabotage du Campement (sans allumer d'icône) et les $2$ Défenseurs rentrent en main (de $3$ à $6$ joueurs).

### 5.3. Piste des Tours : les 3 Actes et les 2 bascules matérielles

| Acte | Nom officiel | Tours | Sac opaque | Dés lancés sous paravent *(hors `O`)* | Tirages bonus (Temps 1b) |
| :---: | :--- | :---: | :--- | :--- | :--- |
| **Acte 1** | **La Confrontation** | **Tour 1** | Sans *Le Patron* (posé sur la case `2`) | **$2$ dés** (sur une machine, le plus petit engagera la machine à l'ouverture) | **$1$ jeton** au $\max(2\text{d}6)$ |
| **Acte 2** | **Le Patron** | **Tours 2 à 5** | Avec *Le Patron* | **$2$ dés** (gardés cachés derrière le paravent jusqu'à l'ouverture) | **$1$ jeton** au $\max(2\text{d}6)$ |
| **Acte 3** | **L'Assaut** | **Tours 6 à 8** | Avec *Le Patron* | **$1$ seul dé** (`2e` dé rangé dans la boîte) | **$2$ jetons** successifs, chacun au $\max(2\text{d}6)$ |

* *Exception permanente des Oiseaux (`O`) :* Du Tour 1 au Tour 8, `O` lance toujours $2$ dés sous paravent (§ 7.3).
* **Exécution des 2 bascules en fin de Ménage :**
  * **Entrée sur la case `2` (fin du Tour 1) :** glisser le jeton *Le Patron* dans le sac opaque.
  * **Entrée sur la case `6` (fin du Tour 5) :** chaque joueur (hors `O`) range définitivement son second dé dans la boîte (les $2$ dés du sac demeurent près du sac), et la piste rappelle le passage à $2$ tirages bonus par tour.

### 5.4. *La Piste des Gardiens* (active uniquement si $A \ge 1$)

Si $A = 0$, aucune icône ne s'allume jamais. Si $A \ge 1$, la piste comporte $6$ icônes (max $1$ Gardien par icône) scindées entre **Aube** (Étape 4) et **Bataille** (Étape 5) :

* **Icônes d'Aube :** `Sabotage` (résolution d'un Sabotage de joueur au Temps 2, même si aucun recul n'a pu être effectué ; jamais sur tirage bonus ni semis) · `Rêve` (clôture d'un Rêve défendu au point 5, même inhalé ou à $0$ Étouffement) · `Insecte` (chaque Éclosion au Temps 3a et chaque Harcèlement au Temps 3b).
* **Icônes de Bataille :** `Piégeage` (frappe parée par un Piège) · `Parade` (toute Parade classique réussie, avec ou sans Insectes défaussés) · `Alerte` (toute Percée).
* **Résolution :** Une fois l'action ou la frappe achevée, si un Gardien **droit** occupe l'icône allumée, son gouverneur applique son éventuel pouvoir (fenêtre *Icône*) puis **incline ce Gardien à $90^\circ$** jusqu'au Ménage (`1` activation max/tour), ce qui le rend éligible à l'Enracinement lors de l'Accalmie du tour.

### 5.5. Défenseurs et principe unique de retour en main

* Chaque joueur pose obligatoirement ses $2$ Défenseurs à l'Étape 2.
* **Principe unique de séjour :**
  * **Hors forêt** (frontières, Campement, Rêves), un Défenseur n'a aucune posture et **rentre immédiatement dans la main de son propriétaire** dès que l'opération qui l'a mobilisé est résolue, démontée ou devenue impossible (et au plus tard en fin d'Étape 3 pour les frontières/Campement, ou au point 5 de clôture pour un Rêve).
  * **En forêt**, un Défenseur est **debout** ou **couché**. Une Parade classique couche sur place les Défenseurs debout de la parcelle (couchés, ils continuent de compter au Seuil pour toutes les frappes suivantes du tour ; la posture debout n'est requise qu'à l'Accalmie). Il reste en forêt jusqu'au Ménage, sauf si sa parcelle devient une Route ou s'il est repris pour un Enracinement à l'Accalmie.
* Un Défenseur rentré en main ne retourne plus en jeu durant le tour en cours (hors texte de tuile). À l'entrée en Étape 5, $100\,\%$ des Défenseurs en jeu sont donc en forêt.

### 5.6. Les Pièges (unicité stricte)

* La catégorie des **Pièges** réunit les Pièges personnels des rayons (hors `R`) et le **Croc** de `R`.
* **Unicité :** Une parcelle ne peut **jamais porter plus d'$1$ Piège**.
* Lorsqu'une frappe réelle (hors *Frappe à blanc*) cible une parcelle portant un Piège, ce Piège pare seul la frappe, retourne dans sa réserve respective et allume `Piégeage`. Hors morsure ou création de Route, un Piège reste en place d'un tour sur l'autre.

---

## 6. Cycle de vie générique des tuiles dans le Cœur

Toute tuile (`X > Y`, gouvernée par `X`, de famille Gardien, Rêve ou Nid, dotée au verso d'une valeur de *Repousse* `1`, `2` ou `1 + 1`) traverse exactement **trois états** :

1. **Recto non construite (sur sa frontière) :** Peut recevoir des Défenseurs à l'Étape 2 si son emplacement d'accueil est disponible (au moins une de ses icônes imprimées libre pour un Gardien ; une colonne libre de Rêve sur *La fumée du cigare* pour un Rêve ; une parcelle survivante sans machine ni autre Nid sur l'un des $2$ rayons de sa frontière pour un Nid).
2. **Construite, active (sur son icône, sur la colonne libre la plus à droite `6, 5…`, ou sur sa parcelle) :** Mise en jeu à l'Étape 3 dès qu'elle réunit $2$ Défenseurs (qui rentrent aussitôt en main). Elle agit depuis cet emplacement et peut être démontée vers sa frontière face Recto par **Le Patron** (§ 9) — ou par l'ouverture d'une Route sur sa parcelle s'il s'agit d'un Nid.
3. **En *Repousse* (verso visible sur sa frontière, définitif) :** Acquise uniquement par **Inhalation** en colonne `1` (Rêve, Temps 4) ou par **Enracinement** à l'Accalmie (Gardien incliné ou Nid, Étape 6.1). Totalement immunisée contre Le Patron, elle ne reçoit plus jamais de Défenseur, compte pour les victoires anticipées et convertit ses Souches survivantes au décompte final.

---

## 7. Les six Peuples : pouvoirs natifs et accessoires

### 7.1. Mammifères (`M`) — Le Duel (barrage mono-face immédiat)

* **Matériel & temps natif (Étape 2) :** $1$ jeton **Duel** mono-face (débute en réserve devant `M`). Lorsque `M` pose l'un de ses Défenseurs sur une parcelle survivante de forêt (ou ajuste son $2^\text{e}$ Défenseur encore face `Réflexion`), il peut poser le Duel depuis sa réserve ou le déplacer depuis une autre parcelle jusque sur la parcelle de ce Défenseur (*Ralliement* compris). Dès que les $2$ pions de `M` sont sur `Définitif`, le Duel ne bouge plus.
* **Effet de barrage :** Lors du point 6 (*Avancée*) d'une frappe, **aucune machine ne peut entrer sur la parcelle du Duel ni quitter la parcelle du Duel pour avancer vers le cœur** (elle reste sur sa parcelle). Le Duel n'empêche jamais une frappe, un *Recul* ni un *Repli*.
* **Persistance :** Reste en place après une Parade, un Piégeage, une *Frappe à blanc* et au Ménage. Retourne dans la réserve de `M` uniquement si une **Percée** touche sa parcelle ou si elle devient une Route.

### 7.2. Reptiles (`R`) — Le Croc (Piège fondateur et embuscade agile)

* **Matériel & mise en place :** $1$ jeton **Croc**, qui est l'unique Piège du Peuple `R` (aucun autre Piège personnel sur le rayon `R`). Posé à la mise en place (*Croc fondateur*) sur une parcelle du rayon `R`.
* **Temps natif (Étape 6.1 — Accalmie des Tours 1 à 7) :** En guise d'unique action d'Accalmie du tour, `R` peut **poser ou déplacer le Croc** (pris dans sa réserve ou sur sa parcelle actuelle en forêt) pour le placer sur une autre parcelle survivante de **n'importe quel rayon de la table**, sans machine ni autre Piège, portant **au moins $1$ Défenseur encore debout** (de tout Peuple ; ce pion reste debout sur place).

### 7.3. Oiseaux (`O`) — Agilité aux dés, Vigie et Ralliement

* **Pioche commune & $2$ dés permanents (Tours 1 à 8) :** `O` pioche $1$ jeton comme tout joueur. Du Tour 1 au Tour 8, `O` lance toujours **$2$ dés** sous paravent : sur une Machine (ou sur *Le Patron* à l'Acte 3 pour fixer la colonne de la frappe jumelée), `O` choisit librement lequel de ses $2$ dés il retient ; sur *Le Patron* à l'Acte 2, ses $2$ dés suivent l'attribution commune ($\max \to$ Abatteuse, $\min \to$ Bulldozer).
* **Orientation de la Vigie (fin de l'Étape 1) :** Dressée au bord du plateau devant **exactement $1$ rayon survivant** (*le rayon de la Vigie*, ses parcelles survivantes et ses deux machines ; jamais une colonne). Une fois par tour, à la fin de l'Étape 1 (après que tous ont consulté leur pioche et lancé leurs dés, avant l'Étape 2), `O` peut déplacer la Vigie devant n'importe quel rayon survivant (ou la laisser en place).
* **Ralliement (Étape 2.1) :** Tout joueur de la table peut poser son **$1^\text{er}$ Défenseur** sur n'importe quelle **parcelle survivante du rayon de la Vigie**, comme sur son propre rayon (sans ouvrir les frontières de tuiles de ce rayon aux non-voisins).

### 7.4. Humains (`H`) — Les Chamanes (*Tambour* & *Chant*)

* **Entraide universelle dès le $1^\text{er}$ Défenseur (Étape 2.1) :** Quel que soit le Chamane posé (*Tambour* ou *Chant*), `H` ignore toute restriction de rayon et de frontière dès son $1^\text{er}$ pion (accès à toutes les parcelles survivantes, toutes les tuiles Recto constructibles des $N$ frontières, tous les Rêves actifs et le Campement). Hors des Rêves, les deux figurines sont équivalentes.
* **Sur un Rêve (Temps 4) :** Le **Tambour** vaut **$2$ Étouffements** au point 1 ; le **Chant** vaut $1$ Étouffement au point 1 et déclenche la **Dérive *Passe-Muraille*** au point 3 (combinés sur le même Rêve : $3$ Étouffements + *Passe-Muraille*).

### 7.5. Entités (`E`) — Réserve fermée d'Altérations et Envoûtement

* **Circuit fermé ($3$ jetons) :** $1$ *Altération fondatrice* posée sur une machine de `E` à la mise en place + $2$ en Réserve d'Altération publique ($\text{sur machines} + \text{réserve} = 3$ à tout instant).
* **Envoûtement (point 1 d'un Rêve au Temps 4) :** Sur tout Rêve (de `E` ou de `H`) qui vient d'Étouffer **au moins $1$ machine** au point 1 **ET** sur lequel au moins **$1$ Défenseur de `E`** est présent, `E` **Altère** immédiatement $1$ des machines tout juste étouffées par ce Rêve (max $1$ Envoûtement par Rêve résolu ; ignoré si la Réserve d'Altération est vide ou si ces machines sont déjà altérées).

### 7.6. Insectes (`I`) — L'Essaim en circuit fermé

* **Circuit fermé ($5$ jetons) & Loi de la parcelle :** $2$ Insectes posés sur `I` à la mise en place (*Essaim fondateur*) + $3$ en réserve publique ($\text{en forêt} + \text{réserve} = 5$). Dans le Cœur, un Insecte en jeu occupe toujours une parcelle survivante de forêt, ne compte jamais comme un Défenseur, persiste au Ménage (ainsi qu'au passage d'une machine, au démontage ou à l'Enracinement d'un Nid) et retourne en réserve dès qu'il est défaussé (*Harcèlement*, *Parade*) ou que sa parcelle devient une Route.

---

## 8. Séquence canonique d'un tour en 6 Étapes

### 8.1. Étape 1 — Pioche, dés secrets et Vigie *(paravents fermés)*

1. **Pioche :** Chaque joueur pioche $1$ jeton dans le sac opaque et le consulte secrètement derrière son paravent.
2. **Dés sous paravent :**
   * Aux **Actes 1 et 2 (Tours 1 à 5)**, chaque joueur lance $2$ dés et **conserve ses deux dés cachés derrière son paravent jusqu'à l'ouverture simultanée de l'Étape 4** (afin de ne donner aucun indice sur la détention éventuelle du jeton *Le Patron*, sachant qu'une machine piochée par un joueur hors `O` utilisera le plus petit des deux dés).
   * À l'**Acte 3 (Tours 6 à 8)**, chaque joueur hors `O` lance son unique dé (`O` lance toujours ses $2$ dés).
3. **Orientation de la Vigie :** Si `O` joue, il peut déplacer la **Vigie** devant tout rayon survivant (ou la laisser en place).

### 8.2. Étape 2 — Pose muette *(paravents fermés, silence complet)*

1. **2.1 — $1^\text{er}$ Défenseur (temps réel libre, posé directement face `Définitif`) :** Sur une parcelle survivante de son propre rayon (ou de tout rayon si le sien est rasé), sur une parcelle survivante du **rayon de la Vigie** (*Ralliement*), sur une tuile Recto à accueil disponible de l'une de ses $2$ frontières, sur un Rêve actif, ou sur une place libre du Campement ($\ge 1$ Sabotage). *(`H` a accès à toute cible légale de la table entière dès ce $1^\text{er}$ pion).*
2. **2.2 — $2^\text{e}$ Défenseur (posé face `Réflexion`, ajustable jusqu'au retournement sur `Définitif`) :** Mêmes types de cibles ouverts à toute la table. `M` peut associer le **Duel** à l'un de ses pions en forêt (§ 7.1). Dès que $N - 1$ joueurs ont validé sur `Définitif`, le dernier effectue au plus $1$ ultime ajustement puis valide. *(Interdits absolus : frontière vide, tuile en Repousse, Route).*

### 8.3. Étape 3 — Constructions et Campement *(paravents fermés)*

1. Dans l'ordre `M → O` des gouverneurs, toute tuile Recto réunissant $2$ Défenseurs est construite sur son emplacement actif (§ 6) et ses $2$ bâtisseurs rentrent en main.
2. Si *Le Campement* réunit $2$ Défenseurs, on **Sème au sac** $1$ Sabotage du Campement (sans icône) et les $2$ pions rentrent en main.
3. Tout Défenseur resté isolé (`1/2`) ou dont la construction est devenue impossible rentre immédiatement en main.

### 8.4. Étape 4 — Ouverture des paravents *(paravents ouverts, 4 Temps)*

Tous les paravents s'ouvrent simultanément, puis on résout dans l'ordre :

* **Temps 1 — Engagement :**
  * **1a. Le Patron** *(Tours 2 à 8)* : Si un joueur `P` révèle le jeton *Le Patron*, la **figurine Le Patron** est dressée devant le rayon de `P`. Parmi les machines du rayon de `P` **dont la figurine est encore présente sur le plateau** et dont le jeton Machine n'est révélé sous aucun autre paravent ce tour (*machines disponibles*), sans fouiller le sac : l'**Abatteuse** disponible prend la colonne du **plus grand dé retenu** par `P` (marquée par le jeton *Le Patron*) et le **Bulldozer** disponible prend la colonne du **plus petit dé retenu** par `P` (marqué par ce dé). *Conséquence directe à l'Acte 3 (un seul dé retenu par `P`, choisi parmi $2$ si `P = O`) :* les machines disponibles de `P` s'engagent ensemble sur cette même colonne (**frappe jumelée**, résolue dans l'ordre `Abatteuse → Bulldozer`). Si aucune machine de `P` n'est disponible, rien n'est engagé mais la figurine reste dressée devant le rayon de `P` (si le rayon n'est pas rasé).
  * **1b. Tirage(s) bonus :** Tirer du sac $1$ jeton (Tours 1–5) ou $2$ jetons successifs (Tours 6–8). Tout jeton d'une machine présente sur le plateau et **non encore engagée ce tour** l'engage sur la colonne du $\max(2\text{d}6)$ lancé avec les dés du sac ; tout autre jeton (*Le Patron*, *Sabotage*, machine déjà engagée) va directement à la *Défausse du tour* sans effet.
  * **1c. Altérations et pose des marqueurs :** Dans l'ordre `M → O`, toute machine engagée portant une Altération ne s'engage pas (elle Recule d'$1$ parcelle, rend son Altération à la réserve `E` et son jeton va à la Défausse / dé rendu à `P`) ; toutes les autres reçoivent leur **marqueur d'engagement** unique sur leur colonne, et tous les autres dés sont aussitôt repris.
* **Temps 2 — Sabotages** *(ordre `M → O`)* : Chaque Sabotage révélé par un joueur fait **Reculer** d'$1$ parcelle une machine de son rayon ou d'un rayon voisin, allume `Sabotage`, puis rejoint la *Défausse du tour*.
* **Temps 3 — L'Essaim** *(si `I` joue)* :
  * **3a. Éclosion :** Dans l'ordre choisi par `I`, chaque Nid actif en forêt **Pond $1$ Insecte** sur sa propre parcelle ou sur une parcelle survivante adjacente de son rayon (*Routes sautées*), résout son éventuel pouvoir de tuile (fenêtre *Éclosion*), puis allume `Insecte`.
  * **3b. Harcèlement :** Dans l'ordre librement choisi par `I`, pour toute machine active non encore harcelée ce tour dont la parcelle occupée porte $\ge 1$ Insecte, `I` peut défausser en réserve $1$ Insecte de cette parcelle pour décaler le marqueur de cette machine de $-1$ ou $+1$ colonne (borné à `1..6`, max $1$ Harcèlement par machine active et par tour), en allumant `Insecte` après chaque Harcèlement.
* **Temps 4 — Rêves défendus :** Tant qu'il existe au moins $1$ Rêve portant $\ge 1$ Défenseur, sélectionner **le plus à gauche** et appliquer les **5 points invariables** :
  1. **Étouffements & Envoûtement :** Capacité $k = \text{Défenseurs présents}$ (`Tambour` $= 2$) ; le gouverneur Étouffe de $0$ à $k$ machines actives de la colonne ; si $\ge 1$ machine est étouffée avec $\ge 1$ Défenseur de `E` présent, `E` applique l'**Envoûtement** (§ 7.5).
  2. **Fenêtre « Rêve » :** Pouvoir éventuel de la tuile (si non appliqué aux points 1 ou 3).
  3. **Dérive (obligatoire dès que sa condition est remplie) :** Si le **`Chant`** est présent (*Dérive Passe-Muraille*), le Rêve Glisse sur la $1^\text{re}$ colonne libre de Rêve à sa gauche, même si sa colonne n'est pas dégagée et en sautant par-dessus les autres Rêves ; sinon (*Dérive ordinaire*), si sa colonne est **dégagée** ($0$ marqueur restant) et que la colonne adjacente à gauche ($c - 1$) est libre de Rêve, il Glisse en $c - 1$.
  4. **Inhalation (en colonne `1` uniquement) :** Si le Rêve occupe alors la colonne `1`, son gouverneur choisit de le laisser actif ou de l'**inhaler** définitivement sur sa frontière face *Repousse* (cessation immédiate de toute Loi passive).
  5. **Clôture :** Tous les Défenseurs encore présents sur ce Rêve rentrent en main, puis l'icône `Rêve` s'allume (si $A \ge 1$).

### 8.5. Étape 5 — Attaques *(colonnes `1 → 6`, puis `M → O`, puis `Abatteuse → Bulldozer`)*

Chaque machine active résout la **fiche de frappe en 9 points** :

1. **Effets préalables éventuels :** Application d'une éventuelle Loi passive de colonne avant désignation de cible.
2. **Cible et Seuil :** Désignation de la parcelle ciblée (§ 4.2 & § 4.4) et calcul du $\text{Seuil} = \text{Chiffre gravé} + 1_{\text{colonne } \in \{3,4,6\}}$.
3. **À blanc ?** Si une Abatteuse cible une parcelle survivante à $0$ Arbre debout hors *Dernier Rempart*, ignorer les points `4` et `5` et passer directement au point `6`.
4. **Protection :**
   * Si la parcelle ciblée porte $1$ **Piège** : frappe parée (le Piège retourne en réserve ; icône = `Piégeage`). Passer au point `6`.
   * Sinon, si $\text{Défenseurs (debout + couchés)} + \text{Insectes} \ge \text{Seuil}$ : Parade classique réussie (défausser en réserve $\max(0, \text{Seuil} - \text{Défenseurs})$ Insectes, coucher sur place les Défenseurs debout ; icône = `Parade`). Passer au point `6`.
   * *(Dans les deux cas, un éventuel Duel reste en place).*
5. **Percée :** Retirer un éventuel **Duel** vers la réserve de `M` ; appliquer une **Coupe rase** si la cible est un *Dernier Rempart*, sinon les dégâts de la famille (§ 4.1) ; si la parcelle tombe à $0$ Arbre et $0$ Souche, la convertir en **Route Forestière** (§ 3.2 — *l'attaquant dont la parcelle devient Route ne se replie pas s'il avance effectivement au point `6` ; sinon il se replie normalement*) ; incliner le marqueur de Tour à $90^\circ$ (Tours 1 à 7) ; icône = `Alerte`.
6. **Avancée :** Si la machine s'active en colonne **`1`, `2` ou `5`**, n'occupait pas déjà son *Dernier Rempart* avant la frappe et n'en est pas empêchée par une Loi passive, elle **avance d'$1$ parcelle survivante vers le cœur comptée depuis sa parcelle actuelle, en sautant toutes les Routes** (y compris celle ouverte au point `5`) — sauf s'il n'existe plus aucune parcelle survivante vers le cœur ou si le **Duel** lui interdit de quitter sa parcelle actuelle ou d'entrer sur la parcelle d'arrivée.
7. **Icône :** Si $A \ge 1$ et qu'une icône a été déclenchée en `4` ou `5`, l'allumer (son Gardien droit éventuel agit puis s'incline à $90^\circ$).
8. **Le Patron :** Si le point `5` a abattu ou retiré **au moins $1$ Arbre debout** sur un rayon devant lequel se dresse la **figurine Le Patron**, appliquer la sanction (§ 9).
9. **Fin de l'activation :** Retirer le marqueur d'engagement de la colonne (jeton vers la *Défausse du tour*, dé rendu à `P`).

### 8.6. Étape 6 — Accalmie, Bilan et Ménage

1. **6.1 — Accalmie *(Tours 1 à 7 uniquement, ordre `M → O`)* :** Chaque Peuple effectue **au plus $1$ action** (ou passe) :
   * **Poser son Piège personnel** *(tout Peuple sauf `R`)* : s'il est en réserve, sur une parcelle survivante de son propre rayon sans machine ni Piège portant **$\ge 2$ Défenseurs debout** (les pions restent sur place).
   * **Poser ou déplacer le Croc** *(`R` uniquement)* : depuis sa réserve ou sa parcelle actuelle, vers une autre parcelle survivante de **tout rayon** sans machine ni Piège portant **$\ge 1$ Défenseur debout** (le pion reste sur place).
   * **Enraciner $1$ Gardien incliné** qu'il gouverne : en faisant rentrer en main **$1$ Défenseur debout** situé sur une parcelle de l'un des $2$ rayons de la frontière de ce Gardien $\to$ la tuile passe définitivement en *Repousse* sur sa frontière.
   * **Enraciner $1$ Nid actif** *(`I` uniquement)* : en faisant rentrer en main **$1$ Défenseur debout** (jamais un Insecte) situé sur la parcelle même de ce Nid $\to$ le Nid passe définitivement en *Repousse* sur sa frontière (Insectes et autres pions restent sur place).
2. **6.2 — Bilan :** Aux Tours 1 à 7, test des victoires anticipées (§ 10.1). Au Tour 8 (sans Accalmie), décompte final direct (§ 10.2).
3. **6.3 — Ménage *(Tours 1 à 7 si la partie continue)* :** (a) Tous les Défenseurs en forêt rentrent en main et la figurine *Le Patron* est mise de côté ; (b) tous les Gardiens inclinés se redressent ; (c) toute la *Défausse du tour* rentre dans le sac ; (d) le marqueur de Tour avance d'une case, se redresse et exécute la bascule éventuelle imprimée sur sa nouvelle case (`Case 2` ou `Case 6`, § 5.3).

---

## 9. Le Patron (sanction plafonnée et repère physique sans mémoire)

* **Déclenchement (point 8 de la fiche de frappe) :** La **figurine Le Patron** est actuellement dressée **devant le rayon** de la parcelle frappée (rayon voisin ciblé lors d'un *Débordement*) **ET** l'attaque vient d'abattre ou de retirer **au moins $1$ Arbre debout**.
* **Sanction (max $1$ tuile par tour) :** Si le Peuple gouvernant ce rayon possède au moins $1$ tuile construite active, il en choisit exactement $1$ et la **démonte** sur sa frontière d'origine, face Recto (reconstructible ; une éventuelle $2^\text{e}$ tuile active reste indemne ; les tuiles en *Repousse* sont immunisées). Un Gardien démonté libère son icône ; un Nid démonté laisse ses Insectes et pions sur place ; un Rêve démonté fait cesser sa Loi passive et renvoie ses Défenseurs éventuels en main.
* **Déplacement immédiat de la figurine devant le paravent :** Dès ce premier Arbre debout abattu sur le rayon (qu'une tuile ait été démontée ou que ce Peuple n'ait eu aucune tuile active), **la figurine Le Patron est immédiatement retirée du bord de la forêt et posée devant le paravent du joueur visité jusqu'au Ménage**. Ainsi :
  1. son absence devant le rayon indique à $100\,\%$ que la menace de démontage est éteinte pour le reste du tour ;
  2. sa présence devant le paravent identifie sans effort de mémoire à quel rayon appartiennent l'Abatteuse (marquée par le jeton *Le Patron*) et/ou le Bulldozer (marqué par le dé) engagés par Le Patron s'ils attaquent sur une colonne ultérieure.

---

## 10. Fin de partie et décompte

### 10.1. Victoires anticipées (Bilan des Tours 1 à 7)

Soit $G_{\text{rep}}$, $R_{\text{rep}}$ et $N_{\text{rep}}$ les nombres de Gardiens, Rêves et Nids physiquement en *Repousse* à cet instant :

1. **Le Sommeil du Patron** *(actif uniquement si $o \ge 1$, sans condition sur les Percées)* :
   $$R_{\text{rep}} + \min(1,\, N_{\text{rep}}) \ge o + 1 \quad (\text{seuil } 2 \text{ si } o=1,\ 3 \text{ si } o=2)$$
2. **L'Éveil de la Forêt** *(actif uniquement si $A \ge 1$)* :
   $$G_{\text{rep}} + \min(1,\, N_{\text{rep}}) \ge A + 1 \quad \textbf{ET} \quad \text{Aucune Percée durant tout le tour (marqueur de Tour resté droit)}$$
   *(Seuil $2$ si $A=1$, $3$ si $A=2$, $4$ si $A=3$).*

Un même Nid en *Repousse* compte dans les deux formules. Si les deux conditions sont remplies au même Bilan, l'équipe remporte conjointement la double victoire (`SOMMEIL_AND_EVEIL`).

### 10.2. Tour 8 et décompte final

Au terme de la dernière attaque du Tour 8 (ou dès une victoire anticipée acquise aux Tours 1 à 7), chaque tuile physiquement sur sa face **Repousse** retourne en *Arbres debout* le nombre de *Souches* survivantes indiqué par son verso sur le ou les rayons désignés (une tuile encore construite ne convertit rien). Le score de l'équipe est le nombre total d'**Arbres debout** sur l'ensemble des $N$ rayons.

---

## 11. Interface Cœur / Tuiles et Cahier des charges du *Chantier Tuiles*

### 11.1. Liste fermée des quatre Fenêtres de déclenchement (« Une famille, une fenêtre »)

Le Cœur V8 ne nomme aucune tuile et n'offre que **quatre fenêtres** aux futures tuiles V8 *(les anciennes fenêtres « Avant la frappe » et « Accalmie » ne subsistent qu'à titre transitoire pour l'exécution du vieux catalogue V7.4 avant sa refonte)* :

| Famille de tuile | Fenêtre autorisée | Moment exact dans la séquence V8 |
| :--- | :--- | :--- |
| **Gardien** | **Icône** | Allumage de l'icône occupée par le Gardien droit (Étape 4 ou point 7 d'une frappe en Étape 5), juste avant son inclinaison à $90^\circ$. |
| **Nid** | **Éclosion** | Éclosion du Nid actif au Temps 3a de l'Ouverture (en modifiant ou prolongeant son *Pondre 1*, sans jamais déplacer le Nid). |
| **Rêve** | **Rêve** *ou* **Loi passive** | **Rêve :** à un seul point de sa fiche au Temps 4 (point 1 Étouffements, point 2 effet unique, ou point 3 Dérive — jamais avant ses Étouffements). **Loi passive :** active tant que le Rêve occupe une colonne (max $2$ tuiles sur l'ensemble du jeu). |

### 11.2. Les six Verbes officiels du Cœur V8

| Verbe officiel | Définition formelle V8 |
| :--- | :--- |
| ***Reculer*** | Déplacer $1$ machine d'$1$ parcelle survivante vers la bordure (*Routes sautées*) ; sans effet s'il n'en existe aucune. |
| ***Étouffer*** | Retirer le marqueur d'engagement d'$1$ machine active de *La fumée du cigare* (jeton vers la *Défausse du tour*, dé rendu à `P`) : elle ne frappe ni n'avance ce tour. |
| ***Altérer*** | Poser $1$ jeton de la Réserve d'Altération sur $1$ machine en forêt qui n'en porte pas encore (ignoré si la Réserve est vide ou sans cible ; agit à son prochain Engagement en Temps 1c). |
| ***Semer au sac*** | Glisser dans le sac opaque $1$ jeton `Sabotage` disponible au *Campement*, sans allumer d'icône. |
| ***Glisser un Rêve*** | Déplacer une tuile Rêve vers une colonne libre de Rêve sur *La fumée du cigare*, en emportant les Défenseurs présents sur elle. |
| ***Pondre $k$*** | Placer jusqu'à $k$ Insectes de la réserve de l'Essaim sur une parcelle survivante désignée ; s'il en manque en réserve, `I` peut prélever chaque Insecte manquant sur une autre parcelle du plateau (sinon le surplus est ignoré). |

### 11.3. Les huit Règles directrices consolidées pour le *Chantier Tuiles*

L'ensemble des contraintes `C1` à `C16` issues des Chantiers 3 à 6 est unifié en **5 règles universelles (`U1`–`U5`)** et **3 règles de famille (`F1`–`F3`)** :

* **`U1` — Une fenêtre, une phrase, zéro clause « à défaut » :** Chaque tuile agit dans l'unique fenêtre de sa famille (§ 11.1), en une phrase courte sans branche morte (`< 10 %`), sans faux choix (`> 90 %`) et sans aucune clause *« à défaut »*.
* **`U2` — Zéro doublon avec le Cœur :** Aucune tuile ne reproduit sans condition propre un effet natif du Cœur (Recul simple d'un Sabotage, glissement simple d'$1$ colonne couvert par la Dérive, Altération générique de remplissage couverte par l'Envoûtement, maintien debout de Défenseurs en parade, barrage redondant avec le Duel, ou pose du Croc équivalente à l'Accalmie).
* **`U3` — Propriété des accessoires et ressources :** Seul le Peuple propriétaire manipule son propre accessoire ou sa ressource (*Duel*, *Croc*, *Vigie*, *Essaim*, *Altérations*) via ses propres tuiles ; les tuiles des Peuples voisins le **lisent** comme repère ou condition géométrique, à l'exception d'au plus **$2$ exceptions de propriété** sur l'ensemble des 30 tuiles.
* **`U4` — Synergie de frontière orientée :** Toute tuile `X > Y` connecte le levier propre de `X` à celui de `Y` ; tout Gardien `X > H`, `E` ou `I` privilégie une passerelle à deux icônes incluant l'icône d'Aube correspondante (`Rêve` ou `Insecte`).
* **`U5` — Zéro dette mémoire :** Aucun plafond par tour à mémoriser (notamment sur les glissements de Rêves) ; tout état créé par une tuile est physiquement lisible et porte sa propre condition de retour en réserve.
* **`F1` — Spécificités des 5 Nids (`I`) :** Fenêtre *Éclosion* uniquement, sans déplacer le Nid ; débit plafonné à **$1$ seul Insecte pondu par Nid et par tour** ; au plus **$2$ tuiles « hors forêt »** dans tout le jeu dérogeant explicitement à la Loi de la parcelle.
* **`F2` — Spécificités des 10 Rêves (`H`, `E`) :** Aucun déplacement avant les Étouffements ; au plus **$2$ Rêves à Loi passive** à lecture purement locale (pouvant préciser leur propre règle d'ancrage face à la Dérive si nécessaire) ; **$3$ à $4$ tuiles de manœuvre** autorisées à déplacer ou échanger d'autres Rêves ; valorisation directe du *Passe-Muraille* du `Chant` (survol de Rêves) et de la force du `Tambour`.
* **`F3` — Spécificités des 15 Gardiens (`M`, `R`, `O`) :** Fenêtre *Icône* uniquement ; au moins **$1$ Gardien pro-Éveil par Peuple animal** (prévenant une Percée via son accessoire ou facilitant l'Enracinement, **sans jamais porter la seule icône `Alerte`** qui ne s'allume que lorsqu'une Percée a déjà verrouillé l'Éveil pour le tour, et sans jamais redresser un marqueur de Tour incliné) ; aucune tuile réduisant l'Éveil de plus de $3$ points en jeu complet.

---

## 12. Invariants physiques du Cœur V8 (`M11.1`, `0` défaut exigé)

| Domaine | Invariant vérifié à tout instant par le moteur |
| :--- | :--- |
| **Forêt & Dernier Rempart** | $\text{Arbres debout} + \text{Souches} + \text{Pions retirés} = 11 \times N$ ; $0$ machine sur une Route ; exactement $1$ *Dernier Rempart* par rayon non rasé. |
| **Piste des tactiques** | $\le 1$ marqueur d'engagement par machine ; $0$ marqueur après l'Étape 5 ; $0$ dé écarté ; $\le 1$ Rêve par colonne ; $0$ Défenseur sur un Rêve à l'entrée en Étape 5. |
| **Défenseurs & Ralliement** | À l'entrée en Étape 5, $100\,\%$ des Défenseurs sur le plateau sont en forêt (ou sur Route via tuile transitoire V7.4). À l'Étape 2.1, toute pose sur une parcelle d'un autre rayon (hors `H` et hors rayon propre rasé) cible exclusivement le *rayon de la Vigie*. |
| **Pièges & Accessoires** | $\le 1$ Piège par parcelle ; $0$ Écaille ; $0$ Piège distinct sur `R` ; exactement $1$ Duel, $1$ Croc et $1$ Vigie (pointant $1$ rayon survivant tant qu'il en reste) si leur Peuple joue ($0$ sinon). |
| **Circuits fermés (`E`, `I`)** | $\text{Altérations sur machines} + \text{Réserve} = 3$ si `E` joue ($0$ sinon, $\le 1$/machine) ; $\text{Insectes en forêt} + \text{Réserve} = 5$ si `I` joue ($0$ sinon). |
| **Le Patron & Sac** | Jeton *Le Patron* hors sac au T1 ; $\le 1$ tuile démontée/tour ; figurine retirée devant le paravent dès le $1^\text{er}$ Arbre debout abattu sur son rayon ; **$0$ fouille du sac** ; *Défausse du tour* vide après le Ménage. |
| **Accalmie** | $\le 1$ action par Peuple aux Tours 1 à 7 ; $0$ Accalmie au Tour 8 ; $0$ Gardien droit enraciné. |

— FIN DU DOCUMENT —