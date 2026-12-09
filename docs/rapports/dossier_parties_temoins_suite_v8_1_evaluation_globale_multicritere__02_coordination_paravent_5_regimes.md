# Dossier des parties-témoins jumelles — Coordination & Paravents (`v7.4` · `suite_v8_1_evaluation_globale_multicritere__02_coordination_paravent_5_regimes`)

Ce dossier rejoue **pas à pas, du Tour 1 à la clôture**, les tirages-témoins sélectionnés automatiquement sur la campagne intégrale des **197 cercles** (`3` à `6` joueurs), à maîtrise tactique `B2` strictement constante et sur graines aléatoires strictement identiques à l'ouverture de la partie :
- **`A` (Aveugle complet)** : aucun joueur ne voit les paravents (pas même le sien) avant la révélation ; seule la déconfliction publique sur le plateau est active.
- **`C1-Public` (Autosuffisance + déconfliction publique)** : chacun voit uniquement son propre paravent et évite les collisions publiques sur le plateau, sans émettre ni déduire aucun signal privé sur les paravents voisins.
- **`C2` (Coordination muette Réflexion / Définitif — Jeu réel `v7.4`)** : chacun voit son paravent et coordonne ses poses via l'ordre d'urgence et les réajustements silencieux entre *Réflexion* et *Définitif*.
- **`B` (Plafond à paravents ouverts)** : toute la table voit d'emblée tous les paravents dès le début de l'Étape 2.

- **Traces interactives (`human_trace_1.0`)** : `docs/traces/traces_suite_v8_1_evaluation_globale_multicritere__02_coordination_paravent_5_regimes.jsonl` (`2033` décisions ouvrables dans `docs/human_logger.html`)

## Repères globaux de la campagne de référence

- **Poids total des paravents (`B - A`)** : **+14.81 pts**
- **Part absorbée en autosuffisance (`C1-Public - A`)** : **+3.05 pts**
- **Valeur pure de la coordination muette (`C2 - C1-Public`)** : **+1.33 pts**
- **Gain global de coordination (`C2 - C1-Silo`)** : **+9.73 pts**
- **Friction résiduelle du silence (`B - C2`)** : **+10.43 pts**

---

## Cas 1 — Réussite emblématique de la coordination muette

> C2 rejoint le plafond ouvert B et distance nettement C1-Public grâce à un relais croisé déclenché après l'étape de Réflexion.

- **Identifiant du tirage** : `suite_v8_1_evaluation_globale_multicritere__02_coordination_paravent_5_regimes__twin01_N4-HMEO_r115` | **Cercle** : `N4-HMEO` (4 joueurs : J1:H — J2:M — J3:E — J4:O · dotation initiale `44` arbres) | **Graine** : `seed=20261210, rep=115`

### Bilan final comparé sur ce même tirage

| Régime | Arbres sauvés | Taux de survie | Écart vs `A` | Fin de partie | Tour de clôture |
|---|---:|---:|---:|---|---:|
| **`A`** | `8 / 44` | **18.18 %** | +0.00 pts | Tour 8 atteint | `T8` |
| **`C1-Public`** | `3 / 44` | **6.82 %** | -11.36 pts | Tour 8 atteint | `T8` |
| **`C2`** | `7 / 44` | **15.91 %** | -2.27 pts | Tour 8 atteint | `T8` |
| **`B`** | `13 / 44` | **29.55 %** | +11.37 pts | Tour 8 atteint | `T8` |

### Chronique pas à pas (Tour par Tour sous `A`, `C1-Public`, `C2`, `B`)

#### Tour 1

- **Paravents tirés (communs aux régimes)** : J1(H): Bulldozer(O:r4.p2) dés=(5,4)->col. 4 ; J2(M): Bulldozer(M:r2.p2) dés=(6,1)->col. 1 ; J3(E): Bulldozer(H:r1.p2) dés=(2,1)->col. 1 ; J4(O): Abatteuse(O:r4.p3) dés=(2,4)->col. 2

