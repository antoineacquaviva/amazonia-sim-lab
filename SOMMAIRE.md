# Registre des mesures : sommaire

6916 mesures, 526 calculs. 6 à jour, 0 à rejouer, 6910 historique. État calculé le 2 janv. 2027 par rapport à main (commit 6faf3d1).

Page écrite par le code à chaque dépôt : ne pas la modifier à la main. `scripts/labo.py consulter MOT` recalcule l'état à la lecture.

- **À jour** : même jeu, mêmes bots, même outil. On peut la citer.
- **À jour, par équivalence déclarée** : l'outil a été retouché depuis sans changer aucune mesure, preuve consignée dans `contracts/equivalences_outil.json`. On peut la citer.
- **À rejouer** : même jeu, mais bots ou outil modifiés depuis. La rejouer d'abord.
- **Historique** : le jeu a changé, ou sa version n'est pas identifiée. Ne sert qu'à comparer deux versions.

## tir-c5r-ref

2 janv. 2027 · historique · commit `200bce7` · `labo.py marche2-candidat --volet v1a-socle --plans naturel --profils-graines B7_CHOIX:4,B7_EVEIL:2,B7_SOMMEIL:2,B3_ATTENTIF:6,T_EVEIL:6,T_SOMMEIL:6,R_EVEIL:6,R_REVES:6,R_JETONS:6 --config-json {"tenir_coute_que_coute":false,"coups_d_eclat":false,"harpie_une_proie":true,"piege_sur_demande":true,"protection_gardien":true,"jeton_special":true,"pions_oubli":[1,1,1,1,1,0],"mini_plateau":true,"jauge_max":[4,4,4,4,4,4],"zone_eveil":[22,22,22,22],"zone_sommeil":[25,25,25,25],"poids_jeton":3,"poids_pion":2} --question Mini-plateau, seconde campagne, c5r-ref --graine 20270401`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B3_ATTENTIF | 58.11 %, descriptif | 1182 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_CHOIX | 74.85 %, descriptif | 788 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_EVEIL | 72.48 %, descriptif | 394 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_SOMMEIL | 74.28 %, descriptif | 394 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R_EVEIL | 59.88 %, descriptif | 1182 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R_JETONS | 53.34 %, descriptif | 1182 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R_REVES | 64.23 %, descriptif | 1182 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | T_EVEIL | 59.90 %, descriptif | 1182 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | T_SOMMEIL | 66.31 %, descriptif | 1182 parties |

## tir-c5r-j4

2 janv. 2027 · historique · commit `c66bc93` · `labo.py marche2-candidat --volet v1a-socle --plans naturel --profils-graines B7_CHOIX:4,B7_EVEIL:2,B7_SOMMEIL:2,B3_ATTENTIF:6,T_EVEIL:6,T_SOMMEIL:6,R_EVEIL:6,R_REVES:6,R_JETONS:6 --config-json {"tenir_coute_que_coute":false,"coups_d_eclat":false,"harpie_une_proie":true,"piege_sur_demande":true,"protection_gardien":true,"jeton_special":true,"pions_oubli":[1,1,1,1,1,0],"mini_plateau":true,"jauge_max":[4,4,4,4,4,4],"zone_eveil":[23,23,23,23],"zone_sommeil":[25,25,25,25],"poids_jeton":4,"poids_pion":2} --question Mini-plateau, seconde campagne, c5r-j4 --graine 20270401`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B3_ATTENTIF | 58.12 %, descriptif | 1182 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_CHOIX | 74.93 %, descriptif | 788 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_EVEIL | 72.44 %, descriptif | 394 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_SOMMEIL | 74.19 %, descriptif | 394 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R_EVEIL | 60.60 %, descriptif | 1182 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R_JETONS | 54.04 %, descriptif | 1182 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R_REVES | 64.23 %, descriptif | 1182 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | T_EVEIL | 60.08 %, descriptif | 1182 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | T_SOMMEIL | 66.31 %, descriptif | 1182 parties |

## tir-c5r-f5

2 janv. 2027 · historique · commit `fde6a93` · `labo.py marche2-candidat --volet v1a-socle --plans naturel --profils-graines B7_CHOIX:4,B7_EVEIL:2,B7_SOMMEIL:2,B3_ATTENTIF:6,T_EVEIL:6,T_SOMMEIL:6,R_EVEIL:6,R_REVES:6,R_JETONS:6 --config-json {"tenir_coute_que_coute":false,"coups_d_eclat":false,"harpie_une_proie":true,"piege_sur_demande":true,"protection_gardien":true,"jeton_special":true,"pions_oubli":[1,1,1,1,1,0],"mini_plateau":true,"zone_a":[5,5,5,5]} --question Mini-plateau, seconde campagne, c5r-f5 --graine 20270401`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B3_ATTENTIF | 58.34 %, descriptif | 1182 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_CHOIX | 75.79 %, descriptif | 788 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_EVEIL | 74.80 %, descriptif | 394 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_SOMMEIL | 75.11 %, descriptif | 394 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R_EVEIL | 62.67 %, descriptif | 1182 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R_JETONS | 55.85 %, descriptif | 1182 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R_REVES | 65.84 %, descriptif | 1182 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | T_EVEIL | 60.88 %, descriptif | 1182 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | T_SOMMEIL | 66.77 %, descriptif | 1182 parties |

## tir-c5r-f4

2 janv. 2027 · historique · commit `65fc448` · `labo.py marche2-candidat --volet v1a-socle --plans naturel --profils-graines B7_CHOIX:4,B7_EVEIL:2,B7_SOMMEIL:2,B3_ATTENTIF:6,T_EVEIL:6,T_SOMMEIL:6,R_EVEIL:6,R_REVES:6,R_JETONS:6 --config-json {"tenir_coute_que_coute":false,"coups_d_eclat":false,"harpie_une_proie":true,"piege_sur_demande":true,"protection_gardien":true,"jeton_special":true,"pions_oubli":[1,1,1,1,1,0],"mini_plateau":true,"zone_a":[4,4,4,4]} --question Mini-plateau, seconde campagne, c5r-f4 --graine 20270401`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B3_ATTENTIF | 58.13 %, descriptif | 1182 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_CHOIX | 74.65 %, descriptif | 788 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_EVEIL | 72.58 %, descriptif | 394 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_SOMMEIL | 74.28 %, descriptif | 394 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R_EVEIL | 60.48 %, descriptif | 1182 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R_JETONS | 53.71 %, descriptif | 1182 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R_REVES | 64.61 %, descriptif | 1182 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | T_EVEIL | 60.05 %, descriptif | 1182 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | T_SOMMEIL | 66.20 %, descriptif | 1182 parties |

## tir-c5r-665544

2 janv. 2027 · historique · commit `c9050c5` · `labo.py marche2-candidat --volet v1a-socle --plans naturel --profils-graines B7_CHOIX:4,B7_EVEIL:2,B7_SOMMEIL:2,B3_ATTENTIF:6,T_EVEIL:6,T_SOMMEIL:6,R_EVEIL:6,R_REVES:6,R_JETONS:6 --config-json {"tenir_coute_que_coute":false,"coups_d_eclat":false,"harpie_une_proie":true,"piege_sur_demande":true,"protection_gardien":true,"jeton_special":true,"pions_oubli":[1,1,1,1,1,0],"mini_plateau":true,"jauge_max":[6,6,5,5,4,4],"zone_eveil":[29,29,29,29],"zone_sommeil":[31,31,31,31],"poids_jeton":4,"poids_pion":2} --question Mini-plateau, seconde campagne, c5r-665544 --graine 20270401`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B3_ATTENTIF | 58.11 %, descriptif | 1182 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_CHOIX | 74.97 %, descriptif | 788 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_EVEIL | 73.24 %, descriptif | 394 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_SOMMEIL | 74.34 %, descriptif | 394 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R_EVEIL | 60.37 %, descriptif | 1182 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R_JETONS | 53.76 %, descriptif | 1182 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R_REVES | 64.09 %, descriptif | 1182 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | T_EVEIL | 59.99 %, descriptif | 1182 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | T_SOMMEIL | 66.25 %, descriptif | 1182 parties |

## tir-c5r-522555j4

2 janv. 2027 · historique · commit `e1b8bc2` · `labo.py marche2-candidat --volet v1a-socle --plans naturel --profils-graines B7_CHOIX:4,B7_EVEIL:2,B7_SOMMEIL:2,B3_ATTENTIF:6,T_EVEIL:6,T_SOMMEIL:6,R_EVEIL:6,R_REVES:6,R_JETONS:6 --config-json {"tenir_coute_que_coute":false,"coups_d_eclat":false,"harpie_une_proie":true,"piege_sur_demande":true,"protection_gardien":true,"jeton_special":true,"pions_oubli":[1,1,1,1,1,0],"mini_plateau":true,"jauge_max":[5,2,2,5,5,5],"zone_eveil":[24,24,24,24],"zone_sommeil":[26,26,26,26],"poids_jeton":4,"poids_pion":2} --question Mini-plateau, seconde campagne, c5r-522555j4 --graine 20270401`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B3_ATTENTIF | 58.11 %, descriptif | 1182 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_CHOIX | 74.16 %, descriptif | 788 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_EVEIL | 72.73 %, descriptif | 394 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_SOMMEIL | 74.00 %, descriptif | 394 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R_EVEIL | 60.60 %, descriptif | 1182 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R_JETONS | 54.07 %, descriptif | 1182 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R_REVES | 64.21 %, descriptif | 1182 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | T_EVEIL | 59.96 %, descriptif | 1182 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | T_SOMMEIL | 66.22 %, descriptif | 1182 parties |

## tir-c5r-522555

2 janv. 2027 · historique · commit `84d4f8b` · `labo.py marche2-candidat --volet v1a-socle --plans naturel --profils-graines B7_CHOIX:4,B7_EVEIL:2,B7_SOMMEIL:2,B3_ATTENTIF:6,T_EVEIL:6,T_SOMMEIL:6,R_EVEIL:6,R_REVES:6,R_JETONS:6 --config-json {"tenir_coute_que_coute":false,"coups_d_eclat":false,"harpie_une_proie":true,"piege_sur_demande":true,"protection_gardien":true,"jeton_special":true,"pions_oubli":[1,1,1,1,1,0],"mini_plateau":true,"jauge_max":[5,2,2,5,5,5],"zone_eveil":[23,23,23,23],"zone_sommeil":[26,26,26,26],"poids_jeton":3,"poids_pion":2} --question Mini-plateau, seconde campagne, c5r-522555 --graine 20270401`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B3_ATTENTIF | 58.09 %, descriptif | 1182 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_CHOIX | 74.05 %, descriptif | 788 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_EVEIL | 72.22 %, descriptif | 394 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_SOMMEIL | 74.06 %, descriptif | 394 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R_EVEIL | 60.01 %, descriptif | 1182 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R_JETONS | 53.52 %, descriptif | 1182 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R_REVES | 64.21 %, descriptif | 1182 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | T_EVEIL | 59.80 %, descriptif | 1182 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | T_SOMMEIL | 66.21 %, descriptif | 1182 parties |

## tir-c5r-445556

2 janv. 2027 · historique · commit `ce0b617` · `labo.py marche2-candidat --volet v1a-socle --plans naturel --profils-graines B7_CHOIX:4,B7_EVEIL:2,B7_SOMMEIL:2,B3_ATTENTIF:6,T_EVEIL:6,T_SOMMEIL:6,R_EVEIL:6,R_REVES:6,R_JETONS:6 --config-json {"tenir_coute_que_coute":false,"coups_d_eclat":false,"harpie_une_proie":true,"piege_sur_demande":true,"protection_gardien":true,"jeton_special":true,"pions_oubli":[1,1,1,1,1,0],"mini_plateau":true,"jauge_max":[4,4,5,5,5,6],"zone_eveil":[29,29,29,29],"zone_sommeil":[29,29,29,29],"poids_jeton":4,"poids_pion":2} --question Mini-plateau, seconde campagne, c5r-445556 --graine 20270401`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B3_ATTENTIF | 58.09 %, descriptif | 1182 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_CHOIX | 74.31 %, descriptif | 788 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_EVEIL | 72.17 %, descriptif | 394 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_SOMMEIL | 74.20 %, descriptif | 394 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R_EVEIL | 59.91 %, descriptif | 1182 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R_JETONS | 53.28 %, descriptif | 1182 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R_REVES | 64.27 %, descriptif | 1182 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | T_EVEIL | 59.82 %, descriptif | 1182 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | T_SOMMEIL | 66.34 %, descriptif | 1182 parties |

## tir-c5r-335577

2 janv. 2027 · historique · commit `0b1d3dc` · `labo.py marche2-candidat --volet v1a-socle --plans naturel --profils-graines B7_CHOIX:4,B7_EVEIL:2,B7_SOMMEIL:2,B3_ATTENTIF:6,T_EVEIL:6,T_SOMMEIL:6,R_EVEIL:6,R_REVES:6,R_JETONS:6 --config-json {"tenir_coute_que_coute":false,"coups_d_eclat":false,"harpie_une_proie":true,"piege_sur_demande":true,"protection_gardien":true,"jeton_special":true,"pions_oubli":[1,1,1,1,1,0],"mini_plateau":true,"jauge_max":[3,3,5,5,7,7],"zone_eveil":[29,29,29,29],"zone_sommeil":[31,31,31,31],"poids_jeton":4,"poids_pion":2} --question Mini-plateau, seconde campagne, c5r-335577 --graine 20270401`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B3_ATTENTIF | 58.10 %, descriptif | 1182 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_CHOIX | 74.52 %, descriptif | 788 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_EVEIL | 72.06 %, descriptif | 394 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_SOMMEIL | 73.94 %, descriptif | 394 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R_EVEIL | 60.21 %, descriptif | 1182 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R_JETONS | 53.58 %, descriptif | 1182 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R_REVES | 64.05 %, descriptif | 1182 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | T_EVEIL | 59.88 %, descriptif | 1182 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | T_SOMMEIL | 66.23 %, descriptif | 1182 parties |

## tir-c5c-refb

2 janv. 2027 · historique · commit `e1419a3` · `labo.py marche2-candidat --volet v1a-socle --plans naturel --profils-graines B7_CHOIX:3,B7_EVEIL:2,B7_SOMMEIL:2,B3_ATTENTIF:5,T_EVEIL:5,T_SOMMEIL:5,R_EVEIL:5,R_REVES:5,R_JETONS:5 --config-json {"tenir_coute_que_coute":false,"coups_d_eclat":false,"harpie_une_proie":true,"piege_sur_demande":true,"protection_gardien":true,"jeton_special":true,"pions_oubli":[1,1,1,1,1,0],"mini_plateau":true,"jauge_max":[4,4,4,4,4,4],"zone_eveil":[22,22,22,22],"zone_sommeil":[25,25,25,25],"poids_jeton":3,"poids_pion":2} --question Mini-plateau, seconde campagne, c5c-refb --graine 20270403`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B3_ATTENTIF | 57.49 %, descriptif | 985 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_CHOIX | 73.74 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_EVEIL | 72.77 %, descriptif | 394 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_SOMMEIL | 73.71 %, descriptif | 394 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R_EVEIL | 60.91 %, descriptif | 985 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R_JETONS | 53.13 %, descriptif | 985 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R_REVES | 64.17 %, descriptif | 985 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | T_EVEIL | 58.95 %, descriptif | 985 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | T_SOMMEIL | 66.18 %, descriptif | 985 parties |

## tir-c5c-refa

2 janv. 2027 · historique · commit `a240bc1` · `labo.py marche2-candidat --volet v1a-socle --plans naturel --profils-graines B7_CHOIX:3,B7_EVEIL:2,B7_SOMMEIL:2,B3_ATTENTIF:5,T_EVEIL:5,T_SOMMEIL:5,R_EVEIL:5,R_REVES:5,R_JETONS:5 --config-json {"tenir_coute_que_coute":false,"coups_d_eclat":false,"harpie_une_proie":true,"piege_sur_demande":true,"protection_gardien":true,"jeton_special":true,"pions_oubli":[1,1,1,1,1,0],"mini_plateau":true,"jauge_max":[4,4,4,4,4,4],"zone_eveil":[22,22,22,22],"zone_sommeil":[25,25,25,25],"poids_jeton":3,"poids_pion":2} --question Mini-plateau, seconde campagne, c5c-refa --graine 20270402`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B3_ATTENTIF | 57.62 %, descriptif | 985 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_CHOIX | 74.49 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_EVEIL | 72.11 %, descriptif | 394 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_SOMMEIL | 74.70 %, descriptif | 394 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R_EVEIL | 59.98 %, descriptif | 985 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R_JETONS | 52.94 %, descriptif | 985 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R_REVES | 64.33 %, descriptif | 985 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | T_EVEIL | 60.06 %, descriptif | 985 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | T_SOMMEIL | 66.42 %, descriptif | 985 parties |

## tir-c5c-f5b

2 janv. 2027 · historique · commit `ed41adc` · `labo.py marche2-candidat --volet v1a-socle --plans naturel --profils-graines B7_CHOIX:3,B7_EVEIL:2,B7_SOMMEIL:2,B3_ATTENTIF:5,T_EVEIL:5,T_SOMMEIL:5,R_EVEIL:5,R_REVES:5,R_JETONS:5 --config-json {"tenir_coute_que_coute":false,"coups_d_eclat":false,"harpie_une_proie":true,"piege_sur_demande":true,"protection_gardien":true,"jeton_special":true,"pions_oubli":[1,1,1,1,1,0],"mini_plateau":true,"zone_a":[5,5,5,5]} --question Mini-plateau, seconde campagne, c5c-f5b --graine 20270403`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B3_ATTENTIF | 57.70 %, descriptif | 985 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_CHOIX | 74.99 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_EVEIL | 74.29 %, descriptif | 394 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_SOMMEIL | 74.92 %, descriptif | 394 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R_EVEIL | 62.91 %, descriptif | 985 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R_JETONS | 55.30 %, descriptif | 985 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R_REVES | 65.52 %, descriptif | 985 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | T_EVEIL | 60.12 %, descriptif | 985 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | T_SOMMEIL | 66.59 %, descriptif | 985 parties |

## tir-c5c-f5a

2 janv. 2027 · historique · commit `ca81282` · `labo.py marche2-candidat --volet v1a-socle --plans naturel --profils-graines B7_CHOIX:3,B7_EVEIL:2,B7_SOMMEIL:2,B3_ATTENTIF:5,T_EVEIL:5,T_SOMMEIL:5,R_EVEIL:5,R_REVES:5,R_JETONS:5 --config-json {"tenir_coute_que_coute":false,"coups_d_eclat":false,"harpie_une_proie":true,"piege_sur_demande":true,"protection_gardien":true,"jeton_special":true,"pions_oubli":[1,1,1,1,1,0],"mini_plateau":true,"zone_a":[5,5,5,5]} --question Mini-plateau, seconde campagne, c5c-f5a --graine 20270402`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B3_ATTENTIF | 57.80 %, descriptif | 985 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_CHOIX | 75.37 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_EVEIL | 73.37 %, descriptif | 394 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_SOMMEIL | 74.95 %, descriptif | 394 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R_EVEIL | 62.32 %, descriptif | 985 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R_JETONS | 55.12 %, descriptif | 985 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R_REVES | 66.13 %, descriptif | 985 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | T_EVEIL | 61.00 %, descriptif | 985 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | T_SOMMEIL | 66.83 %, descriptif | 985 parties |

## tir-c5c-f4b

2 janv. 2027 · historique · commit `36f1bed` · `labo.py marche2-candidat --volet v1a-socle --plans naturel --profils-graines B7_CHOIX:3,B7_EVEIL:2,B7_SOMMEIL:2,B3_ATTENTIF:5,T_EVEIL:5,T_SOMMEIL:5,R_EVEIL:5,R_REVES:5,R_JETONS:5 --config-json {"tenir_coute_que_coute":false,"coups_d_eclat":false,"harpie_une_proie":true,"piege_sur_demande":true,"protection_gardien":true,"jeton_special":true,"pions_oubli":[1,1,1,1,1,0],"mini_plateau":true,"zone_a":[4,4,4,4]} --question Mini-plateau, seconde campagne, c5c-f4b --graine 20270403`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B3_ATTENTIF | 57.44 %, descriptif | 985 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_CHOIX | 73.87 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_EVEIL | 72.58 %, descriptif | 394 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_SOMMEIL | 73.80 %, descriptif | 394 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R_EVEIL | 61.15 %, descriptif | 985 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R_JETONS | 53.31 %, descriptif | 985 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R_REVES | 64.45 %, descriptif | 985 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | T_EVEIL | 59.19 %, descriptif | 985 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | T_SOMMEIL | 65.99 %, descriptif | 985 parties |

## tir-c5c-f4a

2 janv. 2027 · historique · commit `92ad854` · `labo.py marche2-candidat --volet v1a-socle --plans naturel --profils-graines B7_CHOIX:3,B7_EVEIL:2,B7_SOMMEIL:2,B3_ATTENTIF:5,T_EVEIL:5,T_SOMMEIL:5,R_EVEIL:5,R_REVES:5,R_JETONS:5 --config-json {"tenir_coute_que_coute":false,"coups_d_eclat":false,"harpie_une_proie":true,"piege_sur_demande":true,"protection_gardien":true,"jeton_special":true,"pions_oubli":[1,1,1,1,1,0],"mini_plateau":true,"zone_a":[4,4,4,4]} --question Mini-plateau, seconde campagne, c5c-f4a --graine 20270402`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B3_ATTENTIF | 57.65 %, descriptif | 985 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_CHOIX | 74.61 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_EVEIL | 72.02 %, descriptif | 394 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_SOMMEIL | 74.85 %, descriptif | 394 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R_EVEIL | 60.36 %, descriptif | 985 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R_JETONS | 53.41 %, descriptif | 985 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R_REVES | 64.71 %, descriptif | 985 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | T_EVEIL | 60.15 %, descriptif | 985 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | T_SOMMEIL | 66.38 %, descriptif | 985 parties |

## tir-c5c-522555b

2 janv. 2027 · historique · commit `99ddd92` · `labo.py marche2-candidat --volet v1a-socle --plans naturel --profils-graines B7_CHOIX:3,B7_EVEIL:2,B7_SOMMEIL:2,B3_ATTENTIF:5,T_EVEIL:5,T_SOMMEIL:5,R_EVEIL:5,R_REVES:5,R_JETONS:5 --config-json {"tenir_coute_que_coute":false,"coups_d_eclat":false,"harpie_une_proie":true,"piege_sur_demande":true,"protection_gardien":true,"jeton_special":true,"pions_oubli":[1,1,1,1,1,0],"mini_plateau":true,"jauge_max":[5,2,2,5,5,5],"zone_eveil":[23,23,23,23],"zone_sommeil":[27,27,27,27],"poids_jeton":3,"poids_pion":2} --question Mini-plateau, seconde campagne, c5c-522555b --graine 20270403`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B3_ATTENTIF | 57.40 %, descriptif | 985 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_CHOIX | 73.31 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_EVEIL | 71.64 %, descriptif | 394 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_SOMMEIL | 73.26 %, descriptif | 394 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R_EVEIL | 60.68 %, descriptif | 985 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R_JETONS | 53.16 %, descriptif | 985 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R_REVES | 63.88 %, descriptif | 985 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | T_EVEIL | 58.92 %, descriptif | 985 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | T_SOMMEIL | 65.82 %, descriptif | 985 parties |

## tir-c5c-522555a

2 janv. 2027 · historique · commit `bed3b73` · `labo.py marche2-candidat --volet v1a-socle --plans naturel --profils-graines B7_CHOIX:3,B7_EVEIL:2,B7_SOMMEIL:2,B3_ATTENTIF:5,T_EVEIL:5,T_SOMMEIL:5,R_EVEIL:5,R_REVES:5,R_JETONS:5 --config-json {"tenir_coute_que_coute":false,"coups_d_eclat":false,"harpie_une_proie":true,"piege_sur_demande":true,"protection_gardien":true,"jeton_special":true,"pions_oubli":[1,1,1,1,1,0],"mini_plateau":true,"jauge_max":[5,2,2,5,5,5],"zone_eveil":[23,23,23,23],"zone_sommeil":[27,27,27,27],"poids_jeton":3,"poids_pion":2} --question Mini-plateau, seconde campagne, c5c-522555a --graine 20270402`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B3_ATTENTIF | 57.59 %, descriptif | 985 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_CHOIX | 74.15 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_EVEIL | 72.17 %, descriptif | 394 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_SOMMEIL | 74.30 %, descriptif | 394 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R_EVEIL | 60.00 %, descriptif | 985 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R_JETONS | 52.95 %, descriptif | 985 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R_REVES | 63.99 %, descriptif | 985 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | T_EVEIL | 59.96 %, descriptif | 985 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | T_SOMMEIL | 66.25 %, descriptif | 985 parties |

## tir-c5c-335577b

2 janv. 2027 · historique · commit `2d69fa5` · `labo.py marche2-candidat --volet v1a-socle --plans naturel --profils-graines B7_CHOIX:3,B7_EVEIL:2,B7_SOMMEIL:2,B3_ATTENTIF:5,T_EVEIL:5,T_SOMMEIL:5,R_EVEIL:5,R_REVES:5,R_JETONS:5 --config-json {"tenir_coute_que_coute":false,"coups_d_eclat":false,"harpie_une_proie":true,"piege_sur_demande":true,"protection_gardien":true,"jeton_special":true,"pions_oubli":[1,1,1,1,1,0],"mini_plateau":true,"jauge_max":[3,3,5,5,7,7],"zone_eveil":[29,29,29,29],"zone_sommeil":[31,31,31,31],"poids_jeton":4,"poids_pion":2} --question Mini-plateau, seconde campagne, c5c-335577b --graine 20270403`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B3_ATTENTIF | 57.48 %, descriptif | 985 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_CHOIX | 73.36 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_EVEIL | 72.67 %, descriptif | 394 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_SOMMEIL | 73.18 %, descriptif | 394 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R_EVEIL | 60.88 %, descriptif | 985 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R_JETONS | 53.29 %, descriptif | 985 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R_REVES | 64.03 %, descriptif | 985 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | T_EVEIL | 59.04 %, descriptif | 985 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | T_SOMMEIL | 66.04 %, descriptif | 985 parties |

## tir-c5c-335577a

2 janv. 2027 · historique · commit `b572d09` · `labo.py marche2-candidat --volet v1a-socle --plans naturel --profils-graines B7_CHOIX:3,B7_EVEIL:2,B7_SOMMEIL:2,B3_ATTENTIF:5,T_EVEIL:5,T_SOMMEIL:5,R_EVEIL:5,R_REVES:5,R_JETONS:5 --config-json {"tenir_coute_que_coute":false,"coups_d_eclat":false,"harpie_une_proie":true,"piege_sur_demande":true,"protection_gardien":true,"jeton_special":true,"pions_oubli":[1,1,1,1,1,0],"mini_plateau":true,"jauge_max":[3,3,5,5,7,7],"zone_eveil":[29,29,29,29],"zone_sommeil":[31,31,31,31],"poids_jeton":4,"poids_pion":2} --question Mini-plateau, seconde campagne, c5c-335577a --graine 20270402`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B3_ATTENTIF | 57.63 %, descriptif | 985 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_CHOIX | 74.55 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_EVEIL | 72.53 %, descriptif | 394 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_SOMMEIL | 74.55 %, descriptif | 394 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R_EVEIL | 60.27 %, descriptif | 985 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R_JETONS | 53.12 %, descriptif | 985 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R_REVES | 64.27 %, descriptif | 985 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | T_EVEIL | 60.10 %, descriptif | 985 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | T_SOMMEIL | 66.37 %, descriptif | 985 parties |

## tir-c4r-simple

2 janv. 2027 · historique · commit `01c996a` · `labo.py marche2-candidat --volet v1a-socle --plans naturel --profils-graines B7_CHOIX:4,B7_EVEIL:2,B7_SOMMEIL:2,B3_ATTENTIF:6,T_EVEIL:6,T_SOMMEIL:6,R_EVEIL:6,R_REVES:6,R_JETONS:6 --config-json {"tenir_coute_que_coute":false,"coups_d_eclat":false,"harpie_une_proie":true,"piege_sur_demande":true,"protection_gardien":true,"jeton_special":true,"pions_oubli":[1,1,1,1,1,0],"mini_plateau":true,"jauge_max":[4,4,4,4,4,4],"zone_eveil":[21,21,21,21],"zone_sommeil":[21,21,21,21],"poids_jeton":1,"poids_pion":1} --question Mini-plateau, seconde campagne, c4r-simple --graine 20270301`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B3_ATTENTIF | 57.80 %, descriptif | 1182 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_CHOIX | 74.28 %, descriptif | 788 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_EVEIL | 71.20 %, descriptif | 394 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_SOMMEIL | 74.37 %, descriptif | 394 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R_EVEIL | 59.54 %, descriptif | 1182 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R_JETONS | 52.33 %, descriptif | 1182 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R_REVES | 63.82 %, descriptif | 1182 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | T_EVEIL | 59.62 %, descriptif | 1182 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | T_SOMMEIL | 66.56 %, descriptif | 1182 parties |

## tir-c4r-m3j3p2

2 janv. 2027 · historique · commit `e632ccc` · `labo.py marche2-candidat --volet v1a-socle --plans naturel --profils-graines B7_CHOIX:4,B7_EVEIL:2,B7_SOMMEIL:2,B3_ATTENTIF:6,T_EVEIL:6,T_SOMMEIL:6,R_EVEIL:6,R_REVES:6,R_JETONS:6 --config-json {"tenir_coute_que_coute":false,"coups_d_eclat":false,"harpie_une_proie":true,"piege_sur_demande":true,"protection_gardien":true,"jeton_special":true,"pions_oubli":[1,1,1,1,1,0],"mini_plateau":true,"jauge_max":[3,3,3,3,3,3],"zone_eveil":[19,18,18,17],"zone_sommeil":[21,20,21,20],"poids_jeton":3,"poids_pion":2} --question Mini-plateau, seconde campagne, c4r-m3j3p2 --graine 20270301`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B3_ATTENTIF | 57.79 %, descriptif | 1182 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_CHOIX | 74.28 %, descriptif | 788 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_EVEIL | 72.05 %, descriptif | 394 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_SOMMEIL | 74.66 %, descriptif | 394 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R_EVEIL | 60.04 %, descriptif | 1182 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R_JETONS | 52.79 %, descriptif | 1182 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R_REVES | 63.78 %, descriptif | 1182 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | T_EVEIL | 59.74 %, descriptif | 1182 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | T_SOMMEIL | 66.43 %, descriptif | 1182 parties |

## tir-c4r-f5

2 janv. 2027 · historique · commit `2e6a6d3` · `labo.py marche2-candidat --volet v1a-socle --plans naturel --profils-graines B7_CHOIX:4,B7_EVEIL:2,B7_SOMMEIL:2,B3_ATTENTIF:6,T_EVEIL:6,T_SOMMEIL:6,R_EVEIL:6,R_REVES:6,R_JETONS:6 --config-json {"tenir_coute_que_coute":false,"coups_d_eclat":false,"harpie_une_proie":true,"piege_sur_demande":true,"protection_gardien":true,"jeton_special":true,"pions_oubli":[1,1,1,1,1,0],"mini_plateau":true,"zone_a":[5,5,5,5]} --question Mini-plateau, seconde campagne, c4r-f5 --graine 20270301`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B3_ATTENTIF | 58.10 %, descriptif | 1182 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_CHOIX | 74.83 %, descriptif | 788 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_EVEIL | 73.46 %, descriptif | 394 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_SOMMEIL | 74.89 %, descriptif | 394 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R_EVEIL | 62.77 %, descriptif | 1182 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R_JETONS | 55.11 %, descriptif | 1182 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R_REVES | 65.53 %, descriptif | 1182 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | T_EVEIL | 61.17 %, descriptif | 1182 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | T_SOMMEIL | 67.09 %, descriptif | 1182 parties |

## tir-c4r-f4

2 janv. 2027 · historique · commit `282cd4c` · `labo.py marche2-candidat --volet v1a-socle --plans naturel --profils-graines B7_CHOIX:4,B7_EVEIL:2,B7_SOMMEIL:2,B3_ATTENTIF:6,T_EVEIL:6,T_SOMMEIL:6,R_EVEIL:6,R_REVES:6,R_JETONS:6 --config-json {"tenir_coute_que_coute":false,"coups_d_eclat":false,"harpie_une_proie":true,"piege_sur_demande":true,"protection_gardien":true,"jeton_special":true,"pions_oubli":[1,1,1,1,1,0],"mini_plateau":true,"zone_a":[4,4,4,4]} --question Mini-plateau, seconde campagne, c4r-f4 --graine 20270301`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B3_ATTENTIF | 57.88 %, descriptif | 1182 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_CHOIX | 74.20 %, descriptif | 788 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_EVEIL | 72.42 %, descriptif | 394 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_SOMMEIL | 74.33 %, descriptif | 394 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R_EVEIL | 60.76 %, descriptif | 1182 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R_JETONS | 53.25 %, descriptif | 1182 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R_REVES | 64.31 %, descriptif | 1182 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | T_EVEIL | 60.23 %, descriptif | 1182 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | T_SOMMEIL | 66.51 %, descriptif | 1182 parties |

## tir-c4r-f3

2 janv. 2027 · historique · commit `0c581e1` · `labo.py marche2-candidat --volet v1a-socle --plans naturel --profils-graines B7_CHOIX:4,B7_EVEIL:2,B7_SOMMEIL:2,B3_ATTENTIF:6,T_EVEIL:6,T_SOMMEIL:6,R_EVEIL:6,R_REVES:6,R_JETONS:6 --config-json {"tenir_coute_que_coute":false,"coups_d_eclat":false,"harpie_une_proie":true,"piege_sur_demande":true,"protection_gardien":true,"jeton_special":true,"pions_oubli":[1,1,1,1,1,0],"mini_plateau":true,"zone_a":[3,3,3,3]} --question Mini-plateau, seconde campagne, c4r-f3 --graine 20270301`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B3_ATTENTIF | 57.80 %, descriptif | 1182 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_CHOIX | 74.15 %, descriptif | 788 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_EVEIL | 71.55 %, descriptif | 394 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_SOMMEIL | 74.33 %, descriptif | 394 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R_EVEIL | 59.92 %, descriptif | 1182 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R_JETONS | 52.73 %, descriptif | 1182 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R_REVES | 63.68 %, descriptif | 1182 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | T_EVEIL | 59.90 %, descriptif | 1182 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | T_SOMMEIL | 66.35 %, descriptif | 1182 parties |

## tir-c4r-f

2 janv. 2027 · historique · commit `508019b` · `labo.py marche2-candidat --volet v1a-socle --plans naturel --profils-graines B7_CHOIX:4,B7_EVEIL:2,B7_SOMMEIL:2,B3_ATTENTIF:6,T_EVEIL:6,T_SOMMEIL:6,R_EVEIL:6,R_REVES:6,R_JETONS:6 --config-json {"tenir_coute_que_coute":false,"coups_d_eclat":false,"harpie_une_proie":true,"piege_sur_demande":true,"protection_gardien":true,"jeton_special":true,"pions_oubli":[1,1,1,1,1,0],"mini_plateau":true,"jauge_max":[3,3,3,3,3,3],"zone_eveil":[16,16,16,16],"zone_sommeil":[16,16,16,16],"poids_jeton":1,"poids_pion":1} --question Mini-plateau, seconde campagne, c4r-f --graine 20270301`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B3_ATTENTIF | 57.78 %, descriptif | 1182 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_CHOIX | 74.07 %, descriptif | 788 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_EVEIL | 71.56 %, descriptif | 394 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_SOMMEIL | 74.04 %, descriptif | 394 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R_EVEIL | 59.51 %, descriptif | 1182 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R_JETONS | 52.33 %, descriptif | 1182 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R_REVES | 63.83 %, descriptif | 1182 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | T_EVEIL | 59.59 %, descriptif | 1182 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | T_SOMMEIL | 66.48 %, descriptif | 1182 parties |

## tir-c4r-e

2 janv. 2027 · historique · commit `60fc96e` · `labo.py marche2-candidat --volet v1a-socle --plans naturel --profils-graines B7_CHOIX:4,B7_EVEIL:2,B7_SOMMEIL:2,B3_ATTENTIF:6,T_EVEIL:6,T_SOMMEIL:6,R_EVEIL:6,R_REVES:6,R_JETONS:6 --config-json {"tenir_coute_que_coute":false,"coups_d_eclat":false,"harpie_une_proie":true,"piege_sur_demande":true,"protection_gardien":true,"jeton_special":true,"pions_oubli":[1,1,1,1,1,0],"mini_plateau":true,"jauge_max":[3,3,3,3,3,3],"zone_eveil":[16,16,16,16],"zone_sommeil":[20,20,20,20],"poids_jeton":2,"poids_pion":2} --question Mini-plateau, seconde campagne, c4r-e --graine 20270301`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B3_ATTENTIF | 57.82 %, descriptif | 1182 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_CHOIX | 74.67 %, descriptif | 788 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_EVEIL | 72.23 %, descriptif | 394 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_SOMMEIL | 74.96 %, descriptif | 394 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R_EVEIL | 59.98 %, descriptif | 1182 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R_JETONS | 52.71 %, descriptif | 1182 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R_REVES | 63.97 %, descriptif | 1182 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | T_EVEIL | 59.78 %, descriptif | 1182 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | T_SOMMEIL | 66.60 %, descriptif | 1182 parties |

## tir-c4r-d

2 janv. 2027 · historique · commit `c3c2942` · `labo.py marche2-candidat --volet v1a-socle --plans naturel --profils-graines B7_CHOIX:4,B7_EVEIL:2,B7_SOMMEIL:2,B3_ATTENTIF:6,T_EVEIL:6,T_SOMMEIL:6,R_EVEIL:6,R_REVES:6,R_JETONS:6 --config-json {"tenir_coute_que_coute":false,"coups_d_eclat":false,"harpie_une_proie":true,"piege_sur_demande":true,"protection_gardien":true,"jeton_special":true,"pions_oubli":[1,1,1,1,1,0],"mini_plateau":true,"jauge_max":[4,4,4,4,4,4],"zone_eveil":[22,22,22,22],"zone_sommeil":[29,29,29,29],"poids_jeton":3,"poids_pion":3} --question Mini-plateau, seconde campagne, c4r-d --graine 20270301`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B3_ATTENTIF | 57.85 %, descriptif | 1182 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_CHOIX | 74.68 %, descriptif | 788 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_EVEIL | 72.36 %, descriptif | 394 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_SOMMEIL | 74.56 %, descriptif | 394 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R_EVEIL | 60.30 %, descriptif | 1182 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R_JETONS | 52.93 %, descriptif | 1182 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R_REVES | 64.17 %, descriptif | 1182 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | T_EVEIL | 60.02 %, descriptif | 1182 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | T_SOMMEIL | 66.61 %, descriptif | 1182 parties |

## tir-c4r-c

2 janv. 2027 · historique · commit `4dc109a` · `labo.py marche2-candidat --volet v1a-socle --plans naturel --profils-graines B7_CHOIX:4,B7_EVEIL:2,B7_SOMMEIL:2,B3_ATTENTIF:6,T_EVEIL:6,T_SOMMEIL:6,R_EVEIL:6,R_REVES:6,R_JETONS:6 --config-json {"tenir_coute_que_coute":false,"coups_d_eclat":false,"harpie_une_proie":true,"piege_sur_demande":true,"protection_gardien":true,"jeton_special":true,"pions_oubli":[1,1,1,1,1,0],"mini_plateau":true,"jauge_max":[4,4,4,4,4,4],"zone_eveil":[22,22,22,22],"zone_sommeil":[25,25,25,25],"poids_jeton":3,"poids_pion":2} --question Mini-plateau, seconde campagne, c4r-c --graine 20270301`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B3_ATTENTIF | 57.86 %, descriptif | 1182 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_CHOIX | 74.40 %, descriptif | 788 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_EVEIL | 72.06 %, descriptif | 394 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_SOMMEIL | 74.09 %, descriptif | 394 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R_EVEIL | 60.23 %, descriptif | 1182 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R_JETONS | 52.93 %, descriptif | 1182 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R_REVES | 63.94 %, descriptif | 1182 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | T_EVEIL | 60.01 %, descriptif | 1182 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | T_SOMMEIL | 66.56 %, descriptif | 1182 parties |

## tir-c4r-b

2 janv. 2027 · historique · commit `9162ed4` · `labo.py marche2-candidat --volet v1a-socle --plans naturel --profils-graines B7_CHOIX:4,B7_EVEIL:2,B7_SOMMEIL:2,B3_ATTENTIF:6,T_EVEIL:6,T_SOMMEIL:6,R_EVEIL:6,R_REVES:6,R_JETONS:6 --config-json {"tenir_coute_que_coute":false,"coups_d_eclat":false,"harpie_une_proie":true,"piege_sur_demande":true,"protection_gardien":true,"jeton_special":true,"pions_oubli":[1,1,1,1,1,0],"mini_plateau":true,"jauge_max":[3,3,3,3,3,3],"zone_eveil":[17,17,17,17],"zone_sommeil":[20,20,20,20],"poids_jeton":3,"poids_pion":2} --question Mini-plateau, seconde campagne, c4r-b --graine 20270301`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B3_ATTENTIF | 57.91 %, descriptif | 1182 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_CHOIX | 74.61 %, descriptif | 788 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_EVEIL | 72.70 %, descriptif | 394 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_SOMMEIL | 74.78 %, descriptif | 394 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R_EVEIL | 60.39 %, descriptif | 1182 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R_JETONS | 53.13 %, descriptif | 1182 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R_REVES | 63.97 %, descriptif | 1182 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | T_EVEIL | 60.01 %, descriptif | 1182 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | T_SOMMEIL | 66.60 %, descriptif | 1182 parties |

## tir-c4r-a

2 janv. 2027 · historique · commit `7700478` · `labo.py marche2-candidat --volet v1a-socle --plans naturel --profils-graines B7_CHOIX:4,B7_EVEIL:2,B7_SOMMEIL:2,B3_ATTENTIF:6,T_EVEIL:6,T_SOMMEIL:6,R_EVEIL:6,R_REVES:6,R_JETONS:6 --config-json {"tenir_coute_que_coute":false,"coups_d_eclat":false,"harpie_une_proie":true,"piege_sur_demande":true,"protection_gardien":true,"jeton_special":true,"pions_oubli":[1,1,1,1,1,0],"mini_plateau":true,"jauge_max":[3,3,3,3,3,3],"zone_eveil":[18,18,18,18],"zone_sommeil":[20,20,20,20],"poids_jeton":3,"poids_pion":2} --question Mini-plateau, seconde campagne, c4r-a --graine 20270301`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B3_ATTENTIF | 57.82 %, descriptif | 1182 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_CHOIX | 74.64 %, descriptif | 788 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_EVEIL | 72.46 %, descriptif | 394 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_SOMMEIL | 74.71 %, descriptif | 394 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R_EVEIL | 60.12 %, descriptif | 1182 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R_JETONS | 52.85 %, descriptif | 1182 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R_REVES | 63.97 %, descriptif | 1182 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | T_EVEIL | 59.83 %, descriptif | 1182 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | T_SOMMEIL | 66.58 %, descriptif | 1182 parties |

## tir-c4c-f5b

2 janv. 2027 · historique · commit `1caad59` · `labo.py marche2-candidat --volet v1a-socle --plans naturel --profils-graines B7_CHOIX:3,B7_EVEIL:2,B7_SOMMEIL:2,B3_ATTENTIF:5,T_EVEIL:5,T_SOMMEIL:5,R_EVEIL:5,R_REVES:5,R_JETONS:5 --config-json {"tenir_coute_que_coute":false,"coups_d_eclat":false,"harpie_une_proie":true,"piege_sur_demande":true,"protection_gardien":true,"jeton_special":true,"pions_oubli":[1,1,1,1,1,0],"mini_plateau":true,"zone_a":[5,5,5,5]} --question Mini-plateau, seconde campagne, c4c-f5b --graine 20270303`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B3_ATTENTIF | 57.55 %, descriptif | 985 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_CHOIX | 74.99 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_EVEIL | 74.16 %, descriptif | 394 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_SOMMEIL | 75.69 %, descriptif | 394 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R_EVEIL | 62.52 %, descriptif | 985 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R_JETONS | 55.16 %, descriptif | 985 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R_REVES | 65.55 %, descriptif | 985 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | T_EVEIL | 61.05 %, descriptif | 985 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | T_SOMMEIL | 67.17 %, descriptif | 985 parties |

## tir-c4c-f5a

2 janv. 2027 · historique · commit `42a806f` · `labo.py marche2-candidat --volet v1a-socle --plans naturel --profils-graines B7_CHOIX:3,B7_EVEIL:2,B7_SOMMEIL:2,B3_ATTENTIF:5,T_EVEIL:5,T_SOMMEIL:5,R_EVEIL:5,R_REVES:5,R_JETONS:5 --config-json {"tenir_coute_que_coute":false,"coups_d_eclat":false,"harpie_une_proie":true,"piege_sur_demande":true,"protection_gardien":true,"jeton_special":true,"pions_oubli":[1,1,1,1,1,0],"mini_plateau":true,"zone_a":[5,5,5,5]} --question Mini-plateau, seconde campagne, c4c-f5a --graine 20270302`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B3_ATTENTIF | 57.94 %, descriptif | 985 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_CHOIX | 74.50 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_EVEIL | 72.54 %, descriptif | 394 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_SOMMEIL | 75.17 %, descriptif | 394 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R_EVEIL | 62.82 %, descriptif | 985 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R_JETONS | 56.00 %, descriptif | 985 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R_REVES | 65.94 %, descriptif | 985 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | T_EVEIL | 60.43 %, descriptif | 985 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | T_SOMMEIL | 66.73 %, descriptif | 985 parties |

## tir-c4c-f4b

2 janv. 2027 · historique · commit `35a4355` · `labo.py marche2-candidat --volet v1a-socle --plans naturel --profils-graines B7_CHOIX:3,B7_EVEIL:2,B7_SOMMEIL:2,B3_ATTENTIF:5,T_EVEIL:5,T_SOMMEIL:5,R_EVEIL:5,R_REVES:5,R_JETONS:5 --config-json {"tenir_coute_que_coute":false,"coups_d_eclat":false,"harpie_une_proie":true,"piege_sur_demande":true,"protection_gardien":true,"jeton_special":true,"pions_oubli":[1,1,1,1,1,0],"mini_plateau":true,"zone_a":[4,4,4,4]} --question Mini-plateau, seconde campagne, c4c-f4b --graine 20270303`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B3_ATTENTIF | 57.33 %, descriptif | 985 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_CHOIX | 74.08 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_EVEIL | 71.45 %, descriptif | 394 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_SOMMEIL | 74.55 %, descriptif | 394 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R_EVEIL | 60.33 %, descriptif | 985 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R_JETONS | 53.16 %, descriptif | 985 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R_REVES | 64.34 %, descriptif | 985 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | T_EVEIL | 60.19 %, descriptif | 985 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | T_SOMMEIL | 66.74 %, descriptif | 985 parties |

## tir-c4c-f4a

2 janv. 2027 · historique · commit `a991035` · `labo.py marche2-candidat --volet v1a-socle --plans naturel --profils-graines B7_CHOIX:3,B7_EVEIL:2,B7_SOMMEIL:2,B3_ATTENTIF:5,T_EVEIL:5,T_SOMMEIL:5,R_EVEIL:5,R_REVES:5,R_JETONS:5 --config-json {"tenir_coute_que_coute":false,"coups_d_eclat":false,"harpie_une_proie":true,"piege_sur_demande":true,"protection_gardien":true,"jeton_special":true,"pions_oubli":[1,1,1,1,1,0],"mini_plateau":true,"zone_a":[4,4,4,4]} --question Mini-plateau, seconde campagne, c4c-f4a --graine 20270302`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B3_ATTENTIF | 57.73 %, descriptif | 985 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_CHOIX | 74.31 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_EVEIL | 72.30 %, descriptif | 394 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_SOMMEIL | 74.33 %, descriptif | 394 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R_EVEIL | 60.55 %, descriptif | 985 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R_JETONS | 54.19 %, descriptif | 985 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R_REVES | 64.55 %, descriptif | 985 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | T_EVEIL | 59.60 %, descriptif | 985 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | T_SOMMEIL | 66.13 %, descriptif | 985 parties |

## tir-c4c-db

2 janv. 2027 · historique · commit `4dd441c` · `labo.py marche2-candidat --volet v1a-socle --plans naturel --profils-graines B7_CHOIX:3,B7_EVEIL:2,B7_SOMMEIL:2,B3_ATTENTIF:5,T_EVEIL:5,T_SOMMEIL:5,R_EVEIL:5,R_REVES:5,R_JETONS:5 --config-json {"tenir_coute_que_coute":false,"coups_d_eclat":false,"harpie_une_proie":true,"piege_sur_demande":true,"protection_gardien":true,"jeton_special":true,"pions_oubli":[1,1,1,1,1,0],"mini_plateau":true,"jauge_max":[4,4,4,4,4,4],"zone_eveil":[22,22,22,22],"zone_sommeil":[29,29,29,29],"poids_jeton":3,"poids_pion":3} --question Mini-plateau, seconde campagne, c4c-db --graine 20270303`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B3_ATTENTIF | 57.38 %, descriptif | 985 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_CHOIX | 74.77 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_EVEIL | 72.43 %, descriptif | 394 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_SOMMEIL | 74.84 %, descriptif | 394 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R_EVEIL | 60.00 %, descriptif | 985 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R_JETONS | 52.92 %, descriptif | 985 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R_REVES | 64.14 %, descriptif | 985 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | T_EVEIL | 60.08 %, descriptif | 985 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | T_SOMMEIL | 66.90 %, descriptif | 985 parties |

## tir-c4c-da

2 janv. 2027 · historique · commit `eeb7937` · `labo.py marche2-candidat --volet v1a-socle --plans naturel --profils-graines B7_CHOIX:3,B7_EVEIL:2,B7_SOMMEIL:2,B3_ATTENTIF:5,T_EVEIL:5,T_SOMMEIL:5,R_EVEIL:5,R_REVES:5,R_JETONS:5 --config-json {"tenir_coute_que_coute":false,"coups_d_eclat":false,"harpie_une_proie":true,"piege_sur_demande":true,"protection_gardien":true,"jeton_special":true,"pions_oubli":[1,1,1,1,1,0],"mini_plateau":true,"jauge_max":[4,4,4,4,4,4],"zone_eveil":[22,22,22,22],"zone_sommeil":[29,29,29,29],"poids_jeton":3,"poids_pion":3} --question Mini-plateau, seconde campagne, c4c-da --graine 20270302`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B3_ATTENTIF | 57.69 %, descriptif | 985 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_CHOIX | 74.35 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_EVEIL | 71.71 %, descriptif | 394 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_SOMMEIL | 74.59 %, descriptif | 394 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R_EVEIL | 60.13 %, descriptif | 985 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R_JETONS | 53.72 %, descriptif | 985 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R_REVES | 64.56 %, descriptif | 985 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | T_EVEIL | 59.35 %, descriptif | 985 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | T_SOMMEIL | 66.38 %, descriptif | 985 parties |

## tir-c4c-cb

2 janv. 2027 · historique · commit `0896271` · `labo.py marche2-candidat --volet v1a-socle --plans naturel --profils-graines B7_CHOIX:3,B7_EVEIL:2,B7_SOMMEIL:2,B3_ATTENTIF:5,T_EVEIL:5,T_SOMMEIL:5,R_EVEIL:5,R_REVES:5,R_JETONS:5 --config-json {"tenir_coute_que_coute":false,"coups_d_eclat":false,"harpie_une_proie":true,"piege_sur_demande":true,"protection_gardien":true,"jeton_special":true,"pions_oubli":[1,1,1,1,1,0],"mini_plateau":true,"jauge_max":[4,4,4,4,4,4],"zone_eveil":[22,22,22,22],"zone_sommeil":[25,25,25,25],"poids_jeton":3,"poids_pion":2} --question Mini-plateau, seconde campagne, c4c-cb --graine 20270303`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B3_ATTENTIF | 57.37 %, descriptif | 985 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_CHOIX | 74.86 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_EVEIL | 71.95 %, descriptif | 394 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_SOMMEIL | 74.72 %, descriptif | 394 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R_EVEIL | 59.94 %, descriptif | 985 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R_JETONS | 52.92 %, descriptif | 985 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R_REVES | 64.00 %, descriptif | 985 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | T_EVEIL | 60.06 %, descriptif | 985 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | T_SOMMEIL | 66.84 %, descriptif | 985 parties |

## tir-c4c-ca

2 janv. 2027 · historique · commit `cf212f3` · `labo.py marche2-candidat --volet v1a-socle --plans naturel --profils-graines B7_CHOIX:3,B7_EVEIL:2,B7_SOMMEIL:2,B3_ATTENTIF:5,T_EVEIL:5,T_SOMMEIL:5,R_EVEIL:5,R_REVES:5,R_JETONS:5 --config-json {"tenir_coute_que_coute":false,"coups_d_eclat":false,"harpie_une_proie":true,"piege_sur_demande":true,"protection_gardien":true,"jeton_special":true,"pions_oubli":[1,1,1,1,1,0],"mini_plateau":true,"jauge_max":[4,4,4,4,4,4],"zone_eveil":[22,22,22,22],"zone_sommeil":[25,25,25,25],"poids_jeton":3,"poids_pion":2} --question Mini-plateau, seconde campagne, c4c-ca --graine 20270302`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B3_ATTENTIF | 57.69 %, descriptif | 985 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_CHOIX | 74.62 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_EVEIL | 71.35 %, descriptif | 394 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_SOMMEIL | 75.49 %, descriptif | 394 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R_EVEIL | 60.10 %, descriptif | 985 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R_JETONS | 53.72 %, descriptif | 985 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R_REVES | 64.38 %, descriptif | 985 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | T_EVEIL | 59.34 %, descriptif | 985 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | T_SOMMEIL | 66.30 %, descriptif | 985 parties |

## tir-c3r-f5

2 janv. 2027 · historique · commit `584af99` · `labo.py marche2-candidat --volet v1a-socle --plans naturel --profils-graines B7_CHOIX:4,B7_EVEIL:2,B7_SOMMEIL:2,B3_ATTENTIF:6,T_EVEIL:6,T_SOMMEIL:6,R_EVEIL:6,R_REVES:6,R_JETONS:6 --config-json {"tenir_coute_que_coute":false,"coups_d_eclat":false,"harpie_une_proie":true,"piege_sur_demande":true,"protection_gardien":true,"jeton_special":true,"pions_oubli":[1,1,1,1,1,0],"mini_plateau":true,"zone_a_par_tour":[5,5,5,5,5,5]} --question Mini-plateau, seconde campagne, c3r-f5 --graine 20270203`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B3_ATTENTIF | 58.22 %, descriptif | 1182 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_CHOIX | 75.71 %, descriptif | 788 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_EVEIL | 74.38 %, descriptif | 394 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_SOMMEIL | 74.77 %, descriptif | 394 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R_EVEIL | 62.99 %, descriptif | 1182 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R_JETONS | 55.79 %, descriptif | 1182 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R_REVES | 66.02 %, descriptif | 1182 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | T_EVEIL | 60.90 %, descriptif | 1182 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | T_SOMMEIL | 66.92 %, descriptif | 1182 parties |

## tir-c3r-f4

2 janv. 2027 · historique · commit `99678fe` · `labo.py marche2-candidat --volet v1a-socle --plans naturel --profils-graines B7_CHOIX:4,B7_EVEIL:2,B7_SOMMEIL:2,B3_ATTENTIF:6,T_EVEIL:6,T_SOMMEIL:6,R_EVEIL:6,R_REVES:6,R_JETONS:6 --config-json {"tenir_coute_que_coute":false,"coups_d_eclat":false,"harpie_une_proie":true,"piege_sur_demande":true,"protection_gardien":true,"jeton_special":true,"pions_oubli":[1,1,1,1,1,0],"mini_plateau":true,"zone_a_par_tour":[4,4,4,4,4,4]} --question Mini-plateau, seconde campagne, c3r-f4 --graine 20270203`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B3_ATTENTIF | 57.92 %, descriptif | 1182 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_CHOIX | 73.57 %, descriptif | 788 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_EVEIL | 71.57 %, descriptif | 394 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_SOMMEIL | 73.42 %, descriptif | 394 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R_EVEIL | 60.71 %, descriptif | 1182 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R_JETONS | 53.90 %, descriptif | 1182 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R_REVES | 64.85 %, descriptif | 1182 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | T_EVEIL | 60.00 %, descriptif | 1182 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | T_SOMMEIL | 66.41 %, descriptif | 1182 parties |

## tir-c3r-f3

2 janv. 2027 · historique · commit `35e667d` · `labo.py marche2-candidat --volet v1a-socle --plans naturel --profils-graines B7_CHOIX:4,B7_EVEIL:2,B7_SOMMEIL:2,B3_ATTENTIF:6,T_EVEIL:6,T_SOMMEIL:6,R_EVEIL:6,R_REVES:6,R_JETONS:6 --config-json {"tenir_coute_que_coute":false,"coups_d_eclat":false,"harpie_une_proie":true,"piege_sur_demande":true,"protection_gardien":true,"jeton_special":true,"pions_oubli":[1,1,1,1,1,0],"mini_plateau":true,"zone_a_par_tour":[3,3,3,3,3,3]} --question Mini-plateau, seconde campagne, c3r-f3 --graine 20270203`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B3_ATTENTIF | 57.85 %, descriptif | 1182 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_CHOIX | 73.55 %, descriptif | 788 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_EVEIL | 71.76 %, descriptif | 394 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_SOMMEIL | 73.47 %, descriptif | 394 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R_EVEIL | 59.89 %, descriptif | 1182 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R_JETONS | 53.29 %, descriptif | 1182 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R_REVES | 64.30 %, descriptif | 1182 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | T_EVEIL | 59.62 %, descriptif | 1182 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | T_SOMMEIL | 66.26 %, descriptif | 1182 parties |

## tir-c3r-555333

2 janv. 2027 · historique · commit `0f75070` · `labo.py marche2-candidat --volet v1a-socle --plans naturel --profils-graines B7_CHOIX:4,B7_EVEIL:2,B7_SOMMEIL:2,B3_ATTENTIF:6,T_EVEIL:6,T_SOMMEIL:6,R_EVEIL:6,R_REVES:6,R_JETONS:6 --config-json {"tenir_coute_que_coute":false,"coups_d_eclat":false,"harpie_une_proie":true,"piege_sur_demande":true,"protection_gardien":true,"jeton_special":true,"pions_oubli":[1,1,1,1,1,0],"mini_plateau":true,"zone_a_par_tour":[5,5,5,3,3,3]} --question Mini-plateau, seconde campagne, c3r-555333 --graine 20270203`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B3_ATTENTIF | 57.98 %, descriptif | 1182 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_CHOIX | 73.98 %, descriptif | 788 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_EVEIL | 72.59 %, descriptif | 394 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_SOMMEIL | 73.87 %, descriptif | 394 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R_EVEIL | 61.23 %, descriptif | 1182 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R_JETONS | 54.18 %, descriptif | 1182 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R_REVES | 64.88 %, descriptif | 1182 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | T_EVEIL | 60.06 %, descriptif | 1182 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | T_SOMMEIL | 66.47 %, descriptif | 1182 parties |

## tir-c3r-366222

2 janv. 2027 · historique · commit `2efedf0` · `labo.py marche2-candidat --volet v1a-socle --plans naturel --profils-graines B7_CHOIX:4,B7_EVEIL:2,B7_SOMMEIL:2,B3_ATTENTIF:6,T_EVEIL:6,T_SOMMEIL:6,R_EVEIL:6,R_REVES:6,R_JETONS:6 --config-json {"tenir_coute_que_coute":false,"coups_d_eclat":false,"harpie_une_proie":true,"piege_sur_demande":true,"protection_gardien":true,"jeton_special":true,"pions_oubli":[1,1,1,1,1,0],"mini_plateau":true,"zone_a_par_tour":[3,6,6,2,2,2]} --question Mini-plateau, seconde campagne, c3r-366222 --graine 20270203`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B3_ATTENTIF | 57.94 %, descriptif | 1182 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_CHOIX | 73.69 %, descriptif | 788 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_EVEIL | 72.20 %, descriptif | 394 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_SOMMEIL | 73.29 %, descriptif | 394 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R_EVEIL | 60.53 %, descriptif | 1182 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R_JETONS | 53.85 %, descriptif | 1182 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R_REVES | 64.53 %, descriptif | 1182 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | T_EVEIL | 59.79 %, descriptif | 1182 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | T_SOMMEIL | 66.31 %, descriptif | 1182 parties |

## tir-c3r-353333

2 janv. 2027 · historique · commit `58c3476` · `labo.py marche2-candidat --volet v1a-socle --plans naturel --profils-graines B7_CHOIX:4,B7_EVEIL:2,B7_SOMMEIL:2,B3_ATTENTIF:6,T_EVEIL:6,T_SOMMEIL:6,R_EVEIL:6,R_REVES:6,R_JETONS:6 --config-json {"tenir_coute_que_coute":false,"coups_d_eclat":false,"harpie_une_proie":true,"piege_sur_demande":true,"protection_gardien":true,"jeton_special":true,"pions_oubli":[1,1,1,1,1,0],"mini_plateau":true,"zone_a_par_tour":[3,5,3,3,3,3]} --question Mini-plateau, seconde campagne, c3r-353333 --graine 20270203`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B3_ATTENTIF | 57.88 %, descriptif | 1182 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_CHOIX | 73.38 %, descriptif | 788 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_EVEIL | 71.60 %, descriptif | 394 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_SOMMEIL | 73.80 %, descriptif | 394 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R_EVEIL | 60.45 %, descriptif | 1182 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R_JETONS | 53.56 %, descriptif | 1182 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R_REVES | 64.48 %, descriptif | 1182 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | T_EVEIL | 59.76 %, descriptif | 1182 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | T_SOMMEIL | 66.34 %, descriptif | 1182 parties |

## tir-c3r-255552

2 janv. 2027 · historique · commit `f159519` · `labo.py marche2-candidat --volet v1a-socle --plans naturel --profils-graines B7_CHOIX:4,B7_EVEIL:2,B7_SOMMEIL:2,B3_ATTENTIF:6,T_EVEIL:6,T_SOMMEIL:6,R_EVEIL:6,R_REVES:6,R_JETONS:6 --config-json {"tenir_coute_que_coute":false,"coups_d_eclat":false,"harpie_une_proie":true,"piege_sur_demande":true,"protection_gardien":true,"jeton_special":true,"pions_oubli":[1,1,1,1,1,0],"mini_plateau":true,"zone_a_par_tour":[2,5,5,5,5,2]} --question Mini-plateau, seconde campagne, c3r-255552 --graine 20270203`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B3_ATTENTIF | 58.03 %, descriptif | 1182 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_CHOIX | 73.95 %, descriptif | 788 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_EVEIL | 72.98 %, descriptif | 394 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_SOMMEIL | 73.93 %, descriptif | 394 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R_EVEIL | 60.54 %, descriptif | 1182 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R_JETONS | 53.98 %, descriptif | 1182 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R_REVES | 64.77 %, descriptif | 1182 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | T_EVEIL | 59.96 %, descriptif | 1182 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | T_SOMMEIL | 66.47 %, descriptif | 1182 parties |

## tir-c3r-236666

2 janv. 2027 · historique · commit `ebe6447` · `labo.py marche2-candidat --volet v1a-socle --plans naturel --profils-graines B7_CHOIX:4,B7_EVEIL:2,B7_SOMMEIL:2,B3_ATTENTIF:6,T_EVEIL:6,T_SOMMEIL:6,R_EVEIL:6,R_REVES:6,R_JETONS:6 --config-json {"tenir_coute_que_coute":false,"coups_d_eclat":false,"harpie_une_proie":true,"piege_sur_demande":true,"protection_gardien":true,"jeton_special":true,"pions_oubli":[1,1,1,1,1,0],"mini_plateau":true,"zone_a_par_tour":[2,3,6,6,6,6]} --question Mini-plateau, seconde campagne, c3r-236666 --graine 20270203`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B3_ATTENTIF | 58.12 %, descriptif | 1182 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_CHOIX | 74.47 %, descriptif | 788 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_EVEIL | 72.86 %, descriptif | 394 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_SOMMEIL | 73.88 %, descriptif | 394 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R_EVEIL | 61.13 %, descriptif | 1182 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R_JETONS | 54.70 %, descriptif | 1182 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R_REVES | 65.26 %, descriptif | 1182 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | T_EVEIL | 60.40 %, descriptif | 1182 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | T_SOMMEIL | 66.76 %, descriptif | 1182 parties |

## tir-c3f-b2

2 janv. 2027 · historique · commit `ca70207` · `labo.py marche2-candidat --volet films-zones --plans naturel --profils-graines B7_SOMMEIL:3,B3_ATTENTIF:6,T_EVEIL:6,T_SOMMEIL:6,R_EVEIL:6,R_REVES:6,R_JETONS:6 --config-json {"tenir_coute_que_coute":false,"coups_d_eclat":false,"harpie_une_proie":true,"piege_sur_demande":true,"protection_gardien":true,"jeton_special":true,"pions_oubli":[1,1,1,1,1,0],"mini_plateau":true} --question Mini-plateau, seconde campagne, c3f-b2 --graine 20270202`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Résultat versé sans mesure extraite : lire le fichier complet |  | détail non extrait | 7683 parties |

## tir-c3f-b1

2 janv. 2027 · historique · commit `bef9db7` · `labo.py marche2-candidat --volet films-zones --plans naturel --profils-graines B7_CHOIX:3,B7_EVEIL:3 --config-json {"tenir_coute_que_coute":false,"coups_d_eclat":false,"harpie_une_proie":true,"piege_sur_demande":true,"protection_gardien":true,"jeton_special":true,"pions_oubli":[1,1,1,1,1,0],"mini_plateau":true} --question Mini-plateau, seconde campagne, c3f-b1 --graine 20270202`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Résultat versé sans mesure extraite : lire le fichier complet |  | détail non extrait | 1182 parties |

## tir-c3f-a2

2 janv. 2027 · historique · commit `49e418b` · `labo.py marche2-candidat --volet films-zones --plans naturel --profils-graines B7_SOMMEIL:3,B3_ATTENTIF:6,T_EVEIL:6,T_SOMMEIL:6,R_EVEIL:6,R_REVES:6,R_JETONS:6 --config-json {"tenir_coute_que_coute":false,"coups_d_eclat":false,"harpie_une_proie":true,"piege_sur_demande":true,"protection_gardien":true,"jeton_special":true,"pions_oubli":[1,1,1,1,1,0],"mini_plateau":true} --question Mini-plateau, seconde campagne, c3f-a2 --graine 20270201`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Résultat versé sans mesure extraite : lire le fichier complet |  | détail non extrait | 7683 parties |

## tir-c3f-a1

2 janv. 2027 · historique · commit `2bca83a` · `labo.py marche2-candidat --volet films-zones --plans naturel --profils-graines B7_CHOIX:3,B7_EVEIL:3 --config-json {"tenir_coute_que_coute":false,"coups_d_eclat":false,"harpie_une_proie":true,"piege_sur_demande":true,"protection_gardien":true,"jeton_special":true,"pions_oubli":[1,1,1,1,1,0],"mini_plateau":true} --question Mini-plateau, seconde campagne, c3f-a1 --graine 20270201`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Résultat versé sans mesure extraite : lire le fichier complet |  | détail non extrait | 1182 parties |

## tir-c3c-f5b

2 janv. 2027 · historique · commit `0ca0384` · `labo.py marche2-candidat --volet v1a-socle --plans naturel --profils-graines B7_CHOIX:3,B7_EVEIL:2,B7_SOMMEIL:2,B3_ATTENTIF:5,T_EVEIL:5,T_SOMMEIL:5,R_EVEIL:5,R_REVES:5,R_JETONS:5 --config-json {"tenir_coute_que_coute":false,"coups_d_eclat":false,"harpie_une_proie":true,"piege_sur_demande":true,"protection_gardien":true,"jeton_special":true,"pions_oubli":[1,1,1,1,1,0],"mini_plateau":true,"zone_a_par_tour":[5,5,5,5,5,5]} --question Mini-plateau, seconde campagne, c3c-f5b --graine 20270205`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B3_ATTENTIF | 58.24 %, descriptif | 985 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_CHOIX | 74.78 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_EVEIL | 74.63 %, descriptif | 394 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_SOMMEIL | 74.86 %, descriptif | 394 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R_EVEIL | 62.69 %, descriptif | 985 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R_JETONS | 55.78 %, descriptif | 985 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R_REVES | 66.64 %, descriptif | 985 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | T_EVEIL | 60.92 %, descriptif | 985 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | T_SOMMEIL | 67.19 %, descriptif | 985 parties |

## tir-c3c-f5a

2 janv. 2027 · historique · commit `8f51b1e` · `labo.py marche2-candidat --volet v1a-socle --plans naturel --profils-graines B7_CHOIX:3,B7_EVEIL:2,B7_SOMMEIL:2,B3_ATTENTIF:5,T_EVEIL:5,T_SOMMEIL:5,R_EVEIL:5,R_REVES:5,R_JETONS:5 --config-json {"tenir_coute_que_coute":false,"coups_d_eclat":false,"harpie_une_proie":true,"piege_sur_demande":true,"protection_gardien":true,"jeton_special":true,"pions_oubli":[1,1,1,1,1,0],"mini_plateau":true,"zone_a_par_tour":[5,5,5,5,5,5]} --question Mini-plateau, seconde campagne, c3c-f5a --graine 20270204`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B3_ATTENTIF | 57.95 %, descriptif | 985 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_CHOIX | 75.86 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_EVEIL | 74.58 %, descriptif | 394 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_SOMMEIL | 74.87 %, descriptif | 394 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R_EVEIL | 62.50 %, descriptif | 985 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R_JETONS | 55.02 %, descriptif | 985 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R_REVES | 65.32 %, descriptif | 985 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | T_EVEIL | 61.24 %, descriptif | 985 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | T_SOMMEIL | 67.37 %, descriptif | 985 parties |

## tir-c3c-f4b

2 janv. 2027 · historique · commit `52b0e94` · `labo.py marche2-candidat --volet v1a-socle --plans naturel --profils-graines B7_CHOIX:3,B7_EVEIL:2,B7_SOMMEIL:2,B3_ATTENTIF:5,T_EVEIL:5,T_SOMMEIL:5,R_EVEIL:5,R_REVES:5,R_JETONS:5 --config-json {"tenir_coute_que_coute":false,"coups_d_eclat":false,"harpie_une_proie":true,"piege_sur_demande":true,"protection_gardien":true,"jeton_special":true,"pions_oubli":[1,1,1,1,1,0],"mini_plateau":true,"zone_a_par_tour":[4,4,4,4,4,4]} --question Mini-plateau, seconde campagne, c3c-f4b --graine 20270205`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B3_ATTENTIF | 57.98 %, descriptif | 985 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_CHOIX | 74.45 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_EVEIL | 72.16 %, descriptif | 394 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_SOMMEIL | 74.32 %, descriptif | 394 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R_EVEIL | 60.60 %, descriptif | 985 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R_JETONS | 53.91 %, descriptif | 985 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R_REVES | 65.51 %, descriptif | 985 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | T_EVEIL | 60.05 %, descriptif | 985 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | T_SOMMEIL | 66.76 %, descriptif | 985 parties |

## tir-c3c-f4a

2 janv. 2027 · historique · commit `2960cf5` · `labo.py marche2-candidat --volet v1a-socle --plans naturel --profils-graines B7_CHOIX:3,B7_EVEIL:2,B7_SOMMEIL:2,B3_ATTENTIF:5,T_EVEIL:5,T_SOMMEIL:5,R_EVEIL:5,R_REVES:5,R_JETONS:5 --config-json {"tenir_coute_que_coute":false,"coups_d_eclat":false,"harpie_une_proie":true,"piege_sur_demande":true,"protection_gardien":true,"jeton_special":true,"pions_oubli":[1,1,1,1,1,0],"mini_plateau":true,"zone_a_par_tour":[4,4,4,4,4,4]} --question Mini-plateau, seconde campagne, c3c-f4a --graine 20270204`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B3_ATTENTIF | 57.63 %, descriptif | 985 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_CHOIX | 74.68 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_EVEIL | 72.91 %, descriptif | 394 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_SOMMEIL | 74.12 %, descriptif | 394 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R_EVEIL | 60.41 %, descriptif | 985 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R_JETONS | 53.36 %, descriptif | 985 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R_REVES | 64.27 %, descriptif | 985 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | T_EVEIL | 60.39 %, descriptif | 985 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | T_SOMMEIL | 66.81 %, descriptif | 985 parties |

## tir-c3c-366222b

2 janv. 2027 · historique · commit `06cb7e0` · `labo.py marche2-candidat --volet v1a-socle --plans naturel --profils-graines B7_CHOIX:3,B7_EVEIL:2,B7_SOMMEIL:2,B3_ATTENTIF:5,T_EVEIL:5,T_SOMMEIL:5,R_EVEIL:5,R_REVES:5,R_JETONS:5 --config-json {"tenir_coute_que_coute":false,"coups_d_eclat":false,"harpie_une_proie":true,"piege_sur_demande":true,"protection_gardien":true,"jeton_special":true,"pions_oubli":[1,1,1,1,1,0],"mini_plateau":true,"zone_a_par_tour":[3,6,6,2,2,2]} --question Mini-plateau, seconde campagne, c3c-366222b --graine 20270205`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B3_ATTENTIF | 57.95 %, descriptif | 985 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_CHOIX | 74.77 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_EVEIL | 73.60 %, descriptif | 394 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_SOMMEIL | 74.60 %, descriptif | 394 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R_EVEIL | 60.34 %, descriptif | 985 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R_JETONS | 53.83 %, descriptif | 985 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R_REVES | 65.08 %, descriptif | 985 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | T_EVEIL | 59.94 %, descriptif | 985 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | T_SOMMEIL | 66.63 %, descriptif | 985 parties |

## tir-c3c-366222a

2 janv. 2027 · historique · commit `2cfccce` · `labo.py marche2-candidat --volet v1a-socle --plans naturel --profils-graines B7_CHOIX:3,B7_EVEIL:2,B7_SOMMEIL:2,B3_ATTENTIF:5,T_EVEIL:5,T_SOMMEIL:5,R_EVEIL:5,R_REVES:5,R_JETONS:5 --config-json {"tenir_coute_que_coute":false,"coups_d_eclat":false,"harpie_une_proie":true,"piege_sur_demande":true,"protection_gardien":true,"jeton_special":true,"pions_oubli":[1,1,1,1,1,0],"mini_plateau":true,"zone_a_par_tour":[3,6,6,2,2,2]} --question Mini-plateau, seconde campagne, c3c-366222a --graine 20270204`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B3_ATTENTIF | 57.58 %, descriptif | 985 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_CHOIX | 74.55 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_EVEIL | 73.64 %, descriptif | 394 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_SOMMEIL | 73.99 %, descriptif | 394 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R_EVEIL | 60.12 %, descriptif | 985 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R_JETONS | 53.23 %, descriptif | 985 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R_REVES | 63.86 %, descriptif | 985 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | T_EVEIL | 60.15 %, descriptif | 985 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | T_SOMMEIL | 66.74 %, descriptif | 985 parties |

## tir-c3c-235555b

2 janv. 2027 · historique · commit `94a4994` · `labo.py marche2-candidat --volet v1a-socle --plans naturel --profils-graines B7_CHOIX:3,B7_EVEIL:2,B7_SOMMEIL:2,B3_ATTENTIF:5,T_EVEIL:5,T_SOMMEIL:5,R_EVEIL:5,R_REVES:5,R_JETONS:5 --config-json {"tenir_coute_que_coute":false,"coups_d_eclat":false,"harpie_une_proie":true,"piege_sur_demande":true,"protection_gardien":true,"jeton_special":true,"pions_oubli":[1,1,1,1,1,0],"mini_plateau":true,"zone_a_par_tour":[2,3,5,5,5,5]} --question Mini-plateau, seconde campagne, c3c-235555b --graine 20270205`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B3_ATTENTIF | 58.08 %, descriptif | 985 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_CHOIX | 74.45 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_EVEIL | 72.93 %, descriptif | 394 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_SOMMEIL | 74.23 %, descriptif | 394 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R_EVEIL | 60.48 %, descriptif | 985 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R_JETONS | 54.29 %, descriptif | 985 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R_REVES | 65.27 %, descriptif | 985 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | T_EVEIL | 60.24 %, descriptif | 985 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | T_SOMMEIL | 66.80 %, descriptif | 985 parties |

## tir-c3c-235555a

2 janv. 2027 · historique · commit `a3891e1` · `labo.py marche2-candidat --volet v1a-socle --plans naturel --profils-graines B7_CHOIX:3,B7_EVEIL:2,B7_SOMMEIL:2,B3_ATTENTIF:5,T_EVEIL:5,T_SOMMEIL:5,R_EVEIL:5,R_REVES:5,R_JETONS:5 --config-json {"tenir_coute_que_coute":false,"coups_d_eclat":false,"harpie_une_proie":true,"piege_sur_demande":true,"protection_gardien":true,"jeton_special":true,"pions_oubli":[1,1,1,1,1,0],"mini_plateau":true,"zone_a_par_tour":[2,3,5,5,5,5]} --question Mini-plateau, seconde campagne, c3c-235555a --graine 20270204`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B3_ATTENTIF | 57.79 %, descriptif | 985 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_CHOIX | 74.93 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_EVEIL | 73.18 %, descriptif | 394 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_SOMMEIL | 74.00 %, descriptif | 394 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R_EVEIL | 60.39 %, descriptif | 985 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R_JETONS | 53.52 %, descriptif | 985 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R_REVES | 64.03 %, descriptif | 985 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | T_EVEIL | 60.54 %, descriptif | 985 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | T_SOMMEIL | 66.88 %, descriptif | 985 parties |

## tir-mp3-rec1-fin

1 janv. 2027 · historique · commit `3802212` · `labo.py marche2-candidat --volet v1a-socle --plans naturel --profils-graines S_REVES_COMPLET:3,S_MIXTE:3,S_EVEIL:3,S_SOMMEIL:3,R_REVES:3,R_REVES_X:3,R_EVEIL_A:3,R_EVEIL_B:3,R_EVEIL_C:3,R_EVEIL_D:3,R_EVEIL_E:3,T_SOMMEIL:3,T_SOMMEIL_X:3,T_EVEIL_A:3,T_EVEIL_B:3,T_EVEIL_D:3,B3_ATTENTIF:3 --config-json {"tenir_coute_que_coute":false,"coups_d_eclat":false,"harpie_une_proie":true,"piege_sur_demande":true,"protection_gardien":true,"jeton_special":true,"pions_oubli":[1,1,1,1,1,0],"mini_plateau":true} --question Mini-plateau, seconde campagne, mp3-rec1-fin`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B3_ATTENTIF | 57.83 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R_EVEIL_A | 55.05 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R_EVEIL_B | 55.16 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R_EVEIL_C | 58.71 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R_EVEIL_D | 61.65 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R_EVEIL_E | 61.47 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R_REVES_X | 66.41 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R_REVES | 65.17 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | S_EVEIL | 56.20 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | S_MIXTE | 56.14 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | S_REVES_COMPLET | 64.42 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | S_SOMMEIL | 65.03 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | T_EVEIL_A | 56.83 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | T_EVEIL_B | 56.87 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | T_EVEIL_D | 61.64 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | T_SOMMEIL_X | 66.33 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | T_SOMMEIL | 66.24 %, descriptif | 591 parties |

## tir-mp3-rec1-7t

1 janv. 2027 · historique · commit `d2dfe7b` · `labo.py marche2-candidat --volet v1a-socle --plans naturel --profils-graines S_REVES_COMPLET:3,S_MIXTE:3,S_EVEIL:3,S_SOMMEIL:3,R_REVES:3,R_REVES_X:3,R_EVEIL_A:3,R_EVEIL_B:3,R_EVEIL_C:3,R_EVEIL_D:3,R_EVEIL_E:3,T_SOMMEIL:3,T_SOMMEIL_X:3,T_EVEIL_A:3,T_EVEIL_B:3,T_EVEIL_D:3,B3_ATTENTIF:3 --config-json {"tenir_coute_que_coute":false,"coups_d_eclat":false,"harpie_une_proie":true,"piege_sur_demande":true,"protection_gardien":true,"jeton_special":true,"pions_oubli":[1,1,1,1,1,0],"mini_plateau":true,"sans_arret_presage":true} --question Mini-plateau, seconde campagne, mp3-rec1-7t`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B3_ATTENTIF | 57.50 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R_EVEIL_A | 52.32 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R_EVEIL_B | 52.39 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R_EVEIL_C | 56.33 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R_EVEIL_D | 59.27 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R_EVEIL_E | 59.26 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R_REVES_X | 63.88 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R_REVES | 62.64 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | S_EVEIL | 55.35 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | S_MIXTE | 53.67 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | S_REVES_COMPLET | 60.83 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | S_SOMMEIL | 63.10 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | T_EVEIL_A | 55.72 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | T_EVEIL_B | 55.66 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | T_EVEIL_D | 60.43 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | T_SOMMEIL_X | 65.49 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | T_SOMMEIL | 64.98 %, descriptif | 591 parties |

## tir-mp3-menace-recettes

1 janv. 2027 · historique · commit `84a7bbe` · `labo.py marche2-candidat --volet menace-piste --plans naturel --profils-graines S_SOMMEIL:3,S_REVES_COMPLET:3,S_EVEIL:3 --config-json {"tenir_coute_que_coute":false,"coups_d_eclat":false,"harpie_une_proie":true,"piege_sur_demande":true,"protection_gardien":true,"jeton_special":true,"pions_oubli":[1,1,1,1,1,0],"mini_plateau":true} --question Mini-plateau, seconde campagne, mp3-menace-recettes`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Résultat versé sans mesure extraite : lire le fichier complet |  | détail non extrait | 37912 parties |

## tir-mp3-menace-b6

1 janv. 2027 · historique · commit `89fe3f7` · `labo.py marche2-candidat --volet menace-piste --plans naturel --profils-graines B6_ROLLOUT:1 --config-json {"tenir_coute_que_coute":false,"coups_d_eclat":false,"harpie_une_proie":true,"piege_sur_demande":true,"protection_gardien":true,"jeton_special":true,"pions_oubli":[1,1,1,1,1,0],"mini_plateau":true} --question Mini-plateau, seconde campagne, mp3-menace-b6`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Résultat versé sans mesure extraite : lire le fichier complet |  | détail non extrait | 4134 parties |

## tir-mp3-essai-surc-fin

1 janv. 2027 · historique · commit `16b1f55` · `labo.py marche2-candidat --volet v1a-socle --plans naturel --profils-graines X_B6_REVES:1,X_B6_REVES_DB:1,X_B6_D:1,X_B6_EVEIL:1,X_B6_EVEIL_KM:1,B6_ROLLOUT:1 --config-json {"tenir_coute_que_coute":false,"coups_d_eclat":false,"harpie_une_proie":true,"piege_sur_demande":true,"protection_gardien":true,"jeton_special":true,"pions_oubli":[1,1,1,1,1,0],"mini_plateau":true} --question Mini-plateau, seconde campagne, mp3-essai-surc-fin`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B6_ROLLOUT | 63.63 %, descriptif | 197 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | X_B6_D | 63.60 %, descriptif | 197 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | X_B6_EVEIL_KM | 63.06 %, descriptif | 197 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | X_B6_EVEIL | 60.99 %, descriptif | 197 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | X_B6_REVES_DB | 65.23 %, descriptif | 197 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | X_B6_REVES | 66.62 %, descriptif | 197 parties |

## tir-mp3-essai-surc-7t

1 janv. 2027 · historique · commit `ad898ac` · `labo.py marche2-candidat --volet v1a-socle --plans naturel --profils-graines X_B6_REVES:1,X_B6_REVES_DB:1,X_B6_D:1,X_B6_EVEIL:1,X_B6_EVEIL_KM:1,B6_ROLLOUT:1 --config-json {"tenir_coute_que_coute":false,"coups_d_eclat":false,"harpie_une_proie":true,"piege_sur_demande":true,"protection_gardien":true,"jeton_special":true,"pions_oubli":[1,1,1,1,1,0],"mini_plateau":true,"sans_arret_presage":true} --question Mini-plateau, seconde campagne, mp3-essai-surc-7t`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B6_ROLLOUT | 63.15 %, descriptif | 197 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | X_B6_D | 63.96 %, descriptif | 197 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | X_B6_EVEIL_KM | 62.55 %, descriptif | 197 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | X_B6_EVEIL | 60.20 %, descriptif | 197 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | X_B6_REVES_DB | 63.73 %, descriptif | 197 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | X_B6_REVES | 64.61 %, descriptif | 197 parties |

## tir-mp3-b7b-fin

1 janv. 2027 · historique · commit `8c6554a` · `labo.py marche2-candidat --volet v1a-socle --plans naturel --profils-graines B7_EVEIL_X0:2,B7_EVEIL:1,B7_CHOIX:1 --config-json {"tenir_coute_que_coute":false,"coups_d_eclat":false,"harpie_une_proie":true,"piege_sur_demande":true,"protection_gardien":true,"jeton_special":true,"pions_oubli":[1,1,1,1,1,0],"mini_plateau":true} --question Mini-plateau, seconde campagne, mp3-b7b-fin`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_CHOIX | 73.00 %, descriptif | 197 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_EVEIL_X0 | 63.43 %, descriptif | 394 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_EVEIL | 71.41 %, descriptif | 197 parties |

## tir-mp3-b7b-7t

1 janv. 2027 · historique · commit `9af7de8` · `labo.py marche2-candidat --volet v1a-socle --plans naturel --profils-graines B7_EVEIL_X0:2,B7_EVEIL:1,B7_CHOIX:1 --config-json {"tenir_coute_que_coute":false,"coups_d_eclat":false,"harpie_une_proie":true,"piege_sur_demande":true,"protection_gardien":true,"jeton_special":true,"pions_oubli":[1,1,1,1,1,0],"mini_plateau":true,"sans_arret_presage":true} --question Mini-plateau, seconde campagne, mp3-b7b-7t`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_CHOIX | 72.34 %, descriptif | 197 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_EVEIL_X0 | 61.15 %, descriptif | 394 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_EVEIL | 71.02 %, descriptif | 197 parties |

## tir-mp3-b7a-fin

1 janv. 2027 · historique · commit `64922ed` · `labo.py marche2-candidat --volet v1a-socle --plans naturel --profils-graines B7_SOMMEIL_X0:2,B7_SOMMEIL:1,B7_SOMMEIL_X2:1 --config-json {"tenir_coute_que_coute":false,"coups_d_eclat":false,"harpie_une_proie":true,"piege_sur_demande":true,"protection_gardien":true,"jeton_special":true,"pions_oubli":[1,1,1,1,1,0],"mini_plateau":true} --question Mini-plateau, seconde campagne, mp3-b7a-fin`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_SOMMEIL_X0 | 66.65 %, descriptif | 394 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_SOMMEIL_X2 | 75.58 %, descriptif | 197 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_SOMMEIL | 73.72 %, descriptif | 197 parties |

## tir-mp3-b7a-7t

1 janv. 2027 · historique · commit `a1ede0e` · `labo.py marche2-candidat --volet v1a-socle --plans naturel --profils-graines B7_SOMMEIL_X0:2,B7_SOMMEIL:1,B7_SOMMEIL_X2:1 --config-json {"tenir_coute_que_coute":false,"coups_d_eclat":false,"harpie_une_proie":true,"piege_sur_demande":true,"protection_gardien":true,"jeton_special":true,"pions_oubli":[1,1,1,1,1,0],"mini_plateau":true,"sans_arret_presage":true} --question Mini-plateau, seconde campagne, mp3-b7a-7t`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_SOMMEIL_X0 | 64.85 %, descriptif | 394 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_SOMMEIL_X2 | 74.60 %, descriptif | 197 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_SOMMEIL | 72.43 %, descriptif | 197 parties |

## tir-mp2-usage-unique

1 janv. 2027 · historique · commit `d7cdeef` · `labo.py marche2-candidat --volet v1a-socle --plans naturel --profils-graines S_REVES_SIMPLE:3,S_REVES_COMPLET:3,S_MIXTE:3,S_EVEIL:3,S_SOMMEIL:3 --config-json {"tenir_coute_que_coute":false,"coups_d_eclat":false,"harpie_une_proie":true,"piege_sur_demande":true,"protection_gardien":true,"jeton_special":true,"pions_oubli":[1,1,1,1,1,0],"mini_plateau":true,"jeton_usage_unique":true} --question Mini-plateau des fins anticipees, reglage mp2-usage-unique`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | S_EVEIL | 55.14 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | S_MIXTE | 56.00 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | S_REVES_COMPLET | 64.42 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | S_REVES_SIMPLE | 60.05 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | S_SOMMEIL | 65.00 %, descriptif | 591 parties |

## tir-mp2-sommeil6

1 janv. 2027 · historique · commit `a165909` · `labo.py marche2-candidat --volet v1a-socle --plans naturel --profils-graines B3_ATTENTIF:3,B6_ROLLOUT:1,C_PROTEGE_CYCLE:3,C_CHAINE_SOBRE:3,S_REVES_SIMPLE:3,S_REVES_COMPLET:3,S_MIXTE:3,S_EVEIL:3,S_SOMMEIL:3 --config-json {"tenir_coute_que_coute":false,"coups_d_eclat":false,"harpie_une_proie":true,"piege_sur_demande":true,"protection_gardien":true,"jeton_special":true,"pions_oubli":[1,1,1,1,1,0],"mini_plateau":true,"zone_sommeil":[6,6,6,6]} --question Mini-plateau des fins anticipees, reglage mp2-sommeil6`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B3_ATTENTIF | 57.78 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B6_ROLLOUT | 63.75 %, descriptif | 197 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | C_CHAINE_SOBRE | 43.96 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | C_PROTEGE_CYCLE | 41.81 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | S_EVEIL | 56.20 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | S_MIXTE | 55.23 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | S_REVES_COMPLET | 61.75 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | S_REVES_SIMPLE | 58.55 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | S_SOMMEIL | 63.91 %, descriptif | 591 parties |

## tir-mp2-sommeil4

1 janv. 2027 · historique · commit `13c75af` · `labo.py marche2-candidat --volet v1a-socle --plans naturel --profils-graines S_REVES_SIMPLE:3,S_REVES_COMPLET:3,S_MIXTE:3,S_EVEIL:3,S_SOMMEIL:3 --config-json {"tenir_coute_que_coute":false,"coups_d_eclat":false,"harpie_une_proie":true,"piege_sur_demande":true,"protection_gardien":true,"jeton_special":true,"pions_oubli":[1,1,1,1,1,0],"mini_plateau":true,"zone_sommeil":[4,4,4,4]} --question Mini-plateau des fins anticipees, reglage mp2-sommeil4`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | S_EVEIL | 56.21 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | S_MIXTE | 56.72 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | S_REVES_COMPLET | 66.06 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | S_REVES_SIMPLE | 62.02 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | S_SOMMEIL | 66.52 %, descriptif | 591 parties |

## tir-mp2-sommeil-5566

1 janv. 2027 · historique · commit `ee82501` · `labo.py marche2-candidat --volet v1a-socle --plans naturel --profils-graines B3_ATTENTIF:3,B6_ROLLOUT:1,C_PROTEGE_CYCLE:3,C_CHAINE_SOBRE:3,S_REVES_SIMPLE:3,S_REVES_COMPLET:3,S_MIXTE:3,S_EVEIL:3,S_SOMMEIL:3 --config-json {"tenir_coute_que_coute":false,"coups_d_eclat":false,"harpie_une_proie":true,"piege_sur_demande":true,"protection_gardien":true,"jeton_special":true,"pions_oubli":[1,1,1,1,1,0],"mini_plateau":true,"zone_sommeil":[5,5,6,6]} --question Mini-plateau des fins anticipees, reglage mp2-sommeil-5566`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B3_ATTENTIF | 57.82 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B6_ROLLOUT | 63.61 %, descriptif | 197 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | C_CHAINE_SOBRE | 43.96 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | C_PROTEGE_CYCLE | 41.81 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | S_EVEIL | 56.20 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | S_MIXTE | 55.35 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | S_REVES_COMPLET | 62.03 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | S_REVES_SIMPLE | 58.66 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | S_SOMMEIL | 64.02 %, descriptif | 591 parties |

## tir-mp2-sans-pions

1 janv. 2027 · historique · commit `bf6c19c` · `labo.py marche2-candidat --volet v1a-socle --plans naturel --profils-graines S_REVES_SIMPLE:3,S_REVES_COMPLET:3,S_MIXTE:3,S_EVEIL:3,S_SOMMEIL:3 --config-json {"tenir_coute_que_coute":false,"coups_d_eclat":false,"harpie_une_proie":true,"piege_sur_demande":true,"protection_gardien":true,"jeton_special":true,"pions_oubli":null,"mini_plateau":true,"sans_arret_presage":true} --question Mini-plateau des fins anticipees, reglage mp2-sans-pions`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | S_EVEIL | 55.52 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | S_MIXTE | 66.25 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | S_REVES_COMPLET | 72.89 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | S_REVES_SIMPLE | 62.63 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | S_SOMMEIL | 71.51 %, descriptif | 591 parties |

## tir-mp2-sans-fin

1 janv. 2027 · historique · commit `5d8b7b7` · `labo.py marche2-candidat --volet v1a-socle --plans naturel --profils-graines S_REVES_SIMPLE:3,S_REVES_COMPLET:3,S_MIXTE:3,S_EVEIL:3,S_SOMMEIL:3 --config-json {"tenir_coute_que_coute":false,"coups_d_eclat":false,"harpie_une_proie":true,"piege_sur_demande":true,"protection_gardien":true,"jeton_special":true,"pions_oubli":[1,1,1,1,1,0],"mini_plateau":true,"sans_arret_presage":true} --question Mini-plateau des fins anticipees, reglage mp2-sans-fin`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | S_EVEIL | 55.35 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | S_MIXTE | 53.67 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | S_REVES_COMPLET | 60.83 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | S_REVES_SIMPLE | 58.06 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | S_SOMMEIL | 63.10 %, descriptif | 591 parties |

## tir-mp2-pions6

1 janv. 2027 · historique · commit `f4ef8cc` · `labo.py marche2-candidat --volet v1a-socle --plans naturel --profils-graines S_REVES_SIMPLE:3,S_REVES_COMPLET:3,S_MIXTE:3,S_EVEIL:3,S_SOMMEIL:3 --config-json {"tenir_coute_que_coute":false,"coups_d_eclat":false,"harpie_une_proie":true,"piege_sur_demande":true,"protection_gardien":true,"jeton_special":true,"pions_oubli":[1,1,1,1,1,1],"mini_plateau":true} --question Mini-plateau des fins anticipees, reglage mp2-pions6`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | S_EVEIL | 56.30 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | S_MIXTE | 63.97 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | S_REVES_COMPLET | 72.79 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | S_REVES_SIMPLE | 69.30 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | S_SOMMEIL | 71.42 %, descriptif | 591 parties |

## tir-mp2-pions4-sommeil4

1 janv. 2027 · historique · commit `e698a37` · `labo.py marche2-candidat --volet v1a-socle --plans naturel --profils-graines B3_ATTENTIF:3,B6_ROLLOUT:1,C_PROTEGE_CYCLE:3,C_CHAINE_SOBRE:3,S_REVES_SIMPLE:3,S_REVES_COMPLET:3,S_MIXTE:3,S_EVEIL:3,S_SOMMEIL:3 --config-json {"tenir_coute_que_coute":false,"coups_d_eclat":false,"harpie_une_proie":true,"piege_sur_demande":true,"protection_gardien":true,"jeton_special":true,"pions_oubli":[1,1,1,1,0,0],"mini_plateau":true,"zone_sommeil":[4,4,4,4]} --question Mini-plateau des fins anticipees, reglage mp2-pions4-sommeil4`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B3_ATTENTIF | 57.42 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B6_ROLLOUT | 61.81 %, descriptif | 197 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | C_CHAINE_SOBRE | 43.96 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | C_PROTEGE_CYCLE | 41.81 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | S_EVEIL | 55.92 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | S_MIXTE | 52.22 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | S_REVES_COMPLET | 60.44 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | S_REVES_SIMPLE | 54.58 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | S_SOMMEIL | 61.57 %, descriptif | 591 parties |

## tir-mp2-pions4

1 janv. 2027 · historique · commit `73b50c5` · `labo.py marche2-candidat --volet v1a-socle --plans naturel --profils-graines B3_ATTENTIF:3,B6_ROLLOUT:1,C_PROTEGE_CYCLE:3,C_CHAINE_SOBRE:3,S_REVES_SIMPLE:3,S_REVES_COMPLET:3,S_MIXTE:3,S_EVEIL:3,S_SOMMEIL:3 --config-json {"tenir_coute_que_coute":false,"coups_d_eclat":false,"harpie_une_proie":true,"piege_sur_demande":true,"protection_gardien":true,"jeton_special":true,"pions_oubli":[1,1,1,1,0,0],"mini_plateau":true} --question Mini-plateau des fins anticipees, reglage mp2-pions4`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B3_ATTENTIF | 57.38 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B6_ROLLOUT | 61.71 %, descriptif | 197 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | C_CHAINE_SOBRE | 43.96 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | C_PROTEGE_CYCLE | 41.81 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | S_EVEIL | 55.89 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | S_MIXTE | 51.69 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | S_REVES_COMPLET | 58.33 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | S_REVES_SIMPLE | 53.43 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | S_SOMMEIL | 60.54 %, descriptif | 591 parties |

## tir-mp2-pions10

1 janv. 2027 · historique · commit `8116d70` · `labo.py marche2-candidat --volet v1a-socle --plans naturel --profils-graines S_REVES_SIMPLE:3,S_REVES_COMPLET:3,S_MIXTE:3,S_EVEIL:3,S_SOMMEIL:3 --config-json {"tenir_coute_que_coute":false,"coups_d_eclat":false,"harpie_une_proie":true,"piege_sur_demande":true,"protection_gardien":true,"jeton_special":true,"pions_oubli":[2,2,2,2,2,0],"mini_plateau":true} --question Mini-plateau des fins anticipees, reglage mp2-pions10`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | S_EVEIL | 56.28 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | S_MIXTE | 66.17 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | S_REVES_COMPLET | 73.53 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | S_REVES_SIMPLE | 66.52 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | S_SOMMEIL | 72.76 %, descriptif | 591 parties |

## tir-mp2-par-peuple

1 janv. 2027 · historique · commit `196f89f` · `labo.py marche2-candidat --volet v1a-socle --plans naturel --profils-graines S_REVES_SIMPLE:3,S_REVES_COMPLET:3,S_MIXTE:3,S_EVEIL:3,S_SOMMEIL:3 --config-json {"tenir_coute_que_coute":false,"coups_d_eclat":false,"harpie_une_proie":true,"piege_sur_demande":true,"protection_gardien":true,"jeton_special":true,"pions_oubli":[1,1,1,1,1,0],"mini_plateau":true,"jeton_reserve":"PEUPLE"} --question Mini-plateau des fins anticipees, reglage mp2-par-peuple`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | S_EVEIL | 56.37 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | S_MIXTE | 56.15 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | S_REVES_COMPLET | 64.42 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | S_REVES_SIMPLE | 60.05 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | S_SOMMEIL | 65.03 %, descriptif | 591 parties |

## tir-mp2-eveil3-sommeil4

1 janv. 2027 · historique · commit `acd6410` · `labo.py marche2-candidat --volet v1a-socle --plans naturel --profils-graines S_REVES_SIMPLE:3,S_REVES_COMPLET:3,S_MIXTE:3,S_EVEIL:3,S_SOMMEIL:3 --config-json {"tenir_coute_que_coute":false,"coups_d_eclat":false,"harpie_une_proie":true,"piege_sur_demande":true,"protection_gardien":true,"jeton_special":true,"pions_oubli":[1,1,1,1,1,0],"mini_plateau":true,"zone_eveil":[3,3,3,3],"zone_sommeil":[4,4,4,4]} --question Mini-plateau des fins anticipees, reglage mp2-eveil3-sommeil4`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | S_EVEIL | 55.47 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | S_MIXTE | 56.53 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | S_REVES_COMPLET | 66.06 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | S_REVES_SIMPLE | 62.02 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | S_SOMMEIL | 66.44 %, descriptif | 591 parties |

## tir-mp2-eveil3

1 janv. 2027 · historique · commit `0988dfe` · `labo.py marche2-candidat --volet v1a-socle --plans naturel --profils-graines S_REVES_SIMPLE:3,S_REVES_COMPLET:3,S_MIXTE:3,S_EVEIL:3,S_SOMMEIL:3 --config-json {"tenir_coute_que_coute":false,"coups_d_eclat":false,"harpie_une_proie":true,"piege_sur_demande":true,"protection_gardien":true,"jeton_special":true,"pions_oubli":[1,1,1,1,1,0],"mini_plateau":true,"zone_eveil":[3,3,3,3]} --question Mini-plateau des fins anticipees, reglage mp2-eveil3`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | S_EVEIL | 55.46 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | S_MIXTE | 55.64 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | S_REVES_COMPLET | 64.42 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | S_REVES_SIMPLE | 60.05 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | S_SOMMEIL | 64.93 %, descriptif | 591 parties |

## tir-mp2-base

1 janv. 2027 · historique · commit `70ca7ea` · `labo.py marche2-candidat --volet v1a-socle --plans naturel --profils-graines S_REVES_SIMPLE:3,S_REVES_COMPLET:3,S_MIXTE:3,S_EVEIL:3,S_SOMMEIL:3 --config-json {"tenir_coute_que_coute":false,"coups_d_eclat":false,"harpie_une_proie":true,"piege_sur_demande":true,"protection_gardien":true,"jeton_special":true,"pions_oubli":[1,1,1,1,1,0],"mini_plateau":true} --question Mini-plateau des fins anticipees, reglage mp2-base`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | S_EVEIL | 56.20 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | S_MIXTE | 56.14 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | S_REVES_COMPLET | 64.42 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | S_REVES_SIMPLE | 60.05 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | S_SOMMEIL | 65.03 %, descriptif | 591 parties |

## tir-mp2-b6

1 janv. 2027 · historique · commit `c0478ca` · `labo.py marche2-candidat --volet v1a-socle --plans naturel --profils-graines S_REVES_SIMPLE:3,S_REVES_COMPLET:3,S_MIXTE:3,S_EVEIL:3,S_SOMMEIL:3 --config-json {"tenir_coute_que_coute":false,"coups_d_eclat":false,"harpie_une_proie":true,"piege_sur_demande":true,"protection_gardien":true,"jeton_special":true,"pions_oubli":[1,1,1,1,1,0],"mini_plateau":true,"zone_b":[6,6,6,6]} --question Mini-plateau des fins anticipees, reglage mp2-b6`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | S_EVEIL | 55.31 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | S_MIXTE | 54.02 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | S_REVES_COMPLET | 61.75 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | S_REVES_SIMPLE | 58.55 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | S_SOMMEIL | 63.48 %, descriptif | 591 parties |

## tir-mp2-b4

1 janv. 2027 · historique · commit `3919ff1` · `labo.py marche2-candidat --volet v1a-socle --plans naturel --profils-graines S_REVES_SIMPLE:3,S_REVES_COMPLET:3,S_MIXTE:3,S_EVEIL:3,S_SOMMEIL:3 --config-json {"tenir_coute_que_coute":false,"coups_d_eclat":false,"harpie_une_proie":true,"piege_sur_demande":true,"protection_gardien":true,"jeton_special":true,"pions_oubli":[1,1,1,1,1,0],"mini_plateau":true,"zone_b":[4,4,4,4]} --question Mini-plateau des fins anticipees, reglage mp2-b4`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | S_EVEIL | 58.97 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | S_MIXTE | 60.07 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | S_REVES_COMPLET | 68.09 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | S_REVES_SIMPLE | 62.83 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | S_SOMMEIL | 67.89 %, descriptif | 591 parties |

## tir-mp2-a-plus

1 janv. 2027 · historique · commit `50f2c73` · `labo.py marche2-candidat --volet v1a-socle --plans naturel --profils-graines S_REVES_SIMPLE:3,S_REVES_COMPLET:3,S_MIXTE:3,S_EVEIL:3,S_SOMMEIL:3 --config-json {"tenir_coute_que_coute":false,"coups_d_eclat":false,"harpie_une_proie":true,"piege_sur_demande":true,"protection_gardien":true,"jeton_special":true,"pions_oubli":[1,1,1,1,1,0],"mini_plateau":true,"zone_a":[4,5,6,7]} --question Mini-plateau des fins anticipees, reglage mp2-a-plus`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | S_EVEIL | 57.52 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | S_MIXTE | 57.78 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | S_REVES_COMPLET | 65.66 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | S_REVES_SIMPLE | 60.71 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | S_SOMMEIL | 65.88 %, descriptif | 591 parties |

## tir-mp2-a-moins

1 janv. 2027 · historique · commit `71f30ce` · `labo.py marche2-candidat --volet v1a-socle --plans naturel --profils-graines S_REVES_SIMPLE:3,S_REVES_COMPLET:3,S_MIXTE:3,S_EVEIL:3,S_SOMMEIL:3 --config-json {"tenir_coute_que_coute":false,"coups_d_eclat":false,"harpie_une_proie":true,"piege_sur_demande":true,"protection_gardien":true,"jeton_special":true,"pions_oubli":[1,1,1,1,1,0],"mini_plateau":true,"zone_a":[2,3,4,5]} --question Mini-plateau des fins anticipees, reglage mp2-a-moins`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | S_EVEIL | 55.55 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | S_MIXTE | 54.76 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | S_REVES_COMPLET | 62.85 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | S_REVES_SIMPLE | 59.19 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | S_SOMMEIL | 63.99 %, descriptif | 591 parties |

## tir-mp1-usage-unique

1 janv. 2027 · historique · commit `42fc760` · `labo.py marche2-candidat --volet v1a-socle --plans naturel --profils-graines B3_ATTENTIF:3,B6_ROLLOUT:1,C_PROTEGE_CYCLE:3,C_CHAINE_SOBRE:3,C_REVES_SECRET:3,C_REVES_COMPLET:3,C_MIXTE:3 --config-json {"tenir_coute_que_coute":false,"coups_d_eclat":false,"harpie_une_proie":true,"piege_sur_demande":true,"protection_gardien":true,"jeton_special":true,"pions_oubli":[1,1,1,1,1,0],"mini_plateau":true,"jeton_usage_unique":true} --question Mini-plateau des fins anticipees, reglage mp1-usage-unique`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B3_ATTENTIF | 57.84 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B6_ROLLOUT | 63.68 %, descriptif | 197 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | C_CHAINE_SOBRE | 43.94 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | C_MIXTE | 43.73 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | C_PROTEGE_CYCLE | 41.74 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | C_REVES_COMPLET | 56.43 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | C_REVES_SECRET | 54.76 %, descriptif | 591 parties |

## tir-mp1-sommeil4

1 janv. 2027 · historique · commit `52f3af2` · `labo.py marche2-candidat --volet v1a-socle --plans naturel --profils-graines B3_ATTENTIF:3,B6_ROLLOUT:1,C_PROTEGE_CYCLE:3,C_CHAINE_SOBRE:3,C_REVES_SECRET:3,C_REVES_COMPLET:3,C_MIXTE:3 --config-json {"tenir_coute_que_coute":false,"coups_d_eclat":false,"harpie_une_proie":true,"piege_sur_demande":true,"protection_gardien":true,"jeton_special":true,"pions_oubli":[1,1,1,1,1,0],"mini_plateau":true,"zone_sommeil":[4,4,4,4]} --question Mini-plateau des fins anticipees, reglage mp1-sommeil4`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B3_ATTENTIF | 57.91 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B6_ROLLOUT | 64.14 %, descriptif | 197 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | C_CHAINE_SOBRE | 43.96 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | C_MIXTE | 43.77 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | C_PROTEGE_CYCLE | 41.81 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | C_REVES_COMPLET | 57.69 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | C_REVES_SECRET | 55.66 %, descriptif | 591 parties |

## tir-mp1-sans-pions

1 janv. 2027 · historique · commit `28fb6b1` · `labo.py marche2-candidat --volet v1a-socle --plans naturel --profils-graines B3_ATTENTIF:3,B6_ROLLOUT:1,C_PROTEGE_CYCLE:3,C_CHAINE_SOBRE:3,C_REVES_SECRET:3,C_REVES_COMPLET:3,C_MIXTE:3 --config-json {"tenir_coute_que_coute":false,"coups_d_eclat":false,"harpie_une_proie":true,"piege_sur_demande":true,"protection_gardien":true,"jeton_special":true,"pions_oubli":null,"mini_plateau":true,"sans_arret_presage":true} --question Mini-plateau des fins anticipees, reglage mp1-sans-pions`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B3_ATTENTIF | 57.92 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B6_ROLLOUT | 66.13 %, descriptif | 197 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | C_CHAINE_SOBRE | 42.72 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | C_MIXTE | 43.39 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | C_PROTEGE_CYCLE | 41.18 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | C_REVES_COMPLET | 60.44 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | C_REVES_SECRET | 57.14 %, descriptif | 591 parties |

## tir-mp1-sans-fin

1 janv. 2027 · historique · commit `5b43772` · `labo.py marche2-candidat --volet v1a-socle --plans naturel --profils-graines B3_ATTENTIF:3,B6_ROLLOUT:1,C_PROTEGE_CYCLE:3,C_CHAINE_SOBRE:3,C_REVES_SECRET:3,C_REVES_COMPLET:3,C_MIXTE:3 --config-json {"tenir_coute_que_coute":false,"coups_d_eclat":false,"harpie_une_proie":true,"piege_sur_demande":true,"protection_gardien":true,"jeton_special":true,"pions_oubli":[1,1,1,1,1,0],"mini_plateau":true,"sans_arret_presage":true} --question Mini-plateau des fins anticipees, reglage mp1-sans-fin`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B3_ATTENTIF | 57.50 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B6_ROLLOUT | 63.15 %, descriptif | 197 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | C_CHAINE_SOBRE | 42.72 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | C_MIXTE | 43.06 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | C_PROTEGE_CYCLE | 41.18 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | C_REVES_COMPLET | 55.33 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | C_REVES_SECRET | 54.17 %, descriptif | 591 parties |

## tir-mp1-pions6

1 janv. 2027 · historique · commit `b114cec` · `labo.py marche2-candidat --volet v1a-socle --plans naturel --profils-graines B3_ATTENTIF:3,B6_ROLLOUT:1,C_PROTEGE_CYCLE:3,C_CHAINE_SOBRE:3,C_REVES_SECRET:3,C_REVES_COMPLET:3,C_MIXTE:3 --config-json {"tenir_coute_que_coute":false,"coups_d_eclat":false,"harpie_une_proie":true,"piege_sur_demande":true,"protection_gardien":true,"jeton_special":true,"pions_oubli":[1,1,1,1,1,1],"mini_plateau":true} --question Mini-plateau des fins anticipees, reglage mp1-pions6`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B3_ATTENTIF | 58.05 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B6_ROLLOUT | 66.74 %, descriptif | 197 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | C_CHAINE_SOBRE | 43.96 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | C_MIXTE | 46.13 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | C_PROTEGE_CYCLE | 41.81 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | C_REVES_COMPLET | 61.95 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | C_REVES_SECRET | 60.21 %, descriptif | 591 parties |

## tir-mp1-pions10

1 janv. 2027 · historique · commit `feaebb8` · `labo.py marche2-candidat --volet v1a-socle --plans naturel --profils-graines B3_ATTENTIF:3,B6_ROLLOUT:1,C_PROTEGE_CYCLE:3,C_CHAINE_SOBRE:3,C_REVES_SECRET:3,C_REVES_COMPLET:3,C_MIXTE:3 --config-json {"tenir_coute_que_coute":false,"coups_d_eclat":false,"harpie_une_proie":true,"piege_sur_demande":true,"protection_gardien":true,"jeton_special":true,"pions_oubli":[2,2,2,2,2,0],"mini_plateau":true} --question Mini-plateau des fins anticipees, reglage mp1-pions10`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B3_ATTENTIF | 58.10 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B6_ROLLOUT | 66.89 %, descriptif | 197 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | C_CHAINE_SOBRE | 43.96 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | C_MIXTE | 44.06 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | C_PROTEGE_CYCLE | 41.81 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | C_REVES_COMPLET | 61.73 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | C_REVES_SECRET | 58.28 %, descriptif | 591 parties |

## tir-mp1-par-peuple

1 janv. 2027 · historique · commit `c253aee` · `labo.py marche2-candidat --volet v1a-socle --plans naturel --profils-graines B3_ATTENTIF:3,B6_ROLLOUT:1,C_PROTEGE_CYCLE:3,C_CHAINE_SOBRE:3,C_REVES_SECRET:3,C_REVES_COMPLET:3,C_MIXTE:3 --config-json {"tenir_coute_que_coute":false,"coups_d_eclat":false,"harpie_une_proie":true,"piege_sur_demande":true,"protection_gardien":true,"jeton_special":true,"pions_oubli":[1,1,1,1,1,0],"mini_plateau":true,"jeton_reserve":"PEUPLE"} --question Mini-plateau des fins anticipees, reglage mp1-par-peuple`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B3_ATTENTIF | 57.87 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B6_ROLLOUT | 62.83 %, descriptif | 197 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | C_CHAINE_SOBRE | 43.95 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | C_MIXTE | 43.72 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | C_PROTEGE_CYCLE | 41.83 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | C_REVES_COMPLET | 56.43 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | C_REVES_SECRET | 54.76 %, descriptif | 591 parties |

## tir-mp1-eveil3-sommeil4

1 janv. 2027 · historique · commit `eb4d212` · `labo.py marche2-candidat --volet v1a-socle --plans naturel --profils-graines B3_ATTENTIF:3,B6_ROLLOUT:1,C_PROTEGE_CYCLE:3,C_CHAINE_SOBRE:3,C_REVES_SECRET:3,C_REVES_COMPLET:3,C_MIXTE:3 --config-json {"tenir_coute_que_coute":false,"coups_d_eclat":false,"harpie_une_proie":true,"piege_sur_demande":true,"protection_gardien":true,"jeton_special":true,"pions_oubli":[1,1,1,1,1,0],"mini_plateau":true,"zone_eveil":[3,3,3,3],"zone_sommeil":[4,4,4,4]} --question Mini-plateau des fins anticipees, reglage mp1-eveil3-sommeil4`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B3_ATTENTIF | 57.79 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B6_ROLLOUT | 63.48 %, descriptif | 197 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | C_CHAINE_SOBRE | 43.57 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | C_MIXTE | 43.50 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | C_PROTEGE_CYCLE | 41.71 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | C_REVES_COMPLET | 57.69 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | C_REVES_SECRET | 55.66 %, descriptif | 591 parties |

## tir-mp1-eveil3

1 janv. 2027 · historique · commit `ce73e65` · `labo.py marche2-candidat --volet v1a-socle --plans naturel --profils-graines B3_ATTENTIF:3,B6_ROLLOUT:1,C_PROTEGE_CYCLE:3,C_CHAINE_SOBRE:3,C_REVES_SECRET:3,C_REVES_COMPLET:3,C_MIXTE:3 --config-json {"tenir_coute_que_coute":false,"coups_d_eclat":false,"harpie_une_proie":true,"piege_sur_demande":true,"protection_gardien":true,"jeton_special":true,"pions_oubli":[1,1,1,1,1,0],"mini_plateau":true,"zone_eveil":[3,3,3,3]} --question Mini-plateau des fins anticipees, reglage mp1-eveil3`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B3_ATTENTIF | 57.70 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B6_ROLLOUT | 63.76 %, descriptif | 197 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | C_CHAINE_SOBRE | 43.57 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | C_MIXTE | 43.50 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | C_PROTEGE_CYCLE | 41.71 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | C_REVES_COMPLET | 56.43 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | C_REVES_SECRET | 54.76 %, descriptif | 591 parties |

## tir-mp1-base

1 janv. 2027 · historique · commit `d97f1ff` · `labo.py marche2-candidat --volet v1a-socle --plans naturel --profils-graines B3_ATTENTIF:3,B6_ROLLOUT:1,C_PROTEGE_CYCLE:3,C_CHAINE_SOBRE:3,C_REVES_SECRET:3,C_REVES_COMPLET:3,C_MIXTE:3 --config-json {"tenir_coute_que_coute":false,"coups_d_eclat":false,"harpie_une_proie":true,"piege_sur_demande":true,"protection_gardien":true,"jeton_special":true,"pions_oubli":[1,1,1,1,1,0],"mini_plateau":true} --question Mini-plateau des fins anticipees, reglage mp1-base`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B3_ATTENTIF | 57.83 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B6_ROLLOUT | 63.63 %, descriptif | 197 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | C_CHAINE_SOBRE | 43.96 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | C_MIXTE | 43.77 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | C_PROTEGE_CYCLE | 41.81 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | C_REVES_COMPLET | 56.43 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | C_REVES_SECRET | 54.76 %, descriptif | 591 parties |

## tir-mp1-b6

1 janv. 2027 · historique · commit `3ed9773` · `labo.py marche2-candidat --volet v1a-socle --plans naturel --profils-graines B3_ATTENTIF:3,B6_ROLLOUT:1,C_PROTEGE_CYCLE:3,C_CHAINE_SOBRE:3,C_REVES_SECRET:3,C_REVES_COMPLET:3,C_MIXTE:3 --config-json {"tenir_coute_que_coute":false,"coups_d_eclat":false,"harpie_une_proie":true,"piege_sur_demande":true,"protection_gardien":true,"jeton_special":true,"pions_oubli":[1,1,1,1,1,0],"mini_plateau":true,"zone_b":[6,6,6,6]} --question Mini-plateau des fins anticipees, reglage mp1-b6`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B3_ATTENTIF | 57.58 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B6_ROLLOUT | 63.04 %, descriptif | 197 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | C_CHAINE_SOBRE | 42.75 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | C_MIXTE | 43.07 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | C_PROTEGE_CYCLE | 41.18 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | C_REVES_COMPLET | 55.57 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | C_REVES_SECRET | 54.28 %, descriptif | 591 parties |

## tir-mp1-b4

1 janv. 2027 · historique · commit `74d31bc` · `labo.py marche2-candidat --volet v1a-socle --plans naturel --profils-graines B3_ATTENTIF:3,B6_ROLLOUT:1,C_PROTEGE_CYCLE:3,C_CHAINE_SOBRE:3,C_REVES_SECRET:3,C_REVES_COMPLET:3,C_MIXTE:3 --config-json {"tenir_coute_que_coute":false,"coups_d_eclat":false,"harpie_une_proie":true,"piege_sur_demande":true,"protection_gardien":true,"jeton_special":true,"pions_oubli":[1,1,1,1,1,0],"mini_plateau":true,"zone_b":[4,4,4,4]} --question Mini-plateau des fins anticipees, reglage mp1-b4`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B3_ATTENTIF | 58.92 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B6_ROLLOUT | 64.00 %, descriptif | 197 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | C_CHAINE_SOBRE | 47.97 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | C_MIXTE | 45.95 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | C_PROTEGE_CYCLE | 45.10 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | C_REVES_COMPLET | 58.47 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | C_REVES_SECRET | 56.07 %, descriptif | 591 parties |

## tir-mp1-a-plus

1 janv. 2027 · historique · commit `d002bea` · `labo.py marche2-candidat --volet v1a-socle --plans naturel --profils-graines B3_ATTENTIF:3,B6_ROLLOUT:1,C_PROTEGE_CYCLE:3,C_CHAINE_SOBRE:3,C_REVES_SECRET:3,C_REVES_COMPLET:3,C_MIXTE:3 --config-json {"tenir_coute_que_coute":false,"coups_d_eclat":false,"harpie_une_proie":true,"piege_sur_demande":true,"protection_gardien":true,"jeton_special":true,"pions_oubli":[1,1,1,1,1,0],"mini_plateau":true,"zone_a":[4,5,6,7]} --question Mini-plateau des fins anticipees, reglage mp1-a-plus`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B3_ATTENTIF | 58.03 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B6_ROLLOUT | 63.47 %, descriptif | 197 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | C_CHAINE_SOBRE | 46.02 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | C_MIXTE | 44.67 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | C_PROTEGE_CYCLE | 43.35 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | C_REVES_COMPLET | 57.00 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | C_REVES_SECRET | 54.98 %, descriptif | 591 parties |

## tir-mp1-a-moins

1 janv. 2027 · historique · commit `66e6ec1` · `labo.py marche2-candidat --volet v1a-socle --plans naturel --profils-graines B3_ATTENTIF:3,B6_ROLLOUT:1,C_PROTEGE_CYCLE:3,C_CHAINE_SOBRE:3,C_REVES_SECRET:3,C_REVES_COMPLET:3,C_MIXTE:3 --config-json {"tenir_coute_que_coute":false,"coups_d_eclat":false,"harpie_une_proie":true,"piege_sur_demande":true,"protection_gardien":true,"jeton_special":true,"pions_oubli":[1,1,1,1,1,0],"mini_plateau":true,"zone_a":[2,3,4,5]} --question Mini-plateau des fins anticipees, reglage mp1-a-moins`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B3_ATTENTIF | 57.71 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B6_ROLLOUT | 63.47 %, descriptif | 197 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | C_CHAINE_SOBRE | 42.92 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | C_MIXTE | 43.22 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | C_PROTEGE_CYCLE | 41.27 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | C_REVES_COMPLET | 55.72 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | C_REVES_SECRET | 54.44 %, descriptif | 591 parties |

## tir-c2y-p5sans5

1 janv. 2027 · historique · commit `7a030fc` · `labo.py marche2-candidat --volet v1a-socle --plans naturel --profils-graines B7_CHOIX:1,B7_EVEIL:1,B7_SOMMEIL:1,B1_DEBUTANT:2,B3_ATTENTIF:3,T_EVEIL:3,T_SOMMEIL:3,R_EVEIL:3,R_REVES:3,R_JETONS:3,B7_EVEIL_SEC:3,B7_SOMMEIL_SEC:3 --config-json {"tenir_coute_que_coute":false,"coups_d_eclat":false,"harpie_une_proie":true,"piege_sur_demande":true,"protection_gardien":true,"jeton_special":true,"pions_oubli":[1,1,1,2,0,0],"mini_plateau":true,"zone_a":[4,4,4,4],"zone_b":[5,5,5,5],"zone_eveil":[2,2,2,2],"zone_sommeil":[5,5,5,5]} --question Mini-plateau, seconde campagne, c2y-p5sans5`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B1_DEBUTANT | 47.89 %, descriptif | 394 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B3_ATTENTIF | 57.36 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_CHOIX | 71.84 %, descriptif | 197 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_EVEIL_SEC | 61.61 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_EVEIL | 70.51 %, descriptif | 197 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_SOMMEIL_SEC | 64.44 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_SOMMEIL | 71.63 %, descriptif | 197 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R_EVEIL | 58.46 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R_JETONS | 53.77 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R_REVES | 62.02 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | T_EVEIL | 58.13 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | T_SOMMEIL | 63.61 %, descriptif | 591 parties |

## tir-c2y-p4s5

1 janv. 2027 · historique · commit `919558f` · `labo.py marche2-candidat --volet v1a-socle --plans naturel --profils-graines B7_CHOIX:1,B7_EVEIL:1,B7_SOMMEIL:1,B1_DEBUTANT:2,B3_ATTENTIF:3,T_EVEIL:3,T_SOMMEIL:3,R_EVEIL:3,R_REVES:3,R_JETONS:3,B7_EVEIL_SEC:3,B7_SOMMEIL_SEC:3 --config-json {"tenir_coute_que_coute":false,"coups_d_eclat":false,"harpie_une_proie":true,"piege_sur_demande":true,"protection_gardien":true,"jeton_special":true,"pions_oubli":[1,1,1,1,0,0],"mini_plateau":true,"zone_a":[4,4,4,4],"zone_b":[5,5,5,5],"zone_eveil":[2,2,2,2],"zone_sommeil":[5,5,5,5]} --question Mini-plateau, seconde campagne, c2y-p4s5`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B1_DEBUTANT | 47.89 %, descriptif | 394 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B3_ATTENTIF | 57.31 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_CHOIX | 71.14 %, descriptif | 197 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_EVEIL_SEC | 61.03 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_EVEIL | 69.35 %, descriptif | 197 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_SOMMEIL_SEC | 63.65 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_SOMMEIL | 70.91 %, descriptif | 197 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R_EVEIL | 57.77 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R_JETONS | 53.77 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R_REVES | 60.08 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | T_EVEIL | 57.78 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | T_SOMMEIL | 62.89 %, descriptif | 591 parties |

## tir-c2y-p4b

1 janv. 2027 · historique · commit `528e7b5` · `labo.py marche2-candidat --volet v1a-socle --plans naturel --profils-graines B7_CHOIX:1,B7_EVEIL:1,B7_SOMMEIL:1,B1_DEBUTANT:2,B3_ATTENTIF:3,T_EVEIL:3,T_SOMMEIL:3,R_EVEIL:3,R_REVES:3,R_JETONS:3,B7_EVEIL_SEC:3,B7_SOMMEIL_SEC:3 --config-json {"tenir_coute_que_coute":false,"coups_d_eclat":false,"harpie_une_proie":true,"piege_sur_demande":true,"protection_gardien":true,"jeton_special":true,"pions_oubli":[0,1,1,1,1,0],"mini_plateau":true,"zone_a":[4,4,4,4],"zone_b":[5,5,5,5],"zone_eveil":[2,2,2,2],"zone_sommeil":[4,4,4,4]} --question Mini-plateau, seconde campagne, c2y-p4b`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B1_DEBUTANT | 47.89 %, descriptif | 394 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B3_ATTENTIF | 57.46 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_CHOIX | 72.17 %, descriptif | 197 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_EVEIL_SEC | 61.46 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_EVEIL | 70.36 %, descriptif | 197 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_SOMMEIL_SEC | 64.70 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_SOMMEIL | 72.48 %, descriptif | 197 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R_EVEIL | 58.80 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R_JETONS | 53.77 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R_REVES | 62.83 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | T_EVEIL | 58.47 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | T_SOMMEIL | 64.30 %, descriptif | 591 parties |

## tir-c2y-p3s3

1 janv. 2027 · historique · commit `7bf2b50` · `labo.py marche2-candidat --volet v1a-socle --plans naturel --profils-graines B7_CHOIX:1,B7_EVEIL:1,B7_SOMMEIL:1,B1_DEBUTANT:2,B3_ATTENTIF:3,T_EVEIL:3,T_SOMMEIL:3,R_EVEIL:3,R_REVES:3,R_JETONS:3,B7_EVEIL_SEC:3,B7_SOMMEIL_SEC:3 --config-json {"tenir_coute_que_coute":false,"coups_d_eclat":false,"harpie_une_proie":true,"piege_sur_demande":true,"protection_gardien":true,"jeton_special":true,"pions_oubli":[1,1,1,0,0,0],"mini_plateau":true,"zone_a":[4,4,4,4],"zone_b":[5,5,5,5],"zone_eveil":[2,2,2,2],"zone_sommeil":[3,3,3,3]} --question Mini-plateau, seconde campagne, c2y-p3s3`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B1_DEBUTANT | 47.89 %, descriptif | 394 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B3_ATTENTIF | 56.95 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_CHOIX | 70.37 %, descriptif | 197 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_EVEIL_SEC | 59.04 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_EVEIL | 68.98 %, descriptif | 197 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_SOMMEIL_SEC | 62.76 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_SOMMEIL | 69.98 %, descriptif | 197 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R_EVEIL | 56.24 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R_JETONS | 53.77 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R_REVES | 59.79 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | T_EVEIL | 55.85 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | T_SOMMEIL | 60.87 %, descriptif | 591 parties |

## tir-c2x-z1-x2

1 janv. 2027 · historique · commit `002d737` · `labo.py marche2-candidat --volet v1a-socle --plans naturel --profils-graines B7_CHOIX_X2:1 --config-json {"tenir_coute_que_coute":false,"coups_d_eclat":false,"harpie_une_proie":true,"piege_sur_demande":true,"protection_gardien":true,"jeton_special":true,"pions_oubli":[1,1,1,1,1,0],"mini_plateau":true,"zone_a":[4,4,4,4],"zone_b":[5,5,5,5],"zone_eveil":[2,2,2,2],"zone_sommeil":[5,5,5,5]} --question Mini-plateau, seconde campagne, c2x-z1-x2`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_CHOIX_X2 | 74.97 %, descriptif | 197 parties |

## tir-c2x-unique

1 janv. 2027 · historique · commit `dd49996` · `labo.py marche2-candidat --volet v1a-socle --plans naturel --profils-graines B7_CHOIX:1,B7_EVEIL:1,B7_SOMMEIL:1,B1_DEBUTANT:2,B3_ATTENTIF:3,T_EVEIL:3,T_SOMMEIL:3,R_EVEIL:3,R_REVES:3,R_JETONS:3,B7_EVEIL_SEC:3,B7_SOMMEIL_SEC:3 --config-json {"tenir_coute_que_coute":false,"coups_d_eclat":false,"harpie_une_proie":true,"piege_sur_demande":true,"protection_gardien":true,"jeton_special":true,"pions_oubli":[1,1,1,1,1,0],"mini_plateau":true,"zone_a":[4,4,4,4],"zone_b":[5,5,5,5],"zone_eveil":[2,2,2,2],"zone_sommeil":[5,5,5,5],"jeton_usage_unique":true} --question Mini-plateau, seconde campagne, c2x-unique`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B1_DEBUTANT | 47.89 %, descriptif | 394 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B3_ATTENTIF | 57.76 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_CHOIX | 73.90 %, descriptif | 197 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_EVEIL_SEC | 62.98 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_EVEIL | 72.27 %, descriptif | 197 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_SOMMEIL_SEC | 66.99 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_SOMMEIL | 73.72 %, descriptif | 197 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R_EVEIL | 59.61 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R_JETONS | 52.24 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R_REVES | 65.16 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | T_EVEIL | 59.01 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | T_SOMMEIL | 66.16 %, descriptif | 591 parties |

## tir-c2x-p6s6

1 janv. 2027 · historique · commit `0bde1b7` · `labo.py marche2-candidat --volet v1a-socle --plans naturel --profils-graines B7_CHOIX:1,B7_EVEIL:1,B7_SOMMEIL:1,B1_DEBUTANT:2,B3_ATTENTIF:3,T_EVEIL:3,T_SOMMEIL:3,R_EVEIL:3,R_REVES:3,R_JETONS:3,B7_EVEIL_SEC:3,B7_SOMMEIL_SEC:3 --config-json {"tenir_coute_que_coute":false,"coups_d_eclat":false,"harpie_une_proie":true,"piege_sur_demande":true,"protection_gardien":true,"jeton_special":true,"pions_oubli":[1,1,1,1,1,1],"mini_plateau":true,"zone_a":[4,4,4,4],"zone_b":[5,5,5,5],"zone_eveil":[2,2,2,2],"zone_sommeil":[6,6,6,6]} --question Mini-plateau, seconde campagne, c2x-p6s6`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B1_DEBUTANT | 47.89 %, descriptif | 394 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B3_ATTENTIF | 57.96 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_CHOIX | 77.71 %, descriptif | 197 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_EVEIL_SEC | 66.60 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_EVEIL | 75.15 %, descriptif | 197 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_SOMMEIL_SEC | 71.49 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_SOMMEIL | 76.69 %, descriptif | 197 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R_EVEIL | 63.85 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R_JETONS | 53.77 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R_REVES | 69.64 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | T_EVEIL | 62.06 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | T_SOMMEIL | 69.87 %, descriptif | 591 parties |

## tir-c2x-p4s4

1 janv. 2027 · historique · commit `9462590` · `labo.py marche2-candidat --volet v1a-socle --plans naturel --profils-graines B7_CHOIX:1,B7_EVEIL:1,B7_SOMMEIL:1,B1_DEBUTANT:2,B3_ATTENTIF:3,T_EVEIL:3,T_SOMMEIL:3,R_EVEIL:3,R_REVES:3,R_JETONS:3,B7_EVEIL_SEC:3,B7_SOMMEIL_SEC:3 --config-json {"tenir_coute_que_coute":false,"coups_d_eclat":false,"harpie_une_proie":true,"piege_sur_demande":true,"protection_gardien":true,"jeton_special":true,"pions_oubli":[1,1,1,1,0,0],"mini_plateau":true,"zone_a":[4,4,4,4],"zone_b":[5,5,5,5],"zone_eveil":[2,2,2,2],"zone_sommeil":[4,4,4,4]} --question Mini-plateau, seconde campagne, c2x-p4s4`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B1_DEBUTANT | 47.89 %, descriptif | 394 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B3_ATTENTIF | 57.31 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_CHOIX | 72.52 %, descriptif | 197 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_EVEIL_SEC | 61.12 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_EVEIL | 70.05 %, descriptif | 197 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_SOMMEIL_SEC | 64.01 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_SOMMEIL | 72.13 %, descriptif | 197 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R_EVEIL | 57.86 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R_JETONS | 53.77 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R_REVES | 60.72 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | T_EVEIL | 57.78 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | T_SOMMEIL | 63.10 %, descriptif | 591 parties |

## tir-c2x-menaces

1 janv. 2027 · historique · commit `7bf4818` · `labo.py marche2-candidat --volet v1a-socle --plans naturel --profils-graines B7_CHOIX:1,B7_EVEIL:1,B7_SOMMEIL:1,B1_DEBUTANT:2,B3_ATTENTIF:3,T_EVEIL:3,T_SOMMEIL:3,R_EVEIL:3,R_REVES:3,R_JETONS:3,B7_EVEIL_SEC:3,B7_SOMMEIL_SEC:3 --config-json {"tenir_coute_que_coute":false,"coups_d_eclat":false,"harpie_une_proie":true,"piege_sur_demande":true,"protection_gardien":true,"jeton_special":true,"pions_oubli":[1,2,0,0,0,2],"mini_plateau":true,"zone_a":[4,4,4,4],"zone_b":[5,5,5,5],"zone_eveil":[2,2,2,2],"zone_sommeil":[5,5,5,5]} --question Mini-plateau, seconde campagne, c2x-menaces`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B1_DEBUTANT | 47.89 %, descriptif | 394 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B3_ATTENTIF | 57.00 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_CHOIX | 73.46 %, descriptif | 197 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_EVEIL_SEC | 63.02 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_EVEIL | 71.31 %, descriptif | 197 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_SOMMEIL_SEC | 66.76 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_SOMMEIL | 73.42 %, descriptif | 197 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R_EVEIL | 60.77 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R_JETONS | 53.77 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R_REVES | 65.31 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | T_EVEIL | 59.55 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | T_SOMMEIL | 66.83 %, descriptif | 591 parties |

## tir-c2x-jeton3

1 janv. 2027 · historique · commit `1475539` · `labo.py marche2-candidat --volet v1a-socle --plans naturel --profils-graines B7_CHOIX:1,B7_EVEIL:1,B7_SOMMEIL:1,B1_DEBUTANT:2,B3_ATTENTIF:3,T_EVEIL:3,T_SOMMEIL:3,R_EVEIL:3,R_REVES:3,R_JETONS:3,B7_EVEIL_SEC:3,B7_SOMMEIL_SEC:3 --config-json {"tenir_coute_que_coute":false,"coups_d_eclat":false,"harpie_une_proie":true,"piege_sur_demande":true,"protection_gardien":true,"jeton_special":true,"pions_oubli":[1,1,1,1,1,0],"mini_plateau":true,"zone_a":[4,4,4,4],"zone_b":[5,5,5,5],"zone_eveil":[2,2,2,2],"zone_sommeil":[5,5,5,5],"jetons_par_gardien":3} --question Mini-plateau, seconde campagne, c2x-jeton3`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B1_DEBUTANT | 47.89 %, descriptif | 394 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B3_ATTENTIF | 57.75 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_CHOIX | 74.52 %, descriptif | 197 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_EVEIL_SEC | 63.58 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_EVEIL | 72.42 %, descriptif | 197 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_SOMMEIL_SEC | 66.99 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_SOMMEIL | 73.72 %, descriptif | 197 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R_EVEIL | 60.62 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R_JETONS | 53.77 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R_REVES | 65.16 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | T_EVEIL | 59.83 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | T_SOMMEIL | 66.21 %, descriptif | 591 parties |

## tir-c2x-jeton1

1 janv. 2027 · historique · commit `d0bc78f` · `labo.py marche2-candidat --volet v1a-socle --plans naturel --profils-graines B7_CHOIX:1,B7_EVEIL:1,B7_SOMMEIL:1,B1_DEBUTANT:2,B3_ATTENTIF:3,T_EVEIL:3,T_SOMMEIL:3,R_EVEIL:3,R_REVES:3,R_JETONS:3,B7_EVEIL_SEC:3,B7_SOMMEIL_SEC:3 --config-json {"tenir_coute_que_coute":false,"coups_d_eclat":false,"harpie_une_proie":true,"piege_sur_demande":true,"protection_gardien":true,"jeton_special":true,"pions_oubli":[1,1,1,1,1,0],"mini_plateau":true,"zone_a":[4,4,4,4],"zone_b":[5,5,5,5],"zone_eveil":[2,2,2,2],"zone_sommeil":[5,5,5,5],"jetons_par_gardien":1} --question Mini-plateau, seconde campagne, c2x-jeton1`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B1_DEBUTANT | 47.89 %, descriptif | 394 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B3_ATTENTIF | 57.81 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_CHOIX | 74.20 %, descriptif | 197 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_EVEIL_SEC | 63.52 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_EVEIL | 73.42 %, descriptif | 197 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_SOMMEIL_SEC | 66.99 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_SOMMEIL | 73.70 %, descriptif | 197 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R_EVEIL | 60.68 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R_JETONS | 53.43 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R_REVES | 65.16 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | T_EVEIL | 60.10 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | T_SOMMEIL | 66.29 %, descriptif | 591 parties |

## tir-c2x-h2

1 janv. 2027 · historique · commit `7c75c83` · `labo.py marche2-candidat --volet v1a-socle --plans naturel --profils-graines B7_CHOIX:1,B7_EVEIL:1,B7_SOMMEIL:1,B1_DEBUTANT:2,B3_ATTENTIF:3,T_EVEIL:3,T_SOMMEIL:3,R_EVEIL:3,R_REVES:3,R_JETONS:3,B7_EVEIL_SEC:3,B7_SOMMEIL_SEC:3 --config-json {"tenir_coute_que_coute":false,"coups_d_eclat":false,"harpie_une_proie":true,"piege_sur_demande":true,"protection_gardien":true,"jeton_special":true,"pions_oubli":[1,1,1,1,1,0],"mini_plateau":true,"zone_a":[4,4,4,4],"zone_b":[5,5,5,5],"zone_eveil":[2,2,2,2],"zone_sommeil":[5,5,5,5],"piste_tactiques":"H2_EQUILIBREE_222"} --question Mini-plateau, seconde campagne, c2x-h2`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B1_DEBUTANT | 49.94 %, descriptif | 394 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B3_ATTENTIF | 58.76 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_CHOIX | 77.45 %, descriptif | 197 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_EVEIL_SEC | 66.27 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_EVEIL | 75.22 %, descriptif | 197 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_SOMMEIL_SEC | 69.89 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_SOMMEIL | 77.83 %, descriptif | 197 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R_EVEIL | 65.08 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R_JETONS | 57.46 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R_REVES | 68.43 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | T_EVEIL | 62.34 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | T_SOMMEIL | 68.83 %, descriptif | 591 parties |

## tir-c2x-h1

1 janv. 2027 · historique · commit `b42d8a7` · `labo.py marche2-candidat --volet v1a-socle --plans naturel --profils-graines B7_CHOIX:1,B7_EVEIL:1,B7_SOMMEIL:1,B1_DEBUTANT:2,B3_ATTENTIF:3,T_EVEIL:3,T_SOMMEIL:3,R_EVEIL:3,R_REVES:3,R_JETONS:3,B7_EVEIL_SEC:3,B7_SOMMEIL_SEC:3 --config-json {"tenir_coute_que_coute":false,"coups_d_eclat":false,"harpie_une_proie":true,"piege_sur_demande":true,"protection_gardien":true,"jeton_special":true,"pions_oubli":[1,1,1,1,1,0],"mini_plateau":true,"zone_a":[4,4,4,4],"zone_b":[5,5,5,5],"zone_eveil":[2,2,2,2],"zone_sommeil":[5,5,5,5],"piste_tactiques":"H1_ALTERNEE"} --question Mini-plateau, seconde campagne, c2x-h1`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B1_DEBUTANT | 50.02 %, descriptif | 394 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B3_ATTENTIF | 59.52 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_CHOIX | 76.01 %, descriptif | 197 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_EVEIL_SEC | 66.59 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_EVEIL | 75.09 %, descriptif | 197 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_SOMMEIL_SEC | 69.96 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_SOMMEIL | 75.35 %, descriptif | 197 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R_EVEIL | 61.91 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R_JETONS | 54.14 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R_REVES | 65.89 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | T_EVEIL | 62.07 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | T_SOMMEIL | 69.22 %, descriptif | 591 parties |

## tir-c2x-gauche

1 janv. 2027 · historique · commit `b861f73` · `labo.py marche2-candidat --volet v1a-socle --plans naturel --profils-graines B7_CHOIX:1,B7_EVEIL:1,B7_SOMMEIL:1,B1_DEBUTANT:2,B3_ATTENTIF:3,T_EVEIL:3,T_SOMMEIL:3,R_EVEIL:3,R_REVES:3,R_JETONS:3,B7_EVEIL_SEC:3,B7_SOMMEIL_SEC:3 --config-json {"tenir_coute_que_coute":false,"coups_d_eclat":false,"harpie_une_proie":true,"piege_sur_demande":true,"protection_gardien":true,"jeton_special":true,"pions_oubli":[2,2,1,0,0,0],"mini_plateau":true,"zone_a":[4,4,4,4],"zone_b":[5,5,5,5],"zone_eveil":[2,2,2,2],"zone_sommeil":[5,5,5,5]} --question Mini-plateau, seconde campagne, c2x-gauche`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B1_DEBUTANT | 47.89 %, descriptif | 394 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B3_ATTENTIF | 57.08 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_CHOIX | 70.49 %, descriptif | 197 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_EVEIL_SEC | 60.26 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_EVEIL | 69.16 %, descriptif | 197 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_SOMMEIL_SEC | 63.41 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_SOMMEIL | 69.24 %, descriptif | 197 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R_EVEIL | 57.10 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R_JETONS | 53.77 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R_REVES | 60.65 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | T_EVEIL | 56.08 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | T_SOMMEIL | 61.37 %, descriptif | 591 parties |

## tir-c2x-droite

1 janv. 2027 · historique · commit `a5c0edd` · `labo.py marche2-candidat --volet v1a-socle --plans naturel --profils-graines B7_CHOIX:1,B7_EVEIL:1,B7_SOMMEIL:1,B1_DEBUTANT:2,B3_ATTENTIF:3,T_EVEIL:3,T_SOMMEIL:3,R_EVEIL:3,R_REVES:3,R_JETONS:3,B7_EVEIL_SEC:3,B7_SOMMEIL_SEC:3 --config-json {"tenir_coute_que_coute":false,"coups_d_eclat":false,"harpie_une_proie":true,"piege_sur_demande":true,"protection_gardien":true,"jeton_special":true,"pions_oubli":[0,0,0,1,2,2],"mini_plateau":true,"zone_a":[4,4,4,4],"zone_b":[5,5,5,5],"zone_eveil":[2,2,2,2],"zone_sommeil":[5,5,5,5]} --question Mini-plateau, seconde campagne, c2x-droite`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B1_DEBUTANT | 47.89 %, descriptif | 394 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B3_ATTENTIF | 57.18 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_CHOIX | 71.62 %, descriptif | 197 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_EVEIL_SEC | 62.52 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_EVEIL | 70.05 %, descriptif | 197 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_SOMMEIL_SEC | 66.26 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_SOMMEIL | 72.25 %, descriptif | 197 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R_EVEIL | 60.34 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R_JETONS | 53.77 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R_REVES | 65.92 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | T_EVEIL | 59.40 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | T_SOMMEIL | 66.56 %, descriptif | 591 parties |

## tir-c2x-deuxp

1 janv. 2027 · historique · commit `96be497` · `labo.py marche2-candidat --volet v1a-socle --plans naturel --profils-graines B7_CHOIX:1,B7_EVEIL:1,B7_SOMMEIL:1,B1_DEBUTANT:2,B3_ATTENTIF:3,T_EVEIL:3,T_SOMMEIL:3,R_EVEIL:3,R_REVES:3,R_JETONS:3,B7_EVEIL_SEC:3,B7_SOMMEIL_SEC:3 --config-json {"tenir_coute_que_coute":false,"coups_d_eclat":false,"harpie_une_proie":true,"piege_sur_demande":true,"protection_gardien":true,"jeton_special":true,"pions_oubli":[1,1,1,1,1,0],"mini_plateau":true,"zone_a":[4,4,4,4],"zone_b":[5,5,5,5],"zone_eveil":[2,2,2,2],"zone_sommeil":[5,5,5,5],"oubli_deux_peuples":true} --question Mini-plateau, seconde campagne, c2x-deuxp`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B1_DEBUTANT | 47.89 %, descriptif | 394 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B3_ATTENTIF | 57.75 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_CHOIX | 73.10 %, descriptif | 197 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_EVEIL_SEC | 63.31 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_EVEIL | 71.02 %, descriptif | 197 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_SOMMEIL_SEC | 66.48 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_SOMMEIL | 72.80 %, descriptif | 197 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R_EVEIL | 60.75 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R_JETONS | 53.77 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R_REVES | 64.82 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | T_EVEIL | 59.94 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | T_SOMMEIL | 66.15 %, descriptif | 591 parties |

## tir-c2v-z9

1 janv. 2027 · historique · commit `df893fa` · `labo.py marche2-candidat --volet v1a-socle --plans naturel --profils-graines B7_CHOIX:1,B7_EVEIL:1,B7_SOMMEIL:1,B1_DEBUTANT:2,B3_ATTENTIF:3,T_EVEIL:3,T_SOMMEIL:3,R_EVEIL:3,R_REVES:3,R_JETONS:3,B7_EVEIL_SEC:3,B7_SOMMEIL_SEC:3 --config-json {"tenir_coute_que_coute":false,"coups_d_eclat":false,"harpie_une_proie":true,"piege_sur_demande":true,"protection_gardien":true,"jeton_special":true,"pions_oubli":[1,1,1,1,1,0],"mini_plateau":true,"zone_a":[4,4,4,4],"zone_b":[5,5,5,5],"zone_eveil":[2,2,2,2],"zone_sommeil":[4,4,5,5]} --question Mini-plateau, seconde campagne, c2v-z9`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B1_DEBUTANT | 47.89 %, descriptif | 394 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B3_ATTENTIF | 57.75 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_CHOIX | 74.47 %, descriptif | 197 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_EVEIL_SEC | 63.55 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_EVEIL | 72.72 %, descriptif | 197 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_SOMMEIL_SEC | 67.12 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_SOMMEIL | 73.88 %, descriptif | 197 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R_EVEIL | 60.64 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R_JETONS | 53.77 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R_REVES | 65.46 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | T_EVEIL | 59.92 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | T_SOMMEIL | 66.28 %, descriptif | 591 parties |

## tir-c2v-z8

1 janv. 2027 · historique · commit `b31cc9e` · `labo.py marche2-candidat --volet v1a-socle --plans naturel --profils-graines B7_CHOIX:1,B7_EVEIL:1,B7_SOMMEIL:1,B1_DEBUTANT:2,B3_ATTENTIF:3,T_EVEIL:3,T_SOMMEIL:3,R_EVEIL:3,R_REVES:3,R_JETONS:3,B7_EVEIL_SEC:3,B7_SOMMEIL_SEC:3 --config-json {"tenir_coute_que_coute":false,"coups_d_eclat":false,"harpie_une_proie":true,"piege_sur_demande":true,"protection_gardien":true,"jeton_special":true,"pions_oubli":[1,1,1,1,1,0],"mini_plateau":true,"zone_a":[3,4,4,5],"zone_b":[5,5,5,5],"zone_eveil":[2,2,2,2],"zone_sommeil":[5,5,5,5]} --question Mini-plateau, seconde campagne, c2v-z8`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B1_DEBUTANT | 47.89 %, descriptif | 394 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B3_ATTENTIF | 57.74 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_CHOIX | 75.37 %, descriptif | 197 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_EVEIL_SEC | 64.03 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_EVEIL | 73.81 %, descriptif | 197 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_SOMMEIL_SEC | 67.28 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_SOMMEIL | 74.38 %, descriptif | 197 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R_EVEIL | 61.27 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R_JETONS | 54.06 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R_REVES | 65.56 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | T_EVEIL | 59.90 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | T_SOMMEIL | 66.43 %, descriptif | 591 parties |

## tir-c2v-z7

1 janv. 2027 · historique · commit `22d2ff7` · `labo.py marche2-candidat --volet v1a-socle --plans naturel --profils-graines B7_CHOIX:1,B7_EVEIL:1,B7_SOMMEIL:1,B1_DEBUTANT:2,B3_ATTENTIF:3,T_EVEIL:3,T_SOMMEIL:3,R_EVEIL:3,R_REVES:3,R_JETONS:3,B7_EVEIL_SEC:3,B7_SOMMEIL_SEC:3 --config-json {"tenir_coute_que_coute":false,"coups_d_eclat":false,"harpie_une_proie":true,"piege_sur_demande":true,"protection_gardien":true,"jeton_special":true,"pions_oubli":[1,1,1,1,1,0],"mini_plateau":true,"zone_a":[4,4,4,4],"zone_b":[5,5,5,5],"zone_eveil":[3,3,3,3],"zone_sommeil":[5,5,5,5]} --question Mini-plateau, seconde campagne, c2v-z7`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B1_DEBUTANT | 47.89 %, descriptif | 394 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B3_ATTENTIF | 57.64 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_CHOIX | 74.02 %, descriptif | 197 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_EVEIL_SEC | 63.16 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_EVEIL | 71.85 %, descriptif | 197 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_SOMMEIL_SEC | 66.99 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_SOMMEIL | 73.84 %, descriptif | 197 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R_EVEIL | 60.05 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R_JETONS | 52.97 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R_REVES | 65.16 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | T_EVEIL | 59.50 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | T_SOMMEIL | 66.15 %, descriptif | 591 parties |

## tir-c2v-z6

1 janv. 2027 · historique · commit `ea4805a` · `labo.py marche2-candidat --volet v1a-socle --plans naturel --profils-graines B7_CHOIX:1,B7_EVEIL:1,B7_SOMMEIL:1,B1_DEBUTANT:2,B3_ATTENTIF:3,T_EVEIL:3,T_SOMMEIL:3,R_EVEIL:3,R_REVES:3,R_JETONS:3,B7_EVEIL_SEC:3,B7_SOMMEIL_SEC:3 --config-json {"tenir_coute_que_coute":false,"coups_d_eclat":false,"harpie_une_proie":true,"piege_sur_demande":true,"protection_gardien":true,"jeton_special":true,"pions_oubli":[1,1,1,1,1,0],"mini_plateau":true,"zone_a":[4,4,4,4],"zone_b":[5,5,5,5],"zone_eveil":[2,2,2,2],"zone_sommeil":[4,4,4,4]} --question Mini-plateau, seconde campagne, c2v-z6`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B1_DEBUTANT | 47.89 %, descriptif | 394 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B3_ATTENTIF | 57.75 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_CHOIX | 74.46 %, descriptif | 197 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_EVEIL_SEC | 63.59 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_EVEIL | 72.47 %, descriptif | 197 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_SOMMEIL_SEC | 67.52 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_SOMMEIL | 74.55 %, descriptif | 197 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R_EVEIL | 60.72 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R_JETONS | 53.77 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R_REVES | 65.80 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | T_EVEIL | 60.06 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | T_SOMMEIL | 66.59 %, descriptif | 591 parties |

## tir-c2v-z5

1 janv. 2027 · historique · commit `383ae19` · `labo.py marche2-candidat --volet v1a-socle --plans naturel --profils-graines B7_CHOIX:1,B7_EVEIL:1,B7_SOMMEIL:1,B1_DEBUTANT:2,B3_ATTENTIF:3,T_EVEIL:3,T_SOMMEIL:3,R_EVEIL:3,R_REVES:3,R_JETONS:3,B7_EVEIL_SEC:3,B7_SOMMEIL_SEC:3 --config-json {"tenir_coute_que_coute":false,"coups_d_eclat":false,"harpie_une_proie":true,"piege_sur_demande":true,"protection_gardien":true,"jeton_special":true,"pions_oubli":[1,1,1,1,1,0],"mini_plateau":true,"zone_a":[3,4,5,6],"zone_b":[5,5,5,5],"zone_eveil":[3,3,3,3],"zone_sommeil":[6,6,6,6]} --question Mini-plateau, seconde campagne, c2v-z5`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B1_DEBUTANT | 47.89 %, descriptif | 394 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B3_ATTENTIF | 57.65 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_CHOIX | 73.78 %, descriptif | 197 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_EVEIL_SEC | 63.87 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_EVEIL | 72.53 %, descriptif | 197 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_SOMMEIL_SEC | 66.86 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_SOMMEIL | 73.76 %, descriptif | 197 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R_EVEIL | 60.54 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R_JETONS | 53.66 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R_REVES | 64.87 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | T_EVEIL | 59.60 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | T_SOMMEIL | 65.95 %, descriptif | 591 parties |

## tir-c2v-z4

1 janv. 2027 · historique · commit `0ef28ef` · `labo.py marche2-candidat --volet v1a-socle --plans naturel --profils-graines B7_CHOIX:1,B7_EVEIL:1,B7_SOMMEIL:1,B1_DEBUTANT:2,B3_ATTENTIF:3,T_EVEIL:3,T_SOMMEIL:3,R_EVEIL:3,R_REVES:3,R_JETONS:3,B7_EVEIL_SEC:3,B7_SOMMEIL_SEC:3 --config-json {"tenir_coute_que_coute":false,"coups_d_eclat":false,"harpie_une_proie":true,"piege_sur_demande":true,"protection_gardien":true,"jeton_special":true,"pions_oubli":[1,1,1,1,1,0],"mini_plateau":true,"zone_a":[4,4,5,5],"zone_b":[5,5,5,5],"zone_eveil":[2,2,3,3],"zone_sommeil":[4,5,6,6]} --question Mini-plateau, seconde campagne, c2v-z4`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B1_DEBUTANT | 47.89 %, descriptif | 394 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B3_ATTENTIF | 57.78 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_CHOIX | 74.11 %, descriptif | 197 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_EVEIL_SEC | 63.81 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_EVEIL | 72.32 %, descriptif | 197 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_SOMMEIL_SEC | 66.88 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_SOMMEIL | 74.41 %, descriptif | 197 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R_EVEIL | 60.78 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R_JETONS | 53.91 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R_REVES | 64.87 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | T_EVEIL | 59.72 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | T_SOMMEIL | 66.03 %, descriptif | 591 parties |

## tir-c2v-z3

1 janv. 2027 · historique · commit `c990855` · `labo.py marche2-candidat --volet v1a-socle --plans naturel --profils-graines B7_CHOIX:1,B7_EVEIL:1,B7_SOMMEIL:1,B1_DEBUTANT:2,B3_ATTENTIF:3,T_EVEIL:3,T_SOMMEIL:3,R_EVEIL:3,R_REVES:3,R_JETONS:3,B7_EVEIL_SEC:3,B7_SOMMEIL_SEC:3 --config-json {"tenir_coute_que_coute":false,"coups_d_eclat":false,"harpie_une_proie":true,"piege_sur_demande":true,"protection_gardien":true,"jeton_special":true,"pions_oubli":[1,1,1,1,1,0],"mini_plateau":true,"zone_a":[4,4,4,5],"zone_b":[5,5,5,5],"zone_eveil":[2,2,2,3],"zone_sommeil":[4,5,5,6]} --question Mini-plateau, seconde campagne, c2v-z3`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B1_DEBUTANT | 47.89 %, descriptif | 394 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B3_ATTENTIF | 57.75 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_CHOIX | 74.55 %, descriptif | 197 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_EVEIL_SEC | 63.68 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_EVEIL | 72.94 %, descriptif | 197 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_SOMMEIL_SEC | 66.97 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_SOMMEIL | 74.08 %, descriptif | 197 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R_EVEIL | 60.78 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R_JETONS | 53.87 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R_REVES | 65.10 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | T_EVEIL | 59.80 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | T_SOMMEIL | 66.19 %, descriptif | 591 parties |

## tir-c2v-z2

1 janv. 2027 · historique · commit `42d0f97` · `labo.py marche2-candidat --volet v1a-socle --plans naturel --profils-graines B7_CHOIX:1,B7_EVEIL:1,B7_SOMMEIL:1,B1_DEBUTANT:2,B3_ATTENTIF:3,T_EVEIL:3,T_SOMMEIL:3,R_EVEIL:3,R_REVES:3,R_JETONS:3,B7_EVEIL_SEC:3,B7_SOMMEIL_SEC:3 --config-json {"tenir_coute_que_coute":false,"coups_d_eclat":false,"harpie_une_proie":true,"piege_sur_demande":true,"protection_gardien":true,"jeton_special":true,"pions_oubli":[1,1,1,1,1,0],"mini_plateau":true,"zone_a":[4,4,4,4],"zone_b":[5,5,5,5],"zone_eveil":[2,2,2,2],"zone_sommeil":[4,5,5,5]} --question Mini-plateau, seconde campagne, c2v-z2`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B1_DEBUTANT | 47.89 %, descriptif | 394 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B3_ATTENTIF | 57.75 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_CHOIX | 74.67 %, descriptif | 197 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_EVEIL_SEC | 63.55 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_EVEIL | 72.10 %, descriptif | 197 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_SOMMEIL_SEC | 67.06 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_SOMMEIL | 73.98 %, descriptif | 197 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R_EVEIL | 60.64 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R_JETONS | 53.77 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R_REVES | 65.27 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | T_EVEIL | 59.88 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | T_SOMMEIL | 66.24 %, descriptif | 591 parties |

## tir-c2v-z10

1 janv. 2027 · historique · commit `8cb6e1d` · `labo.py marche2-candidat --volet v1a-socle --plans naturel --profils-graines B7_CHOIX:1,B7_EVEIL:1,B7_SOMMEIL:1,B1_DEBUTANT:2,B3_ATTENTIF:3,T_EVEIL:3,T_SOMMEIL:3,R_EVEIL:3,R_REVES:3,R_JETONS:3,B7_EVEIL_SEC:3,B7_SOMMEIL_SEC:3 --config-json {"tenir_coute_que_coute":false,"coups_d_eclat":false,"harpie_une_proie":true,"piege_sur_demande":true,"protection_gardien":true,"jeton_special":true,"pions_oubli":[1,1,1,1,1,0],"mini_plateau":true,"zone_a":[4,4,4,5],"zone_b":[5,5,5,5],"zone_eveil":[2,2,2,3],"zone_sommeil":[4,4,5,6]} --question Mini-plateau, seconde campagne, c2v-z10`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B1_DEBUTANT | 47.89 %, descriptif | 394 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B3_ATTENTIF | 57.75 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_CHOIX | 74.35 %, descriptif | 197 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_EVEIL_SEC | 63.68 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_EVEIL | 73.56 %, descriptif | 197 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_SOMMEIL_SEC | 67.03 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_SOMMEIL | 73.97 %, descriptif | 197 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R_EVEIL | 60.78 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R_JETONS | 53.87 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R_REVES | 65.29 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | T_EVEIL | 59.84 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | T_SOMMEIL | 66.23 %, descriptif | 591 parties |

## tir-c2v-z1

1 janv. 2027 · historique · commit `05127f8` · `labo.py marche2-candidat --volet v1a-socle --plans naturel --profils-graines B7_CHOIX:1,B7_EVEIL:1,B7_SOMMEIL:1,B1_DEBUTANT:2,B3_ATTENTIF:3,T_EVEIL:3,T_SOMMEIL:3,R_EVEIL:3,R_REVES:3,R_JETONS:3,B7_EVEIL_SEC:3,B7_SOMMEIL_SEC:3 --config-json {"tenir_coute_que_coute":false,"coups_d_eclat":false,"harpie_une_proie":true,"piege_sur_demande":true,"protection_gardien":true,"jeton_special":true,"pions_oubli":[1,1,1,1,1,0],"mini_plateau":true,"zone_a":[4,4,4,4],"zone_b":[5,5,5,5],"zone_eveil":[2,2,2,2],"zone_sommeil":[5,5,5,5]} --question Mini-plateau, seconde campagne, c2v-z1`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B1_DEBUTANT | 47.89 %, descriptif | 394 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B3_ATTENTIF | 57.75 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_CHOIX | 74.42 %, descriptif | 197 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_EVEIL_SEC | 63.53 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_EVEIL | 72.15 %, descriptif | 197 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_SOMMEIL_SEC | 66.99 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_SOMMEIL | 73.72 %, descriptif | 197 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R_EVEIL | 60.62 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R_JETONS | 53.77 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R_REVES | 65.16 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | T_EVEIL | 59.83 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | T_SOMMEIL | 66.21 %, descriptif | 591 parties |

## tir-c2v-base

1 janv. 2027 · historique · commit `cf50f8d` · `labo.py marche2-candidat --volet v1a-socle --plans naturel --profils-graines B7_CHOIX:1,B7_EVEIL:1,B7_SOMMEIL:1,B1_DEBUTANT:2,B3_ATTENTIF:3,T_EVEIL:3,T_SOMMEIL:3,R_EVEIL:3,R_REVES:3,R_JETONS:3,B7_EVEIL_SEC:3,B7_SOMMEIL_SEC:3 --config-json {"tenir_coute_que_coute":false,"coups_d_eclat":false,"harpie_une_proie":true,"piege_sur_demande":true,"protection_gardien":true,"jeton_special":true,"pions_oubli":[1,1,1,1,1,0],"mini_plateau":true} --question Mini-plateau, seconde campagne, c2v-base`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B1_DEBUTANT | 47.89 %, descriptif | 394 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B3_ATTENTIF | 57.83 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_CHOIX | 74.83 %, descriptif | 197 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_EVEIL_SEC | 65.20 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_EVEIL | 73.49 %, descriptif | 197 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_SOMMEIL_SEC | 67.65 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_SOMMEIL | 75.08 %, descriptif | 197 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R_EVEIL | 62.56 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R_JETONS | 55.16 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R_REVES | 66.71 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | T_EVEIL | 60.41 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | T_SOMMEIL | 66.76 %, descriptif | 591 parties |

## tir-c2v-b6

1 janv. 2027 · historique · commit `981bca9` · `labo.py marche2-candidat --volet v1a-socle --plans naturel --profils-graines B7_CHOIX:1,B7_EVEIL:1,B7_SOMMEIL:1,B1_DEBUTANT:2,B3_ATTENTIF:3,T_EVEIL:3,T_SOMMEIL:3,R_EVEIL:3,R_REVES:3,R_JETONS:3,B7_EVEIL_SEC:3,B7_SOMMEIL_SEC:3 --config-json {"tenir_coute_que_coute":false,"coups_d_eclat":false,"harpie_une_proie":true,"piege_sur_demande":true,"protection_gardien":true,"jeton_special":true,"pions_oubli":[1,1,1,1,1,0],"mini_plateau":true,"zone_a":[5,5,5,5],"zone_b":[6,6,6,6],"zone_eveil":[2,2,2,2],"zone_sommeil":[5,5,5,5]} --question Mini-plateau, seconde campagne, c2v-b6`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B1_DEBUTANT | 47.89 %, descriptif | 394 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B3_ATTENTIF | 57.61 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_CHOIX | 73.70 %, descriptif | 197 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_EVEIL_SEC | 63.01 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_EVEIL | 71.40 %, descriptif | 197 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_SOMMEIL_SEC | 66.75 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_SOMMEIL | 73.92 %, descriptif | 197 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R_EVEIL | 60.15 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R_JETONS | 53.13 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R_REVES | 64.66 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | T_EVEIL | 59.48 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | T_SOMMEIL | 65.87 %, descriptif | 591 parties |

## tir-c2t6-z1

1 janv. 2027 · historique · commit `e87fad4` · `labo.py marche2-candidat --volet v1a-socle --plans naturel --profils-graines B7_CHOIX:5,B7_EVEIL:3,B7_SOMMEIL:3,B3_ATTENTIF:7,T_EVEIL:7,T_SOMMEIL:7,R_EVEIL:7,R_REVES:7,R_JETONS:7 --config-json {"tenir_coute_que_coute":false,"coups_d_eclat":false,"harpie_une_proie":true,"piege_sur_demande":true,"protection_gardien":true,"jeton_special":true,"pions_oubli":[1,1,1,1,1,0],"mini_plateau":true,"zone_a":[4,4,4,4],"zone_b":[5,5,5,5],"zone_eveil":[2,2,2,2],"zone_sommeil":[5,5,5,5]} --question Mini-plateau, seconde campagne, c2t6-z1 --graine 20270103 --tailles 6`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B3_ATTENTIF | 56.54 %, descriptif | 420 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_CHOIX | 75.32 %, descriptif | 300 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_EVEIL | 72.71 %, descriptif | 180 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_SOMMEIL | 75.15 %, descriptif | 180 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R_EVEIL | 60.04 %, descriptif | 420 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R_JETONS | 52.24 %, descriptif | 420 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R_REVES | 63.84 %, descriptif | 420 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | T_EVEIL | 60.01 %, descriptif | 420 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | T_SOMMEIL | 66.88 %, descriptif | 420 parties |

## tir-c2t6-p4

1 janv. 2027 · historique · commit `0e3506e` · `labo.py marche2-candidat --volet v1a-socle --plans naturel --profils-graines B7_CHOIX:5,B7_EVEIL:3,B7_SOMMEIL:3,B3_ATTENTIF:7,T_EVEIL:7,T_SOMMEIL:7,R_EVEIL:7,R_REVES:7,R_JETONS:7 --config-json {"tenir_coute_que_coute":false,"coups_d_eclat":false,"harpie_une_proie":true,"piege_sur_demande":true,"protection_gardien":true,"jeton_special":true,"pions_oubli":[1,1,1,1,0,0],"mini_plateau":true,"zone_a":[4,4,4,4],"zone_b":[5,5,5,5],"zone_eveil":[2,2,2,2],"zone_sommeil":[4,4,4,4]} --question Mini-plateau, seconde campagne, c2t6-p4 --graine 20270103 --tailles 6`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B3_ATTENTIF | 56.25 %, descriptif | 420 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_CHOIX | 72.84 %, descriptif | 300 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_EVEIL | 70.00 %, descriptif | 180 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_SOMMEIL | 72.53 %, descriptif | 180 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R_EVEIL | 57.81 %, descriptif | 420 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R_JETONS | 52.24 %, descriptif | 420 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R_REVES | 59.46 %, descriptif | 420 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | T_EVEIL | 56.80 %, descriptif | 420 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | T_SOMMEIL | 62.91 %, descriptif | 420 parties |

## tir-c2t5-z1

1 janv. 2027 · historique · commit `2a36fd4` · `labo.py marche2-candidat --volet v1a-socle --plans naturel --profils-graines B7_CHOIX:4,B7_EVEIL:3,B7_SOMMEIL:3,B3_ATTENTIF:6,T_EVEIL:6,T_SOMMEIL:6,R_EVEIL:6,R_REVES:6,R_JETONS:6 --config-json {"tenir_coute_que_coute":false,"coups_d_eclat":false,"harpie_une_proie":true,"piege_sur_demande":true,"protection_gardien":true,"jeton_special":true,"pions_oubli":[1,1,1,1,1,0],"mini_plateau":true,"zone_a":[4,4,4,4],"zone_b":[5,5,5,5],"zone_eveil":[2,2,2,2],"zone_sommeil":[5,5,5,5]} --question Mini-plateau, seconde campagne, c2t5-z1 --graine 20270103 --tailles 5`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B3_ATTENTIF | 57.36 %, descriptif | 432 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_CHOIX | 75.43 %, descriptif | 288 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_EVEIL | 72.07 %, descriptif | 216 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_SOMMEIL | 74.45 %, descriptif | 216 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R_EVEIL | 61.27 %, descriptif | 432 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R_JETONS | 53.26 %, descriptif | 432 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R_REVES | 64.60 %, descriptif | 432 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | T_EVEIL | 60.92 %, descriptif | 432 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | T_SOMMEIL | 67.36 %, descriptif | 432 parties |

## tir-c2t5-p4

1 janv. 2027 · historique · commit `0df677b` · `labo.py marche2-candidat --volet v1a-socle --plans naturel --profils-graines B7_CHOIX:4,B7_EVEIL:3,B7_SOMMEIL:3,B3_ATTENTIF:6,T_EVEIL:6,T_SOMMEIL:6,R_EVEIL:6,R_REVES:6,R_JETONS:6 --config-json {"tenir_coute_que_coute":false,"coups_d_eclat":false,"harpie_une_proie":true,"piege_sur_demande":true,"protection_gardien":true,"jeton_special":true,"pions_oubli":[1,1,1,1,0,0],"mini_plateau":true,"zone_a":[4,4,4,4],"zone_b":[5,5,5,5],"zone_eveil":[2,2,2,2],"zone_sommeil":[4,4,4,4]} --question Mini-plateau, seconde campagne, c2t5-p4 --graine 20270103 --tailles 5`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B3_ATTENTIF | 56.91 %, descriptif | 432 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_CHOIX | 71.98 %, descriptif | 288 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_EVEIL | 69.73 %, descriptif | 216 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_SOMMEIL | 71.67 %, descriptif | 216 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R_EVEIL | 58.37 %, descriptif | 432 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R_JETONS | 53.26 %, descriptif | 432 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R_REVES | 61.22 %, descriptif | 432 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | T_EVEIL | 58.18 %, descriptif | 432 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | T_SOMMEIL | 63.85 %, descriptif | 432 parties |

## tir-c2t4-z1

1 janv. 2027 · historique · commit `c5ceb63` · `labo.py marche2-candidat --volet v1a-socle --plans naturel --profils-graines B7_CHOIX:7,B7_EVEIL:5,B7_SOMMEIL:5,B3_ATTENTIF:9,T_EVEIL:9,T_SOMMEIL:9,R_EVEIL:9,R_REVES:9,R_JETONS:9 --config-json {"tenir_coute_que_coute":false,"coups_d_eclat":false,"harpie_une_proie":true,"piege_sur_demande":true,"protection_gardien":true,"jeton_special":true,"pions_oubli":[1,1,1,1,1,0],"mini_plateau":true,"zone_a":[4,4,4,4],"zone_b":[5,5,5,5],"zone_eveil":[2,2,2,2],"zone_sommeil":[5,5,5,5]} --question Mini-plateau, seconde campagne, c2t4-z1 --graine 20270103 --tailles 4`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B3_ATTENTIF | 58.83 %, descriptif | 405 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_CHOIX | 74.30 %, descriptif | 315 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_EVEIL | 72.08 %, descriptif | 225 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_SOMMEIL | 72.92 %, descriptif | 225 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R_EVEIL | 60.21 %, descriptif | 405 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R_JETONS | 55.44 %, descriptif | 405 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R_REVES | 64.64 %, descriptif | 405 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | T_EVEIL | 59.91 %, descriptif | 405 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | T_SOMMEIL | 66.38 %, descriptif | 405 parties |

## tir-c2t4-p4

1 janv. 2027 · historique · commit `4dd8aca` · `labo.py marche2-candidat --volet v1a-socle --plans naturel --profils-graines B7_CHOIX:7,B7_EVEIL:5,B7_SOMMEIL:5,B3_ATTENTIF:9,T_EVEIL:9,T_SOMMEIL:9,R_EVEIL:9,R_REVES:9,R_JETONS:9 --config-json {"tenir_coute_que_coute":false,"coups_d_eclat":false,"harpie_une_proie":true,"piege_sur_demande":true,"protection_gardien":true,"jeton_special":true,"pions_oubli":[1,1,1,1,0,0],"mini_plateau":true,"zone_a":[4,4,4,4],"zone_b":[5,5,5,5],"zone_eveil":[2,2,2,2],"zone_sommeil":[4,4,4,4]} --question Mini-plateau, seconde campagne, c2t4-p4 --graine 20270103 --tailles 4`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B3_ATTENTIF | 58.42 %, descriptif | 405 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_CHOIX | 72.03 %, descriptif | 315 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_EVEIL | 70.63 %, descriptif | 225 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_SOMMEIL | 71.44 %, descriptif | 225 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R_EVEIL | 57.69 %, descriptif | 405 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R_JETONS | 55.44 %, descriptif | 405 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R_REVES | 60.34 %, descriptif | 405 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | T_EVEIL | 58.44 %, descriptif | 405 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | T_SOMMEIL | 63.29 %, descriptif | 405 parties |

## tir-c2t3-i

1 janv. 2027 · historique · commit `5ce6148` · `labo.py marche2-candidat --volet v1a-socle --plans naturel --profils-graines B7_CHOIX:15,B7_EVEIL:10,B7_SOMMEIL:10,B3_ATTENTIF:20,T_EVEIL:20,T_SOMMEIL:20,R_EVEIL:20,R_REVES:20,R_JETONS:20 --config-json {"tenir_coute_que_coute":false,"coups_d_eclat":false,"harpie_une_proie":true,"piege_sur_demande":true,"protection_gardien":true,"jeton_special":true,"pions_oubli":[1,1,1,1,0,0],"mini_plateau":true,"zone_a":[3,3,3,3],"zone_b":[5,5,5,5],"zone_eveil":[2,2,2,2],"zone_sommeil":[4,4,4,4]} --question Mini-plateau, seconde campagne, c2t3-i --graine 20270103 --tailles 3`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B3_ATTENTIF | 59.33 %, descriptif | 400 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_CHOIX | 71.03 %, descriptif | 300 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_EVEIL | 68.88 %, descriptif | 200 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_SOMMEIL | 69.97 %, descriptif | 200 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R_EVEIL | 58.25 %, descriptif | 400 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R_JETONS | 54.83 %, descriptif | 400 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R_REVES | 60.07 %, descriptif | 400 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | T_EVEIL | 57.73 %, descriptif | 400 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | T_SOMMEIL | 62.77 %, descriptif | 400 parties |

## tir-c2t3-h

1 janv. 2027 · historique · commit `919a7c5` · `labo.py marche2-candidat --volet v1a-socle --plans naturel --profils-graines B7_CHOIX:15,B7_EVEIL:10,B7_SOMMEIL:10,B3_ATTENTIF:20,T_EVEIL:20,T_SOMMEIL:20,R_EVEIL:20,R_REVES:20,R_JETONS:20 --config-json {"tenir_coute_que_coute":false,"coups_d_eclat":false,"harpie_une_proie":true,"piege_sur_demande":true,"protection_gardien":true,"jeton_special":true,"pions_oubli":[1,1,1,1,1,0],"mini_plateau":true,"zone_a":[3,3,3,3],"zone_b":[5,5,5,5],"zone_eveil":[2,2,2,2],"zone_sommeil":[5,5,5,5]} --question Mini-plateau, seconde campagne, c2t3-h --graine 20270103 --tailles 3`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B3_ATTENTIF | 59.97 %, descriptif | 400 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_CHOIX | 72.23 %, descriptif | 300 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_EVEIL | 69.18 %, descriptif | 200 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_SOMMEIL | 72.23 %, descriptif | 200 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R_EVEIL | 60.36 %, descriptif | 400 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R_JETONS | 54.83 %, descriptif | 400 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R_REVES | 63.08 %, descriptif | 400 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | T_EVEIL | 59.33 %, descriptif | 400 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | T_SOMMEIL | 64.93 %, descriptif | 400 parties |

## tir-c2t3-g

1 janv. 2027 · historique · commit `c11b397` · `labo.py marche2-candidat --volet v1a-socle --plans naturel --profils-graines B7_CHOIX:15,B7_EVEIL:10,B7_SOMMEIL:10,B3_ATTENTIF:20,T_EVEIL:20,T_SOMMEIL:20,R_EVEIL:20,R_REVES:20,R_JETONS:20 --config-json {"tenir_coute_que_coute":false,"coups_d_eclat":false,"harpie_une_proie":true,"piege_sur_demande":true,"protection_gardien":true,"jeton_special":true,"pions_oubli":[1,1,1,1,0,0],"mini_plateau":true,"zone_a":[4,4,4,4],"zone_b":[5,5,5,5],"zone_eveil":[3,3,3,3],"zone_sommeil":[4,4,4,4]} --question Mini-plateau, seconde campagne, c2t3-g --graine 20270103 --tailles 3`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B3_ATTENTIF | 59.05 %, descriptif | 400 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_CHOIX | 71.16 %, descriptif | 300 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_EVEIL | 65.68 %, descriptif | 200 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_SOMMEIL | 69.62 %, descriptif | 200 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R_EVEIL | 58.03 %, descriptif | 400 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R_JETONS | 54.52 %, descriptif | 400 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R_REVES | 60.33 %, descriptif | 400 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | T_EVEIL | 57.29 %, descriptif | 400 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | T_SOMMEIL | 62.70 %, descriptif | 400 parties |

## tir-c2t3-f

1 janv. 2027 · historique · commit `d4f2e19` · `labo.py marche2-candidat --volet v1a-socle --plans naturel --profils-graines B7_CHOIX:15,B7_EVEIL:10,B7_SOMMEIL:10,B3_ATTENTIF:20,T_EVEIL:20,T_SOMMEIL:20,R_EVEIL:20,R_REVES:20,R_JETONS:20 --config-json {"tenir_coute_que_coute":false,"coups_d_eclat":false,"harpie_une_proie":true,"piege_sur_demande":true,"protection_gardien":true,"jeton_special":true,"pions_oubli":[1,1,1,1,0,0],"mini_plateau":true,"zone_a":[4,4,4,4],"zone_b":[5,5,5,5],"zone_eveil":[2,2,2,2],"zone_sommeil":[4,4,4,4]} --question Mini-plateau, seconde campagne, c2t3-f --graine 20270103 --tailles 3`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B3_ATTENTIF | 59.49 %, descriptif | 400 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_CHOIX | 70.40 %, descriptif | 300 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_EVEIL | 68.56 %, descriptif | 200 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_SOMMEIL | 69.56 %, descriptif | 200 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R_EVEIL | 59.19 %, descriptif | 400 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R_JETONS | 55.79 %, descriptif | 400 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R_REVES | 60.33 %, descriptif | 400 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | T_EVEIL | 58.32 %, descriptif | 400 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | T_SOMMEIL | 62.82 %, descriptif | 400 parties |

## tir-c2t3-e

1 janv. 2027 · historique · commit `d9bef3f` · `labo.py marche2-candidat --volet v1a-socle --plans naturel --profils-graines B7_CHOIX:15,B7_EVEIL:10,B7_SOMMEIL:10,B3_ATTENTIF:20,T_EVEIL:20,T_SOMMEIL:20,R_EVEIL:20,R_REVES:20,R_JETONS:20 --config-json {"tenir_coute_que_coute":false,"coups_d_eclat":false,"harpie_une_proie":true,"piege_sur_demande":true,"protection_gardien":true,"jeton_special":true,"pions_oubli":[1,1,1,1,1,0],"mini_plateau":true,"zone_a":[3,3,3,3],"zone_b":[5,5,5,5],"zone_eveil":[2,2,2,2],"zone_sommeil":[4,4,4,4]} --question Mini-plateau, seconde campagne, c2t3-e --graine 20270103 --tailles 3`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B3_ATTENTIF | 59.98 %, descriptif | 400 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_CHOIX | 73.50 %, descriptif | 300 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_EVEIL | 69.64 %, descriptif | 200 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_SOMMEIL | 72.82 %, descriptif | 200 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R_EVEIL | 60.56 %, descriptif | 400 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R_JETONS | 54.83 %, descriptif | 400 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R_REVES | 63.36 %, descriptif | 400 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | T_EVEIL | 59.39 %, descriptif | 400 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | T_SOMMEIL | 65.25 %, descriptif | 400 parties |

## tir-c2t3-d

1 janv. 2027 · historique · commit `c063940` · `labo.py marche2-candidat --volet v1a-socle --plans naturel --profils-graines B7_CHOIX:15,B7_EVEIL:10,B7_SOMMEIL:10,B3_ATTENTIF:20,T_EVEIL:20,T_SOMMEIL:20,R_EVEIL:20,R_REVES:20,R_JETONS:20 --config-json {"tenir_coute_que_coute":false,"coups_d_eclat":false,"harpie_une_proie":true,"piege_sur_demande":true,"protection_gardien":true,"jeton_special":true,"pions_oubli":[1,1,1,1,1,0],"mini_plateau":true,"zone_a":[4,4,4,4],"zone_b":[5,5,5,5],"zone_eveil":[3,3,3,3],"zone_sommeil":[5,5,5,5]} --question Mini-plateau, seconde campagne, c2t3-d --graine 20270103 --tailles 3`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B3_ATTENTIF | 59.70 %, descriptif | 400 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_CHOIX | 72.56 %, descriptif | 300 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_EVEIL | 67.88 %, descriptif | 200 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_SOMMEIL | 71.86 %, descriptif | 200 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R_EVEIL | 60.08 %, descriptif | 400 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R_JETONS | 54.52 %, descriptif | 400 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R_REVES | 63.28 %, descriptif | 400 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | T_EVEIL | 58.71 %, descriptif | 400 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | T_SOMMEIL | 64.93 %, descriptif | 400 parties |

## tir-c2t3-c

1 janv. 2027 · historique · commit `2fcbb06` · `labo.py marche2-candidat --volet v1a-socle --plans naturel --profils-graines B7_CHOIX:15,B7_EVEIL:10,B7_SOMMEIL:10,B3_ATTENTIF:20,T_EVEIL:20,T_SOMMEIL:20,R_EVEIL:20,R_REVES:20,R_JETONS:20 --config-json {"tenir_coute_que_coute":false,"coups_d_eclat":false,"harpie_une_proie":true,"piege_sur_demande":true,"protection_gardien":true,"jeton_special":true,"pions_oubli":[1,1,1,1,1,0],"mini_plateau":true,"zone_a":[4,4,4,4],"zone_b":[5,5,5,5],"zone_eveil":[3,3,3,3],"zone_sommeil":[4,4,4,4]} --question Mini-plateau, seconde campagne, c2t3-c --graine 20270103 --tailles 3`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B3_ATTENTIF | 59.72 %, descriptif | 400 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_CHOIX | 73.47 %, descriptif | 300 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_EVEIL | 67.68 %, descriptif | 200 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_SOMMEIL | 72.85 %, descriptif | 200 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R_EVEIL | 60.37 %, descriptif | 400 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R_JETONS | 54.52 %, descriptif | 400 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R_REVES | 63.90 %, descriptif | 400 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | T_EVEIL | 58.84 %, descriptif | 400 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | T_SOMMEIL | 65.26 %, descriptif | 400 parties |

## tir-c2t3-b

1 janv. 2027 · historique · commit `2c83a77` · `labo.py marche2-candidat --volet v1a-socle --plans naturel --profils-graines B7_CHOIX:15,B7_EVEIL:10,B7_SOMMEIL:10,B3_ATTENTIF:20,T_EVEIL:20,T_SOMMEIL:20,R_EVEIL:20,R_REVES:20,R_JETONS:20 --config-json {"tenir_coute_que_coute":false,"coups_d_eclat":false,"harpie_une_proie":true,"piege_sur_demande":true,"protection_gardien":true,"jeton_special":true,"pions_oubli":[1,1,1,1,1,0],"mini_plateau":true,"zone_a":[4,4,4,4],"zone_b":[5,5,5,5],"zone_eveil":[2,2,2,2],"zone_sommeil":[4,4,4,4]} --question Mini-plateau, seconde campagne, c2t3-b --graine 20270103 --tailles 3`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B3_ATTENTIF | 60.16 %, descriptif | 400 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_CHOIX | 73.48 %, descriptif | 300 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_EVEIL | 70.06 %, descriptif | 200 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_SOMMEIL | 73.21 %, descriptif | 200 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R_EVEIL | 61.64 %, descriptif | 400 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R_JETONS | 55.79 %, descriptif | 400 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R_REVES | 63.90 %, descriptif | 400 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | T_EVEIL | 59.79 %, descriptif | 400 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | T_SOMMEIL | 65.37 %, descriptif | 400 parties |

## tir-c2t3-a

1 janv. 2027 · historique · commit `6f8e0bc` · `labo.py marche2-candidat --volet v1a-socle --plans naturel --profils-graines B7_CHOIX:15,B7_EVEIL:10,B7_SOMMEIL:10,B3_ATTENTIF:20,T_EVEIL:20,T_SOMMEIL:20,R_EVEIL:20,R_REVES:20,R_JETONS:20 --config-json {"tenir_coute_que_coute":false,"coups_d_eclat":false,"harpie_une_proie":true,"piege_sur_demande":true,"protection_gardien":true,"jeton_special":true,"pions_oubli":[1,1,1,1,1,0],"mini_plateau":true,"zone_a":[4,4,4,4],"zone_b":[5,5,5,5],"zone_eveil":[2,2,2,2],"zone_sommeil":[5,5,5,5]} --question Mini-plateau, seconde campagne, c2t3-a --graine 20270103 --tailles 3`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B3_ATTENTIF | 60.14 %, descriptif | 400 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_CHOIX | 72.53 %, descriptif | 300 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_EVEIL | 69.53 %, descriptif | 200 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_SOMMEIL | 72.11 %, descriptif | 200 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R_EVEIL | 61.41 %, descriptif | 400 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R_JETONS | 55.79 %, descriptif | 400 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R_REVES | 63.28 %, descriptif | 400 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | T_EVEIL | 59.73 %, descriptif | 400 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | T_SOMMEIL | 65.06 %, descriptif | 400 parties |

## tir-c2f-unique

1 janv. 2027 · historique · commit `4b993ca` · `labo.py marche2-candidat --volet films-zones --plans naturel --profils-graines B7_CHOIX:1,B7_EVEIL:1,B7_SOMMEIL:1,B1_DEBUTANT:2,B3_ATTENTIF:3,T_EVEIL:3,T_SOMMEIL:3,R_EVEIL:3,R_REVES:3,R_JETONS:3,B7_EVEIL_SEC:3,B7_SOMMEIL_SEC:3 --config-json {"tenir_coute_que_coute":false,"coups_d_eclat":false,"harpie_une_proie":true,"piege_sur_demande":true,"protection_gardien":true,"jeton_special":true,"pions_oubli":[1,1,1,1,1,0],"mini_plateau":true,"jeton_usage_unique":true} --question Mini-plateau, seconde campagne, c2f-unique`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Résultat versé sans mesure extraite : lire le fichier complet |  | détail non extrait | 5713 parties |

## tir-c2f-trois-gauche

1 janv. 2027 · historique · commit `9845ae7` · `labo.py marche2-candidat --volet films-zones --plans naturel --profils-graines B7_CHOIX:1,B7_EVEIL:1,B7_SOMMEIL:1,B1_DEBUTANT:2,B3_ATTENTIF:3,T_EVEIL:3,T_SOMMEIL:3,R_EVEIL:3,R_REVES:3,R_JETONS:3,B7_EVEIL_SEC:3,B7_SOMMEIL_SEC:3 --config-json {"tenir_coute_que_coute":false,"coups_d_eclat":false,"harpie_une_proie":true,"piege_sur_demande":true,"protection_gardien":true,"jeton_special":true,"pions_oubli":[1,1,1,0,0,0],"mini_plateau":true} --question Mini-plateau, seconde campagne, c2f-trois-gauche`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Résultat versé sans mesure extraite : lire le fichier complet |  | détail non extrait | 5713 parties |

## tir-c2f-pions6

1 janv. 2027 · historique · commit `5b1b978` · `labo.py marche2-candidat --volet films-zones --plans naturel --profils-graines B7_CHOIX:1,B7_EVEIL:1,B7_SOMMEIL:1,B1_DEBUTANT:2,B3_ATTENTIF:3,T_EVEIL:3,T_SOMMEIL:3,R_EVEIL:3,R_REVES:3,R_JETONS:3,B7_EVEIL_SEC:3,B7_SOMMEIL_SEC:3 --config-json {"tenir_coute_que_coute":false,"coups_d_eclat":false,"harpie_une_proie":true,"piege_sur_demande":true,"protection_gardien":true,"jeton_special":true,"pions_oubli":[1,1,1,1,1,1],"mini_plateau":true} --question Mini-plateau, seconde campagne, c2f-pions6`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Résultat versé sans mesure extraite : lire le fichier complet |  | détail non extrait | 5713 parties |

## tir-c2f-pions4

1 janv. 2027 · historique · commit `5c2bde9` · `labo.py marche2-candidat --volet films-zones --plans naturel --profils-graines B7_CHOIX:1,B7_EVEIL:1,B7_SOMMEIL:1,B1_DEBUTANT:2,B3_ATTENTIF:3,T_EVEIL:3,T_SOMMEIL:3,R_EVEIL:3,R_REVES:3,R_JETONS:3,B7_EVEIL_SEC:3,B7_SOMMEIL_SEC:3 --config-json {"tenir_coute_que_coute":false,"coups_d_eclat":false,"harpie_une_proie":true,"piege_sur_demande":true,"protection_gardien":true,"jeton_special":true,"pions_oubli":[1,1,1,1,0,0],"mini_plateau":true} --question Mini-plateau, seconde campagne, c2f-pions4`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Résultat versé sans mesure extraite : lire le fichier complet |  | détail non extrait | 5713 parties |

## tir-c2f-milieu

1 janv. 2027 · historique · commit `191ae19` · `labo.py marche2-candidat --volet films-zones --plans naturel --profils-graines B7_CHOIX:1,B7_EVEIL:1,B7_SOMMEIL:1,B1_DEBUTANT:2,B3_ATTENTIF:3,T_EVEIL:3,T_SOMMEIL:3,R_EVEIL:3,R_REVES:3,R_JETONS:3,B7_EVEIL_SEC:3,B7_SOMMEIL_SEC:3 --config-json {"tenir_coute_que_coute":false,"coups_d_eclat":false,"harpie_une_proie":true,"piege_sur_demande":true,"protection_gardien":true,"jeton_special":true,"pions_oubli":[0,1,2,2,0,0],"mini_plateau":true} --question Mini-plateau, seconde campagne, c2f-milieu`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Résultat versé sans mesure extraite : lire le fichier complet |  | détail non extrait | 5713 parties |

## tir-c2f-menaces

1 janv. 2027 · historique · commit `42b90ea` · `labo.py marche2-candidat --volet films-zones --plans naturel --profils-graines B7_CHOIX:1,B7_EVEIL:1,B7_SOMMEIL:1,B1_DEBUTANT:2,B3_ATTENTIF:3,T_EVEIL:3,T_SOMMEIL:3,R_EVEIL:3,R_REVES:3,R_JETONS:3,B7_EVEIL_SEC:3,B7_SOMMEIL_SEC:3 --config-json {"tenir_coute_que_coute":false,"coups_d_eclat":false,"harpie_une_proie":true,"piege_sur_demande":true,"protection_gardien":true,"jeton_special":true,"pions_oubli":[1,2,0,0,0,2],"mini_plateau":true} --question Mini-plateau, seconde campagne, c2f-menaces`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Résultat versé sans mesure extraite : lire le fichier complet |  | détail non extrait | 5713 parties |

## tir-c2f-jeton1

1 janv. 2027 · historique · commit `5a6ec2f` · `labo.py marche2-candidat --volet films-zones --plans naturel --profils-graines B7_CHOIX:1,B7_EVEIL:1,B7_SOMMEIL:1,B1_DEBUTANT:2,B3_ATTENTIF:3,T_EVEIL:3,T_SOMMEIL:3,R_EVEIL:3,R_REVES:3,R_JETONS:3,B7_EVEIL_SEC:3,B7_SOMMEIL_SEC:3 --config-json {"tenir_coute_que_coute":false,"coups_d_eclat":false,"harpie_une_proie":true,"piege_sur_demande":true,"protection_gardien":true,"jeton_special":true,"pions_oubli":[1,1,1,1,1,0],"mini_plateau":true,"jetons_par_gardien":1} --question Mini-plateau, seconde campagne, c2f-jeton1`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Résultat versé sans mesure extraite : lire le fichier complet |  | détail non extrait | 5713 parties |

## tir-c2f-h2

1 janv. 2027 · historique · commit `443bf99` · `labo.py marche2-candidat --volet films-zones --plans naturel --profils-graines B7_CHOIX:1,B7_EVEIL:1,B7_SOMMEIL:1,B1_DEBUTANT:2,B3_ATTENTIF:3,T_EVEIL:3,T_SOMMEIL:3,R_EVEIL:3,R_REVES:3,R_JETONS:3,B7_EVEIL_SEC:3,B7_SOMMEIL_SEC:3 --config-json {"tenir_coute_que_coute":false,"coups_d_eclat":false,"harpie_une_proie":true,"piege_sur_demande":true,"protection_gardien":true,"jeton_special":true,"pions_oubli":[1,1,1,1,1,0],"mini_plateau":true,"piste_tactiques":"H2_EQUILIBREE_222"} --question Mini-plateau, seconde campagne, c2f-h2`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Résultat versé sans mesure extraite : lire le fichier complet |  | détail non extrait | 5713 parties |

## tir-c2f-h1

1 janv. 2027 · historique · commit `f5ef82c` · `labo.py marche2-candidat --volet films-zones --plans naturel --profils-graines B7_CHOIX:1,B7_EVEIL:1,B7_SOMMEIL:1,B1_DEBUTANT:2,B3_ATTENTIF:3,T_EVEIL:3,T_SOMMEIL:3,R_EVEIL:3,R_REVES:3,R_JETONS:3,B7_EVEIL_SEC:3,B7_SOMMEIL_SEC:3 --config-json {"tenir_coute_que_coute":false,"coups_d_eclat":false,"harpie_une_proie":true,"piege_sur_demande":true,"protection_gardien":true,"jeton_special":true,"pions_oubli":[1,1,1,1,1,0],"mini_plateau":true,"piste_tactiques":"H1_ALTERNEE"} --question Mini-plateau, seconde campagne, c2f-h1`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Résultat versé sans mesure extraite : lire le fichier complet |  | détail non extrait | 5713 parties |

## tir-c2f-gauche

1 janv. 2027 · historique · commit `9b527e6` · `labo.py marche2-candidat --volet films-zones --plans naturel --profils-graines B7_CHOIX:1,B7_EVEIL:1,B7_SOMMEIL:1,B1_DEBUTANT:2,B3_ATTENTIF:3,T_EVEIL:3,T_SOMMEIL:3,R_EVEIL:3,R_REVES:3,R_JETONS:3,B7_EVEIL_SEC:3,B7_SOMMEIL_SEC:3 --config-json {"tenir_coute_que_coute":false,"coups_d_eclat":false,"harpie_une_proie":true,"piege_sur_demande":true,"protection_gardien":true,"jeton_special":true,"pions_oubli":[2,2,1,0,0,0],"mini_plateau":true} --question Mini-plateau, seconde campagne, c2f-gauche`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Résultat versé sans mesure extraite : lire le fichier complet |  | détail non extrait | 5713 parties |

## tir-c2f-droite

1 janv. 2027 · historique · commit `eb74a09` · `labo.py marche2-candidat --volet films-zones --plans naturel --profils-graines B7_CHOIX:1,B7_EVEIL:1,B7_SOMMEIL:1,B1_DEBUTANT:2,B3_ATTENTIF:3,T_EVEIL:3,T_SOMMEIL:3,R_EVEIL:3,R_REVES:3,R_JETONS:3,B7_EVEIL_SEC:3,B7_SOMMEIL_SEC:3 --config-json {"tenir_coute_que_coute":false,"coups_d_eclat":false,"harpie_une_proie":true,"piege_sur_demande":true,"protection_gardien":true,"jeton_special":true,"pions_oubli":[0,0,0,1,2,2],"mini_plateau":true} --question Mini-plateau, seconde campagne, c2f-droite`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Résultat versé sans mesure extraite : lire le fichier complet |  | détail non extrait | 5713 parties |

## tir-c2f-deuxp

1 janv. 2027 · historique · commit `4484aa7` · `labo.py marche2-candidat --volet films-zones --plans naturel --profils-graines B7_CHOIX:1,B7_EVEIL:1,B7_SOMMEIL:1,B1_DEBUTANT:2,B3_ATTENTIF:3,T_EVEIL:3,T_SOMMEIL:3,R_EVEIL:3,R_REVES:3,R_JETONS:3,B7_EVEIL_SEC:3,B7_SOMMEIL_SEC:3 --config-json {"tenir_coute_que_coute":false,"coups_d_eclat":false,"harpie_une_proie":true,"piege_sur_demande":true,"protection_gardien":true,"jeton_special":true,"pions_oubli":[1,1,1,1,1,0],"mini_plateau":true,"oubli_deux_peuples":true} --question Mini-plateau, seconde campagne, c2f-deuxp`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Résultat versé sans mesure extraite : lire le fichier complet |  | détail non extrait | 5713 parties |

## tir-c2f-base

1 janv. 2027 · historique · commit `359e038` · `labo.py marche2-candidat --volet films-zones --plans naturel --profils-graines B7_CHOIX:1,B7_EVEIL:1,B7_SOMMEIL:1,B1_DEBUTANT:2,B3_ATTENTIF:3,T_EVEIL:3,T_SOMMEIL:3,R_EVEIL:3,R_REVES:3,R_JETONS:3,B7_EVEIL_SEC:3,B7_SOMMEIL_SEC:3 --config-json {"tenir_coute_que_coute":false,"coups_d_eclat":false,"harpie_une_proie":true,"piege_sur_demande":true,"protection_gardien":true,"jeton_special":true,"pions_oubli":[1,1,1,1,1,0],"mini_plateau":true} --question Mini-plateau, seconde campagne, c2f-base`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Résultat versé sans mesure extraite : lire le fichier complet |  | détail non extrait | 5713 parties |

## tir-c2d-z1

1 janv. 2027 · historique · commit `3597c92` · `labo.py marche2-candidat --volet v2-difficile --plans naturel --profils-graines B7_CHOIX:1,B7_EVEIL:1,B7_SOMMEIL:1,B1_DEBUTANT:2,B3_ATTENTIF:3,T_EVEIL:3,T_SOMMEIL:3,R_EVEIL:3,R_REVES:3,R_JETONS:3,B7_EVEIL_SEC:3,B7_SOMMEIL_SEC:3 --config-json {"tenir_coute_que_coute":false,"coups_d_eclat":false,"harpie_une_proie":true,"piege_sur_demande":true,"protection_gardien":true,"jeton_special":true,"pions_oubli":[1,1,1,1,1,0],"mini_plateau":true,"zone_a":[4,4,4,4],"zone_b":[5,5,5,5],"zone_eveil":[2,2,2,2],"zone_sommeil":[5,5,5,5]} --question Mini-plateau, seconde campagne, c2d-z1`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Marche 2 (DIFFICILE, naturel) : score moyen pondéré | B1_DEBUTANT | 41.54 %, descriptif | 394 parties |
| Marche 2 (DIFFICILE, naturel) : score moyen pondéré | B3_ATTENTIF | 50.05 %, descriptif | 591 parties |
| Marche 2 (DIFFICILE, naturel) : score moyen pondéré | B7_CHOIX | 67.72 %, descriptif | 197 parties |
| Marche 2 (DIFFICILE, naturel) : score moyen pondéré | B7_EVEIL_SEC | 56.98 %, descriptif | 591 parties |
| Marche 2 (DIFFICILE, naturel) : score moyen pondéré | B7_EVEIL | 65.58 %, descriptif | 197 parties |
| Marche 2 (DIFFICILE, naturel) : score moyen pondéré | B7_SOMMEIL_SEC | 60.42 %, descriptif | 591 parties |
| Marche 2 (DIFFICILE, naturel) : score moyen pondéré | B7_SOMMEIL | 67.62 %, descriptif | 197 parties |
| Marche 2 (DIFFICILE, naturel) : score moyen pondéré | R_EVEIL | 55.38 %, descriptif | 591 parties |
| Marche 2 (DIFFICILE, naturel) : score moyen pondéré | R_JETONS | 49.35 %, descriptif | 591 parties |
| Marche 2 (DIFFICILE, naturel) : score moyen pondéré | R_REVES | 59.74 %, descriptif | 591 parties |
| Marche 2 (DIFFICILE, naturel) : score moyen pondéré | T_EVEIL | 54.29 %, descriptif | 591 parties |
| Marche 2 (DIFFICILE, naturel) : score moyen pondéré | T_SOMMEIL | 61.14 %, descriptif | 591 parties |

## tir-c2d-p4s4

1 janv. 2027 · historique · commit `4003adf` · `labo.py marche2-candidat --volet v2-difficile --plans naturel --profils-graines B7_CHOIX:1,B7_EVEIL:1,B7_SOMMEIL:1,B1_DEBUTANT:2,B3_ATTENTIF:3,T_EVEIL:3,T_SOMMEIL:3,R_EVEIL:3,R_REVES:3,R_JETONS:3,B7_EVEIL_SEC:3,B7_SOMMEIL_SEC:3 --config-json {"tenir_coute_que_coute":false,"coups_d_eclat":false,"harpie_une_proie":true,"piege_sur_demande":true,"protection_gardien":true,"jeton_special":true,"pions_oubli":[1,1,1,1,0,0],"mini_plateau":true,"zone_a":[4,4,4,4],"zone_b":[5,5,5,5],"zone_eveil":[2,2,2,2],"zone_sommeil":[4,4,4,4]} --question Mini-plateau, seconde campagne, c2d-p4s4`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Marche 2 (DIFFICILE, naturel) : score moyen pondéré | B1_DEBUTANT | 41.54 %, descriptif | 394 parties |
| Marche 2 (DIFFICILE, naturel) : score moyen pondéré | B3_ATTENTIF | 49.74 %, descriptif | 591 parties |
| Marche 2 (DIFFICILE, naturel) : score moyen pondéré | B7_CHOIX | 65.23 %, descriptif | 197 parties |
| Marche 2 (DIFFICILE, naturel) : score moyen pondéré | B7_EVEIL_SEC | 54.77 %, descriptif | 591 parties |
| Marche 2 (DIFFICILE, naturel) : score moyen pondéré | B7_EVEIL | 63.51 %, descriptif | 197 parties |
| Marche 2 (DIFFICILE, naturel) : score moyen pondéré | B7_SOMMEIL_SEC | 57.59 %, descriptif | 591 parties |
| Marche 2 (DIFFICILE, naturel) : score moyen pondéré | B7_SOMMEIL | 66.34 %, descriptif | 197 parties |
| Marche 2 (DIFFICILE, naturel) : score moyen pondéré | R_EVEIL | 53.76 %, descriptif | 591 parties |
| Marche 2 (DIFFICILE, naturel) : score moyen pondéré | R_JETONS | 49.35 %, descriptif | 591 parties |
| Marche 2 (DIFFICILE, naturel) : score moyen pondéré | R_REVES | 56.29 %, descriptif | 591 parties |
| Marche 2 (DIFFICILE, naturel) : score moyen pondéré | T_EVEIL | 52.37 %, descriptif | 591 parties |
| Marche 2 (DIFFICILE, naturel) : score moyen pondéré | T_SOMMEIL | 58.08 %, descriptif | 591 parties |

## tir-c2c-z3

1 janv. 2027 · historique · commit `abbde00` · `labo.py marche2-candidat --volet v1a-socle --plans naturel --profils-graines B7_CHOIX:3,B7_EVEIL:2,B7_SOMMEIL:2,B1_DEBUTANT:2,B3_ATTENTIF:3,T_EVEIL:3,T_SOMMEIL:3,R_EVEIL:3,R_REVES:3,R_JETONS:3,B7_EVEIL_SEC:3,B7_SOMMEIL_SEC:3 --config-json {"tenir_coute_que_coute":false,"coups_d_eclat":false,"harpie_une_proie":true,"piege_sur_demande":true,"protection_gardien":true,"jeton_special":true,"pions_oubli":[1,1,1,1,1,0],"mini_plateau":true,"zone_a":[4,4,4,5],"zone_b":[5,5,5,5],"zone_eveil":[2,2,2,3],"zone_sommeil":[4,5,5,6]} --question Mini-plateau, seconde campagne, c2c-z3 --graine 20270102`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B1_DEBUTANT | 47.92 %, descriptif | 394 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B3_ATTENTIF | 57.07 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_CHOIX | 74.49 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_EVEIL_SEC | 63.99 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_EVEIL | 72.27 %, descriptif | 394 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_SOMMEIL_SEC | 67.77 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_SOMMEIL | 74.62 %, descriptif | 394 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R_EVEIL | 61.02 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R_JETONS | 53.16 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R_REVES | 64.77 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | T_EVEIL | 60.19 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | T_SOMMEIL | 66.84 %, descriptif | 591 parties |

## tir-c2c-z2

1 janv. 2027 · historique · commit `8e0a66d` · `labo.py marche2-candidat --volet v1a-socle --plans naturel --profils-graines B7_CHOIX:3,B7_EVEIL:2,B7_SOMMEIL:2,B1_DEBUTANT:2,B3_ATTENTIF:3,T_EVEIL:3,T_SOMMEIL:3,R_EVEIL:3,R_REVES:3,R_JETONS:3,B7_EVEIL_SEC:3,B7_SOMMEIL_SEC:3 --config-json {"tenir_coute_que_coute":false,"coups_d_eclat":false,"harpie_une_proie":true,"piege_sur_demande":true,"protection_gardien":true,"jeton_special":true,"pions_oubli":[1,1,1,1,1,0],"mini_plateau":true,"zone_a":[4,4,4,4],"zone_b":[5,5,5,5],"zone_eveil":[2,2,2,2],"zone_sommeil":[4,5,5,5]} --question Mini-plateau, seconde campagne, c2c-z2 --graine 20270102`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B1_DEBUTANT | 47.92 %, descriptif | 394 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B3_ATTENTIF | 57.07 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_CHOIX | 75.13 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_EVEIL_SEC | 63.86 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_EVEIL | 72.48 %, descriptif | 394 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_SOMMEIL_SEC | 67.90 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_SOMMEIL | 74.88 %, descriptif | 394 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R_EVEIL | 61.12 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R_JETONS | 53.14 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R_REVES | 64.96 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | T_EVEIL | 60.30 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | T_SOMMEIL | 66.94 %, descriptif | 591 parties |

## tir-c2c-z1

1 janv. 2027 · historique · commit `339de83` · `labo.py marche2-candidat --volet v1a-socle --plans naturel --profils-graines B7_CHOIX:3,B7_EVEIL:2,B7_SOMMEIL:2,B1_DEBUTANT:2,B3_ATTENTIF:3,T_EVEIL:3,T_SOMMEIL:3,R_EVEIL:3,R_REVES:3,R_JETONS:3,B7_EVEIL_SEC:3,B7_SOMMEIL_SEC:3 --config-json {"tenir_coute_que_coute":false,"coups_d_eclat":false,"harpie_une_proie":true,"piege_sur_demande":true,"protection_gardien":true,"jeton_special":true,"pions_oubli":[1,1,1,1,1,0],"mini_plateau":true,"zone_a":[4,4,4,4],"zone_b":[5,5,5,5],"zone_eveil":[2,2,2,2],"zone_sommeil":[5,5,5,5]} --question Mini-plateau, seconde campagne, c2c-z1 --graine 20270102`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B1_DEBUTANT | 47.92 %, descriptif | 394 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B3_ATTENTIF | 57.07 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_CHOIX | 75.09 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_EVEIL_SEC | 63.84 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_EVEIL | 72.44 %, descriptif | 394 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_SOMMEIL_SEC | 67.83 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_SOMMEIL | 74.91 %, descriptif | 394 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R_EVEIL | 61.11 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R_JETONS | 53.14 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R_REVES | 64.86 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | T_EVEIL | 60.26 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | T_SOMMEIL | 66.86 %, descriptif | 591 parties |

## tir-c2c-p4s4

1 janv. 2027 · historique · commit `10d3418` · `labo.py marche2-candidat --volet v1a-socle --plans naturel --profils-graines B7_CHOIX:3,B7_EVEIL:2,B7_SOMMEIL:2,B1_DEBUTANT:2,B3_ATTENTIF:3,T_EVEIL:3,T_SOMMEIL:3,R_EVEIL:3,R_REVES:3,R_JETONS:3,B7_EVEIL_SEC:3,B7_SOMMEIL_SEC:3 --config-json {"tenir_coute_que_coute":false,"coups_d_eclat":false,"harpie_une_proie":true,"piege_sur_demande":true,"protection_gardien":true,"jeton_special":true,"pions_oubli":[1,1,1,1,0,0],"mini_plateau":true,"zone_a":[4,4,4,4],"zone_b":[5,5,5,5],"zone_eveil":[2,2,2,2],"zone_sommeil":[4,4,4,4]} --question Mini-plateau, seconde campagne, c2c-p4s4 --graine 20270102`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B1_DEBUTANT | 47.92 %, descriptif | 394 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B3_ATTENTIF | 56.60 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_CHOIX | 71.94 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_EVEIL_SEC | 60.59 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_EVEIL | 69.98 %, descriptif | 394 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_SOMMEIL_SEC | 64.29 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_SOMMEIL | 72.01 %, descriptif | 394 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R_EVEIL | 58.33 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R_JETONS | 53.14 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R_REVES | 60.93 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | T_EVEIL | 57.84 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | T_SOMMEIL | 63.67 %, descriptif | 591 parties |

## tir-c2c-p4-7t

1 janv. 2027 · historique · commit `827af91` · `labo.py marche2-candidat --volet v1a-socle --plans naturel --profils-graines B7_CHOIX:3,B7_EVEIL:2,B7_SOMMEIL:2,B1_DEBUTANT:2,B3_ATTENTIF:3,T_EVEIL:3,T_SOMMEIL:3,R_EVEIL:3,R_REVES:3,R_JETONS:3,B7_EVEIL_SEC:3,B7_SOMMEIL_SEC:3 --config-json {"tenir_coute_que_coute":false,"coups_d_eclat":false,"harpie_une_proie":true,"piege_sur_demande":true,"protection_gardien":true,"jeton_special":true,"pions_oubli":[1,1,1,1,0,0],"mini_plateau":true,"sans_arret_presage":true} --question Mini-plateau, seconde campagne, c2c-p4-7t --graine 20270102`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B1_DEBUTANT | 47.92 %, descriptif | 394 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B3_ATTENTIF | 56.48 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_CHOIX | 70.79 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_EVEIL_SEC | 59.10 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_EVEIL | 69.41 %, descriptif | 394 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_SOMMEIL_SEC | 63.89 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_SOMMEIL | 70.71 %, descriptif | 394 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R_EVEIL | 56.97 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R_JETONS | 52.15 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R_REVES | 59.84 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | T_EVEIL | 57.20 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | T_SOMMEIL | 63.34 %, descriptif | 591 parties |

## tir-c2c-7t-z1b

1 janv. 2027 · historique · commit `81b274f` · `labo.py marche2-candidat --volet v1a-socle --plans naturel --profils-graines B7_CHOIX:3,B7_EVEIL:3,B7_SOMMEIL:3 --config-json {"tenir_coute_que_coute":false,"coups_d_eclat":false,"harpie_une_proie":true,"piege_sur_demande":true,"protection_gardien":true,"jeton_special":true,"pions_oubli":[1,1,1,1,1,0],"mini_plateau":true,"zone_a":[4,4,4,4],"zone_b":[5,5,5,5],"zone_eveil":[2,2,2,2],"zone_sommeil":[5,5,5,5],"sans_arret_presage":true} --question Mini-plateau, seconde campagne, c2c-7t-z1b --graine 20270105`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_CHOIX | 73.76 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_EVEIL | 70.76 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_SOMMEIL | 73.73 %, descriptif | 591 parties |

## tir-c2c-7t-z1a

1 janv. 2027 · historique · commit `1f1439e` · `labo.py marche2-candidat --volet v1a-socle --plans naturel --profils-graines B7_CHOIX:3,B7_EVEIL:3,T_EVEIL:3,T_SOMMEIL:3,B3_ATTENTIF:3 --config-json {"tenir_coute_que_coute":false,"coups_d_eclat":false,"harpie_une_proie":true,"piege_sur_demande":true,"protection_gardien":true,"jeton_special":true,"pions_oubli":[1,1,1,1,1,0],"mini_plateau":true,"zone_a":[4,4,4,4],"zone_b":[5,5,5,5],"zone_eveil":[2,2,2,2],"zone_sommeil":[5,5,5,5],"sans_arret_presage":true} --question Mini-plateau, seconde campagne, c2c-7t-z1a --graine 20270104`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B3_ATTENTIF | 57.62 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_CHOIX | 73.14 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_EVEIL | 70.19 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | T_EVEIL | 59.28 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | T_SOMMEIL | 66.02 %, descriptif | 591 parties |

## tir-c2c-7t-p4b

1 janv. 2027 · historique · commit `3601242` · `labo.py marche2-candidat --volet v1a-socle --plans naturel --profils-graines B7_CHOIX:3,B7_EVEIL:3,B7_SOMMEIL:3 --config-json {"tenir_coute_que_coute":false,"coups_d_eclat":false,"harpie_une_proie":true,"piege_sur_demande":true,"protection_gardien":true,"jeton_special":true,"pions_oubli":[1,1,1,1,0,0],"mini_plateau":true,"zone_a":[4,4,4,4],"zone_b":[5,5,5,5],"zone_eveil":[2,2,2,2],"zone_sommeil":[4,4,4,4],"sans_arret_presage":true} --question Mini-plateau, seconde campagne, c2c-7t-p4b --graine 20270105`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_CHOIX | 71.22 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_EVEIL | 68.84 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_SOMMEIL | 71.86 %, descriptif | 591 parties |

## tir-c2c-7t-p4a

1 janv. 2027 · historique · commit `bf51ad1` · `labo.py marche2-candidat --volet v1a-socle --plans naturel --profils-graines B7_CHOIX:3,B7_EVEIL:3,T_EVEIL:3,T_SOMMEIL:3,B3_ATTENTIF:3 --config-json {"tenir_coute_que_coute":false,"coups_d_eclat":false,"harpie_une_proie":true,"piege_sur_demande":true,"protection_gardien":true,"jeton_special":true,"pions_oubli":[1,1,1,1,0,0],"mini_plateau":true,"zone_a":[4,4,4,4],"zone_b":[5,5,5,5],"zone_eveil":[2,2,2,2],"zone_sommeil":[4,4,4,4],"sans_arret_presage":true} --question Mini-plateau, seconde campagne, c2c-7t-p4a --graine 20270104`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B3_ATTENTIF | 57.23 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_CHOIX | 71.48 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_EVEIL | 68.88 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | T_EVEIL | 57.18 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | T_SOMMEIL | 62.83 %, descriptif | 591 parties |

## tir-c2c-7t

1 janv. 2027 · historique · commit `572ba25` · `labo.py marche2-candidat --volet v1a-socle --plans naturel --profils-graines B7_CHOIX:3,B7_EVEIL:2,B7_SOMMEIL:2,B1_DEBUTANT:2,B3_ATTENTIF:3,T_EVEIL:3,T_SOMMEIL:3,R_EVEIL:3,R_REVES:3,R_JETONS:3,B7_EVEIL_SEC:3,B7_SOMMEIL_SEC:3 --config-json {"tenir_coute_que_coute":false,"coups_d_eclat":false,"harpie_une_proie":true,"piege_sur_demande":true,"protection_gardien":true,"jeton_special":true,"pions_oubli":[1,1,1,1,1,0],"mini_plateau":true,"sans_arret_presage":true} --question Mini-plateau, seconde campagne, c2c-7t --graine 20270102`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B1_DEBUTANT | 47.92 %, descriptif | 394 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B3_ATTENTIF | 56.99 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_CHOIX | 73.63 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_EVEIL_SEC | 62.14 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_EVEIL | 71.48 %, descriptif | 394 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_SOMMEIL_SEC | 67.22 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_SOMMEIL | 73.96 %, descriptif | 394 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R_EVEIL | 59.14 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R_JETONS | 52.15 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R_REVES | 63.64 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | T_EVEIL | 59.57 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | T_SOMMEIL | 66.38 %, descriptif | 591 parties |

## tir-c2-menace

1 janv. 2027 · historique · commit `a12d36e` · `labo.py marche2-candidat --volet menace-piste --plans naturel --profils-graines B7_CHOIX:1 --config-json {"tenir_coute_que_coute":false,"coups_d_eclat":false,"harpie_une_proie":true,"piege_sur_demande":true,"protection_gardien":true,"jeton_special":true,"pions_oubli":[1,1,1,1,1,0],"mini_plateau":true} --question Mini-plateau, seconde campagne, c2-menace`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Résultat versé sans mesure extraite : lire le fichier complet |  | détail non extrait | 4111 parties |

## tir-c2-films-base

1 janv. 2027 · historique · commit `1d77088` · `labo.py marche2-candidat --volet films-zones --plans naturel --profils-graines B7_CHOIX:1,B7_EVEIL:1,B7_SOMMEIL:1,B1_DEBUTANT:2,B3_ATTENTIF:3,T_EVEIL:3,T_SOMMEIL:3,R_EVEIL:3,R_REVES:3,R_JETONS:3,B7_EVEIL_SEC:3,B7_SOMMEIL_SEC:3 --config-json {"tenir_coute_que_coute":false,"coups_d_eclat":false,"harpie_une_proie":true,"piege_sur_demande":true,"protection_gardien":true,"jeton_special":true,"pions_oubli":[1,1,1,1,1,0],"mini_plateau":true} --question Mini-plateau, seconde campagne, c2-films-base`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Résultat versé sans mesure extraite : lire le fichier complet |  | détail non extrait | 5713 parties |

## tir-c2-base-7t

1 janv. 2027 · historique · commit `1608ee3` · `labo.py marche2-candidat --volet v1a-socle --plans naturel --profils-graines B7_CHOIX:1,B7_EVEIL:1,B7_SOMMEIL:1,B1_DEBUTANT:2,B3_ATTENTIF:3,T_EVEIL:3,T_SOMMEIL:3,R_EVEIL:3,R_REVES:3,R_JETONS:3,B7_EVEIL_SEC:3,B7_SOMMEIL_SEC:3 --config-json {"tenir_coute_que_coute":false,"coups_d_eclat":false,"harpie_une_proie":true,"piege_sur_demande":true,"protection_gardien":true,"jeton_special":true,"pions_oubli":[1,1,1,1,1,0],"mini_plateau":true,"sans_arret_presage":true} --question Mini-plateau, seconde campagne, c2-base-7t`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B1_DEBUTANT | 47.89 %, descriptif | 394 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B3_ATTENTIF | 57.50 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_CHOIX | 72.75 %, descriptif | 197 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_EVEIL_SEC | 61.65 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_EVEIL | 70.61 %, descriptif | 197 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_SOMMEIL_SEC | 66.08 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_SOMMEIL | 73.21 %, descriptif | 197 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R_EVEIL | 58.83 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R_JETONS | 52.39 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R_REVES | 63.88 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | T_EVEIL | 59.01 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | T_SOMMEIL | 65.49 %, descriptif | 591 parties |

## tir-c2-base

1 janv. 2027 · historique · commit `1f937ec` · `labo.py marche2-candidat --volet v1a-socle --plans naturel --profils-graines B7_CHOIX:1,B7_EVEIL:1,B7_SOMMEIL:1,B1_DEBUTANT:2,B3_ATTENTIF:3,T_EVEIL:3,T_SOMMEIL:3,R_EVEIL:3,R_REVES:3,R_JETONS:3,B7_EVEIL_SEC:3,B7_SOMMEIL_SEC:3 --config-json {"tenir_coute_que_coute":false,"coups_d_eclat":false,"harpie_une_proie":true,"piege_sur_demande":true,"protection_gardien":true,"jeton_special":true,"pions_oubli":[1,1,1,1,1,0],"mini_plateau":true} --question Mini-plateau, seconde campagne, c2-base`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B1_DEBUTANT | 47.89 %, descriptif | 394 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B3_ATTENTIF | 57.83 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_CHOIX | 74.65 %, descriptif | 197 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_EVEIL_SEC | 65.11 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_EVEIL | 74.67 %, descriptif | 197 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_SOMMEIL_SEC | 67.30 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B7_SOMMEIL | 74.68 %, descriptif | 197 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R_EVEIL | 62.33 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R_JETONS | 55.16 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R_REVES | 66.41 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | T_EVEIL | 60.09 %, descriptif | 591 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | T_SOMMEIL | 66.33 %, descriptif | 591 parties |

## tir-tir-rem4b-ref-rapides

31 déc. 2026 · historique · commit `5560c0b` · `labo.py marche2-candidat --volet v1a-socle --profils B1_DEBUTANT,B3_ATTENTIF,A3_SENTINELLE_SECRET,R33_SANS_TENIR,E1_APPEL,C_HARPIE_SOLO,C_APPEL_PIEGE,C_BATISSEUR_GARDIENS,C_PROTEGE_LIBRE,C_PROTEGE_CYCLE --plans naturel,force --graines 2 --config-json {"tenir_coute_que_coute": false, "deux_presages": true, "coups_d_eclat": false, "harpie_une_proie": true, "piege_sur_demande": true} --presage-seuils-json {"#01": [99, 99, 99, 99], "#03": [99, 99, 99, 99], "#05": [99, 99, 99, 99], "#13": [99, 99, 99, 99], "#14": [99, 99, 99, 99], "#15": [99, 99, 99, 99], "#19": [99, 99, 99, 99], "#20": [99, 99, 99, 99], "#29": [99, 99, 99, 99]} --workers 4 --graine 20261229`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Marche 2 (NORMAL, force) : score moyen pondéré | A3_SENTINELLE_SECRET | 37.76 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | A3_SENTINELLE_SECRET | 38.10 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | B1_DEBUTANT | 47.94 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B1_DEBUTANT | 47.89 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | B3_ATTENTIF | 56.41 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B3_ATTENTIF | 55.47 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | C_APPEL_PIEGE | 50.56 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | C_APPEL_PIEGE | 51.12 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | C_BATISSEUR_GARDIENS | 41.95 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | C_BATISSEUR_GARDIENS | 42.22 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | C_HARPIE_SOLO | 40.74 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | C_HARPIE_SOLO | 41.40 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | C_PROTEGE_CYCLE | 41.95 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | C_PROTEGE_CYCLE | 42.22 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | C_PROTEGE_LIBRE | 41.95 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | C_PROTEGE_LIBRE | 42.22 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | E1_APPEL | 39.24 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | E1_APPEL | 39.85 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | R33_SANS_TENIR | 45.52 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R33_SANS_TENIR | 45.66 %, descriptif | 394 parties |

## tir-tir-rem4b-ref-lents

31 déc. 2026 · historique · commit `7e4c6a1` · `labo.py marche2-candidat --volet v1a-socle --profils-graines B4_EXPERT:2,B6_ROLLOUT:1 --plans naturel,force --config-json {"tenir_coute_que_coute": false, "deux_presages": true, "coups_d_eclat": false, "harpie_une_proie": true, "piege_sur_demande": true} --presage-seuils-json {"#01": [99, 99, 99, 99], "#03": [99, 99, 99, 99], "#05": [99, 99, 99, 99], "#13": [99, 99, 99, 99], "#14": [99, 99, 99, 99], "#15": [99, 99, 99, 99], "#19": [99, 99, 99, 99], "#20": [99, 99, 99, 99], "#29": [99, 99, 99, 99]} --workers 4 --graine 20261229`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Marche 2 (NORMAL, force) : score moyen pondéré | B4_EXPERT | 59.44 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B4_EXPERT | 59.26 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | B6_ROLLOUT | 65.63 %, descriptif | 579 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B6_ROLLOUT | 66.64 %, descriptif | 197 parties |

## tir-tir-rem4b-mfixe4-rapides

31 déc. 2026 · historique · commit `440c905` · `labo.py marche2-candidat --volet v1a-socle --profils B1_DEBUTANT,B3_ATTENTIF,A3_SENTINELLE_SECRET,R33_SANS_TENIR,E1_APPEL,C_HARPIE_SOLO,C_APPEL_PIEGE,C_BATISSEUR_GARDIENS,C_PROTEGE_LIBRE,C_PROTEGE_CYCLE --plans naturel,force --graines 2 --config-json {"tenir_coute_que_coute": false, "deux_presages": true, "coups_d_eclat": false, "harpie_une_proie": true, "piege_sur_demande": true, "protection_gardien": true, "eveil_compte": "PROTEGES", "marqueur_jusqu_a_parade": true} --presage-seuils-json {"#01": [4, 4, 4, 4], "#03": [4, 4, 4, 4], "#05": [4, 4, 4, 4], "#13": [4, 4, 4, 4], "#14": [4, 4, 4, 4], "#15": [4, 4, 4, 4], "#19": [99, 99, 99, 99], "#20": [99, 99, 99, 99], "#29": [99, 99, 99, 99]} --workers 4 --graine 20261229`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Marche 2 (NORMAL, force) : score moyen pondéré | A3_SENTINELLE_SECRET | 37.76 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | A3_SENTINELLE_SECRET | 38.10 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | B1_DEBUTANT | 47.94 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B1_DEBUTANT | 47.89 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | B3_ATTENTIF | 57.41 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B3_ATTENTIF | 56.63 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | C_APPEL_PIEGE | 50.56 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | C_APPEL_PIEGE | 51.12 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | C_BATISSEUR_GARDIENS | 41.95 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | C_BATISSEUR_GARDIENS | 42.22 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | C_HARPIE_SOLO | 40.74 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | C_HARPIE_SOLO | 41.40 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | C_PROTEGE_CYCLE | 47.60 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | C_PROTEGE_CYCLE | 47.84 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | C_PROTEGE_LIBRE | 41.78 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | C_PROTEGE_LIBRE | 42.00 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | E1_APPEL | 39.24 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | E1_APPEL | 39.85 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | R33_SANS_TENIR | 45.52 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R33_SANS_TENIR | 45.66 %, descriptif | 394 parties |

## tir-tir-rem4b-mfixe4-lents

31 déc. 2026 · historique · commit `4657655` · `labo.py marche2-candidat --volet v1a-socle --profils-graines B4_EXPERT:2,B6_ROLLOUT:1 --plans naturel,force --config-json {"tenir_coute_que_coute": false, "deux_presages": true, "coups_d_eclat": false, "harpie_une_proie": true, "piege_sur_demande": true, "protection_gardien": true, "eveil_compte": "PROTEGES", "marqueur_jusqu_a_parade": true} --presage-seuils-json {"#01": [4, 4, 4, 4], "#03": [4, 4, 4, 4], "#05": [4, 4, 4, 4], "#13": [4, 4, 4, 4], "#14": [4, 4, 4, 4], "#15": [4, 4, 4, 4], "#19": [99, 99, 99, 99], "#20": [99, 99, 99, 99], "#29": [99, 99, 99, 99]} --workers 4 --graine 20261229`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Marche 2 (NORMAL, force) : score moyen pondéré | B4_EXPERT | 59.35 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B4_EXPERT | 59.37 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | B6_ROLLOUT | 64.81 %, descriptif | 579 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B6_ROLLOUT | 67.53 %, descriptif | 197 parties |

## tir-tir-rem4b-mfixe3-sj-rapides

31 déc. 2026 · historique · commit `bc1ddfc` · `labo.py marche2-candidat --volet v1a-socle --profils B1_DEBUTANT,B3_ATTENTIF,A3_SENTINELLE_SECRET,R33_SANS_TENIR,E1_APPEL,C_HARPIE_SOLO,C_APPEL_PIEGE,C_BATISSEUR_GARDIENS,C_PROTEGE_LIBRE,C_PROTEGE_CYCLE --plans naturel,force --graines 2 --config-json {"tenir_coute_que_coute": false, "deux_presages": true, "coups_d_eclat": false, "harpie_une_proie": true, "piege_sur_demande": true, "protection_gardien": true, "eveil_compte": "PROTEGES", "marqueur_jusqu_a_parade": true, "jumelle_cran": false} --presage-seuils-json {"#01": [3, 3, 3, 3], "#03": [3, 3, 3, 3], "#05": [3, 3, 3, 3], "#13": [3, 3, 3, 3], "#14": [3, 3, 3, 3], "#15": [3, 3, 3, 3], "#19": [99, 99, 99, 99], "#20": [99, 99, 99, 99], "#29": [99, 99, 99, 99]} --workers 4 --graine 20261229`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Marche 2 (NORMAL, force) : score moyen pondéré | A3_SENTINELLE_SECRET | 37.76 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | A3_SENTINELLE_SECRET | 38.10 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | B1_DEBUTANT | 47.94 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B1_DEBUTANT | 47.89 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | B3_ATTENTIF | 57.48 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B3_ATTENTIF | 56.73 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | C_APPEL_PIEGE | 50.56 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | C_APPEL_PIEGE | 51.12 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | C_BATISSEUR_GARDIENS | 41.95 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | C_BATISSEUR_GARDIENS | 42.22 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | C_HARPIE_SOLO | 40.74 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | C_HARPIE_SOLO | 41.40 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | C_PROTEGE_CYCLE | 50.28 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | C_PROTEGE_CYCLE | 50.41 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | C_PROTEGE_LIBRE | 42.03 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | C_PROTEGE_LIBRE | 42.24 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | E1_APPEL | 39.24 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | E1_APPEL | 39.85 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | R33_SANS_TENIR | 45.52 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R33_SANS_TENIR | 45.66 %, descriptif | 394 parties |

## tir-tir-rem4b-mfixe3-sj-lents

31 déc. 2026 · historique · commit `fb9f7e0` · `labo.py marche2-candidat --volet v1a-socle --profils-graines B4_EXPERT:2,B6_ROLLOUT:1 --plans naturel,force --config-json {"tenir_coute_que_coute": false, "deux_presages": true, "coups_d_eclat": false, "harpie_une_proie": true, "piege_sur_demande": true, "protection_gardien": true, "eveil_compte": "PROTEGES", "marqueur_jusqu_a_parade": true, "jumelle_cran": false} --presage-seuils-json {"#01": [3, 3, 3, 3], "#03": [3, 3, 3, 3], "#05": [3, 3, 3, 3], "#13": [3, 3, 3, 3], "#14": [3, 3, 3, 3], "#15": [3, 3, 3, 3], "#19": [99, 99, 99, 99], "#20": [99, 99, 99, 99], "#29": [99, 99, 99, 99]} --workers 4 --graine 20261229`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Marche 2 (NORMAL, force) : score moyen pondéré | B4_EXPERT | 59.26 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B4_EXPERT | 59.26 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | B6_ROLLOUT | 65.08 %, descriptif | 579 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B6_ROLLOUT | 66.29 %, descriptif | 197 parties |

## tir-tir-rem4b-mfixe3-s70-rapides

31 déc. 2026 · historique · commit `a02f1eb` · `labo.py marche2-candidat --volet v1a-socle --profils B1_DEBUTANT,B3_ATTENTIF,A3_SENTINELLE_SECRET,R33_SANS_TENIR,E1_APPEL,C_HARPIE_SOLO,C_APPEL_PIEGE,C_BATISSEUR_GARDIENS,C_PROTEGE_LIBRE,C_PROTEGE_CYCLE --plans naturel,force --graines 2 --config-json {"tenir_coute_que_coute": false, "deux_presages": true, "coups_d_eclat": false, "harpie_une_proie": true, "piege_sur_demande": true, "protection_gardien": true, "eveil_compte": "PROTEGES", "marqueur_jusqu_a_parade": true} --presage-seuils-json {"#01": [3, 3, 3, 3], "#03": [3, 3, 3, 3], "#05": [3, 3, 3, 3], "#13": [3, 3, 3, 3], "#14": [3, 3, 3, 3], "#15": [3, 3, 3, 3], "#19": [7, 8, 9, 10], "#20": [5, 6, 7, 8], "#29": [5, 7, 8, 10]} --workers 4 --graine 20261229`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Marche 2 (NORMAL, force) : score moyen pondéré | A3_SENTINELLE_SECRET | 37.76 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | A3_SENTINELLE_SECRET | 38.10 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | B1_DEBUTANT | 47.94 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B1_DEBUTANT | 47.89 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | B3_ATTENTIF | 58.84 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B3_ATTENTIF | 58.39 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | C_APPEL_PIEGE | 50.56 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | C_APPEL_PIEGE | 51.12 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | C_BATISSEUR_GARDIENS | 41.95 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | C_BATISSEUR_GARDIENS | 42.22 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | C_HARPIE_SOLO | 40.74 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | C_HARPIE_SOLO | 41.40 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | C_PROTEGE_CYCLE | 50.28 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | C_PROTEGE_CYCLE | 50.41 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | C_PROTEGE_LIBRE | 42.03 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | C_PROTEGE_LIBRE | 42.24 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | E1_APPEL | 39.24 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | E1_APPEL | 39.85 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | R33_SANS_TENIR | 45.52 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R33_SANS_TENIR | 45.66 %, descriptif | 394 parties |

## tir-tir-rem4b-mfixe3-s70-lents

31 déc. 2026 · historique · commit `f19427a` · `labo.py marche2-candidat --volet v1a-socle --profils-graines B4_EXPERT:2,B6_ROLLOUT:1 --plans naturel,force --config-json {"tenir_coute_que_coute": false, "deux_presages": true, "coups_d_eclat": false, "harpie_une_proie": true, "piege_sur_demande": true, "protection_gardien": true, "eveil_compte": "PROTEGES", "marqueur_jusqu_a_parade": true} --presage-seuils-json {"#01": [3, 3, 3, 3], "#03": [3, 3, 3, 3], "#05": [3, 3, 3, 3], "#13": [3, 3, 3, 3], "#14": [3, 3, 3, 3], "#15": [3, 3, 3, 3], "#19": [7, 8, 9, 10], "#20": [5, 6, 7, 8], "#29": [5, 7, 8, 10]} --workers 4 --graine 20261229`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Marche 2 (NORMAL, force) : score moyen pondéré | B4_EXPERT | 59.20 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B4_EXPERT | 59.39 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | B6_ROLLOUT | 66.49 %, descriptif | 579 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B6_ROLLOUT | 67.52 %, descriptif | 197 parties |

## tir-tir-rem4b-mfixe3-rapides

31 déc. 2026 · historique · commit `541bfe3` · `labo.py marche2-candidat --volet v1a-socle --profils B1_DEBUTANT,B3_ATTENTIF,A3_SENTINELLE_SECRET,R33_SANS_TENIR,E1_APPEL,C_HARPIE_SOLO,C_APPEL_PIEGE,C_BATISSEUR_GARDIENS,C_PROTEGE_LIBRE,C_PROTEGE_CYCLE --plans naturel,force --graines 2 --config-json {"tenir_coute_que_coute": false, "deux_presages": true, "coups_d_eclat": false, "harpie_une_proie": true, "piege_sur_demande": true, "protection_gardien": true, "eveil_compte": "PROTEGES", "marqueur_jusqu_a_parade": true} --presage-seuils-json {"#01": [3, 3, 3, 3], "#03": [3, 3, 3, 3], "#05": [3, 3, 3, 3], "#13": [3, 3, 3, 3], "#14": [3, 3, 3, 3], "#15": [3, 3, 3, 3], "#19": [99, 99, 99, 99], "#20": [99, 99, 99, 99], "#29": [99, 99, 99, 99]} --workers 4 --graine 20261229`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Marche 2 (NORMAL, force) : score moyen pondéré | A3_SENTINELLE_SECRET | 37.76 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | A3_SENTINELLE_SECRET | 38.10 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | B1_DEBUTANT | 47.94 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B1_DEBUTANT | 47.89 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | B3_ATTENTIF | 58.78 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B3_ATTENTIF | 58.31 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | C_APPEL_PIEGE | 50.56 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | C_APPEL_PIEGE | 51.12 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | C_BATISSEUR_GARDIENS | 41.95 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | C_BATISSEUR_GARDIENS | 42.22 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | C_HARPIE_SOLO | 40.74 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | C_HARPIE_SOLO | 41.40 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | C_PROTEGE_CYCLE | 50.28 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | C_PROTEGE_CYCLE | 50.41 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | C_PROTEGE_LIBRE | 42.03 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | C_PROTEGE_LIBRE | 42.24 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | E1_APPEL | 39.24 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | E1_APPEL | 39.85 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | R33_SANS_TENIR | 45.52 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R33_SANS_TENIR | 45.66 %, descriptif | 394 parties |

## tir-tir-rem4b-mfixe3-lents

31 déc. 2026 · historique · commit `11c9900` · `labo.py marche2-candidat --volet v1a-socle --profils-graines B4_EXPERT:2,B6_ROLLOUT:1 --plans naturel,force --config-json {"tenir_coute_que_coute": false, "deux_presages": true, "coups_d_eclat": false, "harpie_une_proie": true, "piege_sur_demande": true, "protection_gardien": true, "eveil_compte": "PROTEGES", "marqueur_jusqu_a_parade": true} --presage-seuils-json {"#01": [3, 3, 3, 3], "#03": [3, 3, 3, 3], "#05": [3, 3, 3, 3], "#13": [3, 3, 3, 3], "#14": [3, 3, 3, 3], "#15": [3, 3, 3, 3], "#19": [99, 99, 99, 99], "#20": [99, 99, 99, 99], "#29": [99, 99, 99, 99]} --workers 4 --graine 20261229`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Marche 2 (NORMAL, force) : score moyen pondéré | B4_EXPERT | 59.30 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B4_EXPERT | 59.50 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | B6_ROLLOUT | 65.38 %, descriptif | 579 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B6_ROLLOUT | 66.69 %, descriptif | 197 parties |

## tir-tir-rem4b-mfixe2-rapides

31 déc. 2026 · historique · commit `d04d696` · `labo.py marche2-candidat --volet v1a-socle --profils B1_DEBUTANT,B3_ATTENTIF,A3_SENTINELLE_SECRET,R33_SANS_TENIR,E1_APPEL,C_HARPIE_SOLO,C_APPEL_PIEGE,C_BATISSEUR_GARDIENS,C_PROTEGE_LIBRE,C_PROTEGE_CYCLE --plans naturel,force --graines 2 --config-json {"tenir_coute_que_coute": false, "deux_presages": true, "coups_d_eclat": false, "harpie_une_proie": true, "piege_sur_demande": true, "protection_gardien": true, "eveil_compte": "PROTEGES", "marqueur_jusqu_a_parade": true} --presage-seuils-json {"#01": [2, 2, 2, 2], "#03": [2, 2, 2, 2], "#05": [2, 2, 2, 2], "#13": [2, 2, 2, 2], "#14": [2, 2, 2, 2], "#15": [2, 2, 2, 2], "#19": [99, 99, 99, 99], "#20": [99, 99, 99, 99], "#29": [99, 99, 99, 99]} --workers 4 --graine 20261229`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Marche 2 (NORMAL, force) : score moyen pondéré | A3_SENTINELLE_SECRET | 37.76 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | A3_SENTINELLE_SECRET | 38.10 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | B1_DEBUTANT | 47.94 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B1_DEBUTANT | 47.89 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | B3_ATTENTIF | 61.88 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B3_ATTENTIF | 60.71 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | C_APPEL_PIEGE | 50.56 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | C_APPEL_PIEGE | 51.12 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | C_BATISSEUR_GARDIENS | 41.95 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | C_BATISSEUR_GARDIENS | 42.22 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | C_HARPIE_SOLO | 40.74 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | C_HARPIE_SOLO | 41.40 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | C_PROTEGE_CYCLE | 54.30 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | C_PROTEGE_CYCLE | 54.43 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | C_PROTEGE_LIBRE | 43.72 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | C_PROTEGE_LIBRE | 43.78 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | E1_APPEL | 39.24 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | E1_APPEL | 39.85 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | R33_SANS_TENIR | 45.52 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R33_SANS_TENIR | 45.66 %, descriptif | 394 parties |

## tir-tir-rem4b-mfixe2-lents

31 déc. 2026 · historique · commit `f729994` · `labo.py marche2-candidat --volet v1a-socle --profils-graines B4_EXPERT:2,B6_ROLLOUT:1 --plans naturel,force --config-json {"tenir_coute_que_coute": false, "deux_presages": true, "coups_d_eclat": false, "harpie_une_proie": true, "piege_sur_demande": true, "protection_gardien": true, "eveil_compte": "PROTEGES", "marqueur_jusqu_a_parade": true} --presage-seuils-json {"#01": [2, 2, 2, 2], "#03": [2, 2, 2, 2], "#05": [2, 2, 2, 2], "#13": [2, 2, 2, 2], "#14": [2, 2, 2, 2], "#15": [2, 2, 2, 2], "#19": [99, 99, 99, 99], "#20": [99, 99, 99, 99], "#29": [99, 99, 99, 99]} --workers 4 --graine 20261229`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Marche 2 (NORMAL, force) : score moyen pondéré | B4_EXPERT | 59.50 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B4_EXPERT | 59.77 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | B6_ROLLOUT | 66.78 %, descriptif | 579 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B6_ROLLOUT | 68.23 %, descriptif | 197 parties |

## tir-tir-rem4b-mbase-rapides

31 déc. 2026 · historique · commit `cb92c5d` · `labo.py marche2-candidat --volet v1a-socle --profils B1_DEBUTANT,B3_ATTENTIF,A3_SENTINELLE_SECRET,R33_SANS_TENIR,E1_APPEL,C_HARPIE_SOLO,C_APPEL_PIEGE,C_BATISSEUR_GARDIENS,C_PROTEGE_LIBRE,C_PROTEGE_CYCLE --plans naturel,force --graines 2 --config-json {"tenir_coute_que_coute": false, "deux_presages": true, "coups_d_eclat": false, "harpie_une_proie": true, "piege_sur_demande": true, "protection_gardien": true, "marqueur_jusqu_a_parade": true} --presage-seuils-json {"#01": [99, 99, 99, 99], "#03": [99, 99, 99, 99], "#05": [99, 99, 99, 99], "#13": [99, 99, 99, 99], "#14": [99, 99, 99, 99], "#15": [99, 99, 99, 99], "#19": [99, 99, 99, 99], "#20": [99, 99, 99, 99], "#29": [99, 99, 99, 99]} --workers 4 --graine 20261229`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Marche 2 (NORMAL, force) : score moyen pondéré | A3_SENTINELLE_SECRET | 37.76 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | A3_SENTINELLE_SECRET | 38.10 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | B1_DEBUTANT | 47.94 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B1_DEBUTANT | 47.89 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | B3_ATTENTIF | 56.53 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B3_ATTENTIF | 55.84 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | C_APPEL_PIEGE | 50.56 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | C_APPEL_PIEGE | 51.12 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | C_BATISSEUR_GARDIENS | 41.95 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | C_BATISSEUR_GARDIENS | 42.22 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | C_HARPIE_SOLO | 40.74 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | C_HARPIE_SOLO | 41.40 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | C_PROTEGE_CYCLE | 40.84 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | C_PROTEGE_CYCLE | 41.03 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | C_PROTEGE_LIBRE | 41.73 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | C_PROTEGE_LIBRE | 42.00 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | E1_APPEL | 39.24 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | E1_APPEL | 39.85 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | R33_SANS_TENIR | 45.52 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R33_SANS_TENIR | 45.66 %, descriptif | 394 parties |

## tir-tir-rem4b-mbase-lents

31 déc. 2026 · historique · commit `0d978df` · `labo.py marche2-candidat --volet v1a-socle --profils-graines B4_EXPERT:2,B6_ROLLOUT:1 --plans naturel,force --config-json {"tenir_coute_que_coute": false, "deux_presages": true, "coups_d_eclat": false, "harpie_une_proie": true, "piege_sur_demande": true, "protection_gardien": true, "marqueur_jusqu_a_parade": true} --presage-seuils-json {"#01": [99, 99, 99, 99], "#03": [99, 99, 99, 99], "#05": [99, 99, 99, 99], "#13": [99, 99, 99, 99], "#14": [99, 99, 99, 99], "#15": [99, 99, 99, 99], "#19": [99, 99, 99, 99], "#20": [99, 99, 99, 99], "#29": [99, 99, 99, 99]} --workers 4 --graine 20261229`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Marche 2 (NORMAL, force) : score moyen pondéré | B4_EXPERT | 59.49 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B4_EXPERT | 59.10 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | B6_ROLLOUT | 65.03 %, descriptif | 579 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B6_ROLLOUT | 67.08 %, descriptif | 197 parties |

## tir-tir-rem4b-fixe3-rapides

31 déc. 2026 · historique · commit `44d178d` · `labo.py marche2-candidat --volet v1a-socle --profils B1_DEBUTANT,B3_ATTENTIF,A3_SENTINELLE_SECRET,R33_SANS_TENIR,E1_APPEL,C_HARPIE_SOLO,C_APPEL_PIEGE,C_BATISSEUR_GARDIENS,C_PROTEGE_LIBRE,C_PROTEGE_CYCLE --plans naturel,force --graines 2 --config-json {"tenir_coute_que_coute": false, "deux_presages": true, "coups_d_eclat": false, "harpie_une_proie": true, "piege_sur_demande": true, "protection_gardien": true, "eveil_compte": "PROTEGES"} --presage-seuils-json {"#01": [3, 3, 3, 3], "#03": [3, 3, 3, 3], "#05": [3, 3, 3, 3], "#13": [3, 3, 3, 3], "#14": [3, 3, 3, 3], "#15": [3, 3, 3, 3], "#19": [99, 99, 99, 99], "#20": [99, 99, 99, 99], "#29": [99, 99, 99, 99]} --workers 4 --graine 20261229`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Marche 2 (NORMAL, force) : score moyen pondéré | A3_SENTINELLE_SECRET | 37.76 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | A3_SENTINELLE_SECRET | 38.10 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | B1_DEBUTANT | 47.94 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B1_DEBUTANT | 47.89 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | B3_ATTENTIF | 56.98 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B3_ATTENTIF | 56.62 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | C_APPEL_PIEGE | 50.56 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | C_APPEL_PIEGE | 51.12 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | C_BATISSEUR_GARDIENS | 41.95 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | C_BATISSEUR_GARDIENS | 42.22 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | C_HARPIE_SOLO | 40.74 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | C_HARPIE_SOLO | 41.40 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | C_PROTEGE_CYCLE | 50.76 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | C_PROTEGE_CYCLE | 51.11 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | C_PROTEGE_LIBRE | 41.93 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | C_PROTEGE_LIBRE | 42.06 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | E1_APPEL | 39.24 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | E1_APPEL | 39.85 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | R33_SANS_TENIR | 45.52 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R33_SANS_TENIR | 45.66 %, descriptif | 394 parties |

## tir-tir-rem4b-fixe3-lents

31 déc. 2026 · historique · commit `f0fe300` · `labo.py marche2-candidat --volet v1a-socle --profils-graines B4_EXPERT:2,B6_ROLLOUT:1 --plans naturel,force --config-json {"tenir_coute_que_coute": false, "deux_presages": true, "coups_d_eclat": false, "harpie_une_proie": true, "piege_sur_demande": true, "protection_gardien": true, "eveil_compte": "PROTEGES"} --presage-seuils-json {"#01": [3, 3, 3, 3], "#03": [3, 3, 3, 3], "#05": [3, 3, 3, 3], "#13": [3, 3, 3, 3], "#14": [3, 3, 3, 3], "#15": [3, 3, 3, 3], "#19": [99, 99, 99, 99], "#20": [99, 99, 99, 99], "#29": [99, 99, 99, 99]} --workers 4 --graine 20261229`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Marche 2 (NORMAL, force) : score moyen pondéré | B4_EXPERT | 59.24 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B4_EXPERT | 59.38 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | B6_ROLLOUT | 65.65 %, descriptif | 579 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B6_ROLLOUT | 66.00 %, descriptif | 197 parties |

## tir-tir-rem4b-fixe2-rapides

31 déc. 2026 · historique · commit `ffa67a8` · `labo.py marche2-candidat --volet v1a-socle --profils B1_DEBUTANT,B3_ATTENTIF,A3_SENTINELLE_SECRET,R33_SANS_TENIR,E1_APPEL,C_HARPIE_SOLO,C_APPEL_PIEGE,C_BATISSEUR_GARDIENS,C_PROTEGE_LIBRE,C_PROTEGE_CYCLE --plans naturel,force --graines 2 --config-json {"tenir_coute_que_coute": false, "deux_presages": true, "coups_d_eclat": false, "harpie_une_proie": true, "piege_sur_demande": true, "protection_gardien": true, "eveil_compte": "PROTEGES"} --presage-seuils-json {"#01": [2, 2, 2, 2], "#03": [2, 2, 2, 2], "#05": [2, 2, 2, 2], "#13": [2, 2, 2, 2], "#14": [2, 2, 2, 2], "#15": [2, 2, 2, 2], "#19": [99, 99, 99, 99], "#20": [99, 99, 99, 99], "#29": [99, 99, 99, 99]} --workers 4 --graine 20261229`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Marche 2 (NORMAL, force) : score moyen pondéré | A3_SENTINELLE_SECRET | 37.76 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | A3_SENTINELLE_SECRET | 38.10 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | B1_DEBUTANT | 47.94 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B1_DEBUTANT | 47.89 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | B3_ATTENTIF | 60.18 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B3_ATTENTIF | 59.70 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | C_APPEL_PIEGE | 50.56 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | C_APPEL_PIEGE | 51.12 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | C_BATISSEUR_GARDIENS | 41.95 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | C_BATISSEUR_GARDIENS | 42.22 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | C_HARPIE_SOLO | 40.74 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | C_HARPIE_SOLO | 41.40 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | C_PROTEGE_CYCLE | 55.98 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | C_PROTEGE_CYCLE | 56.12 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | C_PROTEGE_LIBRE | 43.79 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | C_PROTEGE_LIBRE | 44.10 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | E1_APPEL | 39.24 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | E1_APPEL | 39.85 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | R33_SANS_TENIR | 45.52 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R33_SANS_TENIR | 45.66 %, descriptif | 394 parties |

## tir-tir-rem4b-fixe2-lents

31 déc. 2026 · historique · commit `c2384a4` · `labo.py marche2-candidat --volet v1a-socle --profils-graines B4_EXPERT:2,B6_ROLLOUT:1 --plans naturel,force --config-json {"tenir_coute_que_coute": false, "deux_presages": true, "coups_d_eclat": false, "harpie_une_proie": true, "piege_sur_demande": true, "protection_gardien": true, "eveil_compte": "PROTEGES"} --presage-seuils-json {"#01": [2, 2, 2, 2], "#03": [2, 2, 2, 2], "#05": [2, 2, 2, 2], "#13": [2, 2, 2, 2], "#14": [2, 2, 2, 2], "#15": [2, 2, 2, 2], "#19": [99, 99, 99, 99], "#20": [99, 99, 99, 99], "#29": [99, 99, 99, 99]} --workers 4 --graine 20261229`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Marche 2 (NORMAL, force) : score moyen pondéré | B4_EXPERT | 59.42 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B4_EXPERT | 59.56 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | B6_ROLLOUT | 67.09 %, descriptif | 579 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B6_ROLLOUT | 68.12 %, descriptif | 197 parties |

## tir-tir-rem4-ref-rapides

31 déc. 2026 · historique · commit `1e092a9` · `labo.py marche2-candidat --volet v1a-socle --profils B1_DEBUTANT,B3_ATTENTIF,A3_SENTINELLE_SECRET,R33_SANS_TENIR,E1_APPEL,C_HARPIE_SOLO,C_APPEL_PIEGE,C_BATISSEUR_GARDIENS,C_PROTEGE_LIBRE,C_PROTEGE_CYCLE --plans naturel,force --graines 2 --config-json {"tenir_coute_que_coute": false, "deux_presages": true, "coups_d_eclat": false, "harpie_une_proie": true, "piege_sur_demande": true} --presage-seuils-json {"#01": [99, 99, 99, 99], "#03": [99, 99, 99, 99], "#05": [99, 99, 99, 99], "#13": [99, 99, 99, 99], "#14": [99, 99, 99, 99], "#15": [99, 99, 99, 99], "#19": [99, 99, 99, 99], "#20": [99, 99, 99, 99], "#29": [99, 99, 99, 99]} --workers 4 --graine 20261229`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Marche 2 (NORMAL, force) : score moyen pondéré | A3_SENTINELLE_SECRET | 37.76 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | A3_SENTINELLE_SECRET | 38.10 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | B1_DEBUTANT | 47.94 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B1_DEBUTANT | 47.89 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | B3_ATTENTIF | 56.41 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B3_ATTENTIF | 55.47 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | C_APPEL_PIEGE | 50.56 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | C_APPEL_PIEGE | 51.12 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | C_BATISSEUR_GARDIENS | 41.95 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | C_BATISSEUR_GARDIENS | 42.22 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | C_HARPIE_SOLO | 40.74 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | C_HARPIE_SOLO | 41.40 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | C_PROTEGE_CYCLE | 41.95 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | C_PROTEGE_CYCLE | 42.22 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | C_PROTEGE_LIBRE | 41.95 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | C_PROTEGE_LIBRE | 42.22 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | E1_APPEL | 39.24 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | E1_APPEL | 39.85 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | R33_SANS_TENIR | 45.52 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R33_SANS_TENIR | 45.66 %, descriptif | 394 parties |

## tir-tir-rem4-ref-lents

31 déc. 2026 · historique · commit `61179de` · `labo.py marche2-candidat --volet v1a-socle --profils-graines B4_EXPERT:2,B6_ROLLOUT:1 --plans naturel,force --config-json {"tenir_coute_que_coute": false, "deux_presages": true, "coups_d_eclat": false, "harpie_une_proie": true, "piege_sur_demande": true} --presage-seuils-json {"#01": [99, 99, 99, 99], "#03": [99, 99, 99, 99], "#05": [99, 99, 99, 99], "#13": [99, 99, 99, 99], "#14": [99, 99, 99, 99], "#15": [99, 99, 99, 99], "#19": [99, 99, 99, 99], "#20": [99, 99, 99, 99], "#29": [99, 99, 99, 99]} --workers 4 --graine 20261229`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Marche 2 (NORMAL, force) : score moyen pondéré | B4_EXPERT | 59.44 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B4_EXPERT | 59.26 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | B6_ROLLOUT | 65.63 %, descriptif | 579 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B6_ROLLOUT | 66.64 %, descriptif | 197 parties |

## tir-tir-rem4-mfixe4-rapides

31 déc. 2026 · historique · commit `622858b` · `labo.py marche2-candidat --volet v1a-socle --profils B1_DEBUTANT,B3_ATTENTIF,A3_SENTINELLE_SECRET,R33_SANS_TENIR,E1_APPEL,C_HARPIE_SOLO,C_APPEL_PIEGE,C_BATISSEUR_GARDIENS,C_PROTEGE_LIBRE,C_PROTEGE_CYCLE --plans naturel,force --graines 2 --config-json {"tenir_coute_que_coute": false, "deux_presages": true, "coups_d_eclat": false, "harpie_une_proie": true, "piege_sur_demande": true, "protection_gardien": true, "eveil_compte": "PROTEGES", "marqueur_jusqu_a_parade": true} --presage-seuils-json {"#01": [4, 4, 4, 4], "#03": [4, 4, 4, 4], "#05": [4, 4, 4, 4], "#13": [4, 4, 4, 4], "#14": [4, 4, 4, 4], "#15": [4, 4, 4, 4], "#19": [99, 99, 99, 99], "#20": [99, 99, 99, 99], "#29": [99, 99, 99, 99]} --workers 4 --graine 20261229`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Marche 2 (NORMAL, force) : score moyen pondéré | A3_SENTINELLE_SECRET | 37.76 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | A3_SENTINELLE_SECRET | 38.10 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | B1_DEBUTANT | 47.94 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B1_DEBUTANT | 47.89 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | B3_ATTENTIF | 57.41 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B3_ATTENTIF | 56.63 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | C_APPEL_PIEGE | 50.56 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | C_APPEL_PIEGE | 51.12 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | C_BATISSEUR_GARDIENS | 41.95 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | C_BATISSEUR_GARDIENS | 42.22 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | C_HARPIE_SOLO | 40.74 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | C_HARPIE_SOLO | 41.40 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | C_PROTEGE_CYCLE | 47.60 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | C_PROTEGE_CYCLE | 47.84 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | C_PROTEGE_LIBRE | 41.78 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | C_PROTEGE_LIBRE | 42.00 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | E1_APPEL | 39.24 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | E1_APPEL | 39.85 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | R33_SANS_TENIR | 45.52 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R33_SANS_TENIR | 45.66 %, descriptif | 394 parties |

## tir-tir-rem4-mfixe4-lents

31 déc. 2026 · historique · commit `92689bf` · `labo.py marche2-candidat --volet v1a-socle --profils-graines B4_EXPERT:2,B6_ROLLOUT:1 --plans naturel,force --config-json {"tenir_coute_que_coute": false, "deux_presages": true, "coups_d_eclat": false, "harpie_une_proie": true, "piege_sur_demande": true, "protection_gardien": true, "eveil_compte": "PROTEGES", "marqueur_jusqu_a_parade": true} --presage-seuils-json {"#01": [4, 4, 4, 4], "#03": [4, 4, 4, 4], "#05": [4, 4, 4, 4], "#13": [4, 4, 4, 4], "#14": [4, 4, 4, 4], "#15": [4, 4, 4, 4], "#19": [99, 99, 99, 99], "#20": [99, 99, 99, 99], "#29": [99, 99, 99, 99]} --workers 4 --graine 20261229`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Marche 2 (NORMAL, force) : score moyen pondéré | B4_EXPERT | 59.35 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B4_EXPERT | 59.37 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | B6_ROLLOUT | 65.10 %, descriptif | 579 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B6_ROLLOUT | 67.02 %, descriptif | 197 parties |

## tir-tir-rem4-mfixe3-sj-rapides

31 déc. 2026 · historique · commit `ab055aa` · `labo.py marche2-candidat --volet v1a-socle --profils B1_DEBUTANT,B3_ATTENTIF,A3_SENTINELLE_SECRET,R33_SANS_TENIR,E1_APPEL,C_HARPIE_SOLO,C_APPEL_PIEGE,C_BATISSEUR_GARDIENS,C_PROTEGE_LIBRE,C_PROTEGE_CYCLE --plans naturel,force --graines 2 --config-json {"tenir_coute_que_coute": false, "deux_presages": true, "coups_d_eclat": false, "harpie_une_proie": true, "piege_sur_demande": true, "protection_gardien": true, "eveil_compte": "PROTEGES", "marqueur_jusqu_a_parade": true, "jumelle_cran": false} --presage-seuils-json {"#01": [3, 3, 3, 3], "#03": [3, 3, 3, 3], "#05": [3, 3, 3, 3], "#13": [3, 3, 3, 3], "#14": [3, 3, 3, 3], "#15": [3, 3, 3, 3], "#19": [99, 99, 99, 99], "#20": [99, 99, 99, 99], "#29": [99, 99, 99, 99]} --workers 4 --graine 20261229`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Marche 2 (NORMAL, force) : score moyen pondéré | A3_SENTINELLE_SECRET | 37.76 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | A3_SENTINELLE_SECRET | 38.10 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | B1_DEBUTANT | 47.94 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B1_DEBUTANT | 47.89 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | B3_ATTENTIF | 57.48 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B3_ATTENTIF | 56.73 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | C_APPEL_PIEGE | 50.56 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | C_APPEL_PIEGE | 51.12 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | C_BATISSEUR_GARDIENS | 41.95 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | C_BATISSEUR_GARDIENS | 42.22 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | C_HARPIE_SOLO | 40.74 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | C_HARPIE_SOLO | 41.40 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | C_PROTEGE_CYCLE | 50.28 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | C_PROTEGE_CYCLE | 50.41 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | C_PROTEGE_LIBRE | 42.03 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | C_PROTEGE_LIBRE | 42.24 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | E1_APPEL | 39.24 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | E1_APPEL | 39.85 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | R33_SANS_TENIR | 45.52 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R33_SANS_TENIR | 45.66 %, descriptif | 394 parties |

## tir-tir-rem4-mfixe3-sj-lents

31 déc. 2026 · historique · commit `d12b523` · `labo.py marche2-candidat --volet v1a-socle --profils-graines B4_EXPERT:2,B6_ROLLOUT:1 --plans naturel,force --config-json {"tenir_coute_que_coute": false, "deux_presages": true, "coups_d_eclat": false, "harpie_une_proie": true, "piege_sur_demande": true, "protection_gardien": true, "eveil_compte": "PROTEGES", "marqueur_jusqu_a_parade": true, "jumelle_cran": false} --presage-seuils-json {"#01": [3, 3, 3, 3], "#03": [3, 3, 3, 3], "#05": [3, 3, 3, 3], "#13": [3, 3, 3, 3], "#14": [3, 3, 3, 3], "#15": [3, 3, 3, 3], "#19": [99, 99, 99, 99], "#20": [99, 99, 99, 99], "#29": [99, 99, 99, 99]} --workers 4 --graine 20261229`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Marche 2 (NORMAL, force) : score moyen pondéré | B4_EXPERT | 59.26 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B4_EXPERT | 59.26 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | B6_ROLLOUT | 65.34 %, descriptif | 579 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B6_ROLLOUT | 67.03 %, descriptif | 197 parties |

## tir-tir-rem4-mfixe3-s70-rapides

31 déc. 2026 · historique · commit `52f3e4e` · `labo.py marche2-candidat --volet v1a-socle --profils B1_DEBUTANT,B3_ATTENTIF,A3_SENTINELLE_SECRET,R33_SANS_TENIR,E1_APPEL,C_HARPIE_SOLO,C_APPEL_PIEGE,C_BATISSEUR_GARDIENS,C_PROTEGE_LIBRE,C_PROTEGE_CYCLE --plans naturel,force --graines 2 --config-json {"tenir_coute_que_coute": false, "deux_presages": true, "coups_d_eclat": false, "harpie_une_proie": true, "piege_sur_demande": true, "protection_gardien": true, "eveil_compte": "PROTEGES", "marqueur_jusqu_a_parade": true} --presage-seuils-json {"#01": [3, 3, 3, 3], "#03": [3, 3, 3, 3], "#05": [3, 3, 3, 3], "#13": [3, 3, 3, 3], "#14": [3, 3, 3, 3], "#15": [3, 3, 3, 3], "#19": [7, 8, 9, 10], "#20": [5, 6, 7, 8], "#29": [5, 7, 8, 10]} --workers 4 --graine 20261229`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Marche 2 (NORMAL, force) : score moyen pondéré | A3_SENTINELLE_SECRET | 37.76 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | A3_SENTINELLE_SECRET | 38.10 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | B1_DEBUTANT | 47.94 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B1_DEBUTANT | 47.89 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | B3_ATTENTIF | 58.84 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B3_ATTENTIF | 58.39 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | C_APPEL_PIEGE | 50.56 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | C_APPEL_PIEGE | 51.12 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | C_BATISSEUR_GARDIENS | 41.95 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | C_BATISSEUR_GARDIENS | 42.22 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | C_HARPIE_SOLO | 40.74 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | C_HARPIE_SOLO | 41.40 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | C_PROTEGE_CYCLE | 50.28 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | C_PROTEGE_CYCLE | 50.41 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | C_PROTEGE_LIBRE | 42.03 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | C_PROTEGE_LIBRE | 42.24 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | E1_APPEL | 39.24 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | E1_APPEL | 39.85 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | R33_SANS_TENIR | 45.52 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R33_SANS_TENIR | 45.66 %, descriptif | 394 parties |

## tir-tir-rem4-mfixe3-s70-lents

31 déc. 2026 · historique · commit `0324375` · `labo.py marche2-candidat --volet v1a-socle --profils-graines B4_EXPERT:2,B6_ROLLOUT:1 --plans naturel,force --config-json {"tenir_coute_que_coute": false, "deux_presages": true, "coups_d_eclat": false, "harpie_une_proie": true, "piege_sur_demande": true, "protection_gardien": true, "eveil_compte": "PROTEGES", "marqueur_jusqu_a_parade": true} --presage-seuils-json {"#01": [3, 3, 3, 3], "#03": [3, 3, 3, 3], "#05": [3, 3, 3, 3], "#13": [3, 3, 3, 3], "#14": [3, 3, 3, 3], "#15": [3, 3, 3, 3], "#19": [7, 8, 9, 10], "#20": [5, 6, 7, 8], "#29": [5, 7, 8, 10]} --workers 4 --graine 20261229`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Marche 2 (NORMAL, force) : score moyen pondéré | B4_EXPERT | 59.20 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B4_EXPERT | 59.39 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | B6_ROLLOUT | 66.04 %, descriptif | 579 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B6_ROLLOUT | 66.86 %, descriptif | 197 parties |

## tir-tir-rem4-mfixe3-rapides

31 déc. 2026 · historique · commit `ad82e5b` · `labo.py marche2-candidat --volet v1a-socle --profils B1_DEBUTANT,B3_ATTENTIF,A3_SENTINELLE_SECRET,R33_SANS_TENIR,E1_APPEL,C_HARPIE_SOLO,C_APPEL_PIEGE,C_BATISSEUR_GARDIENS,C_PROTEGE_LIBRE,C_PROTEGE_CYCLE --plans naturel,force --graines 2 --config-json {"tenir_coute_que_coute": false, "deux_presages": true, "coups_d_eclat": false, "harpie_une_proie": true, "piege_sur_demande": true, "protection_gardien": true, "eveil_compte": "PROTEGES", "marqueur_jusqu_a_parade": true} --presage-seuils-json {"#01": [3, 3, 3, 3], "#03": [3, 3, 3, 3], "#05": [3, 3, 3, 3], "#13": [3, 3, 3, 3], "#14": [3, 3, 3, 3], "#15": [3, 3, 3, 3], "#19": [99, 99, 99, 99], "#20": [99, 99, 99, 99], "#29": [99, 99, 99, 99]} --workers 4 --graine 20261229`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Marche 2 (NORMAL, force) : score moyen pondéré | A3_SENTINELLE_SECRET | 37.76 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | A3_SENTINELLE_SECRET | 38.10 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | B1_DEBUTANT | 47.94 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B1_DEBUTANT | 47.89 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | B3_ATTENTIF | 58.78 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B3_ATTENTIF | 58.31 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | C_APPEL_PIEGE | 50.56 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | C_APPEL_PIEGE | 51.12 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | C_BATISSEUR_GARDIENS | 41.95 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | C_BATISSEUR_GARDIENS | 42.22 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | C_HARPIE_SOLO | 40.74 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | C_HARPIE_SOLO | 41.40 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | C_PROTEGE_CYCLE | 50.28 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | C_PROTEGE_CYCLE | 50.41 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | C_PROTEGE_LIBRE | 42.03 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | C_PROTEGE_LIBRE | 42.24 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | E1_APPEL | 39.24 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | E1_APPEL | 39.85 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | R33_SANS_TENIR | 45.52 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R33_SANS_TENIR | 45.66 %, descriptif | 394 parties |

## tir-tir-rem4-mfixe3-lents

31 déc. 2026 · historique · commit `c72d907` · `labo.py marche2-candidat --volet v1a-socle --profils-graines B4_EXPERT:2,B6_ROLLOUT:1 --plans naturel,force --config-json {"tenir_coute_que_coute": false, "deux_presages": true, "coups_d_eclat": false, "harpie_une_proie": true, "piege_sur_demande": true, "protection_gardien": true, "eveil_compte": "PROTEGES", "marqueur_jusqu_a_parade": true} --presage-seuils-json {"#01": [3, 3, 3, 3], "#03": [3, 3, 3, 3], "#05": [3, 3, 3, 3], "#13": [3, 3, 3, 3], "#14": [3, 3, 3, 3], "#15": [3, 3, 3, 3], "#19": [99, 99, 99, 99], "#20": [99, 99, 99, 99], "#29": [99, 99, 99, 99]} --workers 4 --graine 20261229`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Marche 2 (NORMAL, force) : score moyen pondéré | B4_EXPERT | 59.30 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B4_EXPERT | 59.50 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | B6_ROLLOUT | 65.54 %, descriptif | 579 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B6_ROLLOUT | 66.92 %, descriptif | 197 parties |

## tir-tir-rem4-mfixe2-rapides

31 déc. 2026 · historique · commit `c8db8e3` · `labo.py marche2-candidat --volet v1a-socle --profils B1_DEBUTANT,B3_ATTENTIF,A3_SENTINELLE_SECRET,R33_SANS_TENIR,E1_APPEL,C_HARPIE_SOLO,C_APPEL_PIEGE,C_BATISSEUR_GARDIENS,C_PROTEGE_LIBRE,C_PROTEGE_CYCLE --plans naturel,force --graines 2 --config-json {"tenir_coute_que_coute": false, "deux_presages": true, "coups_d_eclat": false, "harpie_une_proie": true, "piege_sur_demande": true, "protection_gardien": true, "eveil_compte": "PROTEGES", "marqueur_jusqu_a_parade": true} --presage-seuils-json {"#01": [2, 2, 2, 2], "#03": [2, 2, 2, 2], "#05": [2, 2, 2, 2], "#13": [2, 2, 2, 2], "#14": [2, 2, 2, 2], "#15": [2, 2, 2, 2], "#19": [99, 99, 99, 99], "#20": [99, 99, 99, 99], "#29": [99, 99, 99, 99]} --workers 4 --graine 20261229`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Marche 2 (NORMAL, force) : score moyen pondéré | A3_SENTINELLE_SECRET | 37.76 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | A3_SENTINELLE_SECRET | 38.10 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | B1_DEBUTANT | 47.94 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B1_DEBUTANT | 47.89 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | B3_ATTENTIF | 61.88 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B3_ATTENTIF | 60.71 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | C_APPEL_PIEGE | 50.56 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | C_APPEL_PIEGE | 51.12 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | C_BATISSEUR_GARDIENS | 41.95 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | C_BATISSEUR_GARDIENS | 42.22 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | C_HARPIE_SOLO | 40.74 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | C_HARPIE_SOLO | 41.40 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | C_PROTEGE_CYCLE | 54.30 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | C_PROTEGE_CYCLE | 54.43 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | C_PROTEGE_LIBRE | 43.72 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | C_PROTEGE_LIBRE | 43.78 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | E1_APPEL | 39.24 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | E1_APPEL | 39.85 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | R33_SANS_TENIR | 45.52 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R33_SANS_TENIR | 45.66 %, descriptif | 394 parties |

## tir-tir-rem4-mfixe2-lents

31 déc. 2026 · historique · commit `2f091b9` · `labo.py marche2-candidat --volet v1a-socle --profils-graines B4_EXPERT:2,B6_ROLLOUT:1 --plans naturel,force --config-json {"tenir_coute_que_coute": false, "deux_presages": true, "coups_d_eclat": false, "harpie_une_proie": true, "piege_sur_demande": true, "protection_gardien": true, "eveil_compte": "PROTEGES", "marqueur_jusqu_a_parade": true} --presage-seuils-json {"#01": [2, 2, 2, 2], "#03": [2, 2, 2, 2], "#05": [2, 2, 2, 2], "#13": [2, 2, 2, 2], "#14": [2, 2, 2, 2], "#15": [2, 2, 2, 2], "#19": [99, 99, 99, 99], "#20": [99, 99, 99, 99], "#29": [99, 99, 99, 99]} --workers 4 --graine 20261229`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Marche 2 (NORMAL, force) : score moyen pondéré | B4_EXPERT | 59.50 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B4_EXPERT | 59.77 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | B6_ROLLOUT | 65.51 %, descriptif | 579 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B6_ROLLOUT | 67.19 %, descriptif | 197 parties |

## tir-tir-rem4-mbase-rapides

31 déc. 2026 · historique · commit `9a98d60` · `labo.py marche2-candidat --volet v1a-socle --profils B1_DEBUTANT,B3_ATTENTIF,A3_SENTINELLE_SECRET,R33_SANS_TENIR,E1_APPEL,C_HARPIE_SOLO,C_APPEL_PIEGE,C_BATISSEUR_GARDIENS,C_PROTEGE_LIBRE,C_PROTEGE_CYCLE --plans naturel,force --graines 2 --config-json {"tenir_coute_que_coute": false, "deux_presages": true, "coups_d_eclat": false, "harpie_une_proie": true, "piege_sur_demande": true, "protection_gardien": true, "marqueur_jusqu_a_parade": true} --presage-seuils-json {"#01": [99, 99, 99, 99], "#03": [99, 99, 99, 99], "#05": [99, 99, 99, 99], "#13": [99, 99, 99, 99], "#14": [99, 99, 99, 99], "#15": [99, 99, 99, 99], "#19": [99, 99, 99, 99], "#20": [99, 99, 99, 99], "#29": [99, 99, 99, 99]} --workers 4 --graine 20261229`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Marche 2 (NORMAL, force) : score moyen pondéré | A3_SENTINELLE_SECRET | 37.76 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | A3_SENTINELLE_SECRET | 38.10 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | B1_DEBUTANT | 47.94 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B1_DEBUTANT | 47.89 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | B3_ATTENTIF | 56.53 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B3_ATTENTIF | 55.84 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | C_APPEL_PIEGE | 50.56 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | C_APPEL_PIEGE | 51.12 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | C_BATISSEUR_GARDIENS | 41.95 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | C_BATISSEUR_GARDIENS | 42.22 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | C_HARPIE_SOLO | 40.74 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | C_HARPIE_SOLO | 41.40 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | C_PROTEGE_CYCLE | 40.84 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | C_PROTEGE_CYCLE | 41.03 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | C_PROTEGE_LIBRE | 41.73 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | C_PROTEGE_LIBRE | 42.00 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | E1_APPEL | 39.24 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | E1_APPEL | 39.85 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | R33_SANS_TENIR | 45.52 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R33_SANS_TENIR | 45.66 %, descriptif | 394 parties |

## tir-tir-rem4-mbase-lents

31 déc. 2026 · historique · commit `698c85e` · `labo.py marche2-candidat --volet v1a-socle --profils-graines B4_EXPERT:2,B6_ROLLOUT:1 --plans naturel,force --config-json {"tenir_coute_que_coute": false, "deux_presages": true, "coups_d_eclat": false, "harpie_une_proie": true, "piege_sur_demande": true, "protection_gardien": true, "marqueur_jusqu_a_parade": true} --presage-seuils-json {"#01": [99, 99, 99, 99], "#03": [99, 99, 99, 99], "#05": [99, 99, 99, 99], "#13": [99, 99, 99, 99], "#14": [99, 99, 99, 99], "#15": [99, 99, 99, 99], "#19": [99, 99, 99, 99], "#20": [99, 99, 99, 99], "#29": [99, 99, 99, 99]} --workers 4 --graine 20261229`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Marche 2 (NORMAL, force) : score moyen pondéré | B4_EXPERT | 59.49 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B4_EXPERT | 59.10 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | B6_ROLLOUT | 65.03 %, descriptif | 579 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B6_ROLLOUT | 67.08 %, descriptif | 197 parties |

## tir-tir-rem4-fixe3-rapides

31 déc. 2026 · historique · commit `cc2e07f` · `labo.py marche2-candidat --volet v1a-socle --profils B1_DEBUTANT,B3_ATTENTIF,A3_SENTINELLE_SECRET,R33_SANS_TENIR,E1_APPEL,C_HARPIE_SOLO,C_APPEL_PIEGE,C_BATISSEUR_GARDIENS,C_PROTEGE_LIBRE,C_PROTEGE_CYCLE --plans naturel,force --graines 2 --config-json {"tenir_coute_que_coute": false, "deux_presages": true, "coups_d_eclat": false, "harpie_une_proie": true, "piege_sur_demande": true, "protection_gardien": true, "eveil_compte": "PROTEGES"} --presage-seuils-json {"#01": [3, 3, 3, 3], "#03": [3, 3, 3, 3], "#05": [3, 3, 3, 3], "#13": [3, 3, 3, 3], "#14": [3, 3, 3, 3], "#15": [3, 3, 3, 3], "#19": [99, 99, 99, 99], "#20": [99, 99, 99, 99], "#29": [99, 99, 99, 99]} --workers 4 --graine 20261229`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Marche 2 (NORMAL, force) : score moyen pondéré | A3_SENTINELLE_SECRET | 37.76 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | A3_SENTINELLE_SECRET | 38.10 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | B1_DEBUTANT | 47.94 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B1_DEBUTANT | 47.89 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | B3_ATTENTIF | 56.98 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B3_ATTENTIF | 56.62 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | C_APPEL_PIEGE | 50.56 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | C_APPEL_PIEGE | 51.12 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | C_BATISSEUR_GARDIENS | 41.95 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | C_BATISSEUR_GARDIENS | 42.22 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | C_HARPIE_SOLO | 40.74 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | C_HARPIE_SOLO | 41.40 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | C_PROTEGE_CYCLE | 50.76 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | C_PROTEGE_CYCLE | 51.11 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | C_PROTEGE_LIBRE | 41.93 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | C_PROTEGE_LIBRE | 42.06 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | E1_APPEL | 39.24 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | E1_APPEL | 39.85 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | R33_SANS_TENIR | 45.52 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R33_SANS_TENIR | 45.66 %, descriptif | 394 parties |

## tir-tir-rem4-fixe3-lents

31 déc. 2026 · historique · commit `7683029` · `labo.py marche2-candidat --volet v1a-socle --profils-graines B4_EXPERT:2,B6_ROLLOUT:1 --plans naturel,force --config-json {"tenir_coute_que_coute": false, "deux_presages": true, "coups_d_eclat": false, "harpie_une_proie": true, "piege_sur_demande": true, "protection_gardien": true, "eveil_compte": "PROTEGES"} --presage-seuils-json {"#01": [3, 3, 3, 3], "#03": [3, 3, 3, 3], "#05": [3, 3, 3, 3], "#13": [3, 3, 3, 3], "#14": [3, 3, 3, 3], "#15": [3, 3, 3, 3], "#19": [99, 99, 99, 99], "#20": [99, 99, 99, 99], "#29": [99, 99, 99, 99]} --workers 4 --graine 20261229`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Marche 2 (NORMAL, force) : score moyen pondéré | B4_EXPERT | 59.24 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B4_EXPERT | 59.38 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | B6_ROLLOUT | 65.22 %, descriptif | 579 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B6_ROLLOUT | 65.22 %, descriptif | 197 parties |

## tir-tir-rem4-fixe2-rapides

31 déc. 2026 · historique · commit `27cd53e` · `labo.py marche2-candidat --volet v1a-socle --profils B1_DEBUTANT,B3_ATTENTIF,A3_SENTINELLE_SECRET,R33_SANS_TENIR,E1_APPEL,C_HARPIE_SOLO,C_APPEL_PIEGE,C_BATISSEUR_GARDIENS,C_PROTEGE_LIBRE,C_PROTEGE_CYCLE --plans naturel,force --graines 2 --config-json {"tenir_coute_que_coute": false, "deux_presages": true, "coups_d_eclat": false, "harpie_une_proie": true, "piege_sur_demande": true, "protection_gardien": true, "eveil_compte": "PROTEGES"} --presage-seuils-json {"#01": [2, 2, 2, 2], "#03": [2, 2, 2, 2], "#05": [2, 2, 2, 2], "#13": [2, 2, 2, 2], "#14": [2, 2, 2, 2], "#15": [2, 2, 2, 2], "#19": [99, 99, 99, 99], "#20": [99, 99, 99, 99], "#29": [99, 99, 99, 99]} --workers 4 --graine 20261229`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Marche 2 (NORMAL, force) : score moyen pondéré | A3_SENTINELLE_SECRET | 37.76 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | A3_SENTINELLE_SECRET | 38.10 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | B1_DEBUTANT | 47.94 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B1_DEBUTANT | 47.89 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | B3_ATTENTIF | 60.18 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B3_ATTENTIF | 59.70 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | C_APPEL_PIEGE | 50.56 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | C_APPEL_PIEGE | 51.12 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | C_BATISSEUR_GARDIENS | 41.95 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | C_BATISSEUR_GARDIENS | 42.22 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | C_HARPIE_SOLO | 40.74 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | C_HARPIE_SOLO | 41.40 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | C_PROTEGE_CYCLE | 55.98 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | C_PROTEGE_CYCLE | 56.12 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | C_PROTEGE_LIBRE | 43.79 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | C_PROTEGE_LIBRE | 44.10 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | E1_APPEL | 39.24 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | E1_APPEL | 39.85 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | R33_SANS_TENIR | 45.52 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R33_SANS_TENIR | 45.66 %, descriptif | 394 parties |

## tir-tir-rem4-fixe2-lents

31 déc. 2026 · historique · commit `12da08c` · `labo.py marche2-candidat --volet v1a-socle --profils-graines B4_EXPERT:2,B6_ROLLOUT:1 --plans naturel,force --config-json {"tenir_coute_que_coute": false, "deux_presages": true, "coups_d_eclat": false, "harpie_une_proie": true, "piege_sur_demande": true, "protection_gardien": true, "eveil_compte": "PROTEGES"} --presage-seuils-json {"#01": [2, 2, 2, 2], "#03": [2, 2, 2, 2], "#05": [2, 2, 2, 2], "#13": [2, 2, 2, 2], "#14": [2, 2, 2, 2], "#15": [2, 2, 2, 2], "#19": [99, 99, 99, 99], "#20": [99, 99, 99, 99], "#29": [99, 99, 99, 99]} --workers 4 --graine 20261229`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Marche 2 (NORMAL, force) : score moyen pondéré | B4_EXPERT | 59.42 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B4_EXPERT | 59.56 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | B6_ROLLOUT | 65.89 %, descriptif | 579 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B6_ROLLOUT | 65.98 %, descriptif | 197 parties |

## tir-tir-rem3b-tout-m1-s60-rapides

31 déc. 2026 · historique · commit `543ce15` · `labo.py marche2-candidat --volet v1a-socle --profils B1_DEBUTANT,B3_ATTENTIF,A3_SENTINELLE_SECRET,R33_SANS_TENIR,E1_APPEL,C_HARPIE_SOLO,C_APPEL_PIEGE,C_BATISSEUR_GARDIENS,C_PROTEGE_LIBRE,C_PROTEGE_CYCLE --plans naturel,force --graines 2 --config-json {"tenir_coute_que_coute": false, "deux_presages": true, "coups_d_eclat": false, "harpie_une_proie": true, "piege_sur_demande": true, "protection_gardien": true, "eveil_compte": "PROTEGES"} --presage-seuils-json {"#01": [2, 3, 4, 5], "#03": [2, 3, 4, 5], "#05": [2, 3, 4, 5], "#13": [2, 3, 4, 5], "#14": [2, 3, 4, 5], "#15": [2, 3, 4, 5], "#19": [6, 7, 8, 8], "#20": [4, 5, 6, 7], "#29": [5, 6, 7, 8]} --workers 4 --graine 20261229`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Marche 2 (NORMAL, force) : score moyen pondéré | A3_SENTINELLE_SECRET | 37.76 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | A3_SENTINELLE_SECRET | 38.10 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | B1_DEBUTANT | 47.94 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B1_DEBUTANT | 47.89 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | B3_ATTENTIF | 57.29 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B3_ATTENTIF | 56.42 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | C_APPEL_PIEGE | 50.56 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | C_APPEL_PIEGE | 51.12 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | C_BATISSEUR_GARDIENS | 41.95 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | C_BATISSEUR_GARDIENS | 42.22 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | C_HARPIE_SOLO | 40.80 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | C_HARPIE_SOLO | 41.44 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | C_PROTEGE_CYCLE | 47.86 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | C_PROTEGE_CYCLE | 48.32 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | C_PROTEGE_LIBRE | 41.69 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | C_PROTEGE_LIBRE | 41.94 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | E1_APPEL | 39.24 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | E1_APPEL | 39.85 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | R33_SANS_TENIR | 45.52 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R33_SANS_TENIR | 45.66 %, descriptif | 394 parties |

## tir-tir-rem3b-tout-m1-s60-lents

31 déc. 2026 · historique · commit `08173cc` · `labo.py marche2-candidat --volet v1a-socle --profils-graines B4_EXPERT:2,B6_ROLLOUT:1 --plans naturel,force --config-json {"tenir_coute_que_coute": false, "deux_presages": true, "coups_d_eclat": false, "harpie_une_proie": true, "piege_sur_demande": true, "protection_gardien": true, "eveil_compte": "PROTEGES"} --presage-seuils-json {"#01": [2, 3, 4, 5], "#03": [2, 3, 4, 5], "#05": [2, 3, 4, 5], "#13": [2, 3, 4, 5], "#14": [2, 3, 4, 5], "#15": [2, 3, 4, 5], "#19": [6, 7, 8, 8], "#20": [4, 5, 6, 7], "#29": [5, 6, 7, 8]} --workers 4 --graine 20261229`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Marche 2 (NORMAL, force) : score moyen pondéré | B4_EXPERT | 59.48 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B4_EXPERT | 59.37 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | B6_ROLLOUT | 66.43 %, descriptif | 579 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B6_ROLLOUT | 67.08 %, descriptif | 197 parties |

## tir-tir-rem3b-tout-0-s70-rapides

31 déc. 2026 · historique · commit `fc8df35` · `labo.py marche2-candidat --volet v1a-socle --profils B1_DEBUTANT,B3_ATTENTIF,A3_SENTINELLE_SECRET,R33_SANS_TENIR,E1_APPEL,C_HARPIE_SOLO,C_APPEL_PIEGE,C_BATISSEUR_GARDIENS,C_PROTEGE_LIBRE,C_PROTEGE_CYCLE --plans naturel,force --graines 2 --config-json {"tenir_coute_que_coute": false, "deux_presages": true, "coups_d_eclat": false, "harpie_une_proie": true, "piege_sur_demande": true, "protection_gardien": true, "eveil_compte": "PROTEGES"} --presage-seuils-json {"#01": [3, 4, 5, 6], "#03": [3, 4, 5, 6], "#05": [3, 4, 5, 6], "#13": [3, 4, 5, 6], "#14": [3, 4, 5, 6], "#15": [3, 4, 5, 6], "#19": [7, 8, 9, 10], "#20": [5, 6, 7, 8], "#29": [5, 7, 8, 10]} --workers 4 --graine 20261229`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Marche 2 (NORMAL, force) : score moyen pondéré | A3_SENTINELLE_SECRET | 37.76 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | A3_SENTINELLE_SECRET | 38.10 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | B1_DEBUTANT | 47.94 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B1_DEBUTANT | 47.89 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | B3_ATTENTIF | 56.34 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B3_ATTENTIF | 55.87 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | C_APPEL_PIEGE | 50.56 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | C_APPEL_PIEGE | 51.12 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | C_BATISSEUR_GARDIENS | 41.95 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | C_BATISSEUR_GARDIENS | 42.22 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | C_HARPIE_SOLO | 40.74 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | C_HARPIE_SOLO | 41.40 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | C_PROTEGE_CYCLE | 44.79 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | C_PROTEGE_CYCLE | 45.03 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | C_PROTEGE_LIBRE | 41.38 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | C_PROTEGE_LIBRE | 41.55 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | E1_APPEL | 39.24 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | E1_APPEL | 39.85 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | R33_SANS_TENIR | 45.52 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R33_SANS_TENIR | 45.66 %, descriptif | 394 parties |

## tir-tir-rem3b-tout-0-s70-lents

31 déc. 2026 · historique · commit `0308025` · `labo.py marche2-candidat --volet v1a-socle --profils-graines B4_EXPERT:2,B6_ROLLOUT:1 --plans naturel,force --config-json {"tenir_coute_que_coute": false, "deux_presages": true, "coups_d_eclat": false, "harpie_une_proie": true, "piege_sur_demande": true, "protection_gardien": true, "eveil_compte": "PROTEGES"} --presage-seuils-json {"#01": [3, 4, 5, 6], "#03": [3, 4, 5, 6], "#05": [3, 4, 5, 6], "#13": [3, 4, 5, 6], "#14": [3, 4, 5, 6], "#15": [3, 4, 5, 6], "#19": [7, 8, 9, 10], "#20": [5, 6, 7, 8], "#29": [5, 7, 8, 10]} --workers 4 --graine 20261229`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Marche 2 (NORMAL, force) : score moyen pondéré | B4_EXPERT | 59.28 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B4_EXPERT | 59.05 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | B6_ROLLOUT | 65.97 %, descriptif | 579 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B6_ROLLOUT | 66.13 %, descriptif | 197 parties |

## tir-tir-rem3b-tout-0-s60-rapides

31 déc. 2026 · historique · commit `de6984c` · `labo.py marche2-candidat --volet v1a-socle --profils B1_DEBUTANT,B3_ATTENTIF,A3_SENTINELLE_SECRET,R33_SANS_TENIR,E1_APPEL,C_HARPIE_SOLO,C_APPEL_PIEGE,C_BATISSEUR_GARDIENS,C_PROTEGE_LIBRE,C_PROTEGE_CYCLE --plans naturel,force --graines 2 --config-json {"tenir_coute_que_coute": false, "deux_presages": true, "coups_d_eclat": false, "harpie_une_proie": true, "piege_sur_demande": true, "protection_gardien": true, "eveil_compte": "PROTEGES"} --presage-seuils-json {"#01": [3, 4, 5, 6], "#03": [3, 4, 5, 6], "#05": [3, 4, 5, 6], "#13": [3, 4, 5, 6], "#14": [3, 4, 5, 6], "#15": [3, 4, 5, 6], "#19": [6, 7, 8, 8], "#20": [4, 5, 6, 7], "#29": [5, 6, 7, 8]} --workers 4 --graine 20261229`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Marche 2 (NORMAL, force) : score moyen pondéré | A3_SENTINELLE_SECRET | 37.76 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | A3_SENTINELLE_SECRET | 38.10 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | B1_DEBUTANT | 47.94 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B1_DEBUTANT | 47.89 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | B3_ATTENTIF | 56.48 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B3_ATTENTIF | 55.91 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | C_APPEL_PIEGE | 50.56 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | C_APPEL_PIEGE | 51.12 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | C_BATISSEUR_GARDIENS | 41.95 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | C_BATISSEUR_GARDIENS | 42.22 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | C_HARPIE_SOLO | 40.80 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | C_HARPIE_SOLO | 41.44 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | C_PROTEGE_CYCLE | 44.79 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | C_PROTEGE_CYCLE | 45.03 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | C_PROTEGE_LIBRE | 41.38 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | C_PROTEGE_LIBRE | 41.55 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | E1_APPEL | 39.24 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | E1_APPEL | 39.85 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | R33_SANS_TENIR | 45.52 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R33_SANS_TENIR | 45.66 %, descriptif | 394 parties |

## tir-tir-rem3b-tout-0-s60-lents

31 déc. 2026 · historique · commit `b328d78` · `labo.py marche2-candidat --volet v1a-socle --profils-graines B4_EXPERT:2,B6_ROLLOUT:1 --plans naturel,force --config-json {"tenir_coute_que_coute": false, "deux_presages": true, "coups_d_eclat": false, "harpie_une_proie": true, "piege_sur_demande": true, "protection_gardien": true, "eveil_compte": "PROTEGES"} --presage-seuils-json {"#01": [3, 4, 5, 6], "#03": [3, 4, 5, 6], "#05": [3, 4, 5, 6], "#13": [3, 4, 5, 6], "#14": [3, 4, 5, 6], "#15": [3, 4, 5, 6], "#19": [6, 7, 8, 8], "#20": [4, 5, 6, 7], "#29": [5, 6, 7, 8]} --workers 4 --graine 20261229`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Marche 2 (NORMAL, force) : score moyen pondéré | B4_EXPERT | 59.50 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B4_EXPERT | 59.24 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | B6_ROLLOUT | 66.41 %, descriptif | 579 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B6_ROLLOUT | 67.11 %, descriptif | 197 parties |

## tir-tir-rem3b-sommeil-70-rapides

31 déc. 2026 · historique · commit `1600447` · `labo.py marche2-candidat --volet v1a-socle --profils B1_DEBUTANT,B3_ATTENTIF,A3_SENTINELLE_SECRET,R33_SANS_TENIR,E1_APPEL,C_HARPIE_SOLO,C_APPEL_PIEGE,C_BATISSEUR_GARDIENS,C_PROTEGE_LIBRE,C_PROTEGE_CYCLE --plans naturel,force --graines 2 --config-json {"tenir_coute_que_coute": false, "deux_presages": true, "coups_d_eclat": false, "harpie_une_proie": true, "piege_sur_demande": true} --presage-seuils-json {"#01": [99, 99, 99, 99], "#03": [99, 99, 99, 99], "#05": [99, 99, 99, 99], "#13": [99, 99, 99, 99], "#14": [99, 99, 99, 99], "#15": [99, 99, 99, 99], "#19": [7, 8, 9, 10], "#20": [5, 6, 7, 8], "#29": [5, 7, 8, 10]} --workers 4 --graine 20261229`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Marche 2 (NORMAL, force) : score moyen pondéré | A3_SENTINELLE_SECRET | 37.76 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | A3_SENTINELLE_SECRET | 38.10 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | B1_DEBUTANT | 47.94 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B1_DEBUTANT | 47.89 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | B3_ATTENTIF | 56.45 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B3_ATTENTIF | 55.56 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | C_APPEL_PIEGE | 50.56 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | C_APPEL_PIEGE | 51.12 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | C_BATISSEUR_GARDIENS | 41.95 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | C_BATISSEUR_GARDIENS | 42.22 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | C_HARPIE_SOLO | 40.74 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | C_HARPIE_SOLO | 41.40 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | C_PROTEGE_CYCLE | 41.95 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | C_PROTEGE_CYCLE | 42.22 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | C_PROTEGE_LIBRE | 41.95 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | C_PROTEGE_LIBRE | 42.22 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | E1_APPEL | 39.24 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | E1_APPEL | 39.85 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | R33_SANS_TENIR | 45.52 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R33_SANS_TENIR | 45.66 %, descriptif | 394 parties |

## tir-tir-rem3b-sommeil-70-lents

31 déc. 2026 · historique · commit `ef21f0e` · `labo.py marche2-candidat --volet v1a-socle --profils-graines B4_EXPERT:2,B6_ROLLOUT:1 --plans naturel,force --config-json {"tenir_coute_que_coute": false, "deux_presages": true, "coups_d_eclat": false, "harpie_une_proie": true, "piege_sur_demande": true} --presage-seuils-json {"#01": [99, 99, 99, 99], "#03": [99, 99, 99, 99], "#05": [99, 99, 99, 99], "#13": [99, 99, 99, 99], "#14": [99, 99, 99, 99], "#15": [99, 99, 99, 99], "#19": [7, 8, 9, 10], "#20": [5, 6, 7, 8], "#29": [5, 7, 8, 10]} --workers 4 --graine 20261229`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Marche 2 (NORMAL, force) : score moyen pondéré | B4_EXPERT | 59.39 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B4_EXPERT | 59.10 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | B6_ROLLOUT | 66.85 %, descriptif | 579 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B6_ROLLOUT | 67.62 %, descriptif | 197 parties |

## tir-tir-rem3b-sommeil-60-rapides

31 déc. 2026 · historique · commit `c739151` · `labo.py marche2-candidat --volet v1a-socle --profils B1_DEBUTANT,B3_ATTENTIF,A3_SENTINELLE_SECRET,R33_SANS_TENIR,E1_APPEL,C_HARPIE_SOLO,C_APPEL_PIEGE,C_BATISSEUR_GARDIENS,C_PROTEGE_LIBRE,C_PROTEGE_CYCLE --plans naturel,force --graines 2 --config-json {"tenir_coute_que_coute": false, "deux_presages": true, "coups_d_eclat": false, "harpie_une_proie": true, "piege_sur_demande": true} --presage-seuils-json {"#01": [99, 99, 99, 99], "#03": [99, 99, 99, 99], "#05": [99, 99, 99, 99], "#13": [99, 99, 99, 99], "#14": [99, 99, 99, 99], "#15": [99, 99, 99, 99], "#19": [6, 7, 8, 8], "#20": [4, 5, 6, 7], "#29": [5, 6, 7, 8]} --workers 4 --graine 20261229`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Marche 2 (NORMAL, force) : score moyen pondéré | A3_SENTINELLE_SECRET | 37.76 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | A3_SENTINELLE_SECRET | 38.10 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | B1_DEBUTANT | 47.94 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B1_DEBUTANT | 47.89 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | B3_ATTENTIF | 56.55 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B3_ATTENTIF | 55.65 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | C_APPEL_PIEGE | 50.56 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | C_APPEL_PIEGE | 51.12 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | C_BATISSEUR_GARDIENS | 41.95 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | C_BATISSEUR_GARDIENS | 42.22 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | C_HARPIE_SOLO | 40.80 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | C_HARPIE_SOLO | 41.44 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | C_PROTEGE_CYCLE | 41.95 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | C_PROTEGE_CYCLE | 42.22 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | C_PROTEGE_LIBRE | 41.95 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | C_PROTEGE_LIBRE | 42.22 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | E1_APPEL | 39.24 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | E1_APPEL | 39.85 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | R33_SANS_TENIR | 45.52 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R33_SANS_TENIR | 45.66 %, descriptif | 394 parties |

## tir-tir-rem3b-sommeil-60-lents

31 déc. 2026 · historique · commit `c22829c` · `labo.py marche2-candidat --volet v1a-socle --profils-graines B4_EXPERT:2,B6_ROLLOUT:1 --plans naturel,force --config-json {"tenir_coute_que_coute": false, "deux_presages": true, "coups_d_eclat": false, "harpie_une_proie": true, "piege_sur_demande": true} --presage-seuils-json {"#01": [99, 99, 99, 99], "#03": [99, 99, 99, 99], "#05": [99, 99, 99, 99], "#13": [99, 99, 99, 99], "#14": [99, 99, 99, 99], "#15": [99, 99, 99, 99], "#19": [6, 7, 8, 8], "#20": [4, 5, 6, 7], "#29": [5, 6, 7, 8]} --workers 4 --graine 20261229`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Marche 2 (NORMAL, force) : score moyen pondéré | B4_EXPERT | 59.63 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B4_EXPERT | 59.21 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | B6_ROLLOUT | 66.72 %, descriptif | 579 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B6_ROLLOUT | 68.36 %, descriptif | 197 parties |

## tir-tir-rem3b-sans-jumelle-rapides

31 déc. 2026 · historique · commit `903e415` · `labo.py marche2-candidat --volet v1a-socle --profils B1_DEBUTANT,B3_ATTENTIF,A3_SENTINELLE_SECRET,R33_SANS_TENIR,E1_APPEL,C_HARPIE_SOLO,C_APPEL_PIEGE,C_BATISSEUR_GARDIENS,C_PROTEGE_LIBRE,C_PROTEGE_CYCLE --plans naturel,force --graines 2 --config-json {"tenir_coute_que_coute": false, "deux_presages": true, "coups_d_eclat": false, "harpie_une_proie": true, "piege_sur_demande": true, "protection_gardien": true, "eveil_compte": "PROTEGES", "jumelle_cran": false} --presage-seuils-json {"#01": [3, 4, 5, 6], "#03": [3, 4, 5, 6], "#05": [3, 4, 5, 6], "#13": [3, 4, 5, 6], "#14": [3, 4, 5, 6], "#15": [3, 4, 5, 6], "#19": [6, 7, 8, 8], "#20": [4, 5, 6, 7], "#29": [5, 6, 7, 8]} --workers 4 --graine 20261229`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Marche 2 (NORMAL, force) : score moyen pondéré | A3_SENTINELLE_SECRET | 37.76 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | A3_SENTINELLE_SECRET | 38.10 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | B1_DEBUTANT | 47.94 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B1_DEBUTANT | 47.89 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | B3_ATTENTIF | 56.36 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B3_ATTENTIF | 55.79 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | C_APPEL_PIEGE | 50.56 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | C_APPEL_PIEGE | 51.12 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | C_BATISSEUR_GARDIENS | 41.95 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | C_BATISSEUR_GARDIENS | 42.22 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | C_HARPIE_SOLO | 40.80 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | C_HARPIE_SOLO | 41.44 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | C_PROTEGE_CYCLE | 44.79 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | C_PROTEGE_CYCLE | 45.03 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | C_PROTEGE_LIBRE | 41.38 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | C_PROTEGE_LIBRE | 41.55 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | E1_APPEL | 39.24 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | E1_APPEL | 39.85 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | R33_SANS_TENIR | 45.52 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R33_SANS_TENIR | 45.66 %, descriptif | 394 parties |

## tir-tir-rem3b-sans-jumelle-lents

31 déc. 2026 · historique · commit `9314341` · `labo.py marche2-candidat --volet v1a-socle --profils-graines B4_EXPERT:2,B6_ROLLOUT:1 --plans naturel,force --config-json {"tenir_coute_que_coute": false, "deux_presages": true, "coups_d_eclat": false, "harpie_une_proie": true, "piege_sur_demande": true, "protection_gardien": true, "eveil_compte": "PROTEGES", "jumelle_cran": false} --presage-seuils-json {"#01": [3, 4, 5, 6], "#03": [3, 4, 5, 6], "#05": [3, 4, 5, 6], "#13": [3, 4, 5, 6], "#14": [3, 4, 5, 6], "#15": [3, 4, 5, 6], "#19": [6, 7, 8, 8], "#20": [4, 5, 6, 7], "#29": [5, 6, 7, 8]} --workers 4 --graine 20261229`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Marche 2 (NORMAL, force) : score moyen pondéré | B4_EXPERT | 59.42 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B4_EXPERT | 59.15 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | B6_ROLLOUT | 66.36 %, descriptif | 579 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B6_ROLLOUT | 66.71 %, descriptif | 197 parties |

## tir-tir-rem3b-ref-rapides

31 déc. 2026 · historique · commit `54d6961` · `labo.py marche2-candidat --volet v1a-socle --profils B1_DEBUTANT,B3_ATTENTIF,A3_SENTINELLE_SECRET,R33_SANS_TENIR,E1_APPEL,C_HARPIE_SOLO,C_APPEL_PIEGE,C_BATISSEUR_GARDIENS,C_PROTEGE_LIBRE,C_PROTEGE_CYCLE --plans naturel,force --graines 2 --config-json {"tenir_coute_que_coute": false, "deux_presages": true, "coups_d_eclat": false, "harpie_une_proie": true, "piege_sur_demande": true} --presage-seuils-json {"#01": [99, 99, 99, 99], "#03": [99, 99, 99, 99], "#05": [99, 99, 99, 99], "#13": [99, 99, 99, 99], "#14": [99, 99, 99, 99], "#15": [99, 99, 99, 99], "#19": [99, 99, 99, 99], "#20": [99, 99, 99, 99], "#29": [99, 99, 99, 99]} --workers 4 --graine 20261229`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Marche 2 (NORMAL, force) : score moyen pondéré | A3_SENTINELLE_SECRET | 37.76 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | A3_SENTINELLE_SECRET | 38.10 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | B1_DEBUTANT | 47.94 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B1_DEBUTANT | 47.89 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | B3_ATTENTIF | 56.41 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B3_ATTENTIF | 55.47 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | C_APPEL_PIEGE | 50.56 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | C_APPEL_PIEGE | 51.12 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | C_BATISSEUR_GARDIENS | 41.95 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | C_BATISSEUR_GARDIENS | 42.22 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | C_HARPIE_SOLO | 40.74 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | C_HARPIE_SOLO | 41.40 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | C_PROTEGE_CYCLE | 41.95 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | C_PROTEGE_CYCLE | 42.22 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | C_PROTEGE_LIBRE | 41.95 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | C_PROTEGE_LIBRE | 42.22 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | E1_APPEL | 39.24 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | E1_APPEL | 39.85 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | R33_SANS_TENIR | 45.52 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R33_SANS_TENIR | 45.66 %, descriptif | 394 parties |

## tir-tir-rem3b-ref-lents

31 déc. 2026 · historique · commit `918e4f5` · `labo.py marche2-candidat --volet v1a-socle --profils-graines B4_EXPERT:2,B6_ROLLOUT:1 --plans naturel,force --config-json {"tenir_coute_que_coute": false, "deux_presages": true, "coups_d_eclat": false, "harpie_une_proie": true, "piege_sur_demande": true} --presage-seuils-json {"#01": [99, 99, 99, 99], "#03": [99, 99, 99, 99], "#05": [99, 99, 99, 99], "#13": [99, 99, 99, 99], "#14": [99, 99, 99, 99], "#15": [99, 99, 99, 99], "#19": [99, 99, 99, 99], "#20": [99, 99, 99, 99], "#29": [99, 99, 99, 99]} --workers 4 --graine 20261229`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Marche 2 (NORMAL, force) : score moyen pondéré | B4_EXPERT | 59.44 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B4_EXPERT | 59.26 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | B6_ROLLOUT | 65.63 %, descriptif | 579 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B6_ROLLOUT | 66.64 %, descriptif | 197 parties |

## tir-tir-rem3b-insectes-p1-rapides

31 déc. 2026 · historique · commit `da56cfd` · `labo.py marche2-candidat --volet v1a-socle --profils B1_DEBUTANT,B3_ATTENTIF,A3_SENTINELLE_SECRET,R33_SANS_TENIR,E1_APPEL,C_HARPIE_SOLO,C_APPEL_PIEGE,C_BATISSEUR_GARDIENS,C_PROTEGE_LIBRE,C_PROTEGE_CYCLE --plans naturel,force --graines 2 --config-json {"tenir_coute_que_coute": false, "deux_presages": true, "coups_d_eclat": false, "harpie_une_proie": true, "piege_sur_demande": true, "protection_gardien": true, "eveil_compte": "PROTEGES", "eveil_insectes": true} --presage-seuils-json {"#01": [4, 5, 6, 7], "#03": [4, 5, 6, 7], "#05": [4, 5, 6, 7], "#13": [4, 5, 6, 7], "#14": [4, 5, 6, 7], "#15": [4, 5, 6, 7], "#19": [99, 99, 99, 99], "#20": [99, 99, 99, 99], "#29": [99, 99, 99, 99]} --workers 4 --graine 20261229`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Marche 2 (NORMAL, force) : score moyen pondéré | A3_SENTINELLE_SECRET | 37.76 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | A3_SENTINELLE_SECRET | 38.10 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | B1_DEBUTANT | 47.94 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B1_DEBUTANT | 47.89 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | B3_ATTENTIF | 56.34 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B3_ATTENTIF | 55.63 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | C_APPEL_PIEGE | 50.56 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | C_APPEL_PIEGE | 51.12 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | C_BATISSEUR_GARDIENS | 41.95 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | C_BATISSEUR_GARDIENS | 42.22 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | C_HARPIE_SOLO | 40.74 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | C_HARPIE_SOLO | 41.40 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | C_PROTEGE_CYCLE | 43.99 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | C_PROTEGE_CYCLE | 44.14 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | C_PROTEGE_LIBRE | 41.35 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | C_PROTEGE_LIBRE | 41.55 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | E1_APPEL | 39.24 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | E1_APPEL | 39.85 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | R33_SANS_TENIR | 45.52 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R33_SANS_TENIR | 45.66 %, descriptif | 394 parties |

## tir-tir-rem3b-insectes-p1-lents

31 déc. 2026 · historique · commit `bdacdd7` · `labo.py marche2-candidat --volet v1a-socle --profils-graines B4_EXPERT:2,B6_ROLLOUT:1 --plans naturel,force --config-json {"tenir_coute_que_coute": false, "deux_presages": true, "coups_d_eclat": false, "harpie_une_proie": true, "piege_sur_demande": true, "protection_gardien": true, "eveil_compte": "PROTEGES", "eveil_insectes": true} --presage-seuils-json {"#01": [4, 5, 6, 7], "#03": [4, 5, 6, 7], "#05": [4, 5, 6, 7], "#13": [4, 5, 6, 7], "#14": [4, 5, 6, 7], "#15": [4, 5, 6, 7], "#19": [99, 99, 99, 99], "#20": [99, 99, 99, 99], "#29": [99, 99, 99, 99]} --workers 4 --graine 20261229`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Marche 2 (NORMAL, force) : score moyen pondéré | B4_EXPERT | 59.26 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B4_EXPERT | 58.97 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | B6_ROLLOUT | 65.78 %, descriptif | 579 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B6_ROLLOUT | 65.87 %, descriptif | 197 parties |

## tir-tir-rem3b-insectes-0-rapides

31 déc. 2026 · historique · commit `e72ba61` · `labo.py marche2-candidat --volet v1a-socle --profils B1_DEBUTANT,B3_ATTENTIF,A3_SENTINELLE_SECRET,R33_SANS_TENIR,E1_APPEL,C_HARPIE_SOLO,C_APPEL_PIEGE,C_BATISSEUR_GARDIENS,C_PROTEGE_LIBRE,C_PROTEGE_CYCLE --plans naturel,force --graines 2 --config-json {"tenir_coute_que_coute": false, "deux_presages": true, "coups_d_eclat": false, "harpie_une_proie": true, "piege_sur_demande": true, "protection_gardien": true, "eveil_compte": "PROTEGES", "eveil_insectes": true} --presage-seuils-json {"#01": [3, 4, 5, 6], "#03": [3, 4, 5, 6], "#05": [3, 4, 5, 6], "#13": [3, 4, 5, 6], "#14": [3, 4, 5, 6], "#15": [3, 4, 5, 6], "#19": [99, 99, 99, 99], "#20": [99, 99, 99, 99], "#29": [99, 99, 99, 99]} --workers 4 --graine 20261229`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Marche 2 (NORMAL, force) : score moyen pondéré | A3_SENTINELLE_SECRET | 37.76 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | A3_SENTINELLE_SECRET | 38.10 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | B1_DEBUTANT | 47.94 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B1_DEBUTANT | 47.89 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | B3_ATTENTIF | 56.79 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B3_ATTENTIF | 56.06 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | C_APPEL_PIEGE | 50.56 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | C_APPEL_PIEGE | 51.12 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | C_BATISSEUR_GARDIENS | 41.95 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | C_BATISSEUR_GARDIENS | 42.22 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | C_HARPIE_SOLO | 40.74 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | C_HARPIE_SOLO | 41.40 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | C_PROTEGE_CYCLE | 46.75 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | C_PROTEGE_CYCLE | 46.48 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | C_PROTEGE_LIBRE | 41.52 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | C_PROTEGE_LIBRE | 41.65 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | E1_APPEL | 39.24 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | E1_APPEL | 39.85 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | R33_SANS_TENIR | 45.52 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R33_SANS_TENIR | 45.66 %, descriptif | 394 parties |

## tir-tir-rem3b-insectes-0-lents

31 déc. 2026 · historique · commit `cde1b8e` · `labo.py marche2-candidat --volet v1a-socle --profils-graines B4_EXPERT:2,B6_ROLLOUT:1 --plans naturel,force --config-json {"tenir_coute_que_coute": false, "deux_presages": true, "coups_d_eclat": false, "harpie_une_proie": true, "piege_sur_demande": true, "protection_gardien": true, "eveil_compte": "PROTEGES", "eveil_insectes": true} --presage-seuils-json {"#01": [3, 4, 5, 6], "#03": [3, 4, 5, 6], "#05": [3, 4, 5, 6], "#13": [3, 4, 5, 6], "#14": [3, 4, 5, 6], "#15": [3, 4, 5, 6], "#19": [99, 99, 99, 99], "#20": [99, 99, 99, 99], "#29": [99, 99, 99, 99]} --workers 4 --graine 20261229`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Marche 2 (NORMAL, force) : score moyen pondéré | B4_EXPERT | 59.33 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B4_EXPERT | 58.81 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | B6_ROLLOUT | 65.84 %, descriptif | 579 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B6_ROLLOUT | 65.89 %, descriptif | 197 parties |

## tir-tir-rem3b-eveil-p1-rapides

31 déc. 2026 · historique · commit `96700a9` · `labo.py marche2-candidat --volet v1a-socle --profils B1_DEBUTANT,B3_ATTENTIF,A3_SENTINELLE_SECRET,R33_SANS_TENIR,E1_APPEL,C_HARPIE_SOLO,C_APPEL_PIEGE,C_BATISSEUR_GARDIENS,C_PROTEGE_LIBRE,C_PROTEGE_CYCLE --plans naturel,force --graines 2 --config-json {"tenir_coute_que_coute": false, "deux_presages": true, "coups_d_eclat": false, "harpie_une_proie": true, "piege_sur_demande": true, "protection_gardien": true, "eveil_compte": "PROTEGES"} --presage-seuils-json {"#01": [4, 5, 6, 7], "#03": [4, 5, 6, 7], "#05": [4, 5, 6, 7], "#13": [4, 5, 6, 7], "#14": [4, 5, 6, 7], "#15": [4, 5, 6, 7], "#19": [99, 99, 99, 99], "#20": [99, 99, 99, 99], "#29": [99, 99, 99, 99]} --workers 4 --graine 20261229`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Marche 2 (NORMAL, force) : score moyen pondéré | A3_SENTINELLE_SECRET | 37.76 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | A3_SENTINELLE_SECRET | 38.10 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | B1_DEBUTANT | 47.94 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B1_DEBUTANT | 47.89 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | B3_ATTENTIF | 56.17 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B3_ATTENTIF | 55.60 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | C_APPEL_PIEGE | 50.56 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | C_APPEL_PIEGE | 51.12 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | C_BATISSEUR_GARDIENS | 41.95 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | C_BATISSEUR_GARDIENS | 42.22 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | C_HARPIE_SOLO | 40.74 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | C_HARPIE_SOLO | 41.40 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | C_PROTEGE_CYCLE | 42.72 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | C_PROTEGE_CYCLE | 42.90 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | C_PROTEGE_LIBRE | 41.29 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | C_PROTEGE_LIBRE | 41.55 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | E1_APPEL | 39.24 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | E1_APPEL | 39.85 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | R33_SANS_TENIR | 45.52 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R33_SANS_TENIR | 45.66 %, descriptif | 394 parties |

## tir-tir-rem3b-eveil-p1-lents

31 déc. 2026 · historique · commit `c374ded` · `labo.py marche2-candidat --volet v1a-socle --profils-graines B4_EXPERT:2,B6_ROLLOUT:1 --plans naturel,force --config-json {"tenir_coute_que_coute": false, "deux_presages": true, "coups_d_eclat": false, "harpie_une_proie": true, "piege_sur_demande": true, "protection_gardien": true, "eveil_compte": "PROTEGES"} --presage-seuils-json {"#01": [4, 5, 6, 7], "#03": [4, 5, 6, 7], "#05": [4, 5, 6, 7], "#13": [4, 5, 6, 7], "#14": [4, 5, 6, 7], "#15": [4, 5, 6, 7], "#19": [99, 99, 99, 99], "#20": [99, 99, 99, 99], "#29": [99, 99, 99, 99]} --workers 4 --graine 20261229`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Marche 2 (NORMAL, force) : score moyen pondéré | B4_EXPERT | 59.37 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B4_EXPERT | 59.28 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | B6_ROLLOUT | 65.52 %, descriptif | 579 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B6_ROLLOUT | 65.33 %, descriptif | 197 parties |

## tir-tir-rem3b-eveil-m1-rapides

31 déc. 2026 · historique · commit `6fed30e` · `labo.py marche2-candidat --volet v1a-socle --profils B1_DEBUTANT,B3_ATTENTIF,A3_SENTINELLE_SECRET,R33_SANS_TENIR,E1_APPEL,C_HARPIE_SOLO,C_APPEL_PIEGE,C_BATISSEUR_GARDIENS,C_PROTEGE_LIBRE,C_PROTEGE_CYCLE --plans naturel,force --graines 2 --config-json {"tenir_coute_que_coute": false, "deux_presages": true, "coups_d_eclat": false, "harpie_une_proie": true, "piege_sur_demande": true, "protection_gardien": true, "eveil_compte": "PROTEGES"} --presage-seuils-json {"#01": [2, 3, 4, 5], "#03": [2, 3, 4, 5], "#05": [2, 3, 4, 5], "#13": [2, 3, 4, 5], "#14": [2, 3, 4, 5], "#15": [2, 3, 4, 5], "#19": [99, 99, 99, 99], "#20": [99, 99, 99, 99], "#29": [99, 99, 99, 99]} --workers 4 --graine 20261229`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Marche 2 (NORMAL, force) : score moyen pondéré | A3_SENTINELLE_SECRET | 37.76 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | A3_SENTINELLE_SECRET | 38.10 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | B1_DEBUTANT | 47.94 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B1_DEBUTANT | 47.89 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | B3_ATTENTIF | 57.12 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B3_ATTENTIF | 56.29 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | C_APPEL_PIEGE | 50.56 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | C_APPEL_PIEGE | 51.12 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | C_BATISSEUR_GARDIENS | 41.95 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | C_BATISSEUR_GARDIENS | 42.22 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | C_HARPIE_SOLO | 40.74 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | C_HARPIE_SOLO | 41.40 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | C_PROTEGE_CYCLE | 47.86 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | C_PROTEGE_CYCLE | 48.32 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | C_PROTEGE_LIBRE | 41.69 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | C_PROTEGE_LIBRE | 41.94 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | E1_APPEL | 39.24 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | E1_APPEL | 39.85 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | R33_SANS_TENIR | 45.52 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R33_SANS_TENIR | 45.66 %, descriptif | 394 parties |

## tir-tir-rem3b-eveil-m1-lents

31 déc. 2026 · historique · commit `bce7726` · `labo.py marche2-candidat --volet v1a-socle --profils-graines B4_EXPERT:2,B6_ROLLOUT:1 --plans naturel,force --config-json {"tenir_coute_que_coute": false, "deux_presages": true, "coups_d_eclat": false, "harpie_une_proie": true, "piege_sur_demande": true, "protection_gardien": true, "eveil_compte": "PROTEGES"} --presage-seuils-json {"#01": [2, 3, 4, 5], "#03": [2, 3, 4, 5], "#05": [2, 3, 4, 5], "#13": [2, 3, 4, 5], "#14": [2, 3, 4, 5], "#15": [2, 3, 4, 5], "#19": [99, 99, 99, 99], "#20": [99, 99, 99, 99], "#29": [99, 99, 99, 99]} --workers 4 --graine 20261229`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Marche 2 (NORMAL, force) : score moyen pondéré | B4_EXPERT | 59.34 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B4_EXPERT | 59.39 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | B6_ROLLOUT | 65.54 %, descriptif | 579 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B6_ROLLOUT | 65.29 %, descriptif | 197 parties |

## tir-tir-rem3b-eveil-0-rapides

31 déc. 2026 · historique · commit `58626ab` · `labo.py marche2-candidat --volet v1a-socle --profils B1_DEBUTANT,B3_ATTENTIF,A3_SENTINELLE_SECRET,R33_SANS_TENIR,E1_APPEL,C_HARPIE_SOLO,C_APPEL_PIEGE,C_BATISSEUR_GARDIENS,C_PROTEGE_LIBRE,C_PROTEGE_CYCLE --plans naturel,force --graines 2 --config-json {"tenir_coute_que_coute": false, "deux_presages": true, "coups_d_eclat": false, "harpie_une_proie": true, "piege_sur_demande": true, "protection_gardien": true, "eveil_compte": "PROTEGES"} --presage-seuils-json {"#01": [3, 4, 5, 6], "#03": [3, 4, 5, 6], "#05": [3, 4, 5, 6], "#13": [3, 4, 5, 6], "#14": [3, 4, 5, 6], "#15": [3, 4, 5, 6], "#19": [99, 99, 99, 99], "#20": [99, 99, 99, 99], "#29": [99, 99, 99, 99]} --workers 4 --graine 20261229`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Marche 2 (NORMAL, force) : score moyen pondéré | A3_SENTINELLE_SECRET | 37.76 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | A3_SENTINELLE_SECRET | 38.10 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | B1_DEBUTANT | 47.94 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B1_DEBUTANT | 47.89 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | B3_ATTENTIF | 56.30 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B3_ATTENTIF | 55.78 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | C_APPEL_PIEGE | 50.56 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | C_APPEL_PIEGE | 51.12 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | C_BATISSEUR_GARDIENS | 41.95 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | C_BATISSEUR_GARDIENS | 42.22 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | C_HARPIE_SOLO | 40.74 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | C_HARPIE_SOLO | 41.40 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | C_PROTEGE_CYCLE | 44.79 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | C_PROTEGE_CYCLE | 45.03 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | C_PROTEGE_LIBRE | 41.38 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | C_PROTEGE_LIBRE | 41.55 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | E1_APPEL | 39.24 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | E1_APPEL | 39.85 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | R33_SANS_TENIR | 45.52 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R33_SANS_TENIR | 45.66 %, descriptif | 394 parties |

## tir-tir-rem3b-eveil-0-lents

31 déc. 2026 · historique · commit `6dbeef1` · `labo.py marche2-candidat --volet v1a-socle --profils-graines B4_EXPERT:2,B6_ROLLOUT:1 --plans naturel,force --config-json {"tenir_coute_que_coute": false, "deux_presages": true, "coups_d_eclat": false, "harpie_une_proie": true, "piege_sur_demande": true, "protection_gardien": true, "eveil_compte": "PROTEGES"} --presage-seuils-json {"#01": [3, 4, 5, 6], "#03": [3, 4, 5, 6], "#05": [3, 4, 5, 6], "#13": [3, 4, 5, 6], "#14": [3, 4, 5, 6], "#15": [3, 4, 5, 6], "#19": [99, 99, 99, 99], "#20": [99, 99, 99, 99], "#29": [99, 99, 99, 99]} --workers 4 --graine 20261229`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Marche 2 (NORMAL, force) : score moyen pondéré | B4_EXPERT | 59.38 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B4_EXPERT | 59.25 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | B6_ROLLOUT | 65.50 %, descriptif | 579 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B6_ROLLOUT | 65.34 %, descriptif | 197 parties |

## tir-tir-rem3b-base-rapides

31 déc. 2026 · historique · commit `31cc367` · `labo.py marche2-candidat --volet v1a-socle --profils B1_DEBUTANT,B3_ATTENTIF,A3_SENTINELLE_SECRET,R33_SANS_TENIR,E1_APPEL,C_HARPIE_SOLO,C_APPEL_PIEGE,C_BATISSEUR_GARDIENS,C_PROTEGE_LIBRE,C_PROTEGE_CYCLE --plans naturel,force --graines 2 --config-json {"tenir_coute_que_coute": false, "deux_presages": true, "coups_d_eclat": false, "harpie_une_proie": true, "piege_sur_demande": true, "protection_gardien": true} --presage-seuils-json {"#01": [99, 99, 99, 99], "#03": [99, 99, 99, 99], "#05": [99, 99, 99, 99], "#13": [99, 99, 99, 99], "#14": [99, 99, 99, 99], "#15": [99, 99, 99, 99], "#19": [99, 99, 99, 99], "#20": [99, 99, 99, 99], "#29": [99, 99, 99, 99]} --workers 4 --graine 20261229`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Marche 2 (NORMAL, force) : score moyen pondéré | A3_SENTINELLE_SECRET | 37.76 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | A3_SENTINELLE_SECRET | 38.10 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | B1_DEBUTANT | 47.94 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B1_DEBUTANT | 47.89 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | B3_ATTENTIF | 56.19 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B3_ATTENTIF | 55.55 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | C_APPEL_PIEGE | 50.56 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | C_APPEL_PIEGE | 51.12 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | C_BATISSEUR_GARDIENS | 41.95 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | C_BATISSEUR_GARDIENS | 42.22 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | C_HARPIE_SOLO | 40.74 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | C_HARPIE_SOLO | 41.40 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | C_PROTEGE_CYCLE | 41.06 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | C_PROTEGE_CYCLE | 41.12 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | C_PROTEGE_LIBRE | 41.29 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | C_PROTEGE_LIBRE | 41.55 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | E1_APPEL | 39.24 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | E1_APPEL | 39.85 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | R33_SANS_TENIR | 45.52 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R33_SANS_TENIR | 45.66 %, descriptif | 394 parties |

## tir-tir-rem3b-base-lents

31 déc. 2026 · historique · commit `6215a72` · `labo.py marche2-candidat --volet v1a-socle --profils-graines B4_EXPERT:2,B6_ROLLOUT:1 --plans naturel,force --config-json {"tenir_coute_que_coute": false, "deux_presages": true, "coups_d_eclat": false, "harpie_une_proie": true, "piege_sur_demande": true, "protection_gardien": true} --presage-seuils-json {"#01": [99, 99, 99, 99], "#03": [99, 99, 99, 99], "#05": [99, 99, 99, 99], "#13": [99, 99, 99, 99], "#14": [99, 99, 99, 99], "#15": [99, 99, 99, 99], "#19": [99, 99, 99, 99], "#20": [99, 99, 99, 99], "#29": [99, 99, 99, 99]} --workers 4 --graine 20261229`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Marche 2 (NORMAL, force) : score moyen pondéré | B4_EXPERT | 59.52 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B4_EXPERT | 59.23 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | B6_ROLLOUT | 65.53 %, descriptif | 579 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B6_ROLLOUT | 65.28 %, descriptif | 197 parties |

## tir-tir-rem3-tout-m1-s60-rapides

31 déc. 2026 · historique · commit `e8b2614` · `labo.py marche2-candidat --volet v1a-socle --profils B1_DEBUTANT,B3_ATTENTIF,A3_SENTINELLE_SECRET,R33_SANS_TENIR,E1_APPEL,C_HARPIE_SOLO,C_APPEL_PIEGE,C_BATISSEUR_GARDIENS,C_PROTEGE_LIBRE,C_PROTEGE_CYCLE --plans naturel,force --graines 2 --config-json {"tenir_coute_que_coute": false, "deux_presages": true, "coups_d_eclat": false, "harpie_une_proie": true, "piege_sur_demande": true, "protection_gardien": true, "eveil_compte": "PROTEGES"} --presage-seuils-json {"#01": [2, 3, 4, 5], "#03": [2, 3, 4, 5], "#05": [2, 3, 4, 5], "#13": [2, 3, 4, 5], "#14": [2, 3, 4, 5], "#15": [2, 3, 4, 5], "#19": [6, 7, 8, 8], "#20": [4, 5, 6, 7], "#29": [5, 6, 7, 8]} --workers 4 --graine 20261229`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Marche 2 (NORMAL, force) : score moyen pondéré | A3_SENTINELLE_SECRET | 37.76 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | A3_SENTINELLE_SECRET | 38.10 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | B1_DEBUTANT | 47.94 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B1_DEBUTANT | 47.89 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | B3_ATTENTIF | 57.29 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B3_ATTENTIF | 56.42 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | C_APPEL_PIEGE | 50.56 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | C_APPEL_PIEGE | 51.12 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | C_BATISSEUR_GARDIENS | 41.95 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | C_BATISSEUR_GARDIENS | 42.22 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | C_HARPIE_SOLO | 40.80 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | C_HARPIE_SOLO | 41.44 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | C_PROTEGE_CYCLE | 47.86 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | C_PROTEGE_CYCLE | 48.32 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | C_PROTEGE_LIBRE | 41.69 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | C_PROTEGE_LIBRE | 41.94 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | E1_APPEL | 39.24 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | E1_APPEL | 39.85 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | R33_SANS_TENIR | 45.52 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R33_SANS_TENIR | 45.66 %, descriptif | 394 parties |

## tir-tir-rem3-tout-m1-s60-lents

31 déc. 2026 · historique · commit `2a867c0` · `labo.py marche2-candidat --volet v1a-socle --profils-graines B4_EXPERT:2,B6_ROLLOUT:1 --plans naturel,force --config-json {"tenir_coute_que_coute": false, "deux_presages": true, "coups_d_eclat": false, "harpie_une_proie": true, "piege_sur_demande": true, "protection_gardien": true, "eveil_compte": "PROTEGES"} --presage-seuils-json {"#01": [2, 3, 4, 5], "#03": [2, 3, 4, 5], "#05": [2, 3, 4, 5], "#13": [2, 3, 4, 5], "#14": [2, 3, 4, 5], "#15": [2, 3, 4, 5], "#19": [6, 7, 8, 8], "#20": [4, 5, 6, 7], "#29": [5, 6, 7, 8]} --workers 4 --graine 20261229`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Marche 2 (NORMAL, force) : score moyen pondéré | B4_EXPERT | 59.48 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B4_EXPERT | 59.37 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | B6_ROLLOUT | 66.74 %, descriptif | 579 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B6_ROLLOUT | 68.20 %, descriptif | 197 parties |

## tir-tir-rem3-tout-0-s70-rapides

31 déc. 2026 · historique · commit `3314d2d` · `labo.py marche2-candidat --volet v1a-socle --profils B1_DEBUTANT,B3_ATTENTIF,A3_SENTINELLE_SECRET,R33_SANS_TENIR,E1_APPEL,C_HARPIE_SOLO,C_APPEL_PIEGE,C_BATISSEUR_GARDIENS,C_PROTEGE_LIBRE,C_PROTEGE_CYCLE --plans naturel,force --graines 2 --config-json {"tenir_coute_que_coute": false, "deux_presages": true, "coups_d_eclat": false, "harpie_une_proie": true, "piege_sur_demande": true, "protection_gardien": true, "eveil_compte": "PROTEGES"} --presage-seuils-json {"#01": [3, 4, 5, 6], "#03": [3, 4, 5, 6], "#05": [3, 4, 5, 6], "#13": [3, 4, 5, 6], "#14": [3, 4, 5, 6], "#15": [3, 4, 5, 6], "#19": [7, 8, 9, 10], "#20": [5, 6, 7, 8], "#29": [5, 7, 8, 10]} --workers 4 --graine 20261229`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Marche 2 (NORMAL, force) : score moyen pondéré | A3_SENTINELLE_SECRET | 37.76 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | A3_SENTINELLE_SECRET | 38.10 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | B1_DEBUTANT | 47.94 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B1_DEBUTANT | 47.89 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | B3_ATTENTIF | 56.34 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B3_ATTENTIF | 55.87 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | C_APPEL_PIEGE | 50.56 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | C_APPEL_PIEGE | 51.12 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | C_BATISSEUR_GARDIENS | 41.95 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | C_BATISSEUR_GARDIENS | 42.22 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | C_HARPIE_SOLO | 40.74 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | C_HARPIE_SOLO | 41.40 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | C_PROTEGE_CYCLE | 44.79 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | C_PROTEGE_CYCLE | 45.03 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | C_PROTEGE_LIBRE | 41.38 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | C_PROTEGE_LIBRE | 41.55 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | E1_APPEL | 39.24 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | E1_APPEL | 39.85 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | R33_SANS_TENIR | 45.52 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R33_SANS_TENIR | 45.66 %, descriptif | 394 parties |

## tir-tir-rem3-tout-0-s70-lents

31 déc. 2026 · historique · commit `be51de8` · `labo.py marche2-candidat --volet v1a-socle --profils-graines B4_EXPERT:2,B6_ROLLOUT:1 --plans naturel,force --config-json {"tenir_coute_que_coute": false, "deux_presages": true, "coups_d_eclat": false, "harpie_une_proie": true, "piege_sur_demande": true, "protection_gardien": true, "eveil_compte": "PROTEGES"} --presage-seuils-json {"#01": [3, 4, 5, 6], "#03": [3, 4, 5, 6], "#05": [3, 4, 5, 6], "#13": [3, 4, 5, 6], "#14": [3, 4, 5, 6], "#15": [3, 4, 5, 6], "#19": [7, 8, 9, 10], "#20": [5, 6, 7, 8], "#29": [5, 7, 8, 10]} --workers 4 --graine 20261229`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Marche 2 (NORMAL, force) : score moyen pondéré | B4_EXPERT | 59.28 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B4_EXPERT | 59.05 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | B6_ROLLOUT | 66.88 %, descriptif | 579 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B6_ROLLOUT | 67.53 %, descriptif | 197 parties |

## tir-tir-rem3-tout-0-s60-rapides

31 déc. 2026 · historique · commit `b10194e` · `labo.py marche2-candidat --volet v1a-socle --profils B1_DEBUTANT,B3_ATTENTIF,A3_SENTINELLE_SECRET,R33_SANS_TENIR,E1_APPEL,C_HARPIE_SOLO,C_APPEL_PIEGE,C_BATISSEUR_GARDIENS,C_PROTEGE_LIBRE,C_PROTEGE_CYCLE --plans naturel,force --graines 2 --config-json {"tenir_coute_que_coute": false, "deux_presages": true, "coups_d_eclat": false, "harpie_une_proie": true, "piege_sur_demande": true, "protection_gardien": true, "eveil_compte": "PROTEGES"} --presage-seuils-json {"#01": [3, 4, 5, 6], "#03": [3, 4, 5, 6], "#05": [3, 4, 5, 6], "#13": [3, 4, 5, 6], "#14": [3, 4, 5, 6], "#15": [3, 4, 5, 6], "#19": [6, 7, 8, 8], "#20": [4, 5, 6, 7], "#29": [5, 6, 7, 8]} --workers 4 --graine 20261229`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Marche 2 (NORMAL, force) : score moyen pondéré | A3_SENTINELLE_SECRET | 37.76 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | A3_SENTINELLE_SECRET | 38.10 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | B1_DEBUTANT | 47.94 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B1_DEBUTANT | 47.89 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | B3_ATTENTIF | 56.48 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B3_ATTENTIF | 55.91 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | C_APPEL_PIEGE | 50.56 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | C_APPEL_PIEGE | 51.12 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | C_BATISSEUR_GARDIENS | 41.95 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | C_BATISSEUR_GARDIENS | 42.22 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | C_HARPIE_SOLO | 40.80 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | C_HARPIE_SOLO | 41.44 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | C_PROTEGE_CYCLE | 44.79 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | C_PROTEGE_CYCLE | 45.03 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | C_PROTEGE_LIBRE | 41.38 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | C_PROTEGE_LIBRE | 41.55 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | E1_APPEL | 39.24 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | E1_APPEL | 39.85 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | R33_SANS_TENIR | 45.52 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R33_SANS_TENIR | 45.66 %, descriptif | 394 parties |

## tir-tir-rem3-tout-0-s60-lents

31 déc. 2026 · historique · commit `9536018` · `labo.py marche2-candidat --volet v1a-socle --profils-graines B4_EXPERT:2,B6_ROLLOUT:1 --plans naturel,force --config-json {"tenir_coute_que_coute": false, "deux_presages": true, "coups_d_eclat": false, "harpie_une_proie": true, "piege_sur_demande": true, "protection_gardien": true, "eveil_compte": "PROTEGES"} --presage-seuils-json {"#01": [3, 4, 5, 6], "#03": [3, 4, 5, 6], "#05": [3, 4, 5, 6], "#13": [3, 4, 5, 6], "#14": [3, 4, 5, 6], "#15": [3, 4, 5, 6], "#19": [6, 7, 8, 8], "#20": [4, 5, 6, 7], "#29": [5, 6, 7, 8]} --workers 4 --graine 20261229`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Marche 2 (NORMAL, force) : score moyen pondéré | B4_EXPERT | 59.50 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B4_EXPERT | 59.24 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | B6_ROLLOUT | 66.72 %, descriptif | 579 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B6_ROLLOUT | 68.20 %, descriptif | 197 parties |

## tir-tir-rem3-sommeil-70-rapides

31 déc. 2026 · historique · commit `3daa387` · `labo.py marche2-candidat --volet v1a-socle --profils B1_DEBUTANT,B3_ATTENTIF,A3_SENTINELLE_SECRET,R33_SANS_TENIR,E1_APPEL,C_HARPIE_SOLO,C_APPEL_PIEGE,C_BATISSEUR_GARDIENS,C_PROTEGE_LIBRE,C_PROTEGE_CYCLE --plans naturel,force --graines 2 --config-json {"tenir_coute_que_coute": false, "deux_presages": true, "coups_d_eclat": false, "harpie_une_proie": true, "piege_sur_demande": true} --presage-seuils-json {"#01": [99, 99, 99, 99], "#03": [99, 99, 99, 99], "#05": [99, 99, 99, 99], "#13": [99, 99, 99, 99], "#14": [99, 99, 99, 99], "#15": [99, 99, 99, 99], "#19": [7, 8, 9, 10], "#20": [5, 6, 7, 8], "#29": [5, 7, 8, 10]} --workers 4 --graine 20261229`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Marche 2 (NORMAL, force) : score moyen pondéré | A3_SENTINELLE_SECRET | 37.76 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | A3_SENTINELLE_SECRET | 38.10 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | B1_DEBUTANT | 47.94 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B1_DEBUTANT | 47.89 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | B3_ATTENTIF | 56.45 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B3_ATTENTIF | 55.56 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | C_APPEL_PIEGE | 50.56 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | C_APPEL_PIEGE | 51.12 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | C_BATISSEUR_GARDIENS | 41.95 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | C_BATISSEUR_GARDIENS | 42.22 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | C_HARPIE_SOLO | 40.74 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | C_HARPIE_SOLO | 41.40 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | C_PROTEGE_CYCLE | 41.95 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | C_PROTEGE_CYCLE | 42.22 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | C_PROTEGE_LIBRE | 41.95 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | C_PROTEGE_LIBRE | 42.22 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | E1_APPEL | 39.24 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | E1_APPEL | 39.85 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | R33_SANS_TENIR | 45.52 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R33_SANS_TENIR | 45.66 %, descriptif | 394 parties |

## tir-tir-rem3-sommeil-70-lents

31 déc. 2026 · historique · commit `84b4d0c` · `labo.py marche2-candidat --volet v1a-socle --profils-graines B4_EXPERT:2,B6_ROLLOUT:1 --plans naturel,force --config-json {"tenir_coute_que_coute": false, "deux_presages": true, "coups_d_eclat": false, "harpie_une_proie": true, "piege_sur_demande": true} --presage-seuils-json {"#01": [99, 99, 99, 99], "#03": [99, 99, 99, 99], "#05": [99, 99, 99, 99], "#13": [99, 99, 99, 99], "#14": [99, 99, 99, 99], "#15": [99, 99, 99, 99], "#19": [7, 8, 9, 10], "#20": [5, 6, 7, 8], "#29": [5, 7, 8, 10]} --workers 4 --graine 20261229`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Marche 2 (NORMAL, force) : score moyen pondéré | B4_EXPERT | 59.39 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B4_EXPERT | 59.10 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | B6_ROLLOUT | 66.85 %, descriptif | 579 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B6_ROLLOUT | 67.62 %, descriptif | 197 parties |

## tir-tir-rem3-sommeil-60-rapides

31 déc. 2026 · historique · commit `78f775a` · `labo.py marche2-candidat --volet v1a-socle --profils B1_DEBUTANT,B3_ATTENTIF,A3_SENTINELLE_SECRET,R33_SANS_TENIR,E1_APPEL,C_HARPIE_SOLO,C_APPEL_PIEGE,C_BATISSEUR_GARDIENS,C_PROTEGE_LIBRE,C_PROTEGE_CYCLE --plans naturel,force --graines 2 --config-json {"tenir_coute_que_coute": false, "deux_presages": true, "coups_d_eclat": false, "harpie_une_proie": true, "piege_sur_demande": true} --presage-seuils-json {"#01": [99, 99, 99, 99], "#03": [99, 99, 99, 99], "#05": [99, 99, 99, 99], "#13": [99, 99, 99, 99], "#14": [99, 99, 99, 99], "#15": [99, 99, 99, 99], "#19": [6, 7, 8, 8], "#20": [4, 5, 6, 7], "#29": [5, 6, 7, 8]} --workers 4 --graine 20261229`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Marche 2 (NORMAL, force) : score moyen pondéré | A3_SENTINELLE_SECRET | 37.76 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | A3_SENTINELLE_SECRET | 38.10 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | B1_DEBUTANT | 47.94 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B1_DEBUTANT | 47.89 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | B3_ATTENTIF | 56.55 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B3_ATTENTIF | 55.65 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | C_APPEL_PIEGE | 50.56 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | C_APPEL_PIEGE | 51.12 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | C_BATISSEUR_GARDIENS | 41.95 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | C_BATISSEUR_GARDIENS | 42.22 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | C_HARPIE_SOLO | 40.80 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | C_HARPIE_SOLO | 41.44 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | C_PROTEGE_CYCLE | 41.95 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | C_PROTEGE_CYCLE | 42.22 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | C_PROTEGE_LIBRE | 41.95 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | C_PROTEGE_LIBRE | 42.22 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | E1_APPEL | 39.24 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | E1_APPEL | 39.85 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | R33_SANS_TENIR | 45.52 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R33_SANS_TENIR | 45.66 %, descriptif | 394 parties |

## tir-tir-rem3-sommeil-60-lents

31 déc. 2026 · historique · commit `91a52af` · `labo.py marche2-candidat --volet v1a-socle --profils-graines B4_EXPERT:2,B6_ROLLOUT:1 --plans naturel,force --config-json {"tenir_coute_que_coute": false, "deux_presages": true, "coups_d_eclat": false, "harpie_une_proie": true, "piege_sur_demande": true} --presage-seuils-json {"#01": [99, 99, 99, 99], "#03": [99, 99, 99, 99], "#05": [99, 99, 99, 99], "#13": [99, 99, 99, 99], "#14": [99, 99, 99, 99], "#15": [99, 99, 99, 99], "#19": [6, 7, 8, 8], "#20": [4, 5, 6, 7], "#29": [5, 6, 7, 8]} --workers 4 --graine 20261229`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Marche 2 (NORMAL, force) : score moyen pondéré | B4_EXPERT | 59.63 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B4_EXPERT | 59.21 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | B6_ROLLOUT | 66.72 %, descriptif | 579 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B6_ROLLOUT | 68.36 %, descriptif | 197 parties |

## tir-tir-rem3-sans-jumelle-rapides

31 déc. 2026 · historique · commit `3e43a10` · `labo.py marche2-candidat --volet v1a-socle --profils B1_DEBUTANT,B3_ATTENTIF,A3_SENTINELLE_SECRET,R33_SANS_TENIR,E1_APPEL,C_HARPIE_SOLO,C_APPEL_PIEGE,C_BATISSEUR_GARDIENS,C_PROTEGE_LIBRE,C_PROTEGE_CYCLE --plans naturel,force --graines 2 --config-json {"tenir_coute_que_coute": false, "deux_presages": true, "coups_d_eclat": false, "harpie_une_proie": true, "piege_sur_demande": true, "protection_gardien": true, "eveil_compte": "PROTEGES", "jumelle_cran": false} --presage-seuils-json {"#01": [3, 4, 5, 6], "#03": [3, 4, 5, 6], "#05": [3, 4, 5, 6], "#13": [3, 4, 5, 6], "#14": [3, 4, 5, 6], "#15": [3, 4, 5, 6], "#19": [6, 7, 8, 8], "#20": [4, 5, 6, 7], "#29": [5, 6, 7, 8]} --workers 4 --graine 20261229`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Marche 2 (NORMAL, force) : score moyen pondéré | A3_SENTINELLE_SECRET | 37.76 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | A3_SENTINELLE_SECRET | 38.10 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | B1_DEBUTANT | 47.94 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B1_DEBUTANT | 47.89 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | B3_ATTENTIF | 56.36 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B3_ATTENTIF | 55.79 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | C_APPEL_PIEGE | 50.56 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | C_APPEL_PIEGE | 51.12 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | C_BATISSEUR_GARDIENS | 41.95 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | C_BATISSEUR_GARDIENS | 42.22 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | C_HARPIE_SOLO | 40.80 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | C_HARPIE_SOLO | 41.44 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | C_PROTEGE_CYCLE | 44.79 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | C_PROTEGE_CYCLE | 45.03 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | C_PROTEGE_LIBRE | 41.38 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | C_PROTEGE_LIBRE | 41.55 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | E1_APPEL | 39.24 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | E1_APPEL | 39.85 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | R33_SANS_TENIR | 45.52 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R33_SANS_TENIR | 45.66 %, descriptif | 394 parties |

## tir-tir-rem3-sans-jumelle-lents

31 déc. 2026 · historique · commit `7ac2727` · `labo.py marche2-candidat --volet v1a-socle --profils-graines B4_EXPERT:2,B6_ROLLOUT:1 --plans naturel,force --config-json {"tenir_coute_que_coute": false, "deux_presages": true, "coups_d_eclat": false, "harpie_une_proie": true, "piege_sur_demande": true, "protection_gardien": true, "eveil_compte": "PROTEGES", "jumelle_cran": false} --presage-seuils-json {"#01": [3, 4, 5, 6], "#03": [3, 4, 5, 6], "#05": [3, 4, 5, 6], "#13": [3, 4, 5, 6], "#14": [3, 4, 5, 6], "#15": [3, 4, 5, 6], "#19": [6, 7, 8, 8], "#20": [4, 5, 6, 7], "#29": [5, 6, 7, 8]} --workers 4 --graine 20261229`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Marche 2 (NORMAL, force) : score moyen pondéré | B4_EXPERT | 59.42 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B4_EXPERT | 59.15 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | B6_ROLLOUT | 67.02 %, descriptif | 579 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B6_ROLLOUT | 68.04 %, descriptif | 197 parties |

## tir-tir-rem3-ref-rapides

31 déc. 2026 · historique · commit `37d04f8` · `labo.py marche2-candidat --volet v1a-socle --profils B1_DEBUTANT,B3_ATTENTIF,A3_SENTINELLE_SECRET,R33_SANS_TENIR,E1_APPEL,C_HARPIE_SOLO,C_APPEL_PIEGE,C_BATISSEUR_GARDIENS,C_PROTEGE_LIBRE,C_PROTEGE_CYCLE --plans naturel,force --graines 2 --config-json {"tenir_coute_que_coute": false, "deux_presages": true, "coups_d_eclat": false, "harpie_une_proie": true, "piege_sur_demande": true} --presage-seuils-json {"#01": [99, 99, 99, 99], "#03": [99, 99, 99, 99], "#05": [99, 99, 99, 99], "#13": [99, 99, 99, 99], "#14": [99, 99, 99, 99], "#15": [99, 99, 99, 99], "#19": [99, 99, 99, 99], "#20": [99, 99, 99, 99], "#29": [99, 99, 99, 99]} --workers 4 --graine 20261229`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Marche 2 (NORMAL, force) : score moyen pondéré | A3_SENTINELLE_SECRET | 37.76 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | A3_SENTINELLE_SECRET | 38.10 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | B1_DEBUTANT | 47.94 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B1_DEBUTANT | 47.89 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | B3_ATTENTIF | 56.41 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B3_ATTENTIF | 55.47 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | C_APPEL_PIEGE | 50.56 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | C_APPEL_PIEGE | 51.12 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | C_BATISSEUR_GARDIENS | 41.95 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | C_BATISSEUR_GARDIENS | 42.22 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | C_HARPIE_SOLO | 40.74 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | C_HARPIE_SOLO | 41.40 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | C_PROTEGE_CYCLE | 41.95 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | C_PROTEGE_CYCLE | 42.22 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | C_PROTEGE_LIBRE | 41.95 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | C_PROTEGE_LIBRE | 42.22 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | E1_APPEL | 39.24 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | E1_APPEL | 39.85 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | R33_SANS_TENIR | 45.52 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R33_SANS_TENIR | 45.66 %, descriptif | 394 parties |

## tir-tir-rem3-ref-lents

31 déc. 2026 · historique · commit `aa83bd2` · `labo.py marche2-candidat --volet v1a-socle --profils-graines B4_EXPERT:2,B6_ROLLOUT:1 --plans naturel,force --config-json {"tenir_coute_que_coute": false, "deux_presages": true, "coups_d_eclat": false, "harpie_une_proie": true, "piege_sur_demande": true} --presage-seuils-json {"#01": [99, 99, 99, 99], "#03": [99, 99, 99, 99], "#05": [99, 99, 99, 99], "#13": [99, 99, 99, 99], "#14": [99, 99, 99, 99], "#15": [99, 99, 99, 99], "#19": [99, 99, 99, 99], "#20": [99, 99, 99, 99], "#29": [99, 99, 99, 99]} --workers 4 --graine 20261229`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Marche 2 (NORMAL, force) : score moyen pondéré | B4_EXPERT | 59.44 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B4_EXPERT | 59.26 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | B6_ROLLOUT | 65.63 %, descriptif | 579 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B6_ROLLOUT | 66.64 %, descriptif | 197 parties |

## tir-tir-rem3-insectes-p1-rapides

31 déc. 2026 · historique · commit `4c094a8` · `labo.py marche2-candidat --volet v1a-socle --profils B1_DEBUTANT,B3_ATTENTIF,A3_SENTINELLE_SECRET,R33_SANS_TENIR,E1_APPEL,C_HARPIE_SOLO,C_APPEL_PIEGE,C_BATISSEUR_GARDIENS,C_PROTEGE_LIBRE,C_PROTEGE_CYCLE --plans naturel,force --graines 2 --config-json {"tenir_coute_que_coute": false, "deux_presages": true, "coups_d_eclat": false, "harpie_une_proie": true, "piege_sur_demande": true, "protection_gardien": true, "eveil_compte": "PROTEGES", "eveil_insectes": true} --presage-seuils-json {"#01": [4, 5, 6, 7], "#03": [4, 5, 6, 7], "#05": [4, 5, 6, 7], "#13": [4, 5, 6, 7], "#14": [4, 5, 6, 7], "#15": [4, 5, 6, 7], "#19": [99, 99, 99, 99], "#20": [99, 99, 99, 99], "#29": [99, 99, 99, 99]} --workers 4 --graine 20261229`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Marche 2 (NORMAL, force) : score moyen pondéré | A3_SENTINELLE_SECRET | 37.76 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | A3_SENTINELLE_SECRET | 38.10 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | B1_DEBUTANT | 47.94 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B1_DEBUTANT | 47.89 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | B3_ATTENTIF | 56.34 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B3_ATTENTIF | 55.63 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | C_APPEL_PIEGE | 50.56 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | C_APPEL_PIEGE | 51.12 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | C_BATISSEUR_GARDIENS | 41.95 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | C_BATISSEUR_GARDIENS | 42.22 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | C_HARPIE_SOLO | 40.74 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | C_HARPIE_SOLO | 41.40 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | C_PROTEGE_CYCLE | 43.99 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | C_PROTEGE_CYCLE | 44.14 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | C_PROTEGE_LIBRE | 41.35 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | C_PROTEGE_LIBRE | 41.55 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | E1_APPEL | 39.24 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | E1_APPEL | 39.85 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | R33_SANS_TENIR | 45.52 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R33_SANS_TENIR | 45.66 %, descriptif | 394 parties |

## tir-tir-rem3-insectes-p1-lents

31 déc. 2026 · historique · commit `544c7b2` · `labo.py marche2-candidat --volet v1a-socle --profils-graines B4_EXPERT:2,B6_ROLLOUT:1 --plans naturel,force --config-json {"tenir_coute_que_coute": false, "deux_presages": true, "coups_d_eclat": false, "harpie_une_proie": true, "piege_sur_demande": true, "protection_gardien": true, "eveil_compte": "PROTEGES", "eveil_insectes": true} --presage-seuils-json {"#01": [4, 5, 6, 7], "#03": [4, 5, 6, 7], "#05": [4, 5, 6, 7], "#13": [4, 5, 6, 7], "#14": [4, 5, 6, 7], "#15": [4, 5, 6, 7], "#19": [99, 99, 99, 99], "#20": [99, 99, 99, 99], "#29": [99, 99, 99, 99]} --workers 4 --graine 20261229`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Marche 2 (NORMAL, force) : score moyen pondéré | B4_EXPERT | 59.26 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B4_EXPERT | 58.97 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | B6_ROLLOUT | 65.81 %, descriptif | 579 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B6_ROLLOUT | 66.47 %, descriptif | 197 parties |

## tir-tir-rem3-insectes-0-rapides

31 déc. 2026 · historique · commit `40157b2` · `labo.py marche2-candidat --volet v1a-socle --profils B1_DEBUTANT,B3_ATTENTIF,A3_SENTINELLE_SECRET,R33_SANS_TENIR,E1_APPEL,C_HARPIE_SOLO,C_APPEL_PIEGE,C_BATISSEUR_GARDIENS,C_PROTEGE_LIBRE,C_PROTEGE_CYCLE --plans naturel,force --graines 2 --config-json {"tenir_coute_que_coute": false, "deux_presages": true, "coups_d_eclat": false, "harpie_une_proie": true, "piege_sur_demande": true, "protection_gardien": true, "eveil_compte": "PROTEGES", "eveil_insectes": true} --presage-seuils-json {"#01": [3, 4, 5, 6], "#03": [3, 4, 5, 6], "#05": [3, 4, 5, 6], "#13": [3, 4, 5, 6], "#14": [3, 4, 5, 6], "#15": [3, 4, 5, 6], "#19": [99, 99, 99, 99], "#20": [99, 99, 99, 99], "#29": [99, 99, 99, 99]} --workers 4 --graine 20261229`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Marche 2 (NORMAL, force) : score moyen pondéré | A3_SENTINELLE_SECRET | 37.76 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | A3_SENTINELLE_SECRET | 38.10 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | B1_DEBUTANT | 47.94 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B1_DEBUTANT | 47.89 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | B3_ATTENTIF | 56.79 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B3_ATTENTIF | 56.06 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | C_APPEL_PIEGE | 50.56 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | C_APPEL_PIEGE | 51.12 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | C_BATISSEUR_GARDIENS | 41.95 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | C_BATISSEUR_GARDIENS | 42.22 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | C_HARPIE_SOLO | 40.74 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | C_HARPIE_SOLO | 41.40 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | C_PROTEGE_CYCLE | 46.75 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | C_PROTEGE_CYCLE | 46.48 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | C_PROTEGE_LIBRE | 41.52 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | C_PROTEGE_LIBRE | 41.65 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | E1_APPEL | 39.24 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | E1_APPEL | 39.85 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | R33_SANS_TENIR | 45.52 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R33_SANS_TENIR | 45.66 %, descriptif | 394 parties |

## tir-tir-rem3-insectes-0-lents

31 déc. 2026 · historique · commit `0e7a79c` · `labo.py marche2-candidat --volet v1a-socle --profils-graines B4_EXPERT:2,B6_ROLLOUT:1 --plans naturel,force --config-json {"tenir_coute_que_coute": false, "deux_presages": true, "coups_d_eclat": false, "harpie_une_proie": true, "piege_sur_demande": true, "protection_gardien": true, "eveil_compte": "PROTEGES", "eveil_insectes": true} --presage-seuils-json {"#01": [3, 4, 5, 6], "#03": [3, 4, 5, 6], "#05": [3, 4, 5, 6], "#13": [3, 4, 5, 6], "#14": [3, 4, 5, 6], "#15": [3, 4, 5, 6], "#19": [99, 99, 99, 99], "#20": [99, 99, 99, 99], "#29": [99, 99, 99, 99]} --workers 4 --graine 20261229`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Marche 2 (NORMAL, force) : score moyen pondéré | B4_EXPERT | 59.33 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B4_EXPERT | 58.81 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | B6_ROLLOUT | 66.25 %, descriptif | 579 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B6_ROLLOUT | 67.21 %, descriptif | 197 parties |

## tir-tir-rem3-eveil-p1-rapides

31 déc. 2026 · historique · commit `e960c02` · `labo.py marche2-candidat --volet v1a-socle --profils B1_DEBUTANT,B3_ATTENTIF,A3_SENTINELLE_SECRET,R33_SANS_TENIR,E1_APPEL,C_HARPIE_SOLO,C_APPEL_PIEGE,C_BATISSEUR_GARDIENS,C_PROTEGE_LIBRE,C_PROTEGE_CYCLE --plans naturel,force --graines 2 --config-json {"tenir_coute_que_coute": false, "deux_presages": true, "coups_d_eclat": false, "harpie_une_proie": true, "piege_sur_demande": true, "protection_gardien": true, "eveil_compte": "PROTEGES"} --presage-seuils-json {"#01": [4, 5, 6, 7], "#03": [4, 5, 6, 7], "#05": [4, 5, 6, 7], "#13": [4, 5, 6, 7], "#14": [4, 5, 6, 7], "#15": [4, 5, 6, 7], "#19": [99, 99, 99, 99], "#20": [99, 99, 99, 99], "#29": [99, 99, 99, 99]} --workers 4 --graine 20261229`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Marche 2 (NORMAL, force) : score moyen pondéré | A3_SENTINELLE_SECRET | 37.76 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | A3_SENTINELLE_SECRET | 38.10 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | B1_DEBUTANT | 47.94 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B1_DEBUTANT | 47.89 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | B3_ATTENTIF | 56.17 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B3_ATTENTIF | 55.60 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | C_APPEL_PIEGE | 50.56 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | C_APPEL_PIEGE | 51.12 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | C_BATISSEUR_GARDIENS | 41.95 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | C_BATISSEUR_GARDIENS | 42.22 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | C_HARPIE_SOLO | 40.74 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | C_HARPIE_SOLO | 41.40 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | C_PROTEGE_CYCLE | 42.72 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | C_PROTEGE_CYCLE | 42.90 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | C_PROTEGE_LIBRE | 41.29 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | C_PROTEGE_LIBRE | 41.55 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | E1_APPEL | 39.24 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | E1_APPEL | 39.85 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | R33_SANS_TENIR | 45.52 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R33_SANS_TENIR | 45.66 %, descriptif | 394 parties |

## tir-tir-rem3-eveil-p1-lents

31 déc. 2026 · historique · commit `6bcba4e` · `labo.py marche2-candidat --volet v1a-socle --profils-graines B4_EXPERT:2,B6_ROLLOUT:1 --plans naturel,force --config-json {"tenir_coute_que_coute": false, "deux_presages": true, "coups_d_eclat": false, "harpie_une_proie": true, "piege_sur_demande": true, "protection_gardien": true, "eveil_compte": "PROTEGES"} --presage-seuils-json {"#01": [4, 5, 6, 7], "#03": [4, 5, 6, 7], "#05": [4, 5, 6, 7], "#13": [4, 5, 6, 7], "#14": [4, 5, 6, 7], "#15": [4, 5, 6, 7], "#19": [99, 99, 99, 99], "#20": [99, 99, 99, 99], "#29": [99, 99, 99, 99]} --workers 4 --graine 20261229`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Marche 2 (NORMAL, force) : score moyen pondéré | B4_EXPERT | 59.37 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B4_EXPERT | 59.28 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | B6_ROLLOUT | 65.67 %, descriptif | 579 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B6_ROLLOUT | 66.42 %, descriptif | 197 parties |

## tir-tir-rem3-eveil-m1-rapides

31 déc. 2026 · historique · commit `1f06140` · `labo.py marche2-candidat --volet v1a-socle --profils B1_DEBUTANT,B3_ATTENTIF,A3_SENTINELLE_SECRET,R33_SANS_TENIR,E1_APPEL,C_HARPIE_SOLO,C_APPEL_PIEGE,C_BATISSEUR_GARDIENS,C_PROTEGE_LIBRE,C_PROTEGE_CYCLE --plans naturel,force --graines 2 --config-json {"tenir_coute_que_coute": false, "deux_presages": true, "coups_d_eclat": false, "harpie_une_proie": true, "piege_sur_demande": true, "protection_gardien": true, "eveil_compte": "PROTEGES"} --presage-seuils-json {"#01": [2, 3, 4, 5], "#03": [2, 3, 4, 5], "#05": [2, 3, 4, 5], "#13": [2, 3, 4, 5], "#14": [2, 3, 4, 5], "#15": [2, 3, 4, 5], "#19": [99, 99, 99, 99], "#20": [99, 99, 99, 99], "#29": [99, 99, 99, 99]} --workers 4 --graine 20261229`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Marche 2 (NORMAL, force) : score moyen pondéré | A3_SENTINELLE_SECRET | 37.76 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | A3_SENTINELLE_SECRET | 38.10 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | B1_DEBUTANT | 47.94 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B1_DEBUTANT | 47.89 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | B3_ATTENTIF | 57.12 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B3_ATTENTIF | 56.29 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | C_APPEL_PIEGE | 50.56 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | C_APPEL_PIEGE | 51.12 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | C_BATISSEUR_GARDIENS | 41.95 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | C_BATISSEUR_GARDIENS | 42.22 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | C_HARPIE_SOLO | 40.74 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | C_HARPIE_SOLO | 41.40 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | C_PROTEGE_CYCLE | 47.86 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | C_PROTEGE_CYCLE | 48.32 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | C_PROTEGE_LIBRE | 41.69 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | C_PROTEGE_LIBRE | 41.94 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | E1_APPEL | 39.24 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | E1_APPEL | 39.85 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | R33_SANS_TENIR | 45.52 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R33_SANS_TENIR | 45.66 %, descriptif | 394 parties |

## tir-tir-rem3-eveil-m1-lents

31 déc. 2026 · historique · commit `a77100c` · `labo.py marche2-candidat --volet v1a-socle --profils-graines B4_EXPERT:2,B6_ROLLOUT:1 --plans naturel,force --config-json {"tenir_coute_que_coute": false, "deux_presages": true, "coups_d_eclat": false, "harpie_une_proie": true, "piege_sur_demande": true, "protection_gardien": true, "eveil_compte": "PROTEGES"} --presage-seuils-json {"#01": [2, 3, 4, 5], "#03": [2, 3, 4, 5], "#05": [2, 3, 4, 5], "#13": [2, 3, 4, 5], "#14": [2, 3, 4, 5], "#15": [2, 3, 4, 5], "#19": [99, 99, 99, 99], "#20": [99, 99, 99, 99], "#29": [99, 99, 99, 99]} --workers 4 --graine 20261229`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Marche 2 (NORMAL, force) : score moyen pondéré | B4_EXPERT | 59.34 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B4_EXPERT | 59.39 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | B6_ROLLOUT | 65.67 %, descriptif | 579 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B6_ROLLOUT | 66.42 %, descriptif | 197 parties |

## tir-tir-rem3-eveil-0-rapides

31 déc. 2026 · historique · commit `968b8bb` · `labo.py marche2-candidat --volet v1a-socle --profils B1_DEBUTANT,B3_ATTENTIF,A3_SENTINELLE_SECRET,R33_SANS_TENIR,E1_APPEL,C_HARPIE_SOLO,C_APPEL_PIEGE,C_BATISSEUR_GARDIENS,C_PROTEGE_LIBRE,C_PROTEGE_CYCLE --plans naturel,force --graines 2 --config-json {"tenir_coute_que_coute": false, "deux_presages": true, "coups_d_eclat": false, "harpie_une_proie": true, "piege_sur_demande": true, "protection_gardien": true, "eveil_compte": "PROTEGES"} --presage-seuils-json {"#01": [3, 4, 5, 6], "#03": [3, 4, 5, 6], "#05": [3, 4, 5, 6], "#13": [3, 4, 5, 6], "#14": [3, 4, 5, 6], "#15": [3, 4, 5, 6], "#19": [99, 99, 99, 99], "#20": [99, 99, 99, 99], "#29": [99, 99, 99, 99]} --workers 4 --graine 20261229`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Marche 2 (NORMAL, force) : score moyen pondéré | A3_SENTINELLE_SECRET | 37.76 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | A3_SENTINELLE_SECRET | 38.10 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | B1_DEBUTANT | 47.94 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B1_DEBUTANT | 47.89 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | B3_ATTENTIF | 56.30 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B3_ATTENTIF | 55.78 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | C_APPEL_PIEGE | 50.56 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | C_APPEL_PIEGE | 51.12 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | C_BATISSEUR_GARDIENS | 41.95 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | C_BATISSEUR_GARDIENS | 42.22 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | C_HARPIE_SOLO | 40.74 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | C_HARPIE_SOLO | 41.40 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | C_PROTEGE_CYCLE | 44.79 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | C_PROTEGE_CYCLE | 45.03 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | C_PROTEGE_LIBRE | 41.38 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | C_PROTEGE_LIBRE | 41.55 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | E1_APPEL | 39.24 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | E1_APPEL | 39.85 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | R33_SANS_TENIR | 45.52 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R33_SANS_TENIR | 45.66 %, descriptif | 394 parties |

## tir-tir-rem3-eveil-0-lents

31 déc. 2026 · historique · commit `e9ce8ae` · `labo.py marche2-candidat --volet v1a-socle --profils-graines B4_EXPERT:2,B6_ROLLOUT:1 --plans naturel,force --config-json {"tenir_coute_que_coute": false, "deux_presages": true, "coups_d_eclat": false, "harpie_une_proie": true, "piege_sur_demande": true, "protection_gardien": true, "eveil_compte": "PROTEGES"} --presage-seuils-json {"#01": [3, 4, 5, 6], "#03": [3, 4, 5, 6], "#05": [3, 4, 5, 6], "#13": [3, 4, 5, 6], "#14": [3, 4, 5, 6], "#15": [3, 4, 5, 6], "#19": [99, 99, 99, 99], "#20": [99, 99, 99, 99], "#29": [99, 99, 99, 99]} --workers 4 --graine 20261229`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Marche 2 (NORMAL, force) : score moyen pondéré | B4_EXPERT | 59.38 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B4_EXPERT | 59.25 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | B6_ROLLOUT | 65.67 %, descriptif | 579 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B6_ROLLOUT | 66.42 %, descriptif | 197 parties |

## tir-tir-rem3-base-rapides

31 déc. 2026 · historique · commit `12af8c5` · `labo.py marche2-candidat --volet v1a-socle --profils B1_DEBUTANT,B3_ATTENTIF,A3_SENTINELLE_SECRET,R33_SANS_TENIR,E1_APPEL,C_HARPIE_SOLO,C_APPEL_PIEGE,C_BATISSEUR_GARDIENS,C_PROTEGE_LIBRE,C_PROTEGE_CYCLE --plans naturel,force --graines 2 --config-json {"tenir_coute_que_coute": false, "deux_presages": true, "coups_d_eclat": false, "harpie_une_proie": true, "piege_sur_demande": true, "protection_gardien": true} --presage-seuils-json {"#01": [99, 99, 99, 99], "#03": [99, 99, 99, 99], "#05": [99, 99, 99, 99], "#13": [99, 99, 99, 99], "#14": [99, 99, 99, 99], "#15": [99, 99, 99, 99], "#19": [99, 99, 99, 99], "#20": [99, 99, 99, 99], "#29": [99, 99, 99, 99]} --workers 4 --graine 20261229`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Marche 2 (NORMAL, force) : score moyen pondéré | A3_SENTINELLE_SECRET | 37.76 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | A3_SENTINELLE_SECRET | 38.10 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | B1_DEBUTANT | 47.94 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B1_DEBUTANT | 47.89 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | B3_ATTENTIF | 56.19 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B3_ATTENTIF | 55.55 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | C_APPEL_PIEGE | 50.56 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | C_APPEL_PIEGE | 51.12 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | C_BATISSEUR_GARDIENS | 41.95 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | C_BATISSEUR_GARDIENS | 42.22 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | C_HARPIE_SOLO | 40.74 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | C_HARPIE_SOLO | 41.40 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | C_PROTEGE_CYCLE | 41.06 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | C_PROTEGE_CYCLE | 41.12 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | C_PROTEGE_LIBRE | 41.29 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | C_PROTEGE_LIBRE | 41.55 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | E1_APPEL | 39.24 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | E1_APPEL | 39.85 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | R33_SANS_TENIR | 45.52 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R33_SANS_TENIR | 45.66 %, descriptif | 394 parties |

## tir-tir-rem3-base-lents

31 déc. 2026 · historique · commit `fc54037` · `labo.py marche2-candidat --volet v1a-socle --profils-graines B4_EXPERT:2,B6_ROLLOUT:1 --plans naturel,force --config-json {"tenir_coute_que_coute": false, "deux_presages": true, "coups_d_eclat": false, "harpie_une_proie": true, "piege_sur_demande": true, "protection_gardien": true} --presage-seuils-json {"#01": [99, 99, 99, 99], "#03": [99, 99, 99, 99], "#05": [99, 99, 99, 99], "#13": [99, 99, 99, 99], "#14": [99, 99, 99, 99], "#15": [99, 99, 99, 99], "#19": [99, 99, 99, 99], "#20": [99, 99, 99, 99], "#29": [99, 99, 99, 99]} --workers 4 --graine 20261229`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Marche 2 (NORMAL, force) : score moyen pondéré | B4_EXPERT | 59.52 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B4_EXPERT | 59.23 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | B6_ROLLOUT | 65.67 %, descriptif | 579 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B6_ROLLOUT | 66.42 %, descriptif | 197 parties |

## tir-tir-rem2-p4-g8-rapides

31 déc. 2026 · historique · commit `8d3372e` · `labo.py marche2-candidat --volet v1a-socle --profils B1_DEBUTANT,B3_ATTENTIF,A3_SENTINELLE_SECRET,R33_SANS_TENIR,E1_APPEL,C_HARPIE_SOLO,C_SACRIFICE_LISIERE,C_APPEL_PIEGE --plans naturel,force --graines 2 --config-json {"tenir_coute_que_coute": false, "deux_presages": true, "eveil_seuil_palets": [12, 16, 20, 24], "coups_d_eclat": false, "harpie_une_proie": true, "piege_sur_demande": true} --presage-seuils-json {"#01": [7, 8, 11, 12], "#03": [9, 11, 12, 12], "#05": [6, 9, 11, 12], "#13": [10, 12, 13, 13], "#14": [7, 9, 12, 13], "#15": [10, 11, 13, 13], "#19": [8, 9, 10, 11], "#20": [5, 7, 8, 9], "#29": [6, 8, 9, 11]} --workers 4 --graine 20261229`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Marche 2 (NORMAL, force) : score moyen pondéré | A3_SENTINELLE_SECRET | 40.73 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | A3_SENTINELLE_SECRET | 40.75 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | B1_DEBUTANT | 47.96 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B1_DEBUTANT | 47.99 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | B3_ATTENTIF | 56.41 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B3_ATTENTIF | 55.50 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | C_APPEL_PIEGE | 51.01 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | C_APPEL_PIEGE | 51.52 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | C_HARPIE_SOLO | 42.70 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | C_HARPIE_SOLO | 43.19 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | C_SACRIFICE_LISIERE | 45.85 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | C_SACRIFICE_LISIERE | 46.08 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | E1_APPEL | 42.24 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | E1_APPEL | 42.55 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | R33_SANS_TENIR | 47.74 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R33_SANS_TENIR | 47.54 %, descriptif | 394 parties |

## tir-tir-rem2-p4-g8-lents

31 déc. 2026 · historique · commit `95cce10` · `labo.py marche2-candidat --volet v1a-socle --profils-graines B4_EXPERT:2,B6_ROLLOUT:1 --plans naturel,force --config-json {"tenir_coute_que_coute": false, "deux_presages": true, "eveil_seuil_palets": [12, 16, 20, 24], "coups_d_eclat": false, "harpie_une_proie": true, "piege_sur_demande": true} --presage-seuils-json {"#01": [7, 8, 11, 12], "#03": [9, 11, 12, 12], "#05": [6, 9, 11, 12], "#13": [10, 12, 13, 13], "#14": [7, 9, 12, 13], "#15": [10, 11, 13, 13], "#19": [8, 9, 10, 11], "#20": [5, 7, 8, 9], "#29": [6, 8, 9, 11]} --workers 4 --graine 20261229`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Marche 2 (NORMAL, force) : score moyen pondéré | B4_EXPERT | 59.30 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B4_EXPERT | 59.15 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | B6_ROLLOUT | 66.19 %, descriptif | 579 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B6_ROLLOUT | 67.04 %, descriptif | 197 parties |

## tir-tir-rem2-p4-g6-sommeil-rapides

31 déc. 2026 · historique · commit `5a5bc49` · `labo.py marche2-candidat --volet v1a-socle --profils B1_DEBUTANT,B3_ATTENTIF,A3_SENTINELLE_SECRET,R33_SANS_TENIR,E1_APPEL,C_HARPIE_SOLO,C_SACRIFICE_LISIERE,C_APPEL_PIEGE --plans naturel,force --graines 2 --config-json {"tenir_coute_que_coute": false, "deux_presages": true, "eveil_seuil_palets": [12, 16, 20, 24], "coups_d_eclat": false, "harpie_une_proie": true, "piege_sur_demande": true} --presage-seuils-json {"#01": [99, 99, 99, 99], "#03": [99, 99, 99, 99], "#05": [99, 99, 99, 99], "#13": [99, 99, 99, 99], "#14": [99, 99, 99, 99], "#15": [99, 99, 99, 99], "#19": [6, 7, 8, 8], "#20": [4, 5, 6, 7], "#29": [5, 6, 7, 8]} --workers 4 --graine 20261229`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Marche 2 (NORMAL, force) : score moyen pondéré | A3_SENTINELLE_SECRET | 37.76 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | A3_SENTINELLE_SECRET | 38.10 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | B1_DEBUTANT | 47.94 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B1_DEBUTANT | 47.89 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | B3_ATTENTIF | 56.55 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B3_ATTENTIF | 55.65 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | C_APPEL_PIEGE | 50.56 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | C_APPEL_PIEGE | 51.12 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | C_HARPIE_SOLO | 40.80 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | C_HARPIE_SOLO | 41.44 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | C_SACRIFICE_LISIERE | 43.88 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | C_SACRIFICE_LISIERE | 44.16 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | E1_APPEL | 39.24 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | E1_APPEL | 39.85 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | R33_SANS_TENIR | 45.52 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R33_SANS_TENIR | 45.66 %, descriptif | 394 parties |

## tir-tir-rem2-p4-g6-sommeil-lents

31 déc. 2026 · historique · commit `5163db1` · `labo.py marche2-candidat --volet v1a-socle --profils-graines B4_EXPERT:2,B6_ROLLOUT:1 --plans naturel,force --config-json {"tenir_coute_que_coute": false, "deux_presages": true, "eveil_seuil_palets": [12, 16, 20, 24], "coups_d_eclat": false, "harpie_une_proie": true, "piege_sur_demande": true} --presage-seuils-json {"#01": [99, 99, 99, 99], "#03": [99, 99, 99, 99], "#05": [99, 99, 99, 99], "#13": [99, 99, 99, 99], "#14": [99, 99, 99, 99], "#15": [99, 99, 99, 99], "#19": [6, 7, 8, 8], "#20": [4, 5, 6, 7], "#29": [5, 6, 7, 8]} --workers 4 --graine 20261229`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Marche 2 (NORMAL, force) : score moyen pondéré | B4_EXPERT | 59.52 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B4_EXPERT | 59.29 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | B6_ROLLOUT | 66.72 %, descriptif | 579 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B6_ROLLOUT | 68.36 %, descriptif | 197 parties |

## tir-tir-rem2-p4-g6-rapides

31 déc. 2026 · historique · commit `5036da4` · `labo.py marche2-candidat --volet v1a-socle --profils B1_DEBUTANT,B3_ATTENTIF,A3_SENTINELLE_SECRET,R33_SANS_TENIR,E1_APPEL,C_HARPIE_SOLO,C_SACRIFICE_LISIERE,C_APPEL_PIEGE --plans naturel,force --graines 2 --config-json {"tenir_coute_que_coute": false, "deux_presages": true, "eveil_seuil_palets": [12, 16, 20, 24], "coups_d_eclat": false, "harpie_une_proie": true, "piege_sur_demande": true} --presage-seuils-json {"#01": [5, 6, 8, 9], "#03": [7, 8, 9, 9], "#05": [5, 7, 8, 9], "#13": [8, 9, 10, 10], "#14": [5, 7, 9, 10], "#15": [8, 8, 10, 10], "#19": [6, 7, 8, 8], "#20": [4, 5, 6, 7], "#29": [5, 6, 7, 8]} --workers 4 --graine 20261229`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Marche 2 (NORMAL, force) : score moyen pondéré | A3_SENTINELLE_SECRET | 44.74 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | A3_SENTINELLE_SECRET | 44.25 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | B1_DEBUTANT | 48.38 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B1_DEBUTANT | 48.52 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | B3_ATTENTIF | 56.78 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B3_ATTENTIF | 55.82 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | C_APPEL_PIEGE | 52.56 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | C_APPEL_PIEGE | 52.65 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | C_HARPIE_SOLO | 45.70 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | C_HARPIE_SOLO | 45.87 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | C_SACRIFICE_LISIERE | 49.02 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | C_SACRIFICE_LISIERE | 48.95 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | E1_APPEL | 46.01 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | E1_APPEL | 46.13 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | R33_SANS_TENIR | 50.16 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R33_SANS_TENIR | 49.98 %, descriptif | 394 parties |

## tir-tir-rem2-p4-g6-lents

31 déc. 2026 · historique · commit `5dee09b` · `labo.py marche2-candidat --volet v1a-socle --profils-graines B4_EXPERT:2,B6_ROLLOUT:1 --plans naturel,force --config-json {"tenir_coute_que_coute": false, "deux_presages": true, "eveil_seuil_palets": [12, 16, 20, 24], "coups_d_eclat": false, "harpie_une_proie": true, "piege_sur_demande": true} --presage-seuils-json {"#01": [5, 6, 8, 9], "#03": [7, 8, 9, 9], "#05": [5, 7, 8, 9], "#13": [8, 9, 10, 10], "#14": [5, 7, 9, 10], "#15": [8, 8, 10, 10], "#19": [6, 7, 8, 8], "#20": [4, 5, 6, 7], "#29": [5, 6, 7, 8]} --workers 4 --graine 20261229`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Marche 2 (NORMAL, force) : score moyen pondéré | B4_EXPERT | 59.76 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B4_EXPERT | 59.38 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | B6_ROLLOUT | 66.67 %, descriptif | 579 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B6_ROLLOUT | 68.06 %, descriptif | 197 parties |

## tir-tir-rem2-p4-g6-eveil-rapides

31 déc. 2026 · historique · commit `d6fcce9` · `labo.py marche2-candidat --volet v1a-socle --profils B1_DEBUTANT,B3_ATTENTIF,A3_SENTINELLE_SECRET,R33_SANS_TENIR,E1_APPEL,C_HARPIE_SOLO,C_SACRIFICE_LISIERE,C_APPEL_PIEGE --plans naturel,force --graines 2 --config-json {"tenir_coute_que_coute": false, "deux_presages": true, "eveil_seuil_palets": [12, 16, 20, 24], "coups_d_eclat": false, "harpie_une_proie": true, "piege_sur_demande": true} --presage-seuils-json {"#01": [5, 6, 8, 9], "#03": [7, 8, 9, 9], "#05": [5, 7, 8, 9], "#13": [8, 9, 10, 10], "#14": [5, 7, 9, 10], "#15": [8, 8, 10, 10], "#19": [99, 99, 99, 99], "#20": [99, 99, 99, 99], "#29": [99, 99, 99, 99]} --workers 4 --graine 20261229`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Marche 2 (NORMAL, force) : score moyen pondéré | A3_SENTINELLE_SECRET | 44.74 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | A3_SENTINELLE_SECRET | 44.25 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | B1_DEBUTANT | 48.38 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B1_DEBUTANT | 48.52 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | B3_ATTENTIF | 56.66 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B3_ATTENTIF | 55.64 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | C_APPEL_PIEGE | 52.56 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | C_APPEL_PIEGE | 52.65 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | C_HARPIE_SOLO | 45.64 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | C_HARPIE_SOLO | 45.83 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | C_SACRIFICE_LISIERE | 49.02 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | C_SACRIFICE_LISIERE | 48.95 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | E1_APPEL | 46.01 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | E1_APPEL | 46.13 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | R33_SANS_TENIR | 50.16 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R33_SANS_TENIR | 49.98 %, descriptif | 394 parties |

## tir-tir-rem2-p4-g6-eveil-lents

31 déc. 2026 · historique · commit `49b62d4` · `labo.py marche2-candidat --volet v1a-socle --profils-graines B4_EXPERT:2,B6_ROLLOUT:1 --plans naturel,force --config-json {"tenir_coute_que_coute": false, "deux_presages": true, "eveil_seuil_palets": [12, 16, 20, 24], "coups_d_eclat": false, "harpie_une_proie": true, "piege_sur_demande": true} --presage-seuils-json {"#01": [5, 6, 8, 9], "#03": [7, 8, 9, 9], "#05": [5, 7, 8, 9], "#13": [8, 9, 10, 10], "#14": [5, 7, 9, 10], "#15": [8, 8, 10, 10], "#19": [99, 99, 99, 99], "#20": [99, 99, 99, 99], "#29": [99, 99, 99, 99]} --workers 4 --graine 20261229`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Marche 2 (NORMAL, force) : score moyen pondéré | B4_EXPERT | 59.58 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B4_EXPERT | 59.41 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | B6_ROLLOUT | 65.65 %, descriptif | 579 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B6_ROLLOUT | 66.76 %, descriptif | 197 parties |

## tir-tir-rem-tout-p4-g-rapides

31 déc. 2026 · historique · commit `cc077f6` · `labo.py marche2-candidat --volet v1a-socle --profils B1_DEBUTANT,B3_ATTENTIF,A3_SENTINELLE_SECRET,A6_COIN_DE_NAPPE,R12,R33_SANS_TENIR,E1_SECRET_EQUIPE,E1_APPEL,E1_HARPIE,C_HARPIE_SOLO,C_SACRIFICE_LISIERE,C_APPEL_PIEGE --plans naturel,force --graines 2 --config-json {"tenir_coute_que_coute": false, "deux_presages": true, "eveil_seuil_palets": [12, 16, 20, 24], "coups_d_eclat": false, "harpie_une_proie": true, "piege_sur_demande": true} --presage-seuils-json {"#01": [4, 4, 6, 6], "#03": [5, 6, 6, 6], "#05": [3, 5, 6, 6], "#13": [5, 6, 7, 7], "#14": [4, 5, 6, 7], "#15": [5, 6, 7, 7], "#19": [3, 4, 4, 4], "#20": [2, 3, 3, 4], "#29": [3, 3, 4, 4]} --workers 4 --graine 20261229`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Marche 2 (NORMAL, force) : score moyen pondéré | A3_SENTINELLE_SECRET | 47.81 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | A3_SENTINELLE_SECRET | 47.82 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | A6_COIN_DE_NAPPE | 50.44 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | A6_COIN_DE_NAPPE | 49.75 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | B1_DEBUTANT | 49.81 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B1_DEBUTANT | 50.12 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | B3_ATTENTIF | 59.20 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B3_ATTENTIF | 58.44 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | C_APPEL_PIEGE | 53.43 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | C_APPEL_PIEGE | 53.76 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | C_HARPIE_SOLO | 50.39 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | C_HARPIE_SOLO | 50.72 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | C_SACRIFICE_LISIERE | 50.83 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | C_SACRIFICE_LISIERE | 51.26 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | E1_APPEL | 48.61 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | E1_APPEL | 48.59 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | E1_HARPIE | 49.87 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | E1_HARPIE | 50.18 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | E1_SECRET_EQUIPE | 47.52 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | E1_SECRET_EQUIPE | 48.02 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | R12 | 49.48 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R12 | 49.91 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | R33_SANS_TENIR | 51.37 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R33_SANS_TENIR | 51.35 %, descriptif | 394 parties |

## tir-tir-rem-tout-p4-g-lents

31 déc. 2026 · historique · commit `d77a1f4` · `labo.py marche2-candidat --volet v1a-socle --profils-graines B4_EXPERT:2,B6_ROLLOUT:1 --plans naturel,force --config-json {"tenir_coute_que_coute": false, "deux_presages": true, "eveil_seuil_palets": [12, 16, 20, 24], "coups_d_eclat": false, "harpie_une_proie": true, "piege_sur_demande": true} --presage-seuils-json {"#01": [4, 4, 6, 6], "#03": [5, 6, 6, 6], "#05": [3, 5, 6, 6], "#13": [5, 6, 7, 7], "#14": [4, 5, 6, 7], "#15": [5, 6, 7, 7], "#19": [3, 4, 4, 4], "#20": [2, 3, 3, 4], "#29": [3, 3, 4, 4]} --workers 4 --graine 20261229`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Marche 2 (NORMAL, force) : score moyen pondéré | B4_EXPERT | 62.71 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B4_EXPERT | 61.64 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | B6_ROLLOUT | 70.20 %, descriptif | 579 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B6_ROLLOUT | 69.83 %, descriptif | 197 parties |

## tir-tir-rem-tout-p35-g-rapides

31 déc. 2026 · historique · commit `481e93e` · `labo.py marche2-candidat --volet v1a-socle --profils B1_DEBUTANT,B3_ATTENTIF,A3_SENTINELLE_SECRET,A6_COIN_DE_NAPPE,R12,R33_SANS_TENIR,E1_SECRET_EQUIPE,E1_APPEL,E1_HARPIE,C_HARPIE_SOLO,C_SACRIFICE_LISIERE,C_APPEL_PIEGE --plans naturel,force --graines 2 --config-json {"tenir_coute_que_coute": false, "deux_presages": true, "eveil_seuil_palets": [11, 14, 18, 21], "coups_d_eclat": false, "harpie_une_proie": true, "piege_sur_demande": true} --presage-seuils-json {"#01": [4, 4, 6, 6], "#03": [5, 6, 6, 6], "#05": [3, 5, 6, 6], "#13": [5, 6, 7, 7], "#14": [4, 5, 6, 7], "#15": [5, 6, 7, 7], "#19": [3, 4, 4, 4], "#20": [2, 3, 3, 4], "#29": [3, 3, 4, 4]} --workers 4 --graine 20261229`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Marche 2 (NORMAL, force) : score moyen pondéré | A3_SENTINELLE_SECRET | 50.66 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | A3_SENTINELLE_SECRET | 50.03 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | A6_COIN_DE_NAPPE | 51.66 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | A6_COIN_DE_NAPPE | 51.04 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | B1_DEBUTANT | 51.07 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B1_DEBUTANT | 51.56 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | B3_ATTENTIF | 59.99 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B3_ATTENTIF | 59.12 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | C_APPEL_PIEGE | 55.16 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | C_APPEL_PIEGE | 55.39 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | C_HARPIE_SOLO | 52.47 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | C_HARPIE_SOLO | 52.63 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | C_SACRIFICE_LISIERE | 53.86 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | C_SACRIFICE_LISIERE | 54.48 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | E1_APPEL | 51.45 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | E1_APPEL | 52.00 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | E1_HARPIE | 51.89 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | E1_HARPIE | 52.08 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | E1_SECRET_EQUIPE | 50.65 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | E1_SECRET_EQUIPE | 50.78 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | R12 | 52.16 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R12 | 52.67 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | R33_SANS_TENIR | 54.12 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R33_SANS_TENIR | 54.41 %, descriptif | 394 parties |

## tir-tir-rem-tout-p35-g-lents

31 déc. 2026 · historique · commit `b9652b0` · `labo.py marche2-candidat --volet v1a-socle --profils-graines B4_EXPERT:2,B6_ROLLOUT:1 --plans naturel,force --config-json {"tenir_coute_que_coute": false, "deux_presages": true, "eveil_seuil_palets": [11, 14, 18, 21], "coups_d_eclat": false, "harpie_une_proie": true, "piege_sur_demande": true} --presage-seuils-json {"#01": [4, 4, 6, 6], "#03": [5, 6, 6, 6], "#05": [3, 5, 6, 6], "#13": [5, 6, 7, 7], "#14": [4, 5, 6, 7], "#15": [5, 6, 7, 7], "#19": [3, 4, 4, 4], "#20": [2, 3, 3, 4], "#29": [3, 3, 4, 4]} --workers 4 --graine 20261229`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Marche 2 (NORMAL, force) : score moyen pondéré | B4_EXPERT | 63.18 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B4_EXPERT | 62.01 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | B6_ROLLOUT | 70.31 %, descriptif | 579 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B6_ROLLOUT | 70.48 %, descriptif | 197 parties |

## tir-tir-rem-tout-p25-g-rapides

31 déc. 2026 · historique · commit `48c1a53` · `labo.py marche2-candidat --volet v1a-socle --profils B1_DEBUTANT,B3_ATTENTIF,A3_SENTINELLE_SECRET,A6_COIN_DE_NAPPE,R12,R33_SANS_TENIR,E1_SECRET_EQUIPE,E1_APPEL,E1_HARPIE,C_HARPIE_SOLO,C_SACRIFICE_LISIERE,C_APPEL_PIEGE --plans naturel,force --graines 2 --config-json {"tenir_coute_que_coute": false, "deux_presages": true, "eveil_seuil_palets": [8, 10, 13, 15], "coups_d_eclat": false, "harpie_une_proie": true, "piege_sur_demande": true} --presage-seuils-json {"#01": [4, 4, 6, 6], "#03": [5, 6, 6, 6], "#05": [3, 5, 6, 6], "#13": [5, 6, 7, 7], "#14": [4, 5, 6, 7], "#15": [5, 6, 7, 7], "#19": [3, 4, 4, 4], "#20": [2, 3, 3, 4], "#29": [3, 3, 4, 4]} --workers 4 --graine 20261229`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Marche 2 (NORMAL, force) : score moyen pondéré | A3_SENTINELLE_SECRET | 56.68 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | A3_SENTINELLE_SECRET | 55.69 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | A6_COIN_DE_NAPPE | 54.80 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | A6_COIN_DE_NAPPE | 54.12 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | B1_DEBUTANT | 54.29 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B1_DEBUTANT | 55.25 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | B3_ATTENTIF | 62.07 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B3_ATTENTIF | 61.56 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | C_APPEL_PIEGE | 61.10 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | C_APPEL_PIEGE | 61.15 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | C_HARPIE_SOLO | 57.56 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | C_HARPIE_SOLO | 56.92 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | C_SACRIFICE_LISIERE | 61.27 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | C_SACRIFICE_LISIERE | 61.13 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | E1_APPEL | 59.02 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | E1_APPEL | 58.85 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | E1_HARPIE | 56.87 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | E1_HARPIE | 56.31 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | E1_SECRET_EQUIPE | 57.73 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | E1_SECRET_EQUIPE | 56.83 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | R12 | 59.16 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R12 | 59.07 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | R33_SANS_TENIR | 61.51 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R33_SANS_TENIR | 61.23 %, descriptif | 394 parties |

## tir-tir-rem-tout-p25-g-lents

31 déc. 2026 · historique · commit `c664a29` · `labo.py marche2-candidat --volet v1a-socle --profils-graines B4_EXPERT:2,B6_ROLLOUT:1 --plans naturel,force --config-json {"tenir_coute_que_coute": false, "deux_presages": true, "eveil_seuil_palets": [8, 10, 13, 15], "coups_d_eclat": false, "harpie_une_proie": true, "piege_sur_demande": true} --presage-seuils-json {"#01": [4, 4, 6, 6], "#03": [5, 6, 6, 6], "#05": [3, 5, 6, 6], "#13": [5, 6, 7, 7], "#14": [4, 5, 6, 7], "#15": [5, 6, 7, 7], "#19": [3, 4, 4, 4], "#20": [2, 3, 3, 4], "#29": [3, 3, 4, 4]} --workers 4 --graine 20261229`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Marche 2 (NORMAL, force) : score moyen pondéré | B4_EXPERT | 64.50 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B4_EXPERT | 63.96 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | B6_ROLLOUT | 70.55 %, descriptif | 579 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B6_ROLLOUT | 70.46 %, descriptif | 197 parties |

## tir-tir-rem-tout-p2-rapides

31 déc. 2026 · historique · commit `efb63d0` · `labo.py marche2-candidat --volet v1a-socle --profils B1_DEBUTANT,B3_ATTENTIF,A3_SENTINELLE_SECRET,A6_COIN_DE_NAPPE,R12,R33_SANS_TENIR,E1_SECRET_EQUIPE,E1_APPEL,E1_HARPIE,C_HARPIE_SOLO,C_SACRIFICE_LISIERE,C_APPEL_PIEGE --plans naturel,force --graines 2 --config-json {"tenir_coute_que_coute": false, "deux_presages": true, "eveil_seuil_palets": [6, 8, 10, 12], "coups_d_eclat": false, "harpie_une_proie": true, "piege_sur_demande": true} --workers 4 --graine 20261229`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Marche 2 (NORMAL, force) : score moyen pondéré | A3_SENTINELLE_SECRET | 38.94 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | A3_SENTINELLE_SECRET | 39.76 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | A6_COIN_DE_NAPPE | 48.24 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | A6_COIN_DE_NAPPE | 47.45 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | B1_DEBUTANT | 47.94 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B1_DEBUTANT | 47.89 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | B3_ATTENTIF | 56.45 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B3_ATTENTIF | 55.48 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | C_APPEL_PIEGE | 51.27 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | C_APPEL_PIEGE | 51.95 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | C_HARPIE_SOLO | 41.69 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | C_HARPIE_SOLO | 42.43 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | C_SACRIFICE_LISIERE | 45.07 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | C_SACRIFICE_LISIERE | 45.51 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | E1_APPEL | 41.42 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | E1_APPEL | 42.10 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | E1_HARPIE | 41.11 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | E1_HARPIE | 41.89 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | E1_SECRET_EQUIPE | 39.31 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | E1_SECRET_EQUIPE | 40.26 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | R12 | 44.66 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R12 | 45.05 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | R33_SANS_TENIR | 47.65 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R33_SANS_TENIR | 48.00 %, descriptif | 394 parties |

## tir-tir-rem-tout-p2-lents

31 déc. 2026 · historique · commit `2c2b0b7` · `labo.py marche2-candidat --volet v1a-socle --profils-graines B4_EXPERT:2,B6_ROLLOUT:1 --plans naturel,force --config-json {"tenir_coute_que_coute": false, "deux_presages": true, "eveil_seuil_palets": [6, 8, 10, 12], "coups_d_eclat": false, "harpie_une_proie": true, "piege_sur_demande": true} --workers 4 --graine 20261229`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Marche 2 (NORMAL, force) : score moyen pondéré | B4_EXPERT | 59.44 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B4_EXPERT | 59.04 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | B6_ROLLOUT | 65.84 %, descriptif | 579 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B6_ROLLOUT | 66.82 %, descriptif | 197 parties |

## tir-tir-rem-tout-p2-g-rapides

31 déc. 2026 · historique · commit `cdfc3b1` · `labo.py marche2-candidat --volet v1a-socle --profils B1_DEBUTANT,B3_ATTENTIF,A3_SENTINELLE_SECRET,A6_COIN_DE_NAPPE,R12,R33_SANS_TENIR,E1_SECRET_EQUIPE,E1_APPEL,E1_HARPIE,C_HARPIE_SOLO,C_SACRIFICE_LISIERE,C_APPEL_PIEGE --plans naturel,force --graines 2 --config-json {"tenir_coute_que_coute": false, "deux_presages": true, "eveil_seuil_palets": [6, 8, 10, 12], "coups_d_eclat": false, "harpie_une_proie": true, "piege_sur_demande": true} --presage-seuils-json {"#01": [4, 4, 6, 6], "#03": [5, 6, 6, 6], "#05": [3, 5, 6, 6], "#13": [5, 6, 7, 7], "#14": [4, 5, 6, 7], "#15": [5, 6, 7, 7], "#19": [3, 4, 4, 4], "#20": [2, 3, 3, 4], "#29": [3, 3, 4, 4]} --workers 4 --graine 20261229`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Marche 2 (NORMAL, force) : score moyen pondéré | A3_SENTINELLE_SECRET | 59.13 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | A3_SENTINELLE_SECRET | 58.11 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | A6_COIN_DE_NAPPE | 56.19 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | A6_COIN_DE_NAPPE | 55.83 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | B1_DEBUTANT | 55.85 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B1_DEBUTANT | 56.99 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | B3_ATTENTIF | 63.31 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B3_ATTENTIF | 62.89 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | C_APPEL_PIEGE | 64.91 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | C_APPEL_PIEGE | 64.46 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | C_HARPIE_SOLO | 59.76 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | C_HARPIE_SOLO | 59.12 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | C_SACRIFICE_LISIERE | 65.14 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | C_SACRIFICE_LISIERE | 64.75 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | E1_APPEL | 62.76 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | E1_APPEL | 62.25 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | E1_HARPIE | 58.99 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | E1_HARPIE | 58.46 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | E1_SECRET_EQUIPE | 60.58 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | E1_SECRET_EQUIPE | 60.18 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | R12 | 62.56 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R12 | 62.22 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | R33_SANS_TENIR | 65.90 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R33_SANS_TENIR | 65.72 %, descriptif | 394 parties |

## tir-tir-rem-tout-p2-g-lents

31 déc. 2026 · historique · commit `6c479ba` · `labo.py marche2-candidat --volet v1a-socle --profils-graines B4_EXPERT:2,B6_ROLLOUT:1 --plans naturel,force --config-json {"tenir_coute_que_coute": false, "deux_presages": true, "eveil_seuil_palets": [6, 8, 10, 12], "coups_d_eclat": false, "harpie_une_proie": true, "piege_sur_demande": true} --presage-seuils-json {"#01": [4, 4, 6, 6], "#03": [5, 6, 6, 6], "#05": [3, 5, 6, 6], "#13": [5, 6, 7, 7], "#14": [4, 5, 6, 7], "#15": [5, 6, 7, 7], "#19": [3, 4, 4, 4], "#20": [2, 3, 3, 4], "#29": [3, 3, 4, 4]} --workers 4 --graine 20261229`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Marche 2 (NORMAL, force) : score moyen pondéré | B4_EXPERT | 65.69 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B4_EXPERT | 64.43 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | B6_ROLLOUT | 71.44 %, descriptif | 579 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B6_ROLLOUT | 71.21 %, descriptif | 197 parties |

## tir-tir-rem-tout-eclats-p2-rapides

31 déc. 2026 · historique · commit `d260ace` · `labo.py marche2-candidat --volet v1a-socle --profils B1_DEBUTANT,B3_ATTENTIF,A3_SENTINELLE_SECRET,A6_COIN_DE_NAPPE,R12,R33_SANS_TENIR,E1_SECRET_EQUIPE,E1_APPEL,E1_HARPIE,C_HARPIE_SOLO,C_SACRIFICE_LISIERE,C_APPEL_PIEGE --plans naturel,force --graines 2 --config-json {"tenir_coute_que_coute": false, "deux_presages": true, "eveil_seuil_palets": [6, 8, 10, 12], "coups_d_eclat": true, "harpie_une_proie": true, "piege_sur_demande": true} --workers 4 --graine 20261229`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Marche 2 (NORMAL, force) : score moyen pondéré | A3_SENTINELLE_SECRET | 45.72 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | A3_SENTINELLE_SECRET | 44.68 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | A6_COIN_DE_NAPPE | 48.84 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | A6_COIN_DE_NAPPE | 47.94 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | B1_DEBUTANT | 48.56 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B1_DEBUTANT | 48.72 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | B3_ATTENTIF | 56.76 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B3_ATTENTIF | 55.75 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | C_APPEL_PIEGE | 56.43 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | C_APPEL_PIEGE | 56.69 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | C_HARPIE_SOLO | 47.11 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | C_HARPIE_SOLO | 46.96 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | C_SACRIFICE_LISIERE | 53.63 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | C_SACRIFICE_LISIERE | 53.47 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | E1_APPEL | 50.25 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | E1_APPEL | 50.05 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | E1_HARPIE | 46.31 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | E1_HARPIE | 46.22 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | E1_SECRET_EQUIPE | 47.49 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | E1_SECRET_EQUIPE | 47.59 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | R12 | 51.61 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R12 | 51.84 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | R33_SANS_TENIR | 56.56 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R33_SANS_TENIR | 55.96 %, descriptif | 394 parties |

## tir-tir-rem-tout-eclats-p2-lents

31 déc. 2026 · historique · commit `9a609ce` · `labo.py marche2-candidat --volet v1a-socle --profils-graines B4_EXPERT:2,B6_ROLLOUT:1 --plans naturel,force --config-json {"tenir_coute_que_coute": false, "deux_presages": true, "eveil_seuil_palets": [6, 8, 10, 12], "coups_d_eclat": true, "harpie_une_proie": true, "piege_sur_demande": true} --workers 4 --graine 20261229`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Marche 2 (NORMAL, force) : score moyen pondéré | B4_EXPERT | 59.72 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B4_EXPERT | 59.40 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | B6_ROLLOUT | 66.41 %, descriptif | 579 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B6_ROLLOUT | 68.03 %, descriptif | 197 parties |

## tir-tir-rem-sans-tenir-rapides

31 déc. 2026 · historique · commit `60c70de` · `labo.py marche2-candidat --volet v1a-socle --profils B1_DEBUTANT,B3_ATTENTIF,A3_SENTINELLE_SECRET,A6_COIN_DE_NAPPE,R12,R33_SANS_TENIR,E1_SECRET_EQUIPE,E1_APPEL,E1_HARPIE,C_HARPIE_SOLO,C_SACRIFICE_LISIERE,C_APPEL_PIEGE --plans naturel,force --graines 2 --config-json {"tenir_coute_que_coute": false} --workers 4 --graine 20261229`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Marche 2 (NORMAL, force) : score moyen pondéré | A3_SENTINELLE_SECRET | 43.93 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | A3_SENTINELLE_SECRET | 43.72 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | A6_COIN_DE_NAPPE | 47.98 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | A6_COIN_DE_NAPPE | 47.94 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | B1_DEBUTANT | 47.55 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B1_DEBUTANT | 47.66 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | B3_ATTENTIF | 57.76 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B3_ATTENTIF | 57.27 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | C_APPEL_PIEGE | 56.71 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | C_APPEL_PIEGE | 56.71 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | C_HARPIE_SOLO | 52.62 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | C_HARPIE_SOLO | 52.98 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | C_SACRIFICE_LISIERE | 53.39 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | C_SACRIFICE_LISIERE | 53.14 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | E1_APPEL | 56.97 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | E1_APPEL | 57.59 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | E1_HARPIE | 55.01 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | E1_HARPIE | 54.77 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | E1_SECRET_EQUIPE | 51.37 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | E1_SECRET_EQUIPE | 51.84 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | R12 | 51.10 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R12 | 51.48 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | R33_SANS_TENIR | 57.09 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R33_SANS_TENIR | 56.05 %, descriptif | 394 parties |

## tir-tir-rem-sans-tenir-lents

31 déc. 2026 · historique · commit `f0ad19e` · `labo.py marche2-candidat --volet v1a-socle --profils-graines B4_EXPERT:2,B6_ROLLOUT:1 --plans naturel,force --config-json {"tenir_coute_que_coute": false} --workers 4 --graine 20261229`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Marche 2 (NORMAL, force) : score moyen pondéré | B4_EXPERT | 59.15 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B4_EXPERT | 59.06 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | B6_ROLLOUT | 68.05 %, descriptif | 579 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B6_ROLLOUT | 68.47 %, descriptif | 197 parties |

## tir-tir-m3bis-v1a-rapides

30 déc. 2026 · historique · commit `a69d512` · `labo.py marche2-candidat --volet v1a-socle --profils-graines B0_UNIFORME:1,B1_DEBUTANT:1,B3_ATTENTIF:2 --plans naturel,force --workers 4 --graine 20261229`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Marche 2 (NORMAL, force) : score moyen pondéré | B0_UNIFORME | 31.25 %, descriptif | 579 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B0_UNIFORME | 32.44 %, descriptif | 197 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | B1_DEBUTANT | 52.59 %, descriptif | 579 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B1_DEBUTANT | 54.68 %, descriptif | 197 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | B3_ATTENTIF | 61.81 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B3_ATTENTIF | 61.26 %, descriptif | 394 parties |

## tir-tir-m3bis-v1a-b6-x4-nat

30 déc. 2026 · historique · commit `196af40` · `labo.py marche2-candidat --volet v1a-socle --profils-graines B6_ROLLOUT_X4:1 --plans naturel --workers 4 --graine 20261229`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B6_ROLLOUT_X4 | 79.19 %, descriptif | 197 parties |

## tir-tir-m3bis-v1a-b6-x4-frc

30 déc. 2026 · historique · commit `5868e26` · `labo.py marche2-candidat --volet v1a-socle --profils-graines B6_ROLLOUT_X4:1 --plans force --workers 4 --graine 20261229`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Marche 2 (NORMAL, force) : score moyen pondéré | B6_ROLLOUT_X4 | 77.77 %, descriptif | 579 parties |

## tir-tir-m3bis-v1a-b6-x2

30 déc. 2026 · historique · commit `8b19c1b` · `labo.py marche2-candidat --volet v1a-socle --profils-graines B6_ROLLOUT_X2:1 --plans naturel,force --workers 4 --graine 20261229`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Marche 2 (NORMAL, force) : score moyen pondéré | B6_ROLLOUT_X2 | 72.60 %, descriptif | 579 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B6_ROLLOUT_X2 | 73.31 %, descriptif | 197 parties |

## tir-tir-m3bis-v1a-b6-x1

30 déc. 2026 · historique · commit `c712948` · `labo.py marche2-candidat --volet v1a-socle --profils-graines B6_ROLLOUT:1 --plans naturel,force --workers 4 --graine 20261229`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Marche 2 (NORMAL, force) : score moyen pondéré | B6_ROLLOUT | 69.48 %, descriptif | 579 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B6_ROLLOUT | 69.30 %, descriptif | 197 parties |

## tir-tir-m3bis-v1a-b4

30 déc. 2026 · historique · commit `bd871fc` · `labo.py marche2-candidat --volet v1a-socle --profils-graines B4_EXPERT:2 --plans naturel,force --workers 4 --graine 20261229`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Marche 2 (NORMAL, force) : score moyen pondéré | B4_EXPERT | 63.25 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B4_EXPERT | 63.01 %, descriptif | 394 parties |

## tir-tir-m3bis-recette-externes

30 déc. 2026 · historique · commit `995294d` · `labo.py marche2-candidat --volet v1a-socle --profils R12,R35,R30,R31,R32,R33,R33_SANS_TENIR,E1_SECRET_NU,E1_SECRET_EQUIPE,E1_PAS_DEVANT,E1_RELAIS,E1_APPEL,E1_HARPIE --plans naturel,force --graines 2 --workers 4 --graine 20261229`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Marche 2 (NORMAL, force) : score moyen pondéré | E1_APPEL | 69.33 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | E1_APPEL | 69.99 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | E1_HARPIE | 64.49 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | E1_HARPIE | 64.86 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | E1_PAS_DEVANT | 61.47 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | E1_PAS_DEVANT | 61.68 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | E1_RELAIS | 63.06 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | E1_RELAIS | 64.14 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | E1_SECRET_EQUIPE | 62.22 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | E1_SECRET_EQUIPE | 63.27 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | E1_SECRET_NU | 53.96 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | E1_SECRET_NU | 55.29 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | R12 | 62.33 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R12 | 62.49 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | R30 | 68.46 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R30 | 67.60 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | R31 | 64.51 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R31 | 64.08 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | R32 | 70.82 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R32 | 69.89 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | R33_SANS_TENIR | 57.09 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R33_SANS_TENIR | 56.05 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | R33 | 74.51 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R33 | 73.91 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | R35 | 63.22 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R35 | 62.66 %, descriptif | 394 parties |

## tir-tir-m3bis-recette-a1-a6

30 déc. 2026 · historique · commit `6e92e43` · `labo.py marche2-candidat --volet v1a-socle --profils A1_GARDIEN_COEUR,A2_BLOQUEUR_CONTACT,A3_SENTINELLE_SECRET,A4_BATISSEUR_MECANIQUE,A5_OBSEDE_REVES,A6_COIN_DE_NAPPE --plans naturel,force --graines 2 --workers 4 --graine 20261229`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Marche 2 (NORMAL, force) : score moyen pondéré | A1_GARDIEN_COEUR | 30.56 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | A1_GARDIEN_COEUR | 31.38 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | A2_BLOQUEUR_CONTACT | 36.41 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | A2_BLOQUEUR_CONTACT | 36.30 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | A3_SENTINELLE_SECRET | 56.37 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | A3_SENTINELLE_SECRET | 55.85 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | A4_BATISSEUR_MECANIQUE | 41.03 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | A4_BATISSEUR_MECANIQUE | 41.08 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | A5_OBSEDE_REVES | 42.69 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | A5_OBSEDE_REVES | 43.14 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | A6_COIN_DE_NAPPE | 54.44 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | A6_COIN_DE_NAPPE | 54.12 %, descriptif | 394 parties |

## tir-tir-m3bis-p1-lien-oi

30 déc. 2026 · historique · commit `db67c0c` · `labo.py marche2-candidat --volet p1-ablation --profils B3_ATTENTIF,B4_EXPERT,B6_ROLLOUT --tuiles 15,18 --workers 4 --graine 20261229`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Marche 2 P1 #15 : V = active - muette connue | B3_ATTENTIF | -0.12 arbres, sans marge | 64 trios |
| Marche 2 P1 #18 : V = active - muette connue | B3_ATTENTIF | -0.05 arbres, sans marge | 64 trios |
| Marche 2 P1 #15 : V = active - muette connue | B4_EXPERT | +0.45 arbres, sans marge | 64 trios |
| Marche 2 P1 #18 : V = active - muette connue | B4_EXPERT | +0.03 arbres, sans marge | 64 trios |
| Marche 2 P1 #15 : V = active - muette connue | B6_ROLLOUT | -0.30 arbres, sans marge | 64 trios |
| Marche 2 P1 #18 : V = active - muette connue | B6_ROLLOUT | -0.56 arbres, sans marge | 64 trios |

## tir-tir-m3bis-externes-sans-arret

30 déc. 2026 · historique · commit `904e9a6` · `labo.py marche2-candidat --volet v1a-socle --profils R33,R12,E1_SECRET_EQUIPE,A3_SENTINELLE_SECRET,B3_ATTENTIF --plans naturel,force --graines 2 --sans-arret-presage --workers 4 --graine 20261229`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Marche 2 (NORMAL, force) : score moyen pondéré | A3_SENTINELLE_SECRET | 44.55 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | A3_SENTINELLE_SECRET | 44.51 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | B3_ATTENTIF | 62.74 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B3_ATTENTIF | 61.88 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | E1_SECRET_EQUIPE | 53.75 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | E1_SECRET_EQUIPE | 54.67 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | R12 | 51.23 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R12 | 51.15 %, descriptif | 394 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | R33 | 57.81 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | R33 | 57.59 %, descriptif | 394 parties |

## tir-tir-m3bis-clandestin-secret-equipe

30 déc. 2026 · historique · commit `a7ba2d2` · `labo.py marche2-candidat --volet p3-clandestin --profils E1_SECRET_EQUIPE --partenaire B6_ROLLOUT --workers 4 --graine 20261229`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Résultat versé sans mesure extraite : lire le fichier complet |  | détail non extrait | 960 parties |

## tir-tir-m3bis-clandestin-r33

30 déc. 2026 · historique · commit `e19c8bd` · `labo.py marche2-candidat --volet p3-clandestin --profils R33 --partenaire B6_ROLLOUT --workers 4 --graine 20261229`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Résultat versé sans mesure extraite : lire le fichier complet |  | détail non extrait | 960 parties |

## tir-tir-m3bis-clandestin-r12

30 déc. 2026 · historique · commit `e661600` · `labo.py marche2-candidat --volet p3-clandestin --profils R12 --partenaire B6_ROLLOUT --workers 4 --graine 20261229`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Résultat versé sans mesure extraite : lire le fichier complet |  | détail non extrait | 960 parties |

## tir-tir-m3bis-clandestin-a6

30 déc. 2026 · historique · commit `7a0627c` · `labo.py marche2-candidat --volet p3-clandestin --profils A6_COIN_DE_NAPPE --partenaire B6_ROLLOUT --workers 4 --graine 20261229`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Résultat versé sans mesure extraite : lire le fichier complet |  | détail non extrait | 960 parties |

## tir-tir-m3bis-clandestin-a5

30 déc. 2026 · historique · commit `b3f18f3` · `labo.py marche2-candidat --volet p3-clandestin --profils A5_OBSEDE_REVES --partenaire B6_ROLLOUT --workers 4 --graine 20261229`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Résultat versé sans mesure extraite : lire le fichier complet |  | détail non extrait | 960 parties |

## tir-tir-m3bis-clandestin-a4

30 déc. 2026 · historique · commit `889de93` · `labo.py marche2-candidat --volet p3-clandestin --profils A4_BATISSEUR_MECANIQUE --partenaire B6_ROLLOUT --workers 4 --graine 20261229`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Résultat versé sans mesure extraite : lire le fichier complet |  | détail non extrait | 960 parties |

## tir-tir-m3bis-clandestin-a3

30 déc. 2026 · historique · commit `b1f33a3` · `labo.py marche2-candidat --volet p3-clandestin --profils A3_SENTINELLE_SECRET --partenaire B6_ROLLOUT --workers 4 --graine 20261229`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Résultat versé sans mesure extraite : lire le fichier complet |  | détail non extrait | 960 parties |

## tir-tir-m3bis-clandestin-a2

30 déc. 2026 · historique · commit `807ae35` · `labo.py marche2-candidat --volet p3-clandestin --profils A2_BLOQUEUR_CONTACT --partenaire B6_ROLLOUT --workers 4 --graine 20261229`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Résultat versé sans mesure extraite : lire le fichier complet |  | détail non extrait | 960 parties |

## tir-tir-m3bis-clandestin-a1

30 déc. 2026 · historique · commit `999c48d` · `labo.py marche2-candidat --volet p3-clandestin --profils A1_GARDIEN_COEUR --partenaire B6_ROLLOUT --workers 4 --graine 20261229`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Résultat versé sans mesure extraite : lire le fichier complet |  | détail non extrait | 960 parties |

## tir-tir-m3-passe-b-f2

30 déc. 2026 · historique · commit `105754a` · `labo.py marche2-candidat --volet v1a-socle --plans force --reglage C6_FORET_12233_D23 --presage-seuils-json {"#01":[7,9,11,11],"#03":[14,14,16,18],"#05":[9,11,13,14],"#13":[11,12,15,18],"#14":[8,11,15,20],"#15":[10,15,15,15],"#19":[3,6,7,9],"#20":[6,7,9,11],"#29":[4,8,10,12]} --profils B4_EXPERT,B6_ROLLOUT --graines 2 --workers 4`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Marche 2 (NORMAL, force) : score moyen pondéré | B4_EXPERT | 64.83 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | B6_ROLLOUT | 71.20 %, descriptif | 1158 parties |

## tir-tir-m3-passe-b-f1

30 déc. 2026 · historique · commit `96c46af` · `labo.py marche2-candidat --volet v1a-socle --plans force --reglage C3_POS_22_INS1 --presage-seuils-json {"#01":[8,11,12,13],"#03":[11,11,14,14],"#05":[8,10,14,14],"#13":[11,14,14,17],"#14":[8,10,14,16],"#15":[12,12,14,18],"#19":[6,6,8,9],"#20":[4,6,8,10],"#29":[5,7,9,11]} --profils B4_EXPERT,B6_ROLLOUT --graines 2 --workers 4`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Marche 2 (NORMAL, force) : score moyen pondéré | B4_EXPERT | 63.51 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | B6_ROLLOUT | 70.52 %, descriptif | 1158 parties |

## tir-tir-m3-passe-a-f2

30 déc. 2026 · historique · commit `b857a72` · `labo.py marche2-candidat --volet v1a-socle --plans force --reglage C6_FORET_12233_D23 --sans-arret-presage --profils B4_EXPERT,B6_ROLLOUT --graines 2 --workers 4`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Marche 2 (NORMAL, force) : score moyen pondéré | B4_EXPERT | 63.97 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | B6_ROLLOUT | 69.72 %, descriptif | 1158 parties |

## tir-tir-m3-passe-a-f1

30 déc. 2026 · historique · commit `d06561f` · `labo.py marche2-candidat --volet v1a-socle --plans force --reglage C3_POS_22_INS1 --sans-arret-presage --profils B4_EXPERT,B6_ROLLOUT --graines 2 --workers 4`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Marche 2 (NORMAL, force) : score moyen pondéré | B4_EXPERT | 62.70 %, descriptif | 1158 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | B6_ROLLOUT | 69.11 %, descriptif | 1158 parties |

## tir-tir-m3-f2-v2-difficile

30 déc. 2026 · historique · commit `766672c` · `labo.py marche2-candidat --volet v2-difficile --reglage C6_FORET_12233_D23 --presage-seuils-json {"#01":[8,9,11,11],"#03":[14,14,15,17],"#05":[9,13,13,14],"#13":[13,14,16,17],"#14":[8,13,14,19],"#15":[11,14,16,16],"#19":[5,8,9,11],"#20":[5,7,10,11],"#29":[6,8,11,13]} --profils B1_DEBUTANT,B4_EXPERT,B4_SANS_APPARIEMENT,B6_ROLLOUT,B6_ROLLOUT_X4 --workers 4`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Marche 2 (DIFFICILE, naturel) : score moyen pondéré | B1_DEBUTANT | 56.39 %, descriptif | 197 parties |
| Marche 2 (DIFFICILE, naturel) : score moyen pondéré | B4_EXPERT | 64.45 %, descriptif | 197 parties |
| Marche 2 (DIFFICILE, naturel) : score moyen pondéré | B4_SANS_APPARIEMENT | 66.48 %, descriptif | 197 parties |
| Marche 2 (DIFFICILE, naturel) : score moyen pondéré | B6_ROLLOUT_X4 | 75.39 %, descriptif | 197 parties |
| Marche 2 (DIFFICILE, naturel) : score moyen pondéré | B6_ROLLOUT | 67.17 %, descriptif | 197 parties |

## tir-tir-m3-f2-v1a-rapides

30 déc. 2026 · historique · commit `51b1395` · `labo.py marche2-candidat --volet v1a-socle --plans naturel,force --reglage C6_FORET_12233_D23 --presage-seuils-json {"#01":[8,9,11,11],"#03":[14,14,15,17],"#05":[9,13,13,14],"#13":[13,14,16,17],"#14":[8,13,14,19],"#15":[11,14,16,16],"#19":[5,8,9,11],"#20":[5,7,10,11],"#29":[6,8,11,13]} --profils B3_ATTENTIF,B3_SANS_APPARIEMENT,B1_DEBUTANT,B0_ALEATOIRE --workers 4`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Marche 2 (NORMAL, force) : score moyen pondéré | B0_ALEATOIRE | 36.55 %, descriptif | 579 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B0_ALEATOIRE | 36.56 %, descriptif | 197 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | B1_DEBUTANT | 57.43 %, descriptif | 579 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B1_DEBUTANT | 57.27 %, descriptif | 197 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | B3_ATTENTIF | 64.11 %, descriptif | 579 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B3_ATTENTIF | 63.33 %, descriptif | 197 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | B3_SANS_APPARIEMENT | 64.78 %, descriptif | 579 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B3_SANS_APPARIEMENT | 64.41 %, descriptif | 197 parties |

## tir-tir-m3-f2-v1a-b6-x4-nat

30 déc. 2026 · historique · commit `904840e` · `labo.py marche2-candidat --volet v1a-socle --plans naturel --reglage C6_FORET_12233_D23 --presage-seuils-json {"#01":[8,9,11,11],"#03":[14,14,15,17],"#05":[9,13,13,14],"#13":[13,14,16,17],"#14":[8,13,14,19],"#15":[11,14,16,16],"#19":[5,8,9,11],"#20":[5,7,10,11],"#29":[6,8,11,13]} --profils B6_ROLLOUT_X4 --workers 4`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B6_ROLLOUT_X4 | 76.65 %, descriptif | 197 parties |

## tir-tir-m3-f2-v1a-b6-x4-frc

30 déc. 2026 · historique · commit `1cb230d` · `labo.py marche2-candidat --volet v1a-socle --plans force --reglage C6_FORET_12233_D23 --presage-seuils-json {"#01":[8,9,11,11],"#03":[14,14,15,17],"#05":[9,13,13,14],"#13":[13,14,16,17],"#14":[8,13,14,19],"#15":[11,14,16,16],"#19":[5,8,9,11],"#20":[5,7,10,11],"#29":[6,8,11,13]} --profils B6_ROLLOUT_X4 --workers 4`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Marche 2 (NORMAL, force) : score moyen pondéré | B6_ROLLOUT_X4 | 77.47 %, descriptif | 579 parties |

## tir-tir-m3-f2-v1a-b6-x2

30 déc. 2026 · historique · commit `4220369` · `labo.py marche2-candidat --volet v1a-socle --plans naturel,force --reglage C6_FORET_12233_D23 --presage-seuils-json {"#01":[8,9,11,11],"#03":[14,14,15,17],"#05":[9,13,13,14],"#13":[13,14,16,17],"#14":[8,13,14,19],"#15":[11,14,16,16],"#19":[5,8,9,11],"#20":[5,7,10,11],"#29":[6,8,11,13]} --profils B6_ROLLOUT_X2 --workers 4`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Marche 2 (NORMAL, force) : score moyen pondéré | B6_ROLLOUT_X2 | 73.95 %, descriptif | 579 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B6_ROLLOUT_X2 | 74.19 %, descriptif | 197 parties |

## tir-tir-m3-f2-v1a-b6-x1

30 déc. 2026 · historique · commit `658547a` · `labo.py marche2-candidat --volet v1a-socle --plans naturel,force --reglage C6_FORET_12233_D23 --presage-seuils-json {"#01":[8,9,11,11],"#03":[14,14,15,17],"#05":[9,13,13,14],"#13":[13,14,16,17],"#14":[8,13,14,19],"#15":[11,14,16,16],"#19":[5,8,9,11],"#20":[5,7,10,11],"#29":[6,8,11,13]} --profils B6_ROLLOUT --workers 4`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Marche 2 (NORMAL, force) : score moyen pondéré | B6_ROLLOUT | 70.67 %, descriptif | 579 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B6_ROLLOUT | 70.43 %, descriptif | 197 parties |

## tir-tir-m3-f2-v1a-b4

30 déc. 2026 · historique · commit `ae9592a` · `labo.py marche2-candidat --volet v1a-socle --plans naturel,force --reglage C6_FORET_12233_D23 --presage-seuils-json {"#01":[8,9,11,11],"#03":[14,14,15,17],"#05":[9,13,13,14],"#13":[13,14,16,17],"#14":[8,13,14,19],"#15":[11,14,16,16],"#19":[5,8,9,11],"#20":[5,7,10,11],"#29":[6,8,11,13]} --profils B4_EXPERT,B4_SANS_APPARIEMENT --workers 4`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Marche 2 (NORMAL, force) : score moyen pondéré | B4_EXPERT | 64.69 %, descriptif | 579 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B4_EXPERT | 64.58 %, descriptif | 197 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | B4_SANS_APPARIEMENT | 66.22 %, descriptif | 579 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B4_SANS_APPARIEMENT | 67.61 %, descriptif | 197 parties |

## tir-tir-m3-f2-p3-b6

30 déc. 2026 · historique · commit `e69d9ea` · `labo.py marche2-candidat --volet p3-cooperation --reglage C6_FORET_12233_D23 --presage-seuils-json {"#01":[8,9,11,11],"#03":[14,14,15,17],"#05":[9,13,13,14],"#13":[13,14,16,17],"#14":[8,13,14,19],"#15":[11,14,16,16],"#19":[5,8,9,11],"#20":[5,7,10,11],"#29":[6,8,11,13]} --profils B6_ROLLOUT --workers 4`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Marche 2 P3 (ablation_1b1:B6_ROLLOUT) : écart moyen de ratio | B6_ROLLOUT | -0.03 ratio, sans marge | 960 paires |
| Marche 2 P3 (convention_vs_muet:B6_ROLLOUT) : écart moyen de ratio | B6_ROLLOUT | +0.10 ratio, sans marge | 197 paires |
| Marche 2 P3 (heros_1expert:B6_ROLLOUT) : écart moyen de ratio | B6_ROLLOUT | -0.13 ratio, sans marge | 960 paires |

## tir-tir-m3-f2-p2

30 déc. 2026 · historique · commit `d673f7b` · `labo.py marche2-candidat --volet p2-rejeux --reglage C6_FORET_12233_D23 --presage-seuils-json {"#01":[8,9,11,11],"#03":[14,14,15,17],"#05":[9,13,13,14],"#13":[13,14,16,17],"#14":[8,13,14,19],"#15":[11,14,16,16],"#19":[5,8,9,11],"#20":[5,7,10,11],"#29":[6,8,11,13]} --profils B3_ATTENTIF,B4_EXPERT,B6_ROLLOUT --decisions-par-profil 36 --k-avenirs 6 --workers 4`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Marche 2 P2 (B3_ATTENTIF) : impact moyen en arbres | B3_ATTENTIF | 1.51 arbres, descriptif | 36 rejeux |
| Marche 2 P2 (B4_EXPERT) : impact moyen en arbres | B4_EXPERT | 1.94 arbres, descriptif | 36 rejeux |
| Marche 2 P2 (B6_ROLLOUT) : impact moyen en arbres | B6_ROLLOUT | 2.24 arbres, descriptif | 36 rejeux |

## tir-tir-m3-f1-v2-difficile

30 déc. 2026 · historique · commit `f114026` · `labo.py marche2-candidat --volet v2-difficile --reglage C3_POS_22_INS1 --presage-seuils-json {"#01":[8,11,12,14],"#03":[11,13,15,15],"#05":[8,10,13,15],"#13":[13,16,16,16],"#14":[9,12,14,17],"#15":[11,14,15,17],"#19":[8,8,10,11],"#20":[4,8,9,11],"#29":[7,7,11,12]} --profils B1_DEBUTANT,B4_EXPERT,B4_SANS_APPARIEMENT,B6_ROLLOUT,B6_ROLLOUT_X4 --workers 4`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Marche 2 (DIFFICILE, naturel) : score moyen pondéré | B1_DEBUTANT | 46.64 %, descriptif | 197 parties |
| Marche 2 (DIFFICILE, naturel) : score moyen pondéré | B4_EXPERT | 56.59 %, descriptif | 197 parties |
| Marche 2 (DIFFICILE, naturel) : score moyen pondéré | B4_SANS_APPARIEMENT | 59.05 %, descriptif | 197 parties |
| Marche 2 (DIFFICILE, naturel) : score moyen pondéré | B6_ROLLOUT_X4 | 71.76 %, descriptif | 197 parties |
| Marche 2 (DIFFICILE, naturel) : score moyen pondéré | B6_ROLLOUT | 64.13 %, descriptif | 197 parties |

## tir-tir-m3-f1-v1a-rapides

30 déc. 2026 · historique · commit `9d25931` · `labo.py marche2-candidat --volet v1a-socle --plans naturel,force --reglage C3_POS_22_INS1 --presage-seuils-json {"#01":[8,11,12,14],"#03":[11,13,15,15],"#05":[8,10,13,15],"#13":[13,16,16,16],"#14":[9,12,14,17],"#15":[11,14,15,17],"#19":[8,8,10,11],"#20":[4,8,9,11],"#29":[7,7,11,12]} --profils B3_ATTENTIF,B3_SANS_APPARIEMENT,B1_DEBUTANT,B0_ALEATOIRE --workers 4`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Marche 2 (NORMAL, force) : score moyen pondéré | B0_ALEATOIRE | 31.24 %, descriptif | 579 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B0_ALEATOIRE | 32.40 %, descriptif | 197 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | B1_DEBUTANT | 52.57 %, descriptif | 579 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B1_DEBUTANT | 54.68 %, descriptif | 197 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | B3_ATTENTIF | 61.36 %, descriptif | 579 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B3_ATTENTIF | 62.08 %, descriptif | 197 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | B3_SANS_APPARIEMENT | 61.98 %, descriptif | 579 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B3_SANS_APPARIEMENT | 62.57 %, descriptif | 197 parties |

## tir-tir-m3-f1-v1a-b6-x4-nat

30 déc. 2026 · historique · commit `f58e601` · `labo.py marche2-candidat --volet v1a-socle --plans naturel --reglage C3_POS_22_INS1 --presage-seuils-json {"#01":[8,11,12,14],"#03":[11,13,15,15],"#05":[8,10,13,15],"#13":[13,16,16,16],"#14":[9,12,14,17],"#15":[11,14,15,17],"#19":[8,8,10,11],"#20":[4,8,9,11],"#29":[7,7,11,12]} --profils B6_ROLLOUT_X4 --workers 4`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B6_ROLLOUT_X4 | 78.46 %, descriptif | 197 parties |

## tir-tir-m3-f1-v1a-b6-x4-frc

30 déc. 2026 · historique · commit `436c73c` · `labo.py marche2-candidat --volet v1a-socle --plans force --reglage C3_POS_22_INS1 --presage-seuils-json {"#01":[8,11,12,14],"#03":[11,13,15,15],"#05":[8,10,13,15],"#13":[13,16,16,16],"#14":[9,12,14,17],"#15":[11,14,15,17],"#19":[8,8,10,11],"#20":[4,8,9,11],"#29":[7,7,11,12]} --profils B6_ROLLOUT_X4 --workers 4`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Marche 2 (NORMAL, force) : score moyen pondéré | B6_ROLLOUT_X4 | 78.09 %, descriptif | 579 parties |

## tir-tir-m3-f1-v1a-b6-x2

30 déc. 2026 · historique · commit `2a5320d` · `labo.py marche2-candidat --volet v1a-socle --plans naturel,force --reglage C3_POS_22_INS1 --presage-seuils-json {"#01":[8,11,12,14],"#03":[11,13,15,15],"#05":[8,10,13,15],"#13":[13,16,16,16],"#14":[9,12,14,17],"#15":[11,14,15,17],"#19":[8,8,10,11],"#20":[4,8,9,11],"#29":[7,7,11,12]} --profils B6_ROLLOUT_X2 --workers 4`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Marche 2 (NORMAL, force) : score moyen pondéré | B6_ROLLOUT_X2 | 72.23 %, descriptif | 579 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B6_ROLLOUT_X2 | 73.80 %, descriptif | 197 parties |

## tir-tir-m3-f1-v1a-b6-x1

30 déc. 2026 · historique · commit `c0b6322` · `labo.py marche2-candidat --volet v1a-socle --plans naturel,force --reglage C3_POS_22_INS1 --presage-seuils-json {"#01":[8,11,12,14],"#03":[11,13,15,15],"#05":[8,10,13,15],"#13":[13,16,16,16],"#14":[9,12,14,17],"#15":[11,14,15,17],"#19":[8,8,10,11],"#20":[4,8,9,11],"#29":[7,7,11,12]} --profils B6_ROLLOUT --workers 4`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Marche 2 (NORMAL, force) : score moyen pondéré | B6_ROLLOUT | 69.57 %, descriptif | 579 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B6_ROLLOUT | 69.78 %, descriptif | 197 parties |

## tir-tir-m3-f1-v1a-b4

30 déc. 2026 · historique · commit `75b3f8a` · `labo.py marche2-candidat --volet v1a-socle --plans naturel,force --reglage C3_POS_22_INS1 --presage-seuils-json {"#01":[8,11,12,14],"#03":[11,13,15,15],"#05":[8,10,13,15],"#13":[13,16,16,16],"#14":[9,12,14,17],"#15":[11,14,15,17],"#19":[8,8,10,11],"#20":[4,8,9,11],"#29":[7,7,11,12]} --profils B4_EXPERT,B4_SANS_APPARIEMENT --workers 4`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Marche 2 (NORMAL, force) : score moyen pondéré | B4_EXPERT | 62.59 %, descriptif | 579 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B4_EXPERT | 63.88 %, descriptif | 197 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | B4_SANS_APPARIEMENT | 64.52 %, descriptif | 579 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B4_SANS_APPARIEMENT | 65.62 %, descriptif | 197 parties |

## tir-tir-m3-f1-p3-b6

30 déc. 2026 · historique · commit `9298c78` · `labo.py marche2-candidat --volet p3-cooperation --reglage C3_POS_22_INS1 --presage-seuils-json {"#01":[8,11,12,14],"#03":[11,13,15,15],"#05":[8,10,13,15],"#13":[13,16,16,16],"#14":[9,12,14,17],"#15":[11,14,15,17],"#19":[8,8,10,11],"#20":[4,8,9,11],"#29":[7,7,11,12]} --profils B6_ROLLOUT --workers 4`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Marche 2 P3 (ablation_1b1:B6_ROLLOUT) : écart moyen de ratio | B6_ROLLOUT | -0.04 ratio, sans marge | 960 paires |
| Marche 2 P3 (convention_vs_muet:B6_ROLLOUT) : écart moyen de ratio | B6_ROLLOUT | +0.11 ratio, sans marge | 197 paires |
| Marche 2 P3 (heros_1expert:B6_ROLLOUT) : écart moyen de ratio | B6_ROLLOUT | -0.17 ratio, sans marge | 960 paires |

## tir-tir-m3-f1-p2

30 déc. 2026 · historique · commit `ee15c31` · `labo.py marche2-candidat --volet p2-rejeux --reglage C3_POS_22_INS1 --presage-seuils-json {"#01":[8,11,12,14],"#03":[11,13,15,15],"#05":[8,10,13,15],"#13":[13,16,16,16],"#14":[9,12,14,17],"#15":[11,14,15,17],"#19":[8,8,10,11],"#20":[4,8,9,11],"#29":[7,7,11,12]} --profils B3_ATTENTIF,B4_EXPERT,B6_ROLLOUT --decisions-par-profil 36 --k-avenirs 6 --workers 4`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Marche 2 P2 (B3_ATTENTIF) : impact moyen en arbres | B3_ATTENTIF | 2.21 arbres, descriptif | 36 rejeux |
| Marche 2 P2 (B4_EXPERT) : impact moyen en arbres | B4_EXPERT | 2.79 arbres, descriptif | 36 rejeux |
| Marche 2 P2 (B6_ROLLOUT) : impact moyen en arbres | B6_ROLLOUT | 3.56 arbres, descriptif | 36 rejeux |

## tir-tir-m3-crible-c9

30 déc. 2026 · historique · commit `d7739c1` · `labo.py marche2-candidat --volet v1a-socle --plans naturel --reglage C9 --sans-arret-presage --profils-graines B1_DEBUTANT:2,B3_ATTENTIF:2,B4_EXPERT:2,B6_ROLLOUT:2,B6_ROLLOUT_X4:1 --workers 4`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B1_DEBUTANT | 53.76 %, descriptif | 394 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B3_ATTENTIF | 65.72 %, descriptif | 394 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B4_EXPERT | 64.83 %, descriptif | 394 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B6_ROLLOUT_X4 | 80.41 %, descriptif | 197 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B6_ROLLOUT | 72.17 %, descriptif | 394 parties |

## tir-tir-m3-crible-c8

29 déc. 2026 · historique · commit `aecb550` · `labo.py marche2-candidat --volet v1a-socle --plans naturel --reglage C8 --sans-arret-presage --profils-graines B1_DEBUTANT:2,B3_ATTENTIF:2,B4_EXPERT:2,B6_ROLLOUT:2,B6_ROLLOUT_X4:1 --workers 4`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B1_DEBUTANT | 53.04 %, descriptif | 394 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B3_ATTENTIF | 64.85 %, descriptif | 394 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B4_EXPERT | 64.49 %, descriptif | 394 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B6_ROLLOUT_X4 | 79.40 %, descriptif | 197 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B6_ROLLOUT | 71.91 %, descriptif | 394 parties |

## tir-tir-m3-crible-c7

29 déc. 2026 · historique · commit `56f5e42` · `labo.py marche2-candidat --volet v1a-socle --plans naturel --reglage C7 --sans-arret-presage --profils-graines B1_DEBUTANT:2,B3_ATTENTIF:2,B4_EXPERT:2,B6_ROLLOUT:2,B6_ROLLOUT_X4:1 --workers 4`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B1_DEBUTANT | 52.55 %, descriptif | 394 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B3_ATTENTIF | 63.52 %, descriptif | 394 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B4_EXPERT | 64.14 %, descriptif | 394 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B6_ROLLOUT_X4 | 78.59 %, descriptif | 197 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B6_ROLLOUT | 71.05 %, descriptif | 394 parties |

## tir-tir-m3-crible-c6

29 déc. 2026 · historique · commit `a3a66f0` · `labo.py marche2-candidat --volet v1a-socle --plans naturel --reglage C6 --sans-arret-presage --profils-graines B1_DEBUTANT:2,B3_ATTENTIF:2,B4_EXPERT:2,B6_ROLLOUT:2,B6_ROLLOUT_X4:1 --workers 4`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B1_DEBUTANT | 55.26 %, descriptif | 394 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B3_ATTENTIF | 65.20 %, descriptif | 394 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B4_EXPERT | 64.99 %, descriptif | 394 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B6_ROLLOUT_X4 | 76.47 %, descriptif | 197 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B6_ROLLOUT | 69.86 %, descriptif | 394 parties |

## tir-tir-m3-crible-c5

29 déc. 2026 · historique · commit `9527b45` · `labo.py marche2-candidat --volet v1a-socle --plans naturel --reglage C5 --sans-arret-presage --profils-graines B1_DEBUTANT:2,B3_ATTENTIF:2,B4_EXPERT:2,B6_ROLLOUT:2,B6_ROLLOUT_X4:1 --workers 4`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B1_DEBUTANT | 60.23 %, descriptif | 394 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B3_ATTENTIF | 69.54 %, descriptif | 394 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B4_EXPERT | 70.32 %, descriptif | 394 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B6_ROLLOUT_X4 | 82.63 %, descriptif | 197 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B6_ROLLOUT | 76.07 %, descriptif | 394 parties |

## tir-tir-m3-crible-c4

29 déc. 2026 · historique · commit `8428851` · `labo.py marche2-candidat --volet v1a-socle --plans naturel --reglage C4 --sans-arret-presage --profils-graines B1_DEBUTANT:2,B3_ATTENTIF:2,B4_EXPERT:2,B6_ROLLOUT:2,B6_ROLLOUT_X4:1 --workers 4`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B1_DEBUTANT | 57.41 %, descriptif | 394 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B3_ATTENTIF | 67.57 %, descriptif | 394 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B4_EXPERT | 65.85 %, descriptif | 394 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B6_ROLLOUT_X4 | 79.88 %, descriptif | 197 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B6_ROLLOUT | 72.44 %, descriptif | 394 parties |

## tir-tir-m3-crible-c3

29 déc. 2026 · historique · commit `43004ea` · `labo.py marche2-candidat --volet v1a-socle --plans naturel --reglage C3 --sans-arret-presage --profils-graines B1_DEBUTANT:2,B3_ATTENTIF:2,B4_EXPERT:2,B6_ROLLOUT:2,B6_ROLLOUT_X4:1 --workers 4`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B1_DEBUTANT | 50.44 %, descriptif | 394 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B3_ATTENTIF | 61.89 %, descriptif | 394 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B4_EXPERT | 61.95 %, descriptif | 394 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B6_ROLLOUT_X4 | 77.58 %, descriptif | 197 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B6_ROLLOUT | 68.46 %, descriptif | 394 parties |

## tir-tir-m3-crible-c2

29 déc. 2026 · historique · commit `272fe6e` · `labo.py marche2-candidat --volet v1a-socle --plans naturel --reglage C2 --sans-arret-presage --profils-graines B1_DEBUTANT:2,B3_ATTENTIF:2,B4_EXPERT:2,B6_ROLLOUT:2,B6_ROLLOUT_X4:1 --workers 4`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B1_DEBUTANT | 46.00 %, descriptif | 394 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B3_ATTENTIF | 57.00 %, descriptif | 394 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B4_EXPERT | 57.74 %, descriptif | 394 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B6_ROLLOUT_X4 | 71.01 %, descriptif | 197 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B6_ROLLOUT | 63.31 %, descriptif | 394 parties |

## tir-tir-m3-crible-c1

29 déc. 2026 · historique · commit `e0a291a` · `labo.py marche2-candidat --volet v1a-socle --plans naturel --reglage C1 --sans-arret-presage --profils-graines B1_DEBUTANT:2,B3_ATTENTIF:2,B4_EXPERT:2,B6_ROLLOUT:2,B6_ROLLOUT_X4:1 --workers 4`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B1_DEBUTANT | 51.35 %, descriptif | 394 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B3_ATTENTIF | 62.57 %, descriptif | 394 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B4_EXPERT | 62.70 %, descriptif | 394 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B6_ROLLOUT_X4 | 78.02 %, descriptif | 197 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B6_ROLLOUT | 69.32 %, descriptif | 394 parties |

## tir-tir-m3-crible-c0

29 déc. 2026 · historique · commit `08b8ff8` · `labo.py marche2-candidat --volet v1a-socle --plans naturel --reglage C0 --sans-arret-presage --profils-graines B1_DEBUTANT:2,B3_ATTENTIF:2,B4_EXPERT:2,B6_ROLLOUT:2,B6_ROLLOUT_X4:1 --workers 4`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B1_DEBUTANT | 55.59 %, descriptif | 394 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B3_ATTENTIF | 67.34 %, descriptif | 394 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B4_EXPERT | 68.88 %, descriptif | 394 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B6_ROLLOUT_X4 | 82.32 %, descriptif | 197 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B6_ROLLOUT | 74.08 %, descriptif | 394 parties |

## tir-marche1-presages-2a-v2

29 déc. 2026 · historique · commit `cd2245a` · `labo.py etalonnage-presages --skip-debit --grille {"#01":[7,8,9,10],"#03":[9,9,10,11],"#05":[8,9,11,11],"#13":[11,12,13,14],"#14":[8,10,12,14],"#15":[8,11,13,15],"#19":[8,10,11,12],"#20":[5,6,9,12],"#29":[7,9,11,13]} --workers 4`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Étalonnage Présages (B6_ROLLOUT, naturel_394) — T5-T6 | B6_ROLLOUT | 23.10 %, descriptif | 394 parties |
| Étalonnage Présages (B6_ROLLOUT, force_1158) — T5-T6 | B6_ROLLOUT | 23.93 %, descriptif | 1158 parties |
| Étalonnage Présages (B4_EXPERT, naturel_394) — T5-T6 | B4_EXPERT | 19.04 %, descriptif | 394 parties |
| Étalonnage Présages (B4_EXPERT, force_1158) — T5-T6 | B4_EXPERT | 20.14 %, descriptif | 1158 parties |
| Étalonnage Présages (B3_ATTENTIF, naturel_394) — T5-T6 | B3_ATTENTIF | 22.34 %, descriptif | 394 parties |
| Étalonnage Présages (B3_ATTENTIF, force_1158) — T5-T6 | B3_ATTENTIF | 19.91 %, descriptif | 1158 parties |

## tir-marche1-presages-2a

29 déc. 2026 · historique · commit `1542474` · `labo.py etalonnage-presages --workers 4`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Étalonnage Présages (B6_ROLLOUT, naturel_394) — T5-T6 | B6_ROLLOUT | 21.07 %, descriptif | 394 parties |
| Étalonnage Présages (B6_ROLLOUT, force_1158) — T5-T6 | B6_ROLLOUT | 18.82 %, descriptif | 1158 parties |
| Étalonnage Présages (B4_EXPERT, naturel_394) — T5-T6 | B4_EXPERT | 16.75 %, descriptif | 394 parties |
| Étalonnage Présages (B4_EXPERT, force_1158) — T5-T6 | B4_EXPERT | 17.75 %, descriptif | 1158 parties |
| Étalonnage Présages (B3_ATTENTIF, naturel_394) — T5-T6 | B3_ATTENTIF | 15.74 %, descriptif | 394 parties |
| Étalonnage Présages (B3_ATTENTIF, force_1158) — T5-T6 | B3_ATTENTIF | 18.55 %, descriptif | 1158 parties |

## tir-m2-v2-difficile

29 déc. 2026 · historique · commit `62eae4c` · `labo.py marche2-candidat --volet v2-difficile --profils B1_DEBUTANT,B4_EXPERT,B4_SANS_APPARIEMENT,B6_ROLLOUT,B6_ROLLOUT_X4 --graine 20261229`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Marche 2 (DIFFICILE, naturel) : score moyen pondéré | B1_DEBUTANT | 47.70 %, descriptif | 197 parties |
| Marche 2 (DIFFICILE, naturel) : score moyen pondéré | B4_EXPERT | 58.01 %, descriptif | 197 parties |
| Marche 2 (DIFFICILE, naturel) : score moyen pondéré | B4_SANS_APPARIEMENT | 59.45 %, descriptif | 197 parties |
| Marche 2 (DIFFICILE, naturel) : score moyen pondéré | B6_ROLLOUT_X4 | 72.62 %, descriptif | 197 parties |
| Marche 2 (DIFFICILE, naturel) : score moyen pondéré | B6_ROLLOUT | 64.21 %, descriptif | 197 parties |

## tir-m2-v1a-rapides

29 déc. 2026 · historique · commit `07d0842` · `labo.py marche2-candidat --volet v1a-socle --plans naturel,force --profils B3_ATTENTIF,B3_SANS_APPARIEMENT,B1_DEBUTANT,B0_ALEATOIRE --graine 20261229`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Marche 2 (NORMAL, force) : score moyen pondéré | B0_ALEATOIRE | 34.85 %, descriptif | 579 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B0_ALEATOIRE | 34.58 %, descriptif | 197 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | B1_DEBUTANT | 62.64 %, descriptif | 579 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B1_DEBUTANT | 62.89 %, descriptif | 197 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | B3_ATTENTIF | 70.44 %, descriptif | 579 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B3_ATTENTIF | 69.14 %, descriptif | 197 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | B3_SANS_APPARIEMENT | 72.22 %, descriptif | 579 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B3_SANS_APPARIEMENT | 70.35 %, descriptif | 197 parties |

## tir-m2-v1a-b6-x4

29 déc. 2026 · historique · commit `49c79b6` · `labo.py marche2-candidat --volet v1a-socle --plans naturel,force --profils B6_ROLLOUT_X4 --graine 20261229`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Marche 2 (NORMAL, force) : score moyen pondéré | B6_ROLLOUT_X4 | 83.36 %, descriptif | 579 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B6_ROLLOUT_X4 | 83.28 %, descriptif | 197 parties |

## tir-m2-v1a-b6-x1x2

29 déc. 2026 · historique · commit `3c3c2f1` · `labo.py marche2-candidat --volet v1a-socle --plans naturel,force --profils B6_ROLLOUT,B6_ROLLOUT_X2 --graine 20261229`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Marche 2 (NORMAL, force) : score moyen pondéré | B6_ROLLOUT_X2 | 79.02 %, descriptif | 579 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B6_ROLLOUT_X2 | 79.60 %, descriptif | 197 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | B6_ROLLOUT | 75.48 %, descriptif | 579 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B6_ROLLOUT | 76.12 %, descriptif | 197 parties |

## tir-m2-v1a-b4

29 déc. 2026 · historique · commit `03c7036` · `labo.py marche2-candidat --volet v1a-socle --plans naturel,force --profils B4_EXPERT,B4_SANS_APPARIEMENT --graine 20261229`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Marche 2 (NORMAL, force) : score moyen pondéré | B4_EXPERT | 69.79 %, descriptif | 579 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B4_EXPERT | 70.42 %, descriptif | 197 parties |
| Marche 2 (NORMAL, force) : score moyen pondéré | B4_SANS_APPARIEMENT | 73.50 %, descriptif | 579 parties |
| Marche 2 (NORMAL, naturel) : score moyen pondéré | B4_SANS_APPARIEMENT | 72.66 %, descriptif | 197 parties |

## tir-m2-p3-b6

29 déc. 2026 · historique · commit `bf7722e` · `labo.py marche2-candidat --volet p3-cooperation --profils B6_ROLLOUT --graine 20261229`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Marche 2 P3 (ablation_1b1:B6_ROLLOUT) : écart moyen de ratio | B6_ROLLOUT | -0.03 ratio, sans marge | 960 paires |
| Marche 2 P3 (convention_vs_muet:B6_ROLLOUT) : écart moyen de ratio | B6_ROLLOUT | +0.10 ratio, sans marge | 197 paires |
| Marche 2 P3 (heros_1expert:B6_ROLLOUT) : écart moyen de ratio | B6_ROLLOUT | -0.14 ratio, sans marge | 960 paires |

## tir-m2-p3-b4b3

29 déc. 2026 · historique · commit `da77b60` · `labo.py marche2-candidat --volet p3-cooperation --profils B4_EXPERT,B3_ATTENTIF --graine 20261229`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Marche 2 P3 (ablation_1b1:B3_ATTENTIF) : écart moyen de ratio | B3_ATTENTIF | -0.00 ratio, sans marge | 960 paires |
| Marche 2 P3 (ablation_1b1:B4_EXPERT) : écart moyen de ratio | B4_EXPERT | -0.01 ratio, sans marge | 960 paires |
| Marche 2 P3 (heros_1expert:B3_ATTENTIF) : écart moyen de ratio | B3_ATTENTIF | -0.05 ratio, sans marge | 960 paires |
| Marche 2 P3 (heros_1expert:B4_EXPERT) : écart moyen de ratio | B4_EXPERT | -0.06 ratio, sans marge | 960 paires |

## tir-m2-p2-normal

29 déc. 2026 · historique · commit `a519632` · `labo.py marche2-candidat --volet p2-rejeux --profils B6_ROLLOUT,B4_EXPERT,B3_ATTENTIF --decisions-par-profil 36 --k-avenirs 6 --graine 20261229`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Marche 2 P2 (B3_ATTENTIF) : impact moyen en arbres | B3_ATTENTIF | 2.62 arbres, descriptif | 36 rejeux |
| Marche 2 P2 (B4_EXPERT) : impact moyen en arbres | B4_EXPERT | 2.56 arbres, descriptif | 36 rejeux |
| Marche 2 P2 (B6_ROLLOUT) : impact moyen en arbres | B6_ROLLOUT | 3.19 arbres, descriptif | 36 rejeux |

## tir-m2-p1-b6-b

29 déc. 2026 · historique · commit `21a9fba` · `labo.py marche2-candidat --volet p1-ablation --profils B6_ROLLOUT --tuiles 16-30 --graine 20261229`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Marche 2 P1 #16 : V = active - muette connue | B6_ROLLOUT | +0.92 arbres, sans marge | 64 trios |
| Marche 2 P1 #17 : V = active - muette connue | B6_ROLLOUT | +2.17 arbres, sans marge | 64 trios |
| Marche 2 P1 #18 : V = active - muette connue | B6_ROLLOUT | -0.91 arbres, sans marge | 64 trios |
| Marche 2 P1 #19 : V = active - muette connue | B6_ROLLOUT | +2.28 arbres, sans marge | 64 trios |
| Marche 2 P1 #20 : V = active - muette connue | B6_ROLLOUT | +0.27 arbres, sans marge | 64 trios |
| Marche 2 P1 #21 : V = active - muette connue | B6_ROLLOUT | -1.34 arbres, sans marge | 64 trios |
| Marche 2 P1 #22 : V = active - muette connue | B6_ROLLOUT | -0.55 arbres, sans marge | 64 trios |
| Marche 2 P1 #23 : V = active - muette connue | B6_ROLLOUT | +1.44 arbres, sans marge | 64 trios |
| Marche 2 P1 #24 : V = active - muette connue | B6_ROLLOUT | +3.06 arbres, sans marge | 64 trios |
| Marche 2 P1 #25 : V = active - muette connue | B6_ROLLOUT | -0.25 arbres, sans marge | 64 trios |
| Marche 2 P1 #26 : V = active - muette connue | B6_ROLLOUT | +0.05 arbres, sans marge | 64 trios |
| Marche 2 P1 #27 : V = active - muette connue | B6_ROLLOUT | +0.00 arbres, sans marge | 64 trios |
| Marche 2 P1 #28 : V = active - muette connue | B6_ROLLOUT | -0.67 arbres, sans marge | 64 trios |
| Marche 2 P1 #29 : V = active - muette connue | B6_ROLLOUT | -0.75 arbres, sans marge | 64 trios |
| Marche 2 P1 #30 : V = active - muette connue | B6_ROLLOUT | +0.48 arbres, sans marge | 64 trios |

## tir-m2-p1-b6-a

29 déc. 2026 · historique · commit `bfc402d` · `labo.py marche2-candidat --volet p1-ablation --profils B6_ROLLOUT --tuiles 01-15 --graine 20261229`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Marche 2 P1 #01 : V = active - muette connue | B6_ROLLOUT | -0.53 arbres, sans marge | 64 trios |
| Marche 2 P1 #02 : V = active - muette connue | B6_ROLLOUT | -0.97 arbres, sans marge | 64 trios |
| Marche 2 P1 #03 : V = active - muette connue | B6_ROLLOUT | -0.33 arbres, sans marge | 64 trios |
| Marche 2 P1 #04 : V = active - muette connue | B6_ROLLOUT | +1.44 arbres, sans marge | 64 trios |
| Marche 2 P1 #05 : V = active - muette connue | B6_ROLLOUT | +0.70 arbres, sans marge | 64 trios |
| Marche 2 P1 #06 : V = active - muette connue | B6_ROLLOUT | +3.12 arbres, sans marge | 64 trios |
| Marche 2 P1 #07 : V = active - muette connue | B6_ROLLOUT | +0.55 arbres, sans marge | 64 trios |
| Marche 2 P1 #08 : V = active - muette connue | B6_ROLLOUT | +0.52 arbres, sans marge | 64 trios |
| Marche 2 P1 #09 : V = active - muette connue | B6_ROLLOUT | +1.92 arbres, sans marge | 64 trios |
| Marche 2 P1 #10 : V = active - muette connue | B6_ROLLOUT | +0.39 arbres, sans marge | 64 trios |
| Marche 2 P1 #11 : V = active - muette connue | B6_ROLLOUT | +0.48 arbres, sans marge | 64 trios |
| Marche 2 P1 #12 : V = active - muette connue | B6_ROLLOUT | -0.20 arbres, sans marge | 64 trios |
| Marche 2 P1 #13 : V = active - muette connue | B6_ROLLOUT | -0.22 arbres, sans marge | 64 trios |
| Marche 2 P1 #14 : V = active - muette connue | B6_ROLLOUT | +0.48 arbres, sans marge | 64 trios |
| Marche 2 P1 #15 : V = active - muette connue | B6_ROLLOUT | -0.09 arbres, sans marge | 64 trios |

## tir-m2-p1-b4-b

29 déc. 2026 · historique · commit `f517307` · `labo.py marche2-candidat --volet p1-ablation --profils B4_EXPERT --tuiles 16-30 --graine 20261229`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Marche 2 P1 #16 : V = active - muette connue | B4_EXPERT | +0.20 arbres, sans marge | 64 trios |
| Marche 2 P1 #17 : V = active - muette connue | B4_EXPERT | +0.27 arbres, sans marge | 64 trios |
| Marche 2 P1 #18 : V = active - muette connue | B4_EXPERT | +0.14 arbres, sans marge | 64 trios |
| Marche 2 P1 #19 : V = active - muette connue | B4_EXPERT | +0.31 arbres, sans marge | 64 trios |
| Marche 2 P1 #20 : V = active - muette connue | B4_EXPERT | -0.58 arbres, sans marge | 64 trios |
| Marche 2 P1 #21 : V = active - muette connue | B4_EXPERT | -0.33 arbres, sans marge | 64 trios |
| Marche 2 P1 #22 : V = active - muette connue | B4_EXPERT | -0.02 arbres, sans marge | 64 trios |
| Marche 2 P1 #23 : V = active - muette connue | B4_EXPERT | +1.53 arbres, sans marge | 64 trios |
| Marche 2 P1 #24 : V = active - muette connue | B4_EXPERT | +2.27 arbres, sans marge | 64 trios |
| Marche 2 P1 #25 : V = active - muette connue | B4_EXPERT | +0.02 arbres, sans marge | 64 trios |
| Marche 2 P1 #26 : V = active - muette connue | B4_EXPERT | +0.23 arbres, sans marge | 64 trios |
| Marche 2 P1 #27 : V = active - muette connue | B4_EXPERT | +1.03 arbres, sans marge | 64 trios |
| Marche 2 P1 #28 : V = active - muette connue | B4_EXPERT | +0.48 arbres, sans marge | 64 trios |
| Marche 2 P1 #29 : V = active - muette connue | B4_EXPERT | -0.62 arbres, sans marge | 64 trios |
| Marche 2 P1 #30 : V = active - muette connue | B4_EXPERT | -0.69 arbres, sans marge | 64 trios |

## tir-m2-p1-b4-a

29 déc. 2026 · historique · commit `7d06333` · `labo.py marche2-candidat --volet p1-ablation --profils B4_EXPERT --tuiles 01-15 --graine 20261229`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Marche 2 P1 #01 : V = active - muette connue | B4_EXPERT | -0.36 arbres, sans marge | 64 trios |
| Marche 2 P1 #02 : V = active - muette connue | B4_EXPERT | +0.14 arbres, sans marge | 64 trios |
| Marche 2 P1 #03 : V = active - muette connue | B4_EXPERT | -0.14 arbres, sans marge | 64 trios |
| Marche 2 P1 #04 : V = active - muette connue | B4_EXPERT | -0.14 arbres, sans marge | 64 trios |
| Marche 2 P1 #05 : V = active - muette connue | B4_EXPERT | +0.39 arbres, sans marge | 64 trios |
| Marche 2 P1 #06 : V = active - muette connue | B4_EXPERT | +0.33 arbres, sans marge | 64 trios |
| Marche 2 P1 #07 : V = active - muette connue | B4_EXPERT | -0.23 arbres, sans marge | 64 trios |
| Marche 2 P1 #08 : V = active - muette connue | B4_EXPERT | +0.44 arbres, sans marge | 64 trios |
| Marche 2 P1 #09 : V = active - muette connue | B4_EXPERT | -0.31 arbres, sans marge | 64 trios |
| Marche 2 P1 #10 : V = active - muette connue | B4_EXPERT | +0.42 arbres, sans marge | 64 trios |
| Marche 2 P1 #11 : V = active - muette connue | B4_EXPERT | +0.09 arbres, sans marge | 64 trios |
| Marche 2 P1 #12 : V = active - muette connue | B4_EXPERT | +0.06 arbres, sans marge | 64 trios |
| Marche 2 P1 #13 : V = active - muette connue | B4_EXPERT | -0.06 arbres, sans marge | 64 trios |
| Marche 2 P1 #14 : V = active - muette connue | B4_EXPERT | +0.48 arbres, sans marge | 64 trios |
| Marche 2 P1 #15 : V = active - muette connue | B4_EXPERT | +0.31 arbres, sans marge | 64 trios |

## tir-m2-p1-b3

29 déc. 2026 · historique · commit `fd9689e` · `labo.py marche2-candidat --volet p1-ablation --profils B3_ATTENTIF --tuiles toutes --graine 20261229`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Marche 2 P1 #01 : V = active - muette connue | B3_ATTENTIF | +0.19 arbres, sans marge | 64 trios |
| Marche 2 P1 #02 : V = active - muette connue | B3_ATTENTIF | +0.05 arbres, sans marge | 64 trios |
| Marche 2 P1 #03 : V = active - muette connue | B3_ATTENTIF | -0.75 arbres, sans marge | 64 trios |
| Marche 2 P1 #04 : V = active - muette connue | B3_ATTENTIF | +0.02 arbres, sans marge | 64 trios |
| Marche 2 P1 #05 : V = active - muette connue | B3_ATTENTIF | -0.62 arbres, sans marge | 64 trios |
| Marche 2 P1 #06 : V = active - muette connue | B3_ATTENTIF | -0.03 arbres, sans marge | 64 trios |
| Marche 2 P1 #07 : V = active - muette connue | B3_ATTENTIF | +0.02 arbres, sans marge | 64 trios |
| Marche 2 P1 #08 : V = active - muette connue | B3_ATTENTIF | +0.33 arbres, sans marge | 64 trios |
| Marche 2 P1 #09 : V = active - muette connue | B3_ATTENTIF | -0.02 arbres, sans marge | 64 trios |
| Marche 2 P1 #10 : V = active - muette connue | B3_ATTENTIF | +0.02 arbres, sans marge | 64 trios |
| Marche 2 P1 #11 : V = active - muette connue | B3_ATTENTIF | -0.06 arbres, sans marge | 64 trios |
| Marche 2 P1 #12 : V = active - muette connue | B3_ATTENTIF | -0.06 arbres, sans marge | 64 trios |
| Marche 2 P1 #13 : V = active - muette connue | B3_ATTENTIF | -0.86 arbres, sans marge | 64 trios |
| Marche 2 P1 #14 : V = active - muette connue | B3_ATTENTIF | -1.30 arbres, sans marge | 64 trios |
| Marche 2 P1 #15 : V = active - muette connue | B3_ATTENTIF | -0.30 arbres, sans marge | 64 trios |
| Marche 2 P1 #16 : V = active - muette connue | B3_ATTENTIF | +0.22 arbres, sans marge | 64 trios |
| Marche 2 P1 #17 : V = active - muette connue | B3_ATTENTIF | +0.47 arbres, sans marge | 64 trios |
| Marche 2 P1 #18 : V = active - muette connue | B3_ATTENTIF | +0.16 arbres, sans marge | 64 trios |
| Marche 2 P1 #19 : V = active - muette connue | B3_ATTENTIF | +1.00 arbres, sans marge | 64 trios |
| Marche 2 P1 #20 : V = active - muette connue | B3_ATTENTIF | +0.41 arbres, sans marge | 64 trios |
| Marche 2 P1 #21 : V = active - muette connue | B3_ATTENTIF | -0.14 arbres, sans marge | 64 trios |
| Marche 2 P1 #22 : V = active - muette connue | B3_ATTENTIF | -0.17 arbres, sans marge | 64 trios |
| Marche 2 P1 #23 : V = active - muette connue | B3_ATTENTIF | -0.08 arbres, sans marge | 64 trios |
| Marche 2 P1 #24 : V = active - muette connue | B3_ATTENTIF | +0.83 arbres, sans marge | 64 trios |
| Marche 2 P1 #25 : V = active - muette connue | B3_ATTENTIF | -0.97 arbres, sans marge | 64 trios |
| Marche 2 P1 #26 : V = active - muette connue | B3_ATTENTIF | -0.20 arbres, sans marge | 64 trios |
| Marche 2 P1 #27 : V = active - muette connue | B3_ATTENTIF | -0.23 arbres, sans marge | 64 trios |
| Marche 2 P1 #28 : V = active - muette connue | B3_ATTENTIF | -0.52 arbres, sans marge | 64 trios |
| Marche 2 P1 #29 : V = active - muette connue | B3_ATTENTIF | -1.00 arbres, sans marge | 64 trios |
| Marche 2 P1 #30 : V = active - muette connue | B3_ATTENTIF | -0.19 arbres, sans marge | 64 trios |

## tir-manuel-52104243231

27 déc. 2026 · à jour · commit `6faf3d1` · `labo.py banc --taille complet --workers 4`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Score au banc commun | B0_UNIFORME | 17.97 arbres [17.35 ; 18.58], descriptif | 394 parties |
| Score au banc commun | B1_DEBUTANT | 21.16 arbres [20.49 ; 21.84], descriptif | 394 parties |
| Score au banc commun | B2_FAMILIAL | 23.04 arbres [22.24 ; 23.84], descriptif | 394 parties |
| Score au banc commun | B3_ATTENTIF | 35.56 arbres [34.57 ; 36.55], descriptif | 394 parties |
| Score au banc commun | B4_EXPERT | 34.00 arbres [33.01 ; 35.00], descriptif | 394 parties |
| Score au banc commun | B5_QUASI_OPTIMAL | 34.34 arbres [33.34 ; 35.35], descriptif | 394 parties |

## tir-d3b-sans-appariement

26 déc. 2026 · historique · commit `bb2c472` · `labo.py comparer --variante caiman_recul=true atele_coeur=true toucan_frein=true permutation_16_19=true guepier_sur_place=true ibijau_double_glisse=true insectes_depart_2=true --bots B4_SANS_APPARIEMENT,B3_SANS_APPARIEMENT --max-paires 1536 --precision 0.25 --budget-s 2400 --question Bouquet complet epure sans convention d'appariement`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Bouquet complet epure sans convention d'appariement — {"atele_coeur": true, "caiman_recul": true, "guepier_sur_place": true, "ibijau_double_glisse": true, "insectes_depart_2": true, "permutation_16_19": true, "toucan_frein": true} moins jeu par défaut | B4_SANS_APPARIEMENT | +0.71 arbres [+0.52 ; +0.90], négligeable | 1536 paires |
| Bouquet complet epure sans convention d'appariement — {"atele_coeur": true, "caiman_recul": true, "guepier_sur_place": true, "ibijau_double_glisse": true, "insectes_depart_2": true, "permutation_16_19": true, "toucan_frein": true} moins jeu par défaut | B3_SANS_APPARIEMENT | -1.43 arbres [-1.68 ; -1.18], établi | 1536 paires |

## tir-d3b-recul-seul

26 déc. 2026 · historique · commit `570e698` · `labo.py comparer --variante parade_super_recul=true --robuste --max-paires 1536 --precision 0.25 --budget-s 3000 --question Effet propre de Parade > Seuil -> Recul seul sur le socle`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Effet propre de Parade > Seuil -> Recul seul sur le socle — {"parade_super_recul": true} moins jeu par défaut (objectif CONSERVATION_PURE) | B4_EXPERT | +0.22 arbres [-0.02 ; +0.46], négligeable | 1536 paires |
| Effet propre de Parade > Seuil -> Recul seul sur le socle — {"parade_super_recul": true} moins jeu par défaut | B4_EXPERT | -0.65 arbres [-0.94 ; -0.36], négligeable | 1536 paires |
| Effet propre de Parade > Seuil -> Recul seul sur le socle — {"parade_super_recul": true} moins jeu par défaut (objectif TRIOMPHE_PRIORITAIRE) | B4_EXPERT | -0.17 arbres [-0.41 ; +0.08], négligeable | 1536 paires |
| Effet propre de Parade > Seuil -> Recul seul sur le socle — {"parade_super_recul": true} moins jeu par défaut (objectif CONSERVATION_PURE) | B3_ATTENTIF | +0.17 arbres [-0.04 ; +0.38], négligeable | 192 paires |
| Effet propre de Parade > Seuil -> Recul seul sur le socle — {"parade_super_recul": true} moins jeu par défaut | B3_ATTENTIF | -0.02 arbres [-0.23 ; +0.19], négligeable | 384 paires |
| Effet propre de Parade > Seuil -> Recul seul sur le socle — {"parade_super_recul": true} moins jeu par défaut (objectif TRIOMPHE_PRIORITAIRE) | B3_ATTENTIF | -0.05 arbres [-0.29 ; +0.18], négligeable | 384 paires |

## tir-d3b-opt-ins2

26 déc. 2026 · historique · commit `f513d6c` · `labo.py comparer --reference caiman_recul=true atele_coeur=true toucan_frein=true permutation_16_19=true guepier_sur_place=true --variante caiman_recul=true atele_coeur=true toucan_frein=true permutation_16_19=true guepier_sur_place=true insectes_depart_2=true --robuste --max-paires 1536 --precision 0.25 --budget-s 2400 --question Apport propre du depart a 2 Insectes par-dessus le noyau`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Apport propre du depart a 2 Insectes par-dessus le noyau — {"atele_coeur": true, "caiman_recul": true, "guepier_sur_place": true, "insectes_depart_2": true, "permutation_16_19": true, "toucan_frein": true} moins {"atele_coeur": true, "caiman_recul": true, "guepier_sur_place": true, "permutation_16_19": true, "toucan_frein": true} (objectif CONSERVATION_PURE) | B4_EXPERT | +0.19 arbres [-0.01 ; +0.40], négligeable | 768 paires |
| Apport propre du depart a 2 Insectes par-dessus le noyau — {"atele_coeur": true, "caiman_recul": true, "guepier_sur_place": true, "insectes_depart_2": true, "permutation_16_19": true, "toucan_frein": true} moins {"atele_coeur": true, "caiman_recul": true, "guepier_sur_place": true, "permutation_16_19": true, "toucan_frein": true} | B4_EXPERT | +0.39 arbres [+0.15 ; +0.62], négligeable | 768 paires |
| Apport propre du depart a 2 Insectes par-dessus le noyau — {"atele_coeur": true, "caiman_recul": true, "guepier_sur_place": true, "insectes_depart_2": true, "permutation_16_19": true, "toucan_frein": true} moins {"atele_coeur": true, "caiman_recul": true, "guepier_sur_place": true, "permutation_16_19": true, "toucan_frein": true} (objectif TRIOMPHE_PRIORITAIRE) | B4_EXPERT | +0.43 arbres [+0.20 ; +0.66], négligeable | 768 paires |
| Apport propre du depart a 2 Insectes par-dessus le noyau — {"atele_coeur": true, "caiman_recul": true, "guepier_sur_place": true, "insectes_depart_2": true, "permutation_16_19": true, "toucan_frein": true} moins {"atele_coeur": true, "caiman_recul": true, "guepier_sur_place": true, "permutation_16_19": true, "toucan_frein": true} (objectif CONSERVATION_PURE) | B3_ATTENTIF | +0.27 arbres [+0.06 ; +0.49], négligeable | 192 paires |
| Apport propre du depart a 2 Insectes par-dessus le noyau — {"atele_coeur": true, "caiman_recul": true, "guepier_sur_place": true, "insectes_depart_2": true, "permutation_16_19": true, "toucan_frein": true} moins {"atele_coeur": true, "caiman_recul": true, "guepier_sur_place": true, "permutation_16_19": true, "toucan_frein": true} | B3_ATTENTIF | +0.29 arbres [+0.05 ; +0.54], négligeable | 192 paires |
| Apport propre du depart a 2 Insectes par-dessus le noyau — {"atele_coeur": true, "caiman_recul": true, "guepier_sur_place": true, "insectes_depart_2": true, "permutation_16_19": true, "toucan_frein": true} moins {"atele_coeur": true, "caiman_recul": true, "guepier_sur_place": true, "permutation_16_19": true, "toucan_frein": true} (objectif TRIOMPHE_PRIORITAIRE) | B3_ATTENTIF | +0.21 arbres [+0.00 ; +0.42], négligeable | 192 paires |

## tir-d3b-opt-12-ibijau

26 déc. 2026 · historique · commit `dae943d` · `labo.py comparer --reference caiman_recul=true atele_coeur=true toucan_frein=true permutation_16_19=true guepier_sur_place=true --variante caiman_recul=true atele_coeur=true toucan_frein=true permutation_16_19=true guepier_sur_place=true ibijau_double_glisse=true --avec-tuiles 12 --robuste --max-paires 1536 --precision 0.25 --budget-s 2400 --question Apport propre de #12 Ibijau (2 Glissements) par-dessus le noyau sur ses 64 tables`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Apport propre de #12 Ibijau (2 Glissements) par-dessus le noyau sur ses 64 tables — {"atele_coeur": true, "caiman_recul": true, "guepier_sur_place": true, "ibijau_double_glisse": true, "permutation_16_19": true, "toucan_frein": true} moins {"atele_coeur": true, "caiman_recul": true, "guepier_sur_place": true, "permutation_16_19": true, "toucan_frein": true} (tables avec #12 L'Ibijau) (objectif CONSERVATION_PURE) | B4_EXPERT | -0.19 arbres [-0.39 ; +0.01], négligeable | 768 paires |
| Apport propre de #12 Ibijau (2 Glissements) par-dessus le noyau sur ses 64 tables — {"atele_coeur": true, "caiman_recul": true, "guepier_sur_place": true, "ibijau_double_glisse": true, "permutation_16_19": true, "toucan_frein": true} moins {"atele_coeur": true, "caiman_recul": true, "guepier_sur_place": true, "permutation_16_19": true, "toucan_frein": true} (tables avec #12 L'Ibijau) | B4_EXPERT | -0.07 arbres [-0.24 ; +0.11], négligeable | 768 paires |
| Apport propre de #12 Ibijau (2 Glissements) par-dessus le noyau sur ses 64 tables — {"atele_coeur": true, "caiman_recul": true, "guepier_sur_place": true, "ibijau_double_glisse": true, "permutation_16_19": true, "toucan_frein": true} moins {"atele_coeur": true, "caiman_recul": true, "guepier_sur_place": true, "permutation_16_19": true, "toucan_frein": true} (tables avec #12 L'Ibijau) (objectif TRIOMPHE_PRIORITAIRE) | B4_EXPERT | +0.04 arbres [-0.21 ; +0.28], négligeable | 384 paires |
| Apport propre de #12 Ibijau (2 Glissements) par-dessus le noyau sur ses 64 tables — {"atele_coeur": true, "caiman_recul": true, "guepier_sur_place": true, "ibijau_double_glisse": true, "permutation_16_19": true, "toucan_frein": true} moins {"atele_coeur": true, "caiman_recul": true, "guepier_sur_place": true, "permutation_16_19": true, "toucan_frein": true} (tables avec #12 L'Ibijau) (objectif CONSERVATION_PURE) | B3_ATTENTIF | -2.34 arbres [-2.58 ; -2.10], établi | 1536 paires |
| Apport propre de #12 Ibijau (2 Glissements) par-dessus le noyau sur ses 64 tables — {"atele_coeur": true, "caiman_recul": true, "guepier_sur_place": true, "ibijau_double_glisse": true, "permutation_16_19": true, "toucan_frein": true} moins {"atele_coeur": true, "caiman_recul": true, "guepier_sur_place": true, "permutation_16_19": true, "toucan_frein": true} (tables avec #12 L'Ibijau) | B3_ATTENTIF | -2.20 arbres [-2.44 ; -1.97], établi | 1536 paires |
| Apport propre de #12 Ibijau (2 Glissements) par-dessus le noyau sur ses 64 tables — {"atele_coeur": true, "caiman_recul": true, "guepier_sur_place": true, "ibijau_double_glisse": true, "permutation_16_19": true, "toucan_frein": true} moins {"atele_coeur": true, "caiman_recul": true, "guepier_sur_place": true, "permutation_16_19": true, "toucan_frein": true} (tables avec #12 L'Ibijau) (objectif TRIOMPHE_PRIORITAIRE) | B3_ATTENTIF | -1.62 arbres [-1.86 ; -1.39], établi | 1536 paires |

## tir-d3b-noyau-vs-recul

26 déc. 2026 · historique · commit `d92e197` · `labo.py comparer --reference caiman_recul=true atele_coeur=true toucan_frein=true permutation_16_19=true guepier_sur_place=true --variante parade_super_recul=true caiman_recul=true atele_coeur=true toucan_frein=true permutation_16_19=true guepier_sur_place=true --robuste --max-paires 1536 --precision 0.25 --budget-s 3000 --question Duel direct : ajout de Parade > Seuil -> Recul par-dessus le noyau des remparts`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Duel direct : ajout de Parade > Seuil -> Recul par-dessus le noyau des remparts — {"atele_coeur": true, "caiman_recul": true, "guepier_sur_place": true, "parade_super_recul": true, "permutation_16_19": true, "toucan_frein": true} moins {"atele_coeur": true, "caiman_recul": true, "guepier_sur_place": true, "permutation_16_19": true, "toucan_frein": true} (objectif CONSERVATION_PURE) | B4_EXPERT | +0.62 arbres [+0.38 ; +0.86], négligeable | 768 paires |
| Duel direct : ajout de Parade > Seuil -> Recul par-dessus le noyau des remparts — {"atele_coeur": true, "caiman_recul": true, "guepier_sur_place": true, "parade_super_recul": true, "permutation_16_19": true, "toucan_frein": true} moins {"atele_coeur": true, "caiman_recul": true, "guepier_sur_place": true, "permutation_16_19": true, "toucan_frein": true} | B4_EXPERT | +0.61 arbres [+0.41 ; +0.81], négligeable | 1536 paires |
| Duel direct : ajout de Parade > Seuil -> Recul par-dessus le noyau des remparts — {"atele_coeur": true, "caiman_recul": true, "guepier_sur_place": true, "parade_super_recul": true, "permutation_16_19": true, "toucan_frein": true} moins {"atele_coeur": true, "caiman_recul": true, "guepier_sur_place": true, "permutation_16_19": true, "toucan_frein": true} (objectif TRIOMPHE_PRIORITAIRE) | B4_EXPERT | +0.32 arbres [+0.11 ; +0.53], négligeable | 1536 paires |
| Duel direct : ajout de Parade > Seuil -> Recul par-dessus le noyau des remparts — {"atele_coeur": true, "caiman_recul": true, "guepier_sur_place": true, "parade_super_recul": true, "permutation_16_19": true, "toucan_frein": true} moins {"atele_coeur": true, "caiman_recul": true, "guepier_sur_place": true, "permutation_16_19": true, "toucan_frein": true} (objectif CONSERVATION_PURE) | B3_ATTENTIF | +0.02 arbres [-0.17 ; +0.20], négligeable | 192 paires |
| Duel direct : ajout de Parade > Seuil -> Recul par-dessus le noyau des remparts — {"atele_coeur": true, "caiman_recul": true, "guepier_sur_place": true, "parade_super_recul": true, "permutation_16_19": true, "toucan_frein": true} moins {"atele_coeur": true, "caiman_recul": true, "guepier_sur_place": true, "permutation_16_19": true, "toucan_frein": true} | B3_ATTENTIF | -0.07 arbres [-0.22 ; +0.07], négligeable | 96 paires |
| Duel direct : ajout de Parade > Seuil -> Recul par-dessus le noyau des remparts — {"atele_coeur": true, "caiman_recul": true, "guepier_sur_place": true, "parade_super_recul": true, "permutation_16_19": true, "toucan_frein": true} moins {"atele_coeur": true, "caiman_recul": true, "guepier_sur_place": true, "permutation_16_19": true, "toucan_frein": true} (objectif TRIOMPHE_PRIORITAIRE) | B3_ATTENTIF | +0.08 arbres [-0.11 ; +0.27], négligeable | 192 paires |

## tir-d3b-noyau-epure

26 déc. 2026 · historique · commit `2d0d77e` · `labo.py comparer --variante caiman_recul=true atele_coeur=true toucan_frein=true permutation_16_19=true guepier_sur_place=true --robuste --max-paires 1536 --precision 0.25 --budget-s 3000 --question Noyau des remparts (voie epuree) contre socle`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Noyau des remparts (voie epuree) contre socle — {"atele_coeur": true, "caiman_recul": true, "guepier_sur_place": true, "permutation_16_19": true, "toucan_frein": true} moins jeu par défaut (objectif CONSERVATION_PURE) | B4_EXPERT | -0.07 arbres [-0.35 ; +0.22], négligeable | 1536 paires |
| Noyau des remparts (voie epuree) contre socle — {"atele_coeur": true, "caiman_recul": true, "guepier_sur_place": true, "permutation_16_19": true, "toucan_frein": true} moins jeu par défaut | B4_EXPERT | -1.93 arbres [-2.26 ; -1.61], établi | 1536 paires |
| Noyau des remparts (voie epuree) contre socle — {"atele_coeur": true, "caiman_recul": true, "guepier_sur_place": true, "permutation_16_19": true, "toucan_frein": true} moins jeu par défaut (objectif TRIOMPHE_PRIORITAIRE) | B4_EXPERT | -2.03 arbres [-2.36 ; -1.71], établi | 1536 paires |
| Noyau des remparts (voie epuree) contre socle — {"atele_coeur": true, "caiman_recul": true, "guepier_sur_place": true, "permutation_16_19": true, "toucan_frein": true} moins jeu par défaut (objectif CONSERVATION_PURE) | B3_ATTENTIF | -1.16 arbres [-1.38 ; -0.94], établi | 1536 paires |
| Noyau des remparts (voie epuree) contre socle — {"atele_coeur": true, "caiman_recul": true, "guepier_sur_place": true, "permutation_16_19": true, "toucan_frein": true} moins jeu par défaut | B3_ATTENTIF | -0.99 arbres [-1.21 ; -0.76], établi | 1536 paires |
| Noyau des remparts (voie epuree) contre socle — {"atele_coeur": true, "caiman_recul": true, "guepier_sur_place": true, "permutation_16_19": true, "toucan_frein": true} moins jeu par défaut (objectif TRIOMPHE_PRIORITAIRE) | B3_ATTENTIF | -0.68 arbres [-0.91 ; -0.46], négligeable | 1536 paires |

## tir-d3b-ibijau-sans-humains

26 déc. 2026 · historique · commit `19499ae` · `labo.py comparer --reference caiman_recul=true atele_coeur=true toucan_frein=true permutation_16_19=true guepier_sur_place=true --variante caiman_recul=true atele_coeur=true toucan_frein=true permutation_16_19=true guepier_sur_place=true ibijau_double_glisse=true --sans-tuiles 21,22,23,24,25 --bots B4_EXPERT,B3_ATTENTIF --max-paires 768 --precision 0.25 --budget-s 2400 --question Effet de #12 Ibijau (2 Glissements) sur les 37 tables sans les Humains`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Effet de #12 Ibijau (2 Glissements) sur les 37 tables sans les Humains — {"atele_coeur": true, "caiman_recul": true, "guepier_sur_place": true, "ibijau_double_glisse": true, "permutation_16_19": true, "toucan_frein": true} moins {"atele_coeur": true, "caiman_recul": true, "guepier_sur_place": true, "permutation_16_19": true, "toucan_frein": true} (tables sans #21 Le Rêve de la Guerrière, #22 Le Rêve de l'Activiste, #23 Le Rêve de la Cheffe, #24 Le Rêve du Chamane, #25 Le Rêve de la Petite Fille) | B4_EXPERT | -0.12 arbres [-0.29 ; +0.04], négligeable | 96 paires |
| Effet de #12 Ibijau (2 Glissements) sur les 37 tables sans les Humains — {"atele_coeur": true, "caiman_recul": true, "guepier_sur_place": true, "ibijau_double_glisse": true, "permutation_16_19": true, "toucan_frein": true} moins {"atele_coeur": true, "caiman_recul": true, "guepier_sur_place": true, "permutation_16_19": true, "toucan_frein": true} (tables sans #21 Le Rêve de la Guerrière, #22 Le Rêve de l'Activiste, #23 Le Rêve de la Cheffe, #24 Le Rêve du Chamane, #25 Le Rêve de la Petite Fille) | B3_ATTENTIF | -0.58 arbres [-0.79 ; -0.37], négligeable | 384 paires |

## tir-d3b-complet-epure

26 déc. 2026 · historique · commit `72ada4b` · `labo.py comparer --variante caiman_recul=true atele_coeur=true toucan_frein=true permutation_16_19=true guepier_sur_place=true ibijau_double_glisse=true insectes_depart_2=true --robuste --max-paires 1536 --precision 0.25 --budget-s 3000 --question Bouquet complet epure (noyau + Ibijau x2 + 2 Insectes) contre socle`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Bouquet complet epure (noyau + Ibijau x2 + 2 Insectes) contre socle — {"atele_coeur": true, "caiman_recul": true, "guepier_sur_place": true, "ibijau_double_glisse": true, "insectes_depart_2": true, "permutation_16_19": true, "toucan_frein": true} moins jeu par défaut (objectif CONSERVATION_PURE) | B4_EXPERT | +0.26 arbres [-0.04 ; +0.55], négligeable | 1536 paires |
| Bouquet complet epure (noyau + Ibijau x2 + 2 Insectes) contre socle — {"atele_coeur": true, "caiman_recul": true, "guepier_sur_place": true, "ibijau_double_glisse": true, "insectes_depart_2": true, "permutation_16_19": true, "toucan_frein": true} moins jeu par défaut | B4_EXPERT | -1.52 arbres [-1.85 ; -1.18], établi | 1536 paires |
| Bouquet complet epure (noyau + Ibijau x2 + 2 Insectes) contre socle — {"atele_coeur": true, "caiman_recul": true, "guepier_sur_place": true, "ibijau_double_glisse": true, "insectes_depart_2": true, "permutation_16_19": true, "toucan_frein": true} moins jeu par défaut (objectif TRIOMPHE_PRIORITAIRE) | B4_EXPERT | -1.64 arbres [-1.98 ; -1.30], établi | 1536 paires |
| Bouquet complet epure (noyau + Ibijau x2 + 2 Insectes) contre socle — {"atele_coeur": true, "caiman_recul": true, "guepier_sur_place": true, "ibijau_double_glisse": true, "insectes_depart_2": true, "permutation_16_19": true, "toucan_frein": true} moins jeu par défaut (objectif CONSERVATION_PURE) | B3_ATTENTIF | -1.56 arbres [-1.82 ; -1.30], établi | 1536 paires |
| Bouquet complet epure (noyau + Ibijau x2 + 2 Insectes) contre socle — {"atele_coeur": true, "caiman_recul": true, "guepier_sur_place": true, "ibijau_double_glisse": true, "insectes_depart_2": true, "permutation_16_19": true, "toucan_frein": true} moins jeu par défaut | B3_ATTENTIF | -1.37 arbres [-1.62 ; -1.12], établi | 1536 paires |
| Bouquet complet epure (noyau + Ibijau x2 + 2 Insectes) contre socle — {"atele_coeur": true, "caiman_recul": true, "guepier_sur_place": true, "ibijau_double_glisse": true, "insectes_depart_2": true, "permutation_16_19": true, "toucan_frein": true} moins jeu par défaut (objectif TRIOMPHE_PRIORITAIRE) | B3_ATTENTIF | -0.93 arbres [-1.18 ; -0.69], établi | 1536 paires |

## tir-d3b-carte-18-guepier

26 déc. 2026 · historique · commit `ddcf218` · `labo.py comparer --variante guepier_sur_place=true --avec-tuiles 18 --robuste --max-paires 1536 --precision 0.25 --budget-s 2400 --question Isolation #18 Guepier (Sur place +0 Seuil sans condition) sur ses 64 tables`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Isolation #18 Guepier (Sur place +0 Seuil sans condition) sur ses 64 tables — {"guepier_sur_place": true} moins jeu par défaut (tables avec #18 Le Guêpier des Hautes Cimes) (objectif CONSERVATION_PURE) | B4_EXPERT | +0.95 arbres [+0.66 ; +1.25], établi | 1536 paires |
| Isolation #18 Guepier (Sur place +0 Seuil sans condition) sur ses 64 tables — {"guepier_sur_place": true} moins jeu par défaut (tables avec #18 Le Guêpier des Hautes Cimes) | B4_EXPERT | -0.73 arbres [-1.05 ; -0.40], établi | 1536 paires |
| Isolation #18 Guepier (Sur place +0 Seuil sans condition) sur ses 64 tables — {"guepier_sur_place": true} moins jeu par défaut (tables avec #18 Le Guêpier des Hautes Cimes) (objectif TRIOMPHE_PRIORITAIRE) | B4_EXPERT | -2.07 arbres [-2.40 ; -1.74], établi | 1536 paires |
| Isolation #18 Guepier (Sur place +0 Seuil sans condition) sur ses 64 tables — {"guepier_sur_place": true} moins jeu par défaut (tables avec #18 Le Guêpier des Hautes Cimes) (objectif CONSERVATION_PURE) | B3_ATTENTIF | +0.21 arbres [-0.02 ; +0.43], négligeable | 384 paires |
| Isolation #18 Guepier (Sur place +0 Seuil sans condition) sur ses 64 tables — {"guepier_sur_place": true} moins jeu par défaut (tables avec #18 Le Guêpier des Hautes Cimes) | B3_ATTENTIF | +0.22 arbres [-0.02 ; +0.45], négligeable | 384 paires |
| Isolation #18 Guepier (Sur place +0 Seuil sans condition) sur ses 64 tables — {"guepier_sur_place": true} moins jeu par défaut (tables avec #18 Le Guêpier des Hautes Cimes) (objectif TRIOMPHE_PRIORITAIRE) | B3_ATTENTIF | +0.06 arbres [-0.16 ; +0.27], négligeable | 768 paires |

## tir-d3b-carte-16-19-perm

26 déc. 2026 · historique · commit `e7ed7dc` · `labo.py comparer --variante permutation_16_19=true --robuste --max-paires 1536 --precision 0.25 --budget-s 2400 --question Isolation permutation #16 Termitiere (+1 Def+Ins) / #19 Ruche (Clairiere)`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Isolation permutation #16 Termitiere (+1 Def+Ins) / #19 Ruche (Clairiere) — {"permutation_16_19": true} moins jeu par défaut (objectif CONSERVATION_PURE) | B4_EXPERT | +0.15 arbres [-0.10 ; +0.41], négligeable | 1536 paires |
| Isolation permutation #16 Termitiere (+1 Def+Ins) / #19 Ruche (Clairiere) — {"permutation_16_19": true} moins jeu par défaut | B4_EXPERT | -1.09 arbres [-1.38 ; -0.81], établi | 1536 paires |
| Isolation permutation #16 Termitiere (+1 Def+Ins) / #19 Ruche (Clairiere) — {"permutation_16_19": true} moins jeu par défaut (objectif TRIOMPHE_PRIORITAIRE) | B4_EXPERT | -0.60 arbres [-0.86 ; -0.33], négligeable | 1536 paires |
| Isolation permutation #16 Termitiere (+1 Def+Ins) / #19 Ruche (Clairiere) — {"permutation_16_19": true} moins jeu par défaut (objectif CONSERVATION_PURE) | B3_ATTENTIF | +0.07 arbres [-0.15 ; +0.29], négligeable | 384 paires |
| Isolation permutation #16 Termitiere (+1 Def+Ins) / #19 Ruche (Clairiere) — {"permutation_16_19": true} moins jeu par défaut | B3_ATTENTIF | +0.05 arbres [-0.15 ; +0.26], négligeable | 384 paires |
| Isolation permutation #16 Termitiere (+1 Def+Ins) / #19 Ruche (Clairiere) — {"permutation_16_19": true} moins jeu par défaut (objectif TRIOMPHE_PRIORITAIRE) | B3_ATTENTIF | -0.19 arbres [-0.44 ; +0.05], négligeable | 384 paires |

## tir-d3b-carte-05-toucan

26 déc. 2026 · historique · commit `f07c09b` · `labo.py comparer --variante toucan_frein=true --avec-tuiles 5 --robuste --max-paires 1536 --precision 0.25 --budget-s 2400 --question Isolation #05 Toucan toco (Avance max 1 parcelle) sur ses 64 tables`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Isolation #05 Toucan toco (Avance max 1 parcelle) sur ses 64 tables — {"toucan_frein": true} moins jeu par défaut (tables avec #05 Le Toucan toco) (objectif CONSERVATION_PURE) | B4_EXPERT | -0.30 arbres [-0.59 ; -0.02], négligeable | 1536 paires |
| Isolation #05 Toucan toco (Avance max 1 parcelle) sur ses 64 tables — {"toucan_frein": true} moins jeu par défaut (tables avec #05 Le Toucan toco) | B4_EXPERT | -1.80 arbres [-2.11 ; -1.49], établi | 1536 paires |
| Isolation #05 Toucan toco (Avance max 1 parcelle) sur ses 64 tables — {"toucan_frein": true} moins jeu par défaut (tables avec #05 Le Toucan toco) (objectif TRIOMPHE_PRIORITAIRE) | B4_EXPERT | -1.70 arbres [-2.03 ; -1.37], établi | 1536 paires |
| Isolation #05 Toucan toco (Avance max 1 parcelle) sur ses 64 tables — {"toucan_frein": true} moins jeu par défaut (tables avec #05 Le Toucan toco) (objectif CONSERVATION_PURE) | B3_ATTENTIF | -0.50 arbres [-0.71 ; -0.29], négligeable | 1536 paires |
| Isolation #05 Toucan toco (Avance max 1 parcelle) sur ses 64 tables — {"toucan_frein": true} moins jeu par défaut (tables avec #05 Le Toucan toco) | B3_ATTENTIF | -0.48 arbres [-0.69 ; -0.26], négligeable | 1536 paires |
| Isolation #05 Toucan toco (Avance max 1 parcelle) sur ses 64 tables — {"toucan_frein": true} moins jeu par défaut (tables avec #05 Le Toucan toco) (objectif TRIOMPHE_PRIORITAIRE) | B3_ATTENTIF | -0.20 arbres [-0.44 ; +0.04], négligeable | 1536 paires |

## tir-d3b-carte-03-atele

26 déc. 2026 · historique · commit `1e14ce6` · `labo.py comparer --variante atele_coeur=true --avec-tuiles 3 --robuste --max-paires 1536 --precision 0.25 --budget-s 2400 --question Isolation #03 Atele (+1 defense Coeur frontiere) sur ses 64 tables`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Isolation #03 Atele (+1 defense Coeur frontiere) sur ses 64 tables — {"atele_coeur": true} moins jeu par défaut (tables avec #03 L'Atèle) (objectif CONSERVATION_PURE) | B4_EXPERT | -0.57 arbres [-0.87 ; -0.27], négligeable | 1536 paires |
| Isolation #03 Atele (+1 defense Coeur frontiere) sur ses 64 tables — {"atele_coeur": true} moins jeu par défaut (tables avec #03 L'Atèle) | B4_EXPERT | -2.10 arbres [-2.42 ; -1.77], établi | 1536 paires |
| Isolation #03 Atele (+1 defense Coeur frontiere) sur ses 64 tables — {"atele_coeur": true} moins jeu par défaut (tables avec #03 L'Atèle) (objectif TRIOMPHE_PRIORITAIRE) | B4_EXPERT | -1.39 arbres [-1.70 ; -1.07], établi | 1536 paires |
| Isolation #03 Atele (+1 defense Coeur frontiere) sur ses 64 tables — {"atele_coeur": true} moins jeu par défaut (tables avec #03 L'Atèle) (objectif CONSERVATION_PURE) | B3_ATTENTIF | -1.92 arbres [-2.15 ; -1.68], établi | 1536 paires |
| Isolation #03 Atele (+1 defense Coeur frontiere) sur ses 64 tables — {"atele_coeur": true} moins jeu par défaut (tables avec #03 L'Atèle) | B3_ATTENTIF | -1.69 arbres [-1.93 ; -1.45], établi | 1536 paires |
| Isolation #03 Atele (+1 defense Coeur frontiere) sur ses 64 tables — {"atele_coeur": true} moins jeu par défaut (tables avec #03 L'Atèle) (objectif TRIOMPHE_PRIORITAIRE) | B3_ATTENTIF | -0.91 arbres [-1.17 ; -0.65], établi | 1536 paires |

## tir-d3b-carte-01-caiman

26 déc. 2026 · historique · commit `00f0d95` · `labo.py comparer --variante caiman_recul=true --avec-tuiles 1 --robuste --max-paires 1536 --precision 0.25 --budget-s 2400 --question Isolation #01 Caiman noir (Recul apres Combat) sur ses 64 tables`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Isolation #01 Caiman noir (Recul apres Combat) sur ses 64 tables — {"caiman_recul": true} moins jeu par défaut (tables avec #01 Le Caïman noir) (objectif CONSERVATION_PURE) | B4_EXPERT | -0.37 arbres [-0.65 ; -0.08], négligeable | 1536 paires |
| Isolation #01 Caiman noir (Recul apres Combat) sur ses 64 tables — {"caiman_recul": true} moins jeu par défaut (tables avec #01 Le Caïman noir) | B4_EXPERT | -2.16 arbres [-2.47 ; -1.84], établi | 1536 paires |
| Isolation #01 Caiman noir (Recul apres Combat) sur ses 64 tables — {"caiman_recul": true} moins jeu par défaut (tables avec #01 Le Caïman noir) (objectif TRIOMPHE_PRIORITAIRE) | B4_EXPERT | -1.26 arbres [-1.57 ; -0.95], établi | 1536 paires |
| Isolation #01 Caiman noir (Recul apres Combat) sur ses 64 tables — {"caiman_recul": true} moins jeu par défaut (tables avec #01 Le Caïman noir) (objectif CONSERVATION_PURE) | B3_ATTENTIF | -0.87 arbres [-1.08 ; -0.65], établi | 1536 paires |
| Isolation #01 Caiman noir (Recul apres Combat) sur ses 64 tables — {"caiman_recul": true} moins jeu par défaut (tables avec #01 Le Caïman noir) | B3_ATTENTIF | -0.78 arbres [-1.01 ; -0.56], établi | 1536 paires |
| Isolation #01 Caiman noir (Recul apres Combat) sur ses 64 tables — {"caiman_recul": true} moins jeu par défaut (tables avec #01 Le Caïman noir) (objectif TRIOMPHE_PRIORITAIRE) | B3_ATTENTIF | -0.65 arbres [-0.88 ; -0.41], négligeable | 1536 paires |

## tir-d3b-banc-options

26 déc. 2026 · historique · commit `847831d` · `labo.py banc-d3b --presets noyau_ibijau,noyau_ins2 --paires 1024 --budget-s 3000 --question Banc D3B noyau + Ibijau x2 et noyau + 2 Insectes au depart`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Volet 3B (preset=noyau_ibijau) moins réf. socle | B1_DEBUTANT | +0.00 arbres [+0.00 ; +0.00], non établi | 1024 paires |
| Volet 3B (preset=noyau_ibijau) moins réf. socle | B3_ATTENTIF | -1.59 arbres [-1.88 ; -1.30], établi | 1024 paires |
| Volet 3B (preset=noyau_ibijau) moins réf. socle | B4_EXPERT | -1.90 arbres [-2.28 ; -1.52], établi | 1024 paires |
| Volet 3B (preset=noyau_ins2) moins réf. socle | B1_DEBUTANT | +0.22 arbres [+0.16 ; +0.27], établi | 1024 paires |
| Volet 3B (preset=noyau_ins2) moins réf. socle | B3_ATTENTIF | -0.79 arbres [-1.06 ; -0.53], établi | 1024 paires |
| Volet 3B (preset=noyau_ins2) moins réf. socle | B4_EXPERT | -1.52 arbres [-1.91 ; -1.14], établi | 1024 paires |

## tir-d3b-banc-noyau

26 déc. 2026 · historique · commit `46d62c7` · `labo.py banc-d3b --presets socle,recul_seul,noyau,noyau_recul --paires 1024 --budget-s 3000 --question Banc D3B socle vs recul seul vs noyau remparts (epure et avec recul)`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Volet 3B (preset=socle) moins réf. socle | B1_DEBUTANT | +0.00 arbres [+0.00 ; +0.00], non établi | 1024 paires |
| Volet 3B (preset=socle) moins réf. socle | B3_ATTENTIF | +0.00 arbres [+0.00 ; +0.00], non établi | 1024 paires |
| Volet 3B (preset=socle) moins réf. socle | B4_EXPERT | +0.00 arbres [+0.00 ; +0.00], non établi | 1024 paires |
| Volet 3B (preset=recul_seul) moins réf. socle | B1_DEBUTANT | +0.22 arbres [+0.12 ; +0.32], établi | 1024 paires |
| Volet 3B (preset=recul_seul) moins réf. socle | B3_ATTENTIF | -0.01 arbres [-0.17 ; +0.14], non établi | 1024 paires |
| Volet 3B (preset=recul_seul) moins réf. socle | B4_EXPERT | -0.76 arbres [-1.11 ; -0.41], établi | 1024 paires |
| Volet 3B (preset=noyau) moins réf. socle | B1_DEBUTANT | +0.00 arbres [+0.00 ; +0.00], non établi | 1024 paires |
| Volet 3B (preset=noyau) moins réf. socle | B3_ATTENTIF | -0.97 arbres [-1.24 ; -0.71], établi | 1024 paires |
| Volet 3B (preset=noyau) moins réf. socle | B4_EXPERT | -1.85 arbres [-2.23 ; -1.47], établi | 1024 paires |
| Volet 3B (preset=noyau_recul) moins réf. socle | B1_DEBUTANT | +0.22 arbres [+0.12 ; +0.32], établi | 1024 paires |
| Volet 3B (preset=noyau_recul) moins réf. socle | B3_ATTENTIF | -0.86 arbres [-1.12 ; -0.59], établi | 1024 paires |
| Volet 3B (preset=noyau_recul) moins réf. socle | B4_EXPERT | -1.49 arbres [-1.89 ; -1.10], établi | 1024 paires |

## tir-d3b-banc-complets

26 déc. 2026 · historique · commit `cec8594` · `labo.py banc-d3b --presets complet_epure,complet_recul --paires 1024 --budget-s 3000 --question Banc D3B bouquets complets (epure vs avec recul sur Parade > Seuil)`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Volet 3B (preset=complet_epure) moins réf. socle | B1_DEBUTANT | +0.22 arbres [+0.16 ; +0.27], établi | 1024 paires |
| Volet 3B (preset=complet_epure) moins réf. socle | B3_ATTENTIF | -1.37 arbres [-1.66 ; -1.07], établi | 1024 paires |
| Volet 3B (preset=complet_epure) moins réf. socle | B4_EXPERT | -1.57 arbres [-1.96 ; -1.19], établi | 1024 paires |
| Volet 3B (preset=complet_recul) moins réf. socle | B1_DEBUTANT | +0.41 arbres [+0.29 ; +0.52], établi | 1024 paires |
| Volet 3B (preset=complet_recul) moins réf. socle | B3_ATTENTIF | -1.22 arbres [-1.51 ; -0.92], établi | 1024 paires |
| Volet 3B (preset=complet_recul) moins réf. socle | B4_EXPERT | -1.19 arbres [-1.57 ; -0.80], établi | 1024 paires |

## tir-d3b-apport-recul-b4

26 déc. 2026 · historique · commit `c07ea8d` · `labo.py apport --fort B4_EXPERT --neutre B1_DEBUTANT --jeu parade_super_recul=true caiman_recul=true atele_coeur=true toucan_frein=true permutation_16_19=true guepier_sur_place=true ibijau_double_glisse=true insectes_depart_2=true --blocs 192 --budget-s 3000 --question Apport Shapley des 6 Peuples (B4/B1) sous le bouquet complet + Recul Parade`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Équipe toute B4_EXPERT moins équipe toute B1_DEBUTANT | B4_EXPERT, B1_DEBUTANT | +12.00 arbres [+10.86 ; +13.14], établi | 192 blocs |
| Apport du jeu des MAMMIFERES (siège tenu par B4_EXPERT au lieu de B1_DEBUTANT) | B4_EXPERT, B1_DEBUTANT | +1.15 arbres [+0.79 ; +1.52], établi | 144 blocs |
| Apport du jeu des REPTILES (siège tenu par B4_EXPERT au lieu de B1_DEBUTANT) | B4_EXPERT, B1_DEBUTANT | +3.84 arbres [+3.41 ; +4.27], établi | 145 blocs |
| Apport du jeu des OISEAUX (siège tenu par B4_EXPERT au lieu de B1_DEBUTANT) | B4_EXPERT, B1_DEBUTANT | +1.16 arbres [+0.81 ; +1.52], établi | 144 blocs |
| Apport du jeu des HUMAINS (siège tenu par B4_EXPERT au lieu de B1_DEBUTANT) | B4_EXPERT, B1_DEBUTANT | +6.15 arbres [+5.47 ; +6.84], établi | 144 blocs |
| Apport du jeu des ENTITES (siège tenu par B4_EXPERT au lieu de B1_DEBUTANT) | B4_EXPERT, B1_DEBUTANT | +1.85 arbres [+1.44 ; +2.26], établi | 144 blocs |
| Apport du jeu des INSECTES (siège tenu par B4_EXPERT au lieu de B1_DEBUTANT) | B4_EXPERT, B1_DEBUTANT | +1.83 arbres [+1.45 ; +2.20], établi | 143 blocs |

## tir-d3b-apport-noyau-b4

26 déc. 2026 · historique · commit `2720366` · `labo.py apport --fort B4_EXPERT --neutre B1_DEBUTANT --jeu caiman_recul=true atele_coeur=true toucan_frein=true permutation_16_19=true guepier_sur_place=true --blocs 192 --budget-s 3000 --question Apport Shapley des 6 Peuples (B4/B1) sous le noyau des remparts`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Équipe toute B4_EXPERT moins équipe toute B1_DEBUTANT | B4_EXPERT, B1_DEBUTANT | +11.28 arbres [+10.23 ; +12.33], établi | 192 blocs |
| Apport du jeu des MAMMIFERES (siège tenu par B4_EXPERT au lieu de B1_DEBUTANT) | B4_EXPERT, B1_DEBUTANT | +1.08 arbres [+0.73 ; +1.42], établi | 144 blocs |
| Apport du jeu des REPTILES (siège tenu par B4_EXPERT au lieu de B1_DEBUTANT) | B4_EXPERT, B1_DEBUTANT | +3.78 arbres [+3.36 ; +4.21], établi | 145 blocs |
| Apport du jeu des OISEAUX (siège tenu par B4_EXPERT au lieu de B1_DEBUTANT) | B4_EXPERT, B1_DEBUTANT | +0.91 arbres [+0.58 ; +1.24], établi | 144 blocs |
| Apport du jeu des HUMAINS (siège tenu par B4_EXPERT au lieu de B1_DEBUTANT) | B4_EXPERT, B1_DEBUTANT | +5.96 arbres [+5.28 ; +6.65], établi | 144 blocs |
| Apport du jeu des ENTITES (siège tenu par B4_EXPERT au lieu de B1_DEBUTANT) | B4_EXPERT, B1_DEBUTANT | +1.83 arbres [+1.43 ; +2.23], établi | 144 blocs |
| Apport du jeu des INSECTES (siège tenu par B4_EXPERT au lieu de B1_DEBUTANT) | B4_EXPERT, B1_DEBUTANT | +1.46 arbres [+1.09 ; +1.82], établi | 143 blocs |

## tir-d3b-apport-noyau-b3

26 déc. 2026 · historique · commit `9754f4c` · `labo.py apport --fort B3_ATTENTIF --neutre B2_FAMILIAL --jeu caiman_recul=true atele_coeur=true toucan_frein=true permutation_16_19=true guepier_sur_place=true --blocs 384 --budget-s 1800 --question Apport Shapley des 6 Peuples (B3/B2) sous le noyau des remparts`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Équipe toute B3_ATTENTIF moins équipe toute B2_FAMILIAL | B3_ATTENTIF, B2_FAMILIAL | +10.80 arbres [+10.05 ; +11.56], établi | 384 blocs |
| Apport du jeu des MAMMIFERES (siège tenu par B3_ATTENTIF au lieu de B2_FAMILIAL) | B3_ATTENTIF, B2_FAMILIAL | +1.52 arbres [+1.22 ; +1.83], établi | 290 blocs |
| Apport du jeu des REPTILES (siège tenu par B3_ATTENTIF au lieu de B2_FAMILIAL) | B3_ATTENTIF, B2_FAMILIAL | +2.78 arbres [+2.45 ; +3.11], établi | 288 blocs |
| Apport du jeu des OISEAUX (siège tenu par B3_ATTENTIF au lieu de B2_FAMILIAL) | B3_ATTENTIF, B2_FAMILIAL | +1.84 arbres [+1.57 ; +2.11], établi | 288 blocs |
| Apport du jeu des HUMAINS (siège tenu par B3_ATTENTIF au lieu de B2_FAMILIAL) | B3_ATTENTIF, B2_FAMILIAL | +3.75 arbres [+3.30 ; +4.20], établi | 288 blocs |
| Apport du jeu des ENTITES (siège tenu par B3_ATTENTIF au lieu de B2_FAMILIAL) | B3_ATTENTIF, B2_FAMILIAL | +2.23 arbres [+1.95 ; +2.51], établi | 288 blocs |
| Apport du jeu des INSECTES (siège tenu par B3_ATTENTIF au lieu de B2_FAMILIAL) | B3_ATTENTIF, B2_FAMILIAL | +2.29 arbres [+2.01 ; +2.58], établi | 286 blocs |

## tir-d3b-apport-complet-b4

26 déc. 2026 · historique · commit `aedd5e5` · `labo.py apport --fort B4_EXPERT --neutre B1_DEBUTANT --jeu caiman_recul=true atele_coeur=true toucan_frein=true permutation_16_19=true guepier_sur_place=true ibijau_double_glisse=true insectes_depart_2=true --blocs 192 --budget-s 3000 --question Apport Shapley des 6 Peuples (B4/B1) sous le bouquet complet epure`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Équipe toute B4_EXPERT moins équipe toute B1_DEBUTANT | B4_EXPERT, B1_DEBUTANT | +11.63 arbres [+10.55 ; +12.71], établi | 192 blocs |
| Apport du jeu des MAMMIFERES (siège tenu par B4_EXPERT au lieu de B1_DEBUTANT) | B4_EXPERT, B1_DEBUTANT | +1.10 arbres [+0.75 ; +1.45], établi | 144 blocs |
| Apport du jeu des REPTILES (siège tenu par B4_EXPERT au lieu de B1_DEBUTANT) | B4_EXPERT, B1_DEBUTANT | +3.76 arbres [+3.32 ; +4.19], établi | 145 blocs |
| Apport du jeu des OISEAUX (siège tenu par B4_EXPERT au lieu de B1_DEBUTANT) | B4_EXPERT, B1_DEBUTANT | +0.99 arbres [+0.63 ; +1.34], établi | 144 blocs |
| Apport du jeu des HUMAINS (siège tenu par B4_EXPERT au lieu de B1_DEBUTANT) | B4_EXPERT, B1_DEBUTANT | +6.17 arbres [+5.47 ; +6.87], établi | 144 blocs |
| Apport du jeu des ENTITES (siège tenu par B4_EXPERT au lieu de B1_DEBUTANT) | B4_EXPERT, B1_DEBUTANT | +1.89 arbres [+1.50 ; +2.29], établi | 144 blocs |
| Apport du jeu des INSECTES (siège tenu par B4_EXPERT au lieu de B1_DEBUTANT) | B4_EXPERT, B1_DEBUTANT | +1.58 arbres [+1.20 ; +1.96], établi | 143 blocs |

## tir-d3b-apport-complet-b3

26 déc. 2026 · historique · commit `873bdf3` · `labo.py apport --fort B3_ATTENTIF --neutre B2_FAMILIAL --jeu caiman_recul=true atele_coeur=true toucan_frein=true permutation_16_19=true guepier_sur_place=true ibijau_double_glisse=true insectes_depart_2=true --blocs 384 --budget-s 1800 --question Apport Shapley des 6 Peuples (B3/B2) sous le bouquet complet epure`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Équipe toute B3_ATTENTIF moins équipe toute B2_FAMILIAL | B3_ATTENTIF, B2_FAMILIAL | +10.00 arbres [+9.27 ; +10.73], établi | 384 blocs |
| Apport du jeu des MAMMIFERES (siège tenu par B3_ATTENTIF au lieu de B2_FAMILIAL) | B3_ATTENTIF, B2_FAMILIAL | +1.31 arbres [+0.99 ; +1.63], établi | 290 blocs |
| Apport du jeu des REPTILES (siège tenu par B3_ATTENTIF au lieu de B2_FAMILIAL) | B3_ATTENTIF, B2_FAMILIAL | +2.51 arbres [+2.19 ; +2.83], établi | 288 blocs |
| Apport du jeu des OISEAUX (siège tenu par B3_ATTENTIF au lieu de B2_FAMILIAL) | B3_ATTENTIF, B2_FAMILIAL | +1.66 arbres [+1.38 ; +1.93], établi | 288 blocs |
| Apport du jeu des HUMAINS (siège tenu par B3_ATTENTIF au lieu de B2_FAMILIAL) | B3_ATTENTIF, B2_FAMILIAL | +3.70 arbres [+3.26 ; +4.15], établi | 288 blocs |
| Apport du jeu des ENTITES (siège tenu par B3_ATTENTIF au lieu de B2_FAMILIAL) | B3_ATTENTIF, B2_FAMILIAL | +2.15 arbres [+1.87 ; +2.42], établi | 288 blocs |
| Apport du jeu des INSECTES (siège tenu par B3_ATTENTIF au lieu de B2_FAMILIAL) | B3_ATTENTIF, B2_FAMILIAL | +2.01 arbres [+1.73 ; +2.29], établi | 286 blocs |

## tir-d3a-sans-appariement

26 déc. 2026 · historique · commit `737827d` · `labo.py comparer --variante parade_maintien=true parade_couche=super --bots B4_SANS_APPARIEMENT,B3_SANS_APPARIEMENT --max-paires 1536 --precision 0.25 --budget-s 2400 --question Controle sans convention d'appariement sur maintien + super`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Controle sans convention d'appariement sur maintien + super — {"parade_couche": "super", "parade_maintien": true} moins jeu par défaut | B4_SANS_APPARIEMENT | +1.25 arbres [+1.00 ; +1.51], établi | 1536 paires |
| Controle sans convention d'appariement sur maintien + super — {"parade_couche": "super", "parade_maintien": true} moins jeu par défaut | B3_SANS_APPARIEMENT | +0.64 arbres [+0.42 ; +0.85], négligeable | 768 paires |

## tir-d3a-p4-retour

26 déc. 2026 · historique · commit `3492b3a` · `labo.py banc-d3a --pistes 1-1-3-3-3 --maintien false --couche aucun,super,toute --paires 1024 --budget-s 3000 --question Banc D3A piste 1-1-3-3-3 avec retour des Defenseurs (3 cas)`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Volet 3A (piste=1-1-3-3-3, maintien=False, couche=aucun) moins réf. | B1_DEBUTANT | +2.46 arbres [+2.22 ; +2.69], établi | 1024 paires |
| Volet 3A (piste=1-1-3-3-3, maintien=False, couche=aucun) moins réf. | B3_ATTENTIF | +1.17 arbres [+0.91 ; +1.42], établi | 1024 paires |
| Volet 3A (piste=1-1-3-3-3, maintien=False, couche=aucun) moins réf. | B4_EXPERT | +0.68 arbres [+0.29 ; +1.07], établi | 1024 paires |
| Volet 3A (piste=1-1-3-3-3, maintien=False, couche=super) moins réf. | B1_DEBUTANT | +4.13 arbres [+3.86 ; +4.39], établi | 1024 paires |
| Volet 3A (piste=1-1-3-3-3, maintien=False, couche=super) moins réf. | B3_ATTENTIF | +1.68 arbres [+1.40 ; +1.95], établi | 1024 paires |
| Volet 3A (piste=1-1-3-3-3, maintien=False, couche=super) moins réf. | B4_EXPERT | +1.09 arbres [+0.69 ; +1.49], établi | 1024 paires |
| Volet 3A (piste=1-1-3-3-3, maintien=False, couche=toute) moins réf. | B1_DEBUTANT | +7.10 arbres [+6.80 ; +7.40], établi | 1024 paires |
| Volet 3A (piste=1-1-3-3-3, maintien=False, couche=toute) moins réf. | B3_ATTENTIF | +3.06 arbres [+2.76 ; +3.35], établi | 1024 paires |
| Volet 3A (piste=1-1-3-3-3, maintien=False, couche=toute) moins réf. | B4_EXPERT | +2.27 arbres [+1.85 ; +2.69], établi | 1024 paires |

## tir-d3a-p4-maintien

26 déc. 2026 · historique · commit `6fddf6b` · `labo.py banc-d3a --pistes 1-1-3-3-3 --maintien true --couche aucun,super,toute --paires 1024 --budget-s 3000 --question Banc D3A piste 1-1-3-3-3 avec maintien des Defenseurs (3 cas)`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Volet 3A (piste=1-1-3-3-3, maintien=True, couche=aucun) moins réf. | B1_DEBUTANT | +3.47 arbres [+3.20 ; +3.73], établi | 1024 paires |
| Volet 3A (piste=1-1-3-3-3, maintien=True, couche=aucun) moins réf. | B3_ATTENTIF | +1.38 arbres [+1.11 ; +1.65], établi | 1024 paires |
| Volet 3A (piste=1-1-3-3-3, maintien=True, couche=aucun) moins réf. | B4_EXPERT | +0.65 arbres [+0.25 ; +1.04], établi | 1024 paires |
| Volet 3A (piste=1-1-3-3-3, maintien=True, couche=super) moins réf. | B1_DEBUTANT | +5.13 arbres [+4.85 ; +5.42], établi | 1024 paires |
| Volet 3A (piste=1-1-3-3-3, maintien=True, couche=super) moins réf. | B3_ATTENTIF | +1.93 arbres [+1.64 ; +2.23], établi | 1024 paires |
| Volet 3A (piste=1-1-3-3-3, maintien=True, couche=super) moins réf. | B4_EXPERT | +1.30 arbres [+0.90 ; +1.69], établi | 1024 paires |
| Volet 3A (piste=1-1-3-3-3, maintien=True, couche=toute) moins réf. | B1_DEBUTANT | +7.73 arbres [+7.41 ; +8.04], établi | 1024 paires |
| Volet 3A (piste=1-1-3-3-3, maintien=True, couche=toute) moins réf. | B3_ATTENTIF | +3.29 arbres [+2.99 ; +3.60], établi | 1024 paires |
| Volet 3A (piste=1-1-3-3-3, maintien=True, couche=toute) moins réf. | B4_EXPERT | +2.17 arbres [+1.75 ; +2.59], établi | 1024 paires |

## tir-d3a-p3-retour

26 déc. 2026 · historique · commit `145b40c` · `labo.py banc-d3a --pistes 2-2-2-2-3 --maintien false --couche aucun,super,toute --paires 1024 --budget-s 3000 --question Banc D3A piste 2-2-2-2-3 avec retour des Defenseurs (3 cas)`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Volet 3A (piste=2-2-2-2-3, maintien=False, couche=aucun) moins réf. | B1_DEBUTANT | +7.72 arbres [+7.43 ; +8.01], établi | 1024 paires |
| Volet 3A (piste=2-2-2-2-3, maintien=False, couche=aucun) moins réf. | B3_ATTENTIF | +3.51 arbres [+3.22 ; +3.81], établi | 1024 paires |
| Volet 3A (piste=2-2-2-2-3, maintien=False, couche=aucun) moins réf. | B4_EXPERT | +3.67 arbres [+3.27 ; +4.07], établi | 1024 paires |
| Volet 3A (piste=2-2-2-2-3, maintien=False, couche=super) moins réf. | B1_DEBUTANT | +9.68 arbres [+9.35 ; +10.00], établi | 1024 paires |
| Volet 3A (piste=2-2-2-2-3, maintien=False, couche=super) moins réf. | B3_ATTENTIF | +4.15 arbres [+3.83 ; +4.46], établi | 1024 paires |
| Volet 3A (piste=2-2-2-2-3, maintien=False, couche=super) moins réf. | B4_EXPERT | +4.53 arbres [+4.10 ; +4.96], établi | 1024 paires |
| Volet 3A (piste=2-2-2-2-3, maintien=False, couche=toute) moins réf. | B1_DEBUTANT | +13.05 arbres [+12.68 ; +13.41], établi | 1024 paires |
| Volet 3A (piste=2-2-2-2-3, maintien=False, couche=toute) moins réf. | B3_ATTENTIF | +5.59 arbres [+5.25 ; +5.92], établi | 1024 paires |
| Volet 3A (piste=2-2-2-2-3, maintien=False, couche=toute) moins réf. | B4_EXPERT | +5.71 arbres [+5.26 ; +6.15], établi | 1024 paires |

## tir-d3a-p3-maintien

26 déc. 2026 · historique · commit `bb15ac1` · `labo.py banc-d3a --pistes 2-2-2-2-3 --maintien true --couche aucun,super,toute --paires 1024 --budget-s 3000 --question Banc D3A piste 2-2-2-2-3 avec maintien des Defenseurs (3 cas)`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Volet 3A (piste=2-2-2-2-3, maintien=True, couche=aucun) moins réf. | B1_DEBUTANT | +8.76 arbres [+8.45 ; +9.06], établi | 1024 paires |
| Volet 3A (piste=2-2-2-2-3, maintien=True, couche=aucun) moins réf. | B3_ATTENTIF | +3.74 arbres [+3.44 ; +4.04], établi | 1024 paires |
| Volet 3A (piste=2-2-2-2-3, maintien=True, couche=aucun) moins réf. | B4_EXPERT | +3.87 arbres [+3.46 ; +4.28], établi | 1024 paires |
| Volet 3A (piste=2-2-2-2-3, maintien=True, couche=super) moins réf. | B1_DEBUTANT | +10.71 arbres [+10.38 ; +11.04], établi | 1024 paires |
| Volet 3A (piste=2-2-2-2-3, maintien=True, couche=super) moins réf. | B3_ATTENTIF | +4.44 arbres [+4.12 ; +4.75], établi | 1024 paires |
| Volet 3A (piste=2-2-2-2-3, maintien=True, couche=super) moins réf. | B4_EXPERT | +4.48 arbres [+4.05 ; +4.91], établi | 1024 paires |
| Volet 3A (piste=2-2-2-2-3, maintien=True, couche=toute) moins réf. | B1_DEBUTANT | +13.60 arbres [+13.22 ; +13.96], établi | 1024 paires |
| Volet 3A (piste=2-2-2-2-3, maintien=True, couche=toute) moins réf. | B3_ATTENTIF | +5.85 arbres [+5.50 ; +6.19], établi | 1024 paires |
| Volet 3A (piste=2-2-2-2-3, maintien=True, couche=toute) moins réf. | B4_EXPERT | +5.65 arbres [+5.22 ; +6.09], établi | 1024 paires |

## tir-d3a-p2-retour

26 déc. 2026 · historique · commit `0b3e2db` · `labo.py banc-d3a --pistes 1-2-2-3-3 --maintien false --couche aucun,super,toute --paires 1024 --budget-s 3000 --question Banc D3A piste 1-2-2-3-3 avec retour des Defenseurs (3 cas)`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Volet 3A (piste=1-2-2-3-3, maintien=False, couche=aucun) moins réf. | B1_DEBUTANT | +4.06 arbres [+3.82 ; +4.31], établi | 1024 paires |
| Volet 3A (piste=1-2-2-3-3, maintien=False, couche=aucun) moins réf. | B3_ATTENTIF | +2.00 arbres [+1.74 ; +2.26], établi | 1024 paires |
| Volet 3A (piste=1-2-2-3-3, maintien=False, couche=aucun) moins réf. | B4_EXPERT | +1.47 arbres [+1.07 ; +1.87], établi | 1024 paires |
| Volet 3A (piste=1-2-2-3-3, maintien=False, couche=super) moins réf. | B1_DEBUTANT | +5.75 arbres [+5.46 ; +6.04], établi | 1024 paires |
| Volet 3A (piste=1-2-2-3-3, maintien=False, couche=super) moins réf. | B3_ATTENTIF | +2.56 arbres [+2.28 ; +2.84], établi | 1024 paires |
| Volet 3A (piste=1-2-2-3-3, maintien=False, couche=super) moins réf. | B4_EXPERT | +1.85 arbres [+1.43 ; +2.27], établi | 1024 paires |
| Volet 3A (piste=1-2-2-3-3, maintien=False, couche=toute) moins réf. | B1_DEBUTANT | +8.51 arbres [+8.20 ; +8.83], établi | 1024 paires |
| Volet 3A (piste=1-2-2-3-3, maintien=False, couche=toute) moins réf. | B3_ATTENTIF | +3.75 arbres [+3.45 ; +4.06], établi | 1024 paires |
| Volet 3A (piste=1-2-2-3-3, maintien=False, couche=toute) moins réf. | B4_EXPERT | +3.13 arbres [+2.70 ; +3.57], établi | 1024 paires |

## tir-d3a-p2-maintien

26 déc. 2026 · historique · commit `6df6090` · `labo.py banc-d3a --pistes 1-2-2-3-3 --maintien true --couche aucun,super,toute --paires 1024 --budget-s 3000 --question Banc D3A piste 1-2-2-3-3 avec maintien des Defenseurs (3 cas)`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Volet 3A (piste=1-2-2-3-3, maintien=True, couche=aucun) moins réf. | B1_DEBUTANT | +5.08 arbres [+4.82 ; +5.35], établi | 1024 paires |
| Volet 3A (piste=1-2-2-3-3, maintien=True, couche=aucun) moins réf. | B3_ATTENTIF | +2.17 arbres [+1.91 ; +2.43], établi | 1024 paires |
| Volet 3A (piste=1-2-2-3-3, maintien=True, couche=aucun) moins réf. | B4_EXPERT | +1.71 arbres [+1.31 ; +2.12], établi | 1024 paires |
| Volet 3A (piste=1-2-2-3-3, maintien=True, couche=super) moins réf. | B1_DEBUTANT | +6.57 arbres [+6.28 ; +6.86], établi | 1024 paires |
| Volet 3A (piste=1-2-2-3-3, maintien=True, couche=super) moins réf. | B3_ATTENTIF | +2.71 arbres [+2.42 ; +3.00], établi | 1024 paires |
| Volet 3A (piste=1-2-2-3-3, maintien=True, couche=super) moins réf. | B4_EXPERT | +1.94 arbres [+1.53 ; +2.35], établi | 1024 paires |
| Volet 3A (piste=1-2-2-3-3, maintien=True, couche=toute) moins réf. | B1_DEBUTANT | +9.15 arbres [+8.82 ; +9.48], établi | 1024 paires |
| Volet 3A (piste=1-2-2-3-3, maintien=True, couche=toute) moins réf. | B3_ATTENTIF | +4.05 arbres [+3.73 ; +4.36], établi | 1024 paires |
| Volet 3A (piste=1-2-2-3-3, maintien=True, couche=toute) moins réf. | B4_EXPERT | +3.02 arbres [+2.59 ; +3.45], établi | 1024 paires |

## tir-d3a-p1-retour

26 déc. 2026 · historique · commit `7e0a12a` · `labo.py banc-d3a --pistes 1-1-2-3-4 --maintien false --couche aucun,super,toute --paires 1024 --budget-s 3000 --question Banc D3A piste 1-1-2-3-4 avec retour des Defenseurs (3 cas)`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Volet 3A (piste=1-1-2-3-4, maintien=False, couche=aucun) moins réf. | B1_DEBUTANT | +0.00 arbres [+0.00 ; +0.00], non établi | 1024 paires |
| Volet 3A (piste=1-1-2-3-4, maintien=False, couche=aucun) moins réf. | B3_ATTENTIF | +0.00 arbres [+0.00 ; +0.00], non établi | 1024 paires |
| Volet 3A (piste=1-1-2-3-4, maintien=False, couche=aucun) moins réf. | B4_EXPERT | +0.00 arbres [+0.00 ; +0.00], non établi | 1024 paires |
| Volet 3A (piste=1-1-2-3-4, maintien=False, couche=super) moins réf. | B1_DEBUTANT | +1.42 arbres [+1.26 ; +1.59], établi | 1024 paires |
| Volet 3A (piste=1-1-2-3-4, maintien=False, couche=super) moins réf. | B3_ATTENTIF | +0.33 arbres [+0.21 ; +0.45], établi | 1024 paires |
| Volet 3A (piste=1-1-2-3-4, maintien=False, couche=super) moins réf. | B4_EXPERT | +0.91 arbres [+0.54 ; +1.27], établi | 1024 paires |
| Volet 3A (piste=1-1-2-3-4, maintien=False, couche=toute) moins réf. | B1_DEBUTANT | +4.80 arbres [+4.54 ; +5.06], établi | 1024 paires |
| Volet 3A (piste=1-1-2-3-4, maintien=False, couche=toute) moins réf. | B3_ATTENTIF | +1.57 arbres [+1.35 ; +1.79], établi | 1024 paires |
| Volet 3A (piste=1-1-2-3-4, maintien=False, couche=toute) moins réf. | B4_EXPERT | +2.79 arbres [+2.37 ; +3.22], établi | 1024 paires |

## tir-d3a-p1-maintien

26 déc. 2026 · historique · commit `035535c` · `labo.py banc-d3a --pistes 1-1-2-3-4 --maintien true --couche aucun,super,toute --paires 1024 --budget-s 3000 --question Banc D3A piste 1-1-2-3-4 avec maintien des Defenseurs (3 cas)`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Volet 3A (piste=1-1-2-3-4, maintien=True, couche=aucun) moins réf. | B1_DEBUTANT | +0.80 arbres [+0.64 ; +0.95], établi | 1024 paires |
| Volet 3A (piste=1-1-2-3-4, maintien=True, couche=aucun) moins réf. | B3_ATTENTIF | +0.14 arbres [-0.01 ; +0.30], non établi | 1024 paires |
| Volet 3A (piste=1-1-2-3-4, maintien=True, couche=aucun) moins réf. | B4_EXPERT | +0.42 arbres [+0.13 ; +0.70], établi | 1024 paires |
| Volet 3A (piste=1-1-2-3-4, maintien=True, couche=super) moins réf. | B1_DEBUTANT | +2.30 arbres [+2.10 ; +2.50], établi | 1024 paires |
| Volet 3A (piste=1-1-2-3-4, maintien=True, couche=super) moins réf. | B3_ATTENTIF | +0.46 arbres [+0.27 ; +0.65], établi | 1024 paires |
| Volet 3A (piste=1-1-2-3-4, maintien=True, couche=super) moins réf. | B4_EXPERT | +1.04 arbres [+0.67 ; +1.41], établi | 1024 paires |
| Volet 3A (piste=1-1-2-3-4, maintien=True, couche=toute) moins réf. | B1_DEBUTANT | +5.34 arbres [+5.06 ; +5.62], établi | 1024 paires |
| Volet 3A (piste=1-1-2-3-4, maintien=True, couche=toute) moins réf. | B3_ATTENTIF | +1.70 arbres [+1.46 ; +1.94], établi | 1024 paires |
| Volet 3A (piste=1-1-2-3-4, maintien=True, couche=toute) moins réf. | B4_EXPERT | +2.70 arbres [+2.28 ; +3.12], établi | 1024 paires |

## tir-d3a-axe-toute

26 déc. 2026 · historique · commit `d1e965e` · `labo.py comparer --variante parade_couche=toute --robuste --max-paires 1536 --precision 0.25 --budget-s 3000 --question Effet propre de parade_couche=toute (6 cellules B4/B3 x 3 objectifs)`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Effet propre de parade_couche=toute (6 cellules B4/B3 x 3 objectifs) — {"parade_couche": "toute"} moins jeu par défaut (objectif CONSERVATION_PURE) | B4_EXPERT | +3.91 arbres [+3.59 ; +4.23], établi | 1536 paires |
| Effet propre de parade_couche=toute (6 cellules B4/B3 x 3 objectifs) — {"parade_couche": "toute"} moins jeu par défaut | B4_EXPERT | +2.55 arbres [+2.21 ; +2.89], établi | 1536 paires |
| Effet propre de parade_couche=toute (6 cellules B4/B3 x 3 objectifs) — {"parade_couche": "toute"} moins jeu par défaut (objectif TRIOMPHE_PRIORITAIRE) | B4_EXPERT | +2.11 arbres [+1.77 ; +2.46], établi | 1536 paires |
| Effet propre de parade_couche=toute (6 cellules B4/B3 x 3 objectifs) — {"parade_couche": "toute"} moins jeu par défaut (objectif CONSERVATION_PURE) | B3_ATTENTIF | +1.62 arbres [+1.40 ; +1.85], établi | 768 paires |
| Effet propre de parade_couche=toute (6 cellules B4/B3 x 3 objectifs) — {"parade_couche": "toute"} moins jeu par défaut | B3_ATTENTIF | +1.60 arbres [+1.36 ; +1.84], établi | 768 paires |
| Effet propre de parade_couche=toute (6 cellules B4/B3 x 3 objectifs) — {"parade_couche": "toute"} moins jeu par défaut (objectif TRIOMPHE_PRIORITAIRE) | B3_ATTENTIF | +1.76 arbres [+1.52 ; +2.00], établi | 768 paires |

## tir-d3a-axe-super

26 déc. 2026 · historique · commit `224eed2` · `labo.py comparer --variante parade_couche=super --robuste --max-paires 1536 --precision 0.25 --budget-s 3000 --question Effet propre de parade_couche=super (6 cellules B4/B3 x 3 objectifs)`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Effet propre de parade_couche=super (6 cellules B4/B3 x 3 objectifs) — {"parade_couche": "super"} moins jeu par défaut (objectif CONSERVATION_PURE) | B4_EXPERT | +0.94 arbres [+0.66 ; +1.22], établi | 1536 paires |
| Effet propre de parade_couche=super (6 cellules B4/B3 x 3 objectifs) — {"parade_couche": "super"} moins jeu par défaut | B4_EXPERT | +0.51 arbres [+0.22 ; +0.81], négligeable | 1536 paires |
| Effet propre de parade_couche=super (6 cellules B4/B3 x 3 objectifs) — {"parade_couche": "super"} moins jeu par défaut (objectif TRIOMPHE_PRIORITAIRE) | B4_EXPERT | +0.56 arbres [+0.27 ; +0.85], négligeable | 1536 paires |
| Effet propre de parade_couche=super (6 cellules B4/B3 x 3 objectifs) — {"parade_couche": "super"} moins jeu par défaut (objectif CONSERVATION_PURE) | B3_ATTENTIF | +0.41 arbres [+0.24 ; +0.58], négligeable | 384 paires |
| Effet propre de parade_couche=super (6 cellules B4/B3 x 3 objectifs) — {"parade_couche": "super"} moins jeu par défaut | B3_ATTENTIF | +0.20 arbres [-0.04 ; +0.43], négligeable | 96 paires |
| Effet propre de parade_couche=super (6 cellules B4/B3 x 3 objectifs) — {"parade_couche": "super"} moins jeu par défaut (objectif TRIOMPHE_PRIORITAIRE) | B3_ATTENTIF | +0.39 arbres [+0.15 ; +0.62], négligeable | 96 paires |

## tir-d3a-axe-maintien

26 déc. 2026 · historique · commit `034280b` · `labo.py comparer --variante parade_maintien=true --robuste --max-paires 1536 --precision 0.25 --budget-s 3000 --question Effet propre de parade_maintien=true (6 cellules B4/B3 x 3 objectifs)`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Effet propre de parade_maintien=true (6 cellules B4/B3 x 3 objectifs) — {"parade_maintien": true} moins jeu par défaut (objectif CONSERVATION_PURE) | B4_EXPERT | +0.22 arbres [+0.03 ; +0.41], négligeable | 1536 paires |
| Effet propre de parade_maintien=true (6 cellules B4/B3 x 3 objectifs) — {"parade_maintien": true} moins jeu par défaut | B4_EXPERT | +0.31 arbres [+0.09 ; +0.54], négligeable | 1536 paires |
| Effet propre de parade_maintien=true (6 cellules B4/B3 x 3 objectifs) — {"parade_maintien": true} moins jeu par défaut (objectif TRIOMPHE_PRIORITAIRE) | B4_EXPERT | +0.53 arbres [+0.30 ; +0.77], négligeable | 1536 paires |
| Effet propre de parade_maintien=true (6 cellules B4/B3 x 3 objectifs) — {"parade_maintien": true} moins jeu par défaut (objectif CONSERVATION_PURE) | B3_ATTENTIF | +0.12 arbres [-0.13 ; +0.37], négligeable | 384 paires |
| Effet propre de parade_maintien=true (6 cellules B4/B3 x 3 objectifs) — {"parade_maintien": true} moins jeu par défaut | B3_ATTENTIF | +0.08 arbres [-0.14 ; +0.30], négligeable | 384 paires |
| Effet propre de parade_maintien=true (6 cellules B4/B3 x 3 objectifs) — {"parade_maintien": true} moins jeu par défaut (objectif TRIOMPHE_PRIORITAIRE) | B3_ATTENTIF | +0.23 arbres [+0.00 ; +0.46], négligeable | 384 paires |

## tir-d2ter-vs-fixe5

26 déc. 2026 · historique · commit `577f462` · `labo.py comparer --reference gardiens_vague1=true tambour_appel=true oubli_case_entiere=true --variante gardiens_vague1=true tambour_appel=true oubli_case_entiere=true oubli_zone_fixe=5 --robuste --max-paires 1536 --precision 0.25 --budget-s 3000 --question Temoin borne fixe 1..5 partout moins Dossier 2ter module (1..5 / 1..4)`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Temoin borne fixe 1..5 partout moins Dossier 2ter module (1..5 / 1..4) — {"gardiens_vague1": true, "oubli_case_entiere": true, "oubli_zone_fixe": 5, "tambour_appel": true} moins {"gardiens_vague1": true, "oubli_case_entiere": true, "tambour_appel": true} (objectif CONSERVATION_PURE) | B4_EXPERT | +0.24 arbres [-0.00 ; +0.49], négligeable | 384 paires |
| Temoin borne fixe 1..5 partout moins Dossier 2ter module (1..5 / 1..4) — {"gardiens_vague1": true, "oubli_case_entiere": true, "oubli_zone_fixe": 5, "tambour_appel": true} moins {"gardiens_vague1": true, "oubli_case_entiere": true, "tambour_appel": true} | B4_EXPERT | +0.36 arbres [+0.12 ; +0.60], négligeable | 768 paires |
| Temoin borne fixe 1..5 partout moins Dossier 2ter module (1..5 / 1..4) — {"gardiens_vague1": true, "oubli_case_entiere": true, "oubli_zone_fixe": 5, "tambour_appel": true} moins {"gardiens_vague1": true, "oubli_case_entiere": true, "tambour_appel": true} (objectif TRIOMPHE_PRIORITAIRE) | B4_EXPERT | +0.50 arbres [+0.30 ; +0.69], négligeable | 1536 paires |
| Temoin borne fixe 1..5 partout moins Dossier 2ter module (1..5 / 1..4) — {"gardiens_vague1": true, "oubli_case_entiere": true, "oubli_zone_fixe": 5, "tambour_appel": true} moins {"gardiens_vague1": true, "oubli_case_entiere": true, "tambour_appel": true} (objectif CONSERVATION_PURE) | B3_ATTENTIF | +0.70 arbres [+0.47 ; +0.92], négligeable | 384 paires |
| Temoin borne fixe 1..5 partout moins Dossier 2ter module (1..5 / 1..4) — {"gardiens_vague1": true, "oubli_case_entiere": true, "oubli_zone_fixe": 5, "tambour_appel": true} moins {"gardiens_vague1": true, "oubli_case_entiere": true, "tambour_appel": true} | B3_ATTENTIF | +0.59 arbres [+0.36 ; +0.82], négligeable | 384 paires |
| Temoin borne fixe 1..5 partout moins Dossier 2ter module (1..5 / 1..4) — {"gardiens_vague1": true, "oubli_case_entiere": true, "oubli_zone_fixe": 5, "tambour_appel": true} moins {"gardiens_vague1": true, "oubli_case_entiere": true, "tambour_appel": true} (objectif TRIOMPHE_PRIORITAIRE) | B3_ATTENTIF | +0.71 arbres [+0.47 ; +0.95], négligeable | 384 paires |

## tir-d2ter-vs-fixe4

26 déc. 2026 · historique · commit `1938472` · `labo.py comparer --reference gardiens_vague1=true tambour_appel=true oubli_case_entiere=true --variante gardiens_vague1=true tambour_appel=true oubli_case_entiere=true oubli_zone_fixe=4 --robuste --max-paires 1536 --precision 0.25 --budget-s 3000 --question Temoin borne fixe 1..4 partout moins Dossier 2ter module (1..5 / 1..4)`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Temoin borne fixe 1..4 partout moins Dossier 2ter module (1..5 / 1..4) — {"gardiens_vague1": true, "oubli_case_entiere": true, "oubli_zone_fixe": 4, "tambour_appel": true} moins {"gardiens_vague1": true, "oubli_case_entiere": true, "tambour_appel": true} (objectif CONSERVATION_PURE) | B4_EXPERT | +0.00 arbres [-0.15 ; +0.15], négligeable | 96 paires |
| Temoin borne fixe 1..4 partout moins Dossier 2ter module (1..5 / 1..4) — {"gardiens_vague1": true, "oubli_case_entiere": true, "oubli_zone_fixe": 4, "tambour_appel": true} moins {"gardiens_vague1": true, "oubli_case_entiere": true, "tambour_appel": true} | B4_EXPERT | +0.10 arbres [-0.02 ; +0.23], négligeable | 96 paires |
| Temoin borne fixe 1..4 partout moins Dossier 2ter module (1..5 / 1..4) — {"gardiens_vague1": true, "oubli_case_entiere": true, "oubli_zone_fixe": 4, "tambour_appel": true} moins {"gardiens_vague1": true, "oubli_case_entiere": true, "tambour_appel": true} (objectif TRIOMPHE_PRIORITAIRE) | B4_EXPERT | -0.10 arbres [-0.30 ; +0.09], négligeable | 96 paires |
| Temoin borne fixe 1..4 partout moins Dossier 2ter module (1..5 / 1..4) — {"gardiens_vague1": true, "oubli_case_entiere": true, "oubli_zone_fixe": 4, "tambour_appel": true} moins {"gardiens_vague1": true, "oubli_case_entiere": true, "tambour_appel": true} (objectif CONSERVATION_PURE) | B3_ATTENTIF | -0.12 arbres [-0.32 ; +0.07], négligeable | 96 paires |
| Temoin borne fixe 1..4 partout moins Dossier 2ter module (1..5 / 1..4) — {"gardiens_vague1": true, "oubli_case_entiere": true, "oubli_zone_fixe": 4, "tambour_appel": true} moins {"gardiens_vague1": true, "oubli_case_entiere": true, "tambour_appel": true} | B3_ATTENTIF | -0.09 arbres [-0.28 ; +0.09], négligeable | 96 paires |
| Temoin borne fixe 1..4 partout moins Dossier 2ter module (1..5 / 1..4) — {"gardiens_vague1": true, "oubli_case_entiere": true, "oubli_zone_fixe": 4, "tambour_appel": true} moins {"gardiens_vague1": true, "oubli_case_entiere": true, "tambour_appel": true} (objectif TRIOMPHE_PRIORITAIRE) | B3_ATTENTIF | -0.09 arbres [-0.28 ; +0.09], négligeable | 96 paires |

## tir-d2ter-usages-b4

26 déc. 2026 · historique · commit `0c01987` · `labo.py usages --bot B4_EXPERT --jeu gardiens_vague1=true tambour_appel=true oubli_case_entiere=true --blocs 192 --budget-s 3000 --question Usages des pions (B4) sous Dossier 2ter`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Perte de la table privée d'un usage : aucun chantier : plus rien ne se construit | B4_EXPERT | +9.35 arbres [+8.38 ; +10.32], établi | 192 blocs |
| Perte de la table privée d'un usage : aucun Gardien construit | B4_EXPERT | +0.78 arbres [+0.01 ; +1.56], établi | 192 blocs |
| Perte de la table privée d'un usage : aucun Rêve construit | B4_EXPERT | +5.52 arbres [+4.54 ; +6.50], établi | 192 blocs |
| Perte de la table privée d'un usage : aucun Nid construit | B4_EXPERT | +0.06 arbres [-0.85 ; +0.98], non établi | 192 blocs |
| Perte de la table privée d'un usage : on ne construit que des Gardiens | B4_EXPERT | +6.46 arbres [+5.47 ; +7.45], établi | 192 blocs |
| Perte de la table privée d'un usage : on ne construit que des Rêves | B4_EXPERT | +1.25 arbres [+0.34 ; +2.16], établi | 192 blocs |
| Perte de la table privée d'un usage : on ne construit que des Nids | B4_EXPERT | +7.43 arbres [+6.48 ; +8.37], établi | 192 blocs |
| Perte de la table privée d'un usage : 2e pose jamais dans la forêt d'un autre | B4_EXPERT | +1.95 arbres [+1.24 ; +2.65], établi | 192 blocs |
| Perte de la table privée d'un usage : 2e pose jamais sur son propre rayon | B4_EXPERT | +0.29 arbres [-0.19 ; +0.78], non établi | 192 blocs |
| Perte de la table privée d'un usage : 1re pose en forêt seulement | B4_EXPERT | +5.86 arbres [+4.96 ; +6.76], établi | 192 blocs |
| Perte de la table privée d'un usage : personne sur un Rêve actif | B4_EXPERT | +6.47 arbres [+5.50 ; +7.43], établi | 192 blocs |
| Perte de la table privée d'un usage : personne sur un Gardien actif | B4_EXPERT | +0.12 arbres [-0.15 ; +0.40], non établi | 192 blocs |
| Perte de la table privée d'un usage : personne sur un sanctuaire | B4_EXPERT | +0.39 arbres [+0.17 ; +0.60], établi | 192 blocs |
| Perte de la table privée d'un usage : sans le Tambour | B4_EXPERT | +2.46 arbres [+1.71 ; +3.21], établi | 192 blocs |
| Perte de la table privée d'un usage : sans le Tambour, sur les seules tables où siègent les HUMAINS | B4_EXPERT | +3.28 arbres [+2.32 ; +4.25], établi | 192 blocs |
| Perte de la table privée d'un usage : sans le Duel | B4_EXPERT | +0.98 arbres [+0.53 ; +1.43], établi | 192 blocs |
| Perte de la table privée d'un usage : sans le Duel, sur les seules tables où siègent les MAMMIFERES | B4_EXPERT | +1.31 arbres [+0.71 ; +1.90], établi | 192 blocs |
| Perte de la table privée d'un usage : aucun Enracinement choisi (celui de fin de Tour 7 reste automatique) | B4_EXPERT | -0.37 arbres [-0.76 ; +0.02], non établi | 192 blocs |
| Perte de la table privée d'un usage : aucune Infiltration | B4_EXPERT | +2.83 arbres [+1.71 ; +3.95], établi | 192 blocs |
| Perte de la table privée d'un usage : aucun Piège tendu | B4_EXPERT | +2.14 arbres [+1.47 ; +2.80], établi | 192 blocs |
| Perte de la table privée d'un usage : aucun Piège tendu, sur les seules tables où siègent les REPTILES | B4_EXPERT | +2.83 arbres [+1.98 ; +3.68], établi | 192 blocs |

## tir-d2ter-usages-b3

26 déc. 2026 · historique · commit `9be83e1` · `labo.py usages --bot B3_ATTENTIF --jeu gardiens_vague1=true tambour_appel=true oubli_case_entiere=true --blocs 384 --budget-s 600 --question Usages des pions (B3) sous Dossier 2ter`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Perte de la table privée d'un usage : aucun chantier : plus rien ne se construit | B3_ATTENTIF | +10.66 arbres [+9.98 ; +11.33], établi | 384 blocs |
| Perte de la table privée d'un usage : aucun Gardien construit | B3_ATTENTIF | -0.34 arbres [-0.86 ; +0.17], non établi | 384 blocs |
| Perte de la table privée d'un usage : aucun Rêve construit | B3_ATTENTIF | +3.74 arbres [+3.21 ; +4.27], établi | 384 blocs |
| Perte de la table privée d'un usage : aucun Nid construit | B3_ATTENTIF | +0.86 arbres [+0.35 ; +1.36], établi | 384 blocs |
| Perte de la table privée d'un usage : on ne construit que des Gardiens | B3_ATTENTIF | +5.06 arbres [+4.41 ; +5.71], établi | 384 blocs |
| Perte de la table privée d'un usage : on ne construit que des Rêves | B3_ATTENTIF | +0.27 arbres [-0.42 ; +0.97], non établi | 384 blocs |
| Perte de la table privée d'un usage : on ne construit que des Nids | B3_ATTENTIF | +6.51 arbres [+5.89 ; +7.14], établi | 384 blocs |
| Perte de la table privée d'un usage : 2e pose jamais dans la forêt d'un autre | B3_ATTENTIF | +0.50 arbres [+0.21 ; +0.79], établi | 384 blocs |
| Perte de la table privée d'un usage : 2e pose jamais sur son propre rayon | B3_ATTENTIF | +0.24 arbres [+0.09 ; +0.40], établi | 384 blocs |
| Perte de la table privée d'un usage : 1re pose en forêt seulement | B3_ATTENTIF | +3.67 arbres [+3.12 ; +4.22], établi | 384 blocs |
| Perte de la table privée d'un usage : personne sur un Rêve actif | B3_ATTENTIF | +3.93 arbres [+3.40 ; +4.45], établi | 384 blocs |
| Perte de la table privée d'un usage : personne sur un Gardien actif | B3_ATTENTIF | +2.03 arbres [+1.59 ; +2.47], établi | 384 blocs |
| Perte de la table privée d'un usage : personne sur un sanctuaire | B3_ATTENTIF | -0.00 arbres [-0.04 ; +0.03], non établi | 384 blocs |
| Perte de la table privée d'un usage : sans le Tambour | B3_ATTENTIF | +3.78 arbres [+3.26 ; +4.30], établi | 384 blocs |
| Perte de la table privée d'un usage : sans le Tambour, sur les seules tables où siègent les HUMAINS | B3_ATTENTIF | +5.04 arbres [+4.40 ; +5.67], établi | 384 blocs |
| Perte de la table privée d'un usage : sans le Duel | B3_ATTENTIF | +0.39 arbres [+0.21 ; +0.56], établi | 384 blocs |
| Perte de la table privée d'un usage : sans le Duel, sur les seules tables où siègent les MAMMIFERES | B3_ATTENTIF | +0.51 arbres [+0.28 ; +0.74], établi | 384 blocs |
| Perte de la table privée d'un usage : aucun Enracinement choisi (celui de fin de Tour 7 reste automatique) | B3_ATTENTIF | +0.22 arbres [-0.03 ; +0.47], non établi | 384 blocs |
| Perte de la table privée d'un usage : aucune Infiltration | B3_ATTENTIF | +1.98 arbres [+1.38 ; +2.59], établi | 384 blocs |
| Perte de la table privée d'un usage : aucun Piège tendu | B3_ATTENTIF | +1.04 arbres [+0.67 ; +1.40], établi | 384 blocs |
| Perte de la table privée d'un usage : aucun Piège tendu, sur les seules tables où siègent les REPTILES | B3_ATTENTIF | +1.38 arbres [+0.90 ; +1.87], établi | 384 blocs |

## tir-d2ter-sans-humains

26 déc. 2026 · historique · commit `cf938d0` · `labo.py comparer --variante gardiens_vague1=true tambour_appel=true oubli_case_entiere=true --sans-tuiles 21,22,23,24,25 --bots B4_EXPERT,B3_ATTENTIF --max-paires 768 --precision 0.25 --budget-s 2400 --question Dossier 2ter sur les tables sans les Humains (Entites seules ou 0 Onirique)`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Dossier 2ter sur les tables sans les Humains (Entites seules ou 0 Onirique) — {"gardiens_vague1": true, "oubli_case_entiere": true, "tambour_appel": true} moins jeu par défaut (tables sans #21 Le Rêve de la Guerrière, #22 Le Rêve de l'Activiste, #23 Le Rêve de la Cheffe, #24 Le Rêve du Chamane, #25 Le Rêve de la Petite Fille) | B4_EXPERT | -0.61 arbres [-0.87 ; -0.35], négligeable | 768 paires |
| Dossier 2ter sur les tables sans les Humains (Entites seules ou 0 Onirique) — {"gardiens_vague1": true, "oubli_case_entiere": true, "tambour_appel": true} moins jeu par défaut (tables sans #21 Le Rêve de la Guerrière, #22 Le Rêve de l'Activiste, #23 Le Rêve de la Cheffe, #24 Le Rêve du Chamane, #25 Le Rêve de la Petite Fille) | B3_ATTENTIF | -0.34 arbres [-0.54 ; -0.15], négligeable | 384 paires |

## tir-d2ter-sans-appariement

26 déc. 2026 · historique · commit `543e80b` · `labo.py comparer --variante gardiens_vague1=true tambour_appel=true oubli_case_entiere=true --bots B4_SANS_APPARIEMENT,B3_SANS_APPARIEMENT --max-paires 1536 --precision 0.25 --budget-s 2400 --question Dossier 2ter sans convention d'appariement`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Dossier 2ter sans convention d'appariement — {"gardiens_vague1": true, "oubli_case_entiere": true, "tambour_appel": true} moins jeu par défaut | B4_SANS_APPARIEMENT | -0.88 arbres [-1.11 ; -0.65], établi | 1536 paires |
| Dossier 2ter sans convention d'appariement — {"gardiens_vague1": true, "oubli_case_entiere": true, "tambour_appel": true} moins jeu par défaut | B3_SANS_APPARIEMENT | -0.88 arbres [-1.11 ; -0.66], établi | 1536 paires |

## tir-d2ter-plus-cheffe

26 déc. 2026 · historique · commit `5082395` · `labo.py comparer --reference gardiens_vague1=true tambour_appel=true oubli_case_entiere=true --variante gardiens_vague1=true tambour_appel=true oubli_case_entiere=true cheffe_chantier_entame=true --avec-tuiles 23 --robuste --max-paires 1536 --precision 0.25 --budget-s 3000 --question Effet propre de La Cheffe sur chantier entame par-dessus Dossier 2ter (64 tables #23)`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Effet propre de La Cheffe sur chantier entame par-dessus Dossier 2ter (64 tables #23) — {"cheffe_chantier_entame": true, "gardiens_vague1": true, "oubli_case_entiere": true, "tambour_appel": true} moins {"gardiens_vague1": true, "oubli_case_entiere": true, "tambour_appel": true} (tables avec #23 Le Rêve de la Cheffe) (objectif CONSERVATION_PURE) | B4_EXPERT | -0.71 arbres [-0.93 ; -0.50], négligeable | 1536 paires |
| Effet propre de La Cheffe sur chantier entame par-dessus Dossier 2ter (64 tables #23) — {"cheffe_chantier_entame": true, "gardiens_vague1": true, "oubli_case_entiere": true, "tambour_appel": true} moins {"gardiens_vague1": true, "oubli_case_entiere": true, "tambour_appel": true} (tables avec #23 Le Rêve de la Cheffe) | B4_EXPERT | -0.89 arbres [-1.16 ; -0.62], établi | 1536 paires |
| Effet propre de La Cheffe sur chantier entame par-dessus Dossier 2ter (64 tables #23) — {"cheffe_chantier_entame": true, "gardiens_vague1": true, "oubli_case_entiere": true, "tambour_appel": true} moins {"gardiens_vague1": true, "oubli_case_entiere": true, "tambour_appel": true} (tables avec #23 Le Rêve de la Cheffe) (objectif TRIOMPHE_PRIORITAIRE) | B4_EXPERT | -1.67 arbres [-1.97 ; -1.37], établi | 1536 paires |
| Effet propre de La Cheffe sur chantier entame par-dessus Dossier 2ter (64 tables #23) — {"cheffe_chantier_entame": true, "gardiens_vague1": true, "oubli_case_entiere": true, "tambour_appel": true} moins {"gardiens_vague1": true, "oubli_case_entiere": true, "tambour_appel": true} (tables avec #23 Le Rêve de la Cheffe) (objectif CONSERVATION_PURE) | B3_ATTENTIF | -1.72 arbres [-1.95 ; -1.49], établi | 1536 paires |
| Effet propre de La Cheffe sur chantier entame par-dessus Dossier 2ter (64 tables #23) — {"cheffe_chantier_entame": true, "gardiens_vague1": true, "oubli_case_entiere": true, "tambour_appel": true} moins {"gardiens_vague1": true, "oubli_case_entiere": true, "tambour_appel": true} (tables avec #23 Le Rêve de la Cheffe) | B3_ATTENTIF | -1.66 arbres [-1.89 ; -1.43], établi | 1536 paires |
| Effet propre de La Cheffe sur chantier entame par-dessus Dossier 2ter (64 tables #23) — {"cheffe_chantier_entame": true, "gardiens_vague1": true, "oubli_case_entiere": true, "tambour_appel": true} moins {"gardiens_vague1": true, "oubli_case_entiere": true, "tambour_appel": true} (tables avec #23 Le Rêve de la Cheffe) (objectif TRIOMPHE_PRIORITAIRE) | B3_ATTENTIF | -2.17 arbres [-2.42 ; -1.92], établi | 1536 paires |

## tir-d2ter-oubli-seul

26 déc. 2026 · historique · commit `3b93123` · `labo.py comparer --variante oubli_case_entiere=true --robuste --max-paires 1536 --precision 0.25 --budget-s 3000 --question Brique Oubli de case entiere (1-5 / 1-4) seule contre jeu actuel`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Brique Oubli de case entiere (1-5 / 1-4) seule contre jeu actuel — {"oubli_case_entiere": true} moins jeu par défaut (objectif CONSERVATION_PURE) | B4_EXPERT | -0.47 arbres [-0.69 ; -0.25], négligeable | 1536 paires |
| Brique Oubli de case entiere (1-5 / 1-4) seule contre jeu actuel — {"oubli_case_entiere": true} moins jeu par défaut | B4_EXPERT | -0.75 arbres [-1.02 ; -0.47], établi | 1536 paires |
| Brique Oubli de case entiere (1-5 / 1-4) seule contre jeu actuel — {"oubli_case_entiere": true} moins jeu par défaut (objectif TRIOMPHE_PRIORITAIRE) | B4_EXPERT | -0.73 arbres [-1.03 ; -0.44], établi | 1536 paires |
| Brique Oubli de case entiere (1-5 / 1-4) seule contre jeu actuel — {"oubli_case_entiere": true} moins jeu par défaut (objectif CONSERVATION_PURE) | B3_ATTENTIF | -0.96 arbres [-1.17 ; -0.76], établi | 1536 paires |
| Brique Oubli de case entiere (1-5 / 1-4) seule contre jeu actuel — {"oubli_case_entiere": true} moins jeu par défaut | B3_ATTENTIF | -0.90 arbres [-1.11 ; -0.68], établi | 1536 paires |
| Brique Oubli de case entiere (1-5 / 1-4) seule contre jeu actuel — {"oubli_case_entiere": true} moins jeu par défaut (objectif TRIOMPHE_PRIORITAIRE) | B3_ATTENTIF | -0.94 arbres [-1.17 ; -0.71], établi | 1536 paires |

## tir-d2ter-chance

26 déc. 2026 · historique · commit `3530e44` · `labo.py chance --bots B3_ATTENTIF,B4_EXPERT --jeu gardiens_vague1=true tambour_appel=true oubli_case_entiere=true --tables 160 --repliques 1 --budget-s 3000 --question Presence des Peuples et taille de table sous Dossier 2ter`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Chance à table fixée : écart-type du score d'une partie à l'autre | B3_ATTENTIF | 12.10 points de forêt [11.50 ; 12.60], descriptif | 160 tables |
| Score des tables où siègent les MAMMIFERES, moins les autres tables | B3_ATTENTIF | -3.60 points de forêt [-6.40 ; -1.00], établi | 160 tables |
| Score des tables où siègent les REPTILES, moins les autres tables | B3_ATTENTIF | +8.10 points de forêt [+5.30 ; +11.40], établi | 160 tables |
| Score des tables où siègent les OISEAUX, moins les autres tables | B3_ATTENTIF | -1.10 points de forêt [-4.00 ; +2.00], non établi | 160 tables |
| Score des tables où siègent les HUMAINS, moins les autres tables | B3_ATTENTIF | +2.60 points de forêt [-0.20 ; +5.50], non établi | 160 tables |
| Score des tables où siègent les ENTITES, moins les autres tables | B3_ATTENTIF | -0.60 points de forêt [-3.80 ; +3.20], non établi | 160 tables |
| Score des tables où siègent les INSECTES, moins les autres tables | B3_ATTENTIF | -5.40 points de forêt [-8.50 ; -2.60], établi | 160 tables |
| Chance à table fixée : écart-type du score d'une partie à l'autre | B4_EXPERT | 12.80 points de forêt [12.40 ; 13.30], descriptif | 160 tables |
| Score des tables où siègent les MAMMIFERES, moins les autres tables | B4_EXPERT | -6.40 points de forêt [-9.20 ; -3.50], établi | 160 tables |
| Score des tables où siègent les REPTILES, moins les autres tables | B4_EXPERT | +5.30 points de forêt [+2.80 ; +8.20], établi | 160 tables |
| Score des tables où siègent les OISEAUX, moins les autres tables | B4_EXPERT | -3.10 points de forêt [-6.30 ; +0.00], non établi | 160 tables |
| Score des tables où siègent les HUMAINS, moins les autres tables | B4_EXPERT | +6.70 points de forêt [+3.80 ; +9.10], établi | 160 tables |
| Score des tables où siègent les ENTITES, moins les autres tables | B4_EXPERT | +3.50 points de forêt [+0.50 ; +6.90], établi | 160 tables |
| Score des tables où siègent les INSECTES, moins les autres tables | B4_EXPERT | -6.10 points de forêt [-9.20 ; -3.50], établi | 160 tables |
| B4_EXPERT moins B3_ATTENTIF | B4_EXPERT, B3_ATTENTIF | +0.10 arbres [-0.40 ; +0.58], non établi | 160 tables |
| Part de la chance dans la variance du score, sur l'échelle B3_ATTENTIF < B4_EXPERT | B3_ATTENTIF, B4_EXPERT | 100.00 % [99.80 ; 100.00], descriptif | 160 tables |

## tir-d2ter-causes

26 déc. 2026 · historique · commit `f344178` · `labo.py causes --bots B3_ATTENTIF,B4_EXPERT --variante gardiens_vague1=true tambour_appel=true oubli_case_entiere=true --parties 768 --budget-s 2400 --question Causes et devenir des machines sous Dossier 2ter`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Sur 100 arbres au départ : arbres debout, jeu de base | B3_ATTENTIF | 59.00 arbres sur 100 [58.00 ; 59.90], descriptif | 768 parties |
| Sur 100 arbres au départ : arbres repoussés au Décompte, jeu de base | B3_ATTENTIF | 8.40 arbres sur 100 [8.10 ; 8.80], descriptif | 768 parties |
| Sur 100 arbres au départ : arbres restés souches, jeu de base | B3_ATTENTIF | 1.40 arbres sur 100 [1.20 ; 1.70], descriptif | 768 parties |
| Sur 100 arbres au départ : arbres retirés par une Percée, jeu de base | B3_ATTENTIF | 15.20 arbres sur 100 [14.70 ; 15.70], descriptif | 768 parties |
| Sur 100 arbres au départ : arbres retirés par une Coupe rase, jeu de base | B3_ATTENTIF | 16.00 arbres sur 100 [15.30 ; 16.70], descriptif | 768 parties |
| Sur 100 arbres au départ : bois retiré par la Coupe rase au cœur, jeu de base | B3_ATTENTIF | 13.10 arbres sur 100 [12.40 ; 13.70], descriptif | 768 parties |
| Sur 100 arbres au départ : arbres debout, jeu de base | B4_EXPERT | 59.00 arbres sur 100 [57.90 ; 60.20], descriptif | 768 parties |
| Sur 100 arbres au départ : arbres repoussés au Décompte, jeu de base | B4_EXPERT | 7.70 arbres sur 100 [7.30 ; 8.00], descriptif | 768 parties |
| Sur 100 arbres au départ : arbres restés souches, jeu de base | B4_EXPERT | 2.00 arbres sur 100 [1.80 ; 2.30], descriptif | 768 parties |
| Sur 100 arbres au départ : arbres retirés par une Percée, jeu de base | B4_EXPERT | 13.40 arbres sur 100 [12.90 ; 13.90], descriptif | 768 parties |
| Sur 100 arbres au départ : arbres retirés par une Coupe rase, jeu de base | B4_EXPERT | 17.90 arbres sur 100 [17.10 ; 18.70], descriptif | 768 parties |
| Sur 100 arbres au départ : bois retiré par la Coupe rase au cœur, jeu de base | B4_EXPERT | 15.10 arbres sur 100 [14.40 ; 15.80], descriptif | 768 parties |
| Sur 100 arbres au départ : arbres debout, avec {"gardiens_vague1": true, "oubli_case_entiere": true, "tambour_appel": true} | B3_ATTENTIF | 55.80 arbres sur 100 [54.80 ; 56.80], descriptif | 768 parties |
| Sur 100 arbres au départ : arbres repoussés au Décompte, avec {"gardiens_vague1": true, "oubli_case_entiere": true, "tambour_appel": true} | B3_ATTENTIF | 8.70 arbres sur 100 [8.40 ; 9.10], descriptif | 768 parties |
| Sur 100 arbres au départ : arbres restés souches, avec {"gardiens_vague1": true, "oubli_case_entiere": true, "tambour_appel": true} | B3_ATTENTIF | 1.50 arbres sur 100 [1.30 ; 1.70], descriptif | 768 parties |
| Sur 100 arbres au départ : arbres retirés par une Percée, avec {"gardiens_vague1": true, "oubli_case_entiere": true, "tambour_appel": true} | B3_ATTENTIF | 16.60 arbres sur 100 [16.20 ; 17.10], descriptif | 768 parties |
| Sur 100 arbres au départ : arbres retirés par une Coupe rase, avec {"gardiens_vague1": true, "oubli_case_entiere": true, "tambour_appel": true} | B3_ATTENTIF | 17.30 arbres sur 100 [16.60 ; 18.00], descriptif | 768 parties |
| Sur 100 arbres au départ : bois retiré par la Coupe rase au cœur, avec {"gardiens_vague1": true, "oubli_case_entiere": true, "tambour_appel": true} | B3_ATTENTIF | 14.20 arbres sur 100 [13.50 ; 14.90], descriptif | 768 parties |
| Sur 100 arbres au départ : arbres debout, avec {"gardiens_vague1": true, "oubli_case_entiere": true, "tambour_appel": true} | B4_EXPERT | 57.60 arbres sur 100 [56.50 ; 58.80], descriptif | 768 parties |
| Sur 100 arbres au départ : arbres repoussés au Décompte, avec {"gardiens_vague1": true, "oubli_case_entiere": true, "tambour_appel": true} | B4_EXPERT | 7.90 arbres sur 100 [7.60 ; 8.30], descriptif | 768 parties |
| Sur 100 arbres au départ : arbres restés souches, avec {"gardiens_vague1": true, "oubli_case_entiere": true, "tambour_appel": true} | B4_EXPERT | 2.10 arbres sur 100 [1.90 ; 2.40], descriptif | 768 parties |
| Sur 100 arbres au départ : arbres retirés par une Percée, avec {"gardiens_vague1": true, "oubli_case_entiere": true, "tambour_appel": true} | B4_EXPERT | 14.10 arbres sur 100 [13.60 ; 14.60], descriptif | 768 parties |
| Sur 100 arbres au départ : arbres retirés par une Coupe rase, avec {"gardiens_vague1": true, "oubli_case_entiere": true, "tambour_appel": true} | B4_EXPERT | 18.20 arbres sur 100 [17.40 ; 19.00], descriptif | 768 parties |
| Sur 100 arbres au départ : bois retiré par la Coupe rase au cœur, avec {"gardiens_vague1": true, "oubli_case_entiere": true, "tambour_appel": true} | B4_EXPERT | 15.30 arbres sur 100 [14.60 ; 16.00], descriptif | 768 parties |

## tir-d2ter-bouquet

26 déc. 2026 · historique · commit `acc6c87` · `labo.py comparer --variante gardiens_vague1=true tambour_appel=true oubli_case_entiere=true --robuste --max-paires 1536 --precision 0.25 --budget-s 3000 --question Dossier 2ter (Oubli de case 1-5/1-4 + Tambour d'appel, Cheffe actuelle) contre jeu actuel`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Dossier 2ter (Oubli de case 1-5/1-4 + Tambour d'appel, Cheffe actuelle) contre jeu actuel — {"gardiens_vague1": true, "oubli_case_entiere": true, "tambour_appel": true} moins jeu par défaut (objectif CONSERVATION_PURE) | B4_EXPERT | -0.52 arbres [-0.74 ; -0.29], négligeable | 1536 paires |
| Dossier 2ter (Oubli de case 1-5/1-4 + Tambour d'appel, Cheffe actuelle) contre jeu actuel — {"gardiens_vague1": true, "oubli_case_entiere": true, "tambour_appel": true} moins jeu par défaut | B4_EXPERT | -0.77 arbres [-1.05 ; -0.49], établi | 1536 paires |
| Dossier 2ter (Oubli de case 1-5/1-4 + Tambour d'appel, Cheffe actuelle) contre jeu actuel — {"gardiens_vague1": true, "oubli_case_entiere": true, "tambour_appel": true} moins jeu par défaut (objectif TRIOMPHE_PRIORITAIRE) | B4_EXPERT | -0.89 arbres [-1.18 ; -0.61], établi | 1536 paires |
| Dossier 2ter (Oubli de case 1-5/1-4 + Tambour d'appel, Cheffe actuelle) contre jeu actuel — {"gardiens_vague1": true, "oubli_case_entiere": true, "tambour_appel": true} moins jeu par défaut (objectif CONSERVATION_PURE) | B3_ATTENTIF | -1.00 arbres [-1.21 ; -0.78], établi | 1536 paires |
| Dossier 2ter (Oubli de case 1-5/1-4 + Tambour d'appel, Cheffe actuelle) contre jeu actuel — {"gardiens_vague1": true, "oubli_case_entiere": true, "tambour_appel": true} moins jeu par défaut | B3_ATTENTIF | -0.93 arbres [-1.16 ; -0.71], établi | 1536 paires |
| Dossier 2ter (Oubli de case 1-5/1-4 + Tambour d'appel, Cheffe actuelle) contre jeu actuel — {"gardiens_vague1": true, "oubli_case_entiere": true, "tambour_appel": true} moins jeu par défaut (objectif TRIOMPHE_PRIORITAIRE) | B3_ATTENTIF | -0.92 arbres [-1.16 ; -0.69], établi | 1536 paires |

## tir-d2ter-apport-b4

26 déc. 2026 · historique · commit `7242352` · `labo.py apport --fort B4_EXPERT --neutre B1_DEBUTANT --jeu gardiens_vague1=true tambour_appel=true oubli_case_entiere=true --blocs 192 --budget-s 3000 --question Apport des Peuples (B4/B1) sous Dossier 2ter`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Équipe toute B4_EXPERT moins équipe toute B1_DEBUTANT | B4_EXPERT, B1_DEBUTANT | +13.44 arbres [+12.22 ; +14.65], établi | 192 blocs |
| Apport du jeu des MAMMIFERES (siège tenu par B4_EXPERT au lieu de B1_DEBUTANT) | B4_EXPERT, B1_DEBUTANT | +1.54 arbres [+1.13 ; +1.94], établi | 144 blocs |
| Apport du jeu des REPTILES (siège tenu par B4_EXPERT au lieu de B1_DEBUTANT) | B4_EXPERT, B1_DEBUTANT | +4.19 arbres [+3.69 ; +4.68], établi | 145 blocs |
| Apport du jeu des OISEAUX (siège tenu par B4_EXPERT au lieu de B1_DEBUTANT) | B4_EXPERT, B1_DEBUTANT | +1.69 arbres [+1.28 ; +2.11], établi | 144 blocs |
| Apport du jeu des HUMAINS (siège tenu par B4_EXPERT au lieu de B1_DEBUTANT) | B4_EXPERT, B1_DEBUTANT | +5.93 arbres [+5.31 ; +6.56], établi | 144 blocs |
| Apport du jeu des ENTITES (siège tenu par B4_EXPERT au lieu de B1_DEBUTANT) | B4_EXPERT, B1_DEBUTANT | +2.59 arbres [+2.18 ; +2.99], établi | 144 blocs |
| Apport du jeu des INSECTES (siège tenu par B4_EXPERT au lieu de B1_DEBUTANT) | B4_EXPERT, B1_DEBUTANT | +1.96 arbres [+1.61 ; +2.32], établi | 143 blocs |

## tir-d2ter-apport-b3

26 déc. 2026 · historique · commit `1cc973e` · `labo.py apport --fort B3_ATTENTIF --neutre B2_FAMILIAL --jeu gardiens_vague1=true tambour_appel=true oubli_case_entiere=true --blocs 384 --budget-s 1800 --question Apport des Peuples (B3/B2) sous Dossier 2ter`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Équipe toute B3_ATTENTIF moins équipe toute B2_FAMILIAL | B3_ATTENTIF, B2_FAMILIAL | +12.88 arbres [+12.13 ; +13.63], établi | 384 blocs |
| Apport du jeu des MAMMIFERES (siège tenu par B3_ATTENTIF au lieu de B2_FAMILIAL) | B3_ATTENTIF, B2_FAMILIAL | +2.04 arbres [+1.74 ; +2.35], établi | 290 blocs |
| Apport du jeu des REPTILES (siège tenu par B3_ATTENTIF au lieu de B2_FAMILIAL) | B3_ATTENTIF, B2_FAMILIAL | +3.27 arbres [+2.97 ; +3.57], établi | 288 blocs |
| Apport du jeu des OISEAUX (siège tenu par B3_ATTENTIF au lieu de B2_FAMILIAL) | B3_ATTENTIF, B2_FAMILIAL | +2.27 arbres [+2.00 ; +2.55], établi | 288 blocs |
| Apport du jeu des HUMAINS (siège tenu par B3_ATTENTIF au lieu de B2_FAMILIAL) | B3_ATTENTIF, B2_FAMILIAL | +4.21 arbres [+3.79 ; +4.63], établi | 288 blocs |
| Apport du jeu des ENTITES (siège tenu par B3_ATTENTIF au lieu de B2_FAMILIAL) | B3_ATTENTIF, B2_FAMILIAL | +2.49 arbres [+2.22 ; +2.76], établi | 288 blocs |
| Apport du jeu des INSECTES (siège tenu par B3_ATTENTIF au lieu de B2_FAMILIAL) | B3_ATTENTIF, B2_FAMILIAL | +2.89 arbres [+2.60 ; +3.19], établi | 286 blocs |

## tir-d2ter-6j

26 déc. 2026 · historique · commit `fef7475` · `labo.py comparer --variante gardiens_vague1=true tambour_appel=true oubli_case_entiere=true --bots B4_EXPERT,B3_ATTENTIF --joueurs 6 --max-paires 768 --precision 0.25 --budget-s 2400 --question Dossier 2ter contre jeu actuel a 6 joueurs`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Dossier 2ter contre jeu actuel a 6 joueurs — {"gardiens_vague1": true, "oubli_case_entiere": true, "tambour_appel": true} moins jeu par défaut | B4_EXPERT | +0.48 arbres [-0.04 ; +1.00], non établi | 768 paires |
| Dossier 2ter contre jeu actuel a 6 joueurs — {"gardiens_vague1": true, "oubli_case_entiere": true, "tambour_appel": true} moins jeu par défaut | B3_ATTENTIF | -0.66 arbres [-1.04 ; -0.28], établi | 768 paires |

## tir-d2ter-3j

26 déc. 2026 · historique · commit `c7c7c99` · `labo.py comparer --variante gardiens_vague1=true tambour_appel=true oubli_case_entiere=true --bots B4_EXPERT,B3_ATTENTIF --joueurs 3 --max-paires 768 --precision 0.25 --budget-s 1800 --question Dossier 2ter contre jeu actuel a 3 joueurs`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Dossier 2ter contre jeu actuel a 3 joueurs — {"gardiens_vague1": true, "oubli_case_entiere": true, "tambour_appel": true} moins jeu par défaut | B4_EXPERT | -1.25 arbres [-1.51 ; -0.99], établi | 768 paires |
| Dossier 2ter contre jeu actuel a 3 joueurs — {"gardiens_vague1": true, "oubli_case_entiere": true, "tambour_appel": true} moins jeu par défaut | B3_ATTENTIF | -1.47 arbres [-1.71 ; -1.22], établi | 768 paires |

## tir-d2ter-2oniriques-voisins

26 déc. 2026 · historique · commit `51a9d72` · `labo.py comparer --variante gardiens_vague1=true tambour_appel=true oubli_case_entiere=true --avec-tuiles 24 --bots B4_EXPERT,B3_ATTENTIF --max-paires 768 --precision 0.25 --budget-s 2400 --question Dossier 2ter sur les 64 tables ou Humains et Entites sont voisins (zone 1..4)`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Dossier 2ter sur les 64 tables ou Humains et Entites sont voisins (zone 1..4) — {"gardiens_vague1": true, "oubli_case_entiere": true, "tambour_appel": true} moins jeu par défaut (tables avec #24 Le Rêve du Chamane) | B4_EXPERT | -1.72 arbres [-2.14 ; -1.31], établi | 768 paires |
| Dossier 2ter sur les 64 tables ou Humains et Entites sont voisins (zone 1..4) — {"gardiens_vague1": true, "oubli_case_entiere": true, "tambour_appel": true} moins jeu par défaut (tables avec #24 Le Rêve du Chamane) | B3_ATTENTIF | -1.97 arbres [-2.33 ; -1.61], établi | 768 paires |

## tir-d2bis-duel-6j

25 déc. 2026 · historique · commit `3d26a8e` · `labo.py comparer --reference gardiens_vague1=true oubli_chaine=true cheffe_chantier_entame=true --variante gardiens_vague1=true oubli_chaine=true oubli_empilement=true cheffe_chantier_entame=true --joueurs 6 --bots B4_EXPERT,B3_ATTENTIF --max-paires 768 --budget-s 5400 --question Duel 2bis-B moins 2bis-A a 6 joueurs`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Duel 2bis-B moins 2bis-A a 6 joueurs — {"cheffe_chantier_entame": true, "gardiens_vague1": true, "oubli_chaine": true, "oubli_empilement": true} moins {"cheffe_chantier_entame": true, "gardiens_vague1": true, "oubli_chaine": true} | B4_EXPERT | -2.12 arbres [-2.57 ; -1.68], établi | 768 paires |
| Duel 2bis-B moins 2bis-A a 6 joueurs — {"cheffe_chantier_entame": true, "gardiens_vague1": true, "oubli_chaine": true, "oubli_empilement": true} moins {"cheffe_chantier_entame": true, "gardiens_vague1": true, "oubli_chaine": true} | B3_ATTENTIF | -5.00 arbres [-5.38 ; -4.62], établi | 768 paires |

## tir-d2bis-duel-5j

25 déc. 2026 · historique · commit `d4c4f15` · `labo.py comparer --reference gardiens_vague1=true oubli_chaine=true cheffe_chantier_entame=true --variante gardiens_vague1=true oubli_chaine=true oubli_empilement=true cheffe_chantier_entame=true --joueurs 5 --bots B4_EXPERT,B3_ATTENTIF --max-paires 768 --budget-s 5400 --question Duel 2bis-B moins 2bis-A a 5 joueurs`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Duel 2bis-B moins 2bis-A a 5 joueurs — {"cheffe_chantier_entame": true, "gardiens_vague1": true, "oubli_chaine": true, "oubli_empilement": true} moins {"cheffe_chantier_entame": true, "gardiens_vague1": true, "oubli_chaine": true} | B4_EXPERT | -1.40 arbres [-1.77 ; -1.03], établi | 768 paires |
| Duel 2bis-B moins 2bis-A a 5 joueurs — {"cheffe_chantier_entame": true, "gardiens_vague1": true, "oubli_chaine": true, "oubli_empilement": true} moins {"cheffe_chantier_entame": true, "gardiens_vague1": true, "oubli_chaine": true} | B3_ATTENTIF | -3.31 arbres [-3.68 ; -2.95], établi | 768 paires |

## tir-d2bis-duel-4j

25 déc. 2026 · historique · commit `b951f54` · `labo.py comparer --reference gardiens_vague1=true oubli_chaine=true cheffe_chantier_entame=true --variante gardiens_vague1=true oubli_chaine=true oubli_empilement=true cheffe_chantier_entame=true --joueurs 4 --bots B4_EXPERT,B3_ATTENTIF --max-paires 768 --budget-s 5400 --question Duel 2bis-B moins 2bis-A a 4 joueurs`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Duel 2bis-B moins 2bis-A a 4 joueurs — {"cheffe_chantier_entame": true, "gardiens_vague1": true, "oubli_chaine": true, "oubli_empilement": true} moins {"cheffe_chantier_entame": true, "gardiens_vague1": true, "oubli_chaine": true} | B4_EXPERT | -0.96 arbres [-1.35 ; -0.57], établi | 384 paires |
| Duel 2bis-B moins 2bis-A a 4 joueurs — {"cheffe_chantier_entame": true, "gardiens_vague1": true, "oubli_chaine": true, "oubli_empilement": true} moins {"cheffe_chantier_entame": true, "gardiens_vague1": true, "oubli_chaine": true} | B3_ATTENTIF | -1.96 arbres [-2.35 ; -1.57], établi | 384 paires |

## tir-d2bis-duel-3j

25 déc. 2026 · historique · commit `9239db2` · `labo.py comparer --reference gardiens_vague1=true oubli_chaine=true cheffe_chantier_entame=true --variante gardiens_vague1=true oubli_chaine=true oubli_empilement=true cheffe_chantier_entame=true --joueurs 3 --bots B4_EXPERT,B3_ATTENTIF --max-paires 768 --budget-s 5400 --question Duel 2bis-B moins 2bis-A a 3 joueurs`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Duel 2bis-B moins 2bis-A a 3 joueurs — {"cheffe_chantier_entame": true, "gardiens_vague1": true, "oubli_chaine": true, "oubli_empilement": true} moins {"cheffe_chantier_entame": true, "gardiens_vague1": true, "oubli_chaine": true} | B4_EXPERT | -0.31 arbres [-0.73 ; +0.10], négligeable | 192 paires |
| Duel 2bis-B moins 2bis-A a 3 joueurs — {"cheffe_chantier_entame": true, "gardiens_vague1": true, "oubli_chaine": true, "oubli_empilement": true} moins {"cheffe_chantier_entame": true, "gardiens_vague1": true, "oubli_chaine": true} | B3_ATTENTIF | -1.04 arbres [-1.44 ; -0.64], établi | 96 paires |

## tir-d2bis-b-usages-b4

25 déc. 2026 · historique · commit `73b33b8` · `labo.py usages --bot B4_EXPERT --jeu gardiens_vague1=true oubli_chaine=true oubli_empilement=true cheffe_chantier_entame=true --blocs 192 --budget-s 3600 --question Usages des pions (B4) sous Variante 2bis-B`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Perte de la table privée d'un usage : aucun chantier : plus rien ne se construit | B4_EXPERT | +6.64 arbres [+5.80 ; +7.47], établi | 192 blocs |
| Perte de la table privée d'un usage : aucun Gardien construit | B4_EXPERT | +0.84 arbres [+0.04 ; +1.64], établi | 192 blocs |
| Perte de la table privée d'un usage : aucun Rêve construit | B4_EXPERT | +2.83 arbres [+1.99 ; +3.67], établi | 192 blocs |
| Perte de la table privée d'un usage : aucun Nid construit | B4_EXPERT | +0.80 arbres [-0.00 ; +1.61], non établi | 192 blocs |
| Perte de la table privée d'un usage : on ne construit que des Gardiens | B4_EXPERT | +3.77 arbres [+2.88 ; +4.65], établi | 192 blocs |
| Perte de la table privée d'un usage : on ne construit que des Rêves | B4_EXPERT | +2.24 arbres [+1.35 ; +3.13], établi | 192 blocs |
| Perte de la table privée d'un usage : on ne construit que des Nids | B4_EXPERT | +4.72 arbres [+3.93 ; +5.52], établi | 192 blocs |
| Perte de la table privée d'un usage : 2e pose jamais dans la forêt d'un autre | B4_EXPERT | +1.84 arbres [+1.11 ; +2.57], établi | 192 blocs |
| Perte de la table privée d'un usage : 2e pose jamais sur son propre rayon | B4_EXPERT | +0.98 arbres [+0.55 ; +1.42], établi | 192 blocs |
| Perte de la table privée d'un usage : 1re pose en forêt seulement | B4_EXPERT | +3.21 arbres [+2.40 ; +4.01], établi | 192 blocs |
| Perte de la table privée d'un usage : personne sur un Rêve actif | B4_EXPERT | +3.91 arbres [+3.06 ; +4.76], établi | 192 blocs |
| Perte de la table privée d'un usage : personne sur un Gardien actif | B4_EXPERT | +0.45 arbres [+0.08 ; +0.82], établi | 192 blocs |
| Perte de la table privée d'un usage : personne sur un sanctuaire | B4_EXPERT | +0.25 arbres [+0.08 ; +0.42], établi | 192 blocs |
| Perte de la table privée d'un usage : sans le Tambour | B4_EXPERT | +2.16 arbres [+1.49 ; +2.82], établi | 192 blocs |
| Perte de la table privée d'un usage : sans le Tambour, sur les seules tables où siègent les HUMAINS | B4_EXPERT | +2.88 arbres [+2.02 ; +3.73], établi | 192 blocs |
| Perte de la table privée d'un usage : sans le Duel | B4_EXPERT | +1.24 arbres [+0.77 ; +1.71], établi | 192 blocs |
| Perte de la table privée d'un usage : sans le Duel, sur les seules tables où siègent les MAMMIFERES | B4_EXPERT | +1.65 arbres [+1.04 ; +2.26], établi | 192 blocs |
| Perte de la table privée d'un usage : aucun Enracinement choisi (celui de fin de Tour 7 reste automatique) | B4_EXPERT | -0.49 arbres [-0.90 ; -0.08], établi | 192 blocs |
| Perte de la table privée d'un usage : aucune Infiltration | B4_EXPERT | +4.15 arbres [+3.04 ; +5.26], établi | 192 blocs |
| Perte de la table privée d'un usage : aucun Piège tendu | B4_EXPERT | +1.83 arbres [+1.22 ; +2.45], établi | 192 blocs |
| Perte de la table privée d'un usage : aucun Piège tendu, sur les seules tables où siègent les REPTILES | B4_EXPERT | +2.43 arbres [+1.63 ; +3.22], établi | 192 blocs |

## tir-d2bis-b-usages-b3

25 déc. 2026 · historique · commit `29baa27` · `labo.py usages --bot B3_ATTENTIF --jeu gardiens_vague1=true oubli_chaine=true oubli_empilement=true cheffe_chantier_entame=true --blocs 384 --budget-s 1800 --question Usages des pions (B3) sous Variante 2bis-B`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Perte de la table privée d'un usage : aucun chantier : plus rien ne se construit | B3_ATTENTIF | +4.77 arbres [+4.13 ; +5.40], établi | 384 blocs |
| Perte de la table privée d'un usage : aucun Gardien construit | B3_ATTENTIF | +2.87 arbres [+2.26 ; +3.49], établi | 384 blocs |
| Perte de la table privée d'un usage : aucun Rêve construit | B3_ATTENTIF | -2.15 arbres [-2.68 ; -1.62], établi | 384 blocs |
| Perte de la table privée d'un usage : aucun Nid construit | B3_ATTENTIF | +1.67 arbres [+1.17 ; +2.17], établi | 384 blocs |
| Perte de la table privée d'un usage : on ne construit que des Gardiens | B3_ATTENTIF | -0.82 arbres [-1.44 ; -0.20], établi | 384 blocs |
| Perte de la table privée d'un usage : on ne construit que des Rêves | B3_ATTENTIF | +5.28 arbres [+4.54 ; +6.01], établi | 384 blocs |
| Perte de la table privée d'un usage : on ne construit que des Nids | B3_ATTENTIF | +0.62 arbres [+0.01 ; +1.24], établi | 384 blocs |
| Perte de la table privée d'un usage : 2e pose jamais dans la forêt d'un autre | B3_ATTENTIF | +0.27 arbres [+0.00 ; +0.54], non établi | 384 blocs |
| Perte de la table privée d'un usage : 2e pose jamais sur son propre rayon | B3_ATTENTIF | +0.32 arbres [+0.15 ; +0.49], établi | 384 blocs |
| Perte de la table privée d'un usage : 1re pose en forêt seulement | B3_ATTENTIF | -1.04 arbres [-1.60 ; -0.48], établi | 384 blocs |
| Perte de la table privée d'un usage : personne sur un Rêve actif | B3_ATTENTIF | -1.89 arbres [-2.43 ; -1.36], établi | 384 blocs |
| Perte de la table privée d'un usage : personne sur un Gardien actif | B3_ATTENTIF | +3.38 arbres [+2.90 ; +3.87], établi | 384 blocs |
| Perte de la table privée d'un usage : personne sur un sanctuaire | B3_ATTENTIF | +0.01 arbres [-0.01 ; +0.04], non établi | 384 blocs |
| Perte de la table privée d'un usage : sans le Tambour | B3_ATTENTIF | -1.34 arbres [-1.85 ; -0.84], établi | 384 blocs |
| Perte de la table privée d'un usage : sans le Tambour, sur les seules tables où siègent les HUMAINS | B3_ATTENTIF | -1.79 arbres [-2.46 ; -1.12], établi | 384 blocs |
| Perte de la table privée d'un usage : sans le Duel | B3_ATTENTIF | +0.33 arbres [+0.14 ; +0.52], établi | 384 blocs |
| Perte de la table privée d'un usage : sans le Duel, sur les seules tables où siègent les MAMMIFERES | B3_ATTENTIF | +0.43 arbres [+0.18 ; +0.68], établi | 384 blocs |
| Perte de la table privée d'un usage : aucun Enracinement choisi (celui de fin de Tour 7 reste automatique) | B3_ATTENTIF | +0.50 arbres [+0.28 ; +0.72], établi | 384 blocs |
| Perte de la table privée d'un usage : aucune Infiltration | B3_ATTENTIF | +4.15 arbres [+3.58 ; +4.71], établi | 384 blocs |
| Perte de la table privée d'un usage : aucun Piège tendu | B3_ATTENTIF | +0.52 arbres [+0.18 ; +0.86], établi | 384 blocs |
| Perte de la table privée d'un usage : aucun Piège tendu, sur les seules tables où siègent les REPTILES | B3_ATTENTIF | +0.69 arbres [+0.24 ; +1.14], établi | 384 blocs |

## tir-d2bis-b-sans-appariement

25 déc. 2026 · historique · commit `3a9baf5` · `labo.py comparer --variante gardiens_vague1=true oubli_chaine=true oubli_empilement=true cheffe_chantier_entame=true --bots B4_SANS_APPARIEMENT,B3_SANS_APPARIEMENT --precision 0.15 --max-paires 1536 --budget-s 5400 --question Variante 2bis-B sans convention d'appariement`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Variante 2bis-B sans convention d'appariement — {"cheffe_chantier_entame": true, "gardiens_vague1": true, "oubli_chaine": true, "oubli_empilement": true} moins jeu par défaut | B4_SANS_APPARIEMENT | -3.19 arbres [-3.47 ; -2.91], établi | 1536 paires |
| Variante 2bis-B sans convention d'appariement — {"cheffe_chantier_entame": true, "gardiens_vague1": true, "oubli_chaine": true, "oubli_empilement": true} moins jeu par défaut | B3_SANS_APPARIEMENT | -6.88 arbres [-7.22 ; -6.54], établi | 1536 paires |

## tir-d2bis-b-contre-a

25 déc. 2026 · historique · commit `ea343d1` · `labo.py comparer --reference gardiens_vague1=true oubli_chaine=true cheffe_chantier_entame=true --variante gardiens_vague1=true oubli_chaine=true oubli_empilement=true cheffe_chantier_entame=true --robuste --precision 0.10 --max-paires 1536 --budget-s 7200 --question Duel direct Variante 2bis-B moins Variante 2bis-A`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Duel direct Variante 2bis-B moins Variante 2bis-A — {"cheffe_chantier_entame": true, "gardiens_vague1": true, "oubli_chaine": true, "oubli_empilement": true} moins {"cheffe_chantier_entame": true, "gardiens_vague1": true, "oubli_chaine": true} (objectif CONSERVATION_PURE) | B4_EXPERT | -0.79 arbres [-0.96 ; -0.63], négligeable | 1536 paires |
| Duel direct Variante 2bis-B moins Variante 2bis-A — {"cheffe_chantier_entame": true, "gardiens_vague1": true, "oubli_chaine": true, "oubli_empilement": true} moins {"cheffe_chantier_entame": true, "gardiens_vague1": true, "oubli_chaine": true} | B4_EXPERT | -1.15 arbres [-1.39 ; -0.91], établi | 1536 paires |
| Duel direct Variante 2bis-B moins Variante 2bis-A — {"cheffe_chantier_entame": true, "gardiens_vague1": true, "oubli_chaine": true, "oubli_empilement": true} moins {"cheffe_chantier_entame": true, "gardiens_vague1": true, "oubli_chaine": true} (objectif TRIOMPHE_PRIORITAIRE) | B4_EXPERT | -1.94 arbres [-2.21 ; -1.67], établi | 1536 paires |
| Duel direct Variante 2bis-B moins Variante 2bis-A — {"cheffe_chantier_entame": true, "gardiens_vague1": true, "oubli_chaine": true, "oubli_empilement": true} moins {"cheffe_chantier_entame": true, "gardiens_vague1": true, "oubli_chaine": true} (objectif CONSERVATION_PURE) | B3_ATTENTIF | -3.08 arbres [-3.31 ; -2.85], établi | 1536 paires |
| Duel direct Variante 2bis-B moins Variante 2bis-A — {"cheffe_chantier_entame": true, "gardiens_vague1": true, "oubli_chaine": true, "oubli_empilement": true} moins {"cheffe_chantier_entame": true, "gardiens_vague1": true, "oubli_chaine": true} | B3_ATTENTIF | -2.94 arbres [-3.17 ; -2.71], établi | 1536 paires |
| Duel direct Variante 2bis-B moins Variante 2bis-A — {"cheffe_chantier_entame": true, "gardiens_vague1": true, "oubli_chaine": true, "oubli_empilement": true} moins {"cheffe_chantier_entame": true, "gardiens_vague1": true, "oubli_chaine": true} (objectif TRIOMPHE_PRIORITAIRE) | B3_ATTENTIF | -2.25 arbres [-2.48 ; -2.01], établi | 1536 paires |

## tir-d2bis-b-chance

25 déc. 2026 · historique · commit `bb0501b` · `labo.py chance --bots B3_ATTENTIF,B4_EXPERT --jeu gardiens_vague1=true oubli_chaine=true oubli_empilement=true cheffe_chantier_entame=true --tables 160 --pioches 4 --des 4 --repliques 1 --budget-s 3600 --question Presence des Peuples et taille de table sous Variante 2bis-B`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Chance à table fixée : écart-type du score d'une partie à l'autre | B3_ATTENTIF | 11.30 points de forêt [10.70 ; 12.00], descriptif | 160 tables |
| Score des tables où siègent les MAMMIFERES, moins les autres tables | B3_ATTENTIF | +0.60 points de forêt [-3.10 ; +3.60], non établi | 160 tables |
| Score des tables où siègent les REPTILES, moins les autres tables | B3_ATTENTIF | +9.60 points de forêt [+6.50 ; +12.60], établi | 160 tables |
| Score des tables où siègent les OISEAUX, moins les autres tables | B3_ATTENTIF | +1.60 points de forêt [-1.60 ; +5.10], non établi | 160 tables |
| Score des tables où siègent les HUMAINS, moins les autres tables | B3_ATTENTIF | -10.20 points de forêt [-12.90 ; -7.00], établi | 160 tables |
| Score des tables où siègent les ENTITES, moins les autres tables | B3_ATTENTIF | +0.40 points de forêt [-2.80 ; +4.20], non établi | 160 tables |
| Score des tables où siègent les INSECTES, moins les autres tables | B3_ATTENTIF | -2.20 points de forêt [-6.00 ; +1.30], non établi | 160 tables |
| Chance à table fixée : écart-type du score d'une partie à l'autre | B4_EXPERT | 12.50 points de forêt [11.90 ; 13.00], descriptif | 160 tables |
| Score des tables où siègent les MAMMIFERES, moins les autres tables | B4_EXPERT | -4.60 points de forêt [-7.00 ; -2.20], établi | 160 tables |
| Score des tables où siègent les REPTILES, moins les autres tables | B4_EXPERT | +6.70 points de forêt [+4.40 ; +9.20], établi | 160 tables |
| Score des tables où siègent les OISEAUX, moins les autres tables | B4_EXPERT | -3.80 points de forêt [-6.50 ; -0.80], établi | 160 tables |
| Score des tables où siègent les HUMAINS, moins les autres tables | B4_EXPERT | +3.10 points de forêt [+0.80 ; +5.40], établi | 160 tables |
| Score des tables où siègent les ENTITES, moins les autres tables | B4_EXPERT | +2.30 points de forêt [-0.30 ; +5.10], non établi | 160 tables |
| Score des tables où siègent les INSECTES, moins les autres tables | B4_EXPERT | -4.00 points de forêt [-6.90 ; -1.40], établi | 160 tables |
| B4_EXPERT moins B3_ATTENTIF | B4_EXPERT, B3_ATTENTIF | +3.33 arbres [+2.74 ; +3.95], établi | 160 tables |
| Part de la chance dans la variance du score, sur l'échelle B3_ATTENTIF < B4_EXPERT | B3_ATTENTIF, B4_EXPERT | 93.60 % [90.80 ; 95.80], descriptif | 160 tables |

## tir-d2bis-b-causes

25 déc. 2026 · historique · commit `6f43108` · `labo.py causes --bots B3_ATTENTIF,B4_EXPERT --variante gardiens_vague1=true oubli_chaine=true oubli_empilement=true cheffe_chantier_entame=true --parties 768 --budget-s 3600 --question Causes et devenir des machines sous Variante 2bis-B`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Sur 100 arbres au départ : arbres debout, jeu de base | B3_ATTENTIF | 59.00 arbres sur 100 [58.00 ; 59.90], descriptif | 768 parties |
| Sur 100 arbres au départ : arbres repoussés au Décompte, jeu de base | B3_ATTENTIF | 8.40 arbres sur 100 [8.10 ; 8.80], descriptif | 768 parties |
| Sur 100 arbres au départ : arbres restés souches, jeu de base | B3_ATTENTIF | 1.40 arbres sur 100 [1.20 ; 1.70], descriptif | 768 parties |
| Sur 100 arbres au départ : arbres retirés par une Percée, jeu de base | B3_ATTENTIF | 15.20 arbres sur 100 [14.70 ; 15.70], descriptif | 768 parties |
| Sur 100 arbres au départ : arbres retirés par une Coupe rase, jeu de base | B3_ATTENTIF | 16.00 arbres sur 100 [15.30 ; 16.70], descriptif | 768 parties |
| Sur 100 arbres au départ : bois retiré par la Coupe rase au cœur, jeu de base | B3_ATTENTIF | 13.10 arbres sur 100 [12.40 ; 13.70], descriptif | 768 parties |
| Sur 100 arbres au départ : arbres debout, jeu de base | B4_EXPERT | 59.00 arbres sur 100 [57.90 ; 60.20], descriptif | 768 parties |
| Sur 100 arbres au départ : arbres repoussés au Décompte, jeu de base | B4_EXPERT | 7.70 arbres sur 100 [7.30 ; 8.00], descriptif | 768 parties |
| Sur 100 arbres au départ : arbres restés souches, jeu de base | B4_EXPERT | 2.00 arbres sur 100 [1.80 ; 2.30], descriptif | 768 parties |
| Sur 100 arbres au départ : arbres retirés par une Percée, jeu de base | B4_EXPERT | 13.40 arbres sur 100 [12.90 ; 13.90], descriptif | 768 parties |
| Sur 100 arbres au départ : arbres retirés par une Coupe rase, jeu de base | B4_EXPERT | 17.90 arbres sur 100 [17.10 ; 18.70], descriptif | 768 parties |
| Sur 100 arbres au départ : bois retiré par la Coupe rase au cœur, jeu de base | B4_EXPERT | 15.10 arbres sur 100 [14.40 ; 15.80], descriptif | 768 parties |
| Sur 100 arbres au départ : arbres debout, avec {"cheffe_chantier_entame": true, "gardiens_vague1": true, "oubli_chaine": true, "oubli_empilement": true} | B3_ATTENTIF | 46.40 arbres sur 100 [45.40 ; 47.40], descriptif | 768 parties |
| Sur 100 arbres au départ : arbres repoussés au Décompte, avec {"cheffe_chantier_entame": true, "gardiens_vague1": true, "oubli_chaine": true, "oubli_empilement": true} | B3_ATTENTIF | 6.50 arbres sur 100 [6.30 ; 6.80], descriptif | 768 parties |
| Sur 100 arbres au départ : arbres restés souches, avec {"cheffe_chantier_entame": true, "gardiens_vague1": true, "oubli_chaine": true, "oubli_empilement": true} | B3_ATTENTIF | 2.90 arbres sur 100 [2.60 ; 3.30], descriptif | 768 parties |
| Sur 100 arbres au départ : arbres retirés par une Percée, avec {"cheffe_chantier_entame": true, "gardiens_vague1": true, "oubli_chaine": true, "oubli_empilement": true} | B3_ATTENTIF | 22.60 arbres sur 100 [22.20 ; 23.10], descriptif | 768 parties |
| Sur 100 arbres au départ : arbres retirés par une Coupe rase, avec {"cheffe_chantier_entame": true, "gardiens_vague1": true, "oubli_chaine": true, "oubli_empilement": true} | B3_ATTENTIF | 21.50 arbres sur 100 [20.70 ; 22.30], descriptif | 768 parties |
| Sur 100 arbres au départ : bois retiré par la Coupe rase au cœur, avec {"cheffe_chantier_entame": true, "gardiens_vague1": true, "oubli_chaine": true, "oubli_empilement": true} | B3_ATTENTIF | 17.50 arbres sur 100 [16.90 ; 18.20], descriptif | 768 parties |
| Sur 100 arbres au départ : arbres debout, avec {"cheffe_chantier_entame": true, "gardiens_vague1": true, "oubli_chaine": true, "oubli_empilement": true} | B4_EXPERT | 52.60 arbres sur 100 [51.50 ; 53.70], descriptif | 768 parties |
| Sur 100 arbres au départ : arbres repoussés au Décompte, avec {"cheffe_chantier_entame": true, "gardiens_vague1": true, "oubli_chaine": true, "oubli_empilement": true} | B4_EXPERT | 7.10 arbres sur 100 [6.80 ; 7.40], descriptif | 768 parties |
| Sur 100 arbres au départ : arbres restés souches, avec {"cheffe_chantier_entame": true, "gardiens_vague1": true, "oubli_chaine": true, "oubli_empilement": true} | B4_EXPERT | 2.70 arbres sur 100 [2.40 ; 3.00], descriptif | 768 parties |
| Sur 100 arbres au départ : arbres retirés par une Percée, avec {"cheffe_chantier_entame": true, "gardiens_vague1": true, "oubli_chaine": true, "oubli_empilement": true} | B4_EXPERT | 16.80 arbres sur 100 [16.30 ; 17.30], descriptif | 768 parties |
| Sur 100 arbres au départ : arbres retirés par une Coupe rase, avec {"cheffe_chantier_entame": true, "gardiens_vague1": true, "oubli_chaine": true, "oubli_empilement": true} | B4_EXPERT | 20.80 arbres sur 100 [20.00 ; 21.60], descriptif | 768 parties |
| Sur 100 arbres au départ : bois retiré par la Coupe rase au cœur, avec {"cheffe_chantier_entame": true, "gardiens_vague1": true, "oubli_chaine": true, "oubli_empilement": true} | B4_EXPERT | 17.40 arbres sur 100 [16.70 ; 18.10], descriptif | 768 parties |

## tir-d2bis-b-bouquet

25 déc. 2026 · historique · commit `167b36f` · `labo.py comparer --variante gardiens_vague1=true oubli_chaine=true oubli_empilement=true cheffe_chantier_entame=true --robuste --precision 0.10 --max-paires 1536 --budget-s 7200 --question Variante 2bis-B (Oubli en chaine 1 a N, empilement au seuil) contre jeu actuel`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Variante 2bis-B (Oubli en chaine 1 a N, empilement au seuil) contre jeu actuel — {"cheffe_chantier_entame": true, "gardiens_vague1": true, "oubli_chaine": true, "oubli_empilement": true} moins jeu par défaut (objectif CONSERVATION_PURE) | B4_EXPERT | -2.29 arbres [-2.54 ; -2.04], établi | 1536 paires |
| Variante 2bis-B (Oubli en chaine 1 a N, empilement au seuil) contre jeu actuel — {"cheffe_chantier_entame": true, "gardiens_vague1": true, "oubli_chaine": true, "oubli_empilement": true} moins jeu par défaut | B4_EXPERT | -3.54 arbres [-3.84 ; -3.23], établi | 1536 paires |
| Variante 2bis-B (Oubli en chaine 1 a N, empilement au seuil) contre jeu actuel — {"cheffe_chantier_entame": true, "gardiens_vague1": true, "oubli_chaine": true, "oubli_empilement": true} moins jeu par défaut (objectif TRIOMPHE_PRIORITAIRE) | B4_EXPERT | -4.50 arbres [-4.83 ; -4.18], établi | 1536 paires |
| Variante 2bis-B (Oubli en chaine 1 a N, empilement au seuil) contre jeu actuel — {"cheffe_chantier_entame": true, "gardiens_vague1": true, "oubli_chaine": true, "oubli_empilement": true} moins jeu par défaut (objectif CONSERVATION_PURE) | B3_ATTENTIF | -7.06 arbres [-7.39 ; -6.72], établi | 1536 paires |
| Variante 2bis-B (Oubli en chaine 1 a N, empilement au seuil) contre jeu actuel — {"cheffe_chantier_entame": true, "gardiens_vague1": true, "oubli_chaine": true, "oubli_empilement": true} moins jeu par défaut | B3_ATTENTIF | -6.84 arbres [-7.16 ; -6.51], établi | 1536 paires |
| Variante 2bis-B (Oubli en chaine 1 a N, empilement au seuil) contre jeu actuel — {"cheffe_chantier_entame": true, "gardiens_vague1": true, "oubli_chaine": true, "oubli_empilement": true} moins jeu par défaut (objectif TRIOMPHE_PRIORITAIRE) | B3_ATTENTIF | -6.80 arbres [-7.14 ; -6.46], établi | 1536 paires |

## tir-d2bis-b-apport-b4

25 déc. 2026 · historique · commit `214cdbf` · `labo.py apport --fort B4_EXPERT --neutre B1_DEBUTANT --jeu gardiens_vague1=true oubli_chaine=true oubli_empilement=true cheffe_chantier_entame=true --blocs 192 --budget-s 3600 --question Apport des Peuples (B4/B1) sous Variante 2bis-B`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Équipe toute B4_EXPERT moins équipe toute B1_DEBUTANT | B4_EXPERT, B1_DEBUTANT | +10.48 arbres [+9.50 ; +11.46], établi | 192 blocs |
| Apport du jeu des MAMMIFERES (siège tenu par B4_EXPERT au lieu de B1_DEBUTANT) | B4_EXPERT, B1_DEBUTANT | +0.85 arbres [+0.43 ; +1.27], établi | 144 blocs |
| Apport du jeu des REPTILES (siège tenu par B4_EXPERT au lieu de B1_DEBUTANT) | B4_EXPERT, B1_DEBUTANT | +3.62 arbres [+3.15 ; +4.08], établi | 145 blocs |
| Apport du jeu des OISEAUX (siège tenu par B4_EXPERT au lieu de B1_DEBUTANT) | B4_EXPERT, B1_DEBUTANT | +1.08 arbres [+0.72 ; +1.43], établi | 144 blocs |
| Apport du jeu des HUMAINS (siège tenu par B4_EXPERT au lieu de B1_DEBUTANT) | B4_EXPERT, B1_DEBUTANT | +5.07 arbres [+4.44 ; +5.70], établi | 144 blocs |
| Apport du jeu des ENTITES (siège tenu par B4_EXPERT au lieu de B1_DEBUTANT) | B4_EXPERT, B1_DEBUTANT | +2.00 arbres [+1.61 ; +2.38], établi | 144 blocs |
| Apport du jeu des INSECTES (siège tenu par B4_EXPERT au lieu de B1_DEBUTANT) | B4_EXPERT, B1_DEBUTANT | +1.35 arbres [+0.96 ; +1.73], établi | 143 blocs |

## tir-d2bis-b-apport-b3

25 déc. 2026 · historique · commit `72ea32c` · `labo.py apport --fort B3_ATTENTIF --neutre B2_FAMILIAL --jeu gardiens_vague1=true oubli_chaine=true oubli_empilement=true cheffe_chantier_entame=true --blocs 384 --budget-s 1800 --question Apport des Peuples (B3/B2) sous Variante 2bis-B`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Équipe toute B3_ATTENTIF moins équipe toute B2_FAMILIAL | B3_ATTENTIF, B2_FAMILIAL | +6.67 arbres [+5.96 ; +7.38], établi | 384 blocs |
| Apport du jeu des MAMMIFERES (siège tenu par B3_ATTENTIF au lieu de B2_FAMILIAL) | B3_ATTENTIF, B2_FAMILIAL | +1.06 arbres [+0.75 ; +1.38], établi | 290 blocs |
| Apport du jeu des REPTILES (siège tenu par B3_ATTENTIF au lieu de B2_FAMILIAL) | B3_ATTENTIF, B2_FAMILIAL | +2.32 arbres [+2.00 ; +2.64], établi | 288 blocs |
| Apport du jeu des OISEAUX (siège tenu par B3_ATTENTIF au lieu de B2_FAMILIAL) | B3_ATTENTIF, B2_FAMILIAL | +1.64 arbres [+1.36 ; +1.93], établi | 288 blocs |
| Apport du jeu des HUMAINS (siège tenu par B3_ATTENTIF au lieu de B2_FAMILIAL) | B3_ATTENTIF, B2_FAMILIAL | +0.75 arbres [+0.37 ; +1.12], établi | 288 blocs |
| Apport du jeu des ENTITES (siège tenu par B3_ATTENTIF au lieu de B2_FAMILIAL) | B3_ATTENTIF, B2_FAMILIAL | +1.33 arbres [+1.06 ; +1.59], établi | 288 blocs |
| Apport du jeu des INSECTES (siège tenu par B3_ATTENTIF au lieu de B2_FAMILIAL) | B3_ATTENTIF, B2_FAMILIAL | +1.80 arbres [+1.50 ; +2.10], établi | 286 blocs |

## tir-d2bis-b-6j

25 déc. 2026 · historique · commit `3beffe7` · `labo.py comparer --variante gardiens_vague1=true oubli_chaine=true oubli_empilement=true cheffe_chantier_entame=true --joueurs 6 --bots B4_EXPERT,B3_ATTENTIF --max-paires 768 --budget-s 5400 --question Variante 2bis-B contre jeu actuel a 6 joueurs`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Variante 2bis-B contre jeu actuel a 6 joueurs — {"cheffe_chantier_entame": true, "gardiens_vague1": true, "oubli_chaine": true, "oubli_empilement": true} moins jeu par défaut | B4_EXPERT | -3.96 arbres [-4.50 ; -3.43], établi | 768 paires |
| Variante 2bis-B contre jeu actuel a 6 joueurs — {"cheffe_chantier_entame": true, "gardiens_vague1": true, "oubli_chaine": true, "oubli_empilement": true} moins jeu par défaut | B3_ATTENTIF | -10.24 arbres [-10.70 ; -9.79], établi | 768 paires |

## tir-d2bis-b-3j

25 déc. 2026 · historique · commit `af7453d` · `labo.py comparer --variante gardiens_vague1=true oubli_chaine=true oubli_empilement=true cheffe_chantier_entame=true --joueurs 3 --bots B4_EXPERT,B3_ATTENTIF --max-paires 768 --budget-s 5400 --question Variante 2bis-B contre jeu actuel a 3 joueurs`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Variante 2bis-B contre jeu actuel a 3 joueurs — {"cheffe_chantier_entame": true, "gardiens_vague1": true, "oubli_chaine": true, "oubli_empilement": true} moins jeu par défaut | B4_EXPERT | -2.76 arbres [-3.22 ; -2.30], établi | 384 paires |
| Variante 2bis-B contre jeu actuel a 3 joueurs — {"cheffe_chantier_entame": true, "gardiens_vague1": true, "oubli_chaine": true, "oubli_empilement": true} moins jeu par défaut | B3_ATTENTIF | -3.62 arbres [-3.98 ; -3.26], établi | 768 paires |

## tir-d2bis-a-usages-b4

25 déc. 2026 · historique · commit `f05aa86` · `labo.py usages --bot B4_EXPERT --jeu gardiens_vague1=true oubli_chaine=true cheffe_chantier_entame=true --blocs 192 --budget-s 3600 --question Usages des pions (B4) sous Variante 2bis-A`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Perte de la table privée d'un usage : aucun chantier : plus rien ne se construit | B4_EXPERT | +7.60 arbres [+6.70 ; +8.50], établi | 192 blocs |
| Perte de la table privée d'un usage : aucun Gardien construit | B4_EXPERT | +0.51 arbres [-0.29 ; +1.30], non établi | 192 blocs |
| Perte de la table privée d'un usage : aucun Rêve construit | B4_EXPERT | +3.80 arbres [+2.89 ; +4.70], établi | 192 blocs |
| Perte de la table privée d'un usage : aucun Nid construit | B4_EXPERT | +0.26 arbres [-0.54 ; +1.06], non établi | 192 blocs |
| Perte de la table privée d'un usage : on ne construit que des Gardiens | B4_EXPERT | +4.73 arbres [+3.83 ; +5.64], établi | 192 blocs |
| Perte de la table privée d'un usage : on ne construit que des Rêves | B4_EXPERT | +0.79 arbres [-0.08 ; +1.66], non établi | 192 blocs |
| Perte de la table privée d'un usage : on ne construit que des Nids | B4_EXPERT | +5.69 arbres [+4.80 ; +6.59], établi | 192 blocs |
| Perte de la table privée d'un usage : 2e pose jamais dans la forêt d'un autre | B4_EXPERT | +1.44 arbres [+0.72 ; +2.16], établi | 192 blocs |
| Perte de la table privée d'un usage : 2e pose jamais sur son propre rayon | B4_EXPERT | +0.50 arbres [+0.05 ; +0.95], établi | 192 blocs |
| Perte de la table privée d'un usage : 1re pose en forêt seulement | B4_EXPERT | +3.72 arbres [+2.94 ; +4.51], établi | 192 blocs |
| Perte de la table privée d'un usage : personne sur un Rêve actif | B4_EXPERT | +4.86 arbres [+3.98 ; +5.74], établi | 192 blocs |
| Perte de la table privée d'un usage : personne sur un Gardien actif | B4_EXPERT | +0.27 arbres [-0.06 ; +0.59], non établi | 192 blocs |
| Perte de la table privée d'un usage : personne sur un sanctuaire | B4_EXPERT | +0.25 arbres [+0.08 ; +0.42], établi | 192 blocs |
| Perte de la table privée d'un usage : sans le Tambour | B4_EXPERT | +2.52 arbres [+1.79 ; +3.25], établi | 192 blocs |
| Perte de la table privée d'un usage : sans le Tambour, sur les seules tables où siègent les HUMAINS | B4_EXPERT | +3.36 arbres [+2.42 ; +4.30], établi | 192 blocs |
| Perte de la table privée d'un usage : sans le Duel | B4_EXPERT | +0.79 arbres [+0.35 ; +1.22], établi | 192 blocs |
| Perte de la table privée d'un usage : sans le Duel, sur les seules tables où siègent les MAMMIFERES | B4_EXPERT | +1.05 arbres [+0.47 ; +1.62], établi | 192 blocs |
| Perte de la table privée d'un usage : aucun Enracinement choisi (celui de fin de Tour 7 reste automatique) | B4_EXPERT | -0.52 arbres [-0.95 ; -0.08], établi | 192 blocs |
| Perte de la table privée d'un usage : aucune Infiltration | B4_EXPERT | +3.51 arbres [+2.39 ; +4.63], établi | 192 blocs |
| Perte de la table privée d'un usage : aucun Piège tendu | B4_EXPERT | +2.00 arbres [+1.35 ; +2.65], établi | 192 blocs |
| Perte de la table privée d'un usage : aucun Piège tendu, sur les seules tables où siègent les REPTILES | B4_EXPERT | +2.65 arbres [+1.81 ; +3.48], établi | 192 blocs |

## tir-d2bis-a-usages-b3

25 déc. 2026 · historique · commit `9470397` · `labo.py usages --bot B3_ATTENTIF --jeu gardiens_vague1=true oubli_chaine=true cheffe_chantier_entame=true --blocs 384 --budget-s 1800 --question Usages des pions (B3) sous Variante 2bis-A`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Perte de la table privée d'un usage : aucun chantier : plus rien ne se construit | B3_ATTENTIF | +7.92 arbres [+7.28 ; +8.56], établi | 384 blocs |
| Perte de la table privée d'un usage : aucun Gardien construit | B3_ATTENTIF | +1.62 arbres [+1.06 ; +2.17], établi | 384 blocs |
| Perte de la table privée d'un usage : aucun Rêve construit | B3_ATTENTIF | +1.00 arbres [+0.54 ; +1.46], établi | 384 blocs |
| Perte de la table privée d'un usage : aucun Nid construit | B3_ATTENTIF | +2.09 arbres [+1.60 ; +2.59], établi | 384 blocs |
| Perte de la table privée d'un usage : on ne construit que des Gardiens | B3_ATTENTIF | +2.33 arbres [+1.73 ; +2.93], établi | 384 blocs |
| Perte de la table privée d'un usage : on ne construit que des Rêves | B3_ATTENTIF | +4.26 arbres [+3.55 ; +4.97], établi | 384 blocs |
| Perte de la table privée d'un usage : on ne construit que des Nids | B3_ATTENTIF | +3.78 arbres [+3.18 ; +4.37], établi | 384 blocs |
| Perte de la table privée d'un usage : 2e pose jamais dans la forêt d'un autre | B3_ATTENTIF | +0.52 arbres [+0.24 ; +0.80], établi | 384 blocs |
| Perte de la table privée d'un usage : 2e pose jamais sur son propre rayon | B3_ATTENTIF | +0.25 arbres [+0.08 ; +0.43], établi | 384 blocs |
| Perte de la table privée d'un usage : 1re pose en forêt seulement | B3_ATTENTIF | +1.78 arbres [+1.29 ; +2.27], établi | 384 blocs |
| Perte de la table privée d'un usage : personne sur un Rêve actif | B3_ATTENTIF | +1.23 arbres [+0.77 ; +1.70], établi | 384 blocs |
| Perte de la table privée d'un usage : personne sur un Gardien actif | B3_ATTENTIF | +2.39 arbres [+1.95 ; +2.82], établi | 384 blocs |
| Perte de la table privée d'un usage : personne sur un sanctuaire | B3_ATTENTIF | +0.03 arbres [-0.03 ; +0.09], non établi | 384 blocs |
| Perte de la table privée d'un usage : sans le Tambour | B3_ATTENTIF | +1.27 arbres [+0.83 ; +1.71], établi | 384 blocs |
| Perte de la table privée d'un usage : sans le Tambour, sur les seules tables où siègent les HUMAINS | B3_ATTENTIF | +1.69 arbres [+1.12 ; +2.27], établi | 384 blocs |
| Perte de la table privée d'un usage : sans le Duel | B3_ATTENTIF | +0.40 arbres [+0.24 ; +0.56], établi | 384 blocs |
| Perte de la table privée d'un usage : sans le Duel, sur les seules tables où siègent les MAMMIFERES | B3_ATTENTIF | +0.53 arbres [+0.32 ; +0.75], établi | 384 blocs |
| Perte de la table privée d'un usage : aucun Enracinement choisi (celui de fin de Tour 7 reste automatique) | B3_ATTENTIF | +0.11 arbres [-0.13 ; +0.36], non établi | 384 blocs |
| Perte de la table privée d'un usage : aucune Infiltration | B3_ATTENTIF | +4.97 arbres [+4.35 ; +5.59], établi | 384 blocs |
| Perte de la table privée d'un usage : aucun Piège tendu | B3_ATTENTIF | +1.27 arbres [+0.88 ; +1.67], établi | 384 blocs |
| Perte de la table privée d'un usage : aucun Piège tendu, sur les seules tables où siègent les REPTILES | B3_ATTENTIF | +1.70 arbres [+1.18 ; +2.21], établi | 384 blocs |

## tir-d2bis-a-sans-appariement

25 déc. 2026 · historique · commit `37158cb` · `labo.py comparer --variante gardiens_vague1=true oubli_chaine=true cheffe_chantier_entame=true --bots B4_SANS_APPARIEMENT,B3_SANS_APPARIEMENT --precision 0.15 --max-paires 1536 --budget-s 5400 --question Variante 2bis-A sans convention d'appariement`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Variante 2bis-A sans convention d'appariement — {"cheffe_chantier_entame": true, "gardiens_vague1": true, "oubli_chaine": true} moins jeu par défaut | B4_SANS_APPARIEMENT | -2.76 arbres [-3.02 ; -2.49], établi | 1536 paires |
| Variante 2bis-A sans convention d'appariement — {"cheffe_chantier_entame": true, "gardiens_vague1": true, "oubli_chaine": true} moins jeu par défaut | B3_SANS_APPARIEMENT | -3.97 arbres [-4.24 ; -3.70], établi | 1536 paires |

## tir-d2bis-a-chance

25 déc. 2026 · historique · commit `e1e9479` · `labo.py chance --bots B3_ATTENTIF,B4_EXPERT --jeu gardiens_vague1=true oubli_chaine=true cheffe_chantier_entame=true --tables 160 --pioches 4 --des 4 --repliques 1 --budget-s 3600 --question Presence des Peuples et taille de table sous Variante 2bis-A`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Chance à table fixée : écart-type du score d'une partie à l'autre | B3_ATTENTIF | 11.60 points de forêt [11.00 ; 12.10], descriptif | 160 tables |
| Score des tables où siègent les MAMMIFERES, moins les autres tables | B3_ATTENTIF | -1.10 points de forêt [-4.50 ; +1.80], non établi | 160 tables |
| Score des tables où siègent les REPTILES, moins les autres tables | B3_ATTENTIF | +10.20 points de forêt [+7.50 ; +13.30], établi | 160 tables |
| Score des tables où siègent les OISEAUX, moins les autres tables | B3_ATTENTIF | -1.10 points de forêt [-4.20 ; +2.30], non établi | 160 tables |
| Score des tables où siègent les HUMAINS, moins les autres tables | B3_ATTENTIF | -4.50 points de forêt [-7.60 ; -1.40], établi | 160 tables |
| Score des tables où siègent les ENTITES, moins les autres tables | B3_ATTENTIF | +0.40 points de forêt [-3.10 ; +4.60], non établi | 160 tables |
| Score des tables où siègent les INSECTES, moins les autres tables | B3_ATTENTIF | -4.00 points de forêt [-7.70 ; -0.80], établi | 160 tables |
| Chance à table fixée : écart-type du score d'une partie à l'autre | B4_EXPERT | 12.60 points de forêt [12.00 ; 13.20], descriptif | 160 tables |
| Score des tables où siègent les MAMMIFERES, moins les autres tables | B4_EXPERT | -4.40 points de forêt [-6.90 ; -1.90], établi | 160 tables |
| Score des tables où siègent les REPTILES, moins les autres tables | B4_EXPERT | +6.50 points de forêt [+4.60 ; +9.10], établi | 160 tables |
| Score des tables où siègent les OISEAUX, moins les autres tables | B4_EXPERT | -2.80 points de forêt [-5.50 ; -0.30], établi | 160 tables |
| Score des tables où siègent les HUMAINS, moins les autres tables | B4_EXPERT | +4.00 points de forêt [+1.70 ; +6.20], établi | 160 tables |
| Score des tables où siègent les ENTITES, moins les autres tables | B4_EXPERT | +2.40 points de forêt [-0.20 ; +5.30], non établi | 160 tables |
| Score des tables où siègent les INSECTES, moins les autres tables | B4_EXPERT | -5.70 points de forêt [-8.20 ; -3.40], établi | 160 tables |
| B4_EXPERT moins B3_ATTENTIF | B4_EXPERT, B3_ATTENTIF | +1.55 arbres [+1.06 ; +2.13], établi | 160 tables |
| Part de la chance dans la variance du score, sur l'échelle B3_ATTENTIF < B4_EXPERT | B3_ATTENTIF, B4_EXPERT | 98.60 % [97.20 ; 99.30], descriptif | 160 tables |

## tir-d2bis-a-causes

25 déc. 2026 · historique · commit `8808e79` · `labo.py causes --bots B3_ATTENTIF,B4_EXPERT --variante gardiens_vague1=true oubli_chaine=true cheffe_chantier_entame=true --parties 768 --budget-s 3600 --question Causes et devenir des machines sous Variante 2bis-A`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Sur 100 arbres au départ : arbres debout, jeu de base | B3_ATTENTIF | 59.00 arbres sur 100 [58.00 ; 59.90], descriptif | 768 parties |
| Sur 100 arbres au départ : arbres repoussés au Décompte, jeu de base | B3_ATTENTIF | 8.40 arbres sur 100 [8.10 ; 8.80], descriptif | 768 parties |
| Sur 100 arbres au départ : arbres restés souches, jeu de base | B3_ATTENTIF | 1.40 arbres sur 100 [1.20 ; 1.70], descriptif | 768 parties |
| Sur 100 arbres au départ : arbres retirés par une Percée, jeu de base | B3_ATTENTIF | 15.20 arbres sur 100 [14.70 ; 15.70], descriptif | 768 parties |
| Sur 100 arbres au départ : arbres retirés par une Coupe rase, jeu de base | B3_ATTENTIF | 16.00 arbres sur 100 [15.30 ; 16.70], descriptif | 768 parties |
| Sur 100 arbres au départ : bois retiré par la Coupe rase au cœur, jeu de base | B3_ATTENTIF | 13.10 arbres sur 100 [12.40 ; 13.70], descriptif | 768 parties |
| Sur 100 arbres au départ : arbres debout, jeu de base | B4_EXPERT | 59.00 arbres sur 100 [57.90 ; 60.20], descriptif | 768 parties |
| Sur 100 arbres au départ : arbres repoussés au Décompte, jeu de base | B4_EXPERT | 7.70 arbres sur 100 [7.30 ; 8.00], descriptif | 768 parties |
| Sur 100 arbres au départ : arbres restés souches, jeu de base | B4_EXPERT | 2.00 arbres sur 100 [1.80 ; 2.30], descriptif | 768 parties |
| Sur 100 arbres au départ : arbres retirés par une Percée, jeu de base | B4_EXPERT | 13.40 arbres sur 100 [12.90 ; 13.90], descriptif | 768 parties |
| Sur 100 arbres au départ : arbres retirés par une Coupe rase, jeu de base | B4_EXPERT | 17.90 arbres sur 100 [17.10 ; 18.70], descriptif | 768 parties |
| Sur 100 arbres au départ : bois retiré par la Coupe rase au cœur, jeu de base | B4_EXPERT | 15.10 arbres sur 100 [14.40 ; 15.80], descriptif | 768 parties |
| Sur 100 arbres au départ : arbres debout, avec {"cheffe_chantier_entame": true, "gardiens_vague1": true, "oubli_chaine": true} | B3_ATTENTIF | 50.50 arbres sur 100 [49.50 ; 51.50], descriptif | 768 parties |
| Sur 100 arbres au départ : arbres repoussés au Décompte, avec {"cheffe_chantier_entame": true, "gardiens_vague1": true, "oubli_chaine": true} | B3_ATTENTIF | 8.20 arbres sur 100 [7.90 ; 8.50], descriptif | 768 parties |
| Sur 100 arbres au départ : arbres restés souches, avec {"cheffe_chantier_entame": true, "gardiens_vague1": true, "oubli_chaine": true} | B3_ATTENTIF | 1.70 arbres sur 100 [1.50 ; 2.00], descriptif | 768 parties |
| Sur 100 arbres au départ : arbres retirés par une Percée, avec {"cheffe_chantier_entame": true, "gardiens_vague1": true, "oubli_chaine": true} | B3_ATTENTIF | 19.70 arbres sur 100 [19.20 ; 20.10], descriptif | 768 parties |
| Sur 100 arbres au départ : arbres retirés par une Coupe rase, avec {"cheffe_chantier_entame": true, "gardiens_vague1": true, "oubli_chaine": true} | B3_ATTENTIF | 19.90 arbres sur 100 [19.10 ; 20.70], descriptif | 768 parties |
| Sur 100 arbres au départ : bois retiré par la Coupe rase au cœur, avec {"cheffe_chantier_entame": true, "gardiens_vague1": true, "oubli_chaine": true} | B3_ATTENTIF | 16.40 arbres sur 100 [15.70 ; 17.10], descriptif | 768 parties |
| Sur 100 arbres au départ : arbres debout, avec {"cheffe_chantier_entame": true, "gardiens_vague1": true, "oubli_chaine": true} | B4_EXPERT | 55.50 arbres sur 100 [54.40 ; 56.60], descriptif | 768 parties |
| Sur 100 arbres au départ : arbres repoussés au Décompte, avec {"cheffe_chantier_entame": true, "gardiens_vague1": true, "oubli_chaine": true} | B4_EXPERT | 6.90 arbres sur 100 [6.60 ; 7.20], descriptif | 768 parties |
| Sur 100 arbres au départ : arbres restés souches, avec {"cheffe_chantier_entame": true, "gardiens_vague1": true, "oubli_chaine": true} | B4_EXPERT | 3.10 arbres sur 100 [2.70 ; 3.40], descriptif | 768 parties |
| Sur 100 arbres au départ : arbres retirés par une Percée, avec {"cheffe_chantier_entame": true, "gardiens_vague1": true, "oubli_chaine": true} | B4_EXPERT | 15.20 arbres sur 100 [14.70 ; 15.80], descriptif | 768 parties |
| Sur 100 arbres au départ : arbres retirés par une Coupe rase, avec {"cheffe_chantier_entame": true, "gardiens_vague1": true, "oubli_chaine": true} | B4_EXPERT | 19.30 arbres sur 100 [18.50 ; 20.10], descriptif | 768 parties |
| Sur 100 arbres au départ : bois retiré par la Coupe rase au cœur, avec {"cheffe_chantier_entame": true, "gardiens_vague1": true, "oubli_chaine": true} | B4_EXPERT | 16.20 arbres sur 100 [15.50 ; 16.90], descriptif | 768 parties |

## tir-d2bis-a-bouquet

25 déc. 2026 · historique · commit `67a5a7d` · `labo.py comparer --variante gardiens_vague1=true oubli_chaine=true cheffe_chantier_entame=true --robuste --precision 0.10 --max-paires 1536 --budget-s 7200 --question Variante 2bis-A (Oubli en chaine 1 a N, 1 pion max par case) contre jeu actuel`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Variante 2bis-A (Oubli en chaine 1 a N, 1 pion max par case) contre jeu actuel — {"cheffe_chantier_entame": true, "gardiens_vague1": true, "oubli_chaine": true} moins jeu par défaut (objectif CONSERVATION_PURE) | B4_EXPERT | -1.50 arbres [-1.74 ; -1.25], établi | 1536 paires |
| Variante 2bis-A (Oubli en chaine 1 a N, 1 pion max par case) contre jeu actuel — {"cheffe_chantier_entame": true, "gardiens_vague1": true, "oubli_chaine": true} moins jeu par défaut | B4_EXPERT | -2.39 arbres [-2.68 ; -2.10], établi | 1536 paires |
| Variante 2bis-A (Oubli en chaine 1 a N, 1 pion max par case) contre jeu actuel — {"cheffe_chantier_entame": true, "gardiens_vague1": true, "oubli_chaine": true} moins jeu par défaut (objectif TRIOMPHE_PRIORITAIRE) | B4_EXPERT | -2.56 arbres [-2.88 ; -2.24], établi | 1536 paires |
| Variante 2bis-A (Oubli en chaine 1 a N, 1 pion max par case) contre jeu actuel — {"cheffe_chantier_entame": true, "gardiens_vague1": true, "oubli_chaine": true} moins jeu par défaut (objectif CONSERVATION_PURE) | B3_ATTENTIF | -3.98 arbres [-4.24 ; -3.71], établi | 1536 paires |
| Variante 2bis-A (Oubli en chaine 1 a N, 1 pion max par case) contre jeu actuel — {"cheffe_chantier_entame": true, "gardiens_vague1": true, "oubli_chaine": true} moins jeu par défaut | B3_ATTENTIF | -3.90 arbres [-4.16 ; -3.63], établi | 1536 paires |
| Variante 2bis-A (Oubli en chaine 1 a N, 1 pion max par case) contre jeu actuel — {"cheffe_chantier_entame": true, "gardiens_vague1": true, "oubli_chaine": true} moins jeu par défaut (objectif TRIOMPHE_PRIORITAIRE) | B3_ATTENTIF | -4.55 arbres [-4.84 ; -4.26], établi | 1536 paires |

## tir-d2bis-a-apport-b4

25 déc. 2026 · historique · commit `0576528` · `labo.py apport --fort B4_EXPERT --neutre B1_DEBUTANT --jeu gardiens_vague1=true oubli_chaine=true cheffe_chantier_entame=true --blocs 192 --budget-s 3600 --question Apport des Peuples (B4/B1) sous Variante 2bis-A`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Équipe toute B4_EXPERT moins équipe toute B1_DEBUTANT | B4_EXPERT, B1_DEBUTANT | +11.99 arbres [+10.88 ; +13.10], établi | 192 blocs |
| Apport du jeu des MAMMIFERES (siège tenu par B4_EXPERT au lieu de B1_DEBUTANT) | B4_EXPERT, B1_DEBUTANT | +0.93 arbres [+0.53 ; +1.33], établi | 144 blocs |
| Apport du jeu des REPTILES (siège tenu par B4_EXPERT au lieu de B1_DEBUTANT) | B4_EXPERT, B1_DEBUTANT | +4.08 arbres [+3.60 ; +4.56], établi | 145 blocs |
| Apport du jeu des OISEAUX (siège tenu par B4_EXPERT au lieu de B1_DEBUTANT) | B4_EXPERT, B1_DEBUTANT | +1.44 arbres [+1.05 ; +1.83], établi | 144 blocs |
| Apport du jeu des HUMAINS (siège tenu par B4_EXPERT au lieu de B1_DEBUTANT) | B4_EXPERT, B1_DEBUTANT | +5.81 arbres [+5.18 ; +6.44], établi | 144 blocs |
| Apport du jeu des ENTITES (siège tenu par B4_EXPERT au lieu de B1_DEBUTANT) | B4_EXPERT, B1_DEBUTANT | +2.32 arbres [+1.90 ; +2.73], établi | 144 blocs |
| Apport du jeu des INSECTES (siège tenu par B4_EXPERT au lieu de B1_DEBUTANT) | B4_EXPERT, B1_DEBUTANT | +1.40 arbres [+1.03 ; +1.76], établi | 143 blocs |

## tir-d2bis-a-apport-b3

25 déc. 2026 · historique · commit `55a6f2b` · `labo.py apport --fort B3_ATTENTIF --neutre B2_FAMILIAL --jeu gardiens_vague1=true oubli_chaine=true cheffe_chantier_entame=true --blocs 384 --budget-s 1800 --question Apport des Peuples (B3/B2) sous Variante 2bis-A`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Équipe toute B3_ATTENTIF moins équipe toute B2_FAMILIAL | B3_ATTENTIF, B2_FAMILIAL | +9.43 arbres [+8.75 ; +10.11], établi | 384 blocs |
| Apport du jeu des MAMMIFERES (siège tenu par B3_ATTENTIF au lieu de B2_FAMILIAL) | B3_ATTENTIF, B2_FAMILIAL | +1.46 arbres [+1.17 ; +1.75], établi | 290 blocs |
| Apport du jeu des REPTILES (siège tenu par B3_ATTENTIF au lieu de B2_FAMILIAL) | B3_ATTENTIF, B2_FAMILIAL | +3.07 arbres [+2.75 ; +3.38], établi | 288 blocs |
| Apport du jeu des OISEAUX (siège tenu par B3_ATTENTIF au lieu de B2_FAMILIAL) | B3_ATTENTIF, B2_FAMILIAL | +1.96 arbres [+1.67 ; +2.24], établi | 288 blocs |
| Apport du jeu des HUMAINS (siège tenu par B3_ATTENTIF au lieu de B2_FAMILIAL) | B3_ATTENTIF, B2_FAMILIAL | +1.81 arbres [+1.44 ; +2.17], établi | 288 blocs |
| Apport du jeu des ENTITES (siège tenu par B3_ATTENTIF au lieu de B2_FAMILIAL) | B3_ATTENTIF, B2_FAMILIAL | +1.70 arbres [+1.47 ; +1.94], établi | 288 blocs |
| Apport du jeu des INSECTES (siège tenu par B3_ATTENTIF au lieu de B2_FAMILIAL) | B3_ATTENTIF, B2_FAMILIAL | +2.58 arbres [+2.27 ; +2.89], établi | 286 blocs |

## tir-d2bis-a-6j

25 déc. 2026 · historique · commit `206a384` · `labo.py comparer --variante gardiens_vague1=true oubli_chaine=true cheffe_chantier_entame=true --joueurs 6 --bots B4_EXPERT,B3_ATTENTIF --max-paires 768 --budget-s 5400 --question Variante 2bis-A contre jeu actuel a 6 joueurs`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Variante 2bis-A contre jeu actuel a 6 joueurs — {"cheffe_chantier_entame": true, "gardiens_vague1": true, "oubli_chaine": true} moins jeu par défaut | B4_EXPERT | -1.84 arbres [-2.37 ; -1.31], établi | 768 paires |
| Variante 2bis-A contre jeu actuel a 6 joueurs — {"cheffe_chantier_entame": true, "gardiens_vague1": true, "oubli_chaine": true} moins jeu par défaut | B3_ATTENTIF | -5.25 arbres [-5.65 ; -4.84], établi | 768 paires |

## tir-d2bis-a-3j

25 déc. 2026 · historique · commit `724ed0e` · `labo.py comparer --variante gardiens_vague1=true oubli_chaine=true cheffe_chantier_entame=true --joueurs 3 --bots B4_EXPERT,B3_ATTENTIF --max-paires 768 --budget-s 5400 --question Variante 2bis-A contre jeu actuel a 3 joueurs`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Variante 2bis-A contre jeu actuel a 3 joueurs — {"cheffe_chantier_entame": true, "gardiens_vague1": true, "oubli_chaine": true} moins jeu par défaut | B4_EXPERT | -2.49 arbres [-2.95 ; -2.04], établi | 384 paires |
| Variante 2bis-A contre jeu actuel a 3 joueurs — {"cheffe_chantier_entame": true, "gardiens_vague1": true, "oubli_chaine": true} moins jeu par défaut | B3_ATTENTIF | -2.92 arbres [-3.39 ; -2.45], établi | 384 paires |

## tir-d2-usages-b4

25 déc. 2026 · historique · commit `3db507a` · `labo.py usages --bot B4_EXPERT --jeu gardiens_vague1=true tambour_appel=true cheffe_chantier_entame=true --blocs 192 --budget-s 3600 --question Usages des pions (B4) sous Dossier 2`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Perte de la table privée d'un usage : aucun chantier : plus rien ne se construit | B4_EXPERT | +9.45 arbres [+8.50 ; +10.41], établi | 192 blocs |
| Perte de la table privée d'un usage : aucun Gardien construit | B4_EXPERT | -0.05 arbres [-0.82 ; +0.73], non établi | 192 blocs |
| Perte de la table privée d'un usage : aucun Rêve construit | B4_EXPERT | +5.65 arbres [+4.73 ; +6.56], établi | 192 blocs |
| Perte de la table privée d'un usage : aucun Nid construit | B4_EXPERT | -0.33 arbres [-1.12 ; +0.45], non établi | 192 blocs |
| Perte de la table privée d'un usage : on ne construit que des Gardiens | B4_EXPERT | +6.59 arbres [+5.63 ; +7.55], établi | 192 blocs |
| Perte de la table privée d'un usage : on ne construit que des Rêves | B4_EXPERT | +0.98 arbres [+0.06 ; +1.90], établi | 192 blocs |
| Perte de la table privée d'un usage : on ne construit que des Nids | B4_EXPERT | +7.54 arbres [+6.62 ; +8.46], établi | 192 blocs |
| Perte de la table privée d'un usage : 2e pose jamais dans la forêt d'un autre | B4_EXPERT | +1.43 arbres [+0.73 ; +2.13], établi | 192 blocs |
| Perte de la table privée d'un usage : 2e pose jamais sur son propre rayon | B4_EXPERT | +0.39 arbres [+0.06 ; +0.72], établi | 192 blocs |
| Perte de la table privée d'un usage : 1re pose en forêt seulement | B4_EXPERT | +6.17 arbres [+5.25 ; +7.09], établi | 192 blocs |
| Perte de la table privée d'un usage : personne sur un Rêve actif | B4_EXPERT | +6.38 arbres [+5.41 ; +7.35], établi | 192 blocs |
| Perte de la table privée d'un usage : personne sur un Gardien actif | B4_EXPERT | +0.06 arbres [-0.14 ; +0.26], non établi | 192 blocs |
| Perte de la table privée d'un usage : personne sur un sanctuaire | B4_EXPERT | +0.45 arbres [+0.23 ; +0.66], établi | 192 blocs |
| Perte de la table privée d'un usage : sans le Tambour | B4_EXPERT | +2.34 arbres [+1.57 ; +3.12], établi | 192 blocs |
| Perte de la table privée d'un usage : sans le Tambour, sur les seules tables où siègent les HUMAINS | B4_EXPERT | +3.12 arbres [+2.12 ; +4.13], établi | 192 blocs |
| Perte de la table privée d'un usage : sans le Duel | B4_EXPERT | +0.62 arbres [+0.09 ; +1.15], établi | 192 blocs |
| Perte de la table privée d'un usage : sans le Duel, sur les seules tables où siègent les MAMMIFERES | B4_EXPERT | +0.83 arbres [+0.12 ; +1.53], établi | 192 blocs |
| Perte de la table privée d'un usage : aucun Enracinement choisi (celui de fin de Tour 7 reste automatique) | B4_EXPERT | -0.31 arbres [-0.64 ; +0.02], non établi | 192 blocs |
| Perte de la table privée d'un usage : aucune Infiltration | B4_EXPERT | +2.73 arbres [+1.63 ; +3.83], établi | 192 blocs |
| Perte de la table privée d'un usage : aucun Piège tendu | B4_EXPERT | +1.61 arbres [+0.98 ; +2.25], établi | 192 blocs |
| Perte de la table privée d'un usage : aucun Piège tendu, sur les seules tables où siègent les REPTILES | B4_EXPERT | +2.14 arbres [+1.31 ; +2.96], établi | 192 blocs |

## tir-d2-usages-b3

25 déc. 2026 · historique · commit `ff41651` · `labo.py usages --bot B3_ATTENTIF --jeu gardiens_vague1=true tambour_appel=true cheffe_chantier_entame=true --blocs 384 --budget-s 1800 --question Usages des pions (B3) sous Dossier 2`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Perte de la table privée d'un usage : aucun chantier : plus rien ne se construit | B3_ATTENTIF | +10.64 arbres [+10.01 ; +11.26], établi | 384 blocs |
| Perte de la table privée d'un usage : aucun Gardien construit | B3_ATTENTIF | -0.35 arbres [-0.84 ; +0.14], non établi | 384 blocs |
| Perte de la table privée d'un usage : aucun Rêve construit | B3_ATTENTIF | +3.72 arbres [+3.22 ; +4.23], établi | 384 blocs |
| Perte de la table privée d'un usage : aucun Nid construit | B3_ATTENTIF | +1.53 arbres [+1.02 ; +2.04], établi | 384 blocs |
| Perte de la table privée d'un usage : on ne construit que des Gardiens | B3_ATTENTIF | +5.04 arbres [+4.42 ; +5.66], établi | 384 blocs |
| Perte de la table privée d'un usage : on ne construit que des Rêves | B3_ATTENTIF | +0.80 arbres [+0.14 ; +1.47], établi | 384 blocs |
| Perte de la table privée d'un usage : on ne construit que des Nids | B3_ATTENTIF | +6.49 arbres [+5.90 ; +7.09], établi | 384 blocs |
| Perte de la table privée d'un usage : 2e pose jamais dans la forêt d'un autre | B3_ATTENTIF | +0.17 arbres [-0.11 ; +0.45], non établi | 384 blocs |
| Perte de la table privée d'un usage : 2e pose jamais sur son propre rayon | B3_ATTENTIF | +0.27 arbres [+0.08 ; +0.46], établi | 384 blocs |
| Perte de la table privée d'un usage : 1re pose en forêt seulement | B3_ATTENTIF | +4.18 arbres [+3.65 ; +4.72], établi | 384 blocs |
| Perte de la table privée d'un usage : personne sur un Rêve actif | B3_ATTENTIF | +3.77 arbres [+3.27 ; +4.26], établi | 384 blocs |
| Perte de la table privée d'un usage : personne sur un Gardien actif | B3_ATTENTIF | +1.83 arbres [+1.39 ; +2.26], établi | 384 blocs |
| Perte de la table privée d'un usage : personne sur un sanctuaire | B3_ATTENTIF | +0.01 arbres [-0.02 ; +0.03], non établi | 384 blocs |
| Perte de la table privée d'un usage : sans le Tambour | B3_ATTENTIF | +3.64 arbres [+3.13 ; +4.14], établi | 384 blocs |
| Perte de la table privée d'un usage : sans le Tambour, sur les seules tables où siègent les HUMAINS | B3_ATTENTIF | +4.85 arbres [+4.24 ; +5.47], établi | 384 blocs |
| Perte de la table privée d'un usage : sans le Duel | B3_ATTENTIF | +0.36 arbres [+0.21 ; +0.52], établi | 384 blocs |
| Perte de la table privée d'un usage : sans le Duel, sur les seules tables où siègent les MAMMIFERES | B3_ATTENTIF | +0.48 arbres [+0.28 ; +0.69], établi | 384 blocs |
| Perte de la table privée d'un usage : aucun Enracinement choisi (celui de fin de Tour 7 reste automatique) | B3_ATTENTIF | +0.17 arbres [-0.06 ; +0.39], non établi | 384 blocs |
| Perte de la table privée d'un usage : aucune Infiltration | B3_ATTENTIF | +2.39 arbres [+1.77 ; +3.00], établi | 384 blocs |
| Perte de la table privée d'un usage : aucun Piège tendu | B3_ATTENTIF | +0.73 arbres [+0.36 ; +1.10], établi | 384 blocs |
| Perte de la table privée d'un usage : aucun Piège tendu, sur les seules tables où siègent les REPTILES | B3_ATTENTIF | +0.97 arbres [+0.48 ; +1.46], établi | 384 blocs |

## tir-d2-tambour-seul

25 déc. 2026 · historique · commit `bfa9380` · `labo.py comparer --variante tambour_appel=true --robuste --precision 0.10 --max-paires 1536 --budget-s 5400 --question Brique 2 seule : Tambour d'appel et Oubli a 2 Defenseurs`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Brique 2 seule : Tambour d'appel et Oubli a 2 Defenseurs — {"tambour_appel": true} moins jeu par défaut (objectif CONSERVATION_PURE) | B4_EXPERT | -0.24 arbres [-0.38 ; -0.09], négligeable | 1536 paires |
| Brique 2 seule : Tambour d'appel et Oubli a 2 Defenseurs — {"tambour_appel": true} moins jeu par défaut | B4_EXPERT | +0.02 arbres [-0.17 ; +0.20], négligeable | 1536 paires |
| Brique 2 seule : Tambour d'appel et Oubli a 2 Defenseurs — {"tambour_appel": true} moins jeu par défaut (objectif TRIOMPHE_PRIORITAIRE) | B4_EXPERT | -0.20 arbres [-0.40 ; -0.01], négligeable | 1536 paires |
| Brique 2 seule : Tambour d'appel et Oubli a 2 Defenseurs — {"tambour_appel": true} moins jeu par défaut (objectif CONSERVATION_PURE) | B3_ATTENTIF | -0.25 arbres [-0.35 ; -0.16], négligeable | 768 paires |
| Brique 2 seule : Tambour d'appel et Oubli a 2 Defenseurs — {"tambour_appel": true} moins jeu par défaut | B3_ATTENTIF | -0.18 arbres [-0.28 ; -0.08], négligeable | 384 paires |
| Brique 2 seule : Tambour d'appel et Oubli a 2 Defenseurs — {"tambour_appel": true} moins jeu par défaut (objectif TRIOMPHE_PRIORITAIRE) | B3_ATTENTIF | -0.24 arbres [-0.33 ; -0.15], négligeable | 768 paires |

## tir-d2-sans-appariement

25 déc. 2026 · historique · commit `ea16254` · `labo.py comparer --variante gardiens_vague1=true tambour_appel=true cheffe_chantier_entame=true --bots B4_SANS_APPARIEMENT,B3_SANS_APPARIEMENT --precision 0.15 --max-paires 1536 --budget-s 5400 --question Dossier 2 sans convention d'appariement`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Dossier 2 sans convention d'appariement — {"cheffe_chantier_entame": true, "gardiens_vague1": true, "tambour_appel": true} moins jeu par défaut | B4_SANS_APPARIEMENT | -0.42 arbres [-0.60 ; -0.25], négligeable | 1536 paires |
| Dossier 2 sans convention d'appariement — {"cheffe_chantier_entame": true, "gardiens_vague1": true, "tambour_appel": true} moins jeu par défaut | B3_SANS_APPARIEMENT | -1.05 arbres [-1.21 ; -0.88], établi | 1536 paires |

## tir-d2-gardiens-v1

25 déc. 2026 · historique · commit `e0a550b` · `labo.py comparer --variante gardiens_vague1=true --robuste --precision 0.10 --max-paires 1536 --budget-s 5400 --question Brique 1 seule : Gardiens en jeu ouverts en 1re vague`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Brique 1 seule : Gardiens en jeu ouverts en 1re vague — {"gardiens_vague1": true} moins jeu par défaut (objectif CONSERVATION_PURE) | B4_EXPERT | -0.07 arbres [-0.16 ; +0.03], négligeable | 1536 paires |
| Brique 1 seule : Gardiens en jeu ouverts en 1re vague — {"gardiens_vague1": true} moins jeu par défaut | B4_EXPERT | -0.06 arbres [-0.15 ; +0.03], négligeable | 1536 paires |
| Brique 1 seule : Gardiens en jeu ouverts en 1re vague — {"gardiens_vague1": true} moins jeu par défaut (objectif TRIOMPHE_PRIORITAIRE) | B4_EXPERT | +0.04 arbres [-0.04 ; +0.12], négligeable | 768 paires |
| Brique 1 seule : Gardiens en jeu ouverts en 1re vague — {"gardiens_vague1": true} moins jeu par défaut (objectif CONSERVATION_PURE) | B3_ATTENTIF | -0.20 arbres [-0.32 ; -0.08], négligeable | 1536 paires |
| Brique 1 seule : Gardiens en jeu ouverts en 1re vague — {"gardiens_vague1": true} moins jeu par défaut | B3_ATTENTIF | -0.13 arbres [-0.26 ; -0.00], négligeable | 1536 paires |
| Brique 1 seule : Gardiens en jeu ouverts en 1re vague — {"gardiens_vague1": true} moins jeu par défaut (objectif TRIOMPHE_PRIORITAIRE) | B3_ATTENTIF | -0.06 arbres [-0.19 ; +0.08], négligeable | 1536 paires |

## tir-d2-cheffe-seule

25 déc. 2026 · historique · commit `8effa23` · `labo.py comparer --variante cheffe_chantier_entame=true --avec-tuiles 23 --robuste --precision 0.10 --max-paires 1536 --budget-s 5400 --question Brique 3 seule : La Cheffe sur chantier deja entame`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Brique 3 seule : La Cheffe sur chantier deja entame — {"cheffe_chantier_entame": true} moins jeu par défaut (tables avec #23 Le Rêve de la Cheffe) (objectif CONSERVATION_PURE) | B4_EXPERT | -0.72 arbres [-0.90 ; -0.53], négligeable | 1536 paires |
| Brique 3 seule : La Cheffe sur chantier deja entame — {"cheffe_chantier_entame": true} moins jeu par défaut (tables avec #23 Le Rêve de la Cheffe) | B4_EXPERT | -0.76 arbres [-0.99 ; -0.53], négligeable | 1536 paires |
| Brique 3 seule : La Cheffe sur chantier deja entame — {"cheffe_chantier_entame": true} moins jeu par défaut (tables avec #23 Le Rêve de la Cheffe) (objectif TRIOMPHE_PRIORITAIRE) | B4_EXPERT | -1.41 arbres [-1.66 ; -1.16], établi | 1536 paires |
| Brique 3 seule : La Cheffe sur chantier deja entame — {"cheffe_chantier_entame": true} moins jeu par défaut (tables avec #23 Le Rêve de la Cheffe) (objectif CONSERVATION_PURE) | B3_ATTENTIF | -2.06 arbres [-2.26 ; -1.85], établi | 1536 paires |
| Brique 3 seule : La Cheffe sur chantier deja entame — {"cheffe_chantier_entame": true} moins jeu par défaut (tables avec #23 Le Rêve de la Cheffe) | B3_ATTENTIF | -2.06 arbres [-2.27 ; -1.85], établi | 1536 paires |
| Brique 3 seule : La Cheffe sur chantier deja entame — {"cheffe_chantier_entame": true} moins jeu par défaut (tables avec #23 Le Rêve de la Cheffe) (objectif TRIOMPHE_PRIORITAIRE) | B3_ATTENTIF | -2.53 arbres [-2.76 ; -2.31], établi | 1536 paires |

## tir-d2-cheffe-allie

25 déc. 2026 · historique · commit `f1069ce` · `labo.py comparer --reference cheffe_chantier_entame=true --variante cheffe_chantier_entame=true cheffe_chantier_allie=true --avec-tuiles 23 --robuste --precision 0.10 --max-paires 1536 --budget-s 5400 --question Temoin La Cheffe : pion allie exige contre tout chantier entame`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Temoin La Cheffe : pion allie exige contre tout chantier entame — {"cheffe_chantier_allie": true, "cheffe_chantier_entame": true} moins {"cheffe_chantier_entame": true} (tables avec #23 Le Rêve de la Cheffe) (objectif CONSERVATION_PURE) | B4_EXPERT | +0.03 arbres [-0.11 ; +0.17], négligeable | 1536 paires |
| Temoin La Cheffe : pion allie exige contre tout chantier entame — {"cheffe_chantier_allie": true, "cheffe_chantier_entame": true} moins {"cheffe_chantier_entame": true} (tables avec #23 Le Rêve de la Cheffe) | B4_EXPERT | -0.09 arbres [-0.28 ; +0.09], négligeable | 1536 paires |
| Temoin La Cheffe : pion allie exige contre tout chantier entame — {"cheffe_chantier_allie": true, "cheffe_chantier_entame": true} moins {"cheffe_chantier_entame": true} (tables avec #23 Le Rêve de la Cheffe) (objectif TRIOMPHE_PRIORITAIRE) | B4_EXPERT | +0.14 arbres [-0.05 ; +0.33], négligeable | 1536 paires |
| Temoin La Cheffe : pion allie exige contre tout chantier entame — {"cheffe_chantier_allie": true, "cheffe_chantier_entame": true} moins {"cheffe_chantier_entame": true} (tables avec #23 Le Rêve de la Cheffe) (objectif CONSERVATION_PURE) | B3_ATTENTIF | +0.42 arbres [+0.28 ; +0.55], négligeable | 1536 paires |
| Temoin La Cheffe : pion allie exige contre tout chantier entame — {"cheffe_chantier_allie": true, "cheffe_chantier_entame": true} moins {"cheffe_chantier_entame": true} (tables avec #23 Le Rêve de la Cheffe) | B3_ATTENTIF | +0.50 arbres [+0.36 ; +0.64], négligeable | 1536 paires |
| Temoin La Cheffe : pion allie exige contre tout chantier entame — {"cheffe_chantier_allie": true, "cheffe_chantier_entame": true} moins {"cheffe_chantier_entame": true} (tables avec #23 Le Rêve de la Cheffe) (objectif TRIOMPHE_PRIORITAIRE) | B3_ATTENTIF | +0.49 arbres [+0.34 ; +0.64], négligeable | 1536 paires |

## tir-d2-chance

25 déc. 2026 · historique · commit `c07e8c5` · `labo.py chance --bots B3_ATTENTIF,B4_EXPERT --jeu gardiens_vague1=true tambour_appel=true cheffe_chantier_entame=true --tables 160 --pioches 4 --des 4 --repliques 1 --budget-s 3600 --question Presence des Peuples et taille de table sous Dossier 2`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Chance à table fixée : écart-type du score d'une partie à l'autre | B3_ATTENTIF | 11.60 points de forêt [11.10 ; 12.10], descriptif | 160 tables |
| Score des tables où siègent les MAMMIFERES, moins les autres tables | B3_ATTENTIF | -3.00 points de forêt [-5.50 ; -0.50], établi | 160 tables |
| Score des tables où siègent les REPTILES, moins les autres tables | B3_ATTENTIF | +7.20 points de forêt [+4.50 ; +9.80], établi | 160 tables |
| Score des tables où siègent les OISEAUX, moins les autres tables | B3_ATTENTIF | -3.20 points de forêt [-6.00 ; -0.30], établi | 160 tables |
| Score des tables où siègent les HUMAINS, moins les autres tables | B3_ATTENTIF | +3.40 points de forêt [+0.80 ; +6.20], établi | 160 tables |
| Score des tables où siègent les ENTITES, moins les autres tables | B3_ATTENTIF | +0.30 points de forêt [-2.70 ; +3.60], non établi | 160 tables |
| Score des tables où siègent les INSECTES, moins les autres tables | B3_ATTENTIF | -4.90 points de forêt [-7.80 ; -2.10], établi | 160 tables |
| Chance à table fixée : écart-type du score d'une partie à l'autre | B4_EXPERT | 12.70 points de forêt [12.20 ; 13.10], descriptif | 160 tables |
| Score des tables où siègent les MAMMIFERES, moins les autres tables | B4_EXPERT | -5.30 points de forêt [-8.10 ; -2.60], établi | 160 tables |
| Score des tables où siègent les REPTILES, moins les autres tables | B4_EXPERT | +4.00 points de forêt [+1.00 ; +7.20], établi | 160 tables |
| Score des tables où siègent les OISEAUX, moins les autres tables | B4_EXPERT | -4.90 points de forêt [-7.90 ; -1.90], établi | 160 tables |
| Score des tables où siègent les HUMAINS, moins les autres tables | B4_EXPERT | +7.70 points de forêt [+5.20 ; +10.10], établi | 160 tables |
| Score des tables où siègent les ENTITES, moins les autres tables | B4_EXPERT | +4.40 points de forêt [+1.50 ; +7.40], établi | 160 tables |
| Score des tables où siègent les INSECTES, moins les autres tables | B4_EXPERT | -6.00 points de forêt [-9.20 ; -3.40], établi | 160 tables |
| B4_EXPERT moins B3_ATTENTIF | B4_EXPERT, B3_ATTENTIF | +0.50 arbres [+0.01 ; +0.95], établi | 160 tables |
| Part de la chance dans la variance du score, sur l'échelle B3_ATTENTIF < B4_EXPERT | B3_ATTENTIF, B4_EXPERT | 99.80 % [99.40 ; 100.00], descriptif | 160 tables |

## tir-d2-causes

25 déc. 2026 · historique · commit `1ff2550` · `labo.py causes --bots B3_ATTENTIF,B4_EXPERT --variante gardiens_vague1=true tambour_appel=true cheffe_chantier_entame=true --parties 768 --budget-s 3600 --question Causes et devenir des machines sous Dossier 2`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Sur 100 arbres au départ : arbres debout, jeu de base | B3_ATTENTIF | 59.00 arbres sur 100 [58.00 ; 59.90], descriptif | 768 parties |
| Sur 100 arbres au départ : arbres repoussés au Décompte, jeu de base | B3_ATTENTIF | 8.40 arbres sur 100 [8.10 ; 8.80], descriptif | 768 parties |
| Sur 100 arbres au départ : arbres restés souches, jeu de base | B3_ATTENTIF | 1.40 arbres sur 100 [1.20 ; 1.70], descriptif | 768 parties |
| Sur 100 arbres au départ : arbres retirés par une Percée, jeu de base | B3_ATTENTIF | 15.20 arbres sur 100 [14.70 ; 15.70], descriptif | 768 parties |
| Sur 100 arbres au départ : arbres retirés par une Coupe rase, jeu de base | B3_ATTENTIF | 16.00 arbres sur 100 [15.30 ; 16.70], descriptif | 768 parties |
| Sur 100 arbres au départ : bois retiré par la Coupe rase au cœur, jeu de base | B3_ATTENTIF | 13.10 arbres sur 100 [12.40 ; 13.70], descriptif | 768 parties |
| Sur 100 arbres au départ : arbres debout, jeu de base | B4_EXPERT | 59.00 arbres sur 100 [57.90 ; 60.20], descriptif | 768 parties |
| Sur 100 arbres au départ : arbres repoussés au Décompte, jeu de base | B4_EXPERT | 7.70 arbres sur 100 [7.30 ; 8.00], descriptif | 768 parties |
| Sur 100 arbres au départ : arbres restés souches, jeu de base | B4_EXPERT | 2.00 arbres sur 100 [1.80 ; 2.30], descriptif | 768 parties |
| Sur 100 arbres au départ : arbres retirés par une Percée, jeu de base | B4_EXPERT | 13.40 arbres sur 100 [12.90 ; 13.90], descriptif | 768 parties |
| Sur 100 arbres au départ : arbres retirés par une Coupe rase, jeu de base | B4_EXPERT | 17.90 arbres sur 100 [17.10 ; 18.70], descriptif | 768 parties |
| Sur 100 arbres au départ : bois retiré par la Coupe rase au cœur, jeu de base | B4_EXPERT | 15.10 arbres sur 100 [14.40 ; 15.80], descriptif | 768 parties |
| Sur 100 arbres au départ : arbres debout, avec {"cheffe_chantier_entame": true, "gardiens_vague1": true, "tambour_appel": true} | B3_ATTENTIF | 56.10 arbres sur 100 [55.10 ; 57.00], descriptif | 768 parties |
| Sur 100 arbres au départ : arbres repoussés au Décompte, avec {"cheffe_chantier_entame": true, "gardiens_vague1": true, "tambour_appel": true} | B3_ATTENTIF | 8.40 arbres sur 100 [8.00 ; 8.70], descriptif | 768 parties |
| Sur 100 arbres au départ : arbres restés souches, avec {"cheffe_chantier_entame": true, "gardiens_vague1": true, "tambour_appel": true} | B3_ATTENTIF | 1.40 arbres sur 100 [1.20 ; 1.70], descriptif | 768 parties |
| Sur 100 arbres au départ : arbres retirés par une Percée, avec {"cheffe_chantier_entame": true, "gardiens_vague1": true, "tambour_appel": true} | B3_ATTENTIF | 16.80 arbres sur 100 [16.30 ; 17.20], descriptif | 768 parties |
| Sur 100 arbres au départ : arbres retirés par une Coupe rase, avec {"cheffe_chantier_entame": true, "gardiens_vague1": true, "tambour_appel": true} | B3_ATTENTIF | 17.40 arbres sur 100 [16.60 ; 18.10], descriptif | 768 parties |
| Sur 100 arbres au départ : bois retiré par la Coupe rase au cœur, avec {"cheffe_chantier_entame": true, "gardiens_vague1": true, "tambour_appel": true} | B3_ATTENTIF | 14.20 arbres sur 100 [13.60 ; 14.90], descriptif | 768 parties |
| Sur 100 arbres au départ : arbres debout, avec {"cheffe_chantier_entame": true, "gardiens_vague1": true, "tambour_appel": true} | B4_EXPERT | 59.00 arbres sur 100 [57.90 ; 60.10], descriptif | 768 parties |
| Sur 100 arbres au départ : arbres repoussés au Décompte, avec {"cheffe_chantier_entame": true, "gardiens_vague1": true, "tambour_appel": true} | B4_EXPERT | 7.40 arbres sur 100 [7.10 ; 7.80], descriptif | 768 parties |
| Sur 100 arbres au départ : arbres restés souches, avec {"cheffe_chantier_entame": true, "gardiens_vague1": true, "tambour_appel": true} | B4_EXPERT | 2.10 arbres sur 100 [1.80 ; 2.40], descriptif | 768 parties |
| Sur 100 arbres au départ : arbres retirés par une Percée, avec {"cheffe_chantier_entame": true, "gardiens_vague1": true, "tambour_appel": true} | B4_EXPERT | 13.50 arbres sur 100 [13.00 ; 14.00], descriptif | 768 parties |
| Sur 100 arbres au départ : arbres retirés par une Coupe rase, avec {"cheffe_chantier_entame": true, "gardiens_vague1": true, "tambour_appel": true} | B4_EXPERT | 18.00 arbres sur 100 [17.20 ; 18.70], descriptif | 768 parties |
| Sur 100 arbres au départ : bois retiré par la Coupe rase au cœur, avec {"cheffe_chantier_entame": true, "gardiens_vague1": true, "tambour_appel": true} | B4_EXPERT | 15.10 arbres sur 100 [14.40 ; 15.80], descriptif | 768 parties |

## tir-d2-bouquet

25 déc. 2026 · historique · commit `cea5852` · `labo.py comparer --variante gardiens_vague1=true tambour_appel=true cheffe_chantier_entame=true --robuste --precision 0.10 --max-paires 1536 --budget-s 7200 --question Dossier 2 complet (Tambour d'appel) contre jeu actuel`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Dossier 2 complet (Tambour d'appel) contre jeu actuel — {"cheffe_chantier_entame": true, "gardiens_vague1": true, "tambour_appel": true} moins jeu par défaut (objectif CONSERVATION_PURE) | B4_EXPERT | -0.51 arbres [-0.69 ; -0.34], négligeable | 1536 paires |
| Dossier 2 complet (Tambour d'appel) contre jeu actuel — {"cheffe_chantier_entame": true, "gardiens_vague1": true, "tambour_appel": true} moins jeu par défaut | B4_EXPERT | -0.44 arbres [-0.65 ; -0.23], négligeable | 1536 paires |
| Dossier 2 complet (Tambour d'appel) contre jeu actuel — {"cheffe_chantier_entame": true, "gardiens_vague1": true, "tambour_appel": true} moins jeu par défaut (objectif TRIOMPHE_PRIORITAIRE) | B4_EXPERT | -0.65 arbres [-0.87 ; -0.43], négligeable | 1536 paires |
| Dossier 2 complet (Tambour d'appel) contre jeu actuel — {"cheffe_chantier_entame": true, "gardiens_vague1": true, "tambour_appel": true} moins jeu par défaut (objectif CONSERVATION_PURE) | B3_ATTENTIF | -1.17 arbres [-1.33 ; -1.00], établi | 1536 paires |
| Dossier 2 complet (Tambour d'appel) contre jeu actuel — {"cheffe_chantier_entame": true, "gardiens_vague1": true, "tambour_appel": true} moins jeu par défaut | B3_ATTENTIF | -1.11 arbres [-1.28 ; -0.94], établi | 1536 paires |
| Dossier 2 complet (Tambour d'appel) contre jeu actuel — {"cheffe_chantier_entame": true, "gardiens_vague1": true, "tambour_appel": true} moins jeu par défaut (objectif TRIOMPHE_PRIORITAIRE) | B3_ATTENTIF | -1.05 arbres [-1.24 ; -0.87], établi | 1536 paires |

## tir-d2-apport-b4

25 déc. 2026 · historique · commit `d831339` · `labo.py apport --fort B4_EXPERT --neutre B1_DEBUTANT --jeu gardiens_vague1=true tambour_appel=true cheffe_chantier_entame=true --blocs 192 --budget-s 3600 --question Apport des Peuples (B4/B1) sous Dossier 2`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Équipe toute B4_EXPERT moins équipe toute B1_DEBUTANT | B4_EXPERT, B1_DEBUTANT | +13.78 arbres [+12.65 ; +14.90], établi | 192 blocs |
| Apport du jeu des MAMMIFERES (siège tenu par B4_EXPERT au lieu de B1_DEBUTANT) | B4_EXPERT, B1_DEBUTANT | +1.58 arbres [+1.19 ; +1.97], établi | 144 blocs |
| Apport du jeu des REPTILES (siège tenu par B4_EXPERT au lieu de B1_DEBUTANT) | B4_EXPERT, B1_DEBUTANT | +4.27 arbres [+3.82 ; +4.72], établi | 145 blocs |
| Apport du jeu des OISEAUX (siège tenu par B4_EXPERT au lieu de B1_DEBUTANT) | B4_EXPERT, B1_DEBUTANT | +1.73 arbres [+1.34 ; +2.12], établi | 144 blocs |
| Apport du jeu des HUMAINS (siège tenu par B4_EXPERT au lieu de B1_DEBUTANT) | B4_EXPERT, B1_DEBUTANT | +5.90 arbres [+5.29 ; +6.50], établi | 144 blocs |
| Apport du jeu des ENTITES (siège tenu par B4_EXPERT au lieu de B1_DEBUTANT) | B4_EXPERT, B1_DEBUTANT | +2.97 arbres [+2.56 ; +3.38], établi | 144 blocs |
| Apport du jeu des INSECTES (siège tenu par B4_EXPERT au lieu de B1_DEBUTANT) | B4_EXPERT, B1_DEBUTANT | +1.91 arbres [+1.54 ; +2.28], établi | 143 blocs |

## tir-d2-apport-b3

25 déc. 2026 · historique · commit `01ade05` · `labo.py apport --fort B3_ATTENTIF --neutre B2_FAMILIAL --jeu gardiens_vague1=true tambour_appel=true cheffe_chantier_entame=true --blocs 384 --budget-s 1800 --question Apport des Peuples (B3/B2) sous Dossier 2`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Équipe toute B3_ATTENTIF moins équipe toute B2_FAMILIAL | B3_ATTENTIF, B2_FAMILIAL | +12.47 arbres [+11.79 ; +13.15], établi | 384 blocs |
| Apport du jeu des MAMMIFERES (siège tenu par B3_ATTENTIF au lieu de B2_FAMILIAL) | B3_ATTENTIF, B2_FAMILIAL | +2.03 arbres [+1.74 ; +2.33], établi | 290 blocs |
| Apport du jeu des REPTILES (siège tenu par B3_ATTENTIF au lieu de B2_FAMILIAL) | B3_ATTENTIF, B2_FAMILIAL | +3.33 arbres [+3.03 ; +3.62], établi | 288 blocs |
| Apport du jeu des OISEAUX (siège tenu par B3_ATTENTIF au lieu de B2_FAMILIAL) | B3_ATTENTIF, B2_FAMILIAL | +2.27 arbres [+2.00 ; +2.54], établi | 288 blocs |
| Apport du jeu des HUMAINS (siège tenu par B3_ATTENTIF au lieu de B2_FAMILIAL) | B3_ATTENTIF, B2_FAMILIAL | +3.30 arbres [+2.93 ; +3.67], établi | 288 blocs |
| Apport du jeu des ENTITES (siège tenu par B3_ATTENTIF au lieu de B2_FAMILIAL) | B3_ATTENTIF, B2_FAMILIAL | +2.77 arbres [+2.48 ; +3.07], établi | 288 blocs |
| Apport du jeu des INSECTES (siège tenu par B3_ATTENTIF au lieu de B2_FAMILIAL) | B3_ATTENTIF, B2_FAMILIAL | +2.93 arbres [+2.64 ; +3.22], établi | 286 blocs |

## tir-campagne-clairiere-d

25 déc. 2026 · historique · commit `fc7bbfe` · `labo.py pretir --taille full --etapes banc,examen,apport,epreuve --etiquette clairiere`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Score au banc commun | B0_UNIFORME | 17.97 arbres [17.35 ; 18.58], descriptif | 394 parties |
| Score au banc commun | B1_DEBUTANT | 20.34 arbres [19.69 ; 20.99], descriptif | 394 parties |
| Score au banc commun | B2_FAMILIAL | 21.97 arbres [21.25 ; 22.69], descriptif | 394 parties |
| Score au banc commun | B3_ATTENTIF | 35.77 arbres [34.85 ; 36.70], descriptif | 394 parties |
| Score au banc commun | B4_EXPERT | 35.76 arbres [34.74 ; 36.77], descriptif | 394 parties |
| Score au banc commun | B5_QUASI_OPTIMAL | 35.69 arbres [34.68 ; 36.71], descriptif | 394 parties |
| Pouvoir de la tuile #01 Le Caïman noir | B3_ATTENTIF | +0.06 arbres [-0.02 ; +0.15], négligeable | 384 paires |
| Pouvoir de la tuile #02 Le Jaguar | B3_ATTENTIF | +0.61 arbres [+0.19 ; +1.03], établi | 384 paires |
| Pouvoir de la tuile #03 L'Atèle | B3_ATTENTIF | -0.05 arbres [-0.12 ; +0.02], négligeable | 384 paires |
| Pouvoir de la tuile #04 La Harpie féroce | B3_ATTENTIF | +1.78 arbres [+1.34 ; +2.23], établi | 384 paires |
| Pouvoir de la tuile #05 Le Toucan toco | B3_ATTENTIF | +0.06 arbres [-0.01 ; +0.14], négligeable | 384 paires |
| Pouvoir de la tuile #06 L'Iguane vert | B3_ATTENTIF | +0.86 arbres [+0.48 ; +1.25], établi | 384 paires |
| Pouvoir de la tuile #07 Le Tapir | B3_ATTENTIF | -0.45 arbres [-0.74 ; -0.16], négligeable | 384 paires |
| Pouvoir de la tuile #08 Le Boto | B3_ATTENTIF | +0.68 arbres [+0.36 ; +1.01], établi | 384 paires |
| Pouvoir de la tuile #09 L'Anaconda vert | B3_ATTENTIF | +0.11 arbres [-0.17 ; +0.38], négligeable | 384 paires |
| Pouvoir de la tuile #10 La Matamata | B3_ATTENTIF | +0.01 arbres [-0.23 ; +0.24], négligeable | 384 paires |
| Pouvoir de la tuile #11 L'Ara rouge | B3_ATTENTIF | +0.04 arbres [-0.11 ; +0.19], négligeable | 384 paires |
| Pouvoir de la tuile #12 L'Ibijau | B3_ATTENTIF | -0.13 arbres [-0.34 ; +0.07], négligeable | 384 paires |
| Pouvoir de la tuile #13 Le Tamanoir | B3_ATTENTIF | +0.10 arbres [-0.02 ; +0.23], négligeable | 384 paires |
| Pouvoir de la tuile #14 Le Téju | B3_ATTENTIF | -0.07 arbres [-0.16 ; +0.02], négligeable | 384 paires |
| Pouvoir de la tuile #15 Le Colibri | B3_ATTENTIF | -0.18 arbres [-0.28 ; -0.09], négligeable | 384 paires |
| Pouvoir de la tuile #16 La Termitière-Cathédrale | B3_ATTENTIF | -1.14 arbres [-1.60 ; -0.68], établi | 384 paires |
| Pouvoir de la tuile #17 Le Bivouac des Légionnaires | B3_ATTENTIF | +1.28 arbres [+0.82 ; +1.74], établi | 384 paires |
| Pouvoir de la tuile #18 Le Guêpier des Hautes Cimes | B3_ATTENTIF | -0.31 arbres [-0.73 ; +0.11], négligeable | 384 paires |
| Pouvoir de la tuile #19 La Ruche des Mélipones | B3_ATTENTIF | -0.62 arbres [-1.03 ; -0.20], établi | 384 paires |
| Pouvoir de la tuile #20 Les Jardins des Coupe-Feuilles | B3_ATTENTIF | +0.72 arbres [+0.29 ; +1.15], établi | 384 paires |
| Pouvoir de la tuile #21 Le Rêve de la Guerrière | B3_ATTENTIF | +0.65 arbres [+0.06 ; +1.23], établi | 384 paires |
| Pouvoir de la tuile #22 Le Rêve de l'Activiste | B3_ATTENTIF | +1.51 arbres [+1.06 ; +1.95], établi | 384 paires |
| Pouvoir de la tuile #23 Le Rêve de la Cheffe | B3_ATTENTIF | +1.98 arbres [+1.55 ; +2.42], établi | 384 paires |
| Pouvoir de la tuile #24 Le Rêve du Chamane | B3_ATTENTIF | +0.16 arbres [-0.15 ; +0.46], négligeable | 384 paires |

… et 67 autres mesures, dans `fiches/tir-campagne-clairiere-d.jsonl`.

## tir-campagne-clairiere-b

25 déc. 2026 · historique · commit `e0b3bbe` · `labo.py pretir --taille full --etapes reglages,appariement --etiquette clairiere`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Que rapporte la convention d'appariement des bots ? — B3_SANS_APPARIEMENT moins B3_ATTENTIF | B3_ATTENTIF, B3_SANS_APPARIEMENT | -0.16 arbres [-0.37 ; +0.04], négligeable | 384 paires |
| Que rapporte la convention d'appariement des bots ? — B4_SANS_APPARIEMENT moins B4_EXPERT | B4_EXPERT, B4_SANS_APPARIEMENT | -2.85 arbres [-3.16 ; -2.55], établi | 1536 paires |
| Niveau difficile plutôt que normal — {"difficulty": "DIFFICILE"} moins {"difficulty": "NORMAL"} | B3_ATTENTIF | -4.42 arbres [-4.67 ; -4.16], établi | 1536 paires |
| Niveau difficile plutôt que normal — {"difficulty": "DIFFICILE"} moins {"difficulty": "NORMAL"} | B4_EXPERT | -5.75 arbres [-6.45 ; -5.04], établi | 384 paires |
| Sans l'Infiltration — {"forbid_infiltrer": true} moins jeu par défaut | B3_ATTENTIF | -1.89 arbres [-2.20 ; -1.58], établi | 1536 paires |
| Sans l'Infiltration — {"forbid_infiltrer": true} moins jeu par défaut | B4_EXPERT | -2.36 arbres [-3.12 ; -1.61], établi | 384 paires |
| Sur 100 arbres au départ : arbres debout, jeu de base | B3_ATTENTIF | 58.80 arbres sur 100 [57.70 ; 60.00], descriptif | 576 parties |
| Sur 100 arbres au départ : arbres repoussés au Décompte, jeu de base | B3_ATTENTIF | 8.50 arbres sur 100 [8.10 ; 8.90], descriptif | 576 parties |
| Sur 100 arbres au départ : arbres restés souches, jeu de base | B3_ATTENTIF | 1.50 arbres sur 100 [1.20 ; 1.70], descriptif | 576 parties |
| Sur 100 arbres au départ : arbres retirés par une Percée, jeu de base | B3_ATTENTIF | 15.10 arbres sur 100 [14.60 ; 15.70], descriptif | 576 parties |
| Sur 100 arbres au départ : arbres retirés par une Coupe rase, jeu de base | B3_ATTENTIF | 16.00 arbres sur 100 [15.20 ; 16.90], descriptif | 576 parties |
| Sur 100 arbres au départ : bois retiré par la Coupe rase au cœur, jeu de base | B3_ATTENTIF | 13.20 arbres sur 100 [12.40 ; 13.90], descriptif | 576 parties |
| Sur 100 arbres au départ : arbres debout, avec {"forbid_infiltrer": true} | B3_ATTENTIF | 54.30 arbres sur 100 [53.20 ; 55.50], descriptif | 576 parties |
| Sur 100 arbres au départ : arbres repoussés au Décompte, avec {"forbid_infiltrer": true} | B3_ATTENTIF | 8.70 arbres sur 100 [8.30 ; 9.10], descriptif | 576 parties |
| Sur 100 arbres au départ : arbres restés souches, avec {"forbid_infiltrer": true} | B3_ATTENTIF | 1.40 arbres sur 100 [1.20 ; 1.70], descriptif | 576 parties |
| Sur 100 arbres au départ : arbres retirés par une Percée, avec {"forbid_infiltrer": true} | B3_ATTENTIF | 17.10 arbres sur 100 [16.50 ; 17.70], descriptif | 576 parties |
| Sur 100 arbres au départ : arbres retirés par une Coupe rase, avec {"forbid_infiltrer": true} | B3_ATTENTIF | 18.40 arbres sur 100 [17.60 ; 19.30], descriptif | 576 parties |
| Sur 100 arbres au départ : bois retiré par la Coupe rase au cœur, avec {"forbid_infiltrer": true} | B3_ATTENTIF | 15.20 arbres sur 100 [14.40 ; 15.90], descriptif | 576 parties |
| Machines indifférenciées — {"undifferentiated_machines_probe": true} moins jeu par défaut | B3_ATTENTIF | +1.35 arbres [+1.11 ; +1.58], établi | 768 paires |
| Machines indifférenciées — {"undifferentiated_machines_probe": true} moins jeu par défaut | B4_EXPERT | +0.95 arbres [+0.41 ; +1.48], établi | 384 paires |
| Sur 100 arbres au départ : arbres debout, jeu de base | B3_ATTENTIF | 58.80 arbres sur 100 [57.70 ; 60.00], descriptif | 576 parties |
| Sur 100 arbres au départ : arbres repoussés au Décompte, jeu de base | B3_ATTENTIF | 8.50 arbres sur 100 [8.10 ; 8.90], descriptif | 576 parties |
| Sur 100 arbres au départ : arbres restés souches, jeu de base | B3_ATTENTIF | 1.50 arbres sur 100 [1.20 ; 1.70], descriptif | 576 parties |
| Sur 100 arbres au départ : arbres retirés par une Percée, jeu de base | B3_ATTENTIF | 15.10 arbres sur 100 [14.60 ; 15.70], descriptif | 576 parties |
| Sur 100 arbres au départ : arbres retirés par une Coupe rase, jeu de base | B3_ATTENTIF | 16.00 arbres sur 100 [15.20 ; 16.90], descriptif | 576 parties |
| Sur 100 arbres au départ : bois retiré par la Coupe rase au cœur, jeu de base | B3_ATTENTIF | 13.20 arbres sur 100 [12.40 ; 13.90], descriptif | 576 parties |
| Sur 100 arbres au départ : arbres debout, avec {"undifferentiated_machines_probe": true} | B3_ATTENTIF | 57.60 arbres sur 100 [56.50 ; 58.80], descriptif | 576 parties |
| Sur 100 arbres au départ : arbres repoussés au Décompte, avec {"undifferentiated_machines_probe": true} | B3_ATTENTIF | 12.70 arbres sur 100 [12.20 ; 13.10], descriptif | 576 parties |
| Sur 100 arbres au départ : arbres restés souches, avec {"undifferentiated_machines_probe": true} | B3_ATTENTIF | 6.10 arbres sur 100 [5.60 ; 6.60], descriptif | 576 parties |
| Sur 100 arbres au départ : arbres retirés par une Percée, avec {"undifferentiated_machines_probe": true} | B3_ATTENTIF | 7.90 arbres sur 100 [7.50 ; 8.30], descriptif | 576 parties |

… et 240 autres mesures, dans `fiches/tir-campagne-clairiere-b.jsonl`.

## tir-tambour-b3-apres-corrections

24 déc. 2026 · historique · commit `b34dc20` · `labo.py usages --usages tambour --bot B3_ATTENTIF --blocs 384 --budget-s 3000`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Perte de la table privée d'un usage : sans le Tambour | B3_ATTENTIF | +4.73 arbres [+4.20 ; +5.27], établi | 384 blocs |
| Perte de la table privée d'un usage : sans le Tambour, sur les seules tables où siègent les HUMAINS | B3_ATTENTIF | +6.31 arbres [+5.71 ; +6.92], établi | 384 blocs |

## tir-pre-tir-complet-d

24 déc. 2026 · historique · commit `0692692` · `labo.py pretir --taille full --etapes banc,examen,apport,epreuve --etiquette labo-mesure`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Score au banc commun | B0_UNIFORME | 17.95 arbres [17.34 ; 18.57], descriptif | 394 parties |
| Score au banc commun | B1_DEBUTANT | 20.34 arbres [19.69 ; 20.99], descriptif | 394 parties |
| Score au banc commun | B2_FAMILIAL | 21.97 arbres [21.25 ; 22.69], descriptif | 394 parties |
| Score au banc commun | B3_ATTENTIF | 35.37 arbres [34.46 ; 36.28], descriptif | 394 parties |
| Score au banc commun | B4_EXPERT | 35.71 arbres [34.72 ; 36.71], descriptif | 394 parties |
| Score au banc commun | B5_QUASI_OPTIMAL | 34.64 arbres [33.67 ; 35.61], descriptif | 394 parties |
| Pouvoir de la tuile #01 Le Caïman noir | B3_ATTENTIF | +0.06 arbres [-0.03 ; +0.15], négligeable | 384 paires |
| Pouvoir de la tuile #02 Le Jaguar | B3_ATTENTIF | +0.62 arbres [+0.21 ; +1.03], établi | 384 paires |
| Pouvoir de la tuile #03 L'Atèle | B3_ATTENTIF | -0.04 arbres [-0.10 ; +0.03], négligeable | 384 paires |
| Pouvoir de la tuile #04 La Harpie féroce | B3_ATTENTIF | +2.08 arbres [+1.64 ; +2.52], établi | 384 paires |
| Pouvoir de la tuile #05 Le Toucan toco | B3_ATTENTIF | +0.07 arbres [-0.01 ; +0.15], négligeable | 384 paires |
| Pouvoir de la tuile #06 L'Iguane vert | B3_ATTENTIF | +1.00 arbres [+0.62 ; +1.38], établi | 384 paires |
| Pouvoir de la tuile #07 Le Tapir | B3_ATTENTIF | -0.44 arbres [-0.75 ; -0.14], négligeable | 384 paires |
| Pouvoir de la tuile #08 Le Boto | B3_ATTENTIF | +0.61 arbres [+0.28 ; +0.93], négligeable | 384 paires |
| Pouvoir de la tuile #09 L'Anaconda vert | B3_ATTENTIF | +0.04 arbres [-0.24 ; +0.31], négligeable | 384 paires |
| Pouvoir de la tuile #10 La Matamata | B3_ATTENTIF | -0.01 arbres [-0.22 ; +0.21], négligeable | 384 paires |
| Pouvoir de la tuile #11 L'Ara rouge | B3_ATTENTIF | +0.02 arbres [-0.15 ; +0.19], négligeable | 384 paires |
| Pouvoir de la tuile #12 L'Ibijau | B3_ATTENTIF | -0.03 arbres [-0.23 ; +0.17], négligeable | 384 paires |
| Pouvoir de la tuile #13 Le Tamanoir | B3_ATTENTIF | +0.14 arbres [+0.01 ; +0.27], négligeable | 384 paires |
| Pouvoir de la tuile #14 Le Téju | B3_ATTENTIF | -0.01 arbres [-0.11 ; +0.10], négligeable | 384 paires |
| Pouvoir de la tuile #15 Le Colibri | B3_ATTENTIF | -0.20 arbres [-0.30 ; -0.09], négligeable | 384 paires |
| Pouvoir de la tuile #16 La Termitière-Cathédrale | B3_ATTENTIF | -1.23 arbres [-1.73 ; -0.73], établi | 384 paires |
| Pouvoir de la tuile #17 Le Bivouac des Légionnaires | B3_ATTENTIF | +1.11 arbres [+0.68 ; +1.55], établi | 384 paires |
| Pouvoir de la tuile #18 Le Guêpier des Hautes Cimes | B3_ATTENTIF | -0.38 arbres [-0.79 ; +0.04], négligeable | 384 paires |
| Pouvoir de la tuile #19 La Ruche des Mélipones | B3_ATTENTIF | -0.54 arbres [-0.93 ; -0.15], négligeable | 384 paires |
| Pouvoir de la tuile #20 Les Jardins des Coupe-Feuilles | B3_ATTENTIF | +0.41 arbres [-0.02 ; +0.84], négligeable | 384 paires |
| Pouvoir de la tuile #21 Le Rêve de la Guerrière | B3_ATTENTIF | +0.77 arbres [+0.20 ; +1.34], établi | 384 paires |
| Pouvoir de la tuile #22 Le Rêve de l'Activiste | B3_ATTENTIF | +1.32 arbres [+0.86 ; +1.77], établi | 384 paires |
| Pouvoir de la tuile #23 Le Rêve de la Cheffe | B3_ATTENTIF | +1.84 arbres [+1.40 ; +2.28], établi | 384 paires |
| Pouvoir de la tuile #24 Le Rêve du Chamane | B3_ATTENTIF | +0.02 arbres [-0.27 ; +0.32], négligeable | 384 paires |

… et 67 autres mesures, dans `fiches/tir-pre-tir-complet-d.jsonl`.

## tir-pre-tir-complet-c

24 déc. 2026 · historique · commit `6848215` · `labo.py pretir --taille full --etapes synergies,usages --etiquette labo-mesure`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Interaction #22 Le Rêve de l'Activiste × #23 Le Rêve de la Cheffe : les deux pouvoirs ensemble, moins chacun seul | B3_ATTENTIF | -2.15 arbres [-2.91 ; -1.39], établi | 192 blocs |
| Interaction #06 L'Iguane vert × #17 Le Bivouac des Légionnaires : les deux pouvoirs ensemble, moins chacun seul | B3_ATTENTIF | -1.05 arbres [-1.69 ; -0.41], établi | 192 blocs |
| Interaction #14 Le Téju × #17 Le Bivouac des Légionnaires : les deux pouvoirs ensemble, moins chacun seul | B3_ATTENTIF | +0.17 arbres [-0.15 ; +0.48], négligeable | 192 blocs |
| Interaction #04 La Harpie féroce × #06 L'Iguane vert : les deux pouvoirs ensemble, moins chacun seul | B3_ATTENTIF | -1.21 arbres [-1.91 ; -0.51], établi | 192 blocs |
| Interaction #06 L'Iguane vert × #16 La Termitière-Cathédrale : les deux pouvoirs ensemble, moins chacun seul | B3_ATTENTIF | -1.06 arbres [-1.81 ; -0.30], établi | 192 blocs |
| Interaction #08 Le Boto × #12 L'Ibijau : les deux pouvoirs ensemble, moins chacun seul | B3_ATTENTIF | +0.44 arbres [-0.07 ; +0.94], négligeable | 192 blocs |
| Interaction #09 L'Anaconda vert × #22 Le Rêve de l'Activiste : les deux pouvoirs ensemble, moins chacun seul | B3_ATTENTIF | -0.34 arbres [-0.91 ; +0.22], négligeable | 192 blocs |
| Interaction #07 Le Tapir × #08 Le Boto : les deux pouvoirs ensemble, moins chacun seul | B3_ATTENTIF | -0.29 arbres [-0.88 ; +0.30], négligeable | 192 blocs |
| Interaction #10 La Matamata × #22 Le Rêve de l'Activiste : les deux pouvoirs ensemble, moins chacun seul | B3_ATTENTIF | +0.04 arbres [-0.35 ; +0.43], négligeable | 192 blocs |
| Interaction #14 Le Téju × #16 La Termitière-Cathédrale : les deux pouvoirs ensemble, moins chacun seul | B3_ATTENTIF | +0.29 arbres [+0.05 ; +0.52], établi | 192 blocs |
| Interaction #08 Le Boto × #15 Le Colibri : les deux pouvoirs ensemble, moins chacun seul | B3_ATTENTIF | +0.14 arbres [-0.14 ; +0.42], négligeable | 192 blocs |
| Interaction #16 La Termitière-Cathédrale × #17 Le Bivouac des Légionnaires : les deux pouvoirs ensemble, moins chacun seul | B3_ATTENTIF | -0.93 arbres [-1.70 ; -0.15], établi | 192 blocs |
| Tous les pouvoirs d'une table : valeur de tous les pouvoirs | B3_ATTENTIF | +6.95 arbres [+6.67 ; +7.23], établi | 1728 blocs |
| Tous les pouvoirs d'une table : somme des valeurs de chacun | B3_ATTENTIF | +2.52 arbres [+1.83 ; +3.22], établi | 1728 blocs |
| Tous les pouvoirs d'une table : somme moins ensemble | B3_ATTENTIF | -4.42 arbres [-5.04 ; -3.81], établi | 1728 blocs |
| Interaction #16 La Termitière-Cathédrale × #26 L'Esprit aux Pas Inversés : les deux pouvoirs ensemble, moins chacun seul | B4_EXPERT | -0.03 arbres [-1.08 ; +1.01], non établi | 96 blocs |
| Interaction #07 Le Tapir × #28 Le Siffleur des Brumes : les deux pouvoirs ensemble, moins chacun seul | B4_EXPERT | +0.51 arbres [-0.18 ; +1.20], non établi | 96 blocs |
| Interaction #06 L'Iguane vert × #11 L'Ara rouge : les deux pouvoirs ensemble, moins chacun seul | B4_EXPERT | +0.04 arbres [-0.27 ; +0.36], négligeable | 96 blocs |
| Interaction #02 Le Jaguar × #10 La Matamata : les deux pouvoirs ensemble, moins chacun seul | B4_EXPERT | +0.10 arbres [-0.19 ; +0.40], négligeable | 96 blocs |
| Interaction #12 L'Ibijau × #15 Le Colibri : les deux pouvoirs ensemble, moins chacun seul | B4_EXPERT | +0.03 arbres [-0.14 ; +0.21], négligeable | 96 blocs |
| Interaction #21 Le Rêve de la Guerrière × #26 L'Esprit aux Pas Inversés : les deux pouvoirs ensemble, moins chacun seul | B4_EXPERT | +0.24 arbres [-0.80 ; +1.28], non établi | 96 blocs |
| Tous les pouvoirs d'une table : valeur de tous les pouvoirs | B4_EXPERT | +1.82 arbres [+1.31 ; +2.33], établi | 576 blocs |
| Tous les pouvoirs d'une table : somme des valeurs de chacun | B4_EXPERT | +2.30 arbres [+0.69 ; +3.90], établi | 576 blocs |
| Tous les pouvoirs d'une table : somme moins ensemble | B4_EXPERT | +0.48 arbres [-0.91 ; +1.86], non établi | 576 blocs |
| Perte de la table privée d'un usage : aucun chantier : plus rien ne se construit | B3_ATTENTIF | +11.55 arbres [+10.91 ; +12.20], établi | 384 blocs |
| Perte de la table privée d'un usage : aucun Gardien construit | B3_ATTENTIF | +0.09 arbres [-0.39 ; +0.57], non établi | 384 blocs |
| Perte de la table privée d'un usage : aucun Rêve construit | B3_ATTENTIF | +4.89 arbres [+4.35 ; +5.43], établi | 384 blocs |
| Perte de la table privée d'un usage : aucun Nid construit | B3_ATTENTIF | +0.84 arbres [+0.40 ; +1.28], établi | 384 blocs |
| Perte de la table privée d'un usage : on ne construit que des Gardiens | B3_ATTENTIF | +5.79 arbres [+5.16 ; +6.42], établi | 384 blocs |
| Perte de la table privée d'un usage : on ne construit que des Rêves | B3_ATTENTIF | +0.45 arbres [-0.21 ; +1.12], non établi | 384 blocs |

… et 36 autres mesures, dans `fiches/tir-pre-tir-complet-c.jsonl`.

## tir-pre-tir-complet-b

24 déc. 2026 · historique · commit `f3a3699` · `labo.py pretir --taille full --etapes reglages,appariement --etiquette labo-mesure`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Que rapporte la convention d'appariement des bots ? — B3_SANS_APPARIEMENT moins B3_ATTENTIF | B3_ATTENTIF, B3_SANS_APPARIEMENT | +0.01 arbres [-0.23 ; +0.24], négligeable | 192 paires |
| Que rapporte la convention d'appariement des bots ? — B4_SANS_APPARIEMENT moins B4_EXPERT | B4_EXPERT, B4_SANS_APPARIEMENT | -2.46 arbres [-2.75 ; -2.17], établi | 1536 paires |
| Niveau difficile plutôt que normal — {"difficulty": "DIFFICILE"} moins {"difficulty": "NORMAL"} | B3_ATTENTIF | -4.41 arbres [-4.66 ; -4.15], établi | 1536 paires |
| Niveau difficile plutôt que normal — {"difficulty": "DIFFICILE"} moins {"difficulty": "NORMAL"} | B4_EXPERT | -4.91 arbres [-5.57 ; -4.26], établi | 384 paires |
| Sans l'Infiltration — {"forbid_infiltrer": true} moins jeu par défaut | B3_ATTENTIF | -1.86 arbres [-2.16 ; -1.57], établi | 1536 paires |
| Sans l'Infiltration — {"forbid_infiltrer": true} moins jeu par défaut | B4_EXPERT | -2.82 arbres [-3.53 ; -2.11], établi | 384 paires |
| Sur 100 arbres au départ : arbres debout, jeu de base | B3_ATTENTIF | 58.80 arbres sur 100 [57.70 ; 59.90], descriptif | 576 parties |
| Sur 100 arbres au départ : arbres repoussés au Décompte, jeu de base | B3_ATTENTIF | 8.10 arbres sur 100 [7.80 ; 8.50], descriptif | 576 parties |
| Sur 100 arbres au départ : arbres restés souches, jeu de base | B3_ATTENTIF | 1.70 arbres sur 100 [1.40 ; 1.90], descriptif | 576 parties |
| Sur 100 arbres au départ : arbres retirés par une Percée, jeu de base | B3_ATTENTIF | 15.30 arbres sur 100 [14.80 ; 15.90], descriptif | 576 parties |
| Sur 100 arbres au départ : arbres retirés par une Coupe rase, jeu de base | B3_ATTENTIF | 16.10 arbres sur 100 [15.30 ; 16.90], descriptif | 576 parties |
| Sur 100 arbres au départ : bois retiré par la Coupe rase au cœur, jeu de base | B3_ATTENTIF | 13.10 arbres sur 100 [12.40 ; 13.80], descriptif | 576 parties |
| Sur 100 arbres au départ : arbres debout, avec {"forbid_infiltrer": true} | B3_ATTENTIF | 54.00 arbres sur 100 [52.90 ; 55.20], descriptif | 576 parties |
| Sur 100 arbres au départ : arbres repoussés au Décompte, avec {"forbid_infiltrer": true} | B3_ATTENTIF | 8.40 arbres sur 100 [8.00 ; 8.80], descriptif | 576 parties |
| Sur 100 arbres au départ : arbres restés souches, avec {"forbid_infiltrer": true} | B3_ATTENTIF | 1.60 arbres sur 100 [1.30 ; 1.90], descriptif | 576 parties |
| Sur 100 arbres au départ : arbres retirés par une Percée, avec {"forbid_infiltrer": true} | B3_ATTENTIF | 17.30 arbres sur 100 [16.80 ; 17.90], descriptif | 576 parties |
| Sur 100 arbres au départ : arbres retirés par une Coupe rase, avec {"forbid_infiltrer": true} | B3_ATTENTIF | 18.60 arbres sur 100 [17.70 ; 19.50], descriptif | 576 parties |
| Sur 100 arbres au départ : bois retiré par la Coupe rase au cœur, avec {"forbid_infiltrer": true} | B3_ATTENTIF | 15.30 arbres sur 100 [14.50 ; 16.10], descriptif | 576 parties |
| Machines indifférenciées — {"undifferentiated_machines_probe": true} moins jeu par défaut | B3_ATTENTIF | +1.10 arbres [+0.88 ; +1.33], établi | 768 paires |
| Machines indifférenciées — {"undifferentiated_machines_probe": true} moins jeu par défaut | B4_EXPERT | +0.92 arbres [+0.40 ; +1.44], établi | 384 paires |
| Sur 100 arbres au départ : arbres debout, jeu de base | B3_ATTENTIF | 58.80 arbres sur 100 [57.70 ; 59.90], descriptif | 576 parties |
| Sur 100 arbres au départ : arbres repoussés au Décompte, jeu de base | B3_ATTENTIF | 8.10 arbres sur 100 [7.80 ; 8.50], descriptif | 576 parties |
| Sur 100 arbres au départ : arbres restés souches, jeu de base | B3_ATTENTIF | 1.70 arbres sur 100 [1.40 ; 1.90], descriptif | 576 parties |
| Sur 100 arbres au départ : arbres retirés par une Percée, jeu de base | B3_ATTENTIF | 15.30 arbres sur 100 [14.80 ; 15.90], descriptif | 576 parties |
| Sur 100 arbres au départ : arbres retirés par une Coupe rase, jeu de base | B3_ATTENTIF | 16.10 arbres sur 100 [15.30 ; 16.90], descriptif | 576 parties |
| Sur 100 arbres au départ : bois retiré par la Coupe rase au cœur, jeu de base | B3_ATTENTIF | 13.10 arbres sur 100 [12.40 ; 13.80], descriptif | 576 parties |
| Sur 100 arbres au départ : arbres debout, avec {"undifferentiated_machines_probe": true} | B3_ATTENTIF | 57.40 arbres sur 100 [56.30 ; 58.50], descriptif | 576 parties |
| Sur 100 arbres au départ : arbres repoussés au Décompte, avec {"undifferentiated_machines_probe": true} | B3_ATTENTIF | 12.00 arbres sur 100 [11.60 ; 12.50], descriptif | 576 parties |
| Sur 100 arbres au départ : arbres restés souches, avec {"undifferentiated_machines_probe": true} | B3_ATTENTIF | 6.70 arbres sur 100 [6.20 ; 7.30], descriptif | 576 parties |
| Sur 100 arbres au départ : arbres retirés par une Percée, avec {"undifferentiated_machines_probe": true} | B3_ATTENTIF | 7.90 arbres sur 100 [7.50 ; 8.30], descriptif | 576 parties |

… et 240 autres mesures, dans `fiches/tir-pre-tir-complet-b.jsonl`.

## tir-pre-tir-complet-a

24 déc. 2026 · historique · commit `62c1feb` · `labo.py pretir --taille full --etapes campagne,chance,enjeux,causes --etiquette labo-mesure`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Pouvoir de la tuile #01 Le Caïman noir : texte normal moins support neutre, score au Tour 7 | B3_ATTENTIF | -0.02 points de forêt [-0.11 ; +0.08], non établi | 512 paires |
| Pouvoir de la tuile #01 Le Caïman noir : texte normal moins support neutre, score au Tour 7 | B4_EXPERT | +0.28 points de forêt [-1.18 ; +1.73], non établi | 128 paires |
| Pouvoir de la tuile #02 Le Jaguar : texte normal moins support neutre, score au Tour 7 | B3_ATTENTIF | +2.39 points de forêt [+1.60 ; +3.18], établi | 512 paires |
| Pouvoir de la tuile #02 Le Jaguar : texte normal moins support neutre, score au Tour 7 | B4_EXPERT | -0.44 points de forêt [-2.05 ; +1.18], non établi | 128 paires |
| Pouvoir de la tuile #03 L'Atèle : texte normal moins support neutre, score au Tour 7 | B3_ATTENTIF | +0.05 points de forêt [-0.08 ; +0.18], non établi | 512 paires |
| Pouvoir de la tuile #03 L'Atèle : texte normal moins support neutre, score au Tour 7 | B4_EXPERT | -0.46 points de forêt [-1.67 ; +0.74], non établi | 128 paires |
| Pouvoir de la tuile #04 La Harpie féroce : texte normal moins support neutre, score au Tour 7 | B3_ATTENTIF | +3.54 points de forêt [+0.99 ; +6.09], établi | 512 paires |
| Pouvoir de la tuile #04 La Harpie féroce : texte normal moins support neutre, score au Tour 7 | B4_EXPERT | +0.51 points de forêt [-0.86 ; +1.89], non établi | 128 paires |
| Pouvoir de la tuile #05 Le Toucan toco : texte normal moins support neutre, score au Tour 7 | B3_ATTENTIF | +0.13 points de forêt [-0.07 ; +0.34], non établi | 512 paires |
| Pouvoir de la tuile #05 Le Toucan toco : texte normal moins support neutre, score au Tour 7 | B4_EXPERT | -0.10 points de forêt [-0.84 ; +0.63], non établi | 128 paires |
| Pouvoir de la tuile #06 L'Iguane vert : texte normal moins support neutre, score au Tour 7 | B3_ATTENTIF | +3.26 points de forêt [+2.07 ; +4.45], établi | 512 paires |
| Pouvoir de la tuile #06 L'Iguane vert : texte normal moins support neutre, score au Tour 7 | B4_EXPERT | +1.90 points de forêt [-0.73 ; +4.53], non établi | 128 paires |
| Pouvoir de la tuile #07 Le Tapir : texte normal moins support neutre, score au Tour 7 | B3_ATTENTIF | -1.40 points de forêt [-2.66 ; -0.15], établi | 512 paires |
| Pouvoir de la tuile #07 Le Tapir : texte normal moins support neutre, score au Tour 7 | B4_EXPERT | -0.23 points de forêt [-0.83 ; +0.37], non établi | 128 paires |
| Pouvoir de la tuile #08 Le Boto : texte normal moins support neutre, score au Tour 7 | B3_ATTENTIF | +1.25 points de forêt [+0.63 ; +1.87], établi | 512 paires |
| Pouvoir de la tuile #08 Le Boto : texte normal moins support neutre, score au Tour 7 | B4_EXPERT | -0.58 points de forêt [-1.38 ; +0.22], non établi | 128 paires |
| Pouvoir de la tuile #09 L'Anaconda vert : texte normal moins support neutre, score au Tour 7 | B3_ATTENTIF | +0.21 points de forêt [-1.03 ; +1.46], non établi | 512 paires |
| Pouvoir de la tuile #09 L'Anaconda vert : texte normal moins support neutre, score au Tour 7 | B4_EXPERT | -0.01 points de forêt [-0.65 ; +0.63], non établi | 128 paires |
| Pouvoir de la tuile #10 La Matamata : texte normal moins support neutre, score au Tour 7 | B3_ATTENTIF | -0.01 points de forêt [-2.04 ; +2.02], non établi | 512 paires |
| Pouvoir de la tuile #10 La Matamata : texte normal moins support neutre, score au Tour 7 | B4_EXPERT | +0.44 points de forêt [-0.37 ; +1.25], non établi | 128 paires |
| Pouvoir de la tuile #11 L'Ara rouge : texte normal moins support neutre, score au Tour 7 | B3_ATTENTIF | +0.63 points de forêt [-0.68 ; +1.94], non établi | 512 paires |
| Pouvoir de la tuile #11 L'Ara rouge : texte normal moins support neutre, score au Tour 7 | B4_EXPERT | +0.89 points de forêt [-2.40 ; +4.18], non établi | 128 paires |
| Pouvoir de la tuile #12 L'Ibijau : texte normal moins support neutre, score au Tour 7 | B3_ATTENTIF | -0.26 points de forêt [-1.65 ; +1.13], non établi | 512 paires |
| Pouvoir de la tuile #12 L'Ibijau : texte normal moins support neutre, score au Tour 7 | B4_EXPERT | -0.62 points de forêt [-2.02 ; +0.78], non établi | 128 paires |
| Pouvoir de la tuile #13 Le Tamanoir : texte normal moins support neutre, score au Tour 7 | B3_ATTENTIF | -0.22 points de forêt [-0.47 ; +0.03], non établi | 512 paires |
| Pouvoir de la tuile #13 Le Tamanoir : texte normal moins support neutre, score au Tour 7 | B4_EXPERT | +0.39 points de forêt [-0.77 ; +1.56], non établi | 128 paires |
| Pouvoir de la tuile #14 Le Téju : texte normal moins support neutre, score au Tour 7 | B3_ATTENTIF | -0.19 points de forêt [-0.51 ; +0.13], non établi | 512 paires |
| Pouvoir de la tuile #14 Le Téju : texte normal moins support neutre, score au Tour 7 | B4_EXPERT | +0.16 points de forêt [-0.29 ; +0.61], non établi | 128 paires |
| Pouvoir de la tuile #15 Le Colibri : texte normal moins support neutre, score au Tour 7 | B3_ATTENTIF | -0.37 points de forêt [-0.94 ; +0.20], non établi | 512 paires |
| Pouvoir de la tuile #15 Le Colibri : texte normal moins support neutre, score au Tour 7 | B4_EXPERT | -0.53 points de forêt [-1.07 ; +0.02], non établi | 128 paires |

… et 136 autres mesures, dans `fiches/tir-pre-tir-complet-a.jsonl`.

## tir-essai-registre

24 déc. 2026 · historique · commit `477031a` · `labo.py banc --taille essai --etiquette essai-registre`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Score au banc commun | B0_UNIFORME | 17.21 arbres [14.03 ; 20.39], descriptif | 24 parties |
| Score au banc commun | B1_DEBUTANT | 18.25 arbres [15.65 ; 20.85], descriptif | 24 parties |
| Score au banc commun | B2_FAMILIAL | 21.29 arbres [17.80 ; 24.79], descriptif | 24 parties |
| Score au banc commun | B3_ATTENTIF | 33.38 arbres [29.34 ; 37.41], descriptif | 24 parties |
| Score au banc commun | B4_EXPERT | 33.42 arbres [28.42 ; 38.42], descriptif | 24 parties |
| Score au banc commun | B5_QUASI_OPTIMAL | 33.17 arbres [28.67 ; 37.67], descriptif | 24 parties |

## tir-clairiere3-termitiere-sans-appariement

24 déc. 2026 · historique · commit `332f245` · `labo.py comparer --question Clairière aux Racines, sans convention d'appariement : la nouvelle Termitière contre l'ancienne --reference clairiere=true --variante clairiere=true termitiere_clairiere=true --avec-tuiles 16 --bots B4_SANS_APPARIEMENT,B3_SANS_APPARIEMENT --precision 0.05 --max-paires 1536 --budget-s 7200`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Clairière aux Racines, sans convention d'appariement : la nouvelle Termitière contre l'ancienne — {"clairiere": true, "termitiere_clairiere": true} moins {"clairiere": true} (tables avec #16 La Termitière-Cathédrale) | B4_SANS_APPARIEMENT | +0.03 arbres [-0.02 ; +0.08], négligeable | 768 paires |
| Clairière aux Racines, sans convention d'appariement : la nouvelle Termitière contre l'ancienne — {"clairiere": true, "termitiere_clairiere": true} moins {"clairiere": true} (tables avec #16 La Termitière-Cathédrale) | B3_SANS_APPARIEMENT | +0.11 arbres [-0.02 ; +0.25], négligeable | 1536 paires |

## tir-clairiere3-temoin-trois-cases

24 déc. 2026 · historique · commit `38f79d4` · `labo.py comparer --question Clairière aux Racines, témoin : ouverture à partir de trois cases sombres, contre ouverture dès le Tour 1 --reference clairiere=true --variante clairiere=true clairiere_cases_sombres_min=3 --robuste --precision 0.05 --max-paires 1536 --budget-s 7200`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Clairière aux Racines, témoin : ouverture à partir de trois cases sombres, contre ouverture dès le Tour 1 — {"clairiere": true, "clairiere_cases_sombres_min": 3} moins {"clairiere": true} (objectif CONSERVATION_PURE) | B4_EXPERT | -0.36 arbres [-0.45 ; -0.26], négligeable | 1536 paires |
| Clairière aux Racines, témoin : ouverture à partir de trois cases sombres, contre ouverture dès le Tour 1 — {"clairiere": true, "clairiere_cases_sombres_min": 3} moins {"clairiere": true} | B4_EXPERT | -0.97 arbres [-1.14 ; -0.80], établi | 1536 paires |
| Clairière aux Racines, témoin : ouverture à partir de trois cases sombres, contre ouverture dès le Tour 1 — {"clairiere": true, "clairiere_cases_sombres_min": 3} moins {"clairiere": true} (objectif TRIOMPHE_PRIORITAIRE) | B4_EXPERT | -1.41 arbres [-1.61 ; -1.22], établi | 1536 paires |
| Clairière aux Racines, témoin : ouverture à partir de trois cases sombres, contre ouverture dès le Tour 1 — {"clairiere": true, "clairiere_cases_sombres_min": 3} moins {"clairiere": true} (objectif CONSERVATION_PURE) | B3_ATTENTIF | -0.41 arbres [-0.51 ; -0.31], négligeable | 1536 paires |
| Clairière aux Racines, témoin : ouverture à partir de trois cases sombres, contre ouverture dès le Tour 1 — {"clairiere": true, "clairiere_cases_sombres_min": 3} moins {"clairiere": true} | B3_ATTENTIF | -0.34 arbres [-0.44 ; -0.25], négligeable | 1536 paires |
| Clairière aux Racines, témoin : ouverture à partir de trois cases sombres, contre ouverture dès le Tour 1 — {"clairiere": true, "clairiere_cases_sombres_min": 3} moins {"clairiere": true} (objectif TRIOMPHE_PRIORITAIRE) | B3_ATTENTIF | -0.49 arbres [-0.59 ; -0.38], négligeable | 1536 paires |

## tir-clairiere3-temoin-marge-veilleurs

24 déc. 2026 · historique · commit `c756594` · `labo.py comparer --question Clairière aux Racines, témoin : marge de l'Éveil comptée en pions Veilleurs, contre Gardiens et Nids Enracinés --reference clairiere=true --variante clairiere=true eveil_marge_veilleurs=true --robuste --precision 0.002 --max-paires 1536 --budget-s 7200`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Clairière aux Racines, témoin : marge de l'Éveil comptée en pions Veilleurs, contre Gardiens et Nids Enracinés — {"clairiere": true, "eveil_marge_veilleurs": true} moins {"clairiere": true} (objectif CONSERVATION_PURE) | B4_EXPERT | +0.00 arbres [-0.00 ; +0.00], négligeable | 1536 paires |
| Clairière aux Racines, témoin : marge de l'Éveil comptée en pions Veilleurs, contre Gardiens et Nids Enracinés — {"clairiere": true, "eveil_marge_veilleurs": true} moins {"clairiere": true} | B4_EXPERT | -0.00 arbres [-0.03 ; +0.02], négligeable | 1536 paires |
| Clairière aux Racines, témoin : marge de l'Éveil comptée en pions Veilleurs, contre Gardiens et Nids Enracinés — {"clairiere": true, "eveil_marge_veilleurs": true} moins {"clairiere": true} (objectif TRIOMPHE_PRIORITAIRE) | B4_EXPERT | +0.02 arbres [-0.00 ; +0.05], négligeable | 1536 paires |
| Clairière aux Racines, témoin : marge de l'Éveil comptée en pions Veilleurs, contre Gardiens et Nids Enracinés — {"clairiere": true, "eveil_marge_veilleurs": true} moins {"clairiere": true} (objectif CONSERVATION_PURE) | B3_ATTENTIF | +0.00 arbres [+0.00 ; +0.00], identique | 96 paires |
| Clairière aux Racines, témoin : marge de l'Éveil comptée en pions Veilleurs, contre Gardiens et Nids Enracinés — {"clairiere": true, "eveil_marge_veilleurs": true} moins {"clairiere": true} | B3_ATTENTIF | +0.00 arbres [+0.00 ; +0.00], identique | 96 paires |
| Clairière aux Racines, témoin : marge de l'Éveil comptée en pions Veilleurs, contre Gardiens et Nids Enracinés — {"clairiere": true, "eveil_marge_veilleurs": true} moins {"clairiere": true} (objectif TRIOMPHE_PRIORITAIRE) | B3_ATTENTIF | +0.00 arbres [+0.00 ; +0.00], négligeable | 96 paires |

## tir-clairiere3-tapir-sans-appariement

24 déc. 2026 · historique · commit `881c7b4` · `labo.py comparer --question Clairière aux Racines, sans convention d'appariement : le nouveau Tapir contre l'ancien --reference clairiere=true --variante clairiere=true tapir_clairiere=true --avec-tuiles 07 --bots B4_SANS_APPARIEMENT,B3_SANS_APPARIEMENT --precision 0.05 --max-paires 1536 --budget-s 7200`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Clairière aux Racines, sans convention d'appariement : le nouveau Tapir contre l'ancien — {"clairiere": true, "tapir_clairiere": true} moins {"clairiere": true} (tables avec #07 Le Tapir) | B4_SANS_APPARIEMENT | +0.02 arbres [-0.03 ; +0.06], négligeable | 384 paires |
| Clairière aux Racines, sans convention d'appariement : le nouveau Tapir contre l'ancien — {"clairiere": true, "tapir_clairiere": true} moins {"clairiere": true} (tables avec #07 Le Tapir) | B3_SANS_APPARIEMENT | +0.16 arbres [+0.06 ; +0.27], négligeable | 1536 paires |

## tir-clairiere3-pouvoir-termitiere

24 déc. 2026 · historique · commit `0889570` · `labo.py comparer --question Clairière aux Racines : ce que vaut la nouvelle Termitière, pouvoir allumé contre pouvoir éteint --reference clairiere=true termitiere_clairiere=true neutralized_tiles=["#16"] --variante clairiere=true termitiere_clairiere=true --bots B4_EXPERT,B3_ATTENTIF --precision 0.05 --max-paires 1536 --budget-s 7200`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Clairière aux Racines : ce que vaut la nouvelle Termitière, pouvoir allumé contre pouvoir éteint — {"clairiere": true, "termitiere_clairiere": true} moins {"clairiere": true, "neutralized_tiles": ["#16"], "termitiere_clairiere": true} | B4_EXPERT | -0.45 arbres [-0.71 ; -0.19], négligeable | 1536 paires |
| Clairière aux Racines : ce que vaut la nouvelle Termitière, pouvoir allumé contre pouvoir éteint — {"clairiere": true, "termitiere_clairiere": true} moins {"clairiere": true, "neutralized_tiles": ["#16"], "termitiere_clairiere": true} | B3_ATTENTIF | -0.93 arbres [-1.16 ; -0.70], établi | 1536 paires |

## tir-clairiere3-pouvoir-tapir

24 déc. 2026 · historique · commit `2aa6538` · `labo.py comparer --question Clairière aux Racines : ce que vaut le nouveau Tapir, pouvoir allumé contre pouvoir éteint --reference clairiere=true tapir_clairiere=true neutralized_tiles=["#07"] --variante clairiere=true tapir_clairiere=true --bots B4_EXPERT,B3_ATTENTIF --precision 0.05 --max-paires 1536 --budget-s 7200`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Clairière aux Racines : ce que vaut le nouveau Tapir, pouvoir allumé contre pouvoir éteint — {"clairiere": true, "tapir_clairiere": true} moins {"clairiere": true, "neutralized_tiles": ["#07"], "tapir_clairiere": true} | B4_EXPERT | -0.18 arbres [-0.31 ; -0.05], négligeable | 1536 paires |
| Clairière aux Racines : ce que vaut le nouveau Tapir, pouvoir allumé contre pouvoir éteint — {"clairiere": true, "tapir_clairiere": true} moins {"clairiere": true, "neutralized_tiles": ["#07"], "tapir_clairiere": true} | B3_ATTENTIF | -0.46 arbres [-0.59 ; -0.32], négligeable | 1536 paires |

## tir-clairiere3-nouvelle-termitiere

24 déc. 2026 · historique · commit `3a0dbb6` · `labo.py comparer --question Clairière aux Racines : la nouvelle Termitière contre l'ancienne, sous le nouveau Cœur --reference clairiere=true --variante clairiere=true termitiere_clairiere=true --avec-tuiles 16 --bots B4_EXPERT,B3_ATTENTIF --objectifs trois --precision 0.05 --max-paires 1536 --budget-s 7200`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Clairière aux Racines : la nouvelle Termitière contre l'ancienne, sous le nouveau Cœur — {"clairiere": true, "termitiere_clairiere": true} moins {"clairiere": true} (tables avec #16 La Termitière-Cathédrale) (objectif CONSERVATION_PURE) | B4_EXPERT | -0.02 arbres [-0.12 ; +0.07], négligeable | 1536 paires |
| Clairière aux Racines : la nouvelle Termitière contre l'ancienne, sous le nouveau Cœur — {"clairiere": true, "termitiere_clairiere": true} moins {"clairiere": true} (tables avec #16 La Termitière-Cathédrale) | B4_EXPERT | -0.01 arbres [-0.08 ; +0.06], négligeable | 1536 paires |
| Clairière aux Racines : la nouvelle Termitière contre l'ancienne, sous le nouveau Cœur — {"clairiere": true, "termitiere_clairiere": true} moins {"clairiere": true} (tables avec #16 La Termitière-Cathédrale) (objectif TRIOMPHE_PRIORITAIRE) | B4_EXPERT | -0.00 arbres [-0.06 ; +0.05], négligeable | 1536 paires |
| Clairière aux Racines : la nouvelle Termitière contre l'ancienne, sous le nouveau Cœur — {"clairiere": true, "termitiere_clairiere": true} moins {"clairiere": true} (tables avec #16 La Termitière-Cathédrale) (objectif CONSERVATION_PURE) | B3_ATTENTIF | +0.45 arbres [+0.33 ; +0.58], négligeable | 1536 paires |
| Clairière aux Racines : la nouvelle Termitière contre l'ancienne, sous le nouveau Cœur — {"clairiere": true, "termitiere_clairiere": true} moins {"clairiere": true} (tables avec #16 La Termitière-Cathédrale) | B3_ATTENTIF | +0.26 arbres [+0.13 ; +0.39], négligeable | 1536 paires |
| Clairière aux Racines : la nouvelle Termitière contre l'ancienne, sous le nouveau Cœur — {"clairiere": true, "termitiere_clairiere": true} moins {"clairiere": true} (tables avec #16 La Termitière-Cathédrale) (objectif TRIOMPHE_PRIORITAIRE) | B3_ATTENTIF | -0.06 arbres [-0.19 ; +0.08], négligeable | 1536 paires |

## tir-clairiere3-nouveau-tapir

24 déc. 2026 · historique · commit `2d48393` · `labo.py comparer --question Clairière aux Racines : le nouveau Tapir contre l'ancien, sous le nouveau Cœur --reference clairiere=true --variante clairiere=true tapir_clairiere=true --avec-tuiles 07 --bots B4_EXPERT,B3_ATTENTIF --objectifs trois --precision 0.05 --max-paires 1536 --budget-s 7200`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Clairière aux Racines : le nouveau Tapir contre l'ancien, sous le nouveau Cœur — {"clairiere": true, "tapir_clairiere": true} moins {"clairiere": true} (tables avec #07 Le Tapir) (objectif CONSERVATION_PURE) | B4_EXPERT | -0.01 arbres [-0.08 ; +0.06], négligeable | 1536 paires |
| Clairière aux Racines : le nouveau Tapir contre l'ancien, sous le nouveau Cœur — {"clairiere": true, "tapir_clairiere": true} moins {"clairiere": true} (tables avec #07 Le Tapir) | B4_EXPERT | -0.08 arbres [-0.18 ; +0.02], négligeable | 1536 paires |
| Clairière aux Racines : le nouveau Tapir contre l'ancien, sous le nouveau Cœur — {"clairiere": true, "tapir_clairiere": true} moins {"clairiere": true} (tables avec #07 Le Tapir) (objectif TRIOMPHE_PRIORITAIRE) | B4_EXPERT | -0.08 arbres [-0.19 ; +0.03], négligeable | 1536 paires |
| Clairière aux Racines : le nouveau Tapir contre l'ancien, sous le nouveau Cœur — {"clairiere": true, "tapir_clairiere": true} moins {"clairiere": true} (tables avec #07 Le Tapir) (objectif CONSERVATION_PURE) | B3_ATTENTIF | +0.21 arbres [+0.11 ; +0.30], négligeable | 1536 paires |
| Clairière aux Racines : le nouveau Tapir contre l'ancien, sous le nouveau Cœur — {"clairiere": true, "tapir_clairiere": true} moins {"clairiere": true} (tables avec #07 Le Tapir) | B3_ATTENTIF | +0.16 arbres [+0.05 ; +0.27], négligeable | 1536 paires |
| Clairière aux Racines : le nouveau Tapir contre l'ancien, sous le nouveau Cœur — {"clairiere": true, "tapir_clairiere": true} moins {"clairiere": true} (tables avec #07 Le Tapir) (objectif TRIOMPHE_PRIORITAIRE) | B3_ATTENTIF | +0.17 arbres [+0.07 ; +0.27], négligeable | 1536 paires |

## tir-clairiere3-coeur-sans-appariement

24 déc. 2026 · historique · commit `cc9416f` · `labo.py comparer --question Clairière aux Racines, sans convention d'appariement : le nouveau Cœur seul, toutes tables --variante clairiere=true --bots B4_SANS_APPARIEMENT,B3_SANS_APPARIEMENT --precision 0.05 --max-paires 1536 --budget-s 7200`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Clairière aux Racines, sans convention d'appariement : le nouveau Cœur seul, toutes tables — {"clairiere": true} moins jeu par défaut | B4_SANS_APPARIEMENT | +0.04 arbres [-0.00 ; +0.07], négligeable | 192 paires |
| Clairière aux Racines, sans convention d'appariement : le nouveau Cœur seul, toutes tables — {"clairiere": true} moins jeu par défaut | B3_SANS_APPARIEMENT | +0.05 arbres [+0.01 ; +0.08], négligeable | 192 paires |

## tir-clairiere3-coeur-graine-2

24 déc. 2026 · historique · commit `28c8e55` · `labo.py comparer --question Clairière aux Racines, autres tirages (graine 2) : le nouveau Cœur seul contre le jeu de base --variante clairiere=true --robuste --graine 2 --precision 0.05 --max-paires 1536 --budget-s 7200`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Clairière aux Racines, autres tirages (graine 2) : le nouveau Cœur seul contre le jeu de base — {"clairiere": true} moins jeu par défaut (objectif CONSERVATION_PURE) | B4_EXPERT | +0.06 arbres [+0.02 ; +0.10], négligeable | 384 paires |
| Clairière aux Racines, autres tirages (graine 2) : le nouveau Cœur seul contre le jeu de base — {"clairiere": true} moins jeu par défaut | B4_EXPERT | +0.09 arbres [+0.03 ; +0.15], négligeable | 1536 paires |
| Clairière aux Racines, autres tirages (graine 2) : le nouveau Cœur seul contre le jeu de base — {"clairiere": true} moins jeu par défaut (objectif TRIOMPHE_PRIORITAIRE) | B4_EXPERT | +0.06 arbres [-0.01 ; +0.14], négligeable | 1536 paires |
| Clairière aux Racines, autres tirages (graine 2) : le nouveau Cœur seul contre le jeu de base — {"clairiere": true} moins jeu par défaut (objectif CONSERVATION_PURE) | B3_ATTENTIF | +0.27 arbres [+0.22 ; +0.32], négligeable | 768 paires |
| Clairière aux Racines, autres tirages (graine 2) : le nouveau Cœur seul contre le jeu de base — {"clairiere": true} moins jeu par défaut | B3_ATTENTIF | +0.15 arbres [+0.10 ; +0.20], négligeable | 1536 paires |
| Clairière aux Racines, autres tirages (graine 2) : le nouveau Cœur seul contre le jeu de base — {"clairiere": true} moins jeu par défaut (objectif TRIOMPHE_PRIORITAIRE) | B3_ATTENTIF | -0.02 arbres [-0.07 ; +0.03], négligeable | 1536 paires |

## tir-clairiere3-coeur-85-tables

24 déc. 2026 · historique · commit `5b1faba` · `labo.py comparer --question Clairière aux Racines : le nouveau Cœur seul, sur les tables où ni le Tapir ni la Termitière ne siègent --variante clairiere=true --sans-tuiles 07,16 --bots B4_EXPERT,B3_ATTENTIF --objectifs trois --precision 0.05 --max-paires 1536 --budget-s 7200`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Clairière aux Racines : le nouveau Cœur seul, sur les tables où ni le Tapir ni la Termitière ne siègent — {"clairiere": true} moins jeu par défaut (tables sans #07 Le Tapir, #16 La Termitière-Cathédrale) (objectif CONSERVATION_PURE) | B4_EXPERT | +0.01 arbres [-0.01 ; +0.03], négligeable | 96 paires |
| Clairière aux Racines : le nouveau Cœur seul, sur les tables où ni le Tapir ni la Termitière ne siègent — {"clairiere": true} moins jeu par défaut (tables sans #07 Le Tapir, #16 La Termitière-Cathédrale) | B4_EXPERT | +0.12 arbres [+0.06 ; +0.17], négligeable | 1536 paires |
| Clairière aux Racines : le nouveau Cœur seul, sur les tables où ni le Tapir ni la Termitière ne siègent — {"clairiere": true} moins jeu par défaut (tables sans #07 Le Tapir, #16 La Termitière-Cathédrale) (objectif TRIOMPHE_PRIORITAIRE) | B4_EXPERT | +0.14 arbres [+0.04 ; +0.23], négligeable | 1536 paires |
| Clairière aux Racines : le nouveau Cœur seul, sur les tables où ni le Tapir ni la Termitière ne siègent — {"clairiere": true} moins jeu par défaut (tables sans #07 Le Tapir, #16 La Termitière-Cathédrale) (objectif CONSERVATION_PURE) | B3_ATTENTIF | +0.30 arbres [+0.26 ; +0.33], négligeable | 1536 paires |
| Clairière aux Racines : le nouveau Cœur seul, sur les tables où ni le Tapir ni la Termitière ne siègent — {"clairiere": true} moins jeu par défaut (tables sans #07 Le Tapir, #16 La Termitière-Cathédrale) | B3_ATTENTIF | +0.12 arbres [+0.08 ; +0.16], négligeable | 1536 paires |
| Clairière aux Racines : le nouveau Cœur seul, sur les tables où ni le Tapir ni la Termitière ne siègent — {"clairiere": true} moins jeu par défaut (tables sans #07 Le Tapir, #16 La Termitière-Cathédrale) (objectif TRIOMPHE_PRIORITAIRE) | B3_ATTENTIF | +0.03 arbres [-0.02 ; +0.07], négligeable | 1536 paires |

## tir-clairiere3-coeur-85-sans-appariement

24 déc. 2026 · historique · commit `2e97642` · `labo.py comparer --question Clairière aux Racines, sans convention d'appariement : le nouveau Cœur seul, tables sans Tapir ni Termitière --variante clairiere=true --sans-tuiles 07,16 --bots B4_SANS_APPARIEMENT,B3_SANS_APPARIEMENT --precision 0.05 --max-paires 1536 --budget-s 7200`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Clairière aux Racines, sans convention d'appariement : le nouveau Cœur seul, tables sans Tapir ni Termitière — {"clairiere": true} moins jeu par défaut (tables sans #07 Le Tapir, #16 La Termitière-Cathédrale) | B4_SANS_APPARIEMENT | +0.02 arbres [-0.01 ; +0.05], négligeable | 96 paires |
| Clairière aux Racines, sans convention d'appariement : le nouveau Cœur seul, tables sans Tapir ni Termitière — {"clairiere": true} moins jeu par défaut (tables sans #07 Le Tapir, #16 La Termitière-Cathédrale) | B3_SANS_APPARIEMENT | +0.13 arbres [+0.08 ; +0.17], négligeable | 1536 paires |

## tir-clairiere3-coeur

24 déc. 2026 · historique · commit `c3dc26c` · `labo.py comparer --question Clairière aux Racines : le nouveau Cœur seul contre le jeu de base, toutes tables --variante clairiere=true --robuste --precision 0.05 --max-paires 1536 --budget-s 7200`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Clairière aux Racines : le nouveau Cœur seul contre le jeu de base, toutes tables — {"clairiere": true} moins jeu par défaut (objectif CONSERVATION_PURE) | B4_EXPERT | +0.07 arbres [+0.03 ; +0.11], négligeable | 384 paires |
| Clairière aux Racines : le nouveau Cœur seul contre le jeu de base, toutes tables — {"clairiere": true} moins jeu par défaut | B4_EXPERT | +0.07 arbres [+0.01 ; +0.12], négligeable | 1536 paires |
| Clairière aux Racines : le nouveau Cœur seul contre le jeu de base, toutes tables — {"clairiere": true} moins jeu par défaut (objectif TRIOMPHE_PRIORITAIRE) | B4_EXPERT | +0.12 arbres [+0.04 ; +0.21], négligeable | 1536 paires |
| Clairière aux Racines : le nouveau Cœur seul contre le jeu de base, toutes tables — {"clairiere": true} moins jeu par défaut (objectif CONSERVATION_PURE) | B3_ATTENTIF | +0.25 arbres [+0.20 ; +0.30], négligeable | 768 paires |
| Clairière aux Racines : le nouveau Cœur seul contre le jeu de base, toutes tables — {"clairiere": true} moins jeu par défaut | B3_ATTENTIF | +0.10 arbres [+0.05 ; +0.14], négligeable | 768 paires |
| Clairière aux Racines : le nouveau Cœur seul contre le jeu de base, toutes tables — {"clairiere": true} moins jeu par défaut (objectif TRIOMPHE_PRIORITAIRE) | B3_ATTENTIF | +0.00 arbres [-0.04 ; +0.05], négligeable | 1536 paires |

## tir-clairiere3-bouquet-sans-appariement

24 déc. 2026 · historique · commit `e0754c5` · `labo.py comparer --question Clairière aux Racines, sans convention d'appariement : le bouquet complet contre le jeu de base --variante clairiere=true tapir_clairiere=true termitiere_clairiere=true --bots B4_SANS_APPARIEMENT,B3_SANS_APPARIEMENT --precision 0.05 --max-paires 1536 --budget-s 7200`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Clairière aux Racines, sans convention d'appariement : le bouquet complet contre le jeu de base — {"clairiere": true, "tapir_clairiere": true, "termitiere_clairiere": true} moins jeu par défaut | B4_SANS_APPARIEMENT | +0.03 arbres [-0.01 ; +0.08], négligeable | 96 paires |
| Clairière aux Racines, sans convention d'appariement : le bouquet complet contre le jeu de base — {"clairiere": true, "tapir_clairiere": true, "termitiere_clairiere": true} moins jeu par défaut | B3_SANS_APPARIEMENT | +0.23 arbres [+0.13 ; +0.32], négligeable | 1536 paires |

## tir-clairiere3-bouquet-graine-2

24 déc. 2026 · historique · commit `b935a2a` · `labo.py comparer --question Clairière aux Racines, autres tirages (graine 2) : le bouquet complet contre le jeu de base --variante clairiere=true tapir_clairiere=true termitiere_clairiere=true --robuste --graine 2 --precision 0.05 --max-paires 1536 --budget-s 7200`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Clairière aux Racines, autres tirages (graine 2) : le bouquet complet contre le jeu de base — {"clairiere": true, "tapir_clairiere": true, "termitiere_clairiere": true} moins jeu par défaut (objectif CONSERVATION_PURE) | B4_EXPERT | +0.00 arbres [-0.07 ; +0.08], négligeable | 1536 paires |
| Clairière aux Racines, autres tirages (graine 2) : le bouquet complet contre le jeu de base — {"clairiere": true, "tapir_clairiere": true, "termitiere_clairiere": true} moins jeu par défaut | B4_EXPERT | +0.07 arbres [-0.02 ; +0.15], négligeable | 1536 paires |
| Clairière aux Racines, autres tirages (graine 2) : le bouquet complet contre le jeu de base — {"clairiere": true, "tapir_clairiere": true, "termitiere_clairiere": true} moins jeu par défaut (objectif TRIOMPHE_PRIORITAIRE) | B4_EXPERT | -0.03 arbres [-0.13 ; +0.07], négligeable | 1536 paires |
| Clairière aux Racines, autres tirages (graine 2) : le bouquet complet contre le jeu de base — {"clairiere": true, "tapir_clairiere": true, "termitiere_clairiere": true} moins jeu par défaut (objectif CONSERVATION_PURE) | B3_ATTENTIF | +0.52 arbres [+0.43 ; +0.61], négligeable | 1536 paires |
| Clairière aux Racines, autres tirages (graine 2) : le bouquet complet contre le jeu de base — {"clairiere": true, "tapir_clairiere": true, "termitiere_clairiere": true} moins jeu par défaut | B3_ATTENTIF | +0.32 arbres [+0.22 ; +0.43], négligeable | 1536 paires |
| Clairière aux Racines, autres tirages (graine 2) : le bouquet complet contre le jeu de base — {"clairiere": true, "tapir_clairiere": true, "termitiere_clairiere": true} moins jeu par défaut (objectif TRIOMPHE_PRIORITAIRE) | B3_ATTENTIF | -0.02 arbres [-0.13 ; +0.09], négligeable | 1536 paires |

## tir-clairiere3-bouquet

24 déc. 2026 · historique · commit `63000bd` · `labo.py comparer --question Clairière aux Racines : le bouquet complet (Cœur, nouveau Tapir, nouvelle Termitière) contre le jeu de base --variante clairiere=true tapir_clairiere=true termitiere_clairiere=true --robuste --precision 0.05 --max-paires 1536 --budget-s 7200`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Clairière aux Racines : le bouquet complet (Cœur, nouveau Tapir, nouvelle Termitière) contre le jeu de base — {"clairiere": true, "tapir_clairiere": true, "termitiere_clairiere": true} moins jeu par défaut (objectif CONSERVATION_PURE) | B4_EXPERT | +0.06 arbres [-0.01 ; +0.14], négligeable | 1536 paires |
| Clairière aux Racines : le bouquet complet (Cœur, nouveau Tapir, nouvelle Termitière) contre le jeu de base — {"clairiere": true, "tapir_clairiere": true, "termitiere_clairiere": true} moins jeu par défaut | B4_EXPERT | +0.06 arbres [-0.03 ; +0.14], négligeable | 1536 paires |
| Clairière aux Racines : le bouquet complet (Cœur, nouveau Tapir, nouvelle Termitière) contre le jeu de base — {"clairiere": true, "tapir_clairiere": true, "termitiere_clairiere": true} moins jeu par défaut (objectif TRIOMPHE_PRIORITAIRE) | B4_EXPERT | +0.11 arbres [-0.01 ; +0.23], négligeable | 1536 paires |
| Clairière aux Racines : le bouquet complet (Cœur, nouveau Tapir, nouvelle Termitière) contre le jeu de base — {"clairiere": true, "tapir_clairiere": true, "termitiere_clairiere": true} moins jeu par défaut (objectif CONSERVATION_PURE) | B3_ATTENTIF | +0.46 arbres [+0.36 ; +0.55], négligeable | 1536 paires |
| Clairière aux Racines : le bouquet complet (Cœur, nouveau Tapir, nouvelle Termitière) contre le jeu de base — {"clairiere": true, "tapir_clairiere": true, "termitiere_clairiere": true} moins jeu par défaut | B3_ATTENTIF | +0.29 arbres [+0.19 ; +0.39], négligeable | 1536 paires |
| Clairière aux Racines : le bouquet complet (Cœur, nouveau Tapir, nouvelle Termitière) contre le jeu de base — {"clairiere": true, "tapir_clairiere": true, "termitiere_clairiere": true} moins jeu par défaut (objectif TRIOMPHE_PRIORITAIRE) | B3_ATTENTIF | +0.07 arbres [-0.03 ; +0.18], négligeable | 1536 paires |

## tir-clairiere2-termitiere-sans-appariement

24 déc. 2026 · historique · commit `d1f4d5e` · `labo.py comparer --question Clairière aux Racines, sans convention d'appariement : la nouvelle Termitière contre l'ancienne --reference clairiere=true --variante clairiere=true termitiere_clairiere=true --avec-tuiles 16 --bots B4_SANS_APPARIEMENT,B3_SANS_APPARIEMENT --precision 0.05 --max-paires 1536 --budget-s 7200`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Clairière aux Racines, sans convention d'appariement : la nouvelle Termitière contre l'ancienne — {"clairiere": true, "termitiere_clairiere": true} moins {"clairiere": true} (tables avec #16 La Termitière-Cathédrale) | B4_SANS_APPARIEMENT | +0.03 arbres [-0.02 ; +0.08], négligeable | 768 paires |
| Clairière aux Racines, sans convention d'appariement : la nouvelle Termitière contre l'ancienne — {"clairiere": true, "termitiere_clairiere": true} moins {"clairiere": true} (tables avec #16 La Termitière-Cathédrale) | B3_SANS_APPARIEMENT | +0.10 arbres [-0.04 ; +0.23], négligeable | 1536 paires |

## tir-clairiere2-temoin-trois-cases

24 déc. 2026 · historique · commit `55ae7ad` · `labo.py comparer --question Clairière aux Racines, témoin : ouverture à partir de trois cases sombres, contre ouverture dès le Tour 1 --reference clairiere=true --variante clairiere=true clairiere_cases_sombres_min=3 --robuste --precision 0.05 --max-paires 1536 --budget-s 7200`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Clairière aux Racines, témoin : ouverture à partir de trois cases sombres, contre ouverture dès le Tour 1 — {"clairiere": true, "clairiere_cases_sombres_min": 3} moins {"clairiere": true} (objectif CONSERVATION_PURE) | B4_EXPERT | -0.36 arbres [-0.45 ; -0.26], négligeable | 1536 paires |
| Clairière aux Racines, témoin : ouverture à partir de trois cases sombres, contre ouverture dès le Tour 1 — {"clairiere": true, "clairiere_cases_sombres_min": 3} moins {"clairiere": true} | B4_EXPERT | -0.91 arbres [-1.07 ; -0.74], établi | 1536 paires |
| Clairière aux Racines, témoin : ouverture à partir de trois cases sombres, contre ouverture dès le Tour 1 — {"clairiere": true, "clairiere_cases_sombres_min": 3} moins {"clairiere": true} (objectif TRIOMPHE_PRIORITAIRE) | B4_EXPERT | -1.43 arbres [-1.63 ; -1.24], établi | 1536 paires |
| Clairière aux Racines, témoin : ouverture à partir de trois cases sombres, contre ouverture dès le Tour 1 — {"clairiere": true, "clairiere_cases_sombres_min": 3} moins {"clairiere": true} (objectif CONSERVATION_PURE) | B3_ATTENTIF | -0.41 arbres [-0.51 ; -0.31], négligeable | 1536 paires |
| Clairière aux Racines, témoin : ouverture à partir de trois cases sombres, contre ouverture dès le Tour 1 — {"clairiere": true, "clairiere_cases_sombres_min": 3} moins {"clairiere": true} | B3_ATTENTIF | -0.33 arbres [-0.42 ; -0.24], négligeable | 1536 paires |
| Clairière aux Racines, témoin : ouverture à partir de trois cases sombres, contre ouverture dès le Tour 1 — {"clairiere": true, "clairiere_cases_sombres_min": 3} moins {"clairiere": true} (objectif TRIOMPHE_PRIORITAIRE) | B3_ATTENTIF | -0.49 arbres [-0.60 ; -0.38], négligeable | 1536 paires |

## tir-clairiere2-temoin-marge-veilleurs

24 déc. 2026 · historique · commit `b7967a8` · `labo.py comparer --question Clairière aux Racines, témoin : marge de l'Éveil comptée en pions Veilleurs, contre Gardiens et Nids Enracinés --reference clairiere=true --variante clairiere=true eveil_marge_veilleurs=true --robuste --precision 0.05 --max-paires 1536 --budget-s 7200`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Clairière aux Racines, témoin : marge de l'Éveil comptée en pions Veilleurs, contre Gardiens et Nids Enracinés — {"clairiere": true, "eveil_marge_veilleurs": true} moins {"clairiere": true} (objectif CONSERVATION_PURE) | B4_EXPERT | +0.01 arbres [-0.01 ; +0.03], négligeable | 96 paires |
| Clairière aux Racines, témoin : marge de l'Éveil comptée en pions Veilleurs, contre Gardiens et Nids Enracinés — {"clairiere": true, "eveil_marge_veilleurs": true} moins {"clairiere": true} | B4_EXPERT | +0.01 arbres [-0.01 ; +0.03], négligeable | 96 paires |
| Clairière aux Racines, témoin : marge de l'Éveil comptée en pions Veilleurs, contre Gardiens et Nids Enracinés — {"clairiere": true, "eveil_marge_veilleurs": true} moins {"clairiere": true} (objectif TRIOMPHE_PRIORITAIRE) | B4_EXPERT | -0.02 arbres [-0.05 ; +0.01], négligeable | 96 paires |
| Clairière aux Racines, témoin : marge de l'Éveil comptée en pions Veilleurs, contre Gardiens et Nids Enracinés — {"clairiere": true, "eveil_marge_veilleurs": true} moins {"clairiere": true} (objectif CONSERVATION_PURE) | B3_ATTENTIF | +0.00 arbres [+0.00 ; +0.00], identique | 96 paires |
| Clairière aux Racines, témoin : marge de l'Éveil comptée en pions Veilleurs, contre Gardiens et Nids Enracinés — {"clairiere": true, "eveil_marge_veilleurs": true} moins {"clairiere": true} | B3_ATTENTIF | +0.00 arbres [+0.00 ; +0.00], identique | 96 paires |
| Clairière aux Racines, témoin : marge de l'Éveil comptée en pions Veilleurs, contre Gardiens et Nids Enracinés — {"clairiere": true, "eveil_marge_veilleurs": true} moins {"clairiere": true} (objectif TRIOMPHE_PRIORITAIRE) | B3_ATTENTIF | +0.00 arbres [+0.00 ; +0.00], identique | 96 paires |

## tir-clairiere2-temoin-marge-grand

24 déc. 2026 · historique · commit `440a7c0` · `labo.py comparer --question Clairière aux Racines, témoin sur un grand nombre de parties : marge de l'Éveil comptée en pions Veilleurs, contre Gardiens et Nids Enracinés --reference clairiere=true --variante clairiere=true eveil_marge_veilleurs=true --robuste --precision 0.002 --max-paires 1536 --budget-s 7200`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Clairière aux Racines, témoin sur un grand nombre de parties : marge de l'Éveil comptée en pions Veilleurs, contre Gardiens et Nids Enracinés — {"clairiere": true, "eveil_marge_veilleurs": true} moins {"clairiere": true} (objectif CONSERVATION_PURE) | B4_EXPERT | +0.00 arbres [-0.00 ; +0.00], négligeable | 1536 paires |
| Clairière aux Racines, témoin sur un grand nombre de parties : marge de l'Éveil comptée en pions Veilleurs, contre Gardiens et Nids Enracinés — {"clairiere": true, "eveil_marge_veilleurs": true} moins {"clairiere": true} | B4_EXPERT | +0.00 arbres [-0.02 ; +0.03], négligeable | 1536 paires |
| Clairière aux Racines, témoin sur un grand nombre de parties : marge de l'Éveil comptée en pions Veilleurs, contre Gardiens et Nids Enracinés — {"clairiere": true, "eveil_marge_veilleurs": true} moins {"clairiere": true} (objectif TRIOMPHE_PRIORITAIRE) | B4_EXPERT | +0.02 arbres [-0.01 ; +0.04], négligeable | 1536 paires |
| Clairière aux Racines, témoin sur un grand nombre de parties : marge de l'Éveil comptée en pions Veilleurs, contre Gardiens et Nids Enracinés — {"clairiere": true, "eveil_marge_veilleurs": true} moins {"clairiere": true} (objectif CONSERVATION_PURE) | B3_ATTENTIF | +0.00 arbres [+0.00 ; +0.00], identique | 96 paires |
| Clairière aux Racines, témoin sur un grand nombre de parties : marge de l'Éveil comptée en pions Veilleurs, contre Gardiens et Nids Enracinés — {"clairiere": true, "eveil_marge_veilleurs": true} moins {"clairiere": true} | B3_ATTENTIF | +0.00 arbres [+0.00 ; +0.00], identique | 96 paires |
| Clairière aux Racines, témoin sur un grand nombre de parties : marge de l'Éveil comptée en pions Veilleurs, contre Gardiens et Nids Enracinés — {"clairiere": true, "eveil_marge_veilleurs": true} moins {"clairiere": true} (objectif TRIOMPHE_PRIORITAIRE) | B3_ATTENTIF | +0.00 arbres [+0.00 ; +0.00], identique | 96 paires |

## tir-clairiere2-tapir-sans-appariement

24 déc. 2026 · historique · commit `8b86d21` · `labo.py comparer --question Clairière aux Racines, sans convention d'appariement : le nouveau Tapir contre l'ancien --reference clairiere=true --variante clairiere=true tapir_clairiere=true --avec-tuiles 07 --bots B4_SANS_APPARIEMENT,B3_SANS_APPARIEMENT --precision 0.05 --max-paires 1536 --budget-s 7200`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Clairière aux Racines, sans convention d'appariement : le nouveau Tapir contre l'ancien — {"clairiere": true, "tapir_clairiere": true} moins {"clairiere": true} (tables avec #07 Le Tapir) | B4_SANS_APPARIEMENT | -0.00 arbres [-0.05 ; +0.04], négligeable | 384 paires |
| Clairière aux Racines, sans convention d'appariement : le nouveau Tapir contre l'ancien — {"clairiere": true, "tapir_clairiere": true} moins {"clairiere": true} (tables avec #07 Le Tapir) | B3_SANS_APPARIEMENT | +0.16 arbres [+0.05 ; +0.26], négligeable | 1536 paires |

## tir-clairiere2-pouvoir-termitiere

24 déc. 2026 · historique · commit `cf42097` · `labo.py comparer --question Clairière aux Racines : ce que vaut la nouvelle Termitière, pouvoir allumé contre pouvoir éteint --reference clairiere=true termitiere_clairiere=true neutralized_tiles=["#16"] --variante clairiere=true termitiere_clairiere=true --bots B4_EXPERT,B3_ATTENTIF --precision 0.05 --max-paires 1536 --budget-s 7200`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Clairière aux Racines : ce que vaut la nouvelle Termitière, pouvoir allumé contre pouvoir éteint — {"clairiere": true, "termitiere_clairiere": true} moins {"clairiere": true, "neutralized_tiles": ["#16"], "termitiere_clairiere": true} | B4_EXPERT | -0.38 arbres [-0.64 ; -0.13], négligeable | 1536 paires |
| Clairière aux Racines : ce que vaut la nouvelle Termitière, pouvoir allumé contre pouvoir éteint — {"clairiere": true, "termitiere_clairiere": true} moins {"clairiere": true, "neutralized_tiles": ["#16"], "termitiere_clairiere": true} | B3_ATTENTIF | -0.95 arbres [-1.17 ; -0.72], établi | 1536 paires |

## tir-clairiere2-pouvoir-tapir

24 déc. 2026 · historique · commit `3cc0b59` · `labo.py comparer --question Clairière aux Racines : ce que vaut le nouveau Tapir, pouvoir allumé contre pouvoir éteint --reference clairiere=true tapir_clairiere=true neutralized_tiles=["#07"] --variante clairiere=true tapir_clairiere=true --bots B4_EXPERT,B3_ATTENTIF --precision 0.05 --max-paires 1536 --budget-s 7200`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Clairière aux Racines : ce que vaut le nouveau Tapir, pouvoir allumé contre pouvoir éteint — {"clairiere": true, "tapir_clairiere": true} moins {"clairiere": true, "neutralized_tiles": ["#07"], "tapir_clairiere": true} | B4_EXPERT | -0.19 arbres [-0.32 ; -0.06], négligeable | 1536 paires |
| Clairière aux Racines : ce que vaut le nouveau Tapir, pouvoir allumé contre pouvoir éteint — {"clairiere": true, "tapir_clairiere": true} moins {"clairiere": true, "neutralized_tiles": ["#07"], "tapir_clairiere": true} | B3_ATTENTIF | -0.47 arbres [-0.60 ; -0.33], négligeable | 1536 paires |

## tir-clairiere2-nouvelle-termitiere

24 déc. 2026 · historique · commit `9c86c6b` · `labo.py comparer --question Clairière aux Racines : la nouvelle Termitière contre l'ancienne, sous le nouveau Cœur --reference clairiere=true --variante clairiere=true termitiere_clairiere=true --avec-tuiles 16 --bots B4_EXPERT,B3_ATTENTIF --objectifs trois --precision 0.05 --max-paires 1536 --budget-s 7200`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Clairière aux Racines : la nouvelle Termitière contre l'ancienne, sous le nouveau Cœur — {"clairiere": true, "termitiere_clairiere": true} moins {"clairiere": true} (tables avec #16 La Termitière-Cathédrale) (objectif CONSERVATION_PURE) | B4_EXPERT | -0.02 arbres [-0.12 ; +0.07], négligeable | 1536 paires |
| Clairière aux Racines : la nouvelle Termitière contre l'ancienne, sous le nouveau Cœur — {"clairiere": true, "termitiere_clairiere": true} moins {"clairiere": true} (tables avec #16 La Termitière-Cathédrale) | B4_EXPERT | -0.02 arbres [-0.09 ; +0.06], négligeable | 1536 paires |
| Clairière aux Racines : la nouvelle Termitière contre l'ancienne, sous le nouveau Cœur — {"clairiere": true, "termitiere_clairiere": true} moins {"clairiere": true} (tables avec #16 La Termitière-Cathédrale) (objectif TRIOMPHE_PRIORITAIRE) | B4_EXPERT | -0.01 arbres [-0.06 ; +0.05], négligeable | 1536 paires |
| Clairière aux Racines : la nouvelle Termitière contre l'ancienne, sous le nouveau Cœur — {"clairiere": true, "termitiere_clairiere": true} moins {"clairiere": true} (tables avec #16 La Termitière-Cathédrale) (objectif CONSERVATION_PURE) | B3_ATTENTIF | +0.45 arbres [+0.33 ; +0.58], négligeable | 1536 paires |
| Clairière aux Racines : la nouvelle Termitière contre l'ancienne, sous le nouveau Cœur — {"clairiere": true, "termitiere_clairiere": true} moins {"clairiere": true} (tables avec #16 La Termitière-Cathédrale) | B3_ATTENTIF | +0.24 arbres [+0.11 ; +0.37], négligeable | 1536 paires |
| Clairière aux Racines : la nouvelle Termitière contre l'ancienne, sous le nouveau Cœur — {"clairiere": true, "termitiere_clairiere": true} moins {"clairiere": true} (tables avec #16 La Termitière-Cathédrale) (objectif TRIOMPHE_PRIORITAIRE) | B3_ATTENTIF | -0.05 arbres [-0.19 ; +0.08], négligeable | 1536 paires |

## tir-clairiere2-nouveau-tapir

24 déc. 2026 · historique · commit `8d9f3aa` · `labo.py comparer --question Clairière aux Racines : le nouveau Tapir contre l'ancien, sous le nouveau Cœur --reference clairiere=true --variante clairiere=true tapir_clairiere=true --avec-tuiles 07 --bots B4_EXPERT,B3_ATTENTIF --objectifs trois --precision 0.05 --max-paires 1536 --budget-s 7200`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Clairière aux Racines : le nouveau Tapir contre l'ancien, sous le nouveau Cœur — {"clairiere": true, "tapir_clairiere": true} moins {"clairiere": true} (tables avec #07 Le Tapir) (objectif CONSERVATION_PURE) | B4_EXPERT | -0.01 arbres [-0.08 ; +0.07], négligeable | 1536 paires |
| Clairière aux Racines : le nouveau Tapir contre l'ancien, sous le nouveau Cœur — {"clairiere": true, "tapir_clairiere": true} moins {"clairiere": true} (tables avec #07 Le Tapir) | B4_EXPERT | -0.08 arbres [-0.18 ; +0.01], négligeable | 1536 paires |
| Clairière aux Racines : le nouveau Tapir contre l'ancien, sous le nouveau Cœur — {"clairiere": true, "tapir_clairiere": true} moins {"clairiere": true} (tables avec #07 Le Tapir) (objectif TRIOMPHE_PRIORITAIRE) | B4_EXPERT | -0.05 arbres [-0.16 ; +0.06], négligeable | 1536 paires |
| Clairière aux Racines : le nouveau Tapir contre l'ancien, sous le nouveau Cœur — {"clairiere": true, "tapir_clairiere": true} moins {"clairiere": true} (tables avec #07 Le Tapir) (objectif CONSERVATION_PURE) | B3_ATTENTIF | +0.21 arbres [+0.11 ; +0.30], négligeable | 1536 paires |
| Clairière aux Racines : le nouveau Tapir contre l'ancien, sous le nouveau Cœur — {"clairiere": true, "tapir_clairiere": true} moins {"clairiere": true} (tables avec #07 Le Tapir) | B3_ATTENTIF | +0.15 arbres [+0.04 ; +0.26], négligeable | 1536 paires |
| Clairière aux Racines : le nouveau Tapir contre l'ancien, sous le nouveau Cœur — {"clairiere": true, "tapir_clairiere": true} moins {"clairiere": true} (tables avec #07 Le Tapir) (objectif TRIOMPHE_PRIORITAIRE) | B3_ATTENTIF | +0.17 arbres [+0.07 ; +0.27], négligeable | 1536 paires |

## tir-clairiere2-coeur-sans-appariement

24 déc. 2026 · historique · commit `f9f66b0` · `labo.py comparer --question Clairière aux Racines, sans convention d'appariement : le nouveau Cœur seul, toutes tables --variante clairiere=true --bots B4_SANS_APPARIEMENT,B3_SANS_APPARIEMENT --precision 0.05 --max-paires 1536 --budget-s 7200`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Clairière aux Racines, sans convention d'appariement : le nouveau Cœur seul, toutes tables — {"clairiere": true} moins jeu par défaut | B4_SANS_APPARIEMENT | +0.04 arbres [-0.00 ; +0.07], négligeable | 192 paires |
| Clairière aux Racines, sans convention d'appariement : le nouveau Cœur seul, toutes tables — {"clairiere": true} moins jeu par défaut | B3_SANS_APPARIEMENT | +0.07 arbres [+0.03 ; +0.11], négligeable | 768 paires |

## tir-clairiere2-coeur-85-tables

24 déc. 2026 · historique · commit `e713b0a` · `labo.py comparer --question Clairière aux Racines : le nouveau Cœur seul, sur les tables où ni le Tapir ni la Termitière ne siègent --variante clairiere=true --sans-tuiles 07,16 --bots B4_EXPERT,B3_ATTENTIF --objectifs trois --precision 0.05 --max-paires 1536 --budget-s 7200`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Clairière aux Racines : le nouveau Cœur seul, sur les tables où ni le Tapir ni la Termitière ne siègent — {"clairiere": true} moins jeu par défaut (tables sans #07 Le Tapir, #16 La Termitière-Cathédrale) (objectif CONSERVATION_PURE) | B4_EXPERT | +0.01 arbres [-0.01 ; +0.03], négligeable | 96 paires |
| Clairière aux Racines : le nouveau Cœur seul, sur les tables où ni le Tapir ni la Termitière ne siègent — {"clairiere": true} moins jeu par défaut (tables sans #07 Le Tapir, #16 La Termitière-Cathédrale) | B4_EXPERT | +0.01 arbres [-0.06 ; +0.08], négligeable | 1536 paires |
| Clairière aux Racines : le nouveau Cœur seul, sur les tables où ni le Tapir ni la Termitière ne siègent — {"clairiere": true} moins jeu par défaut (tables sans #07 Le Tapir, #16 La Termitière-Cathédrale) (objectif TRIOMPHE_PRIORITAIRE) | B4_EXPERT | +0.13 arbres [+0.04 ; +0.23], négligeable | 1536 paires |
| Clairière aux Racines : le nouveau Cœur seul, sur les tables où ni le Tapir ni la Termitière ne siègent — {"clairiere": true} moins jeu par défaut (tables sans #07 Le Tapir, #16 La Termitière-Cathédrale) (objectif CONSERVATION_PURE) | B3_ATTENTIF | +0.30 arbres [+0.26 ; +0.33], négligeable | 1536 paires |
| Clairière aux Racines : le nouveau Cœur seul, sur les tables où ni le Tapir ni la Termitière ne siègent — {"clairiere": true} moins jeu par défaut (tables sans #07 Le Tapir, #16 La Termitière-Cathédrale) | B3_ATTENTIF | +0.12 arbres [+0.08 ; +0.16], négligeable | 1536 paires |
| Clairière aux Racines : le nouveau Cœur seul, sur les tables où ni le Tapir ni la Termitière ne siègent — {"clairiere": true} moins jeu par défaut (tables sans #07 Le Tapir, #16 La Termitière-Cathédrale) (objectif TRIOMPHE_PRIORITAIRE) | B3_ATTENTIF | +0.03 arbres [-0.01 ; +0.07], négligeable | 1536 paires |

## tir-clairiere2-coeur-85-sans-appariement

24 déc. 2026 · historique · commit `412169e` · `labo.py comparer --question Clairière aux Racines, sans convention d'appariement : le nouveau Cœur seul, tables sans Tapir ni Termitière --variante clairiere=true --sans-tuiles 07,16 --bots B4_SANS_APPARIEMENT,B3_SANS_APPARIEMENT --precision 0.05 --max-paires 1536 --budget-s 7200`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Clairière aux Racines, sans convention d'appariement : le nouveau Cœur seul, tables sans Tapir ni Termitière — {"clairiere": true} moins jeu par défaut (tables sans #07 Le Tapir, #16 La Termitière-Cathédrale) | B4_SANS_APPARIEMENT | -0.01 arbres [-0.05 ; +0.04], négligeable | 192 paires |
| Clairière aux Racines, sans convention d'appariement : le nouveau Cœur seul, tables sans Tapir ni Termitière — {"clairiere": true} moins jeu par défaut (tables sans #07 Le Tapir, #16 La Termitière-Cathédrale) | B3_SANS_APPARIEMENT | +0.12 arbres [+0.08 ; +0.16], négligeable | 1536 paires |

## tir-clairiere2-coeur

24 déc. 2026 · historique · commit `81da090` · `labo.py comparer --question Clairière aux Racines : le nouveau Cœur seul contre le jeu de base, toutes tables --variante clairiere=true --robuste --precision 0.05 --max-paires 1536 --budget-s 7200`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Clairière aux Racines : le nouveau Cœur seul contre le jeu de base, toutes tables — {"clairiere": true} moins jeu par défaut (objectif CONSERVATION_PURE) | B4_EXPERT | +0.04 arbres [-0.01 ; +0.09], négligeable | 192 paires |
| Clairière aux Racines : le nouveau Cœur seul contre le jeu de base, toutes tables — {"clairiere": true} moins jeu par défaut | B4_EXPERT | -0.06 arbres [-0.14 ; +0.02], négligeable | 1536 paires |
| Clairière aux Racines : le nouveau Cœur seul contre le jeu de base, toutes tables — {"clairiere": true} moins jeu par défaut (objectif TRIOMPHE_PRIORITAIRE) | B4_EXPERT | +0.13 arbres [+0.05 ; +0.22], négligeable | 1536 paires |
| Clairière aux Racines : le nouveau Cœur seul contre le jeu de base, toutes tables — {"clairiere": true} moins jeu par défaut (objectif CONSERVATION_PURE) | B3_ATTENTIF | +0.25 arbres [+0.20 ; +0.30], négligeable | 768 paires |
| Clairière aux Racines : le nouveau Cœur seul contre le jeu de base, toutes tables — {"clairiere": true} moins jeu par défaut | B3_ATTENTIF | +0.12 arbres [+0.07 ; +0.16], négligeable | 1536 paires |
| Clairière aux Racines : le nouveau Cœur seul contre le jeu de base, toutes tables — {"clairiere": true} moins jeu par défaut (objectif TRIOMPHE_PRIORITAIRE) | B3_ATTENTIF | +0.01 arbres [-0.03 ; +0.06], négligeable | 1536 paires |

## tir-clairiere2-bouquet-sans-appariement

24 déc. 2026 · historique · commit `9dccc9d` · `labo.py comparer --question Clairière aux Racines, sans convention d'appariement : le bouquet complet contre le jeu de base --variante clairiere=true tapir_clairiere=true termitiere_clairiere=true --bots B4_SANS_APPARIEMENT,B3_SANS_APPARIEMENT --precision 0.05 --max-paires 1536 --budget-s 7200`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Clairière aux Racines, sans convention d'appariement : le bouquet complet contre le jeu de base — {"clairiere": true, "tapir_clairiere": true, "termitiere_clairiere": true} moins jeu par défaut | B4_SANS_APPARIEMENT | +0.03 arbres [-0.01 ; +0.08], négligeable | 96 paires |
| Clairière aux Racines, sans convention d'appariement : le bouquet complet contre le jeu de base — {"clairiere": true, "tapir_clairiere": true, "termitiere_clairiere": true} moins jeu par défaut | B3_SANS_APPARIEMENT | +0.20 arbres [+0.10 ; +0.30], négligeable | 1536 paires |

## tir-clairiere2-bouquet

24 déc. 2026 · historique · commit `36f1fe8` · `labo.py comparer --question Clairière aux Racines : le bouquet complet (Cœur, nouveau Tapir, nouvelle Termitière) contre le jeu de base --variante clairiere=true tapir_clairiere=true termitiere_clairiere=true --robuste --precision 0.05 --max-paires 1536 --budget-s 7200`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Clairière aux Racines : le bouquet complet (Cœur, nouveau Tapir, nouvelle Termitière) contre le jeu de base — {"clairiere": true, "tapir_clairiere": true, "termitiere_clairiere": true} moins jeu par défaut (objectif CONSERVATION_PURE) | B4_EXPERT | +0.06 arbres [-0.02 ; +0.14], négligeable | 1536 paires |
| Clairière aux Racines : le bouquet complet (Cœur, nouveau Tapir, nouvelle Termitière) contre le jeu de base — {"clairiere": true, "tapir_clairiere": true, "termitiere_clairiere": true} moins jeu par défaut | B4_EXPERT | -0.06 arbres [-0.16 ; +0.04], négligeable | 1536 paires |
| Clairière aux Racines : le bouquet complet (Cœur, nouveau Tapir, nouvelle Termitière) contre le jeu de base — {"clairiere": true, "tapir_clairiere": true, "termitiere_clairiere": true} moins jeu par défaut (objectif TRIOMPHE_PRIORITAIRE) | B4_EXPERT | +0.12 arbres [-0.01 ; +0.24], négligeable | 1536 paires |
| Clairière aux Racines : le bouquet complet (Cœur, nouveau Tapir, nouvelle Termitière) contre le jeu de base — {"clairiere": true, "tapir_clairiere": true, "termitiere_clairiere": true} moins jeu par défaut (objectif CONSERVATION_PURE) | B3_ATTENTIF | +0.46 arbres [+0.36 ; +0.55], négligeable | 1536 paires |
| Clairière aux Racines : le bouquet complet (Cœur, nouveau Tapir, nouvelle Termitière) contre le jeu de base — {"clairiere": true, "tapir_clairiere": true, "termitiere_clairiere": true} moins jeu par défaut | B3_ATTENTIF | +0.27 arbres [+0.17 ; +0.37], négligeable | 1536 paires |
| Clairière aux Racines : le bouquet complet (Cœur, nouveau Tapir, nouvelle Termitière) contre le jeu de base — {"clairiere": true, "tapir_clairiere": true, "termitiere_clairiere": true} moins jeu par défaut (objectif TRIOMPHE_PRIORITAIRE) | B3_ATTENTIF | +0.08 arbres [-0.02 ; +0.19], négligeable | 1536 paires |

## tir-clairiere-termitiere-sans-appariement

24 déc. 2026 · historique · commit `b1fc816` · `labo.py comparer --question Clairière aux Racines, sans convention d'appariement : la nouvelle Termitière contre l'ancienne --reference clairiere=true --variante clairiere=true termitiere_clairiere=true --avec-tuiles 16 --bots B4_SANS_APPARIEMENT,B3_SANS_APPARIEMENT --precision 0.15 --max-paires 768 --budget-s 7200`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Clairière aux Racines, sans convention d'appariement : la nouvelle Termitière contre l'ancienne — {"clairiere": true, "termitiere_clairiere": true} moins {"clairiere": true} (tables avec #16 La Termitière-Cathédrale) | B4_SANS_APPARIEMENT | +0.06 arbres [-0.03 ; +0.15], négligeable | 96 paires |
| Clairière aux Racines, sans convention d'appariement : la nouvelle Termitière contre l'ancienne — {"clairiere": true, "termitiere_clairiere": true} moins {"clairiere": true} (tables avec #16 La Termitière-Cathédrale) | B3_SANS_APPARIEMENT | +0.14 arbres [-0.05 ; +0.33], négligeable | 768 paires |

## tir-clairiere-temoin-trois-cases

24 déc. 2026 · historique · commit `7ce2938` · `labo.py comparer --question Clairière aux Racines, témoin : ouverture à partir de trois cases sombres, contre ouverture dès le Tour 1 --reference clairiere=true --variante clairiere=true clairiere_cases_sombres_min=3 --robuste --precision 0.15 --max-paires 768 --budget-s 7200`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Clairière aux Racines, témoin : ouverture à partir de trois cases sombres, contre ouverture dès le Tour 1 — {"clairiere": true, "clairiere_cases_sombres_min": 3} moins {"clairiere": true} (objectif CONSERVATION_PURE) | B4_EXPERT | -0.35 arbres [-0.48 ; -0.22], négligeable | 768 paires |
| Clairière aux Racines, témoin : ouverture à partir de trois cases sombres, contre ouverture dès le Tour 1 — {"clairiere": true, "clairiere_cases_sombres_min": 3} moins {"clairiere": true} | B4_EXPERT | -1.17 arbres [-1.41 ; -0.93], établi | 768 paires |
| Clairière aux Racines, témoin : ouverture à partir de trois cases sombres, contre ouverture dès le Tour 1 — {"clairiere": true, "clairiere_cases_sombres_min": 3} moins {"clairiere": true} (objectif TRIOMPHE_PRIORITAIRE) | B4_EXPERT | -1.41 arbres [-1.68 ; -1.14], établi | 768 paires |
| Clairière aux Racines, témoin : ouverture à partir de trois cases sombres, contre ouverture dès le Tour 1 — {"clairiere": true, "clairiere_cases_sombres_min": 3} moins {"clairiere": true} (objectif CONSERVATION_PURE) | B3_ATTENTIF | -0.44 arbres [-0.58 ; -0.30], négligeable | 768 paires |
| Clairière aux Racines, témoin : ouverture à partir de trois cases sombres, contre ouverture dès le Tour 1 — {"clairiere": true, "clairiere_cases_sombres_min": 3} moins {"clairiere": true} | B3_ATTENTIF | -0.46 arbres [-0.60 ; -0.32], négligeable | 768 paires |
| Clairière aux Racines, témoin : ouverture à partir de trois cases sombres, contre ouverture dès le Tour 1 — {"clairiere": true, "clairiere_cases_sombres_min": 3} moins {"clairiere": true} (objectif TRIOMPHE_PRIORITAIRE) | B3_ATTENTIF | -0.48 arbres [-0.63 ; -0.33], négligeable | 768 paires |

## tir-clairiere-temoin-marge-veilleurs

24 déc. 2026 · historique · commit `ab9e0f9` · `labo.py comparer --question Clairière aux Racines, témoin : marge de l'Éveil comptée en pions Veilleurs, contre Gardiens et Nids Enracinés --reference clairiere=true --variante clairiere=true eveil_marge_veilleurs=true --robuste --precision 0.15 --max-paires 768 --budget-s 7200`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Clairière aux Racines, témoin : marge de l'Éveil comptée en pions Veilleurs, contre Gardiens et Nids Enracinés — {"clairiere": true, "eveil_marge_veilleurs": true} moins {"clairiere": true} (objectif CONSERVATION_PURE) | B4_EXPERT | +0.01 arbres [-0.01 ; +0.03], négligeable | 96 paires |
| Clairière aux Racines, témoin : marge de l'Éveil comptée en pions Veilleurs, contre Gardiens et Nids Enracinés — {"clairiere": true, "eveil_marge_veilleurs": true} moins {"clairiere": true} | B4_EXPERT | +0.00 arbres [+0.00 ; +0.00], identique | 96 paires |
| Clairière aux Racines, témoin : marge de l'Éveil comptée en pions Veilleurs, contre Gardiens et Nids Enracinés — {"clairiere": true, "eveil_marge_veilleurs": true} moins {"clairiere": true} (objectif TRIOMPHE_PRIORITAIRE) | B4_EXPERT | +0.00 arbres [+0.00 ; +0.00], identique | 96 paires |
| Clairière aux Racines, témoin : marge de l'Éveil comptée en pions Veilleurs, contre Gardiens et Nids Enracinés — {"clairiere": true, "eveil_marge_veilleurs": true} moins {"clairiere": true} (objectif CONSERVATION_PURE) | B3_ATTENTIF | +0.00 arbres [+0.00 ; +0.00], identique | 96 paires |
| Clairière aux Racines, témoin : marge de l'Éveil comptée en pions Veilleurs, contre Gardiens et Nids Enracinés — {"clairiere": true, "eveil_marge_veilleurs": true} moins {"clairiere": true} | B3_ATTENTIF | +0.00 arbres [+0.00 ; +0.00], identique | 96 paires |
| Clairière aux Racines, témoin : marge de l'Éveil comptée en pions Veilleurs, contre Gardiens et Nids Enracinés — {"clairiere": true, "eveil_marge_veilleurs": true} moins {"clairiere": true} (objectif TRIOMPHE_PRIORITAIRE) | B3_ATTENTIF | +0.00 arbres [+0.00 ; +0.00], identique | 96 paires |

## tir-clairiere-tapir-sans-appariement

24 déc. 2026 · historique · commit `80515a0` · `labo.py comparer --question Clairière aux Racines, sans convention d'appariement : le nouveau Tapir contre l'ancien --reference clairiere=true --variante clairiere=true tapir_clairiere=true --avec-tuiles 07 --bots B4_SANS_APPARIEMENT,B3_SANS_APPARIEMENT --precision 0.15 --max-paires 768 --budget-s 7200`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Clairière aux Racines, sans convention d'appariement : le nouveau Tapir contre l'ancien — {"clairiere": true, "tapir_clairiere": true} moins {"clairiere": true} (tables avec #07 Le Tapir) | B4_SANS_APPARIEMENT | +0.03 arbres [-0.05 ; +0.12], négligeable | 96 paires |
| Clairière aux Racines, sans convention d'appariement : le nouveau Tapir contre l'ancien — {"clairiere": true, "tapir_clairiere": true} moins {"clairiere": true} (tables avec #07 Le Tapir) | B3_SANS_APPARIEMENT | +0.27 arbres [+0.15 ; +0.38], négligeable | 768 paires |

## tir-clairiere-pouvoir-termitiere

24 déc. 2026 · historique · commit `7261bba` · `labo.py comparer --question Clairière aux Racines : ce que vaut la nouvelle Termitière, pouvoir allumé contre pouvoir éteint --reference clairiere=true termitiere_clairiere=true neutralized_tiles=["#16"] --variante clairiere=true termitiere_clairiere=true --bots B4_EXPERT,B3_ATTENTIF --precision 0.15 --max-paires 768 --budget-s 7200`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Clairière aux Racines : ce que vaut la nouvelle Termitière, pouvoir allumé contre pouvoir éteint — {"clairiere": true, "termitiere_clairiere": true} moins {"clairiere": true, "neutralized_tiles": ["#16"], "termitiere_clairiere": true} | B4_EXPERT | -0.23 arbres [-0.61 ; +0.15], négligeable | 768 paires |
| Clairière aux Racines : ce que vaut la nouvelle Termitière, pouvoir allumé contre pouvoir éteint — {"clairiere": true, "termitiere_clairiere": true} moins {"clairiere": true, "neutralized_tiles": ["#16"], "termitiere_clairiere": true} | B3_ATTENTIF | -1.16 arbres [-1.48 ; -0.84], établi | 768 paires |

## tir-clairiere-pouvoir-tapir

24 déc. 2026 · historique · commit `b2b65f7` · `labo.py comparer --question Clairière aux Racines : ce que vaut le nouveau Tapir, pouvoir allumé contre pouvoir éteint --reference clairiere=true tapir_clairiere=true neutralized_tiles=["#07"] --variante clairiere=true tapir_clairiere=true --bots B4_EXPERT,B3_ATTENTIF --precision 0.15 --max-paires 768 --budget-s 7200`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Clairière aux Racines : ce que vaut le nouveau Tapir, pouvoir allumé contre pouvoir éteint — {"clairiere": true, "tapir_clairiere": true} moins {"clairiere": true, "neutralized_tiles": ["#07"], "tapir_clairiere": true} | B4_EXPERT | -0.07 arbres [-0.23 ; +0.09], négligeable | 768 paires |
| Clairière aux Racines : ce que vaut le nouveau Tapir, pouvoir allumé contre pouvoir éteint — {"clairiere": true, "tapir_clairiere": true} moins {"clairiere": true, "neutralized_tiles": ["#07"], "tapir_clairiere": true} | B3_ATTENTIF | -0.45 arbres [-0.64 ; -0.26], négligeable | 768 paires |

## tir-clairiere-nouvelle-termitiere

24 déc. 2026 · historique · commit `146e73c` · `labo.py comparer --question Clairière aux Racines : la nouvelle Termitière contre l'ancienne, sous le nouveau Cœur --reference clairiere=true --variante clairiere=true termitiere_clairiere=true --avec-tuiles 16 --bots B4_EXPERT,B3_ATTENTIF --objectifs trois --precision 0.15 --max-paires 768 --budget-s 7200`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Clairière aux Racines : la nouvelle Termitière contre l'ancienne, sous le nouveau Cœur — {"clairiere": true, "termitiere_clairiere": true} moins {"clairiere": true} (tables avec #16 La Termitière-Cathédrale) (objectif CONSERVATION_PURE) | B4_EXPERT | -0.01 arbres [-0.13 ; +0.11], négligeable | 768 paires |
| Clairière aux Racines : la nouvelle Termitière contre l'ancienne, sous le nouveau Cœur — {"clairiere": true, "termitiere_clairiere": true} moins {"clairiere": true} (tables avec #16 La Termitière-Cathédrale) | B4_EXPERT | -0.07 arbres [-0.22 ; +0.08], négligeable | 384 paires |
| Clairière aux Racines : la nouvelle Termitière contre l'ancienne, sous le nouveau Cœur — {"clairiere": true, "termitiere_clairiere": true} moins {"clairiere": true} (tables avec #16 La Termitière-Cathédrale) (objectif TRIOMPHE_PRIORITAIRE) | B4_EXPERT | -0.06 arbres [-0.18 ; +0.05], négligeable | 96 paires |
| Clairière aux Racines : la nouvelle Termitière contre l'ancienne, sous le nouveau Cœur — {"clairiere": true, "termitiere_clairiere": true} moins {"clairiere": true} (tables avec #16 La Termitière-Cathédrale) (objectif CONSERVATION_PURE) | B3_ATTENTIF | +0.41 arbres [+0.23 ; +0.59], négligeable | 768 paires |
| Clairière aux Racines : la nouvelle Termitière contre l'ancienne, sous le nouveau Cœur — {"clairiere": true, "termitiere_clairiere": true} moins {"clairiere": true} (tables avec #16 La Termitière-Cathédrale) | B3_ATTENTIF | +0.29 arbres [+0.10 ; +0.48], négligeable | 768 paires |
| Clairière aux Racines : la nouvelle Termitière contre l'ancienne, sous le nouveau Cœur — {"clairiere": true, "termitiere_clairiere": true} moins {"clairiere": true} (tables avec #16 La Termitière-Cathédrale) (objectif TRIOMPHE_PRIORITAIRE) | B3_ATTENTIF | -0.01 arbres [-0.20 ; +0.18], négligeable | 768 paires |

## tir-clairiere-nouveau-tapir

24 déc. 2026 · historique · commit `058b0ed` · `labo.py comparer --question Clairière aux Racines : le nouveau Tapir contre l'ancien, sous le nouveau Cœur --reference clairiere=true --variante clairiere=true tapir_clairiere=true --avec-tuiles 07 --bots B4_EXPERT,B3_ATTENTIF --objectifs trois --precision 0.15 --max-paires 768 --budget-s 7200`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Clairière aux Racines : le nouveau Tapir contre l'ancien, sous le nouveau Cœur — {"clairiere": true, "tapir_clairiere": true} moins {"clairiere": true} (tables avec #07 Le Tapir) (objectif CONSERVATION_PURE) | B4_EXPERT | -0.01 arbres [-0.10 ; +0.09], négligeable | 768 paires |
| Clairière aux Racines : le nouveau Tapir contre l'ancien, sous le nouveau Cœur — {"clairiere": true, "tapir_clairiere": true} moins {"clairiere": true} (tables avec #07 Le Tapir) | B4_EXPERT | +0.14 arbres [-0.01 ; +0.28], négligeable | 192 paires |
| Clairière aux Racines : le nouveau Tapir contre l'ancien, sous le nouveau Cœur — {"clairiere": true, "tapir_clairiere": true} moins {"clairiere": true} (tables avec #07 Le Tapir) (objectif TRIOMPHE_PRIORITAIRE) | B4_EXPERT | -0.01 arbres [-0.12 ; +0.10], négligeable | 384 paires |
| Clairière aux Racines : le nouveau Tapir contre l'ancien, sous le nouveau Cœur — {"clairiere": true, "tapir_clairiere": true} moins {"clairiere": true} (tables avec #07 Le Tapir) (objectif CONSERVATION_PURE) | B3_ATTENTIF | +0.20 arbres [+0.06 ; +0.34], négligeable | 768 paires |
| Clairière aux Racines : le nouveau Tapir contre l'ancien, sous le nouveau Cœur — {"clairiere": true, "tapir_clairiere": true} moins {"clairiere": true} (tables avec #07 Le Tapir) | B3_ATTENTIF | +0.25 arbres [+0.11 ; +0.38], négligeable | 768 paires |
| Clairière aux Racines : le nouveau Tapir contre l'ancien, sous le nouveau Cœur — {"clairiere": true, "tapir_clairiere": true} moins {"clairiere": true} (tables avec #07 Le Tapir) (objectif TRIOMPHE_PRIORITAIRE) | B3_ATTENTIF | +0.24 arbres [+0.11 ; +0.37], négligeable | 768 paires |

## tir-clairiere-coeur-sans-appariement

24 déc. 2026 · historique · commit `ecfd88b` · `labo.py comparer --question Clairière aux Racines, sans convention d'appariement : le nouveau Cœur seul, toutes tables --variante clairiere=true --bots B4_SANS_APPARIEMENT,B3_SANS_APPARIEMENT --precision 0.15 --max-paires 768 --budget-s 7200`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Clairière aux Racines, sans convention d'appariement : le nouveau Cœur seul, toutes tables — {"clairiere": true} moins jeu par défaut | B4_SANS_APPARIEMENT | +0.15 arbres [+0.01 ; +0.29], négligeable | 192 paires |
| Clairière aux Racines, sans convention d'appariement : le nouveau Cœur seul, toutes tables — {"clairiere": true} moins jeu par défaut | B3_SANS_APPARIEMENT | +0.35 arbres [+0.23 ; +0.46], négligeable | 768 paires |

## tir-clairiere-coeur-85-tables

24 déc. 2026 · historique · commit `996505e` · `labo.py comparer --question Clairière aux Racines : le nouveau Cœur seul, sur les tables où ni le Tapir ni la Termitière ne siègent --variante clairiere=true --sans-tuiles 07,16 --bots B4_EXPERT,B3_ATTENTIF --objectifs trois --precision 0.15 --max-paires 768 --budget-s 7200`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Clairière aux Racines : le nouveau Cœur seul, sur les tables où ni le Tapir ni la Termitière ne siègent — {"clairiere": true} moins jeu par défaut (tables sans #07 Le Tapir, #16 La Termitière-Cathédrale) (objectif CONSERVATION_PURE) | B4_EXPERT | +0.01 arbres [-0.01 ; +0.03], négligeable | 96 paires |
| Clairière aux Racines : le nouveau Cœur seul, sur les tables où ni le Tapir ni la Termitière ne siègent — {"clairiere": true} moins jeu par défaut (tables sans #07 Le Tapir, #16 La Termitière-Cathédrale) | B4_EXPERT | +0.45 arbres [+0.28 ; +0.62], négligeable | 768 paires |
| Clairière aux Racines : le nouveau Cœur seul, sur les tables où ni le Tapir ni la Termitière ne siègent — {"clairiere": true} moins jeu par défaut (tables sans #07 Le Tapir, #16 La Termitière-Cathédrale) (objectif TRIOMPHE_PRIORITAIRE) | B4_EXPERT | +0.12 arbres [+0.00 ; +0.25], négligeable | 768 paires |
| Clairière aux Racines : le nouveau Cœur seul, sur les tables où ni le Tapir ni la Termitière ne siègent — {"clairiere": true} moins jeu par défaut (tables sans #07 Le Tapir, #16 La Termitière-Cathédrale) (objectif CONSERVATION_PURE) | B3_ATTENTIF | +0.26 arbres [+0.12 ; +0.40], négligeable | 96 paires |
| Clairière aux Racines : le nouveau Cœur seul, sur les tables où ni le Tapir ni la Termitière ne siègent — {"clairiere": true} moins jeu par défaut (tables sans #07 Le Tapir, #16 La Termitière-Cathédrale) | B3_ATTENTIF | +0.08 arbres [-0.01 ; +0.17], négligeable | 96 paires |
| Clairière aux Racines : le nouveau Cœur seul, sur les tables où ni le Tapir ni la Termitière ne siègent — {"clairiere": true} moins jeu par défaut (tables sans #07 Le Tapir, #16 La Termitière-Cathédrale) (objectif TRIOMPHE_PRIORITAIRE) | B3_ATTENTIF | -0.07 arbres [-0.21 ; +0.06], négligeable | 96 paires |

## tir-clairiere-coeur-85-sans-appariement

24 déc. 2026 · historique · commit `b9bd1a8` · `labo.py comparer --question Clairière aux Racines, sans convention d'appariement : le nouveau Cœur seul, tables sans Tapir ni Termitière --variante clairiere=true --sans-tuiles 07,16 --bots B4_SANS_APPARIEMENT,B3_SANS_APPARIEMENT --precision 0.15 --max-paires 768 --budget-s 7200`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Clairière aux Racines, sans convention d'appariement : le nouveau Cœur seul, tables sans Tapir ni Termitière — {"clairiere": true} moins jeu par défaut (tables sans #07 Le Tapir, #16 La Termitière-Cathédrale) | B4_SANS_APPARIEMENT | +0.12 arbres [-0.02 ; +0.25], négligeable | 192 paires |
| Clairière aux Racines, sans convention d'appariement : le nouveau Cœur seul, tables sans Tapir ni Termitière — {"clairiere": true} moins jeu par défaut (tables sans #07 Le Tapir, #16 La Termitière-Cathédrale) | B3_SANS_APPARIEMENT | +0.44 arbres [+0.30 ; +0.58], négligeable | 768 paires |

## tir-clairiere-coeur

24 déc. 2026 · historique · commit `c3657af` · `labo.py comparer --question Clairière aux Racines : le nouveau Cœur seul contre le jeu de base, toutes tables --variante clairiere=true --robuste --precision 0.15 --max-paires 768 --budget-s 7200`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Clairière aux Racines : le nouveau Cœur seul contre le jeu de base, toutes tables — {"clairiere": true} moins jeu par défaut (objectif CONSERVATION_PURE) | B4_EXPERT | +0.01 arbres [-0.04 ; +0.07], négligeable | 96 paires |
| Clairière aux Racines : le nouveau Cœur seul contre le jeu de base, toutes tables — {"clairiere": true} moins jeu par défaut | B4_EXPERT | +0.36 arbres [+0.20 ; +0.52], négligeable | 768 paires |
| Clairière aux Racines : le nouveau Cœur seul contre le jeu de base, toutes tables — {"clairiere": true} moins jeu par défaut (objectif TRIOMPHE_PRIORITAIRE) | B4_EXPERT | +0.11 arbres [-0.02 ; +0.23], négligeable | 768 paires |
| Clairière aux Racines : le nouveau Cœur seul contre le jeu de base, toutes tables — {"clairiere": true} moins jeu par défaut (objectif CONSERVATION_PURE) | B3_ATTENTIF | +0.25 arbres [+0.14 ; +0.36], négligeable | 192 paires |
| Clairière aux Racines : le nouveau Cœur seul contre le jeu de base, toutes tables — {"clairiere": true} moins jeu par défaut | B3_ATTENTIF | +0.31 arbres [+0.20 ; +0.42], négligeable | 768 paires |
| Clairière aux Racines : le nouveau Cœur seul contre le jeu de base, toutes tables — {"clairiere": true} moins jeu par défaut (objectif TRIOMPHE_PRIORITAIRE) | B3_ATTENTIF | +0.02 arbres [-0.11 ; +0.15], négligeable | 192 paires |

## tir-clairiere-bouquet-sans-appariement

24 déc. 2026 · historique · commit `a53e0da` · `labo.py comparer --question Clairière aux Racines, sans convention d'appariement : le bouquet complet contre le jeu de base --variante clairiere=true tapir_clairiere=true termitiere_clairiere=true --bots B4_SANS_APPARIEMENT,B3_SANS_APPARIEMENT --precision 0.15 --max-paires 768 --budget-s 7200`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Clairière aux Racines, sans convention d'appariement : le bouquet complet contre le jeu de base — {"clairiere": true, "tapir_clairiere": true, "termitiere_clairiere": true} moins jeu par défaut | B4_SANS_APPARIEMENT | +0.18 arbres [+0.03 ; +0.32], négligeable | 192 paires |
| Clairière aux Racines, sans convention d'appariement : le bouquet complet contre le jeu de base — {"clairiere": true, "tapir_clairiere": true, "termitiere_clairiere": true} moins jeu par défaut | B3_SANS_APPARIEMENT | +0.48 arbres [+0.32 ; +0.64], négligeable | 768 paires |

## tir-clairiere-bouquet

24 déc. 2026 · historique · commit `f5a624c` · `labo.py comparer --question Clairière aux Racines : le bouquet complet (Cœur, nouveau Tapir, nouvelle Termitière) contre le jeu de base --variante clairiere=true tapir_clairiere=true termitiere_clairiere=true --robuste --precision 0.15 --max-paires 768 --budget-s 7200`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Clairière aux Racines : le bouquet complet (Cœur, nouveau Tapir, nouvelle Termitière) contre le jeu de base — {"clairiere": true, "tapir_clairiere": true, "termitiere_clairiere": true} moins jeu par défaut (objectif CONSERVATION_PURE) | B4_EXPERT | +0.07 arbres [-0.03 ; +0.17], négligeable | 768 paires |
| Clairière aux Racines : le bouquet complet (Cœur, nouveau Tapir, nouvelle Termitière) contre le jeu de base — {"clairiere": true, "tapir_clairiere": true, "termitiere_clairiere": true} moins jeu par défaut | B4_EXPERT | +0.34 arbres [+0.16 ; +0.51], négligeable | 768 paires |
| Clairière aux Racines : le bouquet complet (Cœur, nouveau Tapir, nouvelle Termitière) contre le jeu de base — {"clairiere": true, "tapir_clairiere": true, "termitiere_clairiere": true} moins jeu par défaut (objectif TRIOMPHE_PRIORITAIRE) | B4_EXPERT | +0.06 arbres [-0.08 ; +0.19], négligeable | 768 paires |
| Clairière aux Racines : le bouquet complet (Cœur, nouveau Tapir, nouvelle Termitière) contre le jeu de base — {"clairiere": true, "tapir_clairiere": true, "termitiere_clairiere": true} moins jeu par défaut (objectif CONSERVATION_PURE) | B3_ATTENTIF | +0.44 arbres [+0.33 ; +0.56], négligeable | 768 paires |
| Clairière aux Racines : le bouquet complet (Cœur, nouveau Tapir, nouvelle Termitière) contre le jeu de base — {"clairiere": true, "tapir_clairiere": true, "termitiere_clairiere": true} moins jeu par défaut | B3_ATTENTIF | +0.52 arbres [+0.36 ; +0.68], négligeable | 768 paires |
| Clairière aux Racines : le bouquet complet (Cœur, nouveau Tapir, nouvelle Termitière) contre le jeu de base — {"clairiere": true, "tapir_clairiere": true, "termitiere_clairiere": true} moins jeu par défaut (objectif TRIOMPHE_PRIORITAIRE) | B3_ATTENTIF | +0.09 arbres [-0.05 ; +0.23], négligeable | 768 paires |

## tir-campagne-clairiere-c

24 déc. 2026 · historique · commit `396044c` · `labo.py pretir --taille full --etapes synergies,usages --etiquette clairiere`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Interaction #22 Le Rêve de l'Activiste × #23 Le Rêve de la Cheffe : les deux pouvoirs ensemble, moins chacun seul | B3_ATTENTIF | -2.23 arbres [-3.01 ; -1.45], établi | 192 blocs |
| Interaction #14 Le Téju × #17 Le Bivouac des Légionnaires : les deux pouvoirs ensemble, moins chacun seul | B3_ATTENTIF | +0.31 arbres [-0.01 ; +0.63], négligeable | 192 blocs |
| Interaction #06 L'Iguane vert × #18 Le Guêpier des Hautes Cimes : les deux pouvoirs ensemble, moins chacun seul | B3_ATTENTIF | -1.08 arbres [-1.71 ; -0.45], établi | 192 blocs |
| Interaction #06 L'Iguane vert × #17 Le Bivouac des Légionnaires : les deux pouvoirs ensemble, moins chacun seul | B3_ATTENTIF | -1.18 arbres [-1.85 ; -0.52], établi | 192 blocs |
| Interaction #04 La Harpie féroce × #06 L'Iguane vert : les deux pouvoirs ensemble, moins chacun seul | B3_ATTENTIF | -1.05 arbres [-1.76 ; -0.34], établi | 192 blocs |
| Interaction #09 L'Anaconda vert × #21 Le Rêve de la Guerrière : les deux pouvoirs ensemble, moins chacun seul | B3_ATTENTIF | -0.22 arbres [-0.68 ; +0.24], négligeable | 192 blocs |
| Interaction #09 L'Anaconda vert × #22 Le Rêve de l'Activiste : les deux pouvoirs ensemble, moins chacun seul | B3_ATTENTIF | -0.60 arbres [-1.15 ; -0.04], établi | 192 blocs |
| Interaction #04 La Harpie féroce × #21 Le Rêve de la Guerrière : les deux pouvoirs ensemble, moins chacun seul | B3_ATTENTIF | -0.69 arbres [-1.48 ; +0.10], non établi | 192 blocs |
| Interaction #06 L'Iguane vert × #16 La Termitière-Cathédrale : les deux pouvoirs ensemble, moins chacun seul | B3_ATTENTIF | -1.12 arbres [-1.83 ; -0.42], établi | 192 blocs |
| Interaction #07 Le Tapir × #08 Le Boto : les deux pouvoirs ensemble, moins chacun seul | B3_ATTENTIF | -0.66 arbres [-1.29 ; -0.02], établi | 192 blocs |
| Interaction #02 Le Jaguar × #16 La Termitière-Cathédrale : les deux pouvoirs ensemble, moins chacun seul | B3_ATTENTIF | -0.31 arbres [-1.07 ; +0.45], non établi | 192 blocs |
| Interaction #09 L'Anaconda vert × #19 La Ruche des Mélipones : les deux pouvoirs ensemble, moins chacun seul | B3_ATTENTIF | +0.15 arbres [-0.51 ; +0.81], négligeable | 192 blocs |
| Tous les pouvoirs d'une table : valeur de tous les pouvoirs | B3_ATTENTIF | +7.16 arbres [+6.88 ; +7.44], établi | 1728 blocs |
| Tous les pouvoirs d'une table : somme des valeurs de chacun | B3_ATTENTIF | +2.78 arbres [+2.07 ; +3.49], établi | 1728 blocs |
| Tous les pouvoirs d'une table : somme moins ensemble | B3_ATTENTIF | -4.38 arbres [-5.00 ; -3.76], établi | 1728 blocs |
| Interaction #06 L'Iguane vert × #23 Le Rêve de la Cheffe : les deux pouvoirs ensemble, moins chacun seul | B4_EXPERT | -0.05 arbres [-0.55 ; +0.45], négligeable | 96 blocs |
| Interaction #22 Le Rêve de l'Activiste × #30 Le Tisseur de Lucioles : les deux pouvoirs ensemble, moins chacun seul | B4_EXPERT | -0.11 arbres [-0.99 ; +0.76], négligeable | 96 blocs |
| Interaction #04 La Harpie féroce × #22 Le Rêve de l'Activiste : les deux pouvoirs ensemble, moins chacun seul | B4_EXPERT | +0.02 arbres [-0.63 ; +0.67], négligeable | 96 blocs |
| Interaction #18 Le Guêpier des Hautes Cimes × #30 Le Tisseur de Lucioles : les deux pouvoirs ensemble, moins chacun seul | B4_EXPERT | +0.04 arbres [-0.55 ; +0.63], négligeable | 96 blocs |
| Interaction #05 Le Toucan toco × #18 Le Guêpier des Hautes Cimes : les deux pouvoirs ensemble, moins chacun seul | B4_EXPERT | +0.15 arbres [-0.48 ; +0.78], négligeable | 96 blocs |
| Interaction #18 Le Guêpier des Hautes Cimes × #28 Le Siffleur des Brumes : les deux pouvoirs ensemble, moins chacun seul | B4_EXPERT | -0.44 arbres [-1.65 ; +0.78], non établi | 96 blocs |
| Tous les pouvoirs d'une table : valeur de tous les pouvoirs | B4_EXPERT | +2.34 arbres [+1.82 ; +2.86], établi | 576 blocs |
| Tous les pouvoirs d'une table : somme des valeurs de chacun | B4_EXPERT | +3.77 arbres [+2.08 ; +5.46], établi | 576 blocs |
| Tous les pouvoirs d'une table : somme moins ensemble | B4_EXPERT | +1.43 arbres [-0.02 ; +2.88], non établi | 576 blocs |
| Perte de la table privée d'un usage : aucun chantier : plus rien ne se construit | B3_ATTENTIF | +11.64 arbres [+10.99 ; +12.29], établi | 384 blocs |
| Perte de la table privée d'un usage : aucun Gardien construit | B3_ATTENTIF | +0.09 arbres [-0.41 ; +0.59], non établi | 384 blocs |
| Perte de la table privée d'un usage : aucun Rêve construit | B3_ATTENTIF | +4.66 arbres [+4.11 ; +5.20], établi | 384 blocs |
| Perte de la table privée d'un usage : aucun Nid construit | B3_ATTENTIF | +0.63 arbres [+0.18 ; +1.08], établi | 384 blocs |
| Perte de la table privée d'un usage : on ne construit que des Gardiens | B3_ATTENTIF | +5.79 arbres [+5.15 ; +6.43], établi | 384 blocs |
| Perte de la table privée d'un usage : on ne construit que des Rêves | B3_ATTENTIF | +0.57 arbres [-0.11 ; +1.25], non établi | 384 blocs |

… et 36 autres mesures, dans `fiches/tir-campagne-clairiere-c.jsonl`.

## tir-campagne-clairiere-a

24 déc. 2026 · historique · commit `0abc606` · `labo.py pretir --taille full --etapes campagne,chance,enjeux,causes --etiquette clairiere`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Sonde P1_DIFFICILE_2_3 : DIFFICILE_2_3 moins NORMAL_1_2, score officiel |  | -9.03 points de forêt [-11.06 ; -7.00], établi | 64 paires |
| Sonde P1_BARE_FOREST_NORMAL : BARE_FOREST_NORMAL moins NORMAL_1_2, score officiel |  | -14.14 points de forêt [-17.11 ; -11.18], établi | 64 paires |
| Sonde P1_BARE_FOREST_DIFFICILE : BARE_FOREST_DIFFICILE moins DIFFICILE_2_3, score officiel |  | -14.04 points de forêt [-17.31 ; -10.77], établi | 64 paires |
| Sonde P2_NO_TRIOMPHE_7T : NO_TRIOMPHE_7T moins BOTH_ENABLED, score officiel |  | -0.42 points de forêt [-2.23 ; +1.40], non établi | 64 paires |
| Sonde P2_SPRINTEUR_BOTH : SPRINTEUR_BOTH moins BOTH_ENABLED, score officiel |  | -7.89 points de forêt [-11.58 ; -4.20], établi | 64 paires |
| Sonde P2_B3_CONSERVATION_NORMAL : B3_CONSERVATION_NORMAL moins BOTH_ENABLED, score officiel |  | +1.39 points de forêt [-0.08 ; +2.86], non établi | 64 paires |
| Sonde P2_B3_PRIORITE_TRIOMPHE_NORMAL : B3_PRIORITE_TRIOMPHE_NORMAL moins BOTH_ENABLED, score officiel |  | -0.76 points de forêt [-2.28 ; +0.75], non établi | 64 paires |
| Sonde P2_B3_CONSERVATION_DIFFICILE : B3_CONSERVATION_DIFFICILE moins BOTH_ENABLED_DIFFICILE, score officiel |  | +0.57 points de forêt [-0.18 ; +1.32], non établi | 64 paires |
| Sonde P2_B3_PRIORITE_TRIOMPHE_DIFFICILE : B3_PRIORITE_TRIOMPHE_DIFFICILE moins BOTH_ENABLED_DIFFICILE, score officiel |  | -1.22 points de forêt [-2.64 ; +0.20], non établi | 64 paires |
| Sonde P3_B3_BLIND_W2 : B3_BLIND_W2 moins B3_DIRECT_ONLY_W2, score officiel |  | -6.04 points de forêt [-8.31 ; -3.77], établi | 64 paires |
| Sonde P3_B3_SINGLE_CONFIRM_W2 : B3_SINGLE_CONFIRM_W2 moins B3_DIRECT_ONLY_W2, score officiel |  | +2.17 points de forêt [+0.50 ; +3.84], établi | 64 paires |
| Sonde P3_B4_BLIND_W2 : B4_BLIND_W2 moins B4_DIRECT_ONLY_W2, score officiel |  | -3.23 points de forêt [-5.80 ; -0.65], établi | 64 paires |
| Sonde P3_B4_SINGLE_CONFIRM_W2 : B4_SINGLE_CONFIRM_W2 moins B4_DIRECT_ONLY_W2, score officiel |  | +4.98 points de forêt [+1.91 ; +8.05], établi | 64 paires |
| Sonde P4_FORBID_INFILTRER : FORBID_INFILTRER moins ALLOW_INFILTRER, score officiel |  | -2.07 points de forêt [-5.27 ; +1.13], non établi | 64 paires |
| Sonde P5_NO_TAMBOUR : NO_TAMBOUR moins WITH_TAMBOUR, score officiel |  | -10.96 points de forêt [-13.91 ; -8.02], établi | 49 paires |
| Sonde P5_B4_NO_TAMBOUR : B4_NO_TAMBOUR moins B4_WITH_TAMBOUR, score officiel |  | -7.17 points de forêt [-11.05 ; -3.29], établi | 49 paires |
| Sonde P6_UNDIFF_MACHINES : UNDIFF_MACHINES moins DIFF_MACHINES, score officiel |  | +3.77 points de forêt [+2.21 ; +5.33], établi | 64 paires |
| Pouvoir de la tuile #01 Le Caïman noir : tuile normale moins pouvoir éteint, score au Tour 7, difficulté NORMAL | B3_ATTENTIF | +0.03 points de forêt [-0.11 ; +0.16], non établi | 512 paires |
| Pouvoir de la tuile #01 Le Caïman noir : tuile normale moins pouvoir éteint, score au Tour 7, difficulté NORMAL | B4_EXPERT | +0.80 points de forêt [-3.91 ; +5.50], non établi | 128 paires |
| Pouvoir de la tuile #02 Le Jaguar : tuile normale moins pouvoir éteint, score au Tour 7, difficulté NORMAL | B3_ATTENTIF | +2.50 points de forêt [+1.37 ; +3.63], établi | 512 paires |
| Pouvoir de la tuile #02 Le Jaguar : tuile normale moins pouvoir éteint, score au Tour 7, difficulté NORMAL | B4_EXPERT | -0.03 points de forêt [-0.83 ; +0.78], non établi | 128 paires |
| Pouvoir de la tuile #03 L'Atèle : tuile normale moins pouvoir éteint, score au Tour 7, difficulté NORMAL | B3_ATTENTIF | +0.04 points de forêt [-0.08 ; +0.16], non établi | 512 paires |
| Pouvoir de la tuile #03 L'Atèle : tuile normale moins pouvoir éteint, score au Tour 7, difficulté NORMAL | B4_EXPERT | +0.09 points de forêt [-0.94 ; +1.13], non établi | 128 paires |
| Pouvoir de la tuile #04 La Harpie féroce : tuile normale moins pouvoir éteint, score au Tour 7, difficulté NORMAL | B3_ATTENTIF | +4.33 points de forêt [+3.18 ; +5.47], établi | 512 paires |
| Pouvoir de la tuile #04 La Harpie féroce : tuile normale moins pouvoir éteint, score au Tour 7, difficulté NORMAL | B4_EXPERT | +0.79 points de forêt [-0.14 ; +1.72], non établi | 128 paires |
| Pouvoir de la tuile #05 Le Toucan toco : tuile normale moins pouvoir éteint, score au Tour 7, difficulté NORMAL | B3_ATTENTIF | +0.18 points de forêt [-0.11 ; +0.47], non établi | 512 paires |
| Pouvoir de la tuile #05 Le Toucan toco : tuile normale moins pouvoir éteint, score au Tour 7, difficulté NORMAL | B4_EXPERT | +0.14 points de forêt [-11.82 ; +12.09], non établi | 128 paires |
| Pouvoir de la tuile #06 L'Iguane vert : tuile normale moins pouvoir éteint, score au Tour 7, difficulté NORMAL | B3_ATTENTIF | +3.37 points de forêt [+2.28 ; +4.46], établi | 512 paires |
| Pouvoir de la tuile #06 L'Iguane vert : tuile normale moins pouvoir éteint, score au Tour 7, difficulté NORMAL | B4_EXPERT | +0.54 points de forêt [-2.17 ; +3.25], non établi | 128 paires |
| Pouvoir de la tuile #07 Le Tapir : tuile normale moins pouvoir éteint, score au Tour 7, difficulté NORMAL | B3_ATTENTIF | -1.00 points de forêt [-1.85 ; -0.15], établi | 512 paires |

… et 156 autres mesures, dans `fiches/tir-campagne-clairiere-a.jsonl`.

## tir-banc-v4-fusion-rc5

24 déc. 2026 · historique · commit `d6fccb2` · `labo.py banc --taille complet --etiquette fusion-rc5`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Score au banc commun | B0_UNIFORME | 17.95 arbres [17.34 ; 18.57], descriptif | 394 parties |
| Score au banc commun | B1_DEBUTANT | 20.34 arbres [19.69 ; 20.99], descriptif | 394 parties |
| Score au banc commun | B2_FAMILIAL | 21.97 arbres [21.25 ; 22.69], descriptif | 394 parties |
| Score au banc commun | B3_ATTENTIF | 35.37 arbres [34.46 ; 36.27], descriptif | 394 parties |
| Score au banc commun | B4_EXPERT | 35.79 arbres [34.77 ; 36.82], descriptif | 394 parties |
| Score au banc commun | B5_QUASI_OPTIMAL | 35.78 arbres [34.77 ; 36.79], descriptif | 394 parties |

## tir-banc-jeu-adopte

24 déc. 2026 · historique · commit `3045024` · `labo.py banc --taille court`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Score au banc commun | B0_UNIFORME | 17.11 arbres [15.70 ; 18.53], descriptif | 96 parties |
| Score au banc commun | B1_DEBUTANT | 18.64 arbres [17.25 ; 20.02], descriptif | 96 parties |
| Score au banc commun | B2_FAMILIAL | 20.82 arbres [19.28 ; 22.36], descriptif | 96 parties |
| Score au banc commun | B3_ATTENTIF | 34.16 arbres [32.21 ; 36.11], descriptif | 96 parties |
| Score au banc commun | B4_EXPERT | 33.90 arbres [31.56 ; 36.23], descriptif | 96 parties |
| Score au banc commun | B5_QUASI_OPTIMAL | 33.42 arbres [31.25 ; 35.58], descriptif | 96 parties |

## tir-banc-complet-jeu-adopte

24 déc. 2026 · historique · commit `a0cddfb` · `labo.py banc --taille complet`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Score au banc commun | B0_UNIFORME | 17.97 arbres [17.35 ; 18.58], descriptif | 394 parties |
| Score au banc commun | B1_DEBUTANT | 20.34 arbres [19.69 ; 20.99], descriptif | 394 parties |
| Score au banc commun | B2_FAMILIAL | 21.97 arbres [21.25 ; 22.69], descriptif | 394 parties |
| Score au banc commun | B3_ATTENTIF | 35.77 arbres [34.85 ; 36.70], descriptif | 394 parties |
| Score au banc commun | B4_EXPERT | 35.76 arbres [34.74 ; 36.77], descriptif | 394 parties |
| Score au banc commun | B5_QUASI_OPTIMAL | 35.69 arbres [34.68 ; 36.71], descriptif | 394 parties |

## pre-tir-full-9ece71d

24 déc. 2026 · historique · commit `9ece71d` · `labo.py pretir --taille full`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Score au banc commun | B0_UNIFORME | 17.95 arbres [17.34 ; 18.57], descriptif | 394 parties |
| Score au banc commun | B1_DEBUTANT | 20.34 arbres [19.69 ; 20.99], descriptif | 394 parties |
| Score au banc commun | B2_FAMILIAL | 21.97 arbres [21.25 ; 22.69], descriptif | 394 parties |
| Score au banc commun | B3_ATTENTIF | 35.37 arbres [34.46 ; 36.27], descriptif | 394 parties |
| Score au banc commun | B4_EXPERT | 35.79 arbres [34.77 ; 36.82], descriptif | 394 parties |
| Score au banc commun | B5_QUASI_OPTIMAL | 35.78 arbres [34.77 ; 36.79], descriptif | 394 parties |
| Pouvoir de la tuile #01 Le Caïman noir | B3_ATTENTIF | +0.06 arbres [-0.04 ; +0.15], négligeable | 384 paires |
| Pouvoir de la tuile #02 Le Jaguar | B3_ATTENTIF | +0.64 arbres [+0.23 ; +1.06], établi | 384 paires |
| Pouvoir de la tuile #03 L'Atèle | B3_ATTENTIF | -0.04 arbres [-0.11 ; +0.02], négligeable | 384 paires |
| Pouvoir de la tuile #04 La Harpie féroce | B3_ATTENTIF | +2.08 arbres [+1.64 ; +2.52], établi | 384 paires |
| Pouvoir de la tuile #05 Le Toucan toco | B3_ATTENTIF | +0.07 arbres [-0.01 ; +0.15], négligeable | 384 paires |
| Pouvoir de la tuile #06 L'Iguane vert | B3_ATTENTIF | +0.98 arbres [+0.60 ; +1.36], établi | 384 paires |
| Pouvoir de la tuile #07 Le Tapir | B3_ATTENTIF | -0.45 arbres [-0.76 ; -0.15], négligeable | 384 paires |
| Pouvoir de la tuile #08 Le Boto | B3_ATTENTIF | +0.60 arbres [+0.28 ; +0.93], négligeable | 384 paires |
| Pouvoir de la tuile #09 L'Anaconda vert | B3_ATTENTIF | +0.03 arbres [-0.25 ; +0.30], négligeable | 384 paires |
| Pouvoir de la tuile #10 La Matamata | B3_ATTENTIF | -0.04 arbres [-0.27 ; +0.18], négligeable | 384 paires |
| Pouvoir de la tuile #11 L'Ara rouge | B3_ATTENTIF | +0.03 arbres [-0.13 ; +0.20], négligeable | 384 paires |
| Pouvoir de la tuile #12 L'Ibijau | B3_ATTENTIF | -0.04 arbres [-0.24 ; +0.16], négligeable | 384 paires |
| Pouvoir de la tuile #13 Le Tamanoir | B3_ATTENTIF | +0.14 arbres [+0.01 ; +0.27], négligeable | 384 paires |
| Pouvoir de la tuile #14 Le Téju | B3_ATTENTIF | -0.01 arbres [-0.11 ; +0.10], négligeable | 384 paires |
| Pouvoir de la tuile #15 Le Colibri | B3_ATTENTIF | -0.20 arbres [-0.30 ; -0.09], négligeable | 384 paires |
| Pouvoir de la tuile #16 La Termitière-Cathédrale | B3_ATTENTIF | -1.24 arbres [-1.74 ; -0.74], établi | 384 paires |
| Pouvoir de la tuile #17 Le Bivouac des Légionnaires | B3_ATTENTIF | +1.11 arbres [+0.67 ; +1.55], établi | 384 paires |
| Pouvoir de la tuile #18 Le Guêpier des Hautes Cimes | B3_ATTENTIF | -0.39 arbres [-0.80 ; +0.02], négligeable | 384 paires |
| Pouvoir de la tuile #19 La Ruche des Mélipones | B3_ATTENTIF | -0.53 arbres [-0.93 ; -0.13], négligeable | 384 paires |
| Pouvoir de la tuile #20 Les Jardins des Coupe-Feuilles | B3_ATTENTIF | +0.40 arbres [-0.02 ; +0.83], négligeable | 384 paires |
| Pouvoir de la tuile #21 Le Rêve de la Guerrière | B3_ATTENTIF | +0.70 arbres [+0.12 ; +1.28], établi | 384 paires |
| Pouvoir de la tuile #22 Le Rêve de l'Activiste | B3_ATTENTIF | +1.32 arbres [+0.86 ; +1.77], établi | 384 paires |
| Pouvoir de la tuile #23 Le Rêve de la Cheffe | B3_ATTENTIF | +1.84 arbres [+1.40 ; +2.28], établi | 384 paires |
| Pouvoir de la tuile #24 Le Rêve du Chamane | B3_ATTENTIF | +0.00 arbres [-0.29 ; +0.29], négligeable | 384 paires |

… et 487 autres mesures, dans `fiches/pre-tir-full-9ece71d.jsonl`.

## campagne-full-9ece71d

24 déc. 2026 · historique · commit `9ece71d`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Sonde P1_DIFFICILE_2_3 : DIFFICILE_2_3 moins NORMAL_1_2, score officiel |  | -9.05 points de forêt [-11.28 ; -6.82], établi | 64 paires |
| Sonde P1_BARE_FOREST_NORMAL : BARE_FOREST_NORMAL moins NORMAL_1_2, score officiel |  | -14.23 points de forêt [-17.34 ; -11.13], établi | 64 paires |
| Sonde P1_BARE_FOREST_DIFFICILE : BARE_FOREST_DIFFICILE moins DIFFICILE_2_3, score officiel |  | -14.48 points de forêt [-17.77 ; -11.20], établi | 64 paires |
| Sonde P2_NO_TRIOMPHE_7T : NO_TRIOMPHE_7T moins BOTH_ENABLED, score officiel |  | -1.04 points de forêt [-2.69 ; +0.62], non établi | 64 paires |
| Sonde P2_SPRINTEUR_BOTH : SPRINTEUR_BOTH moins BOTH_ENABLED, score officiel |  | -7.95 points de forêt [-11.39 ; -4.50], établi | 64 paires |
| Sonde P2_B3_CONSERVATION_NORMAL : B3_CONSERVATION_NORMAL moins BOTH_ENABLED, score officiel |  | +0.30 points de forêt [-0.98 ; +1.58], non établi | 64 paires |
| Sonde P2_B3_PRIORITE_TRIOMPHE_NORMAL : B3_PRIORITE_TRIOMPHE_NORMAL moins BOTH_ENABLED, score officiel |  | -0.54 points de forêt [-2.22 ; +1.15], non établi | 64 paires |
| Sonde P2_B3_CONSERVATION_DIFFICILE : B3_CONSERVATION_DIFFICILE moins BOTH_ENABLED_DIFFICILE, score officiel |  | -0.28 points de forêt [-1.08 ; +0.53], non établi | 64 paires |
| Sonde P2_B3_PRIORITE_TRIOMPHE_DIFFICILE : B3_PRIORITE_TRIOMPHE_DIFFICILE moins BOTH_ENABLED_DIFFICILE, score officiel |  | -1.46 points de forêt [-3.28 ; +0.37], non établi | 64 paires |
| Sonde P3_B3_BLIND_W2 : B3_BLIND_W2 moins B3_DIRECT_ONLY_W2, score officiel |  | -6.28 points de forêt [-8.40 ; -4.16], établi | 64 paires |
| Sonde P3_B3_SINGLE_CONFIRM_W2 : B3_SINGLE_CONFIRM_W2 moins B3_DIRECT_ONLY_W2, score officiel |  | +2.20 points de forêt [+0.57 ; +3.84], établi | 64 paires |
| Sonde P3_B4_BLIND_W2 : B4_BLIND_W2 moins B4_DIRECT_ONLY_W2, score officiel |  | -3.44 points de forêt [-5.99 ; -0.88], établi | 64 paires |
| Sonde P3_B4_SINGLE_CONFIRM_W2 : B4_SINGLE_CONFIRM_W2 moins B4_DIRECT_ONLY_W2, score officiel |  | +5.11 points de forêt [+1.99 ; +8.23], établi | 64 paires |
| Sonde P4_FORBID_INFILTRER : FORBID_INFILTRER moins ALLOW_INFILTRER, score officiel |  | -3.18 points de forêt [-6.34 ; -0.02], établi | 64 paires |
| Sonde P5_NO_TAMBOUR : NO_TAMBOUR moins WITH_TAMBOUR, score officiel |  | -12.74 points de forêt [-15.64 ; -9.85], établi | 49 paires |
| Sonde P5_B4_NO_TAMBOUR : B4_NO_TAMBOUR moins B4_WITH_TAMBOUR, score officiel |  | -6.79 points de forêt [-10.48 ; -3.10], établi | 49 paires |
| Sonde P6_UNDIFF_MACHINES : UNDIFF_MACHINES moins DIFF_MACHINES, score officiel |  | +3.00 points de forêt [+1.53 ; +4.47], établi | 64 paires |
| Pouvoir de la tuile #01 Le Caïman noir : tuile normale moins pouvoir éteint, score au Tour 7, difficulté NORMAL | B3_ATTENTIF | +0.01 points de forêt [-0.11 ; +0.13], non établi | 512 paires |
| Pouvoir de la tuile #01 Le Caïman noir : tuile normale moins pouvoir éteint, score au Tour 7, difficulté NORMAL | B4_EXPERT | +0.36 points de forêt [-4.56 ; +5.28], non établi | 128 paires |
| Pouvoir de la tuile #02 Le Jaguar : tuile normale moins pouvoir éteint, score au Tour 7, difficulté NORMAL | B3_ATTENTIF | +2.40 points de forêt [+1.32 ; +3.49], établi | 512 paires |
| Pouvoir de la tuile #02 Le Jaguar : tuile normale moins pouvoir éteint, score au Tour 7, difficulté NORMAL | B4_EXPERT | +0.11 points de forêt [-0.70 ; +0.92], non établi | 128 paires |
| Pouvoir de la tuile #03 L'Atèle : tuile normale moins pouvoir éteint, score au Tour 7, difficulté NORMAL | B3_ATTENTIF | +0.05 points de forêt [-0.05 ; +0.15], non établi | 512 paires |
| Pouvoir de la tuile #03 L'Atèle : tuile normale moins pouvoir éteint, score au Tour 7, difficulté NORMAL | B4_EXPERT | -0.24 points de forêt [-1.34 ; +0.85], non établi | 128 paires |
| Pouvoir de la tuile #04 La Harpie féroce : tuile normale moins pouvoir éteint, score au Tour 7, difficulté NORMAL | B3_ATTENTIF | +3.52 points de forêt [+2.40 ; +4.64], établi | 512 paires |
| Pouvoir de la tuile #04 La Harpie féroce : tuile normale moins pouvoir éteint, score au Tour 7, difficulté NORMAL | B4_EXPERT | +0.18 points de forêt [-1.36 ; +1.71], non établi | 128 paires |
| Pouvoir de la tuile #05 Le Toucan toco : tuile normale moins pouvoir éteint, score au Tour 7, difficulté NORMAL | B3_ATTENTIF | +0.16 points de forêt [-0.14 ; +0.46], non établi | 512 paires |
| Pouvoir de la tuile #05 Le Toucan toco : tuile normale moins pouvoir éteint, score au Tour 7, difficulté NORMAL | B4_EXPERT | +0.16 points de forêt [-9.45 ; +9.78], non établi | 128 paires |
| Pouvoir de la tuile #06 L'Iguane vert : tuile normale moins pouvoir éteint, score au Tour 7, difficulté NORMAL | B3_ATTENTIF | +3.23 points de forêt [+2.14 ; +4.32], établi | 512 paires |
| Pouvoir de la tuile #06 L'Iguane vert : tuile normale moins pouvoir éteint, score au Tour 7, difficulté NORMAL | B4_EXPERT | +0.88 points de forêt [-0.68 ; +2.44], non établi | 128 paires |
| Pouvoir de la tuile #07 Le Tapir : tuile normale moins pouvoir éteint, score au Tour 7, difficulté NORMAL | B3_ATTENTIF | -1.40 points de forêt [-2.21 ; -0.60], établi | 512 paires |

… et 72 autres mesures, dans `fiches/campagne-full-9ece71d.jsonl`.

## tir-usages-b4

23 déc. 2026 · historique · commit `7dc3fc0` · `labo.py usages --bot B4_EXPERT --blocs 192 --budget-s 3000`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Perte de la table privée d'un usage : aucun chantier : plus rien ne se construit | B4_EXPERT | +9.51 arbres [+8.54 ; +10.48], établi | 192 blocs |
| Perte de la table privée d'un usage : aucun Gardien construit | B4_EXPERT | -0.22 arbres [-1.06 ; +0.61], non établi | 192 blocs |
| Perte de la table privée d'un usage : aucun Rêve construit | B4_EXPERT | +6.19 arbres [+5.29 ; +7.10], établi | 192 blocs |
| Perte de la table privée d'un usage : aucun Nid construit | B4_EXPERT | +0.15 arbres [-0.58 ; +0.87], non établi | 192 blocs |
| Perte de la table privée d'un usage : 2e pose jamais dans la forêt d'un autre | B4_EXPERT | +1.45 arbres [+0.72 ; +2.17], établi | 192 blocs |
| Perte de la table privée d'un usage : 2e pose jamais sur son propre rayon | B4_EXPERT | +0.61 arbres [+0.23 ; +0.99], établi | 192 blocs |
| Perte de la table privée d'un usage : 1re pose en forêt seulement | B4_EXPERT | +4.90 arbres [+4.02 ; +5.78], établi | 192 blocs |
| Perte de la table privée d'un usage : personne sur un Rêve actif | B4_EXPERT | +6.18 arbres [+5.25 ; +7.10], établi | 192 blocs |
| Perte de la table privée d'un usage : personne sur un Gardien actif | B4_EXPERT | +0.30 arbres [-0.01 ; +0.61], non établi | 192 blocs |
| Perte de la table privée d'un usage : personne sur un sanctuaire | B4_EXPERT | +0.18 arbres [-0.00 ; +0.37], non établi | 192 blocs |
| Perte de la table privée d'un usage : sans le Tambour | B4_EXPERT | +2.52 arbres [+1.75 ; +3.28], établi | 192 blocs |
| Perte de la table privée d'un usage : sans le Tambour, sur les seules tables où siègent les HUMAINS | B4_EXPERT | +3.35 arbres [+2.37 ; +4.34], établi | 192 blocs |
| Perte de la table privée d'un usage : sans le Duel | B4_EXPERT | +0.53 arbres [+0.08 ; +0.97], établi | 192 blocs |
| Perte de la table privée d'un usage : sans le Duel, sur les seules tables où siègent les MAMMIFERES | B4_EXPERT | +0.70 arbres [+0.11 ; +1.29], établi | 192 blocs |
| Perte de la table privée d'un usage : aucun Enracinement choisi (celui de fin de Tour 7 reste automatique) | B4_EXPERT | +0.21 arbres [-0.27 ; +0.70], non établi | 192 blocs |
| Perte de la table privée d'un usage : aucune Infiltration | B4_EXPERT | +3.03 arbres [+1.91 ; +4.14], établi | 192 blocs |
| Perte de la table privée d'un usage : aucun Piège tendu | B4_EXPERT | +1.61 arbres [+1.00 ; +2.23], établi | 192 blocs |
| Perte de la table privée d'un usage : aucun Piège tendu, sur les seules tables où siègent les REPTILES | B4_EXPERT | +2.14 arbres [+1.34 ; +2.93], établi | 192 blocs |

## tir-usages-b3

23 déc. 2026 · historique · commit `14b9422` · `labo.py usages --bot B3_ATTENTIF --blocs 960 --budget-s 3000`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Perte de la table privée d'un usage : aucun chantier : plus rien ne se construit | B3_ATTENTIF | +11.66 arbres [+11.24 ; +12.09], établi | 960 blocs |
| Perte de la table privée d'un usage : aucun Gardien construit | B3_ATTENTIF | +0.06 arbres [-0.24 ; +0.36], non établi | 960 blocs |
| Perte de la table privée d'un usage : aucun Rêve construit | B3_ATTENTIF | +4.54 arbres [+4.19 ; +4.88], établi | 960 blocs |
| Perte de la table privée d'un usage : aucun Nid construit | B3_ATTENTIF | +0.60 arbres [+0.31 ; +0.89], établi | 960 blocs |
| Perte de la table privée d'un usage : 2e pose jamais dans la forêt d'un autre | B3_ATTENTIF | +0.34 arbres [+0.15 ; +0.54], établi | 960 blocs |
| Perte de la table privée d'un usage : 2e pose jamais sur son propre rayon | B3_ATTENTIF | +0.16 arbres [+0.05 ; +0.26], établi | 960 blocs |
| Perte de la table privée d'un usage : 1re pose en forêt seulement | B3_ATTENTIF | +3.99 arbres [+3.63 ; +4.35], établi | 960 blocs |
| Perte de la table privée d'un usage : personne sur un Rêve actif | B3_ATTENTIF | +4.54 arbres [+4.21 ; +4.87], établi | 960 blocs |
| Perte de la table privée d'un usage : personne sur un Gardien actif | B3_ATTENTIF | +1.89 arbres [+1.63 ; +2.15], établi | 960 blocs |
| Perte de la table privée d'un usage : personne sur un sanctuaire | B3_ATTENTIF | -0.00 arbres [-0.01 ; +0.01], non établi | 960 blocs |
| Perte de la table privée d'un usage : sans le Tambour | B3_ATTENTIF | +4.37 arbres [+4.03 ; +4.71], établi | 960 blocs |
| Perte de la table privée d'un usage : sans le Tambour, sur les seules tables où siègent les HUMAINS | B3_ATTENTIF | +5.82 arbres [+5.42 ; +6.22], établi | 960 blocs |
| Perte de la table privée d'un usage : sans le Duel | B3_ATTENTIF | +0.34 arbres [+0.22 ; +0.45], établi | 960 blocs |
| Perte de la table privée d'un usage : sans le Duel, sur les seules tables où siègent les MAMMIFERES | B3_ATTENTIF | +0.45 arbres [+0.30 ; +0.60], établi | 960 blocs |
| Perte de la table privée d'un usage : aucun Enracinement choisi (celui de fin de Tour 7 reste automatique) | B3_ATTENTIF | +0.54 arbres [+0.40 ; +0.69], établi | 960 blocs |
| Perte de la table privée d'un usage : aucune Infiltration | B3_ATTENTIF | +1.99 arbres [+1.60 ; +2.38], établi | 960 blocs |
| Perte de la table privée d'un usage : aucun Piège tendu | B3_ATTENTIF | +0.86 arbres [+0.63 ; +1.09], établi | 960 blocs |
| Perte de la table privée d'un usage : aucun Piège tendu, sur les seules tables où siègent les REPTILES | B3_ATTENTIF | +1.14 arbres [+0.84 ; +1.44], établi | 960 blocs |

## tir-synergies-b3

23 déc. 2026 · historique · commit `f880566` · `labo.py synergies --bot B3_ATTENTIF --blocs 1728 --confirmer 8 --blocs-confirmation 192 --budget-s 3300 --workers 4 --question Quelles tuiles font double emploi, lesquelles se renforcent ?`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Interaction #22 Le Rêve de l'Activiste × #23 Le Rêve de la Cheffe : les deux pouvoirs ensemble, moins chacun seul | B3_ATTENTIF | -2.15 arbres [-2.91 ; -1.39], établi | 192 blocs |
| Interaction #06 L'Iguane vert × #17 Le Bivouac des Légionnaires : les deux pouvoirs ensemble, moins chacun seul | B3_ATTENTIF | -1.05 arbres [-1.69 ; -0.41], établi | 192 blocs |
| Interaction #14 Le Téju × #17 Le Bivouac des Légionnaires : les deux pouvoirs ensemble, moins chacun seul | B3_ATTENTIF | +0.17 arbres [-0.15 ; +0.48], négligeable | 192 blocs |
| Interaction #04 La Harpie féroce × #06 L'Iguane vert : les deux pouvoirs ensemble, moins chacun seul | B3_ATTENTIF | -1.21 arbres [-1.91 ; -0.51], établi | 192 blocs |
| Interaction #06 L'Iguane vert × #16 La Termitière-Cathédrale : les deux pouvoirs ensemble, moins chacun seul | B3_ATTENTIF | -1.06 arbres [-1.81 ; -0.30], établi | 192 blocs |
| Interaction #08 Le Boto × #12 L'Ibijau : les deux pouvoirs ensemble, moins chacun seul | B3_ATTENTIF | +0.44 arbres [-0.07 ; +0.94], négligeable | 192 blocs |
| Interaction #09 L'Anaconda vert × #22 Le Rêve de l'Activiste : les deux pouvoirs ensemble, moins chacun seul | B3_ATTENTIF | -0.34 arbres [-0.91 ; +0.22], négligeable | 192 blocs |
| Interaction #07 Le Tapir × #08 Le Boto : les deux pouvoirs ensemble, moins chacun seul | B3_ATTENTIF | -0.29 arbres [-0.88 ; +0.30], négligeable | 192 blocs |
| Tous les pouvoirs d'une table : valeur de tous les pouvoirs | B3_ATTENTIF | +6.95 arbres [+6.67 ; +7.23], établi | 1728 blocs |
| Tous les pouvoirs d'une table : somme des valeurs de chacun | B3_ATTENTIF | +2.52 arbres [+1.83 ; +3.22], établi | 1728 blocs |
| Tous les pouvoirs d'une table : somme moins ensemble | B3_ATTENTIF | -4.42 arbres [-5.04 ; -3.81], établi | 1728 blocs |

## tir-pre-tir-repetition-2

23 déc. 2026 · historique · commit `da64638` · `labo.py pretir --taille agile --etiquette labo-mesure`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Score au banc commun | B0_UNIFORME | 17.09 arbres [15.68 ; 18.50], descriptif | 96 parties |
| Score au banc commun | B1_DEBUTANT | 18.64 arbres [17.25 ; 20.02], descriptif | 96 parties |
| Score au banc commun | B2_FAMILIAL | 20.82 arbres [19.28 ; 22.36], descriptif | 96 parties |
| Score au banc commun | B3_ATTENTIF | 33.52 arbres [31.65 ; 35.39], descriptif | 96 parties |
| Score au banc commun | B4_EXPERT | 34.00 arbres [31.78 ; 36.22], descriptif | 96 parties |
| Score au banc commun | B5_QUASI_OPTIMAL | 32.62 arbres [30.51 ; 34.74], descriptif | 96 parties |
| Pouvoir de la tuile #01 Le Caïman noir | B3_ATTENTIF | +0.19 arbres [-0.10 ; +0.47], négligeable | 48 paires |
| Pouvoir de la tuile #02 Le Jaguar | B3_ATTENTIF | +0.38 arbres [-0.67 ; +1.42], non établi | 48 paires |
| Pouvoir de la tuile #03 L'Atèle | B3_ATTENTIF | +0.02 arbres [-0.15 ; +0.20], négligeable | 48 paires |
| Pouvoir de la tuile #04 La Harpie féroce | B3_ATTENTIF | +1.52 arbres [+0.50 ; +2.55], établi | 48 paires |
| Pouvoir de la tuile #05 Le Toucan toco | B3_ATTENTIF | +0.06 arbres [-0.05 ; +0.17], non mesurable | 48 paires |
| Pouvoir de la tuile #06 L'Iguane vert | B3_ATTENTIF | +1.33 arbres [+0.48 ; +2.18], établi | 48 paires |
| Pouvoir de la tuile #07 Le Tapir | B3_ATTENTIF | +0.06 arbres [-0.65 ; +0.77], négligeable | 48 paires |
| Pouvoir de la tuile #08 Le Boto | B3_ATTENTIF | +0.54 arbres [-0.34 ; +1.42], non établi | 48 paires |
| Pouvoir de la tuile #09 L'Anaconda vert | B3_ATTENTIF | +0.10 arbres [-0.68 ; +0.89], négligeable | 48 paires |
| Pouvoir de la tuile #10 La Matamata | B3_ATTENTIF | -0.02 arbres [-0.65 ; +0.61], négligeable | 48 paires |
| Pouvoir de la tuile #11 L'Ara rouge | B3_ATTENTIF | +0.02 arbres [-0.31 ; +0.35], négligeable | 48 paires |
| Pouvoir de la tuile #12 L'Ibijau | B3_ATTENTIF | +0.19 arbres [-0.23 ; +0.60], négligeable | 48 paires |
| Pouvoir de la tuile #13 Le Tamanoir | B3_ATTENTIF | +0.19 arbres [-0.06 ; +0.44], négligeable | 48 paires |
| Pouvoir de la tuile #14 Le Téju | B3_ATTENTIF | -0.21 arbres [-0.53 ; +0.11], négligeable | 48 paires |
| Pouvoir de la tuile #15 Le Colibri | B3_ATTENTIF | -0.06 arbres [-0.37 ; +0.25], négligeable | 48 paires |
| Pouvoir de la tuile #16 La Termitière-Cathédrale | B3_ATTENTIF | -2.44 arbres [-3.81 ; -1.07], établi | 48 paires |
| Pouvoir de la tuile #17 Le Bivouac des Légionnaires | B3_ATTENTIF | +0.73 arbres [-0.36 ; +1.82], non établi | 48 paires |
| Pouvoir de la tuile #18 Le Guêpier des Hautes Cimes | B3_ATTENTIF | +0.15 arbres [-1.06 ; +1.35], non établi | 48 paires |
| Pouvoir de la tuile #19 La Ruche des Mélipones | B3_ATTENTIF | -0.58 arbres [-1.55 ; +0.38], non établi | 48 paires |
| Pouvoir de la tuile #20 Les Jardins des Coupe-Feuilles | B3_ATTENTIF | +0.50 arbres [-0.88 ; +1.88], non établi | 48 paires |
| Pouvoir de la tuile #21 Le Rêve de la Guerrière | B3_ATTENTIF | +0.67 arbres [-0.75 ; +2.08], non établi | 48 paires |
| Pouvoir de la tuile #22 Le Rêve de l'Activiste | B3_ATTENTIF | +0.96 arbres [-0.29 ; +2.21], non établi | 48 paires |
| Pouvoir de la tuile #23 Le Rêve de la Cheffe | B3_ATTENTIF | +2.27 arbres [+0.96 ; +3.59], établi | 48 paires |
| Pouvoir de la tuile #24 Le Rêve du Chamane | B3_ATTENTIF | +0.54 arbres [-0.30 ; +1.38], non établi | 48 paires |

… et 470 autres mesures, dans `fiches/tir-pre-tir-repetition-2.jsonl`.

## tir-pre-tir-repetition

23 déc. 2026 · historique · commit `dc01e5a` · `labo.py pretir --taille agile --etiquette labo-mesure`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Score au banc commun | B0_UNIFORME | 17.09 arbres [15.68 ; 18.50], descriptif | 96 parties |
| Score au banc commun | B1_DEBUTANT | 18.64 arbres [17.25 ; 20.02], descriptif | 96 parties |
| Score au banc commun | B2_FAMILIAL | 20.82 arbres [19.28 ; 22.36], descriptif | 96 parties |
| Score au banc commun | B3_ATTENTIF | 33.52 arbres [31.65 ; 35.39], descriptif | 96 parties |
| Score au banc commun | B4_EXPERT | 34.00 arbres [31.78 ; 36.22], descriptif | 96 parties |
| Score au banc commun | B5_QUASI_OPTIMAL | 32.62 arbres [30.51 ; 34.74], descriptif | 96 parties |
| Pouvoir de la tuile #01 Le Caïman noir | B3_ATTENTIF | +0.19 arbres [-0.10 ; +0.47], négligeable | 48 paires |
| Pouvoir de la tuile #02 Le Jaguar | B3_ATTENTIF | +0.38 arbres [-0.67 ; +1.42], non établi | 48 paires |
| Pouvoir de la tuile #03 L'Atèle | B3_ATTENTIF | +0.02 arbres [-0.15 ; +0.20], négligeable | 48 paires |
| Pouvoir de la tuile #04 La Harpie féroce | B3_ATTENTIF | +1.52 arbres [+0.50 ; +2.55], établi | 48 paires |
| Pouvoir de la tuile #05 Le Toucan toco | B3_ATTENTIF | +0.06 arbres [-0.05 ; +0.17], non mesurable | 48 paires |
| Pouvoir de la tuile #06 L'Iguane vert | B3_ATTENTIF | +1.33 arbres [+0.48 ; +2.18], établi | 48 paires |
| Pouvoir de la tuile #07 Le Tapir | B3_ATTENTIF | +0.06 arbres [-0.65 ; +0.77], négligeable | 48 paires |
| Pouvoir de la tuile #08 Le Boto | B3_ATTENTIF | +0.54 arbres [-0.34 ; +1.42], non établi | 48 paires |
| Pouvoir de la tuile #09 L'Anaconda vert | B3_ATTENTIF | +0.10 arbres [-0.68 ; +0.89], négligeable | 48 paires |
| Pouvoir de la tuile #10 La Matamata | B3_ATTENTIF | -0.02 arbres [-0.65 ; +0.61], négligeable | 48 paires |
| Pouvoir de la tuile #11 L'Ara rouge | B3_ATTENTIF | +0.02 arbres [-0.31 ; +0.35], négligeable | 48 paires |
| Pouvoir de la tuile #12 L'Ibijau | B3_ATTENTIF | +0.19 arbres [-0.23 ; +0.60], négligeable | 48 paires |
| Pouvoir de la tuile #13 Le Tamanoir | B3_ATTENTIF | +0.19 arbres [-0.06 ; +0.44], négligeable | 48 paires |
| Pouvoir de la tuile #14 Le Téju | B3_ATTENTIF | -0.21 arbres [-0.53 ; +0.11], négligeable | 48 paires |
| Pouvoir de la tuile #15 Le Colibri | B3_ATTENTIF | -0.06 arbres [-0.37 ; +0.25], négligeable | 48 paires |
| Pouvoir de la tuile #16 La Termitière-Cathédrale | B3_ATTENTIF | -2.44 arbres [-3.81 ; -1.07], établi | 48 paires |
| Pouvoir de la tuile #17 Le Bivouac des Légionnaires | B3_ATTENTIF | +0.73 arbres [-0.36 ; +1.82], non établi | 48 paires |
| Pouvoir de la tuile #18 Le Guêpier des Hautes Cimes | B3_ATTENTIF | +0.15 arbres [-1.06 ; +1.35], non établi | 48 paires |
| Pouvoir de la tuile #19 La Ruche des Mélipones | B3_ATTENTIF | -0.58 arbres [-1.55 ; +0.38], non établi | 48 paires |
| Pouvoir de la tuile #20 Les Jardins des Coupe-Feuilles | B3_ATTENTIF | +0.50 arbres [-0.88 ; +1.88], non établi | 48 paires |
| Pouvoir de la tuile #21 Le Rêve de la Guerrière | B3_ATTENTIF | +0.67 arbres [-0.75 ; +2.08], non établi | 48 paires |
| Pouvoir de la tuile #22 Le Rêve de l'Activiste | B3_ATTENTIF | +0.96 arbres [-0.29 ; +2.21], non établi | 48 paires |
| Pouvoir de la tuile #23 Le Rêve de la Cheffe | B3_ATTENTIF | +2.27 arbres [+0.96 ; +3.59], établi | 48 paires |
| Pouvoir de la tuile #24 Le Rêve du Chamane | B3_ATTENTIF | +0.54 arbres [-0.30 ; +1.38], non établi | 48 paires |

… et 362 autres mesures, dans `fiches/tir-pre-tir-repetition.jsonl`.

## tir-mon-essai

23 déc. 2026 · historique · commit `7b55d9d` · `labo.py tuile #21 --bots B3_ATTENTIF`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Pouvoir de la tuile #21 Le Rêve de la Guerrière | B3_ATTENTIF | -0.46 arbres [-0.84 ; -0.08], négligeable | 192 paires |

## tir-exp-b4-tout

23 déc. 2026 · historique · commit `f89bb0d` · `labo.py comparer --reference-bot B4_EXPERT --variante-bot X_B4_TOUT --max-paires 768 --precision 0.25 --budget-s 1500 --question Variante TOUT du bot expert`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Variante TOUT du bot expert — X_B4_TOUT moins B4_EXPERT | B4_EXPERT, X_B4_TOUT | +0.48 arbres [+0.15 ; +0.80], négligeable | 768 paires |

## tir-exp-b4-prior

23 déc. 2026 · historique · commit `d1eb2c6` · `labo.py comparer --reference-bot B4_EXPERT --variante-bot X_B4_PRIOR --max-paires 768 --precision 0.25 --budget-s 1500 --question Variante PRIOR du bot expert`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Variante PRIOR du bot expert — X_B4_PRIOR moins B4_EXPERT | B4_EXPERT, X_B4_PRIOR | +0.06 arbres [-0.13 ; +0.26], négligeable | 768 paires |

## tir-exp-b4-elagage2

23 déc. 2026 · historique · commit `9e428b3` · `labo.py comparer --reference-bot B4_EXPERT --variante-bot X_B4_ELAGAGE2 --max-paires 768 --precision 0.25 --budget-s 1500 --question Variante ELAGAGE2 du bot expert`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Variante ELAGAGE2 du bot expert — X_B4_ELAGAGE2 moins B4_EXPERT | B4_EXPERT, X_B4_ELAGAGE2 | +0.45 arbres [+0.18 ; +0.73], négligeable | 768 paires |

## tir-exp-b4-de

23 déc. 2026 · historique · commit `6fe3f83` · `labo.py comparer --reference-bot B4_EXPERT --variante-bot X_B4_DE --max-paires 768 --precision 0.25 --budget-s 1500 --question Variante DE du bot expert`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Variante DE du bot expert — X_B4_DE moins B4_EXPERT | B4_EXPERT, X_B4_DE | +0.13 arbres [-0.09 ; +0.35], négligeable | 192 paires |

## tir-examen-b4-rc5

23 déc. 2026 · historique · commit `9786c78` · `labo.py examen --bots B3_ATTENTIF,B4_EXPERT --paires 96 --budget-s 6000`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Pouvoir de la tuile #01 Le Caïman noir | B3_ATTENTIF | +0.00 arbres [+0.00 ; +0.00], non mesurable | 96 paires |
| Pouvoir de la tuile #02 Le Jaguar | B3_ATTENTIF | -0.26 arbres [-0.67 ; +0.15], non mesurable | 96 paires |
| Pouvoir de la tuile #03 L'Atèle | B3_ATTENTIF | +0.00 arbres [+0.00 ; +0.00], non mesurable | 96 paires |
| Pouvoir de la tuile #04 La Harpie féroce | B3_ATTENTIF | +0.47 arbres [+0.11 ; +0.83], non mesurable | 96 paires |
| Pouvoir de la tuile #05 Le Toucan toco | B3_ATTENTIF | +0.00 arbres [+0.00 ; +0.00], non mesurable | 96 paires |
| Pouvoir de la tuile #06 L'Iguane vert | B3_ATTENTIF | +0.04 arbres [-0.09 ; +0.17], non mesurable | 96 paires |
| Pouvoir de la tuile #07 Le Tapir | B3_ATTENTIF | +0.01 arbres [-0.01 ; +0.03], non mesurable | 96 paires |
| Pouvoir de la tuile #08 Le Boto | B3_ATTENTIF | +0.01 arbres [-0.01 ; +0.03], non mesurable | 96 paires |
| Pouvoir de la tuile #09 L'Anaconda vert | B3_ATTENTIF | -0.03 arbres [-0.22 ; +0.15], non mesurable | 96 paires |
| Pouvoir de la tuile #10 La Matamata | B3_ATTENTIF | +0.00 arbres [+0.00 ; +0.00], non mesurable | 96 paires |
| Pouvoir de la tuile #11 L'Ara rouge | B3_ATTENTIF | +0.00 arbres [+0.00 ; +0.00], non mesurable | 96 paires |
| Pouvoir de la tuile #12 L'Ibijau | B3_ATTENTIF | +0.00 arbres [+0.00 ; +0.00], non mesurable | 96 paires |
| Pouvoir de la tuile #13 Le Tamanoir | B3_ATTENTIF | +0.00 arbres [+0.00 ; +0.00], non mesurable | 96 paires |
| Pouvoir de la tuile #14 Le Téju | B3_ATTENTIF | +0.00 arbres [+0.00 ; +0.00], non mesurable | 96 paires |
| Pouvoir de la tuile #15 Le Colibri | B3_ATTENTIF | +0.00 arbres [+0.00 ; +0.00], non mesurable | 96 paires |
| Pouvoir de la tuile #16 La Termitière-Cathédrale | B3_ATTENTIF | -0.41 arbres [-0.86 ; +0.05], négligeable | 96 paires |
| Pouvoir de la tuile #17 Le Bivouac des Légionnaires | B3_ATTENTIF | +0.34 arbres [-0.11 ; +0.80], négligeable | 96 paires |
| Pouvoir de la tuile #18 Le Guêpier des Hautes Cimes | B3_ATTENTIF | -0.18 arbres [-0.49 ; +0.13], non mesurable | 96 paires |
| Pouvoir de la tuile #19 La Ruche des Mélipones | B3_ATTENTIF | +0.09 arbres [-0.12 ; +0.30], non mesurable | 96 paires |
| Pouvoir de la tuile #20 Les Jardins des Coupe-Feuilles | B3_ATTENTIF | +0.08 arbres [-0.07 ; +0.23], non mesurable | 96 paires |
| Pouvoir de la tuile #21 Le Rêve de la Guerrière | B3_ATTENTIF | -0.39 arbres [-0.98 ; +0.21], négligeable | 96 paires |
| Pouvoir de la tuile #22 Le Rêve de l'Activiste | B3_ATTENTIF | +0.20 arbres [-0.43 ; +0.82], négligeable | 96 paires |
| Pouvoir de la tuile #23 Le Rêve de la Cheffe | B3_ATTENTIF | +1.24 arbres [+0.53 ; +1.95], établi | 96 paires |
| Pouvoir de la tuile #24 Le Rêve du Chamane | B3_ATTENTIF | -0.55 arbres [-0.95 ; -0.15], négligeable | 96 paires |
| Pouvoir de la tuile #25 Le Rêve de la Petite Fille | B3_ATTENTIF | +0.28 arbres [-0.09 ; +0.66], négligeable | 96 paires |
| Pouvoir de la tuile #26 L'Esprit aux Pas Inversés | B3_ATTENTIF | -0.20 arbres [-0.36 ; -0.04], non mesurable | 96 paires |
| Pouvoir de la tuile #27 La Mère des Eaux Noires | B3_ATTENTIF | -0.15 arbres [-0.37 ; +0.07], non mesurable | 96 paires |
| Pouvoir de la tuile #28 Le Siffleur des Brumes | B3_ATTENTIF | -0.26 arbres [-0.58 ; +0.06], non mesurable | 96 paires |
| Pouvoir de la tuile #29 L'Aïeule d'Écorce | B3_ATTENTIF | +0.18 arbres [-0.01 ; +0.36], négligeable | 96 paires |
| Pouvoir de la tuile #30 Le Tisseur de Lucioles | B3_ATTENTIF | +0.23 arbres [-0.06 ; +0.52], non mesurable | 96 paires |

… et 30 autres mesures, dans `fiches/tir-examen-b4-rc5.jsonl`.

## tir-epreuve-v3-positions-b3

23 déc. 2026 · historique · commit `829e017` · `labo.py epreuve --candidats B0_UNIFORME,B3_ATTENTIF,B4_EXPERT --suite B3_ATTENTIF --positions-par B3_ATTENTIF --positions 800 --mondes 16 --max-essais 12000 --budget-s 3000 --workers 4`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Regret de la première pose : ce que la meilleure pose aurait rapporté de plus (plancher) | B0_UNIFORME | 0.13 arbres [0.10 ; 0.17], descriptif | 900 cas |
| Regret de la première pose : ce que la meilleure pose aurait rapporté de plus (plancher) | B3_ATTENTIF | 0.13 arbres [0.09 ; 0.16], descriptif | 900 cas |
| Regret de la première pose : ce que la meilleure pose aurait rapporté de plus (plancher) | B4_EXPERT | 0.11 arbres [0.08 ; 0.14], descriptif | 900 cas |

## tir-epreuve-positions-b3

23 déc. 2026 · historique · commit `2d783d1` · `labo.py epreuve --candidats B0_UNIFORME,B3_ATTENTIF,B4_EXPERT --suite B3_ATTENTIF --positions-par B3_ATTENTIF --positions 800 --mondes 16 --max-essais 12000 --budget-s 3000 --workers 4`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Regret de la première pose : ce que la meilleure pose aurait rapporté de plus (plancher) | B0_UNIFORME | 0.13 arbres [0.10 ; 0.16], descriptif | 1078 cas |
| Regret de la première pose : ce que la meilleure pose aurait rapporté de plus (plancher) | B3_ATTENTIF | 0.12 arbres [0.09 ; 0.15], descriptif | 1078 cas |
| Regret de la première pose : ce que la meilleure pose aurait rapporté de plus (plancher) | B4_EXPERT | 0.10 arbres [0.08 ; 0.13], descriptif | 1078 cas |

## tir-epreuve-pose-3-suite-b4

23 déc. 2026 · historique · commit `de507ae` · `labo.py epreuve --candidats B3_ATTENTIF,B4_EXPERT,B0_UNIFORME --suite B4_EXPERT --positions-par B4_EXPERT --positions 240 --mondes 12 --max-essais 12000 --budget-s 9000`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Regret de la première pose : ce que la meilleure pose aurait rapporté de plus (plancher) | B3_ATTENTIF | 0.10 arbres [0.02 ; 0.18], descriptif | 283 cas |
| Regret de la première pose : ce que la meilleure pose aurait rapporté de plus (plancher) | B4_EXPERT | 0.10 arbres [0.03 ; 0.18], descriptif | 283 cas |
| Regret de la première pose : ce que la meilleure pose aurait rapporté de plus (plancher) | B0_UNIFORME | 0.14 arbres [0.06 ; 0.22], descriptif | 283 cas |

## tir-epreuve-pose-2-positions-b4

23 déc. 2026 · historique · commit `bbe25a4` · `labo.py epreuve --candidats B3_ATTENTIF,B4_EXPERT,B0_UNIFORME --suite B3_ATTENTIF --positions-par B4_EXPERT --positions 800 --mondes 16 --max-essais 12000 --budget-s 4000`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Regret de la première pose : ce que la meilleure pose aurait rapporté de plus (plancher) | B3_ATTENTIF | 0.33 arbres [0.27 ; 0.38], descriptif | 812 cas |
| Regret de la première pose : ce que la meilleure pose aurait rapporté de plus (plancher) | B4_EXPERT | 0.12 arbres [0.08 ; 0.16], descriptif | 812 cas |
| Regret de la première pose : ce que la meilleure pose aurait rapporté de plus (plancher) | B0_UNIFORME | 0.31 arbres [0.26 ; 0.36], descriptif | 812 cas |

## tir-epreuve-pose-1

23 déc. 2026 · historique · commit `688d7db` · `labo.py epreuve --candidats B3_ATTENTIF,B4_EXPERT,B0_UNIFORME --suite B3_ATTENTIF --positions 800 --mondes 16 --max-essais 12000 --budget-s 3000`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Regret de la première pose : ce que la meilleure pose aurait rapporté de plus (plancher) | B3_ATTENTIF | 0.38 arbres [0.33 ; 0.43], descriptif | 879 cas |
| Regret de la première pose : ce que la meilleure pose aurait rapporté de plus (plancher) | B4_EXPERT | 0.26 arbres [0.22 ; 0.30], descriptif | 879 cas |
| Regret de la première pose : ce que la meilleure pose aurait rapporté de plus (plancher) | B0_UNIFORME | 0.37 arbres [0.32 ; 0.42], descriptif | 879 cas |

## tir-enjeux-b4

23 déc. 2026 · historique · commit `524b72e` · `labo.py enjeux --bot B4_EXPERT --blocs 192 --budget-s 3000 --workers 4 --question Ou la partie se joue-t-elle pour le bot expert ?`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Perte si cette décision est jouée au hasard : 1re pose | B4_EXPERT | +2.76 arbres [+1.93 ; +3.58], établi | 192 blocs |
| Perte si cette décision est jouée au hasard : 2e pose | B4_EXPERT | +11.02 arbres [+10.06 ; +11.99], établi | 192 blocs |
| Perte si cette décision est jouée au hasard : dé des Oiseaux | B4_EXPERT | +0.78 arbres [+0.39 ; +1.18], établi | 192 blocs |
| Perte si cette décision est jouée au hasard : choix d'un pouvoir ou d'une cible | B4_EXPERT | +0.99 arbres [+0.36 ; +1.63], établi | 192 blocs |
| Perte si cette décision est jouée au hasard : ordre de résolution | B4_EXPERT | +0.00 arbres [+0.00 ; +0.00], non établi | 192 blocs |
| Perte si cette décision est jouée au hasard : Accalmie | B4_EXPERT | +1.79 arbres [+0.98 ; +2.60], établi | 192 blocs |
| Perte si tout le Tour 1 est joué au hasard | B4_EXPERT | +5.93 arbres [+5.00 ; +6.87], établi | 192 blocs |
| Perte si tout le Tour 2 est joué au hasard | B4_EXPERT | +2.64 arbres [+1.80 ; +3.47], établi | 192 blocs |
| Perte si tout le Tour 3 est joué au hasard | B4_EXPERT | +2.39 arbres [+1.71 ; +3.06], établi | 192 blocs |
| Perte si tout le Tour 4 est joué au hasard | B4_EXPERT | +1.43 arbres [+0.93 ; +1.94], établi | 192 blocs |
| Perte si tout le Tour 5 est joué au hasard | B4_EXPERT | +0.81 arbres [+0.43 ; +1.18], établi | 192 blocs |
| Perte si tout le Tour 6 est joué au hasard | B4_EXPERT | +0.64 arbres [+0.41 ; +0.86], établi | 192 blocs |
| Perte si tout le Tour 7 est joué au hasard | B4_EXPERT | +0.33 arbres [+0.22 ; +0.45], établi | 192 blocs |
| Perte si toute la partie est jouée au hasard | B4_EXPERT | +15.96 arbres [+14.82 ; +17.11], établi | 192 blocs |

## tir-diag-campagne-agile

23 déc. 2026 · historique · commit `4f8123b` · `labo.py pretir --taille agile --etapes campagne --etiquette diag`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Résultat versé sans mesure extraite : lire le fichier complet |  | détail non extrait |  |

## tir-chance-presence-b4

23 déc. 2026 · historique · commit `06b1010` · `labo.py chance --bots B4_EXPERT --tables 160 --pioches 4 --des 4 --repliques 1 --budget-s 3000`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Chance à table fixée : écart-type du score d'une partie à l'autre | B4_EXPERT | 12.10 points de forêt [11.60 ; 12.60], descriptif | 160 tables |
| Score des tables où siègent les MAMMIFERES, moins les autres tables | B4_EXPERT | -5.40 points de forêt [-8.30 ; -2.20], établi | 160 tables |
| Score des tables où siègent les REPTILES, moins les autres tables | B4_EXPERT | +3.50 points de forêt [+0.30 ; +6.70], établi | 160 tables |
| Score des tables où siègent les OISEAUX, moins les autres tables | B4_EXPERT | -4.50 points de forêt [-7.40 ; -1.40], établi | 160 tables |
| Score des tables où siègent les HUMAINS, moins les autres tables | B4_EXPERT | +9.30 points de forêt [+7.00 ; +11.40], établi | 160 tables |
| Score des tables où siègent les ENTITES, moins les autres tables | B4_EXPERT | +3.50 points de forêt [+0.40 ; +6.80], établi | 160 tables |
| Score des tables où siègent les INSECTES, moins les autres tables | B4_EXPERT | -6.60 points de forêt [-9.40 ; -3.80], établi | 160 tables |

## tir-chance-b2-b3-b4

23 déc. 2026 · historique · commit `9929953` · `labo.py chance --bots B2_FAMILIAL,B3_ATTENTIF,B4_EXPERT --tables 96 --budget-s 3000 --workers 4 --question Quelle est la part de la chance, avec le bot expert en haut de l'echelle ?`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Chance à table fixée : écart-type du score d'une partie à l'autre | B2_FAMILIAL | 6.60 points de forêt [6.10 ; 7.10], descriptif | 96 tables |
| Chance à table fixée : écart-type du score d'une partie à l'autre | B3_ATTENTIF | 11.40 points de forêt [10.80 ; 12.00], descriptif | 96 tables |
| Chance à table fixée : écart-type du score d'une partie à l'autre | B4_EXPERT | 8.70 points de forêt [8.10 ; 9.40], descriptif | 96 tables |
| B3_ATTENTIF moins B2_FAMILIAL | B3_ATTENTIF, B2_FAMILIAL | +12.27 arbres [+11.66 ; +12.88], établi | 96 tables |
| B4_EXPERT moins B3_ATTENTIF | B4_EXPERT, B3_ATTENTIF | -0.36 arbres [-0.88 ; +0.14], non établi | 96 tables |
| Part de la chance dans la variance du score, sur l'échelle B2_FAMILIAL < B3_ATTENTIF < B4_EXPERT | B2_FAMILIAL, B3_ATTENTIF, B4_EXPERT | 38.40 % [35.50 ; 41.20], descriptif | 96 tables |

## tir-causes-geo-b3-b4

23 déc. 2026 · historique · commit `5afa40c` · `labo.py causes --bots B1_DEBUTANT,B3_ATTENTIF,B4_EXPERT --parties 768 --budget-s 3000`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Sur 100 arbres au départ : arbres debout | B1_DEBUTANT | 38.20 arbres sur 100 [37.50 ; 38.90], descriptif | 768 parties |
| Sur 100 arbres au départ : arbres repoussés au Décompte | B1_DEBUTANT | 0.00 arbres sur 100 [0.00 ; 0.00], descriptif | 768 parties |
| Sur 100 arbres au départ : arbres restés souches | B1_DEBUTANT | 10.10 arbres sur 100 [9.70 ; 10.50], descriptif | 768 parties |
| Sur 100 arbres au départ : arbres retirés par une Percée | B1_DEBUTANT | 23.10 arbres sur 100 [22.70 ; 23.50], descriptif | 768 parties |
| Sur 100 arbres au départ : arbres retirés par une Coupe rase | B1_DEBUTANT | 28.50 arbres sur 100 [27.80 ; 29.20], descriptif | 768 parties |
| Sur 100 arbres au départ : bois retiré par la Coupe rase au cœur | B1_DEBUTANT | 24.20 arbres sur 100 [23.60 ; 24.80], descriptif | 768 parties |
| Sur 100 arbres au départ : arbres debout | B3_ATTENTIF | 58.90 arbres sur 100 [57.90 ; 59.90], descriptif | 768 parties |
| Sur 100 arbres au départ : arbres repoussés au Décompte | B3_ATTENTIF | 8.10 arbres sur 100 [7.80 ; 8.40], descriptif | 768 parties |
| Sur 100 arbres au départ : arbres restés souches | B3_ATTENTIF | 1.60 arbres sur 100 [1.40 ; 1.90], descriptif | 768 parties |
| Sur 100 arbres au départ : arbres retirés par une Percée | B3_ATTENTIF | 15.40 arbres sur 100 [14.90 ; 15.80], descriptif | 768 parties |
| Sur 100 arbres au départ : arbres retirés par une Coupe rase | B3_ATTENTIF | 16.00 arbres sur 100 [15.30 ; 16.70], descriptif | 768 parties |
| Sur 100 arbres au départ : bois retiré par la Coupe rase au cœur | B3_ATTENTIF | 13.00 arbres sur 100 [12.40 ; 13.70], descriptif | 768 parties |
| Sur 100 arbres au départ : arbres debout | B4_EXPERT | 58.50 arbres sur 100 [57.40 ; 59.60], descriptif | 768 parties |
| Sur 100 arbres au départ : arbres repoussés au Décompte | B4_EXPERT | 7.80 arbres sur 100 [7.50 ; 8.10], descriptif | 768 parties |
| Sur 100 arbres au départ : arbres restés souches | B4_EXPERT | 1.70 arbres sur 100 [1.40 ; 1.90], descriptif | 768 parties |
| Sur 100 arbres au départ : arbres retirés par une Percée | B4_EXPERT | 14.20 arbres sur 100 [13.70 ; 14.70], descriptif | 768 parties |
| Sur 100 arbres au départ : arbres retirés par une Coupe rase | B4_EXPERT | 17.80 arbres sur 100 [17.10 ; 18.60], descriptif | 768 parties |
| Sur 100 arbres au départ : bois retiré par la Coupe rase au cœur | B4_EXPERT | 14.90 arbres sur 100 [14.30 ; 15.60], descriptif | 768 parties |

## tir-causes-b3-b4

23 déc. 2026 · historique · commit `8c2ef36` · `labo.py causes --bots B3_ATTENTIF,B4_EXPERT --parties 576 --budget-s 3000 --workers 4 --question Par ou les deux familles de bots different-elles ?`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Sur 100 arbres au départ : arbres debout | B3_ATTENTIF | 58.80 arbres sur 100 [57.70 ; 59.90], descriptif | 576 parties |
| Sur 100 arbres au départ : arbres repoussés au Décompte | B3_ATTENTIF | 8.10 arbres sur 100 [7.80 ; 8.50], descriptif | 576 parties |
| Sur 100 arbres au départ : arbres restés souches | B3_ATTENTIF | 1.70 arbres sur 100 [1.40 ; 1.90], descriptif | 576 parties |
| Sur 100 arbres au départ : arbres retirés par une Percée | B3_ATTENTIF | 15.30 arbres sur 100 [14.80 ; 15.90], descriptif | 576 parties |
| Sur 100 arbres au départ : arbres retirés par une Coupe rase | B3_ATTENTIF | 16.10 arbres sur 100 [15.30 ; 16.90], descriptif | 576 parties |
| Sur 100 arbres au départ : arbres debout | B4_EXPERT | 58.70 arbres sur 100 [57.40 ; 60.00], descriptif | 576 parties |
| Sur 100 arbres au départ : arbres repoussés au Décompte | B4_EXPERT | 7.80 arbres sur 100 [7.40 ; 8.20], descriptif | 576 parties |
| Sur 100 arbres au départ : arbres restés souches | B4_EXPERT | 1.60 arbres sur 100 [1.40 ; 1.90], descriptif | 576 parties |
| Sur 100 arbres au départ : arbres retirés par une Percée | B4_EXPERT | 14.00 arbres sur 100 [13.40 ; 14.60], descriptif | 576 parties |
| Sur 100 arbres au départ : arbres retirés par une Coupe rase | B4_EXPERT | 17.80 arbres sur 100 [16.90 ; 18.70], descriptif | 576 parties |

## tir-banc-v4-labo-mesure

23 déc. 2026 · historique · commit `160989c` · `labo.py banc --taille complet --etiquette labo-mesure --workers 4`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Score au banc commun | B0_UNIFORME | 17.95 arbres [17.34 ; 18.57], descriptif | 394 parties |
| Score au banc commun | B1_DEBUTANT | 20.34 arbres [19.69 ; 20.99], descriptif | 394 parties |
| Score au banc commun | B2_FAMILIAL | 21.97 arbres [21.25 ; 22.69], descriptif | 394 parties |
| Score au banc commun | B3_ATTENTIF | 35.37 arbres [34.46 ; 36.28], descriptif | 394 parties |
| Score au banc commun | B4_EXPERT | 35.71 arbres [34.72 ; 36.71], descriptif | 394 parties |
| Score au banc commun | B5_QUASI_OPTIMAL | 34.64 arbres [33.67 ; 35.61], descriptif | 394 parties |

## tir-banc-v3-labo-mesure

23 déc. 2026 · historique · commit `1c5e027` · `labo.py banc --taille complet --etiquette labo-mesure`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Score au banc commun | B0_UNIFORME | 17.88 arbres [17.26 ; 18.50], descriptif | 394 parties |
| Score au banc commun | B1_DEBUTANT | 19.86 arbres [19.22 ; 20.50], descriptif | 394 parties |
| Score au banc commun | B2_FAMILIAL | 21.59 arbres [20.86 ; 22.31], descriptif | 394 parties |
| Score au banc commun | B3_ATTENTIF | 35.64 arbres [34.70 ; 36.59], descriptif | 394 parties |
| Score au banc commun | B4_EXPERT | 34.92 arbres [33.96 ; 35.89], descriptif | 394 parties |
| Score au banc commun | B5_QUASI_OPTIMAL | 34.89 arbres [33.97 ; 35.82], descriptif | 394 parties |

## tir-banc-v2-labo-mesure

23 déc. 2026 · historique · commit `b27d1e3` · `labo.py banc --taille complet --etiquette labo-mesure`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Score au banc commun | B0_UNIFORME | 17.88 arbres [17.26 ; 18.50], descriptif | 394 parties |
| Score au banc commun | B1_DEBUTANT | 19.86 arbres [19.22 ; 20.50], descriptif | 394 parties |
| Score au banc commun | B2_FAMILIAL | 21.59 arbres [20.86 ; 22.31], descriptif | 394 parties |
| Score au banc commun | B3_ATTENTIF | 35.64 arbres [34.70 ; 36.59], descriptif | 394 parties |
| Score au banc commun | B4_EXPERT | 34.92 arbres [33.96 ; 35.89], descriptif | 394 parties |
| Score au banc commun | B5_QUASI_OPTIMAL | 34.89 arbres [33.97 ; 35.82], descriptif | 394 parties |

## tir-banc-labo-mesure-avant-correction

23 déc. 2026 · historique · commit `175c3c3` · `labo.py banc --taille complet --etiquette labo-mesure-avant-correction`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Score au banc commun | B0_UNIFORME | 17.88 arbres [17.26 ; 18.50], descriptif | 394 parties |
| Score au banc commun | B1_DEBUTANT | 19.86 arbres [19.22 ; 20.50], descriptif | 394 parties |
| Score au banc commun | B2_FAMILIAL | 21.58 arbres [20.86 ; 22.31], descriptif | 394 parties |
| Score au banc commun | B3_ATTENTIF | 25.18 arbres [24.39 ; 25.96], descriptif | 394 parties |
| Score au banc commun | B4_EXPERT | 34.70 arbres [33.71 ; 35.69], descriptif | 394 parties |

## tir-banc-avant-correction-2

23 déc. 2026 · historique · commit `c33c027` · `labo.py banc --taille complet --etiquette labo-mesure-avant-correction`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Score au banc commun | B0_UNIFORME | 17.88 arbres [17.26 ; 18.50], descriptif | 394 parties |
| Score au banc commun | B1_DEBUTANT | 19.86 arbres [19.22 ; 20.50], descriptif | 394 parties |
| Score au banc commun | B2_FAMILIAL | 21.58 arbres [20.86 ; 22.31], descriptif | 394 parties |
| Score au banc commun | B3_ATTENTIF | 25.18 arbres [24.39 ; 25.96], descriptif | 394 parties |
| Score au banc commun | B4_EXPERT | 34.70 arbres [33.71 ; 35.69], descriptif | 394 parties |

## tir-banc-apres-recalage-b3

23 déc. 2026 · historique · commit `00de5f5` · `labo.py banc --taille complet --etiquette labo-mesure-b3-recale`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Score au banc commun | B0_UNIFORME | 17.88 arbres [17.26 ; 18.50], descriptif | 394 parties |
| Score au banc commun | B1_DEBUTANT | 19.86 arbres [19.22 ; 20.50], descriptif | 394 parties |
| Score au banc commun | B2_FAMILIAL | 21.58 arbres [20.86 ; 22.31], descriptif | 394 parties |
| Score au banc commun | B3_ATTENTIF | 35.78 arbres [34.84 ; 36.73], descriptif | 394 parties |
| Score au banc commun | B4_EXPERT | 34.69 arbres [33.70 ; 35.68], descriptif | 394 parties |

## tir-banc-apres-b4-options

23 déc. 2026 · historique · commit `e5dd75a` · `labo.py banc --taille complet --etiquette labo-mesure-b4-options`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Score au banc commun | B0_UNIFORME | 17.88 arbres [17.26 ; 18.50], descriptif | 394 parties |
| Score au banc commun | B1_DEBUTANT | 19.86 arbres [19.22 ; 20.50], descriptif | 394 parties |
| Score au banc commun | B2_FAMILIAL | 21.59 arbres [20.86 ; 22.31], descriptif | 394 parties |
| Score au banc commun | B3_ATTENTIF | 35.64 arbres [34.70 ; 36.59], descriptif | 394 parties |
| Score au banc commun | B4_EXPERT | 34.84 arbres [33.86 ; 35.82], descriptif | 394 parties |

## tir-apport-b4

23 déc. 2026 · historique · commit `4940eea` · `labo.py apport --fort B4_EXPERT --neutre B1_DEBUTANT --blocs 192 --budget-s 3000 --workers 4 --question Le poids de chaque Peuple tient-il avec le bot expert ?`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Équipe toute B4_EXPERT moins équipe toute B1_DEBUTANT | B4_EXPERT, B1_DEBUTANT | +13.42 arbres [+12.45 ; +14.39], établi | 192 blocs |
| Apport du jeu des MAMMIFERES (siège tenu par B4_EXPERT au lieu de B1_DEBUTANT) | B4_EXPERT, B1_DEBUTANT | +1.36 arbres [+0.98 ; +1.73], établi | 144 blocs |
| Apport du jeu des REPTILES (siège tenu par B4_EXPERT au lieu de B1_DEBUTANT) | B4_EXPERT, B1_DEBUTANT | +3.84 arbres [+3.43 ; +4.26], établi | 145 blocs |
| Apport du jeu des OISEAUX (siège tenu par B4_EXPERT au lieu de B1_DEBUTANT) | B4_EXPERT, B1_DEBUTANT | +1.36 arbres [+0.94 ; +1.79], établi | 144 blocs |
| Apport du jeu des HUMAINS (siège tenu par B4_EXPERT au lieu de B1_DEBUTANT) | B4_EXPERT, B1_DEBUTANT | +6.89 arbres [+6.31 ; +7.47], établi | 144 blocs |
| Apport du jeu des ENTITES (siège tenu par B4_EXPERT au lieu de B1_DEBUTANT) | B4_EXPERT, B1_DEBUTANT | +2.59 arbres [+2.19 ; +2.99], établi | 144 blocs |
| Apport du jeu des INSECTES (siège tenu par B4_EXPERT au lieu de B1_DEBUTANT) | B4_EXPERT, B1_DEBUTANT | +1.84 arbres [+1.49 ; +2.20], établi | 143 blocs |

## tir-appariement-b4

23 déc. 2026 · historique · commit `a9f58e2` · `labo.py comparer --reference-bot B4_EXPERT --variante-bot B4_SANS_APPARIEMENT --question Que rapporte la convention d'appariement au bot expert ? --seuil 1 --precision 0.3 --max-paires 3072 --budget-s 2400 --workers 4`

| Mesure | Bots | Résultat | Taille |
| --- | --- | --- | --- |
| Que rapporte la convention d'appariement au bot expert ? — B4_SANS_APPARIEMENT moins B4_EXPERT | B4_EXPERT, B4_SANS_APPARIEMENT | -2.46 arbres [-2.75 ; -2.17], établi | 1536 paires |
