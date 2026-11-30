# AMAZONIA DOC STUDIO — Référentiel Fonctionnel & Technique (`v7.0` SSOT)

> **Usage IA (Pièce Jointe de Prompt)** : Ce document décrit l'architecture SSOT `v7.0` (épuration ludique sur piste `P5_12233`, Piste-horloge à `90°`, Dépôt de Sabotage, Piège d'accalmie, Repousse visuelle, 8 Verbes du Cœur, 18 invariants `INV-01..18`, 30 tuiles actives vérifiées et garde-fous automatiques d'**Amazonia Doc Studio**). Toute modification proposée par une IA doit éditer les contrats de `contracts/`, exécuter `uv run python scripts/build_studio_artifacts.py` et passer `uv run python verify_lot.py` à 100 % au vert.

---

## 1. Identité & Rôle dans l'Écosystème

- **Projet** : *Amazonia : Dernier Rempart* — Jeu de société coopératif asymétrique à communication muette (`3` à `6` joueurs, `8` tours max en `2` Actes).
- **Socle éditorial, noyau PyPy & tuiles actif** : **`v7.0` (`schema_version: "7.0.0"`)** — *Source Unique de Vérité `docs/sources_v7/regles_v7.md` & `docs/sources_v7/tuiles_v7.md` sur châssis unique `P5_12233` (`11 × N`, Bulldozer sur la parcelle 2 / Abatteuse sur la parcelle 3)*.
- **Archives sanctuarisées** :
  - Archives historiques intactes et vérifiées par SHA-256 : `contracts/v6_5_socle_locks.sha256` (`rules_canon_v6_5.json`, `physical_and_edge_invariants_v6_5.json`, `tiles_canon_v6_5.json`, `archive/effects_v6_5/`), `contracts/v6_4_socle_locks.sha256`, `contracts/v6_2_socle_locks.sha256`, `contracts/tiles_canon_v6_3.json`, `contracts/panels/panel_{1,2,3}.json`.
  - L'archive `v6.5` reste consultable en lecture seule dans l'Explorateur (`📦 Archive v6.5 (Atomique)`).
- **Dépôt & Hébergement** :
  - GitHub : `https://github.com/antoineacquaviva/amazonia-sim-lab` (`docs/`)
  - Production (GitHub Pages) : `https://antoineacquaviva.github.io/amazonia-sim-lab/`
