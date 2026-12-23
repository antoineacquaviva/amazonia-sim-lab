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
| Arrêt officiel | Veillée, Sommeil ou les deux aux tours 1 à 6, avec Repousse. Au tour 7, Enracinement automatique utile puis décompte | `test_research.py`, `test_v1_0_rc5_pre_v1.py` |
| Mesures | Distinguer score à l’arrêt officiel avec Repousse, taux de triomphe et projection au tour 7 avec poursuite. Un point de score relatif vaut 1 % des 11N palets initiaux | `test_s3_s4_s5_campaigns.py` |

Les compteurs de pauses et manipulations sont des approximations de la charge
de jeu. Seules des parties à table peuvent renseigner la durée vécue et le plaisir.
Les parties rapides vérifient le logiciel. Elles ne suffisent pas à classer les peuples.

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
