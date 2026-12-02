# Rapport de Synthèse Factuel et Chiffré — Campagne `v7.3` (`campagne_v7_3_double_horizon`)

- **Socle évalué** : `RULES_PRESET_V7_3` sur les **`197 / 197` assises canoniques** (`3J` à `6J`), catalogue des `30` tuiles `v7.0` intact, *La fumée du cigare* (`PROFIL_A_V7`), châssis `P5_12233` (`1-2-2-3-3`, `11 × N`), `MAX_2D6`, rappel payant `PAID_2DEF`, `CHARGE_SYSTEMATIC` (jetons bleus actifs), jeton spécial ***Le Patron*** dès le Tour 1, fins anticipées déverrouillées `T1–T7` (*Sommeil du Patron* `1–2` / `1–2–3–4` fermé si `≥ 1` Rêve en *Repousse* ; *Éveil de la Forêt* à `≥ a + 1` Gardiens en *Repousse* + `0` percée) et **mode continuation sans biais jusqu'au Tour 8** (`continue_after_early_victory = true`).
- **Artefacts canoniques consolidés** :
  - Manifeste calibré haute densité : [`campaigns/manifests/campagne_v7_3_double_horizon.json`](../../campaigns/manifests/campagne_v7_3_double_horizon.json)
  - Digest intégral (`283 Ko`) : [`data/digests/digest_campagne_v7_3_double_horizon.json`](../../data/digests/digest_campagne_v7_3_double_horizon.json)
  - Digest exécutif Studio (`31,5 Ko < 35 Ko`) : [`docs/digests/digest_campagne_v7_3_double_horizon.json`](../digests/digest_campagne_v7_3_double_horizon.json)
  - Rapport automatique complet : [`docs/rapports/rapport_campagne_v7_3_double_horizon.md`](rapport_campagne_v7_3_double_horizon.md)
  - Replays remarquables (`18` parties, `1 289` décisions) : [`docs/traces/traces_campagne_v7_3_double_horizon.jsonl`](../traces/traces_campagne_v7_3_double_horizon.jsonl)
- **Artefacts isolés des sondes diagnostiques secondaires** :
  - Script reproductible : [`scripts/run_v7_3_diagnostic_probes.py`](../../scripts/run_v7_3_diagnostic_probes.py)
  - Données brutes d'ablation & hors-échantillon : [`data/probes_v7_3/sonde_ablation_v7_3.json`](../../data/probes_v7_3/sonde_ablation_v7_3.json)
  - Rapport dédié des sondes : [`docs/rapports/sonde_ablation_v7_3.md`](sonde_ablation_v7_3.md)

---

## 0. Confirmation de l'audit pré-vol (`T_exploit` sous `PAID_2DEF` / `RULES_PRESET_V7_3`)

L'audit pré-vol du moteur (`engine/state.py`, `engine/core_engine.py`, `engine/telemetry.py`) confirme sans aucune retouche requise le respect strict de l'invariant :

