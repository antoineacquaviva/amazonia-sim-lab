# Rapport — Remaniement du candidat, campagne 1 (31 décembre 2026)

> **Statut : relevé de mesures, soumis à l'auteur.** Les six règles mesurées ici sont des options de `GameConfig` éteintes par défaut.
> Le candidat scellé n'a pas bougé ; aucun Seuil de [`contracts/fin_alternative_v1.json`](../contracts/fin_alternative_v1.json) n'a été modifié.
> Ce rapport relève des chiffres ; il ne propose aucune règle. Les choix restent à l'auteur.

## 1. En-tête et traçabilité

| Champ | Valeur |
| :--- | :--- |
| Branche | `feat/m3bis-routines-externes` |
| Commit du code mesuré | `df16fbc` (moteur : `cd6d3be` ; bots, recettes de contrôle et tests : `df16fbc`) |
| Empreinte `engine_bots_sha256` | `078e5885599c44dd`, identique sur les 22 tirs |
| Graine maîtresse | `20261229`, graines d'exploration seulement (`holdout_violations = 0` sur les 22 tirs) |
| Environnement | GitHub Actions, PyPy 3.11.17, 4 processus |
| Instrument | `scripts/labo.py marche2-candidat --volet v1a-socle --plans naturel,force`, avec `--config-json` et `--presage-seuils-json` |
| Premier tour | 14 tirs `tir-rem-<configuration>-rapides` et `-lents`, 146 664 parties |
| Second tour | 8 tirs `tir-rem2-p4-<grille>-rapides` et `-lents`, 58 976 parties |
| Volume | **205 640 parties**, `decisions_non_retrouvees_total = 0` partout |
| Repère « candidat scellé » | tirs de la Marche 3bis (`tir-m3bis-v1a-rapides`, `tir-m3bis-v1a-b6-x1`, `tir-m3bis-recette-a1-a6`, `tir-m3bis-recette-externes`), mêmes départs, mêmes graines |

**Départs.** 197 tables au départ `NORMAL`, jouées sur deux plans : « naturel » (le *Présage* de la table est tiré comme en partie) et « forcé » (chaque *Présage* possible est imposé à son tour, 579 départs pondérés). Deux passes par profil rapide et pour `B4_EXPERT`, une passe pour `B6_ROLLOUT`.

**Lecture d'une case.** `Arbres sauvés % · fins avant le Tour 5 % · fins aux Tours 5 et 6 %`. Chaque nombre est la moyenne des deux plans. Le reste des parties va au bout du Tour 7.

**Comparabilité du repère.** Options éteintes, les bots du commit `df16fbc` jouent comme ceux de la tête `25b7c6b` : les 653 parties témoins sont rejouées à l'identique. Les colonnes « repère » et « options allumées » diffèrent donc par les règles seules, plus l'adaptation ciblée des bots décrite dans `docs/JOURNAL_DES_BOTS.md` (essai 14), active uniquement quand une option l'est.

## 2. Ce qui est mesuré

