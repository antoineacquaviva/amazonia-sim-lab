# Rapport d'analyse — `campagne_2_tuiles_v7_4__03_carres_2x2_fond_actif`

- **Campagne** : `campagne_2_tuiles_v7_4__03_carres_2x2_fond_actif` | **Verdict** : `A_SURVEILLER`
- **Généré (UTC)** : `2026-12-04T08:56:33Z` | **Mode** : `4` | **Parties simulées** : `30 770`
- **Tables** : `ALL_197_ASSISES` (`[3, 4, 5, 6]`) | **Bots** : `B2`
- **Digest complet (données brutes)** : `data/digests/digest_campagne_2_tuiles_v7_4__03_carres_2x2_fond_actif.json`

## 1. Alertes automatiques d'équilibrage

- **🟠 VIGILANCE** (`ECART_3J_6J`) : Écart inter-tailles modéré (7.9 pts : 4J vs 3J).
- **🟠 VIGILANCE** (`DISPERSION_197_ASSISES`) : Dispersion forte sur les assises (30.3 pts : N4-HRMI=63.6% vs N3-ERO=93.9%).
- **🟠 VIGILANCE** (`MANIPULATION_ELEVEE`) : Ratio manipulation/décision élevé (2.84 > 1.8).

## 2. Indicateurs globaux

| Métrique | Valeur |
|---|---:|
| Survie moyenne (ratio arbres) | 79.3 % |
| Queue basse CVaR20 | 66.7 % |
| Fin Tour 8 | 66.0 % |
| Fin Sommeil (Rêves rang 1) | 6.9 % |
| Fin Éveil (Gardiens A+1) | 27.1 % |
| Effondrement (0 arbre) | 0.0 % |
| Durée moyenne | 7.57 tours |

## 2bis. Double horizon : Jeu édité (arrêt anticipé) vs Poursuite Tour 8 complet

| Indicateur | Jeu édité (arrêt anticipé) | Tour 8 complet | Écart `T8 - Édité` |
|---|---:|---:|---:|
| Survie moyenne (ratio arbres) | 79.3 % | 79.8 % | +0.46 pts (`IC95 [+0.41, +0.51] pts`) |
| Queue basse CVaR20 | 66.7 % | 66.9 % | +0.25 pts |
| Effondrement (0 arbre) | 0.0 % | 0.0 % | 0.00 pts |
| Durée moyenne | 7.57 tours | 8.00 tours | +0.43 tours |
| Gestes physiques / partie | 678.3 | 713.0 | +34.8 |

- **Sous-ensemble à fin anticipée poursuivie** : `10478` parties (`34.0 %` du total) — survie à la clôture `81.5 %` → survie au Tour 8 `82.8 %` (usure post-victoire `+1.35 pts`).

