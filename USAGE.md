# Mode d'emploi — `amazonia-sim-lab`

## 1. Environnement
- 100 % bibliothèque standard Python (`dependencies = []`), compatible **CPython 3.12+** (Sandbox) et **PyPy 3.11** (VM de campagne).
- Aucun appel réseau ni SDK LLM.

## 2. Portique de validation & Tests (`7/7` portes)
```bash
uv run pytest -q
uv run python verify_lot.py
```

Parties témoins (649 parties de référence : 591 `moteur` et 58 `bots`) : vérification seule, ou mise à jour volontaire de la référence.
```bash
uv run python scripts/temoins.py
uv run python scripts/temoins.py --update
```

## 3. Labo de mesure (`scripts/labo.py`) et pré-tir (`scripts/pre_tir.py`)
Deux échelles complémentaires coexistent sous la même interface `scripts/labo.py` :
- **La loupe (`etude` / `rejouer`)** : essais courts et ciblés avec cache sous `.tmp_runs/studies/`, détail d'une paire (`--case`), comparaison à un CSV anonyme de parties humaines (`--tables`), et rejeu déterministe sans cache via l'identifiant `sr2.<empreinte>...` (alias directs de `scripts/run_campagne_v1_0_rc1.py --study` / `--replay`).
```bash
uv run python scripts/labo.py etude confirmation --circle N4-MROH --difficulty NORMAL --bot B3_PRUDENT --pairs 4
uv run python scripts/labo.py etude progression --pairs 4 --case 1
uv run python scripts/labo.py rejouer sr2.<empreinte>... --case 1
```
- **La balance (`comparer`, `tuile`, `examen`, `epreuve`, `banc`, `chance`, `synergies`, `apport`, `enjeux`, `usages`, `causes`)** : compare une variante au jeu de référence sur les mêmes tables et les mêmes tirages, et rend un constat de quelques lignes : écart en arbres, intervalle à 95 %, verdict. Budget local plafonné à 180 s (`--vm` sur la VM) ; le premier regard de 24 paires par cellule est toujours joué.
```bash
uv run python scripts/labo.py options
uv run python scripts/labo.py comparer --variante forbid_infiltrer=true --question "L'Infiltration sert-elle ?"
uv run python scripts/labo.py comparer --variante 'repousse_symbols=[1,1,1]' --robuste --budget-s 180
uv run python scripts/labo.py tuile "#17"
uv run python scripts/labo.py examen --bots B3_ATTENTIF
```
`chance` dit d'où vient la variance du score (pioche, dés, composition de la table) et ce qu'elle laisse voir du niveau des joueurs (`uv run python scripts/labo.py chance --bots B2_FAMILIAL,B3_ATTENTIF`, 40 s). `synergies` mesure si deux pouvoirs valent plus, ou moins, ensemble que séparément (`uv run python scripts/labo.py synergies --paire "#02,#06"`, 15 s ; les 435 paires en tir à la demande). `apport` dit ce que la table perd quand un Peuple joue de façon neutre, et partage le gain d'une bonne équipe entre ses Peuples (`uv run python scripts/labo.py apport`, 2 min). `enjeux` dit ce que coûte de jouer au hasard chaque type de décision, puis chaque tour (`uv run python scripts/labo.py enjeux`, 80 s). `usages` dit où vont les poses et ce que perd la table quand le bot est privé d'un usage (`uv run python scripts/labo.py usages --usages construction,entraide,tambour`, 15 s ; les dix-huit privations en 50 s). `causes` dit où passent les arbres (par cause, par rang, par tour, cœurs tombés) et ce que devient chaque machine piochée, pour plusieurs niveaux ou pour une variante de règle (`uv run python scripts/labo.py causes --bots B3_ATTENTIF --variante forbid_infiltrer=true`, 25 s). `epreuve` mesure, position par position, ce que rapporte chaque première pose et si le bot choisit la bonne (`uv run python scripts/labo.py epreuve --candidats B3_ATTENTIF --positions 24`). `examen` passe les 30 tuiles en revue : part des parties où le bot la bâtit, et valeur de son pouvoir (38 s pour B3 ; B4 en tir à la demande, 10 min).
Sur la VM (PyPy), le plafond se lève avec `--vm` : `pypy3 scripts/labo.py comparer --variante forbid_infiltrer=true --robuste --vm --budget-s 1800 --max-paires 3072 --workers 8`.

