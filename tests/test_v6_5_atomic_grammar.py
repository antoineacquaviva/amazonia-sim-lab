"""Suite de tests unitaires du banc comparatif v6.5 (grammaire atomique « 1 activation = 1 cible = 1 parade »).

Vérifie :
1. La reproductibilité bit-à-bit intégrale de la référence scellée v6.4.0 (`B0..B3`).
2. L'initialisation des 4 candidats (pistes 5 parcelles `1-2-2-3-3`, `S-2-2-3-3`, `1-2-2-2-3`, Seuils gravés,
   départ décalé Bulldozer p=2 / Abatteuse p=3, Enracinement sur p1 Souche).
3. La grammaire atomique (mod_seuil=0, 1 cible, Charge unifié, frappes dans le vide sans dégât/Rouge/avancée,
   saut radial des Routes + drapeau optionnel `bounded_advance_on_new_route`).
4. Les 4 corollaires mécaniques v6.5 : Duel (`M`, INV-20), `G7` Le Tapir, `R7` Le Curupira, `G12`/bots `B0..B3`.
5. L'absence de biais placebo (`Mode 4 ALL_NEUTRE == Mode 2`) et `mem_debt == 0` sur tous les candidats.
"""

from __future__ import annotations

import hashlib

import pytest

from bots.bot_b0 import play_game_b0
from bots.bot_b3_rh import play_game_b3
from bots.heuristic_engine import play_game_b1, play_game_b2
from engine.core_engine import (
    compute_parade_seuil,
    resolve_single_machine_attack,
)
from engine.effects import load_all_effects
from engine.primitives import prim_creation_entite
from engine.state import (
    DUEL_DEFI,
    DUEL_NONE,
    DUEL_TERRITOIRE_TENU,
    FACE_DEFINITIF,
    MACHINE_ABATTEUSE,
    MACHINE_BULLDOZER,
    MACHINE_STATUS_NORMAL,
    TILE_R_BASE,
    GameConfig,
    GameState,
)
from engine.telemetry import TelemetryTracker

NEUTRE_30: tuple[tuple[str, str], ...] = tuple(
    [(f"G{i}", "NEUTRE") for i in range(1, 16)]
    + [(f"R{i}", "NEUTRE") for i in range(1, 11)]
    + [(f"M{i}", "NEUTRE") for i in range(1, 6)]
)


def _register_all_v6_4() -> None:
    load_all_effects()


def _make_v65_state(
    *,
    profil_piste: str = "P5_12233",
    tactique_profile: str = "V6_5_DEV_SUR_DER",
    bounded_advance_on_new_route: bool = False,
    peuples: tuple[str, ...] = ("H", "M", "O", "R"),
    mode: int = 4,
    tile_profiles: tuple[tuple[str, str], ...] = (),
) -> GameState:
    _register_all_v6_4()
    cfg = GameConfig(
        mode=mode,
        n_players=len(peuples),
        peuples=peuples,
        exp_seed=202665,
        rep_id=0,
        profil_piste=profil_piste,
        tactique_profile=tactique_profile,
        bounded_advance_on_new_route=bounded_advance_on_new_route,
        tile_profiles=tile_profiles,
    )
    return GameState(cfg)


