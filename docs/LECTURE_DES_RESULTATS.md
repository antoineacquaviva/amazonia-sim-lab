# Lire un fichier de résultats

Chaque rubrique d'un fichier de résultats est expliquée ici, avec son unité. Cette page est lue par le code : `scripts/labo.py consulter --detail` y prend l'unité et le sens de chaque chiffre, et un test refuse toute rubrique qui n'y figure pas.

## Cinq vérifications avant de citer un chiffre

1. **L'unité.** Un *point de forêt* n'est pas un arbre : c'est 1 % des arbres du départ, soit 0,33 arbre à 3 joueurs, 0,44 à 4, 0,55 à 5 et 0,66 à 6. Le labo parle en arbres ; la campagne parle en points de forêt.
2. **L'horizon.** Le *score officiel* est celui de la fin de partie réelle : fin anticipée avec Repousse, ou Tour 7. Le *score au Tour 7* est celui de la même partie poursuivie jusqu'au bout. Les portraits de tuiles, les frontières et l'échelle des bots de la campagne sont au Tour 7 ; les sondes donnent les deux.
3. **Les joueurs.** Un chiffre vaut pour le bot qui l'a produit. `b4_` devant une rubrique de la campagne veut dire « joué par `B4_EXPERT` » ; sans préfixe, un portrait de tuile ou une frontière est joué par `B3_ATTENTIF`. Portraits et frontières sont joués en difficulté NORMAL seulement.
4. **Les parties.** Le labo donne le même poids aux tables de 3, 4, 5 et 6 joueurs : 49,5 arbres au départ en moyenne. Le banc commun fait exception : il joue les 197 tables une fois par difficulté, chaque table pèse autant, soit 53,6 arbres au départ en moyenne. La campagne pondère par strate : chaque couple (taille de table, difficulté) pèse autant, et dans une strate chaque cercle de Peuples pèse autant.
5. **Le sens et la marge.** Un écart est toujours « variante moins référence ». Un intervalle qui contient zéro ne permet pas de conclure : ce n'est pas une absence d'effet.

## Aller chercher un détail

```bash
# Les rubriques d'un fichier du registre qui contiennent ces mots, avec unité et sens
uv run python scripts/labo.py consulter --detail tir-usages-b4 tambour
# La même chose sur un fichier local
uv run python scripts/labo.py consulter --detail data/digests/digest_v1_0_rc5_pre_v1_full.json "#21"
```

## Colonne « Unité »

| Unité | Lecture |
| --- | --- |
| arbres | Arbres au score, toutes tailles de table à parts égales sauf mention contraire |
| points de forêt | Écart de score, en % des arbres du départ |
| % de forêt | Score, en % des arbres du départ |
| arbres sur 100 | Part des arbres du départ, ramenée à 100 |
| % | Part de parties, de décisions ou de cas |
| points de % | Écart entre deux parts |
| par partie, par tour | Moyenne d'un compte |
| nombre | Effectif ou compte brut |
| groupe | Ensemble de rubriques, toutes décrites ici |
| étiquettes | Ensemble dont les clés sont des données : bots, tuiles, Peuples, tours, bras |
| étiquettes, *unité* ; liste, *unité* | Le même ensemble, quand toutes ses valeurs sont dans cette unité |
| liste, texte, booléen | Valeurs sans unité |

## Rubriques communes

| Rubrique | Unité | Sens |
| --- | --- | --- |
| `schema`, `schema_version` | texte | Format du fichier et sa version |
| `question` | texte | Question de conception recopiée telle qu'elle a été posée |
| `sens` | texte | Sens de l'écart ou de la valeur, rappelé par l'instrument |
| `tracabilite`, `traceability` | groupe | Version du code, interpréteur, taille et durée du calcul |
| `commit`, `commit_sha` | texte | Commit Git sur lequel le calcul a tourné |
| `engine_bots_sha256` | texte | Empreinte des fichiers du moteur, des bots et du catalogue des tuiles |
| `code_de_mesure_sha256` | texte | Empreinte des fichiers de mesure du pré-tir |
| `empreinte`, `empreinte_moteur_et_bots` | texte | Empreinte du code qui a joué cette étape |
| `python`, `python_runtime` | texte | Interpréteur (les résultats sont identiques sous CPython et PyPy) |
| `mode` | texte | Taille de la campagne : smoke, agile ou full |
| `workers` | nombre | Processus en parallèle (sans effet sur les résultats) |
| `graine` | nombre | Graine de départ des tirages |
| `parties`, `total_games_simulated` | nombre | Parties jouées |
| `secondes`, `wall_seconds`, `secondes_de_jeu` | secondes | Durée du calcul ; `secondes_de_jeu` additionne les étapes |
| `jeu` | étiquettes | Options de jeu de la mesure, telles que `labo.py options` les liste ; « par défaut » quand rien n'est modifié |
| `reference`, `variante` | étiquettes | Les deux bras d'une comparaison : options de jeu modifiées et bot. Dans une estimation, `reference` est la valeur du bras de référence |
| `variant` | texte | Dans la campagne : nom du bras comparé à `reference` |
| `bot`, `fort`, `neutre` | texte | Bot qui joue ; `fort` et `neutre` sont les deux bots de `apport` |
| `plan` | groupe | Taille prévue et taille jouée d'un instrument |
| `tailles_de_table` | liste | Nombres de joueurs joués |
| `difficultes` | liste | Niveaux de difficulté joués |
| `arret` | texte | Ce qui a arrêté la mesure : précision atteinte, plafond, budget de temps, taille demandée |
| `valeur`, `moyenne`, `mean` | selon la rubrique | Estimation ; l'unité est celle de la rubrique qui la contient |
| `ecart` | selon la rubrique | Variante moins référence |
| `ic95` | selon la rubrique | Intervalle de confiance à 95 % : bornes basse et haute |
| `ci95_low`, `ci95_high` | selon la rubrique | Bornes de l'intervalle à 95 % |
| `se` | selon la rubrique | Erreur type de l'estimation |
| `p_value`, `q` | probabilité | Valeur p ; `q` est corrigée pour les comparaisons multiples (taux de fausses découvertes) |
| `etabli` | booléen | Vrai si l'intervalle, corrigé s'il y a lieu, exclut zéro |
| `verdict` | texte | Conclusion de l'instrument (voir `docs/METHODE_LABO.md`) |
| `libelle`, `titre`, `nom`, `etiquette` | texte | Nom en clair |
| `taille` | texte | Taille d'un banc ou d'un pré-tir |
| `fins_anticipees_pct` | % | Part des parties finies avant le Tour 7 ; dans une comparaison, la référence et l'écart en points de % |
| `fins_par_voie_pct` | étiquettes, % | Part des parties finies par chaque voie (Éveil, Sommeil, les deux à la fois), dans la référence puis dans la variante |
| `parties_changees_pct` | % | Part des paires dont le résultat diffère entre les deux bras |
| `tuiles_baties` | par partie | Tuiles bâties |

