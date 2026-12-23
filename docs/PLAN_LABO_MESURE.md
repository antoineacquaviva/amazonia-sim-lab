# Labo de mesure — plan des lots et état d'avancement

Ce document permet de reprendre le chantier depuis n'importe quel outil. Il est mis à jour à chaque lot.

- **Branche :** `labo-mesure`, destinée à être fusionnée dans `main`, lot par lot.
- **But :** obtenir des mesures plus justes et plus complètes du jeu, sans refondre le simulateur ni changer une règle.
- **Référentiel :** la note « Théorie d'un bon simulateur » (20 déc. 2026) et sa grille de 18 questions.
- **Règle de conduite :** l'outil de mesure passe avant les bots, car c'est lui qui dira s'ils progressent.

## Les cinq lots

| Lot | Contenu | Terminé quand | État |
| --- | --- | --- | --- |
| 1. Référence | Fiche de règles tirée du moteur. Parties témoins. Mesures défectueuses corrigées. | L'auteur a validé la fiche | **Terminé** le 23 déc. 2026 (fiche validée, défaut de la décision 15 corrigé) |
| 2. Labo | Une commande qui compare deux variantes avec marge d'erreur. Règles figées rendues réglables. Skill associée. | Une version comparée à elle-même donne zéro, et un effet connu est retrouvé | **Terminé** le 23 déc. 2026 |
| 3. Bots | Examen de compétence sur les 30 tuiles. Choix encore scriptés remplacés par de la recherche. Valeur des positions apprise, donc réadaptée à chaque variante. Signaux entre alliés. Borne « prophète ». | Chaque tuile est bien jouée, ou sa faiblesse est démontrée | En cours : état des lieux, épreuve de la première pose, bot attentif recalé, bot expert retouché, réglage avec ou sans convention d'appariement. Restent la valeur des positions apprise et la borne « prophète », à décider après le pré-tir |
| 4. Mesures | Journal causal, puis ce qui manque aux neuf questions : apport de chaque joueur, enjeu des décisions, synergies des 435 paires, part de chance. | Chaque question a sa mesure phare | Les cinq mesures prévues sont livrées (chance, synergies, apport de chaque Peuple, enjeu des décisions, cause des défaites). Restent hors lot : la valeur des accessoires, l'évitabilité des pertes, le journal causal événement par événement |
| 5. Tir et fusion | Tir complet sur la VM, fiches de référence versionnées. | Fusion dans `main` | Programme du pré-tir prêt et vérifié à la plus petite taille ; la répétition et le tir complet se lancent sur la VM |

## Lot 1 — ce qui a été livré

| Fichier | Rôle |
| --- | --- |
| `docs/REGLES_RC5_MOTEUR.md` | Ce que joue le moteur, ses écarts avec le livret scellé, les 17 décisions de l'auteur. |
| `tests/test_fiche_regles_rc5.py` | 16 tests qui ancrent dans le moteur les affirmations de la fiche qui s'écartent du livret. Ils ne couvrent pas toute la fiche. |
| `campaigns/temoins.py`, `scripts/temoins.py`, `tests/temoins_rc5.json` | 648 parties témoins, rejouées en 7 secondes à chaque passage du portique. |
| `campaigns/stats.py`, `campaigns/metrics_s3.py`, `campaigns/metrics_s4.py`, `campaigns/runner_s5.py` | Mesures corrigées (voir ci-dessous). |
| `tests/test_lot1_mesures.py` | Tests des mesures corrigées. |
| `.github/workflows/portique.yml` | Les 7 portes et le test rapide rejoués à chaque envoi, plus les parties témoins sous PyPy 3.11. |

### Les parties témoins

Chaque empreinte chaîne l'état complet du plateau en fin de chaque tour.

- **Famille « moteur » (591 parties).** Les 394 départs joués au hasard, puis les 197 tables jouées par un bâtisseur aléatoire qui exerce les 30 pouvoirs. Cette famille ne bouge que si une règle, la légalité d'un coup, les tirages ou ces joueurs aléatoires changent. Les compteurs de clauses sont exclus de l'empreinte.
- **Limite connue.** Sur 648 parties, 636 finissent au Décompte, 11 par un Sommeil du Patron et une seule par une Veillée des Racines : les fins anticipées sont couvertes par des tests dédiés plus que par les témoins.
- **Famille « bots » (57 parties).** Chaque profil du panel sur quelques tables. Elle bouge dès qu'un bot décide autrement.

Si un changement est voulu : `uv run python scripts/temoins.py --update`, puis l'expliquer dans le message de commit. Le portique GitHub rejoue aussi ces parties sous PyPy : le 23 déc. 2026, PyPy 3.11.17 a rejoué toutes les parties témoins à l'identique de CPython 3.12.

### Les mesures corrigées

| Défaut constaté | Correction |
| --- | --- |
| Les échantillons « représentatifs » de tables prenaient les premières de l'énumération. Sur 32 tables, les Mammifères siégeaient à 32 et les Insectes à 12. Cela touche l'échelle, les sondes P1 à P6, les sous-sondes et la base B4. | Les tables sont tirées dans un ordre qui équilibre les tuiles : sur 32 tables, chaque Peuple siège à 22 à 26. La première table de chaque taille est inchangée. |
| Dans l'échelle et la sonde du Silence, la difficulté alternait avec la taille de table : 3 et 5 joueurs toujours en Normal, 4 et 6 toujours en Difficile. | La difficulté alterne au sein de chaque taille de table. |
| Le maillon faible et le meneur étaient presque toujours le Mammifère (46 tables sur 48). | Le joueur singulier est réparti entre les Peuples dans chaque strate (taille de table, difficulté), et le résultat est donné par Peuple. En agile, cela fait 8 paires par Peuple : l'intervalle sera large. |
| L'échelle des bots et les sondes P1 à P6 sortaient sans marge d'erreur. | Nouvelle section `echelle_ecarts_apparies` et clé `ecarts_apparies` des sondes : écart sur tirages identiques, en points et en arbres, avec intervalle à 95 %. |
| Une tuile jamais bâtie affichait un effet de 0,00, comme si elle avait été mesurée. | Champ `measure_status` (`NON_JOUEE`, `PEU_JOUEE`, `JOUEE`). Une tuile non jouée n'a plus de q-value et ne pèse plus dans la correction des comparaisons multiples. |
| L'effet d'une tuile chez B4 sortait sans intervalle ni taux de construction. | Champs `b4_delta_text_vs_neutral_ci95`, `b4_built_rate_pct`, `b4_measure_status`. |
| La prime à la prévoyance sortait sans marge d'erreur. | Intervalle, p-value et probabilité de supériorité ajoutés. |

Le schéma du rapport ne perd aucun champ, mais `delta_text_q_fdr` et `delta_text_eb_pt` peuvent désormais valoir `null`, et un intervalle vaut `null` sous 2 paires. La version de schéma passe à `1.0-rc5-pre-v1-validation-json-v2`.

Conséquence : les chiffres de l'échelle, des sondes et de la base B4 d'un tir sur cette branche ne sont pas comparables un à un à ceux des tirs rc1 à rc4, dont les tables étaient biaisées.

## Lot 2 — ce qui a été livré

| Fichier | Rôle |
| --- | --- |
| `campaigns/labo.py`, `scripts/labo.py` | Le labo : une commande, un constat de quelques lignes. |
| `engine/state.py`, `engine/regles.py`, `engine/core.py` | Six réglages chiffrés dans `GameConfig` : piste et paramètres des Tactiques, barème de Repousse, trois dotations de départ. Le jeu par défaut est inchangé (parties témoins identiques). |
| `bots/valuation.py`, `bots/search.py` | Les bots à recherche lisent le barème de Repousse dans la configuration, au lieu d'un chiffre recopié. |
| `campaigns/stats.py` | Quantile de Student pour tout niveau de confiance. |
| `tests/test_lot2_labo.py` | 16 tests : zéro exact d'une version contre elle-même, effet connu retrouvé et de signe inversé si on échange les bras, règle d'arrêt, résultat identique quel que soit le nombre de processus, validation des réglages et des valeurs saisies. |
| `docs/METHODE_LABO.md` | La méthode d'usage, pour qu'un agent mesure avant de conseiller. Écrite pour toutes les IA ; `.claude/skills/labo-amazonia/SKILL.md` n'est qu'un renvoi. |

### Comment le labo mesure

- **Paires.** Chaque paire joue la même table, la même difficulté, les mêmes tirages et les mêmes dés de bots sous les deux variantes. L'écart se lit sur le score officiel, en arbres.
- **Tables.** Les tailles de table alternent : les tables à 3, 4, 5 et 6 joueurs pèsent chacune un quart, quel que soit le nombre de paires. Dans chaque taille, l'ordre équilibre les Peuples. Les 20 tables à 3 joueurs reviennent donc plus souvent que les autres, avec d'autres tirages et à l'autre niveau de difficulté. Pour une tuile, seules les tables qui la contiennent sont jouées.
- **Regards.** 24 paires, puis 48, 96, 192, 384, 768. La mesure s'arrête quand la marge d'erreur (demi-largeur de l'intervalle à 95 %) passe sous la précision visée, quand le plafond de paires est atteint ou quand le temps est épuisé. La précision visée par défaut est la moitié du seuil d'intérêt, soit ± 0,5 arbre : à cette précision, l'intervalle exclut forcément zéro ou tient dans ± 1 arbre. Aucun arrêt sur la précision avant 96 paires. L'arrêt ne dépend jamais du signe de l'écart : regarder plusieurs fois ne fabrique donc pas d'effet.
- **Temps.** Le premier regard de chaque cellule est toujours joué, même si le budget est trop court. Les bots rapides passent d'abord. Le temps laissé par les cellules qui ont conclu est redonné à celles que le temps a arrêtées.
- **Verdicts d'une cellule.** `IDENTIQUE` (aucune partie ne diffère sur au moins 96 paires, scores et état final compris ; le constat donne la part maximale de parties qui pourraient changer), `NEGLIGEABLE` (l'intervalle tient dans ± le seuil), `EFFET_POSITIF`, `EFFET_NEGATIF`, `INDETERMINE`, `NON_MESURABLE` (le bot ne bâtit presque jamais la tuile étudiée).
- **Robustesse.** `ROBUSTE` si toutes les cellules concluent pareil avec deux familles de bots ; `A_CONFIRMER` si une cellule ne conclut pas ou s'il n'y a qu'une famille ; `DEPEND_DU_BOT_OU_DE_L_OBJECTIF` si les cellules ne concluent pas pareil (effet ici, rien là, ou signes opposés) ; `RIEN_D_ETABLI` sinon.
- **Saisie.** Une valeur de variante mal typée est refusée, jamais devinée. La difficulté se fixe dans les deux bras ou dans aucun.

### Premier constat : l'Infiltration (23 déc. 2026, 5 184 parties, 164 s)

