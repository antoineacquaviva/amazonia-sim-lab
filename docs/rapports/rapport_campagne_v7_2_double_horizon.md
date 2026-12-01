# Rapport Chiffré Maître — `campagne_v7_2_double_horizon`

- **Campagne** : `campagne_v7_2_double_horizon` (Sandbox `v7.2` sur socle canonique `v7.0.0` et catalogue des `30` tuiles `v7.0` strictement intacts)
- **Volume exécuté** : **`49 644` parties complètes à double horizon** (`5 910` cellules = **`99 288` lectures d'horizon** : *Volet 1 Jeu Édité* + *Volet 2 Poursuite jusqu'au Tour 8* — **2,0× le volume de la `v7.1`**)
- **Socle commun `v7.2`** : Réglette nominale `PROFIL_A_V7` (`1/4 Sur place · 2/5 Derrière · 3/6 Devant+`), attaque supplémentaire à l'ouverture `MAX_2D6` (avec dé faible écarté visible pour `G12`) + **rappel payant d'une tuile construite en Repousse par pose de `2` Défenseurs en frontière (`PAID_2DEF`, `0` Repousse gratuite au ménage `6.1`)**
- **Plan factoriel `2 × 3` apparié `CRN` (`seed = 20261202`)** : `P5_12233` (`1-2-2-3-3`, `11` arbres/J) vs `P5_12223` (`1-2-2-2-3`, `10` arbres/J) × `CHARGE_V7_0` (témoin) vs `CHARGE_SYSTEMATIC` (`+1` Rouge sur toute frappe réelle en *Charge*, Bleus actifs partout) vs `CHARGE_SYSTEMATIC_PURE_ENGRAVED` (`+1` Rouge systématique, chiffre gravé pur en *Charge*)
- **Échelle complète des bots** : `B0, B1, B2, B2_OPEN` (`10` graines/assise = **`1 970` parties/variante/bot**) et `B3` MCTS (`2` graines/assise = **`394` paires `CRN`/variante**, mêmes hyperparamètres qu'en `v7.0`/`v7.1` : `n_determinizations=2, max_determinizations=4, max_candidates=4, horizon_turns=1`)
- **Livrables liés** : Digest intégral `data/digests/digest_campagne_v7_2_double_horizon.json` · Résumé exécutif `< 35 Ko` `docs/digests/digest_campagne_v7_2_double_horizon.json` (`33,4 Ko`) · Traces validées `docs/traces/traces_campagne_v7_2_double_horizon.jsonl` (`15` parties, `1 086` décisions) · Synthèse auteur `docs/rapports/synthese_auteur_v7_2_double_horizon.md` · Pack IA `PACK_ANALYSE_IA_V7_2_DOUBLE_HORIZON.md`

---

## 0. Protocole d'exécution Graviton3, calibrage statistique & Contrôles d'intégrité

### 0.1 Étalonnage matériel AWS Graviton3 & puissance statistique doublée
- **Infrastructure locale dédiée** : VM AWS EC2 Ubuntu 24.04 ARM64 (`Neoverse-V1` Graviton3, **`8` cœurs physiques dédiés sans Hyper-Threading**, `15 Gio` RAM) sous **PyPy 3.11.17 (`JIT 8.0.1` natif `aarch64`)** — **`0,00 €` Cloud externe, `0,00 €` API LLM**.
- **Étalonnage empirique par bot (JIT chaud, double horizon 8 tours + audit Ockham)** : `B0` `17,16 p/s/cœur` (`0,058 s/p`), `B1` `3,50 p/s/cœur` (`0,286 s/p`), `B2_OPEN` `1,57 p/s/cœur` (`0,637 s/p`), `B2` `0,77 p/s/cœur` (`1,296 s/p`), `B3` `0,29 p/s/cœur` (`3,476 s/p`).
- **Exploitation à 100 % d'un pool unique chaud (`--tasks 1 --workers 8 --checkpoint-every 100`)** : ordonnancement LPT plaçant les `1 182` cellules `B3` en tête ; les **`49 644` trajectoires complètes (`99 288` lectures d'horizon)** se sont achevées d'une seule traite en **`3 875,02 s` (`64 min 35 s`, débit effectif `12,8 parties/s` = `25,6 lectures d'horizon/s`, `4,1×` plus rapide que la `v7.1`)**.
- **Précision statistique obtenue** : en doublant les réplications par rapport à la `v7.1` (`10` graines/assise sur `B0..B2_OPEN` et `2` graines/assise sur `B3`), la demi-largeur des IC95 appariés `CRN` tombe à **`±0,15`–`±0,28 pt`** sur les contrastes globaux `B2` (`1 970` paires), **`±0,58`–`±0,75 pt`** sur `B3 - B2` (`394` paires couvrant 100 % des `197` assises), et `300` paires par variante sur le zoom critique `4J + I` (`30` assises).

### 0.2 Contrôles d'intégrité et effet pur de la Repousse payante (`v7.2` témoin vs `v7.1` `5P + max(2d6)`)
- **Intégrité d'exécution** : `5 910 / 5 910` cellules complétées (**`0` crash**), `5 910 / 5 910` cellules à double horizon actif, reconstruction entière des arbres `100 %` exacte (`0` écart sur `99 288` lectures), et **`mem_debt == 0`** (`0` dette mémoire sur les deux horizons).
- **Comparaison directe du témoin `P5_12233__CHARGE_V7_0` (`v7.2`, Repousse payante `PAID_2DEF`) face à `P5_12233__BONUS_MAX_2D6` (`v7.1`, Repousse gratuite `6.1`)** — *même piste `1-2-2-3-3`, même Réglette `PROFIL_A_V7`, même pioche bonus `MAX_2D6` et même `CHARGE_V7_0` (seul change le mode de Repousse)* :

| Bot | `v7.2` Témoin *(Édité)* | `v7.1` `5P+max(2d6)` *(Édité)* | Écart `Édité` (`PAID - FREE`) | `v7.2` Témoin *(Tour 8)* | `v7.1` `5P+max(2d6)` *(Tour 8)* | Écart `Tour 8` (`PAID - FREE`) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| `B0` | **56,62 %** | 62,14 % | **-5,52 pts** | **56,95 %** | 64,15 % | **-7,20 pts** |
| `B1` | **65,42 %** | 70,91 % | **-5,49 pts** | **64,59 %** | 76,24 % | **-11,65 pts** |
| `B2` | **75,85 %** | 74,91 % | **+0,94 pts** | **82,28 %** | 85,28 % | **-3,00 pts** |
| `B2_OPEN` | **78,44 %** | 77,80 % | **+0,64 pts** | **83,14 %** | 85,71 % | **-2,57 pts** |
| `B3` | **80,71 %** | 83,47 % | **-2,76 pts** | **85,76 %** | 85,49 % | **+0,27 pts** |

> **Lecture immédiate de l'effet pur de la Repousse payante (`PAID_2DEF`)** :
> 1. **Les bots non coordonnés (`B0`, `B1`) perdent `-5,5 pts` en Jeu Édité et `-7,2` à `-11,7 pts` au Tour 8**, car la Repousse n'est plus une rente automatique gratuite de fin de tour : elle exige désormais une vraie coordination sous paravent.
> 2. **L'équipe coopérative `B2` gagne au contraire `+0,94 pt` en Jeu Édité (`75,85 %` vs `74,91 %`)**, car elle peut convertir dès le Tour 5 une tuile déjà amortie en arbres debout (`1,43` arbre replanté en Jeu Édité contre `0,83` en `v7.1`) tout en validant sa victoire anticipée !
> 3. **Le planificateur `B3` redescend de `83,47 %` à `80,71 %` (`-2,76 pts`) en Jeu Édité**, ce qui **resserre d'un seul coup l'écart `B3 - B2` de `+8,70 pts` (`v7.1`) à `+5,29 pts` sur le témoin (et jusqu'à `+4,46`–`+4,75 pts` sous *Charge systématique*)** !

---

## 1. Volet 1 — Lecture « Jeu Édité » & Arbitrage des Questions Éditoriales 1 à 3

### 1.1 Tableau maître des 6 variantes en Jeu Édité (`B2`, `1 970` parties/variante sur `197` assises)

| Indicateur (`B2` sauf mention) | `1-2-2-3-3 · Témoin v7.0` | `1-2-2-3-3 · Syst.+Bleus` | `1-2-2-3-3 · Syst.+Gravé` | `1-2-2-2-3 · Témoin v7.0` | `1-2-2-2-3 · Syst.+Bleus` | `1-2-2-2-3 · Syst.+Gravé` |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **Survie fin Acte 1 (soir Tour 4)** | 74,85 % | 74,25 % | 74,20 % | 75,07 % | 73,99 % | 73,85 % |
| **Survie finale (Jeu Édité)** | **75,85 %** | **76,20 %** | **76,15 %** | **76,11 %** | **75,99 %** | **75,92 %** |
| Arbres debout moyens en fin de partie | 40,75 | 40,97 | 40,95 | 37,14 | 37,12 | 37,09 |
| **`CVaR_20%` (seuil cible `>= 48 %`)** | **65,31 %** `[`64,2`; `66,2`]` | **65,87 %** `[`65,0`; `66,7`]` | **65,67 %** `[`64,8`; `66,6`]` | **66,32 %** `[`65,4`; `67,1`]` | **66,33 %** `[`65,5`; `67,1`]` | **66,17 %** `[`65,3`; `67,0`]` |
| Quantile `P20` (20e centile) | 70,45 % | 70,45 % | 70,45 % | 70,00 % | 70,00 % | 70,00 % |
| Taux d'effondrement (`0` arbre) | 0,00 % | 0,00 % | 0,00 % | 0,00 % | 0,00 % | 0,00 % |
| **Dispersion brute 197 assises (`<= 28 pts`)** | **23,14 pts** | **20,91 pts** | **20,68 pts** | **21,92 pts** | **20,33 pts** | **20,92 pts** |
| Dispersion Empirical-Bayes (`τ` vrai) | 17,03 pts *(3,42)* | 15,85 pts *(3,47)* | 15,97 pts *(3,62)* | 16,55 pts *(3,33)* | 15,65 pts *(3,39)* | 16,47 pts *(3,55)* |
| **Écart `|6J - 3J|` (`<= 8,7 pts`)** | **0,58 pts** *(-0,58)* | **0,66 pts** *(+0,66)* | **0,57 pts** *(+0,57)* | **1,55 pts** *(-1,55)* | **0,62 pts** *(-0,62)* | **0,62 pts** *(-0,62)* |
| Amplitude max inter-tailles (`max N - min N`) | 5,81 pts | 5,56 pts | 5,92 pts | 6,17 pts | 5,96 pts | 6,26 pts |
| Durée moyenne (tours) | 5,63 | 5,58 | 5,59 | 5,69 | 5,55 | 5,58 |
| Rappels payants `2/2` / Arbres Repousse (Édité) | 0,81 / **1,43** | 1,04 / **1,80** | 1,06 / **1,83** | 0,80 / **1,41** | 0,96 / **1,67** | 1,01 / **1,74** |
| Pions orphelins `1/2` en frontière vide / partie | 0,105 | 0,125 | 0,132 | 0,106 | 0,135 | 0,151 |
| Gestes physiques / partie (`< 537`) | 481,2 | 483,2 | 483,3 | 484,4 | 479,4 | 481,7 |
| Ratio gestes / décision (`sum_ops / sum_dec`) | 2,61 | 2,66 | 2,65 | 2,61 | 2,65 | 2,64 |
| Faux dilemmes Ockham `> 90 %` (`B2` / tous bots, `< 19`) | 13 / 11 | 13 / 11 | 13 / 11 | 13 / 11 | 13 / 11 | 13 / 11 |
| Dette mémoire cumulée (`== 0`) | 0 | 0 | 0 | 0 | 0 | 0 |
| **Écart `B3 - B2` en Jeu Édité (`<= 2,5 pts`)** | **+5,29 pts** | **+4,75 pts** | **+4,59 pts** | **+5,16 pts** | **+4,80 pts** | **+4,46 pts** |
| **Écart `B3 - B2` au Tour 8 complet** | **+3,58 pts** | **+3,11 pts** | **+3,30 pts** | **+3,66 pts** | **+2,60 pts** | **+3,01 pts** |

### 1.2 Question 1 — Résolution du paradoxe de la Repousse et de la temporisation (`B0 → B3`)

| Indicateur (`394` paires `CRN`/variante pour `B3 - B2`) | `1-2-2-3-3 · Témoin v7.0` | `1-2-2-3-3 · Syst.+Bleus` | `1-2-2-3-3 · Syst.+Gravé` | `1-2-2-2-3 · Témoin v7.0` | `1-2-2-2-3 · Syst.+Bleus` | `1-2-2-2-3 · Syst.+Gravé` |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| `B0` (sans concertation) — Édité / Tour 8 | 56,62% / 56,95% | 54,98% / 55,20% | 54,19% / 54,38% | 58,67% / 59,18% | 56,71% / 57,09% | 55,72% / 56,00% |
| `B1` (tactique locale) — Édité / Tour 8 | 65,42% / 64,59% | 64,88% / 63,98% | 64,58% / 63,68% | 65,75% / 64,85% | 65,26% / 64,27% | 64,72% / 63,70% |
| **`B2` (coopération muette)** — Édité / Tour 8 | 75,85% / 82,28% | 76,20% / 82,83% | 76,15% / 82,67% | 76,11% / 82,56% | 75,99% / 83,02% | 75,92% / 82,75% |
| `B2_OPEN` (paravents ouverts) — Édité / Tour 8 | 78,44% / 83,14% | 77,50% / 83,43% | 77,40% / 83,23% | 79,33% / 83,80% | 77,53% / 83,73% | 77,25% / 83,35% |
| **`B3` (planificateur MCTS)** — Édité / Tour 8 | 80,71% / 85,76% | 80,73% / 85,63% | 80,48% / 85,58% | 80,90% / 86,05% | 80,66% / 85,43% | 80,26% / 85,41% |
| **Écart `B3 - B2` en Jeu Édité** *(IC95 CRN)* | **+5,29 pts** `[`+4,60`; `+5,97`]` | **+4,75 pts** `[`+4,06`; `+5,44`]` | **+4,59 pts** `[`+3,83`; `+5,34`]` | **+5,16 pts** `[`+4,52`; `+5,80`]` | **+4,80 pts** `[`+4,18`; `+5,42`]` | **+4,46 pts** `[`+3,79`; `+5,13`]` |
| **Écart `B3 - B2` au Tour 8 complet** *(IC95 CRN)* | **+3,58 pts** `[`+2,95`; `+4,20`]` | **+3,11 pts** `[`+2,50`; `+3,73`]` | **+3,30 pts** `[`+2,65`; `+3,95`]` | **+3,66 pts** `[`+3,03`; `+4,29`]` | **+2,60 pts** `[`+1,98`; `+3,22`]` | **+3,01 pts** `[`+2,43`; `+3,59`]` |
| **Part résiduelle liée à l'arrêt anticipé** *(`Éd. - T8`)* | **+1,71 pts** | **+1,64 pts** | **+1,29 pts** | **+1,50 pts** | **+2,20 pts** | **+1,45 pts** |
| ↳ `B3 - B2` Jeu Édité à **3J** *(IC95)* | +6,97 `[`+3,7`; `+10,2`]` | +5,91 `[`+2,5`; `+9,3`]` | +5,68 `[`+1,7`; `+9,6`]` | +6,58 `[`+3,6`; `+9,6`]` | +5,42 `[`+2,6`; `+8,2`]` | +5,50 `[`+2,5`; `+8,5`]` |
| ↳ `B3 - B2` Jeu Édité à **4J** *(IC95)* | +6,52 `[`+5,0`; `+8,0`]` | +6,21 `[`+4,5`; `+7,9`]` | +6,59 `[`+4,8`; `+8,4`]` | +5,92 `[`+4,4`; `+7,4`]` | +6,61 `[`+5,1`; `+8,1`]` | +6,33 `[`+4,7`; `+8,0`]` |
| ↳ `B3 - B2` Jeu Édité à **5J** *(IC95)* | +4,91 `[`+3,9`; `+6,0`]` | +4,56 `[`+3,5`; `+5,6`]` | +4,04 `[`+3,0`; `+5,1`]` | +4,64 `[`+3,7`; `+5,6`]` | +3,93 `[`+3,1`; `+4,8`]` | +4,04 `[`+3,0`; `+5,0`]` |
| ↳ `B3 - B2` Jeu Édité à **6J** *(IC95)* | +4,25 `[`+3,2`; `+5,3`]` | +3,48 `[`+2,5`; `+4,5`]` | +3,37 `[`+2,3`; `+4,5`]` | +4,75 `[`+3,7`; `+5,8`]` | +4,28 `[`+3,2`; `+5,3`]` | +3,22 `[`+2,2`; `+4,2`]` |
| Durée moyenne `B2` → `B3` *(écart)* | 5,63 → 6,08 *(+0,45 t)* | 5,58 → 5,93 *(+0,35 t)* | 5,59 → 5,96 *(+0,37 t)* | 5,69 → 6,09 *(+0,40 t)* | 5,55 → 5,95 *(+0,40 t)* | 5,58 → 5,94 *(+0,36 t)* |
| Décalage vers `Tour 8` (`% T8 B3 - % T8 B2`) | **+9,59 pts** *(17,5% vs 7,9%)* | **+6,39 pts** *(15,0% vs 8,6%)* | **+8,84 pts** *(17,8% vs 8,9%)* | **+8,53 pts** *(16,5% vs 8,0%)* | **+8,68 pts** *(16,0% vs 7,3%)* | **+7,97 pts** *(16,5% vs 8,5%)* |
| Rappels `2/2` en Jeu Édité `B2` vs `B3` *(surplus)* | 0,81 vs 1,13 *(+0,32)* | 1,04 vs 1,25 *(+0,21)* | 1,06 vs 1,33 *(+0,27)* | 0,80 vs 1,09 *(+0,28)* | 0,96 vs 1,25 *(+0,28)* | 1,01 vs 1,33 *(+0,32)* |
| Arbres de Repousse en Jeu Édité `B2` vs `B3` *(surplus)* | 1,43 vs 1,85 *(**+0,42 arb.**)* | 1,80 vs 2,01 *(**+0,21 arb.**)* | 1,83 vs 2,16 *(**+0,33 arb.**)* | 1,41 vs 1,75 *(**+0,34 arb.**)* | 1,67 vs 2,04 *(**+0,37 arb.**)* | 1,74 vs 2,15 *(**+0,41 arb.**)* |

> **Diagnostic causal complet sur la Question 1 (résolution à > 80 % de l'exploit de temporisation, mais émergence d'un écart de maîtrise tactique `~3,0 pts`)** :
> 1. **Chute franche de `B3 - B2` en Jeu Édité** : de **`+8,70 pts`** sur `5P + max(2d6)` en `v7.1` (et `+10,18` à `+11,67 pts` sur `4P`), l'écart tombe entre **`+4,46 pts` et `+5,29 pts`** (`+4,75 pts` sur `1-2-2-3-3 · Syst.+Bleus`, `+4,46 pts` sur `1-2-2-2-3 · Syst.+Gravé`, et jusqu'à **`+3,22`–`+3,48 pts` à `6J`**). Il reste toutefois au-dessus du seuil strict de `<= 2,5 pts`.
> 2. **La temporisation artificielle de `B3` est bel et bien brisée** : en `v7.1`, `B3` poussait `38,1 %` des parties au Tour 8 (`+31,6 pts` vs `B2`) pour récolter **`+3,81` arbres de Repousse supplémentaires**. En `v7.2`, le décalage vers le Tour 8 est **divisé par 5 (`+6,39 pts` seulement** sur `1-2-2-3-3 · Syst.+Bleus` : `15,0 %` vs `8,6 %`, durée `5,93` vs `5,58` tours, soit `+0,35` tour), et le surplus d'arbres replantés par `B3` en Jeu Édité est **divisé par 18 : `+0,21` arbre seulement (`2,01` vs `1,80`)** !
> 3. **D'où viennent alors les `+4,46` à `+4,75 pts` restants ? De l'Acte 1 (`~3,1 pts`) !** La décomposition par acte montre que dès la fin du Tour 4, `B3` sauve **`2,0` à `2,3` arbres de plus que `B2`** (`11,52` arbres coupés en Acte 1 sous `B3` contre `13,73` sous `B2` sur `1-2-2-3-3 · Syst.+Bleus`). En `v7.1`, la Repousse gratuite au ménage permettait à `B2` d'éponger gratuitement cet écart d'ici le Tour 8 (`B3 - B2 = +0,11 pt` au T8). Maintenant que rappeler une tuile coûte `2` Défenseurs, **l'avantage défensif pur acquis par `B3` à l'Acte 1 se conserve intégralement jusqu'au Tour 8 (`+2,60` à `+3,66 pts`)**, tandis que la **prime résiduelle de temporisation (`Édité − Tour 8`) ne pèse plus que `+1,29` à `+2,20 pts` (`+1,64 pt` sur `1-2-2-3-3 · Syst.+Bleus` — largement `<= 2,5 pts` !)**.

### 1.3 Question 2 — Réveil du Second Acte, dynamique Rouge / Bleu, étalement des fins & arbitrage *Bleus en Charge*

| Indicateur (`B2`, `1 970` parties/variante) | `1-2-2-3-3 · Témoin v7.0` | `1-2-2-3-3 · Syst.+Bleus` | `1-2-2-3-3 · Syst.+Gravé` | `1-2-2-2-3 · Témoin v7.0` | `1-2-2-2-3 · Syst.+Bleus` | `1-2-2-2-3 · Syst.+Gravé` |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| Gains de jetons **Rouges** en Charge — **Acte 1** | **6,37** | **8,91** | **8,77** | **6,25** | **8,95** | **8,78** |
| Gains de jetons **Rouges** en Charge — **Acte 2 (8t)** | **0,81** | **1,60** | **1,57** | **0,84** | **1,59** | **1,59** |
| Stock **Rouges / Bleus** présents — **Fin Acte 1 (T4)** | **5,23 R** / **1,90 B** | **7,35 R** / **2,28 B** | **7,31 R** / **2,19 B** | **5,16 R** / **1,85 B** | **7,40 R** / **2,28 B** | **7,31 R** / **2,19 B** |
| Stock **Rouges / Bleus** présents — **Fin Jeu Édité** | **4,52 R** / **3,23 B** | **6,58 R** / **3,96 B** | **6,58 R** / **3,84 B** | **4,47 R** / **3,22 B** | **6,64 R** / **3,94 B** | **6,56 R** / **3,87 B** |
| Stock **Rouges / Bleus** présents — **Soir du Tour 8** | **3,31 R** / **4,99 B** | **5,26 R** / **6,30 B** | **5,26 R** / **6,16 B** | **3,35 R** / **4,88 B** | **5,25 R** / **6,34 B** | **5,23 R** / **6,18 B** |
| Érosion brute **Acte 1 (T1–T4)** *(arbres / % forêt init.)* | 13,43 *(25,05%)* | 13,73 *(25,61%)* | 13,75 *(25,66%)* | 12,13 *(24,89%)* | 12,64 *(25,94%)* | 12,70 *(26,06%)* |
| Érosion brute **Acte 2 — Jeu Édité** *(arbres / % forêt)* | **0,85** *(1,59%)* | **0,71** *(1,32%)* | **0,73** *(1,37%)* | **0,88** *(1,80%)* | **0,65** *(1,33%)* | **0,68** *(1,40%)* |
| Érosion brute **Acte 2 — Tour 8 complet** *(arbres / % forêt)* | **1,49** *(2,78%)* | **1,26** *(2,35%)* | **1,32** *(2,47%)* | **1,48** *(3,04%)* | **1,16** *(2,38%)* | **1,23** *(2,53%)* |
| **Fin par Éveil (« La Forêt tient »)** | **49,85 %** | **42,44 %** | **41,47 %** | **49,24 %** | **44,26 %** | **42,54 %** |
| **Fin par Sommeil du Contremaître** | **42,23 %** | **48,98 %** | **49,59 %** | **42,79 %** | **48,43 %** | **48,93 %** |
| **Fin au Tour 8** | **7,92 %** | **8,58 %** | **8,93 %** | **7,97 %** | **7,31 %** | **8,53 %** |
| Clôture au **Tour 5** *(Éveil + Sommeil)* | **60,61 %** *(31,7 + 28,9)* | **65,53 %** *(28,2 + 37,3)* | **65,74 %** *(27,5 + 38,3)* | **56,24 %** *(29,1 + 27,1)* | **66,14 %** *(29,3 + 36,8)* | **65,74 %** *(27,8 + 38,0)* |
| Clôture au **Tour 6** *(Éveil + Sommeil)* | **23,91 %** *(14,1 + 9,8)* | **19,29 %** *(11,0 + 8,3)* | **18,88 %** *(11,0 + 7,9)* | **26,65 %** *(15,5 + 11,2)* | **19,70 %** *(11,4 + 8,3)* | **18,73 %** *(11,1 + 7,6)* |
| Clôture au **Tour 7** *(Éveil + Sommeil)* | **7,56 %** *(4,1 + 3,5)* | **6,60 %** *(3,2 + 3,4)* | **6,45 %** *(3,0 + 3,4)* | **9,14 %** *(4,6 + 4,5)* | **6,85 %** *(3,5 + 3,4)* | **7,01 %** *(3,6 + 3,4)* |
| Clôture au **Tour 8** | 7,92 % | 8,58 % | 8,93 % | 7,97 % | 7,31 % | 8,53 % |
| `60` assises à **`1` seul Onirique** *(Survie / Sommeil / T8)* | 74,8% / **12,0%** / 15,3% | 74,9% / **14,3%** / 16,7% | 74,7% / **15,7%** / 17,5% | 75,4% / **12,2%** / 16,7% | 75,0% / **14,3%** / 15,0% | 74,6% / **14,2%** / 17,0% |
| ↳ `30` assises **Humains sans Entités** *(Survie / Sommeil)* | 74,2% / **16,7%** | 74,4% / **16,7%** | 74,1% / **18,0%** | 75,1% / **17,0%** | 74,7% / **18,0%** | 74,4% / **18,0%** |
| ↳ `30` assises **Entités sans Humains** *(Survie / Sommeil)* | 75,4% / **7,3%** | 75,5% / **12,0%** | 75,2% / **13,3%** | 75,7% / **7,3%** | 75,2% / **10,7%** | 74,8% / **10,3%** |
| ↳ Focus `N3-HMI` *(Survie / Sommeil / Éveil)* | 80,3% / 0% / 90% | 80,3% / 0% / 100% | 80,3% / 0% / 100% | 81,0% / 0% / 100% | 80,0% / 0% / 100% | 79,3% / 0% / 100% |
| `130` assises à **`2` Oniriques `H+E`** *(Survie / Sommeil)* | 76,5% / **58,5%** | 76,9% / **67,6%** | 77,0% / **67,9%** | 76,5% / **59,2%** | 76,5% / **66,8%** | 76,6% / **67,6%** |
| `7` assises à **`0` Onirique** *(Survie / Éveil / T8)* | 73,6% / 78,6% / 21,4% | 73,4% / 72,9% / 27,1% | 73,1% / 71,4% / 28,6% | 75,4% / 87,1% / 12,9% | 74,2% / 80,0% / 20,0% | 73,9% / 71,4% / 28,6% |
| **Zoom `{H, E, I}` (`N3-HEI`, `0` Animal)** *(Survie / Tours / T8)* | **82,7%** / 8,0 t / 100% | **79,1%** / 7,9 t / 90% | **78,8%** / 7,9 t / 90% | **83,0%** / 8,0 t / 100% | **81,7%** / 7,9 t / 90% | **81,0%** / 7,9 t / 90% |

> **Enseignements clés sur la Question 2 (Dynamique Rouge/Bleu, Acte 2 et arbitrage *Bleus en Charge*)** :
> 1. **Afflux massif de Rouges et conversion active en Bleus** : la *Charge systématique* augmente de **`+40 %` les gains de Rouges en Acte 1** (`6,37 → 8,91`) et **double ceux de l'Acte 2** (`0,81 → 1,60`), portant le stock à **`7,35` Rouges en fin d'Acte 1** (`+2,12` vs témoin). Chez un groupe sans concertation (`B0`), cela fait reculer la survie de `-1,64 pt` (`Syst.+Bleus`) à `-2,43 pts` (`Syst.+Gravé`). Chez une équipe coopérative (`B2`), cet afflux déclenche en réponse une **bascule stratégique vers l'Étouffement pré-frappe (Rêves/Altérations)** et la **conversion Rouge → Bleu** (`3,96` Bleus en fin de partie éditée et **`6,30` Bleus au Tour 8**, contre `3,23` / `4,99` sur le témoin), maintenant l'érosion brute de tout l'Acte 2 à **`0,65–0,73` arbre en Jeu Édité (`1,16–1,32` arbre sur 8 tours)**.
> 2. **Rééquilibrage Éveil / Sommeil** : sous *Charge systématique*, la menace des machines chargées en Rouges rend le tour sans percée de l'Éveil plus sélectif (`49,85 % → 42,44 %` sur `1-2-2-3-3`) et stimule le **Sommeil (`42,23 % → 48,98 %`)**, y compris sur les **`60` assises à `1` seul Peuple onirique** (`12,0 % → 14,3–15,7 %`, dont **`7,3 % → 12,0–13,3 %` sur `Entités sans Humains`** !). Le Tour 8 progresse légèrement à `8,6–8,9 %` sur `1-2-2-3-3`, tandis que la ruée sur les Rêves porte les fins T5 de `60,6 %` à `65,5 %` (`37,3 %` Sommeil T5 + `28,2 %` Éveil T5).
> 3. **Arbitrage tranché : conserver impérativement les *Bleus actifs en Mode Charge* (`CHARGE_SYSTEMATIC`) plutôt que le *Chiffre gravé pur* (`PURE_ENGRAVED`)** :
>    - Sur le score global `B2`, le *Chiffre gravé pur* n'apporte aucun bénéfice en Jeu Édité (`-0,06 pt`, `p = 0,42`) et dégrade significativement le Tour 8 (**`-0,21 pt [-0,36; -0,07]`**, `p = 0,0036`), en particulier sur les **`37` tables sans Reptiles** (**`-0,22 pt [-0,36; -0,09]`** en Jeu Édité et **`-0,41 pt` à `-0,58 pt`** au Tour 8) ainsi que chez les joueurs débutants `B0` (`-0,79` à `-0,99 pt`).
>    - Surtout, ignorer les Bleus en Charge **ampute directement `G6 Le Toucan toco` (`-30,5 %` d'activations en Volet 1 : `1,77 → 1,23`) et `G9 Le Caïman noir` (`-16,2 % : 3,09 → 2,59`)**, et crée une **anti-synergie frontale sur la frontière `R ↔ E` entre `R8 La Boiúna` et sa jumelle `G10 Le Serpent Corail`** : quand `R8` convertit *Assaut* en *Charge* sur trois rangs, `PURE_ENGRAVED` annule les jetons Bleus posés par `G10` ! Garder les **Bleus actifs en tous modes** préserve une règle unique sans exception et valorise pleinement la conversion Rouge → Bleu.

### 1.4 Question 3 — Équilibre sur les `197` assises et zooms de vulnérabilité (`4J ± I`, `± Reptiles`, `{H, E, I}`)

| Indicateur (`B2`, `1 970` parties/variante) | `1-2-2-3-3 · Témoin v7.0` | `1-2-2-3-3 · Syst.+Bleus` | `1-2-2-3-3 · Syst.+Gravé` | `1-2-2-2-3 · Témoin v7.0` | `1-2-2-2-3 · Syst.+Bleus` | `1-2-2-2-3 · Syst.+Gravé` |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| Survie `3J` *(`CVaR_20%`)* | 78,36% *(64,4%)* | 77,79% *(63,5%)* | 77,97% *(63,6%)* | 79,30% *(67,8%)* | 78,58% *(65,9%)* | 78,67% *(65,8%)* |
| Survie `4J` *(`CVaR_20%`)* | **72,55%** *(60,5%)* | **72,89%** *(61,8%)* | **72,62%** *(61,3%)* | **73,13%** *(62,1%)* | **72,62%** *(62,0%)* | **72,41%** *(61,4%)* |
| Survie `5J` *(`CVaR_20%`)* | 75,61% *(66,5%)* | 75,94% *(66,8%)* | 75,87% *(67,0%)* | 75,71% *(67,1%)* | 75,74% *(67,2%)* | 75,58% *(67,2%)* |
| Survie `6J` *(`CVaR_20%`)* | 77,78% *(69,6%)* | 78,45% *(70,1%)* | 78,54% *(70,0%)* | 77,75% *(69,6%)* | 77,96% *(70,5%)* | 78,05% *(70,5%)* |
| **Zoom `4J` AVEC Insectes `I`** (`30` ass., `300` p.) *(Survie / `CVaR_20%`)* | **70,91%** *(**58,6%**)* | **71,59%** *(**60,3%**)* | **71,08%** *(**59,8%**)* | **71,61%** *(**60,7%**)* | **71,29%** *(**60,5%**)* | **70,73%** *(**59,9%**)* |
| Zoom `4J` SANS Insectes `I` (`15` ass., `150` p.) *(Survie / `CVaR_20%`)* | 75,82% *(65,7%)* | 75,48% *(66,2%)* | 75,70% *(65,3%)* | 76,18% *(67,0%)* | 75,28% *(65,6%)* | 75,75% *(65,9%)* |
| Écart `4J avec I - 4J sans I` | -4,91 pts | -3,89 pts | -4,62 pts | -4,57 pts | -3,99 pts | -5,02 pts |
| **Zoom AVEC Reptiles `R`** (`160` ass., `1 600` p.) *(Survie / `CVaR_20%`)* | **76,13%** *(65,8%)* | **76,48%** *(66,5%)* | **76,48%** *(66,2%)* | **76,30%** *(66,5%)* | **76,22%** *(66,8%)* | **76,17%** *(66,7%)* |
| **Zoom SANS Reptiles `R`** (`37` ass., `370` p.) *(Survie / `CVaR_20%`)* | **74,65%** *(63,6%)* | **74,99%** *(63,5%)* | **74,77%** *(63,3%)* | **75,27%** *(65,3%)* | **75,02%** *(64,2%)* | **74,83%** *(64,1%)* |
| **Écart `SANS Reptiles - AVEC Reptiles`** *(Édité / Tour 8)* | **-1,48** / -1,99 pts | **-1,49** / -1,64 pts | **-1,71** / -1,95 pts | **-1,03** / -1,75 pts | **-1,20** / -1,38 pts | **-1,34** / -1,76 pts |
| ↳ Rouges / Bleus fin Édité : `AVEC R` vs `SANS R` | 4,9R·3,5B vs 3,0R·2,2B | 7,1R·4,2B vs 4,2R·2,8B | 7,1R·4,1B vs 4,2R·2,8B | 4,8R·3,5B vs 3,0R·2,1B | 7,2R·4,2B vs 4,3R·2,7B | 7,1R·4,1B vs 4,2R·2,8B |
| ↳ Sabotages Dépôt activés (Volet 1) : `AVEC R` vs `SANS R` | 2,71 vs **2,32** *(max 2,73)* | 2,92 vs **2,62** *(max 2,73)* | 2,89 vs **2,65** *(max 2,73)* | 2,73 vs **2,30** *(max 2,73)* | 2,93 vs **2,59** *(max 2,73)* | 2,90 vs **2,59** *(max 2,73)* |
| 1re pire assise (sur 197) | `N4-MRIO` (62,50%) | `N4-MRIO` (64,09%) | `N4-HEIR` (64,32%) | `N4-MRIO` (63,25%) | `N4-HEIR` (65,00%) | `N4-HEIR` (64,75%) |
| 2re pire assise (sur 197) | `N4-HEIR` (65,00%) | `N4-HEIR` (64,32%) | `N4-MRIO` (64,54%) | `N4-HEIR` (65,00%) | `N4-MRIO` (66,00%) | `N4-MRIO` (65,50%) |
| 3re pire assise (sur 197) | `N4-HOEI` (65,68%) | `N4-ERIO` (65,68%) | `N4-ERIO` (65,68%) | `N4-HOEI` (65,50%) | `N4-HMOI` (66,50%) | `N4-HMOI` (66,00%) |
| Meilleure assise (sur 197) | `N5-HEMOR` (85,64%) | `N6-HMEROI` (85,00%) | `N6-HMEROI` (85,00%) | `N6-HEIORM` (85,17%) | `N3-HEO` (85,33%) | `N3-HER` (85,67%) |

> **Arbitrage des trois zooms de vulnérabilité (Question 3)** :
> 1. **Zoom `4J + I` (`1-2-2-3-3` vs `1-2-2-2-3`)** : sous *Charge témoin `v7.0`*, abaisser la 4e parcelle à `2` (`1-2-2-2-3`) aidait légèrement `4J + I` (`+0,70 pt`, `CVaR_20% : 58,6 % → 60,7 %`) grâce au Seuil gravé `2` plus facile à parer. Mais **sous *Charge systématique*, cette interaction s'inverse significativement (`-0,46 pt [-0,70; -0,22]`, `p = 0,0002` sur les 197 assises ; `-0,30 pt [-0,96; +0,36]` sur `4J + I`)** : chaque arbre perdu pèse `1/(10N)` au lieu de `1/(11N)` et une parcelle 4 à `2` arbres cède sa Route plus vite sous *Assaut* chargé en Rouges. **Les deux profils protègent toutefois très largement `4J + I` (`71,59 %` / `CVaR_20% = 60,27 %` sur `1-2-2-3-3 · Syst.+Bleus` vs `71,29 %` / `CVaR_20% = 60,50 %` sur `1-2-2-2-3 · Syst.+Bleus`, plus de `12 pts` au-dessus du plancher `48 %`)**, sans dégrader le Ratissage (`13,7 %` / `12,2 %` en Volet 1 ; `16,8 %` / `16,7 %` en Volet 2) ni l'écart `|6J - 3J|` (`0,66 pt` / `0,62 pt`). Le châssis canonique **`1-2-2-3-3` (`11` arbres/J) conserve ainsi un léger avantage global (`76,20 %` vs `75,99 %`, `+0,21 pt`, `p = 0,037`) sans nécessiter aucune retouche du plateau**.
> 2. **Zoom SANS Reptiles (`37` assises privées des 4 Gardiens refroidisseurs `G2, G6, G9, G10`) : aucun décrochage !** L'écart `SANS R − AVEC R` demeure strictement identique entre *Charge témoin* (`-1,48 pts`) et *Charge systématique + Bleus* (**`-1,49 pts`**, et seulement **`-1,06 pt` à `4J` / `-0,13 pt` à `5J` / `+0,79 pt` à `3J`** !). Sur ces `37` assises (principalement `3J` et `4J`, donc moins de machines en jeu : `5,01` Rouges fin Acte 1 contre `7,89` avec `R`), l'équipe vide **`96,0 %` du Dépôt dès le Jeu Édité (`2,62 / 2,73` Sabotages)**, révèle `9,1` Sabotages par partie (convertissant `2,77` Rouges en Bleus) et neutralise le reste par Étouffement (Rêves/Altérations, puisque `37/37` comptent au moins un Onirique et `32/37` comptent `H+E`).
> 3. **Dispersion inter-assises record et `{H, E, I}`** : sous *Charge systématique + Bleus*, la dispersion brute sur les `197` assises descend à **`20,91 pts`** sur `1-2-2-3-3` et **`20,33 pts`** sur `1-2-2-2-3` (`<= 28 pts` largement validé ; Empirical-Bayes **`15,85` et `15,65 pts`**, `τ ≈ 3,4 pts`), la pire assise remontant à **`64,09 %` (`N4-MRIO`)** contre `60,00 %` en `v7.1`. La table sans Animaux `N3-HEI` atterrit dans une zone idéale (**`79,1 %` à `81,7 %`**, `90 %` Tour 8 / `10 %` Sommeil).

---

## 2. Volet 2 — Lecture « Poursuite d'Observation jusqu'au soir du Tour 8 »

### 2.1 Bilan net d'arbres entre victoire anticipée et soir du Tour 8 (`B2`, `1 970` parties/variante)

| Indicateur (`B2`) | `1-2-2-3-3 · Témoin v7.0` | `1-2-2-3-3 · Syst.+Bleus` | `1-2-2-3-3 · Syst.+Gravé` | `1-2-2-2-3 · Témoin v7.0` | `1-2-2-2-3 · Syst.+Bleus` | `1-2-2-2-3 · Syst.+Gravé` |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| Survie en Jeu Édité *(rappel Volet 1)* | 75,85 % | 76,20 % | 76,15 % | 76,11 % | 75,99 % | 75,92 % |
| **Survie au Tour 8 complet (Volet 2)** | **82,28 %** | **82,83 %** | **82,67 %** | **82,56 %** | **83,02 %** | **82,75 %** |
| **Bilan net `Tour 8 - Jeu Édité`** *(IC95 CRN)* | **+6,43 pts** `[`+6,15`; `+6,71`]` | **+6,63 pts** `[`+6,28`; `+6,98`]` | **+6,52 pts** `[`+6,17`; `+6,87`]` | **+6,45 pts** `[`+6,15`; `+6,75`]` | **+7,03 pts** `[`+6,69`; `+7,37`]` | **+6,83 pts** `[`+6,49`; `+7,17`]` |
| **Gain / perte net d'arbres / partie (toutes parties)** | **+3,46 arb.** | **+3,56 arb.** | **+3,50 arb.** | **+3,17 arb.** | **+3,44 arb.** | **+3,35 arb.** |
| Parties à victoire anticipée poursuivie (`%`) | `1814` (92,1%) | `1801` (91,4%) | `1794` (91,1%) | `1813` (92,0%) | `1826` (92,7%) | `1802` (91,5%) |
| ↳ Bilan net sur les **seules parties poursuivies** | **+6,98 pts** (+3,76 arb.) | **+7,25 pts** (+3,89 arb.) | **+7,16 pts** (+3,85 arb.) | **+7,01 pts** (+3,44 arb.) | **+7,59 pts** (+3,71 arb.) | **+7,47 pts** (+3,67 arb.) |
| Issues trajectoires (toutes parties) : **Gain / Stable / Perte** | **86,6%** / 11,7% / **1,7%** | **86,3%** / 12,5% / **1,2%** | **85,5%** / 13,1% / **1,4%** | **85,2%** / 12,4% / **2,3%** | **86,8%** / 11,8% / **1,4%** | **85,3%** / 13,3% / **1,3%** |
| ↳ Issues sur **parties poursuivies** : **Gain / Stable / Perte** | **94,0%** / 4,1% / **1,8%** | **94,5%** / 4,3% / **1,3%** | **93,9%** / 4,6% / **1,6%** | **92,6%** / 4,8% / **2,5%** | **93,6%** / 4,9% / **1,5%** | **93,3%** / 5,3% / **1,4%** |
| **`CVaR_20%` au Tour 8** | **70,96 %** | **71,87 %** | **71,46 %** | **71,89 %** | **72,86 %** | **72,40 %** |
| Dispersion 197 assises au Tour 8 *(brute / EB)* | 24,9 / 20,1 pts | 24,2 / 20,1 pts | 23,6 / 19,9 pts | 23,5 / 19,1 pts | 22,2 / 18,4 pts | 22,9 / 19,4 pts |
| Survie Tour 8 par table `3J / 4J / 5J / 6J` | 84,8 / 78,7 / 82,0 / 84,5 % | 84,6 / 79,3 / 82,6 / 85,2 % | 84,4 / 78,9 / 82,5 / 85,1 % | 85,5 / 79,1 / 82,2 / 84,6 % | 85,1 / 79,6 / 82,9 / 85,1 % | 84,7 / 79,0 / 82,7 / 85,0 % |
| Écart `|6J - 3J|` au Tour 8 | 0,24 pts | 0,62 pts | 0,68 pts | 0,98 pts | 0,02 pts | 0,28 pts |

- **Comparaison `v7.2` vs `v7.1` sur la bascule `Tour 8 − Jeu Édité`** : rendre la Repousse payante réduit le gain post-clôture d'environ **`-36 %`** (`+6,43` à `+7,03 pts` soit **`+3,17` à `+3,56` arbres nets/partie** en `v7.2`, contre `+10,36 pts` et `+5,59` arbres sur `5P + max(2d6)` en `v7.1`), et double la part de parties perdant réellement des arbres en poursuivant (`0,61 %` en `v7.1` → **`1,17 %` à `2,34 %`** en `v7.2`). Néanmoins, dans **`85,2 %` à `86,8 %`** de toutes les parties (`92,6 %` à `94,5 %` des parties poursuivies), une équipe `B2` qui continue après sa victoire anticipée finit toujours avec davantage d'arbres au soir du Tour 8, car ses `6` à `12` Défenseurs par tour suffisent à la fois à contenir des machines déjà refroidies/étouffées (`~0,55` arbre coupé après clôture) et à rappeler `~2,7` tuiles supplémentaires (`~4,1` arbres replantés).

### 2.2 Anatomie fine de la Repousse payante (`T1..T8`, familles rappelées & pions orphelins `1/2`)

| Indicateur (`B2`, par partie) | `1-2-2-3-3 · Témoin v7.0` | `1-2-2-3-3 · Syst.+Bleus` | `1-2-2-3-3 · Syst.+Gravé` | `1-2-2-2-3 · Témoin v7.0` | `1-2-2-2-3 · Syst.+Bleus` | `1-2-2-2-3 · Syst.+Gravé` |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **Tuiles rappelées (`2/2`) — Jeu Édité** | **0,810** | **1,041** | **1,062** | **0,801** | **0,964** | **1,008** |
| ↳ dont **Gardiens / Rêves / Nids** (Jeu Édité) | 0,49 / 0,11 / 0,21 | 0,63 / 0,13 / 0,28 | 0,65 / 0,13 / 0,28 | 0,48 / 0,12 / 0,20 | 0,59 / 0,12 / 0,26 | 0,60 / 0,13 / 0,28 |
| ↳ Collisions de pose simultanée sur Rêve rappelé | 0,060 | 0,063 | 0,066 | 0,065 | 0,056 | 0,070 |
| ↳ Calendrier rappels Édité `T1–T4 | T5 · T6 · T7 · T8` | 0,00 | 0,43 · 0,18 · 0,06 · 0,14 | 0,00 | 0,67 · 0,17 · 0,03 · 0,17 | 0,00 | 0,68 · 0,17 · 0,04 · 0,17 | 0,00 | 0,40 · 0,20 · 0,06 · 0,14 | 0,00 | 0,62 · 0,17 · 0,03 · 0,13 | 0,00 | 0,64 · 0,18 · 0,04 · 0,15 |
| **Tuiles rappelées (`2/2`) — Tour 8 complet** | **3,490** | **3,803** | **3,817** | **3,285** | **3,645** | **3,656** |
| ↳ **Rappels ajoutés après clôture anticipée** | **+2,680** | **+2,762** | **+2,755** | **+2,484** | **+2,681** | **+2,648** |
| ↳ Calendrier rappels Tour 8 `T1–T4 | T5 · T6 · T7 · T8` | 0,00 | 0,43 · 0,50 · 0,92 · 1,64 | 0,00 | 0,67 · 0,63 · 0,89 · 1,62 | 0,00 | 0,68 · 0,64 · 0,88 · 1,62 | 0,00 | 0,40 · 0,48 · 0,87 · 1,54 | 0,00 | 0,62 · 0,62 · 0,88 · 1,52 | 0,00 | 0,64 · 0,62 · 0,86 · 1,53 |
| **Arbres replantés — Jeu Édité → Tour 8** *(gain post-clôture)* | **1,43 → 5,53** *(+4,10)* | **1,80 → 5,91** *(+4,11)* | **1,83 → 5,93** *(+4,10)* | **1,41 → 5,19** *(+3,78)* | **1,67 → 5,62** *(+3,95)* | **1,74 → 5,64** *(+3,90)* |
| **Pions isolés `1/2` laissés en frontière vide — Jeu Édité** | **0,105** | **0,125** | **0,132** | **0,106** | **0,135** | **0,151** |
| Pions isolés `1/2` laissés en frontière vide — Tour 8 complet | 0,481 | 0,457 | 0,453 | 0,457 | 0,443 | 0,449 |

- **Zéro rappel prématuré en Acte 1 (`0,000` aux Tours 1–4)** : aucun bot compétent ne sacrifie de tuile active pendant la montée en puissance de l'Acte 1. En Jeu Édité, `~64 %` des rappels (`0,63–0,68` tuile/partie sous *Charge systématique*) ont lieu **au Tour 5 même**, majoritairement sur des **Gardiens surnuméraires (`~60 %`)** et des **Nids (`~27 %`)** une fois les conditions de Sommeil ou d'Éveil assurées.
- **Rareté des pions orphelins `1/2` (`0,10` à `0,15` par partie éditée)** : grâce aux passes de révision muettes `2.2` (repli automatique des pions isolés non rejoints), un pion `1/2` perdu en frontière vide ne survient qu'environ **une fois toutes les `7` à `9` parties** en Jeu Édité (`0,45` sur 8 tours complets).

### 2.3 Effets principaux, simples et d'interaction du plan factoriel `2 × 3` (`CRN`, `1 970` paires/contraste)

| Contraste factoriel apparié `CRN` (`B2`) | Horizon Jeu Édité *(IC95, p)* | Horizon Tour 8 complet *(IC95, p)* | Lecture mécanique |
| :--- | :---: | :---: | :--- |
| Effet principal moyen `1-2-2-2-3 − 1-2-2-3-3` | **-0,06 pts** `[`-0,21`; `+0,09`]` *(p=0.4430)* | **+0,18 pts** `[`+0,04`; `+0,33`]` *(p=0.0126)* | Quasi-neutralité moyenne en Édité ; léger gain de ratio au T8 (`10` vs `11` arb./J) |
| Effet `1-2-2-2-3 − 1-2-2-3-3` *(sous Charge témoin v7.0)* | **+0,26 pts** `[`+0,05`; `+0,47`]` *(p=0.0179)* | **+0,28 pts** `[`+0,07`; `+0,49`]` *(p=0.0095)* | Seuil gravé `2` en parcelle 4 facilite les parades sous faible pression Rouge |
| Effet `1-2-2-2-3 − 1-2-2-3-3` *(sous Charge syst.+Bleus)* | **-0,21 pts** `[`-0,40`; `-0,01`]` *(p=0.0368)* | **+0,20 pts** `[`+0,02`; `+0,38`]` *(p=0.0328)* | **Inversion en Jeu Édité (`-0,21 pt`)** : dénominateur `10N` + Route plus rapide en `p=4` |
| Effet `1-2-2-2-3 − 1-2-2-3-3` *(sous Syst.+Gravé pur)* | **-0,23 pts** `[`-0,42`; `-0,05`]` *(p=0.0128)* | **+0,08 pts** `[`-0,10`; `+0,26`]` *(p=0.4019)* | Même recul significatif en Jeu Édité (`-0,23 pt`) |
| Effet principal `Charge syst.+Bleus − Témoin v7.0` | **+0,12 pts** `[`-0,13`; `+0,36`]` *(p=0.3470)* | **+0,51 pts** `[`+0,26`; `+0,75`]` *(p=0.0001)* | Bascule `B2` vers Étouffements/Rêves + conversion Rouge→Bleu compensant les `+2,1` Rouges |
| Effet `Charge syst.+Bleus − Témoin v7.0` *(sur 1-2-2-3-3)* | **+0,35 pts** `[`+0,08`; `+0,62`]` *(p=0.0122)* | **+0,55 pts** `[`+0,28`; `+0,82`]` *(p=0.0001)* | Hausse légère sur `1-2-2-3-3` via Sommeil accru et refroidissement en Bleus |
| Effet `Charge syst.+Bleus − Témoin v7.0` *(sur 1-2-2-2-3)* | **-0,11 pts** `[`-0,39`; `+0,16`]` *(p=0.4081)* | **+0,46 pts** `[`+0,19`; `+0,74`]` *(p=0.0011)* | Effet nul en Jeu Édité sur `1-2-2-2-3` (`-0,11 pt`) |
| **Arbitrage `Chiffre gravé pur − Bleus actifs` (moyen)** | **-0,06 pts** `[`-0,20`; `+0,08`]` *(p=0.4215)* | **-0,21 pts** `[`-0,36`; `-0,07`]` *(p=0.0036)* | **Aucun gain Édité (`-0,06 pt`) et perte significative au T8 (`-0,21 pt`)** |
| Arbitrage `Gravé pur − Bleus actifs` *(sur 1-2-2-3-3)* | **-0,04 pts** `[`-0,20`; `+0,11`]` *(p=0.5942)* | **-0,15 pts** `[`-0,31`; `+0,00`]` *(p=0.0559)* | Neutre en Édité (`-0,04 pt`), négatif en tendance au T8 (`-0,15 pt`) |
| Arbitrage `Gravé pur − Bleus actifs` *(sur 1-2-2-2-3)* | **-0,07 pts** `[`-0,23`; `+0,08`]` *(p=0.3679)* | **-0,27 pts** `[`-0,44`; `-0,11`]` *(p=0.0013)* | Perte significative au T8 (`-0,27 pt`, `p = 0,0013`) |
| **Interaction `(1-2-2-2-3 vs 1-2-2-3-3) × (Syst. vs v7.0)`** | **-0,46 pts** `[`-0,70`; `-0,22`]` *(p=0.0002)* | **-0,08 pts** `[`-0,33`; `+0,17`]` *(p=0.5180)* | **Interaction négative hautement significative en Édité (`-0,46 pt`, `p = 0,0002`)** |
| Interaction `(1-2-2-2-3 vs 1-2-2-3-3) × (Gravé pur vs v7.0)` | **-0,49 pts** `[`-0,73`; `-0,26`]` *(p=0.0001)* | **-0,20 pts** `[`-0,44`; `+0,03`]` *(p=0.0931)* | Même interaction négative en Édité (`-0,49 pt`, `p = 0,00005`) |
| Interaction `(1-2-2-2-3 vs 1-2-2-3-3) × (Gravé pur vs Syst.)` | **-0,03 pts** `[`-0,17`; `+0,11`]` *(p=0.6866)* | **-0,12 pts** `[`-0,27`; `+0,03`]` *(p=0.1162)* | Interaction nulle (`-0,03 pt`) |

**Zooms `CRN` ciblés sur sous-populations critiques (`B2`)** :
- `Gravé pur − Bleus actifs` sur les **`37` assises SANS Reptiles** : **`-0,22 pt [-0,36; -0,09]`** (Édité) / **`-0,41 pt [-0,69; -0,12]`** (T8) sur `1-2-2-3-3`, et **`-0,19 pt [-0,38; -0,01]`** (Édité) / **`-0,58 pt [-0,86; -0,31]`** (T8) sur `1-2-2-2-3` *(contre `0,00 pt` / `-0,04 pt` Édité sur les `160` assises AVEC Reptiles)*.
- `Charge syst.+Bleus − Témoin v7.0` sur les **`37` assises SANS Reptiles** : **`+0,33 pt [-0,42; +1,09]`** (Édité) / **`+0,83 pt [+0,14; +1,52]`** (T8) sur `1-2-2-3-3` *(aucune pénalité spécifique aux tables sans Reptiles)*.
- `1-2-2-2-3 − 1-2-2-3-3` sur les **`30` assises `4J + I`** : **`-0,30 pt [-0,96; +0,36]`** sous `Syst.+Bleus` et **`-0,34 pt [-1,01; +0,33]`** sous `Syst.+Gravé` *(contre `+0,70 pt [0,00; +1,40]` sous `Témoin v7.0`)*.

### 2.4 Dynamique du plateau en Volet 1 (Jeu Édité) et Volet 2 (8 tours complets)

| Indicateur (`B2`) | `1-2-2-3-3 · Témoin v7.0` | `1-2-2-3-3 · Syst.+Bleus` | `1-2-2-3-3 · Syst.+Gravé` | `1-2-2-2-3 · Témoin v7.0` | `1-2-2-2-3 · Syst.+Bleus` | `1-2-2-2-3 · Syst.+Gravé` |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **Parties avec `>= 1` Ratissage — Volet 1 / Volet 2** | **14,7%** / **20,3%** | **13,7%** / **16,8%** | **13,7%** / **17,0%** | **18,3%** / **20,1%** | **12,2%** / **16,7%** | **11,7%** / **16,6%** |
| Tour moyen du 1er Ratissage (sur 8t) | T3,27 | T3,14 | T3,20 | T3,17 | T3,06 | T3,12 |
| Entrées / Activations en Ratissage par partie (8t) | 0,24 / 1,02 | 0,20 / 0,87 | 0,19 / 0,86 | 0,24 / 1,06 | 0,19 / 0,86 | 0,19 / 0,84 |
| **Routes percées par partie — Volet 1 / Volet 2** | **1,91** / **1,96** | **2,05** / **2,22** | **2,06** / **2,24** | **1,88** / **1,95** | **1,99** / **2,17** | **2,03** / **2,19** |
| Parties avec `>= 1` Route (8t) / Sauts de pont routier | 85,3% / 1,10 | 88,5% / 1,07 | 89,3% / 1,05 | 84,0% / 1,09 | 88,3% / 1,03 | 88,3% / 1,03 |
| Activations totales de machines / partie (8t) | 20,64 | 18,80 | 18,61 | 20,95 | 18,75 | 18,54 |
| Frappes dans le vide / partie (8t) *(% tentatives)* | 2,38 *(13,0%)* | 2,30 *(14,0%)* | 2,25 *(13,8%)* | 2,34 *(12,6%)* | 2,26 *(13,7%)* | 2,19 *(13,5%)* |
| Coupes d'Abatteuse sur `0` arbre / Total frappes à blanc | 1,47 / 21,1% | 1,34 / 22,1% | 1,37 / 22,2% | 1,49 / 20,6% | 1,31 / 21,7% | 1,35 / 21,7% |
| Pièges d'accalmie posés / Sabotages révélés (8t) | 2,48 / 11,80 | 2,76 / 12,47 | 2,78 / 12,44 | 2,50 / 11,68 | 2,79 / 12,45 | 2,83 / 12,42 |
| Gestes physiques / Décisions sur 8 tours complets | 688,9 / 264,5 | 692,7 / 260,9 | 693,2 / 261,8 | 686,3 / 263,6 | 691,0 / 260,8 | 691,5 / 261,8 |

---

## 3. Question 4 — Santé du catalogue des `30` tuiles, du Dépôt de Sabotage et des recycleurs *en attente*

### 3.1 Dépôt de Sabotage et option Dépôt de `G13 Le Singe-Capucin`

| Indicateur (`B2`) | `1-2-2-3-3 · Témoin v7.0` | `1-2-2-3-3 · Syst.+Bleus` | `1-2-2-3-3 · Syst.+Gravé` | `1-2-2-2-3 · Témoin v7.0` | `1-2-2-2-3 · Syst.+Bleus` | `1-2-2-2-3 · Syst.+Gravé` |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **Activations du Dépôt — Volet 1 (Édité)** *(max `2,90`)* | **2,63** *(90,8%)* | **2,87** *(99,0%)* | **2,84** *(98,0%)* | **2,65** *(91,4%)* | **2,87** *(99,0%)* | **2,84** *(98,0%)* |
| **Activations du Dépôt — Volet 2 (Tour 8)** *(max `2,90`)* | **2,78** *(95,8%)* | **2,88** *(99,5%)* | **2,88** *(99,5%)* | **2,73** *(94,3%)* | **2,88** *(99,4%)* | **2,88** *(99,4%)* |
| ↳ Volet 1 par taille `3J (max 2) / 4J / 5J / 6J (max 3)` | 1,95 / 2,60 / 2,68 / 2,83 | 2,00 / 2,96 / 2,94 / 3,00 | 2,00 / 2,96 / 2,92 / 2,95 | 1,95 / 2,60 / 2,69 / 2,87 | 2,00 / 2,93 / 2,96 / 3,00 | 2,00 / 2,91 / 2,93 / 2,97 |
| `G13 Le Singe-Capucin` — Activations Volet 1 / Volet 2 | 3,45 / **5,60** | 3,88 / **5,85** | 3,84 / **5,83** | 3,66 / **5,58** | 3,77 / **5,90** | 3,73 / **5,88** |
| `G13` choix `PARCEL` vs `DEPOT` *(quand Dépôt non vide)* | `PARCEL` **99,9%** *(n=1336)* | `PARCEL` **99,8%** *(n=1043)* | `PARCEL` **99,8%** *(n=1043)* | `PARCEL` **99,9%** *(n=1418)* | `PARCEL` **99,9%** *(n=1042)* | `PARCEL` **99,9%** *(n=1053)* |

- **Diagnostic du Dépôt et de `G13`** : sous *Charge systématique*, le Dépôt de Sabotage tourne à **saturation quasi totale dès le Jeu Édité (`2,87 / 2,90 = 99,0 %`, soit `2,00/2` à `3J`, `2,96/3` à `4J` et `3,00/3` à `6J`)** ! C'est précisément pour cette double raison que l'option `DEPOT` de `G13 Le Singe-Capucin` reste inutilisée (`0,1–0,2 %`) : d'une part, dans `~72 %` des déclenchements de `G13`, le Dépôt est **déjà intégralement vidé par les Défenseurs** ; d'autre part, lorsqu'il reste un Sabotage au Dépôt (Tours 1–2), `G13` s'active en Étape `4.2` (`Insecte`) ou `5` (`Piégeage`) une fois les attaques du tour connues, où poser immédiatement `+1` Insecte de parade sur `M/I` surclasse un dépôt partiel `1/2` différé au tour suivant.

### 3.2 Comportement de `R8 La Boiúna` sous *Charge systématique*
- **Fréquence d'activation au sommet du catalogue** : `R8 La Boiúna` demeure la tuile la plus sollicitée du jeu avec **`6,59` à `6,92` activations par partie présente en Volet 1 (`7,78` à `8,16` sur 8 tours)**.
- **Rôle de sa Loi passive (`Assaut → Charge` sur `rang ±1`)** : sous *Charge systématique + Bleus*, `R8` **conserve 100 % de son pouvoir de bouclier anti-Rouges** (les `7,9` Rouges accumulés sur les tables avec Reptiles restent ignorés au Seuil sur `3` rangs adjacents !), mais gagne une contrepartie saine : une machine qui frappe sur ses rangs sans être Étouffée s'échauffe désormais d'`+1` Rouge même si elle est parée. Lorsqu'elle est défendue, sa branche `ALTERER` est choisie à `100 %` (`n ≈ 1 980`/variante) dès qu'une mobile non altérée existe (l'option `SEMER_ECAILLE` ne servant que de repli automatique lorsque toutes les mobiles actives sont déjà altérées).

### 3.3 Les 4 tuiles recyclant les Défenseurs couchés *en attente* (`G4, G7, G11, M4`)

Avec le passage de la Repousse en pose payante de `2` Défenseurs couchés *en attente* (`WAITING`) en plus des constructions et du Dépôt, les 4 recycleurs du panel tournent à plein régime :

| Tuile | Nom | Rappel `v7.0` arrêté | Volet 1 `12233·v7.0` *(dont `WAITING`)* | Volet 1 `12233·Syst.+Bleus` *(dont `WAITING`)* | Volet 2 T8 `12233·Syst.+Bleus` *(dont `WAITING`)* | Part `WAITING` parmi les relèves |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: |
| `G4` | L’Ara rouge | 2,02 | **2,28** *(0,48 w)* | **2,34** *(0,42 w)* | **2,86** *(0,55 w)* | **54,0 %** |
| `G7` | Le Tapir | 1,80 | **2,69** *(1,22 w)* | **2,84** *(1,41 w)* | **3,47** *(1,72 w)* | **49,5 %** |
| `G11` | Le Martin-pêcheur | 2,04 | **2,09** *(1,44 w)* | **2,27** *(1,55 w)* | **3,40** *(2,28 w)* | **73,9 %** |
| `M4` | Le Rucher des Mélipones | 2,78 | **2,89** *(0,83 w)* | **3,08** *(0,98 w)* | **4,67** *(1,77 w)* | **42,9 %** |

- **`G7 Le Tapir`** bondit de `1,80` (`v7.0`) à **`2,84` activations en Volet 1 (`+58 %`) et `3,47` sur 8 tours**, puisant **`49,5 %` de ses gardes-Routes directement dans la zone *en attente*** (`1,41` pion `WAITING` remis debout sur Route par partie présente dès le Jeu Édité !).
- **`G11 Le Martin-pêcheur`** (`2,27` Édité / `3,40` T8) puise **`73,9 %`** de ses projections dans la zone *en attente* (`1,55` Oiseau/Chamane `WAITING` relancé debout par partie présente).
- **`M4 Le Rucher des Mélipones`** (`3,08` Édité / `4,67` T8) partage harmonieusement ses relèves entre *en attente* (**`42,9 %`**) et rêveurs couchés sur Rêve (**`57,1 %`**, dont le glissement bonus du Chant).
- **`G4 L'Ara rouge`** (`2,34` Édité / `2,86` T8) choisit `REDRESSER` un autre Gardien plus souvent sous *Charge systématique* (`72,2 %` vs `64,2 %` sous témoin `v7.0`), et lorsqu'il relève un Défenseur, **`54,0 %`** proviennent de la zone *en attente*.

