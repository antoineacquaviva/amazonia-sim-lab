# Cadrage d’Architecture v6.5 — Refonte atomique des tactiques Machines (`P5_12233`)

**Statut :** Validé par l’auteur au Point d’Arrêt n°1 (Option C1 — pureté intégrale, zéro sous-règle d’exception).  
**Contrats SSOT associés :**
- `contracts/rules_canon_v6_5.json` (`schema_version = 6.5.0`)
- `contracts/physical_and_edge_invariants_v6_5.json` (`INV-01..INV-22`)
- `contracts/tiles_canon_v6_5.json` & `contracts/tiles_canon_v6_5.schema.json` (`30` tuiles bi-composant, `54` témoins exécutables)

---

## 1. Grammaire atomique « 1 activation = 1 cible = 1 parade »

1. **Réglette fixe 1–6 (zéro modificateur de rang `mod_seuil = 0`)** :
   - **Rangs 1 et 4** : **Devant (+ avancée)** — frappe la 1re parcelle devant la machine vers le cœur (en sautant les Routes Forestières), puis avance la machine d’1 parcelle vers le cœur (en sautant les Routes Forestières, y compris si la frappe vient tout juste de transformer la cible en Route).
   - **Rangs 2 et 5** : **Sur place** — frappe la parcelle occupée par la machine (immobile).
   - **Rangs 3 et 6** : **Derrière** — frappe la 1re parcelle derrière la machine vers la bordure (en sautant les Routes Forestières, immobile).
2. **Bandelette d’Acte inchangée** :
   - **Acte 1 (Tours 1–4, Face A)** : rangs 1–3 en Mode Charge, rangs 4–6 en Mode Assaut.
   - **Acte 2 (Tours 5–8, Face B)** : rangs 1–3 en Mode Assaut, rangs 4–6 en Mode Charge.
3. **Seuil de Parade unifié (`INV-11`)** :
   - `Seuil = chiffre gravé + jetons rouges (Assaut/Ratissage uniquement) − jetons bleus Surchauffe (tous modes)`, minimum `1`.
   - Suppression définitive du modificateur `−1` de rang, de la double frappe et de la clause anti-double-bond.
4. **Frappe dans le vide & Gain Charge unifié (`INV-11`, `INV-13`)** :
   - S’il n’existe aucune parcelle de forêt dans la direction visée (ex. `Devant` depuis la dernière parcelle survivante ou `Derrière` depuis la 1re parcelle survivante), la frappe tombe dans le vide : **aucun dégât, aucun gain de jeton Rouge, aucune avancée**.
   - Sinon, en Mode Charge, la machine gagne **+1 jeton Rouge** si et seulement si son unique frappe sur parcelle réelle n’est ni parée ni piégée.
5. **Saut radial standard des Routes Forestières (`INV-08`, `INV-16`)** :
   - Pureté intégrale sans exception : une avancée saute toute Route Forestière vers la prochaine parcelle vers le cœur, y compris lorsqu’un Bulldozer vient tout juste de transformer sa cible `Devant` en Route.

---

## 2. Châssis canonique unique v6.5 : `P5_12233`

- **5 parcelles par rayon** : dotation et seuils gravés **`1-2-2-3-3`** (`11 × N` pions uniques recto-verso Arbre debout / Souche, max 66 pions à 6 joueurs).
- **Parcelle 1** : `1 Arbre debout`, Seuil gravé `1` (proie naturelle des frappes `Derrière` et tampon de bordure).
- **Départ décalé canonique** : **Bulldozer en parcelle 2**, **Abatteuse en parcelle 3** (préservant exactement la géométrie des 4 parcelles intérieures `2-2-3-3` de `v6.4`).

---

## 3. Alignement des 4 corollaires mécaniques

1. **Duel Mammifère (`M`, `INV-20`)** : *Territoire tenu* interdit à toute machine mobile d’**entrer** sur sa parcelle ou de la **quitter** pour avancer. En particulier, parer ou piéger une frappe `Devant (+ avancée)` sur la destination `p+1` portant le Duel retourne aussitôt le Duel sur *Territoire tenu* et stoppe net l’avancée de la machine.
2. **`G7` Le Tapir** : un Bourbier sur une Route Forestière annule la 1re machine dont la frappe (`Devant` ou `Derrière`) ou l’avancée franchit cette Route : **ni frappe, ni avancée, 0 jeton Rouge**, puis le bonus Face 2 (`Refroidir`, sinon `Reculer`) s’applique une seule fois.
3. **`R7` Le Curupira** : conservé sans bride additionnelle : sur son rang, `Devant (+ avancée)` devient `Derrière + Reculer d’1 parcelle` ; `Derrière` reste `Derrière` (immobile) ; `Sur place` ne gagne jamais de jeton Rouge.
4. **`G12` L’Ibijau & `G5` L’Iguane vert** : textes, témoins et heuristiques alignés sur la réglette atomique `1/4 Devant (+ avancée) · 2/5 Sur place · 3/6 Derrière`, avec zéro vestige lexical de l’ancienne double frappe.
