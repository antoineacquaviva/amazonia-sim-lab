"""Batterie exhaustive des 30 Grandes Cartes (`#01`..`#30`) du profil `v1_0_candidat`.

Chaque carte possède au moins 1 test positif (déclenchement effectif + trace journal `P3_CARTE`)
et 1 test négatif (condition non remplie ou hors lien). Inclut aussi les tests d'interactions
ordonnées `01 -> 30`, de Clôture 4.2 -> 4.3 et des parties complètes de bout en bout.
"""

from __future__ import annotations

from typing import Any

from bots import make_agent
from engine import (
    ALL_197_CIRCLES,
    CATALOG_CANDIDAT_30_TILES,
    ETIQ_CLOTURE,
    ETIQ_DECOMPTE,
    ETIQ_ECOUTE,
    ETIQ_OUVERTURE,
    ETIQUETTES_EFFETS,
    FAMILLE_GARDIEN,
    FAMILLE_NID,
    FAMILLE_REVE,
    JAGUAR_BAG_PIECE,
    MACHINE_ABATTEUSE,
    MACHINE_BULLDOZER,
    PATRON_PIECE,
    PEUPLE_ENTITES,
    PEUPLE_HUMAINS,
    PEUPLE_INSECTES,
    PEUPLE_MAMMIFERES,
    PEUPLE_OISEAUX,
    PEUPLE_REPTILES,
    RULESET_PROFILE_CANDIDAT,
    STATUS_A_CONSTRUIRE,
    STATUS_ACTIF,
    GameConfig,
    GameScenario,
    GameState,
    advance_until_decision,
    apply_decision,
    assert_assaut_pauses_valid,
    audit_invariants,
    candidat_places_en_jeu,
    init_turn_cursor,
    machine_piece,
    play_game,
)
from engine.candidat import _run_effect_step, candidat_run_ecoute


def _circle_with(*tile_ids: str) -> tuple[str, ...]:
    tset = set(tile_ids)
    for c in ALL_197_CIRCLES:
        if tset.issubset(c.active_tiles):
            return c.peuples
    raise AssertionError(f"Aucun cercle trouvé avec {tile_ids!r}")


def _new_cand_state(*tile_ids: str, difficulty: str = "NORMAL") -> GameState:
    cfg = GameConfig(
        peuples=_circle_with(*tile_ids),
        difficulty=difficulty,
        ruleset_profile=RULESET_PROFILE_CANDIDAT,
        central_card_override=None,
    )
    st = GameState(cfg, record_journal=True)
    st.tour = 2
    st.paravents_ouverts = True
    return st


def _has_card_op(st: GameState, tile_id: str, action_prefix: str | None = None) -> bool:
    assert st.fact_journal is not None
    for op in st.fact_journal.operations:
        if (
            op["porteur"] == "P3_CARTE"
            and op["source"] == tile_id
            and (action_prefix is None or op["action"].startswith(action_prefix))
        ):
            return True
    return False


def _run_stage(st: GameState, stage: str, etiquette: str, tile_ids: tuple[str, ...], pick=None):
    st.etape = stage
    init_turn_cursor(st, "TURN_START")
    cur = st.turn_cursor
    assert cur is not None
    cur.cand_effect_queue = tile_ids
    cur.cand_effect_idx = 0
    cur.cand_effect_sub = ()
    reqs = []
    for _ in range(30):
        if cur.cand_effect_idx >= len(cur.cand_effect_queue):
            break
        req = _run_effect_step(st, cur, etiquette)
        if req is not None:
            reqs.append(req)
            ch = pick(req) if pick is not None else req.options[0]
            apply_decision(st, ch, None, actor_seat=req.seat, request_id=req.request_id)
    return reqs


def _take_from_hand(st: GameState, seat: int, count: int = 1) -> None:
    assert st.hands[seat] >= count
    st.hands[seat] -= count


def _put_on_track(st: GameState, seat: int, mtype: str, col: int) -> None:
    bp = machine_piece(st.config.peuples[seat], mtype)
    mach = st.rayons[seat].machine(mtype)
    if col > 0:
        if mach.track_col == 0 and bp in st.bag:
            st.bag.remove(bp)
        mach.track_col = col
    else:
        if mach.track_col > 0 and bp not in st.bag:
            st.bag.append(bp)
        mach.track_col = 0


def _put_patron(st: GameState, seat: int) -> None:
    if PATRON_PIECE in st.bag:
        st.bag.remove(PATRON_PIECE)
    st.patron_ray = seat


def _run_assaut_col(st: GameState, col: int, pick=None) -> list:
    st.etape = "3_OUVERTURE_ASSAUT"
    st.paravents_ouverts = True
    init_turn_cursor(st, "CAND_STEP3_ASSAUT")
    assert st.turn_cursor is not None
    st.turn_cursor.assaut_col = col
    st.turn_cursor.assaut_sub = "T1"
    reqs = []
    sc = GameScenario.generate(123)
    for _ in range(20):
        req = advance_until_decision(st, sc, stop_at_stage="CAND_STEP4_CHECK_STOP")
        if req is None:
            break
        reqs.append(req)
        ch = pick(req) if pick is not None else req.options[0]
        apply_decision(st, ch, sc, actor_seat=req.seat, request_id=req.request_id)
        if st.turn_cursor is not None and st.turn_cursor.assaut_col > col:
            break
    return reqs


# =====================================================================
# 1. Contrat déclaratif des 30 cartes
# =====================================================================


def test_contrat_30_cartes_candidat() -> None:
    assert len(CATALOG_CANDIDAT_30_TILES) == 30
    zero_places = {"#01", "#07", "#08", "#10", "#12", "#13", "#15", "#16", "#17", "#18", "#19", "#20"}
    for i in range(1, 31):
        tid = f"#{i:02d}"
        td = CATALOG_CANDIDAT_30_TILES[tid]
        assert td.num == i
        assert td.places_chantier == 2
        expected_p = 0 if tid in zero_places else 2
        assert td.places_en_jeu == expected_p, tid
        assert candidat_places_en_jeu(tid) == expected_p
        if td.famille == FAMILLE_NID:
            assert td.repousse_enracinee == 2
        else:
            assert td.famille in (FAMILLE_GARDIEN, FAMILLE_REVE)
            assert td.repousse_enracinee == 1
        assert td.etiquettes
        for eff in td.etiquettes:
            assert eff.etiquette in ETIQUETTES_EFFETS


# =====================================================================
# 2. Les 15 Gardiens (#01..#15) — Positif + Négatif
# =====================================================================


def test_card_01_caiman_noir() -> None:
    st = _new_cand_state("#01")
    sm = st.config.seat_of(PEUPLE_MAMMIFERES)
    assert sm is not None
    # Négatif : hors jeu (À construire), pas de pose
    st.tiles["#01"].status = STATUS_A_CONSTRUIRE
    assert _run_stage(st, "4_CLOTURE", ETIQ_CLOTURE, ("#01",)) == []
    assert st.caiman_pos is None

    # Positif : Clôture pose le Caïman, Assaut donne +1 Défense et Recul 2 après Parade
    st.tiles["#01"].status = STATUS_ACTIF
    _run_stage(st, "4_CLOTURE", ETIQ_CLOTURE, ("#01",), pick=lambda r: ("PARCELLE", sm, 4))
    assert st.caiman_pos == (sm, 4)
    assert _has_card_op(st, "#01", "CAIMAN_POS")
    assert audit_invariants(st) == []

    # Force en case 5 (Sur place, gravé 3 + 1 = 4) -> 2 déf + 1 Duel + 1 Caïman = 4 -> Parade + Recul 2!
    _take_from_hand(st, sm, 2)
    st.rayons[sm].parcel(4).defenseurs = [sm, sm]
    st.rayons[sm].parcel(4).duel = True
    st.duel_en_reserve = False
    st.rayons[sm].abatteuse.pos = 4
    _put_on_track(st, sm, MACHINE_ABATTEUSE, 5)
    _run_assaut_col(st, 5)
    assert st.rayons[sm].abatteuse.pos == 2
    assert _has_card_op(st, "#01", "RECUL_CAIMAN")
    assert audit_invariants(st) == []


def test_card_02_jaguar() -> None:
    st = _new_cand_state("#02")
    sm = st.config.seat_of(PEUPLE_MAMMIFERES)
    sr = st.config.seat_of(PEUPLE_REPTILES)
    assert sm is not None and sr is not None
    ts = st.tiles["#02"]
    ts.status = STATUS_ACTIF

    # Négatif : aucun Défenseur présent -> pas d'entrée au sac
    assert _run_stage(st, "3_OUVERTURE_ASSAUT", ETIQ_OUVERTURE, ("#02",)) == []
    assert ts.in_bag is False

    # Positif : entre au sac (rend Défenseur), puis piochée à l'Écoute -> retour En jeu + Oubli
    _take_from_hand(st, sm, 1)
    ts.occupants = [sm]
    _run_stage(
        st,
        "3_OUVERTURE_ASSAUT",
        ETIQ_OUVERTURE,
        ("#02",),
        pick=lambda r: ("ENTRER_SAC",),
    )
    assert ts.in_bag is True
    assert JAGUAR_BAG_PIECE in st.bag
    assert st.hands[sm] == 2
    assert _has_card_op(st, "#02", "ENTREE_SAC")
    assert audit_invariants(st) == []

    # Simulation de pioche au sac + Ouverture -> retour + Oubli obligatoire (0 arrêt si 1 cible)
    st.bag.remove(JAGUAR_BAG_PIECE)
    ts.drawn_by_seat = sm
    _put_on_track(st, sr, MACHINE_ABATTEUSE, 3)
    reqs = _run_stage(st, "3_OUVERTURE_ASSAUT", ETIQ_OUVERTURE, ("#02",))
    assert reqs == []  # 1 cible -> auto-résolution 0 arrêt
    assert ts.in_bag is False
    assert st.rayons[sr].abatteuse.track_col == 0
    assert _has_card_op(st, "#02", "OUBLI_MACHINE")
    assert audit_invariants(st) == []


