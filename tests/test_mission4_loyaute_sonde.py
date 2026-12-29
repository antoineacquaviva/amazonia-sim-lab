"""Tests dédiés de la Mission 4 : loyauté B3/B4/B6, carte fantôme, sonde 3 bras, symétrie & témoins."""

from __future__ import annotations

import inspect
import math
from typing import Any

import pytest

from bots import (
    ObjectiveMode,
    make_agent,
    make_game_setup,
)
from bots.agents import HeuristicParameterizedAgent
from bots.famille3 import RolloutAgent
from bots.search import SearchReferenceAgent
from bots.valuation import evaluate_state_candidat
from campaigns.sonde_candidat import (
    NID_MODE_PONTE_SEULE,
    NID_MODE_TEXTE_ENTIER,
    circle_reweight,
    enumerate_394_natural_starts,
    enumerate_1158_forced_starts,
    make_pairing_key,
    sonde_ablation_3_bras,
)
from campaigns.temoins_candidat import (
    TEMOINS_CANDIDAT_PATH,
    verify_temoins_candidat,
)
from engine.assises import (
    ALL_197_CIRCLES,
    PEUPLE_MAMMIFERES,
    PEUPLE_OISEAUX,
    PEUPLE_REPTILES,
)
from engine.candidat import (
    _EFFECT_APPLY_REGISTRY,
    _EFFECT_REGISTRY,
    ETIQ_OUVERTURE,
    register_card_effect,
    register_effect_applier,
)
from engine.catalog import FAMILLE_GARDIEN, TileDef
from engine.catalog_candidat import CATALOG_CANDIDAT_30_TILES, CandidatTileDef
from engine.core import (
    advance_until_decision,
    apply_decision,
    dispatch_agent_decision,
    play_game,
)
from engine.rng import GameScenario
from engine.state import (
    RULESET_PROFILE_CANDIDAT,
    STATUS_ACTIF,
    STATUS_EN_REPOUSSE,
    DecisionRequest,
    GameConfig,
    GameState,
    TileState,
    TurnCursor,
    audit_invariants,
)


def _orientations(circle: tuple[str, ...]) -> list[tuple[str, ...]]:
    """Cercle direct, rotation d'1 cran et cercle miroir (tous de même topologie)."""
    n = len(circle)
    direct = tuple(circle)
    rot1 = circle[1:] + circle[:1]
    miroir = tuple(reversed(circle))
    rot_m = miroir[1:] + miroir[:1]
    return [direct, rot1, miroir, rot_m] if n >= 3 else [direct, miroir]


# =====================================================================================
# 1. Test de carte fantôme (zéro code par carte dans bots/)
# =====================================================================================


