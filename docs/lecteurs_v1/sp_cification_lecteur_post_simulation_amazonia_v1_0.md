# Spécification du Lecteur d'Interprétation Post-Simulation — *Amazonia : Dernier Rempart* (v1.0)

L'architecture ci-dessous spécifie un module Python indépendant d'interprétation post-simulation (`lecteur_amazonia_v1.py`), conçu en chambre étanche à partir des seules règles consolidées v1.0, du contrat `FactJournal` (et de ses trois protocoles de laboratoire P1, P2, P3) et des 58 réponses + 4 points `?` du référentiel d'auteur (`amazonia_intentions_reponses_2026-12-29_1106.md`).

Son principe directeur est la **séparation stricte entre mesure descriptive et jugement normatif** :
- Seuls les repères chiffrés formulés par l'auteur (`LR-O1`, `TOU-3`, `CAR-1.d`) et les exclusions logiques absolues (`LR-04`, `LR-05`) déclenchent un drapeau de franchissement.
- Tout le reste est restitué sous forme de distributions continues d'Arbres debout (sans taux de victoire binaire), de contrastes appariés sur mêmes graines et de profils comparatifs entre familles de joueurs simulés, en laissant intacts les 4 points `?` (`DEC-1.e`, `VER-1.c`, `VER-3.d`, `LR-O6`), les 245 items `Non renseignés` et la liberté créative totale sur la portée et les twists des Grandes Cartes (`ZL-01`).

---

## 1. Table de traçabilité aux intentions d'auteur (58 items traités + 4 `?`)

Légende des statuts d'observabilité utilisés dans le lecteur :
- **`SIM-SOLIDE`** : fait mécanique ou statistique établi directement par `FactJournal` et les protocoles P1–P3 (sous réserve de la représentativité des bots, traitée en Partie 3).
- **`SIM-SIGNAL`** : proxy comportemental utile comme signal d'alerte, mais dépendant des heuristiques simulées et demandant confirmation humaine.
- **`HUMAIN-SEUL`** : dimension émotionnelle, cognitive, sociale, rédactionnelle ou temporelle réelle inaccessible aux simulations, routée vers le protocole de micro-essais (Partie 4).
- **`NEUTRE / ZÉRO-SEUIL`** : point ouvert (`?`), incompris (`TOU-4.e`), explicitement dédramatisé (`COO-2.a`) ou protégé contre tout garde-fou (`ZL-01`) ; affiché à titre purement descriptif ou exclu de toute pénalité.

