# État d'avancement — `amazonia-sim-lab`

- **Statut courant :** `V1_0_RC5_FUSIONNE_PRET_POUR_CAMPAGNE`
- **Date :** 27 décembre 2026
- **Branche :** `main`

## Jalons actifs
1. **Documents normatifs scellés (Étape 4) :** `docs/sources_v9/livret_regles_coeur.md` et `docs/sources_v9/contrat_moteur_coeur.md` intangibles (`git diff` vide).
2. **Moteur `v1.0-rc5` consolidé :**
   - Source unique canonique : `contracts/tiles_v1_0_rc1.json` (30 tuiles, 15 frontières, 197 cercles / 394 départs).
   - Duo de construction (`build_wave2_only=True`, `build_end_of_turn=True`), ordre automatique croissant (`auto_order_same_player=True`), enracinement automatique de fin de Tour 7 à 0 pause BGA.
   - Fins anticipées actives (`disable_triomphe=False`, `continue_after_triomphe=True`) : *Veillée des Racines* à cartouche unique (`repousse_epuisee`, hors Mini-Tuile du Tapir) et *Sommeil du Patron* sur case claire, avec Décompte final avec Repousse.
   - Six curseurs numériques de `GameConfig` (piste et paramètres des Tactiques, barème de Repousse, dotations de départ) et `wave1_tile_allowed` (décision 15), stepper 5A, `PlayerObservation.wave2_rights`, `preplan_wave2`, `early_oiseaux_die`, compteur `tambour_placed`.
3. **Panel de bots étanches & Campagne S3-S4-S5 :**
   - Profils canoniques `B0_UNIFORME`, `B1_DEBUTANT`, `B2_FAMILIAL`, `B3_PRUDENT`, `B3_ATTENTIF` (recalé), `B4_EXPERT`, `B5_QUASI_OPTIMAL`, témoins `B3_SANS_APPARIEMENT` / `B4_SANS_APPARIEMENT`, bornes `C1`/`H1` et styles `STYLE_*` (zéro identifiant `#\d\d` dans `bots/`, invariance chirale et rotationnelle stricte, zéro cache `_tile_probe_cache` partagé).
   - Orchestrateur déterministe multi-workers `campaigns/runner_s5.py` (22 profils en agile/full, 17 contrastes appariés, sondes `P1..P6`).
4. **Passe de mise au propre pré-tir `v1.0-rc5` :**
   - Suppression intégrale des reliquats Studio V9, anciens contrats V9, scripts et rapports/digests obsolètes sous `data/`.
   - Unification multi-agents : source unique `AGENTS.md`, relais minimaux `CLAUDE.md` / `GEMINI.md` (`@AGENTS.md`) et garde anti-API-LLM multi-fournisseurs dans `verify_lot.py`.
5. **Labo de mesure & outils fusionnés (lots 1 à 4 + recherche RC5) :**
   - Fiches `docs/REGLES_RC5_MOTEUR.md` et `docs/REFERENCE_RC5.md`.
   - **649 parties témoins** (`tests/temoins_rc5.json` : 591 `moteur` + 58 `bots`).
   - **Interface IA unifiée (`scripts/labo.py`)** à deux échelles : loupe rejouable/cachée (`etude` / `rejouer`, alias de `--study` / `--replay`) et balance statistique (11 instruments : `comparer`, `tuile`, `examen`, `epreuve`, `banc`, `chance`, `synergies`, `apport`, `enjeux`, `usages`, `causes`, plus `pretir`).
   - **Tir à la demande GitHub Actions (PyPy 3.11) :** `scripts/tir.py` + `.github/workflows/tir.yml` et CI `.github/workflows/portique.yml`.
   - **Banc commun V4 :** `scripts/banc.py` (`docs/BANC_COMMUN.md`) et archives de référence des deux branches sources sous `data/digests/`.
   - **Pré-tir & validateur :** `scripts/pre_tir.py` et `scripts/valider_pretir.py`.
6. **Rapport de fusion & validation finale :** `docs/RAPPORT_FUSION_RC5.md` et `data/digests/banc_fusion_rc5.json` (branches sources `feat/simulation-research` et `labo-mesure` ainsi que la PR #1 brouillon préservées intactes).
7. **Chantiers d'après fusion (fusionnés dans `main` le 24 déc. 2026) :** registre des mesures (branche `registre`, `scripts/labo.py consulter`), catalogue des questions, lecture des résultats, contrôle des bots et journal des essais. Ordre et avancement : `docs/FEUILLE_DE_ROUTE_APRES_FUSION.md`. La campagne complète du 24 déc. 2026 (commit `9ece71d`, 66 754 parties et onze mesures du labo) est versée au registre ; son analyse part de `docs/LECTURE_CAMPAGNE_9ece71d.md`. L'analyse est terminée (24 déc. 2026) : le gel est levé, les deux défauts d'instruments sont corrigés, et `scripts/labo.py bouge` donne le rapport « ce qui a bougé » entre deux versions.
8. **« La Clairière aux Racines » est adoptée (auteur, 24 déc. 2026) et active par défaut** dans `main` (fusion du 25 déc. 2026) : nouveau Cœur, nouveau Tapir, nouvelle Termitière. Mesurée après contre-expertise par une autre IA (16 tirs, 173 184 parties) : `docs/ESSAI_CLAIRIERE_AUX_RACINES.md`. Parties témoins régénérées (594 sur 649 ont changé). Le jeu v1.0-rc5 reste jouable en option. À cette étape, la campagne complète est rejouée sur le jeu adopté (25 déc. 2026, avant les quatre adoptions du point 9 ; `docs/LECTURE_CAMPAGNE_CLAIRIERE.md`) ; les mesures de l'ancien jeu restent au registre comme historique. Bilan des chantiers : `docs/BILAN_APRES_FUSION.md`.
9. **Socle candidat `v1.0-rc` gelé sur `main` le 26 déc. 2026 (`71a3dcf`) :** Clairière, Dossier 2ter simplifié, Volet 3A, Volet 3B profil 6, pré-choix du dé des Oiseaux (Volet 4A) et Lexique v1.0 (Volet 4B). Détail et retour aux jeux d'avant (quatorze options) : `AGENTS.md`, section 1, points 8 à 10. **La campagne n'est pas rejouée sur ce socle :** aucune mesure du registre n'est à jour, le contrôle des bots attend un banc. La « Phase 0 » qui prépare la grande campagne pré-v1.0 est sur les branches `phase0-*`, non fusionnées au 27 déc. 2026.

## Commandes usuelles
```bash
# Loupe rapide (locale, avec cache et jeton de rejeu)
uv run python scripts/labo.py etude confirmation --pairs 4

# Balance rapide (locale, budget plafonné à 180 s)
uv run python scripts/labo.py comparer --variante forbid_infiltrer=true --question "L'Infiltration sert-elle ?"

# Tir à la demande (GitHub Actions sous PyPy 3.11)
uv run python scripts/tir.py demander NOM -- <commande du labo>
uv run python scripts/tir.py lire NOM

# Campagne sur amazonia-vm (PyPy 3.11)
git pull --ff-only origin main && ./scripts/run_campagne_v1_0_rc1_vm.sh --agile --workers 8
```
