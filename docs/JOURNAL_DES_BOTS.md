# Journal des bots

Chaque essai de modification d'un bot, réussi ou non. Un essai abandonné évite à la prochaine IA de le refaire.

Les écarts sont en arbres, au score officiel, avec leur intervalle à 95 %. « Non établi » veut dire que l'intervalle contient zéro.

## Fiche d'essai

```
Idée        : le défaut visé et la mesure qui le montre
Changement  : une phrase, et le commit
Mesure      : commande, bots, nombre de paires, tirages neufs ou non
Résultat    : écart, intervalle, tuiles bâties, usages
Décision    : gardé, abandonné ou à revoir, et pourquoi
```

Les règles pour recoder un bot sont dans le [guide méthodologique](GUIDE_METHODOLOGIQUE.md), section 8.

## Essais

### 1. Bot attentif : donner plus de valeur aux tuiles (23 déc. 2026)

- **Idée :** le bot attentif ne bâtissait presque rien : 14 tuiles sur 30 dans moins de 5 % des parties, et 3,4 arbres seulement de mieux que le joueur familial.
- **Changement :** valeur des tuiles multipliée dans son barème (`ATTENTIVE_TILE_CALIBRATION`).
- **Mesure :** banc commun, 394 parties, mêmes tirages.
- **Résultat :** +10,0 arbres (de +9,3 à +10,6) ; 29 tuiles sur 30 bâties dans plus d'un quart des parties, contre 9.
- **Décision :** gardé. L'ancien réglage reste jouable sous le nom `B3_PRUDENT`.

### 2. Bot attentif : autre valeur des tuiles en 1re vague (23 déc. 2026)

- **Idée :** séparer le réglage de la 1re vague de celui de la 2e.
- **Résultat :** +0,04 à +0,10 arbre, non établi ; à zéro, −3,0.
- **Décision :** abandonné.

### 3. Bot attentif : mémoire interne pour calculer plus vite (24 déc. 2026)

- **Idée :** garder en mémoire la valeur d'une tuile d'un appel à l'autre.
- **Résultat :** la valeur dépend du tirage secret du joueur : la mémoire en faisait passer une part d'un joueur à l'autre. 0,8 % des parties du banc changeaient. Aucune de ses 12 parties témoins ne le voyait.
- **Décision :** retiré à la fusion. Leçon : les parties témoins d'un bot ne voient pas tout.

### 4. Tous les bots : ne plus rejoindre un bâtisseur seul (23 déc. 2026)

- **Idée :** la convention d'appariement n'est pas une règle du jeu ; que vaut le jeu sans elle ?
- **Mesure :** `comparer --reference-bot X --variante-bot X_SANS_APPARIEMENT`, 768 et 1 536 paires.
- **Résultat :** bot attentif −0,03 (de −0,17 à +0,11), non établi ; bot expert −2,46 (de −2,75 à −2,17).
- **Décision :** convention gardée par décision de l'auteur, et mesurable sans elle (`B3_SANS_APPARIEMENT`, `B4_SANS_APPARIEMENT`).

### 5. Bot expert : croire ses partenaires aussi bâtisseurs que le bot attentif (23 déc. 2026)

- **Résultat :** −4,4 arbres (de −6,5 à −2,2) sur 48 parties ; 2,4 tuiles bâties au lieu de 4,9. Chacun compte sur les autres, et personne ne bâtit.
- **Décision :** abandonné.

### 6. Bot expert : examiner 8 poses au lieu de 6, ou peser plus lourd les tuiles (23 déc. 2026)

- **Résultat :** 8 poses : −0,5, non établi. Tuiles plus lourdes : de −0,9 à −1,6.
- **Décision :** abandonné.

### 7. Bot expert : imiter la pose ou le choix de dé du bot attentif (23 déc. 2026)

- **Mesure :** 768 paires sur des tirages neufs.
- **Résultat :** +0,06 (de −0,13 à +0,26) et +0,13 (de −0,09 à +0,35), non établis. Les deux pistes donnaient +0,4 sur les 96 parties qui avaient servi à les chercher.
- **Décision :** abandonné. Leçon : confirmer sur d'autres tirages que ceux de la recherche.

### 8. Bots à recherche : retouches du choix des options et du tri des poses (23 et 24 déc. 2026)