*(Les 245 items facultatifs `Non renseignés` sont enregistrés comme points ouverts : le lecteur n'y attache aucun capteur normatif ni préférence implicite. Les estimations comportementales des lignes `SIM-SIGNAL` varient selon la famille de bots observée.)*

| Code | Intention d'auteur (fidélité verbatim / option) | Observabilité | Capteur(s) du lecteur / Motif de réserve aux tests humains |
| :--- | :--- | :--- | :--- |
| **`PRO-1`** | Sentiment d'avoir sauvé des arbres ; espoir d'en sauver davantage et de vivre une expérience renouvelée en changeant de stratégie, Peuple ou combinaison | `SIM-SIGNAL` + `HUMAIN-SEUL` | `M2.1` (marge de progression de `ratio_score` entre `B1` et `B4/B6`), `M6.1` et `M1.6` (renouvellement des profils de coups selon les cercles). Le ressenti de fierté et l'envie de rejouer relèvent de `HUMAIN-SEUL`. |
| **`PRO-2`** | Jeu expert pour joueurs motivés, disponibles pour au moins 1 h 30 | `SIM-SIGNAL` + `HUMAIN-SEUL` | `M3.1` (gradient de compétence `B4/B6 − B1`, densité de vraies décisions), `M3.3` (volume de gestes et décisions). La durée réelle en minutes ($\ge 90\text{ min}$) est réservée à `HUMAIN-SEUL` (aucune conversion artificielle gestes $\rightarrow$ secondes). |
| **`VIC-1`** | Belle victoire = bonnes solutions + grosses menaces parées ; déception aux extrêmes (trop d'arbres perdus sans grosse erreur ; trop d'arbres sauvés sans choix difficiles) | `SIM-SIGNAL` + `HUMAIN-SEUL` | `M2.2` croise `ratio_score` avec le regret contrefactuel P2 : détecte les « défaites punitives sans erreur » (`ratio_score` bas malgré regret $\approx 0$ chez `B4/B6`) et les « promenades sans dilemme » (`ratio_score` haut même chez `B1` ou à faible enjeu P2). Le sentiment de maîtrise stratégique reste `HUMAIN-SEUL`. |
| **`VIC-2`** | Pas de défaite, uniquement des victoires plus ou moins réussies | `SIM-SOLIDE` | Contrainte d'architecture `M0` : interdiction de tout booléen `victoire/défaite` et de tout `% de victoire` ; lecture exclusive par distributions de `score_final` et `ratio_score`. |
| **`VIC-3`** | Décompte final retenu comme « Un degré de réussite » | `SIM-SOLIDE` | `M2.1` : courbes de quantiles continus (`min, P05, P10, P25, P50, P75, P90, P95, max`) de `score_final` et `ratio_score`. |
| **`VIC-3.c`** | Compteur d'arbres lisible tout du long ; le final n'agit que via la Repousse anticipable (pas de renversement sauf inattention) | `SIM-SOLIDE` + `HUMAIN-SEUL` | `M2.3` : part du score issue de `conversions_effectives`, corrélation de rang entre `sum(arbres_avant_repousse)` et `score_final`, et symboles perdus faute de souches (`symboles_repousse − conversions_effectives`). L'inattention visuelle humaine relève de `HUMAIN-SEUL`. |
| **`VIC-4.d`** | Table mal partie pouvant revenir vers un score probablement moyen | `SIM-SOLIDE` | `M2.4` : matrice de transition entre le quartile d'arbres debout fin Tour 3 et les quantiles finaux de `ratio_score` (vérifie que le quartile inférieur à T3 peut remonter en zone médiane). |
| **`VIC-4.e`** | Table bien partie pouvant mal finir (plus d'enjeux sur la fin) ; arbres sauvés tôt précieux mais jamais sanctuarisés | `SIM-SOLIDE` | `M2.4` : profil des pertes par tour $t=1..7$ (croissance des enjeux en fin de partie), distribution finale après bon départ T3 + mauvaise fin, et taux d'exposition/perte tardive (T5–T7) sur les rangs 4 et Cœur intacts à T4. |
| **`TOU-1.d`** | Un seul tour peut-il décider de la partie ? $\rightarrow$ **Non** | `SIM-SOLIDE` | `M2.5` : indice de concentration maximale des dégâts sur un seul tour $\max_t \Delta P_t / \sum_t \Delta P_t$ et part de variance de `ratio_score` expliquée par un tour isolé. |
| **`TOU-1.e`** | Un tour où presque rien ne se passe $\rightarrow$ **Défaut** | `SIM-SOLIDE` + `HUMAIN-SEUL` | `M2.6` : détecteur de « tours mécaniquement creux » (0 jeton Machine arrivé à l'Assaut ou 0 combat/oubli résolu ET 0 construction/enracinement/avance de Présage). La tension ressentie malgré peu d'impacts reste `HUMAIN-SEUL`. |
| **`TOU-3`** | Majorité de fins Tour 7 (`> 50 %`) ; fins anticipées difficiles et relativement exceptionnelles (`15 %` à `35 %` chacune pour une table de bons joueurs) | `SIM-SOLIDE` | `M2.7` : proportions de `DECOMPTE_FINAL`, `TRIOMPHE_EVEIL` et `TRIOMPHE_SOMMEIL` chez `B3`, `B4`, `B6`, mesurées **à la fois** sur la campagne naturelle globale (394 départs) et **conditionnellement** à la famille de Présage tirée (`EVEIL` vs `SOMMEIL`). |
| **`TOU-3.e`** | À 4 joueurs sans carte centrale $\rightarrow$ **Le même jeu** | `SIM-SOLIDE` | `M2.8` : comparaison à difficulté et famille de bots constantes entre les 3 cercles 4J purs (`presage_id = null`) et les autres cercles 4J (`ratio_score`, densité de décisions, rythme de construction). |
| **`TOU-4`** | Carte centrale = **Exploit exigeant**, quête annexe servant à sauver davantage d'arbres, stratégie long terme posée tôt plutôt que bifurcation opportuniste | `SIM-SOLIDE` + `SIM-SIGNAL` | `M2.7` : gain net d'arbres sauvés grâce à l'arrêt anticipé via `projected_t7` (`ratio_score − ratio_score_t7`), écart de déclenchement `B4/B6` vs `B0/B1` (exigence), tour du 1er avancement et taux/tour de construction + enracinement de la Tuile jumelle (planification précoce vs opportunisme tardif). |
| **`TOU-4.e`** | Les 9 Seuils atteints aussi souvent ? $\rightarrow$ *« Je ne comprends pas la question. »* | `NEUTRE / ZÉRO-SEUIL` | `M2.7` : affichage purement descriptif par `presage_id` (`#01..#29`), **interdiction** de calculer un écart-type punitif ou d'exiger l'équiprobabilité des 9 Présages. |
| **`DEC-1`** | Vraie décision = conséquences réelles sur le score final **et/ou** ouvre de nouvelles possibilités **et/ou** alternative à implications très différentes | `SIM-SOLIDE` | `M3.1` (Protocole P2) : mesure conjointe de l'amplitude d'effet sur `ratio_score` (`ImpactScore`) **et** de la divergence d'état futur du plateau (`DivergenceTrajectoire` sur arbres, tuiles construites et issue), respectant le « et/ou » verbatim. |
| **`DEC-1.d`** | Un choix évident $\rightarrow$ **Défaut** | `SIM-SOLIDE` | `M3.1` (Protocole P2) : identifie un « choix évident » lorsqu'une option domine quasi tous les avenirs $K$ avec un écart net **et** que le témoin naïf `B1_DEBUTANT` choisit déjà cette même option (distinguant ainsi l'évidence triviale de la trouvaille tactique d'expert). |
| **`DEC-1.e`** | Choix dont on ne saura jamais la justesse $\rightarrow$ **`?` (point ouvert)** | `NEUTRE / ZÉRO-SEUIL` | `M3.1` : mesure descriptive du taux d'inversion d'ordre entre options selon les tirages futurs $k \in \{1..K\}$, restituée sans qualification positive ni négative. |
| **`DEC-4.d`** | Un Protecteur doit-il pouvoir se tromper lourdement ? $\rightarrow$ **Selon contexte** | `SIM-SOLIDE` | `M3.1` : ventilation de l'écart contrefactuel maximal (`Falaise = max − min`) par `context` (`TENIR_COUTE_QUE_COUTE`, `WAVE1`, `WAVE2`, `CAND_ACCALMIE`, `CAND_XX_...`) et par `tour`, sans seuil global couperet. |
| **`COO-2.a`** | Un lien resté inerte toute une partie $\rightarrow$ **Pas grave** | `NEUTRE / ZÉRO-SEUIL` | `M4.1` : statistique contextuelle uniquement ; **interdiction formelle** de lever une alerte lorsqu'un lien a 0 tuile construite sur une partie. |
| **`COO-3`** | Joueur aguerri orientant les choix paravents ouverts $\rightarrow$ **Acceptable sous condition** | `SIM-SIGNAL` + `HUMAIN-SEUL` | `HUMAIN-SEUL` pour la dynamique sociale autour de la table. `M4.3` fournit un garde-fou structurel (`SIM-SIGNAL`) : part du levier décisionnel total P2 verrouillée *paravents fermés* (`2_POSE`, inattaquable par un leader oral) vs *paravents ouverts* (`3_OUVERTURE_ASSAUT`, `4_CLOTURE`). |
| **`COO-3.e`** | **Victoire collective indistincte** (plutôt que partie à héros) | `SIM-SIGNAL` + `HUMAIN-SEUL` | `M4.2` (Protocole P3) : dispersion inter-sièges de l'impact d'ablation d'un joueur (remplacement d'1 siège expert par `B1`) et test « 1 Expert + $(N-1)$ Débutants ». Le ressenti d'œuvre commune relève de `HUMAIN-SEUL`. |
| **`CAR-1`** | Grande Carte réussie = (1) moteur / choix d'investissement, (2) twist / surcharge originale à potentiel stratégique, (3) fort ancrage thématique | `SIM-SOLIDE` + `HUMAIN-SEUL` | `M5.1` & `M5.2` (Protocole P1) : mesure l'investissement ($\Delta_{\text{alloc}}$ et entonnoir construction $\rightarrow$ activation $\rightarrow$ enracinement) et le potentiel stratégique (écart d'exploitation `B4/B6` vs `B1`). L'ancrage thématique (3) relève exclusivement de `HUMAIN-SEUL`. |
| **`CAR-1.d`** | Les deux profils existent, mais **au moins 1 carte rare et marquante par configuration de table** | `SIM-SIGNAL` | `M5.3` : projection des 30 cartes dans le plan `(rareté de construction, ampleur d'effet par partie construite)` et audit des 197 `circle_id` pour repérer les tables composées uniquement de cartes fréquentes à petit effet unitaire. |
| **`CAR-2.f`** | Fourchette de valeur apportée à la table relativement restreinte (ni très peu, ni très grande valeur), mais pas trop stricte pour préserver la diversité | `SIM-SOLIDE` | `M5.2` (Protocole P1) : classement continu des 30 cartes selon $\Delta_{\text{total}}(c) = \text{ratio\_score}(\text{active}) - \text{ratio\_score}(\text{muette\_connue})$ avec intervalles d'incertitude appariés, isolant les queues basse et haute sans couperet rigide. |
| **`CAR-2.g`** | Carte ne brillant qu'à certaines tailles de table $\rightarrow$ **Acceptable sous condition** (préfère éviter sauf intérêt d'originalité ou d'équilibrage) | `SIM-SOLIDE` | `M5.2` : calcul de $\Delta_{\text{total}}(c \mid N)$ et du taux de construction par taille $N \in \{3,4,5,6\}$ ; signale les fortes amplitudes inter-tailles pour arbitrage éditorial explicite (et non comme défaut automatique). |
| **`CAR-4`** | Ouvert aux effets en chaîne, **mais** l'information secrète vue sous paravent ne doit pas devenir caduque lors de l'Assaut du fait d'un effet de résolution intervenant sur la résolution elle-même | `SIM-SOLIDE` | `M3.2` : suivi individuel de chaque `PIOCHE_MACHINE_SECRETE` (`1_ECOUTE`) jusqu'à sa résolution en `3_OUVERTURE_ASSAUT`, séparant les modifications choisies par le piocheur, les effets d'Ouverture subis et les **invalidations intra-Assaut** (changement de case, de parcelle cible ou d'état de défense en cours d'Assaut `cases 1→6`). |
| **`PEU-1`** | Asymétrie réussie = expérience réellement différente, envie d'essayer les autres, complémentarité/synergie, contribution équitable au collectif | `SIM-SOLIDE` + `HUMAIN-SEUL` | `M6.1` (distance entre signatures d'actions des 6 Peuples), `M6.2` (contribution marginale équilibrée sur les 197 cercles et synergies de paires voisines). L'envie subjective d'essayer les autres Peuples est `HUMAIN-SEUL`. |
| **`PEU-1.e`** | Entre Peuples : **Peser autant ET S'amuser autant** | `SIM-SOLIDE` + `HUMAIN-SEUL` | « Peser autant » : `M6.2` (effet marginal par Peuple et ablation de siège P3). « S'amuser autant » : `HUMAIN-SEUL` (approché en `SIM-SIGNAL` par le volume de décisions non triviales par Peuple `M3.1`). |
| **`PEU-1.f`** | Un Peuple plus exigeant à jouer $\rightarrow$ **Toléré** | `SIM-SOLIDE` | `M6.3` : écart de performance $\Delta_{\text{skill}}(p) = \text{ratio\_score}(p \mid B4/B6) - \text{ratio\_score}(p \mid B1)$, affiché comme indice d'exigence descriptif sans alerte négative. |
| **`PEU-1.g`** | Un Peuple dont le secteur souffre davantage par nature $\rightarrow$ **À éviter** (*« avec une marge de tolérance »*) | `SIM-SOLIDE` | `M6.4` : écart intra-partie entre la survie d'arbres avant Repousse du secteur de $p$ et la moyenne de sa table, plus taux de `secteurs_rases[p]`, présenté en quantiles pour apprécier la marge de tolérance. |
| **`PEU-3`** | 3 à 6 joueurs = **Des jeux différents assumés** ; constants : difficulté, intérêt stratégique, apport équilibré de chaque Peuple ; variables : durée, combinatoire de synergies | `SIM-SOLIDE` | `M6.5` : contrôle d'invariance inter-tailles ($N=3,4,5,6$) sur `ratio_score` (difficulté), l'impact décisionnel P2 par joueur/tour (intérêt stratégique) et le poids des Peuples ; variation de volume d'opérations et de variance inter-cercles admise sans pénalité. |
| **`LIG-1`** | Table physique et BGA $\rightarrow$ **Deux expériences sœurs** | `HUMAIN-SEUL` + `SIM-SOLIDE` | Séparation dans le rapport (Partie 4) entre indicateurs de table physique (comptabilité manuelle `M3.3`) et indicateurs propres à BGA. Le ressenti ergonomique comparé relève de `HUMAIN-SEUL`. |
| **`LIG-2`** | En direct et en différé $\rightarrow$ **Deux façons de jouer, jugées séparément** | `SIM-SOLIDE` + `HUMAIN-SEUL` | `M3.4` : diagnostic spécifique au **différé BGA** fondé sur `decisions.fenetre_simultanee == false` (nombre d'arrêts séquentiels individuels par partie, par carte et par enjeu P2), jugé à part du jeu en direct. |
| **`LIG-2.b`** | Aucune messagerie pour négocier $\rightarrow$ **Pilier de l'expérience** | `SIM-SOLIDE` | Garanti nativement par l'absence de canal de communication entre bots et évalué par `M4.1` (Protocole P3 : valeur créée par la lecture silencieuse des poses). |
| **`VER-1`** | Pire partie = (1) partie bloquée (règle incomprise, inapplicable ou buggée) ; (2) au moins un joueur s'ennuie (choix sans intérêt, déroulé automatique) | `SIM-SOLIDE` + `SIM-SIGNAL` + `HUMAIN-SEUL` | (1) `M0.2` vérifie les blocages/invariants moteurs (`SIM-SOLIDE`) et liste les collisions de cartes pour relecture humaine (`HUMAIN-SEUL`). (2) `M3.3` & `M4.2` mesurent sur le **siège le moins loti de chaque partie** le nombre de vraies décisions face aux opérations automatiques (`SIM-SIGNAL`), l'ennui ressenti restant `HUMAIN-SEUL`. |
| **`VER-1.c`** | Partie rare mais cuisante vs tiède mais fréquente $\rightarrow$ **`?` (point ouvert)** | `NEUTRE / ZÉRO-SEUIL` | Restitution systématique à double focale dans tous les modules : **queues extrêmes** (`min, P01, P05`, décompte brut d'incidents) juxtaposées au **cœur de distribution** (`P25, P50, P75`), sans agrégation en score unique. |
| **`VER-3.d`** | Constat propre à une seule famille de bots $\rightarrow$ **`?` (point ouvert)** | `NEUTRE / ZÉRO-SEUIL` | Partie 3 : matrice de concordance `3/3`, `2/3`, `1/3` ; aucun constat `1/3` n'est ni écarté en silence ni érigé d'autorité en défaut du jeu. |
| **`ARB-01`** | Tension dramatique $\leftrightarrow$ Sentiment de maîtrise $\rightarrow$ **Refus d'opposer** | `SIM-SIGNAL` | Lecture bidimensionnelle conjointe : pression tardive / Parades tendues (`M2.4`) **et** gain de compétence + prédictabilité sous paravent (`M3.1`, `M3.2`). |
| **`ARB-02`** | **Variété d'une partie à l'autre prime** sur Possibilité de prévoir et progresser | `SIM-SOLIDE` | Hiérarchie éditoriale : une forte diversité de dynamiques entre les 197 cercles et 9 Présages (`M1.6`, `M6.5`) est valorisée même si elle accroît la variance d'apprentissage, tant que `CAR-4` et `LR-09` sont respectés. |
| **`ARB-03`** | Simplicité des règles communes $\leftrightarrow$ Richesse des Grandes Cartes $\rightarrow$ **Refus d'opposer** | `SIM-SOLIDE` | `M3.3` ventile strictement la charge de gestes automatiques par `porteur` : sobriété exigée sur `P1_COEUR` + `P2_PARAVENT` tandis que la richesse d'opérations de `P3_CARTE` n'est pas pénalisée (`ZL-01`). |
| **`ARB-04`** | **Personnalité marquée de chaque Peuple prime** sur Équilibre entre les Peuples | `SIM-SOLIDE` | Dans `M6`, la divergence de signature ludique (`M6.1`) prime sur le lissage arithmétique fin des contributions (`M6.2`), tant qu'aucun Peuple ne tombe dans le rejet (`LR-06`) ou la souffrance excessive (`PEU-1.g`). |
| **`ARB-05`** | **Fidélité à la table physique prime** sur Fluidité en ligne | `SIM-SOLIDE` | `M3.4` isole les frictions d'arrêts séquentiels du différé BGA dans un encadré dédié, sans jamais dégrader le bilan principal d'une carte réussie sur table physique. |
| **`ARB-06`** | **Profondeur pour les habitués prime** sur Accueil de la première partie | `SIM-SOLIDE` | Le calibrage de difficulté et de richesse décisionnelle prend pour référence `B4_EXPERT` et `B6_ROLLOUT` ; un score bas ou une erreur lourde chez `B1_DEBUTANT` ne constitue pas un défaut si les experts progressent nettement. |
| **`ARB-07`** | Fidélité au propos $\leftrightarrow$ Confort de jeu $\rightarrow$ **Refus d'opposer** | `HUMAIN-SEUL` + `SIM-SIGNAL` | Évalué principalement sur table humaine (`HUMAIN-SEUL`), éclairé par le rapport entre actions porteuses de sens (défendre, enraciner, parer) et pure intendance `rangement_arbitre` (`M3.3`). |
| **`ARB-08`** | **Comprendre pourquoi on a gagné ou perdu prime** sur Surprise | `SIM-SIGNAL` + `HUMAIN-SEUL` | `M1.9` & `M3.2` : traçabilité causale des pertes d'arbres et prédictabilité de l'information sous paravent (`CAR-4`) priment sur les rebondissements opaques. Compréhension vécue : `HUMAIN-SEUL`. |
| **`ARB-09`** | **Partie resserrée prime** sur Ampleur du récit | `SIM-SOLIDE` + `HUMAIN-SEUL` | Vigilance sur les tours mécaniquement creux (`M2.6`), l'étirement de fin sans enjeu (`M1.5`) et la surcharge de micro-gestes du Cœur (`M3.3`) ; ressenti de rythme sur table en `HUMAIN-SEUL`. |
| **`ARB-10`** | **Chacun compte autant prime** sur Moments de bravoure individuels | `SIM-SIGNAL` | `M4.2` : priorité à l'homogénéité d'impact P3 et de densité de décisions entre les $N$ sièges d'une même table. |
| **`ARB-11`** | Toutes les cartes utiles $\leftrightarrow$ Quelques cartes inoubliables $\rightarrow$ **Refus d'opposer** | `SIM-SOLIDE` | Lecture conjointe en `M5` : absence de carte morte en queue basse (`LR-05`, `CAR-2.f`) **et** présence de cartes rares et marquantes en queue haute (`CAR-1.d`, `ZL-01`). |
| **`ARB-12`** | Silence et déduction $\leftrightarrow$ Chaleur des échanges autour de la table $\rightarrow$ **Refus d'opposer** | `HUMAIN-SEUL` + `SIM-SOLIDE` | La richesse de déduction silencieuse est mesurée en `2_POSE` (`M4.1`, `M4.3`) ; la chaleur des échanges à l'ouverture des paravents relève exclusivement de `HUMAIN-SEUL`. |
| **`LR-01`** | Un joueur n'a plus rien d'utile à faire avant la fin $\rightarrow$ **Exceptionnellement** | `SIM-SOLIDE` | `M1.4` : mesure de la durée suffixe $\tau_{\text{inactif}}(s)$ (nombre de derniers tours consécutifs sans décision à enjeu ni pion utile) par joueur et par partie. |
| **`LR-02`** | L'issue est connue bien avant le terme de la partie $\rightarrow$ **Exceptionnellement** | `SIM-SOLIDE` | `M1.5` : incertitude résiduelle conditionnelle du `ratio_score` dès la fin des Tours 3 et 4 (variance inter-avenirs restants). |
| **`LR-03`** | Une même façon de jouer gagne quels que soient les cartes et les Peuples $\rightarrow$ **Jamais** | `SIM-SOLIDE` | `M1.6` : test d'invariance stratégique inter-cercles sur `B6_ROLLOUT` (sans heuristique de carte) et plafond de réussite des stratégies stéréotypées (ex. 0 construction de tuile). |
| **`LR-04`** | Deux textes se contredisent et la table ne sait pas trancher $\rightarrow$ **Jamais** | `SIM-SOLIDE` + `HUMAIN-SEUL` | `M0.2` détecte les collisions d'effets simultanés sur une même pièce dans `operations` afin de cibler les paires `#X + #Y` à soumettre à l'audit rédactionnel humain (`HUMAIN-SEUL`). |
| **`LR-05`** | Une Grande Carte n'est jamais construite par personne $\rightarrow$ **Jamais** | `SIM-SOLIDE` | `M1.7` : taux exact de construction par carte $c \in \{\#01..\#30\}$ lorsqu'elle est présente (`active_tiles`), globalement et par famille de bots. |
| **`LR-06`** | Un Peuple est celui dont personne ne veut $\rightarrow$ **Jamais** | `HUMAIN-SEUL` + `SIM-SIGNAL` | Le choix affectif des joueurs est `HUMAIN-SEUL` ; `M6` agrège un faisceau d'alerte (`SIM-SIGNAL`) croisant sous-contribution, secteur systématiquement dévasté et déficit de décisions actives. |
| **`LR-07`** | La table gagne sans s'être coordonnée $\rightarrow$ **Exceptionnellement** (*« pas de victoire ou de défaite, un degré de réussite qui doit favoriser la coordination »*) | `SIM-SOLIDE` | `M4.1` (Protocole P3) : distribution appariée de $\Delta_{\text{coord}}$ (`convention_entraide` `true` vs `false`) et fréquence des hauts `ratio_score` obtenus avec 0 co-construction ni pose alliée. |
| **`LR-08`** | La table perd sans comprendre pourquoi $\rightarrow$ **Exceptionnellement** | `HUMAIN-SEUL` + `SIM-SIGNAL` | `HUMAIN-SEUL` au premier chef ; `M1.9` repère en `SIM-SIGNAL` les parties à faible `ratio_score` cumulant faible regret individuel P2 et forte caducité d'information secrète sous paravent (`CAR-4`). |
| **`LR-09`** | La table perd sur un seul coup du sort $\rightarrow$ **Jamais** | `SIM-SOLIDE` | `M1.8` : détecte les parties s'effondrant dans la queue basse à cause d'un tour unique $t^*$ où le rejeu contrefactuel P2 montre un regret nul (aucune parade légalement accessible face au tirage de ce tour). |
| **`LR-O1`** | Scènes interdites : (1) fin avant le 5e tour (`tour_fin < 5`), (2) `> 95 %` d'arbres sauvés, (3) `< 15 %` d'arbres sauvés, (4) joueur éliminé ou condamné durablement à subir passivement | `SIM-SOLIDE` | `M1.1` à `M1.4` : détecteurs booléens exacts sur chaque `FactJournal`, ventilés par famille de bots (séparant les tables compétentes `B3/B4/B6` des témoins `B0/B1`) avec extraction des graines témoins. |
| **`LR-O6`** | Une seule occurrence de ligne rouge suffit-elle ou faut-il répétition ? $\rightarrow$ **`?` (point ouvert)** | `NEUTRE / ZÉRO-SEUIL` | Double affichage systématique en `M1` : **compteur brut d'occurrences `k / M`** (avec graine témoin dès $k \ge 1$) **et** **taux de récurrence** (% de parties, nombre de cercles et de familles touchés), sans trancher à la place de l'auteur. |
| **`ZL-01`** | **Pas de garde-fou ni seuil rigide sur la portée, les effets, l'originalité, les twists accordés aux Grandes Cartes** | `NEUTRE / ZÉRO-SEUIL` | Règle d'immunité dans `M3` et `M5` : aucun plafond ni malus sur la portée table entière, le nombre d'opérations déclenchées par `P3_CARTE`, les surcharges de règles ou les combos inter-cartes (hors caducité sous paravent `CAR-4`). |
| **`ZL-10`** | Promesses clés : (1) communication silencieuse, décision stratégique/tactique collective et construction collective ; (2) originalité et surprise par l'asymétrie, les configurations et les twists des tuiles | `SIM-SOLIDE` + `HUMAIN-SEUL` | Synthèse directrice articulant `M4` (gain de coordination muette, co-constructions) et `M5`/`M6` (diversité inter-configurations et signatures asymétriques), complétée par l'observation humaine. |

---

## 2. Définition exacte des capteurs et diagnostics (spécification Python)

### Architecture des structures d'entrée et conventions de calcul

Le lecteur consomme exclusivement les objets JSON du contrat de simulation. Pour éviter tout biais d'échantillonnage entre une campagne sur les **394 départs naturels** ($197 \text{ cercles} \times 2 \text{ difficultés}$) et une campagne sur les **1 158 départs à Présage forcé** ($579 \text{ couples } (\text{cercle}, \text{présage}) \times 2 \text{ difficultés}$), chaque partie $g$ reçoit un poids canonique $w(g)$ :

```python
from dataclasses import dataclass
from typing import Dict, List, Optional, Tuple
import math

# Nombre de Présages éligibles sur un cercle donné (0 sur les 3 cercles 4J purs, 1..5 ailleurs)
PRESAGE_TILES = {"#01", "#03", "#05", "#13", "#14", "#15", "#19", "#20", "#29"}

def canonical_table_weight(meta: dict, campaign_mode: str) -> float:
    """
    campaign_mode: 'NATURAL_394' ou 'FORCED_PRESAGE_1158'.
    Dans FORCED_PRESAGE_1158, un cercle ayant K_elig Présages éligibles est simulé K_elig fois
    plus souvent qu'un cercle à 1 Présage : on pondère par 1 / max(1, K_elig) pour que chacun
    des 394 départs naturels pèse exactement le même poids dans les agrégats globaux.
    """
    if campaign_mode == "NATURAL_394":
        return 1.0
    k_elig = sum(1 for tid in meta["active_tiles"] if tid in PRESAGE_TILES)
    return 1.0 / max(1, k_elig)

def parse_detail(detail_str: str) -> Dict[str, str]:
    """Parse la chaîne structurée clé=valeur de operations[i]['detail']."""
    out: Dict[str, str] = {}
    if not detail_str:
        return out
    for token in detail_str.replace(";", " ").split():
        if "=" in token:
            k, v = token.split("=", 1)
            out[k.strip()] = v.strip()
    return out
```

Toutes les distributions continues sont résumées par le vecteur de quantiles pondérés :

$$Q(X) = \big[\min, P_{01}, P_{05}, P_{10}, P_{25}, P_{50}, P_{75}, P_{90}, P_{95}, P_{99}, \max\big]$$

afin de préserver simultanément la lecture des queues rares et celle du régime courant (`VER-1.c = ?`).

---

### Module `M0` — Vérificateur d'invariants moteurs & Collisions de textes (`VER-1`, `LR-04`)

1. **`M0.1` — Intégrité arithmétique et mécanique (`VER-1`)** : sur chaque partie $g$, vérification exacte (`0` tolérance d'écart) :
   - Bornes des palets : $\forall t, \forall s \in \{0..N-1\},\; 0 \le \text{arbres}_{t,s} + \text{souches}_{t,s} \le 11$, et `secteurs_rases[s] == (arbres[s] == 0 and souches[s] == 0)`.
   - Exactitude de la Repousse :

     $$\text{result.conversions\_effectives} = \min\!\left(\text{result.symboles\_repousse},\; \sum_{s=0}^{N-1} \text{result.souches\_avant\_repousse\_par\_secteur}[s]\right)$$

     $$\text{result.score\_final} = \sum_{s=0}^{N-1} \text{result.arbres\_avant\_repousse\_par\_secteur}[s] + \text{result.conversions\_effectives}$$

   - Cohérence d'arrêt anticipé : si `result.tour_fin < 7`, alors `result.outcome in {"TRIOMPHE_EVEIL", "TRIOMPHE_SOMMEIL"}` et `projected_t7` est non nul.

2. **`M0.2` — Détecteur de co-interventions de Grandes Cartes pour audit rédactionnel (`LR-04`)** :
   - Extrait de `operations` toutes les fenêtres `(tour, etape, col)` où au moins deux sources distinctes `tid_1 != tid_2` de porteur `P3_CARTE` agissent sur la même cible (`machine`, `jeton`, `parcelle` ou `tuile` lue dans `parse_detail(op["detail"])`).
   - Produit la matrice des paires `(#X, #Y)` réellement entrées en interaction directe, avec une graine témoin par paire, pour vérification humaine de la non-contradiction des textes sur table physique.

---

### Module `M1` — Détecteurs de Lignes Rouges (`LR-O1`, `LR-01` à `LR-09`)

Pour respecter `LR-O6 = ?` et `VER-3.d = ?`, chaque détecteur `M1` retourne un objet `IncidentReport(k_occurrences, total_games, weighted_rate, n_circles_affected, families_affected, witnesses[:10])` ventilé par `agent_kind`.

1. **`M1.1` — Fin prématurée (`LR-O1`, seuil d'auteur : `< 5`)** :

   $$\text{Flag}_{\text{premat}}(g) = \mathbb{I}\big(\text{result.tour\_fin} < 5\big)$$

2. **`M1.2` — Fin trop généreuse (`LR-O1`, seuil d'auteur : `> 0.95`)** :

   $$\text{Flag}_{\text{genereux}}(g) = \mathbb{I}\big(\text{result.ratio\_score} > 0.95\big)$$

   *(Équivalents entiers exacts de `score_final` : $\ge 32/33$ à 3J, $\ge 42/44$ à 4J, $\ge 53/55$ à 5J, $\ge 63/66$ à 6J.)*

3. **`M1.3` — Fin trop dure (`LR-O1`, seuil d'auteur : `< 0.15`)** :

   $$\text{Flag}_{\text{dur}}(g) = \mathbb{I}\big(\text{result.ratio\_score} < 0.15\big)$$

   *(Équivalents entiers exacts : $\le 4/33$ à 3J, $\le 6/44$ à 4J, $\le 8/55$ à 5J, $\le 9/66$ à 6J. Évalué séparément sur les tables compétentes `B3/B4/B6` et sur les témoins `B1/B0`.)*

4. **`M1.4` — Élimination, passivité durable et fin en roue libre (`LR-O1` volet 4 & `LR-01`)** :
   Comme l'auteur n'a pas fixé de nombre de tours couperet pour « situation durable », le lecteur mesure trois états mécaniques exacts par siège $s \in \{0..N-1\}$ et restitue la distribution complète de leur durée (1, 2, 3, $\ge 4$ tours consécutifs) :
   - **Main vide en Pose muette (`main_vide_pose`)** : tour $t$ où le siège $s$ n'a aucune opération `POSE_VAGUE1_*` ni `POSE_VAGUE2_*` (cas typique : 1 Défenseur infiltré non repioché + 1 Défenseur couché par *Tenir coûte que coûte*). On calcule la longueur maximale de séquence consécutive $L_{\text{main}=0}(g, s)$.
   - **Exclusion de 1re vague sur secteur rasé (`exclus_vague1`)** : tour $t \ge 2$ où `turns[t-2].secteurs_rases[s] == True` et le siège $s$ n'a aucune opération `POSE_VAGUE1_*` (faute de parcelle boisée personnelle et de Tuile *En jeu* à 2 places sur la table).
   - **Suffixe d'inutilité en fin de partie (`LR-01`, `tau_roue_libre`)** : plus grand entier $\tau \in \{0..\text{tour\_fin}\}$ tel que sur tous les tours $t \in \{\text{tour\_fin}-\tau+1, \dots, \text{tour\_fin}\}$, le siège $s$ a son secteur rasé (`turns[t-1].secteurs_rases[s] == True`) **et** toutes ses décisions ont `est_passe == True` (ou en Protocole P2 un impact maximal $\text{ImpactScore}(d) = 0$ et $\text{DivergenceTrajectoire}(d) = 0$).

5. **`M1.5` — Issue connue bien avant le terme (`LR-02`)** :
   Sur les parties allant au Tour 7 (ou sur un lot de rejeux ramifiés depuis l'état fin Tour $t \in \{3, 4\}$), on regroupe les parties par vecteur d'état macroscopique à la fin du tour $t$ :

   $$E_t = \left(\left\lfloor \frac{\sum_s \text{arbres}_{t,s}}{N} \right\rfloor,\; \left\lfloor \frac{\sum_s \text{souches}_{t,s}}{N} \right\rfloor,\; \#\{\text{tuiles EN\_JEU ou ENRACINEE}\},\; \text{presage\_restant}\right)$$

   L'incertitude résiduelle au tour $t$ est l'écart interquartile conditionnel $\text{IQR}(\text{ratio\_score} \mid E_t)$. Une partie est marquée « figée dès le tour $t$ » lorsque $\text{IQR}(\text{ratio\_score} \mid E_t) \le \frac{1}{11N}$ (moins d'un arbre d'écart interquartile par secteur restant à jouer sur les $7-t$ derniers tours). La courbe complète de $\text{IQR}(\text{ratio\_score} \mid E_t)$ est affichée sans couperet arbitraire.

6. **`M1.6` — Monoculture stratégique (`LR-03`)** :
   Pour chaque partie $g$ et chaque siège $s$, on construit le vecteur normalisé des poses en Étape 2 + Accalmie :

   $$\mathbf{v}(g, s) = \big(p_{\text{foret\_propre}},\; p_{\text{foret\_alliee}},\; p_{\text{tuile\_construire}},\; p_{\text{tuile\_en\_jeu}},\; p_{\text{infiltration}},\; p_{\text{enracinement}},\; p_{\text{piege}}\big)$$

   - **Test 1 (Adaptation inter-cercles de `B6_ROLLOUT`)** : puisque `B6_ROLLOUT` ne possède aucun barème par carte ni par Peuple, si le jeu exige réellement d'adapter sa façon de jouer aux cartes et aux Peuples, le barycentre de table $\bar{\mathbf{v}}(c) = \mathbb{E}[\mathbf{v} \mid \text{circle\_id}=c]$ doit varier d'un cercle à l'autre. On calcule la divergence de Jensen-Shannon moyenne entre cercles $\overline{D_{JS}}\big(\bar{\mathbf{v}}(c), \bar{\mathbf{v}}(c')\big)$.
   - **Test 2 (Rendement des stratégies stéréotypées)** : distribution de `ratio_score` sur les parties sans aucune construction (`len(result.tuiles_construites_tour) == 0`) et sur un agent témoin à politique fixe non conditionnée par `active_tiles`. Si cette politique aveugle atteint la médiane de `B4_EXPERT` / `B6_ROLLOUT` sur l'ensemble des 197 cercles, `LR-03` est signalée.

7. **`M1.7` — Grande Carte jamais construite (`LR-05`)** :
   Pour chaque carte $c \in \{\#01..\#30\}$ :

   $$T_{\text{const}}(c) = \frac{\sum_{g : c \in \text{active\_tiles}(g)} w(g)\,\mathbb{I}\big(c \in \text{result.tuiles\_construites\_tour}(g)\big)}{\sum_{g : c \in \text{active\_tiles}(g)} w(g)}$$

   calculé globalement, par `agent_kind` (`B3`, `B4`, `B6`) et par `(n_players, difficulty)`. Toute valeur $T_{\text{const}}(c) = 0$ franchit la ligne rouge `LR-05` (`Jamais`).

8. **`M1.8` — Effondrement sur un seul coup du sort (`LR-09`)** :
   Identifie sur les tables compétentes (`B3`, `B4`, `B6`) les parties cumulant :
   1. un résultat dans le décile inférieur de leur difficulté,
   2. un tour singulier $t^*$ concentrant la majorité de la destruction totale de la forêt ($\Delta P_{t^*} \ge 0.5 \sum_{t=1}^{\text{tour\_fin}} \Delta P_t$, avec $\Delta P_t$ la perte pondérée de palets au tour $t$ définie en `M2.5`),
   3. **et** en rejeu contrefactuel P2 sur toutes les décisions du tour $t^*$, un regret cumulé nul ($\sum_{d \in \text{tour } t^*} \text{RegretMax}(d) = 0$), prouvant que la perte massive du tour $t^*$ découle exclusivement du tirage d'Écoute / dés de ce tour sans parade légalement ouverte aux joueurs.

9. **`M1.9` — Lisibilité causale des échecs sévères (`LR-08`, `ARB-08`)** :
   Sur les parties du décile inférieur de `ratio_score`, ventile l'écart à la médiane entre trois sources observables : (a) somme des regrets contrefactuels P2 des décisions des joueurs (erreurs identifiables), (b) déficit de tirage mesuré à regret nul, et (c) taux d'invalidation d'information secrète sous paravent (`M3.2`). Les parties à score très bas ayant à la fois peu d'erreurs P2 et une forte caducité sous paravent constituent le signal d'alerte d'incompréhension causale.

---

### Module `M2` — Degrés de réussite, Courbe des 7 tours, Repousse & Présages (`VIC-*`, `TOU-*`)

1. **`M2.1` & `M2.2` — Spectre des degrés de réussite et diagnostic des extrêmes décevants (`VIC-1`, `VIC-2`, `VIC-3`)** :
   - Distribution $Q(\text{ratio\_score})$ stratifiée par `(difficulty, n_players, agent_kind)`.
   - Croisement P2 pour `VIC-1` :
     - *Extrême punitif sans erreur* : parties à faible `ratio_score` où le regret contrefactuel cumulé de la table $\sum_d \text{RegretMax}(d)$ est proche de $0$.
     - *Extrême généreux sans choix difficile* : parties à haut `ratio_score` où l'enjeu décisionnel maximal rencontré sur toute la partie $\max_d \text{ImpactScore}(d)$ est quasi nul (ou où `B1_DEBUTANT` sur la même graine obtient un `ratio_score` quasi identique à `B4/B6`).

2. **`M2.3` — Poids et anticipabilité mécanique de la Repousse (`VIC-3.c`)** :

   $$\text{PartRepousse}(g) = \frac{\text{result.conversions\_effectives}}{11 \times N}, \qquad \text{GachisRepousse}(g) = \text{result.symboles\_repousse} - \text{result.conversions\_effectives}$$

   et corrélation de rang de Spearman $\rho_S\big(\sum_s \text{arbres\_avant\_repousse}[s],\; \text{score\_final}\big)$ à $N$ fixé (mesure si la hiérarchie visible en cours de partie est confirmée ou renversée par la Repousse).

3. **`M2.4` — Remontada, dégringolade et non-sanctuarisation tardive (`VIC-4.d`, `VIC-4.e`)** :
   - État de mi-parcours fin Tour 3 : $R_3(g) = \frac{1}{11N}\sum_s \text{turns}[2].\text{arbres\_par\_secteur}[s]$ (sur toute partie atteignant au moins le Tour 4).
   - Matrice conditionnelle $Q\big(\text{ratio\_score} \mid \text{Quartile}(R_3) = q\big)$ pour $q \in \{Q_1, Q_2, Q_3, Q_4\}$.
   - Profil d'enjeu par tour $t \in \{1..7\}$ : perte moyenne d'arbres et de souches par tour actif, et taux de menace tardive sur les bastions profonds (`COUPE_RASE` ou `PERCEE` ou `PARADE` en parcelles 4 et 5 aux Tours 5 à 7, lu dans `operations.detail`).

4. **`M2.5` — Concentration des dégâts sur un tour isolé (`TOU-1.d`)** :
   Comme une Abatteuse couche des Arbres en Souches avant qu'un Bulldozer ne retire les Souches, compter uniquement les Arbres sous-estimerait l'Abatteuse ou sur-pondérerait le Bulldozer ; on suit la valeur en demi-palets $V_t = \sum_{s=0}^{N-1} \big(2\,\text{arbres}_{t,s} + \text{souches}_{t,s}\big)$ (avec $V_0 = 22N$) et la perte du tour $\Delta P_t = \max(0, V_{t-1} - V_t)$ :

   $$\text{ConcMaxTour}(g) = \frac{\max_{1 \le t \le \text{tour\_fin}} \Delta P_t}{\max\!\left(1,\; \sum_{t=1}^{\text{tour\_fin}} \Delta P_t\right)}$$

   complété par le $R^2$ partiel de chaque $\Delta P_t$ sur `result.ratio_score`.

5. **`M2.6` — Détecteur de tours mécaniquement creux (`TOU-1.e`)** :
   Un tour $t$ est comptabilisé comme « tour creux mécanique » lorsque, dans `operations` au tour $t$ :

   $$\#\{\text{op} : \text{action} \in \{\text{PARADE}, \text{PERCEE}, \text{COUPE\_RASE}, \text{OUBLI\_MACHINE}, \text{DECLENCHEMENT\_PIEGE}, \text{CONSOMMATION\_ANNEAU}\}\} = 0$$

   *(cas réel possible surtout à 3–4 joueurs lorsque l'Écoute sort une combinaison Patron + Défenseurs infiltrés + Tuiles `#02/#08` / jetons de secteur rasé)*, ainsi qu'un second niveau « tour à très basse activité » ($\le 1$ interaction d'Assaut et $0$ construction / enracinement / avance de Présage).

6. **`M2.7` & `M2.8` — Équilibre Tour 7 / Présages, valeur en arbres sauvés et parité 4J sans Présage (`TOU-3`, `TOU-3.e`, `TOU-4`, `TOU-4.e`)** :
   - **Double lecture fidèle des bornes `TOU-3` (`> 50 %` Tour 7 ; `15–35 %` par fin anticipée chez les bons joueurs)** :
     1. *Lecture globale sur les 394 départs naturels* : $P_w(\text{DECOMPTE\_FINAL})$, $P_w(\text{TRIOMPHE\_EVEIL})$, $P_w(\text{TRIOMPHE\_SOMMEIL})$.
     2. *Lecture conditionnelle à la famille tirée* (puisque 6 Présages sur 9 sont d'Éveil et 3 de Sommeil) : $P_w(\text{TRIOMPHE\_EVEIL} \mid \text{famille}=\text{EVEIL})$ et $P_w(\text{TRIOMPHE\_SOMMEIL} \mid \text{famille}=\text{SOMMEIL})$.
   - **Arbres réellement sauvés grâce au Présage (`TOU-4`)** sur toute partie terminée avec `tour_fin < 7` :

     $$\Delta_{\text{arbres\_presage}}(g) = \text{result.score\_final} - \text{projected\_t7.score\_final\_t7}, \qquad \Delta_{\text{ratio\_presage}}(g) = \text{result.ratio\_score} - \text{projected\_t7.ratio\_score\_t7}$$

     Vérifie si l'arrêt anticipé accomplit bien sa fonction de « moyen supplémentaire de sauver des arbres » ($\Delta_{\text{arbres\_presage}} > 0$) ou s'il pénalise paradoxalement le score final en coupant des Repousses imminentes ($\Delta_{\text{arbres\_presage}} < 0$).
   - **Signature de quête long terme vs opportunisme (`TOU-4`)** : sur les victoires anticipées, distribution du premier tour d'avance de la piste (`AVANCE_PISTE_*`), taux de construction de la Tuile jumelle `presage_id in tuiles_construites_tour`, tour médian de sa construction, taux d'enracinement de la jumelle, et ratio de sélectivité experte $\frac{P(\text{triomphe} \mid B4/B6)}{\max(10^{-4},\; P(\text{triomphe} \mid B1))}$.
   - **Tableau descriptif neutre des 9 Présages (`TOU-4.e`)** : affiche par `presage_id` le taux d'atteinte, `tour_fin` médian et $\Delta_{\text{arbres\_presage}}$ médian, **sans aucun indicateur d'écart ni pénalité d'inégalité**.
   - **Parité des 3 tables 4J sans Présage (`TOU-3.e`)** : écart des quantiles $Q(\text{ratio\_score})$, du taux de construction par tuile et de la densité de décisions entre `{n_players=4, presage_id=None}` et `{n_players=4, presage_id!=None}` (ainsi que `projected_t7` de ces dernières).

---

### Module `M3` — Valeur des Décisions, Prédictabilité sous Paravent, Charge de Gestes & Différé BGA (`DEC-*`, `CAR-4`, `LIG-2`, `ARB-03/05`, `VER-1`)

1. **`M3.1` — Taxonomie contrefactuelle des décisions via le Protocole P2 (`DEC-1`, `DEC-1.d`, `DEC-1.e`, `DEC-4.d`)** :
   Soit un point de décision $d$ comportant $m = \text{nb\_options\_legales} \ge 2$ options légales $\{o_1, \dots, o_m\}$, rejouées chacune sur les mêmes $K$ graines d'avenir $k \in \{1..K\}$. Notons $Y(d, o, k)$ le `ratio_score` final obtenu et $\mathbf{S}_{t+1}(d, o, k)$ l'état en fin de tour courant (`arbres_par_secteur`, `souches_par_secteur`, `tuiles_etat`, `presage_restant`).
   - Espérance par option : $\mu(d, o) = \frac{1}{K}\sum_{k=1}^K Y(d, o, k)$, avec $o^* = \arg\max_o \mu(d, o)$, $o_{(2)} = \arg\max_{o \neq o^*} \mu(d, o)$ et $o_* = \arg\min_o \mu(d, o)$.
   - **Impact sur le score (`DEC-1`, volet 1)** :

     $$\text{ImpactScore}(d) = \mu(d, o^*) - \mu(d, o_*), \qquad \text{EcartSecond}(d) = \mu(d, o^*) - \mu(d, o_{(2)})$$

   - **Divergence d'implications et de possibilités ouvertes (`DEC-1`, volets 2 & 3)** : distance inter-options normalisée à graine future $k$ constante :

     $$\text{DivergenceTrajectoire}(d) = \max_{o \neq o'} \frac{1}{K}\sum_{k=1}^K \left( \frac{\|\mathbf{a}_{t+1}(o,k) - \mathbf{a}_{t+1}(o',k)\|_1}{11N} + \frac{\#\{\text{tid} : \text{etat}_{t+1}(o,k) \neq \text{etat}_{t+1}(o',k)\}}{2N} + \mathbb{I}\big(\text{outcome}(o,k) \neq \text{outcome}(o',k)\big) \right)$$

   - **Taux de domination stricte et test d'évidence naïve (`DEC-1.d`)** :

     $$\text{Domination}(d) = \frac{1}{K}\sum_{k=1}^K \mathbb{I}\!\left(Y(d, o^*, k) \ge \max_{o \neq o^*} Y(d, o, k)\right), \qquad \text{EvidentNaif}(d) = \mathbb{I}\big(\text{choix}_{B1}(d) = o^*\big)$$

     Un choix est qualifié d'**évident à sens unique (`DEC-1.d`)** lorsque $o^*$ domine quasi systématiquement les alternatives ($\text{Domination}(d)$ élevé, $\text{EcartSecond}(d) > 0$) **et** que même `B1_DEBUTANT` sélectionne $o^*$ ($\text{EvidentNaif}(d) = 1$). À l'inverse, si $\text{EvidentNaif}(d) = 0$, l'option dominante $o^*$ est une **trouvaille experte** et non un choix évident. Un choix où à la fois $\text{ImpactScore}(d) \approx 0$ et $\text{DivergenceTrajectoire}(d) \approx 0$ est un **choix plat sans portée (`VER-1`)**.
   - **Inversion aléatoire de justesse (`DEC-1.e = ?`, strictement descriptif)** :

     $$\text{InversionSort}(d) = 2 \min\!\Big(P_k\big(Y(d, o^*, k) > Y(d, o_{(2)}, k)\big),\; P_k\big(Y(d, o_{(2)}, k) > Y(d, o^*, k)\big)\Big) \in [0, 1]$$

     Proche de $1$ lorsque deux options donnent des issues opposées d'un tirage futur à l'autre sans qu'on puisse trancher ex ante ; affiché sans verdict normatif.
   - **Profondeur d'erreur lourde par contexte (`DEC-4.d`)** : distributions $Q(\text{ImpactScore}(d))$ ventilées par `(context, tour)`.

2. **`M3.2` — Capteur de caducité de l'information secrète vue sous paravent (`CAR-4`)** :
   À chaque tour $t$, on extrait de `operations` à l'étape d'Écoute chaque événement `PIOCHE_MACHINE_SECRETE` donnant le triplet connu sous paravent par le siège $s_0$ : `(seat_piocheur = s_0, machine_id = m, col_initiale = c_0)` (après choix final du dé Oiseaux en fin de `2_POSE` si $s_0$ joue Oiseaux), ainsi que la parcelle attendue d'impact $p_{\text{attendue}}$ calculée sur l'état de fin de `2_POSE`. On suit ensuite $m$ durant `3_OUVERTURE_ASSAUT` et on distingue trois régimes disjoints :
   - **Régime A — Perturbation consentie par le piocheur** : $m$ est déplacé ou oublié à l'Ouverture par une décision dont `seat == s_0`.
   - **Régime B — Perturbation d'Ouverture par un tiers ou un effet obligatoire** : $m$ change de case ou est oublié pendant la sous-étape *Ouverture* (`01 → 30`) sur décision d'un autre siège $s \neq s_0$ ou d'un effet impératif (ex. `#02 Jaguar` revenant du sac).
   - **Régime C — Caducité intra-Assaut (cœur critique de `CAR-4`)** : $m$ est bien posé sur sa case $c_0$ à l'Ouverture, mais **pendant la résolution de l'Assaut (`cases 1 → 6`)**, avant que le combat ou l'oubli attendu de $m$ sur $c_0$ ne se résolve, un événement antérieur de l'Assaut modifie les prémisses vues sous paravent (ex. une résolution sur une case $c < c_0$ ou de l'Abatteuse avant le Bulldozer rase la parcelle cible et décale la machine, consomme le Piège/Matamata `#10`, déclenche le Recul de Caïman `#01`, etc.).
   Le capteur ventile les fréquences des Régimes B et C par carte/mécanisme causal (`source`) afin que l'auteur distingue immédiatement les chaînes d'Assaut naturelles du Cœur et celles induites par des Grandes Cartes.

3. **`M3.3` — Sobriété du Cœur vs Richesse des Cartes et risque d'ennui (`ARB-03`, `VER-1`)** :
   - Séparation par `porteur` du ratio d'intendance automatique :

     $$\text{RatioAutoCoeur}(g) = \frac{\#\{\text{op} \in \text{operations} : \text{porteur} \in \{\text{P1\_COEUR}, \text{P2\_PARAVENT}\} \land \text{categorie\_geste} \neq \text{rituel\_joueur}\}}{\max(1,\; \#\{\text{decisions non passées}\})}$$

     tandis que le volume d'opérations de `P3_CARTE` est rapporté à part sans aucun seuil ni plafond (`ZL-01`).
   - **Indice du joueur le moins sollicité (`VER-1`, *« au moins un joueur s'ennuie »*)** : sur chaque partie $g$, $\min_{s \in \{0..N-1\}} \#\{d \in \text{decisions}(g, s) : \neg d.\text{est\_passe}\}$ (et en P2 : $\min_s \#\{d : \text{ImpactScore}(d) > 0 \lor \text{DivergenceTrajectoire}(d) > 0\}$).

4. **`M3.4` — Friction spécifique au tour par tour différé sur BGA (`LIG-2`, `ARB-05`)** :
   - Nombre d'**arrêts séquentiels asynchrones** par partie :

     $$N_{\text{seq\_async}}(g) = \#\{d \in \text{decisions}(g) : d.\text{fenetre\_simultanee} = \text{False}\}$$

   - Décomposition par `source` (`TENIR_COUTE_QUE_COUTE`, `SURPLUS_OUVERTURE`, chaque `tile_id` `#01..#30`) et calcul pour chaque source du **taux d'interruption à faible valeur** : proportion d'arrêts séquentiels où `est_passe == True` ou où le rejeu P2 classe le choix comme évident/plat. Conformément à `ARB-05`, cet indicateur alimente uniquement le volet BGA différé.

---

### Module `M4` — Coopération silencieuse & Équilibre d'implication (`COO-*`, `LR-07`, `ARB-10`, `ZL-10`)

1. **`M4.1` — Prime à la coordination silencieuse (Protocole P3, `LR-07`, `LIG-2.b`, `ZL-10`)** :
   Sur paires exactes de parties $(g_{\text{coord}}, g_{\text{muet}})$ partageant `(circle_id, difficulty, presage_id, scenario_seed, agent_kind)` avec `convention_entraide = True` vs `False` :

   $$\Delta_{\text{coord}} = \text{ratio\_score}(g_{\text{coord}}) - \text{ratio\_score}(g_{\text{muet}})$$

   Complété à l'intérieur de chaque `FactJournal` par :
   - le taux de **co-constructions bilatérales** (tuiles construites en Clôture par $\ge 2$ sièges distincts, lu dans `operations`),
   - le taux de poses de 2e vague sur secteur allié,
   - le taux d'ajustements lors de la passe `WAVE2_CONFIRM` (signalisation muette effective),
   - le taux de **ratés silencieux de coordination** : pions perdus en `SURPLUS_DEBOUT` à l'Ouverture + bâtisseurs surnuméraires ($> 2$ pions sur une même Tuile *À construire*).
   *Règle d'hygiène `COO-2.a`* : la part de liens ayant 0 tuile construite sur une partie est exclue de toute liste d'anomalies.

2. **`M4.2` — Parité d'impact entre sièges (`COO-3.e`, `ARB-10`)** :
   - En Protocole P3 d'équipes mixtes : perte de score $\Delta_{\text{ablation}}(s) = \text{ratio\_score}(\text{table experte}) - \text{ratio\_score}(\text{siège } s \text{ remplacé par } B1)$ et test « héros solitaire » $\text{ratio\_score}(1\text{ Expert} + (N-1)\text{ Débutants})$.
   - Écart intra-partie entre le siège le plus actif et le siège le moins actif en décisions non passées, Parades réussies, Oublis participés et Constructions co-financées.

3. **`M4.3` — Résistance structurelle au joueur alpha (`COO-3`)** :
   Part du levier décisionnel cumulé (en Protocole P2) exercée sous paravents fermés avant toute discussion possible :

   $$\text{PartSousParavent}(g) = \frac{\sum_{d : \text{etape} = \text{2\_POSE}} \text{ImpactScore}(d)}{\max\!\left(10^{-6},\; \sum_{d \in \text{decisions}(g)} \text{ImpactScore}(d)\right)}$$

---

### Module `M5` — Les 30 Grandes Cartes sans garde-fou créatif (`CAR-1`..`2`, `ARB-11`, `ZL-01`)

1. **`M5.1` — Entonnoir du cycle de vie (`CAR-1`, `LR-05`)** :
   Pour chaque carte $c \in \{\#01..\#30\}$ : fréquence de construction $T_{\text{const}}(c)$, tour médian de construction, fréquence d'activation effective du pouvoir sachant la carte construite (présence d'opérations/décisions ou bonus de Repousse `source == c`), nombre moyen d'activations par partie construite, et fréquence d'état final `ENRACINEE` sachant construite.

2. **`M5.2` — Sonde d'ablation à 3 bras (Protocole P1, `CAR-1`, `CAR-2.f`, `CAR-2.g`)** :
   Sur triplets appariés $(g_{\text{act}}, g_{\text{mc}}, g_{\text{mi}})$ (`active`, `muette_connue`, `muette_a_l_insu`) à mêmes `(circle_id, difficulty, presage_id, scenario_seed)` :

   $$\Delta_{\text{total}}(c) = Y(g_{\text{act}}) - Y(g_{\text{mc}}), \qquad \Delta_{\text{meca}}(c) = Y(g_{\text{act}}) - Y(g_{\text{mi}}), \qquad \Delta_{\text{alloc}}(c) = Y(g_{\text{mc}}) - Y(g_{\text{mi}})$$

   liés par l'identité exacte $\Delta_{\text{total}}(c) = \Delta_{\text{meca}}(c) - \Delta_{\text{alloc}}(c)$ :
   - $\Delta_{\text{total}}(c)$ mesure la **valeur nette apportée à la table** (`CAR-2.f`), exprimée directement en Arbres debout sauvés (et en points de `ratio_score`).
   - $\Delta_{\text{alloc}}(c)$ mesure le **coût d'opportunité consenti par la table** pour construire et alimenter la carte (`CAR-1`, choix d'investissement).
   - La ventilation $\Delta_{\text{total}}(c \mid N)$ pour $N \in \{3, 4, 5, 6\}$ quantifie la sensibilité à la taille de table (`CAR-2.g`), signalée par l'amplitude $\max_N \Delta_{\text{total}}(c \mid N) - \min_N \Delta_{\text{total}}(c \mid N)$.

3. **`M5.3` — Couverture des 197 tables en cartes rares et marquantes (`CAR-1.d`, `ARB-11`, `ZL-01`)** :
   Chaque carte $c$ est placée dans le plan empirique bidimensionnel :

   $$\text{Rarete}(c) = 1 - T_{\text{const}}(c), \qquad \text{AmpleurConditionnelle}(c) = \frac{\mathbb{E}[\Delta_{\text{meca}}(c)]}{\max(0.05,\; T_{\text{const}}(c))}$$

   Pour chacune des 197 configurations `circle_id`, le lecteur calcule le maximum de $(\text{Rarete}(c), \text{AmpleurConditionnelle}(c))$ parmi ses $2\times N$ `active_tiles` et classe les 197 tables de la moins dotée à la mieux dotée, permettant à l'auteur de vérifier immédiatement si certaines tables manquent d'une carte rare et marquante sans inventer de frontière arbitraire.
   **Application stricte de `ZL-01`** : aucun indicateur ne plafonne $\Delta_{\text{meca}}(c)$ unitaire lors d'un tour d'éclat, ni la portée globale de la carte, ni le nombre d'effets déclenchés.

---

### Module `M6` — Asymétrie des 6 Peuples & Constance de 3 à 6 joueurs (`PEU-*`, `ARB-04`, `ARB-06`)

1. **`M6.1` — Signature de personnalité ludique (`PEU-1`, `ARB-04`)** :
   Pour chaque Peuple $p \in \{M, R, O, H, E, I\}$, on calcule son profil comportemental moyen $\mathbf{u}_p$ (répartition des poses Vague 1 / Vague 2, part d'interventions hors de son secteur, usage des 3 options d'Accalmie, fréquence d'usage de son accessoire/pouvoir propre, taux de *Tenir coûte que coûte*, contribution aux Parades vs Oublis vs Constructions vs Symboles de Repousse) et la matrice des distances de Jensen-Shannon $D_{JS}(\mathbf{u}_p, \mathbf{u}_q)$ entre les 15 paires de Peuples.

2. **`M6.2` — Contribution collective équitable et synergies (`PEU-1`, `PEU-1.e`)** :
   Sur les cercles de taille $N \in \{3, 4, 5\}$ (où chaque Peuple est tantôt présent, tantôt absent), on estime à `(n_players, difficulty)` fixés l'effet marginal centré $\beta_{p, N}$ de la présence du Peuple $p$ sur `ratio_score` par régression linéaire pondérée sans colinéarité ($\sum_{p=1}^6 \beta_{p, N} = 0$), complété à $N = 6$ (où les 6 Peuples sont toujours assis, selon 12 ordres circulaires canoniques) par :
   - l'effet de voisinage (écart de `ratio_score` selon les 15 paires adjacentes autour de la table),
   - et l'impact d'ablation de siège du Protocole P3 ($\Delta_{\text{ablation}}(p)$).

3. **`M6.3` & `M6.4` — Exigence de maîtrise (`PEU-1.f`) et Souffrance sectorielle (`PEU-1.g`)** :
   - Indice d'exigence (*toléré*) : $\Delta_{\text{skill}}(p) = \mathbb{E}[\text{ratio\_score} \mid p \text{ joué par } B4/B6] - \mathbb{E}[\text{ratio\_score} \mid p \text{ joué par } B1]$.
   - Écart de survie du secteur propre avant Repousse (pour apprécier la marge de tolérance de `PEU-1.g`) :

     $$\Delta_{\text{secteur}}(g, p) = \frac{\text{arbres\_avant\_repousse}[s_p]}{11} - \frac{1}{N}\sum_{s=0}^{N-1} \frac{\text{arbres\_avant\_repousse}[s]}{11}$$

     accompagné du taux de `secteurs_rases[s_p]` en fin de partie.

4. **`M6.5` — Contrôle de constance de 3 à 6 joueurs (`PEU-3`)** :
   Tableau croisé `N in {3, 4, 5, 6}` $\times$ `difficulty in {NORMAL, DIFFICILE}` comparant les trois invariants exigés par l'auteur : (1) quantiles de `ratio_score` (difficulté constante), (2) enjeu contrefactuel moyen par décision P2 et gain `B4/B6 − B1` (intérêt stratégique constant), (3) stabilité des poids $\beta_{p, N}$ entre tailles (apport équilibré constant).

---

## 3. Traitement de la pluralité des joueurs simulés et de l'incertitude

### A. Exploiter l'indépendance architecturale des 3 familles compétentes

Les trois familles de bons joueurs simulés ont des biais structurels orthogonaux, ce qui permet de diagnostiquer l'origine d'une anomalie sans trancher arbitrairement `VER-3.d = ?` :
- **`B3_ATTENTIF`** (barème analytique rapide) : sensible aux erreurs de tarification artisanale d'une carte ou d'un accessoire dans sa fonction d'évaluation.
- **`B4_EXPERT`** (recherche tactique locale) : très fiable sur la résolution immédiate d'un tour d'Assaut (Parades, Oublis, placements tactiques), mais potentiellement myope sur les investissements différés à 3–4 tours (Nids précoces, allers-retours au sac `#02/#08`, préparation de Repousse `#07/#25`, quête long terme d'un Présage `TOU-4`).
- **`B6_ROLLOUT` (`×1`, `×2`, `×4`)** (déroulement complet du moteur sans barème artisanal ni identifiant de carte) : immunisé contre tout préjugé codé à la main sur une carte, tandis que sa **pente de budget** $S_{\text{budget}} = Y(\text{B6\_X4}) - Y(\text{B6\_X1})$ mesure directement si une mécanique demande une finesse combinatoire que le bruit d'échantillonnage à petit budget (`×1`) écrase mais que `×4` découvre.

### B. Grille de séparation « Défaut du jeu » vs « Limite d'heuristique d'un bot »

Pour chaque constat (sur un Peuple, une Carte, un Présage ou une taille de table), le lecteur applique l'arbre de qualification suivant sur parties appariées (mêmes graines) :

| Configuration observée entre `B3`, `B4` et `B6 (×1→×2→×4)` | Diagnostic technique attribué par le lecteur | Traitement éditorial (respect de `VER-3.d = ?`) |
| :--- | :--- | :--- |
| **Concordance `3/3`** (`B3`, `B4` et `B6_X4` convergent dans le même sens, et la pente `B6_X2 → B6_X4` est stabilisée) | **Signal structurel fort lié aux règles ou aux valeurs numériques du jeu** | Présenté en tête du bilan principal avec l'étiquette `Convergence 3/3 familles`. |
| **Discordance `B3` (ou `B3+B4`) faible vs `B6_X4` fort** (ex. `B6_X4` construit la carte $c$ avec $\Delta_{\text{total}}(c) > 0$, alors que `B3` l'ignore ou perd au change) | **Limite probable de barème / myopie d'horizon de `B3`/`B4`** (la valeur existe dans le moteur sans heuristique dédiée) | Signalé à part comme `Constat non convergent (1/3 ou 2/3) — Biais d'heuristique probable`, avec indication du mécanisme mal valorisé par `B3`/`B4`. |
| **Discordance `B4` fort vs `B6_X1` faible avec forte pente positive `B6_X1 < B6_X2 < B6_X4`** | **Limite de budget de recherche Monte-Carlo de `B6`** (coordination fine diluée par les rollouts aléatoires à petit budget) | Signalé à part avec sa courbe `×1 → ×2 → ×4` ; ne jamais conclure à une faiblesse du jeu sur la seule foi de `B6_X1`. |
| **Sous-exploitation `3/3` d'une mécanique d'information ou de signalisation muette** (ex. `#30 Tisseur`, bluff/convention `WAVE2_CONFIRM`) couplée à un effet mécanique conditionnel non nul quand la carte est forcée | **Plafond cognitif commun aux bots (coordination tacite humaine absente)** | Basculé explicitement dans la liste des **questions prioritaires pour micro-essais humains** (`SIM-SIGNAL → HUMAIN-SEUL`). |
| **Constat isolé à `1/3` famille sans explication par la pente de budget ni par l'ablation P1** | **Point ouvert inter-familles (`VER-3.d = ?`)** | Conservé dans un encadré dédié *« Signaux propres à une seule famille simulée »* sans être ni filtré ni fusionné dans une moyenne inter-bots. |

*Règle anti-moyenne* : le lecteur ne calcule **aucune moyenne arithmétique mélangeant `B3`, `B4` et `B6`**. Chaque indicateur est calculé à l'intérieur de chaque famille (avec `B0_ALEATOIRE` et `B1_DEBUTANT` comme étalons de plancher permettant de mesurer la récompense de l'apprentissage).

### C. Quantification de l'incertitude statistique sans faux positifs

Les parties partageant un même `circle_id` ou une même `scenario_seed` ne sont pas indépendantes. Pour éviter d'annoncer à l'auteur de faux écarts dus au hasard d'échantillonnage :
1. **Appariement systématique par bloc `(circle_id, difficulty, presage_id, scenario_seed)`** : toute différence (ablation d'une carte P1, convention d'entraide P3, Normal vs Difficile, `B6_X4` vs `B1`) est calculée d'abord graine par graine avant agrégation.
2. **Intervalles d'incertitude par rééchantillonnage groupé par `circle_id` (block-bootstrap à 2 000 répliques)** : un écart est qualifié de *« net »* lorsque son intervalle à 95 % ne chevauche pas zéro, et d'*« incertain / dans l'épaisseur du tirage »* sinon — traduit en français courant dans le rapport final sans exposer de jargon statistique.

---

## 4. Format du rapport éditorial produit pour l'auteur

Le module Python génère un rapport Markdown lisible en moins de dix minutes, rédigé en français courant de création ludique (aucun acronyme mathématique, scores exprimés à la fois en **% d'arbres sauvés** et en **nombre d'arbres debout pour une table de 4 joueurs sur 44**, et chaque alerte accompagnée d'une **fiche de partie témoin rejouable**).

Voici le gabarit exact produit par le lecteur :

~~~markdown
# Bilan de lecture post-simulation — Amazonia : Dernier Rempart (v1.0)
Lot analysé : [identifiant du lot] · [M] parties · Grille : [394 départs naturels / 1 158 départs Présages]
Familles lues séparément : Table attentive (B3) · Table tactique (B4) · Table par déroulement pur (B6 ×1/×2/×4) · Témoins Débutant (B1) & Aléatoire (B0)

---

## 1. Lignes rouges & Scènes « Jamais » (lecture factuelle double : 1re occurrence & récurrence)
*(Les questions « une seule fois suffit-elle ? » et « que faire d'un constat vu chez une seule famille de bots ? » étant ouvertes, chaque ligne distingue les cas isolés des tendances convergentes entre les 3 familles de bons joueurs.)*

### A. Garde-fous chiffrés d'auteur (`LR-O1`) et intégrité des règles (`VER-1`, `LR-04`, `LR-05`)
| Scène surveillée | Tables de bons joueurs (B3 / B4 / B6×4) | Concordance inter-familles | Témoins Débutant (B1) / Aléatoire (B0) | Partie témoin à rejouer |
| :--- | :--- | :--- | :--- | :--- |
| **Blocage ou incohérence de règle** | [0 cas / k cas] | [— / 3 sur 3] | [0 cas / k cas] | [Aucune / Cercle #.., graine ..] |
| **Fin avant le Tour 5** (`< T5`) | [k parties sur M (x,x %), sur C cercles] | [0/3, 1/3, 2/3 ou 3/3] | [B1 : .. · B0 : ..] | [Cercle #.., Présage #.., Tour .., graine ..] |
| **Fin trop généreuse** (`> 95 %` d'arbres sauvés) | [k parties sur M (x,x %), sur C cercles] | [../3] | [B1 : .. · B0 : ..] | [Cercle #.., Diff., score ../.., graine ..] |
| **Fin trop dure** (`< 15 %` d'arbres sauvés) | [k parties sur M (x,x %), sur C cercles] | [../3] | [B1 : .. · B0 : ..] *(repère plancher)* | [Cercle #.., Diff., score ../.., graine ..] |
| **Joueur privé de coup ou passif durablement** | [Main vide en Pose : .. % · Roue libre ≥2 derniers tours : .. % · ≥3 tours : .. %] | [../3] | [B1 : ..] | [Cercle #.., Peuple .., Tours ..→.., graine ..] |
| **Grande Carte jamais construite** (`LR-05`) | [Aucune / Liste des cartes à 0 construction] | [../3] | [..] | [Carte #.. sur Cercle #..] |

### B. Autres scènes « Jamais » et « Exceptionnellement » (`LR-01` à `LR-09`)
- **Recette unique gagnante (`LR-03` — Jamais)** : [Verdict factuel : variabilité des poses d'un cercle à l'autre chez B6 + plafond d'arbres sauvés lorsqu'une table joue sans jamais construire de Grande Carte].
- **Déroute sur un seul tirage sans parade possible (`LR-09` — Jamais)** : [k parties sur M où un tour unique provoque plus de la moitié des pertes alors qu'aucun autre choix légal des joueurs n'aurait limité la casse + partie témoin].
- **Gain élevé sans coordination (`LR-07` — Exceptionnellement)** : [Écart moyen d'arbres sauvés avec vs sans convention d'entraide : +.. arbres équivalent 4J ; fréquence des parties > 75 % d'arbres sauvés sans aucune co-construction ni aide chez un voisin].
- **Issue figée dès le Tour 3–4 (`LR-02` — Exceptionnellement)** : [Marge d'incertitude restante après le Tour 3 et le Tour 4 ; % de parties déjà jouées à mi-parcours].

---

## 2. Degrés de réussite, Rythme des 7 tours et Présages (`VIC-*`, `TOU-*`)

### A. Spectre des arbres sauvés (cœur des parties ET extrêmes)
*(Aucun seuil victoire/défaite : lecture complète du degré de réussite.)*
- **Mode Normal (bons joueurs B4 / B6×4)** : partie difficile (5 % les plus basses) = `.. %` · **cœur des parties (quartiles 25 %–75 %)** = `.. % à .. %` (médiane `.. %`, soit `.. / 44` arbres à 4J) · partie très réussie (95 %) = `.. %`.
- **Mode Difficile (bons joueurs B4 / B6×4)** : 5 % les plus basses = `.. %` · **cœur 25 %–75 %** = `.. % à .. %` (médiane `.. %`) · 95 % = `.. %`.
- **Marge de progression (`PRO-1`)** : un groupe expert sauve en moyenne `+.. %` d'arbres par rapport à une table débutante (B1) sur exactement les mêmes tirages.
- **Extrêmes décevants (`VIC-1`)** : `.. %` de parties très dures malgré un jeu sans erreur repérable ; `.. %` de parties très hautes réussies sans vrai dilemme en chemin.
- **Remontées et fins tendues (`VIC-3.c`, `VIC-4.d/e`, `TOU-1.d/e`)** :
  - Une table dans le quart le plus mal parti au Tour 3 remonte dans son meilleur quart de fins à `.. %` d'arbres sauvés.
  - Pertes moyennes par tour du Tour 1 au Tour 7 : `[T1 : .. | T2 : .. | T3 : .. | T4 : .. | T5 : .. | T6 : .. | T7 : ..]` palets ; les Cœurs encore intacts au Tour 4 sont attaqués dans `.. %` des fins de partie.
  - **Tours creux (`TOU-1.e`)** : `.. %` des tours n'ont produit aucun combat ni oubli à l'Assaut (concentrés à `..` joueurs quand le sac sort Patron / infiltrés / tuiles).
  - **La Repousse (`VIC-3.c`)** représente en médiane `.. %` des arbres finaux (avec `..` symboles de Repousse perdus en moyenne faute de souches disponibles).

### B. Fins au Tour 7 et Fins anticipées par le Présage (`TOU-3`, `TOU-3.e`, `TOU-4`)
- **Proportions comparées à ton repère (`> 50 %` Tour 7 ; `15 à 35 %` par fin anticipée chez de bons joueurs)** :
  - *Sur l'ensemble des 394 tables naturelles* : Tour 7 = `.. %` · Éveil = `.. %` · Sommeil = `.. %` (B3 / B4 / B6×4 détaillés côte à côte).
  - *Quand un Présage de cette famille est sur la table* : taux de réussite d'un Présage d'Éveil tiré = `.. %` · taux de réussite d'un Présage de Sommeil tiré = `.. %`.
- **Le Présage sauve-t-il vraiment plus d'arbres ? (`projected_t7`, `TOU-4`)** : lorsqu'une table déclenche la fin anticipée, elle sauve en médiane **`+..` arbres** par rapport à la même partie prolongée jusqu'au Tour 7 (`.. %` des fins anticipées auraient toutefois fini avec davantage d'arbres au Tour 7 via la Repousse).
- **Quête posée tôt ou aubaine tardive ? (`TOU-4`)** : dans `.. %` des fins anticipées, la Tuile jumelle a été construite (en médiane au Tour `..`, enracinée dans `.. %` des cas). Les débutants (B1) n'atteignent le Seuil que dans `.. %` des parties contre `.. %` pour les experts.
- **Tables à 4 joueurs sans Présage (`TOU-3.e`)** : médiane d'arbres sauvés `.. %` contre `.. %` sur les autres tables à 4 joueurs [même jeu confirmé / écart de .. points à examiner].
- **Portrait descriptif des 9 Présages (`TOU-4.e`, sans cible d'égalité)** : tableau factuel des 9 cartes `#01..#29` (fréquence d'atteinte, tour médian d'arrêt, gain net d'arbres vs Tour 7).

---

## 3. Lecture de tes 12 Arbitrages de priorités (`ARB-01` à `ARB-12`)

### A. Tes 7 priorités tranchées (« X prime »)
- **`ARB-02` (Variété prime sur Prévisibilité)** & **`ARB-08` (Comprendre pourquoi prime sur Surprise)** + **`CAR-4` (Information sous paravent)** :
  - Renouvellement d'une configuration à l'autre : [élevé / modéré].
  - **Point sensible `CAR-4`** : sur 100 jetons Machine vus secrètement sous paravent, `..` se résolvent sur la case attendue, `..` sont modifiés à l'Ouverture par un allié/effet, et **`..` voient leur cible ou leur défense modifiée en plein cours d'Assaut** (cartes/cas principaux : `[liste]`).
- **`ARB-04` (Personnalité des Peuples prime sur Équilibre strict)** : signatures très distinctes / proches ; écart maximal de contribution collective entre Peuples = `.. %` d'arbres ; souffrance du secteur personnel (`PEU-1.g`) : [Peuple le plus exposé : `..` avec `..` arbres de moins que ses voisins avant Repousse — à juger selon ta marge de tolérance].
- **`ARB-05` (Fidélité table physique prime sur Fluidité en ligne)** : bilan principal établi sans pénaliser les cartes interactives ; les arrêts propres au différé BGA sont isolés en section 5.
- **`ARB-06` (Profondeur habitués prime)**, **`ARB-09` (Partie resserrée prime)**, **`ARB-10` (Chacun compte autant prime)** : synthèse factuelle de l'écart experts/débutants, du poids d'intendance du Cœur et de l'écart d'activité entre le joueur le plus sollicité et le joueur le plus discret d'une même table.

### B. Tes 5 « Refus d'opposer » (tenus ensemble ou en tension ?)
- **`ARB-01` (Tension ET Maîtrise)** : [état conjoint].
- **`ARB-03` (Simplicité des règles communes ET Richesse des Grandes Cartes)** : `..` gestes automatiques du Cœur par décision de joueur, contre `..` effets portés par les Grandes Cartes (non plafonnés conformément à `ZL-01`).
- **`ARB-11` (Toutes les cartes utiles ET Quelques cartes inoubliables)** : [nombre de cartes quasi mortes en bas de tableau] face à [`.. / 197` configurations disposant d'au moins une carte rare à fort impact unitaire (`CAR-1.d`)].
- **`ARB-07` (Propos ET Confort)** & **`ARB-12` (Silence déductif ET Chaleur autour de la table)** : `.. %` du poids des choix se joue paravents fermés ; le reste est renvoyé aux observations sur table ci-dessous.

---

## 4. Portrait individuel des 6 Peuples (de 3 à 6 joueurs) et des 30 Grandes Cartes

### A. Constance de 3 à 6 joueurs (`PEU-3`) et bilan des 6 Peuples (`PEU-1`)
- Tableau `3J / 4J / 5J / 6J` en Normal et Difficile (médiane d'arbres sauvés, densité de vraies décisions par joueur, stabilité du poids de chaque Peuple).
- Fiche par Peuple (*Mammifères, Reptiles, Oiseaux, Humains, Entités, Insectes*) : signature de jeu, apport en arbres au collectif, exigence d'apprentissage (*tolérée*), état moyen de son propre secteur avant Repousse, voisinages les plus porteurs ou les plus rudes.

### B. Les 30 Grandes Cartes (`CAR-1`, `CAR-2.f`, `CAR-2.g`, sans plafond `ZL-01`)
*(Les liens restés inertes sur une partie ne sont jamais comptés comme défauts, `COO-2.a`.)*
- Tableau complet `#01` à `#30` : `% construite quand présente` · `Tour médian` · `% activée` · `% enracinée` · **`Gain net d'arbres apporté à la table (sonde avec/sans texte)`** · `Écart entre 3J et 6J` · `Concordance B3/B4/B6`.
- Mise en lumière descriptive (sans couperet) :
  1. **Queue basse de valeur apportée (`CAR-2.f`)** : cartes qui ne changent presque rien au nombre d'arbres sauvés (ou coûtent plus en bâtisseurs qu'elles ne rapportent).
  2. **Queue haute de valeur apportée (`CAR-2.f`)** : cartes qui creusent un très grand écart sur toute la table par rapport aux autres.
  3. **Cartes très dépendantes du nombre de joueurs (`CAR-2.g`)** : soumises à ton arbitrage (à garder telles quelles si leur originalité ou leur rôle d'équilibrage le justifie).
  4. **Signaux propres à une seule famille de bots (`VER-3.d = ?`)** : cartes où `B6` (sans barème) réussit là où `B3/B4` échouent, ou inversement.

---

## 5. Questions ciblées pour tes micro-essais humains (ce que la simulation ne peut pas trancher)

### A. Sur table physique (3 à 5 parties ciblées)
1. **Durée réelle et confort de manipulation (`PRO-2`, `ARB-03`, `ARB-09`)** : chronométrage réel sur la configuration `[Cercle #.. à 5J/6J le plus dense en opérations]` pour vérifier le cap d'1 h 30+ et le ressenti des gestes du Cœur.
2. **Clarté rédactionnelle des collisions d'Ouverture/Clôture (`LR-04`)** : faire jouer sans intervention de l'auteur les `[N]` paires de cartes `#X + #Y` repérées en co-intervention fréquente par le moteur.
3. **Dynamique de leader paravents ouverts (`COO-3`) et plaisir des Peuples (`PEU-1.e`, `LR-06`)** : observer sur `[Cercle #.. où la part de décisions paravents ouverts est maximale]` si un joueur expérimenté dicte l'Ouverture/Accalmie, et recueillir l'envie de rejouer le Peuple `[Peuple au secteur le plus exposé en M6.4]`.
4. **Ancrage thématique et cartes de signalisation muette (`CAR-1`, `#30 Tisseur`, `WAVE2_CONFIRM`)** : vérifier si de vrais regards/déductions humaines tirent davantage parti des cartes `[liste]` que les bots.

### B. Sur Board Game Arena — En direct vs En tour par tour différé (`LIG-1`, `LIG-2`, `ARB-05`)
1. **En direct sans messagerie** : lisibilité à l'écran des enchaînements d'Assaut sur les `[cartes signalées en CAR-4]` lorsque l'information vue sous paravent est bousculée avant sa case.
2. **En différé tour par tour (jugé séparément)** : la simulation relève en moyenne `..` arrêts séquentiels individuels par partie (`fenetre_simultanee = false`). Les sources qui réveillent le plus souvent un joueur à distance pour un choix presque toujours passé ou évident sont :
   - `[Source / Carte #..]` : `..` arrêts/partie dont `.. %` passés ou sans impact sur la suite → **Question d'essai différé** : faut-il proposer sur BGA une case de pré-réponse conditionnelle (sans toucher à la règle physique, `ARB-05`), ou l'arrêt reste-t-il agréable à jouer ?
~~~

Cette architecture assure une traçabilité intégrale entre chaque ligne de code Python, chaque champ du `FactJournal` et chaque nuance exprimée — ou volontairement laissée ouverte — par l'auteur.