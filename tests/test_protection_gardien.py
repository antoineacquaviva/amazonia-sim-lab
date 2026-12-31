"""Tests de la protection du Gardien (second remaniement du candidat, décisions d'auteur du 31 décembre 2026).

Règle, éteinte par défaut : chaque Gardien bâti a un emplacement de protection pour un Défenseur. Le Défenseur qui y
passe le Ménage reçoit un marqueur ; à sa sortie en forêt il compte double, et rend son marqueur au Ménage suivant.
Avec `eveil_compte='PROTEGES'`, chaque protégé d'une Parade réussie avance le Présage d'Éveil d'un cran ; avec
`eveil_insectes`, chaque Insecte de cette Parade aussi.
"""

from __future__ import annotations

from typing import Any, cast

import pytest

from analysis.lecteurs_v1.journal_io import validate_fact_journal
from bots import make_agent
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
from engine.catalog import CATALOG_30_TILES, FAMILLE_GARDIEN
from engine.fin_alternative import (
    FAMILLE_EVEIL,
    FAMILLE_SOMMEIL,
    FIN_ALTERNATIVE_CARDS,
    eligible_central_cards,
)
from engine.state import STATUS_A_CONSTRUIRE

EVEILS = tuple(c for c, d in FIN_ALTERNATIVE_CARDS.items() if d.famille == FAMILLE_EVEIL)
SOMMEILS = tuple(c for c, d in FIN_ALTERNATIVE_CARDS.items() if d.famille == FAMILLE_SOMMEIL)

BASE: dict[str, Any] = {
    "tenir_coute_que_coute": False,
    "deux_presages": True,
    "coups_d_eclat": False,
    "harpie_une_proie": True,
    "piege_sur_demande": True,
    "protection_gardien": True,
}
COMPTEUR: dict[str, Any] = {**BASE, "eveil_compte": "PROTEGES"}


def _seuils(eveil: int, sommeil: int = 99) -> dict[str, tuple[int, int, int, int]]:
    e = (eveil, eveil, eveil, eveil)
    so = (sommeil, sommeil, sommeil, sommeil)
    return {**dict.fromkeys(EVEILS, e), **dict.fromkeys(SOMMEILS, so)}


def _familles(peuples: tuple[str, ...]) -> set[str]:
    cfg = GameConfig(peuples=peuples, ruleset_profile=RULESET_PROFILE_CANDIDAT)
    return {FIN_ALTERNATIVE_CARDS[c].famille for c in eligible_central_cards(cfg.active_tiles)}


def _gardiens(peuples: tuple[str, ...]) -> int:
    cfg = GameConfig(peuples=peuples, ruleset_profile=RULESET_PROFILE_CANDIDAT)
    return sum(CATALOG_30_TILES[t].famille == FAMILLE_GARDIEN for t in cfg.active_tiles)


CERCLE = next(
    c
    for c in ALL_197_CIRCLES
    if c.n_players == 4 and _familles(c.peuples) == {FAMILLE_EVEIL, FAMILLE_SOMMEIL} and _gardiens(c.peuples) >= 4
)
CERCLE_INSECTES = next(
    c
    for c in ALL_197_CIRCLES
    if c.n_players == 5 and "INSECTES" in c.peuples and FAMILLE_EVEIL in _familles(c.peuples) and _gardiens(c.peuples) >= 4
)


def _d(op: dict[str, Any]) -> dict[str, str]:
    return dict(x.split("=", 1) for x in op["detail"].split(";") if "=" in x)


def _jouer(
    prof: str, peuples: tuple[str, ...], seed: int = 4242, *, agent: Any = None, **options: Any
) -> tuple[GameState, Any, list[dict[str, Any]]]:
    cfg = GameConfig(
        peuples=peuples,
        difficulty="NORMAL",
        ruleset_profile=RULESET_PROFILE_CANDIDAT,
        central_card_override=options.pop("central_card_override", "AUTO"),
        **options,
    )
    st = GameState(cfg, record_journal=True)
    ag = agent if agent is not None else make_agent(prof, bot_seed=5)
    res = play_game(st, GameScenario.generate(seed), cast(Any, ag), check_invariants=True)
    assert st.fact_journal is not None
    return st, res, st.fact_journal.to_dict()["operations"]


