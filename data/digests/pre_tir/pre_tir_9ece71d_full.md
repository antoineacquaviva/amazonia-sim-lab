# Pré-tir « 9ece71d », taille full

Commit 9ece71d, code 86d076267f9431e4, PyPy 3.11.17, 8 processus, 10513.6 s de jeu.

Chaque fiche est le constat d'une mesure du labo. Les écarts sont en arbres au score officiel, avec leur intervalle à 95 %. Mode d'emploi et limites de chaque mesure : `docs/METHODE_LABO.md`.

## Campagne d'origine

Durée : 951.1 s.

```text
Campagne d'origine (full) : 66754 parties, 951.0 s. Rapport complet : data/digests/digest_v1_0_rc5_pre_v1_full.json
```

## Banc commun aux branches

Durée : 854.4 s.

```text
Banc commun « 9ece71d », taille complet
Parties témoins : moteur 0 différente(s) sur 591 (même jeu) ; bots 0 différente(s) sur 58
niveau | score officiel en arbres [IC95] | % de forêt | fins anticipées % | tuiles bâties | parties/s/cœur
B0_UNIFORME | 17.95 [17.34 ; 18.57] | 33.2 | 0.8 | 0.63 | 89.82
B1_DEBUTANT | 20.34 [19.69 ; 20.99] | 37.6 | 0.0 | 0.0 | 41.84
B2_FAMILIAL | 21.97 [21.25 ; 22.69] | 40.8 | 1.0 | 1.23 | 17.16
B3_ATTENTIF | 35.37 [34.46 ; 36.27] | 66.0 | 23.1 | 7.34 | 9.67
B4_EXPERT | 35.79 [34.77 ; 36.82] | 66.8 | 40.1 | 5.06 | 1.52
B5_QUASI_OPTIMAL | 35.78 [34.77 ; 36.79] | 66.7 | 40.1 | 4.8 | 0.93
Épreuve de la première pose : 911 cas sur 800 positions, suite jouée par B3_ATTENTIF
  regret de B0_UNIFORME : entre +0.17 [+0.14 ; +0.21] et +0.37 arbre par pose (plancher et plafond)
  regret de B3_ATTENTIF : entre +0.16 [+0.12 ; +0.19] et +0.35 arbre par pose (plancher et plafond)
  regret de B4_EXPERT : entre +0.09 [+0.06 ; +0.12] et +0.29 arbre par pose (plancher et plafond)
  cas retenus : 911 sur 2716 sièges à étudier (3 joueurs 249 sur 345, 4 joueurs 288 sur 641, 5 joueurs 208 sur 739, 6 joueurs 166 sur 991)
Traçabilité : commit 9ece71d, code 9cfc7b1485266b11, PyPy 3.11.17, 854.4 s
```

## État des lieux des 30 tuiles

Durée : 1423.8 s.

```text
Valeur = jeu normal - même jeu avec le pouvoir de la tuile éteint, en arbres (384 paires visées par tuile)
tuile | bot | bâtie % | tour | déclench. | parties changées % | valeur [IC95] | diagnostic
#01 Le Caïman noir | B3_ATTENTIF | 43.8 | 4.7 | 0.33 | 30.7 | +0.06 [-0.0 ; +0.1] | SANS_EFFET_NET
#02 Le Jaguar | B3_ATTENTIF | 98.7 | 2.0 | 1.2 | 98.7 | +0.64 [+0.2 ; +1.1] | POUVOIR_UTILE
#03 L'Atèle | B3_ATTENTIF | 30.2 | 4.8 | 0.34 | 21.6 | -0.04 [-0.1 ; +0.0] | SANS_EFFET_NET
#04 La Harpie féroce | B3_ATTENTIF | 94.5 | 2.4 | 2.22 | 94.5 | +2.08 [+1.6 ; +2.5] | POUVOIR_UTILE
#05 Le Toucan toco | B3_ATTENTIF | 28.4 | 5.0 | 0.39 | 17.2 | +0.07 [-0.0 ; +0.1] | SANS_EFFET_NET
#06 L'Iguane vert | B3_ATTENTIF | 97.1 | 2.6 | 5.03 | 96.9 | +0.98 [+0.6 ; +1.4] | POUVOIR_UTILE
#07 Le Tapir | B3_ATTENTIF | 91.7 | 3.2 | 1.82 | 90.1 | -0.45 [-0.8 ; -0.1] | SANS_EFFET_NET
#08 Le Boto | B3_ATTENTIF | 86.2 | 3.3 | 0.78 | 85.7 | +0.60 [+0.3 ; +0.9] | SANS_EFFET_NET
#09 L'Anaconda vert | B3_ATTENTIF | 89.1 | 3.6 | 0.95 | 88.3 | +0.03 [-0.2 ; +0.3] | SANS_EFFET_NET
#10 La Matamata | B3_ATTENTIF | 86.5 | 3.7 | 0.95 | 85.2 | -0.04 [-0.3 ; +0.2] | SANS_EFFET_NET
#11 L'Ara rouge | B3_ATTENTIF | 84.6 | 4.3 | 2.21 | 78.1 | +0.03 [-0.1 ; +0.2] | SANS_EFFET_NET
#12 L'Ibijau | B3_ATTENTIF | 77.3 | 4.4 | 1.36 | 75.8 | -0.04 [-0.2 ; +0.2] | SANS_EFFET_NET
#13 Le Tamanoir | B3_ATTENTIF | 47.9 | 5.4 | 2.48 | 45.6 | +0.14 [+0.0 ; +0.3] | SANS_EFFET_NET
#14 Le Téju | B3_ATTENTIF | 53.4 | 5.2 | 2.07 | 50.3 | -0.01 [-0.1 ; +0.1] | SANS_EFFET_NET
#15 Le Colibri | B3_ATTENTIF | 35.4 | 5.4 | 0.88 | 32.6 | -0.20 [-0.3 ; -0.1] | SANS_EFFET_NET
#16 La Termitière-Cathédrale | B3_ATTENTIF | 100.0 | 1.0 | 0.99 | 100.0 | -1.24 [-1.7 ; -0.7] | POUVOIR_NUISIBLE
#17 Le Bivouac des Légionnaires | B3_ATTENTIF | 100.0 | 1.2 | 1.57 | 100.0 | +1.11 [+0.7 ; +1.6] | POUVOIR_UTILE
#18 Le Guêpier des Hautes Cimes | B3_ATTENTIF | 99.5 | 1.4 | 0.54 | 99.5 | -0.39 [-0.8 ; +0.0] | SANS_EFFET_NET
#19 La Ruche des Mélipones | B3_ATTENTIF | 99.0 | 1.9 | 0.12 | 97.7 | -0.53 [-0.9 ; -0.1] | SANS_EFFET_NET
#20 Les Jardins des Coupe-Feuilles | B3_ATTENTIF | 95.3 | 1.9 | 1.2 | 94.5 | +0.40 [-0.0 ; +0.8] | SANS_EFFET_NET
#21 Le Rêve de la Guerrière | B3_ATTENTIF | 100.0 | 1.0 | 1.89 | 100.0 | +0.70 [+0.1 ; +1.3] | POUVOIR_UTILE
#22 Le Rêve de l'Activiste | B3_ATTENTIF | 99.5 | 1.5 | 2.96 | 99.2 | +1.32 [+0.9 ; +1.8] | POUVOIR_UTILE
#23 Le Rêve de la Cheffe | B3_ATTENTIF | 96.4 | 2.1 | 2.47 | 94.0 | +1.84 [+1.4 ; +2.3] | POUVOIR_UTILE
#24 Le Rêve du Chamane | B3_ATTENTIF | 98.2 | 2.5 | 0.32 | 96.1 | +0.00 [-0.3 ; +0.3] | SANS_EFFET_NET
#25 Le Rêve de la Petite Fille | B3_ATTENTIF | 94.5 | 2.8 | 0.96 | 94.5 | +0.96 [+0.6 ; +1.3] | POUVOIR_UTILE
#26 L'Esprit aux Pas Inversés | B3_ATTENTIF | 71.6 | 4.2 | 1.16 | 68.8 | -0.24 [-0.4 ; -0.1] | SANS_EFFET_NET
#27 La Mère des Eaux Noires | B3_ATTENTIF | 71.9 | 4.3 | 0.58 | 67.4 | +0.11 [-0.1 ; +0.3] | SANS_EFFET_NET
#28 Le Siffleur des Brumes | B3_ATTENTIF | 65.1 | 4.2 | 1.18 | 54.2 | +0.11 [-0.1 ; +0.3] | SANS_EFFET_NET
#29 L'Aïeule d'Écorce | B3_ATTENTIF | 83.1 | 3.9 | 1.0 | 83.1 | +0.33 [+0.2 ; +0.5] | SANS_EFFET_NET
#30 Le Tisseur de Lucioles | B3_ATTENTIF | 51.3 | 4.7 | 1.99 | 50.8 | -0.02 [-0.2 ; +0.1] | SANS_EFFET_NET
#01 Le Caïman noir | B4_EXPERT | 76.3 | 3.6 | 0.5 | 81.5 | -0.40 [-0.7 ; -0.1] | SANS_EFFET_NET
#02 Le Jaguar | B4_EXPERT | 62.8 | 3.8 | 0.04 | 66.1 | -0.02 [-0.3 ; +0.2] | SANS_EFFET_NET
#03 L'Atèle | B4_EXPERT | 56.8 | 3.6 | 0.39 | 63.0 | +0.18 [-0.1 ; +0.5] | SANS_EFFET_NET
#04 La Harpie féroce | B4_EXPERT | 35.2 | 4.4 | 0.46 | 40.1 | +0.32 [+0.1 ; +0.5] | SANS_EFFET_NET
#05 Le Toucan toco | B4_EXPERT | 52.3 | 4.2 | 0.21 | 58.1 | -0.26 [-0.6 ; +0.1] | SANS_EFFET_NET
#06 L'Iguane vert | B4_EXPERT | 54.2 | 3.1 | 1.4 | 61.5 | +0.05 [-0.3 ; +0.4] | SANS_EFFET_NET
#07 Le Tapir | B4_EXPERT | 36.7 | 4.1 | 0.52 | 43.5 | -0.28 [-0.5 ; -0.1] | SANS_EFFET_NET
#08 Le Boto | B4_EXPERT | 28.4 | 4.3 | 0.05 | 34.6 | -0.13 [-0.3 ; +0.1] | SANS_EFFET_NET
#09 L'Anaconda vert | B4_EXPERT | 39.3 | 3.9 | 0.67 | 52.3 | +0.14 [-0.1 ; +0.4] | SANS_EFFET_NET
#10 La Matamata | B4_EXPERT | 35.4 | 4.2 | 0.3 | 40.9 | +0.09 [-0.1 ; +0.3] | SANS_EFFET_NET
#11 L'Ara rouge | B4_EXPERT | 53.9 | 4.5 | 0.42 | 55.2 | -0.02 [-0.3 ; +0.3] | SANS_EFFET_NET
#12 L'Ibijau | B4_EXPERT | 20.8 | 4.2 | 0.45 | 27.9 | -0.01 [-0.2 ; +0.2] | RAREMENT_BATIE
#13 Le Tamanoir | B4_EXPERT | 11.2 | 4.9 | 0.51 | 17.2 | +0.01 [-0.1 ; +0.1] | RAREMENT_BATIE
#14 Le Téju | B4_EXPERT | 19.3 | 4.9 | 0.76 | 28.9 | -0.06 [-0.2 ; +0.1] | RAREMENT_BATIE
#15 Le Colibri | B4_EXPERT | 10.4 | 4.8 | 0.53 | 15.4 | -0.05 [-0.1 ; +0.0] | RAREMENT_BATIE
#16 La Termitière-Cathédrale | B4_EXPERT | 90.9 | 1.9 | 0.15 | 93.5 | -0.43 [-1.0 ; +0.1] | SANS_EFFET_NET
#17 Le Bivouac des Légionnaires | B4_EXPERT | 95.3 | 1.8 | 0.25 | 95.1 | +0.13 [-0.4 ; +0.6] | SANS_EFFET_NET
#18 Le Guêpier des Hautes Cimes | B4_EXPERT | 91.9 | 2.1 | 0.07 | 89.1 | -0.16 [-0.7 ; +0.4] | SANS_EFFET_NET
#19 La Ruche des Mélipones | B4_EXPERT | 80.7 | 2.9 | 0.02 | 85.7 | -0.90 [-1.4 ; -0.4] | POUVOIR_NUISIBLE
#20 Les Jardins des Coupe-Feuilles | B4_EXPERT | 78.4 | 2.8 | 0.44 | 81.0 | +0.13 [-0.3 ; +0.6] | SANS_EFFET_NET
#21 Le Rêve de la Guerrière | B4_EXPERT | 97.4 | 1.2 | 1.8 | 97.1 | +2.39 [+1.8 ; +3.0] | POUVOIR_UTILE
#22 Le Rêve de l'Activiste | B4_EXPERT | 92.4 | 1.4 | 2.75 | 94.8 | +1.54 [+0.9 ; +2.1] | POUVOIR_UTILE
#23 Le Rêve de la Cheffe | B4_EXPERT | 86.7 | 1.9 | 2.39 | 89.1 | +2.31 [+1.8 ; +2.9] | POUVOIR_UTILE
#24 Le Rêve du Chamane | B4_EXPERT | 71.6 | 3.2 | 0.37 | 76.6 | +0.33 [-0.0 ; +0.7] | SANS_EFFET_NET
#25 Le Rêve de la Petite Fille | B4_EXPERT | 94.3 | 2.6 | 0.94 | 96.1 | +1.09 [+0.6 ; +1.6] | POUVOIR_UTILE
#26 L'Esprit aux Pas Inversés | B4_EXPERT | 56.5 | 1.9 | 1.35 | 59.1 | +0.67 [+0.2 ; +1.1] | POUVOIR_UTILE
#27 La Mère des Eaux Noires | B4_EXPERT | 70.1 | 1.8 | 0.57 | 74.0 | +1.50 [+1.0 ; +2.0] | POUVOIR_UTILE
#28 Le Siffleur des Brumes | B4_EXPERT | 70.1 | 2.0 | 1.08 | 73.2 | +1.47 [+1.0 ; +2.0] | POUVOIR_UTILE
#29 L'Aïeule d'Écorce | B4_EXPERT | 89.6 | 2.7 | 1.0 | 90.6 | +0.81 [+0.4 ; +1.2] | POUVOIR_UTILE
#30 Le Tisseur de Lucioles | B4_EXPERT | 31.5 | 3.7 | 2.57 | 45.3 | +0.51 [+0.2 ; +0.8] | SANS_EFFET_NET
Bilan B3_ATTENTIF : POUVOIR_NUISIBLE 1, POUVOIR_UTILE 8, SANS_EFFET_NET 21
Bilan B4_EXPERT : POUVOIR_NUISIBLE 1, POUVOIR_UTILE 8, RAREMENT_BATIE 4, SANS_EFFET_NET 17
Traçabilité : commit 9ece71d, PyPy 3.11.17, 46080 parties, 1423.8 s
```

## Avec et sans la convention d'appariement

Durée : 188.5 s.

```text
Question : Que rapporte la convention d'appariement des bots ?
Référence : {"bot": "B3_ATTENTIF"}
Variante  : {"bot": "B3_SANS_APPARIEMENT"}
Écart = variante - référence, en arbres au score officiel (seuil d'intérêt : 1.0 arbre)
- B3_ATTENTIF -> B3_SANS_APPARIEMENT / fin anticipée avec bonus : +0.02 arbre(s), IC95 [-0.23 ; +0.27], réf. 32.07 | fins anticipées 21.88 % (+1.6) | 192 paires, 5.3 s | NEGLIGEABLE (PRECISION_ATTEINTE)
Robustesse : A_CONFIRMER (1 cellule(s), heuristique)
Traçabilité : commit 9ece71d, PyPy 3.11.17, 384 parties, 5.6 s
Question : Que rapporte la convention d'appariement des bots ?
Référence : {"bot": "B4_EXPERT"}
Variante  : {"bot": "B4_SANS_APPARIEMENT"}
Écart = variante - référence, en arbres au score officiel (seuil d'intérêt : 1.0 arbre)
- B4_EXPERT -> B4_SANS_APPARIEMENT / fin anticipée avec bonus : -2.86 arbre(s), IC95 [-3.16 ; -2.55], réf. 33.0 | fins anticipées 43.95 % (-18.7) | 1536 paires, 182.5 s | EFFET_NEGATIF (PLAFOND_DE_PAIRES)
Robustesse : A_CONFIRMER (1 cellule(s), recherche)
Traçabilité : commit 9ece71d, PyPy 3.11.17, 3072 parties, 182.9 s
```

## Réglages du jeu, un par un

Durée : 2374.6 s.

