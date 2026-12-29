# Rapport Marche 1 — Étalonnage des 9 Présages (`v1_0_candidat`)

> **Statut : livrable d'étalonnage soumis à validation auteur avant la Marche 2.**
> Aucun seuil de [`contracts/fin_alternative_v1.json`](../contracts/fin_alternative_v1.json) n'a été modifié d'office.

## 1. En-tête & Traçabilité

| Champ | Valeur |
| :--- | :--- |
| Branche | `feat/4quater-v1-candidat` |
| Commit 1 (moteur, contrats, `FactJournal`, instrument Marche 1) | `a41eeb4` |
| Commit 2 (loyauté des 3 familles de bots : `C.1B`, `3B`, `4c`, neutralité) | `b54c88f` |
| Empreinte `engine_bots_sha256` | `fea1d7dfb34f9e01` (identique sur les 2 tirs) |
| Graine maîtresse | `20261229` |
| Environnement de calcul | GitHub Actions — **PyPy 3.11.17**, 4 vCPUs (zéro VM externe) |
| **Tir #1** (`origin/tir/marche1-presages-2a`, run `52552593363`) | `commit: 1542474` · **5 808 parties** (Volet A : `1 152` + Volet C v1 : `4 656`) · `2 116,62 s` · `decisions_non_retrouvees_total = 0` |
| **Tir #2** (`origin/tir/marche1-presages-2a-v2`, run `52559649090`) | `commit: cd2245a` · **4 656 parties** (`--skip-debit`, Volet C grille v2) · `2 115,96 s` · `decisions_non_retrouvees_total = 0` |
| Volume total simulé | **10 464 parties** sous PyPy 3.11 |
| Profils évalués | `B6_ROLLOUT` (juge principal), `B4_EXPERT`, `B3_ATTENTIF` |
| Plans de test | `naturel_394` (`197` cercles × `2` difficultés) et `force_1158` (pondéré à `394,0`) |

> **Définition des indicateurs (`campaigns/etalonnage_presages.py`) :**
> - `T1–T4`, `T5–T6` : part des parties **arrêtées par Présage accompli** sur la fenêtre indiquée.
> - `T7` : part des parties allant jusqu'au terme du Tour 7 (décompte final).
> - `Présage %` : part des parties dont `outcome != "DECOMPTE_FINAL"` (inclut donc les arrêts anticipés `T1–T6` **et** les accomplissements au Tour 7).
> - `Score %` : moyenne de `ratio_score × 100` (pondérée par `weight` sur `force_1158`).

---

## 2. Volet A — Débits naturels d'exploits sur 7 tours

Mesure sur **`marche1-presages-2a`**, profil **`B6_ROLLOUT`**, seuil neutralisé à **`99`** (aucun arrêt anticipé par Présage), **`1 152` parties** (`9` Présages × `128` parties, réparties en `n = 8 / 24 / 48 / 48` pour `3J / 4J / 5J / 6J`).

Les colonnes `T1..T7` sont déjà **cumulées** ; `p1_T7` et `p2_T7` sont les moyennes cumulées d'exploits `+1` et `+2` à la fin du Tour 7 (vérification : `p1_T7 + 2 × p2_T7 ≈ T7`). `N(T4/T6)` et `D(T4/T6)` donnent la moyenne cumulée en mode `NORMAL` et `DIFFICILE`.

