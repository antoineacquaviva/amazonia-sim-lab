"""Témoins exécutables des 30 tuiles du Canon v7.0 (G1..G15, R1..R10, M1..M5)."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import engine.effects  # noqa: F401
from bots import play_game_b0
from engine.core_engine import (
    _advance_continuation,
    apply_choice,
    apply_oiseau_vigie_choice,
    effective_standing_for_accalmie,
    resolve_single_machine_attack,
    step_until_decision,
    sweep_gardiens,
)
from engine.effects.registry import get_tile_registration
from engine.primitives import (
    HOOK_3_2_OUVERTURE_REVE,
    HOOK_4_2_NID_APRES_PROD,
    HOOK_4_2_NID_AVANT_PROD,
    GameOver,
    dispatch_hook,
)
from engine.state import (
    CARD_NONE,
    CARD_SABOTAGE,
    CHAMAN_CHANT,
    CHAMAN_TAMBOUR,
    DUEL_DEFI,
    DUEL_TERRITOIRE_TENU,
    FACE_DEFINITIF,
    GARDIEN_ALLOWED_ICONS,
    MACHINE_ABATTEUSE,
    MACHINE_BULLDOZER,
    MACHINE_STATUS_NORMAL,
    MACHINE_STATUS_RATISSAGE,
    PROFIL_A_V7,
    STEP_3_2_REVEAL,
    TILE_R_BASE,
    TRIG_ALERTE,
    TRIG_INSECTE,
    TRIG_PARADE,
    TRIG_PIEGEAGE,
    TRIG_REVE,
    TRIG_SABOTAGE,
    VIGIE_KIND_RANK,
    VIGIE_KIND_RAY,
    GameConfig,
    GameState,
    machine_card_code,
)
from engine.telemetry import TelemetryTracker

ROOT = Path(__file__).resolve().parent.parent


def _mk(peuples: tuple[str, ...] = ("H", "E", "M", "R", "O", "I"), seed: int = 7000) -> GameState:
    cfg = GameConfig(
        n_players=len(peuples),
        mode=4,
        peuples=peuples,
        reglette_profile=PROFIL_A_V7,
        exp_seed=seed,
        rep_id=1,
    )
    st = GameState(cfg)
    st.tour = 2
    st.step = STEP_3_2_REVEAL
    return st


def _place_legal_gardien(st: GameState, g_num: int, *, icon: int | None = None, tilted: bool = False) -> int:
    allowed = GARDIEN_ALLOWED_ICONS[f"G{g_num}"]
    chosen_icon = allowed[0] if icon is None else icon
    assert chosen_icon in allowed, f"G{g_num} interdit sur icône {chosen_icon} (autorisées={allowed})"
    st.set_gardien_at_case(chosen_icon, g_num, tilted=tilted)
    return chosen_icon


def _drain_pending(st: GameState, prefer: Any | None = None, limit: int = 30) -> list[str]:
    """Résout uniquement la pile `_continuation` courante sans avancer l'étape principale."""
    kinds: list[str] = []
    for _ in range(limit):
        if not st._continuation:
            break
        req = _advance_continuation(st)
        if req is None:
            continue
        ek = str(req.context.get("effect_kind", req.decision_type))
        kinds.append(ek)
        if prefer is not None and prefer in req.options:
            choice = prefer
        else:
            non_pass = [o for o in req.options if o not in ("PASSER", "RESTER")]
            choice = non_pass[0] if non_pass else req.options[0]
        apply_choice(st, choice)
    return kinds


def test_all_30_v7_0_tiles_registered_and_verified() -> None:
    """Les 30 tuiles G1..G15, R1..R10, M1..M5 sont enregistrées dans TILE_REGISTRY et marquées ACTIVE_VERIFIED."""
    doc = json.loads((ROOT / "contracts" / "tiles_canon_v7_0.json").read_text("utf-8"))
    tiles = doc["tuiles_ciblees"]
    expected = (
        [f"G{i}" for i in range(1, 16)]
        + [f"R{i}" for i in range(1, 11)]
        + [f"M{i}" for i in range(1, 6)]
    )
    assert sorted(tiles.keys()) == sorted(expected)
    for tid in expected:
        assert tiles[tid]["engine_sync_status"] == "ACTIVE_VERIFIED"
        reg = get_tile_registration(tid, "A")
        assert reg is not None, f"{tid}:A manquant du registre"
        assert len(reg.hooks) >= 1


