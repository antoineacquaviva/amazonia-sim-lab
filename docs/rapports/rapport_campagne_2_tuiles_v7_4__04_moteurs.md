# Rapport d'analyse — `campagne_2_tuiles_v7_4__04_moteurs`

- **Campagne** : `campagne_2_tuiles_v7_4__04_moteurs` | **Verdict** : `A_SURVEILLER`
- **Généré (UTC)** : `2026-12-04T09:53:30Z` | **Mode** : `4` | **Parties simulées** : `39 400`
- **Tables** : `ALL_197_ASSISES` (`[3, 4, 5, 6]`) | **Bots** : `B2`
- **Digest complet (données brutes)** : `data/digests/digest_campagne_2_tuiles_v7_4__04_moteurs.json`

## 1. Alertes automatiques d'équilibrage

- **🟠 VIGILANCE** (`ECART_3J_6J`) : Écart inter-tailles modéré (8.1 pts : 4J vs 3J).
- **🟠 VIGILANCE** (`DISPERSION_197_ASSISES`) : Dispersion forte sur les assises (40.9 pts : N4-HRMI=55.5% vs N3-ERO=96.4%).
- **🟠 VIGILANCE** (`MANIPULATION_ELEVEE`) : Ratio manipulation/décision élevé (2.97 > 1.8).

## 2. Indicateurs globaux

| Métrique | Valeur |
|---|---:|
| Survie moyenne (ratio arbres) | 76.4 % |
| Queue basse CVaR20 | 62.2 % |
| Fin Tour 8 | 62.9 % |
| Fin Sommeil (Rêves rang 1) | 4.1 % |
| Fin Éveil (Gardiens A+1) | 33.0 % |
| Effondrement (0 arbre) | 0.0 % |
| Durée moyenne | 7.46 tours |

## 2bis. Double horizon : Jeu édité (arrêt anticipé) vs Poursuite Tour 8 complet

| Indicateur | Jeu édité (arrêt anticipé) | Tour 8 complet | Écart `T8 - Édité` |
|---|---:|---:|---:|
| Survie moyenne (ratio arbres) | 76.4 % | 76.6 % | +0.23 pts (`IC95 [+0.17, +0.28] pts`) |
| Queue basse CVaR20 | 62.2 % | 62.2 % | +0.01 pts |
| Effondrement (0 arbre) | 0.0 % | 0.0 % | 0.00 pts |
| Durée moyenne | 7.46 tours | 8.00 tours | +0.54 tours |
| Gestes physiques / partie | 627.0 | 667.3 | +40.3 |

- **Sous-ensemble à fin anticipée poursuivie** : `14605` parties (`37.1 %` du total) — survie à la clôture `79.8 %` → survie au Tour 8 `80.4 %` (usure post-victoire `+0.61 pts`).