```text
— Niveau difficile plutôt que normal —
Question : Niveau difficile plutôt que normal
Référence : {"difficulty": "NORMAL"}
Variante  : {"difficulty": "DIFFICILE"}
Écart = variante - référence, en arbres au score officiel (seuil d'intérêt : 1.0 arbre)
- B3_ATTENTIF / fin anticipée avec bonus : -4.42 arbre(s), IC95 [-4.68 ; -4.17], réf. 35.05 | fins anticipées 24.15 % (+1.1) | 1536 paires, 40.6 s | EFFET_NEGATIF (PLAFOND_DE_PAIRES)
Robustesse : A_CONFIRMER (1 cellule(s), heuristique)
Traçabilité : commit 9ece71d, PyPy 3.11.17, 3072 parties, 40.7 s
Question : Niveau difficile plutôt que normal
Référence : {"difficulty": "NORMAL"}
Variante  : {"difficulty": "DIFFICILE"}
Écart = variante - référence, en arbres au score officiel (seuil d'intérêt : 1.0 arbre)
- B4_EXPERT / fin anticipée avec bonus : -5.61 arbre(s), IC95 [-6.31 ; -4.91], réf. 35.71 | fins anticipées 46.35 % (-6.8) | 384 paires, 71.4 s | EFFET_NEGATIF (PLAFOND_DE_PAIRES)
Robustesse : A_CONFIRMER (1 cellule(s), recherche)
Traçabilité : commit 9ece71d, PyPy 3.11.17, 768 parties, 71.5 s

— Sans l'Infiltration —
Question : Sans l'Infiltration
Référence : {"jeu": "v1.0-rc5 par défaut"}
Variante  : {"forbid_infiltrer": true}
Écart = variante - référence, en arbres au score officiel (seuil d'intérêt : 1.0 arbre)
- B3_ATTENTIF / fin anticipée avec bonus : -1.85 arbre(s), IC95 [-2.15 ; -1.55], réf. 32.75 | fins anticipées 24.87 % (+9.1) | 1536 paires, 44.7 s | EFFET_NEGATIF (PLAFOND_DE_PAIRES)
Robustesse : A_CONFIRMER (1 cellule(s), heuristique)
Traçabilité : commit 9ece71d, PyPy 3.11.17, 3072 parties, 44.8 s
Question : Sans l'Infiltration
Référence : {"jeu": "v1.0-rc5 par défaut"}
Variante  : {"forbid_infiltrer": true}
Écart = variante - référence, en arbres au score officiel (seuil d'intérêt : 1.0 arbre)
- B4_EXPERT / fin anticipée avec bonus : -2.30 arbre(s), IC95 [-3.03 ; -1.57], réf. 32.9 | fins anticipées 42.71 % (+5.5) | 384 paires, 78.7 s | EFFET_NEGATIF (PLAFOND_DE_PAIRES)
Robustesse : A_CONFIRMER (1 cellule(s), recherche)
Traçabilité : commit 9ece71d, PyPy 3.11.17, 768 parties, 78.8 s

Cause des défaites : 576 parties par bras, mêmes tables et mêmes tirages
Jeu : v1.0-rc5 par défaut ; variante : forbid_infiltrer=true
B3_ATTENTIF / jeu de base — sur 100 arbres au départ : 58.8 debout, 8.1 repoussés au Décompte, 1.7 restés souches, 15.3 retirés par une Percée, 16.1 retirés par une Coupe rase (score 66.9 % ; fins anticipées 24.7 % ; 6.7 tuiles bâties)
B3_ATTENTIF / jeu de base — sur 100 machines piochées (23.4 par partie) : 11.2 parées, 8.1 piégées, 6.0 altérées, 6.1 étouffées à l'Engagement, 12.6 étouffées par un Rêve, 0.1 étouffées par le Toucan, 0.9 captives de l'Anaconda, 45.0 Percées ordinaires, 10.0 Coupes rases
B3_ATTENTIF / jeu de base — bois retiré, sur 100 arbres au départ : Coupe rase au cœur 13.1, devant Le Patron 3.0, Bulldozer 13.5, Abatteuse 1.8 ; rangs 1 à 5 : 1.6 / 2.8 / 5.8 / 8.2 / 13.1 ; Tours 1 à 7 : 5.9 / 5.4 / 4.9 / 4.4 / 4.1 / 3.8 / 3.0
B3_ATTENTIF / jeu de base — cœurs tombés : 36.0 % des rayons, dont 25 % sans aucune défense, 31 % à un point de défense près, et 62 % sous la Tactique Au loin ; hors du cœur, 79 % des Percées frappent une parcelle sans défense
B3_ATTENTIF / variante — sur 100 arbres au départ : 54.2 debout, 8.3 repoussés au Décompte, 1.7 restés souches, 17.3 retirés par une Percée, 18.5 retirés par une Coupe rase (score 62.6 % ; fins anticipées 31.4 % ; 7.4 tuiles bâties)
B3_ATTENTIF / variante — sur 100 machines piochées (27.7 par partie) : 13.2 parées, 7.5 piégées, 6.0 altérées, 6.1 étouffées à l'Engagement, 14.3 étouffées par un Rêve, 0.1 étouffées par le Toucan, 0.8 captives de l'Anaconda, 42.1 Percées ordinaires, 9.8 Coupes rases
B3_ATTENTIF / variante — bois retiré, sur 100 arbres au départ : Coupe rase au cœur 15.2, devant Le Patron 3.3, Bulldozer 14.9, Abatteuse 2.4 ; rangs 1 à 5 : 1.5 / 2.7 / 6.3 / 10.1 / 15.2 ; Tours 1 à 7 : 5.9 / 7.0 / 6.6 / 5.3 / 4.2 / 3.8 / 3.0
B3_ATTENTIF / variante — cœurs tombés : 41.9 % des rayons, dont 16 % sans aucune défense, 32 % à un point de défense près, et 58 % sous la Tactique Au loin ; hors du cœur, 79 % des Percées frappent une parcelle sans défense
Écarts établis, B3_ATTENTIF / jeu de base -> B3_ATTENTIF / variante (au plus 10% de fausses découvertes) :
- fins anticipées en % : +6.8 [+2.8 ; +10.8]
- cœurs tombés, en % des rayons : +5.9 [+4.0 ; +7.8]
- Infiltrés piochés par partie : -4.9 [-5.1 ; -4.7]
- debout : -4.6 [-5.7 ; -3.5]
- score en % de forêt : -4.3 [-5.3 ; -3.3]
- machines piochées par partie : +4.3 [+3.8 ; +4.8]
- Percées ordinaires : -2.9 [-3.7 ; -2.1]
- retirés par une Coupe rase : +2.4 [+1.7 ; +3.2]
- retirés par une Coupe rase au cœur : +2.1 [+1.4 ; +2.8]
- retirés au rang 5 : +2.1 [+1.4 ; +2.8]
- parées : +2.0 [+1.5 ; +2.6]
- retirés par une Percée : +1.9 [+1.4 ; +2.5]
- retirés au rang 4 : +1.9 [+1.4 ; +2.4]
- étouffées par un Rêve : +1.8 [+1.2 ; +2.4]
- et 14 autres lignes établies, plus petites (JSON complet)
Traçabilité : commit 9ece71d, PyPy 3.11.17, 1152 parties, 28.3 s

— Machines indifférenciées —
Question : Machines indifférenciées
Référence : {"jeu": "v1.0-rc5 par défaut"}
Variante  : {"undifferentiated_machines_probe": true}
Écart = variante - référence, en arbres au score officiel (seuil d'intérêt : 1.0 arbre)
- B3_ATTENTIF / fin anticipée avec bonus : +1.08 arbre(s), IC95 [+0.85 ; +1.30], réf. 32.6 | fins anticipées 23.57 % (-1.6) | 768 paires, 26.5 s | EFFET_POSITIF (PRECISION_ATTEINTE)
Robustesse : A_CONFIRMER (1 cellule(s), heuristique)
Traçabilité : commit 9ece71d, PyPy 3.11.17, 1536 parties, 26.6 s
Question : Machines indifférenciées
Référence : {"jeu": "v1.0-rc5 par défaut"}
Variante  : {"undifferentiated_machines_probe": true}
Écart = variante - référence, en arbres au score officiel (seuil d'intérêt : 1.0 arbre)
- B4_EXPERT / fin anticipée avec bonus : +0.82 arbre(s), IC95 [+0.29 ; +1.35], réf. 32.9 | fins anticipées 42.71 % (-5.0) | 384 paires, 74.3 s | EFFET_POSITIF (PLAFOND_DE_PAIRES)
Robustesse : A_CONFIRMER (1 cellule(s), recherche)
Traçabilité : commit 9ece71d, PyPy 3.11.17, 768 parties, 74.4 s

Cause des défaites : 576 parties par bras, mêmes tables et mêmes tirages
Jeu : v1.0-rc5 par défaut ; variante : undifferentiated_machines_probe=true
B3_ATTENTIF / jeu de base — sur 100 arbres au départ : 58.8 debout, 8.1 repoussés au Décompte, 1.7 restés souches, 15.3 retirés par une Percée, 16.1 retirés par une Coupe rase (score 66.9 % ; fins anticipées 24.7 % ; 6.7 tuiles bâties)
B3_ATTENTIF / jeu de base — sur 100 machines piochées (23.4 par partie) : 11.2 parées, 8.1 piégées, 6.0 altérées, 6.1 étouffées à l'Engagement, 12.6 étouffées par un Rêve, 0.1 étouffées par le Toucan, 0.9 captives de l'Anaconda, 45.0 Percées ordinaires, 10.0 Coupes rases
B3_ATTENTIF / jeu de base — bois retiré, sur 100 arbres au départ : Coupe rase au cœur 13.1, devant Le Patron 3.0, Bulldozer 13.5, Abatteuse 1.8 ; rangs 1 à 5 : 1.6 / 2.8 / 5.8 / 8.2 / 13.1 ; Tours 1 à 7 : 5.9 / 5.4 / 4.9 / 4.4 / 4.1 / 3.8 / 3.0
B3_ATTENTIF / jeu de base — cœurs tombés : 36.0 % des rayons, dont 25 % sans aucune défense, 31 % à un point de défense près, et 62 % sous la Tactique Au loin ; hors du cœur, 79 % des Percées frappent une parcelle sans défense
B3_ATTENTIF / variante — sur 100 arbres au départ : 57.5 debout, 12.0 repoussés au Décompte, 6.8 restés souches, 7.9 retirés par une Percée, 15.9 retirés par une Coupe rase (score 69.4 % ; fins anticipées 23.4 % ; 6.8 tuiles bâties)
B3_ATTENTIF / variante — sur 100 machines piochées (23.5 par partie) : 11.0 parées, 7.8 piégées, 5.8 altérées, 5.8 étouffées à l'Engagement, 12.6 étouffées par un Rêve, 0.1 étouffées par le Toucan, 0.9 captives de l'Anaconda, 46.1 Percées ordinaires, 9.8 Coupes rases
B3_ATTENTIF / variante — bois retiré, sur 100 arbres au départ : Coupe rase au cœur 12.8, devant Le Patron 3.1, Bulldozer 4.1, Abatteuse 3.8 ; rangs 1 à 5 : 0.4 / 1.2 / 3.5 / 5.9 / 12.8 ; Tours 1 à 7 : 2.8 / 4.0 / 3.9 / 3.6 / 3.6 / 3.2 / 2.8
B3_ATTENTIF / variante — cœurs tombés : 35.1 % des rayons, dont 25 % sans aucune défense, 31 % à un point de défense près, et 62 % sous la Tactique Au loin ; hors du cœur, 79 % des Percées frappent une parcelle sans défense
Écarts établis, B3_ATTENTIF / jeu de base -> B3_ATTENTIF / variante (au plus 10% de fausses découvertes) :
- arbres couchés en souches par l'Abatteuse : +11.5 [+11.0 ; +12.1]
- retirés par le Bulldozer : -9.5 [-9.8 ; -9.1]
- retirés par une Percée : -7.4 [-7.8 ; -7.1]
- restés souches : +5.1 [+4.7 ; +5.5]
- repoussés au Décompte : +3.9 [+3.5 ; +4.3]
- retirés au Tour 1 : -3.1 [-3.2 ; -2.9]
- score en % de forêt : +2.5 [+2.0 ; +3.1]
- retirés au rang 3 : -2.4 [-2.6 ; -2.2]
- retirés au rang 4 : -2.2 [-2.5 ; -2.0]
- retirés par l'Abatteuse : +2.0 [+1.8 ; +2.2]
- retirés au rang 2 : -1.6 [-1.7 ; -1.4]
- debout : -1.4 [-1.9 ; -0.8]
- retirés au Tour 2 : -1.4 [-1.6 ; -1.3]
- retirés au rang 1 : -1.2 [-1.3 ; -1.0]
- et 10 autres lignes établies, plus petites (JSON complet)
Traçabilité : commit 9ece71d, PyPy 3.11.17, 1152 parties, 24.6 s

— 2e vague sans passe de confirmation —
Question : 2e vague sans passe de confirmation
Référence : {"jeu": "v1.0-rc5 par défaut"}
Variante  : {"wave2_confirm_pass": false}
Écart = variante - référence, en arbres au score officiel (seuil d'intérêt : 1.0 arbre)
- B3_ATTENTIF / fin anticipée avec bonus : -1.01 arbre(s), IC95 [-1.22 ; -0.80], réf. 32.75 | fins anticipées 24.87 % (+0.6) | 1536 paires, 35.7 s | EFFET_NEGATIF (PRECISION_ATTEINTE)
Robustesse : A_CONFIRMER (1 cellule(s), heuristique)
Traçabilité : commit 9ece71d, PyPy 3.11.17, 3072 parties, 35.7 s
Question : 2e vague sans passe de confirmation
Référence : {"jeu": "v1.0-rc5 par défaut"}
Variante  : {"wave2_confirm_pass": false}
Écart = variante - référence, en arbres au score officiel (seuil d'intérêt : 1.0 arbre)
- B4_EXPERT / fin anticipée avec bonus : -3.02 arbre(s), IC95 [-3.61 ; -2.43], réf. 32.9 | fins anticipées 42.71 % (-19.8) | 384 paires, 63.4 s | EFFET_NEGATIF (PLAFOND_DE_PAIRES)
Robustesse : A_CONFIRMER (1 cellule(s), recherche)
Traçabilité : commit 9ece71d, PyPy 3.11.17, 768 parties, 63.4 s

Cause des défaites : 576 parties par bras, mêmes tables et mêmes tirages
Jeu : v1.0-rc5 par défaut ; variante : wave2_confirm_pass=false
B3_ATTENTIF / jeu de base — sur 100 arbres au départ : 58.8 debout, 8.1 repoussés au Décompte, 1.7 restés souches, 15.3 retirés par une Percée, 16.1 retirés par une Coupe rase (score 66.9 % ; fins anticipées 24.7 % ; 6.7 tuiles bâties)
B3_ATTENTIF / jeu de base — sur 100 machines piochées (23.4 par partie) : 11.2 parées, 8.1 piégées, 6.0 altérées, 6.1 étouffées à l'Engagement, 12.6 étouffées par un Rêve, 0.1 étouffées par le Toucan, 0.9 captives de l'Anaconda, 45.0 Percées ordinaires, 10.0 Coupes rases
B3_ATTENTIF / jeu de base — bois retiré, sur 100 arbres au départ : Coupe rase au cœur 13.1, devant Le Patron 3.0, Bulldozer 13.5, Abatteuse 1.8 ; rangs 1 à 5 : 1.6 / 2.8 / 5.8 / 8.2 / 13.1 ; Tours 1 à 7 : 5.9 / 5.4 / 4.9 / 4.4 / 4.1 / 3.8 / 3.0
B3_ATTENTIF / jeu de base — cœurs tombés : 36.0 % des rayons, dont 25 % sans aucune défense, 31 % à un point de défense près, et 62 % sous la Tactique Au loin ; hors du cœur, 79 % des Percées frappent une parcelle sans défense
B3_ATTENTIF / variante — sur 100 arbres au départ : 57.5 debout, 7.3 repoussés au Décompte, 2.3 restés souches, 16.0 retirés par une Percée, 16.9 retirés par une Coupe rase (score 64.8 % ; fins anticipées 25.5 % ; 5.1 tuiles bâties)
B3_ATTENTIF / variante — sur 100 machines piochées (23.2 par partie) : 12.2 parées, 9.0 piégées, 4.9 altérées, 4.5 étouffées à l'Engagement, 12.2 étouffées par un Rêve, 0.4 captives de l'Anaconda, 46.4 Percées ordinaires, 10.4 Coupes rases
B3_ATTENTIF / variante — bois retiré, sur 100 arbres au départ : Coupe rase au cœur 13.9, devant Le Patron 2.9, Bulldozer 14.1, Abatteuse 1.9 ; rangs 1 à 5 : 1.6 / 2.8 / 5.8 / 8.7 / 13.9 ; Tours 1 à 7 : 5.8 / 5.4 / 5.4 / 4.5 / 4.5 / 4.0 / 3.4
B3_ATTENTIF / variante — cœurs tombés : 38.3 % des rayons, dont 24 % sans aucune défense, 29 % à un point de défense près, et 59 % sous la Tactique Au loin ; hors du cœur, 73 % des Percées frappent une parcelle sans défense
Écarts établis, B3_ATTENTIF / jeu de base -> B3_ATTENTIF / variante (au plus 10% de fausses découvertes) :
- cœurs tombés, en % des rayons : +2.3 [+1.0 ; +3.6]
- score en % de forêt : -2.1 [-2.8 ; -1.4]
- tuiles bâties par partie : -1.7 [-1.8 ; -1.5]
- étouffées à l'Engagement : -1.6 [-1.9 ; -1.2]
- Percées ordinaires : +1.4 [+0.8 ; +1.9]
- debout : -1.3 [-2.1 ; -0.6]
- parées : +1.0 [+0.6 ; +1.4]
- altérées : -1.0 [-1.3 ; -0.8]
- piégées : +0.9 [+0.6 ; +1.1]
- repoussés au Décompte : -0.8 [-1.1 ; -0.5]
- retirés par une Coupe rase : +0.8 [+0.3 ; +1.3]
- retirés par une Coupe rase au cœur : +0.8 [+0.4 ; +1.3]
- retirés au rang 5 : +0.8 [+0.4 ; +1.3]
- restés souches : +0.7 [+0.4 ; +0.9]
- et 13 autres lignes établies, plus petites (JSON complet)
Traçabilité : commit 9ece71d, PyPy 3.11.17, 1152 parties, 23.1 s

— Sans fin anticipée —
Question : Sans fin anticipée
Référence : {"jeu": "v1.0-rc5 par défaut"}
Variante  : {"disable_triomphe": true}
Écart = variante - référence, en arbres au score officiel (seuil d'intérêt : 1.0 arbre)
- B3_ATTENTIF / fin anticipée avec bonus : -0.66 arbre(s), IC95 [-0.87 ; -0.44], réf. 32.6 | fins anticipées 23.57 % (-23.6) | 768 paires, 27.1 s | NEGLIGEABLE (PRECISION_ATTEINTE)
Robustesse : A_CONFIRMER (1 cellule(s), heuristique)
Traçabilité : commit 9ece71d, PyPy 3.11.17, 1536 parties, 27.2 s
Question : Sans fin anticipée
Référence : {"jeu": "v1.0-rc5 par défaut"}
Variante  : {"disable_triomphe": true}
Écart = variante - référence, en arbres au score officiel (seuil d'intérêt : 1.0 arbre)
- B4_EXPERT / fin anticipée avec bonus : -2.98 arbre(s), IC95 [-3.58 ; -2.38], réf. 32.9 | fins anticipées 42.71 % (-42.7) | 384 paires, 74.7 s | EFFET_NEGATIF (PLAFOND_DE_PAIRES)
Robustesse : A_CONFIRMER (1 cellule(s), recherche)
Traçabilité : commit 9ece71d, PyPy 3.11.17, 768 parties, 74.8 s

Cause des défaites : 576 parties par bras, mêmes tables et mêmes tirages
Jeu : v1.0-rc5 par défaut ; variante : disable_triomphe=true
B3_ATTENTIF / jeu de base — sur 100 arbres au départ : 58.8 debout, 8.1 repoussés au Décompte, 1.7 restés souches, 15.3 retirés par une Percée, 16.1 retirés par une Coupe rase (score 66.9 % ; fins anticipées 24.7 % ; 6.7 tuiles bâties)
B3_ATTENTIF / jeu de base — sur 100 machines piochées (23.4 par partie) : 11.2 parées, 8.1 piégées, 6.0 altérées, 6.1 étouffées à l'Engagement, 12.6 étouffées par un Rêve, 0.1 étouffées par le Toucan, 0.9 captives de l'Anaconda, 45.0 Percées ordinaires, 10.0 Coupes rases
B3_ATTENTIF / jeu de base — bois retiré, sur 100 arbres au départ : Coupe rase au cœur 13.1, devant Le Patron 3.0, Bulldozer 13.5, Abatteuse 1.8 ; rangs 1 à 5 : 1.6 / 2.8 / 5.8 / 8.2 / 13.1 ; Tours 1 à 7 : 5.9 / 5.4 / 4.9 / 4.4 / 4.1 / 3.8 / 3.0
B3_ATTENTIF / jeu de base — cœurs tombés : 36.0 % des rayons, dont 25 % sans aucune défense, 31 % à un point de défense près, et 62 % sous la Tactique Au loin ; hors du cœur, 79 % des Percées frappent une parcelle sans défense
B3_ATTENTIF / variante — sur 100 arbres au départ : 56.8 debout, 8.6 repoussés au Décompte, 1.2 restés souches, 16.7 retirés par une Percée, 16.7 retirés par une Coupe rase (score 65.4 % ; fins anticipées 0.0 % ; 7.2 tuiles bâties)
B3_ATTENTIF / variante — sur 100 machines piochées (25.6 par partie) : 10.7 parées, 7.5 piégées, 5.9 altérées, 7.2 étouffées à l'Engagement, 13.8 étouffées par un Rêve, 0.2 étouffées par le Toucan, 0.9 captives de l'Anaconda, 44.3 Percées ordinaires, 9.5 Coupes rases
B3_ATTENTIF / variante — bois retiré, sur 100 arbres au départ : Coupe rase au cœur 13.6, devant Le Patron 3.1, Bulldozer 14.5, Abatteuse 2.2 ; rangs 1 à 5 : 1.7 / 3.0 / 6.2 / 8.8 / 13.6 ; Tours 1 à 7 : 5.9 / 5.4 / 5.0 / 4.7 / 4.5 / 4.0 / 3.9
B3_ATTENTIF / variante — cœurs tombés : 37.4 % des rayons, dont 24 % sans aucune défense, 29 % à un point de défense près, et 59 % sous la Tactique Au loin ; hors du cœur, 79 % des Percées frappent une parcelle sans défense
Écarts établis, B3_ATTENTIF / jeu de base -> B3_ATTENTIF / variante (au plus 10% de fausses découvertes) :
- fins anticipées en % : -24.7 [-28.2 ; -21.1]
- machines piochées par partie : +2.2 [+1.8 ; +2.6]
- debout : -2.0 [-2.7 ; -1.4]
- score en % de forêt : -1.5 [-2.0 ; -1.0]
- cœurs tombés, en % des rayons : +1.4 [+0.4 ; +2.4]
- retirés par une Percée : +1.3 [+1.0 ; +1.7]
- étouffées par un Rêve : +1.2 [+0.8 ; +1.6]
- étouffées à l'Engagement : +1.1 [+0.8 ; +1.4]
- arbres couchés en souches par l'Abatteuse : +1.0 [+0.7 ; +1.3]
- retirés par le Bulldozer : +0.9 [+0.7 ; +1.2]
- retirés au Tour 7 : +0.9 [+0.6 ; +1.2]
- Percées hors du cœur par partie : +0.8 [+0.6 ; +1.0]
- Percées ordinaires : -0.7 [-1.2 ; -0.2]
- retirés au rang 4 : +0.7 [+0.4 ; +0.9]
- et 17 autres lignes établies, plus petites (JSON complet)
Traçabilité : commit 9ece71d, PyPy 3.11.17, 1152 parties, 25.8 s

— Tactiques sans modificateur de Seuil —
Question : Tactiques sans modificateur de Seuil
Référence : {"jeu": "v1.0-rc5 par défaut"}
Variante  : {"tactiques_params": [["AU_LOIN", 2, 0], ["DEVANT", 1, 0], ["SUR_PLACE", 0, 0]]}
Écart = variante - référence, en arbres au score officiel (seuil d'intérêt : 1.0 arbre)
- B3_ATTENTIF / fin anticipée avec bonus : -0.12 arbre(s), IC95 [-0.36 ; +0.11], réf. 32.6 | fins anticipées 23.57 % (+1.0) | 768 paires, 26.5 s | NEGLIGEABLE (PRECISION_ATTEINTE)
Robustesse : A_CONFIRMER (1 cellule(s), heuristique)
Traçabilité : commit 9ece71d, PyPy 3.11.17, 1536 parties, 26.5 s
Question : Tactiques sans modificateur de Seuil
Référence : {"jeu": "v1.0-rc5 par défaut"}
Variante  : {"tactiques_params": [["AU_LOIN", 2, 0], ["DEVANT", 1, 0], ["SUR_PLACE", 0, 0]]}
Écart = variante - référence, en arbres au score officiel (seuil d'intérêt : 1.0 arbre)
- B4_EXPERT / fin anticipée avec bonus : +1.05 arbre(s), IC95 [+0.45 ; +1.66], réf. 32.9 | fins anticipées 42.71 % (+5.0) | 384 paires, 73.7 s | EFFET_POSITIF (PLAFOND_DE_PAIRES)
Robustesse : A_CONFIRMER (1 cellule(s), recherche)
Traçabilité : commit 9ece71d, PyPy 3.11.17, 768 parties, 73.8 s

Cause des défaites : 576 parties par bras, mêmes tables et mêmes tirages
Jeu : v1.0-rc5 par défaut ; variante : tactiques_params=[["AU_LOIN", 2, 0], ["DEVANT", 1, 0], ["SUR_PLACE", 0, 0]]
B3_ATTENTIF / jeu de base — sur 100 arbres au départ : 58.8 debout, 8.1 repoussés au Décompte, 1.7 restés souches, 15.3 retirés par une Percée, 16.1 retirés par une Coupe rase (score 66.9 % ; fins anticipées 24.7 % ; 6.7 tuiles bâties)
B3_ATTENTIF / jeu de base — sur 100 machines piochées (23.4 par partie) : 11.2 parées, 8.1 piégées, 6.0 altérées, 6.1 étouffées à l'Engagement, 12.6 étouffées par un Rêve, 0.1 étouffées par le Toucan, 0.9 captives de l'Anaconda, 45.0 Percées ordinaires, 10.0 Coupes rases
B3_ATTENTIF / jeu de base — bois retiré, sur 100 arbres au départ : Coupe rase au cœur 13.1, devant Le Patron 3.0, Bulldozer 13.5, Abatteuse 1.8 ; rangs 1 à 5 : 1.6 / 2.8 / 5.8 / 8.2 / 13.1 ; Tours 1 à 7 : 5.9 / 5.4 / 4.9 / 4.4 / 4.1 / 3.8 / 3.0
B3_ATTENTIF / jeu de base — cœurs tombés : 36.0 % des rayons, dont 25 % sans aucune défense, 31 % à un point de défense près, et 62 % sous la Tactique Au loin ; hors du cœur, 79 % des Percées frappent une parcelle sans défense
B3_ATTENTIF / variante — sur 100 arbres au départ : 58.4 debout, 7.9 repoussés au Décompte, 1.6 restés souches, 15.1 retirés par une Percée, 17.0 retirés par une Coupe rase (score 66.3 % ; fins anticipées 24.7 % ; 6.8 tuiles bâties)
B3_ATTENTIF / variante — sur 100 machines piochées (23.5 par partie) : 12.6 parées, 8.1 piégées, 5.8 altérées, 6.2 étouffées à l'Engagement, 12.8 étouffées par un Rêve, 0.1 étouffées par le Toucan, 0.9 captives de l'Anaconda, 43.4 Percées ordinaires, 10.2 Coupes rases
B3_ATTENTIF / variante — bois retiré, sur 100 arbres au départ : Coupe rase au cœur 14.0, devant Le Patron 3.0, Bulldozer 13.2, Abatteuse 1.8 ; rangs 1 à 5 : 1.1 / 2.3 / 6.0 / 8.6 / 14.0 ; Tours 1 à 7 : 6.3 / 5.7 / 5.4 / 4.5 / 4.3 / 3.5 / 2.4
B3_ATTENTIF / variante — cœurs tombés : 38.6 % des rayons, dont 24 % sans aucune défense, 12 % à un point de défense près, et 71 % sous la Tactique Au loin ; hors du cœur, 81 % des Percées frappent une parcelle sans défense
Écarts établis, B3_ATTENTIF / jeu de base -> B3_ATTENTIF / variante (au plus 10% de fausses découvertes) :
- cœurs tombés, en % des rayons : +2.6 [+1.4 ; +3.7]
- Percées ordinaires : -1.7 [-2.3 ; -1.0]
- parées : +1.4 [+0.8 ; +2.0]
- retirés par une Coupe rase : +0.9 [+0.5 ; +1.4]
- retirés par une Coupe rase au cœur : +0.9 [+0.5 ; +1.4]
- retirés au rang 5 : +0.9 [+0.5 ; +1.4]
- retirés au Tour 7 : -0.6 [-0.8 ; -0.4]
- retirés au rang 2 : -0.5 [-0.6 ; -0.4]
- retirés au rang 4 : +0.5 [+0.2 ; +0.8]
- retirés au rang 1 : -0.4 [-0.5 ; -0.3]
- retirés au Tour 1 : +0.4 [+0.2 ; +0.6]
- retirés au Tour 2 : +0.4 [+0.1 ; +0.6]
- retirés au Tour 3 : +0.4 [+0.2 ; +0.7]
- Percées hors du cœur par partie : -0.4 [-0.6 ; -0.2]
- et 3 autres lignes établies, plus petites (JSON complet)
Traçabilité : commit 9ece71d, PyPy 3.11.17, 1152 parties, 24.6 s

— Tactique Au loin : avance de 1 au lieu de 2 —
Question : Tactique Au loin : avance de 1 au lieu de 2
Référence : {"jeu": "v1.0-rc5 par défaut"}
Variante  : {"tactiques_params": [["AU_LOIN", 1, -1], ["DEVANT", 1, 0], ["SUR_PLACE", 0, 1]]}
Écart = variante - référence, en arbres au score officiel (seuil d'intérêt : 1.0 arbre)
- B3_ATTENTIF / fin anticipée avec bonus : +3.70 arbre(s), IC95 [+3.46 ; +3.94], réf. 32.75 | fins anticipées 24.87 % (-0.7) | 1536 paires, 41.5 s | EFFET_POSITIF (PRECISION_ATTEINTE)
Robustesse : A_CONFIRMER (1 cellule(s), heuristique)
Traçabilité : commit 9ece71d, PyPy 3.11.17, 3072 parties, 41.6 s
Question : Tactique Au loin : avance de 1 au lieu de 2
Référence : {"jeu": "v1.0-rc5 par défaut"}
Variante  : {"tactiques_params": [["AU_LOIN", 1, -1], ["DEVANT", 1, 0], ["SUR_PLACE", 0, 1]]}
Écart = variante - référence, en arbres au score officiel (seuil d'intérêt : 1.0 arbre)
- B4_EXPERT / fin anticipée avec bonus : +4.00 arbre(s), IC95 [+3.40 ; +4.60], réf. 32.9 | fins anticipées 42.71 % (-0.3) | 384 paires, 73.1 s | EFFET_POSITIF (PLAFOND_DE_PAIRES)
Robustesse : A_CONFIRMER (1 cellule(s), recherche)
Traçabilité : commit 9ece71d, PyPy 3.11.17, 768 parties, 73.2 s

Cause des défaites : 576 parties par bras, mêmes tables et mêmes tirages
Jeu : v1.0-rc5 par défaut ; variante : tactiques_params=[["AU_LOIN", 1, -1], ["DEVANT", 1, 0], ["SUR_PLACE", 0, 1]]
B3_ATTENTIF / jeu de base — sur 100 arbres au départ : 58.8 debout, 8.1 repoussés au Décompte, 1.7 restés souches, 15.3 retirés par une Percée, 16.1 retirés par une Coupe rase (score 66.9 % ; fins anticipées 24.7 % ; 6.7 tuiles bâties)
B3_ATTENTIF / jeu de base — sur 100 machines piochées (23.4 par partie) : 11.2 parées, 8.1 piégées, 6.0 altérées, 6.1 étouffées à l'Engagement, 12.6 étouffées par un Rêve, 0.1 étouffées par le Toucan, 0.9 captives de l'Anaconda, 45.0 Percées ordinaires, 10.0 Coupes rases
B3_ATTENTIF / jeu de base — bois retiré, sur 100 arbres au départ : Coupe rase au cœur 13.1, devant Le Patron 3.0, Bulldozer 13.5, Abatteuse 1.8 ; rangs 1 à 5 : 1.6 / 2.8 / 5.8 / 8.2 / 13.1 ; Tours 1 à 7 : 5.9 / 5.4 / 4.9 / 4.4 / 4.1 / 3.8 / 3.0
B3_ATTENTIF / jeu de base — cœurs tombés : 36.0 % des rayons, dont 25 % sans aucune défense, 31 % à un point de défense près, et 62 % sous la Tactique Au loin ; hors du cœur, 79 % des Percées frappent une parcelle sans défense
B3_ATTENTIF / variante — sur 100 arbres au départ : 65.7 debout, 8.4 repoussés au Décompte, 1.8 restés souches, 15.5 retirés par une Percée, 8.5 retirés par une Coupe rase (score 74.1 % ; fins anticipées 23.6 % ; 6.9 tuiles bâties)
B3_ATTENTIF / variante — sur 100 machines piochées (23.4 par partie) : 13.8 parées, 8.4 piégées, 5.9 altérées, 6.1 étouffées à l'Engagement, 12.6 étouffées par un Rêve, 0.1 étouffées par le Toucan, 1.0 captives de l'Anaconda, 46.1 Percées ordinaires, 6.0 Coupes rases
B3_ATTENTIF / variante — bois retiré, sur 100 arbres au départ : Coupe rase au cœur 5.7, devant Le Patron 2.8, Bulldozer 13.6, Abatteuse 1.9 ; rangs 1 à 5 : 1.8 / 3.5 / 7.0 / 6.0 / 5.7 ; Tours 1 à 7 : 3.8 / 3.1 / 3.3 / 3.6 / 3.4 / 3.4 / 3.5
B3_ATTENTIF / variante — cœurs tombés : 15.8 % des rayons, dont 29 % sans aucune défense, 14 % à un point de défense près, et 29 % sous la Tactique Au loin ; hors du cœur, 84 % des Percées frappent une parcelle sans défense
Écarts établis, B3_ATTENTIF / jeu de base -> B3_ATTENTIF / variante (au plus 10% de fausses découvertes) :
- cœurs tombés, en % des rayons : -20.2 [-22.0 ; -18.4]
- retirés par une Coupe rase : -7.5 [-8.2 ; -6.8]
- retirés par une Coupe rase au cœur : -7.3 [-8.0 ; -6.7]
- retirés au rang 5 : -7.3 [-8.0 ; -6.7]
- score en % de forêt : +7.2 [+6.4 ; +8.1]
- debout : +6.9 [+6.1 ; +7.8]
- Coupes rases : -4.0 [-4.4 ; -3.6]
- parées : +2.7 [+2.1 ; +3.2]
- retirés au rang 4 : -2.2 [-2.6 ; -1.7]
- retirés au Tour 2 : -2.2 [-2.6 ; -1.9]
- retirés au Tour 1 : -2.1 [-2.4 ; -1.8]
- retirés au Tour 3 : -1.6 [-2.0 ; -1.2]
- retirés au rang 3 : +1.2 [+0.9 ; +1.5]
- Percées ordinaires : +1.0 [+0.3 ; +1.7]
- et 14 autres lignes établies, plus petites (JSON complet)
Traçabilité : commit 9ece71d, PyPy 3.11.17, 1152 parties, 25.3 s

— Barème de Repousse 1, 1, 1 —
Question : Barème de Repousse 1, 1, 1
Référence : {"jeu": "v1.0-rc5 par défaut"}
Variante  : {"repousse_symbols": [1, 1, 1]}
Écart = variante - référence, en arbres au score officiel (seuil d'intérêt : 1.0 arbre)
- B3_ATTENTIF / fin anticipée avec bonus : -0.18 arbre(s), IC95 [-0.39 ; +0.04], réf. 32.73 | fins anticipées 21.88 % (+0.0) | 96 paires, 6.4 s | NEGLIGEABLE (PRECISION_ATTEINTE)
Robustesse : A_CONFIRMER (1 cellule(s), heuristique)
Traçabilité : commit 9ece71d, PyPy 3.11.17, 192 parties, 6.5 s
Question : Barème de Repousse 1, 1, 1
Référence : {"jeu": "v1.0-rc5 par défaut"}
Variante  : {"repousse_symbols": [1, 1, 1]}
Écart = variante - référence, en arbres au score officiel (seuil d'intérêt : 1.0 arbre)
- B4_EXPERT / fin anticipée avec bonus : +0.12 arbre(s), IC95 [-0.22 ; +0.46], réf. 32.9 | fins anticipées 42.71 % (+1.8) | 384 paires, 73.3 s | NEGLIGEABLE (PLAFOND_DE_PAIRES)
Robustesse : A_CONFIRMER (1 cellule(s), recherche)
Traçabilité : commit 9ece71d, PyPy 3.11.17, 768 parties, 73.4 s

Cause des défaites : 576 parties par bras, mêmes tables et mêmes tirages
Jeu : v1.0-rc5 par défaut ; variante : repousse_symbols=[1, 1, 1]
B3_ATTENTIF / jeu de base — sur 100 arbres au départ : 58.8 debout, 8.1 repoussés au Décompte, 1.7 restés souches, 15.3 retirés par une Percée, 16.1 retirés par une Coupe rase (score 66.9 % ; fins anticipées 24.7 % ; 6.7 tuiles bâties)
B3_ATTENTIF / jeu de base — sur 100 machines piochées (23.4 par partie) : 11.2 parées, 8.1 piégées, 6.0 altérées, 6.1 étouffées à l'Engagement, 12.6 étouffées par un Rêve, 0.1 étouffées par le Toucan, 0.9 captives de l'Anaconda, 45.0 Percées ordinaires, 10.0 Coupes rases
B3_ATTENTIF / jeu de base — bois retiré, sur 100 arbres au départ : Coupe rase au cœur 13.1, devant Le Patron 3.0, Bulldozer 13.5, Abatteuse 1.8 ; rangs 1 à 5 : 1.6 / 2.8 / 5.8 / 8.2 / 13.1 ; Tours 1 à 7 : 5.9 / 5.4 / 4.9 / 4.4 / 4.1 / 3.8 / 3.0
B3_ATTENTIF / jeu de base — cœurs tombés : 36.0 % des rayons, dont 25 % sans aucune défense, 31 % à un point de défense près, et 62 % sous la Tactique Au loin ; hors du cœur, 79 % des Percées frappent une parcelle sans défense
B3_ATTENTIF / variante — sur 100 arbres au départ : 58.8 debout, 7.5 repoussés au Décompte, 2.3 restés souches, 15.3 retirés par une Percée, 16.1 retirés par une Coupe rase (score 66.3 % ; fins anticipées 24.7 % ; 6.7 tuiles bâties)
B3_ATTENTIF / variante — sur 100 machines piochées (23.4 par partie) : 11.2 parées, 8.1 piégées, 6.0 altérées, 6.2 étouffées à l'Engagement, 12.6 étouffées par un Rêve, 0.1 étouffées par le Toucan, 0.9 captives de l'Anaconda, 45.0 Percées ordinaires, 10.0 Coupes rases
B3_ATTENTIF / variante — bois retiré, sur 100 arbres au départ : Coupe rase au cœur 13.1, devant Le Patron 3.0, Bulldozer 13.5, Abatteuse 1.8 ; rangs 1 à 5 : 1.6 / 2.8 / 5.8 / 8.1 / 13.1 ; Tours 1 à 7 : 5.9 / 5.4 / 5.0 / 4.4 / 4.1 / 3.7 / 2.9
B3_ATTENTIF / variante — cœurs tombés : 36.1 % des rayons, dont 25 % sans aucune défense, 31 % à un point de défense près, et 62 % sous la Tactique Au loin ; hors du cœur, 79 % des Percées frappent une parcelle sans défense
Écarts établis, B3_ATTENTIF / jeu de base -> B3_ATTENTIF / variante (au plus 10% de fausses découvertes) :
- repoussés au Décompte : -0.6 [-0.7 ; -0.5]
- restés souches : +0.6 [+0.5 ; +0.7]
- score en % de forêt : -0.6 [-0.7 ; -0.5]
Traçabilité : commit 9ece71d, PyPy 3.11.17, 1152 parties, 24.6 s

— Barème de Repousse 1, 2, 2 —
Question : Barème de Repousse 1, 2, 2
Référence : {"jeu": "v1.0-rc5 par défaut"}
Variante  : {"repousse_symbols": [1, 2, 2]}
Écart = variante - référence, en arbres au score officiel (seuil d'intérêt : 1.0 arbre)
- B3_ATTENTIF / fin anticipée avec bonus : +0.12 arbre(s), IC95 [+0.02 ; +0.23], réf. 32.73 | fins anticipées 21.88 % (+0.0) | 96 paires, 6.5 s | NEGLIGEABLE (PRECISION_ATTEINTE)
Robustesse : A_CONFIRMER (1 cellule(s), heuristique)
Traçabilité : commit 9ece71d, PyPy 3.11.17, 192 parties, 6.5 s
Question : Barème de Repousse 1, 2, 2
Référence : {"jeu": "v1.0-rc5 par défaut"}
Variante  : {"repousse_symbols": [1, 2, 2]}
Écart = variante - référence, en arbres au score officiel (seuil d'intérêt : 1.0 arbre)
- B4_EXPERT / fin anticipée avec bonus : +0.56 arbre(s), IC95 [+0.19 ; +0.92], réf. 32.9 | fins anticipées 42.71 % (+0.8) | 384 paires, 71.3 s | NEGLIGEABLE (PLAFOND_DE_PAIRES)
Robustesse : A_CONFIRMER (1 cellule(s), recherche)
Traçabilité : commit 9ece71d, PyPy 3.11.17, 768 parties, 71.4 s

Cause des défaites : 576 parties par bras, mêmes tables et mêmes tirages
Jeu : v1.0-rc5 par défaut ; variante : repousse_symbols=[1, 2, 2]
B3_ATTENTIF / jeu de base — sur 100 arbres au départ : 58.8 debout, 8.1 repoussés au Décompte, 1.7 restés souches, 15.3 retirés par une Percée, 16.1 retirés par une Coupe rase (score 66.9 % ; fins anticipées 24.7 % ; 6.7 tuiles bâties)
B3_ATTENTIF / jeu de base — sur 100 machines piochées (23.4 par partie) : 11.2 parées, 8.1 piégées, 6.0 altérées, 6.1 étouffées à l'Engagement, 12.6 étouffées par un Rêve, 0.1 étouffées par le Toucan, 0.9 captives de l'Anaconda, 45.0 Percées ordinaires, 10.0 Coupes rases
B3_ATTENTIF / jeu de base — bois retiré, sur 100 arbres au départ : Coupe rase au cœur 13.1, devant Le Patron 3.0, Bulldozer 13.5, Abatteuse 1.8 ; rangs 1 à 5 : 1.6 / 2.8 / 5.8 / 8.2 / 13.1 ; Tours 1 à 7 : 5.9 / 5.4 / 4.9 / 4.4 / 4.1 / 3.8 / 3.0
B3_ATTENTIF / jeu de base — cœurs tombés : 36.0 % des rayons, dont 25 % sans aucune défense, 31 % à un point de défense près, et 62 % sous la Tactique Au loin ; hors du cœur, 79 % des Percées frappent une parcelle sans défense
B3_ATTENTIF / variante — sur 100 arbres au départ : 58.8 debout, 8.7 repoussés au Décompte, 1.2 restés souches, 15.2 retirés par une Percée, 16.0 retirés par une Coupe rase (score 67.5 % ; fins anticipées 24.8 % ; 6.7 tuiles bâties)
B3_ATTENTIF / variante — sur 100 machines piochées (23.4 par partie) : 11.2 parées, 8.2 piégées, 6.0 altérées, 6.2 étouffées à l'Engagement, 12.5 étouffées par un Rêve, 0.1 étouffées par le Toucan, 0.9 captives de l'Anaconda, 45.0 Percées ordinaires, 10.0 Coupes rases
B3_ATTENTIF / variante — bois retiré, sur 100 arbres au départ : Coupe rase au cœur 13.1, devant Le Patron 2.9, Bulldozer 13.4, Abatteuse 1.8 ; rangs 1 à 5 : 1.6 / 2.8 / 5.8 / 8.1 / 13.1 ; Tours 1 à 7 : 5.9 / 5.4 / 4.9 / 4.3 / 4.1 / 3.7 / 3.0
B3_ATTENTIF / variante — cœurs tombés : 36.0 % des rayons, dont 25 % sans aucune défense, 31 % à un point de défense près, et 62 % sous la Tactique Au loin ; hors du cœur, 79 % des Percées frappent une parcelle sans défense
Écarts établis, B3_ATTENTIF / jeu de base -> B3_ATTENTIF / variante (au plus 10% de fausses découvertes) :
- repoussés au Décompte : +0.6 [+0.5 ; +0.7]
- score en % de forêt : +0.6 [+0.4 ; +0.8]
- restés souches : -0.5 [-0.6 ; -0.4]
Traçabilité : commit 9ece71d, PyPy 3.11.17, 1152 parties, 24.6 s

— Barème de Repousse 2, 2, 2 —
Question : Barème de Repousse 2, 2, 2
Référence : {"jeu": "v1.0-rc5 par défaut"}
Variante  : {"repousse_symbols": [2, 2, 2]}
Écart = variante - référence, en arbres au score officiel (seuil d'intérêt : 1.0 arbre)
- B3_ATTENTIF / fin anticipée avec bonus : +0.19 arbre(s), IC95 [-0.04 ; +0.43], réf. 32.07 | fins anticipées 21.88 % (+1.0) | 192 paires, 10.3 s | NEGLIGEABLE (PRECISION_ATTEINTE)
Robustesse : A_CONFIRMER (1 cellule(s), heuristique)
Traçabilité : commit 9ece71d, PyPy 3.11.17, 384 parties, 10.3 s
Question : Barème de Repousse 2, 2, 2
Référence : {"jeu": "v1.0-rc5 par défaut"}
Variante  : {"repousse_symbols": [2, 2, 2]}
Écart = variante - référence, en arbres au score officiel (seuil d'intérêt : 1.0 arbre)
- B4_EXPERT / fin anticipée avec bonus : +0.46 arbre(s), IC95 [+0.06 ; +0.85], réf. 32.9 | fins anticipées 42.71 % (-0.5) | 384 paires, 71.1 s | NEGLIGEABLE (PLAFOND_DE_PAIRES)
Robustesse : A_CONFIRMER (1 cellule(s), recherche)
Traçabilité : commit 9ece71d, PyPy 3.11.17, 768 parties, 71.2 s

Cause des défaites : 576 parties par bras, mêmes tables et mêmes tirages
Jeu : v1.0-rc5 par défaut ; variante : repousse_symbols=[2, 2, 2]
B3_ATTENTIF / jeu de base — sur 100 arbres au départ : 58.8 debout, 8.1 repoussés au Décompte, 1.7 restés souches, 15.3 retirés par une Percée, 16.1 retirés par une Coupe rase (score 66.9 % ; fins anticipées 24.7 % ; 6.7 tuiles bâties)
B3_ATTENTIF / jeu de base — sur 100 machines piochées (23.4 par partie) : 11.2 parées, 8.1 piégées, 6.0 altérées, 6.1 étouffées à l'Engagement, 12.6 étouffées par un Rêve, 0.1 étouffées par le Toucan, 0.9 captives de l'Anaconda, 45.0 Percées ordinaires, 10.0 Coupes rases
B3_ATTENTIF / jeu de base — bois retiré, sur 100 arbres au départ : Coupe rase au cœur 13.1, devant Le Patron 3.0, Bulldozer 13.5, Abatteuse 1.8 ; rangs 1 à 5 : 1.6 / 2.8 / 5.8 / 8.2 / 13.1 ; Tours 1 à 7 : 5.9 / 5.4 / 4.9 / 4.4 / 4.1 / 3.8 / 3.0
B3_ATTENTIF / jeu de base — cœurs tombés : 36.0 % des rayons, dont 25 % sans aucune défense, 31 % à un point de défense près, et 62 % sous la Tactique Au loin ; hors du cœur, 79 % des Percées frappent une parcelle sans défense
B3_ATTENTIF / variante — sur 100 arbres au départ : 58.3 debout, 9.3 repoussés au Décompte, 0.8 restés souches, 15.4 retirés par une Percée, 16.3 retirés par une Coupe rase (score 67.5 % ; fins anticipées 24.5 % ; 6.8 tuiles bâties)
B3_ATTENTIF / variante — sur 100 machines piochées (23.4 par partie) : 11.1 parées, 8.1 piégées, 6.0 altérées, 5.6 étouffées à l'Engagement, 12.6 étouffées par un Rêve, 0.1 étouffées par le Toucan, 0.9 captives de l'Anaconda, 45.5 Percées ordinaires, 10.1 Coupes rases
B3_ATTENTIF / variante — bois retiré, sur 100 arbres au départ : Coupe rase au cœur 13.3, devant Le Patron 3.0, Bulldozer 13.6, Abatteuse 1.8 ; rangs 1 à 5 : 1.6 / 2.8 / 5.8 / 8.3 / 13.3 ; Tours 1 à 7 : 5.9 / 5.3 / 4.9 / 4.4 / 4.2 / 3.9 / 3.1
B3_ATTENTIF / variante — cœurs tombés : 36.5 % des rayons, dont 25 % sans aucune défense, 31 % à un point de défense près, et 62 % sous la Tactique Au loin ; hors du cœur, 79 % des Percées frappent une parcelle sans défense
Écarts établis, B3_ATTENTIF / jeu de base -> B3_ATTENTIF / variante (au plus 10% de fausses découvertes) :
- repoussés au Décompte : +1.2 [+0.9 ; +1.4]
- restés souches : -0.9 [-1.1 ; -0.8]
- score en % de forêt : +0.6 [+0.3 ; +0.9]
- debout : -0.5 [-0.9 ; -0.2]
- étouffées à l'Engagement : -0.5 [-0.7 ; -0.3]
- Percées ordinaires : +0.4 [+0.2 ; +0.7]
- arbres couchés en souches par l'Abatteuse : +0.3 [+0.1 ; +0.4]
Traçabilité : commit 9ece71d, PyPy 3.11.17, 1152 parties, 24.4 s

— Aucun Piège posé au départ —
Question : Aucun Piège posé au départ
Référence : {"jeu": "v1.0-rc5 par défaut"}
Variante  : {"dotation_pieges_poses": 0}
Écart = variante - référence, en arbres au score officiel (seuil d'intérêt : 1.0 arbre)
- B3_ATTENTIF / fin anticipée avec bonus : -0.65 arbre(s), IC95 [-0.88 ; -0.41], réf. 32.43 | fins anticipées 23.7 % (-0.3) | 384 paires, 17.0 s | NEGLIGEABLE (PRECISION_ATTEINTE)
Robustesse : A_CONFIRMER (1 cellule(s), heuristique)
Traçabilité : commit 9ece71d, PyPy 3.11.17, 768 parties, 17.1 s
Question : Aucun Piège posé au départ
Référence : {"jeu": "v1.0-rc5 par défaut"}
Variante  : {"dotation_pieges_poses": 0}
Écart = variante - référence, en arbres au score officiel (seuil d'intérêt : 1.0 arbre)
- B4_EXPERT / fin anticipée avec bonus : -0.88 arbre(s), IC95 [-1.27 ; -0.48], réf. 32.9 | fins anticipées 42.71 % (-2.1) | 384 paires, 72.9 s | EFFET_NEGATIF (PLAFOND_DE_PAIRES)
Robustesse : A_CONFIRMER (1 cellule(s), recherche)
Traçabilité : commit 9ece71d, PyPy 3.11.17, 768 parties, 73.0 s

Cause des défaites : 576 parties par bras, mêmes tables et mêmes tirages
Jeu : v1.0-rc5 par défaut ; variante : dotation_pieges_poses=0
B3_ATTENTIF / jeu de base — sur 100 arbres au départ : 58.8 debout, 8.1 repoussés au Décompte, 1.7 restés souches, 15.3 retirés par une Percée, 16.1 retirés par une Coupe rase (score 66.9 % ; fins anticipées 24.7 % ; 6.7 tuiles bâties)
B3_ATTENTIF / jeu de base — sur 100 machines piochées (23.4 par partie) : 11.2 parées, 8.1 piégées, 6.0 altérées, 6.1 étouffées à l'Engagement, 12.6 étouffées par un Rêve, 0.1 étouffées par le Toucan, 0.9 captives de l'Anaconda, 45.0 Percées ordinaires, 10.0 Coupes rases
B3_ATTENTIF / jeu de base — bois retiré, sur 100 arbres au départ : Coupe rase au cœur 13.1, devant Le Patron 3.0, Bulldozer 13.5, Abatteuse 1.8 ; rangs 1 à 5 : 1.6 / 2.8 / 5.8 / 8.2 / 13.1 ; Tours 1 à 7 : 5.9 / 5.4 / 4.9 / 4.4 / 4.1 / 3.8 / 3.0
B3_ATTENTIF / jeu de base — cœurs tombés : 36.0 % des rayons, dont 25 % sans aucune défense, 31 % à un point de défense près, et 62 % sous la Tactique Au loin ; hors du cœur, 79 % des Percées frappent une parcelle sans défense
B3_ATTENTIF / variante — sur 100 arbres au départ : 57.1 debout, 8.3 repoussés au Décompte, 1.9 restés souches, 16.0 retirés par une Percée, 16.6 retirés par une Coupe rase (score 65.5 % ; fins anticipées 25.0 % ; 6.7 tuiles bâties)
B3_ATTENTIF / variante — sur 100 machines piochées (23.5 par partie) : 11.4 parées, 6.0 piégées, 5.9 altérées, 6.0 étouffées à l'Engagement, 12.6 étouffées par un Rêve, 0.1 étouffées par le Toucan, 0.9 captives de l'Anaconda, 46.8 Percées ordinaires, 10.3 Coupes rases
B3_ATTENTIF / variante — bois retiré, sur 100 arbres au départ : Coupe rase au cœur 13.6, devant Le Patron 3.0, Bulldozer 14.1, Abatteuse 1.9 ; rangs 1 à 5 : 1.6 / 2.8 / 6.1 / 8.6 / 13.6 ; Tours 1 à 7 : 6.1 / 5.6 / 5.2 / 4.4 / 4.2 / 3.9 / 3.1
B3_ATTENTIF / variante — cœurs tombés : 37.3 % des rayons, dont 24 % sans aucune défense, 29 % à un point de défense près, et 59 % sous la Tactique Au loin ; hors du cœur, 79 % des Percées frappent une parcelle sans défense
Écarts établis, B3_ATTENTIF / jeu de base -> B3_ATTENTIF / variante (au plus 10% de fausses découvertes) :
- piégées : -2.2 [-2.5 ; -1.9]
- Percées ordinaires : +1.8 [+1.4 ; +2.1]
- debout : -1.7 [-2.1 ; -1.2]
- score en % de forêt : -1.4 [-1.9 ; -1.0]
- cœurs tombés, en % des rayons : +1.3 [+0.5 ; +2.1]
- arbres couchés en souches par l'Abatteuse : +0.9 [+0.6 ; +1.2]
- retirés par une Percée : +0.7 [+0.4 ; +0.9]
- retirés par le Bulldozer : +0.6 [+0.3 ; +0.8]
- retirés par une Coupe rase : +0.5 [+0.2 ; +0.9]
- retirés par une Coupe rase au cœur : +0.5 [+0.2 ; +0.8]
- retirés au rang 5 : +0.5 [+0.2 ; +0.8]
- retirés au rang 4 : +0.4 [+0.2 ; +0.6]
- Percées hors du cœur par partie : +0.4 [+0.3 ; +0.6]
- Percées hors du cœur sans aucune défense, par partie : +0.4 [+0.3 ; +0.5]
- et 7 autres lignes établies, plus petites (JSON complet)
Traçabilité : commit 9ece71d, PyPy 3.11.17, 1152 parties, 24.3 s

— Deux Pièges posés au départ —
Question : Deux Pièges posés au départ
Référence : {"jeu": "v1.0-rc5 par défaut"}
Variante  : {"dotation_pieges_poses": 2}
Écart = variante - référence, en arbres au score officiel (seuil d'intérêt : 1.0 arbre)
- B3_ATTENTIF / fin anticipée avec bonus : +0.42 arbre(s), IC95 [+0.17 ; +0.67], réf. 32.6 | fins anticipées 23.57 % (-1.0) | 768 paires, 26.5 s | NEGLIGEABLE (PRECISION_ATTEINTE)
Robustesse : A_CONFIRMER (1 cellule(s), heuristique)
Traçabilité : commit 9ece71d, PyPy 3.11.17, 1536 parties, 26.6 s
Question : Deux Pièges posés au départ
Référence : {"jeu": "v1.0-rc5 par défaut"}
Variante  : {"dotation_pieges_poses": 2}
Écart = variante - référence, en arbres au score officiel (seuil d'intérêt : 1.0 arbre)
- B4_EXPERT / fin anticipée avec bonus : +0.37 arbre(s), IC95 [-0.05 ; +0.79], réf. 32.9 | fins anticipées 42.71 % (-0.5) | 384 paires, 74.5 s | NEGLIGEABLE (PLAFOND_DE_PAIRES)
Robustesse : A_CONFIRMER (1 cellule(s), recherche)
Traçabilité : commit 9ece71d, PyPy 3.11.17, 768 parties, 74.6 s

Cause des défaites : 576 parties par bras, mêmes tables et mêmes tirages
Jeu : v1.0-rc5 par défaut ; variante : dotation_pieges_poses=2
B3_ATTENTIF / jeu de base — sur 100 arbres au départ : 58.8 debout, 8.1 repoussés au Décompte, 1.7 restés souches, 15.3 retirés par une Percée, 16.1 retirés par une Coupe rase (score 66.9 % ; fins anticipées 24.7 % ; 6.7 tuiles bâties)
B3_ATTENTIF / jeu de base — sur 100 machines piochées (23.4 par partie) : 11.2 parées, 8.1 piégées, 6.0 altérées, 6.1 étouffées à l'Engagement, 12.6 étouffées par un Rêve, 0.1 étouffées par le Toucan, 0.9 captives de l'Anaconda, 45.0 Percées ordinaires, 10.0 Coupes rases
B3_ATTENTIF / jeu de base — bois retiré, sur 100 arbres au départ : Coupe rase au cœur 13.1, devant Le Patron 3.0, Bulldozer 13.5, Abatteuse 1.8 ; rangs 1 à 5 : 1.6 / 2.8 / 5.8 / 8.2 / 13.1 ; Tours 1 à 7 : 5.9 / 5.4 / 4.9 / 4.4 / 4.1 / 3.8 / 3.0
B3_ATTENTIF / jeu de base — cœurs tombés : 36.0 % des rayons, dont 25 % sans aucune défense, 31 % à un point de défense près, et 62 % sous la Tactique Au loin ; hors du cœur, 79 % des Percées frappent une parcelle sans défense
B3_ATTENTIF / variante — sur 100 arbres au départ : 59.6 debout, 7.8 repoussés au Décompte, 1.6 restés souches, 15.5 retirés par une Percée, 15.5 retirés par une Coupe rase (score 67.4 % ; fins anticipées 24.0 % ; 6.5 tuiles bâties)
B3_ATTENTIF / variante — sur 100 machines piochées (23.3 par partie) : 11.2 parées, 8.4 piégées, 5.9 altérées, 6.2 étouffées à l'Engagement, 12.3 étouffées par un Rêve, 0.9 captives de l'Anaconda, 45.4 Percées ordinaires, 9.7 Coupes rases
B3_ATTENTIF / variante — bois retiré, sur 100 arbres au départ : Coupe rase au cœur 12.5, devant Le Patron 3.0, Bulldozer 13.6, Abatteuse 1.9 ; rangs 1 à 5 : 1.6 / 2.9 / 5.9 / 8.1 / 12.5 ; Tours 1 à 7 : 5.6 / 5.1 / 4.8 / 4.3 / 4.2 / 3.8 / 3.2
B3_ATTENTIF / variante — cœurs tombés : 34.2 % des rayons, dont 27 % sans aucune défense, 27 % à un point de défense près, et 60 % sous la Tactique Au loin ; hors du cœur, 79 % des Percées frappent une parcelle sans défense
Écarts établis, B3_ATTENTIF / jeu de base -> B3_ATTENTIF / variante (au plus 10% de fausses découvertes) :
- cœurs tombés, en % des rayons : -1.8 [-2.8 ; -0.7]
- debout : +0.8 [+0.3 ; +1.4]
- retirés par une Coupe rase : -0.6 [-1.0 ; -0.2]
- retirés par une Coupe rase au cœur : -0.6 [-1.0 ; -0.2]
- retirés au rang 5 : -0.6 [-1.0 ; -0.2]
- arbres couchés en souches par l'Abatteuse : -0.4 [-0.7 ; -0.1]
- repoussés au Décompte : -0.3 [-0.5 ; -0.1]
- Coupes rases : -0.3 [-0.5 ; -0.1]
- Infiltrés piochés par partie : +0.3 [+0.3 ; +0.4]
- retirés au Tour 1 : -0.3 [-0.4 ; -0.2]
- retirés au Tour 2 : -0.3 [-0.5 ; -0.1]
- tuiles bâties par partie : -0.2 [-0.3 ; -0.1]
Traçabilité : commit 9ece71d, PyPy 3.11.17, 1152 parties, 24.5 s

— Aucun anneau posé au départ —
Question : Aucun anneau posé au départ
Référence : {"jeu": "v1.0-rc5 par défaut"}
Variante  : {"dotation_anneaux_poses": 0}
Écart = variante - référence, en arbres au score officiel (seuil d'intérêt : 1.0 arbre)
- B3_ATTENTIF / fin anticipée avec bonus : -1.51 arbre(s), IC95 [-1.70 ; -1.32], réf. 32.6 | fins anticipées 23.57 % (-0.8) | 768 paires, 26.3 s | EFFET_NEGATIF (PRECISION_ATTEINTE)
Robustesse : A_CONFIRMER (1 cellule(s), heuristique)
Traçabilité : commit 9ece71d, PyPy 3.11.17, 1536 parties, 26.3 s
Question : Aucun anneau posé au départ
Référence : {"jeu": "v1.0-rc5 par défaut"}
Variante  : {"dotation_anneaux_poses": 0}
Écart = variante - référence, en arbres au score officiel (seuil d'intérêt : 1.0 arbre)
- B4_EXPERT / fin anticipée avec bonus : -1.27 arbre(s), IC95 [-1.69 ; -0.85], réf. 32.9 | fins anticipées 42.71 % (-2.6) | 384 paires, 73.7 s | EFFET_NEGATIF (PLAFOND_DE_PAIRES)
Robustesse : A_CONFIRMER (1 cellule(s), recherche)
Traçabilité : commit 9ece71d, PyPy 3.11.17, 768 parties, 73.8 s

Cause des défaites : 576 parties par bras, mêmes tables et mêmes tirages
Jeu : v1.0-rc5 par défaut ; variante : dotation_anneaux_poses=0
B3_ATTENTIF / jeu de base — sur 100 arbres au départ : 58.8 debout, 8.1 repoussés au Décompte, 1.7 restés souches, 15.3 retirés par une Percée, 16.1 retirés par une Coupe rase (score 66.9 % ; fins anticipées 24.7 % ; 6.7 tuiles bâties)
B3_ATTENTIF / jeu de base — sur 100 machines piochées (23.4 par partie) : 11.2 parées, 8.1 piégées, 6.0 altérées, 6.1 étouffées à l'Engagement, 12.6 étouffées par un Rêve, 0.1 étouffées par le Toucan, 0.9 captives de l'Anaconda, 45.0 Percées ordinaires, 10.0 Coupes rases
B3_ATTENTIF / jeu de base — bois retiré, sur 100 arbres au départ : Coupe rase au cœur 13.1, devant Le Patron 3.0, Bulldozer 13.5, Abatteuse 1.8 ; rangs 1 à 5 : 1.6 / 2.8 / 5.8 / 8.2 / 13.1 ; Tours 1 à 7 : 5.9 / 5.4 / 4.9 / 4.4 / 4.1 / 3.8 / 3.0
B3_ATTENTIF / jeu de base — cœurs tombés : 36.0 % des rayons, dont 25 % sans aucune défense, 31 % à un point de défense près, et 62 % sous la Tactique Au loin ; hors du cœur, 79 % des Percées frappent une parcelle sans défense
B3_ATTENTIF / variante — sur 100 arbres au départ : 55.4 debout, 8.6 repoussés au Décompte, 2.1 restés souches, 16.3 retirés par une Percée, 17.7 retirés par une Coupe rase (score 63.9 % ; fins anticipées 22.9 % ; 6.7 tuiles bâties)
B3_ATTENTIF / variante — sur 100 machines piochées (23.6 par partie) : 11.5 parées, 8.0 piégées, 2.8 altérées, 6.1 étouffées à l'Engagement, 12.6 étouffées par un Rêve, 0.1 étouffées par le Toucan, 0.9 captives de l'Anaconda, 47.2 Percées ordinaires, 10.8 Coupes rases
B3_ATTENTIF / variante — bois retiré, sur 100 arbres au départ : Coupe rase au cœur 14.7, devant Le Patron 3.0, Bulldozer 14.1, Abatteuse 2.2 ; rangs 1 à 5 : 1.6 / 2.8 / 6.0 / 8.8 / 14.7 ; Tours 1 à 7 : 6.3 / 6.3 / 5.5 / 4.9 / 4.2 / 3.8 / 3.1
B3_ATTENTIF / variante — cœurs tombés : 40.5 % des rayons, dont 28 % sans aucune défense, 28 % à un point de défense près, et 61 % sous la Tactique Au loin ; hors du cœur, 78 % des Percées frappent une parcelle sans défense
Écarts établis, B3_ATTENTIF / jeu de base -> B3_ATTENTIF / variante (au plus 10% de fausses découvertes) :
- cœurs tombés, en % des rayons : +4.5 [+3.5 ; +5.4]
- debout : -3.4 [-3.9 ; -3.0]
- altérées : -3.2 [-3.5 ; -2.9]
- score en % de forêt : -3.0 [-3.4 ; -2.5]
- Percées ordinaires : +2.1 [+1.8 ; +2.5]
- arbres couchés en souches par l'Abatteuse : +1.9 [+1.6 ; +2.1]
- retirés par une Coupe rase : +1.7 [+1.3 ; +2.0]
- retirés par une Coupe rase au cœur : +1.6 [+1.3 ; +2.0]
- retirés au rang 5 : +1.6 [+1.3 ; +2.0]
- retirés par une Percée : +0.9 [+0.7 ; +1.1]
- retirés au Tour 2 : +0.9 [+0.7 ; +1.1]
- Coupes rases : +0.8 [+0.6 ; +1.0]
- retirés au rang 4 : +0.7 [+0.5 ; +0.9]
- retirés par le Bulldozer : +0.6 [+0.4 ; +0.8]
- et 13 autres lignes établies, plus petites (JSON complet)
Traçabilité : commit 9ece71d, PyPy 3.11.17, 1152 parties, 24.6 s

— Deux anneaux posés au départ —
Question : Deux anneaux posés au départ
Référence : {"jeu": "v1.0-rc5 par défaut"}
Variante  : {"dotation_anneaux_poses": 2}
Écart = variante - référence, en arbres au score officiel (seuil d'intérêt : 1.0 arbre)
- B3_ATTENTIF / fin anticipée avec bonus : +0.68 arbre(s), IC95 [+0.46 ; +0.90], réf. 32.07 | fins anticipées 21.88 % (+2.6) | 192 paires, 10.6 s | NEGLIGEABLE (PRECISION_ATTEINTE)
Robustesse : A_CONFIRMER (1 cellule(s), heuristique)
Traçabilité : commit 9ece71d, PyPy 3.11.17, 384 parties, 10.6 s
Question : Deux anneaux posés au départ
Référence : {"jeu": "v1.0-rc5 par défaut"}
Variante  : {"dotation_anneaux_poses": 2}
Écart = variante - référence, en arbres au score officiel (seuil d'intérêt : 1.0 arbre)
- B4_EXPERT / fin anticipée avec bonus : +0.53 arbre(s), IC95 [+0.26 ; +0.81], réf. 32.9 | fins anticipées 42.71 % (+1.0) | 384 paires, 73.3 s | NEGLIGEABLE (PLAFOND_DE_PAIRES)
Robustesse : A_CONFIRMER (1 cellule(s), recherche)
Traçabilité : commit 9ece71d, PyPy 3.11.17, 768 parties, 73.4 s

Cause des défaites : 576 parties par bras, mêmes tables et mêmes tirages
Jeu : v1.0-rc5 par défaut ; variante : dotation_anneaux_poses=2
B3_ATTENTIF / jeu de base — sur 100 arbres au départ : 58.8 debout, 8.1 repoussés au Décompte, 1.7 restés souches, 15.3 retirés par une Percée, 16.1 retirés par une Coupe rase (score 66.9 % ; fins anticipées 24.7 % ; 6.7 tuiles bâties)
B3_ATTENTIF / jeu de base — sur 100 machines piochées (23.4 par partie) : 11.2 parées, 8.1 piégées, 6.0 altérées, 6.1 étouffées à l'Engagement, 12.6 étouffées par un Rêve, 0.1 étouffées par le Toucan, 0.9 captives de l'Anaconda, 45.0 Percées ordinaires, 10.0 Coupes rases
B3_ATTENTIF / jeu de base — bois retiré, sur 100 arbres au départ : Coupe rase au cœur 13.1, devant Le Patron 3.0, Bulldozer 13.5, Abatteuse 1.8 ; rangs 1 à 5 : 1.6 / 2.8 / 5.8 / 8.2 / 13.1 ; Tours 1 à 7 : 5.9 / 5.4 / 4.9 / 4.4 / 4.1 / 3.8 / 3.0
B3_ATTENTIF / jeu de base — cœurs tombés : 36.0 % des rayons, dont 25 % sans aucune défense, 31 % à un point de défense près, et 62 % sous la Tactique Au loin ; hors du cœur, 79 % des Percées frappent une parcelle sans défense
B3_ATTENTIF / variante — sur 100 arbres au départ : 60.2 debout, 7.7 repoussés au Décompte, 1.5 restés souches, 14.9 retirés par une Percée, 15.6 retirés par une Coupe rase (score 67.9 % ; fins anticipées 24.5 % ; 6.7 tuiles bâties)
B3_ATTENTIF / variante — sur 100 machines piochées (23.4 par partie) : 11.1 parées, 8.1 piégées, 8.0 altérées, 6.2 étouffées à l'Engagement, 12.3 étouffées par un Rêve, 0.1 étouffées par le Toucan, 0.9 captives de l'Anaconda, 43.5 Percées ordinaires, 9.7 Coupes rases
B3_ATTENTIF / variante — bois retiré, sur 100 arbres au départ : Coupe rase au cœur 12.8, devant Le Patron 2.9, Bulldozer 13.3, Abatteuse 1.7 ; rangs 1 à 5 : 1.5 / 2.7 / 5.6 / 7.9 / 12.8 ; Tours 1 à 7 : 5.9 / 5.3 / 4.7 / 4.2 / 3.9 / 3.7 / 2.9
B3_ATTENTIF / variante — cœurs tombés : 35.1 % des rayons, dont 25 % sans aucune défense, 31 % à un point de défense près, et 62 % sous la Tactique Au loin ; hors du cœur, 79 % des Percées frappent une parcelle sans défense
Écarts établis, B3_ATTENTIF / jeu de base -> B3_ATTENTIF / variante (au plus 10% de fausses découvertes) :
- altérées : +2.0 [+1.7 ; +2.3]
- Percées ordinaires : -1.5 [-1.8 ; -1.2]
- debout : +1.4 [+1.1 ; +1.7]
- arbres couchés en souches par l'Abatteuse : -1.1 [-1.3 ; -0.9]
- score en % de forêt : +1.0 [+0.7 ; +1.3]
- cœurs tombés, en % des rayons : -0.9 [-1.6 ; -0.3]
- repoussés au Décompte : -0.4 [-0.5 ; -0.2]
- retirés par une Percée : -0.4 [-0.5 ; -0.2]
- retirés par une Coupe rase : -0.4 [-0.7 ; -0.2]
- Percées hors du cœur par partie : -0.4 [-0.5 ; -0.3]
- Coupes rases : -0.3 [-0.4 ; -0.1]
- retirés par une Coupe rase au cœur : -0.3 [-0.6 ; -0.1]
- retirés au rang 5 : -0.3 [-0.6 ; -0.1]
- Percées hors du cœur sans aucune défense, par partie : -0.3 [-0.4 ; -0.2]
- et 8 autres lignes établies, plus petites (JSON complet)
Traçabilité : commit 9ece71d, PyPy 3.11.17, 1152 parties, 24.2 s

— Aucun Insecte posé au départ —
Question : Aucun Insecte posé au départ
Référence : {"jeu": "v1.0-rc5 par défaut"}
Variante  : {"dotation_insectes_poses": 0}
Écart = variante - référence, en arbres au score officiel (seuil d'intérêt : 1.0 arbre)
- B3_ATTENTIF / fin anticipée avec bonus : -0.07 arbre(s), IC95 [-0.24 ; +0.09], réf. 32.43 | fins anticipées 23.7 % (-0.5) | 384 paires, 16.8 s | NEGLIGEABLE (PRECISION_ATTEINTE)
Robustesse : A_CONFIRMER (1 cellule(s), heuristique)
Traçabilité : commit 9ece71d, PyPy 3.11.17, 768 parties, 16.9 s
Question : Aucun Insecte posé au départ
Référence : {"jeu": "v1.0-rc5 par défaut"}
Variante  : {"dotation_insectes_poses": 0}
Écart = variante - référence, en arbres au score officiel (seuil d'intérêt : 1.0 arbre)
- B4_EXPERT / fin anticipée avec bonus : -0.59 arbre(s), IC95 [-0.92 ; -0.26], réf. 32.9 | fins anticipées 42.71 % (-1.3) | 384 paires, 72.7 s | NEGLIGEABLE (PLAFOND_DE_PAIRES)
Robustesse : A_CONFIRMER (1 cellule(s), recherche)
Traçabilité : commit 9ece71d, PyPy 3.11.17, 768 parties, 72.9 s

Cause des défaites : 576 parties par bras, mêmes tables et mêmes tirages
Jeu : v1.0-rc5 par défaut ; variante : dotation_insectes_poses=0
B3_ATTENTIF / jeu de base — sur 100 arbres au départ : 58.8 debout, 8.1 repoussés au Décompte, 1.7 restés souches, 15.3 retirés par une Percée, 16.1 retirés par une Coupe rase (score 66.9 % ; fins anticipées 24.7 % ; 6.7 tuiles bâties)
B3_ATTENTIF / jeu de base — sur 100 machines piochées (23.4 par partie) : 11.2 parées, 8.1 piégées, 6.0 altérées, 6.1 étouffées à l'Engagement, 12.6 étouffées par un Rêve, 0.1 étouffées par le Toucan, 0.9 captives de l'Anaconda, 45.0 Percées ordinaires, 10.0 Coupes rases
B3_ATTENTIF / jeu de base — bois retiré, sur 100 arbres au départ : Coupe rase au cœur 13.1, devant Le Patron 3.0, Bulldozer 13.5, Abatteuse 1.8 ; rangs 1 à 5 : 1.6 / 2.8 / 5.8 / 8.2 / 13.1 ; Tours 1 à 7 : 5.9 / 5.4 / 4.9 / 4.4 / 4.1 / 3.8 / 3.0
B3_ATTENTIF / jeu de base — cœurs tombés : 36.0 % des rayons, dont 25 % sans aucune défense, 31 % à un point de défense près, et 62 % sous la Tactique Au loin ; hors du cœur, 79 % des Percées frappent une parcelle sans défense
B3_ATTENTIF / variante — sur 100 arbres au départ : 58.7 debout, 8.0 repoussés au Décompte, 1.6 restés souches, 15.6 retirés par une Percée, 16.0 retirés par une Coupe rase (score 66.7 % ; fins anticipées 25.7 % ; 6.7 tuiles bâties)
B3_ATTENTIF / variante — sur 100 machines piochées (23.4 par partie) : 10.1 parées, 8.2 piégées, 6.1 altérées, 6.1 étouffées à l'Engagement, 12.8 étouffées par un Rêve, 0.1 étouffées par le Toucan, 0.9 captives de l'Anaconda, 45.8 Percées ordinaires, 10.0 Coupes rases
B3_ATTENTIF / variante — bois retiré, sur 100 arbres au départ : Coupe rase au cœur 13.0, devant Le Patron 3.0, Bulldozer 13.8, Abatteuse 1.8 ; rangs 1 à 5 : 1.6 / 3.0 / 6.0 / 8.1 / 13.0 ; Tours 1 à 7 : 6.0 / 5.5 / 5.0 / 4.4 / 4.1 / 3.7 / 3.0
B3_ATTENTIF / variante — cœurs tombés : 35.7 % des rayons, dont 25 % sans aucune défense, 31 % à un point de défense près, et 62 % sous la Tactique Au loin ; hors du cœur, 81 % des Percées frappent une parcelle sans défense
Écarts établis, B3_ATTENTIF / jeu de base -> B3_ATTENTIF / variante (au plus 10% de fausses découvertes) :
- parées : -1.1 [-1.3 ; -0.8]
- Percées ordinaires : +0.8 [+0.5 ; +1.1]
- Percées hors du cœur sans aucune défense, par partie : +0.4 [+0.3 ; +0.5]
- retirés par une Percée : +0.3 [+0.1 ; +0.5]
- retirés par le Bulldozer : +0.3 [+0.1 ; +0.4]
- retirés au rang 2 : +0.2 [+0.2 ; +0.3]
- Percées hors du cœur par partie : +0.2 [+0.1 ; +0.2]
- retirés au Tour 1 : +0.1 [+0.1 ; +0.2]
Traçabilité : commit 9ece71d, PyPy 3.11.17, 1152 parties, 24.8 s

— Deux Insectes posés au départ —
Question : Deux Insectes posés au départ
Référence : {"jeu": "v1.0-rc5 par défaut"}
Variante  : {"dotation_insectes_poses": 2}
Écart = variante - référence, en arbres au score officiel (seuil d'intérêt : 1.0 arbre)
- B3_ATTENTIF / fin anticipée avec bonus : -0.05 arbre(s), IC95 [-0.27 ; +0.16], réf. 32.07 | fins anticipées 21.88 % (-2.1) | 192 paires, 10.6 s | NEGLIGEABLE (PRECISION_ATTEINTE)
Robustesse : A_CONFIRMER (1 cellule(s), heuristique)
Traçabilité : commit 9ece71d, PyPy 3.11.17, 384 parties, 10.7 s
Question : Deux Insectes posés au départ
Référence : {"jeu": "v1.0-rc5 par défaut"}
Variante  : {"dotation_insectes_poses": 2}
Écart = variante - référence, en arbres au score officiel (seuil d'intérêt : 1.0 arbre)
- B4_EXPERT / fin anticipée avec bonus : +0.80 arbre(s), IC95 [+0.43 ; +1.17], réf. 32.9 | fins anticipées 42.71 % (+3.1) | 384 paires, 74.3 s | EFFET_POSITIF (PLAFOND_DE_PAIRES)
Robustesse : A_CONFIRMER (1 cellule(s), recherche)
Traçabilité : commit 9ece71d, PyPy 3.11.17, 768 parties, 74.4 s

Cause des défaites : 576 parties par bras, mêmes tables et mêmes tirages
Jeu : v1.0-rc5 par défaut ; variante : dotation_insectes_poses=2
B3_ATTENTIF / jeu de base — sur 100 arbres au départ : 58.8 debout, 8.1 repoussés au Décompte, 1.7 restés souches, 15.3 retirés par une Percée, 16.1 retirés par une Coupe rase (score 66.9 % ; fins anticipées 24.7 % ; 6.7 tuiles bâties)
B3_ATTENTIF / jeu de base — sur 100 machines piochées (23.4 par partie) : 11.2 parées, 8.1 piégées, 6.0 altérées, 6.1 étouffées à l'Engagement, 12.6 étouffées par un Rêve, 0.1 étouffées par le Toucan, 0.9 captives de l'Anaconda, 45.0 Percées ordinaires, 10.0 Coupes rases
B3_ATTENTIF / jeu de base — bois retiré, sur 100 arbres au départ : Coupe rase au cœur 13.1, devant Le Patron 3.0, Bulldozer 13.5, Abatteuse 1.8 ; rangs 1 à 5 : 1.6 / 2.8 / 5.8 / 8.2 / 13.1 ; Tours 1 à 7 : 5.9 / 5.4 / 4.9 / 4.4 / 4.1 / 3.8 / 3.0
B3_ATTENTIF / jeu de base — cœurs tombés : 36.0 % des rayons, dont 25 % sans aucune défense, 31 % à un point de défense près, et 62 % sous la Tactique Au loin ; hors du cœur, 79 % des Percées frappent une parcelle sans défense
B3_ATTENTIF / variante — sur 100 arbres au départ : 58.5 debout, 8.2 repoussés au Décompte, 1.8 restés souches, 15.0 retirés par une Percée, 16.5 retirés par une Coupe rase (score 66.7 % ; fins anticipées 25.0 % ; 6.7 tuiles bâties)
B3_ATTENTIF / variante — sur 100 machines piochées (23.3 par partie) : 12.1 parées, 8.0 piégées, 5.8 altérées, 5.8 étouffées à l'Engagement, 12.5 étouffées par un Rêve, 0.1 étouffées par le Toucan, 0.8 captives de l'Anaconda, 44.8 Percées ordinaires, 10.2 Coupes rases
B3_ATTENTIF / variante — bois retiré, sur 100 arbres au départ : Coupe rase au cœur 13.6, devant Le Patron 2.8, Bulldozer 13.2, Abatteuse 1.8 ; rangs 1 à 5 : 1.5 / 2.8 / 5.6 / 8.0 / 13.6 ; Tours 1 à 7 : 5.7 / 5.3 / 5.0 / 4.3 / 4.1 / 3.9 / 3.1
B3_ATTENTIF / variante — cœurs tombés : 37.5 % des rayons, dont 24 % sans aucune défense, 24 % à un point de défense près, et 59 % sous la Tactique Au loin ; hors du cœur, 75 % des Percées frappent une parcelle sans défense
Écarts établis, B3_ATTENTIF / jeu de base -> B3_ATTENTIF / variante (au plus 10% de fausses découvertes) :
- cœurs tombés, en % des rayons : +1.5 [+0.9 ; +2.2]
- parées : +0.9 [+0.6 ; +1.2]
- retirés par une Coupe rase au cœur : +0.5 [+0.3 ; +0.8]
- retirés au rang 5 : +0.5 [+0.3 ; +0.8]
- Percées hors du cœur sans aucune défense, par partie : -0.5 [-0.6 ; -0.5]
- retirés par une Coupe rase : +0.4 [+0.1 ; +0.7]
- retirés par le Bulldozer : -0.4 [-0.5 ; -0.2]
- retirés par une Percée : -0.3 [-0.5 ; -0.2]
- étouffées à l'Engagement : -0.3 [-0.4 ; -0.1]
- retirés au rang 3 : -0.3 [-0.4 ; -0.1]
- altérées : -0.2 [-0.4 ; -0.1]
- retirés au Tour 1 : -0.2 [-0.2 ; -0.1]
Traçabilité : commit 9ece71d, PyPy 3.11.17, 1152 parties, 24.2 s

— Chiffres gravés 1, 1, 2, 3, 3 —
Question : Chiffres gravés 1, 1, 2, 3, 3
Référence : {"jeu": "v1.0-rc5 par défaut"}
Variante  : {"chiffres_graves": [1, 1, 2, 3, 3]}
Écart = variante - référence, en arbres au score officiel (seuil d'intérêt : 1.0 arbre)
- B3_ATTENTIF / fin anticipée avec bonus : -1.56 arbre(s), IC95 [-1.75 ; -1.38], réf. 32.75 | fins anticipées 24.87 % (+0.7) | 1536 paires, 40.9 s | EFFET_NEGATIF (PRECISION_ATTEINTE)
Robustesse : A_CONFIRMER (1 cellule(s), heuristique)
Traçabilité : commit 9ece71d, PyPy 3.11.17, 3072 parties, 41.0 s
Question : Chiffres gravés 1, 1, 2, 3, 3
Référence : {"jeu": "v1.0-rc5 par défaut"}
Variante  : {"chiffres_graves": [1, 1, 2, 3, 3]}
Écart = variante - référence, en arbres au score officiel (seuil d'intérêt : 1.0 arbre)
- B4_EXPERT / fin anticipée avec bonus : -1.65 arbre(s), IC95 [-2.17 ; -1.12], réf. 32.9 | fins anticipées 42.71 % (+1.0) | 384 paires, 75.7 s | EFFET_NEGATIF (PLAFOND_DE_PAIRES)
Robustesse : A_CONFIRMER (1 cellule(s), recherche)
Traçabilité : commit 9ece71d, PyPy 3.11.17, 768 parties, 75.7 s

Cause des défaites : 576 parties par bras, mêmes tables et mêmes tirages
Jeu : v1.0-rc5 par défaut ; variante : chiffres_graves=[1, 1, 2, 3, 3]
B3_ATTENTIF / jeu de base — sur 100 arbres au départ : 58.8 debout, 8.1 repoussés au Décompte, 1.7 restés souches, 15.3 retirés par une Percée, 16.1 retirés par une Coupe rase (score 66.9 % ; fins anticipées 24.7 % ; 6.7 tuiles bâties)
B3_ATTENTIF / jeu de base — sur 100 machines piochées (23.4 par partie) : 11.2 parées, 8.1 piégées, 6.0 altérées, 6.1 étouffées à l'Engagement, 12.6 étouffées par un Rêve, 0.1 étouffées par le Toucan, 0.9 captives de l'Anaconda, 45.0 Percées ordinaires, 10.0 Coupes rases
B3_ATTENTIF / jeu de base — bois retiré, sur 100 arbres au départ : Coupe rase au cœur 13.1, devant Le Patron 3.0, Bulldozer 13.5, Abatteuse 1.8 ; rangs 1 à 5 : 1.6 / 2.8 / 5.8 / 8.2 / 13.1 ; Tours 1 à 7 : 5.9 / 5.4 / 4.9 / 4.4 / 4.1 / 3.8 / 3.0
B3_ATTENTIF / jeu de base — cœurs tombés : 36.0 % des rayons, dont 25 % sans aucune défense, 31 % à un point de défense près, et 62 % sous la Tactique Au loin ; hors du cœur, 79 % des Percées frappent une parcelle sans défense
B3_ATTENTIF / variante — sur 100 arbres au départ : 56.0 debout, 7.6 repoussés au Décompte, 1.9 restés souches, 15.0 retirés par une Percée, 10.5 retirés par une Coupe rase (score 63.6 % ; fins anticipées 25.5 % ; 6.6 tuiles bâties)
B3_ATTENTIF / variante — sur 100 machines piochées (23.3 par partie) : 15.3 parées, 7.8 piégées, 5.8 altérées, 6.0 étouffées à l'Engagement, 11.9 étouffées par un Rêve, 0.1 étouffées par le Toucan, 0.8 captives de l'Anaconda, 44.0 Percées ordinaires, 8.3 Coupes rases
B3_ATTENTIF / variante — bois retiré, sur 100 arbres au départ : Coupe rase au cœur 7.6, devant Le Patron 2.9, Bulldozer 13.3, Abatteuse 1.6 ; rangs 1 à 5 : 1.6 / 2.8 / 5.8 / 7.7 / 7.6 ; Tours 1 à 7 : 4.1 / 4.3 / 3.8 / 3.6 / 3.4 / 3.4 / 3.0
B3_ATTENTIF / variante — cœurs tombés : 28.0 % des rayons, dont 38 % sans aucune défense, 38 % à un point de défense près, et 38 % sous la Tactique Au loin ; hors du cœur, 79 % des Percées frappent une parcelle sans défense
Écarts établis, B3_ATTENTIF / jeu de base -> B3_ATTENTIF / variante (au plus 10% de fausses découvertes) :
- cœurs tombés, en % des rayons : -8.0 [-9.4 ; -6.6]
- retirés par une Coupe rase : -5.6 [-6.1 ; -5.0]
- retirés par une Coupe rase au cœur : -5.5 [-5.9 ; -5.0]
- retirés au rang 5 : -5.5 [-5.9 ; -5.0]
- parées : +4.1 [+3.6 ; +4.6]
- score en % de forêt : -3.3 [-4.0 ; -2.7]
- debout : -2.8 [-3.5 ; -2.1]
- retirés au Tour 1 : -1.8 [-2.1 ; -1.5]
- Coupes rases : -1.7 [-2.0 ; -1.3]
- retirés au Tour 3 : -1.2 [-1.5 ; -0.9]
- retirés au Tour 2 : -1.1 [-1.3 ; -0.8]
- Percées ordinaires : -1.0 [-1.4 ; -0.5]
- retirés au Tour 4 : -0.8 [-1.1 ; -0.6]
- arbres couchés en souches par l'Abatteuse : -0.8 [-1.1 ; -0.5]
- et 13 autres lignes établies, plus petites (JSON complet)
Traçabilité : commit 9ece71d, PyPy 3.11.17, 1152 parties, 24.1 s

— Chiffres gravés 1, 2, 2, 3, 4 —
Question : Chiffres gravés 1, 2, 2, 3, 4
Référence : {"jeu": "v1.0-rc5 par défaut"}
Variante  : {"chiffres_graves": [1, 2, 2, 3, 4]}
Écart = variante - référence, en arbres au score officiel (seuil d'intérêt : 1.0 arbre)
- B3_ATTENTIF / fin anticipée avec bonus : +3.61 arbre(s), IC95 [+3.37 ; +3.85], réf. 32.43 | fins anticipées 23.7 % (-2.3) | 384 paires, 16.7 s | EFFET_POSITIF (PRECISION_ATTEINTE)
Robustesse : A_CONFIRMER (1 cellule(s), heuristique)
Traçabilité : commit 9ece71d, PyPy 3.11.17, 768 parties, 16.7 s
Question : Chiffres gravés 1, 2, 2, 3, 4
Référence : {"jeu": "v1.0-rc5 par défaut"}
Variante  : {"chiffres_graves": [1, 2, 2, 3, 4]}
Écart = variante - référence, en arbres au score officiel (seuil d'intérêt : 1.0 arbre)
- B4_EXPERT / fin anticipée avec bonus : +3.13 arbre(s), IC95 [+2.63 ; +3.63], réf. 32.9 | fins anticipées 42.71 % (-3.6) | 384 paires, 73.8 s | EFFET_POSITIF (PLAFOND_DE_PAIRES)
Robustesse : A_CONFIRMER (1 cellule(s), recherche)
Traçabilité : commit 9ece71d, PyPy 3.11.17, 768 parties, 73.9 s

Cause des défaites : 576 parties par bras, mêmes tables et mêmes tirages
Jeu : v1.0-rc5 par défaut ; variante : chiffres_graves=[1, 2, 2, 3, 4]
B3_ATTENTIF / jeu de base — sur 100 arbres au départ : 58.8 debout, 8.1 repoussés au Décompte, 1.7 restés souches, 15.3 retirés par une Percée, 16.1 retirés par une Coupe rase (score 66.9 % ; fins anticipées 24.7 % ; 6.7 tuiles bâties)
B3_ATTENTIF / jeu de base — sur 100 machines piochées (23.4 par partie) : 11.2 parées, 8.1 piégées, 6.0 altérées, 6.1 étouffées à l'Engagement, 12.6 étouffées par un Rêve, 0.1 étouffées par le Toucan, 0.9 captives de l'Anaconda, 45.0 Percées ordinaires, 10.0 Coupes rases
B3_ATTENTIF / jeu de base — bois retiré, sur 100 arbres au départ : Coupe rase au cœur 13.1, devant Le Patron 3.0, Bulldozer 13.5, Abatteuse 1.8 ; rangs 1 à 5 : 1.6 / 2.8 / 5.8 / 8.2 / 13.1 ; Tours 1 à 7 : 5.9 / 5.4 / 4.9 / 4.4 / 4.1 / 3.8 / 3.0
B3_ATTENTIF / jeu de base — cœurs tombés : 36.0 % des rayons, dont 25 % sans aucune défense, 31 % à un point de défense près, et 62 % sous la Tactique Au loin ; hors du cœur, 79 % des Percées frappent une parcelle sans défense
B3_ATTENTIF / variante — sur 100 arbres au départ : 65.6 debout, 8.7 repoussés au Décompte, 2.0 restés souches, 16.4 retirés par une Percée, 16.4 retirés par une Coupe rase (score 74.3 % ; fins anticipées 22.9 % ; 6.8 tuiles bâties)
B3_ATTENTIF / variante — sur 100 machines piochées (23.6 par partie) : 8.7 parées, 8.3 piégées, 6.0 altérées, 6.0 étouffées à l'Engagement, 12.6 étouffées par un Rêve, 0.1 étouffées par le Toucan, 0.9 captives de l'Anaconda, 47.3 Percées ordinaires, 10.2 Coupes rases
B3_ATTENTIF / variante — bois retiré, sur 100 arbres au départ : Coupe rase au cœur 13.0, devant Le Patron 3.4, Bulldozer 14.5, Abatteuse 1.9 ; rangs 1 à 5 : 1.4 / 4.6 / 5.8 / 8.0 / 13.0 ; Tours 1 à 7 : 6.4 / 5.6 / 4.9 / 4.4 / 4.3 / 3.9 / 3.3
B3_ATTENTIF / variante — cœurs tombés : 35.7 % des rayons, dont 25 % sans aucune défense, 31 % à un point de défense près, et 62 % sous la Tactique Au loin ; hors du cœur, 77 % des Percées frappent une parcelle sans défense
Écarts établis, B3_ATTENTIF / jeu de base -> B3_ATTENTIF / variante (au plus 10% de fausses découvertes) :
- score en % de forêt : +7.4 [+7.0 ; +7.8]
- debout : +6.8 [+6.3 ; +7.2]
- parées : -2.5 [-2.9 ; -2.1]
- Percées ordinaires : +2.2 [+1.8 ; +2.7]
- retirés au rang 2 : +1.8 [+1.6 ; +2.0]
- fins anticipées en % : -1.7 [-3.2 ; -0.3]
- arbres couchés en souches par l'Abatteuse : +1.3 [+1.0 ; +1.6]
- retirés par une Percée : +1.1 [+0.9 ; +1.3]
- retirés par le Bulldozer : +1.0 [+0.8 ; +1.2]
- repoussés au Décompte : +0.6 [+0.4 ; +0.8]
- Percées hors du cœur par partie : +0.6 [+0.5 ; +0.8]
- retirés au Tour 1 : +0.5 [+0.4 ; +0.6]
- retirés par une Coupe rase devant Le Patron, hors du cœur : +0.4 [+0.3 ; +0.6]
- restés souches : +0.3 [+0.1 ; +0.4]
- et 5 autres lignes établies, plus petites (JSON complet)
Traçabilité : commit 9ece71d, PyPy 3.11.17, 1152 parties, 24.9 s

— Chiffres gravés 1, 1, 1, 2, 3 —
Question : Chiffres gravés 1, 1, 1, 2, 3
Référence : {"jeu": "v1.0-rc5 par défaut"}
Variante  : {"chiffres_graves": [1, 1, 1, 2, 3]}
Écart = variante - référence, en arbres au score officiel (seuil d'intérêt : 1.0 arbre)
- B3_ATTENTIF / fin anticipée avec bonus : -7.60 arbre(s), IC95 [-7.87 ; -7.34], réf. 32.75 | fins anticipées 24.87 % (+5.5) | 1536 paires, 41.9 s | EFFET_NEGATIF (PLAFOND_DE_PAIRES)
Robustesse : A_CONFIRMER (1 cellule(s), heuristique)
Traçabilité : commit 9ece71d, PyPy 3.11.17, 3072 parties, 42.0 s
Question : Chiffres gravés 1, 1, 1, 2, 3
Référence : {"jeu": "v1.0-rc5 par défaut"}
Variante  : {"chiffres_graves": [1, 1, 1, 2, 3]}
Écart = variante - référence, en arbres au score officiel (seuil d'intérêt : 1.0 arbre)
- B4_EXPERT / fin anticipée avec bonus : -6.78 arbre(s), IC95 [-7.41 ; -6.14], réf. 32.9 | fins anticipées 42.71 % (+10.2) | 384 paires, 73.9 s | EFFET_NEGATIF (PLAFOND_DE_PAIRES)
Robustesse : A_CONFIRMER (1 cellule(s), recherche)
Traçabilité : commit 9ece71d, PyPy 3.11.17, 768 parties, 74.0 s

Cause des défaites : 576 parties par bras, mêmes tables et mêmes tirages
Jeu : v1.0-rc5 par défaut ; variante : chiffres_graves=[1, 1, 1, 2, 3]
B3_ATTENTIF / jeu de base — sur 100 arbres au départ : 58.8 debout, 8.1 repoussés au Décompte, 1.7 restés souches, 15.3 retirés par une Percée, 16.1 retirés par une Coupe rase (score 66.9 % ; fins anticipées 24.7 % ; 6.7 tuiles bâties)
B3_ATTENTIF / jeu de base — sur 100 machines piochées (23.4 par partie) : 11.2 parées, 8.1 piégées, 6.0 altérées, 6.1 étouffées à l'Engagement, 12.6 étouffées par un Rêve, 0.1 étouffées par le Toucan, 0.9 captives de l'Anaconda, 45.0 Percées ordinaires, 10.0 Coupes rases
B3_ATTENTIF / jeu de base — bois retiré, sur 100 arbres au départ : Coupe rase au cœur 13.1, devant Le Patron 3.0, Bulldozer 13.5, Abatteuse 1.8 ; rangs 1 à 5 : 1.6 / 2.8 / 5.8 / 8.2 / 13.1 ; Tours 1 à 7 : 5.9 / 5.4 / 4.9 / 4.4 / 4.1 / 3.8 / 3.0
B3_ATTENTIF / jeu de base — cœurs tombés : 36.0 % des rayons, dont 25 % sans aucune défense, 31 % à un point de défense près, et 62 % sous la Tactique Au loin ; hors du cœur, 79 % des Percées frappent une parcelle sans défense
B3_ATTENTIF / variante — sur 100 arbres au départ : 46.2 debout, 5.3 repoussés au Décompte, 0.6 restés souches, 11.4 retirés par une Percée, 9.3 retirés par une Coupe rase (score 51.5 % ; fins anticipées 30.2 % ; 6.5 tuiles bâties)
B3_ATTENTIF / variante — sur 100 machines piochées (22.8 par partie) : 22.0 parées, 7.7 piégées, 5.8 altérées, 5.9 étouffées à l'Engagement, 11.6 étouffées par un Rêve, 0.1 étouffées par le Toucan, 0.8 captives de l'Anaconda, 38.3 Percées ordinaires, 7.7 Coupes rases
B3_ATTENTIF / variante — bois retiré, sur 100 arbres au départ : Coupe rase au cœur 7.9, devant Le Patron 1.3, Bulldozer 10.2, Abatteuse 1.2 ; rangs 1 à 5 : 1.6 / 2.9 / 3.1 / 5.1 / 7.9 ; Tours 1 à 7 : 3.3 / 3.7 / 3.2 / 3.0 / 2.7 / 2.7 / 2.1
B3_ATTENTIF / variante — cœurs tombés : 29.1 % des rayons, dont 38 % sans aucune défense, 38 % à un point de défense près, et 38 % sous la Tactique Au loin ; hors du cœur, 86 % des Percées frappent une parcelle sans défense
Écarts établis, B3_ATTENTIF / jeu de base -> B3_ATTENTIF / variante (au plus 10% de fausses découvertes) :
- score en % de forêt : -15.4 [-16.2 ; -14.7]
- debout : -12.6 [-13.5 ; -11.8]
- parées : +10.8 [+10.1 ; +11.6]
- cœurs tombés, en % des rayons : -6.9 [-8.6 ; -5.3]
- retirés par une Coupe rase : -6.8 [-7.5 ; -6.2]
- arbres couchés en souches par l'Abatteuse : -6.8 [-7.2 ; -6.4]
- Percées ordinaires : -6.7 [-7.4 ; -6.0]
- fins anticipées en % : +5.6 [+2.7 ; +8.4]
- retirés par une Coupe rase au cœur : -5.2 [-5.7 ; -4.6]
- retirés au rang 5 : -5.2 [-5.7 ; -4.6]
- retirés par une Percée : -3.9 [-4.3 ; -3.6]
- retirés par le Bulldozer : -3.3 [-3.7 ; -3.0]
- retirés au rang 4 : -3.0 [-3.3 ; -2.7]
- repoussés au Décompte : -2.8 [-3.1 ; -2.5]
- et 22 autres lignes établies, plus petites (JSON complet)
Traçabilité : commit 9ece71d, PyPy 3.11.17, 1152 parties, 24.7 s

— Ordre de résolution au choix du joueur —
Question : Ordre de résolution au choix du joueur
Référence : {"jeu": "v1.0-rc5 par défaut"}
Variante  : {"auto_order_same_player": false}
Écart = variante - référence, en arbres au score officiel (seuil d'intérêt : 1.0 arbre)
- B3_ATTENTIF / fin anticipée avec bonus : +0.05 arbre(s), IC95 [-0.05 ; +0.15], réf. 32.73 | fins anticipées 21.88 % (+1.0) | 96 paires, 6.4 s | NEGLIGEABLE (PRECISION_ATTEINTE)
Robustesse : A_CONFIRMER (1 cellule(s), heuristique)
Traçabilité : commit 9ece71d, PyPy 3.11.17, 192 parties, 6.4 s
Question : Ordre de résolution au choix du joueur
Référence : {"jeu": "v1.0-rc5 par défaut"}
Variante  : {"auto_order_same_player": false}
Écart = variante - référence, en arbres au score officiel (seuil d'intérêt : 1.0 arbre)
- B4_EXPERT / fin anticipée avec bonus : -0.02 arbre(s), IC95 [-0.06 ; +0.02], réf. 33.61 | fins anticipées 45.83 % (-1.0) | 96 paires, 31.3 s | NEGLIGEABLE (PRECISION_ATTEINTE)
Robustesse : A_CONFIRMER (1 cellule(s), recherche)
Traçabilité : commit 9ece71d, PyPy 3.11.17, 192 parties, 31.4 s

Cause des défaites : 576 parties par bras, mêmes tables et mêmes tirages
Jeu : v1.0-rc5 par défaut ; variante : auto_order_same_player=false
B3_ATTENTIF / jeu de base — sur 100 arbres au départ : 58.8 debout, 8.1 repoussés au Décompte, 1.7 restés souches, 15.3 retirés par une Percée, 16.1 retirés par une Coupe rase (score 66.9 % ; fins anticipées 24.7 % ; 6.7 tuiles bâties)
B3_ATTENTIF / jeu de base — sur 100 machines piochées (23.4 par partie) : 11.2 parées, 8.1 piégées, 6.0 altérées, 6.1 étouffées à l'Engagement, 12.6 étouffées par un Rêve, 0.1 étouffées par le Toucan, 0.9 captives de l'Anaconda, 45.0 Percées ordinaires, 10.0 Coupes rases
B3_ATTENTIF / jeu de base — bois retiré, sur 100 arbres au départ : Coupe rase au cœur 13.1, devant Le Patron 3.0, Bulldozer 13.5, Abatteuse 1.8 ; rangs 1 à 5 : 1.6 / 2.8 / 5.8 / 8.2 / 13.1 ; Tours 1 à 7 : 5.9 / 5.4 / 4.9 / 4.4 / 4.1 / 3.8 / 3.0
B3_ATTENTIF / jeu de base — cœurs tombés : 36.0 % des rayons, dont 25 % sans aucune défense, 31 % à un point de défense près, et 62 % sous la Tactique Au loin ; hors du cœur, 79 % des Percées frappent une parcelle sans défense
B3_ATTENTIF / variante — sur 100 arbres au départ : 59.0 debout, 8.1 repoussés au Décompte, 1.7 restés souches, 15.2 retirés par une Percée, 15.9 retirés par une Coupe rase (score 67.2 % ; fins anticipées 24.8 % ; 6.7 tuiles bâties)
B3_ATTENTIF / variante — sur 100 machines piochées (23.4 par partie) : 11.2 parées, 8.1 piégées, 6.1 altérées, 6.2 étouffées à l'Engagement, 12.6 étouffées par un Rêve, 0.1 étouffées par le Toucan, 0.9 captives de l'Anaconda, 44.9 Percées ordinaires, 9.9 Coupes rases
B3_ATTENTIF / variante — bois retiré, sur 100 arbres au départ : Coupe rase au cœur 12.9, devant Le Patron 3.0, Bulldozer 13.5, Abatteuse 1.8 ; rangs 1 à 5 : 1.5 / 2.8 / 5.8 / 8.1 / 12.9 ; Tours 1 à 7 : 5.9 / 5.4 / 4.9 / 4.2 / 4.1 / 3.7 / 3.0
B3_ATTENTIF / variante — cœurs tombés : 35.6 % des rayons, dont 25 % sans aucune défense, 31 % à un point de défense près, et 62 % sous la Tactique Au loin ; hors du cœur, 79 % des Percées frappent une parcelle sans défense
Écarts établis, B3_ATTENTIF / jeu de base -> B3_ATTENTIF / variante (au plus 10% de fausses découvertes) :
- cœurs tombés, en % des rayons : -0.4 [-0.7 ; -0.1]
- score en % de forêt : +0.3 [+0.1 ; +0.4]
- debout : +0.2 [+0.1 ; +0.3]
- retirés par une Coupe rase : -0.2 [-0.3 ; -0.1]
- altérées : +0.1 [+0.1 ; +0.2]
Traçabilité : commit 9ece71d, PyPy 3.11.17, 1152 parties, 25.3 s
```

