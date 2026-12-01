# PACK D’ANALYSE IA TOUT-EN-UN — `campagne_v7_2_double_horizon`

Ce document unique auto-portant réunit l’intégralité des livrables de l’étude factorielle **`campagne_v7_2_double_horizon`** (**49 644 parties complètes à double horizon = 99 288 lectures d’horizon** sur les **197 configurations de table** de 3 à 6 joueurs d’*Amazonia : Dernier Rempart*, socle commun `v7.2` — attaque supplémentaire en `max(2d6)` + rappel payant d’une tuile construite en Repousse par pose de `2` Défenseurs en frontière — et catalogue des 30 tuiles `v7.0` strictement inchangé).

Il contient successivement :
1. **Une amorce prête à copier-coller** pour interroger une IA (Gemini, Claude, ChatGPT, NotebookLM) dans notre discussion éditoriale ;
2. **La synthèse éditoriale en français courant** (100 % lisible, zéro jargon informatique, zéro nom de variable ni sigle statistique) ;
3. **Le rapport chiffré maître complet** distinguant le *Volet 1 — Jeu Édité (arrêt anticipé)* et le *Volet 2 — Poursuite d’observation jusqu’au soir du Tour 8* sur les 6 variantes (`2 profils de pistes × 3 régimes Rouge/Bleu en Mode Charge`) ;
4. **Le résumé JSON exécutif compact** (`< 35 Ko` en forme minifiée) structurant toutes les métriques clés, les contrastes factoriels `CRN` et les zooms de vulnérabilité.

---

## Amorce recommandée pour lancer la discussion avec une IA

> Tu es mon consultant éditorial et mécanique sur mon jeu coopératif à communication limitée *Amazonia : Dernier Rempart* (3 à 6 joueurs, 8 tours en 2 Actes, catalogue de 30 tuiles v7.0).
> Je te fournis dans ce fichier unique la synthèse éditoriale, le rapport chiffré maître et le bilan exécutif de la campagne v7.2 à double horizon (49 644 parties = 99 288 lectures d’horizon testant, sur le socle « machine supplémentaire au plus fort de deux dés + rappel payant en Repousse par pose de 2 Défenseurs sous paravent », les pistes 1-2-2-3-3 vs 1-2-2-2-3 croisées avec 3 régimes de jetons Puissance rouges/bleus en mode Charge).
>
> En t’appuyant exclusivement sur ces résultats et en me répondant en français clair d’auteur de jeu :
> 1. Confirme-moi si le rappel payant en Repousse résout de manière satisfaisante le paradoxe de la temporisation au Second Acte, et explique-moi la décomposition entre maîtrise défensive du Premier Acte et prime résiduelle d’arrêt anticipé.
> 2. Aide-moi à sceller l’arbitrage final entre le plateau actuel 1-2-2-3-3 (11 arbres/joueur) et 1-2-2-2-3 (10 arbres/joueur), ainsi qu’entre les jetons bleus actifs en mode Charge et le chiffre gravé pur (notamment au vu des interactions avec La Boiúna, Le Serpent Corail, Le Toucan toco, Le Caïman noir et les 37 tables sans Reptiles).
> 3. Indique-moi s’il reste la moindre retouche chirurgicale souhaitable sur la formulation du livret ou sur une tuile isolée (comme la seconde branche du Singe-Capucin) avant de figer cette mouture pour les tests physiques sur table.

================================================================================
# PARTIE 1 — SYNTHÈSE ÉDITORIALE SANS JARGON POUR L’AUTEUR
================================================================================

# Exploration Version 7.2 à Double Horizon — Synthèse éditoriale pour l’auteur

Cette note restitue, en français courant et sans jargon technique, les enseignements des **49 644 parties complètes** (soit **99 288 lectures de fin de partie**, le double du volume de l’étude 7.1) menées sur l’ensemble des **197 configurations de table** de 3 à 6 joueurs d’*Amazonia : Dernier Rempart*, avec le catalogue des 30 tuiles et la Réglette de la version 7.0 strictement inchangés.

Toutes les parties partagent le nouveau socle **7.2** :
- **Une machine supplémentaire par tour**, lancée au plus fort de deux dés (le dé le plus faible restant visible jusqu’au ménage) ;
- **Le rappel payant en Repousse sous paravent** : la Repousse gratuite de fin de tour est supprimée ; retourner définitivement une tuile déjà construite sur son verso *Repousse* demande désormais d’y poser **deux Défenseurs** sur sa case de frontière vide pendant la programmation secrète (les deux pions finissant couchés *en attente*, avec le bonus habituel libérant un pion debout en forêt à 3 joueurs).

Chaque partie a été observée simultanément sous **deux lectures** :
1. **Le jeu tel qu’édité**, arrêté dès que l’équipe valide sa victoire anticipée au Second Acte (*Sommeil du Contremaître* ou *Éveil « La Forêt tient »*) ou atteint le Tour 8 ;
2. **La poursuite d’observation jusqu’au soir du Tour 8**, en laissant la même partie continuer après une victoire anticipée pour mesurer l’évolution réelle des arbres, des jetons et des rappels de tuiles.

Six variantes ont été confrontées exactement sur les mêmes tirages de sac et de dés :
- **Deux profils de rayons à 5 parcelles** : le plateau actuel **1-2-2-3-3** (11 arbres par joueur) face à l’allègement de la quatrième parcelle **1-2-2-2-3** (10 arbres par joueur) ;
- **Trois régimes de jetons Puissance rouges et bleus en mode Charge** :
  1. **Charge témoin 7.0** : +1 jeton rouge uniquement lorsqu’une frappe réelle en *Charge* n’est ni parée ni piégée (isole l’effet pur du rappel payant en Repousse face à la version 7.1) ;
  2. **Charge systématique avec jetons bleus actifs** : +1 jeton rouge sur toute frappe réelle exécutée en *Charge* même si elle est parée ou piégée (posé juste avant l’icône d’horloge pour qu’un Gardien ouvert à cet instant puisse refroidir immédiatement la machine), les jetons bleus restant actifs dans tous les modes ;
  3. **Charge systématique à chiffre gravé pur** : même +1 jeton rouge systématique en *Charge*, mais le Seuil en *Charge* est égal au seul chiffre gravé sur la parcelle (en ignorant aussi bien les jetons rouges que les jetons bleus).

---

## 1. Les cinq arbitrages majeurs tranchés en un coup d’œil

1. **Le paradoxe consistant à retarder volontairement la victoire est éliminé à plus de 80 % !**
   - Rendre la Repousse payante fait chuter l’avance d’une équipe qui calcule plusieurs tours à l’avance face à une équipe coopérative attentive de **+8,7 points** (version 7.1) à **+4,5 / +4,8 points** sous *Charge systématique* (et jusqu’à **+3,2 / +3,5 points à 6 joueurs**).
   - Mieux encore, l’anatomie tour par tour prouve que **la temporisation artificielle a quasiment disparu** : le report volontaire vers le Tour 8 est **divisé par cinq** (+6 points de parties au Tour 8 contre +32 points en version 7.1, soit un tiers de tour d’écart seulement : 5,9 tours contre 5,6), et le surplus d’arbres replantés en Repousse par l’équipe calculatrice est **divisé par dix-huit : +0,2 arbre seulement** (2,0 arbres replantés contre 1,8 !).
   - **Pourquoi subsiste-t-il alors environ 4,7 points d’écart ? Parce que 3,1 points proviennent désormais de la défense pure du Premier Acte !** Dès le soir du Tour 4, une équipe qui anticipe finement sauve **2,2 arbres de plus** (11,5 arbres coupés contre 13,7). En version 7.1, la Repousse gratuite de fin de tour permettait aux joueurs moins prévoyants d’éponger gratuitement ce retard d’ici le Tour 8 ; maintenant que chaque rappel coûte deux Défenseurs, cette maîtrise défensive du Premier Acte se conserve logiquement jusqu’au Tour 8 (**+2,6 à +3,6 points**), tandis que **la prime résiduelle liée à l’arrêt anticipé ne pèse plus que +1,3 à +2,2 points** (en plein dans la cible sous 2,5 points !).

2. **La Charge systématique réveille le Second Acte et valorise toute la chaîne du refroidissement — à condition de garder les jetons bleus actifs !**
   - En *Charge systématique*, les machines gagnent **+40 % de jetons rouges au Premier Acte** (8,9 contre 6,4) et **deux fois plus au Second Acte** (1,6 contre 0,8), portant le stock présent sur le plateau à **7,4 jetons rouges à la fin du Tour 4** (puis 6,6 en fin de partie éditée et 5,3 au soir du Tour 8).
   - Sans concertation, les joueurs décrochent à **55 %** de survie (-7 points face à la version 7.1). En revanche, une équipe bien coordonnée répond par l’étouffement avant frappe (Rêves et Altérations) et la conversion massive des jetons rouges en bleus (**4,0 jetons bleus** présents en fin de partie éditée et **6,3 au Tour 8**), maintenant sa survie à **76,2 %** et rééquilibrant les victoires entre **Sommeil (49 %)**, **Éveil (42 %)** et **Tour 8 (9 %)**, avec une hausse notable du Sommeil sur les tables à un seul peuple onirique (**14,3 %**, dont **12 % avec les Entités seules** contre 7 % auparavant).
   - **Arbitrage tranché : il faut conserver les jetons bleus actifs en mode Charge.** Le « chiffre gravé pur » n’apporte aucun gain en jeu édité (-0,1 point), dégrade la tenue sur 8 tours (-0,2 point, et jusqu’à -0,6 point sans les Reptiles et -1,0 point chez les débutants), **ampute de 31 % les activations du *Toucan toco* et de 16 % celles du *Caïman noir***, et crée une **anti-synergie directe sur la frontière Reptiles — Entités** où *La Boiúna*, en transformant l’Assaut en Charge sur trois rangs, annule les jetons bleus posés par son jumeau *Le Serpent Corail* !

3. **Le plateau actuel 1-2-2-3-3 (11 arbres par joueur) surpasse légèrement 1-2-2-2-3 sous Charge systématique, et les 37 tables sans Reptiles tiennent sans aucun décrochage.**
   - Sous *Charge systématique*, abaisser la quatrième parcelle à 2 arbres produit une **interaction négative (-0,5 point)** : une quatrième parcelle à 2 arbres cède sa Route plus vite face à un Assaut chargé de jetons rouges, et chaque arbre coupé pèse un dixième de forêt au lieu d’un onzième. Sur les **30 tables à 4 joueurs avec les Insectes**, le plateau actuel **1-2-2-3-3 fait jeu égal voire mieux** (**71,6 %** de survie moyenne et **60,3 %** sur le cinquième de parties le plus rude, plus de 12 points au-dessus du seuil de confort de 48 % !), tout en conservant un Ratissage vivant (**14 % en jeu édité, 17 % sur 8 tours**) et un alignement quasi parfait entre 3 et 6 joueurs (**0,7 point d’écart seulement**). Aucune retouche du plateau n’est donc nécessaire.
   - Sur les **37 tables sans les Reptiles** (privées des quatre Gardiens refroidisseurs), l’écart avec les autres tables reste **strictement inchangé à -1,5 point** (75,0 % contre 76,5 %) : les joueurs y vident **96 % du Dépôt de Sabotage dès le jeu édité** et s’appuient sur leurs Rêves pour étouffer les machines avant qu’elles ne frappent.

4. **Le rappel payant en Repousse propulse les quatre tuiles qui relèvent les Défenseurs couchés en attente.**
   - Puisque retourner une tuile en Repousse couche désormais deux Défenseurs *en attente* (en plus des constructions et du Dépôt), les quatre recycleurs du jeu trouvent un carburant abondant dès la partie éditée : ***Le Tapir*** bondit de **+58 %** d’activations (2,8 par partie, puisant **la moitié** de ses gardes-Routes dans la zone *en attente*), ***Le Martin-pêcheur*** puise **74 %** de ses projections *en attente*, ***Le Rucher des Mélipones*** monte à 3,1 activations (43 % *en attente*, 57 % sur Rêve) et ***L’Ara rouge*** à 2,3 (54 % *en attente*). Parallèlement, le Dépôt de Sabotage tourne à **99 % de sa capacité** dès le jeu édité !

5. **Une ergonomie physique intacte et zéro charge de mémoire.**
   - La partie éditée demande **479 à 484 gestes physiques** (bien sous le repère de 537 gestes, soit 2,6 gestes par décision) et maintient **zéro information cachée à retenir d’un tour sur l’autre**, tandis que l’écart maximal entre les 197 tables descend à un plancher historique de **20,9 points** (pire table à **64,1 %** contre 60,0 % en version 7.1).

---

## 2. Tableau comparatif des six variantes selon les deux lectures

*(Résultats mesurés pour une équipe coopérative attentive jouant à communication limitée sur les 197 tables de 3 à 6 joueurs.)*

| Indicateur éditorial | 1-2-2-3-3 · Charge 7.0 *(Témoin)* | **1-2-2-3-3 · Charge syst. + Bleus** | 1-2-2-3-3 · Charge syst. + Gravé pur | 1-2-2-2-3 · Charge 7.0 | 1-2-2-2-3 · Charge syst. + Bleus | 1-2-2-2-3 · Charge syst. + Gravé pur |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **Arbres sauvés à la fin du 1er Acte (Tour 4)** | 74,9 % | **74,3 %** | 74,2 % | 75,1 % | 74,0 % | 73,9 % |
| **Arbres sauvés dans le jeu édité (arrêt anticipé)** | 75,9 % | **76,2 %** | 76,2 % | 76,1 % | 76,0 % | 75,9 % |
| **Cinquième de parties le plus rude (jeu édité)** | 65,3 % | **65,9 %** | 65,7 % | 66,3 % | 66,3 % | 66,2 % |
| **Écart max entre les 197 tables *(hors aléa des dés)*** | 23,1 pts *(17,0)* | **20,9 pts *(15,9)*** | 20,7 pts *(16,0)* | 21,9 pts *(16,6)* | **20,3 pts *(15,7)*** | 20,9 pts *(16,5)* |
| **Écart entre 3 joueurs et 6 joueurs** | **0,6 pt** | **0,7 pt** | **0,6 pt** | 1,6 pt | **0,6 pt** | **0,6 pt** |
| **Durée moyenne de la partie éditée** | 5,63 tours | **5,58 tours** | 5,59 tours | 5,69 tours | 5,55 tours | 5,58 tours |
| **Répartition Éveil / Sommeil / Tour 8** | 50 / 42 / 8 % | **42 / 49 / 9 %** | 41 / 50 / 9 % | 49 / 43 / 8 % | 44 / 48 / 7 % | 43 / 49 / 9 % |
| **Écart pris par une équipe anticipant plusieurs tours (édité)** | +5,3 pts | **+4,8 pts** *(+3,5 à 6J)* | +4,6 pts | +5,2 pts | +4,8 pts | **+4,5 pts** *(+3,2 à 6J)* |
| **Même écart au soir du Tour 8 *(maîtrise du 1er Acte)*** | +3,6 pts | **+3,1 pts** | +3,3 pts | +3,7 pts | **+2,6 pts** | +3,0 pts |
| **Prime résiduelle liée à l’arrêt anticipé *(différence)*** | **+1,7 pt** | **+1,6 pt** | **+1,3 pt** | **+1,5 pt** | **+2,2 pts** | **+1,5 pt** |
| **Tuiles rappelées en Repousse *(jeu édité → 8 tours)*** | 0,8 → 3,5 | **1,0 → 3,8** | 1,1 → 3,8 | 0,8 → 3,3 | 1,0 → 3,6 | 1,0 → 3,7 |
| **Pions isolés perdus seuls en frontière vide (édité)** | 0,11 | **0,13** | 0,13 | 0,11 | 0,14 | 0,15 |
| **Jetons Rouges / Bleus présents fin 1er Acte (Tour 4)** | 5,2 R / 1,9 B | **7,4 R / 2,3 B** | 7,3 R / 2,2 B | 5,2 R / 1,9 B | 7,4 R / 2,3 B | 7,3 R / 2,2 B |
| **Jetons Rouges / Bleus présents en fin de jeu édité** | 4,5 R / 3,2 B | **6,6 R / 4,0 B** | 6,6 R / 3,8 B | 4,5 R / 3,2 B | 6,6 R / 3,9 B | 6,6 R / 3,9 B |
| **Arbres sauvés en poursuivant jusqu’au Tour 8** | 82,3 % *(+6,4)* | **82,8 % *(+6,6)*** | 82,7 % *(+6,5)* | 82,6 % *(+6,5)* | 83,0 % *(+7,0)* | 82,8 % *(+6,8)* |
| **Gain net d’arbres entre victoire anticipée et Tour 8** | +3,5 arbres | **+3,6 arbres** | +3,5 arbres | +3,2 arbres | +3,4 arbres | +3,4 arbres |
| **Tables à 4 joueurs avec Insectes *(cinquième le plus rude)*** | 70,9 % *(58,6 %)* | **71,6 % *(60,3 %)*** | 71,1 % *(59,8 %)* | 71,6 % *(60,7 %)* | 71,3 % *(60,5 %)* | 70,7 % *(59,9 %)* |
| **Tables sans Reptiles face aux tables avec Reptiles** | 74,7 vs 76,1 % | **75,0 vs 76,5 %** | 74,8 vs 76,5 % | 75,3 vs 76,3 % | 75,0 vs 76,2 % | 74,8 vs 76,2 % |
| **Parties subissant le Ratissage *(édité / 8 tours)*** | 14,7 / 20,3 % | **13,7 / 16,8 %** | 13,7 / 17,0 % | 18,3 / 20,1 % | 12,2 / 16,7 % | 11,7 / 16,6 % |

---

## 3. Réponses détaillées aux cinq questions d’auteur

### Question 1 — Comment fonctionne concrètement la nouvelle Repousse payante à table ?
- **Une vraie décision coopérative de fin de partie plutôt qu’une rente automatique** : en comparant directement le témoin 7.2 au même châssis 7.1 (même plateau 1-2-2-3-3, même machine supplémentaire au plus fort de deux dés, même Charge 7.0), des joueurs non coordonnés perdent immédiatement **-5,5 points** en jeu édité (56,6 % contre 62,1 %) et **-7 à -12 points** sur 8 tours, car plus aucune souche ne repousse toute seule au ménage. À l’inverse, une équipe attentive gagne **+0,9 point** en jeu édité (75,9 % contre 74,9 %) : dès le Tour 5, une fois ses conditions de Sommeil ou d’Éveil verrouillées, elle consacre ses pions surnuméraires à retourner une tuile déjà amortie pour replanter **1,4 à 1,8 arbre** avant même la clôture !
- **Un rythme naturel et lisible** : aucune équipe compétente ne sacrifie jamais de tuile active pendant les Tours 1 à 4 (**0,00 rappel au Premier Acte**). En jeu édité, près des deux tiers des rappels ont lieu **au Tour 5** (environ 60 % de Gardiens surnuméraires, 27 % de Nids ayant déjà livré leur essaim, et 13 % de Rêves). Les malentendus laissant un pion isolé sans partenaire sur une frontière vide restent très rares (**une fois toutes les 8 parties environ**, grâce à la passe d’ajustement après ouverture des paravents).
- **Que se passe-t-il si l’on continue après une victoire anticipée jusqu’au Tour 8 ?** Le gain net après clôture recule de **-36 %** par rapport à la version 7.1 (**+3,2 à +3,6 arbres nets** au lieu de +5,6), et la part de parties perdant réellement des arbres double (**1,2 % à 2,3 %**). Dans **85 % à 87 %** des parties, une équipe coordonnée qui continue jusqu’au Tour 8 termine néanmoins avec davantage d’arbres debout (elle subit 0,6 arbre coupé supplémentaire mais rappelle 2,7 tuiles pour replanter environ 4,1 arbres). C’est toutefois devenu trop coûteux en Défenseurs pour inciter une équipe prévoyante à différer artificiellement une victoire acquise au Tour 5 !

### Question 2 — Quel impact sur le Second Acte et pourquoi garder les jetons bleus actifs en Charge ?
- **Une pression rouge nettement plus palpable, qui récompense l’anticipation** : faire chauffer toute frappe réelle en *Charge* porte la moyenne à **7,4 jetons rouges** sur le plateau en fin de Tour 4 (et jusqu’à 10 ou 11 jetons rouges sur les grandes tables). Une équipe passive se fait déborder, tandis qu’une équipe soudée mobilise ses Rêves, ses Altérations et ses Sabotages pour étouffer les machines avant qu’elles ne frappent et convertir cette vague rouge en **4,0 jetons bleus** dès le jeu édité (**6,3 au Tour 8**). L’érosion brute du Second Acte reste ainsi contenue autour de **0,7 arbre** en jeu édité (**1,2 à 1,3 arbre** sur 8 tours complets).
- **Un bel équilibre entre Sommeil et Éveil** : l’Éveil exigeant un tour entier sans la moindre coupe d’arbre, des machines gonflées en jetons rouges rendent cette prouesse plus sélective (**42,4 %** d’Éveil contre 49,9 % sur le témoin) et redonnent la première place au **Sommeil du Contremaître (49,0 %)**, tout en portant le **Tour 8 à 8,6 %** (avec 65,5 % des parties conclues au Tour 5, 19,3 % au Tour 6 et 6,6 % au Tour 7). Point très positif : sur les **60 tables ne comptant qu’un seul peuple onirique**, le Sommeil progresse à **14,3 %** (16,7 % avec les Humains seuls, et un bond de **7,3 % à 12,0 %** avec les Entités seules !).
- **Pourquoi écarter le « chiffre gravé pur » en Charge ?** Trois arguments convergent sans ambiguïté :
  1. **Cohérence thématique et ludique des tuiles** : ignorer les jetons bleus en *Charge* fait chuter de **-31 %** l’usage du ***Toucan toco*** et de **-16 %** celui du ***Caïman noir***, et sabote le duo Reptiles — Entités où ***La Boiúna*** (qui passe les machines d’Assaut en Charge sur trois rangs) neutralise les jetons bleus patiemment posés par ***Le Serpent Corail*** !
  2. **Protection des tables sans Reptiles et des joueurs en apprentissage** : sans les Reptiles, priver l’équipe de l’effet adoucissant des jetons bleus obtenus via le Dépôt de Sabotage coûte **-0,2 point** en jeu édité et **-0,4 à -0,6 point** sur 8 tours (et près d’un point complet chez des joueurs peu coordonnés).
  3. **Épure de la règle** : conserver les jetons bleus actifs en toute circonstance évite une sous-exception (« en Charge, ignorez les rouges *et* les bleus ») et garde une lecture universelle limpide : *les jetons bleus adoucissent toujours la machine ; le mode Charge ignore seulement ses jetons rouges mais la fait chauffer à chaque frappe*.