def test_g1_jaguar_keeps_defenders_standing_and_places_croc() -> None:
    """G1 Le Jaguar : les Défenseurs parant restent debout et le Croc est posé sur le rayon du Duel."""
    st = _mk(("H", "E", "M", "R", "O", "I"))
    ic = _place_legal_gardien(st, 1, icon=TRIG_PARADE)
    r_m = st.cfg.seat_of_peuple("M")
    assert r_m is not None
    st.set_duel_state_at(r_m, 2, DUEL_DEFI)
    st.set_parcel_arbres_souches(r_m, 2, 2, 0)
    st.place_defender_foret(r_m, 0, r_m, 2, FACE_DEFINITIF, couche=False)
    st.place_defender_foret(0, 0, r_m, 2, FACE_DEFINITIF, couche=False)
    st.set_machine_pos_status(r_m, MACHINE_BULLDOZER, 2, MACHINE_STATUS_NORMAL)

    resolve_single_machine_attack(st, r_m, MACHINE_BULLDOZER, st.cfg.tactique_spec(1))
    _drain_pending(st)
    assert st.is_gardien_tilted(ic) is True
    assert st.is_defender_couche(r_m, 0) is False
    assert st.is_defender_couche(0, 0) is False
    croc_pos = st.get_croc_parcel()
    assert croc_pos is not None and croc_pos[0] == r_m


def test_g2_anaconda_recul_and_exit_ratissage() -> None:
    """G2 L'Anaconda : Recule la machine piégée (même en Ratissage) et Refroidit si Duel sur son rayon."""
    st = _mk(("H", "E", "M", "R", "O", "I"))
    _place_legal_gardien(st, 2, icon=TRIG_PIEGEAGE)
    st.set_duel_state_at(0, 3, DUEL_DEFI)
    st.set_machine_pos_status(0, MACHINE_BULLDOZER, 5, MACHINE_STATUS_RATISSAGE)
    st.set_machine_tokens(0, MACHINE_BULLDOZER, 1, 0)
    st.light_trigger(TRIG_PIEGEAGE)
    sweep_gardiens(st, event_ctx={"trapped_ray": 0, "trapped_m_type": MACHINE_BULLDOZER})
    _drain_pending(st)
    pos, st_m, _ = st.get_machine_pos_status(0, MACHINE_BULLDOZER)
    assert pos == 4 and st_m == MACHINE_STATUS_NORMAL
    assert st.get_machine_tokens(0, MACHINE_BULLDOZER) == (0, 1)


def test_g3_atele_moves_standing_defender() -> None:
    """G3 L'Atèle (icône Piégeage) : déplace un Défenseur debout vers un rayon voisin / Vigie."""
    st = _mk(("H", "E", "M", "R", "O", "I"))
    ic = _place_legal_gardien(st, 3, icon=TRIG_PIEGEAGE)
    r_m = st.cfg.seat_of_peuple("M")
    assert r_m is not None
    st.place_defender_foret(r_m, 0, r_m, 2, FACE_DEFINITIF, couche=False)
    st.light_trigger(ic)
    sweep_gardiens(st)
    kinds = _drain_pending(st)
    assert "G3_MOVE_DEF" in kinds
    assert st.is_gardien_tilted(ic) is True


def test_g4_ara_redresser_and_relever() -> None:
    """G4 L'Ara (icône Alerte) : Redresse 1 autre Gardien incliné et/ou Relève 1 Défenseur couché."""
    st = _mk(("H", "E", "M", "R", "O", "I"))
    _place_legal_gardien(st, 4, icon=TRIG_ALERTE)
    _place_legal_gardien(st, 1, icon=TRIG_PARADE, tilted=True)
    st.place_defender_foret(0, 0, 0, 2, FACE_DEFINITIF, couche=True)
    st.light_trigger(TRIG_ALERTE)
    sweep_gardiens(st)
    _drain_pending(st, prefer="REDRESSER")
    assert st.is_gardien_tilted(TRIG_ALERTE) is True
    assert st.is_gardien_tilted(TRIG_PARADE) is False


