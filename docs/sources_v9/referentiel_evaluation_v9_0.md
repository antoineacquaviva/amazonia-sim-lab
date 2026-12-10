# Référentiel d'Évaluation, Heuristiques Bots & Protocole d'Audit — Amazonia V9

> **Objet du document :** Ce référentiel accompagne la norme scellée **`amazonia_v9_regles_du_coeur.md`**. Il fixe :
> 1. les **cibles quantitatives d'ergonomie, d'équilibre et de dramaturgie** adaptées au nouveau socle en **7 tours** (horloge des $6$ tuiles Colonne évolutives, $0$ tirage bonus, *Le Patron* persistant à double sanction, Sabotage par infiltration de Défenseurs au sac, Pièges répulsifs exclusifs à `R`, Piste des Gardiens à $3 \times 2$ emplacements) ;
> 2. la **spécification exacte de mise à jour des bots (`B1`, `B2`, `B_Course`, `B_Prepa`, `B3`)** indispensable pour que le tir mesure la valeur réelle des règles V9 et non l'inadaptation d'anciennes heuristiques V8.1 ;
> 3. le **plan d'expérience apparié (`CRN`)** et la **grille de recalibrage immédiat** avant l'ouverture du *Chantier Tuiles*.

---

## 1. Philosophie d'Équilibrage V9 : Allègement Radical (`≤ 450` gestes) & Socle Ravageur (`45–55 %`)

Le passage de la `V8.1` (`690` gestes/partie, survie à blanc `25,2 %`, écart `3J–6J` de `14,6 pts`, stratégie Sabotage dominante à `+10,8 pts`) à la `V9` poursuit un quadruple objectif mesurable :

1. **Franchir franchement le cap de légèreté physique :** Passer sous **`450` gestes physiques par partie** (contre `690` en V8.1, soit **`-35 %`**) et sous **`64` gestes par tour**, tout en ramenant le ratio manipulations/décision vers une zone fluide et zéro interruption pendant le passage unique des colonnes `1 → 6`.
2. **Atteindre la fenêtre cible de `45 %` à `55 %` d'arbres sauvés à blanc (`B2`) :** En retirant les machines bonus aveugles de la V8.1 (qui écrasaient la survie à `25 %`) tout en compensant par la grille « Haute Pression » des $6$ colonnes évolutives et la double sanction persistante du *Patron*, le Cœur nu doit se stabiliser autour de **`50 %`**, laissant l'espace vital de **`+20 à +25 points`** aux $30$ futures tuiles (cible jeu complet : `70 %–76 %`).
3. **Éradiquer les deux déséquilibres structurels de la V8.1 :**
   * diviser par plus de deux **l'écart entre $3$ et $6$ joueurs** (cible **`≤ 5,5 points`**, grâce à une pression $100\,\%$ proportionnelle à $N$) ;
   * supprimer toute **boussole stratégique dégénérée** (le Sabotage par Défenseur dans le sac s'autorégulant par la perte temporaire de main-d'œuvre).
4. **Garantir la vitalité des $3$ nouveaux déclencheurs de Gardiens (*Parade*, *Furtivité*, *Entraide*) :** Vérifier qu'aucun des $3$ déclencheurs ne tombe en sommeil quelle que soit la composition de table (`A ≥ 1`), afin que chaque future tuile Gardien puisse porter **un seul déclencheur franc** sans passerelle.

