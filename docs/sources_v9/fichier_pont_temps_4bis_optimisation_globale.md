# Fichier-Pont — Temps 4bis : Campagne d'Optimisation Globale « Cœur + 30 Tuiles » (`9.5a-candidat`)

## 1. Objectif & Garde-fous d'ingénierie

Évaluer en conditions contrôlées (mêmes graines, mêmes tables chirales 3J..6J, comparaison directe au référentiel `9.4c-scelle`) le **Tronc Candidat Temps 4bis (`9.5a_candidat`)** intégrant :
- les allègements du Cœur et de fluidité BGA (Rêves, Tambour, Oiseaux, Nids, Éveil Animal, retrait du Patron à 3J),
- l'adoption des **6 socles libres de Gardiens sur frontière** (`GARDE / RIPOSTE / RENFORT`),
- la **face unique optimisée de plateau-rayon (`1-2-2-3-3`)** étagée en 4 difficultés (`1-2 / 2-3 / 2-4 / 3-4`),
- le décompte des palets survivants (`Arbres + Souches`) + versos muets par Famille (**Option F1 : `0 / +1 / +2`**) avec échelle de réussite à paliers (sans piste *La Clairière*),
- les 5 retouches ciblées et 4 micro-harmonisations du catalogue de 30 tuiles,
accompagné de **4 sondes comparatives appariées** en mode `NORMAL`.

### Garde-fous stricts
1. **Non-destruction du socle `9.4c-scelle` :** implémenter les nouvelles règles sous un profil dédié (`ruleset_variant="9.5a_candidat"` + flags de sondes) afin que `9.4c-scelle` demeure exécutable à l'identique (`verify_lot.py` vert, `invariant_violations == 0`, `chiral_max_diff == 0.0000`).
2. **Zéro appel d'API externe payante :** exécution 100 % locale / VM PyPy 3.11 (`workers=8`).
3. **Recalage propre des heuristiques bots (`bots/agents.py`) :** adapter les bots aux 3 socles `GARDE / RIPOSTE / RENFORT`, au `Tambour` occupant 1 des 2 places de Rêve, au choix de dé des Oiseaux en 2e vague, à l'Éclosion locale des Nids, au profil de rayon `1-2-2-3-3`, aux 5 tuiles retouchées et à la valeur d'enracinement selon les versos `0 / +1 / +2`, sans aucune triche d'information sous paravent.
4. **Exécution hybride (Code en Sandbox Antigravity -> Tir complet sur VM PyPy) :** Antigravity code, lance les tests unitaires (`pytest`), `verify_lot.py` et un mini-tir de fumée rapide (`--quick` / quelques graines) pour certifier zéro bug, mais **ne lance PAS le tir massif complet dans la Sandbox** ; il fournit un script CLI unique prêt à lancer sur la VM Google Cloud sous PyPy.

---

## 2. Spécification du Tronc Candidat (`9.5a_candidat`)

### 2.1. Plateau-rayon à Face Unique Optimisée, Format 3J & 4 Difficultés

1. **Face unique optimisée (`RAYON_12233`, abandon du recto-verso Face 1 / Face 2) :**
   - Les 6 plateaux-rayons utilisent une **seule face commune** gravée **`[1, 2, 2, 3, 3]`** de la bordure (parcelle 1) vers le cœur (parcelle 5), soit toujours **11 palets par rayon**.
2. **Étagement des 4 difficultés par la seule position initiale `[Bulldozer, Abatteuse]` :**
   - `DECOUVERTE` : Bulldozer en parcelle `1`, Abatteuse en parcelle `2` (`1-2`).
   - `NORMAL` : Bulldozer en parcelle `2`, Abatteuse en parcelle `3` (`2-3`).
   - `TENDU` : Bulldozer en parcelle `2`, Abatteuse en parcelle `4` (`2-4`).
   - `EXPERT` : Bulldozer en parcelle `3`, Abatteuse en parcelle `4` (`3-4`).
   *(Les dotations initiales des Reptiles, Entités et Insectes conservent leur définition relative à la position de l'Abatteuse ; si l'Abatteuse démarre en parcelle `4`, la parcelle « juste devant vers le cœur » est la parcelle `5`.)*
3. **Retrait du Patron à 3 joueurs :**
   - À `3J`, le jeton `Le Patron` reste dans la boîte. Présent dans le sac de `4J` à `6J`.
4. **Échelle de réussite à paliers & repère statistique BGA :**
   - Pas de composant *La Clairière* ni de mort subite en cours de jeu.
   - Enregistrer la distribution complète des scores finaux (moyenne, déciles `P10 / P25 / P50 / P75 / P90` en % et en palets sauvés par joueur) pour étalonner les 3 à 4 paliers du livret, et logger l'indicateur `win_rate_7p` (`score_total_equipe >= 7 * N_joueurs`) comme seuil technique de référence BGA.

### 2.2. Gardiens sur 6 Socles Libres (`GARDE`, `RIPOSTE`, `RENFORT`) & Décompte / Versos F1