Le pré-tir joue toutes les mesures de la branche en une commande et écrit un rapport Markdown et un rapport JSON : la campagne d'origine, le banc commun, l'état des lieux des 30 tuiles, la convention d'appariement, vingt réglages du jeu un par un, la part de la chance, les synergies, l'apport de chaque Peuple, l'enjeu des décisions, l'usage des pions, la cause des défaites et l'épreuve de la première pose.

```bash
uv run python scripts/pre_tir.py --smoke                      # une minute, partout : vérifie que tout tourne
pypy3 scripts/pre_tir.py --agile --vm --workers 8             # répétition, sur la VM de campagne
pypy3 scripts/pre_tir.py --full --vm --workers 8 --reprendre  # tir complet ; reprend les étapes déjà jouées
```
Sans VM, le pré-tir se joue en tir à la demande (accords de l'auteur des 23 et 24 déc. 2026) : `uv run python scripts/tir.py demander pre-tir-repetition -- pretir --taille agile` pour la répétition ; pour le tir complet, plusieurs tirs lancés en même temps avec `pretir --taille full --etapes …`, puis `uv run python scripts/pre_tir.py --assembler tir-a,tir-b,… --etiquette NOM` réunit leurs résultats en un rapport. Une étape qui échoue n'arrête pas les suivantes : elle est signalée en tête du rapport et se rejoue avec `--reprendre`.

Sans la VM, un **tir à la demande** fait jouer la commande par GitHub Actions sous PyPy (dépôt public : gratuit, 4 cœurs, 5 h 50 au plus). Le tir vit sur une branche `tir/NOM`, où le résultat est versé :
```bash
uv run python scripts/tir.py demander examen-b4 -- examen --bots B4_EXPERT --paires 96 --budget-s 3000
uv run python scripts/tir.py lire examen-b4
```
Sans terminal, le même tir se lance depuis le site de GitHub en créant le fichier `tirs/demande.json` sur une nouvelle branche `tir/NOM` (pas à pas dans `docs/METHODE_LABO.md`). Le bouton « Run workflow » de l'onglet Actions est disponible une fois `tir.yml` présent sur `main`.

`--robuste` rejoue la question avec deux familles de bots et trois valeurs d'une fin anticipée. Méthode complète et lecture des verdicts : `docs/METHODE_LABO.md`.

### Banc commun aux branches
Mêmes mesures et mêmes parties sur n'importe quelle branche, pour comparer deux versions des bots (`docs/BANC_COMMUN.md`) :
```bash
python3 scripts/banc.py tirer --taille essai
python3 scripts/banc.py comparer banc_A.json banc_B.json
```

## 4. Campagne pré-v1.0 `v1.0-rc5` — Dossiers S3/S4/S5 (`scripts/run_campagne_v1_0_rc1.py`)
En Sandbox (fumée rapide `< 5 s`, sortie isolée sous `.tmp_runs/s5_smoke/digest_v1_0_rc5_pre_v1_smoke.json`), puis validation structurelle :
```bash
uv run python scripts/run_campagne_v1_0_rc1.py --smoke --workers 2
uv run python scripts/valider_pretir.py smoke .tmp_runs/s5_smoke/digest_v1_0_rc5_pre_v1_smoke.json --workers 2
```

Sur `amazonia-vm` sous PyPy 3.11 (rapport brut JSON sous `data/digests/`) :
```bash
./scripts/run_campagne_v1_0_rc1_vm.sh --agile --workers 8
./scripts/run_campagne_v1_0_rc1_vm.sh --full --workers 8
```

## 5. Profils de bots disponibles
- `B0_UNIFORME`, `B1_DEBUTANT`, `B2_FAMILIAL` : niveaux d'entrée et planchers de compétence.
- `B3_PRUDENT` : bot attentif historique (avant recalage, valeur de forêt élevée) conservé comme repère de sensibilité.
- `B3_ATTENTIF` : bot attentif recalé (29/30 tuiles bâties, dégrossissage rapide).
- `B4_EXPERT`, `B5_QUASI_OPTIMAL` : bots de recherche fidèles (sans les retouches B4/B5 écartées lors de la fusion).
- `B3_SANS_APPARIEMENT`, `B4_SANS_APPARIEMENT` : mêmes profils sans la convention d'appariement tacite en construction à deux.
