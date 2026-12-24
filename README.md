# Registre des mesures

Cette branche est le sommaire de toutes les mesures du simulateur. Le code l'écrit ; personne ne la modifie à la main.

- `SOMMAIRE.md` : toutes les mesures, les plus récentes d'abord, avec leur état.
- `fiches/` : une ligne par mesure (question, résultat, marge, taille, version du jeu).
- `resultats/` : le fichier complet de chaque calcul, auquel chaque fiche renvoie.

Rien n'est jamais réécrit : une mesure périmée reste, datée. Son état (à jour, à rejouer, historique) se calcule à la lecture.

Pour interroger le registre depuis le dépôt : `uv run python scripts/labo.py consulter Tambour`.