def test_card_03_atele() -> None:
    st = _new_cand_state("#03")
    sm = st.config.seat_of(PEUPLE_MAMMIFERES)
    assert sm is not None
    ts = st.tiles["#03"]
    ts.status = STATUS_ACTIF
    # Négatif : pas de Défenseur
    assert _run_stage(st, "3_OUVERTURE_ASSAUT", ETIQ_OUVERTURE, ("#03",)) == []

    # Positif : déploie en rang 4 + amène le Duel
    _take_from_hand(st, sm, 1)
    ts.occupants = [sm]
    _run_stage(
        st,
        "3_OUVERTURE_ASSAUT",
        ETIQ_OUVERTURE,
        ("#03",),
        pick=lambda r: ("PARCELLE", sm, 4) if r.context == "CAND_03_DEPLOY" else ("AMENER_DUEL", sm, 4),
    )
    assert sm in st.rayons[sm].parcel(4).defenseurs
    assert st.rayons[sm].parcel(4).duel is True
    assert st.duel_en_reserve is False
    assert _has_card_op(st, "#03", "AMENER_DUEL")
    assert audit_invariants(st) == []


def test_card_04_harpie_feroce() -> None:
    st = _new_cand_state("#04")
    sm = st.config.seat_of(PEUPLE_MAMMIFERES)
    so = st.config.seat_of(PEUPLE_OISEAUX)
    assert sm is not None and so is not None
    ts = st.tiles["#04"]
    ts.status = STATUS_ACTIF
    _take_from_hand(st, so, 1)
    ts.occupants = [so]

    # Négatif : 2 machines sur la même case -> aucune n'est seule -> 0 Oubli
    _put_on_track(st, sm, MACHINE_ABATTEUSE, 2)
    _put_on_track(st, so, MACHINE_ABATTEUSE, 2)
    _run_stage(st, "3_OUVERTURE_ASSAUT", ETIQ_OUVERTURE, ("#04",))
    assert st.rayons[sm].abatteuse.track_col == 2

    # Positif : machine seule (portée table, facultatif -> PASSER inclus)
    _put_on_track(st, so, MACHINE_ABATTEUSE, 0)
    reqs = _run_stage(
        st,
        "3_OUVERTURE_ASSAUT",
        ETIQ_OUVERTURE,
        ("#04",),
        pick=lambda r: ("OUBLIER", sm, MACHINE_ABATTEUSE),
    )
    assert len(reqs) == 1 and ("PASSER",) in reqs[0].options
    assert st.rayons[sm].abatteuse.track_col == 0
    assert _has_card_op(st, "#04", "OUBLI_MACHINE")
    assert st.metrics.tile_activations.get("#04", 0) >= 1
    assert audit_invariants(st) == []


def test_card_05_toucan_toco() -> None:
    st = _new_cand_state("#05")
    sr = st.config.seat_of(PEUPLE_REPTILES)
    so = st.config.seat_of(PEUPLE_OISEAUX)
    assert sr is not None and so is not None
    ts = st.tiles["#05"]
    ts.status = STATUS_ACTIF
    _take_from_hand(st, so, 1)
    ts.occupants = [so]

    # Négatif : aucune machine sur piste
    assert _run_stage(st, "3_OUVERTURE_ASSAUT", ETIQ_OUVERTURE, ("#05",)) == []

    # Positif : décale de +1 puis déploie sur secteur de la machine
    _put_on_track(st, sr, MACHINE_ABATTEUSE, 3)
    _run_stage(
        st,
        "3_OUVERTURE_ASSAUT",
        ETIQ_OUVERTURE,
        ("#05",),
        pick=lambda r: ("DECALER", sr, MACHINE_ABATTEUSE, 1) if r.context == "CAND_05_SHIFT" else ("PARCELLE", sr, 2),
    )
    assert st.rayons[sr].abatteuse.track_col == 4
    assert so in st.rayons[sr].parcel(2).defenseurs
    assert _has_card_op(st, "#05", "DECALAGE_MACHINE")
    assert audit_invariants(st) == []


def test_card_06_iguane_vert() -> None:
    st = _new_cand_state("#06")
    sr = st.config.seat_of(PEUPLE_REPTILES)
    so = st.config.seat_of(PEUPLE_OISEAUX)
    assert sr is not None and so is not None
    ts = st.tiles["#06"]
    ts.status = STATUS_ACTIF
    # Négatif : aucun Défenseur
    assert _run_stage(st, "3_OUVERTURE_ASSAUT", ETIQ_OUVERTURE, ("#06",)) == []

    # Positif : recule Abatteuse 2 -> 1 puis déploie sur secteur
    _take_from_hand(st, sr, 1)
    ts.occupants = [sr]
    st.rayons[so].abatteuse.pos = 3
    _run_stage(
        st,
        "3_OUVERTURE_ASSAUT",
        ETIQ_OUVERTURE,
        ("#06",),
        pick=lambda r: ("RECULER", so, MACHINE_ABATTEUSE) if r.context == "CAND_06_RECUL" else ("PARCELLE", so, 1),
    )
    assert st.rayons[so].abatteuse.pos == 2
    assert sr in st.rayons[so].parcel(1).defenseurs
    assert _has_card_op(st, "#06", "RECUL_MACHINE")
    assert audit_invariants(st) == []


def test_card_07_tapir() -> None:
    st = _new_cand_state("#07")
    sm = st.config.seat_of(PEUPLE_MAMMIFERES)
    assert sm is not None
    # Parcelle 1 uniquement en souche
    p1 = st.rayons[sm].parcel(1)
    p1.arbres_debout = 0
    p1.souches = 1
    # Négatif : À construire -> 0 bonus
    st.tiles["#07"].status = STATUS_A_CONSTRUIRE
    st.candidat_decompte_bonus = 0
    _run_stage(st, "4_DERNIERE_ACCALMIE", ETIQ_DECOMPTE, ("#07",))
    assert st.candidat_decompte_bonus == 0

    # Positif : En jeu -> +1 Repousse
    st.tiles["#07"].status = STATUS_ACTIF
    _run_stage(st, "4_DERNIERE_ACCALMIE", ETIQ_DECOMPTE, ("#07",))
    assert st.candidat_decompte_bonus == 1
    assert _has_card_op(st, "#07", "BONUS_REPOUSSE_SOUCHES")


def test_card_08_boto() -> None:
    st = _new_cand_state("#08")
    sm = st.config.seat_of(PEUPLE_MAMMIFERES)
    se = st.config.seat_of(PEUPLE_ENTITES)
    assert sm is not None and se is not None
    ts = st.tiles["#08"]
    ts.status = STATUS_ACTIF

    # Négatif : réserve d'Anneaux vide
    old_res = st.reserve_anneaux
    st.reserve_anneaux = 0
    assert _run_stage(st, "3_OUVERTURE_ASSAUT", ETIQ_OUVERTURE, ("#08",)) == []
    st.reserve_anneaux = old_res

    # Positif : 0 place, entre au sac pour poser 1 Anneau sur Bulldozer sans Anneau
    st.rayons[se].bulldozer.anneaux = 0
    _run_stage(
        st,
        "3_OUVERTURE_ASSAUT",
        ETIQ_OUVERTURE,
        ("#08",),
        pick=lambda r: ("POSER_ANNEAU", se, MACHINE_BULLDOZER),
    )
    assert ts.in_bag is True
    assert st.rayons[se].bulldozer.anneaux == 1
    assert _has_card_op(st, "#08", "POSE_ANNEAU")
    assert audit_invariants(st) == []

    # Retour du sac à l'Ouverture : revient sur le lien et termine sa résolution sans redépart
    from engine.rng import BOTO_BAG_PIECE

    st.bag.remove(BOTO_BAG_PIECE)
    ts.drawn_by_seat = sm
    reqs_ret = _run_stage(st, "3_OUVERTURE_ASSAUT", ETIQ_OUVERTURE, ("#08",))
    assert reqs_ret == []
    assert ts.in_bag is False
    assert _has_card_op(st, "#08", "RETOUR_BOTO_LIEN")
    assert audit_invariants(st) == []