| Variante | Parties | Survie Jeu édité | CVaR20 Édité | Survie Tour 8 | CVaR20 T8 | Écart `T8 - Édité` |
|---|---:|---:|---:|---:|---:|---:|
| `ALL_ACTIVE` | 1970 | 79.5 % | 66.1 % | 80.0 % | 66.4 % | +0.51 pts |
| `EDGE:E_I:00` | 640 | 78.8 % | 66.2 % | 79.2 % | 66.6 % | +0.42 pts |
| `EDGE:E_I:01` | 640 | 79.3 % | 66.8 % | 80.0 % | 67.5 % | +0.71 pts |
| `EDGE:E_I:10` | 640 | 78.9 % | 66.0 % | 79.4 % | 66.4 % | +0.51 pts |
| `EDGE:H_E:00` | 640 | 77.3 % | 65.0 % | 77.7 % | 65.3 % | +0.41 pts |
| `EDGE:H_E:01` | 640 | 79.1 % | 67.3 % | 79.7 % | 67.7 % | +0.52 pts |
| `EDGE:H_E:10` | 640 | 78.3 % | 65.7 % | 78.7 % | 65.7 % | +0.39 pts |
| `EDGE:H_I:00` | 640 | 79.0 % | 65.5 % | 79.4 % | 65.8 % | +0.38 pts |
| `EDGE:H_I:01` | 640 | 78.6 % | 65.3 % | 79.1 % | 65.6 % | +0.51 pts |
| `EDGE:H_I:10` | 640 | 79.2 % | 65.9 % | 79.6 % | 66.2 % | +0.35 pts |
| `EDGE:M_E:00` | 640 | 77.8 % | 65.7 % | 78.1 % | 66.0 % | +0.30 pts |
| `EDGE:M_E:01` | 640 | 80.2 % | 68.4 % | 80.8 % | 69.0 % | +0.57 pts |
| `EDGE:M_E:10` | 640 | 78.7 % | 67.3 % | 79.1 % | 67.6 % | +0.39 pts |
| `EDGE:M_H:00` | 640 | 79.0 % | 66.5 % | 79.3 % | 66.6 % | +0.37 pts |
| `EDGE:M_H:01` | 640 | 79.6 % | 66.7 % | 80.1 % | 67.0 % | +0.44 pts |
| `EDGE:M_H:10` | 640 | 78.3 % | 65.5 % | 78.7 % | 65.7 % | +0.35 pts |
| `EDGE:M_I:00` | 640 | 78.6 % | 64.1 % | 79.2 % | 64.7 % | +0.64 pts |
| `EDGE:M_I:01` | 640 | 78.7 % | 64.8 % | 79.3 % | 65.2 % | +0.66 pts |
| `EDGE:M_I:10` | 640 | 78.4 % | 64.4 % | 78.9 % | 64.8 % | +0.53 pts |
| `EDGE:M_O:00` | 640 | 80.7 % | 68.3 % | 81.2 % | 68.7 % | +0.55 pts |
| `EDGE:M_O:01` | 640 | 80.0 % | 67.3 % | 80.4 % | 67.4 % | +0.44 pts |
| `EDGE:M_O:10` | 640 | 79.7 % | 67.1 % | 80.2 % | 67.2 % | +0.53 pts |
| `EDGE:M_R:00` | 640 | 80.1 % | 68.2 % | 80.7 % | 68.7 % | +0.61 pts |
| `EDGE:M_R:01` | 640 | 79.9 % | 67.9 % | 80.4 % | 68.1 % | +0.47 pts |
| `EDGE:M_R:10` | 640 | 79.8 % | 67.5 % | 80.3 % | 67.8 % | +0.48 pts |
| `EDGE:O_E:00` | 640 | 79.1 % | 66.8 % | 79.4 % | 67.2 % | +0.35 pts |
| `EDGE:O_E:01` | 640 | 79.9 % | 67.8 % | 80.4 % | 68.2 % | +0.49 pts |
| `EDGE:O_E:10` | 640 | 78.9 % | 67.2 % | 79.2 % | 67.5 % | +0.26 pts |
| `EDGE:O_H:00` | 640 | 80.3 % | 68.6 % | 80.8 % | 69.0 % | +0.43 pts |
| `EDGE:O_H:01` | 640 | 79.8 % | 67.3 % | 80.2 % | 67.5 % | +0.37 pts |
| `EDGE:O_H:10` | 640 | 80.5 % | 69.0 % | 81.0 % | 69.2 % | +0.53 pts |
| `EDGE:O_I:00` | 640 | 80.3 % | 68.3 % | 80.7 % | 68.7 % | +0.48 pts |
| `EDGE:O_I:01` | 640 | 80.1 % | 67.9 % | 80.5 % | 68.1 % | +0.36 pts |
| `EDGE:O_I:10` | 640 | 80.9 % | 68.8 % | 81.4 % | 69.1 % | +0.50 pts |
| `EDGE:R_E:00` | 640 | 76.8 % | 63.5 % | 77.2 % | 63.6 % | +0.38 pts |
| `EDGE:R_E:01` | 640 | 78.7 % | 65.9 % | 79.1 % | 66.2 % | +0.41 pts |
| `EDGE:R_E:10` | 640 | 80.5 % | 68.3 % | 80.7 % | 68.5 % | +0.25 pts |
| `EDGE:R_H:00` | 640 | 78.6 % | 64.7 % | 78.9 % | 64.9 % | +0.31 pts |
| `EDGE:R_H:01` | 640 | 79.7 % | 66.9 % | 80.2 % | 67.1 % | +0.59 pts |
| `EDGE:R_H:10` | 640 | 79.2 % | 66.9 % | 79.5 % | 67.0 % | +0.32 pts |
| `EDGE:R_I:00` | 640 | 79.2 % | 66.2 % | 79.6 % | 66.4 % | +0.40 pts |
| `EDGE:R_I:01` | 640 | 79.5 % | 68.3 % | 79.9 % | 68.4 % | +0.38 pts |
| `EDGE:R_I:10` | 640 | 78.2 % | 65.9 % | 78.7 % | 66.1 % | +0.54 pts |
| `EDGE:R_O:00` | 640 | 79.9 % | 67.0 % | 80.5 % | 67.3 % | +0.62 pts |
| `EDGE:R_O:01` | 640 | 80.2 % | 67.4 % | 80.6 % | 67.5 % | +0.43 pts |
| `EDGE:R_O:10` | 640 | 81.8 % | 70.7 % | 82.5 % | 71.0 % | +0.66 pts |

## 2ter. Diagnostics v7.2 : Rappel en Repousse, Charge Rouge/Bleu & Érosion Acte 2

- **Périmètre du tableau mécanique** : `B2` cœur de cible par variante