def test_defauts_inchanges_et_validation() -> None:
    cfg = GameConfig(peuples=CERCLE.peuples, ruleset_profile=RULESET_PROFILE_CANDIDAT)
    assert not cfg.protection_gardien and cfg.eveil_compte == "PARADES" and not cfg.eveil_insectes
    with pytest.raises(ValueError):
        GameConfig(peuples=CERCLE.peuples, ruleset_profile=RULESET_PROFILE_CANDIDAT, eveil_compte="PROTEGES")
    with pytest.raises(ValueError):
        GameConfig(peuples=CERCLE.peuples, ruleset_profile=RULESET_PROFILE_CANDIDAT, protection_gardien=True, eveil_insectes=True)
    with pytest.raises(ValueError):
        GameConfig(peuples=CERCLE.peuples, ruleset_profile=RULESET_PROFILE_CANDIDAT, protection_gardien=True, eveil_compte="AUTRE")
    # Option éteinte : ni pose de protection, ni champ renseigné dans l'observation
    st, _, ops = _jouer("C_PROTEGE_CYCLE", CERCLE.peuples, tenir_coute_que_coute=False)
    assert not st.protection and not st.proteges_foret
    assert not any("PROTE" in op["action"] for op in ops)
    assert st.make_observation(0).protection == () and st.make_observation(0).proteges_foret == ()


class _Temoin:
    """Enveloppe d'un joueur simulé : vérifie à chaque pose ce que la règle autorise."""

    def __init__(self, inner: Any) -> None:
        self._i = inner
        self.mises = 0
        self.sorties = 0
        self.restes = 0

    def __getattr__(self, k: str) -> Any:
        return getattr(self._i, k)

    def choose_wave_action(self, obs: Any, legal_actions: Any, *, wave: int) -> Any:
        me = obs.observer_seat
        etat = {t: (s, m) for t, s, m in obs.protection}
        marques = {t for t, (s, m) in etat.items() if s == me and m}
        for a in legal_actions:
            if a[0] == "PROTEGER":
                tuile = obs.tile(str(a[1]))
                assert CATALOG_30_TILES[str(a[1])].famille == FAMILLE_GARDIEN
                assert tuile.status != STATUS_A_CONSTRUIRE and not tuile.in_bag
                assert str(a[1]) not in etat and obs.hands[me] >= 1
            elif a[0] == "FORET" and len(a) >= 5:
                assert str(a[4]) in marques, "seul un Défenseur marqué peut sortir"
                assert wave == 2 or int(a[1]) == me, "en 1re vague, la sortie se fait chez soi"
                assert wave == 1 or obs.hands[me] == 0, "en 2e vague, un pion en main se pose d'abord"
            elif a[0] == "PASSER" and len(legal_actions) > 1:
                assert marques, "passer n'est offert qu'à qui garde un protégé sur sa Carte"
        act = self._i.choose_wave_action(obs, legal_actions, wave=wave)
        self.mises += act[0] == "PROTEGER"
        self.sorties += act[0] == "FORET" and len(act) >= 5
        self.restes += act[0] == "PASSER" and len(legal_actions) > 1
        return act


def test_cinematique_mise_marqueur_sortie() -> None:
    """La pose, le marqueur posé au Ménage, la sortie au tour suivant, le marqueur rendu au Ménage d'après."""
    temoin = _Temoin(make_agent("C_PROTEGE_CYCLE", bot_seed=5))
    st, _, ops = _jouer("", CERCLE.peuples, agent=temoin, presage_seuils_override=_seuils(99), **COMPTEUR)
    assert temoin.mises > 0 and temoin.sorties > 0
    poses = [op for op in ops if op["action"] in ("POSE_VAGUE1_PROTECTION", "POSE_VAGUE2_PROTECTION")]
    marques = [op for op in ops if op["action"] == "MARQUEUR_PROTEGE"]
    sorties = [op for op in ops if op["action"] == "SORTIE_PROTEGE"]
    assert poses and marques and sorties
    for sortie in sorties:
        x = _d(sortie)
        # Le marqueur a été posé à un Ménage antérieur, sur le même Gardien et pour le même joueur
        assert any(
            m["tour"] < sortie["tour"] and _d(m)["tile"] == x["tile"] and _d(m)["seat"] == x["seat"] for m in marques
        )
    # Une sortie est aussi une pose en forêt ordinaire, tracée comme telle
    assert all(
        any(
            o["tour"] == s["tour"]
            and o["action"] == f"POSE_VAGUE{_d(s)['vague']}_FORET"
            and _d(o)["seat"] == _d(s)["seat"]
            and (_d(o)["secteur"], _d(o)["parcelle"]) == (_d(s)["secteur"], _d(s)["parcelle"])
            for o in ops
        )
        for s in sorties
    )
    assert audit_invariants(st) == []


