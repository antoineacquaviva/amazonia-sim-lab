# Mode d'emploi — `amazonia-sim-lab`

## 1. Environnement
- 100 % bibliothèque standard Python (`dependencies = []`), compatible **CPython 3.12+** (Sandbox) et **PyPy 3.11** (VM de campagne).
- Aucun appel réseau ni SDK LLM.

## 2. Portique de validation & Tests (`7/7` portes)
```bash
uv run pytest -q
uv run python verify_lot.py
```

## 3. Campagne pré-v1.0 `v1.0-rc5` — Dossiers S3/S4/S5 (`scripts/run_campagne_v1_0_rc1.py`)
En Sandbox (fumée rapide `< 5 s`, sortie isolée sous `.tmp_runs/s5_smoke/digest_v1_0_rc5_pre_v1_smoke.json`) :
```bash
uv run python scripts/run_campagne_v1_0_rc1.py --smoke --workers 2
```

Sur `amazonia-vm` sous PyPy 3.11 (rapport brut JSON sous `data/digests/`) :
```bash
./scripts/run_campagne_v1_0_rc1_vm.sh --agile --workers 8
./scripts/run_campagne_v1_0_rc1_vm.sh --full --workers 8
```

## 4. Une question de conception dans ChatGPT

À la racine du dépôt, un essai ciblé utilise uniquement la bibliothèque standard.
Aucun abonnement ou jeton d’API supplémentaire n’est requis par les parties.

```bash
python3 scripts/run_campagne_v1_0_rc1.py --study confirmation --circle N4-MROH --bot B3 --pairs 4 --seed 100000
python3 scripts/run_campagne_v1_0_rc1.py --study tuile --circle N4-MROH --tile 21 --difficulty DIFFICILE
```

| Question | Valeur de `--study` | Variante comparée au jeu de référence |
|---|---|---|
| Que change le droit de réviser sa seconde pose ? | `confirmation` | Aucune confirmation |
| Combien vaut la possibilité d’infiltrer ? | `infiltration` | Infiltration interdite |
| Que change la possibilité du triomphe ? | `triomphe` | Triomphe désactivé |
| Que change la distinction des machines ? | `machines` | Machines indifférenciées |
| Que vaut le texte d’une tuile offerte ? | `tuile` | Support conservé avec texte neutralisé, numéro via `--tile` |

### Protocole de conseil

1. Si la question se résout par les règles, consulter la [référence rc5](docs/REFERENCE_RC5.md).
   Pour une hypothèse mesurable, dire quelle comparaison pourrait modifier le conseil.
   Conserver les règles de référence. Isoler tout arbitrage d’auteur dans un changement dédié.
2. Choisir un cercle canonique adapté, le niveau et la difficulté. Commencer avec quatre
   paires B3 à hasard commun. Le lanceur permet de 1 à 32 paires par essai court.
   L'appel identique réutilise le cache local dans `.tmp_runs/studies/`.
3. Lire uniquement la synthèse. Les écarts valent **variante moins référence**.
   `official_score_pt` mesure le score avec Repousse à l’arrêt officiel, `t7_score_pt`
   la poursuite au tour 7. Les intervalles inconnus valent `null`. Les compteurs de
   constructions, révisions et collisions sont des totaux sur les parties prolongées.
   Les pauses par tour concernent le parcours officiel. Les deux horizons peuvent différer.
4. Si nécessaire, reprendre la valeur `replay` dans `--replay IDENTIFIANT` pour recalculer
   sans lecture du cache ou ajouter `--case 2` pour rejouer uniquement la deuxième paire.
   Les identifiants incluent le protocole, les paramètres et une empreinte du moteur, des
   bots, du catalogue, des campagnes, du lanceur et du Python utilisé. Garder la révision
   Git avec l’identifiant. Le cache peut disparaître entre deux espaces de travail.
