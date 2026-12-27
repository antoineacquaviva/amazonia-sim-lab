# Méthode du labo : mesurer avant de conseiller

> Mode d'emploi commun à toutes les IA (Claude, ChatGPT, Gemini, …) et aux humains. Il ne suppose aucun outil propre à une IA : un terminal à la racine du dépôt suffit.

Le dépôt `antoineacquaviva/amazonia-sim-lab` contient un labo qui compare deux variantes du jeu sur les mêmes tables et les mêmes tirages. Une question coûte une commande et quelques lignes de constat. Ne raisonne pas à vide quand le labo peut répondre, et ne relis pas le moteur pour deviner un chiffre qu'il peut mesurer.

## Avant la première mesure

1. Travaille dans un clone de `antoineacquaviva/amazonia-sim-lab` (branche `main`). Le labo n'utilise que la bibliothèque standard : `uv run python …` ou `python3 …` conviennent tous deux.
2. Lis `docs/REGLES_RC5_MOTEUR.md` : c'est ce que joue réellement le moteur, avec ses écarts au livret et les décisions de l'auteur. N'ouvre `engine/` que si la fiche ne suffit pas.
3. `uv run python scripts/labo.py options` liste ce qui est réglable sans toucher au code.

## Avant de mesurer : consulter

Le registre garde toutes les mesures déjà faites, par toutes les IA, avec leur version du jeu. Commence par lui :

```bash
uv run python scripts/labo.py consulter Tambour      # ce qui est déjà mesuré, l'état d'abord
uv run python scripts/labo.py catalogue              # les questions que l'on sait poser, et leur commande
```

Une mesure « à jour » se cite. « À rejouer » : les bots ou l'outil ont changé, rejoue-la. « Historique » : le jeu a changé. La marche complète, le choix du niveau et le modèle de réponse sont dans `docs/GUIDE_METHODOLOGIQUE.md` ; le sens et l'unité de chaque rubrique d'un fichier, dans `docs/LECTURE_DES_RESULTATS.md`.

## La méthode en cinq temps

1. **Formuler.** Une question fermée, une référence, une variante, et le plus petit écart qui compterait pour l'auteur (par défaut 1 arbre sur 33 à 66).
2. **Vérifier que c'est mesurable.** La variante s'écrit-elle avec les options ? Sinon, dis-le : ajouter une règle au moteur est une décision d'auteur, à lui demander avant tout code.
3. **Dégrossir.** Une commande courte avec `--bots B3_ATTENTIF` (environ 30 parties par seconde et par cœur) donne le signe en quelques secondes.
4. **Confirmer.** `--robuste --budget-s 180` rejoue la question avec deux familles de bots et trois valeurs d'une fin anticipée.
5. **Conclure** par un constat en cinq champs (plus bas), puis seulement le conseil.

## Commandes

Deux échelles sont réunies sous `scripts/labo.py` :
- **La loupe** (`etude` / `rejouer`, alias de `scripts/run_campagne_v1_0_rc1.py --study` / `--replay`) : études rapides et ciblées avec cache sous `.tmp_runs/studies/`, détail d'une paire (`--case`), comparaison à un CSV anonyme de parties humaines (`--tables`), et rejeu déterministe sans cache par jeton `sr2.<empreinte>...` :
  ```bash
  uv run python scripts/labo.py etude confirmation --circle N4-MROH --difficulty NORMAL --bot B3_PRUDENT --pairs 4
  uv run python scripts/labo.py rejouer sr2.<empreinte>... --case 1
  ```
- **La balance** (`comparer`, `tuile`, `examen`, `epreuve`, `banc`, `chance`, `synergies`, `apport`, `enjeux`, `usages`, `causes`, plus `pretir`) :

