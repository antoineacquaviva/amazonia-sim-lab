# Bilan des chantiers d'après fusion (25 décembre 2026)

Étape 7 de la [feuille de route](FEUILLE_DE_ROUTE_APRES_FUSION.md). Ce bilan ne propose aucune règle.

## Où l'on en est

- Les outils de mesure sont dans `main` : registre, catalogue des questions, page de lecture, six verbes, contrôle des bots, rapport « ce qui a bougé » (demande de fusion nº 3).
- « La Clairière aux Racines » est le jeu par défaut de `main` (demandes nº 4 et nº 5). Le jeu d'avant reste jouable en option (depuis les adoptions du 26 décembre, sept options à éteindre : `AGENTS.md`, section 1, point 9).
- La campagne complète est rejouée sur le jeu adopté ; le contrôle des bots est au vert.
- La demande de fusion nº 1 est fermée : son contenu était déjà dans `main`.
- Le jeu garde le nom « v1.0-rc5 » (décision de l'auteur du 25 décembre).

Reste ouvert : les essais en conversation de l'étape 4, que l'auteur fera sur le jeu adopté, et deux retouches des bots (plus bas).

## Les délais constatés

| Travail | Durée constatée |
| --- | --- |
| Vérification complète avant un commit, en local | 6 à 10 minutes |
| Seize tirs de mesure d'une règle (173 184 parties), lancés ensemble | moins de 45 minutes |
| Campagne complète en quatre tirs (11 624 s de jeu), lancés ensemble | moins de 1 h 35 |
| Une règle, du texte de l'auteur à son adoption, contre-expertise comprise | 7 heures |
| De l'adoption à la fusion dans `main`, campagne rejouée et relecture comprises | 10 heures |

L'attente d'un tir n'a jamais bloqué le travail : les tirs partent ensemble et le reste avance pendant ce temps. **Un service distant n'est pas nécessaire aujourd'hui.**

## Ce que chaque IA a mal fait

**Claude, qui a construit :**

- La première adaptation des bots jugeait une fin anticipée comme une position ordinaire. Quatorze tirs ont été écartés.
- La contre-expertise a encore trouvé trois défauts dans les bots et un cas où la fiche des règles disait faux. Quinze tirs de plus ont été écartés.
- Deux phrases fausses ont été écrites puis retirées : une explication du score au Tour 7, et « le Sommeil dès le Tour 1 » (c'est le Tour 2).
- Un test portait une date écrite en dur et cassait après minuit.
- Un commit est parti une fois avec des erreurs de typage.

**La contre-expertise externe** a rempli son rôle : ses six constats ont tous été reproduits. Rien à lui reprocher.

**Antigravity, qui a relu et fusionné :** aucune erreur constatée. Il a dû corriger deux tests au passage, dont un que la rencontre des deux branches faisait mentir. Ses trois remarques étaient fondées.

## Ce que l'on retient

1. **Une mesure ne vaut qu'après une relecture par une autre IA.** Deux séries de tirs sur trois ont été écartées, chaque fois pour un défaut des bots que leur auteur n'avait pas vu.
2. **Comparer l'ancienne et la nouvelle règle dans chaque parcours de simulation,** pas seulement à l'endroit que la règle modifie.
3. **Garder le jeu d'avant jouable en option** a permis de vérifier à chaque commit qu'il ne bougeait pas.
4. **Tester les tests :** 52 erreurs volontaires glissées dans le code, 49 attrapées après ajout de sept tests ; les 3 autres ne changent rien au jeu.

## Les seuils et les outils

- **Seuils du contrôle des bots : inchangés.** Les quatre épreuves passent avec de la marge sur le jeu adopté (13,80 arbres pour un seuil à 8 ; 0,02 pour un seuil à 3 ; 32 % pour un seuil à 20 %).
- **Le rapport « ce qui a bougé »** ne compare que les mesures qui portent le même libellé. Entre deux jeux, beaucoup restent « non comparées ». À améliorer si l'on change de nouveau une règle.
- **Deux retouches des bots attendent** (`JOURNAL_DES_BOTS.md`, essai 12). L'auteur a décidé le 25 décembre de les faire avec la prochaine révision des bots ou des règles, pour ne pas rejouer la campagne deux fois.

## Depuis ce bilan (27 décembre)

- **Le jeu n'est plus celui de ce bilan.** Le 26 décembre, l'auteur a adopté le Dossier 2ter simplifié, le Volet 3A, le Volet 3B profil 6 et le Dossier 4, puis gelé un socle candidat `v1.0-rc` sur `main` (`71a3dcf`).
- **Aucune mesure du registre ne décrit le jeu actuel,** et le contrôle des bots n'a pas de banc à jour. La campagne est à rejouer.
- **Le moteur sait toujours rejouer les jeux d'avant,** à l'identique, en éteignant quatorze options (`AGENTS.md`, section 1, point 10). Les bots, non : leur barème a changé au gel.
- **Leçon confirmée.** L'essai du Volet 3B portait un biais des bots d'environ un arbre chez le bot expert (une garde qui changeait leur barème dès qu'une option était allumée). Ce sont deux contre-analyses externes qui l'ont trouvé, pas l'IA qui avait codé l'essai.
- **Point de méthode.** Le gel a mis dans un seul commit des règles, des textes et une retouche du barème des bots. L'exigence E3 demandait de les séparer ; l'effet de la retouche des bots n'est donc pas mesuré à part.
- **Outils ajoutés depuis :** `consulter` dit d'où vient son registre ; une IA sans clone a sa marche (`REGISTRE_SANS_CLONE.md`, essayée par ChatGPT) ; l'export pour les IA sans outil tient en un fichier ; une retouche sans effet sur les mesures se déclare au lieu de tout rejouer.

## Les vraies parties

Aucune vraie partie n'a été notée à ce jour. Si l'auteur en joue, il suffit de noter les Peuples dans l'ordre de la table, la difficulté, le tour de fin et les arbres sauvés.
