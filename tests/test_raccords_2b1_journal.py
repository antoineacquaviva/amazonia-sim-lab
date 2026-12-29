"""Tests unitaires de la Mission 2B-1 : archivage lecteurs_v1, grille v2-Normal & 6 raccords FactJournal."""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

import pytest

from bots import make_agent
from campaigns.sonde_candidat import (
    compute_first_divergence_tour,
    run_candidat_journal_game,
    run_sonde_p1_trio,
)
from engine import (
    ALL_197_CIRCLES,
    ETIQ_OUVERTURE,
    MACHINE_ABATTEUSE,
    MACHINE_BULLDOZER,
    PEUPLE_MAMMIFERES,
    PEUPLE_OISEAUX,
    PEUPLE_REPTILES,
    RULESET_PROFILE_CANDIDAT,
    STATUS_A_CONSTRUIRE,
    STATUS_ACTIF,
    STATUS_EN_REPOUSSE,
    GameConfig,
    GameScenario,
    GameState,
    apply_decision,
    init_turn_cursor,
    machine_piece,
    play_game,
)
from engine.candidat import (
    _compute_and_apply_final_decompte,
    _run_effect_step,
    _step3_process_machine_until_pause,
    _step3_reve_col,
    candidat_run_ecoute,
)
from engine.candidat_cards import install_all_candidat_card_effects
from engine.fin_alternative import init_central_track

ROOT = Path(__file__).resolve().parent.parent
JETON_RE = re.compile(r"^\d+:[A-Z]+:(ABATTEUSE|BULLDOZER)$")


def _parse_detail(detail: str) -> dict[str, str]:
    out: dict[str, str] = {}
    if not detail:
        return out
    for part in detail.split(";"):
        if "=" in part:
            k, v = part.split("=", 1)
            out[k] = v
    return out


def _circle_with(*tile_ids: str) -> tuple[str, ...]:
    tset = set(tile_ids)
    for c in ALL_197_CIRCLES:
        if tset.issubset(c.active_tiles):
            return c.peuples
    raise AssertionError(f"Aucun cercle trouvé avec {tile_ids!r}")


def _circle_spec_with(*tile_ids: str):
    tset = set(tile_ids)
    for c in ALL_197_CIRCLES:
        if tset.issubset(c.active_tiles):
            return c
    raise AssertionError(f"Aucun cercle trouvé avec {tile_ids!r}")


def _new_state(
    *tile_ids: str,
    difficulty: str = "NORMAL",
    central_card_override: str | None = None,
    hidden_neutralized_tiles: frozenset[str] = frozenset(),
    neutralized_tiles: frozenset[str] = frozenset(),
) -> GameState:
    install_all_candidat_card_effects()
    cfg = GameConfig(
        peuples=_circle_with(*tile_ids),
        difficulty=difficulty,
        ruleset_profile=RULESET_PROFILE_CANDIDAT,
        central_card_override=central_card_override,
        hidden_neutralized_tiles=hidden_neutralized_tiles,
        neutralized_tiles=neutralized_tiles,
    )
    st = GameState(cfg, record_journal=True)
    st.tour = 2
    st.paravents_ouverts = True
    return st


def _take_from_hand(st: GameState, seat: int, count: int) -> None:
    assert st.hands[seat] >= count
    st.hands[seat] -= count


def _put_on_track(st: GameState, ms: int, mt: str, col: int) -> None:
    mach = st.rayons[ms].machine(mt)
    mach.track_col = col
    bp = machine_piece(st.config.peuples[ms], mt)
    if bp in st.bag:
        st.bag.remove(bp)


def _run_stage(
    st: GameState,
    stage: str,
    etiquette: str,
    tile_ids: tuple[str, ...],
    pick=None,
) -> list[Any]:
    st.etape = stage
    init_turn_cursor(st, "TURN_START")
    cur = st.turn_cursor
    assert cur is not None
    cur.cand_effect_queue = tile_ids
    cur.cand_effect_idx = 0
    cur.cand_effect_sub = ()
    reqs: list[Any] = []
    for _ in range(30):
        if cur.cand_effect_idx >= len(cur.cand_effect_queue):
            break
        req = _run_effect_step(st, cur, etiquette)
        if req is None:
            continue
        reqs.append(req)
        choice = pick(req) if pick is not None else req.options[0]
        if choice not in req.options:
            choice = req.options[-1]
        apply_decision(st, choice, None, actor_seat=req.seat, request_id=req.request_id)
    return reqs