### 3.4 Nids `M1..M5`, Gardiens `G2, G3, G12, G14` & Annexe complète des `30` tuiles (Volet 1 / Volet 2)

Activations moyennes par partie où la frontière est présente (`64` assises sur `197` par tuile, bot `B2`), exprimées sous la forme **`Volet 1 (Édité) / Volet 2 (8 tours)`** :

| Slot | Tuile | Rappel `v7.0` arrêté | `1-2-2-3-3 · Témoin v7.0` | `1-2-2-3-3 · Syst.+Bleus` | `1-2-2-3-3 · Syst.+Gravé` | `1-2-2-2-3 · Témoin v7.0` | `1-2-2-2-3 · Syst.+Bleus` | `1-2-2-2-3 · Syst.+Gravé` |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `G1` | Le Jaguar | 1,69 | 1,67 / **2,15** | 0,98 / **1,46** | 0,95 / **1,41** | 2,06 / **2,44** | 1,03 / **1,57** | 0,97 / **1,47** |
| `G2` | L’Anaconda vert | 0,52 | 0,67 / **0,97** | 0,72 / **0,96** | 0,61 / **0,89** | 0,62 / **0,95** | 0,64 / **0,91** | 0,55 / **0,84** |
| `G3` | L’Atèle | 0,42 | 0,67 / **0,85** | 0,58 / **0,84** | 0,62 / **0,87** | 0,88 / **0,82** | 0,64 / **0,76** | 0,66 / **0,74** |
| `G4` | L’Ara rouge | 2,02 | 2,28 / **3,00** | 2,34 / **2,86** | 2,67 / **2,89** | 2,52 / **2,98** | 2,50 / **2,85** | 2,66 / **2,94** |
| `G5` | L’Iguane vert | 4,19 | 4,09 / **5,41** | 3,97 / **5,22** | 3,91 / **5,20** | 4,12 / **5,38** | 3,86 / **5,17** | 3,86 / **5,13** |
| `G6` | Le Toucan toco | 1,70 | 1,83 / **2,39** | 1,77 / **2,00** | 1,23 / **1,65** | 1,97 / **2,46** | 1,67 / **1,99** | 1,23 / **1,69** |
| `G7` | Le Tapir | 1,80 | 2,69 / **3,42** | 2,84 / **3,47** | 2,84 / **3,58** | 2,77 / **3,34** | 2,73 / **3,38** | 2,83 / **3,52** |
| `G8` | Le Boto | 2,80 | 2,86 / **4,69** | 2,64 / **4,30** | 3,23 / **4,77** | 2,84 / **4,73** | 2,70 / **4,35** | 3,22 / **4,86** |
| `G9` | Le Caïman noir | 2,95 | 2,84 / **4,42** | 3,09 / **4,36** | 2,59 / **3,96** | 2,78 / **4,45** | 3,06 / **4,37** | 2,59 / **3,98** |
| `G10` | Le Serpent Corail | 3,30 | 3,80 / **5,50** | 3,83 / **5,59** | 3,89 / **5,65** | 3,91 / **5,50** | 3,67 / **5,62** | 3,77 / **5,67** |
| `G11` | Le Martin-pêcheur | 2,04 | 2,09 / **3,31** | 2,27 / **3,40** | 2,33 / **3,37** | 2,23 / **3,31** | 2,28 / **3,46** | 2,28 / **3,46** |
| `G12` | L’Ibijau | 1,31 | 1,27 / **2,08** | 1,36 / **2,16** | 1,38 / **2,18** | 1,36 / **2,11** | 1,30 / **2,16** | 1,30 / **2,20** |
| `G13` | Le Singe-Capucin | 3,13 | 3,45 / **5,60** | 3,88 / **5,85** | 3,84 / **5,83** | 3,66 / **5,58** | 3,77 / **5,90** | 3,73 / **5,88** |
| `G14` | Le Téju | 3,01 | 2,88 / **3,85** | 2,91 / **4,05** | 3,00 / **4,02** | 2,83 / **3,85** | 3,03 / **4,07** | 3,03 / **4,08** |
| `G15` | Le Colibri | 1,32 | 1,56 / **2,55** | 1,53 / **2,60** | 1,52 / **2,57** | 1,66 / **2,49** | 1,66 / **2,71** | 1,59 / **2,63** |
| `R1` | La Liane des Esprits | 1,80 | 1,83 / **3,00** | 2,25 / **3,38** | 2,23 / **3,39** | 1,81 / **3,10** | 2,34 / **3,43** | 2,33 / **3,47** |
| `R2` | Les Contreforts de la Samaúma | 2,45 | 2,67 / **4,84** | 2,95 / **5,38** | 3,02 / **5,47** | 2,72 / **4,78** | 2,92 / **5,44** | 2,98 / **5,55** |
| `R3` | La Vision du Chamane-Jaguar | 1,95 | 2,08 / **3,03** | 2,38 / **3,07** | 2,41 / **3,10** | 2,16 / **3,00** | 2,34 / **3,10** | 2,42 / **3,12** |
| `R4` | La Pirogue-Anaconda des ancêtres | 1,97 | 2,34 / **4,13** | 2,58 / **4,59** | 2,47 / **4,53** | 2,36 / **4,20** | 2,58 / **4,62** | 2,50 / **4,54** |
| `R5` | Le Ciel à deux eaux | 2,16 | 2,42 / **4,19** | 2,84 / **4,63** | 2,98 / **4,67** | 2,56 / **4,13** | 2,67 / **4,61** | 2,77 / **4,63** |
| `R6` | Le Rite de la Tucandeira | 1,65 | 1,83 / **3,03** | 2,38 / **3,32** | 2,55 / **3,33** | 1,84 / **2,97** | 2,30 / **3,34** | 2,33 / **3,32** |
| `R7` | Le Curupira | 4,12 | 4,94 / **6,27** | 5,61 / **6,35** | 5,52 / **6,29** | 5,05 / **6,25** | 5,48 / **6,37** | 5,47 / **6,31** |
| `R8` | La Boiúna | 4,72 | 6,84 / **8,10** | 6,81 / **7,98** | 6,77 / **7,88** | 6,92 / **8,16** | 6,59 / **7,88** | 6,69 / **7,78** |
| `R9` | La Matinta Pereira | 3,21 | 3,38 / **4,67** | 3,58 / **4,73** | 3,70 / **4,77** | 3,38 / **4,75** | 3,59 / **4,80** | 3,64 / **4,82** |
| `R10` | La Rivière des lucioles | 2,81 | 3,00 / **4,87** | 3,30 / **5,23** | 3,47 / **5,29** | 2,97 / **4,79** | 3,17 / **5,22** | 3,19 / **5,29** |
| `M1` | La Castanheira | 2,22 | 2,39 / **4,22** | 2,64 / **4,19** | 2,56 / **4,13** | 2,48 / **4,16** | 2,52 / **4,21** | 2,45 / **4,13** |
| `M2` | L’Entonnoir des Fourmis-lions | 3,91 | 4,20 / **6,45** | 4,52 / **6,72** | 4,64 / **6,73** | 4,20 / **6,37** | 4,50 / **6,72** | 4,50 / **6,72** |
| `M3` | Le Bivouac des Légionnaires | 2,30 | 2,56 / **5,18** | 2,98 / **5,46** | 2,97 / **5,44** | 2,73 / **5,19** | 2,95 / **5,45** | 2,97 / **5,44** |
| `M4` | Le Rucher des Mélipones | 2,78 | 2,89 / **4,65** | 3,08 / **4,67** | 3,08 / **4,67** | 2,83 / **4,70** | 2,94 / **4,75** | 2,89 / **4,74** |
| `M5` | La Souche-lanterne | 2,27 | 2,55 / **4,37** | 2,80 / **4,42** | 2,78 / **4,43** | 2,48 / **4,31** | 2,70 / **4,50** | 2,61 / **4,43** |

