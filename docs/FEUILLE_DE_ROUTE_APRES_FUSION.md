# Feuille de route

La grande campagne est jouée : elle a rendu ses résultats le 24 décembre, et le registre, construit pendant qu’elle tournait, les a reçus sans rien rejouer. L’entretien des bots avance à côté, et tout se rejoint à la première évolution du jeu.

```mermaid
flowchart TD
    E0["0. Réception de la fusion"] --> E1["1. Grande campagne<br/>jouée le 24 déc."]
    E0 --> E2["2. Registre des mesures<br/>pendant ce temps"]
    E0 --> E5["5. Contrôle et journal des bots"]
    E1 --> I["Import dans le registre<br/>sans rien rejouer"]
    E2 --> I
    E2 --> E3["3. Catalogue et six verbes"]
    I --> QJ["Questions de jeu<br/>par l'auteur"]
    E3 --> E4["4. Essais avec les trois IA"]
    QJ --> E6["6. Première évolution du jeu<br/>l'auteur choisit la règle, le guide donne la marche"]
    E4 --> E6
    E5 --> E6
    E6 --> E7["7. Bilan"]
```

Les étapes sont ordonnées, pas datées : on passe à la suivante quand le critère est rempli.

## Avancement au 24 décembre 2026

Les lettres renvoient aux exigences du [cahier des charges](CAHIER_DES_CHARGES_APRES_FUSION.md). Tout ce qui est « fait » est sur la branche `apres-fusion`, en attente de relecture.

| Exigences | État |
| --- | --- |
| A1 à A7, A9 : registre des mesures | Fait. Branche `registre` : les 36 tirs passés y sont (1 726 mesures), un tir d'essai y a déposé ses fiches tout seul |
| A8 : import de la campagne | Fait le 24 déc. : 102 mesures de la campagne et 517 des onze mesures du labo jouées avec elle, toutes « à jour ». Le registre compte 2 351 mesures, dont 631 à jour |
| B1 à B4 : catalogue des questions | Fait : `docs/CATALOGUE_DES_QUESTIONS.md`, `labo.py catalogue` ; un test joue les douze commandes |
| B5, B6 : lecture des résultats | Fait : `docs/LECTURE_DES_RESULTATS.md`, `labo.py consulter --detail` ; un test refuse une rubrique non expliquée |
| C1 à C4 : interface commune | Fait : six verbes, constats de vingt lignes au plus, code de rejeu vérifié d'un Python à l'autre |
| C5 : accès des trois IA | À vérifier par les essais en conversation (étape 4) |
| D1 à D4 : contrôle des bots, journal, angles morts | Fait : `labo.py controle`, `docs/CONTROLE_DES_BOTS.md`, `docs/JOURNAL_DES_BOTS.md`, `docs/ANGLES_MORTS_DES_BOTS.md` |
| D5, D6 : deux familles, deux IA | Règles écrites ; à vérifier au premier recodage d'un bot |
| E1 à E4 : changement de règle | Au premier changement de règle. Le rapport « ce qui a bougé » (E4) reste à construire |

Deux défauts d'instruments ont été trouvés en chemin. Ils sont notés dans `docs/ANGLES_MORTS_DES_BOTS.md` et restent à corriger : la correction périme les mesures de l'instrument touché, c'est donc à faire avant la prochaine série de mesures, pas au milieu.

## Les étapes

### 0. Réception de la fusion

- **Fait le 24 décembre :** contrôles au vert, 649 parties témoins identiques, commandes `comparer`, `etude`, `rejouer` et `usages` essayées sur `main`.
- **Reste :**
  - ranger ces trois documents dans `docs/`, à côté de `docs/METHODE_LABO.md`, qui garde le détail des commandes (les questions d’essai n’y vont pas) ;
  - corriger les renvois à l’ancienne branche dans `docs/BANC_COMMUN.md`, `docs/PLAN_LABO_MESURE.md`, `docs/REGLES_RC5_MOTEUR.md` et `scripts/banc.py` ;
  - fermer la demande de fusion nº 1, devenue sans objet.
- **Fini quand** les trois IA lisent les mêmes documents et qu’aucun ne renvoie à une ancienne branche.
- **Auteur :** relit les trois documents et dit ce qui ne convient pas.

