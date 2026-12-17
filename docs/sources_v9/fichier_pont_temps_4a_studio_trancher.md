# Fichier-Pont — Passe 4A : Refonte ergonomique du Studio V9 (« Vue Trancher » & Boussole d'Auteur)

**Date :** 17 décembre 2026
**Statut :** Contrat fonctionnel d'exécution de la **Passe 4A** (`amazonia-sim-lab`, branche `main`, à la suite du tir complet `61f5f86`).

---

## 1. Périmètre strict, préservation des données VM & garde-fous `verify_lot.py`

1. **Zéro modification du moteur, des bots, des campagnes ni du SSOT :**
   - `engine/`, `bots/`, `campaigns/`, `contracts/tiles_candidates_v9.json` (`schema_version: "9.3ter"`), `docs/sources_v9/livret_regles_coeur.md`, `docs/sources_v9/contrat_moteur_coeur.md` et `docs/sources_v9/audit_simulateur_temps_3ter.md` restent strictement intouchés (`git diff` vide sur tous ces chemins).
   - Aucune campagne de simulation n'est relancée : l'empreinte `engine_bots_sha256` reste valide.
2. **Préservation impérative des résultats VM PyPy (`61f5f86`) :**
   - Ne jamais supprimer, vider ni écraser `data/studio_metrics_v9.json` ni les digests/rapports dans `data/digests_executifs/` et `data/rapports/`.
   - `uv run python scripts/build_studio_v9.py` doit compiler `docs/data/studio_bundle_v9.js` en embarquant les métriques complètes présentes dans `data/studio_metrics_v9.json` (`metrics_loaded: true`), tout en continuant à fonctionner proprement (`metrics_loaded: false`) lorsqu'on l'appelle sur un répertoire temporaire sans métriques dans les tests unitaires.
3. **Contraintes techniques Web & Portique (`verify_lot.py`) :**
   - 100 % HTML5 / CSS3 / ES6+ vanilla pur, sans framework, fonctionnel à l'identique en `file://` local et sur GitHub Pages.
   - **Interdiction stricte de toute chaîne `http://` ou `https://`** dans `docs/index.html`, `docs/studio_v9.css` et `docs/studio_v9.js` (y compris dans les commentaires, vérifié par `verify_lot.py`).
   - Encodage UTF-8 sans BOM et fins de ligne LF (`\n`) partout ; ajouter `"docs/sources_v9/fichier_pont_temps_4a_studio_trancher.md"` à la liste des fichiers vérifiés (BOM/CRLF) dans `verify_lot.py`.

---

## 2. Réorganisation du Studio en 4 onglets centrés sur la décision (`docs/index.html`)

Remplacer l'ancien Onglet 3 (*Établi* vertical) par un nouvel **Onglet 1 d'ouverture focalisé « Trancher »**, afin d'éliminer toute redondance tout en conservant 100 % des fonctionnalités :

