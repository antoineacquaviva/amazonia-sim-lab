"""Lot 3 : épreuve de la première pose (campaigns/competence.py)."""

from __future__ import annotations

from typing import Any

import pytest

from bots import make_agent
from campaigns.competence import (
    _finir_le_tour,
    _PoseForcee,
    avantage_croise,
    avantage_direct,
    bilan_des_tuiles,
    chercher_les_mondes,
    epreuve_premiere_pose,
    regret_de_la_pose,
    render_epreuve,
    verdict_de_pose,
)
from engine import GameConfig, GameScenario, GameState, play_game
from engine.core import run_step1_ecoute
from scripts.labo import main as labo_main


class _Journal:
    """Relaie un agent en notant chaque pose rendue : (tour, vague, siège, action)."""

    def __init__(self, inner: Any) -> None:
        self.inner = inner
        self.poses: list[tuple[int, int, int, Any]] = []

    def choose_wave_action(self, obs: Any, legal_actions: Any, *, wave: int) -> Any:
        action = self.inner.choose_wave_action(obs, legal_actions, wave=wave)
        self.poses.append((obs.tour, wave, obs.observer_seat, action))
        return action

    def choose_wave2_lock(self, obs: Any, chosen_action: Any, legal_actions: Any) -> bool:
        return bool(self.inner.choose_wave2_lock(obs, chosen_action, legal_actions))

    def choose_oiseaux_die(self, obs: Any, piece: Any, dice: Any) -> int:
        return self.inner.choose_oiseaux_die(obs, piece, dice)

    def choose_order(self, obs: Any, context: str, items: Any) -> Any:
        return self.inner.choose_order(obs, context, items)

    def choose_option(self, obs: Any, context: str, tile_id: str, options: Any) -> Any:
        return self.inner.choose_option(obs, context, tile_id, options)

    def choose_accalmie_action(self, obs: Any, legal_actions: Any) -> Any:
        return self.inner.choose_accalmie_action(obs, legal_actions)


def test_avantage_croise_et_direct_encadrent() -> None:
    # Action 0 vaut toujours 2 de plus que l'action 1 : les deux estimations sont exactes
    net = [[5.0, 7.0, 5.0, 7.0], [3.0, 5.0, 3.0, 5.0]]
    assert avantage_croise(net, [0], [1]) == 2.0 and avantage_croise(net, [1], [0]) == -2.0
    assert avantage_direct(net, [0], [1]) == 2.0 and avantage_direct(net, [1], [0]) == -2.0
    # Regret : positif quand la pose choisie est moins bonne que la meilleure, nul quand c'est elle
    assert regret_de_la_pose(net, 1) == (2.0, 2.0) and regret_de_la_pose(net, 0) == (0.0, 0.0)
    trois = [[1.0, 1.0, 1.0, 1.0], [4.0, 4.0, 4.0, 4.0], [2.0, 2.0, 2.0, 2.0]]
    assert [regret_de_la_pose(trois, k) for k in range(3)] == [(3.0, 3.0), (0.0, 0.0), (2.0, 2.0)]
    # Quatre actions de même valeur moyenne, bruitées. Mesurer « la meilleure » là où on l'a choisie
    # la flatte : l'estimation directe penche vers le groupe nombreux, la croisée vers le petit.
    bruit = [[0.0, 0.0, 0.0, 0.0], [3.0, -3.0, 3.0, -3.0], [-3.0, 3.0, -3.0, 3.0], [3.0, 3.0, -3.0, -3.0]]
    assert avantage_croise(bruit, [0], [1, 2, 3]) >= 0.0 >= avantage_direct(bruit, [0], [1, 2, 3])
    biaise = [[0.0, 0.0, 0.0, 0.0], [3.0, -3.0, 3.0, -3.0], [-3.0, 3.0, -3.0, 3.0]]
    assert avantage_croise(biaise, [0], [1, 2]) == pytest.approx(3.0)  # le « meilleur » d'une moitié perd sur l'autre
    assert avantage_direct(biaise, [0], [1, 2]) == pytest.approx(0.0)


