# Amazonia : Dernier Rempart — Contrat Moteur Scellé (Cœur V9)

**Statut :** Spécification formelle scellée de fin d'Étape 4 (15 décembre 2026), jumelle exacte de `docs/sources_v9/livret_regles_coeur.md`.
**Cibles :** Moteur de simulation déterministe (`amazonia-sim-lab`, Python / PyPy 3.11) et machine à états serveur / client pour *Board Game Arena* (PHP 8.4 / ES6+).

---

## 1. Paramètres immuables de partie & Ordre universel

* **Joueurs et assise :** `N in {3, 4, 5, 6}` sièges indexés `0 .. N-1` en cercle (`voisin_gauche(s) = (s - 1) mod N`, `voisin_droite(s) = (s + 1) mod N`, adjacence maintenue même si un rayon est rasé). Chaque siège incarne un Peuple distinct dans `{M, R, O, H, E, I}` (394 assises orientées à rotation près).
* **Ordre universel unique :** `M -> R -> O -> H -> E -> I` (familles : `Animaux = {M, R, O}`, `Oniriques = {H, E}`, `Essaim = {I}`). Sur un même rayon : `ABATTEUSE -> BULLDOZER`. Un même joueur ordonne librement ses propres effets simultanés.
* **Quatre modes de difficulté matériels (0 modification de règle) :**
  * `DECOUVERTE` : Face 1 `(2, 2, 2, 2, 3)` · `start_bull = 1, start_abat = 2`
  * `NORMAL` : Face 1 `(2, 2, 2, 2, 3)` · `start_bull = 2, start_abat = 3`
  * `TENDU` : Face 2 `(1, 1, 3, 3, 3)` · `start_bull = 1, start_abat = 2`
  * `EXPERT` : Face 2 `(1, 1, 3, 3, 3)` · `start_bull = 2, start_abat = 3`
* **Piste des Tactiques (ordre fixe unique des 6 cases `c in 1..6`, `clair -> sombre`) :**
  * `1, 3` : `AU_LOIN -> SUR_PLACE`
  * `2, 5` : `SUR_PLACE -> DEVANT`
  * `4, 6` : `DEVANT -> SUR_PLACE`

---

## 2. Représentation d'état complet (`State`) & Mise en place (Zéro « Tour 0 »)

Aucun état n'est dérivé d'un événement passé non matérialisé sur le plateau (`dette_memoire == 0`).

1. **Horloge :** `tour in 1..7`, `etape in 1..5`, `paravents_ouverts: bool`, `col_flipped[1..6]: bool` (au début du Tour `t`, exactement `col_flipped[1..t-1] == True`).
2. **Forêt (`r in 0..N-1`, `p in 1..5`, `1` = bordure, `5` = cœur) :**
   * `arbres[r][p] >= 0`, `souches[r][p] >= 0`, `arbres[r][p] + souches[r][p] <= dotation[p]`.
   * `est_boisee(r, p) <=> (arbres[r][p] + souches[r][p]) >= 1`. Toute parcelle à `0` est définitivement vide et sautée par `Avancer`, `Reculer` et la ponte voisine.
   * `dernier_rempart(r) = max { p | est_boisee(r, p) }` (`None` si `is_ray_empty(r)`).
   * Pièces sur parcelles boisées : `insectes[r][p] in 0..5`, `pieges[r][p] in 0..2` (cumul et cohabitation avec machines autorisés), `nid[r][p] in {0} U {1..5}` (max 1 Nid par parcelle, cohabite avec machines), `duel_pos in {None} U {(r, p)}`.