1. **Zéro Repousse gratuite au ménage ni en fin de partie** : `RULES_PRESET_V7_3` force `repousse_mode = "PAID_2DEF"` (`engine/state.py:822`), ce qui désactive intégralement l'étape `6.1` (`engine/core_engine.py:2562, 3614`). L'unique chemin inscrivant une tuile dans `_Mem.ROOTED_TILES` (`LISIERE_ROOTED`) est `_begin_single_recall_3_1` (`engine/core_engine.py:3704`), exécuté à l'étape `3.1` uniquement lorsque **2 Défenseurs** ont été physiquement payés sur la frontière de la tuile construite.
2. **Exactitude de la photographie `Arbres(T_exploit)`** : dans le modèle physique du moteur (`INV-12`), les tuiles retournées en `LISIERE_ROOTED` à l'étape `3.1` convertissent leurs souches survivantes (`[1]`, `[2]`, `[1+1]`) au moment du décompte final `5.3` via `list_rooted_tiles()`. En mode continuation (`_resolve_step_5_3_end_or_continue`, `engine/core_engine.py:2020-2062`), le moteur clone l'état (`snap_st = state.clone()`) afin d'appliquer uniquement ces tuiles **déjà payées 2 Défenseurs et physiquement en `LISIERE_ROOTED` avant la fin de `T_exploit`**, sans muter le plateau qui poursuit vers `T8`.
3. **Zéro Repousse virtuelle sur les tuiles actives** : toute tuile encore construite/active (`LISIERE_CONSTRUCTED` — notamment 100 % des 2 ou 4 Rêves lors d'un *Sommeil du Patron* où `count_rooted_reves() == 0`, ainsi que tout Gardien en piste ou Nid en forêt) a `_buf[_Mem.ROOTED_TILES + idx] == 0` et reçoit **strictement `0` arbre**. La parité bit-à-bit `Arbres(T_exploit, continue=True) == Arbres(T_exploit, continue=False)` est certifiée.

---

## 1. Configuration matérielle, étalonnage multi-cœur et volumétrie simulée

### 1.1 Ressources VM Amazon et débit mesuré à chaud
- **Matériel détecté** : instance AWS EC2 **Graviton3 (`ARM Neoverse-V1`, `aarch64`, `8` cœurs physiques dédiés sans SMT, `32 MiB` de cache L3, `15 GiB` RAM, `25 GiB` disque libres)** sous Ubuntu Linux, `PyPy 3.11.17` (`JIT 8.0.1` natif `aarch64`) et `uv 0.13.10` (`0,00 €` Cloud externe, `0,00 €` API LLM).
- **Étalonnage empirique à chaud (`8` workers PyPy)** :
  - Lots `B0 + B1 + B2 + B2_OPEN` (double horizon + audit Ockham) : **`26,7 parties/s`** (`53,4 lectures d'horizon/s`, utilisation CPU `98,6 %`).
  - Tir mixte complet incluant `B3` IS-MCTS (`985` unités ordonnées en LPT plaçant les `197` unités `B3` en tête, `0` traîne de fin de lot, ~31 % de RAM utilisée) : **`16,2 parties/s`** (`32,4 lectures d'horizon/s`), soit **`3 061,51 s` (`51 min 01 s`)** pour la campagne principale.

### 1.2 Volumétrie mise à l'échelle (`×3` vs base, `×6` par assise vs `v7.2`) et précision statistique
- **Campagne canonique `campagne_v7_3_double_horizon`** : **`49 644` parties complètes = `99 288` lectures d'horizon** (`985 / 985` unités terminées, `0` échec, `197 / 197` assises couvertes, `15 334 == 15 334` parties anticipées poursuivies sans écart, `mem_debt == 0`) :
  - **`60` graines/assise** (`PPCM(3, 4, 5, 6) = 60`, garantissant un équilibrage exact du premier joueur sur les 4 tailles de table) pour `B0`, `B1`, `B2` et `B2_OPEN` (`11 820` parties par bot, soit **6,0× la densité par assise de la `v7.2`**).
  - **`12` graines/assise** (`PPCM(3, 4, 6) = 12`) pour `B3` IS-MCTS (`2 364` paires `CRN` appariées graine à graine avec `B2`, soit **6,0× la densité `B3` parvariante de la `v7.2`**).
- **Sondes diagnostiques isolées (`data/probes_v7_3/`)** : **`6 126` parties complètes = `12 252` lectures d'horizon** supplémentaires en `618,2 s` (`5 910` parties d'ablation `CRN` en 5 bras sur les 197 assises + `216` parties hors-échantillon `B3 vs B2`).
- **Total général simulé** : **`55 770` parties complètes = `111 540` lectures d'horizon**.
- **Demi-largeurs d'`IC95` obtenues sur le bot coopératif muet de référence `B2`** :
  - Global `B2` (`11 820` parties) : **`±0,17 pt`** sur le taux de survie ;
  - Par assise individuelle (`n = 60` parties `B2`/assise) : **`±2,40 pts`** (contre `±5,89 pts` en `v7.2`) ;
  - Sous-famille `18` assises `a = 1` (`1 080` parties `B2`) : **`±0,57 pt`** (borne supérieure à 95 % `< 0,35 %` sur un événement quasi nul) ;
  - Sous-famille `30` assises `4J + I` (`1 800` parties `B2`) : **`±0,44 pt`** ;
  - Contrefactuel apparié `Arbres(T_exploit) - Arbres(T8)` (`7 106` paires `B2`) : **`±0,12 arbre`** (`[-2,32 ; -2,07]`) ;
  - Écart planificateur apparié `B3 - B2` (`2 364` paires `CRN`) : **`±0,37 pt`** (`[+3,89 ; +4,63]`).

---

## 2. Réponses chiffrées aux 5 questions éditoriales

### Question 1 — Rareté et calendrier naturel des fins anticipées (sans verrou calendaire)

#### A. Répartition officielle des victoires face à la `v7.2` (`1-2-2-3-3 · Charge syst. + Bleus`)

