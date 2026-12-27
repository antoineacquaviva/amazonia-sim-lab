# Bilan comparatif Phase 0 — C3 (PyPy 3.11)

- **Run GitHub Actions :** `52077282771` (20 runners PyPy 3.11 : intégrité, Tableau 1 & Styles, sondes `B3_ATTENTIF`, 16 shards `B4_EXPERT`, fusion)
- **Branche :** `phase0-c3-angles-morts` — Commit 1 `6c8f734`, Commit 2 `b7cfa73` (base C2 `0249b9d`, C1 `c70cb66`, socle `71a3dcf`)

## 1. Contrôles d'intégrité

- `engine/`, `contracts/`, `docs/sources_v9/`, `tests/temoins_rc5.json` intacts vs `71a3dcf` : **OUI** (`git diff` strictement vide).
- Inertie des 3 sondes éteintes vs Commit 1 (`6c8f734`) (`0.000` exact) : **OUI** (`B3_ATTENTIF` : `0 / 394` ; `B4_EXPERT` : `0 / 80`).
- Isolation `B3_ATTENTIF` sur les **133 tables sans `#07 Le Tapir`** vs `71a3dcf` (`0.000` exact) : **OUI** (`0 / 1 064` paires divergentes).
- Isolation des **8 styles existants** vs C1 (`c70cb66`) (`0.000` exact) : **OUI** (`0 / 394` divergentes sur chacun des 8 styles).

## 2. Tableau 1 — Vérification du correctif C1

### (a) `B3_ATTENTIF` sur les 64 tables avec `#07 Le Tapir` (× 4 graines appariées)

| Difficulté | Version | Parties | Construction `#07` | Enrac. 5.A `#07` | Éveil | Score moy. (arbres / %) | 20 % pires parties (arbres / %) |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| NORMAL | `71a3dcf` | 256 | 70.3 % | 39.1 % | 0.0 % | 38.98 (69.9 %) | 25.13 (53.6 %) |
| NORMAL | `C1` | 256 | 85.9 % | 61.7 % | 0.4 % | 38.07 (68.3 %) | 24.54 (52.1 %) |
| NORMAL | `C3` | 256 | 30.1 % | 8.2 % | 0.0 % | 38.95 (69.8 %) | 25.37 (53.7 %) |
| DIFFICILE | `71a3dcf` | 256 | 66.4 % | 29.3 % | 0.0 % | 33.91 (60.6 %) | 20.98 (44.9 %) |
| DIFFICILE | `C1` | 256 | 80.1 % | 48.4 % | 0.0 % | 32.98 (59.0 %) | 20.46 (43.5 %) |
| DIFFICILE | `C3` | 256 | 25.0 % | 4.7 % | 0.0 % | 34.07 (61.0 %) | 21.38 (45.8 %) |
| GLOBAL | `71a3dcf` | 512 | 68.4 % | 34.2 % | 0.0 % | 36.45 (65.2 %) | 22.71 (48.2 %) |
| GLOBAL | `C1` | 512 | 83.0 % | 55.1 % | 0.2 % | 35.52 (63.6 %) | 22.15 (46.6 %) |
| GLOBAL | `C3` | 512 | 27.5 % | 6.4 % | 0.0 % | 36.51 (65.4 %) | 23.04 (48.6 %) |

### (b) `STYLE_CLAIRIERE` (`C1` vs `C3`) face à `STYLE_SPRINTEUR` et `STYLE_JARDINIER` (394 départs × 4 graines)

| Difficulté | Style | Parties | Score moy. (arbres / %) | 20 % pires parties (arbres / %) | Tour 7 | Éveil | Sommeil | G+N enracinés |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| NORMAL | `STYLE_CLAIRIERE` (C1) | 788 | 34.01 (63.2 %) | 20.75 (47.4 %) | 86.7 % | 6.3 % | 7.0 % | 3.53 |
| NORMAL | `STYLE_CLAIRIERE` (C3) | 788 | 34.02 (63.3 %) | 20.34 (45.8 %) | 71.2 % | 22.2 % | 6.6 % | 3.59 |
| NORMAL | `STYLE_SPRINTEUR` (C3) | 788 | 34.30 (63.8 %) | 20.74 (46.7 %) | 75.4 % | 16.9 % | 7.7 % | 3.29 |
| NORMAL | `STYLE_JARDINIER` (C3) | 788 | 36.90 (68.5 %) | 22.47 (51.6 %) | 84.4 % | 0.4 % | 15.2 % | 2.92 |
| DIFFICILE | `STYLE_CLAIRIERE` (C1) | 788 | 29.36 (54.5 %) | 17.11 (38.4 %) | 85.5 % | 4.3 % | 10.2 % | 3.19 |
| DIFFICILE | `STYLE_CLAIRIERE` (C3) | 788 | 29.26 (54.3 %) | 16.87 (37.4 %) | 71.3 % | 19.0 % | 9.6 % | 3.28 |
| DIFFICILE | `STYLE_SPRINTEUR` (C3) | 788 | 28.73 (53.4 %) | 16.91 (38.1 %) | 77.9 % | 14.0 % | 8.1 % | 3.00 |
| DIFFICILE | `STYLE_JARDINIER` (C3) | 788 | 32.03 (59.4 %) | 18.72 (43.5 %) | 81.1 % | 0.1 % | 18.8 % | 2.57 |