## Part de la chance

Durée : 400.4 s.

```text
Part de la chance : 160 tables (3, 4, 5, 6 joueurs ; NORMAL, DIFFICILE) × 4 pioches × 4 lancers de dés × 2 répliques
Jeu : v1.0-rc5 par défaut
B1_DEBUTANT : 37.9 % de forêt en moyenne (18.82 arbres), fins anticipées 0.0 %
- Chance, à table fixée : ±5.8 [5.4 ; 6.1] points de forêt d'une partie à l'autre, soit ±2.2 arbres à 3 joueurs, ±2.6 arbres à 4 joueurs, ±2.9 arbres à 5 joueurs, ±3.2 arbres à 6 joueurs
- D'où elle vient : pioche 45 % [37 ; 54], dés 7 % [3 ; 13], rencontre des deux 47 % [37 ; 58] ; si toute partie allait au Tour 7 : ±5.8 [5.4 ; 6.1] points
- Bruit propre au bot (même tirage rejoué) : ±6.3 [6.1 ; 6.5] points ; ce n'est pas de la chance
- Entre tables : 3 j. 37.4 %, 4 j. 37.3 %, 5 j. 38.0 %, 6 j. 38.7 % ; NORMAL 41.3 %, DIFFICILE 34.4 % ; à taille et difficulté égales, les compositions s'écartent de ±2.3 [1.7 ; 2.9] points
- Présence d'un Peuple (tables où il siège moins les autres, à taille et difficulté égales, en points) : MAMMIFERES +1.9 [+0.4 ; +3.3], REPTILES +0.2 [-1.4 ; +2.0], OISEAUX -1.7 [-3.0 ; +0.0], HUMAINS -2.2 [-3.7 ; -1.0], ENTITES +3.2 [+1.9 ; +4.5], INSECTES -1.7 [-3.1 ; -0.2]
B2_FAMILIAL : 41.0 % de forêt en moyenne (20.35 arbres), fins anticipées 1.2 %
- Chance, à table fixée : ±6.3 [5.9 ; 6.7] points de forêt d'une partie à l'autre, soit ±2.4 arbres à 3 joueurs, ±2.9 arbres à 4 joueurs, ±3.2 arbres à 5 joueurs, ±3.5 arbres à 6 joueurs
- D'où elle vient : pioche 48 % [41 ; 57], dés 11 % [5 ; 17], rencontre des deux 41 % [30 ; 50] ; si toute partie allait au Tour 7 : ±6.2 [5.8 ; 6.6] points
- Bruit propre au bot (même tirage rejoué) : ±7.4 [7.2 ; 7.7] points ; ce n'est pas de la chance
- Entre tables : 3 j. 40.0 %, 4 j. 40.8 %, 5 j. 41.2 %, 6 j. 41.8 % ; NORMAL 45.3 %, DIFFICILE 36.6 % ; à taille et difficulté égales, les compositions s'écartent de ±2.4 [1.8 ; 3.1] points
- Présence d'un Peuple (tables où il siège moins les autres, à taille et difficulté égales, en points) : MAMMIFERES -0.5 [-1.9 ; +1.2], REPTILES -0.4 [-2.3 ; +1.4], OISEAUX -2.7 [-4.2 ; -1.1], HUMAINS +2.1 [+0.6 ; +3.8], ENTITES +3.6 [+2.1 ; +5.1], INSECTES -2.2 [-3.8 ; -0.6]
B3_ATTENTIF : 65.7 % de forêt en moyenne (32.62 arbres), fins anticipées 22.8 %
- Chance, à table fixée : ±11.5 [11.0 ; 12.0] points de forêt d'une partie à l'autre, soit ±4.5 arbres à 3 joueurs, ±5.3 arbres à 4 joueurs, ±5.9 arbres à 5 joueurs, ±6.0 arbres à 6 joueurs
- D'où elle vient : pioche 42 % [36 ; 48], dés 5 % [2 ; 7], rencontre des deux 54 % [47 ; 60] ; si toute partie allait au Tour 7 : ±10.2 [9.8 ; 10.6] points
- Bruit propre au bot (même tirage rejoué) : ±0.0 [0.0 ; 0.0] points ; ce n'est pas de la chance
- Entre tables : 3 j. 64.2 %, 4 j. 66.6 %, 5 j. 66.1 %, 6 j. 66.1 % ; NORMAL 70.2 %, DIFFICILE 61.2 % ; à taille et difficulté égales, les compositions s'écartent de ±5.4 [4.4 ; 6.5] points
- Présence d'un Peuple (tables où il siège moins les autres, à taille et difficulté égales, en points) : MAMMIFERES -4.1 [-6.8 ; -1.4], REPTILES +5.6 [+2.6 ; +9.1], OISEAUX -1.5 [-4.6 ; +1.4], HUMAINS +6.4 [+3.7 ; +9.3], ENTITES +0.2 [-3.0 ; +3.2], INSECTES -6.6 [-9.4 ; -4.1]
B4_EXPERT : 65.9 % de forêt en moyenne (32.71 arbres), fins anticipées 41.9 %
- Chance, à table fixée : ±9.2 [8.6 ; 9.7] points de forêt d'une partie à l'autre, soit ±3.6 arbres à 3 joueurs, ±4.1 arbres à 4 joueurs, ±4.4 arbres à 5 joueurs, ±5.4 arbres à 6 joueurs
- D'où elle vient : pioche 56 % [48 ; 63], dés 9 % [5 ; 14], rencontre des deux 35 % [28 ; 43] ; si toute partie allait au Tour 7 : ±8.0 [7.6 ; 8.4] points
- Bruit propre au bot (même tirage rejoué) : ±8.6 [8.2 ; 9.0] points ; ce n'est pas de la chance
- Entre tables : 3 j. 63.9 %, 4 j. 67.0 %, 5 j. 66.4 %, 6 j. 66.3 % ; NORMAL 71.8 %, DIFFICILE 60.0 % ; à taille et difficulté égales, les compositions s'écartent de ±5.5 [4.6 ; 6.6] points
- Présence d'un Peuple (tables où il siège moins les autres, à taille et difficulté égales, en points) : MAMMIFERES -5.1 [-7.9 ; -2.3], REPTILES +3.3 [+0.3 ; +6.5], OISEAUX -4.4 [-7.4 ; -1.2], HUMAINS +8.3 [+5.6 ; +10.8], ENTITES +4.3 [+1.4 ; +7.4], INSECTES -6.5 [-9.6 ; -3.9]
Entre niveaux, sur les mêmes tables et les mêmes tirages :
- B1_DEBUTANT -> B2_FAMILIAL : +3.1 points de forêt [+2.7 ; +3.6] (+1.54 arbres), soit 0.51 fois la chance d'une partie ; B2_FAMILIAL fait mieux dans 59 % [58 ; 60] des parties séparées (61.3 % sur le même tirage) ; 140 partie(s) par équipe pour voir l'écart 4 fois sur 5
- B2_FAMILIAL -> B3_ATTENTIF : +24.8 points de forêt [+23.9 ; +25.8] (+12.26 arbres), soit 2.67 fois la chance d'une partie ; B3_ATTENTIF fait mieux dans 94 % [94 ; 95] des parties séparées (96.6 % sur le même tirage) ; 3 partie(s) par équipe pour voir l'écart 4 fois sur 5
- B3_ATTENTIF -> B4_EXPERT : +0.2 points de forêt [-0.7 ; +0.9] (+0.09 arbres), soit 0.01 fois la chance d'une partie ; B4_EXPERT fait mieux dans 50 % [47 ; 52] des parties séparées (49.2 % sur le même tirage) ; 99748 partie(s) par équipe pour voir l'écart 4 fois sur 5
- Part de chance sur cette échelle : 29 % [27 ; 31] de la variance du score (le reste est le niveau des joueurs) ; 1 palier(s) d'au moins une fois la chance
Traçabilité : commit 9ece71d, PyPy 3.11.17, 20480 parties, 400.4 s
```