def test_v6_4_golden_bit_for_bit_reproducibility() -> None:
    """La référence scellée v6.4.0 reste 100 % reproductible bit-à-bit sur B0, B1, B2 et B3."""
    expected = {
        "M2_B0_N3": ("09406bc97fdca07b", 8, "TOUR_8_ATTEINT", 9, 282, 89),
        "M4_B1_N4": ("2b8f065eb489ca83", 8, "TOUR_8_ATTEINT", 20, 484, 230),
        "M4_B2_N3": ("96743b000a58128c", 8, "TOUR_8_ATTEINT", 13, 347, 130),
        "M4_B2_N6": ("c05fb80fcb01ba1a", 7, "REVE_RANG_1", 49, 629, 250),
        "M4_B3_N3": ("395f98be1676ac71", 8, "TOUR_8_ATTEINT", 20, 324, 122),
    }

    cases = [
        (
            "M2_B0_N3",
            GameConfig(mode=2, n_players=3, peuples=("H", "M", "I"), exp_seed=202650, rep_id=0),
            lambda st, t: play_game_b0(st, telemetry=t),
        ),
        (
            "M4_B1_N4",
            GameConfig(mode=4, n_players=4, peuples=("H", "M", "O", "R"), exp_seed=202650, rep_id=1),
            lambda st, t: play_game_b1(st, telemetry=t),
        ),
        (
            "M4_B2_N3",
            GameConfig(mode=4, n_players=3, peuples=("H", "M", "I"), exp_seed=202650, rep_id=2),
            lambda st, t: play_game_b2(st, telemetry=t),
        ),
        (
            "M4_B2_N6",
            GameConfig(
                mode=4,
                n_players=6,
                peuples=("H", "M", "E", "O", "I", "R"),
                exp_seed=202650,
                rep_id=3,
            ),
            lambda st, t: play_game_b2(st, telemetry=t),
        ),
        (
            "M4_B3_N3",
            GameConfig(mode=4, n_players=3, peuples=("H", "M", "I"), exp_seed=202650, rep_id=4),
            lambda st, t: play_game_b3(
                st, n_determinizations=2, max_candidates=3, horizon_turns=1, telemetry=t
            ),
        ),
    ]

    for name, cfg, runner in cases:
        st = GameState(cfg)
        trk = TelemetryTracker()
        go = runner(st, trk)
        h = hashlib.sha256(st.raw_used_bytes()).hexdigest()[:16]
        s = trk.summary()
        got = (h, go.tour_fin, go.cause_fin, go.score_arbres, s.total_physical_ops, s.total_player_decisions)
        assert got == expected[name], f"{name}: attendu {expected[name]}, obtenu {got}"
        assert s.mem_debt_score == 0


@pytest.mark.parametrize(
    ("profil", "exp_arbres", "exp_souches", "exp_seuils", "exp_bu", "exp_ab"),
    [
        ("P4_2233", (2, 2, 3, 3), (0, 0, 0, 0), (2, 2, 3, 3), 1, 2),
        ("P5_12233", (1, 2, 2, 3, 3), (0, 0, 0, 0, 0), (1, 2, 2, 3, 3), 2, 3),
        ("P5_S2233", (0, 2, 2, 3, 3), (1, 0, 0, 0, 0), (1, 2, 2, 3, 3), 2, 3),
        ("P5_12223", (1, 2, 2, 2, 3), (0, 0, 0, 0, 0), (1, 2, 2, 2, 3), 2, 3),
    ],
)
def test_v6_5_track_profiles_and_p1_souche_regrowth(
    profil: str,
    exp_arbres: tuple[int, ...],
    exp_souches: tuple[int, ...],
    exp_seuils: tuple[int, ...],
    exp_bu: int,
    exp_ab: int,
) -> None:
    """Chaque profil initialise Arbres, Souches, Seuils gravés et positions Machines conformément au cahier."""
    tact = "V6_4" if profil == "P4_2233" else "V6_5_DEV_SUR_DER"
    st = _make_v65_state(profil_piste=profil, tactique_profile=tact, mode=2)
    assert st.cfg.p_max == len(exp_arbres)
    assert st.cfg.seuil_base_parcelles == exp_seuils
    for r in range(st.cfg.n_players):
        for p in range(1, st.cfg.p_max + 1):
            assert st.get_parcel_arbres(r, p) == exp_arbres[p - 1]
            assert st.get_parcel_souches(r, p) == exp_souches[p - 1]
            assert not st.is_route_forestiere(r, p)
            assert st.cfg.seuil_base_parcel(p) == exp_seuils[p - 1]
        bu_pos, bu_st, _ = st.get_machine_pos_status(r, MACHINE_BULLDOZER)
        ab_pos, ab_st, _ = st.get_machine_pos_status(r, MACHINE_ABATTEUSE)
        assert (bu_pos, bu_st) == (exp_bu, MACHINE_STATUS_NORMAL)
        assert (ab_pos, ab_st) == (exp_ab, MACHINE_STATUS_NORMAL)

    # Sur P5_S2233, la Souche de p=1 peut physiquement repousser en Arbre debout (plafond 1 pion)
    if profil == "P5_S2233":
        assert st.cfg.parcel_token_cap(1) == 1
        prim_creation_entite(st, "ARBRE", ray=0, p=1)
        assert st.get_parcel_arbres(0, 1) == 1
        assert st.get_parcel_souches(0, 1) == 0


