# Pré-tir « clairiere », taille full

Commit 0abc606, 396044c, e0b3bbe, fc7bbfe, code 5f8547ce852f7adc, PyPy 3.11.17, 4 processus, 11624.0 s de jeu.

Chaque fiche est le constat d'une mesure du labo. Les écarts sont en arbres au score officiel, avec leur intervalle à 95 %. Mode d'emploi et limites de chaque mesure : `docs/METHODE_LABO.md`.

Rapport réuni à partir de 4 tirs joués en même temps, par le même code de mesure.

## Campagne d'origine

Durée : 1240.1 s.

```text
Campagne d'origine (full) : 66754 parties, 1240.0 s. Rapport complet : data/digests/digest_v1_0_rc5_pre_v1_full.json
```

## Banc commun aux branches

Durée : 793.5 s.

```text
Banc commun « fc7bbfe », taille complet
Parties témoins : moteur 0 différente(s) sur 591 (même jeu) ; bots 0 différente(s) sur 58
niveau | score officiel en arbres [IC95] | % de forêt | fins anticipées % | tuiles bâties | parties/s/cœur
B0_UNIFORME | 17.97 [17.35 ; 18.58] | 33.3 | 0.8 | 0.62 | 153.06
B1_DEBUTANT | 20.34 [19.69 ; 20.99] | 37.6 | 0.0 | 0.0 | 76.82
B2_FAMILIAL | 21.97 [21.25 ; 22.69] | 40.8 | 1.0 | 1.23 | 32.68
B3_ATTENTIF | 35.77 [34.85 ; 36.70] | 66.7 | 23.6 | 7.34 | 18.34
B4_EXPERT | 35.76 [34.74 ; 36.77] | 66.7 | 42.6 | 5.11 | 3.01
B5_QUASI_OPTIMAL | 35.69 [34.68 ; 36.71] | 66.5 | 40.4 | 4.88 | 1.88
Épreuve de la première pose : 892 cas sur 800 positions, suite jouée par B3_ATTENTIF
  regret de B0_UNIFORME : entre +0.18 [+0.15 ; +0.22] et +0.36 arbre par pose (plancher et plafond)
  regret de B3_ATTENTIF : entre +0.16 [+0.12 ; +0.19] et +0.34 arbre par pose (plancher et plafond)
  regret de B4_EXPERT : entre +0.10 [+0.07 ; +0.13] et +0.28 arbre par pose (plancher et plafond)
  cas retenus : 892 sur 2687 sièges à étudier (3 joueurs 247 sur 343, 4 joueurs 282 sur 640, 5 joueurs 208 sur 732, 6 joueurs 155 sur 972)
Traçabilité : commit fc7bbfe, code 34ede3216886c8c1, PyPy 3.11.17, 793.5 s
```

## État des lieux des 30 tuiles

Durée : 1372.3 s.

```text
Valeur = jeu normal - même jeu avec le pouvoir de la tuile éteint, en arbres (384 paires visées par tuile)
tuile | bot | bâtie % | tour | déclench. | parties changées % | valeur [IC95] | diagnostic
#01 Le Caïman noir | B3_ATTENTIF | 44.0 | 4.7 | 0.33 | 31.0 | +0.06 [-0.0 ; +0.1] | SANS_EFFET_NET
#02 Le Jaguar | B3_ATTENTIF | 99.0 | 2.0 | 1.2 | 99.0 | +0.61 [+0.2 ; +1.0] | POUVOIR_UTILE
#03 L'Atèle | B3_ATTENTIF | 30.5 | 4.8 | 0.38 | 22.7 | -0.05 [-0.1 ; +0.0] | SANS_EFFET_NET
#04 La Harpie féroce | B3_ATTENTIF | 94.8 | 2.4 | 2.33 | 94.8 | +1.78 [+1.3 ; +2.2] | POUVOIR_UTILE
#05 Le Toucan toco | B3_ATTENTIF | 28.4 | 5.0 | 0.37 | 18.2 | +0.06 [-0.0 ; +0.1] | SANS_EFFET_NET
#06 L'Iguane vert | B3_ATTENTIF | 97.7 | 2.6 | 5.05 | 97.7 | +0.86 [+0.5 ; +1.2] | POUVOIR_UTILE
#07 Le Tapir | B3_ATTENTIF | 91.7 | 3.2 | 0.0 | 88.3 | -0.45 [-0.7 ; -0.2] | SANS_EFFET_NET
#08 Le Boto | B3_ATTENTIF | 87.2 | 3.4 | 0.78 | 87.0 | +0.68 [+0.4 ; +1.0] | POUVOIR_UTILE
#09 L'Anaconda vert | B3_ATTENTIF | 90.6 | 3.6 | 0.95 | 90.4 | +0.11 [-0.2 ; +0.4] | SANS_EFFET_NET
#10 La Matamata | B3_ATTENTIF | 86.5 | 3.7 | 0.94 | 85.9 | +0.01 [-0.2 ; +0.2] | SANS_EFFET_NET
#11 L'Ara rouge | B3_ATTENTIF | 85.9 | 4.3 | 2.39 | 82.6 | +0.04 [-0.1 ; +0.2] | SANS_EFFET_NET
#12 L'Ibijau | B3_ATTENTIF | 77.9 | 4.4 | 1.36 | 75.8 | -0.13 [-0.3 ; +0.1] | SANS_EFFET_NET
#13 Le Tamanoir | B3_ATTENTIF | 52.3 | 5.4 | 2.38 | 49.7 | +0.10 [-0.0 ; +0.2] | SANS_EFFET_NET
#14 Le Téju | B3_ATTENTIF | 53.6 | 5.2 | 2.15 | 50.5 | -0.07 [-0.2 ; +0.0] | SANS_EFFET_NET
#15 Le Colibri | B3_ATTENTIF | 36.5 | 5.5 | 0.96 | 33.6 | -0.18 [-0.3 ; -0.1] | SANS_EFFET_NET
#16 La Termitière-Cathédrale | B3_ATTENTIF | 100.0 | 1.0 | 0.95 | 99.7 | -1.14 [-1.6 ; -0.7] | POUVOIR_NUISIBLE
#17 Le Bivouac des Légionnaires | B3_ATTENTIF | 100.0 | 1.2 | 1.75 | 100.0 | +1.28 [+0.8 ; +1.7] | POUVOIR_UTILE
#18 Le Guêpier des Hautes Cimes | B3_ATTENTIF | 99.7 | 1.4 | 0.47 | 99.7 | -0.31 [-0.7 ; +0.1] | SANS_EFFET_NET
#19 La Ruche des Mélipones | B3_ATTENTIF | 99.2 | 1.9 | 0.11 | 98.2 | -0.62 [-1.0 ; -0.2] | POUVOIR_NUISIBLE
#20 Les Jardins des Coupe-Feuilles | B3_ATTENTIF | 95.8 | 1.9 | 1.27 | 94.5 | +0.72 [+0.3 ; +1.1] | POUVOIR_UTILE
#21 Le Rêve de la Guerrière | B3_ATTENTIF | 100.0 | 1.0 | 1.9 | 100.0 | +0.65 [+0.1 ; +1.2] | POUVOIR_UTILE
#22 Le Rêve de l'Activiste | B3_ATTENTIF | 99.2 | 1.5 | 2.97 | 99.0 | +1.51 [+1.1 ; +1.9] | POUVOIR_UTILE
#23 Le Rêve de la Cheffe | B3_ATTENTIF | 96.6 | 2.1 | 2.43 | 93.2 | +1.98 [+1.6 ; +2.4] | POUVOIR_UTILE
#24 Le Rêve du Chamane | B3_ATTENTIF | 98.4 | 2.5 | 0.3 | 96.4 | +0.16 [-0.1 ; +0.5] | SANS_EFFET_NET
#25 Le Rêve de la Petite Fille | B3_ATTENTIF | 94.8 | 2.8 | 0.97 | 94.5 | +0.82 [+0.5 ; +1.1] | POUVOIR_UTILE
#26 L'Esprit aux Pas Inversés | B3_ATTENTIF | 71.4 | 4.2 | 1.16 | 69.3 | -0.15 [-0.3 ; -0.0] | SANS_EFFET_NET
#27 La Mère des Eaux Noires | B3_ATTENTIF | 71.9 | 4.3 | 0.59 | 67.7 | +0.13 [-0.1 ; +0.3] | SANS_EFFET_NET
#28 Le Siffleur des Brumes | B3_ATTENTIF | 64.8 | 4.2 | 1.17 | 53.6 | +0.05 [-0.1 ; +0.2] | SANS_EFFET_NET
#29 L'Aïeule d'Écorce | B3_ATTENTIF | 83.6 | 3.9 | 1.0 | 83.6 | +0.31 [+0.1 ; +0.5] | SANS_EFFET_NET
#30 Le Tisseur de Lucioles | B3_ATTENTIF | 51.8 | 4.7 | 1.98 | 51.0 | +0.04 [-0.1 ; +0.2] | SANS_EFFET_NET
#01 Le Caïman noir | B4_EXPERT | 74.5 | 3.6 | 0.5 | 80.7 | -0.41 [-0.7 ; -0.1] | SANS_EFFET_NET
#02 Le Jaguar | B4_EXPERT | 60.4 | 3.8 | 0.05 | 62.8 | -0.10 [-0.3 ; +0.1] | SANS_EFFET_NET
#03 L'Atèle | B4_EXPERT | 55.7 | 3.6 | 0.39 | 62.0 | +0.18 [-0.1 ; +0.5] | SANS_EFFET_NET
#04 La Harpie féroce | B4_EXPERT | 35.2 | 4.4 | 0.46 | 39.6 | +0.27 [+0.1 ; +0.5] | SANS_EFFET_NET
#05 Le Toucan toco | B4_EXPERT | 50.8 | 4.1 | 0.18 | 55.7 | -0.22 [-0.5 ; +0.1] | SANS_EFFET_NET
#06 L'Iguane vert | B4_EXPERT | 53.1 | 3.0 | 1.39 | 61.2 | +0.09 [-0.2 ; +0.4] | SANS_EFFET_NET
#07 Le Tapir | B4_EXPERT | 52.9 | 4.2 | 0.0 | 60.7 | -0.28 [-0.5 ; -0.1] | SANS_EFFET_NET
#08 Le Boto | B4_EXPERT | 28.6 | 4.3 | 0.05 | 34.4 | -0.15 [-0.4 ; +0.1] | SANS_EFFET_NET
#09 L'Anaconda vert | B4_EXPERT | 39.3 | 3.9 | 0.64 | 52.6 | +0.10 [-0.2 ; +0.3] | SANS_EFFET_NET
#10 La Matamata | B4_EXPERT | 35.7 | 4.2 | 0.31 | 41.1 | +0.08 [-0.1 ; +0.3] | SANS_EFFET_NET
#11 L'Ara rouge | B4_EXPERT | 52.1 | 4.4 | 0.46 | 53.9 | -0.16 [-0.4 ; +0.1] | SANS_EFFET_NET
#12 L'Ibijau | B4_EXPERT | 21.6 | 4.3 | 0.43 | 28.9 | -0.11 [-0.3 ; +0.1] | RAREMENT_BATIE
#13 Le Tamanoir | B4_EXPERT | 10.2 | 4.9 | 0.62 | 16.7 | +0.02 [-0.0 ; +0.1] | RAREMENT_BATIE
#14 Le Téju | B4_EXPERT | 18.2 | 4.8 | 0.8 | 28.1 | -0.04 [-0.2 ; +0.1] | RAREMENT_BATIE
#15 Le Colibri | B4_EXPERT | 9.4 | 4.7 | 0.56 | 14.8 | +0.03 [-0.1 ; +0.1] | RAREMENT_BATIE
#16 La Termitière-Cathédrale | B4_EXPERT | 90.4 | 1.9 | 0.24 | 92.2 | -0.21 [-0.8 ; +0.3] | SANS_EFFET_NET
#17 Le Bivouac des Légionnaires | B4_EXPERT | 95.3 | 1.9 | 0.24 | 95.1 | +0.15 [-0.4 ; +0.7] | SANS_EFFET_NET
#18 Le Guêpier des Hautes Cimes | B4_EXPERT | 92.2 | 2.1 | 0.07 | 88.8 | -0.19 [-0.8 ; +0.4] | SANS_EFFET_NET
#19 La Ruche des Mélipones | B4_EXPERT | 80.7 | 2.9 | 0.03 | 84.9 | -1.00 [-1.5 ; -0.5] | POUVOIR_NUISIBLE
#20 Les Jardins des Coupe-Feuilles | B4_EXPERT | 78.6 | 2.8 | 0.4 | 81.0 | +0.05 [-0.4 ; +0.5] | SANS_EFFET_NET
#21 Le Rêve de la Guerrière | B4_EXPERT | 97.4 | 1.2 | 1.79 | 97.1 | +2.35 [+1.7 ; +3.0] | POUVOIR_UTILE
#22 Le Rêve de l'Activiste | B4_EXPERT | 93.5 | 1.4 | 2.73 | 95.6 | +1.52 [+0.9 ; +2.1] | POUVOIR_UTILE
#23 Le Rêve de la Cheffe | B4_EXPERT | 85.9 | 1.9 | 2.38 | 89.3 | +2.26 [+1.7 ; +2.8] | POUVOIR_UTILE
#24 Le Rêve du Chamane | B4_EXPERT | 73.2 | 3.2 | 0.35 | 77.9 | +0.16 [-0.2 ; +0.6] | SANS_EFFET_NET
#25 Le Rêve de la Petite Fille | B4_EXPERT | 93.8 | 2.6 | 0.94 | 95.6 | +1.04 [+0.5 ; +1.5] | POUVOIR_UTILE
#26 L'Esprit aux Pas Inversés | B4_EXPERT | 57.6 | 1.9 | 1.34 | 59.9 | +0.54 [+0.1 ; +1.0] | SANS_EFFET_NET
#27 La Mère des Eaux Noires | B4_EXPERT | 70.3 | 1.8 | 0.57 | 74.5 | +1.46 [+1.0 ; +1.9] | POUVOIR_UTILE
#28 Le Siffleur des Brumes | B4_EXPERT | 69.0 | 2.0 | 1.07 | 72.1 | +1.50 [+1.0 ; +2.0] | POUVOIR_UTILE
#29 L'Aïeule d'Écorce | B4_EXPERT | 89.3 | 2.7 | 1.0 | 91.1 | +0.74 [+0.3 ; +1.1] | POUVOIR_UTILE
#30 Le Tisseur de Lucioles | B4_EXPERT | 31.2 | 3.7 | 2.62 | 44.5 | +0.45 [+0.1 ; +0.8] | SANS_EFFET_NET
Bilan B3_ATTENTIF : POUVOIR_NUISIBLE 2, POUVOIR_UTILE 10, SANS_EFFET_NET 18
Bilan B4_EXPERT : POUVOIR_NUISIBLE 1, POUVOIR_UTILE 7, RAREMENT_BATIE 4, SANS_EFFET_NET 18
Traçabilité : commit fc7bbfe, PyPy 3.11.17, 46080 parties, 1372.3 s
```

## Avec et sans la convention d'appariement

Durée : 257.4 s.

```text
Question : Que rapporte la convention d'appariement des bots ?
Référence : {"bot": "B3_ATTENTIF"}
Variante  : {"bot": "B3_SANS_APPARIEMENT"}
Écart = variante - référence, en arbres au score officiel (seuil d'intérêt : 1.0 arbre)
- B3_ATTENTIF -> B3_SANS_APPARIEMENT / fin anticipée avec bonus : -0.16 arbre(s), IC95 [-0.37 ; +0.04], réf. 32.62 | fins anticipées 23.7 % (-1.0) | 384 paires, 21.6 s | NEGLIGEABLE (PRECISION_ATTEINTE) | Éveil 0.0 -> 0.0 %, Sommeil 23.7 -> 22.66 %, les deux 0.0 -> 0.0 %
Robustesse : A_CONFIRMER (1 cellule(s), heuristique)
Traçabilité : commit e0b3bbe, PyPy 3.11.17, 768 parties, 21.7 s
Question : Que rapporte la convention d'appariement des bots ?
Référence : {"bot": "B4_EXPERT"}
Variante  : {"bot": "B4_SANS_APPARIEMENT"}
Écart = variante - référence, en arbres au score officiel (seuil d'intérêt : 1.0 arbre)
- B4_EXPERT -> B4_SANS_APPARIEMENT / fin anticipée avec bonus : -2.85 arbre(s), IC95 [-3.16 ; -2.55], réf. 33.05 | fins anticipées 46.09 % (-20.4) | 1536 paires, 235.6 s | EFFET_NEGATIF (PLAFOND_DE_PAIRES) | Éveil 9.96 -> 1.37 %, Sommeil 35.42 -> 24.09 %, les deux 0.72 -> 0.26 %
Robustesse : A_CONFIRMER (1 cellule(s), recherche)
Traçabilité : commit e0b3bbe, PyPy 3.11.17, 3072 parties, 235.7 s
```

## Réglages du jeu, un par un

Durée : 3006.8 s.

