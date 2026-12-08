# Référentiel d'Évaluation & Protocole d'Audit — Amazonia V8 (Cœur Complet Scellé : Chantiers 1 à 6)

> **Objet du document :** Ce référentiel définit **ce qui fait d'*Amazonia : Dernier Rempart* un bon jeu** dans sa Version 8 et comment l'évaluer rigoureusement — par la simulation (avec **poursuite artificielle jusqu'au Tour 8** après toute victoire anticipée) et à la table — sur la base de la **norme maîtresse scellée du Cœur V8** (`amazonia_v8_regles_du_coeur_scellees.md`, fusionnant les Chantiers 1 à 6 : *Enfoncement / Incursions / Revers / Pilonnage*, *3 Actes*, *Dernier Rempart*, *Patron à frappe jumelée posé devant le paravent après saccage*, *Essaim fini de 5 jetons à Harcèlement libre*, *Module Onirique à Dérive obligatoire et 3 Altérations*, *Duel mono-face*, *Croc fondateur agile à 1 pion debout*, *Pioche commune des Oiseaux & Ralliement de la Vigie*, *4 Fenêtres & 8 Règles directrices U1–F3*).
>
> **Principe d'observation empirique vers une éventuelle `V8.1` :** Aucune barrière artificielle de tour minimum n'est imposée a priori aux victoires anticipées (*Sommeil* et *Éveil* demeurent ouverts des Tours 1 à 7). Le simulateur mesure librement leur distribution naturelle par tour ainsi que leur double horizon (score à l'arrêt vs score poursuivi jusqu'au Tour 8) afin de réserver tout calibrage éventuel de seuil à une `V8.1` éclairée par les données, juste avant ou pendant le **Chantier Tuiles**.
> Toute lecture obéit à la hiérarchie d'auteur : **1. Légèreté & Lisibilité > 2. Équilibre & Coopération muette > 3. Dynamique dramaturgique**.

---

## 1. Vision d'Auteur : Qu'est-ce qu'une « Bonne Partie » d'Amazonia V8 ?

1. **Un Cœur autosuffisant où chaque Peuple existe dès la première seconde.** Même sur le *Cœur à blanc* (les 30 tuiles sans texte Recto, conservant uniquement leur famille, leur icône imprimée et leur verso *Repousse*), aucun Peuple n'est spectateur au Tour 1, aucun accessoire n'est inerte, et les trois fins de partie (*Sommeil du Patron*, *Éveil de la Forêt*, résistance jusqu'au *Tour 8*) vivent par les seuls moteurs natifs du Cœur.
2. **Une vraie dramaturgie du silence (signaux muets sur le plateau, zéro triche sur le secret).** Les deux dés restent cachés derrière les paravents jusqu'à l'ouverture aux Tours 1 à 5 (ne trahissant jamais le porteur du Patron), aucun jeton n'est révélé de force, et la coordination passe par des gestes lisibles : l'orientation de la **Vigie** ouvrant le **Ralliement** au $1^\text{er}$ Défenseur (`O`) et l'**entraide sans frontière des Chamanes** (`H`).
3. **Zéro comptabilité parasite (`mem_debt == 0`).** Plus de thermique, plus d'Écailles, plus de recto-verso sur le Duel, plus de colonne pointée en cascade par la Vigie, plus de pioche filtrée en dernier, plus de fouille du sac, et un repère limpide pour Le Patron (dressé devant le rayon tant que la menace de démontage est active, puis posé devant le paravent du joueur visité dès le $1^\text{er}$ Arbre coupé pour identifier ses machines jusqu'à la fin des attaques).
4. **Une montée en tension culminant à l'Acte 3 (*L'Assaut*), qui rend les victoires anticipées désirables.** L'exploitation du **double horizon** du simulateur (arrêt réel vs poursuite artificielle jusqu'au Tour 8) doit prouver que conclure par *Sommeil* ou *Éveil* est un pari gagnant en arbres sauvées — et permettre d'observer empiriquement s'il existe ou non des victoires éclairs aux Tours 1 à 4 sur certaines combinaisons.
5. **Un seul geste signature par accessoire, porteur d'un vrai arbitrage coopératif.** Harceler (en ordre libre) ou Parer (`I`) ; `Tambour` contre les colonnes denses ou `Chant` en *Passe-Muraille* (`H`) ; *Envoûter* sur les Rêves (`E`) ; barrer l'*Enfoncement* avec le *Duel* (`M`) ; tendre le *Croc* chez un allié à $1$ pion debout ou *Enraciner* à l'Accalmie (`R`) ; orienter le *Ralliement* de la *Vigie* (`O`).