- **Architecture Source Unique de Vérité (SSOT `v7.0`)** :
  1. `contracts/rules_canon_v7_0.json` : contrat formel typé du Cœur `v7.0` (châssis `P5_12233` départ décalé `BULLDOZER_P2_ABATTEUSE_P3`, Réglette commutable sur 3 profils `PROFIL_A_V7` [défaut `1/4 Sur place · 2/5 Derrière · 3/6 Devant (+ avancée)`] / `PROFIL_B_MEDIAN` / `PROFIL_C_V65`, lexique des **8 Verbes du Cœur**, matériel fini recto-verso `11 × N`, Dépôt de Sabotage à 2 places et pile de `4` Sabotages, Piège personnel + Piège d'accalmie, Oiseau servi en dernier + Vigie sans polarité, Piste-horloge directe à `90°`, Chant glissant les Rêves, Repousse visuelle au ménage Tours 1–7, fins anticipées Sommeil et Éveil « La Forêt tient » en Acte 2).
  2. `contracts/physical_and_edge_invariants_v7_0.json` : registre permanent des **18 invariants** (`INV-01` à `INV-18`, catégories `MATERIEL`, `CAS_LIMITE`, `GOUVERNANCE`) avec assertions vérifiables dans le livret joueur (`data-inv="INV-XX"`).
  3. `contracts/tiles_canon_v7_0.json` & `contracts/tiles_canon_v7_0.schema.json` : catalogue Canon `v7.0` (`30` emplacements bi-composants `tuile_plateau` + `carte_joueur` + `verso_repousse`, `28` pictogrammes unifiés, `30/30` `ACTIVE_VERIFIED`, témoins exécutables `OK`, `0` erreur de schéma strict et `197` assises `OK` sous `scripts/audit_197.py`).
  4. `contracts/tiles_canon_v6_5.json`, `contracts/tiles_canon_v6_4.json`, `contracts/tiles_canon_v6_3.json`, `contracts/panels/panel_{1,2,3}.json` & `contracts/tiles_canon_v6_2.json` : archives consultables en lecture seule dans l'Explorateur (`Archive v6.5`, `Archive v6.4`, `Archive v6.3 (Passe 1)`, `Archive v6.2` et `Archives Duel P1·P2·P3`).
  5. **Compilateur dérivé unique** (`scripts/build_studio_artifacts.py`) : génère sans aucune constante métier codée en dur les fichiers dérivés `v7.0` (`docs/data/canon_v7_0_data.js`, `docs/data/catalog_v7_0.json`, `docs/data/spec_formelle_v7_0.json`, `data/spec_bundle_v6_0.json`, `data/studio_lock.json`) ainsi que les couches archives (`docs/data/*_v6_5.*`, `docs/data/*_v6_4.*`, `docs/data/*_v6_0.*`, `docs/data/panels_v6_3_data.js`).

---

## 2. Le Socle `v7.0` & les 18 Invariants (`INV-01` à `INV-18`)

### 2.1. Matériel fini, réversible et auto-vérifiant
- **Arbres / Souches (`INV-01`)** : dotation finie exacte de `11 × N` pions uniques recto-verso (`Arbre debout` / `Souche`) répartis sur `5` parcelles gravées `1-2-2-3-3` (départ décalé : Bulldozer sur la parcelle 2, Abatteuse sur la parcelle 3). L'Abatteuse couche tous les Arbres en Souches sans retirer les Souches ; le Bulldozer couche 1 Arbre puis retire toutes les Souches ; la Repousse retourne au décompte final les Souches survivantes selon les versos `[1]`, `[2]` ou `[1+1]`.
- **Jetons Puissance (`INV-02`)** : pièces recto-verso `Rouge (+1)` / `Bleu Surchauffe (−1)`. **Refroidir** = retourner 1 Rouge existant sur sa face Bleu Surchauffe (jamais posé à sec).
- **Défenseurs & Parades (`INV-03`, `INV-04`, `INV-13`)** : 2 pions recto-verso (`Réflexion` / `Définitif`) par joueur (chez `H` : `1 Tambour` et `1 Chant` recto-verso). 1er pion posé directement face `Définitif`, 2e pion posé face `Réflexion` puis figé sur `Définitif` (clôture à `N−1` joueurs validés). Une Parade couche sur place les Défenseurs engagés (qui tiennent toujours contre une 2e frappe sur cette parcelle ce tour).
- **Piège personnel & Piège d'accalmie (`INV-04`, `INV-15`)** : maximum `1` jeton Piège posé par rayon ; en fin d'attaques, une parcelle contenant `0` machine et au moins `2` Défenseurs debout (Insectes comptés uniquement avec `M2`) pose gratuitement `1` Piège d'accalmie.

### 2.2. Dépôt de Sabotage, Sac opaque & Oiseau Vigie
- **Dépôt de Sabotage & Sac opaque (`INV-05`, `INV-06`)** : 2 places de Dépôt de Sabotage + pile finie de `4` jetons Sabotage (`2` dans le sac à 3J, `1` à 4–6J ; maximum `4` jetons `Écaille` avec les Rêves). À 3 joueurs, un bonus libère `1` pion debout en forêt pour les Constructions et le Dépôt de Sabotage à 2 Défenseurs. En pénurie de sac, départage déterministe dans l'ordre du tour, **Oiseau toujours servi en dernier**.
- **Oiseau & Vigie (`INV-07`, `INV-17`)** : chaque joueur lance `2` dés `1–6` sous paravent fermé. L'Oiseau (`O`) pioche `2` jetons en dernier, en garde `1` et remet l'autre au sac, choisit librement lequel de ses `2` dés est retenu (son dé écarté reste visible jusqu'au ménage pour `G12`), et place sa **Vigie** sans polarité au pied d'un rayon ou face à un rang `1–6` (« désigné par la Vigie »).

### 2.3. Supports fixes, Réglette 3 profils, Piste-horloge & Repousse
- **Réglette commutable & zéro mémoire (`INV-08`, `INV-12`)** : bandelette d'Acte réversible (`Acte 1` Charge 1–3 / Assaut 4–6 ; `Acte 2` Assaut 1–3 / Charge 4–6). Profil par défaut **`PROFIL_A_V7`** (`1/4 Sur place · 2/5 Derrière · 3/6 Devant (+ avancée)`), commutable en simulation vers `PROFIL_B_MEDIAN` (`1/4 Sur place · 2/5 Devant · 3/6 Derrière`) et `PROFIL_C_V65` (`1/4 Devant · 2/5 Sur place · 3/6 Derrière`). Zéro modificateur de rang, frappes dans le vide nulles, saut radial des Routes Forestières.
- **Piste-horloge directe à `90°` (`INV-09`, `INV-10`)** : 6 icônes fixes `[Sabotage · Rêve · Insecte | Piégeage · Parade · Alerte]`, 1 face unique par Gardien, inclinaison à `90°` lors de l'activation (`1` max/tour sauf `G4`). `Rêve` s'allume à chaque Rêve défendu résolu ; `Insecte` s'allume aussi à chaque Production d'un Nid défendu.
- **Chant (`H`), Repousse visuelle & Ratissage (`INV-11`, `INV-14`, `INV-18`)** : le pion **Chant** glisse son Rêve d'`1` rang libre à gauche dès qu'il ne reste aucune mobile active sur son rang après résolution (même à `0` machine étouffée). Au ménage (Tours 1–7), max `1` tuile construite/joueur retourne en frontière sur son **verso Repousse sans texte** (`[1]`, `[2]`, `[1+1]`, symétrie exacte `[1, 1, 1+1, 1+1, 2]` par Peuple) sans bloquer le Sommeil. Le **Ratissage** frappe toujours la **dernière parcelle survivante** du rayon.
- **Fins anticipées en Acte 2 (Tours 5–8) (`INV-10`, `INV-16`)** : **Sommeil** (`1–2` ou `1–2–3`) et **Éveil « La Forêt tient »** (Tours 5–7 : `≥ A + 1` Gardiens présents en piste ET marqueur de Tour resté droit, le marqueur de Tour s'inclinant à `90°` dès la 1re frappe sur parcelle réelle ni parée ni piégée du tour).
- **Lexique officiel des 8 Verbes du Cœur** : **Étouffer**, **Refroidir**, **Reculer**, **Altérer**, **Semer**, **Glisser**, **Replanter**, **Soutenir**.

---

## 3. Architecture Technique & Périmètre UI (`docs/`)

```text
contracts/
├── rules_canon_v7_0.json                  # SSOT Cœur v7.0 (3 profils Réglette, P5_12233, 8 Verbes, Horloge 90°, Repousse)
├── physical_and_edge_invariants_v7_0.json # Registre permanent INV-01..INV-18 v7.0
├── tiles_canon_v7_0.json                  # Catalogue Canon v7.0 (30 tuiles, 28 pictos, versos Repousse, 197 assises OK)
├── tiles_canon_v7_0.schema.json           # Schéma JSON strict v7.0
├── studio_rules_guards.json               # Garde-fous lexicaux & termes retirés v6.4 / v6.5 / v7.0
├── kernel_locks.sha256                    # Empreintes SHA-256 noyau PyPy v7.0
├── v7_0_socle_locks.sha256                # Empreintes SHA-256 contrats SSOT v7.0
├── v6_5_socle_locks.sha256                # Empreintes SHA-256 archive v6.5 (intact)
├── v6_4_socle_locks.sha256                # Empreintes SHA-256 archive v6.4 (intact)
├── v6_2_socle_locks.sha256                # Empreintes SHA-256 archive v6.2 (intact)
└── panels/panel_{1,2,3}.json              # Archives Duel P1·P2·P3 (lecture seule)

scripts/
├── build_studio_artifacts.py              # Compilateur dérivé unique (contracts/ -> docs/data/ + data/)
├── tiles_v6_3_schema.py                   # Validateur strict v6.3 / v6.4 / v6.5 / v7.0
└── audit_197.py                           # Auditeur mathématique 197 assises (v6.x & v7.0 complet)

docs/
├── index.html                             # SPA statique sans bundler (file:// & HTTPS), châssis v7.0
├── explorer_v6_3.js                       # Explorateur Bi-Composant v7.0.0 (Canon v7.0 + 28 pictos + Repousse + Archive v6.5)
├── explorer_v6_3.css                      # Design system Canon v7.0 / Simulateur / Tiroirs / Archives
├── sources_v7/regles_v7.md                # Source éditoriale v7.0 (règles & 18 invariants)
├── sources_v7/tuiles_v7.md                # Source éditoriale v7.0 (30 tuiles & 28 pictogrammes)
├── AMAZONIA_STUDIO_CONTEXT.md             # Présent référentiel
└── data/
    ├── canon_v7_0_data.js                 # Dérivé JS actif v7.0 (8 Verbes, Cœur, 18 INV, 28 pictos, Canon 30 + Archives v6.5/v6.4/v6.3)
    ├── catalog_v7_0.json                  # Miroir JSON dérivé v7.0
    ├── spec_formelle_v7_0.json            # Contrat formel dérivé v7.0
    ├── livret_v6_0.js                     # Livret joueur modulaire v7.0 (LIVRET_SCHEMA_VERSION = "7.0.0", INV-01..18)
    ├── amazonia_data_v6_0.js              # Dérivé JS (VERSION_CHANGELOG[0] = v7.0, CHASSIS v7.0 P5_12233, Archive v6.2)
    ├── canon_v6_5_data.js                 # Archive JS v6.5 (lecture seule)
    ├── canon_v6_4_data.js                 # Archive JS v6.4 (lecture seule)
    └── panels_v6_3_data.js                # Archive JS Duel P1·P2·P3
```

- **4 Vues synchronisées** : `1. Livret Didactique` (`v7.0`, 8 Verbes du Cœur, 18 `data-inv`, filtrage dynamique par table `3..6J`), `2. Explorateur & Canon v7.0` (ouverture par défaut sur les 30 tuiles `Canon v7.0` avec Radar 197 **`✅ Équilibre OK`**, versos Repousse visuels, 28 pictogrammes, édition locale & export `tiles_canon_v7_0.json`, Simulateur de Table `3..6J`, et accès lecture seule `Archive v6.5`, `Archive v6.4`, `Archive v6.3 (Passe 1)`, `Archive v6.2` et `Archives Duel P1·P2·P3`), `3. Évolutions & Arbitrages` (`v7.0` en tête), `4. Spec & JSON` (manifeste `7.0.0` + 8 Verbes du Cœur).

---

## 4. Règles d'Or de Maintenance
1. **SSOT d'abord** : modifier `contracts/*_v7_0.json` puis exécuter `uv run python scripts/build_studio_artifacts.py`.
2. **Tableau de conservation `INV-01..INV-18`** : obligatoire avant toute condensation/refonte du livret (`data-inv="INV-XX"`).
3. **Porte de validation** : `uv run python verify_lot.py` doit passer à **`10/10` portes vertes** (SHA-256 noyau/socle `v6.2`/`v6.4`/`v6.5`/`v7.0`, AST, zéro API LLM, cohérence Studio `v7.0`, linter & audit `197` assises `v6.2`/`v6.3`/`v6.4`/`v6.5`/`v7.0`, scanner anti-vestiges & termes retirés `v6.4`/`v6.5`/`v7.0`, `ruff`, `pyright`, `pytest`, fuzzer PyPy `mem_debt == 0`).
4. **Campagne comparative Réglette A/B/C** : manifestes prêts dans `campaigns/manifests/comparatif_reglette_v7_0.json` (campagne complète Cloud) et `campaigns/manifests/smoke_comparatif_reglette_v7_0.json` (smoke test local rapide).