- **Idée :** le bot expert n'examinait que 8 options au plus et triait ses poses sur un seul tirage.
- **Résultat :** au banc de la fusion, B4 −0,1 arbre (de −0,6 à +0,5), non établi ; B5 −1,1 (de −1,6 à −0,7).
- **Décision :** écarté à la fusion : la version d'origine des bots à recherche est gardée.

### 9. Tous les bots : lire la Veillée dans la règle en vigueur (24 déc. 2026)

- **Idée :** pour jouer la règle à l'essai « La Clairière aux Racines », les deux familles ne comptent plus elles-mêmes les joueurs à réunir ni la marge de l'Éveil : elles le demandent au moteur (`bots/veille.py`). Aucun identifiant de carte, aucune information cachée, aucune convention nouvelle.
- **Ce qui change sous la règle à l'essai :** un joueur qui veille d'office garde son pion ; la marge est celle des Gardiens et Nids Enracinés ; les volontaires en surnombre se retirent dans l'ordre universel ; enraciner pendant l'Accalmie ne finit plus la partie, puisque le Bilan a déjà eu lieu. Une fin anticipée simulée se juge avec le même barème que dans le jeu de base (`tests/test_bots_clairiere.py` le verrouille).
- **Ligne de base :** sur le jeu de base, les 649 parties témoins sont identiques, les 58 parties « bots » comprises. Les bots y jouent donc comme avant : tout écart mesuré ensuite vient de la règle.
- **Défaut trouvé en chemin, corrigé :** la première version jugeait une fin anticipée simulée comme une position ordinaire sous la règle à l'essai, alors que le jeu de base lui applique un barème. Le bot attentif n'évitait plus le Sommeil du Patron : 29,0 % de parties finies par cette voie au lieu de 23,6 %, sur 768 paires. Cet écart venait du bot et passait pour un effet de la règle. Indice qui l'a trahi : le bot qui ignore les fins anticipées ne montrait aucun écart. Depuis la correction, la part de Sommeil est la même sous les deux règles. Les 14 premiers tirs de la règle (commit `3aa80ab`) sont donc à écarter ; ils sont rejoués.
- **Décision :** gardé pour mesurer la règle. Rien n'a été ajouté pour pousser les bots vers l'Éveil : chasser une fin anticipée coûte cher au jeu de base (bot « sprinteur » : −7,95 points de forêt). Leçon : après avoir adapté un bot à une règle, comparer d'abord la part de chaque fin anticipée sous les deux règles, objectif par objectif.

### 10. Tous les bots : trois défauts trouvés par la contre-expertise (24 déc. 2026)

- **Qui :** une autre IA a relu l'essai 9, comme le demande l'exigence D5. Verdict : « à corriger ». Les trois défauts ont été reproduits avant d'être corrigés.
- **Défaut 1, la note d'une fin une fois l'Accalmie passée.** Dans le jeu de base, une simulation qui va au bout de l'Accalmie a passé le Bilan : elle juge la position comme une position ordinaire. Sous la règle à l'essai, elle gardait la note de l'arrêt. La même fin recevait donc deux notes selon la règle (74,86 et 61,20 dans le cas signalé). Sur les 1 536 paires du Cœur seul, le bot attentif finissait 389 parties par le Sommeil du Patron au lieu de 397.
- **Défaut 2, la fin déjà acquise.** Quand une partie se prolonge après une fin officielle, l'état que le bot reconstruit porte un rappel de cette fin, daté du tour courant. Sous la règle à l'essai, la note le prenait pour une fin nouvelle et la récompensait à chaque tour. Aucun score officiel n'en dépend, mais le score projeté au Tour 7 en était faussé.
- **Défaut 3, le partenaire simulé du bot expert** envisageait un second Veilleur pour un même joueur, ce que la règle interdit.
- **Corrections :** `bots/valuation.py` et `bots/search.py`. Deux tests verrouillent les défauts 1 et 2 ; ils échouent sur l'ancien code. Jeu de base inchangé : les 649 parties témoins sont identiques.
- **Mesures :** les 15 tirs `clairiere2-…` (commit `5bdee81`) sont à écarter ; ils sont rejoués sous `clairiere3-…`.
- **Leçon :** comparer les deux règles dans chaque parcours de simulation, pas seulement à l'entrée de l'Accalmie ; et regarder ce que fait un bot après une fin officielle avant de lire un score « au Tour 7 ».