def test_v6_5_atomic_grammar_specs_seuil_and_charge() -> None:
    """1 cible unique, mod_seuil=0 sur tous les rangs, Charge +1 Rouge unifié si frappe réelle non parée."""
    for tact in ("V6_5_DEV_SUR_DER", "V6_5_SUR_DEV_DER"):
        st = _make_v65_state(profil_piste="P5_12233", tactique_profile=tact, mode=2)
        for rk in range(1, 7):
            spec = st.cfg.tactique_spec(rk)
            assert len(spec.cibles) == 1
            assert spec.mod_seuil == 0
            assert spec.avancee == (1 if spec.cibles == ("DEVANT",) else 0)

    # Seuil de Parade sur p=1 (gravé 1) et p=4 (gravé 3) sans aucun modificateur -1 de rang
    st = _make_v65_state(profil_piste="P5_12233", tactique_profile="V6_5_DEV_SUR_DER", mode=2)
    st.tour = 1  # Acte 1 : rangs 1..3 en Charge, rangs 4..6 en Assaut
    spec_dev_chg = st.cfg.tactique_spec(1)
    assert compute_parade_seuil(st, 0, MACHINE_BULLDOZER, 3, spec_dev_chg, cible_type="DEVANT") == 2
    assert compute_parade_seuil(st, 0, MACHINE_BULLDOZER, 1, st.cfg.tactique_spec(3), cible_type="DERRIERE") == 1

    # Frappe Devant non parée en Charge -> +1 Rouge et avancée
    st.set_machine_pos_status(0, MACHINE_BULLDOZER, 2, MACHINE_STATUS_NORMAL)
    resolve_single_machine_attack(st, 0, MACHINE_BULLDOZER, spec_dev_chg)
    assert st.get_parcel_arbres(0, 3) == 1
    assert st.get_machine_tokens(0, MACHINE_BULLDOZER)[0] == 1
    assert st.get_machine_pos_status(0, MACHINE_BULLDOZER)[0] == 3

    # Frappe Devant parée en Charge -> 0 dégât, 0 Rouge, mais avance quand même si pas de Duel
    st2 = _make_v65_state(profil_piste="P5_12233", tactique_profile="V6_5_DEV_SUR_DER", mode=2)
    st2.tour = 1
    st2.set_machine_pos_status(0, MACHINE_BULLDOZER, 2, MACHINE_STATUS_NORMAL)
    st2.place_defender_foret(0, 0, 0, 3, FACE_DEFINITIF)
    st2.place_defender_foret(1, 0, 0, 3, FACE_DEFINITIF)  # 2 Défenseurs >= Seuil 2 sur p=3
    resolve_single_machine_attack(st2, 0, MACHINE_BULLDOZER, st2.cfg.tactique_spec(1))
    assert st2.get_parcel_arbres(0, 3) == 2
    assert st2.get_machine_tokens(0, MACHINE_BULLDOZER)[0] == 0
    assert st2.get_machine_pos_status(0, MACHINE_BULLDOZER)[0] == 3