| Dimension du jeu | Cible **Cœur V9 à Blanc** *(30 tuiles neutres)* | Cible future **Jeu V9 Complet** *(avec textes Recto)* |
| :--- | :--- | :--- |
| **Gestes physiques par partie (`M11.2`)** | **`≤ 450` gestes/partie** *(plafond strict : `≤ 480`)* | **`≤ 520` gestes/partie** |
| **Gestes physiques par tour de table** | **`≤ 64` gestes/tour** *(`≤ 13` gestes/joueur/tour)* | **`≤ 75` gestes/tour** |
| **Survie moyenne (`B2` muet, Édité)** | **`45,0 %` à `55,0 %`** *(cible centrale : **`50 %`**)* | **`70,0 %` à `76,0 %`** |
| **Queue basse `CVaR 20 %` (`B2`)** | **`25,0 %` à `38,0 %`** | **`≥ 55,0 %`** |
| **Effondrement total (`0` arbre)** | **`0,5 %` à `5,0 %`** | **`< 0,5 %`** |
| **Amplitude inter-tailles (`3J..6J`, `M10.1`)** | **`≤ 5,5 points`** *(vs `14,6 pts` en V8.1)* | **`≤ 4,0 points`** |
| **Écart causal $\max - \min$ des 6 Peuples (`M4.1`)** | **`≤ 4,5 points`** | **`≤ 3,0 points`** |
| **Arrivée au Tour 7 vs Fins anticipées** | **`85 %` à `97 %` au Tour 7** (`0 %` *Sommeil* ; `3 %–15 %` *Éveil*) | **`45 %` à `65 %` au Tour 7** (`15–25 %` *Sommeil* ; `15–25 %` *Éveil*) |
| **Part des pertes aux Tours 5 à 7 (3 derniers tours)** | **`≥ 48,0 %` des arbres coupés** *(accélération fin de partie)* | **`≥ 50,0 %`** |
| **Boussoles stratégiques viables (`/6` ou `/7`)** | **Aucune boussole `> 45 %` de dominance solo** ; écart $1^\text{re} - 2^\text{e} \le 4,0\text{ pts}$ | **`≥ 2,5` boussoles viables par siège** |

---

## 2. Adaptation du Moteur & Comptabilisation Neutre des Gestes (`M11.2`)

Pour comparer honnêtement la `V9` à la `V8.1` à capteur constant, le compteur d'opérations physiques (`phys_ops`) du simulateur doit refléter exactement la matérialité V9 :

1. **Étape 1 (Menace) :**
   * $1$ pioche de jeton au sac par joueur ($+1$ pose devant le rayon et $+1$ repioche chaque fois que *Le Patron* est tiré) ;
   * $1$ seul dé lancé par joueur ($2$ pour `O`) — plus aucun geste de rangement de dé au cours de la partie, plus aucun lancer de « dés du sac » ;
   * $0$ ou $1$ déplacement de la *Vigie* (`O`).
2. **Étape 2 (Pose muette en 2 vagues définitives) :**
   * exactement $1$ geste de pose par Défenseur en main ($0$ retournement `Réflexion → Définitif`, $0$ geste de révision) ;
   * $0$ ou $1$ pose/déplacement du *Duel* (`M`).