| Présage | Taille | `n` | Moyenne cumulée `T1 → T7` | `p1_T7` | `p2_T7` | `p90(T4)` | `p50(T6)` | `NORMAL (T4/T6)` | `DIFFICILE (T4/T6)` | Jumelle `T1..T7` (non) |
| :--- | :---: | :---: | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| `#01` | 3J | 8 | `[1.50, 2.50, 3.12, 3.75, 4.62, 5.38, 6.75]` | 3.50 | 1.62 | 5.30 | 6.00 | 3.75 / 6.50 | 3.75 / 4.25 | `0/0/0/0/0/3/2` (`3`) |
| `#01` | 4J | 24 | `[1.71, 2.88, 3.42, 4.12, 4.88, 5.50, 7.21]` | 4.04 | 1.58 | 6.70 | 6.00 | 5.17 / 6.92 | 3.08 / 4.08 | `0/0/0/1/2/0/7` (`14`) |
| `#01` | 5J | 48 | `[1.98, 3.17, 4.06, 4.88, 6.15, 6.98, 8.48]` | 4.56 | 1.96 | 7.00 | 7.00 | 6.08 / 8.21 | 3.67 / 5.75 | `0/0/0/0/1/0/15` (`32`) |
| `#01` | 6J | 48 | `[2.02, 3.35, 4.06, 4.85, 6.12, 7.44, 8.98]` | 4.44 | 2.27 | 7.30 | 7.00 | 6.12 / 9.08 | 3.58 / 5.79 | `0/0/0/1/1/1/10` (`35`) |
| `#03` | 3J | 8 | `[1.75, 2.88, 4.12, 4.88, 5.62, 6.25, 7.00]` | 2.50 | 2.25 | 8.10 | 5.00 | 6.25 / 8.50 | 3.50 / 4.00 | `0/0/0/1/0/0/0` (`7`) |
| `#03` | 4J | 24 | `[1.75, 3.04, 3.58, 4.08, 4.88, 5.62, 6.67]` | 3.67 | 1.50 | 7.70 | 4.50 | 5.42 / 7.08 | 2.75 / 4.17 | `0/1/2/1/1/1/5` (`13`) |
| `#03` | 5J | 48 | `[1.90, 3.12, 4.10, 5.21, 6.17, 7.04, 8.33]` | 4.21 | 2.06 | 8.00 | 7.00 | 5.79 / 7.67 | 4.62 / 6.42 | `0/0/2/2/1/3/0` (`40`) |
| `#03` | 6J | 48 | `[2.23, 3.60, 4.90, 5.98, 6.98, 8.12, 9.15]` | 4.94 | 2.10 | 9.30 | 8.00 | 6.92 / 8.92 | 5.04 / 7.33 | `0/4/2/3/4/1/7` (`27`) |
| `#05` | 3J | 8 | `[1.00, 2.25, 3.00, 4.12, 5.62, 6.00, 6.50]` | 3.50 | 1.50 | 6.30 | 6.50 | 5.75 / 7.00 | 2.50 / 5.00 | `0/0/0/0/0/0/0` (`8`) |
| `#05` | 4J | 24 | `[1.21, 2.12, 2.88, 3.54, 4.54, 5.29, 5.88]` | 3.96 | 0.96 | 6.00 | 6.00 | 4.50 / 6.17 | 2.58 / 4.42 | `0/0/1/2/3/1/3` (`14`) |
| `#05` | 5J | 48 | `[1.65, 2.54, 3.54, 4.71, 5.98, 7.17, 8.12]` | 4.92 | 1.60 | 9.00 | 7.00 | 5.96 / 8.50 | 3.46 / 5.83 | `0/1/0/0/3/3/6` (`35`) |
| `#05` | 6J | 48 | `[2.10, 3.23, 4.17, 5.50, 6.88, 8.10, 9.17]` | 5.54 | 1.81 | 9.00 | 8.00 | 6.38 / 8.96 | 4.62 / 7.25 | `0/1/0/2/4/3/5` (`33`) |
| `#13` | 3J | 8 | `[1.75, 1.88, 3.38, 4.12, 5.12, 6.00, 6.38]` | 3.38 | 1.50 | 6.20 | 6.00 | 4.75 / 6.50 | 3.50 / 5.50 | `0/2/0/1/0/1/1` (`3`) |
| `#13` | 4J | 24 | `[2.21, 3.00, 4.00, 4.88, 5.79, 7.21, 8.50]` | 3.17 | 2.67 | 8.70 | 7.00 | 5.92 / 8.17 | 3.83 / 6.25 | `0/0/0/1/4/1/2` (`16`) |
| `#13` | 5J | 48 | `[2.17, 3.67, 4.83, 6.06, 7.15, 8.75, 10.35]` | 4.15 | 3.10 | 10.00 | 8.50 | 7.75 / 10.29 | 4.38 / 7.21 | `0/0/2/3/6/2/5` (`30`) |
| `#13` | 6J | 48 | `[2.42, 3.85, 5.04, 6.54, 7.83, 9.15, 10.46]` | 4.67 | 2.90 | 10.30 | 10.00 | 8.12 / 11.21 | 4.96 / 7.08 | `0/1/1/2/3/5/5` (`31`) |
| `#14` | 3J | 8 | `[1.50, 2.25, 2.88, 3.75, 4.88, 5.75, 6.25]` | 1.75 | 2.25 | 6.00 | 6.00 | 5.00 / 7.50 | 2.50 / 4.00 | `0/0/0/0/0/0/1` (`7`) |
| `#14` | 4J | 24 | `[2.17, 3.38, 4.12, 4.79, 5.83, 6.54, 8.00]` | 2.08 | 2.96 | 7.70 | 7.00 | 5.92 / 7.50 | 3.67 / 5.58 | `0/0/0/0/0/0/3` (`21`) |
| `#14` | 5J | 48 | `[2.67, 3.88, 5.23, 6.10, 7.44, 8.67, 10.23]` | 2.31 | 3.96 | 10.00 | 8.00 | 7.83 / 10.83 | 4.38 / 6.50 | `0/0/0/0/0/1/8` (`39`) |
| `#14` | 6J | 48 | `[2.69, 4.44, 5.60, 6.88, 8.31, 9.69, 10.98]` | 2.35 | 4.31 | 11.00 | 9.50 | 8.50 / 11.54 | 5.25 / 7.83 | `0/0/0/2/0/0/9` (`37`) |
| `#15` | 3J | 8 | `[1.75, 2.12, 2.62, 3.62, 5.25, 5.75, 6.62]` | 2.12 | 2.25 | 6.00 | 5.50 | 3.00 / 5.00 | 4.25 / 6.50 | `0/0/0/0/0/0/1` (`7`) |
| `#15` | 4J | 24 | `[1.58, 2.96, 4.04, 4.88, 5.96, 7.04, 8.46]` | 3.29 | 2.58 | 9.00 | 6.00 | 7.00 / 9.08 | 2.75 / 5.00 | `0/0/0/3/0/1/3` (`17`) |
| `#15` | 5J | 48 | `[2.00, 3.73, 5.02, 6.10, 7.21, 8.02, 9.52]` | 3.60 | 2.96 | 10.00 | 8.00 | 7.42 / 9.08 | 4.79 / 6.96 | `0/0/0/2/2/3/5` (`36`) |
| `#15` | 6J | 48 | `[2.17, 3.48, 5.04, 6.29, 7.42, 8.77, 10.00]` | 3.71 | 3.15 | 11.60 | 8.00 | 8.92 / 11.00 | 3.67 / 6.54 | `0/0/0/1/2/2/7` (`36`) |
| `#19` | 3J | 8 | `[0.00, 0.00, 1.25, 3.00, 3.75, 5.00, 6.25]` | 0.25 | 3.00 | 4.00 | 5.00 | 3.00 / 3.50 | 3.00 / 6.50 | `0/0/0/0/0/1/1` (`6`) |
| `#19` | 4J | 24 | `[0.00, 0.50, 1.96, 4.21, 5.71, 7.46, 9.25]` | 2.17 | 3.54 | 8.00 | 7.00 | 3.25 / 6.42 | 5.17 / 8.50 | `0/0/0/1/0/1/4` (`18`) |
| `#19` | 5J | 48 | `[0.00, 0.31, 1.96, 4.31, 6.58, 9.00, 11.19]` | 2.77 | 4.21 | 8.00 | 8.00 | 3.88 / 8.12 | 4.75 / 9.88 | `0/1/1/2/1/3/13` (`27`) |
| `#19` | 6J | 48 | `[0.00, 0.50, 2.62, 4.71, 6.96, 9.52, 12.46]` | 4.08 | 4.19 | 8.00 | 10.00 | 4.58 / 9.33 | 4.83 / 9.71 | `0/0/1/3/1/1/13` (`29`) |
| `#20` | 3J | 8 | `[0.00, 0.25, 0.38, 1.75, 2.38, 2.50, 3.25]` | 1.00 | 1.12 | 5.00 | 2.00 | 1.25 / 1.75 | 2.25 / 3.25 | `0/0/0/0/0/1/2` (`5`) |
| `#20` | 4J | 24 | `[0.00, 0.00, 0.54, 1.38, 2.83, 4.00, 5.58]` | 1.83 | 1.88 | 3.70 | 3.50 | 1.67 / 4.50 | 1.08 / 3.50 | `0/0/1/0/1/2/5` (`15`) |
| `#20` | 5J | 48 | `[0.00, 0.44, 1.31, 2.88, 4.25, 6.15, 7.73]` | 2.65 | 2.54 | 6.00 | 6.50 | 3.00 / 6.83 | 2.75 / 5.46 | `0/0/3/0/2/3/9` (`31`) |
| `#20` | 6J | 48 | `[0.00, 0.48, 2.00, 4.60, 6.90, 9.42, 11.31]` | 4.02 | 3.65 | 10.30 | 9.50 | 4.33 / 8.88 | 4.88 / 9.96 | `0/0/1/1/2/3/11` (`30`) |
| `#29` | 3J | 8 | `[0.00, 0.00, 1.38, 2.38, 3.50, 4.50, 5.38]` | 1.12 | 2.12 | 5.30 | 4.00 | 2.00 / 3.25 | 2.75 / 5.75 | `0/0/0/0/0/0/1` (`7`) |
| `#29` | 4J | 24 | `[0.00, 0.21, 2.04, 3.62, 5.42, 7.04, 8.92]` | 3.42 | 2.75 | 7.70 | 7.00 | 3.58 / 7.08 | 3.67 / 7.00 | `0/0/0/0/0/0/1` (`23`) |
| `#29` | 5J | 48 | `[0.00, 0.38, 1.60, 3.98, 5.67, 8.10, 10.33]` | 3.21 | 3.56 | 8.30 | 7.50 | 4.67 / 8.71 | 3.29 / 7.50 | `0/0/0/0/0/1/2` (`45`) |
| `#29` | 6J | 48 | `[0.00, 0.38, 2.42, 5.25, 7.94, 10.98, 13.85]` | 4.85 | 4.50 | 10.00 | 10.50 | 5.00 / 10.08 | 5.50 / 11.88 | `0/0/0/0/0/2/2` (`44`) |