| Variante | Rouges Acte 1→Fin | Bleus Acte 1→Fin | Érosion Acte 2 brute (Édité / T8) | Fins T5 | Rappels `2/2` (Édité / T8) | Orphelins `1/2` (Édité / T8) |
|---|---:|---:|---:|---:|---:|---:|
| `ALL_ACTIVE` | 8.04 → 6.57 (T8 `6.44`) | 2.12 → 5.78 (T8 `6.09`) | 1.37 (2.5 %) / 1.43 | 0.4 % | 3.25 / 3.50 | 0.43 / 0.47 |
| `EDGE:E_I:00` | 8.10 → 6.86 (T8 `6.79`) | 2.16 → 5.92 (T8 `6.24`) | 1.69 (3.0 %) / 1.82 | 0.8 % | 3.48 / 3.74 | 0.37 / 0.40 |
| `EDGE:E_I:01` | 8.23 → 6.46 (T8 `6.31`) | 2.06 → 5.75 (T8 `6.10`) | 1.23 (2.2 %) / 1.32 | 0.5 % | 3.33 / 3.65 | 0.38 / 0.45 |
| `EDGE:E_I:10` | 7.91 → 6.79 (T8 `6.73`) | 2.01 → 5.65 (T8 `5.95`) | 1.64 (2.9 %) / 1.75 | 0.5 % | 3.29 / 3.56 | 0.44 / 0.48 |
| `EDGE:H_E:00` | 9.19 → 7.40 (T8 `7.25`) | 2.16 → 6.06 (T8 `6.41`) | 1.53 (2.8 %) / 1.60 | 0.8 % | 3.10 / 3.33 | 0.36 / 0.40 |
| `EDGE:H_E:01` | 8.27 → 6.63 (T8 `6.40`) | 2.04 → 5.52 (T8 `5.95`) | 1.12 (2.0 %) / 1.18 | 1.4 % | 3.18 / 3.46 | 0.33 / 0.37 |
| `EDGE:H_E:10` | 8.48 → 7.13 (T8 `6.97`) | 2.07 → 5.77 (T8 `6.14`) | 1.54 (2.8 %) / 1.62 | 1.2 % | 3.22 / 3.45 | 0.33 / 0.37 |
| `EDGE:H_I:00` | 8.73 → 7.22 (T8 `7.09`) | 2.45 → 6.38 (T8 `6.68`) | 1.54 (2.8 %) / 1.63 | 0.0 % | 3.40 / 3.62 | 0.41 / 0.43 |
| `EDGE:H_I:01` | 9.29 → 7.95 (T8 `7.82`) | 2.27 → 6.22 (T8 `6.57`) | 1.48 (2.7 %) / 1.58 | 0.0 % | 3.32 / 3.58 | 0.40 / 0.43 |
| `EDGE:H_I:10` | 8.46 → 6.68 (T8 `6.56`) | 2.24 → 6.14 (T8 `6.39`) | 1.41 (2.5 %) / 1.48 | 0.0 % | 3.26 / 3.47 | 0.47 / 0.51 |
| `EDGE:M_E:00` | 8.61 → 7.29 (T8 `7.18`) | 2.22 → 5.90 (T8 `6.28`) | 1.73 (3.1 %) / 1.90 | 1.7 % | 3.47 / 3.73 | 0.28 / 0.33 |
| `EDGE:M_E:01` | 7.90 → 5.96 (T8 `5.76`) | 2.08 → 5.57 (T8 `5.99`) | 1.13 (2.0 %) / 1.20 | 1.6 % | 3.39 / 3.68 | 0.32 / 0.38 |
| `EDGE:M_E:10` | 8.49 → 7.06 (T8 `6.91`) | 2.17 → 5.76 (T8 `6.17`) | 1.47 (2.6 %) / 1.58 | 0.9 % | 3.59 / 3.87 | 0.36 / 0.42 |
| `EDGE:M_H:00` | 8.99 → 7.65 (T8 `7.44`) | 2.40 → 6.06 (T8 `6.49`) | 1.38 (2.5 %) / 1.49 | 1.4 % | 3.49 / 3.73 | 0.40 / 0.46 |
| `EDGE:M_H:01` | 8.39 → 7.12 (T8 `6.99`) | 2.25 → 5.88 (T8 `6.25`) | 1.37 (2.5 %) / 1.46 | 0.6 % | 3.44 / 3.69 | 0.37 / 0.42 |
| `EDGE:M_H:10` | 9.19 → 7.78 (T8 `7.67`) | 2.25 → 6.10 (T8 `6.39`) | 1.54 (2.8 %) / 1.59 | 0.5 % | 3.42 / 3.62 | 0.31 / 0.35 |
| `EDGE:M_I:00` | 8.16 → 6.56 (T8 `6.44`) | 2.37 → 6.21 (T8 `6.62`) | 1.72 (3.1 %) / 1.82 | 1.2 % | 3.44 / 3.77 | 0.45 / 0.51 |
| `EDGE:M_I:01` | 8.36 → 6.82 (T8 `6.64`) | 2.31 → 6.06 (T8 `6.49`) | 1.53 (2.8 %) / 1.65 | 0.6 % | 3.43 / 3.72 | 0.39 / 0.46 |
| `EDGE:M_I:10` | 8.63 → 6.87 (T8 `6.73`) | 2.35 → 6.38 (T8 `6.70`) | 1.53 (2.8 %) / 1.59 | 0.2 % | 3.21 / 3.47 | 0.45 / 0.47 |
| `EDGE:M_O:00` | 7.81 → 6.51 (T8 `6.27`) | 2.38 → 5.87 (T8 `6.44`) | 1.31 (2.4 %) / 1.44 | 1.4 % | 3.78 / 4.11 | 0.34 / 0.39 |
| `EDGE:M_O:01` | 8.22 → 6.94 (T8 `6.80`) | 2.23 → 5.89 (T8 `6.34`) | 1.49 (2.7 %) / 1.60 | 1.4 % | 3.70 / 3.98 | 0.34 / 0.41 |
| `EDGE:M_O:10` | 8.31 → 6.90 (T8 `6.71`) | 2.20 → 5.94 (T8 `6.41`) | 1.53 (2.8 %) / 1.64 | 1.2 % | 3.66 / 3.96 | 0.46 / 0.50 |
| `EDGE:M_R:00` | 7.87 → 6.70 (T8 `6.49`) | 2.02 → 5.41 (T8 `5.88`) | 1.52 (2.7 %) / 1.63 | 1.1 % | 3.96 / 4.28 | 0.41 / 0.47 |
| `EDGE:M_R:01` | 7.91 → 6.57 (T8 `6.42`) | 2.08 → 5.64 (T8 `5.95`) | 1.42 (2.5 %) / 1.48 | 0.3 % | 3.59 / 3.84 | 0.39 / 0.45 |
| `EDGE:M_R:10` | 8.15 → 6.93 (T8 `6.83`) | 1.89 → 5.34 (T8 `5.66`) | 1.58 (2.8 %) / 1.69 | 0.2 % | 3.68 / 3.96 | 0.46 / 0.51 |
| `EDGE:O_E:00` | 8.11 → 6.66 (T8 `6.57`) | 2.19 → 5.89 (T8 `6.23`) | 1.53 (2.8 %) / 1.68 | 1.6 % | 3.35 / 3.60 | 0.32 / 0.36 |
| `EDGE:O_E:01` | 7.79 → 6.23 (T8 `6.10`) | 2.02 → 5.55 (T8 `5.92`) | 1.29 (2.3 %) / 1.37 | 0.9 % | 3.53 / 3.78 | 0.37 / 0.43 |
| `EDGE:O_E:10` | 8.08 → 6.59 (T8 `6.50`) | 2.02 → 5.73 (T8 `5.97`) | 1.44 (2.6 %) / 1.51 | 0.9 % | 3.16 / 3.33 | 0.32 / 0.34 |
| `EDGE:O_H:00` | 8.78 → 7.50 (T8 `7.29`) | 2.40 → 6.07 (T8 `6.54`) | 1.36 (2.5 %) / 1.47 | 1.6 % | 3.59 / 3.85 | 0.27 / 0.31 |
| `EDGE:O_H:01` | 8.13 → 6.71 (T8 `6.59`) | 2.18 → 5.86 (T8 `6.24`) | 1.50 (2.7 %) / 1.61 | 0.6 % | 3.58 / 3.82 | 0.39 / 0.43 |
| `EDGE:O_H:10` | 9.03 → 7.62 (T8 `7.42`) | 2.33 → 6.05 (T8 `6.54`) | 1.29 (2.3 %) / 1.39 | 1.2 % | 3.61 / 3.91 | 0.33 / 0.38 |
| `EDGE:O_I:00` | 7.52 → 6.15 (T8 `6.00`) | 2.21 → 5.76 (T8 `6.18`) | 1.38 (2.5 %) / 1.50 | 1.4 % | 3.38 / 3.69 | 0.32 / 0.37 |
| `EDGE:O_I:01` | 7.81 → 6.53 (T8 `6.42`) | 2.19 → 5.84 (T8 `6.19`) | 1.40 (2.5 %) / 1.48 | 0.6 % | 3.33 / 3.53 | 0.37 / 0.45 |
| `EDGE:O_I:10` | 7.71 → 6.34 (T8 `6.19`) | 2.19 → 5.89 (T8 `6.26`) | 1.32 (2.4 %) / 1.39 | 0.6 % | 3.34 / 3.60 | 0.38 / 0.43 |
| `EDGE:R_E:00` | 7.95 → 6.67 (T8 `6.56`) | 1.60 → 4.90 (T8 `5.24`) | 2.03 (3.6 %) / 2.12 | 0.8 % | 3.54 / 3.79 | 0.30 / 0.35 |
| `EDGE:R_E:01` | 10.10 → 8.95 (T8 `8.80`) | 1.61 → 5.25 (T8 `5.67`) | 1.61 (2.9 %) / 1.70 | 0.8 % | 3.56 / 3.80 | 0.34 / 0.39 |
| `EDGE:R_E:10` | 8.13 → 6.31 (T8 `6.22`) | 3.43 → 7.82 (T8 `8.09`) | 0.99 (1.8 %) / 1.04 | 0.0 % | 2.92 / 3.07 | 0.33 / 0.35 |
| `EDGE:R_H:00` | 8.79 → 7.45 (T8 `7.33`) | 2.02 → 5.84 (T8 `6.14`) | 1.74 (3.1 %) / 1.82 | 0.6 % | 3.36 / 3.55 | 0.33 / 0.36 |
| `EDGE:R_H:01` | 7.91 → 7.10 (T8 `6.97`) | 1.76 → 4.80 (T8 `5.22`) | 1.53 (2.8 %) / 1.63 | 0.8 % | 3.58 / 3.88 | 0.34 / 0.40 |
| `EDGE:R_H:10` | 8.57 → 6.31 (T8 `6.18`) | 2.49 → 6.86 (T8 `7.12`) | 1.37 (2.5 %) / 1.42 | 0.9 % | 3.20 / 3.39 | 0.29 / 0.31 |
| `EDGE:R_I:00` | 7.73 → 6.40 (T8 `6.23`) | 2.08 → 5.84 (T8 `6.23`) | 1.63 (2.9 %) / 1.75 | 0.8 % | 3.42 / 3.69 | 0.30 / 0.34 |
| `EDGE:R_I:01` | 8.45 → 7.29 (T8 `7.12`) | 1.91 → 5.26 (T8 `5.66`) | 1.37 (2.5 %) / 1.48 | 0.8 % | 3.38 / 3.64 | 0.39 / 0.46 |
| `EDGE:R_I:10` | 8.30 → 7.05 (T8 `6.91`) | 1.88 → 5.42 (T8 `5.76`) | 1.64 (3.0 %) / 1.74 | 0.6 % | 3.55 / 3.86 | 0.36 / 0.40 |
| `EDGE:R_O:00` | 7.72 → 6.53 (T8 `6.28`) | 1.91 → 5.33 (T8 `5.92`) | 1.68 (3.0 %) / 1.78 | 0.9 % | 3.97 / 4.30 | 0.35 / 0.42 |
| `EDGE:R_O:01` | 7.54 → 5.64 (T8 `5.53`) | 2.68 → 6.84 (T8 `7.10`) | 1.50 (2.7 %) / 1.58 | 0.0 % | 3.47 / 3.69 | 0.39 / 0.44 |
| `EDGE:R_O:10` | 7.94 → 6.68 (T8 `6.48`) | 1.83 → 4.97 (T8 `5.44`) | 1.15 (2.1 %) / 1.26 | 1.4 % | 3.77 / 4.14 | 0.38 / 0.44 |