1. **Six socles de Gardiens sur frontière (remplaçant le plateau central *La Piste des Gardiens*) :**
   - Réserve commune de **6 socles** : `2 GARDE`, `2 RIPOSTE`, `2 RENFORT`. Suppression des restrictions imprimées sur les 15 Gardiens.
   - À l'Étape 3, un Gardien bâti prend 1 socle disponible du type choisi par son Gouverneur et reste actif sur sa frontière (choix automatique à `0` clic BGA s'il ne reste qu'un seul type de socle disponible ; accueil garanti car max 6 Gardiens en jeu pour 6 socles). Dès qu'un Gardien quitte son état actif sur sa frontière (infiltré dans le sac pour `G1:B` / `G8:B`, posé en forêt pour `G10:B`, Démonté ou Enraciné), son socle retourne immédiatement dans la réserve commune.
   - **Périmètre unique d'écoute = les 2 rayons de sa frontière `[Gouverneur, Voisin]` :**
     - `GARDE` : une machine de l'un de ces 2 rayons est **parée au Combat (Pas 4)**, **interceptée par un Piège / Fosse (Pas 3)**, **reculée sous Altération (Pas 1)**, ou **Étouffée sur un Rêve (Étape 4.B.1)**.
     - `RIPOSTE` : une machine de l'un de ces 2 rayons inflige une **Percée (Pas 4)** *(résolue en toute fin de Pas 4, après vidage éventuel et après sanction éventuelle de Démontage du Patron : un Gardien démonté par cette Percée ne riposte pas)*.
     - `RENFORT` : **dès la propre construction du Gardien sur un socle `RENFORT`**, puis chaque fois qu'une tuile est bâtie sur une frontière touchant au moins l'un de ces 2 rayons (sa frontière + les 2 frontières adjacentes).
   - **Cible `« cette machine »` :** machine déclencheuse en `GARDE` ou `RIPOSTE` ; en `RENFORT` (ou sur appel de `R9:A`), 1 machine non rasée choisie par le Gouverneur sur ses 2 rayons (`0` clic BGA si 0 ou 1 cible légale). Anti-chaîne inchangé ; simultanéité `Mammifères -> Reptiles -> Oiseaux` (puis frontière gauche -> frontière droite pour un même Gouverneur).

2. **Décompte `2B_PALETS` + Versos muets par Famille (`Option F1`) :**
   - Au Décompte final, chaque palet Forêt encore présent sur un rayon (**Arbre debout** OU **Souche**) vaut **1 point** (parcelle vide = 0).
   - **Versos muets `Option F1` :** Rêves (`R1..R10`) = **`0`** · Gardiens (`G1..G15`) = **`+1`** · Nids (`M1..M5`) = **`+2`**.
   - Chaque tuile en `REPOUSSE` rend ses Arbres au rayon non rasé (`>= 1` parcelle boisée) de son **Gouverneur**, plafonné aux palets perdus par ce rayon (`score_rayon <= 11`).
   - **`R6:A` (*Petite Fille*) :** si ce Rêve est Actif ou en Repousse au Décompte final, chaque rayon non rasé portant `>= 1` Insecte récupère `+1` Arbre perdu (`score_rayon <= 11`).

### 2.3. Réglages de fluidité du Cœur (Rêves, Tambour, Oiseaux, Nids, Éveil)

1. **Rêves & Sommeil (1A) :** pose d'un Rêve bâti sur la **case sans Rêve la plus à droite** (`6 -> 1`) ; `Glisser` saute sur la **première case sans Rêve à gauche** (ou Enracine en `REPOUSSE` s'il n'y en a plus) ; sans Étouffement, un Rêve défendu applique son texte puis **Glisse d'1 case par occupant** (`1` ou `2` fois) ; `Sommeil du Patron` atteint à l'Étape 5.2 dès que **tous les Rêves de la table sont en `REPOUSSE`** (`2` ou `4`).
2. **Tambour & accessoires sur Rêve unifiés (1B) :** tout accessoire sur Rêve (`Tambour`, `Piège` de `G9:B`, `Insecte` de `M4:A`) occupe `1` des 2 places, vaut `1` Défenseur de son Peuple et rentre en réserve à la Clôture. Le `Tambour` accompagne un Défenseur Humain sur un Rêve ayant ses 2 places libres (plus de glissement bonus séparé).
3. **Rythme BGA (1C) :** choix du dé des Oiseaux intégré **pendant la 2e vague muette** (`0` arrêt post-vague 2) ; Éclosion standard d'un Nid actif **sur sa propre parcelle** (`0` clic).
4. **Éveil Animal (1D) :** le *Témoin d'Éveil* ne se couche que lors d'une **Percée sur le rayon d'un Peuple Animal** (`M, R, O`).

### 2.4. Catalogue des 30 Tuiles (21 intactes, 4 harmonisées, 5 retouchées)