### Taux de non-enracinement de la Tuile jumelle au Tour 7 (Volet A, seuil `99`)

| `#01` | `#03` | `#05` | `#13` | `#14` | `#15` | `#19` | `#20` | `#29` | **Global** |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| 65,6 % (`84/128`) | 68,0 % (`87/128`) | 70,3 % (`90/128`) | 62,5 % (`80/128`) | 81,2 % (`104/128`) | 75,0 % (`96/128`) | 62,5 % (`80/128`) | 63,3 % (`81/128`) | 93,0 % (`119/128`) | **71,3 % (`821/1 152`)** |

---

## 3. Diagnostic du calibrateur automatique (Tir #1) & Comparaison des grilles

En Volet A (seuil `99`, victoire par Présage impossible), `B6_ROLLOUT` n'enracine pas la Tuile jumelle dans **71,3 %** des parties (jusqu'à **93,0 %** sur `#29`). Le calibrateur automatique `calibrer_grille_depuis_debit` a donc interprété ces parties sans jumelle comme des Présages quasi inatteignables et a produit des seuils planchers (`1` à `6` sur plusieurs cellules).

Dès que ces seuils redeviennent atteignables en Volet C (`marche1-presages-2a`), les joueurs actifs se concentrent sur l'enracinement de la jumelle et l'enchaînement des exploits `+2`, ce qui a provoqué **45,94 %** d'arrêts prématurés `T1–T4` sur `B6_ROLLOUT` :