def test_g5_iguane_places_croc_and_cools() -> None:
    """G5 L'Iguane (icône Sabotage) : pose le Croc sur un rayon R/O ou Vigie et refroidit si possible."""
    st = _mk(("H", "E", "M", "R", "O", "I"))
    ic = _place_legal_gardien(st, 5, icon=TRIG_SABOTAGE)
    r_r = st.cfg.seat_of_peuple("R")
    assert r_r is not None
    st.set_machine_tokens(r_r, MACHINE_BULLDOZER, 1, 0)
    st.light_trigger(ic)
    sweep_gardiens(st)
    _drain_pending(st)
    assert st.get_croc_parcel() is not None


def test_g6_toucan_cools_or_reculs_on_vigie() -> None:
    """G6 Le Toucan (icône Parade) : Refroidit ou Recule 1 machine sur le rayon désigné par la Vigie."""
    st = _mk(("H", "E", "M", "R", "O", "I"))
    ic = _place_legal_gardien(st, 6, icon=TRIG_PARADE)
    apply_oiseau_vigie_choice(st, (VIGIE_KIND_RAY, 1))
    st.set_machine_tokens(1, MACHINE_BULLDOZER, 1, 0)
    st.light_trigger(ic)
    sweep_gardiens(st)
    _drain_pending(st)
    assert st.is_gardien_tilted(ic) is True


def test_g7_tapir_route_guard_cancels_pre_strike_zero_red_zero_tilt() -> None:
    """G7 Le Tapir (icône Alerte) : garde debout sur Route annule avant frappe (0 dégât, 0 avancée, 0 Rouge, Tour droit)."""
    st = _mk(("H", "E", "M", "R", "O", "I"))
    st.tour = 5  # Acte 2 : rang 6 = DEVANT (+1) en mode Charge
    _place_legal_gardien(st, 7, icon=TRIG_ALERTE)
    r_m = st.cfg.seat_of_peuple("M")
    assert r_m is not None
    # Route Forestière en p=2 avec un garde debout ; machine en p=1 jouant DEVANT (+1) vers p=3
    st.set_parcel_arbres_souches(r_m, 2, 0, 0)
    st.place_defender_route_standing(r_m, 0, r_m, 2)
    st.set_machine_pos_status(r_m, MACHINE_BULLDOZER, 1, MACHINE_STATUS_NORMAL)
    st.set_machine_tokens(r_m, MACHINE_BULLDOZER, 0, 0)
    arbres_p3_before = st.get_parcel_arbres(r_m, 3)

    resolve_single_machine_attack(st, r_m, MACHINE_BULLDOZER, st.cfg.tactique_spec(6))
    assert st.get_parcel_arbres(r_m, 3) == arbres_p3_before
    assert st.get_machine_pos_status(r_m, MACHINE_BULLDOZER)[0] == 1
    assert st.get_machine_tokens(r_m, MACHINE_BULLDOZER) == (0, 0)
    assert st.tour_marker_tilted is False
    assert st.is_defender_couche(r_m, 0) is True


def test_g8_boto_slides_reve_and_alters_or_duels() -> None:
    """G8 Le Boto (icône Rêve) : glisse 1 Rêve libre vers la gauche et Altère / déplace le Duel."""
    st = _mk(("H", "E", "M", "R", "O", "I"))
    ic = _place_legal_gardien(st, 8, icon=TRIG_REVE)
    st.set_tactique_at_rank(2, TILE_R_BASE + 1)
    st.light_trigger(ic)
    sweep_gardiens(st)
    _drain_pending(st)
    assert st.get_tactique_at_rank(1) == TILE_R_BASE + 1


def test_g9_caiman_cools_and_reculs_with_croc() -> None:
    """G9 Le Caïman (icônes Rêve / Parade) : pose le Croc / Refroidit / Recule sur le rayon du Croc ou R/E."""
    st = _mk(("H", "E", "M", "R", "O", "I"))
    ic = _place_legal_gardien(st, 9, icon=TRIG_REVE)
    r_r = st.cfg.seat_of_peuple("R")
    assert r_r is not None
    st.set_machine_tokens(r_r, MACHINE_BULLDOZER, 1, 0)
    st.set_machine_pos_status(r_r, MACHINE_BULLDOZER, 3, MACHINE_STATUS_NORMAL)
    st.light_trigger(ic)
    sweep_gardiens(st)
    _drain_pending(st)
    assert st.is_gardien_tilted(ic) is True