def test_le_protege_compte_double_et_seul_il_avance_l_eveil() -> None:
    crans = 0
    vus = 0
    for seed in (4242, 4243, 4244):
        _, _, ops = _jouer("C_PROTEGE_CYCLE", CERCLE.peuples, seed, presage_seuils_override=_seuils(99), **COMPTEUR)
        for i, op in enumerate(ops):
            if op["action"] != "PARADE":
                continue
            x = _d(op)
            k = int(x["proteges"])
            suivant = ops[i + 1] if i + 1 < len(ops) else {"action": ""}
            if k == 0:
                assert suivant["action"] != "AVANCE_PISTE_EVEIL", "une Parade sans protégé n'avance pas l'Éveil"
                continue
            vus += 1
            # Défense au moins égale aux pions présents plus un point par protégé
            assert int(x["defense"]) >= len(x["defenseurs_seats"].split(",")) + k
            assert suivant["action"] == "AVANCE_PISTE_EVEIL" and int(_d(suivant)["delta"]) == k
            crans += k
    assert vus > 0 and crans >= vus


def test_variante_insectes_un_cran_par_insecte() -> None:
    vus = 0
    for seed in range(4242, 4250):
        _, _, ops = _jouer(
            "C_PROTEGE_CYCLE", CERCLE_INSECTES.peuples, seed, presage_seuils_override=_seuils(99), eveil_insectes=True, **COMPTEUR
        )
        for i, op in enumerate(ops):
            if op["action"] != "PARADE":
                continue
            x = _d(op)
            attendu = int(x["proteges"]) + int(x["insectes_presents"])
            suivant = ops[i + 1] if i + 1 < len(ops) else {"action": ""}
            if attendu == 0:
                assert suivant["action"] != "AVANCE_PISTE_EVEIL"
            else:
                assert suivant["action"] == "AVANCE_PISTE_EVEIL" and int(_d(suivant)["delta"]) == attendu
                vus += int(x["insectes_presents"]) > 0
    assert vus > 0


def test_le_seuil_atteint_arrete_la_partie() -> None:
    st, res, ops = _jouer("C_PROTEGE_CYCLE", CERCLE.peuples, presage_seuils_override=_seuils(1), **COMPTEUR)
    assert res.outcome == "TRIOMPHE_EVEIL" and res.tour_fin < 7
    assert st.central_track.famille == FAMILLE_EVEIL and st.central_track.remaining <= 0
    assert any(op["action"] == "AVANCE_PISTE_EVEIL" for op in ops)
    # Sans le compteur des protégés, la même table va au bout : les Parades ordinaires ne sont plus comptées
    _, res7, _ = _jouer("R33_SANS_TENIR", CERCLE.peuples, presage_seuils_override=_seuils(1), **COMPTEUR)
    assert res7.outcome == "DECOMPTE_FINAL" and res7.tour_fin == 7


def test_deux_pions_sur_un_emplacement_un_seul_reste() -> None:
    """Deux Peuples visent le même emplacement à la même vague : le premier dans l'ordre universel le garde."""

    class Ruee:
        def __init__(self, inner: Any) -> None:
            self._i = inner

        def __getattr__(self, k: str) -> Any:
            return getattr(self._i, k)

        def choose_wave_action(self, obs: Any, legal_actions: Any, *, wave: int) -> Any:
            prot = sorted((a for a in legal_actions if a[0] == "PROTEGER"), key=lambda a: str(a[1]))
            if wave == 2 and prot:
                return prot[0]
            return self._i.choose_wave_action(obs, legal_actions, wave=wave)

        def choose_wave2_lock(self, obs: Any, chosen_action: Any, legal_actions: Any) -> bool:
            if chosen_action[0] == "PROTEGER":
                return True
            return bool(self._i.choose_wave2_lock(obs, chosen_action, legal_actions))

    manquees = 0
    for seed in (4242, 4243, 4244, 4245):
        st, _, ops = _jouer("", CERCLE.peuples, seed, agent=Ruee(make_agent("C_BATISSEUR_GARDIENS", bot_seed=5)), **BASE)
        manquees += sum(op["action"] == "PROTECTION_MANQUEE" for op in ops)
        assert audit_invariants(st) == []
        assert all(len({t for t, _s, _m in tour["protection"]}) == len(tour["protection"]) for tour in st.fact_journal.to_dict()["turns"])
    assert manquees > 0