| Bot | Fin anticipée | Écart sans Infiltration | Intervalle à 95 % | Paires |
| --- | --- | --- | --- | --- |
| B4 | sans bonus | −2,7 arbres | −4,1 à −1,3 | 96 |
| B4 | avec bonus | −2,4 | −4,0 à −0,8 | 96 |
| B4 | prioritaire | −2,0 | −3,4 à −0,5 | 96 |
| B3 | sans bonus | −4,8 | −5,2 à −4,4 | 768 |
| B3 | avec bonus | −4,7 | −5,1 à −4,3 | 768 |
| B3 | prioritaire | −4,6 | −5,0 à −4,2 | 768 |

Les six cellules concluent dans le même sens : sans l'Infiltration, la table perd 2 à 5 arbres. L'ampleur chez B4 reste connue à ± 1,5 arbre près ; l'affiner demande la VM. Ce constat remplace l'exemple donné avant le lot 1, mesuré sur des tables déséquilibrées.

### Relecture indépendante du lot

Un relecteur sans lien avec l'écriture du lot a trouvé cinq défauts importants, tous corrigés avant l'envoi : une difficulté fixée dans un seul bras faussait l'appariement ; la mesure pouvait s'arrêter sans conclure alors qu'il restait du temps ; le Guêpier des Hautes Cimes restait lié au chiffre +1 au lieu de la Tactique Sur place ; `IDENTIQUE` était déclaré sur 24 scores égaux ; une valeur mal saisie (`False`, `oui`, `1.9`) était interprétée en silence. Il a aussi fait corriger le poids des tailles de table, qui dérivait avec le nombre de paires.

### Limites connues du labo

- Le labo dit ce que des bots font d'une règle. B3 ne réagit pas au barème de Repousse ; B4 planifie comme si les joueurs se concertaient (lot 3). Avant le recalage du 23 déc., B3 jouait peu les tuiles : les constats antérieurs tirés de B3 sont à refaire.
- Sous une piste ou des Tactiques modifiées, les bots gardent une préférence d'ordre entre Tactiques écrite pour le jeu par défaut (lot 3).
- B4 joue 2,4 parties par seconde et par cœur. En 180 s sur deux cœurs, une cellule B4 seule atteint environ ± 1 arbre (192 paires), et ± 1,5 arbre quand `--robuste` partage le temps entre trois cellules B4. Les écarts plus fins demandent la VM.
- Les cellules d'une même commande jouent les mêmes tables et les mêmes tirages, et les deux familles de bots partagent une partie de leur évaluation. Six cellules d'accord ne valent pas six preuves indépendantes. Aucune correction n'est appliquée pour le nombre de cellules : sur six cellules sans effet réel, une fausse alerte reste possible jusqu'à une fois sur quatre.
- L'intervalle de Student couvre un peu moins que 95 % quand peu de parties changent (89 % mesuré à 24 paires sur un cas extrême). Le minimum de 96 paires avant tout arrêt réduit ce défaut sans l'annuler.
- Un constat n'est reproductible au chiffre près que si le temps ne l'a pas arrêté : le nombre de paires jouées dépend alors de la machine.
- Le « repère » affiché sous un verdict `INDETERMINE` est le nombre de paires qui détecterait un écart égal au seuil quatre fois sur cinq. C'est une aide pour dimensionner un tir, pas une promesse.
- Les premières tables jouées sont les mêmes d'une graine à l'autre : seuls les tirages changent.

## Tir à la demande (ajout au lot 2, 23 déc. 2026)

But : qu'un agent puisse lancer lui-même une mesure longue depuis une conversation, sans la VM de l'auteur.

| Fichier | Rôle |
| --- | --- |
| `.github/workflows/tir.yml` | Joue une commande du labo sous PyPy 3.11 sur une machine de GitHub, puis verse `tirs/resultat.txt` et `tirs/resultat.json` sur la branche du tir. |
| `scripts/tir.py` | `demander NOM -- commande` pousse une branche `tir/NOM` avec la demande ; `lire NOM` affiche le constat ; `executer` est la partie jouée par GitHub. |
| `tests/test_tir_a_la_demande.py` | Demandes refusées, exécution, aller-retour complet par une branche sur un dépôt de test. |

Premier tir réel : `tir/examen-b4-rc5`, 11 520 parties en 548 s sur quatre cœurs sous PyPy 3.11, résultat identique au calcul local sous CPython. Pour le bot expert, c'est un peu plus de deux fois le débit d'une session locale.

Garde-fous : un tir ne joue qu'une commande du labo (`comparer`, `tuile`, `examen`, `epreuve`, `banc`, `chance`, `synergies`, `apport`, `enjeux`, `causes`), ou la répétition du pré-tir (`pretir --taille agile`, accord de l'auteur du 23 déc. 2026 ; `--taille full` est refusé) ; la commande est vérifiée avant d'être poussée, puis de nouveau avant d'être jouée ; elle n'est jamais passée à un interpréteur de commandes ; rien n'est écrit hors de la branche `tir/NOM`. Le tir complet du pré-tir et les campagnes `--agile` et `--full` restent réservés à la VM.

## Lot 3 — état des lieux tuile par tuile (en cours)

Première pièce du lot 3 : `uv run python scripts/labo.py examen`. Pour chaque tuile, le jeu normal est comparé au même jeu où son pouvoir est éteint, sur les tables qui la contiennent, avec un nombre de paires fixe. La commande dit si le bot bâtit la tuile, à quel tour, combien de fois son pouvoir se déclenche, quelle part des parties il change et ce qu'il vaut en arbres.

| Diagnostic | Sens |
| --- | --- |
| `JAMAIS_BATIE` | Bâtie dans moins de 5 % des parties. |
| `RAREMENT_BATIE` | Bâtie dans moins de 25 % des parties. |
| `POUVOIR_MUET` | Bâtie, mais éteindre son pouvoir change moins de 5 % des parties. |
| `POUVOIR_UTILE`, `POUVOIR_NUISIBLE` | Bâtie, et son pouvoir a un effet de signe établi : l'intervalle à 95 % exclut zéro et ne tient pas tout entier sous le seuil. L'estimation elle-même peut rester sous 1 arbre. |
| `SANS_EFFET_NET` | Bâtie, et son pouvoir vaut moins que le seuil (1 arbre), de façon établie. |
| `A_PRECISER` | Bâtie, mais la mesure ne tranche pas. |

**B3 (bot attentif), 96 paires par tuile, 5 760 parties, 38 s, 23 déc. 2026 :**

| Diagnostic | Tuiles |
| --- | --- |
| Jamais bâties (11) | #01, #03, #05, #08, #10, #11, #12, #13, #14, #15, #30 |
| Rarement bâties (11) | #02, #04, #06, #07, #09, #18, #19, #20, #26, #27, #28 |
| Bâties, sans effet net (7) | #16, #17, #21, #22, #24, #25, #29 |
| Pouvoir utile (1) | #23 Le Rêve de la Cheffe : +1,2 arbre (+0,5 à +1,9) |