1. **`1. Trancher les 30 Tuiles`** *(onglet actif à l'ouverture)* :
   - **Zone A (en haut) — Fiche de décision « Une tuile à la fois » :** comparaison côte à côte des 2 ou 3 variantes de la tuile courante, navigation Précédente / Suivante / Suivante non tranchée (et flèches clavier `←` / `→` hors champs de saisie), texte complet lisible, Boussole d'Auteur à 3 repères, boutons d'arbitrage à 3 choix et note d'auteur de la tuile.
   - **Zone B (au milieu) — Carte cliquable des 30 tuiles :** sélecteur de rangement en 3 modes (*Par facilité de choix [4 piles]* par défaut · *Par Peuple Gouverneur [6 × 5]* · *Par Lot [1 à 4]*) + filtre rapide (*Toutes (30)* · *À trancher* · *À retravailler* · *Retenues* · *Alertes*), où chaque ligne affiche le nom de la tuile, ses blasons et ses pastilles carrées `A / B / C` colorées par verdict et marquées selon le choix de l'auteur. Cliquer sur une tuile l'ouvre dans la Zone A et remonte doucement vers la fiche.
   - **Zone C (en bas) — Tableau de bord « Votre catalogue en construction » & Partage :** compteurs synthétiques en temps réel, boutons **`Copier mes choix pour Gemini`**, **`Exporter JSON`**, **`Importer JSON`**, **`Tout effacer`** (avec double clic de confirmation sans `window.confirm` bloquant ou avec confirmation claire), zone de secours presse-papiers et encadré méthodologique court expliquant comment lire les verdicts et le curseur d'équilibre.
2. **`2. Explorateur des 15 Frontières`** :
   - Conserve ses filtres (Lot, Peuple / Portrait des 5 tuiles gouvernées, Famille, Nature, Verdict éditorial, Recherche plein texte, Déplier A/B/C, Basculer Mini-Tuiles Recto/Verso).
   - Remplace dans chaque Grande Carte l'ancien pavé brut de 12 statistiques par la **même Boussole d'Auteur épurée** (Verdict + phrase explicative + 3 repères visuels + alliance/alerte BGA conditionnelle + tiroir `<details>` replié `Chiffres détaillés`).
   - Replie par défaut la matrice chiffrée `2×2 / 3×3` de chaque frontière dans un `<details class="frontier-duel-drawer">` discret (`Affinités chiffrées de cette frontière (2×2)`), afin de ne plus surcharger la vue d'exploration.
3. **`3. Simulateur de Table & Planche A4`** :
   - Conserve la Roue de la Forêt sur les 394 tables, le constructeur libre, les diagnostics `(a)` à `(e)`, le bloc `(f)` reformulé en français simple sans sigles bruts (*Probabilité de vivre un twist à temps*, *Rythme estimé sur Board Game Arena*, *Variantes marquées « À retravailler » présentes sur cette table*) et l'impression prototype A4 `@media print` intacte.
   - Le bouton « Charger mes choix » applique pour chaque tuile : la variante `★ Retenue` (`locked`), sinon la première variante `🛠 À retravailler` (`rework`), sinon `"A"`.
4. **`4. Livret de règles Cœur V9`** : inchangé.

Dans l'en-tête global (`header`), mettre à jour le sous-titre (`Amazonia : Dernier Rempart · Étape 5 / Temps 4`) et la pastille de progression dynamique : `★ X retenues · 🛠 Y à retravailler · Z ouvertes / 30` (accompagnée d'une fine barre de progression visuelle sur 30 tuiles).

---

## 3. Les 4 états d'arbitrage d'auteur & Compatibilité `localStorage` / JSON

Conserver la clé `localStorage` existante `amazonia_studio_v9_arbitrages_v1` avec la structure rétrocompatible `{ statuses: {}, notes: {}, currentTileId: "G1" }` :

