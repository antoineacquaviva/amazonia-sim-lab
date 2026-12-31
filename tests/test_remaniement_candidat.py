"""Tests des six options du remaniement du candidat (décisions d'auteur du 31 décembre 2026)."""

from __future__ import annotations

from collections import Counter
from typing import Any, cast

import pytest

from analysis.lecteurs_v1.journal_io import validate_fact_journal
from bots import make_agent
from bots.routines_externes import _GARDIEN_OUBLI_PAR_DEFENSEUR
from engine import (
    ALL_197_CIRCLES,
    ALL_394_ORIENTED_CIRCLES,
    RULESET_PROFILE_CANDIDAT,
    GameConfig,
    GameScenario,
    GameState,
    audit_invariants,
    play_game,
)
from engine.fin_alternative import (
    FAMILLE_EVEIL,
    FAMILLE_SOMMEIL,
    FIN_ALTERNATIVE_CARDS,
    eligible_central_cards,
)

TOUT: dict[str, Any] = {
    "tenir_coute_que_coute": False,
    "deux_presages": True,
    "eveil_seuil_palets": (6, 8, 10, 12),
    "coups_d_eclat": False,
    "harpie_une_proie": True,
    "piege_sur_demande": True,
}


def _familles(peuples: tuple[str, ...]) -> set[str]:
    cfg = GameConfig(peuples=peuples, ruleset_profile=RULESET_PROFILE_CANDIDAT)
    return {FIN_ALTERNATIVE_CARDS[c].famille for c in eligible_central_cards(cfg.active_tiles)}


CERCLE_DEUX = next(c for c in ALL_197_CIRCLES if c.n_players == 4 and _familles(c.peuples) == {FAMILLE_EVEIL, FAMILLE_SOMMEIL})
CERCLE_EVEIL = next(c for c in ALL_197_CIRCLES if _familles(c.peuples) == {FAMILLE_EVEIL})
CERCLE_PUR = next(c for c in ALL_197_CIRCLES if not _familles(c.peuples))
CERCLE_REPTILES = next(c for c in ALL_197_CIRCLES if c.n_players == 4 and "REPTILES" in c.peuples and "MAMMIFERES" in c.peuples)
CERCLE_HARPIE = next(
    c
    for c in ALL_197_CIRCLES
    if c.n_players == 5
    and _GARDIEN_OUBLI_PAR_DEFENSEUR in GameConfig(peuples=c.peuples, ruleset_profile=RULESET_PROFILE_CANDIDAT).active_tiles
    and FAMILLE_SOMMEIL in _familles(c.peuples)
)


def _jouer(prof: str, peuples: tuple[str, ...], seed: int = 4242, **options: Any) -> tuple[GameState, Any, list[dict[str, Any]]]:
    cfg = GameConfig(
        peuples=peuples,
        difficulty="NORMAL",
        ruleset_profile=RULESET_PROFILE_CANDIDAT,
        central_card_override=options.pop("central_card_override", "AUTO"),
        **options,
    )
    st = GameState(cfg, record_journal=True)
    res = play_game(st, GameScenario.generate(seed), make_agent(prof, bot_seed=5), check_invariants=True)
    assert st.fact_journal is not None
    return st, res, st.fact_journal.to_dict()["operations"]


def test_defauts_inchanges_et_validation() -> None:
    """Les six options sont éteintes par défaut ; un Seuil de palets mal formé est refusé."""
    cfg = GameConfig(peuples=CERCLE_DEUX.peuples, ruleset_profile=RULESET_PROFILE_CANDIDAT)
    assert cfg.tenir_coute_que_coute and cfg.coups_d_eclat
    assert not cfg.deux_presages and not cfg.harpie_une_proie and not cfg.piege_sur_demande
    assert cfg.eveil_seuil_palets is None
    ok = GameConfig(peuples=CERCLE_DEUX.peuples, ruleset_profile=RULESET_PROFILE_CANDIDAT, eveil_seuil_palets=[6, 8, 10, 12])
    assert ok.eveil_seuil_palets == (6, 8, 10, 12)
    for mauvais in ((6, 8, 10), (0, 8, 10, 12), (6, 8, 10, True)):
        with pytest.raises(ValueError):
            GameConfig(peuples=CERCLE_DEUX.peuples, ruleset_profile=RULESET_PROFILE_CANDIDAT, eveil_seuil_palets=mauvais)


def test_sans_tenir_la_question_n_est_plus_posee() -> None:
    _, _, avec = _jouer("R33", CERCLE_REPTILES.peuples)
    _, _, sans = _jouer("R33", CERCLE_REPTILES.peuples, tenir_coute_que_coute=False)
    assert any(op["action"] == "QUESTION_TENIR" for op in avec)
    assert not any(op["action"] in ("QUESTION_TENIR", "DEFENSEUR_COUCHE_TENIR") for op in sans)


