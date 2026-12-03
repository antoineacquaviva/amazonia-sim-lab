# Dossier des parties-témoins jumelles — Coordination & Paravents (`v7.4` · `etude_coordination_paravent_v7_4`)

Ce dossier rejoue **pas à pas, du Tour 1 à la clôture**, les tirages-témoins sélectionnés automatiquement sur la campagne intégrale des **197 cercles** (`3` à `6` joueurs), à maîtrise tactique `B2` strictement constante et sur graines aléatoires strictement identiques à l'ouverture de la partie :
- **`A` (Aveugle complet)** : aucun joueur ne voit les paravents (pas même le sien) avant la révélation ; seule la déconfliction publique sur le plateau est active.
- **`C1-Public` (Autosuffisance + déconfliction publique)** : chacun voit uniquement son propre paravent et évite les collisions publiques sur le plateau, sans émettre ni déduire aucun signal privé sur les paravents voisins.
- **`C2` (Coordination muette Réflexion / Définitif — Jeu réel `v7.4`)** : chacun voit son paravent et coordonne ses poses via l'ordre d'urgence et les réajustements silencieux entre *Réflexion* et *Définitif*.
- **`B` (Plafond à paravents ouverts)** : toute la table voit d'emblée tous les paravents dès le début de l'Étape 2.

- **Traces interactives (`human_trace_1.0`)** : `docs/traces/traces_etude_coordination_paravent_v7_4.jsonl` (`1242` décisions ouvrables dans `docs/human_logger.html`)

## Repères globaux de la campagne de référence

- **Poids total des paravents (`B - A`)** : **+14.24 pts**
- **Part absorbée en autosuffisance (`C1-Public - A`)** : **+10.76 pts**
- **Valeur pure de la coordination muette (`C2 - C1-Public`)** : **+0.55 pts**
- **Gain global de coordination (`C2 - C1-Silo`)** : **+10.83 pts**
- **Friction résiduelle du silence (`B - C2`)** : **+2.93 pts**

---

## Cas 1 — Réussite emblématique de la coordination muette

> C2 rejoint le plafond ouvert B et distance nettement C1-Public grâce à un relais croisé déclenché après l'étape de Réflexion.

- **Identifiant du tirage** : `etude_coordination_paravent_v7_4__twin01_N6-HOMREI_r2083` | **Cercle** : `N6-HOMREI` (6 joueurs : J1:H — J2:O — J3:M — J4:R — J5:E — J6:I · dotation initiale `66` arbres) | **Graine** : `seed=20261204, rep=2083`

### Bilan final comparé sur ce même tirage

| Régime | Arbres sauvés | Taux de survie | Écart vs `A` | Fin de partie | Tour de clôture |
|---|---:|---:|---:|---|---:|
| **`A`** | `38 / 66` | **57.58 %** | +0.00 pts | Tour 8 atteint | `T8` |
| **`C1-Public`** | `46 / 66` | **69.70 %** | +12.12 pts | Tour 8 atteint | `T8` |
| **`C2`** | `57 / 66` | **86.36 %** | +28.78 pts | Tour 8 atteint | `T8` |
| **`B`** | `59 / 66` | **89.39 %** | +31.81 pts | Tour 8 atteint | `T8` |

### Chronique pas à pas (Tour par Tour sous `A`, `C1-Public`, `C2`, `B`)

#### Tour 1 — 🎯 TOUR CHARNIÈRE DE DIVERGENCE

- **Plateau commun début `T1`** : 66 arbres (r1(H): 11a [Ab@p3 Bu@p2] · r2(O): 11a [Ab@p3 Bu@p2] · r3(M): 11a [Ab@p3 Bu@p2] · r4(R): 11a [Ab@p3 Bu@p2] · r5(E): 11a [Ab@p3 Bu@p2] · r6(I): 11a [Ab@p3 Bu@p2]) | Campement=3 Sab.
- **Paravents tirés (communs aux régimes)** : J1(H): Bulldozer(E:r5.p2) dés=(4,5)->rang 4 ; J2(O): Bulldozer(M:r3.p2) dés=(2,5)->rang 5 ; J3(M): Abatteuse(R:r4.p3) dés=(1,1)->rang 1 ; J4(R): Abatteuse(E:r5.p3) dés=(5,1)->rang 1 ; J5(E): Bulldozer(O:r2.p2) dés=(1,6)->rang 1 ; J6(I): Bulldozer(H:r1.p2) dés=(5,2)->rang 2