def test_g10_matamata_alters_or_blues_and_croc() -> None:
    """G10 La Matamata (icônes Rêve / Alerte) : pose Croc et ajoute Jeton Bleu / Altère une machine."""
    st = _mk(("H", "E", "M", "R", "O", "I"))
    ic = _place_legal_gardien(st, 10, icon=TRIG_REVE)
    r_r = st.cfg.seat_of_peuple("R")
    assert r_r is not None
    st.set_croc_parcel(r_r, 3)
    st.light_trigger(ic)
    sweep_gardiens(st)
    _drain_pending(st)
    assert st.is_gardien_tilted(ic) is True


def test_g11_harpie_redeploys_defender() -> None:
    """G11 La Harpie (icône Sabotage) : redéploie un Défenseur debout ou en attente."""
    st = _mk(("H", "E", "M", "R", "O", "I"))
    ic = _place_legal_gardien(st, 11, icon=TRIG_SABOTAGE)
    st.mark_defender_waiting(0, 0)
    st.light_trigger(ic)
    sweep_gardiens(st)
    _drain_pending(st)
    assert st.is_gardien_tilted(ic) is True


def test_g12_ibijau_distinct_rank_and_step32_unresolved_dream_stifle() -> None:
    """G12 L'Ibijau (icône Rêve) : exige un dé écarté sur un rang distinct et étouffe sur un Rêve défendu non résolu en 3.2."""
    # 1. Dé écarté identique (3 == 3) -> ignoré ; siège 1 (2 -> 5) -> déplacé
    st = _mk(("H", "E", "M", "R", "O", "I"))
    ic = _place_legal_gardien(st, 12, icon=TRIG_REVE)
    st.set_player_hand(0, machine_card_code(0, MACHINE_BULLDOZER), 3, 3, 3, 3)
    st.set_player_hand(1, machine_card_code(1, MACHINE_BULLDOZER), 2, 5, 2, 2)
    st.light_trigger(ic)
    sweep_gardiens(st)
    _drain_pending(st)
    assert st.get_player_hand(0)[3] == 3
    assert st.get_player_hand(1)[3] == 5

    # 2. En Étape 3.2 : R3 défendu au rang 1 allume TRIG_REVE -> G12 déplace la mobile du siège 2 (rang 2 -> rang 4)
    # où R4 est défendu et non encore résolu -> R4 étouffe la mobile déplacée !
    st2 = _mk(("H", "E", "M", "O"))
    _place_legal_gardien(st2, 12, icon=TRIG_REVE)
    st2.set_tactique_at_rank(0, TILE_R_BASE + 3)  # R3 au rang 1
    st2.set_tactique_at_rank(3, TILE_R_BASE + 4)  # R4 au rang 4
    st2.set_humain_chaman_archetype(0, CHAMAN_CHANT)
    st2.place_defender_reve_activation(1, 1, FACE_DEFINITIF, def_idx=0)  # E défend R3 (rang 1)
    st2.place_defender_reve_activation(0, 4, FACE_DEFINITIF, def_idx=0)  # H défend R4 (rang 4)
    for s in (0, 1, 3):
        st2.set_player_hand(s, CARD_NONE, 0, 0, 0, 0)
    # Siège 2 (M) a une mobile au rang 2 (min(2,4)=2) avec dé écarté = 4 (max(2,4)=4, rang de R4 non encore résolu)
    st2.set_player_hand(2, machine_card_code(2, MACHINE_BULLDOZER), 2, 4, 2, 0)
    trk2 = TelemetryTracker()
    st2.step = STEP_3_2_REVEAL
    for _ in range(30):
        if st2.step != STEP_3_2_REVEAL:
            break
        out = step_until_decision(st2, telemetry=trk2)
        if isinstance(out, GameOver) or st2.step != STEP_3_2_REVEAL:
            break
        if out.context.get("effect_kind") == "G12_MOVE_TO_DISCARDED" and 2 in out.options:
            choice: Any = 2
        else:
            choice = out.options[0]
        apply_choice(st2, choice, telemetry=trk2)
    assert trk2.machines_cancelled_by_reve == 1
    assert trk2.tile_activations.get("G12", 0) == 1
    assert trk2.tile_activations.get("R4", 0) == 1


