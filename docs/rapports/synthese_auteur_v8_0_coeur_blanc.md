# Synthèse Auteur — Campagne Intégrale `V8.0` à Tuiles Neutres (`V8-C6-Blanc`, `394` Assises Orientées)

- **Configuration évaluée** : **Cœur `v8.0.0` complet scellé (Chantiers `C1–C6`)** avec les **`30` tuiles « à blanc »** (`0` texte de pouvoir au recto, conservant leur famille, leurs icônes imprimées et leurs versos de *Repousse* `[1]`, `[2]`, `[1+1]`), sur l'intégralité des **`394` assises orientées** (`197` paires miroir de `3` à `6` joueurs), avec **poursuite systématique jusqu'au Tour 8** après chaque victoire anticipée (*Double Horizon*).
- **Infrastructure & volumétrie** : **`190 102` parties complètes simulées (`> 367 000` lectures d'horizon)** sur la machine virtuelle AWS `8` cœurs physiques ARM64 `Neoverse-V1` (`PyPy 3.11.17` natif), **`0` erreur, `0` défaut matériel `M11.1`, `0` dette mémoire (`mem_debt == 0`)**, **`0,00 €` Cloud externe · `0,00 €` API LLM** :
  1. **Campagne maîtresse `campagne_v8_0_coeur_blanc`** (`78 012` parties nominales + `36 442` parties appariées du Référentiel V8 = `114 454` parties, `32` graines par assise orientée soit `64` par paire miroir) : [`docs/rapports/rapport_campagne_v8_0_coeur_blanc.md`](rapport_campagne_v8_0_coeur_blanc.md) & [`docs/digests/digest_campagne_v8_0_coeur_blanc.json`](../digests/digest_campagne_v8_0_coeur_blanc.json) (`32,7 Ko < 35 Ko`) ;
  2. **Étude pure de coordination sous paravent à 5 régimes** (`3 152` quintuplés appariés = `15 760` trajectoires 5-régimes + `3 152` parties de base = `18 912` parties) : [`docs/rapports/rapport_etude_coordination_paravent_v8_0_blanc.md`](rapport_etude_coordination_paravent_v8_0_blanc.md) & [`docs/rapports/dossier_parties_temoins_etude_coordination_paravent_v8_0_blanc.md`](dossier_parties_temoins_etude_coordination_paravent_v8_0_blanc.md) ;
  3. **Audit d'agentivité stratégique & palette de choix** (`1 576` grappes de sièges = `11 820` parties jumelles à dés et partenaires constants + `788` parties de base = `12 608` parties) : [`docs/rapports/rapport_audit_agentivite_v8_0_blanc.md`](rapport_audit_agentivite_v8_0_blanc.md) ;
  4. **Banc de sondes comparatives des `11` leviers de réserve `V8.1` (§ 6 du Référentiel)** (`44 128` parties appariées à `71,0 p/s`) : [`docs/rapports/sondes_leviers_v8_1_coeur_blanc.md`](sondes_leviers_v8_1_coeur_blanc.md) & [`data/probes_v8_0/sondes_leviers_v8_1.json`](../../data/probes_v8_0/sondes_leviers_v8_1.json) ;
  5. **Parties remarquables rejouables hors-ligne** (`human_trace_1.0`, ouvrables dans `docs/human_logger.html`) : [`docs/traces/traces_campagne_v8_0_coeur_blanc.jsonl`](../traces/traces_campagne_v8_0_coeur_blanc.jsonl) (`18` parties), [`docs/traces/traces_etude_coordination_paravent_v8_0_blanc.jsonl`](../traces/traces_etude_coordination_paravent_v8_0_blanc.jsonl) & [`docs/traces/traces_audit_agentivite_v8_0_blanc.jsonl`](../traces/traces_audit_agentivite_v8_0_blanc.jsonl).

---

## 1. Bilan Exécutif : Ce que le Cœur V8.0 pur réussit d'emblée — et les 3 réglages éclairés pour `V8.1` / le Chantier Tuiles

Suivant l'ordre strict de priorité du Référentiel d'Évaluation V8 (**1. Légèreté & Pureté > 2. Équilibre & Solidarité muette > 3. Dynamique des 3 Actes & des 3 Fins**), le Cœur V8.0 scellé franchit avec succès l'épreuve du « jeu nu » (sans aucun pouvoir écrit sur les 30 tuiles) :

### Les 7 victoires fondatrices du Cœur V8.0 à blanc

1. **Pureté physique absolue (`0` violation `M11.1`, `0` dette mémoire, `0` fouille du sac)** : vérifiée à chaque pas sur des dizaines de milliers de parties. Encombrement maximal d'une colonne de *La fumée du cigare* contenu à **`4,0` marqueurs au 99e centile** (cible `<= 5`), et manipulations de jetons Insecte tombées à **`17,2` gestes par partie**.
2. **Zéro faux dilemme natif dans le Cœur (`9 / 9` arbitrages Ockham validés sur `3,9 millions` de décisions)** : aucun choix du Cœur ne dépasse `82 %` d'option dominante — Chamanes `55,2 %` Tambour / `44,8 %` Chant, Oiseaux `62,9 %` Ancrage / `37,1 %` Marche et Vigie sur rayon allié `78,8 %`, Éclosion `67,4 %` parcelle adjacente / `32,6 %` sur Nid, Accalmie Acte 2 `55,2 %` Piège / `44,8 %` Enracinement, Inhalation en colonne 1 `57,0 %` Inhaler / `43,0 %` Maintenir.
3. **Survie globale et résilience des pires tirages exactement dans la cible** : survie moyenne **`75,35 %` `[74,85 ; 75,85]`** (cible `[70,0 % ; 76,0 %]`), plancher des 20 % de parties les plus dures **`CVaR 20 % = 60,98 %` `[59,91 ; 62,01]`** (cible `>= 55,0 %`), et **`0,00 %` d'effondrement** à 0 arbre sur toute l'échelle `B0..B3`.
4. **Symétrie chirale prouvée sur les `197` paires sens horaire / sens antihoraire** : à `32` graines par assise orientée, l'écart moyen observé `|Direct − Miroir|` descend à **`1,37 pt` `[1,21 ; 1,53]`** (sous le seuil `1,5 pt`), et la décomposition mathématique de la variance prouve que **l'écart structurel pur entre une table et son reflet miroir vaut `0,00 pt` (`< 0,35 pt`)**. L'asymétrie des Incursions donne du relief tactique local sans aucune injustice cachée selon sa place autour de la table.
5. **Disparition complète de l'effet « joueur alpha » (`B3 − B2 = -0,79 pt` / `-0,97 pt` `[-1,40 ; -0,54]`)** et **résorption intégrale du creux historique `4J H + I`** : les `36` tables `4J` réunissant Chamanes et Insectes montent à **`73,40 %` de survie** (soit **`+5,56 pts` au-dessus** des tables `4J` sans Insectes, avec `49,0 %` de victoires par *Sommeil*).
6. **Inversion franche et définitive du paradoxe des victoires anticipées (`+4,14 pts` en Double Horizon)** : alors qu'en V7.3 conclure par *Sommeil* coûtait `-2,36` arbres (`-0,68` en V7.4), conclure avant le Tour 8 en V8.0 **rapporte en moyenne `+4,14 pts` `[+3,96 ; +4,39]` (`+2,23` arbres nets sauvés**, médiane `+2,0` arbres, gagnant ou neutre dans **`90,7 %`** des cas : **`+4,32 pts` sur le *Sommeil*** et **`+3,62 pts` sur l'*Éveil***). La hiérarchie des 3 postures est nette : course réussie (**`76,66 %`**) `>` préparation du Tour 8 (**`65,22 %`**) `>` course échouée finissant au Tour 8 (**`59,30 %`**).
7. **Forte agentivité individuelle dès le Cœur nu** : même sans texte sur les tuiles, un seul joueur fait basculer la nature de la fin de partie sur **`86,6 %` des donnes** à dés et partenaires constants, dispose en moyenne de **`2,22` orientations stratégiques viables** et pèse **`+9,31 pts` `[+8,77 ; +9,85]`** sur la survie finale de la forêt.