def test_v6_5_void_strikes_zero_effect_zero_red_zero_advance() -> None:
    """Frappe dans le vide (Derrière en p=1 ou Devant en p=5 / face aux Routes) : 0 dégât, 0 Rouge, 0 avancée."""
    st = _make_v65_state(profil_piste="P5_12233", tactique_profile="V6_5_DEV_SUR_DER", mode=2)
    st.tour = 1
    trk = TelemetryTracker()

    # 1. Derrière depuis p=1 -> dans le vide
    st.set_machine_pos_status(0, MACHINE_BULLDOZER, 1, MACHINE_STATUS_NORMAL)
    from engine.core_engine import _set_active_telemetry

    _set_active_telemetry(trk)
    try:
        resolve_single_machine_attack(st, 0, MACHINE_BULLDOZER, st.cfg.tactique_spec(3))
        assert st.get_parcel_arbres(0, 1) == 1
        assert st.get_machine_tokens(0, MACHINE_BULLDOZER)[0] == 0
        assert st.get_machine_pos_status(0, MACHINE_BULLDOZER)[0] == 1
        assert trk.void_strikes == 1

        # 2. Devant (+ avancée) depuis p=5 -> dans le vide (pas de Rouge, pas d'avancée)
        st.set_machine_pos_status(0, MACHINE_ABATTEUSE, 5, MACHINE_STATUS_NORMAL)
        resolve_single_machine_attack(st, 0, MACHINE_ABATTEUSE, st.cfg.tactique_spec(1))
        assert st.get_parcel_arbres(0, 5) == 3
        assert st.get_machine_tokens(0, MACHINE_ABATTEUSE)[0] == 0
        assert st.get_machine_pos_status(0, MACHINE_ABATTEUSE) == (5, MACHINE_STATUS_NORMAL, False)
        assert trk.void_strikes == 2
    finally:
        _set_active_telemetry(None)


def test_v6_5_route_jump_standard_vs_bounded_flag() -> None:
    """Sur Devant (+ avancée), si la frappe crée une Route sur p+1, la machine saute vers p+2 (sauf flag borné)."""
    # 1. Comportement standard (bounded=False) : saute la Route nouvellement créée
    st = _make_v65_state(
        profil_piste="P5_12233",
        tactique_profile="V6_5_DEV_SUR_DER",
        bounded_advance_on_new_route=False,
        mode=2,
    )
    st.tour = 1
    st.set_machine_pos_status(0, MACHINE_BULLDOZER, 2, MACHINE_STATUS_NORMAL)
    st.set_parcel_arbres_souches(0, 3, 1, 0)  # Bulldozer va raser p=3 -> nouvelle Route
    resolve_single_machine_attack(st, 0, MACHINE_BULLDOZER, st.cfg.tactique_spec(1))
    assert st.is_route_forestiere(0, 3)
    assert st.get_machine_pos_status(0, MACHINE_BULLDOZER)[0] == 4

    # 2. Sensibilité optionnelle (bounded=True) : pas d'avancée au-delà de la Route tout juste créée
    st_b = _make_v65_state(
        profil_piste="P5_12233",
        tactique_profile="V6_5_DEV_SUR_DER",
        bounded_advance_on_new_route=True,
        mode=2,
    )
    st_b.tour = 1
    st_b.set_machine_pos_status(0, MACHINE_BULLDOZER, 2, MACHINE_STATUS_NORMAL)
    st_b.set_parcel_arbres_souches(0, 3, 1, 0)
    resolve_single_machine_attack(st_b, 0, MACHINE_BULLDOZER, st_b.cfg.tactique_spec(1))
    assert st_b.is_route_forestiere(0, 3)
    assert st_b.get_machine_pos_status(0, MACHINE_BULLDOZER)[0] == 2