@pytest.mark.parametrize("kind", ["B3_ATTENTIF", "B4_EXPERT", "B6_ROLLOUT"])
def test_carte_fantome_jouee_par_les_3_familles(kind: str) -> None:
    """Une carte synthétique ajoutée dynamiquement est jouée par B3, B4 et B6 sans toucher bots/."""
    ghost_id = "#99"
    ghost_ctx = "GHOST_TEST_CTX"

    def _ghost_effect(state: GameState, tid: str) -> DecisionRequest | None:
        ts = state.tiles.get(tid)
        if ts is None or ts.status != STATUS_ACTIF:
            return None
        prot, _ = state.config.tile_lien_seats(tid)
        return DecisionRequest(
            request_id=0,
            seat=prot,
            kind="CONCERTATION_OPTION",
            etape="3_OUVERTURE_ASSAUT",
            context=ghost_ctx,
            tile_id=tid,
            moment="OUVERTURE_GHOST",
            options=(("PASSER",), ("GHOST_GAIN_2",)),
        )

    def _ghost_apply(state: GameState, _req: DecisionRequest, choice: Any) -> None:
        if choice == ("GHOST_GAIN_2",):
            state.candidat_decompte_bonus += 2
            # Restaure également 2 souches en arbres debout si disponibles pour un effet immédiat
            rem = 2
            for ray in state.rayons:
                for p in ray.parcelles:
                    take = min(rem, p.souches)
                    if take > 0:
                        p.souches -= take
                        p.arbres_debout += take
                        rem -= take
                    if rem == 0:
                        return

    from types import MappingProxyType

    import bots.agents as mod_agents
    import bots.famille3 as mod_f3
    import bots.search as mod_search
    import bots.valuation as mod_val
    import engine.candidat as mod_cand
    import engine.catalog as mod_cat
    import engine.core as mod_core
    import engine.state as mod_state

    cat_mods: tuple[Any, ...] = (mod_cat, mod_state, mod_cand, mod_core, mod_val, mod_agents, mod_search, mod_f3)
    old_proxies = {m: m.CATALOG_30_TILES for m in cat_mods}
    old_cand = CATALOG_CANDIDAT_30_TILES.get(ghost_id)
    old_eff = _EFFECT_REGISTRY[ETIQ_OUVERTURE].get(ghost_id)
    old_app = _EFFECT_APPLY_REGISTRY.get(ghost_ctx)

    ghost_def = TileDef(
        tile_id=ghost_id,
        num=99,
        name="Carte Fantôme",
        famille=FAMILLE_GARDIEN,
        gouverneur=PEUPLE_MAMMIFERES,
        voisin=PEUPLE_REPTILES,
        mode="VOLONTAIRE",
        places=2,
        bag_piece=None,
        window="OUVERTURE",
        summary="Carte fantôme de test",
    )
    extended_proxy = MappingProxyType({**dict(mod_cat.CATALOG_30_TILES), ghost_id: ghost_def})
    for m in cat_mods:
        m.CATALOG_30_TILES = extended_proxy

    CATALOG_CANDIDAT_30_TILES[ghost_id] = CandidatTileDef(
        tile_id=ghost_id,
        num=99,
        name="Carte Fantôme",
        famille=FAMILLE_GARDIEN,
        protecteur=PEUPLE_MAMMIFERES,
        voisin=PEUPLE_REPTILES,
        places_chantier=2,
        places_en_jeu=2,
        repousse_enracinee=1,
        etiquettes=(),
    )
    register_card_effect(ETIQ_OUVERTURE, ghost_id, _ghost_effect)
    register_effect_applier(ghost_ctx, _ghost_apply)
    try:
        cfg = GameConfig(
            peuples=(PEUPLE_MAMMIFERES, PEUPLE_REPTILES, PEUPLE_OISEAUX),
            difficulty="NORMAL",
            ruleset_profile=RULESET_PROFILE_CANDIDAT,
            central_card_override=None,
        )
        # Ajoute la carte fantôme aux métadonnées actives internes de la config de test
        object.__setattr__(cfg, "_active_tiles", (*cfg._active_tiles, ghost_id))
        object.__setattr__(cfg, "_active_tiles_set", cfg._active_tiles_set | {ghost_id})
        t_fs = dict(cfg._tile_frontier_seats)
        t_fs[ghost_id] = (0, 1)
        object.__setattr__(cfg, "_tile_frontier_seats", t_fs)
        own_ft = list(cfg._own_frontier_tiles)
        own_ft[0] = (*own_ft[0], ghost_id)
        own_ft[1] = (*own_ft[1], ghost_id)
        object.__setattr__(cfg, "_own_frontier_tiles", tuple(own_ft))

        st = GameState(cfg)
        st.tour = 7
        st.col_sombre = [True] * 6
        st.etape = "3_OUVERTURE_ASSAUT"
        st.paravents_ouverts = True
        st.tiles[ghost_id] = TileState(tile_id=ghost_id, status=STATUS_ACTIF)
        # Crée 2 souches pour que l'action fantôme rapporte immédiatement +2 arbres
        p0 = st.rayons[0].parcel(5)
        p0.arbres_debout -= 2
        p0.souches += 2
        st.turn_cursor = TurnCursor(
            stage="CAND_STEP3_OUVERTURE_EFFECTS",
            cand_effect_queue=(ghost_id,),
            cand_effect_idx=0,
        )

        req = advance_until_decision(st, stop_after_turn=True)
        assert req is not None
        assert req.tile_id == ghost_id
        assert req.options == (("PASSER",), ("GHOST_GAIN_2",))

        ag = make_agent(kind, bot_seed=42)
        choice = dispatch_agent_decision(st, req, ag)
        assert choice == ("GHOST_GAIN_2",), f"{kind} a ignoré la carte fantôme : {choice!r}"
        if isinstance(ag, RolloutAgent):
            assert ag.decisions_non_retrouvees == 0
    finally:
        for m, proxy in old_proxies.items():
            m.CATALOG_30_TILES = proxy
        if old_cand is None:
            CATALOG_CANDIDAT_30_TILES.pop(ghost_id, None)
        else:
            CATALOG_CANDIDAT_30_TILES[ghost_id] = old_cand
        if old_eff is None:
            _EFFECT_REGISTRY[ETIQ_OUVERTURE].pop(ghost_id, None)
        else:
            _EFFECT_REGISTRY[ETIQ_OUVERTURE][ghost_id] = old_eff
        if old_app is None:
            _EFFECT_APPLY_REGISTRY.pop(ghost_ctx, None)
        else:
            _EFFECT_APPLY_REGISTRY[ghost_ctx] = old_app


# =====================================================================================
# 2. Loyauté B6_ROLLOUT, B3_ATTENTIF, B4_EXPERT (5.3A)
# =====================================================================================