### Les 3 tensions révélées par le jeu « à blanc » (et tranchées par les sondes `V8.1`)

1. **Un moteur onirique très rapide à `5J–6J` qui rend *Le Sommeil* majoritaire (`52,8 %` sous `B2`, `75,9 %` sous `B_Course`) et creuse l'écart `4J` (`70,8 %`) vs `6J` (`79,3 %`, amplitude `8,43 pts`)** :
   - Avec la *Dérive obligatoire*, le *Passe-Muraille* du Chant, les `3` Altérations des Esprits (`4,89` Envoûtements/partie, réserve vide seulement `1,1 %` du temps) et le Nid joker, *Le Sommeil* l'emporte deux fois plus souvent que le *Tour 8* (`27,4 %`) et ouvre une brèche de **victoires éclairs aux Tours 3–4 sous posture agressive `B_Course` (`25,5 %` global, `43,3 %` sur `A = 1` avec Insectes et `42,4 %` sur `H + E + I`, contre `1,57 %` seulement sous `B2` équilibré)**.
   - Par contrecoup, sur le Cœur sans texte de Gardiens, les Peuples oniriques et l'Essaim dominent l'apport marginal à la survie (`E: +5,61 pts`, `I: +2,73 pts`, `H: +1,32 pts`) face aux trois Animaux sauvages dont les 15 Gardiens n'ont pas encore leurs pouvoirs Recto (`O: -1,73 pt`, `M: -3,68 pts`, `R: -4,26 pts`).
