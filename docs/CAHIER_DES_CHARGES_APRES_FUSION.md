# Cahier des charges : chantiers d’après fusion

24 décembre 2026 · principes validés par l'auteur le même jour

Le simulateur fusionné doit rendre deux services : répondre par une mesure à une question de conception, depuis une conversation avec n’importe quelle IA, et rester juste à chaque nouvelle version du jeu. Ce cahier dit ce qu’il faut construire pour cela et comment vérifier que c’est fait. Les mots techniques sont expliqués en bas de page.

L’ordre des travaux et l’avancement sont dans la [feuille de route](FEUILLE_DE_ROUTE_APRES_FUSION.md), le mode d’emploi dans le [guide méthodologique](GUIDE_METHODOLOGIQUE.md).

## Point de départ

La fusion est dans `main` depuis le 24 décembre 2026 (commit `9ece71d`). Les contrôles automatiques sont au vert et les 649 parties témoins, rejouées le même jour, sont identiques.

Six verbes suffisent à dire ce qu’une IA attend du simulateur. Cinq existent déjà, au moins en partie.

| Verbe | Dans `main` aujourd’hui | Ce qui manque |
| --- | --- | --- |
| **Consulter** un résultat déjà mesuré | Rien : les résultats sont dispersés entre 7 fichiers JSON et 36 branches de tir | Tout |
| **Explorer** une idée | `etude` : 13 études, une seule table, 32 paires au plus, 4 secondes | Rien d’indispensable |
| **Comparer** deux règles | `comparer` et dix instruments spécialisés | Savoir lequel choisir sans connaître l’outil |
| **Rejouer** une mesure à l’identique | `rejouer`, pour les études seulement | Un code valable d’une IA à l’autre : il est refusé dès que la version de Python diffère |
| **Approfondir** par un calcul long | `tir.py demander`, gratuit sur GitHub | Une trace durable du résultat |
| **Suivre** un calcul en cours | `tir.py lire` | Rien d’indispensable |

Le banc commun mesure déjà de quoi surveiller les bots : leur force, les tuiles qu’ils bâtissent, leur première pose. Il lui manque des seuils d’alerte, et un journal de ce qui a été essayé.

## Comment une question trouve sa réponse

Le simulateur calcule, le registre se souvient, l’IA interprète.

```mermaid
flowchart TD
    Q["Tu poses une question"] --> R["L'IA consulte le registre<br/>commun aux trois IA"]
    R -- "déjà mesuré et à jour : aucun calcul" --> A["L'IA te répond<br/>résultat, marge, réserve, version du jeu"]
    R -- "sinon" --> C["Le simulateur calcule<br/>quelques secondes sur place, ou un tir sur GitHub"]
    C --> F["Le tir dépose sa fiche<br/>l'IA suivante la trouvera"]
    F --> A
    F -.-> R
```

Une IA qui a accès au dépôt sait déjà lancer un calcul. Sans registre, elle repart de zéro à chaque conversation et ignore ce que les deux autres ont mesuré.

Exemple : « Que vaut le Rêve de la Guerrière ? » La campagne le mesure toutes tables réunies : l’IA lit la fiche. « Et à trois joueurs ? » La campagne ne le dit pas : l’IA lance une mesure, quelques secondes.

## Principes

1. **Un changement de règle périme tous les résultats.** On ne cherche pas à deviner lesquels tiennent encore : rendre les Rêves plus chers changerait la valeur des Gardiens sans toucher à leurs règles.
2. **On garde les questions et les méthodes.** Les réponses se remesurent.
3. **Le code calcule et consigne, l’IA interprète.** Aucune conclusion rédigée par une IA n’entre dans le registre.
4. **L’IA répond à la question posée.** Elle n’ouvre pas de chantier de règle.
5. **`main` fait référence.** Toute mesure porte la version du jeu, celle des bots et celle de l’outil.
6. **Rien de payant, rien à héberger.**

L’auteur a validé ces principes le 24 décembre 2026.

