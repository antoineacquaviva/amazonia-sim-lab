# Dossier des parties-témoins jumelles — Coordination & Paravents (`v7.4` · `etude_coordination_paravent_v9_0_blanc`)

Ce dossier rejoue **pas à pas, du Tour 1 à la clôture**, les tirages-témoins sélectionnés automatiquement sur la campagne intégrale des **197 cercles** (`3` à `6` joueurs), à maîtrise tactique `B2` strictement constante et sur graines aléatoires strictement identiques à l'ouverture de la partie :
- **`A` (Aveugle complet)** : aucun joueur ne voit les paravents (pas même le sien) avant la révélation ; seule la déconfliction publique sur le plateau est active.
- **`C1-Public` (Autosuffisance + déconfliction publique)** : chacun voit uniquement son propre paravent et évite les collisions publiques sur le plateau, sans émettre ni déduire aucun signal privé sur les paravents voisins.
- **`C2` (Coordination muette Réflexion / Définitif — Jeu réel `v7.4`)** : chacun voit son paravent et coordonne ses poses via l'ordre d'urgence et les réajustements silencieux entre *Réflexion* et *Définitif*.
- **`B` (Plafond à paravents ouverts)** : toute la table voit d'emblée tous les paravents dès le début de l'Étape 2.

- **Traces interactives (`human_trace_1.0`)** : `docs/traces/traces_etude_coordination_paravent_v9_0_blanc.jsonl` (`1014` décisions ouvrables dans `docs/human_logger.html`)

## Repères globaux de la campagne de référence

- **Poids total des paravents (`B - A`)** : **+18.39 pts**
- **Part absorbée en autosuffisance (`C1-Public - A`)** : **+5.43 pts**
- **Valeur pure de la coordination muette (`C2 - C1-Public`)** : **+1.46 pts**
- **Gain global de coordination (`C2 - C1-Silo`)** : **+4.45 pts**
- **Friction résiduelle du silence (`B - C2`)** : **+11.50 pts**

---

## Cas 2 — Limite du silence (friction incompressible)

> B surpasse nettement C2 sur une urgence asymétrique ou multiple qui n'a pas pu circuler par les seuls signaux silencieux.

- **Identifiant du tirage** : `etude_coordination_paravent_v9_0_blanc__twin01_N4-HROE_r21` | **Cercle** : `N4-HROE` (4 joueurs : J1:H — J2:R — J3:O — J4:E · dotation initiale `44` arbres) | **Graine** : `seed=20261210, rep=21`

### Bilan final comparé sur ce même tirage

| Régime | Arbres sauvés | Taux de survie | Écart vs `A` | Fin de partie | Tour de clôture |
|---|---:|---:|---:|---|---:|
| **`A`** | `16 / 44` | **36.36 %** | +0.00 pts | Tour 7 atteint | `T7` |
| **`C1-Public`** | `19 / 44` | **43.18 %** | +6.82 pts | Tour 7 atteint | `T7` |
| **`C2`** | `19 / 44` | **43.18 %** | +6.82 pts | Tour 7 atteint | `T7` |
| **`B`** | `33 / 44` | **75.00 %** | +38.64 pts | Tour 7 atteint | `T7` |

### Chronique pas à pas (Tour par Tour sous `A`, `C1-Public`, `C2`, `B`)

#### Tour 1

- **Paravents tirés (communs aux régimes)** : J1(H): Abatteuse(R:r2.p3) dés=(6,0)->col. 6 ; J2(R): Bulldozer(H:r1.p2) dés=(3,0)->col. 3 ; J3(O): Abatteuse(O:r3.p3) dés=(3,2)->col. 0 ; J4(E): Abatteuse(H:r1.p3) dés=(5,0)->col. 5

