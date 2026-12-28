# AGENTS.md — Guide universel des agents IA (`amazonia-sim-lab`)

> **Source d'autorité unique pour tous les agents IA** (OpenAI Codex, Claude Code, Antigravity, Gemini CLI, Cursor, GitHub Copilot, Windsurf, Cline, Aider…). Ce fichier remplace `AI_GUIDE.md` et `GEMINI.md` (conservé avec `CLAUDE.md` comme simple relais `@AGENTS.md`). Il évite toute exploration coûteuse du dépôt et fixe les invariants vers la **v1.0** d'*Amazonia : Dernier Rempart*.

## 1. Sources d'autorité & intangibilité

1. **Documents normatifs scellés (Étape 4 — intangibles) :**
   - `docs/sources_v9/livret_regles_coeur.md` (Livret humain)
   - `docs/sources_v9/contrat_moteur_coeur.md` (Contrat moteur formel)
   - **Règle absolue :** ne jamais les modifier (`git diff -- docs/sources_v9/` doit toujours rester vide).
2. **Catalogue canonique (SSOT) :** `contracts/tiles_v1_0_rc1.json` — **30 tuiles** (`#01`..`#30`), **15 frontières** et ordre universel (`MAMMIFERES`, `REPTILES`, `OISEAUX`, `HUMAINS`, `ENTITES`, `INSECTES`).
3. **Historique synthétique post-v9.0 :** `docs/HISTORIQUE_DEPUIS_V9_0.md` (archives Git : `origin/archive/socle-v9-0`, `origin/archive/etape3-sim-v92`, `origin/archive/etape4-tir-controle`, `archive-pre-v1-menage`).
4. **État courant & commande VM :** `STATUS.md`.
5. **Ce que joue réellement le moteur :** `docs/REGLES_RC5_MOTEUR.md` (fiche descriptive tirée du code, validée par l'auteur le 23 déc. 2026 ; écarts avec le livret scellé et 17 décisions de l'auteur) et `docs/REFERENCE_RC5.md` (référence de conception RC5 et résultats de comparaison). Toute modification d'une règle dans `engine/` met cette fiche à jour dans le même commit.
6. **Chantier « labo de mesure » & fusion RC5 :** `docs/PLAN_LABO_MESURE.md` (lots, état d'avancement, défauts connus), `docs/BANC_COMMUN.md` (mêmes mesures, mêmes parties, sur toute branche), `docs/METHODE_LABO.md` (mode d'emploi IA unifié), `docs/DOSSIER_FUSION_LABO_MESURE.md` et `docs/PRETIR_RECHERCHE_RC5.md` (dossiers des deux branches sources).
7. **Chantiers d'après fusion (fusionnés dans `main`) :** `docs/CAHIER_DES_CHARGES_APRES_FUSION.md`, `docs/FEUILLE_DE_ROUTE_APRES_FUSION.md` (ordre et avancement) et `docs/GUIDE_METHODOLOGIQUE.md` (répondre à une question, mesurer un changement de règle, recoder un bot). Le **registre des mesures** vit sur la branche `registre` ; il se lit par `scripts/labo.py consulter`. Listes uniques : `docs/CATALOGUE_DES_QUESTIONS.md`, `docs/LECTURE_DES_RESULTATS.md`, `docs/CONTROLE_DES_BOTS.md`, `docs/JOURNAL_DES_BOTS.md`, `docs/ANGLES_MORTS_DES_BOTS.md`. Campagne complète du 24 déc. 2026 (commit `9ece71d`) : résultats dans `data/digests/pre_tir/`, note de lecture `docs/LECTURE_CAMPAGNE_9ece71d.md`.
8. **« La Clairière aux Racines », adoptée par l'auteur le 24 déc. 2026 :** elle est le jeu par défaut (`clairiere`, `tapir_clairiere`, `termitiere_clairiere`). `engine.state.JEU_RC5` éteint ces trois options-là, et elles seules (voir les points 9 et 10). Ce que joue le moteur : `docs/REGLES_RC5_MOTEUR.md`, section 5 bis. Mesures et contre-expertise : `docs/ESSAI_CLAIRIERE_AUX_RACINES.md`.
9. **Socle candidat `v1.0-rc`, gelé sur `main` le 26 déc. 2026 (commit `71a3dcf`).** À la Clairière s'ajoutent, adoptés par l'auteur et actifs par défaut : le Dossier 2ter simplifié (`gardiens_vague1`, `tambour_appel`, `oubli_case_entiere` ; mesures : `docs/ESSAI_REVES_D2TER.md`), le maintien des Défenseurs après tout Combat, dit Volet 3A (`parade_maintien` ; `docs/ESSAI_PARADE_PISTES_D3A.md`), le Volet 3B profil 6 (`caiman_recul`, `atele_coeur`, `toucan_frein`, `permutation_16_19`, `guepier_sur_place`, `insectes_depart_2` ; `docs/ESSAI_REMPARTS_D3B.md`) et le pré-choix du dé des Oiseaux dès la 2e vague, Volet 4A (`oiseaux_prechoix_vague2`). Les textes suivent le Lexique v1.0 (Volet 4B). Ce que joue le moteur : `docs/REGLES_RC5_MOTEUR.md`.
10. **Rejouer un jeu d'avant : quatorze options, pas trois.** Le jeu v1.0-rc5 d'origine se rejoue en éteignant ensemble : `clairiere=false tapir_clairiere=false termitiere_clairiere=false gardiens_vague1=false tambour_appel=false oubli_case_entiere=false parade_maintien=false caiman_recul=false atele_coeur=false toucan_frein=false permutation_16_19=false guepier_sur_place=false insectes_depart_2=false oiseaux_prechoix_vague2=false`. Vérifié le 27 déc. 2026 sur le socle gelé : les 591 parties témoins de la famille « moteur » de v1.0-rc5 (`f33ab7b`), de la Clairière seule (`b4ad48c`, les onze dernières options) et du jeu du 26 déc. au soir (`f24c87d`, les sept dernières) sont alors identiques. `engine.state.JEU_RC5` n'éteint que les trois premières : seul, il joue un jeu mixte. **Les bots, eux, ne rejouent plus les jeux d'avant à l'identique** : le gel a retouché leur barème (retrait de la garde `has_v3b_options`), et 11 à 16 des 58 parties témoins « bots » des anciens jeux changent. Une comparaison « jeu d'avant contre jeu actuel » se fait donc avec les bots d'aujourd'hui des deux côtés, jamais contre un chiffre ancien du registre.

