# Sondes Diagnostiques Secondaires `v7.3` (Isolées de la Campagne Principale)

- **Généré (UTC)** : `2026-12-02T16:43:18Z` | **Durée murale** : `618.2 s` sur `8` workers PyPy 3.11
- **Intégrité** : parité bit-à-bit `V7_3_CANON_T1 == RULES_PRESET_V7_3` certifiée, `mem_debt == 0` sur 100 % des trajectoires
- **Isolation** : ces sondes n'altèrent aucun artefact canonique de `campagne_v7_3_double_horizon`.

---

## 1. Sonde 1 — Ablation CRN de l'entrée du *Patron* (`T1` / `T2` / `T3` / `OFF`) et du verrou d'Acte 2 (`T5–T7`)

Périmètre : **`197/197` assises × `6` graines CRN appariées (`PPCM(2,3,6)`) = `1 182` parties `B2` par bras (`5 910` parties complètes = `11 820` lectures d'horizon, `seed = 20261203`)**.

| Indicateur (`B2`, `1 182` parties/bras) | `V7_3_CANON_T1` *(Patron T1, T1–T7)* | `PATRON_ENTREE_T2` *(Patron T2)* | `PATRON_ENTREE_T3` *(Patron T3)* | `SANS_PATRON` *(Fins v7.3 pures)* | `VERROU_T5` *(Patron T1, T5–T7)* |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **Survie moyenne (Jeu édité)** | **77.16 %** | **78.59 %** | **79.28 %** | **79.61 %** | **77.44 %** |
| Survie moyenne (Tour 8 complet) | 79.56 % | 80.98 % | 81.76 % | 82.33 % | 79.66 % |
| `CVaR_20%` (Jeu édité) | 64.93 % | 67.89 % | 69.12 % | 70.04 % | 65.08 % |
| Durée moyenne (tours) | 6.78 | 6.64 | 6.59 | 6.39 | 6.84 |
| **Fin Tour 8 / Sommeil / Éveil (%)** | 39.3 / 47.0 / 13.7 | 34.4 / 49.2 / 16.3 | 32.1 / 51.3 / 16.7 | 24.9 / 56.4 / 18.8 | 39.0 / 46.5 / 14.6 |
| **Sommeil en Acte 1 (`T1–T4`, global / `6J`)** | **5.08 %** / 10.56 % | **7.78 %** / 13.89 % | **7.36 %** / 13.61 % | **9.64 %** / 18.33 % | **0.00 %** / 0.00 % |
| Éveil en Acte 1 (`T1–T4`, global / `a=1`) | 0.00 % / 0.00 % | 0.00 % / 0.00 % | 0.00 % / 0.00 % | 0.00 % / 0.00 % | 0.00 % / 0.00 % |
| Contrefactuel `Arbres(T_exploit) - Arbres(T8)` | `-2.19` | `-2.01` | `-2.02` | `-1.99` | `-2.00` |
| **Tuiles démontées (Édité / dont Acte 1)** | **1.74** (1.43) | **1.12** (0.83) | **0.71** (0.48) | **0.00** (0.00) | **1.75** (1.44) |
| **Zoom `4J + Insectes` (`30` ass.) — Survie (`CVaR20`)** | **71.24 %** (58.6 %) | **73.79 %** (61.9 %) | **74.71 %** (62.6 %) | **75.71 %** (65.0 %) | **71.28 %** (58.6 %) |
| Zoom `4J sans Insectes` (`15` ass.) — Survie | 78.18 % | 81.01 % | 82.42 % | 82.65 % | 78.48 % |
| **Écart `4J avec I − 4J sans I`** | **-6.94 pts** | **-7.22 pts** | **-7.71 pts** | **-6.94 pts** | **-7.21 pts** |
| Survie `3J avec O` vs `3J sans O` | 82.8 % vs 76.9 % | 83.2 % vs 78.2 % | 84.5 % vs 80.3 % | 84.9 % vs 81.9 % | 82.6 % vs 76.9 % |
| Écart `6J − 3J` (Jeu édité) | -1.16 pts | -0.79 pts | -2.64 pts | -3.72 pts | -0.56 pts |
| Gestes physiques (Édité / Tour 8) | 592.2 / 699.6 | 576.4 / 694.5 | 570.4 / 691.9 | 548.1 / 684.8 | 595.2 / 695.4 |

### Contrastes appariés `CRN` face à `V7_3_CANON_T1`

| Contraste | Périmètre | Paires | `Δ` Jeu édité (`IC95`) | `Δ` Tour 8 (`IC95`) |
| :--- | :--- | ---: | :---: | :---: |
| `PATRON_ENTREE_T2 - V7_3_CANON_T1` | `ALL_197_ASSISES` | 1182 | `+1.43 pts` `[+1.00; +1.86]` | `+1.42 pts` `[+0.98; +1.87]` |
| `PATRON_ENTREE_T2 - V7_3_CANON_T1` | `4J_AVEC_INSECTES` | 180 | `+2.55 pts` `[+1.06; +4.04]` | `+3.09 pts` `[+1.53; +4.66]` |
| `PATRON_ENTREE_T3 - V7_3_CANON_T1` | `ALL_197_ASSISES` | 1182 | `+2.12 pts` `[+1.68; +2.57]` | `+2.20 pts` `[+1.73; +2.67]` |
| `PATRON_ENTREE_T3 - V7_3_CANON_T1` | `4J_AVEC_INSECTES` | 180 | `+3.47 pts` `[+1.94; +5.00]` | `+4.04 pts` `[+2.36; +5.72]` |
| `SANS_PATRON_FINS_V7_3 - V7_3_CANON_T1` | `ALL_197_ASSISES` | 1182 | `+2.45 pts` `[+1.98; +2.92]` | `+2.78 pts` `[+2.28; +3.27]` |
| `SANS_PATRON_FINS_V7_3 - V7_3_CANON_T1` | `4J_AVEC_INSECTES` | 180 | `+4.47 pts` `[+2.90; +6.04]` | `+5.59 pts` `[+3.82; +7.36]` |
| `V7_3_PATRON_T1_VERROU_T5 - V7_3_CANON_T1` | `ALL_197_ASSISES` | 1182 | `+0.28 pts` `[+0.18; +0.38]` | `+0.10 pts` `[+0.03; +0.16]` |
| `V7_3_PATRON_T1_VERROU_T5 - V7_3_CANON_T1` | `4J_AVEC_INSECTES` | 180 | `+0.04 pts` `[-0.02; +0.10]` | `+0.04 pts` `[-0.02; +0.10]` |

---

## 2. Sonde 2 — Contre-expertise hors-échantillon des outliers `B3 - B2` (`rep_id = 100..135`)

| Assise | Paires hors-échantillon | `B3 - B2` Campagne (`n=12`) | `B3 - B2` Hors-échantillon (`n=36`) | `IC95` Hors-échantillon | `B3 - B2` au Tour 8 (`n=36`) |
| :--- | ---: | :---: | :---: | :---: | :---: |
| `N4-ERMI` | 36 | `+13.60 pts` | **`+10.73 pts`** | `[+7.83; +13.64]` | `+10.61 pts` |
| `N3-HMR` | 36 | `+12.10 pts` | **`+5.72 pts`** | `[+2.04; +9.40]` | `+5.30 pts` |
| `N4-EMIR` | 36 | `+11.00 pts` | **`+5.56 pts`** | `[+3.01; +8.11]` | `+6.76 pts` |