```text
— Niveau difficile plutôt que normal —
Question : Niveau difficile plutôt que normal
Référence : {"difficulty": "NORMAL"}
Variante  : {"difficulty": "DIFFICILE"}
Écart = variante - référence, en arbres au score officiel (seuil d'intérêt : 1.0 arbre)
- B3_ATTENTIF / fin anticipée avec bonus : -4.42 arbre(s), IC95 [-4.67 ; -4.16], réf. 35.33 | fins anticipées 25.33 % (+1.4) | 1536 paires, 53.2 s | EFFET_NEGATIF (PLAFOND_DE_PAIRES) | Éveil 0.78 -> 0.39 %, Sommeil 24.35 -> 26.24 %, les deux 0.2 -> 0.13 %
Robustesse : A_CONFIRMER (1 cellule(s), heuristique)
Traçabilité : commit e0b3bbe, PyPy 3.11.17, 3072 parties, 53.3 s
Question : Niveau difficile plutôt que normal
Référence : {"difficulty": "NORMAL"}
Variante  : {"difficulty": "DIFFICILE"}
Écart = variante - référence, en arbres au score officiel (seuil d'intérêt : 1.0 arbre)
- B4_EXPERT / fin anticipée avec bonus : -5.75 arbre(s), IC95 [-6.45 ; -5.04], réf. 35.79 | fins anticipées 47.14 % (-7.5) | 384 paires, 95.5 s | EFFET_NEGATIF (PLAFOND_DE_PAIRES) | Éveil 10.16 -> 9.64 %, Sommeil 36.2 -> 29.69 %, les deux 0.78 -> 0.26 %
Robustesse : A_CONFIRMER (1 cellule(s), recherche)
Traçabilité : commit e0b3bbe, PyPy 3.11.17, 768 parties, 95.6 s

— Sans l'Infiltration —
Question : Sans l'Infiltration
Référence : {"jeu": "v1.0-rc5 par défaut"}
Variante  : {"forbid_infiltrer": true}
Écart = variante - référence, en arbres au score officiel (seuil d'intérêt : 1.0 arbre)
- B3_ATTENTIF / fin anticipée avec bonus : -1.89 arbre(s), IC95 [-2.20 ; -1.58], réf. 33.04 | fins anticipées 26.43 % (+10.0) | 1536 paires, 60.0 s | EFFET_NEGATIF (PLAFOND_DE_PAIRES) | Éveil 0.46 -> 2.54 %, Sommeil 25.78 -> 33.59 %, les deux 0.2 -> 0.26 %
Robustesse : A_CONFIRMER (1 cellule(s), heuristique)
Traçabilité : commit e0b3bbe, PyPy 3.11.17, 3072 parties, 60.1 s
Question : Sans l'Infiltration
Référence : {"jeu": "v1.0-rc5 par défaut"}
Variante  : {"forbid_infiltrer": true}
Écart = variante - référence, en arbres au score officiel (seuil d'intérêt : 1.0 arbre)
- B4_EXPERT / fin anticipée avec bonus : -2.36 arbre(s), IC95 [-3.12 ; -1.61], réf. 32.89 | fins anticipées 43.23 % (+3.9) | 384 paires, 110.6 s | EFFET_NEGATIF (PLAFOND_DE_PAIRES) | Éveil 9.64 -> 5.21 %, Sommeil 33.07 -> 41.41 %, les deux 0.52 -> 0.52 %
Robustesse : A_CONFIRMER (1 cellule(s), recherche)
Traçabilité : commit e0b3bbe, PyPy 3.11.17, 768 parties, 110.7 s

Cause des défaites : 576 parties par bras, mêmes tables et mêmes tirages
Jeu : v1.0-rc5 par défaut ; variante : forbid_infiltrer=true
B3_ATTENTIF / jeu de base — sur 100 arbres au départ : 58.8 debout, 8.5 repoussés au Décompte, 1.5 restés souches, 15.1 retirés par une Percée, 16.0 retirés par une Coupe rase (score 67.4 % ; fins anticipées 25.2 % ; 6.8 tuiles bâties)
B3_ATTENTIF / jeu de base — sur 100 machines piochées (23.3 par partie) : 11.0 parées, 8.1 piégées, 6.1 altérées, 6.2 étouffées à l'Engagement, 12.6 étouffées par un Rêve, 0.1 étouffées par le Toucan, 0.9 captives de l'Anaconda, 45.0 Percées ordinaires, 9.9 Coupes rases
B3_ATTENTIF / jeu de base — bois retiré, sur 100 arbres au départ : Coupe rase au cœur 13.2, devant Le Patron 2.9, Bulldozer 13.3, Abatteuse 1.8 ; rangs 1 à 5 : 1.5 / 2.8 / 5.7 / 8.0 / 13.2 ; Tours 1 à 7 : 5.9 / 5.4 / 4.9 / 4.4 / 4.0 / 3.8 / 2.9
B3_ATTENTIF / jeu de base — cœurs tombés : 36.2 % des rayons, dont 25 % sans aucune défense, 25 % à un point de défense près, et 62 % sous la Tactique Au loin ; hors du cœur, 79 % des Percées frappent une parcelle sans défense
B3_ATTENTIF / variante — sur 100 arbres au départ : 54.3 debout, 8.7 repoussés au Décompte, 1.4 restés souches, 17.1 retirés par une Percée, 18.4 retirés par une Coupe rase (score 63.0 % ; fins anticipées 31.9 % ; 7.5 tuiles bâties)
B3_ATTENTIF / variante — sur 100 machines piochées (27.5 par partie) : 13.2 parées, 7.6 piégées, 6.0 altérées, 6.0 étouffées à l'Engagement, 14.3 étouffées par un Rêve, 0.1 étouffées par le Toucan, 0.9 captives de l'Anaconda, 42.2 Percées ordinaires, 9.8 Coupes rases
B3_ATTENTIF / variante — bois retiré, sur 100 arbres au départ : Coupe rase au cœur 15.2, devant Le Patron 3.3, Bulldozer 14.7, Abatteuse 2.3 ; rangs 1 à 5 : 1.5 / 2.7 / 6.1 / 10.0 / 15.2 ; Tours 1 à 7 : 5.9 / 7.0 / 6.6 / 5.2 / 4.2 / 3.6 / 3.0
B3_ATTENTIF / variante — cœurs tombés : 41.7 % des rayons, dont 16 % sans aucune défense, 32 % à un point de défense près, et 58 % sous la Tactique Au loin ; hors du cœur, 79 % des Percées frappent une parcelle sans défense
Écarts établis, B3_ATTENTIF / jeu de base -> B3_ATTENTIF / variante (au plus 10% de fausses découvertes) :
- fins anticipées en % : +6.8 [+2.8 ; +10.7]
- cœurs tombés, en % des rayons : +5.5 [+3.6 ; +7.3]
- Infiltrés piochés par partie : -4.9 [-5.1 ; -4.7]
- debout : -4.5 [-5.6 ; -3.4]
- score en % de forêt : -4.3 [-5.3 ; -3.3]
- machines piochées par partie : +4.2 [+3.7 ; +4.7]
- Percées ordinaires : -2.8 [-3.6 ; -2.0]
- retirés par une Coupe rase : +2.4 [+1.6 ; +3.2]
- parées : +2.2 [+1.6 ; +2.8]
- retirés par une Coupe rase au cœur : +2.0 [+1.3 ; +2.7]
- retirés au rang 5 : +2.0 [+1.3 ; +2.7]
- retirés par une Percée : +1.9 [+1.4 ; +2.5]
- retirés au rang 4 : +1.9 [+1.5 ; +2.4]
- étouffées par un Rêve : +1.7 [+1.1 ; +2.3]
- et 15 autres lignes établies, plus petites (JSON complet)
Traçabilité : commit e0b3bbe, PyPy 3.11.17, 1152 parties, 33.1 s

— Machines indifférenciées —
Question : Machines indifférenciées
Référence : {"jeu": "v1.0-rc5 par défaut"}
Variante  : {"undifferentiated_machines_probe": true}
Écart = variante - référence, en arbres au score officiel (seuil d'intérêt : 1.0 arbre)
- B3_ATTENTIF / fin anticipée avec bonus : +1.35 arbre(s), IC95 [+1.11 ; +1.58], réf. 32.83 | fins anticipées 24.61 % (-0.7) | 768 paires, 34.2 s | EFFET_POSITIF (PRECISION_ATTEINTE) | Éveil 0.13 -> 0.78 %, Sommeil 24.48 -> 23.05 %, les deux 0.0 -> 0.13 %
Robustesse : A_CONFIRMER (1 cellule(s), heuristique)
Traçabilité : commit e0b3bbe, PyPy 3.11.17, 1536 parties, 34.2 s
Question : Machines indifférenciées
Référence : {"jeu": "v1.0-rc5 par défaut"}
Variante  : {"undifferentiated_machines_probe": true}
Écart = variante - référence, en arbres au score officiel (seuil d'intérêt : 1.0 arbre)
- B4_EXPERT / fin anticipée avec bonus : +0.95 arbre(s), IC95 [+0.41 ; +1.48], réf. 32.89 | fins anticipées 43.23 % (-2.9) | 384 paires, 96.5 s | EFFET_POSITIF (PLAFOND_DE_PAIRES) | Éveil 9.64 -> 10.94 %, Sommeil 33.07 -> 29.17 %, les deux 0.52 -> 0.26 %
Robustesse : A_CONFIRMER (1 cellule(s), recherche)
Traçabilité : commit e0b3bbe, PyPy 3.11.17, 768 parties, 96.6 s

Cause des défaites : 576 parties par bras, mêmes tables et mêmes tirages
Jeu : v1.0-rc5 par défaut ; variante : undifferentiated_machines_probe=true
B3_ATTENTIF / jeu de base — sur 100 arbres au départ : 58.8 debout, 8.5 repoussés au Décompte, 1.5 restés souches, 15.1 retirés par une Percée, 16.0 retirés par une Coupe rase (score 67.4 % ; fins anticipées 25.2 % ; 6.8 tuiles bâties)
B3_ATTENTIF / jeu de base — sur 100 machines piochées (23.3 par partie) : 11.0 parées, 8.1 piégées, 6.1 altérées, 6.2 étouffées à l'Engagement, 12.6 étouffées par un Rêve, 0.1 étouffées par le Toucan, 0.9 captives de l'Anaconda, 45.0 Percées ordinaires, 9.9 Coupes rases
B3_ATTENTIF / jeu de base — bois retiré, sur 100 arbres au départ : Coupe rase au cœur 13.2, devant Le Patron 2.9, Bulldozer 13.3, Abatteuse 1.8 ; rangs 1 à 5 : 1.5 / 2.8 / 5.7 / 8.0 / 13.2 ; Tours 1 à 7 : 5.9 / 5.4 / 4.9 / 4.4 / 4.0 / 3.8 / 2.9
B3_ATTENTIF / jeu de base — cœurs tombés : 36.2 % des rayons, dont 25 % sans aucune défense, 25 % à un point de défense près, et 62 % sous la Tactique Au loin ; hors du cœur, 79 % des Percées frappent une parcelle sans défense
B3_ATTENTIF / variante — sur 100 arbres au départ : 57.6 debout, 12.7 repoussés au Décompte, 6.1 restés souches, 7.9 retirés par une Percée, 15.7 retirés par une Coupe rase (score 70.3 % ; fins anticipées 23.8 % ; 6.8 tuiles bâties)
B3_ATTENTIF / variante — sur 100 machines piochées (23.4 par partie) : 10.8 parées, 7.9 piégées, 5.9 altérées, 5.8 étouffées à l'Engagement, 12.7 étouffées par un Rêve, 0.1 étouffées par le Toucan, 0.9 captives de l'Anaconda, 46.2 Percées ordinaires, 9.8 Coupes rases
B3_ATTENTIF / variante — bois retiré, sur 100 arbres au départ : Coupe rase au cœur 12.7, devant Le Patron 3.0, Bulldozer 4.0, Abatteuse 3.8 ; rangs 1 à 5 : 0.4 / 1.2 / 3.5 / 5.8 / 12.7 ; Tours 1 à 7 : 2.8 / 4.0 / 3.8 / 3.6 / 3.5 / 3.2 / 2.7
B3_ATTENTIF / variante — cœurs tombés : 35.0 % des rayons, dont 25 % sans aucune défense, 25 % à un point de défense près, et 62 % sous la Tactique Au loin ; hors du cœur, 78 % des Percées frappent une parcelle sans défense
Écarts établis, B3_ATTENTIF / jeu de base -> B3_ATTENTIF / variante (au plus 10% de fausses découvertes) :
- arbres couchés en souches par l'Abatteuse : +11.5 [+10.9 ; +12.0]
- retirés par le Bulldozer : -9.3 [-9.7 ; -8.9]
- retirés par une Percée : -7.3 [-7.6 ; -6.9]
- restés souches : +4.6 [+4.2 ; +5.0]
- repoussés au Décompte : +4.2 [+3.8 ; +4.6]
- retirés au Tour 1 : -3.1 [-3.2 ; -2.9]
- score en % de forêt : +3.0 [+2.4 ; +3.5]
- retirés au rang 3 : -2.2 [-2.4 ; -2.0]
- retirés au rang 4 : -2.2 [-2.5 ; -1.9]
- retirés par l'Abatteuse : +2.0 [+1.8 ; +2.2]
- retirés au rang 2 : -1.6 [-1.7 ; -1.4]
- retirés au Tour 2 : -1.4 [-1.6 ; -1.3]
- debout : -1.2 [-1.7 ; -0.7]
- retirés au rang 1 : -1.2 [-1.3 ; -1.0]
- et 12 autres lignes établies, plus petites (JSON complet)
Traçabilité : commit e0b3bbe, PyPy 3.11.17, 1152 parties, 28.5 s

— 2e vague sans passe de confirmation —
Question : 2e vague sans passe de confirmation
Référence : {"jeu": "v1.0-rc5 par défaut"}
Variante  : {"wave2_confirm_pass": false}
Écart = variante - référence, en arbres au score officiel (seuil d'intérêt : 1.0 arbre)
- B3_ATTENTIF / fin anticipée avec bonus : -1.05 arbre(s), IC95 [-1.26 ; -0.84], réf. 33.04 | fins anticipées 26.43 % (-0.1) | 1536 paires, 47.1 s | EFFET_NEGATIF (PRECISION_ATTEINTE) | Éveil 0.46 -> 0.46 %, Sommeil 25.78 -> 25.72 %, les deux 0.2 -> 0.13 %
Robustesse : A_CONFIRMER (1 cellule(s), heuristique)
Traçabilité : commit e0b3bbe, PyPy 3.11.17, 3072 parties, 47.2 s
Question : 2e vague sans passe de confirmation
Référence : {"jeu": "v1.0-rc5 par défaut"}
Variante  : {"wave2_confirm_pass": false}
Écart = variante - référence, en arbres au score officiel (seuil d'intérêt : 1.0 arbre)
- B4_EXPERT / fin anticipée avec bonus : -2.96 arbre(s), IC95 [-3.55 ; -2.38], réf. 32.89 | fins anticipées 43.23 % (-20.6) | 384 paires, 82.7 s | EFFET_NEGATIF (PLAFOND_DE_PAIRES) | Éveil 9.64 -> 0.78 %, Sommeil 33.07 -> 21.88 %, les deux 0.52 -> 0.0 %
Robustesse : A_CONFIRMER (1 cellule(s), recherche)
Traçabilité : commit e0b3bbe, PyPy 3.11.17, 768 parties, 82.8 s

Cause des défaites : 576 parties par bras, mêmes tables et mêmes tirages
Jeu : v1.0-rc5 par défaut ; variante : wave2_confirm_pass=false
B3_ATTENTIF / jeu de base — sur 100 arbres au départ : 58.8 debout, 8.5 repoussés au Décompte, 1.5 restés souches, 15.1 retirés par une Percée, 16.0 retirés par une Coupe rase (score 67.4 % ; fins anticipées 25.2 % ; 6.8 tuiles bâties)
B3_ATTENTIF / jeu de base — sur 100 machines piochées (23.3 par partie) : 11.0 parées, 8.1 piégées, 6.1 altérées, 6.2 étouffées à l'Engagement, 12.6 étouffées par un Rêve, 0.1 étouffées par le Toucan, 0.9 captives de l'Anaconda, 45.0 Percées ordinaires, 9.9 Coupes rases
B3_ATTENTIF / jeu de base — bois retiré, sur 100 arbres au départ : Coupe rase au cœur 13.2, devant Le Patron 2.9, Bulldozer 13.3, Abatteuse 1.8 ; rangs 1 à 5 : 1.5 / 2.8 / 5.7 / 8.0 / 13.2 ; Tours 1 à 7 : 5.9 / 5.4 / 4.9 / 4.4 / 4.0 / 3.8 / 2.9
B3_ATTENTIF / jeu de base — cœurs tombés : 36.2 % des rayons, dont 25 % sans aucune défense, 25 % à un point de défense près, et 62 % sous la Tactique Au loin ; hors du cœur, 79 % des Percées frappent une parcelle sans défense
B3_ATTENTIF / variante — sur 100 arbres au départ : 57.5 debout, 7.8 repoussés au Décompte, 2.1 restés souches, 15.8 retirés par une Percée, 16.8 retirés par une Coupe rase (score 65.3 % ; fins anticipées 26.6 % ; 5.1 tuiles bâties)
B3_ATTENTIF / variante — sur 100 machines piochées (23.1 par partie) : 11.8 parées, 8.9 piégées, 5.1 altérées, 4.7 étouffées à l'Engagement, 12.1 étouffées par un Rêve, 0.4 captives de l'Anaconda, 46.5 Percées ordinaires, 10.4 Coupes rases
B3_ATTENTIF / variante — bois retiré, sur 100 arbres au départ : Coupe rase au cœur 13.9, devant Le Patron 2.9, Bulldozer 13.9, Abatteuse 1.9 ; rangs 1 à 5 : 1.6 / 2.8 / 5.7 / 8.6 / 13.9 ; Tours 1 à 7 : 5.8 / 5.3 / 5.4 / 4.4 / 4.5 / 4.0 / 3.2
B3_ATTENTIF / variante — cœurs tombés : 38.2 % des rayons, dont 24 % sans aucune défense, 29 % à un point de défense près, et 59 % sous la Tactique Au loin ; hors du cœur, 73 % des Percées frappent une parcelle sans défense
Écarts établis, B3_ATTENTIF / jeu de base -> B3_ATTENTIF / variante (au plus 10% de fausses découvertes) :
- score en % de forêt : -2.0 [-2.7 ; -1.3]
- cœurs tombés, en % des rayons : +2.0 [+0.7 ; +3.3]
- tuiles bâties par partie : -1.7 [-1.8 ; -1.5]
- étouffées à l'Engagement : -1.5 [-1.9 ; -1.1]
- Percées ordinaires : +1.4 [+0.9 ; +2.0]
- debout : -1.3 [-2.1 ; -0.6]
- altérées : -1.0 [-1.3 ; -0.8]
- piégées : +0.9 [+0.6 ; +1.1]
- parées : +0.8 [+0.4 ; +1.2]
- repoussés au Décompte : -0.7 [-1.0 ; -0.4]
- retirés par une Percée : +0.7 [+0.3 ; +1.1]
- retirés par une Coupe rase : +0.7 [+0.2 ; +1.3]
- retirés par une Coupe rase au cœur : +0.7 [+0.2 ; +1.2]
- retirés au rang 5 : +0.7 [+0.2 ; +1.2]
- et 13 autres lignes établies, plus petites (JSON complet)
Traçabilité : commit e0b3bbe, PyPy 3.11.17, 1152 parties, 26.0 s

— Sans fin anticipée —
Question : Sans fin anticipée
Référence : {"jeu": "v1.0-rc5 par défaut"}
Variante  : {"disable_triomphe": true}
Écart = variante - référence, en arbres au score officiel (seuil d'intérêt : 1.0 arbre)
- B3_ATTENTIF / fin anticipée avec bonus : -0.71 arbre(s), IC95 [-0.93 ; -0.48], réf. 32.83 | fins anticipées 24.61 % (-24.6) | 768 paires, 33.4 s | NEGLIGEABLE (PRECISION_ATTEINTE) | Éveil 0.13 -> 0.0 %, Sommeil 24.48 -> 0.0 %, les deux 0.0 -> 0.0 %
Robustesse : A_CONFIRMER (1 cellule(s), heuristique)
Traçabilité : commit e0b3bbe, PyPy 3.11.17, 1536 parties, 33.4 s
Question : Sans fin anticipée
Référence : {"jeu": "v1.0-rc5 par défaut"}
Variante  : {"disable_triomphe": true}
Écart = variante - référence, en arbres au score officiel (seuil d'intérêt : 1.0 arbre)
- B4_EXPERT / fin anticipée avec bonus : -3.02 arbre(s), IC95 [-3.64 ; -2.41], réf. 32.89 | fins anticipées 43.23 % (-43.2) | 384 paires, 93.7 s | EFFET_NEGATIF (PLAFOND_DE_PAIRES) | Éveil 9.64 -> 0.0 %, Sommeil 33.07 -> 0.0 %, les deux 0.52 -> 0.0 %
Robustesse : A_CONFIRMER (1 cellule(s), recherche)
Traçabilité : commit e0b3bbe, PyPy 3.11.17, 768 parties, 93.7 s

Cause des défaites : 576 parties par bras, mêmes tables et mêmes tirages
Jeu : v1.0-rc5 par défaut ; variante : disable_triomphe=true
B3_ATTENTIF / jeu de base — sur 100 arbres au départ : 58.8 debout, 8.5 repoussés au Décompte, 1.5 restés souches, 15.1 retirés par une Percée, 16.0 retirés par une Coupe rase (score 67.4 % ; fins anticipées 25.2 % ; 6.8 tuiles bâties)
B3_ATTENTIF / jeu de base — sur 100 machines piochées (23.3 par partie) : 11.0 parées, 8.1 piégées, 6.1 altérées, 6.2 étouffées à l'Engagement, 12.6 étouffées par un Rêve, 0.1 étouffées par le Toucan, 0.9 captives de l'Anaconda, 45.0 Percées ordinaires, 9.9 Coupes rases
B3_ATTENTIF / jeu de base — bois retiré, sur 100 arbres au départ : Coupe rase au cœur 13.2, devant Le Patron 2.9, Bulldozer 13.3, Abatteuse 1.8 ; rangs 1 à 5 : 1.5 / 2.8 / 5.7 / 8.0 / 13.2 ; Tours 1 à 7 : 5.9 / 5.4 / 4.9 / 4.4 / 4.0 / 3.8 / 2.9
B3_ATTENTIF / jeu de base — cœurs tombés : 36.2 % des rayons, dont 25 % sans aucune défense, 25 % à un point de défense près, et 62 % sous la Tactique Au loin ; hors du cœur, 79 % des Percées frappent une parcelle sans défense
B3_ATTENTIF / variante — sur 100 arbres au départ : 56.8 debout, 9.1 repoussés au Décompte, 1.0 restés souches, 16.4 retirés par une Percée, 16.7 retirés par une Coupe rase (score 65.9 % ; fins anticipées 0.0 % ; 7.2 tuiles bâties)
B3_ATTENTIF / variante — sur 100 machines piochées (25.6 par partie) : 10.5 parées, 7.5 piégées, 6.0 altérées, 7.4 étouffées à l'Engagement, 13.7 étouffées par un Rêve, 0.2 étouffées par le Toucan, 0.9 captives de l'Anaconda, 44.3 Percées ordinaires, 9.4 Coupes rases
B3_ATTENTIF / variante — bois retiré, sur 100 arbres au départ : Coupe rase au cœur 13.6, devant Le Patron 3.0, Bulldozer 14.2, Abatteuse 2.2 ; rangs 1 à 5 : 1.7 / 3.0 / 6.2 / 8.6 / 13.6 ; Tours 1 à 7 : 5.9 / 5.4 / 5.0 / 4.7 / 4.5 / 4.0 / 3.7
B3_ATTENTIF / variante — cœurs tombés : 37.5 % des rayons, dont 24 % sans aucune défense, 29 % à un point de défense près, et 59 % sous la Tactique Au loin ; hors du cœur, 79 % des Percées frappent une parcelle sans défense
Écarts établis, B3_ATTENTIF / jeu de base -> B3_ATTENTIF / variante (au plus 10% de fausses découvertes) :
- fins anticipées en % : -25.2 [-28.7 ; -21.6]
- machines piochées par partie : +2.3 [+1.9 ; +2.7]
- debout : -2.0 [-2.7 ; -1.4]
- score en % de forêt : -1.5 [-2.1 ; -0.9]
- retirés par une Percée : +1.3 [+1.0 ; +1.7]
- cœurs tombés, en % des rayons : +1.3 [+0.3 ; +2.3]
- étouffées à l'Engagement : +1.2 [+0.9 ; +1.5]
- étouffées par un Rêve : +1.1 [+0.7 ; +1.5]
- arbres couchés en souches par l'Abatteuse : +1.0 [+0.7 ; +1.3]
- retirés par le Bulldozer : +0.9 [+0.6 ; +1.2]
- Percées ordinaires : -0.8 [-1.3 ; -0.2]
- retirés au Tour 7 : +0.8 [+0.6 ; +1.1]
- Percées hors du cœur par partie : +0.8 [+0.6 ; +1.0]
- Percées hors du cœur sans aucune défense, par partie : +0.7 [+0.5 ; +0.8]
- et 17 autres lignes établies, plus petites (JSON complet)
Traçabilité : commit e0b3bbe, PyPy 3.11.17, 1152 parties, 30.1 s

— Tactiques sans modificateur de Seuil —
Question : Tactiques sans modificateur de Seuil
Référence : {"jeu": "v1.0-rc5 par défaut"}
Variante  : {"tactiques_params": [["AU_LOIN", 2, 0], ["DEVANT", 1, 0], ["SUR_PLACE", 0, 0]]}
Écart = variante - référence, en arbres au score officiel (seuil d'intérêt : 1.0 arbre)
- B3_ATTENTIF / fin anticipée avec bonus : -0.14 arbre(s), IC95 [-0.37 ; +0.08], réf. 32.83 | fins anticipées 24.61 % (+0.1) | 768 paires, 33.8 s | NEGLIGEABLE (PRECISION_ATTEINTE) | Éveil 0.13 -> 0.78 %, Sommeil 24.48 -> 23.83 %, les deux 0.0 -> 0.13 %
Robustesse : A_CONFIRMER (1 cellule(s), heuristique)
Traçabilité : commit e0b3bbe, PyPy 3.11.17, 1536 parties, 33.8 s
Question : Tactiques sans modificateur de Seuil
Référence : {"jeu": "v1.0-rc5 par défaut"}
Variante  : {"tactiques_params": [["AU_LOIN", 2, 0], ["DEVANT", 1, 0], ["SUR_PLACE", 0, 0]]}
Écart = variante - référence, en arbres au score officiel (seuil d'intérêt : 1.0 arbre)
- B4_EXPERT / fin anticipée avec bonus : +1.05 arbre(s), IC95 [+0.45 ; +1.65], réf. 32.89 | fins anticipées 43.23 % (+5.2) | 384 paires, 95.7 s | EFFET_POSITIF (PLAFOND_DE_PAIRES) | Éveil 9.64 -> 11.46 %, Sommeil 33.07 -> 36.46 %, les deux 0.52 -> 0.52 %
Robustesse : A_CONFIRMER (1 cellule(s), recherche)
Traçabilité : commit e0b3bbe, PyPy 3.11.17, 768 parties, 95.8 s

Cause des défaites : 576 parties par bras, mêmes tables et mêmes tirages
Jeu : v1.0-rc5 par défaut ; variante : tactiques_params=[["AU_LOIN", 2, 0], ["DEVANT", 1, 0], ["SUR_PLACE", 0, 0]]
B3_ATTENTIF / jeu de base — sur 100 arbres au départ : 58.8 debout, 8.5 repoussés au Décompte, 1.5 restés souches, 15.1 retirés par une Percée, 16.0 retirés par une Coupe rase (score 67.4 % ; fins anticipées 25.2 % ; 6.8 tuiles bâties)
B3_ATTENTIF / jeu de base — sur 100 machines piochées (23.3 par partie) : 11.0 parées, 8.1 piégées, 6.1 altérées, 6.2 étouffées à l'Engagement, 12.6 étouffées par un Rêve, 0.1 étouffées par le Toucan, 0.9 captives de l'Anaconda, 45.0 Percées ordinaires, 9.9 Coupes rases
B3_ATTENTIF / jeu de base — bois retiré, sur 100 arbres au départ : Coupe rase au cœur 13.2, devant Le Patron 2.9, Bulldozer 13.3, Abatteuse 1.8 ; rangs 1 à 5 : 1.5 / 2.8 / 5.7 / 8.0 / 13.2 ; Tours 1 à 7 : 5.9 / 5.4 / 4.9 / 4.4 / 4.0 / 3.8 / 2.9
B3_ATTENTIF / jeu de base — cœurs tombés : 36.2 % des rayons, dont 25 % sans aucune défense, 25 % à un point de défense près, et 62 % sous la Tactique Au loin ; hors du cœur, 79 % des Percées frappent une parcelle sans défense
B3_ATTENTIF / variante — sur 100 arbres au départ : 58.4 debout, 8.3 repoussés au Décompte, 1.4 restés souches, 14.9 retirés par une Percée, 17.0 retirés par une Coupe rase (score 66.7 % ; fins anticipées 25.2 % ; 6.9 tuiles bâties)
B3_ATTENTIF / variante — sur 100 machines piochées (23.5 par partie) : 12.4 parées, 8.1 piégées, 6.0 altérées, 6.2 étouffées à l'Engagement, 12.8 étouffées par un Rêve, 0.1 étouffées par le Toucan, 0.9 captives de l'Anaconda, 43.3 Percées ordinaires, 10.2 Coupes rases
B3_ATTENTIF / variante — bois retiré, sur 100 arbres au départ : Coupe rase au cœur 14.1, devant Le Patron 2.9, Bulldozer 13.1, Abatteuse 1.8 ; rangs 1 à 5 : 1.1 / 2.3 / 5.9 / 8.5 / 14.1 ; Tours 1 à 7 : 6.3 / 5.7 / 5.3 / 4.5 / 4.2 / 3.6 / 2.3
B3_ATTENTIF / variante — cœurs tombés : 38.8 % des rayons, dont 22 % sans aucune défense, 11 % à un point de défense près, et 67 % sous la Tactique Au loin ; hors du cœur, 81 % des Percées frappent une parcelle sans défense
Écarts établis, B3_ATTENTIF / jeu de base -> B3_ATTENTIF / variante (au plus 10% de fausses découvertes) :
- cœurs tombés, en % des rayons : +2.6 [+1.4 ; +3.7]
- Percées ordinaires : -1.7 [-2.4 ; -1.1]
- parées : +1.3 [+0.7 ; +2.0]
- retirés par une Coupe rase : +1.0 [+0.5 ; +1.5]
- retirés par une Coupe rase au cœur : +0.9 [+0.5 ; +1.3]
- retirés au rang 5 : +0.9 [+0.5 ; +1.3]
- score en % de forêt : -0.7 [-1.3 ; -0.1]
- retirés au Tour 7 : -0.6 [-0.9 ; -0.4]
- retirés au rang 2 : -0.5 [-0.6 ; -0.4]
- retirés au rang 4 : +0.5 [+0.2 ; +0.8]
- retirés au rang 1 : -0.4 [-0.5 ; -0.3]
- retirés au Tour 1 : +0.4 [+0.2 ; +0.6]
- retirés au Tour 2 : +0.4 [+0.1 ; +0.6]
- retirés au Tour 3 : +0.4 [+0.1 ; +0.6]
- et 4 autres lignes établies, plus petites (JSON complet)
Traçabilité : commit e0b3bbe, PyPy 3.11.17, 1152 parties, 29.0 s

— Tactique Au loin : avance de 1 au lieu de 2 —
Question : Tactique Au loin : avance de 1 au lieu de 2
Référence : {"jeu": "v1.0-rc5 par défaut"}
Variante  : {"tactiques_params": [["AU_LOIN", 1, -1], ["DEVANT", 1, 0], ["SUR_PLACE", 0, 1]]}
Écart = variante - référence, en arbres au score officiel (seuil d'intérêt : 1.0 arbre)
- B3_ATTENTIF / fin anticipée avec bonus : +3.77 arbre(s), IC95 [+3.53 ; +4.01], réf. 33.04 | fins anticipées 26.43 % (-0.2) | 1536 paires, 53.5 s | EFFET_POSITIF (PRECISION_ATTEINTE) | Éveil 0.46 -> 0.78 %, Sommeil 25.78 -> 25.33 %, les deux 0.2 -> 0.13 %
Robustesse : A_CONFIRMER (1 cellule(s), heuristique)
Traçabilité : commit e0b3bbe, PyPy 3.11.17, 3072 parties, 53.6 s
Question : Tactique Au loin : avance de 1 au lieu de 2
Référence : {"jeu": "v1.0-rc5 par défaut"}
Variante  : {"tactiques_params": [["AU_LOIN", 1, -1], ["DEVANT", 1, 0], ["SUR_PLACE", 0, 1]]}
Écart = variante - référence, en arbres au score officiel (seuil d'intérêt : 1.0 arbre)
- B4_EXPERT / fin anticipée avec bonus : +4.10 arbre(s), IC95 [+3.48 ; +4.73], réf. 32.89 | fins anticipées 43.23 % (-1.3) | 384 paires, 94.6 s | EFFET_POSITIF (PLAFOND_DE_PAIRES) | Éveil 9.64 -> 7.81 %, Sommeil 33.07 -> 33.59 %, les deux 0.52 -> 0.52 %
Robustesse : A_CONFIRMER (1 cellule(s), recherche)
Traçabilité : commit e0b3bbe, PyPy 3.11.17, 768 parties, 94.7 s

Cause des défaites : 576 parties par bras, mêmes tables et mêmes tirages
Jeu : v1.0-rc5 par défaut ; variante : tactiques_params=[["AU_LOIN", 1, -1], ["DEVANT", 1, 0], ["SUR_PLACE", 0, 1]]
B3_ATTENTIF / jeu de base — sur 100 arbres au départ : 58.8 debout, 8.5 repoussés au Décompte, 1.5 restés souches, 15.1 retirés par une Percée, 16.0 retirés par une Coupe rase (score 67.4 % ; fins anticipées 25.2 % ; 6.8 tuiles bâties)
B3_ATTENTIF / jeu de base — sur 100 machines piochées (23.3 par partie) : 11.0 parées, 8.1 piégées, 6.1 altérées, 6.2 étouffées à l'Engagement, 12.6 étouffées par un Rêve, 0.1 étouffées par le Toucan, 0.9 captives de l'Anaconda, 45.0 Percées ordinaires, 9.9 Coupes rases
B3_ATTENTIF / jeu de base — bois retiré, sur 100 arbres au départ : Coupe rase au cœur 13.2, devant Le Patron 2.9, Bulldozer 13.3, Abatteuse 1.8 ; rangs 1 à 5 : 1.5 / 2.8 / 5.7 / 8.0 / 13.2 ; Tours 1 à 7 : 5.9 / 5.4 / 4.9 / 4.4 / 4.0 / 3.8 / 2.9
B3_ATTENTIF / jeu de base — cœurs tombés : 36.2 % des rayons, dont 25 % sans aucune défense, 25 % à un point de défense près, et 62 % sous la Tactique Au loin ; hors du cœur, 79 % des Percées frappent une parcelle sans défense
B3_ATTENTIF / variante — sur 100 arbres au départ : 65.8 debout, 8.8 repoussés au Décompte, 1.6 restés souches, 15.2 retirés par une Percée, 8.6 retirés par une Coupe rase (score 74.6 % ; fins anticipées 25.3 % ; 6.9 tuiles bâties)
B3_ATTENTIF / variante — sur 100 machines piochées (23.2 par partie) : 13.8 parées, 8.5 piégées, 6.0 altérées, 6.2 étouffées à l'Engagement, 12.6 étouffées par un Rêve, 0.1 étouffées par le Toucan, 1.0 captives de l'Anaconda, 45.8 Percées ordinaires, 6.0 Coupes rases
B3_ATTENTIF / variante — bois retiré, sur 100 arbres au départ : Coupe rase au cœur 5.8, devant Le Patron 2.8, Bulldozer 13.4, Abatteuse 1.8 ; rangs 1 à 5 : 1.8 / 3.4 / 6.9 / 5.8 / 5.8 ; Tours 1 à 7 : 3.8 / 3.1 / 3.3 / 3.6 / 3.4 / 3.4 / 3.1
B3_ATTENTIF / variante — cœurs tombés : 16.0 % des rayons, dont 29 % sans aucune défense, 14 % à un point de défense près, et 29 % sous la Tactique Au loin ; hors du cœur, 84 % des Percées frappent une parcelle sans défense
Écarts établis, B3_ATTENTIF / jeu de base -> B3_ATTENTIF / variante (au plus 10% de fausses découvertes) :
- cœurs tombés, en % des rayons : -20.2 [-22.0 ; -18.4]
- retirés par une Coupe rase : -7.5 [-8.2 ; -6.7]
- score en % de forêt : +7.3 [+6.4 ; +8.1]
- retirés par une Coupe rase au cœur : -7.3 [-8.0 ; -6.7]
- retirés au rang 5 : -7.3 [-8.0 ; -6.7]
- debout : +7.0 [+6.1 ; +7.9]
- Coupes rases : -4.0 [-4.4 ; -3.6]
- parées : +2.7 [+2.2 ; +3.3]
- retirés au Tour 2 : -2.3 [-2.6 ; -1.9]
- retirés au rang 4 : -2.2 [-2.6 ; -1.7]
- retirés au Tour 1 : -2.1 [-2.4 ; -1.8]
- retirés au Tour 3 : -1.6 [-2.0 ; -1.2]
- retirés au rang 3 : +1.2 [+0.9 ; +1.5]
- Coupes rases au cœur par partie : -0.9 [-1.0 ; -0.8]
- et 11 autres lignes établies, plus petites (JSON complet)
Traçabilité : commit e0b3bbe, PyPy 3.11.17, 1152 parties, 30.1 s

— Barème de Repousse 1, 1, 1 —
Question : Barème de Repousse 1, 1, 1
Référence : {"jeu": "v1.0-rc5 par défaut"}
Variante  : {"repousse_symbols": [1, 1, 1]}
Écart = variante - référence, en arbres au score officiel (seuil d'intérêt : 1.0 arbre)
- B3_ATTENTIF / fin anticipée avec bonus : -0.24 arbre(s), IC95 [-0.43 ; -0.05], réf. 32.85 | fins anticipées 21.88 % (-1.0) | 96 paires, 9.1 s | NEGLIGEABLE (PRECISION_ATTEINTE) | Éveil 0.0 -> 0.0 %, Sommeil 21.88 -> 20.83 %, les deux 0.0 -> 0.0 %
Robustesse : A_CONFIRMER (1 cellule(s), heuristique)
Traçabilité : commit e0b3bbe, PyPy 3.11.17, 192 parties, 9.1 s
Question : Barème de Repousse 1, 1, 1
Référence : {"jeu": "v1.0-rc5 par défaut"}
Variante  : {"repousse_symbols": [1, 1, 1]}
Écart = variante - référence, en arbres au score officiel (seuil d'intérêt : 1.0 arbre)
- B4_EXPERT / fin anticipée avec bonus : +0.10 arbre(s), IC95 [-0.22 ; +0.42], réf. 32.89 | fins anticipées 43.23 % (+2.1) | 384 paires, 91.7 s | NEGLIGEABLE (PLAFOND_DE_PAIRES) | Éveil 9.64 -> 9.9 %, Sommeil 33.07 -> 34.64 %, les deux 0.52 -> 0.78 %
Robustesse : A_CONFIRMER (1 cellule(s), recherche)
Traçabilité : commit e0b3bbe, PyPy 3.11.17, 768 parties, 91.8 s

Cause des défaites : 576 parties par bras, mêmes tables et mêmes tirages
Jeu : v1.0-rc5 par défaut ; variante : repousse_symbols=[1, 1, 1]
B3_ATTENTIF / jeu de base — sur 100 arbres au départ : 58.8 debout, 8.5 repoussés au Décompte, 1.5 restés souches, 15.1 retirés par une Percée, 16.0 retirés par une Coupe rase (score 67.4 % ; fins anticipées 25.2 % ; 6.8 tuiles bâties)
B3_ATTENTIF / jeu de base — sur 100 machines piochées (23.3 par partie) : 11.0 parées, 8.1 piégées, 6.1 altérées, 6.2 étouffées à l'Engagement, 12.6 étouffées par un Rêve, 0.1 étouffées par le Toucan, 0.9 captives de l'Anaconda, 45.0 Percées ordinaires, 9.9 Coupes rases
B3_ATTENTIF / jeu de base — bois retiré, sur 100 arbres au départ : Coupe rase au cœur 13.2, devant Le Patron 2.9, Bulldozer 13.3, Abatteuse 1.8 ; rangs 1 à 5 : 1.5 / 2.8 / 5.7 / 8.0 / 13.2 ; Tours 1 à 7 : 5.9 / 5.4 / 4.9 / 4.4 / 4.0 / 3.8 / 2.9
B3_ATTENTIF / jeu de base — cœurs tombés : 36.2 % des rayons, dont 25 % sans aucune défense, 25 % à un point de défense près, et 62 % sous la Tactique Au loin ; hors du cœur, 79 % des Percées frappent une parcelle sans défense
B3_ATTENTIF / variante — sur 100 arbres au départ : 58.9 debout, 7.8 repoussés au Décompte, 2.1 restés souches, 15.2 retirés par une Percée, 16.0 retirés par une Coupe rase (score 66.7 % ; fins anticipées 25.0 % ; 6.8 tuiles bâties)
B3_ATTENTIF / variante — sur 100 machines piochées (23.3 par partie) : 11.0 parées, 8.1 piégées, 6.1 altérées, 6.3 étouffées à l'Engagement, 12.6 étouffées par un Rêve, 0.1 étouffées par le Toucan, 0.9 captives de l'Anaconda, 45.0 Percées ordinaires, 9.9 Coupes rases
B3_ATTENTIF / variante — bois retiré, sur 100 arbres au départ : Coupe rase au cœur 13.1, devant Le Patron 2.9, Bulldozer 13.4, Abatteuse 1.8 ; rangs 1 à 5 : 1.5 / 2.8 / 5.7 / 8.0 / 13.1 ; Tours 1 à 7 : 5.9 / 5.4 / 4.9 / 4.4 / 4.0 / 3.7 / 2.9
B3_ATTENTIF / variante — cœurs tombés : 36.1 % des rayons, dont 25 % sans aucune défense, 25 % à un point de défense près, et 62 % sous la Tactique Au loin ; hors du cœur, 79 % des Percées frappent une parcelle sans défense
Écarts établis, B3_ATTENTIF / jeu de base -> B3_ATTENTIF / variante (au plus 10% de fausses découvertes) :
- repoussés au Décompte : -0.7 [-0.9 ; -0.6]
- restés souches : +0.7 [+0.5 ; +0.8]
- score en % de forêt : -0.6 [-0.8 ; -0.5]
Traçabilité : commit e0b3bbe, PyPy 3.11.17, 1152 parties, 29.2 s

— Barème de Repousse 1, 2, 2 —
Question : Barème de Repousse 1, 2, 2
Référence : {"jeu": "v1.0-rc5 par défaut"}
Variante  : {"repousse_symbols": [1, 2, 2]}
Écart = variante - référence, en arbres au score officiel (seuil d'intérêt : 1.0 arbre)
- B3_ATTENTIF / fin anticipée avec bonus : +0.12 arbre(s), IC95 [-0.05 ; +0.30], réf. 32.85 | fins anticipées 21.88 % (+0.0) | 96 paires, 9.1 s | NEGLIGEABLE (PRECISION_ATTEINTE) | Éveil 0.0 -> 0.0 %, Sommeil 21.88 -> 21.88 %, les deux 0.0 -> 0.0 %
Robustesse : A_CONFIRMER (1 cellule(s), heuristique)
Traçabilité : commit e0b3bbe, PyPy 3.11.17, 192 parties, 9.2 s
Question : Barème de Repousse 1, 2, 2
Référence : {"jeu": "v1.0-rc5 par défaut"}
Variante  : {"repousse_symbols": [1, 2, 2]}
Écart = variante - référence, en arbres au score officiel (seuil d'intérêt : 1.0 arbre)
- B4_EXPERT / fin anticipée avec bonus : +0.59 arbre(s), IC95 [+0.23 ; +0.95], réf. 32.89 | fins anticipées 43.23 % (+2.3) | 384 paires, 90.3 s | NEGLIGEABLE (PLAFOND_DE_PAIRES) | Éveil 9.64 -> 9.11 %, Sommeil 33.07 -> 35.94 %, les deux 0.52 -> 0.52 %
Robustesse : A_CONFIRMER (1 cellule(s), recherche)
Traçabilité : commit e0b3bbe, PyPy 3.11.17, 768 parties, 90.4 s

Cause des défaites : 576 parties par bras, mêmes tables et mêmes tirages
Jeu : v1.0-rc5 par défaut ; variante : repousse_symbols=[1, 2, 2]
B3_ATTENTIF / jeu de base — sur 100 arbres au départ : 58.8 debout, 8.5 repoussés au Décompte, 1.5 restés souches, 15.1 retirés par une Percée, 16.0 retirés par une Coupe rase (score 67.4 % ; fins anticipées 25.2 % ; 6.8 tuiles bâties)
B3_ATTENTIF / jeu de base — sur 100 machines piochées (23.3 par partie) : 11.0 parées, 8.1 piégées, 6.1 altérées, 6.2 étouffées à l'Engagement, 12.6 étouffées par un Rêve, 0.1 étouffées par le Toucan, 0.9 captives de l'Anaconda, 45.0 Percées ordinaires, 9.9 Coupes rases
B3_ATTENTIF / jeu de base — bois retiré, sur 100 arbres au départ : Coupe rase au cœur 13.2, devant Le Patron 2.9, Bulldozer 13.3, Abatteuse 1.8 ; rangs 1 à 5 : 1.5 / 2.8 / 5.7 / 8.0 / 13.2 ; Tours 1 à 7 : 5.9 / 5.4 / 4.9 / 4.4 / 4.0 / 3.8 / 2.9
B3_ATTENTIF / jeu de base — cœurs tombés : 36.2 % des rayons, dont 25 % sans aucune défense, 25 % à un point de défense près, et 62 % sous la Tactique Au loin ; hors du cœur, 79 % des Percées frappent une parcelle sans défense
B3_ATTENTIF / variante — sur 100 arbres au départ : 58.8 debout, 9.0 repoussés au Décompte, 1.1 restés souches, 15.1 retirés par une Percée, 16.0 retirés par une Coupe rase (score 67.8 % ; fins anticipées 25.2 % ; 6.8 tuiles bâties)
B3_ATTENTIF / variante — sur 100 machines piochées (23.2 par partie) : 10.9 parées, 8.1 piégées, 6.1 altérées, 6.3 étouffées à l'Engagement, 12.5 étouffées par un Rêve, 0.1 étouffées par le Toucan, 0.9 captives de l'Anaconda, 45.1 Percées ordinaires, 9.9 Coupes rases
B3_ATTENTIF / variante — bois retiré, sur 100 arbres au départ : Coupe rase au cœur 13.2, devant Le Patron 2.8, Bulldozer 13.3, Abatteuse 1.8 ; rangs 1 à 5 : 1.5 / 2.8 / 5.7 / 8.0 / 13.2 ; Tours 1 à 7 : 5.9 / 5.4 / 4.9 / 4.4 / 3.9 / 3.7 / 2.9
B3_ATTENTIF / variante — cœurs tombés : 36.3 % des rayons, dont 25 % sans aucune défense, 31 % à un point de défense près, et 62 % sous la Tactique Au loin ; hors du cœur, 79 % des Percées frappent une parcelle sans défense
Écarts établis, B3_ATTENTIF / jeu de base -> B3_ATTENTIF / variante (au plus 10% de fausses découvertes) :
- repoussés au Décompte : +0.5 [+0.3 ; +0.6]
- restés souches : -0.4 [-0.4 ; -0.3]
- score en % de forêt : +0.4 [+0.3 ; +0.6]
Traçabilité : commit e0b3bbe, PyPy 3.11.17, 1152 parties, 28.1 s

— Barème de Repousse 2, 2, 2 —
Question : Barème de Repousse 2, 2, 2
Référence : {"jeu": "v1.0-rc5 par défaut"}
Variante  : {"repousse_symbols": [2, 2, 2]}
Écart = variante - référence, en arbres au score officiel (seuil d'intérêt : 1.0 arbre)
- B3_ATTENTIF / fin anticipée avec bonus : +0.16 arbre(s), IC95 [-0.01 ; +0.34], réf. 32.62 | fins anticipées 23.7 % (+0.3) | 384 paires, 21.7 s | NEGLIGEABLE (PRECISION_ATTEINTE) | Éveil 0.0 -> 0.26 %, Sommeil 23.7 -> 23.7 %, les deux 0.0 -> 0.0 %
Robustesse : A_CONFIRMER (1 cellule(s), heuristique)
Traçabilité : commit e0b3bbe, PyPy 3.11.17, 768 parties, 21.8 s
Question : Barème de Repousse 2, 2, 2
Référence : {"jeu": "v1.0-rc5 par défaut"}
Variante  : {"repousse_symbols": [2, 2, 2]}
Écart = variante - référence, en arbres au score officiel (seuil d'intérêt : 1.0 arbre)
- B4_EXPERT / fin anticipée avec bonus : +0.51 arbre(s), IC95 [+0.12 ; +0.89], réf. 32.89 | fins anticipées 43.23 % (+2.1) | 384 paires, 91.6 s | NEGLIGEABLE (PLAFOND_DE_PAIRES) | Éveil 9.64 -> 10.68 %, Sommeil 33.07 -> 34.38 %, les deux 0.52 -> 0.26 %
Robustesse : A_CONFIRMER (1 cellule(s), recherche)
Traçabilité : commit e0b3bbe, PyPy 3.11.17, 768 parties, 91.7 s

Cause des défaites : 576 parties par bras, mêmes tables et mêmes tirages
Jeu : v1.0-rc5 par défaut ; variante : repousse_symbols=[2, 2, 2]
B3_ATTENTIF / jeu de base — sur 100 arbres au départ : 58.8 debout, 8.5 repoussés au Décompte, 1.5 restés souches, 15.1 retirés par une Percée, 16.0 retirés par une Coupe rase (score 67.4 % ; fins anticipées 25.2 % ; 6.8 tuiles bâties)
B3_ATTENTIF / jeu de base — sur 100 machines piochées (23.3 par partie) : 11.0 parées, 8.1 piégées, 6.1 altérées, 6.2 étouffées à l'Engagement, 12.6 étouffées par un Rêve, 0.1 étouffées par le Toucan, 0.9 captives de l'Anaconda, 45.0 Percées ordinaires, 9.9 Coupes rases
B3_ATTENTIF / jeu de base — bois retiré, sur 100 arbres au départ : Coupe rase au cœur 13.2, devant Le Patron 2.9, Bulldozer 13.3, Abatteuse 1.8 ; rangs 1 à 5 : 1.5 / 2.8 / 5.7 / 8.0 / 13.2 ; Tours 1 à 7 : 5.9 / 5.4 / 4.9 / 4.4 / 4.0 / 3.8 / 2.9
B3_ATTENTIF / jeu de base — cœurs tombés : 36.2 % des rayons, dont 25 % sans aucune défense, 25 % à un point de défense près, et 62 % sous la Tactique Au loin ; hors du cœur, 79 % des Percées frappent une parcelle sans défense
B3_ATTENTIF / variante — sur 100 arbres au départ : 58.4 debout, 9.4 repoussés au Décompte, 0.7 restés souches, 15.3 retirés par une Percée, 16.2 retirés par une Coupe rase (score 67.9 % ; fins anticipées 25.5 % ; 6.8 tuiles bâties)
B3_ATTENTIF / variante — sur 100 machines piochées (23.3 par partie) : 11.0 parées, 8.1 piégées, 6.1 altérées, 5.8 étouffées à l'Engagement, 12.6 étouffées par un Rêve, 0.1 étouffées par le Toucan, 0.9 captives de l'Anaconda, 45.4 Percées ordinaires, 10.0 Coupes rases
B3_ATTENTIF / variante — bois retiré, sur 100 arbres au départ : Coupe rase au cœur 13.3, devant Le Patron 2.9, Bulldozer 13.5, Abatteuse 1.8 ; rangs 1 à 5 : 1.5 / 2.8 / 5.7 / 8.2 / 13.3 ; Tours 1 à 7 : 5.9 / 5.3 / 4.9 / 4.4 / 4.1 / 3.9 / 3.0
B3_ATTENTIF / variante — cœurs tombés : 36.5 % des rayons, dont 25 % sans aucune défense, 31 % à un point de défense près, et 62 % sous la Tactique Au loin ; hors du cœur, 78 % des Percées frappent une parcelle sans défense
Écarts établis, B3_ATTENTIF / jeu de base -> B3_ATTENTIF / variante (au plus 10% de fausses découvertes) :
- repoussés au Décompte : +0.9 [+0.7 ; +1.1]
- restés souches : -0.8 [-1.0 ; -0.6]
- score en % de forêt : +0.5 [+0.2 ; +0.8]
- debout : -0.4 [-0.7 ; -0.1]
- étouffées à l'Engagement : -0.4 [-0.6 ; -0.2]
- Percées ordinaires : +0.3 [+0.1 ; +0.6]
- arbres couchés en souches par l'Abatteuse : +0.2 [+0.1 ; +0.4]
Traçabilité : commit e0b3bbe, PyPy 3.11.17, 1152 parties, 28.4 s

— Aucun Piège posé au départ —
Question : Aucun Piège posé au départ
Référence : {"jeu": "v1.0-rc5 par défaut"}
Variante  : {"dotation_pieges_poses": 0}
Écart = variante - référence, en arbres au score officiel (seuil d'intérêt : 1.0 arbre)
- B3_ATTENTIF / fin anticipée avec bonus : -0.59 arbre(s), IC95 [-0.83 ; -0.36], réf. 32.62 | fins anticipées 23.7 % (-1.0) | 384 paires, 22.1 s | NEGLIGEABLE (PRECISION_ATTEINTE) | Éveil 0.0 -> 0.0 %, Sommeil 23.7 -> 22.66 %, les deux 0.0 -> 0.0 %
Robustesse : A_CONFIRMER (1 cellule(s), heuristique)
Traçabilité : commit e0b3bbe, PyPy 3.11.17, 768 parties, 22.2 s
Question : Aucun Piège posé au départ
Référence : {"jeu": "v1.0-rc5 par défaut"}
Variante  : {"dotation_pieges_poses": 0}
Écart = variante - référence, en arbres au score officiel (seuil d'intérêt : 1.0 arbre)
- B4_EXPERT / fin anticipée avec bonus : -0.79 arbre(s), IC95 [-1.18 ; -0.39], réf. 32.89 | fins anticipées 43.23 % (-1.3) | 384 paires, 91.4 s | EFFET_NEGATIF (PLAFOND_DE_PAIRES) | Éveil 9.64 -> 11.72 %, Sommeil 33.07 -> 29.69 %, les deux 0.52 -> 0.52 %
Robustesse : A_CONFIRMER (1 cellule(s), recherche)
Traçabilité : commit e0b3bbe, PyPy 3.11.17, 768 parties, 91.5 s

Cause des défaites : 576 parties par bras, mêmes tables et mêmes tirages
Jeu : v1.0-rc5 par défaut ; variante : dotation_pieges_poses=0
B3_ATTENTIF / jeu de base — sur 100 arbres au départ : 58.8 debout, 8.5 repoussés au Décompte, 1.5 restés souches, 15.1 retirés par une Percée, 16.0 retirés par une Coupe rase (score 67.4 % ; fins anticipées 25.2 % ; 6.8 tuiles bâties)
B3_ATTENTIF / jeu de base — sur 100 machines piochées (23.3 par partie) : 11.0 parées, 8.1 piégées, 6.1 altérées, 6.2 étouffées à l'Engagement, 12.6 étouffées par un Rêve, 0.1 étouffées par le Toucan, 0.9 captives de l'Anaconda, 45.0 Percées ordinaires, 9.9 Coupes rases
B3_ATTENTIF / jeu de base — bois retiré, sur 100 arbres au départ : Coupe rase au cœur 13.2, devant Le Patron 2.9, Bulldozer 13.3, Abatteuse 1.8 ; rangs 1 à 5 : 1.5 / 2.8 / 5.7 / 8.0 / 13.2 ; Tours 1 à 7 : 5.9 / 5.4 / 4.9 / 4.4 / 4.0 / 3.8 / 2.9
B3_ATTENTIF / jeu de base — cœurs tombés : 36.2 % des rayons, dont 25 % sans aucune défense, 25 % à un point de défense près, et 62 % sous la Tactique Au loin ; hors du cœur, 79 % des Percées frappent une parcelle sans défense
B3_ATTENTIF / variante — sur 100 arbres au départ : 57.2 debout, 8.7 repoussés au Décompte, 1.6 restés souches, 15.9 retirés par une Percée, 16.6 retirés par une Coupe rase (score 65.9 % ; fins anticipées 25.2 % ; 6.8 tuiles bâties)
B3_ATTENTIF / variante — sur 100 machines piochées (23.4 par partie) : 11.1 parées, 6.0 piégées, 6.0 altérées, 6.2 étouffées à l'Engagement, 12.6 étouffées par un Rêve, 0.1 étouffées par le Toucan, 0.9 captives de l'Anaconda, 46.8 Percées ordinaires, 10.3 Coupes rases
B3_ATTENTIF / variante — bois retiré, sur 100 arbres au départ : Coupe rase au cœur 13.6, devant Le Patron 3.0, Bulldozer 13.9, Abatteuse 1.9 ; rangs 1 à 5 : 1.6 / 2.8 / 6.0 / 8.4 / 13.6 ; Tours 1 à 7 : 6.1 / 5.6 / 5.2 / 4.5 / 4.2 / 3.9 / 3.0
B3_ATTENTIF / variante — cœurs tombés : 37.4 % des rayons, dont 24 % sans aucune défense, 29 % à un point de défense près, et 59 % sous la Tactique Au loin ; hors du cœur, 79 % des Percées frappent une parcelle sans défense
Écarts établis, B3_ATTENTIF / jeu de base -> B3_ATTENTIF / variante (au plus 10% de fausses découvertes) :
- piégées : -2.1 [-2.4 ; -1.8]
- Percées ordinaires : +1.8 [+1.4 ; +2.2]
- debout : -1.6 [-2.1 ; -1.2]
- score en % de forêt : -1.4 [-1.9 ; -1.0]
- cœurs tombés, en % des rayons : +1.2 [+0.3 ; +2.0]
- arbres couchés en souches par l'Abatteuse : +0.8 [+0.6 ; +1.1]
- retirés par une Percée : +0.7 [+0.5 ; +1.0]
- retirés par le Bulldozer : +0.6 [+0.4 ; +0.8]
- retirés par une Coupe rase : +0.5 [+0.2 ; +0.9]
- Percées hors du cœur par partie : +0.5 [+0.4 ; +0.6]
- Percées hors du cœur sans aucune défense, par partie : +0.5 [+0.4 ; +0.6]
- retirés par une Coupe rase au cœur : +0.4 [+0.1 ; +0.7]
- retirés au rang 4 : +0.4 [+0.2 ; +0.6]
- retirés au rang 5 : +0.4 [+0.1 ; +0.7]
- et 5 autres lignes établies, plus petites (JSON complet)
Traçabilité : commit e0b3bbe, PyPy 3.11.17, 1152 parties, 28.9 s

— Deux Pièges posés au départ —
Question : Deux Pièges posés au départ
Référence : {"jeu": "v1.0-rc5 par défaut"}
Variante  : {"dotation_pieges_poses": 2}
Écart = variante - référence, en arbres au score officiel (seuil d'intérêt : 1.0 arbre)
- B3_ATTENTIF / fin anticipée avec bonus : +0.51 arbre(s), IC95 [+0.26 ; +0.76], réf. 32.83 | fins anticipées 24.61 % (-0.5) | 768 paires, 34.4 s | NEGLIGEABLE (PRECISION_ATTEINTE) | Éveil 0.13 -> 0.39 %, Sommeil 24.48 -> 23.7 %, les deux 0.0 -> 0.0 %
Robustesse : A_CONFIRMER (1 cellule(s), heuristique)
Traçabilité : commit e0b3bbe, PyPy 3.11.17, 1536 parties, 34.5 s
Question : Deux Pièges posés au départ
Référence : {"jeu": "v1.0-rc5 par défaut"}
Variante  : {"dotation_pieges_poses": 2}
Écart = variante - référence, en arbres au score officiel (seuil d'intérêt : 1.0 arbre)
- B4_EXPERT / fin anticipée avec bonus : +0.43 arbre(s), IC95 [-0.00 ; +0.86], réf. 32.89 | fins anticipées 43.23 % (+0.5) | 384 paires, 92.8 s | NEGLIGEABLE (PLAFOND_DE_PAIRES) | Éveil 9.64 -> 9.11 %, Sommeil 33.07 -> 33.85 %, les deux 0.52 -> 0.78 %
Robustesse : A_CONFIRMER (1 cellule(s), recherche)
Traçabilité : commit e0b3bbe, PyPy 3.11.17, 768 parties, 92.9 s

Cause des défaites : 576 parties par bras, mêmes tables et mêmes tirages
Jeu : v1.0-rc5 par défaut ; variante : dotation_pieges_poses=2
B3_ATTENTIF / jeu de base — sur 100 arbres au départ : 58.8 debout, 8.5 repoussés au Décompte, 1.5 restés souches, 15.1 retirés par une Percée, 16.0 retirés par une Coupe rase (score 67.4 % ; fins anticipées 25.2 % ; 6.8 tuiles bâties)
B3_ATTENTIF / jeu de base — sur 100 machines piochées (23.3 par partie) : 11.0 parées, 8.1 piégées, 6.1 altérées, 6.2 étouffées à l'Engagement, 12.6 étouffées par un Rêve, 0.1 étouffées par le Toucan, 0.9 captives de l'Anaconda, 45.0 Percées ordinaires, 9.9 Coupes rases
B3_ATTENTIF / jeu de base — bois retiré, sur 100 arbres au départ : Coupe rase au cœur 13.2, devant Le Patron 2.9, Bulldozer 13.3, Abatteuse 1.8 ; rangs 1 à 5 : 1.5 / 2.8 / 5.7 / 8.0 / 13.2 ; Tours 1 à 7 : 5.9 / 5.4 / 4.9 / 4.4 / 4.0 / 3.8 / 2.9
B3_ATTENTIF / jeu de base — cœurs tombés : 36.2 % des rayons, dont 25 % sans aucune défense, 25 % à un point de défense près, et 62 % sous la Tactique Au loin ; hors du cœur, 79 % des Percées frappent une parcelle sans défense
B3_ATTENTIF / variante — sur 100 arbres au départ : 59.6 debout, 8.2 repoussés au Décompte, 1.4 restés souches, 15.3 retirés par une Percée, 15.6 retirés par une Coupe rase (score 67.8 % ; fins anticipées 24.7 % ; 6.5 tuiles bâties)
B3_ATTENTIF / variante — sur 100 machines piochées (23.1 par partie) : 10.9 parées, 8.4 piégées, 5.9 altérées, 6.4 étouffées à l'Engagement, 12.3 étouffées par un Rêve, 0.1 étouffées par le Toucan, 0.9 captives de l'Anaconda, 45.4 Percées ordinaires, 9.7 Coupes rases
B3_ATTENTIF / variante — bois retiré, sur 100 arbres au départ : Coupe rase au cœur 12.6, devant Le Patron 3.0, Bulldozer 13.4, Abatteuse 1.9 ; rangs 1 à 5 : 1.6 / 2.8 / 5.8 / 8.0 / 12.6 ; Tours 1 à 7 : 5.6 / 5.1 / 4.7 / 4.3 / 4.1 / 3.8 / 3.1
B3_ATTENTIF / variante — cœurs tombés : 34.6 % des rayons, dont 27 % sans aucune défense, 27 % à un point de défense près, et 60 % sous la Tactique Au loin ; hors du cœur, 79 % des Percées frappent une parcelle sans défense
Écarts établis, B3_ATTENTIF / jeu de base -> B3_ATTENTIF / variante (au plus 10% de fausses découvertes) :
- cœurs tombés, en % des rayons : -1.7 [-2.8 ; -0.5]
- debout : +0.8 [+0.2 ; +1.3]
- retirés par une Coupe rase au cœur : -0.6 [-1.0 ; -0.2]
- retirés au rang 5 : -0.6 [-1.0 ; -0.2]
- retirés par une Coupe rase : -0.5 [-0.9 ; -0.1]
- repoussés au Décompte : -0.4 [-0.6 ; -0.1]
- arbres couchés en souches par l'Abatteuse : -0.4 [-0.7 ; -0.1]
- Infiltrés piochés par partie : +0.3 [+0.3 ; +0.4]
- retirés au Tour 1 : -0.3 [-0.4 ; -0.2]
- retirés au Tour 2 : -0.3 [-0.5 ; -0.1]
- tuiles bâties par partie : -0.2 [-0.3 ; -0.1]
Traçabilité : commit e0b3bbe, PyPy 3.11.17, 1152 parties, 28.3 s

— Aucun anneau posé au départ —
Question : Aucun anneau posé au départ
Référence : {"jeu": "v1.0-rc5 par défaut"}
Variante  : {"dotation_anneaux_poses": 0}
Écart = variante - référence, en arbres au score officiel (seuil d'intérêt : 1.0 arbre)
- B3_ATTENTIF / fin anticipée avec bonus : -1.47 arbre(s), IC95 [-1.66 ; -1.27], réf. 32.83 | fins anticipées 24.61 % (-0.7) | 768 paires, 33.9 s | EFFET_NEGATIF (PRECISION_ATTEINTE) | Éveil 0.13 -> 0.39 %, Sommeil 24.48 -> 23.57 %, les deux 0.0 -> 0.0 %
Robustesse : A_CONFIRMER (1 cellule(s), heuristique)
Traçabilité : commit e0b3bbe, PyPy 3.11.17, 1536 parties, 33.9 s
Question : Aucun anneau posé au départ
Référence : {"jeu": "v1.0-rc5 par défaut"}
Variante  : {"dotation_anneaux_poses": 0}
Écart = variante - référence, en arbres au score officiel (seuil d'intérêt : 1.0 arbre)
- B4_EXPERT / fin anticipée avec bonus : -1.20 arbre(s), IC95 [-1.61 ; -0.78], réf. 32.89 | fins anticipées 43.23 % (-1.8) | 384 paires, 91.7 s | EFFET_NEGATIF (PLAFOND_DE_PAIRES) | Éveil 9.64 -> 9.38 %, Sommeil 33.07 -> 32.03 %, les deux 0.52 -> 0.0 %
Robustesse : A_CONFIRMER (1 cellule(s), recherche)
Traçabilité : commit e0b3bbe, PyPy 3.11.17, 768 parties, 91.8 s

Cause des défaites : 576 parties par bras, mêmes tables et mêmes tirages
Jeu : v1.0-rc5 par défaut ; variante : dotation_anneaux_poses=0
B3_ATTENTIF / jeu de base — sur 100 arbres au départ : 58.8 debout, 8.5 repoussés au Décompte, 1.5 restés souches, 15.1 retirés par une Percée, 16.0 retirés par une Coupe rase (score 67.4 % ; fins anticipées 25.2 % ; 6.8 tuiles bâties)
B3_ATTENTIF / jeu de base — sur 100 machines piochées (23.3 par partie) : 11.0 parées, 8.1 piégées, 6.1 altérées, 6.2 étouffées à l'Engagement, 12.6 étouffées par un Rêve, 0.1 étouffées par le Toucan, 0.9 captives de l'Anaconda, 45.0 Percées ordinaires, 9.9 Coupes rases
B3_ATTENTIF / jeu de base — bois retiré, sur 100 arbres au départ : Coupe rase au cœur 13.2, devant Le Patron 2.9, Bulldozer 13.3, Abatteuse 1.8 ; rangs 1 à 5 : 1.5 / 2.8 / 5.7 / 8.0 / 13.2 ; Tours 1 à 7 : 5.9 / 5.4 / 4.9 / 4.4 / 4.0 / 3.8 / 2.9
B3_ATTENTIF / jeu de base — cœurs tombés : 36.2 % des rayons, dont 25 % sans aucune défense, 25 % à un point de défense près, et 62 % sous la Tactique Au loin ; hors du cœur, 79 % des Percées frappent une parcelle sans défense
B3_ATTENTIF / variante — sur 100 arbres au départ : 55.4 debout, 9.0 repoussés au Décompte, 1.8 restés souches, 16.0 retirés par une Percée, 17.8 retirés par une Coupe rase (score 64.4 % ; fins anticipées 24.1 % ; 6.8 tuiles bâties)
B3_ATTENTIF / variante — sur 100 machines piochées (23.4 par partie) : 11.3 parées, 8.0 piégées, 2.9 altérées, 6.2 étouffées à l'Engagement, 12.5 étouffées par un Rêve, 0.1 étouffées par le Toucan, 0.9 captives de l'Anaconda, 47.2 Percées ordinaires, 10.9 Coupes rases
B3_ATTENTIF / variante — bois retiré, sur 100 arbres au départ : Coupe rase au cœur 14.9, devant Le Patron 2.9, Bulldozer 13.8, Abatteuse 2.2 ; rangs 1 à 5 : 1.6 / 2.8 / 5.9 / 8.6 / 14.9 ; Tours 1 à 7 : 6.3 / 6.3 / 5.4 / 4.8 / 4.1 / 3.8 / 3.1
B3_ATTENTIF / variante — cœurs tombés : 40.9 % des rayons, dont 28 % sans aucune défense, 28 % à un point de défense près, et 61 % sous la Tactique Au loin ; hors du cœur, 78 % des Percées frappent une parcelle sans défense
Écarts établis, B3_ATTENTIF / jeu de base -> B3_ATTENTIF / variante (au plus 10% de fausses découvertes) :
- cœurs tombés, en % des rayons : +4.7 [+3.7 ; +5.6]
- debout : -3.4 [-3.9 ; -2.9]
- altérées : -3.3 [-3.5 ; -3.0]
- score en % de forêt : -3.0 [-3.4 ; -2.5]
- Percées ordinaires : +2.1 [+1.8 ; +2.5]
- arbres couchés en souches par l'Abatteuse : +1.8 [+1.5 ; +2.1]
- retirés par une Coupe rase : +1.7 [+1.4 ; +2.1]
- retirés par une Coupe rase au cœur : +1.7 [+1.3 ; +2.0]
- retirés au rang 5 : +1.7 [+1.3 ; +2.0]
- retirés par une Percée : +0.9 [+0.7 ; +1.1]
- Coupes rases : +0.9 [+0.7 ; +1.1]
- retirés au Tour 2 : +0.9 [+0.7 ; +1.1]
- retirés au rang 4 : +0.6 [+0.5 ; +0.8]
- Percées hors du cœur par partie : +0.6 [+0.5 ; +0.7]
- et 12 autres lignes établies, plus petites (JSON complet)
Traçabilité : commit e0b3bbe, PyPy 3.11.17, 1152 parties, 28.5 s

— Deux anneaux posés au départ —
Question : Deux anneaux posés au départ
Référence : {"jeu": "v1.0-rc5 par défaut"}
Variante  : {"dotation_anneaux_poses": 2}
Écart = variante - référence, en arbres au score officiel (seuil d'intérêt : 1.0 arbre)
- B3_ATTENTIF / fin anticipée avec bonus : +0.63 arbre(s), IC95 [+0.42 ; +0.84], réf. 32.14 | fins anticipées 20.83 % (+2.1) | 192 paires, 13.7 s | NEGLIGEABLE (PRECISION_ATTEINTE) | Éveil 0.0 -> 0.0 %, Sommeil 20.83 -> 22.92 %, les deux 0.0 -> 0.0 %
Robustesse : A_CONFIRMER (1 cellule(s), heuristique)
Traçabilité : commit e0b3bbe, PyPy 3.11.17, 384 parties, 13.8 s
Question : Deux anneaux posés au départ
Référence : {"jeu": "v1.0-rc5 par défaut"}
Variante  : {"dotation_anneaux_poses": 2}
Écart = variante - référence, en arbres au score officiel (seuil d'intérêt : 1.0 arbre)
- B4_EXPERT / fin anticipée avec bonus : +0.60 arbre(s), IC95 [+0.32 ; +0.88], réf. 32.89 | fins anticipées 43.23 % (+2.1) | 384 paires, 94.2 s | NEGLIGEABLE (PLAFOND_DE_PAIRES) | Éveil 9.64 -> 9.64 %, Sommeil 33.07 -> 35.16 %, les deux 0.52 -> 0.52 %
Robustesse : A_CONFIRMER (1 cellule(s), recherche)
Traçabilité : commit e0b3bbe, PyPy 3.11.17, 768 parties, 94.3 s

Cause des défaites : 576 parties par bras, mêmes tables et mêmes tirages
Jeu : v1.0-rc5 par défaut ; variante : dotation_anneaux_poses=2
B3_ATTENTIF / jeu de base — sur 100 arbres au départ : 58.8 debout, 8.5 repoussés au Décompte, 1.5 restés souches, 15.1 retirés par une Percée, 16.0 retirés par une Coupe rase (score 67.4 % ; fins anticipées 25.2 % ; 6.8 tuiles bâties)
B3_ATTENTIF / jeu de base — sur 100 machines piochées (23.3 par partie) : 11.0 parées, 8.1 piégées, 6.1 altérées, 6.2 étouffées à l'Engagement, 12.6 étouffées par un Rêve, 0.1 étouffées par le Toucan, 0.9 captives de l'Anaconda, 45.0 Percées ordinaires, 9.9 Coupes rases
B3_ATTENTIF / jeu de base — bois retiré, sur 100 arbres au départ : Coupe rase au cœur 13.2, devant Le Patron 2.9, Bulldozer 13.3, Abatteuse 1.8 ; rangs 1 à 5 : 1.5 / 2.8 / 5.7 / 8.0 / 13.2 ; Tours 1 à 7 : 5.9 / 5.4 / 4.9 / 4.4 / 4.0 / 3.8 / 2.9
B3_ATTENTIF / jeu de base — cœurs tombés : 36.2 % des rayons, dont 25 % sans aucune défense, 25 % à un point de défense près, et 62 % sous la Tactique Au loin ; hors du cœur, 79 % des Percées frappent une parcelle sans défense
B3_ATTENTIF / variante — sur 100 arbres au départ : 60.4 debout, 8.1 repoussés au Décompte, 1.3 restés souches, 14.7 retirés par une Percée, 15.5 retirés par une Coupe rase (score 68.5 % ; fins anticipées 25.9 % ; 6.7 tuiles bâties)
B3_ATTENTIF / variante — sur 100 machines piochées (23.1 par partie) : 11.0 parées, 8.1 piégées, 8.1 altérées, 6.3 étouffées à l'Engagement, 12.3 étouffées par un Rêve, 0.1 étouffées par le Toucan, 0.9 captives de l'Anaconda, 43.5 Percées ordinaires, 9.7 Coupes rases
B3_ATTENTIF / variante — bois retiré, sur 100 arbres au départ : Coupe rase au cœur 12.8, devant Le Patron 2.8, Bulldozer 13.0, Abatteuse 1.6 ; rangs 1 à 5 : 1.5 / 2.7 / 5.5 / 7.7 / 12.8 ; Tours 1 à 7 : 5.9 / 5.3 / 4.7 / 4.2 / 3.7 / 3.6 / 2.8
B3_ATTENTIF / variante — cœurs tombés : 35.1 % des rayons, dont 25 % sans aucune défense, 25 % à un point de défense près, et 62 % sous la Tactique Au loin ; hors du cœur, 79 % des Percées frappent une parcelle sans défense
Écarts établis, B3_ATTENTIF / jeu de base -> B3_ATTENTIF / variante (au plus 10% de fausses découvertes) :
- altérées : +2.0 [+1.7 ; +2.3]
- debout : +1.6 [+1.3 ; +1.9]
- Percées ordinaires : -1.5 [-1.8 ; -1.3]
- arbres couchés en souches par l'Abatteuse : -1.2 [-1.4 ; -1.0]
- score en % de forêt : +1.1 [+0.9 ; +1.4]
- cœurs tombés, en % des rayons : -1.1 [-1.6 ; -0.6]
- retirés par une Percée : -0.5 [-0.6 ; -0.3]
- retirés par une Coupe rase : -0.5 [-0.7 ; -0.3]
- repoussés au Décompte : -0.4 [-0.6 ; -0.3]
- retirés par une Coupe rase au cœur : -0.4 [-0.6 ; -0.2]
- retirés au rang 5 : -0.4 [-0.6 ; -0.2]
- Percées hors du cœur par partie : -0.4 [-0.5 ; -0.4]
- étouffées par un Rêve : -0.3 [-0.6 ; -0.1]
- Coupes rases : -0.3 [-0.4 ; -0.1]
- et 9 autres lignes établies, plus petites (JSON complet)
Traçabilité : commit e0b3bbe, PyPy 3.11.17, 1152 parties, 28.6 s

— Aucun Insecte posé au départ —
Question : Aucun Insecte posé au départ
Référence : {"jeu": "v1.0-rc5 par défaut"}
Variante  : {"dotation_insectes_poses": 0}
Écart = variante - référence, en arbres au score officiel (seuil d'intérêt : 1.0 arbre)
- B3_ATTENTIF / fin anticipée avec bonus : -0.14 arbre(s), IC95 [-0.37 ; +0.10], réf. 32.14 | fins anticipées 20.83 % (+0.5) | 192 paires, 13.9 s | NEGLIGEABLE (PRECISION_ATTEINTE) | Éveil 0.0 -> 0.0 %, Sommeil 20.83 -> 21.35 %, les deux 0.0 -> 0.0 %
Robustesse : A_CONFIRMER (1 cellule(s), heuristique)
Traçabilité : commit e0b3bbe, PyPy 3.11.17, 384 parties, 14.0 s
Question : Aucun Insecte posé au départ
Référence : {"jeu": "v1.0-rc5 par défaut"}
Variante  : {"dotation_insectes_poses": 0}
Écart = variante - référence, en arbres au score officiel (seuil d'intérêt : 1.0 arbre)
- B4_EXPERT / fin anticipée avec bonus : -0.49 arbre(s), IC95 [-0.83 ; -0.15], réf. 32.89 | fins anticipées 43.23 % (-0.5) | 384 paires, 93.9 s | NEGLIGEABLE (PLAFOND_DE_PAIRES) | Éveil 9.64 -> 8.59 %, Sommeil 33.07 -> 33.85 %, les deux 0.52 -> 0.26 %
Robustesse : A_CONFIRMER (1 cellule(s), recherche)
Traçabilité : commit e0b3bbe, PyPy 3.11.17, 768 parties, 94.0 s

Cause des défaites : 576 parties par bras, mêmes tables et mêmes tirages
Jeu : v1.0-rc5 par défaut ; variante : dotation_insectes_poses=0
B3_ATTENTIF / jeu de base — sur 100 arbres au départ : 58.8 debout, 8.5 repoussés au Décompte, 1.5 restés souches, 15.1 retirés par une Percée, 16.0 retirés par une Coupe rase (score 67.4 % ; fins anticipées 25.2 % ; 6.8 tuiles bâties)
B3_ATTENTIF / jeu de base — sur 100 machines piochées (23.3 par partie) : 11.0 parées, 8.1 piégées, 6.1 altérées, 6.2 étouffées à l'Engagement, 12.6 étouffées par un Rêve, 0.1 étouffées par le Toucan, 0.9 captives de l'Anaconda, 45.0 Percées ordinaires, 9.9 Coupes rases
B3_ATTENTIF / jeu de base — bois retiré, sur 100 arbres au départ : Coupe rase au cœur 13.2, devant Le Patron 2.9, Bulldozer 13.3, Abatteuse 1.8 ; rangs 1 à 5 : 1.5 / 2.8 / 5.7 / 8.0 / 13.2 ; Tours 1 à 7 : 5.9 / 5.4 / 4.9 / 4.4 / 4.0 / 3.8 / 2.9
B3_ATTENTIF / jeu de base — cœurs tombés : 36.2 % des rayons, dont 25 % sans aucune défense, 25 % à un point de défense près, et 62 % sous la Tactique Au loin ; hors du cœur, 79 % des Percées frappent une parcelle sans défense
B3_ATTENTIF / variante — sur 100 arbres au départ : 58.5 debout, 8.5 repoussés au Décompte, 1.4 restés souches, 15.5 retirés par une Percée, 16.1 retirés par une Coupe rase (score 67.0 % ; fins anticipées 25.5 % ; 6.8 tuiles bâties)
B3_ATTENTIF / variante — sur 100 machines piochées (23.3 par partie) : 10.0 parées, 8.1 piégées, 6.2 altérées, 6.1 étouffées à l'Engagement, 12.8 étouffées par un Rêve, 0.1 étouffées par le Toucan, 0.9 captives de l'Anaconda, 45.9 Percées ordinaires, 10.0 Coupes rases
B3_ATTENTIF / variante — bois retiré, sur 100 arbres au départ : Coupe rase au cœur 13.2, devant Le Patron 2.9, Bulldozer 13.7, Abatteuse 1.9 ; rangs 1 à 5 : 1.6 / 3.0 / 5.9 / 8.0 / 13.2 ; Tours 1 à 7 : 6.0 / 5.5 / 5.0 / 4.5 / 4.0 / 3.7 / 2.9
B3_ATTENTIF / variante — cœurs tombés : 36.2 % des rayons, dont 25 % sans aucune défense, 25 % à un point de défense près, et 62 % sous la Tactique Au loin ; hors du cœur, 81 % des Percées frappent une parcelle sans défense
Écarts établis, B3_ATTENTIF / jeu de base -> B3_ATTENTIF / variante (au plus 10% de fausses découvertes) :
- parées : -1.0 [-1.3 ; -0.8]
- Percées ordinaires : +0.9 [+0.6 ; +1.2]
- retirés par une Percée : +0.4 [+0.2 ; +0.6]
- score en % de forêt : -0.4 [-0.6 ; -0.1]
- Percées hors du cœur sans aucune défense, par partie : +0.4 [+0.3 ; +0.5]
- retirés par le Bulldozer : +0.3 [+0.2 ; +0.5]
- retirés au rang 2 : +0.2 [+0.2 ; +0.3]
- retirés au rang 3 : +0.2 [+0.1 ; +0.3]
- Percées hors du cœur par partie : +0.2 [+0.1 ; +0.3]
- retirés au Tour 1 : +0.1 [+0.1 ; +0.2]
Traçabilité : commit e0b3bbe, PyPy 3.11.17, 1152 parties, 28.3 s

— Deux Insectes posés au départ —
Question : Deux Insectes posés au départ
Référence : {"jeu": "v1.0-rc5 par défaut"}
Variante  : {"dotation_insectes_poses": 2}
Écart = variante - référence, en arbres au score officiel (seuil d'intérêt : 1.0 arbre)
- B3_ATTENTIF / fin anticipée avec bonus : +0.12 arbre(s), IC95 [-0.10 ; +0.34], réf. 32.14 | fins anticipées 20.83 % (-1.0) | 192 paires, 13.8 s | NEGLIGEABLE (PRECISION_ATTEINTE) | Éveil 0.0 -> 0.52 %, Sommeil 20.83 -> 19.27 %, les deux 0.0 -> 0.0 %
Robustesse : A_CONFIRMER (1 cellule(s), heuristique)
Traçabilité : commit e0b3bbe, PyPy 3.11.17, 384 parties, 13.9 s
Question : Deux Insectes posés au départ
Référence : {"jeu": "v1.0-rc5 par défaut"}
Variante  : {"dotation_insectes_poses": 2}
Écart = variante - référence, en arbres au score officiel (seuil d'intérêt : 1.0 arbre)
- B4_EXPERT / fin anticipée avec bonus : +0.61 arbre(s), IC95 [+0.22 ; +0.99], réf. 32.89 | fins anticipées 43.23 % (+1.8) | 384 paires, 95.3 s | NEGLIGEABLE (PLAFOND_DE_PAIRES) | Éveil 9.64 -> 10.16 %, Sommeil 33.07 -> 34.9 %, les deux 0.52 -> 0.0 %
Robustesse : A_CONFIRMER (1 cellule(s), recherche)
Traçabilité : commit e0b3bbe, PyPy 3.11.17, 768 parties, 95.4 s

Cause des défaites : 576 parties par bras, mêmes tables et mêmes tirages
Jeu : v1.0-rc5 par défaut ; variante : dotation_insectes_poses=2
B3_ATTENTIF / jeu de base — sur 100 arbres au départ : 58.8 debout, 8.5 repoussés au Décompte, 1.5 restés souches, 15.1 retirés par une Percée, 16.0 retirés par une Coupe rase (score 67.4 % ; fins anticipées 25.2 % ; 6.8 tuiles bâties)
B3_ATTENTIF / jeu de base — sur 100 machines piochées (23.3 par partie) : 11.0 parées, 8.1 piégées, 6.1 altérées, 6.2 étouffées à l'Engagement, 12.6 étouffées par un Rêve, 0.1 étouffées par le Toucan, 0.9 captives de l'Anaconda, 45.0 Percées ordinaires, 9.9 Coupes rases
B3_ATTENTIF / jeu de base — bois retiré, sur 100 arbres au départ : Coupe rase au cœur 13.2, devant Le Patron 2.9, Bulldozer 13.3, Abatteuse 1.8 ; rangs 1 à 5 : 1.5 / 2.8 / 5.7 / 8.0 / 13.2 ; Tours 1 à 7 : 5.9 / 5.4 / 4.9 / 4.4 / 4.0 / 3.8 / 2.9
B3_ATTENTIF / jeu de base — cœurs tombés : 36.2 % des rayons, dont 25 % sans aucune défense, 25 % à un point de défense près, et 62 % sous la Tactique Au loin ; hors du cœur, 79 % des Percées frappent une parcelle sans défense
B3_ATTENTIF / variante — sur 100 arbres au départ : 58.7 debout, 8.6 repoussés au Décompte, 1.5 restés souches, 14.8 retirés par une Percée, 16.3 retirés par une Coupe rase (score 67.3 % ; fins anticipées 25.0 % ; 6.7 tuiles bâties)
B3_ATTENTIF / variante — sur 100 machines piochées (23.2 par partie) : 12.0 parées, 7.9 piégées, 5.9 altérées, 6.0 étouffées à l'Engagement, 12.4 étouffées par un Rêve, 0.1 étouffées par le Toucan, 0.9 captives de l'Anaconda, 44.8 Percées ordinaires, 10.0 Coupes rases
B3_ATTENTIF / variante — bois retiré, sur 100 arbres au départ : Coupe rase au cœur 13.6, devant Le Patron 2.7, Bulldozer 13.0, Abatteuse 1.8 ; rangs 1 à 5 : 1.5 / 2.7 / 5.4 / 7.9 / 13.6 ; Tours 1 à 7 : 5.7 / 5.3 / 5.0 / 4.4 / 4.0 / 3.9 / 3.0
B3_ATTENTIF / variante — cœurs tombés : 37.5 % des rayons, dont 24 % sans aucune défense, 24 % à un point de défense près, et 59 % sous la Tactique Au loin ; hors du cœur, 75 % des Percées frappent une parcelle sans défense
Écarts établis, B3_ATTENTIF / jeu de base -> B3_ATTENTIF / variante (au plus 10% de fausses découvertes) :
- cœurs tombés, en % des rayons : +1.3 [+0.6 ; +1.9]
- parées : +1.0 [+0.7 ; +1.3]
- retirés par une Coupe rase au cœur : +0.5 [+0.2 ; +0.7]
- retirés au rang 5 : +0.5 [+0.2 ; +0.7]
- Percées hors du cœur sans aucune défense, par partie : -0.5 [-0.6 ; -0.4]
- retirés par une Percée : -0.3 [-0.5 ; -0.1]
- retirés par le Bulldozer : -0.3 [-0.5 ; -0.1]
- retirés au rang 3 : -0.3 [-0.4 ; -0.1]
- altérées : -0.2 [-0.4 ; -0.1]
- étouffées à l'Engagement : -0.2 [-0.4 ; -0.1]
- retirés au Tour 1 : -0.2 [-0.2 ; -0.1]
Traçabilité : commit e0b3bbe, PyPy 3.11.17, 1152 parties, 28.7 s

— Chiffres gravés 1, 1, 2, 3, 3 —
Question : Chiffres gravés 1, 1, 2, 3, 3
Référence : {"jeu": "v1.0-rc5 par défaut"}
Variante  : {"chiffres_graves": [1, 1, 2, 3, 3]}
Écart = variante - référence, en arbres au score officiel (seuil d'intérêt : 1.0 arbre)
- B3_ATTENTIF / fin anticipée avec bonus : -1.68 arbre(s), IC95 [-1.87 ; -1.50], réf. 33.04 | fins anticipées 26.43 % (+0.0) | 1536 paires, 52.9 s | EFFET_NEGATIF (PRECISION_ATTEINTE) | Éveil 0.46 -> 0.72 %, Sommeil 25.78 -> 25.52 %, les deux 0.2 -> 0.2 %
Robustesse : A_CONFIRMER (1 cellule(s), heuristique)
Traçabilité : commit e0b3bbe, PyPy 3.11.17, 3072 parties, 52.9 s
Question : Chiffres gravés 1, 1, 2, 3, 3
Référence : {"jeu": "v1.0-rc5 par défaut"}
Variante  : {"chiffres_graves": [1, 1, 2, 3, 3]}
Écart = variante - référence, en arbres au score officiel (seuil d'intérêt : 1.0 arbre)
- B4_EXPERT / fin anticipée avec bonus : -1.59 arbre(s), IC95 [-2.13 ; -1.06], réf. 32.89 | fins anticipées 43.23 % (+2.6) | 384 paires, 95.7 s | EFFET_NEGATIF (PLAFOND_DE_PAIRES) | Éveil 9.64 -> 9.38 %, Sommeil 33.07 -> 36.46 %, les deux 0.52 -> 0.0 %
Robustesse : A_CONFIRMER (1 cellule(s), recherche)
Traçabilité : commit e0b3bbe, PyPy 3.11.17, 768 parties, 95.8 s

Cause des défaites : 576 parties par bras, mêmes tables et mêmes tirages
Jeu : v1.0-rc5 par défaut ; variante : chiffres_graves=[1, 1, 2, 3, 3]
B3_ATTENTIF / jeu de base — sur 100 arbres au départ : 58.8 debout, 8.5 repoussés au Décompte, 1.5 restés souches, 15.1 retirés par une Percée, 16.0 retirés par une Coupe rase (score 67.4 % ; fins anticipées 25.2 % ; 6.8 tuiles bâties)
B3_ATTENTIF / jeu de base — sur 100 machines piochées (23.3 par partie) : 11.0 parées, 8.1 piégées, 6.1 altérées, 6.2 étouffées à l'Engagement, 12.6 étouffées par un Rêve, 0.1 étouffées par le Toucan, 0.9 captives de l'Anaconda, 45.0 Percées ordinaires, 9.9 Coupes rases
B3_ATTENTIF / jeu de base — bois retiré, sur 100 arbres au départ : Coupe rase au cœur 13.2, devant Le Patron 2.9, Bulldozer 13.3, Abatteuse 1.8 ; rangs 1 à 5 : 1.5 / 2.8 / 5.7 / 8.0 / 13.2 ; Tours 1 à 7 : 5.9 / 5.4 / 4.9 / 4.4 / 4.0 / 3.8 / 2.9
B3_ATTENTIF / jeu de base — cœurs tombés : 36.2 % des rayons, dont 25 % sans aucune défense, 25 % à un point de défense près, et 62 % sous la Tactique Au loin ; hors du cœur, 79 % des Percées frappent une parcelle sans défense
B3_ATTENTIF / variante — sur 100 arbres au départ : 55.9 debout, 8.1 repoussés au Décompte, 1.5 restés souches, 14.8 retirés par une Percée, 10.5 retirés par une Coupe rase (score 64.0 % ; fins anticipées 25.3 % ; 6.6 tuiles bâties)
B3_ATTENTIF / variante — sur 100 machines piochées (23.2 par partie) : 14.9 parées, 7.9 piégées, 5.9 altérées, 6.1 étouffées à l'Engagement, 11.9 étouffées par un Rêve, 0.1 étouffées par le Toucan, 0.9 captives de l'Anaconda, 44.1 Percées ordinaires, 8.3 Coupes rases
B3_ATTENTIF / variante — bois retiré, sur 100 arbres au départ : Coupe rase au cœur 7.8, devant Le Patron 2.8, Bulldozer 13.2, Abatteuse 1.7 ; rangs 1 à 5 : 1.5 / 2.8 / 5.7 / 7.6 / 7.8 ; Tours 1 à 7 : 4.1 / 4.3 / 3.7 / 3.5 / 3.5 / 3.4 / 2.9
B3_ATTENTIF / variante — cœurs tombés : 28.5 % des rayons, dont 38 % sans aucune défense, 31 % à un point de défense près, et 38 % sous la Tactique Au loin ; hors du cœur, 79 % des Percées frappent une parcelle sans défense
Écarts établis, B3_ATTENTIF / jeu de base -> B3_ATTENTIF / variante (au plus 10% de fausses découvertes) :
- cœurs tombés, en % des rayons : -7.8 [-9.1 ; -6.4]
- retirés par une Coupe rase : -5.5 [-6.0 ; -4.9]
- retirés par une Coupe rase au cœur : -5.4 [-5.9 ; -4.9]
- retirés au rang 5 : -5.4 [-5.9 ; -4.9]
- parées : +3.9 [+3.4 ; +4.4]
- score en % de forêt : -3.3 [-4.0 ; -2.7]
- debout : -2.9 [-3.6 ; -2.3]
- retirés au Tour 1 : -1.8 [-2.1 ; -1.5]
- Coupes rases : -1.6 [-1.9 ; -1.3]
- retirés au Tour 3 : -1.2 [-1.5 ; -0.9]
- retirés au Tour 2 : -1.1 [-1.4 ; -0.8]
- Percées ordinaires : -1.0 [-1.4 ; -0.5]
- retirés au Tour 4 : -0.8 [-1.1 ; -0.6]
- étouffées par un Rêve : -0.7 [-1.0 ; -0.4]
- et 11 autres lignes établies, plus petites (JSON complet)
Traçabilité : commit e0b3bbe, PyPy 3.11.17, 1152 parties, 29.4 s

— Chiffres gravés 1, 2, 2, 3, 4 —
Question : Chiffres gravés 1, 2, 2, 3, 4
Référence : {"jeu": "v1.0-rc5 par défaut"}
Variante  : {"chiffres_graves": [1, 2, 2, 3, 4]}
Écart = variante - référence, en arbres au score officiel (seuil d'intérêt : 1.0 arbre)
- B3_ATTENTIF / fin anticipée avec bonus : +3.62 arbre(s), IC95 [+3.39 ; +3.86], réf. 32.62 | fins anticipées 23.7 % (-2.3) | 384 paires, 22.3 s | EFFET_POSITIF (PRECISION_ATTEINTE) | Éveil 0.0 -> 0.0 %, Sommeil 23.7 -> 21.35 %, les deux 0.0 -> 0.0 %
Robustesse : A_CONFIRMER (1 cellule(s), heuristique)
Traçabilité : commit e0b3bbe, PyPy 3.11.17, 768 parties, 22.3 s
Question : Chiffres gravés 1, 2, 2, 3, 4
Référence : {"jeu": "v1.0-rc5 par défaut"}
Variante  : {"chiffres_graves": [1, 2, 2, 3, 4]}
Écart = variante - référence, en arbres au score officiel (seuil d'intérêt : 1.0 arbre)
- B4_EXPERT / fin anticipée avec bonus : +3.24 arbre(s), IC95 [+2.73 ; +3.76], réf. 32.89 | fins anticipées 43.23 % (-1.8) | 384 paires, 94.9 s | EFFET_POSITIF (PLAFOND_DE_PAIRES) | Éveil 9.64 -> 11.98 %, Sommeil 33.07 -> 28.91 %, les deux 0.52 -> 0.52 %
Robustesse : A_CONFIRMER (1 cellule(s), recherche)
Traçabilité : commit e0b3bbe, PyPy 3.11.17, 768 parties, 95.0 s

Cause des défaites : 576 parties par bras, mêmes tables et mêmes tirages
Jeu : v1.0-rc5 par défaut ; variante : chiffres_graves=[1, 2, 2, 3, 4]
B3_ATTENTIF / jeu de base — sur 100 arbres au départ : 58.8 debout, 8.5 repoussés au Décompte, 1.5 restés souches, 15.1 retirés par une Percée, 16.0 retirés par une Coupe rase (score 67.4 % ; fins anticipées 25.2 % ; 6.8 tuiles bâties)
B3_ATTENTIF / jeu de base — sur 100 machines piochées (23.3 par partie) : 11.0 parées, 8.1 piégées, 6.1 altérées, 6.2 étouffées à l'Engagement, 12.6 étouffées par un Rêve, 0.1 étouffées par le Toucan, 0.9 captives de l'Anaconda, 45.0 Percées ordinaires, 9.9 Coupes rases
B3_ATTENTIF / jeu de base — bois retiré, sur 100 arbres au départ : Coupe rase au cœur 13.2, devant Le Patron 2.9, Bulldozer 13.3, Abatteuse 1.8 ; rangs 1 à 5 : 1.5 / 2.8 / 5.7 / 8.0 / 13.2 ; Tours 1 à 7 : 5.9 / 5.4 / 4.9 / 4.4 / 4.0 / 3.8 / 2.9
B3_ATTENTIF / jeu de base — cœurs tombés : 36.2 % des rayons, dont 25 % sans aucune défense, 25 % à un point de défense près, et 62 % sous la Tactique Au loin ; hors du cœur, 79 % des Percées frappent une parcelle sans défense
B3_ATTENTIF / variante — sur 100 arbres au départ : 65.7 debout, 9.1 repoussés au Décompte, 1.7 restés souches, 16.2 retirés par une Percée, 16.3 retirés par une Coupe rase (score 74.9 % ; fins anticipées 24.3 % ; 6.8 tuiles bâties)
B3_ATTENTIF / variante — sur 100 machines piochées (23.4 par partie) : 8.4 parées, 8.3 piégées, 6.1 altérées, 6.2 étouffées à l'Engagement, 12.7 étouffées par un Rêve, 0.1 étouffées par le Toucan, 0.9 captives de l'Anaconda, 47.2 Percées ordinaires, 10.2 Coupes rases
B3_ATTENTIF / variante — bois retiré, sur 100 arbres au départ : Coupe rase au cœur 12.9, devant Le Patron 3.3, Bulldozer 14.3, Abatteuse 1.9 ; rangs 1 à 5 : 1.3 / 4.6 / 5.7 / 7.9 / 12.9 ; Tours 1 à 7 : 6.4 / 5.6 / 4.9 / 4.4 / 4.2 / 3.9 / 3.1
B3_ATTENTIF / variante — cœurs tombés : 35.6 % des rayons, dont 25 % sans aucune défense, 25 % à un point de défense près, et 62 % sous la Tactique Au loin ; hors du cœur, 76 % des Percées frappent une parcelle sans défense
Écarts établis, B3_ATTENTIF / jeu de base -> B3_ATTENTIF / variante (au plus 10% de fausses découvertes) :
- score en % de forêt : +7.5 [+7.1 ; +7.9]
- debout : +6.9 [+6.5 ; +7.3]
- parées : -2.6 [-3.0 ; -2.2]
- Percées ordinaires : +2.2 [+1.7 ; +2.6]
- retirés au rang 2 : +1.8 [+1.6 ; +2.0]
- arbres couchés en souches par l'Abatteuse : +1.4 [+1.1 ; +1.6]
- retirés par une Percée : +1.1 [+0.8 ; +1.3]
- retirés par le Bulldozer : +1.0 [+0.8 ; +1.2]
- repoussés au Décompte : +0.6 [+0.4 ; +0.8]
- Percées hors du cœur par partie : +0.6 [+0.5 ; +0.7]
- retirés par une Coupe rase devant Le Patron, hors du cœur : +0.5 [+0.3 ; +0.6]
- retirés au Tour 1 : +0.5 [+0.4 ; +0.6]
- restés souches : +0.3 [+0.1 ; +0.5]
- retirés au Tour 2 : +0.3 [+0.2 ; +0.4]
- et 3 autres lignes établies, plus petites (JSON complet)
Traçabilité : commit e0b3bbe, PyPy 3.11.17, 1152 parties, 28.5 s

— Chiffres gravés 1, 1, 1, 2, 3 —
Question : Chiffres gravés 1, 1, 1, 2, 3
Référence : {"jeu": "v1.0-rc5 par défaut"}
Variante  : {"chiffres_graves": [1, 1, 1, 2, 3]}
Écart = variante - référence, en arbres au score officiel (seuil d'intérêt : 1.0 arbre)
- B3_ATTENTIF / fin anticipée avec bonus : -7.81 arbre(s), IC95 [-8.08 ; -7.55], réf. 33.04 | fins anticipées 26.43 % (+5.1) | 1536 paires, 55.0 s | EFFET_NEGATIF (PLAFOND_DE_PAIRES) | Éveil 0.46 -> 0.78 %, Sommeil 25.78 -> 30.73 %, les deux 0.2 -> 0.0 %
Robustesse : A_CONFIRMER (1 cellule(s), heuristique)
Traçabilité : commit e0b3bbe, PyPy 3.11.17, 3072 parties, 55.1 s
Question : Chiffres gravés 1, 1, 1, 2, 3
Référence : {"jeu": "v1.0-rc5 par défaut"}
Variante  : {"chiffres_graves": [1, 1, 1, 2, 3]}
Écart = variante - référence, en arbres au score officiel (seuil d'intérêt : 1.0 arbre)
- B4_EXPERT / fin anticipée avec bonus : -6.69 arbre(s), IC95 [-7.33 ; -6.05], réf. 32.89 | fins anticipées 43.23 % (+12.8) | 384 paires, 96.2 s | EFFET_NEGATIF (PLAFOND_DE_PAIRES) | Éveil 9.64 -> 8.33 %, Sommeil 33.07 -> 47.14 %, les deux 0.52 -> 0.52 %
Robustesse : A_CONFIRMER (1 cellule(s), recherche)
Traçabilité : commit e0b3bbe, PyPy 3.11.17, 768 parties, 96.3 s

Cause des défaites : 576 parties par bras, mêmes tables et mêmes tirages
Jeu : v1.0-rc5 par défaut ; variante : chiffres_graves=[1, 1, 1, 2, 3]
B3_ATTENTIF / jeu de base — sur 100 arbres au départ : 58.8 debout, 8.5 repoussés au Décompte, 1.5 restés souches, 15.1 retirés par une Percée, 16.0 retirés par une Coupe rase (score 67.4 % ; fins anticipées 25.2 % ; 6.8 tuiles bâties)
B3_ATTENTIF / jeu de base — sur 100 machines piochées (23.3 par partie) : 11.0 parées, 8.1 piégées, 6.1 altérées, 6.2 étouffées à l'Engagement, 12.6 étouffées par un Rêve, 0.1 étouffées par le Toucan, 0.9 captives de l'Anaconda, 45.0 Percées ordinaires, 9.9 Coupes rases
B3_ATTENTIF / jeu de base — bois retiré, sur 100 arbres au départ : Coupe rase au cœur 13.2, devant Le Patron 2.9, Bulldozer 13.3, Abatteuse 1.8 ; rangs 1 à 5 : 1.5 / 2.8 / 5.7 / 8.0 / 13.2 ; Tours 1 à 7 : 5.9 / 5.4 / 4.9 / 4.4 / 4.0 / 3.8 / 2.9
B3_ATTENTIF / jeu de base — cœurs tombés : 36.2 % des rayons, dont 25 % sans aucune défense, 25 % à un point de défense près, et 62 % sous la Tactique Au loin ; hors du cœur, 79 % des Percées frappent une parcelle sans défense
B3_ATTENTIF / variante — sur 100 arbres au départ : 46.0 debout, 5.5 repoussés au Décompte, 0.5 restés souches, 11.3 retirés par une Percée, 9.4 retirés par une Coupe rase (score 51.5 % ; fins anticipées 30.6 % ; 6.5 tuiles bâties)
B3_ATTENTIF / variante — sur 100 machines piochées (22.7 par partie) : 21.8 parées, 7.7 piégées, 5.9 altérées, 6.0 étouffées à l'Engagement, 11.5 étouffées par un Rêve, 0.1 étouffées par le Toucan, 0.8 captives de l'Anaconda, 38.4 Percées ordinaires, 7.8 Coupes rases
B3_ATTENTIF / variante — bois retiré, sur 100 arbres au départ : Coupe rase au cœur 8.1, devant Le Patron 1.3, Bulldozer 10.1, Abatteuse 1.2 ; rangs 1 à 5 : 1.6 / 2.9 / 3.1 / 5.1 / 8.1 ; Tours 1 à 7 : 3.3 / 3.7 / 3.1 / 3.1 / 2.7 / 2.7 / 2.1
B3_ATTENTIF / variante — cœurs tombés : 29.5 % des rayons, dont 38 % sans aucune défense, 38 % à un point de défense près, et 38 % sous la Tactique Au loin ; hors du cœur, 85 % des Percées frappent une parcelle sans défense
Écarts établis, B3_ATTENTIF / jeu de base -> B3_ATTENTIF / variante (au plus 10% de fausses découvertes) :
- score en % de forêt : -15.8 [-16.6 ; -15.1]
- debout : -12.8 [-13.6 ; -12.0]
- parées : +10.8 [+10.0 ; +11.5]
- arbres couchés en souches par l'Abatteuse : -6.8 [-7.2 ; -6.3]
- retirés par une Coupe rase : -6.7 [-7.3 ; -6.0]
- Percées ordinaires : -6.7 [-7.4 ; -5.9]
- cœurs tombés, en % des rayons : -6.7 [-8.4 ; -5.1]
- fins anticipées en % : +5.4 [+2.5 ; +8.3]
- retirés par une Coupe rase au cœur : -5.1 [-5.7 ; -4.6]
- retirés au rang 5 : -5.1 [-5.7 ; -4.6]
- retirés par une Percée : -3.8 [-4.2 ; -3.5]
- retirés par le Bulldozer : -3.3 [-3.6 ; -2.9]
- repoussés au Décompte : -3.0 [-3.4 ; -2.7]
- retirés au rang 4 : -2.9 [-3.3 ; -2.6]
- et 21 autres lignes établies, plus petites (JSON complet)
Traçabilité : commit e0b3bbe, PyPy 3.11.17, 1152 parties, 28.7 s

— Ordre de résolution au choix du joueur —
Question : Ordre de résolution au choix du joueur
Référence : {"jeu": "v1.0-rc5 par défaut"}
Variante  : {"auto_order_same_player": false}
Écart = variante - référence, en arbres au score officiel (seuil d'intérêt : 1.0 arbre)
- B3_ATTENTIF / fin anticipée avec bonus : +0.02 arbre(s), IC95 [-0.07 ; +0.11], réf. 32.85 | fins anticipées 21.88 % (+0.0) | 96 paires, 9.2 s | NEGLIGEABLE (PRECISION_ATTEINTE) | Éveil 0.0 -> 0.0 %, Sommeil 21.88 -> 21.88 %, les deux 0.0 -> 0.0 %
Robustesse : A_CONFIRMER (1 cellule(s), heuristique)
Traçabilité : commit e0b3bbe, PyPy 3.11.17, 192 parties, 9.3 s
Question : Ordre de résolution au choix du joueur
Référence : {"jeu": "v1.0-rc5 par défaut"}
Variante  : {"auto_order_same_player": false}
Écart = variante - référence, en arbres au score officiel (seuil d'intérêt : 1.0 arbre)
- B4_EXPERT / fin anticipée avec bonus : -0.10 arbre(s), IC95 [-0.27 ; +0.07], réf. 33.91 | fins anticipées 52.08 % (-2.1) | 96 paires, 38.1 s | NEGLIGEABLE (PRECISION_ATTEINTE) | Éveil 13.54 -> 13.54 %, Sommeil 38.54 -> 36.46 %, les deux 0.0 -> 0.0 %
Robustesse : A_CONFIRMER (1 cellule(s), recherche)
Traçabilité : commit e0b3bbe, PyPy 3.11.17, 192 parties, 38.2 s

Cause des défaites : 576 parties par bras, mêmes tables et mêmes tirages
Jeu : v1.0-rc5 par défaut ; variante : auto_order_same_player=false
B3_ATTENTIF / jeu de base — sur 100 arbres au départ : 58.8 debout, 8.5 repoussés au Décompte, 1.5 restés souches, 15.1 retirés par une Percée, 16.0 retirés par une Coupe rase (score 67.4 % ; fins anticipées 25.2 % ; 6.8 tuiles bâties)
B3_ATTENTIF / jeu de base — sur 100 machines piochées (23.3 par partie) : 11.0 parées, 8.1 piégées, 6.1 altérées, 6.2 étouffées à l'Engagement, 12.6 étouffées par un Rêve, 0.1 étouffées par le Toucan, 0.9 captives de l'Anaconda, 45.0 Percées ordinaires, 9.9 Coupes rases
B3_ATTENTIF / jeu de base — bois retiré, sur 100 arbres au départ : Coupe rase au cœur 13.2, devant Le Patron 2.9, Bulldozer 13.3, Abatteuse 1.8 ; rangs 1 à 5 : 1.5 / 2.8 / 5.7 / 8.0 / 13.2 ; Tours 1 à 7 : 5.9 / 5.4 / 4.9 / 4.4 / 4.0 / 3.8 / 2.9
B3_ATTENTIF / jeu de base — cœurs tombés : 36.2 % des rayons, dont 25 % sans aucune défense, 25 % à un point de défense près, et 62 % sous la Tactique Au loin ; hors du cœur, 79 % des Percées frappent une parcelle sans défense
B3_ATTENTIF / variante — sur 100 arbres au départ : 58.9 debout, 8.5 repoussés au Décompte, 1.5 restés souches, 15.1 retirés par une Percée, 16.0 retirés par une Coupe rase (score 67.5 % ; fins anticipées 25.3 % ; 6.8 tuiles bâties)
B3_ATTENTIF / variante — sur 100 machines piochées (23.2 par partie) : 11.0 parées, 8.1 piégées, 6.2 altérées, 6.2 étouffées à l'Engagement, 12.6 étouffées par un Rêve, 0.1 étouffées par le Toucan, 0.9 captives de l'Anaconda, 45.0 Percées ordinaires, 9.9 Coupes rases
B3_ATTENTIF / variante — bois retiré, sur 100 arbres au départ : Coupe rase au cœur 13.1, devant Le Patron 2.8, Bulldozer 13.3, Abatteuse 1.8 ; rangs 1 à 5 : 1.5 / 2.8 / 5.7 / 8.0 / 13.1 ; Tours 1 à 7 : 5.9 / 5.4 / 4.9 / 4.3 / 3.9 / 3.7 / 2.9
B3_ATTENTIF / variante — cœurs tombés : 36.1 % des rayons, dont 25 % sans aucune défense, 25 % à un point de défense près, et 62 % sous la Tactique Au loin ; hors du cœur, 79 % des Percées frappent une parcelle sans défense
Écarts établis, B3_ATTENTIF / jeu de base -> B3_ATTENTIF / variante : aucun
Traçabilité : commit e0b3bbe, PyPy 3.11.17, 1152 parties, 29.6 s
```