| Profil (`marche1-presages-2a`, grille auto v1) | Plan | `T1` | `T2` | `T3` | `T4` | `T5` | `T6` | **`T1–T4`** | **`T5–T6`** | **`T7`** | Présage % | Score % |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `B6_ROLLOUT` | `naturel_394` | 14,47 % | 3,55 % | 14,21 % | 13,71 % | 9,90 % | 11,17 % | **45,94 %** | 21,07 % | 32,99 % | 74,87 % | 76,68 % |
| `B6_ROLLOUT` | `force_1158` | 12,90 % | 7,20 % | 14,17 % | 13,93 % | 12,02 % | 6,80 % | **48,20 %** | 18,82 % | 32,98 % | 73,94 % | 77,08 % |
| `B4_EXPERT` | `naturel_394` | 12,69 % | 5,33 % | 13,71 % | 14,21 % | 8,63 % | 8,12 % | **45,94 %** | 16,75 % | 37,31 % | 67,51 % | 71,84 % |
| `B4_EXPERT` | `force_1158` | 11,19 % | 6,37 % | 12,76 % | 13,00 % | 10,31 % | 7,44 % | **43,32 %** | 17,75 % | 38,93 % | 67,12 % | 71,42 % |
| `B3_ATTENTIF` | `naturel_394` | 12,44 % | 3,81 % | 15,48 % | 15,48 % | 10,15 % | 5,58 % | **47,21 %** | 15,74 % | 37,06 % | 67,51 % | 72,11 % |
| `B3_ATTENTIF` | `force_1158` | 11,44 % | 6,93 % | 15,08 % | 13,90 % | 10,36 % | 8,19 % | **47,35 %** | 18,55 % | 34,10 % | 70,41 % | 72,52 % |

> Sur `B6_ROLLOUT` `force_1158` (auto v1), l'écart de difficulté est déjà massif : `NORMAL` = `56,73 / 19,98 / 23,29 %` (`P = 82,81 %`) contre `DIFFICILE` = `39,68 / 17,66 / 42,66 %` (`P = 65,08 %`).

### Comparaison des grilles `3J / 4J / 5J / 6J`

