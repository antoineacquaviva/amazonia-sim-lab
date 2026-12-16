# Commandes courantes (`amazonia-sim-lab`)

## 1. Validation qualité complète (7 portes)

    uv run python verify_lot.py

## 2. Certification complète du Référentiel d'évaluation (10 portes, Double Horizon, 197 paires miroirs, échelle B0..B4, coordination & 7 doctrines)

    uv run python -m campaigns.referentiel

## 3. Banc modulaire A/B des 30 tuiles et 15 frontières (Étape 5)

    uv run python -m campaigns.modular_tiles --protocol SOLO_ISOLATED --tiles G1,R1,M1
    uv run python -m campaigns.modular_tiles --protocol LEAVE_ONE_OUT --tiles G1,R1,M1
    uv run python -m campaigns.modular_tiles --protocol FRONTIER_2X2 --pair M_R

## 4. Tir étalon rapide des 4 niveaux de difficulté

    uv run python -m campaigns.run_etalon_4_difficultes

## 5. Passe 3B — Scanner hybride des 71 profils & 85 duels (Sandbox -> VM PyPy)

Test rapide en sandbox (8 paires chirales, 1 répétition, isolé dans `.tmp_runs/scanner_fast/`) :

    uv run python -m campaigns.scanner_temps_3b --fast
    uv run python scripts/build_studio_v9.py
    uv run python verify_lot.py
    uv run python -m campaigns.referentiel --fast --assert-gates

Tir massif complet sur la VM PyPy (`amazonia-vm`, 394 tables × 3 répétitions + mise à jour Studio) :

    ./scripts/run_scanner_3b_vm.sh
