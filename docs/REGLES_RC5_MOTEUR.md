# Amazonia : Dernier Rempart — ce que joue le moteur `v1.0-rc5`

**Depuis les 24 et 26 déc. 2026, le jeu par défaut sur `main` combine « La Clairière aux Racines » (section 5 bis), le Dossier 2ter simplifié (section 5 ter) et le Maintien unifié des Défenseurs après tout Combat sur `1-1-2-3-4` (Volet 3A, section 6),** adoptés par l'auteur. Les sections 1 à 4 décrivent le jeu v1.0-rc5 d'origine, qui reste jouable en éteignant ces options ; la Clairière y remplace la Veillée des Racines, le moment du Bilan, la fin du Tour 7 et le pouvoir de deux tuiles, le Dossier 2ter y ouvre les Gardiens volontaires en 1re vague, le Tambour d'appel et l'Oubli de case entière en `1..5`, et le Volet 3A y maintient tous les Défenseurs (et le Duel) sur toute parcelle encore boisée après Parade comme après Percée.

**Statut : validée par l'auteur le 23 déc. 2026.** Cette fiche décrit le jeu tel que le moteur le simule (`engine/`, branche `main`, après correction du défaut de la décision 15). Elle est tirée du code, pas du livret. Elle ne remplace pas les documents scellés de `docs/sources_v9/` : elle sert à vérifier que le simulateur mesure bien le jeu voulu.

Trois usages :

- **Référence de mesure.** Tout chiffre produit par le simulateur porte sur ces règles, pas sur celles du livret v9. Une précision : les campagnes prolongent chaque partie jusqu'au Tour 7 même après une fin anticipée, et mesurent le score de cette partie prolongée (voir section 5).
- **Liste des écarts.** La section 8 compare le moteur au livret scellé, point par point.
- **Décisions de l'auteur.** La section 9 consigne ses réponses aux 17 points où le code ne disait pas si le moteur traduisait une décision ou une simplification.

Les règles propres à chacune des 30 tuiles restent dans `contracts/tiles_v1_0_rc1.json` (champ `summary`). Cette fiche ne décrit que leurs règles communes.

## 1. Matériel et mise en place

| Élément | Dans le moteur |
| --- | --- |
| Joueurs | 3 à 6, un Peuple chacun, en cercle. 197 tables distinctes. |
| Rayon | 5 parcelles, de la bordure (rang 1) au cœur (rang 5), gravées `1 - 1 - 2 - 3 - 4`. 11 Arbres debout par rayon. |
| Difficulté | Deux niveaux. `NORMAL` : Bulldozer au rang 1, Abatteuse au rang 2. `DIFFICILE` : Bulldozer au rang 2, Abatteuse au rang 3. Attention aux noms : le `NORMAL` du moteur a les positions du niveau « Découverte » du livret, et son `DIFFICILE` celles du « Normal » du livret. |
| Frontières | 2 tuiles par frontière, toutes À construire. Soit 2 × N tuiles en jeu. |
| Sac | 2 jetons Machine par Peuple présent, plus Le Patron. |
| Défenseurs | 2 par joueur, en main. |
| Mammifères | Duel en réserve. |
| Reptiles | 1 Piège sur la parcelle juste devant leur Abatteuse (rang 3 en Normal, rang 4 en Difficile). 1 Piège en réserve. |
| Oiseaux | 2 dés. |
| Humains | Tambour en réserve. |
| Entités | 1 anneau sur leur Abatteuse. 2 anneaux en réserve. |
| Insectes | 1 Insecte sur la parcelle de leur Abatteuse. 4 Insectes en réserve. |

### La Piste des Tactiques

| Case | Face claire | Face sombre |
| --- | --- | --- |
| 1 et 2 | Au loin (avance 2, Seuil − 1, minimum 1) | Sur place (immobile, Seuil + 1) |
| 3 et 4 | Devant (avance 1, Seuil normal) | Sur place |
| 5 et 6 | Sur place | Devant |

L'horloge retourne une case par fin de tour, **de la droite vers la gauche** : case 6 en fin de Tour 1, case 1 en fin de Tour 6. Au Tour 7, les six cases sont sombres.

## 2. Déroulement d'un tour

### Étape 1 — Menace (paravents fermés)

Les joueurs piochent dans un ordre tiré au hasard à chaque tour. Si le sac est vide, le joueur n'a pas de tirage. Selon la pièce piochée :

- **Jeton Machine.** Le joueur le garde en secret avec son dé (2 dés pour les Oiseaux).
- **Jeton d'un rayon rasé.** Il part dans la boîte, le joueur repioche.
- **Le Patron.** Il se pose devant le rayon du piocheur, qui repioche.
- **Défenseur infiltré.** Le pion rentre aussitôt, face visible, dans la main de son propriétaire. Le piocheur n'a pas de tirage ce tour-ci. Aucune machine ne recule.
- **Mini-Tuile du Jaguar ou du Boto.** Le joueur la garde en secret, sans dé.

Si Le Tisseur de Lucioles est actif au début du tour, les tirages des Entités et des Insectes sont publics.

### Étape 2 — Pose muette en deux vagues

La pose est obligatoire dès qu'un emplacement légal existe.

**1re vague** (tout joueur ayant au moins 1 Défenseur en main) :

- une parcelle boisée de son propre rayon ;
- un Gardien volontaire actif, ou un sanctuaire (voir 4.3), sur l'une de ses 2 frontières ;
- un Rêve actif, où qu'il soit sur la table.

On ne pose pas sur une tuile À construire en 1re vague. Un joueur au rayon rasé n'a pas accès à la forêt en 1re vague.