| Profil / Référence (`197` assises) | Parties | Survie (Édité) | `CVaR_20%` | Durée moy. | **Tour 8** | **Sommeil du Patron** | **Éveil de la Forêt** | Fins au **Tour 5** |
| :--- | ---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| *Rappel `v7.2` (`B2`, verrou Acte 2)* | *1 970* | *76,20 %* | *65,87 %* | *5,58 t* | ***8,58 %*** | *48,98 %* | *42,44 %* | ***65,53 %*** |
| **`v7.3` — `B2` (coopération muette)** | **11 820** | **76,09 %** | **63,04 %** | **6,79 t** | **39,88 %** | **47,63 %** | **12,49 %** | **11,79 %** |
| `v7.3` — `B2_OPEN` (paravents ouverts) | 11 820 | 76,90 % | 63,70 % | 7,02 t | **50,83 %** | 38,54 % | 10,63 % | 7,89 % |
| `v7.3` — `B3` (planificateur IS-MCTS) | 2 364 | 80,35 % | 68,40 % | 6,67 t | **41,71 %** | 50,76 % | 7,53 % | 12,18 % |
| `v7.3` — `B1` (tactique locale) | 11 820 | 60,85 % | 44,10 % | 7,91 t | **94,81 %** | 5,15 % | 0,03 % | 1,28 % |
| `v7.3` — `B0` (sans concertation) | 11 820 | 51,89 % | 29,10 % | 7,93 t | **96,40 %** | 3,02 % | 0,58 % | 0,68 % |

- **Bascule radicale attendue** : les fins anticipées reculent de **`91,42 %`** en `v7.2` à **`60,12 %`** sous `B2` (`49,17 %` à paravents ouverts et `58,29 %` sous `B3`), rendant au **Tour 8 (`39,88 %`, ×4,6 vs `v7.2`)** son statut de conclusion majeure et portant la durée moyenne de `5,58` à **`6,79` tours**. L'entonnoir artificiel du Tour 5 s'effondre de **`65,53 %` à `11,79 %`**.
- **Sélectivité organique de l'*Éveil de la Forêt* (`12,49 %`)** : exiger `≥ a + 1` Gardiens *en Repousse* (coût complet de construction + rappel = `4` Défenseurs par Gardien) en fait un exploit ciblé des petites tables (`28,08 %` à `3J`) et des tables sans ou à un seul Peuple onirique (`20,71 %` à `0` Onirique, `19,22 %` à `1` Onirique, `20,83 %` sur `a = 1`).

#### B. Calendrier tour par tour (`T1` à `T8`) et audit des fuites en Acte 1 (`T1–T4`)

| Périmètre (`B2`) | `T1` | `T2` | `T3` | `T4` | **Total Acte 1** | `T5` | `T6` | `T7` | **Tour 8** |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **Sommeil du Patron (`11 820` p.)** | 0,00 % | 0,01 % *(1)* | 1,51 % *(179)* | 4,23 % *(500)* | **5,75 %** | 11,35 % | 16,13 % | 14,41 % | — |
| **Éveil de la Forêt (`11 820` p.)** | 0,00 % | 0,00 % | 0,00 % | 0,02 % *(2)* | **0,02 %** | 0,44 % | 2,82 % | 9,21 % | — |
| **Toutes fins (`11 820` p.)** | **0,00 %** | **0,01 %** | **1,51 %** | **4,25 %** | **5,77 %** | **11,79 %** | **18,94 %** | **23,62 %** | **39,88 %** |
| Zoom **`18` assises `a = 1`** (`1 080` p.) — *Éveil* | 0,00 % | 0,00 % | 0,00 % | **0,09 % *(1)*** | **0,09 %** | 1,67 % | 6,85 % | 12,22 % | *(44,63 % T8)* |
| Zoom **`3J`** (`1 200` p.) — *Sommeil + Éveil* | 0,00 % | 0,00 % | 0,00 % | 0,33 % | **0,33 %** | 6,17 % | 17,83 % | 22,75 % | **52,92 %** |
| Zoom **`4J`** (`2 700` p.) — *Sommeil + Éveil* | 0,00 % | 0,00 % | 0,22 % | 1,56 % | **1,78 %** | 6,41 % | 12,93 % | 23,67 % | **55,22 %** |
| Zoom **`5J`** (`4 320` p.) — *Sommeil + Éveil* | 0,00 % | 0,00 % | 1,02 % | 3,75 % | **4,77 %** | 11,44 % | 21,02 % | 25,02 % | **37,75 %** |
| Zoom **`6J`** (`3 600` p.) — *Sommeil + Éveil* | 0,00 % | 0,03 % *(1)* | **3,58 %** | **8,17 %** | **11,78 %** | 18,11 % | 21,33 % | 22,19 % | **26,58 %** |

