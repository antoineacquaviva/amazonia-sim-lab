# Lire la campagne du 24 décembre 2026 (commit `9ece71d`)

Note pour l'IA qui analyse cette campagne. Elle ne contient que des faits vérifiés dans les fichiers et dans le code : aucune interprétation du jeu, aucune piste de règle.

> **Depuis la fin de l'analyse (24 décembre 2026).** Les deux défauts d'instruments de la section 5 sont corrigés. Aucun chiffre de cette note n'a changé. Mais la correction change l'empreinte de l'outil : sur le code corrigé, 508 des 517 mesures du pré-tir s'affichent « à rejouer » (raison : outil modifié) ; les 102 de la campagne, le banc et l'épreuve restent « à jour ». Les sections 1 et 5 décrivent l'état au moment de l'analyse.

## 1. État de l'import

- **Ce qui a été joué.** Le pré-tir complet (`full`), sur la machine virtuelle, sous PyPy 3.11.17, 8 processus, sur le commit `9ece71d` de `main`. Douze étapes, aucun échec : la campagne d'origine (66 754 parties) et onze mesures du labo.
- **Vérifié.** Le fichier de campagne respecte le plan complet (contrôle de `scripts/valider_pretir.py`). L'empreinte du moteur et des bots inscrite dans les fichiers est celle du commit `9ece71d`. Le moteur, les bots et les instruments de `main` et de cette branche sont identiques à ceux de ce commit.
- **Les fichiers**, arrivés dans `main` par le commit `f33ab7b` :

| Fichier | Contenu |
| --- | --- |
| `data/digests/pre_tir/campagne_9ece71d_full.json` | La campagne d'origine |
| `data/digests/digest_v1_0_rc5_pre_v1_full.json` | Le même fichier, à l'octet près : ne pas le compter deux fois |
| `data/digests/pre_tir/pre_tir_9ece71d_full.json` | Les onze mesures du labo ; son étape `campagne` ne fait que renvoyer au fichier de campagne |
| `data/digests/pre_tir/pre_tir_9ece71d_full.md` | Le constat texte de chaque étape, écrit par les instruments (1 324 lignes) |

- **Au registre** (branche `registre`), deux sources, 619 fiches, toutes « à jour » :

| Source | Fiches | Détail |
| --- | --- | --- |
| `campagne-full-9ece71d` | 102 | 17 sondes, 60 portraits de tuiles (30 tuiles, deux bots), 15 interactions de frontière, 10 barreaux de l'échelle des bots |
| `pre-tir-full-9ece71d` | 517 | `causes` 252, `examen` 60, `comparer` 42, `usages` 42, `chance` 32, `apport` 28, `enjeux` 28, `synergies` 24, `banc` 6, `epreuve` 3 |

- **Contrôle des fiches.** Les 102 fiches de la campagne ont été comparées une à une au fichier complet : valeur, marge, nombre de paires, unité et bot sont identiques. Pour les 517 fiches du pré-tir, la valeur et sa marge sont celles d'une estimation du fichier complet ; 256 se retrouvent aussi dans le constat texte des instruments.
- **Répétitions.** Sur les 252 fiches `causes`, 108 recopient à l'identique le bras « jeu de base », une fois par réglage. `consulter` ne les compte qu'une fois.
- **Le reste du registre.** 1 720 fiches sont « à rejouer » : elles datent d'avant la fusion, avec d'autres bots et d'autres versions des instruments. Même jeu, mais elles ne se citent pas comme des chiffres actuels.
- **Les sondes n'ont pas de bot dans leur fiche.** Elles sont jouées par `B3_ATTENTIF`, ou par une variante de ce bot propre à la sonde. Deux exceptions : celles dont le nom contient `B4` sont jouées par `B4_EXPERT`, et `P2_SPRINTEUR_BOTH` compare le profil `STYLE_SPRINTEUR` à `B3_ATTENTIF` (`campaigns/runner_s5.py`, lignes 1000 à 1033).

## 2. Où trouver quoi

| Besoin | Fichier |
| --- | --- |
| Les règles que joue réellement le moteur, ses écarts avec le livret et les 17 décisions de l'auteur | `docs/REGLES_RC5_MOTEUR.md` |
| Le livret et le contrat scellés (à ne jamais modifier) | `docs/sources_v9/` |
| Le texte et les propriétés des 30 tuiles, les 15 frontières | `contracts/tiles_v1_0_rc1.json` |
| Le sens et l'unité de chaque rubrique des fichiers de résultats | `docs/LECTURE_DES_RESULTATS.md` |
| Ce que les bots ne savent pas faire, avec les chiffres | `docs/ANGLES_MORTS_DES_BOTS.md` |
| Les questions que l'on sait poser et leur commande ; ce que le simulateur ne mesure pas | `docs/CATALOGUE_DES_QUESTIONS.md` |
| La marche à suivre et le modèle de réponse | `docs/GUIDE_METHODOLOGIQUE.md` |
| La définition de chaque profil de bot | `bots/panel.py` |

