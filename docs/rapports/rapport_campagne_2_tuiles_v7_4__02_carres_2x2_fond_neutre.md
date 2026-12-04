# Rapport d'analyse — `campagne_2_tuiles_v7_4__02_carres_2x2_fond_neutre`

- **Campagne** : `campagne_2_tuiles_v7_4__02_carres_2x2_fond_neutre` | **Verdict** : `A_SURVEILLER`
- **Généré (UTC)** : `2026-12-04T08:03:41Z` | **Mode** : `4` | **Parties simulées** : `30 770`
- **Tables** : `ALL_197_ASSISES` (`[3, 4, 5, 6]`) | **Bots** : `B2`
- **Digest complet (données brutes)** : `data/digests/digest_campagne_2_tuiles_v7_4__02_carres_2x2_fond_neutre.json`

## 1. Alertes automatiques d'équilibrage

- **🟠 VIGILANCE** (`ECART_3J_6J`) : Écart inter-tailles modéré (9.4 pts : 4J vs 3J).
- **🟠 VIGILANCE** (`DISPERSION_197_ASSISES`) : Dispersion forte sur les assises (26.7 pts : N4-ERMI=55.7% vs N3-ERO=82.4%).
- **🟠 VIGILANCE** (`MANIPULATION_ELEVEE`) : Ratio manipulation/décision élevé (3.13 > 1.8).

## 2. Indicateurs globaux

| Métrique | Valeur |
|---|---:|
| Survie moyenne (ratio arbres) | 73.0 % |
| Queue basse CVaR20 | 59.6 % |
| Fin Tour 8 | 67.4 % |
| Fin Sommeil (Rêves rang 1) | 0.5 % |
| Fin Éveil (Gardiens A+1) | 32.1 % |
| Effondrement (0 arbre) | 0.0 % |
| Durée moyenne | 7.50 tours |

## 2bis. Double horizon : Jeu édité (arrêt anticipé) vs Poursuite Tour 8 complet

| Indicateur | Jeu édité (arrêt anticipé) | Tour 8 complet | Écart `T8 - Édité` |
|---|---:|---:|---:|
| Survie moyenne (ratio arbres) | 73.0 % | 73.0 % | -0.07 pts (`IC95 [-0.11, -0.04] pts`) |
| Queue basse CVaR20 | 59.6 % | 59.5 % | -0.06 pts |
| Effondrement (0 arbre) | 0.0 % | 0.0 % | 0.00 pts |
| Durée moyenne | 7.50 tours | 8.00 tours | +0.50 tours |
| Gestes physiques / partie | 628.2 | 665.9 | +37.7 |

- **Sous-ensemble à fin anticipée poursuivie** : `10022` parties (`32.6 %` du total) — survie à la clôture `77.8 %` → survie au Tour 8 `77.6 %` (usure post-victoire `-0.23 pts`).