- **Verdict sur les `18` assises `a = 1` : aucune fuite d'Éveil en Acte 1 (`0,09 %`, soit `1` seule partie sur `1 080` au Tour 4, `0` aux Tours `1–3`)**. Le coût physique de `8` Défenseurs (construire puis rappeler 2 Gardiens) combiné à l'exigence de `0` percée verrouille naturellement l'Éveil au Second Acte (`T6–T7` à `96 %`).
- **Point d'attention sur les grandes tables `5J–6J` à `2` Oniriques (`H + E`)** : on observe **`5,75 %` de *Sommeils du Patron* en Acte 1** au global (`0,25 %` sur les tables à `1` seul Onirique, mais **`8,60 %` sur les `130` assises `H + E`**, culminant à **`7,01 %` à `5J H+E` et `11,78 %` à `6J`** aux Tours `3–4`). À 6 joueurs (`12` Défenseurs/tour), l'abondance de main-d'œuvre couplée au Tambour/Chant (`H`) et aux glissements (`G8`, `R2`, `R5`, `R8`, `R9`) permet parfois de construire et d'aligner les 4 Rêves `1–2–3–4` dès la fin du Tour 3 ou du Tour 4 lorsque *Le Patron* n'a pas frappé un rayon porteur de Rêve.

---

### Question 2 — Vérité du paradoxe de la temporisation (`Arbres(T_exploit) - Arbres(T8)`) & Persistance des fenêtres

#### A. Bilan contrefactuel exact sans biais sur les parties à victoire anticipée (`B2`)

| Sous-ensemble (`B2`) | Parties | Moyenne `Arbres(T_exploit) - Arbres(T8)` | `IC95` grappes | Médiane | IQR (`P25..P75`) | **`% > 0`** *(conclure gagne)* | **`% = 0`** *(neutre)* | **`% < 0`** *(T8 gagne)* |
| :--- | ---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **Toutes fins anticipées** | **7 106** | **`-2,19` arbres** | `[-2,32 ; -2,07]` | **`-2,0`** | `2,0` `(-3..-1)` | **3,72 %** | **16,72 %** | **79,57 %** |
| ↳ **Sommeil du Patron** | 5 630 | **`-2,36` arbres** | `[-2,49 ; -2,22]` | `-2,0` | `3,0` `(-4..-1)` | **3,02 %** | **15,04 %** | **81,94 %** |
| ↳ **Éveil de la Forêt** | 1 476 | **`-1,57` arbre** | `[-1,74 ; -1,39]` | `-2,0` | `3,0` `(-3..0)` | **6,37 %** | **23,10 %** | **70,53 %** |
| Déclenchée au `T3` | 179 | `-2,91` arbres | `[-3,28 ; -2,54]` | `-3,0` | `4,0` `(-5..-1)` | 6,15 % | 8,94 % | 84,92 % |
| Déclenchée au `T4` | 502 | `-3,24` arbres | `[-3,52 ; -2,97]` | `-3,0` | `3,0` `(-5..-2)` | 4,78 % | 7,57 % | 87,65 % |
| Déclenchée au `T5` | 1 393 | `-2,80` arbres | `[-3,01 ; -2,58]` | `-2,0` | `3,0` `(-4..-1)` | 3,09 % | 9,98 % | 86,93 % |
| Déclenchée au `T6` | 2 239 | `-2,25` arbres | `[-2,39 ; -2,11]` | `-2,0` | `2,0` `(-3..-1)` | 3,26 % | 14,92 % | 81,82 % |
| Déclenchée au `T7` | 2 792 | `-1,61` arbre | `[-1,71 ; -1,51]` | `-2,0` | `3,0` `(-3..0)` | 4,05 % | 23,67 % | 72,28 % |

