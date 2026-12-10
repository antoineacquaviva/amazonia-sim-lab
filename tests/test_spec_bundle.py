"""Tests de validation du contrat exécutable spec_bundle_v6_0.json compilé depuis le SSOT v6.2."""

from __future__ import annotations

import json
from pathlib import Path

from scripts_cloud.build_spec_bundle import RES_VOCAB, TRIG_VOCAB

ROOT = Path(__file__).resolve().parent.parent
BUNDLE_PATH = ROOT / "data" / "spec_bundle_v6_0.json"

VALID_ROLES = {"PRODUCTEUR", "CONSOMMATEUR", "MODULATEUR", "CONTROLE", "CATALYSEUR"}
VALID_PORTEES = {"LOCAL_RAYON", "LISIERES_ADJACENTES", "GLOBAL_PLATEAU", "PISTE_TACTIQUES"}
ALLOWED_TOKENS = RES_VOCAB | TRIG_VOCAB


def test_spec_bundle_structure_and_counts() -> None:
    assert BUNDLE_PATH.exists(), "data/spec_bundle_v6_0.json manquant"
    bundle = json.loads(BUNDLE_PATH.read_text(encoding="utf-8"))

    assert bundle["meta"]["schema_version"] == "9.0.0"
    assert bundle["meta"]["source_studio_version"] == "v9.0"
    assert len(bundle["chassis_axes"]) == 5
    piste_ax = next(ax for ax in bundle["chassis_axes"] if ax["key"] == "Piste_Fumee_Cigare")
    assert piste_ax["defaultVal"] == "FUMEE_CIGARE_V9_EVOLUTIVE"
    placement_ax = next(ax for ax in bundle["chassis_axes"] if ax["key"] == "Placement_Initial_Machines")
    assert placement_ax["defaultVal"] == "BULLDOZER_P2_ABATTEUSE_P3"
    assert all(ax.get("locked") is True for ax in bundle["chassis_axes"])

    assert [t["id"] for t in bundle["tactiques"]] == ["T1", "T2", "T3", "T4", "T5", "T6"]
    assert len(bundle["cinq_verbes_du_coeur"]) == 5
    assert len(bundle["quatre_fenetres_tuiles"]) == 4
    assert bundle["machine_deck_rules"]["sabotage_dilution_permanente"] is False
    assert bundle["machine_deck_rules"]["support_physique"] == "SAC_OPAQUE_SANS_DEFAUSSE"
    assert bundle["machine_deck_rules"]["patron_dans_sac_des_debut"] is True
    assert bundle["machine_deck_rules"]["defenseurs_saboteurs_infiltrables"] is True

    # Purge des fausses constantes documentaires & vérification Dernier Rempart / Abatteuse miroir V9.0
    assert "arbres_coupes_max" not in bundle["machine_damage_rules"]["ABATTEUSE"]
    assert bundle["machine_damage_rules"]["ABATTEUSE"]["coupe_tous_les_arbres"] is True
    assert bundle["machine_damage_rules"]["ABATTEUSE"]["souches_retirees"] == 1
    assert bundle["machine_damage_rules"]["ABATTEUSE"]["coupe_rase_sur_dernier_rempart"] is True
    assert bundle["machine_damage_rules"]["dernier_rempart_mode"] == "DYNAMIQUE_COUPE_RASE"
    assert bundle["machine_damage_rules"]["abatteuse_miroir_zero_coups_nuls"] is True
    assert bundle["piste_gardiens"]["ordre_gauche_droite"] == [
        "PARADE",
        "FURTIVITE",
        "ENTRAIDE",
    ]
    assert bundle["piste_gardiens"]["emplacements_par_declencheur"] == 2
    assert bundle["piste_gardiens"]["temoin_eveil"] is True

    cat = bundle["catalogue_tuiles"]
    assert len(cat) == 30

    by_family: dict[str, int] = {}
    total_profils = 0
    for slot in cat.values():
        fam = slot["famille"]
        n = len(slot["profils"])
        by_family[fam] = by_family.get(fam, 0) + n
        total_profils += n

    assert total_profils == 30
    assert by_family == {
        "GARDIEN": 15,
        "REVE": 10,
        "CROISSANCE": 5,
    }


def test_all_30_canon0_profiles_have_coherent_economie_bot() -> None:
    bundle = json.loads(BUNDLE_PATH.read_text(encoding="utf-8"))
    for slot_id, slot in bundle["catalogue_tuiles"].items():
        for prof_key, prof in slot["profils"].items():
            eco = prof.get("economie_bot")
            assert isinstance(eco, dict), f"{slot_id}.{prof_key}: economie_bot manquant"
            assert eco["role"] in VALID_ROLES
            assert eco["portee"] in VALID_PORTEES
            assert len(eco["outputs_produits"]) >= 1

            for tok in eco["inputs_requis"]:
                assert tok in ALLOWED_TOKENS, f"{slot_id}.{prof_key}: input inconnu {tok}"
                assert tok != "RES_CARTE_SABOTAGE"
                assert tok != "RES_APPRENTISSAGE"
            for tok in eco["outputs_produits"]:
                assert tok in ALLOWED_TOKENS, f"{slot_id}.{prof_key}: output inconnu {tok}"
                assert tok != "RES_CARTE_SABOTAGE"
                assert tok != "RES_APPRENTISSAGE"

            cablage = prof.get("cablage") or []
            for trig_num in cablage:
                assert f"TRIG_{trig_num}" in eco["inputs_requis"], (
                    f"{slot_id}.{prof_key}: câblage TRIG_{trig_num} absent de inputs_requis"
                )

            tags = {t.upper() for t in prof.get("tags", [])}
            if "SABOTAGE" in tags or "ECAILLE" in tags:
                assert "RES_DILUTION_SABOTAGE" in eco["outputs_produits"], (
                    f"{slot_id}.{prof_key}: tag SABOTAGE/ECAILLE sans RES_DILUTION_SABOTAGE"
                )