| Variante | Parties | Survie Jeu édité | CVaR20 Édité | Survie Tour 8 | CVaR20 T8 | Écart `T8 - Édité` |
|---|---:|---:|---:|---:|---:|---:|
| `ALL_ACTIVE` | 985 | 79.4 % | 66.2 % | 79.9 % | 66.6 % | +0.50 pts |
| `ALL_NEUTRE` | 985 | 70.0 % | 55.7 % | 69.7 % | 55.5 % | -0.30 pts |
| `MOTOR_ABLATION:ALTERATION_LOIS` | 985 | 76.8 % | 63.3 % | 77.2 % | 63.6 % | +0.40 pts |
| `MOTOR_ABLATION:DUEL_TERRAIN_THERMIQUE` | 985 | 79.1 % | 66.1 % | 79.8 % | 66.5 % | +0.61 pts |
| `MOTOR_ABLATION:ESSAIM_NIDS` | 985 | 80.2 % | 66.4 % | 80.5 % | 66.5 % | +0.35 pts |
| `MOTOR_ABLATION:MOTEUR_ALTERATION` | 985 | 75.1 % | 61.8 % | 75.2 % | 61.8 % | +0.10 pts |
| `MOTOR_ABLATION:MOTEUR_CHAMANES` | 985 | 78.6 % | 66.1 % | 79.0 % | 66.3 % | +0.37 pts |
| `MOTOR_ABLATION:MOTEUR_DUEL_TERRAIN` | 985 | 79.6 % | 67.3 % | 80.1 % | 67.4 % | +0.53 pts |
| `MOTOR_ABLATION:MOTEUR_ESSAIM_NIDS` | 985 | 80.0 % | 67.1 % | 80.5 % | 67.3 % | +0.41 pts |
| `MOTOR_ABLATION:MOTEUR_SOMMEIL_REGLETTE` | 985 | 76.3 % | 62.5 % | 76.3 % | 62.6 % | +0.08 pts |
| `MOTOR_ABLATION:MOTEUR_THERMIQUE_PIEGE_CROC` | 985 | 76.5 % | 62.8 % | 76.8 % | 62.9 % | +0.27 pts |
| `MOTOR_ABLATION:MOTEUR_VIGIE_POSTURE` | 985 | 78.1 % | 65.8 % | 78.7 % | 66.1 % | +0.65 pts |
| `MOTOR_ABLATION:POSTURE_VIGIE_REDEPLOIEMENT` | 985 | 80.0 % | 66.6 % | 80.5 % | 66.9 % | +0.54 pts |
| `MOTOR_ABLATION:ROLE_ALLIANCES_3K2` | 985 | 77.9 % | 65.5 % | 78.4 % | 65.8 % | +0.43 pts |
| `MOTOR_ABLATION:ROLE_AUTONOMIE_A0` | 985 | 78.6 % | 65.6 % | 78.9 % | 65.8 % | +0.29 pts |
| `MOTOR_ABLATION:ROLE_LEVIERS_REVE` | 985 | 76.3 % | 62.7 % | 76.5 % | 62.8 % | +0.25 pts |
| `MOTOR_ABLATION:ROLE_LOIS_PASSIVES` | 985 | 78.4 % | 65.0 % | 78.8 % | 65.3 % | +0.32 pts |
| `MOTOR_ABLATION:ROLE_PASSERELLES_HORLOGE` | 985 | 78.2 % | 65.3 % | 78.6 % | 65.4 % | +0.40 pts |
| `MOTOR_ABLATION:ROLE_TWISTS_FORTS_2K3` | 985 | 79.6 % | 66.4 % | 80.0 % | 66.6 % | +0.45 pts |
| `MOTOR_ABLATION:ROLE_TWISTS_LEGERS_C6` | 985 | 78.5 % | 65.7 % | 79.0 % | 65.8 % | +0.48 pts |
| `MOTOR_ABLATION:SOMMEIL_REVES` | 985 | 76.9 % | 63.6 % | 77.2 % | 63.6 % | +0.24 pts |
| `MOTOR_SOLO:ALTERATION_LOIS` | 985 | 76.0 % | 61.9 % | 76.1 % | 61.7 % | +0.14 pts |
| `MOTOR_SOLO:DUEL_TERRAIN_THERMIQUE` | 985 | 73.4 % | 58.7 % | 73.2 % | 58.7 % | -0.14 pts |
| `MOTOR_SOLO:ESSAIM_NIDS` | 985 | 73.8 % | 60.1 % | 73.7 % | 59.8 % | -0.14 pts |
| `MOTOR_SOLO:MOTEUR_ALTERATION` | 985 | 78.8 % | 64.8 % | 79.5 % | 65.0 % | +0.68 pts |
| `MOTOR_SOLO:MOTEUR_CHAMANES` | 985 | 74.3 % | 59.6 % | 74.3 % | 59.7 % | +0.06 pts |
| `MOTOR_SOLO:MOTEUR_DUEL_TERRAIN` | 985 | 74.3 % | 59.8 % | 74.4 % | 60.0 % | +0.05 pts |
| `MOTOR_SOLO:MOTEUR_ESSAIM_NIDS` | 985 | 74.3 % | 60.9 % | 74.2 % | 60.8 % | -0.01 pts |
| `MOTOR_SOLO:MOTEUR_SOMMEIL_REGLETTE` | 985 | 76.7 % | 63.5 % | 77.1 % | 63.7 % | +0.42 pts |
| `MOTOR_SOLO:MOTEUR_THERMIQUE_PIEGE_CROC` | 985 | 77.7 % | 64.1 % | 77.8 % | 64.3 % | +0.19 pts |
| `MOTOR_SOLO:MOTEUR_VIGIE_POSTURE` | 985 | 75.4 % | 60.7 % | 75.6 % | 60.7 % | +0.10 pts |
| `MOTOR_SOLO:POSTURE_VIGIE_REDEPLOIEMENT` | 985 | 70.9 % | 57.6 % | 70.7 % | 57.5 % | -0.24 pts |
| `MOTOR_SOLO:ROLE_ALLIANCES_3K2` | 985 | 75.1 % | 59.2 % | 75.1 % | 59.0 % | +0.02 pts |
| `MOTOR_SOLO:ROLE_AUTONOMIE_A0` | 985 | 73.7 % | 59.5 % | 74.0 % | 59.5 % | +0.25 pts |
| `MOTOR_SOLO:ROLE_LEVIERS_REVE` | 985 | 75.6 % | 62.1 % | 75.9 % | 62.1 % | +0.31 pts |
| `MOTOR_SOLO:ROLE_LOIS_PASSIVES` | 985 | 72.7 % | 58.3 % | 72.6 % | 58.1 % | -0.07 pts |
| `MOTOR_SOLO:ROLE_PASSERELLES_HORLOGE` | 985 | 74.3 % | 60.9 % | 74.2 % | 60.8 % | -0.09 pts |
| `MOTOR_SOLO:ROLE_TWISTS_FORTS_2K3` | 985 | 73.2 % | 59.5 % | 73.1 % | 59.3 % | -0.04 pts |
| `MOTOR_SOLO:ROLE_TWISTS_LEGERS_C6` | 985 | 74.9 % | 61.4 % | 74.9 % | 61.6 % | +0.03 pts |
| `MOTOR_SOLO:SOMMEIL_REVES` | 985 | 75.1 % | 61.9 % | 75.3 % | 61.8 % | +0.17 pts |

## 2ter. Diagnostics v7.2 : Rappel en Repousse, Charge Rouge/Bleu & Érosion Acte 2

- **Périmètre du tableau mécanique** : `B2` cœur de cible par variante

