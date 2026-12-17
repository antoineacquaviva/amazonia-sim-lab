# Audit Temps 3ter — moteur, bots et référentiel « Expérience Joueur »

- **Dépôt :** `antoineacquaviva/amazonia-sim-lab`, branche `main`, commit audité `aab32fc` (Passe 3B, 16 décembre 2026).
- **Nature :** audit non destructif. 118 annotations `# AUDIT` (91 identifiants) ont été posées en commentaires dans 14 fichiers Python. Aucune instruction n'a changé : les arbres syntaxiques sont identiques avant et après.
- **Lecture rapide :** la section 1 suffit pour décider. La section 4 donne l'ordre des travaux.

Vocabulaire utilisé partout : **ED** est le score à la fin réelle de la partie, victoire anticipée comprise. **T7** est le score d'une partie prolongée jusqu'au Tour 7. Les écarts sont en points de pourcentage d'arbres sauvés (pt), suivis de leur intervalle de confiance à 95 %. « Étalon » désigne le fond `ETALON_DUAL15`.

## 1. Synthèse exécutive et index croisé

### 1.1 Verdict

**Le moteur est fiable. Les bots et la mesure ne le sont pas encore assez pour choisir un catalogue.** Le tir complet du scanner sur la VM doit attendre le palier A de la feuille de route : lancé aujourd'hui, il classerait mal au moins deux TWIST majeurs, puis casserait le portique de validation.

Ce qui tient :

- **Aucune fuite d'information cachée.** 12 126 décisions de bots ont été rejouées après redistribution des cartes et dés cachés : toutes identiques.
- **Les bots prédisent le vrai moteur.** Sur 14 464 activations de machines, la case d'arrivée et le Seuil annoncés par les bots sont toujours ceux du moteur.
- **La symétrie des tables miroirs est exacte** sur l'étalon, et la Passe 3B a bien conservé le Cœur au bit près (vérifié contre le commit `4e477cc`).
- **Les 71 textes sont tous branchés dans la bonne fenêtre.** 38 sont conformes sans réserve. Les 33 autres ont un cas limite ou participent à une collision (2.4) ; la plupart demandent un arbitrage de texte plutôt qu'une correction de code.

Cinq constats critiques :

1. **Le prochain tir prévu casse le portique (BUG-01).** `run_scanner_3b_vm.sh` écrit `data/studio_metrics_v9.json`, puis lance `verify_lot.py`. Un test exige que ce fichier n'existe pas : la porte 6 passe au rouge et le script s'arrête.
2. **Le scanner note la mauvaise fin de partie (STAT-01).** Il lit le score au Tour 7, même après une victoire anticipée. M4:B vaut +2,5 pt en jeu réel et 0,0 dans le scanner ; G12:C vaut +2,7 pt contre +0,3.
3. **Les bots surévaluent de 2 à 5 fois toute tuile déjà posée (BOT-01, BOT-02).** Ils refusent donc les effets qui la déplacent. G1:B et G8:B sont refusés dans 99 % des cas, alors que ces deux TWIST valent environ +3 pt une fois l'évaluateur recalé.
4. **La certification « 10/10 portes » n'est plus vraie (REF-03).** Le digest versé date d'avant la Passe 3A. Rejoué au commit audité (17 336 parties), le Référentiel donne 8/10 : les portes 5 et 10 échouent.
5. **Un Rêve défendu que l'on déplace garde ses pions (BUG-02).** Avec G12:C, des Défenseurs restent bloqués d'un tour sur l'autre dans 13 % des parties, et aucun contrôle ne le voit.

Un sixième, classé majeur, pèse lourd sur le Temps 4 : **les tables à 3 joueurs sont bridées par les bots, pas par le jeu (BOT-06).** Des freins propres à ce format suppriment 1,4 tuile sur 4,9 aux Tours 1 à 3, sans gain de score.

Et un constat relève des textes, pas du code : **huit tables à 3 joueurs sur 40 restent sous 70 % de parties avec un twist vécu à temps, quel que soit le catalogue choisi et même avec des bots recalés (3.3).** Ce sont les compositions H-E-I (15 %), E-R-I (27 % au mieux), E-O-I (46 %) et M-O-I (55 %). Aucun TWIST n'existe sur les frontières E_I et O_I.

### 1.2 Ce que changent une douzaine de constantes

J'ai simulé hors dépôt le recalage de l'évaluateur (BOT-01, BOT-02), du bandeau (BOT-05), du placement des Nids (BOT-07) et le retrait des freins à 3 joueurs (BOT-06). Les constantes ont été calées sur des graines différentes de celles du test.

| Mesure | Bots actuels | Bots recalés | Échantillon |
| :--- | :---: | :---: | :--- |
| Score ED, catalogues candidats complets | 58,4 % | **+2,4 ± 0,6 pt** | 985 parties appariées |
| Score ED, fond étalon | 57,6 % | **+1,4 ± 0,6 pt** | 591 parties (sans BOT-06) |
| Score ED, 3 joueurs, catalogues candidats | 54,8 % | **+4,1 ± 1,9 pt** | 1 920 parties |
| Tables à 3 joueurs avec un twist vécu à temps | 25 % | **52 %** | 1 920 parties |
| Sièges spectateurs à 3 joueurs | 45 % | **18 %** | 1 920 parties |
| G1:B face à l'étalon | −0,2 ± 0,5 pt | **+3,0 ± 0,7 pt** | 320 parties par bras |
| G8:B face à l'étalon | −0,6 ± 0,4 pt | **+2,7 ± 0,7 pt** | 320 parties par bras |

Ce gain vaut celui de l'anticipation à un tour du bot B3 (+1,3 à +2,2 pt), qui coûte 16 fois plus de calcul. À 3 joueurs, un second échantillon, plus petit (100 parties), donne +1,8 pt : le gain est réel, sa taille reste incertaine. Ces constantes ne sont pas une version finale : elles poussent par exemple G13:B à être trop joué (3.2).

J'ai aussi fait tourner en réduction l'optimiseur du Temps 4 (3.8). Les trois catalogues qu'il trouve font vivre un twist à temps dans 90 à 92 % des parties, contre 70 % pour des catalogues tirés au hasard, avec 7 à 12 % de sièges spectateurs au lieu de 17 %, sans ajouter de pauses. La méthode est donc réaliste ; les catalogues eux-mêmes devront attendre les bots corrigés.

### 1.3 Décisions attendues de l'auteur

Les six premiers points bloquent le palier A, car le code ne peut pas trancher à la place du texte. Le septième conditionne le Temps 4.

| N° | Question | Constats liés | Ma recommandation |
| :---: | :--- | :--- | :--- |
| 1 | Un Rêve défendu déplacé sur une case déjà passée : clôture immédiate, ou pions rendus au Ménage ? | BUG-02 | Interdire G12:C et G11:C sur un Rêve défendu déjà dépassé, et rendre les pions au Ménage par sécurité |
| 2 | Un rebond (G3:C, R9:A) peut-il déclencher G1:B, G8:B, G10:B, G12:A, G14:C et le déplacement de G15:B ? | FID-01 | Oui : le pare-feu d'un seul rebond suffit |
| 3 | L'Ara peut-il bâtir gratuitement en copiant R5:B ? | FID-03 | Non : exiger les 2 Défenseurs |
| 4 | Que font G2 et G14:B sur Entraide, quand aucune machine ne déclenche ? | FID-02 | Écrire « choisissez une machine de sa frontière », comme le code le fait déjà |
| 5 | R2:B, M1:A et R7:A : que veulent dire « barrer » et « quitter » ? | FID-04, FID-05 | Même règle pour tous les déplacements, dans les deux sens |
| 6 | Ordre des arrêts automatiques au Pas 3 | FID-15 | Écrire l'ordre actuel : anneau, Guêpier, Piège, reflet, fosse |
| 7 | Faut-il créer des TWIST sur E_I et O_I ? | Section 3.3 | Oui : un texte vivant et précoce sur R10 ou M5, puis un sur G15 ou M3 |

### 1.4 Méthode et limites

- Toutes les mesures viennent d'un banc de mesure écrit **hors du dépôt**, qui importe le moteur sans le modifier. Un pilote par phases reprenable redonne 300 parties sur 300 à l'identique de `play_game`.
- Les comparaisons sont appariées par graine, et les intervalles calculés par grappes de paires miroirs. Le Référentiel complet et le scanner officiel ont été lancés sur des copies ; le scanner à 1 répétition seulement, au lieu de 3.
- **PyPy 3.11 n'a pas pu être installé** dans mon environnement (téléchargement bloqué). Les chiffres PyPy viennent de PyPy 7.3.15 (Python 3.9) sur une copie adaptée du code. Les ordres de grandeur sont fiables, pas la deuxième décimale.
- Les valeurs mesurées par bifurcation dépendent de la politique qui joue la suite (B2). Elles sont donc plutôt des minorants de ce qu'une vraie table tirerait d'un effet.
- Les correctifs des bogues BUG-01 à BUG-08 et de STAT-01 proposés en section 2 ont été essayés sur une copie : 18 tests verts ; sur 2 400 parties aléatoires, plus aucune violation d'invariant, exception ni jeton fantôme.

### 1.5 Index croisé des annotations `# AUDIT`

118 annotations, 91 identifiants : 6 critiques, 36 majeurs, 49 mineurs. La ligne indiquée est celle du commentaire dans le fichier annoté. Pour tout retrouver : `grep -rn "# AUDIT \[" engine bots campaigns scripts tests`.

| ID | Priorité | Catégorie | Fichier et ligne | Constat |
| :--- | :---: | :--- | :--- | :--- |
| BUG-01 | Critique | BOGUE | `tests/test_71_profiles_v9.py` : 1834 | Le prochain tir du scanner rend la porte 6 rouge : un test suppose l'absence de métriques |
| BUG-02 | Critique | BOGUE | `engine/core.py` : 510, 1251, 2372 ; `engine/effects_v9.py` : 1350, 1416 | Un Rêve défendu déplacé pendant l'Assaut garde ses pions d'un tour sur l'autre |
| BOT-01 | Critique | BIAIS-BOT | `bots/agents.py` : 2778 | Tuiles en jeu surévaluées de 2 à 5 fois par l'évaluateur |
| BOT-02 | Critique | BIAIS-BOT | `bots/agents.py` : 2844, 2893 | Bonus de profil faux, parfois de signe ; Patron, palet annoncé et mémoire absents |
| STAT-01 | Critique | STATISTIQUE | `campaigns/scanner_temps_3b.py` : 179 | Score du scanner lu au Tour 7, pas à la fin réelle de la partie |
| REF-03 | Critique | REFERENTIEL | `campaigns/referentiel.py` : 848 | Certification 10/10 périmée : 8/10 au commit audité |
| BUG-03 | Majeur | BOGUE | `engine/core.py` : 1043, 1139 ; `engine/effects_v9.py` : 694 | G5:A × R5:B × G11:A laisse 2 pions au perchoir et lève une exception |
| BUG-04 | Majeur | BOGUE | `engine/core.py` : 2008 ; `engine/effects_v9.py` : 1000, 1131 | G6:B ou G4:A renvoient un jeton sur une case déjà close : jeton fantôme |
| BUG-05 | Majeur | BOGUE | `engine/core.py` : 2077 | S'infiltrer en second choix d'Accalmie est ignoré en silence |
| BUG-06 | Majeur | BOGUE | `engine/effects_v9.py` : 389, 1196 | Le rebond G3:C → G8:A perd l'événement d'origine : 0 anneau au lieu de 2 |
| BUG-08 | Majeur | BOGUE | `bots/agents.py` : 815 | « 0 or x » : cadence lue sur le mauvais siège quand le Gouverneur est au siège 0 |
| FID-01 | Majeur | FIDELITE | `engine/effects_v9.py` : 848 | `is_rebound` rend muets G1:B, G8:B, G10:B, G12:A, G14:C et la moitié de G15:B sur un rebond |
| FID-02 | Majeur | FIDELITE | `engine/effects_v9.py` : 1493 | Aucune règle écrite quand aucune machine ne déclenche (G2, G14:B sur Entraide) |
| FID-03 | Majeur | FIDELITE | `engine/effects_v9.py` : 81, 1584 | G11:A copiant R5:B bâtit une tuile sans aucun Défenseur |
| BOT-03 | Majeur | BIAIS-BOT | `bots/agents.py` : 2149, 2206 | Réflexe d'horloge à l'Accalmie, pour les Gardiens et les Nids |
| BOT-04 | Majeur | BIAIS-BOT | `bots/agents.py` : 1252 | Valeur de construction identique pour tous les textes d'une tuile |
| BOT-05 | Majeur | BIAIS-BOT | `bots/agents.py` : 822 | Cadences de bandeau inversées : Entraide sous-estimée |
| BOT-06 | Majeur | BIAIS-BOT | `bots/agents.py` : 1297 | Freins propres aux tables à 3 joueurs |
| BOT-07 | Majeur | BIAIS-BOT | `bots/agents.py` : 1791 | Placement des Nids au signe inversé |
| BOT-08 | Majeur | BIAIS-BOT | `bots/agents.py` : 1041 | Sous-agent qui prend toujours la première option |
| BOT-09 | Majeur | BIAIS-BOT | `bots/agents.py` : 1846 | Une seule croyance tirée, égalités tranchées au hasard |
| BOT-10 | Majeur | BIAIS-BOT | `bots/agents.py` : 1409 | Horizon de Glissement incomplet (R8:B, R2:C, R10:A, M5:B) |
| STAT-02 | Majeur | STATISTIQUE | `campaigns/scanner_temps_3b.py` : 517 | Duels de même frontière : environ 1 % de la variance d'interaction |
| STAT-03 | Majeur | STATISTIQUE | `campaigns/scanner_temps_3b.py` : 622 | « Meilleur binôme » = maximum d'estimations bruitées |
| STAT-04 | Majeur | STATISTIQUE | `campaigns/scanner_temps_3b.py` : 711 | 3 répétitions : puissance insuffisante |
| STAT-05 | Majeur | STATISTIQUE | `engine/tiles.py` : 146 | `acts_per_game` compte des appels, pas des effets |
| STAT-06 | Majeur | STATISTIQUE | `engine/core.py` : 2205 ; `engine/state.py` : 820 | Appariement des graines perdu dès qu'une tuile touche au sac |
| STAT-08 | Majeur | STATISTIQUE | `campaigns/referentiel.py` : 614 | Erreur type du Référentiel 1,41 fois trop petite |
| STAT-09 | Majeur | STATISTIQUE | `campaigns/scanner_temps_3b.py` : 140 | Fond étalon uniforme, muet pour les méta-profils |
| REF-01 | Majeur | REFERENTIEL | `engine/core.py` : 2152 | `play_game` monolithique, impossible à reprendre en cours de tour |
| REF-02 | Majeur | REFERENTIEL | `campaigns/referentiel.py` : 822 | Portes 1 et 2 qui ne peuvent pas échouer |
| REF-04 | Majeur | REFERENTIEL | `campaigns/referentiel.py` : 873 | Porte 9 non appariée, franchie par chance |
| PERF-01 | Majeur | PERFORMANCE | `campaigns/referentiel.py` : 1116 ; `campaigns/scanner_temps_3b.py` : 116 | Tables miroirs identiques au bit près : moitié du calcul redondante |
| PERF-02 | Majeur | PERFORMANCE | `engine/core.py` : 2267 ; `bots/agents.py` : 1670 | Priorité de pose : plus du quart du temps de B2, sans gain de force |
| PERF-03 | Majeur | PERFORMANCE | `engine/rng.py` : 32 ; `bots/agents.py` : 1112 | Générateur en entiers longs, tiré pour chaque option |
| PERF-04 | Majeur | PERFORMANCE | `campaigns/referentiel.py` : 1124 | Blocs contigus et barrière par bras |
| FACT-01 | Majeur | DUPLICATION | `engine/core.py` : 233 ; `bots/agents.py` : 414 | Règle d'avancée des machines écrite trois fois |
| FACT-02 | Majeur | DUPLICATION | `bots/agents.py` : 104 | Détection des effets continus écrite trois à quatre fois |
| FACT-04 | Majeur | DUPLICATION | `engine/core.py` : 2259 ; `bots/agents.py` : 3002 | Ordonnanceur de vague copié dans les bots |
| FACT-05 | Majeur | DUPLICATION | `engine/effects_v9.py` : 247 | Application des options doublée entre `core.py` et `effects_v9.py` |
| TEST-01 | Majeur | TEST | `engine/state.py` : 1001 | Aucun invariant de fin d'Assaut ni de Ménage |
| TEST-04 | Majeur | TEST | `tests/test_71_profiles_v9.py` : 1745 | « 71 clés couvertes » vérifie le catalogue, pas le jeu |
| BUG-07 | Mineur | BOGUE | `campaigns/run_etalon_4_difficultes.py` : 521 | Appel à `explorer.exe` sans garde : sortie en erreur sous Linux et Docker |
| FID-04 | Mineur | FIDELITE | `engine/core.py` : 255 | R2:B ne barre pas une machine partie de la même parcelle |
| FID-05 | Mineur | FIDELITE | `engine/core.py` : 280 | M1:A bloque le recul de R7:A, mais pas les autres reculs |
| FID-06 | Mineur | FIDELITE | `engine/core.py` : 1837 | L'Insecte de G14:A survit à une machine Altérée ou piégée |
| FID-07 | Mineur | FIDELITE | `engine/core.py` : 1388 | R3:B ne déploie pas ses Défenseurs quand il s'Enracine |
| FID-08 | Mineur | FIDELITE | `engine/core.py` : 1378 | R1:C ne résonne pas quand le Tambour fait sortir R1 |
| FID-09 | Mineur | FIDELITE | `engine/effects_v9.py` : 1088 | G5:B ne propose pas de déplacer un Piège tant que la réserve n'est pas vide |
| FID-10 | Mineur | FIDELITE | `engine/core.py` : 1324 | R9:C altère aussi avec 2 Défenseurs dont un Oiseau |
| FID-11 | Mineur | FIDELITE | `engine/effects_v9.py` : 933 | Effets obligatoires qui peuvent nuire à leur propriétaire |
| FID-12 | Mineur | FIDELITE | `engine/effects_v9.py` : 1706 | R10:B s'arrête dès que les anneaux manquent |
| FID-13 | Mineur | FIDELITE | `engine/core.py` : 876 | Ordre des effets simultanés imposé au lieu d'être choisi |
| FID-14 | Mineur | FIDELITE | `engine/core.py` : 1447 | Entraide déclenchée alors que R3:A n'a pas agi |
| FID-15 | Mineur | FIDELITE | `engine/core.py` : 1773 | Priorité entre anneau au sol, Guêpier, Piège, reflet et fosse jamais écrite |
| BOT-11 | Mineur | BIAIS-BOT | `bots/agents.py` : 1386 | Grand Conseil (R5:A) sur-joué |
| BOT-12 | Mineur | BIAIS-BOT | `bots/agents.py` : 1236 | Perchoir (G5:A) noté à valeur fixe |
| BOT-13 | Mineur | BIAIS-BOT | `bots/agents.py` : 2065 | Sanction du Patron aveugle aux pièces stockées sur la tuile |
| BOT-14 | Mineur | BIAIS-BOT | `bots/agents.py` : 802 | Valeur unique pour tous les Gardiens actifs |
| BOT-15 | Mineur | BIAIS-BOT | `bots/agents.py` : 2008 | Éclosion qui punit toujours l'empilement |
| BOT-16 | Mineur | BIAIS-BOT | `bots/agents.py` : 1894 | Dé écarté ignoré quand G4:A est actif |
| BOT-17 | Mineur | BIAIS-BOT | `bots/agents.py` : 3068 | B3 : 2 candidats, 2 croyances, évaluateur faussé |
| STAT-07 | Mineur | STATISTIQUE | `campaigns/scanner_temps_3b.py` : 185 | Pauses BGA : moyenne seule, sans 95e centile |
| STAT-10 | Mineur | STATISTIQUE | `engine/core.py` : 1124 | Deux vrais choix non comptés comme pauses |
| REF-05 | Mineur | REFERENTIEL | `campaigns/referentiel.py` : 887 | Porte 10 limitée à une seule doctrine |
| PERF-05 | Mineur | PERFORMANCE | `engine/state.py` : 346 | Métriques clonées à chaque simulation (3 % au plus) |
| PERF-06 | Mineur | PERFORMANCE | `bots/agents.py` : 2515 | Croyance reconstruite à partir d'un état complet |
| PERF-07 | Mineur | PERFORMANCE | `engine/core.py` : 1751 | Petites allocations répétées (3 % au plus) |
| PERF-08 | Mineur | PERFORMANCE | `campaigns/scanner_temps_3b.py` : 553 | Chauffe de PyPy : environ 3 000 parties par processus |
| FACT-03 | Mineur | DUPLICATION | `engine/core.py` : 913 | Quotas de Repousse calculés trois fois |
| FACT-06 | Mineur | DUPLICATION | `engine/core.py` : 1595 | Cases d'Éclosion calculées cinq fois |
| FACT-07 | Mineur | DUPLICATION | `campaigns/referentiel.py` : 314 ; `campaigns/scanner_temps_3b.py` : 232 | CVaR20 en trois versions et deux définitions |
| FACT-08 | Mineur | DUPLICATION | `campaigns/modular_tiles.py` : 26 ; `scripts/build_studio_v9.py` : 140 | Emplacements de frontières calculés trois fois |
| DEAD-01 | Mineur | CODE-MORT | `engine/core.py` : 2427 | Ligne inatteignable en fin de `play_game` |
| DEAD-02 | Mineur | CODE-MORT | `engine/core.py` : 1262 | `real_defs_r` calculé puis jeté |
| DEAD-03 | Mineur | CODE-MORT | `engine/rng.py` : 13 ; `engine/state.py` : 113 | `SRC_TACTICS_SETUP`, `rand_event`, `is_bag_tile_card` inutilisés |
| DEAD-04 | Mineur | CODE-MORT | `engine/state.py` : 300 | Deux compteurs de pauses jamais incrémentés |
| DEAD-05 | Mineur | CODE-MORT | `engine/state.py` : 514, 1265 | Accesseurs de compatibilité utilisés par les seuls tests, ou par personne |
| DEAD-06 | Mineur | CODE-MORT | `engine/tiles.py` : 45, 65 | `stifled_machine` et crochets continus sans aucun utilisateur |
| DEAD-07 | Mineur | CODE-MORT | `bots/agents.py` : 74 | `AGENT_KINDS` exporté mais jamais lu |
| DEAD-08 | Mineur | CODE-MORT | `bots/agents.py` : 167, 943, 1856, 2105 | Cinq fonctions ou branches jamais exécutées dans les bots |
| DEAD-09 | Mineur | CODE-MORT | `engine/core.py` : 741 | Cinq blocs inatteignables dans `_vider_parcelle` |
| DEAD-10 | Mineur | CODE-MORT | `campaigns/referentiel.py` : 40 | Champs `bloc` et `group`, appel `asdict` jeté |
| DEAD-11 | Mineur | CODE-MORT | `campaigns/run_etalon_4_difficultes.py` : 47 | Campagne étalon redondante avec le Référentiel |
| DEAD-12 | Mineur | CODE-MORT | `campaigns/modular_tiles.py` : 367 | Banc modulaire incapable de charger un profil candidat |
| DEAD-13 | Mineur | CODE-MORT | `engine/core.py` : 83 | `choose_gardien_effect` jamais appelé par le moteur |
| TEST-02 | Mineur | TEST | `tests/test_coeur_scelle.py` : 227 | Un test enregistre un effet global et ne le retire pas |
| TEST-03 | Mineur | TEST | `tests/test_71_profiles_v9.py` : 709 | Assertion toujours vraie sur G4:B |
| TEST-05 | Mineur | TEST | `tests/test_71_profiles_v9.py` : 1807 ; `tests/test_coeur_scelle.py` : 314 | Symétrie testée sur 1 paire, rotation sur 1 table |
| TEST-06 | Mineur | TEST | `campaigns/scanner_temps_3b.py` : 173 | Scanner : 1 partie auditée sur 48, aucun duel |
| TEST-07 | Mineur | TEST | `tests/test_studio_catalog_v9.py` : 231 | Node.js exigé sans garde |