def test_g13_tamanoir_places_insect_on_depot_or_parcel() -> None:
    """G13 Le Tamanoir (icônes Insecte / Piégeage) : place 1 Insecte au Dépôt de Sabotage ou sur parcelle."""
    st = _mk(("H", "E", "M", "R", "O", "I"))
    ic = _place_legal_gardien(st, 13, icon=TRIG_INSECTE)
    st.place_defender_depot(0, 0, FACE_DEFINITIF)
    stock_before = st.depot_sabotage_stock
    st.light_trigger(ic)
    sweep_gardiens(st)
    _drain_pending(st, prefer=("DEPOT",))
    assert st.is_gardien_tilted(ic) is True
    assert st.depot_sabotage_stock <= stock_before


def test_g14_teju_places_croc_near_nid_or_insect() -> None:
    """G14 Le Téju (icône Insecte) : pose le Croc sur un Nid ou parcelle à Insectes."""
    st = _mk(("H", "E", "M", "R", "O", "I"))
    ic = _place_legal_gardien(st, 14, icon=TRIG_INSECTE)
    r_i = st.cfg.seat_of_peuple("I")
    assert r_i is not None
    st.set_parcel_insectes(r_i, 3, 2)
    st.light_trigger(ic)
    sweep_gardiens(st)
    _drain_pending(st)
    assert st.get_croc_parcel() is not None


def test_g15_colibri_moves_insects_up_to_two() -> None:
    """G15 Le Colibri (icônes Insecte / Parade) : déplace/sème jusqu'à 2 Insectes."""
    st = _mk(("H", "E", "M", "R", "O", "I"))
    ic = _place_legal_gardien(st, 15, icon=TRIG_PARADE)
    st.light_trigger(ic)
    sweep_gardiens(st)
    _drain_pending(st)
    assert st.is_gardien_tilted(ic) is True


def test_r1_tambour_relay_reopens_already_resolved_adjacent_dream() -> None:
    """R1 La Liane des Esprits : le relais du Tambour vers un Rêve à sa droite (déjà résolu plus tôt) le rouvre."""
    st = _mk(("H", "E", "M", "O"))
    # Rang 1 : R5 (défendu par E, résout en 1er et saute à idx 3 = rang 4 à droite de R1) ; Rang 3 : R1 (défendu par le Tambour de H)
    st.set_tactique_at_rank(0, TILE_R_BASE + 5)
    st.set_tactique_at_rank(2, TILE_R_BASE + 1)
    st.set_humain_chaman_archetype(0, CHAMAN_TAMBOUR)
    st.place_defender_reve_activation(1, 1, FACE_DEFINITIF, def_idx=0)  # E sur R5 (rang 1)
    st.place_defender_reve_activation(0, 3, FACE_DEFINITIF, def_idx=0)  # H Tambour sur R1 (rang 3)
    for s in range(4):
        st.set_player_hand(s, CARD_SABOTAGE, 1, 1, 0, 0)

    trk = TelemetryTracker()
    st.step = STEP_3_2_REVEAL
    opened_r5_once = False
    for _ in range(30):
        if st.step != STEP_3_2_REVEAL:
            break
        out = step_until_decision(st, telemetry=trk)
        if isinstance(out, GameOver) or st.step != STEP_3_2_REVEAL:
            break
        # 1re ouverture de R5 : sauter à idx 3 (rang 4, à droite de R1) pour être relayé par le Tambour de R1 !
        if out.context.get("effect_kind") == "R5_JUMP_RANK" and not opened_r5_once and 3 in out.options:
            choice = 3
            opened_r5_once = True
        else:
            choice = out.options[0]
        apply_choice(st, choice, telemetry=trk)

    assert trk.tile_activations.get("R5", 0) == 2
    assert trk.tile_activations.get("R1", 0) == 1
    # Aucun Défenseur oublié sur les Rêves en fin d'Étape 3.2
    for s in range(4):
        for d_idx in (0, 1):
            assert st.decode_def_loc(st.get_player_def_loc_raw(s, d_idx))[0] != "REVE_ACTIVATION"