def test_docs_lecteurs_v1_archives_utf8_sans_bom() -> None:
    expected = (
        "amazonia_intentions_reponses_2026-12-29_1106.md",
        "sp_cification_lecteur_post_simulation_amazonia_v1_0.md",
        "Lecteur post-simulation - Amazonia Dernier Rempart v1.0 - Specification.md",
        "Amazonia_Lecteur_v1.md",
    )
    folder = ROOT / "docs" / "lecteurs_v1"
    for name in expected:
        p = folder / name
        assert p.is_file(), f"Fichier archivé manquant : {p}"
        raw = p.read_bytes()
        assert not raw.startswith(b"\xef\xbb\xbf"), f"BOM UTF-8 détecté dans {name}"
        text = raw.decode("utf-8")
        assert len(text) > 100


def test_grille_unique_v2_normal_sans_decalage_difficulte() -> None:
    data = json.loads((ROOT / "contracts" / "fin_alternative_v1.json").read_text("utf-8"))
    expected = {
        "#01": [9, 10, 11, 12],
        "#03": [10, 11, 12, 13],
        "#05": [8, 10, 12, 13],
        "#13": [11, 13, 14, 15],
        "#14": [10, 12, 15, 17],
        "#15": [9, 12, 15, 17],
        "#19": [8, 10, 11, 13],
        "#20": [5, 7, 10, 12],
        "#29": [7, 9, 11, 13],
    }
    cartes_by_id = {c["card_id"]: c for c in data["cartes"]}
    for cid, steps in expected.items():
        assert cartes_by_id[cid]["piste_initiale"] == steps
        for n_players in (3, 4, 5, 6):
            idx = n_players - 3
            peuples = next(
                c.peuples
                for c in ALL_197_CIRCLES
                if len(c.peuples) == n_players and cid in c.active_tiles
            )
            cfg_n = GameConfig(
                peuples=peuples,
                difficulty="NORMAL",
                ruleset_profile=RULESET_PROFILE_CANDIDAT,
                central_card_override=cid,
            )
            cfg_d = GameConfig(
                peuples=peuples,
                difficulty="DIFFICILE",
                ruleset_profile=RULESET_PROFILE_CANDIDAT,
                central_card_override=cid,
            )
            ct_n = init_central_track(cfg_n, 0)
            ct_d = init_central_track(cfg_d, 0)
            assert ct_n is not None and ct_d is not None
            assert ct_n.initial_steps == steps[idx]
            assert ct_d.initial_steps == steps[idx]


