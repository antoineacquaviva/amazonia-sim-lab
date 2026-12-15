# STATUS.md — État d'avancement `amazonia-sim-lab`

## Statut courant : `COEUR_V9_ETAPE4_SCELLE` (15 décembre 2026)

- **Branche `main` refondue et épurée** sur le Cœur définitif d'*Amazonia : Dernier Rempart* (l'ancien socle V9.0 est intégralement archivé sur `origin/archive/socle-v9-0`).
- **Deux livrables normatifs scellés :**
  - `docs/sources_v9/livret_regles_coeur.md` (Sections 1 à 7 + 5 règles *Board Game Arena*, zéro sous-clause restrictive d'équilibrage).
  - `docs/sources_v9/contrat_moteur_coeur.md` (états, invariants, 8 verbes du Cœur + 2 verbes tuiles, automatismes `0 clic`).
- **Prochaine étape :** Étape 5 — Chantier de conception et d'équilibrage des **30 tuiles** (15 Gardiens à double déclencheur incluant le déclencheur naturel du Gouverneur, 10 Rêves, 5 Nids).

## Repères étalons certifiés (10 416 parties, 394 tables, 0 défaut)
- **Découverte** (Face 1 `2-2-2-2-3`, pos. `1-2`) : **64,06 %** étalon (`60,15 %` blanc · `2,86` arrêts BGA/tour)
- **Normal** (Face 1 `2-2-2-2-3`, pos. `2-3`) : **59,06 %** étalon (`54,83 %` blanc · `3,05` arrêts BGA/tour)
- **Tendu** (Face 2 `1-1-3-3-3`, pos. `1-2`) : **61,23 %** étalon (`56,11 %` blanc · `2,65` arrêts BGA/tour)
- **Expert** (Face 2 `1-1-3-3-3`, pos. `2-3`) : **53,79 %** étalon (`47,50 %` blanc · `2,91` arrêts BGA/tour)
- **15 Gardiens à double déclencheur (6 cases, Normal Étalon)** : **58,74 %** (`10,41` tuiles bâties · `0,72 pt` amplitude Peuples · `3,64` arrêts BGA/tour)

## Consolidation pré-Étape 5 (15 décembre 2026)
- **Branches GitHub nettoyées** : branche unique `main` active + 5 étiquettes d'archive permanentes (`archive-*`).
- **Hooks modulaires Étape 5 (`engine/tiles.py`)** : 4 fenêtres (`GARDIEN_TRIGGER`, `REVE_ETOUFFE`, `REVE_GLISSE`, `NID_ECLOSION`), effets continus, choix forcés à `0 clic` et Double Horizon au Tour 7.
- **Bots optimisés (`bots/agents.py`)** : lecture locale des Gardiens, choix de cadence des doubles déclencheurs, accompagnement Rêves/Tambour (*Sommeil du Patron*), échelon `B1_5_OCCASIONNEL`, anticipation `B3/B4` normalisée par arbre et évaluateur universel d'options de tuiles, invariance stricte par Peuple (asymétrie chirale `0,000 pt`).
- **Référentiel complet 10/10 portes (`campaigns/referentiel.py`) & Banc modulaire A/B (`campaigns/modular_tiles.py`)** opérationnels sur `main`.