## Part de la chance

Durée : 633.7 s.

```text
Part de la chance : 160 tables (3, 4, 5, 6 joueurs ; NORMAL, DIFFICILE) × 4 pioches × 4 lancers de dés × 2 répliques
Jeu : v1.0-rc5 par défaut
B1_DEBUTANT : 37.9 % de forêt en moyenne (18.82 arbres), fins anticipées 0.0 %
- Chance, à table fixée : ±5.8 [5.4 ; 6.1] points de forêt d'une partie à l'autre, soit ±2.2 arbres à 3 joueurs, ±2.6 arbres à 4 joueurs, ±2.9 arbres à 5 joueurs, ±3.2 arbres à 6 joueurs
- D'où elle vient : pioche 45 % [37 ; 54], dés 7 % [3 ; 13], rencontre des deux 47 % [37 ; 58] ; si toute partie allait au Tour 7 : ±5.8 [5.4 ; 6.1] points
- Bruit propre au bot (même tirage rejoué) : ±6.3 [6.1 ; 6.5] points ; ce n'est pas de la chance
- Entre tables : 3 j. 37.4 %, 4 j. 37.3 %, 5 j. 38.0 %, 6 j. 38.7 % ; NORMAL 41.3 %, DIFFICILE 34.4 % ; à taille et difficulté égales, les compositions s'écartent de ±2.3 [1.7 ; 2.9] points
- Présence d'un Peuple (tables où il siège moins les autres, à taille et difficulté égales, en points) : MAMMIFERES +1.9 [+0.4 ; +3.3], REPTILES +0.2 [-1.4 ; +2.0], OISEAUX -1.7 [-3.0 ; +0.0], HUMAINS -2.2 [-3.7 ; -1.0], ENTITES +3.2 [+1.9 ; +4.5], INSECTES -1.7 [-3.1 ; -0.2]
B2_FAMILIAL : 41.0 % de forêt en moyenne (20.37 arbres), fins anticipées 1.2 %
- Chance, à table fixée : ±6.3 [5.9 ; 6.7] points de forêt d'une partie à l'autre, soit ±2.4 arbres à 3 joueurs, ±2.9 arbres à 4 joueurs, ±3.2 arbres à 5 joueurs, ±3.5 arbres à 6 joueurs
- D'où elle vient : pioche 48 % [41 ; 57], dés 11 % [5 ; 17], rencontre des deux 41 % [30 ; 49] ; si toute partie allait au Tour 7 : ±6.2 [5.8 ; 6.6] points
- Bruit propre au bot (même tirage rejoué) : ±7.4 [7.2 ; 7.7] points ; ce n'est pas de la chance
- Entre tables : 3 j. 40.1 %, 4 j. 40.9 %, 5 j. 41.2 %, 6 j. 41.8 % ; NORMAL 45.3 %, DIFFICILE 36.7 % ; à taille et difficulté égales, les compositions s'écartent de ±2.4 [1.8 ; 3.1] points
- Présence d'un Peuple (tables où il siège moins les autres, à taille et difficulté égales, en points) : MAMMIFERES -0.5 [-1.9 ; +1.2], REPTILES -0.4 [-2.3 ; +1.4], OISEAUX -2.7 [-4.1 ; -1.0], HUMAINS +2.1 [+0.7 ; +3.9], ENTITES +3.6 [+2.0 ; +5.1], INSECTES -2.2 [-3.8 ; -0.6]
B3_ATTENTIF : 66.4 % de forêt en moyenne (32.93 arbres), fins anticipées 24.3 %
- Chance, à table fixée : ±11.6 [11.1 ; 12.2] points de forêt d'une partie à l'autre, soit ±4.6 arbres à 3 joueurs, ±5.3 arbres à 4 joueurs, ±6.0 arbres à 5 joueurs, ±6.0 arbres à 6 joueurs
- D'où elle vient : pioche 42 % [37 ; 48], dés 5 % [2 ; 8], rencontre des deux 53 % [47 ; 59] ; si toute partie allait au Tour 7 : ±10.2 [9.8 ; 10.6] points
- Bruit propre au bot (même tirage rejoué) : ±0.0 [0.0 ; 0.0] points ; ce n'est pas de la chance
- Entre tables : 3 j. 64.8 %, 4 j. 67.2 %, 5 j. 66.8 %, 6 j. 66.7 % ; NORMAL 71.0 %, DIFFICILE 61.7 % ; à taille et difficulté égales, les compositions s'écartent de ±5.0 [4.1 ; 6.1] points
- Présence d'un Peuple (tables où il siège moins les autres, à taille et difficulté égales, en points) : MAMMIFERES -3.5 [-6.1 ; -1.0], REPTILES +5.6 [+2.6 ; +9.0], OISEAUX -1.9 [-4.8 ; +1.2], HUMAINS +6.1 [+3.7 ; +8.9], ENTITES -0.0 [-3.0 ; +3.0], INSECTES -6.3 [-9.0 ; -3.9]
B4_EXPERT : 66.2 % de forêt en moyenne (32.85 arbres), fins anticipées 44.9 %
- Chance, à table fixée : ±9.3 [8.7 ; 9.8] points de forêt d'une partie à l'autre, soit ±3.7 arbres à 3 joueurs, ±4.1 arbres à 4 joueurs, ±4.5 arbres à 5 joueurs, ±5.3 arbres à 6 joueurs
- D'où elle vient : pioche 57 % [50 ; 64], dés 9 % [4 ; 14], rencontre des deux 34 % [28 ; 41] ; si toute partie allait au Tour 7 : ±7.9 [7.5 ; 8.3] points
- Bruit propre au bot (même tirage rejoué) : ±8.7 [8.3 ; 9.1] points ; ce n'est pas de la chance
- Entre tables : 3 j. 64.2 %, 4 j. 67.2 %, 5 j. 66.8 %, 6 j. 66.5 % ; NORMAL 72.1 %, DIFFICILE 60.3 % ; à taille et difficulté égales, les compositions s'écartent de ±5.5 [4.5 ; 6.5] points
- Présence d'un Peuple (tables où il siège moins les autres, à taille et difficulté égales, en points) : MAMMIFERES -5.2 [-7.7 ; -2.5], REPTILES +3.4 [+0.5 ; +6.6], OISEAUX -4.2 [-7.4 ; -1.1], HUMAINS +8.5 [+5.8 ; +10.9], ENTITES +3.9 [+0.8 ; +7.1], INSECTES -6.5 [-9.5 ; -4.0]
Entre niveaux, sur les mêmes tables et les mêmes tirages :
- B1_DEBUTANT -> B2_FAMILIAL : +3.1 points de forêt [+2.7 ; +3.6] (+1.55 arbres), soit 0.51 fois la chance d'une partie ; B2_FAMILIAL fait mieux dans 59 % [58 ; 60] des parties séparées (61.4 % sur le même tirage) ; 138 partie(s) par équipe pour voir l'écart 4 fois sur 5
- B2_FAMILIAL -> B3_ATTENTIF : +25.4 points de forêt [+24.5 ; +26.4] (+12.57 arbres), soit 2.71 fois la chance d'une partie ; B3_ATTENTIF fait mieux dans 95 % [94 ; 96] des parties séparées (97.0 % sur le même tirage) ; 3 partie(s) par équipe pour voir l'écart 4 fois sur 5
- B3_ATTENTIF -> B4_EXPERT : -0.2 points de forêt [-1.0 ; +0.5] (-0.08 arbres), soit -0.02 fois la chance d'une partie ; B4_EXPERT fait mieux dans 49 % [47 ; 51] des parties séparées (48.9 % sur le même tirage) ; 58793 partie(s) par équipe pour voir l'écart 4 fois sur 5
- Part de chance sur cette échelle : 29 % [27 ; 31] de la variance du score (le reste est le niveau des joueurs) ; 1 palier(s) d'au moins une fois la chance
Traçabilité : commit 0abc606, PyPy 3.11.17, 20480 parties, 633.7 s
```