```bash
# Une règle : la variante contre le jeu de référence
uv run python scripts/labo.py comparer --variante forbid_infiltrer=true --question "L'Infiltration sert-elle ?"

# Plusieurs réglages, valeurs au format JSON
uv run python scripts/labo.py comparer --variante 'repousse_symbols=[1,1,1]' 'dotation_pieges_poses=2' --robuste --budget-s 180

# Deux variantes entre elles, sur un seul niveau de difficulté
uv run python scripts/labo.py comparer --reference 'repousse_symbols=[1,1,1]' --variante 'repousse_symbols=[1,2,2]' --difficulte NORMAL

# Ce que coûte le niveau difficile (la difficulté se fixe dans les deux bras, ou dans aucun)
uv run python scripts/labo.py comparer --reference difficulty=NORMAL --variante difficulty=DIFFICILE

# Le pouvoir d'une tuile : jeu normal moins tuile neutralisée, sur les tables qui la contiennent
uv run python scripts/labo.py tuile "#17" --robuste

# État des lieux des 30 tuiles pour un bot : bâtie ou non, et valeur du pouvoir (38 s pour B3 ; B4 en tir à la demande, 10 min)
uv run python scripts/labo.py examen --bots B3_ATTENTIF

# Épreuve de la première pose : quelle pose rapporte le plus, et le bot la choisit-il ?
uv run python scripts/labo.py epreuve --candidats B3_ATTENTIF,B4_EXPERT --positions 24

# Deux niveaux de joueurs sur le même jeu
uv run python scripts/labo.py comparer --reference-bot B3_ATTENTIF --variante-bot B4_EXPERT

# Le même bot, avec et sans la convention d'appariement (qui rejoint l'ouvreur seul d'une tuile)
uv run python scripts/labo.py comparer --reference-bot B3_ATTENTIF --variante-bot B3_SANS_APPARIEMENT

# Part de la chance : d'où vient la variance du score, et ce qu'elle laisse voir du niveau des joueurs
uv run python scripts/labo.py chance --bots B2_FAMILIAL,B3_ATTENTIF
uv run python scripts/labo.py chance --bots B3_ATTENTIF --jeu forbid_infiltrer=true

# Synergies : deux pouvoirs valent-ils plus, ou moins, ensemble que séparément ?
uv run python scripts/labo.py synergies --paire "#02,#06"          # une paire, en plan 2 × 2
uv run python scripts/labo.py synergies --tuiles "#17" --confirmer 2  # toutes les paires d'une tuile

# Apport de chaque Peuple : ce que la table perd quand son siège joue de façon neutre
uv run python scripts/labo.py apport
uv run python scripts/labo.py apport --neutre B2_FAMILIAL --jeu forbid_infiltrer=true

# Enjeu des décisions : ce que coûte de jouer au hasard chaque type de décision, puis chaque tour
uv run python scripts/labo.py enjeux

# Usage des pions : où vont les poses, et ce que perd la table privée d'un usage
uv run python scripts/labo.py usages
uv run python scripts/labo.py usages --usages construction,entraide,tambour
uv run python scripts/labo.py usages --usages tambour --peuple HUMAINS

# Cause des défaites : où passent les arbres (cause, rang, tour, cœurs tombés), ce que devient chaque machine piochée
uv run python scripts/labo.py causes --bots B1_DEBUTANT,B3_ATTENTIF
uv run python scripts/labo.py causes --bots B3_ATTENTIF --variante forbid_infiltrer=true
uv run python scripts/labo.py causes --bots B3_ATTENTIF --difficulte DIFFICILE

# Présence de chaque Peuple : ce que marque une table où il siège, moins les autres
uv run python scripts/labo.py chance --bots B3_ATTENTIF --tables 160 --repliques 1
```

