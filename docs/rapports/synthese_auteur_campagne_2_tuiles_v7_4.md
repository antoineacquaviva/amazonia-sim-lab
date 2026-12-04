# Synthèse auteur — Campagne 2/3 : les 30 tuiles v7.0 face au Cœur v7.4

> 197 240 parties simulées (bot B2, 197 assises de 3 à 6 joueurs, règles V7_4_UNIFIED : Charge systématique, rappel payant, Le Patron, Sommeil par inhalation au rang 1, Éveil de la Forêt, attaque bonus au meilleur de 2 dés, Curupira « Glisser ou Altérer », réglette PROFIL_A_V7). Le texte des 30 tuiles n'a pas été modifié : on mesure, on ne retouche pas.
> Chiffres détaillés : [annexe_campagne_2_tuiles_v7_4.md](annexe_campagne_2_tuiles_v7_4.md) · rapports automatiques `rapport_campagne_2_tuiles_v7_4__0[1-5]_*.md` · journal : [journal_campagne_2_tuiles_v7_4.md](journal_campagne_2_tuiles_v7_4.md).

## Comment lire ce document

- **Forêt sauvée** : part des arbres encore debout à la fin, en points (1 point = 1 % de la forêt de départ).
- **Seule** : ce que la tuile apporte quand c'est la seule tuile active de la table (toutes les autres sont « à blanc »).
- **En jeu complet** : ce qu'on perd quand on retire *cette* tuile d'une table où toutes les autres sont actives. C'est la mesure qui compte pour le jeu réel.
- **Redondance** : écart entre les deux. Une tuile forte seule mais nulle en jeu complet fait un travail que d'autres font déjà.
- **Mauvaises parties** : moyenne des 20 % de parties les plus dures (le « plancher » ressenti par la table).
- Un effet est dit **net** quand il résiste à la correction pour comparaisons multiples (Holm sur 30 tuiles) ; sinon il est « tendance ».
- Repères : table toute à blanc = **70,4 %** de forêt sauvée (mauvaises parties 56,7 %) ; table toute active = **79,7 %** (mauvaises parties 66,8 %). Les 30 tuiles valent donc ensemble **+9,3 points**, et **+10 points** sur les mauvaises parties.

> [!IMPORTANT]
> Le bot B2 joue « raisonnablement » mais pas parfaitement. Une tuile négative peut être une tuile mal jouée par le bot autant qu'une tuile mal conçue. Les verdicts REFONDRE / REMPLACER doivent être confirmés à la table.

## 1. Ce que le Cœur v7.4 a changé pour les tuiles (vue d'ensemble)