- **Profil temporel global des rappels `2/2` (Jeu édité)** : T1: 0.00 · T2: 0.00 · T3: 0.06 · T4: 0.30 · T5: 0.63 · T6: 0.85 · T7: 1.18 · T8: 0.42
- **Profil temporel global des orphelins `1/2` (Jeu édité)** : T1: 0.00 · T2: 0.00 · T3: 0.01 · T4: 0.03 · T5: 0.05 · T6: 0.06 · T7: 0.14 · T8: 0.08
- **Répartition par famille rappelée (`2/2`)** : Gardiens `2.62` · Rêves `0.58` · Nids `0.24`

## 2quater. Diagnostics v7.3 : Le Patron, Fins déverrouillées (T1–T7), Contrefactuel T8 & Persistance

- **Périmètre focal** : `B2` | **Terminologie active** : *Le Patron* · *La fumée du cigare* · *La Piste des Gardiens* · *Le Campement*

### A. Distribution déverrouillée des fins (Tours 1 à 8)

- **Sommeil du Patron (`6.9 %`, Acte 1 `0.0 %`)** : T1: 0.0 % · T2: 0.0 % · T3: 0.0 % · T4: 0.0 % · T5: 0.2 % · T6: 1.8 % · T7: 4.9 %
- **Éveil de la Forêt (`27.1 %`, Acte 1 `0.0 %`)** : T1: 0.0 % · T2: 0.0 % · T3: 0.0 % · T4: 0.0 % · T5: 0.6 % · T6: 5.7 % · T7: 20.8 %
- **Fin normale Tour 8** : `66.0 %` | **Effondrement (`0` arbre)** : `0.0 %`
- **Zoom assises `a = 1` Animal sauvage (`18` assises, `2070` parties)** : Éveil Acte 1 (`T1–T4`) = `0.10 %` · Éveil total = `29.8 %` · Survie moyenne = `75.8 %`