| Variante | Rouges Acte 1→Fin | Bleus Acte 1→Fin | Érosion Acte 2 brute (Édité / T8) | Fins T5 | Rappels `2/2` (Édité / T8) | Orphelins `1/2` (Édité / T8) |
|---|---:|---:|---:|---:|---:|---:|
| `ALL_ACTIVE` | 7.92 → 6.52 (T8 `6.37`) | 2.04 → 5.63 (T8 `5.97`) | 1.44 (2.7 %) / 1.50 | 0.5 % | 3.24 / 3.48 | 0.42 / 0.47 |
| `ALL_NEUTRE` | 8.16 → 7.03 (T8 `6.92`) | 1.91 → 5.87 (T8 `6.25`) | 5.02 (9.4 %) / 5.35 | 3.5 % | 3.95 / 4.08 | 0.34 / 0.35 |
| `MOTOR_ABLATION:ALTERATION_LOIS` | 7.53 → 6.22 (T8 `6.13`) | 1.55 → 4.87 (T8 `5.21`) | 2.03 (3.8 %) / 2.14 | 0.6 % | 3.47 / 3.72 | 0.40 / 0.46 |
| `MOTOR_ABLATION:DUEL_TERRAIN_THERMIQUE` | 7.87 → 6.95 (T8 `6.74`) | 1.80 → 5.00 (T8 `5.50`) | 1.48 (2.8 %) / 1.62 | 1.4 % | 3.63 / 3.97 | 0.39 / 0.45 |
| `MOTOR_ABLATION:ESSAIM_NIDS` | 6.95 → 5.65 (T8 `5.54`) | 2.24 → 5.84 (T8 `6.24`) | 1.77 (3.3 %) / 1.93 | 1.3 % | 3.48 / 3.76 | 0.39 / 0.41 |
| `MOTOR_ABLATION:MOTEUR_ALTERATION` | 7.76 → 6.59 (T8 `6.57`) | 1.99 → 5.56 (T8 `5.83`) | 2.79 (5.2 %) / 2.95 | 1.9 % | 3.43 / 3.61 | 0.33 / 0.38 |
| `MOTOR_ABLATION:MOTEUR_CHAMANES` | 8.51 → 6.60 (T8 `6.43`) | 2.26 → 6.07 (T8 `6.40`) | 1.47 (2.7 %) / 1.53 | 1.3 % | 3.14 / 3.33 | 0.36 / 0.39 |
| `MOTOR_ABLATION:MOTEUR_DUEL_TERRAIN` | 7.54 → 6.76 (T8 `6.53`) | 2.10 → 4.94 (T8 `5.61`) | 1.48 (2.8 %) / 1.69 | 3.4 % | 3.84 / 4.20 | 0.39 / 0.47 |
| `MOTOR_ABLATION:MOTEUR_ESSAIM_NIDS` | 7.05 → 5.75 (T8 `5.63`) | 2.53 → 6.13 (T8 `6.59`) | 1.76 (3.3 %) / 1.94 | 1.2 % | 3.60 / 3.90 | 0.35 / 0.39 |
| `MOTOR_ABLATION:MOTEUR_SOMMEIL_REGLETTE` | 8.35 → 6.29 (T8 `6.18`) | 2.43 → 6.58 (T8 `6.83`) | 2.23 (4.2 %) / 2.33 | 1.6 % | 2.99 / 3.12 | 0.33 / 0.36 |
| `MOTOR_ABLATION:MOTEUR_THERMIQUE_PIEGE_CROC` | 7.22 → 5.74 (T8 `5.42`) | 1.70 → 4.99 (T8 `5.68`) | 2.24 (4.2 %) / 2.46 | 3.4 % | 3.77 / 4.06 | 0.28 / 0.33 |
| `MOTOR_ABLATION:MOTEUR_VIGIE_POSTURE` | 7.83 → 6.46 (T8 `6.17`) | 1.74 → 4.77 (T8 `5.45`) | 1.70 (3.2 %) / 1.90 | 5.0 % | 3.86 / 4.27 | 0.35 / 0.40 |
| `MOTOR_ABLATION:POSTURE_VIGIE_REDEPLOIEMENT` | 7.65 → 6.28 (T8 `6.11`) | 2.14 → 5.55 (T8 `5.95`) | 1.29 (2.4 %) / 1.38 | 1.0 % | 3.34 / 3.60 | 0.43 / 0.48 |
| `MOTOR_ABLATION:ROLE_ALLIANCES_3K2` | 8.28 → 7.13 (T8 `6.96`) | 2.04 → 5.69 (T8 `6.10`) | 1.76 (3.3 %) / 1.87 | 1.2 % | 3.43 / 3.68 | 0.34 / 0.38 |
| `MOTOR_ABLATION:ROLE_AUTONOMIE_A0` | 8.26 → 6.88 (T8 `6.78`) | 2.35 → 6.17 (T8 `6.50`) | 1.78 (3.3 %) / 1.87 | 1.5 % | 3.38 / 3.58 | 0.38 / 0.42 |
| `MOTOR_ABLATION:ROLE_LEVIERS_REVE` | 8.55 → 6.29 (T8 `6.17`) | 2.23 → 6.33 (T8 `6.58`) | 1.87 (3.5 %) / 1.96 | 0.6 % | 2.93 / 3.08 | 0.30 / 0.33 |
| `MOTOR_ABLATION:ROLE_LOIS_PASSIVES` | 7.45 → 6.08 (T8 `5.99`) | 2.19 → 5.77 (T8 `6.06`) | 1.67 (3.1 %) / 1.76 | 0.3 % | 3.24 / 3.44 | 0.39 / 0.44 |
| `MOTOR_ABLATION:ROLE_PASSERELLES_HORLOGE` | 7.67 → 6.58 (T8 `6.48`) | 1.35 → 4.33 (T8 `4.69`) | 1.85 (3.4 %) / 1.98 | 0.7 % | 3.55 / 3.82 | 0.39 / 0.45 |
| `MOTOR_ABLATION:ROLE_TWISTS_FORTS_2K3` | 8.18 → 6.42 (T8 `6.20`) | 2.24 → 5.97 (T8 `6.41`) | 1.40 (2.6 %) / 1.48 | 1.0 % | 3.34 / 3.59 | 0.41 / 0.46 |
| `MOTOR_ABLATION:ROLE_TWISTS_LEGERS_C6` | 8.07 → 6.76 (T8 `6.60`) | 1.69 → 5.07 (T8 `5.53`) | 1.75 (3.3 %) / 1.88 | 1.3 % | 3.49 / 3.79 | 0.36 / 0.41 |
| `MOTOR_ABLATION:SOMMEIL_REVES` | 9.28 → 7.06 (T8 `6.92`) | 2.31 → 6.61 (T8 `6.89`) | 1.78 (3.3 %) / 1.85 | 1.1 % | 2.98 / 3.12 | 0.34 / 0.37 |
| `MOTOR_SOLO:ALTERATION_LOIS` | 8.23 → 7.00 (T8 `6.80`) | 2.43 → 6.22 (T8 `6.84`) | 2.89 (5.4 %) / 3.15 | 3.8 % | 3.85 / 4.10 | 0.28 / 0.29 |
| `MOTOR_SOLO:DUEL_TERRAIN_THERMIQUE` | 7.73 → 6.05 (T8 `5.95`) | 2.21 → 6.23 (T8 `6.58`) | 3.91 (7.3 %) / 4.15 | 2.6 % | 3.49 / 3.62 | 0.33 / 0.34 |
| `MOTOR_SOLO:ESSAIM_NIDS` | 8.26 → 7.05 (T8 `6.85`) | 1.78 → 5.10 (T8 `5.67`) | 3.05 (5.7 %) / 3.39 | 4.1 % | 3.65 / 3.84 | 0.33 / 0.40 |
| `MOTOR_SOLO:MOTEUR_ALTERATION` | 7.35 → 6.00 (T8 `5.49`) | 2.37 → 5.68 (T8 `6.62`) | 1.82 (3.4 %) / 2.00 | 6.0 % | 3.94 / 4.36 | 0.31 / 0.35 |
| `MOTOR_SOLO:MOTEUR_CHAMANES` | 7.04 → 6.27 (T8 `6.17`) | 1.91 → 5.24 (T8 `5.86`) | 3.40 (6.3 %) / 3.78 | 4.5 % | 4.21 / 4.56 | 0.32 / 0.35 |
| `MOTOR_SOLO:MOTEUR_DUEL_TERRAIN` | 7.62 → 5.62 (T8 `5.52`) | 2.20 → 6.35 (T8 `6.67`) | 3.14 (5.8 %) / 3.29 | 1.9 % | 3.34 / 3.48 | 0.23 / 0.25 |
| `MOTOR_SOLO:MOTEUR_ESSAIM_NIDS` | 8.18 → 6.82 (T8 `6.62`) | 1.79 → 5.11 (T8 `5.65`) | 2.97 (5.5 %) / 3.27 | 3.5 % | 3.67 / 3.89 | 0.31 / 0.38 |
| `MOTOR_SOLO:MOTEUR_SOMMEIL_REGLETTE` | 7.20 → 6.43 (T8 `6.24`) | 1.65 → 4.57 (T8 `5.33`) | 2.33 (4.3 %) / 2.66 | 4.9 % | 4.13 / 4.56 | 0.34 / 0.39 |
| `MOTOR_SOLO:MOTEUR_THERMIQUE_PIEGE_CROC` | 8.16 → 6.89 (T8 `6.82`) | 2.53 → 6.33 (T8 `6.72`) | 2.24 (4.2 %) / 2.44 | 1.7 % | 3.63 / 3.87 | 0.39 / 0.42 |
| `MOTOR_SOLO:MOTEUR_VIGIE_POSTURE` | 7.82 → 6.42 (T8 `6.34`) | 2.39 → 6.50 (T8 `6.83`) | 3.06 (5.7 %) / 3.22 | 1.7 % | 3.37 / 3.54 | 0.31 / 0.34 |
| `MOTOR_SOLO:POSTURE_VIGIE_REDEPLOIEMENT` | 8.09 → 6.84 (T8 `6.75`) | 1.91 → 5.83 (T8 `6.19`) | 4.64 (8.7 %) / 4.93 | 3.1 % | 3.97 / 4.11 | 0.28 / 0.29 |
| `MOTOR_SOLO:ROLE_ALLIANCES_3K2` | 7.42 → 5.95 (T8 `5.79`) | 2.14 → 5.70 (T8 `6.15`) | 3.40 (6.3 %) / 3.66 | 2.8 % | 3.84 / 4.04 | 0.34 / 0.36 |
| `MOTOR_SOLO:ROLE_AUTONOMIE_A0` | 7.59 → 6.12 (T8 `5.85`) | 1.85 → 5.24 (T8 `5.88`) | 3.27 (6.1 %) / 3.55 | 4.1 % | 3.95 / 4.25 | 0.29 / 0.32 |
| `MOTOR_SOLO:ROLE_LEVIERS_REVE` | 7.26 → 6.74 (T8 `6.67`) | 1.72 → 4.74 (T8 `5.49`) | 2.75 (5.1 %) / 3.15 | 6.1 % | 4.24 / 4.70 | 0.34 / 0.37 |
| `MOTOR_SOLO:ROLE_LOIS_PASSIVES` | 8.66 → 7.67 (T8 `7.51`) | 1.96 → 5.72 (T8 `6.32`) | 3.93 (7.3 %) / 4.30 | 4.6 % | 4.02 / 4.27 | 0.29 / 0.31 |
| `MOTOR_SOLO:ROLE_PASSERELLES_HORLOGE` | 7.90 → 6.21 (T8 `6.11`) | 2.53 → 6.80 (T8 `7.18`) | 3.28 (6.1 %) / 3.50 | 3.2 % | 3.50 / 3.63 | 0.26 / 0.27 |
| `MOTOR_SOLO:ROLE_TWISTS_FORTS_2K3` | 7.64 → 6.75 (T8 `6.70`) | 1.76 → 5.27 (T8 `5.72`) | 3.71 (6.9 %) / 4.02 | 2.6 % | 3.92 / 4.14 | 0.27 / 0.30 |
| `MOTOR_SOLO:ROLE_TWISTS_LEGERS_C6` | 7.75 → 6.64 (T8 `6.54`) | 2.24 → 6.02 (T8 `6.42`) | 3.30 (6.2 %) / 3.52 | 2.9 % | 3.84 / 4.03 | 0.29 / 0.32 |
| `MOTOR_SOLO:SOMMEIL_REVES` | 6.64 → 5.85 (T8 `5.83`) | 1.64 → 4.66 (T8 `5.29`) | 3.01 (5.6 %) / 3.42 | 6.4 % | 4.15 / 4.56 | 0.33 / 0.36 |