def test_bilan_des_tuiles_egalite_et_bornes() -> None:
    foret, autre_foret, tuile, rare = ("FORET", 0, 2, False), ("FORET", 0, 3, False), ("TUILE", "#04", False), ("TUILE", "#21", False)
    # La tuile #04 fait jeu égal avec la meilleure pose en forêt : elle compte parmi les meilleures
    valeurs = [[5.0, 5.0, 5.0, 5.0], [3.0, 3.0, 3.0, 3.0], [5.0, 5.0, 5.0, 5.0], [1.0, 1.0, 1.0, 1.0]]
    bilan = bilan_des_tuiles((foret, autre_foret, tuile, rare), valeurs)
    assert set(bilan) == {"#04", "#21"}
    assert bilan["#04"] == {"avantage": 0.0, "avantage_plancher": 0.0, "meilleure": 1.0}
    assert bilan["#21"] == {"avantage": -4.0, "avantage_plancher": -4.0, "meilleure": 0.0}
    # Seule pose possible hors de la tuile : pas de comparaison, la tuile n'est pas jugée
    assert bilan_des_tuiles((tuile, ("TUILE", "#04", True)), [[1.0, 2.0], [2.0, 1.0]]) == {}


def test_les_bots_sont_interroges_avec_la_vue_du_moment_de_la_pose(monkeypatch: pytest.MonkeyPatch) -> None:
    """La vue juste après l'Écoute n'est pas celle que le moteur donne à la 1re pose."""
    from campaigns import competence

    vues: list[tuple[str, int, int]] = []
    fabrique = competence.make_agent

    def espion(kind: str, *, bot_seed: int) -> Any:
        agent: Any = fabrique(kind, bot_seed=bot_seed)
        d_origine = agent.choose_wave_action

        def choose_wave_action(obs: Any, legal_actions: Any, *, wave: int) -> Any:
            vues.append((kind, wave, obs.wave))
            return d_origine(obs, legal_actions, wave=wave)

        agent.choose_wave_action = choose_wave_action
        return agent

    monkeypatch.setattr(competence, "make_agent", espion)
    res = epreuve_premiere_pose(candidats=("B0_UNIFORME",), positions=4, mondes=4, max_essais=1500, workers=1)
    assert res["cas"] >= 1
    du_candidat = [v for v in vues if v[0] == "B0_UNIFORME"]
    assert len(du_candidat) == res["cas"]
    assert all(vague == 1 and vue_vague == 1 for _, vague, vue_vague in du_candidat)
    # Toute pose de 1re vague, dans les parties jouées aussi, arrive avec une vue de 1re vague
    assert all(vue_vague == vague for _, vague, vue_vague in vues)


def test_verdict_de_pose_prend_la_borne_defavorable() -> None:
    haut = {"moyenne": 1.0, "ic95": [0.2, 1.8]}
    bas = {"moyenne": -1.0, "ic95": [-1.8, -0.2]}
    flou = {"moyenne": 0.1, "ic95": [-0.5, 0.7]}
    assert verdict_de_pose(5, haut, haut, 80.0) == "TROP_PEU_DE_CAS"
    assert verdict_de_pose(20, haut, haut, 70.0) == "SOUVENT_LA_MEILLEURE_POSE"
    # Le plafond seul ne suffit pas à dire « souvent » : il faut que le plancher soit positif aussi
    assert verdict_de_pose(20, haut, flou, 70.0) == "PARTAGE"
    assert verdict_de_pose(20, bas, bas, 10.0) == "RAREMENT_LA_MEILLEURE_POSE"
    # Le plancher seul ne suffit pas à dire « rarement » : il faut que le plafond soit négatif aussi
    assert verdict_de_pose(20, flou, bas, 10.0) == "PARTAGE"
    assert verdict_de_pose(20, bas, bas, 40.0) == "PARTAGE"
    assert verdict_de_pose(20, flou, flou, 30.0) == "PARTAGE"


