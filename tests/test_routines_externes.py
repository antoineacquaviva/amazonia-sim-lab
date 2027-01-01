"""Tests des routines automatiques issues des deux études externes (`bots/routines_externes.py`)."""

from __future__ import annotations

import ast
import re
from collections import Counter
from pathlib import Path

import pytest

from analysis.lecteurs_v1.journal_io import validate_fact_journal
from bots import AGENT_KINDS, MixedTeamAgent, make_agent
from bots.famille3 import RolloutAgent
from bots.routines_externes import (
    _GARDIEN_BONUS_DEFENSE,
    _GARDIEN_OUBLI_PAR_DEFENSEUR,
    ROUTINE_KINDS,
    ROUTINES,
    ROUTINES_ALERTE,
    RoutineAgent,
    get_spec,
    make_routine,
)
from engine import (
    ALL_197_CIRCLES,
    ALL_394_ORIENTED_CIRCLES,
    RULESET_PROFILE_CANDIDAT,
    GameConfig,
    GameScenario,
    GameState,
    assert_assaut_pauses_valid,
    audit_invariants,
    play_game,
)
from engine.catalog import CATALOG_30_TILES

ROOT = Path(__file__).resolve().parent.parent

# Un cercle à quatre où siègent les Mammifères (le Duel) et les Reptiles (les Pièges).
CERCLE_MR = next(
    c for c in ALL_197_CIRCLES if c.n_players == 4 and "MAMMIFERES" in c.peuples and "REPTILES" in c.peuples
)


def _cfg(peuples: tuple[str, ...]) -> GameConfig:
    return GameConfig(
        peuples=peuples,
        difficulty="NORMAL",
        ruleset_profile=RULESET_PROFILE_CANDIDAT,
        central_card_override="AUTO",
    )


def _jouer(code: str, peuples: tuple[str, ...], sc_seed: int, bot_seed: int) -> tuple[GameState, RoutineAgent, Counter[str]]:
    st = GameState(_cfg(peuples), record_journal=True)
    ag = make_routine(code, bot_seed=bot_seed)
    play_game(st, GameScenario.generate(sc_seed), ag, check_invariants=True)
    assert st.fact_journal is not None
    gestes = Counter(str(op["action"]) for op in st.fact_journal.to_dict()["operations"])
    return st, ag, gestes


def test_hygiene_ast_et_etancheite_routines_externes() -> None:
    """Zéro identifiant de tuile `#NN` (même en commentaire), zéro import de bot à recherche ou à valuation."""
    src_path = ROOT / "bots" / "routines_externes.py"
    src = src_path.read_text(encoding="utf-8")
    assert re.search(r"#\d\d", src) is None, "Littéral #NN interdit dans bots/routines_externes.py"
    tree = ast.parse(src, filename=src_path.as_posix())
    forbidden = ("bots", "valuation", "search", "famille3", "campaigns", "analysis")
    for node in ast.walk(tree):
        if isinstance(node, ast.ImportFrom) and node.module:
            assert node.module.split(".")[0] not in forbidden, f"Import interdit : {node.module}"
        elif isinstance(node, ast.Import):
            for alias in node.names:
                assert alias.name.split(".")[0] not in forbidden, f"Import interdit : {alias.name}"