### 1.1. Hiérarchie d'arbitrage non négociable

| Ordre | Priorité | Exigence de validation | Règle d'arbitrage |
| :---: | :--- | :--- | :--- |
| **1** | **Légèreté & Pureté du plateau** | **Gain net franc exigé, aucun recul toléré.** Séquence en 6 Étapes, zéro dette mémoire, 1 marqueur par machine active, 1 temps natif par accessoire animal, 4 Fenêtres de tuiles (« une famille, une fenêtre »). | Chute massive du volume de gestes physiques bien en dessous de la V7.4 (`669`) et du repère historique (`537`), avec zéro faux dilemme natif dans le Cœur. |
| **2** | **Équilibre & Solidarité muette** | **Équité sur les 394 assises orientées.** Parité entre tailles de tables ($3, 4, 5, 6$ joueurs), équité des $6$ Peuples (et entre une assise et son reflet miroir), résorption du creux `4J H + I`, secret utile. | Toute dérive d'équité ou asymétrie chirale excessive entre sens horaire et antihoraire est mesurée sur les $394$ assises orientées avant tout réglage `V8.1`. |
| **3** | **Dynamique des 3 Actes & des 3 Fins** | **Escalade franche à l'Acte 3 et fins anticipées saines.** $\ge 50\,\%$ des pertes aux Tours 6–8, inversion du paradoxe d'arrêt mesurée en double horizon, viabilité native du *Sommeil* et de l'*Éveil* à blanc. | Observation complète en double horizon (Tours 1 à 8) pour documenter précisément la fenêtre réelle d'occurrence des fins anticipées avant tout ajustement `V8.1`. |

### 1.2. Prérequis métrologiques et Prise en compte de la Chiralité (394 assises orientées)

1. **Passage au référentiel des `394 assises orientées` (Chiralité des Débordements) :** Aux Actes 1 et 2, les machines des joueurs débordent trois fois plus souvent en colonne `2` (*Incursion horaire `↻`*, $25,0\,\%$) qu'en colonne `5` (*Incursion antihoraire `↺`*, $8,3\,\%$). Une assise et son image miroir ne sont donc plus mathématiquement équivalentes. Toutes les campagnes V8 s'exécutent désormais sur les **`394` assises orientées** ($380$ avec $o \ge 1$, $392$ avec $A \ge 1$, $320$ avec `I`, $60$ `E sans H`, $60$ `H sans E`, $36$ à $A = 1$, et $36$ tables `4J H + I`), avec un indicateur dédié mesurant l'écart moyen entre chaque assise et son reflet miroir (§ 3.1).
2. **Double horizon systématique sur les victoires anticipées :** Lorsqu'une partie déclenche le *Sommeil* ou l'*Éveil* à un tour $t \in \{1..7\}$, le simulateur enregistre le score réel à l'arrêt $\text{Score}_{\text{clôture}}(t)$, **puis poursuit artificiellement la partie jusqu'à la fin du Tour 8** pour enregistrer $\text{Score}_{\text{poursuivi T8}}$ sur la même graine.
3. **Intervalles de confiance à $95\,\%$ généralisés** (bootstrap sur les graines par assise orientée ; zéro statut `POINT_ONLY`) et **capteur de gestes physiques constant (`M11.2`)** étalonné sur la référence V7.4 (`669` gestes/partie).
4. **Alignement complet des bots (`B2`, `B_Course`, `B_Prepa`) :** Vérifier sur tir témoin que `B_Course` augmente d'au moins `+10 pts` le taux de fins anticipées vs `B2` (et `B_Prepa < 5 %`), et que `B2` exploite proprement la piste fixe (*Enfoncement, Incursions, Revers, Pilonnage*), la *Frappe à blanc*, le *Harcèlement* en ordre libre, la *Dérive obligatoire* et l'*Envoûtement*, le *Ralliement* de la Vigie, le *Duel* mono-face et le *Croc* agile à $1$ Défenseur debout.