1. **Le Cœur v7.4 est plus dur.** Sans aucune tuile, la forêt sauvée passe de 80,6 % (référence v7.0) à 70,4 %. Conséquence : presque toutes les tuiles valent plus *seules* qu'en v7.0 (somme des apports seuls : +69 points contre +15 en v7.0).
2. **Mais le set est très redondant.** Additionnés tuile par tuile, les apports seuls font ~+69 points ; ensemble, les 30 tuiles n'en font que +9. Chaque moteur testé seul rend 3 à 5 fois moins que la somme de ses tuiles : les tuiles tirent presque toutes sur le même levier (« sauver des arbres maintenant ») et se marchent dessus.
3. **Les gagnants du Cœur v7.4 sont les Rêves et l'Altération** : Curupira (R7), Boiúna (R8), Matinta (R9), Contreforts (R2), Pirogue (R4), Serpent Corail (G10), Iguane (G5), Boto (G8). Le Sommeil par inhalation et l'option Altérer du Curupira leur ont donné du poids.
4. **Les perdants sont les Gardiens de posture et de duel** (Jaguar G1, Anaconda G2, Atèle G3, Ara G4, Tapir G7) et deux tuiles Rêve-Insecte (Tucandeira R6, Lucioles R10) : leur apport en jeu complet est passé de légèrement positif à légèrement négatif. La Charge systématique et la posture Debout native du Cœur font déjà une partie de leur travail.
5. **Le Sommeil n'existe que par les tuiles** : 0 % de fins Sommeil sur table à blanc, 9 % avec toutes les tuiles. À lui seul, la Pirogue (R4) ajoute +16 points de fins Sommeil.
6. **Beaucoup de Gardiens éteignent l'Éveil** : avec tout le set, l'Éveil tombe de 26,7 % à 22,4 % des fins. Toucan (−10,5 pts d'Éveil), Lucioles (−10,7), Ciel à deux eaux (−11,4), Anaconda (−9,5), Serpent Corail (−7,7) déplacent des fins Éveil vers le Tour 8, souvent sans gain de forêt.
7. **Le Patron démonte ~1,9 tuile par partie**, presque toutes aux Tours 1 et 2 (Rêves 0,9 · Gardiens 0,7 · Nids 0,3) : d'où plus d'une construction par partie pour la plupart des tuiles. Il ne démonte un Rêve déjà au rang 1 que 0,06 fois par partie en moyenne.
8. **Aucune paire de lisière ne crée de vraie synergie** : sur les 15 duos, aucun bonus d'association n'est net. Les seules tendances sont des *chevauchements* (les deux tuiles se gênent).

## 2. Fiches des 30 tuiles

Format : *seule / en jeu complet* (points de forêt) · effet sur les mauvaises parties en jeu complet · fins · vie de la tuile (constructions, activations par partie, part « tremplin » = tuile envoyée en Repousse sans avoir jamais servi) · partenaire de lisière · comparaison v7.0.

### Gardiens Mammifères (M)

**G1 — Le Jaguar** · +0,5 / −0,3 (tendance) · mauvaises parties −0,4 · Éveil −6 pts au profit du Tour 8 · 1,7 activation/partie, 21 % de ses Repousses sont des tremplins · avec l'Anaconda (G2) : rien.
Forces : simple, lisible. Faiblesses : quand on peut poser le Croc, le bot le pose toujours (100 %) : pas de vrai choix ; l'effet « Défenseurs finissent debout » double la posture native du Cœur. v7.0 → v7.4 : a perdu son petit apport positif. **Verdict : RENFORCER.**

**G3 — L'Atèle** · +0,1 / **−0,7 (net)** · mauvaises parties −0,7 · Tour 8 +3,5 pts · 0,8 activation/partie, **77 % de passage en Repousse dont 54 % sans avoir servi** : c'est la tuile « tremplin » type, construite pour son verso. Avec l'Ara (G4) : rien de notable.
v7.0 → v7.4 : de +0,3 à −0,7. **Verdict : REFONDRE.**

**G7 — Le Tapir** (Twist fort) · +0,4 / −0,5 (tendance) · Éveil −6 pts · 3 activations/partie mais choix toujours identiques (route gardée, duel déplacé à 100 % vers la même option) · avec la Vision (R3) : rien.
Un Twist fort qui ne change ni la forêt ni les choix. Déjà négatif en v7.0. **Verdict : REFONDRE.**

**G8 — Le Boto** · +2,7 / **+0,6 (net)** · mauvaises parties **+1,2** · Sommeil **+7 pts** · 3,8 activations/partie, quasi jamais tremplin · avec le Curupira (R7) : légère tendance positive sur fond neutre, rien sur fond actif. Choix de glissement varié (1, 2 ou 3 cases).
Bon pont Gardien → Sommeil, a gagné en v7.4 (de 0 à +0,6). **Verdict : GARDER.**

**G13 — Le Singe-Capucin** (Twist léger) · +1,4 / −0,4 (tendance) · Éveil −6 pts, Sommeil −3 pts · **5,1 activations/partie** (une des tuiles les plus actives) pour aucun gain · choisit le Dépôt 77 % du temps · avec la Castanheira (M1) : rien.
Beaucoup de manipulations, aucun effet mesurable : bruit de table. **Verdict : REFONDRE.**

### Gardiens Reptiles (R)

**G2 — L'Anaconda vert** (Twist fort) · −0,2 / −0,3 (ni l'un ni l'autre net) · **Éveil −9,5 pts** · 33 % de ses Repousses sont des tremplins · avec le Jaguar : rien.
Ne sauve aucun arbre, seul ou en groupe, et retire des fins Éveil. v7.0 → v7.4 : de +0,2 à −0,3. **Verdict : REMPLACER.**

**G5 — L'Iguane vert** · **+6,4 / +1,9 (net)** · mauvaises parties **+2,9** · **Éveil +4,5 pts** (une des rares tuiles qui nourrit l'Éveil) · 4,3 activations/partie, jamais tremplin · avec le Toucan (G6) : ils se recouvrent (−1,1 sur fond neutre).
Pilier ; très fort seul (×2,5 depuis v7.0). **Verdict : GARDER** (surveiller sa puissance seule).