5. Pour une conclusion sensible, fixer la marge et la taille de confirmation avant
   l’essai sur des graines disjointes. Vérifier plusieurs cercles, difficultés et B4.
   Réserver B5 aux désaccords. Rapporter effet, incertitude, limites et exemple rejouable.
   Une petite expérience peut réfuter une affirmation universelle. Elle ne démontre
   pas l’équilibre global ni la qualité ressentie à table.

### Expérience pilote sur la seconde vague

Chaque ligne constitue un contraste à tirages couplés. Utiliser les mêmes graines
entre les lignes. Le dé tardif est choisi après les intentions finales. Le dé
anticipé est choisi avec la vue antérieure à la résolution de la première vague.

| `--study` | Référence | Variante |
|---|---|---|
| `confirmation` | Pose informée avec confirmation | Pose informée directe |
| `information` | Pose informée directe | Pose préparée sans voir les poses alliées |
| `information-sans-tisseur` | Pose informée directe sans texte du Tisseur | Pose préparée sans texte du Tisseur |
| `de-oiseaux` | Pose informée directe, dé tardif | Pose informée directe, dé anticipé |
| `de-oiseaux-prepare` | Pose préparée, dé tardif | Pose préparée, dé anticipé |

Une pose préparée conserve les deux vagues et les droits initiaux. Le moteur
résout seulement les propres intentions du joueur sur une copie, y compris
son éventuelle Mini-Tuile, avant de lui demander la seconde pose. Si la
place est ensuite perdue, il essaie la même tuile sans Tambour, puis les
poses dans l’ordre canonique préétabli. Le bot ne reçoit aucun nouvel appel
pour choisir ce repli. Ce traitement mesure le coût de la préparation
**avec cette convention de repli**. Le bloc P3 de campagne conserve le libellé
historique `BLIND_W2` pour cette méthode.

Essayer `N4-MOEI` pour croiser Tisseur et Oiseaux. Vérifier `tisseur_turns`,
`prepared`, `fallbacks`, `w2_revisions` et `early_dice` avant d’interpréter un
écart. Zéro occasion observée laisse la question ouverte.

### Stratégies, tuiles et comparaison aux tables

- `--study conservation` et `--study priorite-triomphe` changent l’objectif
  des bots à profil et budget identiques. `--study progression --bot B3` compare B4
  à B3. Avec `--bot B4`, il compare B5 à B4. Les profils peuvent diverger sur les
  positions et sur le coût de recherche. Aucun n’est supposé optimal.
- `--study synergie --circle N4-MROH --tile 21 --other-tile 23` joue quatre
  parties par tirage. `effects` compare deux textes neutralisés aux deux actifs.
  `interaction` calcule, pour chaque scénario, le score avec les deux textes
  moins les deux scores à texte unique plus le score des deux supports neutres.
  Les deux tuiles peuvent venir de frontières distinctes. Les taux d’exposition
  décrivent la référence prolongée à sept tours. L’effet englobe l’adaptation
  des bots, même si une tuile ne s’active pas. Les activations ne comptent pas
  toutes les occasions légales d’utiliser le pouvoir.
- Pour la calibration, ajouter `--tables .tmp_runs/tables.csv` à un essai
  dont la référence est le jeu standard. Fournir un fichier anonyme par cercle
  et difficulté. En-tête exact `profil,cercle,difficulte,tour,score`. Exemple
  fictif de ligne `rc5-reves,N4-MROH,NORMAL,7,29`. Utiliser le tour d’arrêt
  officiel et le nombre d’arbres après Repousse. Le profil suppose la rc5 avec
  accès universel aux Rêves actifs. Les tours 1 à 6 indiquent un triomphe.
  Le calcul est descriptif, sans appariement humain-bot. Un écart positif
  signifie que le bot obtient davantage. Le fichier est relu à chaque appel,
  sans conserver les observations dans le cache. Un rejeu avec comparaison
  humaine nécessite le même fichier en plus de l’identifiant.