## Hors périmètre

- Toute modification d’une règle du jeu.
- Un service distant, une base de données, une nouvelle machine de calcul.
- Une version empaquetée du simulateur : cloner le dépôt suffit, il n’a aucune dépendance.

Les garde-fous d’`AGENTS.md` s’appliquent à tout ce qui suit.

## A. Registre des mesures

Le sommaire de toutes les mesures, tenu par le code et commun aux trois IA. Les fichiers de résultats complets restent la source ; chaque fiche y renvoie.

- **A1. Chaque calcul lancé sur GitHub laisse une fiche par mesure :** question, commande exacte, bots, graine, nombre de parties, résultat, unité, marge, verdict, date, adresse du fichier complet, et trois empreintes : le jeu, les bots, l’outil (moteur et instrument utilisé).
  - *Reçu quand* un tir d’essai apparaît dans le registre sans geste manuel.
- **A2. L’empreinte du jeu vient de son comportement, pas de ses fichiers.** Elle se tire des 591 parties témoins du moteur. La fusion en donne la preuve : plus de cent lignes ont changé dans `engine/`, l’empreinte non.
  - *Reçu quand* un remaniement sans effet la laisse intacte et qu’un changement de règle la modifie.
- **A3. L’empreinte des bots vient de leurs fichiers.** Leurs parties témoins ne voient pas tout : la fusion a retiré du bot attentif un défaut qui touchait 0,8 % des parties, et aucune de ses 12 parties témoins n’a bougé.
  - *Reçu quand* la moindre retouche d’un bot change son empreinte.
- **A4. Chaque mesure a un état**, calculé à la lecture (tableau ci-dessous).
  - *Reçu quand* l’état change tout seul après une modification du jeu, puis d’un bot.
- **A5. Rien ne se réécrit.** Les fiches d’un même calcul tiennent dans un petit fichier texte, une ligne par fiche, jamais modifié. Il vit sur une branche réservée du dépôt, hors de `main` : une mesure n’exige pas de demande de fusion.
  - *Reçu quand* deux tirs qui finissent en même temps y figurent tous les deux.
- **A6. `consulter` répond en dix lignes au plus** à partir d’un mot du jeu : « Tambour », « Au loin », « #23 ».
  - *Reçu quand* la réponse donne l’état avant le chiffre.
- **A7. Le registre évite de rejouer.** Avant de lancer un tir, l’outil regarde si la même commande y figure déjà, à jour, et rend alors ses fiches.
  - *Reçu quand* une mesure faite par une IA est retrouvée par une autre sans jouer une partie.
- **A8. Une campagne déjà jouée s’importe.** Son fichier porte son commit, sa graine et ses réglages ; il donne une centaine de fiches.
  - *Reçu quand* la campagne du 24 décembre entre au registre sans être rejouée.
- **A9. Le fichier complet est gardé avec ses fiches,** sur la même branche, pour que le registre puisse être refait. Les 36 tirs passés pèsent 1,8 Mo en tout.
  - *Reçu quand* un registre effacé puis refait redonne les mêmes fiches.

| État | Quand | Ce que l’IA peut en faire |
| --- | --- | --- |
| À jour | Même jeu, mêmes bots, même outil | La citer |
| À rejouer | Même jeu, mais bots ou outil modifiés | La rejouer d’abord |
| Historique | Le jeu a changé | Comparer deux versions, rien d’autre |

Les essais rapides faits sur place n’entrent pas au registre. Une mesure qui doit compter passe par un tir, et c’est le tir qui consigne.

## B. Catalogue des questions et lecture des résultats

Une liste des questions que l’on sait poser au jeu, chacune avec la commande qui y répond.

- **B1. Une entrée par type de question :** la question en français courant, la commande, le niveau, la durée, l’unité, comment lire le résultat, ce qu’il ne dit pas.
  - *Reçu quand* les douze questions du guide y sont.
- **B2. Chaque entrée se joue.** Un test lance chaque commande à la plus petite taille.
  - *Reçu quand* une commande cassée fait échouer les tests.