@pytest.mark.parametrize(
    "prof", ("B3_ATTENTIF", "C_PROTEGE_CYCLE", "C_PROTEGE_LIBRE", "C_BATISSEUR_GARDIENS", "R33_SANS_TENIR", "A3_SENTINELLE_SECRET", "B1_DEBUTANT")
)
def test_parties_completes_3j_a_6j(prof: str) -> None:
    """Protection et compteur allumés : parties complètes, invariants et journal M0.1 propres."""
    for n_players in (3, 4, 5, 6):
        circle = next(c for c in ALL_197_CIRCLES if c.n_players == n_players and _gardiens(c.peuples) >= 2)
        seuils = _seuils(n_players - 1, 6)
        st, res, _ = _jouer(prof, circle.peuples, 5600 + n_players, presage_seuils_override=seuils, eveil_insectes=True, **COMPTEUR)
        assert res.tour_fin >= 1 and audit_invariants(st) == []
        assert st.fact_journal is not None
        rep, _ = validate_fact_journal(st.fact_journal.to_dict(), strict_details=True)
        assert rep.ok_contrat and rep.ok_comptable and rep.ok_tours and rep.ok_fin
        assert rep.ok_details and not rep.detail_errors


@pytest.mark.parametrize("prof", ("B4_EXPERT", "B6_ROLLOUT"))
def test_les_joueurs_a_recherche_jouent_la_regle(prof: str) -> None:
    circle = next(c for c in ALL_197_CIRCLES if c.n_players == 3 and _gardiens(c.peuples) >= 4)
    st, res, _ = _jouer(prof, circle.peuples, 6601, presage_seuils_override=_seuils(2, 6), **COMPTEUR)
    assert res.tour_fin >= 1 and audit_invariants(st) == []


@pytest.mark.parametrize("prof", ("C_PROTEGE_CYCLE", "B3_ATTENTIF"))
def test_symetrie_chirale_et_rotative(prof: str) -> None:
    """La protection ne dépend ni du sens ni de la rotation de la table."""
    direct, miroir = (oc.peuples for oc in ALL_394_ORIENTED_CIRCLES if oc.circle_id == CERCLE.circle_id)
    issues = []
    for orient in (direct, miroir, direct[1:] + direct[:1], direct[2:] + direct[:2]):
        st, res, ops = _jouer(prof, orient, 7701, presage_seuils_override=_seuils(3, 6), **COMPTEUR)
        mises = sorted((op["tour"], _d(op)["tile"], orient[int(_d(op)["seat"])]) for op in ops if "_PROTECTION" in op["action"])
        issues.append(
            (res.tour_fin, res.outcome, res.score_final, tuple(st.rayons[st.config.seat_of(p) or 0].total_arbres() for p in sorted(orient)), tuple(mises))
        )
    assert issues[0] == issues[1] == issues[2] == issues[3], issues


def test_sans_le_cran_de_la_jumelle() -> None:
    """`jumelle_cran=False` : un Présage ne s'accomplit plus à un cran du Seuil, même Jumelle Enracinée."""
    from engine.fin_alternative import check_central_stop
    from engine.state import STATUS_EN_REPOUSSE

    for cran, attendu in ((True, True), (False, False)):
        cfg = GameConfig(peuples=CERCLE.peuples, ruleset_profile=RULESET_PROFILE_CANDIDAT, central_card_override="AUTO", jumelle_cran=cran)
        st = GameState(cfg, record_journal=True)
        play_game(st, GameScenario.generate(4242), cast(Any, make_agent("B1_DEBUTANT", bot_seed=5)), check_invariants=True)
        assert st.central_track is not None
        st.central_track.remaining = 1
        st.tiles[st.central_track.jumelle_id].status = STATUS_EN_REPOUSSE
        assert check_central_stop(st)[0] is attendu
        st.central_track.remaining = 0
        assert check_central_stop(st)[0] is True


VARIANTE: dict[str, Any] = {**COMPTEUR, "marqueur_jusqu_a_parade": True}


def test_variante_validation() -> None:
    with pytest.raises(ValueError):
        GameConfig(peuples=CERCLE.peuples, ruleset_profile=RULESET_PROFILE_CANDIDAT, marqueur_jusqu_a_parade=True)
    cfg = GameConfig(peuples=CERCLE.peuples, ruleset_profile=RULESET_PROFILE_CANDIDAT)
    assert not cfg.marqueur_jusqu_a_parade