## 2. Architecture en 3 niveaux & État actif du Cœur (`v1.0-rc5`)

Le projet sépare et synchronise trois couches sur l'ensemble du jeu :
- **Niveau 1 — Contrat moteur pur :** lois d'état, règles du Cœur, effets des 30 tuiles et équilibre mathématique (`engine/`, `contracts/tiles_v1_0_rc1.json`).
- **Niveau 2 — Procédure physique & BGA :** ergonomie matérielle sur table, fenêtres simultanées et automatismes à zéro clic sur *Board Game Arena* (compteurs de gestes et d'arrêts BGA dans `engine/`).
- **Niveau 3 — Formulation éditoriale :** Livret de règles humain et textes des 30 Grandes Cartes Joueur (`docs/sources_v9/` et textes du catalogue).

> **État actif par défaut : le socle candidat `v1.0-rc` (section 1, points 8 à 10).** Les points ci-dessous datent de v1.0-rc5 et de la Clairière ; là où ils divergent de `docs/REGLES_RC5_MOTEUR.md`, c'est la fiche qui dit vrai.
>
> **Rappels (`GameConfig`) :**
> - Le **Duo de construction** (`build_wave2_only=True`, `build_end_of_turn=True`) et l'**ordre automatique par numéro croissant** (`auto_order_same_player=True`) sont activés par défaut ; en fin de Tour 7, tout Enracinement de formalité utile s'exécute automatiquement à 0 pause BGA.
> - **Depuis le 24 déc. 2026, « La Clairière aux Racines » est active par défaut** (`clairiere=True`, `tapir_clairiere=True`, `termitiere_clairiere=True`) : places de Veilleur communes, Bilan juste après l'Assaut (`_bilan_apres_assaut`), Éveil de la Forêt, Dernier Enracinement automatique, plus d'Accalmie au Tour 7. Les deux points suivants décrivent le jeu v1.0-rc5, là où les règles adoptées depuis ne le remplacent pas.
> - Les deux fins anticipées actives aux Tours 1 à 6 (`disable_triomphe=False` sur `GameConfig` et dans `campaigns/runner_s5.py` avec `continue_after_triomphe=True`) sont *La Veillée des Racines* (Veilleurs sur sanctuaires `Gardien`/`Nid` `EN_REPOUSSE` à cartouche unique, hors Mini-Tuile du Tapir) et *Le Sommeil du Patron* (`patron_ray is not None` et Rêves devant la Nuit `> nb_percees`). Tout arrêt anticipé applique le **Décompte final avec Repousse** (`build_triomphe_result` délègue à `compute_final_scoring`).
> - **Points d'entrée CRN (tirages couplés) :** condition d'arrêt dans `check_triomphe_outcome(state)` (`engine/regles.py`), catalogue/effets dans `contracts/tiles_v1_0_rc1.json` + `engine/core.py`, et exécution appariée via `simulate_game_sample` (`campaigns/metrics_s3.py`) — sans jamais introduire d'identifiant `#\d\d` dans `bots/`.
> - **Panel multi-profils :** `B0_UNIFORME`, `B1_DEBUTANT`, `B2_FAMILIAL`, `B3_PRUDENT` (ancien réglage prudent), `B3_ATTENTIF` (recalé, 29/30 tuiles bâties), `B4_EXPERT`, `B5_QUASI_OPTIMAL`, ainsi que les témoins sans convention d'appariement (`B3_SANS_APPARIEMENT`, `B4_SANS_APPARIEMENT`).

## 3. Garde-fous techniques & invariants bloquants

Tous les garde-fous ci-dessous sont vérifiés automatiquement par `verify_lot.py` et `pytest` :

1. **100 % bibliothèque standard Python :** `dependencies = []` dans `pyproject.toml`. Le code de simulation (`engine/`, `bots/`, `campaigns/`) doit rester compatible **CPython 3.12+** (dev/tests) et **PyPy 3.11** (VM de campagne). Zéro dépendance externe C/NumPy.
2. **Zéro SDK / API LLM payante :** aucun import, SDK ou variable d'environnement d'API LLM (Google/Gemini, OpenAI, Anthropic, Mistral, Cohere, LiteLLM, LangChain…) dans le code, et zéro commentaire `# AUDIT` résiduel.
3. **Étanchéité stricte `bots/` vs `engine/` :**
   - Un `Agent` ne reçoit **jamais** `GameState` ni `GameScenario` — uniquement `PlayerObservation` immuable et le tuple d'actions légales. Lorsque `ruleset_profile == "v1_0_rc"`, l'Étape `4.B` (Assaut) est 100 % automatique (`bga_assaut_pauses == 0`, sans paramètre `agent`). Lorsque `ruleset_profile == "v1_0_candidat"`, tout arrêt pendant `4.B` doit correspondre à une demande de décision légale (`DecisionRequest`) à décideur individuel unique.
   - **Zéro identifiant de tuile dans `bots/` :** un contrôle AST bloque toute constante chaîne contenant `#\d\d` dans `bots/*.py`. Les bots raisonnent exclusivement sur les propriétés génériques du catalogue et de `PlayerObservation`.
   - **Invariance chirale et rotationnelle stricte (`0.000`) :** résultats identiques sur cercle direct, cercle miroir et toute rotation à graines appariées (`BotRng` à flux indépendants par Peuple, clés de départage canoniques via `UNIVERSAL_RANK`, jamais par indice de siège brut `seat`).
4. **Déterminisme CRN & multiprocessing :** aléa moteur `GameScenario` (SplitMix64 64 bits pur Python, identique bit-à-bit entre CPython et PyPy) séparé de `BotRng` ; réduction de campagne déterministe quel que soit `--workers`.
5. **Hygiène du code & encodage :** encodage **UTF-8 sans BOM** et fins de ligne **LF (`\n`)** partout ; aucun code mort ni bloc `_ = (...)` masquant des imports inutilisés.

## 4. Gouvernance, sobriété de jetons & table de routage

1. **Rôle de l'agent codeur = uniquement le « Comment » :** les décisions de game design (*Quoi & Pourquoi*) sont intégralement tranchées en amont avec l'auteur. Implémente exactement la spécification demandée sans inventer de règles ni de variantes non demandées.
2. **Zéro campagne massive en local / sandbox :** ne lance **jamais** `--agile` ni `--full` hors de la VM externe `amazonia-vm` (PyPy 3.11). En local, utilise uniquement `--smoke` (`< 5 s`, sortie dans `.tmp_runs/`). Même règle pour le pré-tir (`scripts/pre_tir.py`, dont le `--smoke` dure une minute), à une exception près : il se joue aussi en tir à la demande (point 3).
3. **Interface IA unifiée à deux échelles (`scripts/labo.py`) :** c'est l'outil commun à toutes les IA (Gemini, Claude, ChatGPT…) pour tester une hypothèse de conception avec un minimum de jetons :
   - **La loupe (études rapides, rejouables et cachées)** : `scripts/labo.py etude <nom>` / `scripts/labo.py rejouer <token>` (alias directs de `scripts/run_campagne_v1_0_rc1.py --study` / `--replay`). Cache sous `.tmp_runs/studies/`, détail d'une paire (`--case`), comparaison à un CSV anonyme de parties humaines (`--tables`), et reproduction exacte d'une expérience historique par son jeton `sr2.<empreinte>...`.
   - **La balance (mesures statistiques et 11 instruments)** : `comparer`, `tuile`, `examen`, `epreuve`, `banc`, `chance`, `synergies`, `apport`, `enjeux`, `usages`, `causes` (plus `pretir`). En local, budget plafonné à **180 s** par commande (`--budget-s`, 120 s par défaut ; le premier regard de 24 paires par cellule est toujours joué) ; au-delà, `--vm` sur la VM ou **tir à la demande** gratuit sur GitHub Actions sous PyPy (`scripts/tir.py demander NOM -- <commande>`, puis `scripts/tir.py lire NOM`). Lis son constat texte (quelques lignes), jamais son JSON complet. Méthode : `docs/METHODE_LABO.md`.
   - **Six verbes, un seul point d'entrée** : `consulter` (le registre : ce qui est déjà mesuré, l'état avant le chiffre), `explorer` (la loupe ; une piste, jamais une conclusion), `comparer`, `rejouer`, `approfondir` (un tir sur GitHub, qui verse ses fiches au registre) et `suivre`. `catalogue` donne la commande qui répond à une question ; `controle` vérifie les bots sur un banc. Réponds à la question posée, puis arrête-toi : n'ouvre pas de chantier de règle, sauf mission de conception demandée explicitement par l'auteur (`docs/FEUILLE_DE_ROUTE_APRES_FUSION.md`, étape 1 bis). `bouge` donne le rapport « ce qui a bougé » entre deux versions (deux calculs du registre, ou le catalogue rejoué sur deux commits).