def test_card_09_anaconda_vert() -> None:
    st = _new_cand_state("#09")
    sr = st.config.seat_of(PEUPLE_REPTILES)
    sh = st.config.seat_of(PEUPLE_HUMAINS)
    assert sr is not None and sh is not None
    ts = st.tiles["#09"]
    ts.status = STATUS_ACTIF
    # Négatif : sans Défenseur
    assert _run_stage(st, "3_OUVERTURE_ASSAUT", ETIQ_OUVERTURE, ("#09",)) == []

    # Positif : glisse sous Bulldozer -> NO_AVANCE + déploie ses Défenseurs
    _take_from_hand(st, sr, 1)
    ts.occupants = [sr]
    bu_pos = st.rayons[sh].bulldozer.pos
    _run_stage(
        st,
        "3_OUVERTURE_ASSAUT",
        ETIQ_OUVERTURE,
        ("#09",),
        pick=lambda r: ("ANACONDA", sh, MACHINE_BULLDOZER),
    )
    assert st.candidat_anaconda_machine == (sh, MACHINE_BULLDOZER)
    assert "NO_AVANCE" in st.candidat_machine_flags[(sh, MACHINE_BULLDOZER)]
    assert sr in st.rayons[sh].parcel(bu_pos).defenseurs
    assert _has_card_op(st, "#09", "ANACONDA_BLOQUE")
    assert audit_invariants(st) == []


def test_card_10_matamata() -> None:
    st = _new_cand_state("#10")
    sr = st.config.seat_of(PEUPLE_REPTILES)
    assert sr is not None
    # Négatif : hors jeu -> pas de pose
    st.tiles["#10"].status = STATUS_A_CONSTRUIRE
    assert _run_stage(st, "4_CLOTURE", ETIQ_CLOTURE, ("#10",)) == []
    assert st.candidat_matamata_pos is None

    # Positif : pose en Clôture puis absorbe une Percée sans dégât (ni retrait Patron)
    st.tiles["#10"].status = STATUS_ACTIF
    _run_stage(st, "4_CLOTURE", ETIQ_CLOTURE, ("#10",), pick=lambda r: ("PARCELLE", sr, 2))
    assert st.candidat_matamata_pos == (sr, 2)
    assert st.rayons[sr].parcel(2).matamata_couvre is False
    _put_patron(st, sr)
    st.rayons[sr].abatteuse.pos = 2
    _put_on_track(st, sr, MACHINE_ABATTEUSE, 5)  # Sur place -> Percée sans défense
    before_trees = st.rayons[sr].parcel(2).arbres_debout
    _run_assaut_col(st, 5)
    assert st.rayons[sr].parcel(2).arbres_debout == before_trees
    assert st.patron_ray == sr
    assert st.tiles["#10"].status == STATUS_A_CONSTRUIRE
    assert st.candidat_matamata_pos is None
    assert _has_card_op(st, "#10", "BOUCLIER_MATAMATA")
    assert audit_invariants(st) == []


def test_card_11_ara_rouge() -> None:
    st = _new_cand_state("#11", "#23")
    so = st.config.seat_of(PEUPLE_OISEAUX)
    assert so is not None
    ts = st.tiles["#11"]
    ts.status = STATUS_ACTIF
    # Négatif : pas de Défenseur
    assert _run_stage(st, "3_OUVERTURE_ASSAUT", ETIQ_OUVERTURE, ("#11",)) == []

    # Positif : 1er Défenseur via #11 sur #23 (Tambour conservé sous C.1B), 2e Défenseur -> Tambour rendu
    _take_from_hand(st, so, 1)
    ts.occupants = [so]
    st.tiles["#23"].status = STATUS_ACTIF
    st.tiles["#23"].reve_col = 4
    st.tiles["#23"].tambour = True
    st.tambour_en_reserve = False
    _run_stage(
        st,
        "3_OUVERTURE_ASSAUT",
        ETIQ_OUVERTURE,
        ("#11",),
        pick=lambda r: ("REVE_HUMAINS", "#23"),
    )
    assert so in st.tiles["#23"].occupants
    assert st.tiles["#23"].tambour is True
    assert st.tambour_en_reserve is False
    # 2e vrai Défenseur sur #23 -> Tambour retourné en réserve
    _take_from_hand(st, so, 1)
    ts.occupants = [so]
    _run_stage(
        st,
        "3_OUVERTURE_ASSAUT",
        ETIQ_OUVERTURE,
        ("#11",),
        pick=lambda r: ("REVE_HUMAINS", "#23"),
    )
    assert len(st.tiles["#23"].occupants) == 2
    assert st.tiles["#23"].tambour is False
    assert st.tambour_en_reserve is True
    assert _has_card_op(st, "#11", "ARA_DEPLOY_REVE")
    assert audit_invariants(st) == []


def test_card_12_ibijau() -> None:
    st = _new_cand_state("#12", "#26")
    so = st.config.seat_of(PEUPLE_OISEAUX)
    se = st.config.seat_of(PEUPLE_ENTITES)
    assert so is not None and se is not None
    ts = st.tiles["#12"]
    ts.status = STATUS_ACTIF

    # Négatif : 2 jetons sur la même case (ou 1 seul jeton) -> aucun échange
    _put_on_track(st, so, MACHINE_ABATTEUSE, 3)
    _put_on_track(st, se, MACHINE_ABATTEUSE, 3)
    assert _run_stage(st, "3_OUVERTURE_ASSAUT", ETIQ_OUVERTURE, ("#12",)) == []

    # Positif : 0 place, échange de case entre 2 jetons (dont >= 1 de ce lien)
    _put_on_track(st, se, MACHINE_ABATTEUSE, 5)
    _run_stage(
        st,
        "3_OUVERTURE_ASSAUT",
        ETIQ_OUVERTURE,
        ("#12",),
        pick=lambda r: next(o for o in r.options if o[0] == "ECHANGER_JETONS"),
    )
    assert st.rayons[so].abatteuse.track_col == 5
    assert st.rayons[se].abatteuse.track_col == 3
    assert _has_card_op(st, "#12", "IBIJAU_ECHANGE_JETONS")
    assert audit_invariants(st) == []


def test_card_13_tamanoir() -> None:
    st = _new_cand_state("#13")
    sm = st.config.seat_of(PEUPLE_MAMMIFERES)
    si = st.config.seat_of(PEUPLE_INSECTES)
    assert sm is not None and si is not None
    ts = st.tiles["#13"]
    ts.status = STATUS_ACTIF
    st.rayons[sm].abatteuse.pos = 3
    # Négatif : 0 Insecte en forêt sur ce lien
    for p in st.rayons[si].parcelles:
        p.insectes = 0
    assert _run_stage(st, "3_OUVERTURE_ASSAUT", ETIQ_OUVERTURE, ("#13",)) == []

    # Positif : 0 place, rend 1 Insecte du lien en réserve pour Reculer effectivement d'1 parcelle
    st.rayons[si].parcel(2).insectes = 1
    st.reserve_insectes = 4
    _run_stage(
        st,
        "3_OUVERTURE_ASSAUT",
        ETIQ_OUVERTURE,
        ("#13",),
        pick=lambda r: ("RECULER", sm, MACHINE_ABATTEUSE),
    )
    assert st.rayons[sm].abatteuse.pos == 2
    assert st.rayons[si].parcel(2).insectes == 0
    assert st.reserve_insectes == 5
    assert _has_card_op(st, "#13", "TAMANOIR_RECUL")
    assert audit_invariants(st) == []


def test_card_14_teju() -> None:
    st = _new_cand_state("#14")
    sr = st.config.seat_of(PEUPLE_REPTILES)
    assert sr is not None
    ts = st.tiles["#14"]
    ts.status = STATUS_ACTIF
    # Négatif : sans Défenseur
    assert _run_stage(st, "3_OUVERTURE_ASSAUT", ETIQ_OUVERTURE, ("#14",)) == []

    # Positif : déploie et échange 1 Piège contre 2 Insectes de réserve
    _take_from_hand(st, sr, 1)
    ts.occupants = [sr]
    piege_r = next(p.rang for p in st.rayons[sr].parcelles if p.piege)
    old_ins = st.reserve_insectes
    _run_stage(
        st,
        "3_OUVERTURE_ASSAUT",
        ETIQ_OUVERTURE,
        ("#14",),
        pick=lambda r: ("PARCELLE", sr, 4)
        if r.context == "CAND_14_DEPLOY"
        else ("ECHANGE", sr, piege_r, 2, sr, 4),
    )
    assert st.rayons[sr].parcel(piege_r).piege is False
    assert st.rayons[sr].parcel(4).insectes == 2
    assert st.reserve_insectes == old_ins - 2
    assert _has_card_op(st, "#14", "TEJU_PIEGE_INSECTES")
    assert audit_invariants(st) == []


