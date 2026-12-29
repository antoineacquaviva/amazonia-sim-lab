# Schéma du Journal factuel brut (`fact-journal-v1`)

Ce document décrit le format d'export neutre produit par `engine/fact_journal.py` lorsque `GameState(..., record_journal=True)` est instancié sur le profil `v1_0_candidat`. Il est destiné aux lecteurs d'analyse indépendants exécutés **après** la simulation : il n'embarque aucun barème, aucun coût de geste ni aucune pondération (pas de tarifs `3/5/7`).

## 1. Garanties de neutralité et d'isolation

- **Désactivé en simulation rapide :** aucun événement n'est enregistré si `_fast_sim=True`.
- **Non cloné :** `GameState.clone()` et `GameState.clone_fast()` mettent systématiquement `fact_journal = None` sur le clone. Les branches de recherche, de rollout et de prolongation facultative au Tour 7 ne polluent jamais le journal de la partie officielle.
- **100 % stdlib & déterministe :** sérialisation directe en UTF-8 JSON (`to_json()`) ou JSONL (`to_jsonl()`).

## 2. Taxonomies fermées

### `porteur` (4 valeurs)
- `P1_COEUR` : règle du Cœur (tour en 4 étapes, Tenir coûte que coûte, Accalmie, Enracinement, Infiltration…).
- `P2_FICHE` : capacité intrinsèque d'une des 6 Fiches-Paravents (ex. Anneau Entités, Piège Reptiles, Tambour Humains…).
- `P3_CARTE` : effet propre d'une des 30 Grandes Cartes (`#01`..`#30`).
- `P3_CENTRALE` : tirage, progression et vérification d'une des 9 cartes « Fin alternative » (`4A.2D`).

### `categorie_geste` (4 valeurs)
- `decision_joueur` : choix stratégique ou binaire demandé à un joueur.
- `rituel_joueur` : manipulation physique accomplie par un joueur suite à un choix.
- `rangement_arbitre` : opération mécanique automatique (retour au sac, ponte, mise en boîte, avance de piste…).
- `verification_pure` : lecture ou contrôle sans manipulation matérielle.

## 3. Structure JSON (`to_dict()` / `to_json()`)

```json
{
  "schema_version": "fact-journal-v1",
  "ruleset_profile": "v1_0_candidat",
  "peuples": ["MAMMIFERES", "REPTILES", "OISEAUX"],
  "difficulty": "NORMAL",
  "operations": [ ... ],
  "decisions": [ ... ],
  "summaries": [ ... ]
}
```

### Enregistrement `operation`
- `type`: `"operation"`
- `tour`: `int` (numéro du tour courant)
- `etape`: `str` (`"1_ECOUTE"`, `"2_POSE"`, `"3_OUVERTURE_ASSAUT"`, `"4_CLOTURE"`, `"4_DERNIERE_ACCALMIE"`…)
- `col`: `int` (`0` hors balayage de piste, `1..6` pendant l'Assaut)
- `porteur`: valeur dans `PORTEURS`
- `source`: `str` (ex. `"TENIR_3_2A"`, `"REPTILES"`, `"#02"`, `"#19"`)
- `categorie_geste`: valeur dans `CATEGORIES_GESTE`
- `action`: `str` (nom factuel de l'opération, ex. `"QUESTION_TENIR"`, `"PONTE_NID"`, `"AVANCE_PISTE_EVEIL"`)
- `detail`: `str` (détails bruts `clé=valeur`, éventuellement vide)

### Enregistrement `decision`
- `type`: `"decision"`
- `tour`: `int`
- `etape`: `str`
- `moment`: `str` (ex. `"VAGUE1"`, `"VAGUE2"`, `"VAGUE2_CONFIRM"`, `"OISEAUX_DIE"`, `"COMBAT_TENIR"`, `"ACCALMIE"`, `"CONSTRUCTION_NID"`, `"DERNIERE_ACCALMIE"`)
- `acteur`: `str` (code du Peuple décideur)
- `seat`: `int` (indice de siège `0..n-1`)
- `source`: `str` (identifiant de tuile ou contexte de décision)
- `nb_options_legales`: `int`
- `option_choisie`: valeur JSON sûre (les tuples Python sont sérialisés en tableaux JSON)
- `fenetre_simultanee`: `bool` (`true` pour les fenêtres simultanées : poses V1/V2/confirmation, choix du dé Oiseaux, Accalmie ordinaire ; `false` pour les interruptions séquentielles)

### Enregistrement `summary`
- `type`: `"summary"`
- `kind`: `str` (`"FIN_TOUR"` ou `"ARRET_OFFICIEL"`)
- `tour`: `int`
- `etape`: `str`
- `arbres_par_secteur`: `list[int]` (arbres debout par secteur dans l'ordre des sièges)
- `souches_par_secteur`: `list[int]`
- `arbres_total`: `int`
- `souches_total`: `int`
- `coupes_rases_cumulees`: `int`
- `etats_tuiles`: `dict[str, str]` (trié par numéro de tuile `#01`..`#30`)
- `pions_couches_par_secteur`: `list[int]`
- `centrale_id`: `str | null`
- `centrale_reste`: `int | null`
- `motif_arret`: `str` (vide pour `FIN_TOUR`, motif d'issue pour `ARRET_OFFICIEL`)

## 4. Structure JSONL (`to_jsonl()`)

Une ligne JSON valide par enregistrement :
1. Ligne `type: "header"` (`schema_version`, `ruleset_profile`, `peuples`, `difficulty`).
2. Lignes `type: "operation"`.
3. Lignes `type: "decision"`.
4. Lignes `type: "summary"`.