- **Profil temporel global des rappels `2/2` (Jeu édité)** : T1: 0.00 · T2: 0.01 · T3: 0.13 · T4: 0.43 · T5: 0.78 · T6: 0.95 · T7: 0.97 · T8: 0.34
- **Profil temporel global des orphelins `1/2` (Jeu édité)** : T1: 0.00 · T2: 0.00 · T3: 0.01 · T4: 0.03 · T5: 0.05 · T6: 0.07 · T7: 0.12 · T8: 0.05
- **Répartition par famille rappelée (`2/2`)** : Gardiens `2.97` · Rêves `0.36` · Nids `0.29`

## 2quater. Diagnostics v7.3 : Le Patron, Fins déverrouillées (T1–T7), Contrefactuel T8 & Persistance

- **Périmètre focal** : `B2` | **Terminologie active** : *Le Patron* · *La fumée du cigare* · *La Piste des Gardiens* · *Le Campement*

### A. Distribution déverrouillée des fins (Tours 1 à 8)

- **Sommeil du Patron (`4.1 %`, Acte 1 `0.0 %`)** : T1: 0.0 % · T2: 0.0 % · T3: 0.0 % · T4: 0.0 % · T5: 0.2 % · T6: 1.1 % · T7: 2.8 %
- **Éveil de la Forêt (`33.0 %`, Acte 1 `0.2 %`)** : T1: 0.0 % · T2: 0.0 % · T3: 0.0 % · T4: 0.2 % · T5: 2.4 % · T6: 9.9 % · T7: 20.4 %
- **Fin normale Tour 8** : `62.9 %` | **Effondrement (`0` arbre)** : `0.0 %`
- **Zoom assises `a = 1` Animal sauvage (`18` assises, `3600` parties)** : Éveil Acte 1 (`T1–T4`) = `0.97 %` · Éveil total = `41.5 %` · Survie moyenne = `73.5 %`

