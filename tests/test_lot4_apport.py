"""Lot 4 : apport de chaque Peuple (campaigns/apport.py, scripts/labo.py apport)."""

from __future__ import annotations

from typing import Any

import pytest

from bots import make_agent
from campaigns import labo
from campaigns.apport import (
    SCHEMA,
    _jouer,
    apport_des_peuples,
    interactions,
    render_apport,
    shapley,
)
from engine.assises import ALL_197_CIRCLES, UNIVERSAL_ORDER
from engine.catalog import CATALOG_30_TILES
from engine.core import play_game
from engine.rng import GameScenario
from engine.state import GameConfig, GameState
from scripts.labo import main as labo_main
from scripts.tir import valider_commande


def test_shapley_partage_exactement_le_gain() -> None:
    # Jeu additif : chacun reçoit son propre apport, et aucune paire n'interagit
    apports = [1.0, 2.5, 4.0]
    v = [sum(a for i, a in enumerate(apports) if (m >> i) & 1) + 10.0 for m in range(8)]
    assert shapley(v, 3) == pytest.approx(apports)
    assert all(abs(x) < 1e-12 for x in interactions(v, 3).values())
    # Jeu « des gants » : rien sans les sièges 0 et 1 ensemble ; le siège 2 n'apporte rien
    gants = [1.0 if (m & 3) == 3 else 0.0 for m in range(8)]
    assert shapley(gants, 3) == pytest.approx([0.5, 0.5, 0.0])
    inter = interactions(gants, 3)
    assert inter[(0, 1)] == pytest.approx(1.0) and inter[(0, 2)] == pytest.approx(0.0) and inter[(1, 2)] == pytest.approx(0.0)
    # Deux joueurs qui se remplacent : l'un ou l'autre suffit
    doublon = [0.0, 1.0, 1.0, 1.0]
    assert shapley(doublon, 2) == pytest.approx([0.5, 0.5]) and interactions(doublon, 2)[(0, 1)] == pytest.approx(-1.0)
    # Quel que soit le jeu, la somme des valeurs est l'écart entre l'équipe complète et l'équipe vide
    quelconque = [3.0, 7.0, 1.0, 9.0, 4.0, 4.0, 8.0, 15.0, 2.0, 6.0, 5.0, 5.0, 11.0, 3.0, 9.0, 20.0]
    assert sum(shapley(quelconque, 4)) == pytest.approx(quelconque[15] - quelconque[0])
    with pytest.raises(ValueError):
        shapley([1.0, 2.0, 3.0], 2)


def test_equipe_toute_forte_ou_toute_neutre_egale_le_bot_seul() -> None:
    """L'équipe mixte ne change rien quand tous les sièges ont le même bot."""
    for i, cercle in enumerate(ALL_197_CIRCLES[3::50]):
        diff = ("NORMAL", "DIFFICILE")[i % 2]
        graine, bot = 7000 + i, 8000 + i
        plein = (1 << cercle.n_players) - 1
        for masque, kind in ((plein, "B3_ATTENTIF"), (0, "B1_DEBUTANT")):
            etat = GameState(GameConfig(peuples=cercle.peuples, difficulty=diff))
            seul = play_game(etat, GameScenario.generate(graine), make_agent(kind, bot_seed=bot), check_invariants=False)
            score, debout = _jouer((cercle.circle_id, diff, graine, bot, "B3_ATTENTIF", "B1_DEBUTANT", masque, (), ()))
            assert score == seul.score_final, (cercle.key, kind)
            assert debout == tuple(sum(p.arbres_debout for p in r.parcelles) for r in etat.rayons)
            assert len(debout) == cercle.n_players and all(0 <= d <= 11 for d in debout)


def _petit(**kw: Any) -> dict[str, Any]:
    args: dict[str, Any] = {"blocs": 16, "n_players": (3,), "difficulties": ("NORMAL",), "workers": 1, "budget_s": 60.0}
    args.update(kw)
    return apport_des_peuples(**args)