### 1.6 Constats hors des dossiers annotables

`verify_lot.py`, les scripts shell, la documentation et l'intégration continue ne font pas partie des dossiers à annoter. Leurs constats ne figurent donc qu'ici.

| ID | Priorité | Emplacement | Constat | Correctif |
| :--- | :---: | :--- | :--- | :--- |
| INFRA-01 | Majeur | `verify_lot.py`, `run_fuzzer` et `_run_candidate_fuzzer` | Bot et difficulté sont confondus. Sur les 500 parties du socle, le bot attentif ne joue qu'en Découverte **à blanc** (`idx % 4 == 0`). Sur les 220 parties multi-profils, le hasard ne voit que Découverte et Tendu, B2 que Normal et Expert. | Tirer bot, difficulté et catalogue par trois générateurs indépendants |
| INFRA-02 | Majeur | `Dockerfile.worker` | `contracts/` n'est pas copié : le scanner échoue au chargement du catalogue. Le point d'entrée lance la campagne redondante (DEAD-11), qui finit toujours en erreur sous Linux (BUG-07). | `COPY contracts/ ./contracts/` et `ENTRYPOINT ["pypy3", "-m", "campaigns.scanner_temps_3b"]` |
| INFRA-03 | Majeur | `scripts/run_scanner_3b_vm.sh` | Sous `set -e`, l'échec de `verify_lot.py` (BUG-01) masque le bloc final qui donne les commandes Git. | Corriger BUG-01 ; afficher le bloc avant la validation |
| INFRA-04 | Mineur | `.github/scripts/build_ai_context.sh` | `BASE_URL` et le motif `sed` de `REPO` contiennent des liens Markdown collés (`[https://github.com/$](…)`) : les liens d'index du snapshot sont cassés. Les motifs `PARTS` visent des fichiers disparus (`referentiel_v90.py`, `core_state_api.md`, `contracts/*v9_0*`). | Réécrire les deux lignes en clair ; mettre à jour les motifs |
| INFRA-05 | Mineur | `README.md`, `GEMINI.md`, `STATUS.md` | README et GEMINI annoncent 6 portes au lieu de 7. STATUS cite 59,06 % et 58,74 %, issus de l'ancienne campagne non appariée. | Aligner sur le Référentiel rejoué (57,95 % et 58,19 %) |
| INFRA-06 | Mineur | `pyproject.toml` | `duckdb` est installé mais jamais importé, alors que le dépôt se veut 100 % bibliothèque standard. | Retirer la dépendance |


---

## 2. Volet 1 — Constatations logicielles

### 2.0 Ce qui a été contrôlé, et ce qui tient

| Point du mandat | Contrôle | Résultat |
| :--- | :--- | :--- |
| Conservation de toutes les réserves (bois, 5 Insectes, 3 Altérations, 2 Pièges, Duel, Tambour, jetons Machine, Patron, Mini-Tuiles) | `audit_invariants` à chaque étape, 55 548 contrôles sur 2 000 parties à catalogues complets, pose attentive et effets au hasard | **Aucune pièce perdue ni dupliquée** |
| Nettoyage au Démontage et à l'Enracinement | Relecture : un seul chemin, `verb_enraciner` passe par `verb_demonter`, qui rend Pollen, pions, Pièges, Insectes, anneaux, Duel, Tambour, jeton prisonnier et captive | Complet |
| Nettoyage d'une parcelle ou d'un rayon vidé | Relecture de `_vider_parcelle`, mêmes parties | Complet |
| Nettoyage en fin de tour | Contrôle ajouté après l'Assaut et après le Ménage | **Trois défauts :** BUG-02 (22 parties sur 2 000), BUG-04 (2 sur 2 000), BUG-03 (plus rare) |
| Pare-feu anti-boucle (rebonds, Caméléon, Mémoire, Pollen) | Profondeur des effets emboîtés, mêmes parties | 3 niveaux au plus (R5:B → Entraide → G11:A → R5:B) ; aucune boucle possible, car G3:C, G11:A et R9:A refusent tout second rebond. Le pare-feu est même trop large (FID-01) |
| Information cachée | Secrets redistribués, décision rejouée | Aucune fuite (2.9) |
| Prédiction des bots | Case d'arrivée et Seuil annoncés contre moteur | Aucun désaccord sur 14 464 activations |

### 2.1 Priorité critique

#### BUG-01 — Le prochain tir casse le portique

- **Où :** `tests/test_71_profiles_v9.py`, test `test_all_71_keys_covered_in_multi_profile_games_belief_chiral_and_studio`. Lignes annotées : `test_71_profiles_v9.py:1834`.
- **Constat :** le test construit le contenu du Studio depuis la racine réelle du dépôt et exige `baseline_summary is None`. Dès que `data/studio_metrics_v9.json` existe, il échoue.
- **Preuve :** scanner officiel lancé sur une copie avec `--update-studio` (1 répétition, 20 362 parties, 295 secondes sur 2 cœurs), puis `verify_lot.py` : porte 6 rouge, 1 échec et 17 succès.
- **Correctif :** construire ce contenu depuis un dossier temporaire sans métriques.

```python
with tempfile.TemporaryDirectory() as td_nu:
    nu = Path(td_nu)
    for rel in ("contracts/tiles_candidates_v9.json", "docs/sources_v9/livret_regles_coeur.md"):
        (nu / rel).parent.mkdir(parents=True, exist_ok=True)
        (nu / rel).write_bytes((ROOT / rel).read_bytes())
    payload_default = build_studio_payload(nu)
assert payload_default["baseline_summary"] is None
```

#### BUG-02 — Un Rêve défendu déplacé garde ses pions

- **Où :** `engine/core.py` (`verb_glisser_saut`, `_resolve_reve_action_and_close`, Ménage de `play_game`) et `engine/effects_v9.py` (`_h_g12c`, `_h_g11c`). Lignes annotées : `core.py:510, 1251, 2372` ; `effects_v9.py:1350, 1416`.
- **Constat :** G12:C peut glisser un Rêve défendu non encore résolu. S'il arrive sur une case que l'Assaut a déjà traversée, sa Clôture n'a pas lieu ce tour-ci. Le Ménage ne libère pas les pions « REVE ». Les Défenseurs, le Tambour et le Duel restent donc bloqués au tour suivant. G11:C peut aussi envoyer un pion sur un Rêve déjà dépassé, et la résolution différée de R3:A sort sans Clôture.
- **Preuve :** 26 parties sur 200 avec G12:C (54 pions bloqués), 28 sur 200 avec R3:A et G12:C, 1 sur 200 avec G11:C. Avec le bot aléatoire : 0 sur 200, d'où le silence du portique.
- **Correctif :** une fonction unique, appelée par la Clôture et par le Ménage, plus le choix d'auteur n° 1.

```python
def liberer_occupants_reve(st: CoreState, r_num: int, *, track: bool = True) -> None:
    rendus = 0
    for s, d_i in st.defenders_on_reve_tile(r_num):
        st.def_loc[s][d_i] = ("MAIN", 0, 0)
        rendus += 1
    st.r_trap_reserve += st.reve_trap_defs[r_num]
    st.essaim_reserve += st.reve_insect_defs[r_num]
    rendus += st.reve_trap_defs[r_num] + st.reve_insect_defs[r_num]
    st.reve_trap_defs[r_num] = st.reve_insect_defs[r_num] = 0
    if st.duel_on_reve == r_num:
        st.duel_on_reve = 0
        rendus += 1
    if st.tambour_reve == r_num:
        st.tambour_reve = 0
        rendus += 1
    _ops(st, rendus, track=track)

# Dans le Ménage, juste avant « if st.duel_pos is not None » :
for rn in tuple(r for r in st.reve_by_col if r > 0):
    if st.defenders_on_reve_tile(rn) or rn in (st.duel_on_reve, st.tambour_reve):
        liberer_occupants_reve(st, rn)
```

#### STAT-01 — Le scanner note la mauvaise fin de partie

- **Où :** `campaigns/scanner_temps_3b.py`, `_run_chunk`. Lignes annotées : `scanner_temps_3b.py:179`.
- **Constat :** le scanner joue avec `continue_after_early_victory=True`, puis lit `go.ratio_arbres`, c'est-à-dire le score du Tour 7. Le bénéfice d'un Éveil ou d'un Sommeil anticipé disparaît. Les pauses et les gestes additionnent aussi les tours joués après la victoire.
- **Preuve :** même fond que le scanner, 320 parties par profil. Le scanner officiel, lancé sur une copie, écrit bien 0,0 pt pour M4:B et −0,2 pt pour G12:C, alors qu'il compte 33 et 39 % de victoires par Sommeil.

| Profil | Écart en jeu réel (ED) | Écart lu par le scanner (T7) | Parties gagnées par Sommeil |
| :--- | :---: | :---: | :---: |
| M4:B Miel des songes profonds | **+2,5 pt** | 0,0 pt | 37 % |
| G12:C Complainte de la lune pâle | **+2,7 pt** | +0,3 pt | 39 % |
| G11:C Volée vers les songes | 0,0 pt | **−1,5 pt** | 27 % |

- **Correctif :**

```python
ed = m.ed_snapshot
t7_pct = 100.0 * go.ratio_arbres
score_pct = 100.0 * float(ed["ratio_arbres"]) if ed is not None else t7_pct
tours = int(ed["tour_fin"]) if ed is not None else go.tour_fin
bga_pt = float(ed["bga_pauses"] if ed is not None else m.bga_pauses) / float(max(1, tours))
ops = float(ed["phys_ops"] if ed is not None else m.phys_ops)
```

#### REF-03 — La certification « 10/10 portes » est périmée

- **Où :** `campaigns/referentiel.py`, `evaluate_10_gates`, et `data/digests_executifs/digest_referentiel_coeur_scelle.json`. Lignes annotées : `referentiel.py:848`.
- **Constat :** le digest a été produit au commit `93ae792` (15 décembre). La Passe 3A (`4e477cc`) a ensuite changé les flèches de Repousse de 20 tuiles sur 30, donc tous les scores. Seul le mode `--fast`, aux seuils élargis, a été relancé depuis.
- **Preuve :** les trois commits rejoués avec la même graine. `93ae792` redonne le digest au centième près. `4e477cc` et `aab32fc` donnent le même résultat entre eux : la dérive vient bien de la Passe 3A, pas de la 3B.

| Porte | Digest versé | Rejoué à `aab32fc` | Seuil |
| :--- | :---: | :---: | :---: |
| 5. Survie Normal Étalon | 58,63 % | **57,95 % (échec)** | 58 à 66 % |
| 9. Échelle B2 < B3 | 58,6 < 58,7 | 58,0 < 59,2 | monotone |
| 10. « Tout en forêt » | −5,27 pt | **−4,59 pt (échec)** | −5 pt ou moins |
| Les 7 autres | vertes | vertes | — |

- **Lecture :** l'échec de la porte 5 tient à 0,05 pt, pour une erreur type réelle de 0,37 pt (STAT-08). Ce n'est pas un problème de jeu, c'est un seuil plus fin que la mesure.
- **Correctif :** rejouer le Référentiel complet, inscrire le SHA du moteur et la version du catalogue dans chaque digest, et faire échouer `verify_lot.py` si le SHA des fichiers `engine/` et `bots/` ne correspond plus. Tester chaque seuil contre la borne de l'intervalle à 95 %, pas contre la moyenne.

#### BOT-01 et BOT-02

Les deux autres constats critiques concernent l'évaluateur des bots. Ils sont traités en 3.1.

### 2.2 Priorité majeure

#### Bogues