- **`"open"` (état neutre par défaut, clé absente de `statuses`)** : variante laissée ouverte (éligible pour l'optimiseur de catalogues du Temps 4). Aucun 4e bouton `"Ouvert"` n'est nécessaire : cliquer à nouveau sur un bouton actif (`Retenue`, `À retravailler` ou `Écartée`) ramène simplement la variante à l'état neutre `"open"`.
- **`"locked"` (bouton `★ Retenir` -> actif `★ Retenue`, vert forêt)** : coup de cœur retenu pour cette tuile. Il ne peut y avoir qu'**au plus une** variante `"locked"` par tuile (activer `"locked"` sur `B` retire `"locked"` — ou `"rework"` si on préfère, non : retire uniquement `"locked"` — sur les autres variantes de la même tuile).
- **`"rework"` (bouton `🛠 À retravailler`, ambre/cuivre)** : marque une variante dont l'idée thématique ou ludique plaît à l'auteur mais dont le texte, la condition ou le coût en clics mérite une retouche avant le catalogue final. Cliquer pour activer `"rework"` met en évidence et donne le focus au champ de note de la tuile (avec un `placeholder` invitant à préciser l'intention ou l'ajustement souhaité, sans écraser une note existante).
- **`"discarded"` (bouton `✕ Écarter` -> actif `✕ Écartée`, rouge brique doux)** : estompe visuellement le corps de la variante (`opacity: 0.48` hors barre de boutons) et l'écarte de la sélection. Si **toutes** les variantes d'une tuile sont `"discarded"`, afficher une bannière d'alerte claire en haut de la fiche et compter la tuile dans les alertes.

**Compatibilité Import JSON :** lors d'un import JSON, accepter aussi bien `{ statuses, notes }` (format Studio) que `{ s, n }` (format du prototype externe `Vue Trancher`), en filtrant proprement les valeurs dans `{"locked", "rework", "discarded"}`.

---

## 4. Traduction déterministe des métriques en « Boussole d'Auteur » (`scripts/build_studio_v9.py` & `docs/studio_v9.js`)

Avant de coder le mapping, inspecter la structure exacte de `data/studio_metrics_v9.json` produite au commit `61f5f86` pour lire sans erreur chaque champ de `metrics` (et les synergies inter-frontières). Lorsque `metrics` est présent sur un profil, calculer de manière déterministe (soit dès `scripts/build_studio_v9.py` dans un sous-objet `editorial` attaché à chaque profil + repris par `studio_v9.js`, soit via une fonction pure unique testée) les éléments suivants :

### 4.1. Dictionnaire officiel des 30 questions éditoriales par tuile (`TILE_QUESTIONS`)

Associer à chacune des 30 tuiles sa question de choix d'auteur :
- `G1` : `"Le fauve reste-t-il à l'affût pour sauver un combat (A), ou se cache-t-il dans le sac pour frapper par surprise (B) ?"`
- `G2` : `"Priver Le Patron d'un jeton Machine hors du sac (A), ou récompenser un Piège tendu derrière la machine (B) ?"`
- `G3` : `"Faire voltiger un allié autour de la table (A), défendre deux parcelles avec le Duel (B), ou réveiller un autre Gardien (C) ?"`
- `G4` : `"Dévier une machine avec le second dé des Oiseaux (A), coucher un Arbre pour l'Étouffer (B), ou piquer en renfort dessus (C) ?"`
- `G5` : `"Poster un guetteur en réserve sur le perchoir (A), ou remplacer à chaud un Défenseur par un Piège (B) ?"`
- `G6` : `"Révéler à découvert la prochaine pioche d'un joueur (A), ou décaler d'une case une machine annoncée (B) ?"`
- `G7` : `"Mettre des Souches à l'abri pour la fin (A), coucher un Défenseur pour rendre une Souche indestructible (B), ou faire avancer un Rêve vide (C) ?"`
- `G8` : `"Convertir le surplus de défense en Altérations (A), ou glisser un faux jeton dans le sac (B) ?"`
- `G9` : `"Enrouler un Piège pour bloquer un jeton Machine un tour (A), ou prêter un Piège comme Défenseur sur un Rêve (B) ?"`
- `G10` : `"Tendre un anneau d'Altération en embuscade au sol (A), ou camoufler toute une parcelle sous les feuilles mortes (B) ?"`
- `G11` : `"Imiter à la volée une autre tuile active (A), déplacer Le Patron à votre guise (B), ou envoyer un Défenseur vers un Rêve (C) ?"`
- `G12` : `"Pousser un grand cri unique qui Altère sa frontière avant de s'Enraciner (A), repousser depuis les Souches même en Repousse (B), ou faire sauter un Rêve vers la gauche (C) ?"`
- `G13` : `"Avaler des Insectes en forêt pour faire Reculer d'autant (A), ou éventrer un Nid pour vider d'un coup la réserve (B) ?"`
- `G14` : `"Creuser sous une case pour réduire le prochain Seuil (A), pondre deux Insectes sous la machine (B), ou couver sous un Nid pour partager son sort (C) ?"`
- `G15` : `"Déposer du pollen qui doublera un autre Gardien (A), ou pondre autour des Oiseaux en changeant de bandeau (B) ?"`
- `R1` : `"Faire résonner le Tambour en fin d'Assaut sur tous les Rêves (A), retenir captive une machine Altérée (B), ou transformer chaque coup de Tambour en Altération (C) ?"`
- `R2` : `"Adopter la mémoire d'un Rêve déjà en Repousse (A), barrer le rayon derrière chaque machine Altérée (B), ou doubler l'écho du Tambour (C) ?"`
- `R3` : `"Faire face sans Étouffer en ajoutant sa défense à toute la case (A), ou redéployer ses rêveurs en forêt après le songe (B) ?"`
- `R4` : `"Ouvrir tous les paravents dès la fin de la 1re vague (A), ou former une chaîne humaine qui stoppe l'avancée avant vos Défenseurs (B) ?"`
- `R5` : `"Réunir un Grand Conseil multi-Peuples qui glisse vite et allume Entraide (A), ou bâtir à distance n'importe quelle tuile de la table (B) ?"`
- `R6` : `"Faire refleurir les Souches sous vos Insectes au Décompte final (A), ou offrir une ultime Accalmie à la fin du Tour 7 (B) ?"`
- `R7` : `"Inverser la marche des machines activées sur sa case (A), faire Reculer les engins Altérés sans user leur anneau (B), ou Glisser aussi en Étouffant (C) ?"`
- `R8` : `"Refléter chaque Piège sur le rayon voisin en face (A), ou attirer Le Patron chez soi pour Glisser de deux cases (B) ?"`
- `R9` : `"Siffler pour déclencher aussitôt un Gardien actif (A), échanger la position des deux machines d'un rayon (B), ou Étouffer dès un seul Défenseur (C) ?"`
- `R10` : `"Rendre 1 ou 2 Insectes pour sauter d'autant de cases (A), convertir les Insectes sous les machines en Altérations (B), ou garder ouverts les paravents des Entités et des Insectes (C) ?"`
- `M1` : `"Engluer les machines sur la parcelle du Nid (A), projeter la défense du Nid sur toutes les parcelles voisines (B), ou épargner les Insectes lors d'une Parade (C) ?"`
- `M2` : `"Transformer 2 Insectes réunis en fosse-piège (A), ou faire migrer le Nid avec sa colonie avant chaque ponte (B) ?"`
- `M3` : `"Faire tomber le Guêpier en embuscade sur l'assaillant (A), charger puis catapulter la colonie n'importe où (B), ou ouvrir dès la 1re vague toute parcelle portant un Insecte (C) ?"`
- `M4` : `"Envoyer à l'Éclosion une abeille défendre un Rêve actif (A), ou compter la Ruche en Repousse vers Le Sommeil du Patron (B) ?"`
- `M5` : `"Coucher des Arbres du Nid pour multiplier les pontes (A), semer du mycélium qui accélère les Rêves sur la piste (B), ou consumer un Insecte pour préserver les anneaux d'Altération (C) ?"`

### 4.2. Calibration des 3 repères visuels par variante

Soit `d_ed` l'écart vs Étalon en vraie fin de partie (`ED`), `[ci_lo, ci_hi]` son IC95, `t_build` le tour moyen de construction (en catalogue complet si disponible, sinon solo), `mat_acts` le nombre moyen d'effets matériels réels par partie, `rooted` le taux d'enracinement (`%`), `d_bga` le delta d'arrêts BGA/tour, `tve` le taux de Twist vécu à temps (`%`, sur les `TWIST`), `sa` l'agentivité silencieuse (`%` de poses muettes modifiées), `vlp` la valeur de lecture du plateau (`pt`) et `c_cls` la classe de choix issue des bifurcations.

1. **Repère 1 — `Agit en partie ?` (`presence_level` dans `{0, 1, 2, 3}`, calibré selon le rôle) :**
   - Profils à effet unique, permanent ou de fin de partie `SINGLE_OR_EPILOGUE = {"G2:A", "G10:B", "G12:A", "G14:C", "R1:B", "R6:A", "R6:B", "M4:B"}` :
     - `3` (*"Fidèle à son rôle"*) si `mat_acts >= 0.85` ou `(tve !== null && tve >= 55)` ou `(key === "M4:B" && ci_lo > 0.3)` ;
     - `2` (*"Régulièrement"*) si `mat_acts >= 0.35` ou `(tve !== null && tve >= 30)` ou `ci_lo > 0.0` ;
     - `1` (*"Occasionnellement"*) si `mat_acts >= 0.12` ou `(tve !== null && tve >= 15)` ;
     - `0` (*"Presque jamais"*) sinon.
   - Tous les autres profils (récurrents ou continus) :
     - `3` (*"Souvent"*) si `mat_acts >= 2.0` ;
     - `2` (*"Environ 1 fois / partie"*) si `0.85 <= mat_acts < 2.0` ;
     - `1` (*"Rarement"*) si `0.15 <= mat_acts < 0.85` ;
     - `0` (*"Presque jamais"*) si `mat_acts < 0.15`.
   - Sous-texte explicatif en français (`presence_detail`) :
     - Pour `"M4:B"`, `"R6:A"`, `"R6:B"` : préciser `"carte de fin de partie · enracinée dans X % des parties"` (et mentionner `mat_acts` en français).
     - Sinon : `"X,X fois par partie · bâtie vers le tour Y,Y"` (ou `"0 déclenchement observé · bâtie vers le tour Y,Y"` si `mat_acts < 0.02`).

2. **Repère 2 — `Fait réfléchir ?` (`think_level` dans `{-1, 0, 1, 2, 3}`, `-1` affichant `?` en ambre) :**
   - `-1` (*"À voir entre humains"*) si `(c_cls === "RAIL_OU_TIRAGE_BOT" && vlp >= 0.22)` ou `key in {"R10:C", "G2:A", "R2:A"}` :
     - Sous-texte : `"vrai enjeu tactique, que des bots muets exploitent mal"` (ou pour `"R10:C"` : `"éclaire 2 paravents : précieux entre humains"`).
   - Sinon, si `vlp >= 0.25` : `3` (*"Oui, vrai dilemme"*, sous-texte `"la meilleure option dépend du plateau"`).
   - Sinon, si `sa >= 6.0` : `3` (*"Oui, oriente la pose muette"*, sous-texte `"modifie X % des placements sous paravent"`).
   - Sinon, si `vlp >= 0.12` : `2` (*"Un peu"*, sous-texte `"choix de timing ou de cible ponctuel"`).
   - Sinon, si `sa >= 3.0` : `2` (*"Oui, sans clic"*, sous-texte `"modifie X % des placements sous paravent"`).
   - Sinon, si `c_cls === "AUTOMATIQUE_SILENCIEUX"` : `0` (*"Effet direct"*, sous-texte `"s'applique tout seul sans clic"`).
   - Sinon : `1` (*"Peu d'enjeu au clic"*, sous-texte `"une option domine ou les cibles se valent"`).

3. **Repère 3 — `Équilibre` (curseur horizontal centré sur `[-5 ; +5 pt]`, plage centrale verte `[-1,0 ; +1,0 pt]`) :**
   - Position du curseur : `50 + clamp(d_ed, -5, 5) * 9.6` (`%`).
   - Libellé :
     - `|d_ed| <= 1.0` -> `"Équilibrée"` ;
     - `1.0 < d_ed <= 2.4` -> `"Un peu forte"` ;
     - `d_ed > 2.4` -> `"Très forte (à doser)"` ;
     - `-2.4 <= d_ed < -1.0` -> `"Un peu faible"` ;
     - `d_ed < -2.4` -> `"Faible en l'état"`.
   - Sous-texte : écart signé formaté en français (ex. `"+0,7 pt vs tuile générique"`).

### 4.3. Les 5 Verdicts éditoriaux & les 4 Piles de rangement

Attribuer à chaque variante l'un des 5 verdicts suivants (`verdict_key`, libellé et phrase `why` en français clair) dans cet ordre de priorité :

1. **`"bridee"` — `Idée bridée (à ajuster)`** *(badge cuivre/orange à bordure pleine)* si l'un de ces verrous mécaniques précis est détecté :
   - **Verrou BGA (`d_bga > 0.50`)** : *"Efficace sur le plateau, mais gourmande en clics en ligne (+X,X arrêt/tour) : à simplifier si vous la retenez."* (ex. `R3:B`, `G3:C`).
   - **Verrou géométrique `G7:A` (`key === "G7:A"` et `mat_acts < 0.05`)** : *"Bloquée en mode Normal : une parcelle à 2 Arbres ne laisse qu'une Souche isolée, or le texte exige 2 palets. À assouplir d'une phrase."*
   - **Verrou de placement `G2:B` (`key === "G2:B"` et `mat_acts < 0.05`)** : *"Presque jamais déclenchée en simulation faute de Piège déjà posé derrière la machine. À assouplir ou tester entre humains."*
   - **Verrou de fréquence précoce (`t_build <= 3.7` et `presence_level <= 1` et `key not in {"R6:A", "R6:B", "M4:B"}`)** : *"Bâtie à temps, mais sa condition se présente trop rarement (X fois sur 100 parties) : facile à élargir si l'idée vous plaît."* (couvre notamment `M5:C Les Spores d'envoûtement`, `G8:A La Force en trop`, `R7:A La Forêt à l'envers`, `M1:C`, `G11:C`, `R9:C`).
   - **Verrou d'embouteillage des Rêves (`famille === "REVE"` et `t_build >= 4.1` et (`presence_level <= 1` ou `d_ed < -1.5`))** : *"Arrive souvent tard en jeu (vers le tour X,X) à cause de la file d'attente en case 6 des Rêves."* (couvre `R5:A`, `R7:B`, `R7:C`, `R8:A`, `R8:B`, `R9:A`, `R9:B`, `R10:A`, `R2:B`, `R1:B`).
2. **`"table"` — `À essayer à la table`** *(badge ambre doux)* si non bridée ci-dessus et `think_level === -1` :
   - Phrase `why` adaptée : pour `"R10:C"`, *"Éclaire deux paravents dès le début du tour : un vrai levier de coordination humaine à éprouver autour de la table."* ; pour `"G2:A"` ou `"R2:A"`, *"Mécanique singulière bien équilibrée, dont le ressenti se juge surtout entre joueurs humains."* ; sinon *"Le choix compte vraiment, mais les bots muets le lisent encore mal : à départager à la table."*
3. **`"avere"` — `Fait ses preuves`** *(badge vert forêt)* si `presence_level >= 2` et `think_level >= 2` :
   - Phrase `why` : *"Agit régulièrement et propose un vrai intérêt tactique sans alourdir le rythme."* (ajouter *"Puissance élevée à doser au Temps 5."* si `d_ed > 2.4`).
4. **`"direct"` — `Utile & directe`** *(badge ardoise/sauge apaisé)* si `presence_level >= 2` et `think_level in {0, 1}` et `c_cls !== "FAUX_CHOIX"` :
   - Phrase `why` : *"Remplit clairement son rôle sans demander de clic inutile ni charger la réflexion."*
5. **`"retrait"` — `En retrait`** *(badge gris-brun discret en pointillés)* dans les cas restants (ex. `G13:B`, `M5:A`, `M2:B`, `G12:B`, `R6:A`, `R6:B`) :
   - Phrase `why` : pour `"R6:A"` et `"R6:B"`, *"Promesse de fin de bataille discrète sur le score moyen : à retenir surtout si vous aimez ce rendez-vous final."* ; sinon *"Impact modeste ou choix qui change peu l'issue de la partie en l'état."*

**Alertes & alliances conditionnelles (zéro bruit sur les cartes saines) :**
- **Pastille Rythme BGA :** affichée uniquement si `d_bga > 0.35` (`"Rythme en ligne : +X,X arrêt/tour (à surveiller à 6 joueurs)"`).
- **Ligne « Belle alliance » :** affichée uniquement si la meilleure synergie toutes frontières de la variante est **`>= +0.85 pt`** (ne jamais afficher une synergie négative ou faible !), en résolvant l'identifiant du partenaire vers son nom français complet : ex. `"Belle alliance avec : Le Rêve du Chamane (A · La Transe, +0,9 pt)"`.

**Classement automatique des 30 tuiles en 4 Piles (pour le mode de tri par défaut « Par facilité de choix ») :**
- `clair` — **`1. Une piste se détache`** : exactement 1 variante est `"avere"` (ou 1 `"direct"` nette face à `"retrait"`).
- `gouts` — **`2. À départager selon votre goût`** : au moins 2 variantes sont dans `{"avere", "direct"}` (dont au moins une `"avere"`).
- `table_ou_bridee` — **`3. Pistes humaines ou idées bridées à sauver`** : aucune variante `"avere"`, mais au moins une variante `"table"` ou `"bridee"`.
- `revoir` — **`4. Variantes sobres ou en retrait`** : les autres tuiles.

Générer aussi en haut de chaque fiche de tuile la phrase courte de **Conseil synthétique** résumant l'opposition entre ses variantes (ex. quelle piste se détache, quelles variantes font jeu égal selon le style souhaité, ou quelle variante bridée mérite un coup d'œil).