| Strate | Parties | Survie | Tour 8 | Sommeil du Patron | Éveil de la Forêt | Fins Acte 1 (`T1–T4`) |
|---|---:|---:|---:|---:|---:|---:|
| `0` Peuple(s) onirique(s) | 790 | 80.7 % | 79.5 % | 0.0 % | 20.5 % | 0.00 % |
| `1` Peuple(s) onirique(s) | 8160 | 76.9 % | 73.1 % | 3.4 % | 23.5 % | 0.04 % |
| `2` Peuple(s) onirique(s) | 21820 | 80.2 % | 62.8 % | 8.5 % | 28.7 % | 0.01 % |
| Animaux sauvages `a=0` | 100 | 77.7 % | 100.0 % | 0.0 % | 0.0 % | 0.00 % |
| Animaux sauvages `a=1` | 2070 | 75.8 % | 66.8 % | 3.4 % | 29.8 % | 0.10 % |
| Animaux sauvages `a=2` | 10170 | 77.9 % | 66.3 % | 6.6 % | 27.0 % | 0.03 % |
| Animaux sauvages `a=3` | 18430 | 80.5 % | 65.4 % | 7.5 % | 27.0 % | 0.00 % |

### B. Gain / Coût réel d'un arrêt anticipé (`Arbres(T_exploit) - Arbres(T8)`) & Persistance

| Sous-ensemble | Parties | Moyenne (arbres) | Médiane | Écart-type | IQR (`P75-P25`) | `% > 0` (conclure gagne) | `% = 0` | `% < 0` (T8 gagne) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Toutes fins anticipées | 10478 | `-0.78` | `+0.0` | 1.37 | 2.00 | 9.3 % | 42.0 % | 48.7 % |
| Sommeil du Patron | 2135 | `-0.69` | `+0.0` | 1.58 | 2.00 | 13.6 % | 42.8 % | 43.6 % |
| Éveil de la Forêt | 8343 | `-0.81` | `+0.0` | 1.31 | 2.00 | 8.2 % | 41.8 % | 50.0 % |
| Déclenchée au `T4` | 5 | `+0.00` | `+0.0` | 2.24 | 2.00 | 40.0 % | 20.0 % | 40.0 % |
| Déclenchée au `T5` | 247 | `-0.60` | `-1.0` | 1.93 | 2.00 | 21.5 % | 27.9 % | 50.6 % |
| Déclenchée au `T6` | 2299 | `-0.93` | `-1.0` | 1.63 | 2.00 | 12.9 % | 30.3 % | 56.8 % |
| Déclenchée au `T7` | 7927 | `-0.75` | `+0.0` | 1.26 | 2.00 | 7.9 % | 45.8 % | 46.3 % |

- **Persistance des fenêtres sur `T_exploit + 1 .. T8`** : maintenue à `T+1` dans `79.5 %` des cas · intacte jusqu'au T8 `76.6 %` · brisée au moins une fois `23.4 %` · réapparue après rupture `3.8 %`.
- **Réorientation en mode continuation** : `0.77` tuiles supplémentaires rappelées en *Repousse* après la victoire photographiée.

### C. Radiographie mécanique de « Le Patron »

- **Visites ciblées (Cas A)** : `2.27` / partie (`0` extraite : `7.5 %` · `1` extraite : `44.9 %` · `2` extraites : `47.6 %`).
- **Inspections générales surprises (Cas B, ouverture)** : `0.56` / partie.
- **Privilège des Oiseaux face au Patron** (`27404` tirages vus) : gardé `9.1 %` vs remis au sac `90.9 %`.
- **Tuiles actives démontées (Jeu édité)** : `1.83` / partie (dont Acte 1 : `1.60`) — *La Piste des Gardiens* `0.69` · *La fumée du cigare (Rêves)* `0.83` · *Nids* `0.31` (alignements de Sommeil brisés : `0.000` / partie).
- **Vigilance `4J + Insectes`** : démontages Acte 1 = `1.91` / total `2.33` (survie `72.9 %`) vs `4J sans I` : Acte 1 = `1.48` / total `1.70` (survie `79.0 %`).