---

## 2. Axe 1 — Légèreté, Lisibilité Physique & Qualité des Décisions

### 2.1. Volume de manipulations physiques (`M11.2` à capteur constant)

* **Référence V7.4 :** `669` gestes/partie · `90` gestes/tour de table · `2,80` gestes/décision (repère historique : `537`).
* **Cible V8 (Cœur complet C1–C6) :** Baisse nette de **`-35 % à -50 %`** sur les $394$ assises orientées :
  * **`≤ 440` gestes/partie** et **`≤ 55` gestes/tour de table** (`≤ 11` gestes/joueur/tour) ;
  * **`≤ 2,10` gestes par décision réelle** ;
  * baisse d'au moins **`-35 %`** des manipulations de jetons Insecte sur les $320$ assises orientées incluant `I`.

### 2.2. Pureté matérielle et Zéro dette mémoire (`M11.1` — `0` défaut exigé)

Vérification automatique à chaque changement d'état de l'ensemble des **invariants de la Section 12** des Règles du Cœur V8, notamment :
* **`0,00` fouille du sac** en toutes circonstances ;
* **Conservation du repère du Patron sans dette mémoire :** figurine devant le rayon (menace active) $\to$ déplacée devant le paravent du joueur visité dès le $1^\text{er}$ Arbre debout abattu sur ce rayon (menace éteinte, appartenance des marqueurs du Patron lisible jusqu'à la fin de l'Étape 5) $\to$ retirée au Ménage ;
* **Invariant exact du Ralliement en Étape 2.1 :** toute pose du $1^\text{er}$ Défenseur sur une **parcelle de forêt d'un autre rayon** (hors Chamanes `H` et hors joueur dont le propre rayon est $100\,\%$ Routes) cible exclusivement une parcelle survivante du *rayon de la Vigie* ;
* **Circuits fermés stricts :** $5$ Insectes, $3$ Altérations, $1$ Duel mono-face, $1$ Croc ($0$ Écaille, $0$ Piège distinct sur `R`), $1$ Vigie sur rayon survivant, $\le 1$ Piège/parcelle, $0$ pion hors forêt à l'entrée en Étape 5, `0 %` de frappes dans le vide et `< 12 %` de *Frappes à blanc*.

### 2.3. Zéro faux dilemme natif dans le Cœur (`< 10 %` ou `> 90 %`)

* **Choix de dé des Oiseaux (`O`)** entre colonnes de marche (`1, 2, 5` à `+0`) et colonnes d'ancrage (`3, 4, 6` à `+1` : *Revers / Pilonnage*) lors d'un tirage mixte : aucune famille à `> 90 %`.
* **Mobilité de la Vigie (`O`) :** Déplacée hors du rayon `O` ou réorientée activement (non figée sur `O` à `> 85 %`).
* **Arbitrages d'Accalmie :** Lorsque les deux options sont légales à l'Acte 2, ni *Piège / Croc agile* ni *Enracinement* ne dépasse `90 %`.
* **Éclosion (Temps 3a) :** Partage réel (`10 %–90 %`) entre parcelle du Nid et parcelle adjacente.
* **Inhalation en colonne `1` :** Mesurer la part de maintien volontaire en colonne `1` aux Tours 2–5 (notamment sur les Rêves à Loi passive comme `R7`) pour vérifier l'utilité du choix face à une éventuelle Inhalation automatique en `V8.1`.