4. **Interdiction de lecture inutile :** ne lis jamais en entier les gros fichiers JSON de résultats générés sous `data/` ou `.tmp_runs/` dans la fenêtre de contexte ; inspecte uniquement le script Python qui les génère ou les 30 premières lignes.

| Mission demandée | Fichiers à lire en priorité | Fichiers à IGNORER systématiquement |
| :--- | :--- | :--- |
| **Comprendre l'état actuel du jeu** | `AGENTS.md`, `STATUS.md`, `docs/HISTORIQUE_DEPUIS_V9_0.md`, `docs/sources_v9/` | `data/`, `.tmp_runs/` |
| **Modifier une règle du Cœur (Niveau 1/2)** | `engine/` (état, résolution d'un tour, invariants), `tests/`, `verify_lot.py` | `data/`, `.tmp_runs/` |
| **Modifier une ou plusieurs des 30 Tuiles** | `contracts/tiles_v1_0_rc1.json`, handlers d'effets dans `engine/`, réflexes génériques dans `bots/` | `data/`, `.tmp_runs/` |
| **Tester une hypothèse de conception** | `scripts/labo.py consulter MOT` (déjà mesuré ?), `docs/GUIDE_METHODOLOGIQUE.md`, `docs/METHODE_LABO.md`, `docs/REGLES_RC5_MOTEUR.md`, puis `scripts/labo.py` (`etude` / `comparer` / …) | `data/`, `.tmp_runs/`, le code du moteur tant que le labo répond |
| **Faire évoluer les joueurs simulés / métriques** | `bots/`, capteurs dans `engine/`, modules de campagne actifs dans `campaigns/` | `data/`, `.tmp_runs/` |

## 5. Protocole de validation obligatoire avant tout commit

```bash
uv run ruff check .
uv run pyright
uv run pytest -q
uv run python verify_lot.py
```

Si `campaigns/` ou `scripts/` a été modifié, exécute également le smoke test et son validateur structurel :

```bash
uv run python scripts/run_campagne_v1_0_rc1.py --smoke --workers 2
uv run python scripts/valider_pretir.py smoke .tmp_runs/s5_smoke/digest_v1_0_rc5_pre_v1_smoke.json --workers 2
```

**Critères de validation :** `verify_lot.py : 7/7 PORTES 100% VERT` et `git diff -- docs/sources_v9/` strictement vide.

**Parties témoins :** `pytest` rejoue 653 parties de référence (`tests/temoins_rc5.json` : 591 `moteur` et 62 `bots`). La famille « moteur » ne doit changer que si une règle change ; la famille « bots » change dès qu'un bot décide autrement. Si l'écart est voulu, régénère la référence et explique-le dans le message de commit :

```bash
uv run python scripts/temoins.py --update
```

**Registre avant de rejouer :** `scripts/labo.py consulter` dit sur sa dernière ligne si le registre vient d'être rafraîchi. S'il annonce « ATTENTION — registre NON rafraîchi », ou si tu travailles sans clone Git, signale cette limite avant tout recalcul et suis `docs/REGISTRE_SANS_CLONE.md` : ne rejoue rien sur la seule foi d'une recherche incomplète.

**Mesures du registre :** toute retouche d'un fichier de `engine/`, de `bots/` ou d'un instrument de `campaigns/` classe « à rejouer » les mesures déjà faites. Si la retouche du moteur ou d'un instrument ne change aucune mesure (un compteur, un commentaire, un nom), ne rejoue pas tout : rejoue quelques mesures avant et après, vérifie qu'elles sont identiques, puis déclare-le avec sa preuve. Une autre IA relit la preuve avant la fusion. Jamais pour une retouche des bots ou d'une règle.

```bash
uv run python scripts/registre.py equivalence --de COMMIT_AVANT --a COMMIT_APRES --raison "…" --preuve "…"
```