def test_relever_sans_imposer_ne_change_rien() -> None:
    """Y compris pour la confirmation de 2e vague (crochet facultatif, que l'enveloppe doit relayer)."""

    def partie(kind: str, graine: int, enveloppe: bool) -> tuple[int, _PoseForcee | None]:
        st = GameState(GameConfig(peuples=("M", "R", "O", "H")))
        base = make_agent(kind, bot_seed=graine)
        sonde = _PoseForcee(base, 1) if enveloppe else None
        res = play_game(st, GameScenario.generate(graine), sonde or base, check_invariants=False)
        return (res.score_final, sonde)

    for kind, graines in (("B3_ATTENTIF", range(11, 23)), ("B2_FAMILIAL", range(11, 17)), ("B4_EXPERT", (11, 12))):
        for graine in graines:
            libre, sonde = partie(kind, graine, True)
            assert libre == partie(kind, graine, False)[0], (kind, graine)
            assert sonde is not None and sonde.legal is not None and sonde.obs is not None
            assert sonde.obs.observer_seat == 1 and sonde.obs.tour == 1 and sonde.obs.wave == 1


def test_la_pose_imposee_est_jouee_une_fois_et_une_seule() -> None:
    """Entre le bot et le moteur, une seule pose diffère : la première du siège, remplacée par la pose imposée."""
    for graine in (11, 12, 13, 14):
        peuples = ("M", "R", "O", "H")
        sonde = _PoseForcee(make_agent("B3_ATTENTIF", bot_seed=graine), 1)
        play_game(GameState(GameConfig(peuples=peuples)), GameScenario.generate(graine), sonde, check_invariants=False)
        assert sonde.legal is not None and sonde.obs is not None
        propre = make_agent("B3_ATTENTIF", bot_seed=graine).choose_wave_action(sonde.obs, sonde.legal, wave=1)
        autre = next(a for a in sonde.legal if a != propre)

        dedans = _Journal(make_agent("B3_ATTENTIF", bot_seed=graine))
        dehors = _Journal(_PoseForcee(dedans, 1, autre))
        play_game(GameState(GameConfig(peuples=peuples)), GameScenario.generate(graine), dehors, check_invariants=False)
        assert len(dedans.poses) == len(dehors.poses) > 20
        ecarts = [i for i, (a, b) in enumerate(zip(dedans.poses, dehors.poses, strict=True)) if a != b]
        assert len(ecarts) == 1, (graine, ecarts)
        tour, vague, siege, action = dehors.poses[ecarts[0]]
        assert (tour, vague, siege, action) == (1, 1, 1, autre)
        assert dedans.poses[ecarts[0]][3] == propre
        # C'est bien la première pose du siège, et la partie continue au-delà du tour 1
        assert all(p[2] != 1 or p[1] != 1 for p in dehors.poses[: ecarts[0]])
        assert max(p[0] for p in dehors.poses) >= 2


def test_les_mondes_donnent_la_meme_vue_et_d_autres_tirages() -> None:
    etat = GameState(GameConfig(peuples=("M", "R", "O")))
    scenario = GameScenario.generate(41)
    temoin = make_agent("B3_ATTENTIF", bot_seed=41)
    run_step1_ecoute(etat, scenario)
    _finir_le_tour(etat, temoin)
    base = etat.clone()
    vrai = base.clone()
    run_step1_ecoute(vrai, scenario)
    mondes = chercher_les_mondes(base, scenario, 41, [0, 1, 2], 6, 4000)
    assert set(mondes) == {0, 1, 2}
    trouves = 0
    for siege, liste in mondes.items():
        vue = vrai.make_observation(siege)
        # Le premier monde est le vrai tirage
        assert liste[0][1] is scenario and liste[0][0].make_observation(siege) == vue
        assert 1 <= len(liste) <= 6
        for monde, tirage in liste[1:]:
            trouves += 1
            assert tirage is not scenario and tirage.scenario_seed != scenario.scenario_seed
            # Le joueur voit exactement la même chose…
            assert monde.make_observation(siege) == vue
        # … alors que ce qu'il ne voit pas change d'un monde à l'autre
        if len(liste) >= 4:
            caches = {
                tuple(repr(sd.drawn_piece) + repr(sd.dice) for s, sd in enumerate(monde.seat_draws) if s != siege)
                for monde, _ in liste
            }
            assert len(caches) >= 2, siege
    assert trouves >= 3
    # Sans essai permis, il ne reste que le vrai tirage
    seuls = chercher_les_mondes(base, scenario, 41, [0], 6, 0)
    assert len(seuls[0]) == 1