def test_v6_5_duel_territoire_tenu_blocks_leave_enter_and_flip_stops_advance() -> None:
    """INV-20 v6.5 : Territoire tenu interdit de quitter ou d'entrer pour avancer ; une parade sur p+1 stoppe net."""
    # Cas A : quitter sa parcelle portant Territoire tenu est bloqué
    st_a = _make_v65_state(mode=2)
    st_a.set_machine_pos_status(0, MACHINE_BULLDOZER, 2, MACHINE_STATUS_NORMAL)
    st_a.set_duel_state_at(0, 2, DUEL_TERRITOIRE_TENU)
    resolve_single_machine_attack(st_a, 0, MACHINE_BULLDOZER, st_a.cfg.tactique_spec(1))
    assert st_a.get_parcel_arbres(0, 3) == 1  # frappe effectuée sur p=3
    assert st_a.get_machine_pos_status(0, MACHINE_BULLDOZER)[0] == 2  # ne quitte pas p=2

    # Cas B : parade sur p+1 portant Duel Défi retourne Territoire tenu et stoppe net l'avancée !
    st_b = _make_v65_state(mode=2)
    st_b.set_machine_pos_status(0, MACHINE_BULLDOZER, 2, MACHINE_STATUS_NORMAL)
    st_b.set_duel_state_at(0, 3, DUEL_DEFI)
    st_b.place_defender_foret(0, 0, 0, 3, FACE_DEFINITIF)
    st_b.place_defender_foret(1, 0, 0, 3, FACE_DEFINITIF)  # 2 Défenseurs >= Seuil 2 sur p=3 -> parade !
    resolve_single_machine_attack(st_b, 0, MACHINE_BULLDOZER, st_b.cfg.tactique_spec(1))
    assert st_b.get_duel_state() == (DUEL_TERRITOIRE_TENU, 0, 3)
    assert st_b.get_machine_pos_status(0, MACHINE_BULLDOZER)[0] == 2  # avancée stoppée net !

    # Cas C : frappe non parée sur p+1 portant Territoire tenu renvoie le Duel en réserve -> avancée autorisée
    st_c = _make_v65_state(mode=2)
    st_c.set_machine_pos_status(0, MACHINE_BULLDOZER, 2, MACHINE_STATUS_NORMAL)
    st_c.set_duel_state_at(0, 3, DUEL_TERRITOIRE_TENU)
    resolve_single_machine_attack(st_c, 0, MACHINE_BULLDOZER, st_c.cfg.tactique_spec(1))
    assert st_c.get_duel_state()[0] == DUEL_NONE
    assert st_c.get_machine_pos_status(0, MACHINE_BULLDOZER)[0] == 3


def test_v6_5_g7_tapir_bourbier_blocks_devant_and_derriere_once() -> None:
    """G7 Le Tapir v6.5 : Bourbier sur Route annule Devant et Derrière (ni frappe ni avancée, F2 appliqué 1 fois)."""
    # Cas 1 : Devant (+ avancée) franchissant une Route en Bourbier avec G7 Face 2 + Duel Territoire tenu
    st1 = _make_v65_state(mode=4, peuples=("H", "M", "O", "R"))
    st1.tour = 1
    st1.set_gardien_at_case(1, 7, 2)  # G7 Face 2 sur piste Gardiens
    st1.set_parcel_arbres_souches(0, 3, 0, 0)  # p=3 Route Forestière
    st1.set_duel_bourbier(0, 3, DUEL_TERRITOIRE_TENU)
    st1.set_machine_pos_status(0, MACHINE_BULLDOZER, 2, MACHINE_STATUS_NORMAL)
    st1.set_machine_tokens(0, MACHINE_BULLDOZER, 1, 0)  # 1 Rouge -> F2 doit Refroidir 1 fois (0R, 1B)

    resolve_single_machine_attack(st1, 0, MACHINE_BULLDOZER, st1.cfg.tactique_spec(1))
    assert st1.get_parcel_arbres(0, 4) == 3  # aucune frappe sur p=4
    assert st1.get_machine_pos_status(0, MACHINE_BULLDOZER)[0] == 2  # aucune avancée
    assert st1.get_machine_tokens(0, MACHINE_BULLDOZER) == (0, 1)  # F2 appliqué exactement 1 fois, 0 gain Charge
    assert st1.get_duel_state() == (DUEL_DEFI, 0, 3)  # Territoire tenu retourné en Défi sur le Bourbier (F2)

    # Cas 2 : Derrière franchissant une Route en Bourbier (G7 Face 1, Chaman)
    st2 = _make_v65_state(mode=4, peuples=("H", "M", "O", "R"))
    st2.tour = 1
    st2.set_gardien_at_case(1, 7, 1)  # G7 Face 1
    st2.set_parcel_arbres_souches(0, 3, 0, 0)  # p=3 Route Forestière
    st2.place_defender_bourbier(0, 0, 0, 3)
    st2.set_machine_pos_status(0, MACHINE_ABATTEUSE, 4, MACHINE_STATUS_NORMAL)

    resolve_single_machine_attack(st2, 0, MACHINE_ABATTEUSE, st2.cfg.tactique_spec(3))  # Derrière
    assert st2.get_parcel_arbres(0, 2) == 2  # p=2 intacte
    assert st2.get_machine_tokens(0, MACHINE_ABATTEUSE) == (0, 0)
    assert st2.get_bourbier_at(0, 3) is None


