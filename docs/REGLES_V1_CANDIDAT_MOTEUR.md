# Amazonia : Dernier Rempart — Ce que joue le moteur `v1_0_candidat`

Ce document décrit fidèlement l'implémentation active sous `GameConfig(ruleset_profile="v1_0_candidat")` dans `engine/candidat.py`, `engine/candidat_cards.py`, `engine/catalog_candidat.py`, `engine/fin_alternative.py` et `engine/fact_journal.py`. Il ne modifie aucun document scellé de `docs/sources_v9/`.

Le jeu historique `v1.0-rc` reste disponible par défaut sous `ruleset_profile="v1_0_rc"` (décrit dans `docs/REGLES_RC5_MOTEUR.md`) et ses 653 parties témoins demeurent strictement inchangées.

## 1. Lexique et châssis des 3 Porteurs

- **Protecteur** : 1er Peuple du lien orienté `[Protecteur -> Voisin]` ; il tranche seul tous les choix de la carte.
- **Secteur** : piste de 5 parcelles gravées `1 - 1 - 2 - 3 - 4` (la 5e parcelle à 4 arbres est le **Cœur**).
- **Lien** : chacune des 15 interfaces reliant deux voisins et portant leurs 2 Grandes Cartes.
- **Force** : valeur d'une machine au Combat (le mot **Seuil** est réservé aux pistes des cartes *Présages*).
- **Purge propre (`5.1A`)** : le profil candidat n'a ni Clairière, ni Veilleurs, ni Engagement à 4 sous-files, ni Bilan, ni Dernier Enracinement automatique, ni machine couchée, ni prêt de Mini-Tuile du Tapir, ni jeton de Percée.

### Les 6 Fiches-Paravents

