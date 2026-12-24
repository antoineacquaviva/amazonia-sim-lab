---
name: labo-amazonia
description: Mesurer une hypothèse de conception d'« Amazonia - Dernier Rempart » avec le simulateur amazonia-sim-lab (scripts/labo.py) avant de conseiller. À utiliser dès que l'auteur demande un avis de game design, l'effet d'une règle, la valeur d'une tuile, un équilibrage ou une comparaison de variantes.
---

# Labo Amazonia

La méthode est écrite une seule fois, pour toutes les IA : lis `docs/METHODE_LABO.md` à la racine du dépôt `antoineacquaviva/amazonia-sim-lab`, puis applique-la telle quelle.

Si le dépôt n'est pas dans la session, attache-le d'abord (branche `main`), puis `uv sync`.

Avant toute mesure, regarde si elle est déjà faite : `uv run python scripts/labo.py consulter MOT`. Pour savoir quelle commande répond à une question : `uv run python scripts/labo.py catalogue`. Réponds à la question posée, puis arrête-toi : n'ouvre pas de chantier de règle, sauf si l'auteur demande explicitement une mission de conception (`docs/GUIDE_METHODOLOGIQUE.md`). Pour la campagne du 24 décembre 2026, commence par `docs/LECTURE_CAMPAGNE_9ece71d.md`.

`scripts/labo.py` fournit les deux échelles : la loupe rapide et rejouable (`etude` / `rejouer`) et la balance multi-tables avec verdicts et instruments spécialisés (`comparer`, `tuile`, `examen`, `chance`, `synergies`, `apport`, `enjeux`, `usages`, `causes`, `epreuve`, `banc`, `pretir`), prolongées à distance par `scripts/tir.py` sous PyPy 3.11.