def test_sans_coups_d_eclat_un_cran_par_parade_et_par_oubli() -> None:
    deltas: dict[bool, Counter[str]] = {}
    for eclats in (True, False):
        c: Counter[str] = Counter()
        for g in range(3):
            for prof, cercle in (("R33", CERCLE_DEUX), ("E1_HARPIE", CERCLE_HARPIE)):
                _, _, ops = _jouer(prof, cercle.peuples, 700 + g, coups_d_eclat=eclats, deux_presages=True)
                c.update(op["detail"].split(";")[0] for op in ops if op["action"].startswith("AVANCE_PISTE_"))
        deltas[eclats] = c
    assert deltas[True]["delta=2"] > 0 and deltas[True]["delta=1"] > 0
    assert deltas[False]["delta=2"] == 0 and deltas[False]["delta=1"] > 0


def test_deux_presages_un_eveil_et_un_sommeil() -> None:
    """Un Présage par famille éligible ; la piste principale est l'Éveil ; une carte nommée s'impose dans sa famille."""
    st, _, ops = _jouer("R12", CERCLE_DEUX.peuples, deux_presages=True)
    assert st.central_track.famille == FAMILLE_EVEIL and st.central_track_bis.famille == FAMILLE_SOMMEIL
    assert sum(op["action"] == "TIRAGE_CENTRALE" for op in ops) == 2
    assert st.fact_journal is not None
    meta = st.fact_journal.to_dict()["meta"]
    assert meta["presage_id"] == st.central_track.card_id and meta["presage_bis_id"] == st.central_track_bis.card_id
    seul, _, _ = _jouer("R12", CERCLE_EVEIL.peuples, deux_presages=True)
    assert seul.central_track.famille == FAMILLE_EVEIL and seul.central_track_bis is None
    pur, _, _ = _jouer("R12", CERCLE_PUR.peuples, deux_presages=True)
    assert pur.central_track is None and pur.central_track_bis is None
    sommeils = [c for c in eligible_central_cards(st.config.active_tiles) if FIN_ALTERNATIVE_CARDS[c].famille == FAMILLE_SOMMEIL]
    force, _, _ = _jouer("R12", CERCLE_DEUX.peuples, deux_presages=True, central_card_override=sommeils[-1])
    assert force.central_track_bis.card_id == sommeils[-1] and force.central_track.card_id == st.central_track.card_id
    sans, _, _ = _jouer("R12", CERCLE_DEUX.peuples)
    assert sans.central_track is not None and sans.central_track_bis is None


def test_deux_presages_le_premier_accompli_arrete_la_partie() -> None:
    """Le Sommeil, seconde piste, arrête la partie à lui seul quand son Seuil est atteint."""
    cfg0 = GameConfig(peuples=CERCLE_HARPIE.peuples, ruleset_profile=RULESET_PROFILE_CANDIDAT)
    sommeils = {c: (1, 1, 1, 1) for c in eligible_central_cards(cfg0.active_tiles) if FIN_ALTERNATIVE_CARDS[c].famille == FAMILLE_SOMMEIL}
    st, res, _ = _jouer("E1_HARPIE", CERCLE_HARPIE.peuples, deux_presages=True, presage_seuils_override=sommeils)
    assert st.central_track.famille == FAMILLE_EVEIL and st.central_track.remaining > 0
    assert res.outcome == "TRIOMPHE_SOMMEIL" and res.tour_fin < 7 and st.central_track_bis.remaining <= 0


def test_eveil_a_deux_compteurs() -> None:
    """Parades au Seuil mais palets insuffisants : pas d'arrêt. Les deux Seuils atteints : arrêt par l'Éveil."""
    cfg0 = GameConfig(peuples=CERCLE_EVEIL.peuples, ruleset_profile=RULESET_PROFILE_CANDIDAT)
    eveils = {c: (1, 1, 1, 1) for c in eligible_central_cards(cfg0.active_tiles)}
    n = len(CERCLE_EVEIL.peuples)
    _, res_libre, _ = _jouer("R33", CERCLE_EVEIL.peuples, presage_seuils_override=eveils)
    assert res_libre.outcome == "TRIOMPHE_EVEIL" and res_libre.tour_fin == 1
    bloque, res_bloque, _ = _jouer("R33", CERCLE_EVEIL.peuples, presage_seuils_override=eveils, eveil_seuil_palets=(99, 99, 99, 99))
    assert res_bloque.outcome == "DECOMPTE_FINAL" and bloque.central_track.remaining <= 0
    st, res, _ = _jouer("R33", CERCLE_EVEIL.peuples, presage_seuils_override=eveils, eveil_seuil_palets=(4, 4, 4, 4))
    assert res.outcome == "TRIOMPHE_EVEIL" and st.palets_retires >= 4
    assert st.fact_journal is not None
    tours = st.fact_journal.to_dict()["turns"]
    serie = [t["palets_retires"] for t in tours]
    assert serie == sorted(serie) and all(x < 4 for x in serie[:-1]) and serie[-1] >= 4
    restants = sum(p.arbres_debout + p.souches for ray in bloque.rayons for p in ray.parcelles)
    assert bloque.palets_retires >= 11 * n - restants > 0