**G9 — Le Caïman noir** · +2,9 / 0,0 · mauvaises parties +0,8 (tendance) · 3,7 activations/partie · avec la Pirogue (R4) : chevauchement en jeu complet (−0,8).
Bon seul, inutile dans le groupe : refroidir / reculer / poser le Croc, d'autres le font déjà. **Verdict : SIMPLIFIER** (lui donner un rôle propre).

**G10 — Le Serpent Corail** (Twist léger) · **+8,0 / +2,9 (net, n°1 du set)** · mauvaises parties **+3,8** · Tour 8 +9,6 pts, Éveil −7,7 pts · 5,2 activations/partie · avec la Boiúna (R8) : légers chevauchements.
La tuile la plus forte du jeu, seule comme en groupe. Risque de « tuile obligatoire ». **Verdict : GARDER** (à surveiller ; ne pas la renforcer).

**G14 — Le Téju** · +1,8 / **−2,0 (net, pire du set)** · mauvaises parties **−1,7** · 3,4 activations/partie · avec l'Entonnoir (M2) : se gênent (−1,3 fond neutre, −0,7 fond actif).
Retirer le Téju améliore la partie. Déjà négatif en v7.0 (−1,1), aggravé. **Verdict : REMPLACER.**

### Gardiens Oiseaux (O)

**G4 — L'Ara rouge** (Twist léger) · +1,1 / −0,4 (tendance) · Éveil −6,7 pts · 2,8 activations/partie · branche « Relever » choisie 4 % du temps seulement (Redresser 70 %, retourner le Duel 26 %) · avec l'Atèle : rien.
Trois modes, dont un mort. v7.0 → v7.4 : de +0,5 à −0,4. **Verdict : SIMPLIFIER.**

