# Bilan comparatif Phase 0 — C1 (PyPy 3.11)

- **Référence `AVANT` :** `71a3dcf`
- **Branche `APRÈS` :** `phase0-c1-bots-clairiere` (`e813635` / `5e80eea` / `65f98f2`)
- **Exécution distante :** GitHub Actions run `52070933443` (8 runners parallèles PyPy 3.11 + fusion, 4 graines appariées par départ canonique = 1 576 parties par profil sur les 394 départs)

## 1. Contrôles d'intégrité

- `git diff 71a3dcf -- engine/ contracts/` vide : **OUI** (aucun octet modifié dans `engine/`, `contracts/`, `docs/sources_v9/` ni `tests/temoins_rc5.json`).
- Écart `B3_ATTENTIF` (Commit 1 `e813635` vs `71a3dcf`) sur les **133 tables sans `#07 Le Tapir`** (266 départs × 4 graines = 1 064 paires) : **0 / 1 064** paires divergentes (**écart = `0.000`** exact).
- Écart des **styles existants** (Commit 3 `65f98f2` vs Commit 2 `5e80eea`) sur les 394 départs : **0 / 394** divergentes (**écart = `0.000`** exact) pour chacun des 8 styles (`STYLE_REMPART`, `STYLE_SPRINTEUR`, `STYLE_JARDINIER`, `STYLE_SABOTEUR`, `STYLE_CONTROLEUR`, `STYLE_ETOUFFEUR`, `STYLE_EGOISTE`, `STYLE_SACRIFICATEUR`).

## 2. Tableau 1 — Retouche `#07 Le Tapir` chez `B3_ATTENTIF` (64 tables avec `#07`, Normal & Difficile)

| Difficulté | Version | Parties | Construction `#07` | Enrac. vol. `#07` (5.A) | Éveil | Score moy. (arbres / %) | 20 % pires parties (arbres / %) |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| NORMAL | AVANT | 256 | 70.3 % | 39.8 % | 0.4 % | 38.81 (69.3 %) | 24.10 (51.8 %) |
| NORMAL | APRÈS | 256 | 87.9 % | 60.2 % | 0.0 % | 38.06 (67.9 %) | 23.73 (50.8 %) |
| DIFFICILE | AVANT | 256 | 64.5 % | 32.4 % | 0.0 % | 33.29 (59.5 %) | 20.19 (43.4 %) |
| DIFFICILE | APRÈS | 256 | 82.4 % | 52.0 % | 0.0 % | 32.71 (58.4 %) | 19.81 (42.8 %) |
| GLOBAL | AVANT | 512 | 67.4 % | 36.1 % | 0.2 % | 36.05 (64.4 %) | 21.75 (46.1 %) |
| GLOBAL | APRÈS | 512 | 85.2 % | 56.1 % | 0.0 % | 35.39 (63.2 %) | 21.44 (45.6 %) |

*Note factuelle (diagnostic sur 64 parties Normal `APRÈS`) :* les enracinements volontaires de `#07` ont lieu aux Tours `{4: 1, 5: 18, 6: 9}` (0 aux Tours 1–3), soit lorsque l'Éveil n'est plus crédible ou au Tour 6 avant le Tour 7 ; la hausse globale (`36.1 % → 56.1 %`) reflète principalement la construction plus fréquente de `#07` (`67.4 % → 85.2 %`).

## 3. Tableau 2 — Retouche 2nd Veilleur chez `B4_EXPERT` (394 départs × 4 graines)