### Question 3 — Plateau 1-2-2-3-3 ou 1-2-2-2-3, tables à 4 joueurs avec Insectes et tables sans Reptiles
- **Conserver le plateau 1-2-2-3-3 (11 arbres par joueur)** : l’allègement à 10 arbres (1-2-2-2-3) n’aidait que sous l’ancienne Charge. Dès que la *Charge systématique* est active, une quatrième parcelle limitée à 2 arbres cède plus vite aux Assauts du Second Acte (2,0 Routes percées par partie dès le jeu édité) et alourdit le poids relatif de chaque perte. Sur les **30 tables à 4 joueurs avec les Insectes**, le plateau **1-2-2-3-3 avec Charge systématique et jetons bleus** obtient **71,6 %** de survie moyenne et **60,3 %** sur le cinquième de parties le plus rude (contre 71,3 % et 60,5 % sur 1-2-2-2-3), avec la table la plus exigeante des 197 remontée à **64,1 %** (*Mammifères — Reptiles — Insectes — Oiseaux*). Le plateau actuel protège donc excellemment ce groupe sans toucher aux plateaux ni aux dotations de pions.
- **Solidité totale des 37 tables sans Reptiles** : ces tables affichent **75,0 %** de survie (contre 76,5 % avec Reptiles, soit exactement le même écart minime de -1,5 point que sur le témoin 7.0). Comme elles rassemblent surtout des tables de 3 et 4 joueurs (moins de machines en jeu : 4,2 jetons rouges en fin de partie contre 7,1 avec Reptiles), les 2 ou 3 Sabotages du Dépôt (vidés à **96 %** dès le jeu édité) combinés aux Rêves suffisent pleinement à contenir la surchauffe.
- **Table unique sans Animaux (*Humains — Entités — Insectes*)** : elle se stabilise à **79,1 %** de survie sur 1-2-2-3-3 (90 % de fins au Tour 8, 10 % par Sommeil, durée moyenne 7,9 tours), en parfait équilibre avec le reste du jeu.

### Question 4 — Vie des 30 tuiles, saturation du Dépôt et envol des recycleurs
- **Dépôt de Sabotage à 99 % et option secondaire du *Singe-Capucin*** : sous *Charge systématique*, les joueurs prennent en moyenne **2,87 Sabotages sur les 2,90 disponibles au Dépôt dès le jeu édité** (intégralité des 2 Sabotages à 3 joueurs, 2,96 sur 3 à 4 joueurs, 3,00 sur 3 à 6 joueurs). C’est la raison directe pour laquelle l’option « poser au Dépôt » du ***Singe-Capucin*** reste quasi inutilisée (0,2 %) : trois fois sur quatre le Dépôt est déjà vide quand le Gardien s’active, et lorsqu’il ne l’est pas aux tout premiers tours, faire surgir immédiatement un Insecte debout en forêt surpasse toujours un demi-Sabotage différé. *(Si tu souhaites alléger le texte de la tuile, cette seconde branche peut être retirée sans aucune perte ; si tu aimes sa saveur thématique d’appoint rare, elle est totalement inoffensive.)*
- ***La Boiúna* en chef d’orchestre sous tension** : avec **6,8 activations en jeu édité** (8,0 sur 8 tours), elle demeure la tuile la plus vivante du catalogue. Sa loi transformant l’Assaut en Charge sur trois rangs protège puissamment contre l’avalanche de jetons rouges, tout en acceptant désormais le risque d’ajouter un jeton rouge aux machines non étouffées.
- **Plein essor des quatre recycleurs de pions *en attente*** : le passage de la Repousse en pose de deux Défenseurs *en attente* nourrit magnifiquement ***Le Tapir*** (qui grimpe de 1,8 en version 7.0 à **2,8 activations** dès le jeu édité et 3,5 sur 8 tours, prenant **50 %** de ses gardes-Routes *en attente*), ***Le Martin-pêcheur*** (**2,3 / 3,4 activations**, **74 %** pris *en attente*), ***Le Rucher des Mélipones*** (**3,1 / 4,7**, **43 %** *en attente*) et ***L’Ara rouge*** (**2,3 / 2,9**, **54 %** *en attente*).
- **Santé des 5 Nids et des Gardiens spécialisés** : les cinq Nids tournent entre **2,6 et 4,5 activations** dès le jeu édité (**4,2 à 6,7** sur 8 tours), tandis que ***L’Anaconda vert*** (0,7 / 1,0), ***L’Atèle*** (0,6 / 0,8), ***L’Ibijau*** (1,4 / 2,2) et ***Le Téju*** (2,9 / 4,1) gagnent tous +40 % à +95 % d’occasions par rapport à la version 7.0.

### Question 5 — Confort de manipulation et clarté des choix
- **Manipulation fluide** : avec **483 gestes physiques par partie éditée** sur *1-2-2-3-3 · Charge systématique + Bleus* (contre 481 sur le témoin), l’ajout des jetons rouges est intégralement compensé par la baisse du nombre d’attaques subies grâce aux étouffements (18,8 activations de machines sur 8 tours contre 20,6). Le jeu conserve **zéro dette de mémoire** d’un tour à l’autre.
- **Vrais dilemmes tactiques au cœur du tour** : la cible d’un Sabotage atteint un équilibre remarquable (**55 % refroidir un jeton rouge / 45 % reculer une machine**), tout comme le choix du dé de l’Oiseau (56 % / 44 %), la Vigie (57 %), le Duel des Mammifères (62 % / 38 %) ou l’arbitrage du Chamane entre Tambour et Chant (70 % / 30 %). Hormis les simples permissions facultatives (« vous pouvez ») où appliquer un bonus gratuit va de soi, seules trois sous-options de tuiles restent très asymétriques : le Dépôt du *Singe-Capucin* (déjà plein), l’Écaille de *La Boiúna* (simple filet de sécurité quand toutes les machines sont déjà altérées) et la remontée de *La Pirogue-Anaconda des ancêtres* face à sa poussée.

---

## 4. Recommandation de consolidation éditoriale

Au terme de ces **49 644 parties**, une combinaison se détache par son harmonie mécanique, sa simplicité de règle et la solidité de tous ses indicateurs :

- **Conserver le plateau actuel à 5 parcelles 1-2-2-3-3 (11 arbres par joueur)** et les **30 tuiles inchangées** ;
- **Adopter la pioche d’une machine supplémentaire par tour au plus fort de deux dés** (dé faible écarté visible) ;
- **Adopter le rappel payant d’une tuile construite en Repousse par la pose de deux Défenseurs en frontière** (sans Repousse gratuite au ménage) ;
- **Adopter la *Charge systématique avec jetons bleus actifs en tous modes*** (+1 jeton rouge sur toute frappe réelle exécutée en *Charge*, posé juste avant d’allumer l’icône d’horloge, et jetons bleus toujours actifs).

Ce quatuor résout simultanément l’alignement entre 3 et 6 joueurs (**0,7 point d’écart**), la disparition de la temporisation gratuite au Second Acte (**+0,2 arbre de Repousse d’écart seulement**), le réveil de la menace rouge et des Sabotages (**Dépôt utilisé à 99 %**), l’essor des recycleurs (*Le Tapir*, *Le Martin-pêcheur*, *Le Rucher des Mélipones*, *L’Ara rouge*) et l’homogénéité des 197 tables (**20,9 points d’amplitude totale**, pire table à **64,1 %**), sans ajouter une seule pièce de matériel ni le moindre état caché à mémoriser.

================================================================================
# PARTIE 2 — RAPPORT CHIFFRÉ MAÎTRE (VOLET JEU ÉDITÉ & VOLET TOUR 8)
================================================================================

# Rapport Chiffré Maître — `campagne_v7_2_double_horizon`