## Synergies entre tuiles

Durée : 2420.7 s.

```text
Synergies entre tuiles, bot B3_ATTENTIF. Indice = score avec les deux pouvoirs, moins chacun seul, plus aucun des deux, en arbres (positif : synergie ; négatif : redondance)
Jeu : v1.0-rc5 par défaut
Dépistage dans le jeu complet : 1728 blocs (une table, un tirage) ; 435 paires jugées sur 435 vues, précision médiane ±0.38 arbre(s)
Synergies établies (taux de fausses découvertes 10 %) :
- #14 Le Téju × #17 Le Bivouac des Légionnaires : +0.52 [+0.32 ; +0.72] (519 blocs)
- #08 Le Boto × #12 L'Ibijau : +0.91 [+0.41 ; +1.42] (128 blocs)
- #14 Le Téju × #16 La Termitière-Cathédrale : +0.43 [+0.17 ; +0.68] (131 blocs)
- #08 Le Boto × #15 Le Colibri : +0.47 [+0.19 ; +0.76] (155 blocs)
- #19 La Ruche des Mélipones × #25 Le Rêve de la Petite Fille : +0.51 [+0.19 ; +0.83] (518 blocs)
- #17 Le Bivouac des Légionnaires × #28 Le Siffleur des Brumes : +0.73 [+0.24 ; +1.21] (153 blocs)
Redondances établies (taux de fausses découvertes 10 %) :
- #22 Le Rêve de l'Activiste × #23 Le Rêve de la Cheffe : -2.89 [-3.79 ; -2.00] (132 blocs)
- #06 L'Iguane vert × #17 Le Bivouac des Légionnaires : -2.16 [-3.01 ; -1.31] (128 blocs)
- #04 La Harpie féroce × #06 L'Iguane vert : -2.22 [-3.17 ; -1.27] (131 blocs)
- #06 L'Iguane vert × #16 La Termitière-Cathédrale : -1.60 [-2.42 ; -0.79] (156 blocs)
- #07 Le Tapir × #08 Le Boto : -1.65 [-2.55 ; -0.75] (131 blocs)
- #09 L'Anaconda vert × #22 Le Rêve de l'Activiste : -0.56 [-0.88 ; -0.24] (519 blocs)
- #16 La Termitière-Cathédrale × #17 Le Bivouac des Légionnaires : -1.85 [-3.00 ; -0.70] (131 blocs)
- #10 La Matamata × #22 Le Rêve de l'Activiste : -0.60 [-0.98 ; -0.22] (128 blocs)
- … et 3 autre(s), dans le fichier de sortie
Pistes les plus fortes, non établies :
- #02 Le Jaguar × #14 Le Téju : +0.55 [+0.16 ; +0.95] (128 blocs)
- #02 Le Jaguar × #23 Le Rêve de la Cheffe : +0.86 [+0.23 ; +1.48] (155 blocs)
- #16 La Termitière-Cathédrale × #28 Le Siffleur des Brumes : +0.73 [+0.20 ; +1.26] (154 blocs)
- #09 L'Anaconda vert × #21 Le Rêve de la Guerrière : -0.66 [-1.15 ; -0.17] (129 blocs)
Valeur des pouvoirs dans le jeu complet : les plus utiles #04 La Harpie féroce +1.8, #23 Le Rêve de la Cheffe +1.7, #17 Le Bivouac des Légionnaires +1.6 ; les moins utiles #18 Le Guêpier des Hautes Cimes -0.6, #07 Le Tapir -0.9, #16 La Termitière-Cathédrale -1.1
Tous les pouvoirs d'une table valent ensemble +6.96 [+6.68 ; +7.24] arbre(s) ; retirés un par un du jeu complet, ils coûtent au total +2.57 [+1.88 ; +3.26] ; écart -4.39 [-5.00 ; -3.78] : redondance d'ensemble (quand un pouvoir manque, les autres le remplacent en partie)
Plan 2 × 2 dans le jeu complet, sur des tirages neufs :
- #22 Le Rêve de l'Activiste × #23 Le Rêve de la Cheffe : -2.15 [-2.90 ; -1.39] arbre(s), 192 blocs (16 tables possibles) | REDONDANCE
- #14 Le Téju × #17 Le Bivouac des Légionnaires : +0.17 [-0.15 ; +0.48] arbre(s), 192 blocs (64 tables possibles) | NEGLIGEABLE
- #06 L'Iguane vert × #17 Le Bivouac des Légionnaires : -1.06 [-1.70 ; -0.42] arbre(s), 192 blocs (16 tables possibles) | REDONDANCE
- #04 La Harpie féroce × #06 L'Iguane vert : -1.24 [-1.94 ; -0.54] arbre(s), 192 blocs (16 tables possibles) | REDONDANCE
- #06 L'Iguane vert × #16 La Termitière-Cathédrale : -1.06 [-1.82 ; -0.31] arbre(s), 192 blocs (22 tables possibles) | REDONDANCE
- #07 Le Tapir × #08 Le Boto : -0.33 [-0.93 ; +0.26] arbre(s), 192 blocs (16 tables possibles) | NEGLIGEABLE
- #08 Le Boto × #12 L'Ibijau : +0.40 [-0.11 ; +0.90] arbre(s), 192 blocs (16 tables possibles) | NEGLIGEABLE
- #09 L'Anaconda vert × #22 Le Rêve de l'Activiste : -0.35 [-0.92 ; +0.21] arbre(s), 192 blocs (64 tables possibles) | NEGLIGEABLE
- #14 Le Téju × #16 La Termitière-Cathédrale : +0.29 [+0.05 ; +0.52] arbre(s), 192 blocs (16 tables possibles) | SYNERGIE
- #08 Le Boto × #15 Le Colibri : +0.14 [-0.14 ; +0.42] arbre(s), 192 blocs (22 tables possibles) | NEGLIGEABLE
- #16 La Termitière-Cathédrale × #17 Le Bivouac des Légionnaires : -0.93 [-1.70 ; -0.15] arbre(s), 192 blocs (16 tables possibles) | REDONDANCE
- #10 La Matamata × #22 Le Rêve de l'Activiste : +0.06 [-0.33 ; +0.45] arbre(s), 192 blocs (16 tables possibles) | NEGLIGEABLE
Traçabilité : commit 9ece71d, PyPy 3.11.17, 94752 parties, 590.1 s

Synergies entre tuiles, bot B4_EXPERT. Indice = score avec les deux pouvoirs, moins chacun seul, plus aucun des deux, en arbres (positif : synergie ; négatif : redondance)
Jeu : v1.0-rc5 par défaut
Dépistage dans le jeu complet : 576 blocs (une table, un tirage) ; 435 paires jugées sur 435 vues, précision médiane ±0.77 arbre(s)
Synergies établies : aucune
Redondances établies : aucune
Pistes les plus fortes, non établies :
- #06 L'Iguane vert × #23 Le Rêve de la Cheffe : +1.45 [+0.58 ; +2.33] (44 blocs)
- #10 La Matamata × #24 Le Rêve du Chamane : -1.21 [-1.97 ; -0.45] (43 blocs)
- #05 Le Toucan toco × #18 Le Guêpier des Hautes Cimes : -1.22 [-1.99 ; -0.45] (41 blocs)
- #22 Le Rêve de l'Activiste × #30 Le Tisseur de Lucioles : +1.96 [+0.65 ; +3.27] (51 blocs)
Valeur des pouvoirs dans le jeu complet : les plus utiles #23 Le Rêve de la Cheffe +2.9, #21 Le Rêve de la Guerrière +2.5, #25 Le Rêve de la Petite Fille +2.2 ; les moins utiles #10 La Matamata -0.2, #18 Le Guêpier des Hautes Cimes -0.8, #17 Le Bivouac des Légionnaires -0.8
Tous les pouvoirs d'une table valent ensemble +2.20 [+1.67 ; +2.73] arbre(s) ; retirés un par un du jeu complet, ils coûtent au total +3.77 [+2.16 ; +5.38] ; écart +1.57 [+0.22 ; +2.93] : complémentarité d'ensemble (retirer un pouvoir coûte plus que sa part)
Plan 2 × 2 dans le jeu complet, sur des tirages neufs :
- #06 L'Iguane vert × #23 Le Rêve de la Cheffe : +0.03 [-0.60 ; +0.66] arbre(s), 96 blocs (16 tables possibles) | NEGLIGEABLE
- #10 La Matamata × #24 Le Rêve du Chamane : -0.20 [-0.60 ; +0.20] arbre(s), 96 blocs (16 tables possibles) | NEGLIGEABLE
- #05 Le Toucan toco × #18 Le Guêpier des Hautes Cimes : -0.08 [-0.61 ; +0.44] arbre(s), 96 blocs (16 tables possibles) | NEGLIGEABLE
- #22 Le Rêve de l'Activiste × #30 Le Tisseur de Lucioles : -0.27 [-1.12 ; +0.58] arbre(s), 96 blocs (22 tables possibles) | INDETERMINE
- #18 Le Guêpier des Hautes Cimes × #28 Le Siffleur des Brumes : -0.30 [-1.49 ; +0.89] arbre(s), 96 blocs (16 tables possibles) | INDETERMINE
- #18 Le Guêpier des Hautes Cimes × #30 Le Tisseur de Lucioles : -0.12 [-0.68 ; +0.43] arbre(s), 96 blocs (16 tables possibles) | NEGLIGEABLE
Traçabilité : commit 9ece71d, PyPy 3.11.17, 30816 parties, 1830.6 s
```

