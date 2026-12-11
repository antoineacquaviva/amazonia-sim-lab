---
trigger: always_on
description: "Mission temporaire de nettoyage v9 seulement ; prime sur GEMINI.md jusqu'à la phase 7"
---

# Mission en cours : nettoyage « v9 seulement » d'amazonia-sim-lab

Règle temporaire. Tant qu'elle existe, elle prime sur GEMINI.md et sur toute autre consigne du dépôt. Elle est supprimée en phase 7.

## Objectif fixé par l'auteur
1. Retirer toute référence et tout reliquat des versions du jeu antérieures à la v9 (v5.x à v8.1).
2. Supprimer toutes les données issues de simulations faites sur ces versions.
3. Supprimer définitivement le Doc Studio publié par GitHub Pages (dossier docs/ de main) et tout ce qui ne sert qu'à le produire. Le site devient docs/index.html, avec deux onglets vides : « Livret de règles » et « Explorateur de tuiles ».
Définitivement : aucun dossier archive/, aucun tag ni branche de sauvegarde, aucune copie _old, aucun zip.

## Phases (une conversation par phase ; ne fais que la phase demandée)
0 garde-fous · 1 données < v9 · 2 page · 3 fichiers < v9 · 4 code multi-versions → v9 seul · 5 noms et sorties hérités · 6 docs, règles, skills, CI · 7 fusion et publication · 8 purge de l'historique (facultative)

## Ce qui reste, sans changer de comportement
- Le simulateur v9 en preset V9_0 : engine/, bots/, campaigns/, run_campaign.py, verify_lot.py et les scripts v9.
- Les contrats v9 scellés, à l'octet près : contracts/rules_canon_v9_0.json, physical_and_edge_invariants_v9_0.json, tiles_canon_v9_0.json, tiles_canon_v9_0.schema.json, v9_0_socle_locks.sha256.
- contracts/reference_trajectories_v9_0.json : les blocs expected ne changent jamais ; seuls des noms de clés de la partie config peuvent être renommés en phase 5. Ne régénère jamais des empreintes ou des valeurs attendues pour faire passer un test.
- docs/sources_v9/, campaigns/manifests/*v9_0*, et les sorties des simulations v9 (fichiers dont le nom contient v9_0).
- Une mention d'ancienne version qui fait partie du contenu v9 n'est pas un reliquat : changelog des contrats v9, texte de docs/sources_v9/, valeurs de référence V7.4 ou V8.1 utilisées par le Référentiel V9, contenu des sorties de simulation v9. N'y touche pas ; liste-les dans le rapport de phase.

## Autorisations de l'auteur pendant la mission
- Les archives sanctuarisées (v6.2 à v8.1) ne sont plus protégées : elles sont à supprimer.
- Tu peux modifier les 4 fichiers du noyau listés dans contracts/kernel_locks.sha256, puis resceller ce fichier, à condition que G1 à G4 restent verts.
- Le layout mémoire de GameState ne bouge pas (_Layout, _Mem, tailles, ordre des champs) : un champ devenu inutile reste en place.
- Ne lis pas STATUS.md (240 Ko) : il sera réécrit en phase 6.

## Garde-fous v9 (fin de chaque phase qui touche du code, des scripts ou des tests)
- G1 : `uv run pytest -q tests/test_v9_0_reference_fingerprints.py tests/test_v9_0_invariants.py` vert (32 trajectoires figées, à l'octet près).
- G2 : `uv run python verify_lot.py` 100 % vert. Le nombre de portes baisse au fil des phases ; c'est voulu.
- G3 : `uv run python run_campaign.py campaigns/manifests/smoke_v9_0_coeur_blanc.json --backend local --skip-git-push --workers 2`, puis `uv run python .tmp_runs/baseline_v9/compare_digest.py .tmp_runs/baseline_v9/digest_smoke_v9_0_coeur_blanc.json data/digests/digest_smoke_v9_0_coeur_blanc.json`. Une valeur numérique qui change est un échec bloquant : annule la modification fautive. Seules sont admises les différences de clés, de libellés, de chemins ou d'empreintes qui découlent d'un retrait ou d'un renommage voulu de la phase ; liste-les. Une fois G3 validé, le nouveau digest remplace la référence digest_smoke_v9_0_coeur_blanc.json (digest_smoke_phase0.json ne change jamais). Supprime ensuite tout ce que le tir a créé ou modifié : git status redevient propre.
- G4 : `uv run python scripts/build_canon_v9_0.py` ne laisse aucun diff.

## Git
- Travaille uniquement sur la branche nettoyage/v9-only ; aucun commit sur main avant la phase 7.
- Début de phase : `git fetch origin`, puis `git merge-base --is-ancestor origin/main HEAD`. En cas d'échec (main a avancé), arrête-toi et préviens-moi.
- Fin de phase : un commit « chore(nettoyage-v9): phase N — <résumé> », puis `git push origin nettoyage/v9-only`.
- Sans mon accord explicite dans la conversation : aucun push vers main, aucune suppression de branche ou de tag distant, aucun --force, aucune commande gcloud qui supprime, aucune réécriture d'historique.
- Aucune campagne Cloud : uniquement des tirs locaux avec --skip-git-push.

## Méthode
- Ne lis pas en entier les gros fichiers (run_campaign.py, campaigns/worker_main.py, engine/core_engine.py, engine/state.py, campaigns/reporting.py, verify_lot.py) : cherche, lis par plages, édite de façon ciblée.
- Suppressions en masse : construis la liste avec `git ls-files` et un filtre Python, compare les décomptes aux valeurs attendues du prompt, puis `git rm` par lots. Les commandes doivent marcher sous Windows comme sous Ubuntu : préfère un script lancé par `uv run python` à une commande propre à un shell.
- Avant de supprimer un fichier ou un module, cherche ses références dans tout le dépôt et coupe d'abord les dépendances du code conservé.
- Dans le doute (v9 ou non ?), ne supprime pas : pose la question dans le rapport de phase.
- Rapport de fin de phase (Walkthrough) : fichiers supprimés, déplacés, créés et modifiés (nombre et taille), résultats de G1 à G4, différences admises en G3, questions ouvertes.

## Contraintes d'architecture (inchangées)
- engine/, bots/, campaigns/ : Python 3.11 stdlib pur, compatible PyPy ; aucune dépendance ajoutée.
- engine/effects/ : pas d'accès à _buf, pas d'import random, pas de variable globale mutable.
- Aucun appel d'API LLM depuis Python.