| Variante | Parties | Survie Jeu édité | CVaR20 Édité | Survie Tour 8 | CVaR20 T8 | Écart `T8 - Édité` |
|---|---:|---:|---:|---:|---:|---:|
| `ALL_NEUTRE` | 1970 | 70.3 % | 55.9 % | 69.9 % | 55.7 % | -0.35 pts |
| `EDGE:E_I:01` | 640 | 73.6 % | 61.1 % | 73.8 % | 61.3 % | +0.21 pts |
| `EDGE:E_I:10` | 640 | 70.5 % | 56.6 % | 70.5 % | 56.8 % | -0.04 pts |
| `EDGE:E_I:11` | 640 | 74.7 % | 62.7 % | 75.2 % | 62.9 % | +0.52 pts |
| `EDGE:H_E:01` | 640 | 73.6 % | 61.5 % | 73.8 % | 61.4 % | +0.14 pts |
| `EDGE:H_E:10` | 640 | 72.0 % | 59.9 % | 71.8 % | 60.1 % | -0.17 pts |
| `EDGE:H_E:11` | 640 | 75.2 % | 63.6 % | 75.8 % | 63.9 % | +0.52 pts |
| `EDGE:H_I:01` | 640 | 70.6 % | 57.1 % | 70.5 % | 57.1 % | -0.14 pts |
| `EDGE:H_I:10` | 640 | 71.7 % | 58.5 % | 71.4 % | 58.5 % | -0.29 pts |
| `EDGE:H_I:11` | 640 | 71.8 % | 59.1 % | 71.7 % | 59.1 % | -0.10 pts |
| `EDGE:M_E:01` | 640 | 75.5 % | 63.0 % | 75.4 % | 62.8 % | -0.09 pts |
| `EDGE:M_E:10` | 640 | 72.6 % | 58.7 % | 72.4 % | 58.7 % | -0.19 pts |
| `EDGE:M_E:11` | 640 | 78.1 % | 66.6 % | 78.3 % | 66.8 % | +0.16 pts |
| `EDGE:M_H:01` | 640 | 71.1 % | 57.8 % | 70.9 % | 57.7 % | -0.24 pts |
| `EDGE:M_H:10` | 640 | 70.3 % | 57.3 % | 70.2 % | 57.2 % | -0.12 pts |
| `EDGE:M_H:11` | 640 | 71.1 % | 57.7 % | 71.0 % | 57.6 % | -0.13 pts |
| `EDGE:M_I:01` | 640 | 71.1 % | 57.8 % | 71.0 % | 57.7 % | -0.10 pts |
| `EDGE:M_I:10` | 640 | 70.2 % | 56.1 % | 70.2 % | 55.9 % | -0.02 pts |
| `EDGE:M_I:11` | 640 | 72.5 % | 59.4 % | 72.4 % | 59.3 % | -0.10 pts |
| `EDGE:M_O:01` | 640 | 72.1 % | 59.5 % | 71.8 % | 59.5 % | -0.27 pts |
| `EDGE:M_O:10` | 640 | 71.1 % | 58.4 % | 70.9 % | 58.3 % | -0.24 pts |
| `EDGE:M_O:11` | 640 | 72.1 % | 59.5 % | 72.0 % | 59.5 % | -0.14 pts |
| `EDGE:M_R:01` | 640 | 69.5 % | 56.0 % | 69.4 % | 55.9 % | -0.18 pts |
| `EDGE:M_R:10` | 640 | 70.2 % | 56.9 % | 70.1 % | 56.9 % | -0.18 pts |
| `EDGE:M_R:11` | 640 | 70.4 % | 57.1 % | 70.2 % | 57.1 % | -0.12 pts |
| `EDGE:O_E:01` | 640 | 74.8 % | 63.0 % | 74.7 % | 63.0 % | -0.13 pts |
| `EDGE:O_E:10` | 640 | 74.3 % | 63.0 % | 74.2 % | 62.8 % | -0.12 pts |
| `EDGE:O_E:11` | 640 | 77.2 % | 66.8 % | 77.4 % | 67.0 % | +0.19 pts |
| `EDGE:O_H:01` | 640 | 71.3 % | 58.0 % | 71.1 % | 58.1 % | -0.20 pts |
| `EDGE:O_H:10` | 640 | 72.1 % | 60.0 % | 71.9 % | 59.9 % | -0.23 pts |
| `EDGE:O_H:11` | 640 | 71.5 % | 57.8 % | 71.3 % | 57.7 % | -0.19 pts |
| `EDGE:O_I:01` | 640 | 72.2 % | 59.8 % | 72.1 % | 59.8 % | -0.10 pts |
| `EDGE:O_I:10` | 640 | 71.7 % | 58.4 % | 71.6 % | 58.3 % | -0.15 pts |
| `EDGE:O_I:11` | 640 | 73.6 % | 60.2 % | 73.5 % | 60.1 % | -0.06 pts |
| `EDGE:R_E:01` | 640 | 73.0 % | 58.8 % | 73.2 % | 58.8 % | +0.13 pts |
| `EDGE:R_E:10` | 640 | 77.8 % | 62.9 % | 77.7 % | 62.8 % | -0.08 pts |
| `EDGE:R_E:11` | 640 | 80.7 % | 67.2 % | 81.0 % | 67.5 % | +0.34 pts |
| `EDGE:R_H:01` | 640 | 74.0 % | 61.1 % | 74.2 % | 61.1 % | +0.11 pts |
| `EDGE:R_H:10` | 640 | 73.1 % | 60.1 % | 73.0 % | 60.0 % | -0.10 pts |
| `EDGE:R_H:11` | 640 | 77.1 % | 65.0 % | 77.5 % | 65.1 % | +0.35 pts |
| `EDGE:R_I:01` | 640 | 73.1 % | 60.7 % | 72.9 % | 60.5 % | -0.22 pts |
| `EDGE:R_I:10` | 640 | 71.2 % | 58.4 % | 71.0 % | 58.3 % | -0.12 pts |
| `EDGE:R_I:11` | 640 | 73.2 % | 61.1 % | 72.9 % | 60.9 % | -0.25 pts |
| `EDGE:R_O:01` | 640 | 74.0 % | 62.1 % | 74.0 % | 62.1 % | -0.06 pts |
| `EDGE:R_O:10` | 640 | 77.5 % | 66.2 % | 77.2 % | 66.0 % | -0.32 pts |
| `EDGE:R_O:11` | 640 | 79.1 % | 67.8 % | 79.1 % | 67.9 % | -0.04 pts |

## 2ter. Diagnostics v7.2 : Rappel en Repousse, Charge Rouge/Bleu & Érosion Acte 2

- **Périmètre du tableau mécanique** : `B2` cœur de cible par variante

