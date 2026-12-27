# Rapport Phase 0 — C4 (Porte 0) : Réunion des 3 familles & référence PyPy 3.11

- **Branche candidate :** `phase0-c4-porte0` (**non poussée sur `main`**)
- **Références préservées intactes :** `origin/main` = `d1ceb0c`, `origin/registre` = `9cca134`, `origin/phase0-famille3-bots` = `432f844`
- **Commits de la branche :**
  - Base : `5c3c4a5` (`phase0-c3-angles-morts` : C1 + C2 + C3)
  - Commit 1 : `f721516` — `bots(b4): place neutre sans bonus pour le meilleur Gardien volontaire actif` (**CONSERVÉ**, `Δ = +0.0102` arbre ≥ `-0.05`)
  - Fusion `origin/main` (`d1ceb0c`) : `3a8ddba`
  - Commit 2 : `ffcb996` — `chore(porte0): synchronisation main (d1ceb0c) et fusion de phase0-famille3-bots (432f844)` (Arbitrages 1A & 2A)
  - Commit 3 : `tests(porte0): scellement des temoins Porte 0 (591 moteur intacts) et rapport phase0_c4_porte0`
- **Salve PyPy 3.11 distante (sans écriture sur `origin/registre`) :** GitHub Actions run `52091947596` (`PyPy 3.11.17`, branche temporaire `salve/phase0-c4` supprimée en fin de mission)
  - Volet 1 : benchmark 1 cœur (`12` parties/taille × 4 tailles × 5 profils, warm-up 2 parties ignorées, `x4_seeds=4`)
  - Volet 2 : 394 départs × 4 graines = `1 576` parties par profil (`15 760` parties officielles, 16 shards principaux + 16 shards `B6_ROLLOUT_X4`)
  - Volet 3 : `banc_commun` complet + 5 épreuves de contrôle + symétrie 9/9 + AST/étanchéité + inertie `labo.py` + 4 instruments C2 × `B6_ROLLOUT` (`2 525.4 s`)
- **Sondes d'angles morts C3 :** `sonde_coeur_atele=False`, `sonde_gardiens_v1=False`, `sonde_clairiere_audace=False` (éteintes par défaut).

## 1. Contrôles bloquants de la Porte 0