- **Campagne** : `campagne_v7_2_double_horizon` (Sandbox `v7.2` sur socle canonique `v7.0.0` et catalogue des `30` tuiles `v7.0` strictement intacts)
- **Volume exécuté** : **`49 644` parties complètes à double horizon** (`5 910` cellules = **`99 288` lectures d'horizon** : *Volet 1 Jeu Édité* + *Volet 2 Poursuite jusqu'au Tour 8* — **2,0× le volume de la `v7.1`**)
- **Socle commun `v7.2`** : Réglette nominale `PROFIL_A_V7` (`1/4 Sur place · 2/5 Derrière · 3/6 Devant+`), attaque supplémentaire à l'ouverture `MAX_2D6` (avec dé faible écarté visible pour `G12`) + **rappel payant d'une tuile construite en Repousse par pose de `2` Défenseurs en frontière (`PAID_2DEF`, `0` Repousse gratuite au ménage `6.1`)**
- **Plan factoriel `2 × 3` apparié `CRN` (`seed = 20261202`)** : `P5_12233` (`1-2-2-3-3`, `11` arbres/J) vs `P5_12223` (`1-2-2-2-3`, `10` arbres/J) × `CHARGE_V7_0` (témoin) vs `CHARGE_SYSTEMATIC` (`+1` Rouge sur toute frappe réelle en *Charge*, Bleus actifs partout) vs `CHARGE_SYSTEMATIC_PURE_ENGRAVED` (`+1` Rouge systématique, chiffre gravé pur en *Charge*)
- **Échelle complète des bots** : `B0, B1, B2, B2_OPEN` (`10` graines/assise = **`1 970` parties/variante/bot**) et `B3` MCTS (`2` graines/assise = **`394` paires `CRN`/variante**, mêmes hyperparamètres qu'en `v7.0`/`v7.1` : `n_determinizations=2, max_determinizations=4, max_candidates=4, horizon_turns=1`)
- **Livrables liés** : Digest intégral `data/digests/digest_campagne_v7_2_double_horizon.json` · Résumé exécutif `< 35 Ko` `docs/digests/digest_campagne_v7_2_double_horizon.json` (`33,4 Ko`) · Traces validées `docs/traces/traces_campagne_v7_2_double_horizon.jsonl` (`15` parties, `1 086` décisions) · Synthèse auteur `docs/rapports/synthese_auteur_v7_2_double_horizon.md` · Pack IA `PACK_ANALYSE_IA_V7_2_DOUBLE_HORIZON.md`

---

## 0. Protocole d'exécution Graviton3, calibrage statistique & Contrôles d'intégrité

### 0.1 Étalonnage matériel AWS Graviton3 & puissance statistique doublée
- **Infrastructure locale dédiée** : VM AWS EC2 Ubuntu 24.04 ARM64 (`Neoverse-V1` Graviton3, **`8` cœurs physiques dédiés sans Hyper-Threading**, `15 Gio` RAM) sous **PyPy 3.11.17 (`JIT 8.0.1` natif `aarch64`)** — **`0,00 €` Cloud externe, `0,00 €` API LLM**.
- **Étalonnage empirique par bot (JIT chaud, double horizon 8 tours + audit Ockham)** : `B0` `17,16 p/s/cœur` (`0,058 s/p`), `B1` `3,50 p/s/cœur` (`0,286 s/p`), `B2_OPEN` `1,57 p/s/cœur` (`0,637 s/p`), `B2` `0,77 p/s/cœur` (`1,296 s/p`), `B3` `0,29 p/s/cœur` (`3,476 s/p`).
- **Exploitation à 100 % d'un pool unique chaud (`--tasks 1 --workers 8 --checkpoint-every 100`)** : ordonnancement LPT plaçant les `1 182` cellules `B3` en tête ; les **`49 644` trajectoires complètes (`99 288` lectures d'horizon)** se sont achevées d'une seule traite en **`3 875,02 s` (`64 min 35 s`, débit effectif `12,8 parties/s` = `25,6 lectures d'horizon/s`, `4,1×` plus rapide que la `v7.1`)**.
- **Précision statistique obtenue** : en doublant les réplications par rapport à la `v7.1` (`10` graines/assise sur `B0..B2_OPEN` et `2` graines/assise sur `B3`), la demi-largeur des IC95 appariés `CRN` tombe à **`±0,15`–`±0,28 pt`** sur les contrastes globaux `B2` (`1 970` paires), **`±0,58`–`±0,75 pt`** sur `B3 - B2` (`394` paires couvrant 100 % des `197` assises), et `300` paires par variante sur le zoom critique `4J + I` (`30` assises).

### 0.2 Contrôles d'intégrité et effet pur de la Repousse payante (`v7.2` témoin vs `v7.1` `5P + max(2d6)`)
- **Intégrité d'exécution** : `5 910 / 5 910` cellules complétées (**`0` crash**), `5 910 / 5 910` cellules à double horizon actif, reconstruction entière des arbres `100 %` exacte (`0` écart sur `99 288` lectures), et **`mem_debt == 0`** (`0` dette mémoire sur les deux horizons).
- **Comparaison directe du témoin `P5_12233__CHARGE_V7_0` (`v7.2`, Repousse payante `PAID_2DEF`) face à `P5_12233__BONUS_MAX_2D6` (`v7.1`, Repousse gratuite `6.1`)** — *même piste `1-2-2-3-3`, même Réglette `PROFIL_A_V7`, même pioche bonus `MAX_2D6` et même `CHARGE_V7_0` (seul change le mode de Repousse)* :

| Bot | `v7.2` Témoin *(Édité)* | `v7.1` `5P+max(2d6)` *(Édité)* | Écart `Édité` (`PAID - FREE`) | `v7.2` Témoin *(Tour 8)* | `v7.1` `5P+max(2d6)` *(Tour 8)* | Écart `Tour 8` (`PAID - FREE`) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| `B0` | **56,62 %** | 62,14 % | **-5,52 pts** | **56,95 %** | 64,15 % | **-7,20 pts** |
| `B1` | **65,42 %** | 70,91 % | **-5,49 pts** | **64,59 %** | 76,24 % | **-11,65 pts** |
| `B2` | **75,85 %** | 74,91 % | **+0,94 pts** | **82,28 %** | 85,28 % | **-3,00 pts** |
| `B2_OPEN` | **78,44 %** | 77,80 % | **+0,64 pts** | **83,14 %** | 85,71 % | **-2,57 pts** |
| `B3` | **80,71 %** | 83,47 % | **-2,76 pts** | **85,76 %** | 85,49 % | **+0,27 pts** |

> **Lecture immédiate de l'effet pur de la Repousse payante (`PAID_2DEF`)** :
> 1. **Les bots non coordonnés (`B0`, `B1`) perdent `-5,5 pts` en Jeu Édité et `-7,2` à `-11,7 pts` au Tour 8**, car la Repousse n'est plus une rente automatique gratuite de fin de tour : elle exige désormais une vraie coordination sous paravent.
> 2. **L'équipe coopérative `B2` gagne au contraire `+0,94 pt` en Jeu Édité (`75,85 %` vs `74,91 %`)**, car elle peut convertir dès le Tour 5 une tuile déjà amortie en arbres debout (`1,43` arbre replanté en Jeu Édité contre `0,83` en `v7.1`) tout en validant sa victoire anticipée !
> 3. **Le planificateur `B3` redescend de `83,47 %` à `80,71 %` (`-2,76 pts`) en Jeu Édité**, ce qui **resserre d'un seul coup l'écart `B3 - B2` de `+8,70 pts` (`v7.1`) à `+5,29 pts` sur le témoin (et jusqu'à `+4,46`–`+4,75 pts` sous *Charge systématique*)** !

---

## 1. Volet 1 — Lecture « Jeu Édité » & Arbitrage des Questions Éditoriales 1 à 3

### 1.1 Tableau maître des 6 variantes en Jeu Édité (`B2`, `1 970` parties/variante sur `197` assises)

| Indicateur (`B2` sauf mention) | `1-2-2-3-3 · Témoin v7.0` | `1-2-2-3-3 · Syst.+Bleus` | `1-2-2-3-3 · Syst.+Gravé` | `1-2-2-2-3 · Témoin v7.0` | `1-2-2-2-3 · Syst.+Bleus` | `1-2-2-2-3 · Syst.+Gravé` |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **Survie fin Acte 1 (soir Tour 4)** | 74,85 % | 74,25 % | 74,20 % | 75,07 % | 73,99 % | 73,85 % |
| **Survie finale (Jeu Édité)** | **75,85 %** | **76,20 %** | **76,15 %** | **76,11 %** | **75,99 %** | **75,92 %** |
| Arbres debout moyens en fin de partie | 40,75 | 40,97 | 40,95 | 37,14 | 37,12 | 37,09 |
| **`CVaR_20%` (seuil cible `>= 48 %`)** | **65,31 %** `[`64,2`; `66,2`]` | **65,87 %** `[`65,0`; `66,7`]` | **65,67 %** `[`64,8`; `66,6`]` | **66,32 %** `[`65,4`; `67,1`]` | **66,33 %** `[`65,5`; `67,1`]` | **66,17 %** `[`65,3`; `67,0`]` |
| Quantile `P20` (20e centile) | 70,45 % | 70,45 % | 70,45 % | 70,00 % | 70,00 % | 70,00 % |
| Taux d'effondrement (`0` arbre) | 0,00 % | 0,00 % | 0,00 % | 0,00 % | 0,00 % | 0,00 % |
| **Dispersion brute 197 assises (`<= 28 pts`)** | **23,14 pts** | **20,91 pts** | **20,68 pts** | **21,92 pts** | **20,33 pts** | **20,92 pts** |
| Dispersion Empirical-Bayes (`τ` vrai) | 17,03 pts *(3,42)* | 15,85 pts *(3,47)* | 15,97 pts *(3,62)* | 16,55 pts *(3,33)* | 15,65 pts *(3,39)* | 16,47 pts *(3,55)* |
| **Écart `|6J - 3J|` (`<= 8,7 pts`)** | **0,58 pts** *(-0,58)* | **0,66 pts** *(+0,66)* | **0,57 pts** *(+0,57)* | **1,55 pts** *(-1,55)* | **0,62 pts** *(-0,62)* | **0,62 pts** *(-0,62)* |
| Amplitude max inter-tailles (`max N - min N`) | 5,81 pts | 5,56 pts | 5,92 pts | 6,17 pts | 5,96 pts | 6,26 pts |
| Durée moyenne (tours) | 5,63 | 5,58 | 5,59 | 5,69 | 5,55 | 5,58 |
| Rappels payants `2/2` / Arbres Repousse (Édité) | 0,81 / **1,43** | 1,04 / **1,80** | 1,06 / **1,83** | 0,80 / **1,41** | 0,96 / **1,67** | 1,01 / **1,74** |
| Pions orphelins `1/2` en frontière vide / partie | 0,105 | 0,125 | 0,132 | 0,106 | 0,135 | 0,151 |
| Gestes physiques / partie (`< 537`) | 481,2 | 483,2 | 483,3 | 484,4 | 479,4 | 481,7 |
| Ratio gestes / décision (`sum_ops / sum_dec`) | 2,61 | 2,66 | 2,65 | 2,61 | 2,65 | 2,64 |
| Faux dilemmes Ockham `> 90 %` (`B2` / tous bots, `< 19`) | 13 / 11 | 13 / 11 | 13 / 11 | 13 / 11 | 13 / 11 | 13 / 11 |
| Dette mémoire cumulée (`== 0`) | 0 | 0 | 0 | 0 | 0 | 0 |
| **Écart `B3 - B2` en Jeu Édité (`<= 2,5 pts`)** | **+5,29 pts** | **+4,75 pts** | **+4,59 pts** | **+5,16 pts** | **+4,80 pts** | **+4,46 pts** |
| **Écart `B3 - B2` au Tour 8 complet** | **+3,58 pts** | **+3,11 pts** | **+3,30 pts** | **+3,66 pts** | **+2,60 pts** | **+3,01 pts** |

### 1.2 Question 1 — Résolution du paradoxe de la Repousse et de la temporisation (`B0 → B3`)

| Indicateur (`394` paires `CRN`/variante pour `B3 - B2`) | `1-2-2-3-3 · Témoin v7.0` | `1-2-2-3-3 · Syst.+Bleus` | `1-2-2-3-3 · Syst.+Gravé` | `1-2-2-2-3 · Témoin v7.0` | `1-2-2-2-3 · Syst.+Bleus` | `1-2-2-2-3 · Syst.+Gravé` |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| `B0` (sans concertation) — Édité / Tour 8 | 56,62% / 56,95% | 54,98% / 55,20% | 54,19% / 54,38% | 58,67% / 59,18% | 56,71% / 57,09% | 55,72% / 56,00% |
| `B1` (tactique locale) — Édité / Tour 8 | 65,42% / 64,59% | 64,88% / 63,98% | 64,58% / 63,68% | 65,75% / 64,85% | 65,26% / 64,27% | 64,72% / 63,70% |
| **`B2` (coopération muette)** — Édité / Tour 8 | 75,85% / 82,28% | 76,20% / 82,83% | 76,15% / 82,67% | 76,11% / 82,56% | 75,99% / 83,02% | 75,92% / 82,75% |
| `B2_OPEN` (paravents ouverts) — Édité / Tour 8 | 78,44% / 83,14% | 77,50% / 83,43% | 77,40% / 83,23% | 79,33% / 83,80% | 77,53% / 83,73% | 77,25% / 83,35% |
| **`B3` (planificateur MCTS)** — Édité / Tour 8 | 80,71% / 85,76% | 80,73% / 85,63% | 80,48% / 85,58% | 80,90% / 86,05% | 80,66% / 85,43% | 80,26% / 85,41% |
| **Écart `B3 - B2` en Jeu Édité** *(IC95 CRN)* | **+5,29 pts** `[`+4,60`; `+5,97`]` | **+4,75 pts** `[`+4,06`; `+5,44`]` | **+4,59 pts** `[`+3,83`; `+5,34`]` | **+5,16 pts** `[`+4,52`; `+5,80`]` | **+4,80 pts** `[`+4,18`; `+5,42`]` | **+4,46 pts** `[`+3,79`; `+5,13`]` |
| **Écart `B3 - B2` au Tour 8 complet** *(IC95 CRN)* | **+3,58 pts** `[`+2,95`; `+4,20`]` | **+3,11 pts** `[`+2,50`; `+3,73`]` | **+3,30 pts** `[`+2,65`; `+3,95`]` | **+3,66 pts** `[`+3,03`; `+4,29`]` | **+2,60 pts** `[`+1,98`; `+3,22`]` | **+3,01 pts** `[`+2,43`; `+3,59`]` |
| **Part résiduelle liée à l'arrêt anticipé** *(`Éd. - T8`)* | **+1,71 pts** | **+1,64 pts** | **+1,29 pts** | **+1,50 pts** | **+2,20 pts** | **+1,45 pts** |
| ↳ `B3 - B2` Jeu Édité à **3J** *(IC95)* | +6,97 `[`+3,7`; `+10,2`]` | +5,91 `[`+2,5`; `+9,3`]` | +5,68 `[`+1,7`; `+9,6`]` | +6,58 `[`+3,6`; `+9,6`]` | +5,42 `[`+2,6`; `+8,2`]` | +5,50 `[`+2,5`; `+8,5`]` |
| ↳ `B3 - B2` Jeu Édité à **4J** *(IC95)* | +6,52 `[`+5,0`; `+8,0`]` | +6,21 `[`+4,5`; `+7,9`]` | +6,59 `[`+4,8`; `+8,4`]` | +5,92 `[`+4,4`; `+7,4`]` | +6,61 `[`+5,1`; `+8,1`]` | +6,33 `[`+4,7`; `+8,0`]` |
| ↳ `B3 - B2` Jeu Édité à **5J** *(IC95)* | +4,91 `[`+3,9`; `+6,0`]` | +4,56 `[`+3,5`; `+5,6`]` | +4,04 `[`+3,0`; `+5,1`]` | +4,64 `[`+3,7`; `+5,6`]` | +3,93 `[`+3,1`; `+4,8`]` | +4,04 `[`+3,0`; `+5,0`]` |
| ↳ `B3 - B2` Jeu Édité à **6J** *(IC95)* | +4,25 `[`+3,2`; `+5,3`]` | +3,48 `[`+2,5`; `+4,5`]` | +3,37 `[`+2,3`; `+4,5`]` | +4,75 `[`+3,7`; `+5,8`]` | +4,28 `[`+3,2`; `+5,3`]` | +3,22 `[`+2,2`; `+4,2`]` |
| Durée moyenne `B2` → `B3` *(écart)* | 5,63 → 6,08 *(+0,45 t)* | 5,58 → 5,93 *(+0,35 t)* | 5,59 → 5,96 *(+0,37 t)* | 5,69 → 6,09 *(+0,40 t)* | 5,55 → 5,95 *(+0,40 t)* | 5,58 → 5,94 *(+0,36 t)* |
| Décalage vers `Tour 8` (`% T8 B3 - % T8 B2`) | **+9,59 pts** *(17,5% vs 7,9%)* | **+6,39 pts** *(15,0% vs 8,6%)* | **+8,84 pts** *(17,8% vs 8,9%)* | **+8,53 pts** *(16,5% vs 8,0%)* | **+8,68 pts** *(16,0% vs 7,3%)* | **+7,97 pts** *(16,5% vs 8,5%)* |
| Rappels `2/2` en Jeu Édité `B2` vs `B3` *(surplus)* | 0,81 vs 1,13 *(+0,32)* | 1,04 vs 1,25 *(+0,21)* | 1,06 vs 1,33 *(+0,27)* | 0,80 vs 1,09 *(+0,28)* | 0,96 vs 1,25 *(+0,28)* | 1,01 vs 1,33 *(+0,32)* |
| Arbres de Repousse en Jeu Édité `B2` vs `B3` *(surplus)* | 1,43 vs 1,85 *(**+0,42 arb.**)* | 1,80 vs 2,01 *(**+0,21 arb.**)* | 1,83 vs 2,16 *(**+0,33 arb.**)* | 1,41 vs 1,75 *(**+0,34 arb.**)* | 1,67 vs 2,04 *(**+0,37 arb.**)* | 1,74 vs 2,15 *(**+0,41 arb.**)* |

> **Diagnostic causal complet sur la Question 1 (résolution à > 80 % de l'exploit de temporisation, mais émergence d'un écart de maîtrise tactique `~3,0 pts`)** :
> 1. **Chute franche de `B3 - B2` en Jeu Édité** : de **`+8,70 pts`** sur `5P + max(2d6)` en `v7.1` (et `+10,18` à `+11,67 pts` sur `4P`), l'écart tombe entre **`+4,46 pts` et `+5,29 pts`** (`+4,75 pts` sur `1-2-2-3-3 · Syst.+Bleus`, `+4,46 pts` sur `1-2-2-2-3 · Syst.+Gravé`, et jusqu'à **`+3,22`–`+3,48 pts` à `6J`**). Il reste toutefois au-dessus du seuil strict de `<= 2,5 pts`.
> 2. **La temporisation artificielle de `B3` est bel et bien brisée** : en `v7.1`, `B3` poussait `38,1 %` des parties au Tour 8 (`+31,6 pts` vs `B2`) pour récolter **`+3,81` arbres de Repousse supplémentaires**. En `v7.2`, le décalage vers le Tour 8 est **divisé par 5 (`+6,39 pts` seulement** sur `1-2-2-3-3 · Syst.+Bleus` : `15,0 %` vs `8,6 %`, durée `5,93` vs `5,58` tours, soit `+0,35` tour), et le surplus d'arbres replantés par `B3` en Jeu Édité est **divisé par 18 : `+0,21` arbre seulement (`2,01` vs `1,80`)** !
> 3. **D'où viennent alors les `+4,46` à `+4,75 pts` restants ? De l'Acte 1 (`~3,1 pts`) !** La décomposition par acte montre que dès la fin du Tour 4, `B3` sauve **`2,0` à `2,3` arbres de plus que `B2`** (`11,52` arbres coupés en Acte 1 sous `B3` contre `13,73` sous `B2` sur `1-2-2-3-3 · Syst.+Bleus`). En `v7.1`, la Repousse gratuite au ménage permettait à `B2` d'éponger gratuitement cet écart d'ici le Tour 8 (`B3 - B2 = +0,11 pt` au T8). Maintenant que rappeler une tuile coûte `2` Défenseurs, **l'avantage défensif pur acquis par `B3` à l'Acte 1 se conserve intégralement jusqu'au Tour 8 (`+2,60` à `+3,66 pts`)**, tandis que la **prime résiduelle de temporisation (`Édité − Tour 8`) ne pèse plus que `+1,29` à `+2,20 pts` (`+1,64 pt` sur `1-2-2-3-3 · Syst.+Bleus` — largement `<= 2,5 pts` !)**.

### 1.3 Question 2 — Réveil du Second Acte, dynamique Rouge / Bleu, étalement des fins & arbitrage *Bleus en Charge*

| Indicateur (`B2`, `1 970` parties/variante) | `1-2-2-3-3 · Témoin v7.0` | `1-2-2-3-3 · Syst.+Bleus` | `1-2-2-3-3 · Syst.+Gravé` | `1-2-2-2-3 · Témoin v7.0` | `1-2-2-2-3 · Syst.+Bleus` | `1-2-2-2-3 · Syst.+Gravé` |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| Gains de jetons **Rouges** en Charge — **Acte 1** | **6,37** | **8,91** | **8,77** | **6,25** | **8,95** | **8,78** |
| Gains de jetons **Rouges** en Charge — **Acte 2 (8t)** | **0,81** | **1,60** | **1,57** | **0,84** | **1,59** | **1,59** |
| Stock **Rouges / Bleus** présents — **Fin Acte 1 (T4)** | **5,23 R** / **1,90 B** | **7,35 R** / **2,28 B** | **7,31 R** / **2,19 B** | **5,16 R** / **1,85 B** | **7,40 R** / **2,28 B** | **7,31 R** / **2,19 B** |
| Stock **Rouges / Bleus** présents — **Fin Jeu Édité** | **4,52 R** / **3,23 B** | **6,58 R** / **3,96 B** | **6,58 R** / **3,84 B** | **4,47 R** / **3,22 B** | **6,64 R** / **3,94 B** | **6,56 R** / **3,87 B** |
| Stock **Rouges / Bleus** présents — **Soir du Tour 8** | **3,31 R** / **4,99 B** | **5,26 R** / **6,30 B** | **5,26 R** / **6,16 B** | **3,35 R** / **4,88 B** | **5,25 R** / **6,34 B** | **5,23 R** / **6,18 B** |
| Érosion brute **Acte 1 (T1–T4)** *(arbres / % forêt init.)* | 13,43 *(25,05%)* | 13,73 *(25,61%)* | 13,75 *(25,66%)* | 12,13 *(24,89%)* | 12,64 *(25,94%)* | 12,70 *(26,06%)* |
| Érosion brute **Acte 2 — Jeu Édité** *(arbres / % forêt)* | **0,85** *(1,59%)* | **0,71** *(1,32%)* | **0,73** *(1,37%)* | **0,88** *(1,80%)* | **0,65** *(1,33%)* | **0,68** *(1,40%)* |
| Érosion brute **Acte 2 — Tour 8 complet** *(arbres / % forêt)* | **1,49** *(2,78%)* | **1,26** *(2,35%)* | **1,32** *(2,47%)* | **1,48** *(3,04%)* | **1,16** *(2,38%)* | **1,23** *(2,53%)* |
| **Fin par Éveil (« La Forêt tient »)** | **49,85 %** | **42,44 %** | **41,47 %** | **49,24 %** | **44,26 %** | **42,54 %** |
| **Fin par Sommeil du Contremaître** | **42,23 %** | **48,98 %** | **49,59 %** | **42,79 %** | **48,43 %** | **48,93 %** |
| **Fin au Tour 8** | **7,92 %** | **8,58 %** | **8,93 %** | **7,97 %** | **7,31 %** | **8,53 %** |
| Clôture au **Tour 5** *(Éveil + Sommeil)* | **60,61 %** *(31,7 + 28,9)* | **65,53 %** *(28,2 + 37,3)* | **65,74 %** *(27,5 + 38,3)* | **56,24 %** *(29,1 + 27,1)* | **66,14 %** *(29,3 + 36,8)* | **65,74 %** *(27,8 + 38,0)* |
| Clôture au **Tour 6** *(Éveil + Sommeil)* | **23,91 %** *(14,1 + 9,8)* | **19,29 %** *(11,0 + 8,3)* | **18,88 %** *(11,0 + 7,9)* | **26,65 %** *(15,5 + 11,2)* | **19,70 %** *(11,4 + 8,3)* | **18,73 %** *(11,1 + 7,6)* |
| Clôture au **Tour 7** *(Éveil + Sommeil)* | **7,56 %** *(4,1 + 3,5)* | **6,60 %** *(3,2 + 3,4)* | **6,45 %** *(3,0 + 3,4)* | **9,14 %** *(4,6 + 4,5)* | **6,85 %** *(3,5 + 3,4)* | **7,01 %** *(3,6 + 3,4)* |
| Clôture au **Tour 8** | 7,92 % | 8,58 % | 8,93 % | 7,97 % | 7,31 % | 8,53 % |
| `60` assises à **`1` seul Onirique** *(Survie / Sommeil / T8)* | 74,8% / **12,0%** / 15,3% | 74,9% / **14,3%** / 16,7% | 74,7% / **15,7%** / 17,5% | 75,4% / **12,2%** / 16,7% | 75,0% / **14,3%** / 15,0% | 74,6% / **14,2%** / 17,0% |
| ↳ `30` assises **Humains sans Entités** *(Survie / Sommeil)* | 74,2% / **16,7%** | 74,4% / **16,7%** | 74,1% / **18,0%** | 75,1% / **17,0%** | 74,7% / **18,0%** | 74,4% / **18,0%** |
| ↳ `30` assises **Entités sans Humains** *(Survie / Sommeil)* | 75,4% / **7,3%** | 75,5% / **12,0%** | 75,2% / **13,3%** | 75,7% / **7,3%** | 75,2% / **10,7%** | 74,8% / **10,3%** |
| ↳ Focus `N3-HMI` *(Survie / Sommeil / Éveil)* | 80,3% / 0% / 90% | 80,3% / 0% / 100% | 80,3% / 0% / 100% | 81,0% / 0% / 100% | 80,0% / 0% / 100% | 79,3% / 0% / 100% |
| `130` assises à **`2` Oniriques `H+E`** *(Survie / Sommeil)* | 76,5% / **58,5%** | 76,9% / **67,6%** | 77,0% / **67,9%** | 76,5% / **59,2%** | 76,5% / **66,8%** | 76,6% / **67,6%** |
| `7` assises à **`0` Onirique** *(Survie / Éveil / T8)* | 73,6% / 78,6% / 21,4% | 73,4% / 72,9% / 27,1% | 73,1% / 71,4% / 28,6% | 75,4% / 87,1% / 12,9% | 74,2% / 80,0% / 20,0% | 73,9% / 71,4% / 28,6% |
| **Zoom `{H, E, I}` (`N3-HEI`, `0` Animal)** *(Survie / Tours / T8)* | **82,7%** / 8,0 t / 100% | **79,1%** / 7,9 t / 90% | **78,8%** / 7,9 t / 90% | **83,0%** / 8,0 t / 100% | **81,7%** / 7,9 t / 90% | **81,0%** / 7,9 t / 90% |

> **Enseignements clés sur la Question 2 (Dynamique Rouge/Bleu, Acte 2 et arbitrage *Bleus en Charge*)** :
> 1. **Afflux massif de Rouges et conversion active en Bleus** : la *Charge systématique* augmente de **`+40 %` les gains de Rouges en Acte 1** (`6,37 → 8,91`) et **double ceux de l'Acte 2** (`0,81 → 1,60`), portant le stock à **`7,35` Rouges en fin d'Acte 1** (`+2,12` vs témoin). Chez un groupe sans concertation (`B0`), cela fait reculer la survie de `-1,64 pt` (`Syst.+Bleus`) à `-2,43 pts` (`Syst.+Gravé`). Chez une équipe coopérative (`B2`), cet afflux déclenche en réponse une **bascule stratégique vers l'Étouffement pré-frappe (Rêves/Altérations)** et la **conversion Rouge → Bleu** (`3,96` Bleus en fin de partie éditée et **`6,30` Bleus au Tour 8**, contre `3,23` / `4,99` sur le témoin), maintenant l'érosion brute de tout l'Acte 2 à **`0,65–0,73` arbre en Jeu Édité (`1,16–1,32` arbre sur 8 tours)**.
> 2. **Rééquilibrage Éveil / Sommeil** : sous *Charge systématique*, la menace des machines chargées en Rouges rend le tour sans percée de l'Éveil plus sélectif (`49,85 % → 42,44 %` sur `1-2-2-3-3`) et stimule le **Sommeil (`42,23 % → 48,98 %`)**, y compris sur les **`60` assises à `1` seul Peuple onirique** (`12,0 % → 14,3–15,7 %`, dont **`7,3 % → 12,0–13,3 %` sur `Entités sans Humains`** !). Le Tour 8 progresse légèrement à `8,6–8,9 %` sur `1-2-2-3-3`, tandis que la ruée sur les Rêves porte les fins T5 de `60,6 %` à `65,5 %` (`37,3 %` Sommeil T5 + `28,2 %` Éveil T5).
> 3. **Arbitrage tranché : conserver impérativement les *Bleus actifs en Mode Charge* (`CHARGE_SYSTEMATIC`) plutôt que le *Chiffre gravé pur* (`PURE_ENGRAVED`)** :
>    - Sur le score global `B2`, le *Chiffre gravé pur* n'apporte aucun bénéfice en Jeu Édité (`-0,06 pt`, `p = 0,42`) et dégrade significativement le Tour 8 (**`-0,21 pt [-0,36; -0,07]`**, `p = 0,0036`), en particulier sur les **`37` tables sans Reptiles** (**`-0,22 pt [-0,36; -0,09]`** en Jeu Édité et **`-0,41 pt` à `-0,58 pt`** au Tour 8) ainsi que chez les joueurs débutants `B0` (`-0,79` à `-0,99 pt`).
>    - Surtout, ignorer les Bleus en Charge **ampute directement `G6 Le Toucan toco` (`-30,5 %` d'activations en Volet 1 : `1,77 → 1,23`) et `G9 Le Caïman noir` (`-16,2 % : 3,09 → 2,59`)**, et crée une **anti-synergie frontale sur la frontière `R ↔ E` entre `R8 La Boiúna` et sa jumelle `G10 Le Serpent Corail`** : quand `R8` convertit *Assaut* en *Charge* sur trois rangs, `PURE_ENGRAVED` annule les jetons Bleus posés par `G10` ! Garder les **Bleus actifs en tous modes** préserve une règle unique sans exception et valorise pleinement la conversion Rouge → Bleu.

### 1.4 Question 3 — Équilibre sur les `197` assises et zooms de vulnérabilité (`4J ± I`, `± Reptiles`, `{H, E, I}`)

| Indicateur (`B2`, `1 970` parties/variante) | `1-2-2-3-3 · Témoin v7.0` | `1-2-2-3-3 · Syst.+Bleus` | `1-2-2-3-3 · Syst.+Gravé` | `1-2-2-2-3 · Témoin v7.0` | `1-2-2-2-3 · Syst.+Bleus` | `1-2-2-2-3 · Syst.+Gravé` |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| Survie `3J` *(`CVaR_20%`)* | 78,36% *(64,4%)* | 77,79% *(63,5%)* | 77,97% *(63,6%)* | 79,30% *(67,8%)* | 78,58% *(65,9%)* | 78,67% *(65,8%)* |
| Survie `4J` *(`CVaR_20%`)* | **72,55%** *(60,5%)* | **72,89%** *(61,8%)* | **72,62%** *(61,3%)* | **73,13%** *(62,1%)* | **72,62%** *(62,0%)* | **72,41%** *(61,4%)* |
| Survie `5J` *(`CVaR_20%`)* | 75,61% *(66,5%)* | 75,94% *(66,8%)* | 75,87% *(67,0%)* | 75,71% *(67,1%)* | 75,74% *(67,2%)* | 75,58% *(67,2%)* |
| Survie `6J` *(`CVaR_20%`)* | 77,78% *(69,6%)* | 78,45% *(70,1%)* | 78,54% *(70,0%)* | 77,75% *(69,6%)* | 77,96% *(70,5%)* | 78,05% *(70,5%)* |
| **Zoom `4J` AVEC Insectes `I`** (`30` ass., `300` p.) *(Survie / `CVaR_20%`)* | **70,91%** *(**58,6%**)* | **71,59%** *(**60,3%**)* | **71,08%** *(**59,8%**)* | **71,61%** *(**60,7%**)* | **71,29%** *(**60,5%**)* | **70,73%** *(**59,9%**)* |
| Zoom `4J` SANS Insectes `I` (`15` ass., `150` p.) *(Survie / `CVaR_20%`)* | 75,82% *(65,7%)* | 75,48% *(66,2%)* | 75,70% *(65,3%)* | 76,18% *(67,0%)* | 75,28% *(65,6%)* | 75,75% *(65,9%)* |
| Écart `4J avec I - 4J sans I` | -4,91 pts | -3,89 pts | -4,62 pts | -4,57 pts | -3,99 pts | -5,02 pts |
| **Zoom AVEC Reptiles `R`** (`160` ass., `1 600` p.) *(Survie / `CVaR_20%`)* | **76,13%** *(65,8%)* | **76,48%** *(66,5%)* | **76,48%** *(66,2%)* | **76,30%** *(66,5%)* | **76,22%** *(66,8%)* | **76,17%** *(66,7%)* |
| **Zoom SANS Reptiles `R`** (`37` ass., `370` p.) *(Survie / `CVaR_20%`)* | **74,65%** *(63,6%)* | **74,99%** *(63,5%)* | **74,77%** *(63,3%)* | **75,27%** *(65,3%)* | **75,02%** *(64,2%)* | **74,83%** *(64,1%)* |
| **Écart `SANS Reptiles - AVEC Reptiles`** *(Édité / Tour 8)* | **-1,48** / -1,99 pts | **-1,49** / -1,64 pts | **-1,71** / -1,95 pts | **-1,03** / -1,75 pts | **-1,20** / -1,38 pts | **-1,34** / -1,76 pts |
| ↳ Rouges / Bleus fin Édité : `AVEC R` vs `SANS R` | 4,9R·3,5B vs 3,0R·2,2B | 7,1R·4,2B vs 4,2R·2,8B | 7,1R·4,1B vs 4,2R·2,8B | 4,8R·3,5B vs 3,0R·2,1B | 7,2R·4,2B vs 4,3R·2,7B | 7,1R·4,1B vs 4,2R·2,8B |
| ↳ Sabotages Dépôt activés (Volet 1) : `AVEC R` vs `SANS R` | 2,71 vs **2,32** *(max 2,73)* | 2,92 vs **2,62** *(max 2,73)* | 2,89 vs **2,65** *(max 2,73)* | 2,73 vs **2,30** *(max 2,73)* | 2,93 vs **2,59** *(max 2,73)* | 2,90 vs **2,59** *(max 2,73)* |
| 1re pire assise (sur 197) | `N4-MRIO` (62,50%) | `N4-MRIO` (64,09%) | `N4-HEIR` (64,32%) | `N4-MRIO` (63,25%) | `N4-HEIR` (65,00%) | `N4-HEIR` (64,75%) |
| 2re pire assise (sur 197) | `N4-HEIR` (65,00%) | `N4-HEIR` (64,32%) | `N4-MRIO` (64,54%) | `N4-HEIR` (65,00%) | `N4-MRIO` (66,00%) | `N4-MRIO` (65,50%) |
| 3re pire assise (sur 197) | `N4-HOEI` (65,68%) | `N4-ERIO` (65,68%) | `N4-ERIO` (65,68%) | `N4-HOEI` (65,50%) | `N4-HMOI` (66,50%) | `N4-HMOI` (66,00%) |
| Meilleure assise (sur 197) | `N5-HEMOR` (85,64%) | `N6-HMEROI` (85,00%) | `N6-HMEROI` (85,00%) | `N6-HEIORM` (85,17%) | `N3-HEO` (85,33%) | `N3-HER` (85,67%) |

> **Arbitrage des trois zooms de vulnérabilité (Question 3)** :
> 1. **Zoom `4J + I` (`1-2-2-3-3` vs `1-2-2-2-3`)** : sous *Charge témoin `v7.0`*, abaisser la 4e parcelle à `2` (`1-2-2-2-3`) aidait légèrement `4J + I` (`+0,70 pt`, `CVaR_20% : 58,6 % → 60,7 %`) grâce au Seuil gravé `2` plus facile à parer. Mais **sous *Charge systématique*, cette interaction s'inverse significativement (`-0,46 pt [-0,70; -0,22]`, `p = 0,0002` sur les 197 assises ; `-0,30 pt [-0,96; +0,36]` sur `4J + I`)** : chaque arbre perdu pèse `1/(10N)` au lieu de `1/(11N)` et une parcelle 4 à `2` arbres cède sa Route plus vite sous *Assaut* chargé en Rouges. **Les deux profils protègent toutefois très largement `4J + I` (`71,59 %` / `CVaR_20% = 60,27 %` sur `1-2-2-3-3 · Syst.+Bleus` vs `71,29 %` / `CVaR_20% = 60,50 %` sur `1-2-2-2-3 · Syst.+Bleus`, plus de `12 pts` au-dessus du plancher `48 %`)**, sans dégrader le Ratissage (`13,7 %` / `12,2 %` en Volet 1 ; `16,8 %` / `16,7 %` en Volet 2) ni l'écart `|6J - 3J|` (`0,66 pt` / `0,62 pt`). Le châssis canonique **`1-2-2-3-3` (`11` arbres/J) conserve ainsi un léger avantage global (`76,20 %` vs `75,99 %`, `+0,21 pt`, `p = 0,037`) sans nécessiter aucune retouche du plateau**.
> 2. **Zoom SANS Reptiles (`37` assises privées des 4 Gardiens refroidisseurs `G2, G6, G9, G10`) : aucun décrochage !** L'écart `SANS R − AVEC R` demeure strictement identique entre *Charge témoin* (`-1,48 pts`) et *Charge systématique + Bleus* (**`-1,49 pts`**, et seulement **`-1,06 pt` à `4J` / `-0,13 pt` à `5J` / `+0,79 pt` à `3J`** !). Sur ces `37` assises (principalement `3J` et `4J`, donc moins de machines en jeu : `5,01` Rouges fin Acte 1 contre `7,89` avec `R`), l'équipe vide **`96,0 %` du Dépôt dès le Jeu Édité (`2,62 / 2,73` Sabotages)**, révèle `9,1` Sabotages par partie (convertissant `2,77` Rouges en Bleus) et neutralise le reste par Étouffement (Rêves/Altérations, puisque `37/37` comptent au moins un Onirique et `32/37` comptent `H+E`).
> 3. **Dispersion inter-assises record et `{H, E, I}`** : sous *Charge systématique + Bleus*, la dispersion brute sur les `197` assises descend à **`20,91 pts`** sur `1-2-2-3-3` et **`20,33 pts`** sur `1-2-2-2-3` (`<= 28 pts` largement validé ; Empirical-Bayes **`15,85` et `15,65 pts`**, `τ ≈ 3,4 pts`), la pire assise remontant à **`64,09 %` (`N4-MRIO`)** contre `60,00 %` en `v7.1`. La table sans Animaux `N3-HEI` atterrit dans une zone idéale (**`79,1 %` à `81,7 %`**, `90 %` Tour 8 / `10 %` Sommeil).

---

## 2. Volet 2 — Lecture « Poursuite d'Observation jusqu'au soir du Tour 8 »

### 2.1 Bilan net d'arbres entre victoire anticipée et soir du Tour 8 (`B2`, `1 970` parties/variante)

| Indicateur (`B2`) | `1-2-2-3-3 · Témoin v7.0` | `1-2-2-3-3 · Syst.+Bleus` | `1-2-2-3-3 · Syst.+Gravé` | `1-2-2-2-3 · Témoin v7.0` | `1-2-2-2-3 · Syst.+Bleus` | `1-2-2-2-3 · Syst.+Gravé` |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| Survie en Jeu Édité *(rappel Volet 1)* | 75,85 % | 76,20 % | 76,15 % | 76,11 % | 75,99 % | 75,92 % |
| **Survie au Tour 8 complet (Volet 2)** | **82,28 %** | **82,83 %** | **82,67 %** | **82,56 %** | **83,02 %** | **82,75 %** |
| **Bilan net `Tour 8 - Jeu Édité`** *(IC95 CRN)* | **+6,43 pts** `[`+6,15`; `+6,71`]` | **+6,63 pts** `[`+6,28`; `+6,98`]` | **+6,52 pts** `[`+6,17`; `+6,87`]` | **+6,45 pts** `[`+6,15`; `+6,75`]` | **+7,03 pts** `[`+6,69`; `+7,37`]` | **+6,83 pts** `[`+6,49`; `+7,17`]` |
| **Gain / perte net d'arbres / partie (toutes parties)** | **+3,46 arb.** | **+3,56 arb.** | **+3,50 arb.** | **+3,17 arb.** | **+3,44 arb.** | **+3,35 arb.** |
| Parties à victoire anticipée poursuivie (`%`) | `1814` (92,1%) | `1801` (91,4%) | `1794` (91,1%) | `1813` (92,0%) | `1826` (92,7%) | `1802` (91,5%) |
| ↳ Bilan net sur les **seules parties poursuivies** | **+6,98 pts** (+3,76 arb.) | **+7,25 pts** (+3,89 arb.) | **+7,16 pts** (+3,85 arb.) | **+7,01 pts** (+3,44 arb.) | **+7,59 pts** (+3,71 arb.) | **+7,47 pts** (+3,67 arb.) |
| Issues trajectoires (toutes parties) : **Gain / Stable / Perte** | **86,6%** / 11,7% / **1,7%** | **86,3%** / 12,5% / **1,2%** | **85,5%** / 13,1% / **1,4%** | **85,2%** / 12,4% / **2,3%** | **86,8%** / 11,8% / **1,4%** | **85,3%** / 13,3% / **1,3%** |
| ↳ Issues sur **parties poursuivies** : **Gain / Stable / Perte** | **94,0%** / 4,1% / **1,8%** | **94,5%** / 4,3% / **1,3%** | **93,9%** / 4,6% / **1,6%** | **92,6%** / 4,8% / **2,5%** | **93,6%** / 4,9% / **1,5%** | **93,3%** / 5,3% / **1,4%** |
| **`CVaR_20%` au Tour 8** | **70,96 %** | **71,87 %** | **71,46 %** | **71,89 %** | **72,86 %** | **72,40 %** |
| Dispersion 197 assises au Tour 8 *(brute / EB)* | 24,9 / 20,1 pts | 24,2 / 20,1 pts | 23,6 / 19,9 pts | 23,5 / 19,1 pts | 22,2 / 18,4 pts | 22,9 / 19,4 pts |
| Survie Tour 8 par table `3J / 4J / 5J / 6J` | 84,8 / 78,7 / 82,0 / 84,5 % | 84,6 / 79,3 / 82,6 / 85,2 % | 84,4 / 78,9 / 82,5 / 85,1 % | 85,5 / 79,1 / 82,2 / 84,6 % | 85,1 / 79,6 / 82,9 / 85,1 % | 84,7 / 79,0 / 82,7 / 85,0 % |
| Écart `|6J - 3J|` au Tour 8 | 0,24 pts | 0,62 pts | 0,68 pts | 0,98 pts | 0,02 pts | 0,28 pts |

- **Comparaison `v7.2` vs `v7.1` sur la bascule `Tour 8 − Jeu Édité`** : rendre la Repousse payante réduit le gain post-clôture d'environ **`-36 %`** (`+6,43` à `+7,03 pts` soit **`+3,17` à `+3,56` arbres nets/partie** en `v7.2`, contre `+10,36 pts` et `+5,59` arbres sur `5P + max(2d6)` en `v7.1`), et double la part de parties perdant réellement des arbres en poursuivant (`0,61 %` en `v7.1` → **`1,17 %` à `2,34 %`** en `v7.2`). Néanmoins, dans **`85,2 %` à `86,8 %`** de toutes les parties (`92,6 %` à `94,5 %` des parties poursuivies), une équipe `B2` qui continue après sa victoire anticipée finit toujours avec davantage d'arbres au soir du Tour 8, car ses `6` à `12` Défenseurs par tour suffisent à la fois à contenir des machines déjà refroidies/étouffées (`~0,55` arbre coupé après clôture) et à rappeler `~2,7` tuiles supplémentaires (`~4,1` arbres replantés).

### 2.2 Anatomie fine de la Repousse payante (`T1..T8`, familles rappelées & pions orphelins `1/2`)

| Indicateur (`B2`, par partie) | `1-2-2-3-3 · Témoin v7.0` | `1-2-2-3-3 · Syst.+Bleus` | `1-2-2-3-3 · Syst.+Gravé` | `1-2-2-2-3 · Témoin v7.0` | `1-2-2-2-3 · Syst.+Bleus` | `1-2-2-2-3 · Syst.+Gravé` |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **Tuiles rappelées (`2/2`) — Jeu Édité** | **0,810** | **1,041** | **1,062** | **0,801** | **0,964** | **1,008** |
| ↳ dont **Gardiens / Rêves / Nids** (Jeu Édité) | 0,49 / 0,11 / 0,21 | 0,63 / 0,13 / 0,28 | 0,65 / 0,13 / 0,28 | 0,48 / 0,12 / 0,20 | 0,59 / 0,12 / 0,26 | 0,60 / 0,13 / 0,28 |
| ↳ Collisions de pose simultanée sur Rêve rappelé | 0,060 | 0,063 | 0,066 | 0,065 | 0,056 | 0,070 |
| ↳ Calendrier rappels Édité `T1–T4 | T5 · T6 · T7 · T8` | 0,00 | 0,43 · 0,18 · 0,06 · 0,14 | 0,00 | 0,67 · 0,17 · 0,03 · 0,17 | 0,00 | 0,68 · 0,17 · 0,04 · 0,17 | 0,00 | 0,40 · 0,20 · 0,06 · 0,14 | 0,00 | 0,62 · 0,17 · 0,03 · 0,13 | 0,00 | 0,64 · 0,18 · 0,04 · 0,15 |
| **Tuiles rappelées (`2/2`) — Tour 8 complet** | **3,490** | **3,803** | **3,817** | **3,285** | **3,645** | **3,656** |
| ↳ **Rappels ajoutés après clôture anticipée** | **+2,680** | **+2,762** | **+2,755** | **+2,484** | **+2,681** | **+2,648** |
| ↳ Calendrier rappels Tour 8 `T1–T4 | T5 · T6 · T7 · T8` | 0,00 | 0,43 · 0,50 · 0,92 · 1,64 | 0,00 | 0,67 · 0,63 · 0,89 · 1,62 | 0,00 | 0,68 · 0,64 · 0,88 · 1,62 | 0,00 | 0,40 · 0,48 · 0,87 · 1,54 | 0,00 | 0,62 · 0,62 · 0,88 · 1,52 | 0,00 | 0,64 · 0,62 · 0,86 · 1,53 |
| **Arbres replantés — Jeu Édité → Tour 8** *(gain post-clôture)* | **1,43 → 5,53** *(+4,10)* | **1,80 → 5,91** *(+4,11)* | **1,83 → 5,93** *(+4,10)* | **1,41 → 5,19** *(+3,78)* | **1,67 → 5,62** *(+3,95)* | **1,74 → 5,64** *(+3,90)* |
| **Pions isolés `1/2` laissés en frontière vide — Jeu Édité** | **0,105** | **0,125** | **0,132** | **0,106** | **0,135** | **0,151** |
| Pions isolés `1/2` laissés en frontière vide — Tour 8 complet | 0,481 | 0,457 | 0,453 | 0,457 | 0,443 | 0,449 |

- **Zéro rappel prématuré en Acte 1 (`0,000` aux Tours 1–4)** : aucun bot compétent ne sacrifie de tuile active pendant la montée en puissance de l'Acte 1. En Jeu Édité, `~64 %` des rappels (`0,63–0,68` tuile/partie sous *Charge systématique*) ont lieu **au Tour 5 même**, majoritairement sur des **Gardiens surnuméraires (`~60 %`)** et des **Nids (`~27 %`)** une fois les conditions de Sommeil ou d'Éveil assurées.
- **Rareté des pions orphelins `1/2` (`0,10` à `0,15` par partie éditée)** : grâce aux passes de révision muettes `2.2` (repli automatique des pions isolés non rejoints), un pion `1/2` perdu en frontière vide ne survient qu'environ **une fois toutes les `7` à `9` parties** en Jeu Édité (`0,45` sur 8 tours complets).

### 2.3 Effets principaux, simples et d'interaction du plan factoriel `2 × 3` (`CRN`, `1 970` paires/contraste)

| Contraste factoriel apparié `CRN` (`B2`) | Horizon Jeu Édité *(IC95, p)* | Horizon Tour 8 complet *(IC95, p)* | Lecture mécanique |
| :--- | :---: | :---: | :--- |
| Effet principal moyen `1-2-2-2-3 − 1-2-2-3-3` | **-0,06 pts** `[`-0,21`; `+0,09`]` *(p=0.4430)* | **+0,18 pts** `[`+0,04`; `+0,33`]` *(p=0.0126)* | Quasi-neutralité moyenne en Édité ; léger gain de ratio au T8 (`10` vs `11` arb./J) |
| Effet `1-2-2-2-3 − 1-2-2-3-3` *(sous Charge témoin v7.0)* | **+0,26 pts** `[`+0,05`; `+0,47`]` *(p=0.0179)* | **+0,28 pts** `[`+0,07`; `+0,49`]` *(p=0.0095)* | Seuil gravé `2` en parcelle 4 facilite les parades sous faible pression Rouge |
| Effet `1-2-2-2-3 − 1-2-2-3-3` *(sous Charge syst.+Bleus)* | **-0,21 pts** `[`-0,40`; `-0,01`]` *(p=0.0368)* | **+0,20 pts** `[`+0,02`; `+0,38`]` *(p=0.0328)* | **Inversion en Jeu Édité (`-0,21 pt`)** : dénominateur `10N` + Route plus rapide en `p=4` |
| Effet `1-2-2-2-3 − 1-2-2-3-3` *(sous Syst.+Gravé pur)* | **-0,23 pts** `[`-0,42`; `-0,05`]` *(p=0.0128)* | **+0,08 pts** `[`-0,10`; `+0,26`]` *(p=0.4019)* | Même recul significatif en Jeu Édité (`-0,23 pt`) |
| Effet principal `Charge syst.+Bleus − Témoin v7.0` | **+0,12 pts** `[`-0,13`; `+0,36`]` *(p=0.3470)* | **+0,51 pts** `[`+0,26`; `+0,75`]` *(p=0.0001)* | Bascule `B2` vers Étouffements/Rêves + conversion Rouge→Bleu compensant les `+2,1` Rouges |
| Effet `Charge syst.+Bleus − Témoin v7.0` *(sur 1-2-2-3-3)* | **+0,35 pts** `[`+0,08`; `+0,62`]` *(p=0.0122)* | **+0,55 pts** `[`+0,28`; `+0,82`]` *(p=0.0001)* | Hausse légère sur `1-2-2-3-3` via Sommeil accru et refroidissement en Bleus |
| Effet `Charge syst.+Bleus − Témoin v7.0` *(sur 1-2-2-2-3)* | **-0,11 pts** `[`-0,39`; `+0,16`]` *(p=0.4081)* | **+0,46 pts** `[`+0,19`; `+0,74`]` *(p=0.0011)* | Effet nul en Jeu Édité sur `1-2-2-2-3` (`-0,11 pt`) |
| **Arbitrage `Chiffre gravé pur − Bleus actifs` (moyen)** | **-0,06 pts** `[`-0,20`; `+0,08`]` *(p=0.4215)* | **-0,21 pts** `[`-0,36`; `-0,07`]` *(p=0.0036)* | **Aucun gain Édité (`-0,06 pt`) et perte significative au T8 (`-0,21 pt`)** |
| Arbitrage `Gravé pur − Bleus actifs` *(sur 1-2-2-3-3)* | **-0,04 pts** `[`-0,20`; `+0,11`]` *(p=0.5942)* | **-0,15 pts** `[`-0,31`; `+0,00`]` *(p=0.0559)* | Neutre en Édité (`-0,04 pt`), négatif en tendance au T8 (`-0,15 pt`) |
| Arbitrage `Gravé pur − Bleus actifs` *(sur 1-2-2-2-3)* | **-0,07 pts** `[`-0,23`; `+0,08`]` *(p=0.3679)* | **-0,27 pts** `[`-0,44`; `-0,11`]` *(p=0.0013)* | Perte significative au T8 (`-0,27 pt`, `p = 0,0013`) |
| **Interaction `(1-2-2-2-3 vs 1-2-2-3-3) × (Syst. vs v7.0)`** | **-0,46 pts** `[`-0,70`; `-0,22`]` *(p=0.0002)* | **-0,08 pts** `[`-0,33`; `+0,17`]` *(p=0.5180)* | **Interaction négative hautement significative en Édité (`-0,46 pt`, `p = 0,0002`)** |
| Interaction `(1-2-2-2-3 vs 1-2-2-3-3) × (Gravé pur vs v7.0)` | **-0,49 pts** `[`-0,73`; `-0,26`]` *(p=0.0001)* | **-0,20 pts** `[`-0,44`; `+0,03`]` *(p=0.0931)* | Même interaction négative en Édité (`-0,49 pt`, `p = 0,00005`) |
| Interaction `(1-2-2-2-3 vs 1-2-2-3-3) × (Gravé pur vs Syst.)` | **-0,03 pts** `[`-0,17`; `+0,11`]` *(p=0.6866)* | **-0,12 pts** `[`-0,27`; `+0,03`]` *(p=0.1162)* | Interaction nulle (`-0,03 pt`) |

**Zooms `CRN` ciblés sur sous-populations critiques (`B2`)** :
- `Gravé pur − Bleus actifs` sur les **`37` assises SANS Reptiles** : **`-0,22 pt [-0,36; -0,09]`** (Édité) / **`-0,41 pt [-0,69; -0,12]`** (T8) sur `1-2-2-3-3`, et **`-0,19 pt [-0,38; -0,01]`** (Édité) / **`-0,58 pt [-0,86; -0,31]`** (T8) sur `1-2-2-2-3` *(contre `0,00 pt` / `-0,04 pt` Édité sur les `160` assises AVEC Reptiles)*.
- `Charge syst.+Bleus − Témoin v7.0` sur les **`37` assises SANS Reptiles** : **`+0,33 pt [-0,42; +1,09]`** (Édité) / **`+0,83 pt [+0,14; +1,52]`** (T8) sur `1-2-2-3-3` *(aucune pénalité spécifique aux tables sans Reptiles)*.
- `1-2-2-2-3 − 1-2-2-3-3` sur les **`30` assises `4J + I`** : **`-0,30 pt [-0,96; +0,36]`** sous `Syst.+Bleus` et **`-0,34 pt [-1,01; +0,33]`** sous `Syst.+Gravé` *(contre `+0,70 pt [0,00; +1,40]` sous `Témoin v7.0`)*.

### 2.4 Dynamique du plateau en Volet 1 (Jeu Édité) et Volet 2 (8 tours complets)

| Indicateur (`B2`) | `1-2-2-3-3 · Témoin v7.0` | `1-2-2-3-3 · Syst.+Bleus` | `1-2-2-3-3 · Syst.+Gravé` | `1-2-2-2-3 · Témoin v7.0` | `1-2-2-2-3 · Syst.+Bleus` | `1-2-2-2-3 · Syst.+Gravé` |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **Parties avec `>= 1` Ratissage — Volet 1 / Volet 2** | **14,7%** / **20,3%** | **13,7%** / **16,8%** | **13,7%** / **17,0%** | **18,3%** / **20,1%** | **12,2%** / **16,7%** | **11,7%** / **16,6%** |
| Tour moyen du 1er Ratissage (sur 8t) | T3,27 | T3,14 | T3,20 | T3,17 | T3,06 | T3,12 |
| Entrées / Activations en Ratissage par partie (8t) | 0,24 / 1,02 | 0,20 / 0,87 | 0,19 / 0,86 | 0,24 / 1,06 | 0,19 / 0,86 | 0,19 / 0,84 |
| **Routes percées par partie — Volet 1 / Volet 2** | **1,91** / **1,96** | **2,05** / **2,22** | **2,06** / **2,24** | **1,88** / **1,95** | **1,99** / **2,17** | **2,03** / **2,19** |
| Parties avec `>= 1` Route (8t) / Sauts de pont routier | 85,3% / 1,10 | 88,5% / 1,07 | 89,3% / 1,05 | 84,0% / 1,09 | 88,3% / 1,03 | 88,3% / 1,03 |
| Activations totales de machines / partie (8t) | 20,64 | 18,80 | 18,61 | 20,95 | 18,75 | 18,54 |
| Frappes dans le vide / partie (8t) *(% tentatives)* | 2,38 *(13,0%)* | 2,30 *(14,0%)* | 2,25 *(13,8%)* | 2,34 *(12,6%)* | 2,26 *(13,7%)* | 2,19 *(13,5%)* |
| Coupes d'Abatteuse sur `0` arbre / Total frappes à blanc | 1,47 / 21,1% | 1,34 / 22,1% | 1,37 / 22,2% | 1,49 / 20,6% | 1,31 / 21,7% | 1,35 / 21,7% |
| Pièges d'accalmie posés / Sabotages révélés (8t) | 2,48 / 11,80 | 2,76 / 12,47 | 2,78 / 12,44 | 2,50 / 11,68 | 2,79 / 12,45 | 2,83 / 12,42 |
| Gestes physiques / Décisions sur 8 tours complets | 688,9 / 264,5 | 692,7 / 260,9 | 693,2 / 261,8 | 686,3 / 263,6 | 691,0 / 260,8 | 691,5 / 261,8 |

---

## 3. Question 4 — Santé du catalogue des `30` tuiles, du Dépôt de Sabotage et des recycleurs *en attente*

### 3.1 Dépôt de Sabotage et option Dépôt de `G13 Le Singe-Capucin`

| Indicateur (`B2`) | `1-2-2-3-3 · Témoin v7.0` | `1-2-2-3-3 · Syst.+Bleus` | `1-2-2-3-3 · Syst.+Gravé` | `1-2-2-2-3 · Témoin v7.0` | `1-2-2-2-3 · Syst.+Bleus` | `1-2-2-2-3 · Syst.+Gravé` |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **Activations du Dépôt — Volet 1 (Édité)** *(max `2,90`)* | **2,63** *(90,8%)* | **2,87** *(99,0%)* | **2,84** *(98,0%)* | **2,65** *(91,4%)* | **2,87** *(99,0%)* | **2,84** *(98,0%)* |
| **Activations du Dépôt — Volet 2 (Tour 8)** *(max `2,90`)* | **2,78** *(95,8%)* | **2,88** *(99,5%)* | **2,88** *(99,5%)* | **2,73** *(94,3%)* | **2,88** *(99,4%)* | **2,88** *(99,4%)* |
| ↳ Volet 1 par taille `3J (max 2) / 4J / 5J / 6J (max 3)` | 1,95 / 2,60 / 2,68 / 2,83 | 2,00 / 2,96 / 2,94 / 3,00 | 2,00 / 2,96 / 2,92 / 2,95 | 1,95 / 2,60 / 2,69 / 2,87 | 2,00 / 2,93 / 2,96 / 3,00 | 2,00 / 2,91 / 2,93 / 2,97 |
| `G13 Le Singe-Capucin` — Activations Volet 1 / Volet 2 | 3,45 / **5,60** | 3,88 / **5,85** | 3,84 / **5,83** | 3,66 / **5,58** | 3,77 / **5,90** | 3,73 / **5,88** |
| `G13` choix `PARCEL` vs `DEPOT` *(quand Dépôt non vide)* | `PARCEL` **99,9%** *(n=1336)* | `PARCEL` **99,8%** *(n=1043)* | `PARCEL` **99,8%** *(n=1043)* | `PARCEL` **99,9%** *(n=1418)* | `PARCEL` **99,9%** *(n=1042)* | `PARCEL` **99,9%** *(n=1053)* |

- **Diagnostic du Dépôt et de `G13`** : sous *Charge systématique*, le Dépôt de Sabotage tourne à **saturation quasi totale dès le Jeu Édité (`2,87 / 2,90 = 99,0 %`, soit `2,00/2` à `3J`, `2,96/3` à `4J` et `3,00/3` à `6J`)** ! C'est précisément pour cette double raison que l'option `DEPOT` de `G13 Le Singe-Capucin` reste inutilisée (`0,1–0,2 %`) : d'une part, dans `~72 %` des déclenchements de `G13`, le Dépôt est **déjà intégralement vidé par les Défenseurs** ; d'autre part, lorsqu'il reste un Sabotage au Dépôt (Tours 1–2), `G13` s'active en Étape `4.2` (`Insecte`) ou `5` (`Piégeage`) une fois les attaques du tour connues, où poser immédiatement `+1` Insecte de parade sur `M/I` surclasse un dépôt partiel `1/2` différé au tour suivant.

### 3.2 Comportement de `R8 La Boiúna` sous *Charge systématique*
- **Fréquence d'activation au sommet du catalogue** : `R8 La Boiúna` demeure la tuile la plus sollicitée du jeu avec **`6,59` à `6,92` activations par partie présente en Volet 1 (`7,78` à `8,16` sur 8 tours)**.
- **Rôle de sa Loi passive (`Assaut → Charge` sur `rang ±1`)** : sous *Charge systématique + Bleus*, `R8` **conserve 100 % de son pouvoir de bouclier anti-Rouges** (les `7,9` Rouges accumulés sur les tables avec Reptiles restent ignorés au Seuil sur `3` rangs adjacents !), mais gagne une contrepartie saine : une machine qui frappe sur ses rangs sans être Étouffée s'échauffe désormais d'`+1` Rouge même si elle est parée. Lorsqu'elle est défendue, sa branche `ALTERER` est choisie à `100 %` (`n ≈ 1 980`/variante) dès qu'une mobile non altérée existe (l'option `SEMER_ECAILLE` ne servant que de repli automatique lorsque toutes les mobiles actives sont déjà altérées).

### 3.3 Les 4 tuiles recyclant les Défenseurs couchés *en attente* (`G4, G7, G11, M4`)

Avec le passage de la Repousse en pose payante de `2` Défenseurs couchés *en attente* (`WAITING`) en plus des constructions et du Dépôt, les 4 recycleurs du panel tournent à plein régime :

| Tuile | Nom | Rappel `v7.0` arrêté | Volet 1 `12233·v7.0` *(dont `WAITING`)* | Volet 1 `12233·Syst.+Bleus` *(dont `WAITING`)* | Volet 2 T8 `12233·Syst.+Bleus` *(dont `WAITING`)* | Part `WAITING` parmi les relèves |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: |
| `G4` | L’Ara rouge | 2,02 | **2,28** *(0,48 w)* | **2,34** *(0,42 w)* | **2,86** *(0,55 w)* | **54,0 %** |
| `G7` | Le Tapir | 1,80 | **2,69** *(1,22 w)* | **2,84** *(1,41 w)* | **3,47** *(1,72 w)* | **49,5 %** |
| `G11` | Le Martin-pêcheur | 2,04 | **2,09** *(1,44 w)* | **2,27** *(1,55 w)* | **3,40** *(2,28 w)* | **73,9 %** |
| `M4` | Le Rucher des Mélipones | 2,78 | **2,89** *(0,83 w)* | **3,08** *(0,98 w)* | **4,67** *(1,77 w)* | **42,9 %** |

- **`G7 Le Tapir`** bondit de `1,80` (`v7.0`) à **`2,84` activations en Volet 1 (`+58 %`) et `3,47` sur 8 tours**, puisant **`49,5 %` de ses gardes-Routes directement dans la zone *en attente*** (`1,41` pion `WAITING` remis debout sur Route par partie présente dès le Jeu Édité !).
- **`G11 Le Martin-pêcheur`** (`2,27` Édité / `3,40` T8) puise **`73,9 %`** de ses projections dans la zone *en attente* (`1,55` Oiseau/Chamane `WAITING` relancé debout par partie présente).
- **`M4 Le Rucher des Mélipones`** (`3,08` Édité / `4,67` T8) partage harmonieusement ses relèves entre *en attente* (**`42,9 %`**) et rêveurs couchés sur Rêve (**`57,1 %`**, dont le glissement bonus du Chant).
- **`G4 L'Ara rouge`** (`2,34` Édité / `2,86` T8) choisit `REDRESSER` un autre Gardien plus souvent sous *Charge systématique* (`72,2 %` vs `64,2 %` sous témoin `v7.0`), et lorsqu'il relève un Défenseur, **`54,0 %`** proviennent de la zone *en attente*.

