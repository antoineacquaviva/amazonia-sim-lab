# Feuille de route

La grande campagne est jouée : elle a rendu ses résultats le 24 décembre, et le registre, construit pendant qu’elle tournait, les a reçus sans rien rejouer. L’analyse de la campagne est terminée (24 décembre) : le gel est levé, les deux défauts d’instruments sont corrigés et le rapport « ce qui a bougé » est construit. L’auteur a choisi la règle de l’étape 6, « La Clairière aux Racines » : elle est mesurée, relue par une autre IA, corrigée, puis adoptée par l’auteur le 24 décembre : elle est le jeu par défaut sur la branche `regle-clairiere`. L’entretien des bots avance à côté, et tout se rejoint à la première évolution du jeu.

```mermaid
flowchart TD
    E0["0. Réception de la fusion"] --> E1["1. Grande campagne<br/>jouée le 24 déc."]
    E0 --> E2["2. Registre des mesures"]
    E0 --> E5["5. Contrôle et journal des bots"]
    E1 --> I["Import dans le registre<br/>sans rien rejouer"]
    E2 --> I
    E2 --> E3["3. Catalogue et six verbes"]
    I --> AN["1 bis. Analyse de la campagne<br/>terminée le 24 déc."]
    AN --> G["Fin du gel<br/>levé le 24 déc."]
    G --> DF["Correction des deux défauts d'instruments<br/>faite le 24 déc."]
    E3 --> RL["Relecture par une autre IA<br/>puis fusion dans main"]
    E3 --> E4["4. Essais avec les trois IA"]
    AN --> E6["6. Première évolution du jeu<br/>La Clairière aux Racines :<br/>adoptée le 24 déc."]
    DF --> E6
    RL --> E6
    E4 --> E6
    E5 --> E6
    E6 --> E7["7. Bilan"]
```

Les étapes sont ordonnées, pas datées : on passe à la suivante quand le critère est rempli.

## Où l'on en est le 27 décembre 2026

