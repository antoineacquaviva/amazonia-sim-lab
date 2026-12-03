# Rapport des Sondes Comparatives Appariées `CRN` — Campagne `v7.4`

- **Date (UTC)** : `2026-12-03` | **Runtime** : `PyPy 3.11.17` ARM64 (`8` cœurs physiques `Neoverse-V1`, `0,00 €` Cloud, `0,00 €` API LLM)
- **Scripts reproductibles** :
  - Sondes 1 à 3 : [`scripts/run_v7_4_comparative_probes.py`](../../scripts/run_v7_4_comparative_probes.py) (`12 288` parties réelles en `1 624,7 s` = `27 min 05 s`, débit moyen `7,56 parties/s`)
  - Sonde 4 & Replays ciblés : [`scripts/run_v7_4_countercheck_and_replays.py`](../../scripts/run_v7_4_countercheck_and_replays.py) (`216` parties hors-échantillon + `5` replays éditoriaux en `53,0 s`)
- **Données JSON brutes** : [`data/probes_v7_4/sondes_comparatives_v7_4.json`](../../data/probes_v7_4/sondes_comparatives_v7_4.json)
- **Replays éditoriaux ciblés (`human_trace_1.0`)** : [`docs/traces/traces_v7_4_ciblees_editorial.jsonl`](../traces/traces_v7_4_ciblees_editorial.jsonl)
- **Méthode statistique** : appariement `CRN` strict graine à graine (`coordonnateur_initial = rep_id % N`), `12` graines/assise (`PPCM(3, 4, 6) = 12`), intervalles de confiance à `95 %` groupés par grappes d'assises (`CR1` Liang-Zeger). `mem_debt == 0` sur `100 %` des `12 504` parties simulées.

---

## Sonde 1 — Pont `v7.3` : effet pur de l'optimisation du bot Essaim à règles constantes

- **Protocole** : `RULES_PRESET_V7_3` strictement inchangé, graine `exp_seed = 20261203` identique à la campagne officielle `v7.3`, `197` assises × `12` graines (`2 364` parties `B2`), `197 × 3` (`591` paires `CRN` `B3 vs B2`) + `24` paires dédiées sur `N4-ERMI`.

### A. Comparaison avant / après optimisation du bot (`B2`, règles `v7.3` constantes)

| Périmètre (`RULES_PRESET_V7_3`) | Repère `v7.3` (ancien bot) | **Nouveau bot Essaim (`v7.4`)** | `IC95` grappes | **Écart pur bot** | `CVaR_20%` (`v7.3 → nouv.`) |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **Global `197` assises (`n = 2 364`)** | 76,09 % | **77,98 %** | `[77,27 ; 78,68]` | **`+1,89 pt`** | `63,04 % → 65,93 %` |
| **`4J` toutes assises (`n = 540`)** | 72,55 % | **74,16 %** | `[72,29 ; 76,04]` | **`+1,61 pt`** | `57,11 % → 58,77 %` |
| ↳ **`4J sans Insectes`** (`15` ass., `n = 180`) | 77,46 % | **78,80 %** | `[76,31 ; 81,29]` | `+1,34 pt` | `— → 65,72 %` |
| ↳ **`4J + Insectes` (total)** (`30` ass., `n = 360`) | 70,10 % | **71,84 %** | `[69,75 ; 73,94]` | **`+1,74 pt`** | `54,98 % → 56,88 %` |
| ↳ **`4J + Insectes sans Humains`** (`12` ass., `n = 144`) | *~73,4 %* | **77,21 %** | `[75,36 ; 79,06]` | **Rattrapage complet** | **`66,43 %`** *(> `4J sans I`)* |
| ↳ **`4J + Humains + Insectes`** (`18` ass., `n = 216`) | 67,90 % | **68,27 %** | `[66,33 ; 70,20]` | **`+0,37 pt`** *(résiduel)* | `54,20 %` |