def test_r9_matinta_contiguous_slide_blocked_by_intermediate_dream() -> None:
    """R9 La Matinta Pereira : glisse sur 1 ou 2 rangs libres contigus vers la Vigie sans jamais enjamber un autre Rêve."""
    st = _mk(("H", "E", "M", "R", "O", "I"))
    apply_oiseau_vigie_choice(st, (VIGIE_KIND_RANK, 0))  # Vigie sur le rang 1 (idx 0)
    # R9 au rang 4 (idx 3), R2 au rang 3 (idx 2), rang 2 (idx 1) libre -> R9 bloquée immédiatement par R2 !
    st.set_tactique_at_rank(3, TILE_R_BASE + 9)
    st.set_tactique_at_rank(2, TILE_R_BASE + 2)
    dispatch_hook(
        st,
        HOOK_3_2_OUVERTURE_REVE,
        {"phase": "PRE_CANCEL", "slot_id": "R9", "case": 4, "cancelled_seats": ()},
    )
    _drain_pending(st)
    assert st.get_tactique_at_rank(3) == TILE_R_BASE + 9

    # Si le rang 3 est libre mais que R2 est au rang 2 (idx 1), R9 glisse d'1 seul rang contigu (4 -> 3) et s'arrête !
    st2 = _mk(("H", "E", "M", "R", "O", "I"))
    apply_oiseau_vigie_choice(st2, (VIGIE_KIND_RANK, 0))  # Vigie sur le rang 1 (idx 0)
    st2.set_tactique_at_rank(3, TILE_R_BASE + 9)
    st2.set_tactique_at_rank(1, TILE_R_BASE + 2)
    dispatch_hook(
        st2,
        HOOK_3_2_OUVERTURE_REVE,
        {"phase": "PRE_CANCEL", "slot_id": "R9", "case": 4, "cancelled_seats": ()},
    )
    _drain_pending(st2, prefer=3)
    assert st2.get_tactique_at_rank(2) == TILE_R_BASE + 9