| Régime | Poses `2.1` | Poses `2.2` Réflexion | Poses `2.2` Définitif (⚡ réajustements) | Résolution `3.1–5.2` (Projets, Ouverture, Actions) | Coupe / Démont. / Reste |
|---|---|---|---|---|---|
| `A` | J1(H): Lisière(R5#0), J2(O): Lisière(R5#0), J3(M): Lisière(G1#4), J4(R): Lisière(R8#7), J5(E): Lisière(R8#7), J6(I): Lisière(R10#8) | J1(H): Lisière(R6#11), J2(O): Lisière(R6#11), J3(M): Lisière(G10#6), J4(R): Lisière(G10#6), J5(E): Lisière(R10#8), J6(I): Lisière(G1#4) | J1(H): Lisière(R6#11), J2(O): Lisière(R6#11), J3(M): Lisière(G10#6), J4(R): Lisière(G10#6), J5(E): Lisière(R10#8), J6(I): Lisière(G1#4) | 3.1: Construction(R5#0), Construction(G1#4), Construction(G10#6), Construction(R8#7), Construction(R10#8), Construction(R6#11) | **-9 a.** / 0 dém. → `57 a.` |
| `C1-Public` | J1(H): Lisière(R5#0), J2(O): Lisière(R5#0), J3(M): Lisière(G1#4), J4(R): Lisière(R8#7), J5(E): Lisière(R8#7), J6(I): Lisière(R10#8) | J1(H): Lisière(R6#11), J2(O): Forêt(M:r3.p1), J3(M): Lisière(G10#6), J4(R): Lisière(G10#6), J5(E): Lisière(R10#8), J6(I): Lisière(G1#4) | J1(H): Lisière(R6#11), J2(O): Forêt(M:r3.p1), J3(M): Lisière(G10#6), J4(R): Lisière(G10#6), J5(E): Lisière(R10#8), J6(I): Lisière(G1#4) | 3.1: Construction(R5#0), Construction(G1#4), Construction(G10#6), Construction(R8#7), Construction(R10#8) | **-8 a.** / 0 dém. → `58 a.` |
| `C2` | J1(H): Lisière(R6#11), J2(O): Lisière(R5#0), J3(M): Lisière(G1#4), J4(R): Lisière(R8#7), J5(E): Lisière(R8#7), J6(I): Lisière(R6#11) | J1(H): Lisière(R10#8), J2(O): Forêt(M:r3.p1), J3(M): Lisière(G10#6), J4(R): Lisière(R10#8), J5(E): Lisière(R5#0), J6(I): Lisière(G1#4) | J1(H): Lisière(R10#8), J2(O): Lisière(G2#5), J3(M): Lisière(G2#5), J4(R): Lisière(R10#8), J5(E): Lisière(R5#0), J6(I): Lisière(G1#4) **(⚡ J2(O): Forêt(M:r3.p1) -> Lisière(G2#5); J3(M): Lisière(G10#6) -> Lisière(G2#5))** | 3.1: Construction(R5#0), Construction(G1#4), Construction(G2#5), Construction(R8#7), Construction(R10#8), Construction(R6#11) | **-9 a.** / 0 dém. → `57 a.` |
| `B` | J1(H): Lisière(R5#0), J2(O): Lisière(R5#0), J3(M): Forêt(M:r3.p1), J4(R): Lisière(R8#7), J5(E): Lisière(R8#7), J6(I): Lisière(R10#8) | J1(H): Forêt(H:r1.p1), J2(O): Lisière(R6#11), J3(M): Lisière(G10#6), J4(R): Lisière(R10#8), J5(E): Lisière(G10#6), J6(I): Lisière(R6#11) | J1(H): Forêt(H:r1.p1), J2(O): Lisière(R6#11), J3(M): Lisière(G10#6), J4(R): Lisière(R10#8), J5(E): Lisière(G10#6), J6(I): Lisière(R6#11) | 3.1: Construction(R5#0), Construction(G10#6), Construction(R8#7), Construction(R10#8), Construction(R6#11) | **-7 a.** / 0 dém. → `59 a.` |

#### Tour 2

- **État & Paravents par régime** *(après divergence d'historique aux tours précédents)* :
  - `A` (47a fin tour) — Paravents : J1(H): Sabotage (3,5) ; J2(O): Bulldozer(R:r4.p2) dés=(1,2)->rang 1 ; J3(M): Abatteuse(E:r5.p3) dés=(3,5)->rang 3 ; J4(R): Abatteuse(M:r3.p3) dés=(4,2)->rang 2 ; J5(E): Bulldozer(O:r2.p2) dés=(5,5)->rang 5 ; J6(I): Bulldozer(I:r6.p3) dés=(4,5)->rang 4
  - `C1-Public` (51a fin tour) — Paravents : J1(H): Abatteuse(E:r5.p3) dés=(3,5)->rang 3 ; J2(O): Bulldozer(R:r4.p2) dés=(1,2)->rang 1 ; J3(M): Bulldozer(I:r6.p3) dés=(3,5)->rang 3 ; J4(R): Abatteuse(M:r3.p3) dés=(4,2)->rang 2 ; J5(E): Bulldozer(O:r2.p2) dés=(5,5)->rang 5 ; J6(I): Sabotage (4,5)
  - `C2` (54a fin tour) — Paravents : J1(H): Sabotage (3,5) ; J2(O): Bulldozer(R:r4.p2) dés=(1,2)->rang 1 ; J3(M): Abatteuse(E:r5.p3) dés=(3,5)->rang 3 ; J4(R): Abatteuse(M:r3.p3) dés=(4,2)->rang 2 ; J5(E): Bulldozer(O:r2.p2) dés=(5,5)->rang 5 ; J6(I): Bulldozer(I:r6.p3) dés=(4,5)->rang 4
  - `B` (58a fin tour) — Paravents : J1(H): Bulldozer(I:r6.p3) dés=(3,5)->rang 3 ; J2(O): Bulldozer(R:r4.p2) dés=(1,2)->rang 1 ; J3(M): Sabotage (3,5) ; J4(R): Abatteuse(M:r3.p3) dés=(4,2)->rang 2 ; J5(E): Bulldozer(O:r2.p2) dés=(5,5)->rang 5 ; J6(I): Abatteuse(E:r5.p3) dés=(4,5)->rang 4

| Régime | Poses `2.1` | Poses `2.2` Réflexion | Poses `2.2` Définitif (⚡ réajustements) | Résolution `3.1–5.2` (Projets, Ouverture, Actions) | Coupe / Démont. / Reste |
|---|---|---|---|---|---|
| `A` | J1(H): Lisière(M4#10), J2(O): Lisière(G4#2), J3(M): Lisière(G4#2), J4(R): Lisière(G2#5), J5(E): Lisière(M5#9), J6(I): Lisière(M4#10) | J1(H): Lisière(G2#5), J2(O): Lisière(G11#1), J3(M): Lisière(M5#9), J4(R): Lisière(G3#3), J5(E): Lisière(G3#3), J6(I): Lisière(G11#1) | J1(H): Lisière(G2#5), J2(O): Lisière(G11#1), J3(M): Lisière(M5#9), J4(R): Lisière(G3#3), J5(E): Lisière(G3#3), J6(I): Lisière(G11#1) | 3.1: Construction(G11#1), Construction(G4#2), Construction(G3#3), Construction(G2#5), Construction(M5#9), Construction(M4#10) · Ouverture sac : Abatteuse(O:r2) dés=(3,1)->rang 3 · J1(H) Sabotage->Abatteuse(O:r2) [Sabotage], J2(O) Effet->Abatteuse(H:r1) | **-10 a.** / 0 dém. → `47 a.` |
| `C1-Public` | J1(H): Lisière(M4#10), J2(O): Lisière(G3#3), J3(M): Lisière(G2#5), J4(R): Lisière(G2#5), J5(E): Rêve(case 5), J6(I): Lisière(M5#9) | J1(H): Lisière(G3#3), J2(O): Lisière(G11#1), J3(M): Lisière(M4#10), J4(R): Lisière(G4#2), J5(E): Lisière(G4#2), J6(I): Lisière(G11#1) | J1(H): Lisière(G3#3), J2(O): Lisière(G11#1), J3(M): Lisière(M4#10), J4(R): Lisière(G4#2), J5(E): Lisière(G4#2), J6(I): Lisière(G11#1) | 3.1: Construction(G11#1), Construction(G4#2), Construction(G3#3), Construction(G2#5), Construction(M4#10) · Ouverture sac : Abatteuse(O:r2) dés=(3,1)->rang 3 · J6(I) Sabotage->Abatteuse(E:r5) [Sabotage], J2(O) Effet->Abatteuse(H:r1), J4(R) Effet->Abatteuse(O:r2) | **-7 a.** / 0 dém. → `51 a.` |
| `C2` | J1(H): Lisière(M4#10), J2(O): Lisière(G4#2), J3(M): Rêve(case 3), J4(R): Lisière(G10#6), J5(E): Rêve(case 5), J6(I): Rêve(case 4) | J1(H): Lisière(G11#1), J2(O): Lisière(G10#6), J3(M): Lisière(M4#10), J4(R): Lisière(G4#2), J5(E): Lisière(G11#1), J6(I): Lisière(M5#9) | J1(H): Lisière(G11#1), J2(O): Lisière(G10#6), J3(M): Lisière(M4#10), J4(R): Lisière(G4#2), J5(E): Lisière(G11#1), J6(I): Rêve(case 4) **(⚡ J6(I): Lisière(M5#9) -> Rêve(case 4))** | 3.1: Construction(G11#1), Construction(G4#2), Construction(G10#6), Construction(M4#10) · Ouverture sac : Abatteuse(O:r2) dés=(3,1)->rang 3 · J1(H) Sabotage->Abatteuse(O:r2) [Sabotage], J2(O) Effet->Abatteuse(H:r1), J4(R) Effet->Bulldozer(O:r2) | **-3 a.** / 0 dém. → `54 a.` |
| `B` | J1(H): Lisière(M4#10), J2(O): Lisière(G4#2), J3(M): Rêve(case 4), J4(R): Rêve(case 3), J5(E): Lisière(M5#9), J6(I): Rêve(case 5) | J1(H): Lisière(G4#2), J2(O): Lisière(G1#4), J3(M): Lisière(M4#10), J4(R): Lisière(G3#3), J5(E): Lisière(M5#9), J6(I): Lisière(G1#4) | J1(H): Lisière(G4#2), J2(O): Lisière(G1#4), J3(M): Lisière(M4#10), J4(R): Rêve(case 3), J5(E): Lisière(M5#9), J6(I): Lisière(G1#4) **(⚡ J4(R): Lisière(G3#3) -> Rêve(case 3))** | 3.1: Construction(G4#2), Construction(G1#4), Construction(M5#9), Construction(M4#10) · Ouverture sac : Abatteuse(O:r2) dés=(3,1)->rang 3 · J3(M) Sabotage->Abatteuse(O:r2) [Sabotage], J4(R) Effet->Abatteuse(M:r3) | **-1 a.** / 0 dém. → `58 a.` |

#### Tour 3

- **État & Paravents par régime** *(après divergence d'historique aux tours précédents)* :
  - `A` (46a fin tour) — Paravents : J1(H): Bulldozer(M:r3.p2) dés=(2,2)->rang 2 ; J2(O): Bulldozer(I:r6.p2) dés=(1,4)->rang 4 ; J3(M): Bulldozer(E:r5.p2) dés=(5,4)->rang 4 ; J4(R): Abatteuse(O:r2.p3) dés=(2,3)->rang 2 ; J5(E): Abatteuse(E:r5.p4) dés=(3,2)->rang 2 ; J6(I): Abatteuse(M:r3.p3) dés=(2,2)->rang 2
  - `C1-Public` (50a fin tour) — Paravents : J1(H): Bulldozer(M:r3.p2) dés=(2,2)->rang 2 ; J2(O): Bulldozer(I:r6.p4) dés=(1,4)->rang 4 ; J3(M): Abatteuse(O:r2.p4) dés=(5,4)->rang 4 ; J4(R): Bulldozer(E:r5.p2) dés=(2,3)->rang 2 ; J5(E): Abatteuse(E:r5.p4) dés=(3,2)->rang 2 ; J6(I): Abatteuse(M:r3.p3) dés=(2,2)->rang 2
  - `C2` (54a fin tour) — Paravents : J1(H): Abatteuse(M:r3.p3) dés=(2,2)->rang 2 ; J2(O): Bulldozer(I:r6.p3) dés=(1,4)->rang 4 ; J3(M): Abatteuse(E:r5.p3) dés=(5,4)->rang 4 [Altérée] ; J4(R): Bulldozer(E:r5.p2) dés=(2,3)->rang 2 ; J5(E): Abatteuse(O:r2.p2) dés=(3,2)->rang 2 ; J6(I): Bulldozer(M:r3.p2) dés=(2,2)->rang 2
  - `B` (58a fin tour) — Paravents : J1(H): Bulldozer(M:r3.p2) dés=(2,2)->rang 2 ; J2(O): Bulldozer(I:r6.p3) dés=(1,4)->rang 4 ; J3(M): Abatteuse(M:r3.p3) dés=(5,4)->rang 4 ; J4(R): Abatteuse(E:r5.p3) dés=(2,3)->rang 2 [Altérée] ; J5(E): Bulldozer(E:r5.p2) dés=(3,2)->rang 2 ; J6(I): Abatteuse(O:r2.p2) dés=(2,2)->rang 2

| Régime | Poses `2.1` | Poses `2.2` Réflexion | Poses `2.2` Définitif (⚡ réajustements) | Résolution `3.1–5.2` (Projets, Ouverture, Actions) | Coupe / Démont. / Reste |
|---|---|---|---|---|---|
| `A` | J1(H): Dépôt, J2(O): Forêt(O:r2.p2), J3(M): Forêt(M:r3.p3), J4(R): Forêt(R:r4.p2), J5(E): Forêt(E:r5.p4), J6(I): Dépôt | J1(H): Forêt(I:r6.p1), J2(O): Forêt(H:r1.p4), J3(M): Forêt(H:r1.p4), J4(R): Forêt(R:r4.p2), J5(E): Forêt(O:r2.p2), J6(I): Forêt(M:r3.p3) | J1(H): Rêve(case 3), J2(O): Forêt(H:r1.p4), J3(M): Rêve(case 3), J4(R): Rêve(case 3), J5(E): Forêt(O:r2.p2), J6(I): Forêt(M:r3.p3) **(⚡ J1(H): Forêt(I:r6.p1) -> Rêve(case 3); J3(M): Forêt(H:r1.p4) -> Rêve(case 3); J4(R): Forêt(R:r4.p2) -> Rêve(case 3))** | 3.1: Campement(Sabotage semé au sac) · Le Patron Cas B (ouverture) : inspection générale de tous les rayons · J4(R) Effet->Abatteuse(E:r5) | **-1 a.** / 2 dém. → `46 a.` |
| `C1-Public` | J1(H): Forêt(M:r3.p1), J2(O): Dépôt, J3(M): Dépôt, J4(R): Forêt(R:r4.p2), J5(E): Lisière(M5#9), J6(I): Lisière(M5#9) | J1(H): Rêve(case 3), J2(O): Forêt(H:r1.p4), J3(M): Forêt(H:r1.p4), J4(R): Forêt(E:r5.p1), J5(E): Forêt(E:r5.p3), J6(I): Forêt(E:r5.p3) | J1(H): Rêve(case 5), J2(O): Lisière(R6#11), J3(M): Rêve(case 3), J4(R): Forêt(E:r5.p1), J5(E): Lisière(R6#11), J6(I): Forêt(H:r1.p4) **(⚡ J1(H): Rêve(case 3) -> Rêve(case 5); J2(O): Forêt(H:r1.p4) -> Lisière(R6#11); J3(M): Forêt(H:r1.p4) -> Rêve(case 3); J5(E): Forêt(E:r5.p3) -> Lisière(R6#11); J6(I): Forêt(E:r5.p3) -> Forêt(H:r1.p4))** | 3.1: Construction(M5#9), Construction(R6#11), Campement(Sabotage semé au sac) · Le Patron Cas B (ouverture) : inspection générale de tous les rayons · J4(R) Effet->Abatteuse(O:r2) | **-1 a.** / 2 dém. → `50 a.` |
| `C2` | J1(H): Forêt(I:r6.p4), J2(O): Rêve(case 4), J3(M): Rêve(case 4), J4(R): Dépôt, J5(E): Lisière(M5#9), J6(I): Dépôt | J1(H): Lisière(M5#9), J2(O): Lisière(R10#8), J3(M): Lisière(R10#8), J4(R): Forêt(E:r5.p1), J5(E): Forêt(O:r2.p1), J6(I): Forêt(I:r6.p4) | J1(H): Lisière(M5#9), J2(O): Lisière(R10#8), J3(M): Lisière(R10#8), J4(R): Forêt(E:r5.p1), J5(E): Forêt(O:r2.p1), J6(I): Forêt(I:r6.p4) | 3.1: Rappel Repousse(R10#8), Construction(M5#9), Campement(Sabotage semé au sac) · Le Patron Cas B (ouverture) : inspection générale de tous les rayons · J4(R) Effet->Abatteuse(E:r5) | **-0 a.** / 0 dém. → `54 a.` |
| `B` | J1(H): Forêt(M:r3.p1), J2(O): Forêt(O:r2.p1), J3(M): Rêve(case 4), J4(R): Lisière(G2#5), J5(E): Forêt(E:r5.p1), J6(I): Rêve(case 4) | J1(H): Lisière(G3#3), J2(O): Lisière(G3#3), J3(M): Forêt(I:r6.p4), J4(R): Forêt(E:r5.p4), J5(E): Lisière(G11#1), J6(I): Lisière(G2#5) | J1(H): Lisière(G3#3), J2(O): Lisière(G3#3), J3(M): Forêt(I:r6.p4), J4(R): Forêt(E:r5.p4), J5(E): Rêve(case 4), J6(I): Lisière(G2#5) **(⚡ J5(E): Lisière(G11#1) -> Rêve(case 4))** | 3.1: Construction(G3#3), Construction(G2#5) · Le Patron Cas B (ouverture) : inspection générale de tous les rayons · J4(R) Effet->Abatteuse(I:r6), J6(I) Effet->Abatteuse(M:r3) | **-0 a.** / 0 dém. → `58 a.` |

#### Tour 4

- **État & Paravents par régime** *(après divergence d'historique aux tours précédents)* :
  - `A` (40a fin tour) — Paravents : J1(H): Bulldozer(R:r4.p2) dés=(2,3)->rang 2 ; J2(O): Abatteuse(R:r4.p3) dés=(2,2)->rang 2 ; J3(M): Bulldozer(I:r6.p2) dés=(6,3)->rang 3 ; J4(R): Le Patron (5,1) ; J5(E): Abatteuse(O:r2.p3) dés=(3,5)->rang 3 ; J6(I): Bulldozer(M:r3.p2) dés=(6,3)->rang 3
  - `C1-Public` (47a fin tour) — Paravents : J1(H): Bulldozer(R:r4.p2) dés=(2,3)->rang 2 ; J2(O): Abatteuse(R:r4.p3) dés=(2,2)->rang 2 [Altérée] ; J3(M): Bulldozer(M:r3.p2) dés=(6,3)->rang 3 ; J4(R): Bulldozer(I:r6.p4) dés=(5,1)->rang 1 [Altérée] ; J5(E): Abatteuse(O:r2.p4) dés=(3,5)->rang 3 [Altérée] ; J6(I): Le Patron (6,3)
  - `C2` (54a fin tour) — Paravents : J1(H): Bulldozer(M:r3.p2) dés=(2,3)->rang 2 ; J2(O): Abatteuse(E:r5.p2) dés=(2,2)->rang 2 ; J3(M): Abatteuse(O:r2.p2) dés=(6,3)->rang 3 ; J4(R): Bulldozer(I:r6.p3) dés=(5,1)->rang 1 ; J5(E): Le Patron (3,5) ; J6(I): Bulldozer(R:r4.p2) dés=(6,3)->rang 3
  - `B` (58a fin tour) — Paravents : J1(H): Bulldozer(R:r4.p2) dés=(2,3)->rang 2 ; J2(O): Abatteuse(E:r5.p2) dés=(2,2)->rang 2 ; J3(M): Bulldozer(M:r3.p2) dés=(6,3)->rang 3 ; J4(R): Abatteuse(O:r2.p2) dés=(5,1)->rang 1 ; J5(E): Bulldozer(I:r6.p3) dés=(3,5)->rang 3 ; J6(I): Le Patron (6,3)

| Régime | Poses `2.1` | Poses `2.2` Réflexion | Poses `2.2` Définitif (⚡ réajustements) | Résolution `3.1–5.2` (Projets, Ouverture, Actions) | Coupe / Démont. / Reste |
|---|---|---|---|---|---|
| `A` | J1(H): Lisière(M4#10), J2(O): Dépôt, J3(M): Dépôt, J4(R): Forêt(R:r4.p2), J5(E): Lisière(M5#9), J6(I): Lisière(M4#10) | J1(H): Forêt(H:r1.p2), J2(O): Forêt(R:r4.p2), J3(M): Forêt(I:r6.p1), J4(R): Forêt(I:r6.p1), J5(E): Forêt(H:r1.p2), J6(I): Lisière(M5#9) | J1(H): Rêve(case 1), J2(O): Forêt(R:r4.p2), J3(M): Rêve(case 1), J4(R): Forêt(I:r6.p1), J5(E): Forêt(H:r1.p2), J6(I): Lisière(M5#9) **(⚡ J1(H): Forêt(H:r1.p2) -> Rêve(case 1); J3(M): Forêt(I:r6.p1) -> Rêve(case 1))** | 3.1: Construction(M5#9), Construction(M4#10), Campement(Sabotage semé au sac) · Le Patron Cas A sur J4(R) : 0 machine(s) extraite(s) ; Ouverture sac : Bulldozer(H:r1) dés=(3,1)->rang 3 · J4(R) Effet->Bulldozer(R:r4), J4(R) Effet->Abatteuse(R:r4) | **-6 a.** / 0 dém. → `40 a.` |
| `C1-Public` | J1(H): Forêt(R:r4.p1), J2(O): Dépôt, J3(M): Dépôt, J4(R): Rêve(case 1), J5(E): Lisière(M5#9), J6(I): Lisière(M5#9) | J1(H): Rêve(case 5), J2(O): Lisière(M4#10), J3(M): Forêt(R:r4.p1), J4(R): Lisière(M4#10), J5(E): Rêve(case 4), J6(I): Forêt(I:r6.p3) | J1(H): Rêve(case 5), J2(O): Lisière(M4#10), J3(M): Rêve(case 1), J4(R): Lisière(M4#10), J5(E): Rêve(case 4), J6(I): Forêt(I:r6.p3) **(⚡ J3(M): Forêt(R:r4.p1) -> Rêve(case 1))** | 3.1: Construction(M5#9), Construction(M4#10), Campement(Sabotage semé au sac) · Le Patron Cas A sur J6(I) : 1 machine(s) extraite(s) ; Ouverture sac : Bulldozer(H:r1) dés=(3,1)->rang 3 · J4(R) Effet->Bulldozer(I:r6) | **-3 a.** / 2 dém. → `47 a.` |
| `C2` | J1(H): Forêt(E:r5.p4), J2(O): Dépôt, J3(M): Rêve(case 3), J4(R): Dépôt, J5(E): Forêt(E:r5.p1), J6(I): Rêve(case 3) | J1(H): Rêve(case 5), J2(O): Rêve(case 6), J3(M): Forêt(E:r5.p4), J4(R): Forêt(I:r6.p3), J5(E): Forêt(I:r6.p4), J6(I): Forêt(I:r6.p3) | J1(H): Rêve(case 5), J2(O): Rêve(case 6), J3(M): Forêt(E:r5.p4), J4(R): Forêt(I:r6.p3), J5(E): Forêt(I:r6.p4), J6(I): Forêt(I:r6.p3) | 3.1: Campement(Sabotage semé au sac) · Le Patron Cas A sur J5(E) : 1 machine(s) extraite(s) ; Ouverture sac : Bulldozer(H:r1) dés=(3,1)->rang 3 · J4(R) Effet->Abatteuse(H:r1), J6(I) Effet->Abatteuse(R:r4) | **-0 a.** / 0 dém. → `54 a.` |
| `B` | J1(H): Forêt(R:r4.p1), J2(O): Rêve(case 3), J3(M): Rêve(case 3), J4(R): Rêve(case 1), J5(E): Forêt(E:r5.p4), J6(I): Forêt(I:r6.p4) | J1(H): Forêt(E:r5.p1), J2(O): Lisière(G11#1), J3(M): Dépôt, J4(R): Rêve(case 6), J5(E): Dépôt, J6(I): Lisière(G11#1) | J1(H): Forêt(E:r5.p1), J2(O): Lisière(G11#1), J3(M): Dépôt, J4(R): Rêve(case 6), J5(E): Dépôt, J6(I): Lisière(G11#1) | 3.1: Construction(G11#1), Campement(Sabotage semé au sac) · Le Patron Cas A sur J6(I) : 1 machine(s) extraite(s) ; Ouverture sac : Bulldozer(O:r2) dés=(3,1)->rang 3 · J4(R) Effet->Bulldozer(E:r5), J6(I) Effet->Bulldozer(E:r5) | **-0 a.** / 0 dém. → `58 a.` |

#### Tour 5

- **État & Paravents par régime** *(après divergence d'historique aux tours précédents)* :
  - `A` (38a fin tour) — Paravents : J1(H): Abatteuse(H:r1.p3) dés=(1,1)->rang 1 ; J2(O): Sabotage (6,2) ; J3(M): Bulldozer(H:r1.p3) dés=(2,2)->rang 2 ; J4(R): Abatteuse(I:r6.p2) dés=(1,6)->rang 1 ; J5(E): Abatteuse(E:r5.p4) dés=(1,3)->rang 1 ; J6(I): Le Patron (6,6)
  - `C1-Public` (46a fin tour) — Paravents : J1(H): Abatteuse(H:r1.p3) dés=(1,1)->rang 1 ; J2(O): Sabotage (6,2) ; J3(M): Le Patron (2,2) ; J4(R): Abatteuse(I:r6.p4) dés=(1,6)->rang 1 ; J5(E): Abatteuse(E:r5.p4) dés=(1,3)->rang 1 [Altérée] ; J6(I): Bulldozer(H:r1.p3) dés=(6,6)->rang 6
  - `C2` (53a fin tour) — Paravents : J1(H): Abatteuse(I:r6.p3) dés=(1,1)->rang 1 ; J2(O): Sabotage (6,2) ; J3(M): Abatteuse(E:r5.p2) dés=(2,2)->rang 2 ; J4(R): Bulldozer(H:r1.p2) dés=(1,6)->rang 1 ; J5(E): Le Patron (1,3) ; J6(I): Abatteuse(H:r1.p3) dés=(6,6)->rang 6
  - `B` (58a fin tour) — Paravents : J1(H): Abatteuse(H:r1.p3) dés=(1,1)->rang 1 ; J2(O): Sabotage (6,2) ; J3(M): Abatteuse(I:r6.p4) dés=(2,2)->rang 2 ; J4(R): Abatteuse(E:r5.p2) dés=(1,6)->rang 1 ; J5(E): Bulldozer(H:r1.p2) dés=(1,3)->rang 1 ; J6(I): Le Patron (6,6)

| Régime | Poses `2.1` | Poses `2.2` Réflexion | Poses `2.2` Définitif (⚡ réajustements) | Résolution `3.1–5.2` (Projets, Ouverture, Actions) | Coupe / Démont. / Reste |
|---|---|---|---|---|---|
| `A` | J1(H): Forêt(H:r1.p4), J2(O): Dépôt, J3(M): Dépôt, J4(R): Forêt(R:r4.p4), J5(E): Lisière(R10#8), J6(I): Forêt(I:r6.p4) | J1(H): Forêt(I:r6.p1), J2(O): Forêt(R:r4.p4), J3(M): Lisière(R10#8), J4(R): Forêt(H:r1.p3), J5(E): Forêt(H:r1.p3), J6(I): Forêt(I:r6.p1) | J1(H): Forêt(I:r6.p1), J2(O): Forêt(R:r4.p4), J3(M): Lisière(R10#8), J4(R): Forêt(H:r1.p3), J5(E): Forêt(H:r1.p3), J6(I): Forêt(I:r6.p1) | 3.1: Rappel Repousse(R10#8), Campement(Sabotage semé au sac) · Le Patron Cas A sur J6(I) : 1 machine(s) extraite(s) ; Ouverture sac : Sabotage (sans effet) · J2(O) Sabotage->Bulldozer(H:r1) [Sabotage], J2(O) Effet->Abatteuse(O:r2), J6(I) Effet->Abatteuse(O:r2) | **-2 a.** / 2 dém. → `38 a.` |
| `C1-Public` | J1(H): Rêve(case 1), J2(O): Dépôt, J3(M): Dépôt, J4(R): Rêve(case 3), J5(E): Lisière(M5#9), J6(I): Rêve(case 6) | J1(H): Rêve(case 4), J2(O): Lisière(M4#10), J3(M): Lisière(M5#9), J4(R): Rêve(case 1), J5(E): Lisière(G1#4), J6(I): Lisière(M4#10) | J1(H): Rêve(case 4), J2(O): Lisière(M4#10), J3(M): Lisière(M5#9), J4(R): Rêve(case 1), J5(E): Rêve(case 1), J6(I): Lisière(M4#10) **(⚡ J5(E): Lisière(G1#4) -> Rêve(case 1))** | 3.1: Construction(M5#9), Construction(M4#10), Campement(Sabotage semé au sac) · Le Patron Cas A sur J3(M) : 2 machine(s) extraite(s) ; Ouverture sac : Sabotage (sans effet) · J2(O) Sabotage->Bulldozer(M:r3) [Sabotage], J2(O) Effet->Abatteuse(O:r2), J4(R) Effet->Bulldozer(M:r3) | **-1 a.** / 0 dém. → `46 a.` |
| `C2` | J1(H): Dépôt, J2(O): Rêve(case 2), J3(M): Rêve(case 2), J4(R): Dépôt, J5(E): Forêt(E:r5.p2), J6(I): Forêt(I:r6.p4) | J1(H): Forêt(E:r5.p4), J2(O): Rêve(case 3), J3(M): Rêve(case 4), J4(R): Forêt(H:r1.p2), J5(E): Forêt(E:r5.p2), J6(I): Forêt(H:r1.p4) | J1(H): Forêt(E:r5.p4), J2(O): Forêt(H:r1.p4), J3(M): Rêve(case 4), J4(R): Forêt(H:r1.p2), J5(E): Forêt(E:r5.p2), J6(I): Forêt(H:r1.p4) **(⚡ J2(O): Rêve(case 3) -> Forêt(H:r1.p4))** | 3.1: Campement(Sabotage semé au sac) · Le Patron Cas A sur J5(E) : 1 machine(s) extraite(s) ; Ouverture sac : Sabotage (sans effet) · J2(O) Sabotage->Abatteuse(H:r1) [Sabotage], J2(O) Effet->Abatteuse(H:r1), J4(R) Effet->Abatteuse(H:r1), J6(I) Effet->Bulldozer(E:r5) | **-1 a.** / 0 dém. → `53 a.` |
| `B` | J1(H): Rêve(case 1), J2(O): Dépôt, J3(M): Rêve(case 1), J4(R): Dépôt, J5(E): Rêve(case 1), J6(I): Rêve(case 2) | J1(H): Rêve(case 3), J2(O): Forêt(I:r6.p4), J3(M): Rêve(case 5), J4(R): Forêt(I:r6.p4), J5(E): Forêt(E:r5.p4), J6(I): Forêt(I:r6.p4) | J1(H): Forêt(O:r2.p3), J2(O): Forêt(I:r6.p4), J3(M): Forêt(O:r2.p3), J4(R): Forêt(I:r6.p4), J5(E): Forêt(E:r5.p4), J6(I): Forêt(I:r6.p4) **(⚡ J1(H): Rêve(case 3) -> Forêt(O:r2.p3); J3(M): Rêve(case 5) -> Forêt(O:r2.p3))** | 3.1: Campement(Sabotage semé au sac) · Le Patron Cas A sur J6(I) : 1 machine(s) extraite(s) ; Ouverture sac : Sabotage (sans effet) · J2(O) Sabotage->Abatteuse(H:r1) [Sabotage], J2(O) Effet->Abatteuse(O:r2), J4(R) Effet->Bulldozer(M:r3), J4(R) Effet->Abatteuse(M:r3), J6(I) Effet->Bulldozer(R:r4) | **-0 a.** / 0 dém. → `58 a.` |

#### Tour 6

- **État & Paravents par régime** *(après divergence d'historique aux tours précédents)* :
  - `A` (35a fin tour) — Paravents : J1(H): Sabotage (6,6) ; J2(O): Sabotage (2,4) ; J3(M): Sabotage (1,2) ; J4(R): Bulldozer(R:r4.p2) dés=(6,4)->rang 4 ; J5(E): Abatteuse(E:r5.p4) dés=(6,4)->rang 4 ; J6(I): Abatteuse(H:r1.p3) dés=(3,1)->rang 1
  - `C1-Public` (46a fin tour) — Paravents : J1(H): Abatteuse(H:r1.p3) dés=(6,6)->rang 6 ; J2(O): Abatteuse(M:r3.p3) dés=(2,4)->rang 2 ; J3(M): Bulldozer(R:r4.p2) dés=(1,2)->rang 1 ; J4(R): Sabotage (6,4) ; J5(E): Abatteuse(E:r5.p3) dés=(6,4)->rang 4 ; J6(I): Sabotage (3,1)
  - `C2` (53a fin tour) — Paravents : J1(H): Abatteuse(H:r1.p2) dés=(6,6)->rang 6 [Altérée] ; J2(O): Bulldozer(I:r6.p3) dés=(2,4)->rang 4 ; J3(M): Abatteuse(E:r5.p2) dés=(1,2)->rang 1 [Altérée] ; J4(R): Sabotage (6,4) ; J5(E): Bulldozer(R:r4.p2) dés=(6,4)->rang 4 ; J6(I): Sabotage (3,1)
  - `B` (58a fin tour) — Paravents : J1(H): Bulldozer(I:r6.p3) dés=(6,6)->rang 6 ; J2(O): Sabotage (2,4) ; J3(M): Abatteuse(H:r1.p2) dés=(1,2)->rang 1 ; J4(R): Abatteuse(E:r5.p2) dés=(6,4)->rang 4 [Altérée] ; J5(E): Sabotage (6,4) ; J6(I): Bulldozer(R:r4.p2) dés=(3,1)->rang 1 [Altérée]

| Régime | Poses `2.1` | Poses `2.2` Réflexion | Poses `2.2` Définitif (⚡ réajustements) | Résolution `3.1–5.2` (Projets, Ouverture, Actions) | Coupe / Démont. / Reste |
|---|---|---|---|---|---|
| `A` | J1(H): Lisière(M4#10), J2(O): Lisière(G3#3), J3(M): Lisière(G3#3), J4(R): Forêt(R:r4.p3), J5(E): Lisière(M5#9), J6(I): Lisière(M4#10) | J1(H): Forêt(H:r1.p2), J2(O): Forêt(H:r1.p2), J3(M): Forêt(H:r1.p3), J4(R): Lisière(M5#9), J5(E): Forêt(E:r5.p5), J6(I): Forêt(H:r1.p3) | J1(H): Rêve(case 4), J2(O): Forêt(E:r5.p5), J3(M): Forêt(H:r1.p3), J4(R): Lisière(M5#9), J5(E): Forêt(E:r5.p5), J6(I): Forêt(H:r1.p3) **(⚡ J1(H): Forêt(H:r1.p2) -> Rêve(case 4); J2(O): Forêt(H:r1.p2) -> Forêt(E:r5.p5))** | 3.1: Rappel Repousse(G3#3), Construction(M5#9), Construction(M4#10) · Ouverture sac : Abatteuse(I:r6) dés=(2,6)->rang 6 · J3(M) Sabotage->Abatteuse(O:r2) [Sabotage], J2(O) Effet->Abatteuse(H:r1), J1(H) Sabotage->Bulldozer(I:r6) [Sabotage], J2(O) Sabotage->Abatteuse(H:r1) [Sabotage], J4(R) Effet->Abatteuse(R:r4), J6(I) Effet->Abatteuse(M:r3) | **-3 a.** / 0 dém. → `35 a.` |
| `C1-Public` | J1(H): Forêt(H:r1.p5), J2(O): Rêve(case 2), J3(M): Rêve(case 1), J4(R): Rêve(case 1), J5(E): Forêt(E:r5.p5), J6(I): Rêve(case 2) | J1(H): Forêt(H:r1.p5), J2(O): Forêt(M:r3.p1), J3(M): Forêt(M:r3.p1), J4(R): Rêve(case 3), J5(E): Rêve(case 4), J6(I): Forêt(E:r5.p5) | J1(H): Forêt(H:r1.p5), J2(O): Forêt(M:r3.p1), J3(M): Forêt(M:r3.p1), J4(R): Rêve(case 1), J5(E): Rêve(case 4), J6(I): Forêt(E:r5.p5) **(⚡ J4(R): Rêve(case 3) -> Rêve(case 1))** | Ouverture sac : Abatteuse(I:r6) dés=(2,6)->rang 6 · J4(R) Sabotage->Abatteuse(M:r3) [Sabotage], J2(O) Effet->Bulldozer(O:r2), J6(I) Sabotage->Abatteuse(I:r6) [Sabotage], J4(R) Effet->Bulldozer(H:r1), J6(I) Effet->Abatteuse(O:r2) | **-0 a.** / 0 dém. → `46 a.` |
| `C2` | J1(H): Forêt(H:r1.p3), J2(O): Rêve(case 4), J3(M): Rêve(case 3), J4(R): Lisière(R8#7), J5(E): Rêve(case 4), J6(I): Forêt(I:r6.p4) | J1(H): Lisière(G1#4), J2(O): Forêt(O:r2.p1), J3(M): Forêt(E:r5.p2), J4(R): Forêt(E:r5.p4), J5(E): Lisière(G1#4), J6(I): Lisière(R8#7) | J1(H): Lisière(G1#4), J2(O): Forêt(O:r2.p1), J3(M): Forêt(E:r5.p2), J4(R): Forêt(E:r5.p4), J5(E): Lisière(G1#4), J6(I): Lisière(R8#7) | 3.1: Rappel Repousse(G1#4), Rappel Repousse(R8#7) · Ouverture sac : Abatteuse(I:r6) dés=(2,6)->rang 6 · J4(R) Sabotage->Abatteuse(E:r5) [Sabotage], J2(O) Effet->Bulldozer(H:r1), J6(I) Sabotage->Abatteuse(E:r5) [Sabotage], J4(R) Effet->Bulldozer(E:r5), J6(I) Effet->Abatteuse(I:r6) | **-0 a.** / 0 dém. → `53 a.` |
| `B` | J1(H): Rêve(case 6), J2(O): Dépôt, J3(M): Dépôt, J4(R): Rêve(case 4), J5(E): Forêt(E:r5.p4), J6(I): Rêve(case 1) | J1(H): Forêt(I:r6.p3), J2(O): Forêt(H:r1.p1), J3(M): Forêt(O:r2.p1), J4(R): Rêve(case 2), J5(E): Forêt(I:r6.p4), J6(I): Forêt(H:r1.p1) | J1(H): Forêt(I:r6.p3), J2(O): Forêt(H:r1.p1), J3(M): Forêt(O:r2.p1), J4(R): Rêve(case 2), J5(E): Forêt(I:r6.p4), J6(I): Forêt(H:r1.p1) | 3.1: Campement(Sabotage semé au sac) · Ouverture sac : Abatteuse(I:r6) dés=(2,6)->rang 6 · J5(E) Sabotage->Abatteuse(I:r6) [Sabotage], J2(O) Effet->Abatteuse(O:r2), J2(O) Sabotage->Abatteuse(H:r1) [Sabotage], J5(E) Effet->Abatteuse(E:r5), J4(R) Effet->Abatteuse(I:r6), J6(I) Effet->Bulldozer(R:r4) | **-0 a.** / 0 dém. → `58 a.` |

#### Tour 7

- **État & Paravents par régime** *(après divergence d'historique aux tours précédents)* :
  - `A` (35a fin tour) — Paravents : J1(H): Sabotage (1,2) ; J2(O): Sabotage (3,5) ; J3(M): Bulldozer(H:r1.p3) dés=(3,4)->rang 3 ; J4(R): Abatteuse(O:r2.p4) dés=(3,6)->rang 3 [Altérée] ; J5(E): Abatteuse(I:r6.p2) dés=(5,1)->rang 1 ; J6(I): Abatteuse(R:r4.p3) dés=(2,2)->rang 2 [Altérée]
  - `C1-Public` (46a fin tour) — Paravents : J1(H): Bulldozer(I:r6.p3) dés=(1,2)->rang 1 [Altérée] ; J2(O): Sabotage (3,5) ; J3(M): Sabotage (3,4) ; J4(R): Abatteuse(O:r2.p3) dés=(3,6)->rang 3 [Altérée] ; J5(E): Abatteuse(I:r6.p4) dés=(5,1)->rang 1 ; J6(I): Bulldozer(H:r1.p4) dés=(2,2)->rang 2 [Altérée]
  - `C2` (53a fin tour) — Paravents : J1(H): Bulldozer(I:r6.p3) dés=(1,2)->rang 1 ; J2(O): Sabotage (3,5) ; J3(M): Abatteuse(I:r6.p3) dés=(3,4)->rang 3 [Altérée] ; J4(R): Bulldozer(H:r1.p2) dés=(3,6)->rang 3 ; J5(E): Sabotage (5,1) ; J6(I): Abatteuse(O:r2.p2) dés=(2,2)->rang 2 [Altérée]
  - `B` (58a fin tour) — Paravents : J1(H): Bulldozer(I:r6.p3) dés=(1,2)->rang 1 ; J2(O): Sabotage (3,5) ; J3(M): Abatteuse(O:r2.p2) dés=(3,4)->rang 3 [Altérée] ; J4(R): Abatteuse(I:r6.p4) dés=(3,6)->rang 3 [Altérée] ; J5(E): Bulldozer(H:r1.p2) dés=(5,1)->rang 1 ; J6(I): Sabotage (2,2)

| Régime | Poses `2.1` | Poses `2.2` Réflexion | Poses `2.2` Définitif (⚡ réajustements) | Résolution `3.1–5.2` (Projets, Ouverture, Actions) | Coupe / Démont. / Reste |
|---|---|---|---|---|---|
| `A` | J1(H): Forêt(E:r5.p5), J2(O): Lisière(G11#1), J3(M): Lisière(G2#5), J4(R): Lisière(G2#5), J5(E): Forêt(E:r5.p1), J6(I): Forêt(I:r6.p1) | J1(H): Forêt(H:r1.p5), J2(O): Forêt(M:r3.p3), J3(M): Forêt(M:r3.p3), J4(R): Forêt(H:r1.p3), J5(E): Lisière(G11#1), J6(I): Forêt(R:r4.p2) | J1(H): Forêt(H:r1.p5), J2(O): Rêve(case 2), J3(M): Rêve(case 2), J4(R): Forêt(H:r1.p3), J5(E): Lisière(G11#1), J6(I): Forêt(R:r4.p2) **(⚡ J2(O): Forêt(M:r3.p3) -> Rêve(case 2); J3(M): Forêt(M:r3.p3) -> Rêve(case 2))** | 3.1: Rappel Repousse(G11#1), Construction(G2#5) · Ouverture sac : Sabotage (sans effet) · J1(H) Sabotage->Bulldozer(I:r6) [Sabotage], J2(O) Sabotage->Abatteuse(O:r2) [Sabotage], J4(R) Effet->Bulldozer(I:r6), J6(I) Effet->Bulldozer(M:r3) | **-0 a.** / 0 dém. → `35 a.` |
| `C1-Public` | J1(H): Rêve(case 1), J2(O): Rêve(case 2), J3(M): Rêve(case 4), J4(R): Rêve(case 3), J5(E): Forêt(E:r5.p5), J6(I): Rêve(case 2) | J1(H): Forêt(M:r3.p1), J2(O): Forêt(H:r1.p5), J3(M): Lisière(G10#6), J4(R): Lisière(G10#6), J5(E): Rêve(case 1), J6(I): Forêt(M:r3.p1) | J1(H): Forêt(M:r3.p1), J2(O): Forêt(H:r1.p5), J3(M): Lisière(G10#6), J4(R): Lisière(G10#6), J5(E): Forêt(R:r4.p1), J6(I): Forêt(M:r3.p1) **(⚡ J5(E): Rêve(case 1) -> Forêt(R:r4.p1))** | 3.1: Rappel Repousse(G10#6) · Ouverture sac : Sabotage (sans effet) · J3(M) Sabotage->Abatteuse(O:r2) [Sabotage], J2(O) Effet->Bulldozer(O:r2), J2(O) Sabotage->Bulldozer(H:r1) [Sabotage], J6(I) Effet->Abatteuse(H:r1) | **-0 a.** / 0 dém. → `46 a.` |
| `C2` | J1(H): Forêt(I:r6.p4), J2(O): Rêve(case 4), J3(M): Lisière(G2#5), J4(R): Forêt(R:r4.p1), J5(E): Forêt(E:r5.p4), J6(I): Rêve(case 6) | J1(H): Forêt(O:r2.p1), J2(O): Forêt(R:r4.p1), J3(M): Forêt(H:r1.p2), J4(R): Forêt(O:r2.p1), J5(E): Lisière(G2#5), J6(I): Forêt(O:r2.p1) | J1(H): Forêt(H:r1.p2), J2(O): Forêt(R:r4.p1), J3(M): Forêt(H:r1.p2), J4(R): Forêt(O:r2.p1), J5(E): Lisière(G2#5), J6(I): Forêt(O:r2.p1) **(⚡ J1(H): Forêt(O:r2.p1) -> Forêt(H:r1.p2))** | 3.1: Rappel Repousse(G2#5) · Ouverture sac : Sabotage (sans effet) · J5(E) Sabotage->Abatteuse(I:r6) [Sabotage], J2(O) Effet->Abatteuse(H:r1), J2(O) Sabotage->Bulldozer(H:r1) [Sabotage], J4(R) Effet->Abatteuse(I:r6), J6(I) Effet->Abatteuse(O:r2) | **-0 a.** / 0 dém. → `53 a.` |
| `B` | J1(H): Rêve(case 1), J2(O): Rêve(case 5), J3(M): Rêve(case 3), J4(R): Rêve(case 3), J5(E): Forêt(E:r5.p4), J6(I): Rêve(case 1) | J1(H): Forêt(I:r6.p4), J2(O): Forêt(H:r1.p2), J3(M): Forêt(H:r1.p2), J4(R): Lisière(G10#6), J5(E): Rêve(case 2), J6(I): Lisière(G10#6) | J1(H): Forêt(I:r6.p4), J2(O): Forêt(H:r1.p2), J3(M): Forêt(H:r1.p2), J4(R): Lisière(G10#6), J5(E): Rêve(case 2), J6(I): Lisière(G10#6) | 3.1: Rappel Repousse(G10#6) · Ouverture sac : Sabotage (sans effet) · J6(I) Sabotage->Abatteuse(I:r6) [Sabotage], J2(O) Effet->Bulldozer(O:r2), J2(O) Sabotage->Abatteuse(O:r2) [Sabotage], J5(E) Effet->Bulldozer(O:r2), J6(I) Effet->Abatteuse(I:r6) | **-0 a.** / 0 dém. → `58 a.` |

#### Tour 8

- **État & Paravents par régime** *(après divergence d'historique aux tours précédents)* :
  - `A` (34a fin tour) — Paravents : J1(H): Bulldozer(O:r2.p2) dés=(5,3)->rang 3 ; J2(O): Sabotage (1,4) ; J3(M): Bulldozer(H:r1.p3) dés=(3,3)->rang 3 ; J4(R): Abatteuse(R:r4.p2) dés=(4,5)->rang 4 ; J5(E): Bulldozer(E:r5.p2) dés=(5,6)->rang 5 ; J6(I): Bulldozer(R:r4.p2) dés=(2,1)->rang 1 [Altérée]
  - `C1-Public` (45a fin tour) — Paravents : J1(H): Bulldozer(R:r4.p2) dés=(5,3)->rang 3 ; J2(O): Sabotage (1,4) ; J3(M): Bulldozer(O:r2.p2) dés=(3,3)->rang 3 ; J4(R): Abatteuse(R:r4.p2) dés=(4,5)->rang 4 ; J5(E): Bulldozer(E:r5.p2) dés=(5,6)->rang 5 ; J6(I): Bulldozer(H:r1.p3) dés=(2,1)->rang 1
  - `C2` (53a fin tour) — Paravents : J1(H): Bulldozer(R:r4.p2) dés=(5,3)->rang 3 ; J2(O): Sabotage (1,4) ; J3(M): Bulldozer(E:r5.p4) dés=(3,3)->rang 3 [Altérée] ; J4(R): Bulldozer(H:r1.p2) dés=(4,5)->rang 4 ; J5(E): Bulldozer(O:r2.p2) dés=(5,6)->rang 5 ; J6(I): Abatteuse(R:r4.p3) dés=(2,1)->rang 1 [Altérée]
  - `B` (58a fin tour) — Paravents : J1(H): Bulldozer(R:r4.p1) dés=(5,3)->rang 3 [Altérée] ; J2(O): Sabotage (1,4) ; J3(M): Abatteuse(R:r4.p3) dés=(3,3)->rang 3 [Altérée] ; J4(R): Bulldozer(E:r5.p2) dés=(4,5)->rang 4 [Altérée] ; J5(E): Bulldozer(H:r1.p2) dés=(5,6)->rang 5 [Altérée] ; J6(I): Bulldozer(O:r2.p2) dés=(2,1)->rang 1 [Altérée]

| Régime | Poses `2.1` | Poses `2.2` Réflexion | Poses `2.2` Définitif (⚡ réajustements) | Résolution `3.1–5.2` (Projets, Ouverture, Actions) | Coupe / Démont. / Reste |
|---|---|---|---|---|---|
| `A` | J1(H): Forêt(I:r6.p5), J2(O): Forêt(O:r2.p2), J3(M): Forêt(M:r3.p3), J4(R): Forêt(R:r4.p1), J5(E): Forêt(E:r5.p5), J6(I): Forêt(I:r6.p5) | J1(H): Forêt(H:r1.p3), J2(O): Forêt(M:r3.p3), J3(M): Forêt(O:r2.p2), J4(R): Forêt(R:r4.p2), J5(E): Forêt(I:r6.p5), J6(I): Forêt(H:r1.p5) | J1(H): Rêve(case 1), J2(O): Forêt(M:r3.p3), J3(M): Forêt(O:r2.p2), J4(R): Rêve(case 1), J5(E): Forêt(I:r6.p5), J6(I): Forêt(H:r1.p5) **(⚡ J1(H): Forêt(H:r1.p3) -> Rêve(case 1); J4(R): Forêt(R:r4.p2) -> Rêve(case 1))** | Ouverture sac : Sabotage (sans effet) · J2(O) Sabotage->Bulldozer(O:r2) [Sabotage], J4(R) Effet->Bulldozer(E:r5), J4(R) Effet->Abatteuse(E:r5), J6(I) Effet->Abatteuse(R:r4) | **-2 a.** / 0 dém. → `34 a.` |
| `C1-Public` | J1(H): Rêve(case 3), J2(O): Rêve(case 2), J3(M): Rêve(case 3), J4(R): Forêt(R:r4.p2), J5(E): Rêve(case 5), J6(I): Rêve(case 1) | J1(H): Forêt(H:r1.p3), J2(O): Forêt(O:r2.p2), J3(M): Forêt(M:r3.p3), J4(R): Forêt(R:r4.p2), J5(E): Forêt(H:r1.p5), J6(I): Forêt(E:r5.p5) | J1(H): Rêve(case 3), J2(O): Rêve(case 1), J3(M): Forêt(M:r3.p3), J4(R): Forêt(R:r4.p2), J5(E): Forêt(H:r1.p5), J6(I): Forêt(E:r5.p5) **(⚡ J1(H): Forêt(H:r1.p3) -> Rêve(case 3); J2(O): Forêt(O:r2.p2) -> Rêve(case 1))** | Ouverture sac : Sabotage (sans effet) · J2(O) Sabotage->Bulldozer(H:r1) [Sabotage], J6(I) Effet->Bulldozer(I:r6) | **-1 a.** / 0 dém. → `45 a.` |
| `C2` | J1(H): Rêve(case 3), J2(O): Rêve(case 3), J3(M): Rêve(case 3), J4(R): Rêve(case 4), J5(E): Forêt(E:r5.p4), J6(I): Forêt(I:r6.p4) | J1(H): Forêt(H:r1.p2), J2(O): Lisière(G3#3), J3(M): Forêt(H:r1.p2), J4(R): Forêt(I:r6.p2), J5(E): Forêt(O:r2.p1), J6(I): Lisière(G3#3) | J1(H): Forêt(H:r1.p2), J2(O): Lisière(G3#3), J3(M): Forêt(H:r1.p2), J4(R): Forêt(I:r6.p2), J5(E): Forêt(O:r2.p1), J6(I): Lisière(G3#3) | 3.1: Construction(G3#3) · Ouverture sac : Sabotage (sans effet) · J2(O) Sabotage->Abatteuse(M:r3) [Sabotage], J2(O) Effet->Bulldozer(O:r2), J4(R) Effet->Abatteuse(R:r4), J6(I) Effet->Bulldozer(E:r5) | **-0 a.** / 0 dém. → `53 a.` |
| `B` | J1(H): Rêve(case 3), J2(O): Forêt(O:r2.p2), J3(M): Rêve(case 3), J4(R): Rêve(case 4), J5(E): Forêt(E:r5.p4), J6(I): Rêve(case 1) | J1(H): Forêt(I:r6.p2), J2(O): Forêt(I:r6.p2), J3(M): Forêt(I:r6.p4), J4(R): Rêve(case 4), J5(E): Forêt(H:r1.p2), J6(I): Forêt(H:r1.p2) | J1(H): Forêt(I:r6.p2), J2(O): Forêt(I:r6.p2), J3(M): Forêt(I:r6.p4), J4(R): Forêt(I:r6.p3), J5(E): Forêt(H:r1.p2), J6(I): Forêt(H:r1.p2) **(⚡ J4(R): Rêve(case 4) -> Forêt(I:r6.p3))** | Ouverture sac : Sabotage (sans effet) · J2(O) Sabotage->Bulldozer(H:r1) [Sabotage], J2(O) Effet->Bulldozer(H:r1), J5(E) Effet->Abatteuse(R:r4), J6(I) Effet->Bulldozer(E:r5) | **-0 a.** / 0 dém. → `58 a.` |

---

## Cas 2 — Limite du silence (friction incompressible)

> B surpasse nettement C2 sur une urgence asymétrique ou multiple qui n'a pas pu circuler par les seuls signaux silencieux.

- **Identifiant du tirage** : `etude_coordination_paravent_v7_4__twin02_N4-EMIR_r1229` | **Cercle** : `N4-EMIR` (4 joueurs : J1:E — J2:M — J3:I — J4:R · dotation initiale `44` arbres) | **Graine** : `seed=20261204, rep=1229`

### Bilan final comparé sur ce même tirage

| Régime | Arbres sauvés | Taux de survie | Écart vs `A` | Fin de partie | Tour de clôture |
|---|---:|---:|---:|---|---:|
| **`A`** | `14 / 44` | **31.82 %** | +0.00 pts | Tour 8 atteint | `T8` |
| **`C1-Public`** | `14 / 44` | **31.82 %** | +0.00 pts | Tour 8 atteint | `T8` |
| **`C2`** | `20 / 44` | **45.45 %** | +13.63 pts | Tour 8 atteint | `T8` |
| **`B`** | `30 / 44` | **68.18 %** | +36.36 pts | Tour 8 atteint | `T8` |

### Chronique pas à pas (Tour par Tour sous `A`, `C1-Public`, `C2`, `B`)

#### Tour 1

- **Plateau commun début `T1`** : 44 arbres (r1(E): 11a [Ab@p3 Bu@p2] · r2(M): 11a [Ab@p3 Bu@p2] · r3(I): 11a [Ab@p3 Bu@p2] · r4(R): 11a [Ab@p3 Bu@p2]) | Campement=3 Sab.
- **Paravents tirés (communs aux régimes)** : J1(E): Bulldozer(I:r3.p2) dés=(1,4)->rang 1 ; J2(M): Abatteuse(E:r1.p3) dés=(5,4)->rang 4 ; J3(I): Bulldozer(E:r1.p2) dés=(3,5)->rang 3 ; J4(R): Abatteuse(R:r4.p3) dés=(1,4)->rang 1

| Régime | Poses `2.1` | Poses `2.2` Réflexion | Poses `2.2` Définitif (⚡ réajustements) | Résolution `3.1–5.2` (Projets, Ouverture, Actions) | Coupe / Démont. / Reste |
|---|---|---|---|---|---|
| `A` | J1(E): Lisière(R8#7), J2(M): Lisière(R7#0), J3(I): Lisière(M2#4), J4(R): Lisière(R8#7) | J1(E): Lisière(G13#2), J2(M): Lisière(M2#4), J3(I): Lisière(G13#2), J4(R): Lisière(R7#0) | J1(E): Lisière(G13#2), J2(M): Lisière(M2#4), J3(I): Lisière(G13#2), J4(R): Lisière(R7#0) | 3.1: Construction(R7#0), Construction(G13#2), Construction(M2#4), Construction(R8#7) | **-5 a.** / 3 dém. → `39 a.` |
| `C1-Public` | J1(E): Lisière(R8#7), J2(M): Lisière(R7#0), J3(I): Lisière(M2#4), J4(R): Lisière(R8#7) | J1(E): Lisière(G13#2), J2(M): Lisière(M2#4), J3(I): Lisière(G13#2), J4(R): Lisière(R7#0) | J1(E): Lisière(G13#2), J2(M): Lisière(M2#4), J3(I): Lisière(G13#2), J4(R): Lisière(R7#0) | 3.1: Construction(R7#0), Construction(G13#2), Construction(M2#4), Construction(R8#7) | **-5 a.** / 3 dém. → `39 a.` |
| `C2` | J1(E): Lisière(R8#7), J2(M): Lisière(R7#0), J3(I): Lisière(M2#4), J4(R): Lisière(R8#7) | J1(E): Lisière(M2#4), J2(M): Lisière(G13#2), J3(I): Lisière(R7#0), J4(R): Lisière(G13#2) | J1(E): Lisière(M2#4), J2(M): Lisière(G13#2), J3(I): Lisière(R7#0), J4(R): Lisière(G13#2) | 3.1: Construction(R7#0), Construction(G13#2), Construction(M2#4), Construction(R8#7) | **-5 a.** / 3 dém. → `39 a.` |
| `B` | J1(E): Lisière(R8#7), J2(M): Lisière(R7#0), J3(I): Lisière(M2#4), J4(R): Lisière(M2#4) | J1(E): Lisière(G13#2), J2(M): Lisière(G13#2), J3(I): Lisière(R8#7), J4(R): Lisière(R7#0) | J1(E): Lisière(G13#2), J2(M): Lisière(G13#2), J3(I): Lisière(R8#7), J4(R): Lisière(R7#0) | 3.1: Construction(R7#0), Construction(G13#2), Construction(M2#4), Construction(R8#7) | **-5 a.** / 3 dém. → `39 a.` |

#### Tour 2 — 🎯 TOUR CHARNIÈRE DE DIVERGENCE

- **Plateau commun début `T2`** : 39 arbres (r1(E): 9a [Ab@p3 Bu@p3(1R/0B)] · r2(M): 11a [Ab@p3 Bu@p2] · r3(I): 10a [Ab@p3 Bu@p2(1R/0B)] · r4(R): 9a [Ab@p3(1R/0B) Bu@p2]) | Campement=3 Sab. | Gardiens=[c13:G13]
- **Paravents tirés (communs aux régimes)** : J1(E): Bulldozer(I:r3.p2) dés=(4,1)->rang 1 ; J2(M): Abatteuse(M:r2.p3) dés=(1,3)->rang 1 ; J3(I): Abatteuse(I:r3.p3) dés=(3,5)->rang 3 ; J4(R): Abatteuse(R:r4.p3) dés=(2,1)->rang 1

| Régime | Poses `2.1` | Poses `2.2` Réflexion | Poses `2.2` Définitif (⚡ réajustements) | Résolution `3.1–5.2` (Projets, Ouverture, Actions) | Coupe / Démont. / Reste |
|---|---|---|---|---|---|
| `A` | J1(E): Lisière(R8#7), J2(M): Lisière(R7#0), J3(I): Lisière(M2#4), J4(R): Lisière(R8#7) | J1(E): Lisière(M2#4), J2(M): Lisière(R7#0), J3(I): Lisière(G10#6), J4(R): Lisière(G10#6) | J1(E): Lisière(M2#4), J2(M): Lisière(R7#0), J3(I): Lisière(G10#6), J4(R): Lisière(G10#6) | 3.1: Construction(R7#0), Construction(M2#4), Construction(G10#6), Construction(R8#7) | **-6 a.** / 2 dém. → `33 a.` |
| `C1-Public` | J1(E): Lisière(R8#7), J2(M): Lisière(R7#0), J3(I): Lisière(M2#4), J4(R): Lisière(R8#7) | J1(E): Lisière(M2#4), J2(M): Lisière(R7#0), J3(I): Lisière(G10#6), J4(R): Lisière(G10#6) | J1(E): Lisière(M2#4), J2(M): Lisière(R7#0), J3(I): Lisière(G10#6), J4(R): Lisière(G10#6) | 3.1: Construction(R7#0), Construction(M2#4), Construction(G10#6), Construction(R8#7) | **-6 a.** / 2 dém. → `33 a.` |
| `C2` | J1(E): Lisière(R8#7), J2(M): Lisière(R7#0), J3(I): Lisière(M2#4), J4(R): Lisière(R8#7) | J1(E): Lisière(R7#0), J2(M): Lisière(G10#6), J3(I): Lisière(G10#6), J4(R): Lisière(M2#4) | J1(E): Lisière(R7#0), J2(M): Lisière(G10#6), J3(I): Lisière(G10#6), J4(R): Lisière(M2#4) | 3.1: Construction(R7#0), Construction(M2#4), Construction(G10#6), Construction(R8#7) | **-6 a.** / 2 dém. → `33 a.` |
| `B` | J1(E): Lisière(R8#7), J2(M): Lisière(R7#0), J3(I): Lisière(M2#4), J4(R): Lisière(M2#4) | J1(E): Forêt(M:r2.p3), J2(M): Forêt(M:r2.p3), J3(I): Lisière(R7#0), J4(R): Lisière(R8#7) | J1(E): Forêt(M:r2.p3), J2(M): Forêt(M:r2.p3), J3(I): Lisière(R7#0), J4(R): Lisière(R8#7) | 3.1: Construction(R7#0), Construction(M2#4), Construction(R8#7) | **-4 a.** / 1 dém. → `35 a.` |

#### Tour 3

- **État & Paravents par régime** *(après divergence d'historique aux tours précédents)* :
  - `A` (28a fin tour) — Paravents : J1(E): Le Patron (6,6) ; J2(M): Bulldozer(M:r2.p2) dés=(1,1)->rang 1 ; J3(I): Bulldozer(I:r3.p1) dés=(5,6)->rang 5 ; J4(R): Sabotage (5,3)
  - `C1-Public` (28a fin tour) — Paravents : J1(E): Le Patron (6,6) ; J2(M): Bulldozer(M:r2.p2) dés=(1,1)->rang 1 ; J3(I): Bulldozer(I:r3.p1) dés=(5,6)->rang 5 ; J4(R): Sabotage (5,3)
  - `C2` (28a fin tour) — Paravents : J1(E): Le Patron (6,6) ; J2(M): Bulldozer(M:r2.p2) dés=(1,1)->rang 1 ; J3(I): Bulldozer(I:r3.p1) dés=(5,6)->rang 5 ; J4(R): Sabotage (5,3)
  - `B` (35a fin tour) — Paravents : J1(E): Sabotage (6,6) ; J2(M): Le Patron (1,1) ; J3(I): Bulldozer(I:r3.p1) dés=(5,6)->rang 5 ; J4(R): Bulldozer(M:r2.p2) dés=(5,3)->rang 3

| Régime | Poses `2.1` | Poses `2.2` Réflexion | Poses `2.2` Définitif (⚡ réajustements) | Résolution `3.1–5.2` (Projets, Ouverture, Actions) | Coupe / Démont. / Reste |
|---|---|---|---|---|---|
| `A` | J1(E): Dépôt, J2(M): Lisière(G13#2), J3(I): Lisière(M2#4), J4(R): Lisière(M2#4) | J1(E): Dépôt, J2(M): Lisière(G13#2), J3(I): Lisière(G14#5), J4(R): Lisière(G14#5) | J1(E): Dépôt, J2(M): Lisière(G13#2), J3(I): Lisière(G14#5), J4(R): Lisière(G14#5) | 3.1: Construction(G13#2), Construction(M2#4), Construction(G14#5), Campement(Sabotage semé au sac) · Le Patron Cas A sur J1(E) : 2 machine(s) extraite(s) ; Ouverture sac : Abatteuse(R:r4) dés=(4,5)->rang 5 · J4(R) Sabotage->Abatteuse(R:r4) [Sabotage] | **-5 a.** / 2 dém. → `28 a.` |
| `C1-Public` | J1(E): Dépôt, J2(M): Lisière(G13#2), J3(I): Lisière(M2#4), J4(R): Lisière(G14#5) | J1(E): Dépôt, J2(M): Lisière(M2#4), J3(I): Lisière(G13#2), J4(R): Lisière(M1#3) | J1(E): Dépôt, J2(M): Lisière(M2#4), J3(I): Lisière(G13#2), J4(R): Lisière(G14#5) **(⚡ J4(R): Lisière(M1#3) -> Lisière(G14#5))** | 3.1: Construction(G13#2), Construction(M2#4), Construction(G14#5), Campement(Sabotage semé au sac) · Le Patron Cas A sur J1(E) : 2 machine(s) extraite(s) ; Ouverture sac : Abatteuse(R:r4) dés=(4,5)->rang 5 · J4(R) Sabotage->Abatteuse(R:r4) [Sabotage] | **-5 a.** / 2 dém. → `28 a.` |
| `C2` | J1(E): Dépôt, J2(M): Dépôt, J3(I): Lisière(G13#2), J4(R): Lisière(M2#4) | J1(E): Lisière(M2#4), J2(M): Lisière(G13#2), J3(I): Lisière(M1#3), J4(R): Lisière(G14#5) | J1(E): Lisière(M2#4), J2(M): Lisière(G13#2), J3(I): Lisière(M1#3), J4(R): Lisière(M1#3) **(⚡ J4(R): Lisière(G14#5) -> Lisière(M1#3))** | 3.1: Construction(G13#2), Construction(M1#3), Construction(M2#4), Campement(Sabotage semé au sac) · Le Patron Cas A sur J1(E) : 2 machine(s) extraite(s) ; Ouverture sac : Abatteuse(R:r4) dés=(4,5)->rang 5 · J4(R) Sabotage->Abatteuse(R:r4) [Sabotage] | **-5 a.** / 2 dém. → `28 a.` |
| `B` | J1(E): Lisière(G10#6), J2(M): Forêt(M:r2.p3), J3(I): Lisière(M1#3), J4(R): Lisière(M2#4) | J1(E): Forêt(M:r2.p3), J2(M): Lisière(G8#1), J3(I): Lisière(M2#4), J4(R): Lisière(G10#6) | J1(E): Forêt(M:r2.p3), J2(M): Lisière(M1#3), J3(I): Lisière(M2#4), J4(R): Lisière(G10#6) **(⚡ J2(M): Lisière(G8#1) -> Lisière(M1#3))** | 3.1: Construction(M1#3), Construction(M2#4), Construction(G10#6) · Le Patron Cas A sur J2(M) : 1 machine(s) extraite(s) ; Ouverture sac : Abatteuse(E:r1) dés=(4,5)->rang 5 · J1(E) Sabotage->Abatteuse(E:r1) [Sabotage] | **-0 a.** / 0 dém. → `35 a.` |

#### Tour 4

- **État & Paravents par régime** *(après divergence d'historique aux tours précédents)* :
  - `A` (21a fin tour) — Paravents : J1(E): Abatteuse(E:r1.p3) dés=(4,2)->rang 2 ; J2(M): Bulldozer(M:r2.p2) dés=(4,5)->rang 4 ; J3(I): Abatteuse(I:r3.p4) dés=(2,1)->rang 1 ; J4(R): Bulldozer(R:r4.p2) dés=(5,2)->rang 2
  - `C1-Public` (21a fin tour) — Paravents : J1(E): Abatteuse(E:r1.p3) dés=(4,2)->rang 2 ; J2(M): Bulldozer(M:r2.p2) dés=(4,5)->rang 4 ; J3(I): Abatteuse(I:r3.p4) dés=(2,1)->rang 1 ; J4(R): Bulldozer(R:r4.p2) dés=(5,2)->rang 2
  - `C2` (21a fin tour) — Paravents : J1(E): Abatteuse(E:r1.p3) dés=(4,2)->rang 2 ; J2(M): Bulldozer(M:r2.p2) dés=(4,5)->rang 4 ; J3(I): Abatteuse(I:r3.p4) dés=(2,1)->rang 1 ; J4(R): Bulldozer(R:r4.p2) dés=(5,2)->rang 2
  - `B` (34a fin tour) — Paravents : J1(E): Bulldozer(R:r4.p2) dés=(4,2)->rang 2 ; J2(M): Abatteuse(E:r1.p1) dés=(4,5)->rang 4 ; J3(I): Abatteuse(I:r3.p4) dés=(2,1)->rang 1 ; J4(R): Bulldozer(M:r2.p2) dés=(5,2)->rang 2

| Régime | Poses `2.1` | Poses `2.2` Réflexion | Poses `2.2` Définitif (⚡ réajustements) | Résolution `3.1–5.2` (Projets, Ouverture, Actions) | Coupe / Démont. / Reste |
|---|---|---|---|---|---|
| `A` | J1(E): Lisière(R8#7), J2(M): Lisière(R7#0), J3(I): Lisière(M1#3), J4(R): Lisière(R8#7) | J1(E): Forêt(R:r4.p4), J2(M): Lisière(R7#0), J3(I): Forêt(R:r4.p4), J4(R): Lisière(M1#3) | J1(E): Forêt(R:r4.p4), J2(M): Lisière(R7#0), J3(I): Forêt(R:r4.p4), J4(R): Lisière(M1#3) | 3.1: Construction(R7#0), Construction(M1#3), Construction(R8#7) · Ouverture sac : Abatteuse(M:r2) dés=(6,1)->rang 6 · J3(I) Effet->Bulldozer(R:r4) | **-7 a.** / 0 dém. → `21 a.` |
| `C1-Public` | J1(E): Lisière(R8#7), J2(M): Lisière(R7#0), J3(I): Lisière(M1#3), J4(R): Lisière(R8#7) | J1(E): Forêt(R:r4.p4), J2(M): Lisière(R7#0), J3(I): Forêt(R:r4.p4), J4(R): Lisière(M1#3) | J1(E): Forêt(R:r4.p4), J2(M): Lisière(R7#0), J3(I): Forêt(R:r4.p4), J4(R): Lisière(M1#3) | 3.1: Construction(R7#0), Construction(M1#3), Construction(R8#7) · Ouverture sac : Abatteuse(M:r2) dés=(6,1)->rang 6 · J3(I) Effet->Bulldozer(R:r4) | **-7 a.** / 0 dém. → `21 a.` |
| `C2` | J1(E): Dépôt, J2(M): Forêt(M:r2.p5), J3(I): Dépôt, J4(R): Forêt(R:r4.p4) | J1(E): Lisière(R7#0), J2(M): Lisière(R8#7), J3(I): Lisière(R7#0), J4(R): Lisière(R8#7) | J1(E): Lisière(R7#0), J2(M): Lisière(R8#7), J3(I): Lisière(R7#0), J4(R): Lisière(R8#7) | 3.1: Construction(R7#0), Construction(R8#7), Campement(Sabotage semé au sac) · Ouverture sac : Abatteuse(M:r2) dés=(6,1)->rang 6 · J3(I) Effet->Bulldozer(R:r4) | **-7 a.** / 0 dém. → `21 a.` |
| `B` | J1(E): Forêt(E:r1.p1), J2(M): Forêt(M:r2.p5), J3(I): Dépôt, J4(R): Forêt(R:r4.p4) | J1(E): Forêt(R:r4.p1), J2(M): Forêt(M:r2.p1), J3(I): Forêt(R:r4.p4), J4(R): Dépôt | J1(E): Forêt(R:r4.p1), J2(M): Forêt(M:r2.p1), J3(I): Forêt(R:r4.p4), J4(R): Dépôt | 3.1: Campement(Sabotage semé au sac) · Ouverture sac : Bulldozer(E:r1) dés=(6,1)->rang 6 | **-1 a.** / 0 dém. → `34 a.` |

#### Tour 5

- **État & Paravents par régime** *(après divergence d'historique aux tours précédents)* :
  - `A` (19a fin tour) — Paravents : J1(E): Bulldozer(I:r3.p1) dés=(2,1)->rang 1 ; J2(M): Bulldozer(M:r2.p1) dés=(3,6)->rang 3 ; J3(I): Bulldozer(R:r4.p2) dés=(1,2)->rang 1 ; J4(R): Abatteuse(M:r2.p4) dés=(5,3)->rang 3
  - `C1-Public` (19a fin tour) — Paravents : J1(E): Bulldozer(I:r3.p1) dés=(2,1)->rang 1 ; J2(M): Bulldozer(M:r2.p1) dés=(3,6)->rang 3 ; J3(I): Bulldozer(R:r4.p2) dés=(1,2)->rang 1 ; J4(R): Abatteuse(M:r2.p4) dés=(5,3)->rang 3
  - `C2` (19a fin tour) — Paravents : J1(E): Bulldozer(I:r3.p1) dés=(2,1)->rang 1 ; J2(M): Bulldozer(M:r2.p1) dés=(3,6)->rang 3 ; J3(I): Bulldozer(R:r4.p2) dés=(1,2)->rang 1 ; J4(R): Abatteuse(M:r2.p4) dés=(5,3)->rang 3
  - `B` (31a fin tour) — Paravents : J1(E): Bulldozer(R:r4.p2) dés=(2,1)->rang 1 ; J2(M): Bulldozer(I:r3.p1) dés=(3,6)->rang 3 ; J3(I): Bulldozer(M:r2.p2) dés=(1,2)->rang 1 ; J4(R): Abatteuse(M:r2.p3) dés=(5,3)->rang 3

| Régime | Poses `2.1` | Poses `2.2` Réflexion | Poses `2.2` Définitif (⚡ réajustements) | Résolution `3.1–5.2` (Projets, Ouverture, Actions) | Coupe / Démont. / Reste |
|---|---|---|---|---|---|
| `A` | J1(E): Forêt(E:r1.p1), J2(M): Forêt(M:r2.p5), J3(I): Dépôt, J4(R): Forêt(R:r4.p4) | J1(E): Forêt(E:r1.p1), J2(M): Forêt(M:r2.p5), J3(I): Forêt(I:r3.p1), J4(R): Forêt(M:r2.p1) | J1(E): Forêt(E:r1.p1), J2(M): Forêt(M:r2.p5), J3(I): Forêt(I:r3.p1), J4(R): Forêt(M:r2.p1) | 3.1: Campement(Sabotage semé au sac) · Le Patron Cas B (ouverture) : inspection générale de tous les rayons | **-2 a.** / 4 dém. → `19 a.` |
| `C1-Public` | J1(E): Forêt(E:r1.p1), J2(M): Forêt(M:r2.p5), J3(I): Dépôt, J4(R): Forêt(R:r4.p4) | J1(E): Forêt(M:r2.p5), J2(M): Forêt(E:r1.p1), J3(I): Forêt(I:r3.p1), J4(R): Forêt(R:r4.p2) | J1(E): Forêt(M:r2.p5), J2(M): Forêt(E:r1.p1), J3(I): Forêt(I:r3.p1), J4(R): Forêt(R:r4.p2) | 3.1: Campement(Sabotage semé au sac) · Le Patron Cas B (ouverture) : inspection générale de tous les rayons | **-2 a.** / 4 dém. → `19 a.` |
| `C2` | J1(E): Forêt(E:r1.p1), J2(M): Forêt(M:r2.p5), J3(I): Dépôt, J4(R): Forêt(R:r4.p4) | J1(E): Forêt(E:r1.p1), J2(M): Forêt(M:r2.p5), J3(I): Forêt(I:r3.p1), J4(R): Forêt(M:r2.p5) | J1(E): Forêt(M:r2.p1), J2(M): Forêt(M:r2.p5), J3(I): Forêt(E:r1.p1), J4(R): Forêt(M:r2.p5) **(⚡ J1(E): Forêt(E:r1.p1) -> Forêt(M:r2.p1); J3(I): Forêt(I:r3.p1) -> Forêt(E:r1.p1))** | 3.1: Campement(Sabotage semé au sac) · Ouverture sac : Sabotage (sans effet) | **-2 a.** / 0 dém. → `19 a.` |
| `B` | J1(E): Rêve(case 5), J2(M): Forêt(M:r2.p5), J3(I): Dépôt, J4(R): Forêt(R:r4.p4) | J1(E): Forêt(M:r2.p5), J2(M): Forêt(R:r4.p2), J3(I): Forêt(R:r4.p2), J4(R): Forêt(R:r4.p2) | J1(E): Forêt(M:r2.p5), J2(M): Forêt(R:r4.p2), J3(I): Forêt(R:r4.p2), J4(R): Forêt(R:r4.p2) | 3.1: Campement(Sabotage semé au sac) · Ouverture sac : Bulldozer(E:r1) dés=(1,1)->rang 1 · J4(R) Effet->Abatteuse(M:r2) | **-3 a.** / 0 dém. → `31 a.` |

#### Tour 6

- **État & Paravents par régime** *(après divergence d'historique aux tours précédents)* :
  - `A` (12a fin tour) — Paravents : J1(E): Abatteuse(M:r2.p4) dés=(4,2)->rang 2 ; J2(M): Bulldozer(I:r3.p3) dés=(5,4)->rang 4 ; J3(I): Le Patron (1,6) ; J4(R): Bulldozer(R:r4.p2) dés=(1,1)->rang 1
  - `C1-Public` (12a fin tour) — Paravents : J1(E): Abatteuse(M:r2.p4) dés=(4,2)->rang 2 ; J2(M): Bulldozer(I:r3.p3) dés=(5,4)->rang 4 ; J3(I): Le Patron (1,6) ; J4(R): Bulldozer(R:r4.p2) dés=(1,1)->rang 1
  - `C2` (18a fin tour) — Paravents : J1(E): Sabotage (4,2) ; J2(M): Bulldozer(I:r3.p3) dés=(5,4)->rang 4 ; J3(I): Le Patron (1,6) ; J4(R): Bulldozer(R:r4.p2) dés=(1,1)->rang 1
  - `B` (30a fin tour) — Paravents : J1(E): Le Patron (4,2) ; J2(M): Abatteuse(M:r2.p3) dés=(5,4)->rang 4 ; J3(I): Bulldozer(I:r3.p3) dés=(1,6)->rang 1 ; J4(R): Bulldozer(R:r4.p2) dés=(1,1)->rang 1

| Régime | Poses `2.1` | Poses `2.2` Réflexion | Poses `2.2` Définitif (⚡ réajustements) | Résolution `3.1–5.2` (Projets, Ouverture, Actions) | Coupe / Démont. / Reste |
|---|---|---|---|---|---|
| `A` | J1(E): Lisière(R8#7), J2(M): Lisière(R7#0), J3(I): Lisière(M2#4), J4(R): Lisière(R8#7) | J1(E): Lisière(M2#4), J2(M): Lisière(R7#0), J3(I): Lisière(M1#3), J4(R): Lisière(M1#3) | J1(E): Lisière(M2#4), J2(M): Lisière(R7#0), J3(I): Lisière(M1#3), J4(R): Lisière(M1#3) | 3.1: Construction(R7#0), Construction(M1#3), Construction(M2#4), Construction(R8#7) | **-7 a.** / 2 dém. → `12 a.` |
| `C1-Public` | J1(E): Lisière(R8#7), J2(M): Lisière(R7#0), J3(I): Lisière(M2#4), J4(R): Lisière(R8#7) | J1(E): Lisière(M2#4), J2(M): Lisière(R7#0), J3(I): Lisière(M1#3), J4(R): Lisière(M1#3) | J1(E): Lisière(M2#4), J2(M): Lisière(R7#0), J3(I): Lisière(M1#3), J4(R): Lisière(M1#3) | 3.1: Construction(R7#0), Construction(M1#3), Construction(M2#4), Construction(R8#7) | **-7 a.** / 2 dém. → `12 a.` |
| `C2` | J1(E): Rêve(case 5), J2(M): Forêt(M:r2.p5), J3(I): Forêt(I:r3.p5), J4(R): Forêt(R:r4.p4) | J1(E): Rêve(case 6), J2(M): Forêt(I:r3.p3), J3(I): Forêt(I:r3.p5), J4(R): Forêt(M:r2.p5) | J1(E): Rêve(case 6), J2(M): Forêt(I:r3.p3), J3(I): Forêt(I:r3.p5), J4(R): Forêt(M:r2.p5) | Le Patron Cas A sur J3(I) : 1 machine(s) extraite(s) ; Ouverture sac : Abatteuse(E:r1) dés=(5,5)->rang 5 · J1(E) Sabotage->Bulldozer(E:r1) [Sabotage], J4(R) Effet->Bulldozer(E:r1) | **-1 a.** / 0 dém. → `18 a.` |
| `B` | J1(E): Forêt(E:r1.p1), J2(M): Forêt(M:r2.p5), J3(I): Dépôt, J4(R): Forêt(R:r4.p4) | J1(E): Forêt(R:r4.p2), J2(M): Forêt(M:r2.p3), J3(I): Forêt(R:r4.p2), J4(R): Forêt(R:r4.p2) | J1(E): Forêt(R:r4.p2), J2(M): Forêt(M:r2.p3), J3(I): Forêt(R:r4.p2), J4(R): Forêt(R:r4.p2) | 3.1: Campement(Sabotage semé au sac) · Le Patron Cas A sur J1(E) : 2 machine(s) extraite(s) ; Ouverture sac : Abatteuse(I:r3) [Altérée, sans jet] | **-1 a.** / 0 dém. → `30 a.` |

#### Tour 7

- **État & Paravents par régime** *(après divergence d'historique aux tours précédents)* :
  - `A` (12a fin tour) — Paravents : J1(E): Abatteuse(R:r4.p2) dés=(2,4)->rang 2 ; J2(M): Sabotage (6,1) ; J3(I): Sabotage (3,1) ; J4(R): Bulldozer(M:r2.p4) dés=(3,2)->rang 2
  - `C1-Public` (12a fin tour) — Paravents : J1(E): Abatteuse(R:r4.p2) dés=(2,4)->rang 2 ; J2(M): Sabotage (6,1) ; J3(I): Sabotage (3,1) ; J4(R): Bulldozer(M:r2.p4) dés=(3,2)->rang 2
  - `C2` (18a fin tour) — Paravents : J1(E): Abatteuse(R:r4.p2) dés=(2,4)->rang 2 ; J2(M): Sabotage (6,1) ; J3(I): Sabotage (3,1) ; J4(R): Bulldozer(M:r2.p4) dés=(3,2)->rang 2
  - `B` (30a fin tour) — Paravents : J1(E): Sabotage (2,4) ; J2(M): Abatteuse(R:r4.p3) dés=(6,1)->rang 1 ; J3(I): Sabotage (3,1) ; J4(R): Bulldozer(M:r2.p2) dés=(3,2)->rang 2

| Régime | Poses `2.1` | Poses `2.2` Réflexion | Poses `2.2` Définitif (⚡ réajustements) | Résolution `3.1–5.2` (Projets, Ouverture, Actions) | Coupe / Démont. / Reste |
|---|---|---|---|---|---|
| `A` | J1(E): Dépôt, J2(M): Lisière(M1#3), J3(I): Lisière(M1#3), J4(R): Dépôt | J1(E): Forêt(R:r4.p2), J2(M): Lisière(M2#4), J3(I): Lisière(M2#4), J4(R): Forêt(R:r4.p2) | J1(E): Forêt(R:r4.p2), J2(M): Lisière(M2#4), J3(I): Lisière(M2#4), J4(R): Forêt(R:r4.p2) | 3.1: Construction(M1#3), Construction(M2#4), Campement(Sabotage semé au sac) · Ouverture sac : Bulldozer(R:r4) dés=(5,4)->rang 5 · J2(M) Sabotage->Abatteuse(I:r3) [Sabotage], J3(I) Sabotage->Abatteuse(I:r3) [Sabotage] | **-0 a.** / 0 dém. → `12 a.` |
| `C1-Public` | J1(E): Rêve(case 5), J2(M): Lisière(M1#3), J3(I): Lisière(M2#4), J4(R): Lisière(M2#4) | J1(E): Rêve(case 6), J2(M): Dépôt, J3(I): Lisière(M1#3), J4(R): Forêt(R:r4.p2) | J1(E): Rêve(case 6), J2(M): Dépôt, J3(I): Lisière(M1#3), J4(R): Dépôt **(⚡ J4(R): Forêt(R:r4.p2) -> Dépôt)** | 3.1: Construction(M1#3), Construction(M2#4), Campement(Sabotage semé au sac) · Ouverture sac : Bulldozer(R:r4) dés=(5,4)->rang 5 · J2(M) Sabotage->Abatteuse(I:r3) [Sabotage], J3(I) Sabotage->Abatteuse(I:r3) [Sabotage], J4(R) Effet->Bulldozer(M:r2), J4(R) Effet->Abatteuse(M:r2) | **-0 a.** / 0 dém. → `12 a.` |
| `C2` | J1(E): Forêt(E:r1.p5), J2(M): Forêt(M:r2.p5), J3(I): Rêve(case 4), J4(R): Forêt(R:r4.p4) | J1(E): Lisière(G13#2), J2(M): Rêve(case 6), J3(I): Forêt(E:r1.p5), J4(R): Forêt(M:r2.p1) | J1(E): Lisière(G13#2), J2(M): Rêve(case 6), J3(I): Forêt(E:r1.p5), J4(R): Forêt(M:r2.p1) | Ouverture sac : Abatteuse(I:r3) [Altérée, sans jet] · J2(M) Sabotage->Bulldozer(E:r1) [Sabotage], J3(I) Sabotage->Bulldozer(M:r2) [Sabotage], J4(R) Effet->Bulldozer(R:r4), J4(R) Effet->Abatteuse(R:r4) | **-0 a.** / 0 dém. → `18 a.` |
| `B` | J1(E): Rêve(case 6), J2(M): Forêt(M:r2.p5), J3(I): Rêve(case 5), J4(R): Forêt(R:r4.p4) | J1(E): Forêt(M:r2.p1), J2(M): Forêt(M:r2.p1), J3(I): Forêt(M:r2.p1), J4(R): Lisière(G10#6) | J1(E): Forêt(M:r2.p1), J2(M): Forêt(M:r2.p1), J3(I): Forêt(M:r2.p1), J4(R): Lisière(G10#6) | Ouverture sac : Abatteuse(I:r3) dés=(5,4)->rang 5 · J1(E) Sabotage->Abatteuse(R:r4) [Sabotage], J3(I) Sabotage->Abatteuse(R:r4) [Sabotage], J4(R) Effet->Abatteuse(R:r4) | **-0 a.** / 0 dém. → `30 a.` |

#### Tour 8

- **État & Paravents par régime** *(après divergence d'historique aux tours précédents)* :
  - `A` (12a fin tour) — Paravents : J1(E): Bulldozer(I:r3.p3) dés=(4,3)->rang 3 ; J2(M): Sabotage (2,6) ; J3(I): Bulldozer(M:r2.p4) dés=(1,3)->rang 1 ; J4(R): Abatteuse(R:r4.p2) dés=(2,4)->rang 2
  - `C1-Public` (12a fin tour) — Paravents : J1(E): Bulldozer(I:r3.p3) dés=(4,3)->rang 3 [Altérée] ; J2(M): Sabotage (2,6) ; J3(I): Bulldozer(M:r2.p4) dés=(1,3)->rang 1 ; J4(R): Abatteuse(R:r4.p2) dés=(2,4)->rang 2
  - `C2` (18a fin tour) — Paravents : J1(E): Bulldozer(I:r3.p3) dés=(4,3)->rang 3 ; J2(M): Sabotage (2,6) ; J3(I): Abatteuse(R:r4.p2) dés=(1,3)->rang 1 [Altérée] ; J4(R): Bulldozer(M:r2.p4) dés=(2,4)->rang 2
  - `B` (30a fin tour) — Paravents : J1(E): Abatteuse(R:r4.p3) dés=(4,3)->rang 3 [Altérée] ; J2(M): Bulldozer(I:r3.p1) dés=(2,6)->rang 2 ; J3(I): Sabotage (1,3) ; J4(R): Bulldozer(M:r2.p2) dés=(2,4)->rang 2

| Régime | Poses `2.1` | Poses `2.2` Réflexion | Poses `2.2` Définitif (⚡ réajustements) | Résolution `3.1–5.2` (Projets, Ouverture, Actions) | Coupe / Démont. / Reste |
|---|---|---|---|---|---|
| `A` | J1(E): Lisière(G10#6), J2(M): Forêt(M:r2.p5), J3(I): Lisière(M1#3), J4(R): Forêt(R:r4.p4) | J1(E): Forêt(M:r2.p5), J2(M): Forêt(M:r2.p5), J3(I): Lisière(M1#3), J4(R): Lisière(G10#6) | J1(E): Forêt(M:r2.p5), J2(M): Forêt(M:r2.p5), J3(I): Lisière(M1#3), J4(R): Lisière(G10#6) | 3.1: Rappel Repousse(M1#3), Rappel Repousse(G10#6) · Ouverture sac : Bulldozer(R:r4) dés=(6,6)->rang 6 · J2(M) Sabotage->Abatteuse(E:r1) [Sabotage] | **-0 a.** / 0 dém. → `12 a.` |
| `C1-Public` | J1(E): Rêve(case 4), J2(M): Forêt(M:r2.p5), J3(I): Lisière(M1#3), J4(R): Forêt(R:r4.p4) | J1(E): Lisière(G13#2), J2(M): Rêve(case 6), J3(I): Lisière(G13#2), J4(R): Lisière(M1#3) | J1(E): Lisière(G13#2), J2(M): Rêve(case 6), J3(I): Lisière(G13#2), J4(R): Lisière(M1#3) | 3.1: Rappel Repousse(G13#2), Rappel Repousse(M1#3) · Ouverture sac : Bulldozer(R:r4) dés=(6,6)->rang 6 · J2(M) Sabotage->Abatteuse(E:r1) [Sabotage], J4(R) Effet->Abatteuse(E:r1) | **-0 a.** / 0 dém. → `12 a.` |
| `C2` | J1(E): Rêve(case 3), J2(M): Forêt(M:r2.p5), J3(I): Rêve(case 6), J4(R): Forêt(R:r4.p4) | J1(E): Lisière(M1#3), J2(M): Forêt(E:r1.p5), J3(I): Lisière(M1#3), J4(R): Forêt(M:r2.p1) | J1(E): Lisière(M1#3), J2(M): Forêt(E:r1.p5), J3(I): Lisière(M1#3), J4(R): Forêt(M:r2.p1) | 3.1: Rappel Repousse(M1#3) · Ouverture sac : Sabotage (sans effet) · J2(M) Sabotage->Bulldozer(M:r2) [Sabotage], J4(R) Effet->Abatteuse(R:r4) | **-0 a.** / 0 dém. → `18 a.` |
| `B` | J1(E): Rêve(case 6), J2(M): Forêt(M:r2.p5), J3(I): Rêve(case 4), J4(R): Forêt(R:r4.p4) | J1(E): Lisière(G10#6), J2(M): Forêt(M:r2.p1), J3(I): Forêt(M:r2.p1), J4(R): Forêt(M:r2.p1) | J1(E): Lisière(G10#6), J2(M): Forêt(M:r2.p1), J3(I): Forêt(M:r2.p1), J4(R): Forêt(M:r2.p1) | Ouverture sac : Sabotage (sans effet) · J3(I) Sabotage->Bulldozer(M:r2) [Sabotage], J4(R) Effet->Abatteuse(I:r3) | **-0 a.** / 0 dém. → `30 a.` |

---

## Cas 3 — Autosuffisance individuelle

> L'emprise des paravents (B - A) est forte, mais C1-Public fait déjà aussi bien que C2 et B : chaque joueur absorbe seul son propre paravent.

- **Identifiant du tirage** : `etude_coordination_paravent_v7_4__twin03_N3-ERO_r476` | **Cercle** : `N3-ERO` (3 joueurs : J1:E — J2:R — J3:O · dotation initiale `33` arbres) | **Graine** : `seed=20261204, rep=476`

### Bilan final comparé sur ce même tirage

| Régime | Arbres sauvés | Taux de survie | Écart vs `A` | Fin de partie | Tour de clôture |
|---|---:|---:|---:|---|---:|
| **`A`** | `14 / 33` | **42.42 %** | +0.00 pts | Tour 8 atteint | `T8` |
| **`C1-Public`** | `30 / 33` | **90.91 %** | +48.49 pts | Éveil de la Forêt (Gardiens en Repousse + 0 percée) | `T7` |
| **`C2`** | `30 / 33` | **90.91 %** | +48.49 pts | Éveil de la Forêt (Gardiens en Repousse + 0 percée) | `T7` |
| **`B`** | `30 / 33` | **90.91 %** | +48.49 pts | Tour 8 atteint | `T8` |

### Chronique pas à pas (Tour par Tour sous `A`, `C1-Public`, `C2`, `B`)

#### Tour 1

- **Plateau commun début `T1`** : 33 arbres (r1(E): 11a [Ab@p3 Bu@p2] · r2(R): 11a [Ab@p3 Bu@p2] · r3(O): 11a [Ab@p3 Bu@p2]) | Campement=2 Sab.
- **Paravents tirés (communs aux régimes)** : J1(E): Bulldozer(O:r3.p2) dés=(1,2)->rang 1 ; J2(R): Abatteuse(O:r3.p3) dés=(6,3)->rang 3 ; J3(O): Bulldozer(R:r2.p2) dés=(1,4)->rang 4

| Régime | Poses `2.1` | Poses `2.2` Réflexion | Poses `2.2` Définitif (⚡ réajustements) | Résolution `3.1–5.2` (Projets, Ouverture, Actions) | Coupe / Démont. / Reste |
|---|---|---|---|---|---|
| `A` | J1(E): Lisière(R8#0), J2(R): Lisière(R8#0), J3(O): Lisière(G5#2) | J1(E): Lisière(G5#2), J2(R): Lisière(R9#5), J3(O): Lisière(R9#5) | J1(E): Lisière(G5#2), J2(R): Lisière(R9#5), J3(O): Lisière(R9#5) | 3.1: Construction(R8#0), Construction(G5#2), Construction(R9#5) | **-7 a.** / 0 dém. → `26 a.` |
| `C1-Public` | J1(E): Lisière(R8#0), J2(R): Lisière(R8#0), J3(O): Lisière(G5#2) | J1(E): Lisière(G5#2), J2(R): Lisière(R9#5), J3(O): Lisière(R9#5) | J1(E): Lisière(G5#2), J2(R): Lisière(R9#5), J3(O): Lisière(R9#5) | 3.1: Construction(R8#0), Construction(G5#2), Construction(R9#5) | **-7 a.** / 0 dém. → `26 a.` |
| `C2` | J1(E): Lisière(R8#0), J2(R): Lisière(R8#0), J3(O): Lisière(G5#2) | J1(E): Lisière(G5#2), J2(R): Lisière(R9#5), J3(O): Lisière(R9#5) | J1(E): Lisière(G5#2), J2(R): Lisière(R9#5), J3(O): Lisière(R9#5) | 3.1: Construction(R8#0), Construction(G5#2), Construction(R9#5) | **-7 a.** / 0 dém. → `26 a.` |
| `B` | J1(E): Lisière(R8#0), J2(R): Lisière(G5#2), J3(O): Lisière(G5#2) | J1(E): Lisière(R9#5), J2(R): Lisière(R9#5), J3(O): Lisière(R8#0) | J1(E): Lisière(R9#5), J2(R): Lisière(R9#5), J3(O): Lisière(R8#0) | 3.1: Construction(R8#0), Construction(G5#2), Construction(R9#5) | **-7 a.** / 0 dém. → `26 a.` |

#### Tour 2

- **Paravents tirés (communs aux régimes)** : J1(E): Sabotage (4,1) ; J2(R): Abatteuse(E:r1.p3) dés=(1,6)->rang 1 ; J3(O): Bulldozer(R:r2.p2) dés=(6,3)->rang 6

| Régime | Poses `2.1` | Poses `2.2` Réflexion | Poses `2.2` Définitif (⚡ réajustements) | Résolution `3.1–5.2` (Projets, Ouverture, Actions) | Coupe / Démont. / Reste |
|---|---|---|---|---|---|
| `A` | J1(E): Lisière(G10#1), J2(R): Lisière(G10#1), J3(O): Lisière(G6#3) | J1(E): Lisière(G12#4), J2(R): Lisière(G6#3), J3(O): Lisière(G12#4) | J1(E): Lisière(G12#4), J2(R): Lisière(G6#3), J3(O): Lisière(G12#4) | 3.1: Construction(G10#1), Construction(G6#3), Construction(G12#4) · Ouverture sac : Abatteuse(O:r3) dés=(4,1)->rang 4 · J1(E) Sabotage->Abatteuse(O:r3) [Sabotage] | **-0 a.** / 0 dém. → `26 a.` |
| `C1-Public` | J1(E): Dépôt, J2(R): Lisière(G10#1), J3(O): Rêve(case 6) | J1(E): Lisière(G12#4), J2(R): Dépôt, J3(O): Lisière(G6#3) | J1(E): Lisière(G12#4), J2(R): Dépôt, J3(O): Lisière(G10#1) **(⚡ J3(O): Lisière(G6#3) -> Lisière(G10#1))** | 3.1: Construction(G10#1), Campement(Sabotage semé au sac) · Ouverture sac : Abatteuse(O:r3) dés=(4,1)->rang 4 · J1(E) Sabotage->Abatteuse(O:r3) [Sabotage], J2(R) Effet->Abatteuse(E:r1) | **-0 a.** / 0 dém. → `26 a.` |
| `C2` | J1(E): Lisière(G10#1), J2(R): Lisière(G10#1), J3(O): Rêve(case 6) | J1(E): Lisière(G6#3), J2(R): Lisière(G6#3), J3(O): Dépôt | J1(E): Dépôt, J2(R): Lisière(G6#3), J3(O): Dépôt **(⚡ J1(E): Lisière(G6#3) -> Dépôt)** | 3.1: Construction(G10#1), Campement(Sabotage semé au sac) · Ouverture sac : Abatteuse(O:r3) dés=(4,1)->rang 4 · J1(E) Sabotage->Abatteuse(O:r3) [Sabotage], J2(R) Effet->Abatteuse(E:r1) | **-0 a.** / 0 dém. → `26 a.` |
| `B` | J1(E): Lisière(G10#1), J2(R): Rêve(case 6), J3(O): Lisière(G6#3) | J1(E): Lisière(G12#4), J2(R): Lisière(G6#3), J3(O): Lisière(G10#1) | J1(E): Rêve(case 6), J2(R): Lisière(G6#3), J3(O): Lisière(G10#1) **(⚡ J1(E): Lisière(G12#4) -> Rêve(case 6))** | 3.1: Construction(G10#1), Construction(G6#3) · Ouverture sac : Abatteuse(O:r3) dés=(4,1)->rang 4 · J1(E) Sabotage->Abatteuse(O:r3) [Sabotage], J2(R) Effet->Abatteuse(E:r1) | **-0 a.** / 0 dém. → `26 a.` |

#### Tour 3

- **État & Paravents par régime** *(après divergence d'historique aux tours précédents)* :
  - `A` (22a fin tour) — Paravents : J1(E): Écaille Sabotage (3,2) ; J2(R): Le Patron (6,5) ; J3(O): Bulldozer(O:r3.p2) dés=(2,3)->rang 3
  - `C1-Public` (26a fin tour) — Paravents : J1(E): Écaille Sabotage (3,2) ; J2(R): Sabotage (6,5) ; J3(O): Abatteuse(E:r1.p3) dés=(2,3)->rang 2
  - `C2` (26a fin tour) — Paravents : J1(E): Écaille Sabotage (3,2) ; J2(R): Sabotage (6,5) ; J3(O): Abatteuse(E:r1.p3) dés=(2,3)->rang 2
  - `B` (26a fin tour) — Paravents : J1(E): Écaille Sabotage (3,2) ; J2(R): Le Patron (6,5) ; J3(O): Bulldozer(O:r3.p2) dés=(2,3)->rang 3

| Régime | Poses `2.1` | Poses `2.2` Réflexion | Poses `2.2` Définitif (⚡ réajustements) | Résolution `3.1–5.2` (Projets, Ouverture, Actions) | Coupe / Démont. / Reste |
|---|---|---|---|---|---|
| `A` | J1(E): Forêt(E:r1.p2), J2(R): Dépôt, J3(O): Dépôt | J1(E): Forêt(O:r3.p3), J2(R): Forêt(E:r1.p2), J3(O): Forêt(O:r3.p3) | J1(E): Forêt(O:r3.p3), J2(R): Forêt(E:r1.p2), J3(O): Forêt(O:r3.p3) | 3.1: Campement(Sabotage semé au sac) · Le Patron Cas A sur J2(R) : 2 machine(s) extraite(s) ; Ouverture sac : Sabotage (sans effet) · J2(R) Croc->Forêt(O:r3.p5) | **-4 a.** / 2 dém. → `22 a.` |
| `C1-Public` | J1(E): Dépôt, J2(R): Dépôt, J3(O): Lisière(G6#3) | J1(E): Rêve(case 4), J2(R): Lisière(G6#3), J3(O): Forêt(E:r1.p2) | J1(E): Rêve(case 4), J2(R): Lisière(G6#3), J3(O): Forêt(E:r1.p2) | 3.1: Construction(G6#3), Campement(Sabotage semé au sac) · Ouverture sac : Sabotage (sans effet) · J2(R) Sabotage->Abatteuse(O:r3) [Sabotage], J2(R) Croc->Forêt(O:r3.p5), J1(E) Effet->Abatteuse(E:r1), J2(R) Effet->Abatteuse(R:r2) | **-0 a.** / 0 dém. → `26 a.` |
| `C2` | J1(E): Dépôt, J2(R): Dépôt, J3(O): Lisière(G6#3) | J1(E): Lisière(G6#3), J2(R): Rêve(case 4), J3(O): Forêt(E:r1.p2) | J1(E): Lisière(G6#3), J2(R): Rêve(case 4), J3(O): Forêt(E:r1.p2) | 3.1: Construction(G6#3), Campement(Sabotage semé au sac) · Ouverture sac : Sabotage (sans effet) · J2(R) Sabotage->Abatteuse(O:r3) [Sabotage], J2(R) Croc->Forêt(O:r3.p5), J1(E) Effet->Abatteuse(E:r1), J2(R) Effet->Abatteuse(R:r2) | **-0 a.** / 0 dém. → `26 a.` |
| `B` | J1(E): Dépôt, J2(R): Rêve(case 6), J3(O): Forêt(O:r3.p3) | J1(E): Forêt(O:r3.p3), J2(R): Dépôt, J3(O): Forêt(R:r2.p1) | J1(E): Forêt(O:r3.p3), J2(R): Dépôt, J3(O): Forêt(R:r2.p1) | 3.1: Campement(Sabotage semé au sac) · Le Patron Cas A sur J2(R) : 2 machine(s) extraite(s) ; Ouverture sac : Sabotage (sans effet) · J2(R) Croc->Forêt(O:r3.p5), J2(R) Effet->Abatteuse(R:r2) | **-0 a.** / 0 dém. → `26 a.` |

#### Tour 4

- **État & Paravents par régime** *(après divergence d'historique aux tours précédents)* :
  - `A` (17a fin tour) — Paravents : J1(E): Bulldozer(E:r1.p2) dés=(2,5)->rang 2 ; J2(R): Bulldozer(O:r3.p3) dés=(6,1)->rang 1 ; J3(O): Abatteuse(O:r3.p4) dés=(2,6)->rang 6
  - `C1-Public` (26a fin tour) — Paravents : J1(E): Bulldozer(O:r3.p2) dés=(2,5)->rang 2 ; J2(R): Bulldozer(E:r1.p2) dés=(6,1)->rang 1 ; J3(O): Abatteuse(O:r3.p3) dés=(2,6)->rang 6 [Altérée]
  - `C2` (26a fin tour) — Paravents : J1(E): Bulldozer(O:r3.p2) dés=(2,5)->rang 2 ; J2(R): Bulldozer(E:r1.p2) dés=(6,1)->rang 1 ; J3(O): Abatteuse(O:r3.p3) dés=(2,6)->rang 6 [Altérée]
  - `B` (26a fin tour) — Paravents : J1(E): Bulldozer(O:r3.p3) dés=(2,5)->rang 2 ; J2(R): Bulldozer(E:r1.p2) dés=(6,1)->rang 1 ; J3(O): Abatteuse(O:r3.p3) dés=(2,6)->rang 6 [Altérée]

| Régime | Poses `2.1` | Poses `2.2` Réflexion | Poses `2.2` Définitif (⚡ réajustements) | Résolution `3.1–5.2` (Projets, Ouverture, Actions) | Coupe / Démont. / Reste |
|---|---|---|---|---|---|
| `A` | J1(E): Lisière(G10#1), J2(R): Lisière(G5#2), J3(O): Lisière(G5#2) | J1(E): Lisière(G12#4), J2(R): Lisière(G12#4), J3(O): Lisière(G10#1) | J1(E): Lisière(G12#4), J2(R): Lisière(G12#4), J3(O): Lisière(G10#1) | 3.1: Construction(G10#1), Construction(G5#2), Construction(G12#4) | **-5 a.** / 0 dém. → `17 a.` |
| `C1-Public` | J1(E): Rêve(case 2), J2(R): Forêt(R:r2.p2), J3(O): Rêve(case 6) | J1(E): Forêt(E:r1.p2), J2(R): Forêt(R:r2.p3), J3(O): Forêt(R:r2.p2) | J1(E): Forêt(E:r1.p2), J2(R): Forêt(E:r1.p2), J3(O): Forêt(R:r2.p2) **(⚡ J2(R): Forêt(R:r2.p3) -> Forêt(E:r1.p2))** | Ouverture sac : Écaille (sans effet) · J1(E) Effet->Bulldozer(O:r3), J2(R) Effet->Bulldozer(O:r3), J2(R) Effet->Abatteuse(O:r3) | **-0 a.** / 0 dém. → `26 a.` |
| `C2` | J1(E): Rêve(case 2), J2(R): Forêt(R:r2.p3), J3(O): Rêve(case 6) | J1(E): Forêt(E:r1.p2), J2(R): Forêt(E:r1.p2), J3(O): Forêt(R:r2.p2) | J1(E): Forêt(E:r1.p2), J2(R): Forêt(E:r1.p2), J3(O): Forêt(R:r2.p2) | Ouverture sac : Écaille (sans effet) · J1(E) Effet->Bulldozer(O:r3), J2(R) Effet->Bulldozer(O:r3), J2(R) Effet->Abatteuse(O:r3) | **-0 a.** / 0 dém. → `26 a.` |
| `B` | J1(E): Forêt(E:r1.p2), J2(R): Dépôt, J3(O): Rêve(case 6) | J1(E): Dépôt, J2(R): Forêt(O:r3.p2), J3(O): Forêt(E:r1.p2) | J1(E): Dépôt, J2(R): Forêt(O:r3.p2), J3(O): Forêt(O:r3.p2) **(⚡ J3(O): Forêt(E:r1.p2) -> Forêt(O:r3.p2))** | 3.1: Campement(Sabotage semé au sac) · Ouverture sac : Écaille (sans effet) · J2(R) Effet->Abatteuse(R:r2) | **-0 a.** / 0 dém. → `26 a.` |

#### Tour 5 — 🎯 TOUR CHARNIÈRE DE DIVERGENCE

- **Paravents tirés (communs aux régimes)** : J1(E): Sabotage (5,6) ; J2(R): Écaille Sabotage (6,6) ; J3(O): Sabotage (1,3)

| Régime | Poses `2.1` | Poses `2.2` Réflexion | Poses `2.2` Définitif (⚡ réajustements) | Résolution `3.1–5.2` (Projets, Ouverture, Actions) | Coupe / Démont. / Reste |
|---|---|---|---|---|---|
| `A` | J1(E): Dépôt, J2(R): Dépôt, J3(O): Lisière(G5#2) | J1(E): Forêt(E:r1.p2), J2(R): Lisière(G5#2), J3(O): Forêt(E:r1.p2) | J1(E): Forêt(E:r1.p2), J2(R): Lisière(G5#2), J3(O): Forêt(E:r1.p2) | 3.1: Rappel Repousse(G5#2), Campement(Sabotage semé au sac) · Ouverture sac : Abatteuse(E:r1) dés=(6,3)->rang 6 · J2(R) Croc->Forêt(E:r1.p5), J1(E) Sabotage->Abatteuse(O:r3) [Sabotage], J3(O) Sabotage->Abatteuse(O:r3) [Sabotage] | **-3 a.** / 0 dém. → `14 a.` |
| `C1-Public` | J1(E): Lisière(R9#5), J2(R): Rêve(case 5), J3(O): Lisière(R9#5) | J1(E): Forêt(E:r1.p2), J2(R): Forêt(R:r2.p2), J3(O): Forêt(R:r2.p3) | J1(E): Forêt(E:r1.p2), J2(R): Forêt(R:r2.p2), J3(O): Forêt(R:r2.p3) | 3.1: Rappel Repousse(R9#5) · Ouverture sac : Abatteuse(R:r2) [Altérée, sans jet] · J2(R) Croc->Forêt(E:r1.p5), J1(E) Sabotage->Abatteuse(R:r2) [Sabotage], J3(O) Sabotage->Abatteuse(O:r3) [Sabotage], J2(R) Effet->Bulldozer(O:r3) | **-0 a.** / 0 dém. → `26 a.` |
| `C2` | J1(E): Lisière(R9#5), J2(R): Rêve(case 5), J3(O): Lisière(R9#5) | J1(E): Forêt(E:r1.p2), J2(R): Forêt(R:r2.p2), J3(O): Forêt(R:r2.p3) | J1(E): Forêt(E:r1.p2), J2(R): Forêt(R:r2.p2), J3(O): Forêt(R:r2.p3) | 3.1: Rappel Repousse(R9#5) · Ouverture sac : Abatteuse(R:r2) [Altérée, sans jet] · J2(R) Croc->Forêt(E:r1.p5), J1(E) Sabotage->Abatteuse(R:r2) [Sabotage], J3(O) Sabotage->Abatteuse(O:r3) [Sabotage], J2(R) Effet->Bulldozer(O:r3) | **-0 a.** / 0 dém. → `26 a.` |
| `B` | J1(E): Rêve(case 6), J2(R): Rêve(case 2), J3(O): Forêt(O:r3.p5) | J1(E): Forêt(E:r1.p1), J2(R): Forêt(O:r3.p5), J3(O): Forêt(E:r1.p1) | J1(E): Forêt(E:r1.p1), J2(R): Forêt(O:r3.p5), J3(O): Forêt(E:r1.p1) | Ouverture sac : Abatteuse(R:r2) [Altérée, sans jet] · J2(R) Croc->Forêt(E:r1.p5), J1(E) Sabotage->Bulldozer(O:r3) [Sabotage], J3(O) Sabotage->Abatteuse(R:r2) [Sabotage], J1(E) Effet->Bulldozer(E:r1), J2(R) Effet->Abatteuse(O:r3) | **-0 a.** / 0 dém. → `26 a.` |

#### Tour 6

- **État & Paravents par régime** *(après divergence d'historique aux tours précédents)* :
  - `A` (11a fin tour) — Paravents : J1(E): Bulldozer(R:r2.p3) dés=(1,5)->rang 1 ; J2(R): Écaille Sabotage (6,4) ; J3(O): Sabotage (4,6)
  - `C1-Public` (26a fin tour) — Paravents : J1(E): Bulldozer(R:r2.p2) dés=(1,5)->rang 1 [Altérée] ; J2(R): Écaille Sabotage (6,4) ; J3(O): Sabotage (4,6)
  - `C2` (26a fin tour) — Paravents : J1(E): Bulldozer(R:r2.p2) dés=(1,5)->rang 1 [Altérée] ; J2(R): Écaille Sabotage (6,4) ; J3(O): Sabotage (4,6)
  - `B` (26a fin tour) — Paravents : J1(E): Bulldozer(R:r2.p2) dés=(1,5)->rang 1 [Altérée] ; J2(R): Écaille Sabotage (6,4) ; J3(O): Sabotage (4,6)

| Régime | Poses `2.1` | Poses `2.2` Réflexion | Poses `2.2` Définitif (⚡ réajustements) | Résolution `3.1–5.2` (Projets, Ouverture, Actions) | Coupe / Démont. / Reste |
|---|---|---|---|---|---|
| `A` | J1(E): Forêt(E:r1.p2), J2(R): Forêt(R:r2.p3), J3(O): Forêt(O:r3.p5) | J1(E): Forêt(E:r1.p2), J2(R): Forêt(R:r2.p3), J3(O): Forêt(R:r2.p3) | J1(E): Forêt(E:r1.p2), J2(R): Forêt(R:r2.p3), J3(O): Forêt(R:r2.p3) | Ouverture sac : Abatteuse(R:r2) dés=(5,6)->rang 6 · J2(R) Croc->Forêt(R:r2.p3), J3(O) Sabotage->Bulldozer(R:r2) [Sabotage] | **-3 a.** / 0 dém. → `11 a.` |
| `C1-Public` | J1(E): Rêve(case 4), J2(R): Lisière(G5#2), J3(O): Lisière(G5#2) | J1(E): Forêt(R:r2.p2), J2(R): Forêt(R:r2.p2), J3(O): Forêt(O:r3.p1) | J1(E): Forêt(R:r2.p2), J2(R): Forêt(R:r2.p2), J3(O): Forêt(O:r3.p1) | 3.1: Rappel Repousse(G5#2) · Ouverture sac : Abatteuse(R:r2) dés=(5,6)->rang 6 · J2(R) Croc->Forêt(R:r2.p5), J3(O) Sabotage->Abatteuse(E:r1) [Sabotage], J2(R) Effet->Bulldozer(O:r3) | **-0 a.** / 0 dém. → `26 a.` |
| `C2` | J1(E): Forêt(E:r1.p1), J2(R): Lisière(G5#2), J3(O): Rêve(case 4) | J1(E): Forêt(R:r2.p2), J2(R): Forêt(E:r1.p1), J3(O): Lisière(G5#2) | J1(E): Forêt(R:r2.p2), J2(R): Forêt(E:r1.p1), J3(O): Lisière(G5#2) | 3.1: Rappel Repousse(G5#2) · Ouverture sac : Abatteuse(R:r2) dés=(5,6)->rang 6 · J2(R) Croc->Forêt(R:r2.p5), J3(O) Sabotage->Abatteuse(E:r1) [Sabotage], J2(R) Effet->Bulldozer(O:r3) | **-0 a.** / 0 dém. → `26 a.` |
| `B` | J1(E): Rêve(case 1), J2(R): Lisière(G5#2), J3(O): Rêve(case 5) | J1(E): Lisière(G5#2), J2(R): Forêt(R:r2.p1), J3(O): Forêt(R:r2.p2) | J1(E): Lisière(G5#2), J2(R): Forêt(R:r2.p1), J3(O): Forêt(R:r2.p2) | 3.1: Rappel Repousse(G5#2) · Ouverture sac : Abatteuse(R:r2) dés=(5,6)->rang 6 · J2(R) Croc->Forêt(R:r2.p5), J3(O) Sabotage->Bulldozer(R:r2) [Sabotage], J2(R) Effet->Abatteuse(E:r1) | **-0 a.** / 0 dém. → `26 a.` |

#### Tour 7

- **État & Paravents par régime** *(après divergence d'historique aux tours précédents)* :
  - `A` (11a fin tour) — Paravents : J1(E): Abatteuse(E:r1.p4) dés=(4,4)->rang 4 ; J2(R): Écaille Sabotage (6,1) ; J3(O): Sabotage (1,6)
  - `C1-Public` (26a fin tour) — Paravents : J1(E): Abatteuse(E:r1.p3) dés=(4,4)->rang 4 [Altérée] ; J2(R): Écaille Sabotage (6,1) ; J3(O): Sabotage (1,6)
  - `C2` (26a fin tour) — Paravents : J1(E): Abatteuse(E:r1.p3) dés=(4,4)->rang 4 [Altérée] ; J2(R): Écaille Sabotage (6,1) ; J3(O): Sabotage (1,6)
  - `B` (26a fin tour) — Paravents : J1(E): Abatteuse(E:r1.p3) dés=(4,4)->rang 4 [Altérée] ; J2(R): Écaille Sabotage (6,1) ; J3(O): Sabotage (1,6)

| Régime | Poses `2.1` | Poses `2.2` Réflexion | Poses `2.2` Définitif (⚡ réajustements) | Résolution `3.1–5.2` (Projets, Ouverture, Actions) | Coupe / Démont. / Reste |
|---|---|---|---|---|---|
| `A` | J1(E): Forêt(E:r1.p2), J2(R): Lisière(G6#3), J3(O): Lisière(G6#3) | J1(E): Forêt(O:r3.p5), J2(R): Lisière(G10#1), J3(O): Lisière(G10#1) | J1(E): Forêt(O:r3.p5), J2(R): Lisière(G10#1), J3(O): Lisière(G10#1) | 3.1: Rappel Repousse(G10#1), Rappel Repousse(G6#3) · Ouverture sac : Bulldozer(O:r3) dés=(3,1)->rang 3 · J2(R) Croc->Forêt(E:r1.p5), J3(O) Sabotage->Abatteuse(R:r2) [Sabotage] | **-0 a.** / 0 dém. → `11 a.` |
| `C1-Public` | J1(E): Rêve(case 3), J2(R): Lisière(G6#3), J3(O): Lisière(G6#3) | J1(E): Forêt(E:r1.p3), J2(R): Lisière(G10#1), J3(O): Lisière(G10#1) | J1(E): Forêt(E:r1.p3), J2(R): Lisière(G10#1), J3(O): Lisière(G10#1) | 3.1: Rappel Repousse(G10#1), Rappel Repousse(G6#3) · Ouverture sac : Bulldozer(O:r3) [Altérée, sans jet] · J2(R) Croc->Forêt(R:r2.p5), J3(O) Sabotage->Abatteuse(R:r2) [Sabotage] | **-0 a.** / 0 dém. → `26 a.` |
| `C2` | J1(E): Forêt(E:r1.p3), J2(R): Lisière(G6#3), J3(O): Rêve(case 3) | J1(E): Lisière(G10#1), J2(R): Lisière(G10#1), J3(O): Lisière(G6#3) | J1(E): Lisière(G10#1), J2(R): Lisière(G10#1), J3(O): Lisière(G6#3) | 3.1: Rappel Repousse(G10#1), Rappel Repousse(G6#3) · Ouverture sac : Bulldozer(O:r3) [Altérée, sans jet] · J2(R) Croc->Forêt(R:r2.p5), J3(O) Sabotage->Abatteuse(R:r2) [Sabotage] | **-0 a.** / 0 dém. → `26 a.` |
| `B` | J1(E): Lisière(R9#5), J2(R): Rêve(case 5), J3(O): Lisière(R9#5) | J1(E): Lisière(G10#1), J2(R): Lisière(G6#3), J3(O): Lisière(G6#3) | J1(E): Lisière(G10#1), J2(R): Lisière(G6#3), J3(O): Lisière(G6#3) | 3.1: Rappel Repousse(G6#3), Rappel Repousse(R9#5) · Ouverture sac : Bulldozer(O:r3) [Altérée, sans jet] · J2(R) Croc->Forêt(R:r2.p5), J3(O) Sabotage->Abatteuse(E:r1) [Sabotage], J2(R) Effet->Bulldozer(R:r2) | **-0 a.** / 0 dém. → `26 a.` |

#### Tour 8

- **État & Paravents par régime** *(après divergence d'historique aux tours précédents)* :
  - `A` (11a fin tour) — Paravents : J1(E): Abatteuse(E:r1.p4) dés=(1,3)->rang 1 ; J2(R): Sabotage (6,1) ; J3(O): Bulldozer(E:r1.p2) dés=(2,5)->rang 2
  - `B` (26a fin tour) — Paravents : J1(E): Écaille Sabotage (1,3) ; J2(R): Abatteuse(E:r1.p2) dés=(6,1)->rang 1 ; J3(O): Sabotage (2,5)

| Régime | Poses `2.1` | Poses `2.2` Réflexion | Poses `2.2` Définitif (⚡ réajustements) | Résolution `3.1–5.2` (Projets, Ouverture, Actions) | Coupe / Démont. / Reste |
|---|---|---|---|---|---|
| `A` | J1(E): Lisière(G12#4), J2(R): Forêt(R:r2.p3), J3(O): Lisière(G12#4) | J1(E): Forêt(E:r1.p2), J2(R): Forêt(R:r2.p4), J3(O): Forêt(O:r3.p5) | J1(E): Forêt(E:r1.p2), J2(R): Forêt(R:r2.p4), J3(O): Forêt(O:r3.p5) | 3.1: Construction(G12#4) · Ouverture sac : Bulldozer(R:r2) dés=(5,6)->rang 6 · J2(R) Sabotage->Bulldozer(O:r3) [Sabotage] | **-0 a.** / 0 dém. → `11 a.` |
| `C1-Public` | *(partie déjà conclue)* | — | — | — | — |
| `C2` | *(partie déjà conclue)* | — | — | — | — |
| `B` | J1(E): Forêt(E:r1.p2), J2(R): Rêve(case 4), J3(O): Forêt(O:r3.p4) | J1(E): Forêt(O:r3.p4), J2(R): Forêt(E:r1.p4), J3(O): Forêt(O:r3.p1) | J1(E): Forêt(O:r3.p4), J2(R): Forêt(E:r1.p4), J3(O): Forêt(O:r3.p1) | Ouverture sac : Bulldozer(R:r2) [Altérée, sans jet] · J2(R) Croc->Forêt(R:r2.p5), J3(O) Sabotage->Abatteuse(O:r3) [Sabotage], J2(R) Effet->Bulldozer(E:r1) | **-0 a.** / 0 dém. → `26 a.` |

---

## Cas 4 — Faible emprise des paravents

> Même l'écart B - A reste faible malgré de vraies attaques en cours de partie : les menaces publiques, pièges ou étouffements gouvernent déjà les poses.

- **Identifiant du tirage** : `etude_coordination_paravent_v7_4__twin04_N5-HEMIO_r909` | **Cercle** : `N5-HEMIO` (5 joueurs : J1:H — J2:E — J3:M — J4:I — J5:O · dotation initiale `55` arbres) | **Graine** : `seed=20261204, rep=909`

### Bilan final comparé sur ce même tirage

| Régime | Arbres sauvés | Taux de survie | Écart vs `A` | Fin de partie | Tour de clôture |
|---|---:|---:|---:|---|---:|
| **`A`** | `41 / 55` | **74.55 %** | +0.00 pts | Tour 8 atteint | `T8` |
| **`C1-Public`** | `41 / 55` | **74.55 %** | +0.00 pts | Tour 8 atteint | `T8` |
| **`C2`** | `41 / 55` | **74.55 %** | +0.00 pts | Tour 8 atteint | `T8` |
| **`B`** | `41 / 55` | **74.55 %** | +0.00 pts | Tour 8 atteint | `T8` |

### Chronique pas à pas (Tour par Tour sous `A`, `C1-Public`, `C2`, `B`)

#### Tour 1 — 🎯 TOUR CHARNIÈRE DE DIVERGENCE

- **Plateau commun début `T1`** : 55 arbres (r1(H): 11a [Ab@p3 Bu@p2] · r2(E): 11a [Ab@p3 Bu@p2] · r3(M): 11a [Ab@p3 Bu@p2] · r4(I): 11a [Ab@p3 Bu@p2] · r5(O): 11a [Ab@p3 Bu@p2]) | Campement=3 Sab.
- **Paravents tirés (communs aux régimes)** : J1(H): Abatteuse(E:r2.p3) dés=(5,2)->rang 2 ; J2(E): Bulldozer(M:r3.p2) dés=(1,3)->rang 1 ; J3(M): Le Patron (1,4) ; J4(I): Bulldozer(O:r5.p2) dés=(3,6)->rang 3 ; J5(O): Abatteuse(H:r1.p3) dés=(2,3)->rang 2

| Régime | Poses `2.1` | Poses `2.2` Réflexion | Poses `2.2` Définitif (⚡ réajustements) | Résolution `3.1–5.2` (Projets, Ouverture, Actions) | Coupe / Démont. / Reste |
|---|---|---|---|---|---|
| `A` | J1(H): Lisière(R1#0), J2(E): Lisière(R1#0), J3(M): Lisière(G13#4), J4(I): Lisière(G13#4), J5(O): Lisière(R5#9) | J1(H): Lisière(R5#9), J2(E): Lisière(R7#2), J3(M): Lisière(R7#2), J4(I): Lisière(R2#1), J5(O): Lisière(R2#1) | J1(H): Lisière(R5#9), J2(E): Lisière(R7#2), J3(M): Lisière(R7#2), J4(I): Lisière(R2#1), J5(O): Lisière(R2#1) | 3.1: Construction(R1#0), Construction(R2#1), Construction(R7#2), Construction(G13#4), Construction(R5#9) | **-8 a.** / 1 dém. → `47 a.` |
| `C1-Public` | J1(H): Lisière(R1#0), J2(E): Lisière(R1#0), J3(M): Lisière(G13#4), J4(I): Lisière(G13#4), J5(O): Lisière(R5#9) | J1(H): Lisière(R5#9), J2(E): Lisière(R7#2), J3(M): Lisière(R7#2), J4(I): Lisière(R2#1), J5(O): Lisière(R2#1) | J1(H): Lisière(R5#9), J2(E): Lisière(R7#2), J3(M): Lisière(R7#2), J4(I): Lisière(R2#1), J5(O): Lisière(R2#1) | 3.1: Construction(R1#0), Construction(R2#1), Construction(R7#2), Construction(G13#4), Construction(R5#9) | **-8 a.** / 1 dém. → `47 a.` |
| `C2` | J1(H): Lisière(R2#1), J2(E): Lisière(R7#2), J3(M): Lisière(R7#2), J4(I): Lisière(G13#4), J5(O): Lisière(R5#9) | J1(H): Lisière(R1#0), J2(E): Lisière(R5#9), J3(M): Lisière(G13#4), J4(I): Lisière(R2#1), J5(O): Lisière(R1#0) | J1(H): Lisière(R1#0), J2(E): Lisière(R5#9), J3(M): Lisière(G13#4), J4(I): Lisière(R2#1), J5(O): Lisière(R1#0) | 3.1: Construction(R1#0), Construction(R2#1), Construction(R7#2), Construction(G13#4), Construction(R5#9) | **-8 a.** / 1 dém. → `47 a.` |
| `B` | J1(H): Lisière(R2#1), J2(E): Lisière(R7#2), J3(M): Lisière(R7#2), J4(I): Lisière(G13#4), J5(O): Lisière(R5#9) | J1(H): Lisière(G13#4), J2(E): Lisière(R1#0), J3(M): Lisière(R2#1), J4(I): Lisière(R1#0), J5(O): Lisière(R5#9) | J1(H): Lisière(G13#4), J2(E): Lisière(R1#0), J3(M): Lisière(R2#1), J4(I): Lisière(R1#0), J5(O): Lisière(R5#9) | 3.1: Construction(R1#0), Construction(R2#1), Construction(R7#2), Construction(G13#4), Construction(R5#9) | **-8 a.** / 1 dém. → `47 a.` |

#### Tour 2

- **Plateau commun début `T2`** : 47 arbres (r1(H): 9a [Ab@p3(1R/0B) Bu@p2] · r2(E): 9a [Ab@p3(1R/0B) Bu@p2] · r3(M): 9a [Ab@p2 Bu@p2(1R/0B)] · r4(I): 10a [Ab@p3 Bu@p3] · r5(O): 10a [Ab@p3 Bu@p3(1R/0B)]) | Campement=3 Sab. | Fumée=[rang 3:R2, rang 4:R7, rang 5:R5, rang 6:R1]
- **Paravents tirés (communs aux régimes)** : J1(H): Sabotage (3,1) ; J2(E): Bulldozer(E:r2.p2) dés=(4,2)->rang 2 ; J3(M): Abatteuse(O:r5.p3) dés=(1,1)->rang 1 ; J4(I): Bulldozer(O:r5.p3) dés=(1,4)->rang 1 ; J5(O): Bulldozer(I:r4.p3) dés=(3,3)->rang 3

| Régime | Poses `2.1` | Poses `2.2` Réflexion | Poses `2.2` Définitif (⚡ réajustements) | Résolution `3.1–5.2` (Projets, Ouverture, Actions) | Coupe / Démont. / Reste |
|---|---|---|---|---|---|
| `A` | J1(H): Lisière(G11#8), J2(E): Lisière(G8#3), J3(M): Lisière(G13#4), J4(I): Lisière(G13#4), J5(O): Lisière(G11#8) | J1(H): Lisière(M3#6), J2(E): Lisière(M1#5), J3(M): Lisière(M1#5), J4(I): Lisière(M3#6), J5(O): Lisière(G8#3) | J1(H): Lisière(M3#6), J2(E): Lisière(M1#5), J3(M): Lisière(M1#5), J4(I): Lisière(M3#6), J5(O): Lisière(G8#3) | 3.1: Construction(G8#3), Construction(G13#4), Construction(M1#5), Construction(M3#6), Construction(G11#8) · Ouverture sac : Bulldozer(H:r1) dés=(5,4)->rang 5 · J1(H) Sabotage->Bulldozer(E:r2) [Sabotage], J5(O) Effet->Bulldozer(O:r5) | **-3 a.** / 0 dém. → `44 a.` |
| `C1-Public` | J1(H): Lisière(G11#8), J2(E): Forêt(E:r2.p1), J3(M): Lisière(G13#4), J4(I): Lisière(G13#4), J5(O): Rêve(case 3) | J1(H): Lisière(M1#5), J2(E): Lisière(M3#6), J3(M): Lisière(G11#8), J4(I): Lisière(G8#3), J5(O): Lisière(G8#3) | J1(H): Lisière(M1#5), J2(E): Lisière(M1#5), J3(M): Lisière(G11#8), J4(I): Lisière(G8#3), J5(O): Lisière(G8#3) **(⚡ J2(E): Lisière(M3#6) -> Lisière(M1#5))** | 3.1: Construction(G8#3), Construction(G13#4), Construction(M1#5), Construction(G11#8) · Ouverture sac : Bulldozer(H:r1) dés=(5,4)->rang 5 · J1(H) Sabotage->Bulldozer(E:r2) [Sabotage], J5(O) Effet->Bulldozer(H:r1), J2(E) Effet->Abatteuse(E:r2), J3(M) Effet->Bulldozer(M:r3), J3(M) Effet->Bulldozer(M:r3) | **-3 a.** / 0 dém. → `44 a.` |
| `C2` | J1(H): Lisière(G11#8), J2(E): Forêt(E:r2.p1), J3(M): Lisière(G13#4), J4(I): Lisière(G13#4), J5(O): Rêve(case 3) | J1(H): Lisière(G8#3), J2(E): Lisière(M1#5), J3(M): Lisière(G11#8), J4(I): Lisière(G8#3), J5(O): Lisière(M3#6) | J1(H): Lisière(G8#3), J2(E): Lisière(M3#6), J3(M): Lisière(G11#8), J4(I): Lisière(G8#3), J5(O): Lisière(M3#6) **(⚡ J2(E): Lisière(M1#5) -> Lisière(M3#6))** | 3.1: Construction(G8#3), Construction(G13#4), Construction(M3#6), Construction(G11#8) · Ouverture sac : Bulldozer(H:r1) dés=(5,4)->rang 5 · J1(H) Sabotage->Bulldozer(E:r2) [Sabotage], J5(O) Effet->Bulldozer(H:r1), J2(E) Effet->Abatteuse(E:r2), J3(M) Effet->Bulldozer(M:r3), J3(M) Effet->Bulldozer(M:r3) | **-3 a.** / 0 dém. → `44 a.` |
| `B` | J1(H): Lisière(G11#8), J2(E): Forêt(E:r2.p1), J3(M): Lisière(G13#4), J4(I): Rêve(case 3), J5(O): Forêt(O:r5.p3) | J1(H): Lisière(G13#4), J2(E): Lisière(G8#3), J3(M): Lisière(G11#8), J4(I): Lisière(M3#6), J5(O): Forêt(O:r5.p3) | J1(H): Lisière(G13#4), J2(E): Lisière(G8#3), J3(M): Lisière(G11#8), J4(I): Lisière(G8#3), J5(O): Forêt(O:r5.p3) **(⚡ J4(I): Lisière(M3#6) -> Lisière(G8#3))** | 3.1: Construction(G8#3), Construction(G13#4), Construction(G11#8) · Ouverture sac : Bulldozer(H:r1) dés=(5,4)->rang 5 · J1(H) Sabotage->Bulldozer(E:r2) [Sabotage], J5(O) Effet->Bulldozer(H:r1), J2(E) Effet->Abatteuse(E:r2), J3(M) Effet->Bulldozer(M:r3), J3(M) Effet->Bulldozer(M:r3) | **-2 a.** / 0 dém. → `45 a.` |

#### Tour 3

- **État & Paravents par régime** *(après divergence d'historique aux tours précédents)* :
  - `A` (40a fin tour) — Paravents : J1(H): Bulldozer(O:r5.p2) dés=(3,6)->rang 3 ; J2(E): Bulldozer(I:r4.p4) dés=(1,3)->rang 1 ; J3(M): Bulldozer(E:r2.p1) dés=(1,2)->rang 1 ; J4(I): Abatteuse(H:r1.p3) dés=(6,3)->rang 3 ; J5(O): Abatteuse(O:r5.p2) dés=(5,2)->rang 5
  - `C1-Public` (40a fin tour) — Paravents : J1(H): Bulldozer(O:r5.p3) dés=(3,6)->rang 3 ; J2(E): Bulldozer(I:r4.p4) dés=(1,3)->rang 1 ; J3(M): Bulldozer(E:r2.p1) dés=(1,2)->rang 1 ; J4(I): Abatteuse(H:r1.p3) dés=(6,3)->rang 3 ; J5(O): Abatteuse(O:r5.p3) dés=(5,2)->rang 5
  - `C2` (40a fin tour) — Paravents : J1(H): Bulldozer(O:r5.p3) dés=(3,6)->rang 3 ; J2(E): Bulldozer(I:r4.p4) dés=(1,3)->rang 1 ; J3(M): Bulldozer(E:r2.p1) dés=(1,2)->rang 1 ; J4(I): Abatteuse(H:r1.p3) dés=(6,3)->rang 3 ; J5(O): Abatteuse(O:r5.p3) dés=(5,2)->rang 5
  - `B` (41a fin tour) — Paravents : J1(H): Bulldozer(O:r5.p3) dés=(3,6)->rang 3 ; J2(E): Bulldozer(I:r4.p4) dés=(1,3)->rang 1 ; J3(M): Bulldozer(E:r2.p1) dés=(1,2)->rang 1 ; J4(I): Abatteuse(H:r1.p3) dés=(6,3)->rang 3 ; J5(O): Abatteuse(O:r5.p3) dés=(5,2)->rang 5

| Régime | Poses `2.1` | Poses `2.2` Réflexion | Poses `2.2` Définitif (⚡ réajustements) | Résolution `3.1–5.2` (Projets, Ouverture, Actions) | Coupe / Démont. / Reste |
|---|---|---|---|---|---|
| `A` | J1(H): Dépôt, J2(E): Forêt(E:r2.p1), J3(M): Forêt(M:r3.p4), J4(I): Dépôt, J5(O): Forêt(O:r5.p5) | J1(H): Forêt(M:r3.p1), J2(E): Lisière(G15#7), J3(M): Forêt(M:r3.p4), J4(I): Lisière(G15#7), J5(O): Forêt(O:r5.p5) | J1(H): Rêve(case 3), J2(E): Lisière(G15#7), J3(M): Forêt(M:r3.p4), J4(I): Lisière(G15#7), J5(O): Forêt(O:r5.p5) **(⚡ J1(H): Forêt(M:r3.p1) -> Rêve(case 3))** | 3.1: Construction(G15#7), Campement(Sabotage semé au sac) · Ouverture sac : Sabotage (sans effet) · J2(E) Effet->Bulldozer(I:r4), J3(M) Effet->Bulldozer(M:r3) | **-4 a.** / 0 dém. → `40 a.` |
| `C1-Public` | J1(H): Forêt(M:r3.p5), J2(E): Rêve(case 1), J3(M): Rêve(case 1), J4(I): Lisière(M3#6), J5(O): Rêve(case 5) | J1(H): Dépôt, J2(E): Lisière(G15#7), J3(M): Lisière(M3#6), J4(I): Lisière(G15#7), J5(O): Dépôt | J1(H): Dépôt, J2(E): Lisière(G15#7), J3(M): Lisière(M3#6), J4(I): Lisière(G15#7), J5(O): Dépôt | 3.1: Construction(M3#6), Construction(G15#7), Campement(Sabotage semé au sac) · Ouverture sac : Sabotage (sans effet) · J2(E) Effet->Bulldozer(I:r4), J3(M) Effet->Bulldozer(M:r3) | **-4 a.** / 0 dém. → `40 a.` |
| `C2` | J1(H): Forêt(O:r5.p5), J2(E): Rêve(case 1), J3(M): Rêve(case 1), J4(I): Lisière(M1#5), J5(O): Rêve(case 5) | J1(H): Lisière(M1#5), J2(E): Dépôt, J3(M): Lisière(G15#7), J4(I): Lisière(G15#7), J5(O): Dépôt | J1(H): Lisière(M1#5), J2(E): Dépôt, J3(M): Lisière(G15#7), J4(I): Lisière(G15#7), J5(O): Dépôt | 3.1: Construction(M1#5), Construction(G15#7), Campement(Sabotage semé au sac) · Ouverture sac : Sabotage (sans effet) · J2(E) Effet->Bulldozer(I:r4), J3(M) Effet->Bulldozer(M:r3) | **-4 a.** / 0 dém. → `40 a.` |
| `B` | J1(H): Rêve(case 5), J2(E): Dépôt, J3(M): Dépôt, J4(I): Rêve(case 1), J5(O): Rêve(case 1) | J1(H): Lisière(G15#7), J2(E): Lisière(M3#6), J3(M): Lisière(M1#5), J4(I): Lisière(M1#5), J5(O): Lisière(M3#6) | J1(H): Lisière(G15#7), J2(E): Lisière(M3#6), J3(M): Lisière(M1#5), J4(I): Lisière(M1#5), J5(O): Lisière(M3#6) | 3.1: Construction(M1#5), Construction(M3#6), Campement(Sabotage semé au sac) · Ouverture sac : Sabotage (sans effet) · J2(E) Effet->Bulldozer(I:r4), J3(M) Effet->Bulldozer(M:r3) | **-4 a.** / 0 dém. → `41 a.` |

#### Tour 4

- **État & Paravents par régime** *(après divergence d'historique aux tours précédents)* :
  - `A` (38a fin tour) — Paravents : J1(H): Sabotage (4,6) ; J2(E): Abatteuse(M:r3.p2) dés=(6,5)->rang 5 ; J3(M): Bulldozer(E:r2.p1) dés=(6,5)->rang 5 ; J4(I): Bulldozer(O:r5.p2) dés=(1,1)->rang 1 ; J5(O): Abatteuse(I:r4.p3) dés=(1,5)->rang 5
  - `C1-Public` (38a fin tour) — Paravents : J1(H): Sabotage (4,6) ; J2(E): Bulldozer(E:r2.p1) dés=(6,5)->rang 5 ; J3(M): Bulldozer(O:r5.p4) dés=(6,5)->rang 5 ; J4(I): Abatteuse(M:r3.p2) dés=(1,1)->rang 1 [Altérée] ; J5(O): Abatteuse(I:r4.p3) dés=(1,5)->rang 5
  - `C2` (38a fin tour) — Paravents : J1(H): Sabotage (4,6) ; J2(E): Bulldozer(O:r5.p3) dés=(6,5)->rang 5 ; J3(M): Bulldozer(E:r2.p2) dés=(6,5)->rang 5 ; J4(I): Abatteuse(M:r3.p2) dés=(1,1)->rang 1 [Altérée] ; J5(O): Abatteuse(I:r4.p3) dés=(1,5)->rang 5
  - `B` (40a fin tour) — Paravents : J1(H): Sabotage (4,6) ; J2(E): Bulldozer(E:r2.p1) dés=(6,5)->rang 5 ; J3(M): Bulldozer(O:r5.p4) dés=(6,5)->rang 5 ; J4(I): Abatteuse(M:r3.p2) dés=(1,1)->rang 1 [Altérée] ; J5(O): Abatteuse(I:r4.p3) dés=(1,5)->rang 1

| Régime | Poses `2.1` | Poses `2.2` Réflexion | Poses `2.2` Définitif (⚡ réajustements) | Résolution `3.1–5.2` (Projets, Ouverture, Actions) | Coupe / Démont. / Reste |
|---|---|---|---|---|---|
| `A` | J1(H): Dépôt, J2(E): Lisière(R2#1), J3(M): Forêt(M:r3.p4), J4(I): Forêt(I:r4.p3), J5(O): Forêt(O:r5.p4) | J1(H): Forêt(O:r5.p2), J2(E): Forêt(M:r3.p1), J3(M): Forêt(O:r5.p2), J4(I): Lisière(R2#1), J5(O): Forêt(I:r4.p3) | J1(H): Forêt(O:r5.p2), J2(E): Forêt(M:r3.p1), J3(M): Forêt(O:r5.p2), J4(I): Lisière(R2#1), J5(O): Forêt(I:r4.p3) | 3.1: Rappel Repousse(R2#1), Campement(Sabotage semé au sac) · Ouverture sac : Abatteuse(E:r2) dés=(1,2)->rang 2 · J1(H) Sabotage->Bulldozer(E:r2) [Sabotage], J5(O) Effet->Abatteuse(H:r1) | **-2 a.** / 0 dém. → `38 a.` |
| `C1-Public` | J1(H): Dépôt, J2(E): Lisière(R2#1), J3(M): Rêve(case 5), J4(I): Rêve(case 2), J5(O): Rêve(case 5) | J1(H): Forêt(O:r5.p4), J2(E): Lisière(G11#8), J3(M): Rêve(case 6), J4(I): Lisière(R2#1), J5(O): Forêt(M:r3.p5) | J1(H): Forêt(O:r5.p4), J2(E): Forêt(M:r3.p5), J3(M): Rêve(case 6), J4(I): Lisière(R2#1), J5(O): Forêt(M:r3.p5) **(⚡ J2(E): Lisière(G11#8) -> Forêt(M:r3.p5))** | 3.1: Rappel Repousse(R2#1), Campement(Sabotage semé au sac) · Ouverture sac : Abatteuse(E:r2) [Altérée, sans jet] · J1(H) Sabotage->Bulldozer(O:r5) [Sabotage], J5(O) Effet->Abatteuse(H:r1), J3(M) Effet->Bulldozer(M:r3), J1(H) Effet->Abatteuse(O:r5) | **-2 a.** / 0 dém. → `38 a.` |
| `C2` | J1(H): Dépôt, J2(E): Rêve(case 5), J3(M): Forêt(M:r3.p4), J4(I): Rêve(case 1), J5(O): Rêve(case 5) | J1(H): Forêt(O:r5.p4), J2(E): Rêve(case 6), J3(M): Forêt(O:r5.p4), J4(I): Rêve(case 2), J5(O): Lisière(G11#8) | J1(H): Forêt(O:r5.p4), J2(E): Rêve(case 6), J3(M): Forêt(O:r5.p4), J4(I): Rêve(case 2), J5(O): Forêt(M:r3.p4) **(⚡ J5(O): Lisière(G11#8) -> Forêt(M:r3.p4))** | 3.1: Campement(Sabotage semé au sac) · Ouverture sac : Abatteuse(E:r2) [Altérée, sans jet] · J1(H) Sabotage->Bulldozer(O:r5) [Sabotage], J5(O) Effet->Abatteuse(H:r1), J2(E) Effet->Abatteuse(H:r1), J1(H) Effet->Abatteuse(E:r2) | **-2 a.** / 0 dém. → `38 a.` |
| `B` | J1(H): Forêt(M:r3.p4), J2(E): Dépôt, J3(M): Dépôt, J4(I): Forêt(I:r4.p5), J5(O): Rêve(case 1) | J1(H): Lisière(G8#3), J2(E): Forêt(I:r4.p5), J3(M): Lisière(G15#7), J4(I): Forêt(M:r3.p4), J5(O): Lisière(G15#7) | J1(H): Lisière(G8#3), J2(E): Lisière(G8#3), J3(M): Lisière(G15#7), J4(I): Forêt(M:r3.p4), J5(O): Lisière(G15#7) **(⚡ J2(E): Forêt(I:r4.p5) -> Lisière(G8#3))** | 3.1: Rappel Repousse(G8#3), Construction(G15#7), Campement(Sabotage semé au sac) · Ouverture sac : Abatteuse(E:r2) [Altérée, sans jet] · J1(H) Sabotage->Bulldozer(O:r5) [Sabotage], J5(O) Effet->Bulldozer(H:r1), J2(E) Effet->Abatteuse(H:r1) | **-1 a.** / 0 dém. → `40 a.` |

#### Tour 5

- **État & Paravents par régime** *(après divergence d'historique aux tours précédents)* :
  - `A` (38a fin tour) — Paravents : J1(H): Le Patron (3,2) ; J2(E): Abatteuse(M:r3.p2) dés=(2,2)->rang 2 ; J3(M): Sabotage (2,6) ; J4(I): Bulldozer(M:r3.p2) dés=(4,3)->rang 3 [Altérée] ; J5(O): Bulldozer(H:r1.p2) dés=(6,1)->rang 6
  - `C1-Public` (38a fin tour) — Paravents : J1(H): Le Patron (3,2) ; J2(E): Abatteuse(M:r3.p1) dés=(2,2)->rang 2 [Altérée] ; J3(M): Sabotage (2,6) ; J4(I): Bulldozer(M:r3.p2) dés=(4,3)->rang 3 [Altérée] ; J5(O): Bulldozer(H:r1.p2) dés=(6,1)->rang 1
  - `C2` (38a fin tour) — Paravents : J1(H): Le Patron (3,2) ; J2(E): Sabotage (2,2) ; J3(M): Abatteuse(M:r3.p1) dés=(2,6)->rang 2 [Altérée] ; J4(I): Bulldozer(M:r3.p2) dés=(4,3)->rang 3 [Altérée] ; J5(O): Bulldozer(H:r1.p2) dés=(6,1)->rang 1
  - `B` (40a fin tour) — Paravents : J1(H): Le Patron (3,2) ; J2(E): Sabotage (2,2) ; J3(M): Bulldozer(M:r3.p2) dés=(2,6)->rang 2 [Altérée] ; J4(I): Abatteuse(M:r3.p1) dés=(4,3)->rang 3 ; J5(O): Bulldozer(H:r1.p2) dés=(6,1)->rang 1

| Régime | Poses `2.1` | Poses `2.2` Réflexion | Poses `2.2` Définitif (⚡ réajustements) | Résolution `3.1–5.2` (Projets, Ouverture, Actions) | Coupe / Démont. / Reste |
|---|---|---|---|---|---|
| `A` | J1(H): Forêt(E:r2.p4), J2(E): Forêt(E:r2.p4), J3(M): Forêt(M:r3.p4), J4(I): Forêt(I:r4.p3), J5(O): Dépôt | J1(H): Forêt(H:r1.p2), J2(E): Forêt(H:r1.p2), J3(M): Forêt(M:r3.p1), J4(I): Forêt(I:r4.p3), J5(O): Forêt(E:r2.p1) | J1(H): Rêve(case 3), J2(E): Forêt(H:r1.p2), J3(M): Forêt(M:r3.p1), J4(I): Rêve(case 3), J5(O): Forêt(E:r2.p1) **(⚡ J1(H): Forêt(H:r1.p2) -> Rêve(case 3); J4(I): Forêt(I:r4.p3) -> Rêve(case 3))** | 3.1: Campement(Sabotage semé au sac) · Le Patron Cas A sur J1(H) : 1 machine(s) extraite(s) ; Ouverture sac : Bulldozer(I:r4) [Altérée, sans jet] · J3(M) Sabotage->Bulldozer(M:r3) [Sabotage], J5(O) Effet->Abatteuse(O:r5), J3(M) Effet->Abatteuse(M:r3) | **-0 a.** / 0 dém. → `38 a.` |
| `C1-Public` | J1(H): Dépôt, J2(E): Rêve(case 5), J3(M): Forêt(M:r3.p5), J4(I): Rêve(case 2), J5(O): Rêve(case 1) | J1(H): Lisière(G8#3), J2(E): Forêt(E:r2.p1), J3(M): Forêt(O:r5.p5), J4(I): Forêt(O:r5.p5), J5(O): Lisière(G8#3) | J1(H): Lisière(G8#3), J2(E): Forêt(E:r2.p1), J3(M): Forêt(O:r5.p5), J4(I): Forêt(O:r5.p5), J5(O): Lisière(G8#3) | 3.1: Rappel Repousse(G8#3), Campement(Sabotage semé au sac) · Le Patron Cas A sur J1(H) : 1 machine(s) extraite(s) ; Ouverture sac : Bulldozer(I:r4) [Altérée, sans jet] · J3(M) Sabotage->Bulldozer(M:r3) [Sabotage], J5(O) Effet->Bulldozer(H:r1), J1(H) Effet->Bulldozer(O:r5) | **-0 a.** / 0 dém. → `38 a.` |
| `C2` | J1(H): Forêt(M:r3.p4), J2(E): Dépôt, J3(M): Rêve(case 5), J4(I): Rêve(case 3), J5(O): Rêve(case 1) | J1(H): Rêve(case 2), J2(E): Forêt(O:r5.p5), J3(M): Lisière(G8#3), J4(I): Lisière(G11#8), J5(O): Lisière(G11#8) | J1(H): Rêve(case 2), J2(E): Forêt(O:r5.p5), J3(M): Lisière(G8#3), J4(I): Lisière(G11#8), J5(O): Lisière(G11#8) | 3.1: Rappel Repousse(G11#8), Campement(Sabotage semé au sac) · Le Patron Cas A sur J1(H) : 1 machine(s) extraite(s) ; Ouverture sac : Bulldozer(I:r4) [Altérée, sans jet] · J2(E) Sabotage->Abatteuse(H:r1) [Sabotage], J2(E) Effet->Abatteuse(H:r1), J3(M) Effet->Bulldozer(M:r3), J3(M) Effet->Bulldozer(M:r3) | **-0 a.** / 0 dém. → `38 a.` |
| `B` | J1(H): Forêt(M:r3.p4), J2(E): Dépôt, J3(M): Rêve(case 6), J4(I): Rêve(case 3), J5(O): Rêve(case 1) | J1(H): Forêt(O:r5.p5), J2(E): Lisière(G15#7), J3(M): Lisière(G11#8), J4(I): Forêt(O:r5.p5), J5(O): Lisière(G11#8) | J1(H): Lisière(G15#7), J2(E): Lisière(G15#7), J3(M): Lisière(G11#8), J4(I): Forêt(O:r5.p5), J5(O): Lisière(G11#8) **(⚡ J1(H): Forêt(O:r5.p5) -> Lisière(G15#7))** | 3.1: Rappel Repousse(G15#7), Rappel Repousse(G11#8), Campement(Sabotage semé au sac) · Le Patron Cas A sur J1(H) : 1 machine(s) extraite(s) ; Ouverture sac : Bulldozer(I:r4) [Altérée, sans jet] · J2(E) Sabotage->Abatteuse(H:r1) [Sabotage], J2(E) Effet->Bulldozer(O:r5) | **-0 a.** / 0 dém. → `40 a.` |

#### Tour 6

- **État & Paravents par régime** *(après divergence d'historique aux tours précédents)* :
  - `A` (37a fin tour) — Paravents : J1(H): Sabotage (3,6) ; J2(E): Bulldozer(M:r3.p1) dés=(4,4)->rang 4 ; J3(M): Abatteuse(E:r2.p3) dés=(3,4)->rang 3 [Altérée] ; J4(I): Bulldozer(I:r4.p3) dés=(2,1)->rang 1 ; J5(O): Abatteuse(H:r1.p2) dés=(5,2)->rang 2
  - `C1-Public` (36a fin tour) — Paravents : J1(H): Sabotage (3,6) ; J2(E): Bulldozer(M:r3.p1) dés=(4,4)->rang 4 ; J3(M): Abatteuse(E:r2.p2) dés=(3,4)->rang 3 ; J4(I): Bulldozer(I:r4.p3) dés=(2,1)->rang 1 ; J5(O): Abatteuse(H:r1.p3) dés=(5,2)->rang 2 [Altérée]
  - `C2` (38a fin tour) — Paravents : J1(H): Sabotage (3,6) ; J2(E): Abatteuse(E:r2.p2) dés=(4,4)->rang 4 [Altérée] ; J3(M): Bulldozer(M:r3.p1) dés=(3,4)->rang 3 [Altérée] ; J4(I): Bulldozer(I:r4.p3) dés=(2,1)->rang 1 [Altérée] ; J5(O): Bulldozer(O:r5.p3) dés=(5,2)->rang 5
  - `B` (38a fin tour) — Paravents : J1(H): Sabotage (3,6) ; J2(E): Abatteuse(E:r2.p2) dés=(4,4)->rang 4 ; J3(M): Bulldozer(I:r4.p3) dés=(3,4)->rang 3 ; J4(I): Bulldozer(M:r3.p1) dés=(2,1)->rang 1 ; J5(O): Abatteuse(H:r1.p3) dés=(5,2)->rang 5

| Régime | Poses `2.1` | Poses `2.2` Réflexion | Poses `2.2` Définitif (⚡ réajustements) | Résolution `3.1–5.2` (Projets, Ouverture, Actions) | Coupe / Démont. / Reste |
|---|---|---|---|---|---|
| `A` | J1(H): Forêt(H:r1.p4), J2(E): Lisière(R7#2), J3(M): Forêt(M:r3.p4), J4(I): Forêt(I:r4.p2), J5(O): Lisière(G11#8) | J1(H): Forêt(E:r2.p1), J2(E): Lisière(R7#2), J3(M): Forêt(I:r4.p2), J4(I): Forêt(I:r4.p2), J5(O): Lisière(G11#8) | J1(H): Forêt(E:r2.p1), J2(E): Lisière(R7#2), J3(M): Forêt(I:r4.p2), J4(I): Forêt(I:r4.p2), J5(O): Lisière(G11#8) | 3.1: Rappel Repousse(R7#2), Rappel Repousse(G11#8) · Ouverture sac : Sabotage (sans effet) · J1(H) Sabotage->Abatteuse(E:r2) [Sabotage] | **-1 a.** / 0 dém. → `37 a.` |
| `C1-Public` | J1(H): Forêt(M:r3.p5), J2(E): Rêve(case 4), J3(M): Rêve(case 3), J4(I): Rêve(case 1), J5(O): Rêve(case 3) | J1(H): Lisière(G13#4), J2(E): Forêt(H:r1.p5), J3(M): Lisière(G13#4), J4(I): Lisière(G11#8), J5(O): Lisière(G11#8) | J1(H): Lisière(G13#4), J2(E): Forêt(H:r1.p5), J3(M): Lisière(G13#4), J4(I): Lisière(G11#8), J5(O): Lisière(G11#8) | 3.1: Rappel Repousse(G13#4), Rappel Repousse(G11#8) · Ouverture sac : Sabotage (sans effet) · J1(H) Sabotage->Abatteuse(H:r1) [Sabotage], J1(H) Effet->Abatteuse(E:r2) | **-2 a.** / 0 dém. → `36 a.` |
| `C2` | J1(H): Forêt(M:r3.p4), J2(E): Rêve(case 2), J3(M): Rêve(case 4), J4(I): Rêve(case 1), J5(O): Rêve(case 5) | J1(H): Forêt(O:r5.p4), J2(E): Rêve(case 4), J3(M): Lisière(G8#3), J4(I): Lisière(G13#4), J5(O): Lisière(G8#3) | J1(H): Forêt(O:r5.p4), J2(E): Rêve(case 4), J3(M): Lisière(G8#3), J4(I): Lisière(G13#4), J5(O): Lisière(G8#3) | 3.1: Rappel Repousse(G8#3) · Ouverture sac : Sabotage (sans effet) · J1(H) Sabotage->Abatteuse(E:r2) [Sabotage], J2(E) Effet->Abatteuse(I:r4) | **-0 a.** / 0 dém. → `38 a.` |
| `B` | J1(H): Forêt(M:r3.p4), J2(E): Rêve(case 5), J3(M): Rêve(case 4), J4(I): Rêve(case 1), J5(O): Forêt(O:r5.p5) | J1(H): Forêt(H:r1.p5), J2(E): Forêt(H:r1.p5), J3(M): Forêt(M:r3.p3), J4(I): Forêt(O:r5.p5), J5(O): Forêt(E:r2.p1) | J1(H): Forêt(H:r1.p5), J2(E): Forêt(H:r1.p5), J3(M): Forêt(M:r3.p3), J4(I): Forêt(O:r5.p5), J5(O): Forêt(E:r2.p1) | Ouverture sac : Sabotage (sans effet) · J1(H) Sabotage->Abatteuse(H:r1) [Sabotage], J2(E) Effet->Bulldozer(I:r4) | **-2 a.** / 0 dém. → `38 a.` |

#### Tour 7

- **État & Paravents par régime** *(après divergence d'historique aux tours précédents)* :
  - `A` (37a fin tour) — Paravents : J1(H): Sabotage (4,6) ; J2(E): Sabotage (1,2) ; J3(M): Abatteuse(H:r1.p2) dés=(3,3)->rang 3 ; J4(I): Bulldozer(E:r2.p1) dés=(4,1)->rang 1 ; J5(O): Abatteuse(M:r3.p2) dés=(3,4)->rang 4 [Altérée]
  - `C1-Public` (36a fin tour) — Paravents : J1(H): Bulldozer(E:r2.p1) dés=(4,6)->rang 4 ; J2(E): Sabotage (1,2) ; J3(M): Sabotage (3,3) ; J4(I): Abatteuse(H:r1.p2) dés=(4,1)->rang 1 ; J5(O): Abatteuse(M:r3.p1) dés=(3,4)->rang 3
  - `C2` (38a fin tour) — Paravents : J1(H): Bulldozer(E:r2.p2) dés=(4,6)->rang 4 ; J2(E): Abatteuse(H:r1.p3) dés=(1,2)->rang 1 [Altérée] ; J3(M): Sabotage (3,3) ; J4(I): Sabotage (4,1) ; J5(O): Abatteuse(M:r3.p1) dés=(3,4)->rang 3
  - `B` (37a fin tour) — Paravents : J1(H): Bulldozer(E:r2.p1) dés=(4,6)->rang 4 ; J2(E): Abatteuse(H:r1.p3) dés=(1,2)->rang 1 ; J3(M): Sabotage (3,3) ; J4(I): Sabotage (4,1) ; J5(O): Abatteuse(M:r3.p2) dés=(3,4)->rang 3

| Régime | Poses `2.1` | Poses `2.2` Réflexion | Poses `2.2` Définitif (⚡ réajustements) | Résolution `3.1–5.2` (Projets, Ouverture, Actions) | Coupe / Démont. / Reste |
|---|---|---|---|---|---|
| `A` | J1(H): Forêt(M:r3.p1), J2(E): Forêt(E:r2.p1), J3(M): Forêt(M:r3.p4), J4(I): Forêt(I:r4.p1), J5(O): Forêt(O:r5.p4) | J1(H): Forêt(O:r5.p2), J2(E): Forêt(E:r2.p2), J3(M): Forêt(I:r4.p1), J4(I): Forêt(I:r4.p1), J5(O): Forêt(O:r5.p2) | J1(H): Forêt(O:r5.p2), J2(E): Forêt(E:r2.p2), J3(M): Forêt(I:r4.p1), J4(I): Forêt(I:r4.p1), J5(O): Forêt(O:r5.p2) | Ouverture sac : Abatteuse(I:r4) dés=(3,5)->rang 5 · J1(H) Sabotage->Abatteuse(H:r1) [Sabotage], J2(E) Sabotage->Abatteuse(H:r1) [Sabotage] | **-0 a.** / 0 dém. → `37 a.` |
| `C1-Public` | J1(H): Forêt(E:r2.p1), J2(E): Rêve(case 1), J3(M): Forêt(M:r3.p5), J4(I): Rêve(case 1), J5(O): Forêt(O:r5.p5) | J1(H): Forêt(H:r1.p3), J2(E): Forêt(H:r1.p3), J3(M): Forêt(M:r3.p1), J4(I): Forêt(M:r3.p2), J5(O): Rêve(case 3) | J1(H): Forêt(H:r1.p3), J2(E): Forêt(H:r1.p3), J3(M): Forêt(M:r3.p1), J4(I): Forêt(M:r3.p2), J5(O): Rêve(case 3) | Ouverture sac : Abatteuse(I:r4) dés=(3,5)->rang 5 · J3(M) Sabotage->Abatteuse(I:r4) [Sabotage], J2(E) Sabotage->Abatteuse(H:r1) [Sabotage], J1(H) Effet->Abatteuse(H:r1) | **-0 a.** / 0 dém. → `36 a.` |
| `C2` | J1(H): Rêve(case 4), J2(E): Rêve(case 1), J3(M): Forêt(M:r3.p4), J4(I): Rêve(case 1), J5(O): Forêt(O:r5.p5) | J1(H): Forêt(O:r5.p1), J2(E): Forêt(E:r2.p3), J3(M): Lisière(G15#7), J4(I): Lisière(G15#7), J5(O): Rêve(case 3) | J1(H): Rêve(case 4), J2(E): Forêt(E:r2.p3), J3(M): Lisière(G15#7), J4(I): Lisière(G15#7), J5(O): Rêve(case 1) **(⚡ J1(H): Forêt(O:r5.p1) -> Rêve(case 4); J5(O): Rêve(case 3) -> Rêve(case 1))** | 3.1: Rappel Repousse(G15#7) · Ouverture sac : Abatteuse(I:r4) [Altérée, sans jet] · J3(M) Sabotage->Bulldozer(E:r2) [Sabotage], J4(I) Sabotage->Bulldozer(O:r5) [Sabotage], J2(E) Effet->Abatteuse(H:r1) | **-0 a.** / 0 dém. → `38 a.` |
| `B` | J1(H): Forêt(M:r3.p4), J2(E): Rêve(case 4), J3(M): Rêve(case 1), J4(I): Rêve(case 3), J5(O): Forêt(O:r5.p5) | J1(H): Forêt(I:r4.p4), J2(E): Forêt(M:r3.p2), J3(M): Forêt(I:r4.p4), J4(I): Forêt(E:r2.p3), J5(O): Forêt(E:r2.p1) | J1(H): Forêt(I:r4.p4), J2(E): Forêt(E:r2.p3), J3(M): Forêt(I:r4.p4), J4(I): Forêt(E:r2.p3), J5(O): Rêve(case 1) **(⚡ J2(E): Forêt(M:r3.p2) -> Forêt(E:r2.p3); J5(O): Forêt(E:r2.p1) -> Rêve(case 1))** | Ouverture sac : Abatteuse(I:r4) dés=(3,5)->rang 5 · J3(M) Sabotage->Abatteuse(I:r4) [Sabotage], J4(I) Sabotage->Abatteuse(I:r4) [Sabotage], J2(E) Effet->Abatteuse(H:r1) | **-1 a.** / 0 dém. → `37 a.` |

#### Tour 8

- **État & Paravents par régime** *(après divergence d'historique aux tours précédents)* :
  - `A` (37a fin tour) — Paravents : J1(H): Abatteuse(M:r3.p1) dés=(6,3)->rang 3 ; J2(E): Bulldozer(M:r3.p1) dés=(4,4)->rang 4 ; J3(M): Sabotage (4,6) ; J4(I): Bulldozer(O:r5.p2) dés=(2,2)->rang 2 ; J5(O): Bulldozer(E:r2.p1) dés=(3,4)->rang 4
  - `C1-Public` (36a fin tour) — Paravents : J1(H): Bulldozer(O:r5.p4) dés=(6,3)->rang 3 [Altérée] ; J2(E): Abatteuse(M:r3.p1) dés=(4,4)->rang 4 ; J3(M): Bulldozer(M:r3.p1) dés=(4,6)->rang 4 ; J4(I): Sabotage (2,2) ; J5(O): Bulldozer(E:r2.p1) dés=(3,4)->rang 3
  - `C2` (38a fin tour) — Paravents : J1(H): Bulldozer(O:r5.p2) dés=(6,3)->rang 3 ; J2(E): Sabotage (4,4) ; J3(M): Bulldozer(M:r3.p1) dés=(4,6)->rang 4 ; J4(I): Abatteuse(M:r3.p2) dés=(2,2)->rang 2 ; J5(O): Bulldozer(E:r2.p2) dés=(3,4)->rang 4
  - `B` (37a fin tour) — Paravents : J1(H): Bulldozer(O:r5.p4) dés=(6,3)->rang 3 [Altérée] ; J2(E): Abatteuse(M:r3.p2) dés=(4,4)->rang 4 ; J3(M): Sabotage (4,6) ; J4(I): Bulldozer(M:r3.p1) dés=(2,2)->rang 2 ; J5(O): Bulldozer(E:r2.p2) dés=(3,4)->rang 3

| Régime | Poses `2.1` | Poses `2.2` Réflexion | Poses `2.2` Définitif (⚡ réajustements) | Résolution `3.1–5.2` (Projets, Ouverture, Actions) | Coupe / Démont. / Reste |
|---|---|---|---|---|---|
| `A` | J1(H): Forêt(H:r1.p3), J2(E): Forêt(E:r2.p1), J3(M): Forêt(M:r3.p4), J4(I): Forêt(I:r4.p1), J5(O): Forêt(O:r5.p2) | J1(H): Forêt(E:r2.p2), J2(E): Forêt(E:r2.p3), J3(M): Forêt(I:r4.p1), J4(I): Forêt(M:r3.p1), J5(O): Forêt(O:r5.p2) | J1(H): Forêt(E:r2.p2), J2(E): Forêt(E:r2.p3), J3(M): Forêt(I:r4.p1), J4(I): Forêt(M:r3.p1), J5(O): Forêt(O:r5.p2) | Ouverture sac : Bulldozer(I:r4) dés=(1,1)->rang 1 · J3(M) Sabotage->Bulldozer(I:r4) [Sabotage] | **-0 a.** / 0 dém. → `37 a.` |
| `C1-Public` | J1(H): Rêve(case 3), J2(E): Lisière(R7#2), J3(M): Forêt(M:r3.p1), J4(I): Forêt(I:r4.p5), J5(O): Rêve(case 3) | J1(H): Forêt(M:r3.p5), J2(E): Forêt(E:r2.p1), J3(M): Lisière(R7#2), J4(I): Forêt(I:r4.p1), J5(O): Forêt(O:r5.p2) | J1(H): Forêt(M:r3.p5), J2(E): Forêt(E:r2.p1), J3(M): Lisière(R7#2), J4(I): Forêt(I:r4.p1), J5(O): Forêt(O:r5.p2) | 3.1: Rappel Repousse(R7#2) · Ouverture sac : Bulldozer(I:r4) [Altérée, sans jet] · J4(I) Sabotage->Bulldozer(O:r5) [Sabotage], J1(H) Effet->Bulldozer(I:r4) | **-0 a.** / 0 dém. → `36 a.` |
| `C2` | J1(H): Forêt(M:r3.p4), J2(E): Rêve(case 1), J3(M): Rêve(case 4), J4(I): Forêt(I:r4.p3), J5(O): Forêt(O:r5.p4) | J1(H): Rêve(case 3), J2(E): Forêt(E:r2.p3), J3(M): Forêt(M:r3.p1), J4(I): Forêt(I:r4.p3), J5(O): Rêve(case 4) | J1(H): Rêve(case 3), J2(E): Rêve(case 1), J3(M): Forêt(M:r3.p1), J4(I): Forêt(I:r4.p3), J5(O): Rêve(case 4) **(⚡ J2(E): Forêt(E:r2.p3) -> Rêve(case 1))** | Ouverture sac : Bulldozer(I:r4) [Altérée, sans jet] · J2(E) Sabotage->Abatteuse(M:r3) [Sabotage], J2(E) Effet->Abatteuse(I:r4) | **-0 a.** / 0 dém. → `38 a.` |
| `B` | J1(H): Forêt(I:r4.p5), J2(E): Rêve(case 3), J3(M): Forêt(M:r3.p4), J4(I): Forêt(I:r4.p2), J5(O): Forêt(O:r5.p4) | J1(H): Rêve(case 5), J2(E): Lisière(R2#1), J3(M): Forêt(M:r3.p2), J4(I): Lisière(R2#1), J5(O): Forêt(M:r3.p2) | J1(H): Rêve(case 5), J2(E): Lisière(R2#1), J3(M): Forêt(M:r3.p2), J4(I): Lisière(R2#1), J5(O): Forêt(M:r3.p2) | 3.1: Rappel Repousse(R2#1) · Ouverture sac : Bulldozer(I:r4) [Altérée, sans jet] · J3(M) Sabotage->Bulldozer(E:r2) [Sabotage] | **-0 a.** / 0 dém. → `37 a.` |