| Strate | Parties | Survie | Tour 8 | Sommeil du Patron | Éveil de la Forêt | Fins Acte 1 (`T1–T4`) |
|---|---:|---:|---:|---:|---:|---:|
| `0` Peuple(s) onirique(s) | 1400 | 77.9 % | 72.6 % | 0.0 % | 27.4 % | 0.07 % |
| `1` Peuple(s) onirique(s) | 12000 | 74.5 % | 68.2 % | 2.0 % | 29.8 % | 0.25 % |
| `2` Peuple(s) onirique(s) | 26000 | 77.1 % | 60.0 % | 5.2 % | 34.8 % | 0.19 % |
| Animaux sauvages `a=0` | 200 | 71.6 % | 100.0 % | 0.0 % | 0.0 % | 0.00 % |
| Animaux sauvages `a=1` | 3600 | 73.5 % | 56.1 % | 2.4 % | 41.5 % | 0.97 % |
| Animaux sauvages `a=2` | 14400 | 75.5 % | 63.3 % | 4.0 % | 32.6 % | 0.24 % |
| Animaux sauvages `a=3` | 21200 | 77.5 % | 63.5 % | 4.4 % | 32.1 % | 0.06 % |

### B. Gain / Coût réel d'un arrêt anticipé (`Arbres(T_exploit) - Arbres(T8)`) & Persistance