def test_registre_des_routines() -> None:
    """Les seize routines reprises de la seconde étude, les six recettes de la première, et rien d'autre."""
    etude2 = {k for k in ROUTINE_KINDS if re.fullmatch(r"R\d\d", k)}
    etude1 = {k for k in ROUTINE_KINDS if k.startswith("E1_")}
    controles = {k for k in ROUTINE_KINDS if k.startswith("C_")}
    sondes = set(ROUTINE_KINDS) - etude2 - etude1 - controles
    assert len(etude2) == 16 and len(etude1) == 6 and sondes == {"R33_SANS_TENIR"}
    assert controles == {
        "C_HARPIE_SOLO",
        "C_SACRIFICE_LISIERE",
        "C_APPEL_PIEGE",
        "C_PROTEGE_CYCLE",
        "C_PROTEGE_LIBRE",
        "C_BATISSEUR_GARDIENS",
        # Recettes de contrôle du mini-plateau des fins anticipées (1er janvier 2027)
        "C_CHAINE_SOBRE",
        "C_REVES_SECRET",
        "C_REVES_COMPLET",
        "C_MIXTE",
    }
    assert get_spec("R33_SANS_TENIR") == get_spec("R33").avec(code="R33_SANS_TENIR", nom="R33 sans jamais Tenir", tenir="JAMAIS")
    assert "R42" not in ROUTINES, "Le chantier tournant dépend de la numérotation des sièges : non repris"
    assert set(ROUTINES_ALERTE) <= set(ROUTINE_KINDS)
    assert all(ROUTINES[k].code == k and ROUTINES[k].nom for k in ROUTINE_KINDS)
    assert len({ROUTINES[k].nom for k in ROUTINE_KINDS}) == len(ROUTINE_KINDS)
    # La routine au sommet de la seconde étude : cible du secret, garde devant la machine, les deux conventions.
    r33 = get_spec("R33")
    assert (r33.pose, r33.garde, r33.convention, r33.tenir) == ("CIBLE", "DEVANT_MACHINE", "RENTRE_ET_RENFORTS", "TOUJOURS")
    # La recette de la première étude : garde la cible même neutralisée, Duel d'entrée, Piège sur un Cœur.
    e1 = get_spec("E1_SECRET_EQUIPE")
    assert (e1.garde, e1.duel, e1.piege, e1.de_oiseaux, e1.cible_neutralisee) == (
        "RANG_4",
        "PREMIERE_POSE",
        "COEUR",
        "PREMIER",
        "GARDEE",
    )


def test_routines_inscrites_au_panel() -> None:
    """Toute routine externe se construit par `make_agent`, comme un profil ordinaire du panel."""
    assert set(ROUTINE_KINDS) <= set(AGENT_KINDS)
    for code in ROUTINE_KINDS:
        ag = make_agent(code, bot_seed=7)
        assert isinstance(ag, RoutineAgent) and ag.spec == get_spec(code)


def test_variante_a_un_geste() -> None:
    """`R33+tenir=JAMAIS` ne change que le geste nommé ; un code inconnu est refusé."""
    base, variante = get_spec("R33"), get_spec("R33+tenir=JAMAIS")
    assert variante.tenir == "JAMAIS" and variante.code == "R33+tenir=JAMAIS"
    assert variante.avec(code=base.code, tenir=base.tenir) == base
    with pytest.raises(KeyError):
        get_spec("R99")


def test_cartes_reconnues_par_leurs_proprietes() -> None:
    """Les deux Gardiens que le module nomme sont trouvés par leur lien, sans numéro en dur, et sans ambiguïté."""
    assert "Caïman" in CATALOG_30_TILES[_GARDIEN_BONUS_DEFENSE].name
    assert "Harpie" in CATALOG_30_TILES[_GARDIEN_OUBLI_PAR_DEFENSEUR].name
    for gouverneur, voisin in (("REPTILES", "MAMMIFERES"), ("OISEAUX", "MAMMIFERES")):
        memes = [
            td
            for td in CATALOG_30_TILES.values()
            if td.famille == "GARDIEN" and td.gouverneur == gouverneur and td.voisin == voisin
        ]
        assert len(memes) == 1


@pytest.mark.parametrize("code", ROUTINE_KINDS)
def test_routines_tables_homogenes_3j_a_6j(code: str) -> None:
    """Chaque routine joue de 3J à 6J sur le candidat scellé, invariants et journal M0.1 propres."""
    for n_players in (3, 4, 5, 6):
        circle = next(c for c in ALL_197_CIRCLES if c.n_players == n_players)
        st, _, _ = _jouer(code, circle.peuples, 5500 + n_players, 100 + n_players)
        assert audit_invariants(st) == []
        assert_assaut_pauses_valid(st)
        assert st.fact_journal is not None
        rep, _ = validate_fact_journal(st.fact_journal.to_dict(), strict_details=True)
        assert rep.ok_contrat and rep.ok_comptable and rep.ok_tours and rep.ok_fin
        assert rep.ok_details and not rep.detail_errors


@pytest.mark.parametrize("code", ("R33", "E1_APPEL"))
def test_routines_tables_mixtes_avec_b6_rollout(code: str) -> None:
    """Une routine externe cohabite avec `B6_ROLLOUT` (`check_invariants=True`, `dnr == 0`)."""
    circle = next(c for c in ALL_197_CIRCLES if c.n_players == 3)
    b6 = make_agent("B6_ROLLOUT", bot_seed=202)
    assert isinstance(b6, RolloutAgent)
    team = MixedTeamAgent(agents_by_seat={0: make_routine(code, bot_seed=203), 1: b6, 2: b6}, default_agent=b6)
    st = GameState(_cfg(circle.peuples), record_journal=True)
    res = play_game(st, GameScenario.generate(6601), team, check_invariants=True)
    assert res.tour_fin >= 1
    assert audit_invariants(st) == []
    assert_assaut_pauses_valid(st)
    assert b6.decisions_non_retrouvees == 0
    assert st.fact_journal is not None
    rep, _ = validate_fact_journal(st.fact_journal.to_dict(), strict_details=True)
    assert rep.ok_contrat and rep.ok_comptable and rep.ok_tours and rep.ok_fin
    assert rep.ok_details and not rep.detail_errors