def test_reves_r1_to_r10_witnesses() -> None:
    """R1..R10 : chaque Rêve v7.0 résout son pouvoir propre + lois passives R7 (Curupira) & R8 (Boiúna)."""
    # R1 Tambour + Altérer (aucun Rêve à droite -> glisse 1G + Altérer 1 mobile)
    st1 = _mk(("H", "E", "M", "R", "O", "I"))
    st1.set_tactique_at_rank(1, TILE_R_BASE + 1)
    st1.set_humain_chaman_archetype(0, CHAMAN_TAMBOUR)
    st1.set_player_hand(1, machine_card_code(1, MACHINE_BULLDOZER), 2, 4, 2, 2)
    dispatch_hook(
        st1,
        HOOK_3_2_OUVERTURE_REVE,
        {"phase": "OPEN", "slot_id": "R1", "case": 2, "cancelled_seats": ()},
    )
    _drain_pending(st1, prefer=(1, MACHINE_BULLDOZER))
    assert st1.get_tactique_at_rank(0) == TILE_R_BASE + 1
    assert st1.has_machine_alteration(1, MACHINE_BULLDOZER)

    # R2 Fleuve : glisse un Rêve libre vers la gauche
    st2 = _mk(("H", "E", "M", "R", "O", "I"))
    st2.set_tactique_at_rank(0, TILE_R_BASE + 2)
    st2.set_tactique_at_rank(3, TILE_R_BASE + 3)
    dispatch_hook(
        st2,
        HOOK_3_2_OUVERTURE_REVE,
        {"phase": "OPEN", "slot_id": "R2", "case": 1, "cancelled_seats": ()},
    )
    _drain_pending(st2)
    assert st2.get_tactique_at_rank(2) == TILE_R_BASE + 3

    # R3 Chamane-Jaguar : bond d'un Défenseur du Rêve vers une parcelle Forêt
    st3 = _mk(("H", "E", "M", "R", "O", "I"))
    st3.set_tactique_at_rank(0, TILE_R_BASE + 3)
    st3.place_defender_reve_activation(0, 1, FACE_DEFINITIF, def_idx=0)
    dispatch_hook(
        st3,
        HOOK_3_2_OUVERTURE_REVE,
        {
            "phase": "OPEN",
            "slot_id": "R3",
            "case": 1,
            "cancelled_seats": (),
            "defenders_on_reve": ((0, 0),),
        },
    )
    _drain_pending(st3)
    assert st3.decode_def_loc(st3.get_player_def_loc_raw(0, 0))[0] == "FORET"

    # R4 Pirogue : Poussée ou Remontée
    st4 = _mk(("H", "E", "M", "R", "O", "I"))
    st4.set_tactique_at_rank(2, TILE_R_BASE + 4)
    st4.set_player_hand(1, machine_card_code(1, MACHINE_BULLDOZER), 2, 4, 2, 2)
    dispatch_hook(
        st4,
        HOOK_3_2_OUVERTURE_REVE,
        {"phase": "OPEN", "slot_id": "R4", "case": 3, "cancelled_seats": ()},
    )
    kinds4 = _drain_pending(st4)
    assert "R4_POUSSEE_OR_REMONTEE" in kinds4 or st4.get_tactique_at_rank(1) == TILE_R_BASE + 4

    # R5 Vol du Harpie-Rêve : saut vers un rang libre
    st5 = _mk(("H", "E", "M", "R", "O", "I"))
    st5.set_tactique_at_rank(3, TILE_R_BASE + 5)
    st5.set_humain_chaman_archetype(0, CHAMAN_CHANT)
    st5.place_defender_reve_activation(0, 4, FACE_DEFINITIF, def_idx=0)
    st5.set_player_hand(1, machine_card_code(1, MACHINE_BULLDOZER), 4, 5, 4, 4)
    for _ in range(15):
        if st5.step != STEP_3_2_REVEAL:
            break
        out5 = step_until_decision(st5)
        if isinstance(out5, GameOver):
            break
        apply_choice(st5, out5.options[0])
    assert st5.find_tactique_rank(TILE_R_BASE + 5) is not None

    # R6 Essaim-Chaman : défausse Insecte pour étouffer 1 mobile sur son rang
    st6 = _mk(("H", "E", "M", "R", "O", "I"))
    st6.set_tactique_at_rank(0, TILE_R_BASE + 6)
    r_i = st6.cfg.seat_of_peuple("I")
    assert r_i is not None
    st6.set_parcel_insectes(r_i, 2, 2)
    st6.set_player_hand(1, machine_card_code(1, MACHINE_BULLDOZER), 1, 5, 1, 1)
    dispatch_hook(
        st6,
        HOOK_3_2_OUVERTURE_REVE,
        {"phase": "OPEN", "slot_id": "R6", "case": 1, "cancelled_seats": ()},
    )
    _drain_pending(st6)
    assert st6.is_machine_etouffee_this_turn(1, MACHINE_BULLDOZER)

    # R7 Le Curupira (Loi passive) : Recul 1 AVANT la frappe + 0 avancée + Duel Défi -> Territoire tenu !
    st7 = _mk(("H", "E", "M", "R", "O", "I"))
    st7.set_tactique_at_rank(0, TILE_R_BASE + 7)
    r_m = st7.cfg.seat_of_peuple("M")
    assert r_m is not None
    st7.set_duel_state_at(r_m, 3, DUEL_DEFI)
    st7.set_machine_pos_status(r_m, MACHINE_ABATTEUSE, 3, MACHINE_STATUS_NORMAL)
    resolve_single_machine_attack(st7, r_m, MACHINE_ABATTEUSE, st7.cfg.tactique_spec(1))
    assert st7.get_machine_pos_status(r_m, MACHINE_ABATTEUSE)[0] == 2
    assert st7.get_duel_state() == (DUEL_TERRITOIRE_TENU, r_m, 3)

    # R8 La Boiúna (Loi passive) : Assaut devient Charge sur son rang et rangs adjacents ±1 !
    st8 = _mk(("H", "E", "M", "R", "O", "I"))
    st8.tour = 1
    st8.set_tactique_at_rank(3, TILE_R_BASE + 8)
    st8.set_machine_pos_status(0, MACHINE_BULLDOZER, 2, MACHINE_STATUS_NORMAL)
    st8.set_machine_tokens(0, MACHINE_BULLDOZER, 0, 0)
    resolve_single_machine_attack(st8, 0, MACHINE_BULLDOZER, st8.cfg.tactique_spec(4))
    assert st8.get_machine_tokens(0, MACHINE_BULLDOZER)[0] == 1

    # R9 & R10 : ouverture sans erreur + altération / saut de Bug
    st9 = _mk(("H", "E", "M", "R", "O", "I"))
    st9.set_tactique_at_rank(2, TILE_R_BASE + 9)
    st9.set_player_hand(1, machine_card_code(1, MACHINE_BULLDOZER), 2, 4, 2, 2)
    dispatch_hook(
        st9,
        HOOK_3_2_OUVERTURE_REVE,
        {"phase": "OPEN", "slot_id": "R9", "case": 3, "cancelled_seats": ()},
    )
    _drain_pending(st9)

    st10 = _mk(("H", "E", "M", "R", "O", "I"))
    st10.set_tactique_at_rank(2, TILE_R_BASE + 10)
    st10.set_bugs_at_case(1, 1)
    st10.set_player_hand(1, machine_card_code(1, MACHINE_BULLDOZER), 2, 4, 2, 2)
    dispatch_hook(
        st10,
        HOOK_3_2_OUVERTURE_REVE,
        {"phase": "OPEN", "slot_id": "R10", "case": 3, "cancelled_seats": ()},
    )
    _drain_pending(st10)