## Le labo : `comparer`, `tuile`, `examen`

| Rubrique | Unité | Sens |
| --- | --- | --- |
| `seuil_arbres` | arbres | Plus petit écart qui compte |
| `precision_visee_arbres` | arbres | Demi-largeur d'intervalle visée |
| `tables_eligibles` | nombre | Tables (cercle de Peuples) où la mesure est possible |
| `tables` | étiquettes | Restriction demandée : tuiles qui doivent siéger (`avec`) ou ne pas siéger (`sans`) aux tables de la mesure |
| `cellules` | liste | Une cellule par bot et par objectif |
| `famille_bot` | texte | `heuristique` (B3) ou `recherche` (B4, B5) |
| `objectif` | texte | Valeur donnée à une fin anticipée par le bot : équilibre, conservation, priorité |
| `n_paires` | nombre | Paires jouées : même table, mêmes tirages, les deux bras |
| `score_officiel_arbres` | arbres | Score officiel : référence, écart et intervalle |
| `score_officiel_pct_foret` | points de forêt | Le même écart en % des arbres du départ ; `reference` y est en % de forêt |
| `score_tour7_arbres` | arbres | Score de la partie poursuivie jusqu'au Tour 7 |
| `prob_superiorite_pct` | % | Part des paires où la variante fait mieux (égalités comptées pour moitié) |
| `paires_pour_detecter_le_seuil` | nombre | Quand le verdict est indéterminé : paires qu'il faudrait pour voir, quatre fois sur cinq, un écart égal au seuil |
| `ecart_type_des_ecarts` | arbres | Dispersion des écarts d'une paire à l'autre |
| `robustesse` | groupe | Accord entre cellules |
| `n_cellules` | nombre | Cellules jouées |
| `familles_de_bots`, `verdicts` | liste | Familles de bots et verdicts des cellules |
| `neutralized_tiles` | liste | Tuiles dont le pouvoir est éteint dans ce bras |
| `tuiles_suivies_baties_pct`, `batie_pct` | % | Part des parties où le bot bâtit la tuile mesurée |
| `measure_status` | texte | `JOUEE`, `PEU_JOUEE` (bâtie dans moins de 25 % des parties) ou `NON_JOUEE` (moins de 5 %) |
| `tour_moyen_de_construction` | tour | Tour moyen où la tuile est bâtie |
| `declenchements_par_partie_batie` | par partie | Déclenchements du pouvoir, dans les parties où la tuile est bâtie |
| `examen` | texte | Objet de l'examen |
| `paires_visees` | nombre | Paires demandées par tuile |
| `lignes` | liste | Une ligne par tuile et par bot |
| `tuile`, `famille` | texte | Identifiant de la tuile et sa famille (Gardien, Rêve, Nid) |
| `valeur_arbres` | arbres | Jeu normal moins jeu où le pouvoir de la tuile est éteint |
| `diagnostic` | texte | Lecture de la ligne : pouvoir utile, nuisible, sans effet net, rarement ou jamais bâtie, à préciser |
| `bilan_par_bot` | étiquettes, nombre | Nombre de tuiles par diagnostic, pour chaque bot |

## `usages` : à quoi servent les pions

| Rubrique | Unité | Sens |
| --- | --- | --- |
| `peuple_prive` | texte | Peuple seul privé de l'usage, s'il y en a un |
| `blocs`, `blocs_demandes` | nombre | Blocs joués et demandés (un bloc : une table, un tirage) |
| `parties_par_bloc` | nombre | Parties jouées dans chaque bloc |
| `base` | groupe | La partie de référence, sans privation |
| `score_arbres` | arbres | Score officiel |
| `repartition` | groupe | Où vont les poses de la partie de référence |
| `table`, `par_peuple` | étiquettes | Répartition pour toute la table, puis par Peuple ; dedans, `V1`, `V2` et `ACCALMIE` |
| `poses_par_partie`, `choix_par_partie` | par partie | Poses d'une vague, choix d'Accalmie |
| `lieux_pct`, `accessoires_pct`, `gestes_pct` | étiquettes | Parts en % des poses par lieu, des poses avec Duel ou Tambour, des gestes d'Accalmie |
| `par_usage` | étiquettes | Une entrée par privation (liste ci-dessous) |
| `perte_arbres` | arbres | Ce que perd la table quand l'usage est retiré ; positif si l'usage sert |
| `peuple_concerne` | texte | Peuple qui porte cet usage |
| `tables_avec_ce_peuple_pct` | % | Part des tables où ce Peuple siège |
| `perte_avec_ce_peuple_arbres` | arbres | La même perte, sur les seules tables où ce Peuple siège |

Privations : `construction` (plus aucun chantier), `chantier_gardien`, `chantier_reve`, `chantier_nid` (aucune tuile de cette famille construite), `seulement_gardiens`, `seulement_reves`, `seulement_nids` (une seule famille constructible), `entraide` (aucune pose chez un autre), `renfort_chez_soi`, `tuiles_v1` (aucune pose sur tuile en 1re vague), `reve`, `gardien`, `sanctuaire` (personne sur ces tuiles), `tambour`, `duel`, `enracinement`, `infiltration`, `piege`.

## `apport` : le poids de chaque Peuple

