# Référence expérimentale rc5

Base de départ `36d6d931`. Les textes scellés restent historiques. En cas de doute
sur une règle, conserver le comportement de la version mesurée, noter le doute et
isoler les expériences affectées. Une décision de conception se teste et se
livre séparément des outils de mesure.

| Domaine | Comportement de référence | Vérification |
|---|---|---|
| Population | 197 cercles × Normal ou Difficile, 11 palets par rayon | `verify_lot.py` |
| Pose | Deux vagues simultanées, droits figés à l’entrée, au plus une confirmation sur intentions gelées. Dé des Oiseaux après les intentions finales | `test_s3_s4_s5_campaigns.py` |
| Rêves | Décision validée par l’auteur après l’audit. Tous les peuples ont accès à tout Rêve actif ayant une place libre dès la première vague. Le Tambour des Humains demande deux places | `test_dream_access.py` |
| Construction ordinaire | Pose en vague 2, construction en fin de tour après le contrôle de triomphe aux tours 1 à 6. Ordre automatique croissant | `test_v1_0_rc5_pre_v1.py` |
| Arrêt officiel | Veillée, Sommeil ou les deux aux tours 1 à 6, avec Repousse. Au tour 7, Accalmie, Enracinement automatique utile puis décompte | `test_research.py`, `test_v1_0_rc5_pre_v1.py` |
| Mesures | Distinguer score à l’arrêt officiel avec Repousse, taux de triomphe et projection au tour 7 avec poursuite. Un point de score relatif vaut 1 % des 11N palets initiaux | `test_s3_s4_s5_campaigns.py` |

Les compteurs de pauses et manipulations sont des approximations de la charge
de jeu. Seules des parties à table peuvent renseigner la durée vécue et le plaisir.
Les parties rapides vérifient le logiciel. Elles ne suffisent pas à classer les peuples.

## Les 17 points de la fiche

Cette grille fixe la référence pour les conseils et les simulations. Les pouvoirs
des tuiles peuvent déroger à la règle générale. Les points 13 et 14 décrivent le
comportement des joueurs simulés. Les variantes des études restent séparées.

| Point | Comportement retenu |
|---|---|
| 1 · Forêt | Chaque rayon commence avec 1, 1, 2, 3 et 4 Arbres, soit 11 au total. Deux difficultés. |
| 2 · Rêve En Repousse | Chaque Rêve En Repousse apporte un symbole, auquel peuvent s’ajouter les effets de carte. |
| 3 · Portée de la Repousse | Au décompte, chaque symbole convertit une Souche où qu’elle se trouve, dans la limite des Souches de toute la table. |
| 4 · Défenseur infiltré | Il retourne dans la main de son propriétaire. Le piocheur termine sa pioche sans menace. Aucune machine ne recule. |
| 5 · Patron | Il retourne au sac dès une Percée sur son rayon, sinon au Ménage. Il ne démonte pas directement de tuile. Vider une parcelle peut toutefois démonter son Nid. |
| 6 · Coupe rase | Hors rayon du Patron, seul le rang 5 la déclenche. Une fois le rang 5 vide, le rang 4 garde son régime ordinaire. |
| 7 · Percée ordinaire | L’Abatteuse couche tous les Arbres ou, à défaut, retire une Souche. Le Bulldozer retire toutes les Souches ou, à défaut, un Arbre. Un seul effet. La Ruche des Mélipones peut empêcher un retrait de Souches. |
| 8 · Parade | Tous les Insectes de la parcelle repartent en réserve, surplus compris. La Termitière-Cathédrale en conserve un sur sa frontière s’il y en avait. |
| 9 · Après une Percée | Les Défenseurs et le Duel restent pour les combats suivants si la parcelle contient encore un Arbre ou une Souche. Les Défenseurs peuvent agir à l’Accalmie. Une parcelle vide est évacuée immédiatement. |
| 10 · Tour 7 | L’Accalmie se joue avant le décompte. Il n’y a plus de contrôle de triomphe ni de construction ordinaire en fin de ce tour. |
| 11 · Rayon rasé | En première vague, aucune pose en forêt. Les tuiles autorisées restent accessibles. Si aucune pose n’est légale, le joueur passe. |
| 12 · Confirmation | Règle de table active par défaut en deuxième vague. Les joueurs encore en réflexion voient les mêmes intentions provisoires et peuvent réviser une fois simultanément. Si tous ont verrouillé, aucune pause supplémentaire. |
| 13 · Objectif des bots | Comparer conservation des arbres, équilibre et priorité au triomphe sur les mêmes tirages. Le score officiel applique la Repousse, sans prime en Arbres pour une fin anticipée. |
| 14 · Jeu sans chat | Aucun code de pose convenu, aucun plan transmis entre joueurs, aucune annonce pour le tour suivant. Les inférences fondées sur les informations rendues visibles par les règles restent possibles. |
| 15 · Rêves actifs | En première vague, tous les peuples peuvent viser un Rêve actif ayant de la place, y compris sur leurs deux propres frontières. |
| 16 · Tambour | En deuxième vague, un Défenseur des Humains et le Tambour suffisent pour la construction ordinaire d’un Rêve. Il faut deux places libres. Une autre candidature simultanée évince le Tambour. |
| 17 · Niveaux | `NORMAL` place le Bulldozer au rang 1 et l’Abatteuse au rang 2. `DIFFICILE` les place aux rangs 2 et 3. |

