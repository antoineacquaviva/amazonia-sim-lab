# Rapport — Remaniement du candidat, campagne 3 : le marqueur gardé et le Seuil fixe (31 décembre 2026)

> **Statut : relevé de mesures, soumis à l'auteur.** Les règles mesurées ici sont des options de `GameConfig` éteintes par défaut.
> Le candidat scellé n'a pas bougé ; aucun Seuil de [`contracts/fin_alternative_v1.json`](../contracts/fin_alternative_v1.json) n'a été modifié.
> Ce rapport relève des chiffres ; il ne propose aucune règle. Les choix restent à l'auteur.

## 1. En-tête et traçabilité

| Champ | Valeur |
| :--- | :--- |
| Branche | `feat/m3bis-routines-externes` |
| Commit du code mesuré | `6a2432e` |
| Empreinte `engine_bots_sha256` | `cebda748767b8048`, identique sur les 18 tirs |
| Graine maîtresse | `20261229`, graines d'exploration seulement (`holdout_violations = 0` sur les 18 tirs) |
| Environnement | GitHub Actions, PyPy 3.11.17, 4 processus |
| Instrument | `scripts/labo.py marche2-candidat --volet v1a-socle --plans naturel,force`, avec `--config-json` et `--presage-seuils-json` |
| Tirs | 18 tirs `tir-rem4b-<configuration>-rapides` et `-lents` |
| Volume | **160,632 parties**, `decisions_non_retrouvees_total = 0` partout |

Mêmes départs, mêmes graines, mêmes plans et même socle que la campagne 2 (`docs/RAPPORT_REMANIEMENT_CAMPAGNE_2.md`). Chaque nombre est la moyenne des plans « naturel » et « forcé ».

**Premier jet écarté.** Un premier jet de 18 tirs (`tir-rem4-*`, commit `7540385`) a montré un défaut de `B6_ROLLOUT` : quand il ne manquait qu'un point à sa Parade, il rangeait la pose de son protégé ou de son marqueur parmi les poses sans objet. Le commit `6a2432e` corrige ce classement (`docs/JOURNAL_DES_BOTS.md`, essai 15) et les 18 tirs ont été relancés. Les nombres de ce rapport viennent de la relance. `B6_ROLLOUT`, premier jet et relance :

| Configuration | Arbres sauvés, premier jet | Arbres sauvés, relance | Fins par l'Éveil, premier jet | Fins par l'Éveil, relance |
| :--- | :---: | :---: | :---: | :---: |
| `mbase` | 66,1 | 66,1 | 0,0 | 0,0 |
| `fixe2` | 65,9 | 67,6 | 24,2 | 33,4 |
| `fixe3` | 65,2 | 65,8 | 5,4 | 9,6 |
| `mfixe2` | 66,4 | 67,5 | 17,6 | 34,6 |
| `mfixe3` | 66,2 | 66,0 | 3,3 | 8,8 |
| `mfixe4` | 66,1 | 66,2 | 0,4 | 1,5 |
| `mfixe3-s70` | 66,5 | 67,0 | 2,8 | 9,1 |
| `mfixe3-sj` | 66,2 | 65,7 | 1,3 | 6,2 |

Le même défaut était présent dans la campagne 2 (`docs/RAPPORT_REMANIEMENT_CAMPAGNE_2.md`, commit `ca14c6a`) : les fins par l'Éveil de `B6_ROLLOUT` qui y figurent sont des planchers. Les colonnes `fixe2` et `fixe3` ci-dessous rejouent la règle de la campagne 2 (marqueur rendu au Ménage) avec le joueur corrigé.

## 2. Ce qui est mesuré