| Présage | Famille | Actuelle provisoire (`fin_alternative_v1.json`) | Auto v1 (Tir #1, biaisée) | **Monotone v2 vérifiée (Tir #2)** | **Recommandée `v2+` (Option A, à valider)** |
| :--- | :---: | :---: | :---: | :---: | :---: |
| `#01` Sur place | `EVEIL` | `[7, 7, 7, 8]` | `[3, 3, 3, 8]` | **`[7, 8, 9, 10]`** | `[9, 9, 10, 11]` |
| `#03` Profondeur | `EVEIL` | `[8, 8, 8, 9]` | `[6, 8, 9, 14]` | **`[9, 9, 10, 11]`** | `[10, 10, 11, 12]` |
| `#05` Au loin | `EVEIL` | `[6, 7, 9, 9]` | `[1, 5, 9, 9]` | **`[8, 9, 11, 11]`** | `[9, 10, 12, 13]` |
| `#13` Abatteuse | `EVEIL` | `[8, 8, 9, 10]` | `[10, 10, 12, 12]` | **`[11, 12, 13, 14]`** | `[12, 13, 14, 15]` |
| `#14` Bulldozer | `EVEIL` | `[5, 7, 8, 10]` | `[1, 1, 1, 11]` | **`[8, 10, 12, 14]`** | `[10, 12, 14, 16]` |
| `#15` Devant | `EVEIL` | `[6, 7, 8, 10]` | `[1, 15, 15, 15]` | **`[8, 11, 13, 15]`** | `[10, 12, 14, 16]` |
| `#19` Seul sur sa case | `SOMMEIL` | `[9, 10, 11, 13]` | `[1, 3, 5, 9]` | **`[8, 10, 11, 12]`** | `[8, 10, 11, 13]` |
| `#20` Bulldozer (Oubli) | `SOMMEIL` | `[5, 8, 9, 11]` | `[1, 6, 6, 6]` | **`[5, 6, 9, 12]`** | `[6, 7, 10, 12]` |
| `#29` Abatteuse (Oubli) | `SOMMEIL` | `[7, 7, 9, 10]` | `[1, 1, 1, 1]` | **`[7, 9, 11, 13]`** | `[7, 9, 11, 13]` |

---

## 4. Volet C — Vérification active de la grille monotone v2 (`marche1-presages-2a-v2`)

### 4.1. Répartition globale des tours de fin `T1..T7` (`4 656` parties, `dnr = 0`)

| Profil | Plan | `T1` | `T2` | `T3` | `T4` | `T5` | `T6` | **`T1–T4`** | **`T5–T6`** | **`T7`** | Présage % | Score % |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **`B6_ROLLOUT`** | `naturel_394` | 0,00 % | 0,76 % | 3,55 % | 6,60 % | 8,88 % | 14,21 % | **10,91 %** | **23,10 %** | **65,99 %** | 47,72 % | 70,95 % |
| **`B6_ROLLOUT`** | `force_1158` | 0,00 % | 0,38 % | 3,21 % | 8,07 % | 10,99 % | 12,95 % | **11,66 %** | **23,93 %** | **64,41 %** | 48,59 % | 70,44 % |
| `B4_EXPERT` | `naturel_394` | 0,00 % | 0,51 % | 9,14 % | 7,11 % | 10,91 % | 8,12 % | 16,75 % | 19,04 % | 64,21 % | 41,88 % | 64,92 % |
| `B4_EXPERT` | `force_1158` | 0,00 % | 0,55 % | 5,20 % | 8,35 % | 12,09 % | 8,05 % | 14,09 % | 20,14 % | 65,77 % | 42,88 % | 65,37 % |
| `B3_ATTENTIF` | `naturel_394` | 0,00 % | 0,51 % | 6,60 % | 8,38 % | 11,93 % | 10,41 % | 15,48 % | 22,34 % | 62,18 % | 43,15 % | 64,75 % |
| `B3_ATTENTIF` | `force_1158` | 0,00 % | 0,05 % | 7,02 % | 10,23 % | 11,37 % | 8,54 % | 17,30 % | 19,91 % | 62,79 % | 43,02 % | 64,97 % |

### 4.2. Ventilation par taille de table (`3J / 4J / 5J / 6J`)

| Profil | Taille | `naturel_394` (`T1–T4 / T5–T6 / T7`, `n`) | `force_1158` (`T1–T4 / T5–T6 / T7`, `n`) | Présage % (`force_1158`) | Score % (`force_1158`) |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **`B6_ROLLOUT`** | 3J | `12,50 / 7,50 / 80,00 %` (`40`) | **`11,25 / 25,83 / 62,92 %`** (`72`) | 47,92 % | 71,41 % |
| **`B6_ROLLOUT`** | 4J | `14,44 / 22,22 / 63,33 %` (`90`) | **`8,98 / 27,41 / 63,61 %`** (`222`) | 48,70 % | 69,48 % |
| **`B6_ROLLOUT`** | 5J | `11,11 / 25,69 / 63,19 %` (`144`) | **`10,88 / 21,47 / 67,65 %`** (`432`) | 46,64 % | 70,32 % |
| **`B6_ROLLOUT`** | 6J | `7,50 / 25,83 / 66,67 %` (`120`) | **`14,74 / 23,65 / 61,61 %`** (`432`) | 51,06 % | 70,97 % |
| `B4_EXPERT` | 3J | `2,50 / 32,50 / 65,00 %` (`40`) | `7,92 / 21,25 / 70,83 %` (`72`) | 42,92 % | 65,47 % |
| `B4_EXPERT` | 4J | `13,33 / 17,78 / 68,89 %` (`90`) | `13,89 / 19,35 / 66,76 %` (`222`) | 40,09 % | 65,45 % |
| `B4_EXPERT` | 5J | `17,36 / 19,44 / 63,19 %` (`144`) | `13,43 / 21,06 / 65,51 %` (`432`) | 41,55 % | 65,56 % |
| `B4_EXPERT` | 6J | `23,33 / 15,00 / 61,67 %` (`120`) | `17,11 / 19,24 / 63,65 %` (`432`) | 46,54 % | 65,04 % |
| `B3_ATTENTIF` | 3J | `0,00 / 32,50 / 67,50 %` (`40`) | `8,75 / 22,92 / 68,33 %` (`72`) | 41,67 % | 66,98 % |
| `B3_ATTENTIF` | 4J | `14,44 / 22,22 / 63,33 %` (`90`) | `14,35 / 19,35 / 66,30 %` (`222`) | 38,61 % | 63,90 % |
| `B3_ATTENTIF` | 5J | `16,67 / 23,61 / 59,72 %` (`144`) | `17,25 / 24,42 / 58,33 %` (`432`) | 46,18 % | 65,75 % |
| `B3_ATTENTIF` | 6J | `20,00 / 17,50 / 62,50 %` (`120`) | `22,43 / 13,90 / 63,67 %` (`432`) | 42,99 % | 64,18 % |

L'équilibre inter-tailles sur **`B6_ROLLOUT` `force_1158`** est remarquable : `T7` reste contenu entre **`61,6 %` et `67,7 %`**, et `T5–T6` entre **`21,5 %` et `27,4 %`** de 3J à 6J.

### 4.3. Ventilation par difficulté (`NORMAL` vs `DIFFICILE`)

| Profil | Difficulté | Plan | `T1` | `T2` | `T3` | `T4` | `T5` | `T6` | **`T1–T4`** | **`T5–T6`** | **`T7`** | Présage % | Score % |
| :--- | :---: | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **`B6_ROLLOUT`** | `NORMAL` | `naturel_394` | 0,00 % | 1,52 % | 5,08 % | 9,14 % | 12,18 % | 16,24 % | **15,74 %** | 28,43 % | 55,84 % | 59,90 % | 76,97 % |
| **`B6_ROLLOUT`** | `NORMAL` | `force_1158` | 0,00 % | 0,76 % | 5,61 % | 12,77 % | 13,84 % | 14,58 % | **19,14 %** | 28,42 % | 52,45 % | 59,43 % | 76,97 % |
| **`B6_ROLLOUT`** | `DIFFICILE` | `naturel_394` | 0,00 % | 0,00 % | 2,03 % | 4,06 % | 5,58 % | 12,18 % | **6,09 %** | 17,77 % | 76,14 % | 35,53 % | 64,93 % |
| **`B6_ROLLOUT`** | `DIFFICILE` | `force_1158` | 0,00 % | 0,00 % | 0,80 % | 3,38 % | 8,13 % | 11,32 % | **4,18 %** | 19,45 % | 76,37 % | 37,74 % | 63,90 % |
| `B4_EXPERT` | `NORMAL` | `force_1158` | 0,00 % | 0,86 % | 7,88 % | 13,98 % | 15,17 % | 7,66 % | 22,72 % | 22,83 % | 54,45 % | 55,29 % | 71,84 % |
| `B4_EXPERT` | `DIFFICILE` | `force_1158` | 0,00 % | 0,23 % | 2,53 % | 2,72 % | 9,01 % | 8,43 % | 5,47 % | 17,44 % | 77,09 % | 30,47 % | 58,89 % |
| `B3_ATTENTIF` | `NORMAL` | `force_1158` | 0,00 % | 0,10 % | 10,46 % | 14,68 % | 15,22 % | 8,09 % | 25,24 % | 23,31 % | 51,46 % | 55,08 % | 72,39 % |
| `B3_ATTENTIF` | `DIFFICILE` | `force_1158` | 0,00 % | 0,00 % | 3,59 % | 5,78 % | 7,52 % | 8,98 % | 9,37 % | 16,51 % | 74,13 % | 30,96 % | 57,56 % |

L'asymétrie structurelle **`NORMAL` vs `DIFFICILE`** est le résultat majeur de cette Marche 1 : sur `B6_ROLLOUT` `force_1158`, les arrêts `T1–T4` sont **4,6× plus fréquents** en `NORMAL` (`19,14 %`) qu'en `DIFFICILE` (`4,18 %`), et le mode `NORMAL` concentre **~82 %** des fins précoces `T1–T4`.

### 4.4. Ventilation par Présage (`force_1158`, `n = 128` par carte et par profil)

#### `B6_ROLLOUT` (juge principal)

| Présage | `T1–T4` | `T5–T6` | `T7` | Présage % | Score % | Détail `3J / 4J / 5J / 6J` (`T1–T4 / T5–T6 / T7`) | Diagnostic `LR-O1` |
| :--- | :---: | :---: | :---: | :---: | :---: | :--- | :--- |
| **`#29`** Abatteuse (Oubli) | **3,12 %** | 35,94 % | 60,94 % | 60,94 % | 70,75 % | `12,5/37,5/50,0` · `4,2/29,2/66,7` · `0,0/35,4/64,6` · `4,2/39,6/56,2` | Conforme (`T1–T3 = 0 %`) |
| **`#13`** Abatteuse (Éveil) | **5,47 %** | 21,09 % | 73,44 % | 37,50 % | 70,03 % | `0,0/25,0/75,0` · `12,5/33,3/54,2` · `6,2/10,4/83,3` · `2,1/25,0/72,9` | Quasi conforme |
| **`#20`** Bulldozer (Oubli) | **5,47 %** | 25,78 % | 68,75 % | 41,41 % | 69,49 % | `0,0/12,5/87,5` · `12,5/8,3/79,2` · `8,3/27,1/64,6` · `0,0/35,4/64,6` | Quasi conforme |
| **`#19`** Seul sur sa case | **7,81 %** | 36,72 % | 55,47 % | 61,72 % | 72,74 % | `12,5/37,5/50,0` · `0,0/41,7/58,3` · `4,2/33,3/62,5` · `14,6/37,5/47,9` | Quasi conforme (`T1–T3 = 0 %`) |
| `#15` Devant | 14,06 % | 16,41 % | 69,53 % | 35,94 % | 69,23 % | `25,0/37,5/37,5` · `4,2/29,2/66,7` · `14,6/12,5/72,9` · `16,7/10,4/72,9` | À resserrer |
| `#01` Sur place | 15,62 % | 27,34 % | 57,03 % | 59,38 % | 71,04 % | `37,5/37,5/25,0` · `8,3/41,7/50,0` · `18,8/20,8/60,4` · `12,5/25,0/62,5` | À resserrer |
| `#05` Au loin | 15,62 % | 22,66 % | 61,72 % | 50,78 % | 70,51 % | `0,0/0,0/100,0` · `4,2/25,0/70,8` · `12,5/27,1/60,4` · `27,1/20,8/52,1` | À resserrer |
| `#03` Profondeur | 19,53 % | 21,88 % | 58,59 % | 58,59 % | 72,41 % | `0,0/25,0/75,0` · `29,2/29,2/41,7` · `18,8/22,9/58,3` · `18,8/16,7/64,6` | À resserrer |
| `#14` Bulldozer (Éveil) | 24,22 % | 21,88 % | 53,91 % | 51,56 % | 71,86 % | `12,5/25,0/62,5` · `16,7/33,3/50,0` · `22,9/16,7/60,4` · `31,2/20,8/47,9` | Prioritaire (`+2` / offset) |

#### Rappel `B4_EXPERT` & `B3_ATTENTIF` (`force_1158`, `T1–T4 / T5–T6 / T7`, `Présage %`)

| Présage | `B4_EXPERT` | `B3_ATTENTIF` | Observation |
| :--- | :---: | :---: | :--- |
| `#01` Sur place | `25,78 / 29,69 / 44,53 %` (`P=67,19 %`) | `23,44 / 28,91 / 47,66 %` (`P=63,28 %`) | Plus rapide qu'avec `B6_ROLLOUT` |
| `#03` Profondeur | `29,69 / 35,16 / 35,16 %` (`P=75,78 %`) | `44,53 / 30,47 / 25,00 %` (`P=78,12 %`) | Fortement sensible aux bots heuristiques en `NORMAL` |
| `#05` Au loin | `27,34 / 25,00 / 47,66 %` (`P=60,16 %`) | `26,56 / 32,03 / 41,41 %` (`P=64,06 %`) | Plus rapide qu'avec `B6_ROLLOUT` |
| `#13` Abatteuse (Éveil) | `14,06 / 28,12 / 57,81 %` (`P=51,56 %`) | `19,53 / 25,78 / 54,69 %` (`P=53,12 %`) | — |
| `#14` Bulldozer (Éveil) | `25,00 / 23,44 / 51,56 %` (`P=59,38 %`) | `29,69 / 23,44 / 46,88 %` (`P=61,72 %`) | — |
| `#15` Devant | `16,41 / 18,75 / 64,84 %` (`P=46,88 %`) | `25,78 / 21,88 / 52,34 %` (`P=54,69 %`) | — |
| `#19` Seul sur sa case | `0,00 / 3,91 / 96,09 %` (`P=7,03 %`) | `0,00 / 7,03 / 92,97 %` (`P=10,94 %`) | Contrasté vs `B6_ROLLOUT` (`36,7 %` `T5–T6`) |
| `#20` Bulldozer (Oubli) | `0,00 / 7,03 / 92,97 %` (`P=10,16 %`) | `0,78 / 1,56 / 97,66 %` (`P=3,91 %`) | Contrasté vs `B6_ROLLOUT` (`25,8 %` `T5–T6`) |
| `#29` Abatteuse (Oubli) | `0,00 / 8,59 / 91,41 %` (`P=14,06 %`) | `0,00 / 0,78 / 99,22 %` (`P=3,91 %`) | Contrasté vs `B6_ROLLOUT` (`35,9 %` `T5–T6`) |

> **Enseignement de comportement bot :** sur les 3 Présages `SOMMEIL` (`#19, #20, #29`), `B6_ROLLOUT` atteint `25,8–36,7 %` de fins `T5–T6` alors que `B4_EXPERT` et `B3_ATTENTIF` plafonnent à `0,8–8,6 %` (les bots heuristiques exploitent moins activement les chaînes d'Oubli quand ils n'anticipent pas la victoire par Présage). C'est une confirmation supplémentaire de la pertinence de `B6_ROLLOUT` comme juge principal.

---

## 5. Bilan vis-à-vis des bornes auteur & Décision attendue avant Marche 2

| Critère auteur | Cible | Résultat grille `v2` (`B6_ROLLOUT`) | Verdict |
| :--- | :--- | :--- | :--- |
| **`TOU-3`** (part T7) | `> 50 %` | `65,99 %` (`naturel_394`) / `64,41 %` (`force_1158`) | **ATTEINT** |
| **`TOU-3`** (part T5–T6) | `15 % à 35 %` | `23,10 %` (`naturel_394`) / `23,93 %` (`force_1158`) | **ATTEINT** |
| **`TOU-3`** (équilibre `3J..6J`) | homogène | `T7` : `61,6 %–67,7 %` · `T5–T6` : `21,5 %–27,4 %` (`force_1158`) | **ATTEINT** |
| **`LR-O1`** (aucune fin T1–T4) | `≈ 0 %` | Global : `10,91 %` (nat) / `11,66 %` (forcé) — `T1 = 0 %`, `T2 = 0,38 %` · `DIFFICILE = 4,18 %` · **`NORMAL = 19,14 %`** | **PARTIEL** (queue concentrée en `NORMAL` sur `#14, #03, #01, #05, #15`) |

### Deux options soumises à validation auteur

1. **Option A — Grille unique par carte resserrée (`v2+`, zéro règle supplémentaire)** :
   Relève de `+1` à `+2` cases les 5 Présages `EVEIL` encore trop rapides (`#14, #03, #01, #05, #15`), avec un cran `+1` sur `#13`, `#19` (6J) et `#20` (3J–5J). Réduit la queue `T1–T4` tout en maintenant la mécanique la plus simple sur table.
   *Extrait JSON prêt à appliquer dans `contracts/fin_alternative_v1.json` après validation :*

   ```json
   {
     "#01": [9, 9, 10, 11],
     "#03": [10, 10, 11, 12],
     "#05": [9, 10, 12, 13],
     "#13": [12, 13, 14, 15],
     "#14": [10, 12, 14, 16],
     "#15": [10, 12, 14, 16],
     "#19": [8, 10, 11, 13],
     "#20": [6, 7, 10, 12],
     "#29": [7, 9, 11, 13]
   }
   ```

2. **Option B — Décalage de difficulté (`NORMAL` vs `DIFFICILE`)** :
   Conserver la grille `v2` (ou `v2` légèrement ajustée sur `#14/#03/#01/#05/#15`) en `DIFFICILE` — où `LR-O1` est déjà à **`4,18 %`** et `TOU-3` parfaitement centré (`19,45 %` T5–T6, `76,37 %` T7) — et appliquer un **offset dédié en mode `NORMAL`** (par ex. `+2` cases sur les cartes `EVEIL`, ou une seconde colonne de seuils) pour empêcher les victoires `T3–T4` lorsque les machines sont moins menaçantes.

---

## 6. Non-régression technique

- **`decisions_non_retrouvees_total == 0`** sur l'intégralité des **`10 464` parties** PyPy 3.11 (`5 808` sur `marche1-presages-2a` + `4 656` sur `marche1-presages-2a-v2`).
- **Témoins `v1_0_rc` (`scripts/temoins.py`) :** **`653 / 653` à `0` écart** en local et sur le job GitHub Actions **`Parties témoins sous PyPy 3.11`** (`Portique 7 portes`, run `52552578083`, vert en `2m24s` — parité bit-à-bit CPython/PyPy confirmée).
- **Témoins `v1_0_candidat` (`tests/temoins_v1_candidat.json`) :** `21 / 21` parties régénérées et vertes au Commit 2 (`b54c88f`).
- **Invariants documentaires et contractuels :** `docs/sources_v9/` et `contracts/fin_alternative_v1.json` strictement inchangés ; zéro identifiant `#\d\d` dans `bots/*.py`.
- **Note factuelle CI CPython 3.12 (`Portique 7 portes`, run `52552578083`) :** le job CPython 3.12 a atteint le plafond workflow de `25m15s` à `76 %` de `pytest` (test `#432/563`), avec un seul échec au test `#429` (`tests/test_phase1_charge_table.py::test_socle_gele_et_etancheite_ast`), qui exécute `git diff 6faf3d1` alors que `actions/checkout@v4` utilise `fetch-depth: 1` (ce test passe **`3 / 3`** en clone complet local).
