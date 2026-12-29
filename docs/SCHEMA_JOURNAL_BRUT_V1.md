# Schéma du Journal factuel brut (`fact-journal-v1`)

Ce document décrit le format d'export neutre produit par `engine/fact_journal.py` lorsque `GameState(..., record_journal=True)` est instancié sur le profil `v1_0_candidat`. Il est destiné aux lecteurs d'analyse indépendants exécutés **après** la simulation : il n'embarque aucun barème, aucun coût de geste ni aucune pondération (pas de tarifs `3/5/7`).

## 1. Garanties de neutralité et d'isolation

- **Désactivé en simulation rapide :** aucun événement n'est enregistré si `_fast_sim=True`.
- **Non cloné :** `GameState.clone()` et `GameState.clone_fast()` mettent systématiquement `fact_journal = None` sur le clone. Les branches de recherche, de rollout et de prolongation facultative au Tour 7 ne polluent jamais le journal de la partie officielle.
- **100 % stdlib & déterministe :** sérialisation directe en UTF-8 JSON (`to_json()`) ou JSONL (`to_jsonl()`).
- **Lexique v1.0 des statuts de tuile :** `ENRACINEE`, `AU_SAC`, `EN_JEU`, `A_CONSTRUIRE`.

## 2. Taxonomies fermées

### `porteur` (4 valeurs)
- `P1_COEUR` : règle du Cœur (tour en 4 étapes, écrémage `SURPLUS_DEBOUT`, Tenir coûte que coûte, Accalmie, Construction, Ménage, Enracinement, Infiltration…).
- `P2_PARAVENT` : capacité intrinsèque d'une des 6 Fiches-Paravents (ex. Anneau Entités, Piège Reptiles, Tambour Humains, choix du dé Oiseaux, opérations de base d'un Rêve attribuées au `protecteur` `"HUMAINS"` ou `"ENTITES"`…).
- `P3_CARTE` : effet propre d'une des 30 Grandes Cartes (`#01`..`#30`).
- `P3_PRESAGE` : tirage, progression et vérification d'une des 9 cartes *Présages* (`4A.2D`).

### `categorie_geste` (4 valeurs)
- `decision_joueur` : choix stratégique ou binaire demandé à un joueur.
- `rituel_joueur` : manipulation physique accomplie par un joueur suite à un choix.
- `rangement_arbitre` : opération mécanique automatique (retour au sac, ponte, retour de bâtisseurs, ménage, avance de piste…).
- `verification_pure` : lecture ou contrôle sans manipulation matérielle.

## 3. Structure JSON (`to_dict()` / `to_json()`)

```json
{
  "schema_version": "fact-journal-v1",
  "ruleset_profile": "v1_0_candidat",
  "peuples": ["MAMMIFERES", "REPTILES", "OISEAUX"],
  "difficulty": "NORMAL",
  "meta": { ... },
  "operations": [ ... ],
  "decisions": [ ... ],
  "summaries": [ ... ],
  "turns": [ ... ],
  "result": { ... },
  "projected_t7": null
}
```

### Bloc `meta`
- `circle_id`: `int | null` (indice canonique diédral `ALL_197_CIRCLES`)
- `circle_key`: `str | null`
- `n_players`: `int`
- `peuples`: `list[str]`
- `difficulty`: `str`
- `active_tiles`: `list[str]`
- `presage_id`: `str | null`
- `presage_famille`: `str | null`
- `presage_seuil_initial`: `int | null`
- `scenario_seed`: `int | null`
- `bot_seed`: `int | null`
- `agent_kind`: `str | null` (`"MIXTE"` pour une équipe hétérogène P3)
- `convention_entraide`: `bool | null` (`null` si hétérogène entre sièges)
- `agents_par_siege`: `list[str]` (longueur `N`)
- `conventions_par_siege`: `list[bool]` (longueur `N`)
- `first_divergence_tour`: `int | null` (ajouté par `campaigns/sonde_candidat.py` sur le journal `muette_a_l_insu` et les métadonnées du trio P1 : premier tour où `active` et `muette_a_l_insu` divergent, ou `null` si identiques)