## Synergies entre tuiles

Durée : 2424.9 s.

```text
Synergies entre tuiles, bot B3_ATTENTIF. Indice = score avec les deux pouvoirs, moins chacun seul, plus aucun des deux, en arbres (positif : synergie ; négatif : redondance)
Jeu : v1.0-rc5 par défaut
Dépistage dans le jeu complet : 1728 blocs (une table, un tirage) ; 435 paires jugées sur 435 vues, précision médiane ±0.4 arbre(s)
Synergies établies (taux de fausses découvertes 10 %) :
- #14 Le Téju × #17 Le Bivouac des Légionnaires : +0.53 [+0.31 ; +0.74] (519 blocs)
- #09 L'Anaconda vert × #19 La Ruche des Mélipones : +0.98 [+0.35 ; +1.62] (128 blocs)
- #08 Le Boto × #15 Le Colibri : +0.42 [+0.15 ; +0.69] (155 blocs)
Redondances établies (taux de fausses découvertes 10 %) :
- #22 Le Rêve de l'Activiste × #23 Le Rêve de la Cheffe : -2.55 [-3.51 ; -1.58] (132 blocs)
- #06 L'Iguane vert × #18 Le Guêpier des Hautes Cimes : -1.65 [-2.50 ; -0.79] (128 blocs)
- #06 L'Iguane vert × #17 Le Bivouac des Légionnaires : -1.83 [-2.83 ; -0.83] (128 blocs)
- #04 La Harpie féroce × #06 L'Iguane vert : -1.40 [-2.24 ; -0.57] (131 blocs)
- #09 L'Anaconda vert × #21 Le Rêve de la Guerrière : -0.87 [-1.40 ; -0.34] (129 blocs)
- #09 L'Anaconda vert × #22 Le Rêve de l'Activiste : -0.55 [-0.89 ; -0.21] (519 blocs)
- #04 La Harpie féroce × #21 Le Rêve de la Guerrière : -1.67 [-2.69 ; -0.64] (129 blocs)
- #06 L'Iguane vert × #16 La Termitière-Cathédrale : -1.26 [-2.03 ; -0.48] (156 blocs)
- … et 2 autre(s), dans le fichier de sortie
Pistes les plus fortes, non établies :
- #14 Le Téju × #16 La Termitière-Cathédrale : +0.34 [+0.11 ; +0.57] (131 blocs)
- #21 Le Rêve de la Guerrière × #23 Le Rêve de la Cheffe : -1.35 [-2.28 ; -0.42] (129 blocs)
- #08 Le Boto × #12 L'Ibijau : +0.84 [+0.24 ; +1.44] (128 blocs)
- #02 Le Jaguar × #12 L'Ibijau : +0.81 [+0.23 ; +1.39] (153 blocs)
Valeur des pouvoirs dans le jeu complet : les plus utiles #23 Le Rêve de la Cheffe +1.8, #04 La Harpie féroce +1.8, #17 Le Bivouac des Légionnaires +1.8 ; les moins utiles #19 La Ruche des Mélipones -0.6, #16 La Termitière-Cathédrale -0.7, #07 Le Tapir -0.8
Tous les pouvoirs d'une table valent ensemble +7.16 [+6.88 ; +7.44] arbre(s) ; retirés un par un du jeu complet, ils coûtent au total +2.78 [+2.07 ; +3.49] ; écart -4.38 [-5.00 ; -3.76] : redondance d'ensemble (quand un pouvoir manque, les autres le remplacent en partie)
Plan 2 × 2 dans le jeu complet, sur des tirages neufs :
- #22 Le Rêve de l'Activiste × #23 Le Rêve de la Cheffe : -2.23 [-3.01 ; -1.45] arbre(s), 192 blocs (16 tables possibles) | REDONDANCE
- #14 Le Téju × #17 Le Bivouac des Légionnaires : +0.31 [-0.01 ; +0.63] arbre(s), 192 blocs (64 tables possibles) | NEGLIGEABLE
- #06 L'Iguane vert × #18 Le Guêpier des Hautes Cimes : -1.08 [-1.71 ; -0.45] arbre(s), 192 blocs (16 tables possibles) | REDONDANCE
- #06 L'Iguane vert × #17 Le Bivouac des Légionnaires : -1.18 [-1.85 ; -0.52] arbre(s), 192 blocs (16 tables possibles) | REDONDANCE
- #04 La Harpie féroce × #06 L'Iguane vert : -1.05 [-1.76 ; -0.34] arbre(s), 192 blocs (16 tables possibles) | REDONDANCE
- #09 L'Anaconda vert × #21 Le Rêve de la Guerrière : -0.22 [-0.68 ; +0.24] arbre(s), 192 blocs (16 tables possibles) | NEGLIGEABLE
- #09 L'Anaconda vert × #22 Le Rêve de l'Activiste : -0.60 [-1.15 ; -0.04] arbre(s), 192 blocs (64 tables possibles) | REDONDANCE
- #04 La Harpie féroce × #21 Le Rêve de la Guerrière : -0.69 [-1.48 ; +0.10] arbre(s), 192 blocs (16 tables possibles) | INDETERMINE
- #06 L'Iguane vert × #16 La Termitière-Cathédrale : -1.12 [-1.83 ; -0.42] arbre(s), 192 blocs (22 tables possibles) | REDONDANCE
- #07 Le Tapir × #08 Le Boto : -0.66 [-1.29 ; -0.02] arbre(s), 192 blocs (16 tables possibles) | REDONDANCE
- #02 Le Jaguar × #16 La Termitière-Cathédrale : -0.31 [-1.07 ; +0.45] arbre(s), 192 blocs (16 tables possibles) | INDETERMINE
- #09 L'Anaconda vert × #19 La Ruche des Mélipones : +0.15 [-0.51 ; +0.81] arbre(s), 192 blocs (16 tables possibles) | NEGLIGEABLE
Traçabilité : commit 396044c, PyPy 3.11.17, 94752 parties, 576.3 s

Synergies entre tuiles, bot B4_EXPERT. Indice = score avec les deux pouvoirs, moins chacun seul, plus aucun des deux, en arbres (positif : synergie ; négatif : redondance)
Jeu : v1.0-rc5 par défaut
Dépistage dans le jeu complet : 576 blocs (une table, un tirage) ; 435 paires jugées sur 435 vues, précision médiane ±0.85 arbre(s)
Synergies établies : aucune
Redondances établies : aucune
Pistes les plus fortes, non établies :
- #06 L'Iguane vert × #23 Le Rêve de la Cheffe : +1.59 [+0.56 ; +2.63] (44 blocs)
- #22 Le Rêve de l'Activiste × #30 Le Tisseur de Lucioles : +1.63 [+0.47 ; +2.78] (51 blocs)
- #04 La Harpie féroce × #22 Le Rêve de l'Activiste : +0.85 [+0.23 ; +1.47] (52 blocs)
- #18 Le Guêpier des Hautes Cimes × #30 Le Tisseur de Lucioles : +1.75 [+0.46 ; +3.04] (44 blocs)
Valeur des pouvoirs dans le jeu complet : les plus utiles #23 Le Rêve de la Cheffe +2.9, #21 Le Rêve de la Guerrière +2.6, #25 Le Rêve de la Petite Fille +1.8 ; les moins utiles #10 La Matamata -0.3, #17 Le Bivouac des Légionnaires -0.5, #18 Le Guêpier des Hautes Cimes -0.6
Tous les pouvoirs d'une table valent ensemble +2.34 [+1.82 ; +2.86] arbre(s) ; retirés un par un du jeu complet, ils coûtent au total +3.77 [+2.08 ; +5.46] ; écart +1.43 [-0.02 ; +2.88] : ni complémentarité ni redondance d'ensemble établie
Plan 2 × 2 dans le jeu complet, sur des tirages neufs :
- #06 L'Iguane vert × #23 Le Rêve de la Cheffe : -0.05 [-0.55 ; +0.45] arbre(s), 96 blocs (16 tables possibles) | NEGLIGEABLE
- #22 Le Rêve de l'Activiste × #30 Le Tisseur de Lucioles : -0.11 [-0.99 ; +0.76] arbre(s), 96 blocs (22 tables possibles) | NEGLIGEABLE
- #04 La Harpie féroce × #22 Le Rêve de l'Activiste : +0.02 [-0.63 ; +0.67] arbre(s), 96 blocs (22 tables possibles) | NEGLIGEABLE
- #18 Le Guêpier des Hautes Cimes × #30 Le Tisseur de Lucioles : +0.04 [-0.55 ; +0.63] arbre(s), 96 blocs (16 tables possibles) | NEGLIGEABLE
- #05 Le Toucan toco × #18 Le Guêpier des Hautes Cimes : +0.15 [-0.48 ; +0.78] arbre(s), 96 blocs (16 tables possibles) | NEGLIGEABLE
- #18 Le Guêpier des Hautes Cimes × #28 Le Siffleur des Brumes : -0.44 [-1.65 ; +0.78] arbre(s), 96 blocs (16 tables possibles) | INDETERMINE
Traçabilité : commit 396044c, PyPy 3.11.17, 30816 parties, 1848.6 s
```