@pytest.mark.parametrize("code", ROUTINE_KINDS)
def test_routines_symetrie_chirale_et_rotative(code: str) -> None:
    """Invariance stricte 0.000 sur cercle direct, miroir et rotations, à quatre et à cinq joueurs."""
    for n_players in (4, 5):
        cid = next(c.circle_id for c in ALL_197_CIRCLES if c.n_players == n_players)
        direct, miroir = (oc.peuples for oc in ALL_394_ORIENTED_CIRCLES if oc.circle_id == cid)
        issues: list[tuple[int, str, int, tuple[int, ...]]] = []
        for orient in (direct, miroir, direct[1:] + direct[:1], direct[2:] + direct[:2]):
            st = GameState(_cfg(orient))
            res = play_game(st, GameScenario.generate(7700 + n_players), make_routine(code, bot_seed=777), check_invariants=True)
            par_peuple = tuple(st.rayons[st.config.seat_of(p) or 0].total_arbres() for p in sorted(orient))
            issues.append((res.tour_fin, res.outcome, res.score_final, par_peuple))
        assert issues[0] == issues[1] == issues[2] == issues[3], (code, n_players, issues)


def test_conventions_muettes_deplacent_des_secondes_poses() -> None:
    """Sans convention, aucun second pion ne bouge à la confirmation ; avec, il en bouge."""
    deplacees: dict[str, int] = {}
    for code in ("R10", "E1_SECRET_EQUIPE", "R33", "E1_RELAIS", "E1_APPEL"):
        total = 0
        for g in range(3):
            _, ag, _ = _jouer(code, CERCLE_MR.peuples, 4242 + g, 5)
            total += ag.secondes_poses_deplacees
        deplacees[code] = total
    assert deplacees["R10"] == 0 and deplacees["E1_SECRET_EQUIPE"] == 0, deplacees
    assert deplacees["R33"] > 0 and deplacees["E1_RELAIS"] > 0 and deplacees["E1_APPEL"] > 0, deplacees


def test_tenir_toujours_ou_jamais() -> None:
    """`R33` couche un Défenseur quand le jeu le propose ; sa variante `tenir=JAMAIS` ne le fait jamais."""
    _, _, avec = _jouer("R33", CERCLE_MR.peuples, 4242, 5)
    _, _, sans = _jouer("R33+tenir=JAMAIS", CERCLE_MR.peuples, 4242, 5)
    assert avec["QUESTION_TENIR"] >= 1 and avec["DEFENSEUR_COUCHE_TENIR"] == avec["QUESTION_TENIR"]
    assert sans["QUESTION_TENIR"] >= 1 and sans["DEFENSEUR_COUCHE_TENIR"] == 0


def test_equipement_de_la_premiere_etude() -> None:
    """Secret équipé : Duel dès le premier tour, et tout Piège de réserve part sur un Cœur. Secret nu : ni l'un ni l'autre."""
    st, _, gestes = _jouer("E1_SECRET_EQUIPE", CERCLE_MR.peuples, 4242, 5)
    assert st.fact_journal is not None
    ops = st.fact_journal.to_dict()["operations"]
    assert any(op["action"] == "POSE_DUEL" and op["tour"] == 1 for op in ops)
    pieges = [str(op["detail"]) for op in ops if op["action"] == "TENDRE_PIEGE_RESERVE"]
    assert pieges and all(d.endswith("dst_parcelle=5") for d in pieges), pieges
    _, _, nu = _jouer("E1_SECRET_NU", CERCLE_MR.peuples, 4242, 5)
    assert nu["POSE_DUEL"] == 0 and nu["TENDRE_PIEGE_RESERVE"] == 0
    assert gestes["POSE_DUEL"] >= 1