3. **Machines (`r in 0..N-1`, `mt in {ABATTEUSE, BULLDOZER}`) :**
   * `mach_pos[r][mt] in 0..5` (`0` ssi `mach_retired[r][mt] == True`), `mach_alt[r][mt] in 0..3` (cumul d'anneaux autorisé), `mach_col[r][mt] in 0..6`, `mach_boxed[r][mt]: bool`.
4. **Frontières & Tuiles (`2 * N` emplacements orientés `[Gouverneur -> Voisin]`) :**
   * `slot_status[sl] in {A_CONSTRUIRE, ACTIVE, REPOUSSE}`.
   * `La Piste des Gardiens` (active ssi `nb_animaux >= 1`) : **3 bandeaux (`PARADE`, `FURTIVITE`, `ENTRAIDE`) de 2 cases à plat chacun** (`len(gardiens_by_trig[t]) <= 2`, 6 cases au total) + `temoin_eveil_couche: bool`. Chaque Gardien possède `allowed_triggers(tid)` de taille `1` ou `2` ; une fois posé sur un bandeau `t`, il ne change jamais de bandeau et ne réagit qu'à `t`.
   * `Rêves sur La Piste des Tactiques` : `reve_by_col[1..6] in {0} U {1..10}` (**max 1 Rêve par case**) + `tambour_reve in {0} U {1..10}` (uniquement sur un Rêve actif).
5. **Sac, Patron & Défenseurs :**
   * `bag: list[Token]` sans défausse externe, remélangé uniformément après chaque réinsertion ; `patron_ray in {None} U {0..N-1}` (persiste d'un tour sur l'autre tant qu'aucune Percée ne survient sur `patron_ray`, y compris si `patron_ray` est déjà rasé).
   * `def_loc[s][0..1]` dans `{MAIN, FORET(r,p), FRONTIERE(sl), REVE(r_num), SAC, PARAVENT(holder)}` (au plus 1 pion de `s` dans `{SAC, PARAVENT}`).
   * Tirages sous paravent : `hand_card[s]`, `hand_d1[s] in 0..6`, `hand_d2[s] in 0..6`.
6. **Dotations fixes de mise en place (ouverture directe au Tour 1 sans décision préalable) :**
   * Sac initial = `2 * N` jetons Machine des Peuples présents + `PATRON` ; `2` Défenseurs en `MAIN` par joueur.
   * `M` : `Duel` en réserve (`duel_pos = None`).
   * `R` : `pieges[s_R][start_abat + 1] = 1`, `r_trap_reserve = 1`.
   * `O` : 2 dés, aucune pièce posée.
   * `H` : `Tambour` en réserve (`tambour_reve = 0`).
   * `E` : `mach_alt[s_E][ABATTEUSE] = 1`, `alt_reserve = 2`.
   * `I` : `insectes[s_I][start_abat] = 1`, `insectes[s_I][start_abat + 1] = 1`, `essaim_reserve = 3`.

---

## 3. Cloisonnement informationnel (`Obs` joueur & client BGA)

* **Ordre du sac :** jamais exposé à aucun joueur ni bot.
* **Étanchéité des infiltrations (`paravents_ouverts == False`) :** pour tout pion Défenseur dont `def_loc[s][i] in {SAC, PARAVENT}`, la vue publique retourne exclusivement `EN_INFILTRATION` ; l'interface BGA affiche un compteur unique regroupant les Défenseurs dans le sac et ceux piochés sous paravent.
* **Paravents fermés (Étapes 1 et 2) :** le siège `s` lit uniquement `(hand_card[s], hand_d1[s], hand_d2[s])`. Pour tout `s' != s`, il voit seulement `has_draw = (hand_card[s'] != NONE)` (aucune fuite sur la nature du palet ni sur les dés).
* **Paravents ouverts (fin d'Étape 2 -> fin d'Étape 5) :** `paravents_ouverts = True` après le retrait secret du 2nd dé de `O` ; tous les `hand_card` et `hand_d1` deviennent publics (`hand_d2 == 0` partout).

---

## 4. Transitions d'un tour (Étapes 1 à 5) & Automatismes BGA (`0 clic`)

### Étape 1 — Menace *(automatique serveur, 0 arrêt BGA)*
1. `paravents_ouverts = False`. Dans l'ordre `M -> I`, chaque siège `s` pioche dans `bag` (si `bag` vide : `hand_card[s] = NONE`) :
   * Jeton Machine `(r_m, mt)` avec `is_ray_empty(r_m)` -> `mach_boxed[r_m][mt] = True`, repiocher immédiatement.
   * `PATRON` -> `patron_ray = s` (même si `is_ray_empty(s)`), repiocher immédiatement.
   * Jeton Machine valide -> `hand_card[s] = card`, lancer `1d6` (`2d6` si `peuples[s] == O`).
   * Défenseur infiltré `(os, od)` -> `def_loc[os][od] = PARAVENT(s)`, `hand_card[s] = card`, `hand_d1[s] = hand_d2[s] = 0` (**aucun lancer de dé fictif**).

### Étape 2 — Pose muette & Choix secret du dé des Oiseaux *(fenêtres simultanées BGA)*
1. **Vague 1 (`multiactiveplayer`, tchat verrouillé) :** tous les sièges posent 1 Défenseur de `MAIN` au clic franc sans annulation sur :
   * `FORET(r, p)` boisée avec `r == s` (ou tout `r` si `is_ray_empty(s)`) ;
   * `FRONTIERE(sl)` avec `slot_status[sl] == A_CONSTRUIRE` et `count_defs(sl) < 2`, sur les 2 frontières de `s` — ou **sur toutes les frontières de la table si `peuples[s] == O`** (*Envol*). **Accueil libre :** aucune condition de disponibilité d'accueil en jeu n'est requise à l'Étape 2 (repère visuel non bloquant sur BGA si `reve_by_col[6] != 0`) ;
   * `REVE(r_num)` actif avec `count_defs(r_num) < 2`.
2. **Vague 2 (`multiactiveplayer`) :** sièges ayant encore 1 Défenseur en `MAIN` (passage `0 clic` sinon), sur toute `FORET` boisée, toute `FRONTIERE` `A_CONSTRUIRE` `< 2` pions, ou tout `REVE` actif `< 2` pions.
3. **Accessoires liés au clic de pose (1re ou 2e vague, case à cocher BGA) :** `M` peut joindre `Duel` sur `FORET(r, p)` si `duel_pos is None` ; `H` peut joindre `Tambour` sur `REVE(r_num)` si `tambour_reve == 0`.
4. **Clôture du silence — Dé de `O` :** si `O` joue, détient un jeton Machine et `hand_d1[s_O] != hand_d2[s_O]`, `O` sélectionne le dé retenu (`0 clic` si double identique ou pas de machine) -> `hand_d2[s_O] = 0`, puis `paravents_ouverts = True`.

### Étape 3 — Constructions *(ordre `M -> I` des Gouverneurs, `0 clic` sur tout choix forcé)*
1. Si un Gouverneur a ses 2 tuiles à 2 Défenseurs, il choisit l'ordre (pertinent ssi partage d'accueil ou déclenchement d'*Entraide*). Pour chaque tuile `sl` à 2 Défenseurs :
   * **Gardien :** `avail = [t for t in allowed_triggers(tid) if len(gardiens_by_trig[t]) < 2]`. Si `len(avail) == 0` -> échec (reste sur frontière) ; `len(avail) == 1` -> pose à plat automatique à **`0 clic`** (inclut le rabattement obligatoire d'un double déclencheur dont l'autre bandeau est plein) ; `len(avail) == 2` -> **`1 clic`** du Gouverneur.
   * **Rêve :** si `reve_by_col[6] == 0` -> pose automatique en case 6 à **`0 clic`** ; sinon échec.
   * **Nid :** `cells = [(r, p) boisée sans autre Nid sur frontier_rays(sl)]`. `0` -> échec ; `1` -> pose auto **`0 clic`** ; `>= 2` -> **`1 clic`** de `I`.
   * Si mise en jeu réussie : `slot_status[sl] = ACTIVE`, retour immédiat des 2 bâtisseurs en `MAIN`, puis si `2 Peuples distincts` -> déclencher le bandeau `ENTRAIDE` pour ces 2 sièges (le Gardien tout juste posé sur `ENTRAIDE` s'allume).
2. **Nettoyage des frontières :** tout Défenseur resté sur une frontière retourne en `MAIN` (`0` pion sur les frontières à l'entrée de l'Étape 4).

### Étape 4 — Engagement (4.A) & Assaut des cases `1 -> 6` (4.B)
* **4.A.1 Jetons Machine (`0 clic` partout) :** tout jeton Machine révélé est posé sur `mach_col[r_m][mt] = hand_d1[s]` (ou `mach_boxed = True` si rayon rasé), `hand_card[s] = NONE`.
* **4.A.2 Défenseurs infiltrés (ordre `M -> I` des piocheurs `s`) :** cibles = machines non retirées sur `{s, voisin_gauche(s), voisin_droite(s)}` pouvant `Reculer(1)`. `0` cible -> `0 clic` ; `1` cible -> `Reculer(1)` auto à `0 clic` ; `>= 2` cibles -> `1 clic` de `s`. Le Défenseur rentre dans la `MAIN` de son propriétaire (avant résolution des éventuels Gardiens `FURTIVITE`).
* **4.A.3 Éclosion des Nids (si `I` joue) :** pour chaque Nid actif, si `essaim_reserve > 0`, `Pondre(1)` sur `{parcelle du Nid, 1re boisée vers bordure, 1re boisée vers cœur}` (`0 clic` si `essaim_reserve == 0` ou `1` seule parcelle).
* **4.B Parcours séquentiel `col = 1 .. 6` :**
  1. **Rêve défendu (`reve_by_col[col] == r_num > 0` avec `1` ou `2` Défenseurs) :**
     * Si `2 Défenseurs` ET `>= 1` jeton Machine en `col` : **Étouffement obligatoire** (`0 clic` si `1` machine, `1 clic` du Gouverneur si `>= 2`) -> `Étouffer(rm, mt)` ; si `E` figure parmi les 2 Défenseurs, `Altérer(rm, mt)` ; puis fenêtre d'effet du Rêve.
     * Sinon : fenêtre d'effet du Rêve, puis `Glisser(r_num)`.
     * Si `tambour_reve == r_num` : `tambour_reve = 0` + `Glisser(r_num)` (s'il est encore actif sur la piste).
     * **Clôture systématique (y compris si sorti en `REPOUSSE` depuis `col == 1`) :** retour des Défenseurs en `MAIN`, puis déclencher `ENTRAIDE` si `2 Défenseurs de 2 Peuples distincts`.
  2. **Machines restantes en `col` (ordre `M -> I` du rayon `rm`, puis `ABATTEUSE -> BULLDOZER`, `0 clic` pendant les 4 pas) :**
     * **Pas 1 (`mach_alt[rm][mt] > 0`) :** `mach_alt -= 1`, `alt_reserve += 1`, `Reculer(rm, mt)`, remettre le jeton au sac -> **Fin**.
     * **Pas 2 (Déplacement) :** `AU_LOIN` -> `Avancer(rm, mt, 2)` ; `DEVANT` -> `Avancer(rm, mt, 1)` ; `SUR_PLACE` -> immobile.
     * **Pas 3 (`pieges[rm][p] > 0`) :** `pieges[rm][p] -= 1`, `r_trap_reserve += 1`, `Reculer(rm, mt)` (Défenseurs, Duel et Insectes restent sur `(rm, p)`), remettre le jeton au sac -> **Fin**.
     * **Pas 4 (Combat sur `(rm, p)`) :** `Seuil = max(1, dot[p] - 1)` (`AU_LOIN`), `dot[p]` (`DEVANT`), `dot[p] + 1` (`SUR_PLACE`). Compter `F = nb_defs + (1 si duel_pos == (rm,p)) + insectes[rm][p]`, puis renvoyer immédiatement tous les Défenseurs de `(rm, p)` en `MAIN` et un éventuel `Duel` en réserve.
       * `F >= Seuil` (**PARADE**) : dépenser `max(0, Seuil - nb_defs - b_duel)` Insectes en réserve, déclencher `PARADE(rm)`, remettre le jeton Machine au sac.
       * `F < Seuil` (**PERCÉE**) : `temoin_eveil_couche = True` (si `nb_animaux >= 1`). Si `p == dernier_rempart(rm)` OU `patron_ray == rm` -> `arbres = 0, souches = 0` (**Coupe rase**) ; sinon `ABATTEUSE` -> `souches = souches + arbres - 1, arbres = 0` / `BULLDOZER` -> `arbres = max(0, arbres - 1), souches = 0`. Si `arbres + souches == 0` -> `vider_parcelle(rm, p)` *(sans déclencher `FURTIVITE`)*. Si `patron_ray == rm` -> **Démonter** `1` tuile `ACTIVE` gouvernée par `peuples[rm]` (`0 clic` si `0` ou `1`, `1 clic` de `rm` si `2`), puis remettre `PATRON` au sac (`patron_ray = None`). Remettre le jeton Machine au sac.

### Étape 5 — Fin du Tour 7, ou Accalmie -> Bilan -> Ménage
1. Si `all(col_flipped)` (fin Tour 7) -> aller directement au **Décompte final** (sans Accalmie).
2. **5.1 Accalmie (`multiactiveplayer` unique, `0 clic` pour tout joueur sans action légale) :** `<= 1` action par joueur consommant 1 Défenseur en `FORET` :
   * `S'infiltrer` (tout Peuple ayant ses 2 Défenseurs hors `{SAC, PARAVENT}`) : glisser 1 de **ses propres** Défenseurs en `FORET` dans `bag` (**priorité absolue** sur son propre pion face à tout prélèvement allié sur la même parcelle).
   * `Enraciner` (`M, R, O` : Gardien actif gouverné ; `I` : Nid actif gouverné) : reprendre en `MAIN` 1 Défenseur d'une parcelle boisée de `frontier_rays(sl)` -> `Enraciner(sl)`.
   * `Tendre un Piège` (`R`) : reprendre en `MAIN` 1 Défenseur de **toute parcelle boisée `(r, p)`** (même avec machine ou Piège) et y placer 1 Piège (pris en réserve par défaut à 1 clic BGA si `r_trap_reserve >= 1`, ou déplacé d'une autre parcelle).
   * Conflits résiduels entre alliés sur une même parcelle résolus dans l'ordre `M -> I`.
3. **5.2 Bilan (arrêt automatique obligatoire) :** fin immédiate si `(not temoin_eveil_couche and G_rep >= nb_animaux + 1)` (*Éveil*) ou `(R_rep >= nb_oniriques + 1)` (*Sommeil*).
4. **5.3 Ménage (`0 clic`) :** tous les Défenseurs en `FORET` -> `MAIN` ; `duel_pos = None` ; **`patron_ray` inchangé** ; `temoin_eveil_couche = False` ; `col_flipped[tour - 1] = True` ; `tour += 1`.
5. **Décompte final (`0 clic`) :** chaque flèche d'une tuile en `REPOUSSE` convertit `1` Souche en `1` Arbre debout sur le rayon pointé (dans la limite des Souches de ce rayon). Score commun = somme totale des `arbres[r][p]`.

---

## 5. Les 8 Verbes atomiques, Pare-feu & Invariants matériels (0 défaut exigé)

* **Verbes atomiques :** `Avancer(rm, mt, k)` (saute vides, bute sur `dernier_rempart`, ignore Pièges traversés) · `Reculer(rm, mt)` (1 parcelle boisée vers bordure ; allume `FURTIVITE(rm)` ssi déplacement effectif ET source != Gardien) · `Étouffer(rm, mt)` (retour sac + mélange) · `Altérer(rm, mt)` (`+1` anneau si `alt_reserve >= 1`) · `Glisser(r_num)` (`col > 1` : décale en `col - 1` si libre ; `col == 1` : `Enraciner`) · `Pondre(k)` (`min(k, essaim_reserve)` depuis la réserve uniquement) · `Démonter(sl)` (retour frontière `A_CONSTRUIRE` + restitution Défenseurs/Tambour) · `Enraciner(sl)` (retour frontière `REPOUSSE` + restitution Défenseurs/Tambour).
* **Hooks Étape 5 (30 tuiles) :** portée par défaut = `frontier_rays(sl)` ; garantie matérielle du duo `[Gouverneur -> Voisin]` (les 2 Peuples sont toujours en jeu) ; verbes additionnels réservés aux tuiles = `Régénérer(r, p)` (`1 Souche -> 1 Arbre`) et `Piéger(r, p)` (`1 Piège de la réserve de R`) ; greffes Rêves `QUAND_ETOUFFE` / `QUAND_GLISSE` ; synergie à 1 rebond conservée (un Rêve ou Nid qui fait `Reculer` allume `FURTIVITE`, mais aucun Gardien n'allume jamais aucun Gardien).
* **Invariants vérifiés à chaque fin d'étape :**
  1. Pour tout `(r, p)` : `0 <= arbres + souches <= dotation[p]`, et `arbres + souches == 0 => aucune pièce sur (r, p)`.
  2. Conservation fermée des réserves : `sum(pieges) + r_trap_reserve == (2 si R sinon 0)` ; `sum(mach_alt) + alt_reserve == (3 si E sinon 0)` ; `sum(insectes) + essaim_reserve == (5 si I sinon 0)`.
  3. Conservation des Défenseurs : pour chaque siège `s`, `2` pions au total et `count({SAC, PARAVENT}) <= 1` ; `0` pion sur `FRONTIERE` aux Étapes 4 et 5 ; `0` pion en `FORET` après le Ménage.
  4. Conservation du sac : `count_bag(PATRON) + (1 si patron_ray != None sinon 0) == 1` ; pour chaque `(r, mt)`, `in_bag + under_paravent + on_track + mach_boxed == 1`.
  5. Capacités des pistes : `<= 2` Gardiens par bandeau (`<= 6` au total, chacun sur un bandeau de `allowed_triggers`) ; `<= 1` Rêve par case `1..6` ; `<= 1` Nid par parcelle boisée.
