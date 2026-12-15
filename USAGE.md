# Commandes courantes (`amazonia-sim-lab`)

## 1. Validation qualité complète (6 portes)

    uv run python verify_lot.py

## 2. Certification complète du Référentiel d'évaluation (10 portes, Double Horizon, 197 paires miroirs, échelle B0..B4, coordination & 7 doctrines)

    uv run python -m campaigns.referentiel

## 3. Banc modulaire A/B des 30 tuiles et 15 frontières (Étape 5)

    uv run python -m campaigns.modular_tiles --protocol SOLO_ISOLATED --tiles G1,R1,M1
    uv run python -m campaigns.modular_tiles --protocol LEAVE_ONE_OUT --tiles G1,R1,M1
    uv run python -m campaigns.modular_tiles --protocol FRONTIER_2X2 --pair M_R

## 4. Tir étalon rapide des 4 niveaux de difficulté

    uv run python -m campaigns.run_etalon_4_difficultes