### Vérifications et interprétation

- [Cas ciblés](../tests/test_reference_rc5.py), [mise en place](../tests/test_coeur_scelle.py),
  [Coupe rase et confirmation](../tests/test_etape4_consolidation.py),
  [pouvoirs et rayon rasé](../tests/test_s1_engine_certification.py),
  [Accalmie finale](../tests/test_research.py) et [capacité des Rêves](../tests/test_dream_access.py).
- Pour le point 13, la sonde P2 compare les trois objectifs du B3 Attentif à
  cercle et graines identiques, séparément en NORMAL et en DIFFICILE. Les parties
  de référence de P1 servent aussi à P2, sans les rejouer. Dans
  `P2_eveil_sommeil_ablation`, l’équilibre correspond à `BOTH_ENABLED` en NORMAL
  et à `BOTH_ENABLED_DIFFICILE` en DIFFICILE. Les variantes `B3_CONSERVATION`
  et `B3_PRIORITE_TRIOMPHE` portent le suffixe du niveau.
  Dans `paired_contrasts`, lire les écarts en points (variante moins équilibre)
  du taux de triomphe, du score officiel avec Repousse et du score projeté au tour 7.
  `SPRINTEUR_BOTH` modifie aussi l’horizon et les préférences de construction.
  `NO_TRIOMPHE_7T` désactive les fins anticipées. Ces deux comparaisons restent
  distinctes. Pour un essai court, lancer `--study conservation` et
  `--study priorite-triomphe` avec les mêmes paramètres et compter le témoin une fois.
- Pour le point 14, chaque joueur doit décider à partir de sa vue. Les bots
  peuvent anticiper les actions des autres. Deux bots identiques peuvent aussi
  converger plus facilement que deux humains. Pour une conclusion sur BGA,
  confronter les résultats à des équipes mixtes et à des parties humaines sans chat.
  Recalculer les comparaisons sensibles à la coordination réalisées avant
  l’isolation des évaluations et des plans par joueur.

## Rapports JSON v2

Les noms des sections v1 sont conservés. Une erreur-type, des bornes, une
valeur p, une correction FDR ou une estimation réduite non calculables valent
`null`. Ne jamais les remplacer par zéro à la lecture. Les anciens fichiers v1
restent des archives dont les estimations doivent être recalculées avant usage.

- Le bilan principal, les taux par voie, tour et seuil ont les mêmes poids.
  Une strate observée (taille × difficulté) a le même poids que les autres,
  puis chaque cercle de cette strate, puis chaque répétition de ce cercle.
  Les médianes, queues de distribution, dividendes conditionnels et bilans
  descriptifs annexes décrivent les parties brutes.
- Les différences de `paired_contrasts` sont calculées **variante moins
  référence** sur des tirages communs, avant la moyenne. Les identifiants
  de cercle, de répétition et les deux graines doivent coïncider. Les portraits
  gardent leur signe historique (texte actif moins support neutre).
- La précision décrit les scénarios du panel retenu si chaque cellule est
  répliquée. Sinon elle décrit la variation entre moyennes des cercles par
  strate. L’intervalle de Student avec degrés de liberté de Welch est approché.
  Il suppose des unités indépendantes. Une strate sans réplication exploitable
  ou une variance globale nulle interdisent toute conclusion de significativité.
  Les comparaisons P1 à P6 restent exploratoires. Seuls les tests estimables
  des portraits entrent dans la correction de Benjamini-Hochberg.
- Le bloc `sampling` conserve le plan de l’échelle et les graines des sondes.
  Les 48 ou 96 départs d’équipes mixtes couvrent les huit strates, avec une
  ou deux occurrences de chaque pilote spécialisé par strate. Le mode rapide
  est volontairement réduit et ne représente pas ce plan.
