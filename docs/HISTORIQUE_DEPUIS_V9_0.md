# Amazonia : Dernier Rempart — Historique synthétique des évolutions depuis la v9.0

Ce document condense les seuls jalons ludiques et structurels marquants entre la base **v9.0** et la base **pré-v1.0** (19 décembre 2026). L'intégralité des journaux intermédiaires et bilans d'étapes reste archivée sous les étiquettes Git `archive-socle-v9-0`, `archive-etape3-sim-v92`, `archive-etape4-tir-controle` et `archive-pre-v1-menage`.

## 1. Du Cœur v9.0 au Cœur V9 scellé (Étapes 1 à 4 d'allègement)
- **Automate linéaire en 4 pas au contact :** suppression des tirs à distance, rabattements aux extrémités et mouvements post-attaque. Toute machine exécute désormais 4 pas linéaires (*1. Altérée ? → 2. Déplacement → 3. Piégée ? → 4. Combat*) selon 3 tactiques au contact (*Au loin* : avance 2, Seuil -1 min 1 ; *Devant* : avance 1, Seuil +0 ; *Sur place* : immobile, Seuil +1) en ordre fixe sur *La Piste des Tactiques* (cases 1 à 6).
- **Topologie épurée :** remplacement des *Routes Forestières* et du *Repli* par la seule notion de **parcelle boisée** (au moins 1 Arbre debout ou 1 Souche) ; toute parcelle tombée à 0 devient vide, est définitivement sautée, démonte un éventuel Nid et glisse immédiatement ses machines vers la bordure sans déclencher de recul tactique.
- **Patron franc & Coupe rase unifiée :** toute *Percée* sur le *Dernier Rempart* (parcelle boisée la plus proche du cœur) ou devant *Le Patron* (même sur des Souches seules) inflige une *Coupe rase* + la sanction du Patron, puis renvoie *Le Patron* dans le sac.
- **Ordre universel par familles & rythme BGA :** adoption de l'ordre *1. Mammifères → 2. Reptiles → 3. Oiseaux → 4. Humains → 5. Entités → 6. Insectes* ; fondations initiales à emplacements fixes (zéro « Tour 0 ») ; ouverture générale des paravents dès la fin de l'Étape 2 (Étapes 3 à 5 en concertation ouverte) ; *Accalmie* simultanée unifiée retirant de la forêt le Défenseur utilisé ; cumul autorisé des 3 anneaux d'*Altération* et pose libre des 2 *Pièges* à l'Accalmie.

## 2. Conception et sélection incarnée des 30 Tuiles
- **Double support matériel & unité d'effet :** *Mini-Tuile* de plateau épurée (gabarit compatible avec le sac) associée à une *Grande Carte Joueur* portant la règle complète (« 1 tuile = 1 idée franche »).
- **Loi d'unité de temps courte de la bataille :** zéro régénération d'Arbre debout et zéro réveil de parcelle vide pendant les Tours 1 à 7 ; les machines ne changent jamais de rayon ; l'adjacence latérale relie deux parcelles boisées de même rang (1 à 5) sur deux rayons voisins.
- **Galerie incarnée des 15 frontières (30 tuiles = 14 Twists + 16 Briques de moteur) :** 15 Animaux symboliques (*Gardiens* gouvernés par Mammifères, Reptiles, Oiseaux), 10 Figures Oniriques (5 figures *Humaines* et 5 figures originales d'*Entités* sur les *Rêves*) et 5 *Nids* vivants gouvernés par les *Insectes*.

## 3. Bascule globale pré-v1.0 (Campagne de 62 026 parties — 19 décembre 2026)
- **Six socles libres de Gardiens sur frontière (*2 Garde, 2 Riposte, 2 Renfort*) :** suppression du plateau central *La Piste des Gardiens* et des icônes de bandeaux imprimées sur les tuiles ; un Gardien bâti reste sur sa frontière en prenant un socle libre (rendu à la réserve s'il quitte l'état actif).
- **Piste de forêt unique progressive (`1 - 2 - 2 - 3 - 3`) :** abandon des plateaux-rayons recto-verso au profit d'une face unique de 11 Arbres étageant nettement les 4 difficultés par la seule position initiale `[Bulldozer – Abatteuse]` : *Découverte* `1–2` (75,1 %), *Normal* `2–3` (70,5 %), *Tendu* `2–4` (67,3 %), *Expert* `3–4` (63,2 %).
- **Fluidification des Rêves, des fins anticipées et du rythme en ligne (3,93 arrêts BGA/tour) :**
  - Entrée d'un Rêve sur la case sans Rêve la plus à droite ; verbe *Glisser* sautant automatiquement les cases occupées par un autre Rêve (et glissant d'1 case par Défenseur lorsqu'il n'*Étouffe* pas) ; *Sommeil du Patron* atteint lorsque tous les Rêves de la table sont en *Repousse*.
  - *Témoin d'Éveil* couché uniquement sur une *Percée* touchant le rayon d'un Peuple Animal ; retrait du *Patron* à 3 joueurs (en réévaluation pour la v1.0).
  - Choix secret du dé des Oiseaux intégré à la 2e vague muette (0 arrêt avant ouverture des paravents) et ponte automatique des Nids sur leur propre parcelle.
- **Décompte pré-v1.0 testé :** 1 point par palet survivant (Arbre ou Souche) + barème de *Repousse* fixe par famille au dos des Mini-Tuiles (`0` Rêve / `+1` Gardien / `+2` Nid, plafonné à 11 par rayon non rasé), assorti d'une échelle de réussite à paliers dans le livret.
