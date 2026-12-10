"""Tests unitaires du constructeur de bilans auto-portants et du pont Gemini Mobile & PC."""

from __future__ import annotations

import json
from pathlib import Path

from campaigns.digest_builder import (
    DEFAULT_DIGESTS_DIR,
    GEMINI_EDITORIAL_HEADER,
    MAX_DIGEST_BYTES,
    build_active_core_rules,
    build_mobile_one_tap_html,
    build_prompt_gemini_markdown,
    build_self_contained_digest,
    build_tested_tiles_rules,
    write_digest_and_prompt_files,
)
from scripts_cloud.publish_digest import (
    GCLOUD_DRIVE_AUTH_CMD,
    publish_campaign_digest,
    render_ascii_qr,
    upload_prompt_to_google_drive,
)


def test_canonical_v6_2_active_core_rules() -> None:
    core = build_active_core_rules()
    assert core["version"] == "9.0.0"
    assert "catalog_v9_0.json" in core["studio_sha256"]
    assert "spec_formelle_v9_0.json" in core["studio_sha256"]
    assert "livret_v6_0.js" in core["studio_sha256"]
    cc = core["chassis_canonique"]
    assert cc["profil_piste"] == "P5_12233"
    assert cc["dotation_arbres"] == [1, 2, 2, 3, 3]
    assert cc["placement_initial_machines"] == "BULLDOZER_P2_ABATTEUSE_P3"
    assert cc["piste_tactiques_mode"] == "FUMEE_CIGARE_EVOLUTIVE_7_TOURS"
    assert cc["dernier_rempart_mode"] == "DYNAMIQUE_COUPE_RASE"
    assert cc["abatteuse_miroir_zero_coups_nuls"] is True
    assert cc["sabotage_commun_infiltration_sac"] is True
    assert cc["pieges_exclusifs_R_circuit_ferme"] == 2
    assert cc["assises_orientees_total"] == 394
    assert cc["piege"] == "AUTONOME_SINGLE_STRIKE"
    assert [t["id"] for t in core["tactiques"]] == ["T1", "T2", "T3", "T4", "T5", "T6"]
    assert core["machine_deck_rules"]["sabotage_dilution_permanente"] is False
    assert core["machine_deck_rules"]["patron_dans_sac_des_debut"] is True

    sf = core["spec_formelle"]
    assert len(sf["etapes_1_a_6"]) == 5
    for key in (
        "furtivite",
        "chaine_parades_et_pieges",
        "sabotage_par_dilution",
        "piste_tactiques_fixe_et_reves",
        "fins_5_3",
    ):
        assert isinstance(sf[key], str) and len(sf[key]) > 20


def test_build_tested_tiles_rules() -> None:
    tiles = build_tested_tiles_rules([("G1", "A"), "R5:A", ("G9", "A"), "G1:A", "G7:NEUTRE"])
    assert len(tiles) == 4  # dédupliqué tout en préservant l'ordre
    assert tiles[0]["slot"] == "G1"
    assert tiles[0]["profil"] == "A"
    assert tiles[0]["famille"] == "GARDIEN"
    assert "Tuile à blanc" in tiles[0]["texte"] and "Enracinement" in tiles[0]["texte"]
    assert tiles[1]["slot"] == "R5"
    assert tiles[1]["famille"] == "REVE"
    assert tiles[3]["slot"] == "G7"
    assert tiles[3]["profil"] == "NEUTRE"


def test_palier1_and_palier2_digests_are_self_contained_and_under_35kb() -> None:
    for slug in ("palier1_b0", "palier2_coeur_muet"):
        d_path = DEFAULT_DIGESTS_DIR / f"digest_{slug}.json"
        p_path = DEFAULT_DIGESTS_DIR / f"PROMPT_GEMINI_{slug}.md"
        assert d_path.exists(), f"Digest manquant : {d_path}"
        assert p_path.exists(), f"Prompt Gemini manquant : {p_path}"

        raw_bytes = d_path.read_bytes()
        assert not raw_bytes.startswith(b"\xef\xbb\xbf"), "BOM UTF-8 interdit"
        assert b"\r\n" not in raw_bytes, "CRLF interdit (LF uniquement)"
        assert len(raw_bytes) < MAX_DIGEST_BYTES, (
            f"{d_path.name} dépasse 35 Ko : {len(raw_bytes)} octets"
        )

        payload = json.loads(raw_bytes.decode("utf-8"))
        assert "active_core_rules" in payload
        assert "tested_tiles_rules" in payload
        assert payload["active_core_rules"]["version"] == "5.3.1"

        prompt_bytes = p_path.read_bytes()
        assert not prompt_bytes.startswith(b"\xef\xbb\xbf")
        assert b"\r\n" not in prompt_bytes
        prompt_txt = prompt_bytes.decode("utf-8")
        assert prompt_txt.startswith(GEMINI_EDITORIAL_HEADER)
        assert "```json\n" in prompt_txt

    p2 = json.loads((DEFAULT_DIGESTS_DIR / "digest_palier2_coeur_muet.json").read_text("utf-8"))
    assert len(p2["tested_tiles_rules"]) == 8