Deux retouches de la protection du Gardien, décidées par l'auteur après la campagne 2 (`docs/JOURNAL_DECISIONS_REMANIEMENT.md`, section 6.5) :
- **le marqueur gardé** (`marqueur_jusqu_a_parade`) : au Ménage le Défenseur protégé rentre en main et son joueur détient un marqueur ; le marqueur se joue avec une pose en forêt, vaut un point de défense, part à la première Parade réussie de sa parcelle et reste à son joueur sinon ;
- **le Seuil d'Éveil fixe** : le même nombre de crans à toutes les tailles de table.

| Configuration (nom du tir) | Protection | Marqueur | Seuil d'Éveil 3J | 4J | 5J | 6J | Sommeil | Jumelle |
| :--- | :---: | :--- | :---: | :---: | :---: | :---: | :--- | :---: |
| `ref` | non | — | — | — | — | — | neutralisé | oui |
| `mbase` | oui | gardé | — | — | — | — | neutralisé | oui |
| `fixe2` | oui | rendu au Ménage | 2 | 2 | 2 | 2 | neutralisé | oui |
| `fixe3` | oui | rendu au Ménage | 3 | 3 | 3 | 3 | neutralisé | oui |
| `mfixe2` | oui | gardé | 2 | 2 | 2 | 2 | neutralisé | oui |
| `mfixe3` | oui | gardé | 3 | 3 | 3 | 3 | neutralisé | oui |
| `mfixe4` | oui | gardé | 4 | 4 | 4 | 4 | neutralisé | oui |
| `mfixe3-s70` | oui | gardé | 3 | 3 | 3 | 3 | 70 % des Seuils scellés | oui |
| `mfixe3-sj` | oui | gardé | 3 | 3 | 3 | 3 | neutralisé | non |

Avec la Jumelle, un *Présage* dont la Carte jumelle est Enracinée s'accomplit un cran plus tôt : un Seuil de 3 vaut alors 2.

## 3. Le marqueur gardé, sans *Présage*, sur sept tours

Case : `Arbres sauvés % · fins avant le Tour 5 % · fins aux Tours 5 et 6 %`.