def test_raccord1_pioche_et_oiseaux_et_ouverture_nominatifs() -> None:
    # 1. PIOCHE_MACHINE_SECRETE avec #30 inactif (public_sous_30=0) puis actif (public_sous_30=1)
    for actif30, expected_pub in ((False, "0"), (True, "1")):
        st = _new_state("#30")
        if actif30:
            st.tiles["#30"].status = STATUS_ACTIF
        st.tour = 1
        st.etape = "1_ECOUTE"
        sc = GameScenario.generate(42)
        candidat_run_ecoute(st, sc)
        assert st.fact_journal is not None
        pioches = [
            op for op in st.fact_journal.operations if op["action"] == "PIOCHE_MACHINE_SECRETE"
        ]
        assert pioches
        for op in pioches:
            d = _parse_detail(op["detail"])
            assert "seat" in d and "dice" in d
            assert JETON_RE.match(d["jeton"])
            peuple_piocheur = st.config.peuples[int(d["seat"])]
            exp = (
                "1"
                if (expected_pub == "1" and peuple_piocheur in ("ENTITES", "INSECTES"))
                else "0"
            )
            assert d["public_sous_30"] == exp

    # 2. Ouverture #05, #04 (cause=CARTE) sur (#04, #05) puis #06, #12, #24 sur (#06, #12, #24)
    st_o1 = _new_state("#04", "#05")
    sm1 = st_o1.config.seat_of(PEUPLE_MAMMIFERES)
    sr1 = st_o1.config.seat_of(PEUPLE_REPTILES)
    assert sm1 is not None and sr1 is not None
    for tid in ("#04", "#05"):
        st_o1.tiles[tid].status = STATUS_ACTIF
    _take_from_hand(st_o1, sm1, 2)
    st_o1.tiles["#04"].occupants = [sm1]
    st_o1.tiles["#05"].occupants = [sm1]
    _put_on_track(st_o1, sm1, MACHINE_ABATTEUSE, 2)
    _put_on_track(st_o1, sr1, MACHINE_BULLDOZER, 4)

    _run_stage(
        st_o1,
        "3_OUVERTURE_ASSAUT",
        ETIQ_OUVERTURE,
        ("#05",),
        pick=lambda r: ("DECALER", sm1, MACHINE_ABATTEUSE, 1) if r.moment == "TOUCAN_DECALER" else r.options[0],
    )
    _put_on_track(st_o1, sr1, MACHINE_ABATTEUSE, 1)
    _run_stage(
        st_o1,
        "3_OUVERTURE_ASSAUT",
        ETIQ_OUVERTURE,
        ("#04",),
        pick=lambda r: ("OUBLIER", sr1, MACHINE_ABATTEUSE) if r.options[0][0] != "OUBLIER" else r.options[0],
    )

    st_o2 = _new_state("#06", "#12", "#24")
    sm2_o, sr2_o = st_o2.config.tile_lien_seats("#06")
    for tid in ("#06", "#12", "#24"):
        st_o2.tiles[tid].status = STATUS_ACTIF
    _take_from_hand(st_o2, sm2_o, 2)
    st_o2.tiles["#06"].occupants = [sm2_o]
    st_o2.tiles["#24"].occupants = [sm2_o]
    st_o2.tiles["#24"].reve_col = 6
    _put_on_track(st_o2, sm2_o, MACHINE_ABATTEUSE, 2)
    _put_on_track(st_o2, sr2_o, MACHINE_BULLDOZER, 4)

    _run_stage(
        st_o2,
        "3_OUVERTURE_ASSAUT",
        ETIQ_OUVERTURE,
        ("#06",),
        pick=lambda r: ("RECULER", sm2_o, MACHINE_ABATTEUSE) if r.moment == "IGUANE_RECUL" else r.options[0],
    )
    _run_stage(
        st_o2,
        "3_OUVERTURE_ASSAUT",
        ETIQ_OUVERTURE,
        ("#12",),
        pick=lambda r: next(o for o in r.options if o[0] == "ECHANGER_JETONS"),
    )
    _run_stage(
        st_o2,
        "3_OUVERTURE_ASSAUT",
        ETIQ_OUVERTURE,
        ("#24",),
        pick=lambda r: ("ATTIRER", sm2_o, MACHINE_ABATTEUSE),
    )

    assert st_o1.fact_journal is not None and st_o2.fact_journal is not None
    all_ops = st_o1.fact_journal.operations + st_o2.fact_journal.operations
    by_act = {op["action"]: op for op in all_ops}
    for act in (
        "DECALAGE_MACHINE",
        "RECUL_MACHINE",
        "CHAMANE_DEPLACE_JETON",
        "OUBLI_MACHINE",
    ):
        op = by_act[act]
        assert op["col"] == 0
        d = _parse_detail(op["detail"])
        assert JETON_RE.match(d["jeton"])
        assert "decideur_seat" in d and "col_avant" in d and "col_apres" in d
    assert _parse_detail(by_act["OUBLI_MACHINE"]["detail"])["cause"] == "CARTE"
    d12 = _parse_detail(by_act["IBIJAU_ECHANGE_JETONS"]["detail"])
    assert by_act["IBIJAU_ECHANGE_JETONS"]["col"] == 0
    assert JETON_RE.match(d12["jeton_1"]) and JETON_RE.match(d12["jeton_2"])
    assert "col_avant_1" in d12 and "col_apres_1" in d12
    assert "col_avant_2" in d12 and "col_apres_2" in d12