### 11. Tous les bots : même décision que la partie s'arrête ou se prolonge (24 déc. 2026)

- **Défaut :** sous la Clairière, un bot ne décidait pas tout à fait pareil selon que la vraie partie s'arrête à la fin anticipée ou qu'une campagne la prolonge jusqu'au Tour 7. Ses simulations s'arrêtaient au Bilan dans un cas, et passaient par l'Accalmie dans l'autre ; la note d'une fin n'était pas la même. Trouvé par le test qui compare le score d'une partie ordinaire à celui du labo.
- **Correction :** un bot se construit toujours ses simulations comme si la partie se prolongeait (`config_de_simulation`). Les mesures, toutes jouées en parties prolongées, ne changent pas ; le jeu v1.0-rc5 non plus (649 parties témoins identiques).

### 12. Relecture d'Antigravity avant la fusion : deux remarques laissées en l'état (25 déc. 2026)

- **Qui :** Antigravity a relu puis fusionné la règle dans `main` (demande de fusion nº 4). Aucun point bloquant ; trois remarques.
- **Remarque corrigée (moteur, pas les bots) :** le compteur d'usage du nouveau Tapir restait à zéro. Il compte désormais les Bilans où le Tapir fait compter les Mammifères sans leur pion. Aucun score n'en dépend ; les 649 parties témoins sont identiques.
- **Remarque laissée, le partenaire simulé du bot expert :** un second Veilleur du même joueur reçoit une forte pénalité (−65) au lieu d'être écarté. C'est le traitement de tous les Veilleurs exclus dans ce modèle ; l'écart ne joue que si aucune autre pose n'est possible.
- **Remarque laissée, le bot attentif et le nouveau Tapir :** quand il pèse l'Enracinement d'un Gardien Actif, le bot attentif estime encore le Tapir comme un Gardien à places, alors qu'il n'en offre plus. Sa pénalité pour enraciner le Tapir est donc mal pesée.
- **Pourquoi laissées :** toute retouche d'un fichier de `bots/` classe « à rejouer » les mesures du registre, dont la campagne rejouée le 25 décembre. Ces deux retouches se feront avec la prochaine révision des bots, mesurées avant et après.

### 13. Quatre adaptations en un jour, puis un barème unifié au gel (26 déc. 2026)

Entrée écrite le 27 décembre par Claude à partir du dépôt, pour que le journal ne s'arrête pas à la Clairière. Les quatre premières lignes sont des adaptations faites par Antigravity ; chacune a son dossier.