| Rubrique | Unité | Sens |
| --- | --- | --- |
| `equipe_forte_pct_foret`, `equipe_neutre_pct_foret` | % de forêt | Score quand tous les sièges sont tenus par le bot fort, ou par le bot neutre |
| `gain_total_arbres` | arbres | Équipe toute forte moins équipe toute neutre |
| `peuples` | étiquettes | Une entrée par Peuple |
| `apport_arbres` | arbres | Part du gain revenant au jeu de ce Peuple (valeur de Shapley) ; la somme des apports d'une table vaut le gain total |
| `poids_relatif` | nombre | Apport rapporté à la part équitable ; 1 = sa juste part |
| `ecart_a_la_part_equitable_arbres` | arbres | Apport moins gain total divisé par le nombre de joueurs |
| `seul_a_bien_jouer_arbres` | arbres | Gain quand ce Peuple seul joue fort parmi des neutres |
| `seul_a_mal_jouer_arbres` | arbres | Perte quand ce Peuple seul joue neutre parmi des forts |
| `pouvoirs_de_ses_tuiles_arbres` | arbres | Jeu complet moins jeu où les tuiles qu'il gouverne sont éteintes |
| `arbres_debout_sur_son_rayon` | arbres | Arbres debout sur son rayon en fin de partie, sur 11 |
| `interaction_de_jeu` | groupe | Bien jouer à deux, moins la somme des deux |
| `entre_voisins_arbres`, `entre_eloignes_arbres`, `entre_voisins_tables_de_4_a_6_arbres` | arbres | Interaction entre voisins, entre joueurs éloignés, et entre voisins sur les tables qui ont des éloignés |
| `par_frontiere` | étiquettes, arbres | Interaction par paire de Peuples voisins |

## `chance` : la part du hasard