- **B3. Il dit ce que le simulateur ne sait pas mesurer :** le plaisir, la clarté, la frustration, la durée ressentie, et les façons de jouer que les bots ignorent.
  - *Reçu quand* une question de ce genre obtient « non mesurable » et la raison.
- **B4. Il n’existe qu’une fois.** Les trois IA lisent le même fichier ; la skill et les guides y renvoient.
  - *Reçu quand* aucune autre page ne recopie la liste.
- **B5. Une page explique chaque fichier de résultats :** ce que veut dire chaque rubrique, son unité, les parties qu’elle couvre. Le fichier de campagne a environ 260 rubriques ; sa légende en explique une trentaine.
  - *Reçu quand* un test refuse une rubrique absente de la page.
- **B6. `consulter` va chercher un détail** dans le fichier complet et le rend avec son unité : aucune IA n’écrit son propre script. Si le détail n’y est pas, il donne la commande qui le mesure.
  - *Reçu quand* la même demande donne le même chiffre chez les trois IA.

## C. Interface commune

Une IA qui découvre le projet doit pouvoir s’en servir en lisant une page.

- **C1. Six verbes, un seul point d’entrée** (`scripts/labo.py`) : consulter, explorer, comparer, rejouer, approfondir, suivre. Les commandes actuelles restent valables.
  - *Reçu quand* chaque verbe renvoie vers la bonne commande avec les mêmes options partout.
- **C2. Un constat tient en vingt lignes au plus** et se termine par le niveau, la réserve et le code de rejeu. Aujourd’hui, la plupart des commandes en rendent de 5 à 18 ; `examen` et `usages` en rendent 34.
  - *Reçu quand* aucune commande ne dépasse vingt lignes sans qu’on le demande.
- **C3. Un code de rejeu passe d’une IA à l’autre.** Il ne dépend ni de la version de Python, ni d’un fichier de mesure sans rapport.
  - *Reçu quand* un code produit par une IA redonne les mêmes scores chez les deux autres.
- **C4. Une exploration ne conclut jamais.** Son constat dit « piste », pas « établi » ni « négligeable ».
  - *Reçu quand* ces deux mots sont absents des sorties d’`explorer`.
- **C5. Les trois IA y ont accès,** avec un terminal, ou par GitHub seul quand elles n’en ont pas. Un tir se demande déjà sans terminal, en déposant un fichier sur GitHub.
  - *Reçu quand* les essais en conversation sont passés (étape 4 de la feuille de route).

L’exigence C4 vient d’un cas réel. « Interdire l’Infiltration », exploré sur une table et 32 paires, donne +0,7 point de forêt (de −3,8 à +5,2). Mesuré sur toutes les tables et 1 536 paires, c’est une perte de 1,9 arbre (de 1,6 à 2,2).

## D. Maintien des bots

Les bots vieillissent à chaque règle modifiée. Il faut le voir tout de suite, et savoir ce qui a déjà été essayé.

- **D1. Une seule commande, `controle`,** lit le banc commun (18 minutes sur GitHub) et rend un feu vert ou une alerte par épreuve.
  - *Reçu quand* elle donne l’alerte sur l’ancien bot attentif et le feu vert sur l’actuel.
- **D2. Les seuils d’alerte sont écrits** (tableau ci-dessous). Ils sont proposés, à revoir après le premier changement de règle.
  - *Reçu quand* changer un seuil ne demande aucune ligne de code.
- **D3. Un journal des essais,** réussis ou non : idée, changement, mesure, résultat, décision.
  - *Reçu quand* les huit essais listés dans le guide y figurent.
- **D4. Une liste des angles morts,** chacun avec la mesure qui le montre. Exemple : la Veillée des Racines. Le bot attentif ne pose presque jamais sur un sanctuaire ; le bot expert y met 1 à 2 % de ses pions.
  - *Reçu quand* chaque angle mort a sa commande et son chiffre.