### 1. Grande campagne (jouée le 24 décembre)

- **État :** jouée sur la machine virtuelle le 24 décembre, en version complète (`full`), sur le commit `9ece71d` de `main` : 66 754 parties de campagne et onze mesures du labo, sans échec. Protocole proposé par Antigravity : `docs/RAPPORT_FUSION_RC5.md`, section 8.
- **Résultats :** dans `main`, dossier `data/digests/pre_tir/` (rapport lisible : `pre_tir_9ece71d_full.md`).
- **Import :** fait. L’import a vérifié tout seul que les fichiers viennent bien de `main` ; leurs 619 mesures sont « à jour ». `labo.py consulter MOT` les rend en premier.
- **Contrôle des bots sur le banc de la campagne :** feu vert sur les quatre épreuves (`labo.py controle`).
- **Fini quand** le rapport sépare ce que les deux familles de bots confirment de ce qui dépend du bot : à vérifier à la lecture du rapport.
- **Auteur :** les questions de jeu s’ouvrent maintenant, quand tu le décides ; ton intention sur le cœur est notée dans `docs/PLAN_LABO_MESURE.md`.

### 2. Registre des mesures (A)

- **Pendant la campagne :** construire les fiches, les trois empreintes, les trois états et `consulter`, puis importer les 36 tirs déjà joués.
- **À l’arrivée de la campagne :** importer son fichier, sans rien rejouer.
- **Fini quand** A1 à A9 sont reçues.
- **Auteur :** rien à faire.

### 3. Catalogue, lecture des résultats et interface (B, C)

- **Contenu :** la liste des questions, la page qui explique chaque fichier de résultats, les six verbes, un code de rejeu valable partout.
- **Fini quand** B1 à B6 et C1 à C4 sont reçues.
- **Auteur :** relit la liste des questions et ajoute celles qui lui manquent.

### 4. Essais en conversation

- **Contenu :** six questions d’essai, posées à Claude, ChatGPT et Gemini. L’auteur garde les questions et les réponses attendues hors du dépôt : une IA qui les lirait avant fausserait l’essai.
- **Fini quand** les trois IA passent les six questions, ou que l’on sait ce qui bloque chacune (C5).
- **Auteur :** pose les questions et juge les réponses.

### 5. Contrôle et journal des bots (D)

- **Contenu :** la commande `controle`, ses seuils, le journal des essais, la liste des angles morts.
- **Fini quand** D1 à D6 sont reçues. À terminer avant tout changement de règle.
- **Auteur :** rien à faire.

### 6. Première évolution du jeu (E)

- **Contenu :** la première règle que l’auteur décide de changer suit la marche du guide, de l’option éteinte au rapport « ce qui a bougé ».
- **Fini quand** E1 à E4 sont reçues sur ce cas réel.
- **Auteur :** choisit la règle, puis l’adopte ou non au vu de la mesure.

### 7. Bilan

- **Contenu :** les délais constatés, ce que chaque IA a mal fait, les seuils à corriger. Si de vraies parties ont été notées d’ici là, voir à quel bot elles ressemblent.
- **À trancher :** un service distant, seulement si l’attente d’un tir a vraiment gêné.

## Qui fait quoi

Décidé par l’auteur le 24 décembre : Claude construit tout l’outillage des étapes 0, 2, 3 et 5. ChatGPT, Antigravity ou les deux relisent avant la fusion dans `main`.

Le recodage des bots reste à répartir au premier changement de règle. L’exigence D5 demande deux IA différentes pour les deux familles.

## Décisions de l’auteur

| Sujet | Décision | État |
| --- | --- | --- |
| Ordre des travaux | La campagne d’abord, le registre pendant qu’elle tourne | Décidé le 24 décembre |
| Qui construit | Claude construit, les autres IA relisent | Décidé le 24 décembre |
| Liberté des IA | Elles consultent et explorent sans demander, annoncent une confirmation, demandent l’accord pour un calcul long | Règle par défaut, à revoir après les essais |
| Qui recode les bots | Deux IA différentes pour les deux familles | À décider au premier changement de règle |

Si tu joues de vraies parties d’ici le bilan, note pour chacune les Peuples dans l’ordre de la table, la difficulté, le tour de fin et les arbres sauvés. Le simulateur sait déjà les comparer à ses bots.