Réglages utiles : `--seuil` (écart qui compte), `--precision` (marge d'erreur visée, par défaut la moitié du seuil), `--bots`, `--objectifs trois`, `--difficulte NORMAL`, `--joueurs 3,4`, `--max-paires`, `--reference clairiere=false tapir_clairiere=false termitiere_clairiere=false gardiens_vague1=false tambour_appel=false oubli_case_entiere=false parade_maintien=false caiman_recul=false atele_coeur=false toucan_frein=false permutation_16_19=false guepier_sur_place=false insectes_depart_2=false oiseaux_prechoix_vague2=false` (comparer au jeu v1.0-rc5 d'origine : les quatorze options ensemble ; les listes plus courtes, pour la Clairière seule ou le jeu du 26 déc., sont dans `AGENTS.md`, section 1, point 10 ; toute autre combinaison compare à un jeu mixte, qui n'a jamais été le jeu officiel), `--avec-tuiles 07` et `--sans-tuiles 07,16` (ne garder que les tables où ces tuiles siègent, ou ne siègent pas : c'est ce qui isole une règle des cartes qui l'accompagnent). Le constat donne aussi la part des parties finies par chaque voie (Éveil, Sommeil, les deux), dans la référence puis dans la variante. Les valeurs sont au format JSON (`true`, `2`, `[1,1,2]`) ; une valeur mal typée est refusée. `--robuste` ne se combine pas avec `--bots` ni `--objectifs`.

## Budget de calcul et de jetons

- Une commande locale est plafonnée à 180 s (`--budget-s`, 120 par défaut ; le premier regard de 24 paires par cellule est toujours joué, soit environ 35 s pour `--robuste`). Au-delà, lance un tir à la demande (ci-dessous). Ne lance jamais `--agile` ni `--full` hors de la VM `amazonia-vm` : ces campagnes complètes restent à la main de l'auteur.
- Lis le constat texte. N'affiche pas `--json` et n'ouvre pas les fichiers de `data/` ou `.tmp_runs/` ; `--sortie fichier.json` garde la trace complète sans la lire.
- Une question, une commande. Si le constat est `INDETERMINE`, il donne un repère : le nombre de paires qui détecterait un écart égal au seuil quatre fois sur cinq. Décide alors entre accepter l'incertitude et passer à la VM, plutôt que de relancer à l'aveugle.
- Débits par cœur : B3 environ 30 parties par seconde, B4 2 à 3, B5 1,5 à 2.

## Tir à la demande, pour les mesures longues

GitHub joue la commande sous PyPy (4 cœurs, gratuit sur ce dépôt public, 5 h 50 au plus) et verse le résultat sur une branche `tir/NOM`. Il faut un accès en écriture au dépôt.

```bash
# Demander : NOM en minuscules, chiffres et tirets ; après « -- », une commande du labo sans --vm, --json ni --sortie
uv run python scripts/tir.py demander examen-b4 -- examen --bots B4_EXPERT --paires 96 --budget-s 3000

# Lire : le constat texte s'il est versé, sinon « pas encore de résultat » (code 3)
uv run python scripts/tir.py lire examen-b4
```

- Donne au tir un `--budget-s` à la mesure de la question : c'est lui qui borne la durée.
- Le tir part du commit courant : valide et pousse ton travail d'abord si la mesure en dépend.
- N'attends pas en boucle serrée : relis après quelques minutes, ou dis à l'auteur que le tir est parti et donne-lui le nom.
- Un tir par question. Chaque nuit, un ménage automatique (`.github/workflows/menage.yml`) supprime les branches `tir/*` de plus de 7 jours dont le résultat est au registre ; `tir.py lire NOM` retrouve alors le constat dans le registre. Une branche sans résultat au registre n'est jamais supprimée.

### Lancer un tir sans terminal, depuis le site de GitHub

1. Ouvre le dépôt sur la branche `main`.
2. « Add file » → « Create new file ». Nom du fichier : `tirs/demande.json`.
3. Contenu, une commande du labo découpée en mots :
   ```json
   {"commande": ["tuile", "#21", "--bots", "B3_ATTENTIF"]}
   ```
4. « Commit changes… » → coche « Create a new branch for this commit », nomme la branche `tir/mon-essai` (elle doit commencer par `tir/`), puis valide. GitHub propose ensuite d'ouvrir une demande de fusion : ne l'ouvre pas, ferme simplement la page.
5. Onglet « Actions » → « Tir à la demande » → le tir en cours. Une fois terminé, le constat est sur sa page de résumé, et dans `tirs/resultat.txt` sur la branche du tir.

Le bouton « Run workflow » de l'onglet Actions est disponible dès que `tir.yml` est présent sur `main`.

## Lire le constat de `epreuve`

L'épreuve prend une position et un joueur, rejoue le tirage du tour jusqu'à retrouver des « mondes » qui lui donnent la même vue, et joue chaque pose légale de 1re vague sur tous ces mondes.

- **Le regret est donné entre deux bornes.** La meilleure pose n'est pas connue, elle est estimée. Choisie sur une moitié des mondes et mesurée sur l'autre, elle est un peu sous-estimée : c'est le plancher du regret. Choisie et mesurée sur tous les mondes, elle est flattée : c'est le plafond. La vérité est entre les deux. L'écart entre deux bots est sans biais dans les deux cas.
- **L'avantage d'une tuile** est donné de même, du plancher au plafond. « Souvent la meilleure pose » demande que même le plancher soit positif ; « rarement » que même le plafond soit négatif.
- **Les cas retenus ne sont pas un échantillon neutre.** Un siège n'est gardé que si sa vue se retrouve assez souvent : un tiers des sièges environ, presque aucun aux tours où deux événements publics ou plus se produisent, peu aux grandes tables. La dernière ligne du constat donne le compte par taille de table.
- Hors VM, la suite des parties ne peut pas être jouée par un bot à recherche : une seule position dépasse le plafond de temps.

## Lire le constat de `chance`

Sur chaque table (un cercle de Peuples et une difficulté), 4 pioches et 4 lancers de dés sont croisés, et chaque rencontre est jouée deux fois avec des graines de bot différentes. Le constat donne, par niveau de joueurs :

- **La chance, à table fixée** : de combien le score s'écarte d'une partie à l'autre, en points de forêt (score en % des arbres du départ) et en arbres par taille de table. Elle se partage entre la pioche seule, les dés seuls et la rencontre des deux (les dés ne pèsent que selon la machine piochée).
- **Le bruit propre au bot** : ce qui change quand on rejoue exactement le même tirage. Ce n'est pas de la chance du jeu ; il est nul pour B3, fort pour B1 et B2, qui jouent avec une part de hasard.
- **Entre tables** : le score par taille et par difficulté, et l'écart entre compositions à taille et difficulté égales, une fois retiré ce que le tirage seul y met.
- **Entre niveaux** (dans l'ordre donné à `--bots`, du plus faible au plus fort) : l'écart en points et en arbres, rapporté à la chance d'une partie ; la part des parties où l'équipe la plus forte fait mieux, jouées séparément ou sur le même tirage ; le nombre de parties par équipe pour voir l'écart quatre fois sur cinq.
- **La part de chance sur l'échelle** : variance due au tirage, rapportée à la somme tirage + niveau. Elle dépend des niveaux choisis : donne toujours l'échelle avec le chiffre.

- **La présence d'un Peuple** : score des tables où il siège moins celui des autres, à taille et difficulté égales (de 3 à 5 joueurs). C'est un contraste entre Peuples, pas une valeur absolue : les six écarts se compensent à peu près. Il demande beaucoup de tables (`--tables 160 --repliques 1`).

Les intervalles viennent d'un rééchantillonnage des tables, corrigé pour les petits plans. Ils couvrent la vraie valeur 94 à 96 fois sur 100 pour les moyennes et les écarts entre niveaux ; pour l'écart-type de la chance et pour les chiffres d'une seule taille de table, compte 9 fois sur 10 en dessous de 48 tables.

`--jeu CLE=VALEUR …` mesure une variante de règle ; pour comparer deux variantes, lance deux commandes avec la même graine. `--tables` va jusqu'à 160 ; les 16 premières sont toujours jouées, et un plan de plus de 64 parties par table est refusé hors VM. B4 demande un tir à la demande.

## Lire le constat de `synergies`

L'indice d'une paire est le score avec les deux pouvoirs, moins chacun seul, plus aucun des deux, sur tirages identiques. Positif : synergie. Négatif : redondance (l'un fait en partie le travail de l'autre).

- `--paire "#A,#B"` mesure une paire en plan 2 × 2 dans le jeu complet : une vingtaine de secondes pour ±1 arbre avec B3.
- Sans `--paire`, la commande dépiste : dans chaque bloc (une table, un tirage) elle joue le jeu complet, chaque tuile éteinte, chaque paire éteinte et tous les pouvoirs éteints. Les 435 paires demandent un tir à la demande (`--blocs 1728 --budget-s 3000`, environ 90 000 parties) ; en local, `--tuiles "#17"` limite la mesure aux paires d'une tuile.
- Le dépistage tient le taux de fausses découvertes à 10 %, puis rejoue les paires les plus fortes sur des tirages neufs (`--confirmer`). Ne retiens que ce que la seconde mesure confirme : les candidats d'un dépistage sont toujours choisis en partie par chance.
- La ligne « Tous les pouvoirs d'une table » compare ce que valent tous les pouvoirs ensemble et ce qu'ils coûtent retirés un par un. Un écart négatif dit que les pouvoirs se remplacent : quand l'un manque, les pions vont ailleurs.

## Lire le constat de `apport`

Dans chaque bloc, toutes les équipes mixtes sont jouées sur le même tirage : chaque Peuple est tenu par le bot fort (`--fort`, B3 par défaut) ou par le bot neutre (`--neutre`, B1 par défaut).

- **Apport de son jeu** : valeur de Shapley, en arbres. La somme des apports d'une table est exactement l'écart entre l'équipe toute forte et l'équipe toute neutre.
- **Poids** : 1 = la part équitable (le gain de la table divisé par le nombre de joueurs). Au-dessus, le Peuple porte la table ; nettement en dessous, bien ou mal le jouer change peu.
- **Pouvoirs de ses tuiles** : jeu complet moins jeu où les tuiles qu'il gouverne sont éteintes, toute l'équipe jouant fort.
- **Arbres debout sur son rayon** : sur 11, en fin de partie, toute l'équipe jouant fort.

L'apport dépend des deux bots. Avant de conclure sur un Peuple, rejoue avec un autre bot neutre (`--neutre B2_FAMILIAL`, `--neutre B0_UNIFORME`) : ne retiens que ce qui tient dans les trois cas. La dernière ligne (bien jouer à deux) change de signe avec le bot neutre : ne la lis pas comme une mesure de coopération.

## Lire les constats de `enjeux` et de `causes`

`enjeux` rejoue chaque partie en remplaçant un type de décision par un coup légal tiré au hasard, pour toute la table et toute la partie, puis toutes les décisions d'un seul tour. La perte dit où la partie se joue ; elle s'écrit sans signe (14.05 arbres perdus). La perte d'un tour se lit parmi les parties qui atteignent ce tour, avec leur part entre parenthèses : une partie finie plus tôt n'y perd rien par construction. « Décisions réelles » compte les décisions où il y avait au moins deux choix ; « perte par décision » divise l'une par l'autre et suppose que les pertes s'ajoutent : c'est un ordre de grandeur.

`causes` tient trois comptabilités exactes, à la fin officielle de la partie : sur 100 arbres au départ (debout, repoussés au Décompte, restés souches, retirés par une Percée, retirés par une Coupe rase), sur 100 machines piochées (parée, piégée, altérée, étouffée, captive, Percée, Coupe rase), et la géographie des pertes (bois retiré par la Coupe rase au cœur, par celle devant Le Patron, par le Bulldozer, par l'Abatteuse ; par rang, du bord au cœur ; par tour ; part des cœurs tombés ; défense présente au moment de la Percée). Chaque ligne des deux premières somme à 100. Les écarts entre bras sont mesurés partie par partie ; ne sont listés, du plus grand au plus petit et quatorze au plus, que ceux dont l'intervalle exclut zéro et qui passent le contrôle des fausses découvertes (10 % par contraste).

« Sans aucune défense » et « à un point de défense près » comptent les pions présents sur la parcelle percée. Ils ne disent pas si la Percée était évitable. Avec `--variante`, c'est l'outil qui répond à « par où cette règle gagne-t-elle ou perd-elle ses arbres ? ».

Un écart sur une issue n'est pas une cause à lui seul : une bonne équipe pare moins, parce qu'elle étouffe plus de machines avant l'Assaut.

## Lire le constat de `usages`

`usages` répond à « à quoi servent les pions, et que vaut chaque usage ? ». Il donne d'abord la répartition des poses de la partie de base : lieux de la 1re vague, de la 2e vague, gestes d'Accalmie, pour la table et par Peuple. Puis une ligne par privation : la même partie rejouée par le même bot privé d'un usage (ses coups sont retirés de sa liste avant qu'il choisisse).

- **La perte** est en arbres au score officiel, positive si l'usage sert. C'est la valeur de l'usage face au meilleur autre usage des mêmes pions : un usage peut être très joué et ne rien valoir, si un autre le remplace.
- **Tuiles bâties** et **fins anticipées** disent où vont les pions libérés.
- Pour le Tambour, le Duel et les Pièges, une seconde valeur est donnée sur les seules tables où siège le Peuple concerné.
- `--usages a,b` choisit les privations (liste : `construction`, `chantier_gardien`, `chantier_reve`, `chantier_nid`, `seulement_gardiens`, `seulement_reves`, `seulement_nids`, `entraide`, `renfort_chez_soi`, `tuiles_v1`, `reve`, `gardien`, `sanctuaire`, `tambour`, `duel`, `enracinement`, `infiltration`, `piege`). `--peuple HUMAINS` ne prive que ce Peuple, sur les tables où il siège.

Trois précautions. Une privation n'est pas une variante de règle : les autres joueurs simulés ne savent pas que le coup est retiré. La valeur mesurée est celle que le bot tire de l'usage : s'il le joue mal, elle est sous-estimée ; confirme avec un second bot avant de conclure. Les privations ne s'ajoutent pas. Le bot attentif tient en 50 secondes (192 blocs) ; le bot expert demande un tir à la demande.

Pour les synergies, garde en tête que le dépistage et la confirmation ne pèsent pas les tailles de table de la même façon (le dépistage pèse davantage les grandes tables) : un écart entre les deux peut venir de là.

## Lire le constat

Chaque ligne est une cellule (un bot, une valeur de fin anticipée) : écart en arbres au score officiel, intervalle à 95 %, score de la référence, part de fins anticipées, nombre de paires, verdict, puis entre parenthèses ce qui a arrêté la mesure (`PRECISION_ATTEINTE`, `AUCUNE_DIFFERENCE`, `PLAFOND_DE_PAIRES`, `BUDGET_DE_TEMPS`). Les tables à 3, 4, 5 et 6 joueurs pèsent chacune un quart.

| Verdict | Sens |
| --- | --- |
| `IDENTIQUE` | Aucune différence observée (scores et état final) sur les paires jouées. Le constat donne la part maximale de parties qui pourraient changer : un effet rare reste possible. |
| `NEGLIGEABLE` | L'effet est plus petit que le seuil, de façon établie. |
| `EFFET_POSITIF`, `EFFET_NEGATIF` | L'intervalle à 95 % exclut zéro. Arrêté par `BUDGET_DE_TEMPS`, le signe est acquis mais l'ampleur reste large. |
| `INDETERMINE` | Pas assez de parties. Ce n'est pas une absence d'effet. |
| `NON_MESURABLE` | Le bot ne bâtit presque jamais la tuile : l'écart ne dit rien d'elle. |

Robustesse : `ROBUSTE` (toutes les cellules concluent pareil, deux familles de bots), `A_CONFIRMER`, `DEPEND_DU_BOT_OU_DE_L_OBJECTIF` (effet ici, rien là, ou signes opposés : dis lesquelles), `RIEN_D_ETABLI`.

## Le constat rendu à l'auteur

1. **Observation** : ce qui change, en une phrase.
2. **Preuve chiffrée** : écart, intervalle, nombre de paires, bots.
3. **Ampleur en arbres**, rapportée au score de référence.
4. **Robustesse** : le verdict, et les cellules qui s'en écartent.
5. **Leviers** : ce que l'auteur peut régler, avec la mesure suivante à faire.

Sépare toujours ce qui est mesuré de ce qui est ton avis.

## Limites à rappeler

- Le labo dit ce que des bots font d'une règle, pas ce que feront des joueurs. Il ne mesure ni le plaisir ni la clarté.
- Depuis son recalage (23 déc. 2026), B3 (`B3_ATTENTIF`) bâtit 29 tuiles sur 30 et fait jeu égal avec B4 : c'est un bon bot de dégrossissage.
- L'ancien réglage prudent avant recalage reste disponible sous le nom `B3_PRUDENT` (valeur de forêt plus élevée, moins de constructions) pour mesurer la sensibilité à l'appétit de construction (`--bots B3_PRUDENT` ou `scripts/labo.py etude ... --bot B3_PRUDENT`).
- Pour bâtir à deux, les bots appliquent une convention commune : le joueur libre le mieux placé rejoint celui qui a ouvert seul une tuile. Ce n'est pas une règle du jeu, et le jeu doit se suffire sans discussion (décision 14 de l'auteur). L'auteur a choisi de la garder et de mesurer les deux : rejoue une conclusion importante avec `B3_SANS_APPARIEMENT` et `B4_SANS_APPARIEMENT` (réglages `--bots` ou `--reference-bot` / `--variante-bot`). Sans elle, le bot attentif marque autant et le bot expert nettement moins (chiffres dans `docs/PLAN_LABO_MESURE.md`).
- Les cellules d'une commande jouent les mêmes tables et les mêmes tirages, et les deux familles de bots partagent une partie de leur évaluation : six cellules d'accord ne sont pas six preuves.
- Sous des Tactiques ou une piste modifiées, les bots gardent des réflexes écrits pour le jeu par défaut.
- Un écart de moins d'un arbre demande en général la VM.
- Avancement du chantier et défauts connus : `docs/PLAN_LABO_MESURE.md`.