**BUG-03 — G5:A × R5:B × G11:A** (`core.py:1043, 1139` ; `effects_v9.py:694`). L'Ara copie R5:B pendant l'Étape 3 et bâtit l'Iguane alors que 2 pions attendent dessus. Avec `clear_frontier_builders=False`, ils ne sont pas rendus, et le nettoyage épargne le perchoir. Résultat : `AssertionError` en mode contrôlé, et symétrie miroir rompue sinon (2 paires sur 18 912, jusqu'à 4,55 pt). Correctif dans `construct_single_slot` :

```python
builders = st.defenders_on_frontier(sl)  # toujours rendre les pions présents
```

Le paramètre `clear_frontier_builders` devient inutile et peut disparaître.

**BUG-04 — Jeton fantôme** (`core.py:2008` ; `effects_v9.py:1000, 1131`). La Clôture différée de R3:A peut déclencher Entraide après la fin de la boucle des machines de la case. G6:B ou G4:A ramènent alors un jeton sur cette case close. Il n'est jamais activé et reste au tour suivant. Correctif dans `run_step4_assaut`, juste avant `if deferred_r3a > 0:` :

```python
st.current_assaut_col = col_c + 1  # case close : plus aucune destination légale ici
```

Avec cette ligne, G4:A étouffe bien le jeton, comme le texte le demande pour « une case déjà résolue ».

**BUG-05 — S'infiltrer en second choix** (`core.py:2077`). Dans `run_accalmie`, un bot dont l'action est devenue illégale peut rechoisir `INFILTRER_SABOTAGE`, mais aucune branche ne l'exécute : 15 actions perdues en 14 parties sur 400. Correctif :

```python
if act == "INFILTRER_SABOTAGE":
    d_i = int(ch[3])
    st.def_loc[s][d_i] = ("SAC", 0, 0)
    st.return_to_bag((saboteur_card_code(s, d_i),))
    if track:
        st.metrics.saboteurs_infiltrated += 1
    _ops(st, 1, track=track)
elif act == "POSER_PIEGE_R":
    ...
```

**BUG-06 — Rebond G3:C vers G8:A** (`effects_v9.py:389, 1196`). Le rebond transmet le bandeau du Boto au lieu de l'événement. Après une Parade avec 2 points de surplus, un Boto posé sur Furtivité reçoit 0 anneau au lieu de 2. Correctif : ajouter `ctx.trigger_code` en fin du tuple `G3C_REBONDIR` dans `_h_g3c`, puis lire `trigger_code=int(opt[7])` dans `apply_tile_option`.