## 3. Tableau 2 — Épreuve A (`sonde_coeur_atele`)

**Audit code (Cœur & `#03 L'Atèle`) :**
- Dans `bots/valuation.py`, `ray_frontier_auras` et `effective_parcel_defense` modélisent déjà `coeur_bonus` (`+1` dès 1 Défenseur sur `rang == 5`), et `frontier_aura_pressure_score` ajoute `0.22 * (m.pos - 2)` dès `m.pos >= 3`.
- Dans `bots/agents.py`, `_visible_threat_for_ray` valorise déjà la menace sur `pos == 5` (`108 + 8*arbres + 5*souches`) et `_expected_hidden_threat_map` (`48 + 4*arbres + 1.5*souches`).
- En revanche, `evaluate_state` n'avait aucune pénalité dédiée à une Coupe rase de Cœur ou à une machine stationnée près du Cœur, et `B4_EXPERT` (`_fast_partner_wave_action` / `_preselect_wave_candidates`) ne priorisait pas les candidats défensifs de Cœur avant les rollouts.

| Bot | Périmètre | Variante | Parties | Constr. `#03` | Coupes rases Cœur (par Cœur / ≥1 partie) | Score moy. (arbres / %) | 20 % pires parties |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: |
| `B3_ATTENTIF` | Global (394 dép.) | Témoin C3 | 1576 | — | 39.8 % / 88.1 % | 35.10 (65.1 %) | 20.73 (47.2 %) |
| `B3_ATTENTIF` | Global (394 dép.) | `sonde_coeur_atele` | 1576 | — | 40.7 % / 88.3 % | 34.53 (64.1 %) | 20.11 (45.5 %) |
| `B3_ATTENTIF` | 64 tables `#03` | Témoin C3 | 512 | 97.1 % | 40.9 % / 90.2 % | 35.79 (63.7 %) | 20.80 (45.9 %) |
| `B3_ATTENTIF` | 64 tables `#03` | `sonde_coeur_atele` | 512 | 100.0 % | 41.9 % / 90.6 % | 35.22 (62.6 %) | 20.18 (44.1 %) |
| `B4_EXPERT` | Global (394 dép.) | Témoin C3 | 1576 | — | 45.1 % / 90.5 % | 33.87 (63.0 %) | 19.92 (44.0 %) |
| `B4_EXPERT` | Global (394 dép.) | `sonde_coeur_atele` | 1576 | — | 45.3 % / 90.5 % | 33.62 (62.6 %) | 19.88 (43.6 %) |
| `B4_EXPERT` | 64 tables `#03` | Témoin C3 | 512 | 71.9 % | 47.3 % / 93.6 % | 34.07 (60.7 %) | 19.94 (42.2 %) |
| `B4_EXPERT` | 64 tables `#03` | `sonde_coeur_atele` | 512 | 72.5 % | 47.0 % / 92.4 % | 33.89 (60.5 %) | 19.82 (42.1 %) |

## 4. Tableau 3 — Épreuve B (`sonde_gardiens_v1`, 394 départs × 4 graines)

**Audit code (Gardiens volontaires Vague 1 & retenue) :**
- Ni `bots/agents.py` ni `bots/search.py` n'interdisent la pose en 1re vague sur un Gardien volontaire *En jeu* (`wave1_tile_allowed` l'autorise).
- En revanche, dans `bots/search.py::_preselect_wave_candidates`, `active_gard_cands` n'étaient ajoutés qu'après `forest_cands`, `build_cands`, `vigil_cands` et `active_reve_cands`, saturant souvent `max_wave_cands=6` avant qu'un Gardien volontaire n'entre dans les rollouts de `B4_EXPERT` (`0.08` pose V1/p. au témoin contre `4.96` chez `B3_ATTENTIF`).
- De plus, les rollouts à 1 tour sous-estimaient la valeur d'option en 2e vague libérée par une pose V1 sur Gardien, et aucun bonus ne freinait l'enracinement volontaire des Gardiens volontaires aux Tours 1–3.

| Bot | Variante | Parties | Poses V1 Gardiens actifs / p. | Act. Gardiens vol. / p. | Enrac. vol. T1–T3 (tot. / G. vol.) | Score moy. (arbres / %) | 20 % pires parties |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| `B3_ATTENTIF` | Témoin C3 | 1576 | 4.96 | 2.45 | 0.00 / 0.00 | 35.10 (65.1 %) | 20.73 (47.2 %) |
| `B3_ATTENTIF` | `sonde_gardiens_v1` | 1576 | 8.34 | 2.81 | 0.00 / 0.00 | 34.76 (64.5 %) | 20.59 (46.7 %) |
| `B4_EXPERT` | Témoin C3 | 1576 | 0.08 | 0.17 | 0.16 / 0.06 | 33.87 (63.0 %) | 19.92 (44.0 %) |
| `B4_EXPERT` | `sonde_gardiens_v1` | 1576 | 5.69 | 2.44 | 0.05 / 0.00 | 32.99 (61.3 %) | 19.61 (43.4 %) |

