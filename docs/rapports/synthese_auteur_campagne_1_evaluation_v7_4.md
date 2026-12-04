# Synthèse auteur — Campagne 1/3 : évaluation complète d'Amazonia v7.4

> **Ce qui a été testé** : les règles v7.4 (Sommeil unifié, clôture immédiate, option Curupira « Glisser ou Altérer », réglette Profil A, poursuite jusqu'au Tour 8 après une victoire anticipée pour mesurer les deux horizons), sur les **197 assises** de 3 à 6 joueurs, avec les outils de mesure ajoutés au Lot 19 (Référentiel I1..I11 / 22 critères ★, bots B2/B3 recalibrés).
> **Volume** : **12 214 parties de base**, plus **591 répétitions de contrôle** (on coupe un seul mécanisme à la fois, à dés identiques) et **3 152 parties jumelles** pour l'étude des boussoles. Tout a tourné en local sur la VM Graviton3 (8 cœurs, PyPy) : **0 € de Cloud, 0 € d'API LLM**.

**Fichiers produits** (sur la branche `campagne/1-evaluation-v7-4`) :

- Manifeste : [campagne_1_evaluation_v7_4.json](../../campaigns/campagne_1_evaluation_v7_4.json) · journal de session : [journal_campagne_1_evaluation_v7_4.md](journal_campagne_1_evaluation_v7_4.md)
- Rapports générés automatiquement : [maître](rapport_campagne_1_evaluation_v7_4.md) · [01 Référentiel](rapport_campagne_1_evaluation_v7_4__01_referentiel_v74.md) · [02 Échelle B0–B3](rapport_campagne_1_evaluation_v7_4__02_echelle_b0_b3_double_horizon.md) · [03 Boussoles](rapport_campagne_1_evaluation_v7_4__03_agentivite_7_boussoles.md)
- Digests : `docs/digests/digest_campagne_1_evaluation_v7_4*.json` (Studio, < 35 Ko) et `data/digests/` (version complète + dossier Gemini)
- Parties remarquables, à ouvrir dans `docs/human_logger.html` : [16 parties de l'échelle](../traces/traces_campagne_1_evaluation_v7_4__02_echelle_b0_b3_double_horizon.jsonl) et [6 paires jumelles des boussoles](../traces/traces_campagne_1_evaluation_v7_4__03_agentivite_7_boussoles.jsonl)

---

## 1. En une minute

1. **La forêt tient, à toutes les tailles de table.** Avec des joueurs coopératifs muets (B2), il reste en moyenne **79,7 %** des arbres. Aucune partie ne s'effondre. Les 20 % de pires parties gardent encore **66,4 %** des arbres. Entre 3 et 6 joueurs, l'écart n'est que de **0,8 point**.
2. **Deux seuils officiels du Cœur sur cinq ne passent pas.** L'avantage du planificateur B3 sur B2 vaut **+3,75 points**, pour une limite de 2,5. C'est pire qu'au Lot 16 (+3,10). La dispersion brute entre assises atteint **29,8 points**, pour une limite de 28. Elle ne passe qu'après correction statistique du bruit (24,7 points).
3. **La règle de non-compensation échoue.** Deux critères ★ sont à zéro et bloquent le verdict : M8.1 (le jeu doit se durcir à l'Acte 2) et M11.2 (manipulations par tour). Le premier mesure probablement mal (voir § 2). Le second est jugé contre une cible sans doute exprimée à une autre échelle. Il reste à les confirmer avant toute modification de règle.
4. **Finir tôt coûte des arbres.** Une victoire par Sommeil ou par Éveil laisse en moyenne **0,8 arbre** de moins que si l'on jouait jusqu'au Tour 8. Le joueur prudent a donc intérêt à ne pas conclure. Ce paradoxe explique en partie l'avance du planificateur : B3 obtient 7 points d'Éveil de moins que B2, mais garde plus d'arbres.
5. **Le point faible est identifié : les tables à 4 joueurs avec Humains et Insectes.** Ces 18 assises plafonnent vers 70–71 %, contre environ 80 % pour les assises à 4 joueurs avec Humains sans Insectes. Elles fournissent 7 à 10 des 11 assises sous 70 %, selon l'étape.

---

## 2. Les 22 critères ★ du Référentiel (étape 01, B2, 197 assises)

Le simulateur donne un **verdict sous intervalle de confiance** (VALIDATED / INCONCLUSIVE / REJECTED) seulement pour 4 critères. Pour les 18 autres, il ne calcule pas d'intervalle et affiche `POINT_ONLY` : on n'a qu'une valeur, sans marge d'erreur. Pour obtenir un verdict lisible sur les 22, j'ai appliqué aux critères `POINT_ONLY` une règle simple, signalée par un astérisque :

- valeur dans la cible → **VALIDATED\*** ;
- valeur hors cible mais proche (indice de réalisation r ≥ 0,6) → **INCONCLUSIVE\*** ;
- valeur nettement hors cible (r < 0,6) → **REJECTED\***.

Ici, r est l'indice de réalisation : 1 = cible atteinte, 0 = point dur.

| Code | Ce que ça mesure (en clair) | Mesure | Cible | r | Verdict | Point dur |
|---|---|---:|---:|---:|---|:---:|
| M1.1 | Valeur du secret : jouer derrière son paravent plutôt qu'à l'aveugle | +11,7 pts | 4–12 | 1,00 | INCONCLUSIVE (au ras du plafond) | |
| M1.2 | Utilité de pouvoir réviser son 2e Défenseur | +1,5 pt | 1,5–8 | 1,00 | INCONCLUSIVE (au ras du plancher) | |
| M2.1 | Prime de solidarité : aider les rayons voisins plutôt que jouer chacun pour soi | +9,1 pts | 6–18 | 1,00 | **VALIDATED** | |
| M2.2 | Opérations à 2 Défenseurs réparties entre deux joueurs | 93,8 % | 60–95 | 1,00 | VALIDATED\* | |
| M3.1 | Les 30 tuiles sont toutes construites (pas de tuile boudée) | Gini 0,08 | ≤ 0,30 | 1,00 | VALIDATED\* | |
| M3.2 | Aucune tuile n'est indispensable (impact du retrait d'une tuile) | 3,2 pts max | 0,5–5 | 1,00 | VALIDATED\* | |
| M4.1 | Équité des Peuples : écart d'apport entre le plus et le moins utile | 3,8 pts | ≤ 3 | 0,69 | INCONCLUSIVE\* | |
| M4.2 | Les Peuples jouent vraiment différemment | 0,20 | 0,12–0,65 | 1,00 | VALIDATED\* | |
| M5.1 | Investir dans la parade a un « bon dosage » (courbe en cloche) | +0,9 pt | 2–18 | 0,45 | REJECTED\* | |
| M5.2 | Défense diversifiée (aucun canal n'écrase les autres) | 37 % max (Sabotage) | 20–55 | 1,00 | VALIDATED\* | |
| M6.1 | Part des décisions qui changent vraiment l'issue (≥ ½ arbre) | 33,9 % | 55–95 | 0,16 | REJECTED\* | |
| M6.2 | Vrais dilemmes (deux bons choix proches) | 27,7 % | 25–75 | 1,00 | VALIDATED\* | |
| M7.1 | Le rappel en Repousse doit être bien dosé (ni jamais, ni tout de suite) | +1,2 pt | 1,5–15 | 0,83 | INCONCLUSIVE\* | |
| M7.2 | Rendement des Souches sur les versos Repousse | 77,3 % | 65–92 | 1,00 | VALIDATED\* | |
| M8.1 | Le jeu se durcit à l'Acte 2 | 0,25 | 1,08–1,60 | **0,00** | REJECTED\* | **OUI** |
| M8.2 | Les pires parties restent jouables (20 % pires) | 65,9 % | 55–85 | 1,00 | VALIDATED\* | |
| M9.1 | Les deux victoires anticipées existent vraiment (la plus rare des deux) | 9,3 % (Sommeil) | 10–35 | 0,90 | INCONCLUSIVE\* | |
| M9.2 | Conclure tôt ne doit pas coûter d'arbres | −1,4 pt | 0,5–15 | 0,03 | **REJECTED** | |
| M10.1 | Écart de survie entre 3, 4, 5 et 6 joueurs | 6,8 pts | ≤ 4 | 0,21 | REJECTED\* | |
| M10.2 | Une tuile absente ou neutre ne se déclenche jamais | 0 | 0 | 1,00 | VALIDATED\* | |
| M11.1 | Le plateau est la mémoire (0 dette mémoire, 0 incohérence physique) | 0 sur 23 640 audits | 0 | 1,00 | VALIDATED\* | |
| M11.2 | Manipulations physiques par tour (médiane) | 90 | 3–14 | **0,00** | REJECTED\* | **OUI** |

**Bilan** : **11 VALIDATED** (dont 1 avec intervalle de confiance), **5 INCONCLUSIVE**, **6 REJECTED**. Indice moyen de réalisation 0,74. Par intention : I1 à I3 sont parfaites (1,00), I7 est bonne (0,92), I4 correcte (0,84). Les intentions faibles sont I5 (0,72), I10 (0,60), I6 (0,58), I8 (0,50), I11 (0,50) et I9 (0,47).

**Non-compensation : ÉCHEC**, à cause de 2 points durs (M8.1 et M11.2). Avant d'en tirer des conclusions sur les règles, il faut savoir que :

- **M8.1 semble mal mesuré.** Le ratio de pression Acte 2 / Acte 1 vaut 0,25, ce qui voudrait dire 4 fois moins de pression à l'Acte 2. Or le seuil moyen des frappes reste presque identique (1,98 à l'Acte 1, 1,89 à l'Acte 2). Le diagnostic qui reste valable : l'Acte 2 **n'est pas plus dur** que l'Acte 1. Ce n'est pas un effondrement de la tension.
- **La cible de M11.2 n'est probablement pas à la bonne échelle.** Le capteur compte les gestes de toute la table sur un tour : 90 par tour, soit environ 669 gestes par partie. La fourchette 3–14 ressemble plutôt à une cible par joueur ou par décision (on mesure 2,8 gestes par décision). L'ergonomie reste cependant au-dessus du repère historique : 669 gestes par partie pour un repère à 537.

---

## 3. Seuils officiels du Cœur (référence : B2, étape 02, 2 364 parties sur 197 assises)

| Seuil | Cible | Campagne 1 (v7.4, Lot 19) | Rappel Lot 16 | Verdict |
|---|---:|---:|---:|---|
| Dispersion entre les 197 assises | ≤ 28 pts | **29,8 pts** brut · **24,7 pts** corrigé du bruit | 29,2 / 26,2 | **REJECTED en brut**, PASS une fois corrigée du bruit |
| Écart 6 joueurs − 3 joueurs | ≤ 8,7 pts | **0,8 pt** (82,0 % contre 82,8 %) | 1,3 | **VALIDATED** |
| Survie des 20 % pires parties (CVaR_20%) | ≥ 48 % | **66,4 %** | 66,3 % | **VALIDATED** |
| Avantage du planificateur B3 − B2 | ≤ 2,5 pts | **+3,75 pts** [+3,26 ; +4,24] (788 paires à dés identiques) | +3,10 | **REJECTED** (et en recul) |
| Dette mémoire | = 0 | **0** | 0 | **VALIDATED** |

Deux mises en garde :

- L'écart 3J/6J est excellent, mais **il cache un creux à 4 joueurs** : 75,6 % contre 82–83 % ailleurs. C'est ce creux que M10.1 sanctionne (6,8 points d'écart maximal entre tailles).
- La dispersion corrigée passe sous le seuil, mais les 11 assises sous 70 % se ressemblent toutes (§ 5). La dispersion n'est donc pas du bruit : c'est un problème structurel, localisé.

### Échelle des bots après les correctifs du Lot 19

| Bot | Survie | 20 % pires | Tour 8 | Sommeil | Éveil | Rappel Lot 16 |
|---|---:|---:|---:|---:|---:|---:|
| B0 (sans concertation) | 51,7 % | 29,0 % | 99,3 % | 0,0 % | 0,7 % | 51,2 % |
| B1 (tactique locale) | 64,8 % | 48,1 % | 100 % | 0,0 % | 0,0 % | 64,3 % |
| **B2 (coopération muette)** | **79,7 %** | **66,4 %** | 69,2 % | 8,6 % | 22,2 % | 79,35 % |
| B2_OPEN (paravents ouverts) | 82,8 % | 70,1 % | 69,3 % | 4,9 % | 25,9 % | 79,8 % |
| B3 (planificateur) | 83,4 % | 71,5 % | 73,7 % | 11,0 % | 15,2 % | 82,6 % |

- **La hiérarchie B0 < B1 < B2 ≤ B2_OPEN ≤ B3 est respectée.** La coopération rapporte +14,9 points (B2 − B1).
- **Le coût du silence a fortement augmenté** : B2_OPEN − B2 = **+3,08 points** [+2,77 ; +3,39], contre +0,46 au Lot 16. Les règles n'ont pas changé. C'est donc très probablement le recalibrage de B2_OPEN au Lot 19 qui le révèle : jouer muet coûte plus que ce qu'on croyait.
- **L'avance de B3 se creuse** (+0,65 point par rapport au Lot 16). B3 progresse un peu (+0,8 point), B2 presque pas (+0,4). B3 gagne surtout en **renonçant à l'Éveil** (−7 points d'Éveil, +4,5 points de fins au Tour 8, +2,5 points de Sommeil), donc en évitant le coût d'une fin anticipée. Ses plus gros écarts : N3-HEI (+15,9), N4-ERIO (+14,2), N4-HMOI et N5-HMRIO (+11,4).
- La petite échelle interne du Référentiel (3 répétitions par assise) mesure B3 − B2 à +2,59 points seulement. C'est moins fiable que les 788 paires de l'étape 02, mais cela montre que l'estimation dépend encore de l'échantillon.

---

## 4. Équilibre des trois fins (B2)

| | Tour 8 | Sommeil | Éveil |
|---|---:|---:|---:|
| Étape 02 (2 364 parties) | 69,2 % | 8,6 % | 22,2 % |
| Étape 01 (1 576 parties) | 70,0 % | 9,4 % | 20,6 % |
| Lot 16 | 69,0 % | 8,8 % | 22,2 % |

- **Rien n'a bougé depuis le Lot 16.** Aucune fin ne survient avant le Tour 5 (0 % à l'Acte 1). Presque toutes les fins anticipées tombent au Tour 7 : 6,3 % de Sommeil et 19,0 % d'Éveil.
- **Le Sommeil reste juste sous la barre des 10 %** (M9.1). Il dépend fortement du nombre de Peuples oniriques à la table : 0 % sans Peuple onirique, 4 % avec un seul, 11 % avec deux. Les tables à 4 joueurs avec Insectes ne font que 1 à 4 % de Sommeil.
- **Conclure coûte en moyenne −0,80 arbre** (Sommeil −0,87, Éveil −0,78). Une victoire déclenchée au Tour 5 coûte même −2,7 arbres. La moitié des fins anticipées perdent des arbres, et 8 % seulement en gagnent. C'est le **paradoxe d'arrêt** que M9.2 rejette sous intervalle de confiance.
- Il n'y a ni victoire éclair ni attente artificielle : 0 % de fins avant le Tour 4, 0 tour passé à garder un Rêve au rang 1 « en attente ».

---

## 5. Assises et Peuples en difficulté

### Assises

- **Les 4 joueurs avec Humains et Insectes : 18 assises autour de 70–71 %**, contre environ 80 % pour les assises à 4 joueurs avec Humains sans Insectes. Le Patron y démonte plus de tuiles dès l'Acte 1 (2,29 contre 1,61). Le Sommeil y est quasi absent (1 à 4 %).
- **Les pires assises, identiques dans les deux étapes** (survie B2) : N4-HMRI 64 %, N4-HEIR 65 %, N4-HEIM 61–66 %, N4-HRMI 67 %, N4-HMIO 66–68 %, N4-HMOI 62–68 %, N4-HOMI 68 %. Elles ont toutes la paire **Humains + Insectes**, et souvent les Montagnes. Hors 4 joueurs : N3-HEI (69 %, avec un écart record avec B3) et N5-HMRIO (70 %).
- **Les meilleures** : N3-ERO (94–96 %, avec 62 à 75 % d'Éveil), N4-HERO (91 %), N5-HEMRO (90 %).
- **11 assises passent sous 70 % dans chaque étape.** À l'étape 01, ce sont 10 assises à 4 joueurs, toutes avec Humains + Insectes, plus N5-HOMRI. À l'étape 02, ce sont 8 assises à 4 joueurs (7 avec Humains + Insectes, plus N4-HEOM), plus N3-HEI et N5-HMRIO.

### Peuples

- **En survie moyenne, aucun Peuple n'est pénalisé** : de −0,7 point (Insectes) à +0,9 point (Rivières) autour de la moyenne. Les problèmes viennent de certaines **combinaisons**, pas d'un Peuple isolé.
- **En apport causal** (de combien la survie chute quand on retire le Peuple à dés identiques), les écarts sont réels : Insectes +5,4 points, Rivières +5,0, Oiseau +2,8, Montagnes +2,6, Entités +2,2, **Humains +1,6 seulement**. L'écart de 3,8 points dépasse la cible de 3 (M4.1).
- **En liberté de jeu** (étape 03) : les Humains ont le moins de boussoles viables (2,61 sur 7) et les Rivières le plus (3,22). Les **Insectes sont « monorail » dans 37 % des donnes** : une seule voie viable, et le simulateur lève une alerte. Paradoxalement, ce sont eux dont la compétence pèse le plus sur le score (+10,6 points de levier).

---

## 6. Boussoles stratégiques (étape 03 : 394 sièges étudiés, 3 152 parties jumelles)

| Orientation du joueur étudié | Survie | Taux viable | Sommeil | Éveil |
|---|---:|---:|---:|---:|
| Témoin équilibré | 79,3 % | 43,9 % | 10,7 % | 20,6 % |
| **Sabotage & refroidissement** | **79,9 %** | **45,7 %** | 9,4 % | 24,6 % |
| Rêves & Sommeil | 79,2 % | 40,1 % | **6,3 %** | 16,5 % |
| Repousse & Essaim | 79,3 % | 39,6 % | 9,9 % | **27,2 %** |
| Pièges & embuscade | 79,0 % | 38,3 % | 11,4 % | 17,3 % |
| Gardiens & Éveil | 78,4 % | 36,0 % | 9,1 % | **15,2 %** |
| Parade & tenue de terrain | 78,4 % | 35,0 % | 8,6 % | 15,7 % |
| Référence passive | 75,3 % | — | 7,9 % | 11,4 % |

- **Les 7 boussoles sont toutes jouables.** Elles restent dans 1,5 point les unes des autres, toutes bien au-dessus du joueur passif. Un siège dispose en moyenne de **2,8 orientations viables**. 48 % des sièges en ont au moins 3, mais **30 % sont monorail**.
- **Un seul joueur pèse vraiment** : à dés identiques, changer d'orientation change la fin de partie dans **65,5 %** des donnes. Bien jouer plutôt que passivement rapporte **+9,0 points**.
- **Anomalie à creuser** : la boussole « Rêves & Sommeil » **fait baisser** le Sommeil (6,3 % contre 10,7 % pour le témoin), et « Gardiens & Éveil » fait baisser l'Éveil (15,2 % contre 20,6 %). C'est « Repousse & Essaim » qui produit le plus d'Éveil. Soit ces boussoles du bot visent mal, soit un joueur seul ne peut pas forcer ces fins sans ses partenaires. Les paires jumelles exportées (traces) permettent de regarder des cas concrets.
- **Dans l'instant**, il y a en moyenne 1,65 famille de coups crédible par décision et 42 % de vrais dilemmes. Les étapes les plus pauvres sont la Construction (85 % de rail unique) et l'Oiseau (69 %). Les plus riches sont les Nids (64 % de dilemmes) et la pose du 2e Défenseur (50 %).

**Faux dilemmes** (choix pris à plus de 90 % dans le même sens) : **11**, sous le repère de 19. Oiseau : garder le Sabotage-Écaille 98,8 %, remettre le Patron au sac 91,4 %. Tuiles : G3 (99,7 %), G7 (98,2 % et 98,7 %), G1 (97,4 %), G11 (93,7 %), M3 (96,0 %), M1 (91,1 %), R6 (93,0 %), **R7 Curupira « Altérer » 94,2 %**, **R8 « Altérer » 98,7 %**.

---

## 7. Les 5 chantiers prioritaires

1. **Faire que conclure ne coûte plus d'arbres** (M9.2, et en partie M9.1 et B3 − B2). Une fin anticipée laisse aujourd'hui −0,8 arbre. C'est le levier le plus prometteur : il réduirait l'avance du planificateur, qui gagne justement en évitant l'Éveil, et rendrait le Sommeil plus attirant. Pistes à sonder à dés identiques : compter la Repousse du tour de clôture, ou accorder un petit bonus de clôture. Cible : B3 − B2 ≤ 2,5 points et E[S_clôture − S_T8] ≥ 0.
2. **Remonter les tables à 4 joueurs avec Humains et Insectes** (M10.1, dispersion, M4.1). 18 assises vers 70 %, 11 assises sous 70 %. Il faut une retouche ciblée à 4 joueurs : dotation, Essaim, ou pression du Patron à l'Acte 1 quand les Insectes sont présents. Elle peut s'accompagner d'un léger renfort de l'apport des Humains (+1,6 point seulement). Cible : une dispersion brute sous 28 points sans correction.
3. **Fiabiliser les instruments avant de juger les règles.** (a) Vérifier le calcul de M8.1, incohérent avec les seuils de frappe mesurés. (b) Réexprimer la cible de M11.2 à la bonne échelle (par joueur ou par décision). (c) Calculer un intervalle de confiance pour les 18 critères `POINT_ONLY`, par exemple en rééchantillonnant les assises et en passant à 4 ou 6 répétitions de contrôle. (d) Accorder les définitions du « choix cosmétique » entre M6.1 (51,6 %) et l'étude des boussoles (4,1 %).
4. **Rendre l'Acte 2 plus tendu et le dosage de la parade plus intéressant** (M8.1 sur le fond, M5.1). Les frappes ne sont pas plus dures à l'Acte 2. La courbe d'investissement en parade est plate dès 25 % : 47,6 % de survie sans parade, puis 80,4 %, 80,5 %, 79,8 % et 79,7 % de 25 % à 100 %. Il n'y a donc pas de « bon dosage » à trouver.
5. **Purger les faux dilemmes et redonner du choix aux Insectes et à la Construction.** Prioritairement R8 et R7 (« Altérer » choisi presque toujours), G3 et G7 (une seule destination sensée), ainsi que le choix d'Oiseau « garder le Sabotage ». Il faut aussi expliquer l'anomalie des boussoles « Rêves & Sommeil » et « Gardiens & Éveil », et ouvrir une 2e voie aux Insectes (37 % de donnes monorail).

---

*Méthode : graine 20261205, 197 assises × (8 répétitions au Référentiel dont 3 avec contrôles, 12 répétitions sur l'échelle B0–B2_OPEN, 4 pour B3, 2 pour les boussoles). Les comparaisons B3 − B2 et B2_OPEN − B2 sont appariées partie par partie, à dés identiques. Les chiffres du Lot 16 viennent de [synthese_auteur_v7_4_double_horizon.md](synthese_auteur_v7_4_double_horizon.md), avec une graine différente (20261204) et des bots d'avant les correctifs du Lot 19.*