def test_petit_plan_complet_deterministe_et_partage_exact() -> None:
    un = _petit()
    assert un["schema"] == SCHEMA and un["plan"]["blocs"] == 16 and un["plan"]["arret"] == "BLOCS_DEMANDES"
    # À 3 joueurs : 8 équipes mixtes et 3 parties « tuiles du Peuple éteintes » par bloc
    assert un["tracabilite"]["parties"] == 16 * (8 + 3)
    assert _petit(workers=2)["peuples"] == un["peuples"]
    # Le partage est exact : la somme des apports, bloc par bloc, vaut le gain total
    somme = sum(f["apport_arbres"]["valeur"] * f["blocs"] for f in un["peuples"].values())
    assert somme == pytest.approx(un["gain_total_arbres"]["valeur"] * 16, abs=0.2)
    assert sum(f["blocs"] for f in un["peuples"].values()) == 16 * 3
    for f in un["peuples"].values():
        assert 0.0 <= f["arbres_debout_sur_son_rayon"]["valeur"] <= 11.0
        assert f["ecart_a_la_part_equitable_arbres"]["ic95"][0] <= f["ecart_a_la_part_equitable_arbres"]["valeur"]
    # À 3 joueurs tous les sièges sont voisins : aucune paire éloignée
    assert un["interaction_de_jeu"]["entre_voisins_arbres"] is not None and un["interaction_de_jeu"]["entre_eloignes_arbres"] is None
    texte = render_apport(un)
    for attendu in ("Apport de chaque Peuple : 16 blocs", "gain à partager", "part équitable", "entre voisins"):
        assert attendu in texte, attendu


def test_budget_garde_fous_et_commande(capsys: pytest.CaptureFixture[str]) -> None:
    court = _petit(blocs=20, budget_s=0.0)
    assert court["plan"]["arret"] == "BUDGET_DE_TEMPS" and court["plan"]["blocs"] == 16 < court["plan"]["blocs_demandes"] == 20
    assert "arrêté par le budget de temps" in render_apport(court)
    for mauvais in (
        {"fort": "B9_ABSENT"},
        {"fort": "B1_DEBUTANT"},
        {"blocs": 1},
        {"options": labo.parse_overrides(["difficulty=NORMAL"])},
    ):
        with pytest.raises(ValueError):
            _petit(**mauvais)
    code = labo_main(["apport", "--blocs", "16", "--joueurs", "3", "--difficulte", "NORMAL", "--workers", "1"])
    sortie = capsys.readouterr().out
    assert code == 0 and "Apport de chaque Peuple : 16 blocs" in sortie and "Humains" in sortie
    assert labo_main(["apport", "--budget-s", "500"]) == 2
    assert valider_commande(["apport", "--fort", "B4_EXPERT", "--blocs", "192", "--budget-s", "3000"])[0] == "apport"


def test_le_bot_fort_ne_joue_que_les_peuples_du_masque(monkeypatch: pytest.MonkeyPatch) -> None:
    """Le masque désigne les sièges dans l'ordre de la table : l'apport d'un Peuple ne va pas à un autre."""
    from campaigns import apport as module

    vus: dict[str, set[str]] = {"fort": set(), "neutre": set()}
    vrai = module.make_agent

    class Espion:
        def __init__(self, role: str, agent: Any) -> None:
            self.role, self.agent = role, agent

        def choose_wave_action(self, obs: Any, legal_actions: Any, *, wave: int) -> Any:
            vus[self.role].add(obs.observer_peuple)
            return self.agent.choose_wave_action(obs, legal_actions, wave=wave)

        def __getattr__(self, nom: str) -> Any:
            return getattr(self.agent, nom)

    def faux(kind: str, bot_seed: int = 0) -> Any:
        return Espion("fort" if kind == "B2_FAMILIAL" else "neutre", vrai("B1_DEBUTANT", bot_seed=bot_seed))

    monkeypatch.setattr(module, "make_agent", faux)
    cercle = next(c for c in ALL_197_CIRCLES if c.n_players == 5)
    for masque in (0b00001, 0b10000, 0b01010):
        vus["fort"].clear()
        vus["neutre"].clear()
        _jouer((cercle.circle_id, "NORMAL", 71, 72, "B2_FAMILIAL", "B1_DEBUTANT", masque, (), ()))
        attendus = {p for s, p in enumerate(cercle.peuples) if (masque >> s) & 1}
        assert vus["fort"] == attendus and vus["neutre"] == set(cercle.peuples) - attendus