### 3.4 Nids `M1..M5`, Gardiens `G2, G3, G12, G14` & Annexe complète des `30` tuiles (Volet 1 / Volet 2)

Activations moyennes par partie où la frontière est présente (`64` assises sur `197` par tuile, bot `B2`), exprimées sous la forme **`Volet 1 (Édité) / Volet 2 (8 tours)`** :

| Slot | Tuile | Rappel `v7.0` arrêté | `1-2-2-3-3 · Témoin v7.0` | `1-2-2-3-3 · Syst.+Bleus` | `1-2-2-3-3 · Syst.+Gravé` | `1-2-2-2-3 · Témoin v7.0` | `1-2-2-2-3 · Syst.+Bleus` | `1-2-2-2-3 · Syst.+Gravé` |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `G1` | Le Jaguar | 1,69 | 1,67 / **2,15** | 0,98 / **1,46** | 0,95 / **1,41** | 2,06 / **2,44** | 1,03 / **1,57** | 0,97 / **1,47** |
| `G2` | L’Anaconda vert | 0,52 | 0,67 / **0,97** | 0,72 / **0,96** | 0,61 / **0,89** | 0,62 / **0,95** | 0,64 / **0,91** | 0,55 / **0,84** |
| `G3` | L’Atèle | 0,42 | 0,67 / **0,85** | 0,58 / **0,84** | 0,62 / **0,87** | 0,88 / **0,82** | 0,64 / **0,76** | 0,66 / **0,74** |
| `G4` | L’Ara rouge | 2,02 | 2,28 / **3,00** | 2,34 / **2,86** | 2,67 / **2,89** | 2,52 / **2,98** | 2,50 / **2,85** | 2,66 / **2,94** |
| `G5` | L’Iguane vert | 4,19 | 4,09 / **5,41** | 3,97 / **5,22** | 3,91 / **5,20** | 4,12 / **5,38** | 3,86 / **5,17** | 3,86 / **5,13** |
| `G6` | Le Toucan toco | 1,70 | 1,83 / **2,39** | 1,77 / **2,00** | 1,23 / **1,65** | 1,97 / **2,46** | 1,67 / **1,99** | 1,23 / **1,69** |
| `G7` | Le Tapir | 1,80 | 2,69 / **3,42** | 2,84 / **3,47** | 2,84 / **3,58** | 2,77 / **3,34** | 2,73 / **3,38** | 2,83 / **3,52** |
| `G8` | Le Boto | 2,80 | 2,86 / **4,69** | 2,64 / **4,30** | 3,23 / **4,77** | 2,84 / **4,73** | 2,70 / **4,35** | 3,22 / **4,86** |
| `G9` | Le Caïman noir | 2,95 | 2,84 / **4,42** | 3,09 / **4,36** | 2,59 / **3,96** | 2,78 / **4,45** | 3,06 / **4,37** | 2,59 / **3,98** |
| `G10` | Le Serpent Corail | 3,30 | 3,80 / **5,50** | 3,83 / **5,59** | 3,89 / **5,65** | 3,91 / **5,50** | 3,67 / **5,62** | 3,77 / **5,67** |
| `G11` | Le Martin-pêcheur | 2,04 | 2,09 / **3,31** | 2,27 / **3,40** | 2,33 / **3,37** | 2,23 / **3,31** | 2,28 / **3,46** | 2,28 / **3,46** |
| `G12` | L’Ibijau | 1,31 | 1,27 / **2,08** | 1,36 / **2,16** | 1,38 / **2,18** | 1,36 / **2,11** | 1,30 / **2,16** | 1,30 / **2,20** |
| `G13` | Le Singe-Capucin | 3,13 | 3,45 / **5,60** | 3,88 / **5,85** | 3,84 / **5,83** | 3,66 / **5,58** | 3,77 / **5,90** | 3,73 / **5,88** |
| `G14` | Le Téju | 3,01 | 2,88 / **3,85** | 2,91 / **4,05** | 3,00 / **4,02** | 2,83 / **3,85** | 3,03 / **4,07** | 3,03 / **4,08** |
| `G15` | Le Colibri | 1,32 | 1,56 / **2,55** | 1,53 / **2,60** | 1,52 / **2,57** | 1,66 / **2,49** | 1,66 / **2,71** | 1,59 / **2,63** |
| `R1` | La Liane des Esprits | 1,80 | 1,83 / **3,00** | 2,25 / **3,38** | 2,23 / **3,39** | 1,81 / **3,10** | 2,34 / **3,43** | 2,33 / **3,47** |
| `R2` | Les Contreforts de la Samaúma | 2,45 | 2,67 / **4,84** | 2,95 / **5,38** | 3,02 / **5,47** | 2,72 / **4,78** | 2,92 / **5,44** | 2,98 / **5,55** |
| `R3` | La Vision du Chamane-Jaguar | 1,95 | 2,08 / **3,03** | 2,38 / **3,07** | 2,41 / **3,10** | 2,16 / **3,00** | 2,34 / **3,10** | 2,42 / **3,12** |
| `R4` | La Pirogue-Anaconda des ancêtres | 1,97 | 2,34 / **4,13** | 2,58 / **4,59** | 2,47 / **4,53** | 2,36 / **4,20** | 2,58 / **4,62** | 2,50 / **4,54** |
| `R5` | Le Ciel à deux eaux | 2,16 | 2,42 / **4,19** | 2,84 / **4,63** | 2,98 / **4,67** | 2,56 / **4,13** | 2,67 / **4,61** | 2,77 / **4,63** |
| `R6` | Le Rite de la Tucandeira | 1,65 | 1,83 / **3,03** | 2,38 / **3,32** | 2,55 / **3,33** | 1,84 / **2,97** | 2,30 / **3,34** | 2,33 / **3,32** |
| `R7` | Le Curupira | 4,12 | 4,94 / **6,27** | 5,61 / **6,35** | 5,52 / **6,29** | 5,05 / **6,25** | 5,48 / **6,37** | 5,47 / **6,31** |
| `R8` | La Boiúna | 4,72 | 6,84 / **8,10** | 6,81 / **7,98** | 6,77 / **7,88** | 6,92 / **8,16** | 6,59 / **7,88** | 6,69 / **7,78** |
| `R9` | La Matinta Pereira | 3,21 | 3,38 / **4,67** | 3,58 / **4,73** | 3,70 / **4,77** | 3,38 / **4,75** | 3,59 / **4,80** | 3,64 / **4,82** |
| `R10` | La Rivière des lucioles | 2,81 | 3,00 / **4,87** | 3,30 / **5,23** | 3,47 / **5,29** | 2,97 / **4,79** | 3,17 / **5,22** | 3,19 / **5,29** |
| `M1` | La Castanheira | 2,22 | 2,39 / **4,22** | 2,64 / **4,19** | 2,56 / **4,13** | 2,48 / **4,16** | 2,52 / **4,21** | 2,45 / **4,13** |
| `M2` | L’Entonnoir des Fourmis-lions | 3,91 | 4,20 / **6,45** | 4,52 / **6,72** | 4,64 / **6,73** | 4,20 / **6,37** | 4,50 / **6,72** | 4,50 / **6,72** |
| `M3` | Le Bivouac des Légionnaires | 2,30 | 2,56 / **5,18** | 2,98 / **5,46** | 2,97 / **5,44** | 2,73 / **5,19** | 2,95 / **5,45** | 2,97 / **5,44** |
| `M4` | Le Rucher des Mélipones | 2,78 | 2,89 / **4,65** | 3,08 / **4,67** | 3,08 / **4,67** | 2,83 / **4,70** | 2,94 / **4,75** | 2,89 / **4,74** |
| `M5` | La Souche-lanterne | 2,27 | 2,55 / **4,37** | 2,80 / **4,42** | 2,78 / **4,43** | 2,48 / **4,31** | 2,70 / **4,50** | 2,61 / **4,43** |