def test_v6_5_r7_curupira_devant_derriere_sur_place() -> None:
    """R7 Le Curupira v6.5 : Devant->Derrière+Reculer (même depuis p=5), Derrière immobile, Sur place 0 Rouge."""
    # Cas 1 : R7 au rang 1 (Devant + avancée), machine en p=5 (p_max) -> frappe p=4 et Recule en p=4 !
    st1 = _make_v65_state(mode=4, peuples=("H", "M", "E", "O"))
    st1.tour = 1
    st1.set_tactique_at_rank(0, TILE_R_BASE + 7)  # R7 siège au rang 1
    st1.set_machine_pos_status(0, MACHINE_BULLDOZER, 5, MACHINE_STATUS_NORMAL)
    st1.set_duel_state_at(0, 5, DUEL_DEFI)
    resolve_single_machine_attack(st1, 0, MACHINE_BULLDOZER, st1.cfg.tactique_spec(1))
    assert st1.get_parcel_arbres(0, 4) == 2  # a frappé Derrière (p=4)
    assert st1.get_machine_pos_status(0, MACHINE_BULLDOZER)[0] == 4  # a Reculé vers p=4
    assert st1.get_duel_state() == (DUEL_TERRITOIRE_TENU, 0, 5)  # Recul hors Duel Défi -> Territoire tenu !
    assert st1.get_machine_tokens(0, MACHINE_BULLDOZER)[0] == 1  # frappe réelle Derrière en Charge -> +1 Rouge

    # Cas 2 : R7 au rang 1, machine en p=1 -> frappe Derrière dans le vide (0 dégât, 0 Rouge, immobile)
    st2 = _make_v65_state(mode=4, peuples=("H", "M", "E", "O"))
    st2.tour = 1
    st2.set_tactique_at_rank(0, TILE_R_BASE + 7)
    st2.set_machine_pos_status(0, MACHINE_BULLDOZER, 1, MACHINE_STATUS_NORMAL)
    resolve_single_machine_attack(st2, 0, MACHINE_BULLDOZER, st2.cfg.tactique_spec(1))
    assert st2.get_parcel_arbres(0, 1) == 1
    assert st2.get_machine_tokens(0, MACHINE_BULLDOZER)[0] == 0
    assert st2.get_machine_pos_status(0, MACHINE_BULLDOZER)[0] == 1

    # Cas 3 : R7 au rang 2 (Sur place, Charge) -> frappe Sur place ne gagne JAMAIS de Rouge
    st3 = _make_v65_state(mode=4, peuples=("H", "M", "E", "O"))
    st3.tour = 1
    st3.set_tactique_at_rank(1, TILE_R_BASE + 7)
    st3.set_machine_pos_status(0, MACHINE_BULLDOZER, 3, MACHINE_STATUS_NORMAL)
    resolve_single_machine_attack(st3, 0, MACHINE_BULLDOZER, st3.cfg.tactique_spec(2))
    assert st3.get_parcel_arbres(0, 3) == 1  # dégâts appliqués
    assert st3.get_machine_tokens(0, MACHINE_BULLDOZER)[0] == 0  # 0 Rouge !

    # Cas 4 : R7 au rang 3 (Derrière, immobile) -> reste Derrière et immobile
    st4 = _make_v65_state(mode=4, peuples=("H", "M", "E", "O"))
    st4.tour = 1
    st4.set_tactique_at_rank(2, TILE_R_BASE + 7)
    st4.set_machine_pos_status(0, MACHINE_BULLDOZER, 4, MACHINE_STATUS_NORMAL)
    resolve_single_machine_attack(st4, 0, MACHINE_BULLDOZER, st4.cfg.tactique_spec(3))
    assert st4.get_parcel_arbres(0, 3) == 1  # frappe Derrière (p=3)
    assert st4.get_machine_pos_status(0, MACHINE_BULLDOZER)[0] == 4  # reste immobile !