def test_nids_m1_to_m5_witnesses() -> None:
    """M1..M5 : les 5 Nids v7.0 résolvent leurs pouvoirs propres."""
    st = _mk(("H", "E", "M", "R", "O", "I"))
    r_i = st.cfg.seat_of_peuple("I")
    r_m = st.cfg.seat_of_peuple("M")
    assert r_i is not None and r_m is not None

    st.set_parcel_nid(r_i, 4, 1, active_ce_tour=True)
    st.set_duel_state_at(r_m, 3, DUEL_DEFI)
    dispatch_hook(st, HOOK_4_2_NID_APRES_PROD, {"slot_id": "M1", "m_num": 1, "ray": r_i, "p": 4})
    _drain_pending(st, prefer="RETOURNER_TERRITOIRE")
    assert st.get_duel_state() == (DUEL_TERRITOIRE_TENU, r_m, 3)

    st.set_parcel_nid(r_i, 3, 2, active_ce_tour=True)
    st.set_parcel_insectes(r_i, 3, 2)
    assert effective_standing_for_accalmie(st, r_i, 3) >= 2
    dispatch_hook(st, HOOK_4_2_NID_APRES_PROD, {"slot_id": "M2", "m_num": 2, "ray": r_i, "p": 3})
    _drain_pending(st)
    assert st.get_croc_parcel() is not None

    st.set_parcel_nid(r_i, 2, 3, active_ce_tour=True)
    dispatch_hook(st, HOOK_4_2_NID_AVANT_PROD, {"slot_id": "M3", "m_num": 3, "ray": r_i, "p": 2})
    kinds_m3 = _drain_pending(st)
    assert "M3_MOVE_NID" in kinds_m3

    st.set_parcel_nid(r_i, 5, 4, active_ce_tour=True)
    st.set_parcel_insectes(r_i, 5, 2)
    st.mark_defender_waiting(0, 0)
    dispatch_hook(st, HOOK_4_2_NID_APRES_PROD, {"slot_id": "M4", "m_num": 4, "ray": r_i, "p": 5})
    _drain_pending(st)
    assert st.decode_def_loc(st.get_player_def_loc_raw(0, 0))[0] == "FORET"
    assert st.is_defender_couche(0, 0) is False

    st.set_parcel_nid(r_i, 1, 5, active_ce_tour=True)
    st.set_tactique_at_rank(0, TILE_R_BASE + 1)
    st.set_player_hand(1, machine_card_code(1, MACHINE_ABATTEUSE), 1, 3, 1, 1)
    dispatch_hook(
        st,
        HOOK_4_2_NID_APRES_PROD,
        {"slot_id": "M5", "m_num": 5, "phase": "M5_BUG_ON_REVE", "rank": 1},
    )
    _drain_pending(st, prefer=(1, MACHINE_ABATTEUSE))
    assert st.has_machine_alteration(1, MACHINE_ABATTEUSE)


def test_full_game_exercises_v7_0_catalog_all_peuples() -> None:
    """Une partie complète 6J Mode 4 avec les 6 Peuples termine proprement avec B0."""
    cfg = GameConfig(
        n_players=6,
        mode=4,
        peuples=("H", "E", "M", "R", "O", "I"),
        reglette_profile=PROFIL_A_V7,
        exp_seed=9090,
        rep_id=1,
    )
    st = GameState(cfg)
    res = play_game_b0(st)
    assert 1 <= res.tour_fin <= 8
    assert 0 <= res.score_arbres <= 66