def test_card_15_colibri() -> None:
    from analysis.lecteurs_v1.journal_io import validate_fact_journal

    # Négatif 1 : aucun jeton Machine du lien sur 2..6 (uniquement en case 1 et hors lien)
    st = _new_cand_state("#15")
    so = st.config.seat_of(PEUPLE_OISEAUX)
    si = st.config.seat_of(PEUPLE_INSECTES)
    other = next(s for s in range(st.config.n_players) if s not in (so, si))
    assert so is not None and si is not None
    ts = st.tiles["#15"]
    ts.status = STATUS_ACTIF
    _put_on_track(st, so, MACHINE_ABATTEUSE, 1)
    _put_on_track(st, other, MACHINE_BULLDOZER, 4)
    assert _run_stage(st, "3_OUVERTURE_ASSAUT", ETIQ_OUVERTURE, ("#15",)) == []

    # Négatif 2 : réserve d'Insectes vide -> 0 arrêt
    _put_on_track(st, si, MACHINE_BULLDOZER, 4)
    old_res = st.reserve_insectes
    st.reserve_insectes = 0
    assert _run_stage(st, "3_OUVERTURE_ASSAUT", ETIQ_OUVERTURE, ("#15",)) == []
    st.reserve_insectes = old_res

    # Négatif 3 : sonde 3 bras (neutralized_tiles / hidden_neutralized_tiles) -> 0 arrêt
    for vis_neut, hid_neut in (
        (frozenset({"#15"}), frozenset()),
        (frozenset(), frozenset({"#15"})),
    ):
        st_n = GameState(
            GameConfig(
                peuples=st.config.peuples,
                difficulty="NORMAL",
                ruleset_profile=RULESET_PROFILE_CANDIDAT,
                neutralized_tiles=vis_neut,
                hidden_neutralized_tiles=hid_neut,
            )
        )
        st_n.tiles["#15"].status = STATUS_ACTIF
        _put_on_track(st_n, st_n.config.seat_of(PEUPLE_OISEAUX) or 0, MACHINE_ABATTEUSE, 3)
        assert _run_stage(st_n, "3_OUVERTURE_ASSAUT", ETIQ_OUVERTURE, ("#15",)) == []

    # Positif 1 : PASSER possible sans altérer l'état
    res_before = st.reserve_insectes
    ins_so4_before = st.rayons[so].parcel(4).insectes
    reqs_pass = _run_stage(
        st, "3_OUVERTURE_ASSAUT", ETIQ_OUVERTURE, ("#15",), pick=lambda r: ("PASSER",)
    )
    assert len(reqs_pass) == 1
    opts = reqs_pass[0].options
    assert ("PASSER",) in opts
    # Jeton Oiseaux en case 1 exclu, jeton hors lien exclu, jeton Insectes en case 4 inclus
    assert not any(o[0] == "COLIBRI_DECALER_POSER" and o[1] == PEUPLE_OISEAUX for o in opts)
    assert not any(
        o[0] == "COLIBRI_DECALER_POSER" and o[1] == st.config.peuples[other] for o in opts
    )
    assert ("COLIBRI_DECALER_POSER", PEUPLE_INSECTES, MACHINE_BULLDOZER, PEUPLE_OISEAUX, 4) in opts
    assert st.rayons[si].machine(MACHINE_BULLDOZER).track_col == 4
    assert st.reserve_insectes == res_before
    assert st.rayons[so].parcel(4).insectes == ins_so4_before

    # Positif 2 : décalage 4 -> 3 sur jeton Insectes + pose d'1 Insecte de la réserve sur (so, 4)
    _run_stage(
        st,
        "3_OUVERTURE_ASSAUT",
        ETIQ_OUVERTURE,
        ("#15",),
        pick=lambda r: ("COLIBRI_DECALER_POSER", PEUPLE_INSECTES, MACHINE_BULLDOZER, PEUPLE_OISEAUX, 4),
    )
    assert st.rayons[si].machine(MACHINE_BULLDOZER).track_col == 3
    assert st.reserve_insectes == res_before - 1
    assert st.rayons[so].parcel(4).insectes == ins_so4_before + 1
    assert _has_card_op(st, "#15", "COLIBRI_DECALER_POSER")
    assert audit_invariants(st) == []

    # Positif 3 : décalage d'un jeton Oiseaux + pose sur secteur Insectes + contrôle M0.1
    st2 = _new_cand_state("#15")
    so2 = st2.config.seat_of(PEUPLE_OISEAUX)
    si2 = st2.config.seat_of(PEUPLE_INSECTES)
    assert so2 is not None and si2 is not None
    st2.tiles["#15"].status = STATUS_ACTIF
    _put_on_track(st2, so2, MACHINE_ABATTEUSE, 2)
    res2_before = st2.reserve_insectes
    ins_si2_before = st2.rayons[si2].parcel(2).insectes
    _run_stage(
        st2,
        "3_OUVERTURE_ASSAUT",
        ETIQ_OUVERTURE,
        ("#15",),
        pick=lambda r: ("COLIBRI_DECALER_POSER", PEUPLE_OISEAUX, MACHINE_ABATTEUSE, PEUPLE_INSECTES, 2),
    )
    assert st2.rayons[so2].machine(MACHINE_ABATTEUSE).track_col == 1
    assert st2.reserve_insectes == res2_before - 1
    assert st2.rayons[si2].parcel(2).insectes == ins_si2_before + 1
    assert st2.fact_journal is not None
    rep, _ = validate_fact_journal(st2.fact_journal.to_dict(), strict_details=True)
    assert rep.ok_details and not rep.detail_errors
    assert rep.anomalies == ("result_absent",)
    op15 = next(
        op for op in st2.fact_journal.operations if op["action"] == "COLIBRI_DECALER_POSER"
    )
    assert "col_avant=2;col_apres=1;" in op15["detail"]
    assert audit_invariants(st2) == []


# =====================================================================
# 3. Les 5 Nids (#16..#20) — Positif + Négatif
# =====================================================================


def test_card_16_termitiere_cathedrale() -> None:
    st = _new_cand_state("#16")
    sm = st.config.seat_of(PEUPLE_MAMMIFERES)
    assert sm is not None
    ts = st.tiles["#16"]
    ts.status = STATUS_ACTIF
    ts.nid_pos = (sm, 1)
    st.rayons[sm].parcel(1).nid_id = "#16"

    # Négatif : réserve d'Insectes vide -> pas de Ponte
    old_res = st.reserve_insectes
    st.reserve_insectes = 0
    _run_stage(st, "4_CLOTURE", ETIQ_CLOTURE, ("#16",))
    assert st.rayons[sm].parcel(1).insectes == 0
    st.reserve_insectes = old_res

    # Positif : Ponte en Clôture + maintien de TOUS les Insectes après Parade
    _run_stage(st, "4_CLOTURE", ETIQ_CLOTURE, ("#16",))
    assert st.rayons[sm].parcel(1).insectes == 1
    assert _has_card_op(st, "#16", "PONTE_NID")
    st.rayons[sm].parcel(1).insectes += 1
    st.reserve_insectes -= 1
    st.rayons[sm].abatteuse.pos = 1
    _put_on_track(st, sm, MACHINE_ABATTEUSE, 5)  # Sur place -> Force 2, 2 Insectes = Parade
    _run_assaut_col(st, 5)
    assert st.rayons[sm].parcel(1).insectes == 2
    assert _has_card_op(st, "#16", "TERMITIERE_MAINTIEN_INSECTES")
    assert audit_invariants(st) == []


def test_card_17_bivouac_legionnaires() -> None:
    st = _new_cand_state("#17")
    sr = st.config.seat_of(PEUPLE_REPTILES)
    assert sr is not None
    ts = st.tiles["#17"]
    ts.status = STATUS_ACTIF
    ts.nid_pos = (sr, 1)
    st.rayons[sr].parcel(1).nid_id = "#17"
    st.rayons[sr].abatteuse.pos = 4
    _put_on_track(st, sr, MACHINE_ABATTEUSE, 3)

    # Négatif : seulement 1 Insecte sur la parcelle -> impossible
    st.rayons[sr].parcel(1).insectes = 1
    st.reserve_insectes -= 1
    assert _run_stage(st, "3_OUVERTURE_ASSAUT", ETIQ_OUVERTURE, ("#17",)) == []

    # Positif : 2 Insectes -> Oubli + déplacement du Nid sous la machine
    st.rayons[sr].parcel(1).insectes = 2
    st.reserve_insectes -= 1
    _run_stage(
        st,
        "3_OUVERTURE_ASSAUT",
        ETIQ_OUVERTURE,
        ("#17",),
        pick=lambda r: ("OUBLIER", sr, MACHINE_ABATTEUSE),
    )
    assert st.rayons[sr].abatteuse.track_col == 0
    assert ts.nid_pos == (sr, 4)
    assert st.rayons[sr].parcel(4).nid_id == "#17"
    assert _has_card_op(st, "#17", "BIVOUAC_DEPLACE_NID")
    assert audit_invariants(st) == []