## Apport de chaque Peuple

Durée : 465.2 s.

```text
Apport de chaque Peuple : 384 blocs (une table, un tirage, toutes les équipes mixtes B3_ATTENTIF / B1_DEBUTANT)
Jeu : v1.0-rc5 par défaut
Équipe toute forte : 65.9 % de forêt ; toute neutre : 37.9 % ; gain à partager : +13.89 [+13.15 ; +14.63] arbres par table
Peuple | apport de son jeu, en arbres [IC95] | poids (1 = part équitable) | écart à la part équitable | pouvoirs de ses tuiles | arbres debout sur son rayon (sur 11)
Humains | +7.76 [+7.34 ; +8.17] | 2.33 | +4.43 [+4.08 ; +4.78] | +2.04 [+1.44 ; +2.64] | 6.82
Reptiles | +3.33 [+3.05 ; +3.61] | 1.03 | +0.09 [-0.16 ; +0.34] | +0.43 [+0.09 ; +0.78] | 7.44
Insectes | +2.55 [+2.26 ; +2.85] | 0.87 | -0.40 [-0.64 ; -0.15] | +0.37 [-0.26 ; +1.00] | 5.23
Entites | +1.96 [+1.71 ; +2.20] | 0.64 | -1.08 [-1.31 ; -0.86] | +0.32 [+0.03 ; +0.60] | 6.74
Oiseaux | +1.83 [+1.58 ; +2.07] | 0.61 | -1.18 [-1.41 ; -0.95] | +0.39 [-0.01 ; +0.78] | 5.11
Mammiferes | +1.11 [+0.88 ; +1.34] | 0.38 | -1.84 [-2.05 ; -1.63] | +0.19 [-0.28 ; +0.67] | 6.42
Bien jouer à deux, moins la somme des deux : entre voisins +0.46 [+0.32 ; +0.60] arbre(s) ; sur les tables de 4 à 6 joueurs, seules à avoir des joueurs éloignés : entre voisins +0.37 [+0.23 ; +0.52], entre éloignés +0.22 [+0.09 ; +0.35] (positif : les deux se renforcent ; négatif : l'un compense l'autre)
Traçabilité : commit fc7bbfe, PyPy 3.11.17, 13248 parties, 62.1 s

Apport de chaque Peuple : 384 blocs (une table, un tirage, toutes les équipes mixtes B3_ATTENTIF / B2_FAMILIAL)
Jeu : v1.0-rc5 par défaut
Équipe toute forte : 65.9 % de forêt ; toute neutre : 39.9 % ; gain à partager : +12.85 [+12.12 ; +13.58] arbres par table
Peuple | apport de son jeu, en arbres [IC95] | poids (1 = part équitable) | écart à la part équitable | pouvoirs de ses tuiles | arbres debout sur son rayon (sur 11)
Humains | +4.53 [+4.10 ; +4.96] | 1.52 | +1.54 [+1.18 ; +1.91] | +2.04 [+1.44 ; +2.64] | 6.82
Reptiles | +3.27 [+2.99 ; +3.55] | 1.1 | +0.29 [+0.04 ; +0.54] | +0.43 [+0.09 ; +0.78] | 7.44
Insectes | +2.74 [+2.45 ; +3.03] | 0.99 | -0.02 [-0.26 ; +0.22] | +0.37 [-0.26 ; +1.00] | 5.23
Entites | +2.59 [+2.28 ; +2.89] | 0.92 | -0.24 [-0.50 ; +0.02] | +0.32 [+0.03 ; +0.60] | 6.74
Oiseaux | +2.13 [+1.86 ; +2.41] | 0.75 | -0.70 [-0.94 ; -0.47] | +0.39 [-0.01 ; +0.78] | 5.11
Mammiferes | +1.88 [+1.58 ; +2.18] | 0.69 | -0.86 [-1.12 ; -0.60] | +0.19 [-0.28 ; +0.67] | 6.42
Bien jouer à deux, moins la somme des deux : entre voisins -1.05 [-1.21 ; -0.90] arbre(s) ; sur les tables de 4 à 6 joueurs, seules à avoir des joueurs éloignés : entre voisins -0.97 [-1.13 ; -0.82], entre éloignés -0.87 [-1.02 ; -0.73] (positif : les deux se renforcent ; négatif : l'un compense l'autre)
Traçabilité : commit fc7bbfe, PyPy 3.11.17, 13248 parties, 84.7 s

Apport de chaque Peuple : 384 blocs (une table, un tirage, toutes les équipes mixtes B3_ATTENTIF / B0_UNIFORME)
Jeu : v1.0-rc5 par défaut
Équipe toute forte : 65.9 % de forêt ; toute neutre : 33.0 % ; gain à partager : +16.29 [+15.53 ; +17.05] arbres par table
Peuple | apport de son jeu, en arbres [IC95] | poids (1 = part équitable) | écart à la part équitable | pouvoirs de ses tuiles | arbres debout sur son rayon (sur 11)
Humains | +7.04 [+6.66 ; +7.43] | 1.83 | +3.20 [+2.88 ; +3.52] | +2.04 [+1.44 ; +2.64] | 6.82
Reptiles | +4.17 [+3.89 ; +4.45] | 1.11 | +0.41 [+0.17 ; +0.66] | +0.43 [+0.09 ; +0.78] | 7.44
Oiseaux | +2.81 [+2.53 ; +3.09] | 0.78 | -0.80 [-1.06 ; -0.55] | +0.39 [-0.01 ; +0.78] | 5.11
Mammiferes | +2.73 [+2.44 ; +3.02] | 0.78 | -0.78 [-1.01 ; -0.54] | +0.19 [-0.28 ; +0.67] | 6.42
Insectes | +2.65 [+2.36 ; +2.94] | 0.77 | -0.81 [-1.06 ; -0.57] | +0.37 [-0.26 ; +1.00] | 5.23
Entites | +2.32 [+2.07 ; +2.57] | 0.66 | -1.22 [-1.45 ; -0.99] | +0.32 [+0.03 ; +0.60] | 6.74
Bien jouer à deux, moins la somme des deux : entre voisins -0.49 [-0.64 ; -0.33] arbre(s) ; sur les tables de 4 à 6 joueurs, seules à avoir des joueurs éloignés : entre voisins -0.49 [-0.64 ; -0.33], entre éloignés -0.48 [-0.62 ; -0.33] (positif : les deux se renforcent ; négatif : l'un compense l'autre)
Traçabilité : commit fc7bbfe, PyPy 3.11.17, 13248 parties, 62.8 s

Apport de chaque Peuple : 192 blocs (une table, un tirage, toutes les équipes mixtes B4_EXPERT / B1_DEBUTANT)
Jeu : v1.0-rc5 par défaut
Équipe toute forte : 67.4 % de forêt ; toute neutre : 38.5 % ; gain à partager : +14.34 [+13.23 ; +15.45] arbres par table
Peuple | apport de son jeu, en arbres [IC95] | poids (1 = part équitable) | écart à la part équitable | pouvoirs de ses tuiles | arbres debout sur son rayon (sur 11)
Humains | +6.89 [+6.31 ; +7.48] | 2.03 | +3.50 [+3.03 ; +3.97] | +4.78 [+3.66 ; +5.90] | 6.55
Reptiles | +4.17 [+3.69 ; +4.65] | 1.28 | +0.92 [+0.49 ; +1.34] | +0.34 [-0.24 ; +0.92] | 7.6
Entites | +2.86 [+2.46 ; +3.27] | 0.88 | -0.41 [-0.76 ; -0.05] | +2.31 [+1.39 ; +3.23] | 7.67
Insectes | +2.09 [+1.72 ; +2.46] | 0.69 | -0.94 [-1.29 ; -0.59] | -0.66 [-1.75 ; +0.42] | 5.27
Mammiferes | +1.58 [+1.17 ; +1.98] | 0.51 | -1.53 [-1.91 ; -1.16] | -0.10 [-0.64 ; +0.43] | 7.2
Oiseaux | +1.51 [+1.11 ; +1.91] | 0.49 | -1.54 [-1.87 ; -1.21] | +0.06 [-0.40 ; +0.52] | 4.77
Bien jouer à deux, moins la somme des deux : entre voisins +0.55 [+0.33 ; +0.78] arbre(s) ; sur les tables de 4 à 6 joueurs, seules à avoir des joueurs éloignés : entre voisins +0.43 [+0.20 ; +0.67], entre éloignés +0.42 [+0.20 ; +0.63] (positif : les deux se renforcent ; négatif : l'un compense l'autre)
Traçabilité : commit fc7bbfe, PyPy 3.11.17, 6624 parties, 255.5 s
```