## Apport de chaque Peuple

Durée : 578.7 s.

```text
Apport de chaque Peuple : 384 blocs (une table, un tirage, toutes les équipes mixtes B3_ATTENTIF / B1_DEBUTANT)
Jeu : v1.0-rc5 par défaut
Équipe toute forte : 65.4 % de forêt ; toute neutre : 37.9 % ; gain à partager : +13.67 [+12.93 ; +14.42] arbres par table
Peuple | apport de son jeu, en arbres [IC95] | poids (1 = part équitable) | écart à la part équitable | pouvoirs de ses tuiles | arbres debout sur son rayon (sur 11)
Humains | +7.77 [+7.35 ; +8.18] | 2.36 | +4.47 [+4.12 ; +4.82] | +2.19 [+1.58 ; +2.80] | 6.78
Reptiles | +3.27 [+2.98 ; +3.55] | 1.02 | +0.08 [-0.17 ; +0.33] | +0.46 [+0.11 ; +0.82] | 7.49
Insectes | +2.43 [+2.13 ; +2.74] | 0.83 | -0.48 [-0.73 ; -0.24] | +0.31 [-0.34 ; +0.97] | 5.15
Entites | +1.92 [+1.68 ; +2.16] | 0.65 | -1.03 [-1.26 ; -0.81] | +0.35 [+0.07 ; +0.63] | 6.67
Oiseaux | +1.88 [+1.64 ; +2.12] | 0.63 | -1.10 [-1.33 ; -0.87] | +0.52 [+0.10 ; +0.94] | 5.12
Mammiferes | +0.97 [+0.72 ; +1.22] | 0.34 | -1.92 [-2.13 ; -1.71] | -0.04 [-0.54 ; +0.45] | 6.61
Bien jouer à deux, moins la somme des deux : entre voisins +0.45 [+0.31 ; +0.59] arbre(s) ; sur les tables de 4 à 6 joueurs, seules à avoir des joueurs éloignés : entre voisins +0.38 [+0.23 ; +0.52], entre éloignés +0.21 [+0.08 ; +0.34] (positif : les deux se renforcent ; négatif : l'un compense l'autre)
Traçabilité : commit 9ece71d, PyPy 3.11.17, 13248 parties, 87.3 s

Apport de chaque Peuple : 384 blocs (une table, un tirage, toutes les équipes mixtes B3_ATTENTIF / B2_FAMILIAL)
Jeu : v1.0-rc5 par défaut
Équipe toute forte : 65.4 % de forêt ; toute neutre : 39.9 % ; gain à partager : +12.65 [+11.93 ; +13.36] arbres par table
Peuple | apport de son jeu, en arbres [IC95] | poids (1 = part équitable) | écart à la part équitable | pouvoirs de ses tuiles | arbres debout sur son rayon (sur 11)
Humains | +4.49 [+4.06 ; +4.91] | 1.52 | +1.53 [+1.16 ; +1.90] | +2.19 [+1.58 ; +2.80] | 6.78
Reptiles | +3.22 [+2.93 ; +3.51] | 1.1 | +0.29 [+0.03 ; +0.54] | +0.46 [+0.11 ; +0.82] | 7.49
Insectes | +2.67 [+2.37 ; +2.97] | 0.98 | -0.06 [-0.31 ; +0.18] | +0.31 [-0.34 ; +0.97] | 5.15
Entites | +2.50 [+2.20 ; +2.79] | 0.91 | -0.24 [-0.50 ; +0.02] | +0.35 [+0.07 ; +0.63] | 6.67
Oiseaux | +2.22 [+1.94 ; +2.49] | 0.79 | -0.60 [-0.83 ; -0.37] | +0.52 [+0.10 ; +0.94] | 5.12
Mammiferes | +1.78 [+1.48 ; +2.08] | 0.66 | -0.90 [-1.16 ; -0.65] | -0.04 [-0.54 ; +0.45] | 6.61
Bien jouer à deux, moins la somme des deux : entre voisins -1.03 [-1.18 ; -0.88] arbre(s) ; sur les tables de 4 à 6 joueurs, seules à avoir des joueurs éloignés : entre voisins -0.95 [-1.11 ; -0.80], entre éloignés -0.85 [-0.99 ; -0.71] (positif : les deux se renforcent ; négatif : l'un compense l'autre)
Traçabilité : commit 9ece71d, PyPy 3.11.17, 13248 parties, 112.3 s

Apport de chaque Peuple : 384 blocs (une table, un tirage, toutes les équipes mixtes B3_ATTENTIF / B0_UNIFORME)
Jeu : v1.0-rc5 par défaut
Équipe toute forte : 65.4 % de forêt ; toute neutre : 33.0 % ; gain à partager : +16.09 [+15.33 ; +16.85] arbres par table
Peuple | apport de son jeu, en arbres [IC95] | poids (1 = part équitable) | écart à la part équitable | pouvoirs de ses tuiles | arbres debout sur son rayon (sur 11)
Humains | +7.01 [+6.62 ; +7.40] | 1.85 | +3.21 [+2.89 ; +3.53] | +2.19 [+1.58 ; +2.80] | 6.78
Reptiles | +4.18 [+3.89 ; +4.47] | 1.13 | +0.48 [+0.22 ; +0.73] | +0.46 [+0.11 ; +0.82] | 7.49
Oiseaux | +2.81 [+2.52 ; +3.09] | 0.78 | -0.79 [-1.05 ; -0.54] | +0.52 [+0.10 ; +0.94] | 5.12
Mammiferes | +2.65 [+2.35 ; +2.94] | 0.77 | -0.80 [-1.05 ; -0.56] | -0.04 [-0.54 ; +0.45] | 6.61
Insectes | +2.65 [+2.36 ; +2.94] | 0.77 | -0.78 [-1.03 ; -0.52] | +0.31 [-0.34 ; +0.97] | 5.15
Entites | +2.15 [+1.91 ; +2.40] | 0.62 | -1.32 [-1.55 ; -1.09] | +0.35 [+0.07 ; +0.63] | 6.67
Bien jouer à deux, moins la somme des deux : entre voisins -0.45 [-0.61 ; -0.30] arbre(s) ; sur les tables de 4 à 6 joueurs, seules à avoir des joueurs éloignés : entre voisins -0.46 [-0.62 ; -0.30], entre éloignés -0.43 [-0.57 ; -0.29] (positif : les deux se renforcent ; négatif : l'un compense l'autre)
Traçabilité : commit 9ece71d, PyPy 3.11.17, 13248 parties, 83.2 s

Apport de chaque Peuple : 192 blocs (une table, un tirage, toutes les équipes mixtes B4_EXPERT / B1_DEBUTANT)
Jeu : v1.0-rc5 par défaut
Équipe toute forte : 66.9 % de forêt ; toute neutre : 38.5 % ; gain à partager : +14.07 [+13.00 ; +15.14] arbres par table
Peuple | apport de son jeu, en arbres [IC95] | poids (1 = part équitable) | écart à la part équitable | pouvoirs de ses tuiles | arbres debout sur son rayon (sur 11)
Humains | +6.88 [+6.29 ; +7.47] | 2.05 | +3.53 [+3.05 ; +4.00] | +4.60 [+3.58 ; +5.63] | 6.56
Reptiles | +4.15 [+3.68 ; +4.62] | 1.31 | +0.98 [+0.56 ; +1.41] | +0.15 [-0.51 ; +0.81] | 7.62
Entites | +2.82 [+2.42 ; +3.22] | 0.88 | -0.40 [-0.75 ; -0.04] | +2.10 [+1.25 ; +2.94] | 7.67
Insectes | +1.97 [+1.60 ; +2.35] | 0.66 | -1.01 [-1.36 ; -0.66] | -0.83 [-1.88 ; +0.22] | 5.11
Oiseaux | +1.47 [+1.08 ; +1.87] | 0.49 | -1.51 [-1.84 ; -1.18] | +0.16 [-0.32 ; +0.64] | 4.65
Mammiferes | +1.44 [+1.05 ; +1.83] | 0.47 | -1.60 [-1.97 ; -1.23] | -0.24 [-0.74 ; +0.25] | 7.13
Bien jouer à deux, moins la somme des deux : entre voisins +0.50 [+0.27 ; +0.73] arbre(s) ; sur les tables de 4 à 6 joueurs, seules à avoir des joueurs éloignés : entre voisins +0.42 [+0.19 ; +0.65], entre éloignés +0.34 [+0.13 ; +0.55] (positif : les deux se renforcent ; négatif : l'un compense l'autre)
Traçabilité : commit 9ece71d, PyPy 3.11.17, 6624 parties, 295.9 s
```