| Variante | Rouges Acte 1→Fin | Bleus Acte 1→Fin | Érosion Acte 2 brute (Édité / T8) | Fins T5 | Rappels `2/2` (Édité / T8) | Orphelins `1/2` (Édité / T8) |
|---|---:|---:|---:|---:|---:|---:|
| `ALL_NEUTRE` | 8.15 → 7.00 (T8 `6.94`) | 1.92 → 5.89 (T8 `6.25`) | 4.96 (9.2 %) / 5.30 | 3.3 % | 3.94 / 4.06 | 0.33 / 0.34 |
| `EDGE:E_I:01` | 8.32 → 6.53 (T8 `6.16`) | 1.81 → 5.20 (T8 `5.84`) | 3.21 (5.8 %) / 3.54 | 4.2 % | 3.77 / 4.06 | 0.26 / 0.31 |
| `EDGE:E_I:10` | 8.43 → 7.34 (T8 `7.25`) | 1.88 → 5.87 (T8 `6.19`) | 5.11 (9.2 %) / 5.33 | 1.2 % | 4.00 / 4.13 | 0.25 / 0.26 |
| `EDGE:E_I:11` | 8.08 → 6.19 (T8 `5.76`) | 1.81 → 4.99 (T8 `5.70`) | 2.76 (5.0 %) / 2.99 | 3.9 % | 3.74 / 4.08 | 0.26 / 0.32 |
| `EDGE:H_E:01` | 7.63 → 6.53 (T8 `6.34`) | 1.89 → 5.05 (T8 `5.74`) | 3.35 (6.0 %) / 3.81 | 7.8 % | 3.94 / 4.36 | 0.26 / 0.28 |
| `EDGE:H_E:10` | 8.26 → 6.74 (T8 `6.52`) | 1.94 → 5.42 (T8 `6.02`) | 3.83 (6.9 %) / 4.21 | 6.7 % | 3.69 / 3.91 | 0.20 / 0.21 |
| `EDGE:H_E:11` | 7.30 → 5.96 (T8 `5.61`) | 1.83 → 4.81 (T8 `5.60`) | 2.60 (4.7 %) / 2.90 | 5.9 % | 3.93 / 4.42 | 0.25 / 0.27 |
| `EDGE:H_I:01` | 8.66 → 7.48 (T8 `7.46`) | 1.98 → 6.03 (T8 `6.34`) | 4.91 (8.8 %) / 5.23 | 2.2 % | 3.98 / 4.14 | 0.23 / 0.24 |
| `EDGE:H_I:10` | 8.49 → 6.96 (T8 `6.84`) | 1.95 → 5.84 (T8 `6.21`) | 4.69 (8.4 %) / 5.08 | 2.2 % | 3.90 / 4.04 | 0.29 / 0.30 |
| `EDGE:H_I:11` | 8.62 → 7.19 (T8 `7.14`) | 1.97 → 5.97 (T8 `6.32`) | 4.61 (8.3 %) / 4.95 | 2.0 % | 3.98 / 4.15 | 0.24 / 0.26 |
| `EDGE:M_E:01` | 8.23 → 6.72 (T8 `6.37`) | 1.89 → 5.24 (T8 `5.97`) | 3.29 (5.9 %) / 3.64 | 5.6 % | 4.03 / 4.27 | 0.23 / 0.25 |
| `EDGE:M_E:10` | 8.08 → 7.22 (T8 `7.16`) | 1.94 → 5.76 (T8 `6.19`) | 4.30 (7.7 %) / 4.67 | 3.3 % | 4.35 / 4.52 | 0.23 / 0.24 |
| `EDGE:M_E:11` | 7.47 → 6.02 (T8 `5.72`) | 1.87 → 5.08 (T8 `5.82`) | 2.36 (4.2 %) / 2.65 | 5.2 % | 4.33 / 4.63 | 0.25 / 0.28 |
| `EDGE:M_H:01` | 8.47 → 7.02 (T8 `6.89`) | 1.97 → 5.95 (T8 `6.30`) | 4.72 (8.5 %) / 5.03 | 2.7 % | 4.02 / 4.16 | 0.24 / 0.24 |
| `EDGE:M_H:10` | 8.57 → 7.23 (T8 `7.11`) | 1.97 → 5.91 (T8 `6.33`) | 4.97 (8.9 %) / 5.28 | 3.1 % | 4.03 / 4.20 | 0.22 / 0.23 |
| `EDGE:M_H:11` | 8.55 → 7.03 (T8 `6.91`) | 1.96 → 5.85 (T8 `6.25`) | 4.74 (8.5 %) / 5.05 | 3.1 % | 4.04 / 4.24 | 0.21 / 0.23 |
| `EDGE:M_I:01` | 8.48 → 7.27 (T8 `7.12`) | 1.94 → 5.87 (T8 `6.31`) | 4.18 (7.5 %) / 4.47 | 0.9 % | 4.06 / 4.22 | 0.30 / 0.32 |
| `EDGE:M_I:10` | 8.81 → 7.59 (T8 `7.52`) | 1.98 → 6.15 (T8 `6.47`) | 4.75 (8.5 %) / 4.96 | 1.1 % | 4.04 / 4.18 | 0.32 / 0.34 |
| `EDGE:M_I:11` | 8.47 → 7.29 (T8 `7.18`) | 2.00 → 5.85 (T8 `6.29`) | 3.65 (6.6 %) / 3.96 | 2.3 % | 3.87 / 4.05 | 0.27 / 0.31 |
| `EDGE:M_O:01` | 8.32 → 7.13 (T8 `7.07`) | 1.98 → 6.14 (T8 `6.48`) | 5.02 (9.0 %) / 5.31 | 2.7 % | 4.33 / 4.44 | 0.24 / 0.24 |
| `EDGE:M_O:10` | 8.27 → 6.98 (T8 `6.90`) | 1.97 → 6.08 (T8 `6.41`) | 5.02 (9.0 %) / 5.31 | 2.3 % | 4.31 / 4.43 | 0.34 / 0.35 |
| `EDGE:M_O:11` | 8.32 → 7.05 (T8 `6.97`) | 1.98 → 6.08 (T8 `6.39`) | 4.64 (8.3 %) / 4.91 | 1.6 % | 4.19 / 4.33 | 0.25 / 0.26 |
| `EDGE:M_R:01` | 8.62 → 7.43 (T8 `7.40`) | 1.95 → 6.14 (T8 `6.38`) | 5.50 (9.9 %) / 5.71 | 0.9 % | 4.29 / 4.38 | 0.34 / 0.35 |
| `EDGE:M_R:10` | 8.71 → 7.63 (T8 `7.64`) | 1.98 → 6.20 (T8 `6.39`) | 5.55 (10.0 %) / 5.77 | 0.9 % | 4.00 / 4.09 | 0.30 / 0.30 |
| `EDGE:M_R:11` | 8.74 → 7.48 (T8 `7.44`) | 2.04 → 6.37 (T8 `6.56`) | 5.08 (9.1 %) / 5.21 | 0.3 % | 3.79 / 3.86 | 0.29 / 0.29 |
| `EDGE:O_E:01` | 7.46 → 5.78 (T8 `5.53`) | 1.85 → 5.43 (T8 `5.97`) | 3.21 (5.8 %) / 3.53 | 3.8 % | 3.84 / 4.03 | 0.27 / 0.29 |
| `EDGE:O_E:10` | 6.82 → 5.55 (T8 `5.46`) | 1.78 → 5.30 (T8 `5.68`) | 3.29 (5.9 %) / 3.56 | 3.0 % | 3.64 / 3.79 | 0.18 / 0.20 |
| `EDGE:O_E:11` | 6.21 → 4.72 (T8 `4.43`) | 1.70 → 4.84 (T8 `5.45`) | 2.17 (3.9 %) / 2.44 | 3.6 % | 3.60 / 3.85 | 0.23 / 0.25 |
| `EDGE:O_H:01` | 6.88 → 6.28 (T8 `6.24`) | 1.77 → 5.41 (T8 `5.78`) | 4.96 (8.9 %) / 5.31 | 3.6 % | 4.31 / 4.51 | 0.24 / 0.25 |
| `EDGE:O_H:10` | 8.28 → 6.97 (T8 `6.86`) | 2.01 → 5.89 (T8 `6.29`) | 4.67 (8.4 %) / 5.01 | 3.0 % | 4.25 / 4.44 | 0.26 / 0.27 |
| `EDGE:O_H:11` | 7.10 → 6.33 (T8 `6.26`) | 1.85 → 5.60 (T8 `5.97`) | 5.03 (9.0 %) / 5.40 | 3.1 % | 4.46 / 4.65 | 0.23 / 0.26 |
| `EDGE:O_I:01` | 8.38 → 7.26 (T8 `7.16`) | 2.00 → 5.95 (T8 `6.39`) | 4.38 (7.9 %) / 4.66 | 2.0 % | 3.84 / 3.99 | 0.37 / 0.42 |
| `EDGE:O_I:10` | 8.40 → 7.19 (T8 `7.10`) | 2.00 → 6.05 (T8 `6.41`) | 4.65 (8.3 %) / 4.93 | 2.8 % | 3.92 / 4.06 | 0.29 / 0.31 |
| `EDGE:O_I:11` | 8.52 → 7.36 (T8 `7.26`) | 1.98 → 5.93 (T8 `6.43`) | 3.60 (6.5 %) / 3.86 | 2.7 % | 3.74 / 3.90 | 0.40 / 0.47 |
| `EDGE:R_E:01` | 10.73 → 10.32 (T8 `10.32`) | 2.18 → 6.32 (T8 `6.92`) | 4.01 (7.2 %) / 4.32 | 4.1 % | 4.16 / 4.44 | 0.27 / 0.28 |
| `EDGE:R_E:10` | 8.52 → 6.64 (T8 `6.46`) | 3.48 → 8.04 (T8 `8.49`) | 2.38 (4.3 %) / 2.60 | 2.7 % | 3.38 / 3.52 | 0.24 / 0.24 |
| `EDGE:R_E:11` | 10.62 → 9.54 (T8 `9.45`) | 3.79 → 8.53 (T8 `9.24`) | 1.72 (3.1 %) / 1.90 | 3.1 % | 3.86 / 4.12 | 0.28 / 0.28 |
| `EDGE:R_H:01` | 8.01 → 7.65 (T8 `7.72`) | 1.89 → 4.96 (T8 `5.54`) | 3.55 (6.4 %) / 4.02 | 4.1 % | 4.37 / 4.80 | 0.24 / 0.27 |
| `EDGE:R_H:10` | 7.96 → 5.72 (T8 `5.63`) | 2.38 → 6.79 (T8 `7.11`) | 3.72 (6.7 %) / 3.97 | 2.3 % | 3.73 / 3.86 | 0.24 / 0.25 |
| `EDGE:R_H:11` | 7.17 → 6.34 (T8 `6.39`) | 2.27 → 5.51 (T8 `6.18`) | 2.67 (4.8 %) / 3.13 | 3.1 % | 4.53 / 4.99 | 0.24 / 0.26 |
| `EDGE:R_I:01` | 8.98 → 8.12 (T8 `8.03`) | 1.86 → 5.27 (T8 `5.72`) | 4.09 (7.3 %) / 4.48 | 2.2 % | 3.98 / 4.18 | 0.31 / 0.36 |
| `EDGE:R_I:10` | 8.90 → 7.94 (T8 `7.88`) | 1.87 → 5.53 (T8 `5.87`) | 4.42 (7.9 %) / 4.70 | 1.1 % | 4.10 / 4.28 | 0.32 / 0.34 |
| `EDGE:R_I:11` | 8.71 → 8.05 (T8 `8.01`) | 1.68 → 4.53 (T8 `4.96`) | 3.46 (6.2 %) / 3.83 | 3.6 % | 4.03 / 4.23 | 0.41 / 0.46 |
| `EDGE:R_O:01` | 7.05 → 5.33 (T8 `5.29`) | 3.28 → 7.77 (T8 `8.08`) | 4.30 (7.7 %) / 4.55 | 1.6 % | 3.91 / 4.08 | 0.29 / 0.30 |
| `EDGE:R_O:10` | 8.17 → 7.64 (T8 `7.56`) | 1.72 → 4.48 (T8 `4.99`) | 3.70 (6.6 %) / 4.18 | 3.9 % | 4.37 / 4.60 | 0.34 / 0.36 |
| `EDGE:R_O:11` | 6.91 → 5.56 (T8 `5.54`) | 2.91 → 6.39 (T8 `6.71`) | 2.93 (5.3 %) / 3.19 | 2.0 % | 3.76 / 3.94 | 0.38 / 0.39 |

