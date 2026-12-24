# État d'avancement — `amazonia-sim-lab`

- **Statut courant :** `V1_0_RC5_PRET_POUR_TIR_VM`
- **Date :** 23 décembre 2026
- **Branche :** `main`

## Jalons actifs
1. **Documents normatifs scellés (Étape 4) :** `docs/sources_v9/livret_regles_coeur.md` et `docs/sources_v9/contrat_moteur_coeur.md` intangibles (`git diff` vide).
2. **Moteur `v1.0-rc5` consolidé :**
   - Source unique canonique : `contracts/tiles_v1_0_rc1.json` (30 tuiles, 15 frontières, 197 cercles / 394 départs).
   - Duo de construction (`build_wave2_only=True`, `build_end_of_turn=True`), ordre automatique croissant (`auto_order_same_player=True`), enracinement automatique de fin de Tour 7 à 0 pause BGA.
   - Fins anticipées actives (`disable_triomphe=False`, `continue_after_triomphe=True`) : *Veillée des Racines* à cartouche unique (`repousse_epuisee`, hors Mini-Tuile du Tapir) et *Sommeil du Patron* sur case claire, avec Décompte final avec Repousse.
3. **Panel de bots étanches & Campagne S3-S4-S5 :**
   - Profils canoniques `B0..B5`, bornes `C1`/`H1` et styles `STYLE_*` (zéro identifiant `#\d\d` dans `bots/`, invariance chirale et rotationnelle stricte).
   - Orchestrateur déterministe multi-workers `campaigns/runner_s5.py` et sondes `P1..P6`.
4. **Passe de mise au propre pré-tir `v1.0-rc5` :**
   - Suppression intégrale des reliquats Studio V9, anciens contrats V9 (`tiles_candidates_v9.json`, `catalog_scelle_v9.json`), scripts et rapports/digests obsolètes sous `data/` (Temps 4bis, V9, `rc1` à `rc4`).
   - Élagage du code mort, des alias de bots hérités et des drapeaux de sondes obsolètes dans `engine/`, `bots/`, `campaigns/`, `tests/` et `verify_lot.py`.
   - Réalignement de `Dockerfile.worker`, `repomix.config.json`, `.github/scripts/build_ai_context.sh` et de la documentation racine.
   - Unification multi-agents : source unique `AGENTS.md` (remplace `AI_GUIDE.md`), relais minimaux `CLAUDE.md` / `GEMINI.md` (`@AGENTS.md`) et garde anti-API-LLM multi-fournisseurs dans `verify_lot.py`.