## 5. Tableau 4 — Épreuve C (`sonde_clairiere_audace`, ventilé par taille)

| Bot | Taille | Variante | Parties | Éveil | Sommeil | Tour 7 | Veilleurs / p. | Score moy. (arbres / %) | 20 % pires parties |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `B3_ATTENTIF` | 3J | Témoin C3 | 160 | 0.6 % | 21.2 % | 78.1 % | 0.04 | 19.77 (59.9 %) | 12.16 (36.8 %) |
| `B3_ATTENTIF` | 3J | `sonde_clairiere_audace` | 160 | 3.8 % | 20.6 % | 75.6 % | 0.49 | 19.39 (58.8 %) | 12.16 (36.8 %) |
| `B3_ATTENTIF` | 4J | Témoin C3 | 360 | 0.0 % | 21.4 % | 78.6 % | 0.00 | 28.37 (64.5 %) | 19.90 (45.2 %) |
| `B3_ATTENTIF` | 4J | `sonde_clairiere_audace` | 360 | 5.8 % | 18.6 % | 75.6 % | 0.44 | 27.80 (63.2 %) | 19.42 (44.1 %) |
| `B3_ATTENTIF` | 5J | Témoin C3 | 576 | 0.0 % | 21.2 % | 78.8 % | 0.00 | 36.10 (65.6 %) | 27.06 (49.2 %) |
| `B3_ATTENTIF` | 5J | `sonde_clairiere_audace` | 576 | 5.9 % | 19.1 % | 75.0 % | 0.95 | 35.27 (64.1 %) | 26.28 (47.8 %) |
| `B3_ATTENTIF` | 6J | Témoin C3 | 480 | 0.0 % | 21.7 % | 78.3 % | 0.00 | 44.07 (66.8 %) | 34.24 (51.9 %) |
| `B3_ATTENTIF` | 6J | `sonde_clairiere_audace` | 480 | 3.8 % | 20.8 % | 75.4 % | 0.37 | 42.99 (65.1 %) | 32.74 (49.6 %) |
| `B3_ATTENTIF` | GLOBAL | Témoin C3 | 1576 | 0.1 % | 21.4 % | 78.6 % | 0.01 | 35.10 (65.1 %) | 20.73 (47.2 %) |
| `B3_ATTENTIF` | GLOBAL | `sonde_clairiere_audace` | 1576 | 5.0 % | 19.7 % | 75.3 % | 0.61 | 34.30 (63.7 %) | 20.21 (45.8 %) |
| `B4_EXPERT` | 3J | Témoin C3 | 160 | 8.8 % | 15.0 % | 76.2 % | 0.41 | 19.38 (58.7 %) | 11.56 (35.0 %) |
| `B4_EXPERT` | 3J | `sonde_clairiere_audace` | 160 | 10.0 % | 15.0 % | 75.0 % | 0.56 | 19.41 (58.8 %) | 11.53 (34.9 %) |
| `B4_EXPERT` | 4J | Témoin C3 | 360 | 4.2 % | 19.4 % | 76.4 % | 0.26 | 27.97 (63.6 %) | 19.15 (43.5 %) |
| `B4_EXPERT` | 4J | `sonde_clairiere_audace` | 360 | 4.7 % | 20.6 % | 74.7 % | 0.31 | 28.05 (63.8 %) | 19.24 (43.7 %) |
| `B4_EXPERT` | 5J | Témoin C3 | 576 | 3.6 % | 21.2 % | 75.2 % | 0.32 | 34.62 (62.9 %) | 24.72 (44.9 %) |
| `B4_EXPERT` | 5J | `sonde_clairiere_audace` | 576 | 4.2 % | 21.7 % | 74.1 % | 0.47 | 34.72 (63.1 %) | 24.72 (45.0 %) |
| `B4_EXPERT` | 6J | Témoin C3 | 480 | 1.0 % | 20.2 % | 78.8 % | 0.10 | 42.22 (64.0 %) | 31.11 (47.1 %) |
| `B4_EXPERT` | 6J | `sonde_clairiere_audace` | 480 | 1.0 % | 21.2 % | 77.7 % | 0.13 | 42.31 (64.1 %) | 31.11 (47.1 %) |
| `B4_EXPERT` | GLOBAL | Témoin C3 | 1576 | 3.5 % | 19.9 % | 76.6 % | 0.25 | 33.87 (63.0 %) | 19.92 (44.0 %) |
| `B4_EXPERT` | GLOBAL | `sonde_clairiere_audace` | 1576 | 3.9 % | 20.6 % | 75.4 % | 0.34 | 33.95 (63.1 %) | 19.94 (44.0 %) |