| Peuple | Capacité propre |
| --- | --- |
| Mammifères | **Duel** (`1` en réserve) : `+1 Défense` si accompagné d'au moins `1` vrai Défenseur (un Duel resté seul vaut `0`). |
| Reptiles | **Piège** (`1` posé au départ en parcelle `3` + `2` en réserve = `3` total) : déclenché après l'Avance (même *Sur place*), Recule la machine d'1 parcelle boisée et remet son jeton au sac. Action d'Accalmie : *Tendre un Piège*. |
| Oiseaux | Lancent **2 dés** sous paravent ; auto-résolution à 0 clic sur un double ; sinon pré-choix secret dès la 2e vague (sans fuite des poses V2 adverses), réajustable en confirmation dès qu'au moins 1 pion est *En réflexion* à la table. |
| Humains | **Tambour d'appel** (`1` en réserve) : joignable à la pose sur un Rêve sans vrai Défenseur (`STATUS_ACTIF` en V1/V2 ou `STATUS_A_CONSTRUIRE` en V2) ; dès qu'un Rêve porte `>= 2` vrais Défenseurs (à l'issue de la vague ou via `#11`), il retourne en réserve. |
| Entités | **Anneaux** (`1` posé sur Abatteuse + `2` en réserve = `3` total, **plafond uniforme de 1 Anneau par machine**) : avant l'Avance, retire l'Anneau et remet le jeton au sac. Un Oubli de Rêve auquel participent les Entités pose 1 Anneau sur les machines Oubliées non annelées (choix Entités en cas de pénurie). |
| Insectes | **Insectes** (`1` posé au départ en parcelle `3` + `4` en réserve = `5` total) : `+1 Défense` par Insecte présent ; retournent en réserve après une Parade (sauf `#16`). |

Mise en place par défaut (`NORMAL`, mode unique `v1.0`, réglage scellé `F1` / `C3_POS_22_INS1`) : secteurs `(1, 1, 2, 3, 4)` (`11` Arbres initiaux), horloge `H0`, **Bulldozer en parcelle `2` et Abatteuse en parcelle `2`** (la parcelle `1` démarre boisée derrière elles).

## 2. Déroulement d'un tour en 4 étapes (`C.1B`, `C.2-Socle`, `C.2-Grammaire`)

1. **Étape 1 — Écoute (paravents fermés, 0 arrêt joueur)** : chaque siège pioche au plus 1 pièce (`0.3A`). **Secteur entièrement rasé (`3B`)** : aucune mise en boîte ni repioche ; si un jeton Machine d'un secteur rasé est tiré, il retourne immédiatement au sac sans dé ni repioche. *Le Patron* est posé publiquement sans repioche ni dé. Un *Défenseur infiltré* revient en main sans repioche ni Recul (`3.3A`). *#02 Le Jaguar* (`jaguar_bag_key:{tour}`) et *#08 Le Boto* (`boto_bag_key:{tour}`) sont gardés secrets sans dé (publics seulement si `#30` actif). Droits de pose figés juste après l'Écoute (`1.2A`).
2. **Étape 2 — Pose muette sans plafond (`C.1B`)** :
   - Aucune option `PASSER` volontaire tant que le joueur a un Défenseur en main et au moins une destination légale.
   - 1re vague simultanée : toute parcelle boisée de son secteur + toute Tuile `STATUS_ACTIF` (hors sac) ayant `places_en_jeu == 2`, **sans plafond**.
   - 2e vague simultanée : toute parcelle boisée de la table + toute Tuile `STATUS_ACTIF` (hors sac) à `places_en_jeu == 2` + toute Tuile `STATUS_A_CONSTRUIRE` de la table, **sans plafond**, + Tambour d'appel Humains + pré-choix dé Oiseaux.
   - Passe unique de confirmation si au moins un pion est posé *En réflexion*.
3. **Étape 3 — Ouverture & Assaut (curseur interruptible)** :
   - **Ouverture** : levée des paravents, retour en main des Défenseurs *couchés* (`3.2A`), pose des jetons Machine sur les cases `1..6` (remis au sac si secteur rasé).
   - **Écrémage `SURPLUS_OUVERTURE` (`Option 1A`)** : avant la file `01 -> 30`, pour toute Tuile `STATUS_ACTIF` hors `#21` portant `> 2` Défenseurs, le Protecteur choisit quelle paire triée de couleurs `(peuple_a, peuple_b)` conserver (auto-résolu à 0 clic si paire unique ou si toutes les paires d'un Rêve `#22..#30` ont la même participation d'Entités). Les pions non retenus vont en `surplus_debout[seat]` (exclus de l'Accalmie / Dernière Accalmie, rendus en main au Ménage).
   - **File des effets `OUVERTURE` (`01 -> 30`)** : grammaire `Impératif` (sans `PASSER` si `>= 1` cible légale ; auto-résolu à 0 clic si cible unique) vs `Vous pouvez` (`PASSER` inclus).
   - **Assaut (`1 -> 6`)** : Temps 1 (Rêve : Oubli en `1..5` si 2 vrais Défenseurs — ou 1 vrai + Tambour sur `#29` — plafond d'1 Anneau Entités + choix `ENTITES_ANNEAU_PENURIE` si pénurie, puis Glissement gauche et Enracinement si dépasse 1) ; Temps 2 (Machines : si secteur rasé en cours d'Assaut, second jeton remis au sac sans Combat `3B` ; sinon Anneau -> Avance `0.2B` ou Recul `#26` -> Piège -> Combat -> interruption **Tenir coûte que coûte** `3.2A` -> Parade ou Percée, retour au sac). **Parcelle vidée (`Option M1`)** : toute machine présente glisse vers la 1re parcelle boisée vers le Cœur, ou à défaut vers la lisière ; tous les Nids présents (`p.nids`) retournent *À construire*. Fin d'Assaut : purge des marqueurs `PAS_INVERSES` (`#26`).
4. **Étape 4 — Clôture (ou Dernière Accalmie simultanée `1B`)** :
   - Juste après la case 6 : arrêt si le *Présage* central a atteint sa condition d'arrêt OU si les 6 cases Tactiques sont sombres (fin du Tour 7). Si `continue_after_triomphe=True` sur arrêt anticipé, la prolongation est clonée sur une branche séparée (`projected_t7_result`) sans polluer le résultat ni le journal officiels.
   - **Clôture ordinaire** : (4.1) Accalmie simultanée (pions debout hors `surplus_debout`, payeurs dédoublonnés : `S'infiltrer`, `Enraciner`, `Tendre un Piège`) -> (4.2) Constructions (toute Tuile *À construire* à `>= 2` bâtisseurs/Tambour entre *En jeu*, tous bâtisseurs rendus ; **cumul de 2 Nids autorisé sur une même parcelle `4c`**) -> (4.3) effets `CLOTURE` `01 -> 30` -> (4.4) Ménage (retour des Défenseurs debout, du `surplus_debout`, du Patron, et retournement de la case claire la plus à droite).
   - **Dernière Accalmie simultanée (`1B`) & Décompte (`1.6A`)** : fenêtre simultanée plafonnée à **1 seule action maximum par joueur** (`ENRACINER` une Tuile protégée *En jeu* avec payeur canonique dédoublonné, ou `PASSER`) -> effets `DECOMPTE` (`#07`, `#25`) -> conversions de Souches en Arbres (`+1` Gardien/Rêve Enraciné, `+2` Nid Enraciné, + bonus cartes) -> score final = Arbres debout.

## 3. Catalogue des 30 Grandes Cartes (`contracts/tiles_v1_0_candidat.json`)

Toutes les cartes ont **2 places de chantier**.

| ID | Nom | Famille | Lien `[Protecteur -> Voisin]` | Places *En jeu* | Repousse | Étiquettes | Résumé |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `#01` | Le Caïman noir | GARDIEN | Reptiles -> Mammifères | 0 | +1 | `CLOTURE`, `ASSAUT` | Pose/laisse/déplace (impératif) sur le lien ; `+1 Défense` et Recul jusqu'à 2 après Parade. |
| `#02` | Le Jaguar | GARDIEN | Mammifères -> Reptiles | 2 | +1 | `ECOUTE`, `OUVERTURE` | Peut entrer au sac (RNG séparé) ; pioché, revient *En jeu* et Oublie (impératif) 1 jeton **de la table**. |
| `#03` | L'Atèle | GARDIEN | Mammifères -> Oiseaux | 2 | +1 | `OUVERTURE` | Déploie (impératif) ensemble sur rang 4 ou 5 du lien ; peut y amener le Duel. |
| `#04` | La Harpie féroce | GARDIEN | Oiseaux -> Mammifères | 2 | +1 | `OUVERTURE` | Par Défenseur, peut Oublier 1 jeton **de la table** seul sur sa case. |
| `#05` | Le Toucan toco | GARDIEN | Oiseaux -> Reptiles | 2 | +1 | `OUVERTURE` | Facultatif ; décale ±1 case 1 jeton du lien puis déploie (choix conjoint de couleur si 2 couleurs). |
| `#06` | L'Iguane vert | GARDIEN | Reptiles -> Oiseaux | 2 | +1 | `OUVERTURE` | Impératif ; Recule (même nul en parcelle 1) 1 machine du lien puis déploie (choix conjoint de couleur si 2 couleurs). |
| `#07` | Le Tapir | GARDIEN | Mammifères -> Humains | 0 | +1 | `DECOMPTE` | `+1 Repousse` par parcelle du lien ne portant que des Souches. |
| `#08` | Le Boto | GARDIEN | Mammifères -> Entités | **0** | +1 | `ECOUTE`, `OUVERTURE` | Peut entrer au sac (`boto_bag_key`) pour poser 1 Anneau sur 1 machine non annelée du lien ; pioché, revient sur son lien et termine sa résolution. |
| `#09` | L'Anaconda vert | GARDIEN | Reptiles -> Humains | 2 | +1 | `OUVERTURE` | Bloque l'Avance d'1 machine du lien et y déploie tous ses Défenseurs. |
| `#10` | La Matamata | GARDIEN | Reptiles -> Entités | 0 | +1 | `CLOTURE`, `ASSAUT` | Pose (impératif à l'entrée *En jeu*) ; absorbe 1 Percée (0 dégât, ni Parade, Patron conservé) puis *À construire*. |
| `#11` | L'Ara rouge | GARDIEN | Oiseaux -> Humains | 2 | +1 | `OUVERTURE` | Impératif ; déploie (choix conjoint de couleur si 2 couleurs) sur le lien ou sur un Rêve Humains (sans plafond sur `#21`). |
| `#12` | L'Ibijau | GARDIEN | Oiseaux -> Entités | **0** | +1 | `OUVERTURE` | Facultatif ; échange de case 2 jetons Machine sur des cases différentes (`>= 1` de ce lien). |
| `#13` | Le Tamanoir | GARDIEN | Mammifères -> Insectes | **0** | +1 | `OUVERTURE` | Facultatif ; rend 1 Insecte de ce lien en réserve pour Reculer effectivement d'1 parcelle boisée 1 machine de ce lien. |
| `#14` | Le Téju | GARDIEN | Reptiles -> Insectes | 2 | +1 | `OUVERTURE` | Déploie (impératif) ensemble ; peut échanger 1 Piège du lien contre 1 ou 2 Insectes de réserve. |
| `#15` | Le Colibri | GARDIEN | Oiseaux -> Insectes | **0** | +1 | `OUVERTURE` | Facultatif ; décale d'1 case vers la gauche 1 jeton Machine de ce lien (cases `2..6`) pour poser 1 Insecte de la réserve sur une parcelle boisée de ce lien. |
| `#16` | La Termitière-Cathédrale | NID | Insectes -> Mammifères | 0 | +2 | `CLOTURE`, `ASSAUT` | Ponte ; maintient tous ses Insectes après Parade sur sa parcelle. |
| `#17` | Le Bivouac des Légionnaires | NID | Insectes -> Reptiles | 0 | +2 | `CLOTURE`, `OUVERTURE` | Ponte ; facultatif, 2 Insectes d'ici pour Oublier 1 jeton **de la table** et se déplacer sous cette machine (y compris hors lien ou avec un autre Nid). |
| `#18` | Le Guêpier des Hautes Cimes | NID | Insectes -> Oiseaux | 0 | +2 | `CLOTURE` | Unique Ponte libre en Clôture (remplace la Ponte ordinaire) : pose 1 Insecte de la réserve sur n'importe quelle parcelle boisée de ce lien. |
| `#19` | La Ruche des Mélipones | NID | Insectes -> Humains | 0 | +2 | `CLOTURE`, `OUVERTURE` | Ponte ; rend 1 Insecte d'ici pour Oublier 1 jeton du lien seul sur sa case. |
| `#20` | Les Jardins des Coupe-Feuilles | NID | Insectes -> Entités | 0 | +2 | `CLOTURE`, `OUVERTURE` | Ponte ; 1 Insecte : Oubli sous Anneau, OU 2 Insectes : pose 1 Anneau. |
| `#21` | Le Rêve de la Guerrière | REVE | Humains -> Mammifères | 2 | +1 | `OUVERTURE` | Ralliement sans plafond ; déploie ensemble les `k` Défenseurs sur 1 parcelle boisée **de la table**, ou `PASSER` (avec écrémage si `> 2`). |
| `#22` | Le Rêve de l'Activiste | REVE | Humains -> Reptiles | 2 | +1 | `OUVERTURE` | Pose 1 Piège (réserve ou déplacé) sur une parcelle sans Piège du lien. |
| `#23` | Le Rêve de la Cheffe | REVE | Humains -> Oiseaux | 2 | +1 | `OUVERTURE` | 2 places prises : peut mettre *En jeu* 1 tuile *À construire* **de la table** (relais immédiat Protecteur pour `#01`, `#10` ou Nid). |
| `#24` | Le Rêve du Chamane | REVE | Humains -> Entités | 2 | +1 | `OUVERTURE` | Déplace sur sa case 1 jeton Machine d'une autre case **de la table**. |
| `#25` | Le Rêve de la Petite Fille | REVE | Humains -> Insectes | 2 | +1 | `DECOMPTE` | `+1 Repousse` par Insecte **de la table** encore en forêt. |
| `#26` | L'Esprit aux Pas Inversés | REVE | Entités -> Mammifères | 2 | +1 | `OUVERTURE`, `ASSAUT` | Inverse l'Avance d'1 machine du lien ayant un jeton sur une case à `avance > 0` (`DEVANT`/`AU_LOIN`) ; purgé en fin d'Assaut. |
| `#27` | La Mère des Eaux Noires | REVE | Entités -> Reptiles | 2 | +1 | `OUVERTURE` | Échange sur le lien 1 Piège contre 1 Anneau ou 1 Anneau contre 1 Piège. |
| `#28` | Le Siffleur des Brumes | REVE | Entités -> Oiseaux | 2 | +1 | `OUVERTURE` | Glisse vers la gauche jusqu'à la case sans Rêve choisie (`1..5`). |
| `#29` | L'Aïeule d'Écorce | REVE | Entités -> Humains | 2 | +1 | `ASSAUT` | Le Tambour compte comme un vrai Défenseur ; Glisse max 1 case libre. |
| `#30` | Le Tisseur de Lucioles | REVE | Entités -> Insectes | 2 | +1 | `ECOUTE` | Pioches et dés des Entités et Insectes visibles jusqu'à l'Ouverture. |

## 4. Les 9 *Présages* (`contracts/fin_alternative_v1.json`)

Tirage uniforme indépendant (`derived_seed("fin_alternative", scenario_seed)`) parmi les cartes dont la Tuile jumelle siège sur la table (`0` carte sur les 3 tables pures `N4-MHRE`, `N4-MHOE`, `N4-RHOE`, soit `1 158` départs forcés). Grille unique scellée **`v1.0`** (Dossier 2 Marche 3bis, sans décalage de difficulté) :

| Présage | Famille | Piste scellée `v1.0` `3J/4J/5J/6J` | Motif `S-Qualitatif` (`-2` au lieu de `-1`) |
| --- | --- | --- | --- |
| `#01` | Éveil | `8 / 10 / 13 / 14` | Parade sous Tactique *Sur place* |
| `#03` | Éveil | `11 / 13 / 14 / 15` | Parade sur parcelle de rang 4 ou 5 (Cœur) |
| `#05` | Éveil | `7 / 11 / 13 / 15` | Parade sous Tactique *Au loin* |
| `#13` | Éveil | `12 / 15 / 16 / 16` | Parade contre une *Abatteuse* |
| `#14` | Éveil | `8 / 11 / 15 / 16` | Parade contre un *Bulldozer* |
| `#15` | Éveil | `12 / 13 / 16 / 16` | Parade sous Tactique *Devant* |
| `#19` | Sommeil | `9 / 11 / 12 / 13` | Jeton Oublié seul sur sa case |
| `#20` | Sommeil | `6 / 8 / 10 / 11` | Jeton *Bulldozer* Oublié |
| `#29` | Sommeil | `7 / 9 / 11 / 13` | Jeton *Abatteuse* Oublié |

Condition d'arrêt en fin d'Assaut (après la case 6) : `remaining <= 0`, OU `remaining == 1` avec la Tuile jumelle **Enracinée**. Aux Tours 1 à 6, l'issue est `TRIOMPHE_EVEIL` ou `TRIOMPHE_SOMMEIL` (`presage_atteint_tour7 = False`, prolongation clonée dans `projected_t7`). Au Tour 7, l'issue est toujours `DECOMPTE_FINAL` (`projected_t7 = None`), et `presage_atteint_tour7` vaut `True` si la condition du Présage est atteinte en fin d'Assaut T7.

## 5. Options du remaniement du 31 décembre 2026 (éteintes par défaut)

Sept options de `GameConfig` : six décidées par l'auteur le 31 décembre 2026 pour être mesurées en campagne, la septième (`oubli_deux_peuples`) mise à l'essai le 1er janvier 2027. **Toutes sont éteintes par défaut : le candidat scellé joue exactement comme avant** (653 parties témoins identiques). Le détail des décisions et des hypothèses prises à l'écriture est dans `docs/JOURNAL_DECISIONS_REMANIEMENT.md`.

| Option | Défaut | Allumée, ce que joue le moteur |
| --- | --- | --- |
| `tenir_coute_que_coute` | `True` | À `False`, l'interruption **Tenir coûte que coûte** n'est plus proposée : à 1 point de la Force, le Combat est une Percée. |
| `deux_presages` | `False` | À la mise en place, 1 *Présage* d'Éveil et 1 *Présage* de Sommeil sont tirés, chacun parmi les éligibles de sa famille (`0`, `1` ou `2` *Présages* selon la table). Le premier accompli arrête la partie. Chaque *Présage* garde sa Tuile jumelle. |
| `eveil_seuil_palets` | `None` | Grille `[3J, 4J, 5J, 6J]`. Un *Présage* d'Éveil ne s'accomplit que si, en plus de sa piste de Parades, le nombre de palets (Arbres et Souches) retirés des plateaux depuis le début a atteint ce Seuil. Le compteur est relevé en fin d'Assaut et ne redescend jamais. |
| `coups_d_eclat` | `True` | À `False`, le motif `S-Qualitatif` est ignoré : toute Parade et tout Oubli valent `-1`. |
| `harpie_une_proie` | `False` | `#04` La Harpie féroce Oublie au plus 1 jeton par tour, quel que soit le nombre de Défenseurs présents (portée « de la table » et condition « seul sur sa case » inchangées). |
| `piege_sur_demande` | `False` | *Tendre un Piège* (depuis la réserve ou par déplacement) n'est possible que sur une parcelle où se tient un Défenseur du Peuple auquel appartient le secteur. Les Cartes qui posent ou échangent un Piège et le Piège de départ ne changent pas. |
| `oubli_deux_peuples` | `False` | Essai du 1er janvier 2027. Un Rêve n'Oublie que s'il est servi par deux Défenseurs de **Peuples différents**. Servi par deux Défenseurs du même Peuple, il glisse de deux cases sans Oublier, et aucun pion Oubli n'est retiré. Hypothèse à valider : l'exception de `#29` *L'Aïeule d'Écorce* (un Défenseur et le Tambour) est gardée. Les Cartes qui Oublient ne sont pas touchées. |

`PlayerObservation` expose le second *Présage* (`central_bis_card_id`, `central_bis_remaining`, `central_bis_initial_steps`) et le compteur `palets_retires`. Le journal M0.1 ajoute `presage_bis_*` et `eveil_seuil_palets` aux métadonnées, `presage_bis_restant` et `palets_retires` à chaque tour, seulement quand l'option correspondante est allumée.

## 6. La protection du Gardien (second remaniement du 31 décembre 2026, éteinte par défaut)

Cinq options de `GameConfig`, décidées par l'auteur le 31 décembre 2026 après la campagne 1 (`docs/RAPPORT_REMANIEMENT_CAMPAGNE_1.md`). **Toutes sont éteintes par défaut : le candidat scellé joue exactement comme avant** (653 parties témoins identiques). Décisions et hypothèses : `docs/JOURNAL_DECISIONS_REMANIEMENT.md`, section 6.

| Option | Défaut | Allumée, ce que joue le moteur |
| --- | --- | --- |
| `protection_gardien` | `False` | Chaque Gardien bâti (*En jeu* ou Enraciné, hors sac) porte un **emplacement de protection** pour 1 Défenseur. Voir le déroulé ci-dessous. |
| `eveil_compte` | `"PARADES"` | À `"PROTEGES"` (exige `protection_gardien`), la piste d'un *Présage* d'Éveil n'avance plus à chaque Parade : elle avance d'1 cran par Défenseur protégé présent dans une Parade réussie. Les Seuils se donnent par `presage_seuils_override`. Le cran offert par une Jumelle Enracinée demeure. |
| `eveil_insectes` | `False` | Variante (exige `eveil_compte="PROTEGES"`) : chaque Insecte présent dans une Parade réussie avance aussi la piste d'1 cran. |
| `marqueur_jusqu_a_parade` | `False` | Variante de la protection (exige `protection_gardien`) : le marqueur se garde jusqu'à la prochaine Parade réussie. Voir « Variante du marqueur gardé » ci-dessous. |
| `jumelle_cran` | `True` | À `False`, une Jumelle Enracinée n'offre plus le dernier cran : un *Présage* ne s'accomplit qu'à `remaining <= 0`. Vaut pour l'Éveil comme pour le Sommeil. |

**Déroulé de la protection.**
1. **Pose (1re ou 2e vague).** Un Défenseur tenu en main peut être posé sur un emplacement de protection libre : action `("PROTEGER", tuile)`. Tout Peuple peut se poser sur tout Gardien bâti. Le Gardien garde son pouvoir. Si deux Peuples visent le même emplacement dans la même vague, le premier dans l'ordre universel le garde ; le pion de l'autre part en `surplus_debout` et lui revient au Ménage.
2. **Ménage.** Les Défenseurs posés sur un emplacement de protection ne rentrent pas en main. Chacun reçoit un marqueur « protégé » (opération `MARQUEUR_PROTEGE`). Si son Gardien est retourné *À construire*, le Défenseur rentre en main sans marqueur.
3. **Tours suivants.** Un Défenseur marqué peut sortir en forêt — action `("FORET", secteur, parcelle, False, tuile)`, à cinq éléments — ou rester sur sa Carte (`("PASSER",)`). Il sort en 1re vague dans son propre secteur, ou en 2e vague sur toute parcelle boisée si son joueur n'a plus de pion en main. Les droits de pose comptent les pions en main et les protégés marqués. L'emplacement est libre dès la vague suivante.
4. **Assaut.** Un protégé sorti compte double : `+1 Défense` sur sa parcelle, à chaque Combat du tour. Le détail des opérations `PARADE` et `PERCEE` porte `proteges=k`.
5. **Ménage suivant.** Le protégé sorti rentre en main comme les autres ; son marqueur est rendu, qu'il ait combattu ou non.

**Variante du marqueur gardé (`marqueur_jusqu_a_parade`).** Les étapes 2 à 5 deviennent :
- **Ménage.** Le Défenseur posé sur un emplacement de protection rentre en main, et son joueur reçoit un marqueur (deux au plus par joueur). L'emplacement est libre.
- **Pose.** Un marqueur détenu se joue avec une pose en forêt d'un Défenseur tenu en main, en 1re ou 2e vague, sans le Duel : action `("FORET", secteur, parcelle, False, "MARQUEUR")`. Un marqueur par pose.
- **Assaut.** Le marqueur vaut `+1 Défense` sur sa parcelle. À la première Parade réussie sur cette parcelle, il est défaussé et compte pour 1 cran d'Éveil (avec `eveil_compte="PROTEGES"`). Un second Combat sur la même parcelle ne compte plus double.
- **Ménage suivant.** Un marqueur posé qui n'a pas paré reste à son joueur.

`PlayerObservation` expose aussi `marqueurs` (par siège) et `proteges_sieges` ; le journal ajoute `marqueurs` à chaque tour.

`PlayerObservation` expose `protection` (tuile, siège, marqué) et `proteges_foret` (parcelle, nombre de protégés sortis). Le journal M0.1 ajoute `protection_gardien`, `eveil_compte` et `eveil_insectes` aux métadonnées, `protection` à chaque tour, et les opérations `POSE_VAGUE1_PROTECTION`, `POSE_VAGUE2_PROTECTION`, `PROTECTION_MANQUEE`, `MARQUEUR_PROTEGE` et `SORTIE_PROTEGE`. L'invariant de conservation des Défenseurs compte les pions sous protection.

## 7. Le mini-plateau des fins anticipées (règle à l'essai du 1er janvier 2027, éteinte par défaut)

Onze options de `GameConfig`, décidées par l'auteur le 1er janvier 2027, et quatre autres mises à l'essai le 2 janvier (`zone_a_par_tour`, puis les jauges : `jauge_max`, `poids_jeton`, `poids_pion`). **Toutes sont éteintes par défaut : le candidat scellé joue exactement comme avant** (653 parties témoins identiques). Décisions et hypothèses : `docs/JOURNAL_DECISIONS_REMANIEMENT.md`, section 8. Mesures locales qui ont précédé l'écriture : `docs/SONDE_MINI_PLATEAU.md`.

| Option | Défaut | Allumée, ce que joue le moteur |
| --- | --- | --- |
| `jeton_special` | `False` | Variante de la protection (exige `protection_gardien`, exclut `marqueur_jusqu_a_parade`) : le Défenseur posé sur un Gardien y reste **en consigne** et son joueur prend un **jeton spécial**. Voir le déroulé ci-dessous. |
| `jeton_reserve` | `"GARDIEN"` | À qui sont les jetons. `"GARDIEN"` (règle adoptée le 1er janvier 2027) : chaque Carte Gardien apporte ses propres jetons. `"PEUPLE"` (variante) : chaque Peuple a sa réserve. |
| `jetons_par_gardien` | `2` | Avec `jeton_reserve="GARDIEN"` : jetons posés sur chaque Carte Gardien, pour toute la partie. |
| `jetons_par_peuple` | `2` | Avec `jeton_reserve="PEUPLE"` : réserve de jetons spéciaux de chaque Peuple, pour toute la partie. |
| `jeton_usage_unique` | `False` | Variante : tout jeton engagé en forêt quitte le jeu à la fin du tour, même sans Parade, et son Défenseur revient lui aussi. |
| `pions_oubli` | `None` | Grille `[case 1, …, case 6]` de pions Oubli posés sur la Piste des Tactiques. Chaque Oubli retire un pion de sa case ; sans pion, plus d'Oubli. |
| `mini_plateau` | `False` | Quatre zones : A, B, Éveil, Sommeil. La partie s'arrête quand B est pleine et qu'une zone de fin ouverte est pleine. Les *Présages* et leurs Jumelles sont hors jeu : aucun n'est tiré, même si `central_card_override` en nomme un. |
| `zone_a` | `(3, 4, 5, 6)` | Emplacements de la zone A à `3J / 4J / 5J / 6J`. Réglage provisoire. |
| `zone_a_par_tour` | `None` | Essai du 2 janvier 2027 : une limite de zone A propre à chaque tour, `[Tour 1, …, Tour 6]`, la même à toutes les tables. Remplace `zone_a`. Le Tour 7 garde la limite du Tour 6. |
| `jauge_max` | `None` | Essai du 2 janvier 2027, les jauges : maximum de palets perdus à chaque tour, `[Tour 1, …, Tour 6]`. À la fin de l'Assaut, chaque palet perdu **en moins** pose un marqueur sur chaque jauge de fin ouverte ; maximum atteint, le tour n'apporte rien. `zone_eveil` et `zone_sommeil` donnent la hauteur des jauges. Il n'y a plus de zone B : une jauge pleine arrête la partie. |
| `poids_jeton`, `poids_pion` | `1` | Avec les jauges : marqueurs posés par un jeton spécial qui pare, ou par un pion Oubli pris. |
| `zone_b` | `(5, 5, 5, 5)` | Emplacements de la zone B. Réglage provisoire. |
| `zone_eveil` | `(2, 2, 2, 2)` | Emplacements de la zone Éveil ; `0` ferme cette fin. Réglage provisoire. |
| `zone_sommeil` | `(5, 5, 5, 5)` | Emplacements de la zone Sommeil ; `0` ferme cette fin. Réglage provisoire. |

Les trois règles sont indépendantes : le jeton spécial et les pions Oubli appartiennent au jeu de base et se jouent sans le mini-plateau.

**Réglage recommandé par la seconde campagne, non adopté** (`docs/CAMPAGNE_2_MINI_PLATEAU.md`) : `zone_a=(4, 4, 4, 4)`, `zone_b=(5, 5, 5, 5)`, `zone_eveil=(2, 2, 2, 2)`, `zone_sommeil=(5, 5, 5, 5)`, `pions_oubli=(1, 1, 1, 1, 1, 0)`, `jetons_par_gardien=2`, `jeton_usage_unique=False`. Les défauts du tableau restent ceux du premier essai tant que l'auteur n'a pas choisi.

**Déroulé du jeton spécial.**
1. **Consigne (1re ou 2e vague).** Un Défenseur tenu en main se pose sur l'emplacement libre d'un Gardien bâti : action `("PROTEGER", tuile)`, la même que pour la protection. Elle n'est offerte que si cette Carte Gardien porte encore un jeton (variante `jeton_reserve="PEUPLE"` : si son Peuple a encore un jeton en réserve). Le Gardien garde son pouvoir.
2. **Ménage.** Le Défenseur reste sur le Gardien, en consigne. Son joueur prend un jeton sur la Carte Gardien (opération `JETON_PRIS` ; dans la variante, dans la réserve de son Peuple). L'emplacement reste occupé tant que ce jeton n'a pas quitté le jeu : une Carte Gardien sert donc ses deux jetons l'un après l'autre, à n'importe quel joueur, puis se ferme à la consigne. Son pouvoir, lui, continue.
3. **Pose du jeton, aux tours suivants.** Le jeton se pose seul, à la place d'un Défenseur, en forêt seulement : action `("FORET", secteur, parcelle, False, tuile)`, où `tuile` nomme le Gardien de sa consigne. Dans son propre secteur en 1re vague, sur toute parcelle boisée en 2e. Jamais avec le Duel. Il n'est jamais obligatoire : un joueur qui n'a plus que des jetons en main peut passer.
4. **Assaut.** Un jeton vaut `+2 Défense` sur sa parcelle, seul ou non. Ce n'est pas un Défenseur : il n'accompagne pas le Duel, ne compte pas pour le Piège sur demande et ne fait aucune action d'Accalmie. À la première Parade réussie de sa parcelle, il est compté (opération `JETON_PARE`) ; il défend encore cette parcelle jusqu'au Ménage.
5. **Ménage.** Un jeton qui a paré quitte le jeu, et son Défenseur revient en main (`RETOUR_CONSIGNE`). Un jeton qui n'a pas paré revient en main (`JETON_REPRIS`) ; avec `jeton_usage_unique`, il est défaussé (`JETON_DEFAUSSE`) et son Défenseur revient. Un Gardien retourné *À construire* rend son Défenseur, et son jeton non joué retourne à la réserve.

**Pions Oubli.**
- **Rêve.** Un Rêve servi par deux Défenseurs n'Oublie que si sa case porte un pion Oubli. Un seul pion est retiré, et toutes les machines de la case sont Oubliées (`PION_OUBLI`, `cause=REVE`). Sans machine sur la case, aucun pion n'est retiré. Sur une case sans pion, le Rêve glisse sans Oublier.
- **Case 6.** Sans cette option, un Rêve n'Oublie jamais en case 6. Avec elle, la case n'a plus de règle à part : c'est la présence d'un pion qui décide.
- **Cartes.** `#02`, `#04`, `#17`, `#19` et `#20` ne peuvent Oublier qu'un jeton Machine dont la case porte un pion ; elles en retirent un (`PION_OUBLI`, `cause=CARTE`). Les cibles sans pion ne sont pas proposées.
- **Destination.** Le pion retiré va dans la zone Sommeil si elle est ouverte et s'il y reste une place, sinon dans la boîte.

**Mini-plateau.**
- **Fins ouvertes.** L'Éveil de la Forêt est ouvert s'il y a des Mammifères, des Reptiles ou des Oiseaux à la table ; le Sommeil du Patron, s'il y a des Humains ou des Entités. Les Insectes n'ouvrent rien.
- **Zone A, pendant le tour.** Tout palet qui quitte un secteur, Arbre ou Souche, est compté dans A. Un Arbre abattu en Souche reste dans son secteur et ne compte pas.
- **Zone Éveil.** Chaque jeton spécial qui réussit une Parade y prend une place, dès le début de la partie (`destination=ZONE_EVEIL`). Zone pleine ou fin fermée : il va dans la boîte.
- **Fin de l'Assaut, après la case 6.** Si A est pleine, rien n'avance (`ZONE_A_PLEINE`). Sinon, un Arbre va dans B (`ARBRE_ZONE_B`) ; si B est déjà pleine, un Arbre va dans chaque zone de fin ouverte où il reste une place (`ARBRE_ZONE_EVEIL`, `ARBRE_ZONE_SOMMEIL`), mêlé aux jetons ou aux pions. A est vidée dans tous les cas.
- **Arrêt.** Juste après, la partie s'arrête si B est pleine et si une zone de fin ouverte est pleine. Aux Tours 1 à 6, l'issue est `TRIOMPHE_EVEIL` ou `TRIOMPHE_SOMMEIL`, suivie de la Dernière Accalmie et du Décompte final habituel. Avec `continue_after_triomphe`, la prolongation jusqu'au Tour 7 est clonée comme pour les *Présages*.

`PlayerObservation` expose `fins` (`None` tant que ces options sont éteintes) : réserve de jetons par siège, jetons sortis et perdus, jetons posés ce tour-ci par parcelle (pas encore parés, puis parés), pions Oubli restants par case, et le remplissage des zones A, B, Éveil et Sommeil. Un jeton « en main » est une consigne marquée de `protection` dont le jeton n'est pas posé. Le journal M0.1 ajoute `jeton_special`, `jetons_par_peuple`, `jeton_usage_unique`, `pions_oubli`, `mini_plateau` et la taille des quatre zones aux métadonnées, `fins` à chaque tour, et `jetons_speciaux=k` au détail des Combats. Les invariants vérifient la conservation des jetons spéciaux et des pions Oubli.

## 8. Les *Présages* et les Cartes à l'essai (règle à l'essai du 2 janvier 2027, éteinte par défaut)

Écrit sur accord de l'auteur du 2 janvier 2027 (`docs/JOURNAL_DECISIONS_REMANIEMENT.md`, section 9). **Rien n'est adopté.** Tout est éteint par défaut : les 653 parties témoins sont identiques. Code : `engine/essai.py`, `engine/candidat.py`, `engine/candidat_cards.py`. Tests : `tests/test_essai_presages_cartes.py`.

Ces options exigent `jeton_special`, `pions_oubli`, `mini_plateau` et `jauge_max` (section 7). Base de réglage : jauges de 22 (Éveil) et 25 (Sommeil), 4 palets perdus au plus par tour, 3 marqueurs pour un jeton spécial, 2 pour un pion Oubli, un pion sur chacune des cases 1 à 5.

| Option | Défaut | Allumée, ce que joue le moteur |
| --- | --- | --- |
| `presages_ouvrent` | `False` | Au Tour 1, un *Présage* d'Éveil et un de Sommeil sont tirés parmi ceux dont la Jumelle est à la table. Chacun ouvre sa fin. Une fin sans *Présage* reste fermée : ses jetons et ses pions se jouent, sans jauge. |
| `presages_effets` | `()` | *Présages* dont l'effet joue : `"TOUS"` ou une liste. Vide : ils ouvrent seulement. |
| `presages_imposes` | `()` | Instrument de mesure : *Présages* pris d'office aux tables où ils sont possibles. |
| `epargner_pion` | `False` | À la fin de l'Ouverture, le Protecteur d'un Rêve servi par deux Défenseurs peut épargner le pion Oubli de sa case (demande `CAND_EPARGNER_PION`). Le Rêve n'Oublie pas et glisse normalement. |
| `cartes_remodelees` | `()` | Cartes jouées avec leur nouveau texte : `"TOUTES"` ou une liste. |
| `gardiens_deja_batis` | `()` | Instrument de mesure, jamais une règle : Gardiens posés *En jeu* dès le départ, pour comparer deux textes sur les mêmes parties. |

Tables : 138 tirent deux *Présages*, 49 un seul d'Éveil, 7 un seul de Sommeil, et 3 reçoivent les deux *Présages* spéciaux.

**Deux lois.** Aucun Arbre ne repousse avant le Décompte. Aucun effet imprévisible ne touche, en plein Assaut, un jeton Machine qui n'a pas encore agi.

### 8.1 Effets des *Présages*

Un effet donne son bonus **une fois par Parade**, même avec deux jetons. Un jeton spécial n'est compté qu'à sa première Parade du tour.

| *Présage* | Effet joué |
| --- | --- |
| Éveil, `#01` Le Reflux | 1 marqueur par pas réellement Reculé pendant l'Assaut : 2 sur la parcelle du Caïman, 1 par Piège, 1 par pas de l'Esprit aux Pas Inversés. |
| Éveil, `#03` La Haute Futaie | Un jeton vaut en Défense le nombre d'Arbres debout de sa parcelle (1 au moins) au lieu de 2. S'il pare : 1 marqueur par Arbre debout à partir du troisième. |
| Éveil, `#05` Le Perchoir | Pose `("PERCHER", case, tuile)`, en 1re ou 2e vague : le jeton va sur une case de la Piste et n'ajoute aucune Défense. À la première Parade d'une machine de cette case, les jetons perchés vont sur la jauge ; 2 marqueurs par autre machine de la case parée. Sans Parade, le jeton revient en main. |
| Éveil, `#13` Sur le Fil | 2 marqueurs si un jeton participe à une Parade où la Défense égale exactement une Force de 3 ou plus. |
| Éveil, `#14` La Fosse | Une machine qui s'arrête sur un Piège où se trouve un jeton pas encore paré ne Recule pas : le Piège est retiré, elle combat avec 2 de Force en moins (1 au moins). Parée : 2 marqueurs. |
| Éveil, `#15` Pollinisation | Parade d'un jeton sur une parcelle qui porte au moins 1 Souche : 1 marqueur, et le jeton va retourné sur la jauge. Au Décompte, chaque jeton retourné vaut 1 Repousse, qu'il y ait ou non fin anticipée. |
| Éveil spécial, L'Alliance des Deux Mondes | 3 marqueurs si un jeton participe à une Parade avec un Défenseur sauvage et un Défenseur onirique. |
| Sommeil, `#19` La Berceuse | Pose `("BERCER", secteur, parcelle)` : les Humains posent un Défenseur et le Tambour au pied d'une machine. Une machine de cette parcelle Oubliée ce tour, par un Rêve ou une Carte : 2 marqueurs, une fois par tour. |
| Sommeil, `#20` Le Chœur des Lucioles | 2 marqueurs quand un Rêve fait Oublier au moins 2 machines avec un pion. |
| Sommeil, `#29` Le Rêve Lucide | 2 marqueurs quand un Rêve servi par 2 vrais Défenseurs n'Oublie pas et que toutes les machines de sa case (au moins une) sont parées. Une machine arrêtée par un Anneau ou un Piège n'est pas parée. |
| Sommeil spécial, Le Patron s'endort | Le dé du joueur qui pioche Le Patron le place sur la Piste, à découvert. Il y compte comme une machine pour l'Oubli d'un Rêve. Oublié, il quitte le jeu et vaut 3 marqueurs. |

### 8.2 Textes des onze Cartes

| Carte | Ce que joue le moteur |
| --- | --- |
| `#02` Le Jaguar | Ouverture, le tour où il est pioché, obligatoire : Oublier 1 jeton Machine de son lien, ou `BONDIR` sur une parcelle boisée de la table, où il vaut 2 en Défense jusqu'au Ménage. Il revient ensuite sur son lien. |
| `#04` La Harpie féroce | Ouverture, facultatif : une machine seule sur sa case. `PIQUER` déploie ensemble ses Défenseurs sur une parcelle boisée du secteur de cette machine. Avec 2 Défenseurs, elle peut l'Oublier à la place. |
| `#07` Le Tapir | Clôture, facultatif : un Défenseur posé sur une parcelle du lien qui porte une Souche s'y `COUCHER`, en consigne sur le Tapir sans quitter la parcelle. Son joueur décide seul, dans l'ordre des Peuples. Tant qu'il est couché, 1 Souche ne peut pas être retirée, même par une Coupe rase ; il ne compte pas comme Défenseur. |
| `#10` La Matamata | Le Défenseur en consigne sur elle compte comme un Défenseur de sa parcelle, dès le tour de la consigne. Une Percée y est sans dégât et la renvoie *À construire*. |
| `#11` L'Ara rouge | Ouverture, obligatoire : ses Défenseurs partent un par un vers une parcelle boisée du lien, un Rêve *En jeu* des Humains, ou une consigne libre (`CONSIGNE`). Deux Défenseurs prennent deux sortes de destinations si possible. |
| `#14` Le Téju | Aucune place. Ouverture, facultatif : `MUE` échange un Piège et un Insecte de deux parcelles du lien ; celle de l'Insecte ne porte pas de Piège. |
| `#15` Le Colibri | Ouverture, facultatif : 1 jeton Machine du lien recule d'une case. Case d'arrivée sans Rêve ni autre jeton : `NECTAR_GAGNER` pose 1 Insecte sur une parcelle du lien occupée. Sinon, `NECTAR_PAYER` en rend un. Impossible si l'Insecte ne peut être ni posé ni rendu. |
| `#19` La Ruche des Mélipones | Oublier coûte 2 Insectes. La machine n'a plus besoin d'être seule sur sa case. |
| `#20` Les Jardins des Coupe-Feuilles | Un seul choix : 2 Insectes pour poser un Anneau, ou 1 Insecte et l'Anneau d'une machine pour Oublier son jeton. |
| `#22` Le Rêve de l'Activiste | Poser, déplacer ou `RETIRER` 1 Piège du lien ; ce Rêve ne fait alors pas Oublier ce tour. |
| `#29` L'Aïeule d'Écorce | Servie par 2 vrais Défenseurs (le Tambour compte) et sans Oubli : chaque machine de sa case perd 1 de Force ce tour (1 au moins). Elle ne glisse jamais de plus d'une case. |

Journal : `TIRAGE_PRESAGES`, `BONUS_PRESAGE`, `PION_EPARGNE`, `FOSSE`, `PATRON_SUR_LA_PISTE`, `POSE_VAGUEn_JETON_PERCHE`, `POSE_VAGUEn_BERCEUSE`, `TAPIR_COUCHE`, `TAPIR_SOUCHE_GARDEE`, et un nom par geste de Carte. `marche2-candidat` ajoute un bloc `essai` à chaque cellule : résultats par *Présage* tiré, gestes des onze Cartes et part des Cartes bâties.
