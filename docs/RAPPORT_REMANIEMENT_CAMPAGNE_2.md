# Rapport — Remaniement du candidat, campagne 2 : la protection du Gardien (31 décembre 2026)

> **Statut : relevé de mesures, soumis à l'auteur.** Les règles mesurées ici sont des options de `GameConfig` éteintes par défaut.
> Le candidat scellé n'a pas bougé ; aucun Seuil de [`contracts/fin_alternative_v1.json`](../contracts/fin_alternative_v1.json) n'a été modifié.
> Ce rapport relève des chiffres ; il ne propose aucune règle. Les choix restent à l'auteur.
>
> **Erratum du 31 décembre 2026, après la campagne 3.** `B6_ROLLOUT` portait un second défaut au commit mesuré ici (`ca14c6a`) : quand il ne manquait qu'un point à sa Parade, il n'envoyait pas son Défenseur protégé. Ses fins par l'Éveil relevées dans ce rapport sont donc des planchers. Le défaut est corrigé au commit `6a2432e` ; les mêmes réglages à Seuil fixe sont rejoués dans [`RAPPORT_REMANIEMENT_CAMPAGNE_3.md`](RAPPORT_REMANIEMENT_CAMPAGNE_3.md). Les nombres des autres profils ne sont pas touchés.

## 1. En-tête et traçabilité

| Champ | Valeur |
| :--- | :--- |
| Branche | `feat/m3bis-routines-externes` |
| Commit du code mesuré | `ca14c6a` (règle et bots : `9a42d38` ; correction du joueur par anticipation : `ca14c6a`) |
| Empreinte `engine_bots_sha256` | `cc8e812a5b0fa68a`, identique sur les 26 tirs |
| Graine maîtresse | `20261229`, graines d'exploration seulement (`holdout_violations = 0` sur les 26 tirs) |
| Environnement | GitHub Actions, PyPy 3.11.17, 4 processus |
| Instrument | `scripts/labo.py marche2-candidat --volet v1a-socle --plans naturel,force`, avec `--config-json` et `--presage-seuils-json` |
| Tirs | 26 tirs `tir-rem3b-<configuration>-rapides` et `-lents` |
| Premier jet écarté | 26 tirs `tir-rem3-*`, commit `9a42d38` : `B6_ROLLOUT` n'y jouait pas la protection (0,03 mise par partie pour 2,4 Gardiens bâtis). Seuls les tirs `tir-rem3b-*` sont lus ici. |
| Volume | **232,024 parties**, `decisions_non_retrouvees_total = 0` partout |

**Départs.** 197 tables au départ `NORMAL`, sur deux plans : « naturel » (les *Présages* de la table sont tirés comme en partie) et « forcé » (chaque *Présage* possible est imposé à son tour, 579 départs pondérés). Deux passes par profil rapide et pour `B4_EXPERT`, une passe pour `B6_ROLLOUT`.

**Lecture.** Chaque nombre est la moyenne des deux plans. « Arbres sauvés » est le score final en part des Arbres de départ.

**Socle commun aux treize configurations.** Le jeu remanié de la campagne 1 sans l'Éveil à deux compteurs : sans Tenir coûte que coûte, sans coups d'éclat, deux *Présages* par partie, Harpie féroce à une proie, Piège sur demande.

## 2. Ce qui est mesuré

La protection du Gardien (`docs/REGLES_V1_CANDIDAT_MOTEUR.md`, section 6 ; décisions et hypothèses dans `docs/JOURNAL_DECISIONS_REMANIEMENT.md`, section 6) : un Défenseur retenu un tour sur un Gardien bâti reçoit un marqueur au Ménage et compte double à sa sortie en forêt. En mode avancé, chaque protégé d'une Parade réussie avance le *Présage* d'Éveil d'un cran.

### 2.1 Configurations