## 3. Les bots et les difficultés

**Deux mesures différentes du niveau des bots.** Le banc donne le score officiel (fin de partie réelle). L'échelle de la campagne donne le score au Tour 7 (partie poursuivie jusqu'au bout). Les deux ne classent pas les bots du haut de la même façon.

Banc commun, étape `banc` du pré-tir : 394 parties par bot (les 197 tables, une fois par difficulté), score officiel.

| Bot | Score en arbres | Score en % de forêt |
| --- | --- | --- |
| `B0_UNIFORME` | 17,95 [17,34 ; 18,57] | 33,2 |
| `B1_DEBUTANT` | 20,34 [19,69 ; 20,99] | 37,6 |
| `B2_FAMILIAL` | 21,97 [21,25 ; 22,69] | 40,8 |
| `B3_ATTENTIF` | 35,37 [34,46 ; 36,27] | 66,0 |
| `B5_QUASI_OPTIMAL` | 35,78 [34,77 ; 36,79] | 66,7 |
| `B4_EXPERT` | 35,79 [34,77 ; 36,82] | 66,8 |

Les intervalles des trois derniers se recouvrent.

Échelle de la campagne, section `echelle_bots_et_equipes_mixtes` : 96 parties par profil sur huit strates (3 à 6 joueurs, deux difficultés), score au Tour 7 en % de forêt, du plus bas au plus haut. Les écarts appariés entre barreaux voisins, avec leur marge, sont au registre (`consulter échelle` ou le nom d'un bot).

| Profil | Score au Tour 7 | Fins anticipées |
| --- | --- | --- |
| `B0_FORET_SANS_DEFENSE` (borne basse : la forêt n'est pas défendue) | 15,40 | 0,0 % |
| `B0_UNIFORME` | 33,33 | 0,0 % |
| `STYLE_EGOISTE` | 34,54 | 2,1 % |
| `B1_DEBUTANT` | 37,64 | 0,0 % |
| `B2_FAMILIAL` | 40,49 | 2,1 % |
| `STYLE_REMPART` | 41,42 | 0,0 % |
| `LEADER` (un siège `B4_EXPERT` parmi des `B1_DEBUTANT`) | 42,21 | 4,2 % |
| `B3_PRUDENT` | 48,80 | 4,2 % |
| `STYLE_SACRIFICATEUR` | 50,68 | 7,3 % |
| `STYLE_SPRINTEUR` | 55,32 | 17,7 % |
| `B4_SANS_APPARIEMENT` | 58,26 | 29,2 % |
| `WEAK_LINK` (un siège `B1_DEBUTANT` parmi des `B4_EXPERT`) | 58,45 | 28,1 % |
| `B4_EXPERT` | 60,80 | 49,0 % |
| `CROSS_PLAY` (`B4_EXPERT` et `B3_ATTENTIF` à la même table) | 61,08 | 39,6 % |
| `STYLE_ETOUFFEUR` | 61,32 | 26,0 % |
| `STYLE_JARDINIER` | 62,08 | 18,8 % |
| `B5_QUASI_OPTIMAL` | 62,56 | 51,0 % |
| `B3_ATTENTIF` | 62,78 | 22,9 % |
| `STYLE_SABOTEUR` | 63,29 | 16,7 % |
| `B3_SANS_APPARIEMENT` | 63,37 | 24,0 % |
| `STYLE_CONTROLEUR` | 63,56 | 24,0 % |
| `H1_PARAVENTS_OUVERTS` (borne haute : paravents ouverts) | 66,63 | 37,5 % |

Les deux bots de référence ont aussi un bilan sur beaucoup plus de parties, section `baseline_double_horizon` :

| Bot | Parties | Score au Tour 7, % de forêt | Fins anticipées |
| --- | --- | --- | --- |
| `B3_ATTENTIF` | 4 728 | 63,95 [63,61 ; 64,29] | 24,0 % |
| `B4_EXPERT` | 788 | 61,47 [60,58 ; 62,35] | 44,3 % |

**Difficultés couvertes.** Les deux du moteur, `NORMAL` et `DIFFICILE`, aux quatre tailles de table (3, 4, 5 et 6 joueurs). Attention aux noms : le `NORMAL` du moteur a les positions du niveau « Découverte » du livret, son `DIFFICILE` celles du « Normal » du livret (`docs/REGLES_RC5_MOTEUR.md`, section 1).

- Campagne : le bilan de référence, l'équité et l'échelle des bots couvrent les deux difficultés.
- Campagne : les portraits de tuiles et les frontières sont joués en `NORMAL` seulement, au score du Tour 7.
- Campagne : les sondes sont jouées en `NORMAL`, sauf celles dont le nom contient `DIFFICILE`.
- Pré-tir : `comparer`, `chance`, `apport`, `enjeux`, `causes` et `usages` inscrivent leurs difficultés dans leur résultat et mêlent les deux. Le banc joue chaque table une fois par difficulté. `examen`, `synergies` et `epreuve` n'inscrivent pas la difficulté dans leur résultat.

## 4. Convertir un score

Chaque joueur a un rayon de 11 arbres (parcelles gravées 1, 1, 2, 3, 4).

| Joueurs | Arbres au départ | Un point de forêt (1 % des arbres du départ) |
| --- | --- | --- |
| 3 | 33 | 0,33 arbre |
| 4 | 44 | 0,44 arbre |
| 5 | 55 | 0,55 arbre |
| 6 | 66 | 0,66 arbre |

Score en % de forêt = score en arbres ÷ arbres au départ × 100, à taille de table fixée.

Quand un chiffre mêle les tailles de table, tout dépend de leur poids :

| Source | Poids | Arbres au départ en moyenne |
| --- | --- | --- |
| Labo (`comparer`, `chance`, `usages`…) | Les quatre tailles à parts égales | 49,5 |
| Banc commun | Chacune des 197 tables à part égale (20 à 3 joueurs, 45 à 4, 72 à 5, 60 à 6) | 53,6 |
| Campagne | Chaque couple (taille, difficulté) à part égale ; chiffres donnés directement en % de forêt | 49,5 |

La campagne parle en points de forêt, le labo en arbres. Les barreaux de l'échelle de la campagne sont donnés dans les deux unités (`delta_pt` et `delta_arbres`).

## 5. Les deux défauts d'instruments connus

Pendant l'analyse, ils n'étaient pas corrigés : le moteur, les bots et les instruments étaient gelés. Ils le sont depuis (encadré en tête).

| | Défaut 1 : étiquette de `comparer` | Défaut 2 : arrêt de `chance` |
| --- | --- | --- |
| Ce qui se passe | Quand les deux bras nomment le même bot (`--reference-bot X --variante-bot X`), la cellule est étiquetée du bot de `--bots` (`B4_EXPERT` par défaut) alors que les parties sont jouées par X | Sur un petit plan qui garde les quatre tailles de table (16 ou 32 tables), la commande s'arrête sur une erreur en calculant la présence des Peuples |
| Rubriques touchées | `cellules[].bot` d'un résultat de `comparer`, et le bot de sa fiche au registre | `entre_tables.presence_d_un_peuple_pct` ; aucun résultat n'est écrit |
| Sens de l'erreur | Les chiffres sont ceux du bot X ; seul le nom est faux | Aucun chiffre faux : pas de chiffre du tout |
| Dans cette campagne | Aucune rubrique touchée. Les 42 comparaisons du pré-tir ont été vérifiées : 2 comparent deux bots différents, 40 ne nomment aucun bot sur leurs bras | Aucune rubrique touchée. L'étape `chance` a joué son plan complet (160 tables) et rend la présence des six Peuples |
| Chiffre utilisable ? | Oui, partout dans ces fichiers | Oui, partout dans ces fichiers |
| Pour une nouvelle mesure | Ne pas nommer le même bot sur les deux bras : passer par `--bots X` | Garder le plan par défaut, ou limiter un petit plan à `--joueurs 3,4` |

## 6. Commandes pour démarrer

```bash
uv sync

# Ce que le registre sait d'un sujet. L'état vient avant le chiffre ; les mesures à jour d'abord.
uv run python scripts/labo.py consulter Tambour
uv run python scripts/labo.py consulter "#21" B4_EXPERT
uv run python scripts/labo.py consulter --fiche campagne-full-9ece71d/058

# Un détail d'un fichier complet, avec son unité, sa marge et son sens
uv run python scripts/labo.py consulter --detail campagne-full-9ece71d portraits "#21"
uv run python scripts/labo.py consulter --detail pre-tir-full-9ece71d entre_niveaux ecart_arbres

# Les questions que l'on sait poser ; le contrôle des bots sur le banc de la campagne
uv run python scripts/labo.py catalogue
uv run python scripts/labo.py controle
```

- Le constat texte complet se lit par étape dans `data/digests/pre_tir/pre_tir_9ece71d_full.md`. Les fichiers JSON ne se lisent pas en entier : `consulter --detail` y cherche.
- `consulter`, `catalogue`, `controle` et les mesures locales (180 secondes au plus) n'écrivent rien dans le dépôt.
- `approfondir` lance un tir sur GitHub : il crée une branche `tir/NOM` et verse ses mesures au registre. Le registre ne reçoit que des mesures, jamais une conclusion.
- Sur un angle mort des bots, `consulter` et `catalogue` le rappellent avant tout chiffre.