def test_raccord1_oiseaux_de_retenu_et_assaut_nominatifs() -> None:
    # OISEAUX_DE_RETENU via une partie courte guidée jusqu'à CAND_STEP2_FINISH
    peuples = _circle_with("#01", "#05")
    so = peuples.index(PEUPLE_OISEAUX)
    assert so is not None
    cfg = GameConfig(peuples=peuples, difficulty="NORMAL", ruleset_profile=RULESET_PROFILE_CANDIDAT)
    st_oi = GameState(cfg, record_journal=True)
    # Chercher une graine où les Oiseaux piochent une Machine au tour 2 (2 dés)
    found_oi = False
    for seed in range(1, 30):
        st_try = GameState(cfg, record_journal=True)
        ag = make_agent("B3_ATTENTIF", bot_seed=seed)
        play_game(st_try, GameScenario.generate(seed), ag)
        assert st_try.fact_journal is not None
        ops_oi = [
            op for op in st_try.fact_journal.operations if op["action"] == "OISEAUX_DE_RETENU"
        ]
        if ops_oi:
            d = _parse_detail(ops_oi[0]["detail"])
            assert ops_oi[0]["col"] == 0
            assert d["seat"] == str(so)
            assert JETON_RE.match(d["jeton"])
            assert d["die_kept"].isdigit()
            found_oi = True
            break
    assert found_oi, "Aucun tirage OISEAUX_DE_RETENU trouvé sur 29 graines"

    # Assaut col 1..6 : OUBLI_MACHINE (cause=REVE), CONSOMMATION_ANNEAU, AVANCE_MACHINE,
    # DECLENCHEMENT_PIEGE, DEPLACEMENT_PARCELLE_VIDEE, RECUL_CAIMAN, BOUCLIER_MATAMATA,
    # DEFENSEUR_COUCHE_TENIR, PARADE, PERCEE / COUPE_RASE exclusives
    st = _new_state("#01", "#10", "#21")
    sm = st.config.seat_of(PEUPLE_MAMMIFERES)
    sr = st.config.seat_of(PEUPLE_REPTILES)
    assert sm is not None and sr is not None
    st.etape = "3_OUVERTURE_ASSAUT"
    st.tiles["#21"].status = STATUS_ACTIF
    st.tiles["#21"].reve_col = 2
    _take_from_hand(st, sm, 2)
    st.tiles["#21"].occupants = [sm, sm]
    _put_on_track(st, sm, MACHINE_ABATTEUSE, 2)
    _step3_reve_col(st, 2)
    assert st.fact_journal is not None
    oubli_r = [op for op in st.fact_journal.operations if op["action"] == "OUBLI_MACHINE"][-1]
    assert oubli_r["col"] == 2
    d_or = _parse_detail(oubli_r["detail"])
    assert d_or["cause"] == "REVE" and JETON_RE.match(d_or["jeton"])

    # CONSOMMATION_ANNEAU sur col 3 (annule le tour de la machine)
    init_turn_cursor(st, "TURN_START")
    assert st.turn_cursor is not None
    st.rayons[sr].abatteuse.pos = 1
    st.rayons[sr].abatteuse.anneaux = 1
    st.reserve_anneaux -= 1
    _put_on_track(st, sr, MACHINE_ABATTEUSE, 3)
    res_ann = _step3_process_machine_until_pause(st, st.turn_cursor, 3, sr, MACHINE_ABATTEUSE)
    assert res_ann is None
    acts_ann = {op["action"]: op for op in st.fact_journal.operations if op["col"] == 3}
    assert "CONSOMMATION_ANNEAU" in acts_ann
    assert JETON_RE.match(_parse_detail(acts_ann["CONSOMMATION_ANNEAU"]["detail"])["jeton"])

    # AVANCE_MACHINE + DECLENCHEMENT_PIEGE sur col 3 (machine sans anneau)
    st.rayons[sr].bulldozer.pos = 1
    st.rayons[sr].parcel(2).piege = True
    st.reserve_pieges -= 1
    _put_on_track(st, sr, MACHINE_BULLDOZER, 3)
    res_req = _step3_process_machine_until_pause(st, st.turn_cursor, 3, sr, MACHINE_BULLDOZER)
    assert res_req is None
    acts = {op["action"]: op for op in st.fact_journal.operations if op["col"] == 3}
    for req_act in ("AVANCE_MACHINE", "DECLENCHEMENT_PIEGE"):
        assert req_act in acts, f"Opération {req_act} absente"
        assert JETON_RE.match(_parse_detail(acts[req_act]["detail"])["jeton"])

    # BOUCLIER_MATAMATA sur col 5 (Sur place, Percée absorbée par la Matamata)
    st.tiles["#10"].status = STATUS_ACTIF
    st.candidat_matamata_pos = (sr, 2)
    st.rayons[sr].bulldozer.pos = 2
    st.rayons[sr].parcel(2).piege = False
    _put_on_track(st, sr, MACHINE_BULLDOZER, 5)
    res_mat = _step3_process_machine_until_pause(st, st.turn_cursor, 5, sr, MACHINE_BULLDOZER)
    assert res_mat is None
    acts_m = {op["action"]: op for op in st.fact_journal.operations if op["col"] == 5}
    assert "BOUCLIER_MATAMATA" in acts_m
    assert JETON_RE.match(_parse_detail(acts_m["BOUCLIER_MATAMATA"]["detail"])["jeton"])

    # Coupe rase exclusive + DEPLACEMENT_PARCELLE_VIDEE
    st2 = _new_state("#01")
    init_turn_cursor(st2, "TURN_START")
    assert st2.turn_cursor is not None
    sm2 = st2.config.seat_of(PEUPLE_MAMMIFERES)
    assert sm2 is not None
    st2.etape = "3_OUVERTURE_ASSAUT"
    st2.patron_ray = sm2
    st2.rayons[sm2].abatteuse.pos = 4
    st2.rayons[sm2].bulldozer.pos = 4
    p4 = st2.rayons[sm2].parcel(4)
    p4.arbres_debout = 0
    p4.souches = 1
    _put_on_track(st2, sm2, MACHINE_BULLDOZER, 5)
    _step3_process_machine_until_pause(st2, st2.turn_cursor, 5, sm2, MACHINE_BULLDOZER)
    assert st2.fact_journal is not None
    ops_c5 = [op for op in st2.fact_journal.operations if op["col"] == 5]
    act_names = [op["action"] for op in ops_c5]
    assert "COUPE_RASE" in act_names and "PERCEE" not in act_names
    assert "DEPLACEMENT_PARCELLE_VIDEE" in act_names
    cr_d = _parse_detail(next(op for op in ops_c5 if op["action"] == "COUPE_RASE")["detail"])
    for k in (
        "jeton", "secteur", "parcelle", "force", "defense",
        "arbres_perdus", "souches_creees", "souches_perdues",
        "defenseurs_seats", "insectes_presents", "duel_actif", "caiman_actif",
    ):
        assert k in cr_d
    assert JETON_RE.match(cr_d["jeton"])
    dpv_d = _parse_detail(
        next(op for op in ops_c5 if op["action"] == "DEPLACEMENT_PARCELLE_VIDEE")["detail"]
    )
    assert JETON_RE.match(dpv_d["cause_jeton"]) and JETON_RE.match(dpv_d["jeton_deplace"])
    assert "parcelle_avant" in dpv_d and "parcelle_apres" in dpv_d

    # Parade + Caïman + Tenir (DEFENSEUR_COUCHE_TENIR)
    st3 = _new_state("#01")
    init_turn_cursor(st3, "TURN_START")
    assert st3.turn_cursor is not None
    sm3 = st3.config.seat_of(PEUPLE_MAMMIFERES)
    assert sm3 is not None
    st3.etape = "3_OUVERTURE_ASSAUT"
    st3.tiles["#01"].status = STATUS_ACTIF
    st3.caiman_pos = (sm3, 4)
    st3.rayons[sm3].abatteuse.pos = 4
    _take_from_hand(st3, sm3, 2)
    st3.rayons[sm3].parcel(4).defenseurs = [sm3, sm3]
    _put_on_track(st3, sm3, MACHINE_ABATTEUSE, 5)
    req_t = _step3_process_machine_until_pause(st3, st3.turn_cursor, 5, sm3, MACHINE_ABATTEUSE)
    assert req_t is not None and req_t.moment == "COMBAT_TENIR"
    apply_decision(st3, ("TENIR",), None, actor_seat=req_t.seat, request_id=req_t.request_id)
    _step3_process_machine_until_pause(st3, st3.turn_cursor, 5, sm3, MACHINE_ABATTEUSE)
    assert st3.fact_journal is not None
    acts3 = {op["action"]: op for op in st3.fact_journal.operations if op["col"] == 5}
    assert "DEFENSEUR_COUCHE_TENIR" in acts3
    assert "PARADE" in acts3
    assert "RECUL_CAIMAN" in acts3
    assert _parse_detail(acts3["PARADE"]["detail"])["caiman_actif"] == "1"
    assert JETON_RE.match(_parse_detail(acts3["DEFENSEUR_COUCHE_TENIR"]["detail"])["jeton"])
    assert st_oi is not None