- **Profil temporel global des rappels `2/2` (Jeu édité)** : T1: 0.00 · T2: 0.03 · T3: 0.25 · T4: 0.61 · T5: 0.98 · T6: 1.06 · T7: 0.80 · T8: 0.28
- **Profil temporel global des orphelins `1/2` (Jeu édité)** : T1: 0.00 · T2: 0.00 · T3: 0.01 · T4: 0.03 · T5: 0.05 · T6: 0.07 · T7: 0.09 · T8: 0.03
- **Répartition par famille rappelée (`2/2`)** : Gardiens `3.48` · Rêves `0.13` · Nids `0.39`

## 2quater. Diagnostics v7.3 : Le Patron, Fins déverrouillées (T1–T7), Contrefactuel T8 & Persistance

- **Périmètre focal** : `B2` | **Terminologie active** : *Le Patron* · *La fumée du cigare* · *La Piste des Gardiens* · *Le Campement*

### A. Distribution déverrouillée des fins (Tours 1 à 8)

- **Sommeil du Patron (`0.5 %`, Acte 1 `0.0 %`)** : T1: 0.0 % · T2: 0.0 % · T3: 0.0 % · T4: 0.0 % · T5: 0.0 % · T6: 0.1 % · T7: 0.4 %
- **Éveil de la Forêt (`32.1 %`, Acte 1 `0.2 %`)** : T1: 0.0 % · T2: 0.0 % · T3: 0.0 % · T4: 0.2 % · T5: 3.0 % · T6: 11.0 % · T7: 17.9 %
- **Fin normale Tour 8** : `67.4 %` | **Effondrement (`0` arbre)** : `0.0 %`
- **Zoom assises `a = 1` Animal sauvage (`18` assises, `2070` parties)** : Éveil Acte 1 (`T1–T4`) = `0.39 %` · Éveil total = `43.8 %` · Survie moyenne = `70.7 %`