## 2quinquies. Diagnostics v7.4 : Marche des Rêves (Rang 1), Stationnement Sommeil & Efficacité Essaim (4J)

- **Périmètre focal** : `B2`

### A. Stratification des fins par nombre de Peuples oniriques (`o = 0, 1, 2`)

| Strate (`o`) | Assises | Parties | Survie Édité | Survie T8 | Tour 8 | Sommeil (`A1` / `A2`) | Éveil (`A1` / `A2`) |
|---|---:|---:|---:|---:|---:|---:|---:|
| `o_0` | 7 | 790 | 80.7 % | 80.8 % | 79.5 % | 0.0 % (`0.0` / `0.0`) | 20.5 % (`0.0` / `20.5`) |
| `o_1` | 60 | 8160 | 76.9 % | 77.2 % | 73.1 % | 3.4 % (`0.0` / `3.4`) | 23.5 % (`0.0` / `23.5`) |
| `o_2` | 130 | 21820 | 80.2 % | 80.7 % | 62.8 % | 8.5 % (`0.0` / `8.5`) | 28.7 % (`0.0` / `28.7`) |

### B. Marche des Rêves vers le rang 1 & Stationnement (« bouton d'attente » Sommeil)

- **Rêves inhalés au rang 1 (rappelés en *Repousse*)** : `0.58` / partie (`0.59` sur parties oniriques `o >= 1`).
- **Rêves démontés par *Le Patron*** : `0.829` / partie (dont au **rang 1** : `0.060` / partie).
- **Tours de stationnement au rang 1** (Rêve au rang 1 pouvant conclure *Le Sommeil* mais laissé en attente) : `0.000` / partie (`0.000` sur `o >= 1`).

### C. Efficacité de l'Essaim & Sous-familles `4 joueurs`

- **Tables avec Insectes (`25900` parties)** : Déploiement Nids = `18.4 %` *La fumée du cigare* (`BUG`) / `81.6 %` *Forêt* · Inutilisés fin de partie (Édité) = `1.78` *fumée* / `12.61` *forêt* · Parades avec Insectes = `0.93` / partie.
- **`G13 Le Singe-Capucin` sur *Le Campement*** : `25.9 %` (`11432` *Campement* vs `32799` *Forêt*).

| Sous-famille `4J` | Assises | Parties | Survie Édité | Survie T8 | Tour 8 | Sommeil | Éveil | BUG% Nids | Parades Ins. |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `4J sans Insectes` | 15 | 1950 | 79.0 % | 79.1 % | 65.0 % | 11.4 % | 23.5 % | — | — |
| `4J + Insectes sans Humains` | 12 | 1560 | 75.3 % | 75.8 % | 73.5 % | 0.8 % | 25.7 % | 19.0 % | 1.70 |
| `4J + Humains + Insectes` | 18 | 2340 | 71.2 % | 71.6 % | 79.7 % | 2.4 % | 17.9 % | 18.0 % | 1.44 |
| `4J + Insectes (total)` | 30 | 3900 | 72.9 % | 73.3 % | 77.3 % | 1.7 % | 21.0 % | 18.4 % | 1.54 |

## 3. Spectre des bots (`B0` → `B3`) et détection de stratégies dégénérées

| Bot | Parties | Survie | CVaR20 | Tour 8 | Sommeil | Éveil | Effondrement |
|---|---:|---:|---:|---:|---:|---:|---:|
| `B2` | 30770 | 79.3 % | 66.7 % | 66.0 % | 6.9 % | 27.1 % | 0.0 % |

## 4. Équilibrage par nombre de joueurs (3J–6J)

| Table | Parties | Survie | CVaR20 | Tour 8 | Sommeil | Éveil | Effondrement |
|---|---:|---:|---:|---:|---:|---:|---:|
| 3J | 2000 | 82.8 % | 67.2 % | 62.4 % | 4.1 % | 33.5 % | 0.0 % |
| 4J | 5850 | 74.9 % | 59.4 % | 73.2 % | 5.0 % | 21.9 % | 0.0 % |
| 5J | 11520 | 78.9 % | 67.2 % | 66.4 % | 7.0 % | 26.6 % | 0.0 % |
| 6J | 11400 | 81.4 % | 72.4 % | 62.4 % | 8.4 % | 29.2 % | 0.0 % |

### Couverture des assises canoniques (197 assises / 42 compositions)

**Pires assises (survie la plus basse)** :

| Assise | Composition | Parties | Survie | Sommeil | Éveil | Effondrement |
|---|---|---:|---:|---:|---:|---:|
| `N4-HRMI` | `N4-HMRI` | 10 | 63.6 % | 0.0 % | 10.0 % | 0.0 % |
| `N4-EOMI` | `N4-EMOI` | 10 | 65.0 % | 0.0 % | 10.0 % | 0.0 % |
| `N4-HMIR` | `N4-HMRI` | 10 | 66.8 % | 0.0 % | 0.0 % | 0.0 % |
| `N4-HMOI` | `N4-HMOI` | 10 | 68.0 % | 0.0 % | 10.0 % | 0.0 % |
| `N4-HERI` | `N4-HERI` | 10 | 68.6 % | 0.0 % | 0.0 % | 0.0 % |
| `N4-HEIM` | `N4-HEMI` | 10 | 69.1 % | 10.0 % | 20.0 % | 0.0 % |
| `N4-HEIR` | `N4-HERI` | 10 | 69.1 % | 0.0 % | 20.0 % | 0.0 % |
| `N4-HOMI` | `N4-HMOI` | 10 | 69.1 % | 0.0 % | 10.0 % | 0.0 % |