---

## 5. Design visuel de la fiche « Trancher » & du Tiroir de chiffres (`docs/studio_v9.css`, `docs/studio_v9.js`)

1. **En-tête de la tuile courante :**
   - Ligne d'identité : `G1 · Lot 1 · Frontière 1`, badges illustrés `[Mammifères ▸ Reptiles]`, bandeaux déclencheurs (`1er : Parade · 2e : Furtivité`, ou `Piste des Tactiques 6 -> 1`, ou `Forêt`), et encart visuel compact du **Verso Repousse** (`[1]`, `[1+1]` ou `[2]` avec ses flèches SVG existantes).
   - Grand titre serif de la tuile (`Le Jaguar`), **question éditoriale** bien lisible, boutons `← Précédente`, `Suivante →` et `Suivante à trancher ⏭`.
   - Bandeau crème de **Conseil synthétique** d'une ligne.
2. **Colonnes des variantes A / B (/ C) côte à côte (`grid-template-columns: repeat(auto-fit, minmax(300px, 1fr))`) :**
   - Bordure verte franche (`3px`) si `★ Retenue`, bordure cuivrée (`3px`) si `🛠 À retravailler`, corps estompé si `✕ Écartée`.
   - En-tête de variante : `Variante A · Brique de moteur` (ou `Twist singulier` + pastilles `Loi continue`, `Compatible Sac`, `Actif en Repousse`), titre de la variante, résumé court (`mini_summary`).
   - **Texte de règle complet (`rule_text`) directement affiché** avec la mise en valeur existante des verbes officiels (`formatRuleText`), afin que l'auteur lise toujours la vraie carte sans ouvrir les statistiques.
   - Badge du **Verdict éditorial** + sa phrase d'explication `why`.
   - Les **3 repères visuels alignés** :
     - `Agit en partie ?` (libellé gras + jauge à 3 barres rectangulaires + sous-texte) ;
     - `Fait réfléchir ?` (libellé gras + jauge à 3 barres ou `?` ambre + sous-texte) ;
     - `Équilibre` (libellé gras + curseur horizontal centré avec zone verte médiane + sous-texte).
   - Lignes conditionnelles uniquement lorsqu'elles s'appliquent : pastille ambre `Rythme en ligne` et/ou ligne `Belle alliance avec…`.
   - **Tiroir replié `<details>` (`Chiffres détaillés de la campagne`)** tout en bas avant les boutons : affiche uniquement une liste propre en français (`Écart vs tuile étalon (vraie fin)`, `Écart à l'horizon Tour 7`, `Contraste interne entre variantes`, `Construction (% et tour moyen)`, `Effets matériels par partie`, `Taux d'enracinement`, `Valeur de décision (bifurcations)`, `Placements muets modifiés`, `Twist vécu à temps` si Twist, `Impact arrêts BGA / tour`). Conserver l'état ouvert/fermé du `<details>` lorsqu'on clique sur un bouton de décision.
   - **Pied de carte à 3 boutons larges (`min-height: 40px`)** : `★ Retenir`, `🛠 À retravailler`, `✕ Écarter`.