**2e vague** (tout joueur qui avait 2 Défenseurs en main au début de l'étape) : toute parcelle boisée de la table, toute tuile ayant une place libre, y compris les tuiles À construire.

**Confirmation.** Après la première pose de 2e vague, chaque joueur resté « en réflexion » voit les poses provisoires des autres et confirme ou change la sienne, une seule fois, tous en même temps.

**Accessoires.** Les Mammifères peuvent joindre le Duel à une pose en forêt. Les Humains peuvent joindre le Tambour à une pose sur un Rêve dont les 2 places sont libres : le Tambour prend la seconde place. En 2e vague, cela vaut aussi pour un Rêve À construire. Le Tambour compte alors comme un occupant à part entière : un Défenseur des Humains et le Tambour suffisent à construire un Rêve, et à le faire Étouffer.

**Collisions.** Si trop de pions visent la même tuile, la priorité va au Gouverneur, puis au Voisin, puis à l'ordre universel. Un pion évincé se replie sur la parcelle de l'Abatteuse de son propre rayon, ou reste en main si ce rayon est rasé. Un Tambour disputé est évincé.

**Fin du silence.** Les Oiseaux choisissent leur dé, puis les paravents s'ouvrent. Chaque jeton Machine se pose sur la case de son dé.

### Étape 3 — Constructions

Par défaut, les constructions ont lieu **en fin de tour** (voir Étape 5). Les pions posés sur une tuile À construire y restent immobilisés jusque-là.

### Étape 4.A — Engagement

Dans cet ordre :

1. Effets du Jaguar et du Boto s'ils ont été piochés.
2. Effets d'Engagement des Rêves occupés (Siffleur, Activiste, Cheffe, Chamane).
3. Effets des Gardiens volontaires occupés, par Gouverneur : Mammifères, Reptiles, Oiseaux.
4. Éclosion : chaque Nid actif pond 1 Insecte de la réserve **sur sa propre parcelle**, puis applique son effet éventuel.

### Étape 4.B — Assaut (automatique)

Les cases sont résolues de 1 à 6.

**Le Rêve de la case, s'il porte au moins 1 occupant (le Tambour compte) :**

- Avec 2 occupants, il Étouffe le premier jeton Machine **de sa frontière** situé sur sa case ou une case plus à droite. Si l'un des occupants est un Défenseur des Entités, la machine reçoit 1 anneau.
- Il Glisse ensuite d'autant de cases libres vers la gauche qu'il a d'occupants (1 ou 2). Glisser saute les cases occupées. S'il n'y a plus de case libre à gauche, le Rêve passe En Repousse.
- Ses occupants rentrent en main.

**Chaque machine de la case, dans l'ordre universel, Abatteuse avant Bulldozer :**

1. **Altérée.** Elle rend 1 anneau, Recule, et son jeton retourne au sac.
2. **Déplacement** selon la tactique, sans dépasser la dernière parcelle boisée du rayon.
3. **Piégée.** Si sa parcelle porte un Piège, il retourne en réserve, la machine Recule, son jeton retourne au sac.
4. **Combat.** Seuil = chiffre gravé + modificateur de la tactique, minimum 1. Défense = Défenseurs + Insectes + Duel de la parcelle.

**Parade** (défense ≥ Seuil) : les Défenseurs rentrent en main, le Duel et **tous** les Insectes de la parcelle retournent en réserve. Le jeton retourne au sac.

**Percée** (défense < Seuil) : les Défenseurs, le Duel et les Insectes restent sur la parcelle. Dégâts :

| Cas | Dégât |
| --- | --- |
| Parcelle de rang 5, ou rayon devant lequel se tient Le Patron | Coupe rase : tout le bois de la parcelle est retiré. Le Patron retourne au sac. |
| Abatteuse, ailleurs | S'il y a des Arbres debout, ils deviennent tous des Souches. Sinon, 1 Souche est retirée. |
| Bulldozer, ailleurs | S'il y a des Souches, elles sont toutes retirées. Sinon, 1 Arbre debout est retiré. |

Le jeton de la machine reste devant le rayon jusqu'au Ménage : c'est la trace de la Percée.

**Parcelle vidée.** Ses pions rentrent en main, ses accessoires en réserve, son Nid est Démonté. Ses machines se placent sur la parcelle boisée la plus proche vers la bordure, sinon vers le cœur. Si le rayon n'a plus de bois, il est rasé et ses machines quittent le jeu.

### Étape 5 — Accalmie, Bilan, constructions, Ménage

**Accalmie.** Dans l'ordre universel, chaque joueur fait au plus une action, avec **l'un de ses propres Défenseurs** encore sur le plateau :

- **Enraciner** un Gardien ou un Nid actif qu'il gouverne. Le pion utilisé est sur la tuile elle-même ou sur une parcelle de l'un des 2 rayons de sa frontière.
- **S'infiltrer** : glisser dans le sac un pion posé en forêt. Un seul pion infiltré par joueur à la fois.
- **Tendre un Piège** (Reptiles) : reprendre un pion posé en forêt et placer un Piège, pris en réserve ou déplacé, sur n'importe quelle parcelle boisée sans Piège.

Les Défenseurs d'une Parade sont déjà rentrés en main : ils ne servent pas à l'Accalmie. Ceux d'une parcelle percée ou non attaquée le peuvent.

L'Accalmie se joue aussi au Tour 7. En fin de Tour 7, le moteur enracine en plus, sans décision et sans limite d'une action par joueur, les tuiles qui convertissent encore une Souche. Il faut pour chacune un pion de son Gouverneur encore posé sur la tuile ou sur un rayon de sa frontière.

**Bilan (Tours 1 à 6).** Voir section 3.

**Constructions de fin de tour (Tours 1 à 6).** Toute tuile À construire qui réunit 2 pions est mise en jeu, par Gouverneur dans l'ordre universel :

- **Gardien** : il devient Actif. Il n'y a ni piste, ni bandeau, ni limite au nombre de Gardiens actifs.
- **Rêve** : il entre sur la case libre la plus à droite. Si la piste est pleine, il passe directement En Repousse.
- **Nid** : les Insectes choisissent une parcelle boisée sans Nid de l'un des 2 rayons de sa frontière. S'il n'y en a pas, le Nid reste À construire.

**Ménage.** Tous les pions rentrent en main. Le Duel et le Tambour retournent en réserve. Les jetons de Percée retournent au sac. **Le Patron retourne au sac**, qu'il y ait eu Percée ou non. L'horloge avance.

## 3. Fins de partie et décompte

### Deux fins anticipées (Bilan des Tours 1 à 6)

On compte les Percées du tour sur toute la table.

- **La Veillée des Racines.** Des Défenseurs « veillent » sur des sanctuaires (voir 4.3). Il faut des Veilleurs de plus de la moitié des joueurs, et strictement plus de Veilleurs que de Percées.
- **Le Sommeil du Patron.** Le Patron a été pioché ce tour-ci, son rayon n'a subi aucune Percée, et il y a strictement plus de Rêves « devant la Nuit » que de Percées sur la table. Un Rêve est devant la Nuit s'il est En Repousse, ou Actif sur une case encore claire.

### Décompte final

- Symboles de Repousse : 1 par Gardien En Repousse, 1 par Rêve En Repousse, 2 par Nid En Repousse. La Petite Fille et L'Aïeule en ajoutent.
- Chaque symbole convertit 1 Souche en Arbre debout, **sur toute la table**, dans la limite des Souches restantes.
- Score = Arbres debout + conversions. Une fin anticipée applique ce même décompte, sans bonus.

## 4. Règles communes des tuiles

### 4.1 Trois états

À construire → Active → En Repousse. L'état En Repousse est définitif. Une tuile Démontée revient À construire.

### 4.2 Places

| Tuile | Places pour des Défenseurs |
| --- | --- |
| À construire | 2 (sur un Rêve, le Tambour peut en occuper une) |
| Rêve actif | 2 (le Tambour peut en occuper une) |
| Gardien volontaire actif (12 tuiles) | 2, sauf cas propres à une tuile (Jaguar ou Boto dans le sac, Tapir prêté, Matamata posée, Anaconda occupé) |
| Gardien réflexe actif (Caïman, Atèle, Toucan) | 0 |
| Nid actif | 0 |
| Gardien ou Nid En Repousse, non épuisé | 1 (sanctuaire) |

### 4.3 Sanctuaires

Un Gardien ou un Nid En Repousse offre 1 place de Veilleur, utilisable **un seul tour** dans la partie. Après le Ménage d'un tour où il a été occupé, il est épuisé. La Mini-Tuile du Tapir ne peut pas veiller.

### 4.4 Démontage

Un Nid est Démonté quand sa parcelle se vide. La Matamata est démontée si elle couvre la dernière parcelle boisée d'un rayon. Le Patron ne démonte rien.

## 5. Réglages du moteur

Ces options de `GameConfig` existent déjà. Les valeurs par défaut sont celles décrites ci-dessus.

| Option | Défaut | Effet |
| --- | --- | --- |
| `difficulty` | `NORMAL` | Position de départ des machines. |
| `chiffres_graves` | `(1, 1, 2, 3, 4)` | Chiffres gravés des 5 parcelles. |
| `start_bulldozer_override`, `start_abatteuse_override` | aucun | Positions de départ libres. |
| `build_wave2_only` | oui | Pas de pose sur tuile À construire en 1re vague. |
| `build_end_of_turn` | oui | Constructions en fin de tour plutôt qu'à l'Étape 3. |
| `wave2_confirm_pass` | oui | Passe de confirmation en 2e vague. |
| `auto_order_same_player` | oui | Ordre automatique par numéro de tuile. |
| `disable_triomphe` | non | Supprime les deux fins anticipées. |
| `continue_after_triomphe` | non dans le moteur, **oui dans toutes les campagnes** | La partie continue jusqu'au Tour 7 après une fin anticipée. Les campagnes notent la fin anticipée, mais comparent les variantes sur le score de la partie prolongée (`t7_score_pct`). |
| `forbid_infiltrer` | non | Interdit l'Infiltration. |
| `undifferentiated_machines_probe` | non | Le Bulldozer frappe comme une Abatteuse. |
| `neutralized_tiles` | aucune | Tuiles sans pouvoir (elles se bâtissent et repoussent quand même). |
| `no_defenders_mode`, `open_paravents_bound` | non | Bornes : forêt sans défense, paravents ouverts. |

Depuis le lot 2 du labo, six réglages chiffrés s'y ajoutent. Leurs valeurs par défaut sont le jeu décrit ci-dessus : les parties témoins sont inchangées.

| Option | Défaut | Effet |
| --- | --- | --- |
| `piste_tactiques` | cases 1-2 Au loin / Sur place, 3-4 Devant / Sur place, 5-6 Sur place / Devant | Face claire et face sombre de chacune des six cases. |
| `tactiques_params` | Au loin `(2, −1)`, Devant `(1, 0)`, Sur place `(0, +1)` | Avance de la machine et correction du Seuil pour chaque Tactique. Le Seuil reste au minimum à 1. |
| `repousse_symbols` | `(1, 1, 2)` | Symboles de Repousse d'un Gardien, d'un Rêve et d'un Nid au Décompte. |
| `dotation_pieges_poses` | 1 (0 à 2) | Pièges des Reptiles posés à la mise en place, devant leur Abatteuse puis un rang plus loin, sans dépasser le rang 5 ni doubler un Piège. Le reste va en réserve. |
| `dotation_anneaux_poses` | 1 (0 à 3) | Anneaux des Entités posés sur leur Abatteuse. |
| `dotation_insectes_poses` | 1 (0 à 5) | Insectes posés à la mise en place, sur la parcelle de leur Abatteuse puis les suivantes ; au-delà du rang 5, ils s'empilent au rang 5. |

Le Guêpier des Hautes Cimes (#18) annule la hausse de Seuil de la Tactique Sur place, quelle que soit sa valeur réglée ; il ne fait rien si Sur place n'augmente pas le Seuil.

Le nombre de tours (7) reste figé : la piste des Tactiques et celle des Rêves ont six cases. Les règles qui ne sont pas de simples chiffres (coupe rase, effet d'une percée, retour du Patron, départ des Insectes) n'ont pas d'option : chacune demanderait une variante de règle, donc une décision de l'auteur.

### 5 bis. La Clairière aux Racines, adoptée le 24 déc. 2026

Proposée par l'auteur le 24 décembre 2026, mesurée, relue par une autre IA, puis **adoptée par l'auteur le même jour**. Le Cœur, le nouveau Tapir et la nouvelle Termitière sont **actifs par défaut** ; les parties témoins ont été régénérées (594 des 649 ont changé). Pour rejouer le jeu v1.0-rc5, éteindre les trois ensemble : `clairiere=false tapir_clairiere=false termitiere_clairiere=false`. Les compléments exigent `clairiere`. Ses mesures et les lectures du texte confirmées sont dans [`ESSAI_CLAIRIERE_AUX_RACINES.md`](ESSAI_CLAIRIERE_AUX_RACINES.md).

| Option | Défaut | Effet |
| --- | --- | --- |
| `clairiere` | **oui** | Remplace la Veillée des Racines par la Clairière aux Racines, décrite ci-dessous. |
| `tapir_clairiere` | **oui** | Nouveau Tapir (#07) : effet continu, **aucune place** de Défenseur tant qu'il est Actif, plus de Mini-Tuile prêtée. Dès qu'un vrai pion veille, les Mammifères comptent aussi parmi les joueurs qui veillent. |
| `termitiere_clairiere` | **oui** | Nouvelle Termitière-Cathédrale (#16) : à l'Éclosion, elle pond comme tout Nid ; si sa parcelle porte alors au moins 2 Insectes, elle s'enracine aussitôt et les Insectes restent. Elle ne garde plus d'Insecte après une Parade. |
| `clairiere_cases_sombres_min` | 0 (0 à 5) | Témoin : on ne veille, et le Bilan des deux fins n'a lieu, qu'à partir de ce nombre de cases Tactique sombres. À 3, cela donne les Tours 4 à 6. |
| `eveil_marge_veilleurs` | non | Témoin « Clairière pure » : la marge de l'Éveil se compte en pions Veilleurs, et non en Gardiens et Nids Enracinés. |

Ce que joue le moteur quand `clairiere` est allumée :

- **Veiller.** Chaque Gardien ou Nid Enraciné, tant qu'il n'est pas rangé, offre 1 place de Veilleur. Ces places sont **communes** : tout joueur peut y poser un Défenseur, en 1re comme en 2e vague, tant qu'il reste une case Tactique claire (Tours 1 à 6). Au Tour 7 la Clairière est fermée. Un joueur pose **au plus un Veilleur par tour**.
- **Surnombre.** Les volontaires d'une même vague forment une seule file dans l'ordre universel des Peuples. Chacun prend une place libre ; ceux qui restent sans place se replient devant leur Abatteuse, comme tout pion en surnombre.
- **Veillée formée.** Plus de la moitié des joueurs veillent : 2 à trois joueurs, 3 à quatre ou cinq, 4 à six.
- **Bilan, juste après l'Assaut**, donc avant toute Accalmie (dans le jeu de base, il a lieu après l'Accalmie). **L'Éveil de la Forêt** : la Veillée est formée et il y a strictement plus de Gardiens et de Nids Enracinés, rangés compris, que de Percées. **Le Sommeil du Patron** garde sa condition du jeu de base.
- **Arrêt anticipé.** Si l'une des deux conditions est remplie, le chantier s'arrête : pas d'Accalmie, pas de Constructions de fin de tour. Vient le Dernier Enracinement, puis le Décompte.
- **Tour 7.** Le chantier s'arrête aussi juste après l'Assaut : pas d'Accalmie au Tour 7. Dans le jeu de base, elle est jouée (décision 10 de l'auteur) ; les Constructions de fin de tour, elles, n'existent déjà pas au Tour 7.
- **Dernier Enracinement.** Chaque Gouverneur enracine sans décision ses Gardiens et Nids encore Actifs tant qu'il a un Défenseur à lui sur la tuile ou sur une parcelle boisée d'un rayon de sa frontière, et qu'il reste des Souches non couvertes par un symbole de Repousse. Un Veilleur de la Clairière ne compte pas. Un pion ne sert qu'une fois ; celui qui ne peut servir qu'une tuile passe d'abord. Lors d'un arrêt anticipé, **une seule tuile par Gouverneur** : le moteur prend celle qui rapporte le plus de symboles, puis le plus petit numéro. Au Tour 7, sans limite.
- **Ménage.** Les Veilleurs rentrent en main. Une Mini-Tuile qui portait un Veilleur n'est **rangée** (plus de place, mais toujours comptée comme Enracinée) que si la Veillée était formée **au Bilan** de ce tour. C'est ce verdict qui fait foi : un Tapir enraciné pendant l'Accalmie, ou bâti en fin de tour, n'y change plus rien. Dans le jeu de base, la place est usée dès qu'elle a servi.

**Confirmé par l'auteur le 24 décembre 2026 :** le Bilan avant l'Accalmie ; la fin de l'Accalmie au Tour 7, qui revient sur la décision 10 ; un Dernier Enracinement qui n'est pas gratuit, joué sans décision ; un témoin « trois cases sombres » qui ferme aussi le Sommeil du Patron ; le Bilan qui fait foi pour ranger les Mini-Tuiles (cas trouvé par la contre-expertise : avec le nouveau Tapir, la Veillée peut ne plus être la même au Ménage).

Trois choix de mise en œuvre, à connaître pour lire une mesure :

- Un Veilleur vise une Mini-Tuile précise ; s'il n'y est pas seul, il prend la première Mini-Tuile libre. Cela revient à des places communes.
- Quand la partie continue après une fin anticipée (`continue_after_triomphe`, toutes les campagnes), le Décompte de l'arrêt est calculé sur une copie du plateau, Dernier Enracinement compris, et la partie réelle se poursuit sans lui.
- La Veillée est jugée « formée » une seule fois par tour, au Bilan, sur les pions alors présents. Le moteur garde ce verdict jusqu'au Ménage et le montre aux joueurs simulés : c'est une information publique.

### 5 ter. Dossier 2ter simplifié (socle par défaut, adopté le 26 déc. 2026)

La version simplifiée du Dossier 2ter (« Oubli de case entière en zone fixe `1..5` », « Tambour d'appel » et « Gardiens volontaires actifs dès la 1re vague ») est **active par défaut** sur `main` depuis le 26 décembre 2026. Pour rejouer le socle d'avant Dossier 2ter, éteindre les trois options ensemble : `gardiens_vague1=false tambour_appel=false oubli_case_entiere=false`. Les résultats des 16 tirs de comparaison sont consignés dans [`ESSAI_REVES_D2TER.md`](ESSAI_REVES_D2TER.md).

| Option | Défaut | Effet |
| --- | --- | --- |
| `gardiens_vague1` | **oui** | En 1re vague, tout Gardien volontaire Actif ayant au moins 1 place libre est accessible à tous les sièges, même hors de leurs 2 frontières. |
| `tambour_appel` | **oui** | Loi « Tout Défenseur prime sur le Tambour ». Sur un Rêve (`A_CONSTRUIRE` ou `ACTIF`), le Tambour ne bloque pas l'arrivée d'un 2e vrai Défenseur (`free_places` compte uniquement `occupants`). La pose avec Tambour exige toujours 2 places totalement libres (`occupants == 0` et sans Tambour). L'arrivée d'un 2e vrai Défenseur (Vague 1/2 ou `#11` L'Ara rouge) renvoie aussitôt le Tambour en réserve. La construction en fin de tour et `#23` restent acquis à `occupants + tambour == 2`. À l'Assaut, l'Oubli exige `len(occupants) == 2` (le Glissement reste égal à `occupants + tambour`). `#21` La Guerrière n'ajoute que `len(occupants)` ; `#22` L'Activiste exige `len(occupants) >= 1`. |
| `oubli_case_entiere` | **oui** | En `4.B` Temps 1, un Rêve Actif armé en zone d'Oubli (par défaut **zone fixe `1..5` sur les 197 tables**, unique sas universel en case `6`) nettoie d'abord sur sa case `col` tout jeton Machine de rayon rasé, puis Oublie **toutes** les machines présentes sur `col` sur toute la table dans l'ordre canonique (Ordre universel des Peuples, Abatteuse avant Bulldozer). Le bonus anneau des Entités (si un pion Entités participe et qu'il reste des anneaux en réserve) et le recul collectif de `#26` L'Esprit aux Pas Inversés s'appliquent à chaque machine oubliée (une seule activation comptée pour `#26`). En case `6` (sas universel), aucun Oubli n'a lieu mais le Glissement et tous les pouvoirs (`#21`, `#22`, `#23`, `#24`, `#28`) restent pleinement actifs. |
| `oubli_zone_fixe` | `None` | Témoin (exige `oubli_case_entiere=true`, entier `1..6`) : remplace la borne par défaut (`5`) par une autre borne fixe sur toutes les tables (utilisé à `4` ou `5`). |
| `oubli_zone_modulee` | non | Témoin : réactive l'ancienne modulation de la zone d'Oubli selon le nombre de Peuples Oniriques (`1..5` à 0 ou 1 Onirique, `1..4` à 2 Oniriques). |
| `cheffe_chantier_entame` | non | `#23` Le Rêve de la Cheffe ne cible que les tuiles `A_CONSTRUIRE` portant déjà au moins 1 vrai Défenseur (0 cible : sans effet ; 1 cible : construction automatique à 0 pause BGA). |

## 6. Dossier 3 — Volet 3A : Maintien unifié après tout Combat (socle par défaut, adopté le 26 déc. 2026)

Suite au rapport complet des 24 combinaisons consigné dans [`ESSAI_PARADE_PISTES_D3A.md`](ESSAI_PARADE_PISTES_D3A.md), l'auteur a adopté le 26 décembre 2026 la **voie épurée du Volet 3A** comme nouveau socle actif par défaut sur `main` : piste **`1-1-2-3-4` conservée** (`profil_piste="1-1-2-3-4"`), **maintien unifié des Défenseurs sur toute parcelle encore boisée après tout Combat** — Parade comme Percée (`parade_maintien=True`) — et **abandon de la machine couchée** (`parade_couche="aucun"`). Pour rejouer l'ancienne règle de retour en main après Parade, passer `parade_maintien=false` ; les options `parade_couche` et `profil_piste` sont conservées éteintes/neutres par défaut pour traçabilité et essais ultérieurs éventuels. Le catalogue des 30 tuiles demeure inchangé.

| Option | Défaut | Effet |
| --- | --- | --- |
| `parade_maintien` | **oui** | **Axe 1 — Maintien unifié après Combat (actif par défaut).** Lors d'une Parade (`4.B` Temps 2 Pas 4), tous les Défenseurs (et le Duel éventuel) restent sur la parcelle (`0` geste de relève au Combat ; les Insectes retournent en réserve comme d'habitude). Ils continuent de défendre contre une éventuelle 2e machine durant le même Assaut et restent disponibles à l'Accalmie (`5.A` : *S'infiltrer*, *Enraciner*, *Tendre un Piège*), avant de rentrer en main au Ménage (`5.B`) — ou plus tôt uniquement si une Percée ultérieure vide la parcelle. Le code de `#03 L'Atèle` est conservé tel quel (simplement redondant sur Parade sous `parade_maintien=true`). |
| `parade_couche` | `"aucun"` | **Axe 2 — Machine couchée (`"aucun"` \| `"super"` \| `"toute"`, abandonné par défaut).** Lors d'une Parade, le jeton Machine retourne au sac et la figurine se couche sur place si `parade_couche == "toute"` ou (`parade_couche == "super"` et `defense > seuil`) : `mach.couchee = True`, `+1` geste physique (`m_parade_couche`). Cet état persiste au Ménage tant que le jeton n'a pas été repioché. La machine conserve ses anneaux, reste éligible en forêt à `#08 Le Boto` et au recul (`#06 L'Iguane vert`, en restant couchée), et est redressée définitivement (`couchee = False`) si son rayon est rasé (`mach.retiree = True`). À l'Écoute, un joueur qui pioche une machine couchée garde le jeton secret sous paravent sans repiocher ni lancer de dé (`0` arrêt BGA de choix de dé des Oiseaux et `0` déclenchement de `#05 Le Toucan toco`). À l'Ouverture des paravents, le jeton ne va pas sur la Piste des Tactiques : la figurine se redresse sur place (`couchee = False`), le jeton retourne directement au sac (`+2` gestes physiques, `m_redressement_ouverture`). |
| `profil_piste` | `"1-1-2-3-4"` | **Axe 3 — Profils de piste à 11 Arbres debout (`"1-1-2-3-4"` conservé par défaut).** Choix parmi `"1-1-2-3-4"`, `"1-2-2-3-3"`, `"2-2-2-2-3"` et `"1-1-3-3-3"` (`GameConfig.parcel_trees`). Initialise les 5 parcelles avec `0` Souche et conserve à l'identique les positions initiales `NORMAL` (`1`, `2`) et `DIFFICILE` (`2`, `3`). |

La sous-commande `scripts/labo.py banc-d3a --pistes <csv|toutes> --maintien <csv|tous> --couche <csv|tous> --paires <int> --budget-s <int> --question "..."` évalue `B1_DEBUTANT`, `B3_ATTENTIF` et `B4_EXPERT` (objectif `EQUILIBRE` avec bonus) sur un plan CRN stratifié sur les 8 couples `{NORMAL, DIFFICILE} × {3, 4, 5, 6}`, avec écart apparié `delta_arbres_vs_ref` et `ic95_delta_vs_ref` face au témoin historique `(False, "aucun", "1-1-2-3-4")`.

## 7. Dossier 3 — Volet 3B (options à l'essai)

Huit options booléennes de `GameConfig` (toutes éteintes par défaut afin de laisser le comportement de `main` et les 649 parties témoins strictement inchangés) permettent d'évaluer le Volet 3B (remparts des trois peuples, permutation `#16` ↔ `#19`, double Glissement de `#12`, dotation initiale Insectes à 2 pions et recul sur Super-Parade). Les fonctions pures correspondantes sont exposées dans `engine/regles.py`.

| Option | Défaut | Effet |
| --- | --- | --- |
| `parade_super_recul` | non | Lors d'une Parade (`4.B` Temps 2 Pas 4), après le retour du jeton Machine au sac (et maintien des Défenseurs selon `parade_maintien`), si `defense > seuil` et `not mach.retiree`, la machine Recule d'`1` parcelle boisée (`+1` geste physique et `m_parade_recul += 1` si déplacement effectif). |
| `caiman_recul` | non | **`#01 Le Caïman noir` (Reptiles ▸ Mammifères).** Désactive l'ancien recul sur Parade seule. Tant que `#01` est Actif et non neutralisé, à la fin de **chaque Combat** (Parade ou Percée, Coupe rase incluse tant que le rayon n'est pas rasé et `not mach.retiree`) sur un rayon de sa frontière, la machine Recule d'`1` parcelle boisée (`+1` geste physique et activation de `#01` si déplacement effectif). **Cumul franc sans exception** avec `parade_super_recul` : sur une Parade à `defense > seuil` sur sa frontière, le recul de Parade s'exécute d'abord, puis le recul de `#01` s'exécute ensuite (jusqu'à 2 parcelles boisées reculées). |
| `atele_coeur` | non | **`#03 L'Atèle` (Mammifères ▸ Oiseaux).** Désactive l'ancien maintien d'`1` Défenseur sur Parade (même si `parade_maintien=false`). Tant que `#03` est Actif et non neutralisé, lors d'un Combat sur la **5e parcelle (le Cœur)** d'un rayon de sa frontière portant **au moins 1 vrai Défenseur**, ajoute **`+1`** à `defense` (et enregistre l'activation de `#03`). |
| `toucan_frein` | non | **`#05 Le Toucan toco` (Oiseaux ▸ Reptiles).** Désactive l'ancien Étouffement sur le dé écarté des Oiseaux à l'ouverture des paravents. Tant que `#05` est Actif et non neutralisé, en `4.B` Temps 2 Pas 2 (Avance) sur un rayon de sa frontière, plafonne l'avance à **au plus `1` parcelle boisée** (sous *Au loin*, avance d'`1` parcelle max au lieu de `2` et enregistre l'activation de `#05`, sans modifier la réduction `−1` du Seuil d'*Au loin*). |
| `permutation_16_19` | non | **Permutation `#16` ↔ `#19`.** `#16 La Termitière-Cathédrale` (`INSECTES ▸ MAMMIFERES`) ne s'enracine plus à l'Éclosion (elle pond `1` Insecte comme tout Nid Actif) et ajoute **`+1`** à `defense` lors d'un Combat sur sa frontière si la parcelle porte **au moins 1 vrai Défenseur et au moins 1 Insecte**. `#19 La Ruche des Mélipones` (`INSECTES ▸ HUMAINS`) perd son ancien passif de protection des Souches et reprend l'auto-enracinement Clairière à l'Éclosion (`4.A.4` : dès `2` Insectes sur sa parcelle après la ponte, s'enracine dans la Clairière en laissant les Insectes sur place). |
| `guepier_sur_place` | non | **`#18 Le Guêpier des Hautes Cimes` (Insectes ▸ Oiseaux).** Remplace l'ancien pouvoir conditionné à un Insecte sur toute la table : tant que `#18` est Actif et non neutralisé, lors d'un Combat sur un rayon de sa frontière, la tactique *Sur place* n'augmente pas le Seuil (`+0` au lieu de `+1`, **sans aucune condition d'Insecte**). |
| `ibijau_double_glisse` | non | **`#12 L'Ibijau` (Oiseaux ▸ Entités).** À l'Engagement (`4.A.3`), pour chaque Défenseur sur `#12`, le Rêve Actif choisi par le Gouverneur **Glisse jusqu'à 2 fois** de suite vers la gauche tant qu'il reste Actif (`0` arrêt BGA supplémentaire). |
| `insectes_depart_2` | non | **Dotation initiale Insectes à 2 pions.** À la mise en place (quand les Insectes siègent à la table), pose `1` Insecte sous l'Abatteuse (rang 2 en `NORMAL`, rang 3 en `DIFFICILE`) et `1` second Insecte juste devant vers le Cœur (rang 3 en `NORMAL`, rang 4 en `DIFFICILE`), avec `3` Insectes en réserve (total invariant de `5`). |