**Meilleures assises (survie la plus haute)** :

| Assise | Composition | Parties | Survie | Sommeil | Éveil | Effondrement |
|---|---|---:|---:|---:|---:|---:|
| `N3-ERO` | `N3-ERO` | 10 | 93.9 % | 0.0 % | 50.0 % | 0.0 % |
| `N4-HERO` | `N4-HERO` | 10 | 88.9 % | 20.0 % | 20.0 % | 0.0 % |
| `N6-HMEROI` | `N6-HEMROI` | 10 | 88.8 % | 10.0 % | 20.0 % | 0.0 % |
| `N6-HMREOI` | `N6-HEMROI` | 10 | 88.2 % | 0.0 % | 0.0 % | 0.0 % |
| `N3-MOI` | `N3-MOI` | 10 | 87.9 % | 0.0 % | 30.0 % | 0.0 % |
| `N3-HOI` | `N3-HOI` | 10 | 87.9 % | 10.0 % | 20.0 % | 0.0 % |
| `N3-HER` | `N3-HER` | 10 | 87.9 % | 40.0 % | 40.0 % | 0.0 % |
| `N5-HEMRO` | `N5-HEMRO` | 10 | 87.3 % | 20.0 % | 20.0 % | 0.0 % |

## 5. Étude modulaire « Tuiles à blanc » (`EDGE_2X2`)

### Plancher Solo, Retrait Écosystème (LOO) & Levier Synergique (`L_syn = Δ_éco - Δ_solo`)

| Tuile | Δ Solo (vs ALL_NEUTRE) | IC95 Solo | Δ Éco (ALL_ACTIVE - LOO) | IC95 Éco | Levier Synergique `L_syn` | p-Holm |
|---|---:|---|---:|---|---:|---:|
| `G10` | — | — | +3.07 pts | [+2.4, +3.8] | — | 0.0000 |
| `R7` | — | — | +2.00 pts | [+1.3, +2.7] | — | 0.0000 |
| `G14` | — | — | -1.68 pts | [-2.3, -1.1] | — | 0.0000 |
| `G5` | — | — | +1.64 pts | [+0.8, +2.5] | — | 0.0047 |
| `R8` | — | — | +1.33 pts | [+0.7, +1.9] | — | 0.0008 |
| `R2` | — | — | +1.02 pts | [+0.5, +1.5] | — | 0.0030 |
| `G7` | — | — | -0.86 pts | [-1.2, -0.5] | — | 0.0002 |
| `R9` | — | — | +0.78 pts | [+0.1, +1.4] | — | 0.3255 |
| `G13` | — | — | -0.58 pts | [-1.2, +0.0] | — | 0.8672 |
| `G3` | — | — | -0.54 pts | [-0.9, -0.2] | — | 0.1080 |
| `R5` | — | — | -0.52 pts | [-1.0, -0.0] | — | 0.6274 |
| `G1` | — | — | -0.51 pts | [-0.9, -0.1] | — | 0.2475 |
| `R10` | — | — | -0.49 pts | [-1.0, +0.1] | — | 1.0000 |
| `M4` | — | — | -0.49 pts | [-1.0, +0.0] | — | 1.0000 |
| `G8` | — | — | +0.46 pts | [-0.0, +0.9] | — | 0.8819 |
| `G15` | — | — | +0.45 pts | [+0.2, +0.7] | — | 0.0730 |
| `G2` | — | — | -0.45 pts | [-0.8, -0.1] | — | 0.4722 |
| `R3` | — | — | +0.43 pts | [-0.1, +1.0] | — | 1.0000 |
| `M3` | — | — | -0.33 pts | [-0.7, +0.0] | — | 1.0000 |
| `M2` | — | — | -0.33 pts | [-1.0, +0.3] | — | 1.0000 |
| `M1` | — | — | -0.33 pts | [-0.8, +0.1] | — | 1.0000 |
| `G4` | — | — | -0.27 pts | [-0.6, +0.1] | — | 1.0000 |
| `R4` | — | — | +0.24 pts | [-0.4, +0.9] | — | 1.0000 |
| `G9` | — | — | -0.20 pts | [-0.8, +0.4] | — | 1.0000 |
| `R1` | — | — | +0.18 pts | [-0.4, +0.8] | — | 1.0000 |
| `G12` | — | — | -0.17 pts | [-0.5, +0.2] | — | 1.0000 |
| `G11` | — | — | +0.17 pts | [-0.2, +0.5] | — | 1.0000 |
| `R6` | — | — | +0.09 pts | [-0.4, +0.6] | — | 1.0000 |
| `M5` | — | — | -0.06 pts | [-0.5, +0.3] | — | 1.0000 |
| `G6` | — | — | -0.03 pts | [-0.4, +0.4] | — | 1.0000 |

### Carrés factoriels `2×2` des lisières (`I_2x2 = Y11 - Y10 - Y01 + Y00`)