def test_write_and_publish_digest_in_tmp_dir(tmp_path: Path, monkeypatch) -> None:
    sample_stats = {
        "campaign": "unit_test_bridge",
        "generated_at_utc": "2026-11-18T12:00:00Z",
        "totals": {
            "total_games": 400,
            "tested_tiles": ["G3:A", "M1:A"],
        },
        "metrics": {"mean_ratio_arbres": 0.642, "cvar20_ratio": 0.512},
    }
    d_path, p_path, digest = write_digest_and_prompt_files(
        "unit_test_bridge",
        sample_stats,
        digests_dir=tmp_path,
        legacy_data_copy=False,
    )
    assert d_path.exists() and p_path.exists()
    assert "consignes_restitution_auteur" in digest
    assert "continuite_discussion" in digest["consignes_restitution_auteur"]
    assert "structure_bilan_global" in digest["consignes_restitution_auteur"]
    assert digest["active_core_rules"]["chassis_canonique"]["profil_piste"] == "P5_12233"
    assert [t["slot"] for t in digest["tested_tiles_rules"]] == ["G3", "M1"]

    prompt_md = build_prompt_gemini_markdown(digest)
    assert "Consignes de restitution pour l'auteur :" in prompt_md
    assert "Continuité de la discussion avant tout" in prompt_md
    assert "zéro jargon" in prompt_md
    html_page = build_mobile_one_tap_html("unit_test_bridge", prompt_md, digest)
    assert "📋 Copier tout le dossier pour l'app Gemini" in html_page
    assert "PROMPT_GEMINI_unit_test_bridge.md" in html_page

    qr = render_ascii_qr("https://storage.cloud.google.com/amazonia-sim-runs/mobile/latest.html")
    assert "█" in qr

    # Test du téléversement local Google Drive synchronisé via variable d'environnement
    fake_drive = tmp_path / "fake_gdrive"
    fake_drive.mkdir()
    monkeypatch.setenv("AMAZONIA_GDRIVE_LOCAL_DIR", str(fake_drive))
    drive_res = upload_prompt_to_google_drive(p_path)
    assert drive_res["status"] == "OK_LOCAL_SYNC"
    assert (fake_drive / "Amazonia_Digests" / "PROMPT_GEMINI_unit_test_bridge.md").exists()
    assert (fake_drive / "Amazonia_Digests" / "PROMPT_GEMINI_unit_test_bridge.txt").exists()

    pub_res = publish_campaign_digest(
        "unit_test_bridge",
        sample_stats,
        digests_dir=tmp_path,
        push_gcs=False,
        upload_drive=True,
        copy_clip=False,
    )
    assert pub_res["digest_bytes"] < MAX_DIGEST_BYTES
    assert (tmp_path / "last_digest.html").exists()
    assert "drive.file" in GCLOUD_DRIVE_AUTH_CMD
    assert len(build_self_contained_digest(sample_stats)["active_core_rules"]["tactiques"]) == 6


def test_digest_size_budget_prioritizes_varying_tiles_and_warns_without_crashing(
    tmp_path: Path,
) -> None:
    import pytest

    # 1. Dépassement modéré -> compactage + priorisation des tuiles qui varient dans tested_tiles_rules
    payload_many_tiles = {
        "campaign": "macro_budget_test",
        "generated_at_utc": "2026-11-19T12:00:00Z",
        "totals": {
            "total_games": 5000,
            "tested_tiles": [
                "G1:A",
                "G2:A",
                "G3:A",
                "G4:A",
                "G5:A",
                "G6:A",
                "G7:A",
                "G7:NEUTRE",
                "R1:A",
                "R2:A",
                "M1:A",
                "M2:A",
            ],
        },
        "tile_metrics": {
            "G7:A": {"slot": "G7", "profile": "A", "n_games": 2500, "mean_ratio_arbres": 0.65},
            "G7:NEUTRE": {"slot": "G7", "profile": "NEUTRE", "n_games": 2500, "mean_ratio_arbres": 0.68},
        },
    }
    # On fixe max_bytes juste en dessous de la version 12 tuiles mais suffisant pour 2 tuiles variées
    full_compact_size = len(
        json.dumps(
            build_self_contained_digest(payload_many_tiles),
            separators=(",", ":"),
            ensure_ascii=False,
        ).encode("utf-8")
    )
    d_path, _p_path, final_digest = write_digest_and_prompt_files(
        "macro_budget_test",
        payload_many_tiles,
        varying_tiles=("G7:A", "G7:NEUTRE"),
        digests_dir=tmp_path,
        legacy_data_copy=False,
        max_bytes=full_compact_size - 10,
    )
    assert d_path.exists()
    kept_pairs = [(t["slot"], t["profil"]) for t in final_digest["tested_tiles_rules"]]
    assert kept_pairs == [("G7", "A"), ("G7", "NEUTRE")]

    # 2. Dépassement massif -> aucun crash/assert, avertissement clair émis et fichier écrit
    with pytest.warns(UserWarning, match="dépasse le budget cible"):
        d_big, _p_big, big_digest = write_digest_and_prompt_files(
            "macro_huge_test",
            payload_many_tiles,
            varying_tiles=("G7:A", "G7:NEUTRE"),
            digests_dir=tmp_path,
            legacy_data_copy=False,
            max_bytes=1_000,
        )
    assert d_big.exists()
    assert big_digest["active_core_rules"]["version"] == "9.0.0"
    assert len(d_big.read_bytes()) >= 1_000