| Régime | Poses `2.1` | Poses `2.2` Réflexion | Poses `2.2` Définitif (⚡ réajustements) | Résolution `3.1–5.2` (Projets, Ouverture, Actions) | Coupe / Démont. / Reste |
|---|---|---|---|---|---|
| `A` | J1(H): Lisière(R1#7), J2(R): Lisière(R1#7), J3(O): Forêt(E:r4.p2), J4(E): Forêt(E:r4.p2) | J1(H): Lisière(R2#6), J2(R): Lisière(R2#6), J3(O): Lisière(R9#5), J4(E): Lisière(R9#5) | J1(H): Lisière(R2#6), J2(R): Lisière(R2#6), J3(O): Lisière(R9#5), J4(E): Lisière(R9#5) | 3.1: Construction(R9#5), Construction(R2#6), Construction(R1#7) · Le Patron inspecte r4(E) | **-6 a.** / 0 dém. → `38 a.` |
| `C1-Public` | J1(H): Forêt(E:r4.p2), J2(R): Lisière(R9#5), J3(O): Forêt(O:r3.p4), J4(E): Forêt(E:r4.p2) | J1(H): Lisière(R1#7), J2(R): Lisière(R2#6), J3(O): Lisière(R1#7), J4(E): Lisière(R9#5) | J1(H): Lisière(R1#7), J2(R): Lisière(R2#6), J3(O): Lisière(R1#7), J4(E): Lisière(R9#5) | 3.1: Construction(R9#5), Construction(R1#7) · Le Patron inspecte r4(E) | **-6 a.** / 0 dém. → `38 a.` |
| `C2` | J1(H): Forêt(E:r4.p2), J2(R): Lisière(R9#5), J3(O): Lisière(R9#5), J4(E): Forêt(E:r4.p2) | J1(H): Lisière(R4#0), J2(R): Lisière(R1#7), J3(O): Lisière(R4#0), J4(E): Lisière(R1#7) | J1(H): Lisière(R4#0), J2(R): Lisière(R1#7), J3(O): Lisière(R4#0), J4(E): Lisière(R1#7) | 3.1: Construction(R4#0), Construction(R9#5), Construction(R1#7) · Le Patron inspecte r4(E) | **-6 a.** / 0 dém. → `38 a.` |
| `B` | J1(H): Forêt(O:r3.p4), J2(R): Forêt(H:r1.p3), J3(O): Forêt(O:r3.p4), J4(E): Forêt(H:r1.p3) | J1(H): Lisière(R1#7), J2(R): Lisière(R9#5), J3(O): Lisière(R1#7), J4(E): Forêt(O:r3.p4) | J1(H): Lisière(R1#7), J2(R): Lisière(R9#5), J3(O): Lisière(R1#7), J4(E): Forêt(O:r3.p4) | 3.1: Construction(R1#7) · Le Patron inspecte r4(E) | **-4 a.** / 0 dém. → `40 a.` |

#### Tour 2

- **État & Paravents par régime** *(après divergence d'historique aux tours précédents)* :
  - `A` (38a fin tour) — Paravents : J1(H): Abatteuse(E:r4.p3) dés=(5,0)->col. 5 [Altérée] ; J2(R): Abatteuse(O:r3.p4) dés=(4,0)->col. 4 ; J3(O): jeton=24 ; J4(E): jeton=26
  - `C1-Public` (36a fin tour) — Paravents : J1(H): Bulldozer(H:r1.p2) dés=(5,0)->col. 5 ; J2(R): Bulldozer(E:r4.p2) dés=(4,0)->col. 4 ; J3(O): jeton=20 ; J4(E): Bulldozer(O:r3.p2) dés=(6,0)->col. 6
  - `C2` (38a fin tour) — Paravents : J1(H): Abatteuse(E:r4.p3) dés=(5,0)->col. 5 [Altérée] ; J2(R): Abatteuse(O:r3.p4) dés=(4,0)->col. 4 ; J3(O): jeton=26 ; J4(E): jeton=20
  - `B` (39a fin tour) — Paravents : J1(H): Bulldozer(H:r1.p3) dés=(5,0)->col. 5 ; J2(R): Bulldozer(E:r4.p2) dés=(4,0)->col. 4 ; J3(O): Abatteuse(E:r4.p3) dés=(3,4)->col. 0 [Altérée] ; J4(E): Abatteuse(H:r1.p3) dés=(6,0)->col. 6

| Régime | Poses `2.1` | Poses `2.2` Réflexion | Poses `2.2` Définitif (⚡ réajustements) | Résolution `3.1–5.2` (Projets, Ouverture, Actions) | Coupe / Démont. / Reste |
|---|---|---|---|---|---|
| `A` | J1(H): Lisière(G9#1), J2(R): Lisière(G9#1), J3(O): ('SABOTAGE_SAC', -1, -1), J4(E): ('SABOTAGE_SAC', -1, -1) | J1(H): Lisière(G5#2), J2(R): Lisière(G5#2), J3(O): Forêt(E:r4.p2), J4(E): Forêt(E:r4.p2) | J1(H): Lisière(G5#2), J2(R): Lisière(G5#2), J3(O): Forêt(E:r4.p2), J4(E): Forêt(E:r4.p2) | 3.1: Construction(G9#1), Construction(G5#2) · Le Patron inspecte r4(E) · J4(E) Sabotage->Abatteuse(O:r3) [Sabotage], J3(O) Sabotage->Abatteuse(O:r3) [Sabotage] | **-1 a.** / 0 dém. → `38 a.` |
| `C1-Public` | J1(H): ('SABOTAGE_SAC', -1, -1), J2(R): Forêt(E:r4.p3), J3(O): ('SABOTAGE_SAC', -1, -1), J4(E): ('SABOTAGE_SAC', -1, -1) | J1(H): Lisière(G5#2), J2(R): Forêt(E:r4.p3), J3(O): Forêt(E:r4.p2), J4(E): Forêt(E:r4.p2) | J1(H): Lisière(G5#2), J2(R): Forêt(E:r4.p3), J3(O): Forêt(E:r4.p2), J4(E): Forêt(E:r4.p2) | Le Patron inspecte r4(E) · J3(O) Sabotage->Bulldozer(O:r3) [Sabotage] | **-2 a.** / 0 dém. → `36 a.` |
| `C2` | J1(H): ('SABOTAGE_SAC', -1, -1), J2(R): Lisière(G5#2), J3(O): Lisière(G5#2), J4(E): ('SABOTAGE_SAC', -1, -1) | J1(H): Forêt(E:r4.p2), J2(R): Forêt(O:r3.p5), J3(O): Lisière(G9#1), J4(E): Forêt(E:r4.p2) | J1(H): Forêt(E:r4.p2), J2(R): Forêt(O:r3.p5), J3(O): Lisière(G9#1), J4(E): Forêt(E:r4.p2) | 3.1: Construction(G5#2) · Le Patron inspecte r4(E) · J4(E) Sabotage->Abatteuse(O:r3) [Sabotage], J3(O) Sabotage->Abatteuse(O:r3) [Sabotage] | **-1 a.** / 0 dém. → `38 a.` |
| `B` | J1(H): Forêt(E:r4.p2), J2(R): Forêt(E:r4.p2), J3(O): Forêt(E:r4.p3), J4(E): Forêt(E:r4.p3) | J1(H): Rêve(col. 6), J2(R): Lisière(G6#3), J3(O): Lisière(G9#1), J4(E): Lisière(G6#3) | J1(H): Rêve(col. 6), J2(R): Lisière(G6#3), J3(O): Lisière(G9#1), J4(E): Lisière(G6#3) | 3.1: Construction(G6#3) · Le Patron inspecte r4(E) | **-2 a.** / 0 dém. → `39 a.` |

#### Tour 3 — 🎯 TOUR CHARNIÈRE DE DIVERGENCE

- **État & Paravents par régime** *(après divergence d'historique aux tours précédents)* :
  - `A` (29a fin tour) — Paravents : J1(H): Bulldozer(O:r3.p2) dés=(4,0)->col. 4 ; J2(R): Abatteuse(O:r3.p4) dés=(3,0)->col. 3 ; J3(O): Bulldozer(H:r1.p2) dés=(6,2)->col. 0 ; J4(E): Abatteuse(H:r1.p2) dés=(1,0)->col. 1
  - `C1-Public` (29a fin tour) — Paravents : J1(H): Bulldozer(O:r3.p2) dés=(4,0)->col. 4 ; J2(R): Bulldozer(E:r4.p3) dés=(3,0)->col. 3 ; J3(O): Bulldozer(R:r2.p2) dés=(6,2)->col. 0 ; J4(E): Abatteuse(O:r3.p4) dés=(1,0)->col. 1
  - `C2` (29a fin tour) — Paravents : J1(H): Bulldozer(O:r3.p2) dés=(4,0)->col. 4 ; J2(R): Abatteuse(O:r3.p4) dés=(3,0)->col. 3 ; J3(O): Bulldozer(H:r1.p2) dés=(6,2)->col. 0 ; J4(E): Abatteuse(H:r1.p2) dés=(1,0)->col. 1
  - `B` (39a fin tour) — Paravents : J1(H): Bulldozer(R:r2.p2) dés=(4,0)->col. 4 ; J2(R): Bulldozer(O:r3.p2) dés=(3,0)->col. 3 ; J3(O): Abatteuse(R:r2.p3) dés=(6,2)->col. 0 ; J4(E): Abatteuse(E:r4.p2) dés=(1,0)->col. 1

| Régime | Poses `2.1` | Poses `2.2` Réflexion | Poses `2.2` Définitif (⚡ réajustements) | Résolution `3.1–5.2` (Projets, Ouverture, Actions) | Coupe / Démont. / Reste |
|---|---|---|---|---|---|
| `A` | J1(H): Forêt(E:r4.p3), J2(R): Lisière(G6#3), J3(O): Lisière(G6#3), J4(E): Forêt(E:r4.p3) | J1(H): Forêt(O:r3.p5), J2(R): Lisière(G12#4), J3(O): Lisière(G12#4), J4(E): Rêve(col. 6) | J1(H): Forêt(O:r3.p5), J2(R): Lisière(G12#4), J3(O): Lisière(G12#4), J4(E): Rêve(col. 6) | 3.1: Construction(G6#3), Construction(G12#4) · Le Patron inspecte r4(E) | **-11 a.** / 0 dém. → `29 a.` |
| `C1-Public` | J1(H): Lisière(G9#1), J2(R): Lisière(G5#2), J3(O): ('SABOTAGE_SAC', -1, -1), J4(E): ('SABOTAGE_SAC', -1, -1) | J1(H): Lisière(G5#2), J2(R): Forêt(E:r4.p4), J3(O): Forêt(R:r2.p1), J4(E): Lisière(G9#1) | J1(H): Lisière(G5#2), J2(R): Forêt(E:r4.p4), J3(O): Forêt(R:r2.p1), J4(E): Lisière(G9#1) | 3.1: Construction(G9#1), Construction(G5#2) · Le Patron inspecte r4(E) | **-8 a.** / 0 dém. → `29 a.` |
| `C2` | J1(H): Forêt(E:r4.p3), J2(R): Lisière(G6#3), J3(O): Rêve(col. 6), J4(E): Forêt(E:r4.p3) | J1(H): Lisière(G6#3), J2(R): Forêt(O:r3.p5), J3(O): Forêt(H:r1.p1), J4(E): Forêt(O:r3.p5) | J1(H): Lisière(G6#3), J2(R): Forêt(O:r3.p5), J3(O): Forêt(H:r1.p1), J4(E): Forêt(O:r3.p5) | 3.1: Construction(G6#3) · Le Patron inspecte r4(E) | **-11 a.** / 0 dém. → `29 a.` |
| `B` | J1(H): Forêt(E:r4.p3), J2(R): Forêt(R:r2.p3), J3(O): Forêt(O:r3.p3), J4(E): Forêt(E:r4.p3) | J1(H): Forêt(R:r2.p3), J2(R): Forêt(O:r3.p3), J3(O): Lisière(R9#5), J4(E): Lisière(R9#5) | J1(H): Forêt(R:r2.p3), J2(R): Forêt(O:r3.p3), J3(O): Lisière(R9#5), J4(E): Lisière(R9#5) | 3.1: Construction(R9#5) · Le Patron inspecte r4(E) | **-0 a.** / 0 dém. → `39 a.` |

#### Tour 4

- **État & Paravents par régime** *(après divergence d'historique aux tours précédents)* :
  - `A` (28a fin tour) — Paravents : J1(H): jeton=20 ; J2(R): Bulldozer(H:r1.p5) dés=(5,0)->col. 5 ; J3(O): Bulldozer(E:r4.p2) dés=(1,3)->col. 0 ; J4(E): Abatteuse(H:r1.p2) dés=(4,0)->col. 4
  - `C1-Public` (26a fin tour) — Paravents : J1(H): jeton=24 ; J2(R): Abatteuse(O:r3.p4) dés=(5,0)->col. 5 ; J3(O): Abatteuse(R:r2.p3) dés=(1,3)->col. 0 ; J4(E): Abatteuse(E:r4.p3) dés=(4,0)->col. 4 [Altérée]
  - `C2` (24a fin tour) — Paravents : J1(H): Abatteuse(H:r1.p2) dés=(6,0)->col. 6 ; J2(R): Abatteuse(O:r3.p2) dés=(5,0)->col. 5 ; J3(O): Bulldozer(E:r4.p2) dés=(1,3)->col. 0 ; J4(E): Abatteuse(E:r4.p2) dés=(4,0)->col. 4
  - `B` (38a fin tour) — Paravents : J1(H): Abatteuse(R:r2.p2) dés=(6,0)->col. 6 ; J2(R): Bulldozer(O:r3.p3) dés=(5,0)->col. 5 ; J3(O): Abatteuse(E:r4.p3) dés=(1,3)->col. 0 ; J4(E): Bulldozer(R:r2.p3) dés=(4,0)->col. 4

| Régime | Poses `2.1` | Poses `2.2` Réflexion | Poses `2.2` Définitif (⚡ réajustements) | Résolution `3.1–5.2` (Projets, Ouverture, Actions) | Coupe / Démont. / Reste |
|---|---|---|---|---|---|
| `A` | J1(H): ('SABOTAGE_SAC', -1, -1), J2(R): Forêt(H:r1.p5), J3(O): Forêt(H:r1.p5), J4(E): Forêt(H:r1.p5) | J1(H): Forêt(O:r3.p2), J2(R): Lisière(R4#0), J3(O): Lisière(R4#0), J4(E): Forêt(O:r3.p2) | J1(H): Forêt(O:r3.p2), J2(R): Lisière(R4#0), J3(O): Lisière(R4#0), J4(E): Forêt(O:r3.p2) | 3.1: Construction(R4#0) · Le Patron inspecte r4(E) · J1(H) Sabotage->Bulldozer(H:r1) [Sabotage] | **-1 a.** / 0 dém. → `28 a.` |
| `C1-Public` | J1(H): Lisière(G12#4), J2(R): Lisière(G6#3), J3(O): ('SABOTAGE_SAC', -1, -1), J4(E): ('SABOTAGE_SAC', -1, -1) | J1(H): Forêt(O:r3.p4), J2(R): Rêve(col. 6), J3(O): Lisière(G12#4), J4(E): Lisière(G6#3) | J1(H): Forêt(O:r3.p4), J2(R): Rêve(col. 6), J3(O): Lisière(G12#4), J4(E): Lisière(G6#3) | 3.1: Construction(G6#3), Construction(G12#4) · Engagement standard · J1(H) Sabotage->Bulldozer(E:r4) [Sabotage] | **-3 a.** / 0 dém. → `26 a.` |
| `C2` | J1(H): ('SABOTAGE_SAC', -1, -1), J2(R): Lisière(R9#5), J3(O): Forêt(E:r4.p2), J4(E): ('SABOTAGE_SAC', -1, -1) | J1(H): Forêt(H:r1.p1), J2(R): Forêt(O:r3.p2), J3(O): ('SABOTAGE_SAC', -1, -1), J4(E): Lisière(R9#5) | J1(H): Forêt(H:r1.p1), J2(R): Forêt(O:r3.p2), J3(O): ('SABOTAGE_SAC', -1, -1), J4(E): Lisière(R9#5) | 3.1: Construction(R9#5) · Le Patron inspecte r4(E) | **-5 a.** / 1 dém. → `24 a.` |
| `B` | J1(H): Forêt(R:r2.p1), J2(R): Forêt(E:r4.p3), J3(O): Forêt(E:r4.p3), J4(E): Forêt(E:r4.p3) | J1(H): Rêve(col. 5), J2(R): Forêt(R:r2.p1), J3(O): Forêt(R:r2.p4), J4(E): Rêve(col. 5) | J1(H): Rêve(col. 5), J2(R): Forêt(R:r2.p1), J3(O): Forêt(R:r2.p4), J4(E): Rêve(col. 5) | Le Patron inspecte r4(E) | **-1 a.** / 0 dém. → `38 a.` |

#### Tour 5

- **État & Paravents par régime** *(après divergence d'historique aux tours précédents)* :
  - `A` (24a fin tour) — Paravents : J1(H): Abatteuse(O:r3.p2) dés=(4,0)->col. 4 ; J2(R): Abatteuse(E:r4.p2) dés=(6,0)->col. 6 ; J3(O): Abatteuse(H:r1.p5) dés=(5,5)->col. 5 ; J4(E): Bulldozer(O:r3.p2) dés=(6,0)->col. 6
  - `C1-Public` (24a fin tour) — Paravents : J1(H): jeton=26 ; J2(R): Bulldozer(E:r4.p3) dés=(6,0)->col. 6 ; J3(O): Bulldozer(H:r1.p2) dés=(5,5)->col. 5 ; J4(E): Bulldozer(R:r2.p3) dés=(6,0)->col. 6
  - `C2` (24a fin tour) — Paravents : J1(H): Abatteuse(E:r4.p4) dés=(4,0)->col. 4 ; J2(R): Abatteuse(R:r2.p3) dés=(6,0)->col. 6 ; J3(O): Abatteuse(O:r3.p1) dés=(5,5)->col. 5 ; J4(E): jeton=26
  - `B` (37a fin tour) — Paravents : J1(H): Abatteuse(E:r4.p3) dés=(4,0)->col. 4 ; J2(R): Bulldozer(H:r1.p2) dés=(6,0)->col. 6 ; J3(O): Abatteuse(H:r1.p2) dés=(5,5)->col. 5 ; J4(E): Abatteuse(R:r2.p2) dés=(6,0)->col. 6

| Régime | Poses `2.1` | Poses `2.2` Réflexion | Poses `2.2` Définitif (⚡ réajustements) | Résolution `3.1–5.2` (Projets, Ouverture, Actions) | Coupe / Démont. / Reste |
|---|---|---|---|---|---|
| `A` | J1(H): Forêt(O:r3.p2), J2(R): Forêt(H:r1.p5), J3(O): Forêt(H:r1.p5), J4(E): Forêt(H:r1.p5) | J1(H): Forêt(O:r3.p2), J2(R): Forêt(E:r4.p1), J3(O): Forêt(E:r4.p1), J4(E): Forêt(O:r3.p2) | J1(H): Forêt(O:r3.p2), J2(R): Forêt(E:r4.p1), J3(O): Forêt(E:r4.p1), J4(E): Forêt(O:r3.p2) | — | **-4 a.** / 0 dém. → `24 a.` |
| `C1-Public` | J1(H): Forêt(O:r3.p2), J2(R): Lisière(R2#6), J3(O): Lisière(R2#6), J4(E): ('SABOTAGE_SAC', -1, -1) | J1(H): Lisière(R9#5), J2(R): Forêt(O:r3.p2), J3(O): Forêt(O:r3.p2), J4(E): Lisière(R9#5) | J1(H): Lisière(R9#5), J2(R): Forêt(O:r3.p2), J3(O): Forêt(O:r3.p2), J4(E): Lisière(R9#5) | 3.1: Construction(R9#5), Construction(R2#6) · Engagement standard · J1(H) Sabotage->Bulldozer(H:r1) [Sabotage] | **-3 a.** / 0 dém. → `24 a.` |
| `C2` | J1(H): ('SABOTAGE_SAC', -1, -1), J2(R): Lisière(G9#1), J3(O): Forêt(O:r3.p1), J4(E): ('SABOTAGE_SAC', -1, -1) | J1(H): Lisière(G9#1), J2(R): Lisière(R2#6), J3(O): ('SABOTAGE_SAC', -1, -1), J4(E): Forêt(O:r3.p1) | J1(H): Lisière(G9#1), J2(R): Lisière(R2#6), J3(O): ('SABOTAGE_SAC', -1, -1), J4(E): Forêt(O:r3.p1) | 3.1: Construction(G9#1) · Engagement standard · J4(E) Sabotage->Abatteuse(E:r4) [Sabotage] | **-1 a.** / 0 dém. → `24 a.` |
| `B` | J1(H): Forêt(E:r4.p3), J2(R): Forêt(R:r2.p1), J3(O): Rêve(col. 5), J4(E): Forêt(E:r4.p3) | J1(H): Forêt(E:r4.p3), J2(R): Forêt(R:r2.p1), J3(O): Lisière(G12#4), J4(E): Rêve(col. 5) | J1(H): Forêt(E:r4.p3), J2(R): Forêt(R:r2.p1), J3(O): Lisière(G12#4), J4(E): Rêve(col. 5) | — | **-1 a.** / 0 dém. → `37 a.` |

#### Tour 6

- **État & Paravents par régime** *(après divergence d'historique aux tours précédents)* :
  - `A` (20a fin tour) — Paravents : J1(H): Abatteuse(E:r4.p2) dés=(1,0)->col. 1 ; J2(R): Bulldozer(H:r1.p2) dés=(3,0)->col. 3 ; J3(O): Bulldozer(E:r4.p1) dés=(6,6)->col. 6 ; J4(E): Bulldozer(R:r2.p2) dés=(2,0)->col. 2
  - `C1-Public` (20a fin tour) — Paravents : J1(H): jeton=20 ; J2(R): Bulldozer(E:r4.p3) dés=(3,0)->col. 3 ; J3(O): Bulldozer(O:r3.p2) dés=(6,6)->col. 6 ; J4(E): Abatteuse(H:r1.p2) dés=(2,0)->col. 2
  - `C2` (22a fin tour) — Paravents : J1(H): jeton=20 ; J2(R): Abatteuse(R:r2.p3) dés=(3,0)->col. 3 ; J3(O): Bulldozer(H:r1.p5) dés=(6,6)->col. 6 ; J4(E): Bulldozer(E:r4.p1) dés=(2,0)->col. 2
  - `B` (33a fin tour) — Paravents : J1(H): Bulldozer(O:r3.p3) dés=(1,0)->col. 1 [Altérée] ; J2(R): Abatteuse(O:r3.p4) dés=(3,0)->col. 3 ; J3(O): Bulldozer(H:r1.p2) dés=(6,6)->col. 6 ; J4(E): Abatteuse(H:r1.p2) dés=(2,0)->col. 2 [Altérée]

| Régime | Poses `2.1` | Poses `2.2` Réflexion | Poses `2.2` Définitif (⚡ réajustements) | Résolution `3.1–5.2` (Projets, Ouverture, Actions) | Coupe / Démont. / Reste |
|---|---|---|---|---|---|
| `A` | J1(H): Forêt(O:r3.p2), J2(R): Forêt(R:r2.p1), J3(O): Forêt(O:r3.p2), J4(E): Forêt(O:r3.p2) | J1(H): Forêt(H:r1.p2), J2(R): Forêt(E:r4.p1), J3(O): Forêt(H:r1.p2), J4(E): Forêt(E:r4.p1) | J1(H): Forêt(H:r1.p2), J2(R): Forêt(E:r4.p1), J3(O): Forêt(H:r1.p2), J4(E): Forêt(E:r4.p1) | Engagement standard | **-4 a.** / 0 dém. → `20 a.` |
| `C1-Public` | J1(H): ('SABOTAGE_SAC', -1, -1), J2(R): Forêt(R:r2.p1), J3(O): Forêt(O:r3.p2), J4(E): Forêt(O:r3.p2) | J1(H): Forêt(O:r3.p2), J2(R): Forêt(R:r2.p1), J3(O): Forêt(E:r4.p5), J4(E): Forêt(H:r1.p4) | J1(H): Forêt(O:r3.p2), J2(R): Forêt(R:r2.p1), J3(O): Forêt(E:r4.p5), J4(E): Forêt(H:r1.p4) | Engagement standard · J1(H) Sabotage->Bulldozer(E:r4) [Sabotage] | **-4 a.** / 0 dém. → `20 a.` |
| `C2` | J1(H): ('SABOTAGE_SAC', -1, -1), J2(R): Forêt(H:r1.p5), J3(O): Forêt(O:r3.p1), J4(E): Forêt(E:r4.p2) | J1(H): Forêt(O:r3.p1), J2(R): Forêt(H:r1.p5), J3(O): ('SABOTAGE_SAC', -1, -1), J4(E): Forêt(E:r4.p2) | J1(H): Forêt(O:r3.p1), J2(R): Forêt(H:r1.p5), J3(O): ('SABOTAGE_SAC', -1, -1), J4(E): Forêt(E:r4.p2) | Le Patron inspecte r4(E) · J1(H) Sabotage->Abatteuse(R:r2) [Sabotage] | **-2 a.** / 0 dém. → `22 a.` |
| `B` | J1(H): Forêt(H:r1.p2), J2(R): Forêt(R:r2.p5), J3(O): Forêt(O:r3.p2), J4(E): Forêt(O:r3.p2) | J1(H): Lisière(G5#2), J2(R): Lisière(G9#1), J3(O): Forêt(H:r1.p2), J4(E): Lisière(G9#1) | J1(H): Lisière(G5#2), J2(R): Lisière(G9#1), J3(O): Forêt(H:r1.p2), J4(E): Lisière(G9#1) | 3.1: Construction(G9#1) · Le Patron inspecte r4(E) | **-4 a.** / 0 dém. → `33 a.` |

#### Tour 7

- **État & Paravents par régime** *(après divergence d'historique aux tours précédents)* :
  - `A` (16a fin tour) — Paravents : J1(H): Bulldozer(H:r1.p1) dés=(4,0)->col. 4 ; J2(R): Abatteuse(O:r3.p2) dés=(3,0)->col. 3 ; J3(O): Bulldozer(O:r3.p2) dés=(1,1)->col. 1 ; J4(E): Abatteuse(E:r4.p4) dés=(4,0)->col. 4
  - `C1-Public` (19a fin tour) — Paravents : J1(H): Abatteuse(R:r2.p1) dés=(4,0)->col. 4 ; J2(R): Abatteuse(E:r4.p1) dés=(3,0)->col. 3 ; J3(O): Bulldozer(H:r1.p2) dés=(1,1)->col. 1 ; J4(E): Bulldozer(E:r4.p1) dés=(4,0)->col. 4
  - `C2` (19a fin tour) — Paravents : J1(H): Bulldozer(O:r3.p1) dés=(4,0)->col. 4 ; J2(R): Abatteuse(E:r4.p1) dés=(3,0)->col. 3 ; J3(O): Abatteuse(H:r1.p2) dés=(1,1)->col. 1 ; J4(E): Bulldozer(H:r1.p5) dés=(4,0)->col. 4
  - `B` (33a fin tour) — Paravents : J1(H): Bulldozer(R:r2.p4) dés=(4,0)->col. 4 ; J2(R): Abatteuse(E:r4.p3) dés=(3,0)->col. 3 ; J3(O): Abatteuse(H:r1.p4) dés=(1,1)->col. 1 ; J4(E): Bulldozer(H:r1.p4) dés=(4,0)->col. 4

| Régime | Poses `2.1` | Poses `2.2` Réflexion | Poses `2.2` Définitif (⚡ réajustements) | Résolution `3.1–5.2` (Projets, Ouverture, Actions) | Coupe / Démont. / Reste |
|---|---|---|---|---|---|
| `A` | J1(H): Forêt(H:r1.p1), J2(R): Forêt(O:r3.p2), J3(O): Forêt(O:r3.p2), J4(E): Forêt(O:r3.p2) | J1(H): Forêt(R:r2.p3), J2(R): Forêt(H:r1.p1), J3(O): Forêt(R:r2.p3), J4(E): Forêt(R:r2.p3) | J1(H): Forêt(R:r2.p3), J2(R): Forêt(H:r1.p1), J3(O): Forêt(R:r2.p3), J4(E): Forêt(R:r2.p3) | Le Patron inspecte r2(R) | **-5 a.** / 0 dém. → `16 a.` |
| `C1-Public` | J1(H): Forêt(O:r3.p2), J2(R): Forêt(R:r2.p1), J3(O): Forêt(O:r3.p2), J4(E): Forêt(E:r4.p1) | J1(H): Forêt(O:r3.p2), J2(R): Rêve(col. 5), J3(O): Forêt(E:r4.p1), J4(E): Forêt(R:r2.p1) | J1(H): Forêt(O:r3.p2), J2(R): Rêve(col. 5), J3(O): Forêt(E:r4.p1), J4(E): Forêt(R:r2.p1) | — | **-3 a.** / 0 dém. → `19 a.` |
| `C2` | J1(H): Forêt(O:r3.p1), J2(R): Forêt(H:r1.p5), J3(O): Forêt(O:r3.p1), J4(E): Forêt(E:r4.p1) | J1(H): Forêt(H:r1.p5), J2(R): Forêt(E:r4.p1), J3(O): ('SABOTAGE_SAC', -1, -1), J4(E): Forêt(H:r1.p5) | J1(H): Forêt(H:r1.p5), J2(R): Forêt(E:r4.p1), J3(O): ('SABOTAGE_SAC', -1, -1), J4(E): Forêt(H:r1.p5) | — | **-3 a.** / 0 dém. → `19 a.` |
| `B` | J1(H): Forêt(E:r4.p3), J2(R): Forêt(H:r1.p5), J3(O): Forêt(H:r1.p5), J4(E): Forêt(H:r1.p5) | J1(H): Forêt(E:r4.p3), J2(R): Forêt(E:r4.p3), J3(O): Rêve(col. 5), J4(E): Rêve(col. 5) | J1(H): Forêt(E:r4.p3), J2(R): Forêt(E:r4.p3), J3(O): Rêve(col. 5), J4(E): Rêve(col. 5) | — | **-2 a.** / 0 dém. → `33 a.` |

---

## Cas 3 — Autosuffisance individuelle

> L'emprise des paravents (B - A) est forte, mais C1-Public fait déjà aussi bien que C2 et B : chaque joueur absorbe seul son propre paravent.

- **Identifiant du tirage** : `etude_coordination_paravent_v9_0_blanc__twin02_N5-HEIOR_r82` | **Cercle** : `N5-HEIOR` (5 joueurs : J1:H — J2:E — J3:I — J4:O — J5:R · dotation initiale `55` arbres) | **Graine** : `seed=20261210, rep=82`

### Bilan final comparé sur ce même tirage

| Régime | Arbres sauvés | Taux de survie | Écart vs `A` | Fin de partie | Tour de clôture |
|---|---:|---:|---:|---|---:|
| **`A`** | `16 / 55` | **29.09 %** | +0.00 pts | Tour 7 atteint | `T7` |
| **`C1-Public`** | `30 / 55` | **54.55 %** | +25.46 pts | Tour 7 atteint | `T7` |
| **`C2`** | `31 / 55` | **56.36 %** | +27.27 pts | Tour 7 atteint | `T7` |
| **`B`** | `35 / 55` | **63.64 %** | +34.55 pts | Tour 7 atteint | `T7` |

### Chronique pas à pas (Tour par Tour sous `A`, `C1-Public`, `C2`, `B`)

#### Tour 1 — 🎯 TOUR CHARNIÈRE DE DIVERGENCE

- **Paravents tirés (communs aux régimes)** : J1(H): Abatteuse(H:r1.p3) dés=(3,0)->col. 3 ; J2(E): Bulldozer(H:r1.p2) dés=(3,0)->col. 3 ; J3(I): Abatteuse(I:r3.p3) dés=(3,0)->col. 3 ; J4(O): Bulldozer(E:r2.p2) dés=(4,4)->col. 4 ; J5(R): Abatteuse(R:r5.p3) dés=(2,0)->col. 2

| Régime | Poses `2.1` | Poses `2.2` Réflexion | Poses `2.2` Définitif (⚡ réajustements) | Résolution `3.1–5.2` (Projets, Ouverture, Actions) | Coupe / Démont. / Reste |
|---|---|---|---|---|---|
| `A` | J1(H): Lisière(M5#3), J2(E): Lisière(M5#3), J3(I): Lisière(M3#4), J4(O): Lisière(M3#4), J5(R): Lisière(R4#9) | J1(H): Lisière(R2#1), J2(E): Lisière(R1#0), J3(I): Lisière(R1#0), J4(O): Lisière(R4#9), J5(R): Lisière(R2#1) | J1(H): Lisière(R2#1), J2(E): Lisière(R1#0), J3(I): Lisière(R1#0), J4(O): Lisière(R4#9), J5(R): Lisière(R2#1) | 3.1: Construction(R1#0), Construction(R2#1), Construction(M5#3), Construction(M3#4), Construction(R4#9) · Le Patron inspecte r4(O) | **-10 a.** / 0 dém. → `45 a.` |
| `C1-Public` | J1(H): Lisière(R1#0), J2(E): Lisière(R1#0), J3(I): Lisière(M5#3), J4(O): Lisière(M5#3), J5(R): Forêt(R:r5.p3) | J1(H): Forêt(H:r1.p4), J2(E): Lisière(M3#4), J3(I): Lisière(M3#4), J4(O): Forêt(O:r4.p3), J5(R): Forêt(O:r4.p3) | J1(H): Forêt(H:r1.p4), J2(E): Lisière(M3#4), J3(I): Lisière(M3#4), J4(O): Forêt(O:r4.p3), J5(R): Forêt(O:r4.p3) | 3.1: Construction(R1#0), Construction(M5#3), Construction(M3#4) · Le Patron inspecte r4(O) | **-10 a.** / 0 dém. → `45 a.` |
| `C2` | J1(H): Lisière(M3#4), J2(E): Lisière(M5#3), J3(I): Lisière(M3#4), J4(O): Lisière(M5#3), J5(R): Forêt(R:r5.p3) | J1(H): Forêt(H:r1.p4), J2(E): Forêt(O:r4.p3), J3(I): Forêt(I:r3.p4), J4(O): Forêt(O:r4.p3), J5(R): Forêt(R:r5.p3) | J1(H): Forêt(H:r1.p4), J2(E): Forêt(O:r4.p3), J3(I): Forêt(I:r3.p4), J4(O): Forêt(O:r4.p3), J5(R): Forêt(R:r5.p3) | 3.1: Construction(M5#3), Construction(M3#4) · Le Patron inspecte r4(O) | **-8 a.** / 0 dém. → `47 a.` |
| `B` | J1(H): Lisière(M5#3), J2(E): Lisière(M5#3), J3(I): Lisière(M3#4), J4(O): Lisière(M3#4), J5(R): Forêt(R:r5.p3) | J1(H): Forêt(I:r3.p4), J2(E): Forêt(R:r5.p3), J3(I): Forêt(I:r3.p4), J4(O): Forêt(I:r3.p4), J5(R): Lisière(R1#0) | J1(H): Forêt(I:r3.p4), J2(E): Forêt(R:r5.p3), J3(I): Forêt(I:r3.p4), J4(O): Forêt(I:r3.p4), J5(R): Lisière(R1#0) | 3.1: Construction(M5#3), Construction(M3#4) · Le Patron inspecte r4(O) | **-5 a.** / 0 dém. → `50 a.` |

#### Tour 2

- **État & Paravents par régime** *(après divergence d'historique aux tours précédents)* :
  - `A` (41a fin tour) — Paravents : J1(H): Abatteuse(I:r3.p4) dés=(2,0)->col. 2 ; J2(E): Bulldozer(H:r1.p3) dés=(3,0)->col. 3 ; J3(I): Bulldozer(O:r4.p2) dés=(6,0)->col. 6 ; J4(O): Bulldozer(E:r2.p3) dés=(1,4)->col. 0 ; J5(R): Abatteuse(E:r2.p3) dés=(2,0)->col. 2 [Altérée]
  - `C1-Public` (43a fin tour) — Paravents : J1(H): Bulldozer(H:r1.p3) dés=(2,0)->col. 2 ; J2(E): Bulldozer(O:r4.p2) dés=(3,0)->col. 3 ; J3(I): Abatteuse(I:r3.p4) dés=(6,0)->col. 6 ; J4(O): jeton=27 ; J5(R): Bulldozer(E:r2.p3) dés=(2,0)->col. 2
  - `C2` (45a fin tour) — Paravents : J1(H): Bulldozer(H:r1.p3) dés=(2,0)->col. 2 ; J2(E): Bulldozer(O:r4.p2) dés=(3,0)->col. 3 ; J3(I): Abatteuse(I:r3.p4) dés=(6,0)->col. 6 ; J4(O): jeton=27 ; J5(R): Bulldozer(E:r2.p3) dés=(2,0)->col. 2
  - `B` (46a fin tour) — Paravents : J1(H): Abatteuse(I:r3.p4) dés=(2,0)->col. 2 ; J2(E): Bulldozer(H:r1.p3) dés=(3,0)->col. 3 ; J3(I): Bulldozer(O:r4.p2) dés=(6,0)->col. 6 ; J4(O): Bulldozer(E:r2.p3) dés=(1,4)->col. 0 ; J5(R): Abatteuse(E:r2.p3) dés=(2,0)->col. 2 [Altérée]

| Régime | Poses `2.1` | Poses `2.2` Réflexion | Poses `2.2` Définitif (⚡ réajustements) | Résolution `3.1–5.2` (Projets, Ouverture, Actions) | Coupe / Démont. / Reste |
|---|---|---|---|---|---|
| `A` | J1(H): Forêt(I:r3.p5), J2(E): Rêve(col. 6), J3(I): Forêt(I:r3.p5), J4(O): Forêt(O:r4.p3), J5(R): Forêt(O:r4.p3) | J1(H): Lisière(G15#5), J2(E): Lisière(G9#8), J3(I): Lisière(G6#6), J4(O): Lisière(G6#6), J5(R): Lisière(G15#5) | J1(H): Lisière(G15#5), J2(E): Lisière(G9#8), J3(I): Lisière(G6#6), J4(O): Lisière(G6#6), J5(R): Lisière(G15#5) | 3.1: Construction(G15#5), Construction(G6#6) · Le Patron inspecte r4(O) | **-7 a.** / 1 dém. → `41 a.` |
| `C1-Public` | J1(H): Forêt(H:r1.p3), J2(E): Forêt(O:r4.p3), J3(I): Forêt(I:r3.p3), J4(O): Lisière(G5#7), J5(R): Lisière(G5#7) | J1(H): Forêt(H:r1.p3), J2(E): Forêt(O:r4.p3), J3(I): Forêt(I:r3.p3), J4(O): ('SABOTAGE_SAC', -1, -1), J5(R): ('SABOTAGE_SAC', -1, -1) | J1(H): Forêt(H:r1.p3), J2(E): Forêt(O:r4.p3), J3(I): Forêt(I:r3.p3), J4(O): ('SABOTAGE_SAC', -1, -1), J5(R): ('SABOTAGE_SAC', -1, -1) | 3.1: Construction(G5#7) · Le Patron inspecte r4(O) · J4(O) Sabotage->Abatteuse(O:r4) [Sabotage] | **-2 a.** / 0 dém. → `43 a.` |
| `C2` | J1(H): Forêt(H:r1.p3), J2(E): Forêt(O:r4.p3), J3(I): Forêt(I:r3.p3), J4(O): Forêt(O:r4.p3), J5(R): Lisière(R4#9) | J1(H): Forêt(H:r1.p3), J2(E): ('SABOTAGE_SAC', -1, -1), J3(I): Lisière(R4#9), J4(O): ('SABOTAGE_SAC', -1, -1), J5(R): Forêt(E:r2.p3) | J1(H): Forêt(H:r1.p3), J2(E): ('SABOTAGE_SAC', -1, -1), J3(I): Lisière(R4#9), J4(O): ('SABOTAGE_SAC', -1, -1), J5(R): Forêt(E:r2.p3) | 3.1: Construction(R4#9) · Le Patron inspecte r4(O) · J4(O) Sabotage->Abatteuse(O:r4) [Sabotage] | **-2 a.** / 0 dém. → `45 a.` |
| `B` | J1(H): Forêt(O:r4.p1), J2(E): Forêt(E:r2.p2), J3(I): Forêt(E:r2.p2), J4(O): Forêt(O:r4.p1), J5(R): Lisière(R1#0) | J1(H): Lisière(R2#1), J2(E): Lisière(R1#0), J3(I): Lisière(R10#2), J4(O): Lisière(R2#1), J5(R): Lisière(R10#2) | J1(H): Lisière(R2#1), J2(E): Lisière(R1#0), J3(I): Lisière(R10#2), J4(O): Lisière(R2#1), J5(R): Lisière(R10#2) | 3.1: Construction(R1#0), Construction(R2#1), Construction(R10#2) · Le Patron inspecte r4(O) | **-6 a.** / 0 dém. → `46 a.` |

#### Tour 3

- **État & Paravents par régime** *(après divergence d'historique aux tours précédents)* :
  - `A` (30a fin tour) — Paravents : J1(H): Abatteuse(R:r5.p4) dés=(4,0)->col. 4 ; J2(E): Abatteuse(I:r3.p5) dés=(5,0)->col. 5 ; J3(I): Bulldozer(I:r3.p2) dés=(1,0)->col. 1 ; J4(O): Bulldozer(H:r1.p5) dés=(3,4)->col. 0 ; J5(R): Abatteuse(H:r1.p3) dés=(4,0)->col. 4
  - `C1-Public` (38a fin tour) — Paravents : J1(H): Bulldozer(O:r4.p3) dés=(4,0)->col. 4 ; J2(E): Abatteuse(E:r2.p3) dés=(5,0)->col. 5 [Altérée] ; J3(I): Abatteuse(R:r5.p4) dés=(1,0)->col. 1 ; J4(O): Bulldozer(E:r2.p4) dés=(3,4)->col. 0 ; J5(R): jeton=29
  - `C2` (43a fin tour) — Paravents : J1(H): Bulldozer(O:r4.p3) dés=(4,0)->col. 4 ; J2(E): Abatteuse(E:r2.p3) dés=(5,0)->col. 5 [Altérée] ; J3(I): Abatteuse(R:r5.p4) dés=(1,0)->col. 1 ; J4(O): Bulldozer(E:r2.p4) dés=(3,4)->col. 0 ; J5(R): jeton=23
  - `B` (44a fin tour) — Paravents : J1(H): Abatteuse(R:r5.p4) dés=(4,0)->col. 4 ; J2(E): Abatteuse(H:r1.p3) dés=(5,0)->col. 5 ; J3(I): Bulldozer(E:r2.p4) dés=(1,0)->col. 1 ; J4(O): Bulldozer(R:r5.p2) dés=(3,4)->col. 0 ; J5(R): Bulldozer(H:r1.p5) dés=(4,0)->col. 4

| Régime | Poses `2.1` | Poses `2.2` Réflexion | Poses `2.2` Définitif (⚡ réajustements) | Résolution `3.1–5.2` (Projets, Ouverture, Actions) | Coupe / Démont. / Reste |
|---|---|---|---|---|---|
| `A` | J1(H): ('SABOTAGE_SAC', -1, -1), J2(E): Lisière(R4#9), J3(I): ('SABOTAGE_SAC', -1, -1), J4(O): Lisière(R4#9), J5(R): ('SABOTAGE_SAC', -1, -1) | J1(H): Lisière(R10#2), J2(E): Forêt(H:r1.p5), J3(I): Lisière(R10#2), J4(O): Lisière(R2#1), J5(R): Lisière(R2#1) | J1(H): Lisière(R10#2), J2(E): Forêt(H:r1.p5), J3(I): Lisière(R10#2), J4(O): Lisière(R2#1), J5(R): Lisière(R2#1) | 3.1: Construction(R2#1), Construction(R10#2), Construction(R4#9) · Le Patron inspecte r4(O) | **-11 a.** / 0 dém. → `30 a.` |
| `C1-Public` | J1(H): Forêt(O:r4.p4), J2(E): Forêt(E:r2.p2), J3(I): Forêt(I:r3.p5), J4(O): Forêt(E:r2.p5), J5(R): Lisière(G6#6) | J1(H): Forêt(O:r4.p4), J2(E): Lisière(G6#6), J3(I): Forêt(R:r5.p5), J4(O): Forêt(E:r2.p5), J5(R): ('SABOTAGE_SAC', -1, -1) | J1(H): Forêt(O:r4.p4), J2(E): Lisière(G6#6), J3(I): Forêt(R:r5.p5), J4(O): Forêt(E:r2.p5), J5(R): ('SABOTAGE_SAC', -1, -1) | 3.1: Construction(G6#6) · Le Patron inspecte r4(O) · J5(R) Sabotage->Abatteuse(R:r5) [Sabotage] | **-5 a.** / 1 dém. → `38 a.` |
| `C2` | J1(H): Forêt(O:r4.p4), J2(E): Forêt(E:r2.p2), J3(I): Forêt(I:r3.p5), J4(O): Forêt(E:r2.p5), J5(R): Forêt(E:r2.p5) | J1(H): Forêt(O:r4.p4), J2(E): ('SABOTAGE_SAC', -1, -1), J3(I): Forêt(R:r5.p5), J4(O): Forêt(O:r4.p4), J5(R): Forêt(I:r3.p5) | J1(H): Forêt(O:r4.p4), J2(E): ('SABOTAGE_SAC', -1, -1), J3(I): Forêt(R:r5.p5), J4(O): Forêt(O:r4.p4), J5(R): Forêt(I:r3.p5) | Le Patron inspecte r4(O) · J5(R) Sabotage->Abatteuse(R:r5) [Sabotage] | **-2 a.** / 0 dém. → `43 a.` |
| `B` | J1(H): Forêt(E:r2.p5), J2(E): Forêt(E:r2.p5), J3(I): Forêt(R:r5.p5), J4(O): Forêt(R:r5.p5), J5(R): Forêt(R:r5.p5) | J1(H): Lisière(G6#6), J2(E): Forêt(H:r1.p5), J3(I): Lisière(G6#6), J4(O): Forêt(H:r1.p5), J5(R): Forêt(H:r1.p5) | J1(H): Lisière(G6#6), J2(E): Forêt(H:r1.p5), J3(I): Lisière(G6#6), J4(O): Forêt(H:r1.p5), J5(R): Forêt(H:r1.p5) | 3.1: Construction(G6#6) · Le Patron inspecte r4(O) | **-2 a.** / 0 dém. → `44 a.` |

#### Tour 4

- **État & Paravents par régime** *(après divergence d'historique aux tours précédents)* :
  - `A` (25a fin tour) — Paravents : J1(H): Abatteuse(R:r5.p4) dés=(5,0)->col. 5 ; J2(E): Abatteuse(O:r4.p3) dés=(4,0)->col. 4 ; J3(I): Abatteuse(E:r2.p2) dés=(3,0)->col. 3 ; J4(O): Bulldozer(O:r4.p2) dés=(3,3)->col. 3 ; J5(R): Abatteuse(H:r1.p2) dés=(2,0)->col. 2
  - `C1-Public` (35a fin tour) — Paravents : J1(H): Abatteuse(E:r2.p2) dés=(5,0)->col. 5 ; J2(E): Abatteuse(R:r5.p2) dés=(4,0)->col. 4 ; J3(I): Bulldozer(E:r2.p5) dés=(3,0)->col. 3 ; J4(O): Abatteuse(I:r3.p4) dés=(3,3)->col. 3 ; J5(R): jeton=24
  - `C2` (40a fin tour) — Paravents : J1(H): Abatteuse(I:r3.p4) dés=(5,0)->col. 5 ; J2(E): Bulldozer(I:r3.p2) dés=(4,0)->col. 4 ; J3(I): Abatteuse(E:r2.p2) dés=(3,0)->col. 3 ; J4(O): Bulldozer(O:r4.p4) dés=(3,3)->col. 3 ; J5(R): Abatteuse(H:r1.p4) dés=(2,0)->col. 2
  - `B` (40a fin tour) — Paravents : J1(H): Abatteuse(I:r3.p5) dés=(5,0)->col. 5 ; J2(E): Abatteuse(O:r4.p3) dés=(4,0)->col. 4 ; J3(I): Bulldozer(R:r5.p3) dés=(3,0)->col. 3 ; J4(O): Bulldozer(O:r4.p2) dés=(3,3)->col. 3 ; J5(R): Abatteuse(H:r1.p2) dés=(2,0)->col. 2

| Régime | Poses `2.1` | Poses `2.2` Réflexion | Poses `2.2` Définitif (⚡ réajustements) | Résolution `3.1–5.2` (Projets, Ouverture, Actions) | Coupe / Démont. / Reste |
|---|---|---|---|---|---|
| `A` | J1(H): ('SABOTAGE_SAC', -1, -1), J2(E): Forêt(H:r1.p2), J3(I): ('SABOTAGE_SAC', -1, -1), J4(O): Forêt(H:r1.p2), J5(R): ('SABOTAGE_SAC', -1, -1) | J1(H): Lisière(G5#7), J2(E): Forêt(I:r3.p4), J3(I): Lisière(G9#8), J4(O): Lisière(G9#8), J5(R): Lisière(G5#7) | J1(H): Lisière(G5#7), J2(E): Forêt(I:r3.p4), J3(I): Lisière(G9#8), J4(O): Lisière(G9#8), J5(R): Lisière(G5#7) | 3.1: Construction(G5#7), Construction(G9#8) · Le Patron inspecte r4(O) | **-6 a.** / 0 dém. → `25 a.` |
| `C1-Public` | J1(H): Forêt(I:r3.p5), J2(E): Rêve(col. 6), J3(I): ('SABOTAGE_SAC', -1, -1), J4(O): Forêt(H:r1.p5), J5(R): Forêt(H:r1.p5) | J1(H): Forêt(H:r1.p5), J2(E): Forêt(R:r5.p3), J3(I): Forêt(I:r3.p5), J4(O): Lisière(G6#6), J5(R): Lisière(G6#6) | J1(H): Forêt(H:r1.p5), J2(E): Forêt(R:r5.p3), J3(I): Forêt(I:r3.p5), J4(O): Lisière(G6#6), J5(R): Lisière(G6#6) | 3.1: Construction(G6#6) · Engagement standard · J5(R) Sabotage->Bulldozer(O:r4) [Sabotage] | **-6 a.** / 0 dém. → `35 a.` |
| `C2` | J1(H): Forêt(H:r1.p5), J2(E): Forêt(O:r4.p3), J3(I): Lisière(G6#6), J4(O): Forêt(O:r4.p3), J5(R): Rêve(col. 6) | J1(H): Forêt(O:r4.p5), J2(E): Lisière(G6#6), J3(I): ('SABOTAGE_SAC', -1, -1), J4(O): Forêt(H:r1.p5), J5(R): Forêt(H:r1.p5) | J1(H): Forêt(O:r4.p5), J2(E): Lisière(G6#6), J3(I): ('SABOTAGE_SAC', -1, -1), J4(O): Forêt(H:r1.p5), J5(R): Forêt(H:r1.p5) | 3.1: Construction(G6#6) · Le Patron inspecte r4(O) | **-6 a.** / 1 dém. → `40 a.` |
| `B` | J1(H): Forêt(H:r1.p5), J2(E): Forêt(O:r4.p4), J3(I): Forêt(O:r4.p2), J4(O): Forêt(O:r4.p4), J5(R): Forêt(O:r4.p4) | J1(H): Forêt(H:r1.p5), J2(E): Lisière(G5#7), J3(I): Forêt(H:r1.p5), J4(O): Forêt(O:r4.p2), J5(R): Forêt(O:r4.p2) | J1(H): Forêt(H:r1.p5), J2(E): Lisière(G5#7), J3(I): Forêt(H:r1.p5), J4(O): Forêt(O:r4.p2), J5(R): Forêt(O:r4.p2) | Le Patron inspecte r4(O) | **-4 a.** / 0 dém. → `40 a.` |

#### Tour 5

- **État & Paravents par régime** *(après divergence d'historique aux tours précédents)* :
  - `A` (23a fin tour) — Paravents : J1(H): Bulldozer(I:r3.p3) dés=(6,0)->col. 6 ; J2(E): Bulldozer(O:r4.p3) dés=(2,0)->col. 2 ; J3(I): Abatteuse(E:r2.p1) dés=(5,0)->col. 5 ; J4(O): jeton=23 ; J5(R): jeton=28
  - `C1-Public` (32a fin tour) — Paravents : J1(H): Abatteuse(E:r2.p1) dés=(6,0)->col. 6 ; J2(E): Bulldozer(I:r3.p2) dés=(2,0)->col. 2 ; J3(I): Bulldozer(O:r4.p3) dés=(5,0)->col. 5 ; J4(O): jeton=20 ; J5(R): Bulldozer(H:r1.p4) dés=(6,0)->col. 6
  - `C2` (37a fin tour) — Paravents : J1(H): Bulldozer(I:r3.p4) dés=(6,0)->col. 6 ; J2(E): Abatteuse(I:r3.p4) dés=(2,0)->col. 2 ; J3(I): Bulldozer(R:r5.p2) dés=(5,0)->col. 5 ; J4(O): jeton=26 ; J5(R): Abatteuse(O:r4.p2) dés=(6,0)->col. 6
  - `B` (35a fin tour) — Paravents : J1(H): Abatteuse(R:r5.p5) dés=(6,0)->col. 6 ; J2(E): Bulldozer(H:r1.p5) dés=(2,0)->col. 2 ; J3(I): Abatteuse(H:r1.p5) dés=(5,0)->col. 5 ; J4(O): Bulldozer(R:r5.p2) dés=(1,6)->col. 0 ; J5(R): Abatteuse(I:r3.p4) dés=(6,0)->col. 6

| Régime | Poses `2.1` | Poses `2.2` Réflexion | Poses `2.2` Définitif (⚡ réajustements) | Résolution `3.1–5.2` (Projets, Ouverture, Actions) | Coupe / Démont. / Reste |
|---|---|---|---|---|---|
| `A` | J1(H): ('SABOTAGE_SAC', -1, -1), J2(E): Forêt(E:r2.p5), J3(I): ('SABOTAGE_SAC', -1, -1), J4(O): Forêt(H:r1.p2), J5(R): ('SABOTAGE_SAC', -1, -1) | J1(H): Forêt(E:r2.p5), J2(E): ('SABOTAGE_SAC', -1, -1), J3(I): Forêt(H:r1.p2), J4(O): Forêt(I:r3.p4), J5(R): Forêt(H:r1.p2) | J1(H): Forêt(E:r2.p5), J2(E): ('SABOTAGE_SAC', -1, -1), J3(I): Forêt(H:r1.p2), J4(O): Forêt(I:r3.p4), J5(R): Forêt(H:r1.p2) | Engagement standard · J5(R) Sabotage->Abatteuse(O:r4) [Sabotage], J4(O) Sabotage->Abatteuse(I:r3) [Sabotage] | **-4 a.** / 0 dém. → `23 a.` |
| `C1-Public` | J1(H): ('SABOTAGE_SAC', -1, -1), J2(E): Rêve(col. 5), J3(I): Forêt(I:r3.p5), J4(O): ('SABOTAGE_SAC', -1, -1), J5(R): Lisière(R4#9) | J1(H): Forêt(E:r2.p1), J2(E): Forêt(I:r3.p3), J3(I): ('SABOTAGE_SAC', -1, -1), J4(O): Lisière(R4#9), J5(R): Forêt(H:r1.p3) | J1(H): Forêt(E:r2.p1), J2(E): Forêt(I:r3.p3), J3(I): ('SABOTAGE_SAC', -1, -1), J4(O): Lisière(R4#9), J5(R): Forêt(H:r1.p3) | 3.1: Construction(R4#9) · Le Patron inspecte r5(R) · J4(O) Sabotage->Abatteuse(R:r5) [Sabotage] | **-4 a.** / 0 dém. → `32 a.` |
| `C2` | J1(H): Forêt(H:r1.p5), J2(E): ('SABOTAGE_SAC', -1, -1), J3(I): Lisière(R1#0), J4(O): ('SABOTAGE_SAC', -1, -1), J5(R): Forêt(H:r1.p5) | J1(H): ('SABOTAGE_SAC', -1, -1), J2(E): Forêt(H:r1.p5), J3(I): ('SABOTAGE_SAC', -1, -1), J4(O): Lisière(R1#0), J5(R): Forêt(O:r4.p1) | J1(H): ('SABOTAGE_SAC', -1, -1), J2(E): Forêt(H:r1.p5), J3(I): ('SABOTAGE_SAC', -1, -1), J4(O): Lisière(R1#0), J5(R): Forêt(O:r4.p1) | 3.1: Construction(R1#0) · Engagement standard · J4(O) Sabotage->Abatteuse(O:r4) [Sabotage] | **-3 a.** / 0 dém. → `37 a.` |
| `B` | J1(H): Lisière(G15#5), J2(E): Rêve(col. 6), J3(I): Rêve(col. 6), J4(O): Lisière(G15#5), J5(R): Forêt(R:r5.p1) | J1(H): Lisière(G5#7), J2(E): Forêt(I:r3.p3), J3(I): Forêt(R:r5.p1), J4(O): Forêt(I:r3.p3), J5(R): Forêt(I:r3.p3) | J1(H): Lisière(G5#7), J2(E): Forêt(I:r3.p3), J3(I): Forêt(R:r5.p1), J4(O): Forêt(I:r3.p3), J5(R): Forêt(I:r3.p3) | 3.1: Construction(G15#5) · Le Patron inspecte r4(O) | **-5 a.** / 0 dém. → `35 a.` |

#### Tour 6

- **État & Paravents par régime** *(après divergence d'historique aux tours précédents)* :
  - `A` (19a fin tour) — Paravents : J1(H): Abatteuse(H:r1.p2) dés=(1,0)->col. 1 ; J2(E): Bulldozer(O:r4.p5) dés=(6,0)->col. 6 ; J3(I): Bulldozer(E:r2.p4) dés=(4,0)->col. 4 ; J4(O): Bulldozer(H:r1.p2) dés=(3,1)->col. 0 ; J5(R): jeton=24
  - `C1-Public` (30a fin tour) — Paravents : J1(H): jeton=25 ; J2(E): Abatteuse(O:r4.p2) dés=(6,0)->col. 6 ; J3(I): jeton=26 ; J4(O): Abatteuse(R:r5.p2) dés=(3,1)->col. 0 ; J5(R): Bulldozer(I:r3.p4) dés=(4,0)->col. 4
  - `C2` (30a fin tour) — Paravents : J1(H): Abatteuse(O:r4.p2) dés=(1,0)->col. 1 ; J2(E): Abatteuse(H:r1.p5) dés=(6,0)->col. 6 ; J3(I): Abatteuse(I:r3.p2) dés=(4,0)->col. 4 ; J4(O): Abatteuse(R:r5.p2) dés=(3,1)->col. 0 ; J5(R): Bulldozer(E:r2.p5) dés=(4,0)->col. 4
  - `B` (33a fin tour) — Paravents : J1(H): Abatteuse(O:r4.p4) dés=(1,0)->col. 1 ; J2(E): Abatteuse(H:r1.p1) dés=(6,0)->col. 6 ; J3(I): Bulldozer(I:r3.p2) dés=(4,0)->col. 4 ; J4(O): Abatteuse(E:r2.p2) dés=(3,1)->col. 0 ; J5(R): Bulldozer(O:r4.p2) dés=(4,0)->col. 4

| Régime | Poses `2.1` | Poses `2.2` Réflexion | Poses `2.2` Définitif (⚡ réajustements) | Résolution `3.1–5.2` (Projets, Ouverture, Actions) | Coupe / Démont. / Reste |
|---|---|---|---|---|---|
| `A` | J1(H): ('SABOTAGE_SAC', -1, -1), J2(E): Forêt(E:r2.p4), J3(I): ('SABOTAGE_SAC', -1, -1), J4(O): Forêt(E:r2.p4), J5(R): Forêt(E:r2.p4) | J1(H): Forêt(E:r2.p5), J2(E): Rêve(col. 5), J3(I): Forêt(E:r2.p5), J4(O): Rêve(col. 5), J5(R): Forêt(H:r1.p2) | J1(H): Forêt(E:r2.p5), J2(E): Rêve(col. 5), J3(I): Forêt(E:r2.p5), J4(O): Rêve(col. 5), J5(R): Forêt(H:r1.p2) | Le Patron inspecte r2(E) · J5(R) Sabotage->Bulldozer(H:r1) [Sabotage] | **-4 a.** / 0 dém. → `19 a.` |
| `C1-Public` | J1(H): Forêt(E:r2.p4), J2(E): Forêt(E:r2.p4), J3(I): Forêt(I:r3.p4), J4(O): ('SABOTAGE_SAC', -1, -1), J5(R): Rêve(col. 4) | J1(H): Lisière(G9#8), J2(E): Forêt(O:r4.p1), J3(I): ('SABOTAGE_SAC', -1, -1), J4(O): Forêt(R:r5.p2), J5(R): Forêt(I:r3.p4) | J1(H): Lisière(G9#8), J2(E): Forêt(O:r4.p1), J3(I): ('SABOTAGE_SAC', -1, -1), J4(O): Forêt(R:r5.p2), J5(R): Forêt(I:r3.p4) | Le Patron inspecte r5(R) · J1(H) Sabotage->Abatteuse(R:r5) [Sabotage], J3(I) Sabotage->Abatteuse(O:r4) [Sabotage] | **-2 a.** / 0 dém. → `30 a.` |
| `C2` | J1(H): Forêt(H:r1.p5), J2(E): ('SABOTAGE_SAC', -1, -1), J3(I): Forêt(I:r3.p2), J4(O): Forêt(H:r1.p5), J5(R): Forêt(H:r1.p5) | J1(H): ('SABOTAGE_SAC', -1, -1), J2(E): Forêt(E:r2.p4), J3(I): ('SABOTAGE_SAC', -1, -1), J4(O): Forêt(I:r3.p4), J5(R): Forêt(E:r2.p5) | J1(H): ('SABOTAGE_SAC', -1, -1), J2(E): Forêt(E:r2.p4), J3(I): ('SABOTAGE_SAC', -1, -1), J4(O): Forêt(I:r3.p4), J5(R): Forêt(E:r2.p5) | Engagement standard | **-8 a.** / 0 dém. → `30 a.` |
| `B` | J1(H): Forêt(H:r1.p1), J2(E): Forêt(O:r4.p2), J3(I): Forêt(O:r4.p2), J4(O): Forêt(O:r4.p5), J5(R): Forêt(O:r4.p5) | J1(H): Forêt(I:r3.p2), J2(E): Forêt(H:r1.p1), J3(I): Forêt(I:r3.p2), J4(O): Forêt(O:r4.p2), J5(R): Forêt(E:r2.p4) | J1(H): Forêt(I:r3.p2), J2(E): Forêt(H:r1.p1), J3(I): Forêt(I:r3.p2), J4(O): Forêt(O:r4.p2), J5(R): Forêt(E:r2.p4) | Le Patron inspecte r4(O) | **-2 a.** / 0 dém. → `33 a.` |

#### Tour 7

- **État & Paravents par régime** *(après divergence d'historique aux tours précédents)* :
  - `A` (16a fin tour) — Paravents : J1(H): Abatteuse(E:r2.p3) dés=(3,0)->col. 3 ; J2(E): Abatteuse(R:r5.p3) dés=(2,0)->col. 2 ; J3(I): Bulldozer(R:r5.p2) dés=(6,0)->col. 6 ; J4(O): Abatteuse(I:r3.p3) dés=(6,2)->col. 0 ; J5(R): Bulldozer(I:r3.p3) dés=(2,0)->col. 2
  - `C1-Public` (30a fin tour) — Paravents : J1(H): Abatteuse(O:r4.p2) dés=(3,0)->col. 3 ; J2(E): Abatteuse(E:r2.p3) dés=(2,0)->col. 2 ; J3(I): Bulldozer(E:r2.p4) dés=(6,0)->col. 6 ; J4(O): Abatteuse(I:r3.p4) dés=(6,2)->col. 0 ; J5(R): Abatteuse(H:r1.p4) dés=(2,0)->col. 2
  - `C2` (30a fin tour) — Paravents : J1(H): Abatteuse(R:r5.p3) dés=(3,0)->col. 3 ; J2(E): Bulldozer(O:r4.p3) dés=(2,0)->col. 2 ; J3(I): jeton=21 ; J4(O): Abatteuse(I:r3.p2) dés=(6,2)->col. 0 ; J5(R): Bulldozer(I:r3.p4) dés=(2,0)->col. 2
  - `B` (33a fin tour) — Paravents : J1(H): Bulldozer(O:r4.p2) dés=(3,0)->col. 3 ; J2(E): Bulldozer(E:r2.p5) dés=(2,0)->col. 2 ; J3(I): Abatteuse(E:r2.p2) dés=(6,0)->col. 6 ; J4(O): Abatteuse(O:r4.p5) dés=(6,2)->col. 0 ; J5(R): Abatteuse(H:r1.p1) dés=(2,0)->col. 2

| Régime | Poses `2.1` | Poses `2.2` Réflexion | Poses `2.2` Définitif (⚡ réajustements) | Résolution `3.1–5.2` (Projets, Ouverture, Actions) | Coupe / Démont. / Reste |
|---|---|---|---|---|---|
| `A` | J1(H): ('SABOTAGE_SAC', -1, -1), J2(E): Forêt(E:r2.p3), J3(I): Forêt(E:r2.p3), J4(O): Forêt(O:r4.p5), J5(R): Rêve(col. 4) | J1(H): Forêt(O:r4.p5), J2(E): Forêt(O:r4.p5), J3(I): Forêt(I:r3.p3), J4(O): Forêt(I:r3.p3), J5(R): Rêve(col. 6) | J1(H): Forêt(O:r4.p5), J2(E): Forêt(O:r4.p5), J3(I): Forêt(I:r3.p3), J4(O): Forêt(I:r3.p3), J5(R): Rêve(col. 6) | Le Patron inspecte r2(E) | **-4 a.** / 0 dém. → `16 a.` |
| `C1-Public` | J1(H): Forêt(E:r2.p4), J2(E): Forêt(E:r2.p4), J3(I): Rêve(col. 6), J4(O): Rêve(col. 6), J5(R): Rêve(col. 3) | J1(H): Forêt(E:r2.p3), J2(E): Rêve(col. 3), J3(I): Forêt(O:r4.p3), J4(O): Forêt(O:r4.p3), J5(R): Forêt(E:r2.p3) | J1(H): Forêt(E:r2.p3), J2(E): Rêve(col. 3), J3(I): Forêt(O:r4.p3), J4(O): Forêt(O:r4.p3), J5(R): Forêt(E:r2.p3) | Engagement standard | **-1 a.** / 0 dém. → `30 a.` |
| `C2` | J1(H): Forêt(I:r3.p2), J2(E): ('SABOTAGE_SAC', -1, -1), J3(I): Forêt(I:r3.p2), J4(O): Forêt(I:r3.p2), J5(R): Forêt(I:r3.p5) | J1(H): ('SABOTAGE_SAC', -1, -1), J2(E): Rêve(col. 5), J3(I): ('SABOTAGE_SAC', -1, -1), J4(O): Forêt(I:r3.p5), J5(R): Forêt(I:r3.p5) | J1(H): ('SABOTAGE_SAC', -1, -1), J2(E): Rêve(col. 5), J3(I): ('SABOTAGE_SAC', -1, -1), J4(O): Forêt(I:r3.p5), J5(R): Forêt(I:r3.p5) | Le Patron inspecte r3(I) · J3(I) Sabotage->Bulldozer(E:r2) [Sabotage] | **-1 a.** / 0 dém. → `30 a.` |
| `B` | J1(H): Forêt(E:r2.p5), J2(E): Forêt(E:r2.p5), J3(I): Forêt(O:r4.p2), J4(O): Forêt(O:r4.p2), J5(R): Forêt(O:r4.p2) | J1(H): Forêt(E:r2.p2), J2(E): Forêt(E:r2.p2), J3(I): Rêve(col. 6), J4(O): Forêt(H:r1.p1), J5(R): Rêve(col. 6) | J1(H): Forêt(E:r2.p2), J2(E): Forêt(E:r2.p2), J3(I): Rêve(col. 6), J4(O): Forêt(H:r1.p1), J5(R): Rêve(col. 6) | Le Patron inspecte r4(O) | **-1 a.** / 0 dém. → `33 a.` |

---

## Cas 2 — Limite du silence (friction incompressible)

> B surpasse nettement C2 sur une urgence asymétrique ou multiple qui n'a pas pu circuler par les seuls signaux silencieux.

- **Identifiant du tirage** : `etude_coordination_paravent_v9_0_blanc__twin03_N5-HREMI_r44` | **Cercle** : `N5-HREMI` (5 joueurs : J1:H — J2:R — J3:E — J4:M — J5:I · dotation initiale `55` arbres) | **Graine** : `seed=20261210, rep=44`

### Bilan final comparé sur ce même tirage

| Régime | Arbres sauvés | Taux de survie | Écart vs `A` | Fin de partie | Tour de clôture |
|---|---:|---:|---:|---|---:|
| **`A`** | `19 / 55` | **34.55 %** | +0.00 pts | Tour 7 atteint | `T7` |
| **`C1-Public`** | `27 / 55` | **49.09 %** | +14.54 pts | Tour 7 atteint | `T7` |
| **`C2`** | `24 / 55` | **43.64 %** | +9.09 pts | Tour 7 atteint | `T7` |
| **`B`** | `37 / 55` | **67.27 %** | +32.72 pts | Tour 7 atteint | `T7` |

### Chronique pas à pas (Tour par Tour sous `A`, `C1-Public`, `C2`, `B`)

#### Tour 1

- **Plateau commun début `T1`** : 55 arbres (r1(H): 11a [Ab@p3 Bu@p2] · r2(R): 11a [Ab@p3 Bu@p2] Piège:p4 · r3(E): 11a [Ab@p3[Alt] Bu@p2] · r4(M): 11a [Ab@p3 Bu@p2] · r5(I): 11a [Ab@p3 Bu@p2]) | Campement=0 Sab.
- **Paravents tirés (communs aux régimes)** : J1(H): Abatteuse(I:r5.p3) dés=(3,0)->col. 3 ; J2(R): Abatteuse(E:r3.p3) dés=(2,0)->col. 2 [Altérée] ; J3(E): Abatteuse(M:r4.p3) dés=(2,0)->col. 2 ; J4(M): Bulldozer(M:r4.p2) dés=(1,0)->col. 1 ; J5(I): Abatteuse(R:r2.p3) dés=(1,0)->col. 1

| Régime | Poses `2.1` | Poses `2.2` Réflexion | Poses `2.2` Définitif (⚡ réajustements) | Résolution `3.1–5.2` (Projets, Ouverture, Actions) | Coupe / Démont. / Reste |
|---|---|---|---|---|---|
| `A` | J1(H): Lisière(M4#8), J2(R): Lisière(R8#3), J3(E): Lisière(R8#3), J4(M): Lisière(M1#7), J5(I): Lisière(M1#7) | J1(H): Lisière(R6#9), J2(R): Lisière(M4#8), J3(E): Lisière(R6#9), J4(M): Lisière(R7#4), J5(I): Lisière(R7#4) | J1(H): Lisière(R6#9), J2(R): Lisière(M4#8), J3(E): Lisière(R6#9), J4(M): Lisière(R7#4), J5(I): Lisière(R7#4) | 3.1: Construction(R8#3), Construction(R7#4), Construction(M1#7), Construction(M4#8), Construction(R6#9) · Le Patron inspecte r2(R) | **-10 a.** / 0 dém. → `45 a.` |
| `C1-Public` | J1(H): Lisière(R8#3), J2(R): Forêt(R:r2.p3), J3(E): Lisière(R8#3), J4(M): Lisière(M1#7), J5(I): Lisière(M1#7) | J1(H): Lisière(M4#8), J2(R): Forêt(R:r2.p3), J3(E): Forêt(M:r4.p3), J4(M): Lisière(M4#8), J5(I): Lisière(R7#4) | J1(H): Lisière(M4#8), J2(R): Forêt(R:r2.p3), J3(E): Forêt(M:r4.p3), J4(M): Lisière(M4#8), J5(I): Lisière(R7#4) | 3.1: Construction(R8#3), Construction(M1#7), Construction(M4#8) · Le Patron inspecte r2(R) | **-6 a.** / 0 dém. → `49 a.` |
| `C2` | J1(H): Forêt(R:r2.p3), J2(R): Forêt(R:r2.p3), J3(E): Lisière(R7#4), J4(M): Lisière(M1#7), J5(I): Lisière(M1#7) | J1(H): Lisière(M4#8), J2(R): Lisière(M4#8), J3(E): Forêt(M:r4.p3), J4(M): Lisière(R7#4), J5(I): Lisière(R8#3) | J1(H): Lisière(M4#8), J2(R): Lisière(M4#8), J3(E): Forêt(M:r4.p3), J4(M): Lisière(R7#4), J5(I): Lisière(R8#3) | 3.1: Construction(R7#4), Construction(M1#7), Construction(M4#8) · Le Patron inspecte r2(R) | **-6 a.** / 0 dém. → `49 a.` |
| `B` | J1(H): Forêt(R:r2.p3), J2(R): Forêt(R:r2.p3), J3(E): Forêt(E:r3.p2), J4(M): Lisière(M1#7), J5(I): Lisière(M1#7) | J1(H): Lisière(M4#8), J2(R): Lisière(M4#8), J3(E): Forêt(M:r4.p3), J4(M): Forêt(E:r3.p2), J5(I): Forêt(M:r4.p3) | J1(H): Lisière(M4#8), J2(R): Lisière(M4#8), J3(E): Forêt(M:r4.p3), J4(M): Forêt(E:r3.p2), J5(I): Forêt(M:r4.p3) | 3.1: Construction(M1#7), Construction(M4#8) · Le Patron inspecte r2(R) | **-4 a.** / 0 dém. → `51 a.` |

#### Tour 2 — 🎯 TOUR CHARNIÈRE DE DIVERGENCE

- **État & Paravents par régime** *(après divergence d'historique aux tours précédents)* :
  - `A` (38a fin tour) — Paravents : J1(H): Abatteuse(I:r5.p4) dés=(4,0)->col. 4 ; J2(R): Bulldozer(I:r5.p2) dés=(1,0)->col. 1 ; J3(E): Bulldozer(M:r4.p3) dés=(2,0)->col. 2 ; J4(M): Bulldozer(R:r2.p2) dés=(1,0)->col. 1 ; J5(I): Abatteuse(R:r2.p4) dés=(1,0)->col. 1
  - `C1-Public` (39a fin tour) — Paravents : J1(H): Abatteuse(H:r1.p3) dés=(4,0)->col. 4 ; J2(R): Abatteuse(I:r5.p4) dés=(1,0)->col. 1 ; J3(E): Bulldozer(M:r4.p3) dés=(2,0)->col. 2 ; J4(M): Abatteuse(R:r2.p4) dés=(1,0)->col. 1 ; J5(I): Bulldozer(R:r2.p2) dés=(1,0)->col. 1
  - `C2` (43a fin tour) — Paravents : J1(H): Abatteuse(H:r1.p3) dés=(4,0)->col. 4 ; J2(R): Abatteuse(I:r5.p4) dés=(1,0)->col. 1 ; J3(E): Bulldozer(M:r4.p3) dés=(2,0)->col. 2 ; J4(M): Abatteuse(R:r2.p4) dés=(1,0)->col. 1 ; J5(I): Bulldozer(R:r2.p2) dés=(1,0)->col. 1
  - `B` (48a fin tour) — Paravents : J1(H): Abatteuse(H:r1.p3) dés=(4,0)->col. 4 ; J2(R): Abatteuse(I:r5.p4) dés=(1,0)->col. 1 ; J3(E): Bulldozer(M:r4.p3) dés=(2,0)->col. 2 ; J4(M): Abatteuse(R:r2.p4) dés=(1,0)->col. 1 ; J5(I): Bulldozer(R:r2.p2) dés=(1,0)->col. 1

| Régime | Poses `2.1` | Poses `2.2` Réflexion | Poses `2.2` Définitif (⚡ réajustements) | Résolution `3.1–5.2` (Projets, Ouverture, Actions) | Coupe / Démont. / Reste |
|---|---|---|---|---|---|
| `A` | J1(H): Lisière(G9#1), J2(R): Lisière(G9#1), J3(E): Lisière(G8#5), J4(M): Lisière(G8#5), J5(I): Lisière(G13#6) | J1(H): Lisière(G10#2), J2(R): Rêve(col. 6), J3(E): Lisière(G13#6), J4(M): Lisière(G10#2), J5(I): Forêt(I:r5.p5) | J1(H): Lisière(G10#2), J2(R): Rêve(col. 6), J3(E): Lisière(G13#6), J4(M): Lisière(G10#2), J5(I): Forêt(I:r5.p5) | 3.1: Construction(G9#1), Construction(G10#2), Construction(G8#5), Construction(G13#6) · Engagement standard | **-8 a.** / 0 dém. → `38 a.` |
| `C1-Public` | J1(H): Forêt(R:r2.p3), J2(R): Forêt(R:r2.p3), J3(E): Forêt(E:r3.p3), J4(M): Rêve(col. 6), J5(I): Lisière(G13#6) | J1(H): Forêt(H:r1.p4), J2(R): Forêt(I:r5.p5), J3(E): Lisière(G13#6), J4(M): Lisière(G8#5), J5(I): Lisière(G8#5) | J1(H): Forêt(H:r1.p4), J2(R): Forêt(I:r5.p5), J3(E): Lisière(G13#6), J4(M): Lisière(G8#5), J5(I): Lisière(G8#5) | 3.1: Construction(G8#5), Construction(G13#6) · Le Patron inspecte r2(R) | **-10 a.** / 0 dém. → `39 a.` |
| `C2` | J1(H): Forêt(R:r2.p3), J2(R): Forêt(R:r2.p3), J3(E): Rêve(col. 6), J4(M): Forêt(M:r4.p5), J5(I): Forêt(I:r5.p5) | J1(H): Forêt(I:r5.p5), J2(R): Forêt(I:r5.p5), J3(E): Forêt(M:r4.p3), J4(M): Forêt(R:r2.p5), J5(I): Lisière(G8#5) | J1(H): Forêt(I:r5.p5), J2(R): Forêt(I:r5.p5), J3(E): Forêt(M:r4.p3), J4(M): Forêt(R:r2.p5), J5(I): Lisière(G8#5) | Le Patron inspecte r2(R) | **-6 a.** / 0 dém. → `43 a.` |
| `B` | J1(H): Forêt(R:r2.p3), J2(R): Forêt(R:r2.p3), J3(E): Lisière(R7#4), J4(M): Lisière(R7#4), J5(I): Forêt(I:r5.p5) | J1(H): Forêt(R:r2.p5), J2(R): Forêt(R:r2.p5), J3(E): Forêt(I:r5.p5), J4(M): Forêt(I:r5.p5), J5(I): Forêt(R:r2.p5) | J1(H): Forêt(R:r2.p5), J2(R): Forêt(R:r2.p5), J3(E): Forêt(I:r5.p5), J4(M): Forêt(I:r5.p5), J5(I): Forêt(R:r2.p5) | 3.1: Construction(R7#4) · Le Patron inspecte r2(R) | **-3 a.** / 0 dém. → `48 a.` |

#### Tour 3

- **État & Paravents par régime** *(après divergence d'historique aux tours précédents)* :
  - `A` (34a fin tour) — Paravents : J1(H): Bulldozer(E:r3.p2) dés=(1,0)->col. 1 ; J2(R): Bulldozer(R:r2.p1) dés=(2,0)->col. 2 ; J3(E): Abatteuse(M:r4.p4) dés=(3,0)->col. 3 ; J4(M): Abatteuse(E:r3.p2) dés=(6,0)->col. 6 ; J5(I): Bulldozer(I:r5.p3) dés=(5,0)->col. 5
  - `C1-Public` (38a fin tour) — Paravents : J1(H): Abatteuse(E:r3.p2) dés=(1,0)->col. 1 ; J2(R): Bulldozer(R:r2.p3) dés=(2,0)->col. 2 ; J3(E): Bulldozer(E:r3.p2) dés=(3,0)->col. 3 ; J4(M): Abatteuse(M:r4.p4) dés=(6,0)->col. 6 ; J5(I): Abatteuse(I:r5.p4) dés=(5,0)->col. 5
  - `C2` (34a fin tour) — Paravents : J1(H): Abatteuse(M:r4.p4) dés=(1,0)->col. 1 ; J2(R): Bulldozer(M:r4.p4) dés=(2,0)->col. 2 ; J3(E): Abatteuse(E:r3.p2) dés=(3,0)->col. 3 ; J4(M): Bulldozer(E:r3.p2) dés=(6,0)->col. 6 ; J5(I): Abatteuse(I:r5.p5) dés=(5,0)->col. 5
  - `B` (47a fin tour) — Paravents : J1(H): Abatteuse(I:r5.p4) dés=(1,0)->col. 1 ; J2(R): Abatteuse(M:r4.p4) dés=(2,0)->col. 2 ; J3(E): Abatteuse(R:r2.p5) dés=(3,0)->col. 3 ; J4(M): Bulldozer(I:r5.p2) dés=(6,0)->col. 6 ; J5(I): Abatteuse(H:r1.p4) dés=(5,0)->col. 5

| Régime | Poses `2.1` | Poses `2.2` Réflexion | Poses `2.2` Définitif (⚡ réajustements) | Résolution `3.1–5.2` (Projets, Ouverture, Actions) | Coupe / Démont. / Reste |
|---|---|---|---|---|---|
| `A` | J1(H): Forêt(I:r5.p4), J2(R): Lisière(R8#3), J3(E): Lisière(R8#3), J4(M): Forêt(M:r4.p5), J5(I): Forêt(I:r5.p4) | J1(H): Forêt(I:r5.p4), J2(R): Lisière(R7#4), J3(E): Lisière(R7#4), J4(M): Forêt(M:r4.p5), J5(I): Forêt(M:r4.p5) | J1(H): Forêt(I:r5.p4), J2(R): Lisière(R7#4), J3(E): Lisière(R7#4), J4(M): Forêt(M:r4.p5), J5(I): Forêt(M:r4.p5) | 3.1: Construction(R8#3), Construction(R7#4) · Engagement standard | **-4 a.** / 0 dém. → `34 a.` |
| `C1-Public` | J1(H): Lisière(R6#9), J2(R): Lisière(R4#0), J3(E): Forêt(E:r3.p3), J4(M): Forêt(M:r4.p3), J5(I): Lisière(R6#9) | J1(H): Forêt(E:r3.p3), J2(R): Lisière(R7#4), J3(E): Lisière(R7#4), J4(M): Forêt(M:r4.p3), J5(I): Lisière(R4#0) | J1(H): Forêt(E:r3.p3), J2(R): Lisière(R7#4), J3(E): Lisière(R7#4), J4(M): Forêt(M:r4.p3), J5(I): Lisière(R4#0) | 3.1: Construction(R4#0), Construction(R7#4), Construction(R6#9) · Engagement standard | **-3 a.** / 0 dém. → `38 a.` |
| `C2` | J1(H): Forêt(M:r4.p5), J2(R): Lisière(R8#3), J3(E): Lisière(R8#3), J4(M): ('SABOTAGE_SAC', -1, -1), J5(I): Lisière(R6#9) | J1(H): Forêt(H:r1.p5), J2(R): Forêt(M:r4.p5), J3(E): Forêt(H:r1.p5), J4(M): Forêt(M:r4.p5), J5(I): Lisière(R6#9) | J1(H): Forêt(H:r1.p5), J2(R): Forêt(M:r4.p5), J3(E): Forêt(H:r1.p5), J4(M): Forêt(M:r4.p5), J5(I): Lisière(R6#9) | 3.1: Construction(R8#3), Construction(R6#9) · Engagement standard | **-9 a.** / 0 dém. → `34 a.` |
| `B` | J1(H): Forêt(R:r2.p5), J2(R): Forêt(R:r2.p5), J3(E): Rêve(col. 6), J4(M): Forêt(M:r4.p5), J5(I): Forêt(I:r5.p5) | J1(H): Forêt(M:r4.p5), J2(R): Forêt(I:r5.p5), J3(E): Forêt(M:r4.p5), J4(M): Forêt(R:r2.p5), J5(I): Forêt(I:r5.p5) | J1(H): Forêt(M:r4.p5), J2(R): Forêt(I:r5.p5), J3(E): Forêt(M:r4.p5), J4(M): Forêt(R:r2.p5), J5(I): Forêt(I:r5.p5) | Le Patron inspecte r2(R) | **-2 a.** / 0 dém. → `47 a.` |

#### Tour 4

- **État & Paravents par régime** *(après divergence d'historique aux tours précédents)* :
  - `A` (27a fin tour) — Paravents : J1(H): Abatteuse(H:r1.p3) dés=(4,0)->col. 4 ; J2(R): Abatteuse(M:r4.p4) dés=(5,0)->col. 5 ; J3(E): Abatteuse(E:r3.p2) dés=(1,0)->col. 1 ; J4(M): Bulldozer(R:r2.p2) dés=(4,0)->col. 4 ; J5(I): Bulldozer(M:r4.p4) dés=(2,0)->col. 2
  - `C1-Public` (34a fin tour) — Paravents : J1(H): Abatteuse(I:r5.p3) dés=(4,0)->col. 4 ; J2(R): Bulldozer(I:r5.p2) dés=(5,0)->col. 5 ; J3(E): Bulldozer(H:r1.p2) dés=(1,0)->col. 1 ; J4(M): Abatteuse(M:r4.p4) dés=(4,0)->col. 4 ; J5(I): Bulldozer(M:r4.p4) dés=(2,0)->col. 2
  - `C2` (32a fin tour) — Paravents : J1(H): Bulldozer(E:r3.p2) dés=(4,0)->col. 4 ; J2(R): Bulldozer(H:r1.p2) dés=(5,0)->col. 5 ; J3(E): jeton=25 ; J4(M): Abatteuse(E:r3.p3) dés=(4,0)->col. 4 ; J5(I): Abatteuse(M:r4.p4) dés=(2,0)->col. 2
  - `B` (45a fin tour) — Paravents : J1(H): Bulldozer(I:r5.p2) dés=(4,0)->col. 4 ; J2(R): Abatteuse(M:r4.p4) dés=(5,0)->col. 5 ; J3(E): Abatteuse(I:r5.p5) dés=(1,0)->col. 1 ; J4(M): Bulldozer(E:r3.p2) dés=(4,0)->col. 4 ; J5(I): Bulldozer(R:r2.p3) dés=(2,0)->col. 2

| Régime | Poses `2.1` | Poses `2.2` Réflexion | Poses `2.2` Définitif (⚡ réajustements) | Résolution `3.1–5.2` (Projets, Ouverture, Actions) | Coupe / Démont. / Reste |
|---|---|---|---|---|---|
| `A` | J1(H): ('SABOTAGE_SAC', -1, -1), J2(R): Forêt(R:r2.p4), J3(E): Rêve(col. 5), J4(M): Forêt(M:r4.p5), J5(I): ('SABOTAGE_SAC', -1, -1) | J1(H): Forêt(M:r4.p5), J2(R): Forêt(R:r2.p4), J3(E): Forêt(I:r5.p4), J4(M): Forêt(R:r2.p4), J5(I): Forêt(I:r5.p4) | J1(H): Forêt(M:r4.p5), J2(R): Forêt(R:r2.p4), J3(E): Forêt(I:r5.p4), J4(M): Forêt(R:r2.p4), J5(I): Forêt(I:r5.p4) | Engagement standard | **-7 a.** / 0 dém. → `27 a.` |
| `C1-Public` | J1(H): Forêt(I:r5.p3), J2(R): Forêt(R:r2.p4), J3(E): Rêve(col. 5), J4(M): Forêt(M:r4.p5), J5(I): Forêt(I:r5.p3) | J1(H): Forêt(M:r4.p5), J2(R): Forêt(M:r4.p5), J3(E): Forêt(H:r1.p3), J4(M): Forêt(R:r2.p4), J5(I): Forêt(R:r2.p4) | J1(H): Forêt(M:r4.p5), J2(R): Forêt(M:r4.p5), J3(E): Forêt(H:r1.p3), J4(M): Forêt(R:r2.p4), J5(I): Forêt(R:r2.p4) | Engagement standard | **-4 a.** / 0 dém. → `34 a.` |
| `C2` | J1(H): Lisière(G8#5), J2(R): Lisière(G10#2), J3(E): Lisière(G8#5), J4(M): ('SABOTAGE_SAC', -1, -1), J5(I): Forêt(I:r5.p3) | J1(H): ('SABOTAGE_SAC', -1, -1), J2(R): Lisière(G10#2), J3(E): ('SABOTAGE_SAC', -1, -1), J4(M): Forêt(M:r4.p4), J5(I): Forêt(M:r4.p4) | J1(H): ('SABOTAGE_SAC', -1, -1), J2(R): Lisière(G10#2), J3(E): ('SABOTAGE_SAC', -1, -1), J4(M): Forêt(M:r4.p4), J5(I): Forêt(M:r4.p4) | 3.1: Construction(G10#2), Construction(G8#5) · Le Patron inspecte r5(I) · J3(E) Sabotage->Abatteuse(E:r3) [Sabotage] | **-3 a.** / 0 dém. → `32 a.` |
| `B` | J1(H): Forêt(I:r5.p5), J2(R): Lisière(R8#3), J3(E): Lisière(R8#3), J4(M): Forêt(M:r4.p4), J5(I): Forêt(I:r5.p5) | J1(H): Forêt(M:r4.p4), J2(R): Lisière(R6#9), J3(E): Forêt(M:r4.p4), J4(M): Forêt(I:r5.p5), J5(I): Lisière(R6#9) | J1(H): Forêt(M:r4.p4), J2(R): Lisière(R6#9), J3(E): Forêt(M:r4.p4), J4(M): Forêt(I:r5.p5), J5(I): Lisière(R6#9) | 3.1: Construction(R8#3), Construction(R6#9) · Le Patron inspecte r2(R) | **-2 a.** / 0 dém. → `45 a.` |

#### Tour 5

- **État & Paravents par régime** *(après divergence d'historique aux tours précédents)* :
  - `A` (27a fin tour) — Paravents : J1(H): Bulldozer(R:r2.p4) dés=(4,0)->col. 4 ; J2(R): jeton=20 ; J3(E): Bulldozer(E:r3.p2) dés=(4,0)->col. 4 ; J4(M): Abatteuse(H:r1.p4) dés=(2,0)->col. 2 ; J5(I): Abatteuse(M:r4.p4) dés=(4,0)->col. 4
  - `C1-Public` (32a fin tour) — Paravents : J1(H): Bulldozer(M:r4.p4) dés=(4,0)->col. 4 ; J2(R): Bulldozer(H:r1.p3) dés=(2,0)->col. 2 ; J3(E): Bulldozer(E:r3.p3) dés=(4,0)->col. 4 ; J4(M): jeton=27 ; J5(I): Abatteuse(I:r5.p3) dés=(4,0)->col. 4
  - `C2` (32a fin tour) — Paravents : J1(H): Bulldozer(I:r5.p2) dés=(4,0)->col. 4 ; J2(R): Abatteuse(I:r5.p4) dés=(2,0)->col. 2 ; J3(E): jeton=28 ; J4(M): jeton=26 ; J5(I): Abatteuse(H:r1.p4) dés=(4,0)->col. 4
  - `B` (40a fin tour) — Paravents : J1(H): Bulldozer(I:r5.p3) dés=(4,0)->col. 4 ; J2(R): Bulldozer(E:r3.p3) dés=(2,0)->col. 2 ; J3(E): Abatteuse(E:r3.p2) dés=(4,0)->col. 4 ; J4(M): Abatteuse(R:r2.p5) dés=(2,0)->col. 2 ; J5(I): Bulldozer(R:r2.p2) dés=(4,0)->col. 4

| Régime | Poses `2.1` | Poses `2.2` Réflexion | Poses `2.2` Définitif (⚡ réajustements) | Résolution `3.1–5.2` (Projets, Ouverture, Actions) | Coupe / Démont. / Reste |
|---|---|---|---|---|---|
| `A` | J1(H): ('SABOTAGE_SAC', -1, -1), J2(R): Rêve(col. 4), J3(E): Rêve(col. 4), J4(M): Rêve(col. 6), J5(I): ('SABOTAGE_SAC', -1, -1) | J1(H): Forêt(H:r1.p3), J2(R): Forêt(I:r5.p4), J3(E): ('SABOTAGE_SAC', -1, -1), J4(M): Forêt(I:r5.p4), J5(I): Forêt(I:r5.p4) | J1(H): Forêt(H:r1.p3), J2(R): Forêt(I:r5.p4), J3(E): ('SABOTAGE_SAC', -1, -1), J4(M): Forêt(I:r5.p4), J5(I): Forêt(I:r5.p4) | Le Patron inspecte r1(H) · J2(R) Sabotage->Abatteuse(H:r1) [Sabotage] | **-3 a.** / 0 dém. → `27 a.` |
| `C1-Public` | J1(H): Forêt(M:r4.p4), J2(R): ('SABOTAGE_SAC', -1, -1), J3(E): Rêve(col. 6), J4(M): Forêt(M:r4.p4), J5(I): Forêt(I:r5.p3) | J1(H): Forêt(I:r5.p3), J2(R): Lisière(G10#2), J3(E): Forêt(M:r4.p4), J4(M): ('SABOTAGE_SAC', -1, -1), J5(I): ('SABOTAGE_SAC', -1, -1) | J1(H): Forêt(I:r5.p3), J2(R): Lisière(G10#2), J3(E): Forêt(M:r4.p4), J4(M): ('SABOTAGE_SAC', -1, -1), J5(I): ('SABOTAGE_SAC', -1, -1) | Engagement standard · J4(M) Sabotage->Abatteuse(I:r5) [Sabotage] | **-4 a.** / 0 dém. → `32 a.` |
| `C2` | J1(H): Forêt(I:r5.p2), J2(R): Lisière(G9#1), J3(E): Forêt(E:r3.p5), J4(M): ('SABOTAGE_SAC', -1, -1), J5(I): ('SABOTAGE_SAC', -1, -1) | J1(H): ('SABOTAGE_SAC', -1, -1), J2(R): Lisière(G13#6), J3(E): Lisière(G9#1), J4(M): Lisière(G13#6), J5(I): Forêt(I:r5.p2) | J1(H): ('SABOTAGE_SAC', -1, -1), J2(R): Lisière(G13#6), J3(E): Lisière(G9#1), J4(M): Lisière(G13#6), J5(I): Forêt(I:r5.p2) | 3.1: Construction(G9#1), Construction(G13#6) · Le Patron inspecte r5(I) · J4(M) Sabotage->Abatteuse(I:r5) [Sabotage], J3(E) Sabotage->Bulldozer(M:r4) [Sabotage] | **-3 a.** / 0 dém. → `32 a.` |
| `B` | J1(H): Forêt(R:r2.p5), J2(R): Forêt(R:r2.p5), J3(E): Lisière(G8#5), J4(M): Lisière(G8#5), J5(I): Forêt(I:r5.p3) | J1(H): Forêt(I:r5.p3), J2(R): Forêt(R:r2.p2), J3(E): Forêt(R:r2.p2), J4(M): Forêt(R:r2.p5), J5(I): Forêt(I:r5.p3) | J1(H): Forêt(I:r5.p3), J2(R): Forêt(R:r2.p2), J3(E): Forêt(R:r2.p2), J4(M): Forêt(R:r2.p5), J5(I): Forêt(I:r5.p3) | 3.1: Construction(G8#5) · Le Patron inspecte r2(R) | **-5 a.** / 0 dém. → `40 a.` |

#### Tour 6

- **État & Paravents par régime** *(après divergence d'historique aux tours précédents)* :
  - `A` (23a fin tour) — Paravents : J1(H): Abatteuse(M:r4.p4) dés=(3,0)->col. 3 ; J2(R): jeton=25 ; J3(E): Abatteuse(R:r2.p4) dés=(1,0)->col. 1 ; J4(M): jeton=28 ; J5(I): jeton=21
  - `C1-Public` (29a fin tour) — Paravents : J1(H): Abatteuse(I:r5.p1) dés=(3,0)->col. 3 ; J2(R): Bulldozer(M:r4.p4) dés=(1,0)->col. 1 ; J3(E): jeton=22 ; J4(M): Abatteuse(H:r1.p3) dés=(5,0)->col. 5 ; J5(I): Abatteuse(M:r4.p4) dés=(4,0)->col. 4
  - `C2` (28a fin tour) — Paravents : J1(H): Abatteuse(I:r5.p3) dés=(3,0)->col. 3 ; J2(R): Bulldozer(I:r5.p2) dés=(1,0)->col. 1 ; J3(E): Bulldozer(E:r3.p4) dés=(1,0)->col. 1 ; J4(M): Bulldozer(M:r4.p3) dés=(5,0)->col. 5 ; J5(I): Bulldozer(R:r2.p3) dés=(4,0)->col. 4
  - `B` (40a fin tour) — Paravents : J1(H): Bulldozer(R:r2.p1) dés=(3,0)->col. 3 ; J2(R): Abatteuse(H:r1.p4) dés=(1,0)->col. 1 ; J3(E): Bulldozer(H:r1.p2) dés=(1,0)->col. 1 ; J4(M): Abatteuse(M:r4.p4) dés=(5,0)->col. 5 ; J5(I): Bulldozer(I:r5.p3) dés=(4,0)->col. 4

| Régime | Poses `2.1` | Poses `2.2` Réflexion | Poses `2.2` Définitif (⚡ réajustements) | Résolution `3.1–5.2` (Projets, Ouverture, Actions) | Coupe / Démont. / Reste |
|---|---|---|---|---|---|
| `A` | J1(H): Forêt(M:r4.p5), J2(R): Lisière(R4#0), J3(E): Rêve(col. 4), J4(M): Forêt(M:r4.p5), J5(I): ('SABOTAGE_SAC', -1, -1) | J1(H): ('SABOTAGE_SAC', -1, -1), J2(R): Lisière(R4#0), J3(E): ('SABOTAGE_SAC', -1, -1), J4(M): ('SABOTAGE_SAC', -1, -1), J5(I): Rêve(col. 4) | J1(H): ('SABOTAGE_SAC', -1, -1), J2(R): Lisière(R4#0), J3(E): ('SABOTAGE_SAC', -1, -1), J4(M): ('SABOTAGE_SAC', -1, -1), J5(I): Rêve(col. 4) | 3.1: Construction(R4#0) · Le Patron inspecte r1(H) · J4(M) Sabotage->Abatteuse(M:r4) [Sabotage], J2(R) Sabotage->Abatteuse(R:r2) [Sabotage], J5(I) Sabotage->Abatteuse(M:r4) [Sabotage] | **-4 a.** / 0 dém. → `23 a.` |
| `C1-Public` | J1(H): Forêt(I:r5.p1), J2(R): ('SABOTAGE_SAC', -1, -1), J3(E): Lisière(R7#4), J4(M): Forêt(M:r4.p4), J5(I): Forêt(I:r5.p1) | J1(H): Lisière(R7#4), J2(R): Forêt(R:r2.p3), J3(E): Forêt(M:r4.p4), J4(M): Forêt(M:r4.p4), J5(I): ('SABOTAGE_SAC', -1, -1) | J1(H): Lisière(R7#4), J2(R): Forêt(R:r2.p3), J3(E): Forêt(M:r4.p4), J4(M): Forêt(M:r4.p4), J5(I): ('SABOTAGE_SAC', -1, -1) | 3.1: Construction(R7#4) · Engagement standard · J3(E) Sabotage->Abatteuse(M:r4) [Sabotage] | **-3 a.** / 0 dém. → `29 a.` |
| `C2` | J1(H): Forêt(M:r4.p4), J2(R): Rêve(col. 5), J3(E): Forêt(E:r3.p5), J4(M): Forêt(M:r4.p4), J5(I): Forêt(I:r5.p2) | J1(H): ('SABOTAGE_SAC', -1, -1), J2(R): Forêt(E:r3.p5), J3(E): Forêt(E:r3.p5), J4(M): Forêt(M:r4.p4), J5(I): Forêt(I:r5.p2) | J1(H): ('SABOTAGE_SAC', -1, -1), J2(R): Forêt(E:r3.p5), J3(E): Forêt(E:r3.p5), J4(M): Forêt(M:r4.p4), J5(I): Forêt(I:r5.p2) | Le Patron inspecte r5(I) | **-4 a.** / 1 dém. → `28 a.` |
| `B` | J1(H): Forêt(H:r1.p5), J2(R): Forêt(R:r2.p1), J3(E): Rêve(col. 5), J4(M): Rêve(col. 5), J5(I): Forêt(I:r5.p3) | J1(H): Forêt(I:r5.p3), J2(R): Forêt(R:r2.p1), J3(E): Forêt(I:r5.p3), J4(M): Forêt(H:r1.p3), J5(I): Forêt(H:r1.p5) | J1(H): Forêt(I:r5.p3), J2(R): Forêt(R:r2.p1), J3(E): Forêt(I:r5.p3), J4(M): Forêt(H:r1.p3), J5(I): Forêt(H:r1.p5) | Le Patron inspecte r5(I) | **-0 a.** / 0 dém. → `40 a.` |

#### Tour 7

- **État & Paravents par régime** *(après divergence d'historique aux tours précédents)* :
  - `A` (18a fin tour) — Paravents : J1(H): Abatteuse(E:r3.p4) dés=(1,0)->col. 1 ; J2(R): Bulldozer(H:r1.p2) dés=(4,0)->col. 4 ; J3(E): Abatteuse(R:r2.p2) dés=(5,0)->col. 5 ; J4(M): Bulldozer(M:r4.p4) dés=(3,0)->col. 3 ; J5(I): Bulldozer(R:r2.p2) dés=(4,0)->col. 4 [Altérée]
  - `C1-Public` (26a fin tour) — Paravents : J1(H): Abatteuse(R:r2.p4) dés=(1,0)->col. 1 ; J2(R): Abatteuse(H:r1.p3) dés=(4,0)->col. 4 ; J3(E): jeton=29 ; J4(M): Abatteuse(M:r4.p2) dés=(3,0)->col. 3 ; J5(I): Abatteuse(I:r5.p1) dés=(4,0)->col. 4
  - `C2` (24a fin tour) — Paravents : J1(H): Bulldozer(M:r4.p3) dés=(1,0)->col. 1 ; J2(R): Abatteuse(E:r3.p4) dés=(4,0)->col. 4 ; J3(E): Abatteuse(R:r2.p4) dés=(5,0)->col. 5 ; J4(M): Abatteuse(I:r5.p2) dés=(3,0)->col. 3 ; J5(I): Bulldozer(I:r5.p1) dés=(4,0)->col. 4
  - `B` (37a fin tour) — Paravents : J1(H): Bulldozer(M:r4.p4) dés=(1,0)->col. 1 ; J2(R): Abatteuse(E:r3.p2) dés=(4,0)->col. 4 ; J3(E): Abatteuse(H:r1.p5) dés=(5,0)->col. 5 ; J4(M): Abatteuse(I:r5.p5) dés=(3,0)->col. 3 ; J5(I): Bulldozer(R:r2.p1) dés=(4,0)->col. 4

| Régime | Poses `2.1` | Poses `2.2` Réflexion | Poses `2.2` Définitif (⚡ réajustements) | Résolution `3.1–5.2` (Projets, Ouverture, Actions) | Coupe / Démont. / Reste |
|---|---|---|---|---|---|
| `A` | J1(H): Forêt(R:r2.p1), J2(R): Rêve(col. 3), J3(E): Rêve(col. 5), J4(M): Rêve(col. 5), J5(I): Forêt(I:r5.p4) | J1(H): Forêt(I:r5.p4), J2(R): Forêt(H:r1.p5), J3(E): Rêve(col. 3), J4(M): ('SABOTAGE_SAC', -1, -1), J5(I): Forêt(I:r5.p4) | J1(H): Forêt(I:r5.p4), J2(R): Forêt(H:r1.p5), J3(E): Rêve(col. 3), J4(M): ('SABOTAGE_SAC', -1, -1), J5(I): Forêt(I:r5.p4) | Le Patron inspecte r1(H) | **-5 a.** / 1 dém. → `18 a.` |
| `C1-Public` | J1(H): Forêt(R:r2.p4), J2(R): Rêve(col. 4), J3(E): Rêve(col. 4), J4(M): Forêt(M:r4.p2), J5(I): Forêt(I:r5.p1) | J1(H): Forêt(R:r2.p4), J2(R): Forêt(M:r4.p4), J3(E): Forêt(I:r5.p1), J4(M): Forêt(M:r4.p2), J5(I): ('SABOTAGE_SAC', -1, -1) | J1(H): Forêt(R:r2.p4), J2(R): Forêt(M:r4.p4), J3(E): Forêt(I:r5.p1), J4(M): Forêt(M:r4.p2), J5(I): ('SABOTAGE_SAC', -1, -1) | Le Patron inspecte r5(I) · J3(E) Sabotage->Abatteuse(R:r2) [Sabotage] | **-3 a.** / 0 dém. → `26 a.` |
| `C2` | J1(H): Forêt(M:r4.p4), J2(R): Rêve(col. 4), J3(E): Forêt(E:r3.p5), J4(M): Forêt(M:r4.p4), J5(I): Forêt(I:r5.p1) | J1(H): ('SABOTAGE_SAC', -1, -1), J2(R): Forêt(I:r5.p2), J3(E): Forêt(E:r3.p5), J4(M): Forêt(I:r5.p2), J5(I): Forêt(I:r5.p1) | J1(H): ('SABOTAGE_SAC', -1, -1), J2(R): Forêt(I:r5.p2), J3(E): Forêt(E:r3.p5), J4(M): Forêt(I:r5.p2), J5(I): Forêt(I:r5.p1) | Engagement standard | **-5 a.** / 0 dém. → `24 a.` |
| `B` | J1(H): Forêt(M:r4.p5), J2(R): Forêt(R:r2.p1), J3(E): Rêve(col. 5), J4(M): Forêt(M:r4.p5), J5(I): Rêve(col. 5) | J1(H): Forêt(E:r3.p2), J2(R): Forêt(E:r3.p2), J3(E): Forêt(E:r3.p2), J4(M): Forêt(R:r2.p1), J5(I): Forêt(M:r4.p5) | J1(H): Forêt(E:r3.p2), J2(R): Forêt(E:r3.p2), J3(E): Forêt(E:r3.p2), J4(M): Forêt(R:r2.p1), J5(I): Forêt(M:r4.p5) | Le Patron inspecte r5(I) | **-3 a.** / 1 dém. → `37 a.` |

---

## Cas 2 — Limite du silence (friction incompressible)

> B surpasse nettement C2 sur une urgence asymétrique ou multiple qui n'a pas pu circuler par les seuls signaux silencieux.

- **Identifiant du tirage** : `etude_coordination_paravent_v9_0_blanc__twin04_N6-HOIEMR_r95` | **Cercle** : `N6-HOIEMR` (6 joueurs : J1:H — J2:O — J3:I — J4:E — J5:M — J6:R · dotation initiale `66` arbres) | **Graine** : `seed=20261210, rep=95`

### Bilan final comparé sur ce même tirage

| Régime | Arbres sauvés | Taux de survie | Écart vs `A` | Fin de partie | Tour de clôture |
|---|---:|---:|---:|---|---:|
| **`A`** | `23 / 66` | **34.85 %** | +0.00 pts | Tour 7 atteint | `T7` |
| **`C1-Public`** | `31 / 66` | **46.97 %** | +12.12 pts | Tour 7 atteint | `T7` |
| **`C2`** | `38 / 66` | **57.58 %** | +22.73 pts | Tour 7 atteint | `T7` |
| **`B`** | `46 / 66` | **69.70 %** | +34.85 pts | Tour 7 atteint | `T7` |

### Chronique pas à pas (Tour par Tour sous `A`, `C1-Public`, `C2`, `B`)

#### Tour 1

- **Paravents tirés (communs aux régimes)** : J1(H): Bulldozer(O:r2.p2) dés=(6,0)->col. 6 ; J2(O): Abatteuse(O:r2.p3) dés=(4,5)->col. 0 ; J3(I): Abatteuse(R:r6.p3) dés=(5,0)->col. 5 ; J4(E): Abatteuse(H:r1.p3) dés=(6,0)->col. 6 ; J5(M): Bulldozer(M:r5.p2) dés=(6,0)->col. 6 ; J6(R): Abatteuse(E:r4.p3) dés=(4,0)->col. 4 [Altérée]

| Régime | Poses `2.1` | Poses `2.2` Réflexion | Poses `2.2` Définitif (⚡ réajustements) | Résolution `3.1–5.2` (Projets, Ouverture, Actions) | Coupe / Démont. / Reste |
|---|---|---|---|---|---|
| `A` | J1(H): Lisière(M5#4), J2(O): Lisière(M3#3), J3(I): Lisière(M5#4), J4(E): Lisière(R7#6), J5(M): Lisière(R7#6), J6(R): Lisière(R5#0) | J1(H): Lisière(R5#0), J2(O): Lisière(R4#11), J3(I): Lisière(M3#3), J4(E): Lisière(R10#5), J5(M): Lisière(R10#5), J6(R): Lisière(R4#11) | J1(H): Lisière(R5#0), J2(O): Lisière(R4#11), J3(I): Lisière(M3#3), J4(E): Lisière(R10#5), J5(M): Lisière(R10#5), J6(R): Lisière(R4#11) | 3.1: Construction(R5#0), Construction(M3#3), Construction(M5#4), Construction(R10#5), Construction(R7#6), Construction(R4#11) · Engagement standard | **-10 a.** / 0 dém. → `56 a.` |
| `C1-Public` | J1(H): Lisière(M5#4), J2(O): Lisière(M3#3), J3(I): Lisière(M5#4), J4(E): Lisière(R7#6), J5(M): Lisière(M3#3), J6(R): Lisière(R5#0) | J1(H): Lisière(R5#0), J2(O): Lisière(R10#5), J3(I): Lisière(R7#6), J4(E): Lisière(R4#11), J5(M): Forêt(M:r5.p1), J6(R): Lisière(R4#11) | J1(H): Lisière(R5#0), J2(O): Lisière(R10#5), J3(I): Lisière(R7#6), J4(E): Lisière(R4#11), J5(M): Forêt(M:r5.p1), J6(R): Lisière(R4#11) | 3.1: Construction(R5#0), Construction(M3#3), Construction(M5#4), Construction(R7#6), Construction(R4#11) · Engagement standard | **-10 a.** / 0 dém. → `56 a.` |
| `C2` | J1(H): Forêt(O:r2.p1), J2(O): Lisière(M3#3), J3(I): Lisière(M5#4), J4(E): Lisière(M3#3), J5(M): Forêt(M:r5.p1), J6(R): Lisière(R4#11) | J1(H): Lisière(R4#11), J2(O): Forêt(E:r4.p2), J3(I): Lisière(R7#6), J4(E): Lisière(R7#6), J5(M): Lisière(M5#4), J6(R): Forêt(E:r4.p2) | J1(H): Lisière(R4#11), J2(O): Forêt(E:r4.p2), J3(I): Lisière(R7#6), J4(E): Lisière(R7#6), J5(M): Lisière(M5#4), J6(R): Forêt(E:r4.p2) | 3.1: Construction(M3#3), Construction(M5#4), Construction(R7#6), Construction(R4#11) · Engagement standard | **-8 a.** / 0 dém. → `58 a.` |
| `B` | J1(H): Forêt(M:r5.p1), J2(O): Forêt(O:r2.p1), J3(I): Lisière(M5#4), J4(E): Forêt(O:r2.p1), J5(M): Forêt(M:r5.p1), J6(R): Lisière(M3#3) | J1(H): Lisière(R7#6), J2(O): Forêt(E:r4.p2), J3(I): Lisière(M5#4), J4(E): Lisière(M3#3), J5(M): Lisière(R7#6), J6(R): Forêt(E:r4.p2) | J1(H): Lisière(R7#6), J2(O): Forêt(E:r4.p2), J3(I): Lisière(M5#4), J4(E): Lisière(M3#3), J5(M): Lisière(R7#6), J6(R): Forêt(E:r4.p2) | 3.1: Construction(M3#3), Construction(M5#4), Construction(R7#6) · Engagement standard | **-6 a.** / 0 dém. → `60 a.` |

#### Tour 2 — 🎯 TOUR CHARNIÈRE DE DIVERGENCE

- **Paravents tirés (communs aux régimes)** : J1(H): Abatteuse(R:r6.p3) dés=(6,0)->col. 6 ; J2(O): Bulldozer(R:r6.p2) dés=(6,1)->col. 0 ; J3(I): Bulldozer(M:r5.p2) dés=(6,0)->col. 6 ; J4(E): Abatteuse(I:r3.p3) dés=(3,0)->col. 3 ; J5(M): Abatteuse(M:r5.p3) dés=(5,0)->col. 5 ; J6(R): Bulldozer(H:r1.p2) dés=(2,0)->col. 2

| Régime | Poses `2.1` | Poses `2.2` Réflexion | Poses `2.2` Définitif (⚡ réajustements) | Résolution `3.1–5.2` (Projets, Ouverture, Actions) | Coupe / Démont. / Reste |
|---|---|---|---|---|---|
| `A` | J1(H): Lisière(G8#7), J2(O): Lisière(G15#2), J3(I): Lisière(G15#2), J4(E): Lisière(G8#7), J5(M): Lisière(G11#1), J6(R): Lisière(G11#1) | J1(H): Lisière(G1#8), J2(O): Lisière(G9#10), J3(I): Lisière(G9#10), J4(E): Rêve(col. 6), J5(M): Forêt(E:r4.p3), J6(R): Lisière(G1#8) | J1(H): Lisière(G1#8), J2(O): Lisière(G9#10), J3(I): Lisière(G9#10), J4(E): Rêve(col. 6), J5(M): Forêt(E:r4.p3), J6(R): Lisière(G1#8) | 3.1: Construction(G11#1), Construction(G15#2), Construction(G8#7), Construction(G1#8), Construction(G9#10) · Le Patron inspecte r6(R) | **-9 a.** / 1 dém. → `49 a.` |
| `C1-Public` | J1(H): Lisière(G8#7), J2(O): Forêt(R:r6.p1), J3(I): Lisière(G15#2), J4(E): Forêt(E:r4.p3), J5(M): Lisière(G8#7), J6(R): Rêve(col. 6) | J1(H): Forêt(R:r6.p2), J2(O): Forêt(R:r6.p1), J3(I): Lisière(G1#8), J4(E): Lisière(G11#1), J5(M): Lisière(G11#1), J6(R): Lisière(G15#2) | J1(H): Forêt(R:r6.p2), J2(O): Forêt(R:r6.p1), J3(I): Lisière(G1#8), J4(E): Lisière(G11#1), J5(M): Lisière(G11#1), J6(R): Lisière(G15#2) | 3.1: Construction(G11#1), Construction(G15#2), Construction(G8#7) · Le Patron inspecte r6(R) | **-9 a.** / 0 dém. → `48 a.` |
| `C2` | J1(H): Forêt(R:r6.p2), J2(O): Forêt(R:r6.p1), J3(I): Forêt(R:r6.p2), J4(E): Forêt(E:r4.p3), J5(M): Rêve(col. 6), J6(R): Forêt(R:r6.p2) | J1(H): Lisière(G15#2), J2(O): Forêt(R:r6.p1), J3(I): Lisière(G8#7), J4(E): Lisière(G11#1), J5(M): Lisière(G11#1), J6(R): Lisière(G8#7) | J1(H): Lisière(G15#2), J2(O): Forêt(R:r6.p1), J3(I): Lisière(G8#7), J4(E): Lisière(G11#1), J5(M): Lisière(G11#1), J6(R): Lisière(G8#7) | 3.1: Construction(G11#1), Construction(G8#7) · Le Patron inspecte r6(R) | **-7 a.** / 0 dém. → `52 a.` |
| `B` | J1(H): Forêt(R:r6.p1), J2(O): Forêt(R:r6.p1), J3(I): Forêt(R:r6.p2), J4(E): Rêve(col. 6), J5(M): Forêt(R:r6.p2), J6(R): Forêt(R:r6.p2) | J1(H): Lisière(G8#7), J2(O): Forêt(I:r3.p4), J3(I): Forêt(M:r5.p1), J4(E): Forêt(I:r3.p4), J5(M): Forêt(I:r3.p4), J6(R): Forêt(M:r5.p1) | J1(H): Lisière(G8#7), J2(O): Forêt(I:r3.p4), J3(I): Forêt(M:r5.p1), J4(E): Forêt(I:r3.p4), J5(M): Forêt(I:r3.p4), J6(R): Forêt(M:r5.p1) | Le Patron inspecte r6(R) | **-3 a.** / 0 dém. → `58 a.` |

#### Tour 3

- **État & Paravents par régime** *(après divergence d'historique aux tours précédents)* :
  - `A` (42a fin tour) — Paravents : J1(H): Bulldozer(M:r5.p2) dés=(2,0)->col. 2 ; J2(O): Abatteuse(H:r1.p3) dés=(2,2)->col. 2 ; J3(I): Abatteuse(M:r5.p3) dés=(2,0)->col. 2 ; J4(E): Abatteuse(R:r6.p2) dés=(4,0)->col. 4 ; J5(M): Bulldozer(I:r3.p2) dés=(5,0)->col. 5 ; J6(R): Bulldozer(H:r1.p3) dés=(4,0)->col. 4
  - `C1-Public` (43a fin tour) — Paravents : J1(H): Abatteuse(E:r4.p2) dés=(2,0)->col. 2 ; J2(O): Bulldozer(H:r1.p3) dés=(2,2)->col. 2 ; J3(I): Abatteuse(M:r5.p3) dés=(2,0)->col. 2 ; J4(E): Bulldozer(R:r6.p1) dés=(4,0)->col. 4 ; J5(M): Bulldozer(I:r3.p2) dés=(5,0)->col. 5 ; J6(R): Bulldozer(M:r5.p2) dés=(4,0)->col. 4
  - `C2` (48a fin tour) — Paravents : J1(H): Bulldozer(I:r3.p2) dés=(2,0)->col. 2 ; J2(O): Bulldozer(H:r1.p3) dés=(2,2)->col. 2 ; J3(I): Bulldozer(O:r2.p2) dés=(2,0)->col. 2 ; J4(E): Bulldozer(R:r6.p2) dés=(4,0)->col. 4 ; J5(M): Abatteuse(O:r2.p3) dés=(5,0)->col. 5 ; J6(R): Abatteuse(H:r1.p3) dés=(4,0)->col. 4
  - `B` (54a fin tour) — Paravents : J1(H): Bulldozer(I:r3.p2) dés=(2,0)->col. 2 ; J2(O): Bulldozer(H:r1.p3) dés=(2,2)->col. 2 ; J3(I): Bulldozer(O:r2.p2) dés=(2,0)->col. 2 ; J4(E): Bulldozer(R:r6.p2) dés=(4,0)->col. 4 ; J5(M): Abatteuse(O:r2.p3) dés=(5,0)->col. 5 ; J6(R): Abatteuse(H:r1.p3) dés=(4,0)->col. 4

| Régime | Poses `2.1` | Poses `2.2` Réflexion | Poses `2.2` Définitif (⚡ réajustements) | Résolution `3.1–5.2` (Projets, Ouverture, Actions) | Coupe / Démont. / Reste |
|---|---|---|---|---|---|
| `A` | J1(H): Lisière(R7#6), J2(O): Forêt(R:r6.p5), J3(I): Lisière(R10#5), J4(E): Forêt(R:r6.p5), J5(M): Lisière(R7#6), J6(R): Forêt(R:r6.p5) | J1(H): Forêt(I:r3.p3), J2(O): Lisière(R10#5), J3(I): Forêt(I:r3.p5), J4(E): Lisière(R5#0), J5(M): ('SABOTAGE_SAC', -1, -1), J6(R): Lisière(R5#0) | J1(H): Forêt(I:r3.p3), J2(O): Lisière(R10#5), J3(I): Forêt(I:r3.p5), J4(E): Lisière(R5#0), J5(M): ('SABOTAGE_SAC', -1, -1), J6(R): Lisière(R5#0) | 3.1: Construction(R5#0), Construction(R10#5), Construction(R7#6) · Engagement standard | **-10 a.** / 0 dém. → `42 a.` |
| `C1-Public` | J1(H): Forêt(E:r4.p3), J2(O): Lisière(R5#0), J3(I): Forêt(I:r3.p5), J4(E): Lisière(R5#0), J5(M): Lisière(G1#8), J6(R): Lisière(G1#8) | J1(H): Lisière(R10#5), J2(O): Forêt(I:r3.p5), J3(I): Forêt(E:r4.p3), J4(E): Lisière(R7#6), J5(M): Lisière(R7#6), J6(R): Forêt(I:r3.p5) | J1(H): Lisière(R10#5), J2(O): Forêt(I:r3.p5), J3(I): Forêt(E:r4.p3), J4(E): Lisière(R7#6), J5(M): Lisière(R7#6), J6(R): Forêt(I:r3.p5) | 3.1: Construction(R5#0), Construction(R7#6), Construction(G1#8) · Engagement standard | **-7 a.** / 0 dém. → `43 a.` |
| `C2` | J1(H): Forêt(I:r3.p3), J2(O): Lisière(R5#0), J3(I): Forêt(I:r3.p5), J4(E): Forêt(E:r4.p3), J5(M): Lisière(R7#6), J6(R): Lisière(R5#0) | J1(H): Lisière(R10#5), J2(O): Forêt(I:r3.p5), J3(I): Lisière(R7#6), J4(E): Forêt(I:r3.p5), J5(M): Forêt(O:r2.p3), J6(R): Forêt(E:r4.p3) | J1(H): Lisière(R10#5), J2(O): Forêt(I:r3.p5), J3(I): Lisière(R7#6), J4(E): Forêt(I:r3.p5), J5(M): Forêt(O:r2.p3), J6(R): Forêt(E:r4.p3) | 3.1: Construction(R5#0), Construction(R7#6) · Le Patron inspecte r6(R) | **-6 a.** / 0 dém. → `48 a.` |
| `B` | J1(H): Forêt(H:r1.p4), J2(O): Forêt(O:r2.p3), J3(I): Lisière(R4#11), J4(E): Forêt(H:r1.p4), J5(M): Lisière(R4#11), J6(R): Forêt(H:r1.p4) | J1(H): Lisière(R10#5), J2(O): Forêt(R:r6.p3), J3(I): Lisière(R5#0), J4(E): Forêt(I:r3.p3), J5(M): Forêt(R:r6.p3), J6(R): Lisière(R10#5) | J1(H): Lisière(R10#5), J2(O): Forêt(R:r6.p3), J3(I): Lisière(R5#0), J4(E): Forêt(I:r3.p3), J5(M): Forêt(R:r6.p3), J6(R): Lisière(R10#5) | 3.1: Construction(R10#5), Construction(R4#11) · Le Patron inspecte r6(R) | **-5 a.** / 0 dém. → `54 a.` |

#### Tour 4

- **État & Paravents par régime** *(après divergence d'historique aux tours précédents)* :
  - `A` (35a fin tour) — Paravents : J1(H): Bulldozer(O:r2.p2) dés=(3,0)->col. 3 ; J2(O): Abatteuse(R:r6.p2) dés=(1,5)->col. 0 ; J3(I): Abatteuse(O:r2.p3) dés=(2,0)->col. 2 ; J4(E): Abatteuse(E:r4.p2) dés=(5,0)->col. 5 ; J5(M): Bulldozer(E:r4.p2) dés=(6,0)->col. 6 ; J6(R): Abatteuse(M:r5.p4) dés=(2,0)->col. 2
  - `C1-Public` (38a fin tour) — Paravents : J1(H): Abatteuse(R:r6.p1) dés=(3,0)->col. 3 ; J2(O): Bulldozer(R:r6.p4) dés=(1,5)->col. 0 ; J3(I): Bulldozer(E:r4.p2) dés=(2,0)->col. 2 ; J4(E): Abatteuse(M:r5.p4) dés=(5,0)->col. 5 ; J5(M): Abatteuse(H:r1.p3) dés=(6,0)->col. 6 ; J6(R): Abatteuse(O:r2.p3) dés=(2,0)->col. 2
  - `C2` (47a fin tour) — Paravents : J1(H): jeton=26 ; J2(O): Abatteuse(E:r4.p2) dés=(1,5)->col. 0 ; J3(I): jeton=23 ; J4(E): Bulldozer(H:r1.p4) dés=(5,0)->col. 5 ; J5(M): Bulldozer(E:r4.p2) dés=(6,0)->col. 6 ; J6(R): Bulldozer(M:r5.p2) dés=(2,0)->col. 2
  - `B` (51a fin tour) — Paravents : J1(H): Abatteuse(E:r4.p2) dés=(3,0)->col. 3 ; J2(O): Bulldozer(O:r2.p2) dés=(1,5)->col. 0 ; J3(I): Bulldozer(M:r5.p2) dés=(2,0)->col. 2 ; J4(E): Abatteuse(O:r2.p2) dés=(5,0)->col. 5 ; J5(M): Bulldozer(E:r4.p2) dés=(6,0)->col. 6 ; J6(R): Abatteuse(M:r5.p3) dés=(2,0)->col. 2

| Régime | Poses `2.1` | Poses `2.2` Réflexion | Poses `2.2` Définitif (⚡ réajustements) | Résolution `3.1–5.2` (Projets, Ouverture, Actions) | Coupe / Démont. / Reste |
|---|---|---|---|---|---|
| `A` | J1(H): Forêt(E:r4.p3), J2(O): Lisière(G2#9), J3(I): Lisière(G2#9), J4(E): ('SABOTAGE_SAC', -1, -1), J5(M): Lisière(G9#10), J6(R): Lisière(G9#10) | J1(H): ('SABOTAGE_SAC', -1, -1), J2(O): Forêt(M:r5.p5), J3(I): Forêt(M:r5.p5), J4(E): Forêt(E:r4.p3), J5(M): ('SABOTAGE_SAC', -1, -1), J6(R): Forêt(M:r5.p5) | J1(H): ('SABOTAGE_SAC', -1, -1), J2(O): Forêt(M:r5.p5), J3(I): Forêt(M:r5.p5), J4(E): Forêt(E:r4.p3), J5(M): ('SABOTAGE_SAC', -1, -1), J6(R): Forêt(M:r5.p5) | 3.1: Construction(G2#9), Construction(G9#10) · Le Patron inspecte r4(E) | **-8 a.** / 0 dém. → `35 a.` |
| `C1-Public` | J1(H): Forêt(E:r4.p3), J2(O): Forêt(O:r2.p3), J3(I): ('SABOTAGE_SAC', -1, -1), J4(E): Forêt(E:r4.p3), J5(M): Forêt(M:r5.p5), J6(R): Forêt(R:r6.p5) | J1(H): Forêt(M:r5.p5), J2(O): Forêt(M:r5.p5), J3(I): Forêt(I:r3.p3), J4(E): Rêve(col. 5), J5(M): Forêt(H:r1.p1), J6(R): Forêt(O:r2.p4) | J1(H): Forêt(M:r5.p5), J2(O): Forêt(M:r5.p5), J3(I): Forêt(I:r3.p3), J4(E): Rêve(col. 5), J5(M): Forêt(H:r1.p1), J6(R): Forêt(O:r2.p4) | Le Patron inspecte r4(E) | **-6 a.** / 0 dém. → `38 a.` |
| `C2` | J1(H): Lisière(G1#8), J2(O): Lisière(G15#2), J3(I): ('SABOTAGE_SAC', -1, -1), J4(E): ('SABOTAGE_SAC', -1, -1), J5(M): Forêt(E:r4.p1), J6(R): Lisière(G1#8) | J1(H): Rêve(col. 5), J2(O): ('SABOTAGE_SAC', -1, -1), J3(I): Lisière(G15#2), J4(E): Rêve(col. 5), J5(M): Forêt(E:r4.p1), J6(R): Forêt(M:r5.p3) | J1(H): Rêve(col. 5), J2(O): ('SABOTAGE_SAC', -1, -1), J3(I): Lisière(G15#2), J4(E): Rêve(col. 5), J5(M): Forêt(E:r4.p1), J6(R): Forêt(M:r5.p3) | 3.1: Construction(G15#2), Construction(G1#8) · Le Patron inspecte r6(R) · J1(H) Sabotage->Bulldozer(R:r6) [Sabotage], J3(I) Sabotage->Abatteuse(E:r4) [Sabotage] | **-2 a.** / 0 dém. → `47 a.` |
| `B` | J1(H): Forêt(E:r4.p1), J2(O): Forêt(O:r2.p2), J3(I): Lisière(G11#1), J4(E): Lisière(G11#1), J5(M): Forêt(O:r2.p2), J6(R): Forêt(O:r2.p2) | J1(H): Forêt(M:r5.p3), J2(O): Forêt(M:r5.p4), J3(I): Forêt(M:r5.p4), J4(E): Forêt(M:r5.p3), J5(M): Forêt(E:r4.p1), J6(R): Forêt(M:r5.p4) | J1(H): Forêt(M:r5.p3), J2(O): Forêt(M:r5.p4), J3(I): Forêt(M:r5.p4), J4(E): Forêt(M:r5.p3), J5(M): Forêt(E:r4.p1), J6(R): Forêt(M:r5.p4) | 3.1: Construction(G11#1) · Le Patron inspecte r6(R) | **-3 a.** / 0 dém. → `51 a.` |

#### Tour 5

- **État & Paravents par régime** *(après divergence d'historique aux tours précédents)* :
  - `A` (31a fin tour) — Paravents : J1(H): Abatteuse(O:r2.p4) dés=(1,0)->col. 1 ; J2(O): jeton=21 ; J3(I): Abatteuse(M:r5.p5) dés=(3,0)->col. 3 ; J4(E): Bulldozer(H:r1.p5) dés=(6,0)->col. 6 ; J5(M): Bulldozer(M:r5.p4) dés=(2,0)->col. 2 ; J6(R): Abatteuse(H:r1.p3) dés=(5,0)->col. 5
  - `C1-Public` (33a fin tour) — Paravents : J1(H): Bulldozer(H:r1.p4) dés=(1,0)->col. 1 ; J2(O): jeton=21 ; J3(I): Abatteuse(H:r1.p3) dés=(3,0)->col. 3 ; J4(E): Abatteuse(O:r2.p4) dés=(6,0)->col. 6 ; J5(M): Abatteuse(I:r3.p4) dés=(2,0)->col. 2 ; J6(R): jeton=24
  - `C2` (45a fin tour) — Paravents : J1(H): Abatteuse(E:r4.p2) dés=(1,0)->col. 1 ; J2(O): Bulldozer(O:r2.p2) dés=(6,5)->col. 0 ; J3(I): Abatteuse(M:r5.p2) dés=(3,0)->col. 3 ; J4(E): Bulldozer(I:r3.p3) dés=(6,0)->col. 6 ; J5(M): Abatteuse(R:r6.p2) dés=(2,0)->col. 2 ; J6(R): Abatteuse(O:r2.p2) dés=(5,0)->col. 5
  - `B` (49a fin tour) — Paravents : J1(H): Abatteuse(H:r1.p4) dés=(1,0)->col. 1 ; J2(O): Bulldozer(M:r5.p3) dés=(6,5)->col. 0 ; J3(I): Bulldozer(E:r4.p2) dés=(3,0)->col. 3 ; J4(E): Abatteuse(E:r4.p2) dés=(6,0)->col. 6 ; J5(M): Abatteuse(I:r3.p4) dés=(2,0)->col. 2 ; J6(R): Bulldozer(R:r6.p2) dés=(5,0)->col. 5

| Régime | Poses `2.1` | Poses `2.2` Réflexion | Poses `2.2` Définitif (⚡ réajustements) | Résolution `3.1–5.2` (Projets, Ouverture, Actions) | Coupe / Démont. / Reste |
|---|---|---|---|---|---|
| `A` | J1(H): Forêt(H:r1.p5), J2(O): Forêt(M:r5.p5), J3(I): Rêve(col. 5), J4(E): ('SABOTAGE_SAC', -1, -1), J5(M): Rêve(col. 5), J6(R): Forêt(M:r5.p5) | J1(H): ('SABOTAGE_SAC', -1, -1), J2(O): Forêt(H:r1.p5), J3(I): Forêt(E:r4.p4), J4(E): Forêt(M:r5.p5), J5(M): ('SABOTAGE_SAC', -1, -1), J6(R): Forêt(H:r1.p5) | J1(H): ('SABOTAGE_SAC', -1, -1), J2(O): Forêt(H:r1.p5), J3(I): Forêt(E:r4.p4), J4(E): Forêt(M:r5.p5), J5(M): ('SABOTAGE_SAC', -1, -1), J6(R): Forêt(H:r1.p5) | Le Patron inspecte r2(O) · J2(O) Sabotage->Abatteuse(O:r2) [Sabotage] | **-5 a.** / 0 dém. → `31 a.` |
| `C1-Public` | J1(H): Forêt(H:r1.p5), J2(O): Forêt(R:r6.p5), J3(I): ('SABOTAGE_SAC', -1, -1), J4(E): Forêt(E:r4.p3), J5(M): Forêt(R:r6.p5), J6(R): Forêt(R:r6.p5) | J1(H): ('SABOTAGE_SAC', -1, -1), J2(O): Forêt(E:r4.p4), J3(I): Rêve(col. 6), J4(E): Forêt(E:r4.p3), J5(M): Forêt(E:r4.p4), J6(R): Forêt(E:r4.p4) | J1(H): ('SABOTAGE_SAC', -1, -1), J2(O): Forêt(E:r4.p4), J3(I): Rêve(col. 6), J4(E): Forêt(E:r4.p3), J5(M): Forêt(E:r4.p4), J6(R): Forêt(E:r4.p4) | Le Patron inspecte r4(E) · J6(R) Sabotage->Bulldozer(H:r1) [Sabotage], J2(O) Sabotage->Abatteuse(O:r2) [Sabotage] | **-5 a.** / 0 dém. → `33 a.` |
| `C2` | J1(H): Forêt(E:r4.p3), J2(O): Forêt(O:r2.p2), J3(I): ('SABOTAGE_SAC', -1, -1), J4(E): Rêve(col. 5), J5(M): Lisière(G2#9), J6(R): Forêt(R:r6.p2) | J1(H): Forêt(R:r6.p2), J2(O): Lisière(G2#9), J3(I): Rêve(col. 5), J4(E): Forêt(E:r4.p3), J5(M): Forêt(O:r2.p2), J6(R): Forêt(R:r6.p2) | J1(H): Forêt(R:r6.p2), J2(O): Lisière(G2#9), J3(I): Rêve(col. 5), J4(E): Forêt(E:r4.p3), J5(M): Forêt(O:r2.p2), J6(R): Forêt(R:r6.p2) | 3.1: Construction(G2#9) · Le Patron inspecte r6(R) | **-2 a.** / 0 dém. → `45 a.` |
| `B` | J1(H): Forêt(H:r1.p5), J2(O): Forêt(H:r1.p5), J3(I): Forêt(I:r3.p5), J4(E): Lisière(G8#7), J5(M): Lisière(G8#7), J6(R): Forêt(H:r1.p5) | J1(H): Forêt(E:r4.p1), J2(O): Forêt(I:r3.p5), J3(I): Forêt(I:r3.p5), J4(E): Forêt(R:r6.p2), J5(M): Forêt(R:r6.p2), J6(R): Forêt(R:r6.p2) | J1(H): Forêt(E:r4.p1), J2(O): Forêt(I:r3.p5), J3(I): Forêt(I:r3.p5), J4(E): Forêt(R:r6.p2), J5(M): Forêt(R:r6.p2), J6(R): Forêt(R:r6.p2) | 3.1: Construction(G8#7) · Le Patron inspecte r6(R) | **-3 a.** / 0 dém. → `49 a.` |

#### Tour 6

- **État & Paravents par régime** *(après divergence d'historique aux tours précédents)* :
  - `A` (27a fin tour) — Paravents : J1(H): Bulldozer(I:r3.p2) dés=(6,0)->col. 6 ; J2(O): Bulldozer(R:r6.p4) dés=(3,1)->col. 0 ; J3(I): Bulldozer(O:r2.p2) dés=(6,0)->col. 6 ; J4(E): Bulldozer(H:r1.p5) dés=(6,0)->col. 6 ; J5(M): Abatteuse(R:r6.p2) dés=(6,0)->col. 6 ; J6(R): Bulldozer(M:r5.p4) dés=(2,0)->col. 2
  - `C1-Public` (31a fin tour) — Paravents : J1(H): Bulldozer(M:r5.p4) dés=(6,0)->col. 6 ; J2(O): Bulldozer(I:r3.p2) dés=(3,1)->col. 0 ; J3(I): Abatteuse(H:r1.p3) dés=(6,0)->col. 6 ; J4(E): Bulldozer(R:r6.p4) dés=(6,0)->col. 6 ; J5(M): Abatteuse(E:r4.p3) dés=(6,0)->col. 6 ; J6(R): Bulldozer(O:r2.p2) dés=(2,0)->col. 2
  - `C2` (39a fin tour) — Paravents : J1(H): jeton=21 ; J2(O): Abatteuse(E:r4.p3) dés=(3,1)->col. 0 ; J3(I): Bulldozer(R:r6.p2) dés=(6,0)->col. 6 ; J4(E): Abatteuse(O:r2.p2) dés=(6,0)->col. 6 ; J5(M): jeton=24 ; J6(R): Bulldozer(O:r2.p2) dés=(2,0)->col. 2 [Altérée]
  - `B` (46a fin tour) — Paravents : J1(H): Bulldozer(O:r2.p2) dés=(6,0)->col. 6 ; J2(O): Bulldozer(H:r1.p4) dés=(3,1)->col. 0 ; J3(I): Bulldozer(I:r3.p3) dés=(6,0)->col. 6 ; J4(E): Abatteuse(H:r1.p5) dés=(6,0)->col. 6 ; J5(M): Abatteuse(O:r2.p2) dés=(6,0)->col. 6 ; J6(R): Bulldozer(E:r4.p3) dés=(2,0)->col. 2

| Régime | Poses `2.1` | Poses `2.2` Réflexion | Poses `2.2` Définitif (⚡ réajustements) | Résolution `3.1–5.2` (Projets, Ouverture, Actions) | Coupe / Démont. / Reste |
|---|---|---|---|---|---|
| `A` | J1(H): ('SABOTAGE_SAC', -1, -1), J2(O): Forêt(O:r2.p4), J3(I): Forêt(I:r3.p2), J4(E): ('SABOTAGE_SAC', -1, -1), J5(M): Rêve(col. 5), J6(R): Rêve(col. 5) | J1(H): Forêt(E:r4.p3), J2(O): Forêt(H:r1.p5), J3(I): Forêt(H:r1.p5), J4(E): Forêt(E:r4.p3), J5(M): ('SABOTAGE_SAC', -1, -1), J6(R): Forêt(H:r1.p5) | J1(H): Forêt(E:r4.p3), J2(O): Forêt(H:r1.p5), J3(I): Forêt(H:r1.p5), J4(E): Forêt(E:r4.p3), J5(M): ('SABOTAGE_SAC', -1, -1), J6(R): Forêt(H:r1.p5) | Le Patron inspecte r2(O) | **-7 a.** / 0 dém. → `27 a.` |
| `C1-Public` | J1(H): Forêt(E:r4.p3), J2(O): Forêt(R:r6.p5), J3(I): Forêt(I:r3.p2), J4(E): Forêt(E:r4.p3), J5(M): Forêt(R:r6.p5), J6(R): Forêt(R:r6.p5) | J1(H): Forêt(M:r5.p2), J2(O): Lisière(R7#6), J3(I): Forêt(H:r1.p3), J4(E): Forêt(I:r3.p2), J5(M): Lisière(R7#6), J6(R): Forêt(O:r2.p3) | J1(H): Forêt(M:r5.p2), J2(O): Lisière(R7#6), J3(I): Forêt(H:r1.p3), J4(E): Forêt(I:r3.p2), J5(M): Lisière(R7#6), J6(R): Forêt(O:r2.p3) | 3.1: Construction(R7#6) · Le Patron inspecte r4(E) | **-4 a.** / 0 dém. → `31 a.` |
| `C2` | J1(H): Forêt(M:r5.p5), J2(O): Forêt(O:r2.p4), J3(I): ('SABOTAGE_SAC', -1, -1), J4(E): Rêve(col. 5), J5(M): Forêt(M:r5.p5), J6(R): Forêt(M:r5.p5) | J1(H): ('SABOTAGE_SAC', -1, -1), J2(O): Forêt(R:r6.p2), J3(I): Rêve(col. 5), J4(E): Forêt(R:r6.p2), J5(M): Forêt(E:r4.p4), J6(R): Forêt(E:r4.p4) | J1(H): ('SABOTAGE_SAC', -1, -1), J2(O): Forêt(R:r6.p2), J3(I): Rêve(col. 5), J4(E): Forêt(R:r6.p2), J5(M): Forêt(E:r4.p4), J6(R): Forêt(E:r4.p4) | Le Patron inspecte r6(R) · J5(M) Sabotage->Bulldozer(R:r6) [Sabotage], J1(H) Sabotage->Bulldozer(H:r1) [Sabotage] | **-6 a.** / 0 dém. → `39 a.` |
| `B` | J1(H): Forêt(O:r2.p1), J2(O): Forêt(O:r2.p1), J3(I): Forêt(I:r3.p2), J4(E): Forêt(E:r4.p4), J5(M): Lisière(G1#8), J6(R): Lisière(G1#8) | J1(H): Lisière(G9#10), J2(O): Forêt(I:r3.p2), J3(I): Forêt(E:r4.p4), J4(E): Forêt(E:r4.p4), J5(M): Lisière(G9#10), J6(R): Forêt(O:r2.p4) | J1(H): Lisière(G9#10), J2(O): Forêt(I:r3.p2), J3(I): Forêt(E:r4.p4), J4(E): Forêt(E:r4.p4), J5(M): Lisière(G9#10), J6(R): Forêt(O:r2.p4) | 3.1: Construction(G1#8), Construction(G9#10) · Le Patron inspecte r6(R) | **-5 a.** / 0 dém. → `46 a.` |

#### Tour 7

- **État & Paravents par régime** *(après divergence d'historique aux tours précédents)* :
  - `A` (23a fin tour) — Paravents : J1(H): Abatteuse(O:r2.p4) dés=(4,0)->col. 4 ; J2(O): Abatteuse(R:r6.p4) dés=(6,3)->col. 0 ; J3(I): Bulldozer(R:r6.p4) dés=(1,0)->col. 1 ; J4(E): jeton=20 ; J5(M): Bulldozer(I:r3.p2) dés=(5,0)->col. 5 ; J6(R): Abatteuse(H:r1.p1) dés=(2,0)->col. 2
  - `C1-Public` (31a fin tour) — Paravents : J1(H): Bulldozer(I:r3.p2) dés=(4,0)->col. 4 ; J2(O): Abatteuse(M:r5.p4) dés=(6,3)->col. 0 ; J3(I): Abatteuse(O:r2.p3) dés=(1,0)->col. 1 ; J4(E): Abatteuse(H:r1.p4) dés=(6,0)->col. 6 ; J5(M): Bulldozer(H:r1.p4) dés=(5,0)->col. 5 ; J6(R): Bulldozer(O:r2.p3) dés=(2,0)->col. 2
  - `C2` (37a fin tour) — Paravents : J1(H): Abatteuse(O:r2.p4) dés=(4,0)->col. 4 ; J2(O): Abatteuse(M:r5.p4) dés=(6,3)->col. 0 ; J3(I): Bulldozer(R:r6.p2) dés=(1,0)->col. 1 ; J4(E): Bulldozer(H:r1.p3) dés=(6,0)->col. 6 [Altérée] ; J5(M): Abatteuse(I:r3.p4) dés=(5,0)->col. 5 ; J6(R): Bulldozer(I:r3.p3) dés=(2,0)->col. 2
  - `B` (46a fin tour) — Paravents : J1(H): Abatteuse(O:r2.p2) dés=(4,0)->col. 4 ; J2(O): Bulldozer(M:r5.p3) dés=(6,3)->col. 0 ; J3(I): Bulldozer(O:r2.p2) dés=(1,0)->col. 1 ; J4(E): Abatteuse(H:r1.p5) dés=(6,0)->col. 6 ; J5(M): Abatteuse(M:r5.p4) dés=(5,0)->col. 5 ; J6(R): Abatteuse(E:r4.p3) dés=(2,0)->col. 2

| Régime | Poses `2.1` | Poses `2.2` Réflexion | Poses `2.2` Définitif (⚡ réajustements) | Résolution `3.1–5.2` (Projets, Ouverture, Actions) | Coupe / Démont. / Reste |
|---|---|---|---|---|---|
| `A` | J1(H): ('SABOTAGE_SAC', -1, -1), J2(O): Rêve(col. 4), J3(I): Rêve(col. 6), J4(E): ('SABOTAGE_SAC', -1, -1), J5(M): Forêt(M:r5.p2), J6(R): Forêt(R:r6.p5) | J1(H): Forêt(H:r1.p5), J2(O): Forêt(H:r1.p5), J3(I): Forêt(M:r5.p2), J4(E): Rêve(col. 6), J5(M): ('SABOTAGE_SAC', -1, -1), J6(R): Forêt(M:r5.p2) | J1(H): Forêt(H:r1.p5), J2(O): Forêt(H:r1.p5), J3(I): Forêt(M:r5.p2), J4(E): Rêve(col. 6), J5(M): ('SABOTAGE_SAC', -1, -1), J6(R): Forêt(M:r5.p2) | Engagement standard | **-8 a.** / 0 dém. → `23 a.` |
| `C1-Public` | J1(H): Forêt(E:r4.p3), J2(O): Forêt(R:r6.p5), J3(I): Rêve(col. 4), J4(E): Forêt(E:r4.p3), J5(M): Forêt(R:r6.p5), J6(R): Forêt(R:r6.p5) | J1(H): Forêt(H:r1.p5), J2(O): Forêt(E:r4.p1), J3(I): Forêt(H:r1.p5), J4(E): Rêve(col. 4), J5(M): Forêt(E:r4.p1), J6(R): Forêt(H:r1.p5) | J1(H): Forêt(H:r1.p5), J2(O): Forêt(E:r4.p1), J3(I): Forêt(H:r1.p5), J4(E): Rêve(col. 4), J5(M): Forêt(E:r4.p1), J6(R): Forêt(H:r1.p5) | Le Patron inspecte r4(E) | **-7 a.** / 0 dém. → `31 a.` |
| `C2` | J1(H): Forêt(O:r2.p5), J2(O): Forêt(O:r2.p5), J3(I): Rêve(col. 4), J4(E): Rêve(col. 4), J5(M): Rêve(col. 6), J6(R): Rêve(col. 6) | J1(H): Forêt(H:r1.p5), J2(O): Forêt(E:r4.p3), J3(I): Forêt(E:r4.p5), J4(E): Forêt(E:r4.p5), J5(M): Forêt(I:r3.p3), J6(R): Forêt(H:r1.p1) | J1(H): Forêt(H:r1.p5), J2(O): Forêt(E:r4.p3), J3(I): Forêt(E:r4.p5), J4(E): Forêt(E:r4.p5), J5(M): Forêt(I:r3.p3), J6(R): Forêt(H:r1.p1) | Engagement standard | **-4 a.** / 0 dém. → `37 a.` |
| `B` | J1(H): Forêt(O:r2.p2), J2(O): Forêt(O:r2.p2), J3(I): Rêve(col. 6), J4(E): Rêve(col. 5), J5(M): Rêve(col. 6), J6(R): Rêve(col. 5) | J1(H): Forêt(M:r5.p3), J2(O): Forêt(E:r4.p4), J3(I): Forêt(E:r4.p4), J4(E): Forêt(M:r5.p3), J5(M): Forêt(M:r5.p3), J6(R): Forêt(E:r4.p4) | J1(H): Forêt(M:r5.p3), J2(O): Forêt(E:r4.p4), J3(I): Forêt(E:r4.p4), J4(E): Forêt(M:r5.p3), J5(M): Forêt(M:r5.p3), J6(R): Forêt(E:r4.p4) | Le Patron inspecte r6(R) | **-0 a.** / 0 dém. → `46 a.` |