### Enregistrement `operation`
- `type`: `"operation"`
- `tour`: `int` (numéro du tour courant)
- `etape`: `str` (`"1_ECOUTE"`, `"2_POSE"`, `"3_OUVERTURE_ASSAUT"`, `"4_CLOTURE"`, `"4_DERNIERE_ACCALMIE"`…)
- `col`: `int` (`0` hors balayage de piste — y compris toute l'Ouverture —, `1..6` uniquement pendant l'Assaut)
- `porteur`: valeur dans `PORTEURS` (`P1_COEUR`, `P2_PARAVENT`, `P3_CARTE`, `P3_PRESAGE`)
- `source`: `str` (ex. `"TENIR_3_2A"`, `"REPTILES"`, `"HUMAINS"`, `"ENTITES"`, `"OISEAUX"`, `"CONSTRUCTION"`, `"MENAGE"`, `"#02"`, `"#19"`)
- `categorie_geste`: valeur dans `CATEGORIES_GESTE`
- `action`: `str`
- `detail`: `str` composé de paires `clé=valeur` séparées par `;` (point-virgule).

#### Conventions nominatives des jetons Machine (Raccord 1)
Identifiant fixe : `jeton=<secteur_seat>:<peuple>:<ABATTEUSE|BULLDOZER>`.
- `PIOCHE_MACHINE_SECRETE` (`1_ECOUTE`) : `seat=<piocheur>;jeton=<id>;dice=<d1[,d2]>;public_sous_30=<0|1>`
- `OISEAUX_DE_RETENU` (fin de `2_POSE`, lorsque les Oiseaux piochent une Machine à 2 dés) : `seat=<s_o>;jeton=<id>;die_kept=<val>`
- Opérations d'Ouverture (`col == 0`) visant un jeton ou une machine : `jeton=<id>;decideur_seat=<s_p>;col_avant=<c0>;col_apres=<c1|SAC>` (et `pos_avant=<r0>;pos_apres=<r1>` pour un mouvement ou une action en forêt). Sur `#12` (`IBIJAU_ECHANGE_JETONS`) : `decideur_seat=<s_p>;jeton_1=<id1>;col_avant_1=<c1>;col_apres_1=<c2>;jeton_2=<id2>;col_avant_2=<c2>;col_apres_2=<c1>`.
- Opérations d'Assaut (`col` dans `1..6`) : `jeton=<id>` présent sur `OUBLI_MACHINE` (`cause=REVE|CARTE`), `CONSOMMATION_ANNEAU`, `AVANCE_MACHINE` (`parcelle_avant;parcelle_apres`), `DECLENCHEMENT_PIEGE`, `DEPLACEMENT_PARCELLE_VIDEE` (`cause_jeton=<id1>;jeton_deplace=<id2>;parcelle_avant;parcelle_apres`), `RECUL_CAIMAN`, `BOUCLIER_MATAMATA`, ainsi que sur l'issue exclusive de Combat (`PARADE`, `DEFENSEUR_COUCHE_TENIR`, `PERCEE`, `COUPE_RASE`) avec : `secteur=<s_cible>;parcelle=<1..5>;force=<F>;defense=<D>;arbres_perdus=<a_p>;souches_creees=<s_c>;souches_perdues=<s_p>;defenseurs_seats=<s1,s2...>;insectes_presents=<k>;duel_actif=<0|1>;caiman_actif=<0|1>`.

#### Origine des constructions (Raccord 2)
- En `4_CLOTURE` (`ORDINAIRE`) : `ENTREE_EN_JEU_CONSTRUCTION` porte `detail="tile=#NN;mode=ORDINAIRE;batisseurs_seats=s1,s2...;nb_batisseurs=k;surplus=max(0,k-2);tambour=0|1"`.
- Au rang `#23` de `3_OUVERTURE_ASSAUT` (`CHEFFE_23`) : `ENTREE_EN_JEU_CONSTRUCTION` porte `detail="tile=#NN;mode=CHEFFE_23;decideur_seat=<s_hum>;batisseurs_rendus_seats=..."`.