- **Métriques Essaim (`1 920` parties avec Insectes)** : part de déploiement `BUG` des Nids ramenée de `~73,4 %` à **`18,96 %`**, Bugs inutilisés en fin de partie ramenés à **`1,77`**, parades avec Insectes à **`0,88` / partie**, `G13 Le Singe-Capucin` sur *Le Campement* à **`30,22 %`** (`3 349` usages).
- **Écart planificateur `B3 - B2` à règles `v7.3` constantes** :
  - **Global `197` assises (`591` paires `CRN`)** : **`+3,75 pts` `[+3,17 ; +4,34]`** en Jeu Édité (vs `+4,26 pts` en `v7.3`, soit **`-0,51 pt`**) et **`+3,48 pts` `[+2,89 ; +4,07]`** au Tour 8 (vs `+4,08 pts`, soit **`-0,60 pt`**).
  - **Zoom `N4-ERMI` (`24` paires `CRN`)** : `B2 = 71,59 %` vs `B3 = 80,40 %` → **`+8,81 pts` `[+4,64 ; +12,97]`** Édité et **`+8,24 pts` `[+4,24 ; +12,24]`** au Tour 8 (en baisse de `-1,92 pt` face aux `+10,73 pts` de la `v7.3`, sans aucun écart de temporisation).

---

## Sonde 2 — Factoriel `2 × 2` `CRN` : *Le Sommeil du Patron* `v7.4`