def test_card_18_guepier_hautes_cimes() -> None:
    st = _new_cand_state("#18")
    so = st.config.seat_of(PEUPLE_OISEAUX)
    assert so is not None
    ts = st.tiles["#18"]
    ts.status = STATUS_ACTIF
    ts.nid_pos = (so, 1)
    st.rayons[so].parcel(1).nid_id = "#18"

    # Négatif : réserve d'Insectes vide
    old_res = st.reserve_insectes
    st.reserve_insectes = 0
    assert _run_stage(st, "4_CLOTURE", ETIQ_CLOTURE, ("#18",)) == []
    st.reserve_insectes = old_res

    # Positif : Ponte libre sur parcelle 4 (pas sa propre parcelle 1)
    _run_stage(st, "4_CLOTURE", ETIQ_CLOTURE, ("#18",), pick=lambda r: ("PARCELLE", so, 4))
    assert st.rayons[so].parcel(1).insectes == 0
    assert st.rayons[so].parcel(4).insectes == 1
    assert _has_card_op(st, "#18", "GUEPIER_PONTE_LIBRE")
    assert audit_invariants(st) == []


def test_card_19_ruche_melipones() -> None:
    st = _new_cand_state("#19")
    sh = st.config.seat_of(PEUPLE_HUMAINS)
    si = st.config.seat_of(PEUPLE_INSECTES)
    assert sh is not None and si is not None
    ts = st.tiles["#19"]
    ts.status = STATUS_ACTIF
    ts.nid_pos = (sh, 1)
    st.rayons[sh].parcel(1).nid_id = "#19"
    st.rayons[sh].parcel(1).insectes = 1
    st.reserve_insectes -= 1

    # Négatif : jeton partagé sur la même case -> non éligible
    _put_on_track(st, sh, MACHINE_ABATTEUSE, 2)
    _put_on_track(st, si, MACHINE_ABATTEUSE, 2)
    assert _run_stage(st, "3_OUVERTURE_ASSAUT", ETIQ_OUVERTURE, ("#19",)) == []

    # Positif : jeton seul -> Oubli
    _put_on_track(st, si, MACHINE_ABATTEUSE, 0)
    _run_stage(
        st,
        "3_OUVERTURE_ASSAUT",
        ETIQ_OUVERTURE,
        ("#19",),
        pick=lambda r: ("OUBLIER", sh, MACHINE_ABATTEUSE),
    )
    assert st.rayons[sh].abatteuse.track_col == 0
    assert st.rayons[sh].parcel(1).insectes == 0
    assert _has_card_op(st, "#19", "OUBLI_MACHINE")
    assert audit_invariants(st) == []


def test_card_20_jardins_coupe_feuilles() -> None:
    st = _new_cand_state("#20")
    se = st.config.seat_of(PEUPLE_ENTITES)
    assert se is not None
    ts = st.tiles["#20"]
    ts.status = STATUS_ACTIF
    ts.nid_pos = (se, 1)
    st.rayons[se].parcel(1).nid_id = "#20"
    if st.rayons[se].abatteuse.anneaux == 0:
        st.rayons[se].abatteuse.anneaux = 1
        st.reserve_anneaux -= 1
    _put_on_track(st, se, MACHINE_ABATTEUSE, 3)

    # Négatif : 0 Insecte ici
    assert _run_stage(st, "3_OUVERTURE_ASSAUT", ETIQ_OUVERTURE, ("#20",)) == []

    # Positif : rend 1 Insecte pour Oublier machine avec Anneau (Anneau conservé !)
    st.rayons[se].parcel(1).insectes = 1
    st.reserve_insectes -= 1
    _run_stage(
        st,
        "3_OUVERTURE_ASSAUT",
        ETIQ_OUVERTURE,
        ("#20",),
        pick=lambda r: ("OUBLI_ANNEAU", se, MACHINE_ABATTEUSE),
    )
    assert st.rayons[se].abatteuse.track_col == 0
    assert st.rayons[se].abatteuse.anneaux == 1
    assert _has_card_op(st, "#20", "OUBLI_MACHINE")
    assert audit_invariants(st) == []


# =====================================================================
# 4. Les 10 Rêves (#21..#30) — Positif + Négatif
# =====================================================================


def test_card_21_reve_guerriere() -> None:
    st = _new_cand_state("#21")
    sm = st.config.seat_of(PEUPLE_MAMMIFERES)
    sh = st.config.seat_of(PEUPLE_HUMAINS)
    assert sm is not None and sh is not None
    ts = st.tiles["#21"]
    ts.status = STATUS_ACTIF
    ts.reve_col = 4

    # Négatif : Tambour seul (0 vrai Défenseur)
    ts.tambour = True
    st.tambour_en_reserve = False
    assert _run_stage(st, "3_OUVERTURE_ASSAUT", ETIQ_OUVERTURE, ("#21",)) == []

    # Positif : vrai Défenseur + Tambour -> déploie et rend le Tambour en réserve
    _take_from_hand(st, sh, 1)
    ts.occupants = [sh]
    _run_stage(
        st,
        "3_OUVERTURE_ASSAUT",
        ETIQ_OUVERTURE,
        ("#21",),
        pick=lambda r: ("DEPLOYER_GROUPE", sm, 3),
    )
    assert sh in st.rayons[sm].parcel(3).defenseurs
    assert ts.tambour is False
    assert st.tambour_en_reserve is True
    assert _has_card_op(st, "#21", "GUERRIERE_DEPLOY")
    assert audit_invariants(st) == []


def test_card_22_reve_activiste() -> None:
    st = _new_cand_state("#22")
    sh = st.config.seat_of(PEUPLE_HUMAINS)
    sr = st.config.seat_of(PEUPLE_REPTILES)
    assert sh is not None and sr is not None
    ts = st.tiles["#22"]
    ts.status = STATUS_ACTIF
    ts.reve_col = 3

    # Négatif : 0 vrai Défenseur
    assert _run_stage(st, "3_OUVERTURE_ASSAUT", ETIQ_OUVERTURE, ("#22",)) == []

    # Positif : pose 1 Piège pris en réserve sur parcelle sans Piège du lien
    _take_from_hand(st, sh, 1)
    ts.occupants = [sh]
    old_res = st.reserve_pieges
    _run_stage(
        st,
        "3_OUVERTURE_ASSAUT",
        ETIQ_OUVERTURE,
        ("#22",),
        pick=lambda r: ("RESERVE", sh, 2),
    )
    assert st.rayons[sh].parcel(2).piege is True
    assert st.reserve_pieges == old_res - 1
    assert _has_card_op(st, "#22", "ACTIVISTE_PIEGE_RESERVE")
    assert audit_invariants(st) == []


def test_card_23_reve_cheffe() -> None:
    st = _new_cand_state("#23", "#11")
    sh = st.config.seat_of(PEUPLE_HUMAINS)
    assert sh is not None
    ts = st.tiles["#23"]
    ts.status = STATUS_ACTIF
    ts.reve_col = 4

    # Négatif : seulement 1 place prise
    _take_from_hand(st, sh, 1)
    ts.occupants = [sh]
    assert _run_stage(st, "3_OUVERTURE_ASSAUT", ETIQ_OUVERTURE, ("#23",)) == []

    # Positif : 2 places prises (1 vrai + Tambour) -> met en jeu #11 (portée globale table)
    ts.tambour = True
    st.tambour_en_reserve = False
    _run_stage(
        st,
        "3_OUVERTURE_ASSAUT",
        ETIQ_OUVERTURE,
        ("#23",),
        pick=lambda r: ("METTRE_EN_JEU", "#11"),
    )
    assert st.tiles["#11"].status == STATUS_ACTIF
    assert _has_card_op(st, "#23", "CHEFFE_BATIT_GARDIEN")
    assert audit_invariants(st) == []


def test_card_24_reve_chamane() -> None:
    st = _new_cand_state("#24")
    sh = st.config.seat_of(PEUPLE_HUMAINS)
    se = st.config.seat_of(PEUPLE_ENTITES)
    assert sh is not None and se is not None
    ts = st.tiles["#24"]
    ts.status = STATUS_ACTIF
    ts.reve_col = 3

    # Négatif : machine déjà sur la même case 3
    _take_from_hand(st, sh, 1)
    ts.occupants = [sh]
    _put_on_track(st, se, MACHINE_ABATTEUSE, 3)
    assert _run_stage(st, "3_OUVERTURE_ASSAUT", ETIQ_OUVERTURE, ("#24",)) == []

    # Positif : attire jeton depuis la case 5 vers la case 3
    _put_on_track(st, se, MACHINE_ABATTEUSE, 5)
    _run_stage(
        st,
        "3_OUVERTURE_ASSAUT",
        ETIQ_OUVERTURE,
        ("#24",),
        pick=lambda r: ("ATTIRER", se, MACHINE_ABATTEUSE),
    )
    assert st.rayons[se].abatteuse.track_col == 3
    assert _has_card_op(st, "#24", "CHAMANE_DEPLACE_JETON")
    assert audit_invariants(st) == []