def test_raccord2_origines_constructions_ordinaire_et_cheffe_23() -> None:
    st = _new_state("#23", "#01")
    sh = st.config.seat_of(PEUPLE_MAMMIFERES)
    assert sh is not None
    st.tiles["#23"].status = STATUS_ACTIF
    st.tiles["#23"].reve_col = 4
    _take_from_hand(st, sh, 2)
    st.tiles["#23"].occupants = [sh, sh]
    _run_stage(
        st,
        "3_OUVERTURE_ASSAUT",
        ETIQ_OUVERTURE,
        ("#23",),
        pick=lambda r: ("METTRE_EN_JEU", "#01") if r.moment == "CHEFFE_BATIR" else r.options[0],
    )
    assert st.fact_journal is not None
    c23 = [
        op for op in st.fact_journal.operations if op["action"] == "ENTREE_EN_JEU_CONSTRUCTION"
    ]
    assert c23
    d23 = _parse_detail(c23[0]["detail"])
    assert d23["tile"] == "#01"
    assert d23["mode"] == "CHEFFE_23"
    assert d23["decideur_seat"] == str(st.config.tile_lien_seats("#23")[0])
    assert "batisseurs_rendus_seats" in d23

    # Partie complète avec journal : vérifier ORDINAIRE + champs result
    j = run_candidat_journal_game(
        _circle_with("#01", "#23"),
        difficulty="NORMAL",
        kind="B3_ATTENTIF",
        centrale_id="#01",
        scenario_seed=11,
        bot_seed=11,
    )
    entrees = [op for op in j["operations"] if op["action"] == "ENTREE_EN_JEU_CONSTRUCTION"]
    ord_ops = [op for op in entrees if _parse_detail(op["detail"]).get("mode") == "ORDINAIRE"]
    assert ord_ops, "Au moins une construction ORDINAIRE attendue"
    for op in ord_ops:
        d = _parse_detail(op["detail"])
        assert {"tile", "mode", "batisseurs_seats", "nb_batisseurs", "surplus", "tambour"}.issubset(d)
        assert d["tambour"] in ("0", "1")
    assert isinstance(j["result"]["tuiles_construites_ordinaire_tour"], dict)
    assert isinstance(j["result"]["tuiles_mises_en_jeu_cheffe_tour"], dict)


