# Contrôle des bots

Les bots vieillissent à chaque règle modifiée. `scripts/labo.py controle` lit un banc commun et rend un feu vert ou une alerte par épreuve.

```bash
# Sur le dernier banc à jour du registre
uv run python scripts/labo.py controle
# Sur un banc précis
uv run python scripts/labo.py controle --source tir-banc-v4-fusion-rc5
uv run python scripts/labo.py controle --fichier data/digests/banc_fusion_rc5.json
```

S'il n'y a pas de banc à jour, il faut en jouer un : `scripts/tir.py demander banc-NOM -- banc --taille complet` (18 minutes sur GitHub).

## Seuils d'alerte

Le code lit ce tableau : changer un seuil ne demande aucune ligne de code. Ces seuils sont proposés ; ils sont à revoir après le premier changement de règle.

| Épreuve | Alerte si | Seuil | Code |
| --- | --- | --- | --- |
| Bot attentif moins joueur familial | moins de | 8 arbres | `attentif_moins_familial` |
| Écart entre bot attentif et bot expert | plus de | 3 arbres | `ecart_attentif_expert` |
| Tuile la moins bâtie, chez celui des deux bons bots qui la bâtit le plus | moins de | 20 % des parties | `tuile_la_moins_batie` |
| Première pose : regret du bot attentif, moins celui du hasard | plus de | 0 arbre | `regret_attentif_moins_hasard` |

Ce que chaque épreuve surveille :

- **Bot attentif moins joueur familial.** Un bot « attentif » qui ne fait guère mieux qu'un joueur familial ne bâtit plus : c'était le cas avant son recalage (3,4 arbres d'écart).
- **Écart entre bot attentif et bot expert.** Les deux familles servent de contre-épreuve l'une à l'autre. Si l'une décroche, ses mesures ne valent plus.
- **Tuile la moins bâtie.** Une tuile que ni l'un ni l'autre ne bâtit ne peut pas être mesurée.
- **Première pose.** Un bot qui pose moins bien que le hasard a un défaut de construction. Sur 911 cas, l'écart avec le hasard reste souvent dans la marge : lis l'intervalle.

Le contrôle dit aussi si le banc a joué le même jeu que la référence (parties témoins du moteur).

## Après un changement de règle

1. Mesurer la règle seule, bots inchangés (guide méthodologique, section 6).
2. Jouer un banc complet et lancer `controle`.
3. Une alerte : recoder le bot concerné, en gardant l'ancienne version sous un autre nom le temps de comparer (`comparer --reference-bot ANCIEN --variante-bot NOUVEAU`).
4. Consigner l'essai dans `docs/JOURNAL_DES_BOTS.md`, réussi ou non.
5. Mettre à jour `docs/ANGLES_MORTS_DES_BOTS.md`.

Ces documents disent comment vérifier un bot, jamais comment jouer : sinon toutes les IA recoderaient le même.