## Enjeu des décisions

Durée : 323.2 s.

```text
Enjeu des décisions, bot B3_ATTENTIF : 384 blocs (une table, un tirage, 15 parties)
Jeu : v1.0-rc5 par défaut
Score de base : 33.36 arbres. Perte = arbres perdus quand toute la table joue ce type de décision au hasard, toute la partie
type de décision | décisions réelles par partie | perte en arbres [IC95] | parties changées % | perte par décision
2e pose | 20.4 | 14.67 [13.93 ; 15.40] | 100.0 | 0.719
1re pose | 28.5 | 2.80 [2.29 ; 3.32] | 91.7 | 0.098
choix d'un pouvoir ou d'une cible | 10.1 | 2.58 [2.16 ; 3.00] | 81.2 | 0.256
Accalmie | 11.8 | 1.46 [0.87 ; 2.05] | 88.3 | 0.124
dé des Oiseaux | 3.3 | 0.72 [0.48 ; 0.97] | 45.3 | 0.222
ordre de résolution | 0.0 | 0.00 [0.00 ; 0.00] | 0.0 | —
Toutes les décisions d'un seul tour au hasard, parmi les parties qui atteignent ce tour (leur part) : T1 5.7 (100 %), T2 3.4 (100 %), T3 3.1 (98 %), T4 2.2 (93 %), T5 2.1 (88 %), T6 1.5 (79 %), T7 1.2 (73 %)
Tout au hasard, toute la partie : 16.75 [15.99 ; 17.51] arbres
Traçabilité : commit 0abc606, PyPy 3.11.17, 5760 parties, 69.1 s

Enjeu des décisions, bot B4_EXPERT : 192 blocs (une table, un tirage, 15 parties)
Jeu : v1.0-rc5 par défaut
Score de base : 32.74 arbres. Perte = arbres perdus quand toute la table joue ce type de décision au hasard, toute la partie
type de décision | décisions réelles par partie | perte en arbres [IC95] | parties changées % | perte par décision
2e pose | 16.4 | 11.41 [10.37 ; 12.44] | 100.0 | 0.697
1re pose | 25.9 | 2.75 [1.88 ; 3.62] | 88.5 | 0.106
choix d'un pouvoir ou d'une cible | 3.3 | 1.05 [0.42 ; 1.67] | 66.7 | 0.315
Accalmie | 11.3 | 0.90 [0.01 ; 1.79] | 85.4 | 0.080
dé des Oiseaux | 3.0 | 0.89 [0.45 ; 1.34] | 43.2 | 0.300
ordre de résolution | 0.0 | 0.00 [0.00 ; 0.00] | 0.0 | —
Toutes les décisions d'un seul tour au hasard, parmi les parties qui atteignent ce tour (leur part) : T1 6.5 (100 %), T2 3.2 (100 %), T3 2.5 (92 %), T4 2.3 (84 %), T5 1.6 (75 %), T6 1.2 (68 %), T7 0.4 (56 %)
Tout au hasard, toute la partie : 16.26 [15.09 ; 17.43] arbres
Traçabilité : commit 0abc606, PyPy 3.11.17, 2880 parties, 254.1 s
```