- **D5. Deux familles de bots, codées par deux IA différentes.** L’ancienne version d’un bot reste jouable sous un autre nom, comme `B3_PRUDENT` aujourd’hui.
  - *Reçu quand* `comparer` oppose l’ancienne et la nouvelle version de n’importe quel bot.
- **D6. Les documents disent comment vérifier un bot, jamais comment jouer.** Sinon toutes les IA recoderont le même.
  - *Reçu quand* la relecture n’y trouve aucune consigne de stratégie.

| Épreuve | Alerte si | Aujourd’hui | Ancien bot attentif |
| --- | --- | --- | --- |
| Bot attentif moins joueur familial | Moins de 8 arbres | 13,4 | 3,4 |
| Écart entre bot attentif et bot expert | Plus de 3 arbres | 0,4 | 10,4 |
| Tuile la moins bâtie, chez celui des deux bons bots qui la bâtit le plus | Moins de 20 % des parties | 32 % | 5,5 % |
| Première pose : regret du bot attentif | Plus que celui du hasard | 0,16 contre 0,17 | 0,36 contre 0,31 |

Les quatre seuils auraient donné l’alerte sur l’ancien bot attentif, qui ne bâtissait presque jamais 14 tuiles sur 30. Le dernier est le plus fragile : sur 911 cas, l’écart avec le hasard reste dans la marge.

## E. Changement de règle

Ces exigences ne servent qu’une fois une règle décidée par l’auteur.

- **E1. Une nouvelle règle entre d’abord comme option éteinte.**
  - *Reçu quand* les 591 parties témoins du moteur n’ont pas bougé, option éteinte.
- **E2. L’ancienne règle reste jouable** jusqu’à la version suivante, pour comparer sur les mêmes tirages.
  - *Reçu quand* `comparer` joue les deux versions dans la même commande.
- **E3. La règle et les bots ne changent jamais dans le même commit.** Le guide montre pourquoi, chiffres à l’appui.
  - *Reçu quand* l’historique montre deux commits : la règle, puis les bots.
- **E4. Un rapport « ce qui a bougé »** rejoue le catalogue sur les deux versions et liste les écarts qui dépassent leur marge.
  - *Reçu quand* il est vide entre deux versions identiques, et non vide après un vrai changement.

## Réception d’ensemble

Les chantiers sont reçus quand ces cinq points sont vrais.

1. Les trois IA répondent aux six questions d’essai, au bon niveau et avec la réserve.
2. Une question déjà mesurée reçoit sa réponse sans rejouer une partie.
3. Une mesure faite par une IA est retrouvée par une autre.
4. Un vrai changement de règle a suivi la marche du guide de bout en bout.
5. Les contrôles du dépôt sont au vert et `docs/sources_v9/` n’a pas changé.

## Vocabulaire

| Mot | Sens |
| --- | --- |
| Fiche | Résumé d’une mesure : question, résultat, marge, version, adresse du fichier complet |
| Registre | L’ensemble des fiches, commun aux trois IA |
| Tir | Calcul joué gratuitement sur GitHub, à la demande d’une IA ou depuis le site |
| Paire | La même table et les mêmes tirages, joués avec et sans le changement |
| Partie témoin | Partie de référence, rejouée pour vérifier que rien n’a bougé |
| Empreinte | Code court, qui change dès que ce qu’il résume change |
| Banc commun | L’épreuve que passe toute version des bots : 394 parties par niveau, 800 positions |
| Bot attentif | `B3_ATTENTIF` : juge chaque coup avec des règles écrites, très rapide |
| Bot prudent | `B3_PRUDENT` : l’ancien bot attentif, qui bâtit peu |
| Bot expert | `B4_EXPERT` : simule la suite de la partie avant de choisir, treize fois plus lent |
| Regret | Arbres que coûte la pose choisie, comparée à la meilleure |
| Non établi | L’intervalle contient zéro : on ne peut pas conclure, ce qui ne veut pas dire « sans effet » |