def test_b6_decisions_non_retrouvees_zero_et_options_loyaute() -> None:
    """B6_ROLLOUT termine des parties 3J-6J candidates avec decisions_non_retrouvees == 0."""
    for n in (3, 4, 5, 6):
        c = next(x for x in ALL_197_CIRCLES if x.n_players == n)
        st, ag = make_game_setup(
            c.peuples,
            "NORMAL" if n % 2 == 1 else "DIFFICILE",
            "B6_ROLLOUT",
            bot_seed=100 + n,
            ruleset_profile=RULESET_PROFILE_CANDIDAT,
            central_card_override="AUTO",
        )
        assert isinstance(ag, RolloutAgent)
        res = play_game(st, GameScenario.generate(200 + n), ag, check_invariants=True)
        assert 0 <= res.score_final <= st.config.total_initial_palets
        assert ag.decisions_non_retrouvees == 0

    # Options convention_entraide=False et prime_equilibre_pct=0
    ag_mute = make_agent(
        "B6_ROLLOUT",
        bot_seed=7,
        convention_entraide=False,
        prime_equilibre_pct=0,
    )
    assert isinstance(ag_mute, RolloutAgent)
    assert ag_mute.convention_entraide is False
    assert ag_mute.prime_equilibre_pct == 0


def test_loyaute_bareme_b3_b4_couches_coeur_tile_pose_bonus() -> None:
    """Vérifie le coût des pions couchés (0 au T7), la défense du Cœur et tile_pose_bonus=0.0."""
    c3 = (PEUPLE_MAMMIFERES, PEUPLE_REPTILES, PEUPLE_OISEAUX)
    cfg = GameConfig(
        peuples=c3,
        difficulty="NORMAL",
        ruleset_profile=RULESET_PROFILE_CANDIDAT,
        central_card_override=None,
    )
    st_t3 = GameState(cfg)
    st_t3.tour = 3
    st_t3.etape = "4_CLOTURE"
    st_t3.paravents_ouverts = True
    v_debout = evaluate_state_candidat(st_t3, ObjectiveMode.EQUILIBRE)
    st_t3.couches[0] = 1
    st_t3.hands[0] -= 1
    v_couche = evaluate_state_candidat(st_t3, ObjectiveMode.EQUILIBRE)
    assert v_couche < v_debout - 1.0, (v_debout, v_couche)

    # Au Tour 7, un pion couché a un coût nul
    st_t7 = GameState(cfg)
    st_t7.tour = 7
    st_t7.col_sombre = [True] * 6
    st_t7.etape = "4_CLOTURE"
    st_t7.paravents_ouverts = True
    v7_debout = evaluate_state_candidat(st_t7, ObjectiveMode.EQUILIBRE)
    st_t7.couches[0] = 1
    st_t7.hands[0] -= 1
    v7_couche = evaluate_state_candidat(st_t7, ObjectiveMode.EQUILIBRE)
    assert math.isclose(v7_debout, v7_couche, abs_tol=1e-9)

    # Défense explicite d'un Cœur menacé (machine en pos 5 vs pos 1)
    st_safe = GameState(cfg)
    st_safe.tour = 3
    st_safe.etape = "4_CLOTURE"
    st_safe.paravents_ouverts = True
    st_safe.rayons[0].abatteuse.pos = 1
    st_danger = st_safe.clone()
    st_danger.rayons[0].abatteuse.pos = 5
    assert evaluate_state_candidat(st_danger) < evaluate_state_candidat(st_safe) - 1.5

    # Sans carte centrale (cercle pur), aucune prime centrale de fin anticipée
    st_pure = GameState(cfg)
    st_pure.tour = 2
    assert st_pure.central_track is None
    assert math.isclose(
        evaluate_state_candidat(st_pure, ObjectiveMode.EQUILIBRE),
        evaluate_state_candidat(st_pure, ObjectiveMode.TRIOMPHE_PRIORITAIRE),
        abs_tol=1e-9,
    )

    # tile_pose_bonus=0.0 par défaut sur le candidat (pas de biais +100 forcé)
    ag_b3 = make_agent("B3_ATTENTIF", bot_seed=1)
    assert isinstance(ag_b3, HeuristicParameterizedAgent)
    assert ag_b3.tile_pose_bonus is None
    ag_b3_plus = make_agent("B3_ATTENTIF", bot_seed=1, tile_pose_bonus=50.0)
    assert isinstance(ag_b3_plus, HeuristicParameterizedAgent)
    assert ag_b3_plus.tile_pose_bonus == 50.0

    # B4 vérifie bien `couches` dans _intertemp_sig
    import bots.search as bsearch

    src_search = inspect.getsource(bsearch.SearchReferenceAgent._beam_plan_from_obs)
    assert "s_ref.couches" in src_search
    ag_b4 = make_agent("B4_EXPERT", bot_seed=1, convention_entraide=False)
    assert isinstance(ag_b4, SearchReferenceAgent)
    assert ag_b4.pairing_convention is False