| Profil | Sans la protection | Protection, marqueur gardé |
| :--- | :---: | :---: |
| `B6_ROLLOUT` — Anticipation, déroulement x1 (juge de l'étalonnage) | 66,1 · 0,0 · 0,0 | 66,1 · 0,0 · 0,0 |
| `B4_EXPERT` — Expert recherche | 59,4 · 0,0 · 0,0 | 59,3 · 0,0 · 0,0 |
| `B3_ATTENTIF` — Table attentive | 55,9 · 0,0 · 0,0 | 56,2 · 0,0 · 0,0 |
| `B1_DEBUTANT` — Débutant myope | 47,9 · 0,0 · 0,0 | 47,9 · 0,0 · 0,0 |
| `R33_SANS_TENIR` — Recette de Parade, deux conventions | 45,6 · 0,0 · 0,0 | 45,6 · 0,0 · 0,0 |
| `E1_APPEL` — Recette de Parade, appel | 39,5 · 0,0 · 0,0 | 39,5 · 0,0 · 0,0 |
| `C_BATISSEUR_GARDIENS` — Témoin : bâtit des Gardiens, sans protection | 42,1 · 0,0 · 0,0 | 42,1 · 0,0 · 0,0 |
| `C_PROTEGE_LIBRE` — Contrôle : protection des pions libres | 42,1 · 0,0 · 0,0 | 41,9 · 0,0 · 0,0 |
| `C_PROTEGE_CYCLE` — Contrôle : protection à la chaîne | 42,1 · 0,0 · 0,0 | 40,9 · 0,0 · 0,0 |

Relevés :
- `B3_ATTENTIF` : 55,9 % sans la protection, 56,2 % avec le marqueur gardé. `B4_EXPERT` : 59,4 et 59,3 %. `B6_ROLLOUT` : 66,1 et 66,1 %. Recette à la chaîne : 42,1 et 40,9 %.
- Campagne 2, marqueur rendu au Ménage, mêmes parties : `B3_ATTENTIF` 55,9 %, `B4_EXPERT` 59,4 %, `B6_ROLLOUT` 65,4 % (avant la correction de son classement), recette à la chaîne 41,1 %.

| Par partie | `B6_ROLLOUT` | `B4_EXPERT` | `B3_ATTENTIF` | `C_PROTEGE_LIBRE` | `C_PROTEGE_CYCLE` |
| :--- | :---: | :---: | :---: | :---: | :---: |
| Gardiens bâtis | 2,30 | 0,34 | 0,67 | 3,92 | 3,77 |
| Mises sous protection | 1,87 | 0,36 | 2,38 | 2,02 | 10,09 |
| Poses avec marqueur | 0,54 | 0,28 | 0,88 | 1,62 | 7,46 |
| Parades | 5,37 | 5,35 | 5,96 | 8,43 | 7,82 |
| — dont avec un marqueur | 0,45 | 0,11 | 0,77 | 1,31 | 4,70 |

## 4. L'Éveil à Seuil fixe

Case : `Arbres sauvés % · fins avant le Tour 5 % · fins aux Tours 5 et 6 %`. Le Sommeil est neutralisé.

| Profil | Seuil 2, marqueur rendu | Seuil 3, marqueur rendu | Seuil 2, marqueur gardé | Seuil 3, marqueur gardé | Seuil 4, marqueur gardé |
| :--- | :---: | :---: | :---: | :---: | :---: |
| `B6_ROLLOUT` — Anticipation, déroulement x1 (juge de l'étalonnage) | 67,6 · 13,6 · 19,8 | 65,8 · 2,1 · 7,4 | 67,5 · 11,9 · 22,7 | 66,0 · 0,8 · 8,1 | 66,2 · 0,0 · 1,5 |
| `B4_EXPERT` — Expert recherche | 59,5 · 1,8 · 5,3 | 59,3 · 0,3 · 1,9 | 59,6 · 1,4 · 6,2 | 59,4 · 0,2 · 2,4 | 59,4 · 0,0 · 1,1 |
| `B3_ATTENTIF` — Table attentive | 59,9 · 13,0 · 22,1 | 56,8 · 1,6 · 10,8 | 61,3 · 13,6 · 31,4 | 58,5 · 1,4 · 23,3 | 57,0 · 0,0 · 8,7 |
| `B1_DEBUTANT` — Débutant myope | 47,9 · 0,0 · 0,0 | 47,9 · 0,0 · 0,0 | 47,9 · 0,0 · 0,0 | 47,9 · 0,0 · 0,0 | 47,9 · 0,0 · 0,0 |
| `R33_SANS_TENIR` — Recette de Parade, deux conventions | 45,6 · 0,0 · 0,0 | 45,6 · 0,0 · 0,0 | 45,6 · 0,0 · 0,0 | 45,6 · 0,0 · 0,0 | 45,6 · 0,0 · 0,0 |
| `E1_APPEL` — Recette de Parade, appel | 39,5 · 0,0 · 0,0 | 39,5 · 0,0 · 0,0 | 39,5 · 0,0 · 0,0 | 39,5 · 0,0 · 0,0 | 39,5 · 0,0 · 0,0 |
| `C_BATISSEUR_GARDIENS` — Témoin : bâtit des Gardiens, sans protection | 42,1 · 0,0 · 0,0 | 42,1 · 0,0 · 0,0 | 42,1 · 0,0 · 0,0 | 42,1 · 0,0 · 0,0 | 42,1 · 0,0 · 0,0 |
| `C_PROTEGE_LIBRE` — Contrôle : protection des pions libres | 43,9 · 2,6 · 20,0 | 42,0 · 0,3 · 5,9 | 43,7 · 1,0 · 17,8 | 42,1 · 0,0 · 3,1 | 41,9 · 0,0 · 0,4 |
| `C_PROTEGE_CYCLE` — Contrôle : protection à la chaîne | 56,1 · 36,3 · 53,3 | 50,9 · 15,1 · 61,9 | 54,4 · 35,5 · 50,9 | 50,3 · 14,7 · 57,2 | 47,7 · 3,2 · 56,0 |

Relevés :
- **Fins par l'Éveil, Seuil 3, marqueur gardé.** `B6_ROLLOUT` 8,8 %, `B4_EXPERT` 2,6 %, `B3_ATTENTIF` 24,7 %, recette à la chaîne 71,9 %. Avec le marqueur rendu au Ménage : 9,6, 2,2, 12,4 et 77,0 %.
- **Seuil 2, marqueur gardé.** `B6_ROLLOUT` 34,6 %, `B4_EXPERT` 7,6 %, `B3_ATTENTIF` 45,0 %, recette à la chaîne 86,4 % ; fins avant le Tour 5 : 11,9, 1,4, 13,6 et 35,5 %.
- **Seuil 4, marqueur gardé.** `B6_ROLLOUT` 1,5 %, `B4_EXPERT` 1,1 %, `B3_ATTENTIF` 8,7 %, recette à la chaîne 59,1 %.
- **Arbres sauvés, du repère au Seuil 3 avec marqueur gardé.** `B3_ATTENTIF` de 55,9 à 58,5 %, `B4_EXPERT` de 59,4 à 59,4 %, `B6_ROLLOUT` de 66,1 à 66,0 %, recette à la chaîne de 42,1 à 50,3 %.
- **Écart entre `B3_ATTENTIF` et la recette à la chaîne**, marqueur gardé : 6,9 points au Seuil 2, 8,2 au Seuil 3, 9,3 au Seuil 4. Marqueur rendu : 3,9 au Seuil 2, 5,9 au Seuil 3.
- **Recettes de Parade pure** : aucune fin par l'Éveil, dans aucune configuration.

Usages par partie, Seuil 3, marqueur gardé (`mfixe3`) :

| Par partie | `B6_ROLLOUT` | `B4_EXPERT` | `B3_ATTENTIF` | `C_PROTEGE_LIBRE` | `C_PROTEGE_CYCLE` |
| :--- | :---: | :---: | :---: | :---: | :---: |
| Gardiens bâtis | 2,27 | 0,41 | 0,67 | 3,92 | 3,82 |
| Mises sous protection | 2,08 | 0,48 | 2,30 | 1,91 | 3,72 |
| Poses avec marqueur | 0,98 | 0,51 | 3,44 | 1,59 | 3,74 |
| Parades | 5,22 | 5,31 | 5,77 | 8,39 | 6,37 |
| — dont avec un marqueur | 0,82 | 0,15 | 0,88 | 1,29 | 2,81 |

## 5. Détail par taille de table

Seuil 3, marqueur gardé (`mfixe3`) :

| Profil | Mesure | 3J | 4J | 5J | 6J |
| :--- | :--- | :---: | :---: | :---: | :---: |
| `B6_ROLLOUT` | Arbres sauvés, % | 64,7 | 63,7 | 66,8 | 67,4 |
| `B6_ROLLOUT` | Fins avant le Tour 5, % | 0,0 | 0,8 | 0,3 | 1,6 |
| `B6_ROLLOUT` | Fins aux Tours 5 et 6, % | 0,0 | 6,9 | 10,4 | 8,8 |
| `B6_ROLLOUT` | — dues à l'Éveil, tous tours, % | 0,0 | 7,7 | 10,8 | 10,3 |
| `B4_EXPERT` | Arbres sauvés, % | 57,7 | 58,3 | 59,0 | 61,2 |
| `B4_EXPERT` | Fins avant le Tour 5, % | 0,0 | 0,7 | 0,1 | 0,1 |
| `B4_EXPERT` | Fins aux Tours 5 et 6, % | 1,2 | 4,4 | 2,4 | 1,4 |
| `B4_EXPERT` | — dues à l'Éveil, tous tours, % | 1,2 | 5,1 | 2,5 | 1,4 |
| `B3_ATTENTIF` | Arbres sauvés, % | 63,7 | 60,4 | 58,3 | 55,8 |
| `B3_ATTENTIF` | Fins avant le Tour 5, % | 2,5 | 1,4 | 1,9 | 0,3 |
| `B3_ATTENTIF` | Fins aux Tours 5 et 6, % | 32,1 | 27,0 | 22,5 | 18,7 |
| `B3_ATTENTIF` | — dues à l'Éveil, tous tours, % | 34,6 | 28,4 | 24,4 | 19,0 |
| `C_PROTEGE_CYCLE` | Arbres sauvés, % | 55,3 | 51,3 | 48,5 | 50,2 |
| `C_PROTEGE_CYCLE` | Fins avant le Tour 5, % | 6,2 | 10,5 | 13,4 | 22,1 |
| `C_PROTEGE_CYCLE` | Fins aux Tours 5 et 6, % | 63,3 | 63,6 | 48,9 | 60,3 |
| `C_PROTEGE_CYCLE` | — dues à l'Éveil, tous tours, % | 69,6 | 74,0 | 62,4 | 82,4 |

Seuil 3, marqueur rendu au Ménage (`fixe3`), fins par l'Éveil :

| Profil | Mesure | 3J | 4J | 5J | 6J |
| :--- | :--- | :---: | :---: | :---: | :---: |
| `B6_ROLLOUT` | — dues à l'Éveil, tous tours, % | 6,2 | 7,7 | 10,8 | 10,6 |
| `B4_EXPERT` | — dues à l'Éveil, tous tours, % | 2,5 | 3,8 | 2,2 | 1,0 |
| `B3_ATTENTIF` | — dues à l'Éveil, tous tours, % | 9,8 | 15,9 | 13,2 | 9,5 |
| `C_PROTEGE_CYCLE` | — dues à l'Éveil, tous tours, % | 46,0 | 62,6 | 82,2 | 91,7 |

Seuil 2, marqueur gardé (`mfixe2`) :

| Profil | Mesure | 3J | 4J | 5J | 6J |
| :--- | :--- | :---: | :---: | :---: | :---: |
| `B6_ROLLOUT` | Fins avant le Tour 5, % | 0,8 | 15,2 | 14,0 | 10,6 |
| `B6_ROLLOUT` | — dues à l'Éveil, tous tours, % | 10,8 | 35,4 | 37,9 | 38,1 |
| `B4_EXPERT` | Fins avant le Tour 5, % | 1,2 | 2,8 | 1,7 | 0,1 |
| `B4_EXPERT` | — dues à l'Éveil, tous tours, % | 4,2 | 11,4 | 7,8 | 5,8 |
| `B3_ATTENTIF` | Fins avant le Tour 5, % | 20,6 | 18,3 | 12,7 | 8,7 |
| `B3_ATTENTIF` | — dues à l'Éveil, tous tours, % | 53,5 | 49,0 | 47,9 | 35,6 |
| `C_PROTEGE_CYCLE` | Fins avant le Tour 5, % | 43,3 | 41,8 | 28,4 | 36,7 |
| `C_PROTEGE_CYCLE` | — dues à l'Éveil, tous tours, % | 79,0 | 80,0 | 87,0 | 92,9 |

## 6. Avec le Sommeil, et sans le cran de la Jumelle

Case : `Arbres sauvés % · fins par l'Éveil % · fins par le Sommeil %` (fins avant le Tour 7). Seuil d'Éveil 3, marqueur gardé.

| Profil | Éveil seul | Avec le Sommeil à 70 % | Éveil seul, sans la Jumelle |
| :--- | :---: | :---: | :---: |
| `B6_ROLLOUT` — Anticipation, déroulement x1 (juge de l'étalonnage) | 66,0 · 8,8 · 0,0 | 67,0 · 9,1 · 18,3 | 65,7 · 6,2 · 0,0 |
| `B4_EXPERT` — Expert recherche | 59,4 · 2,6 · 0,0 | 59,3 · 2,5 · 4,0 | 59,3 · 1,3 · 0,0 |
| `B3_ATTENTIF` — Table attentive | 58,5 · 24,7 · 0,0 | 58,6 · 24,5 · 0,4 | 57,1 · 8,8 · 0,0 |
| `B1_DEBUTANT` — Débutant myope | 47,9 · 0,0 · 0,0 | 47,9 · 0,0 · 0,0 | 47,9 · 0,0 · 0,0 |
| `R33_SANS_TENIR` — Recette de Parade, deux conventions | 45,6 · 0,0 · 0,0 | 45,6 · 0,0 · 0,0 | 45,6 · 0,0 · 0,0 |
| `E1_APPEL` — Recette de Parade, appel | 39,5 · 0,0 · 0,0 | 39,5 · 0,0 · 0,0 | 39,5 · 0,0 · 0,0 |
| `C_BATISSEUR_GARDIENS` — Témoin : bâtit des Gardiens, sans protection | 42,1 · 0,0 · 0,0 | 42,1 · 0,0 · 0,0 | 42,1 · 0,0 · 0,0 |
| `C_PROTEGE_LIBRE` — Contrôle : protection des pions libres | 42,1 · 3,1 · 0,0 | 42,1 · 3,1 · 0,0 | 42,1 · 3,1 · 0,0 |
| `C_PROTEGE_CYCLE` — Contrôle : protection à la chaîne | 50,3 · 71,9 · 0,0 | 50,3 · 71,9 · 0,0 | 50,3 · 71,9 · 0,0 |

Relevés :
- **Total des fins anticipées avec le Sommeil à 70 %.** `B6_ROLLOUT` 27,4 %, dont 1,9 % avant le Tour 5 ; `B4_EXPERT` 6,5 % ; `B3_ATTENTIF` 24,9 %.
- **Sans le cran de la Jumelle Enracinée.** Fins par l'Éveil : `B6_ROLLOUT` 6,2 % contre 8,8 %, `B4_EXPERT` 1,3 contre 2,6 %, `B3_ATTENTIF` 8,8 contre 24,7 %, recette à la chaîne 71,9 contre 71,9 %.

## 7. Limites

- Un seul jeu de graines, celui d'exploration ; deux passes par profil, une pour `B6_ROLLOUT`. Les écarts de moins d'un point entre deux colonnes ne se lisent pas.
- Les Seuils fixes essayés sont des sondages, les mêmes pour les six *Présages* d'Éveil.
- `B4_EXPERT` regarde un tour devant lui ; `B6_ROLLOUT` tire ses poses de protection d'une famille de coups aux poids non réglés pour elle (`docs/JOURNAL_DES_BOTS.md`, essai 15).
- Avec le marqueur gardé, `B6_ROLLOUT` pose en forêt environ un marqueur pour deux mises sous protection (tableaux des usages) ; la part due à son classement des poses n'est pas mesurée.
- La recette à la chaîne a été retouchée pour la variante le jour même ; une recette plus fine peut exister.
- La recette à la chaîne n'Enracine aucune Carte : le cran de la Jumelle ne joue pas pour elle.
- La variante sans le cran de la Jumelle n'est mesurée qu'au Seuil 3.

## 8. Hypothèses prises sans interrompre l'auteur

`docs/JOURNAL_DECISIONS_REMANIEMENT.md`, section 6.5 : le marqueur suit le joueur et non le pion (H14.1), deux marqueurs au plus par joueur (H14.2), un marqueur par pose et sans le Duel (H14.3), le marqueur part à la première Parade réussie même si elle aurait tenu sans lui (H14.4), il reste à son joueur sinon (H14.5), l'emplacement se libère au Ménage (H14.6), le cran de la Jumelle reste actif (H15.1).