def test_harpie_une_seule_proie_par_tour() -> None:
    def oublis_par_tour(**options: Any) -> Counter[int]:
        _, _, ops = _jouer("E1_HARPIE", CERCLE_HARPIE.peuples, tenir_coute_que_coute=False, **options)
        return Counter(int(op["tour"]) for op in ops if op["action"] == "OUBLI_MACHINE" and op["source"] == _GARDIEN_OUBLI_PAR_DEFENSEUR)

    libre, bridee = oublis_par_tour(), oublis_par_tour(harpie_une_proie=True)
    assert max(libre.values()) == 2
    assert bridee and max(bridee.values()) == 1


def test_piege_sur_demande() -> None:
    """Tout Piège tendu l'est sur une parcelle où se tient un Défenseur du Peuple du secteur."""

    class Temoin:
        def __init__(self, inner: Any) -> None:
            self._i = inner
            self.offres = 0
            self.tendus = 0

        def __getattr__(self, k: str) -> Any:
            return getattr(self._i, k)

        def choose_accalmie_action(self, obs: Any, legal_actions: Any) -> Any:
            for a in legal_actions:
                if a[0] == "TENDRE_PIEGE":
                    self.offres += 1
                    assert int(a[4]) in obs.rayons[int(a[4])].parcelles[int(a[5]) - 1].defenseurs
            act = self._i.choose_accalmie_action(obs, legal_actions)
            self.tendus += act[0] == "TENDRE_PIEGE"
            return act

    temoin = Temoin(make_agent("C_APPEL_PIEGE", bot_seed=5))
    cfg = GameConfig(peuples=CERCLE_REPTILES.peuples, ruleset_profile=RULESET_PROFILE_CANDIDAT, piege_sur_demande=True, tenir_coute_que_coute=False)
    st = GameState(cfg, record_journal=True)
    play_game(st, GameScenario.generate(4242), cast(Any, temoin), check_invariants=True)
    assert temoin.offres > 0 and temoin.tendus > 0
    _, _, libre = _jouer("E1_SECRET_EQUIPE", CERCLE_REPTILES.peuples)
    _, _, bride = _jouer("E1_SECRET_EQUIPE", CERCLE_REPTILES.peuples, piege_sur_demande=True)
    assert sum(op["action"] == "TENDRE_PIEGE_RESERVE" for op in bride) < sum(op["action"] == "TENDRE_PIEGE_RESERVE" for op in libre)


@pytest.mark.parametrize("prof", ("B3_ATTENTIF", "R33_SANS_TENIR", "C_SACRIFICE_LISIERE", "C_APPEL_PIEGE", "C_HARPIE_SOLO", "A3_SENTINELLE_SECRET"))
def test_jeu_remanie_complet_3j_a_6j(prof: str) -> None:
    """Toutes options allumées : parties complètes, invariants et journal M0.1 propres."""
    for n_players in (3, 4, 5, 6):
        circle = next(c for c in ALL_197_CIRCLES if c.n_players == n_players)
        st, res, _ = _jouer(prof, circle.peuples, 5600 + n_players, **TOUT)
        assert res.tour_fin >= 1 and audit_invariants(st) == []
        assert st.fact_journal is not None
        rep, _ = validate_fact_journal(st.fact_journal.to_dict(), strict_details=True)
        assert rep.ok_contrat and rep.ok_comptable and rep.ok_tours and rep.ok_fin
        assert rep.ok_details and not rep.detail_errors


def test_jeu_remanie_avec_le_joueur_par_anticipation() -> None:
    st, res, _ = _jouer("B6_ROLLOUT", next(c for c in ALL_197_CIRCLES if c.n_players == 3).peuples, 6601, **TOUT)
    assert res.tour_fin >= 1 and audit_invariants(st) == []


@pytest.mark.parametrize("prof", ("R33_SANS_TENIR", "C_APPEL_PIEGE", "B3_ATTENTIF"))
def test_jeu_remanie_symetrie_chirale_et_rotative(prof: str) -> None:
    """Le tirage des deux Présages et les règles nouvelles ne dépendent ni du sens ni de la rotation de la table."""
    direct, miroir = (oc.peuples for oc in ALL_394_ORIENTED_CIRCLES if oc.circle_id == CERCLE_DEUX.circle_id)
    issues = []
    for orient in (direct, miroir, direct[1:] + direct[:1], direct[2:] + direct[:2]):
        st, res, _ = _jouer(prof, orient, 7701, **TOUT)
        cartes = (st.central_track.card_id, st.central_track_bis.card_id)
        issues.append((cartes, res.tour_fin, res.outcome, res.score_final, tuple(st.rayons[st.config.seat_of(p) or 0].total_arbres() for p in sorted(orient))))
    assert issues[0] == issues[1] == issues[2] == issues[3], issues