def test_raccord3_photo_dernier_tour_avant_derniere_accalmie_et_repousse() -> None:
    st = _new_state("#01", "#03")
    sm = st.config.seat_of(PEUPLE_MAMMIFERES)
    assert sm is not None
    st.tour = 7
    st.etape = "4_DERNIERE_ACCALMIE"
    st.tiles["#01"].status = STATUS_ACTIF
    st.tiles["#01"].occupants = []
    # Forcer un arbre connu et figer la photo de fin d'Assaut T7 via CAND_STEP4_CHECK_STOP
    arbres_assaut = [r.total_arbres() for r in st.rayons]
    souches_assaut = [sum(p.souches for p in r.parcelles) for r in st.rayons]
    assert st.fact_journal is not None
    st.fact_journal.record_turn(st)
    # Dernière Accalmie : enraciner #01
    init_turn_cursor(st, "TURN_START")
    assert st.turn_cursor is not None
    st.tiles["#01"].status = STATUS_EN_REPOUSSE
    st.record_tile_rooted("#01", reason="derniere_accalmie")
    _compute_and_apply_final_decompte(st, st.turn_cursor)
    j = st.fact_journal.to_dict()
    assert j["turns"][-1]["arbres_par_secteur"] == arbres_assaut
    assert j["turns"][-1]["souches_par_secteur"] == souches_assaut
    assert j["turns"][-1]["arbres_par_secteur"] == j["result"]["arbres_avant_repousse_par_secteur"]
    assert j["turns"][-1]["souches_par_secteur"] == j["result"]["souches_avant_repousse_par_secteur"]
    assert j["turns"][-1]["tuiles_etat"]["#01"] == "EN_JEU"
    assert j["result"]["tuiles_etat_final"]["#01"] == "ENRACINEE"