**G6 — Le Toucan toco** · +2,6 / +0,1 · **Tour 8 +12 pts, Éveil −10,5 pts** (le plus gros « éteigneur » d'Éveil) · Refroidir 83 % / Reculer 17 % · chevauche l'Iguane.
Utile seul, transparent en groupe, et pousse vers les fins longues. **Verdict : REFONDRE.**

**G11 — Le Martin-pêcheur** · +0,7 / +0,1 · fins inchangées · 2,3 activations/partie, 71 % de passage en Repousse · cible un Défenseur 98 % du temps (passe rarement).
Tuile neutre, ni nuisible ni utile. **Verdict : RENFORCER.**

**G12 — L'Ibijau** (Twist fort) · +2,9 / +0,2 · mauvaises parties +1,2 (tendance) · Éveil −5,9 pts · **construite dans seulement 58 % des parties où elle est présente** (la moins construite du set) · avec la Matinta (R9) : rien.
Gagne beaucoup seule depuis v7.0 (de 0 à +2,9) mais reste trop peu posée. **Verdict : SIMPLIFIER** (rendre sa pose plus accessible).

**G15 — Le Colibri** · +1,4 / **+0,4 (net)** · mauvaises parties **+0,6 (net)** · Sommeil −2,7 pts · 19 % de tremplins · avec le Bivouac (M3) : rien.
Petit mais fiable, choix variés (où prendre l'Insecte). **Verdict : GARDER.**

### Rêves Humains (H)

**R1 — La Liane des Esprits** · +2,4 / −0,1 · Sommeil +4 pts, Éveil −7 pts · 4 activations/partie · avec les Contreforts (R2) : chevauchement en jeu complet (−0,9).
Fait la même chose que R2, en moins bien. **Verdict : SIMPLIFIER** (la différencier de R2).

**R3 — La Vision du Chamane-Jaguar** · +1,1 / **+0,8 (net)** · Sommeil +6,4 pts · aucune redondance (vaut presque autant seule qu'en groupe, cas unique du set) · stable depuis v7.0.
**Verdict : GARDER.**

**R4 — La Pirogue-Anaconda des ancêtres** (Twist fort) · **+3,8 / +1,2 (net)** · mauvaises parties **+1,5** · **Sommeil +16 pts** : c'est le moteur du Sommeil · Poussée 85 % / Remontée 15 %.
A gagné en v7.4 (de +0,5 à +1,2). **Verdict : GARDER.**

**R5 — Le Ciel à deux eaux** (Twist léger) · −0,3 / −0,5 (tendance) · mauvaises parties −1,0 · **Éveil −11,4 pts** (Sommeil +6,6, Tour 8 +4,8).
Négative seule et en groupe, déjà en v7.0. **Verdict : REMPLACER.**

**R6 — Le Rite de la Tucandeira** · +1,4 / −0,2 · Éveil −3 pts · défausse toujours la même chose (100 %).
v7.0 → v7.4 : de +0,7 à −0,2. **Verdict : RENFORCER.**

### Rêves Entités (E)

**R2 — Les Contreforts de la Samaúma** (Twist léger) · **+3,8 / +1,1 (net)** · mauvaises parties +1,1 · Sommeil +2,8 pts · 4,5 activations/partie, choix de glissement variés.
A gagné en v7.4 (de 0 à +1,1). **Verdict : GARDER.**

**R7 — Le Curupira** (loi) · **+5,0 / +2,5 (net, n°2)** · mauvaises parties **+3,6** · Tour 8 −7,6 pts, Sommeil +4,7 · **Altérer choisi 94 %** : le choix « Glisser ou Altérer » introduit en v7.4 n'en est pas vraiment un.
Très forte et utile, mais un faux choix. **Verdict : SIMPLIFIER** (garder la force, revoir le choix).

**R8 — La Boiúna** (loi) · **+3,4 / +1,4 (net)** · mauvaises parties +1,8 · Sommeil +8,2 pts · **9,2 déclenchements par partie** (record, charge mentale) · **Altérer choisi 100 %** contre l'Écaille.
**Verdict : SIMPLIFIER** (supprimer la branche Écaille, alléger les déclenchements).

**R9 — La Matinta Pereira** · **+3,7 / +1,0 (net)** · mauvaises parties +0,9 · Sommeil +8,4 pts, Tour 8 −7 pts · choix de pré-glissement variés.
**Verdict : GARDER.**

**R10 — La Rivière des lucioles** (Twist fort) · +1,0 / −0,2 · mauvaises parties −1,0 (tendance) · Tour 8 +7,2, **Éveil −10,7 pts**.
v7.0 → v7.4 : de +0,8 à −0,2. **Verdict : REFONDRE.**

### Nids d'Insectes (I)

**M1 — La Castanheira** · +1,6 / −0,3 (tendance) · fins inchangées · 5 activations/partie · retourne le Duel en Territoire 100 % du temps (faux choix).
**Verdict : RENFORCER** (et retirer l'option jamais prise).

**M2 — L'Entonnoir des Fourmis-lions** (Twist léger) · **+3,5 / −0,5** : la plus redondante du set · 6,5 activations/partie, ne part jamais en Repousse · se gêne avec le Téju (G14).
**Verdict : REFONDRE** (en même temps que le Téju).

**M3 — Le Bivouac des Légionnaires** (Twist fort) · +1,8 / **−0,6 (net)** · ne part pratiquement jamais en Repousse (0,2 %) · Sommeil −2,3 pts.
**Verdict : REFONDRE.**

**M4 — Le Rucher des Mélipones** · +0,5 / **−0,7 (net)** · passe son effet 31 % du temps.
**Verdict : REFONDRE.**

**M5 — La Souche-lanterne** · **+3,8 / +0,4** (tendance) · mauvaises parties +1,0 (tendance) · très redondante mais restant positive.
Seul Nid qui rapporte en jeu complet. **Verdict : GARDER.**

### Tableau récapitulatif

| Verdict | Tuiles |
|---|---|
| **GARDER** (9) | G5 Iguane, G8 Boto, G10 Serpent Corail, G15 Colibri, R2 Contreforts, R3 Vision, R4 Pirogue, R9 Matinta, M5 Souche-lanterne |
| **SIMPLIFIER** (6) | G4 Ara, G9 Caïman, G12 Ibijau, R1 Liane, R7 Curupira, R8 Boiúna |
| **RENFORCER** (4) | G1 Jaguar, G11 Martin-pêcheur, R6 Tucandeira, M1 Castanheira |
| **REFONDRE** (8) | G3 Atèle, G6 Toucan, G7 Tapir, G13 Capucin, R10 Lucioles, M2 Entonnoir, M3 Bivouac, M4 Rucher |
| **REMPLACER** (3) | G2 Anaconda, G14 Téju, R5 Ciel à deux eaux |

## 3. Carte des moteurs

Un « moteur » est une famille de tuiles qui travaillent ensemble. On mesure : le moteur seul sur table à blanc, et ce qu'on perd en le retirant du jeu complet.

| Moteur | Tuiles | Seul | Retiré du jeu complet | Lecture |
|---|---|---:|---:|---|
| **Altération & lois** | G10 G12 R7 R8 | +6,0 | **−2,6** (mauvaises parties −2,9) | **Viable, le plus rentable** |
| **Sommeil & Rêves** | G8 R1–R6 R9 R10 | +5,1 | **−2,5** (mauvaises parties −2,6) | **Viable** |
| Leviers de Rêve (rôle) | G8 R1–R5 R8–R10 | +5,6 | −3,1 | Viable |
| Thermique / Piège / Croc (large) | 16 tuiles | +7,7 | −2,9 | Viable mais porté par G5/G10 |
| Alliances (rôle) | G5 G6 G8 R6 R7 M4 | +5,2 | −1,5 | Viable |
| Passerelles d'horloge (rôle) | G9 G10 G13 G15 | +4,3 | −1,2 | Viable |
| Vigie & posture (large) | 14 tuiles | +5,5 | −1,3 | Moyen |
| Chamanes (Tambour & Chant) | G9 G11 R1–R6 M4 | +4,3 | −0,8 | Faible |
| **Duel, terrain & thermique** | G1 G2 G5 G6 G9 | +3,4 | ≈ 0 | **Orphelin** (rien ne dépend de lui) |
| **Posture, vigie & redéploiement** | G3 G4 G7 G11 | +0,9 | **+0,6 (le jeu va mieux sans)** | **Orphelin, nuisible** |
| **Essaim & Nids** | G13–G15 M1–M5 | +3,8 | **+0,8 (le jeu va mieux sans)** | **Orphelin, nuisible** |
| **Twists forts** (rôle) | G2 G7 G12 R4 R10 M3 | +3,2 | ≈ 0 | **Les 6 Twists forts ne pèsent rien ensemble** |

À retenir : deux moteurs portent le jeu (Altération et Sommeil). Le moteur Insectes et le moteur Posture/Redéploiement sont **orphelins** : leurs tuiles s'activent beaucoup mais n'apportent rien au groupe. Les Insectes sont pourtant l'identité d'un Peuple entier.

## 4. Combinaisons qui marchent, combinaisons qui s'annulent

- **Aucune association n'est significativement « plus que la somme »** sur les 15 duos de lisière (fond neutre comme fond actif). Le set manque de vraies combinaisons.
- Tendances de **chevauchement** (les deux tuiles font la même chose) :
  - Téju (G14) + Entonnoir (M2) : −1,3 pt sur fond neutre, −0,7 sur fond actif — les deux posent Croc/Écaille via les Insectes.
  - Iguane (G5) + Toucan (G6) : −1,1 pt sur fond neutre.
  - Liane (R1) + Contreforts (R2) : −0,9 pt en jeu complet.
  - Caïman (G9) + Pirogue (R4) : −0,8 pt en jeu complet.
  - Lucioles (R10) + Souche-lanterne (M5) : −0,6 pt en jeu complet.
- Seules tendances positives (non nettes) : Boto (G8) + Curupira (R7) sur fond neutre (+0,5), Atèle (G3) + Ara (G4) en jeu complet (+0,4).
- Faux choix détectés (une option prise ≥ 90 % du temps) : Boiúna Altérer 100 %, Curupira Altérer 94 %, Jaguar Croc 100 %, Castanheira Retourner 100 %, Tucandeira défausse unique. Options quasi mortes : Ara « Relever » 4 %, Pirogue « Remontée » 15 %, Toucan « Reculer » 17 %.

> [!NOTE]
> Chaque tuile n'a qu'**un seul** partenaire de lisière dans le plan 2×2 (15 lisières = 30 tuiles). Les « meilleurs et pires partenaires » au-delà de ce duo se lisent dans les moteurs, pas dans les carrés.

## 5. Équilibre des rôles par Peuple

Somme des apports en jeu complet des 5 tuiles de chaque Peuple (et seules) :

| Peuple | Tuiles | En jeu complet | Seules | Lecture |
|---|---|---:|---:|---|
| **Entités (E)** | R2 R7 R8 R9 R10 | **+5,9** | +16,8 | Peuple le plus fort ; 4 tuiles sur 5 positives, R10 à reprendre |
| **Reptiles (R)** | G2 G5 G9 G10 G14 | +2,6 | +19,0 | Fort mais polarisé : G10 et G5 portent, G14 et G2 freinent |
| **Humains (H)** | R1 R3 R4 R5 R6 | +1,3 | +8,4 | Porté par R4/R3 ; R5 nuisible |
| **Oiseaux (O)** | G4 G6 G11 G12 G15 | +0,3 | +8,7 | Peuple « transparent » : beaucoup d'actions, peu d'effet |
| **Mammifères (M)** | G1 G3 G7 G8 G13 | −1,2 | +5,0 | Seul G8 rapporte ; le reste a été absorbé par le Cœur v7.4 |
| **Insectes (I)** | M1–M5 | **−1,6** | +11,2 | Bons seuls, nuisibles ensemble : forte cannibalisation interne |

Les rôles d'**Éveil** sont mal servis : seul l'Iguane (G5) augmente nettement les fins Éveil ; quinze tuiles les réduisent nettement. Les rôles de **Sommeil** sont concentrés chez Humains et Entités (R4, R8, R9, G8, R3).

## 6. Dix pistes de refonte du set, classées par impact attendu

1. **Refondre le moteur Insectes (M1–M5, G13, G14) comme un vrai moteur collectif** : aujourd'hui chaque Nid est bon seul mais le groupe est négatif. Donner aux Nids un effet qui *grandit avec le nombre d'Insectes en jeu* plutôt que cinq effets Croc/Écaille/Duel qui se doublonnent ; remplacer le Téju (G14) par un Gardien qui consomme les Insectes au lieu de produire la même chose que l'Entonnoir. *Impact attendu : +2 à +3 points en jeu complet, identité du Peuple Insectes restaurée.*
2. **Créer des tuiles d'Éveil** : remplacer l'Anaconda (G2) et le Ciel à deux eaux (R5) par des tuiles qui aident à garder le marqueur de Tour droit ou à mettre des Gardiens en piste. Les trois fins sont aujourd'hui déséquilibrées par les tuiles elles-mêmes (Éveil −4 pts avec le set complet). *Impact : rééquilibrage des fins, +1 à +2 points.*
3. **Différencier les Gardiens de posture (G1, G3, G4, G7, G11) de la posture native du Cœur v7.4** : leur effet « Défenseurs debout / relever / redéployer » double la règle. Leur donner une conséquence propre (par ex. un bonus quand une parade *échoue*, ou une action hors combat). *Impact : récupérer +1 à +2 points perdus depuis v7.0.*
4. **Supprimer les faux choix** : Boiúna (Altérer seul), Curupira (rendre Glisser attractif ou supprimer l'option), Castanheira, Jaguar, Tucandeira, Ara (supprimer « Relever »). *Impact : −10 à −20 % de lecture de texte, aucune perte de puissance.*
5. **Alléger la Boiúna (R8)** : 9 déclenchements par partie, record du set. Un déclenchement par tour au plus. *Impact : charge mentale nettement réduite.*
6. **Donner du sens aux Twists forts** : les six (G2, G7, G12, R4, R10, M3) ne pèsent rien ensemble. Garder R4 (moteur du Sommeil), refondre G7, R10, M3 autour d'un vrai retournement de situation lisible. *Impact : variété perçue des assises.*
7. **Casser les doublons de la réglette** : Liane (R1) et Contreforts (R2), Caïman (G9) et Pirogue (R4) font la même chose. Réorienter R1 vers le Rang des machines plutôt que vers le glissement de Rêve, et G9 vers le Tambour. *Impact : +0,5 à +1 point, plus de combinaisons.*
8. **Rendre la pose de l'Ibijau (G12) accessible** : construite dans seulement 58 % des parties où elle est présente alors qu'elle vaut +2,9 seule. *Impact : +0,5 point et un Twist fort enfin joué.*
9. **Supprimer le statut de « tuile tremplin »** : l'Atèle (G3) part en Repousse sans avoir servi dans 54 % des cas, l'Anaconda dans 33 %. Lier le verso Repousse à au moins une activation du recto, ou donner à ces tuiles un effet de construction immédiat. *Impact : cohérence construction → effet → Repousse.*
10. **Surveiller les deux piliers (Serpent Corail G10, Curupira R7) sans les toucher pour l'instant** : à eux deux, +5,5 points en jeu complet et +7,4 points sur les mauvaises parties. Toute refonte doit éviter de les rendre encore plus indispensables (pas de nouveaux partenaires d'Altération tant que les autres moteurs ne tiennent pas). *Impact : protège l'équilibre global.*

## 7. Limites

- Un seul bot (B2), heuristique : les tuiles riches en choix fins (Ara, Capucin, Tapir) sont peut-être sous-exploitées.
- La comparaison avec v7.0 s'appuie sur une référence locale plus petite (3 parties par assise et par variante) : les écarts de moins de 0,6 point y sont fragiles.
- Les démontages du Patron ne sont connus que par famille (Gardiens / Rêves / Nids), pas tuile par tuile.
- Le plan 2×2 ne teste que les 15 duos de lisière canoniques.
- Le tir a duré **4 h 23** au lieu des 45–75 min prévus (voir le journal) : le devis automatique a surestimé le débit des machines et ignoré le plafond de 6 machines simultanées.