- **Les chantiers d'après fusion sont terminés.** Les étapes 0 à 7 sont faites et dans `main`. Le tableau du 24 décembre, plus bas, est gardé comme trace.
- **Étape 4, faite le 26 décembre :** Claude réussit les six questions ; ChatGPT rejouait au lieu de consulter, faute d'un registre complet. Cause corrigée : `consulter` dit d'où vient son registre, et [`REGISTRE_SANS_CLONE.md`](REGISTRE_SANS_CLONE.md) donne la marche, essayée avec succès par ChatGPT. Gemini ne peut rien lancer : il lit le fichier unique de la page « Releases ».
- **Le jeu a continué d'évoluer.** Le 26 décembre, l'auteur a gelé sur `main` un socle candidat `v1.0-rc` (commit `71a3dcf`) : la Clairière, le Dossier 2ter simplifié, le Volet 3A, le Volet 3B profil 6, le pré-choix du dé des Oiseaux (Volet 4A) et le Lexique v1.0 (Volet 4B). Détail : `AGENTS.md`, section 1, points 8 à 10.
- **Un nouveau programme, la « Phase 0 », prépare la grande campagne pré-v1.0.** Il se mène hors de cette feuille de route, sur quatre branches non fusionnées au 27 décembre : `phase0-c1-bots-clairiere`, `phase0-c2-instruments`, `phase0-c3-angles-morts` (bots retouchés, nouveaux instruments, sondes d'angles morts ; bilans dans `rapports/`) et `phase0-famille3-bots` (une troisième famille de bots).
- **Ce que le socle gelé laisse à faire avant de citer un chiffre :** aucune mesure du registre ne décrit le jeu actuel, et le contrôle des bots n'a pas de banc à jour. Le gel a changé les règles et le barème des bots dans le même commit : l'effet du second n'est pas isolé. Une seule campagne, une fois les bots de la Phase 0 arrêtés.

## Avancement au 24 décembre 2026

Les lettres renvoient aux exigences du [cahier des charges](CAHIER_DES_CHARGES_APRES_FUSION.md). Tout ce qui est « fait » est dans `main`.

| Exigences | État |
| --- | --- |
| A1 à A7, A9 : registre des mesures | Fait. Branche `registre` : les 36 tirs passés y sont (1 726 mesures), un tir d'essai y a déposé ses fiches tout seul |
| A8 : import de la campagne | Fait le 24 déc. : 102 mesures de la campagne et 517 des onze mesures du labo jouées avec elle, toutes « à jour ». Le registre compte 2 351 mesures, dont 631 à jour |
| B1 à B4 : catalogue des questions | Fait : `docs/CATALOGUE_DES_QUESTIONS.md`, `labo.py catalogue` ; un test joue les douze commandes |
| B5, B6 : lecture des résultats | Fait : `docs/LECTURE_DES_RESULTATS.md`, `labo.py consulter --detail` ; un test refuse une rubrique non expliquée. Vérifiée sur les fichiers de la campagne : toutes les rubriques sont expliquées, 14 unités mal affichées ont été corrigées |
| C1 à C4 : interface commune | Fait : six verbes, constats de vingt lignes au plus, code de rejeu vérifié d'un Python à l'autre |
| C5 : accès des trois IA | Vérifié le 26 déc. : Claude et ChatGPT consultent et mesurent ; Gemini lit seulement |
| D1 à D4 : contrôle des bots, journal, angles morts | Fait : `labo.py controle`, `docs/CONTROLE_DES_BOTS.md`, `docs/JOURNAL_DES_BOTS.md`, `docs/ANGLES_MORTS_DES_BOTS.md` |
| D5, D6 : deux familles, deux IA | Règles écrites. Pour la règle de l'étape 6, Claude a adapté les deux familles, sur décision de l'auteur. La contre-expertise par une autre IA est faite (24 décembre) : verdict « à corriger », trois défauts des bots corrigés |
| E1 à E3 : changement de règle | Reçues sur « La Clairière aux Racines » (branche `regle-clairiere`) : option éteinte et 649 parties témoins identiques (E1), jeu actuel toujours jouable (E2), règle, bots et instrument dans des commits séparés (E3) |
| E4 : rapport « ce qui a bougé » | Fait : `labo.py bouge`. Vide entre `main` et la branche corrigée (41 mesures identiques) ; non vide entre avant et après la fusion, où les bots ont changé (3 écarts dépassent leur marge sur 403) |
| Analyse de la campagne (étape 1 bis) | Terminée le 24 décembre. Rien n'a été modifié dans le dépôt, rien n'est entré au registre |

Deux défauts d'instruments ont été trouvés en chemin. Ils sont corrigés depuis la fin du gel, chacun avec son test. Aucun chiffre n'a bougé : le catalogue rejoué avant et après la correction donne 41 mesures identiques.

**Conséquence au registre.** La correction change deux instruments, donc l'empreinte de l'outil. Sur le code corrigé, 508 mesures du labo de la campagne passent « à rejouer » (raison : outil modifié) ; les 102 de la campagne, le banc et l'épreuve restent « à jour ». Le rejeu complet attendra l'étape 6, où une règle changera de toute façon le moteur : on ne rejoue qu'une fois.

## Les étapes

### 0. Réception de la fusion

- **Fait le 24 décembre :** contrôles au vert, 649 parties témoins identiques, commandes `comparer`, `etude`, `rejouer` et `usages` essayées sur `main`.
- **Fait aussi :** ces trois documents sont rangés dans `docs/` (les questions d’essai n’y sont pas) ; les renvois à l’ancienne branche sont corrigés.
- **Fait le 25 décembre :** la demande de fusion nº 1, devenue sans objet, est fermée.
- **Fini quand** les trois IA lisent les mêmes documents et qu’aucun ne renvoie à une ancienne branche.
- **Auteur :** relit les trois documents et dit ce qui ne convient pas.

### 1. Grande campagne (jouée le 24 décembre)

- **État :** jouée sur la machine virtuelle le 24 décembre, en version complète (`full`), sur le commit `9ece71d` de `main` : 66 754 parties de campagne et onze mesures du labo, sans échec. Protocole proposé par Antigravity : `docs/RAPPORT_FUSION_RC5.md`, section 8.
- **Résultats :** dans `main`, dossier `data/digests/pre_tir/` (rapport lisible : `pre_tir_9ece71d_full.md`).
- **Import :** fait. L’import a vérifié tout seul que les fichiers viennent bien de `main` ; leurs 619 mesures sont « à jour ». `labo.py consulter MOT` les rend en premier.
- **Contrôle des bots sur le banc de la campagne :** feu vert sur les quatre épreuves (`labo.py controle`).
- **Fini quand** le rapport sépare ce que les deux familles de bots confirment de ce qui dépend du bot : à vérifier à la lecture du rapport.
- **Gel :** le moteur, les bots et les instruments sont restés intouchés pendant toute l’analyse (étape 1 bis). L’auteur a levé le gel le 24 décembre, en disant l’analyse terminée. Les deux défauts d’instruments ont été corrigés aussitôt ; les corrections d’une relecture qui touchent aux instruments peuvent entrer.
- **Auteur :** rien à faire. Ton intention sur le cœur est notée dans `docs/PLAN_LABO_MESURE.md`.

### 1 bis. Analyse de la campagne

Étape ajoutée le 24 décembre par l’auteur. Elle garde un numéro à part pour ne pas décaler les étapes 2 à 7.

- **Quand :** dès que l’import est prêt. Elle n’attend ni la relecture de la branche, ni la fusion dans `main`, ni les essais de l’étape 4, ni les étapes 5 à 7.
- **Où :** dans une conversation neuve, sur la branche `apres-fusion`.
- **Pourquoi maintenant :** ce qui sert à l’analyse est construit (registre, import, page qui explique les résultats, `consulter`). Le reste ne change pas les chiffres de la campagne.
- **Nature :** une mission de conception. L’auteur y demande explicitement des propositions de règles et de tuiles. Le principe 4 du cahier des charges (« l’IA répond à la question posée, elle n’ouvre pas de chantier de règle ») reste valable pour toutes les autres conversations.
- **Limites :** l’analyse ne modifie rien dans le dépôt, et aucune de ses conclusions n’entre au registre.
- **Point de départ :** `docs/LECTURE_CAMPAGNE_9ece71d.md`, une note de faits.
- **Finie :** le 24 décembre, sur parole de l’auteur. Le gel de l’étape 1 est levé.
- **Suite :** l’auteur choisit parmi ses propositions la règle de l’étape 6. C’est le premier usage réel du registre ; il ne remplace pas les essais de l’étape 4.

### 2. Registre des mesures (A)

- **Fait pendant la campagne :** les fiches, les trois empreintes, les trois états et `consulter` ; les 36 tirs déjà joués sont importés.
- **Fait à l’arrivée de la campagne :** ses fichiers sont importés, sans rien rejouer.
- **Fini quand** A1 à A9 sont reçues : à constater par la relecture.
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

- **Contenu :** la règle que l’auteur choisit parmi les propositions de l’analyse (étape 1 bis) suit la marche du guide, de l’option éteinte au rapport « ce qui a bougé ».
- **Avant :** l’auteur a levé le gel, et les deux défauts d’instruments sont corrigés. C’est fait.
- **Règle choisie le 24 décembre :** « La Clairière aux Racines » (nouveau Cœur, nouveau Tapir, nouvelle Termitière-Cathédrale). Codée en cinq options éteintes par défaut sur la branche `regle-clairiere`.
- **Mesurée le 24 décembre :** 16 tirs, 173 184 parties, deux familles de bots, avec et sans appariement, sur deux séries de tirages. Dossier : [`ESSAI_CLAIRIERE_AUX_RACINES.md`](ESSAI_CLAIRIERE_AUX_RACINES.md).
- **Lectures du texte :** les cinq points où la règle s’écarte du jeu actuel sont confirmés par l’auteur (24 décembre), dont la fin de l’Accalmie au Tour 7 et le Bilan qui fait foi pour ranger les Mini-Tuiles.
- **Contre-expertise (24 décembre) :** une autre IA a relu le moteur, les bots et les mesures. Verdict : « à corriger ». Trois défauts des bots sont corrigés, sept tests ajoutés, et toutes les mesures sont rejouées ; les séries précédentes sont écartées.
- **Adoptée par l’auteur le 24 décembre,** sans seconde vérification. Elle est active par défaut sur la branche `regle-clairiere` ; les parties témoins sont régénérées (594 sur 649 ont changé) et le jeu v1.0-rc5 reste jouable en option. Catalogue rejoué : aucune des 41 mesures d’essai ne dépasse sa marge.
- **Campagne rejouée sur le jeu adopté (25 décembre) :** quatre tirs, douze étapes, résultats au registre. Contrôle des bots : feu vert sur les quatre épreuves. Sur 403 mesures comparées à l’ancien jeu, 3 dépassent leur marge. Note : [`LECTURE_CAMPAGNE_CLAIRIERE.md`](LECTURE_CAMPAGNE_CLAIRIERE.md).
- **Fusionnée dans `main` le 25 décembre** par Antigravity, après relecture sans point bloquant (demandes de fusion nº 4 et nº 5).
- **Outil prêt :** `labo.py bouge` donne le rapport « ce qui a bougé » ; la marche est dans le guide, sections 6 et 7.
- **Fini quand** E1 à E4 sont reçues sur ce cas réel.
- **Auteur :** choisit la règle, puis l’adopte ou non au vu de la mesure.

### 7. Bilan

- **Fait le 25 décembre :** [`BILAN_APRES_FUSION.md`](BILAN_APRES_FUSION.md). Délais constatés, erreurs de chaque IA, seuils inchangés. Un service distant n’est pas nécessaire : l’attente d’un tir n’a jamais gêné.
- **À compléter** après les essais de l’étape 4, et si de vraies parties sont notées.

## Qui fait quoi

Décidé par l’auteur le 24 décembre : Claude construit tout l’outillage des étapes 0, 2, 3 et 5. ChatGPT, Antigravity ou les deux relisent avant la fusion dans `main`. L’analyse de la campagne se mène dans une autre conversation.

Le recodage des bots reste à répartir au premier changement de règle. L’exigence D5 demande deux IA différentes pour les deux familles.

## Décisions de l’auteur

| Sujet | Décision | État |
| --- | --- | --- |
| Ordre des travaux | La campagne d’abord, le registre pendant qu’elle tourne | Décidé le 24 décembre |
| Changement de trajectoire | L’analyse de la campagne commence dès l’import, dans une conversation neuve, sans attendre la relecture, la fusion ni les essais. Avant, les questions de jeu ne s’ouvraient qu’après eux | Décidé le 24 décembre |
| Gel | Moteur, bots et instruments intouchés jusqu’à ce que l’auteur dise que l’analyse est finie | Levé le 24 décembre : analyse terminée |
| Nature de l’analyse | Mission de conception : propositions de règles et de tuiles demandées. Rien n’est modifié dans le dépôt, aucune conclusion n’entre au registre | Décidé le 24 décembre |
| Règle de l’étape 6 | « La Clairière aux Racines », avec ses arbitrages : pas de verrou avant le Tour 4, Sommeil du Patron inchangé, anciens pouvoirs du Tapir et de la Termitière supprimés | Choisie puis adoptée le 24 décembre |
| Essais de l’étape 4 | L’auteur les fait après la fusion, sur le jeu adopté | Décidé le 25 décembre |
| Retouches des bots relevées à la relecture | Avec la prochaine révision des bots ou des règles, pas avant | Décidé le 25 décembre |
| Demande de fusion nº 1 | Fermée, son contenu étant déjà dans `main` | Fait le 25 décembre |
| Dossier 2ter simplifié | Adopté, actif par défaut | Décidé le 26 décembre |
| Volet 3A : maintien des Défenseurs après tout Combat | Adopté, actif par défaut ; machine couchée abandonnée, piste 1-1-2-3-4 gardée | Décidé le 26 décembre |
| Volet 3B : remparts des trois Peuples | Profil 6 (`noyau_ins2`) adopté, actif par défaut ; recul sur Parade et double glissement écartés | Décidé le 26 décembre |
| Dossier 4 : dé des Oiseaux et Lexique v1.0 | Pré-choix du dé dès la 2e vague adopté ; un seul verbe « Oublier », états « À construire, En jeu, Enraciné » | Décidé le 26 décembre |
| Socle candidat `v1.0-rc` | Gelé sur `main` avant la grande campagne pré-v1.0 | Décidé le 26 décembre |
| Nom de version | Le jeu garde le nom « v1.0-rc5 » | Décidé le 25 décembre |
| Qui construit | Claude construit, les autres IA relisent | Décidé le 24 décembre |
| Liberté des IA | Elles consultent et explorent sans demander, annoncent une confirmation, demandent l’accord pour un calcul long | Règle par défaut, à revoir après les essais |
| Qui recode les bots | Pour la règle de l’étape 6 : Claude adapte les deux familles tout de suite, de façon générique ; contre-expertise externe avant l’adoption finale | Décidé le 24 décembre |

Si tu joues de vraies parties d’ici le bilan, note pour chacune les Peuples dans l’ordre de la table, la difficulté, le tour de fin et les arbres sauvés. Le simulateur sait déjà les comparer à ses bots.
