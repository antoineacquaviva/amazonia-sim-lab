# Amazonia · Pré-tir de recherche rc5

**24 décembre 2026 · Branche `feat/simulation-research` · [Révision 3aac8c2](https://github.com/antoineacquaviva/amazonia-sim-lab/commit/3aac8c2693507f1c12508f4c7c5890e6cac18b70)**

[Rapport complet](../data/digests/pretir_feat-simulation-research_full.json) · [Répétition technique](../data/digests/pretir_feat-simulation-research_agile.json) · [Exécution GitHub](https://github.com/antoineacquaviva/amazonia-sim-lab/actions/runs/51461573440) · [Règles et conventions](REFERENCE_RC5.md)

## Décision proposée pour la fusion

**Conserver la possibilité de jouer les mêmes scénarios avec plusieurs profils de décision, en enregistrant séparément le résultat officiel et la poursuite au tour 7.** Cette distinction change ce qu'on apprend du jeu. L'équipe B4 obtient un triomphe dans 44,32 % des cas pondérés, contre 2,78 % pour B3. Sur les seules parties où B4 triomphe, arrêter le jeu au bon moment conserve en moyenne 12,64 points de forêt de plus que poursuivre au tour 7. Une moyenne au tour 7 seule perd cette information.

Trois résultats aident à choisir quoi conserver dans le simulateur.

- **La confirmation mérite une mesure dédiée.** Sur les mêmes 64 départs en NORMAL, elle améliore le score officiel de 5,29 points de pourcentage de forêt chez B3 et de 5,27 chez B4. Elle coûte respectivement 0,53 et 0,72 pause de synchronisation supplémentaire par tour officiel. Le simulateur permet de mesurer les deux effets ensemble.
- **Un effet de tuile dépend du profil qui l'utilise.** Pour le Rêve de la Guerrière, le texte actif donne −0,48 point chez B3 et +1,96 chez B4. La différence entre profils reste descriptive. Elle justifie de garder les deux mesures et leurs effectifs.
- **Le plan d'expérience compte autant que le nombre de parties.** Aucun triomphe sur les 64 départs du témoin B3 NORMAL de la sonde P2, alors que le bilan étendu de 2 364 parties NORMAL en estime la fréquence à 2,75 %. Une sonde sans événement ne suffit pas pour conclure sur l'intérêt d'une voie de victoire.

Le présent dossier porte sur une seule branche. Les règles sont celles de la référence rc5 validée. Les résultats servent à évaluer les outils de mesure. Toute décision de règle reste à l'auteur.

## 1. Comment lire les chiffres

Le tir Full contient **66 470 tâches principales**, dont 4 728 parties de référence B3 et 788 de référence B4. Les expériences réutilisent des tirages communs. Les 66 470 tâches ne sont donc pas autant d'observations indépendantes. Les évaluations internes des bots et six sous-sondes viennent en plus.

- **Score officiel** — arbres après Repousse à l'arrêt, rapportés aux 11 arbres initiaux par joueur. Une fin anticipée ne donne aucune prime en arbres.
- **Projection T7** — le moteur prolonge la partie pour observer ce que la forêt serait devenue au tour 7, y compris si un triomphe avait déjà eu lieu.
- **Seuil de 65 %** — indicateur de lecture du rapport. La colonne stricte exige d'atteindre ce seuil à l'arrêt officiel. La dernière colonne compte aussi tout triomphe, quel que soit le score.
- **Pondération** — dans le bilan principal, poids égal aux huit combinaisons taille × difficulté, puis aux cercles de chaque combinaison et aux répétitions du cercle. Les intervalles à 95 % entre crochets décrivent l'incertitude d'échantillonnage sous ces bots. Ils n'incluent pas l'incertitude sur le jeu humain. Les observations annexes brutes sont signalées.

## 2. Bilan du jeu sous les profils simulés

Les deux profils jouent les 197 cercles aux deux difficultés, de 3 à 6 joueurs. Un cercle désigne une composition de Peuples avec son ordre autour de la table. Chaque départ est répété douze fois avec B3, deux fois avec B4. Les deux séries de référence utilisent des graines distinctes. Les différences entre leurs moyennes sont descriptives.

| Profil | Parties | Forêt projetée T7 (%) | Triomphe (%) | Seuil strict de 65 % atteint (%) | Triomphe ou seuil (%) |
| --- | ---: | ---: | ---: | ---: | ---: |
| B3 attentif | 4 728 | 48,12 [47,75 à 48,48] | 2,78 [2,17 à 3,39] | 10,27 [9,27 à 11,28] | 11,33 |
| B4 expert | 788 | 61,47 [60,58 à 62,35] | 44,32 [40,52 à 48,12] | 55,69 [52,07 à 59,32] | 62,50 |
| B3 NORMAL | 2 364 | 53,32 [52,74 à 53,90] | 2,75 [1,89 à 3,62] | 17,82 [16,00 à 19,65] | 18,32 |
| B3 DIFFICILE | 2 364 | 42,92 [42,48 à 43,37] | 2,81 [1,94 à 3,68] | 2,72 [1,88 à 3,56] | 4,35 |

### Les arrêts anticipés

Les colonnes de gauche donnent les taux pondérés sur l'ensemble des parties. Le nombre brut et l'avantage de l'arrêt ne concernent que les parties avec triomphe. Cet avantage est le score officiel moins la projection T7, après Repousse, en points de pourcentage de forêt.

| Profil | Veillée seule (%) | Sommeil seul (%) | Double (%) | Triomphes bruts | Avantage moyen de l’arrêt (pt) |
| --- | ---: | ---: | ---: | ---: | ---: |
| B3 | 0,05 | 2,73 | 0,00 | 96 | +14,06 |
| B4 | 7,15 | 36,77 | 0,40 | 334 | +12,64 |

Le Sommeil est la voie la plus fréquente chez les deux profils. Chez B3, le taux de triomphe change peu entre les deux difficultés, alors que la forêt projetée baisse de 10,40 points. Les mesures de triomphe et de conservation racontent deux aspects distincts de la difficulté.

### Taille de la table et charge de jeu

Dans le bilan B3, la projection reste entre 47 et 50 % de forêt. La fréquence des triomphes passe de 6,04 % à trois joueurs à 0,83 % à six. Les pauses comptent les barrières de synchronisation du moteur par tour officiel. Leur durée et la gêne ressentie restent à mesurer sur table.

| Joueurs | Parties B3 | Forêt T7 B3 (%) | Triomphe B3 (%) | Seuil strict B3 (%) | Pauses B3 | Pauses B4 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 3 | 480 | 49,25 | 6,04 | 16,25 | 3,83 | 3,99 |
| 4 | 1 080 | 47,98 | 2,87 | 9,63 | 3,99 | 4,30 |
| 5 | 1 728 | 48,17 | 1,39 | 9,38 | 4,12 | 4,55 |
| 6 | 1 440 | 47,08 | 0,83 | 5,83 | 4,17 | 4,67 |

### Peuples

Pour chaque taille de 3 à 5 joueurs, on compare les compositions qui incluent le Peuple aux autres, puis on fait la moyenne des trois écarts. Cette association au score collectif T7 dépend aussi des voisins et des tuiles disponibles. La survie indique la part des 11 arbres encore debout sur le rayon du Peuple au tour 7, avant conversion des Souches, toutes tailles confondues.

| Peuple | Écart collectif B3 (pt) | Écart collectif B4 (pt) | Survie B3 (%) | Survie B4 (%) |
| --- | ---: | ---: | ---: | ---: |
| Mammifères | −3,43 | −3,55 | 55,19 | 60,70 |
| Reptiles | +5,44 | +2,96 | 52,50 | 61,09 |
| Oiseaux | −1,63 | −4,30 | 36,76 | 38,15 |
| Humains | +1,28 | +4,12 | 39,52 | 52,20 |
| Entités | −0,13 | +3,93 | 49,10 | 62,76 |
| Insectes | −1,52 | −3,16 | 38,63 | 40,28 |

Les Oiseaux ont la survie locale la plus basse avec les deux profils. L'écart collectif des Entités est proche de zéro chez B3 et positif chez B4. Pour examiner une éventuelle cause, il faudra distinguer la composition du cercle, le comportement du bot et le texte des tuiles accessibles.

### Progression et équipes mixtes

Le tableau ci-dessous utilise 96 départs communs par profil, avec douze départs par combinaison taille × difficulté. Les rôles spécialisés sont répartis à égalité entre les six Peuples. Ces échantillons sont plus petits que les deux séries de référence.

| Équipe | Forêt T7 (%) | Triomphe (%) |
| --- | ---: | ---: |
| B0 uniforme | 33,33 | 0,00 |
| B1 débutant | 37,64 | 0,00 |
| B2 familial | 40,49 | 2,08 |
| B3 attentif | 48,80 | 4,17 |
| B4 expert | 60,80 | 48,96 |
| B5 recherche approfondie | 62,56 | 51,04 |
| Un B1 avec des B4 | 58,45 | 28,12 |
| Un B4 avec des B1 | 42,21 | 4,17 |
| B3 et B4 alternés par rang de Peuple | 58,95 | 33,33 |
| Borne avec paravents ouverts | 66,63 | 37,50 |

La progression observée est particulièrement forte de B3 à B4. L'ajout d'un seul B4 à une équipe B1 ne reproduit pas le comportement d'une table experte. Les profils sont des politiques de décision simulées. Leur correspondance avec de vrais groupes reste à établir par des parties humaines sans chat.

## 3. Les 17 comparaisons appariées

Les écarts sont calculés **variante moins référence** à cercle, scénario et graine de bot identiques, avant agrégation. Un point représente un point de pourcentage. Chaque ligne repose sur 64 paires, sauf les deux lignes Tambour qui portent sur les 50 cercles comportant les Humains. Les variantes utilisent NORMAL sauf indication contraire. Les intervalles de Student approchés à 95 % sont exploratoires, sans correction pour ces 17 comparaisons. « n.d. » indique que la précision ne peut être estimée, notamment quand toutes les différences observées sont nulles.

| Variante et référence | Score officiel (pt) | Triomphe (pt) | Forêt T7 (pt) |
| --- | ---: | ---: | ---: |
| P1 · DIFFICILE face à NORMAL, B3 | −9,93 [−12,86 à −7,00] | +6,25 [0,04 à 12,46] | −10,56 [−13,30 à −7,82] |
| P1 · Textes neutralisés, B3 NORMAL | −5,10 [−7,19 à −3,01] | +3,12 [−1,39 à 7,64] | −5,53 [−7,56 à −3,49] |
| P1 · Textes neutralisés, B3 DIFFICILE | −2,77 [−4,02 à −1,53] | −4,69 [−10,12 à 0,74] | −2,51 [−3,58 à −1,44] |
| P2 · Triomphes désactivés, B3 | −0,05 [−0,15 à 0,05] | 0,00 [n.d.] | −0,05 [−0,15 à 0,05] |
| P2 · Sprinteur face à B3 équilibré | +9,75 [6,10 à 13,39] | +25,00 [14,09 à 35,91] | +6,78 [3,65 à 9,92] |
| P2 · Conservation, B3 NORMAL | −0,05 [−0,15 à 0,05] | 0,00 [n.d.] | −0,05 [−0,15 à 0,05] |
| P2 · Priorité au triomphe, B3 NORMAL | −1,60 [−2,51 à −0,69] | 0,00 [n.d.] | −1,60 [−2,51 à −0,69] |
| P2 · Conservation, B3 DIFFICILE | −0,06 [−0,18 à 0,06] | 0,00 [n.d.] | −0,06 [−0,18 à 0,06] |
| P2 · Priorité au triomphe, B3 DIFFICILE | −0,09 [−0,46 à 0,28] | 0,00 [n.d.] | −0,25 [−0,64 à 0,13] |
| P3 · Pose préparée face à la pose directe, B3 | −0,70 [−1,56 à 0,16] | 0,00 [n.d.] | −0,70 [−1,56 à 0,16] |
| P3 · Confirmation face à directe, B3 | +5,29 [2,91 à 7,67] | −1,56 [−4,89 à 1,77] | +5,52 [3,30 à 7,74] |
| P3 · Pose préparée face à directe, B4 | −1,12 [−3,38 à 1,14] | −3,12 [−12,23 à 5,98] | −1,08 [−2,47 à 0,31] |
| P3 · Confirmation face à directe, B4 | +5,27 [1,96 à 8,59] | +12,50 [−2,21 à 27,21] | +3,69 [1,55 à 5,84] |
| P4 · Infiltration interdite, B3 | −9,71 [−12,96 à −6,46] | +1,56 [−1,77 à 4,89] | −10,21 [−13,09 à −7,32] |
| P5 · Tambour interdit, B3 | −3,02 [−5,47 à −0,57] | 0,00 [n.d.] | −3,02 [−5,47 à −0,57] |
| P5 · Tambour interdit, B4 | −7,01 [−10,63 à −3,38] | −15,48 [−28,60 à −2,35] | −5,28 [−8,34 à −2,21] |
| P6 · Machines indifférenciées, B3 | −0,62 [−2,49 à 1,24] | +1,56 [−1,77 à 4,89] | −1,13 [−2,80 à 0,53] |

**Interprétation.** La comparaison P1 appariée confirme une baisse du score en DIFFICILE. Son écart de triomphe de +6,25 points est sensible aux quatre fins anticipées du petit panel DIFFICILE alors que le bilan étendu donne seulement 0,06 point de différence entre difficultés. Pour estimer les taux, privilégier la série étendue.

- **P2** — Les variantes Conservation et Priorité changent la valeur accordée à une fin anticipée par le même B3 équilibré. Le Sprinteur change aussi l'horizon et les préférences de construction. Son gain ne mesure donc pas le seul effet de la prime au triomphe.
- **P3** — La pose directe est informée, sans confirmation. La pose préparée intervient sans voir les poses alliées et utilise un repli prédéfini. Le repli survient 1 fois sur 1 338 préparations chez B3 et 177 fois sur 1 164 chez B4. Cette différence limite l'interprétation d'un pur effet d'information.
- **P4 à P6** — L'interdiction d'infiltrer entraîne la plus forte perte de score observée parmi ces trois sondes pour B3. L'effet du Tambour dépend du profil. L'intervalle de la comparaison des machines reste compatible avec un gain ou une perte. Ces essais ne mesurent pas la lisibilité des règles.

## 4. Tuiles et frontières

En NORMAL, le moteur rejoue la même table avec le texte actif puis neutralisé, en gardant son support. L'effet est **texte actif moins support neutre**, en points de forêt projetée au tour 7. Il inclut tous les changements de comportement induits. La colonne de construction donne le taux brut parmi les parties où la tuile est offerte à B3.

Chaque tuile est mesurée sur 512 paires B3 et 128 paires B4, couvrant chacune ses 64 cercles. La correction de Benjamini-Hochberg porte sur les 24 estimations B3 calculables. Dix ont une valeur q au plus égale à 0,05 et figurent en gras. Les estimations B4 n'ont pas d'intervalle dans ce rapport. Un changement de signe entre bots appelle une vérification.

| Tuile | Bâtie B3 (%) | Effet B3 [IC 95 %] | q B3 | Effet B4 |
| --- | ---: | ---: | ---: | ---: |
| 01 · Le Caïman noir | 6,45 | −0,01 [−0,04 à 0,02] | 0,6701 | +0,36 |
| 02 · Le Jaguar | 14,84 | −0,57 [−1,10 à −0,03] | 0,0813 | +0,11 |
| 03 · L'Atèle | 2,54 | +0,05 [−0,12 à 0,23] | 0,6618 | −0,24 |
| **04 · La Harpie féroce** | 10,16 | +1,23 [0,46 à 2,00] | 0,0145 | +0,18 |
| 05 · Le Toucan toco | 2,34 | 0,00 [n.d.] | n.d. | +0,16 |
| 06 · L'Iguane vert | 7,23 | −0,04 [−0,47 à 0,38] | 0,9036 | +0,88 |
| 07 · Le Tapir | 6,25 | +0,05 [−0,20 à 0,31] | 0,7515 | +0,08 |
| 08 · Le Boto | 1,95 | −0,00 [−0,26 à 0,25] | 0,9916 | −0,38 |
| 09 · L'Anaconda vert | 4,69 | −0,21 [−1,03 à 0,62] | 0,6934 | +0,08 |
| 10 · La Matamata | 1,17 | −0,12 [−0,35 à 0,11] | 0,3969 | −0,11 |
| 11 · L'Ara rouge | 1,56 | 0,00 [n.d.] | n.d. | −0,28 |
| 12 · L'Ibijau | 0,59 | 0,00 [n.d.] | n.d. | −0,35 |
| 13 · Le Tamanoir | 0,00 | 0,00 [n.d.] | n.d. | −0,37 |
| 14 · Le Téju | 0,00 | 0,00 [n.d.] | n.d. | −0,68 |
| 15 · Le Colibri | 0,20 | 0,00 [n.d.] | n.d. | −0,05 |
| 16 · La Termitière-Cathédrale | 66,80 | −0,77 [−1,77 à 0,23] | 0,2110 | −0,94 |
| **17 · Le Bivouac des Légionnaires** | 50,20 | +1,32 [0,50 à 2,14] | 0,0145 | +0,18 |
| **18 · Le Guêpier des Hautes Cimes** | 37,50 | −0,88 [−1,52 à −0,25] | 0,0210 | +0,16 |
| **19 · La Ruche des Mélipones** | 24,80 | −0,57 [−1,05 à −0,10] | 0,0460 | −0,42 |
| 20 · Les Jardins des Coupe-Feuilles | 10,94 | +0,33 [0,05 à 0,60] | 0,0526 | +0,56 |
| 21 · Le Rêve de la Guerrière | 99,41 | −0,48 [−1,18 à 0,21] | 0,2690 | +1,96 |
| 22 · Le Rêve de l'Activiste | 91,99 | +0,48 [−0,53 à 1,50] | 0,4739 | +3,64 |
| **23 · Le Rêve de la Cheffe** | 84,57 | +0,92 [0,52 à 1,32] | 0,0002 | +3,07 |
| 24 · Le Rêve du Chamane | 76,76 | −0,77 [−1,56 à 0,02] | 0,1036 | +0,48 |
| **25 · Le Rêve de la Petite Fille** | 75,39 | +1,16 [0,66 à 1,67] | 0,0002 | +2,41 |
| **26 · L'Esprit aux Pas Inversés** | 26,17 | −0,22 [−0,37 à −0,07] | 0,0145 | +0,60 |
| 27 · La Mère des Eaux Noires | 25,00 | −0,01 [−0,31 à 0,30] | 0,9916 | +1,87 |
| **28 · Le Siffleur des Brumes** | 24,61 | −0,19 [−0,30 à −0,08] | 0,0064 | +0,20 |
| **29 · L'Aïeule d'Écorce** | 24,02 | +0,46 [0,27 à 0,65] | 0,0003 | +2,76 |
| **30 · Le Tisseur de Lucioles** | 10,35 | +0,09 [0,03 à 0,15] | 0,0177 | +0,95 |

Les tuiles 05 et 11 à 15 ont un effet B3 sans précision estimable. Les tuiles 13 et 14 ne sont jamais bâties par B3 sur leurs 512 références respectives. Leur utilité reste ouverte. À l'inverse, la Guerrière est bâtie sur plus de 99 % des références B3 où elle est disponible. La fréquence de construction et le gain marginal du texte répondent à deux questions différentes.

Les 15 frontières sont étudiées avec 384 quadruplets par frontière. L'interaction combine les deux textes actifs, chacun actif seul et les deux supports neutres. Dix intervalles sont calculables et couvrent zéro, cinq restent indéterminés. Cela laisse ouverte la possibilité d'interactions rares ou conditionnelles.

## 5. Contrôles et limites à transmettre à Gemini

| Élément | Observation du tir | Conséquence pour la fusion |
|---|---|---|
| Référence du jeu | Les 17 décisions de l'auteur sont documentées. Le banc V4 a reproduit les 591 témoins du moteur avant la correction de sonde. Le moteur, les bots et le catalogue sont restés identiques depuis. | Rejouer les témoins sur la révision fusionnée avant de comparer les scores. |
| Mesures | Les deux rapports respectent les effectifs du plan, le bilan des machines, la conservation des palets et l'absence de pauses pendant l'Assaut. | Garder ces contrôles, les graines et la séparation des deux horizons. |
| Flexibilité | Le défaut d'arrêt a disparu. Sur 48 événements, 120 décisions comparées, aucun changement de choix et aucun gain moyen observé. | Mesurer à l'avenir la fréquence des solutions de repli sur `ValueError` et les suites de longueur différente. La sonde compare les choix deux à deux jusqu'à la fin de la suite la plus courte. |
| Nature des décisions | La sonde a qualifié 102 poses de vague 1, 91 de vague 2, 12 constructions et aucun choix d'Engagement. Elle classe les 236 choix d'Accalmie comme dilemmes. | Vérifier les seuils et la couverture. Ne pas classer l'intérêt humain d'une phase sur cette base. |
| Attribution des effets | Le retrait d'une Parade, d'une Altération, d'un Piège ou d'un Étouffement est étudié sur 24 événements par famille pour B3 et 12 pour B4. | Garder ces exemples pour comprendre les mécanismes. Les effectifs restent faibles pour classer les familles. |
| Validité externe | Les bots ont joué sans chat. Aucun relevé humain n'a été utilisé pour ce tir. | Conserver plusieurs stratégies identifiables, puis confronter leur comportement à des tables humaines anonymisées. |

### Périmètre de l'indépendance

Le banc commun V4 et la correction de la sonde de flexibilité ont circulé avant le tir. L'écart entre profils B3 était connu. Aucun bot n'a été recalé pour ce pré-tir. Le rapport exploite exclusivement les sorties de cette branche. Les mesures d'une autre branche devront être rapprochées uniquement après vérification de leur définition, des tirages, des populations et des horizons. Un même nom de bot ne garantit pas une stratégie identique.

## 6. Reproduction et traçabilité

[Exécution GitHub Actions 51461573440](https://github.com/antoineacquaviva/amazonia-sim-lab/actions/runs/51461573440) sur Ubuntu 24.04, PyPy 3.11.17, quatre processus, graine du panel `20261223`. Les graines des groupes d'expériences sont définies par [l'orchestrateur](../campaigns/runner_s5.py). Le bloc `sampling` conserve le plan des profils et les graines des sondes. Le schéma de campagne est `1.0-rc5-pre-v1-validation-json-v2`. Le [banc V4](../data/digests/banc_feat-simulation-research.json) obéit à un autre protocole.

| Étape | Tâches principales | Durée de simulation | Rôle |
|---|---:|---:|---|
| Smoke | 98 | 2,59 s | Qualification de la machine |
| Agile | 25 205 | 310,75 s | Répétition technique |
| Full | 66 470 | 903,70 s | Source des résultats ci-dessus |

Le plan Full reprend 24 917 tâches principales d'Agile à l'identique. Les 288 autres sont des références B4. Les deux rapports sont conservés séparément. Les additionner doublerait une partie des observations.

Pour reproduire les calculs, partir du commit complet indiqué ci-dessous sur une machine de campagne autorisée. Lancer les commandes à la racine du dépôt. Le validateur compare le rapport au commit actif et à l'interpréteur qui le relit. Le temps de calcul varie d'une exécution à l'autre.

```bash
set -euo pipefail
test "$(git rev-parse HEAD)" = 3aac8c2693507f1c12508f4c7c5890e6cac18b70
test -z "$(git status --porcelain)"
export PYTHONHASHSEED=0
python -c 'import platform, sys; assert sys.implementation.name == "pypy" and platform.python_version() == "3.11.17"'
for mode in smoke agile full; do
    python scripts/run_campagne_v1_0_rc1.py "--$mode" --workers 4 --output ".tmp_runs/$mode.json"
    python scripts/valider_pretir.py "$mode" ".tmp_runs/$mode.json" --workers 4
done
```

**Empreintes SHA-256 des fichiers d'origine**

- [pretir_feat-simulation-research_agile.json](../data/digests/pretir_feat-simulation-research_agile.json) — `af8e9f8a3de2fd89fcd5eca6af332d455d1e7a107b6ddceb07616acf383f4edd`
- [pretir_feat-simulation-research_full.json](../data/digests/pretir_feat-simulation-research_full.json) — `a0f5635af6f9e15a3bf14a07c34a3fe2b922027f77809474936aec2ab0416824`
- Moteur, bots et catalogue — `2286203dd1f46df5280c92009712779368dc88c506182bd20f80296a305c638b`