def test_variante_le_marqueur_rentre_en_main_et_part_a_la_parade() -> None:
    """Marqueur gardé jusqu'à la prochaine Parade réussie : gagné au Ménage, rendu à la Parade, un cran chacun."""
    gagnes = joues = crans = 0
    for seed in (4242, 4243, 4244):
        st, _, ops = _jouer("C_PROTEGE_CYCLE", CERCLE.peuples, seed, presage_seuils_override=_seuils(99), **VARIANTE)
        assert st.fact_journal is not None
        tours = st.fact_journal.to_dict()["turns"]
        # Au Ménage, les emplacements sont vides : les Défenseurs sont rentrés en main avec leur marqueur
        assert all(tour["protection"] == [] for tour in tours[:-1])
        assert all(0 <= m <= 2 for tour in tours for m in tour["marqueurs"])
        gagnes_p = sum(op["action"] == "MARQUEUR_PROTEGE" for op in ops)
        joues += sum(op["action"] == "SORTIE_PROTEGE" for op in ops)
        crans_p = 0
        vus_tour: dict[tuple[int, str, str], int] = {}
        for i, op in enumerate(ops):
            if op["action"] != "PARADE":
                continue
            x = _d(op)
            k = int(x["proteges"])
            cle = (op["tour"], x["secteur"], x["parcelle"])
            if k > 0:
                # Le marqueur est rendu à la première Parade : jamais deux Parades « avec protégé » au même endroit
                assert cle not in vus_tour
                vus_tour[cle] = k
                assert ops[i + 1]["action"] == "AVANCE_PISTE_EVEIL" and int(_d(ops[i + 1])["delta"]) == k
                crans_p += k
        gagnes += gagnes_p
        crans += crans_p
        # Marqueurs gagnés = marqueurs rendus à une Parade + marqueurs encore détenus à la fin
        assert gagnes_p >= crans_p
        assert sum(st.marqueurs) <= gagnes_p - crans_p
        assert audit_invariants(st) == []
    assert gagnes > 0 and joues > 0 and crans > 0


@pytest.mark.parametrize("prof", ("B3_ATTENTIF", "C_PROTEGE_CYCLE", "C_PROTEGE_LIBRE", "R33_SANS_TENIR", "B1_DEBUTANT"))
def test_variante_parties_completes_3j_a_6j(prof: str) -> None:
    for n_players in (3, 4, 5, 6):
        circle = next(c for c in ALL_197_CIRCLES if c.n_players == n_players and _gardiens(c.peuples) >= 2)
        st, res, _ = _jouer(prof, circle.peuples, 5600 + n_players, presage_seuils_override=_seuils(3, 6), **VARIANTE)
        assert res.tour_fin >= 1 and audit_invariants(st) == []
        assert st.fact_journal is not None
        rep, _ = validate_fact_journal(st.fact_journal.to_dict(), strict_details=True)
        assert rep.ok_contrat and rep.ok_comptable and rep.ok_tours and rep.ok_fin
        assert rep.ok_details and not rep.detail_errors


@pytest.mark.parametrize("prof", ("B4_EXPERT", "B6_ROLLOUT"))
def test_variante_les_joueurs_a_recherche(prof: str) -> None:
    circle = next(c for c in ALL_197_CIRCLES if c.n_players == 3 and _gardiens(c.peuples) >= 4)
    st, res, _ = _jouer(prof, circle.peuples, 6601, presage_seuils_override=_seuils(2, 6), **VARIANTE)
    assert res.tour_fin >= 1 and audit_invariants(st) == []


@pytest.mark.parametrize("prof", ("C_PROTEGE_CYCLE", "B3_ATTENTIF"))
def test_variante_symetrie_chirale_et_rotative(prof: str) -> None:
    direct, miroir = (oc.peuples for oc in ALL_394_ORIENTED_CIRCLES if oc.circle_id == CERCLE.circle_id)
    issues = []
    for orient in (direct, miroir, direct[1:] + direct[:1], direct[2:] + direct[:2]):
        st, res, _ = _jouer(prof, orient, 7701, presage_seuils_override=_seuils(3, 6), **VARIANTE)
        issues.append((res.tour_fin, res.outcome, res.score_final, tuple(st.rayons[st.config.seat_of(p) or 0].total_arbres() for p in sorted(orient))))
    assert issues[0] == issues[1] == issues[2] == issues[3], issues