| Lisière | Paire | Fond | Y00 | Y10 (A) | Y01 (B) | Y11 (A+B) | Interaction `I_2x2` | IC95 `I_2x2` |
|---|---|---|---:|---:|---:|---:|---:|---|
| `H_E` | `R1`+`R2` | `ALL_ACTIVE` | 77.3 % | 78.3 % | 79.2 % | 79.3 % | -0.85 pts | [-1.6, -0.1] |
| `R_H` | `G9`+`R4` | `ALL_ACTIVE` | 78.6 % | 79.2 % | 79.6 % | 79.4 % | -0.84 pts | [-1.6, -0.1] |
| `R_I` | `G14`+`M2` | `ALL_ACTIVE` | 79.2 % | 78.2 % | 79.5 % | 77.9 % | -0.66 pts | [-1.4, +0.1] |
| `R_E` | `G10`+`R8` | `ALL_ACTIVE` | 76.8 % | 80.5 % | 78.7 % | 81.8 % | -0.60 pts | [-1.3, +0.1] |
| `E_I` | `R10`+`M5` | `ALL_ACTIVE` | 78.8 % | 78.9 % | 79.3 % | 78.8 % | -0.60 pts | [-1.1, -0.1] |
| `M_E` | `G8`+`R7` | `ALL_ACTIVE` | 77.8 % | 78.7 % | 80.2 % | 80.7 % | -0.48 pts | [-1.1, +0.2] |
| `M_I` | `G13`+`M1` | `ALL_ACTIVE` | 78.6 % | 78.4 % | 78.7 % | 78.1 % | -0.44 pts | [-1.0, +0.1] |
| `M_O` | `G3`+`G4` | `ALL_ACTIVE` | 80.7 % | 79.7 % | 80.0 % | 79.4 % | +0.41 pts | [-0.1, +0.9] |
| `R_O` | `G5`+`G6` | `ALL_ACTIVE` | 79.9 % | 81.8 % | 80.2 % | 81.8 % | -0.33 pts | [-1.0, +0.3] |
| `M_R` | `G1`+`G2` | `ALL_ACTIVE` | 80.1 % | 79.8 % | 79.9 % | 79.4 % | -0.27 pts | [-0.7, +0.2] |
| `M_H` | `G7`+`R3` | `ALL_ACTIVE` | 79.0 % | 78.3 % | 79.6 % | 78.8 % | -0.21 pts | [-0.8, +0.4] |
| `O_I` | `G15`+`M3` | `ALL_ACTIVE` | 80.3 % | 80.9 % | 80.1 % | 80.6 % | -0.19 pts | [-0.6, +0.2] |
| `H_I` | `R6`+`M4` | `ALL_ACTIVE` | 79.0 % | 79.2 % | 78.6 % | 78.7 % | -0.13 pts | [-0.7, +0.5] |
| `O_E` | `G12`+`R9` | `ALL_ACTIVE` | 79.1 % | 78.9 % | 79.9 % | 79.7 % | -0.06 pts | [-0.6, +0.5] |
| `O_H` | `G11`+`R5` | `ALL_ACTIVE` | 80.3 % | 80.5 % | 79.8 % | 79.9 % | +0.05 pts | [-0.4, +0.5] |

## 11. Comparatif CRN v7.0 des profils de Réglette (bot référence `B2`)

### Seuils officiels du Cœur v7.0

| Seuil officiel v7.0 | `PROFIL_A_V7` |
|---|---:|
| Survie moyenne finale | 79.34 % |
| Pires 20 % / CVaR_20% (`>= 48 %`) | 66.68 % (PASS · VALIDATED) |
| Dispersion inter-assises brute (`<= 28 pts`) | 26.64 pts (PASS · IC95 incertain) |
| Écart survie 3J ↔ 6J (`<= 8,7 pts`) | 1.40 pts (PASS · VALIDATED) |
| Avantage planificateur `B3 - B2` (`<= 2,5 pts`) | — (NA) |
| Dette mémoire (`== 0`) | 0 (PASS · VALIDATED) |

### Indicateurs diagnostiques, calibration & ergonomie v7.0

| Indicateur diagnostique | `PROFIL_A_V7` |
|---|---:|
| Survie moyenne fin Acte 1 (Tour 4) | 73.89 % |
| Quantile `P20` (20e centile) | 72.73 % |
| Dispersion corrigée Empirical-Bayes (IC95 brute) | 26.10 pts [25.68; 28.59] |
| Gain `B2 - B1` / `B2_OPEN - B2` | — / — |
| 30 assises Humains sans Entités (survie / Sommeil) | 74.72 % / 4.61 % |
| Focus `M—H—I` (survie / Sommeil) | 72.30 % / 0.00 % |
| Taux d'Éveil global / Fins Tour 5 | 27.11 % / 0.80 % |
| Focus `{M, R, O}` (Éveil / Fins T5 / survie) | 15.00 % / 0.00 % / 84.36 % |
| Frappes à blanc total (vide + Abatteuse 0 Arbre) | 17.69 % (10.49% + 7.19%) |
| Taux de Ratissage (parties / tour moyen) | 22.03 % (T3.57) |
| Manipulations physiques (repère `< 537`) | 678.26 (FAIL) |
| Ratio gestes / décision (repère `< 2,56`) | 2.72 (FAIL) |
| Faux dilemmes Ockham > 90 % (repère `< 19`) | — (NA) |

### Ventilation Éveil & Fins au Tour 5 par `N` et par `A`

| Strate | `PROFIL_A_V7` (Éveil / T5 / Survie) |
|---|---:|
| `3J` | 33.50% / 3.30% / 82.83% |
| `4J` | 21.85% / 0.50% / 74.89% |
| `5J` | 26.65% / 0.64% / 78.92% |
| `6J` | 29.17% / 0.68% / 81.43% |
| `A=0` | 0.00% / 0.00% / 77.67% |
| `A=1` | 29.81% / 2.08% / 75.84% |
| `A=2` | 27.03% / 0.83% / 77.92% |
| `A=3` | 27.00% / 0.65% / 80.53% |