@pytest.mark.parametrize("kind", ["B3_ATTENTIF", "B4_EXPERT", "B6_ROLLOUT"])
def test_derniere_accalmie_pion_dispute_mro(kind: str) -> None:
    """Règle 1B : 1 action max par joueur en Dernière Accalmie, payeur canonique dédoublonné."""
    cfg = GameConfig(
        peuples=(PEUPLE_MAMMIFERES, PEUPLE_REPTILES, PEUPLE_OISEAUX),
        difficulty="NORMAL",
        ruleset_profile=RULESET_PROFILE_CANDIDAT,
        central_card_override=None,
    )
    st = GameState(cfg)
    st.tour = 7
    st.col_sombre = [True] * 6
    st.etape = "4_DERNIERE_ACCALMIE"
    st.paravents_ouverts = True
    # Mammifères possède 2 tuiles actives : #02 [M->R] et #03 [M->O].
    st.tiles["#02"].status = STATUS_ACTIF
    st.tiles["#03"].status = STATUS_ACTIF
    st.hands[0] = 0
    st.rayons[0].parcel(1).defenseurs.append(0)
    st.rayons[1].parcel(1).defenseurs.append(0)
    # 2 souches réelles à reconvertir
    p5 = st.rayons[0].parcel(5)
    p5.arbres_debout -= 2
    p5.souches += 2
    assert audit_invariants(st) == []

    st.turn_cursor = TurnCursor(
        stage="CAND_STEP4_DERNIERE_ACCALMIE",
        cand_last_acc_seats=cfg.universal_seats,
        cand_last_acc_idx=0,
        cand_stop_outcome="DECOMPTE_FINAL",
    )
    ag = make_agent(kind, bot_seed=11)
    req = advance_until_decision(st, stop_after_turn=False)
    assert req is not None and req.context == "CAND_DERNIERE_ACCALMIE"
    # Payeur canonique unique par tuile cible
    assert sum(1 for o in req.options if o[0] == "ENRACINER" and o[1] == "#02") == 1
    assert sum(1 for o in req.options if o[0] == "ENRACINER" and o[1] == "#03") == 1
    ch = dispatch_agent_decision(st, req, ag)
    assert ch[0] == "ENRACINER" and ch[1] in ("#02", "#03"), f"{kind} a choisi {ch!r}"
    apply_decision(st, ch, actor_seat=req.seat, request_id=req.request_id)
    # 1 action max par joueur : plus de 2e requête pour Mammifères
    req2 = advance_until_decision(st, stop_after_turn=False)
    assert req2 is None
    rooted = [tid for tid in ("#02", "#03") if st.tiles[tid].status == STATUS_EN_REPOUSSE]
    assert len(rooted) == 1


# =====================================================================================
# 3. Symétrie chirale/rotative 0.000, placebo 0.000, déterminisme & conservation
# =====================================================================================


@pytest.mark.parametrize("kind", ["B1_DEBUTANT", "B3_ATTENTIF", "B4_EXPERT", "B6_ROLLOUT"])
def test_symetrie_chirale_rotative_0000_et_determinisme(kind: str) -> None:
    """Invariance stricte 0.000 sur cercle direct, rotation et miroir + déterminisme exact."""
    base_circle = (PEUPLE_MAMMIFERES, PEUPLE_REPTILES, PEUPLE_OISEAUX)
    ref_sig: tuple[Any, ...] | None = None
    for orient in _orientations(base_circle):
        st, ag = make_game_setup(
            orient,
            "NORMAL",
            kind,
            bot_seed=555,
            ruleset_profile=RULESET_PROFILE_CANDIDAT,
            central_card_override="#01",
        )
        res = play_game(st, GameScenario.generate(444), ag, check_invariants=True)
        trees_by_peuple = tuple(
            sorted((r.peuple, r.total_arbres()) for r in st.rayons)
        )
        tiles_sig = tuple(
            (tid, st.tiles[tid].status) for tid in sorted(st.tiles)
        )
        sig = (res.score_final, res.outcome, res.tour_fin, trees_by_peuple, tiles_sig)
        if ref_sig is None:
            ref_sig = sig
        else:
            assert sig == ref_sig, f"Asymétrie {kind} sur {orient}: {sig} != {ref_sig}"

    # Parité déterministe sur 2 exécutions successives
    st_a, ag_a = make_game_setup(
        base_circle,
        "NORMAL",
        kind,
        bot_seed=555,
        ruleset_profile=RULESET_PROFILE_CANDIDAT,
        central_card_override="#01",
    )
    res_a = play_game(st_a, GameScenario.generate(444), ag_a, check_invariants=True)
    st_b, ag_b = make_game_setup(
        base_circle,
        "NORMAL",
        kind,
        bot_seed=555,
        ruleset_profile=RULESET_PROFILE_CANDIDAT,
        central_card_override="#01",
    )
    res_b = play_game(st_b, GameScenario.generate(444), ag_b, check_invariants=True)
    assert ref_sig is not None
    assert res_a.score_final == res_b.score_final == ref_sig[0]
    assert st_a.canonical_snapshot()[:-1] == st_b.canonical_snapshot()[:-1]