- **Les 5 Nids `M1..M5` progressent déjà en Volet 1 (`+10 %` à `+30 %` vs `v7.0` arrêté : `M1 2,64`, `M2 4,52`, `M3 2,98`, `M4 3,08`, `M5 2,80` sur `1-2-2-3-3 · Syst.+Bleus`) et atteignent `4,19` à `6,72` activations sur 8 tours**.
- **`G2 L'Anaconda vert` (`0,52 → 0,72` Édité / `0,96` T8)** et **`G3 L'Atèle` (`0,42 → 0,58–0,67` Édité / `0,84` T8)** progressent de `+40 %` à `+95 %` par rapport à la `v7.0` grâce à l'attaque bonus `max(2d6)`, tout en restant les deux Gardiens les plus spécialisés (liés à l'icône `Piégeage`), tandis que **`G12 L'Ibijau` (`1,36` Édité / `2,16` T8)** et **`G14 Le Téju` (`2,91` Édité / `4,05` T8)** sont pleinement actifs.

---

## 4. Question 5 — Ergonomie physique, dette mémoire (`0`) et Rasoir d'Ockham (`> 90 %`)

1. **Volume de manipulations physiques maîtrisé (`479,4` à `484,4` gestes/partie en Jeu Édité, cible `< 537` VALIDÉE)** : sur les 6 variantes, une partie éditée requiert **`479` à `484` manipulations physiques** pour `181` à `186` décisions (`~2,61` à `2,66` gestes/décision, `686` à `693` gestes sur 8 tours complets). Malgré les `+2,5` jetons Rouges générés et leur conversion en Bleus sous *Charge systématique*, l'allègement du nombre d'activations machines (`20,6 → 18,8`) maintient le volume total de manipulations quasi identique au témoin (`483,2` vs `481,2`).
2. **Zéro dette mémoire absolue (`mem_debt == 0`)** : confirmée sur **`49 644 / 49 644` parties en Volet 1** et **`49 644 / 49 644` parties en Volet 2** (`99 288` lectures d'horizon, y compris sur les pions orphelins `1/2`, les collisions de pose simultanée sur Rêve rappelé et l'injection du `+1` Rouge avant icône d'horloge).
3. **Audit du Rasoir d'Ockham (`11` dilemmes `> 90 %` tous bots / `13` sous `B2`, cible `< 19` VALIDÉE)** :
   - **Rééquilibrage remarquable des vrais choix du Cœur et des Gardiens** : `sabotage_cible_3_2` atteint un équilibre `50/50` idéal (`55,0 % REFROIDIR_ROUGE` / `45,0 % RECULER_MOBILE` sous *Charge systématique*), `oiseau_de_min_vs_max` est à `55,8 % / 44,2 %`, `mammifere_duel_2` à `62,4 % / 37,6 %`, `oiseau_vigie_2` à `56,7 %`, `chaman_2_1` à `69,7 % Tambour / 30,3 % Chant`, `G4_CHOOSE_MODE` à `72,2 %`, `G6_COOL_OR_BACK` à `86,0 % Refroidir / 14,0 % Reculer`, `G15_PICK_SRC` à `66,7 %` et `G12_MOVE_TO_DISCARDED` à `63,7 %` d'utilisation.
   - **Décomposition des `13` items `> 90 %` sous `B2`** :
     * **`9` ne sont pas de faux embranchements mais de simples permissions `« vous pouvez »` (`PASSER` vs appliquer le bonus)** où appliquer l'effet bénéfique l'emporte naturellement (`G1_CROC_RAY`, `G3_MOVE_DEF`, `G7_GUARD_ROUTE`, `G7_DUEL_MOVE`, `G11_PICK_DEF` `96 %`, `M1_FLIP_DUEL`, `M3_MOVE_NID`, `M4_RELEVER_DEF`, `R6_DISCARD_ETOUFFE`).
     * **`1` choix évident du Cœur** : `oiseau_choix_jeton_1_1` (`100 %` garder Sabotage/Écaille face à une Machine — intentionnel, donne tout le sel de la pioche de l'Oiseau).
     * **`3` vraies asymétries de branches sur tuiles** à connaître éditorialement : **`G13_DEPOT_OR_PARCEL`** (`99,8 % PARCEL`, le Dépôt étant déjà vidé à `99 %` par les Défenseurs), **`R8_ECAILLE_OR_ALTER`** (`100 % ALTERER` dès qu'une mobile non altérée existe, `SEMER_ECAILLE` n'agissant qu'en repli), et **`R4_POUSSEE_OR_REMONTEE`** (`100 % POUSSEE` sur les rares cas `n ≈ 68` où les deux branches coexistent).

---

## 5. Sélection de `15` traces remarquables validées (`human_trace_1.0`)

Fichier validé aller-retour : `docs/traces/traces_campagne_v7_2_double_horizon.jsonl` (**`15` trajectoires complètes 8 tours, `1086` décisions exportées**, directement ouvrables hors-ligne via *Importer JSONL* dans `docs/human_logger.html`).

| # | Catégorie éditoriale | Bot | Variante | Assise (`rep_id`) | Clôture Volet 1 (Édité) | Issue Volet 2 (Tour 8) | Bascule `T8 - Éd.` | Rappels `Éd.→T8` *(Arb.)* | `R/B` `Éd.→T8` |
| :---: | :--- | :---: | :--- | :--- | :--- | :--- | :---: | :---: | :---: |
| 1 | `sextuple_crn_1_p5_12233__charge_v7_0` | `B2` | `P5_12233__CHARGE_V7_0` | `N4-MRIO` (`r437`) | `TOUR_8_ATTEINT` T8 (25 arb., 56,8%) | 25 arb. (56,8%) | **+0 arb.** (+0,0 pts) | 2→2 *(4→4)* | 7/2 → 7/2 |
| 2 | `sextuple_crn_2_p5_12233__charge_systematic` | `B2` | `P5_12233__CHARGE_SYSTEMATIC` | `N4-MRIO` (`r437`) | `REVEIL_GARDIENS` T6 (26 arb., 59,1%) | 30 arb. (68,2%) | **+4 arb.** (+9,1 pts) | 1→4 *(1→6)* | 6/3 → 7/4 |
| 3 | `sextuple_crn_3_p5_12233__charge_systematic_pure_engraved` | `B2` | `P5_12233__CHARGE_SYSTEMATIC_PURE_ENGRAVED` | `N4-MRIO` (`r437`) | `REVEIL_GARDIENS` T6 (26 arb., 59,1%) | 30 arb. (68,2%) | **+4 arb.** (+9,1 pts) | 1→4 *(1→6)* | 6/3 → 7/4 |
| 4 | `sextuple_crn_4_p5_12223__charge_v7_0` | `B2` | `P5_12223__CHARGE_V7_0` | `N4-MRIO` (`r437`) | `TOUR_8_ATTEINT` T8 (25 arb., 62,5%) | 25 arb. (62,5%) | **+0 arb.** (+0,0 pts) | 3→3 *(4→4)* | 6/1 → 6/1 |
| 5 | `sextuple_crn_5_p5_12223__charge_systematic` | `B2` | `P5_12223__CHARGE_SYSTEMATIC` | `N4-MRIO` (`r437`) | `TOUR_8_ATTEINT` T8 (27 arb., 67,5%) | 27 arb. (67,5%) | **+0 arb.** (+0,0 pts) | 4→4 *(5→5)* | 7/3 → 7/3 |
| 6 | `sextuple_crn_6_p5_12223__charge_systematic_pure_engraved` | `B2` | `P5_12223__CHARGE_SYSTEMATIC_PURE_ENGRAVED` | `N4-MRIO` (`r437`) | `TOUR_8_ATTEINT` T8 (27 arb., 67,5%) | 27 arb. (67,5%) | **+0 arb.** (+0,0 pts) | 4→4 *(5→5)* | 7/3 → 7/3 |
| 7 | `repousse_payante_decisive_sous_paravent` | `B2` | `P5_12233__CHARGE_SYSTEMATIC` | `N6-HEIRMO` (`r209`) | `REVEIL_GARDIENS` T7 (48 arb., 72,7%) | 51 arb. (77,3%) | **+3 arb.** (+4,5 pts) | 4→8 *(7→10)* | 8/2 → 8/4 |
| 8 | `bascule_gain_repousse_post_cloture_record` | `B2` | `P5_12233__CHARGE_SYSTEMATIC` | `N3-EMI` (`r121`) | `REVEIL_GARDIENS` T5 (21 arb., 63,6%) | 29 arb. (87,9%) | **+8 arb.** (+24,2 pts) | 0→4 *(0→8)* | 3/3 → 0/6 |
| 9 | `charge_systematique_erosion_acte2_record` | `B2` | `P5_12233__CHARGE_SYSTEMATIC` | `N4-HRMO` (`r201`) | `REVE_RANG_1` T5 (36 arb., 81,8%) | 29 arb. (65,9%) | **-7 arb.** (-15,9 pts) | 2→4 *(4→4)* | 5/2 → 6/4 |
| 10 | `zoom_sans_reptiles_depot_plein_regime` | `B2` | `P5_12233__CHARGE_SYSTEMATIC` | `N4-HMOI` (`r240`) | `REVEIL_GARDIENS` T7 (33 arb., 75,0%) | 34 arb. (77,3%) | **+1 arb.** (+2,3 pts) | 1→2 *(2→3)* | 7/7 → 7/9 |
| 11 | `zoom_avec_reptiles_synergie_bleus_boiuna` | `B2` | `P5_12233__CHARGE_SYSTEMATIC` | `N4-HERI` (`r121`) | `REVEIL_GARDIENS` T5 (26 arb., 59,1%) | 30 arb. (68,2%) | **+4 arb.** (+9,1 pts) | 0→2 *(0→4)* | 11/7 → 7/11 |
| 12 | `duo_4j_insectes_12233_charge_sys` | `B2` | `P5_12233__CHARGE_SYSTEMATIC` | `N4-HMIO` (`r254`) | `REVEIL_GARDIENS` T7 (27 arb., 61,4%) | 30 arb. (68,2%) | **+3 arb.** (+6,8 pts) | 1→3 *(2→6)* | 4/3 → 3/4 |
| 13 | `duo_4j_insectes_12223_charge_sys` | `B2` | `P5_12223__CHARGE_SYSTEMATIC` | `N4-HMIO` (`r254`) | `TOUR_8_ATTEINT` T8 (33 arb., 82,5%) | 33 arb. (82,5%) | **+0 arb.** (+0,0 pts) | 5→5 *(7→7)* | 4/5 → 4/5 |
| 14 | `duo_crn_b2_temoin_face_a_b3` | `B2` | `P5_12233__CHARGE_SYSTEMATIC` | `N4-EMIO` (`r370`) | `REVE_RANG_1` T6 (35 arb., 79,5%) | 36 arb. (81,8%) | **+1 arb.** (+2,3 pts) | 0→1 *(0→1)* | 3/3 → 1/5 |
| 15 | `duo_crn_b3_maitrise_acte1_sans_temporisation` | `B3` | `P5_12233__CHARGE_SYSTEMATIC` | `N4-EMIO` (`r370`) | `REVEIL_GARDIENS` T5 (37 arb., 84,1%) | 40 arb. (90,9%) | **+3 arb.** (+6,8 pts) | 0→2 *(0→3)* | 3/1 → 0/4 |