5. **Labo de mesure, lot 1 (branche `labo-mesure`) :**
   - Fiche `docs/REGLES_RC5_MOTEUR.md` (ce que joue le moteur, écarts avec le livret scellé, 17 décisions de l'auteur) — **validée le 23 déc. 2026**. Le défaut qu'elle a révélé est corrigé : tout Rêve actif est accessible en 1re vague.
   - 648 parties témoins (`tests/temoins_rc5.json`), écarts appariés avec intervalle pour l'échelle et les sondes, statut de mesure des tuiles (`measure_status`), échantillons de tables rééquilibrés entre Peuples, schéma de rapport `…-json-v2`.
   - Plan et suite du chantier : `docs/PLAN_LABO_MESURE.md`.
6. **Labo de mesure, lot 2 (branche `labo-mesure`) :**
   - `scripts/labo.py` : écart apparié entre deux variantes, intervalle à 95 %, verdict, robustesse sur deux familles de bots et trois valeurs d'une fin anticipée. Une version comparée à elle-même donne exactement zéro ; la relecture indépendante du lot a été intégrée.
   - Six réglages chiffrés ajoutés à `GameConfig` (piste et paramètres des Tactiques, barème de Repousse, dotations de départ), sans effet sur le jeu par défaut.
   - Méthode d'usage pour un agent : `docs/METHODE_LABO.md`. Budget local plafonné à 180 s.
7. **Tir à la demande :** `scripts/tir.py demander NOM -- <commande du labo>` fait jouer une mesure longue par GitHub Actions sous PyPy ; le résultat revient sur la branche `tir/NOM` (`scripts/tir.py lire NOM`).
8. **Banc commun aux branches :** `scripts/banc.py` joue les mêmes mesures sur les mêmes parties, quelle que soit la branche, et compare deux résultats (`docs/BANC_COMMUN.md`). Il sert à comparer les pré-tirs des deux branches avant la fusion.
9. **Labo de mesure, lot 3 en cours (branche `labo-mesure`) :**
   - `scripts/labo.py examen` : état des lieux tuile par tuile (bâtie ou non, valeur du pouvoir). Le bot attentif est recalé (il notait la forêt trop haut) : +10 arbres, 29 tuiles sur 30 bâties, jeu égal avec B4. Un défaut de symétrie de la clé de départage est corrigé. Le bot expert est retouché (choix des pouvoirs, tri des poses) sans gain net établi.
   - Convention d'appariement des bots (qui rejoint l'ouvreur seul d'une tuile) : gardée par décision de l'auteur, et mesurable avec ou sans elle (`B3_SANS_APPARIEMENT`, `B4_SANS_APPARIEMENT`). Détail dans `docs/PLAN_LABO_MESURE.md`.

10. **Labo de mesure, lot 4 livré et relu (branche `labo-mesure`) :**
   - `scripts/labo.py synergies` : interactions entre tuiles. Plan d'ordre 2 autour du jeu complet (chaque tuile et chaque paire éteintes tour à tour), taux de fausses découvertes tenu, paires fortes rejouées sur des tirages neufs ; donne aussi la valeur de chaque pouvoir et celle de tous les pouvoirs ensemble.
   - `scripts/labo.py apport` : apport de chaque Peuple. Toutes les équipes mixtes (bot fort ou neutre à chaque siège) sur le même tirage, valeur de Shapley par Peuple, pouvoirs de ses tuiles, arbres debout sur son rayon.
   - `scripts/labo.py enjeux` : enjeu des décisions. Chaque type de décision, puis chaque tour, rejoué au hasard sur le même tirage.
   - `scripts/labo.py usages` : usage des pions. Où vont les poses, et ce que perd la table quand le bot est privé d'un usage (construction, Rêves, Tambour, entraide…).
   - `scripts/labo.py causes` tient aussi la géographie des pertes : bois retiré par cause, par rang et par tour, cœurs tombés, défense présente. `scripts/labo.py chance` donne aussi la présence de chaque Peuple.
   - `scripts/labo.py causes` : cause des défaites. Grand livre des arbres et entonnoir des machines, exacts, comparés entre niveaux ou entre le jeu de base et une variante.
   - `scripts/labo.py chance` : part de la chance. Plan croisé pioches × dés par table ; variance du score à table fixée et son origine, bruit propre au bot, écart entre compositions, écart entre niveaux (probabilité de faire mieux, parties pour le voir).

11. **Pré-tir (branche `labo-mesure`) :** `scripts/pre_tir.py` enchaîne la campagne d'origine et les mesures du labo (12 étapes) et écrit un rapport unique, à trois tailles (`--smoke`, `--agile`, `--full`). Chaque étape finie est écrite aussitôt ; `--reprendre` repart de là. La répétition (`--agile`) se joue aussi en tir à la demande sur GitHub (`labo.py pretir --taille agile`, accord de l'auteur du 23 déc. 2026) ; le lieu du tir complet reste à décider. Répétition jouée le 23 déc. 2026 (37 minutes sur 4 cœurs) : elle a révélé un défaut de la sonde de flexibilité de la campagne d'origine, corrigé depuis ; le tir complet demanderait 5 heures sur 4 cœurs, 2 h 30 sur 8. Seconde répétition sans erreur (douze étapes, 32 minutes). L'auteur a autorisé le 24 déc. 2026 le tir complet sur GitHub, en quatre tirs réunis par `scripts/pre_tir.py --assembler`. **Tir complet joué le 24 déc. 2026** : douze étapes, aucun échec, environ 400 000 parties ; rapport dans `data/digests/pre_tir/`, dossier pour la fusion dans `docs/DOSSIER_FUSION_LABO_MESURE.md`.

## Commande de tir sur `amazonia-vm` (PyPy 3.11)
```bash
git pull --ff-only origin main && ./scripts/run_campagne_v1_0_rc1_vm.sh --agile --workers 8
```

Pré-tir de la branche `labo-mesure` (répétition, puis tir complet ; rapport dans `data/digests/pre_tir/`) :
```bash
git fetch origin && git checkout labo-mesure && git pull --ff-only origin labo-mesure
pypy3 scripts/pre_tir.py --agile --vm --workers 8
pypy3 scripts/pre_tir.py --full --vm --workers 8 --reprendre
```