- **`G7:A_CUIRASSE` (*Le Tapir*, remplace `G7:B`) :** à chaque activation, si le `Duel` est en réserve, les Mammifères peuvent le poser sur une parcelle avec `>= 1` Souche de sa frontière (persiste au Ménage tant qu'aucun combat n'y a eu lieu) : `+1` défense au 1er combat, et en cas de Percée lors de ce combat **aucune Souche n'y est retirée** (même en Coupe rase), puis retour du Duel en réserve.
- **`R8:A_RACINES` (*La Mère des Eaux Noires*, remplace `R8:B`, loi continue) :** tant que ce Rêve est actif, sur ses 2 rayons, chaque `Souche` présente sur une parcelle ajoute **`+1` en défense** à tous les combats sur cette parcelle (non consommée).
- **`G12:A_CRI` (*L'Ibijau*, remplace `G12:C`) :** à l'activation, peut `Altérer` l'Abatteuse de chacun de ses 2 rayons puis s'`Enraciner` aussitôt.
- **`R2:A_SEVE` (*L'Aïeule d'Écorce*, remplace `R2:B`, loi continue) :** tant que ce Rêve est actif, tout Rêve qui `Étouffe` un jeton Machine `Altère` aussi cette machine, même sans Défenseur des Entités.
- **`G13:A_LOCAL` (*Le Tamanoir*, remplace `G13:A` global) :** remet en réserve tous les `Insectes` présents sur la parcelle de `cette machine`, qui `Recule` d'`1 + nb_insectes_avalés` parcelles boisées (`0` clic en `GARDE`/`RIPOSTE`).
- **Harmonisations :** `G2:A` (*Caïman*) capture le jeton s'il est visible hors du sac ou vient d'être Étouffé ; `G1:B` (*Jaguar*) et `G8:B` (*Boto*) reprennent un socle libre au retour du sac ; `G5:A` (*Iguane*) garde son guetteur sur sa frontière ; `R1:C` (*Chamane*) Altère 1 machine `H` ou `E` quand il agit avec le `Tambour` ; `R7:C` & `M5:B` utilisent le nouveau `Glisser`.

---

## 3. Les 4 Sondes Comparatives Appariées (`NORMAL`, 2 364 parties / sonde, mêmes graines)

1. **`SONDE_P0_RAYON_22223` (vs `RAYON_12233` du tronc) :** teste l'ancien profil `[2, 2, 2, 2, 3]` sur les 4 mêmes départs `1-2 / 2-3 / 2-4 / 3-4` pour mesurer le gain réel de `1-2-2-3-3` sur l'étagement des difficultés, le volume de Souches créées en parcelle 4 et l'écart de dégâts Abatteuse / Bulldozer.
2. **`SONDE_M1_ENGAGEMENT_FIN_E2` :** avance le placement des jetons Machine (et du *Boto* pioché) sur les cases `1..6` dès l'ouverture des paravents (fin Étape 2, avant Étape 3 Constructions) ; mesurer l'effet sur le choix de socle et l'apport Leave-One-Out de `G2:A` (*Caïman*) et `G4:A` (*Harpie*).
3. **`SONDE_F2_VERSOS_GRADUES` :** remplace `Option F1` par les budgets gradués (`Oniriques: 0,0,0,+1,+1` ; `Animaux: 0,+1,+1,+1,+2` ; `Essaim: +1,+1,+2,+2,+2`) pour contrôler l'écart d'équité d'équipe entre les 6 Peuples.
4. **`SONDE_M2_ARBRES_SEULS_F1` :** conserve les versos `Option F1` sans exiger de Souche, mais seuls les `Arbres debout` valent 1 point au Décompte final (`Souche = 0`).

---

## 4. Livrables Attendus

- Script d'orchestration CLI unique (ex. `scripts/run_campagne_temps_4bis.py`) supportant `--quick` (fumée locale) et `--full --workers 8` (VM PyPy).
- Suite `pytest` + `verify_lot.py` au vert (`invariant_violations == 0`, `chiral_max_diff == 0.0000` sur `9.4c-scelle` ET sur `9.5a_candidat`).
- `rapport_verif_temps_4bis_candidat.md` + `digest_temps_4bis_candidat.json` couvrant :
  - **Volet 1 :** les 4 difficultés `1-2 / 2-3 / 2-4 / 3-4` avec `% >= 7N`, déciles `P10..P90` (pour étalonner les paliers du livret), arrêts BGA réels incluant les questions de Gardiens pendant l'Assaut, Sommeil ventilé avec/sans frontière `O-E`, Éveil `3J..6J`.
  - **Volet 2 :** échelle de maîtrise (`B0..B4`), coordination muette (`C1, C2, C4`) & doctrines (`S1..S6`).
  - **Volet 3 :** horlogerie des 30 tuiles, partage `GARDE / RIPOSTE / RENFORT`, bilan Souches & écart de dégâts Abatteuse vs Bulldozer.
  - **Volet 4 :** ablation Leave-One-Out des 30 tuiles (`NORMAL`, 64 tables / tuile).
  - **Volet 5 :** tableau comparatif côte à côte des 4 sondes vs `9.5a_candidat` et `9.4c-scelle`.