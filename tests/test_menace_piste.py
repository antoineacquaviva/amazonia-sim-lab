"""Tests de l'instrument « menace de la piste » (`campaigns/menace_piste.py`)."""

from __future__ import annotations

from typing import Any

import pytest

from campaigns.marche2_candidat import (
    _select_circle_ids,
    derive_exploration_seeds,
    executer_marche2,
    formater_constat_marche2,
)
from campaigns.menace_piste import (
    ETAPE_AVANT_ASSAUT,
    machines_de_la_case,
    oublier_d_office,
    releve_d_une_partie,
    verifier_copie_fidele,
)
from engine import (
    ALL_197_CIRCLES,
    RULESET_PROFILE_CANDIDAT,
    GameConfig,
    GameScenario,
    GameState,
    audit_invariants,
)
from engine.core import play_from_cursor
from tests.test_surcouches import _MINI

CERCLE = next(c for c in ALL_197_CIRCLES if c.n_players == 4 and "MAMMIFERES" in c.peuples and "ENTITES" in c.peuples)


@pytest.mark.parametrize("kind", ["B3_ATTENTIF", "S_REVES_COMPLET", "S_EVEIL"])
def test_une_copie_sans_oubli_finit_comme_la_vraie_partie(kind: str) -> None:
    graine, bot = derive_exploration_seeds(20261229, CERCLE.circle_id, "NAT", 0)
    assert verifier_copie_fidele(CERCLE.peuples, kind, graine, bot, dict(_MINI))


def test_oubli_d_office_rend_les_machines_au_sac_sans_casser_la_partie() -> None:
    from bots import make_agent

    graine, bot = derive_exploration_seeds(20261229, CERCLE.circle_id, "NAT", 0)
    st = GameState(
        GameConfig(
            peuples=CERCLE.peuples,
            difficulty="NORMAL",
            ruleset_profile=RULESET_PROFILE_CANDIDAT,
            central_card_override=None,
            **{**_MINI, "sans_arret_presage": True},
        )
    )
    play_from_cursor(st, make_agent("B3_ATTENTIF", bot_seed=bot), GameScenario.generate(graine), stop_at_stage=ETAPE_AVANT_ASSAUT)
    case = next(c for c in range(1, 7) if machines_de_la_case(st, c))
    sac, n = len(st.bag), len(machines_de_la_case(st, case))
    assert oublier_d_office(st, case) == n
    assert machines_de_la_case(st, case) == [] and len(st.bag) == sac + n
    assert audit_invariants(st) == []


def test_releve_compte_tous_les_arbres_perdus() -> None:
    graine, bot = derive_exploration_seeds(20261229, CERCLE.circle_id, "NAT", 1)
    r = releve_d_une_partie(("B3_ATTENTIF", "B3_ATTENTIF", CERCLE.circle_id, CERCLE.peuples, graine, bot, dict(_MINI)))
    assert len(r["cellules"]) == 42  # six cases, sept tours pleins
    assert all(c["tours"] == 1 for c in r["cellules"].values())
    assert all(c["oublis"] == c["occupee"] for c in r["cellules"].values())
    assert r["parties"] == 1 + sum(int(c["oublis"]) for c in r["cellules"].values())
    assert sum(c["arbres_perdus"] for c in r["cellules"].values()) > 0
    assert all(c["percees"] <= c["jetons"] for c in r["cellules"].values())


def test_volet_menace_piste_et_constat() -> None:
    cfg: dict[str, Any] = {k: list(v) if isinstance(v, tuple) else v for k, v in _MINI.items()}
    import json

    res = executer_marche2(
        volet="menace-piste", profils=("B3_ATTENTIF",), limite_cercles=4, workers=1, config_json=json.dumps(cfg)
    )
    assert res["holdout_violations"] == 0
    p = res["synthese"]["menace"]["B3_ATTENTIF"]
    assert p["n"] == 4 and set(p["par_case"]) == {"1", "2", "3", "4", "5", "6"} and len(p["par_case_et_tour"]) == 42
    assert "Points de score gagnés" in formater_constat_marche2(res)


def test_resultats_par_cercle_dans_la_mesure_ordinaire() -> None:
    res = executer_marche2(volet="v1a-socle", profils=("B1_DEBUTANT",), plans=("naturel",), limite_cercles=4, graines=2, workers=1)
    c = res["synthese"]["cellules"]["B1_DEBUTANT|naturel"]
    pc = c["par_cercle"]
    assert pc["n"] == [2, 2, 2, 2] and len(pc["cercles"]) == 4
    assert abs(sum(pc["score"]) / 40.0 - c["score_pct_moy"]) < 0.06


def test_ne_jouer_que_certaines_tailles_de_table() -> None:
    res = executer_marche2(volet="v1a-socle", profils=("B1_DEBUTANT",), plans=("naturel",), tailles=(3,), workers=1)
    c = res["synthese"]["cellules"]["B1_DEBUTANT|naturel"]
    assert res["parametres"]["tailles"] == [3] and res["holdout_violations"] == 0
    assert c["n"] == c["par_taille"]["3"]["n"] == sum(1 for x in ALL_197_CIRCLES if x.n_players == 3)
    # Les mêmes départs gardent les mêmes tirages : le filtre ne fait que retirer des tables
    tout = executer_marche2(volet="v1a-socle", profils=("B1_DEBUTANT",), plans=("naturel",), workers=1)
    assert tout["parametres"]["tailles"] is None
    assert tout["synthese"]["cellules"]["B1_DEBUTANT|naturel"]["par_taille"]["3"] == c["par_taille"]["3"]
    assert len(_select_circle_ids(5, (3, 6)) or ()) == 5
    with pytest.raises(ValueError, match="Taille de table inconnue"):
        _select_circle_ids(None, (7,))