| Configuration (nom du tir) | Protection | Ce que compte l'Éveil | Seuil d'Éveil 3J | 4J | 5J | 6J | Seuils du Sommeil |
| :--- | :---: | :--- | :---: | :---: | :---: | :---: | :--- |
| `ref` | non | rien (neutralisé) | — | — | — | — | neutralisés |
| `base` | oui | rien (neutralisé) | — | — | — | — | neutralisés |
| `eveil-m1` | oui | les protégés | 2 | 3 | 4 | 5 | neutralisés |
| `eveil-0` | oui | les protégés | 3 | 4 | 5 | 6 | neutralisés |
| `eveil-p1` | oui | les protégés | 4 | 5 | 6 | 7 | neutralisés |
| `insectes-0` | oui | les protégés et les Insectes | 3 | 4 | 5 | 6 | neutralisés |
| `insectes-p1` | oui | les protégés et les Insectes | 4 | 5 | 6 | 7 | neutralisés |
| `sommeil-60` | non | rien (neutralisé) | — | — | — | — | 60 % des Seuils scellés |
| `sommeil-70` | non | rien (neutralisé) | — | — | — | — | 70 % des Seuils scellés |
| `tout-m1-s60` | oui | les protégés | 2 | 3 | 4 | 5 | 60 % |
| `tout-0-s60` | oui | les protégés | 3 | 4 | 5 | 6 | 60 % |
| `tout-0-s70` | oui | les protégés | 3 | 4 | 5 | 6 | 70 % |
| `sans-jumelle` | oui | les protégés | 3 | 4 | 5 | 6 | 60 %, sans le cran de la Jumelle Enracinée |

Un *Présage* neutralisé reçoit un Seuil de 99 : il est sur la table et n'arrête rien. Les Seuils d'Éveil sont les mêmes pour les six *Présages* d'Éveil. Tous sont passés en mémoire, jamais écrits au contrat.

### 2.2 Seuils du Sommeil essayés

| *Présage* | Scellé 3J / 4J / 5J / 6J | 70 % | 60 % |
| :---: | :---: | :---: | :---: |
| `#19` | 9 / 11 / 12 / 13 | 7 / 8 / 9 / 10 | 6 / 7 / 8 / 8 |
| `#20` | 6 / 8 / 10 / 11 | 5 / 6 / 7 / 8 | 4 / 5 / 6 / 7 |
| `#29` | 7 / 9 / 11 / 13 | 5 / 7 / 8 / 10 | 5 / 6 / 7 / 8 |

## 3. La mécanique seule, sans *Présage*, sur sept tours

Case : `Arbres sauvés % · fins avant le Tour 5 % · fins aux Tours 5 et 6 %`.