## Enjeu des décisions

Durée : 225.7 s.

```text
Enjeu des décisions, bot B3_ATTENTIF : 384 blocs (une table, un tirage, 15 parties)
Jeu : v1.0-rc5 par défaut
Score de base : 32.99 arbres. Perte = arbres perdus quand toute la table joue ce type de décision au hasard, toute la partie
type de décision | décisions réelles par partie | perte en arbres [IC95] | parties changées % | perte par décision
2e pose | 20.6 | 14.31 [13.57 ; 15.04] | 100.0 | 0.694
1re pose | 29.0 | 2.61 [2.12 ; 3.09] | 89.3 | 0.090
choix d'un pouvoir ou d'une cible | 10.1 | 2.52 [2.07 ; 2.97] | 82.3 | 0.251
Accalmie | 14.7 | 1.76 [1.19 ; 2.32] | 88.3 | 0.119
dé des Oiseaux | 3.3 | 0.69 [0.44 ; 0.93] | 46.1 | 0.209
ordre de résolution | 0.0 | 0.00 [0.00 ; 0.00] | 0.0 | —
Toutes les décisions d'un seul tour au hasard, parmi les parties qui atteignent ce tour (leur part) : T1 5.5 (100 %), T2 3.3 (100 %), T3 3.0 (98 %), T4 2.3 (94 %), T5 1.8 (89 %), T6 1.4 (81 %), T7 1.2 (75 %)
Tout au hasard, toute la partie : 16.41 [15.65 ; 17.18] arbres
Traçabilité : commit 9ece71d, PyPy 3.11.17, 5760 parties, 53.4 s

Enjeu des décisions, bot B4_EXPERT : 192 blocs (une table, un tirage, 15 parties)
Jeu : v1.0-rc5 par défaut
Score de base : 32.51 arbres. Perte = arbres perdus quand toute la table joue ce type de décision au hasard, toute la partie
type de décision | décisions réelles par partie | perte en arbres [IC95] | parties changées % | perte par décision
2e pose | 16.5 | 11.16 [10.12 ; 12.21] | 100.0 | 0.677
1re pose | 26.1 | 2.83 [1.96 ; 3.71] | 89.6 | 0.109
choix d'un pouvoir ou d'une cible | 3.4 | 1.24 [0.57 ; 1.92] | 62.5 | 0.363
dé des Oiseaux | 3.0 | 0.76 [0.36 ; 1.17] | 43.8 | 0.255
Accalmie | 13.5 | 0.67 [-0.19 ; 1.52] | 87.0 | 0.049
ordre de résolution | 0.0 | 0.00 [0.00 ; 0.00] | 0.0 | —
Toutes les décisions d'un seul tour au hasard, parmi les parties qui atteignent ce tour (leur part) : T1 6.4 (100 %), T2 3.1 (100 %), T3 2.3 (92 %), T4 2.1 (84 %), T5 1.3 (74 %), T6 1.0 (69 %), T7 0.7 (60 %)
Tout au hasard, toute la partie : 16.06 [14.88 ; 17.24] arbres
Traçabilité : commit 9ece71d, PyPy 3.11.17, 2880 parties, 172.3 s
```