## Usage des pions

Durée : 289.1 s.

```text
Usage des pions, bot B3_ATTENTIF : 384 blocs (une table, un tirage, 19 parties)
Jeu : v1.0-rc5 par défaut
Partie de base : 33.08 arbres, 6.7 tuiles bâties, 21.9 % de fins anticipées
1re vague (29.2 poses par partie) : un Rêve actif 52 %, son propre rayon 32 %, un Gardien actif 16 % ; avec le Duel 0 %, avec le Tambour 12 %
2e vague (20.9 poses par partie) : un Gardien à construire 29 %, un Nid à construire 19 %, le rayon d'un autre 16 %, un Rêve actif 12 %, un Rêve à construire 12 %, un Gardien actif 8 %, son propre rayon 4 %, un sanctuaire 0 % ; avec le Duel 2 %, avec le Tambour 13 %
Accalmie (12.2 choix par partie) : S'infiltrer 46 %, ne rien faire 28 %, Tendre un Piège 14 %, Enraciner 12 %
Par Peuple, les trois premiers lieux de la 1re vague / de la 2e vague :
  MAMMIFERES : un Rêve actif 43 %, son propre rayon 32 %, un Gardien actif 25 % / un Gardien à construire 38 %, un Nid à construire 21 %, le rayon d'un autre 18 %
  REPTILES : un Rêve actif 44 %, son propre rayon 30 %, un Gardien actif 26 % / un Gardien à construire 43 %, un Nid à construire 18 %, le rayon d'un autre 16 %
  OISEAUX : un Rêve actif 44 %, son propre rayon 31 %, un Gardien actif 25 % / un Gardien à construire 36 %, un Nid à construire 22 %, le rayon d'un autre 16 %
  HUMAINS : un Rêve actif 73 %, son propre rayon 24 %, un Gardien actif 3 % / un Rêve à construire 57 %, un Rêve actif 22 %, le rayon d'un autre 8 %
  ENTITES : un Rêve actif 53 %, son propre rayon 34 %, un Gardien actif 13 % / un Gardien à construire 29 %, un Nid à construire 21 %, un Rêve actif 17 %
  INSECTES : un Rêve actif 54 %, son propre rayon 41 %, un Gardien actif 6 % / un Nid à construire 38 %, un Gardien à construire 21 %, le rayon d'un autre 20 %
Privation (toute la table joue sans cet usage ; perte en arbres, positive si l'usage sert) :
usage retiré | perte [IC95] | parties changées % | tuiles bâties | fins anticipées %
aucun chantier : plus rien ne se construit | 11.64 [10.99 ; 12.29] | 99.0 | 0.0 | 0.0
on ne construit que des Nids | 7.50 [6.87 ; 8.12] | 93.2 | 1.5 | 0.3
on ne construit que des Gardiens | 5.79 [5.15 ; 6.43] | 92.7 | 4.4 | 1.8
aucun Rêve construit | 4.66 [4.11 ; 5.20] | 77.9 | 5.0 | 1.6
personne sur un Rêve actif | 4.66 [4.14 ; 5.19] | 78.4 | 6.8 | 1.8
sans le Tambour | 4.49 [3.97 ; 5.01] | 71.1 | 5.4 | 2.6 | tables avec HUMAINS : 5.99 [5.38 ; 6.59]
1re pose en forêt seulement | 4.15 [3.60 ; 4.70] | 85.7 | 6.1 | 4.7
personne sur un Gardien actif | 2.01 [1.60 ; 2.42] | 69.0 | 6.8 | 19.8
aucune Infiltration | 1.59 [1.00 ; 2.19] | 93.8 | 7.6 | 35.2
aucun Piège tendu | 0.67 [0.32 ; 1.03] | 60.2 | 6.2 | 21.9 | tables avec REPTILES : 0.90 [0.43 ; 1.37]
aucun Nid construit | 0.63 [0.18 ; 1.08] | 70.1 | 6.8 | 24.0
on ne construit que des Rêves | 0.57 [-0.11 ; 1.25] (non établi) | 90.6 | 3.3 | 50.5
sans le Duel | 0.40 [0.24 ; 0.55] | 26.0 | 6.7 | 20.8 | tables avec MAMMIFERES : 0.52 [0.32 ; 0.73]
aucun Enracinement choisi (celui de fin de Tour 7 reste automatique) | 0.33 [0.10 ; 0.55] | 49.2 | 6.7 | 20.1
2e pose jamais sur son propre rayon | 0.22 [0.05 ; 0.39] | 23.7 | 6.8 | 21.1
aucun Gardien construit | 0.09 [-0.41 ; 0.59] (non établi) | 78.9 | 4.7 | 36.7
2e pose jamais dans la forêt d'un autre | 0.07 [-0.22 ; 0.36] (non établi) | 51.6 | 6.9 | 26.0
personne sur un sanctuaire | 0.02 [-0.00 ; 0.04] (non établi) | 1.8 | 6.7 | 20.6
Traçabilité : commit 396044c, PyPy 3.11.17, 7296 parties, 67.0 s

Usage des pions, bot B4_EXPERT : 192 blocs (une table, un tirage, 19 parties)
Jeu : v1.0-rc5 par défaut
Partie de base : 32.82 arbres, 4.8 tuiles bâties, 43.2 % de fins anticipées
1re vague (26.4 poses par partie) : son propre rayon 55 %, un Rêve actif 43 %, un sanctuaire 2 %, un Gardien actif 1 % ; avec le Duel 2 %, avec le Tambour 6 %
2e vague (16.9 poses par partie) : le rayon d'un autre 31 %, un Gardien à construire 18 %, un Rêve à construire 17 %, un Nid à construire 16 %, un Rêve actif 9 %, son propre rayon 7 %, un Gardien actif 2 %, un sanctuaire 1 % ; avec le Duel 2 %, avec le Tambour 10 %
Accalmie (11.4 choix par partie) : S'infiltrer 63 %, Tendre un Piège 17 %, Enraciner 16 %, ne rien faire 4 %
Par Peuple, les trois premiers lieux de la 1re vague / de la 2e vague :
  MAMMIFERES : son propre rayon 62 %, un Rêve actif 38 %, un Gardien actif 1 % / le rayon d'un autre 28 %, un Gardien à construire 22 %, son propre rayon 18 %
  REPTILES : son propre rayon 58 %, un Rêve actif 38 %, un sanctuaire 2 % / le rayon d'un autre 30 %, un Gardien à construire 24 %, un Nid à construire 16 %
  OISEAUX : son propre rayon 58 %, un Rêve actif 38 %, un sanctuaire 3 % / le rayon d'un autre 33 %, un Gardien à construire 23 %, un Nid à construire 16 %
  HUMAINS : un Rêve actif 56 %, son propre rayon 42 %, un sanctuaire 1 % / un Rêve à construire 50 %, un Rêve actif 17 %, le rayon d'un autre 16 %
  ENTITES : son propre rayon 50 %, un Rêve actif 48 %, un sanctuaire 2 % / le rayon d'un autre 41 %, un Rêve à construire 21 %, un Nid à construire 13 %
  INSECTES : son propre rayon 58 %, un Rêve actif 38 %, un sanctuaire 4 % / le rayon d'un autre 37 %, un Nid à construire 27 %, un Gardien à construire 14 %
Privation (toute la table joue sans cet usage ; perte en arbres, positive si l'usage sert) :
usage retiré | perte [IC95] | parties changées % | tuiles bâties | fins anticipées %
aucun chantier : plus rien ne se construit | 9.55 [8.59 ; 10.50] | 96.9 | 0.0 | 0.0
on ne construit que des Nids | 7.64 [6.72 ; 8.55] | 93.8 | 1.4 | 4.2
on ne construit que des Gardiens | 6.76 [5.75 ; 7.76] | 93.2 | 2.8 | 17.2
personne sur un Rêve actif | 6.31 [5.35 ; 7.26] | 82.3 | 4.9 | 10.9
aucun Rêve construit | 5.61 [4.70 ; 6.53] | 84.4 | 3.3 | 22.4
1re pose en forêt seulement | 5.31 [4.42 ; 6.20] | 85.9 | 4.5 | 13.0
sans le Tambour | 2.45 [1.73 ; 3.17] | 62.5 | 4.1 | 30.2 | tables avec HUMAINS : 3.27 [2.35 ; 4.19]
aucune Infiltration | 1.82 [0.73 ; 2.92] | 92.7 | 5.4 | 50.0
aucun Piège tendu | 1.65 [0.96 ; 2.33] | 57.8 | 4.7 | 40.1 | tables avec REPTILES : 2.18 [1.28 ; 3.07]
2e pose jamais dans la forêt d'un autre | 1.49 [0.70 ; 2.29] | 78.1 | 5.0 | 37.0
sans le Duel | 1.02 [0.42 ; 1.61] | 40.1 | 5.0 | 39.6 | tables avec MAMMIFERES : 1.35 [0.57 ; 2.14]
on ne construit que des Rêves | 0.44 [-0.50 ; 1.39] (non établi) | 88.0 | 3.2 | 46.4
personne sur un sanctuaire | 0.30 [0.12 ; 0.49] | 16.1 | 4.9 | 32.3
2e pose jamais sur son propre rayon | 0.25 [-0.09 ; 0.59] (non établi) | 35.9 | 4.9 | 42.7
personne sur un Gardien actif | 0.20 [-0.09 ; 0.50] (non établi) | 21.4 | 4.8 | 40.6
aucun Enracinement choisi (celui de fin de Tour 7 reste automatique) | -0.31 [-0.74 ; 0.12] (non établi) | 52.1 | 4.9 | 33.3
aucun Nid construit | -0.36 [-1.12 ; 0.40] (non établi) | 61.5 | 4.6 | 45.8
aucun Gardien construit | -0.55 [-1.35 ; 0.25] (non établi) | 78.1 | 4.1 | 40.1
Traçabilité : commit 396044c, PyPy 3.11.17, 3648 parties, 222.2 s
```