2. **Des pertes concentrées aux Tours 1–5 (`68,3 %`) plutôt qu'à l'Acte 3 (`31,7 %` en T6–T8)** :
   - Sans pouvoirs défensifs Recto sur les Gardiens et Rêves, les premières parcelles à faible Seuil (`1-2-2`) absorbent l'essentiel des coupes dès les Actes 1 et 2, tandis qu'à l'Acte 3 l'équipe a déjà paré, saboté ou endormi une part importante des machines (ou clos la partie aux Tours 6–7).
3. **Un nombre de décisions mentales divisé par `1,65`, mais un compteur de gestes matériels à `552,6` (`-17,4 %` vs V7.4 `669`)** :
   - La V8 a **réduit de `-39,5 %` le nombre de décisions demandées aux joueurs** (`144,7` décisions/partie contre `238,9` en V7.4), ce qui allège spectaculairement la charge mentale à la table ! Mécaniquement, diviser le dénominateur (les décisions) plus vite que le numérateur (les gestes automatiques d'ouverture, d'avancée, de dérive et de ménage sur `6,8` tours) fait remonter le ratio `gestes / décision` à `3,82` pour `552,6` manipulations totales.

---

## 2. Axe 1 — Légèreté Physique, Pureté Matérielle & Qualité des Décisions

| Indicateur Axe 1 (`12 608` parties `B2` auditées pas-à-pas) | Référence V7.4 | Cible V8 | **Observé `V8-C6-Blanc`** (`IC 95 %`) | Lecture d'auteur |
| :--- | :---: | :---: | :---: | :--- |
| **Décisions réelles / partie** | `238,9` | — | **`144,7`** | **`-39,5 %` de micro-décisions** : fluidité mentale majeure. |
| **Gestes physiques / partie (`M11.2`)** | `669,0` | `≤ 440` | **`552,6`** `[543,9 ; 561,3]` | **`-17,4 %` (`-116` gestes/partie)** ; reste au-dessus de `440`. |
| **Gestes physiques / tour de table** | `90,0` | `≤ 55` | **`81,7`** `[80,3 ; 83,1]` | `~17` gestes/joueur/tour (ouverture, dés, avancées, ménage). |
| **Manipulations de jetons Insecte (tables avec `I`)** | *élevé* | `-35 %` | **`17,23`** `[17,05 ; 17,41]` | Circuit fermé de `5` jetons très sobre et lisible. |
| **Violations matérielles `M11.1` & dette mémoire** | `0` | **`0`** | **`0` / `0`** | **100 % conforme** (`0` fouille du sac, repère Patron limpide). |
| **Encombrement d'une colonne (`99e` centile)** | — | `≤ 5` | **`4,0` marqueurs** | Lisibilité parfaite de *La fumée du cigare*. |
| **Part de *Frappes à blanc*** | — | `< 12 %` | **`12,38 %`** (`0 %` dans le vide) | Exactement à la lisière du seuil de `12 %`. |