| Strate | Parties | Survie | Tour 8 | Sommeil du Patron | Éveil de la Forêt | Fins Acte 1 (`T1–T4`) |
|---|---:|---:|---:|---:|---:|---:|
| `0` Peuple(s) onirique(s) | 790 | 77.3 % | 59.0 % | 0.0 % | 41.0 % | 0.00 % |
| `1` Peuple(s) onirique(s) | 8160 | 70.9 % | 71.0 % | 0.2 % | 28.8 % | 0.25 % |
| `2` Peuple(s) onirique(s) | 21820 | 73.7 % | 66.4 % | 0.6 % | 33.0 % | 0.24 % |
| Animaux sauvages `a=0` | 100 | 74.9 % | 100.0 % | 0.0 % | 0.0 % | 0.00 % |
| Animaux sauvages `a=1` | 2070 | 70.7 % | 56.2 % | 0.0 % | 43.8 % | 0.39 % |
| Animaux sauvages `a=2` | 10170 | 72.0 % | 66.1 % | 0.4 % | 33.5 % | 0.49 % |
| Animaux sauvages `a=3` | 18430 | 73.8 % | 69.2 % | 0.6 % | 30.2 % | 0.08 % |

### B. Gain / Coût réel d'un arrêt anticipé (`Arbres(T_exploit) - Arbres(T8)`) & Persistance

| Sous-ensemble | Parties | Moyenne (arbres) | Médiane | Écart-type | IQR (`P75-P25`) | `% > 0` (conclure gagne) | `% = 0` | `% < 0` (T8 gagne) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Toutes fins anticipées | 10022 | `+0.12` | `+0.0` | 1.59 | 2.00 | 31.4 % | 39.6 % | 29.1 % |
| Sommeil du Patron | 145 | `-0.10` | `+0.0` | 1.45 | 2.00 | 27.6 % | 40.0 % | 32.4 % |
| Éveil de la Forêt | 9877 | `+0.12` | `+0.0` | 1.59 | 2.00 | 31.4 % | 39.6 % | 29.0 % |
| Déclenchée au `T4` | 73 | `+1.70` | `+1.0` | 2.50 | 3.00 | 64.4 % | 19.2 % | 16.4 % |
| Déclenchée au `T5` | 920 | `+0.45` | `+0.0` | 1.96 | 3.00 | 44.2 % | 25.1 % | 30.6 % |
| Déclenchée au `T6` | 3409 | `+0.13` | `+0.0` | 1.80 | 2.00 | 34.4 % | 32.3 % | 33.3 % |
| Déclenchée au `T7` | 5620 | `+0.04` | `+0.0` | 1.32 | 2.00 | 27.0 % | 46.6 % | 26.4 % |

- **Persistance des fenêtres sur `T_exploit + 1 .. T8`** : maintenue à `T+1` dans `40.9 %` des cas · intacte jusqu'au T8 `32.8 %` · brisée au moins une fois `67.2 %` · réapparue après rupture `12.0 %`.
- **Réorientation en mode continuation** : `0.61` tuiles supplémentaires rappelées en *Repousse* après la victoire photographiée.

### C. Radiographie mécanique de « Le Patron »

- **Visites ciblées (Cas A)** : `2.25` / partie (`0` extraite : `8.2 %` · `1` extraite : `45.0 %` · `2` extraites : `46.8 %`).
- **Inspections générales surprises (Cas B, ouverture)** : `0.55` / partie.
- **Privilège des Oiseaux face au Patron** (`27423` tirages vus) : gardé `4.3 %` vs remis au sac `95.7 %`.
- **Tuiles actives démontées (Jeu édité)** : `1.87` / partie (dont Acte 1 : `1.34`) — *La Piste des Gardiens* `0.55` · *La fumée du cigare (Rêves)* `1.00` · *Nids* `0.32` (alignements de Sommeil brisés : `0.000` / partie).
- **Vigilance `4J + Insectes`** : démontages Acte 1 = `1.44` / total `2.13` (survie `67.9 %`) vs `4J sans I` : Acte 1 = `1.30` / total `1.72` (survie `71.7 %`).

