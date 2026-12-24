# Deux outils de mesure à fusionner : `labo` et `study`

> Note pour la fusion de `labo-mesure` (Claude) et de `feat/simulation-research` (ChatGPT) dans `main`. Relevé du 23 déc. 2026 sur les commits `50f4df4` et `8613e70`. L'autre branche a été lue et exécutée dans une copie jetable, sans y toucher. Cette note décrit ; les choix reviennent à l'auteur et à celui qui fusionne.

## En une phrase

`study` est une loupe : un essai court sur une table choisie, rejouable partie par partie. `labo` est une balance : une mesure dimensionnée sur toutes les tables, avec un verdict. Les deux servent à la même chose (répondre à une question de conception en conversation) et se complètent plus qu'ils ne se recouvrent.

## Côte à côte

| | `labo` (`labo-mesure`) | `study` (`feat/simulation-research`) |
| --- | --- | --- |
| Fichiers | `campaigns/labo.py`, `scripts/labo.py`, `scripts/tir.py` | `campaigns/study.py`, `campaigns/comparisons.py`, `campaigns/calibration.py`, options `--study`, `--replay`, `--case` du lanceur de campagne |
| Ce qu'on fait varier | N'importe lequel de 20 réglages de `GameConfig`, librement dans chaque bras ; un bot par bras | 13 études nommées : confirmation, infiltration, triomphe, machines, tuile, synergie de deux tuiles, objectif des bots, niveau des bots, pose préparée, dé des Oiseaux anticipé |
| Tables | Toutes les tables éligibles, chaque taille pèse un quart, deux difficultés | Une table et une difficulté choisies |
| Taille | 24 à 768 paires, arrêt sur la précision, budget de temps | 1 à 32 paires, fixe |
| Résultat | Écart en arbres, intervalle à 95 %, verdict par cellule, robustesse sur deux familles de bots et trois objectifs | Écarts en points de forêt (arrêt officiel et Tour 7), triomphes, pauses, collisions ; intervalle et valeur p ; décompte mieux / égal / moins bien |
| Rejouer | Graines, commit et empreinte du code dans la trace | Identifiant de rejeu qui contient les paramètres et l'empreinte du code et du Python ; cache local ; détail d'une paire (`--case`) |
| Calcul | Plusieurs processus ; tir à la demande sous PyPy sur GitHub | Un processus |
| Revue des tuiles | `examen` : 30 tuiles, bâtie ou non, valeur du pouvoir, diagnostic | Exposition par étude : offerte, investie, bâtie, activée |
| Interaction de deux tuiles | Absente | Présente, à quatre bras sur les mêmes tirages |
| Parties humaines | Absent | `calibration.py` : comparaison descriptive à un relevé de parties réelles |
| Garde contre les faux positifs | Arrêt indépendant du signe, minimum de 96 paires, verdict `NON_MESURABLE` si la tuile n'est pas bâtie | Protocole écrit : fixer la marge avant l'essai, confirmer sur des graines disjointes |

Sur la même question (interdire l'Infiltration, bot attentif), les deux outils concordent : `study` donne −8,3 points de forêt sur la table `N4-MROH` (32 paires, de −13,7 à −3,0), soit environ −3,7 arbres ; `labo` donne −4,7 arbres sur toutes les tables (768 paires, de −5,1 à −4,3).

## Ce que chaque branche a changé ailleurs

| | `labo-mesure` | `feat/simulation-research` |
| --- | --- | --- |
| Règle | Rêves actifs accessibles en 1re vague (décision 15) | La même correction |
| Moteur | Six réglages chiffrés (Tactiques, Repousse, dotations) ; le Guêpier suit la Tactique Sur place | Deux sondes (`preplan_wave2`, `early_oiseaux_die`), compteurs, droits de 2e vague dans l'observation, clôture de l'Accalmie partagée avec les bots |
| Bots | Inchangés, sauf la lecture du barème de Repousse | Recherche modifiée : plans tenus joueur par joueur (jeu sans chat) |
| Référence | `docs/REGLES_RC5_MOTEUR.md`, 16 tests, 648 parties témoins | `docs/REFERENCE_RC5.md`, `tests/test_reference_rc5.py` |
| Campagne | Tables rééquilibrées, écarts appariés, `measure_status` | `metrics_s3.py` et `metrics_s4.py` largement réécrits, estimation stratifiée |
| Méthode | `docs/METHODE_LABO.md` | Section 4 de `USAGE.md` |

## Vérifié

- Les 591 parties témoins « moteur » de `labo-mesure` sont identiques sur le moteur de l'autre branche : les deux jouent le même jeu.
- 8 des 55 parties témoins « bots » diffèrent, dont celles des bots à recherche (B4, H1) et d'un style : c'est l'effet attendu de sa modification des bots.

## Points de couture

Dix fichiers sont modifiés des deux côtés. Ceux qui demanderont une décision :

1. **`campaigns/stats.py`.** L'autre branche fait rendre à `cluster_stats` un type `Estimate` ; `labo` l'appelle et en déballe cinq valeurs. À adapter d'un côté ou de l'autre.
2. **`campaigns/metrics_s3.py`.** Les deux ajoutent les graines à `GameSample`, mais pas avec le même défaut (`-1` ici, `None` là-bas). `labo` importe d'ici `tile_measure_status` et les constantes `MEASURE_*`, absentes de l'autre branche.
3. **`campaigns/runner_s5.py`.** `labo` importe d'ici l'ordre équilibré des tables (`_BALANCED_BY_N`), absent de l'autre branche. Les deux branches ont porté le schéma du rapport à la même version `…-json-v2` avec des contenus différents.
4. **`engine/core.py`, `engine/state.py`, `bots/search.py`.** Les ajouts sont de nature différente et devraient se superposer, mais la même règle (Rêves en 1re vague) est écrite de deux façons : il faut en garder une seule.
5. **`AGENTS.md`, `USAGE.md`.** Chaque branche y ajoute sa propre règle de conseil.

## Pistes pour réunir les deux

- Garder les deux entrées, et les brancher sur le même socle : une seule clé d'appariement, une seule fonction d'intervalle.
- L'étape 5 du protocole de `study` (confirmer sur plusieurs tables, deux difficultés et B4, avec une marge fixée d'avance) est ce que `labo --robuste` automatise : `study` pour explorer et rejouer un cas, `labo` pour confirmer.
- L'identifiant de rejeu, le cache et le détail d'une paire de `study` manquent à `labo`. Le dimensionnement, le verdict, les réglages libres et le tir à la demande de `labo` manquent à `study`.
- Les parties témoins peuvent arbitrer la fusion : après fusion, la famille « moteur » doit rester identique ; la famille « bots » changera si les bots de l'autre branche sont retenus, et se régénère alors avec `scripts/temoins.py --update`.

## Limites de cette note

Le code de l'autre branche a été lu pour ses outils de mesure, pas ligne à ligne pour le moteur et les bots. Ses tests n'ont pas été lancés ici. Elle continue d'avancer : ce relevé vaut pour le commit cité.