## Usage des pions

Durée : 284.6 s.

```text
Usage des pions, bot B3_ATTENTIF : 384 blocs (une table, un tirage, 19 parties)
Jeu : v1.0-rc5 par défaut
Partie de base : 32.99 arbres, 6.7 tuiles bâties, 20.1 % de fins anticipées
1re vague (29.4 poses par partie) : un Rêve actif 51 %, son propre rayon 31 %, un Gardien actif 18 % ; avec le Duel 0 %, avec le Tambour 12 %
2e vague (21.0 poses par partie) : un Gardien à construire 28 %, un Nid à construire 20 %, le rayon d'un autre 15 %, un Rêve actif 12 %, un Rêve à construire 11 %, un Gardien actif 10 %, son propre rayon 4 %, un sanctuaire 0 % ; avec le Duel 1 %, avec le Tambour 13 %
Accalmie (15.2 choix par partie) : S'infiltrer 37 %, ne rien faire 34 %, Enraciner 18 %, Tendre un Piège 11 %
Par Peuple, les trois premiers lieux de la 1re vague / de la 2e vague :
  MAMMIFERES : un Rêve actif 39 %, son propre rayon 30 %, un Gardien actif 30 % / un Gardien à construire 36 %, un Nid à construire 22 %, le rayon d'un autre 17 %
  REPTILES : un Rêve actif 44 %, son propre rayon 30 %, un Gardien actif 27 % / un Gardien à construire 42 %, un Nid à construire 19 %, le rayon d'un autre 16 %
  OISEAUX : un Rêve actif 44 %, son propre rayon 31 %, un Gardien actif 26 % / un Gardien à construire 36 %, un Nid à construire 22 %, le rayon d'un autre 15 %
  HUMAINS : un Rêve actif 73 %, son propre rayon 22 %, un Gardien actif 4 % / un Rêve à construire 56 %, un Rêve actif 22 %, le rayon d'un autre 8 %
  ENTITES : un Rêve actif 53 %, son propre rayon 34 %, un Gardien actif 13 % / un Gardien à construire 28 %, un Nid à construire 22 %, le rayon d'un autre 16 %
  INSECTES : un Rêve actif 54 %, son propre rayon 41 %, un Gardien actif 5 % / un Nid à construire 38 %, un Gardien à construire 20 %, le rayon d'un autre 20 %
Privation (toute la table joue sans cet usage ; perte en arbres, positive si l'usage sert) :
usage retiré | perte [IC95] | parties changées % | tuiles bâties | fins anticipées %
aucun chantier : plus rien ne se construit | 11.55 [10.91 ; 12.20] | 98.4 | 0.0 | 0.0
on ne construit que des Nids | 7.58 [6.94 ; 8.21] | 92.7 | 1.5 | 0.0
on ne construit que des Gardiens | 5.79 [5.16 ; 6.42] | 91.7 | 4.4 | 2.1
aucun Rêve construit | 4.89 [4.35 ; 5.43] | 77.9 | 4.9 | 0.8
personne sur un Rêve actif | 4.80 [4.27 ; 5.32] | 76.3 | 6.7 | 1.0
sans le Tambour | 4.73 [4.20 ; 5.27] | 72.7 | 5.4 | 1.6 | tables avec HUMAINS : 6.31 [5.71 ; 6.92]
1re pose en forêt seulement | 4.04 [3.49 ; 4.59] | 85.2 | 6.0 | 4.7
personne sur un Gardien actif | 2.01 [1.60 ; 2.42] | 71.4 | 6.7 | 18.0
aucune Infiltration | 1.68 [1.07 ; 2.30] | 92.7 | 7.5 | 35.7
aucun Nid construit | 0.83 [0.38 ; 1.27] | 68.0 | 6.8 | 22.7
aucun Piège tendu | 0.72 [0.37 ; 1.07] | 60.9 | 6.2 | 20.3 | tables avec REPTILES : 0.96 [0.49 ; 1.42]
aucun Enracinement choisi (celui de fin de Tour 7 reste automatique) | 0.70 [0.48 ; 0.92] | 59.4 | 6.7 | 20.1
on ne construit que des Rêves | 0.46 [-0.20 ; 1.12] (non établi) | 89.1 | 3.3 | 50.8
sans le Duel | 0.32 [0.15 ; 0.48] | 24.0 | 6.7 | 19.0 | tables avec MAMMIFERES : 0.42 [0.21 ; 0.64]
2e pose jamais dans la forêt d'un autre | 0.26 [-0.05 ; 0.57] (non établi) | 52.9 | 6.8 | 22.9
2e pose jamais sur son propre rayon | 0.17 [0.01 ; 0.34] | 21.9 | 6.7 | 19.8
aucun Gardien construit | 0.09 [-0.40 ; 0.57] (non établi) | 79.2 | 4.7 | 36.7
personne sur un sanctuaire | -0.00 [-0.02 ; 0.01] (non établi) | 1.0 | 6.7 | 19.5
Traçabilité : commit 9ece71d, PyPy 3.11.17, 7296 parties, 64.9 s

Usage des pions, bot B4_EXPERT : 192 blocs (une table, un tirage, 19 parties)
Jeu : v1.0-rc5 par défaut
Partie de base : 33.07 arbres, 4.7 tuiles bâties, 42.7 % de fins anticipées
1re vague (26.3 poses par partie) : son propre rayon 55 %, un Rêve actif 43 %, un sanctuaire 2 %, un Gardien actif 1 % ; avec le Duel 2 %, avec le Tambour 6 %
2e vague (16.8 poses par partie) : le rayon d'un autre 31 %, un Rêve à construire 17 %, un Gardien à construire 16 %, un Nid à construire 15 %, un Rêve actif 9 %, son propre rayon 8 %, un Gardien actif 2 %, un sanctuaire 1 % ; avec le Duel 2 %, avec le Tambour 10 %
Accalmie (13.6 choix par partie) : S'infiltrer 63 %, Enraciner 17 %, Tendre un Piège 15 %, ne rien faire 5 %
Par Peuple, les trois premiers lieux de la 1re vague / de la 2e vague :
  MAMMIFERES : son propre rayon 61 %, un Rêve actif 38 %, un Gardien actif 1 % / le rayon d'un autre 28 %, un Gardien à construire 20 %, son propre rayon 20 %
  REPTILES : son propre rayon 58 %, un Rêve actif 38 %, un Gardien actif 2 % / le rayon d'un autre 30 %, un Gardien à construire 23 %, un Nid à construire 15 %
  OISEAUX : son propre rayon 58 %, un Rêve actif 38 %, un sanctuaire 2 % / le rayon d'un autre 33 %, un Gardien à construire 21 %, un Nid à construire 17 %
  HUMAINS : un Rêve actif 57 %, son propre rayon 42 %, un Gardien actif 1 % / un Rêve à construire 50 %, un Rêve actif 17 %, le rayon d'un autre 16 %
  ENTITES : son propre rayon 51 %, un Rêve actif 48 %, un sanctuaire 1 % / le rayon d'un autre 40 %, un Rêve à construire 21 %, un Nid à construire 13 %
  INSECTES : son propre rayon 58 %, un Rêve actif 39 %, un sanctuaire 3 % / le rayon d'un autre 42 %, un Nid à construire 25 %, un Gardien à construire 12 %
Privation (toute la table joue sans cet usage ; perte en arbres, positive si l'usage sert) :
usage retiré | perte [IC95] | parties changées % | tuiles bâties | fins anticipées %
aucun chantier : plus rien ne se construit | 9.79 [8.85 ; 10.73] | 97.9 | 0.0 | 0.0
on ne construit que des Nids | 7.85 [6.95 ; 8.76] | 93.2 | 1.4 | 4.2
on ne construit que des Gardiens | 7.31 [6.35 ; 8.27] | 93.8 | 2.8 | 8.3
personne sur un Rêve actif | 6.67 [5.74 ; 7.60] | 82.3 | 4.9 | 9.9
aucun Rêve construit | 6.15 [5.22 ; 7.09] | 84.9 | 3.3 | 17.2
1re pose en forêt seulement | 5.65 [4.78 ; 6.52] | 86.5 | 4.6 | 10.4
sans le Tambour | 2.97 [2.22 ; 3.73] | 63.0 | 4.1 | 25.5 | tables avec HUMAINS : 3.97 [3.01 ; 4.92]
aucune Infiltration | 2.39 [1.33 ; 3.45] | 93.8 | 5.5 | 47.9
2e pose jamais dans la forêt d'un autre | 1.90 [1.20 ; 2.59] | 80.2 | 5.1 | 33.3
aucun Piège tendu | 1.63 [1.00 ; 2.26] | 56.8 | 4.6 | 42.2 | tables avec REPTILES : 2.16 [1.34 ; 2.98]
on ne construit que des Rêves | 0.98 [0.05 ; 1.92] | 89.1 | 3.2 | 45.3
sans le Duel | 0.91 [0.38 ; 1.44] | 40.1 | 4.9 | 40.1 | tables avec MAMMIFERES : 1.22 [0.51 ; 1.92]
2e pose jamais sur son propre rayon | 0.35 [0.02 ; 0.67] | 38.5 | 4.8 | 43.2
personne sur un sanctuaire | 0.27 [0.06 ; 0.47] | 13.5 | 4.8 | 35.4
personne sur un Gardien actif | 0.22 [-0.11 ; 0.56] (non établi) | 21.9 | 4.7 | 42.2
aucun Enracinement choisi (celui de fin de Tour 7 reste automatique) | 0.04 [-0.44 ; 0.53] (non établi) | 60.4 | 4.8 | 36.5
aucun Gardien construit | -0.18 [-0.98 ; 0.62] (non établi) | 78.6 | 4.1 | 39.6
aucun Nid construit | -0.22 [-0.97 ; 0.53] (non établi) | 63.0 | 4.4 | 44.3
Traçabilité : commit 9ece71d, PyPy 3.11.17, 3648 parties, 219.6 s
```

