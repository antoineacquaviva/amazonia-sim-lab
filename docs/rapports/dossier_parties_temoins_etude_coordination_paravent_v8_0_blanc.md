# Dossier des parties-témoins jumelles — Coordination & Paravents (`v7.4` · `etude_coordination_paravent_v8_0_blanc`)

Ce dossier rejoue **pas à pas, du Tour 1 à la clôture**, les tirages-témoins sélectionnés automatiquement sur la campagne intégrale des **197 cercles** (`3` à `6` joueurs), à maîtrise tactique `B2` strictement constante et sur graines aléatoires strictement identiques à l'ouverture de la partie :
- **`A` (Aveugle complet)** : aucun joueur ne voit les paravents (pas même le sien) avant la révélation ; seule la déconfliction publique sur le plateau est active.
- **`C1-Public` (Autosuffisance + déconfliction publique)** : chacun voit uniquement son propre paravent et évite les collisions publiques sur le plateau, sans émettre ni déduire aucun signal privé sur les paravents voisins.
- **`C2` (Coordination muette Réflexion / Définitif — Jeu réel `v7.4`)** : chacun voit son paravent et coordonne ses poses via l'ordre d'urgence et les réajustements silencieux entre *Réflexion* et *Définitif*.
- **`B` (Plafond à paravents ouverts)** : toute la table voit d'emblée tous les paravents dès le début de l'Étape 2.

- **Traces interactives (`human_trace_1.0`)** : `docs/traces/traces_etude_coordination_paravent_v8_0_blanc.jsonl` (`950` décisions ouvrables dans `docs/human_logger.html`)

## Repères globaux de la campagne de référence

- **Poids total des paravents (`B - A`)** : **+8.66 pts**
- **Part absorbée en autosuffisance (`C1-Public - A`)** : **+3.55 pts**
- **Valeur pure de la coordination muette (`C2 - C1-Public`)** : **-0.12 pts**
- **Gain global de coordination (`C2 - C1-Silo`)** : **+8.09 pts**
- **Friction résiduelle du silence (`B - C2`)** : **+5.24 pts**

---

## Cas 1 — Réussite emblématique de la coordination muette

> C2 rejoint le plafond ouvert B et distance nettement C1-Public grâce à un relais croisé déclenché après l'étape de Réflexion.

- **Identifiant du tirage** : `etude_coordination_paravent_v8_0_blanc__twin01_N3-MOI_r149` | **Cercle** : `N3-MOI` (3 joueurs : J1:M — J2:O — J3:I · dotation initiale `33` arbres) | **Graine** : `seed=20261208, rep=149`

### Bilan final comparé sur ce même tirage

| Régime | Arbres sauvés | Taux de survie | Écart vs `A` | Fin de partie | Tour de clôture |
|---|---:|---:|---:|---|---:|
| **`A`** | `12 / 33` | **36.36 %** | +0.00 pts | Tour 8 atteint | `T8` |
| **`C1-Public`** | `17 / 33` | **51.52 %** | +15.16 pts | Tour 8 atteint | `T8` |
| **`C2`** | `24 / 33` | **72.73 %** | +36.37 pts | Tour 8 atteint | `T8` |
| **`B`** | `24 / 33` | **72.73 %** | +36.37 pts | Tour 8 atteint | `T8` |

### Chronique pas à pas (Tour par Tour sous `A`, `C1-Public`, `C2`, `B`)

#### Tour 1

- **Paravents tirés (communs aux régimes)** : J1(M): Bulldozer(O:r2.p2) dés=(5,2)->col. 2 ; J2(O): Sabotage (2,2) ; J3(I): Sabotage (1,5)