def test_card_25_reve_petite_fille() -> None:
    st = _new_cand_state("#25")
    sh = st.config.seat_of(PEUPLE_HUMAINS)
    sm = st.config.seat_of(PEUPLE_MAMMIFERES)
    assert sh is not None and sm is not None
    st.rayons[sh].parcel(2).insectes += 2
    st.rayons[sm].parcel(3).insectes += 1  # hors lien #25 : compté sous C.3A !
    st.reserve_insectes -= 3
    expected_ins = sum(
        px.insectes for rs in st.config.universal_seats for px in st.rayons[rs].parcelles
    )

    # Négatif : À construire -> 0 bonus
    st.tiles["#25"].status = STATUS_A_CONSTRUIRE
    st.candidat_decompte_bonus = 0
    _run_stage(st, "4_DERNIERE_ACCALMIE", ETIQ_DECOMPTE, ("#25",))
    assert st.candidat_decompte_bonus == 0

    # Positif : En jeu -> +expected_ins Repousse (tous les Insectes de la table en forêt)
    st.tiles["#25"].status = STATUS_ACTIF
    st.tiles["#25"].reve_col = 2
    _run_stage(st, "4_DERNIERE_ACCALMIE", ETIQ_DECOMPTE, ("#25",))
    assert st.candidat_decompte_bonus == expected_ins
    assert _has_card_op(st, "#25", "BONUS_REPOUSSE_INSECTES")


def test_card_26_esprit_pas_inverses() -> None:
    st = _new_cand_state("#26")
    sm = st.config.seat_of(PEUPLE_MAMMIFERES)
    se = st.config.seat_of(PEUPLE_ENTITES)
    assert sm is not None and se is not None
    ts = st.tiles["#26"]
    ts.status = STATUS_ACTIF
    ts.reve_col = 4

    # Négatif : 0 vrai Défenseur
    assert _run_stage(st, "3_OUVERTURE_ASSAUT", ETIQ_OUVERTURE, ("#26",)) == []

    # Positif : marque Bulldozer en case 3 (Devant, 1 pas) -> recule 4->3 et drapeau nettoyé après Combat
    _take_from_hand(st, se, 1)
    ts.occupants = [se]
    st.rayons[sm].bulldozer.pos = 4
    # Négatif C.2-Socle §6 : case 5 (Sur place, avance == 0) non proposée
    _put_on_track(st, sm, MACHINE_BULLDOZER, 5)
    assert _run_stage(st, "3_OUVERTURE_ASSAUT", ETIQ_OUVERTURE, ("#26",)) == []

    _put_on_track(st, sm, MACHINE_BULLDOZER, 3)
    _run_stage(
        st,
        "3_OUVERTURE_ASSAUT",
        ETIQ_OUVERTURE,
        ("#26",),
        pick=lambda r: ("INVERSER", sm, MACHINE_BULLDOZER),
    )
    assert "PAS_INVERSES" in st.candidat_machine_flags[(sm, MACHINE_BULLDOZER)]
    _run_assaut_col(st, 3)
    assert st.rayons[sm].bulldozer.pos == 3
    assert "PAS_INVERSES" not in st.candidat_machine_flags.get((sm, MACHINE_BULLDOZER), set())
    assert _has_card_op(st, "#26", "PAS_INVERSES_RECUL")
    assert audit_invariants(st) == []


def test_card_27_mere_eaux_noires() -> None:
    st = _new_cand_state("#27")
    sr = st.config.seat_of(PEUPLE_REPTILES)
    se = st.config.seat_of(PEUPLE_ENTITES)
    assert sr is not None and se is not None
    ts = st.tiles["#27"]
    ts.status = STATUS_ACTIF
    ts.reve_col = 4

    # Négatif : 0 vrai Défenseur
    assert _run_stage(st, "3_OUVERTURE_ASSAUT", ETIQ_OUVERTURE, ("#27",)) == []

    # Positif : échange 1 Piège posé contre 1 Anneau de réserve sur Bulldozer
    _take_from_hand(st, se, 1)
    ts.occupants = [se]
    pr = next(p.rang for p in st.rayons[sr].parcelles if p.piege)
    st.rayons[sr].bulldozer.anneaux = 0
    _run_stage(
        st,
        "3_OUVERTURE_ASSAUT",
        ETIQ_OUVERTURE,
        ("#27",),
        pick=lambda r: ("PIEGE_VERS_ANNEAU", sr, pr, sr, MACHINE_BULLDOZER),
    )
    assert st.rayons[sr].parcel(pr).piege is False
    assert st.rayons[sr].bulldozer.anneaux == 1
    assert _has_card_op(st, "#27", "ECHANGE_PIEGE_VERS_ANNEAU")
    assert audit_invariants(st) == []


def test_card_28_siffleur_brumes() -> None:
    st = _new_cand_state("#28")
    se = st.config.seat_of(PEUPLE_ENTITES)
    assert se is not None
    ts = st.tiles["#28"]
    ts.status = STATUS_ACTIF
    _take_from_hand(st, se, 1)
    ts.occupants = [se]

    # Négatif : déjà en case 1 -> aucune case libre à gauche
    ts.reve_col = 1
    assert _run_stage(st, "3_OUVERTURE_ASSAUT", ETIQ_OUVERTURE, ("#28",)) == []

    # Positif : glisse de la case 5 à la case 2
    ts.reve_col = 5
    _run_stage(
        st,
        "3_OUVERTURE_ASSAUT",
        ETIQ_OUVERTURE,
        ("#28",),
        pick=lambda r: ("COL", 2),
    )
    assert ts.reve_col == 2
    assert _has_card_op(st, "#28", "SIFFLEUR_GLISSE")
    assert audit_invariants(st) == []


def test_card_29_aieule_ecorce() -> None:
    st = _new_cand_state("#29")
    sh = st.config.seat_of(PEUPLE_HUMAINS)
    se = st.config.seat_of(PEUPLE_ENTITES)
    assert sh is not None and se is not None
    ts = st.tiles["#29"]
    ts.status = STATUS_ACTIF
    ts.reve_col = 4

    # Négatif : Tambour seul (1 place) -> pas d'Oubli
    ts.tambour = True
    st.tambour_en_reserve = False
    _put_on_track(st, se, MACHINE_ABATTEUSE, 4)
    _run_assaut_col(st, 4)
    assert st.fact_journal is not None
    assert not _has_card_op(st, "#29", "OUBLI_MACHINE")
    assert all(op["action"] != "OUBLI_MACHINE" for op in st.fact_journal.operations)

    # Positif : 1 vrai Défenseur + Tambour sur #29 en case 4 -> Oubli + Glisse max 1 case (4 -> 3)!
    _put_on_track(st, se, MACHINE_ABATTEUSE, 4)
    ts.reve_col = 4
    _take_from_hand(st, sh, 1)
    ts.occupants = [sh]
    ts.tambour = True
    st.tambour_en_reserve = False
    _run_assaut_col(st, 4)
    assert st.rayons[se].abatteuse.track_col == 0
    assert ts.reve_col == 3
    assert audit_invariants(st) == []


def test_card_30_tisseur_lucioles() -> None:
    st = _new_cand_state("#30", "#25")
    se = st.config.seat_of(PEUPLE_ENTITES)
    si = st.config.seat_of(PEUPLE_INSECTES)
    sh = st.config.seat_of(PEUPLE_HUMAINS)
    assert se is not None and si is not None and sh is not None
    sc = GameScenario.generate(777)

    # Négatif : À construire -> Entités/Insectes restent cachés
    st.tiles["#30"].status = STATUS_A_CONSTRUIRE
    candidat_run_ecoute(st, sc)
    obs_h_off = st.make_observation(sh)
    assert obs_h_off.seat_draws[se].is_public is False or obs_h_off.seat_draws[se].infiltre_returned_owner is not None
    assert not _has_card_op(st, "#30", "REVELATION_ENTITES_INSECTES")

    # Positif : En jeu -> Entités/Insectes publics à l'Écoute + trace journal P3_CARTE
    st2 = _new_cand_state("#30", "#25")
    st2.tiles["#30"].status = STATUS_ACTIF
    st2.tiles["#30"].reve_col = 5
    candidat_run_ecoute(st2, sc)
    _run_stage(st2, "1_ECOUTE", ETIQ_ECOUTE, ("#30",))
    obs_h_on = st2.make_observation(sh)
    assert obs_h_on.seat_draws[se].is_public is True
    assert obs_h_on.seat_draws[si].is_public is True
    assert _has_card_op(st2, "#30", "REVELATION_ENTITES_INSECTES")


# =====================================================================
# 5. Interactions ordonnées 01 -> 30 & Clôture 4.2 -> 4.3
# =====================================================================