**BUG-08 — « 0 or x »** (`agents.py:815`). `s_gov = obs.cfg.seat_of(gov) or obs.observer_seat` traite le siège 0 comme une absence. Faire tourner la même table, à graine égale, change le résultat de 129 parties sur 788 (jusqu'à 16,7 pt). Après correction : 0 sur 788. Les moyennes des campagnes ne bougent pas, car seules 14 des 394 tables ont M ou R au siège 0, mais l'invariance annoncée est rompue.

```python
siege = obs.cfg.seat_of(gov)
s_gov = obs.observer_seat if siege is None else siege
```

#### Fidélité aux textes

- **FID-01** (`effects_v9.py:848`). Six profils ne font rien quand un rebond les déclenche, alors que l'option reste offerte au joueur. Si l'auteur confirme qu'un rebond peut les activer, retirer `ctx.is_rebound` des gardes de `_h_g1b`, `_h_g8b`, `_h_g10b`, `_h_g12a`, `_h_g14c` et `_h_g15b`. Le pare-feu reste assuré par G3:C, G11:A et R9:A, qui refusent déjà tout second rebond. Sinon, filtrer ces cibles dans `_h_g3c` et `_h_r9a`.
- **FID-02** (`effects_v9.py:1493`). G2:A, G2:B et G14:B parlent d'« une machine qui déclenche ». Sur Entraide il n'y en a pas, et le code laisse choisir n'importe quelle machine de la frontière. Ce choix est raisonnable, mais il n'est écrit nulle part.
- **FID-03** (`effects_v9.py:81, 1584`). En copie par l'Ara, la condition « avec 2 Défenseurs » de R5:B saute : une tuile gratuite par activation. Si l'Ara est sur Entraide, R5:B le réveille, et deux tuiles sortent d'affilée.

#### Mesure et tests

- **TEST-01** (`state.py:1001`). `audit_invariants` ne vérifie rien de propre à la fin de l'Assaut ni au Ménage. C'est ce qui a laissé passer BUG-02 et BUG-04. À ajouter après le Ménage : aucun Défenseur sur un Rêve ; `tambour_reve`, `duel_on_reve` et `boto_track_col` à zéro. Un Piège (G9:B) ou un Insecte (M4:A) posé sur un Rêve déjà clos peut y rester : leur texte le permet. À ajouter après l'Assaut : aucun jeton sur la piste sauf s'il a été étreint ce tour-ci.
- **TEST-04** (`test_71_profiles_v9.py:1745`). Le test « 71 clés couvertes » vérifie que les profils figurent dans le catalogue, pas qu'ils agissent. Alimenter l'ensemble depuis les effets réellement exécutés.
- **REF-01** (`core.py:2152`). Découper `play_game` en six phases reprenables. C'est le préalable aux bifurcations du pilier 3 : `clone()` copie l'état, mais pas la position dans les boucles.
- **REF-02** (`referentiel.py:822`). Les portes 1 et 2 ne peuvent pas échouer : la première écrit `"ok": True` en dur, la seconde lit deux compteurs jamais incrémentés (DEAD-04).
- **REF-04** (`referentiel.py:873`). La porte 9 compare une répétition de B3 à deux répétitions de B2, sans appariement. L'écart certifié (+0,10 pt) porte une erreur d'environ 0,6 pt : la porte a été franchie par chance. Apparié sur 394 parties, l'écart vaut +1,3 ± 0,9 pt.
- **STAT-08** (`referentiel.py:614`). Les 394 tables ne sont que 197 tirages indépendants, puisque les miroirs sont identiques. L'erreur type affichée est 1,41 fois trop petite.
- **STAT-02 à STAT-06, STAT-09.** Traités en 3.6 et 3.7, avec les limites du duel 2×2 et l'appariement des graines.

### 2.3 Priorité mineure

| ID | Où | Constat | Correctif exact |
| :--- | :--- | :--- | :--- |
| BUG-07 | `run_etalon_4_difficultes.py:521` | `explorer.exe` appelé sans garde en fin de `run_etalon_4_difficultes.py` | `if os.name == "nt":` devant l'appel |
| FID-04 | `core.py:255` | R2:B : une machine partie de la même parcelle que l'Altérée la dépasse (Bulldozer 2 → 4) | Tester aussi `st.mach_pos[rm][other_mt] == cur` avant la boucle |
| FID-05 | `core.py:280` | M1:A arrête le recul de R7:A, pas `verb_reculer` | Une seule règle « quitter la parcelle », dans les deux sens |
| FID-06 | `core.py:1837` | L'Insecte de G14:A reste si la machine est Altérée ou piégée | Le consommer dès l'activation, si le texte est confirmé |
| FID-07 | `core.py:1388` | R3:B : Défenseurs renvoyés en main avant d'être déployés quand R3 s'Enracine | Mémoriser `defenders_on_reve_tile` avant le Glissement |
| FID-08 | `core.py:1378` | R1:C ne s'applique pas quand R1 sort sur le Glissement du Tambour | Lire la liste des Rêves actifs avant le Glissement |
| FID-09 | `effects_v9.py:1088` | G5:B : déplacement d'un Piège proposé seulement réserve vide | Reprendre la liste de `list_accalmie_options` |
| FID-10 | `core.py:1324` | R9:C : un Oiseau altère aussi à 2 Défenseurs | Ajouter `tot_occ == 1` à la branche Oiseaux |
| FID-11 | `effects_v9.py:933` | Effets sans refus possible : G3:A, G4:C, G6:A, G6:B, G7:C, G11:C, G12:B, G12:C, R9:B | Décider tuile par tuile si le texte doit dire « vous pouvez » |
| FID-12 | `effects_v9.py:1706` | R10:B s'arrête quand il n'y a plus d'anneau | Continuer à rendre les Insectes, ou lier les deux dans le texte |
| FID-13 | `core.py:876` | Ordre des Gardiens et des Nids d'un même joueur imposé | Le proposer, ou écrire « ordre de la piste » |
| FID-14 | `core.py:1447` | Entraide de Clôture allumée même si R3:A n'a pas agi | Confirmer, sinon conditionner |
| FID-15 | `core.py:1773` | Ordre anneau, Guêpier, Piège, reflet, fosse | L'écrire dans le livret des tuiles |
| STAT-07 | `scanner_temps_3b.py:185` | Pauses : moyenne seule | Publier aussi le 95e centile et les valeurs par format |
| STAT-10 | `core.py:1124` | Ordre de construction et Duel de R3:B non comptés : environ 0,16 pause par tour | `record_pause` sur ces deux choix |
| REF-05 | `referentiel.py:887` | La porte 10 ne teste que « tout en forêt » ; S2 dépasse S0 de 1,36 pt | Ajouter « aucune doctrine à plus de 1 pt au-dessus de S0 » |
| TEST-02 | `test_coeur_scelle.py:227` | `register_tile_effect` dans un test laisse `_HAS_SEUIL_DELTA_FN` à vrai | Sauvegarder et restaurer le registre |
| TEST-03 | `test_71_profiles_v9.py:709` | `or tr_before >= 0` | `assert st4b.total_arbres() == avant - 1` |
| TEST-05 | `test_71_profiles_v9.py:1807` ; `test_coeur_scelle.py:314` | Symétrie sur 1 paire, rotation sur 1 table | 40 tables au hasard, toutes les rotations, catalogues mélangés |
| TEST-06 | `scanner_temps_3b.py:173` | Scanner : 1 partie auditée sur 48, aucun duel | Auditer l'état final de chaque partie |
| TEST-07 | `test_studio_catalog_v9.py:231` | Node.js obligatoire dans un test | `pytest.mark.skipif(shutil.which("node") is None, reason="node absent")` |

### 2.4 Fidélité des 71 profils, tuile par tuile

Lecture : ✓ = conforme au texte ; sinon, l'identifiant de l'écart. Les collisions à plusieurs tuiles sont en 2.8.

| Tuile | Profil A | Profil B | Profil C |
| :--- | :--- | :--- | :--- |
| G1 Le Jaguar | ✓ | FID-01 | — |
| G2 Le Caïman noir | FID-02 | FID-02 | — |
| G3 L'Atèle | ✓ | ✓ | BUG-06 |
| G4 La Harpie féroce | BUG-04 | ✓ | ✓ |
| G5 L'Iguane vert | BUG-03 | FID-09 | — |
| G6 Le Toucan toco | ✓ | BUG-04 | — |
| G7 Le Tapir | ✓ | ✓ | ✓ |
| R3 Le Rêve de la Guerrière | FID-14, BUG-02, BUG-04 | FID-07 | — |
| G8 Le Boto | BUG-06 | FID-01 | — |
| R7 Le Gardien aux Pas Inversés | FID-05 | ✓ | ✓ |
| G9 L'Anaconda vert | ✓ | ✓ | — |
| R4 Le Rêve de l'Activiste | ✓ | ✓ | — |
| G10 La Matamata | FID-15 | FID-01 | — |
| R8 La Mère des Eaux Noires | FID-15 | ✓ | — |
| G11 L'Ara rouge | FID-03, BUG-03 | ✓ | BUG-02 |
| R5 Le Rêve de la Cheffe | ✓ | FID-03, BUG-03 | — |
| G12 L'Ibijau | FID-01 | ✓ | BUG-02 |
| R9 Le Siffleur des Brumes | FID-01 | ✓ | FID-10 |
| R1 Le Rêve du Chamane | ✓ | ✓ | FID-08 |
| R2 L'Aïeule d'Écorce | ✓ | FID-04 | ✓ |
| G13 Le Tamanoir | ✓ | ✓ | — |
| M1 La Termitière-Cathédrale | FID-05 | ✓ | ✓ |
| G14 Le Téju | FID-06 | FID-02 | FID-01 |
| M2 Le Bivouac des Légionnaires | FID-15 | ✓ | — |
| G15 Le Colibri | ✓ | FID-01 | — |
| M3 Le Guêpier des Hautes Cimes | FID-15 | ✓ | — |
| R6 Le Rêve de la Petite Fille | ✓ | ✓ | — |
| M4 La Ruche des Mélipones | ✓ | ✓ | — |
| R10 Le Tisseur de Lucioles | ✓ | FID-12 | — |
| M5 Les Jardins des Coupe-Feuilles | ✓ | ✓ | — |

Bilan : **38 profils sur 71 sont conformes sans réserve.** Les autres ont un écart mineur, un cas limite non écrit, ou participent à l'un des bogues ci-dessus. Aucun effet n'est absent ni branché sur la mauvaise fenêtre.

### 2.5 Code mort et scories

| ID | Emplacement | Quoi | Action |
| :--- | :--- | :--- | :--- |
| DEAD-01 | `core.py`, fin de `play_game` (ligne 2427) | `_ = resolve_tile_choice` après une boucle infinie | Supprimer |
| DEAD-02 | `core.py`, `_resolve_reve_action_and_close` (ligne 1262) | `real_defs_r` | Supprimer les 2 lignes |
| DEAD-03 | `rng.py`, `state.py` (lignes 13 ; 113) | `SRC_TACTICS_SETUP`, `rand_event`, `is_bag_tile_card` | Supprimer |
| DEAD-04 | `state.py`, `CoreMetrics` (ligne 300) | `bga_pre_silence_pauses`, `bga_mid_strike_interrupts` | Alimenter ou retirer, avec la porte 2 |
| DEAD-05 | `state.py` (lignes 514, 1265) | 4 mutateurs de compatibilité ; 6 accesseurs de `PlayerObs` jamais appelés | Supprimer après mise à jour des tests |
| DEAD-06 | `tiles.py` (lignes 45, 65) | `stifled_machine`, `defense_bonus_fn`, `seuil_delta_fn` et leurs boucles | Brancher G3:B et R3:A dessus, ou retirer |
| DEAD-07 | `bots/agents.py` (ligne 74) | `AGENT_KINDS` | En faire la source de `make_agent` |
| DEAD-08 | `bots/agents.py` (lignes 167, 943, 1856, 2105) | `_has_r8a_mirror_trap_obs`, `_is_m2a_fosse_obs`, `_is_m3a_nid_obs`, `_apply_standard_tile_option` et sa branche, branche R6:A au Tour 7 | Supprimer |
| DEAD-09 | `core.py`, `_vider_parcelle` (ligne 741) | 5 blocs défensifs inatteignables | Remplacer par des `assert` |
| DEAD-10 | `referentiel.py`, `run_etalon_4_difficultes.py` (ligne 40) | `bloc`, `group`, `_ = asdict(...)` | Supprimer |
| DEAD-11 | `run_etalon_4_difficultes.py` (ligne 47) | Campagne entière, couverte par le Référentiel | Archiver avec son digest |
| DEAD-12 | `modular_tiles.py` (ligne 367) | Ligne de commande limitée à l'étalon | Accepter un catalogue, ou fondre dans le scanner |
| DEAD-13 | `core.py`, `CoreAgent` (ligne 83) | `choose_gardien_effect` : jamais appelé par le moteur | Retirer du protocole |

Couverture mesurée sur l'ensemble des tests et du fuzzer : 94 % des lignes de `engine/` et `bots/`.

### 2.6 Règles métier dupliquées entre `engine/` et `bots/`

Aujourd'hui, les copies disent la même chose : 0 désaccord sur 14 464 activations. Le risque est pour demain : chaque correctif de fidélité ci-dessus (FID-04, FID-05, FID-06) devra être écrit en trois endroits.

| ID | Où | Règle | Copies |
| :--- | :--- | :--- | :--- |
| FACT-01 | `core.py:233` ; `agents.py:414` | Avancer et Reculer, arrêts M1:A, R4:B, R2:B, Seuil | `verb_avancer`, `_reverse_pas2_r7a`, bloc Seuil de `run_step4_assaut` ; `_landing_raw_pos_ctx` ; `_landing_on_tactic` |
| FACT-02 | `agents.py:104` | Effets continus M1, M2:A, M3:A, R4:B, R2:B, R8:A | Moteur, fonctions `_obs`, `_build_threat_ctx`, `_build_m1b_only_ctx` |
| FACT-03 | `core.py:913` | Quotas de Repousse | `apply_final_repousse`, `choose_accalmie`, `evaluate_post_turn_state` |
| FACT-04 | `core.py:2259` ; `agents.py:3002` | Ordonnanceur de vague | `play_game`, `simulate_turn_to_step5` |
| FACT-05 | `effects_v9.py:247` | Application d'une option | Code en ligne de `core.py`, `apply_tile_option` |
| FACT-06 | `core.py:1595` | Cases d'Éclosion | `run_step4_assaut`, `_handle_etalon`, `_h_m2b`, `_h_m4a`, `_h_m5b` |
| FACT-07 | `referentiel.py:314` ; `scanner_temps_3b.py:232` | CVaR20 et intervalles | `referentiel.py`, `run_etalon_4_difficultes.py`, `scanner_temps_3b.py`, `modular_tiles.py` |
| FACT-08 | `modular_tiles.py:26` ; `build_studio_v9.py:140` | Emplacements de frontières | `CoreConfig`, `modular_tiles.py`, `build_studio_v9.py` |

**Piste commune.** `CoreState` et `PlayerObs` exposent déjà presque les mêmes lectures. Un protocole `LecteurPlateau` et un module `engine/regles.py` de fonctions pures suffisent :

```python
# engine/regles.py — aucune mutation, appelé par le moteur ET par les bots
class LecteurPlateau(Protocol):
    cfg: CoreConfig
    def pos_machine(self, r: int, mt: int) -> int: ...
    def anneaux(self, r: int, mt: int) -> int: ...
    def prochaine(self, r: int, p: int, sens: int) -> int | None: ...
    def nb_defenseurs(self, r: int, p: int) -> int: ...
    def continus(self) -> EffetsContinus: ...          # verrou M1:A, rayons R4:B, R2:B, cases R7:A...

def trajectoire(l: LecteurPlateau, r: int, mt: int, case: int) -> tuple[int, int]:
    """(parcelle d'arrivée, Seuil) ; seule écriture de la règle d'avancée."""

def quotas_repousse(l: LecteurPlateau) -> list[int]: ...
def cases_eclosion(l: LecteurPlateau, r: int, p: int) -> tuple[tuple[int, int], ...]: ...
```

### 2.7 Performance

Mesures sur 2 cœurs, CPython 3.13 et PyPy 7.3.15. Référence : B2 joue 58 parties par seconde et par cœur sur l'étalon, 38 sur catalogues candidats.

| ID | Où | Levier | Gain mesuré | Effort |
| :--- | :--- | :--- | :---: | :---: |
| PERF-01 | `referentiel.py:1116` ; `scanner_temps_3b.py:116` | Ne jouer que l'orientation `DIRECT` : les 23 bras du Référentiel ont un écart miroir de 0,000 | **×2,0** | Faible |
| PERF-02 | `core.py:2267` ; `agents.py:1670` | Remplacer `seat_wave_priority` par un ordre fixe, à force égale (3.7) | ×1,38 CPython, ×1,35 PyPy | Faible |
| PERF-03 | `rng.py:32` ; `agents.py:1112` | Départage sur 62 bits, tiré seulement en cas d'égalité | ×1,06 CPython, ×1,35 PyPy | Faible |
| PERF-02, 03 et caches cumulés | — | — | 58 → 85 parties/s (CPython étalon), 38 → 50 (candidats), 66 → 124 (PyPy étalon) | — |
| PERF-04 | `referentiel.py:1124` | Blocs entrelacés et file unique pour tous les bras | Efficacité 0,79–0,89 → 0,97–1,00 | Faible |
| PERF-05 | `state.py:346` | Ne plus cloner `CoreMetrics` dans les simulations | 3 % au plus | Faible |
| PERF-06 | `agents.py:2515` | `CoreState(cfg, _empty=True)` dans `reconstruct_belief_state` | 1 % au plus (21 µs sur 72 par croyance, 15 croyances par partie) | Faible |
| PERF-07 | `core.py:1751` | Caches de `ordered_seats`, `slot_of_tile`, `is_ray_empty` ; fermeture `_finish_r7a` | ×1,00 à ×1,03 | Faible |
| PERF-08 | `scanner_temps_3b.py:553` | Un seul `Pool` long par campagne sous PyPy | Évite 3 000 parties de chauffe par processus | Faible |

Trois idées reçues que les mesures écartent :

- **`CoreState.clone()` n'est pas le goulot.** Il pèse 1,4 à 2,6 % du temps. Le vrai coût est d'évaluer deux fois chaque pose.
- **PyPy apporte peu en l'état** : 15 à 35 % de mieux que CPython après 3 000 parties de chauffe, car le code fabrique beaucoup d'entiers longs et de petites fonctions. Une fois PERF-02 et PERF-03 faits, l'écart se creuse (124 contre 85 parties/s).
- **Ajouter des cœurs rapporte moins que retirer les miroirs.**

Budget type après le palier B : un tir de scanner à 10 répétitions (environ 100 000 parties sans miroirs) tient en 3 à 5 minutes sur 8 cœurs.

### 2.8 Angles morts des tests et du fuzzer

Le fuzzer multi-profils joue 220 parties. Elles mettent en présence 96 % des 2 433 paires de profils possibles, mais seulement 74 % sont actives en même temps, et 22 % agissent dans le même tour. Pour les triplets : 14,5 % de co-activité. Quatorze profils y produisent moins de 5 effets matériels : G1:B, G2:B, G7:A, G7:C, G8:A, G8:B, R7:A, R7:B, G10:B, R8:A, R9:A, R2:B, G13:B, G14:C. Le bot aléatoire, qui joue la moitié des parties, ne bâtit que 2,8 tuiles par partie.

Collisions qui passent aujourd'hui à travers `tests/` et `verify_lot.py` :

| Collision | Effet | Constat |
| :--- | :--- | :--- |
| G12:C × tout Rêve défendu | Pions, Tambour et Duel bloqués | BUG-02 |
| R3:A × G12:C | Idem, par la Clôture différée | BUG-02 |
| G11:C × Rêve déjà dépassé | Pion envoyé sur un Rêve qui ne sera plus résolu | BUG-02 |
| G5:A × R5:B × G11:A | 2 pions au perchoir, exception | BUG-03 |
| R3:A × G6:B ou G4:A sur Entraide | Jeton fantôme | BUG-04 |
| G3:C × G8:A | Anneaux perdus | BUG-06 |
| G3:C ou R9:A × G1:B, G8:B, G10:B, G12:A, G14:C, G15:B | Option sans effet | FID-01 |
| R3:A × G9:A | Entraide sans action | FID-14 |
| R1:C × Tambour sur R1 ; R3:B × Tambour | Résonance ou déploiement perdus | FID-08, FID-07 |
| M1:A × R7:A ; R2:B × deux machines sur une parcelle | Deux lectures de la même règle | FID-05, FID-04 |

**Le fuzzer qu'il faut.** 2 000 parties, catalogues tirés uniformément, bot « attentif pour la pose, aléatoire pour les effets » (il bâtit 8 à 10 tuiles et explore toutes les options), invariants de fin d'Assaut et de Ménage. Essayé au commit audité, il tourne en 28 secondes sur 2 cœurs et trouve BUG-02 dans 22 parties et BUG-04 dans 2, là où le portique est vert. Sur la copie corrigée, il ne trouve plus rien. BUG-03 est trop rare pour lui (2 paires de tables sur 18 912) : il lui faut un test dédié. Découpage conseillé : 300 parties dans `verify_lot.py`, 2 000 dans une tâche nocturne.

### 2.9 Information cachée

Aucune fuite trouvée. Pour 11 514 décisions de B2 et 612 de B3, j'ai redistribué au hasard toutes les informations que le joueur ne doit pas voir (ordre du sac, cartes et dés des autres, nature des palets), puis rejoué la décision : elle n'a jamais changé. Les croyances reconstruites passent toujours `audit_invariants`.

Deux réserves de robustesse. `PlayerObs._st` donne accès à l'état complet par simple convention de nommage : aucun bot ne s'en sert, mais rien ne l'empêche. Et ce test n'existe pas dans le dépôt. Il tient en 40 lignes et mérite d'y entrer, car il protège toute évolution future des bots.


---

## 3. Volet 2 — Joueurs simulés et référentiel « Expérience Joueur »

### 3.1 Où les bots lisent mal, étage par étage

#### La racine : un évaluateur mal étalonné (BOT-01, BOT-02)

Lignes annotées : `agents.py:2778` et `agents.py:2844, 2893`.

`evaluate_post_turn_state` donne une valeur à chaque pièce du plateau. Je l'ai comparée à la valeur réelle : on prend l'état d'une partie en fin de tour, on modifie une seule chose, et on joue la suite 4 fois avec les mêmes tirages dans les deux mondes. Valeurs en arbres, sur fond étalon.

| Modification de l'état | Annoncé | Mesuré | Cas |
| :--- | :---: | :---: | :---: |
| Retirer un Gardien actif | −2,15 | **−0,45 ± 0,06** | 809 |
| L'Enraciner sans rien payer | −1,89 | **+0,19 ± 0,06** | 809 |
| Retirer un Nid actif | −1,04 | **−0,40 ± 0,07** | 557 |
| L'Enraciner sans rien payer | −0,78 | **+0,03 ± 0,05** | 557 |
| Retirer un Rêve en case 1 / 4 / 6 | −3,21 / −2,08 / −1,23 | **−0,61 / −0,82 / −0,77** | 142 / 247 / 339 |
| Glisser un Rêve d'une case | +0,45 | **−0,02 ± 0,09** | 794 |
| Rendre le Patron au sac | 0,00 | **+0,43 ± 0,11** | 313 |
| Coucher un Arbre en Souche | −0,58 | **−0,27 ± 0,03** | 880 |
| Avancer une machine d'une parcelle | −0,44 | **−0,16 ± 0,05** | 834 |
| Altérer une machine libre | +0,72 | +0,69 ± 0,06 | 716 |
| Poser un Piège sous une machine | +0,78 | +0,65 ± 0,06 | 596 |

Altérations et Pièges sont bien calés. Les tuiles en jeu ne le sont pas : le bot croit qu'un Gardien actif vaut deux arbres, alors qu'il en vaut un demi. Tout effet qui retire une tuile de la piste lui paraît donc ruineux.

Le même défaut touche les bonus propres aux profils :

| Actif de profil | Annoncé | Mesuré |
| :--- | :---: | :---: |
| G1:B glissé dans le sac | −1,65 | **+1,44 ± 0,17** |
| G8:B glissé dans le sac | −1,73 | **+1,32 ± 0,16** |
| G14:C couvé sous un Nid | −1,93 | **+0,16 ± 0,10** |
| G10:B posé au cœur | −1,20 | **+0,04 ± 0,19** |
| G2:A, jeton prisonnier | +1,85 | **+0,06 ± 0,17** |
| R1:B, figurine captive | +2,08 | **+0,13 ± 0,04** |
| G1:A, Duel armé | +1,05 | **+0,19 ± 0,13** |
| G10:A, anneau au sol | +0,92 | **+0,16 ± 0,14** |
| G13:B, Nid éventré (réserve de 2 Insectes ou plus) | −1,08 | −0,58 ± 0,21 |

Correctif, en arbres, avec `rem_t = 7 - st.tour` :

```python
# evaluate_post_turn_state : trois termes à remplacer
val += act_g_with_eff * (0.30 + 0.05 * rem_t) * tree_pct      # au lieu de 0.48 * rem_t + 0.65
val += act_nids * (0.25 + 0.06 * rem_t) * tree_pct            # au lieu de 0.55 * min(rem_t, reserve) + 0.55
val += (0.60 + 0.06 * rem_t) * tree_pct                       # par Rêve, au lieu de 0.45 * (6 - ci) + 0.25 * rem_t

# un terme à ajouter
if st.patron_ray is not None:
    val -= 0.43 * tree_pct

# bloc extra_v9 : constantes à recaler
#   tile_in_bag_cycle 0.75 -> 1.85      caiman_prisoner_by_slot 1.85 -> 0.10
#   captive_by_slot   1.65 -> 0.85      duel_guard_slot         1.05 -> 0.20
#   ground_alt        0.92 -> 0.16      teju_under_nid          0.50 -> 0.60
#   matamata_pos      0.65 * min(rem_t, 3) -> 0.50
```

Ce recalage seul rapporte +1,2 ± 0,4 pt sur catalogues candidats, en parties entières et sur des graines neuves. **Sa limite :** il ne compte pas les 2 poses nécessaires pour rebâtir une tuile Démontée. G13:B est alors joué dans 89 % des parties et perd 3,2 pt. Le palier A doit donc ajouter un coût de reconstruction.

#### Étage 1 — Construire

- **La valeur d'une tuile ignore son texte (BOT-04, `agents.py:1252`).** Les profils d'une même tuile sont bâtis exactement au même tour. Les tuiles tardives paraissent neutres parce qu'elles n'ont pas le temps d'agir. En les bâtissant en priorité, R1:C passe de +1,7 à +3,7 pt, R1:B de +0,2 à +1,7, R1:A de +0,2 à +1,3, R3:B de +0,8 à +1,9, R10:B de +1,0 à +1,9 et M2:A de +0,1 à +1,0.
- **Les tables à 3 joueurs sont freinées (BOT-06, `agents.py:1297`).** Une seule frontière peut s'ouvrir par vague, aucune en seconde vague. Sans ces gardes : 4,9 tuiles au lieu de 3,5 aux Tours 1 à 3, score +0,5 ± 0,8 pt.
- **Le bandeau est choisi à l'envers (BOT-05, `agents.py:822`).** Le bot prévoit 1,99 activation sur Parade, 1,96 sur Furtivité, 1,72 sur Entraide. La réalité mesurée par tour et par Gardien est 0,37, 0,43 et 1,10. À bandeau imposé, Entraide bat l'autre option de +0,7 ± 0,3 pt sur l'étalon et de +0,3 ± 0,3 pt avec les profils candidats. Une simple prime de 1 à Entraide rapporte +0,65 ± 0,54 pt en partie entière.
- **Les Nids fuient les machines (BOT-07, `agents.py:1791`).** Le score retire 0,9 fois le danger de la parcelle. Or un Nid défend autour de lui : il doit être dans le passage. Viser la parcelle menacée rapporte +0,7 ± 0,2 pt en moyenne sur les 5 Nids étalons, pour une seule tuile changée, et +1,4 ± 0,3 pt pour M3:A. Pour M1 (A, B, C) et M3:B, compter aussi les machines des rayons voisins fait un peu mieux : de +0,7 à +1,4 pt.

```python
# choose_nid_parcel
near = sum(1.0 for mt in (MACHINE_ABATTEUSE, MACHINE_BULLDOZER)
           if not obs.mach_state(r, mt)[1] and 0 <= p - obs.mach_state(r, mt)[0] <= 1)
sc = 0.4 * vital + 0.9 * risk + 1.2 * near + (0.6 if p == dr else 0.0) + self._p_bonus(...)
```

#### Étage 2 — Enraciner

Le réflexe d'horloge existe bien (BOT-03, `agents.py:2149, 2206`). À chaque fois qu'un Enracinement était possible, j'ai joué les deux mondes 8 fois chacun : Enraciner maintenant, ou garder le pouvoir un tour de plus, le bot reprenant ensuite la main (2 818 décisions) :

| Tour | Les bots Enracinent | Écart moyen (maintenant − garder) | Part des plateaux où le meilleur choix s'inverse | Valeur de bien lire le plateau |
| :---: | :---: | :---: | :---: | :---: |
| T3, profils candidats | 4 % | −0,32 pt | 39 % | 0,32 pt |
| T4, profils candidats | 93 % | −0,14 pt | 44 % | 0,31 pt |
| T5, profils candidats | 96 % | −0,09 pt | 47 % | 0,37 pt |
| T6, profils candidats | 94 % | +0,07 pt | 47 % | 0,39 pt |
| T4 à T6, étalon | 99 à 100 % | +0,09 à +0,15 pt | 38 à 42 % | 0,07 à 0,22 pt |

Trois enseignements :

1. **Le réflexe ne coûte presque rien en score, mais il efface un vrai choix.** Avec les profils candidats, garder et Enraciner se valent en moyenne, et le plateau décide. Le bot, lui, répond toujours la même chose.
2. **Le seul cas tranché est le dernier Gardien avant l'Éveil, témoin debout : +2,4 ± 1,7 pt pour Enraciner** (13 cas). Le bot le voit toujours.
3. **Trois profils gagnent à être gardés :** G10:A (+0,7 ± 0,6 pt), G14:C (+0,7 ± 0,3) et G7:A (+0,5 ± 0,3). Pour G1:A, G2:A et M3:A, la tendance est la même (+0,4 pt) mais reste dans le bruit.

Correctif : remplacer les paliers par tour par une comparaison de valeurs.

```python
# valeurs en arbres ; constantes de départ, à caler par bifurcation
fleches = min(q_o, rem_o) + min(q_v, rem_v)              # flèches réellement utiles : déjà codé pour ENRACINER_T7
garder = VALEUR_ACTIVE.get(eff_g, 0.30 + 0.05 * rem_t)   # table par profil ; ce que l'on perd en l'Enracinant
eveil = 1.3 if dernier_gardien_avant_eveil and not obs.temoin_eveil_couche else 0.0
sc = 2.6 + 3.0 * (fleches + eveil - garder)              # 2,6 : l'action concurrente la plus courante (s'infiltrer)
```

#### Étage 3 — Agir avec la tuile

- **Une seule croyance, et des égalités au hasard (BOT-09, `agents.py:1846`).** Pour 14 profils, au moins 90 % des décisions ont deux options notées exactement pareil ; un bruit de 10⁻⁷ tranche.
- **Les effets à deux étages sont évalués à l'aveugle (BOT-08, `agents.py:1041`).** Copier (G11:A), rebondir (G3:C), siffler (R9:A), se souvenir (R2:A) ou bâtir (R5:B) : le sous-agent prend toujours la première option proposée.
- **Les Glissements longs ne sont pas vus (BOT-10, `agents.py:1409`).** Une sortie gagnante par R8:B, R2:C, R10:A ou M5:B peut passer inaperçue.
- **Les effets de fin de partie ne pèsent qu'une fois acquis.** R6:A n'est compté que si R6 est déjà en Repousse ; R6:B demande un pion en forêt à la fin du Tour 7, que personne ne prévoit.

#### Sept biais plus étroits

| ID | Où | Biais | Correctif |
| :--- | :--- | :--- | :--- |
| BOT-11 | `agents.py:1386` | R5:A attire les pions par une prime fixe de 1,65, pour un Rêve qui n'Étouffe pas | Compter le Glissement réel apporté par chaque pion, sans prime |
| BOT-12 | `agents.py:1236` | G5:A vaut 3,85 même si l'Iguane n'a aucune chance de s'activer | Probabilité d'activation du bandeau × gain d'une parcelle défendue |
| BOT-13 | `agents.py:2065` | La sanction du Patron ignore ce que porte le Gardien (Souches de G7:A, jeton de G2:A, Duel de G1:A) | Différence de `evaluate_post_turn_state` avant et après le Démontage |
| BOT-14 | `agents.py:802` | Valeur unique pour tous les Gardiens actifs | Table par `effect_kind`, calée par bifurcation |
| BOT-15 | `agents.py:2008` | L'Éclosion punit toujours l'empilement, même pour M2:A et M1:C | Lever la pénalité pour ces deux textes, après BOT-07 |
| BOT-16 | `agents.py:1894` | Le dé écarté par G4:A n'entre pas dans le choix du dé gardé | Ajouter sa valeur quand G4:A est actif |
| BOT-17 | `agents.py:3068` | B3 compare 2 candidats sur 2 croyances, avec l'évaluateur faussé | Recaler d'abord, élargir à 4 candidats et 4 croyances ensuite |

#### Contre-épreuve par un oracle

J'ai aussi remplacé le choix du bot par un **oracle** qui essaie chaque option dans 5 à 8 futurs, sans voir les informations cachées du tour suivant. Sur les 46 profils à choix, les gains nets significatifs sont : G8:B +2,9 ± 0,8 pt ; G1:B +2,7 ± 0,7 ; G12:C +1,5 ± 0,6 ; M5:B +1,3 ± 0,8 ; M2:B +1,1 ± 0,5 ; G4:C +0,6 ± 0,4 ; G4:A +0,6 ± 0,4 ; G7:B +0,5 ± 0,4 ; R10:A +0,5 ± 0,4. Ailleurs, le gain reste sous 0,6 pt. Ces intervalles ne sont pas corrigés pour 46 comparaisons : les quatre derniers gains, sous 0,7 pt, restent à confirmer.

### 3.2 Liste nominative des 71 profils

Les deux colonnes de score comparent le profil à l'étalon, en jeu réel (ED), sur les 64 paires de tables où la tuile est présente et 5 répétitions. « Recalés » désigne les bots de la section 1.2.

Colonne « Choix » : la classe du choix interne (3.5) suivie de sa valeur de lecture du plateau, en points. « Auto, x % » signale un effet automatique ; x est la part des poses de l'Étape 2 que le texte fait changer (3.4).

Statuts : **sous-exploité** (le bot s'en sert trop peu ou mal son texte) ; **sur-exploité** ; **mal arbitré** (il s'en sert, mais choisit mal la cible, le bandeau ou le moment) ; **mal mesuré** (le bot n'est pas en cause, mais le fond, la date de construction ou l'horizon du scanner masquent l'effet) ; **refus légitime** (il refuse, et il a raison) ; **sain**.

| Profil | Nature | Écart, bots actuels | Écart, bots recalés | Choix | Statut | Ce que le bot lit mal | Correctif |
| :--- | :---: | :---: | :---: | :---: | :---: | :--- | :--- |
| **G1:A** Dette de sang | Brique | +0,3 ± 0,5 | +0,7 ± 0,6 | Nul, 0,03 | Mal arbitré | Arme le Duel à chaque fois, au prix du combat direct ; valeur annoncée 1,05 arbre, mesurée 0,19 | BOT-02 : 1,05 → 0,20 ; comparer au Duel gardé en main |
| **G1:B** Rôdeur invisible dans les fourrés | Twist | −0,2 ± 0,5 | +3,0 ± 0,7 | Trivial, 0,01 | Sous-exploité | Refusé 99,6 % du temps : quitter la piste est noté −1,65 arbre, la vraie valeur est +1,44 | BOT-01 et BOT-02 : `tile_in_bag_cycle` 0,75 → 1,85 |
| **G2:A** La Mâchoire des eaux noires | Twist | −0,1 ± 0,5 | +0,6 ± 0,5 | Auto, 0 % | Mal arbitré | Jeton prisonnier noté 1,85 arbre, mesuré 0,06 : fausse aussi les copies par G11:A et R9:A | BOT-02 : 1,85 → 0,10 |
| **G2:B** Traîné jusqu'à l'antre | Brique | −0,2 ± 0,3 | +0,1 ± 0,4 | Auto, 0 % | Sous-exploité | Aucun bot ne pose de Piège derrière une machine : l'effet n'a presque jamais de cible | Dans `_next_turn_trap_value`, créditer un Piège côté bordure quand G2:B est actif |
| **G3:A** De cime en cime | Brique | −1,0 ± 0,5 | −0,6 ± 0,7 | Nuance, 0,16 | Mal arbitré | Parade dans 100 % des cas : le Défenseur voltige après le combat. 90 % d'options à égalité | BOT-05 (Entraide, avant l'Assaut) et BOT-09 |
| **G3:B** Les Longs Bras | Brique | −0,6 ± 0,5 | −0,2 ± 0,6 | Nuance, 0,16 | Mal arbitré | 98 % d'égalités : la parcelle du pont est tirée au hasard, et le Duel est mobilisé sans refus possible | Noter le pont par la menace des deux parcelles ; BOT-05 |
| **G3:C** Cri d'alerte de la canopée | Twist | 0,0 ± 0,5 | 0,0 ± 0,7 | Nul, 0,13 | Mal arbitré | Cible évaluée sur la première option du sous-agent ; rebond fautif vers G8:A | BOT-08, BUG-06, FID-01 |
| **G4:A** La Serre du second dé | Brique | +0,1 ± 0,4 | +0,4 ± 0,3 | Dilemme, 0,28 | Mal arbitré | Le dé écarté n'entre pas dans le choix des Oiseaux ; 53 % de refus | BOT-16 ; gain d'un choix éclairé : +0,6 ± 0,4 pt |
| **G4:B** Serres des grands arbres | Brique | +0,3 ± 0,5 | +1,2 ± 0,4 | Dilemme, 0,41 | Mal arbitré | Coucher un Arbre est noté −0,58 arbre au lieu de −0,27 ; arbre choisi au hasard (94 % d'égalités) ; toujours vide à l'Étape 3 | BOT-01 (Souche 0,14 → 0,45) ; préférer Parade |
| **G4:C** Le Piqué | Brique | +0,1 ± 0,6 | +0,3 ± 0,3 | Nuance, 0,16 | Mal arbitré | Parcelle d'atterrissage tirée au hasard (92 % d'égalités) | Réutiliser `_score_forest` ; gain +0,6 ± 0,4 pt |
| **G5:A** Le Perchoir | Twist | −1,2 ± 0,6 | −0,9 ± 0,6 | Nuance, 0,30 | Sur-exploité | Perchoir noté 3,85 quoi qu'il arrive : un pion immobilisé pour un plongeon incertain | BOT-12 : probabilité d'activation × gain d'une parcelle |
| **G5:B** Le Guetteur plonge, le Piège reste | Brique | +0,7 ± 0,4 | +0,3 ± 0,5 | Dilemme, 0,37 | Sain | 60 % d'égalités, mais le choix reste bon (+0,2 ± 0,5 pt avec un oracle) | FID-09 ; BOT-09 |
| **G6:A** La Menace annoncée | Twist | −0,2 ± 0,6 | 0,0 ± 0,6 | Nuance, 0,14 | Mal arbitré | 100 % d'égalités : le joueur ciblé et le palet annoncé ne sont pas lus | BOT-02 : valeur du palet annoncé, puis adaptation de la pose |
| **G6:B** Le Cri qui détourne | Brique | +2,3 ± 0,6 | +3,5 ± 0,7 | Dilemme, 0,38 | Sain | Bien utilisé ; profite aussi du recalage | BUG-04 (jeton renvoyé sur une case close) |
| **G7:A** Le Jardinier des cendres | Brique | −0,5 ± 0,4 | −1,3 ± 0,6 | Auto, 0 % | Sous-exploité | Enraciné à 100 % dès T4 alors que le garder vaut +0,5 ± 0,3 pt ; Souches à l'abri ignorées par la sanction du Patron | BOT-03 et BOT-13 |
| **G7:B** Couché sur la souche | Twist | −1,0 ± 0,4 | −1,4 ± 0,6 | Nuance, 0,22 | Sur-exploité | Pion couché puis gardé 306 fois sur 306 ; le relever toujours rapporte +0,5 ± 0,3 pt | BOT-02 : `SOUCHE_TAPIR` +0,35 → −0,20 hors menace de Coupe rase |
| **G7:C** Le Sentier des Rêves | Brique | +0,1 ± 0,6 | +0,6 ± 0,7 | Dilemme, 0,35 | Mal arbitré | Glissement noté +0,45 arbre, mesuré 0,00 ; 81 % d'activations sans cible | BOT-01 ; ne compter que les Glissements qui rapprochent un Sommeil |
| **R3:A** Elle fait face | Twist | −1,7 ± 0,5 | −1,5 ± 0,5 | Auto, 4 % | Sur-exploité | Attire des pions (2,6 + 1,15 × menace) sur un Rêve qui n'Étouffe jamais | Comparer la défense ajoutée à l'Étouffement perdu ; BUG-02, BUG-04 |
| **R3:B** La Charge après le songe | Brique | +0,7 ± 0,5 | +1,2 ± 0,6 | Nul, 0,02 | Mal mesuré | Bâti à T3,7 (+0,8 → +1,9 pt s'il est bâti plus tôt). La parcelle de déploiement ne change rien au score | BOT-04, FID-07 ; envisager un déploiement automatique |
| **G8:A** La Force en trop | Brique | −0,1 ± 0,4 | +0,2 ± 0,3 | Auto, 0 % | Sous-exploité | Les bots posent comme si le texte n'existait pas : un pion en surplus vaut 0,12 pour eux | Dans `_score_forest`, +0,7 arbre par point de surplus sur ses 2 rayons ; BUG-06 |
| **G8:B** Le Faux Jeton | Twist | −0,6 ± 0,4 | +2,7 ± 0,7 | Trivial, 0,01 | Sous-exploité | Refusé 98,5 % du temps, comme G1:B (−1,73 annoncé, +1,32 mesuré) | BOT-01 et BOT-02 |
| **R7:A** La Forêt à l'envers | Twist | −0,2 ± 0,3 | −0,1 ± 0,3 | Auto, 13 % | Mal mesuré | Bâti à T5,55 : effet visible dans 19 % des parties seulement | BOT-04 : valeur d'un Rêve continu × tours restants |
| **R7:B** Les Colliers d'empreintes | Brique | −0,1 ± 0,2 | −0,2 ± 0,3 | Auto, < 1 % | Mal mesuré | Bâti à T5,55 ; sa valeur dépend des machines Altérées, jamais comptées | BOT-04 ; noter le nombre de machines Altérées |
| **R7:C** Sillage des machines envoûtées | Brique | 0,0 ± 0,2 | 0,0 ± 0,2 | Auto, < 1 % | Mal mesuré | Bâti à T5,55 ; demande 2 Défenseurs et un jeton sur sa case | BOT-04 et BOT-10 |
| **G9:A** L'Étreinte lente | Twist | +1,8 ± 0,8 | +2,8 ± 0,8 | Dilemme, 0,31 | Mal arbitré | Furtivité dans 81 % des cas, alors qu'Entraide vaut +1,0 à +2,0 pt de mieux | BOT-05 |
| **G9:B** Le Serpent sous le songe | Brique | +0,3 ± 0,7 | +0,5 ± 0,7 | Dilemme, 0,50 | Mal arbitré | Le choix compte, mais le bot ne bat pas le hasard : 97 % d'égalités, un refus sur deux, mauvais bandeau | BOT-05 ; noter la place prise sur le Rêve comme un Défenseur |
| **R4:A** L'Alerte publique | Twist | +3,1 ± 1,0 | +2,7 ± 0,7 | Auto, 1 % | Sain | Bien joué, et très fort : +3,1 pt. Son avance sur R4:B tombe de 5,3 à 1,9 pt en écosystème complet | Rien côté bots ; à surveiller à l'équilibrage |
| **R4:B** La Chaîne humaine | Brique | −0,6 ± 0,8 | −0,3 ± 0,7 | Auto, 4 % | Mal arbitré | Un pion posé en barrage n'est pas crédité : la machine s'arrête avant lui | Recalculer l'arrêt avec le pion posé. Un premier essai ne rapporte rien (−0,2 ± 0,3 pt) |
| **G10:A** L'Anneau sous les feuilles | Brique | +5,4 ± 1,0 | +5,2 ± 0,8 | Dilemme, 0,50 | Sain | Bien joué, hors gabarit : +5,5 pt | Rien côté bots ; à affaiblir ou à verrouiller en connaissance de cause |
| **G10:B** Un tas de feuilles mortes | Twist | −0,2 ± 0,5 | −0,3 ± 0,6 | Nuance, 0,23 | Refus légitime | Refusé 95 % du temps, à raison : même bien noté, il rapporte 0,0 ± 0,2 pt | Renforcer le texte plutôt que le bot ; FID-01 |
| **R8:A** Le Reflet des Pièges | Brique | 0,0 ± 0,4 | 0,0 ± 0,5 | Auto, 1 % | Mal mesuré | Bâti à T4,4 ; aucun bot ne pose un Piège pour son reflet | Compter la parcelle miroir dans `_next_turn_trap_value` ; BOT-04 |
| **R8:B** Somnolence des eaux stagnantes | Brique | +0,2 ± 0,4 | −0,1 ± 0,5 | Nuance, 0,22 | Mal arbitré | Compte 1 case de Glissement au lieu de 2 et ne lit pas le danger du Patron déplacé | BOT-10 et terme Patron de BOT-02 |
| **G11:A** Voix aux cent visages | Twist | +0,3 ± 0,4 | −0,2 ± 0,3 | Nul, 0,00 | Mal mesuré | Muet sur fond étalon, où il ne copie que des étalons ; en écosystème complet, 1,9 pt au-dessus de la moyenne de l'Ara | STAT-09 ; BOT-08 ; trancher FID-03 |
| **G11:B** La Voix du Patron | Twist | +0,1 ± 0,7 | +0,2 ± 0,6 | Dilemme, 0,50 | Mal arbitré | 90 % d'égalités : la place du Patron n'a aucune valeur pour l'évaluateur | BOT-02 : terme Patron (0,43 arbre) |
| **G11:C** Volée vers les songes | Brique | 0,0 ± 0,8 | −0,2 ± 0,6 | Nuance, 0,31 | Mal arbitré | Déplacement forcé, parfois vers un Rêve déjà dépassé ; perd 1,5 pt à T7 mais 0,0 en jeu réel (Sommeil 27 %) | BUG-02 ; STAT-01 ; texte « vous pouvez » |
| **R5:A** Le Grand Conseil | Twist | −3,6 ± 0,8 | −4,2 ± 0,7 | Auto, 35 % | Sur-exploité | Prime fixe de 1,65 par pion, pour un Rêve qui n'Étouffe pas : −3,6 pt, −5,8 s'il est bâti plus tôt | BOT-11 ; texte à renforcer |
| **R5:B** Elle voit toutes les frontières | Brique | +1,1 ± 0,6 | +0,8 ± 0,6 | Nul, 0,00 | Mal mesuré | Tuile bâtie avec les choix par défaut du sous-agent ; +1,1 → +1,8 pt s'il est bâti plus tôt | BOT-08 et BOT-04 |
| **G12:A** Un seul cri dans la nuit | Brique | +5,6 ± 1,0 | +4,7 ± 0,9 | Dilemme, 0,44 | Sain | Bien joué, hors gabarit : +5,6 pt | Rien côté bots ; FID-01 ; à surveiller à l'équilibrage |
| **G12:B** L'Œil entrouvert | Twist | −0,7 ± 0,6 | −0,5 ± 0,6 | Nuance, 0,15 | Mal arbitré | Enraciné dès T3 par une règle fixe (4,9), même posé sur Entraide, bandeau qu'il perd alors | N'Enraciner tôt que s'il est sur Furtivité |
| **G12:C** Complainte de la lune pâle | Brique | +2,7 ± 1,0 | +1,8 ± 0,9 | Dilemme, 0,51 | Mal arbitré | Choisit le Rêve sans lire le Sommeil ; un meilleur choix vaut +1,5 ± 0,6 pt ; pions bloqués ; invisible à T7 | BOT-01, BUG-02, STAT-01 |
| **R9:A** Il siffle, un Gardien répond | Brique | 0,0 ± 0,2 | +0,1 ± 0,2 | Nul, 0,13 | Mal mesuré | Bâti à T6,14 : 0,6 activation par partie ; cible évaluée sur la première option | BOT-04, BOT-08, FID-01 |
| **R9:B** Chassé-croisé | Twist | 0,0 ± 0,2 | +0,1 ± 0,2 | Nuance, 0,12 | Mal mesuré | Bâti à T6,14 ; échange parfois forcé contre l'intérêt de la table | BOT-04 ; texte « vous pouvez » |
| **R9:C** Brume des hautes branches | Brique | −0,1 ± 0,2 | 0,0 ± 0,2 | Auto, 3 % | Mal mesuré | Bâti à T6,14 : presque jamais en jeu | BOT-04 |
| **R1:A** La Transe | Twist | −0,1 ± 0,4 | +0,3 ± 0,3 | Auto, 2 % | Mal mesuré | Bâti à T4,65 (+0,2 → +1,3 pt s'il est bâti plus tôt) | BOT-04 ; noter les Rêves actifs que la Transe fera glisser |
| **R1:B** L'Esprit emporté | Twist | +0,1 ± 0,4 | +0,4 ± 0,3 | Nul, 0,04 | Mal arbitré | Captive notée 2,08 arbres, mesurée 0,13 ; bâti tard (+0,2 → +1,7 pt plus tôt) | BOT-02 : 1,65 → 0,85 ; BOT-04 |
| **R1:C** Résonance des trois anneaux | Brique | +1,9 ± 0,5 | +2,1 ± 0,5 | Dilemme, 0,48 | Mal mesuré | Le meilleur profil de R1 est sous-estimé : +1,9 pt à T4,65, +3,7 pt s'il est bâti plus tôt | BOT-04 ; FID-08 |
| **R2:A** La Mémoire des songes | Twist | +0,1 ± 0,4 | +0,3 ± 0,4 | Nul, 0,00 | Mal mesuré | Muet sur fond étalon, où il ne mémorise que des étalons ; le Rêve est donc tiré au hasard (100 % d'égalités) | STAT-09 ; BOT-02 (terme mémoire) ; BOT-08 |
| **R2:B** Les Carcasses envoûtées | Brique | +0,1 ± 0,5 | +0,4 ± 0,4 | Auto, 1 % | Sous-exploité | Altérer une machine pour barrer l'autre n'est jamais crédité en fin de tour | Dans `evaluate_post_turn_state`, bonus par couple Altérée devant libre ; FID-04 |
| **R2:C** Double écho du Tambour | Brique | −0,2 ± 0,4 | 0,0 ± 0,3 | Auto, < 1 % | Sous-exploité | Le Tambour compte 1 case au lieu de 2, sans saut | BOT-10 |
| **G13:A** Un coup de langue | Brique | −0,2 ± 0,5 | −0,5 ± 0,7 | Nuance, 0,20 | Mal arbitré | Parade dans 100 % des cas ; 61 % d'égalités sur les Insectes à avaler | BOT-05 et BOT-09 |
| **G13:B** Éventrer le Nid | Twist | −1,4 ± 0,5 | −3,2 ± 0,8 | Trivial, 0,06 | Refus légitime | Refusé 98,6 % du temps, à raison : un Nid éventré coûte 0,6 arbre. Recalé sans précaution, le bot l'utilise et perd 3,2 pt | Coût de reconstruction dans BOT-01 ; texte à renforcer |
| **M1:A** Le Verrou d'argile | Brique | −0,4 ± 0,3 | −0,3 ± 0,6 | Auto, 5 % | Mal arbitré | Nid posé loin des machines qu'il doit arrêter : +0,9 ± 0,3 pt bien placé ; Enraciné dès réserve vide | BOT-07 et BOT-03 |
| **M1:B** La Tour de guet | Twist | 0,0 ± 0,4 | +0,3 ± 0,5 | Auto, 5 % | Mal arbitré | Même erreur, la plus coûteuse des trois : +1,4 ± 0,3 pt bien placé | BOT-07 et BOT-03 |
| **M1:C** Rempart d'argile rouge | Brique | −0,3 ± 0,4 | −0,7 ± 0,5 | Auto, 0 % | Mal arbitré | Même erreur : +0,7 ± 0,3 pt bien placé ; la pose ignore le texte | BOT-07 et BOT-03 |
| **G14:A** Fouisseur de galeries | Brique | +0,4 ± 0,6 | 0,0 ± 0,6 | Nuance, 0,19 | Mal arbitré | 85 % d'égalités : case choisie au hasard ; jeton noté 0,45 partout | Valeur = probabilité qu'une machine s'active sur la case × Percée évitée |
| **G14:B** Nidification dans les terriers | Brique | 0,0 ± 0,6 | −0,5 ± 0,5 | Nuance, 0,17 | Mal arbitré | Furtivité dans 84 % des cas, alors qu'Entraide vaut environ +1,0 pt de mieux | BOT-05 ; FID-02 |
| **G14:C** Des œufs dans la termitière | Twist | −0,5 ± 0,5 | −0,7 ± 0,4 | Nul, 0,08 | Refus légitime | Refusé 98,3 % du temps ; noté −1,93 arbre au lieu de +0,16, mais le corriger ne change rien (0,0 ± 0,2 pt) | BOT-02 ; texte à renforcer |
| **M2:A** La Fosse grouillante | Brique | 0,0 ± 0,3 | +0,5 ± 0,4 | Auto, 1 % | Mal arbitré | Nid mal placé (+0,8 ± 0,3 pt bien placé) ; l'Éclosion évite justement d'empiler 2 Insectes | BOT-07, puis BOT-15 |
| **M2:B** La Marée en marche | Brique | −0,2 ± 0,5 | 0,0 ± 0,5 | Nuance, 0,27 | Mal arbitré | 94 % d'égalités : migration au hasard ; un meilleur choix vaut +1,1 ± 0,5 pt | BOT-07 appliqué à la destination |
| **G15:A** Le Pollen | Brique | −1,1 ± 0,6 | −1,7 ± 0,6 | Dilemme, 0,44 | Mal arbitré | Le choix compte (VLP 0,44), mais le Pollen va au hasard : 100 % d'égalités | BOT-14 : valeur par `effect_kind` × cadence du bandeau |
| **G15:B** Vol stationnaire d'un bandeau à l'autre | Brique | −0,6 ± 0,6 | −0,7 ± 0,5 | Nuance, 0,16 | Mal arbitré | 92 % d'égalités sur la parcelle ; changement de bandeau non anticipé | BOT-09 ; noter la cadence du bandeau d'arrivée |
| **M3:A** Le Nid tombe | Brique | +1,1 ± 0,3 | +2,1 ± 0,6 | Auto, 2 % | Mal arbitré | Nid posé à l'abri, alors que le texte demande qu'une machine s'y arrête : +1,4 ± 0,3 pt bien placé | BOT-07 |
| **M3:B** Charger ou tirer | Brique | −0,2 ± 0,3 | 0,0 ± 0,4 | Dilemme, 0,32 | Mal arbitré | 78 % d'égalités entre charger et tirer ; Nid mal placé (+0,7 ± 0,3 pt) | BOT-07 et BOT-09 |
| **R6:A** Les Petites Mains | Brique | +0,4 ± 0,9 | +0,8 ± 0,7 | Auto, < 1 % | Sous-exploité | Aucun bot ne dirige ses Insectes vers des Souches en fin de partie | À partir de T6, +1 arbre par Insecte posé sur une Souche si R6 est en Repousse |
| **R6:B** Encore une minute | Twist | +0,6 ± 0,8 | +0,9 ± 0,7 | Auto, 7 % | Mal arbitré | 41 % des R6 sont Enracinés avant T7, et aucun pion n'est gardé en forêt pour l'ultime Accalmie | Au Tour 7, créditer un pion laissé en forêt sur une frontière à Enraciner |
| **M4:A** Elles portent les songes | Brique | +0,2 ± 0,3 | −0,5 ± 0,4 | Nul, 0,18 | Mal arbitré | L'option Rêve est prise 3,6 % du temps ; 96 % d'égalités | Noter l'Insecte comme un Défenseur du Rêve ; gain +0,4 ± 0,4 pt |
| **M4:B** Miel des songes profonds | Twist | +2,5 ± 0,6 | +1,8 ± 0,6 | Auto, 0 % | Mal mesuré | Son intérêt (+2,5 pt, Sommeil 37 %) est invisible au Tour 7 ; la pose n'en tient aucun compte | STAT-01 ; à partir de T4, créditer le 3e Insecte en forêt |
| **R10:A** Fil de feux follets | Brique | +0,1 ± 0,4 | −0,1 ± 0,5 | Nuance, 0,34 | Sous-exploité | Le Glissement par Insectes n'entre pas dans la valeur de la pose | BOT-10 ; gain +0,5 ± 0,4 pt |
| **R10:B** Des lucioles dans le moteur | Brique | +1,2 ± 0,5 | +0,7 ± 0,6 | Auto, 1 % | Sain | Bien joué ; bâti un peu tard (+1,0 → +1,9 pt plus tôt) | BOT-04 ; FID-12 |
| **M5:A** Couper pour cultiver | Brique | −0,2 ± 0,3 | +0,1 ± 0,3 | Trivial, 0,00 | Refus légitime | Refusé 88 % du temps ; un oracle refuse moins mais ne gagne rien (−0,3 ± 0,3 pt) | BOT-01 (Souche) ; texte à renforcer |
| **M5:B** Mycélium des songes | Brique | −1,1 ± 0,7 | −0,6 ± 0,5 | Dilemme, 0,39 | Mal arbitré | 87 % d'égalités : Mycélium posé même sur une case qu'aucun Rêve n'atteindra ; meilleur choix +1,3 ± 0,8 pt | Ne créditer que si un Rêve actif va entrer sur la case |

**À retenir.** 6 profils sur 71 sont sains et 4 sont refusés à raison. 47 souffrent d'un biais du bot (34 mal arbitrés, 9 sous-exploités, 4 sur-exploités) et 14 d'un biais de mesure. **Parmi les 25 TWIST, un seul est sain (R4:A).** Les bots lisent donc surtout mal les textes les plus originaux.

Trois alertes pour l'arbitrage des textes, indépendantes des bots : R5:A est trop faible (−3,6 pt), G12:A et G10:A sont trop forts (+5,6 et +5,5 pt), et quatre effets restent inutiles même bien joués (G10:B, G13:B, G14:C, M5:A).

### 3.3 Pilier 1 — Un twist fort réellement vécu à chaque table

#### Pourquoi compter les étiquettes TWIST ne suffit pas

Sur 96 catalogues complets tirés au hasard, avec les bots actuels (37 824 parties), la chaîne se perd à chaque maillon :

| Maillon | 3 joueurs | 4 joueurs | 5 joueurs | 6 joueurs |
| :--- | :---: | :---: | :---: | :---: |
| Au moins un TWIST à la mise en place | 91 % | 96 % | 99 % | 99 % |
| Au moins un TWIST bâti | 89 % | 96 % | 98 % | 99 % |
| Premier effet matériel au plus tard à T4 | 42 % | 63 % | 74 % | 85 % |
| **Twist vécu à temps (TVE)** | **36 %** | **50 %** | **62 %** | **73 %** |
| TVE, règle assouplie pour les effets uniques | 39 % | 56 % | 66 % | 78 % |
| Parties où aucun TWIST n'agit jamais | 44 % | 22 % | 15 % | 7 % |

Augmenter le quota aide peu : avec 1, 2, 3, 4 puis 5 TWIST présents à 3 joueurs, le TVE vaut 22, 38, 51, 57 puis 62 %. Même avec 5 TWIST, une table sur quatre n'en voit jamais un seul agir. D'un catalogue à l'autre, le TVE à 3 joueurs va de 0 à 65 %, médiane 35 %.

Quatre causes s'ajoutent :

- **Des TWIST que les bots n'activent presque jamais :** G1:B agit dans 6 % des parties, G13:B 6 %, G8:B 8 %, G14:C 8 %, R6:B 9 %, G10:B 19 %, R7:A 20 %. Un quota les compte comme G9:A (89 %) ou R4:A (94 %).
- **Des TWIST trop tardifs :** R7 est bâti en moyenne à T5,55, R9 à T6,14.
- **Les freins des bots à 3 joueurs** (BOT-06).
- **La géométrie :** les frontières O_I et E_I n'ont aucun profil TWIST ; M_O, R_E et R_I n'en ont que sur une tuile (G3, G10, G14).

#### L'indicateur : TVE, « twist vécu à temps »

Pour une tuile TWIST `i`, soit `E_i` l'ensemble des tours où elle produit un **effet matériel** : au moins un geste physique, ou, pour un effet continu, au moins une décision du moteur qui aurait été différente sans elle.

```text
vécu(i)      = min(E_i) <= 4            (à temps : il reste 3 tours pour en profiter)
               et |E_i| >= 2            (installé : agit sur au moins 2 tours distincts)
               Pour un effet unique déclaré (G2:A, G7:B, G14:C, M4:B, R6:B), la première condition suffit.
TVE(partie)  = 1 si au moins une tuile TWIST présente est vécue
TVE*(table)  = moyenne de TVE sur les parties, en excluant les TWIST « morts »
               (refus légitime ou sans valeur mesurable : G10:B, G13:B, G14:C aujourd'hui)
Cible        : TVE* >= 70 % sur chacune des 40 tables à 3 joueurs, >= 80 % en moyenne de 4 à 6 joueurs
```

L'effet matériel demande une sonde par famille d'effets, car `acts_per_game` compte des appels et non des effets (STAT-05). Dans mes mesures, seul M4:B n'a pas de sonde : il ajouterait 3 à 6 points au plus sur les tables à 3 joueurs où il est présent.

#### Ce que valent les bots recalés

24 catalogues, mêmes graines, 1 920 parties à 3 joueurs. Cet échantillon part plus bas que le tableau précédent (25 % au lieu de 36 %), car le TVE varie beaucoup d'un catalogue à l'autre ; seule la comparaison entre lignes compte.

| Bots | TVE à 3 joueurs | Effet avant T5 | Sièges spectateurs | Score |
| :--- | :---: | :---: | :---: | :---: |
| Actuels | 25 % | 36 % | 45 % | — |
| Sans les freins à 3 joueurs (BOT-06) | 33 % | 45 % | 28 % | +0,3 ± 1,1 pt |
| Constantes recalées (BOT-01, 02, 05, 07) | 39 % | 54 % | 37 % | +2,1 ± 1,8 pt |
| Les deux | **52 %** | **65 %** | **18 %** | **+4,1 ± 1,9 pt** |

Le TVE passe aussi de 45 à 63 % à 4 joueurs, de 55 à 74 % à 5 et de 68 à 81 % à 6. Une bonne moitié du problème est donc dans les bots. Le reste dépend du choix du catalogue (3.8), et des textes eux-mêmes.

#### Le plafond : huit à douze tables à 3 joueurs restent sous 70 %, quel que soit le catalogue

Avec les bots recalés, j'ai mesuré sur 240 catalogues la probabilité que chaque TWIST soit vécu à temps, puis retenu **le meilleur TWIST vivant de chaque tuile**. C'est le maximum qu'un choix de catalogue puisse offrir. La règle assouplie compte aussi les effets uniques obtenus avant T5. Sur 20 compositions à 3 joueurs, six restent sous 70 % :

| Composition (2 tables chacune) | Plafond | Plafond, règle assouplie |
| :--- | :---: | :---: |
| H-E-I | 15 % | 15 % |
| E-R-I | 0 % | 27 %, par G14:C seul, qui ne rapporte rien |
| E-O-I | 46 % | 46 % |
| M-O-I | 55 % | 55 % |
| H-M-I | 54 % | 77 % |
| H-E-M | 69 % | 85 % |

La cause est dans les textes, pas dans les bots. Aucun TWIST n'existe sur E_I ni sur O_I. Sur E_H, E_R, H_I et R_I, ceux qui existent arrivent trop tard, n'agissent qu'une fois ou ne valent rien : à 3 joueurs, le meilleur (R1:A) est vécu à temps dans 13 % des cas.

**Remède le plus court : deux textes.** Un TWIST vivant et précoce sur E_I (R10 ou M5) ouvre H-E-I, E-R-I et E-O-I. Un second sur O_I (G15 ou M3) ouvre M-O-I. Il faut qu'il agisse à temps dans 70 % des parties, comme G6:A (89 %), G9:A (92 %) ou R4:A (75 %) le font déjà.

**Borne combinatoire, exacte.** Avec les étiquettes actuelles, il faut au moins 6 tuiles TWIST sur 30 pour qu'il y en ait une sur chacune des 20 compositions à 3 joueurs (par exemple G1, G11, G12, G13, G14, R1), et 12 pour en avoir deux partout. En avoir trois partout est impossible à cause de E-R-I et de E-O-I.

### 3.4 Pilier 2 — De vrais choix aux trois étages

#### Deux sortes d'agentivité à ne pas confondre

- **Agentivité explicite (AE).** Le joueur clique, paravents ouverts, entre au moins deux options légales. Elle coûte une pause BGA. On la compte : `AE(siège) = nombre de clics à 2 options ou plus par tour`.
- **Agentivité silencieuse (AS).** L'effet est automatique (0 clic), mais il change l'endroit où l'on veut poser son pion à l'Étape 2. Elle ne coûte rien à la fluidité, et c'est elle qui rend précieux un effet continu. Elle se mesure sans jouer de partie de plus :

```text
Pour chaque pose s de l'Étape 2 où la tuile i est active :
    a  = meilleure cible avec le texte de i
    a0 = meilleure cible dans le même état, texte de i remplacé par l'étalon
AS(i) = part des poses où a != a0
```

Mesure avec les bots actuels (donc un plancher, puisqu'ils lisent mal certains textes) :

| AS mesurée | Profils automatiques |
| :---: | :--- |
| 10 % et plus | R5:A (35 %), R7:A (13 %), G5:A (12 %) |
| 3 à 10 % | R6:B (7 %), M1:B (5 %), M1:A (5 %), R4:B (4 %), R3:A (4 %), R9:C (3 %) |
| 1 à 3 % | M3:A, R1:A, R8:A, R4:A, R2:B, R10:B, M2:A |
| moins de 1 % | R6:A, R1:C, R2:C, R7:B, R7:C |
| **0 %** | **G2:A, G2:B, G7:A, G8:A, M1:C, M4:B** |

Pour les six derniers, le bot pose ses pions exactement comme si le texte n'existait pas. G8:A devrait pourtant pousser à surdéfendre, M1:C à empiler les Insectes sur la Termitière et M4:B à en garder trois en forêt. Cible pour un profil automatique retenu : AS d'au moins 5 %.

#### Détecter les faux choix, et savoir à qui la faute

Un taux d'option dominante supérieur à 90 % ne suffit pas à condamner un choix. G1:B est refusé 99,6 % du temps à cause du bot, pas du texte. Il faut croiser trois mesures, par profil et par étage, sur au moins 200 décisions à 2 options ou plus :

```text
DOM  = fréquence de l'option la plus choisie, options regroupées par sens (refuser, viser la case du tour, etc.)
EGA  = part des décisions où les 2 meilleures options ont la même note pour le bot
VLP  = valeur de lecture du plateau, en points (définie en 3.5)
NEFF = exp(entropie des choix) : nombre effectif d'options utilisées
```

| DOM | VLP | Diagnostic | Action |
| :---: | :---: | :--- | :--- |
| > 90 % | < 0,25 pt | **Faux choix du jeu** : une option écrase l'autre, ou rien ne change | Vérifier le sens (3.5), puis supprimer le clic ou réécrire le texte |
| > 90 % | ≥ 0,25 pt, ou \|mu\| ≥ 0,5 pt contre le bot | **Rail du bot** : il répète la même réponse sans voir le plateau | Corriger le bot avant de juger le texte |
| ≤ 90 %, EGA > 80 % | ≥ 0,25 pt | **Tirage au sort** : le bot varie, mais sans lire | Corriger l'évaluateur |
| ≤ 90 % | ≥ 0,25 pt | **Vrai choix** | Garder |

Application aux 46 choix actuels :

| Diagnostic | Profils |
| :--- | :--- |
| Vrai choix, lu au moins en partie (12) | G12:C, G10:A, R1:C, G12:A, G6:B, G5:B, G7:C, R10:A, M3:B, G9:A, G11:C, G4:A |
| Tirage au sort (7) | G9:B, G11:B, G15:A, G4:B, M5:B, G5:A, M2:B |
| Rail du bot (2) | G1:B, G8:B. S'y ajoutent les bandeaux de G3 et G13 (Parade dans 100 % des cas), G9 et G14 (Furtivité dans 81 à 84 % des cas, alors qu'Entraide vaut 1 à 2 pt de plus) |
| Faux choix du jeu (8) | G13:B, M5:A, G14:C, M4:A, R1:B, G1:A, R3:B, R5:B |
| Cas limites, VLP de 0,12 à 0,23 pt (13) | G10:B, G7:B, R8:B, G13:A, G14:A, G14:B, G3:A, G3:B, G4:C, G15:B, G12:B, G6:A, R9:B |
| À remesurer en catalogue complet (4) | G11:A, R2:A, R9:A, G3:C |

Seuils à publier dans le Référentiel : AE entre 0,3 et 1,0 clic utile par siège et par tour ; au moins 70 % des clics proposés avec VLP ≥ 0,25 pt ; aucun profil retenu en « faux choix du jeu ».

### 3.5 Pilier 3 — Des choix qui portent à conséquence

#### Protocole de bifurcation

Cloner `CoreState` au moment de la décision ne suffit pas : le clone ignore où l'on en est dans les boucles de vague ou d'Assaut. La méthode fiable rejoue la phase depuis son début, avec les décisions déjà prises, et ne change que la décision étudiée.

```python
# 1. Instantané en début de phase, puis journal des décisions de la phase
snap, journal = st.clone(), {}                 # journal[(type, rang)] = (choix, état du départage)

# 2. Pour la décision (type, rang) et chaque option A, B : rejouer la phase à l'identique, puis l'avenir
def valeur(option, k):
    x = snap.clone()
    bot = BotScripte(journal | {(type, rang): option})
    finir_le_tour(x, bot)                      # même monde réel jusqu'au Ménage
    x.cfg = replace(x.cfg, exp_seed=graine_future(k))   # avenir n° k, commun à A et à B
    melanger(x.bag, graine_future(k))
    return score_ED(jouer_jusqu_au_bout(x, BotB2()))

# 3. K = 6 à 8 avenirs communs : écart moyen et erreur type de CETTE décision
d = [valeur(A, k) - valeur(B, k) for k in range(K)]
delta, sigma = moyenne(d), ecart_type(d) / sqrt(K)
```

Deux règles de rigueur : l'avenir est retiré au sort **après** le tour en cours, pour que le bot ne profite pas d'un sac qu'il ne peut pas connaître ; et A et B partagent les mêmes avenirs, ce qui divise le bruit par deux environ.

Coût mesuré sur 2 cœurs, sous CPython : 2 818 décisions d'Enracinement en 163 s, 3 436 décisions de construction et de bandeau en 421 s, les 46 choix internes en 596 s. Sur la VM à 8 cœurs, l'ensemble tient donc en 5 minutes environ, moins avec PyPy.

#### Séparer l'évidence triviale du vrai dilemme

Chaque décision `i` donne un écart `delta_i` et son erreur `sigma_i`. On sépare la moyenne, la vraie variation d'un plateau à l'autre, et le bruit :

```text
mu   = moyenne(delta_i)                                   avantage moyen de A
tau² = max(0, variance(delta_i) - moyenne(sigma_i²))      vraie dépendance au plateau, bruit retiré
z    = |mu| / tau
bascule = Phi(-z)                                         part des plateaux où la meilleure option s'inverse
VLP  = tau * phi(z) - |mu| * Phi(-z)                      valeur de lecture du plateau, en points
     = E[max(A, B)] - max(E[A], E[B])
```

`Phi` et `phi` sont la fonction de répartition et la densité de la loi normale. La VLP répond à la bonne question : **combien gagne-t-on à regarder le plateau plutôt qu'à toujours jouer la meilleure option moyenne ?**

| Classe | Condition | Lecture |
| :--- | :--- | :--- |
| Sans conséquence | racine(mu² + tau²) < 0,5 pt | Le clic ne change rien |
| **Évidence triviale** | \|mu\| ≥ 0,5 pt et bascule < 15 % | Une option écrase l'autre |
| Choix à nuance | les autres cas | À surveiller |
| **Vrai dilemme conséquent** | tau ≥ 1 pt, bascule ≥ 20 %, VLP ≥ 0,25 pt | Fort enjeu, et la bonne réponse dépend du plateau |

#### Résultats sur les trois familles de choix

| Choix | Décisions | mu | tau | Bascule | VLP | Classe |
| :--- | :---: | :---: | :---: | :---: | :---: | :--- |
| Construire aux T1–T3, cette tuile ou une autre, candidats | 461 | −0,1 | 2,1 | 49 % | **0,80** | Vrai dilemme |
| Construire aux T1–T3, cette tuile ou une autre, étalon | 541 | −0,1 | 1,7 | 48 % | **0,63** | Vrai dilemme |
| Construire aux T1–T3, ou aller en forêt ou sur un Rêve, candidats | 688 | −0,2 | 2,3 | 46 % | **0,82** | Vrai dilemme |
| Construire aux T1–T3, ou aller en forêt ou sur un Rêve, étalon | 784 | +0,1 | 2,4 | 49 % | **0,91** | Vrai dilemme |
| Choisir le bandeau, profils candidats | 474 | +0,2 | 1,7 | 46 % | **0,60** | Vrai dilemme |
| Choisir le bandeau, étalon | 488 | −0,2 | 1,5 | 44 % | **0,49** | Vrai dilemme |
| Enraciner un Gardien, T4–T6, candidats | 641 | −0,1 | 1,0 | 47 % | **0,36** | Vrai dilemme |
| Enraciner un Gardien, T4–T6, étalon | 679 | +0,1 | 0,5 | 41 % | 0,14 | Sans conséquence |
| Enraciner un Nid, T4–T6, candidats | 286 | 0,0 | 0,5 | 50 % | 0,19 | Sans conséquence |

La bonne nouvelle est pour le jeu : construire et choisir un bandeau sont de vrais dilemmes. La mauvaise est pour les bots : leur choix ne bat pas l'alternative (mu proche de 0). Pour le bandeau, ils tombent sur la meilleure option 42 à 50 % du temps, soit pile ou face.

**Sur le mode de victoire, l'effet est faible.** J'ai rejoué 1 558 de ces décisions en notant la nature de la fin (Tour 7, Éveil ou Sommeil) :

| Choix | Écart absolu moyen de score, par avenir | Avenirs où la fin change de nature |
| :--- | :---: | :---: |
| Construire aux T1–T3 | 3,2 pt (étalon), 4,9 pt (candidats) | 3 % et 8 % |
| Choisir le bandeau | 3,8 pt et 5,0 pt | 4 % et 8 % |
| Enraciner ou garder, T3–T6 | 1,1 pt et 1,4 pt | 2 % et 3 % |

La raison est en amont : en Normal, 91 à 97 % de ces parties vont jusqu'au Tour 7, car B2 ne vise ni l'Éveil ni le Sommeil. La doctrine S3 du Référentiel atteint le Sommeil dans 12 % des parties, contre 2 à 3 % pour B2. Pour juger l'influence d'un texte sur la victoire, il faut donc rejouer les bifurcations avec S2 (Éveil) et S3 (Sommeil).

**Choix interne à la tuile, profil par profil.** Option du bot contre une autre option légale tirée au hasard, 98 à 220 décisions par profil et 6 avenirs par décision. Le détail est dans la colonne « Choix » du tableau 3.2.

| Classe | Profils, VLP décroissante |
| :--- | :--- |
| **Vrai dilemme conséquent** (15) | G12:C, G9:B, G10:A, G11:B, R1:C, G12:A, G15:A, G4:B, M5:B, G6:B, G5:B, G7:C, M3:B, G9:A, G4:A |
| Choix à nuance (17) | R10:A, G11:C, G5:A, M2:B, G10:B, G7:B, R8:B, G13:A, G14:A, G14:B, G3:A, G3:B, G4:C, G15:B, G12:B, G6:A, R9:B |
| **Évidence triviale** (4) | G1:B et G8:B (plonger est presque toujours meilleur, de 2,5 pt) ; G13:B et M5:A (refuser est presque toujours meilleur) |
| **Sans conséquence** (10) | R3:B, R5:B, G14:C, M4:A, R1:B, G1:A ; et, à cause du fond étalon, G11:A, R2:A, R9:A, G3:C |

Quatre lectures utiles à l'arbitrage :

- **Neuf choix comptent, mais le bot n'y fait pas mieux que le hasard :** G5:A, G5:B, G7:C, G9:B, G11:C, G15:A, M2:B, M5:B et R10:A.
- **R3:B est le pire rapport entre pauses et intérêt :** 5,9 clics par partie pour choisir une parcelle qui ne change rien (VLP 0,02). Un déploiement automatique garderait tout l'effet.
- **Une fois les bots corrigés, G1:B et G8:B deviendront des réflexes.** Plonger gagne sur 97 % des plateaux. Un prix ou une condition en ferait un vrai choix.
- **G11:A, R2:A, R9:A et G3:C sont à remesurer** en catalogue complet : ici, ils n'ont que des étalons à copier.

### 3.6 Pilier 4 — Moteurs et synergies, sans siège passif

#### Ce que le duel 2×2 ne peut pas voir

Lignes annotées : STAT-02 `scanner_temps_3b.py:517`, STAT-03 `scanner_temps_3b.py:622`, STAT-09 `scanner_temps_3b.py:140`, STAT-05 `tiles.py:146`.

J'ai décomposé la variance de 18 912 parties jouées avec 96 catalogues complets :

| Source | Écart-type | Significativité |
| :--- | :---: | :---: |
| Profils pris un par un | 3,35 pt | — |
| **Paires d'une même frontière (les 85 duels du scanner)** | **0,22 pt** | z = 3,7 |
| Paires de frontières voisines (un Peuple en commun) | 1,68 pt | z = 41 |
| Paires de frontières sans Peuple commun | 1,34 pt | z = 29 |

Les duels couvrent environ 1 % de la variance d'interaction. Ajoutés à un modèle qui connaît déjà chaque profil, ils n'améliorent pas la prédiction d'un catalogue jamais vu (R² de 0,222 avec ou sans). Toutes les paires, si : 0,291, pour un plafond de 0,311.

Les synergies les plus nettes, revérifiées par un plan 2×2 sur graines neuves, sont toutes entre frontières différentes : **G10:A × G11:A +2,7 ± 1,3 pt**, **G12:A × M5:B +1,9 ± 1,7**, **G12:A × R10:A +1,5 ± 1,2**. Une seule paire de même frontière ressort, G11:A × R5:B (+0,5 ± 0,5), par la construction gratuite de FID-03. Cinq autres paires repérées par la décomposition **ne se confirment pas** sur fond étalon : G11:C × G12:C, G12:C × M5:B, R3:A × G12:C et G6:B × G10:A y sont indistinctes de zéro, et R4:A × R5:A change de signe (−1,2 ± 0,8). Une interaction dépend du reste du bouquet : c'est un argument de plus contre le fond uniforme.

#### Métriques par siège

Le siège `s` joue avec ses 4 emplacements (2 frontières) et les pistes communes.

```text
ACT(s)  = nombre de tours où au moins une tuile de ses 2 frontières produit un effet matériel
GOUV(s) = nombre de tours où au moins une tuile qu'il gouverne produit un effet matériel
Siège spectateur : ACT(s) <= 2, ou GOUV(s) = 0, ou première tuile gouvernée bâtie après T4
MOT(s)  = nombre de familles de moteur auxquelles s contribue au moins 2 tours
          familles : Altération, Piège, Insecte, Rêve-Tambour, Sac et jetons, Patron, Duel et Défenseurs
Cible   : moins de 10 % de sièges spectateurs en moyenne, moins de 20 % pour chaque couple Peuple x format ;
          MOT(s) >= 1 partout, >= 2 pour la moitié des sièges
```

État mesuré, bots actuels. Part des sièges dont **aucune** tuile gouvernée n'a d'effet de toute la partie :

| Peuple | M | E | I | H | R | O |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| Catalogues candidats | **37,9 %** | **33,7 %** | **23,3 %** | 15,0 % | 14,2 % | 1,1 % |

Les Mammifères sont les plus exposés : un siège M sur deux a 2 tours actifs ou moins. La cause première est G1:B, G8:B, G13:B et G7:B, quatre effets refusés ou sans suite. Les Entités souffrent de constructions tardives : leur première tuile gouvernée arrive après T4 dans 33 % des cas. Sur fond étalon, la même mesure donne 2 à 8 % de sièges à 2 tours actifs ou moins, contre 24 à 39 % avec les candidats : **le fond étalon cache le problème.**

#### Métriques par table

```text
Flux causal de i vers j (double ablation, graines appariées) :
    F(i -> j) = effets matériels de j quand i est active - effets matériels de j quand i est neutralisée
    Synergie réelle : |F| >= 0,3 effet par partie, IC95 corrigé excluant 0
Émergence du bouquet :
    EM(table) = S(catalogue) - S(étalon) - somme_i [ S(i seule) - S(étalon) ]
    EM > 0 : les tuiles se renforcent ; EM < 0 : elles se gênent
Pluralité de moteurs :
    PM(table) = nombre de doctrines (Gardiens, Rêves, Essaim, Contrôle, Équilibre) à moins de 1 pt de la meilleure
    Cible : PM >= 2 sur 90 % des tables
Concentration :
    part des effets matériels produits par la tuile la plus active ; cible : moins de 40 %
```

Coût : `F` et `EM` demandent une ablation par tuile présente, soit 6 à 12 parties de plus par table. Pour 3 catalogues finalistes, 197 tables et 4 répétitions : environ 25 000 parties, 1 minute sur 8 cœurs.

### 3.7 Coordination muette et appariement des graines

#### `seat_wave_priority` : une urgence qui ne sert à rien

Score de B2 face à une pose simultanée pure (C2), 1 182 parties par variante :

| Ordre de pose dans la vague | Gain |
| :--- | :---: |
| Urgence calculée (actuel) | +1,81 ± 0,76 pt |
| Ordre fixe des Peuples | +1,78 ± 0,70 pt |
| Urgence sans lire sa propre carte | +1,69 ± 0,76 pt |

Tout le gain vient de voir les pions déjà posés dans la même vague, pas de l'ordre. Deux conséquences :

- **Réalisme.** Sur BGA, la vague est simultanée (`multiactiveplayer`). Le bot suppose que chacun attend de voir les autres : c'est le comportement d'une table attentive, pas un fait acquis. Publier les deux bornes, C2 (simultané pur) et B2 (séquentiel idéal) : la vraie table est entre les deux, et l'écart de 1,8 pt mesure ce que vaut l'attention.
- **Vitesse.** L'ordre fixe fait gagner 35 à 38 % de temps de calcul (PERF-02).

#### Tenue de l'appariement (CRN)

Lignes annotées : STAT-06 `core.py:2205` ; `state.py:820`, STAT-04 `scanner_temps_3b.py:711`.

Le mélange du sac est indexé par le **nombre de remélanges**, et le dé par le **siège**. Dès qu'une tuile remet un jeton de plus ou de moins au sac, les deux mondes comparés ne tirent plus les mêmes menaces.

| Mesure | Actuel | Indexé par jeton |
| :--- | :---: | :---: |
| Corrélation médiane entre bras | 0,79 | 0,82 |
| Pire famille (G6:A, G9:A, G10:A, G12:A, G12:C, R4:B) | 0,22 à 0,53 | **0,46 à 0,63** |
| Variance de l'écart mesuré | référence | divisée par 1,24 en moyenne, jusqu'à 2,09 (G13:A) |
| Moyenne de l'étalon | 57,71 % | 57,68 % |
| Symétrie miroir | 0,000 | 0,000 |

Correctif : donner à chaque jeton une priorité de pioche et un dé qui ne dépendent que du tour et du jeton.

```python
def cle_jeton(cfg, carte):                       # indépendante du siège : garde la symétrie miroir
    if 1 <= carte <= 12:
        r, mt = unpack_machine_card(carte)
        return PEUPLE_TO_ID[cfg.peuples[r]] * 2 + mt
    if is_saboteur_card(carte):
        s, d = unpack_saboteur_card(carte)
        return 40 + PEUPLE_TO_ID[cfg.peuples[s]] * 2 + d
    return 100 + carte

# pioche : le jeton de plus petite priorité ; plus aucun mélange à refaire
j = min(range(len(self.bag)), key=lambda i: rand_u64(seed, rep, SRC_PIOCHE, self.tour, cle_jeton(cfg, self.bag[i]), etape))
# dé : roll_d6(seed, rep, SRC_DICE, st.tour, cle_jeton(cfg, carte), rang_du_de)
```

**Puissance (STAT-04).** À 3 répétitions, l'intervalle médian est de ± 0,74 pt et l'écart détectable de 1,05 pt. Or 47 profils sur 71 sont à moins de 0,6 pt de l'étalon. Avec 10 répétitions et l'appariement par jeton, l'intervalle médian tombe vers ± 0,35 pt. Sans les miroirs, ces 10 répétitions coûtent le prix de 5.

**Comparaisons multiples.** 71 profils et 85 duels donnent en moyenne 8 faux positifs au seuil de 5 %. Sur mon tir du scanner officiel, 6 duels sur 85 excluent zéro, contre 4 attendus par le seul hasard : presque rien n'y est interprétable. Appliquer Benjamini-Hochberg aux 71 profils, et remplacer « meilleur binôme » par une estimation rétrécie vers zéro (STAT-03).

### 3.8 Architecture de l'optimiseur du Temps 4

**L'espace.** 19 tuiles à 2 profils et 11 à 3 profils : environ 93 milliards de catalogues. L'énumération est exclue, mais chaque table ne dépend que de ses 6 à 12 tuiles, ce qui rend la recherche locale très efficace.

**La méthode a été essayée.** J'ai fait tourner les étapes 1 à 4 en réduction, hors dépôt, avec les bots recalés. Les chiffres « prototype » ci-dessous viennent de là.

#### Étape 1 — Plan d'expériences (une fois)

240 à 400 catalogues complets, tirés pour que chaque profil revienne à la même fréquence, coups de cœur verrouillés imposés. 197 tables, 1 répétition. On enregistre par table : score ED, TVE, sièges spectateurs, pauses, part de Sommeil et d'Éveil.

*Prototype :* 240 catalogues, 47 280 parties, 12 minutes sur 2 cœurs sous CPython, soit environ 3 minutes sur 8 cœurs.

#### Étape 2 — Un modèle de substitution par métrique

```text
score(table, cat)      = base[table] + somme_i b[profil_i] + somme_{i<j} g[profil_i, profil_j]
                         régression ridge : pénalité 5 sur b, 100 sur g (synergies rétrécies vers 0)
TVE*(table, cat)       = 1 - produit_{i TWIST vivant} (1 - p[profil_i, nombre de joueurs])
spectateur(siège, cat) = a[Peuple] + c[nombre de joueurs] + somme des 4 tuiles du siège d[profil]
pauses(table, cat)     = e[nombre de joueurs] + somme_i f[profil_i]
```

*Prototype, sur 48 catalogues jamais vus par le modèle :*

| Métrique | Corrélation prédit / observé, par catalogue | Erreur type |
| :--- | :---: | :---: |
| Score ED | 0,94 | 0,7 pt |
| TVE* | 0,98 | 2,4 points |
| Sièges spectateurs | 0,95 | 2,0 points |
| Pauses par tour | 0,97 | 0,05 |

C'est assez pour trier des millions de catalogues, pas pour certifier le gagnant : l'étape 4 reste obligatoire.

#### Étape 3 — Recherche sous contraintes

Contraintes dures :

| Contrainte | Seuil proposé |
| :--- | :--- |
| Coups de cœur verrouillés | respectés, jamais tirés par la recherche |
| Pauses BGA | moyenne ≤ 5,0 par tour, y compris à 6 joueurs et avec les pauses oubliées (STAT-10) ; 95e centile publié |
| Twist | TVE* ≥ 70 % sur chaque table à 3 joueurs, ou ≥ 90 % de son plafond (3.3) quand il est plus bas |
| Sièges spectateurs | ≤ 10 % en moyenne, ≤ 20 % pour chaque couple Peuple × format |
| Survie moyenne | entre 58 et 66 % en Normal |
| Hors gabarit | aucun profil à plus de 3 pt de l'étalon, sauf verrou de l'auteur |

Fonction objectif, à maximiser :

```text
J = 0,30 * TVE* moyen des 10 % de tables les plus pauvres
  + 0,25 * (1 - sièges spectateurs)
  + 0,20 * part des choix retenus avec VLP >= 0,25
  + 0,15 * part des tables avec au moins 2 moteurs viables (PM >= 2)
  + 0,10 * équilibre, soit 1 - amplitude entre Peuples / 3 pt
  - pénalités linéaires à l'approche des contraintes
```

Viser les pires tables, et non la moyenne, évite qu'un bon résultat à 6 joueurs cache une table à 3 joueurs morte. Les poids sont à fixer par l'auteur. En relançant la recherche avec trois jeux de poids, on obtient aussi le front entre twist, équilibre et pauses.

```python
def recherche(graine, n_iter=20_000, interdits=(), dmin=8):
    rng = random.Random(graine)
    etat = Etat({t: rng.choice(profils_permis[t]) for t in TUILES})   # sommes par table déjà faites
    cur = etat.J(); best = (cur, dict(etat.x))
    T = 0.03; alpha = (1e-4 / 0.03) ** (1 / n_iter)
    for _ in range(n_iter):
        coups = [changer(etat, rng.choice(tuiles_libres), rng)]       # 41 voisins à 1 changement
        if rng.random() < 0.3:
            coups.append(changer(etat, rng.choice(voisines(coups[0].tuile)), rng))   # double changement
        for c in coups:
            etat.appliquer(c)                                         # ne touche que 64 tables sur 197
        v = etat.J() if distance_min(etat.x, interdits) >= dmin else -9.0
        if v >= cur or rng.random() < math.exp((v - cur) / T):
            cur = v
            if v > best[0]:
                best = (v, dict(etat.x))
        else:
            for c in reversed(coups):
                etat.annuler(c)
        T *= alpha
    return best
```

*Prototype :* 0,3 ms par essai en Python pur. 12 recherches de 20 000 essais en 47 secondes sur 2 cœurs. Quatre départs différents retombent sur le même optimum : pas besoin d'algorithme plus lourd.

#### Étape 4 — Vérification par élimination successive

| Tour | Catalogues | Répétitions | Parties (197 tables) |
| :---: | :---: | :---: | :---: |
| 1 | 64 | 1 | 12 600 |
| 2 | 24 | 3 | 14 200 |
| 3 | 8 | 10 | 15 800 |
| 4 | 3 | 40 | 23 600 |

Après chaque tour, les nouvelles parties réentraînent le modèle. Total : environ 66 000 parties, 4 minutes sur 8 cœurs sous CPython, moins avec PyPy.

*Prototype :* trois catalogues trouvés, rejoués sur 1 182 parties chacun avec des graines neuves.

| Métrique | 240 catalogues équilibrés (moyenne, 5e et 95e centiles) | Les 3 trouvés : prédit | Les 3 trouvés : observé |
| :--- | :---: | :---: | :---: |
| TVE*, toutes tables | 70 % (49 à 84) | — | **90, 90 et 92 %** |
| TVE*, 3 joueurs | 47 % (25 à 65) | 70, 70 et 71 % | **67, 72 et 72 %** |
| Sièges spectateurs | 17 % (9 à 26) | 7, 10 et 15 % | **7, 9 et 12 %** |
| Score ED | 61,1 % (57,6 à 64,8) | 58,6, 61,1 et 59,2 % | 59,0, 61,0 et 58,9 % |
| Pauses par tour | 4,18 (3,91 à 4,45) | 4,11, 4,09 et 4,11 | 4,14, 4,11 et 4,14 |
| Pauses par tour à 6 joueurs | 5,08 (4,70 à 5,45) | 4,99, 4,96 et 4,98 | 5,03, 5,04 et 5,05 |

Le prédit et l'observé concordent. **La composition de ces trois catalogues n'est volontairement pas donnée :** elle dépend encore de bots provisoires, de poids arbitraires, et il y manque la pluralité de moteurs. Le prototype prouve la méthode, pas le résultat.

**La contrainte la plus serrée est la pause à 6 joueurs.** Seuls 36 % des catalogues équilibrés restent sous 5,0 par tour, et 14 % si l'on compte les pauses oubliées. Les profils les plus coûteux, en pauses par tour quand la tuile est présente, sont G13:A (+0,54), G14:A (+0,45), M2:B (+0,44), R10:A (+0,38), M3:A (+0,36) et G3:C (+0,35). Pour G13:A et G14:A, le choix proposé pèse peu (VLP 0,20 et 0,19) : ce sont les premiers textes à automatiser.

#### Étape 5 — Trois catalogues vraiment différents

Le premier est le meilleur. Le deuxième et le troisième sont les meilleurs parmi ceux qui diffèrent d'au moins 8 tuiles des précédents (paramètre `interdits`). Chacun reçoit une fiche : score par format, pires tables, TVE, sièges spectateurs par Peuple, VLP par étage, synergies confirmées, et les 3 tuiles dont le changement coûterait le moins.

**Garde-fou final.** Rejouer les 3 finalistes avec 3 politiques (B2 recalé, B3, doctrine Sommeil). Un catalogue qui change de rang selon le bot n'est pas prêt.

---

## 4. Feuille de route

Règle commune aux trois paliers : une correction, un test qui échouait avant, un portique vert après. Le Référentiel complet tient en 4 minutes sur 2 cœurs : le rejouer à la fin de chaque palier coûte moins cher qu'un doute.

### 4.1 Palier A — Corriger, puis débloquer les bots

À terminer **avant tout tir complet** du scanner.

| Ordre | Tâche | Constats | Fichiers | Critère d'acceptation |
| :---: | :--- | :--- | :--- | :--- |
| A0 | Trancher les questions 1 à 6 de la section 1.3 | BUG-02, FID-01 à FID-05, FID-15 | Textes du livret des tuiles | Une phrase écrite par question |
| A1 | Rendre le portique compatible avec un fichier de métriques | BUG-01, INFRA-03 | `tests/test_71_profiles_v9.py`, `scripts/run_scanner_3b_vm.sh` | 7/7 portes avec et sans `data/studio_metrics_v9.json` |
| A2 | Ajouter les invariants de fin d'Assaut et de Ménage, puis le fuzzer « attentif et aléatoire » | TEST-01, INFRA-01, TEST-04 | `engine/state.py`, `verify_lot.py` | Le fuzzer **échoue** sur le code actuel (BUG-02, BUG-04), et un test dédié échoue sur BUG-03 |
| A3 | Corriger les bogues moteur | BUG-02 à BUG-06, BUG-08, BUG-07 | `engine/core.py`, `engine/effects_v9.py`, `bots/agents.py` | 2 000 parties de fuzzer sans défaut ; 0 partie sur 788 modifiée par rotation de la table |
| A4 | Noter la vraie fin de partie | STAT-01, STAT-08 | `campaigns/scanner_temps_3b.py`, `campaigns/referentiel.py` | M4:B et G12:C ressortent entre +2 et +3 pt ; erreurs types sur 197 grappes |
| A5 | Recaler l'évaluateur, avec un coût de reconstruction | BOT-01, BOT-02 | `bots/agents.py` | G1:B et G8:B à +2 pt ou plus ; G13:B refusé dans plus de 80 % des cas |
| A6 | Recaler le bandeau, les Nids, et retirer les freins à 3 joueurs | BOT-05, BOT-06, BOT-07 | `bots/agents.py` | Gain cumulé avec A5 d'au moins +1,5 pt sur catalogues candidats, borne basse au-dessus de 0 |
| A7 | Remplacer l'horloge de l'Accalmie par une comparaison de valeurs | BOT-03, BOT-13, BOT-14 | `bots/agents.py` | À T4–T6, taux d'Enracinement entre 40 et 85 % sur profils candidats, sans perte de score |
| A8 | Donner une valeur de construction à chaque texte | BOT-04 | `bots/agents.py` | Dates de construction différentes entre profils d'une même tuile ; R1:C, R7:A et R9 bâtis plus tôt |
| A9 | Choix internes : sous-agent qui évalue, évaluation en parties entières pour départager, horizon des Glissements longs | BOT-08 à BOT-12, BOT-15 à BOT-17 | `bots/agents.py` | Moins de la moitié des décisions à égalité parfaite ; écart à l'oracle (3.1) sous 0,5 pt pour chacun des 46 profils à choix |
| A10 | Rejouer le Référentiel, avec le SHA du moteur dans le digest | REF-02 à REF-05 | `campaigns/referentiel.py`, `data/digests_executifs/` | 10/10 portes, seuils testés sur la borne de l'intervalle |

**Pourquoi cet ordre.** A2 vient avant A3 pour que chaque bogue soit d'abord vu par le portique. A5 à A9 changent la force du bot : les seuils du Référentiel (porte 5 surtout) devront être relus après, car B2 gagnera entre 1 et 3 points.

**Sortie du palier A.** Sur les 24 catalogues du test 3.3, le twist vécu à temps à 3 joueurs passe de 25 % à au moins 45 % (52 % obtenus avec le prototype).

### 4.2 Palier B — Nettoyer, factoriser, accélérer

| Ordre | Tâche | Constats | Critère d'acceptation |
| :---: | :--- | :--- | :--- |
| B1 | Figer une empreinte de parité : scores et nombre de tirages de 2 000 parties (étalon, candidats, 6 bots) | — | Empreinte stockée dans `data/digests_executifs/` |
| B2 | Supprimer le code mort | DEAD-01 à DEAD-13 | Empreinte identique |
| B3 | Créer `engine/regles.py` et le protocole `LecteurPlateau` | FACT-01, 02, 03, 06, 08 | Empreinte identique ; plus aucune règle de plateau écrite dans `bots/` |
| B4 | Découper `play_game` en phases reprenables ; une seule fonction de vague | REF-01, FACT-04, FACT-05 | Empreinte identique ; clone et reprise à chaque frontière de phase testés |
| B5 | Regrouper tout ce qui change les tirages : pioche et dé par jeton, départage sur 62 bits | STAT-06, PERF-03 | Nouvelle empreinte ; moyenne de l'étalon inchangée à ± 0,2 pt ; écart miroir 0,000 |
| B6 | Ordre de pose fixe, une seule orientation par table, blocs entrelacés, un seul `Pool` | PERF-01, 02, 04, 08 | Au moins 2,5 fois plus de parties utiles par seconde ; efficacité des processus de 0,95 ou plus |
| B7 | Finitions | PERF-05, 06, 07, FACT-07, INFRA-02, 04, 05, 06, BUG-07, TEST-02 à TEST-07 | Portique vert, image Docker lancée sans erreur |

**Attention à l'ordre B4 puis B5.** Factoriser d'abord, à empreinte constante, puis changer les tirages une seule fois. L'inverse rendrait toute régression invisible.

### 4.3 Palier C — Instrumenter les 4 piliers et construire l'optimiseur

| Ordre | Tâche | Piliers | Constats | Critère d'acceptation |
| :---: | :--- | :---: | :--- | :--- |
| C0 | **Auteur :** écrire un TWIST vivant et précoce sur E_I (R10 ou M5), puis un sur O_I (G15 ou M3) | 1 | — | Plafond de TVE* d'au moins 70 % sur les 40 tables à 3 joueurs, règle assouplie (3.3) |
| C1 | Compter des effets matériels, pas des appels ; sonde pour chaque effet continu ; pauses manquantes | 1, 4 | STAT-05, STAT-07, STAT-10 | Les 71 profils ont une sonde ; chaque sonde a son test |
| C2 | Publier TVE, sièges spectateurs, GOUV, MOT et agentivité silencieuse | 1, 2, 4 | — | Tableaux 3.3 et 3.6 reproduits à l'intérieur de leurs intervalles |
| C3 | Banc de bifurcation `campaigns/bifurcations.py` | 2, 3 | REF-01 | VLP des 46 choix à ± 0,15 pt près ; environ 5 minutes sur 8 cœurs |
| C4 | Scanner sur catalogues complets : plan équilibré, régression profils et paires, intervalles rétrécis | 4 | STAT-02, 03, 04, 09 | Corrélation d'au moins 0,90 avec des catalogues jamais vus (0,94 à 0,98 obtenus avec le prototype) |
| C5 | Optimiseur `campaigns/optimiseur_temps4.py` (3.8) | 1 à 4 | — | 3 catalogues distants d'au moins 8 tuiles, contraintes respectées sur la borne de l'intervalle, TVE* et sièges spectateurs meilleurs que 95 % des catalogues tirés au hasard |
| C6 | Afficher les nouvelles métriques dans le Studio | — | — | Contrat de données étendu, porte 7 verte |

### 4.4 Ce que cet audit ne prouve pas

- **Le goût des joueurs.** La VLP mesure si un choix compte, pas s'il est amusant. Les seuils proposés sont des points de départ : deux ou trois parties réelles par catalogue finaliste restent nécessaires.
- **La valeur absolue des profils forts ou faibles.** Elle dépend encore des bots. Une fois les constantes recalées, 56 profils sur 71 bougent de moins de 0,6 pt, mais G1 et G8 changent nettement de meilleur profil (de A vers B).
- **Les seuils de classement.** Un profil proche d'une frontière (VLP entre 0,2 et 0,3 pt) peut changer de classe avec une autre graine.
- **PyPy 3.11.** À vérifier sur la VM avant de fixer les budgets de calcul.

### 4.5 Annexe — Protocoles et tailles d'échantillon

| Mesure | Protocole | Taille |
| :--- | :--- | :--- |
| Référentiel complet | Suite officielle, copie au commit `aab32fc` | 17 336 parties |
| Scanner officiel | `--update-studio`, 1 répétition, sur une copie | 20 362 parties |
| 71 profils, bots actuels et recalés | Fond étalon, appariement par jeton, 64 paires de tables, 5 répétitions | 320 parties par profil et par bot |
| Catalogues complets | 96 catalogues au hasard, 394 tables | 37 824 parties (18 912 distinctes) |
| Étalonnage de l'évaluateur | État de fin de tour modifié, 4 avenirs appariés par cas | 142 à 880 cas par ligne |
| Enracinement | Deux mondes par décision, 8 avenirs | 2 818 décisions |
| Construction et bandeau | Idem | 3 436 décisions |
| Choix internes | Option du bot contre une autre, 6 avenirs | 98 à 220 décisions pour chacun des 46 profils |
| Twist et sièges, bots recalés | 24 catalogues, 20 tables à 3 joueurs, 4 répétitions | 1 920 parties par variante |
| Vérification des synergies | Plan 2×2 apparié, graines neuves | 9 paires de profils, 96 à 384 parties chacune |
| Placement des Nids | Règle actuelle contre règle proposée, 2 à 3 jeux de graines | 896 parties par Nid étalon |
| Mode de victoire | Deux mondes par décision, 6 avenirs | 1 558 décisions |
| Prototype de l'optimiseur | 240 catalogues équilibrés, 197 tables, puis 3 catalogues rejoués | 47 280 parties, puis 3 546 |
| Fuzzer proposé | Catalogues au hasard, pose attentive, effets au hasard | 2 000 parties, 55 548 contrôles |
| Information cachée | Redistribution des secrets, décision rejouée | 12 126 décisions |
| Accord des prédictions | Case et Seuil annoncés contre moteur | 14 464 activations |

Les intervalles sont calculés par grappes : une paire de tables miroirs compte pour une seule observation.