- **Protocole** : `exp_seed = 20261204`, `B2`, `197` assises × `12` graines = **`2 364` parties appariées par bras** (`9 456` lectures de bras reconstituées en `7 764` simulations réelles en exploitant l'identité bit-à-bit exacte sur `o = 0` pour `ASAP`/`MAX_TREES` et `o ≤ 1` pour `INTEGRAL`/`UNIFIED`).

### A. Tableau synthétique des 4 bras (`197` assises, `B2`)

| Bras `v7.4` (`n = 2 364` / bras) | Survie Édité (`IC95`) | `CVaR_20%` | Durée | **Tour 8** | **Sommeil** *(Acte 1)* | **Éveil** *(Acte 1)* | Rêves inhalés rg 1 | Stationn. rg 1 | `CF Sommeil` *(méd.)* |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `INTEGRAL_ASAP` (`2/4`, ASAP) | 80,48 % `[79,82 ; 81,13]` | 68,14 % | 7,66 t | 71,95 % | **1,99 %** *(0,00 %)* | 26,06 % *(0,00 %)* | 0,38 | 0,000 | `-0,49` *(0,0)* |
| `INTEGRAL_MAX_TREES` (`2/4`, MAX) | 80,47 % `[79,81 ; 81,13]` | 68,11 % | 7,67 t | 72,34 % | **0,72 %** *(0,00 %)* | 26,95 % *(0,00 %)* | 0,37 | 0,014 *(1,27 %)* | `-0,59` *(0,0)* |
| **`UNIFIED_ASAP` (`2/3`, ASAP)** | **80,64 %** `[79,98 ; 81,31]` | **67,95 %** | **7,58 t** | **65,99 %** | **9,77 %** *(0,00 %)* | **24,24 %** *(0,00 %)* | **0,67** | **0,000** | **`-0,65`** *(0,0)* |
| `UNIFIED_MAX_TREES` (`2/3`, MAX) | 80,66 % `[79,99 ; 81,32]` | 68,07 % | 7,62 t | 68,57 % | **4,99 %** *(0,00 %)* | 26,44 % *(0,00 %)* | 0,63 | 0,056 *(4,91 %)* | `-0,57` *(0,0)* |

### B. Stratification par nombre de Peuples oniriques (`o = 0, 1, 2`) et par taille (`3J–6J`)

| Strate (`B2`, `ASAP`) | Assises | Parties | `INTEGRAL` : Tour 8 / **Sommeil** / Éveil | **`UNIFIED` (`o + 1`)** : Tour 8 / **Sommeil** / Éveil | Rêves inhalés rg 1 (`INT → UNI`) |
| :--- | ---: | ---: | :---: | :---: | :---: |
| **`o = 0`** *(sans Onirique)* | 7 | 84 | `73,8 %` / **`0,0 %`** / `26,2 %` | `73,8 %` / **`0,0 %`** / `26,2 %` | `0,00 → 0,00` |
| **`o = 1`** *(1 Onirique : seuil `2`)* | 60 | 720 | `70,1 %` / **`4,2 %`** / `25,7 %` | `70,1 %` / **`4,2 %`** / `25,7 %` | `0,44 → 0,44` |
| **`o = 2`** *(2 Oniriques : `4` vs `3`)* | 130 | 1 560 | `72,7 %` / **`1,1 %`** / `26,2 %` | `63,6 %` / **`12,9 %`** / `23,5 %` | `0,37 → 0,81` |
| `3J` | 20 | 240 | `63,8 %` / `2,5 %` / `33,8 %` | `60,8 %` / **`5,0 %`** / `34,2 %` | — |
| `4J` | 45 | 540 | `77,0 %` / `2,6 %` / `20,4 %` | `73,0 %` / **`6,3 %`** / `20,7 %` | — |
| `5J` | 72 | 864 | `73,2 %` / `2,4 %` / `24,4 %` | `65,6 %` / **`11,1 %`** / `23,3 %` | — |
| `6J` | 60 | 720 | `69,4 %` / `0,8 %` / `29,7 %` | `62,9 %` / **`12,4 %`** / `24,7 %` | — |

### C. Contrastes appariés `CRN` exacts (`IC95` par grappes d'assises)

| Contraste apparié `CRN` | Paires | Δ Survie Édité (`IC95`) | Δ *Sommeil* (`IC95`) | Δ Tours stationnement (`IC95`) |
| :--- | ---: | :---: | :---: | :---: |
| **`UNIFIED_ASAP − INTEGRAL_ASAP`** (global) | 2 364 | **`+0,165 pt`** `[+0,036 ; +0,295]` | **`+7,78 pts`** `[+6,00 ; +9,57]` | — |
| **`UNIFIED_ASAP − INTEGRAL_ASAP`** (`o = 2`) | 1 560 | **`+0,251 pt`** `[+0,056 ; +0,445]` | **`+11,79 pts`** `[+9,36 ; +14,23]` | — |
| **`INTEGRAL_MAX − INTEGRAL_ASAP`** | 2 364 | **`-0,008 pt`** `[-0,096 ; +0,080]` *(NS)* | **`-1,27 pt`** `[-1,87 ; -0,67]` | `+0,0135` `[+0,0067 ; +0,0203]` |
| **`UNIFIED_MAX − UNIFIED_ASAP`** | 2 364 | **`+0,011 pt`** `[-0,083 ; +0,105]` *(NS)* | **`-4,78 pts`** `[-6,01 ; -3,55]` | `+0,0558` `[+0,0423 ; +0,0693]` |

- **Marche inachevée & démontage par *Le Patron*** (`UNIFIED_ASAP`) : *Le Patron* démonte en moyenne **`0,732` Rêve/partie**, dont seulement **`0,0465` au rang 1** (environ 1 fois toutes les 21 parties). Une marche inachevée (`≥ 1` Rêve inhalé au rang 1 sans atteindre *Le Sommeil*, observée dans `33,25 %` des parties `o ≥ 1`) n'entraîne **aucune pénalité de survie** (`81,35 %` de survie contre `79,58 %` à `0` Rêve inhalé), car chaque Rêve déjà rappelé conserve sa *Repousse* au Tour 8.
- **Double Horizon sur *Le Sommeil* (`UNIFIED_ASAP`, `n = 231`)** : `Arbres(T_exploit) - Arbres(T8) = -0,649` arbre `[-0,882 ; -0,416]`, médiane **`0,0`**, `8,23 %` `> 0`, `54,98 %` `= 0` (soit **`63,2 %` `≥ 0`**), `36,80 %` `< 0`.

---

## Sonde 3 — Option `R7 Le Curupira` (*Glisser ou Altérer* vs *Altérer* seul)

- **Protocole** : appariement `CRN` exact sur les **`64` assises contenant `R7`** (`15` assises `E sans H` et `49` assises `E + H`), `12` graines/assise (`768` paires par mode), sur `V7_4_INTEGRAL` et `V7_4_UNIFIED` (`ASAP`).

| Mode & Sous-ensemble | Paires `CRN` | Survie `R7 = F → T` | **Δ Survie (`IC95`)** | *Sommeil* `F → T` | **Δ *Sommeil*** | Rêves rg 1 `F → T` |
| :--- | ---: | :---: | :---: | :---: | :---: | :---: |
| `INTEGRAL` — `64` assises `R7` | 768 | `82,08 % → 82,08 %` | `+0,005 pt` `[-0,191 ; +0,201]` *(NS)* | `2,6 % → 3,0 %` | `+0,39 pt` | `0,46 → 0,50` |
| ↳ **`15` assises `E sans H`** | 180 | `82,99 % → 82,84 %` | `-0,150 pt` `[-0,553 ; +0,254]` *(NS)* | **`2,8 % → 6,1 %`** | **`+3,33 pts`** | **`0,44 → 0,55`** |
| `UNIFIED` — `64` assises `R7` | 768 | `82,26 % → 82,39 %` | `+0,126 pt` `[-0,045 ; +0,298]` *(NS)* | `14,2 % → 15,0 %` | `+0,78 pt` | `0,83 → 0,89` |
| ↳ **`15` assises `E sans H`** | 180 | `82,99 % → 82,89 %` | `-0,099 pt` `[-0,352 ; +0,155]` *(NS)* | **`2,8 % → 6,7 %`** | **`+3,89 pts`** | **`0,44 → 0,58`** |
| ↳ `49` assises `E + H` | 588 | `82,04 % → 82,23 %` | `+0,195 pt` `[-0,016 ; +0,406]` *(NS)* | `17,7 % → 17,5 %` | `-0,17 pt` | `0,95 → 0,98` |

---

## Sonde 4 — Contre-expertise hors-échantillon `B3 - B2` (`v7.4`)

- **Protocole** : `36` nouvelles paires `CRN` (`rep_id = 100..135`, `216` parties) sur les `3` assises ayant présenté les plus forts écarts `B3 - B2` dans la campagne principale (`n = 6` paires initiales).

| Assise | Écart initial (`n = 6`) | `B2` hors-éch. (`n = 36`) | `B3` hors-éch. (`n = 36`) | **Écart `B3 - B2` Édité (`IC95`)** | **Écart `B3 - B2` Tour 8 (`IC95`)** | Prime temporisation |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **`N4-HREI`** | `+13,6 pts` | 73,23 % | 77,27 % | **`+4,04 pts`** `[+1,93 ; +6,15]` | **`+3,98 pts`** `[+1,82 ; +6,13]` | `+0,06 pt` |
| **`N3-ERI`** | `+11,1 pts` | 78,37 % | 83,50 % | **`+5,13 pts`** `[+2,93 ; +7,34]` | **`+5,30 pts`** `[+2,92 ; +7,69]` | `-0,17 pt` |
| **`N4-MRIO`** | `+10,6 pts` | 69,95 % | 76,26 % | **`+6,31 pts`** `[+3,78 ; +8,85]` | **`+6,12 pts`** `[+3,63 ; +8,62]` | `+0,19 pt` |

Les 3 extrêmes retombent de plus de moitié hors-échantillon (simple effet de maximum sur 197 tests) avec une prime de temporisation strictement nulle (`-0,17` à `+0,19 pt`).

---

## Index des 5 replays éditoriaux ciblés (`docs/traces/traces_v7_4_ciblees_editorial.jsonl`)

| Catégorie | Assise | Graine | Politique | Fin & Tour | Survie | Décisions | Scénario illustré |
| :--- | :--- | ---: | :--- | :--- | :---: | ---: | :--- |
| `v74_sommeil_o1` | `N5-EOMRI` | `rep=2` | `ASAP` | `REVE_RANG_1` (`T5`) | 76,36 % | 51 | Victoire *Sommeil* `v7.4` à **1 Peuple onirique** (`2` Rêves inhalés au rang 1) |
| `v74_sommeil_o2` | `N5-HREMO` | `rep=10` | `ASAP` | `REVE_RANG_1` (`T5`) | 94,55 % | 63 | Victoire *Sommeil* `v7.4` à **2 Peuples oniriques** (`3` Rêves inhalés au rang 1) |
| `v74_patron_dismantle_rk1` | `N6-HEIMRO` | `rep=8` | `ASAP` | `TOUR_8_ATTEINT` (`T8`) | 69,70 % | 104 | Marche du *Sommeil* contrariée par un **démontage du *Patron* au rang 1** |
| `v74_stationnement_rk1` | `N4-HEOR` | `rep=7` | `MAX_TREES` | `TOUR_8_ATTEINT` (`T8`) | 75,00 % | 66 | Cas réel de **stationnement au rang 1** en politique `MAX_TREES` |
| `v74_4j_h_i_essaim` | `N4-HMIO` | `rep=2` | `ASAP` | `TOUR_8_ATTEINT` (`T8`) | 72,73 % | 83 | Table **`4J + Humains + Insectes`** illustrant le nouveau pilotage Essaim |