def test_zero_effet_placebo_carte_absente() -> None:
    """Neutraliser une carte absente de la table produit un écart strictement nul (0.000)."""
    circle = (PEUPLE_MAMMIFERES, PEUPLE_REPTILES, PEUPLE_OISEAUX)
    absent_tid = "#25"  # Humains-Insectes absent du cercle 3J M-R-O
    cfg_check = GameConfig(peuples=circle, ruleset_profile=RULESET_PROFILE_CANDIDAT)
    assert absent_tid not in cfg_check.active_tiles

    snaps: list[tuple[Any, ...]] = []
    for neut, h_neut in (
        (frozenset(), frozenset()),
        (frozenset({absent_tid}), frozenset()),
        (frozenset(), frozenset({absent_tid})),
    ):
        st, ag = make_game_setup(
            circle,
            "NORMAL",
            "B3_ATTENTIF",
            bot_seed=321,
            neutralized_tiles=neut,
            hidden_neutralized_tiles=h_neut,
            ruleset_profile=RULESET_PROFILE_CANDIDAT,
            central_card_override="#01",
        )
        play_game(st, GameScenario.generate(123), ag, check_invariants=True)
        snaps.append(st.canonical_snapshot()[:-1])
    assert snaps[0] == snaps[1] == snaps[2]


# =====================================================================================
# 4. Énumérateurs 394 / 1 158, sonde à 3 bras & témoins candidats
# =====================================================================================


def test_enumerateurs_394_et_1158_et_poids() -> None:
    nat = enumerate_394_natural_starts()
    assert len(nat) == 394
    assert sum(1 for x in nat if x.central_card_override is None) == 6  # 3 pures × 2

    forced = enumerate_1158_forced_starts()
    assert len(forced) == 1158
    assert sum(1 for x in forced if x.centrale_id is None) == 6
    assert math.isclose(sum(x.weight for x in forced), 394.0, abs_tol=1e-9)
    assert circle_reweight(0) == 1.0
    assert math.isclose(circle_reweight(4), 0.25, abs_tol=1e-12)

    keys = {
        make_pairing_key(x.circle_id, x.difficulty, x.centrale_id, 0) for x in forced
    }
    assert len(keys) == 1158


def test_sonde_3_bras_gardien_et_nid_deux_modes() -> None:
    """Vérifie active / muette_connue / muette_a_l_insu (incluant is_neutralized caché)."""
    # Observation en muette_a_l_insu doit garder TileObs.is_neutralized == False
    circle = (PEUPLE_MAMMIFERES, PEUPLE_REPTILES, PEUPLE_OISEAUX)
    cfg_insu = GameConfig(
        peuples=circle,
        ruleset_profile=RULESET_PROFILE_CANDIDAT,
        hidden_neutralized_tiles=frozenset({"#01"}),
    )
    st_insu = GameState(cfg_insu)
    assert st_insu.make_observation(0).tile("#01").is_neutralized is False
    cfg_connue = GameConfig(
        peuples=circle,
        ruleset_profile=RULESET_PROFILE_CANDIDAT,
        neutralized_tiles=frozenset({"#01"}),
    )
    st_connue = GameState(cfg_connue)
    assert st_connue.make_observation(0).tile("#01").is_neutralized is True

    # Sonde 3 bras complète sur un Gardien (#01) et un Nid (#16) dans ses 2 modes
    rep_g = sonde_ablation_3_bras("#01", kind="B3_ATTENTIF", n_starts=2, check_invariants=True)
    assert rep_g["schema"] == "sonde-3-bras-v1"
    assert rep_g["nid_mode"] == "non_applicable"
    assert set(rep_g["moyennes_ponderees"]) == {"active", "muette_connue", "muette_a_l_insu"}

    rep_n_ponte = sonde_ablation_3_bras(
        "#16", kind="B3_ATTENTIF", n_starts=2, nid_mode=NID_MODE_PONTE_SEULE, check_invariants=True
    )
    rep_n_coupe = sonde_ablation_3_bras(
        "#16", kind="B3_ATTENTIF", n_starts=2, nid_mode=NID_MODE_TEXTE_ENTIER, check_invariants=True
    )
    assert rep_n_ponte["nid_mode"] == NID_MODE_PONTE_SEULE
    assert rep_n_coupe["nid_mode"] == NID_MODE_TEXTE_ENTIER

    # Vérifie directement le mécanisme ponte_seule_conservee vs texte_entier_coupe en Clôture
    c_mi = next(x for x in ALL_197_CIRCLES if "#16" in x.active_tiles)
    for mode, expected_delta in ((NID_MODE_PONTE_SEULE, 1), (NID_MODE_TEXTE_ENTIER, 0)):
        cfg_n = GameConfig(
            peuples=c_mi.peuples,
            ruleset_profile=RULESET_PROFILE_CANDIDAT,
            neutralized_tiles=frozenset({"#16"}),
            neutralize_nid_ponte=(mode == NID_MODE_TEXTE_ENTIER),
            central_card_override=None,
        )
        st_n = GameState(cfg_n)
        st_n.tiles["#16"].status = STATUS_ACTIF
        # Place #16 sur parcelle 1 d'un de ses deux secteurs
        prot, _ = cfg_n.tile_lien_seats("#16")
        st_n.tiles["#16"].nid_pos = (prot, 1)
        st_n.rayons[prot].parcel(1).nid_id = "#16"
        before_ins = st_n.rayons[prot].parcel(1).insectes
        st_n.turn_cursor = TurnCursor(stage="CAND_STEP4_EFFETS_CLOTURE_INIT")
        req = advance_until_decision(st_n, stop_after_turn=True)
        while req is not None:
            apply_decision(st_n, req.options[0], actor_seat=req.seat, request_id=req.request_id)
            req = advance_until_decision(st_n, stop_after_turn=True)
        assert st_n.rayons[prot].parcel(1).insectes == before_ins + expected_delta


