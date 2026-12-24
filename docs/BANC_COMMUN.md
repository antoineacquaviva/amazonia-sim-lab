# Banc commun : comparer deux versions du simulateur

> Pour toutes les IA et pour l'auteur. But : que deux branches du dépôt soient mesurées exactement de la même façon, afin que celui qui les fusionne dispose d'une comparaison chiffrée.

## Ce que mesure le banc

Sur les mêmes tables et les mêmes tirages, quelle que soit la branche :

1. **Parties témoins.** Les 591 parties de référence du moteur sont-elles rejouées à l'identique ? Si oui, la branche joue le même jeu. Les parties d'un bot que la branche n'a pas sont comptées à part (« non rejouées »), pas comme des différences.
2. **Échelle.** Score officiel de chaque niveau de bot (B0 à B5), fins anticipées, tuiles bâties par partie, débit.
3. **Tuiles.** Part des parties où chaque tuile est bâtie, par niveau.
4. **Épreuve de la première pose.** Regret de chaque bot : ce que la meilleure pose aurait rapporté de plus. Il est donné entre un plancher et un plafond, avec le nombre de sièges retenus par taille de table.

Le banc n'a pas de budget de temps. Ses tailles sont fixes, pour que deux branches jouent exactement les mêmes parties : `essai` (30 s, pour vérifier que tout tourne ; c'est la taille par défaut), `court`, `complet` (394 parties par niveau, 800 positions).

**Version du banc : 4** (23 déc. 2026, après relecture indépendante). Deux résultats ne se comparent que s'ils viennent de la même version ; la commande de comparaison le vérifie. Si tu as copié les fichiers du banc avant cette version, copie-les de nouveau. À la taille `complet`, le banc dure une vingtaine de minutes sur quatre cœurs.

Ce que la version 4 corrige :

- les départs mêlent les deux difficultés à chaque taille de table dès le début de la liste (les tailles `essai` et `court` confondaient taille et difficulté) ;
- l'épreuve interroge les bots avec la vue exacte du moment de la pose, écarte les positions situées après une fin anticipée, et compte une tuile à égalité avec la meilleure pose parmi les meilleures ;
- le regret est donné entre deux bornes, et le résultat dit combien de sièges ont été retenus ;
- l'empreinte du code couvre aussi le catalogue des tuiles ; les deux bornes du panel jouent avec leur réglage de table ;
- la comparaison refuse deux épreuves aux réglages différents, signale un niveau présent d'un seul côté et dit quand les deux côtés n'ont pas retenu les mêmes cas.

Les versions 1 à 3 ne doivent plus servir pour l'épreuve. L'échelle des niveaux des versions 2 et 3 à la taille `complet` reste une bonne mesure, mais elle ne se compare pas, partie par partie, à celle de la version 4.

## Le lancer sur une branche

Le banc tient en cinq fichiers qui ne dépendent que du moteur et des bots. Sur une branche qui ne les a pas, on les copie d'abord, sans rien modifier d'autre :

```bash
git fetch origin main
git checkout origin/main -- campaigns/banc_commun.py campaigns/competence.py \
    campaigns/temoins.py scripts/banc.py tests/temoins_rc5.json
python3 scripts/banc.py tirer
python3 scripts/banc.py tirer --taille complet --etiquette NOM-DE-LA-BRANCHE --workers 8 --sortie banc_NOM-DE-LA-BRANCHE.json
```

Garde le fichier `banc_….json` : c'est lui qu'on compare. La taille `complet` demande une machine de calcul (VM, ou tir à la demande : `scripts/labo.py approfondir banc-NOM -- banc --taille complet`).

## Comparer deux résultats

```bash
python3 scripts/banc.py comparer banc_A.json banc_B.json
```

La sortie donne, niveau par niveau, le score de A, celui de B et l'écart B moins A avec sa marge d'erreur. Les deux bancs ayant joué les mêmes parties, cet écart est mesuré partie par partie : il est beaucoup plus précis que la différence de deux moyennes. Elle liste aussi les tuiles bâties nettement plus souvent d'un côté, et le regret à la première pose.

## Lire le résultat avec prudence

- Le banc compare des bots, pas des règles : si la ligne « parties témoins » annonce un jeu différent, la comparaison des scores ne veut plus rien dire.
- Un score plus haut n'est pas toujours un bot meilleur au sens voulu. Les niveaux du banc jouent avec la convention d'appariement commune aux bots (le joueur libre le mieux placé rejoint celui qui a ouvert seul une tuile), qui n'est pas une règle du jeu. Les profils `B3_SANS_APPARIEMENT` et `B4_SANS_APPARIEMENT` jouent sans elle.
- L'épreuve fait jouer la suite des parties par le B3 de la branche mesurée. Deux branches dont le B3 diffère n'ont donc pas tout à fait le même barème.
- L'épreuve ne retient qu'une partie des sièges : ceux dont la vue se retrouve assez souvent parmi les tirages rejoués. Les grandes tables et les tours chargés d'événements publics sont sous-représentés. Ses chiffres décrivent surtout des situations calmes.
- Le regret affiché en premier est un plancher : la « meilleure pose » est estimée, et celle qu'on retient est en moyenne un peu moins bonne que la vraie. L'écart de regret entre deux bots, lui, est sans biais.
- Le banc ne remplace pas la campagne propre à chaque branche : il donne le socle commun.