## 2quinquies. Diagnostics v7.4 : Marche des Rêves (Rang 1), Stationnement Sommeil & Efficacité Essaim (4J)

- **Périmètre focal** : `B2`

### A. Stratification des fins par nombre de Peuples oniriques (`o = 0, 1, 2`)

| Strate (`o`) | Assises | Parties | Survie Édité | Survie T8 | Tour 8 | Sommeil (`A1` / `A2`) | Éveil (`A1` / `A2`) |
|---|---:|---:|---:|---:|---:|---:|---:|
| `o_0` | 7 | 790 | 77.3 % | 77.2 % | 59.0 % | 0.0 % (`0.0` / `0.0`) | 41.0 % (`0.0` / `41.0`) |
| `o_1` | 60 | 8160 | 70.9 % | 70.8 % | 71.0 % | 0.2 % (`0.0` / `0.2`) | 28.8 % (`0.2` / `28.5`) |
| `o_2` | 130 | 21820 | 73.7 % | 73.6 % | 66.4 % | 0.6 % (`0.0` / `0.6`) | 33.0 % (`0.2` / `32.8`) |

### B. Marche des Rêves vers le rang 1 & Stationnement (« bouton d'attente » Sommeil)

- **Rêves inhalés au rang 1 (rappelés en *Repousse*)** : `0.13` / partie (`0.14` sur parties oniriques `o >= 1`).
- **Rêves démontés par *Le Patron*** : `1.003` / partie (dont au **rang 1** : `0.022` / partie).
- **Tours de stationnement au rang 1** (Rêve au rang 1 pouvant conclure *Le Sommeil* mais laissé en attente) : `0.000` / partie (`0.000` sur `o >= 1`).

### C. Efficacité de l'Essaim & Sous-familles `4 joueurs`

- **Tables avec Insectes (`25900` parties)** : Déploiement Nids = `16.5 %` *La fumée du cigare* (`BUG`) / `83.5 %` *Forêt* · Inutilisés fin de partie (Édité) = `0.86` *fumée* / `7.87` *forêt* · Parades avec Insectes = `0.74` / partie.
- **`G13 Le Singe-Capucin` sur *Le Campement*** : `10.0 %` (`536` *Campement* vs `4826` *Forêt*).

| Sous-famille `4J` | Assises | Parties | Survie Édité | Survie T8 | Tour 8 | Sommeil | Éveil | BUG% Nids | Parades Ins. |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `4J sans Insectes` | 15 | 1950 | 71.7 % | 71.5 % | 58.6 % | 0.3 % | 41.2 % | — | — |
| `4J + Insectes sans Humains` | 12 | 1560 | 69.5 % | 69.6 % | 72.7 % | 0.0 % | 27.3 % | 18.6 % | 1.34 |
| `4J + Humains + Insectes` | 18 | 2340 | 66.8 % | 67.0 % | 71.8 % | 0.0 % | 28.1 % | 15.4 % | 1.22 |
| `4J + Insectes (total)` | 30 | 3900 | 67.9 % | 68.0 % | 72.2 % | 0.0 % | 27.8 % | 16.8 % | 1.27 |

## 3. Spectre des bots (`B0` → `B3`) et détection de stratégies dégénérées

| Bot | Parties | Survie | CVaR20 | Tour 8 | Sommeil | Éveil | Effondrement |
|---|---:|---:|---:|---:|---:|---:|---:|
| `B2` | 30770 | 73.0 % | 59.6 % | 67.4 % | 0.5 % | 32.1 % | 0.0 % |

## 4. Équilibrage par nombre de joueurs (3J–6J)

| Table | Parties | Survie | CVaR20 | Tour 8 | Sommeil | Éveil | Effondrement |
|---|---:|---:|---:|---:|---:|---:|---:|
| 3J | 2000 | 78.5 % | 62.6 % | 47.1 % | 0.1 % | 52.8 % | 0.0 % |
| 4J | 5850 | 69.2 % | 53.6 % | 67.6 % | 0.1 % | 32.3 % | 0.0 % |
| 5J | 11520 | 72.2 % | 59.3 % | 68.9 % | 0.5 % | 30.6 % | 0.0 % |
| 6J | 11400 | 74.8 % | 64.3 % | 69.4 % | 0.7 % | 29.9 % | 0.0 % |

### Couverture des assises canoniques (197 assises / 42 compositions)

**Pires assises (survie la plus basse)** :

| Assise | Composition | Parties | Survie | Sommeil | Éveil | Effondrement |
|---|---|---:|---:|---:|---:|---:|
| `N4-ERMI` | `N4-EMRI` | 10 | 55.7 % | 0.0 % | 10.0 % | 0.0 % |
| `N4-HREI` | `N4-HERI` | 10 | 55.9 % | 0.0 % | 10.0 % | 0.0 % |
| `N4-HMIR` | `N4-HMRI` | 10 | 57.0 % | 0.0 % | 10.0 % | 0.0 % |
| `N4-EMRI` | `N4-EMRI` | 10 | 57.3 % | 0.0 % | 20.0 % | 0.0 % |
| `N4-EMOR` | `N4-EMRO` | 10 | 59.1 % | 0.0 % | 10.0 % | 0.0 % |
| `N4-HRMI` | `N4-HMRI` | 10 | 59.1 % | 0.0 % | 10.0 % | 0.0 % |
| `N5-ERMOI` | `N5-EMROI` | 10 | 59.5 % | 0.0 % | 0.0 % | 0.0 % |
| `N4-HERI` | `N4-HERI` | 10 | 59.6 % | 0.0 % | 10.0 % | 0.0 % |