3. **Zone de note d'auteur sous les colonnes** : liée à la tuile courante, sauvegarde instantanée.

---

## 6. Format de l'export « Copier mes choix pour Gemini »

Mettre à jour `buildGeminiMarkdown()` pour qu'il produise un récapitulatif directement actionnable pour la Passe 4B (retouches ciblées + optimiseur de catalogues) :
1. Compteurs de synthèse : `★ Retenues : X/30` · `🛠 À retravailler : Y` · `Tuiles laissées ouvertes à l'optimiseur : Z` · `✕ Variantes écartées : W` · `Alertes (toutes variantes écartées) : ...`.
2. **Section prioritaire « Pistes marquées 🛠 À retravailler & Notes d'auteur »** : regroupe en tête toutes les tuiles ayant au moins une variante `"rework"` ou une note non vide, avec le nom de la variante et la note complète de l'auteur.
3. **Liste complète des 30 tuiles par Lot** : indique pour chacune le statut (`★ Retenue : ...`, `🛠 À retravailler : ...`, `Ouverte entre : ...`, ou `⚠ Alerte`) ainsi que les variantes écartées.

---

## 7. Tests & Portes de validation à passer au vert

1. Mettre à jour / enrichir `tests/test_studio_catalog_v9.py` pour vérifier :
   - la présence des 30 questions éditoriales (`TILE_QUESTIONS`) et le calcul sans erreur de la Boussole d'Auteur avec **et** sans fichier `data/studio_metrics_v9.json` ;
   - la syntaxe JavaScript de `docs/data/studio_bundle_v9.js` et `docs/studio_v9.js` (`node --check`, sous garde `shutil.which("node")`) ;
   - l'absence de BOM et de CRLF sur tous les fichiers du Studio et sur `docs/sources_v9/fichier_pont_temps_4a_studio_trancher.md`, ainsi que l'absence de toute chaîne `http://` ou `https://` dans `docs/index.html`, `docs/studio_v9.css` et `docs/studio_v9.js`.
2. Recompiler `docs/data/studio_bundle_v9.js` avec `data/studio_metrics_v9.json` existant (`metrics_loaded: true`) via `uv run python scripts/build_studio_v9.py`, valider `uv run python verify_lot.py` (7/7 portes vertes) et vérifier que `git diff` est vide sur `engine/`, `bots/`, `campaigns/`, `contracts/` et `data/` avant commit et push sur `main`.