def test_epreuve_deterministe_et_bien_formee() -> None:
    kw: dict[str, Any] = {"candidats": ("B3_ATTENTIF", "B0_UNIFORME"), "positions": 6, "mondes": 4, "max_essais": 1500}
    r1 = epreuve_premiere_pose(workers=1, **kw)
    r2 = epreuve_premiere_pose(workers=2, **kw)
    texte = render_epreuve(r1)
    for r in (r1, r2):
        r["tracabilite"].pop("secondes")
        r["tracabilite"].pop("workers")
    assert r1 == r2
    assert r1["positions_jouees"] == 6 and r1["cas"] >= 1
    assert set(r1["bots"]) == {"B3_ATTENTIF", "B0_UNIFORME"}
    assert all(b["n_cas"] == r1["cas"] for b in r1["bots"].values())
    for b in r1["bots"].values():
        # Le plafond du regret ne peut pas être négatif : la meilleure moyenne vaut au moins celle de la pose choisie
        assert b["regret_plafond_arbres"]["moyenne"] >= 0.0
        assert b["regret_plafond_arbres"]["moyenne"] >= b["regret_arbres"]["moyenne"] - 1e-9
    for ligne in r1["tuiles"]:
        assert 1 <= ligne["n_cas"] <= r1["cas"] and 0.0 <= ligne["parmi_les_meilleures_pct"] <= 100.0
        assert set(ligne["choisie_pct"]) == {"B3_ATTENTIF", "B0_UNIFORME"}
        # Le plancher de l'avantage ne dépasse pas son plafond
        assert ligne["avantage_plancher_arbres"]["moyenne"] <= ligne["avantage_arbres"]["moyenne"] + 1e-9
    # Les cas retenus sont comptés face aux sièges à étudier, par taille de table
    par_taille = r1["sieges_retenus_par_taille"]
    assert r1["sieges_a_etudier"] == sum(v["a_etudier"] for v in par_taille.values()) >= r1["cas"]
    assert r1["cas"] == sum(v["retenus"] for v in par_taille.values())
    assert all(v["retenus"] <= v["a_etudier"] for v in par_taille.values())
    assert "Regret de B3_ATTENTIF : entre" in texte and "Cas retenus" in texte


def test_epreuve_arguments_refuses(capsys: pytest.CaptureFixture[str]) -> None:
    for bad in (
        {"candidats": ("B9",)},
        {"suite": "B9"},
        {"positions_par": "B9"},
        {"tuiles": ("#99",)},
        {"mondes": 5},
        {"mondes": 2},
        {"tours": (1,)},
        {"positions": 0},
    ):
        with pytest.raises(ValueError):
            epreuve_premiere_pose(workers=1, **bad)  # type: ignore[arg-type]
    assert labo_main(["epreuve", "--budget-s", "999"]) == 2
    assert labo_main(["epreuve", "--candidats", "B9"]) == 2
    # Hors VM, la suite ne peut pas être jouée par un bot à recherche : une position dépasse le plafond
    assert labo_main(["epreuve", "--suite", "B4_EXPERT", "--positions", "1"]) == 2
    assert "Erreur" in capsys.readouterr().err


def test_positions_produites_par_un_bot_du_panel_et_non_par_le_temoin() -> None:
    kw: dict[str, Any] = {"candidats": ("B3_ATTENTIF",), "positions": 6, "mondes": 4, "max_essais": 1500, "workers": 1}
    par_b3 = epreuve_premiere_pose(positions_par="B3_ATTENTIF", **kw)
    par_temoin = epreuve_premiere_pose(**kw)
    assert par_b3["positions_produites_par"] == "B3_ATTENTIF" and par_b3["positions_jouees"] == 6
    assert "positions de B3_ATTENTIF" in render_epreuve(par_b3)
    # Les positions ne sont pas les mêmes : les cas et leurs chiffres diffèrent
    assert (par_b3["tuiles"], par_b3["bots"], par_b3["sieges_retenus_par_taille"]) != (
        par_temoin["tuiles"],
        par_temoin["bots"],
        par_temoin["sieges_retenus_par_taille"],
    )