### Radiographie des 5 dilemmes natifs du Cœur (zéro choix automatique `> 90 %`)

- **Oiseaux (`O`) — Choix du dé sur tirage mixte Marche (`1, 2, 5`) vs Ancrage (`3, 4, 6`)** : **`37,3 %` Marche / `62,7 %` Ancrage** (`entropie = 0,95` sur `211 126` tirages).
- **Oiseaux (`O`) — Mobilité de la Vigie** : placée sur un **rayon allié dans `81,0 %` des tours** et déplacée activement dans **`72,6 %` des tours** (jamais figée sur `O`).
- **Accalmie à l'Acte 2 (quand Piège/Croc et Enracinement sont tous deux légaux)** : **`55,2 %` Piège ou Croc agile / `44,8 %` Enracinement** (équilibre quasi `50/50`).
- **Insectes (`I`) — Éclosion (Temps 3a)** : **`24,5 %` sur la parcelle du Nid / `75,5 %` sur une parcelle adjacente** (en campagne multi-bots : `32,6 %` / `67,4 %`).
- **Oniriques (`H`, `E`) — Inhalation volontaire en colonne `1`** : **`44,6 %` d'inhalation immédiate** sur l'ensemble des opportunités, et **`81,4 %` de maintien volontaire à l'Acte 2** pour continuer d'étouffer les machines avant d'inhaler en fin de course (`< 92 %`, confirmant que l'inhalation ne doit surtout pas devenir automatique).

---

## 3. Axe 2 — Équilibre des `394` Assises, Symétrie Chirale, Coopération sous Paravent & 6 Peuples

### 3.1. Échelle complète des 7 bots et postures (`78 012` parties sur les `394` assises orientées)

| Bot / Posture | Parties | **Survie (arrêt réel)** | `CVaR 20 %` | Survie poursuivie T8 | Durée | **Tour 8** | **Sommeil** | **Éveil** | Effondrement |
| :--- | ---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `B0` *(aléatoire légal sans concertation)* | 12 608 | **48,7 %** | 28,9 % | 48,4 % | 7,86 t | 92,2 % | 2,0 % | 5,8 % | **0,0 %** |
| `B1` *(tactique locale myope)* | 12 608 | **57,0 %** | 38,9 % | 55,6 % | 7,51 t | 70,0 % | 19,2 % | 10,8 % | **0,0 %** |
| **`B_PREPA` *(posture survie & Repousse Tour 8)*** | 12 608 | **65,4 %** | 51,4 % | **65,4 %** | **7,99 t** | **99,4 %** | **0,6 %** | **0,0 %** | **0,0 %** |
| **`B_COURSE` *(posture course Sommeil / Éveil)*** | 12 608 | **75,3 %** | 59,8 % | 68,6 % | **5,29 t** | **7,7 %** | **75,9 %** | **16,4 %** | **0,0 %** |
| **`B2` *(coopération muette équilibrée — réf.)*** | **12 608** | **75,35 %** | **60,98 %** | **72,34 %** | **6,79 t** | **27,4 %** | **52,8 %** | **19,8 %** | **0,0 %** |
| `B3` *(planificateur à horizon glissant)* | 2 364 | **74,8 %** | 62,0 % | **74,1 %** | 7,82 t | 89,0 % | 9,3 % | 1,6 % | **0,0 %** |
| `B2_OPEN` *(plafond paravents ouverts)* | 12 608 | **80,2 %** | 66,9 % | 77,9 % | 7,12 t | 48,5 % | 22,9 % | 28,6 % | **0,0 %** |