| Contrôle | Verdict | Détail vérifié |
| --- | :---: | --- |
| Fusion propre `origin/main` (`d1ceb0c`) + `origin/phase0-famille3-bots` (`432f844`) | OK | Ascendance Git préservée (`3a8ddba`, `ffcb996`) ; `scripts/labo.py` conserve l'alerte `consulter` et les 4 sous-commandes C2 paresseuses ; `AGENT_KINDS` énumère `STYLE_CLAIRIERE` et `B6_ROLLOUT*` (Arbitrage 1A) ; 3e famille `deroulement` distincte dans `campaigns/labo.py` (Arbitrage 2A) |
| `engine/`, `contracts/`, `docs/sources_v9/` intacts vs `d1ceb0c` / `71a3dcf` | OK | `git diff d1ceb0c -- engine/ contracts/ docs/sources_v9/` et `git diff 71a3dcf -- engine/ contracts/ docs/sources_v9/` strictement vides |
| `bots/famille3.py` intact vs `432f844` | OK | `git diff 432f844 -- bots/famille3.py` strictement vide ; `0` import `bots.valuation/agents/search/beliefs`, `0` identifiant `#01..#30` dans `bots/*.py` |
| `origin/main` (`d1ceb0c`) et `origin/registre` (`9cca134`) non modifiés | OK | Vérifié via `git ls-remote origin` en clôture ; aucune branche `tir/...` créée |
| 591 témoins `moteur` + `B0`/`B1`/`B2` intacts dans `tests/temoins_rc5.json` | OK | `moteur` : `591/591` (`0` diff) ; `B0_` : `0` diff ; `B1_DEBUTANT` : `0/12` diff ; `B2_FAMILIAL` : `0/12` diff ; `62` témoins `bots` (`10` modifiés/ajoutés, `_X2`/`_X4` sur 1 témoin 3J chacun) ; `tests/test_temoins_rc5.py` = `37.82 s` CPython (vs `46.51 s` avant compactage) |
| `verify_lot.py` (7/7 portes) + `pytest` complet + `ruff` + `pyright` + `build_ai_context.sh` | OK | `ruff check .` vert, `pyright` 0 erreur, `build_ai_context.sh` vert (`repo-context.txt` 1,1 Mo, 34 fichiers, 3 885 mesures), `pytest` complet vert en lots locaux + `verify_lot.py` 7/7 vert d'un seul tenant sur CI (`salve/phase0-c4`) |
| Inertie `0.000` de `labo.py` & compatibilité C2 × `B6_ROLLOUT` | OK | `labo.py comparer` n'importe pas `instruments` (`0.000`, `IDENTIQUE`) ; 4/4 instruments C2 verts avec `--bot B6_ROLLOUT` sous CPython et PyPy 3.11 (`ablation` 18,5 s, `sonde-enjeux` 81,4 s, `equilibre-recale` 29,7 s, `dramaturgie` 10,8 s) |
| Symétrie chirale et rotationnelle (`0.000`) | OK | `9/9` profils verts (`B0..B4`, `STYLE_CLAIRIERE`, `B6_ROLLOUT`, `B6_ROLLOUT_X2`, `B6_ROLLOUT_X4`) |
| **5 épreuves de contrôle des bots** (`docs/CONTROLE_DES_BOTS.md`) | **4/5 OK · 1 ALERTE** | `attentif_moins_familial` `+12.52` (OK), `ecart_attentif_expert` `1.56` (OK), `regret_attentif_moins_hasard` `-0.03` (OK), `meme_jeu` `591/591` (OK) ; **`ALERTE` `tuile_la_moins_batie` : `#15 Le Colibri` = `16.4 %` (`max(B3, B4)`, seuil `< 20 %`)**, corroboré à `17.2 %` par `B6_ROLLOUT` (`STYLE_CLAIRIERE` : `21.9 %`) |

## 2. Tableau 1 — Débit PyPy 3.11 par taille (`1` cœur runner GitHub Actions)

- Exécution : `PyPy 3.11.17`, `4` vCPUs/runner, `12` parties par taille (`6 NORMAL + 6 DIFFICILE`, pondération 394 départs : `40×3J, 90×4J, 144×5J, 120×6J`).
- Seuil `x4_seeds` déclenché : **`4`** (couverture intégrale `394 × 4 = 1 576` parties pour `B6_ROLLOUT_X4`).

| Profil | 3J (ms/p · p/s/c) | 4J (ms/p · p/s/c) | 5J (ms/p · p/s/c) | 6J (ms/p · p/s/c) | Pondéré (ms/p · p/s/c) | 1 576 p. (8×1c / 16×1c) | 1 576 p. (8×4c / 16×4c) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `B3_ATTENTIF` | 57.9 · 17.26 | 88.2 · 11.33 | 139.7 · 7.16 | 125.8 · 7.95 | 115.4 · 8.67 | 23 s / 11 s | 6 s / 3 s |
| `B4_EXPERT` | 232.5 · 4.30 | 355.4 · 2.81 | 411.6 · 2.43 | 496.8 · 2.01 | 406.5 · 2.46 | 80 s / 40 s | 20 s / 10 s |
| `B6_ROLLOUT` | 545.9 · 1.83 | 681.6 · 1.47 | 823.2 · 1.22 | 1191.3 · 0.84 | 874.8 · 1.14 | 172 s / 86 s | 43 s / 22 s |
| `B6_ROLLOUT_X2` | 755.2 · 1.32 | 1092.1 · 0.92 | 1363.2 · 0.73 | 2162.5 · 0.46 | 1483.0 · 0.67 | 292 s / 146 s | 73 s / 36 s |
| `B6_ROLLOUT_X4` | 1217.9 · 0.82 | 1813.2 · 0.55 | 2374.3 · 0.42 | 3853.4 · 0.26 | 2579.2 · 0.39 | 508 s / 254 s | 127 s / 64 s |

