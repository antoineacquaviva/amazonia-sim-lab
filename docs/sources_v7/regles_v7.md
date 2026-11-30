# AMAZONIA v7.0 — Contexte, Cadrage, Règles Canoniques & 18 Invariants

> **Usage IA & Studio (SSOT `v7.0`)** : Ce document constitue la Source Unique de Vérité fonctionnelle et formelle d'*Amazonia : Dernier Rempart* en **version `7.0` (`schema_version: "7.0.0"`)**. Il intègre l'ensemble des arbitrages consolidés : réglette de base `1/4 Sur place · 2/5 Derrière · 3/6 Devant (+ avancée)` (avec protocole de test comparatif `A/B/C`), posture `Debout / Couché` des Défenseurs, `1` Piège d'accalmie personnel par rayon, Dépôt fini de `4` Sabotages, Piste-horloge directe à `6` icônes (`90°`), verso `Repousse` visuel sans texte en frontière, Éveil **« La Forêt tient »** (marqueur de Tour resté droit aux Tours `5–7` avec `≥ A + 1` Gardiens en piste), factorisation de « désigné par la Vigie », Chant glissant sur rang vide, `18` invariants (`INV-01..18`) et `28` pictogrammes distincts.

---

## PARTIE A — Identité du Projet & Synthèse de la Bascule `v6.5 → v7.0`

### 1. Identité & Architecture Cible (`amazonia-sim-lab`)

- **Projet** : *Amazonia : Dernier Rempart* — Jeu de société coopératif asymétrique à communication muette (`3` à `6` joueurs, `8` tours maximum en `2` Actes).
- **Philosophie directrice `v7.0` (ordre strict des priorités)** :
  1. **Légèreté par l'élégance mécanique** : zéro mémoire cachée, zéro sous-jeton ad hoc glissé sous une tuile, états `100 %` lisibles physiquement sur la table, fin des sous-branches mortes et des faux dilemmes.
  2. **Équilibre combinatoire a priori (`197` assises)** : symétrie stricte par frontière, étanchéité modulaire sans matériel tiers, `100 %` des `197` tables de `3` à `6` joueurs dotées d'au moins `2` Briques-Twists, d'au moins `2` leviers de Sommeil dès qu'un Peuple onirique joue, et d'un seuil d'Éveil atteignable sur les `196` tables animales.
  3. **Richesse émergente** : pool minuscule et `100 %` connu dès la mise en place (`2 × N` tuiles autour de la table, zéro pioche de cartes, `16` poses de Défenseurs par joueur sur toute une partie), articulé autour de carrefours d'états partagés plutôt que de moteurs en pièces détachées.
- **Contrats cibles du dépôt (`contracts/`)** :
  - `contracts/rules_canon_v7_0.json` : contrat formel typé du Cœur `v7.0`.
  - `contracts/physical_and_edge_invariants_v7_0.json` : registre permanent des **`18` invariants** (`INV-01` à `INV-18`).
  - `contracts/tiles_canon_v7_0.json` & `contracts/tiles_canon_v7_0.schema.json` : catalogue bi-composant des `30` tuiles (`tuile_plateau` + `carte_joueur` + `verso_repousse`, `28` pictogrammes distincts).
  - Conservation intacte en lecture seule des archives scellées (`v6.5`, `v6.4`, `v6.3`, `v6.2`).

### 2. Tableau Comparatif de la Bascule Architecturale (`v6.5 → v7.0`)