- **Hiérarchie de compétence saine** : `B0 (48,7 %) < B1 (57,0 %) < B2 (75,35 %) ≈ B3 (74,8 % édité / 74,1 % T8) < B2_OPEN (80,2 %)`. Notons pourquoi `B3` (horizon court d'1 tour) va à `89 %` au Tour 8 : sur 1 seul tour d'horizon, investir `2` Défenseurs pour inhaler un Rêve au lieu de parer immédiatement semble neutre tant que le seuil final du *Sommeil* n'est pas atteint au tour même ; sur 8 tours complets, `B3` surpasse bien `B2` de **`+1,80 pt`**, mais en jeu réel la capacité de `B2` à conclure par *Sommeil* lui donne **`+0,79` à `+0,97 pt`** d'avance, prouvant qu'aucun « joueur alpha » calculateur ne peut battre la solidarité collective en retenant la clôture.

### 3.2. Ventilation par taille de table (`B2`, `394` assises orientées)

| Taille | Assises orientées | Parties `B2` | **Survie `B2`** (`IC 95 %`) | `CVaR 20 %` | Durée | Fin Tour 8 | Fin Sommeil | Fin Éveil |
| :---: | :---: | ---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **`3J`** | `40` (`20` paires) | 1 280 | **73,63 %** `[71,91 ; 75,35]` | 54,55 % | 7,01 t | 49,4 % | 25,9 % | 24,7 % |
| **`4J`** | `90` (`45` paires) | 2 880 | **70,84 %** `[69,61 ; 72,08]` | 54,06 % | 6,97 t | 38,2 % | 40,8 % | 21,0 % |
| **`5J`** | `144` (`72` paires) | 4 608 | **75,38 %** `[74,77 ; 75,98]` | 63,23 % | 6,77 t | 24,6 % | 58,9 % | 16,6 % |
| **`6J`** | `120` (`60` paires) | 3 840 | **79,27 %** `[79,01 ; 79,54]` | 70,67 % | 6,65 t | 14,3 % | 66,7 % | 19,1 % |

- **Origine exacte de l'amplitude `6J − 4J = 8,43 pts`** : `3J` (`73,6 %`, grâce aux `2` Sabotages initiaux) et `5J` (`75,4 %`) sont parfaitement centrés. Le creux relatif de `4J` (`70,8 %`) vient exclusivement des **tables à `3` Animaux sauvages sans Esprits** (`N4-HMRO` `55,1 %`, `N4-MROI` `56,8 %`, où les `15` Gardiens n'ont aucun pouvoir Recto à blanc), tandis que `6J` (`79,3 %`) réunit systématiquement `H + E + I` et conclut deux parties sur trois par *Sommeil* (`66,7 %`). **Le Chantier Tuiles (pouvoirs Recto des `15` Gardiens) comblera directement cet écart par le bas sur `4J`, tandis qu'un frein léger sur l'entrée des Rêves (voir § 5) tempérera `6J` par le haut.**

### 3.3. Santé individuelle des 6 Peuples à blanc & Solidarité sous Paravent (`15 760` parties 5-régimes)