| Régime | Poses `2.1` | Poses `2.2` Réflexion | Poses `2.2` Définitif (⚡ réajustements) | Résolution `3.1–5.2` (Projets, Ouverture, Actions) | Coupe / Démont. / Reste |
|---|---|---|---|---|---|
| `A` | J1(M): Lisière(M1#4), J2(O): Lisière(M3#3), J3(I): Lisière(M1#4) | J1(M): Lisière(M3#3), J2(O): Lisière(G15#2), J3(I): Lisière(G15#2) | J1(M): Lisière(M3#3), J2(O): Lisière(G15#2), J3(I): Lisière(G15#2) | 3.1: Construction(G15#2), Construction(M3#3), Construction(M1#4) · Engagement standard · J3(I) Sabotage->Bulldozer(M:r1) [Sabotage], J2(O) Sabotage->Abatteuse(I:r3) [Sabotage] | **-2 a.** / 0 dém. → `31 a.` |
| `C1-Public` | J1(M): Lisière(M1#4), J2(O): Lisière(M3#3), J3(I): Lisière(M1#4) | J1(M): Lisière(M3#3), J2(O): Lisière(G15#2), J3(I): Lisière(G15#2) | J1(M): Lisière(M3#3), J2(O): Lisière(G15#2), J3(I): Lisière(G15#2) | 3.1: Construction(G15#2), Construction(M3#3), Construction(M1#4) · Engagement standard · J3(I) Sabotage->Bulldozer(M:r1) [Sabotage], J2(O) Sabotage->Abatteuse(I:r3) [Sabotage] | **-2 a.** / 0 dém. → `31 a.` |
| `C2` | J1(M): Lisière(M1#4), J2(O): Lisière(M3#3), J3(I): Lisière(M1#4) | J1(M): Forêt(O:r2.p3), J2(O): Lisière(G15#2), J3(I): Lisière(M3#3) | J1(M): Lisière(G15#2), J2(O): Lisière(G15#2), J3(I): Lisière(M3#3) **(⚡ J1(M): Forêt(O:r2.p3) -> Lisière(G15#2))** | 3.1: Construction(G15#2), Construction(M3#3), Construction(M1#4) · Engagement standard · J3(I) Sabotage->Bulldozer(M:r1) [Sabotage], J2(O) Sabotage->Abatteuse(I:r3) [Sabotage] | **-2 a.** / 0 dém. → `31 a.` |
| `B` | J1(M): Lisière(M1#4), J2(O): Lisière(M3#3), J3(I): Lisière(M1#4) | J1(M): Forêt(O:r2.p3), J2(O): Forêt(O:r2.p3), J3(I): Lisière(M3#3) | J1(M): Forêt(O:r2.p3), J2(O): Forêt(O:r2.p3), J3(I): Lisière(M3#3) | 3.1: Construction(M3#3), Construction(M1#4) · Engagement standard · J3(I) Sabotage->Bulldozer(M:r1) [Sabotage], J2(O) Sabotage->Abatteuse(I:r3) [Sabotage] | **-1 a.** / 0 dém. → `32 a.` |

#### Tour 2 — 🎯 TOUR CHARNIÈRE DE DIVERGENCE

- **Paravents tirés (communs aux régimes)** : J1(M): Bulldozer(I:r3.p2) dés=(5,6)->col. 5 ; J2(O): Le Patron (1,4) ; J3(I): Abatteuse(M:r1.p3) dés=(3,5)->col. 3

| Régime | Poses `2.1` | Poses `2.2` Réflexion | Poses `2.2` Définitif (⚡ réajustements) | Résolution `3.1–5.2` (Projets, Ouverture, Actions) | Coupe / Démont. / Reste |
|---|---|---|---|---|---|
| `A` | J1(M): Lisière(G4#1), J2(O): Lisière(G4#1), J3(I): Lisière(G13#5) | J1(M): Lisière(G13#5), J2(O): Lisière(G3#0), J3(I): Lisière(G3#0) | J1(M): Lisière(G13#5), J2(O): Lisière(G3#0), J3(I): Lisière(G3#0) | 3.1: Construction(G3#0), Construction(G4#1), Construction(G13#5) · Le Patron inspecte r2(O) ; Patron->Abatteuse(O:r2) col. 4 ; Patron->Bulldozer(O:r2) col. 1 | **-5 a.** / 1 dém. → `26 a.` |
| `C1-Public` | J1(M): Lisière(G4#1), J2(O): Forêt(O:r2.p3), J3(I): Forêt(I:r3.p3) | J1(M): Lisière(G3#0), J2(O): Forêt(O:r2.p3), J3(I): Lisière(G4#1) | J1(M): Lisière(G3#0), J2(O): Forêt(O:r2.p3), J3(I): Lisière(G4#1) | 3.1: Construction(G4#1) · Le Patron inspecte r2(O) ; Patron->Abatteuse(O:r2) col. 4 ; Patron->Bulldozer(O:r2) col. 1 | **-3 a.** / 0 dém. → `28 a.` |
| `C2` | J1(M): Forêt(O:r2.p3), J2(O): Forêt(O:r2.p3), J3(I): Forêt(I:r3.p3) | J1(M): Lisière(G4#1), J2(O): Forêt(O:r2.p3), J3(I): Forêt(I:r3.p3) | J1(M): Lisière(G4#1), J2(O): Lisière(G4#1), J3(I): Forêt(I:r3.p3) **(⚡ J2(O): Forêt(O:r2.p3) -> Lisière(G4#1))** | 3.1: Construction(G4#1) · Le Patron inspecte r2(O) ; Patron->Abatteuse(O:r2) col. 4 ; Patron->Bulldozer(O:r2) col. 1 | **-3 a.** / 0 dém. → `28 a.` |
| `B` | J1(M): Forêt(O:r2.p3), J2(O): Forêt(O:r2.p3), J3(I): Forêt(I:r3.p3) | J1(M): Lisière(G15#2), J2(O): Forêt(O:r2.p2), J3(I): Forêt(O:r2.p2) | J1(M): Lisière(G15#2), J2(O): Forêt(O:r2.p2), J3(I): Lisière(G15#2) **(⚡ J3(I): Forêt(O:r2.p2) -> Lisière(G15#2))** | 3.1: Construction(G15#2) · Le Patron inspecte r2(O) ; Patron->Abatteuse(O:r2) col. 4 ; Patron->Bulldozer(O:r2) col. 1 | **-4 a.** / 1 dém. → `28 a.` |

#### Tour 3

- **État & Paravents par régime** *(après divergence d'historique aux tours précédents)* :
  - `A` (24a fin tour) — Paravents : J1(M): Bulldozer(O:r2.p4) dés=(6,3)->col. 3 ; J2(O): Abatteuse(O:r2.p3) dés=(1,6)->col. 1 ; J3(I): Sabotage (2,2)
  - `C1-Public` (26a fin tour) — Paravents : J1(M): Bulldozer(O:r2.p4) dés=(6,3)->col. 3 ; J2(O): Abatteuse(O:r2.p3) dés=(1,6)->col. 1 ; J3(I): Sabotage (2,2)
  - `C2` (26a fin tour) — Paravents : J1(M): Bulldozer(O:r2.p3) dés=(6,3)->col. 3 ; J2(O): Abatteuse(O:r2.p3) dés=(1,6)->col. 1 ; J3(I): Sabotage (2,2)
  - `B` (27a fin tour) — Paravents : J1(M): Bulldozer(O:r2.p2) dés=(6,3)->col. 3 ; J2(O): Abatteuse(O:r2.p3) dés=(1,6)->col. 1 ; J3(I): Sabotage (2,2)

| Régime | Poses `2.1` | Poses `2.2` Réflexion | Poses `2.2` Définitif (⚡ réajustements) | Résolution `3.1–5.2` (Projets, Ouverture, Actions) | Coupe / Démont. / Reste |
|---|---|---|---|---|---|
| `A` | J1(M): Lisière(G4#1), J2(O): Lisière(G4#1), J3(I): Campement | J1(M): Campement, J2(O): Forêt(I:r3.p3), J3(I): Forêt(I:r3.p1) | J1(M): Campement, J2(O): Forêt(I:r3.p3), J3(I): Forêt(I:r3.p1) | 3.1: Construction(G4#1), Campement(Sabotage semé au sac) · Engagement standard · J3(I) Sabotage->Bulldozer(M:r1) [Sabotage] | **-3 a.** / 0 dém. → `24 a.` |
| `C1-Public` | J1(M): Forêt(O:r2.p5), J2(O): Forêt(O:r2.p5), J3(I): Lisière(G13#5) | J1(M): Lisière(G13#5), J2(O): Campement, J3(I): Campement | J1(M): Lisière(G13#5), J2(O): Campement, J3(I): Campement | 3.1: Construction(G13#5), Campement(Sabotage semé au sac) · Engagement standard · J3(I) Sabotage->Bulldozer(O:r2) [Sabotage] | **-2 a.** / 0 dém. → `26 a.` |
| `C2` | J1(M): Campement, J2(O): Forêt(O:r2.p5), J3(I): Campement | J1(M): Forêt(O:r2.p5), J2(O): Lisière(G3#0), J3(I): Lisière(G3#0) | J1(M): Forêt(O:r2.p5), J2(O): Lisière(G3#0), J3(I): Lisière(G3#0) | 3.1: Construction(G3#0), Campement(Sabotage semé au sac) · Engagement standard · J3(I) Sabotage->Bulldozer(O:r2) [Sabotage] | **-2 a.** / 0 dém. → `26 a.` |
| `B` | J1(M): Forêt(O:r2.p1), J2(O): Lisière(G15#2), J3(I): Forêt(O:r2.p1) | J1(M): Lisière(G13#5), J2(O): Lisière(G13#5), J3(I): Lisière(G15#2) | J1(M): Lisière(G13#5), J2(O): Lisière(G13#5), J3(I): Lisière(G15#2) | 3.1: Construction(G15#2), Construction(G13#5) · Engagement standard · J3(I) Sabotage->Abatteuse(O:r2) [Sabotage] | **-1 a.** / 0 dém. → `27 a.` |

#### Tour 4

- **État & Paravents par régime** *(après divergence d'historique aux tours précédents)* :
  - `A` (23a fin tour) — Paravents : J1(M): Abatteuse(I:r3.p2) dés=(2,2)->col. 2 ; J2(O): Sabotage (4,6) ; J3(I): Le Patron (1,5)
  - `C1-Public` (24a fin tour) — Paravents : J1(M): Abatteuse(I:r3.p2) dés=(2,2)->col. 2 ; J2(O): Sabotage (4,6) ; J3(I): Le Patron (1,5)
  - `C2` (26a fin tour) — Paravents : J1(M): Abatteuse(I:r3.p2) dés=(2,2)->col. 2 ; J2(O): Sabotage (4,6) ; J3(I): Le Patron (1,5)
  - `B` (26a fin tour) — Paravents : J1(M): Bulldozer(M:r1.p3) dés=(2,2)->col. 2 ; J2(O): Sabotage (4,6) ; J3(I): Le Patron (1,5)

| Régime | Poses `2.1` | Poses `2.2` Réflexion | Poses `2.2` Définitif (⚡ réajustements) | Résolution `3.1–5.2` (Projets, Ouverture, Actions) | Coupe / Démont. / Reste |
|---|---|---|---|---|---|
| `A` | J1(M): Lisière(G13#5), J2(O): Forêt(O:r2.p4), J3(I): Lisière(G13#5) | J1(M): Campement, J2(O): Campement, J3(I): Forêt(O:r2.p4) | J1(M): Campement, J2(O): Campement, J3(I): Forêt(O:r2.p4) | 3.1: Construction(G13#5), Campement(Sabotage semé au sac) · Le Patron inspecte r3(I) ; Patron->Bulldozer(I:r3) col. 1 · J2(O) Sabotage->Bulldozer(I:r3) [Sabotage] | **-1 a.** / 1 dém. → `23 a.` |
| `C1-Public` | J1(M): Forêt(M:r1.p4), J2(O): Campement, J3(I): Forêt(I:r3.p3) | J1(M): Forêt(M:r1.p4), J2(O): Forêt(M:r1.p4), J3(I): Campement | J1(M): Forêt(M:r1.p4), J2(O): Forêt(M:r1.p4), J3(I): Campement | 3.1: Campement(Sabotage semé au sac) · Le Patron inspecte r3(I) ; Patron->Bulldozer(I:r3) col. 1 · J2(O) Sabotage->Bulldozer(M:r1) [Sabotage] | **-2 a.** / 1 dém. → `24 a.` |
| `C2` | J1(M): Campement, J2(O): Campement, J3(I): Forêt(I:r3.p3) | J1(M): Lisière(G13#5), J2(O): Lisière(G13#5), J3(I): Forêt(I:r3.p3) | J1(M): Lisière(G13#5), J2(O): Lisière(G13#5), J3(I): Forêt(I:r3.p3) | 3.1: Construction(G13#5), Campement(Sabotage semé au sac) · Le Patron inspecte r3(I) ; Patron->Bulldozer(I:r3) col. 1 · J2(O) Sabotage->Bulldozer(M:r1) [Sabotage] | **-0 a.** / 0 dém. → `26 a.` |
| `B` | J1(M): Forêt(M:r1.p5), J2(O): Forêt(M:r1.p5), J3(I): Forêt(I:r3.p3) | J1(M): Forêt(O:r2.p3), J2(O): Forêt(O:r2.p3), J3(I): Forêt(I:r3.p3) | J1(M): Forêt(O:r2.p3), J2(O): Forêt(O:r2.p3), J3(I): Forêt(I:r3.p3) | Le Patron inspecte r3(I) ; Patron->Abatteuse(I:r3) col. 5 ; Patron->Bulldozer(I:r3) col. 1 · J2(O) Sabotage->Abatteuse(M:r1) [Sabotage] | **-1 a.** / 0 dém. → `26 a.` |

#### Tour 5

- **État & Paravents par régime** *(après divergence d'historique aux tours précédents)* :
  - `A` (18a fin tour) — Paravents : J1(M): Bulldozer(I:r3.p2) dés=(5,2)->col. 2 ; J2(O): Abatteuse(M:r1.p3) dés=(2,2)->col. 2 ; J3(I): Le Patron (6,6)
  - `C1-Public` (24a fin tour) — Paravents : J1(M): Bulldozer(I:r3.p4) dés=(5,2)->col. 2 ; J2(O): Abatteuse(M:r1.p3) dés=(2,2)->col. 2 ; J3(I): Le Patron (6,6)
  - `C2` (21a fin tour) — Paravents : J1(M): Bulldozer(I:r3.p4) dés=(5,2)->col. 2 ; J2(O): Abatteuse(M:r1.p3) dés=(2,2)->col. 2 ; J3(I): Le Patron (6,6)
  - `B` (24a fin tour) — Paravents : J1(M): Abatteuse(O:r2.p2) dés=(5,2)->col. 2 ; J2(O): Sabotage (2,2) ; J3(I): Le Patron (6,6)

| Régime | Poses `2.1` | Poses `2.2` Réflexion | Poses `2.2` Définitif (⚡ réajustements) | Résolution `3.1–5.2` (Projets, Ouverture, Actions) | Coupe / Démont. / Reste |
|---|---|---|---|---|---|
| `A` | J1(M): Forêt(M:r1.p3), J2(O): Lisière(M3#3), J3(I): Lisière(M3#3) | J1(M): Forêt(O:r2.p4), J2(O): Forêt(O:r2.p4), J3(I): Forêt(M:r1.p3) | J1(M): Forêt(O:r2.p4), J2(O): Forêt(O:r2.p4), J3(I): Forêt(M:r1.p3) | 3.1: Construction(M3#3) · Le Patron inspecte r3(I) ; Patron->Abatteuse(I:r3) col. 6 | **-5 a.** / 1 dém. → `18 a.` |
| `C1-Public` | J1(M): Forêt(I:r3.p5), J2(O): Lisière(M3#3), J3(I): Lisière(M3#3) | J1(M): Forêt(I:r3.p5), J2(O): Forêt(O:r2.p5), J3(I): Forêt(I:r3.p5) | J1(M): Forêt(I:r3.p5), J2(O): Forêt(O:r2.p5), J3(I): Forêt(O:r2.p5) **(⚡ J3(I): Forêt(I:r3.p5) -> Forêt(O:r2.p5))** | 3.1: Construction(M3#3) · Le Patron inspecte r3(I) ; Patron->Abatteuse(I:r3) col. 6 | **-0 a.** / 0 dém. → `24 a.` |
| `C2` | J1(M): Forêt(M:r1.p3), J2(O): Forêt(O:r2.p5), J3(I): Forêt(I:r3.p3) | J1(M): Forêt(I:r3.p5), J2(O): Forêt(I:r3.p5), J3(I): Forêt(I:r3.p3) | J1(M): Forêt(I:r3.p5), J2(O): Forêt(I:r3.p5), J3(I): Forêt(I:r3.p3) | Le Patron inspecte r3(I) ; Patron->Abatteuse(I:r3) col. 6 | **-5 a.** / 1 dém. → `21 a.` |
| `B` | J1(M): Lisière(G3#0), J2(O): Forêt(I:r3.p3), J3(I): Forêt(I:r3.p3) | J1(M): Lisière(G4#1), J2(O): Lisière(G3#0), J3(I): Forêt(I:r3.p3) | J1(M): Lisière(G4#1), J2(O): Lisière(G3#0), J3(I): Lisière(G4#1) **(⚡ J3(I): Forêt(I:r3.p3) -> Lisière(G4#1))** | 3.1: Construction(G3#0), Construction(G4#1) · Le Patron inspecte r3(I) ; Patron->Abatteuse(I:r3) col. 6 ; Patron->Bulldozer(I:r3) col. 6 · J2(O) Sabotage->Bulldozer(I:r3) [Sabotage] | **-2 a.** / 1 dém. → `24 a.` |

#### Tour 6

- **État & Paravents par régime** *(après divergence d'historique aux tours précédents)* :
  - `A` (14a fin tour) — Paravents : J1(M): Bulldozer(O:r2.p4) dés=(3,0)->col. 3 ; J2(O): Bulldozer(M:r1.p2) dés=(6,6)->col. 6 ; J3(I): Le Patron (2,0)
  - `C1-Public` (19a fin tour) — Paravents : J1(M): Bulldozer(O:r2.p3) dés=(3,0)->col. 3 ; J2(O): Bulldozer(M:r1.p2) dés=(6,6)->col. 6 ; J3(I): Le Patron (2,0)
  - `C2` (20a fin tour) — Paravents : J1(M): Bulldozer(O:r2.p2) dés=(3,0)->col. 3 ; J2(O): Bulldozer(M:r1.p2) dés=(6,6)->col. 6 ; J3(I): Le Patron (2,0)
  - `B` (22a fin tour) — Paravents : J1(M): Bulldozer(I:r3.p3) dés=(3,0)->col. 3 ; J2(O): Bulldozer(M:r1.p4) dés=(6,6)->col. 6 ; J3(I): Abatteuse(M:r1.p2) dés=(2,0)->col. 2

| Régime | Poses `2.1` | Poses `2.2` Réflexion | Poses `2.2` Définitif (⚡ réajustements) | Résolution `3.1–5.2` (Projets, Ouverture, Actions) | Coupe / Démont. / Reste |
|---|---|---|---|---|---|
| `A` | J1(M): Forêt(O:r2.p4), J2(O): Lisière(M3#3), J3(I): Lisière(M3#3) | J1(M): Forêt(O:r2.p4), J2(O): Forêt(I:r3.p4), J3(I): Forêt(I:r3.p4) | J1(M): Forêt(O:r2.p4), J2(O): Forêt(I:r3.p4), J3(I): Forêt(I:r3.p4) | 3.1: Construction(M3#3) · Le Patron inspecte r3(I) ; Patron->Abatteuse(I:r3) col. 2 ; Patron->Bulldozer(I:r3) col. 2 | **-6 a.** / 0 dém. → `14 a.` |
| `C1-Public` | J1(M): Forêt(M:r1.p3), J2(O): Forêt(M:r1.p3), J3(I): Forêt(I:r3.p4) | J1(M): Forêt(O:r2.p4), J2(O): Forêt(O:r2.p4), J3(I): Forêt(I:r3.p4) | J1(M): Forêt(O:r2.p4), J2(O): Forêt(O:r2.p4), J3(I): Forêt(I:r3.p4) | Le Patron inspecte r3(I) ; Patron->Abatteuse(I:r3) col. 2 ; Patron->Bulldozer(I:r3) col. 2 | **-7 a.** / 1 dém. → `19 a.` |
| `C2` | J1(M): Forêt(I:r3.p4), J2(O): Lisière(M3#3), J3(I): Lisière(M3#3) | J1(M): Forêt(I:r3.p4), J2(O): Forêt(I:r3.p4), J3(I): Forêt(O:r2.p3) | J1(M): Forêt(I:r3.p4), J2(O): Forêt(I:r3.p4), J3(I): Forêt(O:r2.p3) | 3.1: Construction(M3#3) · Le Patron inspecte r3(I) ; Patron->Abatteuse(I:r3) col. 2 ; Patron->Bulldozer(I:r3) col. 2 | **-3 a.** / 0 dém. → `20 a.` |
| `B` | J1(M): Forêt(M:r1.p3), J2(O): Lisière(M3#3), J3(I): Lisière(M3#3) | J1(M): Forêt(I:r3.p4), J2(O): Forêt(M:r1.p3), J3(I): Forêt(I:r3.p4) | J1(M): Forêt(I:r3.p4), J2(O): Forêt(M:r1.p3), J3(I): Forêt(I:r3.p4) | 3.1: Construction(M3#3) · Engagement standard | **-2 a.** / 0 dém. → `22 a.` |

#### Tour 7

- **État & Paravents par régime** *(après divergence d'historique aux tours précédents)* :
  - `A` (9a fin tour) — Paravents : J1(M): Sabotage (3,0) ; J2(O): Bulldozer(M:r1.p3) dés=(4,4)->col. 4 ; J3(I): Bulldozer(I:r3.p4) dés=(4,0)->col. 4
  - `C1-Public` (15a fin tour) — Paravents : J1(M): Sabotage (3,0) ; J2(O): Bulldozer(M:r1.p3) dés=(4,4)->col. 4 ; J3(I): Bulldozer(I:r3.p5) dés=(4,0)->col. 4
  - `C2` (19a fin tour) — Paravents : J1(M): Sabotage (3,0) ; J2(O): Bulldozer(M:r1.p3) dés=(4,4)->col. 4 ; J3(I): Bulldozer(I:r3.p5) dés=(4,0)->col. 4
  - `B` (22a fin tour) — Paravents : J1(M): Bulldozer(O:r2.p3) dés=(3,0)->col. 3 ; J2(O): Sabotage (4,4) ; J3(I): Abatteuse(M:r1.p3) dés=(4,0)->col. 4

| Régime | Poses `2.1` | Poses `2.2` Réflexion | Poses `2.2` Définitif (⚡ réajustements) | Résolution `3.1–5.2` (Projets, Ouverture, Actions) | Coupe / Démont. / Reste |
|---|---|---|---|---|---|
| `A` | J1(M): Forêt(I:r3.p5), J2(O): Forêt(I:r3.p5), J3(I): Forêt(I:r3.p5) | J1(M): Forêt(I:r3.p3), J2(O): Forêt(I:r3.p4), J3(I): Forêt(I:r3.p3) | J1(M): Forêt(I:r3.p3), J2(O): Forêt(I:r3.p4), J3(I): Forêt(I:r3.p3) | Engagement standard · J1(M) Sabotage->Bulldozer(O:r2) [Sabotage] | **-5 a.** / 0 dém. → `9 a.` |
| `C1-Public` | J1(M): Forêt(M:r1.p3), J2(O): Forêt(M:r1.p3), J3(I): Lisière(M3#3) | J1(M): Lisière(M3#3), J2(O): Forêt(M:r1.p3), J3(I): Forêt(I:r3.p3) | J1(M): Lisière(M3#3), J2(O): Forêt(M:r1.p3), J3(I): Forêt(I:r3.p3) | 3.1: Construction(M3#3) · Engagement standard · J1(M) Sabotage->Bulldozer(I:r3) [Sabotage] | **-4 a.** / 0 dém. → `15 a.` |
| `C2` | J1(M): Forêt(I:r3.p5), J2(O): Forêt(I:r3.p5), J3(I): Forêt(I:r3.p4) | J1(M): Forêt(O:r2.p4), J2(O): Forêt(O:r2.p4), J3(I): Forêt(I:r3.p5) | J1(M): Forêt(O:r2.p4), J2(O): Forêt(O:r2.p4), J3(I): Forêt(I:r3.p5) | Engagement standard · J1(M) Sabotage->Abatteuse(I:r3) [Sabotage] | **-1 a.** / 0 dém. → `19 a.` |
| `B` | J1(M): Forêt(M:r1.p2), J2(O): Forêt(O:r2.p4), J3(I): Forêt(I:r3.p3) | J1(M): Forêt(O:r2.p4), J2(O): Forêt(I:r3.p3), J3(I): Forêt(I:r3.p5) | J1(M): Forêt(O:r2.p4), J2(O): Forêt(I:r3.p3), J3(I): Forêt(I:r3.p5) | Engagement standard · J2(O) Sabotage->Abatteuse(M:r1) [Sabotage] | **-1 a.** / 0 dém. → `22 a.` |

#### Tour 8

- **État & Paravents par régime** *(après divergence d'historique aux tours précédents)* :
  - `A` (9a fin tour) — Paravents : J1(M): Sabotage (6,0) ; J2(O): Sabotage (1,6) ; J3(I): Bulldozer(O:r2.p2) dés=(5,0)->col. 5
  - `C1-Public` (15a fin tour) — Paravents : J1(M): Sabotage (6,0) ; J2(O): Sabotage (1,6) ; J3(I): Bulldozer(O:r2.p4) dés=(5,0)->col. 5
  - `C2` (19a fin tour) — Paravents : J1(M): Sabotage (6,0) ; J2(O): Sabotage (1,6) ; J3(I): Bulldozer(O:r2.p3) dés=(5,0)->col. 5
  - `B` (22a fin tour) — Paravents : J1(M): Sabotage (6,0) ; J2(O): Bulldozer(O:r2.p3) dés=(1,6)->col. 1 ; J3(I): Sabotage (5,0)

| Régime | Poses `2.1` | Poses `2.2` Réflexion | Poses `2.2` Définitif (⚡ réajustements) | Résolution `3.1–5.2` (Projets, Ouverture, Actions) | Coupe / Démont. / Reste |
|---|---|---|---|---|---|
| `A` | J1(M): Forêt(I:r3.p5), J2(O): Forêt(O:r2.p2), J3(I): Forêt(I:r3.p5) | J1(M): Forêt(O:r2.p2), J2(O): Forêt(O:r2.p2), J3(I): Forêt(I:r3.p5) | J1(M): Forêt(O:r2.p2), J2(O): Forêt(O:r2.p2), J3(I): Forêt(I:r3.p5) | Engagement standard · J1(M) Sabotage->Bulldozer(O:r2) [Sabotage], J2(O) Sabotage->Abatteuse(M:r1) [Sabotage] | **-0 a.** / 0 dém. → `9 a.` |
| `C1-Public` | J1(M): Forêt(M:r1.p4), J2(O): Forêt(O:r2.p4), J3(I): Forêt(I:r3.p1) | J1(M): Forêt(M:r1.p4), J2(O): Forêt(O:r2.p4), J3(I): Forêt(M:r1.p4) | J1(M): Forêt(M:r1.p4), J2(O): Forêt(O:r2.p4), J3(I): Forêt(M:r1.p4) | Engagement standard · J1(M) Sabotage->Abatteuse(M:r1) [Sabotage], J2(O) Sabotage->Bulldozer(I:r3) [Sabotage] | **-0 a.** / 0 dém. → `15 a.` |
| `C2` | J1(M): Forêt(M:r1.p4), J2(O): Forêt(O:r2.p5), J3(I): Forêt(I:r3.p1) | J1(M): Forêt(M:r1.p5), J2(O): Forêt(O:r2.p5), J3(I): Forêt(M:r1.p5) | J1(M): Forêt(M:r1.p5), J2(O): Forêt(M:r1.p5), J3(I): Forêt(M:r1.p5) **(⚡ J2(O): Forêt(O:r2.p5) -> Forêt(M:r1.p5))** | Engagement standard · J1(M) Sabotage->Bulldozer(I:r3) [Sabotage], J2(O) Sabotage->Bulldozer(I:r3) [Sabotage] | **-0 a.** / 0 dém. → `19 a.` |
| `B` | J1(M): Forêt(M:r1.p3), J2(O): Forêt(O:r2.p3), J3(I): Forêt(I:r3.p3) | J1(M): Forêt(I:r3.p3), J2(O): Forêt(O:r2.p3), J3(I): Forêt(O:r2.p3) | J1(M): Forêt(I:r3.p3), J2(O): Forêt(O:r2.p3), J3(I): Forêt(O:r2.p3) | Engagement standard · J1(M) Sabotage->Bulldozer(M:r1) [Sabotage], J3(I) Sabotage->Bulldozer(M:r1) [Sabotage] | **-0 a.** / 0 dém. → `22 a.` |

---

## Cas 2 — Limite du silence (friction incompressible)

> B surpasse nettement C2 sur une urgence asymétrique ou multiple qui n'a pas pu circuler par les seuls signaux silencieux.

- **Identifiant du tirage** : `etude_coordination_paravent_v8_0_blanc__twin02_N4-HMOR_r152` | **Cercle** : `N4-HMOR` (4 joueurs : J1:H — J2:M — J3:O — J4:R · dotation initiale `44` arbres) | **Graine** : `seed=20261208, rep=152`

### Bilan final comparé sur ce même tirage

| Régime | Arbres sauvés | Taux de survie | Écart vs `A` | Fin de partie | Tour de clôture |
|---|---:|---:|---:|---|---:|
| **`A`** | `12 / 44` | **27.27 %** | +0.00 pts | Tour 8 atteint | `T8` |
| **`C1-Public`** | `13 / 44` | **29.55 %** | +2.28 pts | Tour 8 atteint | `T8` |
| **`C2`** | `15 / 44` | **34.09 %** | +6.82 pts | Tour 8 atteint | `T8` |
| **`B`** | `31 / 44` | **70.45 %** | +43.18 pts | Tour 8 atteint | `T8` |

### Chronique pas à pas (Tour par Tour sous `A`, `C1-Public`, `C2`, `B`)

#### Tour 1

- **Paravents tirés (communs aux régimes)** : J1(H): Sabotage (4,1) ; J2(M): Bulldozer(H:r1.p2) dés=(2,2)->col. 2 ; J3(O): Bulldozer(R:r4.p2) dés=(2,6)->col. 2 ; J4(R): Bulldozer(M:r2.p2) dés=(3,2)->col. 2

| Régime | Poses `2.1` | Poses `2.2` Réflexion | Poses `2.2` Définitif (⚡ réajustements) | Résolution `3.1–5.2` (Projets, Ouverture, Actions) | Coupe / Démont. / Reste |
|---|---|---|---|---|---|
| `A` | J1(H): Lisière(R3#0), J2(M): Lisière(R3#0), J3(O): Lisière(G6#4), J4(R): Lisière(G6#4) | J1(H): Lisière(G9#6), J2(M): Lisière(R4#7), J3(O): Lisière(R4#7), J4(R): Lisière(G9#6) | J1(H): Lisière(G9#6), J2(M): Lisière(R4#7), J3(O): Lisière(R4#7), J4(R): Lisière(G9#6) | 3.1: Construction(R3#0), Construction(G6#4), Construction(G9#6), Construction(R4#7) · Engagement standard · J1(H) Sabotage->Bulldozer(R:r4) [Sabotage] | **-4 a.** / 0 dém. → `40 a.` |
| `C1-Public` | J1(H): Lisière(R3#0), J2(M): Lisière(R3#0), J3(O): Forêt(O:r3.p4), J4(R): Lisière(R4#7) | J1(H): Forêt(O:r3.p4), J2(M): Forêt(H:r1.p3), J3(O): Lisière(R4#7), J4(R): Forêt(M:r2.p3) | J1(H): Forêt(O:r3.p4), J2(M): Forêt(H:r1.p3), J3(O): Lisière(R4#7), J4(R): Forêt(M:r2.p3) | 3.1: Construction(R3#0), Construction(R4#7) · Engagement standard · J1(H) Sabotage->Bulldozer(R:r4) [Sabotage], J4(R) Croc->Forêt(O:r3.p4) | **-4 a.** / 0 dém. → `40 a.` |
| `C2` | J1(H): Lisière(R3#0), J2(M): Lisière(R3#0), J3(O): Forêt(O:r3.p4), J4(R): Lisière(R4#7) | J1(H): Lisière(R4#7), J2(M): Forêt(O:r3.p4), J3(O): Forêt(O:r3.p5), J4(R): Forêt(M:r2.p3) | J1(H): Lisière(R4#7), J2(M): Forêt(O:r3.p4), J3(O): Forêt(O:r3.p5), J4(R): Forêt(M:r2.p3) | 3.1: Construction(R3#0), Construction(R4#7) · Engagement standard · J1(H) Sabotage->Bulldozer(R:r4) [Sabotage], J4(R) Croc->Forêt(O:r3.p4) | **-4 a.** / 0 dém. → `40 a.` |
| `B` | J1(H): Lisière(R3#0), J2(M): Lisière(R3#0), J3(O): Forêt(O:r3.p4), J4(R): Lisière(R4#7) | J1(H): Lisière(R4#7), J2(M): Forêt(M:r2.p3), J3(O): Forêt(M:r2.p3), J4(R): Lisière(G6#4) | J1(H): Lisière(R4#7), J2(M): Forêt(M:r2.p3), J3(O): Forêt(M:r2.p3), J4(R): Lisière(G6#4) | 3.1: Construction(R3#0), Construction(R4#7) · Engagement standard · J1(H) Sabotage->Bulldozer(R:r4) [Sabotage], J4(R) Croc->Forêt(O:r3.p4) | **-3 a.** / 0 dém. → `41 a.` |

#### Tour 2 — 🎯 TOUR CHARNIÈRE DE DIVERGENCE

- **Paravents tirés (communs aux régimes)** : J1(H): Bulldozer(H:r1.p3) dés=(5,1)->col. 1 ; J2(M): Bulldozer(O:r3.p2) dés=(1,1)->col. 1 ; J3(O): Sabotage (2,5) ; J4(R): Abatteuse(O:r3.p3) dés=(2,1)->col. 1

| Régime | Poses `2.1` | Poses `2.2` Réflexion | Poses `2.2` Définitif (⚡ réajustements) | Résolution `3.1–5.2` (Projets, Ouverture, Actions) | Coupe / Démont. / Reste |
|---|---|---|---|---|---|
| `A` | J1(H): Lisière(G3#2), J2(M): Rêve(col. 5), J3(O): Lisière(G3#2), J4(R): Lisière(G5#5) | J1(H): Lisière(G4#3), J2(M): Lisière(G5#5), J3(O): Lisière(G4#3), J4(R): Lisière(G7#1) | J1(H): Lisière(G4#3), J2(M): Lisière(G5#5), J3(O): Lisière(G4#3), J4(R): Rêve(col. 5) **(⚡ J4(R): Lisière(G7#1) -> Rêve(col. 5))** | 3.1: Construction(G3#2), Construction(G4#3), Construction(G5#5) · Engagement standard · J3(O) Sabotage->Bulldozer(O:r3) [Sabotage] | **-5 a.** / 0 dém. → `35 a.` |
| `C1-Public` | J1(H): Forêt(H:r1.p3), J2(M): Rêve(col. 5), J3(O): Lisière(G6#4), J4(R): Lisière(G6#4) | J1(H): Forêt(H:r1.p3), J2(M): Forêt(O:r3.p2), J3(O): Lisière(G9#6), J4(R): Forêt(O:r3.p3) | J1(H): Forêt(H:r1.p3), J2(M): Forêt(O:r3.p2), J3(O): Lisière(G9#6), J4(R): Lisière(G9#6) **(⚡ J4(R): Forêt(O:r3.p3) -> Lisière(G9#6))** | 3.1: Construction(G6#4), Construction(G9#6) · Engagement standard · J3(O) Sabotage->Bulldozer(O:r3) [Sabotage] | **-4 a.** / 0 dém. → `36 a.` |
| `C2` | J1(H): Forêt(H:r1.p3), J2(M): Rêve(col. 5), J3(O): Lisière(G6#4), J4(R): Lisière(G6#4) | J1(H): Forêt(H:r1.p3), J2(M): Forêt(O:r3.p2), J3(O): Lisière(G9#6), J4(R): Lisière(G9#6) | J1(H): Forêt(H:r1.p3), J2(M): Forêt(O:r3.p2), J3(O): Lisière(G9#6), J4(R): Lisière(G9#6) | 3.1: Construction(G6#4), Construction(G9#6) · Engagement standard · J3(O) Sabotage->Bulldozer(O:r3) [Sabotage] | **-4 a.** / 0 dém. → `36 a.` |
| `B` | J1(H): Forêt(O:r3.p2), J2(M): Forêt(O:r3.p2), J3(O): Forêt(O:r3.p3), J4(R): Forêt(O:r3.p3) | J1(H): Forêt(H:r1.p3), J2(M): Lisière(G6#4), J3(O): Forêt(H:r1.p3), J4(R): Lisière(G6#4) | J1(H): Forêt(H:r1.p3), J2(M): Lisière(G6#4), J3(O): Forêt(H:r1.p3), J4(R): Lisière(G6#4) | 3.1: Construction(G6#4) · Engagement standard · J3(O) Sabotage->Abatteuse(M:r2) [Sabotage] | **-1 a.** / 0 dém. → `40 a.` |

#### Tour 3

- **État & Paravents par régime** *(après divergence d'historique aux tours précédents)* :
  - `A` (33a fin tour) — Paravents : J1(H): Abatteuse(R:r4.p3) dés=(5,5)->col. 5 ; J2(M): Abatteuse(M:r2.p3) dés=(1,4)->col. 1 ; J3(O): Abatteuse(H:r1.p2) dés=(4,6)->col. 4 ; J4(R): Le Patron (3,5)
  - `C1-Public` (35a fin tour) — Paravents : J1(H): Abatteuse(R:r4.p3) dés=(5,5)->col. 5 ; J2(M): Abatteuse(M:r2.p3) dés=(1,4)->col. 1 ; J3(O): Abatteuse(H:r1.p3) dés=(4,6)->col. 4 ; J4(R): Le Patron (3,5)
  - `C2` (34a fin tour) — Paravents : J1(H): Abatteuse(R:r4.p3) dés=(5,5)->col. 5 ; J2(M): Abatteuse(M:r2.p3) dés=(1,4)->col. 1 ; J3(O): Abatteuse(H:r1.p3) dés=(4,6)->col. 4 ; J4(R): Le Patron (3,5)
  - `B` (39a fin tour) — Paravents : J1(H): Abatteuse(R:r4.p3) dés=(5,5)->col. 5 ; J2(M): Abatteuse(M:r2.p2) dés=(1,4)->col. 1 ; J3(O): Abatteuse(H:r1.p3) dés=(4,6)->col. 4 ; J4(R): Le Patron (3,5)

| Régime | Poses `2.1` | Poses `2.2` Réflexion | Poses `2.2` Définitif (⚡ réajustements) | Résolution `3.1–5.2` (Projets, Ouverture, Actions) | Coupe / Démont. / Reste |
|---|---|---|---|---|---|
| `A` | J1(H): Forêt(H:r1.p5), J2(M): Forêt(H:r1.p5), J3(O): Rêve(col. 4), J4(R): Forêt(H:r1.p5) | J1(H): Rêve(col. 6), J2(M): Forêt(O:r3.p5), J3(O): Forêt(O:r3.p5), J4(R): Forêt(O:r3.p5) | J1(H): Rêve(col. 6), J2(M): Forêt(O:r3.p5), J3(O): Forêt(O:r3.p5), J4(R): Forêt(O:r3.p5) | Engagement standard · J4(R) Croc->Forêt(O:r3.p5) | **-2 a.** / 1 dém. → `33 a.` |
| `C1-Public` | J1(H): Forêt(R:r4.p4), J2(M): Forêt(M:r2.p3), J3(O): Rêve(col. 6), J4(R): Forêt(R:r4.p4) | J1(H): Forêt(O:r3.p5), J2(M): Forêt(M:r2.p3), J3(O): Forêt(O:r3.p5), J4(R): Forêt(R:r4.p4) | J1(H): Forêt(O:r3.p5), J2(M): Forêt(M:r2.p3), J3(O): Forêt(O:r3.p5), J4(R): Forêt(R:r4.p4) | Engagement standard · J4(R) Croc->Forêt(O:r3.p5) | **-1 a.** / 1 dém. → `35 a.` |
| `C2` | J1(H): Forêt(R:r4.p4), J2(M): Rêve(col. 4), J3(O): Rêve(col. 6), J4(R): Forêt(R:r4.p2) | J1(H): Forêt(R:r4.p4), J2(M): Forêt(H:r1.p5), J3(O): Forêt(H:r1.p5), J4(R): Forêt(R:r4.p2) | J1(H): Forêt(R:r4.p4), J2(M): Forêt(H:r1.p5), J3(O): Forêt(H:r1.p5), J4(R): Forêt(R:r4.p4) **(⚡ J4(R): Forêt(R:r4.p2) -> Forêt(R:r4.p4))** | Engagement standard · J4(R) Croc->Forêt(H:r1.p5) | **-2 a.** / 1 dém. → `34 a.` |
| `B` | J1(H): Forêt(M:r2.p2), J2(M): Forêt(M:r2.p2), J3(O): Rêve(col. 5), J4(R): Forêt(R:r4.p4) | J1(H): Rêve(col. 6), J2(M): Forêt(R:r4.p2), J3(O): Forêt(R:r4.p2), J4(R): Forêt(R:r4.p2) | J1(H): Rêve(col. 5), J2(M): Forêt(R:r4.p2), J3(O): Forêt(R:r4.p2), J4(R): Forêt(R:r4.p2) **(⚡ J1(H): Rêve(col. 6) -> Rêve(col. 5))** | Engagement standard · J4(R) Croc->Forêt(R:r4.p4) | **-1 a.** / 0 dém. → `39 a.` |

#### Tour 4

- **État & Paravents par régime** *(après divergence d'historique aux tours précédents)* :
  - `A` (24a fin tour) — Paravents : J1(H): Abatteuse(H:r1.p2) dés=(4,4)->col. 4 ; J2(M): Le Patron (5,2) ; J3(O): Sabotage (6,3) ; J4(R): Abatteuse(O:r3.p4) dés=(2,1)->col. 1
  - `C1-Public` (31a fin tour) — Paravents : J1(H): Abatteuse(H:r1.p3) dés=(4,4)->col. 4 ; J2(M): Le Patron (5,2) ; J3(O): Sabotage (6,3) ; J4(R): Abatteuse(O:r3.p4) dés=(2,1)->col. 1
  - `C2` (29a fin tour) — Paravents : J1(H): Abatteuse(H:r1.p3) dés=(4,4)->col. 4 ; J2(M): Le Patron (5,2) ; J3(O): Sabotage (6,3) ; J4(R): Abatteuse(O:r3.p3) dés=(2,1)->col. 1
  - `B` (37a fin tour) — Paravents : J1(H): Abatteuse(R:r4.p3) dés=(4,4)->col. 4 ; J2(M): Le Patron (5,2) ; J3(O): Sabotage (6,3) ; J4(R): Abatteuse(O:r3.p4) dés=(2,1)->col. 1

| Régime | Poses `2.1` | Poses `2.2` Réflexion | Poses `2.2` Définitif (⚡ réajustements) | Résolution `3.1–5.2` (Projets, Ouverture, Actions) | Coupe / Démont. / Reste |
|---|---|---|---|---|---|
| `A` | J1(H): Lisière(G7#1), J2(M): Rêve(col. 5), J3(O): Lisière(G5#5), J4(R): Rêve(col. 3) | J1(H): Forêt(M:r2.p5), J2(M): Lisière(G7#1), J3(O): Forêt(M:r2.p5), J4(R): Lisière(G5#5) | J1(H): Forêt(M:r2.p5), J2(M): Lisière(G7#1), J3(O): Forêt(M:r2.p5), J4(R): Lisière(G5#5) | 3.1: Construction(G7#1), Construction(G5#5) · Le Patron inspecte r2(M) ; Patron->Abatteuse(M:r2) col. 5 ; Patron->Bulldozer(M:r2) col. 2 · J3(O) Sabotage->Abatteuse(M:r2) [Sabotage] | **-9 a.** / 1 dém. → `24 a.` |
| `C1-Public` | J1(H): Forêt(M:r2.p5), J2(M): Forêt(M:r2.p5), J3(O): Lisière(G6#4), J4(R): Rêve(col. 4) | J1(H): Lisière(G3#2), J2(M): Forêt(M:r2.p5), J3(O): Lisière(G3#2), J4(R): Lisière(G6#4) | J1(H): Lisière(G3#2), J2(M): Forêt(M:r2.p5), J3(O): Lisière(G3#2), J4(R): Lisière(G6#4) | 3.1: Construction(G3#2), Construction(G6#4) · Le Patron inspecte r2(M) ; Patron->Abatteuse(M:r2) col. 5 ; Patron->Bulldozer(M:r2) col. 2 · J3(O) Sabotage->Abatteuse(O:r3) [Sabotage] | **-4 a.** / 1 dém. → `31 a.` |
| `C2` | J1(H): Lisière(G6#4), J2(M): Forêt(M:r2.p5), J3(O): Lisière(G6#4), J4(R): Lisière(G9#6) | J1(H): Lisière(G9#6), J2(M): Forêt(M:r2.p5), J3(O): Forêt(M:r2.p5), J4(R): Lisière(G3#2) | J1(H): Lisière(G9#6), J2(M): Forêt(M:r2.p5), J3(O): Rêve(col. 5), J4(R): Rêve(col. 3) **(⚡ J3(O): Forêt(M:r2.p5) -> Rêve(col. 5); J4(R): Lisière(G3#2) -> Rêve(col. 3))** | 3.1: Construction(G6#4), Construction(G9#6) · Le Patron inspecte r2(M) ; Patron->Abatteuse(M:r2) col. 5 ; Patron->Bulldozer(M:r2) col. 2 · J3(O) Sabotage->Abatteuse(M:r2) [Sabotage] | **-5 a.** / 0 dém. → `29 a.` |
| `B` | J1(H): Lisière(G3#2), J2(M): Forêt(M:r2.p3), J3(O): Forêt(M:r2.p3), J4(R): Rêve(col. 4) | J1(H): Forêt(O:r3.p4), J2(M): Forêt(O:r3.p4), J3(O): Lisière(G3#2), J4(R): Forêt(O:r3.p4) | J1(H): Rêve(col. 4), J2(M): Forêt(O:r3.p4), J3(O): Lisière(G3#2), J4(R): Rêve(col. 6) **(⚡ J1(H): Forêt(O:r3.p4) -> Rêve(col. 4); J4(R): Forêt(O:r3.p4) -> Rêve(col. 6))** | 3.1: Construction(G3#2) · Le Patron inspecte r2(M) ; Patron->Abatteuse(M:r2) col. 5 ; Patron->Bulldozer(M:r2) col. 2 · J3(O) Sabotage->Abatteuse(O:r3) [Sabotage] | **-2 a.** / 0 dém. → `37 a.` |

#### Tour 5

- **État & Paravents par régime** *(après divergence d'historique aux tours précédents)* :
  - `A` (24a fin tour) — Paravents : J1(H): Abatteuse(H:r1.p2) dés=(5,4)->col. 4 ; J2(M): Bulldozer(M:r2.p4) dés=(6,4)->col. 4 ; J3(O): Abatteuse(M:r2.p3) dés=(2,6)->col. 2 ; J4(R): Bulldozer(O:r3.p2) dés=(5,4)->col. 4
  - `C1-Public` (26a fin tour) — Paravents : J1(H): Le Patron (5,4) ; J2(M): Bulldozer(M:r2.p4) dés=(6,4)->col. 4 ; J3(O): Abatteuse(M:r2.p5) dés=(2,6)->col. 2 ; J4(R): Bulldozer(O:r3.p2) dés=(5,4)->col. 4
  - `C2` (28a fin tour) — Paravents : J1(H): Abatteuse(H:r1.p3) dés=(5,4)->col. 4 ; J2(M): Bulldozer(M:r2.p4) dés=(6,4)->col. 4 ; J3(O): Abatteuse(M:r2.p3) dés=(2,6)->col. 2 ; J4(R): Bulldozer(O:r3.p2) dés=(5,4)->col. 4
  - `B` (33a fin tour) — Paravents : J1(H): Abatteuse(O:r3.p4) dés=(5,4)->col. 4 ; J2(M): Bulldozer(M:r2.p2) dés=(6,4)->col. 4 ; J3(O): Abatteuse(M:r2.p2) dés=(2,6)->col. 2 ; J4(R): Bulldozer(O:r3.p3) dés=(5,4)->col. 4

| Régime | Poses `2.1` | Poses `2.2` Réflexion | Poses `2.2` Définitif (⚡ réajustements) | Résolution `3.1–5.2` (Projets, Ouverture, Actions) | Coupe / Démont. / Reste |
|---|---|---|---|---|---|
| `A` | J1(H): Lisière(G7#1), J2(M): Lisière(G7#1), J3(O): Rêve(col. 2), J4(R): Rêve(col. 4) | J1(H): Forêt(R:r4.p5), J2(M): Forêt(R:r4.p5), J3(O): Forêt(O:r3.p4), J4(R): Forêt(O:r3.p4) | J1(H): Forêt(R:r4.p5), J2(M): Rêve(col. 4), J3(O): Forêt(O:r3.p4), J4(R): Forêt(O:r3.p4) **(⚡ J2(M): Forêt(R:r4.p5) -> Rêve(col. 4))** | 3.1: Construction(G7#1) · Engagement standard | **-3 a.** / 0 dém. → `24 a.` |
| `C1-Public` | J1(H): Forêt(H:r1.p4), J2(M): Lisière(G3#2), J3(O): Lisière(G3#2), J4(R): Rêve(col. 3) | J1(H): Forêt(H:r1.p4), J2(M): Forêt(H:r1.p5), J3(O): Forêt(H:r1.p5), J4(R): Forêt(H:r1.p5) | J1(H): Forêt(H:r1.p4), J2(M): Forêt(H:r1.p5), J3(O): Forêt(H:r1.p5), J4(R): Forêt(H:r1.p5) | 3.1: Construction(G3#2) · Engagement standard · J4(R) Croc->Forêt(H:r1.p5) | **-8 a.** / 1 dém. → `26 a.` |
| `C2` | J1(H): Lisière(G3#2), J2(M): Rêve(col. 2), J3(O): Lisière(G3#2), J4(R): Rêve(col. 4) | J1(H): Lisière(G7#1), J2(M): Lisière(G4#3), J3(O): Lisière(G7#1), J4(R): Lisière(G4#3) | J1(H): Lisière(G7#1), J2(M): Lisière(G4#3), J3(O): Lisière(G7#1), J4(R): Lisière(G4#3) | 3.1: Construction(G7#1), Construction(G3#2), Construction(G4#3) · Engagement standard | **-4 a.** / 0 dém. → `28 a.` |
| `B` | J1(H): Forêt(H:r1.p5), J2(M): Forêt(M:r2.p2), J3(O): Forêt(M:r2.p2), J4(R): Forêt(M:r2.p2) | J1(H): Forêt(O:r3.p3), J2(M): Forêt(O:r3.p3), J3(O): Forêt(O:r3.p3), J4(R): Forêt(H:r1.p5) | J1(H): Rêve(col. 3), J2(M): Forêt(O:r3.p3), J3(O): Forêt(O:r3.p3), J4(R): Forêt(H:r1.p5) **(⚡ J1(H): Forêt(O:r3.p3) -> Rêve(col. 3))** | Engagement standard | **-6 a.** / 0 dém. → `33 a.` |

#### Tour 6

- **État & Paravents par régime** *(après divergence d'historique aux tours précédents)* :
  - `A` (21a fin tour) — Paravents : J1(H): Bulldozer(R:r4.p5) dés=(2,0)->col. 2 ; J2(M): Bulldozer(H:r1.p4) dés=(2,0)->col. 2 ; J3(O): Le Patron (1,4) ; J4(R): Abatteuse(R:r4.p3) dés=(5,0)->col. 5
  - `C1-Public` (20a fin tour) — Paravents : J1(H): Le Patron (2,0) ; J2(M): Bulldozer(H:r1.p4) dés=(2,0)->col. 2 ; J3(O): Abatteuse(H:r1.p4) dés=(1,4)->col. 1 ; J4(R): Abatteuse(R:r4.p3) dés=(5,0)->col. 5
  - `C2` (24a fin tour) — Paravents : J1(H): Bulldozer(R:r4.p5) dés=(2,0)->col. 2 ; J2(M): Bulldozer(H:r1.p4) dés=(2,0)->col. 2 ; J3(O): Le Patron (1,4) ; J4(R): Abatteuse(R:r4.p3) dés=(5,0)->col. 5
  - `B` (32a fin tour) — Paravents : J1(H): Abatteuse(M:r2.p2) dés=(2,0)->col. 2 ; J2(M): Bulldozer(H:r1.p4) dés=(2,0)->col. 2 ; J3(O): Abatteuse(R:r4.p3) dés=(1,4)->col. 1 ; J4(R): Le Patron (5,0)

| Régime | Poses `2.1` | Poses `2.2` Réflexion | Poses `2.2` Définitif (⚡ réajustements) | Résolution `3.1–5.2` (Projets, Ouverture, Actions) | Coupe / Démont. / Reste |
|---|---|---|---|---|---|
| `A` | J1(H): Forêt(R:r4.p5), J2(M): Rêve(col. 4), J3(O): Rêve(col. 1), J4(R): Forêt(R:r4.p5) | J1(H): Forêt(M:r2.p4), J2(M): Forêt(M:r2.p4), J3(O): Forêt(R:r4.p5), J4(R): Forêt(M:r2.p4) | J1(H): Forêt(M:r2.p4), J2(M): Forêt(M:r2.p4), J3(O): Forêt(R:r4.p5), J4(R): Forêt(M:r2.p4) | Engagement standard | **-3 a.** / 0 dém. → `21 a.` |
| `C1-Public` | J1(H): Rêve(col. 2), J2(M): Rêve(col. 2), J3(O): Forêt(O:r3.p5), J4(R): Forêt(R:r4.p5) | J1(H): Lisière(R3#0), J2(M): Lisière(R3#0), J3(O): Forêt(O:r3.p5), J4(R): Forêt(R:r4.p5) | J1(H): Lisière(R3#0), J2(M): Lisière(R3#0), J3(O): Forêt(O:r3.p5), J4(R): Forêt(R:r4.p5) | 3.1: Construction(R3#0) · Engagement standard | **-6 a.** / 0 dém. → `20 a.` |
| `C2` | J1(H): Rêve(col. 1), J2(M): Rêve(col. 4), J3(O): Forêt(O:r3.p2), J4(R): Forêt(R:r4.p5) | J1(H): Forêt(O:r3.p5), J2(M): Forêt(O:r3.p5), J3(O): Forêt(R:r4.p5), J4(R): Forêt(R:r4.p5) | J1(H): Forêt(O:r3.p5), J2(M): Forêt(O:r3.p5), J3(O): Forêt(R:r4.p5), J4(R): Forêt(R:r4.p5) | Engagement standard · J4(R) Croc->Forêt(O:r3.p5) | **-4 a.** / 0 dém. → `24 a.` |
| `B` | J1(H): Rêve(col. 2), J2(M): Lisière(G4#3), J3(O): Rêve(col. 5), J4(R): Rêve(col. 2) | J1(H): Forêt(O:r3.p5), J2(M): Lisière(G9#6), J3(O): Forêt(O:r3.p5), J4(R): Lisière(G4#3) | J1(H): Rêve(col. 5), J2(M): Lisière(G9#6), J3(O): Lisière(G9#6), J4(R): Lisière(G4#3) **(⚡ J1(H): Forêt(O:r3.p5) -> Rêve(col. 5); J3(O): Forêt(O:r3.p5) -> Lisière(G9#6))** | 3.1: Construction(G4#3), Construction(G9#6) · Engagement standard | **-1 a.** / 1 dém. → `32 a.` |

#### Tour 7

- **État & Paravents par régime** *(après divergence d'historique aux tours précédents)* :
  - `A` (15a fin tour) — Paravents : J1(H): Abatteuse(R:r4.p5) dés=(6,0)->col. 6 ; J2(M): Le Patron (1,0) ; J3(O): Abatteuse(H:r1.p2) dés=(1,5)->col. 1 ; J4(R): Bulldozer(R:r4.p5) dés=(6,0)->col. 6
  - `C1-Public` (16a fin tour) — Paravents : J1(H): Abatteuse(R:r4.p3) dés=(6,0)->col. 6 ; J2(M): Bulldozer(H:r1.p4) dés=(1,0)->col. 1 ; J3(O): Le Patron (1,5) ; J4(R): Abatteuse(H:r1.p4) dés=(6,0)->col. 6
  - `C2` (19a fin tour) — Paravents : J1(H): Abatteuse(R:r4.p5) dés=(6,0)->col. 6 ; J2(M): Abatteuse(H:r1.p3) dés=(1,0)->col. 1 ; J3(O): Le Patron (1,5) ; J4(R): Bulldozer(R:r4.p5) dés=(6,0)->col. 6
  - `B` (30a fin tour) — Paravents : J1(H): Abatteuse(R:r4.p3) dés=(6,0)->col. 6 ; J2(M): Bulldozer(R:r4.p3) dés=(1,0)->col. 1 ; J3(O): Le Patron (1,5) ; J4(R): Abatteuse(M:r2.p2) dés=(6,0)->col. 6

| Régime | Poses `2.1` | Poses `2.2` Réflexion | Poses `2.2` Définitif (⚡ réajustements) | Résolution `3.1–5.2` (Projets, Ouverture, Actions) | Coupe / Démont. / Reste |
|---|---|---|---|---|---|
| `A` | J1(H): Forêt(H:r1.p4), J2(M): Campement, J3(O): Rêve(col. 3), J4(R): Campement | J1(H): Forêt(H:r1.p4), J2(M): Forêt(O:r3.p5), J3(O): Forêt(O:r3.p5), J4(R): Forêt(H:r1.p4) | J1(H): Forêt(H:r1.p4), J2(M): Forêt(O:r3.p5), J3(O): Forêt(O:r3.p5), J4(R): Forêt(H:r1.p4) | 3.1: Campement(Sabotage semé au sac) · Engagement standard | **-6 a.** / 1 dém. → `15 a.` |
| `C1-Public` | J1(H): Forêt(O:r3.p4), J2(M): Rêve(col. 6), J3(O): Forêt(O:r3.p4), J4(R): Forêt(O:r3.p4) | J1(H): Forêt(H:r1.p5), J2(M): Forêt(H:r1.p5), J3(O): Forêt(O:r3.p3), J4(R): Forêt(H:r1.p5) | J1(H): Forêt(H:r1.p5), J2(M): Forêt(H:r1.p5), J3(O): Forêt(O:r3.p3), J4(R): Forêt(H:r1.p5) | Engagement standard · J4(R) Croc->Forêt(H:r1.p5) | **-8 a.** / 0 dém. → `16 a.` |
| `C2` | J1(H): Forêt(H:r1.p4), J2(M): Forêt(O:r3.p2), J3(O): Forêt(O:r3.p2), J4(R): Rêve(col. 3) | J1(H): Forêt(H:r1.p4), J2(M): Forêt(H:r1.p4), J3(O): Forêt(O:r3.p4), J4(R): Forêt(H:r1.p4) | J1(H): Forêt(O:r3.p2), J2(M): Forêt(H:r1.p4), J3(O): Forêt(O:r3.p4), J4(R): Forêt(H:r1.p4) **(⚡ J1(H): Forêt(H:r1.p4) -> Forêt(O:r3.p2))** | Engagement standard · J4(R) Croc->Forêt(O:r3.p4) | **-7 a.** / 0 dém. → `19 a.` |
| `B` | J1(H): Forêt(O:r3.p2), J2(M): Forêt(M:r2.p2), J3(O): Forêt(O:r3.p2), J4(R): Forêt(R:r4.p3) | J1(H): Lisière(G9#6), J2(M): Forêt(R:r4.p3), J3(O): Forêt(M:r2.p2), J4(R): Forêt(M:r2.p2) | J1(H): Lisière(G9#6), J2(M): Forêt(R:r4.p3), J3(O): Rêve(col. 4), J4(R): Forêt(M:r2.p2) **(⚡ J3(O): Forêt(M:r2.p2) -> Rêve(col. 4))** | Engagement standard | **-4 a.** / 0 dém. → `30 a.` |

#### Tour 8

- **État & Paravents par régime** *(après divergence d'historique aux tours précédents)* :
  - `A` (12a fin tour) — Paravents : J1(H): Bulldozer(H:r1.p4) dés=(4,0)->col. 4 ; J2(M): Abatteuse(M:r2.p3) dés=(3,0)->col. 3 ; J3(O): Abatteuse(O:r3.p5) dés=(6,1)->col. 1 ; J4(R): Bulldozer(O:r3.p2) dés=(3,0)->col. 3
  - `C1-Public` (12a fin tour) — Paravents : J1(H): Bulldozer(O:r3.p4) dés=(4,0)->col. 4 ; J2(M): Bulldozer(H:r1.p3) dés=(3,0)->col. 3 ; J3(O): Abatteuse(O:r3.p4) dés=(6,1)->col. 1 ; J4(R): Abatteuse(M:r2.p5) dés=(3,0)->col. 3
  - `C2` (15a fin tour) — Paravents : J1(H): Bulldozer(M:r2.p4) dés=(4,0)->col. 4 ; J2(M): Abatteuse(H:r1.p4) dés=(3,0)->col. 3 ; J3(O): Bulldozer(H:r1.p4) dés=(6,1)->col. 1 ; J4(R): Bulldozer(O:r3.p2) dés=(3,0)->col. 3
  - `B` (30a fin tour) — Paravents : J1(H): Bulldozer(O:r3.p4) dés=(4,0)->col. 4 ; J2(M): Bulldozer(R:r4.p3) dés=(3,0)->col. 3 ; J3(O): Bulldozer(H:r1.p4) dés=(6,1)->col. 1 ; J4(R): Abatteuse(O:r3.p5) dés=(3,0)->col. 3

| Régime | Poses `2.1` | Poses `2.2` Réflexion | Poses `2.2` Définitif (⚡ réajustements) | Résolution `3.1–5.2` (Projets, Ouverture, Actions) | Coupe / Démont. / Reste |
|---|---|---|---|---|---|
| `A` | J1(H): Forêt(O:r3.p2), J2(M): Forêt(M:r2.p4), J3(O): Rêve(col. 2), J4(R): Forêt(O:r3.p2) | J1(H): Forêt(O:r3.p2), J2(M): Forêt(M:r2.p4), J3(O): Forêt(M:r2.p4), J4(R): Forêt(O:r3.p3) | J1(H): Forêt(O:r3.p2), J2(M): Forêt(M:r2.p4), J3(O): Forêt(M:r2.p4), J4(R): Rêve(col. 2) **(⚡ J4(R): Forêt(O:r3.p3) -> Rêve(col. 2))** | Engagement standard | **-8 a.** / 0 dém. → `12 a.` |
| `C1-Public` | J1(H): Forêt(M:r2.p5), J2(M): Forêt(M:r2.p5), J3(O): Rêve(col. 6), J4(R): Forêt(M:r2.p5) | J1(H): Forêt(M:r2.p3), J2(M): Forêt(M:r2.p3), J3(O): Forêt(M:r2.p3), J4(R): Forêt(H:r1.p3) | J1(H): Forêt(M:r2.p3), J2(M): Forêt(M:r2.p3), J3(O): Forêt(M:r2.p3), J4(R): Forêt(H:r1.p3) | Engagement standard | **-4 a.** / 0 dém. → `12 a.` |
| `C2` | J1(H): Forêt(O:r3.p2), J2(M): Forêt(M:r2.p3), J3(O): Rêve(col. 2), J4(R): Forêt(O:r3.p2) | J1(H): Forêt(O:r3.p2), J2(M): Forêt(M:r2.p3), J3(O): Forêt(O:r3.p2), J4(R): Forêt(M:r2.p3) | J1(H): Forêt(O:r3.p2), J2(M): Forêt(M:r2.p3), J3(O): Forêt(O:r3.p2), J4(R): Forêt(M:r2.p3) | Engagement standard | **-7 a.** / 0 dém. → `15 a.` |
| `B` | J1(H): Rêve(col. 3), J2(M): Forêt(M:r2.p1), J3(O): Rêve(col. 3), J4(R): Forêt(R:r4.p3) | J1(H): Forêt(M:r2.p1), J2(M): Forêt(M:r2.p3), J3(O): Forêt(M:r2.p3), J4(R): Forêt(R:r4.p5) | J1(H): Forêt(M:r2.p1), J2(M): Forêt(M:r2.p3), J3(O): Forêt(M:r2.p3), J4(R): Forêt(R:r4.p5) | Engagement standard | **-4 a.** / 0 dém. → `30 a.` |

---

## Cas 3 — Autosuffisance individuelle

> L'emprise des paravents (B - A) est forte, mais C1-Public fait déjà aussi bien que C2 et B : chaque joueur absorbe seul son propre paravent.

- **Identifiant du tirage** : `etude_coordination_paravent_v8_0_blanc__twin03_N5-HIOMR_r432` | **Cercle** : `N5-HIOMR` (5 joueurs : J1:H — J2:I — J3:O — J4:M — J5:R · dotation initiale `55` arbres) | **Graine** : `seed=20261208, rep=432`

### Bilan final comparé sur ce même tirage

| Régime | Arbres sauvés | Taux de survie | Écart vs `A` | Fin de partie | Tour de clôture |
|---|---:|---:|---:|---|---:|
| **`A`** | `38 / 55` | **69.09 %** | +0.00 pts | SOMMEIL_AND_EVEIL | `T7` |
| **`C1-Public`** | `41 / 55` | **74.55 %** | +5.46 pts | Sommeil du Patron (Rêves inhalés au rang 1) | `T7` |
| **`C2`** | `40 / 55` | **72.73 %** | +3.64 pts | Sommeil du Patron (Rêves inhalés au rang 1) | `T6` |
| **`B`** | `38 / 55` | **69.09 %** | +0.00 pts | Sommeil du Patron (Rêves inhalés au rang 1) | `T7` |

### Chronique pas à pas (Tour par Tour sous `A`, `C1-Public`, `C2`, `B`)

#### Tour 1

- **Paravents tirés (communs aux régimes)** : J1(H): Bulldozer(M:r4.p2) dés=(6,1)->col. 1 ; J2(I): Bulldozer(R:r5.p2) dés=(6,6)->col. 6 ; J3(O): Abatteuse(R:r5.p3) dés=(5,2)->col. 2 ; J4(M): Sabotage (3,4) ; J5(R): Abatteuse(O:r3.p3) dés=(6,1)->col. 1

| Régime | Poses `2.1` | Poses `2.2` Réflexion | Poses `2.2` Définitif (⚡ réajustements) | Résolution `3.1–5.2` (Projets, Ouverture, Actions) | Coupe / Démont. / Reste |
|---|---|---|---|---|---|
| `A` | J1(H): Lisière(M3#2), J2(I): Lisière(M4#1), J3(O): Lisière(M3#2), J4(M): Lisière(G1#6), J5(R): Lisière(G1#6) | J1(H): Lisière(R6#0), J2(I): Lisière(R4#9), J3(O): Lisière(M4#1), J4(M): Lisière(R4#9), J5(R): Lisière(R6#0) | J1(H): Lisière(R6#0), J2(I): Lisière(R4#9), J3(O): Lisière(M4#1), J4(M): Lisière(R4#9), J5(R): Lisière(R6#0) | 3.1: Construction(R6#0), Construction(M4#1), Construction(M3#2), Construction(G1#6), Construction(R4#9) · Engagement standard · J4(M) Sabotage->Bulldozer(M:r4) [Sabotage] | **-6 a.** / 0 dém. → `49 a.` |
| `C1-Public` | J1(H): Lisière(M3#2), J2(I): Lisière(M4#1), J3(O): Lisière(M3#2), J4(M): Lisière(G1#6), J5(R): Lisière(G1#6) | J1(H): Lisière(R6#0), J2(I): Lisière(R4#9), J3(O): Lisière(M4#1), J4(M): Lisière(R4#9), J5(R): Lisière(R6#0) | J1(H): Lisière(R6#0), J2(I): Lisière(R4#9), J3(O): Lisière(M4#1), J4(M): Lisière(R4#9), J5(R): Lisière(R6#0) | 3.1: Construction(R6#0), Construction(M4#1), Construction(M3#2), Construction(G1#6), Construction(R4#9) · Engagement standard · J4(M) Sabotage->Bulldozer(M:r4) [Sabotage] | **-6 a.** / 0 dém. → `49 a.` |
| `C2` | J1(H): Lisière(G1#6), J2(I): Lisière(M4#1), J3(O): Lisière(M3#2), J4(M): Lisière(G1#6), J5(R): Lisière(R4#9) | J1(H): Lisière(M3#2), J2(I): Lisière(R4#9), J3(O): Lisière(R6#0), J4(M): Lisière(M4#1), J5(R): Lisière(R6#0) | J1(H): Lisière(M3#2), J2(I): Lisière(R4#9), J3(O): Lisière(R6#0), J4(M): Lisière(M4#1), J5(R): Lisière(R6#0) | 3.1: Construction(R6#0), Construction(M4#1), Construction(M3#2), Construction(G1#6), Construction(R4#9) · Engagement standard · J4(M) Sabotage->Bulldozer(M:r4) [Sabotage] | **-6 a.** / 0 dém. → `49 a.` |
| `B` | J1(H): Lisière(M4#1), J2(I): Lisière(M4#1), J3(O): Lisière(M3#2), J4(M): Lisière(G1#6), J5(R): Lisière(G1#6) | J1(H): Lisière(R6#0), J2(I): Lisière(R6#0), J3(O): Lisière(R4#9), J4(M): Lisière(M3#2), J5(R): Lisière(R4#9) | J1(H): Lisière(R6#0), J2(I): Lisière(R6#0), J3(O): Lisière(R4#9), J4(M): Lisière(M3#2), J5(R): Lisière(R4#9) | 3.1: Construction(R6#0), Construction(M4#1), Construction(M3#2), Construction(G1#6), Construction(R4#9) · Engagement standard · J4(M) Sabotage->Bulldozer(M:r4) [Sabotage] | **-6 a.** / 0 dém. → `49 a.` |

#### Tour 2 — 🎯 TOUR CHARNIÈRE DE DIVERGENCE

- **Paravents tirés (communs aux régimes)** : J1(H): Bulldozer(M:r4.p2) dés=(5,5)->col. 5 ; J2(I): Abatteuse(R:r5.p4) dés=(6,3)->col. 3 ; J3(O): Sabotage (6,5) ; J4(M): Le Patron (6,2) ; J5(R): Bulldozer(O:r3.p2) dés=(5,6)->col. 5

| Régime | Poses `2.1` | Poses `2.2` Réflexion | Poses `2.2` Définitif (⚡ réajustements) | Résolution `3.1–5.2` (Projets, Ouverture, Actions) | Coupe / Démont. / Reste |
|---|---|---|---|---|---|
| `A` | J1(H): Lisière(G15#3), J2(I): Forêt(I:r2.p3), J3(O): Lisière(G15#3), J4(M): Rêve(col. 5), J5(R): Lisière(G9#8) | J1(H): Lisière(G9#8), J2(I): Lisière(G4#4), J3(O): Lisière(G3#5), J4(M): Lisière(G3#5), J5(R): Lisière(G4#4) | J1(H): Lisière(G9#8), J2(I): Lisière(G4#4), J3(O): Lisière(G3#5), J4(M): Lisière(G3#5), J5(R): Lisière(G4#4) | 3.1: Construction(G15#3), Construction(G4#4), Construction(G3#5), Construction(G9#8) · Le Patron inspecte r4(M) ; Patron->Abatteuse(M:r4) col. 6 · J3(O) Sabotage->Abatteuse(M:r4) [Sabotage] | **-6 a.** / 1 dém. → `45 a.` |
| `C1-Public` | J1(H): Lisière(G15#3), J2(I): Forêt(I:r2.p4), J3(O): Lisière(G15#3), J4(M): Forêt(M:r4.p3), J5(R): Rêve(col. 5) | J1(H): Lisière(G9#8), J2(I): Forêt(I:r2.p4), J3(O): Lisière(G9#8), J4(M): Forêt(M:r4.p3), J5(R): Lisière(G3#5) | J1(H): Lisière(G9#8), J2(I): Lisière(G3#5), J3(O): Lisière(G9#8), J4(M): Forêt(M:r4.p3), J5(R): Lisière(G3#5) **(⚡ J2(I): Forêt(I:r2.p4) -> Lisière(G3#5))** | 3.1: Construction(G15#3), Construction(G3#5), Construction(G9#8) · Le Patron inspecte r4(M) ; Patron->Abatteuse(M:r4) col. 6 · J3(O) Sabotage->Abatteuse(M:r4) [Sabotage], J5(R) Croc->Forêt(I:r2.p4) | **-4 a.** / 1 dém. → `45 a.` |
| `C2` | J1(H): Lisière(G15#3), J2(I): Forêt(I:r2.p4), J3(O): Lisière(G15#3), J4(M): Forêt(M:r4.p3), J5(R): Rêve(col. 5) | J1(H): Lisière(G9#8), J2(I): Forêt(O:r3.p5), J3(O): Lisière(G9#8), J4(M): Forêt(M:r4.p3), J5(R): Forêt(I:r2.p4) | J1(H): Lisière(G9#8), J2(I): Forêt(O:r3.p5), J3(O): Lisière(G9#8), J4(M): Forêt(M:r4.p3), J5(R): Forêt(O:r3.p5) **(⚡ J5(R): Forêt(I:r2.p4) -> Forêt(O:r3.p5))** | 3.1: Construction(G15#3), Construction(G9#8) · Le Patron inspecte r4(M) ; Patron->Abatteuse(M:r4) col. 6 · J3(O) Sabotage->Abatteuse(M:r4) [Sabotage], J5(R) Croc->Forêt(O:r3.p5) | **-4 a.** / 1 dém. → `45 a.` |
| `B` | J1(H): Forêt(M:r4.p3), J2(I): Rêve(col. 5), J3(O): Forêt(O:r3.p3), J4(M): Forêt(M:r4.p3), J5(R): Forêt(M:r4.p3) | J1(H): Rêve(col. 6), J2(I): Rêve(col. 5), J3(O): Lisière(G15#3), J4(M): Lisière(G15#3), J5(R): Lisière(G9#8) | J1(H): Rêve(col. 6), J2(I): Lisière(G9#8), J3(O): Lisière(G15#3), J4(M): Lisière(G15#3), J5(R): Lisière(G9#8) **(⚡ J2(I): Rêve(col. 5) -> Lisière(G9#8))** | 3.1: Construction(G15#3), Construction(G9#8) · Le Patron inspecte r4(M) ; Patron->Abatteuse(M:r4) col. 6 · J3(O) Sabotage->Abatteuse(O:r3) [Sabotage] | **-2 a.** / 0 dém. → `47 a.` |

#### Tour 3

- **État & Paravents par régime** *(après divergence d'historique aux tours précédents)* :
  - `A` (42a fin tour) — Paravents : J1(H): Abatteuse(M:r4.p2) dés=(6,4)->col. 4 ; J2(I): Bulldozer(M:r4.p2) dés=(3,5)->col. 3 ; J3(O): Bulldozer(I:r2.p2) dés=(4,4)->col. 4 ; J4(M): Bulldozer(R:r5.p2) dés=(6,5)->col. 5 ; J5(R): Bulldozer(O:r3.p4) dés=(3,2)->col. 2
  - `C1-Public` (44a fin tour) — Paravents : J1(H): Abatteuse(M:r4.p2) dés=(6,4)->col. 4 ; J2(I): Bulldozer(O:r3.p2) dés=(3,5)->col. 3 ; J3(O): Bulldozer(I:r2.p2) dés=(4,4)->col. 4 ; J4(M): Bulldozer(R:r5.p2) dés=(6,5)->col. 5 ; J5(R): Bulldozer(M:r4.p2) dés=(3,2)->col. 2
  - `C2` (43a fin tour) — Paravents : J1(H): Abatteuse(M:r4.p2) dés=(6,4)->col. 4 ; J2(I): Bulldozer(O:r3.p2) dés=(3,5)->col. 3 ; J3(O): Bulldozer(I:r2.p2) dés=(4,4)->col. 4 ; J4(M): Bulldozer(R:r5.p2) dés=(6,5)->col. 5 ; J5(R): Bulldozer(M:r4.p2) dés=(3,2)->col. 2
  - `B` (45a fin tour) — Paravents : J1(H): Abatteuse(M:r4.p3) dés=(6,4)->col. 4 ; J2(I): Bulldozer(O:r3.p2) dés=(3,5)->col. 3 ; J3(O): Bulldozer(I:r2.p2) dés=(4,4)->col. 4 ; J4(M): Bulldozer(R:r5.p2) dés=(6,5)->col. 5 ; J5(R): Abatteuse(R:r5.p4) dés=(3,2)->col. 2

| Régime | Poses `2.1` | Poses `2.2` Réflexion | Poses `2.2` Définitif (⚡ réajustements) | Résolution `3.1–5.2` (Projets, Ouverture, Actions) | Coupe / Démont. / Reste |
|---|---|---|---|---|---|
| `A` | J1(H): Forêt(O:r3.p5), J2(I): Forêt(O:r3.p5), J3(O): Forêt(O:r3.p5), J4(M): Rêve(col. 5), J5(R): Lisière(G2#7) | J1(H): Rêve(col. 6), J2(I): Lisière(G2#7), J3(O): Lisière(G3#5), J4(M): Lisière(G3#5), J5(R): Forêt(R:r5.p5) | J1(H): Rêve(col. 6), J2(I): Lisière(G2#7), J3(O): Lisière(G3#5), J4(M): Lisière(G3#5), J5(R): Forêt(R:r5.p5) | 3.1: Construction(G3#5), Construction(G2#7) · Engagement standard | **-5 a.** / 0 dém. → `42 a.` |
| `C1-Public` | J1(H): Rêve(col. 6), J2(I): Forêt(I:r2.p3), J3(O): Forêt(I:r2.p2), J4(M): Rêve(col. 5), J5(R): Forêt(R:r5.p5) | J1(H): Forêt(M:r4.p3), J2(I): Forêt(O:r3.p1), J3(O): Forêt(I:r2.p2), J4(M): Lisière(G3#5), J5(R): Forêt(M:r4.p3) | J1(H): Forêt(M:r4.p3), J2(I): Lisière(G3#5), J3(O): Forêt(I:r2.p2), J4(M): Lisière(G3#5), J5(R): Forêt(M:r4.p3) **(⚡ J2(I): Forêt(O:r3.p1) -> Lisière(G3#5))** | 3.1: Construction(G3#5) · Engagement standard | **-1 a.** / 0 dém. → `44 a.` |
| `C2` | J1(H): Lisière(G1#6), J2(I): Forêt(I:r2.p4), J3(O): Rêve(col. 5), J4(M): Lisière(G1#6), J5(R): Forêt(I:r2.p4) | J1(H): Rêve(col. 6), J2(I): Forêt(O:r3.p1), J3(O): Forêt(I:r2.p2), J4(M): Forêt(M:r4.p3), J5(R): Forêt(M:r4.p3) | J1(H): Rêve(col. 6), J2(I): Forêt(O:r3.p1), J3(O): Forêt(I:r2.p2), J4(M): Forêt(M:r4.p3), J5(R): Forêt(M:r4.p3) | 3.1: Construction(G1#6) · Engagement standard | **-2 a.** / 0 dém. → `43 a.` |
| `B` | J1(H): Rêve(col. 5), J2(I): Forêt(R:r5.p5), J3(O): Forêt(O:r3.p1), J4(M): Forêt(R:r5.p5), J5(R): Forêt(R:r5.p5) | J1(H): Forêt(I:r2.p2), J2(I): Forêt(O:r3.p1), J3(O): Forêt(I:r2.p2), J4(M): Lisière(G3#5), J5(R): Lisière(G3#5) | J1(H): Forêt(I:r2.p2), J2(I): Forêt(O:r3.p1), J3(O): Forêt(I:r2.p2), J4(M): Lisière(G3#5), J5(R): Lisière(G3#5) | 3.1: Construction(G3#5) · Engagement standard | **-2 a.** / 0 dém. → `45 a.` |

#### Tour 4

- **État & Paravents par régime** *(après divergence d'historique aux tours précédents)* :
  - `A` (39a fin tour) — Paravents : J1(H): Bulldozer(M:r4.p3) dés=(5,2)->col. 2 ; J2(I): Bulldozer(R:r5.p2) dés=(6,4)->col. 4 ; J3(O): Bulldozer(I:r2.p2) dés=(6,5)->col. 5 ; J4(M): Sabotage (4,1) ; J5(R): Abatteuse(M:r4.p3) dés=(2,3)->col. 2
  - `C1-Public` (44a fin tour) — Paravents : J1(H): Bulldozer(O:r3.p2) dés=(5,2)->col. 2 ; J2(I): Bulldozer(R:r5.p2) dés=(6,4)->col. 4 ; J3(O): Bulldozer(I:r2.p2) dés=(6,5)->col. 5 ; J4(M): Sabotage (4,1) ; J5(R): Abatteuse(M:r4.p2) dés=(2,3)->col. 2
  - `C2` (43a fin tour) — Paravents : J1(H): Bulldozer(O:r3.p2) dés=(5,2)->col. 2 ; J2(I): Bulldozer(R:r5.p2) dés=(6,4)->col. 4 ; J3(O): Bulldozer(I:r2.p2) dés=(6,5)->col. 5 ; J4(M): Sabotage (4,1) ; J5(R): Abatteuse(M:r4.p2) dés=(2,3)->col. 2
  - `B` (45a fin tour) — Paravents : J1(H): Abatteuse(R:r5.p5) dés=(5,2)->col. 2 ; J2(I): Bulldozer(R:r5.p2) dés=(6,4)->col. 4 ; J3(O): Abatteuse(M:r4.p3) dés=(6,5)->col. 5 ; J4(M): Sabotage (4,1) ; J5(R): Bulldozer(O:r3.p2) dés=(2,3)->col. 2

| Régime | Poses `2.1` | Poses `2.2` Réflexion | Poses `2.2` Définitif (⚡ réajustements) | Résolution `3.1–5.2` (Projets, Ouverture, Actions) | Coupe / Démont. / Reste |
|---|---|---|---|---|---|
| `A` | J1(H): Forêt(M:r4.p5), J2(I): Forêt(O:r3.p5), J3(O): Rêve(col. 5), J4(M): Rêve(col. 4), J5(R): Forêt(O:r3.p5) | J1(H): Forêt(M:r4.p5), J2(I): Forêt(I:r2.p4), J3(O): Forêt(M:r4.p5), J4(M): Forêt(M:r4.p4), J5(R): Forêt(M:r4.p4) | J1(H): Forêt(M:r4.p5), J2(I): Rêve(col. 4), J3(O): Forêt(M:r4.p5), J4(M): Forêt(M:r4.p4), J5(R): Forêt(M:r4.p4) **(⚡ J2(I): Forêt(I:r2.p4) -> Rêve(col. 4))** | Engagement standard · J4(M) Sabotage->Bulldozer(O:r3) [Sabotage], J5(R) Croc->Forêt(O:r3.p5) | **-6 a.** / 0 dém. → `39 a.` |
| `C1-Public` | J1(H): Forêt(O:r3.p3), J2(I): Rêve(col. 5), J3(O): Lisière(G4#4), J4(M): Lisière(G4#4), J5(R): Rêve(col. 4) | J1(H): Forêt(O:r3.p5), J2(I): Forêt(M:r4.p3), J3(O): Forêt(O:r3.p3), J4(M): Forêt(O:r3.p5), J5(R): Forêt(M:r4.p3) | J1(H): Forêt(O:r3.p5), J2(I): Forêt(M:r4.p3), J3(O): Forêt(O:r3.p3), J4(M): Forêt(O:r3.p5), J5(R): Forêt(M:r4.p3) | 3.1: Construction(G4#4) · Engagement standard · J4(M) Sabotage->Bulldozer(R:r5) [Sabotage], J5(R) Croc->Forêt(O:r3.p5) | **-0 a.** / 0 dém. → `44 a.` |
| `C2` | J1(H): Forêt(O:r3.p3), J2(I): Rêve(col. 5), J3(O): Forêt(I:r2.p3), J4(M): Rêve(col. 4), J5(R): Forêt(R:r5.p5) | J1(H): Lisière(G2#7), J2(I): Lisière(G3#5), J3(O): Forêt(M:r4.p3), J4(M): Lisière(G3#5), J5(R): Forêt(M:r4.p3) | J1(H): Rêve(col. 5), J2(I): Lisière(G3#5), J3(O): Forêt(M:r4.p3), J4(M): Lisière(G3#5), J5(R): Forêt(M:r4.p3) **(⚡ J1(H): Lisière(G2#7) -> Rêve(col. 5))** | 3.1: Construction(G3#5) · Engagement standard · J4(M) Sabotage->Bulldozer(R:r5) [Sabotage] | **-2 a.** / 0 dém. → `43 a.` |
| `B` | J1(H): Rêve(col. 4), J2(I): Rêve(col. 6), J3(O): Forêt(H:r1.p5), J4(M): Forêt(H:r1.p5), J5(R): Forêt(H:r1.p5) | J1(H): Forêt(O:r3.p4), J2(I): Lisière(G4#4), J3(O): Forêt(O:r3.p4), J4(M): Lisière(G4#4), J5(R): Forêt(O:r3.p3) | J1(H): Forêt(O:r3.p4), J2(I): Lisière(G4#4), J3(O): Forêt(O:r3.p4), J4(M): Lisière(G4#4), J5(R): Forêt(O:r3.p3) | 3.1: Construction(G4#4) · Engagement standard · J4(M) Sabotage->Bulldozer(R:r5) [Sabotage], J5(R) Croc->Forêt(O:r3.p4) | **-0 a.** / 0 dém. → `45 a.` |

#### Tour 5

- **État & Paravents par régime** *(après divergence d'historique aux tours précédents)* :
  - `A` (38a fin tour) — Paravents : J1(H): Bulldozer(M:r4.p5) dés=(2,5)->col. 2 ; J2(I): Abatteuse(H:r1.p3) dés=(6,2)->col. 2 ; J3(O): Abatteuse(O:r3.p4) dés=(2,5)->col. 2 ; J4(M): Bulldozer(R:r5.p2) dés=(5,5)->col. 5 ; J5(R): Bulldozer(O:r3.p4) dés=(5,2)->col. 2
  - `C1-Public` (43a fin tour) — Paravents : J1(H): Abatteuse(H:r1.p3) dés=(2,5)->col. 2 ; J2(I): Bulldozer(I:r2.p2) dés=(6,2)->col. 2 ; J3(O): Abatteuse(O:r3.p4) dés=(2,5)->col. 2 ; J4(M): Bulldozer(R:r5.p1) dés=(5,5)->col. 5 ; J5(R): Bulldozer(M:r4.p2) dés=(5,2)->col. 2
  - `C2` (40a fin tour) — Paravents : J1(H): Bulldozer(O:r3.p4) dés=(2,5)->col. 2 ; J2(I): Abatteuse(H:r1.p3) dés=(6,2)->col. 2 ; J3(O): Abatteuse(O:r3.p4) dés=(2,5)->col. 2 ; J4(M): Bulldozer(R:r5.p1) dés=(5,5)->col. 5 ; J5(R): Bulldozer(M:r4.p2) dés=(5,2)->col. 2
  - `B` (44a fin tour) — Paravents : J1(H): Bulldozer(O:r3.p3) dés=(2,5)->col. 2 ; J2(I): Abatteuse(H:r1.p3) dés=(6,2)->col. 2 ; J3(O): Abatteuse(O:r3.p3) dés=(2,5)->col. 2 ; J4(M): Bulldozer(R:r5.p1) dés=(5,5)->col. 5 ; J5(R): Bulldozer(I:r2.p2) dés=(5,2)->col. 2

| Régime | Poses `2.1` | Poses `2.2` Réflexion | Poses `2.2` Définitif (⚡ réajustements) | Résolution `3.1–5.2` (Projets, Ouverture, Actions) | Coupe / Démont. / Reste |
|---|---|---|---|---|---|
| `A` | J1(H): Rêve(col. 4), J2(I): Forêt(I:r2.p4), J3(O): Forêt(O:r3.p4), J4(M): Forêt(M:r4.p5), J5(R): Rêve(col. 3) | J1(H): Forêt(R:r5.p5), J2(I): Forêt(M:r4.p5), J3(O): Forêt(I:r2.p4), J4(M): Forêt(R:r5.p5), J5(R): Forêt(M:r4.p5) | J1(H): Forêt(R:r5.p5), J2(I): Forêt(M:r4.p5), J3(O): Forêt(R:r5.p5), J4(M): Forêt(R:r5.p5), J5(R): Forêt(M:r4.p5) **(⚡ J3(O): Forêt(I:r2.p4) -> Forêt(R:r5.p5))** | Engagement standard · J5(R) Croc->Forêt(I:r2.p4) | **-3 a.** / 0 dém. → `38 a.` |
| `C1-Public` | J1(H): Rêve(col. 5), J2(I): Forêt(I:r2.p3), J3(O): Forêt(R:r5.p1), J4(M): Forêt(M:r4.p4), J5(R): Rêve(col. 4) | J1(H): Forêt(H:r1.p4), J2(I): Forêt(M:r4.p4), J3(O): Forêt(M:r4.p3), J4(M): Forêt(M:r4.p5), J5(R): Forêt(M:r4.p3) | J1(H): Forêt(H:r1.p4), J2(I): Forêt(M:r4.p4), J3(O): Forêt(M:r4.p3), J4(M): Forêt(H:r1.p4), J5(R): Forêt(M:r4.p3) **(⚡ J4(M): Forêt(M:r4.p5) -> Forêt(H:r1.p4))** | Engagement standard | **-1 a.** / 0 dém. → `43 a.` |
| `C2` | J1(H): Forêt(O:r3.p5), J2(I): Forêt(I:r2.p2), J3(O): Forêt(O:r3.p5), J4(M): Rêve(col. 3), J5(R): Rêve(col. 4) | J1(H): Lisière(G4#4), J2(I): Forêt(H:r1.p4), J3(O): Forêt(H:r1.p4), J4(M): Forêt(R:r5.p2), J5(R): Forêt(M:r4.p3) | J1(H): Lisière(G4#4), J2(I): Forêt(H:r1.p4), J3(O): Forêt(H:r1.p4), J4(M): Forêt(R:r5.p2), J5(R): Lisière(G4#4) **(⚡ J5(R): Forêt(M:r4.p3) -> Lisière(G4#4))** | 3.1: Construction(G4#4) · Engagement standard · J5(R) Croc->Forêt(H:r1.p4) | **-3 a.** / 0 dém. → `40 a.` |
| `B` | J1(H): Forêt(R:r5.p2), J2(I): Forêt(I:r2.p3), J3(O): Forêt(H:r1.p4), J4(M): Rêve(col. 5), J5(R): Forêt(R:r5.p2) | J1(H): Rêve(col. 3), J2(I): Forêt(H:r1.p4), J3(O): Forêt(O:r3.p5), J4(M): Rêve(col. 5), J5(R): Forêt(H:r1.p4) | J1(H): Forêt(O:r3.p5), J2(I): Forêt(H:r1.p4), J3(O): Forêt(O:r3.p5), J4(M): Rêve(col. 5), J5(R): Forêt(H:r1.p4) **(⚡ J1(H): Rêve(col. 3) -> Forêt(O:r3.p5))** | Engagement standard · J5(R) Croc->Forêt(O:r3.p5) | **-1 a.** / 0 dém. → `44 a.` |

#### Tour 6

- **État & Paravents par régime** *(après divergence d'historique aux tours précédents)* :
  - `A` (34a fin tour) — Paravents : J1(H): Abatteuse(R:r5.p4) dés=(6,0)->col. 6 ; J2(I): Bulldozer(I:r2.p2) dés=(1,0)->col. 1 ; J3(O): Abatteuse(I:r2.p3) dés=(2,6)->col. 2 ; J4(M): Abatteuse(M:r4.p3) dés=(6,0)->col. 6 ; J5(R): Bulldozer(O:r3.p5) dés=(2,0)->col. 2
  - `C1-Public` (36a fin tour) — Paravents : J1(H): Abatteuse(R:r5.p4) dés=(6,0)->col. 6 ; J2(I): Abatteuse(M:r4.p2) dés=(1,0)->col. 1 ; J3(O): Abatteuse(I:r2.p3) dés=(2,6)->col. 2 ; J4(M): Bulldozer(O:r3.p3) dés=(6,0)->col. 6 ; J5(R): Bulldozer(M:r4.p2) dés=(2,0)->col. 2
  - `C2` (40a fin tour) — Paravents : J1(H): Abatteuse(R:r5.p4) dés=(6,0)->col. 6 ; J2(I): Bulldozer(I:r2.p2) dés=(1,0)->col. 1 ; J3(O): Abatteuse(I:r2.p3) dés=(2,6)->col. 2 ; J4(M): Abatteuse(M:r4.p2) dés=(6,0)->col. 6 ; J5(R): Bulldozer(O:r3.p5) dés=(2,0)->col. 2
  - `B` (36a fin tour) — Paravents : J1(H): Le Patron (6,0) ; J2(I): Abatteuse(M:r4.p3) dés=(1,0)->col. 1 ; J3(O): Abatteuse(I:r2.p3) dés=(2,6)->col. 2 ; J4(M): Abatteuse(R:r5.p5) dés=(6,0)->col. 6 ; J5(R): Bulldozer(O:r3.p4) dés=(2,0)->col. 2

| Régime | Poses `2.1` | Poses `2.2` Réflexion | Poses `2.2` Définitif (⚡ réajustements) | Résolution `3.1–5.2` (Projets, Ouverture, Actions) | Coupe / Démont. / Reste |
|---|---|---|---|---|---|
| `A` | J1(H): Forêt(R:r5.p5), J2(I): Forêt(R:r5.p5), J3(O): Forêt(O:r3.p5), J4(M): Forêt(R:r5.p5), J5(R): Rêve(col. 2) | J1(H): Forêt(O:r3.p5), J2(I): Forêt(O:r3.p5), J3(O): Forêt(I:r2.p2), J4(M): Forêt(O:r3.p4), J5(R): Forêt(H:r1.p4) | J1(H): Forêt(O:r3.p5), J2(I): Forêt(O:r3.p5), J3(O): Rêve(col. 3), J4(M): Forêt(O:r3.p4), J5(R): Forêt(H:r1.p4) **(⚡ J3(O): Forêt(I:r2.p2) -> Rêve(col. 3))** | Engagement standard · J5(R) Croc->Forêt(R:r5.p5) | **-7 a.** / 0 dém. → `34 a.` |
| `C1-Public` | J1(H): Forêt(H:r1.p5), J2(I): Rêve(col. 4), J3(O): Forêt(I:r2.p3), J4(M): Rêve(col. 3), J5(R): Forêt(R:r5.p5) | J1(H): Forêt(H:r1.p5), J2(I): Forêt(H:r1.p5), J3(O): Forêt(I:r2.p3), J4(M): Forêt(R:r5.p5), J5(R): Forêt(M:r4.p3) | J1(H): Forêt(H:r1.p5), J2(I): Forêt(H:r1.p5), J3(O): Forêt(R:r5.p5), J4(M): Forêt(R:r5.p5), J5(R): Forêt(M:r4.p3) **(⚡ J3(O): Forêt(I:r2.p3) -> Forêt(R:r5.p5))** | Engagement standard · J5(R) Croc->Forêt(R:r5.p5) | **-11 a.** / 0 dém. → `36 a.` |
| `C2` | J1(H): Rêve(col. 3), J2(I): Forêt(I:r2.p2), J3(O): Forêt(O:r3.p4), J4(M): Forêt(O:r3.p4), J5(R): Rêve(col. 2) | J1(H): Forêt(O:r3.p4), J2(I): Lisière(G2#7), J3(O): Forêt(I:r2.p3), J4(M): Lisière(G2#7), J5(R): Forêt(I:r2.p2) | J1(H): Forêt(O:r3.p4), J2(I): Lisière(G2#7), J3(O): Forêt(I:r2.p3), J4(M): Lisière(G2#7), J5(R): Forêt(I:r2.p2) | 3.1: Construction(G2#7) · Engagement standard | **-6 a.** / 0 dém. → `40 a.` |
| `B` | J1(H): Forêt(H:r1.p2), J2(I): Forêt(I:r2.p3), J3(O): Forêt(O:r3.p4), J4(M): Rêve(col. 3), J5(R): Lisière(G2#7) | J1(H): Forêt(H:r1.p2), J2(I): Forêt(I:r2.p3), J3(O): Lisière(G2#7), J4(M): Forêt(H:r1.p2), J5(R): Forêt(I:r2.p3) | J1(H): Forêt(H:r1.p2), J2(I): Rêve(col. 4), J3(O): Lisière(G2#7), J4(M): Forêt(H:r1.p2), J5(R): Forêt(I:r2.p3) **(⚡ J2(I): Forêt(I:r2.p3) -> Rêve(col. 4))** | 3.1: Construction(G2#7) · Engagement standard | **-8 a.** / 1 dém. → `36 a.` |

#### Tour 7

- **État & Paravents par régime** *(après divergence d'historique aux tours précédents)* :
  - `A` (34a fin tour) — Paravents : J1(H): Le Patron (4,0) ; J2(I): Bulldozer(R:r5.p2) dés=(5,0)->col. 5 ; J3(O): Abatteuse(R:r5.p2) dés=(4,2)->col. 2 ; J4(M): Bulldozer(O:r3.p5) dés=(4,0)->col. 4 ; J5(R): Bulldozer(M:r4.p5) dés=(6,0)->col. 6
  - `C1-Public` (35a fin tour) — Paravents : J1(H): Le Patron (4,0) ; J2(I): Bulldozer(I:r2.p2) dés=(5,0)->col. 5 ; J3(O): Abatteuse(I:r2.p2) dés=(4,2)->col. 2 ; J4(M): Bulldozer(M:r4.p3) dés=(4,0)->col. 4 ; J5(R): Abatteuse(H:r1.p4) dés=(6,0)->col. 6
  - `B` (34a fin tour) — Paravents : J1(H): Bulldozer(M:r4.p2) dés=(4,0)->col. 4 ; J2(I): Abatteuse(I:r2.p3) dés=(5,0)->col. 5 ; J3(O): Le Patron (4,2) ; J4(M): Bulldozer(O:r3.p4) dés=(4,0)->col. 4 ; J5(R): Bulldozer(I:r2.p3) dés=(6,0)->col. 6

| Régime | Poses `2.1` | Poses `2.2` Réflexion | Poses `2.2` Définitif (⚡ réajustements) | Résolution `3.1–5.2` (Projets, Ouverture, Actions) | Coupe / Démont. / Reste |
|---|---|---|---|---|---|
| `A` | J1(H): Forêt(M:r4.p5), J2(I): Forêt(O:r3.p5), J3(O): Forêt(O:r3.p5), J4(M): Forêt(O:r3.p5), J5(R): Rêve(col. 2) | J1(H): Forêt(M:r4.p5), J2(I): Forêt(H:r1.p1), J3(O): Forêt(M:r4.p5), J4(M): Forêt(H:r1.p1), J5(R): Forêt(M:r4.p5) | J1(H): Forêt(M:r4.p5), J2(I): Forêt(H:r1.p1), J3(O): Forêt(M:r4.p5), J4(M): Forêt(H:r1.p1), J5(R): Forêt(M:r4.p5) | Engagement standard | **-0 a.** / 0 dém. → `34 a.` |
| `C1-Public` | J1(H): Forêt(H:r1.p1), J2(I): Rêve(col. 2), J3(O): Forêt(O:r3.p5), J4(M): Forêt(M:r4.p3), J5(R): Forêt(R:r5.p1) | J1(H): Forêt(H:r1.p1), J2(I): Forêt(M:r4.p3), J3(O): Forêt(O:r3.p5), J4(M): Forêt(M:r4.p3), J5(R): Forêt(R:r5.p1) | J1(H): Forêt(H:r1.p1), J2(I): Forêt(M:r4.p3), J3(O): Forêt(O:r3.p5), J4(M): Forêt(M:r4.p3), J5(R): Forêt(R:r5.p1) | Engagement standard | **-1 a.** / 0 dém. → `35 a.` |
| `C2` | *(partie déjà conclue)* | — | — | — | — |
| `B` | J1(H): Rêve(col. 2), J2(I): Forêt(I:r2.p4), J3(O): Forêt(O:r3.p4), J4(M): Forêt(M:r4.p5), J5(R): Forêt(M:r4.p5) | J1(H): Forêt(I:r2.p4), J2(I): Lisière(R6#0), J3(O): Lisière(R6#0), J4(M): Forêt(I:r2.p4), J5(R): Forêt(M:r4.p5) | J1(H): Forêt(I:r2.p4), J2(I): Lisière(R6#0), J3(O): Lisière(R6#0), J4(M): Forêt(I:r2.p4), J5(R): Forêt(M:r4.p5) | 3.1: Construction(R6#0) · Engagement standard | **-4 a.** / 0 dém. → `34 a.` |

---

## Cas 4 — Faible emprise des paravents

> Même l'écart B - A reste faible malgré de vraies attaques en cours de partie : les menaces publiques, pièges ou étouffements gouvernent déjà les poses.

- **Identifiant du tirage** : `etude_coordination_paravent_v8_0_blanc__twin04_N4-ERIM_r273` | **Cercle** : `N4-ERIM` (4 joueurs : J1:E — J2:R — J3:I — J4:M · dotation initiale `44` arbres) | **Graine** : `seed=20261208, rep=273`

### Bilan final comparé sur ce même tirage

| Régime | Arbres sauvés | Taux de survie | Écart vs `A` | Fin de partie | Tour de clôture |
|---|---:|---:|---:|---|---:|
| **`A`** | `35 / 44` | **79.55 %** | +0.00 pts | Éveil de la Forêt (Gardiens en Repousse + 0 percée) | `T5` |
| **`C1-Public`** | `35 / 44` | **79.55 %** | +0.00 pts | SOMMEIL_AND_EVEIL | `T5` |
| **`C2`** | `35 / 44` | **79.55 %** | +0.00 pts | Sommeil du Patron (Rêves inhalés au rang 1) | `T6` |
| **`B`** | `37 / 44` | **84.09 %** | +4.54 pts | Éveil de la Forêt (Gardiens en Repousse + 0 percée) | `T5` |

### Chronique pas à pas (Tour par Tour sous `A`, `C1-Public`, `C2`, `B`)

#### Tour 1 — 🎯 TOUR CHARNIÈRE DE DIVERGENCE

- **Plateau commun début `T1`** : 44 arbres (r1(E): 11a [Ab@p3[Alt] Bu@p2] · r2(R): 11a [Ab@p3 Bu@p2] Piège:p4 · r3(I): 11a [Ab@p3 Bu@p2] · r4(M): 11a [Ab@p3 Bu@p2]) | Campement=3 Sab.
- **Paravents tirés (communs aux régimes)** : J1(E): Bulldozer(R:r2.p2) dés=(6,2)->col. 2 ; J2(R): Abatteuse(R:r2.p3) dés=(6,3)->col. 3 ; J3(I): Sabotage (3,2) ; J4(M): Bulldozer(M:r4.p2) dés=(4,4)->col. 4

| Régime | Poses `2.1` | Poses `2.2` Réflexion | Poses `2.2` Définitif (⚡ réajustements) | Résolution `3.1–5.2` (Projets, Ouverture, Actions) | Coupe / Démont. / Reste |
|---|---|---|---|---|---|
| `A` | J1(E): Lisière(R8#0), J2(R): Lisière(M2#3), J3(I): Lisière(M2#3), J4(M): Lisière(M1#4) | J1(E): Lisière(R7#7), J2(R): Lisière(M1#4), J3(I): Lisière(R7#7), J4(M): Lisière(R8#0) | J1(E): Lisière(R7#7), J2(R): Lisière(M1#4), J3(I): Lisière(R7#7), J4(M): Lisière(R8#0) | 3.1: Construction(R8#0), Construction(M2#3), Construction(M1#4), Construction(R7#7) · Engagement standard · J3(I) Sabotage->Abatteuse(R:r2) [Sabotage] | **-4 a.** / 0 dém. → `40 a.` |
| `C1-Public` | J1(E): Lisière(R8#0), J2(R): Lisière(M2#3), J3(I): Lisière(M2#3), J4(M): Lisière(M1#4) | J1(E): Lisière(R7#7), J2(R): Lisière(M1#4), J3(I): Lisière(R7#7), J4(M): Lisière(R8#0) | J1(E): Lisière(R7#7), J2(R): Lisière(M1#4), J3(I): Lisière(R7#7), J4(M): Lisière(R8#0) | 3.1: Construction(R8#0), Construction(M2#3), Construction(M1#4), Construction(R7#7) · Engagement standard · J3(I) Sabotage->Abatteuse(R:r2) [Sabotage] | **-4 a.** / 0 dém. → `40 a.` |
| `C2` | J1(E): Lisière(R7#7), J2(R): Lisière(M2#3), J3(I): Lisière(M1#4), J4(M): Lisière(M1#4) | J1(E): Lisière(R8#0), J2(R): Lisière(R8#0), J3(I): Lisière(M2#3), J4(M): Lisière(R7#7) | J1(E): Lisière(R8#0), J2(R): Lisière(R8#0), J3(I): Lisière(M2#3), J4(M): Lisière(R7#7) | 3.1: Construction(R8#0), Construction(M2#3), Construction(M1#4), Construction(R7#7) · Engagement standard · J3(I) Sabotage->Abatteuse(R:r2) [Sabotage] | **-4 a.** / 0 dém. → `40 a.` |
| `B` | J1(E): Lisière(R7#7), J2(R): Lisière(M2#3), J3(I): Lisière(M1#4), J4(M): Lisière(M1#4) | J1(E): Lisière(R8#0), J2(R): Lisière(R8#0), J3(I): Lisière(M2#3), J4(M): Lisière(R7#7) | J1(E): Lisière(R8#0), J2(R): Lisière(R8#0), J3(I): Lisière(M2#3), J4(M): Lisière(R7#7) | 3.1: Construction(R8#0), Construction(M2#3), Construction(M1#4), Construction(R7#7) · Engagement standard · J3(I) Sabotage->Abatteuse(R:r2) [Sabotage] | **-4 a.** / 0 dém. → `40 a.` |

#### Tour 2

- **Plateau commun début `T2`** : 40 arbres (r1(E): 11a [Ab@p3[Alt] Bu@p2] · r2(R): 9a [Ab@p2 Bu@p3] Piège:p4 · r3(I): 10a [Ab@p3 Bu@p2] · r4(M): 10a [Ab@p3 Bu@p2]) | Campement=3 Sab. | Fumée=[col. 5:R7, col. 6:R8]
- **Paravents tirés (communs aux régimes)** : J1(E): Bulldozer(I:r3.p2) dés=(1,4)->col. 1 ; J2(R): Bulldozer(R:r2.p3) dés=(5,4)->col. 4 ; J3(I): Bulldozer(M:r4.p2) dés=(4,5)->col. 4 ; J4(M): Sabotage (5,5)

| Régime | Poses `2.1` | Poses `2.2` Réflexion | Poses `2.2` Définitif (⚡ réajustements) | Résolution `3.1–5.2` (Projets, Ouverture, Actions) | Coupe / Démont. / Reste |
|---|---|---|---|---|---|
| `A` | J1(E): Rêve(col. 5), J2(R): Lisière(G14#2), J3(I): Lisière(G14#2), J4(M): Lisière(G8#6) | J1(E): Lisière(G8#6), J2(R): Lisière(G13#5), J3(I): Lisière(G13#5), J4(M): Lisière(G10#1) | J1(E): Lisière(G8#6), J2(R): Lisière(G13#5), J3(I): Lisière(G13#5), J4(M): Forêt(M:r4.p4) **(⚡ J4(M): Lisière(G10#1) -> Forêt(M:r4.p4))** | 3.1: Construction(G14#2), Construction(G13#5), Construction(G8#6) · Engagement standard · J4(M) Sabotage->Bulldozer(I:r3) [Sabotage] | **-4 a.** / 0 dém. → `36 a.` |
| `C1-Public` | J1(E): Rêve(col. 5), J2(R): Forêt(R:r2.p3), J3(I): Forêt(I:r3.p4), J4(M): Lisière(G8#6) | J1(E): Forêt(I:r3.p2), J2(R): Forêt(R:r2.p3), J3(I): Lisière(G8#6), J4(M): Forêt(I:r3.p4) | J1(E): Forêt(I:r3.p2), J2(R): Forêt(R:r2.p3), J3(I): Lisière(G8#6), J4(M): Forêt(I:r3.p4) | 3.1: Construction(G8#6) · Engagement standard · J4(M) Sabotage->Bulldozer(I:r3) [Sabotage], J2(R) Croc->Forêt(I:r3.p4) | **-4 a.** / 0 dém. → `36 a.` |
| `C2` | J1(E): Lisière(G8#6), J2(R): Forêt(R:r2.p3), J3(I): Rêve(col. 5), J4(M): Lisière(G8#6) | J1(E): Forêt(I:r3.p2), J2(R): Forêt(R:r2.p3), J3(I): Forêt(M:r4.p2), J4(M): Lisière(G14#2) | J1(E): Forêt(I:r3.p2), J2(R): Forêt(R:r2.p3), J3(I): Lisière(G14#2), J4(M): Lisière(G14#2) **(⚡ J3(I): Forêt(M:r4.p2) -> Lisière(G14#2))** | 3.1: Construction(G14#2), Construction(G8#6) · Engagement standard · J4(M) Sabotage->Bulldozer(I:r3) [Sabotage] | **-4 a.** / 0 dém. → `36 a.` |
| `B` | J1(E): Lisière(G8#6), J2(R): Forêt(R:r2.p3), J3(I): Forêt(I:r3.p2), J4(M): Lisière(G8#6) | J1(E): Forêt(R:r2.p3), J2(R): Forêt(R:r2.p3), J3(I): Forêt(I:r3.p2), J4(M): Lisière(G14#2) | J1(E): Forêt(R:r2.p3), J2(R): Forêt(R:r2.p3), J3(I): Rêve(col. 6), J4(M): Forêt(M:r4.p2) **(⚡ J3(I): Forêt(I:r3.p2) -> Rêve(col. 6); J4(M): Lisière(G14#2) -> Forêt(M:r4.p2))** | 3.1: Construction(G8#6) · Engagement standard · J4(M) Sabotage->Bulldozer(I:r3) [Sabotage] | **-4 a.** / 0 dém. → `36 a.` |

#### Tour 3

- **État & Paravents par régime** *(après divergence d'historique aux tours précédents)* :
  - `A` (35a fin tour) — Paravents : J1(E): Sabotage (2,6) ; J2(R): Abatteuse(E:r1.p3) dés=(4,4)->col. 4 [Altérée] ; J3(I): Bulldozer(I:r3.p2) dés=(1,5)->col. 1 ; J4(M): Abatteuse(M:r4.p3) dés=(5,4)->col. 4
  - `C1-Public` (35a fin tour) — Paravents : J1(E): Sabotage (2,6) ; J2(R): Abatteuse(E:r1.p3) dés=(4,4)->col. 4 [Altérée] ; J3(I): Bulldozer(I:r3.p2) dés=(1,5)->col. 1 ; J4(M): Abatteuse(M:r4.p3) dés=(5,4)->col. 4
  - `C2` (35a fin tour) — Paravents : J1(E): Sabotage (2,6) ; J2(R): Abatteuse(E:r1.p3) dés=(4,4)->col. 4 [Altérée] ; J3(I): Bulldozer(I:r3.p2) dés=(1,5)->col. 1 ; J4(M): Abatteuse(M:r4.p3) dés=(5,4)->col. 4
  - `B` (36a fin tour) — Paravents : J1(E): Sabotage (2,6) ; J2(R): Abatteuse(E:r1.p3) dés=(4,4)->col. 4 [Altérée] ; J3(I): Bulldozer(M:r4.p1) dés=(1,5)->col. 1 ; J4(M): Abatteuse(M:r4.p3) dés=(5,4)->col. 4

| Régime | Poses `2.1` | Poses `2.2` Réflexion | Poses `2.2` Définitif (⚡ réajustements) | Résolution `3.1–5.2` (Projets, Ouverture, Actions) | Coupe / Démont. / Reste |
|---|---|---|---|---|---|
| `A` | J1(E): Lisière(G10#1), J2(R): Lisière(G10#1), J3(I): Rêve(col. 4), J4(M): Forêt(M:r4.p1) | J1(E): Rêve(col. 6), J2(R): Forêt(I:r3.p4), J3(I): Forêt(I:r3.p4), J4(M): Forêt(M:r4.p1) | J1(E): Rêve(col. 6), J2(R): Forêt(I:r3.p4), J3(I): Forêt(I:r3.p4), J4(M): Forêt(M:r4.p1) | 3.1: Construction(G10#1) · Engagement standard · J1(E) Sabotage->Abatteuse(M:r4) [Sabotage], J2(R) Croc->Forêt(I:r3.p4) | **-1 a.** / 0 dém. → `35 a.` |
| `C1-Public` | J1(E): Rêve(col. 4), J2(R): Lisière(G14#2), J3(I): Forêt(I:r3.p2), J4(M): Lisière(G13#5) | J1(E): Lisière(G13#5), J2(R): Lisière(G14#2), J3(I): Forêt(I:r3.p2), J4(M): Rêve(col. 6) | J1(E): Lisière(G13#5), J2(R): Lisière(G14#2), J3(I): Forêt(I:r3.p2), J4(M): Rêve(col. 6) | 3.1: Construction(G14#2), Construction(G13#5) · Engagement standard · J1(E) Sabotage->Abatteuse(M:r4) [Sabotage] | **-1 a.** / 0 dém. → `35 a.` |
| `C2` | J1(E): Rêve(col. 4), J2(R): Lisière(G10#1), J3(I): Forêt(I:r3.p2), J4(M): Rêve(col. 6) | J1(E): Lisière(G10#1), J2(R): Lisière(G13#5), J3(I): Forêt(I:r3.p2), J4(M): Lisière(G13#5) | J1(E): Lisière(G10#1), J2(R): Lisière(G13#5), J3(I): Forêt(I:r3.p2), J4(M): Lisière(G13#5) | 3.1: Construction(G10#1), Construction(G13#5) · Engagement standard · J1(E) Sabotage->Abatteuse(M:r4) [Sabotage] | **-1 a.** / 0 dém. → `35 a.` |
| `B` | J1(E): Rêve(col. 5), J2(R): Lisière(G14#2), J3(I): Forêt(I:r3.p4), J4(M): Forêt(M:r4.p1) | J1(E): Lisière(G14#2), J2(R): Forêt(I:r3.p4), J3(I): Forêt(M:r4.p3), J4(M): Forêt(M:r4.p3) | J1(E): Lisière(G14#2), J2(R): Forêt(I:r3.p4), J3(I): Forêt(M:r4.p3), J4(M): Forêt(M:r4.p3) | 3.1: Construction(G14#2) · Engagement standard · J1(E) Sabotage->Bulldozer(R:r2) [Sabotage] | **-0 a.** / 0 dém. → `36 a.` |

#### Tour 4

- **Paravents tirés (communs aux régimes)** : J1(E): Le Patron (5,5) ; J2(R): Sabotage (6,6) ; J3(I): Bulldozer(E:r1.p2) dés=(5,4)->col. 4 ; J4(M): Abatteuse(E:r1.p2) dés=(6,6)->col. 6

| Régime | Poses `2.1` | Poses `2.2` Réflexion | Poses `2.2` Définitif (⚡ réajustements) | Résolution `3.1–5.2` (Projets, Ouverture, Actions) | Coupe / Démont. / Reste |
|---|---|---|---|---|---|
| `A` | J1(E): Rêve(col. 5), J2(R): Lisière(G14#2), J3(I): Rêve(col. 3), J4(M): Forêt(M:r4.p1) | J1(E): Lisière(G14#2), J2(R): Forêt(M:r4.p5), J3(I): Forêt(M:r4.p1), J4(M): Forêt(M:r4.p5) | J1(E): Lisière(G14#2), J2(R): Forêt(M:r4.p5), J3(I): Forêt(M:r4.p1), J4(M): Forêt(M:r4.p5) | 3.1: Construction(G14#2) · Le Patron inspecte r1(E) · J2(R) Sabotage->Abatteuse(E:r1) [Sabotage] | **-2 a.** / 1 dém. → `33 a.` |
| `C1-Public` | J1(E): Forêt(E:r1.p3), J2(R): Lisière(G10#1), J3(I): Rêve(col. 3), J4(M): Rêve(col. 5) | J1(E): Rêve(col. 5), J2(R): Forêt(M:r4.p4), J3(I): Lisière(G10#1), J4(M): Forêt(E:r1.p3) | J1(E): Rêve(col. 5), J2(R): Forêt(M:r4.p4), J3(I): Lisière(G10#1), J4(M): Forêt(E:r1.p3) | 3.1: Construction(G10#1) · Le Patron inspecte r1(E) · J2(R) Sabotage->Abatteuse(E:r1) [Sabotage] | **-2 a.** / 1 dém. → `33 a.` |
| `C2` | J1(E): Forêt(E:r1.p3), J2(R): Rêve(col. 3), J3(I): Rêve(col. 5), J4(M): Forêt(M:r4.p4) | J1(E): Rêve(col. 5), J2(R): Forêt(M:r4.p4), J3(I): Forêt(E:r1.p3), J4(M): Forêt(R:r2.p3) | J1(E): Rêve(col. 5), J2(R): Forêt(M:r4.p4), J3(I): Forêt(E:r1.p3), J4(M): Forêt(R:r2.p3) | Le Patron inspecte r1(E) · J2(R) Sabotage->Abatteuse(E:r1) [Sabotage] | **-2 a.** / 1 dém. → `33 a.` |
| `B` | J1(E): Forêt(E:r1.p2), J2(R): Lisière(G10#1), J3(I): Rêve(col. 6), J4(M): Lisière(G13#5) | J1(E): Forêt(E:r1.p2), J2(R): Forêt(E:r1.p2), J3(I): Lisière(G13#5), J4(M): Lisière(G10#1) | J1(E): Forêt(E:r1.p2), J2(R): Forêt(E:r1.p2), J3(I): Lisière(G13#5), J4(M): Lisière(G10#1) | 3.1: Construction(G10#1), Construction(G13#5) · Le Patron inspecte r1(E) · J2(R) Sabotage->Bulldozer(R:r2) [Sabotage] | **-0 a.** / 0 dém. → `36 a.` |

#### Tour 5

- **État & Paravents par régime** *(après divergence d'historique aux tours précédents)* :
  - `A` (33a fin tour) — Paravents : J1(E): Le Patron (6,2) ; J2(R): Sabotage (3,6) ; J3(I): Bulldozer(R:r2.p3) dés=(6,3)->col. 3 [Altérée] ; J4(M): Abatteuse(M:r4.p1) dés=(6,1)->col. 1
  - `C1-Public` (33a fin tour) — Paravents : J1(E): Le Patron (6,2) ; J2(R): Sabotage (3,6) ; J3(I): Bulldozer(R:r2.p3) dés=(6,3)->col. 3 [Altérée] ; J4(M): Abatteuse(M:r4.p3) dés=(6,1)->col. 1 [Altérée]
  - `C2` (33a fin tour) — Paravents : J1(E): Le Patron (6,2) ; J2(R): Sabotage (3,6) ; J3(I): Bulldozer(R:r2.p3) dés=(6,3)->col. 3 ; J4(M): Abatteuse(M:r4.p3) dés=(6,1)->col. 1 [Altérée]
  - `B` (36a fin tour) — Paravents : J1(E): Le Patron (6,2) ; J2(R): Sabotage (3,6) ; J3(I): Bulldozer(I:r3.p2) dés=(6,3)->col. 3 ; J4(M): Abatteuse(M:r4.p3) dés=(6,1)->col. 1 [Altérée]

| Régime | Poses `2.1` | Poses `2.2` Réflexion | Poses `2.2` Définitif (⚡ réajustements) | Résolution `3.1–5.2` (Projets, Ouverture, Actions) | Coupe / Démont. / Reste |
|---|---|---|---|---|---|
| `A` | J1(E): Lisière(R8#0), J2(R): Lisière(R8#0), J3(I): Forêt(I:r3.p3), J4(M): Rêve(col. 2) | J1(E): Forêt(E:r1.p2), J2(R): Forêt(M:r4.p1), J3(I): Forêt(I:r3.p3), J4(M): Forêt(M:r4.p1) | J1(E): Forêt(E:r1.p2), J2(R): Forêt(M:r4.p1), J3(I): Forêt(I:r3.p3), J4(M): Forêt(M:r4.p1) | 3.1: Construction(R8#0) · Le Patron inspecte r1(E) ; Patron->Abatteuse(E:r1) col. 6 ; Patron->Bulldozer(E:r1) col. 2 · J2(R) Sabotage->Bulldozer(E:r1) [Sabotage] | **-0 a.** / 0 dém. → `33 a.` |
| `C1-Public` | J1(E): Rêve(col. 2), J2(R): Lisière(R8#0), J3(I): Forêt(I:r3.p5), J4(M): Rêve(col. 2) | J1(E): Lisière(R8#0), J2(R): Forêt(M:r4.p4), J3(I): Forêt(I:r3.p5), J4(M): Forêt(M:r4.p4) | J1(E): Lisière(R8#0), J2(R): Forêt(M:r4.p4), J3(I): Forêt(I:r3.p5), J4(M): Forêt(M:r4.p4) | 3.1: Construction(R8#0) · Le Patron inspecte r1(E) ; Patron->Abatteuse(E:r1) col. 6 ; Patron->Bulldozer(E:r1) col. 2 · J2(R) Sabotage->Bulldozer(I:r3) [Sabotage], J2(R) Croc->Forêt(M:r4.p4) | **-0 a.** / 0 dém. → `33 a.` |
| `C2` | J1(E): Rêve(col. 2), J2(R): Lisière(R8#0), J3(I): Forêt(I:r3.p4), J4(M): Forêt(M:r4.p5) | J1(E): Forêt(I:r3.p4), J2(R): Forêt(R:r2.p3), J3(I): Lisière(R8#0), J4(M): Forêt(E:r1.p2) | J1(E): Forêt(I:r3.p4), J2(R): Forêt(R:r2.p3), J3(I): Lisière(R8#0), J4(M): Forêt(E:r1.p2) | 3.1: Construction(R8#0) · Le Patron inspecte r1(E) ; Patron->Abatteuse(E:r1) col. 6 ; Patron->Bulldozer(E:r1) col. 2 · J2(R) Sabotage->Bulldozer(R:r2) [Sabotage], J2(R) Croc->Forêt(I:r3.p4) | **-1 a.** / 0 dém. → `33 a.` |
| `B` | J1(E): Rêve(col. 6), J2(R): Rêve(col. 4), J3(I): Forêt(I:r3.p2), J4(M): Forêt(M:r4.p4) | J1(E): Forêt(I:r3.p2), J2(R): Forêt(E:r1.p3), J3(I): Forêt(I:r3.p2), J4(M): Forêt(E:r1.p3) | J1(E): Forêt(I:r3.p2), J2(R): Forêt(E:r1.p3), J3(I): Forêt(I:r3.p2), J4(M): Forêt(E:r1.p3) | Le Patron inspecte r1(E) ; Patron->Abatteuse(E:r1) col. 6 ; Patron->Bulldozer(E:r1) col. 2 · J2(R) Sabotage->Abatteuse(E:r1) [Sabotage] | **-0 a.** / 0 dém. → `36 a.` |

#### Tour 6

- **Plateau commun début `T6`** : 33 arbres (r1(E): 9a [Ab@p1 Bu@p2[Alt]] · r2(R): 7a [Ab@p2 Bu@p2] · r3(I): 9a [Ab@p3 Bu@p3] Piège:p4 · r4(M): 8a [Ab@p3 Bu@p3] Piège:p4) | Campement=3 Sab. | Gardiens=[c13:G13] | Fumée=[col. 6:R8] | Repousse=4
- **Paravents tirés (communs aux régimes)** : J1(E): Bulldozer(I:r3.p3) dés=(2,0)->col. 2 ; J2(R): Bulldozer(R:r2.p2) dés=(1,0)->col. 1 ; J3(I): Abatteuse(E:r1.p1) dés=(4,0)->col. 4 ; J4(M): Le Patron (4,0)

| Régime | Poses `2.1` | Poses `2.2` Réflexion | Poses `2.2` Définitif (⚡ réajustements) | Résolution `3.1–5.2` (Projets, Ouverture, Actions) | Coupe / Démont. / Reste |
|---|---|---|---|---|---|
| `A` | *(partie déjà conclue)* | — | — | — | — |
| `C1-Public` | *(partie déjà conclue)* | — | — | — | — |
| `C2` | J1(E): Rêve(col. 6), J2(R): Forêt(R:r2.p2), J3(I): Forêt(I:r3.p3), J4(M): Forêt(M:r4.p3) | J1(E): Forêt(R:r2.p3), J2(R): Forêt(R:r2.p2), J3(I): Forêt(R:r2.p2), J4(M): Forêt(M:r4.p3) | J1(E): Forêt(R:r2.p3), J2(R): Forêt(R:r2.p2), J3(I): Forêt(R:r2.p4), J4(M): Forêt(M:r4.p3) **(⚡ J3(I): Forêt(R:r2.p2) -> Forêt(R:r2.p4))** | Le Patron inspecte r4(M) ; Patron->Abatteuse(M:r4) col. 4 ; Patron->Bulldozer(M:r4) col. 4 · J2(R) Croc->Forêt(R:r2.p3) | **-1 a.** / 1 dém. → `32 a.` |
| `B` | *(partie déjà conclue)* | — | — | — | — |