| Taille / Diff | Version | Parties | Éveil | Sommeil | Tour 7 | Veilleurs / partie | Score moy. (arbres / %) | 20 % pires parties (arbres / %) |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 3J NORMAL | AVANT | 80 | 10.0 % | 16.2 % | 73.8 % | 0.40 | 23.12 (70.1 %) | 15.56 (47.2 %) |
| 3J NORMAL | APRÈS | 80 | 11.2 % | 16.2 % | 72.5 % | 0.56 | 23.29 (70.6 %) | 15.75 (47.7 %) |
| 3J DIFFICILE | AVANT | 80 | 7.5 % | 21.2 % | 71.2 % | 0.38 | 18.66 (56.6 %) | 10.75 (32.6 %) |
| 3J DIFFICILE | APRÈS | 80 | 8.8 % | 21.2 % | 70.0 % | 0.38 | 18.66 (56.6 %) | 10.75 (32.6 %) |
| 4J NORMAL | AVANT | 180 | 5.0 % | 19.4 % | 75.6 % | 0.18 | 29.98 (68.1 %) | 21.19 (48.2 %) |
| 4J NORMAL | APRÈS | 180 | 5.0 % | 19.4 % | 75.6 % | 0.20 | 30.01 (68.2 %) | 21.19 (48.2 %) |
| 4J DIFFICILE | AVANT | 180 | 0.6 % | 23.3 % | 76.1 % | 0.06 | 25.00 (56.8 %) | 17.19 (39.1 %) |
| 4J DIFFICILE | APRÈS | 180 | 1.7 % | 23.3 % | 75.0 % | 0.11 | 24.99 (56.8 %) | 17.19 (39.1 %) |
| 5J NORMAL | AVANT | 288 | 1.0 % | 22.6 % | 76.4 % | 0.08 | 38.19 (69.4 %) | 28.47 (51.8 %) |
| 5J NORMAL | APRÈS | 288 | 2.1 % | 22.2 % | 75.7 % | 0.20 | 38.20 (69.5 %) | 28.45 (51.7 %) |
| 5J DIFFICILE | AVANT | 288 | 2.8 % | 19.8 % | 77.4 % | 0.22 | 32.16 (58.5 %) | 23.24 (42.3 %) |
| 5J DIFFICILE | APRÈS | 288 | 4.2 % | 19.8 % | 76.0 % | 0.31 | 32.20 (58.6 %) | 23.24 (42.3 %) |
| 6J NORMAL | AVANT | 240 | 0.0 % | 23.3 % | 76.7 % | 0.02 | 47.02 (71.2 %) | 36.85 (55.8 %) |
| 6J NORMAL | APRÈS | 240 | 0.8 % | 23.3 % | 75.8 % | 0.07 | 47.02 (71.2 %) | 36.77 (55.7 %) |
| 6J DIFFICILE | AVANT | 240 | 0.0 % | 19.6 % | 80.4 % | 0.02 | 38.41 (58.2 %) | 29.04 (44.0 %) |
| 6J DIFFICILE | APRÈS | 240 | 0.4 % | 19.6 % | 80.0 % | 0.04 | 38.41 (58.2 %) | 29.04 (44.0 %) |
| ALL NORMAL | AVANT | 788 | 2.5 % | 21.4 % | 76.0 % | 0.12 | 37.47 (69.8 %) | 23.03 (51.5 %) |
| ALL NORMAL | APRÈS | 788 | 3.3 % | 21.3 % | 75.4 % | 0.20 | 37.50 (69.8 %) | 23.09 (51.5 %) |
| ALL DIFFICILE | AVANT | 788 | 1.9 % | 20.7 % | 77.4 % | 0.14 | 31.06 (57.8 %) | 18.46 (40.8 %) |
| ALL DIFFICILE | APRÈS | 788 | 2.9 % | 20.7 % | 76.4 % | 0.19 | 31.07 (57.8 %) | 18.44 (40.8 %) |

## 4. Tableau 3 — Comparatif des styles sur les 394 départs (Normal & Difficile, × 4 graines)

| Difficulté | Style | Parties | Score moy. (arbres / %) | 20 % pires parties (arbres / %) | Tour 7 | Éveil | Sommeil | G+N enracinés (fin / pré-5.B) |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| NORMAL | `STYLE_REMPART` | 788 | 24.81 (46.2 %) | 14.56 (31.9 %) | 100.0 % | 0.0 % | 0.0 % | 0.00 / 0.00 |
| NORMAL | `STYLE_SPRINTEUR` | 788 | 34.27 (63.6 %) | 20.20 (45.6 %) | 75.0 % | 16.6 % | 8.4 % | 3.29 / 3.00 |
| NORMAL | `STYLE_JARDINIER` | 788 | 36.94 (68.5 %) | 22.49 (51.1 %) | 84.3 % | 0.1 % | 15.6 % | 2.95 / 2.11 |
| NORMAL | `STYLE_SABOTEUR` | 788 | 36.57 (67.9 %) | 22.18 (50.4 %) | 85.9 % | 0.0 % | 14.1 % | 2.06 / 1.10 |
| NORMAL | `STYLE_CONTROLEUR` | 788 | 37.07 (68.8 %) | 22.44 (51.4 %) | 81.5 % | 0.0 % | 18.5 % | 2.75 / 1.80 |
| NORMAL | `STYLE_ETOUFFEUR` | 788 | 37.00 (68.8 %) | 22.56 (51.1 %) | 81.5 % | 0.1 % | 18.4 % | 2.91 / 2.04 |
| NORMAL | `STYLE_CLAIRIERE` | 788 | 34.13 (63.5 %) | 20.65 (46.1 %) | 85.3 % | 7.1 % | 7.6 % | 3.50 / 2.85 |
| DIFFICILE | `STYLE_REMPART` | 788 | 21.41 (39.9 %) | 12.93 (28.7 %) | 100.0 % | 0.0 % | 0.0 % | 0.00 / 0.00 |
| DIFFICILE | `STYLE_SPRINTEUR` | 788 | 28.81 (53.5 %) | 16.85 (37.7 %) | 78.2 % | 14.8 % | 7.0 % | 3.05 / 2.80 |
| DIFFICILE | `STYLE_JARDINIER` | 788 | 32.05 (59.5 %) | 18.80 (42.1 %) | 80.7 % | 0.1 % | 19.2 % | 2.56 / 1.86 |
| DIFFICILE | `STYLE_SABOTEUR` | 788 | 31.95 (59.3 %) | 18.75 (41.8 %) | 79.8 % | 0.1 % | 20.1 % | 1.92 / 1.00 |
| DIFFICILE | `STYLE_CONTROLEUR` | 788 | 32.07 (59.5 %) | 18.70 (41.8 %) | 79.1 % | 0.1 % | 20.8 % | 2.45 / 1.65 |
| DIFFICILE | `STYLE_ETOUFFEUR` | 788 | 32.08 (59.6 %) | 18.39 (41.3 %) | 75.8 % | 0.3 % | 24.0 % | 2.54 / 1.80 |
| DIFFICILE | `STYLE_CLAIRIERE` | 788 | 29.52 (54.8 %) | 17.29 (38.7 %) | 85.9 % | 5.2 % | 8.9 % | 3.26 / 2.72 |