| Régime | Poses `2.1` | Poses `2.2` Réflexion | Poses `2.2` Définitif (⚡ réajustements) | Résolution `3.1–5.2` (Projets, Ouverture, Actions) | Coupe / Démont. / Reste |
|---|---|---|---|---|---|
| `A` | J1(H): Lisière(R3#0), J2(M): Lisière(R3#0), J3(E): Lisière(R9#4), J4(O): Lisière(R9#4) | J1(H): Lisière(R7#3), J2(M): Lisière(R5#7), J3(E): Lisière(R7#3), J4(O): Lisière(R5#7) | J1(H): Lisière(R7#3), J2(M): Lisière(R5#7), J3(E): Lisière(R7#3), J4(O): Lisière(R5#7) | 3.1: Construction(R3#0), Construction(R7#3), Construction(R9#4), Construction(R5#7) · Engagement standard | **-6 a.** / 0 dém. → `38 a.` |
| `C1-Public` | J1(H): Lisière(R7#3), J2(M): Forêt(M:r2.p2), J3(E): Lisière(R9#4), J4(O): Lisière(R9#4) | J1(H): Lisière(R5#7), J2(M): Lisière(R3#0), J3(E): Lisière(R7#3), J4(O): Lisière(R3#0) | J1(H): Forêt(E:r3.p2), J2(M): Lisière(R3#0), J3(E): Lisière(R7#3), J4(O): Lisière(R3#0) **(⚡ J1(H): Lisière(R5#7) -> Forêt(E:r3.p2))** | 3.1: Construction(R3#0), Construction(R7#3), Construction(R9#4) · Engagement standard | **-6 a.** / 0 dém. → `38 a.` |
| `C2` | J1(H): Lisière(R9#4), J2(M): Forêt(M:r2.p2), J3(E): Lisière(R9#4), J4(O): Lisière(R5#7) | J1(H): Lisière(R5#7), J2(M): Lisière(R3#0), J3(E): Lisière(R3#0), J4(O): Lisière(R7#3) | J1(H): Lisière(R7#3), J2(M): Lisière(R3#0), J3(E): Lisière(R3#0), J4(O): Lisière(R7#3) **(⚡ J1(H): Lisière(R5#7) -> Lisière(R7#3))** | 3.1: Construction(R3#0), Construction(R7#3), Construction(R9#4) · Engagement standard | **-6 a.** / 0 dém. → `38 a.` |
| `B` | J1(H): Lisière(R9#4), J2(M): Lisière(R3#0), J3(E): Lisière(R9#4), J4(O): Lisière(R5#7) | J1(H): Lisière(R3#0), J2(M): Lisière(R7#3), J3(E): Lisière(R5#7), J4(O): Lisière(R7#3) | J1(H): Lisière(R3#0), J2(M): Lisière(R7#3), J3(E): Lisière(R5#7), J4(O): Lisière(R7#3) | 3.1: Construction(R3#0), Construction(R7#3), Construction(R9#4), Construction(R5#7) · Engagement standard | **-6 a.** / 0 dém. → `38 a.` |

#### Tour 2 — 🎯 TOUR CHARNIÈRE DE DIVERGENCE

- **Paravents tirés (communs aux régimes)** : J1(H): Le Patron (4,4) ; J2(M): Abatteuse(O:r4.p3) dés=(6,1)->col. 1 ; J3(E): Abatteuse(M:r2.p3) dés=(1,4)->col. 1 ; J4(O): Bulldozer(E:r3.p3) dés=(1,3)->col. 1

| Régime | Poses `2.1` | Poses `2.2` Réflexion | Poses `2.2` Définitif (⚡ réajustements) | Résolution `3.1–5.2` (Projets, Ouverture, Actions) | Coupe / Démont. / Reste |
|---|---|---|---|---|---|
| `A` | J1(H): Campement, J2(M): Campement, J3(E): Lisière(G12#5), J4(O): Lisière(G12#5) | J1(H): Lisière(G8#2), J2(M): Forêt(E:r3.p2), J3(E): Forêt(E:r3.p2), J4(O): Lisière(G8#2) | J1(H): Lisière(G8#2), J2(M): Forêt(E:r3.p2), J3(E): Forêt(E:r3.p2), J4(O): Lisière(G8#2) | 3.1: Construction(G8#2), Construction(G12#5), Campement(Sabotage semé au sac) · Engagement standard | **-8 a.** / 1 dém. → `32 a.` |
| `C1-Public` | J1(H): Forêt(H:r1.p3), J2(M): Forêt(E:r3.p2), J3(E): Rêve(col. 6), J4(O): Forêt(E:r3.p2) | J1(H): Forêt(H:r1.p3), J2(M): Forêt(O:r4.p3), J3(E): Forêt(M:r2.p3), J4(O): Forêt(E:r3.p2) | J1(H): Forêt(H:r1.p3), J2(M): Rêve(col. 6), J3(E): Forêt(M:r2.p3), J4(O): Forêt(E:r3.p2) **(⚡ J2(M): Forêt(O:r4.p3) -> Rêve(col. 6))** | Engagement standard | **-6 a.** / 1 dém. → `34 a.` |
| `C2` | J1(H): Forêt(H:r1.p3), J2(M): Forêt(E:r3.p2), J3(E): Forêt(E:r3.p2), J4(O): Forêt(O:r4.p3) | J1(H): Forêt(H:r1.p3), J2(M): Forêt(O:r4.p3), J3(E): Forêt(H:r1.p3), J4(O): Forêt(E:r3.p2) | J1(H): Forêt(H:r1.p3), J2(M): Forêt(O:r4.p3), J3(E): Forêt(H:r1.p3), J4(O): Forêt(E:r3.p2) | Engagement standard | **-4 a.** / 1 dém. → `34 a.` |
| `B` | J1(H): Forêt(O:r4.p3), J2(M): Forêt(M:r2.p3), J3(E): Forêt(E:r3.p2), J4(O): Forêt(O:r4.p3) | J1(H): Forêt(H:r1.p3), J2(M): Forêt(H:r1.p3), J3(E): Forêt(H:r1.p3), J4(O): Forêt(M:r2.p3) | J1(H): Forêt(H:r1.p3), J2(M): Forêt(H:r1.p3), J3(E): Forêt(H:r1.p3), J4(O): Forêt(M:r2.p3) | Engagement standard | **-3 a.** / 1 dém. → `35 a.` |

#### Tour 3

- **État & Paravents par régime** *(après divergence d'historique aux tours précédents)* :
  - `A` (28a fin tour) — Paravents : J1(H): Abatteuse(H:r1.p2) dés=(4,4)->col. 4 ; J2(M): Le Patron (5,2) ; J3(E): Bulldozer(E:r3.p3) dés=(6,2)->col. 2 ; J4(O): Abatteuse(M:r2.p4) dés=(3,6)->col. 3
  - `C1-Public` (28a fin tour) — Paravents : J1(H): Bulldozer(H:r1.p2) dés=(4,4)->col. 4 ; J2(M): Le Patron (5,2) ; J3(E): Bulldozer(E:r3.p3) dés=(6,2)->col. 2 ; J4(O): Abatteuse(M:r2.p4) dés=(3,6)->col. 3
  - `C2` (31a fin tour) — Paravents : J1(H): Bulldozer(H:r1.p3) dés=(4,4)->col. 4 ; J2(M): Bulldozer(O:r4.p1) dés=(5,2)->col. 2 ; J3(E): Le Patron (6,2) ; J4(O): Abatteuse(O:r4.p3) dés=(3,6)->col. 3
  - `B` (32a fin tour) — Paravents : J1(H): Bulldozer(H:r1.p3) dés=(4,4)->col. 4 ; J2(M): Bulldozer(O:r4.p1) dés=(5,2)->col. 2 ; J3(E): Le Patron (6,2) ; J4(O): Abatteuse(O:r4.p4) dés=(3,6)->col. 3

| Régime | Poses `2.1` | Poses `2.2` Réflexion | Poses `2.2` Définitif (⚡ réajustements) | Résolution `3.1–5.2` (Projets, Ouverture, Actions) | Coupe / Démont. / Reste |
|---|---|---|---|---|---|
| `A` | J1(H): Lisière(R9#4), J2(M): Lisière(R7#3), J3(E): Lisière(R7#3), J4(O): Lisière(R9#4) | J1(H): Lisière(R5#7), J2(M): Lisière(R3#0), J3(E): Lisière(R5#7), J4(O): Lisière(R3#0) | J1(H): Lisière(R5#7), J2(M): Lisière(R3#0), J3(E): Lisière(R5#7), J4(O): Lisière(R3#0) | 3.1: Construction(R3#0), Construction(R7#3), Construction(R9#4), Construction(R5#7) · Engagement standard | **-5 a.** / 1 dém. → `28 a.` |
| `C1-Public` | J1(H): Forêt(M:r2.p5), J2(M): Forêt(M:r2.p5), J3(E): Forêt(M:r2.p5), J4(O): Forêt(O:r4.p1) | J1(H): Lisière(R9#4), J2(M): Lisière(R7#3), J3(E): Lisière(R9#4), J4(O): Lisière(R7#3) | J1(H): Lisière(R9#4), J2(M): Lisière(R7#3), J3(E): Lisière(R9#4), J4(O): Lisière(R7#3) | 3.1: Construction(R7#3), Construction(R9#4) · Engagement standard | **-7 a.** / 0 dém. → `28 a.` |
| `C2` | J1(H): Lisière(R7#3), J2(M): Lisière(R3#0), J3(E): Lisière(R7#3), J4(O): Forêt(O:r4.p1) | J1(H): Lisière(R3#0), J2(M): Forêt(O:r4.p3), J3(E): Forêt(E:r3.p2), J4(O): Forêt(O:r4.p1) | J1(H): Lisière(R3#0), J2(M): Forêt(E:r3.p2), J3(E): Forêt(E:r3.p2), J4(O): Forêt(O:r4.p1) **(⚡ J2(M): Forêt(O:r4.p3) -> Forêt(E:r3.p2))** | 3.1: Construction(R3#0), Construction(R7#3) · Engagement standard | **-4 a.** / 0 dém. → `31 a.` |
| `B` | J1(H): Forêt(E:r3.p2), J2(M): Forêt(O:r4.p3), J3(E): Forêt(E:r3.p2), J4(O): Forêt(O:r4.p3) | J1(H): Lisière(R7#3), J2(M): Lisière(R3#0), J3(E): Lisière(R7#3), J4(O): Lisière(R3#0) | J1(H): Lisière(R7#3), J2(M): Lisière(R3#0), J3(E): Lisière(R7#3), J4(O): Lisière(R3#0) | 3.1: Construction(R3#0), Construction(R7#3) · Engagement standard | **-4 a.** / 0 dém. → `32 a.` |

#### Tour 4

- **État & Paravents par régime** *(après divergence d'historique aux tours précédents)* :
  - `A` (23a fin tour) — Paravents : J1(H): Bulldozer(O:r4.p2) dés=(3,1)->col. 1 ; J2(M): Abatteuse(O:r4.p4) dés=(6,1)->col. 1 ; J3(E): Bulldozer(M:r2.p4) dés=(2,3)->col. 2 ; J4(O): Abatteuse(H:r1.p1) dés=(2,1)->col. 1
  - `C1-Public` (26a fin tour) — Paravents : J1(H): Bulldozer(M:r2.p4) dés=(3,1)->col. 1 ; J2(M): Le Patron (6,1) ; J3(E): Abatteuse(E:r3.p3) dés=(2,3)->col. 2 [Altérée] ; J4(O): Abatteuse(O:r4.p4) dés=(2,1)->col. 1
  - `C2` (23a fin tour) — Paravents : J1(H): Abatteuse(M:r2.p4) dés=(3,1)->col. 1 ; J2(M): Bulldozer(O:r4.p4) dés=(6,1)->col. 1 ; J3(E): Bulldozer(E:r3.p4) dés=(2,3)->col. 2 ; J4(O): Le Patron (2,1)
  - `B` (29a fin tour) — Paravents : J1(H): Abatteuse(M:r2.p3) dés=(3,1)->col. 1 ; J2(M): Bulldozer(O:r4.p1) dés=(6,1)->col. 1 ; J3(E): Bulldozer(E:r3.p4) dés=(2,3)->col. 2 ; J4(O): Le Patron (2,1)

| Régime | Poses `2.1` | Poses `2.2` Réflexion | Poses `2.2` Définitif (⚡ réajustements) | Résolution `3.1–5.2` (Projets, Ouverture, Actions) | Coupe / Démont. / Reste |
|---|---|---|---|---|---|
| `A` | J1(H): Forêt(H:r1.p1), J2(M): Forêt(M:r2.p5), J3(E): Forêt(M:r2.p5), J4(O): Forêt(M:r2.p5) | J1(H): Lisière(G8#2), J2(M): Lisière(G8#2), J3(E): Forêt(H:r1.p1), J4(O): Lisière(G7#1) | J1(H): Lisière(G8#2), J2(M): Lisière(G8#2), J3(E): Forêt(H:r1.p1), J4(O): Lisière(G7#1) | 3.1: Construction(G8#2) · Engagement standard | **-5 a.** / 0 dém. → `23 a.` |
| `C1-Public` | J1(H): Forêt(O:r4.p5), J2(M): Forêt(O:r4.p1), J3(E): Forêt(E:r3.p2), J4(O): Forêt(O:r4.p5) | J1(H): Forêt(H:r1.p1), J2(M): Forêt(H:r1.p1), J3(E): Forêt(E:r3.p2), J4(O): Forêt(O:r4.p5) | J1(H): Forêt(H:r1.p1), J2(M): Forêt(H:r1.p1), J3(E): Forêt(E:r3.p2), J4(O): Forêt(O:r4.p5) | Engagement standard | **-2 a.** / 0 dém. → `26 a.` |
| `C2` | J1(H): Forêt(E:r3.p5), J2(M): Forêt(M:r2.p5), J3(E): Forêt(E:r3.p5), J4(O): Forêt(O:r4.p4) | J1(H): Forêt(H:r1.p1), J2(M): Forêt(M:r2.p5), J3(E): Forêt(E:r3.p5), J4(O): Forêt(M:r2.p5) | J1(H): Forêt(M:r2.p5), J2(M): Forêt(H:r1.p1), J3(E): Forêt(E:r3.p5), J4(O): Forêt(M:r2.p5) **(⚡ J1(H): Forêt(H:r1.p1) -> Forêt(M:r2.p5); J2(M): Forêt(M:r2.p5) -> Forêt(H:r1.p1))** | Engagement standard | **-8 a.** / 0 dém. → `23 a.` |
| `B` | J1(H): Forêt(O:r4.p1), J2(M): Forêt(E:r3.p5), J3(E): Forêt(E:r3.p5), J4(O): Forêt(E:r3.p5) | J1(H): Forêt(O:r4.p5), J2(M): Forêt(M:r2.p3), J3(E): Forêt(O:r4.p5), J4(O): Forêt(O:r4.p5) | J1(H): Forêt(O:r4.p5), J2(M): Forêt(M:r2.p3), J3(E): Forêt(O:r4.p5), J4(O): Forêt(O:r4.p5) | — | **-3 a.** / 0 dém. → `29 a.` |

#### Tour 5

- **État & Paravents par régime** *(après divergence d'historique aux tours précédents)* :
  - `A` (20a fin tour) — Paravents : J1(H): Bulldozer(M:r2.p4) dés=(4,5)->col. 4 ; J2(M): Sabotage (2,5) ; J3(E): Abatteuse(E:r3.p3) dés=(3,5)->col. 3 ; J4(O): Abatteuse(O:r4.p5) dés=(2,2)->col. 2
  - `C1-Public` (21a fin tour) — Paravents : J1(H): Bulldozer(O:r4.p1) dés=(4,5)->col. 4 ; J2(M): Abatteuse(H:r1.p1) dés=(2,5)->col. 2 ; J3(E): Bulldozer(M:r2.p2) dés=(3,5)->col. 3 ; J4(O): Abatteuse(O:r4.p5) dés=(2,2)->col. 2
  - `C2` (22a fin tour) — Paravents : J1(H): Abatteuse(E:r3.p2) dés=(4,5)->col. 4 ; J2(M): Bulldozer(M:r2.p3) dés=(2,5)->col. 2 ; J3(E): Abatteuse(M:r2.p4) dés=(3,5)->col. 3 ; J4(O): Bulldozer(E:r3.p5) dés=(2,2)->col. 2
  - `B` (27a fin tour) — Paravents : J1(H): Abatteuse(E:r3.p1) dés=(4,5)->col. 4 ; J2(M): Bulldozer(M:r2.p3) dés=(2,5)->col. 2 ; J3(E): Abatteuse(M:r2.p4) dés=(3,5)->col. 3 ; J4(O): Bulldozer(E:r3.p4) dés=(2,2)->col. 2

| Régime | Poses `2.1` | Poses `2.2` Réflexion | Poses `2.2` Définitif (⚡ réajustements) | Résolution `3.1–5.2` (Projets, Ouverture, Actions) | Coupe / Démont. / Reste |
|---|---|---|---|---|---|
| `A` | J1(H): Forêt(H:r1.p5), J2(M): Forêt(H:r1.p5), J3(E): Rêve(col. 6), J4(O): Forêt(H:r1.p5) | J1(H): Forêt(O:r4.p5), J2(M): Forêt(O:r4.p5), J3(E): Lisière(G7#1), J4(O): Forêt(O:r4.p5) | J1(H): Forêt(O:r4.p5), J2(M): Forêt(O:r4.p5), J3(E): Lisière(G7#1), J4(O): Forêt(O:r4.p5) | Engagement standard · J2(M) Sabotage->Bulldozer(E:r3) [Sabotage] | **-3 a.** / 0 dém. → `20 a.` |
| `C1-Public` | J1(H): Forêt(H:r1.p1), J2(M): Forêt(H:r1.p5), J3(E): Forêt(H:r1.p1), J4(O): Forêt(H:r1.p5) | J1(H): Forêt(O:r4.p1), J2(M): Forêt(O:r4.p1), J3(E): Forêt(M:r2.p1), J4(O): Forêt(H:r1.p5) | J1(H): Forêt(O:r4.p1), J2(M): Forêt(O:r4.p1), J3(E): Forêt(M:r2.p1), J4(O): Forêt(H:r1.p5) | — | **-5 a.** / 0 dém. → `21 a.` |
| `C2` | J1(H): Forêt(H:r1.p1), J2(M): Forêt(O:r4.p5), J3(E): Forêt(O:r4.p5), J4(O): Forêt(O:r4.p5) | J1(H): Forêt(E:r3.p5), J2(M): Forêt(H:r1.p1), J3(E): Forêt(E:r3.p5), J4(O): Forêt(E:r3.p5) | J1(H): Forêt(E:r3.p5), J2(M): Forêt(H:r1.p1), J3(E): Forêt(E:r3.p5), J4(O): Forêt(E:r3.p5) | — | **-4 a.** / 0 dém. → `22 a.` |
| `B` | J1(H): Forêt(E:r3.p5), J2(M): Forêt(E:r3.p5), J3(E): Forêt(E:r3.p1), J4(O): Forêt(E:r3.p5) | J1(H): Lisière(G8#2), J2(M): Forêt(E:r3.p1), J3(E): Forêt(H:r1.p1), J4(O): Lisière(G8#2) | J1(H): Lisière(G8#2), J2(M): Forêt(E:r3.p1), J3(E): Forêt(H:r1.p1), J4(O): Lisière(G8#2) | 3.1: Construction(G8#2) | **-3 a.** / 0 dém. → `27 a.` |

#### Tour 6

- **État & Paravents par régime** *(après divergence d'historique aux tours précédents)* :
  - `A` (15a fin tour) — Paravents : J1(H): Abatteuse(E:r3.p4) dés=(6,0)->col. 6 ; J2(M): Bulldozer(M:r2.p4) dés=(6,0)->col. 6 ; J3(E): Abatteuse(H:r1.p4) dés=(4,0)->col. 4 ; J4(O): Bulldozer(H:r1.p4) dés=(6,4)->col. 4
  - `C1-Public` (15a fin tour) — Paravents : J1(H): Bulldozer(M:r2.p5) dés=(6,0)->col. 6 ; J2(M): Abatteuse(O:r4.p5) dés=(6,0)->col. 6 ; J3(E): Abatteuse(E:r3.p2) dés=(4,0)->col. 4 ; J4(O): Bulldozer(H:r1.p1) dés=(6,4)->col. 4
  - `C2` (17a fin tour) — Paravents : J1(H): Bulldozer(H:r1.p1) dés=(6,0)->col. 6 ; J2(M): Bulldozer(E:r3.p5) dés=(6,0)->col. 6 ; J3(E): Bulldozer(O:r4.p5) dés=(4,0)->col. 4 ; J4(O): Abatteuse(H:r1.p1) dés=(6,4)->col. 4
  - `B` (22a fin tour) — Paravents : J1(H): Bulldozer(H:r1.p4) dés=(6,0)->col. 6 ; J2(M): Bulldozer(E:r3.p4) dés=(6,0)->col. 6 ; J3(E): Bulldozer(O:r4.p4) dés=(4,0)->col. 4 ; J4(O): Abatteuse(H:r1.p4) dés=(6,4)->col. 4

| Régime | Poses `2.1` | Poses `2.2` Réflexion | Poses `2.2` Définitif (⚡ réajustements) | Résolution `3.1–5.2` (Projets, Ouverture, Actions) | Coupe / Démont. / Reste |
|---|---|---|---|---|---|
| `A` | J1(H): Lisière(R7#3), J2(M): Lisière(R7#3), J3(E): Rêve(col. 5), J4(O): Rêve(col. 5) | J1(H): Lisière(R5#7), J2(M): Lisière(R5#7), J3(E): Lisière(R9#4), J4(O): Lisière(R9#4) | J1(H): Lisière(R5#7), J2(M): Lisière(R5#7), J3(E): Lisière(R9#4), J4(O): Lisière(R9#4) | 3.1: Construction(R7#3), Construction(R9#4), Construction(R5#7) · Engagement standard | **-9 a.** / 0 dém. → `15 a.` |
| `C1-Public` | J1(H): Forêt(H:r1.p1), J2(M): Forêt(H:r1.p1), J3(E): Forêt(E:r3.p5), J4(O): Forêt(H:r1.p5) | J1(H): Forêt(E:r3.p5), J2(M): Forêt(E:r3.p5), J3(E): Forêt(H:r1.p5), J4(O): Forêt(H:r1.p5) | J1(H): Forêt(E:r3.p5), J2(M): Forêt(E:r3.p5), J3(E): Forêt(H:r1.p5), J4(O): Forêt(H:r1.p5) | Engagement standard | **-6 a.** / 0 dém. → `15 a.` |
| `C2` | J1(H): Forêt(H:r1.p1), J2(M): Rêve(col. 6), J3(E): Rêve(col. 6), J4(O): Forêt(O:r4.p5) | J1(H): Forêt(O:r4.p5), J2(M): Forêt(O:r4.p5), J3(E): Forêt(O:r4.p5), J4(O): Forêt(H:r1.p1) | J1(H): Forêt(O:r4.p5), J2(M): Lisière(G7#1), J3(E): Forêt(O:r4.p5), J4(O): Lisière(G7#1) **(⚡ J2(M): Forêt(O:r4.p5) -> Lisière(G7#1); J4(O): Forêt(H:r1.p1) -> Lisière(G7#1))** | 3.1: Construction(G7#1) · Engagement standard | **-6 a.** / 0 dém. → `17 a.` |
| `B` | J1(H): Rêve(col. 6), J2(M): Forêt(M:r2.p5), J3(E): Rêve(col. 6), J4(O): Forêt(H:r1.p5) | J1(H): Forêt(H:r1.p5), J2(M): Forêt(M:r2.p5), J3(E): Forêt(M:r2.p5), J4(O): Forêt(H:r1.p5) | J1(H): Forêt(H:r1.p5), J2(M): Forêt(M:r2.p5), J3(E): Forêt(M:r2.p5), J4(O): Forêt(H:r1.p5) | Engagement standard | **-7 a.** / 0 dém. → `22 a.` |

#### Tour 7

- **État & Paravents par régime** *(après divergence d'historique aux tours précédents)* :
  - `A` (9a fin tour) — Paravents : J1(H): Sabotage (3,0) ; J2(M): Abatteuse(E:r3.p5) dés=(3,0)->col. 3 ; J3(E): Abatteuse(H:r1.p5) dés=(6,0)->col. 6 ; J4(O): Bulldozer(O:r4.p1) dés=(1,4)->col. 1
  - `C1-Public` (7a fin tour) — Paravents : J1(H): Le Patron (3,0) ; J2(M): Abatteuse(O:r4.p4) dés=(3,0)->col. 3 ; J3(E): Abatteuse(H:r1.p5) dés=(6,0)->col. 6 ; J4(O): Abatteuse(M:r2.p5) dés=(1,4)->col. 1
  - `C2` (12a fin tour) — Paravents : J1(H): Le Patron (3,0) ; J2(M): Abatteuse(O:r4.p1) dés=(3,0)->col. 3 ; J3(E): Bulldozer(M:r2.p3) dés=(6,0)->col. 6 ; J4(O): Abatteuse(M:r2.p3) dés=(1,4)->col. 1
  - `B` (15a fin tour) — Paravents : J1(H): Le Patron (3,0) ; J2(M): Bulldozer(E:r3.p4) dés=(3,0)->col. 3 ; J3(E): Bulldozer(M:r2.p4) dés=(6,0)->col. 6 ; J4(O): Abatteuse(M:r2.p4) dés=(1,4)->col. 1

| Régime | Poses `2.1` | Poses `2.2` Réflexion | Poses `2.2` Définitif (⚡ réajustements) | Résolution `3.1–5.2` (Projets, Ouverture, Actions) | Coupe / Démont. / Reste |
|---|---|---|---|---|---|
| `A` | J1(H): Forêt(O:r4.p5), J2(M): Forêt(M:r2.p1), J3(E): Rêve(col. 5), J4(O): Forêt(O:r4.p5) | J1(H): Rêve(col. 5), J2(M): Forêt(O:r4.p5), J3(E): Forêt(O:r4.p1), J4(O): Forêt(O:r4.p1) | J1(H): Rêve(col. 5), J2(M): Forêt(O:r4.p5), J3(E): Forêt(O:r4.p1), J4(O): Forêt(O:r4.p1) | Engagement standard · J1(H) Sabotage->Bulldozer(M:r2) [Sabotage] | **-6 a.** / 0 dém. → `9 a.` |
| `C1-Public` | J1(H): Forêt(H:r1.p1), J2(M): Lisière(G8#2), J3(E): Rêve(col. 6), J4(O): Rêve(col. 6) | J1(H): Forêt(H:r1.p1), J2(M): Forêt(H:r1.p5), J3(E): Lisière(G8#2), J4(O): Forêt(H:r1.p5) | J1(H): Forêt(H:r1.p5), J2(M): Forêt(H:r1.p5), J3(E): Lisière(G8#2), J4(O): Forêt(H:r1.p5) **(⚡ J1(H): Forêt(H:r1.p1) -> Forêt(H:r1.p5))** | 3.1: Construction(G8#2) · Engagement standard | **-8 a.** / 0 dém. → `7 a.` |
| `C2` | J1(H): Forêt(O:r4.p1), J2(M): Forêt(H:r1.p5), J3(E): Forêt(H:r1.p5), J4(O): Forêt(H:r1.p5) | J1(H): Rêve(col. 6), J2(M): Forêt(O:r4.p1), J3(E): Rêve(col. 6), J4(O): Forêt(M:r2.p5) | J1(H): Forêt(M:r2.p5), J2(M): Forêt(O:r4.p1), J3(E): Forêt(M:r2.p5), J4(O): Forêt(M:r2.p5) **(⚡ J1(H): Rêve(col. 6) -> Forêt(M:r2.p5); J3(E): Rêve(col. 6) -> Forêt(M:r2.p5))** | Engagement standard | **-7 a.** / 1 dém. → `12 a.` |
| `B` | J1(H): Rêve(col. 6), J2(M): Rêve(col. 6), J3(E): Forêt(E:r3.p3), J4(O): Forêt(O:r4.p5) | J1(H): Forêt(E:r3.p3), J2(M): Forêt(E:r3.p3), J3(E): Forêt(O:r4.p5), J4(O): Forêt(O:r4.p5) | J1(H): Forêt(E:r3.p3), J2(M): Forêt(E:r3.p3), J3(E): Forêt(O:r4.p5), J4(O): Forêt(O:r4.p5) | Engagement standard | **-8 a.** / 0 dém. → `15 a.` |

#### Tour 8

- **État & Paravents par régime** *(après divergence d'historique aux tours précédents)* :
  - `A` (8a fin tour) — Paravents : J1(H): Sabotage (2,0) ; J2(M): Bulldozer(O:r4.p1) dés=(5,0)->col. 5 ; J3(E): Le Patron (1,0) ; J4(O): Abatteuse(O:r4.p5) dés=(5,1)->col. 1
  - `C1-Public` (3a fin tour) — Paravents : J1(H): Bulldozer(O:r4.p1) dés=(2,0)->col. 2 ; J2(M): Bulldozer(E:r3.p4) dés=(5,0)->col. 5 ; J3(E): Bulldozer(H:r1.p4) dés=(1,0)->col. 1 ; J4(O): Abatteuse(O:r4.p4) dés=(5,1)->col. 1
  - `C2` (7a fin tour) — Paravents : J1(H): Abatteuse(O:r4.p1) dés=(2,0)->col. 2 ; J2(M): Bulldozer(M:r2.p5) dés=(5,0)->col. 5 ; J3(E): Bulldozer(O:r4.p1) dés=(1,0)->col. 1 ; J4(O): Abatteuse(H:r1.p5) dés=(5,1)->col. 1
  - `B` (13a fin tour) — Paravents : J1(H): Le Patron (2,0) ; J2(M): Abatteuse(O:r4.p4) dés=(5,0)->col. 5 ; J3(E): Bulldozer(O:r4.p4) dés=(1,0)->col. 1 ; J4(O): Abatteuse(M:r2.p2) dés=(5,1)->col. 1

| Régime | Poses `2.1` | Poses `2.2` Réflexion | Poses `2.2` Définitif (⚡ réajustements) | Résolution `3.1–5.2` (Projets, Ouverture, Actions) | Coupe / Démont. / Reste |
|---|---|---|---|---|---|
| `A` | J1(H): Forêt(O:r4.p5), J2(M): Forêt(O:r4.p5), J3(E): Forêt(M:r2.p1), J4(O): Forêt(O:r4.p5) | J1(H): Rêve(col. 5), J2(M): Forêt(O:r4.p1), J3(E): Rêve(col. 5), J4(O): Forêt(O:r4.p1) | J1(H): Rêve(col. 5), J2(M): Forêt(O:r4.p1), J3(E): Rêve(col. 5), J4(O): Forêt(O:r4.p1) | Engagement standard · J1(H) Sabotage->Abatteuse(O:r4) [Sabotage] | **-1 a.** / 0 dém. → `8 a.` |
| `C1-Public` | J1(H): Forêt(E:r3.p5), J2(M): Forêt(E:r3.p5), J3(E): Rêve(col. 6), J4(O): Forêt(E:r3.p5) | J1(H): Forêt(O:r4.p4), J2(M): Forêt(O:r4.p4), J3(E): Forêt(H:r1.p4), J4(O): Forêt(O:r4.p4) | J1(H): Forêt(O:r4.p4), J2(M): Forêt(O:r4.p4), J3(E): Forêt(H:r1.p4), J4(O): Forêt(O:r4.p4) | Engagement standard | **-6 a.** / 0 dém. → `3 a.` |
| `C2` | J1(H): Forêt(H:r1.p5), J2(M): Forêt(H:r1.p5), J3(E): Forêt(H:r1.p5), J4(O): Forêt(O:r4.p1) | J1(H): Forêt(E:r3.p5), J2(M): Forêt(O:r4.p1), J3(E): Forêt(H:r1.p5), J4(O): Forêt(E:r3.p5) | J1(H): Forêt(E:r3.p5), J2(M): Forêt(E:r3.p5), J3(E): Forêt(H:r1.p5), J4(O): Forêt(E:r3.p5) **(⚡ J2(M): Forêt(O:r4.p1) -> Forêt(E:r3.p5))** | Engagement standard | **-5 a.** / 0 dém. → `7 a.` |
| `B` | J1(H): Forêt(M:r2.p5), J2(M): Rêve(col. 6), J3(E): Forêt(M:r2.p5), J4(O): Forêt(M:r2.p5) | J1(H): Forêt(O:r4.p4), J2(M): Forêt(O:r4.p4), J3(E): Rêve(col. 6), J4(O): Forêt(O:r4.p4) | J1(H): Forêt(O:r4.p4), J2(M): Forêt(O:r4.p4), J3(E): Rêve(col. 6), J4(O): Forêt(O:r4.p4) | Engagement standard | **-2 a.** / 0 dém. → `13 a.` |

---

## Cas 2 — Limite du silence (friction incompressible)

> B surpasse nettement C2 sur une urgence asymétrique ou multiple qui n'a pas pu circuler par les seuls signaux silencieux.

- **Identifiant du tirage** : `suite_v8_1_evaluation_globale_multicritere__02_coordination_paravent_5_regimes__twin02_N4-EOIM_r757` | **Cercle** : `N4-EOIM` (4 joueurs : J1:E — J2:O — J3:I — J4:M · dotation initiale `44` arbres) | **Graine** : `seed=20261210, rep=757`

### Bilan final comparé sur ce même tirage

| Régime | Arbres sauvés | Taux de survie | Écart vs `A` | Fin de partie | Tour de clôture |
|---|---:|---:|---:|---|---:|
| **`A`** | `2 / 44` | **4.55 %** | +0.00 pts | Tour 8 atteint | `T8` |
| **`C1-Public`** | `3 / 44` | **6.82 %** | +2.27 pts | Tour 8 atteint | `T8` |
| **`C2`** | `7 / 44` | **15.91 %** | +11.36 pts | Tour 8 atteint | `T8` |
| **`B`** | `22 / 44` | **50.00 %** | +45.45 pts | Tour 8 atteint | `T8` |

### Chronique pas à pas (Tour par Tour sous `A`, `C1-Public`, `C2`, `B`)

#### Tour 1 — 🎯 TOUR CHARNIÈRE DE DIVERGENCE

- **Paravents tirés (communs aux régimes)** : J1(E): Bulldozer(O:r2.p2) dés=(4,6)->col. 4 ; J2(O): Bulldozer(I:r3.p2) dés=(3,6)->col. 3 ; J3(I): Abatteuse(M:r4.p3) dés=(6,1)->col. 1 ; J4(M): Bulldozer(E:r1.p2) dés=(3,1)->col. 1

| Régime | Poses `2.1` | Poses `2.2` Réflexion | Poses `2.2` Définitif (⚡ réajustements) | Résolution `3.1–5.2` (Projets, Ouverture, Actions) | Coupe / Démont. / Reste |
|---|---|---|---|---|---|
| `A` | J1(E): Lisière(R7#7), J2(O): Lisière(M3#3), J3(I): Lisière(M1#4), J4(M): Lisière(M1#4) | J1(E): Lisière(R7#7), J2(O): Lisière(R9#0), J3(I): Lisière(M3#3), J4(M): Lisière(R9#0) | J1(E): Lisière(R7#7), J2(O): Lisière(R9#0), J3(I): Lisière(M3#3), J4(M): Lisière(R9#0) | 3.1: Construction(R9#0), Construction(M3#3), Construction(M1#4), Construction(R7#7) · Engagement standard | **-6 a.** / 0 dém. → `39 a.` |
| `C1-Public` | J1(E): Lisière(R7#7), J2(O): Forêt(I:r3.p1), J3(I): Lisière(M1#4), J4(M): Lisière(M1#4) | J1(E): Lisière(R9#0), J2(O): Lisière(M3#3), J3(I): Lisière(R7#7), J4(M): Lisière(M3#3) | J1(E): Forêt(E:r1.p2), J2(O): Lisière(M3#3), J3(I): Lisière(R7#7), J4(M): Lisière(M3#3) **(⚡ J1(E): Lisière(R9#0) -> Forêt(E:r1.p2))** | 3.1: Construction(M3#3), Construction(M1#4), Construction(R7#7) · Engagement standard | **-6 a.** / 0 dém. → `39 a.` |
| `C2` | J1(E): Lisière(R7#7), J2(O): Forêt(I:r3.p1), J3(I): Lisière(M1#4), J4(M): Lisière(M1#4) | J1(E): Lisière(M3#3), J2(O): Lisière(R7#7), J3(I): Forêt(I:r3.p1), J4(M): Lisière(M3#3) | J1(E): Lisière(M3#3), J2(O): Lisière(R7#7), J3(I): Forêt(I:r3.p1), J4(M): Lisière(M3#3) | 3.1: Construction(M3#3), Construction(M1#4), Construction(R7#7) · Engagement standard | **-5 a.** / 0 dém. → `40 a.` |
| `B` | J1(E): Lisière(R7#7), J2(O): Lisière(M3#3), J3(I): Lisière(M1#4), J4(M): Lisière(M1#4) | J1(E): Lisière(R7#7), J2(O): Lisière(M3#3), J3(I): Forêt(M:r4.p3), J4(M): Forêt(M:r4.p3) | J1(E): Lisière(R7#7), J2(O): Lisière(M3#3), J3(I): Forêt(M:r4.p3), J4(M): Forêt(M:r4.p3) | 3.1: Construction(M3#3), Construction(M1#4), Construction(R7#7) · Engagement standard | **-4 a.** / 0 dém. → `40 a.` |

#### Tour 2

- **État & Paravents par régime** *(après divergence d'historique aux tours précédents)* :
  - `A` (35a fin tour) — Paravents : J1(E): Bulldozer(E:r1.p3) dés=(1,2)->col. 1 ; J2(O): Le Patron (4,4) ; J3(I): Bulldozer(O:r2.p2) dés=(5,1)->col. 1 ; J4(M): Abatteuse(M:r4.p4) dés=(4,3)->col. 3
  - `C1-Public` (37a fin tour) — Paravents : J1(E): Bulldozer(E:r1.p3) dés=(1,2)->col. 1 ; J2(O): Le Patron (4,4) ; J3(I): Bulldozer(O:r2.p2) dés=(5,1)->col. 1 ; J4(M): Abatteuse(M:r4.p4) dés=(4,3)->col. 3
  - `C2` (37a fin tour) — Paravents : J1(E): Bulldozer(E:r1.p3) dés=(1,2)->col. 1 ; J2(O): Le Patron (4,4) ; J3(I): Bulldozer(I:r3.p2) dés=(5,1)->col. 1 ; J4(M): Abatteuse(M:r4.p4) dés=(4,3)->col. 3
  - `B` (37a fin tour) — Paravents : J1(E): Bulldozer(E:r1.p3) dés=(1,2)->col. 1 ; J2(O): Le Patron (4,4) ; J3(I): Bulldozer(O:r2.p2) dés=(5,1)->col. 1 ; J4(M): Abatteuse(M:r4.p3) dés=(4,3)->col. 3

| Régime | Poses `2.1` | Poses `2.2` Réflexion | Poses `2.2` Définitif (⚡ réajustements) | Résolution `3.1–5.2` (Projets, Ouverture, Actions) | Coupe / Démont. / Reste |
|---|---|---|---|---|---|
| `A` | J1(E): Forêt(E:r1.p2), J2(O): Lisière(G15#2), J3(I): Lisière(G15#2), J4(M): Forêt(M:r4.p5) | J1(E): Lisière(G13#5), J2(O): Forêt(M:r4.p5), J3(I): Forêt(M:r4.p5), J4(M): Forêt(E:r1.p2) | J1(E): Lisière(G13#5), J2(O): Forêt(M:r4.p5), J3(I): Forêt(M:r4.p5), J4(M): Forêt(E:r1.p2) | 3.1: Construction(G15#2) · Le Patron inspecte r2(O) ; Patron->Abatteuse(O:r2) col. 4 | **-4 a.** / 1 dém. → `35 a.` |
| `C1-Public` | J1(E): Forêt(E:r1.p3), J2(O): Forêt(O:r2.p3), J3(I): Forêt(I:r3.p3), J4(M): Forêt(M:r4.p2) | J1(E): Forêt(E:r1.p3), J2(O): Forêt(O:r2.p2), J3(I): Forêt(O:r2.p2), J4(M): Forêt(M:r4.p2) | J1(E): Forêt(E:r1.p3), J2(O): Forêt(O:r2.p3), J3(I): Forêt(O:r2.p2), J4(M): Forêt(M:r4.p2) **(⚡ J2(O): Forêt(O:r2.p2) -> Forêt(O:r2.p3))** | Le Patron inspecte r2(O) ; Patron->Abatteuse(O:r2) col. 4 | **-2 a.** / 0 dém. → `37 a.` |
| `C2` | J1(E): Forêt(E:r1.p3), J2(O): Forêt(O:r2.p3), J3(I): Forêt(I:r3.p2), J4(M): Forêt(M:r4.p2) | J1(E): Forêt(E:r1.p3), J2(O): Forêt(O:r2.p3), J3(I): Forêt(E:r1.p2), J4(M): Forêt(M:r4.p2) | J1(E): Forêt(E:r1.p3), J2(O): Forêt(O:r2.p3), J3(I): Forêt(E:r1.p2), J4(M): Forêt(E:r1.p2) **(⚡ J4(M): Forêt(M:r4.p2) -> Forêt(E:r1.p2))** | Le Patron inspecte r2(O) ; Patron->Abatteuse(O:r2) col. 4 ; Patron->Bulldozer(O:r2) col. 4 | **-3 a.** / 0 dém. → `37 a.` |
| `B` | J1(E): Forêt(E:r1.p3), J2(O): Forêt(O:r2.p2), J3(I): Campement, J4(M): Campement | J1(E): Forêt(O:r2.p2), J2(O): Forêt(O:r2.p3), J3(I): Forêt(E:r1.p3), J4(M): Forêt(O:r2.p3) | J1(E): Forêt(O:r2.p2), J2(O): Forêt(O:r2.p3), J3(I): Forêt(E:r1.p3), J4(M): Forêt(O:r2.p3) | 3.1: Campement(Sabotage semé au sac) · Le Patron inspecte r2(O) ; Patron->Abatteuse(O:r2) col. 4 | **-3 a.** / 0 dém. → `37 a.` |

#### Tour 3

- **État & Paravents par régime** *(après divergence d'historique aux tours précédents)* :
  - `A` (30a fin tour) — Paravents : J1(E): Bulldozer(E:r1.p4) dés=(5,2)->col. 2 ; J2(O): Bulldozer(M:r4.p4) dés=(5,6)->col. 5 ; J3(I): Abatteuse(I:r3.p3) dés=(2,3)->col. 2 ; J4(M): Bulldozer(O:r2.p3) dés=(1,4)->col. 1
  - `C1-Public` (33a fin tour) — Paravents : J1(E): Bulldozer(E:r1.p4) dés=(5,2)->col. 2 ; J2(O): Bulldozer(M:r4.p4) dés=(5,6)->col. 5 ; J3(I): Abatteuse(I:r3.p3) dés=(2,3)->col. 2 ; J4(M): Bulldozer(O:r2.p3) dés=(1,4)->col. 1
  - `C2` (32a fin tour) — Paravents : J1(E): Bulldozer(E:r1.p4) dés=(5,2)->col. 2 ; J2(O): Bulldozer(O:r2.p1) dés=(5,6)->col. 5 ; J3(I): Abatteuse(I:r3.p3) dés=(2,3)->col. 2 ; J4(M): Bulldozer(I:r3.p3) dés=(1,4)->col. 1
  - `B` (35a fin tour) — Paravents : J1(E): Bulldozer(I:r3.p3) dés=(5,2)->col. 2 ; J2(O): Sabotage (5,6) ; J3(I): Abatteuse(E:r1.p3) dés=(2,3)->col. 2 [Altérée] ; J4(M): Bulldozer(E:r1.p4) dés=(1,4)->col. 1

| Régime | Poses `2.1` | Poses `2.2` Réflexion | Poses `2.2` Définitif (⚡ réajustements) | Résolution `3.1–5.2` (Projets, Ouverture, Actions) | Coupe / Démont. / Reste |
|---|---|---|---|---|---|
| `A` | J1(E): Forêt(M:r4.p5), J2(O): Lisière(G15#2), J3(I): Lisière(G15#2), J4(M): Forêt(M:r4.p5) | J1(E): Lisière(G13#5), J2(O): Lisière(G8#6), J3(I): Lisière(G13#5), J4(M): Forêt(M:r4.p5) | J1(E): Lisière(G13#5), J2(O): Forêt(I:r3.p3), J3(I): Lisière(G13#5), J4(M): Forêt(M:r4.p5) **(⚡ J2(O): Lisière(G8#6) -> Forêt(I:r3.p3))** | 3.1: Construction(G15#2), Construction(G13#5) · Engagement standard | **-6 a.** / 0 dém. → `30 a.` |
| `C1-Public` | J1(E): Forêt(E:r1.p5), J2(O): Rêve(col. 6), J3(I): Forêt(I:r3.p4), J4(M): Forêt(M:r4.p5) | J1(E): Forêt(E:r1.p5), J2(O): Forêt(M:r4.p5), J3(I): Forêt(I:r3.p4), J4(M): Forêt(E:r1.p5) | J1(E): Forêt(E:r1.p5), J2(O): Forêt(M:r4.p5), J3(I): Forêt(M:r4.p5), J4(M): Forêt(E:r1.p5) **(⚡ J3(I): Forêt(I:r3.p4) -> Forêt(M:r4.p5))** | Engagement standard | **-5 a.** / 0 dém. → `33 a.` |
| `C2` | J1(E): Forêt(E:r1.p5), J2(O): Forêt(O:r2.p1), J3(I): Forêt(M:r4.p5), J4(M): Forêt(M:r4.p5) | J1(E): Forêt(E:r1.p5), J2(O): Forêt(O:r2.p1), J3(I): Forêt(E:r1.p5), J4(M): Forêt(M:r4.p5) | J1(E): Forêt(E:r1.p5), J2(O): Forêt(O:r2.p1), J3(I): Forêt(E:r1.p5), J4(M): Forêt(M:r4.p5) | Engagement standard | **-5 a.** / 0 dém. → `32 a.` |
| `B` | J1(E): Forêt(E:r1.p4), J2(O): Forêt(E:r1.p2), J3(I): Lisière(G15#2), J4(M): Forêt(E:r1.p2) | J1(E): Forêt(E:r1.p4), J2(O): Lisière(G15#2), J3(I): Lisière(G13#5), J4(M): Forêt(E:r1.p4) | J1(E): Forêt(E:r1.p4), J2(O): Lisière(G15#2), J3(I): Lisière(G13#5), J4(M): Forêt(E:r1.p4) | 3.1: Construction(G15#2) · Engagement standard · J2(O) Sabotage->Abatteuse(I:r3) [Sabotage] | **-2 a.** / 0 dém. → `35 a.` |

#### Tour 4

- **État & Paravents par régime** *(après divergence d'historique aux tours précédents)* :
  - `A` (23a fin tour) — Paravents : J1(E): Bulldozer(M:r4.p4) dés=(3,4)->col. 3 ; J2(O): Bulldozer(E:r1.p4) dés=(1,4)->col. 1 ; J3(I): Abatteuse(E:r1.p2) dés=(5,5)->col. 5 ; J4(M): Abatteuse(M:r4.p4) dés=(4,2)->col. 2
  - `C1-Public` (28a fin tour) — Paravents : J1(E): Bulldozer(M:r4.p4) dés=(3,4)->col. 3 ; J2(O): Bulldozer(E:r1.p5) dés=(1,4)->col. 1 ; J3(I): Abatteuse(E:r1.p1) dés=(5,5)->col. 5 ; J4(M): Abatteuse(M:r4.p4) dés=(4,2)->col. 2
  - `C2` (28a fin tour) — Paravents : J1(E): Bulldozer(O:r2.p1) dés=(3,4)->col. 3 ; J2(O): Abatteuse(I:r3.p3) dés=(1,4)->col. 1 ; J3(I): Abatteuse(E:r1.p2) dés=(5,5)->col. 5 ; J4(M): Abatteuse(M:r4.p4) dés=(4,2)->col. 2
  - `B` (35a fin tour) — Paravents : J1(E): Abatteuse(E:r1.p2) dés=(3,4)->col. 3 ; J2(O): Abatteuse(I:r3.p3) dés=(1,4)->col. 1 ; J3(I): Le Patron (5,5) ; J4(M): Bulldozer(I:r3.p4) dés=(4,2)->col. 2

| Régime | Poses `2.1` | Poses `2.2` Réflexion | Poses `2.2` Définitif (⚡ réajustements) | Résolution `3.1–5.2` (Projets, Ouverture, Actions) | Coupe / Démont. / Reste |
|---|---|---|---|---|---|
| `A` | J1(E): Forêt(M:r4.p5), J2(O): Forêt(O:r2.p5), J3(I): Forêt(M:r4.p5), J4(M): Forêt(M:r4.p5) | J1(E): Forêt(O:r2.p5), J2(O): Lisière(G8#6), J3(I): Forêt(O:r2.p5), J4(M): Lisière(G8#6) | J1(E): Forêt(O:r2.p5), J2(O): Lisière(G8#6), J3(I): Forêt(O:r2.p5), J4(M): Lisière(G8#6) | 3.1: Construction(G8#6) · Engagement standard | **-7 a.** / 0 dém. → `23 a.` |
| `C1-Public` | J1(E): Forêt(E:r1.p3), J2(O): Forêt(O:r2.p5), J3(I): Forêt(E:r1.p3), J4(M): Forêt(M:r4.p5) | J1(E): Forêt(M:r4.p5), J2(O): Lisière(R9#0), J3(I): Forêt(O:r2.p5), J4(M): Forêt(M:r4.p5) | J1(E): Lisière(R9#0), J2(O): Lisière(R9#0), J3(I): Forêt(O:r2.p5), J4(M): Forêt(M:r4.p5) **(⚡ J1(E): Forêt(M:r4.p5) -> Lisière(R9#0))** | 3.1: Construction(R9#0) · Engagement standard | **-6 a.** / 0 dém. → `28 a.` |
| `C2` | J1(E): Rêve(col. 6), J2(O): Forêt(O:r2.p5), J3(I): Rêve(col. 6), J4(M): Forêt(M:r4.p5) | J1(E): Forêt(O:r2.p5), J2(O): Forêt(I:r3.p3), J3(I): Forêt(E:r1.p3), J4(M): Forêt(M:r4.p5) | J1(E): Forêt(O:r2.p5), J2(O): Forêt(I:r3.p3), J3(I): Forêt(E:r1.p3), J4(M): Forêt(M:r4.p5) | Engagement standard | **-4 a.** / 0 dém. → `28 a.` |
| `B` | J1(E): Forêt(I:r3.p3), J2(O): Forêt(I:r3.p5), J3(I): Forêt(I:r3.p5), J4(M): Forêt(I:r3.p5) | J1(E): Forêt(E:r1.p1), J2(O): Lisière(G8#6), J3(I): Forêt(I:r3.p3), J4(M): Forêt(E:r1.p1) | J1(E): Forêt(E:r1.p1), J2(O): Lisière(G8#6), J3(I): Forêt(I:r3.p3), J4(M): Forêt(E:r1.p1) | Engagement standard | **-0 a.** / 0 dém. → `35 a.` |

#### Tour 5

- **État & Paravents par régime** *(après divergence d'historique aux tours précédents)* :
  - `A` (15a fin tour) — Paravents : J1(E): Bulldozer(O:r2.p4) dés=(2,5)->col. 2 ; J2(O): Abatteuse(I:r3.p4) dés=(4,1)->col. 1 ; J3(I): Bulldozer(E:r1.p2) dés=(6,4)->col. 4 ; J4(M): Abatteuse(M:r4.p4) dés=(6,5)->col. 5
  - `C1-Public` (20a fin tour) — Paravents : J1(E): Bulldozer(O:r2.p4) dés=(2,5)->col. 2 ; J2(O): Abatteuse(I:r3.p4) dés=(4,1)->col. 1 ; J3(I): Bulldozer(E:r1.p4) dés=(6,4)->col. 4 ; J4(M): Abatteuse(O:r2.p5) dés=(6,5)->col. 5
  - `C2` (24a fin tour) — Paravents : J1(E): Bulldozer(E:r1.p5) dés=(2,5)->col. 2 ; J2(O): Bulldozer(I:r3.p4) dés=(4,1)->col. 1 ; J3(I): Abatteuse(I:r3.p2) dés=(6,4)->col. 4 ; J4(M): Abatteuse(M:r4.p4) dés=(6,5)->col. 5
  - `B` (32a fin tour) — Paravents : J1(E): Bulldozer(M:r4.p3) dés=(2,5)->col. 2 ; J2(O): Sabotage (4,1) ; J3(I): Bulldozer(I:r3.p5) dés=(6,4)->col. 4 ; J4(M): Bulldozer(O:r2.p2) dés=(6,5)->col. 5

| Régime | Poses `2.1` | Poses `2.2` Réflexion | Poses `2.2` Définitif (⚡ réajustements) | Résolution `3.1–5.2` (Projets, Ouverture, Actions) | Coupe / Démont. / Reste |
|---|---|---|---|---|---|
| `A` | J1(E): Forêt(E:r1.p2), J2(O): Forêt(M:r4.p4), J3(I): Forêt(I:r3.p5), J4(M): Forêt(M:r4.p4) | J1(E): Forêt(O:r2.p5), J2(O): Forêt(E:r1.p2), J3(I): Forêt(I:r3.p5), J4(M): Forêt(I:r3.p5) | J1(E): Forêt(O:r2.p5), J2(O): Forêt(E:r1.p2), J3(I): Forêt(I:r3.p5), J4(M): Forêt(I:r3.p5) | Engagement standard | **-8 a.** / 0 dém. → `15 a.` |
| `C1-Public` | J1(E): Forêt(E:r1.p4), J2(O): Forêt(O:r2.p5), J3(I): Forêt(I:r3.p5), J4(M): Rêve(col. 5) | J1(E): Forêt(O:r2.p5), J2(O): Forêt(O:r2.p5), J3(I): Forêt(E:r1.p4), J4(M): Forêt(E:r1.p4) | J1(E): Forêt(O:r2.p5), J2(O): Forêt(O:r2.p5), J3(I): Forêt(E:r1.p4), J4(M): Forêt(E:r1.p4) | Engagement standard | **-8 a.** / 0 dém. → `20 a.` |
| `C2` | J1(E): Lisière(R9#0), J2(O): Lisière(R9#0), J3(I): Forêt(I:r3.p2), J4(M): Forêt(M:r4.p5) | J1(E): Forêt(O:r2.p5), J2(O): Forêt(O:r2.p5), J3(I): Forêt(O:r2.p5), J4(M): Forêt(M:r4.p5) | J1(E): Forêt(O:r2.p5), J2(O): Forêt(O:r2.p5), J3(I): Forêt(O:r2.p5), J4(M): Forêt(M:r4.p5) | 3.1: Construction(R9#0) · Engagement standard | **-5 a.** / 0 dém. → `24 a.` |
| `B` | J1(E): Rêve(col. 6), J2(O): Forêt(O:r2.p3), J3(I): Rêve(col. 6), J4(M): Lisière(G8#6) | J1(E): Forêt(M:r4.p5), J2(O): Lisière(G8#6), J3(I): Forêt(M:r4.p5), J4(M): Lisière(G12#1) | J1(E): Forêt(M:r4.p5), J2(O): Lisière(G8#6), J3(I): Forêt(M:r4.p5), J4(M): Lisière(G12#1) | 3.1: Construction(G8#6) · Engagement standard · J2(O) Sabotage->Bulldozer(I:r3) [Sabotage] | **-4 a.** / 0 dém. → `32 a.` |

#### Tour 6

- **État & Paravents par régime** *(après divergence d'historique aux tours précédents)* :
  - `A` (6a fin tour) — Paravents : J1(E): Le Patron (5,0) ; J2(O): Abatteuse(E:r1.p1) dés=(3,2)->col. 2 ; J3(I): Bulldozer(O:r2.p4) dés=(4,0)->col. 4 ; J4(M): Abatteuse(M:r4.p4) dés=(6,0)->col. 6
  - `C1-Public` (11a fin tour) — Paravents : J1(E): Le Patron (5,0) ; J2(O): Bulldozer(O:r2.p5) dés=(3,2)->col. 2 ; J3(I): Abatteuse(E:r1.p1) dés=(4,0)->col. 4 ; J4(M): Abatteuse(O:r2.p5) dés=(6,0)->col. 6
  - `C2` (21a fin tour) — Paravents : J1(E): Le Patron (5,0) ; J2(O): Bulldozer(E:r1.p5) dés=(3,2)->col. 2 ; J3(I): Abatteuse(E:r1.p4) dés=(4,0)->col. 4 ; J4(M): Abatteuse(M:r4.p4) dés=(6,0)->col. 6
  - `B` (28a fin tour) — Paravents : J1(E): Abatteuse(O:r2.p3) dés=(5,0)->col. 5 ; J2(O): Sabotage (3,2) ; J3(I): Abatteuse(E:r1.p2) dés=(4,0)->col. 4 ; J4(M): Bulldozer(I:r3.p3) dés=(6,0)->col. 6

| Régime | Poses `2.1` | Poses `2.2` Réflexion | Poses `2.2` Définitif (⚡ réajustements) | Résolution `3.1–5.2` (Projets, Ouverture, Actions) | Coupe / Démont. / Reste |
|---|---|---|---|---|---|
| `A` | J1(E): Forêt(M:r4.p4), J2(O): Rêve(col. 6), J3(I): Forêt(M:r4.p4), J4(M): Forêt(M:r4.p4) | J1(E): Forêt(E:r1.p1), J2(O): Forêt(I:r3.p5), J3(I): Forêt(E:r1.p1), J4(M): Forêt(I:r3.p5) | J1(E): Forêt(E:r1.p1), J2(O): Forêt(I:r3.p5), J3(I): Forêt(E:r1.p1), J4(M): Forêt(I:r3.p5) | Engagement standard | **-9 a.** / 0 dém. → `6 a.` |
| `C1-Public` | J1(E): Forêt(O:r2.p5), J2(O): Rêve(col. 6), J3(I): Forêt(O:r2.p5), J4(M): Forêt(O:r2.p5) | J1(E): Forêt(M:r4.p5), J2(O): Forêt(M:r4.p4), J3(I): Forêt(E:r1.p1), J4(M): Forêt(E:r1.p1) | J1(E): Forêt(M:r4.p5), J2(O): Forêt(M:r4.p4), J3(I): Forêt(E:r1.p1), J4(M): Forêt(E:r1.p1) | Engagement standard | **-9 a.** / 0 dém. → `11 a.` |
| `C2` | J1(E): Forêt(E:r1.p5), J2(O): Rêve(col. 5), J3(I): Forêt(I:r3.p1), J4(M): Forêt(M:r4.p4) | J1(E): Forêt(E:r1.p5), J2(O): Forêt(E:r1.p5), J3(I): Forêt(E:r1.p5), J4(M): Forêt(M:r4.p4) | J1(E): Forêt(M:r4.p5), J2(O): Forêt(E:r1.p5), J3(I): Forêt(E:r1.p5), J4(M): Forêt(I:r3.p1) **(⚡ J1(E): Forêt(E:r1.p5) -> Forêt(M:r4.p5); J4(M): Forêt(M:r4.p4) -> Forêt(I:r3.p1))** | Engagement standard | **-7 a.** / 0 dém. → `21 a.` |
| `B` | J1(E): Rêve(col. 5), J2(O): Forêt(O:r2.p4), J3(I): Forêt(I:r3.p3), J4(M): Rêve(col. 5) | J1(E): Lisière(R9#0), J2(O): Forêt(I:r3.p3), J3(I): Forêt(O:r2.p4), J4(M): Forêt(I:r3.p3) | J1(E): Lisière(R9#0), J2(O): Forêt(I:r3.p3), J3(I): Lisière(R9#0), J4(M): Forêt(I:r3.p3) **(⚡ J3(I): Forêt(O:r2.p4) -> Lisière(R9#0))** | 3.1: Construction(R9#0) · Engagement standard · J2(O) Sabotage->Abatteuse(I:r3) [Sabotage] | **-4 a.** / 0 dém. → `28 a.` |

#### Tour 7

- **État & Paravents par régime** *(après divergence d'historique aux tours précédents)* :
  - `A` (2a fin tour) — Paravents : J1(E): Abatteuse(I:r3.p4) dés=(2,0)->col. 2 ; J2(O): Le Patron (3,2) ; J3(I): Abatteuse(M:r4.p2) dés=(5,0)->col. 5 ; J4(M): Abatteuse(O:r2.p1) dés=(6,0)->col. 6
  - `C1-Public` (7a fin tour) — Paravents : J1(E): Bulldozer(M:r4.p4) dés=(2,0)->col. 2 ; J2(O): Le Patron (3,2) ; J3(I): Abatteuse(O:r2.p4) dés=(5,0)->col. 5 ; J4(M): Bulldozer(O:r2.p4) dés=(6,0)->col. 6
  - `C2` (14a fin tour) — Paravents : J1(E): Bulldozer(O:r2.p4) dés=(2,0)->col. 2 ; J2(O): Le Patron (3,2) ; J3(I): Bulldozer(I:r3.p4) dés=(5,0)->col. 5 ; J4(M): Abatteuse(E:r1.p2) dés=(6,0)->col. 6
  - `B` (24a fin tour) — Paravents : J1(E): Abatteuse(E:r1.p1) dés=(2,0)->col. 2 ; J2(O): Bulldozer(E:r1.p5) dés=(3,2)->col. 2 ; J3(I): Abatteuse(I:r3.p1) dés=(5,0)->col. 5 ; J4(M): Abatteuse(M:r4.p4) dés=(6,0)->col. 6 [Altérée]

| Régime | Poses `2.1` | Poses `2.2` Réflexion | Poses `2.2` Définitif (⚡ réajustements) | Résolution `3.1–5.2` (Projets, Ouverture, Actions) | Coupe / Démont. / Reste |
|---|---|---|---|---|---|
| `A` | J1(E): Forêt(M:r4.p2), J2(O): Forêt(O:r2.p1), J3(I): Lisière(M1#4), J4(M): Forêt(M:r4.p2) | J1(E): Forêt(O:r2.p1), J2(O): Lisière(M3#3), J3(I): Lisière(M3#3), J4(M): Lisière(M1#4) | J1(E): Forêt(O:r2.p1), J2(O): Lisière(M3#3), J3(I): Lisière(M3#3), J4(M): Lisière(M1#4) | 3.1: Construction(M3#3), Construction(M1#4) · Engagement standard | **-5 a.** / 0 dém. → `2 a.` |
| `C1-Public` | J1(E): Forêt(E:r1.p1), J2(O): Forêt(O:r2.p4), J3(I): Forêt(O:r2.p4), J4(M): Forêt(O:r2.p4) | J1(E): Forêt(O:r2.p4), J2(O): Forêt(E:r1.p1), J3(I): Forêt(I:r3.p4), J4(M): Forêt(I:r3.p4) | J1(E): Forêt(O:r2.p4), J2(O): Forêt(E:r1.p1), J3(I): Forêt(I:r3.p4), J4(M): Forêt(I:r3.p4) | Engagement standard | **-5 a.** / 0 dém. → `7 a.` |
| `C2` | J1(E): Forêt(O:r2.p5), J2(O): Rêve(col. 6), J3(I): Forêt(O:r2.p5), J4(M): Forêt(M:r4.p5) | J1(E): Forêt(I:r3.p4), J2(O): Forêt(M:r4.p5), J3(I): Forêt(I:r3.p4), J4(M): Forêt(I:r3.p4) | J1(E): Forêt(I:r3.p4), J2(O): Forêt(M:r4.p5), J3(I): Forêt(I:r3.p4), J4(M): Forêt(I:r3.p4) | Engagement standard | **-7 a.** / 0 dém. → `14 a.` |
| `B` | J1(E): Forêt(I:r3.p5), J2(O): Forêt(I:r3.p5), J3(I): Forêt(I:r3.p5), J4(M): Forêt(M:r4.p3) | J1(E): Rêve(col. 5), J2(O): Rêve(col. 5), J3(I): Forêt(E:r1.p3), J4(M): Forêt(E:r1.p3) | J1(E): Rêve(col. 5), J2(O): Rêve(col. 5), J3(I): Forêt(E:r1.p3), J4(M): Forêt(E:r1.p3) | Engagement standard | **-4 a.** / 0 dém. → `24 a.` |

#### Tour 8

- **État & Paravents par régime** *(après divergence d'historique aux tours précédents)* :
  - `A` (2a fin tour) — Paravents : J1(E): Le Patron (2,0) ; J2(O): vide ; J3(I): Bulldozer(I:r3.p4) dés=(6,0)->col. 6 ; J4(M): Abatteuse(I:r3.p4) dés=(4,0)->col. 4
  - `C1-Public` (3a fin tour) — Paravents : J1(E): Bulldozer(O:r2.p1) dés=(2,0)->col. 2 ; J2(O): Bulldozer(M:r4.p4) dés=(1,6)->col. 1 ; J3(I): Abatteuse(O:r2.p1) dés=(6,0)->col. 6 ; J4(M): Le Patron (4,0)
  - `C2` (7a fin tour) — Paravents : J1(E): Abatteuse(E:r1.p1) dés=(2,0)->col. 2 ; J2(O): Abatteuse(I:r3.p1) dés=(1,6)->col. 1 ; J3(I): Bulldozer(I:r3.p4) dés=(6,0)->col. 6 ; J4(M): Bulldozer(E:r1.p5) dés=(4,0)->col. 4
  - `B` (22a fin tour) — Paravents : J1(E): Abatteuse(I:r3.p1) dés=(2,0)->col. 2 ; J2(O): Abatteuse(O:r2.p3) dés=(1,6)->col. 1 ; J3(I): Bulldozer(E:r1.p5) dés=(6,0)->col. 6 ; J4(M): Sabotage (4,0)

| Régime | Poses `2.1` | Poses `2.2` Réflexion | Poses `2.2` Définitif (⚡ réajustements) | Résolution `3.1–5.2` (Projets, Ouverture, Actions) | Coupe / Démont. / Reste |
|---|---|---|---|---|---|
| `A` | J1(E): Lisière(R7#7), J2(O): Forêt(I:r3.p4), J3(I): Forêt(I:r3.p4), J4(M): Forêt(I:r3.p4) | J1(E): Rêve(col. 5), J2(O): Lisière(R7#7), J3(I): Lisière(M1#4), J4(M): Lisière(M1#4) | J1(E): Rêve(col. 5), J2(O): Lisière(R7#7), J3(I): Lisière(M1#4), J4(M): Lisière(M1#4) | 3.1: Construction(M1#4), Construction(R7#7) · Engagement standard | **-2 a.** / 0 dém. → `2 a.` |
| `C1-Public` | J1(E): Forêt(O:r2.p1), J2(O): Forêt(O:r2.p1), J3(I): Forêt(I:r3.p2), J4(M): Rêve(col. 4) | J1(E): Forêt(I:r3.p4), J2(O): Forêt(I:r3.p2), J3(I): Forêt(I:r3.p4), J4(M): Forêt(I:r3.p4) | J1(E): Forêt(I:r3.p4), J2(O): Forêt(I:r3.p4), J3(I): Forêt(I:r3.p4), J4(M): Forêt(I:r3.p2) **(⚡ J2(O): Forêt(I:r3.p2) -> Forêt(I:r3.p4); J4(M): Forêt(I:r3.p4) -> Forêt(I:r3.p2))** | Engagement standard | **-6 a.** / 0 dém. → `3 a.` |
| `C2` | J1(E): Forêt(E:r1.p5), J2(O): Forêt(M:r4.p5), J3(I): Forêt(M:r4.p5), J4(M): Forêt(M:r4.p5) | J1(E): Forêt(E:r1.p5), J2(O): Forêt(I:r3.p1), J3(I): Forêt(E:r1.p5), J4(M): Forêt(E:r1.p5) | J1(E): Forêt(E:r1.p5), J2(O): Forêt(I:r3.p1), J3(I): Forêt(I:r3.p1), J4(M): Forêt(E:r1.p5) **(⚡ J3(I): Forêt(E:r1.p5) -> Forêt(I:r3.p1))** | Engagement standard | **-10 a.** / 0 dém. → `7 a.` |
| `B` | J1(E): Rêve(col. 5), J2(O): Forêt(O:r2.p3), J3(I): Rêve(col. 5), J4(M): Forêt(M:r4.p5) | J1(E): Forêt(I:r3.p1), J2(O): Forêt(I:r3.p1), J3(I): Forêt(O:r2.p3), J4(M): Forêt(O:r2.p1) | J1(E): Forêt(I:r3.p1), J2(O): Forêt(I:r3.p1), J3(I): Forêt(O:r2.p3), J4(M): Forêt(O:r2.p1) | Engagement standard · J4(M) Sabotage->Bulldozer(E:r1) [Sabotage] | **-3 a.** / 0 dém. → `22 a.` |

---

## Cas 3 — Autosuffisance individuelle

> L'emprise des paravents (B - A) est forte, mais C1-Public fait déjà aussi bien que C2 et B : chaque joueur absorbe seul son propre paravent.

- **Identifiant du tirage** : `suite_v8_1_evaluation_globale_multicritere__02_coordination_paravent_5_regimes__twin03_N6-HMEORI_r526` | **Cercle** : `N6-HMEORI` (6 joueurs : J1:H — J2:M — J3:E — J4:O — J5:R — J6:I · dotation initiale `66` arbres) | **Graine** : `seed=20261210, rep=526`

### Bilan final comparé sur ce même tirage

| Régime | Arbres sauvés | Taux de survie | Écart vs `A` | Fin de partie | Tour de clôture |
|---|---:|---:|---:|---|---:|
| **`A`** | `9 / 66` | **13.64 %** | +0.00 pts | Tour 8 atteint | `T8` |
| **`C1-Public`** | `27 / 66` | **40.91 %** | +27.27 pts | Tour 8 atteint | `T8` |
| **`C2`** | `24 / 66` | **36.36 %** | +22.72 pts | Tour 8 atteint | `T8` |
| **`B`** | `28 / 66` | **42.42 %** | +28.78 pts | Tour 8 atteint | `T8` |

### Chronique pas à pas (Tour par Tour sous `A`, `C1-Public`, `C2`, `B`)

#### Tour 1

- **Paravents tirés (communs aux régimes)** : J1(H): Bulldozer(O:r4.p2) dés=(4,3)->col. 3 ; J2(M): Bulldozer(E:r3.p2) dés=(5,5)->col. 5 ; J3(E): Abatteuse(R:r5.p3) dés=(2,4)->col. 2 ; J4(O): Abatteuse(E:r3.p3) dés=(6,3)->col. 3 [Altérée] ; J5(R): Bulldozer(M:r2.p2) dés=(1,5)->col. 1 ; J6(I): Abatteuse(M:r2.p3) dés=(2,2)->col. 2

| Régime | Poses `2.1` | Poses `2.2` Réflexion | Poses `2.2` Définitif (⚡ réajustements) | Résolution `3.1–5.2` (Projets, Ouverture, Actions) | Coupe / Démont. / Reste |
|---|---|---|---|---|---|
| `A` | J1(H): Lisière(M2#9), J2(M): Lisière(R7#3), J3(E): Lisière(R7#3), J4(O): Lisière(R9#4), J5(R): Lisière(M2#9), J6(I): Lisière(M4#10) | J1(H): Lisière(R9#4), J2(M): Lisière(M4#10), J3(E): Lisière(R6#11), J4(O): Lisière(R3#0), J5(R): Lisière(R3#0), J6(I): Lisière(R6#11) | J1(H): Lisière(R9#4), J2(M): Lisière(M4#10), J3(E): Lisière(R6#11), J4(O): Lisière(R3#0), J5(R): Lisière(R3#0), J6(I): Lisière(R6#11) | 3.1: Construction(R3#0), Construction(R7#3), Construction(R9#4), Construction(M2#9), Construction(M4#10), Construction(R6#11) · Engagement standard | **-11 a.** / 0 dém. → `55 a.` |
| `C1-Public` | J1(H): Lisière(M2#9), J2(M): Lisière(R3#0), J3(E): Lisière(R9#4), J4(O): Lisière(R9#4), J5(R): Lisière(M2#9), J6(I): Lisière(M4#10) | J1(H): Lisière(R3#0), J2(M): Lisière(M4#10), J3(E): Lisière(R7#3), J4(O): Lisière(R7#3), J5(R): Forêt(M:r2.p4), J6(I): Forêt(M:r2.p4) | J1(H): Lisière(R3#0), J2(M): Lisière(M4#10), J3(E): Lisière(R7#3), J4(O): Lisière(R7#3), J5(R): Forêt(M:r2.p4), J6(I): Forêt(M:r2.p4) | 3.1: Construction(R3#0), Construction(R7#3), Construction(R9#4), Construction(M2#9), Construction(M4#10) · Engagement standard | **-11 a.** / 0 dém. → `55 a.` |
| `C2` | J1(H): Lisière(R7#3), J2(M): Lisière(R7#3), J3(E): Lisière(R9#4), J4(O): Lisière(R9#4), J5(R): Lisière(M2#9), J6(I): Lisière(M2#9) | J1(H): Forêt(O:r4.p1), J2(M): Lisière(M4#10), J3(E): Lisière(R6#11), J4(O): Forêt(M:r2.p4), J5(R): Lisière(M4#10), J6(I): Forêt(M:r2.p4) | J1(H): Lisière(R6#11), J2(M): Lisière(M4#10), J3(E): Lisière(R6#11), J4(O): Forêt(M:r2.p4), J5(R): Lisière(M4#10), J6(I): Forêt(M:r2.p4) **(⚡ J1(H): Forêt(O:r4.p1) -> Lisière(R6#11))** | 3.1: Construction(R7#3), Construction(R9#4), Construction(M2#9), Construction(M4#10), Construction(R6#11) · Engagement standard | **-11 a.** / 0 dém. → `55 a.` |
| `B` | J1(H): Forêt(O:r4.p1), J2(M): Forêt(M:r2.p4), J3(E): Lisière(R9#4), J4(O): Forêt(O:r4.p1), J5(R): Lisière(M2#9), J6(I): Lisière(M2#9) | J1(H): Lisière(M4#10), J2(M): Lisière(R9#4), J3(E): Lisière(R6#11), J4(O): Lisière(M4#10), J5(R): Forêt(M:r2.p4), J6(I): Forêt(M:r2.p4) | J1(H): Lisière(M4#10), J2(M): Lisière(R9#4), J3(E): Lisière(R6#11), J4(O): Lisière(M4#10), J5(R): Forêt(M:r2.p4), J6(I): Forêt(M:r2.p4) | 3.1: Construction(R9#4), Construction(M2#9), Construction(M4#10) · Engagement standard | **-7 a.** / 0 dém. → `59 a.` |

#### Tour 2 — 🎯 TOUR CHARNIÈRE DE DIVERGENCE

- **Paravents tirés (communs aux régimes)** : J1(H): Bulldozer(M:r2.p3) dés=(4,4)->col. 4 ; J2(M): Abatteuse(E:r3.p2) dés=(4,5)->col. 4 ; J3(E): Le Patron (4,2) ; J4(O): Abatteuse(H:r1.p3) dés=(2,6)->col. 2 ; J5(R): Abatteuse(O:r4.p4) dés=(4,1)->col. 1 ; J6(I): Bulldozer(R:r5.p2) dés=(2,4)->col. 2

| Régime | Poses `2.1` | Poses `2.2` Réflexion | Poses `2.2` Définitif (⚡ réajustements) | Résolution `3.1–5.2` (Projets, Ouverture, Actions) | Coupe / Démont. / Reste |
|---|---|---|---|---|---|
| `A` | J1(H): Lisière(G14#8), J2(M): Forêt(M:r2.p5), J3(E): Forêt(E:r3.p3), J4(O): Lisière(G6#6), J5(R): Lisière(G14#8), J6(I): Forêt(I:r6.p3) | J1(H): Lisière(G6#6), J2(M): Forêt(E:r3.p3), J3(E): Forêt(M:r2.p5), J4(O): Campement, J5(R): Forêt(M:r2.p5), J6(I): Campement | J1(H): Lisière(G6#6), J2(M): Forêt(E:r3.p3), J3(E): Forêt(M:r2.p5), J4(O): Campement, J5(R): Forêt(M:r2.p5), J6(I): Campement | 3.1: Construction(G6#6), Construction(G14#8), Campement(Sabotage semé au sac) · Engagement standard | **-8 a.** / 0 dém. → `50 a.` |
| `C1-Public` | J1(H): Forêt(M:r2.p5), J2(M): Forêt(M:r2.p5), J3(E): Forêt(E:r3.p4), J4(O): Forêt(H:r1.p3), J5(R): Forêt(R:r5.p5), J6(I): Forêt(I:r6.p3) | J1(H): Forêt(E:r3.p4), J2(M): Forêt(M:r2.p5), J3(E): Forêt(E:r3.p4), J4(O): Forêt(H:r1.p3), J5(R): Forêt(R:r5.p5), J6(I): Forêt(R:r5.p3) | J1(H): Forêt(R:r5.p5), J2(M): Forêt(M:r2.p5), J3(E): Forêt(E:r3.p4), J4(O): Forêt(H:r1.p3), J5(R): Forêt(R:r5.p5), J6(I): Forêt(R:r5.p3) **(⚡ J1(H): Forêt(E:r3.p4) -> Forêt(R:r5.p5))** | Engagement standard · J5(R) Croc->Forêt(R:r5.p5) | **-5 a.** / 0 dém. → `52 a.` |
| `C2` | J1(H): Forêt(E:r3.p4), J2(M): Forêt(M:r2.p5), J3(E): Forêt(E:r3.p4), J4(O): Forêt(H:r1.p3), J5(R): Forêt(R:r5.p5), J6(I): Forêt(H:r1.p3) | J1(H): Forêt(M:r2.p5), J2(M): Forêt(R:r5.p5), J3(E): Forêt(E:r3.p4), J4(O): Forêt(O:r4.p5), J5(R): Forêt(R:r5.p5), J6(I): Forêt(M:r2.p5) | J1(H): Forêt(M:r2.p5), J2(M): Forêt(R:r5.p5), J3(E): Forêt(E:r3.p4), J4(O): Forêt(O:r4.p5), J5(R): Forêt(R:r5.p5), J6(I): Forêt(M:r2.p5) | Engagement standard · J5(R) Croc->Forêt(R:r5.p5) | **-5 a.** / 0 dém. → `52 a.` |
| `B` | J1(H): Forêt(E:r3.p4), J2(M): Forêt(M:r2.p5), J3(E): Forêt(E:r3.p4), J4(O): Rêve(col. 6), J5(R): Forêt(R:r5.p3), J6(I): Forêt(E:r3.p4) | J1(H): Forêt(H:r1.p3), J2(M): Campement, J3(E): Forêt(H:r1.p3), J4(O): Forêt(M:r2.p5), J5(R): Forêt(M:r2.p5), J6(I): Campement | J1(H): Rêve(col. 6), J2(M): Campement, J3(E): Forêt(H:r1.p3), J4(O): Forêt(M:r2.p5), J5(R): Forêt(M:r2.p5), J6(I): Campement **(⚡ J1(H): Forêt(H:r1.p3) -> Rêve(col. 6))** | 3.1: Campement(Sabotage semé au sac) · Engagement standard | **-6 a.** / 0 dém. → `55 a.` |

#### Tour 3

- **État & Paravents par régime** *(après divergence d'historique aux tours précédents)* :
  - `A` (47a fin tour) — Paravents : J1(H): Abatteuse(I:r6.p3) dés=(3,6)->col. 3 ; J2(M): Bulldozer(R:r5.p3) dés=(2,2)->col. 2 ; J3(E): Le Patron (6,2) ; J4(O): Sabotage (4,3) ; J5(R): Bulldozer(E:r3.p3) dés=(5,4)->col. 4 ; J6(I): Abatteuse(E:r3.p1) dés=(5,6)->col. 5
  - `C1-Public` (50a fin tour) — Paravents : J1(H): Bulldozer(H:r1.p2) dés=(3,6)->col. 3 ; J2(M): Bulldozer(M:r2.p3) dés=(2,2)->col. 2 ; J3(E): Abatteuse(O:r4.p5) dés=(6,2)->col. 2 ; J4(O): Bulldozer(I:r6.p2) dés=(4,3)->col. 3 ; J5(R): Abatteuse(M:r2.p4) dés=(5,4)->col. 4 ; J6(I): Abatteuse(H:r1.p3) dés=(5,6)->col. 5
  - `C2` (50a fin tour) — Paravents : J1(H): Bulldozer(H:r1.p2) dés=(3,6)->col. 3 ; J2(M): Bulldozer(M:r2.p3) dés=(2,2)->col. 2 ; J3(E): Abatteuse(O:r4.p5) dés=(6,2)->col. 2 ; J4(O): Bulldozer(I:r6.p2) dés=(4,3)->col. 3 ; J5(R): Abatteuse(M:r2.p4) dés=(5,4)->col. 4 ; J6(I): Abatteuse(H:r1.p3) dés=(5,6)->col. 5
  - `B` (53a fin tour) — Paravents : J1(H): Abatteuse(I:r6.p3) dés=(3,6)->col. 3 ; J2(M): Abatteuse(O:r4.p5) dés=(2,2)->col. 2 ; J3(E): Le Patron (6,2) ; J4(O): Sabotage (4,3) ; J5(R): Bulldozer(E:r3.p4) dés=(5,4)->col. 4 ; J6(I): Bulldozer(M:r2.p3) dés=(5,6)->col. 5

| Régime | Poses `2.1` | Poses `2.2` Réflexion | Poses `2.2` Définitif (⚡ réajustements) | Résolution `3.1–5.2` (Projets, Ouverture, Actions) | Coupe / Démont. / Reste |
|---|---|---|---|---|---|
| `A` | J1(H): Forêt(R:r5.p5), J2(M): Forêt(R:r5.p5), J3(E): Forêt(E:r3.p1), J4(O): Lisière(G12#5), J5(R): Forêt(R:r5.p5), J6(I): Forêt(I:r6.p3) | J1(H): Forêt(R:r5.p3), J2(M): Lisière(G8#2), J3(E): Lisière(G12#5), J4(O): Lisière(G8#2), J5(R): Forêt(R:r5.p3), J6(I): Forêt(E:r3.p1) | J1(H): Forêt(R:r5.p3), J2(M): Lisière(G8#2), J3(E): Lisière(G12#5), J4(O): Lisière(G8#2), J5(R): Forêt(R:r5.p3), J6(I): Forêt(E:r3.p1) | 3.1: Construction(G8#2), Construction(G12#5) · Le Patron inspecte r3(E) · J4(O) Sabotage->Bulldozer(E:r3) [Sabotage], J5(R) Croc->Forêt(R:r5.p5) | **-4 a.** / 0 dém. → `47 a.` |
| `C1-Public` | J1(H): Forêt(H:r1.p1), J2(M): Forêt(I:r6.p3), J3(E): Forêt(E:r3.p5), J4(O): Forêt(I:r6.p4), J5(R): Forêt(R:r5.p4), J6(I): Forêt(I:r6.p4) | J1(H): Forêt(H:r1.p1), J2(M): Forêt(E:r3.p5), J3(E): Forêt(E:r3.p5), J4(O): Forêt(I:r6.p2), J5(R): Forêt(H:r1.p4), J6(I): Forêt(H:r1.p4) | J1(H): Forêt(H:r1.p1), J2(M): Forêt(E:r3.p5), J3(E): Forêt(E:r3.p5), J4(O): Forêt(I:r6.p2), J5(R): Forêt(H:r1.p4), J6(I): Forêt(H:r1.p4) | Engagement standard · J5(R) Croc->Forêt(E:r3.p5) | **-4 a.** / 0 dém. → `50 a.` |
| `C2` | J1(H): Forêt(H:r1.p1), J2(M): Forêt(E:r3.p5), J3(E): Lisière(G8#2), J4(O): Forêt(E:r3.p5), J5(R): Forêt(E:r3.p5), J6(I): Forêt(I:r6.p3) | J1(H): Forêt(H:r1.p1), J2(M): Forêt(E:r3.p1), J3(E): Forêt(H:r1.p4), J4(O): Lisière(G8#2), J5(R): Forêt(H:r1.p4), J6(I): Forêt(H:r1.p4) | J1(H): Forêt(H:r1.p1), J2(M): Forêt(E:r3.p1), J3(E): Forêt(H:r1.p4), J4(O): Lisière(G8#2), J5(R): Forêt(H:r1.p4), J6(I): Forêt(H:r1.p4) | 3.1: Construction(G8#2) · Engagement standard · J5(R) Croc->Forêt(E:r3.p5) | **-4 a.** / 0 dém. → `50 a.` |
| `B` | J1(H): Forêt(E:r3.p1), J2(M): Forêt(R:r5.p5), J3(E): Forêt(R:r5.p5), J4(O): Forêt(R:r5.p5), J5(R): Rêve(col. 6), J6(I): Forêt(I:r6.p2) | J1(H): Lisière(G6#6), J2(M): Lisière(G6#6), J3(E): Lisière(G14#8), J4(O): Lisière(G14#8), J5(R): Forêt(E:r3.p1), J6(I): Forêt(I:r6.p2) | J1(H): Lisière(G6#6), J2(M): Lisière(G6#6), J3(E): Lisière(G14#8), J4(O): Lisière(G14#8), J5(R): Forêt(E:r3.p1), J6(I): Forêt(I:r6.p2) | 3.1: Construction(G6#6), Construction(G14#8) · Le Patron inspecte r3(E) ; Patron->Abatteuse(E:r3) col. 6 · J4(O) Sabotage->Bulldozer(E:r3) [Sabotage] | **-4 a.** / 1 dém. → `53 a.` |

#### Tour 4

- **État & Paravents par régime** *(après divergence d'historique aux tours précédents)* :
  - `A` (38a fin tour) — Paravents : J1(H): Abatteuse(R:r5.p4) dés=(2,4)->col. 2 ; J2(M): Bulldozer(I:r6.p2) dés=(1,4)->col. 1 ; J3(E): Bulldozer(E:r3.p1) dés=(3,4)->col. 3 ; J4(O): Abatteuse(M:r2.p4) dés=(1,4)->col. 1 ; J5(R): Abatteuse(H:r1.p2) dés=(4,3)->col. 3 ; J6(I): Abatteuse(O:r4.p5) dés=(1,2)->col. 1
  - `C1-Public` (46a fin tour) — Paravents : J1(H): Bulldozer(E:r3.p4) dés=(2,4)->col. 2 ; J2(M): Abatteuse(R:r5.p4) dés=(1,4)->col. 1 ; J3(E): Bulldozer(I:r6.p2) dés=(3,4)->col. 3 ; J4(O): Bulldozer(M:r2.p5) dés=(1,4)->col. 1 ; J5(R): Abatteuse(I:r6.p3) dés=(4,3)->col. 3 ; J6(I): Bulldozer(R:r5.p3) dés=(1,2)->col. 1
  - `C2` (47a fin tour) — Paravents : J1(H): Bulldozer(E:r3.p4) dés=(2,4)->col. 2 ; J2(M): Abatteuse(R:r5.p4) dés=(1,4)->col. 1 ; J3(E): Bulldozer(I:r6.p3) dés=(3,4)->col. 3 ; J4(O): Bulldozer(M:r2.p5) dés=(1,4)->col. 1 ; J5(R): Abatteuse(I:r6.p3) dés=(4,3)->col. 3 ; J6(I): Bulldozer(R:r5.p3) dés=(1,2)->col. 1
  - `B` (48a fin tour) — Paravents : J1(H): Bulldozer(R:r5.p3) dés=(2,4)->col. 2 ; J2(M): Abatteuse(R:r5.p4) dés=(1,4)->col. 1 ; J3(E): Bulldozer(M:r2.p3) dés=(3,4)->col. 3 ; J4(O): Abatteuse(E:r3.p1) dés=(1,4)->col. 1 ; J5(R): Le Patron (4,3) ; J6(I): Bulldozer(O:r4.p2) dés=(1,2)->col. 1

| Régime | Poses `2.1` | Poses `2.2` Réflexion | Poses `2.2` Définitif (⚡ réajustements) | Résolution `3.1–5.2` (Projets, Ouverture, Actions) | Coupe / Démont. / Reste |
|---|---|---|---|---|---|
| `A` | J1(H): Rêve(col. 6), J2(M): Lisière(G7#1), J3(E): Rêve(col. 6), J4(O): Lisière(G5#7), J5(R): Lisière(G5#7), J6(I): Forêt(I:r6.p4) | J1(H): Lisière(G7#1), J2(M): Forêt(E:r3.p5), J3(E): Forêt(E:r3.p5), J4(O): Forêt(I:r6.p4), J5(R): Forêt(I:r6.p4), J6(I): Forêt(E:r3.p5) | J1(H): Lisière(G7#1), J2(M): Forêt(E:r3.p5), J3(E): Forêt(E:r3.p5), J4(O): Forêt(I:r6.p4), J5(R): Forêt(I:r6.p4), J6(I): Forêt(E:r3.p5) | 3.1: Construction(G7#1), Construction(G5#7) · Engagement standard · J5(R) Croc->Forêt(E:r3.p5) | **-11 a.** / 0 dém. → `38 a.` |
| `C1-Public` | J1(H): Lisière(G14#8), J2(M): Forêt(R:r5.p4), J3(E): Forêt(R:r5.p5), J4(O): Forêt(R:r5.p5), J5(R): Forêt(R:r5.p5), J6(I): Lisière(G14#8) | J1(H): Lisière(G6#6), J2(M): Forêt(R:r5.p4), J3(E): Forêt(I:r6.p1), J4(O): Lisière(G8#2), J5(R): Lisière(G6#6), J6(I): Forêt(R:r5.p3) | J1(H): Lisière(G6#6), J2(M): Forêt(R:r5.p4), J3(E): Forêt(H:r1.p5), J4(O): Forêt(H:r1.p5), J5(R): Lisière(G6#6), J6(I): Forêt(R:r5.p3) **(⚡ J3(E): Forêt(I:r6.p1) -> Forêt(H:r1.p5); J4(O): Lisière(G8#2) -> Forêt(H:r1.p5))** | 3.1: Construction(G6#6), Construction(G14#8) · Engagement standard · J5(R) Croc->Forêt(H:r1.p5) | **-4 a.** / 0 dém. → `46 a.` |
| `C2` | J1(H): Forêt(H:r1.p5), J2(M): Forêt(R:r5.p4), J3(E): Forêt(R:r5.p3), J4(O): Lisière(G6#6), J5(R): Forêt(R:r5.p4), J6(I): Forêt(R:r5.p3) | J1(H): Lisière(G14#8), J2(M): Lisière(G14#8), J3(E): Forêt(H:r1.p5), J4(O): Forêt(R:r5.p5), J5(R): Lisière(G6#6), J6(I): Forêt(R:r5.p4) | J1(H): Lisière(G14#8), J2(M): Lisière(G14#8), J3(E): Forêt(H:r1.p5), J4(O): Forêt(R:r5.p5), J5(R): Lisière(G6#6), J6(I): Forêt(R:r5.p4) | 3.1: Construction(G6#6), Construction(G14#8) · Engagement standard · J5(R) Croc->Forêt(H:r1.p5) | **-4 a.** / 0 dém. → `47 a.` |
| `B` | J1(H): Forêt(R:r5.p4), J2(M): Lisière(R7#3), J3(E): Forêt(E:r3.p1), J4(O): Lisière(R9#4), J5(R): Forêt(R:r5.p4), J6(I): Lisière(R6#11) | J1(H): Lisière(R9#4), J2(M): Lisière(R3#0), J3(E): Forêt(E:r3.p1), J4(O): Lisière(R3#0), J5(R): Lisière(R7#3), J6(I): Lisière(R6#11) | J1(H): Lisière(R9#4), J2(M): Lisière(R3#0), J3(E): Forêt(E:r3.p1), J4(O): Lisière(R3#0), J5(R): Lisière(R7#3), J6(I): Lisière(R6#11) | 3.1: Construction(R3#0), Construction(R7#3), Construction(R9#4), Construction(R6#11) · Engagement standard | **-5 a.** / 1 dém. → `48 a.` |

#### Tour 5

- **État & Paravents par régime** *(après divergence d'historique aux tours précédents)* :
  - `A` (32a fin tour) — Paravents : J1(H): Bulldozer(E:r3.p4) dés=(4,5)->col. 4 ; J2(M): Bulldozer(R:r5.p4) dés=(3,2)->col. 2 ; J3(E): Abatteuse(H:r1.p2) dés=(1,5)->col. 1 ; J4(O): Bulldozer(I:r6.p3) dés=(2,2)->col. 2 ; J5(R): Abatteuse(I:r6.p3) dés=(6,3)->col. 3 ; J6(I): Bulldozer(H:r1.p2) dés=(3,3)->col. 3
  - `C1-Public` (44a fin tour) — Paravents : J1(H): Bulldozer(I:r6.p2) dés=(4,5)->col. 4 ; J2(M): Bulldozer(H:r1.p2) dés=(3,2)->col. 2 ; J3(E): Bulldozer(M:r2.p5) dés=(1,5)->col. 1 ; J4(O): Bulldozer(R:r5.p4) dés=(2,2)->col. 2 ; J5(R): Abatteuse(H:r1.p4) dés=(6,3)->col. 3 ; J6(I): Le Patron (3,3)
  - `C2` (42a fin tour) — Paravents : J1(H): Bulldozer(I:r6.p3) dés=(4,5)->col. 4 ; J2(M): Bulldozer(H:r1.p2) dés=(3,2)->col. 2 ; J3(E): Bulldozer(M:r2.p5) dés=(1,5)->col. 1 ; J4(O): Bulldozer(R:r5.p4) dés=(2,2)->col. 2 ; J5(R): Abatteuse(H:r1.p4) dés=(6,3)->col. 3 ; J6(I): Le Patron (3,3)
  - `B` (42a fin tour) — Paravents : J1(H): Bulldozer(R:r5.p4) dés=(4,5)->col. 4 ; J2(M): Abatteuse(I:r6.p3) dés=(3,2)->col. 2 ; J3(E): Abatteuse(E:r3.p1) dés=(1,5)->col. 1 ; J4(O): Le Patron (2,2) ; J5(R): Bulldozer(E:r3.p1) dés=(6,3)->col. 3 ; J6(I): Abatteuse(H:r1.p3) dés=(3,3)->col. 3

| Régime | Poses `2.1` | Poses `2.2` Réflexion | Poses `2.2` Définitif (⚡ réajustements) | Résolution `3.1–5.2` (Projets, Ouverture, Actions) | Coupe / Démont. / Reste |
|---|---|---|---|---|---|
| `A` | J1(H): Forêt(R:r5.p4), J2(M): Lisière(R7#3), J3(E): Lisière(R7#3), J4(O): Forêt(R:r5.p4), J5(R): Rêve(col. 5), J6(I): Forêt(R:r5.p4) | J1(H): Lisière(R9#4), J2(M): Lisière(R3#0), J3(E): Rêve(col. 5), J4(O): Lisière(R9#4), J5(R): Forêt(I:r6.p5), J6(I): Lisière(R3#0) | J1(H): Lisière(R9#4), J2(M): Lisière(R3#0), J3(E): Rêve(col. 5), J4(O): Lisière(R9#4), J5(R): Forêt(I:r6.p5), J6(I): Lisière(R3#0) | 3.1: Construction(R3#0), Construction(R7#3), Construction(R9#4) · Engagement standard · J5(R) Croc->Forêt(I:r6.p5) | **-7 a.** / 0 dém. → `32 a.` |
| `C1-Public` | J1(H): Forêt(R:r5.p5), J2(M): Forêt(M:r2.p5), J3(E): Rêve(col. 6), J4(O): Forêt(O:r4.p5), J5(R): Rêve(col. 6), J6(I): Forêt(R:r5.p5) | J1(H): Forêt(O:r4.p5), J2(M): Forêt(O:r4.p5), J3(E): Lisière(G8#2), J4(O): Forêt(M:r2.p5), J5(R): Lisière(G8#2), J6(I): Forêt(M:r2.p5) | J1(H): Forêt(O:r4.p5), J2(M): Forêt(O:r4.p5), J3(E): Lisière(G8#2), J4(O): Forêt(M:r2.p5), J5(R): Lisière(G8#2), J6(I): Forêt(M:r2.p5) | 3.1: Construction(G8#2) · Le Patron inspecte r6(I) ; Patron->Abatteuse(I:r6) col. 3 | **-3 a.** / 1 dém. → `44 a.` |
| `C2` | J1(H): Forêt(M:r2.p5), J2(M): Forêt(M:r2.p5), J3(E): Forêt(R:r5.p5), J4(O): Forêt(R:r5.p5), J5(R): Rêve(col. 6), J6(I): Forêt(I:r6.p1) | J1(H): Forêt(E:r3.p5), J2(M): Forêt(E:r3.p5), J3(E): Forêt(E:r3.p5), J4(O): Lisière(G7#1), J5(R): Forêt(I:r6.p1), J6(I): Forêt(M:r2.p5) | J1(H): Forêt(E:r3.p5), J2(M): Forêt(E:r3.p5), J3(E): Forêt(E:r3.p5), J4(O): Forêt(M:r2.p1), J5(R): Forêt(I:r6.p1), J6(I): Forêt(M:r2.p5) **(⚡ J4(O): Lisière(G7#1) -> Forêt(M:r2.p1))** | Le Patron inspecte r6(I) ; Patron->Abatteuse(I:r6) col. 3 · J5(R) Croc->Forêt(E:r3.p5) | **-5 a.** / 1 dém. → `42 a.` |
| `B` | J1(H): Forêt(R:r5.p5), J2(M): Rêve(col. 6), J3(E): Forêt(E:r3.p1), J4(O): Forêt(R:r5.p5), J5(R): Forêt(R:r5.p5), J6(I): Forêt(I:r6.p4) | J1(H): Forêt(E:r3.p1), J2(M): Forêt(H:r1.p2), J3(E): Forêt(H:r1.p2), J4(O): Forêt(I:r6.p4), J5(R): Forêt(I:r6.p4), J6(I): Forêt(H:r1.p2) | J1(H): Forêt(E:r3.p1), J2(M): Forêt(H:r1.p2), J3(E): Rêve(col. 6), J4(O): Forêt(I:r6.p4), J5(R): Forêt(I:r6.p4), J6(I): Forêt(H:r1.p2) **(⚡ J3(E): Forêt(H:r1.p2) -> Rêve(col. 6))** | Le Patron inspecte r4(O) ; Patron->Abatteuse(O:r4) col. 2 ; Patron->Bulldozer(O:r4) col. 2 | **-7 a.** / 0 dém. → `42 a.` |

#### Tour 6

- **État & Paravents par régime** *(après divergence d'historique aux tours précédents)* :
  - `A` (24a fin tour) — Paravents : J1(H): Bulldozer(H:r1.p4) dés=(3,0)->col. 3 ; J2(M): Bulldozer(I:r6.p4) dés=(2,0)->col. 2 ; J3(E): Abatteuse(R:r5.p3) dés=(3,0)->col. 3 ; J4(O): Bulldozer(O:r4.p2) dés=(5,2)->col. 2 ; J5(R): Abatteuse(M:r2.p3) dés=(2,0)->col. 2 ; J6(I): Le Patron (6,0)
  - `C1-Public` (39a fin tour) — Paravents : J1(H): Le Patron (3,0) ; J2(M): Bulldozer(H:r1.p3) dés=(2,0)->col. 2 ; J3(E): Abatteuse(O:r4.p5) dés=(3,0)->col. 3 [Altérée] ; J4(O): Bulldozer(O:r4.p2) dés=(5,2)->col. 2 ; J5(R): Abatteuse(E:r3.p3) dés=(2,0)->col. 2 ; J6(I): Abatteuse(R:r5.p5) dés=(6,0)->col. 6
  - `C2` (35a fin tour) — Paravents : J1(H): Bulldozer(I:r6.p3) dés=(3,0)->col. 3 ; J2(M): Le Patron (2,0) ; J3(E): Bulldozer(M:r2.p5) dés=(3,0)->col. 3 ; J4(O): Bulldozer(O:r4.p2) dés=(5,2)->col. 2 ; J5(R): Abatteuse(E:r3.p3) dés=(2,0)->col. 2 ; J6(I): Abatteuse(R:r5.p5) dés=(6,0)->col. 6
  - `B` (35a fin tour) — Paravents : J1(H): Bulldozer(E:r3.p4) dés=(3,0)->col. 3 ; J2(M): Le Patron (2,0) ; J3(E): Bulldozer(R:r5.p4) dés=(3,0)->col. 3 ; J4(O): Abatteuse(R:r5.p4) dés=(5,2)->col. 2 ; J5(R): Abatteuse(O:r4.p5) dés=(2,0)->col. 2 ; J6(I): Bulldozer(I:r6.p2) dés=(6,0)->col. 6

| Régime | Poses `2.1` | Poses `2.2` Réflexion | Poses `2.2` Définitif (⚡ réajustements) | Résolution `3.1–5.2` (Projets, Ouverture, Actions) | Coupe / Démont. / Reste |
|---|---|---|---|---|---|
| `A` | J1(H): Forêt(E:r3.p5), J2(M): Forêt(H:r1.p5), J3(E): Forêt(E:r3.p5), J4(O): Forêt(H:r1.p5), J5(R): Lisière(M2#9), J6(I): Lisière(M2#9) | J1(H): Forêt(R:r5.p3), J2(M): Lisière(G12#5), J3(E): Forêt(R:r5.p3), J4(O): Lisière(G12#5), J5(R): Forêt(R:r5.p3), J6(I): Forêt(E:r3.p5) | J1(H): Forêt(R:r5.p3), J2(M): Lisière(G12#5), J3(E): Forêt(R:r5.p3), J4(O): Lisière(G12#5), J5(R): Forêt(R:r5.p3), J6(I): Forêt(E:r3.p5) | 3.1: Construction(G12#5), Construction(M2#9) · Engagement standard · J5(R) Croc->Forêt(E:r3.p5) | **-9 a.** / 1 dém. → `24 a.` |
| `C1-Public` | J1(H): Forêt(M:r2.p5), J2(M): Forêt(M:r2.p5), J3(E): Rêve(col. 6), J4(O): Rêve(col. 6), J5(R): Lisière(M2#9), J6(I): Lisière(M2#9) | J1(H): Forêt(H:r1.p5), J2(M): Forêt(O:r4.p3), J3(E): Forêt(H:r1.p5), J4(O): Forêt(O:r4.p3), J5(R): Forêt(H:r1.p4), J6(I): Forêt(M:r2.p5) | J1(H): Forêt(H:r1.p5), J2(M): Forêt(O:r4.p3), J3(E): Forêt(H:r1.p5), J4(O): Forêt(O:r4.p3), J5(R): Forêt(H:r1.p4), J6(I): Forêt(M:r2.p5) | 3.1: Construction(M2#9) · Engagement standard · J5(R) Croc->Forêt(H:r1.p4) | **-6 a.** / 1 dém. → `39 a.` |
| `C2` | J1(H): Forêt(M:r2.p5), J2(M): Forêt(M:r2.p5), J3(E): Rêve(col. 5), J4(O): Forêt(O:r4.p3), J5(R): Rêve(col. 5), J6(I): Forêt(I:r6.p5) | J1(H): Forêt(I:r6.p1), J2(M): Forêt(O:r4.p3), J3(E): Forêt(I:r6.p5), J4(O): Forêt(I:r6.p5), J5(R): Forêt(I:r6.p1), J6(I): Forêt(M:r2.p5) | J1(H): Forêt(I:r6.p1), J2(M): Forêt(O:r4.p3), J3(E): Forêt(I:r6.p5), J4(O): Forêt(I:r6.p5), J5(R): Forêt(I:r6.p1), J6(I): Forêt(M:r2.p5) | Engagement standard | **-9 a.** / 0 dém. → `35 a.` |
| `B` | J1(H): Forêt(O:r4.p5), J2(M): Forêt(M:r2.p1), J3(E): Forêt(R:r5.p4), J4(O): Forêt(O:r4.p5), J5(R): Forêt(R:r5.p4), J6(I): Forêt(R:r5.p4) | J1(H): Forêt(H:r1.p4), J2(M): Forêt(H:r1.p4), J3(E): Rêve(col. 6), J4(O): Rêve(col. 6), J5(R): Forêt(H:r1.p4), J6(I): Forêt(O:r4.p5) | J1(H): Forêt(H:r1.p4), J2(M): Forêt(E:r3.p5), J3(E): Forêt(E:r3.p5), J4(O): Forêt(E:r3.p5), J5(R): Forêt(H:r1.p4), J6(I): Forêt(O:r4.p5) **(⚡ J2(M): Forêt(H:r1.p4) -> Forêt(E:r3.p5); J3(E): Rêve(col. 6) -> Forêt(E:r3.p5); J4(O): Rêve(col. 6) -> Forêt(E:r3.p5))** | Engagement standard · J5(R) Croc->Forêt(E:r3.p5) | **-7 a.** / 0 dém. → `35 a.` |

#### Tour 7

- **État & Paravents par régime** *(après divergence d'historique aux tours précédents)* :
  - `A` (14a fin tour) — Paravents : J1(H): Abatteuse(O:r4.p2) dés=(6,0)->col. 6 ; J2(M): Bulldozer(I:r6.p4) dés=(6,0)->col. 6 ; J3(E): Sabotage (6,0) ; J4(O): Abatteuse(R:r5.p3) dés=(3,2)->col. 2 ; J5(R): Abatteuse(E:r3.p4) dés=(1,0)->col. 1 ; J6(I): Abatteuse(M:r2.p5) dés=(2,0)->col. 2
  - `C1-Public` (29a fin tour) — Paravents : J1(H): Abatteuse(O:r4.p3) dés=(6,0)->col. 6 ; J2(M): Abatteuse(E:r3.p4) dés=(6,0)->col. 6 ; J3(E): Abatteuse(R:r5.p5) dés=(6,0)->col. 6 [Altérée] ; J4(O): Bulldozer(R:r5.p5) dés=(3,2)->col. 2 ; J5(R): Abatteuse(I:r6.p3) dés=(1,0)->col. 1 ; J6(I): Le Patron (2,0)
  - `C2` (29a fin tour) — Paravents : J1(H): Bulldozer(E:r3.p3) dés=(6,0)->col. 6 ; J2(M): Abatteuse(E:r3.p3) dés=(6,0)->col. 6 ; J3(E): Bulldozer(O:r4.p2) dés=(6,0)->col. 6 [Altérée] ; J4(O): Bulldozer(M:r2.p5) dés=(3,2)->col. 2 ; J5(R): Bulldozer(R:r5.p4) dés=(1,0)->col. 1 ; J6(I): Le Patron (2,0)
  - `B` (32a fin tour) — Paravents : J1(H): Bulldozer(H:r1.p1) dés=(6,0)->col. 6 ; J2(M): Abatteuse(O:r4.p5) dés=(6,0)->col. 6 ; J3(E): Sabotage (6,0) ; J4(O): Bulldozer(E:r3.p4) dés=(3,2)->col. 2 ; J5(R): Bulldozer(O:r4.p5) dés=(1,0)->col. 1 ; J6(I): Le Patron (2,0)

| Régime | Poses `2.1` | Poses `2.2` Réflexion | Poses `2.2` Définitif (⚡ réajustements) | Résolution `3.1–5.2` (Projets, Ouverture, Actions) | Coupe / Démont. / Reste |
|---|---|---|---|---|---|
| `A` | J1(H): Forêt(H:r1.p5), J2(M): Forêt(H:r1.p5), J3(E): Rêve(col. 6), J4(O): Forêt(O:r4.p2), J5(R): Forêt(R:r5.p3), J6(I): Forêt(H:r1.p5) | J1(H): Forêt(I:r6.p4), J2(M): Forêt(O:r4.p2), J3(E): Forêt(I:r6.p4), J4(O): Forêt(R:r5.p3), J5(R): Rêve(col. 6), J6(I): Forêt(O:r4.p2) | J1(H): Forêt(I:r6.p4), J2(M): Forêt(O:r4.p2), J3(E): Forêt(I:r6.p4), J4(O): Forêt(I:r6.p4), J5(R): Forêt(R:r5.p3), J6(I): Forêt(O:r4.p2) **(⚡ J4(O): Forêt(R:r5.p3) -> Forêt(I:r6.p4); J5(R): Rêve(col. 6) -> Forêt(R:r5.p3))** | Engagement standard · J3(E) Sabotage->Abatteuse(M:r2) [Sabotage] | **-10 a.** / 0 dém. → `14 a.` |
| `C1-Public` | J1(H): Lisière(R7#3), J2(M): Lisière(R7#3), J3(E): Forêt(E:r3.p5), J4(O): Forêt(O:r4.p5), J5(R): Forêt(R:r5.p4), J6(I): Forêt(I:r6.p3) | J1(H): Forêt(E:r3.p5), J2(M): Forêt(E:r3.p5), J3(E): Forêt(I:r6.p3), J4(O): Forêt(E:r3.p5), J5(R): Forêt(I:r6.p3), J6(I): Forêt(O:r4.p5) | J1(H): Forêt(I:r6.p3), J2(M): Forêt(E:r3.p5), J3(E): Forêt(E:r3.p5), J4(O): Forêt(O:r4.p5), J5(R): Forêt(R:r5.p4), J6(I): Forêt(O:r4.p5) **(⚡ J1(H): Forêt(E:r3.p5) -> Forêt(I:r6.p3); J3(E): Forêt(I:r6.p3) -> Forêt(E:r3.p5); J4(O): Forêt(E:r3.p5) -> Forêt(O:r4.p5); J5(R): Forêt(I:r6.p3) -> Forêt(R:r5.p4))** | 3.1: Construction(R7#3) · Engagement standard · J5(R) Croc->Forêt(O:r4.p5) | **-11 a.** / 0 dém. → `29 a.` |
| `C2` | J1(H): Forêt(R:r5.p4), J2(M): Rêve(col. 5), J3(E): Rêve(col. 5), J4(O): Lisière(R9#4), J5(R): Forêt(R:r5.p4), J6(I): Forêt(I:r6.p4) | J1(H): Lisière(R9#4), J2(M): Forêt(I:r6.p4), J3(E): Forêt(R:r5.p4), J4(O): Lisière(R7#3), J5(R): Lisière(R7#3), J6(I): Forêt(I:r6.p4) | J1(H): Lisière(R9#4), J2(M): Forêt(I:r6.p4), J3(E): Forêt(R:r5.p4), J4(O): Lisière(R7#3), J5(R): Lisière(R7#3), J6(I): Forêt(I:r6.p4) | 3.1: Construction(R7#3), Construction(R9#4) · Engagement standard | **-7 a.** / 1 dém. → `29 a.` |
| `B` | J1(H): Forêt(O:r4.p5), J2(M): Forêt(O:r4.p5), J3(E): Rêve(col. 6), J4(O): Rêve(col. 6), J5(R): Forêt(O:r4.p5), J6(I): Forêt(I:r6.p5) | J1(H): Forêt(I:r6.p5), J2(M): Lisière(M2#9), J3(E): Forêt(I:r6.p5), J4(O): Forêt(H:r1.p1), J5(R): Forêt(H:r1.p1), J6(I): Forêt(I:r6.p3) | J1(H): Forêt(I:r6.p5), J2(M): Lisière(M2#9), J3(E): Forêt(I:r6.p5), J4(O): Forêt(H:r1.p1), J5(R): Forêt(H:r1.p1), J6(I): Lisière(M2#9) **(⚡ J6(I): Forêt(I:r6.p3) -> Lisière(M2#9))** | 3.1: Construction(M2#9) · Engagement standard · J3(E) Sabotage->Abatteuse(O:r4) [Sabotage] | **-4 a.** / 0 dém. → `32 a.` |

#### Tour 8

- **État & Paravents par régime** *(après divergence d'historique aux tours précédents)* :
  - `A` (8a fin tour) — Paravents : J1(H): Abatteuse(R:r5.p3) dés=(5,0)->col. 5 ; J2(M): Abatteuse(H:r1.p5) dés=(1,0)->col. 1 ; J3(E): Bulldozer(R:r5.p3) dés=(3,0)->col. 3 ; J4(O): Sabotage (6,5) ; J5(R): Bulldozer(E:r3.p5) dés=(6,0)->col. 6 ; J6(I): Bulldozer(M:r2.p3) dés=(4,0)->col. 4
  - `C1-Public` (25a fin tour) — Paravents : J1(H): Abatteuse(H:r1.p4) dés=(5,0)->col. 5 ; J2(M): Abatteuse(M:r2.p5) dés=(1,0)->col. 1 ; J3(E): Bulldozer(M:r2.p5) dés=(3,0)->col. 3 ; J4(O): Abatteuse(I:r6.p4) dés=(6,5)->col. 5 ; J5(R): Bulldozer(I:r6.p4) dés=(6,0)->col. 6 ; J6(I): Le Patron (4,0)
  - `C2` (24a fin tour) — Paravents : J1(H): Abatteuse(R:r5.p4) dés=(5,0)->col. 5 ; J2(M): Abatteuse(M:r2.p5) dés=(1,0)->col. 1 ; J3(E): Bulldozer(H:r1.p3) dés=(3,0)->col. 3 [Altérée] ; J4(O): Abatteuse(H:r1.p5) dés=(6,5)->col. 5 ; J5(R): Bulldozer(I:r6.p4) dés=(6,0)->col. 6 ; J6(I): Bulldozer(R:r5.p4) dés=(4,0)->col. 4
  - `B` (28a fin tour) — Paravents : J1(H): Bulldozer(E:r3.p4) dés=(5,0)->col. 5 ; J2(M): Abatteuse(R:r5.p3) dés=(1,0)->col. 1 ; J3(E): Bulldozer(M:r2.p5) dés=(3,0)->col. 3 ; J4(O): Sabotage (6,5) ; J5(R): Abatteuse(E:r3.p4) dés=(6,0)->col. 6 ; J6(I): Abatteuse(I:r6.p5) dés=(4,0)->col. 4

| Régime | Poses `2.1` | Poses `2.2` Réflexion | Poses `2.2` Définitif (⚡ réajustements) | Résolution `3.1–5.2` (Projets, Ouverture, Actions) | Coupe / Démont. / Reste |
|---|---|---|---|---|---|
| `A` | J1(H): Forêt(H:r1.p5), J2(M): Forêt(M:r2.p3), J3(E): Forêt(H:r1.p5), J4(O): Forêt(R:r5.p3), J5(R): Forêt(R:r5.p3), J6(I): Forêt(I:r6.p1) | J1(H): Lisière(R7#3), J2(M): Forêt(I:r6.p1), J3(E): Rêve(col. 4), J4(O): Lisière(R7#3), J5(R): Rêve(col. 4), J6(I): Forêt(M:r2.p3) | J1(H): Lisière(R7#3), J2(M): Forêt(I:r6.p1), J3(E): Rêve(col. 4), J4(O): Lisière(R7#3), J5(R): Rêve(col. 4), J6(I): Forêt(M:r2.p3) | 3.1: Construction(R7#3) · Engagement standard · J4(O) Sabotage->Bulldozer(R:r5) [Sabotage] | **-6 a.** / 0 dém. → `8 a.` |
| `C1-Public` | J1(H): Forêt(I:r6.p5), J2(M): Forêt(M:r2.p5), J3(E): Rêve(col. 6), J4(O): Forêt(I:r6.p5), J5(R): Forêt(I:r6.p5), J6(I): Rêve(col. 6) | J1(H): Forêt(H:r1.p4), J2(M): Forêt(M:r2.p5), J3(E): Forêt(M:r2.p5), J4(O): Forêt(H:r1.p4), J5(R): Forêt(H:r1.p4), J6(I): Forêt(M:r2.p5) | J1(H): Forêt(M:r2.p5), J2(M): Forêt(H:r1.p4), J3(E): Forêt(M:r2.p5), J4(O): Forêt(H:r1.p4), J5(R): Forêt(H:r1.p4), J6(I): Forêt(E:r3.p3) **(⚡ J1(H): Forêt(H:r1.p4) -> Forêt(M:r2.p5); J2(M): Forêt(M:r2.p5) -> Forêt(H:r1.p4); J6(I): Forêt(M:r2.p5) -> Forêt(E:r3.p3))** | Engagement standard | **-4 a.** / 1 dém. → `25 a.` |
| `C2` | J1(H): Forêt(O:r4.p3), J2(M): Forêt(I:r6.p5), J3(E): Forêt(H:r1.p5), J4(O): Forêt(I:r6.p5), J5(R): Forêt(I:r6.p5), J6(I): Rêve(col. 5) | J1(H): Forêt(R:r5.p4), J2(M): Forêt(M:r2.p5), J3(E): Forêt(O:r4.p3), J4(O): Forêt(H:r1.p5), J5(R): Forêt(O:r4.p3), J6(I): Forêt(H:r1.p5) | J1(H): Rêve(col. 5), J2(M): Forêt(R:r5.p4), J3(E): Forêt(H:r1.p5), J4(O): Forêt(R:r5.p4), J5(R): Forêt(H:r1.p5), J6(I): Forêt(R:r5.p4) **(⚡ J1(H): Forêt(R:r5.p4) -> Rêve(col. 5); J2(M): Forêt(M:r2.p5) -> Forêt(R:r5.p4); J3(E): Forêt(O:r4.p3) -> Forêt(H:r1.p5); J4(O): Forêt(H:r1.p5) -> Forêt(R:r5.p4); J5(R): Forêt(O:r4.p3) -> Forêt(H:r1.p5); J6(I): Forêt(H:r1.p5) -> Forêt(R:r5.p4))** | Engagement standard | **-5 a.** / 0 dém. → `24 a.` |
| `B` | J1(H): Forêt(E:r3.p5), J2(M): Forêt(M:r2.p3), J3(E): Forêt(E:r3.p5), J4(O): Forêt(O:r4.p2), J5(R): Forêt(R:r5.p3), J6(I): Rêve(col. 6) | J1(H): Forêt(M:r2.p3), J2(M): Forêt(E:r3.p5), J3(E): Forêt(M:r2.p3), J4(O): Forêt(O:r4.p2), J5(R): Rêve(col. 6), J6(I): Forêt(R:r5.p3) | J1(H): Forêt(M:r2.p3), J2(M): Forêt(E:r3.p5), J3(E): Forêt(M:r2.p3), J4(O): Forêt(O:r4.p2), J5(R): Rêve(col. 6), J6(I): Forêt(R:r5.p3) | Engagement standard · J4(O) Sabotage->Bulldozer(R:r5) [Sabotage] | **-5 a.** / 0 dém. → `28 a.` |

---

## Cas 2 — Limite du silence (friction incompressible)

> B surpasse nettement C2 sur une urgence asymétrique ou multiple qui n'a pas pu circuler par les seuls signaux silencieux.

- **Identifiant du tirage** : `suite_v8_1_evaluation_globale_multicritere__02_coordination_paravent_5_regimes__twin04_N5-HEMRI_r248` | **Cercle** : `N5-HEMRI` (5 joueurs : J1:H — J2:E — J3:M — J4:R — J5:I · dotation initiale `55` arbres) | **Graine** : `seed=20261210, rep=248`

### Bilan final comparé sur ce même tirage

| Régime | Arbres sauvés | Taux de survie | Écart vs `A` | Fin de partie | Tour de clôture |
|---|---:|---:|---:|---|---:|
| **`A`** | `2 / 55` | **3.64 %** | +0.00 pts | Tour 8 atteint | `T8` |
| **`C1-Public`** | `20 / 55` | **36.36 %** | +32.72 pts | Tour 8 atteint | `T8` |
| **`C2`** | `14 / 55` | **25.45 %** | +21.81 pts | Tour 8 atteint | `T8` |
| **`B`** | `29 / 55` | **52.73 %** | +49.09 pts | Tour 8 atteint | `T8` |

### Chronique pas à pas (Tour par Tour sous `A`, `C1-Public`, `C2`, `B`)

#### Tour 1

- **Plateau commun début `T1`** : 55 arbres (r1(H): 11a [Ab@p3 Bu@p2] · r2(E): 11a [Ab@p3[Alt] Bu@p2] · r3(M): 11a [Ab@p3 Bu@p2] · r4(R): 11a [Ab@p3 Bu@p2] Piège:p4 · r5(I): 11a [Ab@p3 Bu@p2]) | Campement=5 Sab.
- **Paravents tirés (communs aux régimes)** : J1(H): Bulldozer(I:r5.p2) dés=(4,5)->col. 4 ; J2(E): Abatteuse(E:r2.p3) dés=(6,3)->col. 3 [Altérée] ; J3(M): Abatteuse(H:r1.p3) dés=(3,5)->col. 3 ; J4(R): Bulldozer(H:r1.p2) dés=(2,3)->col. 2 ; J5(I): Bulldozer(M:r3.p2) dés=(3,4)->col. 3

| Régime | Poses `2.1` | Poses `2.2` Réflexion | Poses `2.2` Définitif (⚡ réajustements) | Résolution `3.1–5.2` (Projets, Ouverture, Actions) | Coupe / Démont. / Reste |
|---|---|---|---|---|---|
| `A` | J1(H): Lisière(M2#7), J2(E): Lisière(R7#2), J3(M): Lisière(R7#2), J4(R): Lisière(M2#7), J5(I): Lisière(M4#8) | J1(H): Lisière(R1#0), J2(E): Lisière(R1#0), J3(M): Lisière(M4#8), J4(R): Lisière(R6#9), J5(I): Lisière(R6#9) | J1(H): Lisière(R1#0), J2(E): Lisière(R1#0), J3(M): Lisière(M4#8), J4(R): Lisière(R6#9), J5(I): Lisière(R6#9) | 3.1: Construction(R1#0), Construction(R7#2), Construction(M2#7), Construction(M4#8), Construction(R6#9) · Engagement standard | **-9 a.** / 0 dém. → `46 a.` |
| `C1-Public` | J1(H): Lisière(M2#7), J2(E): Lisière(R7#2), J3(M): Lisière(R7#2), J4(R): Lisière(M2#7), J5(I): Lisière(M4#8) | J1(H): Forêt(E:r2.p2), J2(E): Forêt(E:r2.p2), J3(M): Lisière(M4#8), J4(R): Lisière(R6#9), J5(I): Lisière(R6#9) | J1(H): Forêt(E:r2.p2), J2(E): Forêt(E:r2.p2), J3(M): Lisière(M4#8), J4(R): Lisière(R6#9), J5(I): Lisière(R6#9) | 3.1: Construction(R7#2), Construction(M2#7), Construction(M4#8), Construction(R6#9) · Engagement standard | **-7 a.** / 0 dém. → `48 a.` |
| `C2` | J1(H): Lisière(M4#8), J2(E): Forêt(E:r2.p2), J3(M): Lisière(R7#2), J4(R): Lisière(M2#7), J5(I): Lisière(M4#8) | J1(H): Forêt(E:r2.p2), J2(E): Lisière(R1#0), J3(M): Lisière(R1#0), J4(R): Lisière(R7#2), J5(I): Lisière(M2#7) | J1(H): Forêt(E:r2.p2), J2(E): Lisière(R1#0), J3(M): Lisière(R1#0), J4(R): Lisière(R7#2), J5(I): Lisière(M2#7) | 3.1: Construction(R1#0), Construction(R7#2), Construction(M2#7), Construction(M4#8) · Engagement standard | **-7 a.** / 0 dém. → `48 a.` |
| `B` | J1(H): Forêt(M:r3.p1), J2(E): Forêt(E:r2.p2), J3(M): Forêt(M:r3.p1), J4(R): Lisière(M2#7), J5(I): Lisière(M2#7) | J1(H): Lisière(M4#8), J2(E): Lisière(R6#9), J3(M): Lisière(M4#8), J4(R): Forêt(E:r2.p2), J5(I): Lisière(R6#9) | J1(H): Lisière(M4#8), J2(E): Lisière(R6#9), J3(M): Lisière(M4#8), J4(R): Forêt(E:r2.p2), J5(I): Lisière(R6#9) | 3.1: Construction(M2#7), Construction(M4#8), Construction(R6#9) · Engagement standard | **-6 a.** / 0 dém. → `49 a.` |

#### Tour 2 — 🎯 TOUR CHARNIÈRE DE DIVERGENCE

- **Paravents tirés (communs aux régimes)** : J1(H): Bulldozer(R:r4.p2) dés=(2,4)->col. 2 ; J2(E): Abatteuse(M:r3.p3) dés=(2,3)->col. 2 ; J3(M): Abatteuse(I:r5.p3) dés=(4,3)->col. 3 ; J4(R): Bulldozer(M:r3.p2) dés=(6,3)->col. 3 ; J5(I): Le Patron (1,1)

| Régime | Poses `2.1` | Poses `2.2` Réflexion | Poses `2.2` Définitif (⚡ réajustements) | Résolution `3.1–5.2` (Projets, Ouverture, Actions) | Coupe / Démont. / Reste |
|---|---|---|---|---|---|
| `A` | J1(H): Lisière(G1#4), J2(E): Campement, J3(M): Lisière(G1#4), J4(R): Lisière(G14#6), J5(I): Lisière(G14#6) | J1(H): Forêt(H:r1.p3), J2(E): Lisière(G8#3), J3(M): Forêt(H:r1.p3), J4(R): Campement, J5(I): Lisière(G8#3) | J1(H): Forêt(H:r1.p3), J2(E): Lisière(G8#3), J3(M): Forêt(H:r1.p3), J4(R): Campement, J5(I): Lisière(G8#3) | 3.1: Construction(G8#3), Construction(G1#4), Construction(G14#6), Campement(Sabotage semé au sac) · Le Patron inspecte r5(I) ; Patron->Bulldozer(I:r5) col. 1 | **-7 a.** / 1 dém. → `40 a.` |
| `C1-Public` | J1(H): Forêt(M:r3.p4), J2(E): Rêve(col. 6), J3(M): Forêt(M:r3.p4), J4(R): Forêt(R:r4.p3), J5(I): Forêt(I:r5.p2) | J1(H): Lisière(G14#6), J2(E): Forêt(M:r3.p4), J3(M): Lisière(G14#6), J4(R): Forêt(I:r5.p2), J5(I): Forêt(I:r5.p3) | J1(H): Lisière(G14#6), J2(E): Forêt(M:r3.p4), J3(M): Lisière(G14#6), J4(R): Rêve(col. 6), J5(I): Forêt(I:r5.p3) **(⚡ J4(R): Forêt(I:r5.p2) -> Rêve(col. 6))** | 3.1: Construction(G14#6) · Le Patron inspecte r5(I) ; Patron->Bulldozer(I:r5) col. 1 | **-2 a.** / 0 dém. → `47 a.` |
| `C2` | J1(H): Forêt(R:r4.p3), J2(E): Rêve(col. 6), J3(M): Campement, J4(R): Campement, J5(I): Forêt(I:r5.p2) | J1(H): Forêt(M:r3.p4), J2(E): Forêt(M:r3.p4), J3(M): Forêt(I:r5.p2), J4(R): Forêt(I:r5.p3), J5(I): Forêt(I:r5.p3) | J1(H): Rêve(col. 6), J2(E): Forêt(M:r3.p4), J3(M): Forêt(I:r5.p2), J4(R): Forêt(I:r5.p3), J5(I): Forêt(I:r5.p3) **(⚡ J1(H): Forêt(M:r3.p4) -> Rêve(col. 6))** | 3.1: Campement(Sabotage semé au sac) · Le Patron inspecte r5(I) ; Patron->Bulldozer(I:r5) col. 1 | **-6 a.** / 1 dém. → `42 a.` |
| `B` | J1(H): Forêt(M:r3.p1), J2(E): Forêt(E:r2.p5), J3(M): Forêt(M:r3.p1), J4(R): Forêt(R:r4.p3), J5(I): Forêt(I:r5.p2) | J1(H): Lisière(G14#6), J2(E): Forêt(M:r3.p4), J3(M): Forêt(M:r3.p4), J4(R): Lisière(G14#6), J5(I): Forêt(M:r3.p4) | J1(H): Lisière(G14#6), J2(E): Forêt(M:r3.p4), J3(M): Forêt(M:r3.p4), J4(R): Lisière(G14#6), J5(I): Forêt(M:r3.p4) | 3.1: Construction(G14#6) · Le Patron inspecte r5(I) ; Patron->Bulldozer(I:r5) col. 1 | **-2 a.** / 0 dém. → `48 a.` |

#### Tour 3

- **État & Paravents par régime** *(après divergence d'historique aux tours précédents)* :
  - `A` (35a fin tour) — Paravents : J1(H): Abatteuse(M:r3.p4) dés=(3,2)->col. 2 ; J2(E): Bulldozer(H:r1.p3) dés=(5,2)->col. 2 ; J3(M): Bulldozer(E:r2.p2) dés=(4,3)->col. 3 ; J4(R): Abatteuse(H:r1.p3) dés=(5,3)->col. 3 ; J5(I): Bulldozer(R:r4.p3) dés=(2,3)->col. 2
  - `C1-Public` (45a fin tour) — Paravents : J1(H): Abatteuse(M:r3.p3) dés=(3,2)->col. 2 ; J2(E): Abatteuse(R:r4.p3) dés=(5,2)->col. 2 ; J3(M): Bulldozer(H:r1.p3) dés=(4,3)->col. 3 ; J4(R): Le Patron (5,3) ; J5(I): Bulldozer(R:r4.p3) dés=(2,3)->col. 2
  - `C2` (34a fin tour) — Paravents : J1(H): Abatteuse(M:r3.p4) dés=(3,2)->col. 2 ; J2(E): Bulldozer(H:r1.p3) dés=(5,2)->col. 2 ; J3(M): Bulldozer(E:r2.p2) dés=(4,3)->col. 3 ; J4(R): Abatteuse(H:r1.p3) dés=(5,3)->col. 3 ; J5(I): Bulldozer(R:r4.p3) dés=(2,3)->col. 2
  - `B` (47a fin tour) — Paravents : J1(H): Bulldozer(R:r4.p3) dés=(3,2)->col. 2 ; J2(E): Abatteuse(R:r4.p3) dés=(5,2)->col. 2 ; J3(M): Bulldozer(H:r1.p2) dés=(4,3)->col. 3 ; J4(R): Le Patron (5,3) ; J5(I): Bulldozer(M:r3.p2) dés=(2,3)->col. 2

| Régime | Poses `2.1` | Poses `2.2` Réflexion | Poses `2.2` Définitif (⚡ réajustements) | Résolution `3.1–5.2` (Projets, Ouverture, Actions) | Coupe / Démont. / Reste |
|---|---|---|---|---|---|
| `A` | J1(H): Lisière(M2#7), J2(E): Rêve(col. 6), J3(M): Forêt(M:r3.p5), J4(R): Rêve(col. 6), J5(I): Lisière(M2#7) | J1(H): Forêt(I:r5.p5), J2(E): Forêt(M:r3.p5), J3(M): Forêt(M:r3.p5), J4(R): Lisière(G2#5), J5(I): Forêt(I:r5.p5) | J1(H): Forêt(I:r5.p5), J2(E): Forêt(M:r3.p5), J3(M): Forêt(M:r3.p5), J4(R): Forêt(H:r1.p3), J5(I): Forêt(I:r5.p5) **(⚡ J4(R): Lisière(G2#5) -> Forêt(H:r1.p3))** | 3.1: Construction(M2#7) · Engagement standard · J4(R) Croc->Forêt(I:r5.p5) | **-6 a.** / 0 dém. → `35 a.` |
| `C1-Public` | J1(H): Forêt(M:r3.p4), J2(E): Lisière(G8#3), J3(M): Forêt(M:r3.p4), J4(R): Campement, J5(I): Campement | J1(H): Forêt(M:r3.p4), J2(E): Lisière(G2#5), J3(M): Lisière(G1#4), J4(R): Lisière(G8#3), J5(I): Lisière(G1#4) | J1(H): Forêt(M:r3.p4), J2(E): Forêt(H:r1.p2), J3(M): Lisière(G1#4), J4(R): Lisière(G8#3), J5(I): Lisière(G1#4) **(⚡ J2(E): Lisière(G2#5) -> Forêt(H:r1.p2))** | 3.1: Construction(G8#3), Construction(G1#4), Campement(Sabotage semé au sac) · Le Patron inspecte r4(R) | **-3 a.** / 1 dém. → `45 a.` |
| `C2` | J1(H): Lisière(R6#9), J2(E): Lisière(R7#2), J3(M): Lisière(R7#2), J4(R): Lisière(M2#7), J5(I): Lisière(R6#9) | J1(H): Forêt(R:r4.p5), J2(E): Lisière(R2#1), J3(M): Lisière(M2#7), J4(R): Lisière(R2#1), J5(I): Forêt(R:r4.p5) | J1(H): Forêt(R:r4.p5), J2(E): Lisière(R2#1), J3(M): Lisière(M2#7), J4(R): Lisière(R2#1), J5(I): Forêt(R:r4.p5) | 3.1: Construction(R2#1), Construction(R7#2), Construction(M2#7), Construction(R6#9) · Engagement standard · J4(R) Croc->Forêt(R:r4.p5) | **-9 a.** / 0 dém. → `34 a.` |
| `B` | J1(H): Forêt(R:r4.p4), J2(E): Lisière(G8#3), J3(M): Forêt(M:r3.p3), J4(R): Forêt(R:r4.p4), J5(I): Forêt(I:r5.p4) | J1(H): Lisière(G8#3), J2(E): Forêt(M:r3.p3), J3(M): Forêt(R:r4.p4), J4(R): Forêt(H:r1.p1), J5(I): Forêt(H:r1.p1) | J1(H): Lisière(G8#3), J2(E): Forêt(M:r3.p3), J3(M): Forêt(R:r4.p4), J4(R): Forêt(H:r1.p1), J5(I): Forêt(H:r1.p1) | 3.1: Construction(G8#3) · Le Patron inspecte r4(R) · J4(R) Croc->Forêt(I:r5.p4) | **-1 a.** / 0 dém. → `47 a.` |

#### Tour 4

- **État & Paravents par régime** *(après divergence d'historique aux tours précédents)* :
  - `A` (27a fin tour) — Paravents : J1(H): Bulldozer(R:r4.p3) dés=(5,1)->col. 1 ; J2(E): Bulldozer(M:r3.p2) dés=(1,4)->col. 1 ; J3(M): Bulldozer(E:r2.p2) dés=(4,4)->col. 4 ; J4(R): Abatteuse(H:r1.p3) dés=(6,5)->col. 5 ; J5(I): Le Patron (1,4)
  - `C1-Public` (38a fin tour) — Paravents : J1(H): Abatteuse(R:r4.p4) dés=(5,1)->col. 1 ; J2(E): Bulldozer(M:r3.p2) dés=(1,4)->col. 1 ; J3(M): Bulldozer(H:r1.p3) dés=(4,4)->col. 4 ; J4(R): Bulldozer(R:r4.p4) dés=(6,5)->col. 5 ; J5(I): Abatteuse(H:r1.p3) dés=(1,4)->col. 1 [Altérée]
  - `C2` (30a fin tour) — Paravents : J1(H): Bulldozer(R:r4.p3) dés=(5,1)->col. 1 ; J2(E): Bulldozer(M:r3.p2) dés=(1,4)->col. 1 ; J3(M): Bulldozer(E:r2.p2) dés=(4,4)->col. 4 ; J4(R): Abatteuse(H:r1.p3) dés=(6,5)->col. 5 ; J5(I): Le Patron (1,4)
  - `B` (45a fin tour) — Paravents : J1(H): Bulldozer(R:r4.p3) dés=(5,1)->col. 1 ; J2(E): Abatteuse(I:r5.p2) dés=(1,4)->col. 1 ; J3(M): Bulldozer(E:r2.p3) dés=(4,4)->col. 4 ; J4(R): Bulldozer(H:r1.p2) dés=(6,5)->col. 5 ; J5(I): Abatteuse(M:r3.p4) dés=(1,4)->col. 1

| Régime | Poses `2.1` | Poses `2.2` Réflexion | Poses `2.2` Définitif (⚡ réajustements) | Résolution `3.1–5.2` (Projets, Ouverture, Actions) | Coupe / Démont. / Reste |
|---|---|---|---|---|---|
| `A` | J1(H): Lisière(R1#0), J2(E): Lisière(R7#2), J3(M): Lisière(R7#2), J4(R): Forêt(R:r4.p5), J5(I): Rêve(col. 5) | J1(H): Forêt(R:r4.p5), J2(E): Lisière(R2#1), J3(M): Lisière(R1#0), J4(R): Forêt(R:r4.p5), J5(I): Lisière(R2#1) | J1(H): Forêt(R:r4.p5), J2(E): Lisière(R2#1), J3(M): Lisière(R1#0), J4(R): Forêt(R:r4.p5), J5(I): Lisière(R2#1) | 3.1: Construction(R1#0), Construction(R2#1), Construction(R7#2) · Le Patron inspecte r5(I) ; Patron->Abatteuse(I:r5) col. 4 ; Patron->Bulldozer(I:r5) col. 1 · J4(R) Croc->Forêt(R:r4.p5) | **-9 a.** / 1 dém. → `27 a.` |
| `C1-Public` | J1(H): Forêt(H:r1.p1), J2(E): Forêt(E:r2.p5), J3(M): Rêve(col. 6), J4(R): Forêt(R:r4.p5), J5(I): Forêt(I:r5.p5) | J1(H): Lisière(G14#6), J2(E): Forêt(I:r5.p5), J3(M): Forêt(E:r2.p5), J4(R): Lisière(G14#6), J5(I): Forêt(R:r4.p5) | J1(H): Lisière(G14#6), J2(E): Forêt(I:r5.p5), J3(M): Forêt(E:r2.p5), J4(R): Lisière(G14#6), J5(I): Forêt(R:r4.p5) | 3.1: Construction(G14#6) · Engagement standard · J4(R) Croc->Forêt(I:r5.p5) | **-7 a.** / 0 dém. → `38 a.` |
| `C2` | J1(H): Forêt(R:r4.p3), J2(E): Rêve(col. 5), J3(M): Lisière(G1#4), J4(R): Lisière(G1#4), J5(I): Forêt(I:r5.p1) | J1(H): Forêt(R:r4.p3), J2(E): Forêt(M:r3.p2), J3(M): Forêt(R:r4.p3), J4(R): Forêt(I:r5.p1), J5(I): Rêve(col. 5) | J1(H): Forêt(R:r4.p3), J2(E): Forêt(M:r3.p2), J3(M): Rêve(col. 5), J4(R): Lisière(G14#6), J5(I): Lisière(G14#6) **(⚡ J3(M): Forêt(R:r4.p3) -> Rêve(col. 5); J4(R): Forêt(I:r5.p1) -> Lisière(G14#6); J5(I): Rêve(col. 5) -> Lisière(G14#6))** | 3.1: Construction(G1#4), Construction(G14#6) · Le Patron inspecte r5(I) ; Patron->Abatteuse(I:r5) col. 4 ; Patron->Bulldozer(I:r5) col. 1 | **-5 a.** / 0 dém. → `30 a.` |
| `B` | J1(H): Forêt(I:r5.p2), J2(E): Forêt(E:r2.p3), J3(M): Forêt(M:r3.p4), J4(R): Forêt(R:r4.p3), J5(I): Rêve(col. 6) | J1(H): Lisière(G1#4), J2(E): Forêt(M:r3.p4), J3(M): Forêt(E:r2.p3), J4(R): Forêt(E:r2.p3), J5(I): Forêt(M:r3.p4) | J1(H): Forêt(H:r1.p4), J2(E): Forêt(M:r3.p4), J3(M): Forêt(E:r2.p3), J4(R): Rêve(col. 6), J5(I): Forêt(M:r3.p4) **(⚡ J1(H): Lisière(G1#4) -> Forêt(H:r1.p4); J4(R): Forêt(E:r2.p3) -> Rêve(col. 6))** | Engagement standard | **-2 a.** / 0 dém. → `45 a.` |

#### Tour 5

- **État & Paravents par régime** *(après divergence d'historique aux tours précédents)* :
  - `A` (21a fin tour) — Paravents : J1(H): Bulldozer(E:r2.p3) dés=(4,2)->col. 2 ; J2(E): Bulldozer(R:r4.p4) dés=(2,5)->col. 2 ; J3(M): Sabotage (6,3) ; J4(R): Abatteuse(M:r3.p5) dés=(2,4)->col. 2 ; J5(I): Bulldozer(H:r1.p3) dés=(6,5)->col. 5
  - `C1-Public` (30a fin tour) — Paravents : J1(H): Abatteuse(R:r4.p4) dés=(4,2)->col. 2 ; J2(E): Abatteuse(H:r1.p1) dés=(2,5)->col. 2 ; J3(M): Abatteuse(E:r2.p2) dés=(6,3)->col. 3 ; J4(R): Bulldozer(E:r2.p2) dés=(2,4)->col. 2 ; J5(I): Le Patron (6,5)
  - `C2` (27a fin tour) — Paravents : J1(H): Bulldozer(R:r4.p3) dés=(4,2)->col. 2 ; J2(E): Bulldozer(M:r3.p3) dés=(2,5)->col. 2 ; J3(M): Sabotage (6,3) ; J4(R): Abatteuse(M:r3.p4) dés=(2,4)->col. 2 ; J5(I): Bulldozer(H:r1.p4) dés=(6,5)->col. 5
  - `B` (40a fin tour) — Paravents : J1(H): Abatteuse(I:r5.p4) dés=(4,2)->col. 2 ; J2(E): Bulldozer(R:r4.p3) dés=(2,5)->col. 2 ; J3(M): Abatteuse(E:r2.p2) dés=(6,3)->col. 3 ; J4(R): Bulldozer(M:r3.p3) dés=(2,4)->col. 2 ; J5(I): Abatteuse(R:r4.p3) dés=(6,5)->col. 5

| Régime | Poses `2.1` | Poses `2.2` Réflexion | Poses `2.2` Définitif (⚡ réajustements) | Résolution `3.1–5.2` (Projets, Ouverture, Actions) | Coupe / Démont. / Reste |
|---|---|---|---|---|---|
| `A` | J1(H): Forêt(I:r5.p5), J2(E): Rêve(col. 6), J3(M): Rêve(col. 4), J4(R): Lisière(M2#7), J5(I): Lisière(M2#7) | J1(H): Forêt(H:r1.p3), J2(E): Forêt(H:r1.p3), J3(M): Forêt(I:r5.p5), J4(R): Lisière(G2#5), J5(I): Rêve(col. 6) | J1(H): Forêt(H:r1.p3), J2(E): Rêve(col. 6), J3(M): Forêt(I:r5.p5), J4(R): Lisière(G2#5), J5(I): Lisière(G2#5) **(⚡ J2(E): Forêt(H:r1.p3) -> Rêve(col. 6); J5(I): Rêve(col. 6) -> Lisière(G2#5))** | 3.1: Construction(G2#5), Construction(M2#7) · Engagement standard · J3(M) Sabotage->Abatteuse(E:r2) [Sabotage] | **-9 a.** / 0 dém. → `21 a.` |
| `C1-Public` | J1(H): Forêt(I:r5.p5), J2(E): Lisière(R7#2), J3(M): Lisière(R7#2), J4(R): Rêve(col. 5), J5(I): Forêt(I:r5.p4) | J1(H): Forêt(I:r5.p5), J2(E): Forêt(E:r2.p1), J3(M): Forêt(E:r2.p1), J4(R): Forêt(H:r1.p1), J5(I): Forêt(I:r5.p4) | J1(H): Forêt(I:r5.p5), J2(E): Rêve(col. 5), J3(M): Forêt(E:r2.p1), J4(R): Forêt(H:r1.p1), J5(I): Forêt(H:r1.p1) **(⚡ J2(E): Forêt(E:r2.p1) -> Rêve(col. 5); J5(I): Forêt(I:r5.p4) -> Forêt(H:r1.p1))** | 3.1: Construction(R7#2) · Le Patron inspecte r5(I) ; Patron->Abatteuse(I:r5) col. 6 ; Patron->Bulldozer(I:r5) col. 5 | **-8 a.** / 1 dém. → `30 a.` |
| `C2` | J1(H): Forêt(I:r5.p1), J2(E): Lisière(G8#3), J3(M): Lisière(G8#3), J4(R): Forêt(R:r4.p5), J5(I): Forêt(I:r5.p1) | J1(H): Forêt(E:r2.p2), J2(E): Forêt(E:r2.p2), J3(M): Forêt(H:r1.p5), J4(R): Forêt(H:r1.p5), J5(I): Forêt(H:r1.p5) | J1(H): Forêt(E:r2.p2), J2(E): Forêt(E:r2.p2), J3(M): Forêt(H:r1.p5), J4(R): Forêt(H:r1.p5), J5(I): Forêt(H:r1.p5) | 3.1: Construction(G8#3) · Engagement standard · J3(M) Sabotage->Bulldozer(R:r4) [Sabotage] | **-5 a.** / 0 dém. → `27 a.` |
| `B` | J1(H): Forêt(I:r5.p5), J2(E): Forêt(E:r2.p1), J3(M): Forêt(M:r3.p4), J4(R): Forêt(R:r4.p4), J5(I): Forêt(I:r5.p5) | J1(H): Forêt(M:r3.p4), J2(E): Forêt(E:r2.p1), J3(M): Forêt(M:r3.p4), J4(R): Forêt(R:r4.p4), J5(I): Forêt(R:r4.p4) | J1(H): Forêt(M:r3.p4), J2(E): Forêt(E:r2.p1), J3(M): Forêt(M:r3.p4), J4(R): Forêt(R:r4.p4), J5(I): Forêt(R:r4.p4) | Engagement standard | **-5 a.** / 0 dém. → `40 a.` |

#### Tour 6

- **État & Paravents par régime** *(après divergence d'historique aux tours précédents)* :
  - `A` (14a fin tour) — Paravents : J1(H): Abatteuse(M:r3.p5) dés=(1,0)->col. 1 ; J2(E): Abatteuse(E:r2.p3) dés=(5,0)->col. 5 ; J3(M): Bulldozer(H:r1.p3) dés=(1,0)->col. 1 ; J4(R): Bulldozer(R:r4.p4) dés=(4,0)->col. 4 ; J5(I): Bulldozer(M:r3.p3) dés=(1,0)->col. 1
  - `C1-Public` (25a fin tour) — Paravents : J1(H): Abatteuse(R:r4.p4) dés=(1,0)->col. 1 ; J2(E): Le Patron (5,0) ; J3(M): Abatteuse(E:r2.p2) dés=(1,0)->col. 1 ; J4(R): Abatteuse(H:r1.p4) dés=(4,0)->col. 4 ; J5(I): Abatteuse(M:r3.p3) dés=(1,0)->col. 1
  - `C2` (23a fin tour) — Paravents : J1(H): Abatteuse(M:r3.p3) dés=(1,0)->col. 1 ; J2(E): Bulldozer(H:r1.p4) dés=(5,0)->col. 5 ; J3(M): Abatteuse(H:r1.p4) dés=(1,0)->col. 1 ; J4(R): Bulldozer(M:r3.p3) dés=(4,0)->col. 4 ; J5(I): Abatteuse(E:r2.p3) dés=(1,0)->col. 1 [Altérée]
  - `B` (35a fin tour) — Paravents : J1(H): Abatteuse(I:r5.p5) dés=(1,0)->col. 1 ; J2(E): Bulldozer(M:r3.p4) dés=(5,0)->col. 5 ; J3(M): Abatteuse(H:r1.p4) dés=(1,0)->col. 1 ; J4(R): Abatteuse(E:r2.p2) dés=(4,0)->col. 4 ; J5(I): Abatteuse(M:r3.p5) dés=(1,0)->col. 1

| Régime | Poses `2.1` | Poses `2.2` Réflexion | Poses `2.2` Définitif (⚡ réajustements) | Résolution `3.1–5.2` (Projets, Ouverture, Actions) | Coupe / Démont. / Reste |
|---|---|---|---|---|---|
| `A` | J1(H): Forêt(I:r5.p5), J2(E): Rêve(col. 5), J3(M): Forêt(M:r3.p5), J4(R): Forêt(R:r4.p4), J5(I): Forêt(I:r5.p5) | J1(H): Forêt(R:r4.p4), J2(E): Forêt(H:r1.p5), J3(M): Forêt(R:r4.p4), J4(R): Forêt(M:r3.p5), J5(I): Forêt(M:r3.p5) | J1(H): Forêt(R:r4.p4), J2(E): Forêt(H:r1.p5), J3(M): Forêt(R:r4.p4), J4(R): Forêt(M:r3.p5), J5(I): Forêt(M:r3.p5) | Engagement standard | **-8 a.** / 0 dém. → `14 a.` |
| `C1-Public` | J1(H): Forêt(R:r4.p4), J2(E): Forêt(E:r2.p3), J3(M): Forêt(M:r3.p3), J4(R): Forêt(R:r4.p4), J5(I): Forêt(I:r5.p4) | J1(H): Forêt(I:r5.p4), J2(E): Forêt(R:r4.p4), J3(M): Forêt(I:r5.p4), J4(R): Forêt(E:r2.p3), J5(I): Forêt(M:r3.p3) | J1(H): Forêt(I:r5.p4), J2(E): Forêt(R:r4.p4), J3(M): Forêt(I:r5.p4), J4(R): Forêt(E:r2.p3), J5(I): Forêt(M:r3.p3) | Le Patron inspecte r2(E) ; Patron->Bulldozer(E:r2) col. 5 | **-6 a.** / 1 dém. → `25 a.` |
| `C2` | J1(H): Forêt(M:r3.p3), J2(E): Forêt(E:r2.p2), J3(M): Forêt(M:r3.p3), J4(R): Forêt(R:r4.p5), J5(I): Forêt(I:r5.p1) | J1(H): Forêt(R:r4.p5), J2(E): Forêt(I:r5.p5), J3(M): Forêt(M:r3.p3), J4(R): Forêt(E:r2.p2), J5(I): Forêt(I:r5.p5) | J1(H): Forêt(R:r4.p5), J2(E): Forêt(I:r5.p5), J3(M): Forêt(M:r3.p3), J4(R): Forêt(E:r2.p2), J5(I): Forêt(I:r5.p5) | Engagement standard · J4(R) Croc->Forêt(R:r4.p5) | **-5 a.** / 0 dém. → `23 a.` |
| `B` | J1(H): Forêt(M:r3.p5), J2(E): Rêve(col. 6), J3(M): Forêt(M:r3.p5), J4(R): Rêve(col. 6), J5(I): Forêt(I:r5.p5) | J1(H): Forêt(I:r5.p5), J2(E): Forêt(I:r5.p5), J3(M): Forêt(R:r4.p5), J4(R): Forêt(R:r4.p5), J5(I): Forêt(M:r3.p5) | J1(H): Forêt(I:r5.p5), J2(E): Forêt(I:r5.p5), J3(M): Forêt(R:r4.p5), J4(R): Forêt(R:r4.p5), J5(I): Forêt(M:r3.p5) | Engagement standard | **-6 a.** / 0 dém. → `35 a.` |

#### Tour 7

- **État & Paravents par régime** *(après divergence d'historique aux tours précédents)* :
  - `A` (11a fin tour) — Paravents : J1(H): Bulldozer(R:r4.p3) dés=(3,0)->col. 3 ; J2(E): Abatteuse(H:r1.p1) dés=(3,0)->col. 3 ; J3(M): Abatteuse(I:r5.p4) dés=(4,0)->col. 4 ; J4(R): Le Patron (3,0) ; J5(I): Abatteuse(M:r3.p5) dés=(2,0)->col. 2
  - `C1-Public` (22a fin tour) — Paravents : J1(H): Abatteuse(E:r2.p3) dés=(3,0)->col. 3 ; J2(E): Bulldozer(H:r1.p1) dés=(3,0)->col. 3 ; J3(M): Bulldozer(M:r3.p3) dés=(4,0)->col. 4 [Altérée] ; J4(R): Bulldozer(E:r2.p4) dés=(3,0)->col. 3 ; J5(I): Bulldozer(I:r5.p4) dés=(2,0)->col. 2
  - `C2` (18a fin tour) — Paravents : J1(H): Bulldozer(I:r5.p1) dés=(3,0)->col. 3 ; J2(E): Bulldozer(E:r2.p3) dés=(3,0)->col. 3 ; J3(M): Le Patron (4,0) ; J4(R): Abatteuse(R:r4.p4) dés=(3,0)->col. 3 ; J5(I): Abatteuse(E:r2.p3) dés=(2,0)->col. 2
  - `B` (34a fin tour) — Paravents : J1(H): Abatteuse(E:r2.p2) dés=(3,0)->col. 3 ; J2(E): Le Patron (3,0) ; J3(M): Bulldozer(H:r1.p2) dés=(4,0)->col. 4 ; J4(R): Bulldozer(E:r2.p2) dés=(3,0)->col. 3 [Altérée] ; J5(I): Abatteuse(R:r4.p5) dés=(2,0)->col. 2

| Régime | Poses `2.1` | Poses `2.2` Réflexion | Poses `2.2` Définitif (⚡ réajustements) | Résolution `3.1–5.2` (Projets, Ouverture, Actions) | Coupe / Démont. / Reste |
|---|---|---|---|---|---|
| `A` | J1(H): Forêt(I:r5.p5), J2(E): Forêt(I:r5.p5), J3(M): Forêt(M:r3.p5), J4(R): Forêt(R:r4.p3), J5(I): Rêve(col. 3) | J1(H): Forêt(R:r4.p3), J2(E): Forêt(M:r3.p5), J3(M): Forêt(R:r4.p3), J4(R): Forêt(M:r3.p5), J5(I): Forêt(H:r1.p1) | J1(H): Forêt(R:r4.p3), J2(E): Forêt(M:r3.p5), J3(M): Forêt(R:r4.p3), J4(R): Forêt(M:r3.p5), J5(I): Forêt(H:r1.p1) | Le Patron inspecte r4(R) ; Patron->Abatteuse(R:r4) col. 3 | **-5 a.** / 1 dém. → `11 a.` |
| `C1-Public` | J1(H): Forêt(R:r4.p3), J2(E): Rêve(col. 5), J3(M): Rêve(col. 5), J4(R): Forêt(R:r4.p3), J5(I): Forêt(I:r5.p4) | J1(H): Forêt(I:r5.p4), J2(E): Forêt(H:r1.p1), J3(M): Forêt(H:r1.p1), J4(R): Forêt(I:r5.p4), J5(I): Forêt(R:r4.p3) | J1(H): Forêt(I:r5.p4), J2(E): Forêt(H:r1.p1), J3(M): Forêt(H:r1.p1), J4(R): Forêt(I:r5.p4), J5(I): Forêt(R:r4.p3) | Engagement standard | **-4 a.** / 0 dém. → `22 a.` |
| `C2` | J1(H): Forêt(I:r5.p4), J2(E): Rêve(col. 5), J3(M): Forêt(I:r5.p1), J4(R): Rêve(col. 5), J5(I): Forêt(I:r5.p4) | J1(H): Forêt(E:r2.p5), J2(E): Forêt(H:r1.p3), J3(M): Forêt(H:r1.p3), J4(R): Forêt(H:r1.p3), J5(I): Forêt(E:r2.p4) | J1(H): Forêt(E:r2.p5), J2(E): Forêt(H:r1.p3), J3(M): Forêt(H:r1.p3), J4(R): Forêt(H:r1.p3), J5(I): Forêt(E:r2.p5) **(⚡ J5(I): Forêt(E:r2.p4) -> Forêt(E:r2.p5))** | Engagement standard · J4(R) Croc->Forêt(E:r2.p5) | **-6 a.** / 0 dém. → `18 a.` |
| `B` | J1(H): Forêt(I:r5.p5), J2(E): Forêt(E:r2.p1), J3(M): Rêve(col. 6), J4(R): Forêt(R:r4.p4), J5(I): Forêt(I:r5.p5) | J1(H): Forêt(E:r2.p5), J2(E): Rêve(col. 6), J3(M): Forêt(E:r2.p1), J4(R): Forêt(E:r2.p5), J5(I): Forêt(E:r2.p5) | J1(H): Forêt(E:r2.p5), J2(E): Rêve(col. 6), J3(M): Forêt(E:r2.p1), J4(R): Forêt(E:r2.p5), J5(I): Forêt(E:r2.p5) | Le Patron inspecte r2(E) | **-2 a.** / 0 dém. → `34 a.` |

#### Tour 8

- **État & Paravents par régime** *(après divergence d'historique aux tours précédents)* :
  - `A` (2a fin tour) — Paravents : J1(H): Abatteuse(M:r3.p5) dés=(2,0)->col. 2 ; J2(E): Abatteuse(I:r5.p5) dés=(6,0)->col. 6 ; J3(M): Abatteuse(R:r4.p1) dés=(2,0)->col. 2 ; J4(R): Sabotage (5,0) ; J5(I): Bulldozer(M:r3.p3) dés=(5,0)->col. 5
  - `C1-Public` (20a fin tour) — Paravents : J1(H): Abatteuse(I:r5.p4) dés=(2,0)->col. 2 ; J2(E): Le Patron (6,0) ; J3(M): Bulldozer(H:r1.p1) dés=(2,0)->col. 2 ; J4(R): Sabotage (5,0) ; J5(I): Bulldozer(E:r2.p4) dés=(5,0)->col. 5
  - `C2` (14a fin tour) — Paravents : J1(H): Bulldozer(H:r1.p3) dés=(2,0)->col. 2 ; J2(E): Abatteuse(H:r1.p3) dés=(6,0)->col. 6 [Altérée] ; J3(M): Bulldozer(E:r2.p4) dés=(2,0)->col. 2 ; J4(R): Sabotage (5,0) ; J5(I): Bulldozer(R:r4.p4) dés=(5,0)->col. 5
  - `B` (29a fin tour) — Paravents : J1(H): Abatteuse(H:r1.p5) dés=(2,0)->col. 2 ; J2(E): Le Patron (6,0) ; J3(M): Abatteuse(E:r2.p2) dés=(2,0)->col. 2 ; J4(R): Bulldozer(I:r5.p2) dés=(5,0)->col. 5 ; J5(I): Bulldozer(H:r1.p1) dés=(5,0)->col. 5

| Régime | Poses `2.1` | Poses `2.2` Réflexion | Poses `2.2` Définitif (⚡ réajustements) | Résolution `3.1–5.2` (Projets, Ouverture, Actions) | Coupe / Démont. / Reste |
|---|---|---|---|---|---|
| `A` | J1(H): Forêt(R:r4.p1), J2(E): Forêt(R:r4.p1), J3(M): Forêt(M:r3.p5), J4(R): Rêve(col. 4), J5(I): Forêt(I:r5.p5) | J1(H): Forêt(M:r3.p5), J2(E): Forêt(I:r5.p5), J3(M): Forêt(I:r5.p5), J4(R): Lisière(R2#1), J5(I): Forêt(M:r3.p5) | J1(H): Forêt(M:r3.p5), J2(E): Forêt(I:r5.p5), J3(M): Forêt(I:r5.p5), J4(R): Lisière(R2#1), J5(I): Forêt(M:r3.p5) | Engagement standard · J4(R) Sabotage->Abatteuse(I:r5) [Sabotage] | **-9 a.** / 0 dém. → `2 a.` |
| `C1-Public` | J1(H): Forêt(H:r1.p5), J2(E): Rêve(col. 5), J3(M): Forêt(M:r3.p5), J4(R): Lisière(M2#7), J5(I): Rêve(col. 5) | J1(H): Lisière(R1#0), J2(E): Forêt(H:r1.p5), J3(M): Lisière(M2#7), J4(R): Lisière(R1#0), J5(I): Forêt(H:r1.p5) | J1(H): Lisière(R1#0), J2(E): Forêt(H:r1.p5), J3(M): Lisière(M2#7), J4(R): Lisière(R1#0), J5(I): Forêt(H:r1.p5) | 3.1: Construction(R1#0), Construction(M2#7) · Le Patron inspecte r2(E) ; Patron->Abatteuse(E:r2) col. 6 · J4(R) Sabotage->Bulldozer(R:r4) [Sabotage] | **-7 a.** / 0 dém. → `20 a.` |
| `C2` | J1(H): Forêt(R:r4.p5), J2(E): Rêve(col. 5), J3(M): Forêt(I:r5.p1), J4(R): Forêt(R:r4.p5), J5(I): Forêt(I:r5.p1) | J1(H): Forêt(H:r1.p3), J2(E): Forêt(H:r1.p3), J3(M): Rêve(col. 5), J4(R): Forêt(H:r1.p1), J5(I): Forêt(H:r1.p3) | J1(H): Forêt(H:r1.p1), J2(E): Forêt(H:r1.p3), J3(M): Rêve(col. 5), J4(R): Forêt(H:r1.p3), J5(I): Forêt(H:r1.p3) **(⚡ J1(H): Forêt(H:r1.p3) -> Forêt(H:r1.p1); J4(R): Forêt(H:r1.p1) -> Forêt(H:r1.p3))** | Engagement standard · J4(R) Sabotage->Bulldozer(R:r4) [Sabotage] | **-6 a.** / 0 dém. → `14 a.` |
| `B` | J1(H): Forêt(E:r2.p5), J2(E): Forêt(E:r2.p5), J3(M): Rêve(col. 6), J4(R): Forêt(R:r4.p5), J5(I): Rêve(col. 6) | J1(H): Forêt(H:r1.p5), J2(E): Forêt(H:r1.p5), J3(M): Forêt(H:r1.p5), J4(R): Forêt(E:r2.p4), J5(I): Forêt(E:r2.p5) | J1(H): Forêt(H:r1.p5), J2(E): Forêt(H:r1.p5), J3(M): Forêt(H:r1.p5), J4(R): Forêt(E:r2.p4), J5(I): Forêt(E:r2.p5) | Le Patron inspecte r2(E) ; Patron->Bulldozer(E:r2) col. 6 | **-7 a.** / 0 dém. → `29 a.` |

---

## Cas 2 — Limite du silence (friction incompressible)

> B surpasse nettement C2 sur une urgence asymétrique ou multiple qui n'a pas pu circuler par les seuls signaux silencieux.

- **Identifiant du tirage** : `suite_v8_1_evaluation_globale_multicritere__02_coordination_paravent_5_regimes__twin05_N4-HMOE_r93` | **Cercle** : `N4-HMOE` (4 joueurs : J1:H — J2:M — J3:O — J4:E · dotation initiale `44` arbres) | **Graine** : `seed=20261210, rep=93`

### Bilan final comparé sur ce même tirage

| Régime | Arbres sauvés | Taux de survie | Écart vs `A` | Fin de partie | Tour de clôture |
|---|---:|---:|---:|---|---:|
| **`A`** | `4 / 44` | **9.09 %** | +0.00 pts | Tour 8 atteint | `T8` |
| **`C1-Public`** | `5 / 44` | **11.36 %** | +2.27 pts | Tour 8 atteint | `T8` |
| **`C2`** | `6 / 44` | **13.64 %** | +4.55 pts | Tour 8 atteint | `T8` |
| **`B`** | `15 / 44` | **34.09 %** | +25.00 pts | Tour 8 atteint | `T8` |

### Chronique pas à pas (Tour par Tour sous `A`, `C1-Public`, `C2`, `B`)

#### Tour 1 — 🎯 TOUR CHARNIÈRE DE DIVERGENCE

- **Plateau commun début `T1`** : 44 arbres (r1(H): 11a [Ab@p3 Bu@p2] · r2(M): 11a [Ab@p3 Bu@p2] · r3(O): 11a [Ab@p3 Bu@p2] · r4(E): 11a [Ab@p3[Alt] Bu@p2]) | Campement=4 Sab. | Vigie=r1(H)
- **Paravents tirés (communs aux régimes)** : J1(H): Abatteuse(E:r4.p3) dés=(1,4)->col. 1 [Altérée] ; J2(M): Bulldozer(M:r2.p2) dés=(5,6)->col. 5 ; J3(O): Abatteuse(H:r1.p3) dés=(3,3)->col. 3 ; J4(E): Abatteuse(O:r3.p3) dés=(1,2)->col. 1

| Régime | Poses `2.1` | Poses `2.2` Réflexion | Poses `2.2` Définitif (⚡ réajustements) | Résolution `3.1–5.2` (Projets, Ouverture, Actions) | Coupe / Démont. / Reste |
|---|---|---|---|---|---|
| `A` | J1(H): Lisière(R9#5), J2(M): Lisière(R3#0), J3(O): Campement, J4(E): Lisière(R9#5) | J1(H): Lisière(R1#7), J2(M): Lisière(R1#7), J3(O): Lisière(R3#0), J4(E): Campement | J1(H): Lisière(R1#7), J2(M): Lisière(R1#7), J3(O): Lisière(R3#0), J4(E): Campement | 3.1: Construction(R3#0), Construction(R9#5), Construction(R1#7), Campement(Sabotage semé au sac) | **-8 a.** / 0 dém. → `37 a.` |
| `C1-Public` | J1(H): Forêt(E:r4.p2), J2(M): Lisière(R3#0), J3(O): Lisière(R9#5), J4(E): Forêt(E:r4.p2) | J1(H): Lisière(R1#7), J2(M): Lisière(R1#7), J3(O): Lisière(R9#5), J4(E): Lisière(R3#0) | J1(H): Lisière(R1#7), J2(M): Lisière(R1#7), J3(O): Lisière(R9#5), J4(E): Lisière(R3#0) | 3.1: Construction(R3#0), Construction(R9#5), Construction(R1#7) | **-6 a.** / 0 dém. → `38 a.` |
| `C2` | J1(H): Lisière(R9#5), J2(M): Lisière(R3#0), J3(O): Lisière(R9#5), J4(E): Lisière(R1#7) | J1(H): Forêt(E:r4.p2), J2(M): Lisière(R3#0), J3(O): Lisière(R1#7), J4(E): Forêt(E:r4.p2) | J1(H): Forêt(E:r4.p2), J2(M): Lisière(R3#0), J3(O): Lisière(R1#7), J4(E): Forêt(E:r4.p2) | 3.1: Construction(R3#0), Construction(R9#5), Construction(R1#7) | **-6 a.** / 0 dém. → `38 a.` |
| `B` | J1(H): Forêt(O:r3.p3), J2(M): Forêt(M:r2.p3), J3(O): Forêt(O:r3.p3), J4(E): Lisière(R1#7) | J1(H): Forêt(E:r4.p2), J2(M): Lisière(R1#7), J3(O): Forêt(M:r2.p3), J4(E): Forêt(E:r4.p2) | J1(H): Forêt(E:r4.p2), J2(M): Lisière(R1#7), J3(O): Forêt(M:r2.p3), J4(E): Forêt(E:r4.p2) | 3.1: Construction(R1#7) | **-4 a.** / 0 dém. → `40 a.` |

#### Tour 2

- **État & Paravents par régime** *(après divergence d'historique aux tours précédents)* :
  - `A` (30a fin tour) — Paravents : J1(H): Abatteuse(O:r3.p4) dés=(2,5)->col. 2 ; J2(M): Bulldozer(E:r4.p2) dés=(1,4)->col. 1 ; J3(O): Bulldozer(H:r1.p1) dés=(1,3)->col. 1 ; J4(E): Abatteuse(E:r4.p2) dés=(2,1)->col. 1
  - `C1-Public` (29a fin tour) — Paravents : J1(H): Abatteuse(H:r1.p3) dés=(2,5)->col. 2 ; J2(M): Bulldozer(E:r4.p2) dés=(1,4)->col. 1 ; J3(O): Le Patron (1,3) ; J4(E): Abatteuse(O:r3.p4) dés=(2,1)->col. 1
  - `C2` (32a fin tour) — Paravents : J1(H): Abatteuse(H:r1.p3) dés=(2,5)->col. 2 ; J2(M): Bulldozer(E:r4.p2) dés=(1,4)->col. 1 ; J3(O): Le Patron (1,3) ; J4(E): Abatteuse(O:r3.p4) dés=(2,1)->col. 1
  - `B` (36a fin tour) — Paravents : J1(H): Abatteuse(H:r1.p3) dés=(2,5)->col. 2 ; J2(M): Bulldozer(E:r4.p2) dés=(1,4)->col. 1 ; J3(O): Le Patron (1,3) ; J4(E): Abatteuse(O:r3.p4) dés=(2,1)->col. 1

| Régime | Poses `2.1` | Poses `2.2` Réflexion | Poses `2.2` Définitif (⚡ réajustements) | Résolution `3.1–5.2` (Projets, Ouverture, Actions) | Coupe / Démont. / Reste |
|---|---|---|---|---|---|
| `A` | J1(H): Lisière(G4#3), J2(M): Lisière(G4#3), J3(O): Lisière(G12#4), J4(E): Lisière(G12#4) | J1(H): Forêt(H:r1.p1), J2(M): Forêt(H:r1.p1), J3(O): Lisière(G7#1), J4(E): Lisière(G7#1) | J1(H): Forêt(H:r1.p1), J2(M): Forêt(H:r1.p1), J3(O): Lisière(G7#1), J4(E): Lisière(G7#1) | 3.1: Construction(G7#1), Construction(G4#3), Construction(G12#4) · Engagement standard | **-8 a.** / 0 dém. → `30 a.` |
| `C1-Public` | J1(H): Campement, J2(M): Campement, J3(O): Forêt(O:r3.p2), J4(E): Forêt(O:r3.p4) | J1(H): Forêt(H:r1.p4), J2(M): Forêt(E:r4.p2), J3(O): Forêt(O:r3.p2), J4(E): Forêt(O:r3.p4) | J1(H): Forêt(H:r1.p4), J2(M): Forêt(H:r1.p4), J3(O): Forêt(O:r3.p2), J4(E): Forêt(O:r3.p4) **(⚡ J2(M): Forêt(E:r4.p2) -> Forêt(H:r1.p4))** | 3.1: Campement(Sabotage semé au sac) | **-9 a.** / 0 dém. → `29 a.` |
| `C2` | J1(H): Forêt(H:r1.p4), J2(M): Campement, J3(O): Forêt(O:r3.p2), J4(E): Campement | J1(H): Forêt(H:r1.p4), J2(M): Forêt(H:r1.p4), J3(O): Forêt(O:r3.p2), J4(E): Forêt(O:r3.p4) | J1(H): Forêt(H:r1.p4), J2(M): Forêt(H:r1.p4), J3(O): Forêt(O:r3.p2), J4(E): Forêt(O:r3.p4) | 3.1: Campement(Sabotage semé au sac) | **-6 a.** / 0 dém. → `32 a.` |
| `B` | J1(H): Forêt(E:r4.p2), J2(M): Forêt(O:r3.p2), J3(O): Forêt(O:r3.p2), J4(E): Forêt(E:r4.p2) | J1(H): Forêt(O:r3.p4), J2(M): Campement, J3(O): Forêt(O:r3.p4), J4(E): Forêt(O:r3.p4) | J1(H): Forêt(O:r3.p4), J2(M): Campement, J3(O): Forêt(O:r3.p4), J4(E): Forêt(O:r3.p4) | — | **-4 a.** / 0 dém. → `36 a.` |

#### Tour 3

- **État & Paravents par régime** *(après divergence d'historique aux tours précédents)* :
  - `A` (26a fin tour) — Paravents : J1(H): Bulldozer(M:r2.p3) dés=(2,2)->col. 2 ; J2(M): Sabotage (5,5) ; J3(O): Bulldozer(H:r1.p1) dés=(3,5)->col. 3 ; J4(E): Abatteuse(O:r3.p4) dés=(6,2)->col. 2
  - `C1-Public` (28a fin tour) — Paravents : J1(H): Bulldozer(M:r2.p2) dés=(2,2)->col. 2 ; J2(M): Bulldozer(O:r3.p3) dés=(5,5)->col. 5 ; J3(O): Abatteuse(H:r1.p4) dés=(3,5)->col. 3 ; J4(E): Abatteuse(O:r3.p5) dés=(6,2)->col. 2
  - `C2` (31a fin tour) — Paravents : J1(H): Bulldozer(M:r2.p2) dés=(2,2)->col. 2 ; J2(M): Bulldozer(O:r3.p3) dés=(5,5)->col. 5 ; J3(O): Abatteuse(H:r1.p3) dés=(3,5)->col. 3 ; J4(E): Abatteuse(O:r3.p5) dés=(6,2)->col. 2
  - `B` (35a fin tour) — Paravents : J1(H): Abatteuse(E:r4.p2) dés=(2,2)->col. 2 ; J2(M): Abatteuse(M:r2.p3) dés=(5,5)->col. 5 ; J3(O): Bulldozer(H:r1.p3) dés=(3,5)->col. 3 ; J4(E): Abatteuse(H:r1.p4) dés=(6,2)->col. 2

| Régime | Poses `2.1` | Poses `2.2` Réflexion | Poses `2.2` Définitif (⚡ réajustements) | Résolution `3.1–5.2` (Projets, Ouverture, Actions) | Coupe / Démont. / Reste |
|---|---|---|---|---|---|
| `A` | J1(H): Lisière(G3#2), J2(M): Rêve(col. 6), J3(O): Lisière(G3#2), J4(E): Rêve(col. 6) | J1(H): Forêt(H:r1.p1), J2(M): Forêt(H:r1.p1), J3(O): Forêt(M:r2.p3), J4(E): Forêt(M:r2.p3) | J1(H): Forêt(H:r1.p1), J2(M): Forêt(H:r1.p1), J3(O): Forêt(M:r2.p3), J4(E): Forêt(M:r2.p3) | 3.1: Construction(G3#2) · Engagement standard · J2(M) Sabotage->Abatteuse(O:r3) [Sabotage] | **-4 a.** / 0 dém. → `26 a.` |
| `C1-Public` | J1(H): Forêt(E:r4.p5), J2(M): Forêt(H:r1.p5), J3(O): Forêt(H:r1.p5), J4(E): Forêt(E:r4.p5) | J1(H): Forêt(H:r1.p3), J2(M): Forêt(O:r3.p4), J3(O): Forêt(E:r4.p5), J4(E): Forêt(H:r1.p5) | J1(H): Forêt(H:r1.p3), J2(M): Forêt(O:r3.p4), J3(O): Forêt(E:r4.p5), J4(E): Forêt(H:r1.p5) | Engagement standard | **-4 a.** / 0 dém. → `28 a.` |
| `C2` | J1(H): Forêt(E:r4.p5), J2(M): Forêt(H:r1.p3), J3(O): Forêt(H:r1.p3), J4(E): Forêt(E:r4.p5) | J1(H): Rêve(col. 6), J2(M): Forêt(O:r3.p4), J3(O): Forêt(H:r1.p2), J4(E): Forêt(E:r4.p5) | J1(H): Rêve(col. 6), J2(M): Forêt(O:r3.p4), J3(O): Rêve(col. 6), J4(E): Forêt(E:r4.p5) **(⚡ J3(O): Forêt(H:r1.p2) -> Rêve(col. 6))** | Engagement standard | **-4 a.** / 0 dém. → `31 a.` |
| `B` | J1(H): Forêt(E:r4.p3), J2(M): Forêt(H:r1.p5), J3(O): Forêt(H:r1.p5), J4(E): Forêt(H:r1.p5) | J1(H): Forêt(M:r2.p4), J2(M): Forêt(M:r2.p4), J3(O): Forêt(E:r4.p3), J4(E): Forêt(M:r2.p4) | J1(H): Forêt(M:r2.p4), J2(M): Forêt(M:r2.p4), J3(O): Forêt(E:r4.p3), J4(E): Forêt(M:r2.p4) | Engagement standard | **-2 a.** / 0 dém. → `35 a.` |

#### Tour 4

- **État & Paravents par régime** *(après divergence d'historique aux tours précédents)* :
  - `A` (23a fin tour) — Paravents : J1(H): Le Patron (2,5) ; J2(M): Sabotage (2,1) ; J3(O): Abatteuse(M:r2.p3) dés=(1,6)->col. 1 ; J4(E): Bulldozer(O:r3.p2) dés=(5,2)->col. 2 [Altérée]
  - `C1-Public` (18a fin tour) — Paravents : J1(H): Le Patron (2,5) ; J2(M): Bulldozer(M:r2.p4) dés=(2,1)->col. 1 ; J3(O): Abatteuse(M:r2.p2) dés=(1,6)->col. 1 ; J4(E): Abatteuse(O:r3.p5) dés=(5,2)->col. 2
  - `C2` (26a fin tour) — Paravents : J1(H): Le Patron (2,5) ; J2(M): Bulldozer(H:r1.p1) dés=(2,1)->col. 1 ; J3(O): Abatteuse(M:r2.p2) dés=(1,6)->col. 1 ; J4(E): Bulldozer(M:r2.p4) dés=(5,2)->col. 2
  - `B` (33a fin tour) — Paravents : J1(H): Abatteuse(H:r1.p4) dés=(2,5)->col. 2 ; J2(M): Abatteuse(E:r4.p3) dés=(2,1)->col. 1 ; J3(O): Bulldozer(O:r3.p2) dés=(1,6)->col. 1 ; J4(E): Bulldozer(H:r1.p3) dés=(5,2)->col. 2

| Régime | Poses `2.1` | Poses `2.2` Réflexion | Poses `2.2` Définitif (⚡ réajustements) | Résolution `3.1–5.2` (Projets, Ouverture, Actions) | Coupe / Démont. / Reste |
|---|---|---|---|---|---|
| `A` | J1(H): Lisière(G4#3), J2(M): Lisière(G4#3), J3(O): Forêt(O:r3.p1), J4(E): Rêve(col. 6) | J1(H): Forêt(H:r1.p1), J2(M): Rêve(col. 6), J3(O): Forêt(H:r1.p1), J4(E): Forêt(M:r2.p5) | J1(H): Rêve(col. 6), J2(M): Forêt(M:r2.p5), J3(O): Forêt(M:r2.p5), J4(E): Forêt(M:r2.p5) **(⚡ J1(H): Forêt(H:r1.p1) -> Rêve(col. 6); J2(M): Rêve(col. 6) -> Forêt(M:r2.p5); J3(O): Forêt(H:r1.p1) -> Forêt(M:r2.p5))** | 3.1: Construction(G4#3) · Engagement standard · J2(M) Sabotage->Abatteuse(H:r1) [Sabotage] | **-4 a.** / 1 dém. → `23 a.` |
| `C1-Public` | J1(H): Forêt(H:r1.p5), J2(M): Forêt(M:r2.p5), J3(O): Rêve(col. 6), J4(E): Forêt(E:r4.p5) | J1(H): Forêt(H:r1.p5), J2(M): Forêt(E:r4.p5), J3(O): Forêt(M:r2.p5), J4(E): Forêt(E:r4.p5) | J1(H): Forêt(H:r1.p5), J2(M): Forêt(E:r4.p5), J3(O): Forêt(M:r2.p5), J4(E): Forêt(E:r4.p5) | Engagement standard | **-10 a.** / 1 dém. → `18 a.` |
| `C2` | J1(H): Forêt(H:r1.p3), J2(M): Forêt(M:r2.p5), J3(O): Forêt(M:r2.p5), J4(E): Forêt(M:r2.p5) | J1(H): Forêt(H:r1.p3), J2(M): Forêt(H:r1.p1), J3(O): Forêt(H:r1.p1), J4(E): Lisière(G4#3) | J1(H): Forêt(H:r1.p3), J2(M): Lisière(G4#3), J3(O): Forêt(H:r1.p1), J4(E): Lisière(G4#3) **(⚡ J2(M): Forêt(H:r1.p1) -> Lisière(G4#3))** | 3.1: Construction(G4#3) · Engagement standard | **-6 a.** / 1 dém. → `26 a.` |
| `B` | J1(H): Forêt(H:r1.p5), J2(M): Rêve(col. 6), J3(O): Forêt(H:r1.p5), J4(E): Forêt(H:r1.p5) | J1(H): Lisière(G4#3), J2(M): Lisière(G4#3), J3(O): Forêt(E:r4.p3), J4(E): Forêt(E:r4.p3) | J1(H): Lisière(G4#3), J2(M): Lisière(G4#3), J3(O): Forêt(E:r4.p3), J4(E): Forêt(E:r4.p3) | 3.1: Construction(G4#3) · Engagement standard | **-4 a.** / 0 dém. → `33 a.` |

#### Tour 5

- **État & Paravents par régime** *(après divergence d'historique aux tours précédents)* :
  - `A` (16a fin tour) — Paravents : J1(H): Bulldozer(M:r2.p4) dés=(1,2)->col. 1 ; J2(M): Bulldozer(H:r1.p3) dés=(2,5)->col. 2 ; J3(O): Abatteuse(H:r1.p4) dés=(3,4)->col. 3 ; J4(E): Le Patron (4,5)
  - `C1-Public` (18a fin tour) — Paravents : J1(H): Sabotage (1,2) ; J2(M): Abatteuse(H:r1.p4) dés=(2,5)->col. 2 ; J3(O): Bulldozer(H:r1.p3) dés=(3,4)->col. 3 ; J4(E): Abatteuse(M:r2.p2) dés=(4,5)->col. 4
  - `C2` (23a fin tour) — Paravents : J1(H): Abatteuse(H:r1.p3) dés=(1,2)->col. 1 ; J2(M): Sabotage (2,5) ; J3(O): Abatteuse(O:r3.p5) dés=(3,4)->col. 3 ; J4(E): Abatteuse(M:r2.p2) dés=(4,5)->col. 4
  - `B` (29a fin tour) — Paravents : J1(H): Abatteuse(E:r4.p4) dés=(1,2)->col. 1 ; J2(M): Le Patron (2,5) ; J3(O): Abatteuse(M:r2.p4) dés=(3,4)->col. 3 ; J4(E): Bulldozer(M:r2.p1) dés=(4,5)->col. 4

| Régime | Poses `2.1` | Poses `2.2` Réflexion | Poses `2.2` Définitif (⚡ réajustements) | Résolution `3.1–5.2` (Projets, Ouverture, Actions) | Coupe / Démont. / Reste |
|---|---|---|---|---|---|
| `A` | J1(H): Lisière(R3#0), J2(M): Lisière(R3#0), J3(O): Lisière(R9#5), J4(E): Lisière(R9#5) | J1(H): Lisière(R2#6), J2(M): Lisière(R1#7), J3(O): Lisière(R2#6), J4(E): Lisière(R1#7) | J1(H): Lisière(R2#6), J2(M): Lisière(R1#7), J3(O): Lisière(R2#6), J4(E): Lisière(R1#7) | 3.1: Construction(R3#0), Construction(R9#5), Construction(R2#6), Construction(R1#7) · Engagement standard | **-9 a.** / 0 dém. → `16 a.` |
| `C1-Public` | J1(H): Lisière(R3#0), J2(M): Lisière(R3#0), J3(O): Forêt(H:r1.p1), J4(E): Lisière(R1#7) | J1(H): Lisière(R1#7), J2(M): Lisière(R9#5), J3(O): Lisière(R9#5), J4(E): Lisière(R2#6) | J1(H): Lisière(R1#7), J2(M): Lisière(R9#5), J3(O): Lisière(R9#5), J4(E): Forêt(H:r1.p1) **(⚡ J4(E): Lisière(R2#6) -> Forêt(H:r1.p1))** | 3.1: Construction(R3#0), Construction(R9#5), Construction(R1#7) · Engagement standard · J1(H) Sabotage->Bulldozer(M:r2) [Sabotage] | **-2 a.** / 0 dém. → `18 a.` |
| `C2` | J1(H): Lisière(R3#0), J2(M): Lisière(R3#0), J3(O): Lisière(R9#5), J4(E): Lisière(R9#5) | J1(H): Lisière(R1#7), J2(M): Lisière(R1#7), J3(O): Lisière(R2#6), J4(E): Lisière(R2#6) | J1(H): Lisière(R1#7), J2(M): Lisière(R1#7), J3(O): Lisière(R2#6), J4(E): Lisière(R2#6) | 3.1: Construction(R3#0), Construction(R9#5), Construction(R2#6), Construction(R1#7) · Engagement standard · J2(M) Sabotage->Bulldozer(M:r2) [Sabotage] | **-5 a.** / 0 dém. → `23 a.` |
| `B` | J1(H): Lisière(R9#5), J2(M): Forêt(M:r2.p1), J3(O): Lisière(R9#5), J4(E): Forêt(M:r2.p1) | J1(H): Lisière(R2#6), J2(M): Lisière(R2#6), J3(O): Lisière(R3#0), J4(E): Lisière(R3#0) | J1(H): Lisière(R2#6), J2(M): Lisière(R2#6), J3(O): Lisière(R3#0), J4(E): Lisière(R3#0) | 3.1: Construction(R3#0), Construction(R9#5), Construction(R2#6) · Engagement standard | **-5 a.** / 0 dém. → `29 a.` |

#### Tour 6

- **État & Paravents par régime** *(après divergence d'historique aux tours précédents)* :
  - `A` (15a fin tour) — Paravents : J1(H): Abatteuse(O:r3.p3) dés=(4,0)->col. 4 ; J2(M): Bulldozer(M:r2.p4) dés=(2,0)->col. 2 ; J3(O): Sabotage (4,2) ; J4(E): Bulldozer(H:r1.p5) dés=(6,0)->col. 6
  - `C1-Public` (14a fin tour) — Paravents : J1(H): Bulldozer(E:r4.p3) dés=(4,0)->col. 4 ; J2(M): Abatteuse(O:r3.p2) dés=(2,0)->col. 2 ; J3(O): Bulldozer(M:r2.p1) dés=(4,2)->col. 2 ; J4(E): Abatteuse(H:r1.p4) dés=(6,0)->col. 6
  - `C2` (20a fin tour) — Paravents : J1(H): Abatteuse(E:r4.p2) dés=(4,0)->col. 4 ; J2(M): Bulldozer(M:r2.p5) dés=(2,0)->col. 2 ; J3(O): Bulldozer(H:r1.p1) dés=(4,2)->col. 2 ; J4(E): Abatteuse(H:r1.p4) dés=(6,0)->col. 6
  - `B` (24a fin tour) — Paravents : J1(H): Bulldozer(H:r1.p3) dés=(4,0)->col. 4 ; J2(M): Bulldozer(O:r3.p3) dés=(2,0)->col. 2 ; J3(O): Abatteuse(O:r3.p5) dés=(4,2)->col. 2 ; J4(E): Abatteuse(M:r2.p4) dés=(6,0)->col. 6

| Régime | Poses `2.1` | Poses `2.2` Réflexion | Poses `2.2` Définitif (⚡ réajustements) | Résolution `3.1–5.2` (Projets, Ouverture, Actions) | Coupe / Démont. / Reste |
|---|---|---|---|---|---|
| `A` | J1(H): Forêt(O:r3.p3), J2(M): Rêve(col. 6), J3(O): Forêt(O:r3.p3), J4(E): Rêve(col. 6) | J1(H): Forêt(H:r1.p5), J2(M): Forêt(H:r1.p1), J3(O): Forêt(H:r1.p5), J4(E): Forêt(H:r1.p5) | J1(H): Forêt(H:r1.p5), J2(M): Forêt(H:r1.p1), J3(O): Forêt(H:r1.p5), J4(E): Forêt(H:r1.p5) | Engagement standard · J3(O) Sabotage->Abatteuse(M:r2) [Sabotage] | **-3 a.** / 0 dém. → `15 a.` |
| `C1-Public` | J1(H): Rêve(col. 6), J2(M): Forêt(M:r2.p1), J3(O): Forêt(M:r2.p1), J4(E): Rêve(col. 6) | J1(H): Forêt(O:r3.p2), J2(M): Forêt(E:r4.p5), J3(O): Forêt(O:r3.p2), J4(E): Forêt(O:r3.p2) | J1(H): Forêt(O:r3.p2), J2(M): Forêt(E:r4.p5), J3(O): Forêt(O:r3.p2), J4(E): Forêt(O:r3.p2) | Engagement standard | **-5 a.** / 0 dém. → `14 a.` |
| `C2` | J1(H): Forêt(O:r3.p5), J2(M): Forêt(O:r3.p5), J3(O): Forêt(O:r3.p5), J4(E): Forêt(O:r3.p5) | J1(H): Forêt(M:r2.p5), J2(M): Forêt(M:r2.p5), J3(O): Forêt(H:r1.p1), J4(E): Forêt(M:r2.p5) | J1(H): Forêt(M:r2.p5), J2(M): Forêt(M:r2.p5), J3(O): Forêt(H:r1.p1), J4(E): Forêt(M:r2.p5) | Engagement standard | **-5 a.** / 0 dém. → `20 a.` |
| `B` | J1(H): Forêt(H:r1.p3), J2(M): Forêt(M:r2.p1), J3(O): Rêve(col. 5), J4(E): Rêve(col. 5) | J1(H): Forêt(M:r2.p1), J2(M): Forêt(H:r1.p3), J3(O): Forêt(H:r1.p3), J4(E): Rêve(col. 6) | J1(H): Rêve(col. 6), J2(M): Forêt(H:r1.p3), J3(O): Forêt(H:r1.p3), J4(E): Rêve(col. 6) **(⚡ J1(H): Forêt(M:r2.p1) -> Rêve(col. 6))** | Engagement standard | **-5 a.** / 0 dém. → `24 a.` |

#### Tour 7

- **État & Paravents par régime** *(après divergence d'historique aux tours précédents)* :
  - `A` (7a fin tour) — Paravents : J1(H): Bulldozer(M:r2.p4) dés=(4,0)->col. 4 ; J2(M): Bulldozer(E:r4.p4) dés=(1,0)->col. 1 ; J3(O): Abatteuse(M:r2.p3) dés=(6,5)->col. 5 ; J4(E): Abatteuse(E:r4.p4) dés=(3,0)->col. 3
  - `C1-Public` (9a fin tour) — Paravents : J1(H): Bulldozer(M:r2.p1) dés=(4,0)->col. 4 ; J2(M): Abatteuse(E:r4.p2) dés=(1,0)->col. 1 ; J3(O): Abatteuse(M:r2.p1) dés=(6,5)->col. 5 ; J4(E): Le Patron (3,0)
  - `C2` (11a fin tour) — Paravents : J1(H): Abatteuse(E:r4.p4) dés=(4,0)->col. 4 ; J2(M): Bulldozer(O:r3.p5) dés=(1,0)->col. 1 ; J3(O): Abatteuse(H:r1.p4) dés=(6,5)->col. 5 ; J4(E): Le Patron (3,0)
  - `B` (22a fin tour) — Paravents : J1(H): Bulldozer(H:r1.p3) dés=(4,0)->col. 4 ; J2(M): Abatteuse(H:r1.p3) dés=(1,0)->col. 1 ; J3(O): Bulldozer(E:r4.p3) dés=(6,5)->col. 5 ; J4(E): Le Patron (3,0)

| Régime | Poses `2.1` | Poses `2.2` Réflexion | Poses `2.2` Définitif (⚡ réajustements) | Résolution `3.1–5.2` (Projets, Ouverture, Actions) | Coupe / Démont. / Reste |
|---|---|---|---|---|---|
| `A` | J1(H): Forêt(O:r3.p2), J2(M): Rêve(col. 6), J3(O): Forêt(O:r3.p2), J4(E): Rêve(col. 6) | J1(H): Forêt(O:r3.p2), J2(M): Forêt(M:r2.p5), J3(O): Forêt(M:r2.p5), J4(E): Forêt(H:r1.p1) | J1(H): Forêt(O:r3.p2), J2(M): Forêt(M:r2.p5), J3(O): Forêt(M:r2.p5), J4(E): Forêt(M:r2.p5) **(⚡ J4(E): Forêt(H:r1.p1) -> Forêt(M:r2.p5))** | Engagement standard | **-8 a.** / 0 dém. → `7 a.` |
| `C1-Public` | J1(H): Forêt(M:r2.p1), J2(M): Forêt(M:r2.p5), J3(O): Forêt(M:r2.p1), J4(E): Forêt(E:r4.p1) | J1(H): Forêt(M:r2.p5), J2(M): Forêt(H:r1.p3), J3(O): Forêt(H:r1.p3), J4(E): Forêt(M:r2.p5) | J1(H): Forêt(M:r2.p5), J2(M): Forêt(H:r1.p3), J3(O): Forêt(H:r1.p3), J4(E): Forêt(M:r2.p5) | Engagement standard | **-7 a.** / 0 dém. → `9 a.` |
| `C2` | J1(H): Forêt(H:r1.p5), J2(M): Forêt(E:r4.p5), J3(O): Forêt(E:r4.p5), J4(E): Forêt(E:r4.p5) | J1(H): Rêve(col. 6), J2(M): Forêt(H:r1.p5), J3(O): Forêt(H:r1.p5), J4(E): Rêve(col. 6) | J1(H): Forêt(M:r2.p5), J2(M): Forêt(H:r1.p5), J3(O): Forêt(H:r1.p5), J4(E): Forêt(M:r2.p5) **(⚡ J1(H): Rêve(col. 6) -> Forêt(M:r2.p5); J4(E): Rêve(col. 6) -> Forêt(M:r2.p5))** | Engagement standard | **-9 a.** / 0 dém. → `11 a.` |
| `B` | J1(H): Forêt(H:r1.p3), J2(M): Forêt(M:r2.p1), J3(O): Rêve(col. 5), J4(E): Forêt(E:r4.p3) | J1(H): Forêt(H:r1.p3), J2(M): Lisière(G12#4), J3(O): Forêt(E:r4.p3), J4(E): Forêt(E:r4.p3) | J1(H): Forêt(H:r1.p3), J2(M): Rêve(col. 5), J3(O): Lisière(G12#4), J4(E): Lisière(G12#4) **(⚡ J2(M): Lisière(G12#4) -> Rêve(col. 5); J3(O): Forêt(E:r4.p3) -> Lisière(G12#4); J4(E): Forêt(E:r4.p3) -> Lisière(G12#4))** | 3.1: Construction(G12#4) · Engagement standard | **-4 a.** / 0 dém. → `22 a.` |

#### Tour 8

- **État & Paravents par régime** *(après divergence d'historique aux tours précédents)* :
  - `A` (4a fin tour) — Paravents : J1(H): Abatteuse(M:r2.p3) dés=(5,0)->col. 5 [Altérée] ; J2(M): Bulldozer(O:r3.p2) dés=(6,0)->col. 6 ; J3(O): Sabotage (5,5) ; J4(E): Le Patron (1,0)
  - `C1-Public` (5a fin tour) — Paravents : J1(H): Bulldozer(O:r3.p2) dés=(5,0)->col. 5 ; J2(M): Abatteuse(E:r4.p4) dés=(6,0)->col. 6 ; J3(O): Le Patron (5,5) ; J4(E): Bulldozer(H:r1.p3) dés=(1,0)->col. 1
  - `C2` (6a fin tour) — Paravents : J1(H): Bulldozer(E:r4.p4) dés=(5,0)->col. 5 ; J2(M): Bulldozer(O:r3.p2) dés=(6,0)->col. 6 ; J3(O): Le Patron (5,5) ; J4(E): Abatteuse(O:r3.p2) dés=(1,0)->col. 1
  - `B` (15a fin tour) — Paravents : J1(H): Abatteuse(M:r2.p4) dés=(5,0)->col. 5 [Altérée] ; J2(M): Bulldozer(M:r2.p4) dés=(6,0)->col. 6 ; J3(O): Abatteuse(H:r1.p1) dés=(5,5)->col. 5 ; J4(E): Le Patron (1,0)

| Régime | Poses `2.1` | Poses `2.2` Réflexion | Poses `2.2` Définitif (⚡ réajustements) | Résolution `3.1–5.2` (Projets, Ouverture, Actions) | Coupe / Démont. / Reste |
|---|---|---|---|---|---|
| `A` | J1(H): Forêt(M:r2.p1), J2(M): Forêt(O:r3.p2), J3(O): Forêt(O:r3.p2), J4(E): Forêt(O:r3.p2) | J1(H): Forêt(M:r2.p3), J2(M): Rêve(col. 6), J3(O): Forêt(M:r2.p3), J4(E): Rêve(col. 6) | J1(H): Forêt(M:r2.p3), J2(M): Rêve(col. 6), J3(O): Forêt(M:r2.p3), J4(E): Forêt(M:r2.p3) **(⚡ J4(E): Rêve(col. 6) -> Forêt(M:r2.p3))** | Engagement standard · J3(O) Sabotage->Bulldozer(M:r2) [Sabotage] | **-3 a.** / 0 dém. → `4 a.` |
| `C1-Public` | J1(H): Forêt(M:r2.p1), J2(M): Forêt(M:r2.p1), J3(O): Forêt(O:r3.p2), J4(E): Rêve(col. 6) | J1(H): Forêt(H:r1.p3), J2(M): Forêt(O:r3.p2), J3(O): Forêt(O:r3.p2), J4(E): Forêt(H:r1.p3) | J1(H): Forêt(H:r1.p3), J2(M): Forêt(O:r3.p2), J3(O): Forêt(H:r1.p1), J4(E): Forêt(H:r1.p3) **(⚡ J3(O): Forêt(O:r3.p2) -> Forêt(H:r1.p1))** | Le Patron inspecte r3(O) | **-4 a.** / 0 dém. → `5 a.` |
| `C2` | J1(H): Forêt(M:r2.p5), J2(M): Forêt(M:r2.p5), J3(O): Forêt(M:r2.p5), J4(E): Forêt(M:r2.p5) | J1(H): Forêt(E:r4.p5), J2(M): Forêt(O:r3.p2), J3(O): Forêt(O:r3.p2), J4(E): Forêt(O:r3.p2) | J1(H): Forêt(E:r4.p5), J2(M): Forêt(E:r4.p5), J3(O): Forêt(E:r4.p5), J4(E): Forêt(O:r3.p2) **(⚡ J2(M): Forêt(O:r3.p2) -> Forêt(E:r4.p5); J3(O): Forêt(O:r3.p2) -> Forêt(E:r4.p5))** | — | **-5 a.** / 0 dém. → `6 a.` |
| `B` | J1(H): Forêt(H:r1.p5), J2(M): Forêt(M:r2.p1), J3(O): Forêt(H:r1.p5), J4(E): Forêt(H:r1.p5) | J1(H): Forêt(E:r4.p5), J2(M): Forêt(E:r4.p5), J3(O): Forêt(E:r4.p3), J4(E): Forêt(E:r4.p5) | J1(H): Forêt(E:r4.p5), J2(M): Forêt(E:r4.p5), J3(O): Forêt(E:r4.p3), J4(E): Forêt(E:r4.p5) | — | **-7 a.** / 0 dém. → `15 a.` |

---

## Cas 2 — Limite du silence (friction incompressible)

> B surpasse nettement C2 sur une urgence asymétrique ou multiple qui n'a pas pu circuler par les seuls signaux silencieux.

- **Identifiant du tirage** : `suite_v8_1_evaluation_globale_multicritere__02_coordination_paravent_5_regimes__twin06_N6-HEROIM_r192` | **Cercle** : `N6-HEROIM` (6 joueurs : J1:H — J2:E — J3:R — J4:O — J5:I — J6:M · dotation initiale `66` arbres) | **Graine** : `seed=20261210, rep=192`

### Bilan final comparé sur ce même tirage

| Régime | Arbres sauvés | Taux de survie | Écart vs `A` | Fin de partie | Tour de clôture |
|---|---:|---:|---:|---|---:|
| **`A`** | `15 / 66` | **22.73 %** | +0.00 pts | Tour 8 atteint | `T8` |
| **`C1-Public`** | `12 / 66` | **18.18 %** | -4.55 pts | Tour 8 atteint | `T8` |
| **`C2`** | `19 / 66` | **28.79 %** | +6.06 pts | Tour 8 atteint | `T8` |
| **`B`** | `37 / 66` | **56.06 %** | +33.33 pts | Tour 8 atteint | `T8` |

### Chronique pas à pas (Tour par Tour sous `A`, `C1-Public`, `C2`, `B`)

#### Tour 1 — 🎯 TOUR CHARNIÈRE DE DIVERGENCE

- **Paravents tirés (communs aux régimes)** : J1(H): Abatteuse(E:r2.p3) dés=(6,4)->col. 4 [Altérée] ; J2(E): Abatteuse(H:r1.p3) dés=(6,3)->col. 3 ; J3(R): Abatteuse(R:r3.p3) dés=(1,3)->col. 1 ; J4(O): Abatteuse(O:r4.p3) dés=(4,5)->col. 4 ; J5(I): Bulldozer(M:r6.p2) dés=(3,4)->col. 3 ; J6(M): Bulldozer(E:r2.p2) dés=(2,6)->col. 2

| Régime | Poses `2.1` | Poses `2.2` Réflexion | Poses `2.2` Définitif (⚡ réajustements) | Résolution `3.1–5.2` (Projets, Ouverture, Actions) | Coupe / Démont. / Reste |
|---|---|---|---|---|---|
| `A` | J1(H): Lisière(M1#8), J2(E): Lisière(R8#2), J3(R): Lisière(R8#2), J4(O): Lisière(M3#7), J5(I): Lisière(M3#7), J6(M): Lisière(M1#8) | J1(H): Lisière(R3#11), J2(E): Lisière(R2#1), J3(R): Lisière(R3#11), J4(O): Lisière(R2#1), J5(I): Lisière(R1#0), J6(M): Lisière(R1#0) | J1(H): Lisière(R3#11), J2(E): Lisière(R2#1), J3(R): Lisière(R3#11), J4(O): Lisière(R2#1), J5(I): Lisière(R1#0), J6(M): Lisière(R1#0) | 3.1: Construction(R1#0), Construction(R2#1), Construction(R8#2), Construction(M3#7), Construction(M1#8), Construction(R3#11) · Engagement standard | **-11 a.** / 0 dém. → `55 a.` |
| `C1-Public` | J1(H): Lisière(M1#8), J2(E): Lisière(R1#0), J3(R): Forêt(R:r3.p3), J4(O): Lisière(M3#7), J5(I): Lisière(M3#7), J6(M): Lisière(M1#8) | J1(H): Lisière(R8#2), J2(E): Lisière(R3#11), J3(R): Forêt(R:r3.p3), J4(O): Lisière(R8#2), J5(I): Forêt(M:r6.p1), J6(M): Lisière(R1#0) | J1(H): Lisière(R8#2), J2(E): Lisière(R3#11), J3(R): Forêt(R:r3.p3), J4(O): Lisière(R8#2), J5(I): Lisière(R3#11), J6(M): Lisière(R1#0) **(⚡ J5(I): Forêt(M:r6.p1) -> Lisière(R3#11))** | 3.1: Construction(R1#0), Construction(R8#2), Construction(M3#7), Construction(M1#8), Construction(R3#11) · Engagement standard | **-9 a.** / 0 dém. → `57 a.` |
| `C2` | J1(H): Lisière(M3#7), J2(E): Lisière(R1#0), J3(R): Forêt(R:r3.p3), J4(O): Lisière(M3#7), J5(I): Lisière(M1#8), J6(M): Lisière(M1#8) | J1(H): Lisière(R3#11), J2(E): Lisière(R8#2), J3(R): Forêt(R:r3.p3), J4(O): Lisière(R3#11), J5(I): Lisière(R1#0), J6(M): Lisière(R8#2) | J1(H): Lisière(R3#11), J2(E): Lisière(R8#2), J3(R): Forêt(R:r3.p3), J4(O): Lisière(R3#11), J5(I): Lisière(R1#0), J6(M): Lisière(R8#2) | 3.1: Construction(R1#0), Construction(R8#2), Construction(M3#7), Construction(M1#8), Construction(R3#11) · Engagement standard | **-9 a.** / 0 dém. → `57 a.` |
| `B` | J1(H): Lisière(M1#8), J2(E): Forêt(E:r2.p2), J3(R): Forêt(R:r3.p3), J4(O): Lisière(M3#7), J5(I): Lisière(M1#8), J6(M): Forêt(M:r6.p1) | J1(H): Lisière(R1#0), J2(E): Forêt(E:r2.p2), J3(R): Forêt(R:r3.p3), J4(O): Lisière(R1#0), J5(I): Lisière(M3#7), J6(M): Forêt(M:r6.p1) | J1(H): Lisière(R1#0), J2(E): Forêt(E:r2.p2), J3(R): Forêt(R:r3.p3), J4(O): Lisière(R1#0), J5(I): Lisière(M3#7), J6(M): Forêt(M:r6.p1) | 3.1: Construction(R1#0), Construction(M3#7), Construction(M1#8) · Engagement standard | **-6 a.** / 0 dém. → `60 a.` |

#### Tour 2

- **Paravents tirés (communs aux régimes)** : J1(H): Abatteuse(H:r1.p3) dés=(1,3)->col. 1 ; J2(E): Bulldozer(E:r2.p3) dés=(3,3)->col. 3 ; J3(R): Bulldozer(I:r5.p2) dés=(4,4)->col. 4 ; J4(O): Abatteuse(O:r4.p3) dés=(5,4)->col. 4 ; J5(I): Bulldozer(R:r3.p2) dés=(2,4)->col. 2 ; J6(M): Abatteuse(M:r6.p3) dés=(2,2)->col. 2

| Régime | Poses `2.1` | Poses `2.2` Réflexion | Poses `2.2` Définitif (⚡ réajustements) | Résolution `3.1–5.2` (Projets, Ouverture, Actions) | Coupe / Démont. / Reste |
|---|---|---|---|---|---|
| `A` | J1(H): Lisière(G15#6), J2(E): Forêt(E:r2.p3), J3(R): Lisière(G6#5), J4(O): Lisière(G15#6), J5(I): Lisière(G13#9), J6(M): Lisière(G13#9) | J1(H): Campement, J2(E): Lisière(G6#5), J3(R): Forêt(R:r3.p5), J4(O): Forêt(O:r4.p3), J5(I): Forêt(E:r2.p3), J6(M): Campement | J1(H): Campement, J2(E): Lisière(G6#5), J3(R): Forêt(R:r3.p5), J4(O): Forêt(O:r4.p3), J5(I): Forêt(E:r2.p3), J6(M): Campement | 3.1: Construction(G6#5), Construction(G15#6), Construction(G13#9), Campement(Sabotage semé au sac) · Engagement standard · J3(R) Croc->Forêt(R:r3.p5) | **-10 a.** / 0 dém. → `49 a.` |
| `C1-Public` | J1(H): Forêt(M:r6.p4), J2(E): Rêve(col. 6), J3(R): Forêt(R:r3.p5), J4(O): Forêt(O:r4.p3), J5(I): Forêt(R:r3.p3), J6(M): Forêt(M:r6.p4) | J1(H): Forêt(H:r1.p3), J2(E): Forêt(H:r1.p3), J3(R): Forêt(I:r5.p2), J4(O): Forêt(O:r4.p3), J5(I): Forêt(R:r3.p3), J6(M): Forêt(M:r6.p4) | J1(H): Forêt(H:r1.p3), J2(E): Forêt(H:r1.p3), J3(R): Forêt(I:r5.p2), J4(O): Forêt(O:r4.p3), J5(I): Forêt(R:r3.p3), J6(M): Forêt(M:r6.p4) | Engagement standard · J3(R) Croc->Forêt(R:r3.p5) | **-3 a.** / 0 dém. → `55 a.` |
| `C2` | J1(H): Forêt(M:r6.p4), J2(E): Rêve(col. 6), J3(R): Forêt(R:r3.p3), J4(O): Forêt(O:r4.p3), J5(I): Forêt(R:r3.p3), J6(M): Forêt(M:r6.p4) | J1(H): Forêt(H:r1.p3), J2(E): Forêt(I:r5.p3), J3(R): Forêt(M:r6.p4), J4(O): Forêt(O:r4.p3), J5(I): Forêt(H:r1.p3), J6(M): Lisière(G15#6) | J1(H): Forêt(H:r1.p3), J2(E): Lisière(G15#6), J3(R): Forêt(M:r6.p4), J4(O): Forêt(O:r4.p3), J5(I): Forêt(H:r1.p3), J6(M): Lisière(G15#6) **(⚡ J2(E): Forêt(I:r5.p3) -> Lisière(G15#6))** | 3.1: Construction(G15#6) · Engagement standard | **-3 a.** / 0 dém. → `55 a.` |
| `B` | J1(H): Forêt(O:r4.p3), J2(E): Forêt(R:r3.p3), J3(R): Campement, J4(O): Forêt(O:r4.p3), J5(I): Forêt(R:r3.p3), J6(M): Campement | J1(H): Lisière(G15#6), J2(E): Forêt(H:r1.p3), J3(R): Forêt(H:r1.p3), J4(O): Forêt(M:r6.p4), J5(I): Forêt(M:r6.p4), J6(M): Forêt(M:r6.p4) | J1(H): Lisière(G15#6), J2(E): Forêt(H:r1.p3), J3(R): Forêt(H:r1.p3), J4(O): Forêt(M:r6.p4), J5(I): Forêt(M:r6.p4), J6(M): Forêt(M:r6.p4) | 3.1: Campement(Sabotage semé au sac) · Engagement standard | **-4 a.** / 0 dém. → `57 a.` |

#### Tour 3

- **État & Paravents par régime** *(après divergence d'historique aux tours précédents)* :
  - `A` (43a fin tour) — Paravents : J1(H): Bulldozer(H:r1.p2) dés=(4,3)->col. 3 ; J2(E): Bulldozer(E:r2.p3) dés=(6,3)->col. 3 ; J3(R): Abatteuse(R:r3.p4) dés=(2,3)->col. 2 ; J4(O): Bulldozer(O:r4.p2) dés=(2,1)->col. 1 ; J5(I): Bulldozer(M:r6.p2) dés=(2,4)->col. 2 ; J6(M): Abatteuse(M:r6.p3) dés=(3,2)->col. 2
  - `C1-Public` (48a fin tour) — Paravents : J1(H): Abatteuse(I:r5.p3) dés=(4,3)->col. 3 ; J2(E): Bulldozer(E:r2.p3) dés=(6,3)->col. 3 ; J3(R): Abatteuse(E:r2.p1) dés=(2,3)->col. 2 ; J4(O): Le Patron (2,1) ; J5(I): Bulldozer(H:r1.p2) dés=(2,4)->col. 2 ; J6(M): Bulldozer(M:r6.p2) dés=(3,2)->col. 2
  - `C2` (50a fin tour) — Paravents : J1(H): Abatteuse(I:r5.p3) dés=(4,3)->col. 3 ; J2(E): Bulldozer(E:r2.p3) dés=(6,3)->col. 3 ; J3(R): Abatteuse(E:r2.p1) dés=(2,3)->col. 2 ; J4(O): Le Patron (2,1) ; J5(I): Bulldozer(H:r1.p2) dés=(2,4)->col. 2 ; J6(M): Bulldozer(M:r6.p2) dés=(3,2)->col. 2
  - `B` (53a fin tour) — Paravents : J1(H): Bulldozer(H:r1.p2) dés=(4,3)->col. 3 ; J2(E): Bulldozer(E:r2.p3) dés=(6,3)->col. 3 ; J3(R): Abatteuse(R:r3.p4) dés=(2,3)->col. 2 ; J4(O): Bulldozer(O:r4.p2) dés=(2,1)->col. 1 ; J5(I): Bulldozer(M:r6.p2) dés=(2,4)->col. 2 ; J6(M): Bulldozer(R:r3.p3) dés=(3,2)->col. 2

| Régime | Poses `2.1` | Poses `2.2` Réflexion | Poses `2.2` Définitif (⚡ réajustements) | Résolution `3.1–5.2` (Projets, Ouverture, Actions) | Coupe / Démont. / Reste |
|---|---|---|---|---|---|
| `A` | J1(H): Lisière(G10#3), J2(E): Forêt(E:r2.p1), J3(R): Lisière(G10#3), J4(O): Lisière(G5#4), J5(I): Forêt(I:r5.p3), J6(M): Lisière(G7#10) | J1(H): Forêt(E:r2.p1), J2(E): Forêt(E:r2.p3), J3(R): Forêt(E:r2.p3), J4(O): Lisière(G7#10), J5(I): Lisière(G5#4), J6(M): Forêt(I:r5.p1) | J1(H): Forêt(E:r2.p1), J2(E): Forêt(E:r2.p3), J3(R): Forêt(E:r2.p3), J4(O): Lisière(G7#10), J5(I): Forêt(I:r5.p1), J6(M): Lisière(G5#4) **(⚡ J5(I): Lisière(G5#4) -> Forêt(I:r5.p1); J6(M): Forêt(I:r5.p1) -> Lisière(G5#4))** | 3.1: Construction(G10#3), Construction(G5#4), Construction(G7#10) · Engagement standard | **-7 a.** / 0 dém. → `43 a.` |
| `C1-Public` | J1(H): Lisière(R8#2), J2(E): Forêt(E:r2.p1), J3(R): Lisière(R8#2), J4(O): Forêt(O:r4.p4), J5(I): Forêt(I:r5.p3), J6(M): Forêt(M:r6.p3) | J1(H): Forêt(I:r5.p2), J2(E): Lisière(R3#11), J3(R): Forêt(E:r2.p3), J4(O): Forêt(O:r4.p4), J5(I): Forêt(M:r6.p5), J6(M): Lisière(R3#11) | J1(H): Forêt(M:r6.p5), J2(E): Lisière(R3#11), J3(R): Forêt(E:r2.p3), J4(O): Forêt(O:r4.p4), J5(I): Forêt(M:r6.p5), J6(M): Lisière(R3#11) **(⚡ J1(H): Forêt(I:r5.p2) -> Forêt(M:r6.p5))** | 3.1: Construction(R8#2), Construction(R3#11) · Le Patron inspecte r4(O) ; Patron->Abatteuse(O:r4) col. 2 ; Patron->Bulldozer(O:r4) col. 1 | **-7 a.** / 0 dém. → `48 a.` |
| `C2` | J1(H): Lisière(R8#2), J2(E): Forêt(E:r2.p1), J3(R): Lisière(R8#2), J4(O): Forêt(O:r4.p2), J5(I): Forêt(I:r5.p3), J6(M): Forêt(M:r6.p3) | J1(H): Forêt(I:r5.p2), J2(E): Forêt(M:r6.p5), J3(R): Forêt(E:r2.p3), J4(O): Forêt(O:r4.p2), J5(I): Forêt(M:r6.p5), J6(M): Forêt(E:r2.p3) | J1(H): Forêt(I:r5.p2), J2(E): Forêt(M:r6.p5), J3(R): Forêt(E:r2.p3), J4(O): Forêt(O:r4.p2), J5(I): Forêt(M:r6.p5), J6(M): Forêt(E:r2.p3) | 3.1: Construction(R8#2) · Le Patron inspecte r4(O) ; Patron->Abatteuse(O:r4) col. 2 ; Patron->Bulldozer(O:r4) col. 1 | **-6 a.** / 0 dém. → `50 a.` |
| `B` | J1(H): Forêt(H:r1.p1), J2(E): Forêt(R:r3.p5), J3(R): Forêt(R:r3.p5), J4(O): Forêt(R:r3.p5), J5(I): Forêt(I:r5.p4), J6(M): Forêt(M:r6.p3) | J1(H): Forêt(H:r1.p1), J2(E): Forêt(O:r4.p3), J3(R): Lisière(G15#6), J4(O): Forêt(O:r4.p3), J5(I): Forêt(I:r5.p4), J6(M): Lisière(G15#6) | J1(H): Forêt(H:r1.p1), J2(E): Forêt(O:r4.p3), J3(R): Lisière(G15#6), J4(O): Forêt(O:r4.p3), J5(I): Forêt(I:r5.p4), J6(M): Lisière(G15#6) | 3.1: Construction(G15#6) · Engagement standard · J3(R) Croc->Forêt(I:r5.p4) | **-4 a.** / 0 dém. → `53 a.` |

#### Tour 4

- **État & Paravents par régime** *(après divergence d'historique aux tours précédents)* :
  - `A` (35a fin tour) — Paravents : J1(H): Abatteuse(I:r5.p3) dés=(6,3)->col. 3 ; J2(E): Abatteuse(R:r3.p5) dés=(3,6)->col. 3 ; J3(R): Bulldozer(O:r4.p4) dés=(6,4)->col. 4 ; J4(O): Abatteuse(M:r6.p3) dés=(6,1)->col. 1 ; J5(I): Bulldozer(E:r2.p3) dés=(3,2)->col. 2 ; J6(M): Abatteuse(O:r4.p2) dés=(2,3)->col. 2
  - `C1-Public` (43a fin tour) — Paravents : J1(H): Bulldozer(I:r5.p2) dés=(6,3)->col. 3 ; J2(E): Le Patron (3,6) ; J3(R): Bulldozer(H:r1.p3) dés=(6,4)->col. 4 ; J4(O): Bulldozer(E:r2.p4) dés=(6,1)->col. 1 ; J5(I): Abatteuse(M:r6.p5) dés=(3,2)->col. 2 ; J6(M): Abatteuse(R:r3.p4) dés=(2,3)->col. 2
  - `C2` (44a fin tour) — Paravents : J1(H): Bulldozer(I:r5.p2) dés=(6,3)->col. 3 ; J2(E): Abatteuse(E:r2.p3) dés=(3,6)->col. 3 ; J3(R): Bulldozer(M:r6.p3) dés=(6,4)->col. 4 ; J4(O): Bulldozer(E:r2.p3) dés=(6,1)->col. 1 ; J5(I): Abatteuse(M:r6.p5) dés=(3,2)->col. 2 ; J6(M): Abatteuse(R:r3.p4) dés=(2,3)->col. 2
  - `B` (50a fin tour) — Paravents : J1(H): Abatteuse(I:r5.p3) dés=(6,3)->col. 3 ; J2(E): Bulldozer(R:r3.p4) dés=(3,6)->col. 3 ; J3(R): Bulldozer(M:r6.p2) dés=(6,4)->col. 4 ; J4(O): Bulldozer(O:r4.p3) dés=(6,1)->col. 1 ; J5(I): Bulldozer(E:r2.p3) dés=(3,2)->col. 2 ; J6(M): Abatteuse(O:r4.p3) dés=(2,3)->col. 2

| Régime | Poses `2.1` | Poses `2.2` Réflexion | Poses `2.2` Définitif (⚡ réajustements) | Résolution `3.1–5.2` (Projets, Ouverture, Actions) | Coupe / Démont. / Reste |
|---|---|---|---|---|---|
| `A` | J1(H): Lisière(G6#5), J2(E): Rêve(col. 6), J3(R): Forêt(R:r3.p5), J4(O): Lisière(G6#5), J5(I): Forêt(R:r3.p5), J6(M): Forêt(R:r3.p5) | J1(H): Rêve(col. 6), J2(E): Forêt(H:r1.p5), J3(R): Forêt(H:r1.p5), J4(O): Forêt(O:r4.p5), J5(I): Forêt(O:r4.p5), J6(M): Forêt(O:r4.p5) | J1(H): Forêt(H:r1.p5), J2(E): Forêt(H:r1.p5), J3(R): Forêt(H:r1.p5), J4(O): Forêt(O:r4.p5), J5(I): Forêt(O:r4.p5), J6(M): Forêt(O:r4.p5) **(⚡ J1(H): Rêve(col. 6) -> Forêt(H:r1.p5))** | 3.1: Construction(G6#5) · Engagement standard · J3(R) Croc->Forêt(H:r1.p5) | **-10 a.** / 0 dém. → `35 a.` |
| `C1-Public` | J1(H): Forêt(I:r5.p1), J2(E): Forêt(E:r2.p5), J3(R): Rêve(col. 5), J4(O): Forêt(E:r2.p5), J5(I): Forêt(I:r5.p1), J6(M): Forêt(E:r2.p5) | J1(H): Forêt(H:r1.p5), J2(E): Forêt(H:r1.p5), J3(R): Forêt(O:r4.p5), J4(O): Forêt(O:r4.p5), J5(I): Forêt(H:r1.p5), J6(M): Forêt(O:r4.p5) | J1(H): Forêt(H:r1.p5), J2(E): Forêt(H:r1.p5), J3(R): Forêt(O:r4.p5), J4(O): Forêt(O:r4.p5), J5(I): Forêt(H:r1.p5), J6(M): Forêt(O:r4.p5) | Engagement standard · J3(R) Croc->Forêt(E:r2.p5) | **-5 a.** / 0 dém. → `43 a.` |
| `C2` | J1(H): Forêt(I:r5.p1), J2(E): Forêt(E:r2.p3), J3(R): Forêt(R:r3.p5), J4(O): Forêt(O:r4.p5), J5(I): Forêt(O:r4.p5), J6(M): Forêt(O:r4.p5) | J1(H): Forêt(I:r5.p1), J2(E): Lisière(G6#5), J3(R): Forêt(E:r2.p3), J4(O): Forêt(E:r2.p3), J5(I): Forêt(R:r3.p5), J6(M): Forêt(R:r3.p5) | J1(H): Forêt(I:r5.p1), J2(E): Rêve(col. 5), J3(R): Forêt(E:r2.p3), J4(O): Forêt(E:r2.p3), J5(I): Forêt(R:r3.p5), J6(M): Forêt(R:r3.p5) **(⚡ J2(E): Lisière(G6#5) -> Rêve(col. 5))** | Engagement standard · J3(R) Croc->Forêt(O:r4.p5) | **-6 a.** / 0 dém. → `44 a.` |
| `B` | J1(H): Forêt(M:r6.p5), J2(E): Rêve(col. 6), J3(R): Rêve(col. 6), J4(O): Forêt(O:r4.p3), J5(I): Forêt(I:r5.p1), J6(M): Forêt(M:r6.p5) | J1(H): Lisière(G6#5), J2(E): Forêt(O:r4.p4), J3(R): Forêt(I:r5.p1), J4(O): Lisière(G6#5), J5(I): Forêt(O:r4.p4), J6(M): Forêt(O:r4.p4) | J1(H): Lisière(G6#5), J2(E): Forêt(O:r4.p4), J3(R): Forêt(I:r5.p1), J4(O): Lisière(G6#5), J5(I): Forêt(O:r4.p4), J6(M): Forêt(O:r4.p4) | 3.1: Construction(G6#5) · Engagement standard | **-3 a.** / 0 dém. → `50 a.` |

#### Tour 5

- **État & Paravents par régime** *(après divergence d'historique aux tours précédents)* :
  - `A` (32a fin tour) — Paravents : J1(H): Bulldozer(E:r2.p4) dés=(1,5)->col. 1 ; J2(E): Bulldozer(O:r4.p4) dés=(5,3)->col. 3 ; J3(R): Abatteuse(H:r1.p4) dés=(5,4)->col. 4 ; J4(O): Sabotage (6,3) ; J5(I): Abatteuse(O:r4.p2) dés=(4,6)->col. 4 ; J6(M): Abatteuse(I:r5.p3) dés=(2,1)->col. 1
  - `C1-Public` (39a fin tour) — Paravents : J1(H): Abatteuse(M:r6.p5) dés=(1,5)->col. 1 ; J2(E): Le Patron (5,3) ; J3(R): Abatteuse(I:r5.p3) dés=(5,4)->col. 4 ; J4(O): Abatteuse(H:r1.p4) dés=(6,3)->col. 3 ; J5(I): Bulldozer(I:r5.p2) dés=(4,6)->col. 4 ; J6(M): Bulldozer(H:r1.p2) dés=(2,1)->col. 1
  - `C2` (39a fin tour) — Paravents : J1(H): Abatteuse(M:r6.p5) dés=(1,5)->col. 1 ; J2(E): Bulldozer(E:r2.p4) dés=(5,3)->col. 3 ; J3(R): Abatteuse(I:r5.p3) dés=(5,4)->col. 4 ; J4(O): Abatteuse(H:r1.p4) dés=(6,3)->col. 3 ; J5(I): Bulldozer(I:r5.p2) dés=(4,6)->col. 4 ; J6(M): Bulldozer(R:r3.p3) dés=(2,1)->col. 1
  - `B` (49a fin tour) — Paravents : J1(H): Bulldozer(O:r4.p3) dés=(1,5)->col. 1 [Altérée] ; J2(E): Bulldozer(M:r6.p2) dés=(5,3)->col. 3 ; J3(R): Abatteuse(H:r1.p4) dés=(5,4)->col. 4 ; J4(O): Sabotage (6,3) ; J5(I): Abatteuse(O:r4.p4) dés=(4,6)->col. 4 ; J6(M): Abatteuse(I:r5.p3) dés=(2,1)->col. 1

| Régime | Poses `2.1` | Poses `2.2` Réflexion | Poses `2.2` Définitif (⚡ réajustements) | Résolution `3.1–5.2` (Projets, Ouverture, Actions) | Coupe / Démont. / Reste |
|---|---|---|---|---|---|
| `A` | J1(H): Forêt(M:r6.p5), J2(E): Lisière(R8#2), J3(R): Lisière(R8#2), J4(O): Forêt(O:r4.p5), J5(I): Forêt(I:r5.p1), J6(M): Forêt(M:r6.p5) | J1(H): Forêt(O:r4.p5), J2(E): Forêt(I:r5.p1), J3(R): Forêt(R:r3.p5), J4(O): Forêt(R:r3.p5), J5(I): Forêt(R:r3.p5), J6(M): Forêt(O:r4.p5) | J1(H): Forêt(O:r4.p5), J2(E): Forêt(I:r5.p1), J3(R): Forêt(R:r3.p5), J4(O): Forêt(R:r3.p5), J5(I): Forêt(R:r3.p5), J6(M): Forêt(O:r4.p5) | 3.1: Construction(R8#2) · Engagement standard · J4(O) Sabotage->Abatteuse(R:r3) [Sabotage] | **-5 a.** / 0 dém. → `32 a.` |
| `C1-Public` | J1(H): Forêt(M:r6.p5), J2(E): Forêt(E:r2.p5), J3(R): Forêt(H:r1.p5), J4(O): Forêt(H:r1.p5), J5(I): Forêt(I:r5.p2), J6(M): Forêt(H:r1.p2) | J1(H): Forêt(M:r6.p5), J2(E): Forêt(E:r2.p5), J3(R): Forêt(M:r6.p5), J4(O): Forêt(O:r4.p4), J5(I): Forêt(I:r5.p2), J6(M): Forêt(H:r1.p5) | J1(H): Lisière(G15#6), J2(E): Forêt(E:r2.p5), J3(R): Lisière(G15#6), J4(O): Forêt(M:r6.p5), J5(I): Forêt(I:r5.p2), J6(M): Forêt(H:r1.p5) **(⚡ J1(H): Forêt(M:r6.p5) -> Lisière(G15#6); J3(R): Forêt(M:r6.p5) -> Lisière(G15#6); J4(O): Forêt(O:r4.p4) -> Forêt(M:r6.p5))** | 3.1: Construction(G15#6) · Engagement standard | **-7 a.** / 0 dém. → `39 a.` |
| `C2` | J1(H): Forêt(M:r6.p5), J2(E): Forêt(E:r2.p5), J3(R): Forêt(H:r1.p5), J4(O): Forêt(H:r1.p5), J5(I): Forêt(I:r5.p2), J6(M): Forêt(H:r1.p5) | J1(H): Forêt(M:r6.p5), J2(E): Forêt(E:r2.p5), J3(R): Forêt(M:r6.p5), J4(O): Forêt(M:r6.p5), J5(I): Forêt(I:r5.p2), J6(M): Forêt(E:r2.p5) | J1(H): Forêt(I:r5.p2), J2(E): Forêt(M:r6.p5), J3(R): Forêt(M:r6.p5), J4(O): Forêt(E:r2.p5), J5(I): Forêt(M:r6.p5), J6(M): Forêt(E:r2.p5) **(⚡ J1(H): Forêt(M:r6.p5) -> Forêt(I:r5.p2); J2(E): Forêt(E:r2.p5) -> Forêt(M:r6.p5); J4(O): Forêt(M:r6.p5) -> Forêt(E:r2.p5); J5(I): Forêt(I:r5.p2) -> Forêt(M:r6.p5))** | Engagement standard | **-6 a.** / 0 dém. → `39 a.` |
| `B` | J1(H): Forêt(M:r6.p1), J2(E): Forêt(O:r4.p2), J3(R): Forêt(O:r4.p5), J4(O): Forêt(O:r4.p2), J5(I): Forêt(I:r5.p3), J6(M): Forêt(M:r6.p1) | J1(H): Lisière(G13#9), J2(E): Forêt(E:r2.p5), J3(R): Forêt(E:r2.p5), J4(O): Forêt(O:r4.p5), J5(I): Forêt(O:r4.p5), J6(M): Forêt(E:r2.p5) | J1(H): Lisière(G13#9), J2(E): Forêt(E:r2.p5), J3(R): Forêt(E:r2.p5), J4(O): Forêt(O:r4.p5), J5(I): Forêt(O:r4.p5), J6(M): Forêt(E:r2.p5) | Engagement standard · J4(O) Sabotage->Abatteuse(O:r4) [Sabotage], J3(R) Croc->Forêt(E:r2.p5) | **-3 a.** / 0 dém. → `49 a.` |

#### Tour 6

- **État & Paravents par régime** *(après divergence d'historique aux tours précédents)* :
  - `A` (31a fin tour) — Paravents : J1(H): Bulldozer(R:r3.p1) dés=(3,0)->col. 3 ; J2(E): Abatteuse(O:r4.p4) dés=(5,0)->col. 5 ; J3(R): Le Patron (2,0) ; J4(O): Bulldozer(I:r5.p1) dés=(2,1)->col. 1 ; J5(I): Abatteuse(E:r2.p1) dés=(2,0)->col. 2 ; J6(M): Abatteuse(M:r6.p4) dés=(2,0)->col. 2
  - `C1-Public` (32a fin tour) — Paravents : J1(H): Bulldozer(R:r3.p3) dés=(3,0)->col. 3 ; J2(E): Abatteuse(R:r3.p4) dés=(5,0)->col. 5 ; J3(R): Bulldozer(O:r4.p3) dés=(2,0)->col. 2 ; J4(O): Abatteuse(O:r4.p4) dés=(2,1)->col. 1 ; J5(I): Bulldozer(M:r6.p3) dés=(2,0)->col. 2 ; J6(M): Bulldozer(E:r2.p5) dés=(2,0)->col. 2
  - `C2` (30a fin tour) — Paravents : J1(H): Bulldozer(M:r6.p2) dés=(3,0)->col. 3 ; J2(E): Bulldozer(E:r2.p4) dés=(5,0)->col. 5 ; J3(R): Bulldozer(O:r4.p4) dés=(2,0)->col. 2 ; J4(O): Abatteuse(O:r4.p4) dés=(2,1)->col. 1 ; J5(I): Le Patron (2,0) ; J6(M): Abatteuse(R:r3.p5) dés=(2,0)->col. 2
  - `B` (46a fin tour) — Paravents : J1(H): Bulldozer(R:r3.p4) dés=(3,0)->col. 3 ; J2(E): Abatteuse(O:r4.p2) dés=(5,0)->col. 5 ; J3(R): Le Patron (2,0) ; J4(O): Bulldozer(I:r5.p1) dés=(2,1)->col. 1 ; J5(I): Abatteuse(E:r2.p1) dés=(2,0)->col. 2 ; J6(M): Abatteuse(M:r6.p4) dés=(2,0)->col. 2

| Régime | Poses `2.1` | Poses `2.2` Réflexion | Poses `2.2` Définitif (⚡ réajustements) | Résolution `3.1–5.2` (Projets, Ouverture, Actions) | Coupe / Démont. / Reste |
|---|---|---|---|---|---|
| `A` | J1(H): Forêt(R:r3.p1), J2(E): Forêt(O:r4.p5), J3(R): Forêt(R:r3.p1), J4(O): Rêve(col. 5), J5(I): Forêt(O:r4.p5), J6(M): Forêt(O:r4.p5) | J1(H): Forêt(R:r3.p5), J2(E): Forêt(I:r5.p1), J3(R): Forêt(R:r3.p5), J4(O): Forêt(M:r6.p4), J5(I): Forêt(I:r5.p1), J6(M): Forêt(R:r3.p5) | J1(H): Forêt(R:r3.p5), J2(E): Forêt(I:r5.p1), J3(R): Forêt(R:r3.p5), J4(O): Forêt(M:r6.p4), J5(I): Forêt(I:r5.p1), J6(M): Forêt(R:r3.p5) | Engagement standard | **-3 a.** / 0 dém. → `31 a.` |
| `C1-Public` | J1(H): Forêt(H:r1.p5), J2(E): Forêt(E:r2.p5), J3(R): Forêt(H:r1.p5), J4(O): Rêve(col. 4), J5(I): Forêt(I:r5.p5), J6(M): Forêt(H:r1.p5) | J1(H): Forêt(I:r5.p5), J2(E): Forêt(E:r2.p5), J3(R): Forêt(R:r3.p4), J4(O): Forêt(M:r6.p4), J5(I): Forêt(R:r3.p4), J6(M): Forêt(R:r3.p4) | J1(H): Forêt(I:r5.p5), J2(E): Forêt(E:r2.p5), J3(R): Forêt(R:r3.p4), J4(O): Forêt(M:r6.p4), J5(I): Forêt(R:r3.p4), J6(M): Forêt(R:r3.p4) | Engagement standard · J3(R) Croc->Forêt(H:r1.p5) | **-7 a.** / 0 dém. → `32 a.` |
| `C2` | J1(H): Forêt(R:r3.p5), J2(E): Forêt(E:r2.p5), J3(R): Forêt(R:r3.p5), J4(O): Forêt(R:r3.p5), J5(I): Forêt(I:r5.p4), J6(M): Forêt(M:r6.p4) | J1(H): Forêt(I:r5.p4), J2(E): Forêt(E:r2.p5), J3(R): Lisière(G6#5), J4(O): Forêt(O:r4.p5), J5(I): Forêt(I:r5.p4), J6(M): Forêt(O:r4.p5) | J1(H): Forêt(I:r5.p4), J2(E): Forêt(E:r2.p5), J3(R): Lisière(G6#5), J4(O): Forêt(O:r4.p5), J5(I): Forêt(I:r5.p4), J6(M): Forêt(O:r4.p5) | Engagement standard | **-9 a.** / 1 dém. → `30 a.` |
| `B` | J1(H): Forêt(E:r2.p3), J2(E): Forêt(E:r2.p3), J3(R): Forêt(M:r6.p5), J4(O): Forêt(M:r6.p5), J5(I): Forêt(I:r5.p3), J6(M): Forêt(M:r6.p5) | J1(H): Forêt(O:r4.p4), J2(E): Forêt(I:r5.p3), J3(R): Forêt(O:r4.p4), J4(O): Forêt(O:r4.p4), J5(I): Forêt(R:r3.p3), J6(M): Forêt(R:r3.p3) | J1(H): Forêt(O:r4.p4), J2(E): Forêt(R:r3.p3), J3(R): Forêt(O:r4.p4), J4(O): Forêt(O:r4.p4), J5(I): Forêt(R:r3.p3), J6(M): Forêt(R:r3.p3) **(⚡ J2(E): Forêt(I:r5.p3) -> Forêt(R:r3.p3))** | Engagement standard | **-3 a.** / 0 dém. → `46 a.` |

#### Tour 7

- **État & Paravents par régime** *(après divergence d'historique aux tours précédents)* :
  - `A` (23a fin tour) — Paravents : J1(H): Abatteuse(M:r6.p4) dés=(4,0)->col. 4 ; J2(E): Bulldozer(O:r4.p5) dés=(3,0)->col. 3 ; J3(R): Abatteuse(H:r1.p2) dés=(3,0)->col. 3 ; J4(O): Abatteuse(R:r3.p5) dés=(6,5)->col. 5 ; J5(I): Le Patron (4,0) ; J6(M): Abatteuse(E:r2.p4) dés=(6,0)->col. 6
  - `C1-Public` (20a fin tour) — Paravents : J1(H): Abatteuse(O:r4.p5) dés=(4,0)->col. 4 ; J2(E): Abatteuse(E:r2.p5) dés=(3,0)->col. 3 ; J3(R): Abatteuse(M:r6.p5) dés=(3,0)->col. 3 ; J4(O): Le Patron (6,5) ; J5(I): Bulldozer(O:r4.p4) dés=(4,0)->col. 4 ; J6(M): Bulldozer(R:r3.p3) dés=(6,0)->col. 6
  - `C2` (25a fin tour) — Paravents : J1(H): Abatteuse(O:r4.p4) dés=(4,0)->col. 4 ; J2(E): Bulldozer(H:r1.p2) dés=(3,0)->col. 3 ; J3(R): Abatteuse(M:r6.p4) dés=(3,0)->col. 3 ; J4(O): Bulldozer(I:r5.p4) dés=(6,5)->col. 5 ; J5(I): Bulldozer(O:r4.p4) dés=(4,0)->col. 4 ; J6(M): Bulldozer(M:r6.p4) dés=(6,0)->col. 6
  - `B` (44a fin tour) — Paravents : J1(H): Le Patron (4,0) ; J2(E): Bulldozer(M:r6.p2) dés=(3,0)->col. 3 ; J3(R): Bulldozer(E:r2.p4) dés=(3,0)->col. 3 ; J4(O): Abatteuse(H:r1.p4) dés=(6,5)->col. 5 ; J5(I): Abatteuse(E:r2.p1) dés=(4,0)->col. 4 ; J6(M): Bulldozer(I:r5.p3) dés=(6,0)->col. 6

| Régime | Poses `2.1` | Poses `2.2` Réflexion | Poses `2.2` Définitif (⚡ réajustements) | Résolution `3.1–5.2` (Projets, Ouverture, Actions) | Coupe / Démont. / Reste |
|---|---|---|---|---|---|
| `A` | J1(H): Forêt(M:r6.p5), J2(E): Forêt(E:r2.p5), J3(R): Forêt(I:r5.p5), J4(O): Forêt(O:r4.p5), J5(I): Forêt(I:r5.p5), J6(M): Forêt(I:r5.p5) | J1(H): Forêt(O:r4.p5), J2(E): Forêt(E:r2.p5), J3(R): Forêt(E:r2.p5), J4(O): Forêt(O:r4.p5), J5(I): Forêt(M:r6.p5), J6(M): Forêt(R:r3.p5) | J1(H): Forêt(O:r4.p5), J2(E): Forêt(E:r2.p5), J3(R): Forêt(E:r2.p5), J4(O): Forêt(O:r4.p5), J5(I): Forêt(M:r6.p5), J6(M): Forêt(R:r3.p5) | Engagement standard | **-11 a.** / 1 dém. → `23 a.` |
| `C1-Public` | J1(H): Forêt(M:r6.p5), J2(E): Forêt(O:r4.p5), J3(R): Forêt(R:r3.p4), J4(O): Forêt(O:r4.p5), J5(I): Forêt(O:r4.p5), J6(M): Forêt(M:r6.p5) | J1(H): Forêt(I:r5.p4), J2(E): Forêt(R:r3.p4), J3(R): Forêt(I:r5.p4), J4(O): Forêt(I:r5.p4), J5(I): Forêt(R:r3.p4), J6(M): Forêt(R:r3.p3) | J1(H): Forêt(I:r5.p4), J2(E): Forêt(R:r3.p4), J3(R): Forêt(I:r5.p4), J4(O): Forêt(I:r5.p4), J5(I): Forêt(R:r3.p4), J6(M): Forêt(R:r3.p3) | Engagement standard · J3(R) Croc->Forêt(I:r5.p4) | **-12 a.** / 1 dém. → `20 a.` |
| `C2` | J1(H): Forêt(O:r4.p4), J2(E): Forêt(E:r2.p5), J3(R): Forêt(R:r3.p5), J4(O): Forêt(I:r5.p5), J5(I): Forêt(I:r5.p5), J6(M): Forêt(I:r5.p5) | J1(H): Forêt(E:r2.p5), J2(E): Forêt(R:r3.p5), J3(R): Forêt(O:r4.p4), J4(O): Forêt(E:r2.p5), J5(I): Forêt(O:r4.p4), J6(M): Forêt(R:r3.p5) | J1(H): Forêt(E:r2.p5), J2(E): Forêt(R:r3.p5), J3(R): Forêt(O:r4.p4), J4(O): Forêt(E:r2.p5), J5(I): Forêt(O:r4.p4), J6(M): Forêt(R:r3.p5) | Engagement standard | **-7 a.** / 0 dém. → `25 a.` |
| `B` | J1(H): Forêt(E:r2.p1), J2(E): Forêt(E:r2.p1), J3(R): Forêt(H:r1.p3), J4(O): Forêt(H:r1.p3), J5(I): Forêt(I:r5.p3), J6(M): Forêt(H:r1.p3) | J1(H): Forêt(M:r6.p1), J2(E): Forêt(I:r5.p3), J3(R): Forêt(O:r4.p5), J4(O): Forêt(I:r5.p3), J5(I): Forêt(O:r4.p5), J6(M): Forêt(M:r6.p1) | J1(H): Forêt(M:r6.p1), J2(E): Forêt(I:r5.p3), J3(R): Forêt(O:r4.p5), J4(O): Forêt(I:r5.p3), J5(I): Forêt(O:r4.p5), J6(M): Forêt(M:r6.p1) | Engagement standard · J3(R) Croc->Forêt(O:r4.p5) | **-3 a.** / 0 dém. → `44 a.` |

#### Tour 8

- **État & Paravents par régime** *(après divergence d'historique aux tours précédents)* :
  - `A` (15a fin tour) — Paravents : J1(H): Bulldozer(H:r1.p5) dés=(4,0)->col. 4 ; J2(E): Sabotage (3,0) ; J3(R): Abatteuse(E:r2.p1) dés=(1,0)->col. 1 ; J4(O): Bulldozer(O:r4.p5) dés=(4,2)->col. 2 ; J5(I): Bulldozer(M:r6.p4) dés=(2,0)->col. 2 ; J6(M): Bulldozer(I:r5.p1) dés=(3,0)->col. 3
  - `C1-Public` (12a fin tour) — Paravents : J1(H): Bulldozer(O:r4.p4) dés=(4,0)->col. 4 ; J2(E): Abatteuse(M:r6.p5) dés=(3,0)->col. 3 ; J3(R): Abatteuse(I:r5.p2) dés=(1,0)->col. 1 ; J4(O): Bulldozer(I:r5.p2) dés=(4,2)->col. 2 ; J5(I): Bulldozer(R:r3.p1) dés=(2,0)->col. 2 ; J6(M): Abatteuse(R:r3.p4) dés=(3,0)->col. 3
  - `C2` (19a fin tour) — Paravents : J1(H): Bulldozer(E:r2.p5) dés=(4,0)->col. 4 ; J2(E): Abatteuse(E:r2.p4) dés=(3,0)->col. 3 ; J3(R): Bulldozer(H:r1.p2) dés=(1,0)->col. 1 ; J4(O): Bulldozer(I:r5.p4) dés=(4,2)->col. 2 ; J5(I): Abatteuse(H:r1.p5) dés=(2,0)->col. 2 ; J6(M): Le Patron (3,0)
  - `B` (37a fin tour) — Paravents : J1(H): Bulldozer(H:r1.p3) dés=(4,0)->col. 4 ; J2(E): Sabotage (3,0) ; J3(R): Bulldozer(I:r5.p3) dés=(1,0)->col. 1 ; J4(O): Le Patron (4,2) ; J5(I): Abatteuse(R:r3.p5) dés=(2,0)->col. 2 ; J6(M): Abatteuse(M:r6.p5) dés=(3,0)->col. 3

| Régime | Poses `2.1` | Poses `2.2` Réflexion | Poses `2.2` Définitif (⚡ réajustements) | Résolution `3.1–5.2` (Projets, Ouverture, Actions) | Coupe / Démont. / Reste |
|---|---|---|---|---|---|
| `A` | J1(H): Forêt(M:r6.p4), J2(E): Forêt(E:r2.p5), J3(R): Rêve(col. 4), J4(O): Rêve(col. 6), J5(I): Forêt(I:r5.p5), J6(M): Forêt(M:r6.p4) | J1(H): Forêt(I:r5.p5), J2(E): Forêt(M:r6.p4), J3(R): Forêt(E:r2.p5), J4(O): Forêt(I:r5.p1), J5(I): Forêt(I:r5.p5), J6(M): Forêt(E:r2.p5) | J1(H): Forêt(I:r5.p5), J2(E): Forêt(M:r6.p4), J3(R): Forêt(E:r2.p5), J4(O): Forêt(I:r5.p1), J5(I): Forêt(I:r5.p5), J6(M): Forêt(E:r2.p5) | Engagement standard | **-8 a.** / 0 dém. → `15 a.` |
| `C1-Public` | J1(H): Forêt(M:r6.p5), J2(E): Forêt(R:r3.p4), J3(R): Forêt(R:r3.p4), J4(O): Rêve(col. 6), J5(I): Forêt(M:r6.p5), J6(M): Forêt(M:r6.p5) | J1(H): Forêt(I:r5.p2), J2(E): Forêt(R:r3.p4), J3(R): Forêt(I:r5.p2), J4(O): Forêt(R:r3.p1), J5(I): Forêt(I:r5.p2), J6(M): Forêt(R:r3.p1) | J1(H): Forêt(I:r5.p2), J2(E): Forêt(R:r3.p4), J3(R): Forêt(R:r3.p1), J4(O): Forêt(I:r5.p2), J5(I): Forêt(I:r5.p2), J6(M): Forêt(R:r3.p1) **(⚡ J3(R): Forêt(I:r5.p2) -> Forêt(R:r3.p1); J4(O): Forêt(R:r3.p1) -> Forêt(I:r5.p2))** | Engagement standard | **-8 a.** / 0 dém. → `12 a.` |
| `C2` | J1(H): Forêt(R:r3.p5), J2(E): Forêt(I:r5.p5), J3(R): Forêt(R:r3.p5), J4(O): Forêt(O:r4.p2), J5(I): Forêt(I:r5.p5), J6(M): Forêt(O:r4.p2) | J1(H): Forêt(I:r5.p5), J2(E): Forêt(H:r1.p5), J3(R): Forêt(E:r2.p5), J4(O): Forêt(E:r2.p5), J5(I): Forêt(R:r3.p5), J6(M): Forêt(E:r2.p5) | J1(H): Forêt(E:r2.p5), J2(E): Forêt(H:r1.p5), J3(R): Forêt(I:r5.p5), J4(O): Forêt(E:r2.p5), J5(I): Forêt(R:r3.p5), J6(M): Forêt(E:r2.p5) **(⚡ J1(H): Forêt(I:r5.p5) -> Forêt(E:r2.p5); J3(R): Forêt(E:r2.p5) -> Forêt(I:r5.p5))** | Engagement standard | **-8 a.** / 0 dém. → `19 a.` |
| `B` | J1(H): Forêt(I:r5.p3), J2(E): Rêve(col. 6), J3(R): Forêt(O:r4.p2), J4(O): Rêve(col. 6), J5(I): Forêt(I:r5.p3), J6(M): Forêt(O:r4.p2) | J1(H): Forêt(H:r1.p3), J2(E): Forêt(H:r1.p3), J3(R): Forêt(O:r4.p4), J4(O): Forêt(H:r1.p3), J5(I): Forêt(O:r4.p4), J6(M): Forêt(O:r4.p4) | J1(H): Forêt(H:r1.p3), J2(E): Forêt(H:r1.p3), J3(R): Forêt(O:r4.p4), J4(O): Forêt(H:r1.p3), J5(I): Forêt(O:r4.p4), J6(M): Forêt(O:r4.p4) | Engagement standard · J2(E) Sabotage->Bulldozer(R:r3) [Sabotage] | **-7 a.** / 0 dém. → `37 a.` |
