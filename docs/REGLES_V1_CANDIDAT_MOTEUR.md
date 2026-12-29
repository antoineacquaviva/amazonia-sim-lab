# Amazonia : Dernier Rempart — Ce que joue le moteur `v1_0_candidat`

Ce document décrit fidèlement l'implémentation active sous `GameConfig(ruleset_profile="v1_0_candidat")` dans `engine/candidat.py`, `engine/candidat_cards.py`, `engine/catalog_candidat.py`, `engine/fin_alternative.py` et `engine/fact_journal.py`. Il ne modifie aucun document scellé de `docs/sources_v9/`.

Le jeu historique `v1.0-rc` reste disponible par défaut sous `ruleset_profile="v1_0_rc"` (décrit dans `docs/REGLES_RC5_MOTEUR.md`) et ses 653 parties témoins demeurent strictement inchangées.

## 1. Lexique et châssis des 3 Porteurs

- **Protecteur** : 1er Peuple du lien orienté `[Protecteur -> Voisin]` ; il tranche seul tous les choix de la carte.
- **Secteur** : piste de 5 parcelles gravées `1 - 1 - 2 - 3 - 4` (la 5e parcelle à 4 arbres est le **Cœur**).
- **Lien** : chacune des 15 interfaces reliant deux voisins et portant leurs 2 Grandes Cartes.
- **Force** : valeur d'une machine au Combat (le mot **Seuil** est réservé aux pistes des cartes « Fin alternative »).
- **Purge propre (`5.1A`)** : le profil candidat n'a ni Clairière, ni Veilleurs, ni Engagement à 4 sous-files, ni Bilan, ni Dernier Enracinement automatique, ni machine couchée, ni prêt de Mini-Tuile du Tapir, ni jeton de Percée.

### Les 6 Fiches-Paravents

| Peuple | Capacité propre |
| --- | --- |
| Mammifères | **Duel** (`1` en réserve) : `+1 Défense` si accompagné d'au moins `1` vrai Défenseur (un Duel resté seul vaut `0`). |
| Reptiles | **Piège** (`1` posé au départ + `2` en réserve = `3` total) : déclenché après l'Avance (même *Sur place*), Recule la machine d'1 parcelle boisée et remet son jeton au sac. Action d'Accalmie : *Tendre un Piège*. |
| Oiseaux | Lancent **2 dés** sous paravent ; pré-choix secret dès la 2e vague (ajustable si posé *En réflexion*). |
| Humains | **Tambour d'appel** (`1` en réserve) : posable sur un Rêve aux 2 places libres ; tout vrai Défenseur prime et le renvoie en réserve. |
| Entités | **Anneaux** (`1` posé sur Abatteuse + `2` en réserve = `3` total) : avant l'Avance, retire l'Anneau et remet le jeton au sac. Un Oubli auquel participent les Entités pose aussi `1` Anneau (si disponible). |
| Insectes | **Insectes** (`5` total) : `+1 Défense` par Insecte présent ; retournent en réserve après une Parade (sauf `#16`). |

## 2. Déroulement d'un tour en 4 étapes