def test_harpie_batie_a_plusieurs_puis_servie_en_binome() -> None:
    """Recette de la Harpie : bâtie par toute la table au premier tour, servie ensuite par deux joueurs, et elle Oublie."""
    carte = _GARDIEN_OUBLI_PAR_DEFENSEUR
    circle = next(c for c in ALL_197_CIRCLES if c.n_players == 4 and carte in _cfg(c.peuples).active_tiles)

    def gestes_sur_la_carte(code: str) -> Counter[tuple[int, str]]:
        st, _, _ = _jouer(code, circle.peuples, 4242, 5)
        assert st.fact_journal is not None
        return Counter(
            (int(op["tour"]), str(op["action"]))
            for op in st.fact_journal.to_dict()["operations"]
            if op.get("source") == carte or f"tile={carte}" in str(op.get("detail"))
        )

    binome = gestes_sur_la_carte("E1_HARPIE")
    assert binome[(1, "POSE_VAGUE2_TUILE")] == 4 and binome[(1, "ENTREE_EN_JEU_CONSTRUCTION")] == 1
    services = {tour: n for (tour, action), n in binome.items() if action == "POSE_VAGUE1_TUILE"}
    assert services and all(tour >= 2 and n == 2 for tour, n in services.items()), services
    assert sum(n for (_, action), n in binome.items() if action == "OUBLI_MACHINE") >= 2
    tous = gestes_sur_la_carte("E1_HARPIE+carte=GARDIEN_OUBLI_TOUS")
    assert max(n for (_, action), n in tous.items() if action == "POSE_VAGUE1_TUILE") == 4
    assert not gestes_sur_la_carte("E1_SECRET_EQUIPE")


# --- Recettes de contrôle du mini-plateau des fins anticipées (1er janvier 2027) ---
_MINI = {
    "tenir_coute_que_coute": False,
    "coups_d_eclat": False,
    "harpie_une_proie": True,
    "piege_sur_demande": True,
    "protection_gardien": True,
    "jeton_special": True,
    "pions_oubli": (1, 1, 1, 1, 1, 0),
    "mini_plateau": True,
}


def _jouer_mini(code: str, peuples: tuple[str, ...], sc_seed: int) -> tuple[GameState, Counter[str]]:
    cfg = GameConfig(
        peuples=peuples,
        difficulty="NORMAL",
        ruleset_profile=RULESET_PROFILE_CANDIDAT,
        central_card_override=None,
        **_MINI,  # type: ignore[arg-type]
    )
    st = GameState(cfg, record_journal=True)
    play_game(st, GameScenario.generate(sc_seed), make_routine(code, bot_seed=3), check_invariants=True)
    assert st.fact_journal is not None
    return st, Counter(str(op["action"]) for op in st.fact_journal.to_dict()["operations"])


@pytest.mark.parametrize("code", ["C_CHAINE_SOBRE", "C_REVES_SECRET", "C_REVES_COMPLET", "C_MIXTE"])
def test_recettes_du_mini_plateau_jouent_une_partie_entiere(code: str) -> None:
    """Chaque recette joue sous le mini-plateau sans geste illégal, et aussi sous le jeu candidat d'origine."""
    for sc_seed in (4242, 4243):
        st, _g = _jouer_mini(code, CERCLE_MR.peuples, sc_seed)
        assert st.fins is not None
    _jouer(code, CERCLE_MR.peuples, 4242, 3)


def test_chaine_sobre_s_arrete_a_deux_gardiens() -> None:
    """La course aux jetons sans la course aux Gardiens : jamais plus de deux Gardiens bâtis, et des jetons pris."""
    pris = 0
    for sc_seed in (4242, 4243, 4244):
        st, gestes = _jouer_mini("C_CHAINE_SOBRE", CERCLE_MR.peuples, sc_seed)
        batis = [t for t in st.tiles.values() if CATALOG_30_TILES[t.tile_id].famille == "GARDIEN" and t.status != "A_CONSTRUIRE"]
        assert len(batis) <= 2
        pris += gestes["JETON_PRIS"]
    assert pris > 0


def test_recette_de_reves_ne_batit_que_des_reves_et_oublie() -> None:
    """Rêves sur secret : aucun Gardien ni Nid bâti, et des Oublis payés d'un pion."""
    pions = 0
    for sc_seed in (4242, 4243, 4244):
        st, gestes = _jouer_mini("C_REVES_SECRET", CERCLE_MR.peuples, sc_seed)
        hors_reves = [t for t in st.tiles.values() if CATALOG_30_TILES[t.tile_id].famille != "REVE" and t.status != "A_CONSTRUIRE"]
        assert hors_reves == []
        pions += gestes["PION_OUBLI"]
    assert pions > 0
