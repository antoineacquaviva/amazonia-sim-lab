---
trigger: glob
description: Règles d'architecture et invariants v7.0 du noyau déterministe scellé
globs: "engine/state.py, engine/rng.py, engine/primitives.py, engine/core_engine.py"
---

# Règles du Noyau (`engine/`) — Socle Scellé `v7.0`

> Les 4 fichiers du noyau (`engine/rng.py`, `engine/state.py`, `engine/primitives.py`, `engine/core_engine.py`) et `contracts/core_state_api.md` sont **scellés** dans `contracts/kernel_locks.sha256` (et le SSOT `v7.0` dans `contracts/v7_0_socle_locks.sha256`). Interdiction absolue d'y toucher sans feu vert explicite de l'auteur.

## 1. Représentation de l'état (`engine/state.py`)
- `GameState` utilise `__slots__ = ("_buf", "_continuation", "cfg")` sur un `bytearray` compact alloué séquentiellement via `_Layout.alloc()` — **zéro magic number**, **100 % stdlib PyPy 3.11 / CPython 3.12**.
- `clone()` s'effectue par copie brute `bytearray(self._buf)` et copie légère de `_continuation`.
- Une plage dédiée d'octets transitoires de tour est remise à zéro systématiquement au ménage de fin de tour (`mem_debt == 0` : la **Vigie** conserve son orientation physique en Section 9 et seul son bit de verrouillage de tour est levé au ménage).
- **Isolation État Public / Privé** : `get_observation(seat_id)` masque strictement les jetons piochés, le 2e jeton vu par l'Oiseau et les dés secrets tant que les paravents sont fermés.

## 2. Déterminisme & PRNG (`engine/rng.py`)
- PRNG déterministe adressable par compteur : `rand_event(exp_seed, rep_id, source_type, tour, entity_id, draw_idx)`.
- **Aucun `branch_id`** sur les événements comparables :
  - Jets de dés universels indexés par `(DICE, tour, peuple_id)` sous paravent fermé.
  - Tirage au sac opaque (`2N` jetons Machine + Sabotages initiaux + jusqu'à `4` Sabotages du Dépôt + jusqu'à `4` Écailles) à mélange stable indexé par `(MACHINE_DECK_SHUFFLE, tour)`.

## 3. Machine à états suspendable & Ordre Déterministe (`engine/core_engine.py`)
- Interface `step_until_decision() -> DecisionRequest | GameOver` et `apply_choice(choice)`.
- **Ordre canonique universel des Peuples `M, R, H, E, I, O`** (indépendant de la numérotation des sièges) pour la pénurie au sac (Oiseau toujours servi en dernier avec `2` jetons vus, `1` gardé, `1` remis au sac), les constructions simultanées de Peuples distincts, les files d'effets et de tactiques, le Piège d'accalmie et la Repousse ; sur un même rayon, **l'Abatteuse précède toujours le Bulldozer**.

## 4. Invariants métier `v7.0` (`contracts/rules_canon_v7_0.json` & `INV-01..INV-18`)
- **Châssis canonique `P5_12233`** : 5 parcelles `1-2-2-3-3` (`p1 = 1 Arbre debout`, Seuil gravé `1`, dotation `11 × N`), départ décalé `BULLDOZER_P2_ABATTEUSE_P3`.
- **Réglette commutable 3 profils (`GameConfig.reglette_profile`)** : `PROFIL_A_V7` (défaut), `PROFIL_B_MEDIAN`, `PROFIL_C_V65` ; bandelette d'Acte réversible au Tour 5 (`Acte 1` Charge 1–3 / Assaut 4–6 ; `Acte 2` inverse) ; `mod_seuil = 0` ; Charge unifié (`+1` Rouge uniquement sur frappe réelle ni parée ni piégée) ; frappes dans le vide (`0` dégât, `0` Rouge, `0` avancée, marqueur de Tour laissé droit) ; `G7` annule les frappes avant impact sur une Route surveillée.
- **Posture Debout/Couché, Pièges & Dépôt de Sabotage** : la Parade couche les Défenseurs sur place (qui tiennent toujours contre une 2e frappe ce tour) ; `1` Piège personnel par rayon + **Piège d'accalmie** en fin d'attaques (`0` machine + `>= 2` Défenseurs debout, Insectes comptés sur `M2`) ; **Dépôt de Sabotage** à 2 places avec pile finie de `4` Sabotages (`2` au sac à 3J, `1` à 4–6J), bonus 3J libérant `1` pion debout en forêt.
- **Piste-horloge directe & Ouverture** : `Sabotage · Rêve · Insecte | Piégeage · Parade · Alerte`, inclinaison à `90°` (`1` max/tour sauf `G4`) ; `Rêve` allumé à chaque Rêve défendu résolu (avec relais du Tambour `R1` pouvant rouvrir un Rêve voisin) ; `Insecte` allumé à chaque Déviation et à chaque Production d'un Nid défendu ; pion **Chant** (`H`) glissant son Rêve d'`1` rang libre à gauche s'il ne reste aucune mobile active sur son rang après résolution ; `R9` glissant sur `1` ou `2` rangs libres contigus vers la Vigie ; `G12` exigeant un rang distinct et étouffant en Étape 3.2 sur un Rêve défendu non résolu.
- **Repousse, Ratissage & Fins Acte 2** : **Repousse** au ménage (Tours `1–7`) sur verso sans texte (`[1]`, `[2]`, `[1+1]`) sans bloquer le Sommeil ; **Ratissage** sur la dernière parcelle survivante du rayon ; en Acte 2, **Sommeil** (`1–2` / `1–2–3`) et **Éveil « La Forêt tient »** (Tours `5–7` : `>= A + 1` Gardiens en piste ET marqueur de Tour resté droit).