## 3. Tableau 2 — Verdict du slot neutre Gardien V1 chez `B4_EXPERT` (Commit 1 `f721516`)

- **Comparaison strictement appariée (`5c3c4a5` `AVANT` vs `f721516` `APRÈS`) :** `1 576` paires (`394` départs × `4` graines).
- **Règle de non-régression :** conserver si `delta_score_officiel >= -0.05` arbre.
- **Résultat :** `Δ score officiel = +0.0102` arbre (`IC95 [-0.0296 ; +0.0499]`), `Δ act. Gardiens vol./p. = +0.0330`, `64` parties modifiées sur `1 576` → **`CONSERVE`**.

| Variante | Parties | Act. Gardiens vol./p. | Score moy. (arbres / %) | 20 % pires parties (arbres / %) | Tour 7 | Éveil | Sommeil | Décision |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | :---: |
| `AVANT` (`5c3c4a5`) | 1576 | 0.18 | 34.23 (63.9 %) | 20.51 (44.3 %) | 73.9 % | 3.8 % | 22.3 % | Référence |
| `APRÈS` (`f721516`) | 1576 | 0.21 | 34.24 (63.9 %) | 20.52 (44.4 %) | 74.2 % | 3.4 % | 22.4 % | **CONSERVÉ** (`+0.0102`) |

## 4. Tableau 3 — Photographie de référence Porte 0 des 3 familles (`394` départs × `4` graines)