| Profil | Sans la protection | Avec la protection |
| :--- | :---: | :---: |
| `B6_ROLLOUT` — Anticipation, déroulement x1 (juge de l'étalonnage) | 66,1 · 0,0 · 0,0 | 65,4 · 0,0 · 0,0 |
| `B4_EXPERT` — Expert recherche | 59,4 · 0,0 · 0,0 | 59,4 · 0,0 · 0,0 |
| `B3_ATTENTIF` — Table attentive | 55,9 · 0,0 · 0,0 | 55,9 · 0,0 · 0,0 |
| `B1_DEBUTANT` — Débutant myope | 47,9 · 0,0 · 0,0 | 47,9 · 0,0 · 0,0 |
| `A3_SENTINELLE_SECRET` — Automate, sentinelle du secret | 37,9 · 0,0 · 0,0 | 37,9 · 0,0 · 0,0 |
| `R33_SANS_TENIR` — Recette de Parade, deux conventions | 45,6 · 0,0 · 0,0 | 45,6 · 0,0 · 0,0 |
| `E1_APPEL` — Recette de Parade, appel | 39,5 · 0,0 · 0,0 | 39,5 · 0,0 · 0,0 |
| `C_HARPIE_SOLO` — Contrôle : Harpie à une proie | 41,1 · 0,0 · 0,0 | 41,1 · 0,0 · 0,0 |
| `C_APPEL_PIEGE` — Contrôle : appel du Piège | 50,8 · 0,0 · 0,0 | 50,8 · 0,0 · 0,0 |
| `C_BATISSEUR_GARDIENS` — Témoin : bâtit des Gardiens, sans protection | 42,1 · 0,0 · 0,0 | 42,1 · 0,0 · 0,0 |
| `C_PROTEGE_LIBRE` — Contrôle : protection des pions libres | 42,1 · 0,0 · 0,0 | 41,4 · 0,0 · 0,0 |
| `C_PROTEGE_CYCLE` — Contrôle : protection à la chaîne | 42,1 · 0,0 · 0,0 | 41,1 · 0,0 · 0,0 |

Relevés :
- `B3_ATTENTIF` : 55,9 % sans la protection, 55,9 % avec. `B4_EXPERT` : 59,4 et 59,4 %. `B6_ROLLOUT` : 66,1 et 65,4 %.
- La recette qui protège à la chaîne : 41,1 %, contre 42,1 % pour son témoin qui bâtit les mêmes Gardiens sans protéger. Celle qui ne protège que ses pions libres : 41,4 %.
- Les profils qui ne bâtissent aucun Gardien n'ont aucun emplacement : leurs chiffres sont ceux du repère.

Usages par partie, avec la protection (`base`) :

| Par partie | `B6_ROLLOUT` | `B4_EXPERT` | `B3_ATTENTIF` | `R33_SANS_TENIR` | `C_APPEL_PIEGE` | `C_HARPIE_SOLO` | `C_PROTEGE_LIBRE` | `C_PROTEGE_CYCLE` |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| Gardiens bâtis | 2,11 | 0,35 | 0,67 | 0,00 | 0,00 | 0,33 | 3,92 | 3,57 |
| Mises sous protection | 1,46 | 0,23 | 0,97 | 0,00 | 0,00 | 0,00 | 1,77 | 6,66 |
| Sorties d'un protégé | 1,44 | 0,23 | 0,97 | 0,00 | 0,00 | 0,00 | 1,09 | 4,86 |
| Parades | 5,25 | 5,33 | 5,80 | 12,42 | 11,05 | 10,28 | 8,24 | 8,12 |
| — dont avec un protégé | 0,60 | 0,09 | 0,66 | 0,00 | 0,00 | 0,00 | 1,31 | 5,53 |
| — dont avec un Insecte | 0,77 | 0,49 | 0,62 | 0,63 | 0,61 | 0,58 | 0,62 | 0,62 |
| Protections manquées (doublon) | 0,08 | 0,03 | 0,01 | 0,00 | 0,00 | 0,00 | 0,00 | 0,00 |
| Pièges tendus | 2,64 | 3,84 | 4,08 | 2,24 | 4,64 | 0,25 | 2,27 | 2,25 |
| Pièges déclenchés | 1,99 | 3,02 | 3,14 | 2,26 | 4,01 | 0,86 | 2,30 | 2,29 |
| Oublis | 5,20 | 3,20 | 0,92 | 0,00 | 0,00 | 1,83 | 0,00 | 0,00 |
| — dont par un Gardien | 0,54 | 0,01 | 0,00 | 0,00 | 0,00 | 1,83 | 0,00 | 0,00 |

## 4. L'Éveil seul, à trois Seuils, et la variante Insectes

Case : `Arbres sauvés % · fins avant le Tour 5 % · fins aux Tours 5 et 6 %`. Le Sommeil est neutralisé.

| Profil | Joueurs − 1 | Joueurs | Joueurs + 1 | Insectes, joueurs | Insectes, joueurs + 1 |
| :--- | :---: | :---: | :---: | :---: | :---: |
| `B6_ROLLOUT` — Anticipation, déroulement x1 (juge de l'étalonnage) | 65,4 · 0,4 · 2,8 | 65,4 · 0,0 · 0,8 | 65,4 · 0,0 · 0,0 | 65,9 · 1,6 · 8,3 | 65,8 · 0,7 · 3,2 |
| `B4_EXPERT` — Expert recherche | 59,4 · 0,4 · 1,2 | 59,3 · 0,0 · 0,6 | 59,3 · 0,0 · 0,0 | 59,1 · 0,0 · 1,1 | 59,1 · 0,0 · 0,3 |
| `B3_ATTENTIF` — Table attentive | 56,7 · 2,2 · 6,4 | 56,0 · 0,0 · 1,9 | 55,9 · 0,0 · 0,2 | 56,4 · 0,9 · 4,8 | 56,0 · 0,2 · 1,3 |
| `B1_DEBUTANT` — Débutant myope | 47,9 · 0,0 · 0,0 | 47,9 · 0,0 · 0,0 | 47,9 · 0,0 · 0,0 | 47,9 · 0,0 · 0,0 | 47,9 · 0,0 · 0,0 |
| `A3_SENTINELLE_SECRET` — Automate, sentinelle du secret | 37,9 · 0,0 · 0,0 | 37,9 · 0,0 · 0,0 | 37,9 · 0,0 · 0,0 | 37,9 · 0,0 · 0,0 | 37,9 · 0,0 · 0,0 |
| `R33_SANS_TENIR` — Recette de Parade, deux conventions | 45,6 · 0,0 · 0,0 | 45,6 · 0,0 · 0,0 | 45,6 · 0,0 · 0,0 | 45,6 · 0,0 · 0,0 | 45,6 · 0,0 · 0,0 |
| `E1_APPEL` — Recette de Parade, appel | 39,5 · 0,0 · 0,0 | 39,5 · 0,0 · 0,0 | 39,5 · 0,0 · 0,0 | 39,5 · 0,0 · 0,0 | 39,5 · 0,0 · 0,0 |
| `C_HARPIE_SOLO` — Contrôle : Harpie à une proie | 41,1 · 0,0 · 0,0 | 41,1 · 0,0 · 0,0 | 41,1 · 0,0 · 0,0 | 41,1 · 0,0 · 0,0 | 41,1 · 0,0 · 0,0 |
| `C_APPEL_PIEGE` — Contrôle : appel du Piège | 50,8 · 0,0 · 0,0 | 50,8 · 0,0 · 0,0 | 50,8 · 0,0 · 0,0 | 50,8 · 0,0 · 0,0 | 50,8 · 0,0 · 0,0 |
| `C_BATISSEUR_GARDIENS` — Témoin : bâtit des Gardiens, sans protection | 42,1 · 0,0 · 0,0 | 42,1 · 0,0 · 0,0 | 42,1 · 0,0 · 0,0 | 42,1 · 0,0 · 0,0 | 42,1 · 0,0 · 0,0 |
| `C_PROTEGE_LIBRE` — Contrôle : protection des pions libres | 41,8 · 0,6 · 3,2 | 41,5 · 0,1 · 0,6 | 41,4 · 0,0 · 0,2 | 41,6 · 0,2 · 2,0 | 41,4 · 0,1 · 0,5 |
| `C_PROTEGE_CYCLE` — Contrôle : protection à la chaîne | 48,1 · 7,0 · 57,5 | 44,9 · 1,7 · 39,7 | 42,8 · 0,2 · 21,4 | 46,6 · 4,1 · 50,0 | 44,1 · 1,1 · 32,1 |

Relevés :
- **Fins anticipées par l'Éveil, au Seuil « joueurs − 1 ».** `B6_ROLLOUT` 3,2 %, `B4_EXPERT` 1,6 %, `B3_ATTENTIF` 8,5 %, recette à la chaîne 64,5 %.
- **Au Seuil « joueurs ».** `B6_ROLLOUT` 0,8 %, `B4_EXPERT` 0,6 %, `B3_ATTENTIF` 1,9 %, recette à la chaîne 41,3 %.
- **Arbres sauvés.** Du repère sans *Présage* au Seuil « joueurs − 1 » : `B3_ATTENTIF` de 55,9 à 56,7 %, `B4_EXPERT` de 59,4 à 59,4 %, `B6_ROLLOUT` de 66,1 à 65,4 %, recette à la chaîne de 42,1 à 48,1 %.
- **Écart entre la table attentive et la recette à la chaîne** : 8,6 points au Seuil « joueurs − 1 », 11,1 au Seuil « joueurs », 13,1 au Seuil « joueurs + 1 ».
- **Recettes de Parade pure** (`R33_SANS_TENIR`, `E1_APPEL`, `A3_SENTINELLE_SECRET`) : aucune fin par l'Éveil, à aucun Seuil.
- **Variante Insectes, au Seuil « joueurs ».** Fins par l'Éveil : `B6_ROLLOUT` 9,9 % (contre 0,8 % sans la variante), `B4_EXPERT` 1,1 % (0,6), `B3_ATTENTIF` 5,7 % (1,9), recette à la chaîne 54,1 % (41,3). Les recettes de Parade pure restent à 0,0 % au plus.

Usages par partie, au Seuil « joueurs » (`eveil-0`) :

| Par partie | `B6_ROLLOUT` | `B4_EXPERT` | `B3_ATTENTIF` | `R33_SANS_TENIR` | `C_APPEL_PIEGE` | `C_HARPIE_SOLO` | `C_PROTEGE_LIBRE` | `C_PROTEGE_CYCLE` |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| Gardiens bâtis | 2,10 | 0,36 | 0,66 | 0,00 | 0,00 | 0,33 | 3,92 | 3,55 |
| Mises sous protection | 1,45 | 0,27 | 0,99 | 0,00 | 0,00 | 0,00 | 1,76 | 5,81 |
| Sorties d'un protégé | 1,43 | 0,27 | 0,98 | 0,00 | 0,00 | 0,00 | 1,09 | 4,18 |
| Parades | 5,23 | 5,31 | 5,79 | 12,42 | 11,05 | 10,28 | 8,23 | 7,12 |
| — dont avec un protégé | 0,60 | 0,14 | 0,70 | 0,00 | 0,00 | 0,00 | 1,31 | 4,75 |
| — dont avec un Insecte | 0,77 | 0,49 | 0,62 | 0,63 | 0,61 | 0,58 | 0,62 | 0,60 |
| Protections manquées (doublon) | 0,09 | 0,05 | 0,01 | 0,00 | 0,00 | 0,00 | 0,00 | 0,00 |
| Pièges tendus | 2,65 | 3,83 | 4,07 | 2,24 | 4,64 | 0,25 | 2,27 | 2,04 |
| Pièges déclenchés | 1,97 | 3,01 | 3,14 | 2,26 | 4,01 | 0,86 | 2,29 | 2,08 |
| Oublis | 5,17 | 3,20 | 0,91 | 0,00 | 0,00 | 1,83 | 0,00 | 0,00 |
| — dont par un Gardien | 0,53 | 0,01 | 0,00 | 0,00 | 0,00 | 1,83 | 0,00 | 0,00 |

## 5. Le Sommeil seul

Case : `Arbres sauvés % · fins avant le Tour 5 % · fins aux Tours 5 et 6 %`. L'Éveil est neutralisé, la protection éteinte.

| Profil | 60 % des Seuils scellés | 70 % des Seuils scellés |
| :--- | :---: | :---: |
| `B6_ROLLOUT` — Anticipation, déroulement x1 (juge de l'étalonnage) | 67,5 · 3,2 · 25,1 | 67,2 · 0,7 · 15,2 |
| `B4_EXPERT` — Expert recherche | 59,4 · 0,2 · 9,2 | 59,2 · 0,0 · 4,2 |
| `B3_ATTENTIF` — Table attentive | 56,1 · 0,0 · 0,8 | 56,0 · 0,0 · 0,4 |
| `B1_DEBUTANT` — Débutant myope | 47,9 · 0,0 · 0,0 | 47,9 · 0,0 · 0,0 |
| `R33_SANS_TENIR` — Recette de Parade, deux conventions | 45,6 · 0,0 · 0,0 | 45,6 · 0,0 · 0,0 |
| `C_HARPIE_SOLO` — Contrôle : Harpie à une proie | 41,1 · 0,0 · 0,6 | 41,1 · 0,0 · 0,0 |

Relevés :
- Fins anticipées de `B6_ROLLOUT` : 28,3 % à 60 %, 15,9 % à 70 %, dont 3,2 et 0,7 % avant le Tour 5. `B4_EXPERT` : 9,4 et 4,2 %. `B3_ATTENTIF` : 0,8 et 0,4 %.

## 6. Les deux *Présages* ensemble, et la variante sans le cran de la Jumelle

Case : `Arbres sauvés % · fins par l'Éveil % · fins par le Sommeil %` (fins avant le Tour 7).

| Profil | Éveil joueurs − 1, Sommeil 60 % | Éveil joueurs, Sommeil 60 % | Éveil joueurs, Sommeil 70 % | Idem 2e colonne, sans la Jumelle |
| :--- | :---: | :---: | :---: | :---: |
| `B6_ROLLOUT` — Anticipation, déroulement x1 (juge de l'étalonnage) | 66,8 · 3,1 · 27,9 | 66,8 · 0,6 · 28,6 | 66,0 · 0,5 · 17,1 | 66,5 · 0,5 · 25,6 |
| `B4_EXPERT` — Expert recherche | 59,4 · 1,3 · 9,1 | 59,4 · 0,5 · 9,0 | 59,2 · 0,6 · 4,0 | 59,3 · 0,0 · 8,1 |
| `B3_ATTENTIF` — Table attentive | 56,9 · 8,7 · 0,7 | 56,2 · 2,0 · 0,7 | 56,1 · 1,9 · 0,6 | 56,1 · 0,2 · 0,7 |
| `B1_DEBUTANT` — Débutant myope | 47,9 · 0,0 · 0,0 | 47,9 · 0,0 · 0,0 | 47,9 · 0,0 · 0,0 | 47,9 · 0,0 · 0,0 |
| `A3_SENTINELLE_SECRET` — Automate, sentinelle du secret | 37,9 · 0,0 · 0,0 | 37,9 · 0,0 · 0,0 | 37,9 · 0,0 · 0,0 | 37,9 · 0,0 · 0,0 |
| `R33_SANS_TENIR` — Recette de Parade, deux conventions | 45,6 · 0,0 · 0,0 | 45,6 · 0,0 · 0,0 | 45,6 · 0,0 · 0,0 | 45,6 · 0,0 · 0,0 |
| `E1_APPEL` — Recette de Parade, appel | 39,5 · 0,0 · 0,0 | 39,5 · 0,0 · 0,0 | 39,5 · 0,0 · 0,0 | 39,5 · 0,0 · 0,0 |
| `C_HARPIE_SOLO` — Contrôle : Harpie à une proie | 41,1 · 0,0 · 0,6 | 41,1 · 0,0 · 0,6 | 41,1 · 0,0 · 0,0 | 41,1 · 0,0 · 0,6 |
| `C_APPEL_PIEGE` — Contrôle : appel du Piège | 50,8 · 0,0 · 0,0 | 50,8 · 0,0 · 0,0 | 50,8 · 0,0 · 0,0 | 50,8 · 0,0 · 0,0 |
| `C_BATISSEUR_GARDIENS` — Témoin : bâtit des Gardiens, sans protection | 42,1 · 0,0 · 0,0 | 42,1 · 0,0 · 0,0 | 42,1 · 0,0 · 0,0 | 42,1 · 0,0 · 0,0 |
| `C_PROTEGE_LIBRE` — Contrôle : protection des pions libres | 41,8 · 3,8 · 0,0 | 41,5 · 0,7 · 0,0 | 41,5 · 0,7 · 0,0 | 41,5 · 0,7 · 0,0 |
| `C_PROTEGE_CYCLE` — Contrôle : protection à la chaîne | 48,1 · 64,5 · 0,0 | 44,9 · 41,3 · 0,0 | 44,9 · 41,3 · 0,0 | 44,9 · 41,3 · 0,0 |

Relevés :
- **Total des fins anticipées de `B6_ROLLOUT`** : 31,0 %, 29,2 % et 17,6 % dans les trois premières colonnes, dont 4,7, 3,9 et 1,0 % avant le Tour 5.
- **Sans le cran de la Jumelle Enracinée** (à comparer à la deuxième colonne). `B6_ROLLOUT` : 26,1 % de fins anticipées contre 29,2 %, 66,5 % d'Arbres sauvés contre 66,8 %. `B4_EXPERT` : 8,1 contre 9,5 %. `B3_ATTENTIF` : 1,0 contre 2,7 %. Recette à la chaîne : 41,3 contre 41,3 %.

## 7. Détail par taille de table

Les tirs rendent désormais ce détail. Configuration `tout-0-s60` : Éveil au Seuil « joueurs », Sommeil à 60 %.

| Profil | Mesure | 3J | 4J | 5J | 6J |
| :--- | :--- | :---: | :---: | :---: | :---: |
| `B6_ROLLOUT` | Arbres sauvés, % | 63,7 | 63,9 | 68,2 | 68,2 |
| `B6_ROLLOUT` | Fins avant le Tour 5, % | 0,8 | 2,2 | 2,8 | 7,6 |
| `B6_ROLLOUT` | Fins aux Tours 5 et 6, % | 10,8 | 16,3 | 25,0 | 37,1 |
| `B6_ROLLOUT` | — dues à l'Éveil, tous tours, % | 3,8 | 1,1 | 0,0 | 0,0 |
| `B6_ROLLOUT` | — dues au Sommeil, tous tours, % | 7,9 | 17,4 | 27,8 | 44,7 |
| `B4_EXPERT` | Arbres sauvés, % | 57,2 | 58,3 | 59,1 | 61,2 |
| `B4_EXPERT` | Fins avant le Tour 5, % | 0,0 | 0,6 | 0,1 | 0,1 |
| `B4_EXPERT` | Fins aux Tours 5 et 6, % | 4,6 | 7,3 | 7,4 | 14,7 |
| `B4_EXPERT` | — dues à l'Éveil, tous tours, % | 2,5 | 1,1 | 0,0 | 0,0 |
| `B4_EXPERT` | — dues au Sommeil, tous tours, % | 2,1 | 6,8 | 7,5 | 14,9 |
| `B3_ATTENTIF` | Arbres sauvés, % | 60,8 | 57,6 | 55,8 | 54,0 |
| `B3_ATTENTIF` | Fins avant le Tour 5, % | 0,0 | 0,0 | 0,0 | 0,0 |
| `B3_ATTENTIF` | Fins aux Tours 5 et 6, % | 13,3 | 5,3 | 0,5 | 0,0 |
| `B3_ATTENTIF` | — dues à l'Éveil, tous tours, % | 10,4 | 3,9 | 0,1 | 0,0 |
| `B3_ATTENTIF` | — dues au Sommeil, tous tours, % | 2,9 | 1,4 | 0,3 | 0,0 |
| `C_PROTEGE_CYCLE` | Arbres sauvés, % | 49,0 | 45,5 | 44,4 | 43,7 |
| `C_PROTEGE_CYCLE` | Fins avant le Tour 5, % | 3,1 | 0,6 | 2,5 | 1,0 |
| `C_PROTEGE_CYCLE` | Fins aux Tours 5 et 6, % | 43,5 | 37,8 | 37,1 | 42,9 |
| `C_PROTEGE_CYCLE` | — dues à l'Éveil, tous tours, % | 46,7 | 38,3 | 39,6 | 43,9 |
| `C_PROTEGE_CYCLE` | — dues au Sommeil, tous tours, % | 0,0 | 0,0 | 0,0 | 0,0 |

Repère sans *Présage* ni protection (`ref`), Arbres sauvés :

| Profil | Mesure | 3J | 4J | 5J | 6J |
| :--- | :--- | :---: | :---: | :---: | :---: |
| `B6_ROLLOUT` | Arbres sauvés, % | 65,0 | 65,2 | 66,5 | 66,8 |
| `B4_EXPERT` | Arbres sauvés, % | 57,8 | 58,0 | 59,1 | 61,2 |
| `B3_ATTENTIF` | Arbres sauvés, % | 60,3 | 56,9 | 55,7 | 54,1 |
| `C_PROTEGE_CYCLE` | Arbres sauvés, % | 46,4 | 42,7 | 41,6 | 40,8 |

Éveil seul au Seuil « joueurs − 1 » (`eveil-m1`) :

| Profil | Mesure | 3J | 4J | 5J | 6J |
| :--- | :--- | :---: | :---: | :---: | :---: |
| `B6_ROLLOUT` | Arbres sauvés, % | 63,7 | 63,5 | 66,2 | 66,5 |
| `B6_ROLLOUT` | Fins avant le Tour 5, % | 3,3 | 0,0 | 0,2 | 0,0 |
| `B6_ROLLOUT` | — dues à l'Éveil, tous tours, % | 6,7 | 7,2 | 2,4 | 0,0 |
| `B4_EXPERT` | Arbres sauvés, % | 57,9 | 58,3 | 59,0 | 61,2 |
| `B4_EXPERT` | Fins avant le Tour 5, % | 1,2 | 1,2 | 0,0 | 0,0 |
| `B4_EXPERT` | — dues à l'Éveil, tous tours, % | 6,9 | 3,8 | 0,0 | 0,0 |
| `B3_ATTENTIF` | Arbres sauvés, % | 64,5 | 58,2 | 55,8 | 54,0 |
| `B3_ATTENTIF` | Fins avant le Tour 5, % | 15,2 | 2,8 | 0,0 | 0,0 |
| `B3_ATTENTIF` | — dues à l'Éveil, tous tours, % | 39,4 | 15,9 | 2,4 | 0,1 |
| `C_PROTEGE_CYCLE` | Arbres sauvés, % | 54,7 | 48,5 | 47,7 | 46,1 |
| `C_PROTEGE_CYCLE` | Fins avant le Tour 5, % | 21,0 | 3,1 | 7,3 | 4,7 |
| `C_PROTEGE_CYCLE` | — dues à l'Éveil, tous tours, % | 72,7 | 63,4 | 63,3 | 64,0 |

Relevés :
- **Le Sommeil suit la taille de la table.** À 60 % des Seuils scellés, les fins par le Sommeil de `B6_ROLLOUT` vont de 7,9 % à 3 joueurs à 44,7 % à 6 joueurs ; celles de `B4_EXPERT` de 2,1 à 14,9 %. À 6 joueurs, 7,6 % des parties de `B6_ROLLOUT` finissent avant le Tour 5.
- **L'Éveil par les protégés va dans l'autre sens.** Au Seuil « joueurs − 1 », les fins par l'Éveil de `B3_ATTENTIF` vont de 39,4 % à 3 joueurs à 0,1 % à 6 joueurs ; celles de `B6_ROLLOUT` de 6,7 à 0,0 %. À 3 joueurs, où ce Seuil vaut 2, 15,2 % des parties de `B3_ATTENTIF` finissent avant le Tour 5.
- **La recette à la chaîne**, elle, déclenche l'Éveil à toutes les tailles : de 63,3 à 72,7 % au Seuil « joueurs − 1 ».

## 8. Limites

- Un seul jeu de graines, celui d'exploration ; deux passes par profil, une pour `B6_ROLLOUT`. Les écarts de moins d'un point entre deux colonnes ne se lisent pas.
- Les Seuils essayés sont des grilles de sondage, les mêmes pour les six *Présages* d'Éveil. Aucun n'est étalonné carte par carte.
- **`B4_EXPERT` regarde un tour devant lui.** Bâtir un Gardien, s'y mettre sous protection, sortir, parer : ce plan en plusieurs tours lui échappe en grande partie (`docs/JOURNAL_DES_BOTS.md`, essai 15). Son usage de la règle, dans les tableaux d'usages, dit autant son horizon que la règle. `B6_ROLLOUT` déroule la partie entière ; il tire ses poses de protection d'une famille de coups aux poids non réglés pour elle.
- `B3_ATTENTIF` a été réglé sans incitation à bâtir : sur les graines d'exploration, bâtir un Gardien de plus par partie lui coûte environ un point et demi d'Arbres sauvés.
- Aucun bot ne garde un protégé en réserve pour une attaque précise : il sort dès qu'il sait tenir une Parade.
- Les recettes de contrôle se partagent les emplacements par une convention de tour pair ou impair ; une table réelle ferait autrement.
- La variante « sans le cran de la Jumelle » n'est mesurée que dans une configuration.

## 9. Hypothèses prises sans interrompre l'auteur

Elles sont consignées dans `docs/JOURNAL_DECISIONS_REMANIEMENT.md`, section 6.2, et attendent sa lecture : le marqueur qui ne bouge qu'au Ménage (H8.1), deux Combats le même tour (H8.2), les règles de sortie (H8.3 à H8.5), le Duel (H8.6), les Gardiens partis au sac ou retournés « À construire » (H8.7), les Seuils du compteur (H9.1) et la portée de la variante sans la Jumelle (H11.1).