| Sous-ensemble | Parties | Moyenne (arbres) | Médiane | Écart-type | IQR (`P75-P25`) | `% > 0` (conclure gagne) | `% = 0` | `% < 0` (T8 gagne) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Toutes fins anticipées | 14605 | `-0.34` | `+0.0` | 1.49 | 1.00 | 19.6 % | 41.9 % | 38.5 % |
| Sommeil du Patron | 1605 | `-0.41` | `+0.0` | 1.59 | 1.00 | 19.2 % | 42.0 % | 38.8 % |
| Éveil de la Forêt | 13000 | `-0.34` | `+0.0` | 1.47 | 1.00 | 19.7 % | 41.9 % | 38.4 % |
| Déclenchée au `T4` | 81 | `+0.67` | `+1.0` | 1.75 | 3.00 | 53.1 % | 17.3 % | 29.6 % |
| Déclenchée au `T5` | 1030 | `+0.05` | `+0.0` | 1.92 | 2.00 | 34.7 % | 28.8 % | 36.5 % |
| Déclenchée au `T6` | 4341 | `-0.42` | `+0.0` | 1.69 | 1.00 | 23.1 % | 32.5 % | 44.4 % |
| Déclenchée au `T7` | 9153 | `-0.36` | `+0.0` | 1.30 | 1.00 | 16.1 % | 48.0 % | 35.9 % |

- **Persistance des fenêtres sur `T_exploit + 1 .. T8`** : maintenue à `T+1` dans `63.5 %` des cas · intacte jusqu'au T8 `57.4 %` · brisée au moins une fois `42.6 %` · réapparue après rupture `8.2 %`.
- **Réorientation en mode continuation** : `0.67` tuiles supplémentaires rappelées en *Repousse* après la victoire photographiée.

### C. Radiographie mécanique de « Le Patron »

- **Visites ciblées (Cas A)** : `2.19` / partie (`0` extraite : `7.7 %` · `1` extraite : `47.5 %` · `2` extraites : `44.8 %`).
- **Inspections générales surprises (Cas B, ouverture)** : `0.56` / partie.
- **Privilège des Oiseaux face au Patron** (`34931` tirages vus) : gardé `7.2 %` vs remis au sac `92.8 %`.
- **Tuiles actives démontées (Jeu édité)** : `1.82` / partie (dont Acte 1 : `1.45`) — *La Piste des Gardiens* `0.63` · *La fumée du cigare (Rêves)* `0.85` · *Nids* `0.34` (alignements de Sommeil brisés : `0.000` / partie).
- **Vigilance `4J + Insectes`** : démontages Acte 1 = `1.83` / total `2.40` (survie `70.0 %`) vs `4J sans I` : Acte 1 = `1.10` / total `1.42` (survie `76.5 %`).

## 2quinquies. Diagnostics v7.4 : Marche des Rêves (Rang 1), Stationnement Sommeil & Efficacité Essaim (4J)

- **Périmètre focal** : `B2`

### A. Stratification des fins par nombre de Peuples oniriques (`o = 0, 1, 2`)

| Strate (`o`) | Assises | Parties | Survie Édité | Survie T8 | Tour 8 | Sommeil (`A1` / `A2`) | Éveil (`A1` / `A2`) |
|---|---:|---:|---:|---:|---:|---:|---:|
| `o_0` | 7 | 1400 | 77.9 % | 78.0 % | 72.6 % | 0.0 % (`0.0` / `0.0`) | 27.4 % (`0.1` / `27.3`) |
| `o_1` | 60 | 12000 | 74.5 % | 74.7 % | 68.2 % | 2.0 % (`0.0` / `2.0`) | 29.8 % (`0.2` / `29.6`) |
| `o_2` | 130 | 26000 | 77.1 % | 77.4 % | 60.0 % | 5.2 % (`0.0` / `5.2`) | 34.8 % (`0.2` / `34.6`) |

### B. Marche des Rêves vers le rang 1 & Stationnement (« bouton d'attente » Sommeil)

- **Rêves inhalés au rang 1 (rappelés en *Repousse*)** : `0.36` / partie (`0.38` sur parties oniriques `o >= 1`).
- **Rêves démontés par *Le Patron*** : `0.854` / partie (dont au **rang 1** : `0.037` / partie).
- **Tours de stationnement au rang 1** (Rêve au rang 1 pouvant conclure *Le Sommeil* mais laissé en attente) : `0.000` / partie (`0.000` sur `o >= 1`).

### C. Efficacité de l'Essaim & Sous-familles `4 joueurs`

- **Tables avec Insectes (`32000` parties)** : Déploiement Nids = `17.8 %` *La fumée du cigare* (`BUG`) / `82.2 %` *Forêt* · Inutilisés fin de partie (Édité) = `1.37` *fumée* / `10.37` *forêt* · Parades avec Insectes = `1.00` / partie.
- **`G13 Le Singe-Capucin` sur *Le Campement*** : `21.7 %` (`6845` *Campement* vs `24738` *Forêt*).

| Sous-famille `4J` | Assises | Parties | Survie Édité | Survie T8 | Tour 8 | Sommeil | Éveil | BUG% Nids | Parades Ins. |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `4J sans Insectes` | 15 | 3000 | 76.5 % | 76.6 % | 59.1 % | 5.9 % | 35.0 % | — | — |
| `4J + Insectes sans Humains` | 12 | 2400 | 72.5 % | 72.9 % | 74.5 % | 1.2 % | 24.2 % | 19.5 % | 1.66 |
| `4J + Humains + Insectes` | 18 | 3600 | 68.4 % | 68.7 % | 72.9 % | 1.0 % | 26.2 % | 16.8 % | 1.40 |
| `4J + Insectes (total)` | 30 | 6000 | 70.0 % | 70.4 % | 73.5 % | 1.1 % | 25.4 % | 17.9 % | 1.50 |