| Profil | Diff | N | Score moy. (arbres / %) | 20 % pires (arbres / %) | Tour 7 | Éveil | Sommeil | BGA/t (moy. / 6J) | Manip./p. | Gard. vol./p. |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `B0_UNIFORME` | NORMAL | 788 | 20.25 (37.6 %) | 11.60 (25.4 %) | 99.7 % | 0.0 % | 0.3 % | 2.90 / 2.92 | 318.8 | 0.16 |
| `B0_UNIFORME` | DIFFICILE | 788 | 16.45 (30.6 %) | 9.25 (20.1 %) | 99.7 % | 0.0 % | 0.3 % | 2.90 / 2.93 | 321.9 | 0.15 |
| `B0_UNIFORME` | GLOBAL | 1576 | 18.35 (34.1 %) | 10.19 (21.8 %) | 99.7 % | 0.0 % | 0.3 % | 2.90 / 2.93 | 320.3 | 0.15 |
| `B1_DEBUTANT` | NORMAL | 788 | 23.26 (43.4 %) | 13.84 (30.4 %) | 100.0 % | 0.0 % | 0.0 % | 2.85 / 2.85 | 308.7 | 0.00 |
| `B1_DEBUTANT` | DIFFICILE | 788 | 19.42 (36.1 %) | 11.48 (25.4 %) | 100.0 % | 0.0 % | 0.0 % | 2.84 / 2.86 | 309.9 | 0.00 |
| `B1_DEBUTANT` | GLOBAL | 1576 | 21.34 (39.8 %) | 12.37 (27.0 %) | 100.0 % | 0.0 % | 0.0 % | 2.85 / 2.86 | 309.3 | 0.00 |
| `B2_FAMILIAL` | NORMAL | 788 | 25.80 (48.0 %) | 15.25 (33.4 %) | 98.6 % | 0.0 % | 1.4 % | 3.88 / 3.94 | 339.3 | 0.01 |
| `B2_FAMILIAL` | DIFFICILE | 788 | 20.78 (38.7 %) | 12.40 (27.2 %) | 99.6 % | 0.0 % | 0.4 % | 3.84 / 3.92 | 339.2 | 0.01 |
| `B2_FAMILIAL` | GLOBAL | 1576 | 23.29 (43.3 %) | 13.44 (29.1 %) | 99.1 % | 0.0 % | 0.9 % | 3.86 / 3.93 | 339.3 | 0.01 |
| `B3_ATTENTIF` | NORMAL | 788 | 37.64 (70.0 %) | 23.47 (53.0 %) | 82.1 % | 0.1 % | 17.8 % | 4.60 / 4.85 | 329.7 | 2.92 |
| `B3_ATTENTIF` | DIFFICILE | 788 | 32.82 (60.9 %) | 19.31 (44.0 %) | 74.7 % | 0.1 % | 25.1 % | 4.58 / 4.88 | 328.2 | 2.29 |
| `B3_ATTENTIF` | GLOBAL | 1576 | 35.23 (65.4 %) | 21.02 (47.3 %) | 78.4 % | 0.1 % | 21.4 % | 4.59 / 4.86 | 328.9 | 2.61 |
| `B4_EXPERT` | NORMAL | 788 | 37.57 (70.1 %) | 23.57 (52.1 %) | 72.1 % | 3.7 % | 24.2 % | 4.10 / 4.30 | 291.2 | 0.19 |
| `B4_EXPERT` | DIFFICILE | 788 | 30.92 (57.7 %) | 18.71 (40.9 %) | 76.4 % | 3.0 % | 20.6 % | 4.10 / 4.29 | 305.0 | 0.22 |
| `B4_EXPERT` | GLOBAL | 1576 | 34.24 (63.9 %) | 20.52 (44.4 %) | 74.2 % | 3.4 % | 22.4 % | 4.10 / 4.29 | 298.1 | 0.21 |
| `STYLE_CLAIRIERE` | NORMAL | 788 | 34.36 (63.9 %) | 20.59 (46.0 %) | 68.7 % | 24.9 % | 6.5 % | 4.38 / 4.61 | 317.2 | 2.23 |
| `STYLE_CLAIRIERE` | DIFFICILE | 788 | 29.50 (54.8 %) | 17.29 (38.2 %) | 68.5 % | 21.3 % | 10.2 % | 4.39 / 4.64 | 322.5 | 2.11 |
| `STYLE_CLAIRIERE` | GLOBAL | 1576 | 31.93 (59.4 %) | 18.58 (40.9 %) | 68.6 % | 23.1 % | 8.3 % | 4.39 / 4.62 | 319.9 | 2.17 |
| `B6_ROLLOUT` | NORMAL | 788 | 38.36 (71.3 %) | 23.64 (53.8 %) | 69.2 % | 0.4 % | 30.5 % | 4.40 / 4.66 | 296.3 | 2.77 |
| `B6_ROLLOUT` | DIFFICILE | 788 | 32.41 (60.0 %) | 19.06 (43.2 %) | 69.8 % | 0.8 % | 29.4 % | 4.45 / 4.72 | 309.1 | 3.18 |
| `B6_ROLLOUT` | GLOBAL | 1576 | 35.39 (65.7 %) | 20.94 (46.8 %) | 69.5 % | 0.6 % | 29.9 % | 4.43 / 4.69 | 302.7 | 2.98 |
| `B6_ROLLOUT_X2` | NORMAL | 788 | 39.80 (73.9 %) | 24.89 (56.6 %) | 61.0 % | 1.0 % | 37.9 % | 4.38 / 4.60 | 285.6 | 2.70 |
| `B6_ROLLOUT_X2` | DIFFICILE | 788 | 33.74 (62.7 %) | 20.68 (45.9 %) | 62.6 % | 1.1 % | 36.3 % | 4.44 / 4.71 | 295.5 | 3.17 |
| `B6_ROLLOUT_X2` | GLOBAL | 1576 | 36.77 (68.3 %) | 22.33 (49.6 %) | 61.8 % | 1.1 % | 37.1 % | 4.41 / 4.66 | 290.6 | 2.93 |
| `B6_ROLLOUT_X4` | NORMAL | 788 | 41.47 (77.0 %) | 25.56 (58.9 %) | 51.9 % | 1.8 % | 46.3 % | 4.40 / 4.63 | 268.7 | 2.62 |
| `B6_ROLLOUT_X4` | DIFFICILE | 788 | 35.19 (65.4 %) | 21.56 (48.2 %) | 53.7 % | 1.4 % | 44.9 % | 4.49 / 4.72 | 283.3 | 3.01 |
| `B6_ROLLOUT_X4` | GLOBAL | 1576 | 38.33 (71.2 %) | 23.20 (52.0 %) | 52.8 % | 1.6 % | 45.6 % | 4.44 / 4.68 | 276.0 | 2.81 |