---

## 3. Axe 2 — Équilibre Global, Symétrie Chirale, Coopération Muette & Peuples

### 3.1. Les 7 seuils globaux de santé (394 assises orientées, 3 à 6 joueurs)

| Indicateur global | Référence V7.4 | Cible d'acceptation V8 | Sens ludique |
| :--- | :---: | :---: | :--- |
| **Survie moyenne de la forêt (`B2`)** | `79,7 %` | **`70,0 %` à `76,0 %`** | Tension coopérative soutenue sans promenade. |
| **Plancher des pires parties (`CVaR 20 %`)** | `66,4 %` | **`≥ 55,0 %`** | Résilience face aux pires séquences de tirage. |
| **Dispersion brute sur les 394 assises** | `29,8 pts` (197) | **`≤ 28,0 pts` brut** (`≤ 23,5` corr.) | Aucune table condamnée par sa composition. |
| **Écart de chiralité (assise vs son reflet miroir)** | `0,0 pt` (symétrique) | **`≤ 1,5 pt` en moyenne** (`≤ 3,5 pts` max sur les 197 paires) | S'assoir à gauche plutôt qu'à droite d'un allié donne du relief tactique sans créer d'injustice cachée. |
| **Amplitude entre tailles (`M10.1` : `3J..6J`)** | `6,8 pts` | **`≤ 4,0 pts`** (rejet à `6,0`) | Difficulté homogène de 3 à 6 joueurs, sans règle spéciale à `3J`. |
| **Avantage du planificateur (`B3 − B2`)** | `+3,75 pts` | **`≤ +2,50 pts`** | Protection contre l'effet « joueur alpha ». |
| **Écart d'apport causal des 6 Peuples (`M4.1`)** | `3,8 pts` | **`≤ 3,0 pts`** (chacun `≥ +1,8 pt` avec tuiles, `≥ +1,2 pt` à blanc) | Chaque Peuple pèse réellement, dès le Cœur à blanc. |

### 3.2. Coopération muette et Santé spécifique des 6 Peuples

* **Secret fertile & Solidarité :** Valeur du secret `M1.1 ∈ [+4,0 ; +12,0] pts`, coût du silence `B2_OPEN − B2 ≤ +3,5 pts`, prime de solidarité `M2.1 ≥ +10,0 pts` et `65 %–95 %` de constructions croisées (`M2.2`).
* **Contrôles par Peuple :**
  * **`H` :** Apport causal remonté **`≥ +2,5 pts`** sur `V8-C6 ★` ; vérifier aussi la **part des $1^\text{ers}$ Défenseurs posés hors de son propre rayon** à l'échelle de toute la table (cumul `H` + *Ralliement* + Rêves + Campement) pour s'assurer que le rythme « $1^\text{er}$ pion plus local / $2^\text{e}$ pion global » conserve son sens (`≥ 35 %` de $1^\text{ers}$ pions posés sur son propre rayon ou ses propres frontières).
  * **`E` :** Écart max `+2,0 pts` au-dessus de la moyenne des Peuples sous la réserve fermée de $3$ Altérations.
  * **`I` :** Taux de donnes « monorail » ramené **`≤ 28 %`** (contre `37 %` en V7.4).
  * **`R` :** Contrôler la **survie propre du rayon `R` comparée à la moyenne des rayons de la table** (écart cible **`≤ 0,5 arbre`**, soit `≤ 4,5 pts`), afin de vérifier que l'envoi solidaire du Croc unique chez les alliés ne dégarnit pas dangereusement le territoire des Reptiles.
  * **`O` :** Maintien d'un apport **`≥ +1,5 pt` à blanc** malgré la suppression de la pioche filtrée, et vérification que les démontages du Patron sur les tables `3J/4J` avec `O` restent dans la norme globale (**`0,6 à 1,3` tuile démontée/partie**).
  * **`M` :** Apport **`≥ +1,5 pt` à blanc** via le Duel mono-face sans geler la progression vers le cœur.