**Meilleures assises (survie la plus haute)** :

| Assise | Composition | Parties | Survie | Sommeil | Éveil | Effondrement |
|---|---|---:|---:|---:|---:|---:|
| `N3-ERO` | `N3-ERO` | 10 | 82.4 % | 0.0 % | 60.0 % | 0.0 % |
| `N3-HMO` | `N3-HMO` | 10 | 82.1 % | 0.0 % | 90.0 % | 0.0 % |
| `N3-HRO` | `N3-HRO` | 10 | 81.5 % | 0.0 % | 60.0 % | 0.0 % |
| `N3-MOI` | `N3-MOI` | 10 | 81.2 % | 0.0 % | 60.0 % | 0.0 % |
| `N3-HEO` | `N3-HEO` | 10 | 80.3 % | 0.0 % | 70.0 % | 0.0 % |
| `N3-ROI` | `N3-ROI` | 10 | 79.7 % | 0.0 % | 60.0 % | 0.0 % |
| `N3-EOI` | `N3-EOI` | 10 | 79.4 % | 0.0 % | 30.0 % | 0.0 % |
| `N6-HEMORI` | `N6-HEMROI` | 10 | 79.1 % | 0.0 % | 50.0 % | 0.0 % |

## 5. Étude modulaire « Tuiles à blanc » (`EDGE_2X2`)

### Plancher Solo, Retrait Écosystème (LOO) & Levier Synergique (`L_syn = Δ_éco - Δ_solo`)

| Tuile | Δ Solo (vs ALL_NEUTRE) | IC95 Solo | Δ Éco (ALL_ACTIVE - LOO) | IC95 Éco | Levier Synergique `L_syn` | p-Holm |
|---|---:|---|---:|---|---:|---:|
| `G10` | +7.97 pts | [+7.1, +8.9] | — | — | — | 0.0000 |
| `G5` | +6.18 pts | [+5.5, +6.9] | — | — | — | 0.0000 |
| `R7` | +5.08 pts | [+4.4, +5.8] | — | — | — | 0.0000 |
| `M5` | +4.15 pts | [+3.4, +4.9] | — | — | — | 0.0000 |
| `R4` | +3.90 pts | [+3.2, +4.6] | — | — | — | 0.0000 |
| `R2` | +3.56 pts | [+3.0, +4.1] | — | — | — | 0.0000 |
| `R9` | +3.41 pts | [+2.9, +3.9] | — | — | — | 0.0000 |
| `M2` | +3.35 pts | [+2.7, +4.0] | — | — | — | 0.0000 |
| `R8` | +3.21 pts | [+2.5, +3.9] | — | — | — | 0.0000 |
| `G9` | +2.94 pts | [+2.4, +3.5] | — | — | — | 0.0000 |
| `G12` | +2.93 pts | [+2.3, +3.5] | — | — | — | 0.0000 |
| `G6` | +2.69 pts | [+2.1, +3.3] | — | — | — | 0.0000 |
| `G8` | +2.14 pts | [+1.4, +2.9] | — | — | — | 0.0000 |
| `M1` | +2.05 pts | [+1.5, +2.6] | — | — | — | 0.0000 |
| `R1` | +1.94 pts | [+1.4, +2.5] | — | — | — | 0.0000 |
| `M3` | +1.64 pts | [+1.1, +2.1] | — | — | — | 0.0000 |
| `G14` | +1.41 pts | [+0.9, +2.0] | — | — | — | 0.0000 |
| `G13` | +1.21 pts | [+0.7, +1.7] | — | — | — | 0.0000 |
| `G15` | +1.19 pts | [+0.6, +1.8] | — | — | — | 0.0018 |
| `R3` | +1.14 pts | [+0.7, +1.6] | — | — | — | 0.0001 |
| `G4` | +1.14 pts | [+0.6, +1.6] | — | — | — | 0.0003 |
| `R10` | +1.06 pts | [+0.6, +1.5] | — | — | — | 0.0001 |
| `R6` | +1.02 pts | [+0.6, +1.5] | — | — | — | 0.0005 |
| `G1` | +0.77 pts | [+0.2, +1.3] | — | — | — | 0.0352 |
| `R5` | -0.66 pts | [-1.2, -0.1] | — | — | — | 0.1403 |
| `G7` | +0.40 pts | [-0.2, +1.0] | — | — | — | 1.0000 |
| `G3` | +0.13 pts | [-0.4, +0.7] | — | — | — | 1.0000 |
| `G11` | +0.13 pts | [-0.4, +0.6] | — | — | — | 1.0000 |
| `M4` | -0.09 pts | [-0.8, +0.6] | — | — | — | 1.0000 |
| `G2` | +0.06 pts | [-0.5, +0.6] | — | — | — | 1.0000 |

### Carrés factoriels `2×2` des lisières (`I_2x2 = Y11 - Y10 - Y01 + Y00`)

