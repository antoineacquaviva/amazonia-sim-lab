# Guide méthodologique

Une mesure ne vaut que si l’on sait quelle question elle tranche, sur quelle version du jeu et avec quels joueurs simulés. Ce guide s’adresse aux trois IA ; l’auteur y trouve ce qu’il peut exiger d’elles.

Le détail de chaque commande et la façon de lire chaque constat sont dans `docs/METHODE_LABO.md`.

## 1. Répondre à une question de conception

1. **Reformuler** en question fermée : une référence, une variante, le plus petit écart qui compterait (1 arbre par défaut).
2. **Vérifier que le moteur sait la poser.** Sinon le dire : ajouter une règle est une décision de l’auteur, à prendre avant tout code.
3. **[Vérifier puis consulter le registre](#registre).** Mesure à jour (y compris « par équivalence déclarée ») : répondre. À rejouer : la rejouer. Historique : ne s’en servir que pour comparer deux versions. Pour creuser un point, demander le détail à `consulter`, sans écrire de script.
4. **Choisir le niveau le plus bas qui suffit** (tableau suivant).
5. **Lancer une commande et lire le constat texte,** jamais le JSON complet.
6. **Confirmer** sur des tirages neufs (une autre `--graine`) et avec les deux familles de bots avant toute conclusion qui compte.
7. **Répondre, puis s’arrêter.** Ce qu’on a remarqué en plus tient en une ligne, sans mesure ni proposition de règle. Seule exception : une mission de conception que l’auteur demande explicitement, comme l’analyse de la campagne (feuille de route, étape 1 bis).

Trois mesures au plus par question. Au-delà, dire où l’on en est et demander.

<a id="registre"></a>

### Vérifier le registre avant de conclure

À chaque nouvelle conversation, relève les derniers commits de `main` et de `registre` sur GitHub. Vérifie la version du jeu demandée (par défaut `main`). L'historique complet est inutile. C'est l'intégralité des fichiers à ces deux révisions qui compte.

Dans un clone du dépôt, depuis sa racine, remplace `MOT` par le sujet et exécute ce bloc dans un sous-shell. Vérifie que les deux identifiants affichés correspondent aux révisions attendues. Un échec de récupération, même si une ancienne copie existe, impose de passer au secours ci-dessous.

```bash
(
  set -e
  git fetch origin +refs/heads/registre:refs/remotes/origin/registre
  git rev-parse HEAD origin/registre
  uv run python scripts/labo.py consulter --hors-ligne MOT
)
```

**Sans clone ou si Git échoue.** L'IA fait la récupération elle-même. Par le connecteur GitHub, lire pour chaque branche `GET /repos/antoineacquaviva/amazonia-sim-lab/commits/BRANCHE`. Retenir `sha` (commit) et `commit.tree.sha` (arbre). Renseigner respectivement `MAIN`, `REG` et `ARBRE_MAIN`, `ARBRE_REG` dans le shell. Dans un répertoire temporaire **vide**, avec Bash, Git et Python 3.12, utiliser les archives à révisions fixes.

```bash
set -eu
url=https://github.com/antoineacquaviva/amazonia-sim-lab/archive
for dossier in jeu mesures; do
  revision=$MAIN
  if [ "$dossier" = mesures ]; then revision=$REG; fi
  mkdir "$dossier"
  curl -fsSL "$url/$revision.tar.gz" -o "$dossier.tar.gz"
  tar -xzf "$dossier.tar.gz" --strip-components=1 -C "$dossier"
done
```

Si les archives sont bloquées, remplir à la place les deux dossiers par le connecteur. Lister les arbres Git récursifs aux mêmes révisions (vérifier `truncated=false`, sinon parcourir les sous-arbres). Copier tous les fichiers à leur chemin, en conservant les modes exécutables. Inclure **tous** les fichiers de `fiches/` et `resultats/`, y compris les campagnes générales. Ne pas injecter les gros résultats dans la conversation.

Vérifier ensuite les deux arbres Git avant de lire les chiffres. Ce bloc crée une référence locale temporaire pour le lecteur du labo, uniquement dans la copie neuve. Ne rien pousser.

```bash
set -eu
for dossier in jeu mesures; do
  git -C "$dossier" init -q
  git -C "$dossier" add -f .
done
test "$(git -C jeu write-tree)" = "$ARBRE_MAIN"
test "$(git -C mesures write-tree)" = "$ARBRE_REG"
local_reg=$(git -C mesures -c user.name=Lecture -c user.email=lecture@localhost commit-tree "$ARBRE_REG" -m "Copie locale de $REG")
git -C mesures update-ref refs/heads/registre "$local_reg"
git -C jeu fetch -q ../mesures refs/heads/registre:refs/remotes/origin/registre
cd jeu
python3 scripts/labo.py consulter --hors-ligne MOT
```

Dans une archive, « commit inconnu » est normal. Citer les révisions GitHub vérifiées, jamais le commit local. Avant de rejouer, vérifier que les deux branches n'ont pas avancé et chercher aussi les synonymes du sujet. Ne jamais fixer de nombre attendu de mesures dans le temps.

**Dernier recours.** Le [sommaire publié](https://github.com/antoineacquaviva/amazonia-sim-lab/releases/download/ai-context/repo-context-5-registre.txt) indique la version du jeu et la date de génération. Il abrège les longues campagnes et peut manquer les derniers tirs. Une ligne absente ne justifie aucun recalcul. Si la vérification reste impossible, préciser ce qui manque et distinguer un résultat daté d'une mesure vérifiée à jour.

## 2. Choisir le niveau

| Niveau | Pour quoi | Commande | Durée mesurée | Accord |
| --- | --- | --- | --- | --- |
| 0. Consulter | Ce qui est déjà mesuré | `consulter` | — | Aucun |
| 1. Explorer | Comprendre un mécanisme, trouver un contre-exemple | `explorer`, ou `comparer --bots B3_ATTENTIF --max-paires 96` | 4 à 7 s | Aucun |
| 2. Confirmer | Trancher le signe et l’ordre de grandeur | `comparer --robuste --budget-s 180 --graine 2` | 2 min 35 | L’annoncer |
| 3. Approfondir | Décision importante, bot expert, paires de tuiles | `tir.py demander` | Jusqu’à 1 h 25 | Le demander |

Durées relevées sur deux cœurs, sauf le niveau 3, joué sur GitHub.

- **Au niveau 2, l’expert ne tranche pas toujours.** Le bot attentif y joue 384 paires et conclut ; l’expert, 24 à 48 seulement. Si la décision compte, passer au niveau 3.
- **Lancer un tir :** `labo.py approfondir NOM -- COMMANDE`, puis `labo.py suivre NOM`. Si la mesure est déjà au registre et à jour, aucun tir n’est lancé.
- **Économiser les jetons :** un constat fait moins de 4 000 caractères, le JSON d’un pré-tir 500 000.

## 3. Jouer assez de parties

Quatre fois plus de paires divisent la marge par deux. La même question, « que coûte l’interdiction de l’Infiltration ? », posée au bot attentif à quatre tailles :

| Paires | Écart en arbres | Intervalle à 95 % | Durée |
| --- | --- | --- | --- |
| 24 | −3,12 | de −5,12 à −1,13 | 2 s |
| 96 | −1,95 | de −3,14 à −0,75 | 7 s |
| 384 | −1,71 | de −2,31 à −1,11 | 28 s |
| 1 536 | −1,85 | de −2,15 à −1,55 | 2 min 8 |

- À 24 paires, le signe est bon mais l’effet est grossi des deux tiers.
- Le bot expert est treize fois plus lent : ses mesures longues passent par un tir.
- **Un point de forêt n’est pas un arbre.** Il vaut 0,33 arbre à 3 joueurs, 0,44 à 4, 0,55 à 5 et 0,66 à 6. Convertir avant de comparer deux chiffres.

## 4. Choisir la commande

Les questions que l’on sait poser, et la commande qui répond à chacune, sont dans une seule liste : [`docs/CATALOGUE_DES_QUESTIONS.md`](CATALOGUE_DES_QUESTIONS.md).

```bash
uv run python scripts/labo.py catalogue            # toutes les questions
uv run python scripts/labo.py catalogue tuile      # une question : commande, niveau, durée, unité, limites
uv run python scripts/labo.py options              # les réglages modifiables sans toucher au code
```

Une question de plaisir, de clarté ou de frustration n’a pas de commande : `consulter` et `catalogue` le disent, avec la raison. Sur un angle mort des bots, ils le rappellent avant tout chiffre ([`docs/ANGLES_MORTS_DES_BOTS.md`](ANGLES_MORTS_DES_BOTS.md)).

Avant de citer un chiffre tiré d’un fichier complet, vérifie son unité et son horizon : [`docs/LECTURE_DES_RESULTATS.md`](LECTURE_DES_RESULTATS.md).

## 5. Rédiger la réponse

Six lignes, dans cet ordre. Ce modèle remplace celui de `docs/METHODE_LABO.md` : il ajoute la réserve et la version, et retire les « leviers », à ne donner que si l’auteur les demande.

Exemple réel :

> **Observation.** Sans l’Infiltration, la table perd des arbres.
>
> **Preuve.** −1,9 arbre (de −2,2 à −1,6), 1 536 paires, bot attentif ; −1,9 (de −3,4 à −0,4), 96 paires, bot expert.
>
> **Ampleur.** Environ 6 % du score de la table.
>
> **Solidité.** Même sens avec les deux familles de bots. Le bot prudent y perd davantage : 4,6 arbres.
>
> **Réserve.** Ce sont des joueurs simulés ; l’intérêt du geste pour de vrais joueurs se juge sur table.
>
> **Version.** `main`, commit `9ece71d`.

## 6. Mesurer un changement de règle

La règle d’abord, les bots ensuite, dans deux commits séparés. Changer les deux à la fois donne un chiffre juste et une conclusion fausse.

Exemple joué sur 384 paires. La règle est « Infiltration interdite », les anciens joueurs sont `B3_PRUDENT`, les nouveaux `B3_ATTENTIF`.

| Ce qui change | Écart en arbres | Ce que cela mesure |
| --- | --- | --- |
| La règle seule | −4,6 (de −5,2 à −4,1) | L’effet de la règle sur des joueurs qui n’ont rien changé |
| Les joueurs seuls, sous la nouvelle règle | +11,4 (de +10,7 à +12,0) | Ce que les nouveaux joueurs rapportent |
| Les deux d’un coup | +6,7 (de +6,0 à +7,4) | La somme des deux |

Avec la dernière ligne seule, on croirait que la règle fait gagner 6,7 arbres. Elle en coûte 4,6 aux anciens joueurs et 1,9 aux nouveaux.

Les trois mesures se font avec `comparer`, en fixant la règle ou le bot des deux côtés :

```
comparer --variante REGLE=true --bots ANCIEN
comparer --reference REGLE=true --variante REGLE=true --reference-bot ANCIEN --variante-bot NOUVEAU
comparer --variante REGLE=true --reference-bot ANCIEN --variante-bot NOUVEAU
```

**Si la règle ajoute un geste, les bots peuvent l’ignorer ou mal le jouer.** Un écart nul avec un geste jamais joué ne dit rien de la règle.

1. Compter combien de fois les bots jouent le geste.
2. S’ils l’ignorent, le leur apprendre dans un commit à part.
3. Vérifier que, règle éteinte, ils jouent exactement comme avant.
4. Comparer alors règle éteinte et règle allumée, avec ces mêmes bots des deux côtés.

## 7. Après un changement de règle

1. **Écrire la règle** : une décision numérotée de l’auteur dans `docs/REGLES_RC5_MOTEUR.md`.
2. **La coder en option éteinte.** Les 591 parties témoins du moteur ne doivent pas bouger (`scripts/temoins.py`, 18 secondes).
3. **Mesurer la règle seule,** avec les deux familles de bots (section 6 si elle ajoute un geste).
4. **L’auteur l’adopte ou non.** Si non, retirer l’option et garder la mesure au registre.
5. **Si oui, la rendre active par défaut,** régénérer les témoins et expliquer l’écart. Des témoins qui ne bougent pas sont un signal : la règle n’est pas appliquée, ou aucune partie témoin ne la rencontre.
6. **Mettre à jour ce que les bots savent des règles :** la valeur des positions (`bots/valuation.py`), les réflexes (`bots/agents.py`), ce qu’un joueur peut déduire (`bots/beliefs.py`).
7. **Lancer le contrôle des bots** et recoder ce qui a décroché.
8. **Rejouer le catalogue** et lire le rapport « ce qui a bougé » : seuls les écarts qui dépassent leur marge y sont listés.

```bash
uv run python scripts/labo.py bouge --depuis COMMIT                 # en une minute : les essais du catalogue, sur COMMIT et ici
uv run python scripts/labo.py bouge --avant CALCUL --apres CALCUL   # en grand : deux calculs du registre
```

Le premier sert de garde-fou : option éteinte, il doit répondre « Rien n’a bougé ». Le second compare la campagne d’avant (`campagne-full-9ece71d`, `pre-tir-full-9ece71d`) au même calcul rejoué après la règle.

Le bot expert sert d’alerte, pas d’arbitre. Il simule la suite avec le vrai moteur, donc il suit la mécanique d’une nouvelle règle. Mais il juge les positions avec `bots/valuation.py`, comme le bot attentif : si la règle change la valeur des choses, les deux peuvent se tromper ensemble.

## 8. Recoder un bot

1. **Partir d’un défaut mesuré,** pas d’une idée.
2. **Changer une chose à la fois.**
3. **Chercher sur un jeu de tirages, confirmer sur un autre.** Une correction du bot expert valait +0,73 arbre sur les 96 parties de recherche et +0,15, non établi, sur 394 autres.
4. **Regarder ce que le bot fait de ses pions,** pas seulement son score.
5. **Ne lui donner que ce qu’un joueur voit.** Aucune entente hors des règles, aucun numéro de tuile dans son code, le même jeu quel que soit son siège.
6. **Garder l’ancienne version** sous un autre nom, le temps de comparer.
7. **Consigner l’essai,** surtout s’il échoue.
8. **Faire relire par une IA qui ne l’a pas écrit.** Elle glisse des bogues dans une copie pour voir si les tests les trouvent.

La fiche d’essai à remplir et les essais déjà faits, réussis ou non, sont dans [`docs/JOURNAL_DES_BOTS.md`](JOURNAL_DES_BOTS.md). Le contrôle à passer après chaque changement est dans [`docs/CONTROLE_DES_BOTS.md`](CONTROLE_DES_BOTS.md).

## 9. Pièges déjà rencontrés

Tous sont arrivés pendant la construction du simulateur.

| Piège | Ce qui s’est passé | La règle |
| --- | --- | --- |
| Conclure sur peu de parties | Deux pistes à +0,4 arbre sur 96 parties, presque rien sur 768 paires | Confirmer sur des tirages neufs |
| Citer le gagnant d’un dépistage | Iguane × Bivouac : −2,2 au dépistage, −1,1 à la confirmation | Ne citer que la seconde mesure |
| Lire « non établi » comme « sans effet » | Tapir × Boto : non établi, puis −0,8 sur d’autres tirages | Donner l’intervalle, pas un verdict |
| Croire un seul bot | Sans l’Infiltration : −4,6 arbres pour l’un, −1,9 pour l’autre | Deux familles de bots |
| Se fier au nom du bot | Le même `B3_ATTENTIF` valait 25,4 arbres sur une branche, 35,4 sur l’autre | Regarder l’empreinte |
| Confondre deux unités | La passe de confirmation « vaut 5,3 » sur une branche et « 1,1 » sur l’autre : des points de forêt contre des arbres, et deux bots différents | Lire l’unité et le bot avant le chiffre |
| Ne regarder que le score | Chez le bot expert, quatre cœurs perdus sur cinq tombent sans défense ; il marque autant que l’attentif | Lire aussi `usages` et `causes` |
| Suivre la mesure au lieu de la question | Une IA a poussé quatre questions de jeu quand l’auteur voulait d’abord un simulateur fusionné | Répondre, puis s’arrêter |