## 3. Spectre des bots (`B0` → `B3`) et détection de stratégies dégénérées

| Bot | Parties | Survie | CVaR20 | Tour 8 | Sommeil | Éveil | Effondrement |
|---|---:|---:|---:|---:|---:|---:|---:|
| `B2` | 39400 | 76.4 % | 62.2 % | 62.9 % | 4.1 % | 33.0 % | 0.0 % |

## 4. Équilibrage par nombre de joueurs (3J–6J)

| Table | Parties | Survie | CVaR20 | Tour 8 | Sommeil | Éveil | Effondrement |
|---|---:|---:|---:|---:|---:|---:|---:|
| 3J | 4000 | 80.3 % | 64.3 % | 51.5 % | 2.8 % | 45.7 % | 0.0 % |
| 4J | 9000 | 72.2 % | 55.9 % | 68.7 % | 2.7 % | 28.6 % | 0.0 % |
| 5J | 14400 | 76.0 % | 63.1 % | 64.3 % | 4.7 % | 31.0 % | 0.0 % |
| 6J | 12000 | 78.6 % | 68.1 % | 60.7 % | 4.8 % | 34.5 % | 0.0 % |

### Couverture des assises canoniques (197 assises / 42 compositions)

**Pires assises (survie la plus basse)** :

| Assise | Composition | Parties | Survie | Sommeil | Éveil | Effondrement |
|---|---|---:|---:|---:|---:|---:|
| `N4-HRMI` | `N4-HMRI` | 5 | 55.5 % | 0.0 % | 0.0 % | 0.0 % |
| `N4-HEIM` | `N4-HEMI` | 5 | 59.1 % | 0.0 % | 20.0 % | 0.0 % |
| `N4-HMRI` | `N4-HMRI` | 5 | 62.7 % | 0.0 % | 0.0 % | 0.0 % |
| `N4-HERI` | `N4-HERI` | 5 | 63.6 % | 0.0 % | 20.0 % | 0.0 % |
| `N4-HMIO` | `N4-HMOI` | 5 | 65.5 % | 20.0 % | 0.0 % | 0.0 % |
| `N4-HOMI` | `N4-HMOI` | 5 | 65.9 % | 0.0 % | 0.0 % | 0.0 % |
| `N4-HMOI` | `N4-HMOI` | 5 | 66.8 % | 0.0 % | 20.0 % | 0.0 % |
| `N4-HRIO` | `N4-HROI` | 5 | 67.7 % | 0.0 % | 20.0 % | 0.0 % |

**Meilleures assises (survie la plus haute)** :

| Assise | Composition | Parties | Survie | Sommeil | Éveil | Effondrement |
|---|---|---:|---:|---:|---:|---:|
| `N3-ERO` | `N3-ERO` | 5 | 96.4 % | 0.0 % | 40.0 % | 0.0 % |
| `N3-EMO` | `N3-EMO` | 5 | 90.9 % | 20.0 % | 80.0 % | 0.0 % |
| `N6-HEROMI` | `N6-HEMROI` | 5 | 90.3 % | 0.0 % | 0.0 % | 0.0 % |
| `N3-HRO` | `N3-HRO` | 5 | 89.1 % | 20.0 % | 0.0 % | 0.0 % |
| `N5-HEROM` | `N5-HEMRO` | 5 | 88.7 % | 20.0 % | 20.0 % | 0.0 % |
| `N5-HEMOR` | `N5-HEMRO` | 5 | 88.4 % | 0.0 % | 60.0 % | 0.0 % |
| `N6-HMEROI` | `N6-HEMROI` | 5 | 88.2 % | 0.0 % | 20.0 % | 0.0 % |
| `N4-EMRO` | `N4-EMRO` | 5 | 88.2 % | 0.0 % | 0.0 % | 0.0 % |

## 5. Étude modulaire « Tuiles à blanc » (`MOTORS_BOTH`)

### Moteurs du jeu (testés seuls vs par ablation)