| Rubrique | Unité | Sens |
| --- | --- | --- |
| `tables`, `tables_demandees` | nombre | Tables jouées et demandées (un cercle de Peuples et une difficulté) |
| `pioches`, `des`, `repliques` | nombre | Pioches et lancers de dés croisés par table ; parties par rencontre |
| `niveaux` | étiquettes | Une entrée par bot |
| `score_pct_foret` | % de forêt | Score officiel |
| `chance_a_table_fixee_pct` | points de forêt | Écart-type du score d'une partie à l'autre, sur la même table |
| `chance_sans_fin_anticipee_pct` | points de forêt | Le même écart-type sur le score au Tour 7 |
| `chance_a_table_fixee_arbres` | étiquettes | Le même écart-type en arbres, par taille de table |
| `origine_de_la_chance_pct` | étiquettes, % | Partage de la variance de chance entre la pioche, les dés et leur rencontre |
| `pioche`, `rencontre_pioche_des` | % | Part due à la pioche seule ; part due à la rencontre de la pioche et des dés (la part des dés seuls est sous l'étiquette `des`) |
| `bruit_propre_au_bot_pct` | points de forêt | Écart-type entre deux parties au tirage identique ; nul pour un bot déterministe |
| `entre_tables` | groupe | Ce qui change d'une table à l'autre |
| `score_pct_par_taille`, `score_pct_par_difficulte` | étiquettes, % de forêt | Score en % de forêt, par taille de table et par difficulté |
| `ecart_type_entre_compositions_pct` | points de forêt | Écart entre cercles de Peuples, à taille et difficulté égales, une fois le tirage retiré |
| `presence_d_un_peuple_pct` | étiquettes | Par Peuple : score des tables où il siège moins les autres, en points de forêt. Vide quand le plan a moins de trois tables par taille et difficulté : sans marge, pas de mesure |
| `entre_niveaux` | étiquettes | Une entrée par couple de bots, du plus faible au plus fort |
| `ecart_pct_foret` | points de forêt | Bot fort moins bot faible |
| `ecart_arbres` | arbres | Le même écart en arbres |
| `ecart_en_ecarts_types_de_chance` | nombre | Écart rapporté à la chance d'une partie |
| `superiorite_parties_separees_pct`, `superiorite_meme_tirage_pct` | % | Part des parties où l'équipe forte fait mieux, tirages différents ou identiques |
| `parties_par_equipe_pour_voir_l_ecart` | nombre | Parties à jouer par équipe pour voir l'écart quatre fois sur cinq |
| `part_de_chance_sur_l_echelle_pct` | % | Variance due au tirage, rapportée à tirage plus niveau ; dépend des bots choisis |
| `paliers` | nombre | Écarts entre niveaux voisins d'au moins une fois la chance |

## `synergies` : deux pouvoirs ensemble

| Rubrique | Unité | Sens |
| --- | --- | --- |
| `depistage` | groupe | Première passe sur toutes les paires ; absente avec `--paire` |
| `tuiles_imposees` | liste | Tuiles ciblées par `--tuiles` |
| `paires_jugees`, `paires_vues` | nombre | Paires assez vues pour être jugées ; paires rencontrées |
| `precision_mediane_arbres` | arbres | Demi-largeur médiane des intervalles du dépistage |
| `taux_de_fausses_decouvertes` | probabilité | Part tolérée de fausses découvertes |
| `synergies`, `redondances`, `pistes_non_etablies` | liste | Paires retenues par le dépistage : à confirmer avant de les citer |
| `tuiles` | liste | Les deux tuiles d'une paire |
| `interaction_arbres` | arbres | Les deux pouvoirs ensemble, moins chacun seul, plus aucun des deux ; négatif = redondance |
| `toutes_les_paires` | liste | Toutes les paires : tuiles, indice, demi-largeur, blocs, valeur q |
| `pouvoirs` | étiquettes, arbres | Valeur du pouvoir de chaque tuile dans le dépistage |
| `ensemble` | groupe | Tous les pouvoirs d'une table |
| `valeur_de_tous_les_pouvoirs_arbres` | arbres | Jeu complet moins jeu où tous les pouvoirs sont éteints |
| `somme_des_valeurs_de_chacun_arbres` | arbres | Somme des valeurs des pouvoirs éteints un par un |
| `somme_moins_ensemble_arbres` | arbres | Écart entre les deux ; négatif = les pouvoirs se remplacent |
| `confirmations` | liste | Paires rejouées sur des tirages neufs : seules mesures à citer |

## `causes` : où passent les arbres

Chaque bras donne trois comptabilités. Sauf mention, les valeurs sont des moyennes par partie avec leur intervalle.

| Rubrique | Unité | Sens |
| --- | --- | --- |
| `parties_par_bras`, `parties_demandees` | nombre | Parties jouées par bras, et demandées |
| `bras` | étiquettes | Une entrée par bot, ou par bot et par jeu (« jeu de base », « variante ») |
| `ecarts` | étiquettes | Différences entre deux bras, rubrique par rubrique, avec `q` et `etabli` |
| `debout`, `repousses`, `restes_souches`, `retires_percee`, `retires_coupe_rase` | arbres sur 100 | Devenir de 100 arbres du départ : debout, repoussés au Décompte, restés souches, retirés par une Percée, retirés par une Coupe rase |
| `paree`, `piegee`, `alteree`, `etouffee_engagement`, `etouffee_reve`, `etouffee_toucan`, `captive`, `rayon_rase`, `percee`, `coupe_rase` | % | Devenir de 100 machines piochées : parée, piégée, altérée, étouffée à l'Engagement, par un Rêve ou par le Toucan, captive de l'Anaconda, arrivée sur un rayon rasé, Percée ordinaire, Coupe rase |
| `score` | % de forêt | Score officiel |
| `machines`, `infiltres`, `tuiles` | par partie | Machines piochées, Infiltrés piochés, tuiles bâties |
| `fin_anticipee` | % | Part des parties finies avant le Tour 7 |
| `cr_coeur`, `cr_patron` | arbres sur 100 | Bois retiré par la Coupe rase au cœur, et par celle devant Le Patron |
| `retires_bulldozer`, `retires_abatteuse` | arbres sur 100 | Bois retiré par chaque machine |
| `retires_rang1`, `retires_rang2`, `retires_rang3`, `retires_rang4`, `retires_rang5` | arbres sur 100 | Bois retiré par rang, du bord (1) au cœur (5) |
| `retires_t1`, `retires_t2`, `retires_t3`, `retires_t4`, `retires_t5`, `retires_t6`, `retires_t7` | arbres sur 100 | Bois retiré par tour |
| `couches` | arbres sur 100 | Arbres couchés en souches par l'Abatteuse |
| `coeurs_tombes` | % | Part des rayons dont le cœur est tombé |
| `n_coeur`, `n_coeur_sans_defense`, `n_coeur_a_un_point`, `n_coeur_au_loin` | par partie | Coupes rases au cœur ; dont sans aucun pion sur la parcelle, à un point de défense près, sous la Tactique Au loin |
| `n_ordinaires`, `n_ordinaires_sans_defense` | par partie | Percées hors du cœur ; dont sur une parcelle sans défense |
| `defense` | groupe | Parts des cœurs tombés et des Percées ordinaires, selon la défense présente sur la parcelle |
| `coeur_sans_defense_pct`, `coeur_a_un_point_pct`, `coeur_au_loin_pct`, `ordinaires_sans_defense_pct` | % | Les mêmes comptes, en part des cœurs tombés ou des Percées ordinaires |

« Sans défense » compte les pions présents : cela ne dit pas si la Percée était évitable.

## `enjeux` : ce qui se joue à chaque décision

| Rubrique | Unité | Sens |
| --- | --- | --- |
| `score_de_base_arbres` | arbres | Score de la partie de référence |
| `par_type` | étiquettes | Une entrée par type de décision : 1re pose, 2e pose, dé des Oiseaux, choix d'un pouvoir, Accalmie, confirmation |
| `par_tour` | étiquettes | Une entrée par tour |
| `decisions_par_partie` | par partie | Décisions de ce type |
| `perte_arbres` | arbres | Ce que perd la table quand cette décision, ou tout ce tour, est jouée par un coup légal tiré au hasard |
| `perte_par_decision_arbres` | arbres | Perte rapportée à une décision |
| `parties_qui_atteignent_ce_tour_pct` | % | Part des parties encore en cours à ce tour |
| `perte_si_atteint_arbres` | arbres | Perte, parmi les seules parties qui atteignent ce tour |
| `tout_au_hasard` | groupe | Toutes les décisions de la partie jouées au hasard |

## `epreuve` et `banc` : la qualité des bots

| Rubrique | Unité | Sens |
| --- | --- | --- |
| `suite_jouee_par` | texte | Bot qui joue la suite de la partie après la pose étudiée |
| `positions_produites_par` | texte | Bot qui a produit les positions de départ |
| `mondes_par_cas` | nombre | Tirages cohérents avec ce que voit le joueur, par cas |
| `positions_demandees`, `positions_jouees` | nombre | Positions demandées et jouées |
| `cas`, `n_cas` | nombre | Cas retenus : un siège dont la vue se retrouve assez souvent |
| `sieges_a_etudier` | nombre | Sièges candidats avant tri |
| `sieges_retenus_par_taille` | étiquettes | Par taille de table : sièges `a_etudier` et `retenus` |
| `a_etudier`, `retenus` | nombre | Sièges candidats et sièges gardés |
| `avantage_arbres` | arbres | Arbres au Décompte du Tour 7 si le joueur pose sur la tuile, moins la meilleure autre pose (plafond) |
| `avantage_plancher_arbres` | arbres | Le même avantage, meilleure pose choisie sur une moitié des mondes et mesurée sur l'autre |
| `parmi_les_meilleures_pct` | % | Part des cas où poser sur la tuile est parmi les meilleures poses |
| `choisie_pct` | étiquettes | Par bot : part des cas où il choisit cette pose |
| `regret_arbres` | arbres | Ce que la meilleure pose aurait rapporté de plus que la pose du bot (plancher) |
| `regret_plafond_arbres` | arbres | Le même regret, borne haute |
| `temoins` | groupe | Parties témoins rejouées : mêmes résultats que la référence ? |
| `moteur`, `bots` | groupe | Famille de parties témoins : `parties`, `differentes`, `absentes` |
| `differentes`, `absentes` | nombre | Parties témoins au résultat différent, ou manquantes |
| `meme_jeu` | booléen | Vrai si toutes les parties témoins du moteur sont identiques |
| `echelle` | étiquettes | Une entrée par niveau de bot |
| `tuiles_baties_par_partie` | par partie | Tuiles bâties |
| `parties_par_seconde_et_par_coeur` | nombre | Débit ; dépend de la machine |
| `tuile_batie_pct` | étiquettes | Par tuile : part des parties où elle est bâtie |
| `scores` | liste, arbres | Score de chaque partie du banc, dans l'ordre |
| `tuiles` | liste | Une entrée par tuile mise à l'épreuve de la première pose |
| `epreuve` | groupe | Épreuve de la première pose jouée par le banc |

## Pré-tir (`pretir`)

| Rubrique | Unité | Sens |
| --- | --- | --- |
| `etapes` | étiquettes | Une entrée par étape : campagne, banc, examen, appariement, réglages, chance, synergies, apport, enjeux, usages, causes, épreuve |
| `etape` | texte | Nom de l'étape |
| `texte` | texte | Constat de l'étape, tel qu'un tir l'affiche |
| `resultat` | étiquettes | Résultat complet de l'étape, au format de son instrument ; ou un résultat par bot ou par réglage |
| `echecs` | liste | Étapes qui ont échoué |
| `fichier` | texte | Fichier de campagne écrit par l'étape |
| `digest` | groupe | Contenu du fichier de campagne |
| `comparaisons` | liste | Comparaisons d'une étape, au format du labo |
| `reglages` | étiquettes | Une entrée par réglage du jeu modifié seul |
| `campagne`, `banc`, `appariement`, `chance`, `enjeux`, `causes`, `usages`, `apport` | groupe | Nom d'une étape ou d'un sous-résultat |

## Campagne : sections

| Rubrique | Unité | Sens |
| --- | --- | --- |
| `schema_legend` | étiquettes | Légende d'origine du fichier |
| `sampling` | groupe | Graine et plan de tirage |
| `seed` | nombre | Graine de départ |
| `ladder`, `ladder_strata`, `ladder_pilots` | étiquettes | Plan de l'échelle des bots : tables tirées, effectif par strate et par Peuple pilote |
| `probe_peoples`, `probe_tiles`, `probe_seeds` | étiquettes | Plan des sondes : Peuples et tuiles couverts, graines |
| `paired_contrasts` | étiquettes | Une entrée par sonde : variante moins référence sur les mêmes tirages |
| `baseline_double_horizon` | étiquettes | Bilan du jeu par défaut, par bot, aux deux horizons |
| `photographie_plateau_t1_t7` | étiquettes | État moyen du plateau à chaque tour, par bot |
| `equite_strates_et_peuples` | groupe | Score par difficulté, par taille de table et par Peuple |
| `echelle_bots_et_equipes_mixtes` | étiquettes | Bilan par profil de bot et par équipe mixte |
| `echelle_ecarts_apparies` | groupe | Écarts entre profils sur les mêmes tirages, score au Tour 7 |
| `s3_entonnoir_et_credit_contrefactuel` | groupe | Devenir des machines et des arbres ; crédit de chaque action |
| `s4_decisions_pluritours_et_silence` | groupe | Nature des décisions, horizon de calcul, vie des tuiles, jeu sans parole |
| `portraits_30_tuiles` | étiquettes | Une entrée par tuile |
| `matrices_15_frontieres_2x2` | étiquettes | Une entrée par frontière : les deux tuiles de deux Peuples voisins |
| `sondes_arbitrage_p1_p6` | groupe | Six sondes de conception, bras par bras |

## Campagne : sondes et bilan

| Rubrique | Unité | Sens |
| --- | --- | --- |
| `n_pairs`, `n_paired` | nombre | Paires appariées |
| `n_games` | nombre | Parties jouées |
| `n_circles`, `n_strata`, `n_cells` | nombre | Cercles de Peuples, strates (taille et difficulté) et cellules distincts |
| `official_score_pt` | points de forêt | Écart de score officiel |
| `t7_score_pt` | points de forêt | Écart de score au Tour 7 |
| `triomphe_pt` | points de % | Écart de part de fins anticipées |
| `strict65_pt` | points de % | Écart de part de parties à 65 % de forêt ou plus, au score officiel |
| `pauses_per_turn` | par tour | Écart de pauses BGA |
| `w2_collisions` | par partie | Écart de collisions sur tuile en 2e vague |
| `triomphe_rate_pct` | % | Part des parties finies avant le Tour 7 |
| `triomphe_by_way_pct` | étiquettes | La même part par voie : `EVEIL` (Veillée des Racines), `SOMMEIL` (Sommeil du Patron), `DOUBLE` |
| `triomphe_by_turn_pct` | étiquettes | La même part par tour, puis par voie |
| `mean_exhausted_sanctuaries_per_game` | par partie | Sanctuaires épuisés à la fin officielle |
| `mean_exhausted_sanctuaries_t7_per_game` | par partie | Sanctuaires épuisés au Tour 7 |
| `mean_official_tour_fin` | tour | Tour moyen de la fin officielle |
| `t7_score_pct` | % de forêt | Score au Tour 7 |
| `official_score_pct` | % de forêt | Score officiel |
| `t7_cvar20_pct`, `cvar20_pct` | % de forêt | Moyenne des 20 % de parties les plus basses, score au Tour 7 |
| `t7_p50_pct` | % de forêt | Médiane du score au Tour 7 |
| `strict_trees_saved_65_pct`, `strict_65_pct` | % | Part des parties à 65 % de forêt ou plus, au score officiel |
| `bga_pauses_per_turn`, `mean_bga_pauses_per_turn` | par tour | Arrêts de synchronisation BGA par tour officiel |
| `bga_pauses_per_turn_by_n` | étiquettes, par tour | Les mêmes arrêts par taille de table |
| `bga_pauses_per_turn_p95_6j` | par tour | 95e centile des arrêts à 6 joueurs |
| `bga_pauses_per_turn_by_step` | liste, par tour | Les mêmes arrêts par étape du tour, dans l'ordre |
| `bga_assaut_pauses_total` | nombre | Arrêts pendant l'Assaut (zéro sous `v1_0_rc` ; uniquement des demandes légales à décideur unique sous `v1_0_candidat`) |
| `bga_assaut_invalid_pauses_total` | nombre | Arrêts non conformes pendant l'Assaut (toujours zéro) |
| `phys_ops_per_turn`, `mean_phys_ops_per_turn` | par tour | Manipulations physiques |
| `dividend_triomphe_vs_t7` | groupe | Ce que rapporte l'arrêt anticipé, parmi les parties qui finissent tôt |
| `n_triomphes` | nombre | Parties finies avant le Tour 7 |
| `mean_raw_trees_at_triomphe_pct` | % de forêt | Arbres debout à l'arrêt, sans Repousse |
| `mean_repousse_adj_at_triomphe_pct` | % de forêt | Score à l'arrêt, Repousse comprise |
| `mean_continued_t7_score_pct`, `mean_continued_t7_raw_trees_pct` | % de forêt | Les mêmes parties poursuivies : score au Tour 7, et arbres debout au Tour 7 |
| `dividend_repousse_vs_t7_score_pt` | points de forêt | Score à l'arrêt avec Repousse, moins score au Tour 7 |
| `dividend_raw_vs_t7_raw_pt`, `dividend_raw_vs_t7_score_pt` | points de forêt | Arbres debout à l'arrêt, moins arbres debout au Tour 7 ; moins score au Tour 7 |
| `share_triomphe_saves_trees_repousse_adj`, `share_triomphe_saves_trees_raw` | % | Part des fins anticipées où l'arrêt fait mieux que la poursuite, avec ou sans Repousse |
| `success_curve` | groupe | Part des parties au-dessus de chaque seuil de 50 à 90 % |
| `rule_triomphe_or_x_pct` | étiquettes | Par seuil : fin anticipée, ou score au Tour 7 au moins égal au seuil |
| `strict_trees_saved_x_pct` | étiquettes | Par seuil : score officiel au moins égal au seuil |
| `construction_dynamics` | groupe | Rythme des constructions |
| `mean_tiles_built` | par partie | Tuiles bâties sur les 7 tours |
| `share_available_tiles_built_pct` | % | Part des tuiles de la table qui sont bâties |
| `mean_rooted_tiles_t7` | par partie | Tuiles enracinées au Tour 7 |
| `mean_build_turn_all`, `mean_build_turn` | tour | Tour moyen de construction |
| `builds_per_game_by_turn` | étiquettes, par partie | Constructions à chaque tour, par partie |
| `builds_share_by_turn_pct` | étiquettes, % | Les mêmes constructions, en part du total de la partie |

## Campagne : plateau, équité, échelle

| Rubrique | Unité | Sens |
| --- | --- | --- |
| `overall`, `by_difficulty`, `by_n_players`, `by_peuple`, `B4_EXPERT_by_peuple` | étiquettes | Toutes parties, puis par difficulté, par taille de table, par Peuple ; `B4_EXPERT_by_peuple` pour le bot expert |
| `arbres_debout_pct`, `potential_repousse_score_pct` | % de forêt | Arbres debout ; score si la partie s'arrêtait là, Repousse comprise |
| `souches_total`, `empty_parcels_total` | par partie | Souches et parcelles vides sur la table |
| `min_trees_any_ray` | arbres | Arbres du rayon le plus atteint |
| `all_rays_ge1_tree_pct`, `all_rays_ge3_trees_pct` | % | Part des parties où tous les rayons gardent au moins 1 arbre, au moins 3 |
| `mean_abatteuse_pos`, `mean_bulldozer_pos` | nombre | Rang moyen des machines, de 1 (bord) à 5 (cœur) |
| `machines_at_p4_p5` | par partie | Machines aux rangs 4 et 5 |
| `no_machine_at_p5_pct`, `no_machine_at_p4_p5_pct` | % | Part des parties sans machine au rang 5, aux rangs 4 et 5 |
| `altered_machines_count`, `anneaux_on_board`, `pieges_in_forest`, `insectes_in_forest` | par partie | Machines altérées, Anneaux, Pièges et Insectes présents |
| `percees_this_turn` | par partie | Percées du tour |
| `zero_percee_table_pct`, `zero_percee_animal_rays_pct`, `zero_percee_onirique_rays_pct` | % | Part des cas sans Percée : toute la table, rayons des Peuples animaux, rayons des Humains et Entités |
| `patron_present_unbreached_pct`, `patron_and_neighbors_unbreached_pct` | % | Part des parties où le rayon du Patron n'est pas percé ; lui et ses voisins |
| `defs_standing_before_5a` | par partie | Pions de défense en place avant l'Accalmie |
| `bag_size_end_5a`, `infiltres_in_bag_end_5a` | par partie | Jetons dans le sac en fin d'Accalmie, dont Infiltrés |
| `tiles_built_cum_pct` | % | Part cumulée des tuiles de la table déjà bâties |
| `gardiens_actifs`, `gardiens_repousse`, `reves_actifs`, `reves_repousse`, `nids_actifs`, `nids_repousse` | par partie | Tuiles de chaque famille, actives ou enracinées (en Repousse) |
| `reves_progress_sum` | par partie | Avancée cumulée des Rêves actifs |
| `marginal_team_score_pt` | points de forêt | Score des tables où le Peuple siège, moins les autres, de 3 à 5 joueurs |
| `marginal_by_n_pt` | étiquettes | Le même écart par taille de table |
| `n_ray_appearances` | nombre | Parties où le Peuple siège |
| `personal_survival_pct` | % | Arbres debout sur son propre rayon, sur 11 |
| `zero_tree_ray_pct`, `le_one_tree_ray_pct`, `razed_ray_pct` | % | Part des parties où son rayon finit sans arbre, avec un arbre au plus, rasé |
| `collisions_w2_per_game` | par partie | Collisions sur tuile en 2e vague |
| `orphan_build_pawns_per_game`, `orphan_build_pawns` | par partie | Pions restés seuls sur un chantier non bâti |
| `tambour_evictions_w2_per_game` | par partie | Pions évincés par le Tambour en 2e vague |
| `w2_revision_rounds_per_game`, `w2_revised_moves_per_game` | par partie | Tours de la passe de confirmation, et poses qu'elle modifie |
| `preplanned_moves`, `fallback_moves` | nombre | Poses préparées d'avance, et poses de repli, sur toutes les parties |
| `automatic_roots_per_game` | par partie | Enracinements automatiques, exclus des parts de choix d'Accalmie |
| `accalmie_shares_pct`, `accalmie_shares_by_agent_pct` | étiquettes | Part de chaque geste d'Accalmie, puis par profil de bot |
| `rungs` | liste | Profils de l'échelle, du plus faible au plus fort |
| `steps` | liste | Écart entre deux barreaux voisins |
| `from`, `to` | texte | Les deux profils comparés ; l'écart est `to` moins `from` |
| `delta_pt`, `ci95_pt`, `delta_ci95_pt` | points de forêt | Écart apparié de score au Tour 7 et son intervalle |
| `delta_arbres`, `ci95_arbres` | arbres | Le même écart en arbres |
| `prob_superiority_pct` | % | Part des paires où le premier fait mieux (égalités comptées pour moitié) |
| `vs_B3_ATTENTIF` | étiquettes | Chaque profil moins `B3_ATTENTIF` |
| `maillon_faible_par_focus_peuple` | étiquettes | Par Peuple : un seul siège joue en débutant parmi des experts |
| `meneur_par_focus_peuple` | étiquettes | Par Peuple : un seul siège joue en expert parmi des débutants |
| `paired_vs_B4_EXPERT`, `paired_vs_B1_DEBUTANT` | groupe | Écart apparié face à l'équipe toute experte, ou toute débutante |

## Campagne : machines, arbres et crédit des actions

| Rubrique | Unité | Sens |
| --- | --- | --- |
| `funnel_and_ledger` | étiquettes | Par bot : pioches, devenir des machines, compte des palets |
| `draws_per_game` | groupe | Jetons piochés par partie, par nature |
| `patron`, `infiltre`, `mini_tuile`, `machine` | par partie | Jetons Patron, Infiltré, Mini-Tuile et Machine piochés |
| `anaconda_captive_turns` | par partie | Tours de captivité chez l'Anaconda |
| `machine_fates_per_game` | étiquettes, par partie | Devenir des machines piochées, en machines par partie ; une entrée par devenir |
| `machine_fates_share_pct` | étiquettes, % | Les mêmes devenirs, en part des machines piochées |
| `etouffe_toucan`, `captif_anaconda`, `etouffe_engagement`, `etouffe_reve`, `parade`, `percee_ordinaire`, `percee_coupe_rase` | par partie | Machines étouffées par le Toucan, captives, étouffées à l'Engagement ou par un Rêve, parées, Percées ordinaires, Coupes rases (en % sous `machine_fates_share_pct`) |
| `conservation_check_machines_ok`, `conservation_check_palets_ok` | booléen | Vrai si les comptes retombent juste |
| `palet_ledger_per_game` | groupe | Compte des palets d'arbre par partie |
| `arbres_couches_en_souches`, `souches_retirees_ordinaire`, `arbres_retires_ordinaire`, `arbres_retires_coupe_rase`, `souches_retirees_coupe_rase` | par partie | Arbres couchés en souches ; souches et arbres retirés par une Percée ordinaire ; arbres et souches retirés par une Coupe rase |
| `mini_tile_bag_yield` | groupe | Rendement des Mini-Tuiles mises au sac |
| `bag_entries_per_game` | par partie | Entrées de Mini-Tuile dans le sac |
| `activations_per_game` | par partie | Déclenchements |
| `yield_ratio` | nombre | Déclenchements par entrée au sac |
| `clause_rates_per_game` | groupe | Fréquence par partie de chaque clause rare des règles |
| `repli_abatteuse`, `repli_main_rayon_rase`, `tambour_evince_simultane`, `abstention_forcee_vague1`, `toucan_etouffement`, `nid_demonte_vidage`, `coupe_rase_coeur`, `coupe_rase_patron`, `ruche_protection_souches_percee_zero`, `alteration_prioritaire_sur_piege`, `piege_declenche`, `anaconda_capture`, `anaconda_liberation_enracinement`, `triomphe_tour_7` | par partie | Déclenchements de la clause du même nom |
| `counterfactual_credit` | étiquettes | Par bot puis par action : ce que change l'action, rejouée sans elle |
| `n_events` | nombre | Actions observées |
| `mean_net_trees_saved` | arbres | Arbres finaux gagnés par l'action |
| `mean_net_triomphe_gain_pct` | points de % | Gain de part de fins anticipées dû à l'action |

## Campagne : décisions, vie des tuiles, jeu sans parole

| Rubrique | Unité | Sens |
| --- | --- | --- |
| `decision_flavor` | groupe | Classement des décisions en quatre natures |
| `thresholds`, `eps_cos`, `tau_dom`, `tau_trap` | arbres | Seuils du classement : choix cosmétique sous 0,15, évidence à 1,25, tentation à 0,35 |
| `by_stage`, `by_tile`, `by_family` | étiquettes | Par étape du tour (`2.V1`, `2.V2`, `2.DE_OISEAUX`), par tuile, par famille |
| `n_decisions` | nombre | Décisions classées |
| `shares_pct` | étiquettes | Part de chaque nature : choix cosmétique, tentation de courte vue, évidence, vrai dilemme |
| `mean_spread` | arbres | Écart entre le meilleur et le pire coup |
| `mean_delta_12` | arbres | Écart entre les deux meilleurs coups |
| `mean_myopic_regret` | arbres | Ce que perd le coup qui paraît le meilleur à courte vue |
| `bga_seq_pauses_per_game` | par partie | Arrêts BGA dus au jeu en séquence |
| `horizon_comparison` | groupe | Jeu à longue vue contre jeu à courte vue |
| `family_b_h5_vs_h0`, `family_a_search_vs_myopic` | groupe | Les deux familles de bots : avec et sans regard sur la suite |
| `full_mean_pct`, `myopic_mean_pct` | % de forêt | Score au Tour 7 à longue vue, et à courte vue |
| `rupture_lifecycle` | groupe | Vie d'une tuile, de l'ouverture du chantier à l'enracinement |
| `n_games_present` | nombre | Parties où la tuile est sur la table |
| `open_rate_pct` | % | Part des parties où son chantier est ouvert |
| `built_same_turn_pct`, `built_later_pct`, `abandoned_never_built_pct` | % | Parmi les chantiers ouverts : bâtis le tour même, plus tard, jamais |
| `mean_invest_pawns` | pions | Pions posés sur le chantier |
| `mean_active_turns` | tours | Tours passés active, une fois bâtie |
| `demount_rate_pct` | % | Part des tuiles bâties qui sont démontées |
| `mean_activations_when_built` | par partie | Déclenchements, dans les parties où elle est bâtie |
| `flexibility_probe` | groupe | Sonde de souplesse : changer de plan en 2e vague |
| `total_concertation_decisions` | nombre | Décisions de concertation examinées |
| `pivot_rate_pct` | % | Part où le joueur change de plan |
| `mean_net_trees_gain` | arbres | Gain du changement de plan |
| `rigid_fallback_decisions`, `sequence_length_mismatch_events` | nombre | Cas où la sonde a dû se replier ; à lire avec elle |
| `silence_anatomy` | groupe | Ce que coûte de jouer sans se parler |
| `phase_split_t7_score_pct` | étiquettes | Score au Tour 7 selon le bot qui joue la phase silencieuse (`_S`) et celui qui joue la concertation (`_C`) ; `H1_OPEN` joue paravents ouverts |
| `brier_wave2` | groupe | Qualité des prévisions sur la 2e vague des partenaires (score de Brier, plus bas = mieux) |
| `n_obs` | nombre | Prévisions notées |
| `partner_reasoning_0`, `partner_reasoning_1`, `with_tentative_wave2` | nombre | Score de Brier sans raisonnement sur les partenaires, avec, et en connaissant leur pose provisoire de 2e vague |
| `collisions_and_orphans_per_game` | groupe | Accrocs du jeu simultané |
| `wave1_collisions`, `wave2_collisions` | par partie | Collisions sur tuile, par vague |
| `wave1_evicted_pawns`, `wave2_evicted_pawns` | par partie | Pions évincés, par vague |
| `wave1_tambour_evictions`, `wave2_tambour_evictions` | par partie | Pions évincés par le Tambour, par vague |
| `tile_silent_footprint` | étiquettes | Par tuile : poses que sa seule présence déplace |
| `silent_shift_w1_pct`, `silent_shift_w2_pct` | % | Part des poses de 1re et de 2e vague qui changent quand la tuile devient neutre |

## Campagne : tuiles, frontières, sondes

| Rubrique | Unité | Sens |
| --- | --- | --- |
| `delta_text_vs_neutral_pt`, `delta_text_vs_neutral_ci95` | points de forêt | Tuile normale moins tuile au pouvoir éteint, score au Tour 7, et son intervalle |
| `delta_text_p_raw`, `delta_text_q_fdr` | probabilité | Valeur p, puis corrigée sur les tuiles réellement jouées |
| `delta_text_eb_pt` | points de forêt | Le même écart, resserré vers zéro selon sa précision |
| `delta_text_strict65_pt`, `delta_text_triomphe_pt` | points de % | Effet du pouvoir sur la part de parties à 65 % ou plus, et sur la part de fins anticipées |
| `delta_build_decision_pt` | points de forêt | Jeu normal moins interdiction de bâtir la tuile, score au Tour 7 |
| `delta_keep_active_vs_root_asap_pt` | points de forêt | Jeu normal moins enracinement immédiat, score au Tour 7 |
| `delta_bga_pauses_per_turn` | par tour | Effet de la tuile sur les arrêts BGA |
| `invest_rate_pct`, `built_rate_pct`, `rooted_rate_pct` | % | Part des parties où le bot y pose un pion, la bâtit, l'enracine |
| `orphan_abandon_rate_pct` | % | Part des chantiers investis puis abandonnés |
| `b4_delta_text_vs_neutral_pt`, `b4_delta_text_vs_neutral_ci95` | points de forêt | Le même écart, joué par `B4_EXPERT` |
| `b4_n_paired` | nombre | Paires appariées jouées par `B4_EXPERT` |
| `b4_built_rate_pct` | % | Part des parties où `B4_EXPERT` bâtit la tuile |
| `b4_measure_status` | texte | Qualité de mesure de la tuile chez `B4_EXPERT` : `JOUEE`, `PEU_JOUEE` ou `NON_JOUEE` |
| `peuples`, `tiles` | liste | Les deux Peuples voisins et leurs deux tuiles |
| `main_a_pt`, `main_b_pt` | points de forêt | Effet de chaque tuile seule, score au Tour 7 |
| `both_pt` | points de forêt | Effet des deux tuiles ensemble |
| `synergy_2x2_pt`, `synergy_2x2_ci95` | points de forêt | Les deux ensemble, moins chacune seule, plus aucune ; négatif = redondance |
| `synergy_p_raw` | probabilité | Valeur p de l'interaction |
| `P1_normal_1_2_vs_difficile_2_3_and_bare_forest` | étiquettes | Sonde 1 : difficulté, et forêt sans défense |
| `P2_eveil_sommeil_ablation` | étiquettes | Sonde 2 : avec et sans fins anticipées, et selon l'objectif du bot |
| `P3_wave2_blind_vs_direct_only_vs_single_confirm` | groupe | Sonde 3 : 2e vague à l'aveugle, ou avec une seule confirmation |
| `summary` | étiquettes | Bilan par bras |
| `ecarts_apparies` | étiquettes | Écart apparié de chaque sonde, bras moins bras de référence, en points de forêt et en arbres |
| `P4_accalmie_vitality_across_skill_ladder` | groupe | Sonde 4 : usage de l'Accalmie selon le niveau |
| `forbid_infiltrer_duel` | étiquettes | Avec et sans Infiltration |
| `P5_humains_dignity_tambour_and_onirique_tables` | groupe | Sonde 5 : Tambour, et tables à Peuples oniriques |
| `tambour_duel`, `onirique_tables` | étiquettes | Avec et sans Tambour ; tables selon leurs Peuples oniriques |
| `mean_souches`, `mean_symboles`, `mean_conversions` | par partie | Souches, symboles de Repousse et conversions effectives au Tour 7 |
| `humains_survival_pct` | % | Arbres debout sur le rayon des Humains, sur 11 |
| `P6_machine_differentiation_and_parade_conservation` | groupe | Sonde 6 : machines différenciées ou non |
| `machines_duel` | étiquettes | Bulldozer et Abatteuse distincts, ou identiques |
| `parade_conservation_ablation_refs` | étiquettes, points de forêt | Rappel de l'effet de deux tuiles de parade, en points de forêt |

## Pour une IA qui ne peut pas lancer de commande

Certaines IA lisent des fichiers mais ne lancent rien (Gemini en conversation, par exemple). Pour elles, la page « Releases » du dépôt, étiquette `ai-context`, offre un seul fichier à joindre à un prompt, `repo-context.txt` (environ 1 Mo, de l'ordre de 350 000 jetons). Il contient les documents du dépôt, le catalogue des tuiles, puis le registre : toutes les mesures à jour et à rejouer, et 30 mesures au plus par calcul historique. Le code n'y est pas. Il est refait à chaque fusion dans `main` et chaque nuit (`.github/workflows/ai-context.yml`).