def test_interaction_11_ara_complete_23_cheffe_sans_retour_arriere() -> None:
    # Cas A : #11 Ara complète #23 Cheffe au rang 11 -> #23 s'exécute ensuite au rang 23
    st = _new_cand_state("#11", "#23")
    so = st.config.seat_of(PEUPLE_OISEAUX)
    sh = st.config.seat_of(PEUPLE_HUMAINS)
    assert so is not None and sh is not None
    st.tiles["#11"].status = STATUS_ACTIF
    st.tiles["#23"].status = STATUS_ACTIF
    st.tiles["#23"].reve_col = 4
    _take_from_hand(st, so, 1)
    _take_from_hand(st, sh, 1)
    st.tiles["#11"].occupants = [so]
    st.tiles["#23"].occupants = [sh]
    # Une autre tuile Humains/Oiseaux À construire pour que #23 la bâtisse
    build_target = next(
        t
        for t in st.config.active_tiles
        if t not in ("#11", "#23")
        and st.config.peuples[st.config.tile_lien_seats(t)[0]] in (PEUPLE_HUMAINS, PEUPLE_OISEAUX)
    )
    st.tiles[build_target].status = STATUS_A_CONSTRUIRE

    def pick_a(req):
        if req.context == "CAND_11_DEPLOY":
            return ("REVE_HUMAINS", "#23")
        if req.context == "CAND_23_CHEFFE":
            return ("METTRE_EN_JEU", build_target)
        return req.options[0]

    _run_stage(st, "3_OUVERTURE_ASSAUT", ETIQ_OUVERTURE, ("#11", "#23"), pick=pick_a)
    assert len(st.tiles["#23"].occupants) == 2
    assert st.tiles[build_target].status == STATUS_ACTIF
    assert _has_card_op(st, "#11", "ARA_DEPLOY_REVE")
    assert _has_card_op(st, "#23", "CHEFFE_BATIT")

    # Cas B : #23 Cheffe bâtit #11 Ara au rang 23 -> aucun retour au rang 11 !
    st_b = _new_cand_state("#11", "#23")
    st_b.tiles["#11"].status = STATUS_A_CONSTRUIRE
    st_b.tiles["#23"].status = STATUS_ACTIF
    st_b.tiles["#23"].reve_col = 4
    _take_from_hand(st_b, sh, 1)
    st_b.tiles["#23"].occupants = [sh]
    st_b.tiles["#23"].tambour = True
    st_b.tambour_en_reserve = False
    _take_from_hand(st_b, so, 1)
    st_b.tiles["#11"].occupants = [so]
    _run_stage(
        st_b,
        "3_OUVERTURE_ASSAUT",
        ETIQ_OUVERTURE,
        ("#11", "#23"),
        pick=lambda r: ("METTRE_EN_JEU", "#11"),
    )
    assert st_b.tiles["#11"].status == STATUS_ACTIF
    assert not _has_card_op(st_b, "#11", "ARA_DEPLOY")


def test_interaction_24_chamane_attire_sur_reve_et_isolation_04_19() -> None:
    st = _new_cand_state("#24", "#29")
    sh = st.config.seat_of(PEUPLE_HUMAINS)
    se = st.config.seat_of(PEUPLE_ENTITES)
    assert sh is not None and se is not None
    # #24 attire Abatteuse de case 5 vers case 3 (occupée par #29 avec 1 vrai + Tambour)
    st.tiles["#24"].status = STATUS_ACTIF
    st.tiles["#24"].reve_col = 3
    _take_from_hand(st, sh, 1)
    st.tiles["#24"].occupants = [sh]
    _put_on_track(st, se, MACHINE_ABATTEUSE, 5)
    _run_stage(
        st,
        "3_OUVERTURE_ASSAUT",
        ETIQ_OUVERTURE,
        ("#24",),
        pick=lambda r: ("ATTIRER", se, MACHINE_ABATTEUSE),
    )
    assert st.rayons[se].abatteuse.track_col == 3
    # Remplace #24 par #29 en case 3 pour vérifier l'Oubli en Assaut
    st.tiles["#24"].status = STATUS_A_CONSTRUIRE
    st.tiles["#24"].reve_col = 0
    st.tiles["#24"].occupants.clear()
    st.hands[sh] += 1
    st.tiles["#29"].status = STATUS_ACTIF
    st.tiles["#29"].reve_col = 3
    _take_from_hand(st, sh, 1)
    st.tiles["#29"].occupants = [sh]
    st.tiles["#29"].tambour = True
    st.tambour_en_reserve = False
    _run_assaut_col(st, 3)
    assert st.rayons[se].abatteuse.track_col == 0
    assert audit_invariants(st) == []

    # Isolation : #02 retire 1 des 2 jetons en case 2 -> #04 peut alors Oublier le 2e jeton devenu seul
    st2 = _new_cand_state("#02", "#04")
    sm = st2.config.seat_of(PEUPLE_MAMMIFERES)
    so = st2.config.seat_of(PEUPLE_OISEAUX)
    sr = st2.config.seat_of(PEUPLE_REPTILES)
    assert sm is not None and so is not None and sr is not None
    st2.tiles["#02"].status = STATUS_ACTIF
    st2.tiles["#02"].in_bag = True
    st2.tiles["#02"].drawn_by_seat = sm
    st2.tiles["#04"].status = STATUS_ACTIF
    _take_from_hand(st2, so, 1)
    st2.tiles["#04"].occupants = [so]
    _put_on_track(st2, sr, MACHINE_ABATTEUSE, 2)
    _put_on_track(st2, sm, MACHINE_ABATTEUSE, 2)
    _run_stage(
        st2,
        "3_OUVERTURE_ASSAUT",
        ETIQ_OUVERTURE,
        ("#02", "#04"),
        pick=lambda r: ("OUBLIER", sr, MACHINE_ABATTEUSE)
        if r.context == "CAND_02_OUBLI"
        else next(o for o in r.options if o[0] == "OUBLIER"),
    )
    assert st2.rayons[sr].abatteuse.track_col == 0
    assert st2.rayons[sm].abatteuse.track_col == 0
    assert audit_invariants(st2) == []


def test_cloture_4_2_construction_puis_4_3_effet_immediat() -> None:
    st = _new_cand_state("#01", "#16")
    sm = st.config.seat_of(PEUPLE_MAMMIFERES)
    sr = st.config.seat_of(PEUPLE_REPTILES)
    si = st.config.seat_of(PEUPLE_INSECTES)
    assert sm is not None and sr is not None and si is not None
    _take_from_hand(st, sm, 1)
    _take_from_hand(st, sr, 1)
    _take_from_hand(st, si, 2)
    st.tiles["#01"].occupants = [sr, sm]
    st.tiles["#16"].occupants = [si, si]
    st.etape = "4_CLOTURE"
    init_turn_cursor(st, "CAND_STEP4_CONSTRUCTIONS_INIT")
    for _ in range(30):
        req = advance_until_decision(
            st, GameScenario.generate(55), stop_at_stage="CAND_STEP4_MENAGE"
        )
        if req is None:
            break
        apply_decision(st, req.options[0], None, actor_seat=req.seat, request_id=req.request_id)
    assert st.tiles["#01"].status == STATUS_ACTIF
    assert st.caiman_pos is not None
    assert st.tiles["#16"].status == STATUS_ACTIF
    assert st.tiles["#16"].nid_pos is not None
    nr, np = st.tiles["#16"].nid_pos
    assert st.rayons[nr].parcel(np).insectes == 1
    assert audit_invariants(st) == []


def test_end_to_end_30_cards_coverage() -> None:
    # Sélectionne un ensemble minimal de cercles couvrant les 30 cartes
    covered: set[str] = set()
    chosen_circles: list[tuple[str, ...]] = []
    for c in ALL_197_CIRCLES:
        if len(c.peuples) == 6 and not set(c.active_tiles).issubset(covered):
            chosen_circles.append(c.peuples)
            covered.update(c.active_tiles)
            if len(covered) == 30:
                break
    assert len(covered) == 30

    for idx, peuples in enumerate(chosen_circles):
        cfg = GameConfig(
            peuples=peuples,
            difficulty="NORMAL" if idx % 2 == 0 else "DIFFICILE",
            ruleset_profile=RULESET_PROFILE_CANDIDAT,
            central_card_override="AUTO",
        )
        sc = GameScenario.generate(990000 + idx)
        for agent_kind in ("B0_UNIFORME", "B3_ATTENTIF"):
            st = GameState(cfg, record_journal=True)
            res = play_game(
                st, sc, make_agent(agent_kind, bot_seed=3300 + idx), check_invariants=True
            )
            assert res.tour_fin >= 1
            assert audit_invariants(st) == []
            assert_assaut_pauses_valid(st)