1. **Pourquoi `Arbres(T_exploit) - Arbres(T8)` reste arithmétiquement négatif (`-2,19` arbres), mais réduit de `44 %` face à la `v7.2` (`-3,89` arbres)** :
   - Dès que la victoire anticipée est acquise dans le mode continuation, `B2` cesse logiquement de protéger son alignement de *Sommeil* et consacre les tours restants à rappeler en moyenne **`1,69` tuile supplémentaire en *Repousse*** (notamment les Rêves eux-mêmes), replantant plus de souches que les machines déjà refroidies/étouffées n'abattent d'arbres.
   - Toutefois, comme les fins anticipées se produisent désormais beaucoup plus tard (`T6,2` en moyenne contre `T5,3` en `v7.2`) et sous la pression du *Patron*, le surplus net d'une poursuite jusqu'au Tour 8 chute de `+3,89` arbres (`v7.2`) à **`+2,19` arbres** (`+1,57` sur l'Éveil où **`29,5 %` des parties ont `Arbres(T_exploit) >= Arbres(T8)`**). Chez des joueurs moins coordonnés (`B0` / `B1`), conclure tôt **sauve effectivement plus d'arbres en moyenne (`+0,38` et `+0,57` arbre, `41 %` `> 0`)**.
2. **Preuve décisive que le paradoxe stratégique de la temporisation est ÉTEINT (`+0,18 pt` de prime résiduelle `B3 - B2`)** :
   - Sur les `2 364` paires `CRN` `B3 vs B2`, l'écart `B3 - B2` vaut **`+4,26 pts` `[+3,89 ; +4,63]` en Jeu Édité** et **`+4,08 pts` `[+3,72 ; +4,45]` au Tour 8 complet** !
   - La **prime d'arrêt anticipé / temporisation (`Édité − Tour 8`) tombe ainsi à `+0,18 pt` seulement** (`+0,73 pt` à `3J`, **`-0,04 pt` à `4J`**, `+0,21 pt` à `5J`, `+0,14 pt` à `6J` — divisée par **9** par rapport aux `+1,64 pt` de la `v7.2` et par **47** par rapport aux `+8,5 pts` de la `v7.1` !). Mieux : à `4J`, `5J` et `6J`, le planificateur `B3` **conclut légèrement plus tôt que `B2`** (`6,67` tours contre `6,79`).
3. **Éphémérité réelle des fenêtres d'exploit sur `T_exploit + 1 .. T8`** :
   - **42,89 % des fenêtres de victoire anticipée se brisent au moins une fois** avant le Tour 8 (**`45,10 %` des *Sommeils du Patron*** et **`34,49 %` des *Éveils de la Forêt*** ; maintien à `T + 1` : `68,20 %` ; intactes jusqu'au T8 : `57,11 %` ; réouverture après rupture : `6,45 %`). En vraie partie, refuser une fenêtre de *Sommeil* pour grappiller 2 arbres expose l'équipe près d'une fois sur deux à perdre sa fenêtre sous les coups du *Patron* ou des glissements forcés.

---

### Question 3 — Justesse mécanique et impact du jeton « Le Patron » dès le Tour 1

#### A. Radiographie mécanique complète (`B2`, `11 820` parties)
- **Visites ciblées (Cas A, pioche par un joueur)** : **`2,07` par partie** (`T1..T8` : `0,35 · 0,34 · 0,33 · 0,30 · 0,27 · 0,22 · 0,17 · 0,10`), extrayant :
  - `2` machines du rayon dans **`47,80 %`** des visites (`0` dé écarté pour `G12`),
  - `1` machine dans **`44,19 %`** des visites,
  - `0` machine dans **`8,01 %`** des visites (toutes deux déjà en *Ratissage* ou au sac d'ouverture).
- **Inspections générales surprises (Cas B, tirage à l'ouverture `3.2`)** : **`0,55` par partie** (`T1..T8` : `0,10 · 0,09 · 0,08 · 0,08 · 0,07 · 0,06 · 0,05 · 0,03`).
- **Arbitrage du privilège des Oiseaux (`O` servi en dernier en `1.2`)** : sur `9 469` tirages où `B2` voit *Le Patron*, il le **remet au sac dans `90,17 %` des cas** (préférant un jeton Machine connu ou un Sabotage tout en diluant *Le Patron* dans le reliquat du sac) et le **garde volontairement dans `9,83 %` des cas** — proportion qui grimpe à **`18,86 %` chez `B3` IS-MCTS**, lequel identifie par simulation les tours où son propre rayon n'a aucune tuile vulnérable (ou est intégralement paré) afin d'absorber *Le Patron* en Cas A inoffensif et d'épargner une Inspection générale Cas B à toute la table !
- **Volume et calendrier des tuiles démontées (`B2`)** :
  - Total Jeu Édité : **`2,17` tuiles démontées / partie** (`2,20` sur 8 tours complets ; `1,81` sous `B3`, `2,84` sous `B1`).
  - Par famille : ***La fumée du cigare* (Rêves) `1,00` (`46,1 %`, dont `0,37` Rêve de tête)** · ***La Piste des Gardiens* `0,83` (`38,0 %`)** · ***Nids* `0,35` (`15,9 %`)**.
  - Par tour (`T1..T8` en Jeu Édité) : **`T1 : 0,65` · `T2 : 0,60` · `T3 : 0,43` · `T4 : 0,23`** *(sous-total Acte 1 = **`1,91` tuile, soit `87,8 %`**)* · **`T5 : 0,14` · `T6 : 0,07` · `T7 : 0,04` · `T8 : 0,02`**. Les seuls Tours 1 et 2 concentrent **`57,3 %` (`1,24 / 2,17`)** des démontages, au moment où la 1re parcelle (`1` arbre) cède facilement avant que le réseau défensif et les rappels d'immunisation en *Repousse* ne soient en place.

#### B. Impact sur les tables tendues (`4J + Insectes`, `3J`) et résultats de la Sonde 1 d'ablation (`T1 / T2 / T3 / OFF`)
- Sur **`4J + Insectes` (`30` assises, `1 800` parties `B2`)**, la survie s'établit à **`70,10 %`** (`CVaR_20% = 54,98 %`, **`0,00 %` d'effondrement**, `2,76` tuiles démontées dont `2,23` en Acte 1) contre `77,46 %` (`1,84` démontée) sur `4J sans Insectes` (`écart = -7,36 pts` contre `-3,89 pts` en `v7.2`), et `79,94 %` à **`3J`** (`82,82 %` avec `O` vs `77,06 %` sans `O`).
- Pour trancher objectivement si la casse des Tours 1–2 justifie de retarder l'entrée du *Patron* au `T2` ou au `T3`, la **Sonde 1 isolée (`5 910` parties `B2` appariées `CRN` sur les `197` assises)** livre un verdict causal sans appel :

| Bras d'ablation `CRN` (`197` assises, `1 182` p./bras) | Survie Édité | Démontages *(Acte 1)* | **Tour 8** | **Sommeil Acte 1** *(6J)* | **`4J + I`** *(CVaR20)* | **Écart `4J+I − 4J sans I`** | Écart `6J − 3J` |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **`V7_3_CANON_T1` (*Patron dès T1*)** | **77,16 %** | **1,74** *(1,43)* | **39,3 %** | **5,08 %** *(10,6 %)* | **71,24 %** *(58,6 %)* | **`-6,94 pts`** | **`-1,16 pt`** |
| `PATRON_ENTREE_T2` (*Patron dès T2*) | 78,59 % *(+1,43)* | 1,12 *(0,83)* | 34,4 % | **7,78 %** *(13,9 %)* | 73,79 % *(61,9 %)* | `-7,22 pts` | `-0,79 pt` |
| `PATRON_ENTREE_T3` (*Patron dès T3*) | 79,28 % *(+2,12)* | 0,71 *(0,48)* | 32,1 % | **7,36 %** *(13,6 %)* | 74,71 % *(62,6 %)* | `-7,71 pts` | `-2,64 pts` |
| `SANS_PATRON` *(Fins v7.3 seules)* | 79,61 % *(+2,45)* | 0,00 *(0,00)* | **24,9 %** | **9,64 %** *(18,3 %)* | 75,71 % *(65,0 %)* | **`-6,94 pts`** | `-3,72 pts` |
| `VERROU_T5` (*Patron T1 + fins T5–T7*) | 77,44 % *(+0,28)* | 1,75 *(1,44)* | 39,0 % | **0,00 %** *(0,0 %)* | 71,28 % *(58,6 %)* | `-7,21 pts` | **`-0,56 pt`** |

- **Enseignement clé de la Sonde 1** :
  1. **L'écart `4J + I` vs `4J sans I` (`-6,94 pts`) ne provient PAS du *Patron* au Tour 1** : il est strictement identique sans *Patron* (`-6,94 pts`) et s'élargit même à `-7,71 pts` si *Le Patron* entre au `T3` ! Il résulte structurellement du fait que `4J sans I` compte deux fois plus de tables `H + E` capables de conclure par *Sommeil* (`54,7 %` vs `20,1 %`), tandis que `4J + I` conserve une santé robuste (`70,10 %` de moyenne, `CVaR_20% = 55,0 % > 48 %`, `0 %` d'effondrement).
  2. **L'entrée du *Patron* dès le Tour 1 est le moteur même de la `v7.3`** : retarder *Le Patron* au `T3` lui fait perdre **87 % de son impact sur la survie** (`+2,12` sur `+2,45 pts`) et **60 % de ses démontages**, fait rechuter les parties complètes de Tour 8 de `39,3 %` à `32,1 %` (`24,9 %` sans *Patron*), dégrade l'équité `6J − 3J` (`-1,16 → -2,64 pts`) et laisse enfler de **`+50 %` à `+90 %` les *Sommeils* précoces d'Acte 1** ! C'est précisément parce qu'il menace dès `T1–T2` les ouvertures trop gourmandes que *Le Patron* crée une tension saine sans décrochage punitif.

---

### Question 4 — Équité sur les 197 configurations

| Taille (`B2`) | Assises | Parties | Survie Acte 1 | **Survie Édité** | `CVaR_20%` | Survie Tour 8 | Pire assise (`n=60`) | Meilleure assise (`n=60`) | Amplitude intra-`N` |
| :--- | ---: | ---: | :---: | :---: | :---: | :---: | :--- | :--- | :---: |
| **`3J`** | 20 | 1 200 | 75,61 % | **79,94 %** | 63,97 % | 81,59 % | `N3-HMI` (`72,47 %`) | `N3-ERO` (**`91,42 %`**) | 18,94 pts |
| **`4J`** | 45 | 2 700 | 69,12 % | **72,55 %** | 57,11 % | 74,34 % | `N4-HRMI` (**`63,35 %`**) | `N4-EMRO` (`84,74 %`) | 21,39 pts |
| **`5J`** | 72 | 4 320 | 72,22 % | **75,88 %** | 64,32 % | 78,33 % | `N5-HMIRO` (`68,12 %`) | `N5-HEMRO` (`84,91 %`) | 16,79 pts |
| **`6J`** | 60 | 3 600 | 74,14 % | **77,70 %** | 68,00 % | 80,65 % | `N6-HMIOER` (`73,16 %`) | `N6-HEMROI` (`82,25 %`) | 9,09 pts |
| **Total `197`** | **197** | **11 820** | **72,44 %** | **76,09 %** | **63,04 %** | **78,46 %** | **`N4-HRMI` (`63,35 %`)** | **`N3-ERO` (`91,42 %`)** | **`28,07 pts`** *(EB `26,88`)* |

- **Équité inter-tailles préservée** : l'écart `|6J − 3J|` vaut **`2,24 pts`** (`77,70 %` vs `79,94 %`, largement sous le seuil de `8,7 pts`, et **`0,94 pt` au Tour 8** : `80,65 %` vs `81,59 %`). L'amplitude maximale entre tailles (`3J − 4J`) s'établit à `7,39 pts`. Les `37` assises sans Reptiles tiennent solidement à **`73,88 %`** (`-2,72 pts` vs avec Reptiles `76,60 %`), et l'unique table sans Animal sauvage `N3-HEI` (`a = 0`) atterrit pile au centre à **`76,31 %`** (`98,3 %` Tour 8).
- **Pourquoi la dispersion brute effleure `28,07 pts` (`+0,07 pt` au-dessus de `28,0`) ? Uniquement par le haut (`N3-ERO = 91,42 %`) !**
  - Le plancher des 197 tables demeure très haut et remarquablement groupé : **`N4-HRMI` (`63,35 %`)**, `N4-HMOI` (`63,60 %`), `N4-HEIR` (`63,90 %`), `N4-HOMI` (`63,94 %`), `N4-HERI` (`64,47 %`) — quasi identique au plancher `64,09 %` de la `v7.2` !
  - L'étirement vient exclusivement des **3 petites tables `3J` combinant Oiseaux + Reptiles sans Insectes** (`N3-ERO = 91,42 %`, `N3-HRO = 87,42 %`, `N3-EMO = 87,17 %` ; hors `N3-ERO`, les `196` autres assises tiennent dans **`24,07 pts`** !). À `3J`, le sac ne contient que `9` jetons : l'Oiseau (`2` jetons vus sur `9`) intercepte et renvoie *Le Patron* au sac `90 %` du temps, tandis que le bonus de construction/rappel à `3J` libère `1` Défenseur debout à chaque opération (`3J avec O = 82,82 %` contre `3J sans O = 77,06 %`).
- **Contre-expertise hors-échantillon des outliers `B3 - B2` (Sonde 2, `36` nouvelles paires `rep_id = 100..135`)** :
  - `N3-HMR` (`+12,1 pts` sur `n=12`) et `N4-EMIR` (`+11,0 pts` sur `n=12`) retombent hors-échantillon à **`+5,72 pts`** et **`+5,56 pts`**, confirmant un simple effet de maximum statistique sur 197 tests.
  - Seule `N4-ERMI` conserve **`+10,73 pts` `[+7,83 ; +13,64]`** (et `+10,61 pts` au T8, donc `0` temporisation) : sur cette table `4J + I` privée à la fois d'Oiseaux (pas de filtrage du *Patron*) et d'Humains, l'anticipation par rollouts de `B3` protège mieux les parcelles de lisière contre les Visites ciblées du *Patron* en Acte 1.

---

### Question 5 — Ergonomie physique et santé des 30 tuiles

| Horizon (`B2`, `11 820` parties) | Durée moy. | Gestes physiques / partie | Repère historique | **Gestes / tour joué** | Décisions / partie | Ratio gestes / décision | Dette mémoire |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| *Rappel `v7.2` — Jeu Édité* | *5,58 t* | *483,2* | *`537`* | ***86,6 / tour*** | *181,7* | *2,66* | *0* |
| **`v7.3` — Horizon `T_exploit` (Édité)** | **6,79 t** | **594,0** | `537` *(+57,0)* | **`87,5 / tour`** | **221,0** | **2,69** | **`0`** |
| *Rappel `v7.2` — Terme du `T8`* | *8,00 t* | *692,7* | *`693`* | ***86,6 / tour*** | *260,9* | *2,66* | *0* |
| **`v7.3` — Terme du `T8` complet** | **8,00 t** | **701,7** | `693` *(+8,7)* | **`87,7 / tour`** | **262,0** | **2,68** | **`0`** |

- **Lecture physique limpide** :
  1. **À nombre de tours égal, la charge de manipulation par tour est quasi inchangée (`87,5` vs `86,6` gestes/tour, soit `+1,0 %`)** ! Sur 8 tours complets, toute la mécanique du *Patron* (pioche, remise au sac et démontages) n'ajoute que **`+8,7` gestes sur l'ensemble de la partie** (`701,7` vs `692,7` en `v7.2`, à `1,2 %` du repère `693`, avec `407` gestes à `3J`, `536` à `4J`, `616` à `5J` et `674` à `6J` en Jeu Édité).
  2. Le franchissement du repère historique `537` en Jeu Édité (`594,0`) est la **conséquence mécanique directe et voulue de l'allongement de la partie de `5,58` à `6,79` tours (`+1,21` tour × `87,5` gestes/tour = `+106` gestes)** suite à la disparition du mur de victoires au Tour 5.
  3. L'allongement naturel des parties irrigue positivement les **30 tuiles du catalogue** (`M1..M5` entre `3,99` et `5,32` activations/partie, `G12 L'Ibijau` `2,00`, `G7 Le Tapir` `3,12`, `G4 L'Ara rouge` `3,40`, `R7` `5,97`, `R8` `8,12`, `13 < 19` faux dilemmes Ockham, `mem_debt == 0`).

---

## 3. Points d'arbitrage saillants pour l'auteur

1. **Valider l'entrée du jeton *Le Patron* dès le Tour 1 (`RULES_PRESET_V7_3` tel quel)** : la Sonde 1 démontre que le retirer des Tours 1–2 ne réduit pas l'écart structurel `4J + I` vs `4J sans I`, mais ampute 60 à 87 % de l'effet du *Patron*, fait rechuter la part de finales au Tour 8 et gonfle de moitié les *Sommeils* expéditifs.
2. **Valider l'*Éveil de la Forêt* par Gardiens en *Repousse* sans verrou calendaire** : même sur les `18` assises `a = 1`, la fuite en Acte 1 est nulle (`0,09 %`) et la prime stratégique de temporisation `B3 - B2` tombe à **`+0,18 pt`** (`42,9 %` des fenêtres se brisant si l'équipe diffère sa victoire).
3. **Seul arbitrage éditorial ouvert (purement stylistique) — les `5,75 %` de *Sommeils du Patron* aux Tours 3–4 sur `5J–6J` (`H + E`)** :
   - **Option A (conserver `v7.3` pur sans aucun verrou, `T1–T7`)** : règle d'une pureté absolue (« la victoire est immédiate dès que la condition est réunie »), où conclure au Tour 3 (`1,5 %`) ou au Tour 4 (`4,2 %`) récompense un alignement intact de 4 Rêves ayant déjoué *Le Patron*.
   - **Option B (tester les fins uniquement au Second Acte `T5–T7`, bras `VERROU_T5`)** : élimine `100 %` des fins `T3–T4` à `5J–6J` (`11,8 % → 0 %` à `6J`), resserre encore `|6J − 3J|` à **`0,56 pt`**, et laisse strictement intacts la survie (`+0,28 pt`), la part de Tour 8 (`39,0 %`) et le mordant du *Patron*.