- **Les 5 Nids `M1..M5` progressent déjà en Volet 1 (`+10 %` à `+30 %` vs `v7.0` arrêté : `M1 2,64`, `M2 4,52`, `M3 2,98`, `M4 3,08`, `M5 2,80` sur `1-2-2-3-3 · Syst.+Bleus`) et atteignent `4,19` à `6,72` activations sur 8 tours**.
- **`G2 L'Anaconda vert` (`0,52 → 0,72` Édité / `0,96` T8)** et **`G3 L'Atèle` (`0,42 → 0,58–0,67` Édité / `0,84` T8)** progressent de `+40 %` à `+95 %` par rapport à la `v7.0` grâce à l'attaque bonus `max(2d6)`, tout en restant les deux Gardiens les plus spécialisés (liés à l'icône `Piégeage`), tandis que **`G12 L'Ibijau` (`1,36` Édité / `2,16` T8)** et **`G14 Le Téju` (`2,91` Édité / `4,05` T8)** sont pleinement actifs.

---

## 4. Question 5 — Ergonomie physique, dette mémoire (`0`) et Rasoir d'Ockham (`> 90 %`)

1. **Volume de manipulations physiques maîtrisé (`479,4` à `484,4` gestes/partie en Jeu Édité, cible `< 537` VALIDÉE)** : sur les 6 variantes, une partie éditée requiert **`479` à `484` manipulations physiques** pour `181` à `186` décisions (`~2,61` à `2,66` gestes/décision, `686` à `693` gestes sur 8 tours complets). Malgré les `+2,5` jetons Rouges générés et leur conversion en Bleus sous *Charge systématique*, l'allègement du nombre d'activations machines (`20,6 → 18,8`) maintient le volume total de manipulations quasi identique au témoin (`483,2` vs `481,2`).
2. **Zéro dette mémoire absolue (`mem_debt == 0`)** : confirmée sur **`49 644 / 49 644` parties en Volet 1** et **`49 644 / 49 644` parties en Volet 2** (`99 288` lectures d'horizon, y compris sur les pions orphelins `1/2`, les collisions de pose simultanée sur Rêve rappelé et l'injection du `+1` Rouge avant icône d'horloge).
3. **Audit du Rasoir d'Ockham (`11` dilemmes `> 90 %` tous bots / `13` sous `B2`, cible `< 19` VALIDÉE)** :
   - **Rééquilibrage remarquable des vrais choix du Cœur et des Gardiens** : `sabotage_cible_3_2` atteint un équilibre `50/50` idéal (`55,0 % REFROIDIR_ROUGE` / `45,0 % RECULER_MOBILE` sous *Charge systématique*), `oiseau_de_min_vs_max` est à `55,8 % / 44,2 %`, `mammifere_duel_2` à `62,4 % / 37,6 %`, `oiseau_vigie_2` à `56,7 %`, `chaman_2_1` à `69,7 % Tambour / 30,3 % Chant`, `G4_CHOOSE_MODE` à `72,2 %`, `G6_COOL_OR_BACK` à `86,0 % Refroidir / 14,0 % Reculer`, `G15_PICK_SRC` à `66,7 %` et `G12_MOVE_TO_DISCARDED` à `63,7 %` d'utilisation.
   - **Décomposition des `13` items `> 90 %` sous `B2`** :
     * **`9` ne sont pas de faux embranchements mais de simples permissions `« vous pouvez »` (`PASSER` vs appliquer le bonus)** où appliquer l'effet bénéfique l'emporte naturellement (`G1_CROC_RAY`, `G3_MOVE_DEF`, `G7_GUARD_ROUTE`, `G7_DUEL_MOVE`, `G11_PICK_DEF` `96 %`, `M1_FLIP_DUEL`, `M3_MOVE_NID`, `M4_RELEVER_DEF`, `R6_DISCARD_ETOUFFE`).
     * **`1` choix évident du Cœur** : `oiseau_choix_jeton_1_1` (`100 %` garder Sabotage/Écaille face à une Machine — intentionnel, donne tout le sel de la pioche de l'Oiseau).
     * **`3` vraies asymétries de branches sur tuiles** à connaître éditorialement : **`G13_DEPOT_OR_PARCEL`** (`99,8 % PARCEL`, le Dépôt étant déjà vidé à `99 %` par les Défenseurs), **`R8_ECAILLE_OR_ALTER`** (`100 % ALTERER` dès qu'une mobile non altérée existe, `SEMER_ECAILLE` n'agissant qu'en repli), et **`R4_POUSSEE_OR_REMONTEE`** (`100 % POUSSEE` sur les rares cas `n ≈ 68` où les deux branches coexistent).

---

## 5. Sélection de `15` traces remarquables validées (`human_trace_1.0`)

Fichier validé aller-retour : `docs/traces/traces_campagne_v7_2_double_horizon.jsonl` (**`15` trajectoires complètes 8 tours, `1086` décisions exportées**, directement ouvrables hors-ligne via *Importer JSONL* dans `docs/human_logger.html`).

| # | Catégorie éditoriale | Bot | Variante | Assise (`rep_id`) | Clôture Volet 1 (Édité) | Issue Volet 2 (Tour 8) | Bascule `T8 - Éd.` | Rappels `Éd.→T8` *(Arb.)* | `R/B` `Éd.→T8` |
| :---: | :--- | :---: | :--- | :--- | :--- | :--- | :---: | :---: | :---: |
| 1 | `sextuple_crn_1_p5_12233__charge_v7_0` | `B2` | `P5_12233__CHARGE_V7_0` | `N4-MRIO` (`r437`) | `TOUR_8_ATTEINT` T8 (25 arb., 56,8%) | 25 arb. (56,8%) | **+0 arb.** (+0,0 pts) | 2→2 *(4→4)* | 7/2 → 7/2 |
| 2 | `sextuple_crn_2_p5_12233__charge_systematic` | `B2` | `P5_12233__CHARGE_SYSTEMATIC` | `N4-MRIO` (`r437`) | `REVEIL_GARDIENS` T6 (26 arb., 59,1%) | 30 arb. (68,2%) | **+4 arb.** (+9,1 pts) | 1→4 *(1→6)* | 6/3 → 7/4 |
| 3 | `sextuple_crn_3_p5_12233__charge_systematic_pure_engraved` | `B2` | `P5_12233__CHARGE_SYSTEMATIC_PURE_ENGRAVED` | `N4-MRIO` (`r437`) | `REVEIL_GARDIENS` T6 (26 arb., 59,1%) | 30 arb. (68,2%) | **+4 arb.** (+9,1 pts) | 1→4 *(1→6)* | 6/3 → 7/4 |
| 4 | `sextuple_crn_4_p5_12223__charge_v7_0` | `B2` | `P5_12223__CHARGE_V7_0` | `N4-MRIO` (`r437`) | `TOUR_8_ATTEINT` T8 (25 arb., 62,5%) | 25 arb. (62,5%) | **+0 arb.** (+0,0 pts) | 3→3 *(4→4)* | 6/1 → 6/1 |
| 5 | `sextuple_crn_5_p5_12223__charge_systematic` | `B2` | `P5_12223__CHARGE_SYSTEMATIC` | `N4-MRIO` (`r437`) | `TOUR_8_ATTEINT` T8 (27 arb., 67,5%) | 27 arb. (67,5%) | **+0 arb.** (+0,0 pts) | 4→4 *(5→5)* | 7/3 → 7/3 |
| 6 | `sextuple_crn_6_p5_12223__charge_systematic_pure_engraved` | `B2` | `P5_12223__CHARGE_SYSTEMATIC_PURE_ENGRAVED` | `N4-MRIO` (`r437`) | `TOUR_8_ATTEINT` T8 (27 arb., 67,5%) | 27 arb. (67,5%) | **+0 arb.** (+0,0 pts) | 4→4 *(5→5)* | 7/3 → 7/3 |
| 7 | `repousse_payante_decisive_sous_paravent` | `B2` | `P5_12233__CHARGE_SYSTEMATIC` | `N6-HEIRMO` (`r209`) | `REVEIL_GARDIENS` T7 (48 arb., 72,7%) | 51 arb. (77,3%) | **+3 arb.** (+4,5 pts) | 4→8 *(7→10)* | 8/2 → 8/4 |
| 8 | `bascule_gain_repousse_post_cloture_record` | `B2` | `P5_12233__CHARGE_SYSTEMATIC` | `N3-EMI` (`r121`) | `REVEIL_GARDIENS` T5 (21 arb., 63,6%) | 29 arb. (87,9%) | **+8 arb.** (+24,2 pts) | 0→4 *(0→8)* | 3/3 → 0/6 |
| 9 | `charge_systematique_erosion_acte2_record` | `B2` | `P5_12233__CHARGE_SYSTEMATIC` | `N4-HRMO` (`r201`) | `REVE_RANG_1` T5 (36 arb., 81,8%) | 29 arb. (65,9%) | **-7 arb.** (-15,9 pts) | 2→4 *(4→4)* | 5/2 → 6/4 |
| 10 | `zoom_sans_reptiles_depot_plein_regime` | `B2` | `P5_12233__CHARGE_SYSTEMATIC` | `N4-HMOI` (`r240`) | `REVEIL_GARDIENS` T7 (33 arb., 75,0%) | 34 arb. (77,3%) | **+1 arb.** (+2,3 pts) | 1→2 *(2→3)* | 7/7 → 7/9 |
| 11 | `zoom_avec_reptiles_synergie_bleus_boiuna` | `B2` | `P5_12233__CHARGE_SYSTEMATIC` | `N4-HERI` (`r121`) | `REVEIL_GARDIENS` T5 (26 arb., 59,1%) | 30 arb. (68,2%) | **+4 arb.** (+9,1 pts) | 0→2 *(0→4)* | 11/7 → 7/11 |
| 12 | `duo_4j_insectes_12233_charge_sys` | `B2` | `P5_12233__CHARGE_SYSTEMATIC` | `N4-HMIO` (`r254`) | `REVEIL_GARDIENS` T7 (27 arb., 61,4%) | 30 arb. (68,2%) | **+3 arb.** (+6,8 pts) | 1→3 *(2→6)* | 4/3 → 3/4 |
| 13 | `duo_4j_insectes_12223_charge_sys` | `B2` | `P5_12223__CHARGE_SYSTEMATIC` | `N4-HMIO` (`r254`) | `TOUR_8_ATTEINT` T8 (33 arb., 82,5%) | 33 arb. (82,5%) | **+0 arb.** (+0,0 pts) | 5→5 *(7→7)* | 4/5 → 4/5 |
| 14 | `duo_crn_b2_temoin_face_a_b3` | `B2` | `P5_12233__CHARGE_SYSTEMATIC` | `N4-EMIO` (`r370`) | `REVE_RANG_1` T6 (35 arb., 79,5%) | 36 arb. (81,8%) | **+1 arb.** (+2,3 pts) | 0→1 *(0→1)* | 3/3 → 1/5 |
| 15 | `duo_crn_b3_maitrise_acte1_sans_temporisation` | `B3` | `P5_12233__CHARGE_SYSTEMATIC` | `N4-EMIO` (`r370`) | `REVEIL_GARDIENS` T5 (37 arb., 84,1%) | 40 arb. (90,9%) | **+3 arb.** (+6,8 pts) | 0→2 *(0→3)* | 3/1 → 0/4 |

================================================================================
# PARTIE 3 — RÉSUMÉ JSON EXÉCUTIF COMPACT
================================================================================

```json
{
  "schema_version": "7.0.0",
  "campaign": "campagne_v7_2_double_horizon",
  "description": "Campagne factorielle Sandbox v7.2 (2x3 = 6 variantes CRN) sur les 197 assises canoniques (3J-6J), catalogue 30 tuiles v7.0 inchangé, Réglette nominale PROFIL_A_V7, socle commun v7.2 (pioche supplémentaire MAX_2D6 à l'ouverture + rappel payant d'une tuile construite en Repousse par 2 Défenseurs en frontière, 0 Repousse gratuite au ménage) et double horizon actif (Jeu Édité Sommeil/Éveil + Poursuite jusqu'au Tour 8) : 2 profils de piste à 5 parcelles (P5_12233 11 arbres/J vs P5_12223 10 arbres/J) x 3 dynamiques Rouge/Bleu en Mode Charge (CHARGE_V7_0 témoin, CHARGE_SYSTEMATIC cible v7.2, CHARGE_SYSTEMATIC_PURE_ENGRAVED chiffre gravé pur en Charge) sur l'échelle complète B0..B3",
  "generated_at_utc": "2026-12-01T17:44:35Z",
  "digest_mode": "EXECUTIVE",
  "full_digest_path": "data/digests/digest_campagne_v7_2_double_horizon.json",
  "report_markdown_path": "docs/rapports/rapport_campagne_v7_2_double_horizon.md",
  "synthese_auteur_path": "docs/rapports/synthese_auteur_v7_2_double_horizon.md",
  "pack_ia_path": "PACK_ANALYSE_IA_V7_2_DOUBLE_HORIZON.md",
  "traces_jsonl_path": "docs/traces/traces_campagne_v7_2_double_horizon.jsonl",
  "executive_summary": {
    "campaign": "campagne_v7_2_double_horizon",
    "verdict": "A_SURVEILLER",
    "alerts_counts": {
      "danger": 0,
      "warn": 14,
      "info": 0
    },
    "total_games": 49644,
    "mean_ratio_arbres": 0.6936,
    "cvar20_ratio": 0.4804,
    "endings_pct": {
      "tour_8": 35.04,
      "sommeil": 29.89,
      "eveil": 35.07,
      "effondrement": 0.0
    },
    "top_alerts": [
      "Écart inter-tailles modéré (8.1 pts : 4J vs 3J).",
      "B3 MCTS décale fortement la fin `eveil` (-17.9 pts vs B2) — exploit possible.",
      "Ratio manipulation/décision élevé (2.97 > 1.8).",
      "Faux dilemme v6.4 `oiseau_choix_jeton_1_1` : GARDE_SABOTAGE_ECAILLE choisi 99.1 % (n=109723).",
      "Faux dilemme d'effet `G11_PICK_DEF` : CIBLE_PARCELLE_OU_MACHINE choisi 92.9 % (n=48508).",
      "Faux dilemme d'effet `G13_DEPOT_OR_PARCEL` : PARCEL choisi 98.5 % (n=41747)."
    ]
  },
  "alerts": [
    {
      "level": "warn",
      "code": "ECART_3J_6J",
      "text": "Écart inter-tailles modéré (8.1 pts : 4J vs 3J)."
    },
    {
      "level": "warn",
      "code": "B3_BASCULE_FIN",
      "text": "B3 MCTS décale fortement la fin `eveil` (-17.9 pts vs B2) — exploit possible."
    },
    {
      "level": "warn",
      "code": "MANIPULATION_ELEVEE",
      "text": "Ratio manipulation/décision élevé (2.97 > 1.8)."
    },
    {
      "level": "warn",
      "code": "FAUX_DILEMME_OISEAU_CHOIX_JETON_1_1",
      "text": "Faux dilemme v6.4 `oiseau_choix_jeton_1_1` : GARDE_SABOTAGE_ECAILLE choisi 99.1 % (n=109723)."
    },
    {
      "level": "warn",
      "code": "FAUX_DILEMME_EFFET_G11_PICK_DEF",
      "text": "Faux dilemme d'effet `G11_PICK_DEF` : CIBLE_PARCELLE_OU_MACHINE choisi 92.9 % (n=48508)."
    },
    {
      "level": "warn",
      "code": "FAUX_DILEMME_EFFET_G13_DEPOT_OR_PARCEL",
      "text": "Faux dilemme d'effet `G13_DEPOT_OR_PARCEL` : PARCEL choisi 98.5 % (n=41747)."
    },
    {
      "level": "warn",
      "code": "FAUX_DILEMME_EFFET_G1_CROC_RAY",
      "text": "Faux dilemme d'effet `G1_CROC_RAY` : CROC choisi 96.7 % (n=10792)."
    },
    {
      "level": "warn",
      "code": "FAUX_DILEMME_EFFET_G3_MOVE_DEF",
      "text": "Faux dilemme d'effet `G3_MOVE_DEF` : TUPLE_5 choisi 99.5 % (n=11260)."
    },
    {
      "level": "warn",
      "code": "FAUX_DILEMME_EFFET_G7_DUEL_MOVE",
      "text": "Faux dilemme d'effet `G7_DUEL_MOVE` : CIBLE_PARCELLE_OU_MACHINE choisi 97.9 % (n=43267)."
    },
    {
      "level": "warn",
      "code": "FAUX_DILEMME_EFFET_G7_GUARD_ROUTE",
      "text": "Faux dilemme d'effet `G7_GUARD_ROUTE` : TUPLE_5 choisi 98.7 % (n=53805)."
    }
  ],
  "plan": {
    "mode": 4,
    "table_selection": "ALL_197_ASSISES",
    "player_counts": [
      3,
      4,
      5,
      6
    ],
    "bots": [
      "B0",
      "B1",
      "B2",
      "B2_OPEN",
      "B3"
    ],
    "bot": "B0",
    "base_bundle_id": "STANDARD_A",
    "micro_forks": false,
    "profil_pistes": [
      "P5_12233",
      "P5_12223"
    ],
    "bonus_draw_modes": [
      "MAX_2D6"
    ],
    "repousse_modes": [
      "PAID_2DEF"
    ],
    "charge_modes": [
      "CHARGE_V7_0",
      "CHARGE_SYSTEMATIC",
      "CHARGE_SYSTEMATIC_PURE_ENGRAVED"
    ],
    "continue_after_early_victory": true,
    "fork_families": [
      "CORE_2_1_2_2",
      "FURTIVITE_SENTINELLES",
      "EVEIL_A_PLUS_1",
      "CHAMANES",
      "ALTERATION",
      "GARDIEN_ICONES"
    ]
  },
  "totals": {
    "total_games": 49644,
    "n_shards": 1,
    "n_cells": 5910,
    "n_configurations": 120,
    "mean_score_arbres": 35.566,
    "mean_ratio_arbres": 0.6936,
    "cvar20_ratio": 0.4804,
    "game_cvar20_ratio": 0.4804,
    "cvar20_ci95_low": 0.4697,
    "cvar20_ci95_high": 0.4915,
    "cvar20_bootstrap_level": "cluster_table",
    "table_cvar20_ratio": 0.5432,
    "mean_tours": 6.465,
    "pct_tour_8": 35.04,
    "pct_reve_rang_1": 29.89,
    "pct_reveil_gardiens": 35.07,
    "pct_effondrement": 0.0,
    "count_reveil_attempts": 80179,
    "count_reveil_failures": 62769,
    "count_reves_activated": 451175,
    "count_machines_cancelled_by_reve": 321826,
    "count_machines_bypassed_inactive_reve": 369732,
    "mean_power_tokens_end_act1": 8.029,
    "mean_power_tokens_end_game": 8.426,
    "count_charge_gains": 596558,
    "tested_tiles": [],
    "parquet_archive": ".tmp_runs/campaigns/campagne_v7_2_double_horizon/v72_dh_20261201/cells.parquet"
  },
  "telemetry": {
    "mean_mem_debt": 0.0,
    "mean_active_laws": 0.121,
    "max_active_laws": 2,
    "mean_fiddliness_ops": 2.972,
    "mean_cascade_sweeps": 0.0,
    "mean_physical_ops": 532.403,
    "mean_player_decisions": 194.994,
    "mean_mid_combat_interrupts": 5.389
  },
  "by_bot": {
    "B0": {
      "n_games": 11820,
      "mean_ratio_arbres": 0.5615,
      "cvar20_ratio": 0.3373,
      "mean_tours": 7.61,
      "pct_tour_8": 79.05,
      "pct_reve_rang_1": 11.38,
      "pct_reveil_gardiens": 9.57,
      "pct_effondrement": 0.0
    },
    "B1": {
      "n_games": 11820,
      "mean_ratio_arbres": 0.651,
      "cvar20_ratio": 0.5119,
      "mean_tours": 6.859,
      "pct_tour_8": 43.47,
      "pct_reve_rang_1": 16.02,
      "pct_reveil_gardiens": 40.52,
      "pct_effondrement": 0.0
    },
    "B2": {
      "n_games": 11820,
      "mean_ratio_arbres": 0.7604,
      "cvar20_ratio": 0.6592,
      "mean_tours": 5.603,
      "pct_tour_8": 8.21,
      "pct_reve_rang_1": 46.83,
      "pct_reveil_gardiens": 44.97,
      "pct_effondrement": 0.0
    },
    "B2_OPEN": {
      "n_games": 11820,
      "mean_ratio_arbres": 0.7791,
      "cvar20_ratio": 0.6782,
      "mean_tours": 5.885,
      "pct_tour_8": 13.11,
      "pct_reve_rang_1": 40.06,
      "pct_reveil_gardiens": 46.83,
      "pct_effondrement": 0.0
    },
    "B3": {
      "n_games": 2364,
      "mean_ratio_arbres": 0.8062,
      "cvar20_ratio": 0.7114,
      "mean_tours": 5.991,
      "pct_tour_8": 16.54,
      "pct_reve_rang_1": 56.39,
      "pct_reveil_gardiens": 27.07,
      "pct_effondrement": 0.0
    }
  },
  "by_n_players": [
    {
      "n_players": 3,
      "n_games": 5040,
      "mean_ratio_arbres": 0.735,
      "cvar20_ratio": 0.5194,
      "mean_tours": 6.234,
      "pct_tour_8": 27.42,
      "pct_reve_rang_1": 8.37,
      "pct_reveil_gardiens": 64.21
    },
    {
      "n_players": 4,
      "n_games": 11340,
      "mean_ratio_arbres": 0.6536,
      "cvar20_ratio": 0.4111,
      "mean_tours": 6.678,
      "pct_tour_8": 42.05,
      "pct_reve_rang_1": 16.79,
      "pct_reveil_gardiens": 41.16
    },
    {
      "n_players": 5,
      "n_games": 18144,
      "mean_ratio_arbres": 0.6882,
      "cvar20_ratio": 0.4817,
      "mean_tours": 6.524,
      "pct_tour_8": 36.82,
      "pct_reve_rang_1": 31.0,
      "pct_reveil_gardiens": 32.18
    },
    {
      "n_players": 6,
      "n_games": 15120,
      "mean_ratio_arbres": 0.7164,
      "cvar20_ratio": 0.5326,
      "mean_tours": 6.313,
      "pct_tour_8": 30.17,
      "pct_reve_rang_1": 45.57,
      "pct_reveil_gardiens": 24.26
    }
  ],
  "dual_horizon": {
    "enabled": true,
    "global": {
      "n_games": 49644,
      "edited_game": {
        "mean_score_arbres": 35.566,
        "mean_ratio_arbres": 0.6936,
        "cvar20_ratio": 0.4804,
        "cvar20_ci95_low": 0.4703,
        "cvar20_ci95_high": 0.4919,
        "mean_ratio_arbres_communs": 0.6851,
        "mean_tours": 6.465,
        "pct_tour_8": 35.04,
        "pct_sommeil": 29.89,
        "pct_eveil": 35.07,
        "pct_effondrement": 0.0,
        "mean_physical_ops": 532.4,
        "mean_player_decisions": 194.99,
        "mean_fiddliness_ops": 2.972
      },
      "turn_8_complete": {
        "mean_score_arbres": 37.1,
        "mean_ratio_arbres": 0.7236,
        "cvar20_ratio": 0.4779,
        "cvar20_ci95_low": 0.4667,
        "cvar20_ci95_high": 0.4887,
        "mean_ratio_arbres_communs": 0.7175,
        "mean_tours": 8.0,
        "pct_tour_8": 100.0,
        "pct_sommeil": 0.0,
        "pct_eveil": 0.0,
        "pct_effondrement": 0.0,
        "mean_physical_ops": 664.6,
        "mean_player_decisions": 246.89,
        "mean_fiddliness_ops": 2.952,
        "mean_repousse_arbres": 3.523
      },
      "delta_turn8_minus_edited": {
        "delta_ratio_arbres": 0.02996,
        "ci95_low": 0.0283,
        "ci95_high": 0.03162,
        "p_value": 0.0,
        "delta_cvar20_ratio": -0.0025,
        "delta_pct_effondrement_pts": 0.0,
        "delta_tours": 1.535,
        "delta_physical_ops": 132.2,
        "delta_player_decisions": 51.9
      },
      "early_victory_subset": {
        "count_games": 32251,
        "pct_of_all_games": 64.96,
        "mean_edited_ratio_arbres": 0.7491,
        "mean_turn8_ratio_arbres": 0.7953,
        "delta_attrition_post_closure_ratio": 0.0462
      }
    },
    "by_variant": {
      "P5_12223__CHARGE_SYSTEMATIC": {
        "n_games": 8274,
        "edited_game": {
          "mean_ratio_arbres": 0.6944,
          "cvar20_ratio": 0.4858,
          "mean_tours": 6.424
        },
        "turn_8_complete": {
          "mean_ratio_arbres": 0.7267,
          "cvar20_ratio": 0.4836
        },
        "delta_turn8_minus_edited": {
          "delta_ratio_arbres": 0.03232,
          "delta_cvar20_ratio": -0.0022
        }
      },
      "P5_12223__CHARGE_SYSTEMATIC_PURE_ENGRAVED": {
        "n_games": 8274,
        "edited_game": {
          "mean_ratio_arbres": 0.6897,
          "cvar20_ratio": 0.4785,
          "mean_tours": 6.448
        },
        "turn_8_complete": {
          "mean_ratio_arbres": 0.7212,
          "cvar20_ratio": 0.4758
        },
        "delta_turn8_minus_edited": {
          "delta_ratio_arbres": 0.03149,
          "delta_cvar20_ratio": -0.0027
        }
      },
      "P5_12223__CHARGE_V7_0": {
        "n_games": 8274,
        "edited_game": {
          "mean_ratio_arbres": 0.7049,
          "cvar20_ratio": 0.5043,
          "mean_tours": 6.53
        },
        "turn_8_complete": {
          "mean_ratio_arbres": 0.7324,
          "cvar20_ratio": 0.5018
        },
        "delta_turn8_minus_edited": {
          "delta_ratio_arbres": 0.02752,
          "delta_cvar20_ratio": -0.0025
        }
      },
      "P5_12233__CHARGE_SYSTEMATIC": {
        "n_games": 8274,
        "edited_game": {
          "mean_ratio_arbres": 0.6898,
          "cvar20_ratio": 0.469,
          "mean_tours": 6.433
        },
        "turn_8_complete": {
          "mean_ratio_arbres": 0.7204,
          "cvar20_ratio": 0.4663
        },
        "delta_turn8_minus_edited": {
          "delta_ratio_arbres": 0.03062,
          "delta_cvar20_ratio": -0.0027
        }
      },
      "P5_12233__CHARGE_SYSTEMATIC_PURE_ENGRAVED": {
        "n_games": 8274,
        "edited_game": {
          "mean_ratio_arbres": 0.6867,
          "cvar20_ratio": 0.4628,
          "mean_tours": 6.452
        },
        "turn_8_complete": {
          "mean_ratio_arbres": 0.7168,
          "cvar20_ratio": 0.4604
        },
        "delta_turn8_minus_edited": {
          "delta_ratio_arbres": 0.03014,
          "delta_cvar20_ratio": -0.0024
        }
      },
      "P5_12233__CHARGE_V7_0": {
        "n_games": 8274,
        "edited_game": {
          "mean_ratio_arbres": 0.6964,
          "cvar20_ratio": 0.4842,
          "mean_tours": 6.506
        },
        "turn_8_complete": {
          "mean_ratio_arbres": 0.7241,
          "cvar20_ratio": 0.4817
        },
        "delta_turn8_minus_edited": {
          "delta_ratio_arbres": 0.0277,
          "delta_cvar20_ratio": -0.0025
        }
      }
    }
  },
  "v7_2_double_horizon_summary": {
    "reference_bot": "B2",
    "integrity": {
      "total_cells": 5910,
      "expected_cells": 5910,
      "total_games": 49644,
      "expected_games": 49644,
      "total_horizon_readings": 99288,
      "dual_horizon_cells": 5910,
      "mem_debt_total": 0,
      "zero_crash": true,
      "exact_tree_reconstruction_diff": 0,
      "v7_1_paid_vs_free_repousse_witness": {
        "B0": {
          "v7_2_paid_ed_pct": 56.62,
          "v7_1_free_ed_pct": 62.14,
          "delta_ed_pts": -5.52,
          "v7_2_paid_t8_pct": 56.95,
          "v7_1_free_t8_pct": 64.15,
          "delta_t8_pts": -7.2,
          "n_v7_2": 1970,
          "n_v7_1": 985
        },
        "B1": {
          "v7_2_paid_ed_pct": 65.42,
          "v7_1_free_ed_pct": 70.91,
          "delta_ed_pts": -5.49,
          "v7_2_paid_t8_pct": 64.59,
          "v7_1_free_t8_pct": 76.24,
          "delta_t8_pts": -11.65,
          "n_v7_2": 1970,
          "n_v7_1": 985
        },
        "B2": {
          "v7_2_paid_ed_pct": 75.85,
          "v7_1_free_ed_pct": 74.91,
          "delta_ed_pts": 0.94,
          "v7_2_paid_t8_pct": 82.28,
          "v7_1_free_t8_pct": 85.28,
          "delta_t8_pts": -3.0,
          "n_v7_2": 1970,
          "n_v7_1": 985
        },
        "B2_OPEN": {
          "v7_2_paid_ed_pct": 78.44,
          "v7_1_free_ed_pct": 77.8,
          "delta_ed_pts": 0.64,
          "v7_2_paid_t8_pct": 83.14,
          "v7_1_free_t8_pct": 85.71,
          "delta_t8_pts": -2.57,
          "n_v7_2": 1970,
          "n_v7_1": 985
        },
        "B3": {
          "v7_2_paid_ed_pct": 80.71,
          "v7_1_free_ed_pct": 83.47,
          "delta_ed_pts": -2.76,
          "v7_2_paid_t8_pct": 85.76,
          "v7_1_free_t8_pct": 85.49,
          "delta_t8_pts": 0.27,
          "n_v7_2": 394,
          "n_v7_1": 197
        }
      }
    },
    "factorial_2x3_crn_b2_pts_ci95": {
      "simple_12223_minus_12233_at_CHARGE_V7_0": {
        "ed": [
          0.26,
          0.05,
          0.47
        ],
        "t8": [
          0.28,
          0.07,
          0.49
        ]
      },
      "simple_12223_minus_12233_at_CHARGE_SYSTEMATIC": {
        "ed": [
          -0.21,
          -0.4,
          -0.01
        ],
        "t8": [
          0.2,
          0.02,
          0.38
        ]
      },
      "simple_12223_minus_12233_at_PURE_ENGRAVED": {
        "ed": [
          -0.23,
          -0.42,
          -0.05
        ],
        "t8": [
          0.08,
          -0.1,
          0.26
        ]
      },
      "main_effect_12223_minus_12233": {
        "ed": [
          -0.06,
          -0.21,
          0.09
        ],
        "t8": [
          0.18,
          0.04,
          0.33
        ]
      },
      "simple_SYS_minus_V70_at_12233": {
        "ed": [
          0.35,
          0.08,
          0.62
        ],
        "t8": [
          0.55,
          0.28,
          0.82
        ]
      },
      "simple_PURE_minus_V70_at_12233": {
        "ed": [
          0.3,
          0.02,
          0.59
        ],
        "t8": [
          0.39,
          0.1,
          0.69
        ]
      },
      "simple_PURE_minus_SYS_at_12233": {
        "ed": [
          -0.04,
          -0.2,
          0.11
        ],
        "t8": [
          -0.15,
          -0.31,
          0.0
        ]
      },
      "simple_SYS_minus_V70_at_12223": {
        "ed": [
          -0.11,
          -0.39,
          0.16
        ],
        "t8": [
          0.46,
          0.19,
          0.74
        ]
      },
      "simple_PURE_minus_V70_at_12223": {
        "ed": [
          -0.19,
          -0.47,
          0.1
        ],
        "t8": [
          0.19,
          -0.11,
          0.49
        ]
      },
      "simple_PURE_minus_SYS_at_12223": {
        "ed": [
          -0.07,
          -0.23,
          0.08
        ],
        "t8": [
          -0.27,
          -0.44,
          -0.11
        ]
      },
      "main_effect_SYS_minus_V70": {
        "ed": [
          0.12,
          -0.13,
          0.36
        ],
        "t8": [
          0.51,
          0.26,
          0.75
        ]
      },
      "main_effect_PURE_minus_V70": {
        "ed": [
          0.06,
          -0.2,
          0.32
        ],
        "t8": [
          0.29,
          0.02,
          0.56
        ]
      },
      "main_effect_PURE_minus_SYS": {
        "ed": [
          -0.06,
          -0.2,
          0.08
        ],
        "t8": [
          -0.21,
          -0.36,
          -0.07
        ]
      },
      "interaction_12223_x_SYS": {
        "ed": [
          -0.46,
          -0.7,
          -0.22
        ],
        "t8": [
          -0.08,
          -0.33,
          0.17
        ]
      },
      "interaction_12223_x_PURE_vs_V70": {
        "ed": [
          -0.49,
          -0.73,
          -0.26
        ],
        "t8": [
          -0.2,
          -0.44,
          0.03
        ]
      },
      "interaction_12223_x_PURE_vs_SYS": {
        "ed": [
          -0.03,
          -0.17,
          0.11
        ],
        "t8": [
          -0.12,
          -0.27,
          0.03
        ]
      }
    },
    "targeted_crn_zooms_b2_ed_and_t8_ci95": {
      "SYS_minus_V70_at_12233_with_R": [
        0.35,
        0.06,
        0.64,
        0.48,
        0.19,
        0.77
      ],
      "SYS_minus_V70_at_12233_without_R": [
        0.33,
        -0.42,
        1.09,
        0.83,
        0.14,
        1.52
      ],
      "PURE_minus_SYS_at_12233_with_R": [
        -0.0,
        -0.19,
        0.19,
        -0.09,
        -0.27,
        0.09
      ],
      "PURE_minus_SYS_at_12233_without_R": [
        -0.22,
        -0.36,
        -0.09,
        -0.41,
        -0.69,
        -0.12
      ],
      "SYS_minus_V70_at_12223_with_R": [
        -0.08,
        -0.37,
        0.2,
        0.4,
        0.09,
        0.7
      ],
      "SYS_minus_V70_at_12223_without_R": [
        -0.25,
        -1.05,
        0.54,
        0.77,
        0.08,
        1.45
      ],
      "PURE_minus_SYS_at_12223_with_R": [
        -0.04,
        -0.23,
        0.14,
        -0.2,
        -0.39,
        -0.01
      ],
      "PURE_minus_SYS_at_12223_without_R": [
        -0.19,
        -0.38,
        -0.01,
        -0.58,
        -0.86,
        -0.31
      ],
      "12223_minus_12233_at_SYS_4J_with_I": [
        -0.3,
        -0.96,
        0.36,
        0.3,
        -0.35,
        0.96
      ],
      "12223_minus_12233_at_SYS_4J_without_I": [
        -0.2,
        -0.76,
        0.36,
        0.2,
        -0.4,
        0.8
      ],
      "12223_minus_12233_at_PURE_4J_with_I": [
        -0.34,
        -1.01,
        0.33,
        0.18,
        -0.41,
        0.77
      ],
      "12223_minus_12233_at_V70_4J_with_I": [
        0.7,
        0.0,
        1.4,
        0.68,
        0.07,
        1.28
      ]
    },
    "variants_scorecard": {
      "P5_12233__CHARGE_V7_0": {
        "label": "1-2-2-3-3 · Charge témoin v7.0",
        "edited_b2": {
          "surv_act1_final_pct": [
            74.85,
            75.85
          ],
          "cvar20_pct_ci95": [
            65.31,
            64.25,
            66.21
          ],
          "p20_pct": 70.45,
          "mean_tours": 5.63,
          "disp_raw_eb_pts": [
            23.14,
            17.03
          ],
          "gap_3j_6j_pts": 0.58,
          "by_n_surv_pct": {
            "3J": 78.36,
            "4J": 72.55,
            "5J": 75.61,
            "6J": 77.78
          },
          "by_n_cvar20_pct": {
            "3J": 64.4,
            "4J": 60.48,
            "5J": 66.46,
            "6J": 69.58
          },
          "endings_nature_pct": {
            "eveil": 49.85,
            "sommeil": 42.23,
            "tour_8": 7.92
          },
          "endings_turn_pct": {
            "T5": 60.61,
            "T6": 23.91,
            "T7": 7.56,
            "T8": 7.92
          },
          "worst_3_assises": [
            [
              "N4-MRIO",
              62.5
            ],
            [
              "N4-HEIR",
              65.0
            ],
            [
              "N4-HOEI",
              65.68
            ]
          ],
          "4j_with_I_surv_cvar": [
            70.91,
            58.64
          ],
          "4j_no_I_surv_cvar": [
            75.82,
            65.68
          ],
          "with_R_surv_cvar": [
            76.13,
            65.8
          ],
          "without_R_surv_cvar": [
            74.65,
            63.61
          ],
          "gap_noR_minus_R_pts": -1.48,
          "depot_ed_all_R_noR": [
            2.63,
            2.71,
            2.32
          ],
          "ratissage_routes_ed": [
            14.72,
            1.91
          ],
          "sommeil_on1_H_E_on2_pct": [
            12.0,
            16.67,
            7.33,
            58.46
          ],
          "HEI_surv_t8_pct": [
            82.73,
            100.0
          ],
          "rb_act1_ed_t8": [
            [
              5.23,
              1.9
            ],
            [
              4.52,
              3.23
            ],
            [
              3.31,
              4.99
            ]
          ],
          "cuts_act1_act2ed_act2t8": [
            13.43,
            0.85,
            1.49
          ],
          "repousse_ed": {
            "rec_orph_trees": [
              0.81,
              0.105,
              1.43
            ],
            "g_r_m": [
              0.49,
              0.114,
              0.206
            ],
            "t5_t8": [
              0.433,
              0.178,
              0.056,
              0.143
            ]
          },
          "ops_and_ratio": [
            481.2,
            2.61
          ],
          "focus_tiles_ed": {
            "G2": 0.67,
            "G3": 0.67,
            "G4": 2.28,
            "G6": 1.83,
            "G7": 2.69,
            "G9": 2.84,
            "G10": 3.8,
            "G11": 2.09,
            "G12": 1.27,
            "G13": 3.45,
            "G14": 2.88,
            "R8": 6.84,
            "M1": 2.39,
            "M2": 4.2,
            "M3": 2.56,
            "M4": 2.89,
            "M5": 2.55
          }
        },
        "turn8_b2": {
          "surv_cvar_p20_pct": [
            82.28,
            70.96,
            76.36
          ],
          "delta_t8_minus_ed_ci95": [
            6.43,
            6.15,
            6.71
          ],
          "net_trees_delta": 3.46,
          "continued": {
            "n_pct": [
              1814,
              92.08
            ],
            "ed_t8_delta_pct": [
              76.02,
              83.0,
              6.98
            ],
            "net_trees": 3.76
          },
          "outcomes_gain_same_lose_pct": [
            86.6,
            11.73,
            1.68
          ],
          "disp_raw_eb_pts": [
            24.95,
            20.12
          ],
          "gap_3j_6j_pts": 0.24,
          "by_n_surv_pct": {
            "3J": 84.76,
            "4J": 78.73,
            "5J": 81.95,
            "6J": 84.52
          },
          "with_R_vs_noR_pct": [
            82.65,
            80.66
          ],
          "repousse_t8": {
            "rec_orph_trees": [
              3.49,
              0.481,
              5.53
            ],
            "t5_t8": [
              0.433,
              0.501,
              0.917,
              1.64
            ]
          },
          "dynamics_8t": {
            "ratissage_pct_t1": [
              20.3,
              3.27
            ],
            "routes": 1.96,
            "depot": 2.776,
            "sabotages_rev": 11.8,
            "pieges_accalmie": 2.48,
            "mach_act": 20.64,
            "void_and_blank_pct": [
              2.38,
              21.11
            ],
            "ops_t8": 688.9
          },
          "focus_tiles_t8": {
            "G2": 0.97,
            "G3": 0.85,
            "G4": 3.0,
            "G6": 2.39,
            "G7": 3.42,
            "G9": 4.42,
            "G10": 5.5,
            "G11": 3.31,
            "G12": 2.08,
            "G13": 5.6,
            "G14": 3.85,
            "R8": 8.1,
            "M1": 4.22,
            "M2": 6.45,
            "M3": 5.18,
            "M4": 4.65,
            "M5": 4.37
          },
          "waiting_recyclers": {
            "G4": [
              0.48,
              0.66,
              63.3
            ],
            "G7": [
              1.22,
              1.47,
              45.3
            ],
            "G11": [
              1.44,
              2.3,
              76.0
            ],
            "M4": [
              0.83,
              1.73,
              39.0
            ]
          }
        },
        "bots_ed_t8_pct": {
          "B0": [
            56.62,
            56.95
          ],
          "B1": [
            65.42,
            64.59
          ],
          "B2": [
            75.85,
            82.28
          ],
          "B2_OPEN": [
            78.44,
            83.14
          ],
          "B3": [
            80.71,
            85.76
          ]
        },
        "b3_minus_b2_crn": {
          "ed_ci95": [
            5.29,
            4.6,
            5.97
          ],
          "t8_ci95": [
            3.58,
            2.95,
            4.2
          ],
          "by_n": {
            "3J": 6.97,
            "4J": 6.52,
            "5J": 4.91,
            "6J": 4.25
          },
          "shift_t8_pts": 9.59,
          "delta_rep_ed": 0.42
        }
      },
      "P5_12233__CHARGE_SYSTEMATIC": {
        "label": "1-2-2-3-3 · Charge syst. + Bleus",
        "edited_b2": {
          "surv_act1_final_pct": [
            74.25,
            76.2
          ],
          "cvar20_pct_ci95": [
            65.87,
            64.98,
            66.69
          ],
          "p20_pct": 70.45,
          "mean_tours": 5.58,
          "disp_raw_eb_pts": [
            20.91,
            15.85
          ],
          "gap_3j_6j_pts": 0.66,
          "by_n_surv_pct": {
            "3J": 77.79,
            "4J": 72.89,
            "5J": 75.94,
            "6J": 78.45
          },
          "by_n_cvar20_pct": {
            "3J": 63.49,
            "4J": 61.84,
            "5J": 66.84,
            "6J": 70.11
          },
          "endings_nature_pct": {
            "eveil": 42.44,
            "sommeil": 48.98,
            "tour_8": 8.58
          },
          "endings_turn_pct": {
            "T5": 65.53,
            "T6": 19.29,
            "T7": 6.6,
            "T8": 8.58
          },
          "worst_3_assises": [
            [
              "N4-MRIO",
              64.09
            ],
            [
              "N4-HEIR",
              64.32
            ],
            [
              "N4-ERIO",
              65.68
            ]
          ],
          "4j_with_I_surv_cvar": [
            71.59,
            60.27
          ],
          "4j_no_I_surv_cvar": [
            75.48,
            66.21
          ],
          "with_R_surv_cvar": [
            76.48,
            66.45
          ],
          "without_R_surv_cvar": [
            74.99,
            63.48
          ],
          "gap_noR_minus_R_pts": -1.49,
          "depot_ed_all_R_noR": [
            2.87,
            2.92,
            2.62
          ],
          "ratissage_routes_ed": [
            13.71,
            2.05
          ],
          "sommeil_on1_H_E_on2_pct": [
            14.33,
            16.67,
            12.0,
            67.62
          ],
          "HEI_surv_t8_pct": [
            79.09,
            90.0
          ],
          "rb_act1_ed_t8": [
            [
              7.35,
              2.28
            ],
            [
              6.58,
              3.96
            ],
            [
              5.26,
              6.3
            ]
          ],
          "cuts_act1_act2ed_act2t8": [
            13.73,
            0.71,
            1.26
          ],
          "repousse_ed": {
            "rec_orph_trees": [
              1.041,
              0.125,
              1.8
            ],
            "g_r_m": [
              0.627,
              0.13,
              0.283
            ],
            "t5_t8": [
              0.667,
              0.172,
              0.032,
              0.169
            ]
          },
          "ops_and_ratio": [
            483.2,
            2.66
          ],
          "focus_tiles_ed": {
            "G2": 0.72,
            "G3": 0.58,
            "G4": 2.34,
            "G6": 1.77,
            "G7": 2.84,
            "G9": 3.09,
            "G10": 3.83,
            "G11": 2.27,
            "G12": 1.36,
            "G13": 3.88,
            "G14": 2.91,
            "R8": 6.81,
            "M1": 2.64,
            "M2": 4.52,
            "M3": 2.98,
            "M4": 3.08,
            "M5": 2.8
          }
        },
        "turn8_b2": {
          "surv_cvar_p20_pct": [
            82.83,
            71.87,
            77.27
          ],
          "delta_t8_minus_ed_ci95": [
            6.63,
            6.28,
            6.98
          ],
          "net_trees_delta": 3.56,
          "continued": {
            "n_pct": [
              1801,
              91.42
            ],
            "ed_t8_delta_pct": [
              76.32,
              83.58,
              7.25
            ],
            "net_trees": 3.89
          },
          "outcomes_gain_same_lose_pct": [
            86.35,
            12.49,
            1.17
          ],
          "disp_raw_eb_pts": [
            24.17,
            20.12
          ],
          "gap_3j_6j_pts": 0.62,
          "by_n_surv_pct": {
            "3J": 84.56,
            "4J": 79.3,
            "5J": 82.59,
            "6J": 85.18
          },
          "with_R_vs_noR_pct": [
            83.13,
            81.49
          ],
          "repousse_t8": {
            "rec_orph_trees": [
              3.803,
              0.457,
              5.91
            ],
            "t5_t8": [
              0.667,
              0.63,
              0.885,
              1.62
            ]
          },
          "dynamics_8t": {
            "ratissage_pct_t1": [
              16.8,
              3.14
            ],
            "routes": 2.22,
            "depot": 2.883,
            "sabotages_rev": 12.47,
            "pieges_accalmie": 2.76,
            "mach_act": 18.8,
            "void_and_blank_pct": [
              2.3,
              22.15
            ],
            "ops_t8": 692.7
          },
          "focus_tiles_t8": {
            "G2": 0.96,
            "G3": 0.84,
            "G4": 2.86,
            "G6": 2.0,
            "G7": 3.47,
            "G9": 4.36,
            "G10": 5.59,
            "G11": 3.4,
            "G12": 2.16,
            "G13": 5.85,
            "G14": 4.05,
            "R8": 7.98,
            "M1": 4.19,
            "M2": 6.72,
            "M3": 5.46,
            "M4": 4.67,
            "M5": 4.42
          },
          "waiting_recyclers": {
            "G4": [
              0.42,
              0.55,
              54.0
            ],
            "G7": [
              1.41,
              1.72,
              49.5
            ],
            "G11": [
              1.55,
              2.28,
              73.9
            ],
            "M4": [
              0.98,
              1.77,
              42.9
            ]
          }
        },
        "bots_ed_t8_pct": {
          "B0": [
            54.98,
            55.2
          ],
          "B1": [
            64.88,
            63.98
          ],
          "B2": [
            76.2,
            82.83
          ],
          "B2_OPEN": [
            77.5,
            83.43
          ],
          "B3": [
            80.73,
            85.63
          ]
        },
        "b3_minus_b2_crn": {
          "ed_ci95": [
            4.75,
            4.06,
            5.44
          ],
          "t8_ci95": [
            3.11,
            2.5,
            3.73
          ],
          "by_n": {
            "3J": 5.91,
            "4J": 6.21,
            "5J": 4.56,
            "6J": 3.48
          },
          "shift_t8_pts": 6.39,
          "delta_rep_ed": 0.21
        }
      },
      "P5_12233__CHARGE_SYSTEMATIC_PURE_ENGRAVED": {
        "label": "1-2-2-3-3 · Charge syst. + Gravé pur",
        "edited_b2": {
          "surv_act1_final_pct": [
            74.2,
            76.15
          ],
          "cvar20_pct_ci95": [
            65.67,
            64.76,
            66.6
          ],
          "p20_pct": 70.45,
          "mean_tours": 5.59,
          "disp_raw_eb_pts": [
            20.68,
            15.97
          ],
          "gap_3j_6j_pts": 0.57,
          "by_n_surv_pct": {
            "3J": 77.97,
            "4J": 72.62,
            "5J": 75.87,
            "6J": 78.54
          },
          "by_n_cvar20_pct": {
            "3J": 63.56,
            "4J": 61.29,
            "5J": 66.99,
            "6J": 70.01
          },
          "endings_nature_pct": {
            "eveil": 41.47,
            "sommeil": 49.59,
            "tour_8": 8.93
          },
          "endings_turn_pct": {
            "T5": 65.74,
            "T6": 18.88,
            "T7": 6.45,
            "T8": 8.93
          },
          "worst_3_assises": [
            [
              "N4-HEIR",
              64.32
            ],
            [
              "N4-MRIO",
              64.54
            ],
            [
              "N4-ERIO",
              65.68
            ]
          ],
          "4j_with_I_surv_cvar": [
            71.08,
            59.77
          ],
          "4j_no_I_surv_cvar": [
            75.7,
            65.3
          ],
          "with_R_surv_cvar": [
            76.48,
            66.25
          ],
          "without_R_surv_cvar": [
            74.77,
            63.29
          ],
          "gap_noR_minus_R_pts": -1.71,
          "depot_ed_all_R_noR": [
            2.84,
            2.89,
            2.65
          ],
          "ratissage_routes_ed": [
            13.71,
            2.06
          ],
          "sommeil_on1_H_E_on2_pct": [
            15.67,
            18.0,
            13.33,
            67.92
          ],
          "HEI_surv_t8_pct": [
            78.79,
            90.0
          ],
          "rb_act1_ed_t8": [
            [
              7.31,
              2.19
            ],
            [
              6.58,
              3.84
            ],
            [
              5.26,
              6.16
            ]
          ],
          "cuts_act1_act2ed_act2t8": [
            13.75,
            0.73,
            1.32
          ],
          "repousse_ed": {
            "rec_orph_trees": [
              1.062,
              0.132,
              1.83
            ],
            "g_r_m": [
              0.646,
              0.132,
              0.284
            ],
            "t5_t8": [
              0.68,
              0.173,
              0.036,
              0.174
            ]
          },
          "ops_and_ratio": [
            483.3,
            2.65
          ],
          "focus_tiles_ed": {
            "G2": 0.61,
            "G3": 0.62,
            "G4": 2.67,
            "G6": 1.23,
            "G7": 2.84,
            "G9": 2.59,
            "G10": 3.89,
            "G11": 2.33,
            "G12": 1.38,
            "G13": 3.84,
            "G14": 3.0,
            "R8": 6.77,
            "M1": 2.56,
            "M2": 4.64,
            "M3": 2.97,
            "M4": 3.08,
            "M5": 2.78
          }
        },
        "turn8_b2": {
          "surv_cvar_p20_pct": [
            82.67,
            71.46,
            77.27
          ],
          "delta_t8_minus_ed_ci95": [
            6.52,
            6.17,
            6.87
          ],
          "net_trees_delta": 3.5,
          "continued": {
            "n_pct": [
              1794,
              91.07
            ],
            "ed_t8_delta_pct": [
              76.3,
              83.46,
              7.16
            ],
            "net_trees": 3.85
          },
          "outcomes_gain_same_lose_pct": [
            85.48,
            13.1,
            1.42
          ],
          "disp_raw_eb_pts": [
            23.64,
            19.88
          ],
          "gap_3j_6j_pts": 0.68,
          "by_n_surv_pct": {
            "3J": 84.42,
            "4J": 78.9,
            "5J": 82.53,
            "6J": 85.1
          },
          "with_R_vs_noR_pct": [
            83.04,
            81.09
          ],
          "repousse_t8": {
            "rec_orph_trees": [
              3.817,
              0.453,
              5.93
            ],
            "t5_t8": [
              0.68,
              0.636,
              0.88,
              1.622
            ]
          },
          "dynamics_8t": {
            "ratissage_pct_t1": [
              17.01,
              3.2
            ],
            "routes": 2.24,
            "depot": 2.884,
            "sabotages_rev": 12.44,
            "pieges_accalmie": 2.78,
            "mach_act": 18.61,
            "void_and_blank_pct": [
              2.25,
              22.21
            ],
            "ops_t8": 693.2
          },
          "focus_tiles_t8": {
            "G2": 0.89,
            "G3": 0.87,
            "G4": 2.89,
            "G6": 1.65,
            "G7": 3.58,
            "G9": 3.96,
            "G10": 5.65,
            "G11": 3.37,
            "G12": 2.18,
            "G13": 5.83,
            "G14": 4.02,
            "R8": 7.88,
            "M1": 4.13,
            "M2": 6.73,
            "M3": 5.44,
            "M4": 4.67,
            "M5": 4.43
          },
          "waiting_recyclers": {
            "G4": [
              0.48,
              0.61,
              56.4
            ],
            "G7": [
              1.42,
              1.77,
              50.0
            ],
            "G11": [
              1.64,
              2.3,
              75.5
            ],
            "M4": [
              0.91,
              1.7,
              39.5
            ]
          }
        },
        "bots_ed_t8_pct": {
          "B0": [
            54.19,
            54.38
          ],
          "B1": [
            64.58,
            63.68
          ],
          "B2": [
            76.15,
            82.67
          ],
          "B2_OPEN": [
            77.4,
            83.23
          ],
          "B3": [
            80.48,
            85.58
          ]
        },
        "b3_minus_b2_crn": {
          "ed_ci95": [
            4.59,
            3.83,
            5.34
          ],
          "t8_ci95": [
            3.3,
            2.65,
            3.95
          ],
          "by_n": {
            "3J": 5.68,
            "4J": 6.59,
            "5J": 4.04,
            "6J": 3.37
          },
          "shift_t8_pts": 8.84,
          "delta_rep_ed": 0.33
        }
      },
      "P5_12223__CHARGE_V7_0": {
        "label": "1-2-2-2-3 · Charge témoin v7.0",
        "edited_b2": {
          "surv_act1_final_pct": [
            75.07,
            76.11
          ],
          "cvar20_pct_ci95": [
            66.32,
            65.38,
            67.06
          ],
          "p20_pct": 70.0,
          "mean_tours": 5.69,
          "disp_raw_eb_pts": [
            21.92,
            16.55
          ],
          "gap_3j_6j_pts": 1.55,
          "by_n_surv_pct": {
            "3J": 79.3,
            "4J": 73.13,
            "5J": 75.71,
            "6J": 77.75
          },
          "by_n_cvar20_pct": {
            "3J": 67.83,
            "4J": 62.14,
            "5J": 67.14,
            "6J": 69.56
          },
          "endings_nature_pct": {
            "eveil": 49.24,
            "sommeil": 42.79,
            "tour_8": 7.97
          },
          "endings_turn_pct": {
            "T5": 56.24,
            "T6": 26.65,
            "T7": 9.14,
            "T8": 7.97
          },
          "worst_3_assises": [
            [
              "N4-MRIO",
              63.25
            ],
            [
              "N4-HEIR",
              65.0
            ],
            [
              "N4-HOEI",
              65.5
            ]
          ],
          "4j_with_I_surv_cvar": [
            71.61,
            60.71
          ],
          "4j_no_I_surv_cvar": [
            76.18,
            67.0
          ],
          "with_R_surv_cvar": [
            76.3,
            66.54
          ],
          "without_R_surv_cvar": [
            75.27,
            65.34
          ],
          "gap_noR_minus_R_pts": -1.03,
          "depot_ed_all_R_noR": [
            2.65,
            2.73,
            2.3
          ],
          "ratissage_routes_ed": [
            18.27,
            1.88
          ],
          "sommeil_on1_H_E_on2_pct": [
            12.17,
            17.0,
            7.33,
            59.23
          ],
          "HEI_surv_t8_pct": [
            83.0,
            100.0
          ],
          "rb_act1_ed_t8": [
            [
              5.16,
              1.85
            ],
            [
              4.47,
              3.22
            ],
            [
              3.35,
              4.88
            ]
          ],
          "cuts_act1_act2ed_act2t8": [
            12.13,
            0.88,
            1.48
          ],
          "repousse_ed": {
            "rec_orph_trees": [
              0.801,
              0.106,
              1.41
            ],
            "g_r_m": [
              0.478,
              0.124,
              0.199
            ],
            "t5_t8": [
              0.401,
              0.199,
              0.058,
              0.143
            ]
          },
          "ops_and_ratio": [
            484.4,
            2.61
          ],
          "focus_tiles_ed": {
            "G2": 0.62,
            "G3": 0.88,
            "G4": 2.52,
            "G6": 1.97,
            "G7": 2.77,
            "G9": 2.78,
            "G10": 3.91,
            "G11": 2.23,
            "G12": 1.36,
            "G13": 3.66,
            "G14": 2.83,
            "R8": 6.92,
            "M1": 2.48,
            "M2": 4.2,
            "M3": 2.73,
            "M4": 2.83,
            "M5": 2.48
          }
        },
        "turn8_b2": {
          "surv_cvar_p20_pct": [
            82.56,
            71.89,
            76.67
          ],
          "delta_t8_minus_ed_ci95": [
            6.45,
            6.15,
            6.75
          ],
          "net_trees_delta": 3.17,
          "continued": {
            "n_pct": [
              1813,
              92.03
            ],
            "ed_t8_delta_pct": [
              76.16,
              83.17,
              7.01
            ],
            "net_trees": 3.44
          },
          "outcomes_gain_same_lose_pct": [
            85.23,
            12.44,
            2.34
          ],
          "disp_raw_eb_pts": [
            23.5,
            19.06
          ],
          "gap_3j_6j_pts": 0.98,
          "by_n_surv_pct": {
            "3J": 85.55,
            "4J": 79.12,
            "5J": 82.2,
            "6J": 84.57
          },
          "with_R_vs_noR_pct": [
            82.89,
            81.14
          ],
          "repousse_t8": {
            "rec_orph_trees": [
              3.285,
              0.457,
              5.19
            ],
            "t5_t8": [
              0.401,
              0.477,
              0.869,
              1.538
            ]
          },
          "dynamics_8t": {
            "ratissage_pct_t1": [
              20.1,
              3.17
            ],
            "routes": 1.95,
            "depot": 2.733,
            "sabotages_rev": 11.68,
            "pieges_accalmie": 2.5,
            "mach_act": 20.95,
            "void_and_blank_pct": [
              2.34,
              20.6
            ],
            "ops_t8": 686.3
          },
          "focus_tiles_t8": {
            "G2": 0.95,
            "G3": 0.82,
            "G4": 2.98,
            "G6": 2.46,
            "G7": 3.34,
            "G9": 4.45,
            "G10": 5.5,
            "G11": 3.31,
            "G12": 2.11,
            "G13": 5.58,
            "G14": 3.85,
            "R8": 8.16,
            "M1": 4.16,
            "M2": 6.37,
            "M3": 5.19,
            "M4": 4.7,
            "M5": 4.31
          },
          "waiting_recyclers": {
            "G4": [
              0.59,
              0.72,
              63.3
            ],
            "G7": [
              1.22,
              1.48,
              44.1
            ],
            "G11": [
              1.42,
              2.14,
              67.4
            ],
            "M4": [
              0.81,
              1.72,
              40.0
            ]
          }
        },
        "bots_ed_t8_pct": {
          "B0": [
            58.67,
            59.18
          ],
          "B1": [
            65.75,
            64.85
          ],
          "B2": [
            76.11,
            82.56
          ],
          "B2_OPEN": [
            79.33,
            83.8
          ],
          "B3": [
            80.9,
            86.05
          ]
        },
        "b3_minus_b2_crn": {
          "ed_ci95": [
            5.16,
            4.52,
            5.8
          ],
          "t8_ci95": [
            3.66,
            3.03,
            4.29
          ],
          "by_n": {
            "3J": 6.58,
            "4J": 5.92,
            "5J": 4.64,
            "6J": 4.75
          },
          "shift_t8_pts": 8.53,
          "delta_rep_ed": 0.34
        }
      },
      "P5_12223__CHARGE_SYSTEMATIC": {
        "label": "1-2-2-2-3 · Charge syst. + Bleus",
        "edited_b2": {
          "surv_act1_final_pct": [
            73.99,
            75.99
          ],
          "cvar20_pct_ci95": [
            66.33,
            65.53,
            67.06
          ],
          "p20_pct": 70.0,
          "mean_tours": 5.55,
          "disp_raw_eb_pts": [
            20.33,
            15.65
          ],
          "gap_3j_6j_pts": 0.62,
          "by_n_surv_pct": {
            "3J": 78.58,
            "4J": 72.62,
            "5J": 75.74,
            "6J": 77.96
          },
          "by_n_cvar20_pct": {
            "3J": 65.92,
            "4J": 61.97,
            "5J": 67.25,
            "6J": 70.53
          },
          "endings_nature_pct": {
            "eveil": 44.26,
            "sommeil": 48.43,
            "tour_8": 7.31
          },
          "endings_turn_pct": {
            "T5": 66.14,
            "T6": 19.7,
            "T7": 6.85,
            "T8": 7.31
          },
          "worst_3_assises": [
            [
              "N4-HEIR",
              65.0
            ],
            [
              "N4-MRIO",
              66.0
            ],
            [
              "N4-HMOI",
              66.5
            ]
          ],
          "4j_with_I_surv_cvar": [
            71.29,
            60.5
          ],
          "4j_no_I_surv_cvar": [
            75.28,
            65.58
          ],
          "with_R_surv_cvar": [
            76.22,
            66.82
          ],
          "without_R_surv_cvar": [
            75.02,
            64.18
          ],
          "gap_noR_minus_R_pts": -1.2,
          "depot_ed_all_R_noR": [
            2.87,
            2.93,
            2.59
          ],
          "ratissage_routes_ed": [
            12.18,
            1.99
          ],
          "sommeil_on1_H_E_on2_pct": [
            14.33,
            18.0,
            10.67,
            66.77
          ],
          "HEI_surv_t8_pct": [
            81.67,
            90.0
          ],
          "rb_act1_ed_t8": [
            [
              7.4,
              2.28
            ],
            [
              6.64,
              3.94
            ],
            [
              5.25,
              6.34
            ]
          ],
          "cuts_act1_act2ed_act2t8": [
            12.64,
            0.65,
            1.16
          ],
          "repousse_ed": {
            "rec_orph_trees": [
              0.964,
              0.135,
              1.67
            ],
            "g_r_m": [
              0.587,
              0.115,
              0.262
            ],
            "t5_t8": [
              0.625,
              0.175,
              0.033,
              0.131
            ]
          },
          "ops_and_ratio": [
            479.4,
            2.65
          ],
          "focus_tiles_ed": {
            "G2": 0.64,
            "G3": 0.64,
            "G4": 2.5,
            "G6": 1.67,
            "G7": 2.73,
            "G9": 3.06,
            "G10": 3.67,
            "G11": 2.28,
            "G12": 1.3,
            "G13": 3.77,
            "G14": 3.03,
            "R8": 6.59,
            "M1": 2.52,
            "M2": 4.5,
            "M3": 2.95,
            "M4": 2.94,
            "M5": 2.7
          }
        },
        "turn8_b2": {
          "surv_cvar_p20_pct": [
            83.02,
            72.86,
            78.0
          ],
          "delta_t8_minus_ed_ci95": [
            7.03,
            6.69,
            7.37
          ],
          "net_trees_delta": 3.44,
          "continued": {
            "n_pct": [
              1826,
              92.69
            ],
            "ed_t8_delta_pct": [
              75.99,
              83.58,
              7.59
            ],
            "net_trees": 3.71
          },
          "outcomes_gain_same_lose_pct": [
            86.75,
            11.83,
            1.42
          ],
          "disp_raw_eb_pts": [
            22.17,
            18.45
          ],
          "gap_3j_6j_pts": 0.02,
          "by_n_surv_pct": {
            "3J": 85.13,
            "4J": 79.57,
            "5J": 82.86,
            "6J": 85.11
          },
          "with_R_vs_noR_pct": [
            83.28,
            81.9
          ],
          "repousse_t8": {
            "rec_orph_trees": [
              3.645,
              0.443,
              5.62
            ],
            "t5_t8": [
              0.625,
              0.619,
              0.881,
              1.519
            ]
          },
          "dynamics_8t": {
            "ratissage_pct_t1": [
              16.7,
              3.06
            ],
            "routes": 2.17,
            "depot": 2.882,
            "sabotages_rev": 12.45,
            "pieges_accalmie": 2.79,
            "mach_act": 18.75,
            "void_and_blank_pct": [
              2.26,
              21.69
            ],
            "ops_t8": 691.0
          },
          "focus_tiles_t8": {
            "G2": 0.91,
            "G3": 0.76,
            "G4": 2.85,
            "G6": 1.99,
            "G7": 3.38,
            "G9": 4.37,
            "G10": 5.62,
            "G11": 3.46,
            "G12": 2.16,
            "G13": 5.9,
            "G14": 4.07,
            "R8": 7.88,
            "M1": 4.21,
            "M2": 6.72,
            "M3": 5.45,
            "M4": 4.75,
            "M5": 4.5
          },
          "waiting_recyclers": {
            "G4": [
              0.52,
              0.62,
              58.9
            ],
            "G7": [
              1.2,
              1.41,
              44.0
            ],
            "G11": [
              1.5,
              2.41,
              72.2
            ],
            "M4": [
              0.89,
              1.7,
              41.9
            ]
          }
        },
        "bots_ed_t8_pct": {
          "B0": [
            56.71,
            57.09
          ],
          "B1": [
            65.26,
            64.27
          ],
          "B2": [
            75.99,
            83.02
          ],
          "B2_OPEN": [
            77.53,
            83.73
          ],
          "B3": [
            80.66,
            85.43
          ]
        },
        "b3_minus_b2_crn": {
          "ed_ci95": [
            4.8,
            4.18,
            5.42
          ],
          "t8_ci95": [
            2.6,
            1.98,
            3.22
          ],
          "by_n": {
            "3J": 5.42,
            "4J": 6.61,
            "5J": 3.93,
            "6J": 4.28
          },
          "shift_t8_pts": 8.68,
          "delta_rep_ed": 0.37
        }
      },
      "P5_12223__CHARGE_SYSTEMATIC_PURE_ENGRAVED": {
        "label": "1-2-2-2-3 · Charge syst. + Gravé pur",
        "edited_b2": {
          "surv_act1_final_pct": [
            73.85,
            75.92
          ],
          "cvar20_pct_ci95": [
            66.17,
            65.32,
            66.95
          ],
          "p20_pct": 70.0,
          "mean_tours": 5.58,
          "disp_raw_eb_pts": [
            20.92,
            16.47
          ],
          "gap_3j_6j_pts": 0.62,
          "by_n_surv_pct": {
            "3J": 78.67,
            "4J": 72.41,
            "5J": 75.58,
            "6J": 78.05
          },
          "by_n_cvar20_pct": {
            "3J": 65.83,
            "4J": 61.42,
            "5J": 67.22,
            "6J": 70.51
          },
          "endings_nature_pct": {
            "eveil": 42.54,
            "sommeil": 48.93,
            "tour_8": 8.53
          },
          "endings_turn_pct": {
            "T5": 65.74,
            "T6": 18.73,
            "T7": 7.01,
            "T8": 8.53
          },
          "worst_3_assises": [
            [
              "N4-HEIR",
              64.75
            ],
            [
              "N4-MRIO",
              65.5
            ],
            [
              "N4-HMOI",
              66.0
            ]
          ],
          "4j_with_I_surv_cvar": [
            70.73,
            59.88
          ],
          "4j_no_I_surv_cvar": [
            75.75,
            65.92
          ],
          "with_R_surv_cvar": [
            76.17,
            66.65
          ],
          "without_R_surv_cvar": [
            74.83,
            64.07
          ],
          "gap_noR_minus_R_pts": -1.34,
          "depot_ed_all_R_noR": [
            2.84,
            2.9,
            2.59
          ],
          "ratissage_routes_ed": [
            11.68,
            2.03
          ],
          "sommeil_on1_H_E_on2_pct": [
            14.17,
            18.0,
            10.33,
            67.62
          ],
          "HEI_surv_t8_pct": [
            81.0,
            90.0
          ],
          "rb_act1_ed_t8": [
            [
              7.31,
              2.19
            ],
            [
              6.56,
              3.87
            ],
            [
              5.23,
              6.18
            ]
          ],
          "cuts_act1_act2ed_act2t8": [
            12.7,
            0.68,
            1.23
          ],
          "repousse_ed": {
            "rec_orph_trees": [
              1.008,
              0.151,
              1.74
            ],
            "g_r_m": [
              0.598,
              0.131,
              0.279
            ],
            "t5_t8": [
              0.637,
              0.18,
              0.037,
              0.154
            ]
          },
          "ops_and_ratio": [
            481.7,
            2.64
          ],
          "focus_tiles_ed": {
            "G2": 0.55,
            "G3": 0.66,
            "G4": 2.66,
            "G6": 1.23,
            "G7": 2.83,
            "G9": 2.59,
            "G10": 3.77,
            "G11": 2.28,
            "G12": 1.3,
            "G13": 3.73,
            "G14": 3.03,
            "R8": 6.69,
            "M1": 2.45,
            "M2": 4.5,
            "M3": 2.97,
            "M4": 2.89,
            "M5": 2.61
          }
        },
        "turn8_b2": {
          "surv_cvar_p20_pct": [
            82.75,
            72.4,
            77.5
          ],
          "delta_t8_minus_ed_ci95": [
            6.83,
            6.49,
            7.17
          ],
          "net_trees_delta": 3.35,
          "continued": {
            "n_pct": [
              1802,
              91.47
            ],
            "ed_t8_delta_pct": [
              75.97,
              83.44,
              7.47
            ],
            "net_trees": 3.67
          },
          "outcomes_gain_same_lose_pct": [
            85.33,
            13.35,
            1.32
          ],
          "disp_raw_eb_pts": [
            22.92,
            19.38
          ],
          "gap_3j_6j_pts": 0.28,
          "by_n_surv_pct": {
            "3J": 84.7,
            "4J": 79.0,
            "5J": 82.69,
            "6J": 84.98
          },
          "with_R_vs_noR_pct": [
            83.08,
            81.32
          ],
          "repousse_t8": {
            "rec_orph_trees": [
              3.656,
              0.449,
              5.64
            ],
            "t5_t8": [
              0.637,
              0.625,
              0.862,
              1.532
            ]
          },
          "dynamics_8t": {
            "ratissage_pct_t1": [
              16.65,
              3.12
            ],
            "routes": 2.19,
            "depot": 2.88,
            "sabotages_rev": 12.42,
            "pieges_accalmie": 2.83,
            "mach_act": 18.54,
            "void_and_blank_pct": [
              2.19,
              21.74
            ],
            "ops_t8": 691.5
          },
          "focus_tiles_t8": {
            "G2": 0.84,
            "G3": 0.74,
            "G4": 2.94,
            "G6": 1.69,
            "G7": 3.52,
            "G9": 3.98,
            "G10": 5.67,
            "G11": 3.46,
            "G12": 2.2,
            "G13": 5.88,
            "G14": 4.08,
            "R8": 7.78,
            "M1": 4.13,
            "M2": 6.72,
            "M3": 5.44,
            "M4": 4.74,
            "M5": 4.43
          },
          "waiting_recyclers": {
            "G4": [
              0.53,
              0.64,
              61.8
            ],
            "G7": [
              1.25,
              1.48,
              44.2
            ],
            "G11": [
              1.61,
              2.47,
              76.3
            ],
            "M4": [
              0.91,
              1.81,
              43.3
            ]
          }
        },
        "bots_ed_t8_pct": {
          "B0": [
            55.72,
            56.0
          ],
          "B1": [
            64.72,
            63.7
          ],
          "B2": [
            75.92,
            82.75
          ],
          "B2_OPEN": [
            77.25,
            83.35
          ],
          "B3": [
            80.26,
            85.41
          ]
        },
        "b3_minus_b2_crn": {
          "ed_ci95": [
            4.46,
            3.79,
            5.13
          ],
          "t8_ci95": [
            3.01,
            2.43,
            3.59
          ],
          "by_n": {
            "3J": 5.5,
            "4J": 6.33,
            "5J": 4.04,
            "6J": 3.22
          },
          "shift_t8_pts": 7.97,
          "delta_rep_ed": 0.41
        }
      }
    },
    "ockham_b2_flagged": {
      "internal": [
        "oiseau_choix_jeton_1_1"
      ],
      "tile_effects": [
        "G11_PICK_DEF",
        "G13_DEPOT_OR_PARCEL",
        "G1_CROC_RAY",
        "G3_MOVE_DEF",
        "G7_DUEL_MOVE",
        "G7_GUARD_ROUTE",
        "M1_FLIP_DUEL",
        "M3_MOVE_NID",
        "M4_RELEVER_DEF",
        "R4_POUSSEE_OR_REMONTEE",
        "R6_DISCARD_ETOUFFE",
        "R8_ECAILLE_OR_ALTER"
      ],
      "total_flagged": 13
    }
  },
  "remarkable_traces": {
    "schema_version": "human_trace_1.0",
    "path": "docs/traces/traces_campagne_v7_2_double_horizon.jsonl",
    "n_games": 15,
    "n_decisions": 1086,
    "bascule_cases": [
      {
        "category": "sextuple_crn_1_p5_12233__charge_v7_0",
        "bot": "B2",
        "variant_id": "P5_12233__CHARGE_V7_0",
        "assise_key": "N4-MRIO",
        "rep_id": 437,
        "edited_cause": "TOUR_8_ATTEINT",
        "edited_tour": 8,
        "edited_pct": 56.82,
        "turn8_pct": 56.82,
        "delta_trees": 0,
        "delta_pct_pts": 0.0,
        "recalls_ed_to_t8": [
          2,
          2
        ]
      },
      {
        "category": "sextuple_crn_2_p5_12233__charge_systematic",
        "bot": "B2",
        "variant_id": "P5_12233__CHARGE_SYSTEMATIC",
        "assise_key": "N4-MRIO",
        "rep_id": 437,
        "edited_cause": "REVEIL_GARDIENS",
        "edited_tour": 6,
        "edited_pct": 59.09,
        "turn8_pct": 68.18,
        "delta_trees": 4,
        "delta_pct_pts": 9.09,
        "recalls_ed_to_t8": [
          1,
          4
        ]
      },
      {
        "category": "sextuple_crn_3_p5_12233__charge_systematic_pure_engraved",
        "bot": "B2",
        "variant_id": "P5_12233__CHARGE_SYSTEMATIC_PURE_ENGRAVED",
        "assise_key": "N4-MRIO",
        "rep_id": 437,
        "edited_cause": "REVEIL_GARDIENS",
        "edited_tour": 6,
        "edited_pct": 59.09,
        "turn8_pct": 68.18,
        "delta_trees": 4,
        "delta_pct_pts": 9.09,
        "recalls_ed_to_t8": [
          1,
          4
        ]
      },
      {
        "category": "sextuple_crn_4_p5_12223__charge_v7_0",
        "bot": "B2",
        "variant_id": "P5_12223__CHARGE_V7_0",
        "assise_key": "N4-MRIO",
        "rep_id": 437,
        "edited_cause": "TOUR_8_ATTEINT",
        "edited_tour": 8,
        "edited_pct": 62.5,
        "turn8_pct": 62.5,
        "delta_trees": 0,
        "delta_pct_pts": 0.0,
        "recalls_ed_to_t8": [
          3,
          3
        ]
      },
      {
        "category": "sextuple_crn_5_p5_12223__charge_systematic",
        "bot": "B2",
        "variant_id": "P5_12223__CHARGE_SYSTEMATIC",
        "assise_key": "N4-MRIO",
        "rep_id": 437,
        "edited_cause": "TOUR_8_ATTEINT",
        "edited_tour": 8,
        "edited_pct": 67.5,
        "turn8_pct": 67.5,
        "delta_trees": 0,
        "delta_pct_pts": 0.0,
        "recalls_ed_to_t8": [
          4,
          4
        ]
      },
      {
        "category": "sextuple_crn_6_p5_12223__charge_systematic_pure_engraved",
        "bot": "B2",
        "variant_id": "P5_12223__CHARGE_SYSTEMATIC_PURE_ENGRAVED",
        "assise_key": "N4-MRIO",
        "rep_id": 437,
        "edited_cause": "TOUR_8_ATTEINT",
        "edited_tour": 8,
        "edited_pct": 67.5,
        "turn8_pct": 67.5,
        "delta_trees": 0,
        "delta_pct_pts": 0.0,
        "recalls_ed_to_t8": [
          4,
          4
        ]
      },
      {
        "category": "repousse_payante_decisive_sous_paravent",
        "bot": "B2",
        "variant_id": "P5_12233__CHARGE_SYSTEMATIC",
        "assise_key": "N6-HEIRMO",
        "rep_id": 209,
        "edited_cause": "REVEIL_GARDIENS",
        "edited_tour": 7,
        "edited_pct": 72.73,
        "turn8_pct": 77.27,
        "delta_trees": 3,
        "delta_pct_pts": 4.55,
        "recalls_ed_to_t8": [
          4,
          8
        ]
      },
      {
        "category": "bascule_gain_repousse_post_cloture_record",
        "bot": "B2",
        "variant_id": "P5_12233__CHARGE_SYSTEMATIC",
        "assise_key": "N3-EMI",
        "rep_id": 121,
        "edited_cause": "REVEIL_GARDIENS",
        "edited_tour": 5,
        "edited_pct": 63.64,
        "turn8_pct": 87.88,
        "delta_trees": 8,
        "delta_pct_pts": 24.24,
        "recalls_ed_to_t8": [
          0,
          4
        ]
      },
      {
        "category": "charge_systematique_erosion_acte2_record",
        "bot": "B2",
        "variant_id": "P5_12233__CHARGE_SYSTEMATIC",
        "assise_key": "N4-HRMO",
        "rep_id": 201,
        "edited_cause": "REVE_RANG_1",
        "edited_tour": 5,
        "edited_pct": 81.82,
        "turn8_pct": 65.91,
        "delta_trees": -7,
        "delta_pct_pts": -15.91,
        "recalls_ed_to_t8": [
          2,
          4
        ]
      },
      {
        "category": "zoom_sans_reptiles_depot_plein_regime",
        "bot": "B2",
        "variant_id": "P5_12233__CHARGE_SYSTEMATIC",
        "assise_key": "N4-HMOI",
        "rep_id": 240,
        "edited_cause": "REVEIL_GARDIENS",
        "edited_tour": 7,
        "edited_pct": 75.0,
        "turn8_pct": 77.27,
        "delta_trees": 1,
        "delta_pct_pts": 2.27,
        "recalls_ed_to_t8": [
          1,
          2
        ]
      },
      {
        "category": "zoom_avec_reptiles_synergie_bleus_boiuna",
        "bot": "B2",
        "variant_id": "P5_12233__CHARGE_SYSTEMATIC",
        "assise_key": "N4-HERI",
        "rep_id": 121,
        "edited_cause": "REVEIL_GARDIENS",
        "edited_tour": 5,
        "edited_pct": 59.09,
        "turn8_pct": 68.18,
        "delta_trees": 4,
        "delta_pct_pts": 9.09,
        "recalls_ed_to_t8": [
          0,
          2
        ]
      },
      {
        "category": "duo_4j_insectes_12233_charge_sys",
        "bot": "B2",
        "variant_id": "P5_12233__CHARGE_SYSTEMATIC",
        "assise_key": "N4-HMIO",
        "rep_id": 254,
        "edited_cause": "REVEIL_GARDIENS",
        "edited_tour": 7,
        "edited_pct": 61.36,
        "turn8_pct": 68.18,
        "delta_trees": 3,
        "delta_pct_pts": 6.82,
        "recalls_ed_to_t8": [
          1,
          3
        ]
      },
      {
        "category": "duo_4j_insectes_12223_charge_sys",
        "bot": "B2",
        "variant_id": "P5_12223__CHARGE_SYSTEMATIC",
        "assise_key": "N4-HMIO",
        "rep_id": 254,
        "edited_cause": "TOUR_8_ATTEINT",
        "edited_tour": 8,
        "edited_pct": 82.5,
        "turn8_pct": 82.5,
        "delta_trees": 0,
        "delta_pct_pts": 0.0,
        "recalls_ed_to_t8": [
          5,
          5
        ]
      },
      {
        "category": "duo_crn_b2_temoin_face_a_b3",
        "bot": "B2",
        "variant_id": "P5_12233__CHARGE_SYSTEMATIC",
        "assise_key": "N4-EMIO",
        "rep_id": 370,
        "edited_cause": "REVE_RANG_1",
        "edited_tour": 6,
        "edited_pct": 79.55,
        "turn8_pct": 81.82,
        "delta_trees": 1,
        "delta_pct_pts": 2.27,
        "recalls_ed_to_t8": [
          0,
          1
        ]
      },
      {
        "category": "duo_crn_b3_maitrise_acte1_sans_temporisation",
        "bot": "B3",
        "variant_id": "P5_12233__CHARGE_SYSTEMATIC",
        "assise_key": "N4-EMIO",
        "rep_id": 370,
        "edited_cause": "REVEIL_GARDIENS",
        "edited_tour": 5,
        "edited_pct": 84.09,
        "turn8_pct": 90.91,
        "delta_trees": 3,
        "delta_pct_pts": 6.82,
        "recalls_ed_to_t8": [
          0,
          2
        ]
      }
    ]
  }
}
```
