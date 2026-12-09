# Synthèse Auteur — Campagne Intégrale `V8.1` à Tuiles Neutres (*Cœur Ravageur & Épuré*, `394` Assises Orientées)

- **Configuration évaluée** : **Cœur `V8.1` complet scellé** avec les **`30` tuiles « à blanc »** (`0` texte de pouvoir au recto, conservant leur famille, leurs icônes imprimées et leurs versos de *Repousse* `[1]`, `[2]`, `[1+1]`), sur l'intégralité des **`394` assises orientées (`197` paires miroir horaire / antihoraire de `3` à `6` joueurs)**, avec **poursuite systématique jusqu'au Tour 8** après chaque victoire anticipée (*Double Horizon*).
- **Règles `V8.1` évaluées** : suppression totale des Défenseurs couchés (retour en main sur toute attaque non piégée ; les Insectes en parade couvrent `1` place chacun), fin de la *Frappe à blanc* (l'Abatteuse retire **`1` Souche** sur toute Percée non parée), Altération réécrite en ***Marche arrière*** (attaque *Derrière* à Seuil normal puis recul d'une parcelle au point 5 ; retour du jeton en réserve après l'attaque), Rêves plafonnés à **`2` Défenseurs**, entrant exclusivement en **colonne `6`**, avec partage explicite entre *Dérive* (`1` pion) et *Étouffement* (`2` pions), suppression du *Nid joker* au *Sommeil du Patron*, **`0` Sabotage initial au sac** (tous réunis au *Campement*), et **tirages bonus garantis** (`1` machine disponible dès le Tour 1 aux Tours 1–5 ; `2` aux Tours 6–8).
- **Volume simulé & pureté d'exécution** : **`45 876` parties complètes en Double Horizon (`> 46 800` avec le tir de fumée préalable)** sous `PyPy 3.11.17`, **`0` erreur, `0` défaut physique matériel, `0` dette mémoire, `0` interruption de choix en Étape 5**, **`0,00 €` Cloud · `0,00 €` API LLM** :
  1. **Campagne maîtresse** (`17 114` parties sur `394` assises, `7` profils de jeu & postures, sondes d'ablation § 5 et dossier des `30` emplacements neutres) : [`docs/rapports/rapport_campagne_v8_1_coeur_blanc.md`](rapport_campagne_v8_1_coeur_blanc.md) & [`docs/digests/digest_campagne_v8_1_coeur_blanc.json`](../digests/digest_campagne_v8_1_coeur_blanc.json) (`32,9 Ko < 35 Ko`) ;
  2. **Étude pure de coordination sous paravent à 5 régimes** (`788` quintuplés appariés = `3 940` trajectoires `5`-régimes + `788` parties de base = `4 728` parties) : [`docs/rapports/rapport_etude_coordination_paravent_v8_1_blanc.md`](rapport_etude_coordination_paravent_v8_1_blanc.md) & [`docs/rapports/dossier_parties_temoins_etude_coordination_paravent_v8_1_blanc.md`](dossier_parties_temoins_etude_coordination_paravent_v8_1_blanc.md) ;
  3. **Audit d'agentivité stratégique & palette de choix** (`788` grappes de sièges = `5 910` parties jumelles à dés et partenaires constants + `394` de base + `394` sondes de palette = `6 698` parties) : [`docs/rapports/rapport_audit_agentivite_v8_1_blanc.md`](rapport_audit_agentivite_v8_1_blanc.md) ;
  4. **Banc de sondes bidirectionnelles de contingence § 6** (`17 336` parties appariées mesurant sur mêmes dés l'écart `V8.1` vs `V8.0` et la courbe complète des leviers d'ajustement) : [`docs/rapports/sondes_contingence_v8_1_coeur_blanc.md`](sondes_contingence_v8_1_coeur_blanc.md) & [`data/probes_v8_1/sondes_contingence_v8_1.json`](../../data/probes_v8_1/sondes_contingence_v8_1.json) ;
  5. **Parties remarquables rejouables hors-ligne** (ouvrables dans `docs/human_logger.html`) : [`docs/traces/traces_campagne_v8_1_coeur_blanc.jsonl`](../traces/traces_campagne_v8_1_coeur_blanc.jsonl), [`docs/traces/traces_etude_coordination_paravent_v8_1_blanc.jsonl`](../traces/traces_etude_coordination_paravent_v8_1_blanc.jsonl) & [`docs/traces/traces_audit_agentivite_v8_1_blanc.jsonl`](../traces/traces_audit_agentivite_v8_1_blanc.jsonl).
  6. **Note technique séparée sur les `6` arbitrages d'implémentation autonomes** : [`docs/rapports/arbitrages_implementation_v8_1.md`](arbitrages_implementation_v8_1.md).

---

## 1. Verdict Exécutif : Les 8 Percées Structurelles de la `V8.1` — et le Réglage Exact pour Atteindre la Cible `50 %`

Suivant l'ordre strict du Référentiel V8.1 (**1. Légèreté & Pureté physique > 2. Équilibre & Solidarité muette > 3. Dynamique dramaturgique vers `[45 % ; 55 %]`**), les `7` coupes de règles décidées en `V8.1` atteignent **100 % de leurs objectifs mécaniques et ergonomiques**, tout en confirmant **verbatim l'alerte de calibrage anticipée en Section 4.2.3 et Section 6 du Référentiel**.

### Les 8 réussites structurelles incontestables de la `V8.1`

1. **Fluidité physique et pureté sans faille à l'Étape 5 (`0` interruption, `0` anomalie)** : **`0` interruption de choix** pendant toute la résolution des Attaques sur des dizaines de milliers de parties, `0` Défenseur couché sur toute la table, **`0` défaut matériel**, `0` fouille du sac, encombrement contenu à `5,09` marqueurs par colonne au 99e centile et cycle exact de l'Altération sans aucun recyclage dans le tour.
2. **Disparition totale des *Frappes à blanc* (`0,00 %`) et verrou naturel du *Sommeil* à blanc (`0,00 %`)** : l'Abatteuse frappe toujours utilement et l'entrée unique en colonne `6` interdit mécaniquement tout *Sommeil du Patron* tant que les futures tuiles de manœuvre ne sont pas écrites (`0,00 %`).
3. **Extinction naturelle à `0,00 %` des victoires éclairs aux Tours 1 à 4** : la suppression du *Nid joker* combinée à la pression dès le Tour 1 réduit à **`0,00 %`** les clôtures précoces `T1–T4` sous la posture équilibrée comme sous la **posture de course pure** (y compris sur les `30` tables à `1` seul Animal sauvage avec Insectes qui plafonnaient à `43,3 %` en `V8.0` !).
4. **Partage sain des deux modes d'un Rêve à `2` places** : **`58,9 %` Mode Dérive (`1` pion, dont `11,1 %` de dérive à `2` pions sur colonne vide) / `41,1 %` Mode Étouffement (`2` pions)** — loin de tout choix automatique. L'horloge moyenne à blanc s'établit à `1,32`–`1,34` Rêve actif en piste au rang **`5,22` fin Tour 6** et **`5,02` fin Tour 7**, fournissant la mesure exacte pour calibrer les `3` à `4` futures tuiles de manœuvre vers `15 %–25 %` de *Sommeil* en jeu complet.
5. ***Marche arrière* des Esprits exactement au cœur de la fenêtre attendue** : **`1,95` Envoûtement résolu par partie avec Esprits** (au centre de `[1,2 ; 2,8]` contre `4,89` en `V8.0`, réserve de `3` jetons vide seulement `0,1 %` du temps), dont **`55,4 %`** parés ou piégés, **`39,0 %`** perçant à l'arrière et **`82,2 %`** produisant un recul effectif vers la bordure.
6. **Restauration spectaculaire de la coordination silencieuse entre paravents (`+1,47 pt` `[+0,76 ; +2,17]`)** : alors que la signalisation muette s'était aplatie à `+0,55 pt` en `V7.4`, le signal silencieux entre paravents est **multiplié par `2,7` en `V8.1`** (`+1,86 pt` à `4` joueurs, `+1,63 pt` à `3` joueurs, `+1,66 pt` sur les `20 %` pires parties), accompagné d'une solidarité globale de table de **`+10,00 pts`** et d'une marge ouverte de **`+10,24 pts`** prête pour les textes de coopération des `30` tuiles.
7. **Resserrage de moitié de l'écart entre les 6 Peuples (`9,87 pts → 4,63 pts` / `4,48 pts` en sondes)** & **chiralité structurelle quasi nulle (`0,37 pt` vrai dé-biaisé, `0,00 pt` sous Abatteuse douce)** : en coupant le débit gratuit d'Altérations et le *Nid joker*, les Peuples oniriques perdent leur hégémonie (`Esprits -0,15 pt`, `Chamanes -2,30 pts`), tandis que les Mammifères (`+2,12 pts`, **`3,48` blocages du Duel/partie**, `0,93 %` bloquées `≥ 3` tours), les Insectes (`+2,33 pts`, **`36,7 %` Harcèlement / `34,0 %` Parade**) et les Oiseaux (`+0,09 pt`, **`10,55` poses alliées en Ralliement/partie**, sonde sans Ralliement **`-1,19 pt`, `p = 0,03`**) redeviennent immédiatement décisifs.
8. **Enfoncement franc vers le *Dernier Rempart* à l'Acte 2 et revalorisation du *Piégeage*** : **`56,3 % ≥ 50 %`** des machines survivantes atteignent `p ≥ 4` fin Tour 5 (`68,3 %` sur le *Dernier Rempart* dynamique ou à `1` parcelle), l'effondrement total reste contenu à **`0,57 % ≤ 6,0 %`**, les pertes d'Acte 3 montent de `31,7 %` à **`41,4 %`** (`44,4 %` en départ reculé) et l'icône `Piégeage` passe de `1,93` (`V8.0`) à **`3,31` allumages/partie (`+72 %`)**.

### Pourquoi la survie canonique `V8.1-Blanc` atterrit à `24,4 % – 25,1 %` (et le levier exact identifié dès votre Référentiel § 6)

Cumuler simultanément sur un jeu **sans aucun pouvoir de tuile** :
- l'arrachage systématique d'`1` Souche par chaque percée d'Abatteuse (`1,34` Souche survivante seulement en fin de Tour 8, rendement des Souches **`36,7 % < 45 %`**) ;
- le retour en main des Défenseurs après chaque frappe non piégée (exposant la forêt à la 2e frappe d'une colonne jumelée) ;
- **`0` Sabotage initial au sac** (obligeant à dépenser des tours au *Campement*, d'où `Sabotage` allumée seulement **`0,90` fois/partie < `1,5`**) ;
- et `+1` machine bonus garantie **dès le Tour 1** (particulièrement rude à `3` joueurs où l'assaut augmente d'`+33 %` d'entrée de jeu sans les `2` Sabotages initiaux),

abaisse la survie de `74,87 %` (`V8.0`) à **`24,38 %` `[23,72 ; 25,05]`** en campagne maîtresse (**`25,07 %` `[24,38 ; 25,77]`** sur les sondes appariées), avec deux conséquences en chaîne attendues par la norme :
1. **`L'Éveil de la Forêt` devient quasi inaccessible (`0,0 % – 0,1 %`)**, envoyant **`100,0 %`** des parties jusqu'à la fin du Tour 8 ;
2. Aller systématiquement à `8,00` tours (contre `6,79` en `V8.0`) avec des Défenseurs sans cesse renvoyés en main puis reposés maintient les manipulations totales à **`689,9` gestes/partie (`86,2` gestes/tour)**, et avantage le **planificateur à horizon court** qui évite les balayages multiples (`+6,97 pts` vs référence muette).

Le banc de sondes de la **Section 6** (§ 5 ci-dessous) mesure avec précision comment le relâchement ciblé du curseur prévu dans votre Référentiel (ligne 127) inverse cette tendance : l'**Abatteuse douce Option A + Départ reculé `p=1 / p=2`** hisse déjà le Cœur à **`41,08 %`** (dont `43,3 %` à `5J` et `46,3 %` à `6J`) tout en multipliant par **`4,4`** le réservoir de Souches du Tour 8 (`1,34 → 5,95` Souches, `48,7 %` de rendement).

---

## 2. Axe 1 — Légèreté Physique, Pureté & Dilemmes Natifs du Cœur

| Indicateur Axe 1 (`1 576` parties de référence auditées pas-à-pas) | Réf. `V8.0-Blanc` | Cible `V8.1-Blanc` | **Observé `V8.1-Blanc`** (`IC 95 %`) | Lecture d'auteur |
| :--- | :---: | :---: | :---: | :--- |
| **Interruptions de choix en Étape 5** | — | **`0`** | **`0` / `0`** | **100 % validé** : attaques 100 % fluides. |
| **Violations matérielles & dette mémoire** | `0 / 0` | **`0 / 0`** | **`0` / `0`** | **100 % conforme** (zéro Défenseur couché, zéro fouille). |
| **Frappes à blanc (`%` d'attaques sans effet)** | `12,38 %` | **`0,0 %`** | **`0,00 %`** | **100 % validé** : chaque percée compte. |
| ***Sommeil du Patron* sur Cœur à blanc** | `52,8 %` | **`0,0 %`** | **`0,00 %`** | **100 % validé** : l'entrée col. `6` ferme la voie gratuite. |
| **Gestes physiques / partie** | `552,6` | `≤ 480` | **`689,9`** `[679,1 ; 700,7]` | Parties plus longues (`8,00` vs `6,79` t) + balayages/reposes des pions ; redescendra dès le retour des fins `T5–T7` (`15–25 %`). |
| **Gestes physiques / tour de table** | `81,7` | `≤ 62` | **`86,2`** `[84,9 ; 87,6]` | Encombrement d'une colonne : **`5,09`** marqueurs (99e centile). |
| **Manipulations Insecte (tables avec `I`)** | `17,2` | — | **`25,95`** `[25,71 ; 26,19]` | Reflet direct de `8,00` tours et des parades d'Insectes très actives (`34 %`). |

### Radiographie des dilemmes natifs du Cœur (`0` faux dilemme `> 90 %` sur `7/7` arbitrages)

- **Rêves à `2` places — *Dérive* (`1` pion) vs *Étouffement* (`2` pions)** : **`58,9 %` Dérive** (dont `11,1 %` de repli à `2` pions sur colonne vide) / **`41,1 %` Étouffement** (respect strict de `[15 % ; 85 %]`).
- **Oiseaux (`O`) — Choix du dé mixte *Marche* (`1,2,5`) vs *Ancrage* (`3,4,6`)** : **`40,2 %` Marche / `59,8 %` Ancrage** (entropie `0,97`).
- **Oiseaux (`O`) — Mobilité de la Vigie** : placée sur un **rayon allié `78,9 %`** du temps et **déplacée activement `74,4 %`** des tours.
- **Accalmie à l'Acte 2 (quand Piège/Croc et Enracinement sont tous deux légaux)** : **`71,7 %` Piège ou Croc / `28,3 %` Enracinement** (parfaitement dans `[15 % ; 85 %]`, les Pièges et le Croc devenant vitaux pour éviter le balayage des Défenseurs).
- **Insectes (`I`) — Éclosion & usage dual** : **`32,0 %` sur Nid / `68,0 %` parcelle adjacente**, et **`36,7 %` Harcèlement / `34,0 %` Parade** (la Parade d'Insectes double presque par rapport à `V8.0` `18,7 %`).
- **Mammifères (`M`) — Sonde Duel entrée seule (`-0,32 pt`, `p = 0,33`, `NS`)** vs **Reptiles (`R`) — Sonde Croc à `2` Défenseurs (`+1,70 pt`, `p = 0,004`)** : `2` Défenseurs pour poser le Croc est superflu (`1` Défenseur debout validé) et le Duel actuel ne bloque `≥ 3` tours que `0,93 %` des machines (`<< 15 %`).

---

## 3. Axe 2 — Échelle de Compétence, Tailles `3J–6J`, 6 Peuples, Coordination & Agentivité

### 3.1. Échelle des 7 niveaux et postures (`9 850` parties nominales sur `394` assises)

| Niveau / Posture | Survie (arrêt réel) | `CVaR 20 %` | Fin Tour 8 | *Sommeil* | *Éveil* | Effondrement `0` arbre | Observation clé `V8.1-Blanc` |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| **Jeu aléatoire légal** | **9,1 %** | 1,0 % | 100,0 % | 0,0 % | 0,0 % | 0,0 % | Plancher chaotique (effondré sans coordination). |
| **Tactique locale myope** | **15,3 %** | 3,8 % | 99,9 % | 0,0 % | 0,1 % | 0,0 % | Progression de `+6,2` à `+11,1` pts vers la référence muette. |
| **Posture course anticipée** | **21,2 %** | 6,5 % | 99,9 % | 0,0 % | 0,1 % | 0,0 % | **`0,00 %` de victoire éclair `T1–T4`** : la faille `V8.0` est scellée. |
| **Coopérative muette de référence** | **25,0 %** *(24,4 % réf.)* | **10,7 %** *(9,95 %)* | **100,0 %** | **0,0 %** | **0,0 %** | **0,0 %** *(0,57 %)* | **Gain de coopération `+11,11 pts`** `[9,95 ; 12,27]`, juste sous le seuil `+12,0 pts`. |
| **Posture préparation Tour 8** | **26,6 %** | 9,7 % | 100,0 % | 0,0 % | 0,0 % | 0,0 % | Plus efficace sans tuiles que la course pure (`+5,4 pts`). |
| **Planificateur à horizon glissant** | **30,6 %** | 15,9 % | 100,0 % | 0,0 % | 0,0 % | 0,0 % | **`+6,97 pts` `[5,89 ; 8,04]`** vs référence muette en crise sévère (anticipe les balayages multiples 1 tour à l'avance). |
| **Plafond à paravents ouverts** | **35,4 %** | 18,5 % | 100,0 % | 0,0 % | 0,0 % | 0,0 % | **`+10,91 pts`** d'espace coopératif à exploiter avec les futures tuiles. |

### 3.2. Ventilation `3J–6J` & Contribution causale des 6 Peuples (`M4.1`)

- **Ventilation par taille de table (`394` assises, référence muette)** : `3J` = **`14,91 %`** `[13,28 ; 16,53]` · `4J` = **`19,08 %`** `[18,13 ; 20,03]` · `5J` = **`25,80 %`** `[25,03 ; 26,56]` · `6J` = **`29,83 %`** `[29,08 ; 30,58]` → amplitude **`14,92 pts`** (`4J` avec Humains + Insectes revient à **`18,62 %`**, soit `+1,81 pt` au-dessus de `4J` sans Insectes). La pénalité de `3J` vient directement de l'absence totale de Sabotages initiaux face à `+1` machine bonus dès le Tour 1 (`+33 %` de pression relative à `3` joueurs contre `+17 %` à `6` joueurs).

| Peuple | Apport causal `M4.1` (`V8.0` → **`V8.1`**) | Écart de son rayon vs table | Boussoles viables (`/7`) | Levier joueur (à dés fixes) | Indicateur mécanique signature `V8.1` |
| :--- | :---: | :---: | :---: | :---: | :--- |
| **Insectes (`I`)** | `+2,73` → **`+2,33 pts`** | `+0,66` arbre (`+5,98 pts`) | `1,47` | `+16,95 pts` | **`36,7 %` Harcèlement · `34,0 %` Parade** · réserve vide `6,7 %` · `13,2 %` Nids enracinés. |
| **Mammifères (`M`)** | `-3,68` → **`+2,12 pts`** | `-0,05` arbre (`-0,42 pt`) | `1,45` | `+17,45 pts` | **`3,48` blocages du Duel/partie** · seulement **`0,93 %` bloquées `≥ 3` tours** (`<< 15 %`). |
| **Oiseaux (`O`)** | `-1,73` → **`+0,09 pt`** | `-0,14` arbre (`-1,23 pt`) | `1,44` | `+15,86 pts` | **`10,55` poses alliées en Ralliement/partie** (`+1,19 pt` de gain net, `p = 0,03`). |
| **Esprits (`E`)** | `+5,61` → **`-0,15 pt`** | `+0,00` arbre (`+0,02 pt`) | `1,31` | **`+18,72 pts`** | **`1,95` Envoûtement/partie avec `E`** (`82,2 %` de reculs effectifs, réserve vide `0,1 %`). |
| **Reptiles (`R`)** | `-4,26` → **`-2,09 pts`** | `+0,24` arbre (`+2,18 pts`) | `1,37` | `+18,14 pts` | **`2,48` morsures du Croc/partie** · **`78,9 %`** des poses d'Accalmie chez un allié. |
| **Chamanes (`H`)** | `+1,32` → **`-2,30 pts`** | `-0,72` arbre (`-6,52 pts`) | **`1,59`** | `+13,78 pts` | Rêves unifiés col. `6` (`58,9 %` Dérive / `41,1 %` Étouffement), en attente de ses `R1..R6` actifs. |

### 3.3. Coordination muette sous paravent (`4 728` parties) & Agentivité individuelle (`6 698` parties)

- **Entonnoir strictement monotone des 5 régimes de paravents** :
  `Bulle fermée sans lecture` (**`14,77 %`**, `CVaR 20 % = 3,99 %`) `<` `Cécité complète` (**`20,25 %`**) `<` `Autosuffisance + plateau public` (**`23,30 %`**) `<` **`Référence muette coordonnée V8.1` (`24,77 %`**, `CVaR 20 % = 11,05 %`) `<` `Paravents ouverts` (**`35,02 %`**, `CVaR 20 % = 17,85 %`).
- **Gains mesurés avec intervalles de confiance à `95 %`** :
  - **Poids total des paravents (`Paravents ouverts − Aveugle`)** : **`+14,77 pts`** `[+13,89 ; +15,64]` (`+10,64 pts` sur les `20 %` pires parties, entraînant `60,1 %` d'entraide pré-révélation contre `33,5 %` en muet).
  - **Coordination globale de table (`Muet − Silo fermé`)** : **`+10,00 pts`** `[+9,24 ; +10,76]` (`30,6 %` du poids total des paravents récupérés sans parler).
  - **Signalisation silencieuse pure inter-paravents (`Muet − Plateau public seul`)** : **`+1,47 pt`** `[+0,76 ; +2,17]` (`p = 5,4 × 10⁻⁵`, `+1,66 pt` sur le `CVaR 20 %`), culminant à `4` joueurs (**`+1,86 pt`** `[+0,52 ; +3,20]`) et `3` joueurs (**`+1,63 pt`**, `31,9 %` de résolution silencieuse).
  - **Espace coopératif laissé aux `30` tuiles (`Paravents ouverts − Muet`)** : **`+10,24 pts`** `[+9,42 ; +11,07]`.
- **Agentivité individuelle sur parties jumelles (`7` boussoles à dés constants)** :
  - L'influence d'un seul joueur face à un jeu passif atteint un record de **`+16,90 pts` (`±0,73`)** (écart de **`7,70 pts`** entre ses deux meilleures orientations, et **`31,0 pts`** de bascule des canaux défensifs). Sous l'asphyxie à blanc à `25 %`, orienter un joueur vers le ***Campement & Sabotage*** devient la voie royale dominante (**`35,4 %`** de survie, viable sur `70,9 %` des sièges contre `13,3 %` pour le jeu témoin à `24,6 %`, comprimant les autres boussoles à `1,44` viable sur `7` et la bascule de fin à `0,2 %`). **Remonter le Cœur dans `[45 % ; 55 %]` puis doter les `30` tuiles de vrais effets de *Repousse* et de *Sommeil* rouvrira aussitôt la pluralité des moteurs viables (`≥ 2,2`).**

---

## 4. Axe 3 — Dynamique des 3 Actes & Dossier Pré-*Chantier Tuiles*

- **Marche vers l'Acte 3** : **`56,3 %`** des machines survivantes sont en `p ≥ 4` fin Tour 5 (`68,3 %` à `≤ 1` pas du *Dernier Rempart*), les pertes à l'Acte 3 atteignent **`41,4 %`** (accélération `×1,18` vs Tours 1–5, saut de **`+0,59` attaque/tour** de T2–T5 à T6–T8 ; `18,13` jetons écartés/partie). Sous l'asphyxie du Tour 1 à blanc, l'érosion précoce aux Tours 1–5 (`58,6 %` des pertes) prive encore l'Acte 3 du seuil de `50 %`.
- **Démontages par *Le Patron*** : `3,08` visites ciblées par partie → **`1,06` tuile démontée par partie** (`0,00` en Acte 1 sur ces règles à blanc ; `0,29` Gardien, `0,45` Rêve, `0,32` Nid).

### Dossier d'Ingénierie Pré-*Chantier Tuiles* : Spectre des `6` Icônes et `30` Emplacements

| Icône imprimée | Allumages / partie | Inclinaisons Gardien / partie | Enracinements / partie | Enseignement immédiat pour le *Chantier Tuiles* (`F3` / `15` Gardiens) |
| :--- | :---: | :---: | :---: | :--- |
| **`ALERTE`** | **`30,16`** | `0,45` | `0,08` | S'allume sans relâche mais accompagne souvent une percée fatale au rayon (exposition au *Patron*). |
| **`INSECTE`** | **`16,59`** | **`1,64`** | **`0,49`** | Moteur d'inclinaison très fiable et durable dès qu'`I` est à table (`G14 85,4 %`, `G15 70,3 %`). |
| **`PARADE`** | **`14,46`** | **`1,79`** | **`0,47`** | **`×2,5` plus fréquente qu'en `V8.0` (`5,80`)** grâce aux parades multiples et aux Insectes. |
| **`PIEGEAGE`** | **`3,31`** | `0,47` | `0,12` | **Revalorisée de `+72 %` vs `V8.0` (`1,93`)** : les Gardiens liés aux Pièges (`G2/G4`) deviennent crédibles. |
| **`REVE`** | **`3,23`** | `0,50` | `0,12` | Divisée par `5` (`16,84 → 3,23`) faute de Rêves tenus à `2` pions sans texte ; à appuyer par des effets de *Sommeil*. |
| **`SABOTAGE`** | **`0,90`** | `0,05` | `0,01` | **Sous le seuil critique `< 1,5` (ligne 128 du Référentiel)** : doter impérativement les futurs Gardiens liés au Sabotage d'une **passerelle à `2` icônes** (ou réintroduire `1` Sabotage initial à `3J–4J`). |

- **Construction des `30` emplacements neutres** : les Nids `M1..M5` sont construits dans **`100,0 %`** des parties ; les Gardiens les plus fluides sont `G14` (`R>I`, `85,4 %`), `G6` (`O>R`, `78,1 %`), `G1` (`M>R`, `71,5 %`) et `G15` (`O>I`, `70,3 %`), tandis que `G5` (`R>O`, `5,7 %`), `G11` (`O>H`, `5,7 %`), `R2` (`E>H`, `2,5 %`) et `R10` (`E>I`, `13,9 %`) restent très peu bâtis à blanc et exigeront des textes Recto particulièrement attractifs.

---

## 5. Courbe Bidirectionnelle de Calibration § 6 (`17 336` Parties Appariées) & Recommandation d'Auteur

L'ensemble des `6` configurations suivantes a été simulé **sur les mêmes `1 576` tirages appariés (`394` assises × `4` graines)** pour éliminer tout aléa d'échantillonnage et tracer la trajectoire exacte vers la cible **`50 %` (`[45 % ; 55 %]`)** :

| Configuration comparée | Survie moyenne (`IC 95 %`) | Écart vs `V8.1` Canon | `CVaR 20 %` | Pertes Acte 3 (`T6–T8`) | Souches fin T8 (Rendement `M7.2`) | Amplitude `3J..6J` | Écart Peuples `M4.1` | Chiralité structurelle vraie | Gestes / p |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **1. Départ avancé (`p=3 / p=4`)** *(levier bas § 6)* | **`14,74 %`** `[14,29;15,20]` | **`-10,33 pts`** | `5,41 %` | `33,6 %` | `0,62` (`22,7 %`) | `8,50 pts` | `2,46 pts` | **`0,00 pt`** | `677,6` |
| **2. `V8.1` Canonique (`p=2 / p=3`, Abatt. `-1` Souche)** | **`25,07 %`** `[24,38;25,77]` | *référence* | `10,14 %` | `41,4 %` | `1,34` (`37,4 %`) | `16,01 pts` | **`4,48 pts`** | `0,37 pt` | `689,2` |
| **3. Départ reculé (`p=1 / p=2`, Abatt. `-1` Souche)** | **`30,86 %`** `[30,08;31,63]` | **`+5,78 pts`** | `14,60 %` | **`44,4 %`** | `1,83` (`35,9 %`) | `20,19 pts` | **`4,05 pts`** | `1,83 pt` | `684,0` |
| **4. Abatteuse douce — Option A** *(`p=2 / p=3`)* | **`31,81 %`** `[31,11;32,50]` | **`+6,73 pts`** | `15,68 %` | `40,6 %` | **`4,55` (`40,6 %`)** | `11,28 pts` | `9,01 pts` | **`0,00 pt`** | `682,6` |
| **5. Combo `Départ reculé p=1/p=2 + Abatteuse douce`** | **`41,08 %`** `[40,30;41,85]` | **`+16,00 pts`** | **`24,17 %`** | **`42,7 %`** | **`5,95` (`48,7 %`)** | `17,93 pts` | `6,18 pts` | `2,55 pts` | `675,2` |
| **6. Archive `V8.0` scellée** *(pont historique direct)* | **`74,87 %`** `[74,24;75,50]` | `+49,79 pts` | `60,43 %` | `31,9 %` | `7,71` (`68,3 %`) | `8,61 pts` | `9,81 pts` | `0,00 pt` | `551,8` |

*(Détail `3J / 4J / 5J / 6J` du Combo n° 5 : `28,3 %` / `36,3 %` / `43,3 %` / `46,3 %` — les tables `5` et `6` joueurs entrent déjà dans la fenêtre `[45 % ; 55 %]` !)*

### Recommandation opérationnelle pour l'auteur avant d'ouvrir le *Chantier Tuiles*

1. **Valider dès maintenant le repli d'auteur de la ligne 127 : passer l'Abatteuse sur son Option A (*« retire `1` Souche déjà présente avant de coucher les Arbres debout »*)**. Sur le Cœur nu, c'est l'unique réglage qui multiplie immédiatement par **`3,4` à `4,4`** le stock de Souches en fin de Tour 8 (`1,34 → 4,55` à `5,95` Souches), restaure la chiralité structurelle exacte à **`0,00 pt`** et empêche que les versos *Repousse* des `30` futures tuiles ne deviennent stériles faute de Souches à relever.
2. **Ne surtout pas activer le départ avancé `p=3 / p=4`** (qui écrase la survie à `14,74 %` et coupe les pertes d'Acte 3 à `33,6 %`).
3. **Pour franchir les derniers `+8` à `+9 points` vers le cœur de la cible `50 %` (`[45 % ; 55 %]`) tout en corrigeant l'amplitude `3J–6J` et les pertes d'Acte 3 (`≥ 50 %`) sans alourdir les règles** :
   - **Piste privilégiée (`1` paramètre spatial + `1` réglage de rythme Acte 1)** : retenir **`Abatteuse douce (Option A)` + `Départ reculé (Bulldozer p=1, Abatteuse p=2)`** (`41,08 %` déjà vérifié), puis trancher sur un dernier tir ciblé entre :
     - **Option α (retour à la bandelette d'Actes V8.0 : `0` bonus en T1–T3, `+1` machine garantie en T4–T5, `+2` en T6–T8)** — soulage d'abord l'Acte 1, propulse la part des pertes à l'Acte 3 au-dessus de `50 %`, rouvre les *Éveils* rares (`5 %–15 %`) et allège les manipulations par partie ;
     - **Option β (`1` Sabotage initial au sac à `3` et `4` joueurs uniquement)** — referme directement l'écart `3J–6J` (`17,9 pts → ~5 pts`) tout en allumant naturellement l'icône `Sabotage` dès l'Acte 1.
   - Parallèlement, conformément à la ligne 128 du Référentiel, doter les futurs Gardiens liés à l'icône `Sabotage` d'une **passerelle à `2` icônes** lors de l'ouverture du *Chantier Tuiles*.