| Moteur | Tuiles | Δ Solo (vs ALL_NEUTRE) | Δ Ablation (ALL_ACTIVE - sans moteur) | Synergie inter-moteurs |
|---|---|---:|---:|---:|
| `ALTERATION_LOIS` | `G10,G12,R7,R8` | +6.02 pts | +2.57 pts | -3.45 pts |
| `DUEL_TERRAIN_THERMIQUE` | `G1,G2,G5,G6,G9` | +3.36 pts | +0.28 pts | -3.09 pts |
| `ESSAIM_NIDS` | `G13,G14,G15,M1,M2,M3,M4,M5` | +3.82 pts | -0.78 pts | -4.60 pts |
| `MOTEUR_ALTERATION` | `G8,G10,G12,R1,R2,R7,R8,R9,R10,M5` | +8.82 pts | +4.32 pts | -4.50 pts |
| `MOTEUR_CHAMANES` | `G9,G11,R1,R2,R3,R4,R5,R6,M4` | +4.28 pts | +0.77 pts | -3.50 pts |
| `MOTEUR_DUEL_TERRAIN` | `G1,G2,G3,G4,G6,G7,G8,G9,G13,R3,R7,M1` | +4.30 pts | -0.19 pts | -4.50 pts |
| `MOTEUR_ESSAIM_NIDS` | `G13,G14,G15,R6,R10,M1,M2,M3,M4,M5` | +4.27 pts | -0.64 pts | -4.91 pts |
| `MOTEUR_SOMMEIL_REGLETTE` | `G8,G12,R1,R2,R3,R4,R5,R8,R9,R10,M4,M5` | +6.69 pts | +3.14 pts | -3.55 pts |
| `MOTEUR_THERMIQUE_PIEGE_CROC` | `G1,G2,G3,G5,G6,G9,G10,G11,G13,G14,R2,R4,R5,R6,R8,M2` | +7.67 pts | +2.91 pts | -4.76 pts |
| `MOTEUR_VIGIE_POSTURE` | `G1,G3,G4,G5,G6,G7,G10,G11,G15,R3,R5,R9,M3,M4` | +5.46 pts | +1.34 pts | -4.12 pts |
| `POSTURE_VIGIE_REDEPLOIEMENT` | `G3,G4,G7,G11` | +0.92 pts | -0.55 pts | -1.47 pts |
| `ROLE_ALLIANCES_3K2` | `G5,G6,G8,R6,R7,M4` | +5.15 pts | +1.48 pts | -3.66 pts |
| `ROLE_AUTONOMIE_A0` | `R1,R2,R6,R10,M4,M5` | +3.75 pts | +0.77 pts | -2.98 pts |
| `ROLE_LEVIERS_REVE` | `G8,R1,R2,R3,R4,R5,R8,R9,R10` | +5.63 pts | +3.14 pts | -2.49 pts |
| `ROLE_LOIS_PASSIVES` | `R7,R8` | +2.68 pts | +0.98 pts | -1.70 pts |
| `ROLE_PASSERELLES_HORLOGE` | `G9,G10,G13,G15` | +4.31 pts | +1.24 pts | -3.08 pts |
| `ROLE_TWISTS_FORTS_2K3` | `G2,G7,G12,R4,R10,M3` | +3.18 pts | -0.15 pts | -3.33 pts |
| `ROLE_TWISTS_LEGERS_C6` | `G4,G10,G13,R2,R5,M2` | +4.89 pts | +0.91 pts | -3.98 pts |
| `SOMMEIL_REVES` | `G8,R1,R2,R3,R4,R5,R6,R9,R10` | +5.13 pts | +2.50 pts | -2.64 pts |

- **Synergie holistique (5 moteurs disjoints)** : gain total `ALL_ACTIVE - ALL_NEUTRE` = +9.42 pts | somme des 5 solos = +19.26 pts | interaction holistique = **-9.84 pts**

## 11. Comparatif CRN v7.0 des profils de Réglette (bot référence `B2`)

### Seuils officiels du Cœur v7.0

| Seuil officiel v7.0 | `PROFIL_A_V7` |
|---|---:|
| Survie moyenne finale | 76.36 % |
| Pires 20 % / CVaR_20% (`>= 48 %`) | 62.19 % (PASS · VALIDATED) |
| Dispersion inter-assises brute (`<= 28 pts`) | 32.14 pts (FAIL · REJECTED) |
| Écart survie 3J ↔ 6J (`<= 8,7 pts`) | 1.71 pts (PASS · VALIDATED) |
| Avantage planificateur `B3 - B2` (`<= 2,5 pts`) | — (NA) |
| Dette mémoire (`== 0`) | 0 (PASS · VALIDATED) |

### Indicateurs diagnostiques, calibration & ergonomie v7.0

| Indicateur diagnostique | `PROFIL_A_V7` |
|---|---:|
| Survie moyenne fin Acte 1 (Tour 4) | 72.78 % |
| Quantile `P20` (20e centile) | 69.09 % |
| Dispersion corrigée Empirical-Bayes (IC95 brute) | 31.66 pts [29.99; 34.27] |
| Gain `B2 - B1` / `B2_OPEN - B2` | — / — |
| 30 assises Humains sans Entités (survie / Sommeil) | 73.27 % / 2.48 % |
| Focus `M—H—I` (survie / Sommeil) | 72.52 % / 0.00 % |
| Taux d'Éveil global / Fins Tour 5 | 32.99 % / 2.61 % |
| Focus `{M, R, O}` (Éveil / Fins T5 / survie) | 50.00 % / 16.50 % / 84.58 % |
| Frappes à blanc total (vide + Abatteuse 0 Arbre) | 19.04 % (10.09% + 8.96%) |
| Taux de Ratissage (parties / tour moyen) | 28.52 % (T3.84) |
| Manipulations physiques (repère `< 537`) | 627.00 (FAIL) |
| Ratio gestes / décision (repère `< 2,56`) | 2.85 (FAIL) |
| Faux dilemmes Ockham > 90 % (repère `< 19`) | — (NA) |

### Ventilation Éveil & Fins au Tour 5 par `N` et par `A`

| Strate | `PROFIL_A_V7` (Éveil / T5 / Survie) |
|---|---:|
| `3J` | 45.67% / 9.22% / 80.28% |
| `4J` | 28.58% / 1.60% / 72.19% |
| `5J` | 30.97% / 1.81% / 76.03% |
| `6J` | 34.52% / 2.13% / 78.57% |
| `A=0` | 0.00% / 0.00% / 71.56% |
| `A=1` | 41.53% / 6.86% / 73.52% |
| `A=2` | 32.63% / 2.53% / 75.52% |
| `A=3` | 32.10% / 1.98% / 77.45% |