def test_temoins_v1_candidat_valides() -> None:
    """Vérifie l'intégrité du fichier séparé tests/temoins_v1_candidat.json."""
    assert TEMOINS_CANDIDAT_PATH.is_file()
    ok, diffs = verify_temoins_candidat(TEMOINS_CANDIDAT_PATH)
    assert ok, f"Écarts témoins candidats : {diffs}"


# =====================================================================================
# 5. Sous-Lot 2A Commit 2 : neutralité chantiers, C.1B & zéro décision non retrouvée
# =====================================================================================


@pytest.mark.parametrize("kind", ["B3_ATTENTIF", "B4_EXPERT", "B6_ROLLOUT"])
def test_neutralite_geometrique_ouverture_chantiers(kind: str) -> None:
    """Sur plusieurs graines, les bots n'ouvrent pas systématiquement le plus petit numéro."""
    circle = (PEUPLE_MAMMIFERES, PEUPLE_REPTILES, PEUPLE_OISEAUX)
    cfg = GameConfig(
        peuples=circle,
        difficulty="NORMAL",
        ruleset_profile=RULESET_PROFILE_CANDIDAT,
        central_card_override=None,
    )
    # En V2, toutes les tuiles À construire sont vides et de même statut
    picked_tids: set[str] = set()
    for seed in range(1, 31):
        st = GameState(cfg)
        st.tour = 1
        st.etape = "2_POSE"
        st.wave = 2
        st.hands = [1, 1, 1]
        st.wave1_available = [False, False, False]
        st.wave2_available = [True, True, True]
        st.rayons[0].parcel(1).defenseurs.append(0)
        st.rayons[1].parcel(1).defenseurs.append(1)
        st.rayons[2].parcel(1).defenseurs.append(2)
        obs = st.make_observation(0)
        from engine.candidat import candidat_list_legal_wave_actions

        legal = candidat_list_legal_wave_actions(st, 0, wave=2)
        ag = make_agent(kind, bot_seed=seed)
        if isinstance(ag, HeuristicParameterizedAgent):
            ag.tile_pose_bonus = 50.0
        ch = ag.choose_wave_action(obs, legal, wave=2)
        if ch[0] == "TUILE":
            picked_tids.add(str(ch[1]))
    # Doit varier entre plusieurs chantiers (pas toujours la plus basse #01/#02)
    if kind in ("B3_ATTENTIF", "B4_EXPERT"):
        assert len(picked_tids) >= 2, f"{kind} biaisé vers {picked_tids}"

    # Vérification directe de _action_tie_key : ordre neutre différent du tri numérique
    from bots.agents import _action_tie_key

    st0 = GameState(cfg)
    obs0 = st0.make_observation(0)
    tids = sorted(cfg.active_tiles)
    orders = {
        tuple(sorted(tids, key=lambda t: _action_tie_key(obs0, ("TUILE", t, False), bot_seed=s)))
        for s in range(1, 12)
    }
    assert len(orders) >= 3