def test_raccord4_presage_tour7_et_triomphe_anticipe() -> None:
    # Tour 7 avec Présage atteint
    st_t7_yes = _new_state("#01", central_card_override="#01")
    init_turn_cursor(st_t7_yes, "TURN_START")
    assert st_t7_yes.turn_cursor is not None
    st_t7_yes.central_track = init_central_track(st_t7_yes.config, 0)
    assert st_t7_yes.central_track is not None
    st_t7_yes.tour = 7
    st_t7_yes.central_track.remaining = 0
    st_t7_yes.candidat_presage_atteint_tour7 = True
    _compute_and_apply_final_decompte(st_t7_yes, st_t7_yes.turn_cursor)
    assert st_t7_yes.fact_journal is not None
    j_yes = st_t7_yes.fact_journal.to_dict()
    assert j_yes["result"]["tour_fin"] == 7
    assert j_yes["result"]["outcome"] == "DECOMPTE_FINAL"
    assert j_yes["result"]["presage_atteint_tour7"] is True
    assert j_yes["projected_t7"] is None

    # Tour 7 sans Présage atteint
    st_t7_no = _new_state("#01", central_card_override="#01")
    init_turn_cursor(st_t7_no, "TURN_START")
    assert st_t7_no.turn_cursor is not None
    st_t7_no.central_track = init_central_track(st_t7_no.config, 0)
    st_t7_no.tour = 7
    st_t7_no.candidat_presage_atteint_tour7 = False
    _compute_and_apply_final_decompte(st_t7_no, st_t7_no.turn_cursor)
    assert st_t7_no.fact_journal is not None
    j_no = st_t7_no.fact_journal.to_dict()
    assert j_no["result"]["outcome"] == "DECOMPTE_FINAL"
    assert j_no["result"]["presage_atteint_tour7"] is False
    assert j_no["projected_t7"] is None

    # Arrêt anticipé T1..T6 : presage_atteint_tour7 == False et projected_t7 renseigné
    c = _circle_spec_with("#01", "#03")
    found_early = False
    for seed in range(1, 25):
        j_e = run_candidat_journal_game(
            c.peuples,
            "NORMAL",
            kind="B3_ATTENTIF",
            centrale_id="#01",
            scenario_seed=seed,
            bot_seed=seed,
            continue_after_triomphe=True,
        )
        if j_e["result"]["tour_fin"] < 7:
            assert j_e["result"]["outcome"] in ("TRIOMPHE_EVEIL", "TRIOMPHE_SOMMEIL")
            assert j_e["result"]["presage_atteint_tour7"] is False
            assert j_e["projected_t7"] is not None
            found_early = True
            break
    if not found_early:
        # Déclenchement synthétique déterministe via play_game (centrale à 0 au Tour 1)
        cfg = GameConfig(
            peuples=c.peuples,
            difficulty="NORMAL",
            ruleset_profile=RULESET_PROFILE_CANDIDAT,
            central_card_override="#01",
            continue_after_triomphe=True,
        )
        st_e = GameState(cfg, record_journal=True)
        st_e.central_track = init_central_track(cfg, 5)
        assert st_e.central_track is not None
        st_e.central_track.remaining = 0
        play_game(
            st_e,
            GameScenario.generate(5),
            make_agent("B3_ATTENTIF", bot_seed=5),
        )
        assert st_e.fact_journal is not None
        j_e = st_e.fact_journal.to_dict()
        assert j_e["result"]["tour_fin"] < 7
        assert j_e["result"]["outcome"] in ("TRIOMPHE_EVEIL", "TRIOMPHE_SOMMEIL")
        assert j_e["result"]["presage_atteint_tour7"] is False
        assert j_e["projected_t7"] is not None