3. **Étape 3 (Constructions) :**
   * pose de la tuile construite + retour direct en main des $2$ bâtisseurs (+ inclinaison éventuelle d'$1$ Gardien sur *Entraide*) ; retour en main des pions isolés `1/2`.
4. **Étape 4 (Engagement & Passage unique `1 → 6`) :**
   * *Engagement :* $1$ pose de jeton Machine sur sa colonne par joueur ayant tiré une machine ; pour un Défenseur saboteur : $1$ recul de figurine machine + $1$ retour du Défenseur dans la main de son propriétaire (+ inclinaison éventuelle sur *Furtivité*) ; $1$ ponte par Nid actif (`I`) ;
   * *Passage par colonne $c$ :* action du Rêve (retour au sac d'$1$ jeton Machine étouffé + pose éventuelle d'$1$ Altération, ou glissement d'$1$ colonne à gauche / retour en *Repousse*, puis retour en main des $1$–$2$ Défenseurs) ; frappes des machines de la colonne avec **dégâts en un seul geste** (retrait direct d'$1$ Arbre debout — ou $1$ Souche pour l'Abatteuse sans Arbre — puis retournement des Arbres restants ou retrait des Souches, économisant le double geste « coucher puis retirer ») ; **retour groupé en un seul geste** des jetons Machine de la colonne $c$ directement dans le sac ($0$ passage par une défausse du tour).
5. **Étape 5 (Fin de tour, Tours 1 à 6 uniquement) :**
   * action d'Accalmie éventuelle ($1$ Défenseur de la forêt mis au sac, ou pose/déplacement d'$1$ Piège `R`, ou retour en main d'$1$ Défenseur + retournement d'$1$ tuile en *Repousse*) ;
   * Ménage : retour en main des Défenseurs restants en forêt, redressement groupé des Gardiens inclinés et du *Témoin d'Éveil*, et **$1$ retournement de tuile Colonne** ($0$ avancée de marqueur de Tour, $0$ remise de défausse au sac, $0$ retrait du Patron).

---

## 3. Mise à Jour Heuristique des Bots (`B1`, `B2`, `B_Course`, `B_Prepa`) pour la V9

Un bot `B2` resté sur ses poids V8.1 jouerait à contretemps sur six points majeurs de la V9. Voici les règles de décision minimales à câbler dans `B2` (et ses variantes `B_Course` / `B_Prepa`) avant le tir :

### 3.1. Lecture dynamique de la piste évolutive & fin de l'inconnue « tirage bonus »

* **Exactitude probabiliste par tour $t \in \{1..7\}$ :** Lors de l'Étape 2, chaque joueur connaît la machine (ou le Défenseur saboteur) sous son propre paravent avec son dé exact, sait quelles colonnes `1` à `t - 1` sont déjà sur leur **face finale** et lesquelles (`t` à `6`) sont encore sur leur **face initiale**, et sait qu'**aucune machine bonus** ne tombera après l'ouverture.
* **Déduction sur la composition du sac :** `B2` tient compte du nombre public de Défenseurs actuellement présents dans le sac ($S_{\text{sac}} = \sum_j (2 - \text{Défenseurs visibles}_j)$) et de la position publique du *Patron* (déjà dressé devant un rayon ou encore dans le sac) pour estimer la probabilité qu'une machine non vue sous son paravent ait été piochée par l'un des $N - 1$ alliés :
  $$P(\text{machine } m \text{ active chez un allié}) = \frac{N - 1 - \mathbb{I}(\text{alliés avec saboteur estimé})}{\text{Jetons restants dans le sac hors mon paravent}}$$

### 3.2. Réponse prioritaire à l'épée de Damoclès du *Patron* (révélé avant la pose !)

Contrairement à la V8.1 où *Le Patron* était découvert trop tard à l'ouverture, *Le Patron* V9 est posé **à découvert à l'Étape 1** (ou est resté debout du tour précédent) devant un rayon $r_P$ connu de toute la table :
* **Multiplicateur d'urgence sur $r_P$ :** Toute Percée sur une parcelle de $r_P$ portant $\ge 1$ Arbre debout coûte désormais **tous les arbres et souches de la parcelle (*Coupe rase*) + $1$ tuile construite active de ce Peuple**. `B2` évalue donc le coût marginal d'une Percée sur $r_P$ à sa vraie perte nette :
  $$\text{Coût\_Percée}(r_P, p) = \text{Arbres}(p) + \alpha_{\text{souche}}\,\text{Souches}(p) + \text{Valeur\_Tuile\_Démontable}(r_P)$$
* **Signalisation et entraide en 2 vagues :** Si le propriétaire de $r_P$ pose un $1^\text{er}$ Défenseur sur une parcelle menacée de $r_P$ en $1^\text{re}$ vague (ou si `O` place la **Vigie** devant $r_P$ en fin d'Étape 1 !), les alliés revalorisent fortement l'appoint en $2^\text{e}$ vague sur cette parcelle — ce qui sécurise le rayon tout en allumant **Parade + Entraide**.
* *Finesse tactique :* Si une parcelle de $r_P$ visée hors Dernier Rempart ne porte **plus aucun Arbre debout** (uniquement des Souches), `B2` sait qu'une Percée d'Abatteuse ($-1$ Souche) n'y déclenchera **pas** *Le Patron*.

### 3.3. Chorégraphie des 2 vagues simultanées & valorisation du déclencheur *Entraide*

* **En $1^\text{re}$ vague (périmètre personnel + Vigie élargie) :**
  * Un joueur ayant tiré une machine dangereuse hors de son périmètre de $1^\text{re}$ vague privilégie un placement utile sur son rayon/frontière ou un **appel `1/2`** sur un Rêve actif de la colonne correspondante, en gardant son $2^\text{e}$ pion pour intervenir sur la menace en $2^\text{e}$ vague.
  * **Orientation de la Vigie (`O`, fin d'Étape 1) :** `O` place prioritairement la Vigie devant le rayon portant *Le Patron*, ou devant le rayon le plus menacé / doté d'une frontière stratégique à construire à deux Peuples dès la $1^\text{re}$ vague.
  * **Bonus de co-construction (*Entraide*) :** Lorsqu'un Gardien droit occupe le déclencheur *Entraide* (ou qu'un Gardien sur *Entraide* a besoin d'être incliné pour être Enraciné à l'Accalmie), `B2` préfère, à valeur défensive égale, poser `1/2` sur une frontière ou un Rêve pour qu'un allié d'un autre Peuple complète à `2/2` (plutôt que de poser ses $2$ propres pions sur la même tuile).
* **En $2^\text{e}$ vague (table entière, lecture complète de la $1^\text{re}$ vague) :**
  * Complétion prioritaire des appels `1/2` ouverts en $1^\text{re}$ vague (tuiles Recto sur frontières, Rêves actifs sur colonnes chargées) et renforcement des parcelles à Seuil `3` ou `4` ayant reçu un $1^\text{er}$ pion allié.

### 3.4. Ordre du passage unique (`1 → 6`) pour les Rêves et choix de dé de `O`

* **Finesse du passage unique :** Un Rêve en colonne $c$ agit **juste avant** les machines de $c$, mais **après** les attaques des colonnes `1` à `c - 1`. Si *Le Patron* menace le gouverneur d'un Rêve situé en colonne haute (`4..6`) et qu'une machine risque de percer ce rayon en colonne basse (`1..3`), `B2` anticipe que ce Rêve pourrait être démonté avant d'agir s'il est la seule tuile active de ce gouverneur.
* **Choix entre les $2$ dés de `O` :** `O` compare désormais les faces **actuellement visibles** des deux colonnes tirées $(d_1, d_2)$ : présence d'un Rêve défendu à `2/2` capable d'étouffer la machine, évitement d'une *Incursion* vers une *Coupe rase*, esquive d'un *Pilonnage* à Seuil `4` sur le Dernier Rempart, ou au contraire envoi volontaire de la machine sur une parcelle déjà couverte par un **Piège** de `R` !

### 3.5. Arbitrage d'Accalmie : Enraciner vs Piège (`R`) vs Infiltration en Sabotage

C'est le nouveau cœur stratégique de fin de tour (Étape 5.1, Tours 1 à 6). Pour chaque Peuple disposant d'au moins $1$ Défenseur survivant en forêt :

1. **Priorité #1 — Enracinement de victoire ou de haute rentabilité :** Si un Enracinement de Gardien incliné permet d'atteindre ou d'approcher immédiatement *L'Éveil de la Forêt* ($G_{\text{rep}} \to A + 1$), ou de sécuriser une *Repousse* `[2]` / `[1+1]` aux Tours 4 à 6 face à la menace du Patron, il passe en tête.
2. **Priorité spécifique de `R` — Pose ou redéploiement d'un Piège répulsif :**
   * Un Piège V9 vaut beaucoup plus qu'en V8.1 : il **annule la frappe + préserve les Défenseurs + fait Reculer la machine d'$1$ parcelle + allume *Furtivité***.
   * `R` privilégie la pose d'un Piège sur une parcelle sans machine située **juste devant** une machine menaçante (idéalement sur le Dernier Rempart ou sur le rayon du *Patron*), en évitant de déplacer un Piège déjà placé sur une cible probable tant que son $2^\text{e}$ Piège est en réserve.
   * *Synergie d'ordre `M → R → H → E → I → O` :* Comme `R` joue en $2^\text{e}$ à l'Accalmie (juste après `M`), il peut s'appuyer sur un Défenseur de `H`, `E`, `I` ou `O` présent en forêt pour poser son Piège avant que ce joueur n'utilise ce même Défenseur pour Enraciner ou s'infiltrer dans le sac !
3. **Calibrage de l'infiltration d'un Défenseur en Sabotage dans le sac :**
   * *Condition légale stricte :* uniquement si l'autre Défenseur du joueur est visible (max $1$ dans le sac).
   * *Valeur espérée vs coût :* S'infiltrer prive le joueur de son $2^\text{e}$ Défenseur pendant environ $\mathbb{E}[\text{tours au sac}] \approx \frac{\text{Taille du sac}}{N}$ tours, en échange d'$1$ attaque annulée + $1$ Recul + $1$ allumage de *Furtivité*.
   * **Règle d'or temporelle pour `B2` :**
     * **Tours 1 à 4 (forte rentabilité) :** S'infiltrer est très rentable dès qu'un Défenseur a survécu en forêt sans Enracinement urgent — particulièrement pour **`H` et `E`** (qui n'ont aucune tuile à enraciner à l'Accalmie) — tant que le nombre total de saboteurs déjà dans le sac ne dégarnit pas excessivement la défense immédiate en forêt (seuil de prudence : éviter de dépasser $\lfloor N / 2 \rfloor$ saboteurs simultanément dans le sac si *Le Patron* est dressé).
     * **Fin du Tour 5 (sélectif) :** Rentable uniquement si le sac est petit ($3\text{J}$–$4\text{J}$) ou si la forêt est stable, car le pion a environ $1$ chance sur $2$ de ne pas ressortir sur les Tours 6–7.
     * **Fin du Tour 6 (quasi interdit sauf surplus total) :** À la fin du Tour 6, il ne reste **qu'un seul tirage** (début du Tour 7). Envoyer un Défenseur dans le sac garantit de **perdre ce Défenseur pour la pose du Tour 7**, avec seulement $\frac{N}{2N + 1 + S_{\text{sac}}} < 50\,\%$ de chances qu'il soit pioché ! En espérance mathématique pure, garder son Défenseur en main pour parer à coup sûr au Tour 7 domine presque toujours l'infiltration en fin de Tour 6 (`B2` ne s'infiltre donc quasiment jamais en fin de T6).

---

## 4. Protocole Expérimental de la Campagne `suite_v9_0_validation_coeur_blanc`

Pour attribuer rigoureusement chaque gain d'ergonomie et chaque variation de survie, la validation s'articule en **trois tirs coordonnés** sur les **`394` assises orientées** en **Mode 4 `ALL_NEUTRE`** (tuiles sans texte recto, versos *Repousse* conservés, Double Horizon Édité vs Tour 7 complet, graines `CRN` appariées).

### 4.1. Étape 1 — Référentiel V9 Haute Densité & Échelle de Compétence
* **Périmètre :** `394` assises $\times$ `48` répétitions $\times$ bots `{B0, B1, B2, B2_OPEN, B_COURSE, B_PREPA}` + `B3` (IS-MCTS sur sous-échantillon stratifié ou complet).
* **Mesures clés :**
  1. Ergonomie physique : gestes/partie, gestes/tour, répartition par Étape (`1` à `5`), ratio gestes/décision, vérification à $100\,\%$ des invariants `M11.1` (`0` violation).
  2. Équilibre : survie moyenne `B2`, `CVaR 20 %`, taux d'effondrement `0` arbre, amplitude `3J..6J`, chiralité `|Direct − Miroir|`, valeurs de Shapley des $6$ Peuples (`M4.1`), écarts `B2 − B1` et `B3 − B2`.
  3. Dynamique des $7$ tours : courbe des arbres coupés tour par tour (`T1..T7`), part des pertes sur `T5–T7`, % de machines sur le Dernier Rempart en fin de `T4`, rendement final des Souches (`M7.2`).
  4. **Audit Pré-Chantier Tuiles des $3$ déclencheurs :** nombre moyen d'allumages par partie de **`Parade`**, **`Furtivité`** et **`Entraide`**, ventilé par taille de table (`3J..6J`) et **avec / sans Reptiles (`R`)**, **avec / sans Oiseaux (`O`)**, **avec / sans Insectes (`I`)**, afin de vérifier qu'aucun déclencheur ne descend sous **`2,5` allumages/partie** dans une strate éligible (`A ≥ 1`).

### 4.2. Étape 2 — Coordination sous Paravent (5 régimes) & Agentivité des Boussoles
* **5 régimes appariés `CRN` (`A`, `C1-Silo`, `C1-Public`, `C2`, `B`) :** Mesurer si la pose en **2 vagues simultanées** + la visibilité préalable du *Patron* + la récompense du déclencheur *Entraide* font progresser la valeur pure de la coordination silencieuse **`C2 − C1-Public`** (attendue en hausse nette par rapport au `+1,33 pt` de la V8.1).
* **Parties jumelles à Boussoles Stratégiques :** Tester sur chaque siège les orientations (`Témoin équilibré`, `Parade & front`, `Sabotage sac / Furtivité`, `Rêves`, `Gardiens & Éveil`, `Repousse & Essaim`) pour confirmer la disparition de l'hégémonie du Sabotage (taux de dominance ramené de `72 %` vers une distribution équilibrée).

### 4.3. Étape 3 — 6 Sondes Causales & Variantes de Calibrage (`CRN` appariées au témoin V9)

Pour disposer immédiatement du bon curseur si la survie `B2` sort de la fenêtre `[45 %, 55 %]`, inclure dès le premier lancement ces **6 variantes appariées** (`16` rép./assise) :

| ID Sonde | Modification isolée par rapport au Témoin V9 | Ce que la sonde mesure / prépare |
| :--- | :--- | :--- |
| **`V9_S1_DEPART_AVANCE_P3_P4`** | Mise en place avancée : **Bulldozer en `p = 3`, Abatteuse en `p = 4`** | Curseur immédiat de **durcissement** (`0` mot de règle en plus) si la survie V9 dépasse `56 %`. |
| **`V9_S2_DEPART_RECULE_P1_P2`** | Mise en place reculée : **Bulldozer en `p = 1`, Abatteuse en `p = 2`** | Curseur immédiat d'**adoucissement** (`0` mot de règle en plus) si la grille Haute Pression + double sanction du Patron laisse la survie sous `43 %`. |
| **`V9_S3_PISTE_3_TACTIQUES`** | Grille Option B à **3 tactiques** *(sans Enfoncement : 4 Incursions init. $\to$ 4 Pilonnages finaux)* | Mesure exacte du gain de dangerosité et d'ouverture de Routes apporté par les 4 tactiques (Option A Haute Pression) vs 3 tactiques. |
| **`V9_S4_REPTILES_3_PIEGES`** | Réserve de `R` portée à **$3$ jetons Piège** ($1$ fondateur + $2$ en réserve) | Calibrage fin de l'apport Shapley de `R` si $2$ Pièges le laissent encore en retrait par rapport aux 5 autres Peuples. |
| **`V9_S5_SANS_SABOTAGE_SAC`** | Désactivation de l'infiltration de Défenseurs au sac à l'Accalmie | Mesure de l'apport causal pur et du nombre d'allumages de *Furtivité* générés par la nouvelle mécanique de Sabotage commun. |
| **`V9_S6_PATRON_SANS_COUPE_RASE`** | *Le Patron* démonte $1$ tuile active mais laisse les dégâts normaux hors Dernier Rempart | Isoler le poids exact en arbres de la *Coupe rase* punitive du nouveau Patron persistant. |

---

## 5. Grille de Décision Post-Tir (Avant Ouverture du *Chantier Tuiles*)

Dès réception des résultats de `suite_v9_0_validation_coeur_blanc` :

1. **Si Survie `B2` $\in [45 %, 55 %]$, Gestes $\le 480$, Écart `3J–6J` $\le 6\text{ pts}$ et les $3$ déclencheurs $\ge 2,5$ allumages/partie :**
   $\Rightarrow$ **CŒUR V9 VALIDÉ ET SCELLÉ.** Passage immédiat à la création des **30 tuiles V9** (15 Gardiens à déclencheur unique *Parade / Furtivité / Entraide*, 10 Rêves incluant $3$–$4$ accélérateurs de *Sommeil*, 5 Nids d'Éclosion).
2. **Si Survie `B2` trop haute (`> 56 %`) :**
   $\Rightarrow$ Adopter la mise en place de la sonde **`V9_S1_DEPART_AVANCE_P3_P4`** (ou avancer uniquement l'Abatteuse en `p = 4` pour un demi-cran).
3. **Si Survie `B2` trop basse (`< 43 %`) :**
   $\Rightarrow$ Choisir entre **`V9_S2_DEPART_RECULE_P1_P2`** (si les pertes viennent des *Coupes rases* précoces T2–T3) ou **`V9_S6_PATRON_SANS_COUPE_RASE`** (si la double sanction du Patron écrase trop les rayons visités dès le Tour 1).
4. **Si `R` s'avère sous-performant (`Shapley(R) < -2,0 pts`) ou sur-performant (`> +2,5 pts`) :**
   $\Rightarrow$ Ajuster la réserve de Pièges via **`V9_S4_REPTILES_3_PIEGES`** (ou resserrer la condition de pose à $2$ Défenseurs hors rayon `R` si `R` domine trop).

— FIN DU DOCUMENT —