@pytest.mark.parametrize("kind", ["B3_ATTENTIF", "B4_EXPERT", "B6_ROLLOUT"])
def test_c1b_evite_3e_pion_et_repli_confirmation_1_sur_2(kind: str) -> None:
    """C.1B : pas de 3e pion sur un chantier 2/2 ou tuile active 2/2 hors #21, repli 1/2 en confirm."""
    from engine.candidat import candidat_list_legal_wave_actions
    from engine.state import STATUS_A_CONSTRUIRE

    circle = (PEUPLE_MAMMIFERES, PEUPLE_REPTILES, PEUPLE_OISEAUX)
    cfg = GameConfig(
        peuples=circle,
        difficulty="NORMAL",
        ruleset_profile=RULESET_PROFILE_CANDIDAT,
        central_card_override=None,
    )
    # 1) Chantier déjà garni à 2/2 + tuile active (hors #21) garnie à 2/2
    st = GameState(cfg)
    st.tour = 2
    st.col_sombre = [False, False, False, False, False, True]
    st.etape = "2_POSE"
    st.wave = 2
    st.hands = [1, 0, 0]
    st.wave1_available = [False, False, False]
    st.wave2_available = [True, False, False]
    st.tiles["#02"].status = STATUS_A_CONSTRUIRE
    st.tiles["#02"].occupants = [1, 2]
    st.tiles["#03"].status = STATUS_ACTIF
    st.tiles["#03"].occupants = [1, 2]
    st.rayons[0].parcel(1).defenseurs.append(0)
    obs = st.make_observation(0)
    legal = candidat_list_legal_wave_actions(st, 0, wave=2)
    assert ("TUILE", "#02", False) in legal
    assert ("TUILE", "#03", False) in legal
    ag = make_agent(kind, bot_seed=19)
    ch = ag.choose_wave_action(obs, legal, wave=2)
    assert ch not in (("TUILE", "#02", False), ("TUILE", "#03", False)), f"{kind} a posé un 3e pion : {ch}"

    # 2) Passe de confirmation : ouvreur solitaire 1/2 sans allié libre doit se replier (B3/B4)
    if kind in ("B3_ATTENTIF", "B4_EXPERT"):
        st_c = GameState(cfg)
        st_c.tour = 2
        st_c.col_sombre = [False, False, False, False, False, True]
        st_c.etape = "2_POSE"
        st_c.wave = 2
        st_c.hands = [1, 1, 0]
        st_c.wave1_available = [False, False, False]
        st_c.wave2_available = [True, True, False]
        st_c.rayons[0].parcel(1).defenseurs.append(0)
        st_c.rayons[1].parcel(1).defenseurs.append(1)
        st_c.rayons[2].parcel(1).defenseurs.extend([2, 2])
        from dataclasses import replace as dc_replace

        obs_c = dc_replace(
            st_c.make_observation(0),
            tentative_wave2=((0, ("TUILE", "#02", False)), (1, ("FORET", 1, 5, False))),
            wave2_locked_seats=(1,),
        )
        legal_c = candidat_list_legal_wave_actions(st_c, 0, wave=2)
        ag_c = make_agent(kind, bot_seed=23)
        ch_c = ag_c.choose_wave_action(obs_c, legal_c, wave=2)
        assert ch_c != ("TUILE", "#02", False), f"{kind} n'a pas replié son 1/2 solitaire : {ch_c}"