def test_chaque_colonne_se_lit_dans_la_bonne_partie(monkeypatch: pytest.MonkeyPatch) -> None:
    """Parties de synthèse : l'apport, les pouvoirs des tuiles et les arbres debout de chaque Peuple sont les siens."""
    from campaigns import apport as module

    def rang(peuple: str) -> int:
        return 1 + UNIVERSAL_ORDER.index(peuple)

    def faux(tache: Any) -> tuple[int, tuple[int, ...]]:
        cid, _diff, _g, _gb, _fort, _neutre, masque, _options, eteintes = tache
        cercle = module._CIRCLES_BY_ID[cid]
        plein = (1 << cercle.n_players) - 1
        # Jeu additif : chaque Peuple apporte son rang universel quand il joue fort
        score = 500 + sum(rang(p) for s, p in enumerate(cercle.peuples) if (masque >> s) & 1)
        if eteintes:
            # Les tuiles éteintes sont celles d'un seul Gouverneur : elles valent dix fois son rang
            (gouverneur,) = {CATALOG_30_TILES[t].gouverneur for t in eteintes}
            return (score - 10 * rang(gouverneur), tuple(0 for _ in cercle.peuples))
        return (score, tuple(rang(p) if masque == plein else 0 for p in cercle.peuples))

    monkeypatch.setattr(module, "_jouer", faux)
    res = apport_des_peuples(blocs=16, workers=1, n_players=(6,), difficulties=("NORMAL",), budget_s=60.0)
    pools = labo.table_pools(n_players=(6,))
    tables = [labo.pair_table(pools, ("NORMAL",), i)[0] for i in range(16)]
    for peuple in UNIVERSAL_ORDER:
        f = res["peuples"][peuple]
        gouverne = [any(CATALOG_30_TILES[t].gouverneur == peuple for t in c.active_tiles) for c in tables]
        assert f["apport_arbres"]["valeur"] == rang(peuple)
        assert f["arbres_debout_sur_son_rayon"]["valeur"] == rang(peuple)
        assert f["pouvoirs_de_ses_tuiles_arbres"]["valeur"] == pytest.approx(10.0 * rang(peuple) * sum(gouverne) / 16, abs=0.006)
        assert f["seul_a_bien_jouer_arbres"]["valeur"] == f["seul_a_mal_jouer_arbres"]["valeur"] == rang(peuple)
    inter = res["interaction_de_jeu"]
    assert inter["entre_voisins_arbres"]["valeur"] == inter["entre_eloignes_arbres"]["valeur"] == 0.0
    assert inter["entre_voisins_tables_de_4_a_6_arbres"]["valeur"] == 0.0
    assert "sur les tables de 4 à 6 joueurs" in render_apport(res)


def test_voisins_et_eloignes_se_comparent_sur_les_tables_de_4_a_6(monkeypatch: pytest.MonkeyPatch) -> None:
    """À 3 joueurs tout le monde est voisin : ces tables ne doivent pas entrer dans la comparaison avec les éloignés."""
    from campaigns import apport as module

    def faux(tache: Any) -> tuple[int, tuple[int, ...]]:
        cid, _diff, _g, _gb, _fort, _neutre, masque, _options, _eteintes = tache
        n = module._CIRCLES_BY_ID[cid].n_players
        # Deux voisins qui jouent fort ensemble gagnent 3 arbres à 3 joueurs, 1 arbre sinon ; rien entre éloignés
        ensemble = sum(1 for s in range(n) if (masque >> s) & 1 and (masque >> ((s + 1) % n)) & 1)
        if n == 3 and masque == 0b111:
            ensemble = 3
        return (500 + (3 if n == 3 else 1) * ensemble, tuple(0 for _ in range(n)))

    monkeypatch.setattr(module, "_jouer", faux)
    inter = apport_des_peuples(blocs=16, workers=1, n_players=(3, 5), difficulties=("NORMAL",), budget_s=60.0)["interaction_de_jeu"]
    assert inter["entre_voisins_tables_de_4_a_6_arbres"]["valeur"] == 1.0
    assert inter["entre_eloignes_arbres"]["valeur"] == 0.0
    assert inter["entre_voisins_arbres"]["valeur"] > 1.5
