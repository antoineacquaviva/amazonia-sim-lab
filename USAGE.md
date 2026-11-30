# Aide-Mémoire Auteur — `amazonia-sim-lab` (`v7.0`)

## 1. Lancer des simulations & études modulaires en français courant (exemples)
Formulez simplement votre question de design ; la skill `run-campaign` génère le manifeste `campaigns/<nom>.json`, affiche un **devis clair en 5 lignes (`0,00 €` API LLM)** avant lancement et orchestre le tir :
- **Comparatif CRN des 3 profils de Réglette `v7.0`** : *« Compare `PROFIL_A_V7`, `PROFIL_B_MEDIAN` et `PROFIL_C_V65` à graines appariées sur les 197 assises et `B0..B3`. »*
- **Palette de choix & Agentivité stratégique par joueur** : *« Mesure sur les 197 assises la variété des choix dans l'instant et la capacité de chaque Peuple à orienter ses moteurs, ses moyens de défense et les fins de partie. »*
- **Tuiles à blanc (solo, retrait LOO, synergie)** : *« Mesure le plancher solo, la perte au retrait et le levier synergique de chacune des 30 tuiles `v7.0` en paires CRN. »*
- **Carrés `2×2` & moteurs** : *« Teste les carrés 2×2 des 15 lisières et compare les moteurs disjoints et les moteurs à tuiles-pivots seuls puis par ablation. »*
- **197 assises, Ockham & parties remarquables** : *« Couvre les 197 assises de 3 à 6 joueurs sur `B0..B3`, audite les faux dilemmes > 90 % et extrais les parties remarquables. »*

Modèles prêts à l'emploi : `campaigns/manifests/comparatif_reglette_v7_0.json`, `campaigns/manifests/audit_agentivite_v7_0.json` (+ variantes `smoke_*`).

## 2. Commandes utiles (`run_campaign.py`)
- **Devis 5 lignes sans rien lancer (`0 €`)** : `uv run python run_campaign.py campaigns/<nom>.json --quote-only`
- **Validation locale (`0 €`, sans GCP)** : `uv run python run_campaign.py campaigns/<nom>.json --backend local --skip-git-push`
- **Grand tir Cloud Batch Spot (reprise auto sur préemption)** : `uv run python run_campaign.py campaigns/<nom>.json --backend batch --max-spot-waves 4`
- **Reprendre un tir ou une suite interrompue** : `uv run python run_campaign.py campaigns/<nom>.json --backend batch --resume-run-id <run_id>`

## 3. Lire les bilans, rapports Markdown et parties remarquables
À l'issue de chaque campagne (ou `campaign_suite`), le pipeline publie automatiquement :
- **Digest exécutif léger (`< 35 Ko`) + alertes automatiques** : `docs/digests/digest_<nom>.json` (copie 1-tap `📋 Copier Bilan Gemini` dans *Amazonia Doc Studio* → `docs/index.html` ou GitHub Pages).
- **Rapport Markdown lisible complet** : `docs/rapports/rapport_<nom>.md` (seuils officiels du Cœur `v7.0`, indicateurs diagnostiques & ergonomie, `3J–6J`, `197` assises, `B0..B3`, Solo/LOO/`2×2`/Moteurs, Ockham).
- **Digest complet archivé & dossier Gemini** : `data/digests/digest_<nom>.json` et `data/digests/PROMPT_GEMINI_<nom>.md`.
- **Parties remarquables (`human_trace_1.0`)** : `docs/traces/traces_<nom>.jsonl` — ouvrez `docs/human_logger.html` puis cliquez sur **Importer JSONL** pour rejouer visuellement chaque partie remarquable hors-ligne.

## 4. Consulter les arbitrages de consolidation `v7.0` ou resynchroniser *Amazonia Doc Studio*
- Arbitrages didactiques `v7.0` rédigés pour relecture humaine : `docs/ARBITRAGES_CONSOLIDATION_V7_0.md`.
- Après une retouche de règle ou de tuile dans `docs/sources_v7/` : dites simplement *« J'ai modifié des règles / des tuiles v7.0, mets le simulateur et Doc Studio à jour. »*

## 5. Hygiène Git multi-postes
- **En arrivant** : `git pull --ff-only origin main`
- **En quittant** : `uv run python verify_lot.py` puis `git push origin main`