## Cause des défaites

Durée : 128.6 s.

```text
Cause des défaites : 768 parties par bras, mêmes tables et mêmes tirages
Jeu : v1.0-rc5 par défaut
B1_DEBUTANT — sur 100 arbres au départ : 38.2 debout, 0.0 repoussés au Décompte, 10.1 restés souches, 23.1 retirés par une Percée, 28.5 retirés par une Coupe rase (score 38.2 % ; fins anticipées 0.0 % ; 0.0 tuiles bâties)
B1_DEBUTANT — sur 100 machines piochées (26.5 par partie) : 20.8 parées, 5.5 piégées, 2.8 altérées, 55.7 Percées ordinaires, 15.2 Coupes rases
B1_DEBUTANT — bois retiré, sur 100 arbres au départ : Coupe rase au cœur 24.2, devant Le Patron 4.3, Bulldozer 19.2, Abatteuse 3.9 ; rangs 1 à 5 : 1.5 / 2.8 / 8.2 / 14.9 / 24.2 ; Tours 1 à 7 : 4.3 / 6.9 / 9.1 / 9.1 / 8.4 / 7.3 / 6.6
B1_DEBUTANT — cœurs tombés : 66.6 % des rayons, dont 7 % sans aucune défense, 40 % à un point de défense près, et 47 % sous la Tactique Au loin ; hors du cœur, 66 % des Percées frappent une parcelle sans défense
B2_FAMILIAL — sur 100 arbres au départ : 39.9 debout, 1.1 repoussés au Décompte, 9.3 restés souches, 23.3 retirés par une Percée, 26.4 retirés par une Coupe rase (score 41.0 % ; fins anticipées 1.0 % ; 1.2 tuiles bâties)
B2_FAMILIAL — sur 100 machines piochées (26.4 par partie) : 17.7 parées, 6.1 piégées, 3.0 altérées, 2.6 étouffées par un Rêve, 56.4 Percées ordinaires, 14.1 Coupes rases
B2_FAMILIAL — bois retiré, sur 100 arbres au départ : Coupe rase au cœur 22.4, devant Le Patron 4.0, Bulldozer 19.8, Abatteuse 3.5 ; rangs 1 à 5 : 1.6 / 3.2 / 8.4 / 14.1 / 22.4 ; Tours 1 à 7 : 4.3 / 6.5 / 8.7 / 8.8 / 7.9 / 7.3 / 6.1
B2_FAMILIAL — cœurs tombés : 61.7 % des rayons, dont 7 % sans aucune défense, 43 % à un point de défense près, et 46 % sous la Tactique Au loin ; hors du cœur, 72 % des Percées frappent une parcelle sans défense
B3_ATTENTIF — sur 100 arbres au départ : 59.0 debout, 8.4 repoussés au Décompte, 1.4 restés souches, 15.2 retirés par une Percée, 16.0 retirés par une Coupe rase (score 67.4 % ; fins anticipées 24.6 % ; 6.7 tuiles bâties)
B3_ATTENTIF — sur 100 machines piochées (23.3 par partie) : 10.8 parées, 8.2 piégées, 6.0 altérées, 6.1 étouffées à l'Engagement, 12.7 étouffées par un Rêve, 0.1 étouffées par le Toucan, 0.9 captives de l'Anaconda, 45.1 Percées ordinaires, 10.0 Coupes rases
B3_ATTENTIF — bois retiré, sur 100 arbres au départ : Coupe rase au cœur 13.1, devant Le Patron 2.9, Bulldozer 13.4, Abatteuse 1.8 ; rangs 1 à 5 : 1.5 / 2.8 / 5.8 / 7.9 / 13.1 ; Tours 1 à 7 : 5.8 / 5.3 / 4.9 / 4.4 / 4.1 / 3.8 / 2.9
B3_ATTENTIF — cœurs tombés : 36.0 % des rayons, dont 25 % sans aucune défense, 25 % à un point de défense près, et 62 % sous la Tactique Au loin ; hors du cœur, 79 % des Percées frappent une parcelle sans défense
B4_EXPERT — sur 100 arbres au départ : 59.0 debout, 7.7 repoussés au Décompte, 2.0 restés souches, 13.4 retirés par une Percée, 17.9 retirés par une Coupe rase (score 66.7 % ; fins anticipées 42.8 % ; 4.6 tuiles bâties)
B4_EXPERT — sur 100 machines piochées (20.8 par partie) : 16.7 parées, 8.8 piégées, 5.9 altérées, 0.5 étouffées à l'Engagement, 11.1 étouffées par un Rêve, 0.1 étouffées par le Toucan, 0.2 captives de l'Anaconda, 44.5 Percées ordinaires, 12.1 Coupes rases
B4_EXPERT — bois retiré, sur 100 arbres au départ : Coupe rase au cœur 15.1, devant Le Patron 2.8, Bulldozer 11.5, Abatteuse 1.8 ; rangs 1 à 5 : 0.9 / 2.2 / 5.1 / 7.9 / 15.1 ; Tours 1 à 7 : 5.5 / 4.8 / 5.3 / 4.8 / 4.6 / 3.5 / 2.7
B4_EXPERT — cœurs tombés : 41.6 % des rayons, dont 84 % sans aucune défense, 5 % à un point de défense près, et 68 % sous la Tactique Au loin ; hors du cœur, 78 % des Percées frappent une parcelle sans défense
Écarts établis, B1_DEBUTANT -> B2_FAMILIAL (au plus 10% de fausses découvertes) :
- cœurs tombés, en % des rayons : -5.0 [-6.5 ; -3.5]
- parées : -3.1 [-3.6 ; -2.5]
- score en % de forêt : +2.7 [+2.0 ; +3.5]
- étouffées par un Rêve : +2.6 [+2.3 ; +3.0]
- retirés par une Coupe rase : -2.1 [-2.7 ; -1.5]
- retirés par une Coupe rase au cœur : -1.8 [-2.4 ; -1.3]
- retirés au rang 5 : -1.8 [-2.4 ; -1.3]
- debout : +1.6 [+0.9 ; +2.3]
- tuiles bâties par partie : +1.2 [+1.1 ; +1.3]
- repoussés au Décompte : +1.1 [+1.0 ; +1.3]
- Coupes rases : -1.1 [-1.4 ; -0.7]
- fins anticipées en % : +1.0 [+0.3 ; +1.8]
- Percées hors du cœur sans aucune défense, par partie : +0.9 [+0.7 ; +1.0]
- restés souches : -0.8 [-1.3 ; -0.4]
- et 12 autres lignes établies, plus petites (JSON complet)
Écarts établis, B2_FAMILIAL -> B3_ATTENTIF (au plus 10% de fausses découvertes) :
- score en % de forêt : +26.4 [+25.4 ; +27.4]
- cœurs tombés, en % des rayons : -25.7 [-27.5 ; -23.8]
- fins anticipées en % : +23.6 [+20.5 ; +26.7]
- debout : +19.1 [+18.1 ; +20.1]
- Percées ordinaires : -11.3 [-12.1 ; -10.5]
- retirés par une Coupe rase : -10.4 [-11.2 ; -9.7]
- étouffées par un Rêve : +10.1 [+9.4 ; +10.8]
- retirés par une Coupe rase au cœur : -9.3 [-10.0 ; -8.7]
- retirés au rang 5 : -9.3 [-10.0 ; -8.7]
- retirés par une Percée : -8.1 [-8.6 ; -7.5]
- restés souches : -7.9 [-8.4 ; -7.4]
- repoussés au Décompte : +7.3 [+6.9 ; +7.7]
- parées : -6.9 [-7.5 ; -6.2]
- retirés par le Bulldozer : -6.4 [-6.9 ; -5.9]
- et 26 autres lignes établies, plus petites (JSON complet)
Écarts établis, B3_ATTENTIF -> B4_EXPERT (au plus 10% de fausses découvertes) :
- fins anticipées en % : +18.2 [+14.5 ; +22.0]
- parées : +5.8 [+5.0 ; +6.6]
- étouffées à l'Engagement : -5.6 [-6.1 ; -5.1]
- cœurs tombés, en % des rayons : +5.6 [+3.8 ; +7.4]
- machines piochées par partie : -2.5 [-3.0 ; -2.1]
- Coupes rases : +2.1 [+1.6 ; +2.6]
- tuiles bâties par partie : -2.1 [-2.3 ; -1.9]
- retirés par une Coupe rase au cœur : +2.0 [+1.4 ; +2.7]
- retirés au rang 5 : +2.0 [+1.4 ; +2.7]
- retirés par une Percée : -1.9 [-2.4 ; -1.3]
- retirés par une Coupe rase : +1.9 [+1.2 ; +2.7]
- retirés par le Bulldozer : -1.8 [-2.3 ; -1.4]
- étouffées par un Rêve : -1.6 [-2.2 ; -1.0]
- Coupes rases au cœur sans aucune défense, par partie : +1.2 [+1.1 ; +1.2]
- et 16 autres lignes établies, plus petites (JSON complet)
Traçabilité : commit 0abc606, PyPy 3.11.17, 3072 parties, 128.6 s
```

## Épreuve de la première pose

Durée : 689.2 s.

```text
Épreuve de la première pose. Avantage = arbres gagnés en posant sur la tuile plutôt que sur la meilleure autre pose (positions de B3_ATTENTIF, suite jouée par B3_ATTENTIF, 16 mondes par cas)
tuile | cas | avantage, du plancher au plafond [IC95 du plafond] | parmi les meilleures poses % | choisie % par bot | verdict
#02 Le Jaguar | 63 | de -0.41 à -0.25 [-0.41 ; -0.09] | 27.0 | B0_UNIFORME 20.6, B3_ATTENTIF 77.8, B4_EXPERT 3.2 | PARTAGE
#04 La Harpie féroce | 117 | de -0.31 à -0.14 [-0.24 ; -0.04] | 31.6 | B0_UNIFORME 15.4, B3_ATTENTIF 37.6, B4_EXPERT 7.7 | PARTAGE
#06 L'Iguane vert | 86 | de -0.07 à +0.11 [-0.01 ; +0.23] | 50.0 | B0_UNIFORME 15.1, B3_ATTENTIF 45.3, B4_EXPERT 15.1 | PARTAGE
#07 Le Tapir | 2 | de -0.34 à -0.34 [-1.53 ; +0.85] | 0.0 | B0_UNIFORME 0.0, B3_ATTENTIF 0.0, B4_EXPERT 0.0 | TROP_PEU_DE_CAS
#08 Le Boto | 38 | de -0.11 à +0.09 [-0.04 ; +0.22] | 31.6 | B0_UNIFORME 7.9, B3_ATTENTIF 73.7, B4_EXPERT 5.3 | PARTAGE
#09 L'Anaconda vert | 20 | de -0.78 à -0.57 [-0.94 ; -0.19] | 15.0 | B0_UNIFORME 10.0, B3_ATTENTIF 40.0, B4_EXPERT 10.0 | RAREMENT_LA_MEILLEURE_POSE
#10 La Matamata | 31 | de -0.02 à +0.15 [-0.11 ; +0.42] | 45.2 | B0_UNIFORME 9.7, B3_ATTENTIF 51.6, B4_EXPERT 6.5 | PARTAGE
#11 L'Ara rouge | 33 | de -0.19 à +0.06 [-0.15 ; +0.28] | 30.3 | B0_UNIFORME 6.1, B3_ATTENTIF 18.2, B4_EXPERT 18.2 | PARTAGE
#12 L'Ibijau | 42 | de -0.21 à +0.01 [-0.20 ; +0.22] | 54.8 | B0_UNIFORME 23.8, B3_ATTENTIF 28.6, B4_EXPERT 9.5 | PARTAGE
#13 Le Tamanoir | 26 | de -0.25 à -0.13 [-0.27 ; +0.01] | 19.2 | B0_UNIFORME 19.2, B3_ATTENTIF 57.7, B4_EXPERT 7.7 | PARTAGE
#14 Le Téju | 19 | de -0.14 à -0.09 [-0.20 ; +0.03] | 31.6 | B0_UNIFORME 21.1, B3_ATTENTIF 52.6, B4_EXPERT 5.3 | PARTAGE
#15 Le Colibri | 9 | de -0.13 à +0.00 [-0.33 ; +0.33] | 44.4 | B0_UNIFORME 33.3, B3_ATTENTIF 44.4, B4_EXPERT 0.0 | TROP_PEU_DE_CAS
#16 La Termitière-Cathédrale | 144 | de -0.37 à -0.16 [-0.24 ; -0.07] | 20.8 | B0_UNIFORME 16.0, B3_ATTENTIF 0.0, B4_EXPERT 0.0 | RAREMENT_LA_MEILLEURE_POSE
#17 Le Bivouac des Légionnaires | 3 | de -0.17 à +0.02 [-0.30 ; +0.34] | 0.0 | B0_UNIFORME 0.0, B3_ATTENTIF 0.0, B4_EXPERT 0.0 | TROP_PEU_DE_CAS
#18 Le Guêpier des Hautes Cimes | 2 | de -0.91 à -0.91 [-1.30 ; -0.51] | 0.0 | B0_UNIFORME 0.0, B3_ATTENTIF 0.0, B4_EXPERT 0.0 | TROP_PEU_DE_CAS
#20 Les Jardins des Coupe-Feuilles | 5 | de -0.28 à -0.15 [-0.49 ; +0.19] | 0.0 | B0_UNIFORME 20.0, B3_ATTENTIF 0.0, B4_EXPERT 0.0 | TROP_PEU_DE_CAS
#21 Le Rêve de la Guerrière | 131 | de -0.36 à -0.12 [-0.24 ; +0.00] | 33.6 | B0_UNIFORME 12.2, B3_ATTENTIF 77.1, B4_EXPERT 46.6 | PARTAGE
#22 Le Rêve de l'Activiste | 173 | de -0.23 à -0.08 [-0.16 ; +0.01] | 42.2 | B0_UNIFORME 18.5, B3_ATTENTIF 72.3, B4_EXPERT 49.1 | PARTAGE
#23 Le Rêve de la Cheffe | 162 | de -0.40 à -0.20 [-0.29 ; -0.10] | 25.3 | B0_UNIFORME 15.4, B3_ATTENTIF 63.0, B4_EXPERT 44.4 | PARTAGE
#24 Le Rêve du Chamane | 131 | de -0.23 à -0.01 [-0.13 ; +0.12] | 41.2 | B0_UNIFORME 17.6, B3_ATTENTIF 36.6, B4_EXPERT 26.7 | PARTAGE
#25 Le Rêve de la Petite Fille | 206 | de -0.21 à -0.07 [-0.16 ; +0.01] | 41.7 | B0_UNIFORME 18.9, B3_ATTENTIF 40.8, B4_EXPERT 34.5 | PARTAGE
#26 L'Esprit aux Pas Inversés | 125 | de -0.25 à -0.10 [-0.17 ; -0.01] | 29.6 | B0_UNIFORME 14.4, B3_ATTENTIF 37.6, B4_EXPERT 24.8 | PARTAGE
#27 La Mère des Eaux Noires | 103 | de -0.17 à -0.04 [-0.14 ; +0.07] | 41.7 | B0_UNIFORME 12.6, B3_ATTENTIF 38.8, B4_EXPERT 20.4 | PARTAGE
#28 Le Siffleur des Brumes | 78 | de -0.31 à -0.16 [-0.28 ; -0.04] | 30.8 | B0_UNIFORME 14.1, B3_ATTENTIF 9.0, B4_EXPERT 17.9 | PARTAGE
#29 L'Aïeule d'Écorce | 86 | de -0.19 à -0.02 [-0.13 ; +0.09] | 40.7 | B0_UNIFORME 9.3, B3_ATTENTIF 27.9, B4_EXPERT 26.7 | PARTAGE
#30 Le Tisseur de Lucioles | 8 | de -0.30 à -0.27 [-0.66 ; +0.11] | 50.0 | B0_UNIFORME 25.0, B3_ATTENTIF 50.0, B4_EXPERT 12.5 | TROP_PEU_DE_CAS
Regret de B0_UNIFORME : entre +0.12 [+0.09 ; +0.15] et +0.32 arbre par pose (plancher et plafond), sur 887 cas
Regret de B3_ATTENTIF : entre +0.10 [+0.07 ; +0.13] et +0.30 arbre par pose (plancher et plafond), sur 887 cas
Regret de B4_EXPERT : entre +0.09 [+0.06 ; +0.12] et +0.29 arbre par pose (plancher et plafond), sur 887 cas
Cas retenus : 887 sur 2854 sièges à étudier (3 joueurs 271 sur 381, 4 joueurs 258 sur 573, 5 joueurs 201 sur 812, 6 joueurs 157 sur 1088) ; les vues rares sont écartées
Traçabilité : commit fc7bbfe, PyPy 3.11.17, 800 positions sur 800, 887 cas, 689.2 s
```