## Cause des défaites

Durée : 108.6 s.

```text
Cause des défaites : 768 parties par bras, mêmes tables et mêmes tirages
Jeu : v1.0-rc5 par défaut
B1_DEBUTANT — sur 100 arbres au départ : 38.2 debout, 0.0 repoussés au Décompte, 10.1 restés souches, 23.1 retirés par une Percée, 28.5 retirés par une Coupe rase (score 38.2 % ; fins anticipées 0.0 % ; 0.0 tuiles bâties)
B1_DEBUTANT — sur 100 machines piochées (26.5 par partie) : 20.8 parées, 5.5 piégées, 2.8 altérées, 55.7 Percées ordinaires, 15.2 Coupes rases
B1_DEBUTANT — bois retiré, sur 100 arbres au départ : Coupe rase au cœur 24.2, devant Le Patron 4.3, Bulldozer 19.2, Abatteuse 3.9 ; rangs 1 à 5 : 1.5 / 2.8 / 8.2 / 14.9 / 24.2 ; Tours 1 à 7 : 4.3 / 6.9 / 9.1 / 9.1 / 8.4 / 7.3 / 6.6
B1_DEBUTANT — cœurs tombés : 66.6 % des rayons, dont 7 % sans aucune défense, 40 % à un point de défense près, et 47 % sous la Tactique Au loin ; hors du cœur, 66 % des Percées frappent une parcelle sans défense
B2_FAMILIAL — sur 100 arbres au départ : 39.8 debout, 1.1 repoussés au Décompte, 9.4 restés souches, 23.3 retirés par une Percée, 26.4 retirés par une Coupe rase (score 40.9 % ; fins anticipées 1.0 % ; 1.2 tuiles bâties)
B2_FAMILIAL — sur 100 machines piochées (26.4 par partie) : 17.7 parées, 6.1 piégées, 3.0 altérées, 2.6 étouffées par un Rêve, 56.4 Percées ordinaires, 14.1 Coupes rases
B2_FAMILIAL — bois retiré, sur 100 arbres au départ : Coupe rase au cœur 22.4, devant Le Patron 4.0, Bulldozer 19.8, Abatteuse 3.5 ; rangs 1 à 5 : 1.6 / 3.2 / 8.4 / 14.1 / 22.4 ; Tours 1 à 7 : 4.3 / 6.5 / 8.7 / 8.8 / 7.9 / 7.3 / 6.1
B2_FAMILIAL — cœurs tombés : 61.7 % des rayons, dont 7 % sans aucune défense, 43 % à un point de défense près, et 46 % sous la Tactique Au loin ; hors du cœur, 72 % des Percées frappent une parcelle sans défense
B3_ATTENTIF — sur 100 arbres au départ : 58.9 debout, 8.0 repoussés au Décompte, 1.7 restés souches, 15.4 retirés par une Percée, 16.0 retirés par une Coupe rase (score 67.0 % ; fins anticipées 24.0 % ; 6.7 tuiles bâties)
B3_ATTENTIF — sur 100 machines piochées (23.5 par partie) : 11.1 parées, 8.2 piégées, 5.9 altérées, 6.1 étouffées à l'Engagement, 12.7 étouffées par un Rêve, 0.1 étouffées par le Toucan, 0.9 captives de l'Anaconda, 45.1 Percées ordinaires, 10.0 Coupes rases
B3_ATTENTIF — bois retiré, sur 100 arbres au départ : Coupe rase au cœur 13.0, devant Le Patron 3.0, Bulldozer 13.5, Abatteuse 1.9 ; rangs 1 à 5 : 1.6 / 2.8 / 5.9 / 8.1 / 13.0 ; Tours 1 à 7 : 5.8 / 5.3 / 5.0 / 4.5 / 4.1 / 3.7 / 3.0
B3_ATTENTIF — cœurs tombés : 35.8 % des rayons, dont 25 % sans aucune défense, 31 % à un point de défense près, et 62 % sous la Tactique Au loin ; hors du cœur, 80 % des Percées frappent une parcelle sans défense
B4_EXPERT — sur 100 arbres au départ : 59.1 debout, 7.6 repoussés au Décompte, 2.1 restés souches, 13.4 retirés par une Percée, 17.8 retirés par une Coupe rase (score 66.7 % ; fins anticipées 40.4 % ; 4.6 tuiles bâties)
B4_EXPERT — sur 100 machines piochées (20.9 par partie) : 17.0 parées, 8.8 piégées, 5.9 altérées, 0.5 étouffées à l'Engagement, 11.0 étouffées par un Rêve, 0.1 étouffées par le Toucan, 0.2 captives de l'Anaconda, 44.4 Percées ordinaires, 12.0 Coupes rases
B4_EXPERT — bois retiré, sur 100 arbres au départ : Coupe rase au cœur 15.0, devant Le Patron 2.8, Bulldozer 11.5, Abatteuse 1.9 ; rangs 1 à 5 : 0.9 / 2.3 / 5.1 / 8.0 / 15.0 ; Tours 1 à 7 : 5.5 / 4.8 / 5.4 / 4.7 / 4.4 / 3.5 / 3.0
B4_EXPERT — cœurs tombés : 41.3 % des rayons, dont 84 % sans aucune défense, 5 % à un point de défense près, et 63 % sous la Tactique Au loin ; hors du cœur, 78 % des Percées frappent une parcelle sans défense
Écarts établis, B1_DEBUTANT -> B2_FAMILIAL (au plus 10% de fausses découvertes) :
- cœurs tombés, en % des rayons : -4.9 [-6.5 ; -3.4]
- parées : -3.0 [-3.6 ; -2.5]
- score en % de forêt : +2.7 [+2.0 ; +3.4]
- étouffées par un Rêve : +2.6 [+2.3 ; +3.0]
- retirés par une Coupe rase : -2.1 [-2.7 ; -1.5]
- retirés par une Coupe rase au cœur : -1.8 [-2.3 ; -1.2]
- retirés au rang 5 : -1.8 [-2.3 ; -1.2]
- debout : +1.6 [+0.9 ; +2.3]
- tuiles bâties par partie : +1.2 [+1.1 ; +1.3]
- repoussés au Décompte : +1.1 [+1.0 ; +1.2]
- Coupes rases : -1.0 [-1.4 ; -0.7]
- fins anticipées en % : +1.0 [+0.3 ; +1.8]
- Percées hors du cœur sans aucune défense, par partie : +0.9 [+0.7 ; +1.0]
- restés souches : -0.8 [-1.2 ; -0.4]
- et 12 autres lignes établies, plus petites (JSON complet)
Écarts établis, B2_FAMILIAL -> B3_ATTENTIF (au plus 10% de fausses découvertes) :
- score en % de forêt : +26.0 [+25.1 ; +27.0]
- cœurs tombés, en % des rayons : -25.9 [-27.7 ; -24.1]
- fins anticipées en % : +22.9 [+19.9 ; +26.0]
- debout : +19.1 [+18.1 ; +20.1]
- Percées ordinaires : -11.3 [-12.1 ; -10.4]
- retirés par une Coupe rase : -10.4 [-11.2 ; -9.7]
- étouffées par un Rêve : +10.0 [+9.4 ; +10.7]
- retirés par une Coupe rase au cœur : -9.4 [-10.1 ; -8.8]
- retirés au rang 5 : -9.4 [-10.1 ; -8.8]
- retirés par une Percée : -7.9 [-8.5 ; -7.4]
- restés souches : -7.7 [-8.1 ; -7.2]
- repoussés au Décompte : +6.9 [+6.6 ; +7.3]
- parées : -6.7 [-7.4 ; -6.0]
- retirés par le Bulldozer : -6.3 [-6.8 ; -5.8]
- et 26 autres lignes établies, plus petites (JSON complet)
Écarts établis, B3_ATTENTIF -> B4_EXPERT (au plus 10% de fausses découvertes) :
- fins anticipées en % : +16.4 [+12.6 ; +20.2]
- parées : +6.0 [+5.2 ; +6.8]
- étouffées à l'Engagement : -5.6 [-6.1 ; -5.1]
- cœurs tombés, en % des rayons : +5.5 [+3.7 ; +7.3]
- machines piochées par partie : -2.6 [-3.1 ; -2.1]
- tuiles bâties par partie : -2.1 [-2.3 ; -2.0]
- Coupes rases : +2.0 [+1.5 ; +2.5]
- retirés par une Coupe rase au cœur : +2.0 [+1.4 ; +2.6]
- retirés par le Bulldozer : -2.0 [-2.4 ; -1.5]
- retirés au rang 5 : +2.0 [+1.4 ; +2.6]
- retirés par une Percée : -1.9 [-2.5 ; -1.4]
- retirés par une Coupe rase : +1.8 [+1.1 ; +2.6]
- étouffées par un Rêve : -1.7 [-2.3 ; -1.1]
- Percées hors du cœur par partie : -1.2 [-1.5 ; -0.9]
- et 15 autres lignes établies, plus petites (JSON complet)
Traçabilité : commit 9ece71d, PyPy 3.11.17, 3072 parties, 108.6 s
```

## Épreuve de la première pose

Durée : 702.5 s.

```text
Épreuve de la première pose. Avantage = arbres gagnés en posant sur la tuile plutôt que sur la meilleure autre pose (positions de B3_ATTENTIF, suite jouée par B3_ATTENTIF, 16 mondes par cas)
tuile | cas | avantage, du plancher au plafond [IC95 du plafond] | parmi les meilleures poses % | choisie % par bot | verdict
#01 Le Caïman noir | 2 | de -0.75 à -0.75 [-10.28 ; +8.78] | 50.0 | B0_UNIFORME 0.0, B3_ATTENTIF 0.0, B4_EXPERT 0.0 | TROP_PEU_DE_CAS
#02 Le Jaguar | 66 | de -0.42 à -0.27 [-0.43 ; -0.11] | 31.8 | B0_UNIFORME 16.7, B3_ATTENTIF 71.2, B4_EXPERT 6.1 | PARTAGE
#04 La Harpie féroce | 101 | de -0.35 à -0.20 [-0.34 ; -0.06] | 32.7 | B0_UNIFORME 15.8, B3_ATTENTIF 46.5, B4_EXPERT 7.9 | PARTAGE
#05 Le Toucan toco | 1 | de +0.00 à +0.00 | 100.0 | B0_UNIFORME 100.0, B3_ATTENTIF 0.0, B4_EXPERT 0.0 | TROP_PEU_DE_CAS
#06 L'Iguane vert | 97 | de -0.01 à +0.15 [+0.03 ; +0.27] | 55.7 | B0_UNIFORME 13.4, B3_ATTENTIF 37.1, B4_EXPERT 12.4 | PARTAGE
#07 Le Tapir | 91 | de -0.38 à -0.21 [-0.37 ; -0.06] | 36.3 | B0_UNIFORME 9.9, B3_ATTENTIF 24.2, B4_EXPERT 9.9 | PARTAGE
#08 Le Boto | 39 | de -0.24 à -0.00 [-0.15 ; +0.15] | 28.2 | B0_UNIFORME 10.3, B3_ATTENTIF 71.8, B4_EXPERT 5.1 | PARTAGE
#09 L'Anaconda vert | 26 | de -0.57 à -0.37 [-0.67 ; -0.07] | 30.8 | B0_UNIFORME 3.8, B3_ATTENTIF 30.8, B4_EXPERT 7.7 | PARTAGE
#10 La Matamata | 45 | de -0.04 à +0.08 [-0.09 ; +0.25] | 53.3 | B0_UNIFORME 13.3, B3_ATTENTIF 33.3, B4_EXPERT 4.4 | PARTAGE
#11 L'Ara rouge | 36 | de -0.23 à +0.07 [-0.13 ; +0.28] | 25.0 | B0_UNIFORME 11.1, B3_ATTENTIF 16.7, B4_EXPERT 13.9 | PARTAGE
#12 L'Ibijau | 47 | de -0.21 à -0.09 [-0.26 ; +0.07] | 44.7 | B0_UNIFORME 19.1, B3_ATTENTIF 25.5, B4_EXPERT 8.5 | PARTAGE
#13 Le Tamanoir | 25 | de -0.50 à -0.35 [-0.60 ; -0.10] | 4.0 | B0_UNIFORME 16.0, B3_ATTENTIF 48.0, B4_EXPERT 0.0 | RAREMENT_LA_MEILLEURE_POSE
#14 Le Téju | 27 | de -0.26 à -0.23 [-0.44 ; -0.02] | 37.0 | B0_UNIFORME 7.4, B3_ATTENTIF 40.7, B4_EXPERT 3.7 | PARTAGE
#15 Le Colibri | 11 | de -0.24 à -0.14 [-0.40 ; +0.12] | 45.5 | B0_UNIFORME 9.1, B3_ATTENTIF 36.4, B4_EXPERT 0.0 | TROP_PEU_DE_CAS
#16 La Termitière-Cathédrale | 27 | de -0.44 à -0.33 [-0.55 ; -0.11] | 22.2 | B0_UNIFORME 25.9, B3_ATTENTIF 0.0, B4_EXPERT 0.0 | RAREMENT_LA_MEILLEURE_POSE
#17 Le Bivouac des Légionnaires | 6 | de -0.08 à +0.00 [-0.15 ; +0.15] | 16.7 | B0_UNIFORME 16.7, B3_ATTENTIF 0.0, B4_EXPERT 0.0 | TROP_PEU_DE_CAS
#18 Le Guêpier des Hautes Cimes | 7 | de -0.59 à -0.58 [-1.30 ; +0.14] | 42.9 | B0_UNIFORME 28.6, B3_ATTENTIF 0.0, B4_EXPERT 0.0 | TROP_PEU_DE_CAS
#19 La Ruche des Mélipones | 1 | de -0.25 à +0.00 | 0.0 | B0_UNIFORME 100.0, B3_ATTENTIF 0.0, B4_EXPERT 0.0 | TROP_PEU_DE_CAS
#20 Les Jardins des Coupe-Feuilles | 4 | de -0.20 à -0.20 [-0.67 ; +0.27] | 50.0 | B0_UNIFORME 25.0, B3_ATTENTIF 0.0, B4_EXPERT 0.0 | TROP_PEU_DE_CAS
#21 Le Rêve de la Guerrière | 132 | de -0.43 à -0.20 [-0.34 ; -0.05] | 23.5 | B0_UNIFORME 12.1, B3_ATTENTIF 70.5, B4_EXPERT 45.5 | RAREMENT_LA_MEILLEURE_POSE
#22 Le Rêve de l'Activiste | 174 | de -0.27 à -0.06 [-0.17 ; +0.05] | 41.4 | B0_UNIFORME 18.4, B3_ATTENTIF 68.4, B4_EXPERT 51.7 | PARTAGE
#23 Le Rêve de la Cheffe | 160 | de -0.42 à -0.21 [-0.31 ; -0.11] | 26.2 | B0_UNIFORME 16.9, B3_ATTENTIF 61.2, B4_EXPERT 51.9 | PARTAGE
#24 Le Rêve du Chamane | 133 | de -0.23 à -0.04 [-0.17 ; +0.09] | 43.6 | B0_UNIFORME 17.3, B3_ATTENTIF 38.3, B4_EXPERT 25.6 | PARTAGE
#25 Le Rêve de la Petite Fille | 205 | de -0.21 à -0.09 [-0.17 ; -0.01] | 39.5 | B0_UNIFORME 20.0, B3_ATTENTIF 41.0, B4_EXPERT 37.1 | PARTAGE
#26 L'Esprit aux Pas Inversés | 134 | de -0.29 à -0.15 [-0.23 ; -0.07] | 27.6 | B0_UNIFORME 11.2, B3_ATTENTIF 37.3, B4_EXPERT 23.1 | PARTAGE
#27 La Mère des Eaux Noires | 107 | de -0.18 à -0.03 [-0.14 ; +0.08] | 43.0 | B0_UNIFORME 17.8, B3_ATTENTIF 43.9, B4_EXPERT 17.8 | PARTAGE
#28 Le Siffleur des Brumes | 80 | de -0.33 à -0.20 [-0.32 ; -0.07] | 26.2 | B0_UNIFORME 16.2, B3_ATTENTIF 10.0, B4_EXPERT 11.2 | PARTAGE
#29 L'Aïeule d'Écorce | 93 | de -0.19 à -0.03 [-0.13 ; +0.07] | 44.1 | B0_UNIFORME 10.8, B3_ATTENTIF 25.8, B4_EXPERT 30.1 | PARTAGE
#30 Le Tisseur de Lucioles | 8 | de -0.30 à -0.27 [-0.66 ; +0.11] | 50.0 | B0_UNIFORME 25.0, B3_ATTENTIF 50.0, B4_EXPERT 12.5 | TROP_PEU_DE_CAS
Regret de B0_UNIFORME : entre +0.13 [+0.10 ; +0.16] et +0.33 arbre par pose (plancher et plafond), sur 893 cas
Regret de B3_ATTENTIF : entre +0.12 [+0.08 ; +0.15] et +0.32 arbre par pose (plancher et plafond), sur 893 cas
Regret de B4_EXPERT : entre +0.11 [+0.08 ; +0.14] et +0.31 arbre par pose (plancher et plafond), sur 893 cas
Cas retenus : 893 sur 2848 sièges à étudier (3 joueurs 264 sur 365, 4 joueurs 258 sur 565, 5 joueurs 219 sur 821, 6 joueurs 152 sur 1097) ; les vues rares sont écartées
Traçabilité : commit 9ece71d, PyPy 3.11.17, 800 positions sur 800, 893 cas, 702.5 s
```