| Domaine | Ancien socle `v6.5` | Nouveau socle canonique `v7.0` |
| :--- | :--- | :--- |
| **Réglette des Tactiques (`1–6`)** | `1/4 Devant (+ avancée)` · `2/5 Sur place` · `3/6 Derrière` | **`1/4 Sur place` · `2/5 Derrière` · `3/6 Devant (+ avancée)`** (`1` activation = `1` cible = `1` parade, `mod_seuil = 0`, bandelette d'Acte retournée au Tour 5 ; variantes `B` médiane et `C` historique testées à graines identiques en simulation). |
| **Combat, Pièges & Sabotage** | `2` rives de Furtivité (*Chaud/Calme*) par rayon, *Effet Sentinelle*, réserves globales | **`1` jeton Piège personnel par rayon** + **Dépôt commun à `2` places** (`4` Sabotages finis : `1` au sac à 4–6J, `2` au sac à 3J). En parade classique, les Défenseurs se **couchent sur place** (tout en tenant la parcelle ce tour) ; en fin d'attaques, toute parcelle **sans machine** avec **`≥ 2` Défenseurs debout** reçoit le Piège disponible du rayon. |
| **Piste des Gardiens** | Paris `0/1/2`, `2` encoches latérales, *Résonance* en 6e case, *Bouclier de lisière*, double face textuelle | **Piste-horloge à `6` icônes directes** : `Sabotage · Rêve · Insecte` *(Aube)* \| `Piégeage · Parade · Alerte` *(Bataille)*. Zéro pari, une seule face de pouvoir (`11` icônes fixes + `4` passerelles `Aube \| Bataille`). À la 1re activation de son icône, le Gardien agit puis **s'incline à `90°`** jusqu'au ménage. |
| **Cycle de vie & Repousse** | Enracinement sur Rive Sabotage + clauses textuelles `Enraciné` + fermeture du Sommeil | **Verso Repousse purement visuel sans texte** (`[1]`, `[2]` ou `[1+1]` partagé). Au ménage (Tours 1–7), enraciner une tuile construite (Gardien, Rêve ou Nid) la replace **irréversiblement sur sa frontière d'origine, face Repousse visible**, sans jamais fermer le Sommeil. |
| **Fins anticipées** | Actes 1 & 2, Sommeil en bloc contigu de tous les Rêves, Éveil cumulatif `A+1` en Face 2 et `0` pari perdu | **Acte 2 uniquement (Tours 5 à 8 inclus)**, en fin d'attaques : **Sommeil** si `≥ 2` Rêves occupent `1–2` (`1` Onirique) ou `3` Rêves `1–2–3` (`2` Oniriques) ; **Éveil « La Forêt tient »** (Tours `5–7`) si **`≥ A + 1` Gardiens sont en piste** (`2`, `3` ou `4`) **et qu'aucune frappe n'a percé ce tour** (marqueur de Tour resté droit). |
| **Purge matérielle** | Coordonnateur, Perchoir *Chaud/Calme* portant le 2e jeton caché, *cale*, *pontes*, Insectes sur Gardiens et *passagers* | **Retrait du Coordonnateur et de la cale.** L'Oiseau regarde `2` jetons du sac, en garde `1` et **remet le second dans le sac** ; sa **Vigie** sans polarité pointe un rayon ou un rang `1–6`. Les Insectes n'occupent que la **forêt** et les **rangs `1–6`** (plus le Dépôt via le twist `G13`). |
| **Panel des 30 Tuiles** | `6` Twists `2K3` (`182/197`), `3` Lois passives, `31` pictogrammes | **`6` Twists Forts (`2K3`) + `6` Twists Légers (`C6`) + `3` Alliances (`3K2`)** (`≥ 2` Twists garantis sur `197/197` assises), **`2` Lois passives max** (`R7, R8`), **`28` pictogrammes distincts**. |

---

## PARTIE B — Règles Canoniques du Cœur `v7.0`

### 1. Topologie de la Forêt (`P5_12233`), Machines, Seuils & Routes

1. **Forêt finie et réversible (`11 × N`)** :
   - Chaque joueur gouverne `1` rayon de **5 parcelles** gravées **`1-2-2-3-3`** de la bordure (`p = 1`) vers le cœur (`p = 5`), peuplées à la mise en place de **`11` pions recto-verso** (`Arbre debout` au recto / `Souche` au verso, zéro réserve supplémentaire).
   - **Départ décalé** : sur chaque rayon, le **Bulldozer** commence en **parcelle 2** et l'**Abatteuse** en **parcelle 3** (la parcelle 1 de seuil gravé `1` reste libre derrière eux).
2. **Dégâts des Machines** :
   - **Abatteuse** : retourne tous les `Arbres debout` de la parcelle ciblée sur leur face `Souche` ; ne touche jamais aux Souches.
   - **Bulldozer** : retourne `1 Arbre debout` en `Souche`, puis retire définitivement toutes les `Souches` de la parcelle ciblée.
3. **Routes Forestières** :
   - Dès qu'une parcelle n'a plus **ni Arbre debout ni Souche** (`0` Arbre et `0` Souche), elle devient une **Route Forestière** (ce n'est plus une parcelle).
   - Sa création vide immédiatement la case : un Nid retourne sur sa frontière d'origine face Recto (reconstructible), les Défenseurs reviennent en main, le Piège personnel regagne la réserve du rayon, et Croc / Insectes / Duel retournent dans leurs réserves respectives. Toute machine présente sur la case devenue Route se replie sur la 1re parcelle vers la bordure (sinon vers le cœur, ou est retirée si le rayon est `100 %` Routes).
   - Le long d'un rayon, les Routes Forestières sont **sautées radialement** (frappes *Devant* ou *Derrière*, avancée, recul, pas adjacents — y compris lorsqu'une machine vient tout juste de transformer sa cible *Devant* en Route) et sont **infranchissables latéralement** hors pouvoir explicite de tuile.
4. **Seuil de Parade & Jetons Puissance** :
   - Les jetons Puissance sont recto-verso : **`Rouge (+1)`** au recto, **`Bleu Surchauffe (−1)`** au verso.
   - Formule unique sans modificateur de rang :
     $$\text{Seuil} = \max\big(1,\ \text{chiffre gravé} + \text{Rouges}_{\text{Assaut/Ratissage}} - \text{Bleus}_{\text{tous modes}}\big)$$
   - **Mode Charge** : les jetons Rouges sont ignorés au calcul du Seuil ; la machine gagne **`+1` jeton Rouge** si et seulement si son unique frappe sur une parcelle réelle n'est ni parée ni piégée (`0` sur frappe dans le vide ou saut bloqué sur Route).
   - **Mode Assaut** : les jetons Rouges et Bleus comptent tous au Seuil ; `0` jeton Rouge gagné.
5. **Ratissage (dernière parcelle survivante)** :
   - Au ménage, toute machine mobile terminant sur la **dernière parcelle survivante** de son rayon (la parcelle non devenue Route Forestière la plus proche du cœur, c'est-à-dire d'indice `p` le plus élevé) glisse son jeton Machine sous elle (hors du sac), conserve tous ses jetons Puissance antérieurs et reçoit **`+1` jeton Rouge physique** (convertible en Bleu).
   - Une machine en Ratissage agit après les rangs `1–6` en **Mode Assaut permanent sur place**, est immobile (sauf Twist Fort `G2 L'Anaconda`), rend sa parcelle « ciblée » tant qu'elle n'a pas frappé ce tour, et est tournée à `90°` sur place jusqu'au ménage si elle est Étouffée.

### 2. Supports Communs : Réglette `1–6`, Piste des Tours, Dépôt & Piste-horloge

1. **Réglette des Tactiques (`1–6`) & Bandelette d'Acte** :
   - **`1` et `4` — Sur place** : frappe la parcelle occupée par la machine (immobile).
   - **`2` et `5` — Derrière** : frappe la 1re parcelle derrière la machine vers la bordure en sautant les Routes (immobile).
   - **`3` et `6` — Devant (+ avancée)** : frappe la 1re parcelle devant la machine vers le cœur en sautant les Routes, puis avance d'`1` parcelle vers le cœur en sautant les Routes.
   - **Frappe dans le vide** : s'il n'existe aucune parcelle de forêt dans la direction visée, l'activation tombe dans le vide (`0` dégât, `0` Rouge gagné, `0` avancée, `0` icône `Alerte` allumée et marqueur de Tour laissé droit).
   - **Bandelette d'Acte réversible** : **Face A (Acte 1, Tours 1–4)** = rangs `1–3` en *Charge*, rangs `4–6` en *Assaut*. Retournée seule au début du **Tour 5** sur **Face B (Acte 2, Tours 5–8)** = rangs `1–3` en *Assaut*, rangs `4–6` en *Charge* (sans déplacer ni Rêves ni Insectes).
2. **Piste des Tours (`1–8`) & Marqueur de Percée en Acte 2** :
   - Les cases **`5`, `6` et `7`** de la Piste des Tours portent le rappel visuel d'Éveil : durant ces tours, **la première fois qu'une frappe sur une parcelle réelle n'est ni parée ni piégée**, **inclinez le marqueur de Tour à `90°`**. Il est redressé naturellement lorsqu'on l'avance au ménage.
3. **Sac Opaque & Dépôt de Sabotage** :
   - Dotation stricte de **`4` jetons Sabotage ordinaires** : à la mise en place, glissez **`1` Sabotage dans le sac** (et posez les **`3`** autres sur le Dépôt) à `4–6` joueurs, ou **`2` Sabotages dans le sac** (et les **`2`** autres sur le Dépôt) à `3` joueurs, avec les `2N` jetons Machine épais.
   - Le **Dépôt de Sabotage** dispose de **`2` places**. Tant qu'il porte au moins `1` jeton Sabotage, les joueurs peuvent y placer des Défenseurs.
4. **Piste-horloge des Gardiens (`6` icônes directes)** :
   - De gauche à droite : **`Sabotage` · `Rêve` · `Insecte`** *(Aube)* | **`Piégeage` · `Parade` · `Alerte`** *(Bataille)*. Une seule tuile Gardien maximum par icône.
   - **Déclenchement direct sans pari** : on résout toujours intégralement l'action, la frappe ou la tuile en cours avant d'allumer son unique icône éventuelle :
     - `Sabotage` : révélation d'un jeton Sabotage ordinaire ou d'une Écaille à l'ouverture ;
     - `Rêve` : résolution d'un Rêve défendu à l'ouverture (même à `0` machine étouffée) ;
     - `Insecte` : déviation `±1` à l'ouverture, Production d'un Nid défendu, ou Parade classique consommant `≥ 1` Insecte ;
     - `Piégeage` : frappe parée par le Croc ou par un Piège personnel ;
     - `Parade` : Parade classique réussie avec `0` Insecte défaussé ;
     - `Alerte` : frappe sur une parcelle réelle qui n'est ni parée ni piégée (en Acte 2 aux Tours `5–7`, incline simultanément le marqueur de Tour s'il était droit).
   - Si un Gardien **droit** occupe l'icône allumée, son gouverneur applique son pouvoir puis **incline ce Gardien à `90°`** jusqu'au ménage (`1` activation max par tour, sauf s'il est *Redressé*).

### 3. Les 8 Verbes du Cœur (Raccourcis Éditoriaux Non Limitatifs)

Ces 8 verbes condensent l'écriture des règles courantes sans brider les transgressions propres aux tuiles :
1. **Refroidir** : retourner `1` jeton Rouge existant d'une machine (mobile ou Ratissage) sur sa face Bleu Surchauffe (`−1` en tous modes ; zéro Bleu posé à sec hors Twist `G10`).
2. **Altérer** : poser `1` jeton d'Altération (réserve `E`) sur une machine mobile qui n'en porte pas encore (max `1` par mobile ; jamais en Ratissage).
3. **Reculer** : déplacer une machine mobile d'`1` parcelle vers la bordure en sautant les Routes (sans sortir du plateau ; sans effet en Ratissage hors Twist `G2`).
4. **Étouffer** : neutraliser toute l'activation restante d'une machine à ce tour — incliner son jeton Machine mobile à `90°` devant son rayon et retirer immédiatement son dé de la Réglette, ou tourner une machine en Ratissage à `90°` sur place jusqu'au ménage.
5. **Semer au sac** : glisser `1` jeton disponible (`Écaille` de la réserve `R` ou `Sabotage` du Dépôt) dans le sac opaque sans allumer d'icône.
6. **Glisser un Rêve** : déplacer une tuile Rêve vers un rang libre de Rêve de la Réglette `1–6` en emportant ses Défenseurs dans leur posture actuelle (sans déplacer les Insectes).
7. **Relever** : remettre **debout** un Défenseur **couché** (combattant en forêt, rêveur sur Rêve résolu, ou bâtisseur/saboteur couché *en attente*).
8. **Redresser** : remettre **droit** un Gardien **incliné à `90°`** sur la Piste-horloge (lui offrant une seconde activation potentielle ce tour si son icône se rallume).

---

## PARTIE C — Séquence Canonique d'un Tour (`6` Étapes)

### Étape 1 — Bandelette d'Acte, Pioche au Sac & 2 Dés Secrets (paravents fermés)
- Au début du **Tour 5**, retournez uniquement la bandelette d'Acte sur sa Face B.
- Chaque joueur pioche secrètement `1` jeton dans le sac opaque, **l'Oiseau (`O`) se servant toujours en dernier** : `O` regarde jusqu'à `2` jetons du sac, en garde `1` et **remet le second dans le sac**. *(En cas d'extrême pénurie `< N` jetons dans le sac, servez par ordre croissant du nombre de machines en Ratissage sur le rayon, puis du nombre d'Arbres debout sur le rayon, puis dans l'ordre `M, R, H, E, I`, toujours `O` en dernier.)* Les jetons restés au sac ne sont jamais consultés.
- Sous paravent fermé, **tous les joueurs lancent leurs `2` dés standards `1–6`** (même sur Sabotage ou Écaille, jet ignoré pour éviter toute fuite sonore). Sur un jeton Machine, `O` choisit librement lequel de ses `2` dés il retient ; tous les autres Peuples retiennent le **plus petit (`min`)**. Le second dé demeure intact sous le paravent comme **dé écarté**.

### Étape 2 — Pose Muette des 2 Défenseurs (`Réflexion → Définitif`)
- Chaque joueur dispose de `2` pions Défenseurs recto-verso (`Réflexion` / `Définitif` ; chez `H`, `1 Tambour` et `1 Chant`). Silence tactique complet sous paravents fermés.
- **1er temps en temps réel libre** (posé directement face `Définitif` au rythme de chacun, sans ordre de tour) :
  - sur une parcelle de son propre rayon (ou d'un rayon allié si son rayon est `100 %` Routes ; le *Tambour* de `H` a accès à tout rayon dès le 1er temps) ;
  - sur une tuile non construite de ses `2` frontières (interdit si son emplacement d'accueil sur le plateau est indisponible) ;
  - sur un **Rêve** présent sur la Réglette ;
  - sur une place libre du **Dépôt de Sabotage** (s'il porte `≥ 1` Sabotage).
- **2e temps global** (posé face `Réflexion`, ajustable librement tant qu'il n'est pas retourné sur `Définitif`) : ouvert à toute parcelle, toute tuile constructible autour de la table, tout Rêve en piste ou place libre du Dépôt. Durant toute l'Étape 2, `M` peut poser/déplacer le `Duel` avec un Défenseur `M` en forêt et `O` peut orienter ou réorienter librement la `Vigie` sur un rayon ou un rang `1–6` ; retourner son 2e pion sur `Définitif` fige simultanément le `Duel` (`M`) ou la `Vigie` (`O`). Dès que `N − 1` joueurs ont validé sur `Définitif`, le dernier joueur effectue au plus `1` ultime ajustement avant de valider.

### Étape 3 — Constructions, Dépôt & Fil d'Ouverture Imprimé (`1 → 4`)
1. **Avant l'ouverture des paravents** :
   - **Constructions obligatoires** : toute tuile réunissant `2` Défenseurs est posée active (en suivant l'ordre fixe `M, R, H, E, I, O` si plusieurs Peuples complètent des tuiles au même tour ; si un même Peuple complète ses `2` tuiles d'origine à la fois, il choisit leur ordre) — **Gardien** droit sur son icône libre (sur une passerelle à `2` icônes, son gouverneur choisit l'icône libre d'accueil), **Rêve** sur le rang libre de Rêve le plus à droite (`6, 5…`), **Nid** sur une parcelle sans machine ni autre Nid de l'un des `2` rayons de sa frontière. Ses `2` bâtisseurs sont couchés **en attente** devant leurs propriétaires — **sauf à `3` joueurs**, où le gouverneur de la tuile place immédiatement **`1` des `2` bâtisseurs debout** sur une parcelle de l'un des `2` rayons de cette frontière.
   - **Dépôt de Sabotage** : si ses `2` places sont occupées, **Semez `1` Sabotage du Dépôt au sac** (sans allumer `Sabotage`), défaussez tout Insecte présent au Dépôt (`G13`) et couchez les saboteurs **en attente** — **sauf à `3` joueurs** lorsque `2` Défenseurs occupent le Dépôt, où le joueur ayant posé le 2nd Défenseur le place immédiatement **debout** sur une parcelle de son propre rayon. *(Un Défenseur isolé à `1/2` sur une tuile ou au Dépôt reste sans effet jusqu'au ménage ; un Insecte seul à `1/2` au Dépôt y demeure d'un tour sur l'autre.)*
2. **Ouverture des paravents & Fil d'ouverture (`1 → 4`)** :
   - Tous les paravents s'ouvrent : révélez jetons piochés et **dés écartés**, placez les dés retenus des machines mobiles sur les rangs `1–6`, puis résolvez dans l'ordre strict :
     1. **Altérations** : retirez l'Altération de chaque machine mobile révélée qui en porte une ; elle **Recule** d'`1` parcelle et est **Étouffée** (jeton à `90°`, dé retiré).
     2. **Sabotages & Écailles (un par un, dans l'ordre `M, R, H, E, I, O`)** : chacun allume **`Sabotage`**. Un *Sabotage ordinaire* vise `1` machine du rayon du tireur ou d'un rayon voisin : si elle porte `≥ 1` Rouge (mobile ou Ratissage), **Refroidissez-la** ; sinon, si elle est mobile, faites-la **Reculer** d'`1` parcelle. Une *Écaille* permet à `R` de poser (ou déplacer) le **Croc** sur toute parcelle du plateau.
     3. **Déviations d'Insectes `±1` (une par une, au plus `1` déviation par machine mobile et par tour)** : `I` peut défausser `1` Insecte situé sur le rang d'une machine mobile active pour décaler son dé de `−1` ou `+1` rang (borné à `1..6`), allumant **`Insecte`** à chaque déviation.
     4. **Rêves défendus (toujours celui portant `≥ 1` Défenseur debout le plus à gauche)** : tant qu'il existe au moins un Rêve portant un Défenseur debout (y compris si un relais du *Tambour* vient d'y poser un Défenseur debout), prenez le plus à gauche : son gouverneur choisit de `0` jusqu'à `1` machine mobile active de ce rang par Défenseur debout du Rêve pour l'**Étouffer** (`90°` + dé retiré), résout intégralement le pouvoir du Rêve, applique le glissement du **Chant** s'il y figurait et qu'aucune machine mobile active ne reste sur ce rang, couche ses Défenseurs à plat sur le Rêve (sauf bond debout de `R3`), puis allume **`Rêve`**.

### Étape 4 — Production des Nids de l'Essaim *(uniquement si `I` joue)*
- Dans l'ordre choisi par `I`, chaque Nid portant `≥ 1` Défenseur (les Défenseurs sur le Nid gardent leur posture !) produit **`+1` Insecte** (`0–1` présent sur sa parcelle) ou **`+2` Insectes** (`≥ 2` présents).
- Chaque Insecte ainsi créé est immédiatement posé au choix sur ce Nid, sur une parcelle adjacente de son rayon (en sautant les Routes), ou — si ce Nid occupe la **dernière parcelle survivante** de son rayon (ou via `M5`) — sur un rang `1–6` de la Réglette ; résolvez ensuite le pouvoir propre du Nid, puis allumez **`Insecte`**.

### Étape 5 — Attaques (`1 → 6` puis Ratissages), Pièges d'Accalmie & Test de Fin
1. **Ordre de passage** : dés restants sur les rangs `1` à `6` (dans l'ordre `M, R, H, E, I, O` entre rayons et Abatteuse avant Bulldozer sur un même rayon ; chaque dé est retiré sitôt son attaque achevée), puis machines en **Ratissage** non Étouffées (dans le même ordre `M, R, H, E, I, O`, Abatteuse avant Bulldozer).
2. **Résolution d'une activation** :
   - Si la frappe ou l'avancée prévue tente de sauter une Route gardée par un Défenseur debout (`G7 Le Tapir`), l'activation entière est annulée avant toute frappe (`0` dégât, `0` Rouge, `0` avancée, `0` icône, marqueur de Tour laissé droit) et ce Défenseur se couche sur la Route.
   - Sur une parcelle réelle ciblée, suivez la **chaîne des parades** :
     1. **Croc (`R`)** : pare seul `1` frappe, allume **`Piégeage`**, retourne dans la réserve `R` (Défenseurs et Insectes laissés intacts) ;
     2. **Piège personnel du rayon** : pare seul `1` frappe, allume **`Piégeage`**, retourne dans la réserve personnelle de son rayon (Défenseurs et Insectes laissés intacts) ;
     3. **Parade classique** : si $\text{Défenseurs (debout ou déjà couchés)} + \text{Insectes} \ge \text{Seuil}$, défaussez $\max(0, \text{Seuil} - \text{Défenseurs})$ Insectes, **couchez à plat sur place tous les Défenseurs de la parcelle** (sauf `G1 Le Jaguar` ; couchés, ils tiennent toujours la parcelle contre une 2e frappe éventuelle ce tour !), et allumez **`Parade`** (`0` Insecte défaussé) ou **`Insecte`** (`≥ 1` Insecte défaussé).
   - **Duel unifié (`M`)** : toute frappe parée ou piégée par n'importe quel moyen sur la parcelle du `Duel` le retourne aussitôt sur **Territoire tenu**, qui interdit à toute machine mobile d'avancer sur sa parcelle ou d'en sortir pour avancer vers le cœur (sans jamais empêcher un *Recul* vers la bordure). Seule une frappe ni parée ni piégée (ou la création d'une Route) renvoie le Duel en réserve.
   - **Frappe ni parée ni piégée** : appliquez les dégâts (Abatteuse ou Bulldozer), ajoutez `+1` Rouge si Mode Charge, **inclinez le marqueur de Tour à `90°`** si la partie est aux Tours `5–7` et qu'il était encore droit, puis allumez **`Alerte`**.
   - **Avancée (`3` et `6`)** : après une frappe réelle, la machine avance d'`1` parcelle vers le cœur en sautant les Routes, sauf blocage par *Territoire tenu* ou Défenseur sur Route (`G7`).
3. **Pièges d'accalmie (fin d'attaques)** :
   - Sur chaque rayon dont l'unique jeton Piège personnel est disponible en réserve, s'il existe au moins une parcelle **sans aucune machine** portant **au moins `2` Défenseurs encore debout** (en comptant les Insectes sur `M2`), le propriétaire du rayon pose son Piège sur l'une de ces parcelles (max `1` Piège personnel par parcelle ; cohabite avec le Croc).
4. **Test de fin de partie (Acte 2 uniquement : Tours 5 à 8 inclus)** :
   - Au **Tour 8**, la partie prend toujours fin ici.
   - Aux **Tours 5, 6 et 7**, la partie s'achève par victoire anticipée dès que l'une des conditions suivantes est remplie (priorité au Sommeil en cas d'égalité simultanée) :
     - **Sommeil du Contremaître** *(si `H` ou `E` joue)* : au moins **`2` Rêves** occupent les rangs **`1–2`** (`1` seul Peuple onirique à table), ou **`3` Rêves** occupent les rangs **`1–2–3`** (`2` Peuples oniriques à table) ;
     - **Éveil de la Forêt — « La Forêt tient »** *(si `A ≥ 1` Peuple animal `M, R, O` joue)* : au moins **`A + 1` Gardiens sont présents sur la Piste-horloge** (`2` à `A=1`, `3` à `A=2`, `4` à `A=3`, droits ou inclinés) **ET aucune frappe n'a percé ce tour** (le **marqueur de Tour est resté droit**).
   - **Décompte final** : appliquez chaque tuile retournée sur sa face **Repousse** en frontière (`1`, `2` ou `1 + 1` Souches survivantes retournées en Arbres debout sur le ou les rayons indiqués visuellement par le verso), puis comptez le total d'**Arbres debout** survivants sur `11 × N`.

### Étape 6 — Ménage & Repousse en Frontière *(Tours 1 à 7 si la partie continue)*
- Reprenez en main tous les Défenseurs ; redressez droits les Gardiens en piste et remettez droites les machines en Ratissage Étouffées à `90°` (les Insectes sur parcelles, rangs `1–6` ou Dépôt `1/2`, ainsi que la `Vigie` sur son rayon ou son rang, restent en place).
- **Repousse volontaire** : chaque joueur peut choisir **au plus `1` tuile construite** gouvernée par son Peuple (Gardien, Rêve ou Nid), la retirer du plateau (en laissant sur place les éventuels Insectes d'un Nid) et la reposer **irréversiblement sur sa frontière d'origine, retournée sur sa face Repousse**. *(Attention : retirer un Gardien ou un Rêve réduit le nombre de tuiles en piste disponibles pour l'Éveil ou le Sommeil.)*
- **Passage en Ratissage** : toute machine mobile située sur la **dernière parcelle survivante** de son rayon glisse son jeton Machine sous elle (hors sac) et gagne `+1` jeton Rouge physique.
- Remettez tous les jetons révélés ce tour dans le sac opaque et avancez le marqueur de Tour sur la case suivante **en le redressant droit**.

---

## PARTIE D — Architecture Modulaire, Accessoires `3 + 3` & `18` Invariants

### 1. Les 3 Modules Conditionnels & les Accessoires `3 + 3`

- **Modules lus uniquement si au moins un Peuple de la famille joue** :
  1. **Module Gardiens & Éveil (`M, R, O` — `196/197` tables)** : Piste-horloge, inclinaison à `90°` et Éveil « La Forêt tient » aux Tours `5–7` (`≥ A + 1` Gardiens en piste et marqueur de Tour resté droit). Inactif sur `{H, E, I}` (`A = 0`).
  2. **Module Rêves & Sommeil (`H, E`)** : pose à droite sur la Réglette, résolution du Rêve portant un Défenseur debout le plus à gauche, et Sommeil en Acte 2 (`1–2` ou `1–2–3`).
  3. **Module Essaim (`I` — `160/197` tables)** : jetons Insectes et `5` Nids exclusifs aux `10` tuiles touchant `I` (laissés dans la boîte sans `I`, icône `Insecte` inactive) ; Amorçage natif (`1` Insecte pris en réserve si une tuile déplace/consomme un Insecte alors qu'il y en a `0` en jeu) et Déménagement unifié d'un Nid (emporte Défenseurs et Insectes de sa parcelle).
- **Accessoires `3 + 3` épurés** :
  - **Actifs dès le Tour 1** :
    - **`H` (Humains)** : `2` pions Chamanes recto-verso auto-vérifiants — **`Tambour`** (posable sur tout rayon allié dès le 1er temps) et **`Chant`** (à la fin de la résolution d'un Rêve portant le Chant, s'il ne reste **aucune machine mobile active sur son rang**, Glissez ce Rêve d'`1` rang libre vers la gauche — même s'il n'y avait aucune machine au départ).
    - **`M` (Mammifères)** : `1` jeton **`Duel`** recto-verso (`Défi ↔ Territoire tenu`), posé/déplacé face `Défi` avec un Défenseur `M` en forêt et figé avec le 2e pion.
    - **`O` (Oiseaux)** : `1` **`Vigie`** mobile sans polarité pointant un rayon ou un rang `1–6` (ajustable durant toute l'Étape 2, figée avec le 2e pion et conservée en place au ménage), pioche en dernier (`2` jetons vus, `1` gardé, `1` remis au sac) et choix libre entre ses `2` dés sur un jeton Machine. **Définition unique de « désigné par la Vigie »** : *si la Vigie pointe un rayon, ce rayon, ses parcelles et ses machines ; si elle pointe un rang `1–6`, ce rang, toute machine active sur ce rang, son rayon et la parcelle qu'elle vise*.
  - **Progressifs via les tuiles** :
    - **`E` (Entités)** : jetons d'**`Altération`** (max `1` par machine mobile ; retiré au temps 1 de sa prochaine ouverture → Reculer `1` + Étouffer ; rendu en réserve si entrée en Ratissage ou rayon `100 %` Routes).
    - **`R` (Reptiles)** : **`4` jetons `Écaille`** (même gabarit que les jetons du sac) et **`1` jeton `Croc`** (pare en 1er, allume `Piégeage`, revient en réserve `R`).
    - **`I` (Insectes)** : jetons **`Insectes`** déployés uniquement en forêt et sur les rangs `1–6` (plus le Dépôt via `G13`).

### 2. Registre Permanent des `18` Invariants `v7.0` (`INV-01` à `INV-18`)

| ID | Catégorie | Titre & Énoncé Canonique Vérifiable (`data-inv="INV-XX"`) |
| :--- | :---: | :--- |
| **`INV-01`** | `MATERIEL` | **Forêt finie `11 × N` recto-verso (`P5_12233`)** : `5` parcelles `1-2-2-3-3`, Bulldozer `p=2` / Abatteuse `p=3`, `Arbre debout / Souche` sans réserve illimitée ; une parcelle à `0` Arbre et `0` Souche devient Route Forestière ; la Repousse finale retourne uniquement des Souches survivantes. |
| **`INV-02`** | `MATERIEL` | **Jetons Puissance recto-verso** : `Rouge (+1) / Bleu Surchauffe (−1)` ; *Refroidir* retourne `1` Rouge existant en Bleu (zéro Bleu posé à sec hors Twist `G10`). |
| **`INV-03`** | `GOUVERNANCE` | **Défenseurs `Réflexion / Définitif` & clôture à `N − 1`** : 1er pion posé en temps réel libre face `Définitif` ; 2e pion posé face `Réflexion` puis validé sur `Définitif` (figeant `Duel` et `Vigie`) ; `1` ultime ajustement pour le dernier joueur ; binôme `Tambour / Chant` auto-vérifiant chez `H` (le `Chant` glissant d'`1` rang à gauche dès que son rang finit sans mobile active). |
| **`INV-04`** | `MATERIEL` | **Sac opaque, Dépôt fini (`4` Sabotages) & Oiseau en dernier** : `4` Sabotages ordinaires au total (`1` au sac / `3` au Dépôt à 4–6J ; `2` / `2` à 3J). `O` pioche toujours en dernier, regarde `2` jetons, en garde `1` et **remet le second au sac** ; pénurie départagée par moins de Ratissages, puis moins d'Arbres debout, puis ordre `M, R, H, E, I`. |
| **`INV-05`** | `MATERIEL` | **Lancer universel de `2` dés & dé écarté préservé** : tous lancent `2` dés `1–6` sous paravent (`min` retenu sauf libre choix pour `O`) ; le **dé écarté** reste visible devant son porteur jusqu'au ménage (`G12`). |
| **`INV-06`** | `MATERIEL` | **Réglette permutée & frappe dans le vide** : `1/4 Sur place · 2/5 Derrière · 3/6 Devant (+ avancée)`, bandelette retournée au Tour 5, dé retiré sitôt Étouffé ou résolu ; une frappe dans le vide ne cause ni dégât, ni Rouge, ni avancée, ni `Alerte`, ni inclinaison du marqueur de Tour. |
| **`INV-07`** | `CAS_LIMITE` | **Formule unifiée du Seuil** : `max(1, gravé + Rouges [Assaut/Ratissage] − Bleus [tous modes])`, zéro modificateur de rang ; `+1` Rouge en Charge uniquement sur frappe réelle ni parée ni piégée. |
| **`INV-08`** | `CAS_LIMITE` | **Ratissage physique sur dernière parcelle survivante** : jeton Machine glissé dessous hors sac + `+1` Rouge physique au ménage sur la dernière parcelle survivante du rayon (parcelle la plus proche du cœur), Assaut permanent sur place, immobile (hors Twist `G2`), parcelle ciblée avant frappe, Étouffement à `90°`. |
| **`INV-09`** | `MATERIEL` | **Posture de combat & Piège d'accalmie personnel** : `1` Piège personnel par rayon (autonome `SINGLE_STRIKE`, Croc prioritaire). Une Parade classique **couche sur place** les Défenseurs de la parcelle (qui continuent de tenir la parcelle contre une 2e frappe ce tour) ; en fin d'attaques, parcelle **sans machine** avec **`≥ 2` Défenseurs debout** → pose du Piège disponible du rayon. |
| **`INV-10`** | `MATERIEL` | **Piste-horloge directe sans pari (`90°`)** : `[Sabotage, Rêve, Insecte | Piégeage, Parade, Alerte]`, `1` Gardien max par icône, `1` activation max/tour inclinant le Gardien droit à `90°` jusqu'au ménage (sauf *Redresser* `G4`). `Rêve` s'allume à chaque Rêve défendu résolu ; `Insecte` s'allume aussi à chaque Production d'un Nid défendu. |
| **`INV-11`** | `GOUVERNANCE` | **Fins anticipées harmonisées en Acte 2 (Tours 5–8)** : en fin d'attaques aux Tours `5–7`, **Sommeil** (`≥ 2` Rêves en `1–2` à `1` Onirique ; `3` Rêves en `1–2–3` à `2` Oniriques) ou **Éveil « La Forêt tient »** (`≥ A + 1` Gardiens présents sur la Piste-horloge **et marqueur de Tour resté droit**, c'est-à-dire `0` frappe ni parée ni piégée sur parcelle réelle ce tour). |
| **`INV-12`** | `MATERIEL` | **Cycle irréversible de Repousse en frontière** : au ménage (Tours 1–7), max `1` tuile construite/joueur retournée sur sa frontière d'origine, verso purement visuel sans texte (`[1]`, `[2]` ou `[1+1]`), n'interdisant jamais le Sommeil par principe mais retirant la tuile de sa piste. |
| **`INV-13`** | `CAS_LIMITE` | **Fil d'ouverture imprimé (`1 → 4`) sans dette mémoire** : `Altérations → Sabotages & Écailles → Déviations ±1 (≤ 1 par mobile/tour) → Rêve portant ≥ 1 Défenseur debout le plus à gauche` ; Étouffements de `0` à `k`, Défenseurs couchés sur Rêve résolu (sauf bond debout de `R3`) et solidaires de ses glissements. |
| **`INV-14`** | `CAS_LIMITE` | **Zéro écrasement hors Route & vidage sur Route** : déplacer une machine laisse Nids, Insectes, Pièges et Duel intacts ; seule la création d'une Route vide la case (Nid renvoyé côté Recto en frontière) ; saut radial standard des Routes (sauf blocage pré-frappe `G7`). |
| **`INV-15`** | `GOUVERNANCE` | **Légalité des poses, attente & bonus `3` joueurs** : interdit de compléter une tuile inplaçable ou un Dépôt vide ; bâtisseurs et saboteurs couchés *en attente*, sauf à `3` joueurs où `1` des `2` Défenseurs est immédiatement déployé **debout** en forêt. |
| **`INV-16`** | `CAS_LIMITE` | **Accessoires `3 + 3` épurés & Vigie factorisée** : `Duel` *Territoire tenu* bloquant uniquement les avancées vers le cœur, `Vigie` sans polarité persistante entre les tours avec définition unique de « désigné par la Vigie », `Altération` (`≤ 1`/mobile), `4 Écailles + Croc` (zéro cale). |
| **`INV-17`** | `MATERIEL` | **Module Essaim clos sur `I`** : Insectes strictement absents hors `I`, déployés uniquement en forêt (vers les rangs `1–6` depuis la dernière parcelle survivante ou `M5`, et au Dépôt via `G13`), zéro Insecte sur Piste-horloge, zéro passager, Amorçage natif et Déménagement unifié des Nids (Défenseurs + Insectes). |
| **`INV-18`** | `GOUVERNANCE` | **Gouvernance unitaire & ordre fixe sans vote** : chaque tuile est décidée par son Peuple d'origine, le Piège d'accalmie par le propriétaire du rayon, le bonus du Dépôt à `3` joueurs par le 2nd poseur, et tout passage simultané entre rayons suit l'ordre fixe `M, R, H, E, I, O` (Abatteuse avant Bulldozer sur un même rayon). |

### 3. Contrats Mathématiques (`audit_197.py`) & Protocole de Campagne `v7.0`

1. **`M1..M4` (Symétrie & Étanchéité)** : `15` Gardiens (`5 M, 5 R, 5 O`), `10` Rêves (`5 H, 5 E`), `5` Nids (`5 I`) ; bijection `X > Y` / `Y > X` sur les `15` frontières ; `0` référence au matériel d'un 3e Peuple absent ; autonomie intégrale à `0` Gardien sur `{H, E, I}`.
2. **`T01` (Couverture Twists `197/197`)** : `6` Twists Forts (`2K3` : `G2, G7, R4, G12, R10, M3`) + `6` Twists Légers (`C6` : `R5, G4, G13, M2, G10, R2`) sur `12` frontières distinctes (`1` Fort + `1` Léger par Peuple) → **`≥ 2` Twists garantis sur `100 %` des `197` assises**.
3. **`L01 & S01` (Plafond Lois & Sommeil `100 %`)** : `2` Lois passives au total (`R7, R8`, toutes deux gouvernées par `E`) → **`≤ 2` Lois simultanées sur `197/197` assises** ; **`≥ 2` Leviers de Rêve accessibles sur `100 %` des assises incluant `H` ou `E`** (grâce à `R3, R4, R5, R1` côté `H` + `Chant` assoupli, et aux `5/5` frontières de `E`).
4. **`I01..I05` (Piste-horloge & Éveil)** : `Insecte` réservé aux lisières de `I`, `Rêve` réservé aux lisières de `H/E`, zéro doublon d'icône sur une frontière animale, et **`≥ A + 1` Gardiens constructibles en piste sur `196/196` assises animales**.
5. **`R01` (Symétrie de Repousse)** : chaque Peuple gouverne exactement `[1, 1, 1+1, 1+1, 2]` (`8` arbres générés) et reçoit `2` demi-partages `+1` de ses voisins (`8` arbres potentiels sur son propre rayon).
6. **Protocole de validation `amazonia-sim-lab` (graines appariées)** : comparer les **`3` profils de Réglette** (`A` nominal `1/4 Sur place · 2/5 Derrière · 3/6 Devant` vs `B` médian `1/4 Sur place · 2/5 Devant · 3/6 Derrière` vs `C` historique `1/4 Devant · 2/5 Sur place · 3/6 Derrière`) face aux seuils de non-régression : dispersion inter-assises `≤ 28 pts`, écart `3J ↔ 6J ≤ 8,7 pts`, `20 %` pires parties `≥ 48 %` de survie, avantage planificateur `≤ 2,5 pts`, manipulations totales `< 537` et suivi du taux de victoire au Tour 5 ainsi que de la famille `Humains sans Entités`.