## 5. Détail du Volet 3 — 5 épreuves de contrôle & signal sur `#15 Le Colibri`

```text
Contrôle des bots sur banc-complet-phase0-c4 : 1 alerte(s) sur 4 épreuves.
[feu vert] Bot attentif moins joueur familial : 12.52 [11.78 ; 13.27] — alerte si moins de 8 arbres
[feu vert] Écart entre bot attentif et bot expert : 1.56 (le bot attentif devant) — alerte si plus de 3 arbres
[ALERTE] Tuile la moins bâtie, chez celui des deux bons bots qui la bâtit le plus : 16.40 (tuile #15) — alerte si moins de 20 % des parties
[feu vert] Première pose : regret du bot attentif, moins celui du hasard : -0.03 (0.15 contre 0.18) — alerte si plus de 0 arbre
Même jeu que les parties témoins du moteur : oui.
Banc : taille complet, commit e5623b2, PyPy 3.11.17.
```

### Tuiles les moins bâties sur `banc_echelle` (`max(B3, B4) < 35 %`, `128` tables éligibles/tuile)

| Tuile | `B3_ATTENTIF` | `B4_EXPERT` | `STYLE_CLAIRIERE` | `B6_ROLLOUT` | `max(B3, B4)` | Lecture |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| `#15` | 16.4 % | 0.8 % | 21.9 % | 17.2 % | 16.4 % | **ALERTE (< 20 %)** — Le Colibri, évitée par les 3 familles |
| `#14` | 25.8 % | 5.5 % | 24.2 % | 28.9 % | 25.8 % | Au-dessus du seuil |
| `#13` | 26.6 % | 6.2 % | 26.6 % | 25.8 % | 26.6 % | Au-dessus du seuil |
| `#07` | 26.6 % | 18.8 % | 100.0 % | 46.9 % | 26.6 % | Au-dessus du seuil — Le Tapir |

*Décision Porte 0 :* aucun bot ni aucune règle n'a été altéré pour masquer `#15 Le Colibri`. Le fait que la 3e famille indépendante (`B6_ROLLOUT` : `17.2 %`) converge avec `B3_ATTENTIF` (`16.4 %`) et `B4_EXPERT` (`0.8 %`) en fait un signal de conception authentique à instruire en Phase 1.

### Épreuve de la première pose (`n_cas = 1 076`)

| Profil | Regret moyen (arbres) | IC 95 % | Regret plafond (arbres) |
| --- | ---: | :---: | ---: |
| `B0_UNIFORME` | 0.183 | `[0.150 ; 0.217]` | 0.392 |
| `B3_ATTENTIF` | 0.152 | `[0.119 ; 0.185]` | 0.360 |
| `STYLE_CLAIRIERE` | 0.150 | `[0.118 ; 0.183]` | 0.359 |
| `B4_EXPERT` | 0.145 | `[0.113 ; 0.176]` | 0.353 |
| `B6_ROLLOUT` | 0.131 | `[0.101 ; 0.162]` | 0.340 |

### Compatibilité croisée C2 × `B6_ROLLOUT` (PyPy 3.11) & famille

- Famille déclarée par `campaigns/labo.py` pour `B6_ROLLOUT` : **`deroulement`**
- Inertie `labo.py comparer` (`instruments` non importé, écart `0.000`) : **`OK`**
- Isolation AST `bots/famille3.py` & zéro `#NN` dans `bots/*.py` : **`OK`**
- `scripts/labo.py ablation --bot B6_ROLLOUT` : **`OK`** (18.50 s)
- `scripts/labo.py sonde-enjeux --bot B6_ROLLOUT` : **`OK`** (81.39 s)
- `scripts/labo.py equilibre-recale --bot B6_ROLLOUT` : **`OK`** (29.67 s)
- `scripts/labo.py dramaturgie --bot B6_ROLLOUT` : **`OK`** (10.77 s)