def test_joint_color_choices_and_twist_21_and_relay_23() -> None:
    # 1) #05 Toucan : 2 couleurs différentes -> choix conjoint PARCELLE_COULEUR
    st = _new_cand_state("#05")
    sr = st.config.seat_of(PEUPLE_REPTILES)
    so = st.config.seat_of(PEUPLE_OISEAUX)
    assert sr is not None and so is not None
    st.tiles["#05"].status = STATUS_ACTIF
    _take_from_hand(st, sr, 1)
    _take_from_hand(st, so, 1)
    st.tiles["#05"].occupants = [sr, so]
    _put_on_track(st, sr, MACHINE_ABATTEUSE, 3)
    seen_05: list[Any] = []

    def pick_05(r: Any) -> Any:
        seen_05.append((r.context, r.options))
        if r.context == "CAND_05_SHIFT":
            return ("DECALER", sr, MACHINE_ABATTEUSE, 1)
        if r.context == "CAND_05_DEPLOY":
            return next(o for o in r.options if o[0] == "PARCELLE_COULEUR" and o[1] == PEUPLE_OISEAUX) if any(o[0] == "PARCELLE_COULEUR" for o in r.options) else r.options[0]
        return r.options[0]

    _run_stage(st, "3_OUVERTURE_ASSAUT", ETIQ_OUVERTURE, ("#05",), pick=pick_05)
    assert any(ctx == "CAND_05_DEPLOY" and any(o[0] == "PARCELLE_COULEUR" for o in opts) for ctx, opts in seen_05)
    assert audit_invariants(st) == []

    # 2) #21 La Guerrière : 3 occupants + PASSER
    # 2a) Sans Entités sur un Rêve -> auto-résolution à 0 clic (invariant)
    st2a = _new_cand_state("#21", "#05")
    sm_a = st2a.config.seat_of(PEUPLE_MAMMIFERES)
    sh_a = st2a.config.seat_of(PEUPLE_HUMAINS)
    so_a = st2a.config.seat_of(PEUPLE_OISEAUX)
    assert sm_a is not None and sh_a is not None and so_a is not None
    st2a.tiles["#21"].status = STATUS_ACTIF
    st2a.tiles["#21"].reve_col = 4
    _take_from_hand(st2a, sm_a, 1)
    _take_from_hand(st2a, sh_a, 1)
    _take_from_hand(st2a, so_a, 1)
    st2a.tiles["#21"].occupants = [sm_a, so_a, sh_a]
    seen_21a: list[str] = []

    def pick_21a(r: Any) -> Any:
        seen_21a.append(r.context)
        if r.context == "CAND_21_GUERRIERE":
            return ("PASSER",)
        return r.options[0]

    _run_stage(st2a, "3_OUVERTURE_ASSAUT", ETIQ_OUVERTURE, ("#21",), pick=pick_21a)
    assert "SURPLUS_OUVERTURE" not in seen_21a
    assert len(st2a.tiles["#21"].occupants) == 2
    assert sum(st2a.surplus_debout) == 1
    assert audit_invariants(st2a) == []

    # 2b) Avec Entités parmi les 3 occupants -> déclenche SURPLUS_OUVERTURE
    st2 = _new_cand_state("#21", "#24")
    sm = st2.config.seat_of(PEUPLE_MAMMIFERES)
    sh = st2.config.seat_of(PEUPLE_HUMAINS)
    se2 = st2.config.seat_of(PEUPLE_ENTITES)
    assert sm is not None and sh is not None and se2 is not None
    st2.tiles["#21"].status = STATUS_ACTIF
    st2.tiles["#21"].reve_col = 4
    _take_from_hand(st2, sm, 1)
    _take_from_hand(st2, sh, 1)
    _take_from_hand(st2, se2, 1)
    st2.tiles["#21"].occupants = [sm, se2, sh]
    seen_21: list[str] = []

    def pick_21(r: Any) -> Any:
        seen_21.append(r.context)
        if r.context == "CAND_21_GUERRIERE":
            return ("PASSER",)
        return r.options[0]

    _run_stage(st2, "3_OUVERTURE_ASSAUT", ETIQ_OUVERTURE, ("#21",), pick=pick_21)
    assert "SURPLUS_OUVERTURE" in seen_21
    assert len(st2.tiles["#21"].occupants) == 2
    assert sum(st2.surplus_debout) == 1
    assert audit_invariants(st2) == []

    # 3) #23 La Cheffe : met en jeu un Nid #16 -> relais immédiat CAND_NID_VIA_23 par le Protecteur (Insectes)
    st3 = _new_cand_state("#23", "#16")
    sh3 = st3.config.seat_of(PEUPLE_HUMAINS)
    si3 = st3.config.seat_of(PEUPLE_INSECTES)
    assert sh3 is not None and si3 is not None
    st3.tiles["#23"].status = STATUS_ACTIF
    st3.tiles["#23"].reve_col = 5
    _take_from_hand(st3, sh3, 1)
    st3.tiles["#23"].occupants = [sh3]
    st3.tiles["#23"].tambour = True
    st3.tambour_en_reserve = False
    st3.tiles["#16"].status = STATUS_A_CONSTRUIRE
    seen_23: list[tuple[str, int]] = []

    def pick_23(r: Any) -> Any:
        seen_23.append((r.context, r.seat))
        if r.context == "CAND_23_CHEFFE":
            return ("METTRE_EN_JEU", "#16")
        return r.options[0]

    _run_stage(st3, "3_OUVERTURE_ASSAUT", ETIQ_OUVERTURE, ("#23",), pick=pick_23)
    assert ("CAND_NID_VIA_23", si3) in seen_23
    assert st3.tiles["#16"].status == STATUS_ACTIF
    assert st3.tiles["#16"].nid_pos is not None
    nr, np = st3.tiles["#16"].nid_pos
    assert "#16" in st3.rayons[nr].parcel(np).nids
    assert audit_invariants(st3) == []


def test_mise_en_place_defaut_v1_candidat_et_inertie_rc() -> None:
    from engine.state import PEUPLE_ENTITES, PEUPLE_REPTILES, RULESET_PROFILE_RC

    peuples = (
        PEUPLE_MAMMIFERES,
        PEUPLE_REPTILES,
        PEUPLE_OISEAUX,
        PEUPLE_HUMAINS,
        PEUPLE_ENTITES,
        PEUPLE_INSECTES,
    )
    cfg_cand = GameConfig(peuples=peuples, difficulty="NORMAL", ruleset_profile=RULESET_PROFILE_CANDIDAT)
    st_cand = GameState(cfg_cand)
    assert (cfg_cand.start_bulldozer, cfg_cand.start_abatteuse) == (2, 2)
    assert all((r.bulldozer.pos, r.abatteuse.pos) == (2, 2) for r in st_cand.rayons)
    assert all(r.parcel(1).arbres_debout == 1 for r in st_cand.rayons)
    sr = cfg_cand.seat_of(PEUPLE_REPTILES)
    si = cfg_cand.seat_of(PEUPLE_INSECTES)
    se = cfg_cand.seat_of(PEUPLE_ENTITES)
    assert sr is not None and si is not None and se is not None
    assert [p.rang for p in st_cand.rayons[sr].parcelles if p.piege] == [3]
    assert st_cand.reserve_pieges == 2
    assert [(p.rang, p.insectes) for p in st_cand.rayons[si].parcelles if p.insectes] == [(3, 1)]
    assert st_cand.reserve_insectes == 4
    assert st_cand.rayons[se].abatteuse.anneaux == 1
    assert st_cand.reserve_anneaux == 2
    assert audit_invariants(st_cand) == []

    # Inertie stricte v1.0-rc
    cfg_rc = GameConfig(peuples=peuples, difficulty="NORMAL", ruleset_profile=RULESET_PROFILE_RC)
    st_rc = GameState(cfg_rc)
    assert (cfg_rc.start_bulldozer, cfg_rc.start_abatteuse) == (1, 2)
    assert all((r.bulldozer.pos, r.abatteuse.pos) == (1, 2) for r in st_rc.rayons)
    assert st_rc.reserve_pieges == 1
    assert [(p.rang, p.insectes) for p in st_rc.rayons[si].parcelles if p.insectes] == [
        (2, 1),
        (3, 1),
    ]
    assert st_rc.reserve_insectes == 3
    assert audit_invariants(st_rc) == []


def test_symetrie_colibri_15_toutes_familles_bots() -> None:
    from analysis.lecteurs_v1.journal_io import validate_fact_journal
    from bots.famille3 import RolloutAgent
    from engine.assises import ALL_394_ORIENTED_CIRCLES

    cid = next(c.circle_id for c in ALL_197_CIRCLES if c.n_players == 3 and "#15" in c.active_tiles)
    direct, miroir = (oc.peuples for oc in ALL_394_ORIENTED_CIRCLES if oc.circle_id == cid)
    rot1 = direct[1:] + direct[:1]

    for idx, bot_kind in enumerate(("B0_UNIFORME", "B1_DEBUTANT", "B3_ATTENTIF", "B4_EXPERT", "B6_ROLLOUT")):
        sc_seed = 41500 + idx * 31
        bt_seed = 815 + idx
        outcomes: list[tuple[int, str, int, tuple[int, ...]]] = []
        for orient in (direct, miroir, rot1):
            cfg = GameConfig(
                peuples=orient,
                difficulty="NORMAL",
                ruleset_profile=RULESET_PROFILE_CANDIDAT,
                central_card_override="#15",
            )
            st = GameState(cfg, record_journal=True)
            ag = make_agent(bot_kind, bot_seed=bt_seed)
            res = play_game(st, GameScenario.generate(sc_seed), ag, check_invariants=True)
            assert audit_invariants(st) == []
            assert_assaut_pauses_valid(st)
            if isinstance(ag, RolloutAgent):
                assert ag.decisions_non_retrouvees == 0
            assert st.fact_journal is not None
            rep, _ = validate_fact_journal(st.fact_journal.to_dict(), strict_details=True)
            assert rep.ok_contrat and rep.ok_comptable and rep.ok_details and not rep.detail_errors
            by_peuple = tuple(
                st.rayons[st.config.seat_of(p) or 0].total_arbres()
                for p in sorted(orient)
            )
            outcomes.append((res.tour_fin, res.outcome, res.score_final, by_peuple))
        assert outcomes[0] == outcomes[1] == outcomes[2], (bot_kind, outcomes)