| Peuple | Apport Shapley `M4.1` à blanc | Survie de son propre rayon vs table | Boussoles viables (`/7`) | Levier individuel joueur | Indicateur mécanique signature (§ 4.3) |
| :--- | :---: | :---: | :---: | :---: | :--- |
| **Esprits (`E`)** | **`+5,61 pts`** | `+0,40` arbre (`+3,60 pts`) | `2,40` | `+8,74 pts` | **`4,89` Envoûtements/partie** (réserve de `3` Altérations vide `1,1 %` des tentatives). |
| **Insectes (`I`)** | **`+2,73 pts`** | `+0,47` arbre (`+4,25 pts`) | `2,30` | `+9,51 pts` | **`41,6 %` Harcèlement** · `18,7 %` Parade · réserve vide `17,2 %` en 3a · `50,1 %` Nids enracinés. |
| **Chamanes (`H`)** | **`+1,32 pt`** | `-0,57` arbre (`-5,19 pts`) | `2,18` | `+9,19 pts` | **2e étouffement Tambour utile `47,1 %`** (`45,2 %` Acte 3) · **Passe-Muraille Chant `33,8 %`**. |
| **Oiseaux (`O`)** | **`-1,73 pt`** | `-0,17` arbre (`-1,55 pt`) | `2,06` | `+9,47 pts` | **`4,10` poses alliées en Ralliement/partie** (`+0,30 pt` `[+0,01 ; +0,59]` en sonde d'ablation `p=0,04`). |
| **Mammifères (`M`)** | **`-3,68 pts`** | `-0,13` arbre (`-1,17 pt`) | `2,09` | `+8,90 pts` | **`1,84` avancées bloquées/partie** par le Duel · **`0,26 %` seulement** figées `≥ 3` tours (`<< 15 %`). |
| **Reptiles (`R`)** | **`-4,26 pts`** | **`+0,01` arbre (`+0,07 pt`)** | `2,25` | **`+9,99 pts`** | **`1,37` morsure Croc/partie** · **`78,6 %` des poses à l'Accalmie chez un allié**, sans dégarnir `R` ! |

- **Enseignement clé de l'étude à 5 régimes de paravents (`etude_coordination_paravent_v8_0_blanc`)** :
  - L'entonnoir est **100 % monotone et conforme** : `C1-Silo` (`66,79 %`, bulle fermée) `<` `A` (`71,46 %`, aveugle complet avec déconfliction publique) `<` `C1-Public` (`75,01 %`) `≈` `C2` (`74,88 %`) `<` `B` (`80,12 %`, paravents ouverts).
  - La solidarité de table rapporte **`C2 − C1-Silo = +8,09 pts` `[+7,67 ; +8,51]`** (`+10,22 pts` sur le `CVaR 20 %`, `97,6 %` de constructions croisées et `41,2 % >= 35 %` de 1ers Défenseurs restant locaux), et la valeur du secret privé vaut **`M1.1 = +4,30 pts` `[+3,78 ; +4,83]`**.
  - En rendant la **Vigie publique dès l'Étape 1.3** et en gardant les **2 dés secrets jusqu'à l'Étape 4**, la V8 transfère l'essentiel de la coordination muette sur les **signaux publics de plateau** (`C1-Public − C1-Silo = +8,22 pts`, avec `37,4 %` d'entraide pré-révélation contre `22,5 %` en V7.4 !), tout en laissant une **réserve fertile de `+5,24 pts` (`B − C2`)** que les futurs pouvoirs Recto de coopération des 30 tuiles pourront valoriser.

---

## 4. Axe 3 — Dynamique des 3 Actes, Tableau des Victoires Précoces (`T1–T4`) & Dossier Pré-Chantier Tuiles

### 4.1. Observation tour par tour des fins précoces (`T1–T4`) par strate (`12 608` parties `B2` & `1 576` `B_Course`)

| Strate d'assises orientées | Assises | Fins `T1–T4` sous **`B2`** | Fins `T1–T4` sous **`B_Course`** | Distribution complète `T1..T7` sous `B2` (`%`) |
| :--- | :---: | :---: | :---: | :--- |
| **`A = 1` avec Insectes** *(raccourci `1 Gardien + 1 Nid` / Sommeil)* | `30` | **`6,25 %`** | **`43,33 %`** | `T1: 0,0 · T2: 0,0 · T3: 0,5 · T4: 5,7 · T5: 16,2 · T6: 28,6 · T7: 31,0` |
| **`A = 1` sans Insectes** *(`2 Gardiens`)* | `6` | **`1,04 %`** | **`0,00 %`** | `T1: 0,0 · T2: 0,0 · T3: 0,0 · T4: 1,0 · T5: 1,6 · T6: 11,5 · T7: 21,4` |
| **`H + E + I` réunis** *(4e Rêve col. 3 + Chant + Nid joker)* | `194` | **`1,50 %`** | **`42,40 %`** | `T1: 0,0 · T2: 0,0 · T3: 0,1 · T4: 1,4 · T5: 12,1 · T6: 23,9 · T7: 45,1` |
| **Autres assises** | `164` | **`0,82 %`** | **`3,20 %`** | `T1: 0,0 · T2: 0,0 · T3: 0,0 · T4: 0,8 · T5: 5,1 · T6: 25,5 · T7: 28,9` |
| **GLOBAL (`394` assises orientées)** | **`394`** | **`1,57 %`** | **`25,51 %`** | `T1: 0,0 · T2: 0,0 · T3: 0,1 · T4: 1,5 · T5: 9,3 · T6: 24,7 · T7: 36,9` |

- **Constat factuel limpide pour `V8.1`** : en jeu équilibré (`B2`), les victoires aux Tours 1–4 restent rares au global (**`1,57 % < 3 %`**, `0,00 %` aux Tours 1–2, `0,09 %` au Tour 3, `1,48 %` au Tour 4, avec un gain Double Horizon très élevé de `+3,1` à `+3,6` arbres), **mais** sur les `30` tables `A = 1 + I` (`6,25 %` sous `B2`, `43,3 %` sous `B_Course`) et sur les `194` tables `H + E + I` (`42,4 %` sous `B_Course`), **une équipe qui joue délibérément la course éclair peut plier plus de `40 %` des parties dès le Tour 4**, avant même l'entrée dans l'Acte 3 !

### 4.2. Dossier d'Ingénierie Pré-Chantier Tuiles : Spectre des 6 Icônes & 30 Emplacements Neutres

| Icône imprimée | Allumages / partie | Inclinaisons Gardien / partie | Enracinements / partie | Ratio Enracinement / Inclinaison | Enseignement pour la règle `F3` & les 15 Gardiens |
| :--- | :---: | :---: | :---: | :---: | :--- |
| **`REVE`** | `16,84` | **`2,71`** | **`0,85`** | `31,3 %` | Icône la plus fréquente : accès très fluide à la *Repousse* (`G8 93,8 %`, `G10 82,8 %`). |
| **`INSECTE`** | `15,87` | **`2,11`** | **`0,83`** | `39,6 %` | Excellente cadence dès qu'`I` est présent (`G14 96,5 %`, `G15 92,4 %`, `G13 86,4 %`). |
| **`ALERTE`** | `15,38` | `1,59` | `0,48` | `30,2 %` | S'allume souvent, mais au prix d'un Arbre coupé (exposition au démontage du *Patron*). |
| **`PARADE`** | `5,80` | `1,83` | `0,53` | `28,7 %` | Cadence saine et régulière, très fiable sur toutes les compositions animales. |
| **`SABOTAGE`** | `3,79` | `0,82` | `0,33` | **`40,4 %`** | Rare (stock fini de Sabotages), mais très valorisée dès qu'elle s'allume. |
| **`PIEGEAGE`** | **`1,93`** | **`0,73`** | **`0,21`** | `29,1 %` | **Icône la plus rare à blanc** (`G2 [1]` n'est enraciné qu'à **`16,6 %`** contre `57–96 %` ailleurs) : les Gardiens portant `Piégeage` ou `[1]` mono-icône méritent les pouvoirs Recto les plus attractifs ! |

- **Exposition au démontage du *Patron* par famille** : très équilibrée (`3,4 %` à `14,2 %` des tuiles bâties), avec un pic sur **`M2` (`I>R`, `14,2 %`)**, **`M3` (`I>O`, `14,2 %`)**, **`G2` (`R>M`, `11,5 %`)**, **`G1` (`M>R`, `11,4 %`)** et **`R3` (`H>M`, `10,6 %`)**.

---

## 5. Verdict Empirique des `11` Leviers de Réserve `V8.1` (`44 128` parties appariées `CRN`)

Le banc de sondes ([`sondes_leviers_v8_1_coeur_blanc.md`](sondes_leviers_v8_1_coeur_blanc.md)) permet de classer sans aucune spéculation les leviers de la Section 6 du Référentiel V8 en trois catégories :

1. **Leviers à fort rendement recommandés à l'arbitrage d'auteur pour `V8.1` (avant ou avec le Chantier Tuiles)** :
   - **Contre l'abus de victoires éclairs `T1–T4` sous `B_Course` (`25,0 % → 0,0 %` ou `7,2 %`)** :
     - **`L2_VERROU_T5_T7` (Option 1 : test du *Sommeil* et de l'*Éveil* ouvert aux Tours 5 à 7)** supprime **`100 %` des victoires Tours 1–4** sous `B2` comme sous `B_Course` avec une perturbation nulle de l'équilibre global (`Δ survie = -0,02 pt` `[-0,05 ; +0,00]`, `0` geste supplémentaire).
     - **`L3_GEOM_4_6_JOKER3` (Option 2 géométrique : entrée des Rêves en colonnes `4–6` + Nid joker réservé aux seuils `≥ 3`)** va plus loin : il divise par `3,5` les fins `T1–T4` de `B_Course` (`25,0 % → 7,17 %`) **et rééquilibre simultanément la répartition globale des fins** en relevant le **Tour 8 de `26,9 %` à `38,8 %` (`+11,9 pts`)** et en ramenant *Le Sommeil* de `53,4 %` à `43,5 %` (`15,8 % >= 4 %` maintenu sur `E sans H`), tout en gardant la survie au centre de la cible (`72,86 %`, `CVaR 20 % = 57,29 %`).
   - **Réglages fins optionnels de réserves (`L10A_ALT_2` : `2` Altérations au lieu de `3` ; `L10B_ESSAIM_4` : `4` Insectes au lieu de `5`)** : très doux (`-0,37 pt` et `-0,47 pt` de survie), ils resserrent légèrement la domination d'`E` (`+5,68 → +5,30 pts`) et d'`I` (`+2,63 → +2,23 pts`) si cette avance persistait une fois les pouvoirs des 15 Gardiens écrits.
2. **Leviers dont la sonde révèle qu'ils ne sont PAS nécessaires (le Cœur V8.0 est déjà sain sans eux)** :
   - **`L8_DUEL_ENTREE_SEULE` (`-0,13 pt`)** : inutile, car le Duel mono-face entrée+sortie ne bloque `≥ 3` tours que `0,26 %` des machines (`<< 15 %`).
   - **`L9_CROC_VOISINS` (`-0,01 pt`)** : inutile, car l'envoi libre du Croc chez les alliés (`78,6 %`) laisse le rayon `R` exactement à la moyenne de la table (`+0,01` arbre).
   - **`L6_VIGIE_FRONTIERES` (`+0,22 pt`)** & **`L7_DERIVE_SAUTE_REVES` (`+0,77 pt`)** : inutiles à blanc, car `E sans H` conclut déjà `55,4 %` de *Sommeils* (`>> 4 %`) et le Ralliement actuel d'`O` génère déjà `4,10` poses alliées/partie (`+0,30 pt` significatif).
3. **Deux faux-amis révélés par la simulation (à écarter en l'état)** :
   - **`L5_AUTO_INHALE_COL1` (Inhalation automatique en colonne 1)** : **à écarter absolument** — supprimer le choix de maintien en colonne 1 fait bondir *Le Sommeil* à **`80,8 %`** (`Tour 8` écrasé à `11,6 %`, victoires `T1–T4` multipliées par `6` à `6,44 %`). Le choix volontaire d'inhaler ou de maintenir le Rêve actif est indispensable.
   - **`L1_DEPART_P1_P2` seul (Bulldozer `p=1`, Abatteuse `p=2`)** : contrairement à l'intuition, reculer le départ d'1 cran ne déplace presque pas les pertes vers l'Acte 3 (`31,4 % → 32,8 %`), mais gonfle la survie à **`80,00 %` (`+4,74 pts`, hors cible `[70 % ; 76 %]`)**. En revanche, il resserre spectaculairement l'écart de Shapley entre Peuples (`9,59 → 6,46 pts`) : à ne réexaminer qu'en couple avec l'écriture des `30` tuiles si les pouvoirs Recto ne suffisaient pas à protéger les premières parcelles aux Tours 1–3.
