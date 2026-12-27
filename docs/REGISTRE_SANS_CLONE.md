# Lire le registre sans clone Git, ou quand le réseau échoue

Le guide méthodologique demande de consulter le registre avant de rejouer. Encore faut-il lire le bon : une copie ancienne ou incomplète affiche « à rejouer » là où une mesure à jour existe, et fait recalculer pour rien. Cette page dit comment s'en assurer. La procédure sans clone vient de ChatGPT (26 décembre 2026), qui s'y est heurté ; Claude l'a rejouée pas à pas, puis ChatGPT a retesté la page dans son environnement : une vingtaine de secondes et cinq appels réseau par la voie des archives.

## Dans un clone du dépôt : rien à faire

`scripts/labo.py consulter` rapatrie le registre et le dit sur sa dernière ligne :

```
Registre : révision 3426e23 du 26 déc. 2026, rafraîchi à l'instant.
```

Si la réponse commence par « ATTENTION — registre NON rafraîchi », le rapatriement a échoué : la copie locale peut être ancienne. Signale-le, puis passe à la suite. Avec `--hors-ligne`, rien n'est rapatrié : dans un clone, compare la révision affichée à celle de la branche `registre` sur GitHub.

## Sans clone, ou si Git échoue

L'IA fait la récupération elle-même. Ce sont les fichiers entiers de deux révisions qui comptent, pas l'historique.

**1. Relever les révisions.** Par le connecteur GitHub, lire pour `main` et pour `registre` : `GET /repos/antoineacquaviva/amazonia-sim-lab/commits/BRANCHE`. Retenir `sha` (le commit) et `commit.tree.sha` (l'arbre), et les placer dans `MAIN`, `REG`, `ARBRE_MAIN`, `ARBRE_REG`.

**2. Récupérer les deux copies.** Dans un répertoire temporaire vide, avec Bash, Git et Python 3.12 ou plus :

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

Si les archives sont bloquées, remplir les deux dossiers par le connecteur : lister les arbres Git récursifs aux mêmes révisions (vérifier `truncated=false`, sinon parcourir les sous-arbres) et copier **tous** les fichiers à leur chemin, en gardant les modes exécutables. Ne jamais choisir les fichiers d'après le sujet de la question. Ne pas faire passer les gros résultats par la conversation.

**3. Vérifier avant de lire un chiffre.** Les deux arbres doivent être ceux de GitHub. Le bloc crée une référence locale pour le lecteur du labo, dans la copie neuve seulement. Ne rien pousser.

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

Si l'un des deux `test` échoue, la copie est incomplète : ne lis aucun chiffre, dis ce qui manque.

**Variante légère, quand la copie se fait fichier par fichier.** `consulter` ne lit que le dossier `fiches/` du registre (environ 150 fichiers), pas `resultats/` (deux fois plus de fichiers, utiles seulement à `consulter --detail`). Copier `fiches/` seul dans `mesures/` et relever dans `ARBRE_FICHES` le `sha` de l'entrée `fiches` de l'arbre de `registre`. Dans le bloc ci-dessus, deux lignes seulement changent : le second `test` et la ligne `local_reg=`. Tout le reste est gardé tel quel, `update-ref` et `fetch` compris.

```bash
test "$(git -C mesures write-tree --prefix=fiches/)" = "$ARBRE_FICHES"
local_reg=$(git -C mesures -c user.name=Lecture -c user.email=lecture@localhost commit-tree "$(git -C mesures write-tree)" -m "Copie locale des fiches de $REG")
```

## Ce qu'on dit à l'auteur

- Dans une archive, « commit inconnu » est normal. Citer les révisions GitHub vérifiées, jamais le commit local.
- Sans clone, la révision que `consulter` affiche sur sa ligne « Registre : … » est celle du commit local créé par le bloc ci-dessus, pas celle de GitHub. Seules les empreintes vérifiées par les deux `test` font foi : la révision à citer est `$REG`.
- Avant de rejouer, vérifier que les deux branches n'ont pas avancé, et chercher aussi les synonymes du sujet.
- Ne jamais attendre un nombre fixe de mesures : le registre grossit à chaque tir.
- Si la vérification reste impossible, le dire, préciser ce qui manque, et distinguer un résultat daté d'une mesure vérifiée à jour.

## Dernier recours : le fichier publié

[`repo-context.txt`](https://github.com/antoineacquaviva/amazonia-sim-lab/releases/download/ai-context/repo-context.txt) se lit sans rien lancer. Sa deuxième partie est le registre : toutes les mesures à jour et à rejouer, et 30 mesures au plus par calcul historique. Son en-tête donne le commit et l'heure de fabrication. Il est refait à chaque fusion dans `main` et chaque nuit : les tirs du jour peuvent y manquer. Une ligne absente ne justifie donc aucun recalcul.