def test_raccord5_equipes_mixtes_p3() -> None:
    peuples = _circle_with("#01", "#03")
    n = len(peuples)
    seat_cfgs = [
        ("B3_ATTENTIF", True) if i == 0 else ("B3_SANS_APPARIEMENT", False) for i in range(n)
    ]
    j = run_candidat_journal_game(
        peuples,
        "NORMAL",
        seat_configs=seat_cfgs,
        centrale_id="#01",
        scenario_seed=7,
        bot_seed=7,
    )
    assert j["meta"]["agent_kind"] == "MIXTE"
    assert j["meta"]["agents_par_siege"] == [c[0] for c in seat_cfgs]
    assert j["meta"]["conventions_par_siege"] == [bool(c[1]) for c in seat_cfgs]

    with pytest.raises(ValueError, match="seat_configs"):
        run_candidat_journal_game(
            peuples,
            "NORMAL",
            seat_configs=[("B3_ATTENTIF", True)],
            scenario_seed=7,
            bot_seed=7,
        )


def test_raccord6_sonde_p1_muette_a_l_insu_et_first_divergence_tour() -> None:
    # 1. Neutralisation invisible : obs ne fuit pas hidden_neutralized_tiles
    st_h = _new_state("#01", "#23", "#11", "#21", hidden_neutralized_tiles=frozenset({"#01", "#21"}))
    st_h.tiles["#01"].status = STATUS_A_CONSTRUIRE
    st_h.tiles["#23"].status = STATUS_ACTIF
    st_h.tiles["#21"].status = STATUS_ACTIF
    st_h.tiles["#21"].reve_col = 3
    init_turn_cursor(st_h, "TURN_START")
    obs_map = st_h.make_observations_for_seats(st_h.config.universal_seats)
    for obs in obs_map.values():
        tiles_by_id = {t.tile_id: t for t in obs.tiles}
        assert obs.config.hidden_neutralized_tiles == frozenset()
        assert tiles_by_id["#01"].is_neutralized is False
        assert tiles_by_id["#21"].is_neutralized is False

    # Garde #23 -> #01 neutralisé : pas de VIA_23 immédiat
    sm = st_h.config.seat_of(PEUPLE_MAMMIFERES)
    sr = st_h.config.seat_of(PEUPLE_REPTILES)
    assert sm is not None and sr is not None
    _take_from_hand(st_h, sm, 2)
    st_h.tiles["#23"].occupants = [sm, sm]
    _run_stage(
        st_h,
        "3_OUVERTURE_ASSAUT",
        ETIQ_OUVERTURE,
        ("#23",),
        pick=lambda r: ("METTRE_EN_JEU", "#01"),
    )
    assert st_h.tiles["#01"].status == STATUS_ACTIF
    assert st_h.caiman_pos is None

    # Garde #11 -> #21 neutralisé à 2 occupants : ne dépasse pas le plafond
    _take_from_hand(st_h, sr, 2)
    s_11 = next(s for s in st_h.config.universal_seats if st_h.hands[s] >= 1)
    _take_from_hand(st_h, s_11, 1)
    st_h.tiles["#21"].occupants = [sr, sr]
    st_h.tiles["#11"].status = STATUS_ACTIF
    st_h.tiles["#11"].occupants = [s_11]
    reqs_11 = _run_stage(st_h, "3_OUVERTURE_ASSAUT", ETIQ_OUVERTURE, ("#11",))
    if reqs_11:
        assert ("REVE_HUMAINS", "#21") not in reqs_11[0].options

    # 2. Trio P1 complet & first_divergence_tour
    c = _circle_spec_with("#01", "#03")
    trio = run_sonde_p1_trio(
        c,
        "NORMAL",
        "#01",
        "#01",
        kind="B3_ATTENTIF",
        scenario_seed=19,
        bot_seed=19,
    )
    ja = trio["journals"]["active"]
    ji = trio["journals"]["muette_a_l_insu"]
    fd = trio["first_divergence_tour"]
    assert ji["meta"]["first_divergence_tour"] == fd
    assert trio["meta"]["first_divergence_tour"] == fd
    if fd is not None:
        assert isinstance(fd, int) and 1 <= fd <= 7
        for t in range(1, fd):
            assert [op for op in ja["operations"] if op["tour"] == t] == [
                op for op in ji["operations"] if op["tour"] == t
            ]
    else:
        assert ja["result"] == ji["result"]

    # Cas explicite None quand journaux identiques
    assert compute_first_divergence_tour(ja, ja) is None