@pytest.mark.parametrize(
    ("profil", "tact", "bounded"),
    [
        ("P5_12233", "V6_5_DEV_SUR_DER", False),
        ("P5_12233", "V6_5_DEV_SUR_DER", True),
        ("P5_S2233", "V6_5_DEV_SUR_DER", False),
        ("P5_12223", "V6_5_DEV_SUR_DER", False),
        ("P5_12233", "V6_5_SUR_DEV_DER", False),
    ],
)
def test_v6_5_zero_bias_and_mem_debt_free_all_candidates(
    profil: str, tact: str, bounded: bool
) -> None:
    """Mode 4 ALL_NEUTRE == Mode 2 bit-à-bit et mem_debt == 0 sur tous les candidats v6.5."""
    cfg_m2 = GameConfig(
        mode=2,
        n_players=3,
        peuples=("H", "M", "I"),
        exp_seed=202665,
        rep_id=3,
        profil_piste=profil,
        tactique_profile=tact,
        bounded_advance_on_new_route=bounded,
    )
    cfg_m4n = GameConfig(
        mode=4,
        n_players=3,
        peuples=("H", "M", "I"),
        exp_seed=202665,
        rep_id=3,
        profil_piste=profil,
        tactique_profile=tact,
        bounded_advance_on_new_route=bounded,
        tile_profiles=NEUTRE_30,
    )
    st2, st4n = GameState(cfg_m2), GameState(cfg_m4n)
    g2, g4n = play_game_b2(st2), play_game_b2(st4n)
    assert g2 == g4n
    assert st2.raw_used_bytes() == st4n.raw_used_bytes()

    # Mode 4 tuiles actives : 0 dette mémoire et bornes physiques respectées sur B0, B1, B2
    for rep in (1, 2):
        cfg_a = GameConfig(
            mode=4,
            n_players=4,
            peuples=("H", "M", "O", "R"),
            exp_seed=202665,
            rep_id=rep,
            profil_piste=profil,
            tactique_profile=tact,
            bounded_advance_on_new_route=bounded,
        )
        for runner in (play_game_b0, play_game_b1, play_game_b2):
            st_a = GameState(cfg_a)
            trk = TelemetryTracker()
            runner(st_a, telemetry=trk)
            assert trk.summary().mem_debt_score == 0
            for r in range(cfg_a.n_players):
                for p in range(1, cfg_a.p_max + 1):
                    arbres = st_a.get_parcel_arbres(r, p)
                    souches = st_a.get_parcel_souches(r, p)
                    assert 0 <= arbres + souches <= cfg_a.parcel_token_cap(p)