def test_b6_decisions_non_retrouvees_zero_nouvelles_requetes() -> None:
    """B6_ROLLOUT retrouve toutes les nouvelles requêtes (SURPLUS, ANNEAU_PENURIE, #05/#21/#23, 0-place)."""
    from engine.assises import PEUPLE_ENTITES, PEUPLE_HUMAINS, PEUPLE_INSECTES
    from engine.rng import MACHINE_ABATTEUSE, MACHINE_BULLDOZER, machine_piece

    # Scénario A : SURPLUS_OUVERTURE (#05), #08/#12 (0-place), #21 (3 occ), ENTITES_ANNEAU_PENURIE
    circle_a = next(
        c.peuples
        for c in ALL_197_CIRCLES
        if c.n_players == 6 and {"#05", "#08", "#12", "#21", "#26"} <= set(c.active_tiles)
    )
    cfg_a = GameConfig(
        peuples=circle_a,
        difficulty="NORMAL",
        ruleset_profile=RULESET_PROFILE_CANDIDAT,
        central_card_override=None,
    )
    st = GameState(cfg_a, record_journal=False)
    st.tour = 3
    st.col_sombre = [False, False, False, False, True, True]
    st.paravents_ouverts = True
    st.etape = "3_OUVERTURE_ASSAUT"
    sm = cfg_a.seat_of(PEUPLE_MAMMIFERES)
    sr = cfg_a.seat_of(PEUPLE_REPTILES)
    so = cfg_a.seat_of(PEUPLE_OISEAUX)
    sh = cfg_a.seat_of(PEUPLE_HUMAINS)
    se = cfg_a.seat_of(PEUPLE_ENTITES)
    si = cfg_a.seat_of(PEUPLE_INSECTES)
    assert sm is not None and sr is not None and so is not None and sh is not None and se is not None and si is not None

    st.tiles["#05"].status = STATUS_ACTIF
    st.tiles["#05"].occupants = [sr, so, sm]
    st.hands[sr] -= 1
    st.hands[so] -= 1
    st.hands[sm] -= 1
    st.tiles["#08"].status = STATUS_ACTIF
    st.tiles["#12"].status = STATUS_ACTIF
    st.tiles["#21"].status = STATUS_ACTIF
    st.tiles["#21"].reve_col = 4
    st.tiles["#21"].occupants = [sh, se, si]
    st.hands[sh] -= 1
    st.hands[se] -= 1
    st.hands[si] -= 1
    st.tiles["#26"].status = STATUS_ACTIF
    st.tiles["#26"].reve_col = 3
    st.tiles["#26"].occupants = [se, so]
    st.hands[se] -= 1
    st.hands[so] -= 1
    st.rayons[se].abatteuse.anneaux = 1
    st.rayons[se].bulldozer.anneaux = 1
    st.reserve_anneaux = 1
    st.rayons[sm].abatteuse.track_col = 3
    st.rayons[sm].bulldozer.track_col = 3
    st.bag.remove(machine_piece(PEUPLE_MAMMIFERES, MACHINE_ABATTEUSE))
    st.bag.remove(machine_piece(PEUPLE_MAMMIFERES, MACHINE_BULLDOZER))
    st.rayons[so].abatteuse.track_col = 4
    st.bag.remove(machine_piece(PEUPLE_OISEAUX, MACHINE_ABATTEUSE))
    assert audit_invariants(st) == []

    st.turn_cursor = TurnCursor(stage="CAND_STEP3_OUVERTURE_SURPLUS")
    ag = make_agent("B6_ROLLOUT", bot_seed=91)
    assert isinstance(ag, RolloutAgent)
    req = advance_until_decision(st, stop_after_turn=True)
    steps = 0
    while req is not None and steps < 40:
        ch = dispatch_agent_decision(st, req, ag)
        apply_decision(st, ch, actor_seat=req.seat, request_id=req.request_id)
        req = advance_until_decision(st, stop_after_turn=True)
        steps += 1
    assert ag.decisions_non_retrouvees == 0
    assert audit_invariants(st) == []

    # Scénario B : #13/#15 (0-place) et #23 (relais construction)
    circle_b = next(
        c.peuples
        for c in ALL_197_CIRCLES
        if c.n_players == 6 and {"#13", "#15", "#23"} <= set(c.active_tiles)
    )
    cfg_b = GameConfig(
        peuples=circle_b,
        difficulty="NORMAL",
        ruleset_profile=RULESET_PROFILE_CANDIDAT,
        central_card_override=None,
    )
    st_b = GameState(cfg_b, record_journal=False)
    st_b.tour = 3
    st_b.col_sombre = [False, False, False, False, True, True]
    st_b.paravents_ouverts = True
    st_b.etape = "3_OUVERTURE_ASSAUT"
    sm_b = cfg_b.seat_of(PEUPLE_MAMMIFERES)
    si_b = cfg_b.seat_of(PEUPLE_INSECTES)
    assert sm_b is not None and si_b is not None
    st_b.tiles["#13"].status = STATUS_ACTIF
    st_b.tiles["#15"].status = STATUS_ACTIF
    st_b.tiles["#23"].status = STATUS_ACTIF
    st_b.tiles["#23"].reve_col = 5
    st_b.tiles["#23"].occupants = [sm_b, si_b]
    st_b.hands[sm_b] -= 1
    st_b.hands[si_b] -= 1
    assert audit_invariants(st_b) == []

    st_b.turn_cursor = TurnCursor(stage="CAND_STEP3_OUVERTURE_SURPLUS")
    ag_b = make_agent("B6_ROLLOUT", bot_seed=92)
    assert isinstance(ag_b, RolloutAgent)
    req_b = advance_until_decision(st_b, stop_after_turn=True)
    steps_b = 0
    while req_b is not None and steps_b < 40:
        ch_b = dispatch_agent_decision(st_b, req_b, ag_b)
        apply_decision(st_b, ch_b, actor_seat=req_b.seat, request_id=req_b.request_id)
        req_b = advance_until_decision(st_b, stop_after_turn=True)
        steps_b += 1
    assert ag_b.decisions_non_retrouvees == 0
    assert audit_invariants(st_b) == []

