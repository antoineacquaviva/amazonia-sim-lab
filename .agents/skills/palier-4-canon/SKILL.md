---
name: palier-4-canon
description: >-
  Évalue et calibre la sélection canonique des 30 tuiles v7.0 et des 3 profils de Réglette
  sur les 197 assises de 3 à 6 joueurs.
---

# Skill `palier-4-canon` — Calibration & Évaluation du Canon `v7.0` (`30` Emplacements & `197` Assises)

## Pré-requis d'Entrée
1. Vérifier dans `STATUS.md` que le socle `v7.0` et les 30 tuiles (`contracts/tiles_canon_v7_0.json`, statut `ACTIVE_VERIFIED`) sont scellés.
2. Exécuter `uv run python verify_lot.py` et confirmer 100 % au vert.

## Protocole de Calibration Multi-Tables (`N = 3..6`, `197` Assises)
1. **Châssis canonique `P5_12233`** : `1-2-2-3-3` (`11 × N` Arbres/Souches), départ décalé `BULLDOZER_P2_ABATTEUSE_P3`, 3 profils de Réglette commutables (`PROFIL_A_V7`, `PROFIL_B_MEDIAN`, `PROFIL_C_V65`).
2. **Protocole CRN apparié** : mesurer à graines identiques sur les 197 assises l'impact des profils de Réglette et de chaque emplacement (`G1..G15`, `R1..R10`, `M1..M5`), avec IC 95 % groupés par assise (`CR1`) et correction de Holm-Bonferroni.
3. **Seuils officiels du Cœur `v7.0` & indicateurs diagnostiques** :
   - Seuils officiels : dispersion inter-assises `<= 28 pts` (+ dispersion rétrécie Empirical-Bayes), écart `3J <-> 6J <= 8,7 pts`, `CVaR_20% >= 48 %` (+ quantile `P20`), avantage planificateur `B3 - B2 <= 2,5 pts`, `mem_debt == 0` ;
   - Indicateurs diagnostiques : survie fin Acte 1, 30 assises Humains sans Entités (dont `M—H—I`), Éveil & fins Tour 5 (focus `{M, R, O}`), frappes à blanc, Ratissage, manipulations physiques (`< 537`), ratio gestes/décision (`< 2,56`) et faux dilemmes Ockham `> 90 %` (`< 19`).
4. **Orchestration & Restitution** : suivre le protocole de devis 5 lignes de [run-campaign](../run-campaign/SKILL.md), puis consigner les résultats dans `STATUS.md` et `docs/digests/`.