1. **Étape 1 — Écoute (paravents fermés, 0 arrêt joueur)** : chaque siège pioche 1 pièce (`0.3A`). Un jeton Machine d'un secteur rasé part définitivement en boîte avec repioche immédiate (`0.1A`). *Le Patron* est posé publiquement sans repioche ni dé. Un *Défenseur infiltré* revient en main sans repioche ni Recul (`3.3A`). *#02 Le Jaguar* (clé RNG indépendante `jaguar_bag_key:{tour}`) est gardé secret sans dé (public si `#30` actif). Droits de pose figés juste après l'Écoute (`1.2A`).
2. **Étape 2 — Pose muette (paravents fermés)** : 1re vague simultanée (forêt boisée du propre secteur + places libres de tuiles *En jeu* à 2 places) ; 2e vague simultanée (tous secteurs boisés + tuiles *À construire* + Tambour d'appel Humains + pré-choix dé Oiseaux) ; passe unique de confirmation si un pion est posé *En réflexion*. Loi unique de collision (`1.4A`) : `Protecteur -> Voisin -> Ordre universel`, repli devant sa propre Abatteuse (ou en main si secteur rasé).
3. **Étape 3 — Ouverture & Assaut (curseur interruptible)** :
   - **Ouverture** : levée des paravents, redressement et retour en main de tous les Défenseurs couchés (`3.2A`), pose des jetons Machine sur les cases `1..6`, exécution unique des cartes `OUVERTURE` dans l'ordre strict `01 -> 30` (regroupement des choix consécutifs d'un Protecteur, auto-résolution à 0 arrêt lorsqu'une action obligatoire n'a qu'1 cible légale).
   - **Assaut (`1 -> 6`)** : Temps 1 (Rêve : Oubli en `1..5` si 2 vrais Défenseurs — ou 1 vrai + Tambour sur `#29` — puis Glissement vers la gauche et Enracinement si dépasse la case 1) ; Temps 2 (Machines dans l'Ordre universel, Abatteuse avant Bulldozer : Anneau -> Avance `0.2B` ou Recul `#26` -> Piège -> Combat -> interruption **Tenir coûte que coûte** `3.2A` si `Défense == Force - 1` avec vrai Défenseur du Protecteur présent -> Parade ou Percée, retour immédiat du jeton au sac ou en boîte si secteur rasé).
4. **Étape 4 — Clôture (ou Dernière Accalmie)** :
   - Juste après la case 6 : arrêt si la carte centrale « Fin alternative » a atteint sa condition d'arrêt OU si les 6 cases Tactiques sont sombres (fin du Tour 7). Si `continue_after_triomphe=True` sur arrêt anticipé (et pas au Tour 7), la prolongation est clonée sur une branche séparée sans polluer le résultat ni le journal officiels.
   - **Clôture ordinaire** : (4.1) Accalmie simultanée (`S'infiltrer` propre secteur avec machine, `Enraciner`, `Tendre un Piège` Reptiles) -> (4.2) Constructions -> (4.3) effets `CLOTURE` `01 -> 30` -> (4.4) Ménage (les Défenseurs *couchés* restent couchés jusqu'à l'Ouverture suivante).
   - **Dernière Accalmie & Décompte (`1.6A`)** : chaque Protecteur Enracine sans plafond ses Gardiens/Nids *En jeu* à raison d'1 pion debout éligible distinct par tuile -> effets `DECOMPTE` (`#07`, `#25`) -> conversions de Souches en Arbres (`+1` Gardien/Rêve Enraciné, `+2` Nid Enraciné, + bonus cartes) -> score final = Arbres debout.

## 3. Catalogue des 30 Grandes Cartes (`contracts/tiles_v1_0_candidat.json`)

Toutes les cartes ont **2 places de chantier**.

| ID | Nom | Famille | Lien `[Protecteur -> Voisin]` | Places *En jeu* | Repousse | Étiquettes | Résumé |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `#01` | Le Caïman noir | GARDIEN | Reptiles -> Mammifères | 0 | +1 | `CLOTURE`, `ASSAUT` | Pose/déplace sur le lien ; `+1 Défense` et Recul jusqu'à 2 après Parade. |
| `#02` | Le Jaguar | GARDIEN | Mammifères -> Reptiles | 2 | +1 | `ECOUTE`, `OUVERTURE` | Entre au sac (RNG séparé) ; pioché, revient *En jeu* et Oublie 1 jeton du lien. |
| `#03` | L'Atèle | GARDIEN | Mammifères -> Oiseaux | 2 | +1 | `OUVERTURE` | Déploie ensemble sur rang 4 ou 5 du lien ; peut y amener le Duel. |
| `#04` | La Harpie féroce | GARDIEN | Oiseaux -> Mammifères | 2 | +1 | `OUVERTURE` | Par Défenseur, Oublie 1 jeton du lien seul sur sa case. |
| `#05` | Le Toucan toco | GARDIEN | Oiseaux -> Reptiles | 2 | +1 | `OUVERTURE` | Par Défenseur, décale ±1 case 1 jeton du lien puis déploie sur son secteur. |
| `#06` | L'Iguane vert | GARDIEN | Reptiles -> Oiseaux | 2 | +1 | `OUVERTURE` | Par Défenseur, Recule 1 machine du lien puis déploie sur son secteur. |
| `#07` | Le Tapir | GARDIEN | Mammifères -> Humains | 0 | +1 | `DECOMPTE` | `+1 Repousse` par parcelle du lien ne portant que des Souches. |
| `#08` | Le Boto | GARDIEN | Mammifères -> Entités | 2 | +1 | `OUVERTURE` | Pose 1 Anneau de réserve sur 1 machine du lien sans Anneau. |
| `#09` | L'Anaconda vert | GARDIEN | Reptiles -> Humains | 2 | +1 | `OUVERTURE` | Bloque l'Avance d'1 machine du lien et y déploie tous ses Défenseurs. |
| `#10` | La Matamata | GARDIEN | Reptiles -> Entités | 0 | +1 | `CLOTURE`, `ASSAUT` | Pose à son entrée ; absorbe 1 Percée (0 dégât, ni Parade, Patron conservé) puis *À construire*. |
| `#11` | L'Ara rouge | GARDIEN | Oiseaux -> Humains | 2 | +1 | `OUVERTURE` | Par Défenseur, déploie sur le lien ou sur un Rêve Humains (`#21..#25`). |
| `#12` | L'Ibijau | GARDIEN | Oiseaux -> Entités | 2 | +1 | `OUVERTURE` | Par Défenseur, Glisse d'1 case libre un Rêve Entités (`#26..#30`). |
| `#13` | Le Tamanoir | GARDIEN | Mammifères -> Insectes | 2 | +1 | `OUVERTURE` | Déploie ensemble et peut rassembler jusqu'à 2 Insectes du lien. |
| `#14` | Le Téju | GARDIEN | Reptiles -> Insectes | 2 | +1 | `OUVERTURE` | Déploie ensemble ; peut échanger 1 Piège du lien contre 1 ou 2 Insectes de réserve. |
| `#15` | Le Colibri | GARDIEN | Oiseaux -> Insectes | 2 | +1 | `OUVERTURE` | Par Défenseur (max 1/secteur), déploie et peut déplacer 1 Insecte du lien. |
| `#16` | La Termitière-Cathédrale | NID | Insectes -> Mammifères | 0 | +2 | `CLOTURE`, `ASSAUT` | Ponte ; maintient tous ses Insectes après Parade sur sa parcelle. |
| `#17` | Le Bivouac des Légionnaires | NID | Insectes -> Reptiles | 0 | +2 | `CLOTURE`, `OUVERTURE` | Ponte ; rend 2 Insectes d'ici pour Oublier 1 jeton du lien et s'y déplacer. |
| `#18` | Le Guêpier des Hautes Cimes | NID | Insectes -> Oiseaux | 0 | +2 | `CLOTURE` | Ponte libre sur n'importe quelle parcelle boisée du lien. |
| `#19` | La Ruche des Mélipones | NID | Insectes -> Humains | 0 | +2 | `CLOTURE`, `OUVERTURE` | Ponte ; rend 1 Insecte d'ici pour Oublier 1 jeton du lien seul sur sa case. |
| `#20` | Les Jardins des Coupe-Feuilles | NID | Insectes -> Entités | 0 | +2 | `CLOTURE`, `OUVERTURE` | Ponte ; 1 Insecte : Oubli sous Anneau, OU 2 Insectes : pose 1 Anneau. |
| `#21` | Le Rêve de la Guerrière | REVE | Humains -> Mammifères | 2 | +1 | `OUVERTURE` | Déploie ensemble sur le lien (Tambour éventuel en réserve). |
| `#22` | Le Rêve de l'Activiste | REVE | Humains -> Reptiles | 2 | +1 | `OUVERTURE` | Pose 1 Piège (réserve ou déplacé) sur une parcelle sans Piège du lien. |
| `#23` | Le Rêve de la Cheffe | REVE | Humains -> Oiseaux | 2 | +1 | `OUVERTURE` | 2 places prises : bâtit 1 tuile *À construire* protégée par Humains ou Oiseaux (sans retour arrière). |
| `#24` | Le Rêve du Chamane | REVE | Humains -> Entités | 2 | +1 | `OUVERTURE` | Déplace sur sa case 1 jeton Machine du lien venu d'une autre case. |
| `#25` | Le Rêve de la Petite Fille | REVE | Humains -> Insectes | 2 | +1 | `DECOMPTE` | `+1 Repousse` par Insecte encore en forêt sur ce lien. |
| `#26` | L'Esprit aux Pas Inversés | REVE | Entités -> Mammifères | 2 | +1 | `OUVERTURE`, `ASSAUT` | Par vrai Défenseur, inverse l'Avance d'1 machine du lien en Recul d'autant de pas. |
| `#27` | La Mère des Eaux Noires | REVE | Entités -> Reptiles | 2 | +1 | `OUVERTURE` | Échange sur le lien 1 Piège contre 1 Anneau ou 1 Anneau contre 1 Piège. |
| `#28` | Le Siffleur des Brumes | REVE | Entités -> Oiseaux | 2 | +1 | `OUVERTURE` | Glisse vers la gauche jusqu'à la case sans Rêve choisie (`1..5`). |
| `#29` | L'Aïeule d'Écorce | REVE | Entités -> Humains | 2 | +1 | `ASSAUT` | Le Tambour compte comme un vrai Défenseur ; Glisse max 1 case libre. |
| `#30` | Le Tisseur de Lucioles | REVE | Entités -> Insectes | 2 | +1 | `ECOUTE` | Pioches et dés des Entités et Insectes visibles jusqu'à l'Ouverture. |

## 4. Les 9 Cartes « Fin alternative » (`contracts/fin_alternative_v1.json`)

Tirage uniforme indépendant (`derived_seed("fin_alternative", scenario_seed)`) parmi les cartes dont la Jumelle siège sur la table (`0` carte sur les 3 tables pures `N4-MHRE`, `N4-MHOE`, `N4-RHOE`, soit `1 158` départs).

| Carte | Famille | Piste provisoire `3J/4J/5J/6J` | Motif `S-Qualitatif` (`-2` au lieu de `-1`) |
| --- | --- | --- | --- |
| `#01` | Éveil | `7 / 7 / 7 / 8` | Parade sous Tactique *Sur place* |
| `#03` | Éveil | `8 / 8 / 8 / 9` | Parade sur parcelle de rang 4 ou 5 (Cœur) |
| `#05` | Éveil | `6 / 7 / 9 / 9` | Parade sous Tactique *Au loin* |
| `#13` | Éveil | `8 / 8 / 9 / 10` | Parade contre une *Abatteuse* |
| `#14` | Éveil | `5 / 7 / 8 / 10` | Parade contre un *Bulldozer* |
| `#15` | Éveil | `6 / 7 / 8 / 10` | Parade sous Tactique *Devant* |
| `#19` | Sommeil | `9 / 10 / 11 / 13` | Jeton Oublié seul sur sa case |
| `#20` | Sommeil | `5 / 8 / 9 / 11` | Jeton *Bulldozer* Oublié |
| `#29` | Sommeil | `7 / 7 / 9 / 10` | Jeton *Abatteuse* Oublié |

Condition d'arrêt en fin d'Assaut (après la case 6) : `remaining <= 0`, OU `remaining == 1` avec la tuile Jumelle **Enracinée**.
