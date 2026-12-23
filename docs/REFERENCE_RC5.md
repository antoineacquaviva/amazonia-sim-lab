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