Lecture : B3 ne bâtit presque aucun des 15 Gardiens (cinq d'entre eux entre 5 et 17 % des parties, les dix autres sous 5 %). Il bâtit surtout les cinq Rêves #21 à #25 (71 à 98 %) et deux Nids (34 et 35 %). Tant que ce défaut tient, une statistique tirée de B3 ne dit rien de 22 tuiles sur 30.

**B4 (bot expert), 96 paires par tuile, 5 760 parties, 23 déc. 2026.** Joué deux fois : ici sous CPython (1 210 s, deux cœurs) et en tir à la demande sous PyPy (branche `tir/examen-b4-rc5`, 548 s pour B3 et B4 ensemble, quatre cœurs). Les trente lignes sont identiques au chiffre près.

| Diagnostic | Tuiles (part des parties où B4 la bâtit ; valeur du pouvoir en arbres) |
| --- | --- |
| Pouvoir utile (9) | #21 Guerrière (96 % ; +2,0), #22 Activiste (93 % ; +2,0), #23 Cheffe (92 % ; +1,4), #28 Siffleur (79 % ; +1,4), #26 Esprit aux Pas Inversés (57 % ; +1,1), #29 Aïeule (90 % ; +1,0), #20 Jardins (74 % ; +1,0), #25 Petite Fille (95 % ; +0,9), #30 Tisseur (37 % ; +0,7) |
| Sans effet net (9) | #03, #04, #05, #06, #08, #09, #10, #11 (Gardiens bâtis dans 31 à 54 % des parties), #24 Chamane (70 %) |
| À préciser (7) | #01 Caïman (75 % ; −0,6), #02 Jaguar (58 % ; −0,6), #16, #17, #18, #19 (Nids bâtis dans 80 à 97 % des parties ; entre −0,8 et 0), #27 Mère des Eaux Noires (68 % ; +0,3) |
| Rarement bâties (4) | #12 Ibijau (24 %), #14 Téju (19 %), #13 Tamanoir (13 %), #15 Colibri (7 %) |
| Pouvoir nuisible (1) | #07 Tapir (35 % ; −0,6, de −1,0 à −0,1) |

Lecture, à prendre comme un état des bots et non comme un verdict sur les tuiles :

- B4 bâtit presque tout, sauf quatre Gardiens. Le défaut de B3 ne le touche pas.
- Les pouvoirs qui rapportent sont ceux des Rêves et d'un Nid : +0,7 à +2,0 arbres chacun.
- Aucun pouvoir de Gardien ne rapporte entre les mains de B4 : huit valent moins d'un arbre de façon établie, trois penchent du côté négatif, quatre sont rarement bâtis. Soit ces pouvoirs sont faibles, soit B4 les joue mal. Le lot 3 doit trancher, par des situations dont la meilleure réponse est connue.
- Sur trente lignes à 95 %, une ou deux fausses alertes sont attendues : #07 et #30, proches de zéro, sont à confirmer avant toute conclusion.
- La valeur mesurée est celle du pouvoir seul. Une tuile au pouvoir éteint se bâtit et repousse encore : ses symboles de Repousse ne sont pas comptés ici.

Cet état des lieux ne remplace pas les tests de compétence de la note (des situations dont la meilleure réponse est connue). Il dit où les écrire d'abord : les Gardiens.

## Lot 3 — épreuve de la première pose

L'auteur veut deux versions complètes des bots, une par branche, pour que la fusion choisisse et enrichisse. Ce lot comprend donc ici les deux moitiés : l'épreuve, puis la correction des bots.

`uv run python scripts/labo.py epreuve` prend une position de jeu et un joueur, et calcule ce que rapporte chacune de ses poses légales de 1re vague, en arbres au Décompte du Tour 7.

- **Tirages cachés.** Le joueur ne voit pas les tirages des autres. L'épreuve rejoue le tirage du tour jusqu'à retrouver des « mondes » qui donnent au joueur exactement la même vue, et évalue chaque pose sur tous ces mondes. La meilleure pose n'est donc pas celle d'un devin.
- **Suite de la partie.** Elle est jouée par un bot de référence (B3 par défaut). La « meilleure pose » est la meilleure réponse à des partenaires qui jouent comme lui.
- **Pas d'avantage fabriqué.** La meilleure pose est choisie sur une moitié des mondes et mesurée sur l'autre.
- **Positions.** Par défaut elles viennent du bot témoin bâtisseur : identiques sur toute branche qui joue le même jeu, mais peu réalistes. `--positions-par` les fait produire par un bot du panel.
- **Limites.** Seule la 1re pose est jugée (la 2e pose et la construction des tuiles ne le sont pas). Les vues rares, qu'on ne retrouve pas assez souvent, sont écartées. Les cas d'une même position partagent des mondes : les intervalles sont un peu trop étroits.

> **Résultats refaits plus bas.** Jusqu'au commit `8157871`, l'enveloppe de l'épreuve ne relayait pas un crochet facultatif du moteur (la confirmation de 2e vague). La suite des parties n'était donc pas jouée exactement comme le bot de référence : 17 parties sur 60 changeaient pour B3, 10 sur 12 pour B4. Les chiffres des trois tirs ci-dessous, et de la partie « épreuve » du premier banc, sont conservés pour mémoire mais ne doivent pas servir de preuve. L'échelle du banc, l'état des lieux et les comparaisons du labo ne sont pas touchés.

**Premier tir (`tir/epreuve-pose-1`, 23 déc. 2026) :** positions du bot témoin, suite jouée par B3, 16 mondes par cas, 800 positions, 879 cas, 628 s sous PyPy.

| Verdict | Tuiles (avantage sur la meilleure autre pose, en arbre ; part des cas où c'est la meilleure pose) |
| --- | --- |
| Souvent la meilleure pose | #02 Jaguar (+0,76 ; 68 %), #10 Matamata (+0,46 ; 54 %), #22 Activiste (+0,38 ; 57 %), #08 Boto (+0,36 ; 52 %) |
| Rarement la meilleure pose | #07 Tapir (−0,44 ; 10 %), #03 Atèle (−0,38 ; 5 %), #11 Ara (−0,26 ; 14 %), #12 Ibijau (−0,26 ; 5 %), #26 Esprit (−0,26 ; 22 %), #27 Mère des Eaux (−0,24 ; 22 %) |
| Partagé | #04, #06, #09, #13, #14, #15, #21, #23, #24, #25, #28, #29 |
| Trop peu de cas | #01, #05, #16, #17, #18, #19, #30 ; #20 n'apparaît pas |

| Bot | Regret par première pose | Lecture |
| --- | --- | --- |
| B0 (hasard) | 0,37 arbre (0,32 à 0,42) | Le plancher. |
| B3 | 0,38 arbre (0,33 à 0,43) | Dans ces positions, sa première pose ne vaut pas mieux que le hasard. |
| B4 | 0,26 arbre (0,22 à 0,30) | Meilleur, mais loin de zéro. |

Ce que ce tir établit, et ce qu'il n'établit pas :

- Le Jaguar, la Matamata et le Boto sont de bonnes poses que les bots ne prennent presque jamais (1 à 15 % des cas) : c'est un défaut des bots, pas des tuiles.
- Poser sur le Tapir, l'Atèle, l'Ara ou l'Ibijau fait perdre en moyenne : dans ces positions, leur pouvoir ne vaut pas le pion qu'il immobilise.
- Les positions du bot témoin sont inhabituelles, et B4 y répond hors de son équipe. Le regret de B3 et de B4 doit être remesuré sur des positions de vraies parties (`--positions-par`) avant de conclure sur les bots.
- B1, B2 et B3 choisissent la même première pose dans tous les cas observés : l'échelle de niveaux ne les distingue pas sur cette décision.

### Deux tirs sur des positions de vraies parties (23 déc. 2026)

Positions jouées par B4, pour corriger la réserve du premier tir.

| Tir | Suite jouée par | Cas | Regret du hasard | Regret de B3 | Regret de B4 |
| --- | --- | --- | --- | --- | --- |
| `tir/epreuve-pose-1` (positions du témoin) | B3 | 879 | 0,37 | 0,38 | 0,26 |
| `tir/epreuve-pose-2-positions-b4` | B3 | 812 | 0,31 (0,26 à 0,36) | 0,33 (0,27 à 0,38) | 0,12 (0,08 à 0,16) |
| `tir/epreuve-pose-3-suite-b4` | B4 | 283 | 0,14 (0,06 à 0,22) | 0,10 (0,02 à 0,18) | 0,10 (0,03 à 0,18) |

Ce que ces tirs établissent :

- **La première pose de B3 ne vaut pas mieux que le hasard**, y compris sur des positions de vraies parties (0,33 contre 0,31 arbre de regret).
- **L'enjeu de la première pose dépend de ce qui la suit.** Avec des partenaires qui jouent comme B3, une pose au hasard coûte 0,3 arbre. Avec des partenaires qui jouent comme B4, elle ne coûte plus que 0,14 arbre : la suite rattrape presque tout.
- **L'écart entre B3 et B4 ne vient donc pas de la première pose.** B4 marque environ 9 arbres de plus que B3 par partie ; la première pose n'en explique qu'une petite part. Le reste se joue dans la seconde pose (construction comprise) et à l'Accalmie, que l'épreuve ne juge pas encore.
- **Les Gardiens, sur des positions réalistes.** Aucun n'est « souvent la meilleure pose ». Le Jaguar et l'Iguane le sont dans 37 à 50 % des cas, sans avantage établi. Le Tapir reste une mauvaise pose (−0,44 arbre, de −0,74 à −0,15). Les bonnes poses du premier tir (Jaguar, Matamata, Boto) tenaient en partie aux positions du bot témoin.
- **Le Rêve de l'Activiste** est souvent la meilleure première pose (+0,46 arbre avec B3 pour partenaire).

Conséquence pour la correction des bots : étendre d'abord l'épreuve à la seconde pose et à l'Accalmie, pour savoir où sont les arbres perdus, puis corriger là où l'enjeu est le plus fort.

### Épreuve refaite avec l'outil corrigé (banc commun version 3, 23 déc. 2026)

Tir `banc-v3-labo-mesure` : positions du bot témoin, suite jouée par le bot attentif recalé, 800 positions à parts égales entre les tailles de table, 919 cas, 16 mondes par cas.

| Bot | Regret par première pose |
| --- | --- |
| B0 (hasard) | 0,17 arbre (0,13 à 0,20) |
| B3 recalé | 0,16 arbre (0,12 à 0,20) |
| B4 | 0,10 arbre (0,06 à 0,13) |

- Ces chiffres ne se comparent pas à ceux des tirs précédents : l'enveloppe est corrigée, la suite est jouée par le bot attentif recalé, et les positions sont réparties par taille de table.
- Le constat principal tient : la première pose du bot attentif ne vaut pas mieux que le hasard ; celle du bot expert vaut un peu mieux (0,06 arbre par pose).
- Ce petit avantage ne se retrouve pas en partie entière. Un bot attentif recalé dont un seul type de décision est confié au bot expert ne marque pas plus (96 parties, tirages appariés) : première pose +0,2 arbre (de −0,9 à +1,3), Accalmie −0,4 (de −1,3 à +0,4), choix d'un pouvoir 0,0 (de −0,8 à +0,7).

**Sur des positions de vraies parties** (tir `epreuve-positions-b3` : positions et suite jouées par le bot attentif recalé, 800 positions, 1 078 cas) :

| Bot | Regret par première pose |
| --- | --- |
| B0 (hasard) | 0,13 arbre (0,10 à 0,16) |
| B3 recalé | 0,12 arbre (0,09 à 0,15) |
| B4 | 0,10 arbre (0,08 à 0,13) |

- **L'enjeu de la première pose est faible** quand la suite est bien jouée : une pose prise au hasard ne coûte que 0,13 arbre. Les trois bots sont au même niveau sur cette décision.
- **Le bot attentif recalé pose trop souvent sur une tuile active en 1re vague.** Il choisit le Jaguar, le Boto, le Tamanoir ou le Rêve de la Guerrière dans 70 à 75 % des cas où c'est permis, alors que c'est la meilleure pose dans 14 à 25 % des cas. Le coût reste faible (0,1 à 0,2 arbre par pose).
- **Tuiles, en première pose.** Souvent la meilleure pose : l'Iguane seulement (+0,18 arbre, de +0,07 à +0,28). Rarement : la Harpie, le Tapir, l'Anaconda (−0,36), l'Ibijau, le Tamanoir, la Termitière (−0,38), le Bivouac, trois Rêves (Activiste, Cheffe, Petite Fille), l'Esprit et l'Aïeule. Les autres sont partagées ; six tuiles ont trop peu de cas.
- Ce classement juge la pose de 1re vague sur une tuile déjà bâtie, pas l'intérêt de la bâtir : l'état des lieux (`examen`) reste la mesure de la valeur d'un pouvoir.

## Lot 3 — première correction des bots : le bot attentif (23 déc. 2026)

**Le défaut.** Le barème du bot attentif notait la forêt beaucoup trop haut face aux tuiles : sur des positions de vraies parties, sa meilleure pose en forêt recevait 61 points et valait 0,6 arbre de moins que la meilleure pose ; un Rêve actif recevait 36 points et était le plus souvent la meilleure pose. D'où un bot qui ne bâtissait presque jamais 22 tuiles sur 30.

**La correction.** Un seul réglage, `tile_calibration` : les poses sur tuile dont la note reste positive sont remontées de 100 points ; une pose notée zéro ou moins (tuile au pouvoir éteint, par exemple) reste sous la forêt. Une pose pénalisée mais encore positive est remontée aussi : c'est ce qui laisse le bot ouvrir une tuile au dernier moment. Il s'applique au profil attentif (B3) et aux quatre styles bâtis sur lui (Jardinier, Saboteur, Contrôleur, Étouffeur). B1 et B2 sont inchangés : un débutant qui défend sa forêt est voulu.

**Le choix de la valeur.** Balayage sur les 394 départs, tirages appariés, écart au bot d'origine :

| Recalage | 20 | 40 | 60 | 90 | 120 | 200 | 1000 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Écart en arbres | +7,1 | +8,5 | +9,2 | +9,8 | +10,0 | +9,6 | +9,6 |

Le gain plafonne entre 90 et 120 ; la valeur 100 est au milieu du plateau. La validation se fait sur d'autres tirages (banc commun).

**Un défaut de symétrie découvert au passage.** Deux options du moteur (`ALTERER`, `SOURCE_PARCELLE`) échappaient à la clé de départage canonique : à égalité de note, le choix dépendait du numéro de siège, donc de l'orientation de la table. Le défaut existait déjà, pour tous les bots, mais ne se voyait pas tant que ces options étaient rarement jouées. Corrigé dans `_canonical_choice_key` ; un test couvre dix tables et leurs rotations.

**Résultats après correction** (labo, tirages appariés) :

- Face au bot expert : +0,45 arbre (de −0,01 à +0,92) sur 768 paires. Le bot attentif recalé fait jeu égal avec B4, pour environ dix fois moins de calcul. Il finit moins souvent avant le Tour 7 (22 % contre 34 %).
- État des lieux des tuiles : 29 tuiles sur 30 sont bâties dans plus d'un quart des parties (contre 8 avant). Seul le Toucan reste rare (22 %).
- Les pouvoirs deviennent mesurables avec ce bot. Utiles : Harpie (+1,6), Cheffe (+1,6), Activiste (+1,5), Bivouac (+1,4), Iguane, Jardins (+1,0), Petite Fille (+0,7). Nuisibles : Termitière (−1,7), Guêpier (−1,0), Ruche (−1,0), Tapir (−0,6).

**Validation sur d'autres tirages** (banc commun, taille complète, avant `tir/banc-avant-correction-2` et après `tir/banc-apres-recalage-b3`, mêmes parties) :

| Niveau | Avant | Après | Écart, partie par partie |
| --- | --- | --- | --- |
| B0, B1, B2 | 17,9 / 19,9 / 21,6 | identiques | 0 |
| B3 | 25,2 arbres | 35,8 | +10,6 (de +9,9 à +11,3) |
| B4 | 34,7 | 34,7 | −0,01 (une partie sur 394 change, par la clé de départage) |

B3 passe de 2,2 à 7,2 tuiles bâties par partie, et de 2 % à 23 % de fins avant le Tour 7. Il coûte un peu plus de calcul qu'avant (14 parties par seconde et par cœur contre 23), et reste environ sept fois plus rapide que B4.

**Ce que cela dit du jeu, à vérifier par l'auteur.** Sur les 394 départs, le bot attentif recalé, qui joue les tuiles avant la forêt, garde plus d'arbres debout que le bot d'origine (31,0 contre 24,4) et en fait repousser davantage (4,7 contre 1,4). Même en ne posant jamais en forêt quand une bonne tuile s'offre (recalage de 1000), il perd à peine (+9,6 arbres au lieu de +10,0). Pour ces bots, jouer les tuiles domine la défense directe. Trois Nids et le Tapir coûtent des arbres quand leur pouvoir est actif, avec B3 comme avec B4 (signe identique, ampleur moindre chez B4).

**Tests existants ajustés**, parce qu'ils fixaient l'ancienne préférence pour la forêt : `test_defi_01` (lecture des menaces : le barème y est pris sans recalage), `test_coordination_vague2` (le repli de l'ouvreur seul peut viser une autre tuile). Les parties témoins de la famille « bots » changent pour B3 et les quatre styles (16 sur 55) ; la famille « moteur » est identique.

**Reste à faire sur les bots :** voir la section suivante pour le bot expert ; puis l'épreuve à refaire avec l'enveloppe corrigée.

## Lot 3 — deuxième correction des bots : cloisonnement et bot expert (23 déc. 2026)

**Une fuite d'information entre joueurs, corrigée.** Un même objet joue tous les sièges. Le barème des bots heuristiques gardait en mémoire la valeur d'une tuile sans noter pour quel joueur elle avait été calculée. Or cette valeur dépend du tirage secret du joueur. Le premier joueur interrogé à chaque vague transmettait donc aux suivants une valeur tirée de son propre tirage : exactement l'échange que le jeu interdit pendant la pose muette. La mémoire est maintenant tenue par siège. Effet sur le score de B3 : nul (−0,04 arbre, de −0,24 à +0,16, sur 394 parties), mais 38 % des parties changent. B3 y perd un peu de débit.

**Le bot expert « planifiait-il comme si les joueurs se parlaient » ? Mesuré : non.** Après l'ouverture des paravents, B4 calculait un plan pour toute la table et le suivait siège après siège. Chaque joueur calcule désormais son propre plan et ne suit que le sien. Sur 96 parties, aucune ne change : à information publique, chaque joueur retrouvait seul le même plan. Le défaut annoncé dans ce plan n'existait donc pas à cet endroit ; la séparation par joueur est gardée, parce qu'elle rend la propriété vraie par construction.

**Ce qui reste une entente possible : l'appariement en passe de confirmation.** Pour bâtir à deux sans chassé-croisé, tous les bots appliquent la même règle : quand un joueur a ouvert seul une tuile, le joueur libre le mieux placé dans la priorité des collisions (Gouverneur, Voisin, ordre universel) le rejoint. C'est une convention commune, pas une règle du jeu.

**Décision de l'auteur (23 déc. 2026) : garder la convention et mesurer les deux.** Elle reste le comportement par défaut de tous les bots. Un réglage, `pairing_convention`, permet de jouer sans elle ; le labo l'expose par deux profils, `B3_SANS_APPARIEMENT` et `B4_SANS_APPARIEMENT`, identiques à B3 et B4 pour tout le reste.

Sans la convention, il ne reste que ce que chacun déduit des règles : deux joueurs qui ont ouvert la même tuile restent ; au-delà de deux, la priorité des collisions dit qui reste ; les Humains bâtissent seuls un Rêve au Tambour ; un joueur resté seul sur une tuile reçoit la consigne de se replier, puisque personne n'est désigné pour le rejoindre. Le bot expert suit toujours cette consigne et imagine ses partenaires avec le même réglage que lui. Le bot attentif recalé ne la suit qu'à moitié aux trois premiers tours : la tuile garde une note positive, que le recalage fait passer devant la forêt (voir la relecture indépendante).

| Sans la convention, tirages appariés | Bot attentif recalé | Bot expert |
| --- | --- | --- |
| Écart au labo (tailles de table à parts égales) | −0,03 arbre (de −0,17 à +0,11), 768 paires | −2,46 arbres (de −2,75 à −2,17), 1 536 paires, tir `appariement-b4` |
| Écart sur les départs du banc | +0,25 (de +0,05 à +0,46), 394 parties | −3,2 (de −5,1 à −1,2), 48 parties |
| Tuiles bâties par partie | 7,5 → 7,0 | 4,7 → 2,5 |
| Fins avant le Tour 7 | 21 % → 23 % | 35 % → 22 % (labo) |

- **Bot attentif : la convention ne rapporte rien.** Ses joueurs notent le plateau de la même façon et visent souvent la même tuile sans se concerter, y compris au dernier moment : il perd une demi-tuile par partie, pas d'arbre. Sur les tirages du banc, le relecteur trouve +0,04 arbre (de −0,20 à +0,27).
- **Bot expert : la convention vaut 2,5 arbres.** Sachant que personne ne viendra le rejoindre, il n'ouvre presque plus de tuile : il en bâtit moitié moins. Sans la convention, il marque environ 30,3 arbres au labo, contre 32,5 pour le bot attentif : l'écart entre les deux familles passe de presque rien à 2 arbres.
- **Ce que « sans » veut dire.** C'est une borne basse : personne ne rejoint jamais un joueur resté seul. Une table humaine sans discussion se situe entre les deux chiffres.
- **Limite.** Des bots identiques ouvrent la même tuile plus souvent que des joueurs différents : la coordination spontanée mesurée ici est flattée, surtout pour le bot attentif.
- **Essayé et abandonné pour le bot attentif :** un recalage des tuiles différent en 1re vague (de 40 à 150 au lieu de 100 : de +0,04 à +0,10 arbre, non établi ; à 0 : −3,0 arbres). La valeur unique de 100 est sur un plateau dans les deux vagues.
- **Mesure précédente, remplacée.** Une première version coupait toute la règle d'appariement, y compris pour deux joueurs ayant ouvert la même tuile, mais laissait le bot expert imaginer que ses partenaires s'appariaient encore : −0,10 arbre pour le bot attentif (5,4 tuiles) et −1,41 pour le bot expert. Elle sous-estimait l'effet pour le bot expert. Sans passe de confirmation du tout (hors règle, décision 12) : −1,17 et −2,40.

**Où le bot expert perdait des arbres.** Des bots hybrides (B4 partout, sauf un type de décision confié au bot attentif recalé) montrent que B4 ne jouait mieux que lui nulle part, et moins bien sur un point :

| Décision confiée au bot attentif recalé | Écart au B4 pur (96 parties) |
| --- | --- |
| Première pose | +0,4 (de −0,9 à +1,7) |
| Seconde pose | −0,2 (de −1,4 à +1,1) |
| Accalmie | 0,0 (de −0,8 à +0,8) |
| Choix d'un pouvoir | +1,0 (de −0,0 à +2,1) |
| Dé des Oiseaux | +0,4 (de −0,1 à +0,8) |

Cause, pour les pouvoirs : B4 n'examinait que 8 options au plus (l'Activiste en offre jusqu'à 19) et les triait sur l'état d'avant le combat, qui ne dit pas ce que le choix va sauver.

**Première correction : le choix d'un pouvoir.** B4 examine toutes les options (24 au plus) et note chacune après avoir joué la fin de l'Engagement et l'Assaut. Sur les 96 parties qui avaient servi à chercher le défaut : +0,73 arbre (de +0,17 à +1,29). Sur d'autres tirages (banc commun, 394 parties) : +0,15 (de −0,08 à +0,38). **Le gain n'est donc pas confirmé** : le premier chiffre était flatté par le fait d'avoir essayé plusieurs pistes sur les mêmes parties. La correction est gardée parce qu'elle répare un défaut de construction (des options écartées sans être essayées) et ne coûte rien de mesurable, mais elle ne compte pas comme un progrès établi.

**Deuxième correction : le premier tri des poses.** Avec 4 tirages possibles en tête, B4 écartait la moitié de ses candidats de pose sur la foi d'un seul. Il les trie maintenant sur 2. Mesuré en une seule fois sur des tirages neufs (768 paires, tir `exp-b4-elagage2`) : +0,45 arbre (de +0,18 à +0,73). Sur les tirages du banc (394 parties) : +0,08 (de −0,29 à +0,45). Les deux mesures réunies donnent environ +0,3 arbre (de +0,1 à +0,5) : un petit gain, établi de justesse. B5, qui triait déjà sur 2, ne change pas.

**Essayé sur 768 paires et abandonné :** ajouter aux candidats de B4 la pose que choisirait le bot attentif recalé (+0,06, de −0,13 à +0,26) ; lui faire choisir le dé des Oiseaux comme le bot attentif (+0,13, de −0,09 à +0,35). Les deux pistes semblaient prometteuses sur 96 parties (+0,4) : même leçon.

**Ce qui n'a pas marché, et pourquoi c'est instructif.**

- Donner à B4 plus de candidats de pose (8 au lieu de 6) : −0,5 (non établi). Grossir les poids des tuiles dans sa note des positions : −0,9 à −1,6.
- Faire croire à B4 que ses partenaires jouent comme le bot attentif recalé : −4,4 arbres (de −6,5 à −2,2) sur 48 parties, et 2,4 tuiles bâties au lieu de 4,9. Chaque joueur compte alors sur les autres pour jouer les tuiles, et personne ne le fait. Sans échange, un joueur qui suppose ses partenaires habiles se décharge sur eux : c'est un effet du jeu sans entente, pas seulement des bots.

**État des bots à recherche** (banc commun, 394 parties, mêmes tirages pour tous, tirs `banc-v2-labo-mesure` et `banc-v3-labo-mesure`, échelles identiques) :

| Niveau | Score | Fins avant le Tour 7 | Tuiles bâties | Parties par seconde et par cœur |
| --- | --- | --- | --- | --- |
| B0, B1, B2 | 17,9 / 19,9 / 21,6 arbres | 0,5 / 0 / 1,3 % | 0,6 / 0 / 1,3 | 256 / 79 / 38 |
| B3 recalé | 35,6 | 22 % | 7,3 | 13 à 22 |
| B4 | 34,9 | 29 % | 5,4 | 2,1 à 3,2 |
| B5 | 34,9 | 27 % | 5,1 | 1,4 à 2,3 |

Le débit varie d'un tir à l'autre avec la machine que GitHub attribue ; les scores, eux, sont identiques.

- B3 recalé et B4 font jeu égal : +0,72 arbre pour B3 sur ces tirages (de +0,10 à +1,35), mais −0,3 sur ceux de la version 4 du banc (voir la relecture indépendante).
- B5 ne fait pas mieux que B4 : −0,03 (de −0,62 à +0,56), pour un tiers de calcul en plus.

La recherche n'ajoute donc rien au barème recalé, à ces budgets de calcul. La limite est la qualité de la note des positions et du modèle de partenaires, pas le nombre de coups examinés. Les bots à recherche restent utiles comme seconde famille, qui joue autrement (moins de tuiles, plus de fins anticipées) : deux familles d'accord valent mieux qu'une. Les rendre réellement plus forts demande une note des positions apprise et un modèle de partenaires cohérent : c'est un chantier à part, à décider après le pré-tir.

**Défaut du banc commun corrigé (version 3).** Dans les versions 1 et 2, l'épreuve s'arrêtait au bout de 120 secondes : 80 positions jouées sur 800 dans le dernier tir. Le nombre de cas dépendait donc de la machine, ce qui contredit le principe du banc. L'échelle des niveaux n'était pas touchée.

## Relecture indépendante du lot 3 (23 déc. 2026)

Un relecteur qui n'avait pas vu le travail se faire a cherché les défauts du lot 3 par des essais (161 commandes, copie jetable du dépôt). Rien de bloquant : les bots par défaut jouent comme avant, l'enveloppe de l'épreuve est exacte (984 mondes vérifiés), le banc est déterministe et se porte sur une autre branche, les symétries tiennent. Douze défauts ont été relevés ; voici ce qu'il en est fait.

| Défaut relevé | Suite donnée |
| --- | --- |
| Le recalage de 100 points passe par-dessus les pénalités du barème. Aux trois premiers tours, un joueur resté seul sur une tuile, à qui la consigne dit de se replier, reste une fois sur deux ; des tuiles que personne n'avait ouvertes sont ouvertes au dernier moment. Le profil « sans appariement » du bot attentif ne faisait donc pas ce que ce plan disait. | Comportement gardé : le corriger coûte 0,8 arbre (de 0,5 à 1,2), parce que deux joueurs qui visent la même tuile au dernier moment la bâtissent une fois sur deux. Le plan et le code décrivent maintenant ce que fait le bot. La conclusion ne change pas : avec ou sans convention, même score. |
| L'épreuve ne retient qu'un tiers des sièges à étudier, et pas au hasard : 2 sièges sur 31 pour les Oiseaux à deux dés, aucun quand deux événements publics ou plus se produisent, 16 sur 96 aux tables de 6. | Dit dans le résultat (sièges retenus par taille de table) et dans la méthode. Le biais sur les regrets n'est pas établi. Élargir l'échantillon demande de tirer les mondes sous condition, ce qui reste à faire. |
| Le regret « sans biais » ne l'était pas : la meilleure pose, choisie sur la moitié des mondes, est en moyenne moins bonne que la vraie. Regret du hasard affiché 0,19 pour 0,28 de vrai sur un échantillon. | Le regret et l'avantage d'une tuile sont donnés entre un plancher et un plafond ; les verdicts prennent la borne défavorable. Les écarts entre bots étaient et restent sans biais. |
| « Meilleure pose % » comptait les égalités contre la tuile (20 % au lieu de 35 %). | Corrigé : à égalité avec la meilleure pose, la tuile compte parmi les meilleures. |
| Sept défauts introduits exprès dans une copie ne faisaient échouer aucun test. | Tests renforcés ; neuf défauts introduits exprès font maintenant chacun échouer un test. |
| La comparaison de deux bancs acceptait des épreuves aux réglages différents, taisait un niveau absent d'un côté, plantait sur un fichier tronqué. | Corrigé. |
| Les bots étaient interrogés avec la vue d'après l'Écoute, pas celle du moment de la pose (réponse différente du bot expert dans un cas sur trois, équivalente en moyenne). | Corrigé : la vue exacte est utilisée. |
| L'épreuve dépassait le budget local avec une suite jouée par le bot expert ; le script du banc lançait la taille `court` par défaut. | L'épreuve refuse une suite lente hors VM ; le banc lance `essai` par défaut. |
| Les tailles `essai` et `court` du banc confondaient taille de table et difficulté. | Corrigé : les deux difficultés alternent dans chaque taille. |
| La mémoire du bot attentif n'était jamais vidée : un même objet rejouant une seconde partie changeait 29 parties sur 120. Aucun outil ne le faisait. | Vidée au début de chaque partie ; parties témoins inchangées. |
| Le banc mesurait mal les deux bornes (forêt sans défense, paravents ouverts), hors de son échelle par défaut. | Corrigé. |
| Empreinte du code sans le catalogue, paramètre inutile, positions situées après une fin anticipée (8 à 17 % avec un bot du panel). | Corrigé : ces positions sont écartées. |

**Banc commun, version 4 : la référence de la branche** (tir `banc-v4-labo-mesure`, taille `complet`, PyPy, 995 s sur 4 cœurs ; résultat versionné dans `data/digests/banc_labo-mesure.json`) :

| Niveau | Score | Fins avant le Tour 7 | Tuiles bâties |
| --- | --- | --- | --- |
| B0 hasard | 17,9 arbres | 1 % | 0,6 |
| B1 débutant | 20,3 | 0 % | 0 |
| B2 familial | 22,0 | 1 % | 1,2 |
| B3 attentif recalé | 35,4 (de 34,5 à 36,3) | 23 % | 7,4 |
| B4 expert | 35,7 (de 34,7 à 36,7) | 34 % | 5,2 |
| B5 quasi optimal | 34,6 (de 33,7 à 35,6) | 27 % | 5,1 |

- **B3 et B4 font jeu égal.** Sur les tirages de la version 3, B3 était devant de 0,7 arbre ; sur ceux de la version 4, B4 est devant de 0,3. La part de la chance (9 216 parties) donne −0,6 point de forêt pour B4, non établi. L'écart « établi de justesse » noté plus haut tenait aux tirages : il est retiré.
- **Épreuve de la première pose** (positions du bot témoin, 911 cas retenus sur 2 716 sièges à étudier : 72 % des sièges à 3 joueurs, 45 % à 4, 28 % à 5, 17 % à 6). Regret par pose, du plancher au plafond : hasard de 0,17 à 0,37 arbre ; B3 de 0,16 à 0,35 ; B4 de 0,10 à 0,29.
- **Sur des positions de vraies parties** (tir `epreuve-v3-positions-b3`, 900 cas sur 2 866 sièges) : hasard de 0,13 à 0,33 ; B3 de 0,13 à 0,32 ; B4 de 0,11 à 0,31. Les trois bots sont au même niveau sur la 1re pose ; son enjeu est de 0,1 à 0,3 arbre. Avec les verdicts durcis, deux tuiles seulement sont « rarement la meilleure pose » (le Tamanoir et la Termitière), aucune n'est « souvent la meilleure », 19 sont partagées et 8 ont trop peu de cas : la liste plus longue donnée plus haut venait de l'ancien comptage des égalités.

Un pion perdu de plus a été regardé au passage : le bot attentif ouvre parfois une tuile que personne ne peut rejoindre (0,9 pion par partie) ; l'en empêcher ne change pas le score (−0,03 arbre, de −0,07 à +0,02), le comportement est laissé.

## Lot 4 — part de la chance (23 déc. 2026)

`uv run python scripts/labo.py chance` (module `campaigns/chance.py`, fichier neuf).

**Le plan.** Une table est un cercle de Peuples et une difficulté. Sur chaque table, 4 pioches et 4 lancers de dés sont croisés, et chaque rencontre est jouée 2 fois avec des graines de bot différentes : 32 parties par table et par niveau. Le moteur lit la pioche (ordre du sac et des mains) et les dés séparément ; la même pioche se rejoue donc avec d'autres dés sans toucher au moteur. Les tailles de table et les difficultés pèsent autant. Les intervalles viennent d'un rééchantillonnage des tables ; celui de l'écart entre compositions vient d'une loi du khi-deux.

**Ce que la mesure sépare.**

- La chance du jeu, à table fixée, partagée entre la pioche seule, les dés seuls et leur rencontre.
- Le bruit propre au bot : ce qui change quand on rejoue le même tirage. Sans cette séparation, plus de la moitié de la « chance » de B1 et B2 serait en réalité leur propre hasard.
- L'écart entre compositions, corrigé du bruit de tirage.
- Entre deux niveaux : l'écart, la probabilité que le plus fort fasse mieux, le nombre de parties pour le voir.

**Résultats** (tir `chance-b2-b3-b4` : 96 tables, 9 216 parties sous PyPy, 403 s ; B1 vient d'une mesure locale sur 48 tables ; scores en points de forêt, c'est-à-dire en % des arbres du départ) :

| | B1 débutant | B2 familial | B3 attentif recalé | B4 expert |
| --- | --- | --- | --- | --- |
| Score moyen | 38,0 % | 41,2 % | 66,0 % | 65,4 % |
| Chance d'une partie, à table fixée | ±5,6 points | ±6,6 (de 6,1 à 7,1) | ±11,4 (de 10,8 à 12,0) | ±8,7 (de 8,1 à 9,4) |
| soit, à 4 joueurs | ±2,7 arbres | ±3,1 | ±5,3 | ±3,9 |
| Pioche / dés / rencontre | 49 / 9 / 42 % | 46 / 14 / 41 % | 36 / 6 / 58 % | 50 / 10 / 40 % |
| Si toute partie allait au Tour 7 | ±5,6 | ±6,4 | ±10,1 | ±7,8 |
| Bruit propre au bot | ±6,3 | ±7,4 | 0 | ±8,3 (de 7,9 à 8,7) |
| Écart entre compositions | ±1,1 (de 0 à 2,5) | ±2,2 (de 1,2 à 3,2) | ±5,8 (de 4,6 à 7,3) | ±5,7 (de 4,6 à 7,1) |
| Normal / Difficile | 41,8 / 34,1 % | 46,0 / 36,3 % | 71,6 / 60,5 % | 72,3 / 58,5 % |
| 3 / 4 / 5 / 6 joueurs | 37,5 / 38,0 / 37,8 / 38,6 % | 39,6 / 41,2 / 42,1 / 41,8 % | 64,4 / 66,6 / 67,0 / 66,0 % | 64,1 / 66,6 / 65,5 / 65,3 % |

| Entre niveaux | Écart | Rapporté à la chance | Le plus fort fait mieux | Parties par équipe pour le voir |
| --- | --- | --- | --- | --- |
| B1 → B2 | +2,7 points (+1,5 arbre) | 0,45 fois | 58 % des parties | 175 |
| B2 → B3 | +24,8 points (+12,3 arbres) | 2,7 fois | 94 % | 3 |
| B3 → B4 | −0,6 point (de −1,8 à +0,3) | 0 | 47 % | plus de 5 000 |

Part de chance sur l'échelle B2, B3, B4 : 38 % (de 36 à 41) de la variance du score ; le reste est le niveau des joueurs. Sous CPython et sous PyPy, les chiffres de B2 et B3 concordent (±11,5 puis ±11,4 points pour B3).

**Lecture, à vérifier par l'auteur.**

- Pour une équipe qui joue bien, la chance déplace le score d'environ 5 arbres à 4 joueurs. Elle vient surtout de la rencontre entre la machine piochée et le dé, très peu des dés seuls.
- La difficulté coûte 11 à 14 points de forêt à une bonne équipe. La taille de table ne change presque rien (64 à 67 %).
- À taille et difficulté égales, les compositions de Peuples s'écartent de 6 points pour une bonne équipe, avec le bot attentif comme avec le bot expert : la moitié de ce que fait la chance d'une partie.
- Les fins anticipées ajoutent peu de variance (11,4 contre 10,1 points).
- Le bot expert ne rejoue pas deux fois la même partie : sur un même tirage, son score varie de ±8 points, autant que sous l'effet de la chance. Ses mesures demandent donc plus de parties que celles du bot attentif, qui est entièrement déterministe.
- L'échelle des bots n'a qu'une vraie marche : B1 et B2 ne se distinguent qu'en 175 parties, B2 et B3 en 3, B3 et B4 jamais. Il manque des niveaux intermédiaires pour dire si le jeu récompense les progrès pas à pas.

**Limites.** La chance est mesurée avec des bots : un joueur humain a aussi son propre « bruit ». La part de chance dépend de l'échelle choisie. Le plan croise la pioche et les dés de toute la partie, pas tour par tour : il ne dit pas encore à quel tour le sort se joue.

## Lot 4 — synergies entre tuiles (23 déc. 2026)

`uv run python scripts/labo.py synergies` (module `campaigns/synergies.py`, fichier neuf).

**L'indice.** Pour deux tuiles A et B, sur tirages identiques : score avec les deux pouvoirs, moins score avec A seul, moins score avec B seul, plus score sans aucun des deux. Positif : synergie. Négatif : redondance. « Sans » veut dire pouvoir éteint (la tuile se bâtit et repousse toujours).

**Le plan retenu : ordre 2 autour du jeu complet.** Dans chaque bloc (une table, un tirage) on joue le jeu complet, chaque tuile éteinte, chaque paire éteinte, et tous les pouvoirs éteints. Le jeu complet et les parties à une tuile éteinte servent à toutes les paires de la table : 80 parties donnent les 66 indices d'une table à 6 joueurs. Chaque indice est mesuré dans le jeu complet, sans modèle. Le même bloc donne la valeur de chaque pouvoir et celle de tous les pouvoirs ensemble.

**Écart avec la note.** La note proposait un dépistage par masques aléatoires (chaque tuile éteinte une fois sur deux), puis un plan 2 × 2 sur les paires fortes. Essayé d'abord : à coût égal, la précision est du même ordre, mais les masques mesurent l'interaction moyenne quand les autres tuiles sont éteintes une fois sur deux, pas celle du jeu réel, et demandent un modèle. Le plan d'ordre 2 mesure directement la bonne quantité. La seconde étape de la note est gardée : les paires les plus fortes sont rejouées en plan 2 × 2 sur des tirages neufs.

**Garde-fous statistiques.** Intervalles tirés de la dispersion entre blocs ; taux de fausses découvertes tenu à 10 % sur les paires jugées (Benjamini-Hochberg) ; une paire vue dans moins de 6 blocs n'est pas jugée ; confirmation sur d'autres tirages. Une tuile déjà éteinte par le jeu a un indice exactement nul (test).

**Coût.** Un passage sur toutes les tables coûte environ 14 000 parties (288 blocs). Les paires rares ne partagent que 16 tables : pour les connaître à ±0,5 arbre il faut six passages, soit un tir à la demande d'un quart d'heure avec le bot attentif. En local, la commande sert à une paire (`--paire`) ou aux paires d'une tuile (`--tuiles`).

**Dépistage complet** (tir `synergies-b3` : bot attentif recalé, 1 728 blocs, 91 680 parties sous PyPy, 11 min ; les 435 paires jugées, précision médiane ±0,4 arbre) :

| Paire | Dépistage | Plan 2 × 2 sur tirages neufs (192 blocs) | Verdict |
| --- | --- | --- | --- |
| Rêve de l'Activiste × Rêve de la Cheffe | −2,9 arbres | −2,2 (de −2,9 à −1,4) | Redondance |
| Harpie × Iguane | −2,2 | −1,2 (de −1,9 à −0,5) | Redondance |
| Iguane × Bivouac | −2,2 | −1,1 (de −1,7 à −0,4) | Redondance |
| Iguane × Termitière | −1,6 | −1,1 (de −1,8 à −0,3) | Redondance |
| Tapir × Boto | −1,6 | −0,3 (de −0,9 à +0,3) | Non confirmée |
| Anaconda × Activiste | −0,6 | −0,3 (de −0,9 à +0,2) | Non confirmée |
| Boto × Ibijau | +0,9 | +0,4 (de −0,1 à +0,9) | Non confirmée |
| Téju × Bivouac | +0,5 | +0,2 (de −0,2 à +0,5) | Non confirmée |

Le dépistage établissait 8 redondances et 4 synergies au taux de fausses découvertes de 10 %. Les huit paires les plus fortes ont été rejouées : quatre redondances tiennent, aucune synergie. Restent à rejouer : Termitière × Bivouac (−1,8), Matamata × Activiste (−0,6), Téju × Termitière (+0,4), Boto × Colibri (+0,5).

**Lecture, à vérifier par l'auteur.**

- **Aucune synergie entre deux pouvoirs n'est établie** pour le bot attentif. Les interactions confirmées sont toutes des redondances.
- **L'Iguane fait double emploi** avec trois tuiles (Harpie, Bivouac, Termitière), d'un arbre environ chaque fois ; un premier regard local l'avait aussi sorti avec le Jaguar. Les deux Rêves de l'Activiste et de la Cheffe se recouvrent de deux arbres.
- **Les pouvoirs se remplacent.** Tous les pouvoirs d'une table valent ensemble 7,0 arbres (de 6,7 à 7,2). Retirés un par un du jeu complet, ils ne coûtent au total que 2,5 arbres (de 1,8 à 3,2) : quand un pouvoir manque, les pions vont sur un autre. L'écart (−4,4 arbres, de −5,0 à −3,8) est la redondance d'ensemble.
- **Valeur de chaque pouvoir dans le jeu complet** (même signe et même ordre que l'état des lieux) : Harpie +1,8, Cheffe +1,7, Bivouac +1,6 en tête ; Guêpier −0,6, Tapir −0,9, Termitière −1,1 en queue.
- **Leçon de méthode.** Entre le dépistage et la seconde mesure, tous les indices retenus ont fondu d'un quart à quatre cinquièmes : la confirmation sur d'autres tirages n'est pas une précaution de forme.

**Limites.** Un seul bot (le bot expert, plus lent et plus bruité, demande un tir de plusieurs heures). Les indices sont des moyennes sur les tables où la paire est présente : une paire peut se renforcer sur une table et se gêner sur une autre.

## Lot 4 — apport de chaque Peuple (23 déc. 2026)

`uv run python scripts/labo.py apport` (module `campaigns/apport.py`, fichier neuf).

**Le plan.** Dans chaque bloc (une table, un tirage), toutes les équipes mixtes sont jouées : chaque Peuple est tenu par le bot fort ou par le bot neutre, soit 8 à 64 parties selon la taille de la table. La valeur de Shapley d'un Peuple est le gain moyen de la table quand ce Peuple passe du jeu neutre au jeu fort, toutes les compositions du reste de l'équipe étant pesées équitablement. Les valeurs d'une table ont pour somme exacte l'écart entre l'équipe toute forte et l'équipe toute neutre. Le « poids » rapporte l'apport d'un Peuple à la part équitable (le gain de la table divisé par le nombre de joueurs).

Le même bloc donne, dans le jeu fort : ce que valent les pouvoirs des tuiles que le Peuple gouverne, et les arbres restés debout sur son rayon.

**Résultats** (quatre mesures, 30 000 parties : bot attentif recalé contre trois bots neutres, puis bot expert contre B1 en tir à la demande `apport-b4`) :

| Peuple | B3 / B1 | B3 / B2 | B3 / hasard | B4 / B1 | Pouvoirs de ses tuiles (B3 ; B4) | Arbres debout sur son rayon |
| --- | --- | --- | --- | --- | --- | --- |
| Humains | 2,35 (+7,8 arbres) | 1,44 (+4,3) | 1,84 (+6,8) | 2,12 (+6,9) | +2,0 ; +3,7 arbres | 6,7 sur 11 |
| Reptiles | 1,00 (+3,2) | 1,11 (+3,2) | 1,13 (+4,1) | 1,29 (+3,8) | non établi | 7,7 |
| Insectes | 0,85 (+2,4) | 0,99 (+2,6) | 0,82 (+2,7) | 0,65 (+1,8) | non établi | 5,2 |
| Entités | 0,65 (+1,9) | 0,97 (+2,6) | 0,64 (+2,1) | 0,84 (+2,6) | non établi ; +1,9 | 6,7 |
| Oiseaux | 0,61 (+1,8) | 0,77 (+2,1) | 0,73 (+2,5) | 0,48 (+1,4) | non établi | 5,0 |
| Mammifères | 0,35 (+1,0) | 0,67 (+1,8) | 0,75 (+2,5) | 0,47 (+1,4) | non établi ; −0,8 | 6,6 |

Le chiffre est le poids du Peuple (1 = part équitable), suivi de son apport en arbres. Gain à partager par table : 13,6 arbres (B3 / B1), 12,4 (B3 / B2), 15,6 (B3 / hasard), 13,4 (B4 / B1).

**Lecture, à vérifier par l'auteur.**

- **Le jeu des Humains pèse 1,4 à 2,4 fois sa part**, dans les quatre mesures. C'est le seul Peuple nettement au-dessus de sa part, et celui dont les tuiles gouvernées (les Rêves) valent le plus dans le jeu complet (+2,0 arbres avec le bot attentif, +3,7 avec le bot expert).
- **Les Reptiles sont à leur part ou un peu au-dessus** (1,0 à 1,3).
- **Mammifères et Oiseaux sont sous leur part** dans les quatre mesures (0,35 à 0,77). Insectes et Entités sont entre 0,65 et 1.
- **Rayons les plus exposés :** Oiseaux et Insectes gardent 5 arbres sur 11, les Reptiles 7,7.
- **Jouer bien à deux.** L'indice d'interaction entre deux Peuples change de signe avec le bot neutre (positif avec B1, négatif avec B2 et le hasard) : il mesure surtout ce qu'un bon joueur rattrape des erreurs des autres. Il n'établit pas une coopération propre aux voisins.

**Limites.** L'apport mesure ce que le bot fort fait de mieux que le bot neutre avec chaque Peuple : il dépend des deux bots, d'où les trois colonnes. Il ne sépare pas encore l'accessoire du Peuple (Duel, Pièges, second dé, Tambour, anneaux, Insectes) de ses décisions : le moteur n'a pas de réglage pour retirer un accessoire, et en ajouter un est une décision d'auteur. 

## Lot 4 — enjeu des décisions (23 déc. 2026)

`uv run python scripts/labo.py enjeux` (module `campaigns/enjeux.py`, fichier neuf).

**Le plan.** Test de perturbation. Dans chaque bloc (une table, un tirage), la partie est jouée par le bot, puis rejouée 14 fois : un type de décision tiré au hasard parmi les coups légaux, pour toute la table et toute la partie (six types) ; toutes les décisions d'un seul tour au hasard (sept tours) ; tout au hasard. Le bot est interrogé à chaque décision même quand son choix est remplacé, pour que son état reste celui de la partie de base. Deux identités sont testées : sans perturbation, la partie est exactement celle du bot ; tout au hasard, c'est exactement celle du bot uniforme.

**Résultats** (bot attentif recalé, 192 blocs, 2 880 parties, 77 s ; score de base 32,4 arbres) :

| Type de décision | Décisions réelles par partie | Perte quand il est joué au hasard | Par décision |
| --- | --- | --- | --- |
| 2e pose | 20 | 14,1 arbres (de 13,0 à 15,1) | 0,70 |
| 1re pose | 29 | 2,7 (de 2,0 à 3,4) | 0,09 |
| Choix d'un pouvoir ou d'une cible | 10 | 2,4 (de 1,8 à 3,0) | 0,25 |
| Accalmie | 15 | 1,6 (de 0,8 à 2,4) | 0,11 |
| Dé des Oiseaux | 3 | 0,6 (de 0,3 à 0,9) | 0,17 |
| Ordre de résolution | 0 | 0 | — |

Toutes les décisions d'un seul tour au hasard : Tour 1, 5,4 arbres ; Tour 2, 3,0 ; Tour 3, 3,0 ; Tour 4, 1,9 ; Tour 5, 1,6 ; Tour 6, 1,1 ; Tour 7, 0,9. Tout au hasard : 16,0 arbres.

**Lecture, à vérifier par l'auteur.**

- **La partie se joue à la 2e pose.** La jouer au hasard coûte 14 arbres, presque tout l'écart entre le bot et le hasard (16). C'est là que se bâtissent les tuiles et que la table se coordonne.
- **La 1re pose pèse peu** : 2,7 arbres pour 29 décisions, soit 0,09 arbre par pose. L'épreuve de la première pose, par une autre voie, donne 0,13 : les deux outils concordent.
- **Le début de partie pèse six fois plus que la fin** : 5,4 arbres pour le Tour 1, 0,9 pour le Tour 7.
- **L'ordre de résolution n'est jamais une décision** dans le jeu par défaut : l'ordre automatique ne laisse aucun choix.
- Le dé des Oiseaux est une décision rare (3 par partie) mais qui compte quand elle se présente (0,17 arbre).

**Avec le bot expert** (tir `enjeux-b4`, 192 blocs, 2 880 parties) : 2e pose 11,0 arbres (de 10,1 à 12,0), 1re pose 2,8, Accalmie 1,8, choix d'un pouvoir 1,0, dé des Oiseaux 0,8, ordre 0 ; Tour 1, 5,9 arbres, puis 2,6, 2,4, 1,4, 0,8, 0,6 et 0,3 au Tour 7 ; tout au hasard, 16,0. Les deux familles de bots donnent la même carte.

**Limites.** « Au hasard » est une borne : un joueur médiocre fait mieux. Les pertes par type ne s'ajoutent pas exactement (leur somme fait 21 arbres pour 16 perdus quand tout est au hasard).

## Lot 4 — cause des défaites (23 déc. 2026)

`uv run python scripts/labo.py causes` (module `campaigns/causes.py`, fichier neuf).

**Deux comptabilités exactes**, tirées des compteurs que le moteur tient déjà, à la fin officielle de la partie. Sur 100 arbres au départ : debout, repoussés au Décompte, restés souches, retirés par une Percée, retirés par une Coupe rase. Sur 100 machines piochées : parée, piégée, altérée, étouffée (Engagement, Rêve, Toucan), captive, arrivée sur un rayon rasé, Percée, Coupe rase. Les identités sont testées : chaque arbre et chaque machine a une issue et une seule, et les deux premières lignes font le score.

**Résultats** (384 parties par bras, mêmes tables et mêmes tirages) :

| Sur 100 arbres au départ | B1 débutant | B3 attentif recalé | Écart |
| --- | --- | --- | --- |
| Debout | 38,5 | 58,9 | +20,4 |
| Repoussés au Décompte | 0 | 8,1 | +8,1 |
| Restés souches | 9,9 | 1,5 | −8,4 |
| Retirés par une Percée | 23,0 | 15,2 | −7,8 |
| Retirés par une Coupe rase | 28,5 | 16,2 | −12,3 |

| Sur 100 machines piochées | B1 débutant | B3 attentif recalé | Écart |
| --- | --- | --- | --- |
| Parées | 21,1 | 11,5 | −9,6 |
| Piégées | 5,5 | 8,2 | +2,7 |
| Altérées | 2,8 | 6,0 | +3,2 |
| Étouffées à l'Engagement | 0 | 6,0 | +6,0 |
| Étouffées par un Rêve | 0 | 12,4 | +12,4 |
| Captives de l'Anaconda | 0 | 1,0 | +1,0 |
| Percées ordinaires | 55,3 | 44,7 | −10,7 |
| Coupes rases | 15,2 | 10,0 | −5,2 |

**Lecture, à vérifier par l'auteur.**

- **La Coupe rase coûte autant que les Percées ordinaires** : 16 arbres sur 100 pour une bonne équipe, 28 pour des débutants. C'est la première cause de perte chez les débutants.
- **Une bonne équipe gagne ses arbres avant l'Assaut** : elle étouffe 18 machines sur 100 (12 par un Rêve, 6 à l'Engagement) là où les débutants n'en étouffent aucune. Elle pare deux fois moins : compter les Parades ne dit rien de la qualité de la défense.
- **La Repousse vaut 8 arbres sur 100** pour une bonne équipe et rien pour des débutants, qui laissent 10 arbres à l'état de souches.
- Près d'une machine sur deux perce encore, même contre une bonne équipe.

**Les deux familles de bots arrivent au même score par deux chemins** (tir `causes-b3-b4`, 576 parties par bras ; les chiffres du bot attentif sont identiques sous CPython et sous PyPy). Le bot expert n'étouffe presque rien à l'Engagement (0,6 machine sur 100 contre 6,1), pare davantage (15,9 contre 11,2), bâtit moins (4,9 tuiles contre 6,7), subit plus de Coupes rases (+1,7 arbre sur 100) et finit plus souvent avant le Tour 7 (34 % contre 25 %). Un constat qui tient avec les deux bots tient donc pour deux façons de jouer.

**Exemple sur une règle** (bot attentif recalé, 576 parties par bras) : sans l'Infiltration, le score perd 4,4 points de forêt (de 3,4 à 5,5). La cause est dans le sac : 4,9 Infiltrés de moins sont piochés par partie et 4,4 machines de plus. L'Infiltration sauve des arbres en prenant la place des machines dans le sac, plus qu'en changeant le sort de celles qui sortent.

**Limites.** Les issues sont comptées, pas les dégâts évités : la mesure ne dit pas ce qu'une Parade a sauvé. Le classement de chaque Percée (inévitable, évitable avec l'information disponible, évitable seulement paravents ouverts) reste à faire, de même que la géographie des pertes par rang de parcelle, qui demande de nouveaux compteurs dans le moteur.

## Lot 5 — programme du pré-tir (23 déc. 2026)

`scripts/pre_tir.py` (module `campaigns/programme.py`, fichier neuf) joue en une commande tout ce que la branche sait mesurer, et écrit un seul rapport : un fichier Markdown fait des constats de chaque mesure, et un fichier JSON avec les résultats complets.

| Étape | Contenu à la taille `full` |
| --- | --- |
| 1. Campagne d'origine | La campagne du dépôt, corrigée au lot 1 (rapport à part, dans `data/digests/`) |
| 2. Banc commun | Taille `complet` : échelle B0 à B5, tuiles bâties, épreuve, parties témoins |
| 3. État des lieux | Les 30 tuiles, pour le bot attentif et le bot expert, 384 paires par tuile |
| 4. Appariement | Chaque bot avec et sans la convention d'appariement |
| 5. Réglages | Vingt réglages du jeu, un par un, avec les deux bots, et pour chacun le grand livre des arbres |
| 6. Chance | 160 tables, quatre niveaux |
| 7. Synergies | Les 435 paires avec le bot attentif (1 728 blocs), puis avec le bot expert (576 blocs) ; confirmations sur tirages neufs |
| 8. Apport des Peuples | Quatre couples de bots (fort / neutre) |
| 9. Enjeux | Bot attentif et bot expert |
| 10. Causes | Quatre niveaux, 768 parties chacun |
| 11. Épreuve | 800 positions de vraies parties |

- **Trois tailles.** `--smoke` tourne partout en une minute et sert de test ; `--agile` est la répétition ; `--full` le tir. Hors VM, seule `--smoke` est acceptée.
- **Répétition en tir à la demande.** L'auteur a autorisé le 23 déc. 2026 la répétition sur GitHub Actions : la commande `labo.py pretir --taille agile` joue le même programme, et le rapport Markdown est le constat du tir. Le tir complet y est refusé tant que l'auteur n'a pas décidé où il se joue.
- **Une étape en échec n'arrête pas les suivantes.** Elle est signalée en tête du rapport, n'est pas écrite sur disque, et se rejoue avec `--reprendre` ; la commande rend alors le code 1.
- **Sans budget de temps.** Chaque étape joue une taille fixe : le rapport ne dépend ni de la machine ni du nombre de processus.
- **Reprise.** Chaque étape finie est écrite aussitôt ; `--reprendre` ne rejoue que ce qui manque, pour la même taille et le même code. `--etapes` joue une partie du programme.
- **Les réglages** sont des options que le moteur a déjà : le programme mesure leur effet et n'en propose aucune (liste dans `campaigns/programme.py`).

Durées attendues sous PyPy avec 8 processus, d'après les débits mesurés dans les tirs à la demande : une demi-heure environ pour `--agile` (dont 10 à 20 minutes de campagne d'origine), trois heures environ pour `--full` (dont 35 à 55 minutes de campagne d'origine ; les synergies du bot expert, l'état des lieux et les réglages font l'essentiel du reste). Elles sont à confirmer par la répétition.

## Banc commun et pré-tir (décision de l'auteur, 23 déc. 2026)

Le grand tir de campagne est un pré-tir : chaque branche prépare et lance le sien, à sa façon, avant la fusion. La comparaison des deux guide celui qui fusionne, qui pourra aussi retenir le simulateur capable de la campagne la plus vaste et la plus complète. Les mesures du lot 4 viennent donc avant le pré-tir, dans cet ordre : part de la chance, synergies entre tuiles, apport de chaque Peuple, enjeu de chaque type de décision, cause des défaites.

Les deux branches ayant réécrit la campagne chacune à sa façon, leurs rapports ne se comparent pas ligne à ligne. `scripts/banc.py` fournit le socle commun : cinq fichiers qui ne dépendent que du moteur et des bots, à lancer tels quels sur chaque branche (mode d'emploi : `docs/BANC_COMMUN.md`). Un test vérifie que ces fichiers n'importent aucun module de campagne.

Vérifié le 23 déc. : le banc tourne sans modification sur `feat/simulation-research` (commit `8613e70`), dans une copie jetable. À la taille `essai` (24 parties par niveau, trop peu pour conclure) : même jeu des deux côtés ; B0, B1 et B2 identiques ; B3 quasi identique ; le B4 de l'autre branche marque 2,0 arbres de plus (de +0,5 à +3,4) et finit plus souvent avant le Tour 7 (50 % contre 29 %).

Les mesures du lot 4 et le programme du pré-tir sont livrés. Il reste la répétition (`--agile`) puis le tir complet (`--full`), à lancer sur la VM.

## Contexte : deux branches, plusieurs IA (23 déc. 2026)

Le simulateur a été écrit avec Antigravity (Gemini). Deux chantiers d'amélioration avancent en parallèle : `labo-mesure` (ce plan) et `feat/simulation-research` (ChatGPT). Antigravity fusionnera les deux dans `main` en gardant le meilleur de chacun, pour que plusieurs IA puissent se servir du simulateur.

Relevé fait le 23 déc. sur `feat/simulation-research` (commit `8613e70`), sans rien y modifier :

- **Même jeu des deux côtés.** Les 591 parties témoins de la famille « moteur » de `labo-mesure`, rejouées sur le moteur de l'autre branche, sont identiques. Les deux branches ont corrigé de la même façon l'accès aux Rêves actifs en 1re vague (décision 15).
- **Bots différents.** 8 des 55 parties témoins de la famille « bots » diffèrent (B4, H1, un style) : l'autre branche a modifié la recherche des bots.
- **Dix fichiers modifiés des deux côtés :** `AGENTS.md`, `USAGE.md`, `bots/search.py`, `campaigns/metrics_s3.py`, `campaigns/metrics_s4.py`, `campaigns/runner_s5.py`, `campaigns/stats.py`, `engine/core.py`, `engine/state.py`, `tests/test_s3_s4_s5_campaigns.py`. L'autre branche réécrit largement `metrics_s3.py` et `metrics_s4.py`.
- **Même besoin, deux outils.** L'autre branche a son propre outil d'essais appariés (`campaigns/study.py`) ; ici c'est `campaigns/labo.py`. La fusion devra choisir ou réunir.

Comparaison détaillée des deux outils et points de couture : `docs/COMPARAISON_OUTILS_MESURE.md`.

Conduite retenue ici jusqu'à la fusion : ajouter dans des fichiers neufs plutôt que réécrire les fichiers partagés, et garder les parties témoins comme arbitre (une branche qui les rejoue à l'identique joue le même jeu).

**Décision de l'auteur (23 déc.) :** aucune variante de règle hors réglages chiffrés n'est ajoutée au labo pour l'instant ; les dégâts restent ceux du moteur actuel.

## Ce que les décisions de l'auteur changent pour la suite

- **Décision 15 (défaut, corrigé).** Tout Rêve actif est accessible en 1re vague. La correction a touché `list_legal_wave_actions` et la copie de cette règle dans `bots/search.py`. Elle a changé 309 témoins « moteur » sur 591 et 25 témoins « bots » sur 55.
- **Décision 13.** Le labo rejoue chaque comparaison sous trois valeurs d'une fin anticipée (`--objectifs trois` ou `--robuste`). Un constat qui change de signe d'un réglage à l'autre est signalé comme tel.
- **Décision 14.** Le jeu doit tenir sur BGA sans chat. Au lot 3, les bots n'apprennent aucun code de pose : ils n'émettent que des signaux qu'un inconnu lirait. Examiné : le bot expert ne planifie pas pour toute la table (chaque joueur retrouve seul le même plan à information publique). Reste la convention d'appariement pour bâtir à deux.
- **Convention d'appariement (décision du 23 déc. 2026).** Elle est gardée, et chaque mesure importante se donne avec et sans elle (`B3_SANS_APPARIEMENT`, `B4_SANS_APPARIEMENT`).
- **Décision 12.** La passe de confirmation est une règle. Elle reste active dans toutes les mesures.

## Où en est le simulateur face à la grille de la note

Bilan avant le lot 1 : 6 « oui », 9 « en partie », 3 « non ».

| # | Question | Réponse | Lot |
| --- | --- | --- | --- |
| 1 | Chaque clause a un test et un compteur | En partie : 30 compteurs, pas un par clause | 2 |
| 2 | Invariants vérifiés sous jeu aléatoire massif | Oui | — |
| 3 | Registre des interprétations | Non. Fait au lot 1 : 17 décisions consignées dans la fiche | 1 |
| 4 | Information cloisonnée | Oui | — |
| 5 | Bot de référence sans code propre à une tuile | En partie : aucun identifiant, mais des contextes nommés par tuile sont traités par des règles écrites à la main | 3 |
| 6 | Chaque tuile réellement jouée par les meilleurs bots | Non | 3 |
| 7 | Bots réadaptés après une ablation | En partie : la recherche s'adapte, les poids de la valeur sont fixes | 3 |
| 8 | Bornes | En partie : forêt sans défense et paravents ouverts, pas de prophète | 3 |
| 9 | Signaux en phase muette | En partie : lecture des poses alliées, pas de signal volontaire | 3 |
| 10 | Ce que maximisent les bots | En partie : quatre objectifs existent, jamais comparés en campagne | 2 |
| 11 | Bot chercheur de failles | Oui | — |
| 12 | Comparaisons appariées | Oui | — |
| 13 | Effectif, intervalle, comparaisons multiples | En partie. Corrigé pour l'échelle et les sondes | 1 |
| 14 | Les 197 tables couvertes | Oui | — |
| 15 | Valeurs de tuile par ablation | Oui | — |
| 16 | Mesures contrefactuelles | En partie : quatre familles d'actions, petits effectifs | 4 |
| 17 | Reproductibilité et budget doublé | En partie : déterministe, convergence non testée | 3 |
| 18 | Calage sur des parties humaines | Non | 5 |

## Mesures de départ (23 déc. 2026)

Environ 4 000 parties jouées sous CPython 3.12 sur 2 cœurs, hors dépôt. Ce sont des ordres de grandeur, pas des résultats de campagne.

**Échelle, 96 parties par bot, mêmes tables et mêmes tirages :**

| Bot | Score moyen | Écart avec le précédent | Fins anticipées |
| --- | --- | --- | --- |
| `B0_FORET_SANS_DEFENSE` | 16,0 % | — | 0 % |
| `B0_UNIFORME` | 31,7 % | +15,7 ± 1,8 | 0 % |
| `B1_DEBUTANT` | 38,0 % | +6,3 ± 1,8 | 0 % |
| `B2_FAMILIAL` | 39,6 % | +1,6 ± 1,6 | 0 % |
| `B3_ATTENTIF` | 45,7 % | +6,1 ± 2,2 | 0 % |
| `B4_EXPERT` | 59,7 % | +14,0 ± 2,5 | 30 % |
| `B5_QUASI_OPTIMAL` | 61,6 % | +1,9 ± 1,9 | 35 % |
| `H1_PARAVENTS_OUVERTS` | 65,4 % | +3,8 ± 2,0 | 30 % |

**Débit par cœur :** B3 55 parties par seconde, B4 2,4, B5 1,2, H1 6,5.

**Bruit d'une comparaison appariée (B4) :** écart-type des différences de 3 arbres pour l'ablation d'une tuile, de 5 à 7 arbres pour un changement de règle global.

**Usage des tuiles (197 tables, Normal) :** B3 bâtit 2,5 tuiles par partie et les Gardiens dans 0 à 17 % des parties. B4 en bâtit 5,7. En 2e vague, B4 examine 6 coups sur 34 en moyenne ; quand un Gardien actif est jouable, il n'est examiné qu'une fois sur deux.

**Clauses jamais déclenchées**, y compris par le bâtisseur aléatoire : `repli_main_rayon_rase`, `nid_non_posable_faute_parcelle`, `piste_reves_pleine_repousse_directe`, `machine_retiree_avec_anneau`, `triomphe_tour_7`. La troisième et la cinquième semblent impossibles par construction.

## Défauts connus, non corrigés

- 93 % des parties d'une campagne agile sont jouées par B3 ou un bot plus faible. Corrigé au lot 3 pour B3 et les quatre styles bâtis sur lui, qui bâtissent maintenant 29 tuiles sur 30 ; B1 et B2 restent volontairement des défenseurs de forêt qui ne jouent presque pas les tuiles.
- `GameSample.tambour_used_count` compte les Tambours évincés, pas les Tambours joués (lot 4).
- L'équité par Peuple compare des tables différentes, sans appariement (lot 4).
- Le crédit contrefactuel et la saveur des décisions prolongent les parties avec un bot glouton (lot 4).
- La prime à la prévoyance traite les deux difficultés d'une même table comme deux paires indépendantes (lot 4).
- `H1` joue avec le budget de calcul de B4. Au budget de B5, son score ne change pas (−0,3 ± 1,9 point).
- La campagne exclut B5 des sondes, faute de débit. Le labo accepte B5 (`--bots B5_QUASI_OPTIMAL`), mais à 1,2 partie par seconde il relève de la VM.

## Écarts entre la note et le dépôt

- La note compte trois niveaux de difficulté. Le moteur en a deux : le plan complet fait 394 cellules, pas 591.
- Barreaux de la note → profils du dépôt : B0 → `B0_FORET_SANS_DEFENSE`, B1 → `B0_UNIFORME`, B2 → `B1_DEBUTANT`, B3 → `B2_FAMILIAL`, B4 → `B4_EXPERT`, B5 → `B5_QUASI_OPTIMAL`, H1 → `H1_PARAVENTS_OUVERTS`. `B3_ATTENTIF` n'a pas d'équivalent dans la note. H2 (prophète) n'existe pas encore.
- La note cite L'Éveil de la Forêt. Le moteur joue La Veillée des Racines.

## Contraintes à respecter (rappel d'`AGENTS.md`)

- Bibliothèque standard seulement, compatible CPython 3.12 et PyPy 3.11.
- Aucun identifiant de tuile dans `bots/`. Invariance par miroir et rotation.
- `docs/sources_v9/` ne se modifie jamais.
- Hors VM : le test rapide de campagne, et le labo jusqu'à 180 s par commande. `--agile` et `--full` restent réservés à la VM.
- Avant chaque commit : `ruff`, `pyright`, `pytest`, `verify_lot.py`, puis le test rapide si `campaigns/` ou `scripts/` a changé.
