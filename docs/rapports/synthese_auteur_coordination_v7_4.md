# Valeur ludique des paravents et de la coordination muette (`v7.4`) — Synthèse Auteur

- **Campagne de référence** : `etude_coordination_paravent_v7_4` (`197` cercles de `3` à `6` joueurs × `36` tirages strictement appariés × `5` régimes d'information = **`35 460` parties comparées** à maîtrise tactique constante)
- **Règles actives** : Canon `v7.4` unifié (*Réglette Profil A*, `5` parcelles `1-2-2-3-3`, pioche d'ouverture `max(2d6)`, *Le Patron* dès le Tour 1, *Charge* systématique avec pions Bleus actifs, *Repousse* payante à `2` Défenseurs, *Sommeil du Patron* unifié `2/3` Rêves inhalés au rang 1 dès réalisation, `R7 Le Curupira` avec choix *Glisser / Altérer*)
- **Livrables complets associés** :
  - Bilan consolidé complet : [`data/digests/digest_etude_coordination_paravent_v7_4.json`](../../data/digests/digest_etude_coordination_paravent_v7_4.json) & version Studio (`< 35 Ko`) [`docs/digests/digest_etude_coordination_paravent_v7_4.json`](../digests/digest_etude_coordination_paravent_v7_4.json)
  - Rapport statistique détaillé : [`docs/rapports/rapport_etude_coordination_paravent_v7_4.md`](rapport_etude_coordination_paravent_v7_4.md)
  - Dossier pas à pas des 4 parties-témoins jumelles : [`docs/rapports/dossier_parties_temoins_etude_coordination_paravent_v7_4.md`](dossier_parties_temoins_etude_coordination_paravent_v7_4.md)
  - Traces rejouables (`human_trace_1.0`) : [`docs/traces/traces_etude_coordination_paravent_v7_4.jsonl`](../traces/traces_etude_coordination_paravent_v7_4.jsonl)

---

## 1. Les 5 régimes comparés sur les mêmes tirages de dés et de sac

Pour isoler sans biais ce que produisent les paravents et la coordination muette, chaque tirage initial est rejoué cinq fois avec exactement la même compétence tactique :

1. **`A` — Aveugle complet** : personne ne voit aucun paravent avant la révélation (pas même le sien) ; les joueurs voient uniquement le plateau commun et évitent de se marcher dessus sur les projets publics.
2. **`C1-Silo` — Chacun sous son paravent, en bulle fermée** : chaque joueur voit son propre paravent mais pose ses 2 Défenseurs sans regarder où ses partenaires posent les leurs ni réviser à l'étape *Définitif*.
3. **`C1-Public` — Autosuffisance + politesse publique** : chaque joueur voit uniquement son paravent et observe les poses publiques sur le plateau pour ne pas créer de doublons ni d'orphelins `1/2`, mais n'émet ni ne déduit aucun indice sur les paravents cachés des voisins.
4. **`C2` — Jeu réel `v7.4` (Coordination muette *Réflexion / Définitif*)** : chaque joueur voit son paravent, utilise l'ordre de prise de main, lit les signaux silencieux de ses partenaires et réajuste son 2e Défenseur entre *Réflexion* et *Définitif*.
5. **`B` — Plafond à paravents ouverts** : tous les paravents sont posés à plat dès le début du tour (concertation parfaite sur toutes les attaques du tour, y compris *Le Patron*).

| Régime | Arbres sauvés (moyenne & IC 95 %) | 20 % pires parties (`CVaR 20 %` & IC 95 %) | Parties très dégradées (`< 50 %` d'arbres) | Effondrements (`0` arbre) | Fins : Tour 8 / Éveil / Sommeil |
|---|---:|---:|---:|---:|---:|
| **`A` (Aveugle complet)** | **68,10 %** `[67,45 ; 68,76]` | **53,25 %** `[52,23 ; 54,30]` | 4,26 % | 0,00 % | 93,7 % / 6,3 % / 0,0 % |
| **`C1-Silo` (Bulle fermée)** | **68,59 %** `[67,50 ; 69,67]` | **51,02 %** `[49,76 ; 52,44]` | 6,68 % | 0,00 % | 93,0 % / 0,3 % / 6,8 % |
| **`C1-Public` (Autosuffisance)** | **78,86 %** `[78,20 ; 79,53]` | **65,65 %** `[64,46 ; 66,89]` | 0,64 % | 0,00 % | 67,5 % / 25,2 % / 7,4 % |
| **`C2` (Jeu muet `v7.4`)** | **79,41 %** `[78,75 ; 80,07]` | **66,17 %** `[64,95 ; 67,34]` | 0,55 % | 0,00 % | 69,0 % / 22,3 % / 8,7 % |
| **`B` (Paravents ouverts)** | **82,34 %** `[81,71 ; 82,98]` | **70,00 %** `[68,90 ; 71,24]` | 0,20 % | 0,00 % | 70,2 % / 24,4 % / 5,4 % |

### Contrôles d'intégrité scientifiques (`100 %` validés)
- **Alignement sur la référence `v7.4`** : le jeu réel `C2` ressort à **`79,41 %`** (`IC 95 % [78,75 ; 80,07] %`), pile sur la ligne de base `v7.4` attendue (`79,35 %`, écart `+0,06 pt` non significatif).
- **Couverture sans angle mort** : **`197 / 197` cercles** couverts (`20` à 3J, `45` à 4J, `72` à 5J, `60` à 6J), `36` quintuplés appariés par cercle, `0` donnée manquante.
- **Hiérarchie cohérente partout** : l'ordre `A <= C1-Public <= C2 <= B` est respecté au global et sur chacune des quatre tailles de table (`3J`, `4J`, `5J`, `6J`), avec une précision de **`±0,16 pt` à `±0,54 pt`** sur tous les écarts appariés globaux (bien en dessous du demi-point visé).

---

## 2. Réponses chiffrées aux 4 questions de l'auteur

| Écart mesuré (sur tirages appariés) | Moyenne globale | IC 95 % inter-cercles | IC 95 % intra-cercles | Écart sur les 20 % pires parties (`Δ CVaR 20 %` & IC 95 %) |
|---|---:|---:|---:|---:|
| **`B - A`** *(Poids total des paravents)* | **`+14,24 pts`** | `[+13,70 ; +14,78]` | `[+14,04 ; +14,44]` | **`+16,74 pts`** `[+15,75 ; +17,84]` |
| **`C1-Public - A`** *(Autosuffisance individuelle + plateau)* | **`+10,76 pts`** | `[+10,22 ; +11,30]` | `[+10,57 ; +10,95]` | **`+12,40 pts`** `[+11,49 ; +13,27]` |
| **`C1-Public - C1-Silo`** *(Évitement public des collisions)* | **`+10,28 pts`** | `[+9,73 ; +10,83]` | `[+10,12 ; +10,43]` | **`+14,64 pts`** `[+13,94 ; +15,25]` |
| **`C2 - C1-Silo`** *(Coordination totale autour de la table)* | **`+10,83 pts`** | `[+10,27 ; +11,39]` | `[+10,66 ; +10,99]` | **`+15,16 pts`** `[+14,29 ; +15,77]` |
| **`C2 - C1-Public`** *(Coordination muette pure inter-paravents)* | **`+0,55 pt`** | `[+0,39 ; +0,71]` | `[+0,41 ; +0,69]` | **`+0,52 pt`** `[+0,10 ; +0,91]` |
| **`B - C2`** *(Friction résiduelle du silence)* | **`+2,93 pts`** | `[+2,72 ; +3,14]` | `[+2,77 ; +3,09]` | **`+3,83 pts`** `[+3,38 ; +4,33]` |

### Question 1 — Les attaques cachées sous les paravents pèsent-elles réellement sur les choix du tour avant révélation (`B - A`) ?
**Oui, de façon massive et sans exception.**
- Connaître et anticiper les paravents avant l'ouverture de l'étape `3.2` fait bondir la survie de la forêt de **`68,10 %` à `82,34 %` (`+14,24 pts`)**, et protège encore plus fortement la queue de distribution : **`+16,74 pts` sur les 20 % pires parties** (`53,25 % → 70,00 %`), en divisant par **21** la fréquence des parties qui tombent sous la moitié de la forêt (`4,26 % → 0,20 %`).
- Sans lecture des paravents (`A`), les joueurs subissent `14,95` arbres coupés et `3,17` tuiles démontées par *Le Patron* par partie (contre `8,18` arbres coupés et `1,49` démontage en `B`), et **ne déclenchent jamais le *Sommeil du Patron* (`0,0 %`)**.
- Sur les **197 cercles**, aucun cercle n'est indifférent aux paravents : même sur le cercle où l'emprise pré-révélation est la plus basse (`N3-MOI`), `B - A` vaut encore **`+3,70 pts`** (`IC 95 % intra [+0,69 ; +6,72]`).

### Question 2 — Chaque joueur peut-il gérer son paravent seul dans son coin (`C1-Public - A` et `C1-Silo`) ?
**Non s'il joue dans sa bulle (`C1-Silo`), mais aux trois quarts oui dès qu'il se coordonne visuellement sur le plateau public (`C1-Public`).**
1. **La faillite du « chacun dans sa bulle » (`C1-Silo`)** : si chaque joueur regarde son paravent mais ignore les poses publiques des partenaires, le gain moyen face à l'aveugle est quasi nul (`+0,48 pt`) et **les 20 % pires parties deviennent pires qu'à l'aveugle (`51,02 %` contre `53,25 %`, `-2,24 pts`)**, avec `6,68 %` de parties sous `50 %` d'arbres et l'extinction quasi totale de *L'Éveil de la Forêt* (`0,3 %` contre `22,3 %` en `C2`). Pourquoi ? Sans suivi visuel des pions alliés sur *La Lisière*, *Le Campement* et les *Rêves*, les joueurs gaspillent leurs Défenseurs en doublons ou en constructions inachevées `1/2`.
2. **La puissance de l'autosuffisance couplée au plateau public (`C1-Public`)** : dès que chacun gère son propre paravent tout en complétant proprement les projets visibles sur le plateau commun (`C1-Public`), la survie bondit de **`+10,76 pts` (`68,10 % → 78,86 %`)**, absorbant à elle seule **`75,6 %` du poids total des paravents**. La raison mécanique est saine : en `2.1`, chaque joueur a un accès direct à son rayon et à ses frontières ; lorsqu'il tire un *Sabotage* ou *Le Patron*, son pion libre vient naturellement compléter sur le plateau public une construction ou un *Campement* entamé par un voisin.

### Question 3 — Quelle est la valeur ajoutée exacte de la coordination muette *Réflexion / Définitif* (`C2 - C1-Public` et `C2 - C1-Silo`) ?
- **Valeur totale de la coordination autour de la table (`C2 - C1-Silo`)** : **`+10,83 pts`** en moyenne (`[+10,27 ; +11,39]`) et **`+15,16 pts` sur les 20 % pires parties** (`51,02 % → 66,17 %`), réduisant de `12×` le risque de partie très dégradée (`6,68 % → 0,55 %`) et économisant en moyenne **`1,75` arbre coupé par partie** grâce aux réajustements entre *Réflexion* et *Définitif* (`15,9 %` des seconds pions réajustés, au moins un réajustement sur `49,4 %` des tours).
- **Valeur pure de la lecture silencieuse des paravents voisins (`C2 - C1-Public`)** : une fois isolée de la simple déconfliction publique, la signalisation muette sur les urgences cachées apporte **`+0,55 pt` au global (`[+0,39 ; +0,71]`, `p < 10⁻⁶`)**, mais son impact varie fortement selon la taille du cercle et les Peuples présents :

#### Par nombre de joueurs (`3J` à `6J`)

| Taille | Cercles | Quintuplés | `A` | `C1-Silo` | `C1-Public` | `C2` (`v7.4`) | `B` (Ouvert) | Coord. muette pure `C2 - C1-Public` (IC 95 %) | `Δ CVaR 20 %` (`C2 - C1-Pub`) | Friction du silence `B - C2` | Part du besoin inter-paravents résolue en silence |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| **`3J`** | 20 | 720 | 68,26 % | 72,62 % | 77,94 % | **79,49 %** | 82,35 % | **`+1,55 pt`** `[+0,86 ; +2,23]` | **`+1,87 pt`** | `+2,86 pts` | **35,1 %** |
| **`4J`** | 45 | 1 620 | 67,16 % | 68,61 % | 77,73 % | **78,28 %** | 81,43 % | **`+0,55 pt`** `[+0,11 ; +0,99]` | **`+0,56 pt`** | `+3,15 pts` | **15,0 %** |
| **`5J`** | 72 | 2 592 | 68,27 % | 68,07 % | 79,43 % | **79,76 %** | 82,75 % | **`+0,33 pt`** `[+0,10 ; +0,56]` | `+0,11 pt` | `+2,99 pts` | **10,0 %** |
| **`6J`** | 60 | 2 160 | 68,54 % | 67,85 % | 79,34 % | **79,82 %** | 82,54 % | **`+0,48 pt`** `[+0,28 ; +0,67]` | **`+0,68 pt`** | `+2,72 pts` | **14,9 %** |

- **À 3 joueurs**, la coordination muette pure brille nettement (**`+1,55 pt`** en moyenne, **`+1,87 pt`** sur les 20 % pires parties, plus d'**un tiers (`35,1 %`)** du fossé entre l'autosuffisance et le jeu ouvert comblé sans un mot) : avec seulement deux voisins, un signal d'urgence ou une ouverture de *Vigie* est beaucoup moins ambigu à interpréter.
- **À 4, 5 et 6 joueurs**, le signal muet reste toujours positif et statistiquement certain, mais se dilue entre `+0,33 pt` et `+0,55 pt` car plusieurs rayons candidats entrent en concurrence lorsqu'un partenaire libère ou réclame de l'aide.

#### Par Peuple autour de la table (`M, R, H, E, I, O`)

| Peuple | Cercles présents | Survie `C2` (`CVaR 20 %`) | Poids paravents `B - A` | Autosuffisance `C1-Pub - A` | Coord. muette pure `C2 - C1-Pub` (IC 95 %) | Coord. totale `C2 - C1-Silo` | Friction `B - C2` | Effet propre `3J–5J` (Présent − Absent) sur `C2 - C1-Pub` |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| **Humains (`H`)** | 155 | 78,45 % (64,90 %) | `+14,89 pts` | `+11,17 pts` | **`+0,60 pt`** `[+0,42 ; +0,79]` | `+10,63 pts` | `+3,12 pts` | **`+0,37 pt`** |
| **Insectes (`I`)** | 155 | 78,10 % (64,45 %) | `+13,86 pts` | `+10,27 pts` | **`+0,59 pt`** `[+0,39 ; +0,79]` | `+11,15 pts` | `+3,00 pts` | **`+0,32 pt`** |
| **Mammifères (`M`)** | 155 | 78,61 % (65,19 %) | `+13,92 pts` | `+10,25 pts` | **`+0,58 pt`** `[+0,39 ; +0,78]` | `+10,80 pts` | `+3,08 pts` | **`+0,24 pt`** |
| **Reptiles (`R`)** | 155 | 80,02 % (66,93 %) | `+14,21 pts` | `+10,69 pts` | **`+0,55 pt`** `[+0,36 ; +0,74]` | `+11,11 pts` | `+2,96 pts` | `+0,03 pt` |
| **Esprits (`E`)** | 155 | 80,66 % (68,14 %) | `+14,72 pts` | `+11,53 pts` | **`+0,45 pt`** `[+0,27 ; +0,62]` | `+10,81 pts` | `+2,75 pts` | `-0,47 pt` |
| **Oiseaux (`O`)** | 155 | 80,99 % (68,36 %) | `+14,03 pts` | `+10,98 pts` | **`+0,44 pt`** `[+0,27 ; +0,62]` | `+10,68 pts` | `+2,61 pts` | `-0,50 pt` |

- Les tables réunissant **Humains (`H`)**, **Insectes (`I`)** et **Mammifères (`M`)** sont celles qui réclament et récompensent le plus la coordination muette inter-paravents (leurs Rêves mobiles, Nids et Parades à plusieurs pions créent davantage de relais croisés : par exemple **`N3-HMI` gagne `+4,97 pts`**, **`N3-HRI` `+3,87 pts`**, **`N4-HMRI` `+3,79 pts`**).
- À l'inverse, **Oiseaux (`O`)** et **Esprits (`E`)** élèvent l'autosuffisance dès `C1-Public` (le privilège de pioche de l'*Oiseau* écarte à la source une partie des pires urgences asymétriques et réduit aussi la friction résiduelle `B - C2` à `+2,61 pts`).

### Question 4 — Que révèle l'écart `B - C2` (`+2,93 pts`) ? Résolution silencieuse quasi complète ou faible poids des paravents ?
La campagne apporte une réponse nuancée et chirurgicale qui écarte les deux fausses pistes :
1. **Les paravents ne pèsent jamais « trop peu »** : non seulement `B - A` vaut **`+14,24 pts`**, mais **plus d'un tour sur deux (`54,7 %` des tours en `C2`, `79,2 %` au sens élargi)** place au moins un joueur devant une **vraie urgence asymétrique** (menace de Seuil `≥ 3`, double frappe dépassant ses 2 pions, ou besoin d'étouffer un Rêve / couvrir une visite ciblée du *Patron* avec l'aide d'un partenaire).
2. **Sur l'ensemble du défi posé par les paravents (`B - A = +14,24 pts`), le jeu muet `v7.4` en résout déjà `79,4 %`** (`IC 95 % [78,1 % ; 81,0 %]`). C'est ce qui explique que `C2` (`79,41 %`) soit globalement proche du plafond ouvert `B` (`82,34 %`).
3. **Mais cette proximité vient aux trois quarts de l'autosuffisance + lecture du plateau (`+10,76 pts`), et laisse un vrai défi résiduel d'entraide cachée (`B - C1-Public = +3,48 pts`, et `+4,35 pts` sur les 20 % pires parties)** dont le silence ne comble aujourd'hui que **`15,8 %` au global** (`35,1 %` à `3J`, `10–15 %` de `4J` à `6J`), laissant **`+2,93 pts` de friction du silence** (`+3,83 pts` sur les 20 % pires parties).
4. **La cause exacte sur le plateau** :
   - Lorsque les paravents sont ouverts (`B`), un partenaire libre vient couvrir une menace sur le rayon ou le Rêve d'un voisin **avant révélation dans `55,6 %` des menaces** (et de façon décisive dans **`47,7 %`** des cas), faisant tomber les démontages du *Patron* de **`2,04` à `1,49` par partie** et orientant mieux les fins anticipées (`24,4 %` d'*Éveil* sans sacrifier d'arbres, contre un repli un peu plus fréquent vers le *Sommeil* en `C2` : `8,7 %` vs `5,4 %`).
   - En jeu muet `C2`, cette entraide croisée **avant révélation** plafonne à **`22,5 %`** (`7,0 %` décisive, contre `21,2 %` et `6,3 %` en `C1-Public`), le reste de l'entraide devant se rattraper **après révélation** (`37,1 %` d'entraide totale par menace via tuiles ouvertes, *Sabotages* et déplacements d'Insectes).
   - **En clair** : la grammaire muette actuelle (*Réflexion / Définitif*) évite excellemment les collisions sur le plateau et permet à un joueur débordé d'appeler à l'aide à `3J`, mais à `4–6J` un partenaire qui a tiré un *Sabotage* sait *qu'un voisin a besoin d'aide* sans toujours pouvoir identifier **quelle parcelle exacte (`p2..p5`)** ou **quel Rêve menacé par *Le Patron*** va encaisser la frappe avant le lever des paravents.

---

## 3. Palmarès des cercles (sur les 197 cercles, IC 95 % intra-cercle sur 36 tirages appariés)

- **Cercles où la coordination muette `C2 - C1-Public` fait le plus la différence** :
  1. **`N3-HMI`** (`3J`) : `C1-Pub 73,48 % → C2 78,45 %` (**`+4,97 pts`** `[+2,11 ; +7,82]`, `B = 81,73 %`)
  2. **`N3-HRI`** (`3J`) : `C1-Pub 76,52 % → C2 80,39 %` (**`+3,87 pts`** `[+0,91 ; +6,83]`, `B = 81,90 %`)
  3. **`N3-HER`** (`3J`) : `C1-Pub 79,55 % → C2 83,33 %` (**`+3,79 pts`** `[+0,97 ; +6,61]`, `B = 85,27 %`)
  4. **`N4-HMRI`** (`4J`) : `C1-Pub 71,72 % → C2 75,51 %` (**`+3,79 pts`** `[+1,06 ; +6,51]`, `B = 78,16 %`)
  5. **`N4-HEIM`** (`4J`) : `C1-Pub 74,05 % → C2 76,77 %` (**`+2,71 pts`** `[+0,47 ; +4,96]`, `B = 80,56 %`)
- **Cercles au plus fort besoin total d'entraide inter-paravents (`B - C1-Public`)** :
  - **`N3-HMI`** (`+8,25 pts`, dont `+4,97 pts` déjà résolus en silence), **`N5-HMROI`** (`+8,13 pts`), **`N4-EMIR`** (`+6,82 pts`), **`N4-HROI`** (`+6,69 pts`), **`N4-MROI`** (`+6,63 pts`).
- **Cercles les plus autosuffisants (`C1-Public - A` capte > `95 %` de `B - A`)** :
  - **`N5-ERMIO`** (`99,6 %` de `+12,27 pts`), **`N5-HREMO`** (`99,2 %` de `+15,96 pts`), **`N4-HREO`** (`98,0 %` de `+15,72 pts`), **`N4-ERMO`** (`95,6 %` de `+27,21 pts`).
- **Cercles à plus faible emprise des paravents (`B - A` minimal mais toujours significativement `> 0`)** :
  - **`N3-MOI`** (`+3,70 pts` `[+0,69 ; +6,72]`), **`N3-HOI`** (`+4,97 pts` `[+1,72 ; +8,21]`), **`N3-MRI`** (`+5,64 pts` `[+2,59 ; +8,69]`).

---

## 4. Les 4 parties-témoins jumelles (chroniques complètes pas à pas)

Le dossier dédié [`docs/rapports/dossier_parties_temoins_etude_coordination_paravent_v7_4.md`](dossier_parties_temoins_etude_coordination_paravent_v7_4.md) rejoue tour par tour ces 4 tirages emblématiques sous `A`, `C1-Public`, `C2` et `B` :

1. **Cas 1 — Réussite emblématique de la coordination muette (`N6-HOMREI`, `rep=2083`)** :
   - Survie finale : `A` **57,58 %** (`38/66` a.) · `C1-Public` **69,70 %** (`46/66` a.) · **`C2` 86,36 % (`57/66` a., `+16,67 pts` vs `C1-Public` !)** · `B` **89,39 %** (`59/66` a.).
   - *Ce qu'on y voit* : au Tour 2, un réajustement croisé entre *Réflexion* et *Définitif* évite une perte sèche et enclenche une trajectoire de contrôle qui rapproche `C2` à `2` arbres seulement du jeu à paravents ouverts `B`.
2. **Cas 2 — Limite du silence sur urgence multiple (`N4-EMIR`, `rep=1229`)** :
   - Survie finale : `A` **31,82 %** (`14/44` a.) · `C1-Public` **31,82 %** (`14/44` a.) · `C2` **45,45 %** (`20/44` a.) · **`B` 68,18 % (`30/44` a., `+22,73 pts` au-dessus de `C2`)**.
   - *Ce qu'on y voit* : sous pression combinée de coupes lourdes et d'inspections du *Patron*, `C2` sauve déjà `+6` arbres face à `C1-Public`, mais seule la vision ouverte `B` permet de verrouiller à temps les rayons inspectés avant les démontages en cascade.
3. **Cas 3 — Autosuffisance individuelle + plateau public (`N3-ERO`, `rep=476`)** :
   - Survie finale : `A` **42,42 %** (`14/33` a.) · **`C1-Public` = `C2` = `B` = 90,91 % (`30/33` a., `+48,48 pts` vs `A`)**.
   - *Ce qu'on y voit* : chaque joueur pare directement ses propres menaces en `2.1` tout en complétant sans collision les tuiles publiques, atteignant *L'Éveil de la Forêt* dès le Tour 5 aussi bien qu'à paravents ouverts.
4. **Cas 4 — Faible emprise pré-révélation sur un tirage donné (`N5-HEMIO`, `rep=909`)** :
   - Survie finale : **`A` = `C1-Public` = `C2` = `B` = 74,55 % (`41/55` a.)**.
   - *Ce qu'on y voit* : lorsque les tirages successifs concentrent les priorités sur des constructions de Lisière évidentes, le *Campement* et des parades post-révélation (Insectes / tuiles actives), la trajectoire optimale converge malgré les paravents cachés.

---

## 5. Enseignement de game design pour la suite

Le diagnostic `v7.4` est globalement **très sain** :
- Les paravents portent un enjeu décisif (**`+14,24 pts`** en moyenne, **`+16,74 pts`** sur les pires parties),
- Le plateau commun oblige réellement les joueurs à sortir de leur bulle (**`+10,83 pts` et `+15,16 pts` sur les pires parties entre `C2` et `C1-Silo`**),
- Et à **3 joueurs**, la mécanique muette *Réflexion / Définitif* exprime déjà un fort levier inter-paravents (**`+1,55 pt`**, `35 %` du fossé comblé sans parler).
- Si l'auteur souhaite encore renforcer à **4–6 joueurs** la part purement inter-paravents (`C2 - C1-Public`, aujourd'hui à `+0,33`–`+0,55 pt` face à `+2,7`–`+3,1 pts` de friction résiduelle `B - C2`), le verrou n'est **pas** le poids des attaques cachées (déjà massif sur `55 %` des tours), mais la **précision spatiale du canal muet** lorsqu'un partenaire libre cherche sur quelle parcelle précise d'un rayon voisin poser son 2e Défenseur.