| Lisière | Paire | Fond | Y00 | Y10 (A) | Y01 (B) | Y11 (A+B) | Interaction `I_2x2` | IC95 `I_2x2` |
|---|---|---|---:|---:|---:|---:|---:|---|
| `R_I` | `G14`+`M2` | `ALL_NEUTRE` | 69.7 % | 71.1 % | 73.1 % | 73.2 % | -1.31 pts | [-2.2, -0.4] |
| `R_O` | `G5`+`G6` | `ALL_NEUTRE` | 71.4 % | 77.5 % | 74.0 % | 79.1 % | -1.08 pts | [-1.8, -0.4] |
| `O_E` | `G12`+`R9` | `ALL_NEUTRE` | 71.4 % | 74.3 % | 74.8 % | 77.2 % | -0.53 pts | [-1.3, +0.2] |
| `M_E` | `G8`+`R7` | `ALL_NEUTRE` | 70.5 % | 72.6 % | 75.5 % | 78.2 % | +0.48 pts | [-0.3, +1.2] |
| `M_H` | `G7`+`R3` | `ALL_NEUTRE` | 70.0 % | 70.3 % | 71.1 % | 71.1 % | -0.35 pts | [-1.1, +0.4] |
| `H_E` | `R1`+`R2` | `ALL_NEUTRE` | 70.1 % | 72.0 % | 73.6 % | 75.2 % | -0.33 pts | [-1.0, +0.3] |
| `R_E` | `G10`+`R8` | `ALL_NEUTRE` | 69.8 % | 77.8 % | 73.0 % | 80.7 % | -0.32 pts | [-1.2, +0.6] |
| `O_I` | `G15`+`M3` | `ALL_NEUTRE` | 70.5 % | 71.7 % | 72.2 % | 73.6 % | +0.20 pts | [-0.6, +1.0] |
| `H_I` | `R6`+`M4` | `ALL_NEUTRE` | 70.7 % | 71.7 % | 70.6 % | 71.8 % | +0.20 pts | [-0.5, +0.9] |
| `M_I` | `G13`+`M1` | `ALL_NEUTRE` | 69.0 % | 70.2 % | 71.1 % | 72.5 % | +0.19 pts | [-0.5, +0.9] |
| `R_H` | `G9`+`R4` | `ALL_NEUTRE` | 70.1 % | 73.1 % | 74.0 % | 77.1 % | +0.15 pts | [-0.6, +0.9] |
| `M_O` | `G3`+`G4` | `ALL_NEUTRE` | 71.0 % | 71.1 % | 72.1 % | 72.1 % | -0.14 pts | [-0.9, +0.6] |
| `M_R` | `G1`+`G2` | `ALL_NEUTRE` | 69.5 % | 70.3 % | 69.5 % | 70.4 % | +0.06 pts | [-0.7, +0.8] |
| `O_H` | `G11`+`R5` | `ALL_NEUTRE` | 72.0 % | 72.1 % | 71.3 % | 71.5 % | +0.06 pts | [-0.7, +0.8] |
| `E_I` | `R10`+`M5` | `ALL_NEUTRE` | 69.4 % | 70.5 % | 73.6 % | 74.6 % | -0.01 pts | [-0.6, +0.6] |

## 11. Comparatif CRN v7.0 des profils de Réglette (bot référence `B2`)

### Seuils officiels du Cœur v7.0

| Seuil officiel v7.0 | `PROFIL_A_V7` |
|---|---:|
| Survie moyenne finale | 73.02 % |
| Pires 20 % / CVaR_20% (`>= 48 %`) | 59.57 % (PASS · VALIDATED) |
| Dispersion inter-assises brute (`<= 28 pts`) | 28.09 pts (FAIL · IC95 incertain) |
| Écart survie 3J ↔ 6J (`<= 8,7 pts`) | 3.69 pts (PASS · VALIDATED) |
| Avantage planificateur `B3 - B2` (`<= 2,5 pts`) | — (NA) |
| Dette mémoire (`== 0`) | 0 (PASS · VALIDATED) |

### Indicateurs diagnostiques, calibration & ergonomie v7.0

| Indicateur diagnostique | `PROFIL_A_V7` |
|---|---:|
| Survie moyenne fin Acte 1 (Tour 4) | 71.66 % |
| Quantile `P20` (20e centile) | 65.91 % |
| Dispersion corrigée Empirical-Bayes (IC95 brute) | 27.23 pts [25.84; 30.35] |
| Gain `B2 - B1` / `B2_OPEN - B2` | — / — |
| 30 assises Humains sans Entités (survie / Sommeil) | 70.86 % / 0.39 % |
| Focus `M—H—I` (survie / Sommeil) | 70.42 % / 0.00 % |
| Taux d'Éveil global / Fins Tour 5 | 32.10 % / 2.99 % |
| Focus `{M, R, O}` (Éveil / Fins T5 / survie) | 47.00 % / 5.00 % / 80.03 % |
| Frappes à blanc total (vide + Abatteuse 0 Arbre) | 20.04 % (9.26% + 10.79%) |
| Taux de Ratissage (parties / tour moyen) | 36.16 % (T4.21) |
| Manipulations physiques (repère `< 537`) | 628.21 (FAIL) |
| Ratio gestes / décision (repère `< 2,56`) | 3.01 (FAIL) |
| Faux dilemmes Ockham > 90 % (repère `< 19`) | — (NA) |

### Ventilation Éveil & Fins au Tour 5 par `N` et par `A`

| Strate | `PROFIL_A_V7` (Éveil / T5 / Survie) |
|---|---:|
| `3J` | 52.80% / 11.65% / 78.53% |
| `4J` | 32.26% / 2.22% / 69.18% |
| `5J` | 30.57% / 2.68% / 72.21% |
| `6J` | 29.93% / 2.18% / 74.84% |
| `A=0` | 0.00% / 0.00% / 74.88% |
| `A=1` | 43.82% / 7.78% / 70.73% |
| `A=2` | 33.49% / 3.39% / 72.04% |
| `A=3` | 30.19% / 2.25% / 73.81% |