### 3.3. Assises témoins sous surveillance

1. **Les 36 assises orientées `4J` avec `H + I` :** Écart avec les tables `4J` sans Insectes **`≤ 3,0 points`** et taux de *Sommeil* **`≥ 8,0 %`**.
2. **Tables à seuil court (`o = 1` ou `A = 1`, avec ou sans `I`, ainsi que les 212 assises orientées `H + E + I`) :** Observation fine tour par tour (avec `B2` **et** avec `B_Course`) des victoires anticipées survenant aux **Tours 1 à 4** (voir § 4.2) pour instruire factuellement une éventuelle `V8.1`.
3. **Extrêmes modulaires `N3-HEI` ($A = 0$) et `N3-MRO` ($o = 0$, sans `I`) :** Sur `N3-HEI`, écart `B3 − B2 ≤ +8,0 pts` ; sur `N3-MRO`, survie à moins de `3,5 pts` de la moyenne `3J`.

---

## 4. Axe 3 — Dynamique des 3 Actes, Double Horizon des Fins & Moteurs Natifs

### 4.1. Marche vers le cœur et Choc de l'Acte 3 (*L'Assaut*, Tours 6 à 8)

*(Mesuré sur les parties allant naturellement au Tour 8 — et vérifié séparément sur l'horizon poursuivi artificiellement au Tour 8).*

1. **Enfoncement progressif aux Actes 1–2 :** **`≥ 45 %`** des machines sur `p ≥ 4` en fin de Tour 5.
2. **Concentration des pertes à l'Acte 3 :** **`≥ 50,0 %`** des pertes totales sur les Tours 6–8, ratio d'accélération $\text{Pertes/tour}(T6\text{–}T8) \ge \mathbf{1,75} \times \text{Pertes/tour}(T1\text{–}T5)$, saut de **`+0,55 à +0,95` attaque effective/tour** dès le Tour 6, **`≥ 10,0` pions retirés** à l'Acte 3, et encombrement d'une même colonne `≤ 5` marqueurs au $99^\text{e}$ centile.
3. **Tenue de la posture « Préparation du Tour 8 » (`B_Prepa`) :** Vérifier que la brutalité de l'Acte 3 et des *Coupes rases* ne détruit pas toutes les Souches nécessaires aux versos *Repousse* (rendement des Souches `M7.2 ≥ 65 %`) et laisse `B_Prepa` nettement au-dessus d'une course anticipée échouée.

### 4.2. Double Horizon des Victoires Anticipées & Diagnostic Empirique des Fins Précoces (pour `V8.1`)

Grâce à la poursuite artificielle jusqu'au Tour 8 après chaque *Sommeil* ou *Éveil* :

1. **Inversion du paradoxe d'arrêt (`M9.2` sur double horizon) :**
   $$\mathbb{E}[\text{Score}_{\text{clôture}} - \text{Score}_{\text{poursuivi T8}}] \ge \mathbf{+2,5\text{ points}} \quad (\ge \mathbf{+1,5\text{ pt}} \text{ sur \emph{Sommeil} et sur \emph{Éveil} séparément})$$
2. **Hiérarchie stricte des 3 postures :**
   $$\text{Score}(\text{B\_Course réussie}) \ge \text{Score}(\text{B\_Prepa au T8}) + 2,0\text{ pts} \quad \text{et} \quad \text{Score}(\text{B\_Prepa au T8}) \ge \text{Score}(\text{B\_Course échouée T8}) + 2,5\text{ pts}$$
3. **Distribution globale des fins (`B2`) :** *Tour 8* **`50–70 %`** · *Éveil* **`15–28 %`** (`≥ 12 %` sur `V8-C6-Blanc`, `≥ 6 %` à $A = 1$) · *Sommeil* **`10–22 %`** (`≥ 6 %` sur `V8-C6-Blanc`, `≥ 4 %` sur `E sans H` et `H sans E`) · **`0 %` de tuiles tremplins**.
4. **Tableau d'observation dédié aux victoires précoces (Tours 1 à 4) en vue de `V8.1` :**
   * Mesurer séparément sous `B2` et sous `B_Course` (à blanc et avec tuiles) le taux de clôture à chacun des **Tours 1, 2, 3 et 4**, ventilé entre : (a) assises à $A = 1$ avec `I` (raccourci `1 Gardien + 1 Nid`), (b) assises à $A = 1$ sans `I` (`2 Gardiens`), (c) assises `H + E + I` (entrée d'un $4^\text{e}$ Rêve en colonne `3` + `Chant` + Nid), et (d) reste des assises.
   * Croiser chaque victoire T1–T4 avec son **gain d'arbres en double horizon** ($\text{Score}_{\text{clôture T1–T4}} - \text{Score}_{\text{poursuivi T8}}$) : cela indiquera sans spéculation en `V8.1` si les fins T1–T4 sont marginales (`< 3 %`), ou s'il faut activer en `V8.1` un verrou temporel au Tour 5, une zone d'entrée des Rêves en colonnes `4–6`, ou une restriction du Nid joker aux seuils `≥ 3`.

### 4.3. Indicateurs de santé des Moteurs de Peuples (Chantiers 3, 5 et 6)

* **Essaim (`I`, C3) :** `≥ 20 %` des Insectes consommés en *Harcèlement* (ordre libre) et `≥ 25 %` en *Parade* ; réserve vide en début de Temps 3a dans `10 %–45 %` des tours avec Nid ; `20 %–55 %` des Nids enracinés.
* **Onirique (`H` & `E`, C5) :** $2^\text{e}$ Étouffement du `Tambour` utile dans `≥ 15 %` des résolutions (`≥ 30 %` à l'Acte 3) ; *Passe-Muraille* du `Chant` sautant un Rêve ou quittant une colonne occupée dans `≥ 20 %` des résolutions ; `1,5` à `4,5` *Envoûtements*/partie chez `E` (réserve de $3$ Altérations vide dans `5 %–35 %` des tentatives) ; mesurer aussi la fréquence où la *Dérive obligatoire* déplace un Rêve à Loi passive (`R7`, `R8`) que l'équipe défendait.
* **Animaux (`M`, `R`, `O`, C6) & Gardiens par icône :**
  * **Duel mono-face (`M`) :** `1,0` à `3,5` avancées bloquées/partie, et `< 15 %` de machines bloquées $\ge 3$ tours consécutifs (part des pertes Acte 3 maintenue `≥ 48 %` avec `M`).
  * **Croc agile (`R`) :** `2,0` à `4,5` morsures/partie, et **`≥ 25 %` des poses à l'Accalmie effectuées sur un rayon allié**.
  * **Ralliement de la Vigie (`O`) :** **`1,5` à `4,0` poses de $1^\text{er}$ Défenseur allié/partie** sur le rayon de la Vigie (gain en ablation `+0,5` à `+2,0 pts`).
  * **Taux d'Enracinement des Gardiens ventilé par icône (`Sabotage, Rêve, Insecte, Piégeage, Parade, Alerte`) :** Mesurer l'écart d'accès à la *Repousse* selon l'icône imprimée (et vérifier empiriquement le handicap des Gardiens mono-icône `Alerte` pour conclure l'*Éveil*, afin de calibrer la règle `F3` au *Chantier Tuiles*).

---

## 5. Protocole Comparatif de la Campagne V8 (4 Paliers sur 394 Assises Orientées)

| Palier | Code variante | Contenu exact (tous à graines appariées et en double horizon T8) | Question tranchée |
| :---: | :--- | :--- | :--- |
| **1** | **`V7.4-Ref`** | Règles et 30 tuiles V7.4 canoniques | Référence historique (`79,7 %` survie, `669` gestes/partie). |
| **2** | **`V8-C5 ★`** | Cœur arrêté au Chantier 5 + 30 tuiles V7.4 transitoires C1–C5 | Isole par différence l'effet pur du **Chantier 6** (allègement et équilibre animal). |
| **3** | **`V8-C6 ★`** | **Cœur V8 scellé complet (Chantiers 1 à 6)** + 30 tuiles V7.4 sous lectures transitoires (Chantier 6 § 9) | Validation globale avec tuiles transitoires et mesure du budget de puissance des tuiles ($\Delta = \text{Palier 3} - \text{Palier 4}$). |
| **4** | **`V8-C6-Blanc`** | **Cœur V8 scellé complet avec les 30 tuiles « à blanc »** (icônes imprimées et versos *Repousse* conservés, $0$ texte Recto) | **Juge de paix du Cœur V8 pur** avant l'écriture des 30 nouvelles tuiles sous `U1–U5` et `F1–F3`. |

*(Complété sur `V8-C6-Blanc` par les 3 sondes rapides à 4 répétitions : `A_Duel_EntreeSeule`, `A_Croc_2Def` et `A_Sans_Ralliement`).*

---

## 6. Réserve de Leviers de Calibrage pour une éventuelle `V8.1` (après lecture des résultats)

Aucun de ces leviers n'est activé en V8.0 ; ils constituent la boîte à outils prête à l'emploi si les chiffres de la campagne `V8-C6-Blanc` / `V8-C6 ★` en montraient le besoin factuel :

| Phénomène éventuellement révélé par la simulation V8.0 | Levier léger de réserve pour `V8.1` |
| :--- | :--- |
| **Taux excessif de victoires éclairs aux Tours 1 à 4 (`> 3 %` sous `B2` ou abus massif sous `B_Course`)** | **Option 1 (universelle) :** Verrouiller le test du *Sommeil* et de l'*Éveil* aux **Tours 5 à 7** (icône sur la Piste des Tours). **Option 2 (géométrique) :** Entrée des Rêves limitée aux colonnes libres `4–6` + joker Nid réservé aux seuils `≥ 3`. |
| **Pertes à l'Acte 3 `< 50 %` par casse trop précoce dès l'Acte 2** | Reculer d'$1$ cran le départ des machines à la mise en place (**Bulldozer `p = 1`, Abatteuse `p = 2`**). |
| **Blocage excessif de la marche des machines par le Duel mono-face (`≥ 15 %` figées $\ge 3$ tours)** | Limiter le Duel à l'interdiction **d'entrer** sur sa parcelle en avançant (sortie autorisée). |
| **Domination excessive d'un Peuple (`> +2,5 pts` au-dessus des autres)** | `R` : portée du Croc à l'Accalmie limitée à `R` et ses $2$ voisins · `E` : réserve fermée ramenée de $3$ à $2$ Altérations · `I` : Essaim ramené de $5$ à $4$ jetons ($1$ fondateur + $3$ en réserve). |
| **Retrait excessif de `O` à blanc (`< +1,2 pt`) ou blocage de `E sans H` sur le *Sommeil* (`< 4 %`)** | `O` : étendre le *Ralliement* aux $2$ tuiles Recto des frontières du rayon de la Vigie · `E sans H` : permettre à la *Dérive ordinaire* (colonne dégagée) de sauter les Rêves immobiles. |
| **Inhalation en colonne `1` choisie à `> 92 %` même à l'Acte 2** | Rendre l'Inhalation automatique en colonne `1` ($1$ micro-décision économisée). |

— FIN DU DOCUMENT —