La sous-commande `scripts/labo.py banc-d3b --presets <csv|tous> --paires <int> --budget-s <int> --question "..."` évalue `B1_DEBUTANT`, `B3_ATTENTIF` et `B4_EXPERT` (objectif `EQUILIBRE`) sur le même plan CRN stratifié `{NORMAL, DIFFICILE} × {3, 4, 5, 6}` que `banc-d3a` (avec en plus `parade_reculs_par_partie`), sur 8 profils prédéfinis : `socle` (référence), `recul_seul`, `noyau`, `noyau_recul`, `noyau_ibijau`, `noyau_ins2`, `complet_epure` et `complet_recul`.

## 8. Écarts avec le livret scellé (v9)

| Sujet | Livret scellé | Moteur rc5 |
| --- | --- | --- |
| Parcelles | `2-2-2-2-3` ou `1-1-3-3-3` | `1-1-2-3-4` |
| Difficulté | 4 niveaux | 2 niveaux |
| Nom des niveaux | « Normal » = machines aux rangs 2 et 3 | `NORMAL` = machines aux rangs 1 et 2 |
| Cases des Tactiques | 1 et 3 Au loin, 2 et 5 Sur place, 4 et 6 Devant | 1 et 2 Au loin, 3 et 4 Devant, 5 et 6 Sur place |
| Sens de l'horloge | de la gauche vers la droite | de la droite vers la gauche |
| Dotation des Insectes | 2 Insectes posés, 3 en réserve | 1 posé, 4 en réserve |
| Ordre de pioche | simultané, ordre universel si le sac est court | ordre tiré au hasard à chaque tour |
| Défenseur infiltré pioché | fait Reculer une machine à l'Engagement | rentre en main à la pioche, sans Recul |
| Constructions | Étape 3, dès la 1re vague | fin de tour, 2e vague seulement |
| Envol des Oiseaux | toute frontière dès la 1re vague | absent |
| Rayon rasé, 1re vague | accès à tous les rayons | pas d'accès à la forêt |
| 2e vague | pose définitive | une passe de confirmation |
| Collision sur une tuile | ordre universel | Gouverneur, puis Voisin, puis ordre universel ; l'évincé se replie devant son Abatteuse |
| Tambour | sur un Rêve actif seulement ; ajoute un glissement | aussi sur un Rêve À construire en 2e vague ; compte comme un occupant pour construire, Étouffer et Glisser |
| Gardiens | Piste des Gardiens, bandeaux Parade, Furtivité, Entraide ; aucun pion ne se pose sur un Gardien actif | actifs sans piste ni bandeau ; 12 Gardiens « volontaires » reçoivent des Défenseurs et agissent à l'Engagement |
| Entrée d'un Rêve | case 6 seulement | case libre la plus à droite |
| Étouffement par un Rêve | un jeton de sa case | premier jeton de sa frontière, sur sa case ou à droite |
| Glissement d'un Rêve | 1 case, seulement s'il n'a pas Étouffé ; 1 de plus avec le Tambour ; bloqué si la case de gauche est occupée | toujours, 1 case par occupant, en sautant les cases occupées |
| Ponte d'un Nid | sa parcelle ou une voisine | sa parcelle |
| Parade et Insectes | seuls les Insectes nécessaires repartent | tous repartent |
| Coupe rase | sur le Dernier Rempart, qui recule | sur le rang 5 seulement |
| Percée de l'Abatteuse | Arbres en Souches, puis 1 Souche retirée | Arbres en Souches, ou 1 Souche retirée |
| Percée du Bulldozer | toutes les Souches et 1 Arbre | toutes les Souches, ou 1 Arbre |
| Défenseurs et Duel après une Percée | rentrent en main et en réserve | restent jusqu'au Ménage, et défendent contre une seconde machine |
| Le Patron | reste tant qu'il n'y a pas de Percée, démonte une tuile | retourne au sac à chaque Ménage, ne démonte rien |
| Accalmie | pion à soi ou d'un allié, pas au Tour 7 | pion à soi seulement, jouée au Tour 7 |
| Enraciner | avec un pion posé en forêt | aussi avec un pion posé sur la tuile |
| Tendre un Piège | sur la parcelle du pion repris | sur n'importe quelle parcelle boisée sans Piège |
| Pièges | cumulables sur une parcelle | 1 par parcelle |
| Victoires anticipées | Éveil de la Forêt (Témoin d'Éveil), Sommeil du Patron (Rêves en Repousse) | Veillée des Racines, Sommeil du Patron (Rêves devant la Nuit) |
| Repousse | flèches vers un rayon | symboles valables sur toute la table |

`docs/HISTORIQUE_DEPUIS_V9_0.md` diffère lui aussi du moteur, notamment sur ces points :

- une piste `1-2-2-3-3` et quatre difficultés ;
- un barème de Repousse à 0 pour un Rêve, plafonné à 11 par rayon ;
- un score de 1 point par palet survivant, Arbre ou Souche ;
- un Sommeil du Patron atteint quand tous les Rêves de la table sont En Repousse ;
- un Rêve qui ne Glisse pas quand il Étouffe ;
- le retrait du Patron à 3 joueurs (le moteur le met toujours dans le sac) ;
- six socles de Gardiens et un Témoin d'Éveil (absents du moteur).

## 9. Décisions de l'auteur (23 déc. 2026)

Les 17 points soumis à l'auteur ont été tranchés. Quatorze confirment le moteur, un a révélé un défaut, corrigé depuis, deux fixent un cadre pour la suite du chantier.

| # | Sujet | Décision | Conséquence |
| --- | --- | --- | --- |
| 1 | Forêt et difficulté | Parcelles `1-1-2-3-4` et deux niveaux. | Moteur conforme. L'historique est périmé sur ce point. |
| 2 | Repousse d'un Rêve | 1 symbole. | Moteur conforme. |
| 3 | Portée de la Repousse | Les symboles valent pour toute la table. | Moteur conforme. |
| 4 | Infiltré pioché | Il rentre en main sans faire Reculer de machine. | Moteur conforme. |
| 5 | Le Patron | Il retourne au sac à chaque Ménage et ne démonte rien. | Moteur conforme. |
| 6 | Coupe rase | Au rang 5 seulement, et devant Le Patron. | Moteur conforme. |
| 7 | Percée ordinaire | Un seul effet par Percée. | Moteur conforme. |
| 8 | Insectes à la Parade | Tous repartent en réserve. | Moteur conforme. |
| 9 | Défenseurs et Duel percés | Ils restent en forêt jusqu'au Ménage. | Moteur conforme. |
| 10 | Accalmie au Tour 7 | Elle est jouée. | Moteur conforme. |
| 11 | Rayon rasé en 1re vague | Aucune pose en forêt. | Moteur conforme. |
| 12 | Passe de confirmation | C'est une règle du jeu sur table. | Moteur conforme. À écrire dans le futur livret. |
| 13 | Valeur d'une fin anticipée | Mesurer avec trois réglages : aucun bonus, bonus en arbres, priorité absolue. | Lot 2 : toute comparaison de variantes est rejouée sous les trois réglages. |
| 14 | Conventions entre joueurs | Aucune entente hors de l'application des règles. Le jeu doit garder tout son intérêt sur BGA sans chat. | Lot 3 : pas de code de pose appris par les bots, seulement des signaux lisibles par un inconnu ; la mesure en jeu croisé devient un critère. |
| 15 | Rêves de ses frontières en 1re vague | **Défaut du moteur.** Tout Rêve actif doit être accessible en 1re vague. | Corrigé le 23 déc. 2026 dans `engine/core.py` et dans la copie de cette règle chez les bots. Les mesures des 10 Rêves faites avant cette date sont à refaire. |
| 16 | Tambour bâtisseur | Un Défenseur des Humains et le Tambour suffisent à construire un Rêve. | Moteur conforme. |
| 17 | Nom des niveaux | `NORMAL` et `DIFFICILE` sont conservés. | Moteur conforme. Ne pas les confondre avec les niveaux du livret v9. |

Chaque écart de la section 8 qui n'est pas un défaut est désormais une règle voulue : le livret scellé de `docs/sources_v9/` ne décrit plus le jeu simulé.
