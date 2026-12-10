# Synthèse Auteur — Campagne Intégrale `V9.0` à Tuiles Neutres (*Cœur V9 à Blanc*, `394` Assises Orientées)

- **Version évaluée** : **Cœur `V9.0` complet scellé** avec les **`30` tuiles « à blanc »** (`0` texte de pouvoir au recto, conservant leur famille, leurs `3` déclencheurs francs sur *La Piste des Gardiens* et leurs versos de *Repousse* `[1]`, `[2]`, `[1+1]`), sur l'intégralité des **`394` assises orientées (`197` paires miroir horaire / antihoraire de `3` à `6` joueurs)**, avec **poursuite systématique jusqu'au Tour 7** après chaque victoire anticipée (*Double Horizon*).
- **Cœur `V9.0` mesuré** : partie en **`7` tours et `5` Étapes**, horloge portée par **`6` tuiles Colonne évolutives** recto-verso (*La fumée du cigare*, avec bascule de gauche à droite en fin de tour), **`0` tirage bonus**, **`1` dé permanent** (`2` pour les *Oiseaux*), retour direct des machines au sac par colonne sans défausse externe, **pose muette en `2` vagues simultanées définitives**, ***Le Patron* présent dès le Tour 1** à découvert avec double sanction (*Coupe rase* + démontage d'une tuile active), **Sabotage commun par infiltration d'un Défenseur au sac**, **`2` Pièges répulsifs exclusifs aux *Reptiles***, et ***La Piste des Gardiens* à `3` déclencheurs × `2` emplacements** (*Parade*, *Furtivité*, *Entraide*) + *Témoin d'Éveil*.
- **Volume simulé & pureté d'exécution** : **`40 188` parties simulées** (plus `768` parties de pré-contrôle préalable), **`0` erreur, `0` défaut physique matériel, `0` dette de mémoire, `0` interruption en plein combat**, **`0,00 €` Cloud · `0,00 €` API** :
  1. **Campagne maîtresse** (`28 762` parties simulées : `19 306` de base sur `7` niveaux d'expertise et postures + `9 456` variantes contrefactuelles à tirages strictement identiques pour les `6` sondes de calibrage et le dossier des `30` emplacements neutres) : [Rapport complet de la campagne maîtresse](rapport_campagne_v9_0_coeur_blanc.md) & [Synthèse interactive Studio](../digests/digest_campagne_v9_0_coeur_blanc.json) (`33,9 Ko < 35 Ko`) ;
  2. **Étude pure de coordination sous paravents à `5` régimes** (`788` quintuplés appariés = `3 940` trajectoires sur `5` régimes + `788` parties de référence = `4 728` parties) : [Rapport de coordination sous paravents](rapport_etude_coordination_paravent_v9_0_blanc.md) & [Dossier pas-à-pas des parties témoins](dossier_parties_temoins_etude_coordination_paravent_v9_0_blanc.md) ;
  3. **Audit d'agentivité stratégique & palette de choix par joueur** (`788` grappes de sièges = `5 910` parties jumelles à dés et partenaires constants sur `7` orientations + `394` de base + `394` sondes de palette = `6 698` parties) : [Rapport d'agentivité et palette de choix](rapport_audit_agentivite_v9_0_blanc.md) ;
  4. **Parties remarquables rejouables hors-ligne** (ouvrables dans [l'analyseur visuel](../human_logger.html)) : [Traces de la campagne maîtresse](../traces/traces_campagne_v9_0_coeur_blanc.jsonl), [Traces de coordination sous paravents](../traces/traces_etude_coordination_paravent_v9_0_blanc.jsonl) & [Traces d'agentivité individuelle](../traces/traces_audit_agentivite_v9_0_blanc.jsonl).
  5. **Journal technique séparé des `8` arbitrages autonomes d'implémentation** : [Arbitrages d'implémentation V9.0](arbitrages_implementation_v9_0.md).

---

## 1. Verdict Exécutif : Les 5 Victoires Structurelles de la `V9.0` — et les Points de Vigilance à Blanc

Face aux objectifs fixés par votre [Référentiel d'Évaluation V9](../sources_v9/referentiel_evaluation_v9_0.md), la **`V9.0` transforme radicalement l'expérience** par rapport à la `V8.1` : elle réussit d'emblée **les trois piliers structurels** les plus difficiles à conquérir (légèreté physique sous `405` gestes, cible centrale à `52,55 %` de survie à blanc, et disparition totale de l'hégémonie du Sabotage au profit d'un équilibre ouvert des stratégies), tout en mettant en lumière quelques ajustements naturels propres au jeu sans texte de tuile.

### Tableau de bord face aux cibles du Référentiel V9

| Dimension évaluée | Référence `V8.1` | Cible **Cœur `V9` à Blanc** | **Observé `V9.0` à Blanc** (`IC 95 %`) | Lecture directe |
| :--- | :---: | :---: | :---: | :--- |
| **Gestes physiques / partie** | `689,9` | **`<= 450`** *(plafond `480`)* | **`403,96`** `[396,72 ; 411,20]` | **Validé (`-41,4 %` vs `V8.1`)** : passe franchement sous la barre des `410` gestes ! |
| **Gestes physiques / tour de table** | `86,2` | **`<= 64`** | **`57,77`** `[56,74 ; 58,80]` | **Validé** : plateau respirant, `<= 4` marqueurs/colonne au 99e centile. |
| **Gestes physiques / joueur / tour** | — | **`<= 13`** | **`11,90`** `[11,87 ; 11,94]` | **Validé** : fluide et rapide pour chacun des `3` à `6` joueurs. |
| **Erreurs matérielles / dette mémoire** | `0 / 0` | **`0 / 0`** | **`0 / 0`** | **Validé** (`0` défaut sur plus de `40 000` parties). |
| **Frappes à blanc (`0` effet) & *Sommeil* à blanc** | `0,0 % / 0,0 %` | **`0,0 % / 0,0 %`** | **`0,00 % / 0,00 %`** | **Validé** : chaque percée compte ; *Sommeil* réservé aux futurs Rêves actifs. |
| **Survie moyenne (jeu attentif muet, arrêt réel)** | `24,4 %` | **`45,0 % à 55,0 %`** *(cible `50 %`)* | **`52,55 %`** `[52,13 % ; 52,98 %]` | **Validé en plein cœur de cible** : laisse `+18` à `+23 pts` aux `30` futures tuiles ! |
| **Moyenne du `20 %` le plus difficile** | `10,1 %` | **`25,0 % à 38,0 %`** | **`40,71 %`** `[39,65 % ; 41,56 %]` | `+2,7 pts` au-dessus du haut de fourchette : peu de tirages catastrophiques à blanc. |
| **Effondrement total (`0` arbre survivant)** | `0,57 %` | **`0,5 % à 5,0 %`** | **`0,00 %`** `[0,00 % ; 0,00 %]` | Trop doux sur les pires tirages sans textes (0 défaite sèche à la table attentive). |
| **Écart moyen gauche/droite (`197` paires)** | `0,37 pt` | **`<= 1,5 pt`** | **`3,05 pts`** `[2,76 ; 3,33]` | Asymétrie sensible (pic `8,71 pts`) portée par le duo *Reptiles* / voisins immédiats. |
| **Amplitude entre `3` et `6` joueurs** | `14,92 pts` | **`<= 5,5 pts`** | **`8,64 pts`** `[6,97 ; 10,30]` | Presque divisée par deux : `4J–6J` tiennent en `2,22 pts`, seul `3J` (`45,69 %`) décroche. |
| **Écart causal entre les `6` Peuples** | `4,63 pts` | **`<= 4,5 pts`** | **`6,34 pts`** | Porté par la vigueur des *Reptiles* (`+3,68 pts`) vs *Mammifères* (`-2,66`) et *Chamanes* (`-2,45`). |
| **Arrivée au Tour `7` & *Éveil de la Forêt*** | `100 % / 0,0 %` | **`85 %–97 %`** (`3 %–15 %` *Éveil*) | **`99,46 %`** (`0,54 %` *Éveil*) | *L'Éveil* monte déjà à `2,82 %` en course active ; les pouvoirs de *Parade* feront le reste. |
| **Part des arbres coupés aux Tours `5` à `7`** | `41,4 %` *(Acte 3)* | **`>= 48,0 %`** | **`34,31 %`** `[33,92 ; 34,60]` | L'attrition reste dégressive (`5,85 → 2,86`/t) faute de machines accumulées tôt sur la piste. |
| **Plancher Pré-Chantier des `3` déclencheurs** | `0,90` *(Sab.)* | **`>= 2,5` allumages/partie** | **`2,76`** *(`Furtivité` sans Reptiles)* | **Validé partout** (`3J–6J` et `±R/O/I`) : voie royale pour les `15` Gardiens à icône unique ! |
| **Équilibre des `7` orientations stratégiques** | `70,9 %` *(Sab.)* | **Max `<= 45 %` · `1re−2e <= 4,0 pts`** | **`36,68 %` · `3,23 pts`** | **Validé haut la main** : aucune stratégie dominante ni hégémonie du Sabotage. |

### Les `5` percées majeures confirmées dès ce tir à blanc

1. **Un allègement matériel de `-41 %` par rapport à `V8.1` (`403,96` gestes/partie)** : passer de `690` à **`404` gestes** (`57,8` par tour, `11,9` par joueur et par tour) place la **`V9.0`** nettement en dessous de l'objectif `<= 450`, avec un encombrement minimal sur les colonnes (`4` marqueurs au 99e centile), `0` Défenseur couché, `0` retour de défausse et **`0` interruption en plein combat** lors du passage unique `1 → 6` (les seuls choix de *La Piste des Gardiens* se règlent proprement après l'allumage, à raison de `1,33` choix par partie en moyenne).
2. **Une survie centrée à `52,55 %` sans aucun pouvoir Recto** : en retirant les tirages bonus aveugles tout en activant la grille « Haute Pression » des `6` colonnes évolutives et la présence persistante du *Patron* dès le Tour 1, le cœur à blanc retombe exactement dans **`[45 % ; 55 %]`** (contre `24,4 %` en `V8.1` et `75,4 %` en `V8.0`). L'espace vital attendu pour les `30` futures tuiles (`+18` à `+23 points` vers `70 %–76 %`) est désormais exactement en place.
3. **Les `3` déclencheurs de *La Piste des Gardiens* passent tous largement au-dessus du plancher `2,5`** : contrairement à l'icône *Sabotage* en `V8.1` qui tombait sous `0,9` allumage par partie, les **`3` déclencheurs V9 (`Parade` `8,37`, `Furtivité` `5,29`, `Entraide` `14,68`)** ne descendent jamais en dessous de **`2,76` allumages/partie** quelle que soit la composition de la table (`3` à `6` joueurs, avec ou sans *Reptiles*, *Oiseaux* ou *Insectes*).
4. **Disparition complète du monopole du Sabotage et renaissance de la pluralité stratégique** : alors qu'en `V8.1` forcer le Sabotage dominait sur `70,9 %` des sièges, en `V9.0` les **`3` premières voies se tiennent en un mouchoir de poche de `0,27 point`** (*Pièges & embuscade* `54,0 %`, *Parade & tenue de terrain* `53,8 %`, *Sabotage & refroidissement* `53,7 %`) et aucune orientation ne dépasse `36,7 %` de domination individuelle.
5. **Le Sabotage par Défenseur infiltré au sac s'impose comme pilier mécanique** : l'ablation dédiée prouve que retirer cette mécanique diminue la survie de `-3,96 points` tout en faisant chuter *Furtivité* de `5,29` à **`2,09`** allumages par partie (sous le plancher requis de `2,5`). Le coût temporel (perdre son `2e` Défenseur pendant plusieurs tours) assure une autorégulation naturelle parfaite sans plafonner artificiellement le jeu.

---

## 2. Ergonomie Physique, Dilemmes Natifs & Radiographie du *Patron*

### 2.1. Ventilation des gestes par Étape et dilemmes internes du Cœur (`0` faux dilemme)

Sur l'ensemble des `3 152` parties de la référence muette attentive (`403,96` gestes au total, soit **`3,61` gestes par décision** ; `3,73` sur l'ensemble des `19 306` parties), la dépense physique se répartit ainsi :
- **Étape 1 (Menace, dés, *Vigie*)** : **`77,4`** gestes/partie (`19,2 %`).
- **Étape 2 (Pose muette en `2` vagues définitives)** : **`65,2`** gestes/partie (`16,1 %`, économie nette grâce à la suppression des retournements de révision).
- **Étape 3 (Constructions à `2` Défenseurs)** : **`28,7`** gestes/partie (`7,1 %`).
- **Étape 4 (Engagement, passage `1 → 6` & retour groupé au sac)** : **`203,4`** gestes/partie (`50,4 %`, dont `14,02` manipulations spécifiques aux *Insectes* lorsqu'ils jouent).
- **Étape 5 (Accalmie, Ménage & bascule de la colonne la plus à gauche)** : **`29,2`** gestes/partie (`7,2 %`).

Tous les grands arbitrages natifs du Cœur vivent dans une zone décisionnelle saine (**aucun faux dilemme `> 90 %` sur les `6` arbitrages vérifiés**) :
- **Rêves à `2` places (*Dérive* à `1` pion vs *Étouffement* à `2` pions)** : **`77,0 %` en Dérive** (dont `6,4 %` de glissement à `2` pions sur colonne sans machine) contre **`23,0 %` en Étouffement** (horloge moyenne fin Tour 6 : `1,32` Rêve actif au rang `5,47` ; fin Tour 7 : `1,29` Rêve au rang `5,44`).
- **Oiseaux — Choix entre les `2` dés** : **`53,4 %` ancrage (`3, 4, 6`) / `46,6 %` marche (`1, 2, 5`)** (entropie maximale **`1,00`**), tout en adaptant leur **Vigie** activement dans **`71,8 %`** des tours (`78,5 %` sur un rayon allié, générant **`8,73`** poses alliées en *Ralliement* par partie).
- **Accalmie (Tours `2` à `5` quand Piège et Enracinement sont tous deux légaux)** : **`61,7 %` Piège / `38,3 %` Enracinement**, et sur l'ensemble des choix d'Accalmie (`191 628` décisions), l'infiltration Sabotage représente **`34,3 %`** des décisions (entropie **`0,84`**).
- **Ciblage du Sabotage (`53 364` décisions)** : **`57,2 %` Abatteuse / `42,8 %` Bulldozer** (entropie **`0,98`**).
- **Essaim des *Insectes* (`184 147` décisions)** : **`57,6 %` ponte sur parcelle adjacente / `20,4 %` sur le Nid défendu**, et **`36,1 %` de parades** avec leurs Insectes.
- **Mammifères — *Duel*** : **`70,7 %` conserver ou déplacer avec parcimonie** (`1,18` blocage par partie, seulement `0,09 %` de machines bloquées `>= 3` tours).

### 2.2. Pression du *Patron* dès le Tour 1, Saboteurs au sac, Pièges & *Marche arrière*

- ***Le Patron* dès le Tour 1** : tiré en moyenne **`1,79` fois par partie** à découvert dès l'Étape 1, il déclenche **`1,25` sanction de *Coupe rase*** et démonte **`0,80` tuile construite active** (`0,35` sur *La Piste des Gardiens*, `0,27` en *Fumée du cigare*, `0,17` *Nid*). À `4` joueurs avec *Insectes*, sa présence démonte `0,83` tuile par partie pour `52,8 %` de survie (contre `0,74` démontage et `50,8 %` sans *Insectes*).
- **Saboteurs au sac** : les joueurs s'infiltrent **`4,11` fois par partie**, pour **`3,52` pioches et résolutions effectives** (soit `86 %` de retour effectif avant la clôture, grâce au frein naturel posé en fin de Tour 6).
- ***Marche arrière* (`Esprits`)** : **`1,10` Altération résolue par partie avec les *Esprits***, dont `45,5 %` parées ou piégées, `51,8 %` perçant vers l'arrière et **`94,4 %` produisant un recul effectif vers la bordure**.
- **Pièges des *Reptiles*** : sur les tables comportant les *Reptiles*, les **`2` jetons Piège** sont posés **`2,41` fois**, déplacés **`0,22` fois** et se déclenchent **`2,17` fois par partie**.

---

## 3. Équilibre sur les `394` Assises, Peuples, Niveaux de Jeu & Chiralité

### 3.1. Échelle de compétence & postures collectives (`19 306` parties de base)

| Style de jeu collectif | Parties | Survie (arrêt réel) | Pire cinquième (`20 %`) | Fin Tour `7` | *Éveil de la Forêt* | *Sommeil* | Effondrement `0` arbre | Lecture |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| **Hasard légal** | `3 152` | **`40,18 %`** | `27,41 %` | `99,94 %` | `0,06 %` | `0,0 %` | `0,0 %` | Plancher mécanique sans aucune anticipation. |
| **Tactique locale myope** | `3 152` | **`44,91 %`** | `33,13 %` | `99,56 %` | `0,44 %` | `0,0 %` | `0,0 %` | Défend au coup par coup sans lire la table. |
| **Posture de préparation longue** | `3 152` | **`42,96 %`** | `28,77 %` | `100,0 %` | `0,00 %` | `0,0 %` | `0,0 %` | Sacrifie trop de terrain tôt sans textes de *Repousse* forts. |
| **Posture de course anticipée** | `3 152` | **`47,57 %`** | `34,64 %` | `97,18 %` | **`2,82 %`** | `0,0 %` | `0,0 %` | Prouve que *L'Éveil* existe déjà à blanc (`3,8 %` global en course, `0,0 %` en T1–T3). |
| **Table attentive muette (réf.)** | `3 152` | **`52,55 %`** | **`40,71 %`** | `99,46 %` | `0,54 %` | `0,0 %` | `0,0 %` | **`+8,14 pts`** `[7,13 ; 9,15]` au-dessus du jeu myope. |
| **Planificateur multi-tours** | `394` | **`54,47 %`** | **`41,56 %`** | `100,0 %` | `0,00 %` | `0,0 %` | `0,0 %` | **`+2,02 pts`** (`+1,31 pt` sur tables appariées) sans aucune faille exploitée. |
| **Plafond paravents ouverts** | `3 152` | **`64,27 %`** | **`51,96 %`** | `99,52 %` | `0,48 %` | `0,0 %` | `0,0 %` | **`+11,52 pts`** de marge de coopération silencieuse exploitable. |

### 3.2. Ventilation `3J–6J`, écart miroir (`197` paires) & profil des `6` Peuples

- **Par nombre de joueurs** :
  - **`3` joueurs (`40` assises)** : **`45,69 %`** `[44,03 ; 47,36]` — entre déjà dans la cible `[45 % ; 55 %]` ! (`2,19 %` d'*Éveil*).
  - **`4` joueurs (`90` assises)** : **`52,11 %`** `[51,24 ; 52,99]` (`0,56 %` d'*Éveil*).
  - **`5` joueurs (`144` assises)** : **`53,25 %`** `[52,68 ; 53,82]` (`0,26 %` d'*Éveil*).
  - **`6` joueurs (`120` assises)** : **`54,33 %`** `[53,93 ; 54,73]` (`0,31 %` d'*Éveil*).
  - **Pourquoi `8,64 pts` d'écart entre `3` et `6` joueurs ?** Entre `4`, `5` et `6` joueurs, l'écart n'est plus que de **`2,22 points`** ! Seul le jeu à `3` joueurs subit une tension supplémentaire liée au fait qu'une seule infiltration Sabotage au sac retire `33 %` de la force de pose du tour au lieu de `17 %` à `6` joueurs, tout en disposant de moins d'alliés pour activer les frontières et *Entraide*.
- **Dispersion & symétrie horaire/antihoraire (`197` paires)** : l'écart absolu moyen entre une assise et son image miroir atteint **`3,05 pts`** `[2,76 ; 3,33]` (maximum `8,71 pts` sur `N3-HIR` `45,08 %` vs `N3-HRI` `53,79 %`, et `8,24 pts` sur `N4-HEMI` / `N4-HIME` ou `N4-HIMO` / `N4-HOMI`). Les pires tables sans textes sont des trios sans *Reptiles* ni *Oiseaux* (`N3-HOM` `32,6 %`, `N3-HMO` `33,3 %`), tandis que les meilleures associent *Esprits*, *Insectes*, *Oiseaux* et *Reptiles* (`N4-EIOR` `60,8 %`, `N4-EORI` `60,5 %`).

| Peuple | Apport causal propre | Écart de son rayon vs table | Orientations viables (`/7`) | Bascule de fin à dés fixes | Levier individuel | Signature mécanique en `V9.0` |
| :--- | :---: | :---: | :---: | :---: | :---: | :--- |
| **Reptiles (`R`)** | **`+3,68 pts`** | **`+0,81` arbre (`+7,38 pts`)** | `1,97` | `3,9 %` | `+9,12 pts` | `2,41` poses / `2,17` déclenchements de Pièges répulsifs + `2e` rang à l'Accalmie. |
| **Insectes (`I`)** | **`+1,80 pt`** | **`+0,51` arbre (`+4,61 pts`)** | `1,92` | `5,9 %` | **`+10,05 pts`** | `100 %` d'éclosion active, `36,1 %` de parades Essaim, `29,4 %` de Nids enracinés. |
| **Oiseaux (`O`)** | **`+1,24 pt`** | `-0,46` arbre (`-4,14 pts`) | `1,95` | **`6,2 %`** | `+9,67 pts` | `2` dés (`1,00` d'entropie) & *Vigie* mobile (`8,73` ralliements alliés/partie). |
| **Esprits (`E`)** | **`-1,61 pt`** | `+0,34` arbre (`+3,06 pts`) | **`2,12`** | `5,2 %` | `+9,09 pts` | `1,10` *Marche arrière*/partie (`94,4 %` de reculs effectifs) ; frontière directe à valoriser. |
| **Chamanes (`H`)** | **`-2,45 pts`** | **`-0,93` arbre (`-8,48 pts`)** | **`2,05`** | `4,0 %` | `+7,15 pts` | Porteurs de Rêves aujourd'hui sans pouvoir Recto (`R1`, `R3..R6` en attente). |
| **Mammifères (`M`)** | **`-2,66 pts`** | `-0,27` arbre (`-2,44 pts`) | `1,85` | `1,4 %` | `+8,68 pts` | *Duel* restreint à l'entrée (`1,18` blocage/p) : premier candidat à des Gardiens forts (`G1/G3/G7/G8/G13`). |

---

## 4. Rythme des 7 Tours & Dossier Pré-*Chantier Tuiles*

### 4.1. Érosion des `7` Tours & Double Horizon

- **Courbe d'arbres coupés par tour (`T1` → `T7`)** : **`5,85` (`T1`) → `4,24` (`T2`) → `3,90` (`T3`) → `3,56` (`T4`) → `3,29` (`T5`) → `3,01` (`T6`) → `2,86` (`T7`)**, soit **`34,31 %`** des pertes concentrées sur les Tours `5` à `7` (sous les `>= 48 %` espérés, parce que les pertes totales diminuent au fur et à mesure que les parcelles se vident et que `3,5` Sabotages freinent les grosses colonnes). En fin de Tour `4`, déjà **`1,15` machine par partie** repose devant ou sur le *Dernier Rempart*.
- **Double Horizon sur fins anticipées (*Éveil de la Forêt*)** : lorsqu'une table décroche un *Éveil* avant le Tour `7` (`17` cas en référence attentive, `89` cas en posture de course), arrêter immédiatement protège en moyenne **`+4,12` arbres supplémentaires** (`+3,90` en posture de course, positif dans **`88,2 %`** à **`95,5 %`** des cas et jamais négatif), confirmant l'intérêt tactique réel d'aller chercher *L'Éveil* !

### 4.2. Matrice Pré-*Chantier Tuiles* : les `3` Déclencheurs de *La Piste des Gardiens* (`A >= 1`)

Toutes les strates éligibles dépassent le seuil minimal de **`2,5` allumages par partie** (plancher le plus bas : **`2,76`** allumages pour *Furtivité* sans *Reptiles*), autorisant sans restriction l'écriture des **`15` tuiles Gardien à déclencheur franc unique** :

| Strate de table (`A >= 1`) | Assises | Parties | **Parade** *(allumages / inclinaisons)* | **Furtivité** *(allumages / inclinaisons)* | **Entraide** *(allumages / inclinaisons)* |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **Ensemble global (`A >= 1`)** | `392` | `3 136` | **`8,37`** / `3,02` | **`5,29`** / `2,81` | **`14,68`** / `3,13` |
| **Tables `3` joueurs** | `38` | `304` | **`4,74`** / `1,41` | **`2,92`** / `1,42` | **`8,94`** / `2,34` |
| **Tables `4` joueurs** | `90` | `720` | **`7,26`** / `2,42` | **`4,06`** / `1,96` | **`11,93`** / `2,54` |
| **Tables `5` joueurs** | `144` | `1 152` | **`8,60`** / `3,12` | **`5,41`** / `2,90` | **`15,07`** / `3,16` |
| **Tables `6` joueurs** | `120` | `960` | **`10,09`** / `3,86` | **`6,81`** / `3,80` | **`18,10`** / `3,79` |
| **Avec *Reptiles*** / *Sans Reptiles* | `320` / `72` | `2 560` / `576` | **`8,49`** / **`7,83`** | **`5,86`** / **`2,76`** *(plancher)* | **`15,12`** / **`12,76`** |
| **Avec *Oiseaux*** / *Sans Oiseaux* | `320` / `72` | `2 560` / `576` | **`8,84`** / **`6,28`** | **`5,42`** / **`4,69`** | **`15,39`** / **`11,54`** |
| **Avec *Insectes*** / *Sans Insectes* | `318` / `74` | `2 544` / `592` | **`8,84`** / **`6,34`** | **`5,55`** / **`4,16`** | **`15,49`** / **`11,20`** |

*(Origine des `14,68` allumages d'*Entraide* : `7,43` sur co-constructions en Étape `3`, `6,87` sur doubles parades défensives et `0,31` sur Rêves à `2` Peuples.)*

### 4.3. Respiration naturelle des `30` emplacements neutres

- **Nids `M1..M5`** : bâtis dans **`100,0 %`** des parties ; enracinés entre `20,0 %` (`M2`) et `46,9 %` (`M4`), démontés par *Le Patron* entre `3,2 %` (`M1`) et `18,3 %` (`M2`).
- **Gardiens `G1..G15`** : très haute fluidité de construction pour `G3` (`99,7 %` bâti / `71,9 %` enraciné), `G8` (`99,7 %` / `72,9 %`), `G11` (`96,6 %` / `69,7 %`), `G14` (`96,6 %` / `51,0 %`), `G1` (`95,5 %` / `62,6 %`), `G5` (`95,2 %` / `41,5 %`), `G6` (`94,4 %` / `68,1 %`) et `G15` (`83,0 %` / `65,0 %`) ; taux plus modestes à blanc pour `G4` (`57,8 %` / `23,5 %`), `G2` (`65,7 %` / `11,0 %`), `G12` (`66,1 %` / `31,1 %`) et `G10` (`68,4 %` / `13,2 %`), offrant des points d'appui clairs pour rééquilibrer les *Mammifères* et les *Esprits*.
- **Rêves `R1..R10`** : construits dans `20,3 %` (`R2`) à `77,5 %` (`R1`, puis `R6` `61,2 %`, `R3` `60,1 %`, `R8` `51,5 %`, `R7` `51,2 %`), exposés aux démontages du *Patron* (`12,5 %` à `21,8 %` une fois bâtis) et quasi jamais enracinés à blanc (`0,0 %` à `0,2 %`) tant qu'aucun pouvoir Recto ne facilite la traversée jusqu'en colonne `1`.

---

## 5. Coordination Silencieuse sous Paravents & Agentivité des `7` Orientations

### 5.1. Entonnoir des `5` régimes sous paravents (`4 728` parties sur `394` assises)

| Régime d'information à table (même jeu tactique & mêmes tirages) | Survie moyenne | Pire cinquième (`20 %`) | Écart clé mesuré (`IC 95 %`) |
| :--- | :---: | :---: | :--- |
| **1. Cécité complète** *(sans lire ni alliés ni menaces adverses)* | **`45,44 %`** | `33,72 %` | Référence aveugle. |
| **2. Bulle fermée individuelle** | **`47,88 %`** | `34,77 %` | `+2,44 pts` en sécurisant son seul horizon. |
| **3. Autosuffisance + lecture du plateau public seul** | **`50,87 %`** | `38,52 %` | **`+5,43 pts`** vs cécité (`+2,99 pts` uniquement en évitant les collisions publiques). |
| **4. Coordination silencieuse complète `V9.0`** | **`52,33 %`** | **`39,85 %`** | **`+1,46 pt`** `[+0,80 ; +2,11]` de **signalisation silencieuse pure** (`+4,45 pts` vs bulle fermée). |
| **5. Paravents ouverts (transparence totale)** | **`63,83 %`** | `50,69 %` | Poids total des paravents **`+18,39 pts`** ; friction résiduelle du silence **`+11,50 pts`**. |

- **Ce que la `V9.0` a transformé** : `37,4 %` (`IC 95 % [34,4 % ; 40,3 %]`) de l'effet total des paravents est déjà résolu silencieusement sans un mot, grâce aux `2` vagues définitives et à la visibilité préalable du *Patron* dès l'Étape 1. Le signal silencieux pur est le plus fort à **`4` joueurs (`+2,60 pts`)**, à `6` joueurs (`+1,61 pt`), à `5` joueurs (`+1,53 pt`), et surtout en présence des **`Oiseaux` (`+1,89 pt`, `5,39 pts` de coordination globale)** grâce à la *Vigie*. À `3` joueurs en revanche (`-1,82 pt` de signalisation silencieuse pure, tout en gagnant `+3,94 pts` par lecture publique), la pose en `2` vagues sans révision demande un ajustement plus précis entre les `3` mains.

### 5.2. Palette instantanée & équilibre des `7` orientations stratégiques (`6 698` parties)

- **Palette instantanée (`18 489` décisions)** : **`1,42` famille d'intention crédible par décision** (`33,3 %` de vrais dilemmes à `2` familles viables ou plus, culminant à `49,9 %` à l'Étape `1`, `51,2 %` aux constructions et **`66,0 %` aux arbitrages d'Accalmie / Piste des Gardiens**, avec seulement **`2,6 %` de faux choix cosmétiques**).
- **Équilibre complet des `7` orientations à dés et partenaires identiques** :

| Orientation du joueur étudié | Survie | Taux de meilleure voie | Fin Tour `7` | *Éveil* | Part *Parade* / *Pièges* / *Sabotage* / *Insectes* / *Repousse* / *Rêves* |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **Pièges & embuscade** | **`54,0 %`** | `34,4 %` | `99,1 %` | `0,9 %` | `44,4 %` / `10,7 %` / `21,9 %` / `14,1 %` / `7,9 %` / `0,9 %` |
| **Parade & tenue de terrain** | **`53,8 %`** | **`36,7 %`** | `99,0 %` | `1,0 %` | `46,5 %` / `9,9 %` / `21,5 %` / `13,8 %` / `7,4 %` / `1,0 %` |
| **Sabotage & refroidissement** | **`53,7 %`** | `35,4 %` | `99,1 %` | `0,9 %` | `43,3 %` / `10,7 %` / `22,7 %` / `13,7 %` / `8,2 %` / `1,4 %` |
| **Témoin équilibré** | **`52,1 %`** | `26,3 %` | `99,2 %` | `0,8 %` | `46,9 %` / `10,1 %` / `19,9 %` / `13,8 %` / `7,7 %` / `1,4 %` |
| **Gardiens & Éveil** | **`51,6 %`** | `24,4 %` | `99,1 %` | `0,9 %` | `46,3 %` / `10,0 %` / `19,8 %` / `13,7 %` / `8,7 %` / `1,6 %` |
| **Rêves & Sommeil** | **`51,5 %`** | `21,2 %` | `99,2 %` | `0,8 %` | `46,5 %` / `10,6 %` / `20,2 %` / `13,9 %` / `7,4 %` / `1,4 %` |
| **Repousse & Essaim** | **`51,0 %`** | `19,3 %` | `99,4 %` | `0,6 %` | `45,6 %` / `10,6 %` / `19,6 %` / `13,9 %` / `8,8 %` / `1,6 %` |
| *Référence passive (sans anticipation)* | `51,3 %` | — | `99,6 %` | `0,4 %` | Levée de score par la maîtrise d'un seul joueur : **`+9,04 pts`** (`±0,60`). |

Les écarts entre voies s'aplanissent (**`3,23 pts` seulement entre la `1re` et la `2e` meilleure orientation d'un siège**, sous la cible `<= 4,0 pts`), **`26,4 %`** des sièges disposent déjà d'au moins `3` stratégies gagnantes simultanées avant même l'écriture des `30` tuiles, et aucune orientation ne dépasse **`36,7 %`**. La faible bascule de fin (`4,4 %`) s'explique uniquement par l'absence des textes de *Rêve* et de *Parade* en *Cœur à blanc*.

---

## 6. Résultats des `6` Sondes de Calibrage (§ 4.3) & Recommandation avant le *Chantier Tuiles*

Les `6` variantes du § 4.3 ont été testées **sur tirages strictement identiques** au témoin `V9.0` sur l'ensemble des `394` assises (`320` pour la sonde spécifique aux *Reptiles*) :

| Sonde testée | Variation isolée | Survie | Écart vs témoin `V9.0` (`IC 95 %`) | Part `T5–T7` | *Éveil* | Gestes / p | *Furtivité* |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **1. Départ avancé (`p = 3 / p = 4`)** | *Bulldozer* `p=3`, *Abatteuse* `p=4` | **`43,56 %`** | **`-9,47 pts`** `[-10,25 ; -8,69]` | `32,9 %` | `0,8 %` | `400,2` | `5,62` |
| **2. Départ reculé (`p = 1 / p = 2`)** | *Bulldozer* `p=1`, *Abatteuse* `p=2` | **`60,48 %`** | **`+7,44 pts`** `[+6,82 ; +8,07]` | **`38,7 %`** | `0,1 %` | `398,5` | `4,91` |
| **3. Grille allégée (`3` tactiques)** | *4 Incursions → 4 Pilonnages* | **`55,39 %`** | **`+2,36 pts`** `[+1,72 ; +3,01]` | `30,1 %` | `0,8 %` | `399,7` | `4,66` |
| **4. *Reptiles* à `3` Pièges** | `1` fondateur + `2` en réserve | **`54,50 %`** | **`+0,31 pt`** `[+0,11 ; +0,51]` | `33,1 %` | `0,6 %` | `417,9` | **`6,10`** |
| **5. Sans Sabotage au sac** | Retrait de l'infiltration en Accalmie | **`49,07 %`** | **`-3,96 pts`** `[-4,60 ; -3,33]` | `36,2 %` | `0,5 %` | `422,2` | **`2,09`** *(KO)* |
| **6. *Patron* sans *Coupe rase*** | Démontage maintenu seul | **`53,84 %`** | **`+0,81 pt`** `[+0,23 ; +1,39]` | `32,8 %` | `0,5 %` | `410,1` | `4,56` |

### Décision éditoriale recommandée selon la Grille § 5

1. **Ne touchez ni au placement de départ (`p = 2 / p = 3`), ni à la grille à `4` tactiques, ni à la *Coupe rase* du *Patron*, ni au Sabotage au sac :**
   - `52,55 %` tombe exactement au milieu de la fenêtre cible `[45 % ; 55 %]` ; le départ avancé `p=3 / p=4` ferait basculer sous `45 %` (`43,56 %`), le départ reculé `p=1 / p=2` propulserait à `60,48 %` en étouffant les *Éveils* (`0,1 %`), la grille à `3` tactiques ferait perdre `2,4` points de tension de fin de partie, et retirer le Sabotage au sac casserait immédiatement le plancher *Furtivité* (`2,09 < 2,5`).
2. **Seul arbitrage d'équilibrage conseillé dès maintenant (point 4 de la Grille § 5 — vigueur des *Reptiles* à `+3,68 pts`) :**
   - Les `3` Pièges de la Sonde 4 sont à proscrire absolument (les *Reptiles* dominent déjà l'équilibre entre Peuples avec `2` Pièges).
   - Comme la règle de poser/déplacer un Piège *Reptile* à l'Accalmie avec `1` seul Défenseur allié donne aux *Reptiles* **`+3,68 pts` (`> +2,5 pts`)** et explique une grande part de l'écart entre Peuples (`6,34 pts`) et de l'écart miroir (`3,05 pts`), vous avez deux options propres et compatibles avec le Cœur `V9` :
     - **Option A (resserrement Cœur dès maintenant, `0` matériel modifié)** : exiger **`2` Défenseurs survivants sur la parcelle** (comme un Enracinement classique) pour poser ou déplacer un Piège *hors* du rayon *Reptile* (tout en gardant `1` Défenseur sur son propre rayon *Reptile*).
     - **Option B (compensation directe par le *Chantier Tuiles*)** : geler le Cœur **`V9.0`** exactement tel quel aujourd'hui et compenser lors de l'écriture des `30` tuiles en dotant les *Mammifères* (`G1`, `G3`, `G7`, `G8`, `G13`, actuellement à `-2,66 pts`) et les *Chamanes* (`R1`, `R3` à `R6`, actuellement à `-2,45 pts`) de pouvoirs Recto légèrement plus généreux que ceux gouvernés par les *Reptiles* (`G2`, `G5`, `G9`, `G10`, `G14`).
3. **Feuille de route immédiate pour l'ouverture du *Chantier Tuiles* `V9` :**
   - **Priorité 1 (`15` Gardiens à déclencheur unique *Parade* / *Furtivité* / *Entraide*)** : privilégier des effets capables de sécuriser un tour complet sans Percée afin de hisser *L'Éveil de la Forêt* de `0,5 %` vers **`15 %–25 %`** et de faire grimper la tension et la prise de risque des Tours `5` à `7`.
   - **Priorité 2 (`10` Rêves `R1..R10`)** : inclure **`3` à `4` moteurs d'avancée/inhalation de Rêves** pour ouvrir la voie du *Sommeil du Patron* de `0,0 %` vers **`15 %–25 %`** et hisser les *Chamanes* au niveau des autres Peuples.
   - **Priorité 3 (soutien naturel aux tables `3` joueurs)** : calibrer `2`–`3` effets d'*Entraide* et d'*Éclosion* qui respirent particulièrement bien avec un faible effectif de table afin de resserrer l'écart `3J–6J` sous `<= 4,0 points`.