Les six options (décisions de l'auteur, `docs/JOURNAL_DECISIONS_REMANIEMENT.md`) : sans Tenir coûte que coûte ; deux *Présages* par partie, un d'Éveil et un de Sommeil ; Éveil à deux compteurs, Parades et palets retirés des plateaux ; sans coups d'éclat ; Harpie féroce à une proie par tour ; Piège des Reptiles sur demande.

Tables du plan naturel avec deux *Présages* : 138 à deux *Présages*, 49 à Éveil seul, 7 à Sommeil seul, 3 sans *Présage*.

### 2.1 Configurations

| Configuration (nom du tir) | Options allumées | Coups d'éclat | Seuil de palets 3J | 4J | 5J | 6J | Seuils de Parades et d'Oublis |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :--- |
| `sans-tenir` | Tenir retiré, rien d'autre | oui | — | — | — | — | scellés |
| `tout-p2` | les six | non | 6 | 8 | 10 | 12 | scellés |
| `tout-eclats-p2` | cinq, coups d'éclat gardés | oui | 6 | 8 | 10 | 12 | scellés |
| `tout-p2-g` | les six | non | 6 | 8 | 10 | 12 | grille provisoire (Éveil 40 %, Sommeil 30 %) |
| `tout-p25-g` | les six | non | 8 | 10 | 13 | 15 | grille provisoire |
| `tout-p35-g` | les six | non | 11 | 14 | 18 | 21 | grille provisoire |
| `tout-p4-g` | les six | non | 12 | 16 | 20 | 24 | grille provisoire |
| `p4-g8` | les six | non | 12 | 16 | 20 | 24 | 80 % des Seuils scellés |
| `p4-g6` | les six | non | 12 | 16 | 20 | 24 | 60 % des Seuils scellés |
| `p4-g6-eveil` | les six | non | 12 | 16 | 20 | 24 | 60 % pour l'Éveil, Sommeil neutralisé (Seuil 99) |
| `p4-g6-sommeil` | les six | non | 12 | 16 | 20 | 24 | 60 % pour le Sommeil, Éveil neutralisé (Seuil 99) |

### 2.2 Grilles de Seuils essayées (passées en mémoire, jamais écrites au contrat)

Chaque grille est une fraction de la grille scellée, arrondie au-dessus, carte par carte. Ce sont des grilles de sondage, pas des grilles étalonnées.

| *Présage* | Famille | Scellée 3J / 4J / 5J / 6J | 80 % | 60 % | Provisoire (40 % Éveil, 30 % Sommeil) |
| :---: | :---: | :---: | :---: | :---: | :---: |
| `#01` | Éveil | 8 / 10 / 13 / 14 | 7 / 8 / 11 / 12 | 5 / 6 / 8 / 9 | 4 / 4 / 6 / 6 |
| `#03` | Éveil | 11 / 13 / 14 / 15 | 9 / 11 / 12 / 12 | 7 / 8 / 9 / 9 | 5 / 6 / 6 / 6 |
| `#05` | Éveil | 7 / 11 / 13 / 15 | 6 / 9 / 11 / 12 | 5 / 7 / 8 / 9 | 3 / 5 / 6 / 6 |
| `#13` | Éveil | 12 / 15 / 16 / 16 | 10 / 12 / 13 / 13 | 8 / 9 / 10 / 10 | 5 / 6 / 7 / 7 |
| `#14` | Éveil | 8 / 11 / 15 / 16 | 7 / 9 / 12 / 13 | 5 / 7 / 9 / 10 | 4 / 5 / 6 / 7 |
| `#15` | Éveil | 12 / 13 / 16 / 16 | 10 / 11 / 13 / 13 | 8 / 8 / 10 / 10 | 5 / 6 / 7 / 7 |
| `#19` | Sommeil | 9 / 11 / 12 / 13 | 8 / 9 / 10 / 11 | 6 / 7 / 8 / 8 | 3 / 4 / 4 / 4 |
| `#20` | Sommeil | 6 / 8 / 10 / 11 | 5 / 7 / 8 / 9 | 4 / 5 / 6 / 7 | 2 / 3 / 3 / 4 |
| `#29` | Sommeil | 7 / 9 / 11 / 13 | 6 / 8 / 9 / 11 | 5 / 6 / 7 / 8 | 3 / 3 / 4 / 4 |

## 3. Premier tour — Seuils scellés

| Profil | Candidat scellé (repère) | Sans Tenir, seul | Six options, Seuils scellés | Idem, coups d'éclat rendus |
| :--- | :---: | :---: | :---: | :---: |
| `B6_ROLLOUT` — Anticipation, déroulement x1 (juge de l'étalonnage) | 69,4 · 2,6 · 13,5 | 68,3 · 1,3 · 12,6 | 66,3 · 0,0 · 3,5 | 67,2 · 1,9 · 26,3 |
| `B4_EXPERT` — Expert recherche | — | 59,1 · 0,7 · 5,2 | 59,2 · 0,0 · 0,4 | 59,6 · 0,7 · 8,2 |
| `B3_ATTENTIF` — Table attentive | 61,5 · 3,1 · 12,1 | 57,5 · 0,5 · 6,6 | 56,0 · 0,0 · 0,0 | 56,3 · 0,1 · 4,6 |
| `B1_DEBUTANT` — Débutant myope | 53,6 · 3,7 · 19,7 | 47,6 · 1,8 · 6,1 | 47,9 · 0,0 · 0,0 | 48,6 · 0,4 · 6,5 |
| `A3_SENTINELLE_SECRET` — Automate, sentinelle du secret | 56,1 · 25,3 · 33,7 | 43,8 · 8,5 · 30,8 | 39,4 · 0,1 · 12,9 | 45,2 · 8,9 · 46,7 |
| `A6_COIN_DE_NAPPE` — Automate, coin de nappe | 54,3 · 2,9 · 11,7 | 48,0 · 0,8 · 4,5 | 47,8 · 0,0 · 0,0 | 48,4 · 0,7 · 5,6 |
| `R12` — Recette étude 2, sans convention | 62,4 · 28,1 · 31,2 | 51,3 · 11,6 · 30,7 | 44,9 · 0,4 · 13,6 | 51,7 · 12,0 · 48,9 |
| `R33_SANS_TENIR` — Recette étude 2, deux conventions | 56,6 · 20,4 · 29,6 | 56,6 · 20,4 · 29,6 | 47,8 · 0,1 · 20,7 | 56,3 · 16,6 · 55,4 |
| `E1_SECRET_EQUIPE` — Recette étude 1, secret équipé | 62,7 · 22,5 · 32,6 | 51,6 · 9,1 · 21,9 | 39,8 · 0,6 · 14,2 | 47,5 · 18,6 · 41,7 |
| `E1_APPEL` — Recette étude 1, appel | 69,7 · 33,5 · 28,6 | 57,3 · 16,4 · 24,0 | 41,8 · 0,5 · 18,1 | 50,2 · 19,2 · 44,2 |
| `E1_HARPIE` — Recette étude 1, Harpie | 64,7 · 14,5 · 33,8 | 54,9 · 5,8 · 20,4 | 41,5 · 0,2 · 8,8 | 46,3 · 8,8 · 32,5 |
| `C_HARPIE_SOLO` — Contrôle : Harpie à une proie | — | 52,8 · 4,6 · 17,1 | 42,1 · 0,2 · 8,9 | 47,0 · 9,0 · 34,8 |
| `C_SACRIFICE_LISIERE` — Contrôle : lisière sacrifiée | — | 53,3 · 14,5 · 29,0 | 45,3 · 0,0 · 12,1 | 53,6 · 12,6 · 50,3 |
| `C_APPEL_PIEGE` — Contrôle : appel du Piège | — | 56,7 · 11,8 · 25,6 | 51,6 · 0,0 · 9,3 | 56,6 · 6,0 · 44,5 |

Le repère de `B4_EXPERT` n'est pas dans les tirs repris ici : `docs/RAPPORT_MARCHE3BIS_AUTOMATES.md` donne 63,1 % d'Arbres sauvés. La recette `R33` avec Tenir y est à 74,2 % ; elle n'existe plus dès que Tenir est retiré, la ligne `R33_SANS_TENIR` en est la suite.

Relevés :
- **Sans Tenir, seul.** `B3_ATTENTIF` passe de 61,5 à 57,5 %, `B6_ROLLOUT` de 69,4 à 68,3 %. Les recettes sont toutes à 57,3 % ou moins. `R33_SANS_TENIR` finit encore 20,4 % de ses parties avant le Tour 5, contre 0,5 % pour `B3_ATTENTIF`.
- **Les six options, Seuils scellés.** Aucun profil ne finit avant le Tour 5 (0,5 % au plus). `B3_ATTENTIF` et `B1_DEBUTANT` n'ont aucune fin anticipée, `B6_ROLLOUT` 3,5 %. Les recettes sont entre 39,4 et 51,6 %, sous `B3_ATTENTIF` (56,0 %).
- **Coups d'éclat rendus, le reste inchangé.** `R33_SANS_TENIR` remonte à 56,3 %, au niveau de `B3_ATTENTIF` (56,3 %), avec 16,6 % de fins avant le Tour 5 et 55,4 % aux Tours 5 et 6. `B6_ROLLOUT` a 28,1 % de fins anticipées, contre 3,5 % sans coups d'éclat.

## 4. Premier tour — Seuil de palets, sous la grille provisoire

| Profil | 2 palets / joueur | 2,5 palets / joueur | 3,5 palets / joueur | 4 palets / joueur |
| :--- | :---: | :---: | :---: | :---: |
| `B6_ROLLOUT` — Anticipation, déroulement x1 (juge de l'étalonnage) | 71,3 · 38,1 · 43,7 | 70,5 · 33,0 · 45,5 | 70,4 · 30,8 · 42,0 | 70,0 · 28,7 · 39,8 |
| `B4_EXPERT` — Expert recherche | 65,1 · 26,9 · 40,6 | 64,2 · 20,1 · 44,3 | 62,6 · 13,3 · 42,2 | 62,2 · 11,9 · 37,6 |
| `B3_ATTENTIF` — Table attentive | 63,1 · 18,8 · 41,4 | 61,8 · 11,1 · 45,2 | 59,6 · 4,3 · 37,0 | 58,8 · 3,7 · 28,1 |
| `B1_DEBUTANT` — Débutant myope | 56,4 · 22,6 · 35,7 | 54,8 · 14,7 · 40,9 | 51,3 · 2,6 · 38,4 | 50,0 · 0,9 · 27,5 |
| `A3_SENTINELLE_SECRET` — Automate, sentinelle du secret | 58,6 · 64,4 · 28,1 | 56,2 · 56,5 · 35,4 | 50,3 · 25,4 · 62,6 | 47,8 · 13,3 · 69,3 |
| `A6_COIN_DE_NAPPE` — Automate, coin de nappe | 56,0 · 26,8 · 31,0 | 54,5 · 18,2 · 37,8 | 51,3 · 4,5 · 38,6 | 50,1 · 1,5 · 30,2 |
| `R12` — Recette étude 2, sans convention | 62,4 · 64,0 · 26,6 | 59,1 · 50,5 · 38,8 | 52,4 · 16,5 · 60,6 | 49,7 · 6,8 · 57,8 |
| `R33_SANS_TENIR` — Recette étude 2, deux conventions | 65,8 · 65,2 · 27,8 | 61,4 · 47,4 · 42,9 | 54,3 · 16,7 · 57,0 | 51,4 · 6,1 · 53,4 |
| `E1_SECRET_EQUIPE` — Recette étude 1, secret équipé | 60,4 · 69,4 · 22,7 | 57,3 · 59,4 · 32,3 | 50,7 · 26,2 · 61,3 | 47,8 · 12,1 · 70,1 |
| `E1_APPEL` — Recette étude 1, appel | 62,5 · 70,6 · 22,3 | 58,9 · 57,7 · 34,0 | 51,7 · 23,6 · 60,9 | 48,6 · 10,8 · 65,9 |
| `E1_HARPIE` — Recette étude 1, Harpie | 58,7 · 54,3 · 34,2 | 56,6 · 47,1 · 40,7 | 52,0 · 21,4 · 63,2 | 50,0 · 12,4 · 68,4 |
| `C_HARPIE_SOLO` — Contrôle : Harpie à une proie | 59,4 · 55,8 · 33,7 | 57,2 · 47,9 · 40,9 | 52,5 · 21,8 · 63,6 | 50,6 · 12,5 · 68,7 |
| `C_SACRIFICE_LISIERE` — Contrôle : lisière sacrifiée | 64,9 · 64,7 · 28,3 | 61,2 · 48,7 · 42,5 | 54,2 · 15,4 · 65,0 | 51,0 · 7,0 · 59,0 |
| `C_APPEL_PIEGE` — Contrôle : appel du Piège | 64,7 · 43,7 · 42,8 | 61,1 · 24,4 · 54,2 | 55,3 · 4,3 · 47,6 | 53,6 · 1,6 · 35,8 |

Relevés :
- De 2 à 4 palets par joueur, la part des fins avant le Tour 5 de `R33_SANS_TENIR` va de 65,2 à 6,1 %, son score de 65,8 à 51,4 %. Pour `B3_ATTENTIF` : 18,8 à 3,7 % de fins avant le Tour 5, score de 63,1 à 58,8 %.
- À 2 et 2,5 palets par joueur, plusieurs recettes sont au niveau de `B3_ATTENTIF` ou au-dessus. À 3,5 et 4 palets par joueur, toutes les recettes sont en dessous, de 5,2 à 11,0 points à 4 palets.
- Sous cette grille provisoire, `B6_ROLLOUT` finit 28,7 % de ses parties avant le Tour 5 à 4 palets par joueur, et 68,5 % avant le Tour 7. La colonne « Sommeil seul » du second tour montre d'où viennent ces fins.

## 5. Second tour — grilles intermédiaires, 4 palets par joueur

Profils rapides réduits à huit ; mêmes plans, mêmes graines.

| Profil | Grille à 80 % | Grille à 60 % | 60 %, Éveil seul | 60 %, Sommeil seul |
| :--- | :---: | :---: | :---: | :---: |
| `B6_ROLLOUT` — Anticipation, déroulement x1 (juge de l'étalonnage) | 66,6 · 0,2 · 9,7 | 67,4 · 3,1 · 27,5 | 66,2 · 0,0 · 2,2 | 67,5 · 3,2 · 25,1 |
| `B4_EXPERT` — Expert recherche | 59,2 · 0,0 · 2,3 | 59,6 · 0,2 · 11,1 | 59,5 · 0,0 · 2,8 | 59,4 · 0,2 · 9,1 |
| `B3_ATTENTIF` — Table attentive | 56,0 · 0,0 · 0,0 | 56,3 · 0,0 · 4,9 | 56,2 · 0,0 · 4,2 | 56,1 · 0,0 · 0,8 |
| `B1_DEBUTANT` — Débutant myope | 48,0 · 0,0 · 0,5 | 48,5 · 0,0 · 7,9 | 48,5 · 0,0 · 7,9 | 47,9 · 0,0 · 0,0 |
| `A3_SENTINELLE_SECRET` — Automate, sentinelle du secret | 40,7 · 0,0 · 32,5 | 44,5 · 2,6 · 63,4 | 44,5 · 2,6 · 63,4 | 37,9 · 0,0 · 0,0 |
| `R33_SANS_TENIR` — Recette étude 2, deux conventions | 47,6 · 0,0 · 28,1 | 50,1 · 1,1 · 50,7 | 50,1 · 1,1 · 50,7 | 45,6 · 0,0 · 0,0 |
| `E1_APPEL` — Recette étude 1, appel | 42,4 · 0,4 · 30,8 | 46,1 · 2,9 · 60,4 | 46,1 · 2,9 · 60,4 | 39,5 · 0,0 · 0,0 |
| `C_HARPIE_SOLO` — Contrôle : Harpie à une proie | 42,9 · 0,3 · 22,2 | 45,8 · 2,2 · 47,3 | 45,7 · 2,2 · 46,7 | 41,1 · 0,0 · 0,6 |
| `C_SACRIFICE_LISIERE` — Contrôle : lisière sacrifiée | 46,0 · 0,0 · 25,0 | 49,0 · 1,1 · 52,5 | 49,0 · 1,1 · 52,5 | 44,0 · 0,0 · 0,0 |
| `C_APPEL_PIEGE` — Contrôle : appel du Piège | 51,3 · 0,0 · 6,6 | 52,6 · 0,0 · 25,9 | 52,6 · 0,0 · 25,9 | 50,8 · 0,0 · 0,0 |

Relevés :
- **Grille à 60 %.** `B6_ROLLOUT` : 3,1 % de fins avant le Tour 5, 27,5 % aux Tours 5 et 6, soit 30,6 % de fins anticipées (34,0 % sur le plan naturel, 27,2 % sur le plan forcé). Le même profil, sur le candidat scellé : 16,1 %, dont 2,6 % avant le Tour 5. `B4_EXPERT` : 11,4 %. `B3_ATTENTIF` : 4,9 %.
- **Grille à 80 %.** `B6_ROLLOUT` : 9,9 % de fins anticipées ; `B3_ATTENTIF` : aucune.
- **Les deux familles, séparées (grille à 60 %).**

| Profil | Fins anticipées, Éveil seul, % | Fins anticipées, Sommeil seul, % | Les deux ensemble, % |
| :--- | :---: | :---: | :---: |
| `B6_ROLLOUT` | 2,2 | 28,3 | 30,6 |
| `B4_EXPERT` | 2,9 | 9,3 | 11,4 |
| `B3_ATTENTIF` | 4,2 | 0,8 | 4,9 |
| `B1_DEBUTANT` | 8,0 | 0,0 | 8,0 |
| `A3_SENTINELLE_SECRET` | 66,0 | 0,0 | 66,0 |
| `R33_SANS_TENIR` | 51,9 | 0,0 | 51,9 |
| `E1_APPEL` | 63,3 | 0,0 | 63,3 |
| `C_HARPIE_SOLO` | 48,9 | 0,6 | 49,5 |
| `C_SACRIFICE_LISIERE` | 53,6 | 0,0 | 53,6 |
| `C_APPEL_PIEGE` | 25,9 | 0,0 | 25,9 |

  Le Sommeil arrête d'autant plus souvent que le profil sauve d'Arbres : 28,3 % pour `B6_ROLLOUT`, 9,3 % pour `B4_EXPERT`, 0,8 % pour `B3_ATTENTIF`, aucune fin pour `B1_DEBUTANT` et les recettes, 0,6 % pour la recette de la Harpie. L'Éveil va dans l'autre sens : 2,2 % pour `B6_ROLLOUT`, 4,2 % pour `B3_ATTENTIF`, 8,0 % pour `B1_DEBUTANT`, de 25,9 à 66,0 % pour les recettes.
- **Recettes de contrôle (grille à 60 %).** Lisière sacrifiée : 49,0 %, contre 50,1 % pour la même recette sans sacrifice. Harpie à une proie : 45,8 %. Appel du Piège : 52,6 %, la plus haute des recettes, 3,7 points sous `B3_ATTENTIF`. La recette d'appel sans coordination avec les Reptiles (`E1_APPEL`) est à 46,1 %.

## 6. Détail par taille de table — grille à 60 %, 4 palets par joueur

Les tirs rendent une case par profil et par plan, sans la taille. Ce détail vient d'un rejeu local des mêmes départs et des mêmes graines, avec la fonction de partie de la campagne ; son score par plan retombe sur celui du tir au centième. Il n'existe que pour deux profils rapides ; le détail par taille de `B6_ROLLOUT` et de `B4_EXPERT` reste à produire.

| Profil | Mesure | 3J | 4J | 5J | 6J |
| :--- | :--- | :---: | :---: | :---: | :---: |
| `B3_ATTENTIF` | Arbres sauvés, % | 60,8 | 57,3 | 56,1 | 54,3 |
| `B3_ATTENTIF` | Fins avant le Tour 5, % | 0,0 | 0,0 | 0,0 | 0,0 |
| `B3_ATTENTIF` | Fins aux Tours 5 et 6, % | 7,5 | 4,7 | 3,8 | 5,6 |
| `B3_ATTENTIF` | Fins anticipées dues à l'Éveil, tous tours, % | 4,6 | 3,1 | 3,4 | 5,6 |
| `B3_ATTENTIF` | Fins anticipées dues au Sommeil, tous tours, % | 2,9 | 1,6 | 0,3 | 0,0 |
| `B3_ATTENTIF` | Palets retirés en fin de partie | 11,5 | 16,7 | 21,2 | 26,3 |
| `B3_ATTENTIF` | — soit par joueur | 3,8 | 4,2 | 4,2 | 4,4 |
| `B3_ATTENTIF` | Parties où le Seuil de palets est atteint, % | 53,5 | 61,2 | 63,6 | 72,5 |
| `B3_ATTENTIF` | Tour moyen où il est atteint | 6,0 | 5,9 | 5,9 | 6,0 |
| `B3_ATTENTIF` | Tables à Éveil : piste des Parades terminée, % | 9,9 | 10,4 | 11,0 | 18,0 |
| `R33_SANS_TENIR` | Arbres sauvés, % | 51,4 | 50,3 | 49,7 | 49,9 |
| `R33_SANS_TENIR` | Fins avant le Tour 5, % | 0,8 | 1,2 | 1,2 | 1,1 |
| `R33_SANS_TENIR` | Fins aux Tours 5 et 6, % | 15,0 | 40,1 | 52,1 | 69,0 |
| `R33_SANS_TENIR` | Fins anticipées dues à l'Éveil, tous tours, % | 15,8 | 41,3 | 53,3 | 70,1 |
| `R33_SANS_TENIR` | Fins anticipées dues au Sommeil, tous tours, % | 0,0 | 0,0 | 0,0 | 0,0 |
| `R33_SANS_TENIR` | Palets retirés en fin de partie | 13,2 | 17,9 | 22,5 | 27,0 |
| `R33_SANS_TENIR` | — soit par joueur | 4,4 | 4,5 | 4,5 | 4,5 |
| `R33_SANS_TENIR` | Parties où le Seuil de palets est atteint, % | 72,9 | 82,0 | 87,0 | 93,2 |
| `R33_SANS_TENIR` | Tour moyen où il est atteint | 5,7 | 5,8 | 5,8 | 5,7 |
| `R33_SANS_TENIR` | Tables à Éveil : piste des Parades terminée, % | 89,3 | 92,7 | 94,7 | 99,6 |

Relevés :
- `R33_SANS_TENIR` termine la piste des Parades sur 89,3 à 99,6 % des tables à Éveil ; `B3_ATTENTIF` sur 9,9 à 18,0 %.
- Le Seuil de palets est atteint vers le Tour 6 pour les deux profils. C'est lui qui fixe le tour de fin de la recette : 1,2 % de fins avant le Tour 5 au plus.
- La part des fins anticipées de la recette monte avec la taille de la table : 15,8 % à 3 joueurs, 70,1 % à 6 joueurs. Son score reste entre 49,7 et 51,4 %.
- En fin de partie, `B3_ATTENTIF` a retiré 3,8 à 4,4 palets par joueur, pour un Seuil de 4.

## 7. Limites

- Un seul jeu de graines, celui d'exploration ; deux passes par profil, une pour `B6_ROLLOUT`. Les écarts de moins d'un point entre deux colonnes ne se lisent pas.
- Les grilles essayées sont des fractions uniformes de la grille scellée. Aucune n'est étalonnée carte par carte ni taille par taille.
- Les six options ne sont pas isolées une à une : seuls Tenir (colonne « Sans Tenir, seul ») et les coups d'éclat (deux colonnes voisines) le sont.
- Adaptation ciblée des bots : `B3_ATTENTIF` ne joue pas la Harpie ; aucun bot ne vise le compteur de palets ; la prime d'appel du Piège est un réflexe de pose. Les bots à recherche lisent les deux pistes par leur barème commun.
- La recette `E1_APPEL` garde l'écart de reconstitution signalé dans `docs/RAPPORT_MARCHE3BIS_ROUTINES_EXTERNES.md`.
- Le repère « candidat scellé » de `B4_EXPERT` n'a pas de parts de fins anticipées dans les tirs repris ici.

## 8. Hypothèses prises sans interrompre l'auteur

Elles sont consignées dans `docs/JOURNAL_DECISIONS_REMANIEMENT.md` et attendent sa lecture : le balayage élargi des palets (H3.6), la grille provisoire (H4.1), les grilles du second tour et la neutralisation d'une famille par un Seuil de 99 (H4.2), les règles de détail des deux *Présages* (H2.1 à H2.5).