- **Dossier 2ter** (`2cb9e01`, puis retouches dans le commit d'adoption `df0c872`) : `docs/ESSAI_REVES_D2TER.md`.
- **Volet 3A** (`e16ce25`) : `docs/ESSAI_PARADE_PISTES_D3A.md`.
- **Volet 3B** (`1cacb1b`) : `docs/ESSAI_REMPARTS_D3B.md`. Défaut trouvé ensuite par deux contre-analyses externes, avec un contrôle placebo : une garde (`has_v3b_options`) changeait le barème des bots dès qu'une option du Volet était allumée, même sans effet à la table. Le bot expert y perdait de 1,1 à 1,2 arbre. Les écarts « avec bonus » de ce dossier sont à lire avec cette réserve.
- **Gel du socle `v1.0-rc`** (`71a3dcf`) : la garde est retirée, le barème générique s'applique toujours. Un test vérifie qu'une option sans effet à la table ne change aucune décision (`test_zero_placebo_options_absentes`).
- **Ce que le gel change, mesuré le 27 décembre :** options éteintes, le moteur rejoue les jeux d'avant à l'identique (591 parties témoins « moteur » sur 591, pour v1.0-rc5, la Clairière seule et le jeu du 26 au soir). Les bots, non : 11 à 16 des 58 parties témoins « bots » de ces jeux changent, surtout chez le bot attentif.
- **Ce qui manque :** le gel a retouché règles et bots dans le même commit, sans mesure avant et après de la seule retouche des bots. Aucun banc à jour pour `labo.py controle`.
- **Suite :** les deux remarques laissées à l'essai 12 (le Tapir pesé par le bot attentif, le second Veilleur du partenaire simulé) sont reprises par la branche `phase0-c1-bots-clairiere`, non fusionnée au 27 décembre.

### 14. Remaniement du candidat : adaptation ciblée aux six options (31 déc. 2026)

Entrée écrite par Claude. Les règles sont décrites dans `docs/REGLES_V1_CANDIDAT_MOTEUR.md` (section 5) et les décisions dans `docs/JOURNAL_DECISIONS_REMANIEMENT.md`. L'auteur a autorisé la retouche directe des bots.

- **Principe :** chaque retouche ne s'active que si l'option correspondante est allumée. Options éteintes, les bots décident exactement comme avant : les 653 parties témoins sont identiques.
- **Le barème commun (`bots/valuation.py`) :** avec deux *Présages* ou le second compteur de l'Éveil, il retient le *Présage* le plus avancé, et bride l'avancée d'un Éveil par la part de palets déjà retirés.
- **Le bot attentif (`bots/agents.py`) :** il lit le *Présage* de la bonne famille (une Parade proche du Seuil ne vaut une prime que sous un Éveil, un Rêve que sous un Sommeil), reconnaît les deux Jumelles, et reçoit une prime modeste pour poser un pion chez lui devant une machine quand le Piège se tend sur demande (`_prime_appel_piege`).
- **Les états reconstruits (`bots/beliefs.py`, `engine/core.py`) et les clés de recherche (`bots/search.py`) :** ils portent le second *Présage* et le compteur de palets.
- **Le joueur par anticipation (`bots/famille3.py`) :** aucune retouche. Il déroule ses parties avec le vrai moteur, donc avec les règles allumées.
- **Sans Tenir :** aucune retouche, la question n'est plus posée.
- **Ce que les bots ne savent pas faire :** le bot attentif ne se sert pas de la Harpie féroce (constat du 31 décembre sur 66 départs : aucun Oubli par cette Carte) ; ce défaut précède le remaniement. Aucun bot ne vise délibérément le second compteur de l'Éveil. La prime d'appel du Piège est un réflexe, pas un calcul : elle ne tient pas compte de ce que les autres joueurs demandent au même tour.
- **Mesure avant et après :** les mesures du registre faites avant ce commit valent pour le candidat scellé. Le jeu remanié se mesure avec les bots de ce commit des deux côtés.


### 15. La protection du Gardien : ce que les bots en font (31 déc. 2026)

**Pourquoi.** L'auteur a décidé de mesurer une règle nouvelle, éteinte par défaut : un Défenseur retenu un tour sur un Gardien bâti compte double au tour suivant, et, en mode avancé, chaque protégé d'une Parade réussie avance le *Présage* d'Éveil (`docs/REGLES_V1_CANDIDAT_MOTEUR.md`, section 6). Sans adaptation, aucun bot ne jouerait ces poses. Options éteintes, rien ne change : les 653 parties témoins sont identiques.

**Ce qui a été fait.**
- **Table attentive et famille heuristique** (`bots/agents.py`). Trois notes nouvelles : la mise sous protection (`PRIME_PROTEGER`, pour un pion qui n'a ni Parade à compléter ni menace proche), le maintien du protégé sur sa Carte, et sa sortie, notée seulement quand il tient la Parade en comptant double. En première vague, posée à l'aveugle, seul le gouverneur du Gardien se présente ; en seconde vague la mise est « En réflexion », et la passe de confirmation laisse l'emplacement au Peuple le mieux placé dans l'ordre universel. Ce sont des conventions de bots, pas des règles.
- **Réglage, sur les graines d'exploration** (394 parties par essai, `B3_ATTENTIF`, jeu remanié). Sans compteur : 55,5 % d'Arbres sauvés sans la règle, 55,4 à 55,6 % avec, selon la note. Avec le compteur à « joueurs moins un » : 56,3 % sans prime de construction, 55,5 à 55,8 % quand on pousse le bot à bâtir pour l'Éveil. Bâtir un Gardien de plus par partie coûte à ce bot environ un point et demi. Les primes retenues n'ajoutent donc **aucune incitation à bâtir** (`PRIME_BATIR_POUR_PROTEGER = 0`, `PRIME_BATIR_POUR_EVEIL = 0`).
- **Bots à recherche** (`bots/search.py`, `bots/valuation.py`). La présélection des poses ajoute les mises sous protection, le maintien et les sorties du protégé. Le barème commun compte un Défenseur sous protection comme l'inverse d'un Défenseur couché, et lit l'Éveil qui se prépare : un demi-cran par Défenseur sous protection, un cinquième par emplacement libre.
- **Joueur par anticipation** (`bots/famille3.py`). Ce bot range ses poses par familles de coups, puis déroule la partie jusqu'au bout. Un premier jet de la campagne 2 l'avait laissé sans famille pour la protection : il bâtissait 2,4 Gardiens par partie et ne se mettait sous protection qu'une fois toutes les trente parties. Corrigé avant les tirs retenus : la mise sous protection prend la famille `M_VEILLE`, inemployée sur le candidat ; la sortie du protégé compte pour deux dans la Parade de sa menace et ne se fait que pour elle ; « rester » est le choix par défaut de qui n'a plus que son protégé à jouer. Mêmes conventions contre les doublons que les autres bots.
- **Recettes de contrôle** (`bots/routines_externes.py`) : `C_PROTEGE_CYCLE`, `C_PROTEGE_LIBRE` et leur témoin `C_BATISSEUR_GARDIENS`, avec une convention de tour pair ou impair pour ne jamais viser à deux le même emplacement.

**Variante du marqueur gardé (même jour, après la campagne 2).** Le marqueur rentre en main et se garde jusqu'à une Parade réussie. La table attentive le joue quand il fait la Parade, ou quand une Parade déjà tenue lui vaut un cran d'Éveil ; elle ne le dépense pas pour rien quand aucun *Présage* ne le compte. Les bots à recherche reçoivent les poses « avec marqueur » de leurs deux meilleures parcelles ; le barème compte un marqueur détenu comme un Défenseur sous protection. Le joueur par anticipation ne joue le marqueur que sur sa menace. La recette `C_PROTEGE_CYCLE` joue son marqueur avec toute pose voulue, et cesse de se mettre sous protection quand les marqueurs et les protégés de la table couvrent le reste du Seuil.

**Second défaut du joueur par anticipation, trouvé en lisant la campagne 3.** Quand il ne manquait qu'un point à sa Parade, ce bot rangeait la pose de son protégé parmi les poses sans objet, comme un Duel gaspillé : il n'envoyait son protégé que lorsqu'il manquait exactement deux points, et ratait la plupart de ses crans. Ses fins par l'Éveil des campagnes 2 et 3 (premier jet) sont donc des planchers. Corrigé : quand un *Présage* d'Éveil compte les protégés, la pose du protégé qui tient la Parade passe en tête des poses de Parade. Options éteintes, rien ne change.

**Ce que les bots ne savent pas faire.**
- `B4_EXPERT` regarde un tour devant lui. Bâtir, protéger, sortir, parer : ce plan en quatre tours lui échappe en grande partie. Il bâtit 0,3 à 0,4 Gardien par partie et se met sous protection une fois toutes les quatre parties. Son faible usage de la règle dit donc autant son horizon que la règle. Le joueur par anticipation, lui, déroule la partie entière et joue la règle.
- Les partenaires simulés dans la recherche ne se mettent jamais sous protection.
- Aucun bot ne garde un protégé en réserve pour une attaque précise du Cœur : il sort dès qu'il sait tenir une Parade.

### 16. Le mini-plateau des fins anticipées : rien n'est encore appris (1er janv. 2027)

**Pourquoi.** L'auteur a décidé d'écrire dans le moteur le jeton spécial, les pions Oubli et le mini-plateau (`docs/REGLES_V1_CANDIDAT_MOTEUR.md`, section 7), en options éteintes par défaut. Cette première étape n'adapte aucun joueur simulé. Options éteintes, rien ne change : les 653 parties témoins sont identiques.

**Ce qui a été fait.** Une seule retouche, sans effet sur les décisions : l'état que les bots à recherche reconstruisent depuis une observation (`bots/beliefs.py`) reprend désormais `fins`, pour que leurs parties imaginées suivent les mêmes règles que la vraie.

**Ce que les bots font de la règle, sans l'avoir apprise.**
- La pose d'un jeton a la même forme que la sortie d'un Défenseur protégé (pose en forêt à cinq éléments, le dernier nommant le Gardien) : tous les bots la jouent donc avec leurs réflexes de la protection, pour qui « le protégé compte double ».
- Les bots à recherche et le joueur par anticipation déroulent la partie avec les nouvelles règles : ils voient les fins par le mini-plateau et les pions Oubli qui s'épuisent.

**Ce que les bots ne savent pas faire.**
- Lire la défense d'un jeton déjà posé : leurs calculs à vue comptent les Défenseurs et les protégés, pas les jetons.
- Viser les zones : aucune prime pour une Parade avec jeton, ni pour un Oubli, quand le mini-plateau est en jeu.
- Surveiller la zone A, c'est-à-dire éviter de perdre le palet de trop.
- Économiser les pions Oubli, ou éviter de servir un Rêve sur une case sans pion (la table attentive et les recettes ne le voient pas).
- Compter les jetons qui restent à leur Peuple.

### 17. Le mini-plateau : l'essentiel appris, et quatre recettes de contrôle (1er janv. 2027)

**Pourquoi.** L'auteur a adopté « deux jetons par Carte Gardien » et demandé la suite : recettes de contrôle, puis campagne. Une campagne jouée par des joueurs qui lisent mal un jeton posé mesurerait leur maladresse, pas la règle.

**Ce qui a été fait.** Tout est gardé par les options : éteintes, aucune décision ne change (653 parties témoins identiques).
- **Défense d'un jeton posé.** La table attentive et les bots à recherche (`bots/agents.py`), le joueur par anticipation (`bots/famille3.py`) et les recettes (`bots/routines_externes.py`) comptent `+2` par jeton spécial déjà posé sur une parcelle.
- **Viser l'Éveil.** Avec le mini-plateau, la prime « ce protégé qui pare fait avancer l'Éveil » s'applique au jeton tant que la fin Éveil est ouverte et que sa zone n'est pas pleine ; elle reprend telle quelle la prime de l'essai 15.
- **Les recettes posent leur jeton où elles le veulent** : le jeton part seul sur la parcelle choisie, le Défenseur reste pour l'autre vague.
- **Quatre recettes de contrôle**, sans numéro de Carte (les Cartes sont reconnues par leur famille et leur lien) :
  - `C_CHAINE_SOBRE` : consignes à la chaîne, mais la table cesse de bâtir à deux Gardiens ;
  - `C_REVES_SECRET` : les seconds pions bâtissent les Rêves ; quand le dé de ma machine secrète tombe sur la case d'un Rêve en jeu qui peut encore Oublier, mes deux pions y vont (les Oiseaux choisissent le dé qui le permet) ;
  - `C_REVES_COMPLET` : la même, plus les deux Rêves chercheurs servis par les Peuples de leur lien, et le Gardien à Oublis bâti d'abord ;
  - `C_MIXTE` : deux Gardiens à la chaîne, puis la recette de Rêves complète.

**Premier regard (197 tables, graines d'exploration, réglages provisoires).** Fins anticipées et Arbres sauvés : table attentive 5 % et 57 % ; chaîne sans plafond 10 % et 42 % ; chaîne sobre 14 % et 44 % ; Rêves sur secret 12 % et 56 % ; Rêves complète 14 % et 57 % ; mixte 10 % et 43 %. Aucune fin avant le Tour 5.

**Ce que les bots ne savent toujours pas faire.** Surveiller la zone A ; économiser les pions Oubli ; compter les jetons qui restent sur une Carte ; choisir entre bâtir un Gardien de plus et garder un pion en forêt.

### 18. Les tables à projet : les recettes des sondes, reprises geste pour geste (1er janv. 2027)

**Pourquoi.** La première vague de la campagne (14 tirs `mp1-*`) a montré que les recettes de Rêves de l'essai 17, écrites comme de simples automates, étaient bien plus faibles que celles des sondes locales : 17 % de fins et 56 % d'Arbres sauvés pour la recette complète, contre 45 % et 66 % dans la sonde. Une campagne jouée avec la version faible aurait conclu à tort que le Sommeil résiste.

**Ce qui a été fait.** Un nouveau module, `bots/surcouches.py` : une table à projet est un joueur du panel, plus quelques gestes qui prennent la main quand ils s'appliquent. C'est la forme exacte des sondes. Cinq profils, inscrits au panel, sans numéro de Carte :
- `S_REVES_SIMPLE` et `S_REVES_COMPLET` : la recette de Rêves par-dessus `C_APPEL_PIEGE` (chantier par paires fixes, Tambour des Humains, deux pions sur le Rêve de ma case secrète ; la complète ajoute les Rêves chercheurs, le Rêve poussé hors de la dernière case, le Gardien à Oublis et les deux Nids à Oublis) ;
- `S_MIXTE` : la recette de Rêves complète par-dessus `C_CHAINE_SOBRE` ;
- `S_EVEIL` : la table attentive qui vise l'Éveil (deux Gardiens bâtis aux Tours 1 et 2, un pion en consigne dès que possible, le jeton joué là où elle aurait posé un pion) ;
- `S_SOMMEIL` : la table attentive qui joue la recette de Rêves complète. Ce profil est nouveau ; les quatre autres viennent des sondes.

Les parties témoins n'incluent pas ces profils, comme pour les recettes : 653 parties identiques.

**Contrôle.** Sur les 197 tables d'exploration et le réglage provisoire, les profils repris redonnent les chiffres des sondes : Rêves simple 25 % de fins et 61 % d'Arbres, Rêves complète 45 % et 66 %, mixte 34 % et 57 %, table qui vise l'Éveil 18 % et 56 %.

**À retenir.** Les automates `C_REVES_SECRET`, `C_REVES_COMPLET` et `C_MIXTE` de l'essai 17 restent inscrits, mais ce sont des versions simplifiées : pour juger la résistance du Sommeil, lire les profils `S_*`.

### 19. Le joueur à projet et les recettes durcies (1er janv. 2027)

**Pourquoi.** La première campagne comparait des recettes écrites pour une fin à un « meilleur joueur » (`B6_ROLLOUT`) à qui personne n'avait appris à en viser une. L'auteur l'a relevé. Il a donné son go pour apprendre les deux fins au meilleur joueur et pour écrire une recette d'Éveil aussi travaillée que celle des Rêves, avant de conclure sur les règles.

**Ce qui bridait `B6_ROLLOUT`.** Il juge un coup en déroulant la partie jusqu'au bout, mais la politique qui joue ces parties imaginées ne tenait aucun plan, croyait encore qu'un Rêve Oublie sur une case sans pion, et laissait les pions libres se poser au hasard pendant la confirmation. Poser simplement les gestes de la recette de Rêves par-dessus lui le menait déjà de 63,6 à 66,6 % d'Arbres sauvés.

**Ce qui a été fait.**
- **`bots/projet.py`, les joueurs `B7_*`.** Même principe que `B6_ROLLOUT`, mais les parties imaginées sont celles d'une table qui suit une `Conduite` : parer d'abord sa machine secrète, garder la parcelle où un pion évite le plus de pertes, compléter la Parade d'un partenaire pendant la confirmation, bâtir à deux selon des paires fixes, tendre des Pièges, pousser un Rêve vers une case qui a encore un pion. Deux plans : `SOMMEIL` (Nids et Rêves tôt, mes deux pions sur le Rêve de ma case secrète) et `EVEIL` (la même chose, plus deux Gardiens, des consignes à tour de rôle, et le jeton joué sur la Parade la plus sûre).
- **`B7_CHOIX`** compare les deux plans au début de chaque tour, sur les mêmes mondes et à partir de ce que toute la table voit : tous les sièges arrivent au même choix sans se parler. C'est désormais le **meilleur joueur**. `B7_SOMMEIL` et `B7_EVEIL` gardent le même plan du premier au dernier tour. `B7_*_SEC` jouent la conduite par habitude, sans anticiper.
- **Recettes durcies** (`bots/surcouches.py`) : `R_REVES`, `R_EVEIL`, `R_JETONS` par-dessus un automate, `T_SOMMEIL` et `T_EVEIL` par-dessus la table attentive. Gestes nouveaux : parer sa machine avant de bâtir, bâtir aussi les autres Nids, pousser un Rêve vers un pion, consignes à tour de rôle, jeton posé chez un partenaire pendant la confirmation.
- Réglages : recherche locale sur la politique seule (environ 200 parties par seconde), répétitions 10 à 17 des graines d'exploration, vérifiée sur 30 à 35. Les mesures de campagne utilisent les répétitions 0 à 2.

**Contrôles.** Hors du jeu candidat, `B7_CHOIX` joue coup pour coup comme `B6_ROLLOUT`. Décision inchangée quand on rebat les tirages cachés des partenaires ; même plan pour tous les sièges ; symétrie par rotation et par miroir. 653 parties témoins identiques, les nouveaux profils n'y entrent pas.

**Résultat** (197 tables ; zone A égale au nombre de joueurs, zone B de 5, zone Éveil de 2, zone Sommeil de 5, cinq pions) :

| | Arbres sauvés, fins coupées | Arbres sauvés, avec les fins |
| --- | --- | --- |
| `B6_ROLLOUT` | 63,1 % | 63,6 % |
| `B7_CHOIX` | 73,4 % | 74,8 % |
| Table attentive | 57,5 % | 57,8 % |
| `T_SOMMEIL` | 65,8 % | 66,8 % |
| `R_REVES` | 64,1 % | 66,7 % |
| `R_EVEIL` | 59,2 % | 62,6 % |

**À retenir.**
- Dix points séparent l'ancien et le nouveau meilleur joueur. Toute conclusion qui reposait sur « la recette fait jeu égal avec le meilleur joueur » est caduque.
- La chaîne de la première campagne (`C_CHAINE_SOBRE`, 14 % d'Éveil) était une mauvaise recette d'Éveil. La recette durcie l'obtient près d'une fois sur deux au même réglage : l'Éveil ne « résistait » qu'à une recette maladroite.
- `B7_*` est une borne haute : il calcule en moyenne des dés ce qu'aucune table ne calcule. Pour une table réelle, regarder aussi `T_*`.

**Suite.** Joueurs et recettes sont gelés au commit `45851a4`. Ce qu'ils donnent à chaque réglage, et sur des parties neuves : `docs/CAMPAGNE_2_MINI_PLATEAU.md`.

**Ce que les bots ne savent toujours pas faire.** Changer de plan en cours de tour ; compter les jetons restés sur une Carte ; choisir quel Gardien bâtir selon son pouvoir ; viser une fin à une exacte place près.

## Les Présages et les Cartes à l'essai (2 janvier 2027)

**Pourquoi.** Deux séries de mesures ont déjà été jetées parce que les joueurs simulés ignoraient une règle nouvelle. Les effets de `docs/REGLES_V1_CANDIDAT_MOTEUR.md`, section 8, ajoutent deux poses, une décision d'épargne et onze textes : sans rien changer, aucun joueur ne perchait, ne berçait, ni ne donnait de valeur aux jauges.

**Ce qui a été fait.** Un savoir commun, `bots/presages.py`, inactif tant que ces règles sont éteintes (653 parties témoins identiques) :
- percher son jeton sur la case de sa machine secrète quand la Parade y est acquise, ou à un pion près en 1re vague ; bercer sa machine quand un Rêve servi, ou la Ruche, va l'Oublier ;
- la vraie valeur d'un jeton (La Haute Futaie), la Fosse, le Défenseur de la Matamata dans la Défense visible ;
- pour une Carte qui déploie des forces n'importe où, regarder d'abord les parcelles où cela change une Percée en Parade ;
- pour la table attentive, une valeur en Arbres à l'avance prise sur les jauges ouvertes ;
- pour `B7_*`, L'Alliance : compléter autour d'un jeton le Peuple sauvage ou onirique qui manque.

**Recettes d'abus.** `R_PRESAGES` (automate) et `T_PRESAGES` (table attentive) jouent tout pour les deux *Présages* tirés : Piège à chaque Accalmie pour Le Reflux et La Fosse, jeton toujours perché, machine toujours bercée, pion épargné jusqu'à ce que deux machines se trouvent sur la case.

**Ce qu'ils ne savent pas faire.** Lire un message : pour eux, un jeton perché ou un Tambour posé ne dit rien de plus que ce qu'ils voient. Le Perchoir et La Berceuse seront donc sous-estimés. Ils bâtissent encore les Gardiens dans l'ordre des numéros : les derniers (Ara, Téju, Colibri) sont rarement *En jeu*. D'où l'option de mesure `gardiens_deja_batis`.