### Enregistrement `decision`
- `type`: `"decision"`
- `tour`: `int`
- `etape`: `str`
- `moment`: `str` (ex. `"VAGUE1"`, `"VAGUE2"`, `"VAGUE2_LOCK"`, `"VAGUE2_CONFIRM"`, `"OISEAUX_DIE"`, `"SURPLUS_OUVERTURE"`, `"ENTITES_ANNEAU_PENURIE"`, `"COMBAT_TENIR"`, `"ACCALMIE"`, `"CONSTRUCTION_NID"`, `"DERNIERE_ACCALMIE"`)
- `context`: `str` (contexte interne de la `DecisionRequest`)
- `porteur`: valeur dans `PORTEURS`
- `acteur`: `str` (code du Peuple décideur)
- `peuple`: `str` (alias identique à `acteur`)
- `seat`: `int` (indice de siège `0..n-1`)
- `source`: `str` (identifiant de tuile ou contexte de décision)
- `nb_options_legales`: `int` (`2` sur `WAVE2_LOCK` pour le choix binaire `DEFINITIF` vs `EN_REFLEXION`)
- `option_choisie`: valeur JSON sûre (les tuples Python sont sérialisés en tableaux JSON)
- `est_passe`: `bool` (`true` si `option_choisie[0] == "PASSER"`)
- `fenetre_simultanee`: `bool`

### Enregistrement `summary`
- `type`: `"summary"`
- `kind`: `str` (`"FIN_TOUR"` ou `"ARRET_OFFICIEL"`)
- `tour`, `etape`, `arbres_par_secteur`, `souches_par_secteur`, `arbres_total`, `souches_total`, `coupes_rases_cumulees`, `etats_tuiles`, `pions_couches_par_secteur`, `surplus_debout_par_secteur`, `centrale_id`, `centrale_reste`, `motif_arret`.

### Enregistrement `turn` (Raccord 3)
- `type`: `"turn"`
- `tour`: `int`
- `arbres_par_secteur`, `souches_par_secteur`, `couches_par_secteur`, `surplus_debout_par_secteur`, `presage_restant`, `tuiles_etat`, `secteurs_rases`.
- **Garantie de fin de partie :** `turns[-1]` photographie systématiquement la fin de la case `6` du dernier Assaut **avant** la *Dernière Accalmie* et *La Repousse* (`turns[-1].arbres_par_secteur == result.arbres_avant_repousse_par_secteur`, idem `souches_par_secteur`).

### Bloc `result` (Raccords 2, 3, 4)
- `tour_fin`: `int`
- `outcome`: `"TRIOMPHE_EVEIL"` | `"TRIOMPHE_SOMMEIL"` (Tours 1 à 6) | `"DECOMPTE_FINAL"` (Tour 7)
- `presage_atteint_tour7`: `bool` (`false` sur arrêt aux Tours 1 à 6 ; au Tour 7, `true` si le Présage atteint sa condition en fin d'Assaut T7)
- `score_final`: `int`
- `ratio_score`: `float`
- `arbres_avant_repousse_par_secteur`, `souches_avant_repousse_par_secteur`
- `arbres_apres_repousse_par_secteur`, `souches_apres_repousse_par_secteur`
- `symboles_repousse`, `conversions_effectives`
- `tuiles_construites_tour`: `dict[str, int]` (première mise en jeu, toutes origines)
- `tuiles_construites_ordinaire_tour`: `dict[str, int]` (constructions ordinaires en `4_CLOTURE`)
- `tuiles_mises_en_jeu_cheffe_tour`: `dict[str, int]` (mises en jeu via `#23 La Cheffe`)
- `tuiles_etat_final`: `dict[str, str]` (état final des tuiles **après** la *Dernière Accalmie*)
- `secteurs_rases`: `list[bool]`

### Bloc `projected_t7` (Raccord 4)
- `null` lorsque la partie s'est terminée au Tour 7.
- Sur arrêt anticipé aux Tours 1 à 6 (avec `continue_after_triomphe=True`), contient la projection au Tour 7 (Présage neutralisé) : `tour_fin_t7`, `outcome_t7`, `score_final_t7`, `ratio_score_t7`, `arbres_t7_par_secteur`, `arbres_avant_repousse_t7_par_secteur`, `souches_avant_repousse_t7_par_secteur`, `symboles_repousse_t7`, `conversions_effectives_t7`.

## 4. Structure JSONL (`to_jsonl()`)

Une ligne JSON valide par enregistrement :
1. Ligne `type: "header"` (`schema_version`, `ruleset_profile`, `peuples`, `difficulty`, `meta`, `result`, `projected_t7`).
2. Lignes `type: "operation"`.
3. Lignes `type: "decision"`.
4. Lignes `type: "summary"`.
5. Lignes `type: "turn"`.
